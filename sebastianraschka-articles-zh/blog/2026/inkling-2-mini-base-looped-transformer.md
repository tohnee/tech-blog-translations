---
title: "Inkling 2 Mini 基座模型：一个循环 Transformer"
title_en: "Inkling 2 Mini Base, a Looped Transformer"
date: 2026-12-11
source: https://sebastianraschka.com/blog/2026/inkling-2-mini-base-looped-transformer.html
crawled: 2026-12-22
translated: 2026-12-22
---

# Inkling 2 Mini 基座模型：一个循环 Transformer

> 原文：[Inkling 2 Mini Base, a Looped Transformer](https://sebastianraschka.com/blog/2026/inkling-2-mini-base-looped-transformer.html) · Sebastian Raschka

太好了！Thinky 刚刚发布了开放权重的 [Inkling 2 Mini 基座模型](https://huggingface.co/thinkingmachines/Inkling-2-Mini-Base)。

基座模型的发布比我们希望的要少得多。

（顺便说一句，这个恰好是个循环 Transformer。）

**来自模型卡**

- 24 层。中间的 12 层以共享权重运行 3 次（每个 token 共 48 次层应用）
- 混合专家（Mixture-of-Experts，MoE），每个 token 激活 128 个专家中的 8 个
- 局部/全局混合注意力
- 总参数 26.4B，激活参数 5.4B（单次前向 3.4B，外加每多一次循环约 1.0B）
- NVFP4/MXFP8 下 checkpoint 约 20 GB，可在单台 DGX Spark 上运行

由于它是 SFT 和 RL 之前的 checkpoint，对于想研究「循环带来的收益有多少在预训练之后就已经存在、后训练又贡献了多少」的研究者来说，它也许是个不错的试验台。

下面是我几周前发的架构图（基座模型采用相同设计）。

[![Inkling 2 Mini 架构：循环前有 6 层，12 个共享层运行 3 次，循环后有 6 层。](https://sebastianraschka.com/images/blog/2026/inkling-2-mini-base-looped-transformer/inkling-2-mini.webp)](https://sebastianraschka.com/images/blog/2026/inkling-2-mini-base-looped-transformer/inkling-2-mini.webp)

[Inkling 2 Mini](https://sebastianraschka.com/llm-architecture-gallery/models/inkling-2-mini/) 的 24 层加起来正好是每个 token 48 次层应用。

**更新（12 月 12 日）**

我很好奇额外的循环会带来多少延迟，于是刚在我的 DGX Spark 上用 vLLM 0.35.0 测了一下。

在 Inkling 2 Mini 中，只有中间的 12 层（7–18 层）参与循环。由于循环次数固定为 3，我用了 Thinking Machines 的[可变循环研究 checkpoint](https://huggingface.co/thinkingmachines/TML-d24-varloop-research) 来比较 1、2、3 次循环。

用 4,096 个 token 的提示词，我得到如下解码速度。

- 1 次循环：68.0 tokens/s（14.7 ms/token）
- 2 次循环：48.6 tokens/s（20.6 ms/token）
- 3 次循环：37.8 tokens/s（26.4 ms/token）

每次运行生成 128 个 token（批大小 1，不使用投机解码），每个设置取 5 次运行的中位数。

为什么从 1 次到 2 次循环我损失了 19.4 tokens/s，而从 2 次到 3 次只损失 10.8 tokens/s？要知道，tokens/s 是用 1,000 除以每 token 耗时（ms）得到的。看括号里的数字就会发现：每多一次循环，每 token 大约多花 5.9 ms。

而且我觉得，对一个本地 LLM 来说，37.8 tokens/s 仍然相当利落。

**为什么不直接加更多层？**

循环本身并不会比增加同等数量的层给模型带来更多的潜在推理能力。两种做法都让模型在生成下一个 token 之前执行更多计算。

拿 [Nanbeige4.2-3B](https://sebastianraschka.com/llm-architecture-gallery/models/nanbeige-4-2-3b/) 举个更简单的例子。它把同样的 22 个 Transformer 块运行两次。这跟一个 44 个同尺寸块的常规 Transformer 比起来如何？

| 架构 层数 × 循环次数 | 常规 44 × 1 | 循环 22 × 2 |
| --- | --- | --- |
| 独立的层 | 44 | 22 |
| 层应用次数 | 44 | 44 |
| 块参数（相对量） | 2× | 1× |
| 近似计算量 | 1× | 1× |

那么，既然两种方式的计算量大致相同，为什么还要费劲搞循环呢？

1. 参数效率。常规 Transformer 走完第 22 块之后接着进第 23 块，而在 Nanbeige4.2-3B 中，我们回到第 1 块。第 1 块的权重不变，但这次它拿到的输入是第 22 块的输出。这样一来，44 次块应用只需要存储 22 套权重。
2. 归纳偏置。假设有 `a = 5`、`b = a`、`c = b`。`c` 的值是多少？我们得先查 `b`，而 `b` 又让我们去查 `a`。既然这里重复的是同一个操作，复用同一套权重或许真的对模型有帮助。

这在实际中有没有用？在 [Saunshi 等人（ICLR 2025）的表 3](https://arxiv.org/pdf/2502.17416#page=6) 中，作者在相同计算预算下比较了循环两次的 12 层 Transformer 和常规的 24 层 Transformer。

| 基准 层数 × 循环次数 | 常规 24 × 1 | 循环 12 × 2 |
| --- | --- | --- |
| 验证集困惑度 ↓ | 7.40 | 7.90 |
| 闭卷问答 ↑ | 11.2% | 9.3% |
| 数学应用题 ↑ | 29.3% | 34.3% |
| 推理原语 ↑ | 47.5% | 51.2% |

我尤其觉得有意思的一点是：验证集困惑度更高（也就是更差）的那个模型，反而解出了更多数学应用题。

循环的 12 层模型以 Transformer 块中仅一半的参数量，在数学应用题上高出 5 个百分点（34.3% 对 29.3%），在推理基准上得分也更高。闭卷问答则是常规 24 层模型更好。

想了解更多关于循环 Transformer的内容，可以看我这篇文章里的图 6：[GPT-6 Astra, Looped Transformers, and Hidden Reasoning](https://magazine.sebastianraschka.com/p/gpt-6-astra-looped-transformers-and)。

[Substack 原始笔记](https://substack.com/@rasbt/note/c-410447822)
