---
title: "为 Claude Enterprise 引入模型路由器"
title_en: "Introducing a model router for Claude Enterprise"
date: 2026-12-14
source: https://claude.com/resources/articles/auto-model-router
crawled: 2026-12-22
translated: 2026-12-23
---

# 为 Claude Enterprise 引入模型路由器

> 原文：[Introducing a model router for Claude Enterprise](https://claude.com/resources/articles/auto-model-router) · Claude 博客

面向[统一 Claude 体验](https://claude.com/resources/articles/unified-claude-enterprise)（该体验把聊天与 Cowork 融合在一起）的模型路由器（model router），今天以测试版形式面向 Claude Enterprise 开放。管理员开启后，Auto 就会成为模型选择器中的默认选项。此后，Claude 会阅读每个新对话的第一条消息，据此选择模型（Claude Haiku 5.5、Sonnet 5.5 或 Opus 5.5）和努力等级（effort level）。

人们用 Claude 做各种事情，从修改语法到制定战略规划，而该选哪个模型并不总是显而易见。为了控制成本，一些组织为所有用户设定同一个默认模型，或者限制对前沿模型的访问，但这也会让员工在工作需要更强模型时用不上它。

模型路由器的设计目标是让模型与任务相匹配：复杂的工作由更强的模型承担，简单的工作不会消耗超出所需的资源。这有助于在成本与智能之间取得平衡，团队成员也不必为每次对话挑选模型。

> “从推行的角度看，新的模型路由器替我们省去了一个原本要对每位用户做培训的决策。员工无须思考就能用上适合手头工作的模型。”
> —— Dan Powell，Tourplan 平台负责人

### 让模型匹配任务

![Auto 让模型匹配任务：简单任务用 Haiku，日常工作用 Sonnet，复杂工作用 Opus。](https://assets.claude.com/49436b0427f69626795eb4fd531b08038f0c4fab.png)

发布之初，Auto 会根据第一条消息中的工作类型来挑选模型：

- **Haiku 5.5** 承担简短、简单的任务，例如总结邮件往来、提取数据或修改语法。
- **Sonnet 5.5** 处理日常工作，例如起草文档、跨已连接的应用更新记录，以及完成财务与会计任务。
- **Opus 5.5** 承担多步骤或高风险的工作，例如数据分析以及战略与规划。

Auto 匹配模型与任务的方式可能随时间变化，包括在新模型推出时。

一旦出现具体任务（例如起草文档或分析数据），Auto 就会选定模型。如果对话以「Hi, Claude」这样的问候或一个宽泛的问题开场，它通常会先使用 Sonnet 5.5，直到出现可以匹配的任务。选定之后，对话的其余部分一般会继续使用该模型，以保留提示缓存（prompt cache）。借助提示缓存，Claude 可以复用先前的对话内容，通常只需支付标准输入成本的约 5%–10%，而不必在每条消息时重新处理。每个模型都有各自的缓存，因此在对话中途切换模型，意味着以更高成本重新处理完整对话。

管理员启用 Auto 后，它就会成为有访问权限的成员在模型选择器中的默认选项。团队成员仍可以切换到他们可用的任何其他模型。

## 管理成本

Auto 对成本的影响，取决于你组织的工作构成以及当前使用的模型。工作更复杂的组织可能会看到更多 Opus 用量，而工作较简单的组织则会看到更多 Sonnet 和 Haiku 用量。在 Anthropic 的测试中，Auto 总体上大致成本中性，不过各家组织的结果有所不同。此前默认使用较小模型（如 Sonnet 或 Haiku）的组织，在启用 Auto 后往往要略微多付一些。

组织可以用模型路由器取代其他模型管控手段，例如让所有人都默认使用较小的模型，或限制对前沿模型的访问。虽然 Auto 的设计目标并非比这些管控手段更省钱，但它能帮你把前沿模型的支出导向最能受益的工作。

使用路由器没有额外费用，每个对话会话按 Auto 所选模型的标准费率计费。

## 衡量影响

管理员可以在 Analytics 的一个新页面上查看 Auto 在组织中的运行情况。页面会显示有多少成员和对话在使用 Auto、这些对话由哪些模型处理，以及自启用 Auto 以来用量和支出的变化。

## 管理 Auto 访问权限

Auto 仅以主动选择加入的方式提供。管理员可以为整个组织或自定义角色开启它，它就会成为这些团队成员在模型选择器中的默认选项。

开启 Auto 会覆盖你在统一 Claude 体验中为 Haiku 5.5、Sonnet 5.5 和 Opus 5.5 设置的任何模型与努力等级限制，因此拥有 Auto 的成员可以使用全部三个模型。你对其他模型（包括 Fable）的限制不会改变。

处于 Efficient 模式的成员无法使用 Auto，而且它尚未对部分组织开放，包括使用零数据保留（zero data retention）、HIPAA 就绪配置或客户管理加密密钥的组织。

## 开始使用

请访问[帮助中心](https://support.claude.com/en/articles/18415222-model-router-in-unified-claude-beta)，了解如何为你的组织开启 Auto。
