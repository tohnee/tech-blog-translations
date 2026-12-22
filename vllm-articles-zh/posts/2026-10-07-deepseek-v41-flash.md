---
title: "vLLM 上的 DeepSeek-V4.1-Flash：发布首日以来 5 倍智能体吞吐量"
title_en: "DeepSeek-V4.1-Flash on vLLM: 5x Agentic Throughput Since Day 0"
date: 2026-10-07
source: https://vllm.ai/blog/2026-10-07-deepseek-v41-flash
crawled: 2026-12-22
translated: 2026-12-22
---

# vLLM 上的 DeepSeek-V4.1-Flash：发布首日以来 5 倍智能体吞吐量

> 原文：[DeepSeek-V4.1-Flash on vLLM: 5x Agentic Throughput Since Day 0](https://vllm.ai/blog/2026-10-07-deepseek-v41-flash) · vLLM 博客

作者：Inferact 与 vLLM 团队

[#deepseek](https://vllm.ai/blog/tags/deepseek)[#performance](https://vllm.ai/blog/tags/performance)[#kernels](https://vllm.ai/blog/tags/kernels)

![](https://vllm.ai/blog-assets/figures/2026-10-07-deepseek-v41-flash/agentx-results.png)

*图 1：vLLM 从模型发布首日到 10 月 2 日的 SemiAnalysis AgentX 结果（[来源](https://inferencex.semianalysis.com/inference/deepseek-v41-flash?i_seq=agentic-traces&i_xmode=interactivity&g_model=DeepSeek-V4.1-Flash&i_gpus=gb300_vllm&i_dstart=2026-09-11&i_dend=2026-10-02&i_metric=y_tpPerGpu)）。*

**TL;DR：**在 DeepSeek-V4.1-Flash 发布后的三周里，Inferact 与 vLLM 社区对该模型做了优化，在低并发下实现了 1.9 倍加速，在 150 TPS 约束下实现了 5.3 倍吞吐量提升。性能提升来自：

- 我们用 CUDA graph 实现了 SWA 有界重放（bounded replay），TTFT 降低约 30%。
- 我们集成了 DeepSeek 新发布的 kernel，包括 MegaAttention、Mega-mHC、Mega-Gate 和 DeepSelect。
- 我们对其余 kernel 做了激进的融合与并行化，包括 mHC 侧流（side stream），并把 all-reduce 与前后算子融合进单个 kernel。

DeepSeek V4.1 为长程智能体服务任务引入了高效架构：凭借其因果编码器-解码器（CED）架构，该模型在解码时每 token 激活 16B 参数，而预填充时只需 8B。该模型的内存效率也极高。它组合了多项技术来压缩 KV 缓存大小：Compressed Sparse Attention 2（CSA2）、FP4 KV 缓存和层间 KV 缓存共享，把全局 KV 占用压到每 token 890 字节。本文展示我们如何把 DeepSeek 的这些模型级优化与 vLLM 侧的系统优化结合起来，在 SemiAnalysis AgentX 智能体服务基准上取得 5 倍吞吐量。我们把优化分为两类重点介绍：SWA 有界重放和 kernel 相关优化。

## SWA 有界重放

DeepSeek-V4.1-Flash 保留两种 KV 缓存。全局 KV 经过压缩、跨层共享、以 FP4 存储，约每 token 890 字节（[V4.1 报告](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/blob/main/DeepSeek_V41_Tech_Report.pdf)）。滑动窗口（SWA）KV 以 FP8 无压缩存储，覆盖 40 层中每层的最后 128 个位置。

SWA KV 带来两项开销：

1. 前缀缓存必须在每个可能的命中边界处存储它，开销是全局 KV 的 10 倍以上。
2. 预填充要对每个提示词 token 跑第 21–39 层，尽管解码只读取它们的最后 128 个位置。

一种直截了当的做法是重算 SWA KV 而不是缓存它。但精确重算很昂贵，因为每一层的 128-token 窗口依赖于下一层更早的位置，所以跨 L 层重建它意味着要重放大约 L × 128 个 token。

DeepSeek V4.1 引入了 SWA 有界重放，用精确性换效率。它只重跑最后 128 个 token，并把 SWA 窗口裁剪到重放起点。结果不是逐位精确的，但 DeepSeek 报告的质量损失可忽略（细节见下）。vLLM 在两处应用它，分别对应两项开销。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/dsv41-swa-replay.html)

*图 2：精确重建会在每层级联出一个窗口。有界重放只重算最后一个窗口，并在重放起点 s 处裁剪。可逐步查看，或[全屏打开](https://vllm.ai/blog-assets/interactive_pages/dsv41-swa-replay.html)。*

### 编码器侧：缓存命中时重建窗口

采用编码器侧重放后，vLLM 只缓存全局 KV，跳过 SWA KV。在长度为 H 的前缀命中时，它重跑 token [H − 128, H) 来重建 SWA KV，窗口在 s = H − 128 处裁剪。

### 解码器侧：跳过大部分提示词预填充

在 DeepSeek V4.1 的 CED 架构中，第 20 层计算解码器的全局 KV，第 21–39 层复用它。因此 vLLM 对每个 token 跑第 20 层以产出全局 KV，而第 21–39 层只在每个请求的最后 128 个 token 上运行。对长提示词来说，这跳过了近一半的模型。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/dsv41-swa-decoder.html)

*图 3：在解码器中，每个 token 只需要第 20 层的全局 KV。第 21–39 层只在最后 128 个 token 上运行。可逐步查看，或[全屏打开](https://vllm.ai/blog-assets/interactive_pages/dsv41-swa-decoder.html)。*

### 面向裁剪层的 CUDA graph

裁剪之后，第 21–39 层的 GPU 工作量太少，若以 eager 方式运行，kernel 启动开销会占主导，GPU 大部分时间空闲。它们的输入形状也与第 0–20 层不同，所以两部分无法捕获进同一个 CUDA graph。vLLM 的可分段（breakable）PIECEWISE graph 本来就会在模型中间断开，这给了我们天然的切分点：第 0–20 层按完整 batch 捕获，第 21–39 层按裁剪后的 batch 单独捕获。这让 CUDA graph 能用于裁剪后的预填充，并让第 21–39 层使用自己的捕获尺寸以获得更好的 graph 覆盖率。

SWA 有界重放对 DeepSeek-V4.1 默认开启，由 `--[no-]swa-bounded-replay` 控制。

### 精度与性能结果

虽然 SWA 有界重放并不精确，但 DeepSeek 报告的质量损失可以忽略。我们在 vLLM 上用 GSM8K、GPQA 等基准做了确认，没有观察到有意义的精度差异（差距在约 1.5 个标准误以内）。

性能方面，编码器侧用每次命中重放一个窗口的预填充换缓存空间，所以加速来自解码器侧。我们在三种设置下测量单请求预填充 TTFT：关闭重放；开启重放但不带解码器 CUDA graph（第 21–39 层 eager 运行，且只裁剪 eager 步骤）；开启重放并带解码器 CUDA graph。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/dsv41-prefill-ttft.html)

*图 4：DeepSeek-V4.1-Flash 在 SWA 有界重放关闭与开启、有与没有解码器 CUDA graph 下的单请求预填充 TTFT（ms）。NVIDIA GB200 上 3 次运行的中位数，前缀缓存关闭。百分数相对关闭重放计算（越低越好）。悬停柱形可看绝对 TTFT，或[全屏打开](https://vllm.ai/blog-assets/interactive_pages/dsv41-prefill-ttft.html)。*

**带 CUDA graph 的解码器重放把预填充计算时间削减 30–40%。**CUDA graph 对短提示词最重要，那里 kernel 启动是瓶颈：没有它，启动开销超过 GPU 省下的时间，重放反而比基线慢（DEP2 上 1K 时最多 +12%）。对长提示词，GPU 工作量足以掩盖启动开销，所以 eager 重放已经拿到大部分收益，CUDA graph 再多加几个点。

## Kernel

DeepSeek 在发布 DeepSeek-V4.1-Flash 的同时，在其三个仓库中发布了新 kernel。DeepSelect 是面向 DeepSeek 稀疏注意力的新 top-k 库。DeepGEMM 增加了稀疏 indexer kernel 和若干 GEMM 相关的融合 kernel。FlashMLA 增加了 NVFP4 KV 缓存支持和融合注意力 kernel MegaAttention。我们已将其中若干开源 kernel 集成进 vLLM，并在 [#57448](https://github.com/vllm-project/vllm/issues/57448) 中跟踪进度。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/dsv41-kernel-fusion.html)

*图 5：DeepSeek-V4.1 的单层前向传播。金色轮廓标出 kernel 融合及其对应的 vLLM PR。可逐步查看低延迟与高吞吐路径，点击 FULL LAYER 查看整层，或[全屏打开](https://vllm.ai/blog-assets/interactive_pages/dsv41-kernel-fusion.html)。*

**Mega-mHC（[#56962](https://github.com/vllm-project/vllm/pull/56962)）。**Mega-mHC 把 mHC 链融合为一个 kernel：post 步骤、delayed-pre 步骤和 RMSNorm。它取代了原有的 TileLang 融合路径，DeepGEMM 的实现如今跑得更快。该 kernel 在 NVIDIA GB200 上比 TileLang 版本快 1.14–1.51 倍。

**Mega-Gate（[#56266](https://github.com/vllm-project/vllm/pull/56266)）。**Mega-Gate 把 MoE 路由器（gate GEMM、专家打分、偏置和 top-k 选择）融合为一个 kernel。此前这些操作是一次 GEMM 加一个独立的 top-k kernel，多付出一次启动和一次分数在内存中的往返。这一融合在中型 batch size 下带来 1.18–1.31 倍 kernel 加速。

**mHC 多流重叠（[#57603](https://github.com/vllm-project/vllm/pull/57603)）。**在 V4.1 中，mHC 系数错开了一个子层，因此下一个接缝处的系数 GEMM 只读取在注意力或 FFN 运行之前就已存在的残差流。双方都不需要对方的输出，直到下一个 post/pre 步骤把它们合并。在小 batch size 下，vLLM 现在在一个侧 CUDA 流上并行于注意力和 FFN 计算下一个 mHC 块的系数。这隐藏了原本会落在延迟受限解码关键路径上的工作。在 TP4 低延迟场景下，这降低约 4% 的延迟。

**稀疏 MQA logits（[#56254](https://github.com/vllm-project/vllm/pull/56254)）。**在 V4.1 中，较后的 indexer 层从固定的 16K 候选位置集合中挑选 top-k。之前的实现对整个上下文计算分数，再在打分前屏蔽所有非候选块。DeepGEMM 的稀疏 kernel 只对候选者打分，因此开销不再随上下文增长。在 NVIDIA GB300 上每层计算，8K token 时快 1.2 倍，512K 时快 14–23 倍。在 4× NVIDIA GB300 上端到端，解码提升 3–6%。预填充在 512K 时快 1.43 倍，1M 上下文时快 2 倍。

**带 NVFP4 压缩 KV 的 MegaAttention（[#56935](https://github.com/vllm-project/vllm/pull/56935)）。**FlashMLA 的 MegaAttention kernel 在一次启动中完成 query RoPE、稀疏注意力、输出的逆 RoPE 和 FP8 转换，并直接写入输出投影要读的缓冲区。这去掉了独立的 kernel 以及注意力与下一层之间的内存往返。它还读取一种新的 NVFP4 压缩 KV 格式，比之前的 FP8 KV 缓存小 45%。MegaAttention 还通过激进的融合消除算子间的 HBM 写入，把 kernel 效率提升了 1.45 倍。

**低延迟融合 WO-A kernel（[#58634](https://github.com/vllm-project/vllm/pull/58634)）。**针对 Blackwell 上的小解码 batch，我们把逆 RoPE、FP8 量化、WO-A batch GEMM 和 MXFP8 重量化融合为单个 CuTe-DSL kernel，把 WO-B 之前的链路从三个 kernel 减少到一个。关键思路是让中间激活保持在片上，让数据搬运与计算流水化，避免在小 batch size 下占主导的额外 kernel 启动和全局内存往返。这将融合 WO-A 路径最多提升约 2.1 倍，在低并发下带来最多约 6–7% 的 token 间延迟降低。

**Engram。**V4.1 的 Engram 层从两个以哈希 token n-gram 为键的大型 FP8 表中查找行。每步只读取少数几行，因此表的放置和查找延迟比算力更重要。我们异步预取 CPU 卸载的 Engram 查找，让主机内存访问与解码器计算重叠，加速低 batch 解码（[#56512](https://github.com/vllm-project/vllm/pull/56512)）。Engram 头采用统一的 TP/DP 方案分片，同机的 DP 副本共享同一份主机侧表，避免冗余拷贝和查找路径上的任何 DP 通信（[#57651](https://github.com/vllm-project/vllm/pull/57651)）。对这些驻留主机的大表，我们还支持透明大页（THP）以降低缺页开销，预填充的查找 kernel 最多快 10 倍（[#56926](https://github.com/vllm-project/vllm/pull/56926)）。我们还为没有足够大页可用的场景添加了优化（[#59327](https://github.com/vllm-project/vllm/pull/59327)）。

## 智能体性能

我们用 SemiAnalysis AgentX 基准作为代表性智能体服务负载来测量性能（详见我们的[上一篇文章](https://vllm.ai/blog/2026-09-08-vllm-agentx)）。这些优化合在一起，让 vLLM 相比我们发布首日的实现取得了显著的性能提升。如图 6 所示，我们的低延迟结果相比首日提升 1.9 倍，高吞吐结果提升约 5 倍。

![](https://vllm.ai/blog-assets/figures/2026-10-07-deepseek-v41-flash/agentx-results.png)

*图 6：vLLM 从模型发布首日到 10 月 2 日的 SemiAnalysis AgentX 结果（[来源](https://inferencex.semianalysis.com/inference/deepseek-v41-flash?i_seq=agentic-traces&i_xmode=interactivity&g_model=DeepSeek-V4.1-Flash&i_gpus=gb300_vllm&i_dstart=2026-09-11&i_dend=2026-10-02&i_metric=y_tpPerGpu)）。*

低延迟服务方面，我们使用 TP4 加 FlashInfer 注意力。小 batch 解码主要受内存带宽限制，所以把模型权重分片到四块 GPU 上正合适。我们也试过 MegaAttention，但它的主要优势在高吞吐场景，那里融合更有发挥空间。在 TP4 下这个收益小得多，我们的运行中 FlashInfer 最终更快。

高吞吐方面，我们切换到 DEP2，使用 DP 注意力并把专家拆分到各 GPU。由于 V4.1 在所有头之间共享一份 KV latent，TP 会在各 GPU 间复制 KV 缓存。DP 避免了这种复制：每块 GPU 只为它服务的请求存储 KV，会话亲和（session affinity）保持前缀缓存在多轮之间的局部性。MegaAttention 进一步用 NVFP4 削减每请求的 KV 占用，相比 FP8 几乎减半，提升了单 GPU 并发。

值得注意的是，V4.1 内存效率很高，整个基准期间都不需要 KV 缓存卸载。我们预计在更高并发配合 P/D 分离时，KV 缓存卸载会开始发挥作用。

SWA 有界重放加上预填充侧 kernel 优化，也大幅改善了 TTFT。

![](https://vllm.ai/blog-assets/figures/2026-10-07-deepseek-v41-flash/ttft-vs-throughput.png)

*图 7：优化后的 TTFT 与吞吐量对比（[来源](https://inferencex.semianalysis.com/inference/deepseek-v41-flash?i_seq=agentic-traces&i_xmode=ttft&g_model=DeepSeek-V4.1-Flash&i_best=0&i_gpus=gb300_vllm&i_metric=y_tpPerGpu&i_dstart=2026-09-11&i_dend=2026-10-02)）。*

图 7 展示了优化后的 TTFT–吞吐量权衡。在约 100K 吞吐量处，三项优化相结合使 TTFT 下降近 70%：

- SWA 有界重放让模型上半部分只处理最后 128 个 token，把预填充计算大致砍半。
- CUDA graph 让裁剪后的小重放在 GPU 上保持快速，而不是受制于 CPU 的 kernel 启动，因此我们能拿到全部加速。
- kernel 改进加速了模型计算。

## 致谢

我们感谢 DeepSeek 开源 DeepSeek-V4.1-Flash 及相关 kernel，感谢 Inferact 团队完成初期模型适配与优化，感谢 NVIDIA 的协作与支持，感谢 SemiAnalysis 提供 AgentX 基准。
