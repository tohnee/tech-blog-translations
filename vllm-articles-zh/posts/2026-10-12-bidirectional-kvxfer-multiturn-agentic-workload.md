---
title: "用 vLLM 的双向 KV 传输改善多轮智能体负载的 TTFT"
title_en: "Improve TTFT for Multi-Turn Agentic Workloads with Bi-Directional KV Transfer in vLLM"
date: 2026-10-12
source: https://vllm.ai/blog/2026-10-12-bidirectional-kvxfer-multiturn-agentic-workload
crawled: 2026-12-22
translated: 2026-12-22
---

# 用 vLLM 的双向 KV 传输改善多轮智能体负载的 TTFT

> 原文：[Improve TTFT for Multi-Turn Agentic Workloads with Bi-Directional KV Transfer in vLLM](https://vllm.ai/blog/2026-10-12-bidirectional-kvxfer-multiturn-agentic-workload) · vLLM 博客

作者：Sunita Nadampalli（AWS）

[#disaggregation](https://vllm.ai/blog/tags/disaggregation)[#kv\_cache](https://vllm.ai/blog/tags/kv_cache)[#nixl](https://vllm.ai/blog/tags/nixl)[#performance](https://vllm.ai/blog/tags/performance)

多轮智能体负载建立在不断累积的上下文之上：智能体推理、调用工具、吸收先前的结果。每一轮新对话，客户端都会重发整个会话历史，包括系统指令、先前的提示词、工具结果和模型响应，导致不断增长的上下文被反复处理。在[预填充-解码（P-D）分离](https://docs.vllm.ai/en/latest/features/disagg_prefill/)中，每个请求被拆分到专用节点：预填充节点处理提示词并构建其 KV 缓存，然后解码节点取回这些 KV 块并生成响应。

然而，传统的分离式服务只单向传输 KV 缓存：从预填充节点到解码节点。这种单向流动给多轮负载带来两处低效。其一，生成响应之后，解码节点同时持有提示词和新生成 token 的 KV 缓存条目。处理下一轮时，预填充节点无法取回这些条目，只能为之前的响应 token 重算 KV 投影。其二，解码节点维护会话状态而预填充节点不做，这增大了活跃会话在预填充节点上被逐出缓存的概率。一旦缓存完全未命中，预填充节点必须为整个会话历史重算 KV 投影，包括系统指令、先前的用户请求、工具结果和模型生成的响应。随着会话增长，这些冗余工作消耗更多加速器容量，并推高首 token 时间（TTFT）。

对于构建对话助手和智能体应用的客户来说，更长的交互历史会因反复的预填充计算而增加延迟、消耗加速器容量。在这篇文章中，我们展示**双向 KV 缓存传输**如何让预填充和解码节点跨轮复用先前计算好的上下文，提升加速器利用率，帮助应用在会话增长的同时维持响应迅速的 TTFT。

在 1P1D 部署上，使用通过 AWS Elastic Fabric Adapter（[AWS EFA](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/efa.html)，AWS 跨服务器使用的低延迟 RDMA 网络）连接的 Amazon EC2 P5en 实例进行的多轮基准测试中，双向 KV 传输让 Qwen3-32B 的 TTFT 最多降低 1.6 倍，zai-org/GLM-5-FP8 最多降低 3.3 倍（见[性能数据](#性能数据)一节）；结果取决于负载和配置。

我们最初在通过 EFA 连接的 AWS Trainium 实例集群上构建并验证了该特性，并把它作为一项与加速器无关的能力贡献给 vLLM。本文呈现的结果来自一个带 EFA 的 Amazon EC2 P5en GPU 集群，表明这些收益同样适用于 GPU。这篇文章讲解双向传输架构、路由器元数据流、KV 块保留与重算控制、性能结果，以及如何复现该基准。

## 双向 KV 传输

双向 KV 传输是这样一种机制：它允许解码节点在会话的后续轮次把先前计算好的 KV 返回给预填充节点，避免预填充节点重算共享上下文，并由一个可配置的 KV 重算阈值控制。这同时缓解了前面描述的两种计算冗余场景。要实现它，需要 KV 在产出它的那一轮之后仍然存活、并能沿反方向流动，由一个 KV 缓存感知路由器协调。

### 面向双向传输的 NIXL KV 连接器增强

我们扩展了 NVIDIA Inference Xfer Library（NIXL）[KV 连接器](https://docs.vllm.ai/en/latest/features/nixl_connector_usage/)，让预填充节点能消费远端 KV 块，就像解码节点早已能消费预填充节点提供的 KV 块一样。这并非一个小改动，因为两类节点在架构上不同：预填充节点为新提示词 token 计算 KV 表示，能提供完整的提示词 KV 块；解码节点缺乏（或并不擅长）生成完整 KV 表示的能力，只能提供先前缓存过的 KV 块。因此，预填充节点和解码节点在计算远端与本地 KV 块的元数据方面仍然各司其职、各有逻辑。但实际的 KV 传输机制（一次 NIXL READ）在 `P->D` 和 `D->P` 两个方向上是共用的。

下图先以蓝色展示既有流程：路由器把请求发给预填充节点，预填充节点计算提示词 KV 并返回其块元数据，路由器把请求和元数据转发给解码节点，执行标准的 P→D NIXL READ。带编号的红色路径展示双向 KV 传输的新增部分：(1) 解码节点在生成后保留符合条件的 KV 块，(2) 在流式响应中返回它们的元数据，(3) 路由器为下一次预填充请求缓存该元数据。然后预填充节点 (4) 在应用本地缓存匹配之后检查可远端复用的 KV，(5) 当可复用 token 数达到阈值时排队一次异步接收，(6) 在计算剩余后缀之前执行一次 D→P NIXL READ。

![双向 KV 传输架构图。既有行为以蓝色显示：客户端向 KV 缓存感知路由器发送请求，路由器将其发给预填充节点，接收预填充元数据，再把请求和元数据转发给解码节点，后者用既有的 P 到 D NIXL READ 读取新算好的提示词 KV。新行为显示为六个带编号的红色步骤：(1) 解码节点保留已完成的提示词和响应 KV 直至 decoder_kv_blocks_ttl，(2) 在终止响应分块中返回解码元数据，(3) 路由器按 conversation_id 缓存它并附加到下一个预填充请求，(4) 预填充节点在本地前缀缓存查找之后检查远端复用，(5) 当可复用余量达到 kv_recompute_threshold 时排队一次异步远端接收，(6) 用一次新的 D 到 P NIXL READ 从解码节点加载保留的 KV，并在本地计算剩余后缀。路由器只携带元数据；KV 张量点对点移动。](https://vllm.ai/blog-assets/figures/2026-10-12-bidirectional-kvxfer-multiturn-agentic-workload/kv-connector-enhancement-blocks.png)

双向 KV 传输架构图。既有行为以蓝色显示：客户端向 KV 缓存感知路由器发送请求，路由器将其发给预填充节点，接收预填充元数据，再把请求和元数据转发给解码节点，后者用既有的 P 到 D NIXL READ 读取新算好的提示词 KV。新行为显示为六个带编号的红色步骤：(1) 解码节点保留已完成的提示词和响应 KV 直至 decoder\_kv\_blocks\_ttl，(2) 在终止响应分块中返回解码元数据，(3) 路由器按 conversation\_id 缓存它并附加到下一个预填充请求，(4) 预填充节点在本地前缀缓存查找之后检查远端复用，(5) 当可复用余量达到 kv\_recompute\_threshold 时排队一次异步远端接收，(6) 用一次新的 D 到 P NIXL READ 从解码节点加载保留的 KV，并在本地计算剩余后缀。路由器只携带元数据；KV 张量点对点移动。

### KV 缓存感知路由器

vLLM 提供连接器侧的双向 KV 传输支持，而跨会话轮次协调 KV 复用则需要一个 KV 缓存感知路由器。vLLM GitHub 提供了一个[示例代理](https://github.com/vllm-project/vllm/blob/main/examples/disaggregated/disaggregated_serving/disagg_proxy_multiturn.py)，它实现了本文使用的流程，可以适配到你的环境。

KV 缓存感知路由器是位于客户端、预填充节点和解码节点之间的一个轻量级有状态控制面组件。它维护一个从客户端提供的 `conversation_id` 到解码端 `kv_transfer_params` 的内存映射。路由器只存储块位置元数据，不存储 KV 张量，并且从响应流中获取这些元数据，而不是单独去查询解码节点。

下图展示路由器如何跨会话轮次管理 KV 元数据。第一轮，缓存查找未命中，请求走标准 P→D 流程；随后路由器从响应流中保存解码端的元数据。后续轮次，路由器用 `conversation_id` 取回该元数据，使预填充能复用来自解码端的 KV，并在生成之后刷新元数据供下一轮使用。

![两张聚焦 KV 缓存感知路由器的堆叠时序图。第一轮，路由器记录缓存未命中，把请求发给预填充节点，接收预填充元数据，把请求和预填充元数据发给解码节点，从流中保存解码元数据，并返回响应。后续某轮，路由器弹出已保存的解码元数据，发给预填充节点，接收更新后的预填充元数据，把请求和预填充元数据发给解码节点，刷新解码元数据条目，并返回响应。紫色箭头表示解码到预填充和预填充到解码的 KV 读取；KV 张量不经过路由器。](https://vllm.ai/blog-assets/figures/2026-10-12-bidirectional-kvxfer-multiturn-agentic-workload/router-conversation-kv-flow.png)

两张聚焦 KV 缓存感知路由器的堆叠时序图。第一轮，路由器记录缓存未命中，把请求发给预填充节点，接收预填充元数据，把请求和预填充元数据发给解码节点，从流中保存解码元数据，并返回响应。后续某轮，路由器弹出已保存的解码元数据，发给预填充节点，接收更新后的预填充元数据，把请求和预填充元数据发给解码节点，刷新解码元数据条目，并返回响应。紫色箭头表示解码到预填充和预填充到解码的 KV 读取；KV 张量不经过路由器。

### 块保留 TTL

通常，解码实例在生成一结束就释放请求的块。在双向模式下，它会持有一段可配置的时间（`decoder_kv_blocks_ttl`，默认 480 秒），并发布这些块的位置和过期时间，使会话的 KV——包括提示词前缀和生成的响应——在下一轮仍然可用。对于在 TTL 过期前到达的一轮，预填充节点复用这些 KV；更晚到达的则回退到普通预填充。由于这个 TTL 是固定的、不续期，请按预期的轮次间隔来调它，在 KV 复用和加速器内存占用之间取得平衡。一个自然的后续改进是把心跳续期的租约扩展到解码侧，让解码实例在会话一空闲就回收块，而不是等固定计时器到期。

### KV 重算阈值

KV 复用并不总是比本地重算快。对于较短的可复用前缀，互连和协调开销可能超过重算这些 token 所需的时间。`kv_recompute_threshold` 设置（默认 64 token）控制这一决策。当待计算 token 数低于阈值时预填充节点重算，达到或超过阈值时则从解码节点拉取 KV。部署可以根据模型计算时间、KV 大小和互连性能来调这个值。

## 性能数据

评估使用 Qwen3-32B 和 GLM-5-FP8 模型，在通过 EFA 连接的 Amazon EC2 P5en 实例上以 1P1D 部署进行。为了模拟预填充节点已逐出本地缓存、或路由器选中一个没有该会话 KV 块的别的预填充节点的场景，我们在预填充节点上用 `--no-enable-prefix-caching` 关闭了前缀缓存。

在这两个模型上，开启双向 KV 传输都减少了多轮会话的预填充计算，且收益通常随提示词长度增长。特性关闭时，预填充实例每轮都重算整个已增长的上下文，TTFT 因此陡峭上升：Qwen3-32B 从 2k 的 158 ms 升到 24k 的 778 ms，GLM-5-FP8 从 2k 的 500 ms 升到 20k 的 2,334 ms。开启后，改为复用解码实例保留的 KV 而不是重算，TTFT 曲线平坦得多：Qwen3-32B 在同样范围内只从 122 ms 升到 460 ms（最长提示词处约降低 1.6 倍），GLM-5-FP8 从 358 ms 升到 702 ms，在长提示词处最多比重算路径低 3.3 倍。预填充耗时的分解说明了原因。

双向传输增加了一小段 KV 传输时间（Qwen3-32B 约 30 ms 到 130 ms；GLM-5-FP8 约 29 ms 到 110 ms），但它省下的预填充计算远远超过这段 KV 传输时间。因此，开启传输的总预填充时长（Qwen3-32B：128 ms 到 414 ms；GLM-5-FP8：316 ms 到 541 ms）始终远低于纯重算路径（Qwen3-32B：153 ms 到 744 ms；GLM-5-FP8：500 ms 到 2,331 ms）。更大的 GLM-5-FP8 模型显示出更大的绝对和相对差距，因为它的每 token 重算时间更高，使得 KV 复用随着模型和上下文规模扩大更加划算。

### Qwen3-32B

下图绘制了 Qwen3-32B 的 TTFT 随提示词长度的变化，对比双向 KV 传输开启与关闭。

![Qwen3-32B 在双向 KV 传输开启与关闭下的 TTFT 随输入提示词长度的变化。](https://vllm.ai/blog-assets/figures/2026-10-12-bidirectional-kvxfer-multiturn-agentic-workload/ttft-qwen3-32b.png)

Qwen3-32B 在双向 KV 传输开启与关闭下的 TTFT 随输入提示词长度的变化。

下一张图把同样这些运行的预填充时长拆分为重算和 KV 传输两个组成部分。

![Qwen3-32B 的预填充时长拆分为预填充计算和 KV 传输，各提示词长度下开启与关闭的对比。](https://vllm.ai/blog-assets/figures/2026-10-12-bidirectional-kvxfer-multiturn-agentic-workload/prefill-breakdown-qwen3-32b.png)

Qwen3-32B 的预填充时长拆分为预填充计算和 KV 传输，各提示词长度下开启与关闭的对比。

两张图合在一起表明：特性开启时 TTFT 几乎保持平坦，而关闭路径随上下文增长陡峭攀升，因为被省去的重算远远大于那一小段 KV 传输时间。

### zai-org/GLM-5-FP8

GLM-5-FP8 的同样两个视图如下。第一张绘制特性开启与关闭下 TTFT 随提示词长度的变化。

![zai-org/GLM-5-FP8 在带 AWS EFA 的 Amazon EC2 P5en 实例上的折线图，比较双向 KV 传输启用与禁用时首 token 时间随输入提示词长度的变化。](https://vllm.ai/blog-assets/figures/2026-10-12-bidirectional-kvxfer-multiturn-agentic-workload/ttft-glm-5-fp8.png)

zai-org/GLM-5-FP8 在带 AWS EFA 的 Amazon EC2 P5en 实例上的折线图，比较双向 KV 传输启用与禁用时首 token 时间随输入提示词长度的变化。

第二张把预填充时长拆分为重算和 KV 传输两个组成部分。

![zai-org/GLM-5-FP8 在带 AWS EFA 的 Amazon EC2 P5en 实例上的分组柱状图，比较双向 KV 传输启用与禁用时的预填充时长，并显示 KV 传输组成部分。](https://vllm.ai/blog-assets/figures/2026-10-12-bidirectional-kvxfer-multiturn-agentic-workload/prefill-breakdown-glm-5-fp8.png)

zai-org/GLM-5-FP8 在带 AWS EFA 的 Amazon EC2 P5en 实例上的分组柱状图，比较双向 KV 传输启用与禁用时的预填充时长，并显示 KV 传输组成部分。

GLM-5-FP8 显示出比 Qwen3-32B 大得多的差距，长提示词处 TTFT 最多低约 3.3 倍，因为它的每 token 重算时间更高，KV 复用随上下文长度增长更加划算。

## 如何运行基准

要复现我们的 1P1D 基准配置（一个预填充节点加一个解码节点，使用带 EFA 的 Amazon EC2 P5en 实例），请按照下方[复现我们的结果](#附录复现我们的结果)指南的分步说明操作。指南涵盖环境搭建、启动 vLLM 预填充和解码服务器、运行基准和收集结果。该特性可以在其他受支持的配置上运行，但性能结果会随硬件、模型、负载和网络配置而变化。

## 结论

在这篇文章中，我们展示了双向 KV 缓存传输如何在智能体会话历史增长时降低 TTFT。在 P-D 分离部署中，该特性允许预填充节点跨轮复用解码节点保留的 KV 块，减少重复计算。可配置的块保留和重算阈值决定何时发生复用。在使用带 EFA 的 Amazon EC2 P5en 实例的 1P1D 部署上，在测试过的最长提示词长度处，我们观察到 Qwen3-32B 的 TTFT 降低 1.6 倍、zai-org/GLM-5-FP8 降低 3.3 倍；结果取决于负载和部署配置。要在你的环境中实现它，请使用 vLLM v0.21.0 或更高版本配合 `NixlConnector`，在预填充和解码两个服务器上都启用 `bidirectional_kv_xfer`，使用 KV 缓存感知路由器，并遵循[复现指南](#附录复现我们的结果)。

## 相关资源

- [AWS EFA](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/efa.html)
- [预填充-解码（P-D）分离式服务](https://docs.vllm.ai/en/latest/features/disagg_prefill/)
- [Benchmark KV Cache Offloading with Multi-Turn Conversations](https://github.com/vllm-project/vllm/tree/main/benchmarks/multi_turn)

## 致谢

我们感谢 Nicolò Lucchesi（Mistral）、Mark McLoughlin（Red Hat）以及 vLLM 社区对维护这一特性的支持。

## 附录：复现我们的结果

拓扑为两台 AWS p5en 实例（预填充在 `:8100`，解码在 `:8200`），启用 EFA，外加第三台小节点在 `:8000` 上运行代理和基准客户端。

本文附带三个脚本：[`serve_pd_multiturn.sh`](https://vllm.ai/assets/repro/2026-10-12-bidirectional-kvxfer-multiturn-agentic-workload/serve_pd_multiturn.sh) 以特性开或关启动任一端，[`run_multiturn_sweep.sh`](https://vllm.ai/assets/repro/2026-10-12-bidirectional-kvxfer-multiturn-agentic-workload/run_multiturn_sweep.sh) 驱动提示词长度扫描，[`cleanup.sh`](https://vllm.ai/assets/repro/2026-10-12-bidirectional-kvxfer-multiturn-agentic-workload/cleanup.sh) 负责拆除部署。

### 测试环境

两台 GPU 节点配置完全相同：

|  |  |
| --- | --- |
| 实例类型 | `p5en.48xlarge`（8x NVIDIA H200），一台预填充、一台解码 |
| 区域 / AZ | `ap-south-1`（孟买），`ap-south-1b`（AZ ID `aps1-az3`），两台节点在同一 AZ |
| 放置 | 无集群置放群组；两台实例都启动到指定的按需容量预留中，默认租用 |
| AMI | 公共 AWS ParallelCluster 3.14.2 的 Ubuntu 24.04 x86\_64 镜像，`aws-parallelcluster-3.14.2-ubuntu-2404-lts-hvm-x86_64-202602121713`（`ap-south-1` 中为 `ami-0133f195033a4baae`；AMI ID 因区域而异）。它自带内核 `6.14.0-1018-aws`、NVIDIA 驱动 570 和 CUDA 12.8，因此需要把驱动、CUDA 工具链和 EFA 安装器升级到下面的版本。 |
| 操作系统 / 内核 | Ubuntu 24.04.4 LTS，`6.14.0-1018-aws` |
| NVIDIA 驱动 / CUDA | 驱动 `580.126.16`（CUDA 13.0 驱动 API）；CUDA 工具链 13.0 |
| EFA 网卡接口 | 每台实例 16 个，每块网卡一个（卡 0-15，接口类型全部为 `efa`），每个 200 Gb/s，合计 3.2 Tb/s。每个 NUMA 节点上各接 8 个接口，每块 GPU 与其中 2 个共享一个 PCIe 交换芯片。 |
| EFA 软件 | EFA 安装器 `1.50.0`，EFA 内核模块 `3.3.0g`，libfabric `2.6.0amzn1.0`，rdma-core `64.0amzn0` |

**NIXL 对 EFA 设备的选择。**LIBFABRIC 后端用 `efa` provider 把全部 16 个 EFA 设备作为 rail 打开。然后它只在与某块 GPU 共享 PCIe 交换芯片的 2 条 rail 上注册该 GPU 的 KV 缓存，使每次传输都保持 PCIe 本地。没有设置任何 NIXL 或 libfabric 的设备覆盖；这是默认选择。要在你自己的节点上确认，可以带 `NIXL_LOG_LEVEL=DEBUG` 启动服务器并检查注册行：

```
grep -E "Created rail [0-9]+ \(device=|mapped to rail" server.log
```

### 1. 开通节点

在两台 GPU 节点上安装 EFA 用户态软件栈并确认 provider 存在。我们使用安装器 `1.50.0`：

```
curl -O https://efa-installer.amazonaws.com/aws-efa-installer-1.50.0.tar.gz
tar -xf aws-efa-installer-1.50.0.tar.gz && cd aws-efa-installer
sudo ./efa_installer.sh -y
fi_info --version         # libfabric 2.6.0amzn1.0
fi_info -p efa -t FI_EP_RDM            # verify the EFA provider is present on both GPU nodes
```

### 2. 在两台 GPU 节点上安装 vLLM 和 NIXL

```
python3 -m venv ~/venv-pd && source ~/venv-pd/bin/activate
pip install --upgrade pip && pip install vllm==0.29.0 nixl==1.4.1
```

在两台节点上各应用一次 vLLM PR [#40186](https://github.com/vllm-project/vllm/pull/40186)。它把 `kv_transfer_params` 附加到*流式*响应上，这正是多轮代理关联各轮所依赖的：代理总是以 `stream=True` 查询解码节点，若不打这个补丁，解码节点永远不会返回块元数据，每一轮都会以缓存未命中告终。

```
SITE=$(python -c 'import site; print(site.getsitepackages()[0])')
curl -sL https://github.com/vllm-project/vllm/pull/40186.diff -o /tmp/40186.diff
patch -p1 -d "$SITE" --fuzz=3 < /tmp/40186.diff
```

### 3. 下载模型

```
export HF_HOME=/fsx/huggingface        # a large shared volume
hf download Qwen/Qwen3-32B
```

### 4. 启动 P/D 对

在每台 GPU 节点上各运行一次 `serve_pd_multiturn.sh`。`BIDIR` 是 A/B 两轮之间唯一变化的东西，且两台节点上必须一致：

```
# on the prefill node
P_IP=<P_IP> D_IP=<D_IP> ROLE=prefill BIDIR=false ./serve_pd_multiturn.sh
# on the decode node
P_IP=<P_IP> D_IP=<D_IP> ROLE=decode  BIDIR=false ./serve_pd_multiturn.sh
```

在预填充一侧展开为：

```
export FI_PROVIDER=efa
export VLLM_NIXL_SIDE_CHANNEL_HOST=<P_IP> VLLM_NIXL_SIDE_CHANNEL_PORT=5600
vllm serve Qwen/Qwen3-32B --served-model-name Qwen --dtype bfloat16 \
  --tensor-parallel-size 8 --max-model-len 32768 --max-num-seqs 8 \
  --no-enable-prefix-caching --port 8100 \
  --kv-transfer-config '{"kv_connector":"NixlConnector","kv_buffer_device":"cuda",
    "kv_role":"kv_producer","engine_id":"prefill-engine-001","kv_rank":0,
    "kv_parallel_size":2,"kv_connector_extra_config":{"backends":["LIBFABRIC"],
    "kv_recompute_threshold":64,"decoder_kv_blocks_ttl":480,
    "bidirectional_kv_xfer":false}}'
```

`--no-enable-prefix-caching` 只设在预填充节点上——这正是基准模拟的缓存被逐出场景。解码节点上保持前缀缓存开启。等待两个 `/health` 端点都返回 200。

### 5. 启动多轮代理

```
python3 -m venv ~/venv-proxy && source ~/venv-proxy/bin/activate
pip install fastapi uvicorn httpx pandas numpy aiohttp transformers tqdm
sudo dnf install -y jq || sudo apt-get install -y jq
git clone --depth 1 --branch v0.29.0 https://github.com/vllm-project/vllm.git ~/vllm_src
export VLLM_SRC=~/vllm_src

python3 $VLLM_SRC/examples/disaggregated/disaggregated_serving/disagg_proxy_multiturn.py \
  --port 8000 --prefiller-host <P_IP> --prefiller-ports 8100 \
  --decoder-hosts <D_IP> --decoder-ports 8200 \
  2>&1 | tee ~/proxy_$(date +%Y%m%d_%H%M%S).log
```

代理接收的是主机和端口，不是 URL。复用由客户端发送 `conversation_id` 驱动，所以这里没有用来启用它的开关。

### 6. 先跑关闭的一轮，再跑开启的一轮

```
VLLM_SRC=~/vllm_src LEG=off ./run_multiturn_sweep.sh
```

跑开启的一轮时，停掉两台服务器和代理，在每台节点上以 `BIDIR=true` 重新执行第 4 步，重启代理（它的会话缓存在进程内），然后：

```
VLLM_SRC=~/vllm_src LEG=on ./run_multiturn_sweep.sh
```

对 GLM-5-FP8 用 `MODEL=zai-org/GLM-5-FP8 SERVED_NAME=GLM` 重复两轮。

### 7. 收集数据

三个量，各有一个来源：

- **TTFT**，来自基准以 `--stats-json-output` 写出的每请求统计 JSON。每条记录带 `ttft_ms`，以及 `input_num_tokens` 和 `conversation_id`。这是 TTFT 图表的 y 轴。
- **预填充时长**，来自代理日志，它把每个请求的预填充环节报告为 `Prefill done in <N>ms`。这是预填充时长分解中每根柱的总高度。
- **KV 传输时间与数据量**，来自预填充节点的日志，它输出 `KV Transfer metrics:` 行，包含平均和 P90 传输时间、每次传输的字节数以及吞吐量。这是每根开启柱的 KV 传输组成部分。

NIXL 遥测由发起传输的一侧记录，因此 D->P 回读出现在预填充节点的日志中，而普通的 P->D 拉取出现在解码节点的日志中。

对每个提示词长度取各量的平均值，然后绘图：TTFT 对提示词长度画成两条线（开启和关闭），预填充时长按提示词长度画成成对的堆叠柱，开启柱拆分为预填充计算和 KV 传输。两个视图之间的差值正是关键——柱状图暴露的传输成本，就是 TTFT 折线转化为节省的部分。

### 故障排查

- **开启运行的代理始终记录 `cache MISS`**——缺少 `--send-conversation-id`、PR #40186 没有在两台节点上都应用，或者解码节点上仍留着 `BIDIR=false`，此时它根本不返回 `kv_transfer_params`。
- **预填充节点上出现 `Declining expired remote read`**——解码节点的块在下一轮到来之前已过期。调高 `decoder_kv_blocks_ttl`（默认 480 s），并让代理的缓存 TTL 低于它。
- **`fi_info -p efa` 为空或回退到 sockets**——EFA provider 缺失。重新安装 `aws-efa-installer`，并确认实例启动时带了启用 EFA 的接口；没有它，NIXL 要么初始化失败，要么悄悄跑在 TCP 上，传输数据就失去意义了。

### 清理

```
./cleanup.sh proxy      # on the proxy / benchmark driver node
./cleanup.sh server     # on each GPU node
```

然后终止这些实例，并确认没有遗留运行的实例。
