---
title: "Qodo 用 Codex 为 AI 代码评审注入上下文"
title_en: "Qodo builds context into AI code review with Codex"
date: 2026-11-02
source: https://openai.com/index/qodo-codex-plugin/
crawled: 2026-12-22
translated: 2026-12-24
---

# Qodo 用 Codex 为 AI 代码评审注入上下文

> 原文：[Qodo builds context into AI code review with Codex](https://openai.com/index/qodo-codex-plugin/) · OpenAI 博客

[Qodo](https://www.qodo.ai/) 构建面向代码评审和软件质量的 AI 工具，为编程智能体提供理解其改动代码所需的组织知识。联合创始人兼 CEO Itamar Friedman 称之为「编程智能体的最佳拍档」。

Qodo 使用包括 GPT-6 Astra 在内的 OpenAI 模型来汇集工程知识、评审代码并监控软件质量。它的 Codex 插件把这些上下文和评审带入开发者的编码会话。

> 「我们喜欢 OpenAI 的模型。我们要的是前沿的、推理能力最强的模型，同时也需要那些真正快速的模型。」

## 用 Codex 跨仓库发现 P0 级 bug

Itamar 描述了可能横跨 10,000 个甚至更多仓库的客户环境：一处本地代码改动可能破坏下游服务，即便这个改动单独看是正确的。Qodo 在 Codex 市场构建了一个插件来解决这个问题。

「Codex 特别擅长接收一个本地任务并高效地完成它，」Itamar 说。Qodo 的插件让 Codex 通过 Qodo 的 Agentic Toolbox 获得代码库知识、组织规则和独立评审。

有了上下文，Codex 可以把跨仓库的依赖关系考虑在内，包括由不同 Git 提供商托管的仓库，或通过 Kafka 连接的服务。「Qodo 会建立这种关联，帮助 Codex 把软件当作一个整体来看待，不遗漏那些 P0 级 bug，」Itamar 说。

## 自动化评审，同时保留人类判断

在 Codex 开始编写代码之前，它可以使用 Qodo 的插件检索相关的代码库规则，以及拉取请求的历史和模式。Codex 完成修改后，Qodo 会评审这些修改，并在开发者发起拉取请求之前，于同一会话中把发现直接返回给 Codex。

Qodo 的 AI 开发者关系负责人 Nnenna Ndukwe 看到，开发者正在用这个工作流在 Codex 中借助 GPT-6 模型构建功能、清理技术债。他们正在把 Codex 的编码工作与 Qodo 的独立评审之间的交接自动化。「这正是我看到开发者们在做的事，非常令人兴奋，因为 GPT-6 的能力极强，」Nnenna 说。

Itamar 把编码和评审智能体比作「阴与阳」：一个创造代码，另一个挑战代码。每个角色都需要自己的配置和上下文，还可能涉及多个智能体。他的愿景是让智能体讨论各自的发现，把「它们无法达成一致的部分」提交人工评审。开发者将成为规划者和评审者，能够连同智能体的讨论、上下文和先前开发者的决策一起，检视那些悬而未决的问题。

「信任就是这样建立起来的，」Itamar 说。「我认为这让整个过程整体上更高效了，」Nnenna 补充道。「我们得以发挥自己专业能力中最好的部分。」

## 让 Codex 融入每天的工作

在 Qodo 内部，Nnenna 一直在自己的自动化开发工作流和知识型工作中使用 GPT-6 Astra 的 Extra High 和 Ultra 推理力度档位。

> 「Codex 有什么是做不到的？Codex 做的一切我都喜欢。我喜欢把 AI 和自动化结合起来的理念。」

Nnenna 会定时安排 Codex 汇报她本周完成的工作，以及接下来可以在哪些方面聚焦或改进。她还用它研究社交平台上关于智能体工程的讨论，为开发者内容提出选题想法。至于自己的代码改动，她会定时安排 Codex 分析她的工作，并建议创建或改进哪些智能体技能。

## 用 Decisions API 选择适用哪些编码规则

Itamar 看到了一个机会：用 OpenAI 近期发布的 Decisions API 来选择在开发的每个阶段适用哪些规则和智能体技能，而不是事事都依赖语言模型来做决定。

他举了一个例子：Decisions API 可以先从 200 条规则中选出需要检查的规则，再让语言模型就相关的规则进行推理，既让选择更快、成本更低，又提升了评审质量。「Decisions API 对我们来说是一个巨大的机会，可以为这个过程带来更多信任，」Itamar 说。

## 构建客户可以拥有的软件工厂

Nnenna 说，Qodo 的方法结合了「人工智能的最佳一面和传统软件工程与脚本编写的最佳一面」。公司知识为编程智能体引路，独立评审检查它们的工作，人类的专业能力则解决剩下的问题。

这奠定了 Itamar 所描述的「软件工厂」的基础：一个客户可以自行组装并拥有的系统，把编码与评审智能体结合起来，并理解软件在生产环境中如何变化。

Qodo 正与 OpenAI 一起构建这样的未来：编程智能体把公司更多的经验调动起来投入工作，开发者则把自己的判断力用在最要紧的地方。

## OpenAI ♥ startups
