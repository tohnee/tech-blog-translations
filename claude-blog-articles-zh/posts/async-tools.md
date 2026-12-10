---
title: "让智能体等待工具时继续工作"
title_en: "Keep agents working while they wait for tools"
date: 2026-12-09
source: https://claude.com/resources/articles/async-tools
crawled: 2026-12-10
translated: 2026-12-10
---

# 让智能体等待工具时继续工作

> 原文：[Keep agents working while they wait for tools](https://claude.com/resources/articles/async-tools) · Claude 博客

今天我们推出异步工具，现已在 Messages API 中正式可用。处于公开测试阶段的 Claude Managed Agents 也支持异步工具。有了异步工具，等待单个工具的结果时，任务的其他部分仍可推进。构建或测试还在运行，Claude 就可以继续工作。

## 异步工具的工作原理

未使用异步工具时，Claude 会等到每次工具调用返回结果才继续。使用异步工具后，应用可以告诉 Claude，结果会稍后返回，Claude 随即可以转去处理其他工作。例如，你让 Claude 运行一套耗时 20 分钟的测试，同时撰写与测试无关的发布说明。Claude 可以在测试运行期间撰写说明。

[视频](https://assets.claude.com/280fc0d51e0cb21b8040eb32e9803ae7a3a76bda.mp4)

应用告诉 Claude 测试还在运行，Claude 随即开始撰写发布说明。测试结束后，应用发送结果，Claude 就能排查失败项。

运行测试、分析大型数据集，以及跨大量文档检索，都适合使用异步工具，前提是工具调用期间 Claude 还有其他工作可做。你可以保留已有的工具定义，在每次调用时决定哪些结果稍后发送。

在 Claude Managed Agents 中，创建会话时即可启用异步工具。工具运行期间，Claude 和它的子智能体可以继续工作，Claude 也可以在此期间回复你的消息。

## 开始使用

异步工具支持 Claude Opus 4.8 及更新的模型。在 Claude Platform、Claude Platform on AWS 和 Claude Models on Google Cloud（由 Anthropic 管理）上，Messages API 与 Claude Managed Agents 均可使用异步工具。在 Amazon Bedrock、Claude Models on Google Cloud（由 Google 管理）和 Microsoft Foundry 上，异步工具仅在 Messages API 中可用。

要为智能体添加异步工具，请[查阅文档](https://platform.claude.com/docs/en/agents-and-tools/tool-use/async-tools)。
