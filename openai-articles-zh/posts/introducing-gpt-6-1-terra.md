---
title: "GPT-6.1 Terra"
title_en: "GPT-6.1 Terra"
date: 2026-10-26
source: https://openai.com/index/introducing-gpt-6-1-terra/
crawled: 2026-12-22
translated: 2026-12-24
---

# GPT-6.1 Terra

> 原文：[GPT-6.1 Terra](https://openai.com/index/introducing-gpt-6-1-terra/) · OpenAI 博客

## 大规模交付快速而强大的计算机使用

我们推出 **GPT-6.1 Terra**——一个快速、高效的模型，将细致的视觉推理与精准的计算机使用（computer use）相结合，并带来更清晰、更自然的写作。相较 GPT-5.6 Terra，它是一次显著的跃升，擅长那些填满工作日的沟通与计算机任务——从起草提案、解读技术图纸，到填写表单、剪辑视频。

Terra 继续在我们各模型家族中推进成本-智能前沿，提供速度、能力与成本的新平衡。其标准 API 价格比 GPT-5.6 Terra 和 GPT-6.1 Sol 低 50%，让开发者可以划算地自动化大工作量任务，比如读取进来的发票并把其明细录入会计软件。在 ChatGPT Work 和 Codex 中，你的套餐配合 GPT-6.1 Terra 能走得更远——同样的用量额度可以覆盖比 GPT-5.6 Terra 更多的任务，更大大超过 GPT-6.1 Sol 或 GPT-6 Astra。

## 从视觉理解到行动

我们在 **Agents' Last Exam** 上测量了 GPT-6.1 Terra 的计算机使用能力，这是一个专业任务基准，包括把建筑图纸转换成 3D 模型，以及逐镜头审看一部动画电影、为修复团队制作带时间码的日志。在中等推理投入下，GPT-6.1 Terra 比 GPT-5.6 Terra 高出 15 个百分点，成本约为其三分之一。它甚至能追平 GPT-6 Astra 的表现，而每 token 价格仅为其十分之一。在最大投入下，Terra 的 token 效率是 Claude Opus 5.5 的三倍以上，每 token 价格为其四分之一，合计每任务成本约低 9 倍。Terra 还快得多，完成任务的速度**比 GPT-6 Astra 和 GPT-6.1 Sol 都快三倍以上**。

在视觉推理基准 **MMMU-Pro** 上，GPT-6.1 Terra 在每一档推理设置下都优于 GPT-5.6 Terra。它甚至以低得多的成本，几乎追平我们能力最强的前沿模型 GPT-6 Astra 和 GPT-6.1 Sol 的得分。

**OSWorld 2.1** 测试 AI 智能体使用桌面应用完成多步骤任务的能力，比如根据技术图纸构建 3D 模型。在中等推理投入下，GPT-6.1 Terra 以每任务成本的一小部分超越了 GPT-5.6 Terra 的最佳成绩。

## 事实性与编程上的显著跃升

今年，我们投入大量精力降低我们模型产生的幻觉和事实错误。在我们内部的易错提示词基准上，低推理投入下的错误率从 GPT-5.6 Terra 的 53.6% 降至 GPT-6.1 Terra 的 16.7%，下降近 37 个百分点。在最大投入下，错误率下降 18 个百分点至 4.3%，几乎追平 GPT-6 Astra 和 GPT-6.1 Sol 的水平。

对软件工程而言，GPT-6.1 Terra 相比 GPT-5.6 Terra 是一次重大改进。**Terminal-Bench 4.0** 测试编程智能体从命令行解决问题的能力，例如修复一个加载时版式会发生偏移的网页。在最大推理投入下，GPT-6.1 Terra 解决了 50.3% 的任务，是 GPT-5.6 Terra 公布成绩 21.5% 的两倍多。面对最复杂的编程任务，GPT-6.1 Sol 和 GPT-6 Astra 仍是更好的选择。

**Terminal-Bench-Science 0.1** 测试智能体使用代码执行科学研究任务的能力，例如在延时视频中追踪细胞分裂。在最大推理投入下，GPT-6.1 Terra 以更低的成本超越 GPT-6.1 Sol，与 Opus 5.5 的差距缩小到 5 分以内，而估算成本不到其五分之一。

## 安全与对齐

在我们让强大的 AI 更高效、更可及的同时，我们持续训练、测试并改进安全防护。在我们的 Preparedness 框架下，GPT-6.1 Terra 在网络安全方面达到 Critical（关键）阈值，并保持了为 GPT-6 Astra 开发的各项保护措施。

GPT-6.1 Terra 带来了 GPT-6 系列的对齐改进。根据我们的评测，与 GPT-5.6 Terra 相比，GPT-6.1 Terra 更能守住任务范围，也更愿意向用户如实披露局限和潜在的阻碍。在我们的提示注入测试中，GPT-6.1 Terra 对旨在使其偏离用户任务的恶意指令也表现出很强的抵抗力。更多细节见[系统卡片](https://deploymentsafety.openai.com/gpt-6-1-terra)。

## 定价与可用性

从今天起，GPT-6.1 Terra 面向 ChatGPT Work 和 Codex 中的所有 Plus、Pro、Enterprise 和 Edu 用户开放。开发者也可以通过 OpenAI API 以 `gpt-6.1-terra` 访问它。

标准 API 定价为每百万输入 token $1、每百万缓存输入 token $0.05、每百万输出 token $5。
