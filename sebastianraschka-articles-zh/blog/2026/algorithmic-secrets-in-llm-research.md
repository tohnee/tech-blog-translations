---
title: "LLM 研究中的「算法秘密」"
title_en: "Algorithmic Secrets in LLM Research"
source: https://sebastianraschka.com/blog/2026/algorithmic-secrets-in-llm-research.html
crawled: 2026-12-04
translated: 2026-12-04
---

# LLM 研究中的「算法秘密」

Anthropic 从公开研究中获益巨大——包括 Transformer、缩放定律，以及训练与后训练方面的许多进展。

因此，当我读到 Dario Amodei 在《[我们必须为前沿定速，第二部分](https://darioamodei.com/post/we-must-pace-the-frontier-part-2)》中呼吁在保护模型权重的同时保护「算法秘密」时，我有些怀疑。

保护你的权重不被窃取。当然。但说到研究方法，他认为实验室应该把哪些方法保密呢？「算法秘密」这个说法足够宽泛，可以涵盖那些帮助其他实验室和独立研究者跟上进度、并且最初让 Anthropic 这样的前沿实验室成为可能的研究。

Anthropic 一直将 Claude 的权重保密。其他美国实验室则公开了部分模型的权重，包括 [Google 的 Gemma](https://ai.google.dev/gemma)、[OpenAI 的 gpt-oss](https://openai.com/index/introducing-gpt-oss/)、[xAI 的 Grok-1](https://x.ai/news/grok-os) 和 [Meta 的 Muse Spark Open](https://research.meta.ai/blog/muse-spark-open)。

Anthropic 可以选择发布什么。但如果它所依托的那些实验室当初也这样防备自己的研究，它会有今天的地位吗？

研究思想也从中国实验室流向美国实验室。

- 旋转位置编码（RoPE）如今是 LLM 的标配，它来自追一科技的 [RoFormer](https://arxiv.org/abs/2104.09864)。
- 分组相对策略优化（GRPO）来自 [DeepSeekMath](https://arxiv.org/abs/2402.03300)。DeepSeek 后来用它训练 [DeepSeek-R1](https://arxiv.org/abs/2501.12948)。
- DeepSeek 在 [DeepSeek-V2](https://arxiv.org/abs/2405.04434) 中提出了多头潜在注意力（MLA）。AMD 后来将其用于 [Instella-MoE](https://arxiv.org/abs/2609.00791)。

[![表格：RoPE、细粒度 MoE 专家、GRPO、MLA、门控注意力与基于分位数的专家负载均衡从中国研究流向美国模型](https://sebastianraschka.com/images/blog/2026/algorithmic-secrets-in-llm-research/chinese-llm-methods-us-adoption.webp)](https://sebastianraschka.com/images/blog/2026/algorithmic-secrets-in-llm-research/chinese-llm-methods-us-adoption.png)

六个中国 LLM 研究及其在美国模型中应用的例子。「采用」一列是定性判断。点击图片可放大。更多例子与出处见《[中美开源权重反馈循环](https://sebastianraschka.com/blog/2026/us-china-open-weight-feedback-loop.html)》。

如果那些从开放研究中获益如此之多的实验室，如今少分享自己的成果，还鼓励别人也这么做，在我看来，他们像是在把梯子抽上去。

本文最初发布于 [LinkedIn](https://www.linkedin.com/posts/sebastianraschka_anthropic-has-benefited-enormously-from-publicly-share-7533545249726476288-T1SB/)。
