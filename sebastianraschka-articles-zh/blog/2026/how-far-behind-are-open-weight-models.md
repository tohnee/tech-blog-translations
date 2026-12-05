---
title: "开源权重模型落后多少？"
title_en: "How Far Behind Are Open-Weight Models?"
source: https://sebastianraschka.com/blog/2026/how-far-behind-are-open-weight-models.html
crawled: 2026-12-04
translated: 2026-12-04
---

# 开源权重模型落后多少？

今天发布的一堆密码学相关公告让我好奇：开源权重模型距离专有前沿到底有多远，我想用数据来支撑这个判断。

于是我绘制了 2024 年 5 月至 2026 年 12 月的开源权重滞后曲线。Artificial Analysis 智能指数适合比较新发布的模型，但它采用的评测会随版本变化。为了在统一尺度上跨时间比较，我使用了 [Artificial Analysis Progress Index v1](https://artificialanalysis.ai/evaluations/artificial-analysis-progress-index)。

下面这张图怎么读？对表中每个主要的开源权重模型发布，取它权重公开的那一天，再回溯到第一个（公开可用的）专有模型达到或超过其分数的日子。这两个日期之差就是发布时的滞后。举个具体的例子，用 [Kimi K3.1 Pro](https://sebastianraschka.com/llm-architecture-gallery/#card-kimi-k3-1-pro)：它发布当天与 64 天前发布的 Claude Fable 5.1 水平相当。

几个旗舰开源权重发布在推出时大约落后 2 到 6 个月。Llama 3.1 405B 落后 71 天，[DeepSeek-R1](https://sebastianraschka.com/llm-architecture-gallery/#card-deepseek-r1) 落后 130 天，[Kimi K3](https://sebastianraschka.com/llm-architecture-gallery/#card-kimi-k3) 落后 95 天，[Amazon Ergo](https://sebastianraschka.com/llm-architecture-gallery/#card-amazon-ergo-1-1t-a55b) 落后 175 天。

[![专有模型分数与开源权重发布滞后的时间线。2026 年 12 月 3 日，Kimi K3.1 Pro 落后 93 天，Amazon Ergo 落后 177 天。](https://sebastianraschka.com/images/blog/2026/how-far-behind-are-open-weight-models/open-weight-model-lag.webp)](https://sebastianraschka.com/images/blog/2026/how-far-behind-are-open-weight-models/open-weight-model-lag.webp)

阶梯线追踪当前公开可用的最佳专有模型分数。每个点标记某个开源权重模型权重公开的日子，其水平线回溯到第一个达到该分数的专有模型。点击图片可放大。

- 图中 64 天是 Kimi 权重于 11 月 4 日公开时的滞后。
- 表中 93 天是截至 12 月 3 日的滞后，即权重发布 29 天之后。

2026 年 12 月 3 日，Claude Fable 5.2 以 368 分领跑专有前沿。要找到开源权重领先者的分数，我们得回溯多久？

- [Kimi K3.1 Pro](https://sebastianraschka.com/llm-architecture-gallery/#card-kimi-k3-1-pro) 以 337 分领跑全部开源权重模型，这是 Claude Fable 5.1 在 93 天前（约 3 个月）达到的水平。Kimi 权重 11 月 4 日发布时差距是 64 天。
- [Amazon Ergo](https://sebastianraschka.com/llm-architecture-gallery/#card-amazon-ergo-1-1t-a55b) 以 323 分领跑美国开源权重模型，这是 Claude Fable 5 在 177 天前（约 6 个月）达到的水平。Ergo 权重 12 月 1 日发布时差距是 175 天。

按这个衡量方式，中国与美国的开源权重领先者相差约 3 个月。各实验室可能更早就用私有模型达到了这些分数。

（来源：我最初发布于 [LinkedIn](https://www.linkedin.com/feed/update/urn:li:activity:7534276015804624896/)。）
