---
title: "OpenAI’s Loss Curve and Post-training"
date: 2026-12-08
source: https://sebastianraschka.com/blog/2026/openai-pretraining-loss-vs-benchmark-scores.html
crawled: 2026-12-10
---

# OpenAI’s Loss Curve and Post-training

Recently, OpenAI proposed using pre-training loss as a proxy for LLM progress. I thought it’d be interesting to use this to get a glimpse of the post-training contributions.

The plot below shows the base-model loss (as log-perplexity[^1]) on held-out code of the pre-trained models versus the Artificial Analysis Progress Index v1 scores of their released post-trained models. The index score combines several benchmarks (MMLU-Pro, AIME 2024, LiveCodeBench, and others).

The [Progress Index](https://artificialanalysis.ai/methodology/progress-index) is on a rescaled log-odds scale. For a given task, a fixed increase in the index multiplies the estimated odds of success by the same factor anywhere on the scale.

[![OpenAI base-model log-perplexity (blue, inverted axis) and Artificial Analysis Progress Index v1 scores (black), aligned at GPT-3.5 (0.986 and 127) and GPT-4 (0.913 and 142). After GPT-4o, scores rise sharply while loss changes little through GPT-5.2.](https://sebastianraschka.com/images/blog/2026/openai-pretraining-loss-vs-benchmark-scores/openai-perplexity-vs-progress-index-labeled.webp)](https://sebastianraschka.com/images/blog/2026/openai-pretraining-loss-vs-benchmark-scores/openai-perplexity-vs-progress-index-labeled.png)

Data for this figure come from the [OpenAI blog](https://openai.com/index/perplexity-and-intelligence/) and the [Artificial Analysis Progress Index v1](https://artificialanalysis.ai/evaluations/artificial-analysis-progress-index).

I aligned the axes at the GPT-3.5 and GPT-4 slope to make the curves easier to compare. However, keep in mind that the two measures (log-perplexity and index scores) can relate nonlinearly. What caught my eye was the jump at o1-preview while pre-training loss on held-out code barely moved.

The jump is even clearer if we plot the AA scores directly against base-model log-perplexity.

[![Artificial Analysis Progress Index v1 scores plotted against OpenAI base-model log-perplexity, with lower loss to the right. The score jumps at o1-preview at nearly the same loss as GPT-4o.](https://sebastianraschka.com/images/blog/2026/openai-pretraining-loss-vs-benchmark-scores/openai-progress-index-vs-log-perplexity.webp)](https://sebastianraschka.com/images/blog/2026/openai-pretraining-loss-vs-benchmark-scores/openai-progress-index-vs-log-perplexity.png)

The 129-point gain through GPT-5.2 uses the May GPT-4o release as the baseline. The time-series plot above uses the August release for its 122-point comparison.

I suspect pre-training progress is still essential to the steep overall slope reflected in the Artificial Analysis scores.

(If OpenAI staff is reading this and has some extra compute lying around, it would be interesting to keep GPT-4o base fixed and then apply all the post-training methods from Q2 2024 to today and see how that slope compares.)

[^1]: With natural logs, perplexity = *e*<sup>loss</sup>, so ln(perplexity) = loss.
