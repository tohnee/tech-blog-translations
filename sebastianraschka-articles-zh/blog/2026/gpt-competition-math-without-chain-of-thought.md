---
title: "无 CoT 的 Anthropic Model 7 与 Astra"
title_en: "Anthropic Model 7 and Astra Without CoT"
date: 2026-12-11
source: https://sebastianraschka.com/blog/2026/gpt-competition-math-without-chain-of-thought.html
crawled: 2026-12-22
translated: 2026-12-22
---

# 无 CoT 的 Anthropic Model 7 与 Astra

> 原文：[Anthropic Model 7 and Astra Without CoT](https://sebastianraschka.com/blog/2026/gpt-competition-math-without-chain-of-thought.html) · Sebastian Raschka

我最近不断看到围绕 Anthropic model 7 的图片和炒作：得益于循环（recurrent looped）Transformer 架构，它在不用思维链（Chain of Thought，CoT）的情况下实现了相当大的性能飞跃。看起来确实亮眼，而我们可以得出的结论是：循环 Transformer 设计确实有用。

[![图 1. Anthropic 模型在不使用思维链情况下的表现。Model 7 在合成推理指数上至少达到 2.9，高于此前前沿模型的趋势线。](https://sebastianraschka.com/images/blog/2026/gpt-competition-math-without-chain-of-thought/fig-1-anthropic-no-cot.webp)](https://sebastianraschka.com/images/blog/2026/gpt-competition-math-without-chain-of-thought/fig-1-anthropic-no-cot.png)

**图 1.** Model 7 在 Anthropic 的无 CoT 合成推理指数上至少拿到 2.9 分。在该尺度上，Anthropic 把 Claude Opus 4.6 定为 0，把 Claude Mythos 5.2 定为 1。见 [Anthropic 2026 年 12 月对齐风险更新，图 5.1.2.A，第 20 页](https://assets.claude.com/3199356bf2d4d9dcf89f3d15d1eea9c3e40e2d40.pdf#page=20)

不过在我看来，这算不上什么新突破。同样的现象很多个月前我们就在 Astra（同样是循环架构）身上见过了。

[![图 2. GPT 模型在不使用思维链情况下的表现。在 1,306 道竞赛数学题上，GPT-6 Astra 解出 69.8%，GPT-5.6 Sol 解出 36.3%。](https://sebastianraschka.com/images/blog/2026/gpt-competition-math-without-chain-of-thought/fig-2-gpt-no-cot.webp)](https://sebastianraschka.com/images/blog/2026/gpt-competition-math-without-chain-of-thought/fig-2-gpt-no-cot.png)

**图 2.** GPT-6 Astra 和 GPT-5.6 Sol 在 Artificial Analysis Intelligence Index v4.1.1 上分别得分 61.2 和 60.9。在同样的 1,306 道竞赛数学题上，Astra 不用 CoT 解出 69.8%，Sol 解出 36.3%。见 [Artificial Analysis 排行榜](https://artificialanalysis.ai/leaderboards/models)、[UK AI Security Institute 数学结果，表 5](https://arxiv.org/html/2612.03862v1#A3.T5)

另外，这也不意味着 CoT 已死。这张图展示的是模型不用 CoT 时的表现。一个使用 CoT 推理的循环 Transformer，除了在潜空间中增加计算（推理）之外，还可以更强。

[![图 3. GPT-6 Astra 在 OTIS Mock AIME 上的表现。空心圆表示在 42 道题上不用 CoT 做出 38.1%。实心圆表示在另一次评估中用 CoT 做出全部 45 道原始试题的 100%。](https://sebastianraschka.com/images/blog/2026/gpt-competition-math-without-chain-of-thought/fig-3-astra-with-and-without-cot.webp)](https://sebastianraschka.com/images/blog/2026/gpt-competition-math-without-chain-of-thought/fig-3-astra-with-and-without-cot.png)

**图 3.** 两个 Astra 数据点都采用其在 Artificial Analysis 的指数得分 61.2。不用 CoT 时，Astra 解出 42 道 OTIS Mock AIME 题目中的 16 道（38.1%）。在另一次使用 CoT 并开到最大努力程度的评估中，它解出了原始考试的全部 45 道题，包括那 42 道。见 [Artificial Analysis 排行榜](https://artificialanalysis.ai/leaderboards/models)、[UK AI Security Institute 无 CoT 结果](https://arxiv.org/html/2612.03862v1#A3.T5)、[Epoch AI mock AIME 结果](https://epoch.ai/benchmarks/otis-mock-aime-2024-2025)

---

[Substack 笔记](https://substack.com/@rasbt/note/c-410023542)
