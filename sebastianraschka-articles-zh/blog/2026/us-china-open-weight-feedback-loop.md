---
title: "中美开源权重模型的反馈循环"
title_en: "The US-China Open-Weight Feedback Loop"
source: https://sebastianraschka.com/blog/2026/us-china-open-weight-feedback-loop.html
crawled: 2026-11-21
translated: 2026-11-21
---

# 中美开源权重模型的反馈循环

> 原文：[The US-China Open-Weight Feedback Loop](https://sebastianraschka.com/blog/2026/us-china-open-weight-feedback-loop.html) · Sebastian Raschka

我确实认为，如果没有中国的开源权重模型，美国的开源权重模型不会达到今天的水准；反之亦然。而如果没有开源权重模型，专有模型也不会做到如今这样好（且便宜）。

竞争是件好事。

[![2021 至 2026 年美中 LLM 时间线，箭头标注旋转位置编码、分组查询注意力等思路在模型间的流动](/images/blog/2026/us-china-open-weight-feedback-loop/how-llms-build-on-each-other-preview.webp?v=2)](/images/blog/2026/us-china-open-weight-feedback-loop/how-llms-build-on-each-other.webp?v=2)

LLaMA 使用了来自 RoFormer 的旋转位置编码；反过来，DeepSeek LLM 67B 采用了 Google 的分组查询注意力，诸如此类。点击图片可放大查看。

## 参考文献

上图所示关联的出处如下。（注意：这张图并非完整清单，只是节选。）

| 模型 | 采用了什么思路？ |
| --- | --- |
| [LLaMA](https://arxiv.org/abs/2302.13971)（2023） | LLaMA 用 [RoFormer 的旋转位置编码](https://arxiv.org/abs/2104.09864)实现流行的 RoPE 方法——通过在每个注意力层旋转查询与键来编码 token 位置。（另见我的完整文章《[理解现代 LLM 的位置编码](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)》） |
| [DeepSeek LLM 67B](https://arxiv.org/html/2401.02954v1)（2023） | [分组查询注意力](https://arxiv.org/abs/2305.13245)如今已是标准技术：多组查询头共享同一组键值。（详见我的 [GQA 页面](https://sebastianraschka.com/llm-architecture-gallery/gqa/)） |
| [OLMoE](https://arxiv.org/html/2409.02060v1)（2024） | [DeepSeekMoE 推广了细粒度专家设计](https://arxiv.org/abs/2401.06066)，OLMoE（以及许多其他模型）都借鉴了这一设计。 |
| [DeepSeek-V3](/llm-architecture-gallery/models/deepseek-v3/)（2024） | DeepSeek 借鉴了 [Meta 的多 token 预测目标](https://arxiv.org/abs/2404.19737)：训练时由一个额外模块在常规的下一 token 目标之外再多预测一个 token。 |
| [Kimi K2](/llm-architecture-gallery/models/kimi-k2/)（2025） | [DeepSeek-V2 的多头潜在注意力（MLA）](https://arxiv.org/abs/2405.04434)推广了 MLA 机制，作为"GQA+滑动窗口"之外的 KV 缓存缩减方案：键与值在缓存中共享一份压缩表示。详见我的 [MLA 页面](https://sebastianraschka.com/llm-architecture-gallery/mla/)。 |
| [Qwen3-Next](/llm-architecture-gallery/models/qwen3-next-80b-a3b/)（2025） | [Qwen3-Next](https://sebastianraschka.com/llm-architecture-gallery/#card-qwen3-next-80b-a3b) 是最早采用注意力混合设计的架构之一，使用了来自 Gated DeltaNet 的[门控增量规则](https://arxiv.org/abs/2412.06464)。另见我的[混合注意力页面](https://sebastianraschka.com/llm-architecture-gallery/hybrid-attention/)。 |
| [Trinity Large](/llm-architecture-gallery/models/arcee-ai-trinity-large-400b/)（2026） | [Arcee 的 Trinity](https://sebastianraschka.com/llm-architecture-gallery/#card-arcee-ai-trinity-large-400b) 使用了来自 Qwen 门控注意力工作的[可学习 sigmoid 门](https://arxiv.org/abs/2505.06708)，在输出投影前缩放注意力输出。 |
| [Instella-MoE](/llm-architecture-gallery/models/instella-moe-16b-a3b/)（2026） | AMD 的 Instella 把 [DeepSeek 式 MLA](https://arxiv.org/abs/2405.04434) 与[注意力输出门控](https://arxiv.org/abs/2505.06708)相结合：由输入决定有多少 MLA 输出可以通过。 |
| [Marin Mochi](/llm-architecture-gallery/models/marin-mochi-535b-a23b/)（2026） | Open Athena 使用了苏剑林的[分位数平衡方法](https://openathena.ai/blog/quantile-balancing/)：对原始路由得分分箱，据此估计如何调整每个专家的路由偏置。 |

最初发布于 [Substack Notes](https://substack.com/@rasbt/note/c-393239969)。
