---
title: "在弹性专家并行中实现近零停机扩缩容"
title_en: "Achieving near-zero-downtime scaling in Elastic Expert Parallelism"
date: 2026-10-19
source: https://vllm.ai/blog/2026-10-19-elastic-ep-near-zero-downtime
crawled: 2026-12-22
translated: 2026-12-22
---

# 在弹性专家并行中实现近零停机扩缩容

> 原文：[Achieving near-zero-downtime scaling in Elastic Expert Parallelism](https://vllm.ai/blog/2026-10-19-elastic-ep-near-zero-downtime) · vLLM 博客

作者：Itay Alroy（NVIDIA）

[#large-scale-serving](https://vllm.ai/blog/tags/large-scale-serving)[#elastic-ep](https://vllm.ai/blog/tags/elastic-ep)[#expert-parallelism](https://vllm.ai/blog/tags/expert-parallelism)[#moe](https://vllm.ai/blog/tags/moe)[#nixl](https://vllm.ai/blog/tags/nixl)[#cuda-graphs](https://vllm.ai/blog/tags/cuda-graphs)

传统上，更改一个 vLLM 服务的 GPU 数量，需要增删整个模型副本，或者以不同的 GPU 数重启引擎。随着模型越来越大，每个副本需要的 GPU 越多，按副本扩缩容就会以越来越大的步进增删 GPU。为把 DeepSeek V4 Pro 从 16 卡扩到 20 卡 GB200 而重启 vLLM，服务会中断 **197 秒**（细节见[性能一节](#deepseek-v4-pro-上的性能)），这些昂贵的 GPU 在此期间空占着却不产出 token。

在[第一篇 Elastic EP 文章](https://vllm.ai/blog/2026-05-14-elastic-expert-parallelism)中，我们展示了 vLLM 如何在不停机的情况下，从一个运行中的 DEP 部署（数据并行注意力 + 专家并行 MoE）中增删 GPU。虽然避免了重启，但在重新配置期间服务仍然会中断：我们要初始化新的 worker、准备扩展后的通信组、加载模型权重，并重复内核预热和 CUDA graph 捕获。在我们的 DeepSeek V4 Pro 基准中，从 16 卡扩到 20 卡时这个中断持续 **100 秒**，缩回 16 卡时为 **56 秒**（完整细节见[性能一节](#deepseek-v4-pro-上的性能)）。

本文介绍异步准备与 [NIXL EP](https://github.com/ai-dynamo/nixl/blob/main/examples/device/ep/README.md) 如何让 Elastic EP 的重新配置达到近零停机。在同一个基准中，我们把停机时间降到了**从 16 卡扩到 20 卡的 0.82 秒**和**缩回 16 卡的 1.96 秒**，几乎不影响服务性能地自由扩缩。

## 让拓扑准备与服务重叠

我们把 vLLM 的重新配置流程重组为两个阶段：后台准备和一个简短的提交（commit）。现有 worker 用独立的后台线程准备并预热目标通信、传输模型权重、并与加入的 worker 同步执行相关信息（如自动调优结果），同时继续用当前的通信组和 CUDA graph 服务请求。并行地，加入的 worker 完成初始化、接收模型权重、准备自己的通信与 GPU 执行。提交阶段里，vLLM 短暂暂停各调度器，激活准备好的拓扑，然后恢复服务。这些改动来自[异步准备](https://github.com/vllm-project/vllm/pull/47288)和 [prepare/commit 优化](https://github.com/vllm-project/vllm/pull/51885)。

准备涵盖四项主要任务：

1. **初始化加入的 worker。** 启动其进程，为模型和执行分配存储。
2. **准备通信。** 建立目标通信组并扩展 EP communicator。
3. **传输模型权重。** 通过 NVLink 或 RDMA 把所需权重从现有 worker 传给加入的 worker。
4. **准备执行。** 在加入的 worker 上完成所需的编译、内核预热、调优设置与 CUDA graph 构建。

提交阶段之后，异步的专家并行负载均衡（EPLB）允许新 worker 先开始处理注意力，同时现有 worker 处理专家计算，EPLB 再在后台把专家重新分布到扩展后的组上。

主要挑战在于，准备通信与 GPU 执行时不能牵连或干扰正在服务请求的 worker。

## 原地扩展 EP 通信

在 NIXL EP 之前，vLLM 中可用的 EP 通信后端采用固定成员制：每个实例都是为一组特定 rank 创建的。增删 rank 需要新实例。即使该实例能在后台创建，仍有两个问题。

第一，新旧实例需要各自独立的通信缓冲区和其他资源，包括内存注册、IPC 句柄和 RDMA 队列对（QP）。让两个实例同时存活会增加通信内存占用，并且需要重复设置而不是复用现有资源。

第二，切换 EP communicator 会改变 EP 通信内核使用的缓冲区与通信状态。这会使先前捕获的 CUDA graph 失效，必须重新捕获才能恢复服务。那需要在所有保留的 worker 上，为许多 batch 形状重复预热与 graph 构建。在我们的 DeepSeek V4 Pro 基准中，即便有异步准备，把预热与 graph 重捕获放在提交阶段执行，仍导致扩容时 **58 秒**、缩容时 **44 秒**的服务暂停。

为解决这些问题，我们设计了 **NIXL EP**，一个为 Elastic EP 量身打造的 EP 通信库。它原地增删 rank，复用同一个 NIXL agent、缓冲区和连接。新对端可以在现有 worker 继续服务时接入，只有加入的对端需要新的连接与注册。NIXL EP 还让已捕获的 EP dispatch 与 combine 条目在重新配置后保持有效，使保留的 worker 能复用现有 CUDA graph。

准备期间，vLLM 的后台线程连接加入的对端但不激活它们。提交阶段再激活准备好的对端，无需替换 communicator。

![同一个 NIXL EP communicator 从当前活跃组推进到已连接但未激活的加入对端，再在提交时激活目标组。](https://vllm.ai/blog-assets/figures/2026-10-05-elastic-ep-near-zero-downtime/figure02-nixl-ep-lifecycle.png)

同一个 NIXL EP communicator 从当前活跃组推进到已连接但未激活的加入对端，再在提交时激活目标组。

*图 1. 连接并激活新的 EP 对端。绿色 rank 处于活跃状态；灰色 rank 已连接但被屏蔽。提交阶段激活新对端时，不替换 agent 或缓冲区。*

vLLM 仍然会为目标拓扑创建新的 DP 协调组和 EPLB 组，**但它们的通信发生在被捕获的模型前向之外**，因此切换到它们不会使 CUDA graph 失效。

## 保留现有 worker 上的 CUDA graph

CUDA graph 录制 GPU 操作，让 vLLM 不必每次都从 CPU 重新 launch 每个操作就能重放一次前向。被捕获的内核节点包含它的 launch 配置和参数值，包括指向输入输出张量的指针。重放之间内存内容可以变化，但录制下的指针必须保持有效。这些要求是 [CUDA graph 执行契约](https://docs.pytorch.org/docs/2.14/notes/cuda.html#cuda-graphs)的一部分。

vLLM [为不同的 batch 形状和执行模式捕获不同的 graph](https://docs.vllm.ai/en/latest/design/cuda_graphs/)，并在每次捕获前运行预热前向。

保留已捕获的 CUDA graph，不只是让 communicator 对象活着。NIXL EP 还让内核 launch 配置、graph 可见的通信参数以及输入输出张量地址在重新配置前后保持稳定。它的内核从可以原地更新的设备状态中读取活跃组成员。

我们还改造了 vLLM，使周边计算内核的被捕获参数、launch 配置和输入输出张量地址在重新配置前后保持稳定：

- 我们复用保留 worker 的 fused-MoE 执行对象，而不是为不同的活跃 EP 规模重建它们。
- 我们让 graph 可见的 workspace 与 dispatch 输出的地址和布局在重新配置前后保持稳定，使被捕获的专家内核可以继续使用它们。Dispatch 输出同时是专家计算的输入；如果它们的地址或布局随 EP 规模改变，被捕获的专家内核仍会使用旧的指针和偏移。
- 我们保留专家路由张量的底层存储，并原地更新映射。这让 EPLB 能改变映射内容而不移动被捕获内核使用的张量。

这些改动合在一起，让保留的 worker 在扩容和缩容之后都能[复用现有 CUDA graph](https://github.com/vllm-project/vllm/pull/54985)。

## 独立准备加入的 worker

现有 worker 有需要保留的 graph。加入的 worker 没有。

加入的 worker 通常通过运行带 EP dispatch 和 combine 的模型前向、并与其他 worker 交换 batch 信息来完成准备。这些步骤需要其他 worker 参与，而现有 worker 正在当前拓扑上服务真实请求。

NIXL EP 让每个加入的 worker 在预热与 graph 准备期间临时屏蔽所有远端 EP 对端。EP 通信中只有该 worker 的本地 rank 处于活跃状态。我们还修改了 vLLM，让这些准备过程不等待来自其他 worker 的 DP batch 信息。这样，加入的 worker 无需现有 worker 参与就能跑 dummy batch 并捕获 CUDA graph。

![现有 worker 以当前对端活跃、加入对端屏蔽的状态服务。每个加入的 worker 在本地预热和 graph 捕获期间只让自己活跃，屏蔽包括其他加入 worker 在内的所有远端对端。](https://vllm.ai/blog-assets/figures/2026-10-05-elastic-ep-near-zero-downtime/figure04-independent-capture.png)

现有 worker 以当前对端活跃、加入对端屏蔽的状态服务。每个加入的 worker 在本地预热和 graph 捕获期间只让自己活跃，屏蔽包括其他加入 worker 在内的所有远端对端。

*图 2. 绿色 rank 在 EP 通信中活跃；灰色 rank 被屏蔽。现有 worker 一起服务，而每个加入的 worker 为准备屏蔽所有远端 EP 对端。*

捕获完成后，NIXL EP 可以重新激活对端而不使 graph 失效。加入的 worker 在作为扩展后的一员开始服务时，复用它们本地捕获的 graph。

## DeepSeek V4 Pro 上的性能

本节所有实验都在 GB200 GPU 上运行 [DeepSeek V4 Pro](https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro/tree/b5968e9190ef611bbf34a7229255be88a0e937c1)，TP=1，DP/EP 规模为 16 和 20。模型权重预先以 safetensors 格式下载到共享 Lustre 存储，用默认的 `--load-format auto` 加载。测量时内核编译缓存（Triton、TileLang 和 FlashInfer）均已热身。

### 扩容与缩容计时

下表展示哪些阶段在服务暂停期间运行，哪些在现有 worker 继续服务的后台运行。

| 阶段 | A：阻塞 | B：异步准备 | C：异步准备 + graph 复用 |
| --- | --- | --- | --- |
| 初始化加入的 worker | 服务暂停 | 后台 | 后台 |
| 准备目标通信 | 服务暂停 | 后台 | 后台 |
| 传输模型权重 | 服务暂停 | 后台 | 后台 |
| 加入 worker 上的预热与 graph 捕获 | 服务暂停 | 服务暂停 | 后台 |
| 现有 worker 上的预热与 graph 捕获 | 服务暂停 | 服务暂停 | 不需要（现有 graph 保持有效） |
| 激活目标拓扑 | 服务暂停 | 服务暂停 | 服务暂停 |

配置 C **仅由 NIXL EP 支持**。

- **停机时间（downtime）：**观察到的服务中断，即进行中的请求停止推进、新请求不被接纳的时间。
- **总时间：**完整扩缩操作（包括准备）的持续时间。

两项时长分开测量。

| 指标 | A：阻塞 | B：异步准备 | C：异步准备 + graph 复用 |
| --- | --- | --- | --- |
| 16 到 20 GPU：停机时间 | 99.62 s | 58.04 s | **0.82 s** |
| 20 到 16 GPU：停机时间 | 56.25 s | 44.07 s | **1.96 s** |
| 16 到 20 GPU：总时间 | 99.72 s | 97.27 s | 92.34 s |
| 20 到 16 GPU：总时间 | 56.21 s | 51.46 s | 9.32 s |

所有配置都通过了数值正确性检查，包括对每个加入 worker 的检查。

### 在增加 GPU 的同时维持 SLO

我们先在 16 卡上服务 DeepSeek V4 Pro，然后把输入请求速率从约 8 逐步升到每秒 16 个。我们把同一段 11,391 个请求的场景回放到三个部署上：一个保持 16 卡，一个以 20 卡重启，一个用 Elastic EP 加 NIXL EP 扩到 20 卡。服务级别目标（SLO）是滚动 p95 首 token 时间低于 5 秒。

![Elastic EP 在整个场景中保持在 SLO 之下。准备期间，其服务性能与静态 16 GPU 部署相当；扩容之后，与恢复后的 20 GPU 部署相当。](https://vllm.ai/blog-assets/figures/2026-10-05-elastic-ep-near-zero-downtime/figure00-pytorch-slo.png)

Elastic EP 在整个场景中保持在 SLO 之下。准备期间，其服务性能与静态 16 GPU 部署相当；扩容之后，与恢复后的 20 GPU 部署相当。

*图 3. 请求负载上升下的端到端服务。曲线为 30 秒滚动 p95 结果，失败请求被赋予 30 秒罚时而非实测 TTFT。*

- Elastic EP 完成了全部 11,391 个请求，并在整个场景中保持在 SLO 之下。
- 准备期间，Elastic EP 的服务性能与静态 16 GPU 部署相当，后台准备没有带来可见的退化。
- 扩容之后，Elastic EP 的性能与恢复后的 20 GPU 部署相当，扩容后没有可见退化。

## 试用 Elastic EP

后台准备、CUDA graph 复用和加入 worker 的独立 graph 捕获，如今都已包含在最新的 [vLLM](https://pypi.org/project/vllm/) 和 [NIXL](https://pypi.org/project/nixl/) 版本中。用 pip 安装即可开始使用 Elastic EP。

完整用例见 [vLLM Elastic EP 测试中的 `cuda_graphs_heavy_nixl_ep` 用例](https://github.com/vllm-project/vllm/blob/v0.30.0/tests/distributed/test_elastic_ep.py#L224)。该示例包括服务器配置和扩缩 API 调用，它一边发送请求一边从两卡扩到四卡再缩回，检查准备期间的服务和每次变更前后的模型精度。

## 接下来的工作

### 用 Dynamo Snapshot 恢复热身 worker

我们已经有效解决了长时间的服务中断。下一个挑战是让新容量更早就绪。我们计划集成 [Dynamo Snapshot](https://developer.nvidia.com/blog/nvidia-dynamo-snapshot-fast-startup-for-inference-workloads-on-kubernetes/)，让加入的 worker 恢复已初始化的进程与 CUDA 状态，而不是重复编译、内核预热、graph 构建等启动工作。

目标拓扑的通信必须单独准备，因为它不从快照恢复。从 checkpoint 存储恢复大模型权重可能主导恢复时间，所以我们打算保留 Elastic EP 从现有 worker 出发的 GPU 到 GPU 权重传输。

### 用 NIXL EP 达到业界领先的 EP 通信

我们的目标是用 NIXL EP 达到业界领先的 dispatch 与 combine 性能，同时保持对 Elastic EP 和容错的完整支持。即将推出的 NIXL EP 性能更新是迈向这一目标的下一步（见 [NIXL EP 路线图 RFC](https://github.com/ai-dynamo/nixl/issues/2383)）。

### 将 Elastic EP 接入 Dynamo 与 llm-d 编排

引擎层能力就位之后，下一步是让编排器的自动扩缩器使用 Elastic EP。这项集成工作已在 vLLM、Dynamo 和 llm-d 社区中展开。

这些工作包括 [vLLM 的外部负载均衡器工作](https://github.com/vllm-project/vllm/pull/43202)和 [Dynamo 的 Elastic EP 提案](https://github.com/ai-dynamo/dynamo/issues/13121)。

如果你在大规模运行推理，我们鼓励你试用 Elastic EP 并分享你的负载与运维需求。如果你构建推理基础设施，欢迎为 vLLM Elastic EP 和 NIXL EP 做贡献。让 Elastic EP 跑进生产环境吧。

## 致谢

- Red Hat 的 Tyler Michael Smith 和 Sage Moore，感谢他们在整个工作中的宝贵反馈与细致评审。
- Linoy Geva（NVIDIA），感谢她在准备期间服务性能方面的工作。
- 整个 NIXL 团队，感谢他们在 NIXL EP 上的投入。
- Tzu-Ling Kan、Julien Mancuso 以及整个 Dynamo 团队，感谢他们为在 Dynamo 中支持 Elastic EP 所做的努力。
