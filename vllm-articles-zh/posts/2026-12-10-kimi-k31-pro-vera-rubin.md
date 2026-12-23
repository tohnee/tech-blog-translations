---
title: "在 NVIDIA Vera Rubin 上优化 Kimi K3.1 Pro：吞吐最高达 GB300 的 8 倍"
title_en: "Optimizing Kimi K3.1 Pro on NVIDIA Vera Rubin: Up to 8× the Throughput of GB300"
date: 2026-12-10
source: https://vllm.ai/blog/2026-12-10-kimi-k31-pro-vera-rubin
crawled: 2026-12-22
translated: 2026-12-22
---

# 在 NVIDIA Vera Rubin 上优化 Kimi K3.1 Pro：吞吐最高达 GB300 的 8 倍

> 原文：[Optimizing Kimi K3.1 Pro on NVIDIA Vera Rubin: Up to 8× the Throughput of GB300](https://vllm.ai/blog/2026-12-10-kimi-k31-pro-vera-rubin) · vLLM 博客

作者：NVIDIA、Inferact 和 vLLM 团队

[#hardware](https://vllm.ai/blog/tags/hardware)[#performance](https://vllm.ai/blog/tags/performance)[#models](https://vllm.ai/blog/tags/models)

![](https://vllm.ai/blog-assets/figures/2026-12-09-kimi-k31-pro-vera-rubin/hero.png)

## TL;DR

在 [SemiAnalysis AgentX](https://inferencex.semianalysis.com/infx/inference/kimi-k31-pro?g_model=Kimi-K3.1-Pro&g_engine=vllm&i_seq=agentic-traces) 上，vLLM 配合 Dynamo 在 NVIDIA Vera Rubin NVL72 上服务 Kimi K3.1 Pro，相同交互性下每 GPU 吞吐最高达 NVIDIA GB300 NVL72 的 **8.08 倍**：每用户 238 tokens/s 时每 GPU 103.5K tokens/s。峰值吞吐达到**每 GPU 175.8K tokens/s**，单请求运行在**每用户 885 tokens/s**。

本文介绍这些结果背后的优化：

- **为每个阶段选对并行方式。** 预填充和解码各有自己的布局，并随负载变化。预填充在低延迟时用 TP8 + DCP8，高吞吐时对稠密权重用 DEP 加分布式权重数据并行（DWDP），使 DEP 能装进 8 块 GPU 并为 KV 腾出内存。解码在低并发用 TP16 + DCP16，高并发用混合 DP8 × (TP4 + DCP4) 加宽 EP。
- **均衡的 rank 与更多 KV 容量。** 数据并行负载均衡器（DPLB）——包括 NVIDIA Dynamo 路由器中的上下文感知路由和 vLLM 调度器中的逐步时间预算——让锁步的 DEP 预填充 rank 保持负载均匀。DWDP 与 HBM KV 池协同发力：DWDP 为每块预填充 GPU 释放 58 GiB HBM，该池把它连同解码富余一起变成与主机 DRAM 共享的全局 Mooncake KV 存储。两者合计增加 2,752 GiB（+15%），并在最大吞吐下把前缀缓存命中率保持在 95.5%。
- **接近光速的内核。** 为 NVIDIA Rubin 重建的延迟专用解码路径使 batch-1 解码步快 1.57 倍，Rubin 本地化的 MegaMoE 和持久 KDA 解码内核使高 batch MoE 层最高快 2.8 倍、KDA 解码快 3.8 倍。

![图 1. SemiAnalysis InferenceX，每 GPU 总 tokens/s 对 P90 交互性，NVIDIA Vera Rubin NVL72 对 GB300 NVL72，均运行 Dynamo vLLM。](https://vllm.ai/blog-assets/figures/2026-12-09-kimi-k31-pro-vera-rubin/figure-1.png?v=3)

图 1. SemiAnalysis InferenceX，每 GPU 总 tokens/s 对 P90 交互性，NVIDIA Vera Rubin NVL72 对 GB300 NVL72，均运行 Dynamo vLLM。

## 为每个阶段选对并行方式

Kimi K3.1 Pro 是一个 2.78T 参数的 MoE，每 token 约 105B 激活参数，93 层按约 3:1 混合 Kimi Delta Attention（线性）与稀疏注意力。

低并发时，每步延迟决定速度，因此每个请求被摊到多块 GPU 上。高并发时，每 token 的专家权重字节和 KV 内存决定吞吐。预填充与解码也不同，因此各有自己的布局。

### 预填充

低并发时预填充用 **TP8 + DCP8**，高吞吐时用 **带 DWDP 的 DEP8 或 DEP16**。

#### 高吞吐：DEP + DWDP

高负载下，每 GPU 同样 8K 新 token 时，DEP 预填充比 TP8 + DCP8 快约 1.5 倍。数据并行让每块 GPU 拿到完整请求，因此稠密层不需要集合通信，每个内核都能拿到大而独立的工作。

DEP 有两个代价。一是内存：朴素 DEP8 装不下。每块 GPU 要持有其路由专家份额（约 180 GiB）外加一整份 68 GiB 的稠密权重，加载时就会内存不足。二是锁步：DEP16 装得下，但它的 16 个 rank 在每个 MoE 层都要同步，最慢的 rank（上下文更长或专家 token 更多的那个）决定整组的节奏。

我们用分布式权重数据并行（DWDP）解决内存代价，该方法由 [TensorRT LLM](https://nvidia.github.io/TensorRT-LLM/latest/blogs/tech_blog/blog19_DWDP_Distributed_Weight_Data_Parallelism_for_High_Performance_LLM_Inference_on_NVL72.html) 开发。每块 GPU 只保留稠密权重的一个分片，其余提前两层经 NVIDIA NVLink 从同伴处获取。路由专家仍留在专家并行上，因为复制它们每层要搬运太多数据。DWDP 适合 Rubin：NVL72 机架的全部 72 块 GPU 共享一个 NVLink 域，预填充块也足够长，可以把拷贝藏在计算之后。

DWDP 带来两样东西，见图 2：

- **DEP 装进 8 块 GPU。** 没有 DWDP 时，能装下的最小 DEP 预填充组是 16 块 GPU。有了它，DEP8 就装得下，因此可以按 8 块 GPU 为步长增加预填充容量，以匹配 P/D 分离中的解码速率。更小的组也意味着锁步的 rank 更少，路由器获得更多独立的预填充队列。
- **更多 KV 内存。** 在 DEP16 上，DWDP 把每 GPU KV 缓存从 71 GiB 提升到 129 GiB。释放的 HBM 还让全局 KV 存储扩展到主机 DRAM 之外（见下文 HBM KV 池一节）。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/k31r-figure-2.html?v=2)

哪种布局胜出取决于负载。中等并发时，两个 DEP8 + DWDP8 组胜过一个 DEP16 组，因为等待最慢 rank 的时间更少。最大吞吐时，同时活跃的会话多得多，每个会话的上下文都必须在轮次之间保持缓存。此时 KV 容量成为瓶颈，因此空闲 HBM 最多的 DEP16 + DWDP16 胜出。

#### 低延迟：TP8 + DCP8

低并发时，一次只有少量提示词到达，预填充吞吐不是瓶颈；重要的是每个提示词多快完成。DEP 会让每个提示词跑在单块 GPU 上，而 TP8 + DCP8 把它摊到全部 8 块上，TTFT 低于 DEP。

### 解码

最佳解码布局取决于负载。图 3 展示了每 GPU 请求数增长时各布局的解码步耗时：低于约每 GPU 1.5 个请求时 TP16 + DCP16 最快，高于它时是宽 EP 的混合 DP8 × (TP4 + DCP4)。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/k31r-figure-3.html?v=2)

- **低于每 GPU 1.5 个请求：TP16 + DCP16。** TP 切分矩阵运算，DCP 按位置切分每个请求的已缓存上下文，因此每块 GPU 每步只读取 1/16 的权重和上下文。在每 GPU 1/4 个请求或更少时，它比 DP 布局快 2–3.5 倍。
- **高于每 GPU 1.5 个请求：带 EP32 的混合 DP8 × (TP4 + DCP4)。** DP 把请求分配给四卡一组。组内 TP4 和 DCP4 切分稠密工作和每个请求的上下文，MoE 层则在整个解码引擎内路由 token。DP 布局在每 GPU 最多 4 个请求时保持在 13–16 ms 的平台期，因为锁步 rank 无论持有多少行都会读取其全部专家。EP32 读取的专家字节是 EP16 的一半（每 GPU 44.6 对 89.1 GiB），因此在每 GPU 2 到 16 个请求时快 2 ms，并且每 GPU 能容纳 36 个请求而不是 26 个。
- **为什么不用纯 DEP。** DEP16 和 DEP32 与混合布局相差 1–2 ms 以内，但每块 GPU 都要保留一整份 68 GiB 的非专家权重。混合布局把它们分摊到 4 块 GPU 上，每 GPU 多出 51 GiB KV，每步读取的稠密字节减少 4 倍，并把每个引擎的锁步 rank 从 32 个减到 8 个。

## 引擎：均衡的 rank 与更多 KV 容量

### 数据并行负载均衡（DPLB）

数据并行的预填充 rank 锁步前进，因此每步持续到其最繁忙的 rank 结束为止。在真实的智能体工作负载上，提示词从几千新 token 到数万 token 不等；各 rank 的 token 数已经相当接近（最繁忙/均值在 1.10 以内），但长上下文注意力工作量并不均衡。DPLB 在两个层面做均衡。

**Dynamo 路由器中的上下文感知路由。** 路由器同时选择预填充实例和 DP rank，把每个请求发到预计最快完成的地方——依据其未缓存 token 数、其在已缓存上下文上的注意力开销以及该处已排队的工作。在匹配节点的 C512 下，这带来 +7% 吞吐，P90 TTFT 降低 13%、P99 TTFT 降低 45%。

**vLLM 调度器中的逐步时间预算。** 每个 rank 的步长由预估时间而非 token 数封顶，长提示词排在最后调度。在 DEP16 的服务内 A/B 测试中，这把每步等待最繁忙 rank 的时间占比从 30.0% 降到 24.5%，预填充吞吐提升 10–14%。

### HBM KV 池：把空闲 HBM 当作额外 KV 容量

在最大吞吐点，起约束作用的限制是 KV 存储容量而非算力。智能体会话在轮次之间空闲，每个会话的上下文（常常超过 100K token）必须在整个间隙保持缓存，下一轮才能命中前缀缓存。同时运行的会话越多，必须保持缓存的上下文就越多。一旦超出存储容量，上下文会在下一轮之前被逐出，命中率下降，每次未命中都变成长上下文重预填充，从新工作中抢占预填充时间。超过这个点之后，增加并发反而降低吞吐。

已缓存上下文放在一个覆盖每层托盘主机 DRAM 的全局 Mooncake 池中，因此任何预填充 rank 都能经 RDMA 加载任何会话的前缀。每层托盘的主机 DRAM 是固定的，但 GPU 留有未用的 HBM：DEP16 + DWDP16 留出的预填充 HBM 最多（图 2），解码也保有超出其运行请求所需 KV 的富余。我们把 [MiniMax M3.1 Flash 工作中的 HBM KV 池](https://juntian777.github.io/optimize-vllm/m31f-hbm-pool/)扩展到 K3.1 Pro：每块预填充和解码 GPU 把服务不需要的 HBM 作为一个 HBM 分片交给 Mooncake，与主机 DRAM 一起加入同一个全局池。在 C2176 下，这些分片增加 2,752 GiB（每块预填充 GPU 42 GiB、每块解码 GPU 44 GiB），在 17,824 GiB 主机 DRAM 之上再加 15%，实测一小时内前缀缓存命中率保持 95.5%。

## 接近光速的内核

低 batch 时，解码步是一长串短内核和跨 GPU 同步，因此低延迟工作的重点是消除启动、同步和串行依赖。高 batch 时，MoE 层和 KDA 解码占主导，那里的工作是搬运更少的字节，并让它们留在读取它们的 die 上。

### 低延迟：专用解码路径

我们从 vLLM 既有的专用解码后端出发，它把每步作为单个 CUDA graph 运行，内含 PDL 链接的 CuTe DSL 内核和内核内跨 GPU 通信。在此之上，我们的内核改动使解码步 **batch 1 下快 1.57 倍**、**batch 10 下快 3.2 倍**（图 4）。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/k31r-figure-4.html?v=2)

我们为加速低延迟解码步所做的改动

- **为 Rubin 重新调优，重叠更细。** 每个内核的派发表都针对 Rubin 的 SM 数调优，许多原本要等整个内核结束的交接现在改用细粒度信号，因此每个内核在数据到达时即启动：KDA 头在前一个 MoE 尾部收尾时流入其权重，o-proj 从头的输出开始，专家在路由落定后立即开始。
- **Rubin MoE 专家内核。** 为 Rubin 打造的专家内核，激活已融合在内。共享专家在路由专家的路径之外运行，两者重叠执行而不是前后排队。
- **融合 KDA 头。** KDA 的投影和递归作为一个内核运行在线程块集群上，递归状态每步写一次，而不是每个草稿 token 写一次。
- **分片验证。** 草稿 token 在每块 GPU 的词表分片上验证，因此从不在 GPU 间收集全词表 logits。
- **与合并并行的稀疏注意力。** 跨 GPU top-k 合并是一次单独的 NVLink 多播，稀疏注意力在合并仍在途中时就在每块 GPU 的本地候选上启动。

### 高吞吐：Rubin 本地化的 MegaMoE 与 KDA 解码

高 batch 时，MoE 层在 EP16 下比基线快 1.8 倍、EP32 下快 2.8 倍，KDA 解码快 3.8 倍（图 5）。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/k31r-figure-5.html?v=2)

MoE 与 KDA 解码内核是如何变快的

**MoE（MegaMoE）。** 我们在 FlashInfer 的 MegaMoE 之上构建，它把 token 分发、路由专家和 combine 放在一个持久内核中运行。我们让它的通信更轻（用对称内存 arena 替代 NVSHMEM，每步交换的专家规模缩小 32 倍），加深了分发流水线，按形状调优 tile，并把输入归一化折入 combine；输出保持逐位一致。该内核还具有 die 感知。每块 Rubin GPU 有两个 die，从本地 die 读取 HBM 约为 18 TB/s，而权重条带化分布在两个 die 上时约为 13 TB/s。我们把每个专家的权重放在一个 die 上，并只在那个 die 的 SM 上运行其 tile，在 EP16 解码规模下把 MoE 内核时间削减 16–18%。

**KDA 解码。** 我们不再用 Triton 验证加单独的提交内核，而是运行一个持久内核，每个 SM 循环处理（请求，头）对。对每一对，它读取 64 KiB 的 FP32 状态，折入上一步接受的 token，写入检查点，求解 8×8 delta 规则方程组，并应用 RMSNorm、门和 MXFP8 量化。仅持久内核就把一层的耗时从 162.3 µs 降到 42.7 µs。

## 致谢

这项工作由 NVIDIA 的 Wei Zhao 主导，Inferact 团队共同参与。我们感谢 Moonshot AI 开源 Kimi K3.1 Pro，感谢 NVIDIA 提供 Vera Rubin NVL72 系统的访问以及在 Dynamo 和 Rubin 内核上的工程支持，感谢 SemiAnalysis 提供 AgentX 基准和 InferenceX 结果。
