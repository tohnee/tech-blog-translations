---
title: "基于推送的 KV 传输：改进 vLLM 分离式推理的 TTFT 与 TPOT"
title_en: "Push-Based KV Transfer to Improve TTFT and TPOT for Disaggregated Inference in vLLM"
date: 2026-10-14
source: https://vllm.ai/blog/2026-10-14-nixl-push-connector
crawled: 2026-12-22
translated: 2026-12-22
---

# 基于推送的 KV 传输：改进 vLLM 分离式推理的 TTFT 与 TPOT

> 原文：[Push-Based KV Transfer to Improve TTFT and TPOT for Disaggregated Inference in vLLM](https://vllm.ai/blog/2026-10-14-nixl-push-connector) · vLLM 博客

作者：Sunita Nadampalli（AWS）、Nicolò Lucchesi（Mistral）

[#disaggregation](https://vllm.ai/blog/tags/disaggregation)[#kv\_cache](https://vllm.ai/blog/tags/kv_cache)[#nixl](https://vllm.ai/blog/tags/nixl)[#performance](https://vllm.ai/blog/tags/performance)

[vLLM](https://github.com/vllm-project/vllm) 是一个面向大语言模型（LLM）的开源推理与服务引擎。LLM 推理有两个截然不同的阶段：预填充（prefill）处理输入提示词并构建键值（KV）缓存，解码（decode）利用该缓存一次生成一个输出 token。两个阶段在算力、内存和扩展特性上各不相同。[预填充-解码（P-D）分离](https://docs.vllm.ai/en/latest/features/disagg_prefill/)把它们放在不同的引擎实例上运行，使每个阶段可以独立扩展和优化。这可以改善负载下的资源利用率、吞吐量和延迟。但它也要求在 token 生成开始之前把 KV 缓存从预填充实例传到解码实例，因此高效的 KV 传输对首 token 时间（TTFT）至关重要。

vLLM 执行这一传输的方式之一是通过 NVIDIA Inference Xfer Library（NIXL）[连接器](https://docs.vllm.ai/en/latest/features/nixl_connector_usage/)，它经由支持 RDMA 的互连（例如 AWS Elastic Fabric Adapter，[AWS EFA](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/efa.html)，AWS 跨服务器使用的低延迟 RDMA 网络）搬运 KV 块。在[受支持的实例类型](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/efa.html#efa-instance-types)上，AWS EFA 支持 GPUDirect RDMA 和 Neuron Direct RDMA，使 NIXL 能在 GPU 或 Trainium 设备内存之间直接传输 KV 块，无需经主机内存中转。NIXL 连接器的默认模式是**基于拉取（pull）**：预填充实例算完提示词 KV 缓存后，路由器把源元数据（包括预填充块 ID）转发给解码实例。解码实例随后分配目标块、准备 NIXL 传输并发起 NIXL READ，从预填充实例拉取 KV 块。由于这些协调和设置步骤在预填充之后、解码开始之前串行发生，它们拉长了 TTFT 关键路径，如下面的时间线所示。

![拉取模式时间线：路由器转发、解码端分配和 NIXL READ 在通往首 token 的路径上串行执行。](https://vllm.ai/blog-assets/figures/2026-10-14-nixl-push-connector/pull-mode-timeline.png)

拉取模式时间线：路由器转发、解码端分配和 NIXL READ 在通往首 token 的路径上串行执行。

本文介绍一种**基于推送（push）**的 NIXL 连接器，它把预填充后的传输协调与设置移出关键路径。对于用 vLLM 跑分离式预填充/解码推理的客户，这可以通过降低 TTFT 和 TPOT 改善应用响应性，在高请求速率下尤其明显。

在通过 EFA 连接的 Amazon EC2 P5en 实例上的 1P1D 部署基准中，对 Qwen3-32B 模型，推送模式相比拉取模式带来了最高 3 倍的 TTFT 改善和最高 30% 的每输出 token 时间（TPOT）改善（见[性能数据](#性能数据)一节）；结果取决于负载和配置。

我们在通过 EFA 连接的 AWS Trainium 实例集群上构建并验证了该特性，随后把它作为一项与加速器无关的特性贡献给 vLLM。这里的结果来自带 EFA 的 AWS p5en（GPU）集群，表明这些收益同样适用于 GPU。本文讲解推送式架构、传输流程、线程模型、性能结果，以及如何复现该基准。

## 推送式 KV 传输

### 架构概览

推送式传输改善 TTFT 和解码吞吐量，原因有二：

1. **它消除了拉取模型的串行化**，让生产者和消费者的工作重叠。解码实例在生产者还在计算 KV 时就提前注册自己的目标块。传输在生产者的块一就绪就开始，而不是等一次消费者侧的标识符发现往返之后，从而把这次往返从通往首 token 的路径上移除。
2. **它把传输设置时间移出解码实例。**这些设置——准备 NIXL 描述符并提交传输——在预填充一侧的后台线程上运行，解码实例在延迟敏感的 token 生成阶段不必消耗这些周期。

净效果是解码实例上更低的 TTFT 和更高的输出 token 吞吐量。

推送连接器协调三个角色：提前注册目标块的解码实例；匹配每个请求并发起传输的预填充实例；以及一个专门的后台线程，把 KV 写入从引擎的前向循环中带走。下图展示这些部分如何组合。

![推送式 KV 传输架构概览：解码实例向预填充实例注册自己的块，预填充实例用 NIXL WRITE 把 KV 推送到解码实例。](https://vllm.ai/blog-assets/figures/2026-10-14-nixl-push-connector/push-architecture.png)

推送式 KV 传输架构概览：解码实例向预填充实例注册自己的块，预填充实例用 NIXL WRITE 把 KV 推送到解码实例。

### 实现细节

协议有三个逻辑步骤。

**1. 注册（解码侧）。**当解码实例为一个需要远程预填充的请求分配本地块时，它会准备一份注册信息，描述预填充实例应把 KV 写到哪里：自己的身份和刚刚预留的块位置。在同一引擎步内，worker 把这份注册信息作为一条 NIXL 通知发给预填充实例。由于注册发生在分配时，连接器在预填充实例完成预填充之前就知道了目标块。

**2. 会合（预填充侧）。**来自解码器的注册和生产者侧预填充的完成可能以任意顺序到达，连接器两者都处理。如果注册先到，生产者持有它直到自己的预填充结束。如果预填充先结束，生产者持有该请求的块直到注册到达。后发生的那个事件触发传输。连接器按标识符配对请求，且该匹配考虑了重发的请求，能正确关联被抢占或重试的请求。

**3. 传输（预填充侧）。**请求一旦匹配，生产者建立到解码实例的连接（如果尚不存在）并发起 NIXL WRITE，把 KV 块直接拷贝进解码器已注册的内存，并寻址每个目标张量并行 rank。生产者和消费者可以使用不同的内部块布局。两侧在传输时各自把块位置映射到自己的物理布局，因此两侧的块大小可以不同。每次 WRITE 携带一个完成通知，NIXL 在数据到达后把它递送给解码实例。解码器对这些通知计数（每个向它写入的生产者 rank 一个），只有当全部预期通知到齐后才认为 KV 已接收，此时该请求进入解码。

### 线程模型

推送连接器通过在每个预填充 worker 上使用一个专门的后台传输线程，把模型执行与 KV 传输准备分离。请求开始时，解码主循环分配目标 KV 块并向预填充实例注册，同时预填充主循环计算提示词 KV 缓存。目标注册和提示词 KV 都就绪后，预填充主循环把 KV 块交给后台线程，随即快速回到模型执行。

后台线程建立或复用 NIXL 连接，把请求的 KV 块 ID 映射到内存描述符，把连续块合并成更大的传输区域，并向解码实例提交 NIXL WRITE。NIXL 完成传输后，向解码实例发送完成通知，后者随即开始 token 生成。把描述符准备和传输提交移出延迟敏感的主循环，可以避免这类每请求工作拖延模型执行。下图展示单个请求在这些主循环与后台线程之间的交接。

![单个请求走推送路径的时序图，展示预填充和解码实例上主循环与后台线程的交接。](https://vllm.ai/blog-assets/figures/2026-10-14-nixl-push-connector/push-request-flow.png)

单个请求走推送路径的时序图，展示预填充和解码实例上主循环与后台线程的交接。

### 时序对比：拉取 vs 推送

下图概括了前几节描述的拉取与推送传输流程，并突出它们对 TTFT 的影响。虽然两种模式使用相同的 NIXL 和 EFA/RDMA 数据路径，但拉取在预填充之后执行元数据转发和解码端设置，而推送把解码端设置与预填充重叠。因此，推送把这些操作移出预填充后的关键路径，让解码更早开始。

![通往首 token 路径上拉取与推送模式的时序对比。](https://vllm.ai/blog-assets/figures/2026-10-14-nixl-push-connector/timing-pull-vs-push.png)

通往首 token 路径上拉取与推送模式的时序对比。

两种模式还涉及一个路由权衡。拉取模式允许路由器在预填充完成后再选择解码实例，为负载感知路由和服务质量管理提供更大灵活性。推送模式更早选定解码实例，以便目标端设置能与预填充重叠。作为回报，在可比负载下，预填充实例可以更早释放其 KV 块，因为传输在提示词 KV 和目标注册二者一就绪就开始。

## 性能数据

评估使用 Qwen3-32B 模型，在通过 EFA 连接的 Amazon EC2 P5en 实例上以 1P1D 部署进行。为了单独考察 P→D 传输性能，我们把基准配置为用 `--no-enable-prefix-caching` 禁用前缀缓存。这一配置使解码节点为每个请求从预填充节点取回完整 KV 缓存。否则，重叠的提示词可能复用解码节点的本地缓存、绕过传输，从而产生误导性的对比结果。

下图比较推送与拉取 KV 传输的 TTFT。我们扫描 1k–16k 输入长度和 1–8 QPS 请求速率。在低负载、短提示词下，两种模式表现几乎相同。随着 QPS 和输入长度增长，拉取模式急剧恶化，在 8 QPS、16k 处达到约 1,744 ms。推送模式则保持远低，约 540 ms，降幅约 3 倍。差距的成因是：拉取模式在解码 worker 上、在其引擎循环内同步地内联提交 NIXL 描述符，这项工作会阻塞 token 生成。推送模式把它移到后台线程，离开关键路径。

![通过 EFA 的 Amazon EC2 P5en 实例上 Qwen3-32B 推送与拉取 KV 传输的四联 TTFT 对比。测试配置：1P1D 拓扑，128 输出 token，解码节点禁用前缀缓存。](https://vllm.ai/blog-assets/figures/2026-10-14-nixl-push-connector/ttft-push-vs-pull.png)

通过 EFA 的 Amazon EC2 P5en 实例上 Qwen3-32B 推送与拉取 KV 传输的四联 TTFT 对比。测试配置：1P1D 拓扑，128 输出 token，解码节点禁用前缀缓存。

这张图展示同样条件下的 TPOT。模式与 TTFT 相呼应。轻负载下，推送与拉取接近，约 5.6–5.8 ms。随着负载和输入长度上升，拉取在 4–8 QPS、16k 处爬升到约 10.4 ms，而推送保持在 7 ms 附近。原因是推送把描述符准备和传输提交从解码 worker 上卸载。token 生成从不会被饿到，因此即使在高并发和长上下文下每 token 延迟也保持平稳。

![通过 EFA 的 Amazon EC2 P5en 实例上 Qwen3-32B 推送与拉取 KV 传输的四联 TPOT 对比。测试配置：1P1D 拓扑，128 输出 token，解码节点禁用前缀缓存。](https://vllm.ai/blog-assets/figures/2026-10-14-nixl-push-connector/tpot-push-vs-pull.png)

通过 EFA 的 Amazon EC2 P5en 实例上 Qwen3-32B 推送与拉取 KV 传输的四联 TPOT 对比。测试配置：1P1D 拓扑，128 输出 token，解码节点禁用前缀缓存。

## 如何运行基准

要复现我们的 1P1D 基准配置（一个预填充节点加一个解码节点，使用通过 EFA 连接的 Amazon EC2 P5en 实例），请参考[复现我们的结果](#附录复现我们的结果)指南中的详细说明。指南涵盖环境搭建、启动 vLLM 预填充和解码服务器、运行基准和收集结果。该特性可以在其他受支持的配置上运行，但性能结果会随硬件、模型、负载和网络配置而变化。

## 结论

在这篇文章中，我们展示了基于推送的 KV 连接器如何把预填充计算与解码端块分配及注册重叠，把预填充后的路由器往返和解码端传输设置从关键路径上移除。这降低了 TTFT 和 TPOT，在高请求速率下尤其明显。在通过 EFA 连接的 Amazon EC2 P5en 实例上的 1P1D 部署中，对 Qwen3-32B 基准，推送模式相比拉取模式带来了最高 3 倍的 TTFT 改善和 30% 的 TPOT 改善。结果随负载和配置而异。要使用推送模式，请把预填充和解码两个服务器都配置为使用 `NixlPushConnector` 而不是 `NixlConnector`。

当可以接受较早选定解码节点、且更低 TTFT 是优先事项时，选择推送式连接器。对于需要双向 KV 传输、或为了负载感知路由而把解码实例选择推迟到预填充之后的负载，拉取式连接器仍然是更合适的选择。vLLM 同时支持推送式和拉取式 KV 连接器，用户可以选择最契合自身部署的方式。

作为未来改进，我们正在探索把后台 NIXL 线程模型带到拉取模式连接器上，把 NIXL 设置移出关键路径，让拉取模式负载也能受益于同样的优化；我们已开了一个 pull request（[#45211](https://github.com/vllm-project/vllm/pull/45211)）来探索这件事。

## 相关资源

- [vLLM 分离式服务指南](https://docs.vllm.ai/en/latest/features/disagg_prefill.html)
- [AWS EFA](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/efa.html)
- [推送模式 NIXL KV 连接器](https://docs.vllm.ai/en/latest/design/nixl_kv_push_connector/)

## 致谢

我们感谢 vLLM 社区对维护这一特性的支持。

## 附录：复现我们的结果

拓扑为两台 p5en GPU 节点（预填充在 `:8100`，解码在 `:8200`），启用 EFA，外加第三台较小的节点运行代理和基准客户端。本文附带三个脚本：[`serve_pd.sh`](https://vllm.ai/assets/repro/2026-10-14-nixl-push-connector/serve_pd.sh) 以任一模式启动任一端，[`run_sweep.sh`](https://vllm.ai/assets/repro/2026-10-14-nixl-push-connector/run_sweep.sh) 驱动扫描，[`cleanup.sh`](https://vllm.ai/assets/repro/2026-10-14-nixl-push-connector/cleanup.sh) 负责全部拆除。[`plot_push_vs_pull.py`](https://vllm.ai/assets/repro/2026-10-14-nixl-push-connector/plot_push_vs_pull.py) 从结果 JSON 重新绘制上面两张图。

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
fi_info -p efa            # verify the EFA provider is present
```

两台 GPU 节点必须能在 `8100`/`8200` 以及 NIXL 边带通道（`5600`）上互通。

### 2. 安装 vLLM 和 NIXL

在两台 GPU 节点上：

```
python3.12 -m venv ~/vllm_env && source ~/vllm_env/bin/activate
pip install --upgrade pip
pip install vllm==0.29.0      # any build that includes the NIXL push connector
pip install nixl==1.4.1       # NIXL with the libfabric/EFA backend
```

在代理节点上（不需要 GPU 运行时）：

```
pip install vllm aiohttp fastapi uvicorn pandas datasets
```

### 3. 下载模型

```
export HF_HOME=/shared/huggingface     # a large shared volume
hf download Qwen/Qwen3-32B
```

### 4. 启动 P/D 对

在每台 GPU 节点上各运行一次 `serve_pd.sh`。两种模式之间唯一的差别是 `kv_connector`：拉取用 `NixlConnector`，推送用 `NixlPushConnector`。端口、engine ID、角色和 rank 保持不变。

```
# on the prefill node
PREFILL_IP=<PREFILL_IP> DECODE_IP=<DECODE_IP> ROLE=prefill MODE=pull ./serve_pd.sh
# on the decode node
PREFILL_IP=<PREFILL_IP> DECODE_IP=<DECODE_IP> ROLE=decode  MODE=pull ./serve_pd.sh
```

在预填充一侧展开为：

```
vllm serve Qwen/Qwen3-32B --served-model-name Qwen --dtype bfloat16 \
  --tensor-parallel-size 8 --max-model-len 32768 --max-num-seqs 8 --port 8100 \
  --kv-transfer-config '{"kv_connector":"NixlConnector","kv_buffer_device":"cuda",
    "kv_role":"kv_producer","engine_id":"prefill-engine-001","kv_rank":0,
    "kv_parallel_size":2,"kv_connector_extra_config":{"backends":["LIBFABRIC"]}}'
```

解码服务器额外加 `--no-enable-prefix-caching`，它迫使每个请求都从预填充取回完整 KV——这正是我们要测量的。若开启缓存，重叠的提示词会命中解码节点的本地缓存、跳过 P->D 传输，给出误导性的数字。做基准前等待两个 `/health` 端点都返回 200。

### 5. 运行扫描

基准脚本位于 [#57567](https://github.com/vllm-project/vllm/pull/57567)；它会选择与模式匹配的代理（拉取用 `disagg_proxy_demo.py`，推送用 `disagg_proxy_pushconnector_demo.py`），并用 `vllm bench serve` 驱动。

```
git clone https://github.com/vllm-project/vllm.git ~/vllm && cd ~/vllm
git fetch origin pull/57567/head:pd-bench && git checkout pd-bench
export VLLM_SRC=~/vllm

VLLM_SRC=~/vllm PREFILL_IP=<PREFILL_IP> DECODE_IP=<DECODE_IP> \
  MODE=pull ./run_sweep.sh
```

然后停掉两台服务器，在每台节点上以 `MODE=push` 重新执行第 4 步，再以 `MODE=push` 重跑扫描。推送模式还需要预填充实例的 NIXL 坐标（`PREFILL_ENGINE_ID`、`PREFILL_KV_HOST`、`PREFILL_SIDE_CHANNEL_PORT`、`PREFILL_TP_SIZE`、`PREFILL_PP_SIZE`），以便代理告诉解码节点去哪里注册；`run_sweep.sh` 会按上面使用的默认值自动填入。两次运行要保持 `QPS_LIST`、`INPUT_LENS` 和 `OUTPUT_LENS` 完全一致，并确保 `PREFILL_TP_SIZE` 与预填充服务器的实际张量并行大小相符。

`results/` 中保存着 `<mode>_qps<q>_in<in>_out<out>_iter<i>.json`（以及 `.log`），含每次运行的 TTFT、ITL、吞吐量和端到端延迟。重绘两张图：

```
python plot_push_vs_pull.py --results-dir ./results --metric ttft
python plot_push_vs_pull.py --results-dir ./results --metric tpot
```

### 故障排查

- **第一个请求一来服务器就崩溃**——模式与连接器不匹配。拉取需要 `NixlConnector`；推送需要 `NixlPushConnector`，P 和 D 两端都要。
- **`Backend 404: model ... does not exist`**——`SERVED_MODEL_NAME` 与服务器的 `--served-model-name`（`Qwen`）不一致。
- **代理就绪超时**——确认所选模式的代理存在于 `$VLLM_SRC/examples/disaggregated/disaggregated_serving/` 下，且 P 和 D 的 `/health` 都返回 200。
- **NIXL 握手或传输错误**——检查 EFA（`fi_info -p efa`）、边带端口（`5600`）在 P 和 D 之间是否开放，以及 `PREFILL_TP_SIZE` 是否与预填充服务器的张量并行大小相符。

### 清理

```
./cleanup.sh proxy      # on the proxy / benchmark driver node
./cleanup.sh server     # on each GPU node
```

然后按照 AWS EC2 用户指南终止这些实例。
