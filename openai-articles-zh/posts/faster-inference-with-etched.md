---
title: "从更好的模型到更快的推理：与 Etched 的合作"
title_en: "From better models to faster inference with Etched"
date: 2026-12-18
source: https://openai.com/index/faster-inference-with-etched/
crawled: 2026-12-22
translated: 2026-12-23
---

# 从更好的模型到更快的推理：与 Etched 的合作

> 原文：[From better models to faster inference with Etched](https://openai.com/index/faster-inference-with-etched/) · OpenAI 博客

为新硅芯片开发和优化 kernel，传统上需要对目标硬件的深入理解和艰苦细致的 kernel 工程。

OpenAI 与 Etched 合作，展示了我们的模型如何大幅加速这一过程：面对一个完全未出现在模型训练数据中的架构，在数小时内自动开发并优化推理软件。

基于 Etched 编程模型与架构的文档，我们的模型创建了一个数值精确的 Kimi-K3 Gated MLA kernel，并在 **28 小时内将其优化至 roofline 的 97%**。

OpenAI 模型还能够提升 Kimi-K3-2.8T 和 DeepSeek-V3.1 等已经过优化的模型在 Etched 硬件上的推理性能，覆盖 prefill 和 decode 两个阶段。

这些早期结果展示了我们的模型跨异构计算平台泛化的潜力。

## 从零达到接近 roofline 的性能

我们的模型为新支持的模型开发软件，速度远快于工程师单打独斗。

基于 Etched 编程模型与架构的文档，我们的模型创建了一个数值精确的 Gated MLA kernel，并在 **28 小时内将其优化至 roofline 的 97%**。roofline 会在给定硬件算力和内存带宽限制的前提下，估算一个工作负载的性能上限。

*Etched 平台 Kimi K3 MLA kernel 达到 roofline 的 97%，余弦相似度 >0.999。*

这展示了我们的模型如何加速新硬件上的开发：过去需要团队数周乃至数月才能完成的工作，现在数小时到数天内即可完成。

## 针对陌生硬件的优化

Etched 的架构和编程环境并未包含在我们模型的训练数据中。从一个已经过资深 kernel 工程师和 AI 智能体共同优化的 Kimi-K3 实现出发，我们的模型在 **30 小时内将每芯片 prefill 吞吐量提升了 14.2%**。强大的 prefill 性能是现代推理工作负载的关键——这类工作负载处理的上下文长度和提示规模都在不断增长。优化后的版本产出与原版几乎一致，余弦相似度得分超过 0.999。

*工程师优化版 Kimi K3 2.8T 的 prefill 吞吐量提升 14.21%，余弦相似度 >0.999。*

prefill 之后是 decode，即推理中模型生成输出并返回给用户的阶段。对于 DeepSeek-V3.1 671B，我们在多个并发度上提升了 decode 性能：**C=1（27%）、C=16（49%）、C=256（116%）**。

*DeepSeek-V3.1 在并发 1、16 和 256 下的解码速度提升，各项 KL 散度均 ≤ 0.015。*

这种方法很好地泛化到了模型中不同类别的 kernel。对于并发 8 下的 Kimi KDA Decode kernel，我们相比工程师优化基线取得了 21.25% 的提升。

*并发 8 下 Kimi KDA 解码性能相较工程师基线提升 21.25%。*

这些结果表明，模型能够把优化技术应用于训练数据之外的硬件，并利用实测反馈来发现哪些改动有效。

随着模型能力持续提升，跨异构计算平台的泛化正成为一项重要的新技能。

我们很高兴继续与 Etched 合作，在他们的第一代系统迈向量产之际，充分释放其最佳性能。
