---
title: "用 Decisions API 构建响应更快的应用"
title_en: "Build more responsive apps with the Decisions API"
date: 2026-10-22
source: https://openai.com/index/decisions-api/
crawled: 2026-12-22
translated: 2026-12-23
---

# 用 Decisions API 构建响应更快的应用

> 原文：[Build more responsive apps with the Decisions API](https://openai.com/index/decisions-api/) · OpenAI 博客

应用和智能体在工作流中要做许多细小的决策：如何分类一条输入、把请求路由到哪里，或者下一步采取什么行动。单个来看都很简单，但放到规模化场景下，它们的延迟和成本就会不断累积。

今天，Decisions API 正式全面开放。Decisions API 基于 [GPT‑6 Luna](https://openai.com/index/introducing-gpt-6-sol-and-luna/) 构建，把 Luna 的智能聚焦于答案有界的问题上，帮助应用和智能体基于文本、图像和结构化输入做出近实时决策，速度最高可达通过 Responses API 使用 GPT‑6 Luna 的 10 倍。

自公开测试版以来，我们新增了原生的 GPT‑Live 集成、面向复用上下文的提示词缓存，以及美国和欧盟的推理驻留选项。开发者还可以传入原生 JSON 输入、在问题指令中附带图像，并且每个请求最多可提出 400 个问题——是此前上限的两倍。我们也在持续改进延迟，包括在亚洲多个区域增加了容量。

## 各团队如何使用 Decisions API

Decisions 的早期采用已经展现出它在各种用例中的适用性。

在 OpenAI 内部，多个团队正在把 Decisions API 应用于产品和业务工作流。dots 团队用它缩短响应时间、提升交互性。个人财务团队用它对交易描述进行分类；传播团队则用 Decisions 按主题对媒体报道分类，并评估报道是强化还是挑战了关键叙事——帮助识别哪些内容值得更仔细的审阅。

这些早期案例展示了快速、结构化的决策如何跨越各种用例，把涌入的信息转化为有用的行动。客户对 Decisions API 的应用同样广泛——从精确归因 AI 成本，到让语言学习体验更具互动性。

*—— Biswaroop Palit，Box 产品管理平台与集成副总裁*

*—— AJ Stuyvenberg，Datadog 高级工程师*

*—— René Sultan，Ramp 研究工程师*

*—— Ajeet Grewal，Sierra 工程师*

—— Andrew Hsu，Speak CTO

- Box
- Datadog
- Ramp
- Sierra
- Speak

## 选择你的应用需要的决策类型

使用 Decisions API 很简单：开发者定义一个问题及其允许的答案，然后以文本、图像或原生 JSON 的形式提供上下文。API 会返回三种受支持的答案类型之一——概率（probability）、选择（choice）或评分（score）——应用可以据此决定接下来的动作。答案类型的多样性让 Decisions 能够适用于各种各样的用例。

Decisions API 支持三种答案类型：

| 类型 | 用途 | 主要结果 |
| --- | --- | --- |
| predicate | 估计某项条件为真的概率，例如一件商品是否存在可见破损。 | probability：介于 0 到 1 之间、表示该条件为真的估计值。 |
| choice | 从预定义选项中选出一个，例如智能体应当继续、重试还是请求澄清。 | choice：你提供的取值之一。响应中还包含概率和置信度。 |
| score | 按照评分量规中有序的等级对输入进行评定，例如破损的严重程度。 | score：各等级索引的概率加权平均值。 |

## 用 Decisions API 和 GPT‑Live 构建实时语音体验

借助 [GPT‑Live](https://openai.com/index/introducing-gpt-live-1-in-the-api/)，你可以为语音应用带来自然、富有表现力的对话，并通过流畅的打断处理让交谈持续进行。Decisions API 现在[与 GPT‑Live 原生集成](https://developers.openai.com/api/docs/guides/decisions-voice)，帮助应用在实时对话中做出快速、聚焦的决策。客服智能体可以决定是提出澄清性问题、路由请求还是升级问题；虚拟形象（avatar）则可以随着用户说话调整面部表情，并根据用户的话语以眨眼或微笑回应，营造更有互动感的体验。

下面的示例使用转录更新来选择虚拟形象的表情。请将这段配置添加到现有 GPT‑Live 会话的 `session.triggers` 中。

#### JSON

```
{
  "type": "decisions",
  "event_type": "session.input_transcript.delta",
  "decisions": {
    "questions": [{
      "type": "choice",
      "name": "reaction",
      "instructions": "Choose an appropriate reaction for the avatar based on the user's latest message.",
      "choices": [
        { "value": "neutral" },
        { "value": "happy" },
        { "value": "sad" },
        { "value": "concerned" }
      ]
    }]
  }
}
```

Live 会发出一个 `decision.event`；应用读取选中的 `reaction`，并据此为角色添加动画。[进一步了解如何将语音连接到 Decisions API。](https://developers.openai.com/api/docs/guides/decisions-voice)

## 亲自试用 GPT‑Live 上的 Decisions

开始前麦克风保持关闭

连接中

会话将于 0:00 后结束

会话已结束。想继续对话的话，可以重新开始。

开始前麦克风保持关闭

## 表情面板

点击一个表情即可预览。

## 实时决策

看看 Decisions API 如何根据你们双方说的话选择面部表情。

### 你说的话

在你说话时观察反应。

### 助手说的话

在助手回应时观察表情。

试着说

我对着我的猫排练了试镜。它看到一半就走了出去。

我有个秘密。凑近一点。

其实，是我妹妹拿到了那个角色。这是她的第一场演出！

我对明天有点紧张。你能陪陪我吗？

我刚拿到那个角色！你能和我一起庆祝吗？

做出惊讶的表情，然后告诉我你看到了什么。

你能搜索一下下一次流星雨的时间吗？

我对着我的猫排练了试镜。它看到一半就走了出去。

本演示有时间限制。使用本演示即表示你同意 OpenAI 的[使用条款](https://openai.com/policies/terms-of-use/)并知悉我们的[隐私政策](https://openai.com/policies/privacy-policy/)。

## 构建并评估你的第一个决策

Decisions API 今天起随 GPT‑6 Luna 通过专属的 Decisions 端点正式全面开放。当前的费率和缓存详情请参阅[定价与可用性指南](https://developers.openai.com/api/docs/guides/decisions#pricing-and-availability)。

从你的应用经常要做的一项重复性决策入手。定义问题、可能的答案，以及区分它们所需的上下文。可以在 [Decisions Playground](https://platform.openai.com/decisions) 中用你自己的文本或图像，在反映真实使用的示例上进行测试，也可以按照[开发者指南](https://developers.openai.com/api/docs/guides/decisions)发出你的第一个请求。

Decisions API 的价格为每百万输入 token 0.10 美元，缓存输入为每百万 token 0.01 美元。关于 30 分钟和 12 小时缓存写入的费用，请[阅读我们的定价指南](https://developers.openai.com/api/docs/pricing?utm_source=chatgpt.com)。你只需为输入 token 付费：没有输出 token 费用。区域化处理在美国和欧盟可用，符合条件的客户还可以使用[零数据保留（Zero Data Retention）](https://developers.openai.com/api/docs/guides/your-data)。详情请参阅[定价与缓存](https://developers.openai.com/api/docs/guides/decisions#pricing-and-availability)和[数据管控](https://developers.openai.com/api/docs/guides/your-data)。
