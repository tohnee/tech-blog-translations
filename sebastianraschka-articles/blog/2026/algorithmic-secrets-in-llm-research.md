---
title: "Algorithmic Secrets in LLM Research"
source: https://sebastianraschka.com/blog/2026/algorithmic-secrets-in-llm-research.html
crawled: 2026-12-04
---

# Algorithmic Secrets in LLM Research

Anthropic has benefited enormously from publicly available research, including the Transformer, scaling laws, and many advances in training and post-training.

So, I was a bit skeptical when I read Dario Amodei’s call to protect “algorithmic secrets” alongside model weights in [We Must Pace the Frontier, Part 2](https://darioamodei.com/post/we-must-pace-the-frontier-part-2).

Protect your weights from theft. Of course. When it comes to research methods, though, which ones does he think labs should keep private? “Algorithmic secrets” is broad enough to cover the kinds of research that help other labs and independent researchers keep up, and that made frontier labs like Anthropic possible in the first place.

Anthropic has kept Claude’s weights private. Other US labs have shared weights for some of their models, including [Google’s Gemma](https://ai.google.dev/gemma), [OpenAI’s gpt-oss](https://openai.com/index/introducing-gpt-oss/), [xAI’s Grok-1](https://x.ai/news/grok-os), and [Meta’s Muse Spark Open](https://research.meta.ai/blog/muse-spark-open).

Anthropic can choose what it releases. Would it be where it is today if the labs it built on had been as guarded with their research?

Research ideas have flowed from Chinese labs to US labs, too.

- Rotary position embeddings (RoPE), now a staple in LLMs, came from Zhuiyi’s [RoFormer](https://arxiv.org/abs/2104.09864).
- Group Relative Policy Optimization (GRPO) came from [DeepSeekMath](https://arxiv.org/abs/2402.03300). DeepSeek later used it to train [DeepSeek-R1](https://arxiv.org/abs/2501.12948).
- DeepSeek introduced multi-head latent attention (MLA) in [DeepSeek-V2](https://arxiv.org/abs/2405.04434). AMD later used it in [Instella-MoE](https://arxiv.org/abs/2609.00791).

[![Table tracing RoPE, fine-grained MoE experts, GRPO, MLA, gated attention, and quantile-based expert load balancing from Chinese research to US models](https://sebastianraschka.com/images/blog/2026/algorithmic-secrets-in-llm-research/chinese-llm-methods-us-adoption.webp)](https://sebastianraschka.com/images/blog/2026/algorithmic-secrets-in-llm-research/chinese-llm-methods-us-adoption.png)

Six examples of Chinese LLM research and its adoption in US models. The adoption column is qualitative. Click the figure to enlarge. For more examples and references, see [The US-China Open-Weight Feedback Loop](https://sebastianraschka.com/blog/2026/us-china-open-weight-feedback-loop.html).

If the labs that benefited so much from open research share less of their own work and encourage others to do the same, it looks to me like they’re pulling up the ladder.

I first posted this on [LinkedIn](https://www.linkedin.com/posts/sebastianraschka_anthropic-has-benefited-enormously-from-publicly-share-7533545249726476288-T1SB/).
