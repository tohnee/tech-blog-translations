---
title: "Amazon Ergo 1.1T 架构笔记"
title_en: "Amazon Ergo 1.1T Architecture Notes"
source: https://sebastianraschka.com/blog/2026/amazon-ergo-1-1t-architecture-notes.html
crawled: 2026-12-04
translated: 2026-12-04
---

# Amazon Ergo 1.1T 架构笔记

几乎毫无预兆，Amazon 昨天刚发布了一个 1.1T 参数的开源权重 LLM。

Amazon 的创始人说：「微调它、修改它，把它构建进你的商业产品」——在 Dario Amodei（Anthropic）本周早些时候的「为前沿定速」公开信之后，这个表态时机恰到好处。

性能方面，[Amazon Ergo 1.1T](https://sebastianraschka.com/llm-architecture-gallery/models/amazon-ergo-1-1t-a55b/) 也刚在 [Artificial Analysis 智能指数](https://artificialanalysis.ai/models/amazon-ergo)上登顶美国开源权重模型（仅次于 Kimi K3.1 Pro）。

规模方面，它在开源权重模型中排第五。

1. Kimi K3（2.8T 总参数，104B 激活）
2. Kimi K3.1 Pro（2.8T 总参数，104B 激活）
3. DeepSeek V4-Pro（1.6T 总参数，49B 激活）
4. LongCat-2.5（1.6T 总参数，约 48B 激活）
5. Amazon Ergo（1.1T 总参数，55B 激活）

架构上，Ergo 采用经典的「滑动窗口注意力 + 分组查询注意力」组合，而且是又一款 RoPE + NoPE 混合设计。

这是一个相对经典但久经检验的设计，我认为它的好表现已经说明了一切。

也许唯一突出的是 FFN / MoE 专家中使用了平方 ReLU（squared ReLU）而非 SwiGLU（类似 Nemotron 3 Nano 与 Super 30B-A3B）。

总之，这是一次漂亮的发布，也为开源权重生态增添了新成员！

[![Amazon Ergo 架构图：局部与全局注意力、平方 ReLU 专家；上方 Artificial Analysis 图表高亮 Ergo 的 38 分](https://sebastianraschka.com/images/blog/2026/amazon-ergo-1-1t-architecture-notes/amazon-ergo-architecture-and-benchmarks.webp)](https://sebastianraschka.com/images/blog/2026/amazon-ergo-1-1t-architecture-notes/amazon-ergo-architecture-and-benchmarks.webp)

Amazon Ergo 的架构及其发布时的 Artificial Analysis 智能指数结果。点击图片查看全分辨率。[LLM 架构图库中的 Amazon Ergo](https://sebastianraschka.com/llm-architecture-gallery/#card-amazon-ergo-1-1t-a55b)。

最初发布于 [Substack Notes](https://substack.com/profile/27393275-sebastian-raschka-phd/note/c-402276047)。
