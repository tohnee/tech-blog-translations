---
title: "vLLM 中的水印技术"
title_en: "Watermarking in vLLM"
date: 2026-09-24
source: https://vllm.ai/blog/2026-09-24-watermarking-in-vllm
crawled: 2026-12-22
translated: 2026-12-22
---

# vLLM 中的水印技术

> 原文：[Watermarking in vLLM](https://vllm.ai/blog/2026-09-24-watermarking-in-vllm) · vLLM 博客

作者：Raphaël Rialland（Mistral）、Simon Veitner（Red Hat）、Tomas Ruiz（Red Hat）

[#watermarking](https://vllm.ai/blog/tags/watermarking)[#sampling](https://vllm.ai/blog/tags/sampling)[#speculative-decoding](https://vllm.ai/blog/tags/speculative-decoding)[#performance](https://vllm.ai/blog/tags/performance)

## 什么是文本溯源，它为什么具有挑战性？

为数字内容确立溯源信息，对于在我们共享的信息中建立信任和问责至关重要。水印（watermarking）提供了一种解决方案：它通过对作品进行改动，来嵌入一条*关于该作品本身的消息* [[1]](#ref-1)，例如它的来源。图像和音频可以以细微扰动的方式嵌入水印，但由于文本的离散性质，这些技术并不适用于文本。我们不去试图扰动文本本身，而是以一种可被检测、但不改变期望输出分布的方式来影响生成过程。

给文本加水印既是科学挑战也是工程挑战，要得到一个实用的方案，我们必须在多项要求之间寻求平衡：

### 无失真

添加水印不应改变模型的期望输出分布 [[2]](#ref-2)：不应系统性地偏好某些词汇、写作风格或问题解法。

### 鲁棒性

生成的文本可能以多种方式被改动：被删减、被编辑、与其他语料混合，甚至被另一个 LLM 改写。一个好的水印系统要在这些修改之下仍能保留其溯源信号。

### 速度

加水印应给生成和检测带来尽可能小的延迟与内存开销。这在 vLLM 这样的高吞吐服务引擎中尤为重要。无论是服务对调度延迟变化敏感的小模型，还是词表很大的模型，都会出现变慢的情况。

### 最少的检测依赖

检测文本上的水印应需要尽可能少的信息：想要确定一段文字来源的用户，未必掌握关于其出处的额外信息，比如创作日期，或它可能是用哪个语言模型生成的。

这些期望的品质彼此拉扯：一个容易检测的强信号可能要求我们显著改变模型的输出，而避免依赖额外信息又限制了可用的算法。

例如：

- 附加在文件上的元数据可以被剥离，把数据复制进新文件时也不会保留。
- 红绿名单（red-green list）[[3]](#ref-3) 和直接数据水印可能导致输出分布失真。
- Unicode 替换很容易被清除和篡改。
- 文本建模技术（例如考察句子长度、异常词汇和表达）并不可靠。
- 锦标赛采样（tournament sampling）[[2]](#ref-2) 需要多轮处理，要高效实现而不影响推理速度并不容易

为了满足这些标准，我们利用了语言模型生成的一个天然属性：随机性。

## 利用 LLM 中的随机性

在每个生成步骤，语言模型为每个可能的下一个 token 赋予一个概率，然后从中采样一个。这个过程在可能续写的树中走出一条路径：其中一些路径比另一些更可能，但许多都是合法的最终输出。

普通的随机采样在每一步都抽取并丢弃新的随机值。而水印则从最近的上下文和每个候选 token 中派生出可复现的带密钥值（keyed value）。由于上下文和被选中的 token 都保留在输出中，持有密钥的检测器可以在生成之后重构这些值。带水印的文本会系统性地与这些值对齐，从而形成一个在足够长的序列上不断累积的信号。

下一节讨论如何在实现这一过程的同时保持模型最初的采样分布，从而让我们能够*可复现地*从模型可能的最终输出中选择一个。

## Gumbel-max 技巧

Gumbel-max 技巧是一种从类别分布中采样的技术。假设模型为每个候选 token $v$ 赋予概率 $p_{v}$：对每个 token，我们抽取独立的均匀随机变量 $U_{v}∼U(0,1)$，并将其变换为 Gumbel 随机变量：

$G_{v}=-log⁡ (-log⁡ U_{v})G_{v}∼Gumbel(0,1)$

采样得到的 token 为：

$v^{⋆}=argmaxv∈V (log⁡ p_{v}+G_{v})$

这一变换的一个值得注意的结果是：

$P(v^{⋆}=v)=p_{v}$

换句话说，向 token 的对数概率添加 Gumbel 噪声再取 argmax，会得到与普通随机采样完全相同的类别分布：事实上，[Model Runner v2 的标准采样路径](https://github.com/vllm-project/vllm/blob/f92b78f6ef9c9b28f60668da77af5b65645b1a45/vllm/v1/worker/gpu/sample/sampler.py#L341-L352)已经在使用这一过程。实践中，我们可以把 Gumbel 噪声直接加在 logits 上，从而避免 softmax，并让计算更容易并行。

![Gumbel-max 采样示例：table、mat、chair 的模型概率与 Gumbel 噪声结合。某一次抽样中 “mat” 胜出，而 20,000 次重复后几乎恢复出原始的 18%、57% 和 25% 分布。](https://vllm.ai/blog-assets/figures/2026-09-24-watermarking-in-vllm/gumbel-max-sampling.png)

Gumbel-max 采样示例：table、mat、chair 的模型概率与 Gumbel 噪声结合。某一次抽样中 “mat” 胜出，而 20,000 次重复后几乎恢复出原始的 18%、57% 和 25% 分布。

为了让这些随机抽取可复现，我们使用伪随机函数（PRF）[[4]](#ref-4)。PRF 以确定性的方式把一个密钥和一个输入映射到一个表现得像均匀随机抽取的值：由于相同的输入总产生相同的输出，检测器可以重构生成期间使用的值。我们把每个独立的均匀抽取 $U_{v}$ 替换为：

$U_{v}=PRF(K;w,v)$

其中 $K$ 是秘密水印密钥，$w$ 是最近的水印上下文（最后 $k$ 个 token）。

纳入 token ID 很重要，它让每个 token 得到不同的噪声；纳入最近上下文（默认使用最后 4 个 token）意味着我们施加的随机噪声在*几乎*每个生成步骤都不同；而秘密密钥让这一模式对不持有它的人不可预测。

生成器为每个候选 token 计算这些带密钥值，并选择带噪对数概率最大的 token。给定相同的密钥和上下文，这一选择可以被复现；但没有密钥时，它看起来就像一次普通的随机采样。

![柱状图比较 Qwen3.5-27B 在有无双密钥水印下的质量：GSM8K 93.0% 对 94.2%，MBPP 79.2% 对 77.2%，IFEval 90.7% 对 91.9%，误差棒相互重叠。](https://vllm.ai/blog-assets/figures/2026-09-24-watermarking-in-vllm/quality.svg)

柱状图比较 Qwen3.5-27B 在有无双密钥水印下的质量：GSM8K 93.0% 对 94.2%，MBPP 79.2% 对 77.2%，IFEval 90.7% 对 91.9%，误差棒相互重叠。

这赋予了该方法一个精确的无失真保证：对密钥取期望时，选中 token $v$ 的概率仍恰好是 $p_{v}$。然而，仅凭这一点并不能保证完整序列不失真。我们在“保持输出多样性”一节中进一步讨论这一局限及其解决方案。

## 检测水印

在检测时，我们逆向执行生成时使用的过程。它不需要访问模型权重或 logits，但需要知道秘密密钥和分词器（tokenizer）。

用户提供一段来源未知的文本给检测器。检测器把这段文本转换回 token ID。对每个 token $x_{t}$，检测器用其前文上下文和秘密密钥重新计算其伪随机值：

$U_{xt}=PRF(K;w_{t},x_{t})$

对未加水印的文本，观测到的 token 与其带密钥值相互独立，因此 $U_{xt}$ 表现得像均匀随机变量。而带水印的生成会偏好取值更大的 token。我们把每个值变换为 token 级分数：

$s_{t}=-log⁡(1-U_{xt})$

由于重复的上下文会复现相同的带密钥值，检测器对每个上下文只评分一次。如果文本未加水印，这些分数服从均值为 $1$ 的指数分布。它们的和

$S=\sum t=1ns_{t}$

因此服从形状参数为 $n$、尺度参数为 $1$ 的 Gamma 分布。这让我们能计算一个单侧 p 值：未加水印的文本产生至少与 $S$ 一样大的分数的概率。很小的 p 值是文本与水印相一致的证据。

![水印检测动画：每个 token 的密钥和前文上下文重构出带密钥噪声，进而得到 token 分数。分数求和后与未加水印的 Gamma 分布比较，得到 p 值。](https://vllm.ai/blog-assets/figures/2026-09-24-watermarking-in-vllm/watermark-detection-animation.gif)

水印检测动画：每个 token 的密钥和前文上下文重构出带密钥噪声，进而得到 token 分数。分数求和后与未加水印的 Gamma 分布比较，得到 p 值。

阈值的选择是在假阳性与假阴性之间做权衡。对于一个校准过的检验，$p\le0.01$ 会把大约 1% 的未加水印序列判为阳性。实践中，我们还可能针对多个密钥、分词器或水印配置进行检验。这会增大偶然得到大分数的机会，因此需要应用多重检验校正。随着候选数量增长，阈值变得更小，我们的检测力随之下降。

![1% FPR 下水印检测力随不同已评分 token 数量的变化，分别对应 1、10、100 个候选检验。创意写作在约 100 个 token 时接近 100% TPR；MBPP 上升较慢，在 400 个 token 时分别达到约 69%、49% 和 43%。](https://vllm.ai/blog-assets/figures/2026-09-24-watermarking-in-vllm/detection-power.svg)

1% FPR 下水印检测力随不同已评分 token 数量的变化，分别对应 1、10、100 个候选检验。创意写作在约 100 个 token 时接近 100% TPR；MBPP 上升较慢，在 400 个 token 时分别达到约 69%、49% 和 43%。

独立证据不断累积，检测就会变强：长输出提供更多可评分的 token，高熵步骤给水印更多影响 token 选择的时机。因此，短小或可预测的输出提供的信号较少。

由于信号被编码进 token 选择本身，复制粘贴一段足够长的文字会保留其证据。修改文本会扰乱被修改 token 附近的分数，但一旦这些 token 不再处于后续 token 的最近上下文中，信号就保持完好。

## 这在 vLLM 中是如何实现的

该实现最初在[水印 RFC](https://github.com/vllm-project/vllm/issues/53916)中提出，其中强调水印必须与最终 token 采样和投机解码集成。因此我们把它直接集成进了 Model Runner v2 的采样管线。[初始实现（PR #54053）](https://github.com/vllm-project/vllm/pull/54053)把 `GPUWatermarkSampler` 连接到算法特定的 `Watermarker`，使不同方案可以共享相同的请求和批处理。

朴素的实现会物化一个 `[batch, vocabulary]` 的噪声张量，造成大量临时存储和内存流量。vLLM 则把伪随机数生成、Gumbel 变换和 argmax 规约融合为单个 GPU kernel。Philox 每次调用生成四个值，使 kernel 可以一次处理四个连续的 token ID。

一个按行的掩码让同一个融合采样器既能对带水印的请求使用带密钥噪声，也能对未加水印的请求或重复上下文使用普通随机性。

![Qwen3.5-27B（MTP-3）在 batch size 1–256 下的解码吞吐量。带水印与未加水印的曲线全程紧密重叠，表明吞吐量没有出现一致的变化。](https://vllm.ai/blog-assets/figures/2026-09-24-watermarking-in-vllm/decode-throughput.svg)

Qwen3.5-27B（MTP-3）在 batch size 1–256 下的解码吞吐量。带水印与未加水印的曲线全程紧密重叠，表明吞吐量没有出现一致的变化。

在八个密钥上，各 batch size 的匹配平均吞吐量变化在 −1.1% 到 +2.0% 之间，没有显著的变慢。

## 挑战

水印有一些重大的挑战，需要特别有意思的解决方案。下面讨论其中最重要的两个：与投机解码的交互，以及输出多样性的下降。

### 投机解码

投机解码从草稿分布提出 token，并对照目标分布决定接受与否。对两个分布施加相同的水印可以各自保持分布不变，但会减少二者的重叠、降低接受率。vLLM 转而采用[双密钥实现（PR #56122）](https://github.com/vllm-project/vllm/pull/56122)：$K_{D}$ 用于被接受的草稿 token，而 $K_{T}$ 用于目标残差 token 和 bonus token。分开密钥既保持了普通的接受率，又让目标采样独立于被拒绝的草稿提案。

最终文本会包含由其中一个密钥或另一个密钥加水印的 token，因此评分时必须同时使用两个密钥并合并二者的分数。遗憾的是，这会稀释两个密钥的信号，导致检测信号减弱。

$s_{i}=(1-α)\cdot s_{KD}+α\cdot s_{KT}$

这一加权可以校准，以反映每个 token 的预期来源以及它携带的信号量。例如，草稿 token 在“容易”（因而低熵）时更常被接受，意味着它们携带的水印信号较少。

### 保持输出多样性

单 token 无失真只保证每个生成步骤处的分布，而不保证完整序列上的分布。如果某个上下文重复出现，其带密钥噪声也随之重复，使普通采样本会独立做出的 token 选择产生相关（见下例）。单序列无失真是更强的保证：完整序列上的分布也保持不变。

例如，设想一个固定密钥使模型生成如下序列：

```
1 + 1 +       -> 1   context: (1, +, 1, +)
1 + 1 + 1     -> +   context: (+, 1, +, 1)
1 + 1 + 1 +   -> 1   context: (1, +, 1, +)
```

再次生成 `1` 之后，上下文 `(1, +, 1, +)` 已经重复。固定密钥因此产生与之前相同的、偏好生成 `1` 的伪随机值。如果模型的概率也相似，或者偏置足够强，它很可能再次选择 `1`：此时生成可能陷入无限重复循环。

```
1 + 1 + 1 + 1 + 1 + (...)
```

这是最坏情况，但这种跨上下文的相关性一般会导致序列内多样性下降、退化行为增多、生成变长以及输出质量下降。

![Qwen3.5-2B 数学提示上的输出长度生存曲线：普通水印产生大量达到上限的长输出，双密钥减少了这种超长，而上下文去重则与未加水印的解码保持一致。](https://vllm.ai/blog-assets/figures/2026-09-24-watermarking-in-vllm/output-length-survival.svg)

Qwen3.5-2B 数学提示上的输出长度生存曲线：普通水印产生大量达到上限的长输出，双密钥减少了这种超长，而上下文去重则与未加水印的解码保持一致。

vLLM 通过[生成时上下文去重（PR #56233）](https://github.com/vllm-project/vllm/pull/56233)来解决这一问题：每当上下文重复时就跳过水印，从而保持单序列无失真。尽管每一步都要检查此前的生成中是否存在重复上下文，它在 Qwen3.5-27B 上最多也只让端到端吞吐量下降 0.19%。

我们还可以利用前面讨论过的双密钥水印方案，因为“某个 token 来自目标分布还是草稿分布”的随机性可以缓解这种不良行为的影响，并提升序列*之间*的多样性。更一般地，即使不用投机解码也可以使用双密钥路由 [[5]](#ref-5)：在生成期间随机选择使用哪个密钥。

## 快速上手

启动 vLLM 服务器时即可启用 Gumbel-max 水印：

```
vllm serve mistralai/Mistral-7B-Instruct-v0.3 \
  --watermark-config '{"algorithm":"gumbel","key":42}'
```

vLLM 还提供了一个[最小 HTTP 检测服务器示例](https://github.com/vllm-project/vllm/blob/main/examples/basic/online_serving/watermark_detection_server.py)，用匹配的分词器和水印密钥检查文本。配置与检测示例见[水印文档](https://docs.vllm.ai/en/latest/features/watermarking/)。

## 结论

vLLM 现已支持基于 Gumbel-max 算法的无失真水印，具备高效的 GPU 生成和投机解码支持。我们的评估表明，它在保持输出质量和多样性的同时，性能开销极小。

## 致谢

我们感谢 Wassim Bouaziz、Andy Lo、Nicolò Lucchesi、Victor Paltz、Leila Saidi 和 Mickaël Seznec 对本文的细致审阅与反馈，并感谢 Lucas Wilkinson 在实现与审阅中的贡献。

## 附录

### 吞吐量测量

测量使用 Qwen3.5-27B，单块 H100，MTP-3，输出 512 token。吞吐量值为八个带水印密钥和四个未加水印对照的中位数。

| Batch size | 未加水印中位数 (tok/s) | 带水印中位数 (tok/s) | 匹配平均变化 | 95% 置信区间 |
| --- | --- | --- | --- | --- |
| 1 | 113.9 | 113.9 | −0.23% | [−1.00%, +0.53%] |
| 2 | 218.2 | 218.5 | −0.30% | [−2.87%, +1.08%] |
| 4 | 420.5 | 413.7 | −1.11% | [−2.36%, +0.14%] |
| 8 | 753.9 | 767.3 | +0.77% | [−0.99%, +2.72%] |
| 16 | 1364.8 | 1358.7 | +0.02% | [−1.06%, +1.61%] |
| 32 | 1378.8 | 1407.9 | +2.03% | [+0.59%, +3.46%] |
| 64 | 1439.9 | 1427.3 | −1.10% | [−2.59%, +0.77%] |
| 128 | 1568.5 | 1574.5 | +0.36% | [−1.14%, +2.04%] |
| 256 | 1590.7 | 1586.5 | −0.58% | [−1.92%, +0.77%] |

### 参考文献

1. Ingemar J. Cox, Matthew L. Miller, Jeffrey A. Bloom, Jessica Fridrich, and Ton Kalker. “[Digital Watermarking and Steganography](https://www.sciencedirect.com/book/9780123725851/digital-watermarking-and-steganography).” 2nd ed., Morgan Kaufmann (2008).

2. Sumanth Dathathri et al. “[Scalable watermarking for identifying large language model outputs](https://www.nature.com/articles/s41586-024-08025-4).” *Nature* 634, 818–823 (2024). [Supplementary information, §G.3](https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41586-024-08025-4/MediaObjects/41586_2024_8025_MOESM1_ESM.pdf).

3. John Kirchenbauer, Jonas Geiping, Yuxin Wen, Jonathan Katz, Ian Miers, and Tom Goldstein. “[A Watermark for Large Language Models](https://arxiv.org/pdf/2301.10226).” *Proceedings of the 40th International Conference on Machine Learning* (2023).

4. Scott Aaronson and Hendrik Kirchner. “[Watermarking GPT outputs](https://scottaaronson.blog/?m=202302),” 2023.

5. Tom Sander et al. “[TextSeal: A Localized LLM Watermark for Provenance & Distillation Protection](https://arxiv.org/abs/2605.12456).” arXiv:2605.12456 (2026).
