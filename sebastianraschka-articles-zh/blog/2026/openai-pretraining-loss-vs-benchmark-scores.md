---
title: "OpenAI 的损失曲线与后训练"
title_en: "OpenAI’s Loss Curve and Post-training"
date: 2026-12-08
source: https://sebastianraschka.com/blog/2026/openai-pretraining-loss-vs-benchmark-scores.html
crawled: 2026-12-10
translated: 2026-12-10
---

# OpenAI 的损失曲线与后训练

> 原文：[OpenAI’s Loss Curve and Post-training](https://sebastianraschka.com/blog/2026/openai-pretraining-loss-vs-benchmark-scores.html) · Sebastian Raschka

OpenAI 最近提出用预训练损失作为衡量大语言模型进步的代理指标。我觉得，可以借此初步看一看后训练带来的贡献。

下图比较了两组数据。一组是预训练后的基础模型在留出的代码数据上的损失（用对数困惑度[^1]表示），另一组是相应发布的后训练模型在 Artificial Analysis Progress Index v1 上的得分。该指数整合了 MMLU-Pro、AIME 2024、LiveCodeBench 等多个基准。

[Progress Index](https://artificialanalysis.ai/methodology/progress-index) 使用重新缩放的对数胜算尺度。对给定任务，指数每增加一个固定值，估计的成功胜算就会乘以同一个倍数，无论原来处于尺度上的哪个位置。

[![OpenAI 基础模型的对数困惑度（蓝线，坐标轴反向）和 Artificial Analysis Progress Index v1 得分（黑线），以 GPT-3.5（0.986 和 127）与 GPT-4（0.913 和 142）对齐。GPT-4o 之后，得分大幅上升，而到 GPT-5.2 为止，损失变化很小。](https://sebastianraschka.com/images/blog/2026/openai-pretraining-loss-vs-benchmark-scores/openai-perplexity-vs-progress-index-labeled.webp)](https://sebastianraschka.com/images/blog/2026/openai-pretraining-loss-vs-benchmark-scores/openai-perplexity-vs-progress-index-labeled.png)

图中数据来自 [OpenAI 博客](https://openai.com/index/perplexity-and-intelligence/)和 [Artificial Analysis Progress Index v1](https://artificialanalysis.ai/evaluations/artificial-analysis-progress-index)。

为了更容易比较这两条曲线，我以 GPT-3.5 到 GPT-4 的斜率为基准对齐了两条坐标轴。需要注意的是，对数困惑度与指数得分之间可能是非线性关系。最引起我注意的是，o1-preview 的得分跃升了，而在留出的代码数据上，预训练损失几乎没动。

如果把 AA 得分直接对基础模型的对数困惑度作图，这次跃升会更明显。

[![Artificial Analysis Progress Index v1 得分与 OpenAI 基础模型对数困惑度的关系，越靠右损失越低。o1-preview 的损失与 GPT-4o 几乎相同，得分却显著跃升。](https://sebastianraschka.com/images/blog/2026/openai-pretraining-loss-vs-benchmark-scores/openai-progress-index-vs-log-perplexity.webp)](https://sebastianraschka.com/images/blog/2026/openai-pretraining-loss-vs-benchmark-scores/openai-progress-index-vs-log-perplexity.png)

到 GPT-5.2 为止的 129 分增幅以 5 月发布的 GPT-4o 为基线。上面的时间序列图使用 8 月版本为基线，得到的增幅是 122 分。

我猜，预训练的进步仍是 Artificial Analysis 得分整体急剧上升的关键因素。

（如果有 OpenAI 员工读到这里，又刚好有些空闲算力，可以固定 GPT-4o 基础模型，把从 2024 年第二季度到今天的所有后训练方法用到它身上，再看看结果的斜率如何。）

[^1]: 使用自然对数时，困惑度 = *e*<sup>损失</sup>，因此 ln(困惑度) = 损失。
