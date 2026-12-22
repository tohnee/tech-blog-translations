---
title: "DGX Spark 上的 Muse Glimmer 1.5 与 Qwen4"
title_en: "Muse Glimmer 1.5 vs. Qwen4 on the DGX Spark"
date: 2026-12-20
source: https://sebastianraschka.com/blog/2026/muse-glimmer-1-5-vs-qwen4.html
crawled: 2026-12-22
translated: 2026-12-22
---

# DGX Spark 上的 Muse Glimmer 1.5 与 Qwen4

> 原文：[Muse Glimmer 1.5 vs. Qwen4 on the DGX Spark](https://sebastianraschka.com/blog/2026/muse-glimmer-1-5-vs-qwen4.html) · Sebastian Raschka

好家伙，这变得可真快！大约两周前，我还说 [Qwen4-35B-A3B](https://sebastianraschka.com/blog/2026/good-morning-qwen4.html) 可能会成为我 DGX Spark 上的下一个日常主力。现在我觉得已经到了更新这条推荐的时候。

如果你在找一个 30B 量级的开放权重 LLM，尤其是用来写代码，我会先试试 Meta 的 [Muse Glimmer 1.5](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B)。

我刚翻了翻 8 月份[我关于初代 Muse Glimmer 的笔记](https://sebastianraschka.com/blog/2026/muse-glimmer-30b-architecture-notes.html)。我清单上的第一条是它「只有」131k token 的上下文窗口。好了，这条可以划掉了。现在是原来的 8 倍长（1,048,576 token）。

架构方面，我基本上可以复用旧图。Meta 沿用了[相同的文本解码器架构](https://dev.meta.ai/docs/muse-glimmer#architecture)，新增了一个还支持视频的视觉编码器。而且这一次，他们是从 Muse Wonder 而不是 Muse Spark 蒸馏出 Glimmer 的。

[![Muse Glimmer 1.5 拥有 100 万 token 的上下文窗口。每 4 层为一组，其中 3 层使用滑动窗口注意力，1 层使用全局注意力。](https://sebastianraschka.com/llm-architecture-gallery/images/architectures/muse-glimmer-1-5-30b.webp)](https://sebastianraschka.com/llm-architecture-gallery/images/architectures/muse-glimmer-1-5-30b.webp)

图 1. [Muse Glimmer 的两个版本](https://sebastianraschka.com/llm-architecture-gallery/?compare=muse-glimmer-30b,muse-glimmer-1-5-30b#architecture-diff-tool)采用相同的 52 层架构。只有 13 层关注整个输入，其余 39 层使用 2,048 token 的滑动窗口。这里我省略了视觉编码器。

吸引我注意的是 Terminal-Bench 4.1（一个编程智能体基准）上的提升。Glimmer 从 0.5% 涨到 34.8%。作为对比，Qwen4-35B-A3B 得分 21.2%。

总体上，Glimmer 在 [Artificial Analysis（AA）Intelligence Index v5.1](https://artificialanalysis.ai/articles/meta-muse-glimmer-1-5) 上从 6 分涨到 31 分。截至 12 月 19 日，这是所有 40B 参数以下开放权重 LLM 中的最高分。Qwen4-35B-A3B 以 24 分位居第二。

我还更新了下面的阶梯图。这里我用的是 AA 的 [Progress Index](https://artificialanalysis.ai/evaluations/artificial-analysis-progress-index)，这样可以把更早的 Qwen 模型也纳入进来。8 月份时，Glimmer 大致与 Qwen3.6-27B 相当。仅仅这一次更新，它就同时超过了 Qwen3.8-27B 和 Qwen4-35B-A3B。

[![Glimmer 在 AA Progress Index 上从 268.1 升至 323.6，越过得 305.0 的 Qwen4。内嵌小图比较了两者的 Intelligence Index 得分和每任务平均输出 token 数。](https://sebastianraschka.com/images/blog/2026/muse-glimmer-1-5-vs-qwen4/glimmer-qwen-progress.webp)](https://sebastianraschka.com/images/blog/2026/muse-glimmer-1-5-vs-qwen4/glimmer-qwen-progress.webp)

图 2. 每个阶梯标记该模型家族在所示模型中创下的新高。空心圆是其他发布版本。表格展示 AA 的 Intelligence Index v5.1 结果：Glimmer 1.0 取高推理努力程度，Glimmer 1.5 和 Qwen4 取 xhigh。

那么，Glimmer 1.5 在我的 DGX Spark 上有多快？我用 4-bit（`Q4_K_M`）版本的 [Glimmer 1.5](https://huggingface.co/ggml-org/Muse-Glimmer-1.5-30B-GGUF) 和 [Qwen4](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF) 重跑了 Qwen4 那篇文章里的实验。

对 Qwen4，我在 llama.cpp 里用了 `--lazy-mode on`。正如我在[上一篇文章](https://sebastianraschka.com/blog/2026/good-morning-qwen4.html)中提到的，这样可以把 Qwen4 那张 200 亿参数的 n-gram 表留在 SSD 上，只加载需要的行。

[![输入 512 和 4,096 token 时，Glimmer 分别以每秒 11.8 和 11.6 个 token 的速度生成。开启 lazy 模式的 Qwen4 为 54.6 和 54.1。Qwen4 的提示处理速度也快出一倍以上。](https://sebastianraschka.com/images/blog/2026/muse-glimmer-1-5-vs-qwen4/dgx-spark-throughput.webp)](https://sebastianraschka.com/images/blog/2026/muse-glimmer-1-5-vs-qwen4/dgx-spark-throughput.webp)

图 3. 我的 DGX Spark 上的提示处理（左）和文本生成（右）。每根柱子是预热后 5 次运行的中位数，每次生成 256 个输出 token。我用的是 [llama.cpp b12977](https://github.com/ggml-org/llama.cpp/releases/tag/b12977)，8,192-token 上下文窗口，16-bit KV 缓存，一次一个请求。

用 4,096-token 的提示，Qwen4 拿到 54.1 tokens/s，Glimmer 为 11.6 tokens/s。

为什么 Qwen4 明明是更大的模型却快这么多？Glimmer 是稠密的 30B 模型。[Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) 是混合专家模型，名字里的 A3B 意味着每个 token 只激活 3B 参数。

那两款模型用多少内存？为了对比，我也跑了关闭 lazy 模式的 Qwen4。

[![Glimmer 用了 19.4 GiB、耗时 26.1 秒。Qwen4 开 lazy 模式用 21.8 GiB、耗时 6.4 秒，关闭时 32.5 GiB、6.3 秒。](https://sebastianraschka.com/images/blog/2026/muse-glimmer-1-5-vs-qwen4/dgx-spark-memory.webp)](https://sebastianraschka.com/images/blog/2026/muse-glimmer-1-5-vs-qwen4/dgx-spark-memory.webp)

图 4. 我每 0.1 秒采样一次统一内存，绘出高于 Spark 空闲基线的峰值（左）。右侧是处理 4,096 个输入 token 并生成 256 个 token 所需时间的中位数。每个实验跑 5 次。

如果把提示处理的时间也算上，Qwen4 大约比 Glimmer 快 4 倍（开 lazy 模式 6.4 秒对 26.1 秒）。

所以呢，内存方面，Muse 和 Qwen4 用量差不多（前提是你用 lazy 模式把 n-gram 表卸载出去）。更多信息见[我的另一篇详细文章](https://sebastianraschka.com/blog/2026/good-morning-qwen4.html)。

## 投机解码更新

上面的实验我没开投机解码（llama.cpp 里用 `--spec-type none`）。那么，如果给两个模型都开上，图 3 中的速度差距还剩多少？

投机解码的思路是：先起草若干个 token，然后让 LLM 在一次前向传播中一并校验。比如，LLM 认同前 2 个 token 但不认同第 3 个，我们就保留前 2 个，第 3 个用 LLM 自己的预测。

那么，草稿 token 从哪儿来？

- Meta 为 Glimmer 1.5 专门训练了一个独立的草稿模型 [DFlash-2](https://dev.meta.ai/docs/muse-glimmer/spec-decode)。我按 Meta 推荐的设置最多并行起草 15 个 token。  
  `--spec-type draft-dflash2` `--spec-draft-n-max 15`
- Qwen4 本身就带[多 token 预测（MTP）层](https://sebastianraschka.com/llm-architecture-gallery/mtp/)。我用该层的[更新权重](https://huggingface.co/Qwen/Qwen4-35B-A3B)最多连续起草 3 个 token，做法与 [Hugging Face 的 llama.cpp 示例](https://huggingface.co/blog/qwen4#llamacpp)一致。  
  `--spec-type draft-mtp` `--spec-draft-n-max 3`

我在[《美国和中国的大模型如何相互借鉴》第 15 节](https://magazine.sebastianraschka.com/p/how-us-and-chinese-llms-build-on#%C2%A715-dflash-and-parallel-speculative-decoding)中把 MTP 和 DFlash 并排讲过。

下面这些对比中，我把每个模型分别在投机解码关闭和开启下重跑了一遍。草稿权重通过 `--spec-draft-model` 加载对应的 4-bit（`Q4_0`）版本，Qwen4 两种情况下都保持 `--lazy-mode on`。

我让每个模型总结合成的气象站读数，用贪心解码每次生成 256 个 token。与图 3 和图 4 一致，我报告的是预热后 5 次运行的生成速度中位数，以及高于 Spark 空闲基线的最高内存占用。

### Muse Glimmer 1.5 开与不开 DFlash-2

输入 512 token 时，Glimmer 从不开 DFlash-2 的 11.7 tokens/s 提升到开启后的 43.4 tokens/s。也就是说，每秒 token 数变成了 3.7 倍（43.4 ÷ 11.7）。

那么在 Glimmer 旁边跑 DFlash-2 需要额外多少内存？2.6 GiB（22.0 对 19.4 GiB）。

| DFlash-2 | Tokens/s | 相对关闭的速度 | 峰值 RAM |
| --- | --- | --- | --- |
| 512 输入 token | | | |
| --- | --- | --- | --- |
| 关 | 11.7 | 1.0× | 19.4 GiB |
| 开 | 43.4 | 3.7× | 22.0 GiB |
| 4,096 输入 token | | | |
| --- | --- | --- | --- |
| 关 | 11.6 | 1.0× | 19.5 GiB |
| 开 | 27.9 | 2.4× | 22.0 GiB |

加速幅度取决于 LLM 连续接受多少个草稿 token。拿 512 输入 token 的那 5 次运行来说：最慢的一次（36.0 tokens/s），Glimmer 从 DFlash-2 的 256 个输出 token 中接受了 192 个；最快的一次（77.7 tokens/s）接受了 226 个。

### Qwen4 开与不开 MTP

这里我用 Qwen4 自身关闭 MTP 时的生成速度作为 1× 基线。输入 4,096 token 时，Qwen4 开 MTP 后每秒生成的 token 数为 1.6 倍，内存多用了 1.4 GiB。

| MTP | Tokens/s | 相对关闭的速度 | 峰值 RAM |
| --- | --- | --- | --- |
| 512 输入 token | | | |
| --- | --- | --- | --- |
| 关 | 55.1 | 1.0× | 21.8 GiB |
| 开 | 106.7 | 1.9× | 23.2 GiB |
| 4,096 输入 token | | | |
| --- | --- | --- | --- |
| 关 | 54.4 | 1.0× | 21.8 GiB |
| 开 | 88.7 | 1.6× | 23.2 GiB |

### 开投机解码后的 Muse Glimmer 1.5 与 Qwen4 对比

那么，带 DFlash-2 的 Glimmer 与带 MTP 的 Qwen4 相比如何？在最后这张表中，1× 是 Glimmer 开 DFlash-2 在相同提示长度下的生成速度。

| 模型 | Tokens/s | 相对 Glimmer 的速度 | 峰值 RAM |
| --- | --- | --- | --- |
| 512 输入 token | | | |
| --- | --- | --- | --- |
| Glimmer 1.5 | 43.4 | 1.0× | 22.0 GiB |
| Qwen4 | 106.7 | 2.5× | 23.2 GiB |
| 4,096 输入 token | | | |
| --- | --- | --- | --- |
| Glimmer 1.5 | 27.9 | 1.0× | 22.0 GiB |
| Qwen4 | 88.7 | 3.2× | 23.2 GiB |

所以，Glimmer 从投机解码中获益更多。输入 4,096 token 时，Qwen4 的文本生成速度仍是 Glimmer 的 3.2 倍，低于之前的 4.7 倍。它比 Glimmer 多用约 1.2 GiB 内存。

对同样的 4,096-token 提示，开启投机解码把总时间（含提示处理）从 26.3 秒缩到 13.4 秒（Glimmer），从 6.4 秒缩到 4.7 秒（Qwen4）。

顺带一提，我把输出长度固定在 256 个 token，但即便用贪心解码，20 组对比中也只有 3 组在投机解码开关前后得到了完全相同的文本。
