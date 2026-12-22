---
title: "大规模服务 DeepSeek-V4.1-Flash：vLLM 追平 DeepInfer 并扩展到 GB300 NVL72"
title_en: "Serving DeepSeek-V4.1-Flash at Scale: vLLM Matches DeepInfer and Scales to GB300 NVL72"
date: 2026-10-23
source: https://vllm.ai/blog/2026-10-23-deepseek-v41-flash-pd-wide-ep
crawled: 2026-12-22
translated: 2026-12-22
---

# 大规模服务 DeepSeek-V4.1-Flash：vLLM 追平 DeepInfer 并扩展到 GB300 NVL72

> 原文：[Serving DeepSeek-V4.1-Flash at Scale: vLLM Matches DeepInfer and Scales to GB300 NVL72](https://vllm.ai/blog/2026-10-23-deepseek-v41-flash-pd-wide-ep) · vLLM 博客

作者：Inferact 和 vLLM 团队

[#deepseek](https://vllm.ai/blog/tags/deepseek)[#performance](https://vllm.ai/blog/tags/performance)[#large-scale-serving](https://vllm.ai/blog/tags/large-scale-serving)[#disaggregation](https://vllm.ai/blog/tags/disaggregation)

![](https://vllm.ai/blog-assets/figures/2026-10-23-deepseek-v41-flash-pd-wide-ep/hero.png)

**TL;DR：** 在一台 NVIDIA GB300 NVL72 机架上，vLLM 以 P/D 分离加广域专家并行（Wide-EP）在 SemiAnalysis AgentX 上服务 DeepSeek-V4.1-Flash，达到**每 GPU 954K tokens/s** 的吞吐量、每用户 196 tokens/s 的 P90——是[第一篇文章](https://vllm.ai/blog/2026-10-07-deepseek-v41-flash)中单节点结果的 **7.9×**——按 DeepSeek 的波谷价格计算为**每 GPU 小时 $38.96**。一条专用解码路径让单个用户达到 **826 tokens/s**。对比 DeepSeek 自家的引擎 DeepInfer，vLLM 在 batch 8–256 范围内的解码吞吐量差距在 **6%** 以内，预填充则与 DeepInfer 公开的曲线走势一致。

这些效率来自对 vLLM 既有组件的刻意工程打磨，并构建在 DeepSeek 开源的内核之上。本文介绍我们的性能研究、逐项拆解每个优化，并分享我们学到的经验：

- **通用引擎可以追平专用引擎**
- **优化之前先理解模型**
- **小的 DEP 实例最适合预填充**[1](#user-content-fn-terms)
- **Wide-EP 解码配合 EPLB 扩展良好**
- **在 NVL72 规模下，CPU 开销变得关键**
- **一条专用解码路径解锁低延迟**

## 性能概览

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/dsv41-pd-agentx-curve.html)

*图 1：NVIDIA GB300 NVL72 上的 SemiAnalysis AgentX：采用 P/D 分离加 Wide-EP 的 vLLM（金色）在[第一篇文章](https://vllm.ai/blog/2026-10-07-deepseek-v41-flash)聚合的单节点结果之上再取得 7.9× 的吞吐量提升。吞吐量计入缓存输入、非缓存输入和输出 token（[来源](https://inferencex.semianalysis.com/inference/deepseek-v41-flash?i_xmode=interactivity&i_seq=agentic-traces&g_model=DeepSeek-V4.1-Flash&i_best=0&i_active=gb300_dynamo-vllm)）。*

### 与 DeepInfer 对比

[DeepInfer](https://github.com/deepseek-ai/DeepInfer) 是 DeepSeek 为 DeepSeek-V4.1-Flash 打造的自家推理引擎，本周以离线引擎的形式发布，并公开了预填充与解码曲线。它是这个模型最相关的参照，因此在进入优化细节之前，我们先展示 vLLM 与它的对比。

**解码。** 在 DeepSeek 的解码配置（131K 上下文，nextn=3）下，GB200 上的 vLLM 在 batch 8 到 256 范围内的吞吐量与 DeepInfer 公开结果的差距在 6% 以内（图 2）。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/dsv41-pd-decode-vs-deepinfer.html)

*图 2：131K 上下文、nextn=3 下，每 GPU 解码输出吞吐量随 batch 大小的变化。GB200 上的 vLLM 对比 DeepInfer 公开的结果（读自其 README 中的图表）（[来源](https://github.com/deepseek-ai/DeepInfer)）。*

**预填充。** DeepInfer 公开的预填充曲线使用 EP4DP4、32 个冗余专家和 140-token 有界重放，硬件未在图表中标明，其数值是我们从图中读出的。我们的运行使用 GB300 上的 DEP2、无冗余专家、128-token 重放和我们自己的提示词。由于两边的设置不同，我们不把两条曲线之间的差距解读为引擎对引擎的加速比。图 3 展示的是：vLLM 的 DEP2 预填充在其公开的范围内与 DeepSeek 自家引擎的走势一致。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/dsv41-pd-prefill-vs-deepinfer.html)

*图 3：预填充吞吐量随新 token 数的变化。GB300 上的 vLLM DEP2 对比 DeepInfer 公开曲线（EP4DP4、32 个冗余专家、140-token 重放、硬件未标明），读自其 README 中的图表（[来源](https://github.com/deepseek-ai/DeepInfer)）。*

两个引擎的结果接近，因为它们在两个方向上同源。DeepInfer 最初构建于 vLLM 之上；而 vLLM 也持续集成了 DeepSeek 各个库中的内核，包括 MegaAttn、MegaMoE 和 Mega-mHC，并围绕它们深度优化了技术栈的其余部分。DeepInfer 面向单一模型、以离线模式运行；而同一个 vLLM 构建还能以 P/D 分离加 Wide-EP 的方式在整台 NVL72 机架上在线服务这个模型，这正是本文余下部分所测量的内容。接下来的各节将介绍这些工作。

## 幕后：速度从何而来

### 先测量模型

在调优之前，我们先量化了 DeepSeek-V4.1-Flash 的高效架构设计：

- **KV 缓存占用小。** 全局 KV 缓存每 token 仅 890 字节，得益于跨层 KV 共享和 FP4 压缩（见 [DeepSeek-V4.1-Flash 技术报告](https://arxiv.org/abs/2609.19969)）。
- **轻量注意力。** 第 2、8、14 层使用 2× 压缩做全上下文索引。配合有界重放，第 20 层为所有 token 写入全局 KV，但只对最后 128 个 token 运行索引和注意力；第 21–39 层只处理这些 token。
- **即使长上下文下解码也是 MoE 瓶颈。** 见下方图 5。在 128K 上下文、每 rank 64 个请求下用 DEP4 解码时，MoE 占目标步的 62%，而注意力加索引器合计只占 13%。

下表展示了 GB300 上目标模型在 DEP32、每 rank 16 个请求、每请求 6 个 token（1 个 token 加 5 个 DSpark 草稿 token）、且每个请求上下文长度相同时的前向时间。从 128K 到 855K，6.7× 的上下文只给目标模型解码延迟增加了 0.6 ms（+7%）。

| 每请求上下文 | 64K | 128K | 256K | 512K | 855K |
| --- | --- | --- | --- | --- | --- |
| 目标前向 (ms) | 8.86 | 8.93 | 9.03 | 9.25 | 9.53 |
| 相对 128K | −0.8% | – | +1.1% | +3.6% | +6.7% |

这些特性塑造了我们余下的优化策略：

- **预填充应以较小的 DEP 规模运行。** 即使是 B300 或 GB300 上的一个 DEP2 实例，也能同时容纳模型权重和许多并发会话的 KV 缓存。更小的 world size 大大简化了 DP/EP 负载均衡。
- **KV 容量很少限制 batch 大小。** KV 缓存可以轻松放进 HBM，让我们可以把每种操作推向其计算或内存带宽极限，而不必迁就 KV 容量。这也让我们的扫描测试保持一致、低噪声，没有抢占或 KV 缓存压力。
- **Wide-EP 对解码有效。** MegaMoE 解码受权重读取制约，而 Wide-EP 直接削减这项占主导的 MoE 成本。
- **解码 DP 负载均衡更简单。** 该模型的解码步时间随上下文长度变化很小，因此 DP 负载均衡可以简化为按每 rank 请求数的最小负载。
- **合成负载对解码仍有代表性。** 使用平均输入输出长度即可很好地估计性能，无需重放完整的智能体轨迹。

#### 我们如何测量

在不把方法学过度复杂化的前提下准确测量性能并非易事。我们把它拆成两个问题：一个预填充或解码步应该花费多少，以及 DP 和 EP 不均衡带来多少额外开销？

- **预填充与解码步时间。** `vllm bench forward`（[#61339](https://github.com/vllm-project/vllm/pull/61339)）通过真实的 `execute_model` 路径，跨 DP 和 EP rank 测量一个精确预填充或解码 batch 的模型前向时间。它只测量 GPU 时间，给出干净的 trace。此外，vLLM 的 `DecodeBenchConnector` 测量给定并发下引擎级的端到端解码性能。仅 GPU 时间与服务步时间之间的差距会暴露出意想不到的开销。
- **预填充 DP 不均衡：镜像重放（mirror）与滞后重放（lag）。** 智能体轨迹每次运行都不同，因此 DP 不均衡难以单独剥离。为此我们在每个 DP rank 上重放相同的请求。在*镜像*（mirror）运行中，所有 rank 同时收到请求；在*滞后*（lag）运行中，rank *r* 晚 *r* × 5 秒收到相同的请求，于是各 rank 步调错开但总工作量相同。两种运行的差值就是 DP 不均衡的代价。
- **解码 EP 不均衡：真实路由与均匀路由。** 对每个 MoE 层，我们把均衡度定义为平均 rank 负载除以最大 rank 负载，按步计算并在 EPLB 的窗口上平均。作为均衡的参照，我们对同一个解码 batch 让 token 均匀随机路由。该参照仍有采样噪声：在 DEP32、每 GPU 72 个请求下，均匀路由对目标模型（top-6 路由）达到约 0.96 的均衡度，对草稿模型（top-3）约 0.94。真实路由与均匀路由之间的差距就是专家均衡最多能挽回的部分，而 EPLB 运行则显示它实际挽回了多少。

### 预填充：DEP2 效果最好

如上所述，小的 DEP 规模对预填充很有吸引力。在并发 256 的 AgentX 纯预填充运行中，DEP4 的每 GPU 吞吐量只有 DEP2 的 83%（53.3K 对 64.4K tokens/s）。关闭前缀缓存的镜像与滞后重放指向了 DP 不均衡：当各 rank 步调错开时，DEP4 损失 13.6% 的吞吐量。[2](#user-content-fn-earlier-build) 这使 DEP2 成为我们理所当然的默认选择。

| 每实例预填充吞吐量 (tokens/s) | 镜像（均衡） | 滞后（不均衡） | 损失 |
| --- | --- | --- | --- |
| DEP2 | 138.7K | 130.5K | 5.9% |
| DEP4 | 267.6K | 231.1K | 13.6% |

#### 藏在 trace 背后的优化

我们的[第一篇文章](https://vllm.ai/blog/2026-10-07-deepseek-v41-flash)介绍了大量预填充优化。更干净的 trace 帮助我们识别出剩余的瓶颈，尤其是那些随上下文长度增长的瓶颈。例如，在两块 GB300 GPU 上，一次 8K-token 预填充**在没有先前上下文时耗时 87.9 ms**，但**在有 512K 缓存上下文时耗时 189.4 ms**。我们解决了另外三个瓶颈：

**把 SWA 有界重放扩展到第 20 层**（[#59894](https://github.com/vllm-project/vllm/pull/59894)）：32K 新 token 时 +19.9%

SWA 有界重放已把第 21–39 层限制为只处理最后 128 个 token。此前第 20 层仍对所有新 token 执行索引器计算。现在它为所有新 token 写入 KV，但只在 128-token 重放 batch 上运行其余计算。这使预填充吞吐量在 **32K 新 token 时提升 19.9%**，收益从 4K 时的 10.1% 增长到 64K 时的 23.1%。

**共享 Engram 主机表使用 2 MB 页**（[#62359](https://github.com/vllm-project/vllm/pull/62359)）：32K 时再 +2.8%

Engram 从跨 DP rank 共享的主机表中做随机读取。此前的 `/dev/shm` 映射使用 64 KB GPU 页，导致频繁的 GPU TLB miss。把表迁移到 host-NUMA 的 cuMem 分配后可用 2 MB GPU 页，使预填充吞吐量在 **32K 新 token 时再提升 2.8%**。

**预填充索引器使用 DeepSelect top-k**（[#62240](https://github.com/vllm-project/vllm/pull/62240)）：32K 时再 +15.6%

预填充索引器现在使用 DeepSelect 对候选块排序，与解码路径保持一致。其收益随被排序键的数量增长，使预填充吞吐量在 **32K 新 token 时再提升 15.6%**、64K 时提升 15.2%。

这些改动合计在 128K 缓存前缀之上，让 **4K–64K 新 token 的预填充吞吐量提升 35.6–43.9%**。在 32K 时，合并收益为 **42.5%**；在 64K 时，吞吐量从 **71.2K 提升到 102.5K tokens/s/GPU（+43.9%）**。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/dsv41-pd-prefill-ablation.html)

*图 4：DEP2 上 128K 缓存命中后的每 GPU 新 token 预填充吞吐量，依次叠加第 20 层重放、Engram 2 MB 页和 DeepSelect top-k。*

### 解码：扩展 Wide-EP 并用 EPLB 均衡专家

在解码侧，Wide-EP 配合 EPLB 是成熟做法，在 [DeepSeek 的推理系统概览](https://github.com/deepseek-ai/open-infra-index/blob/main/202502OpenSourceWeek/day_6_one_more_thing_deepseekV3R1_inference_system_overview.md)中有描述。vLLM 支持两者已有一段时间（见我们的[大规模服务一文](https://vllm.ai/blog/2025-12-17-large-scale-serving#wide-ep)），我们发现它们依然有效。本节聚焦我们的新发现与经验教训。

#### Wide-EP 的扩展性

我们测量了从 DEP4 到 DEP32 的解码扩展性：128K 上下文、每 GPU 64 个请求（启用 EPLB，见下一节）。随着每个 rank 持有更少的专家，目标 MegaMoE 时间从 13.4 ms 降到 6.0 ms，而其余工作保持在 10 ms 上下。因此每 GPU 吞吐量收益逐渐递减。在 DEP32 下，草稿模型的通信开销也开始抵消更宽并行带来的收益。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/dsv41-pd-wide-ep-scaling.html)

*图 5：NVIDIA GB200 上 128K 上下文、每 GPU 64 个请求下，从 DEP4 到 DEP32 的每 rank 解码步时间，以及每 GPU 输出吞吐量。*

#### EPLB

我们让 EPLB 每 3,000 步基于之前 1,000 步的负载重排一次专家。EPLB 把目标模型的均衡度从 0.35 提高到 0.94，草稿模型从 0.21 提高到 0.89，分别挽回了与均匀路由差距的约 97% 和 93%。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/dsv41-pd-eplb.html)

*图 6：GB300 NVL72 上的解码：关闭 EPLB、仅对目标模型开启 EPLB、以及对目标和 DSpark 草稿同时开启 EPLB。各标签页展示每步均衡度、DEP32 下的每步时间分解，以及吞吐量（三次运行的均值；柱形表示区间）。*

两项改动让这一切可行。[#62009](https://github.com/vllm-project/vllm/pull/62009) 引入了基于 NVLink 的 `symm_mem` 后端，它在不停止解码的情况下于不到一秒内重排整个 DEP32，把 EPLB 的副本映射与负载记录融合进 MegaMoE 内核（每步节省约 0.2 ms），并从解码循环中移除了主机同步。[#61395](https://github.com/vllm-project/vllm/pull/61395) 支持目标模型与草稿模型异构的 EPLB。DSpark 草稿模型有 128 个路由专家、top-3 路由，而目标模型是 384 个专家、top-6，因此 EPLB 为每个模型分别跟踪专家放置与负载，并对两者都做重排。

### 在快速大规模解码中克服 CPU 开销

Wide-EP 解码在每一层同步所有 rank，因此一个慢 rank 就会拖住整个实例。异步调度在小规模下能很好地隐藏 CPU 开销，但更多的 rank 从两个方面让这变得更难：GPU 步变得更短，留给 CPU 工作的余量更少；同时某个 rank 落后的可能性也变大。

实践中我们观察到，未经优化的 DEP32 比 DEP16 更慢（每步 17.57 对 13.84 ms），尽管其 GPU 执行快 1.1 ms。下表列出我们发现的每一项原因，按效果排序。各项效果来自不同的设置，因此每行给出各自的设置。

展开查看各项原因、修复方式及其效果

| 原因 | 修复 | PR | 效果 | 设置 |
| --- | --- | --- | --- | --- |
| KV 读取在解码工作线程上同步提交 | 带 UCX scatter-gather 的 NIXL push；打包的 KV 行作为一个 NIXL region 发送 | [NIXL push connector](https://vllm.ai/blog/2026-10-14-nixl-push-connector)、[#61121](https://github.com/vllm-project/vllm/pull/61121) | 每 GPU 141K → 440K tokens/s；每用户 P90 约 40 → 159 tokens/s | GB300，8P1D，并发 3,072 |
| Gloo all-reduce 延迟随 rank 数线性增长 | 倍增递归（recursive-doubling）CPU all-reduce | [#61767](https://github.com/vllm-project/vllm/pull/61767)，基于 [#60267](https://github.com/vllm-project/vllm/pull/60267) | DP 同步每步 10.8 → 1.5 ms；步长 16.10 → 13.15 ms | DEP32 解码 |
| 准入突发：一步内最多准入 140 个请求 | 每步最多 4 个新 KV 加载的可选上限 | [#61725](https://github.com/vllm-project/vllm/pull/61725) | 每 GPU 460K → 516K tokens/s；每用户 P90 109 → 153 tokens/s | GB300，7P1D，并发 4,800，叠加另外两项 CPU 修复 |
| 随提示词长度增长的准入工作 | 提示词合并为单个 int32 缓冲区；跳过滑动窗口块表的空块；分块提示词拷贝内核 | [#59908](https://github.com/vllm-project/vllm/pull/59908)、[#62702](https://github.com/vllm-project/vllm/pull/62702)、[#61724](https://github.com/vllm-project/vllm/pull/61724)、[#62698](https://github.com/vllm-project/vllm/pull/62698) | 855K 提示词：每次准入的 CPU 时间 38.8 → 6.0 ms | 引擎微基准 |

### 低延迟：面向小 batch 的专用解码路径

我们还扩展了对 DeepSeek-V4.1-Flash 的低延迟内核支持（[#61868](https://github.com/vllm-project/vllm/pull/61868) 和 [#61869](https://github.com/vllm-project/vllm/pull/61869)），延续[上一篇文章](https://vllm.ai/blog/2026-10-16-kimi-k3-megakernel)的工作。在真实 AgentX 会话上，专用解码路径在四块 B300 GPU 上为单个用户达到 826 P90 tokens/s，比标准解码路径（575）高 44%。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/dsv41-pd-low-latency.html)

*图 7：四块 B300 GPU 上 TP4、并发 1、8 和 16 的 SemiAnalysis AgentX，对比 [InferenceX #4332](https://github.com/SemiAnalysisAI/InferenceX/pull/4332) 切换到专用解码路径前后的表现。*

## 致谢

我们感谢 **DeepSeek** 开源并分享 DeepSeek-V4.1-Flash 及其优化内核，这为本文的工作奠定了基础；也感谢其发布 DeepInfer 及性能结果，为我们提供了学习和对比的有力参照。我们同样感谢 **SemiAnalysis** 提供 AgentX 基准平台及所有帮助。

我们特别感谢 **NVIDIA** 的 **Pei Li、Hanjie Qiu、Lisa Wang、Yaoyao Ding、Rohit Nagraj 和 Xin Li**，他们在性能优化上的紧密协作、对 vLLM 和 Dynamo 的持续支持，以及对 AgentX 提交的协助。我们还感谢 **vLLM 社区**的 **Canlin Guo** 做出的宝贵预填充优化。

这项工作由 **Inferact** 主导。

## 脚注

1. DEP*n* 是数据并行注意力加上跨 *n* 个 GPU 的专家并行。目标前向（target forward）是主模型在每个解码步的完整前向，负责验证草稿 token 并产出输出；草稿前向（draft forward）是 DSpark 草稿模型的完整前向，负责为下一步提出 token。[↩](#user-content-fnref-terms)
2. 在更早的构建上测量；不均衡代价是 DEP 规模的属性，与内核无关。[↩](#user-content-fnref-earlier-build)
