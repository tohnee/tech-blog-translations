---
title: "Qwen3.8-2.4T 的 PD 分离服务"
title_en: "PD Serving of Qwen3.8-2.4T"
date: 2026-09-21
source: https://vllm.ai/blog/2026-09-21-qwen38-pd-serving
crawled: 2026-12-22
translated: 2026-12-22
---

# Qwen3.8-2.4T 的 PD 分离服务

> 原文：[PD Serving of Qwen3.8-2.4T](https://vllm.ai/blog/2026-09-21-qwen38-pd-serving) · vLLM 博客

作者：vLLM 团队

[#performance](https://vllm.ai/blog/tags/performance)[#qwen3.8](https://vllm.ai/blog/tags/qwen3.8)[#disaggregation](https://vllm.ai/blog/tags/disaggregation)

## TL;DR

在这篇博客中，我们展示在 GB300 NVL72 集群上用 vLLM 对 Qwen3.8-2.4T 模型进行 PD 分离服务（预填充-解码分离服务）在 8K/1K 负载上的最新性能结果。在高吞吐场景中，vLLM 达到了每 GPU **5000** 的总 token 吞吐量；在低延迟场景中达到每用户 **180** 个生成 token——两者都呈现在下方的[帕累托前沿](#性能结果)上。本文详细解释我们如何取得这些结果，并给出精确的 srt-slurm recipe，让任何人都能通过本地服务验证和复现。但更重要的是——我们描述了制定这些 recipe 时使用的决策过程。这甚至比性能结果本身更重要，因为它让你能在 vLLM 上为你想要的任何模型榨出 PD 分离服务的性能。

## 引言

最近，我们发布了 Qwen3.5 PD 分离服务的[结果](https://vllm.ai/blog/2026-08-06-qwen35-25k-tps)，展示了 vLLM 可以达到 25K Total TPS/GPU。紧接着，新的 Qwen 家族前沿模型发布：Qwen3.8-2.4T。在这篇文章中，我们转向 Qwen3.8-2.4T 的 PD 分离服务，并给出完整的帕累托前沿。

在之前的 Qwen3.5 研究中，我们主要关注帕累托曲线的左半部分，目标是最大化 Total TPS/GPU。这一次，我们更进一步，构建了完整的帕累托前沿，同时覆盖其左半（高吞吐）和右半（低延迟）部分。换句话说，除了面向吞吐量的配置，我们还确定了最大化交互性（即每用户 Gen TPS）的最优 PD recipe。

同样重要的是，这篇博客不只是关于最终数字。我们还逐步拆解了调优过程：我们如何选择测量对象、如何识别瓶颈，以及如何迭代出更好的 PD 配置。我们的目标是让这套工作流程对任何想为其他模型调优服务性能的人都可理解、可复用。

## 最大化吞吐量

我们要最大化的第一个指标是每 GPU 总 token 吞吐量。该指标取决于并发：解码引擎同时服务的请求越多，吞吐量越高。
限制并发的是 KV 缓存容量，因为每个活跃请求都占用其中一片。因此 KV 缓存大小是任何拓扑都要回答的第一个问题，它一分为二：单个请求消耗多少缓存，以及模型权重加载、vLLM 服务器为自身工作分配空间之后，GPU 上还剩多少。本章余下部分逐一解决这两半，得出 Qwen3.8-2.4T 在单块 GB300 上理论上可达到的最大并发。

### 单请求 KV 缓存估算

Qwen3.8-2.4T 有 92 层：69 个 GDN 层和 23 个 Full-Attn 层，每层都有一个 MoE 块（92 × 512 专家）。GDN 和 Full-Attn 是 BF16，MoE 是 NVFP4。权重分类如下：

- 91 GiB——模型的非专家权重（GDN 权重 60 GiB，Full-Attn 权重 19 GiB）
- 1242 GiB——模型的专家权重

由于 Qwen3.8-2.4T 是混合模型，其状态由两部分组成，且计量方式截然不同：Full-Attn 状态随每个 token 增长，而 GDN 状态按请求存储。

Full-Attn 状态按 token 存储。一个 token 每层需要 2 KiB：

![每个 token 的 Full-Attn 状态：num_key_value_heads 4 × head_dim 256 × float8_e4m3fn 1 字节，K 和 V 各一份再乘 2，共 2048 B = 2 KiB。](https://vllm.ai/blog-assets/figures/2026-09-21-qwen38-pd-serving/full-attn-state-per-token.svg)

每个 token 的 Full-Attn 状态：num\_key\_value\_heads 4 × head\_dim 256 × float8\_e4m3fn 1 字节，K 和 V 各一份再乘 2，共 2048 B = 2 KiB。

GDN 状态**按请求**而不是按 token 存储，这一点很重要。它由两部分组成。

- Conv 状态——因果卷积的最后 kernel-1 个输入，每通道一个滤波器，其中通道是 q、k、v 拼接：

![每请求 GDN conv 状态：q 和 k 为 linear_key_head_dim 128 × linear_num_key_heads 16 × 2（q、k 各一份），v 为 linear_value_head_dim 128 × linear_num_value_heads 128；整体乘 linear_conv_kernel_dim 减 1 即 3，再乘 bfloat16 的 2 字节，共 122,880 B = 120 KiB。](https://vllm.ai/blog-assets/figures/2026-09-21-qwen38-pd-serving/gdn-conv-state-per-request.svg)

每请求 GDN conv 状态：q 和 k 为 linear\_key\_head\_dim 128 × linear\_num\_key\_heads 16 × 2（q、k 各一份），v 为 linear\_value\_head\_dim 128 × linear\_num\_value\_heads 128；整体乘 linear\_conv\_kernel\_dim 减 1 即 3，再乘 bfloat16 的 2 字节，共 122,880 B = 120 KiB。

- SSM 状态——容纳整个上下文的循环矩阵：

![每请求 GDN SSM 状态：linear_num_value_heads 128 × linear_value_head_dim 128 × linear_key_head_dim 128，乘 bfloat16 的 2 字节，共 4,194,304 B = 4 MiB。](https://vllm.ai/blog-assets/figures/2026-09-21-qwen38-pd-serving/gdn-ssm-state-per-request.svg)

每请求 GDN SSM 状态：linear\_num\_value\_heads 128 × linear\_value\_head\_dim 128 × linear\_key\_head\_dim 128，乘 bfloat16 的 2 字节，共 4,194,304 B = 4 MiB。

合计：GDN 状态需要 4 MiB + 120 KiB = 4216 KiB。

vLLM 按块分配 KV 缓存，块必须足够大，以容纳一个 GDN 状态或若干 Full-Attn 状态。对 Qwen3.8-2.4T，GDN 状态以 `4216 KiB / 2 KiB = 2108` 倍压倒 Full-Attn 状态。块大小因此由 GDN 状态决定并按 16 字节对齐，于是 `align(2108, 16) = 132 * 16 = 2112` 个 token 装进一个块，使块大小为 `2112 × 2 KiB = 4.125 MiB`。

分离式服务中要记住一点：预填充和解码各自独立计算块大小，但 KV 缓存传输要求二者匹配。如果不匹配，就手动把 `--block-size` 设为两侧都足以容纳 GDN 状态的值，代价是浪费一些 KV 缓存空间。

算出单个块的大小后，我们可以求出一个完整请求占用多少 KV 缓存，进而估算测量中可期望的最大并发。这个计算需要负载估计。我们固定 ISL=8192 和 OSL=1024——即所谓长 ISL、解码受限的测试场景。

一个请求横跨 ISL、OSL，加上 OpenAI API 请求所用聊天模板的一点预留。按每块 2112 token、23 个 Full-Attn 层和 69 个 GDN 层计，每请求开销可以这样计算：

$Ntok=ISL+OSL+chat template=8192+1024+...\approx10240tokensBFull-Attn=⌈Ntok2112⌉\times23=5\times23=115blocksBGDN=1\times69=69blocksBtotal=BFull-Attn+BGDN=115+69=184blocksMreq=184\times4.125MiB=759MiB$

Full-Attn 状态随 token 数增长，因此每 2112 token 在 23 层中各需一个块。GDN 状态按请求固定，因此在 69 层中各需恰好一个块。把总量拆成两部分：

$M_{Full-Attn}=115\times4.125MiB=474MiB,M_{GDN}=69\times4.125MiB=285MiB$

KV 缓存使用模型加载和所有其他预留之后剩余的 GPU 显存，所以第一步是确定每一个会分配显存的消费者。

### KV 缓存容量

GB300 起步提供 279 GB。最初驱动程序开销占去 2.28 GiB。因此 vLLM 启动时总共有 276.62 GiB。在 vLLM 服务器启动之前，CUDA context 已占用约 3.13 GiB。这部分显存我们完全无法控制，也无从调整。

在此基础上，vLLM 默认把 276.62 GiB 基线的 8% 留给无法预先预测的部分——激活内存峰值及类似效应。这就是 `gpu_memory_utilization` 设置所控制的。这样我们剩下约 254 GiB。

另有 2.90 GiB 进入 NCCL 缓冲区、分配器和其他与 PyTorch 无关的部分。因此在权重加载之前，我们有 `276.62 × 0.92 − 3.13 − 2.90 = 248 GiB`。

#### 峰值激活

权重加载后，vLLM 会在 eager 模式（即不使用 CUDA 图）下测量一个模型步消耗多少显存。这是必要的，因为 CUDA 图本身有最大尺寸上限，而推理时 batch 大小可能超过该上限——我们总得跑完这一遍，那时就需要 eager 模式。这类情况当然因性能下降而应尽量避免，但实践中无法保证运行时从不发生。eager 模式的前向以 `max_num_batched_tokens` 个 token 运行，因此激活峰值是在最坏情况下测得的。

估算显存消耗最简单的方法，是对你感兴趣的解码拓扑用聚合模式做几次试跑。对本文覆盖的拓扑，我们得到如下每引擎峰值激活：

| 运行 | 拓扑 | MTP | max-num-seqs | max-num-batched-tokens | 峰值激活 (GiB) |
| --- | --- | --- | --- | --- | --- |
| 1 | TP8 | + | 20 | 96 | 0.57 |
| 2 | TP8 | + | 32 | 144 | 0.58 |
| 3 | TP8 | + | 80 | 336 | 0.56 |
| 4 | TP8 | + | 272 | 1104 | 1.91 |
| 5 | TP4DP4 | + | 80 | 336 | 1.72 |
| 6 | TP4DP4 | + | 272 | 1104 | 2.24 |
| 7 | TP4DP4 | − | 528 | 544 | 1.83 |
| 8 | TP4DP4 | − | 656 | 672 | 2.15 |

#### CUDA 图

之后，vLLM 捕获 CUDA 图。图的显存必须预分配在静态地址上，这意味着图所需的显存必须在捕获**之前**估算。

截至目前，vLLM 的做法如下。首先枚举服务器配置可用的每个图尺寸。同一时刻只能回放一个图，且图越大，峰值消耗的显存越多——所以至少必须为最大的一个留出空间。下一个问题是其余的图还需要多少额外显存，而这里的情形与 eager 运行不同：一张图被捕获后，回放它会复用完全相同的地址。再捕获第二大的图，你会发现它在第一张图已用显存之上还多花了一些显存 $Δ$。

为了节省预热时间，vLLM 随后做了如下假设：每个后续图都增加同样的 $Δ$。CUDA 图所需显存按 $M_{largest}+(n-1)Δ$ 计算，其中 $M_{largest}$ 是最大图的显存，$n$ 是图的总数。由于图使用静态地址，又由于我们无法在启动时全部捕获它们，我们只能用该估算提前认领全部数量。

实践中，估算常常大幅超过图实际所需。要亲自测量，可以对解码拓扑用聚合模式、带 `compilation-config: '{"cudagraph_mode": "FULL_DECODE_ONLY"}'` 与 `max-cudagraph-capture-size` 做试跑。

对本文覆盖的拓扑，我们得到如下 FULL 模式下每引擎的显存消耗：

| 运行 | 拓扑 | MTP | # 图 | 预留 (GiB) | 实际使用 (GiB) | 从未使用 (GiB) | % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | TP8 | + | 11 | 0.91 | 0.59 | 0.32 | 54% |
| 2 | TP8 | + | 17 | 1.28 | 0.82 | 0.46 | 56% |
| 3 | TP8 | + | 37 | 1.87 | 1.88 | −0.01 | −1% |
| 4 | TP8 | + | 85 | 7.93 | 6.04 | 1.89 | 31% |
| 5 | TP4DP4 | + | 37 | 8.35 | 6.52 | 1.83 | 28% |
| 6 | TP4DP4 | + | 85 | 7.56 | 9.90 | −2.34 | −24% |
| 7 | TP4DP4 | − | 52 | 8.29 | 7.51 | 0.78 | 10% |
| 8 | TP4DP4 | − | 60 | 8.95 | 8.07 | 0.88 | 11% |

这张表也清楚说明了为什么 `gpu_memory_utilization` 预留从一开始就存在。其中一些运行里，图使用的显存超过了初始估算，正是这份额外预留让这种情况不至于变成 OOM。

值得注意的是，留给 KV 缓存的显存空间取决于 CUDA 图**估算**而非图运行时实际用量，因此 KV 缓存大小直接取决于该估算的好坏。在我们的例子中这是一个不错的估算，但如果你想优化最后的几个百分点，或许应该手动估算图大小。vLLM 的图估算机制当然值得进一步研究和改进，因为随着 Qwen3.8、Kimi-K3 和 DSV4 这样超过万亿参数的前沿模型出现，这个问题变得紧迫。

#### 每引擎最大并发

现在是时候把前面的结果汇总，计算对我们的模型 vLLM 每个引擎能处理多少请求。如前所述，GB300 给我们 276.62 GiB。其中一部分被 `gpu_memory_utilization` 预留。我们使用默认值 `gpu_memory_utilization=0.92`。因此每引擎初始可用显存为 `276.62 GiB × 0.92 = 254.5 GiB`。

下表中除最后一列外都是测量值：这些是 vLLM 服务器启动时报告的数字。最后一列由它们推导——用 KV 缓存大小除以单个请求所需的 759 MiB，即上文[单请求 KV 缓存估算](#单请求-kv-缓存估算)中的计算：

$reqs/engine=\frac{M_{KV cache}}{M_{req}}=\frac{M_{KV cache}}{759MiB}$

这是一个简单的除法，它刻意忽略了 MTP 为投机 token 预留的额外 KV 槽位，因此对 MTP 行请把它视为上界而非实际可达到的并发。

| 运行 | 拓扑 | MTP | CUDA ctx (GiB) | 非 torch (GiB) | 权重 (GiB) | 峰值激活 (GiB) | 图估算 (GiB) | KV 缓存 (GiB) | 请求/引擎 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | TP8 | + | 2.54 | 0.72 | 169.28 | 0.57 | 0.91 | 83.00 | 112.0 |
| 2 | TP8 | + | 2.54 | 0.72 | 169.28 | 0.58 | 1.28 | 82.63 | 111.5 |
| 3 | TP8 | + | 2.54 | 1.19 | 169.28 | 0.56 | 1.87 | 81.60 | 110.1 |
| 4 | TP8 | + | 2.54 | 2.40 | 169.28 | 1.91 | 7.93 | 72.97 | 98.4 |
| 5 | TP4DP4 | + | 3.13 | 1.98 | 108.71 | 1.72 | 8.35 | 133.74 | 180.4 |
| 6 | TP4DP4 | + | 3.13 | 2.22 | 108.71 | 2.24 | 7.56 | 133.77 | 180.5 |
| 7 | TP4DP4 | − | 3.13 | 2.90 | 107.51 | 1.83 | 8.29 | 133.96 | 180.7 |
| 8 | TP4DP4 | − | 3.13 | 3.03 | 107.51 | 2.15 | 8.95 | 132.85 | 179.2 |

从这张表我们可以得出几点观察。首先，在我们测量的所有情形中，既非权重又非 KV 缓存的显存开销约 20 GiB，约占可用总显存的 7%。其次，留给模型权重的空间随拓扑变化很大。最大化每 GPU 总 token 吞吐量需要高并发，而并发最终受 KV 缓存可用显存限制。释放更多显存的唯一办法是缩小模型自身所需——这正是追逐顶级并发时解码应使用 TP4DP4 拓扑的原因。

## 测量预填充性能

迈向目标的下一个重要步骤是把预填充性能与解码分开测量。这意味着在纯预填充负载（ISL/OSL=8192/2）上运行聚合服务。这将告诉我们分离式服务中预填充端点应选择的最佳拓扑。这种分别测量纯预填充与纯解码负载的方法，让我们能挑选最佳拓扑，并大幅减少测量 PD 分离服务性能所需的工作量。我们为预填充选择了以下拓扑：

- TP4DP2+EP
- TP2DP4+EP
- TP4DP4+EP
- TP2DP8+EP
- DP16+EP
- TP1PP6+EP
- TP1PP8+EP
- TP8+EP
- TP16+EP

以下是我们的测量结果：

![图 1：GB300 上 ISL/OSL 8192/2 的预填充每 GPU 总 token 吞吐量与并发的关系。](https://vllm.ai/blog-assets/figures/2026-09-21-qwen38-pd-serving/prefill-throughput-vs-concurrency.png)

图 1：GB300 上 ISL/OSL 8192/2 的预填充每 GPU 总 token 吞吐量与并发的关系。

可以看到，在并发 $\le16$ 时 **TP4DP2+EP** 拓扑表现最佳。并发更大时 **TP2DP4+EP** 开始占优。

## 测量解码性能

解码我们如法炮制。我们以纯解码负载（ISL/OSL=1/1000）运行聚合服务。我们选择了以下拓扑：

- TP2DP4+EP
- TP4DP8+EP
- TEP8
- TEP16

另外，我们尝试启用带 3 个投机 token 的 MTP，因为它应该有助于获得更好的性能结果。

以下是我们的测量结果：

![图 2：GB300 上 ISL/OSL 1/1000 的解码每 GPU 总 token 吞吐量与并发的关系。](https://vllm.ai/blog-assets/figures/2026-09-21-qwen38-pd-serving/decode-throughput-vs-concurrency.png)

图 2：GB300 上 ISL/OSL 1/1000 的解码每 GPU 总 token 吞吐量与并发的关系。

可以看到，首先 MTP 大幅提升性能，直到 KV 缓存可用空间不足为止。同样，并发 $\le256$ 时最佳拓扑是 **TEP8 with MTP**，随后在并发 512 和 1024 时 **TEP8** 拓扑占优，而在高并发 $\ge2048$ 时 **TP4DP4+EP** 胜过其他所有拓扑，因为相比 TEP8 拓扑它有更多 KV 缓存空间。

现在我们拥有了分离式帕累托测量所需的一切。

## 分离式性能结果

### 环境搭建

测量在一台通过 NVLink72 连接的 GB300 集群上进行。我们使用 ISL/OSL = 8192/1024，并发从 1 到 2560。性能在固定的解码拓扑和恒定的解码端点数上测量。此设置中，解码侧使用一个端点、8 或 16 个 GPU：

- 1×TEP8
- 1×TP4DP4+EP

预填充侧，我们评估了从 1 到 4 个端点的配置，每个端点使用 8 到 32 个 GPU：

- 1×TEP8
- 1×TP4DP2+EP
- {1,2,3,4}×TP2DP4+EP

要复现结果，请使用 [Qwen3.8-2.4T NVFP4](https://huggingface.co/Inferact/Qwen3.8-2.4T-A95B-NVFP4) 模型、最新的 vLLM `vllm/vllm-openai:nightly-a9a17` Docker 镜像（vLLM 版本 `v0.26.1rc1.dev1177+ga9a17e709`）、[Dynamo](https://github.com/ai-dynamo/dynamo) `1.2.0.dev20260526`、[srt-slurm v1.0.98](https://github.com/NVIDIA/srt-slurm/releases/tag/v1.0.98) 和 [AIPerf](https://github.com/ai-dynamo/aiperf/releases/tag/v0.12.0) 工具。本文使用的所有 recipe 都在 [srt-slurm-recipes 仓库](https://github.com/NVIDIA/srt-slurm-recipes/tree/main/recipes/multi-node/Qwen3.8/GB300/8k1k/vllm/disagg) 中提供。

### 精度结果

我们做的第一件事是对所有选定的 PD 分离服务配置进行精度验证。同一仓库中提供了你可以用 srt-slurm 自己运行的[精度 recipe](https://github.com/NVIDIA/srt-slurm-recipes/tree/main/recipes/multi-node/Qwen3.8/GB300/8k1k/vllm/disagg/accuracy)。我们使用标准的 GSM8K（Grade School Math 8K）基准。每个 PD 配置的最终精度结果都是 **95%**。现在我们可以进入性能测量。

### 性能结果

各配置的帕累托曲线如下所示。每条曲线都是单个部署在并发上的扫描，因此每个点只能由它所在曲线的配置达到。

![图 3：各分离式配置的帕累托曲线，GB300 上 ISL/OSL 8192/1024。](https://vllm.ai/blog-assets/figures/2026-09-21-qwen38-pd-serving/pareto-curves-by-configuration.png)

图 3：各分离式配置的帕累托曲线，GB300 上 ISL/OSL 8192/1024。

把它们全部合并就得到最终帕累托前沿：

![图 4：分离式服务的最终帕累托前沿，GB300 上 ISL/OSL 8192/1024。](https://vllm.ai/blog-assets/figures/2026-09-21-qwen38-pd-serving/pareto-frontier.png)

图 4：分离式服务的最终帕累托前沿，GB300 上 ISL/OSL 8192/1024。

## 结论

在这篇博客中，我们展示了为前沿 Qwen 家族模型构建帕累托曲线这样一个复杂任务，如何被分解为若干个较小的独立步骤。最终我们达到了每 GPU **5K** 的总 token 吞吐量和 **180** gen tok/s/用户的交互性。

## 致谢

Artem Perevedentsev（NVIDIA）、Vadim Gimpelson（NVIDIA）、Xin Li（NVIDIA）

我们还要感谢 vLLM 社区成员对本文提到的部分优化工作的贡献和评审。
