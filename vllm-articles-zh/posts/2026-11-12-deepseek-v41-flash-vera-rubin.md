---
title: "DeepSeek-V4.1-Flash 登上 Vera Rubin NVL72：对比 GB300 NVL72 达 58 倍吞吐，每用户 387 tokens/s"
title_en: "DeepSeek-V4.1-Flash on Vera Rubin NVL72: 58x Throughput vs. GB300 NVL72 at 387 tokens/s"
date: 2026-11-12
source: https://vllm.ai/blog/2026-11-12-deepseek-v41-flash-vera-rubin
crawled: 2026-12-22
translated: 2026-12-22
---

# DeepSeek-V4.1-Flash 登上 Vera Rubin NVL72：对比 GB300 NVL72 达 58 倍吞吐，每用户 387 tokens/s

> 原文：[DeepSeek-V4.1-Flash on Vera Rubin NVL72: 58x Throughput vs. GB300 NVL72 at 387 tokens/s](https://vllm.ai/blog/2026-11-12-deepseek-v41-flash-vera-rubin) · vLLM 博客

作者：Inferact 与 vLLM 团队

[#deepseek](https://vllm.ai/blog/tags/deepseek)[#performance](https://vllm.ai/blog/tags/performance)[#large-scale-serving](https://vllm.ai/blog/tags/large-scale-serving)[#disaggregation](https://vllm.ai/blog/tags/disaggregation)

![](https://vllm.ai/blog-assets/figures/2026-11-12-deepseek-v41-flash-vera-rubin/hero.png?v=20261112)

**TL;DR：**在一台 NVIDIA Vera Rubin NVL72 机架上，vLLM 以每 GPU **1.7M** tokens/s 服务 DeepSeek-V4.1-Flash，同时每个用户得到 **387** tokens/s，为 GB300 NVL72 的 **58×**；峰值吞吐达到 **2.52M**，单用户可达 **1,810** tokens/s。这些收益来自在 Rubin 的新特性之上做文章：为其分裂内存与 FP4 张量核心调优的内核、面向低延迟的专门解码内核，以及经 NVLink 共享的整机架 KV 缓存与 Engram 表。

这是 DeepSeek-V4.1-Flash 系列的第三篇文章。[第一篇](https://vllm.ai/blog/2026-10-07-deepseek-v41-flash)介绍第 0 天上线与内核融合。[第二篇](https://vllm.ai/blog/2026-10-23-deepseek-v41-flash-pd-wide-ep)用 P/D 分离加 Wide-EP 把模型扩展到一台 GB300 NVL72 机架。本文把同一套技术栈搬到 Vera Rubin NVL72 上，我们[上个月介绍过它](https://vllm.ai/blog/2026-10-09-vera-rubin-preview)。

Rubin 打开了新的优化空间。我们先讲塑造这些工作的硬件事实，再过四组优化：

- **为 DEP 预填充与解码调优的 Rubin 内核。**[1](#user-content-fn-terms) 我们为 Rubin 重写了 MoE、注意力、GEMM、mHC 与索引器内核：带宽受限的数据留在每个 SM 自己的内存域，SM107 更宽的 MMA 指令每次发射做更多工作，内核在等待之前就启动自己的加载及其依赖项。DEP2 预填充步快约 28%，DEP 解码步快约 25%。
- **面向最低延迟的专门 TP 解码路径。**我们做跨算子融合、计算与通信重叠以及调优，再把模型以 TP8 铺到两个 tray 上，在 batch size 1 时达到 1,810 tokens/s（P90）。
- **Dynamo 在机架级内存池上的负载感知路由。**Rubin 的速度带来高得多的并发，于是我们把整架的内存池化：Mooncake KV 池从 DRAM 扩展到空闲 HBM，Engram 表按 GPU 分片到 HBM。即使并发非常高，前缀命中率也保持在 96.5–97%，仅靠路由就能让各 rank 负载均衡。

## 性能概览

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/dsv41-rubin-agentx-curve.html?v=20261112)

*图 1：NVIDIA Vera Rubin NVL72（vLLM、P/D 分离、Wide-EP）与 GB300 NVL72 上的 SemiAnalysis AgentX。吞吐计入缓存输入、未缓存输入与输出 token（[GB300 来源](https://inferencex.semianalysis.com/infx/inference/deepseek-v41-flash?i_seq=agentic-traces&g_model=DeepSeek-V4.1-Flash&i_metric=y_tpPerMw&i_best=0&i_active=gb300_dynamo-vllm)）。*

我们用 [SemiAnalysis AgentX](https://vllm.ai/blog/2026-09-08-vllm-agentx) 基准度量性能，作为有代表性的智能体服务负载，与此前各文保持一致。图 1 在两个标签页中分别比较两台机架的原始吞吐（每 GPU 每秒总 token 数，包括输入、缓存与输出）与功率归一化吞吐。

#### 我们如何测量

我们采用与[上一篇 GB300 文章](https://vllm.ai/blog/2026-10-23-deepseek-v41-flash-pd-wide-ep#how-we-measured)相同的方法。对内核与模型前向的剖析，`vllm bench forward` 用真实权重和真实 AgentX token，经真实的 `execute_model` 路径为精确的预填充与解码批次计时。我们在持续数秒的循环中对预填充内核做 A/B，在结果有差异处报告持续值。

## 从 DeepSeek-V4.1-Flash 的视角看 Rubin

Vera Rubin NVL72 的三个特性决定了下文的大部分决策。凡是特定于 Rubin 的优化，我们都会说明它依赖哪一条。

- **每块 GPU 有两个内存域。**SM 读取自己域的速度远快于交错内存，从另一个域读取则更慢。如 [Rubin 预览](https://vllm.ai/blog/2026-10-09-vera-rubin-preview#locality-domain-support)所示，这对带宽受限的数据很重要：MoE 权重、LM head、MegaMoE 的 combine 缓冲与 mHC 残差流。
- **SM107 增加了更宽的块缩放 MMA 指令。**我们在 MegaMoE 与低延迟路由 GEMM 中使用新的 K64 混合精度（FP8×FP4）MMA，它每条指令做两倍的工作：MegaMoE 在每 rank 8K+ token 时吞吐多 8–11%，低 batch size 的路由 GEMM 快 12%。在索引器中，新的 K128 FP4 MMA 配合六 token 查询分块，让解码 MQA-logits 内核快 15–22%。
- **72 块 GPU 共享一个 NVLink 域。**TP8 可以跨两个计算 tray，几乎不增加额外的 all-reduce 成本。预填充实例之间可以高效互读 HBM，一张大表不再需要复制到每个实例。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/dsv41-rubin-fp4-stages.html?v=20261112)

*图 2：一个 SM 共享内存中路由专家 GEMM 的权重阶段，分别为 SM100 的 MXFP8×MXFP4 MMA 与 SM107 在打包 FP4 上的 K64 MXFP8×MXFP4 MMA。*

## 深入优化

### 内核

我们保留了 GB300 的三种引擎形态：DEP2 预填充、Wide-EP 解码（DEP16 或 DEP32），以及面向最低延迟的 TP 解码路径（下一节）。我们也保留了 DeepSeek 的内核集（MegaMoE、MegaAttn、Mega-mHC、MegaGate、DeepSelect），并为 SM107 重建了其中大部分。

#### DEP 预填充：每步时间减少约 28%

在每 rank 32K token 时，一个预填充步由专家 GEMM 主导；其余大部分时间花在把残差与注意力的活跃工作集流过 HBM。所以这一轮的功夫花在 GEMM 周围的内核和 Rubin 的两个内存域上：Mega-mHC 让残差留在 die 本地，MegaAttn 让张量核心持续发射而不是等加载，MegaGate 只给仍可能进前 6 的专家打分。三者合计把一个 32K-token 的 DEP2 预填充步缩短了 28%。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/dsv41-rubin-prefill-kernels.html?v=20261112)

*图 3：预填充内核改动中的三处：Mega-mHC 的 die 本地残差、MegaAttn 的流水线与 MegaGate 的竞争者过滤，以及它们合计带来的步长变化。*

预填充优化细节

- **MegaMoE：按最忙的 rank 决定分块尺寸。**vLLM 在 eager 预填充中不对 DP 批做填充，于是在 86% 的真实 DEP2 预填充步里，某个空闲 rank 会按自己微小的 token 数为 MegaMoE 定分块尺寸，而它的专家却在为繁忙 rank 的 token 服务。现在分块跟随本地与 DP 平均 token 数中较大者。在 40 步重放中 MegaMoE 时间下降 55%，空闲 rank 旁的单请求 TTFT 从 8K 到 32K token 改善 13–39%。
- **Mega-mHC：残差流放在 die 本地内存。**在预填充规模下 Mega-mHC 受 HBM 限制，每 token 流过约 100 KB 的四路残差。现在残差放在一个横跨两个内存域条带化的池里，Mega-mHC 为每个域维护一个任务计数器，每个 SM 先排空自己的域再去帮另一个。这让大网格受限于指令缓存，于是它们现在只循环一份 Post 体，而不是四份。Mega-mHC 在 32K token 下从每次调用 354 µs 降到 317 µs；5K+ token 的 DEP2 步快 0.6–1.3%。
- **查询上投影用 SM107 的 K64 块缩放 MMA。**MegaAttn 的 [tokens × 1,280] × [1,280 × 32,768] 查询 GEMM 从 cuDNN 的 SM100 内核换到 FlashInfer 的 CuTe DSL GEMM，跑在 SM107 的 K64 MMA 上：从 4K 到 32K 行快 13–18%，16K–32K 的 DEP2 步快 1.1–1.7%。
- **MegaAttn：让张量核心不断粮。**在每 rank 16K–32K token 时，稀疏注意力受发射与加载延迟限制。现在一个空闲 warp 提前发射 SV，QK 不再排在它们后面；KV 生产者在等待空位之前就加载下一个块的 top-k 索引；cluster-launch-control 的 warp 把下一个任务的索引行预取进 L2；下一个任务的查询在当前任务最后一个 QK 之前就开始加载。每个 TMEM lane 组现在完整地对它自己的键打分，softmax 不再通过共享内存交换部分和。该内核在 16K–32K token 时快 15%，4K 时快 23%，DEP2 步快 0.9–2.1%。
- **Mega-mHC：带票的任务环。**长提示词下，固定的任务步长让 RMSNorm worker 落后 Post 太远，它们重读 Post 输出时已错过 L2。大网格现在从一个原子票计数器取任务（32K 时 −18%）。Norm 任务也把所有加载一次性提前发射，下一个任务的系数提前到达，两个 Post warpgroup 共享一份代码以省指令缓存：从 4K 到 32K token，每次调用再快 13–22%。
- **MegaGate：每个 token 只读一次，只给竞争者打分。**长提示词下，一对 CTA 从一个共享内存阶段（M=256 与 M=128 UMMAs）计算一个 token 块的全部 384 个专家，而不是每 128 专家组重读 token。路由器只对仍可能进前 6 的专家计算精确的 sqrt-softplus：用第六大分数的一个界与函数斜率给每个专家一个阈值，384 个中大约 7 个通过。该内核从 4K token 起快 3–13%（32K 时 77 → 68 µs）。

#### DEP 解码：每步时间减少约 25%

与 GB300 一样，解码受 MoE 限制。相对于我们第一个 Rubin 构建（已具备 die 本地权重）、Wide-EP 派发改动与 MQA logits 改动，这些优化把 DEP32 解码步（每 rank 20 个请求 × 6 个 token，DSpark k=5，在单个 4-GPU 节点上模拟）的目标前向缩短了约 25%。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/dsv41-rubin-decode-kernels.html?v=20261112)

*图 4：Wide-EP 解码改动中的四处：die 本地的专家权重、每个派发 token 一次 NVLink 往返、等待数据而非屏障的 combine，以及跨 SM107 cluster 的 split-K 投影。*

解码优化细节

- **die 本地的 MegaMoE 权重。**解码 MoE 受权重读取限制，而 SM 流式读取自己内存域的速度远快于交错内存。vLLM 按输出列把专家权重拆到两个域，MegaMoE 给每个域的 SM 只发本地分块。DEP2 解码前向在 batch size 32 时快 10.1%，168 时快 5.5%。
- **Wide-EP 派发：每个 token 一次 NVLink 往返。**DEP8 解码时 NVLink 只跑到峰值的 39%。现在每个被拉取的 token 先发射全部远程加载再做任何本地存储，一次往返代替两三次。warp 用一道 fence 和一次选举出的 release 发布拉取，专家计数用不返回的 `red` 原子发出，第一个 SM 的 392 次远程更新不再串行。MegaMoE 在 DEP8 快 17%（192 → 160 µs）。
- **MegaMoE：等待数据的 combine，而不是屏障。**combine 缓冲在每次启动时预填一个任何输出都不会取到的哨兵值，于是 CTA 一旦自己的 GEMM 任务完成就立刻合并，只重读仍持哨兵的 16 字节组，然后恢复哨兵。跨 rank 的尾部屏障在一次启动的末尾发出、在下一次启动的开头等待。本地专家少时，所有第一 GEMM 任务都会先于任何第二 GEMM 任务被认领，让权重保持流式。MegaMoE 在解码规模下快 3.5–10.8%。
- **SM107 cluster 上的 split-K GEMM。**每 rank 只有几十行时，注意力的输入与输出投影发射的 CTA 太少，无法以满带宽流式读取权重。split-K GEMM 把 K 分摊到一个 SM107 cluster 上，经分布式共享内存归约部分和，当一个 CTA 的对端切片超过 28 KB 时改从寄存器经 L2。这些 GEMM 快 10–38%，解码前向在每 rank ≤16 个请求时快 3.1%，17–24 时快 1.9%。
- **MQA logits：六 token 分块与 SM107 的 K=128 MMA。**DSpark 验证为每个请求向索引器发 5–6 行查询。内核现在把它们在两个 warpgroup 上打包成一个 192 宽的分块（原来是三个上的两个 4-token 分块），把每个 128 维头作为一条 SM107 K=128 MMA 发射（而不是两条 K=64），并以立即数偏移存储，省去按分块的 64 位地址运算：每请求 5–6 token 时快 15–22%。
- **拆分 Mega-mHC：关键路径上只留下一层需要的。**下一层需要 Mega-mHC 的 Post、路由坍缩与 RMSNorm，但不需要它的下一次混合。现在一个小内核只做这三件事，混合跑到一条支流上，在下一个边界汇合。它以合并的 16 字节块搬运每条路由，每个 CTA 最多三个 token，于是 636 个 token 在 212 个 SM 上一个 wave 装下。解码前向在每 rank 20–30 个请求时快 2.0–4.8%；合并访问的重写让内核在 18–192 token 时再快 30–58%。
- **MegaAttn 解码：更深的流水线。**解码注意力每个 CTA 跑一两个 token，是一条由索引加载、KV 收集与解包，再到逐块 QK、softmax 与 SV 组成的延迟链。现在三块索引加载与四个收集批次同时在途，空闲的查询 warpgroup 在每个 SM 只有一个任务时解包 KV，内核在自身依赖等待之后立刻触发依赖项，把输出投影的序言与注意力重叠。该内核在 6–424 行时快 7–10%。

### 低延迟：一条专门的 TP 解码路径

为了最低延迟，我们运行一条专门的解码路径。它移植自 GB300 一文，为 Rubin 大幅重建，并以 TP8 铺到两个计算 tray 上。在并发 1 的真实 AgentX 会话上，DSpark 接受长度固定为每步 3.51 token，每用户速度从 P50 的 1,117 提高到 1,844 tokens/s。除第一个专家 GEMM 外，一个步是若干贴近延迟下限的小内核构成的链。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/dsv41-rubin-tp8-step.html?v=20261112)

*图 5：专门 TP8 解码路径的一个步：铺在两个计算 tray 上的引擎，以及边界融合后的逐层内核链。*

低延迟优化细节

- **经 NVL72 跨两个 tray 的 TP8。**每个 rank 持有每个专家的 288 列切片与 8 个注意力头。跨 tray 的 all-reduce 只比 tray 内多 0.3 µs，于是 TP8 几乎免费地把每 GPU 权重读取减半。配合路由 GEMM 与稀疏 MLA 的原生 TP8 形状，一个步快了 35%。
- **SM107 上的打包 FP4 权重阶段。**第一个专家 GEMM 受限于每个 SM 保持在途的权重字节数。UMMA 描述符只能寻址 256 KB 共享内存，在 SM100 的单字节 FP4 布局下装得下 7 个阶段。SM107 的 K64 MMA 读取打包 FP4，同样空间装 11 个阶段（图 2），每步省 57 µs。
- **die 本地的 LM head。**LM head 读取一份按两个内存域拆分的权重副本。每个 SM 只流式读取自己那一半，接近域本地上限。
- **all-reduce 与 mHC 一遍完成。**两个 all-reduce 都从各自的 GEMM epilogue 直接经 NVLink 多播存储发布进一个 Lamport 邮箱。接收内核对各 rank 求和、施加 mHC Post、坍缩四条路由并计算 RMSNorm；在 MoE 边界上，它还在自己的 grid wait 之前先跑路由 GEMM（每步约 −30 µs）。下一层的 mHC pre-norm 跑在一条支流上，64 路拆分（5.8 → 3.7 µs），路由 GEMM 给它留下 Rubin 212 个 SM 中的 16 个空闲（−4 到 −10 µs）。
- **稀疏 MLA。**TP8 下每个 rank 跑一个 8 头稀疏 MLA 内核。在上一个内核仍在运行时，它收集除本步新增行以外的每一行 KV，每个 PV 块的 MMA 一结束就把部分和发给属主（−16 到 −21 µs）。查询 RoPE 与 KV 缓存插入融合进注意力周围的内核，这些内核也提前启动各自的序言（再 −36 µs）。
- **路由 GEMM 内置共享专家。**在 80% 的层里，共享专家曾是 MoE 子层的尾巴。行数低于 16 时它现在跑在路由 GEMM 内部，每步省 220 µs。
- **尽早发射下一个内核。**all-reduce 的收尾在自身 grid wait 之后立刻发射依赖项（−16 µs），索引器的 MQA logits 在 grid 同步之前就加载 KV（−24 µs）。
- **Engram all-gather 跑在层自己的流上。**TP8 下 NCCL all-gather 给 Engram 的关键路径加上 22 µs。一个融合的入口内核与层自身流上的 Lamport all-gather 每步省约 40 µs。

### Dynamo 负载感知路由 + 机架级共享内存池

Rubin 算得快，于是一台机架能支撑的并发远高于 GB300，而那么多智能体会话的活跃前缀超出了任何单 rank 缓存。在 GB300 上，我们把前缀放在每 rank 的 CPU 层，并把每个会话固定到一个 rank；在 Rubin 的并发下那一层太小，固定又会让一些 rank 闲置而另一些排队。我们把内存推到极限，做法是跨机架池化：KV 放在 DRAM 与空闲 HBM 中，经 RDMA 加载；Engram 表放在 HBM 中，经 NVL72 的 NVLink 读取。即使并发非常高，前缀命中率也保持在 96.5–97%，接近理论命中率。没有会话再绑在 rank 上，仅靠负载感知路由就能让各 rank 保持均衡。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/dsv41-rubin-kv-pool-arch.html?v=20261112)

*图 6：每个预填充 rank 从一个横跨机架 DRAM 与空闲 HBM 的 Mooncake 池加载 KV（RDMA），并从对端的 HBM 读取 Engram 表（NVLink），于是 Dynamo router 可以把每个请求发给负载最小的 rank。*

**Mooncake 池。**一个横跨每个预填充与解码 tray 的 DRAM 的 [Mooncake store](https://vllm.ai/blog/2026-05-06-mooncake-store) 取代了每 rank 的 CPU 层，任何 rank 都能经 RDMA 加载任何前缀，一个被迁移的请求付出的代价是一次 KV 加载而不是一次重算。我们优化了预填充调度器等待池的方式：查找在进程外异步运行，本地 HBM 已命中的请求跳过查找但仍刷新租约，KV 加载在查找返回时立刻开始而不是等到下一步。因查找未决而欠填充的预填充步从占步时间的 6–14% 降到 0.5% 以下，等待 KV 加载的部分从 13.5% 降到 1%。

**HBM 池。**DeepSeek-V4.1-Flash 不大，每 token 的 KV 缓存也小，服务一个请求只用到预填充与解码 GPU HBM 的一小部分。前缀交给 Mooncake 之后，剩下的本会闲置。现在每个预填充 rank 只保留够一个最大长度请求使用的 KV 缓存，把 KV 预算的其余部分作为一个自动定尺寸的 HBM 段交给 Mooncake，把池从 DRAM 扩展到每个预填充 GPU 的空闲 HBM；这些段经同一条 RDMA 路径读取。HBM 池仍是实验性的。

**Engram 池。**两种角色现在都把 Engram 的两张 94.4 GiB 哈希 n-gram 表放在 HBM。解码已经把它们拆到自己的 DP rank（[vllm#54371](https://github.com/vllm-project/vllm/pull/54371)），但每个 DEP2 预填充实例仍在主机内存里保留自己的一份，约每 tray 378 GiB。经 NVL72，预填充引擎现在组成一个拆分这些表的对端组，18 块 GPU 各 10.5 GiB，其余经 NVL72 的 NVLink 从对端 HBM 读取，而不是 RDMA（[vllm#66552](https://github.com/vllm-project/vllm/pull/66552)，图 7）。查找比从主机内存读取更快，腾出的主机内存可以容纳约 1,500 个会话的活跃前缀。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/dsv41-rubin-engram-peers.html?v=20261112)

*图 7：每实例放在主机 DRAM 的 Engram 表（之前）对比拆分到对端组 HBM（之后）。*

**负载感知路由。**所有前缀都在共享池里之后，会话不再需要停在一个 rank 上，消除了会话亲和造成的 DP 不均衡。Dynamo 把每个请求放到未缓存工作最少的 (worker, DP rank) 上，这是一个纯配置改动。在三个 DEP2 实例、并发 4,800 下，池化加路由多服务 68% 的请求，把 TTFT P50 从 29.8 s 降到 4.2 s，把命中率从 91.8% 提到 96.1%（图 8）。在 12 × DEP2 的模拟中，一个 rank 排队时其他 rank 闲置的时间从 10.3% 降到 1.3%，TTFT P90 从 0.98 s 降到 0.38 s。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/dsv41-rubin-kv-pool-results.html?v=20261112)

*图 8：并发 4,800 下三个 DEP2 预填充实例上的 requests/s、TTFT P50 与命中率。*

## 致谢

我们感谢 **DeepSeek** 开源 DeepSeek-V4.1-Flash 及其内核，感谢 **NVIDIA** 提供 Vera Rubin NVL72 的早期访问。我们尤其感谢 NVIDIA 的 Hanjie Qiu、Lisa Wang、Jie Hao、Yaoyao Ding、Pei Li、Xin Li 与 Pen Chung Li 在性能优化上的密切协作，以及对 **vLLM** 与 **Dynamo** 的持续支持。我们也感谢 **Mooncake** 团队的 KV 缓存存储与 **SemiAnalysis** 开发的 AgentX 基准。

这项工作由 **Inferact** 主导。

## 脚注

1. DEP2、DEP16 与 DEP32 指数据并行注意力加 2、16、32 块 GPU 上的专家并行。[↩](#user-content-fnref-terms)
