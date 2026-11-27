---
title: "预训练仍未陷入平台期"
title_en: "Pre-training is (still) not plateauing"
source: https://sebastianraschka.com/blog/2026/pretraining-is-still-not-plateauing.html
crawled: 2026-11-27
translated: 2026-11-27
---

# 预训练仍未陷入平台期

> 原文：[Pre-training is (still) not plateauing](https://sebastianraschka.com/blog/2026/pretraining-is-still-not-plateauing.html)

终于有来自封闭实验室的信息佐证了「预训练并未陷入平台期」这一事实。（这是 OpenAI 难得且可贵的一次透明公开。）

![OpenAI 各基座模型按发布或评测日期排列的对数困惑度曲线，覆盖 GPT-3.5 至 GPT-6.2 Astra 及一个内部模型。](/images/blog/2026/pretraining-is-still-not-plateauing/openai-base-model-log-perplexity.webp)

更低的 log-perplexity（对数困惑度）意味着模型在预测下一个 token 方面表现更好。图来自 OpenAI 的 [Perplexity and Intelligence](https://openai.com/index/perplexity-and-intelligence/)。（我强烈建议阅读 OpenAI 这篇短文以了解更多细节。）

正如我去年反复强调的：预训练没有陷入平台期，但它已经不性感了。用于推理（reasoning）与 agent harness 的可验证奖励强化学习（RLVR）才是大部分注意力所在的地方。

尽管如此，预训练对于为后续通过 RLVR 与 harness 工程取得的进展打下基础而言至关重要。也就是说：

* 预训练让模型具备知识，
* 后训练（监督微调与 RLVR）让模型能够访问这些知识，
* 而 harness 让模型应用这些知识。

请注意，上面的图表报告的是 log-perplexity，这是一个下一 token 预测指标（而非任务解决成功率指标）。不过有趣的是，它（至今）与人们感知到的真实世界性能仍然高度相关。

perplexity 是怎么算的？以句子 “I really like chocolate” 为例。我们把 “I really like” 给到模型，查看它分配给 “chocolate” 作为下一个 token 的概率。我们对每个目标 token 都这样做，对每个概率取负自然对数，再对结果取平均。这就是交叉熵损失，也就是图中的 log-perplexity。（如果你此前不熟悉这一概念、想建立扎实的直觉与理解，我的 LLMs from Scratch 与 Reasoning From Scratch 两本[书](https://sebastianraschka.com/books/)里都有更长的章节和动手代码示例。）

现在，我仍然很想看到同一张图、但把训练 FLOPs 放在 x 轴上的版本。

不管怎样，我预计各大实验室会继续投资预训练。它不会是人们津津乐道的那种光鲜亮眼的工作（就像 2025 与 2026 年的 RLVR 那样），但一部分收益仍可能来自这类相当乏味的工作，比如搞清楚训练数据混合中该放多少代码。
