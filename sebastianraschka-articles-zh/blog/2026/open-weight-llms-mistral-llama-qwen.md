---
title: "欧洲在开放权重 LLM 设计中的角色"
title_en: "Europe’s Role in Open-Weight LLM Design"
date: 2026-12-13
source: https://sebastianraschka.com/blog/2026/open-weight-llms-mistral-llama-qwen.html
crawled: 2026-12-22
translated: 2026-12-22
---

# 欧洲在开放权重 LLM 设计中的角色

> 原文：[Europe’s Role in Open-Weight LLM Design](https://sebastianraschka.com/blog/2026/open-weight-llms-mistral-llama-qwen.html) · Sebastian Raschka

应大家的要求，这里是我的「开放权重 LLM 如何相互借鉴」图表的美国/中国 ↔ 欧洲版本。

[![LLM 架构思想时间线。两条箭头从欧洲出发：一条经由 RMSNorm 指向 LLaMA，一条经由 Gated DeltaNet 指向 Qwen3-Next。](https://sebastianraschka.com/images/blog/2026/open-weight-llms-mistral-llama-qwen/us-china-europe.webp)](https://sebastianraschka.com/images/blog/2026/open-weight-llms-mistral-llama-qwen/us-china-europe.webp)

实线箭头表示引用关系。虚线连接设计相同的模型。点击图片可放大。

拿 [Mistral 7B](https://arxiv.org/abs/2310.06825) 来说，它使用了美国 Google 的[分组查询注意力（GQA）](https://arxiv.org/abs/2305.13245)，以及中国 RoFormer 团队的[旋转位置编码（RoPE）](https://arxiv.org/abs/2104.09864)。

那么反过来的方向呢？这方面我想例子想得很辛苦。实际上，我能为这张图想到的只有 2 个。

第一个是 RMSNorm。它由爱丁堡大学和苏黎世大学的 [Biao Zhang 与 Rico Sennrich](https://arxiv.org/abs/1910.07467) 于 2019 年提出。四年后，Meta 在[初代 LLaMA](https://arxiv.org/abs/2302.13971) 中用它取代了 LayerNorm。

第二个是 DeltaNet。2021 年，瑞士 AI 实验室 IDSIA 的 [Schlag、Irie 和 Schmidhuber](https://proceedings.mlr.press/v139/schlag21a.html) 把 delta 规则应用于线性注意力。[Yang 等人](https://arxiv.org/abs/2412.06464)后来把这种更新与 Mamba-2 的衰减门结合，得到了 Gated DeltaNet——[Qwen3-Next](https://huggingface.co/Qwen/Qwen3-Next-80B-A3B-Instruct) 的 48 层中有 36 层都在用它。

关于这些关联，我在我的文章《美国和中国的大模型如何相互借鉴》（[How US and Chinese LLMs Build on Each Other](https://magazine.sebastianraschka.com/p/how-us-and-chinese-llms-build-on)）第 20 节里写了更多。

如果你知道有哪篇论文能给这张图再添一条向左的箭头，请务必发给我！

PS：如果你好奇为什么有些关联没画出来，上图只覆盖美国/中国 ↔ 欧洲。供参考，下面是我前段时间分享过的美国 ↔ 中国图表的更新版（即我文章中的图 1）。

[![展示美国和中国大模型相互采纳思想的时间线，包括 LLaMA 采用旋转位置编码、DeepSeek LLM 67B 采用分组查询注意力。](https://sebastianraschka.com/images/blog/2026/open-weight-llms-mistral-llama-qwen/us-china-overview.webp)](https://sebastianraschka.com/images/blog/2026/open-weight-llms-mistral-llama-qwen/us-china-overview.webp)

点击图片可放大。

[Substack 笔记](https://substack.com/@rasbt/note/c-411634400)
·
[更早的美国-中国时间线（Substack）](https://substack.com/@rasbt/note/c-407501081)
