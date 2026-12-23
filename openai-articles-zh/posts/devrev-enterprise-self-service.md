---
title: "DevRev 借助 GPT‑6.1 Sol 实现自主化自助服务"
title_en: "DevRev delivers autonomous self-service with GPT‑6.1 Sol"
date: 2026-11-04
source: https://openai.com/index/devrev-enterprise-self-service/
crawled: 2026-12-22
translated: 2026-12-23
---

# DevRev 借助 GPT‑6.1 Sol 实现自主化自助服务

> 原文：[DevRev delivers autonomous self-service with GPT‑6.1 Sol](https://openai.com/index/devrev-enterprise-self-service/) · OpenAI 博客

[DevRev](https://devrev.ai/) 打造了 Computer 和 Operator，帮助服务和运营团队把哪怕最棘手的客户与员工请求也办理到底。据 DevRev 首席技术官 Ahmed Bashir 介绍，Computer 和 Operator 的设计能够基于实时数据进行推理；操作可回滚，答案也能追溯其来源。

DevRev 将 OpenAI 模型（包括 GPT‑6 Astra 和 GPT‑6.1 Sol）与自研的执行框架（harness）相结合——后者负责连接公司知识，并让团队控制智能体可以执行的操作。在 DevRev 看来，OpenAI 模型在服务客户与员工所需的速度和成本下，提供了推理能力与可靠性。

> 「关键是这些能力的组合：既要有恰当的推理能力，又要值得信任、高度对齐，而且最重要的是，延迟表现必须过关。」

## 让 AI 结合公司上下文工作

OpenAI 模型为 Computer 和 Operator 背后的推理、规划和工具选择提供动力。在 DevRev 的 Agent Studio 中，用户可以通过与 AI 对话来描述自己希望某个工具如何运作，并用固定规则定义其行为的部分细节。

DevRev 会把模型与提供公司上下文、执行权限控制和管理操作的软件放在一起测试。其 Enterprise-Bench 基准评测的是：当数据存在多个版本、信息分散在不同系统、访问权限因人而异时，它们能工作得多好。

Ahmed 表示，GPT‑6.1 Sol 在这些评测中表现出色。当客户或员工与 AI 智能体交互时，模型需要理解请求中的细微差别，并以业务可承受的成本快速响应。「我认为它把平衡拿捏得恰到好处，」Ahmed 说。

## 用 Codex 构建软件和销售演示

在 DevRev 内部，工程师们对最佳构建方式做出了明确选择。「我们整个团队都在用 Codex，」Ahmed 说。在工程师们试用过多种编码工具之后，这一采纳是自然而然生长起来的。到接受采访时，DevRev 已完全转向 Codex，并退订了 Cursor 许可证。

在 Ahmed 看来，这反映了开发者真正看重的东西：「开发者要的就是最好的工具，你骗不了他们。」他的工程师们毫不含糊地表示希望继续使用 Codex。

> 「我们认为 Codex 远超其他选择，是最佳的使用体验。」

DevRev 的销售工程师还使用 GPT‑6 Astra 为公司在国际会议上的展台制作演示。

## 更快响应客户与员工

当客户或员工求助时，请求可能需要 Operator 理解问题、执行已获批准的操作，或者交给 Computer 为合适的人选做好行动准备。Ahmed 看到 Decisions API 和 Ultrafast 有机会帮助这些工作流快速收尾，而无需每一步都进行深度推理。

其中一些决策很难用固定规则来定义、成本也高，尤其是当它们依赖的信息不断变化时。Ahmed 希望构建者能够以对话方式描述更多这类逻辑，并为每个任务选择恰当类型的智能。「这些事情必须能在几秒内自行运行并完成，而不是几分钟，」他说。

## 兑现自助服务的承诺

DevRev 的下一个目标，是让 Operator 承担耗时更长、要求更高的客户与员工请求，同时保持操作可追溯、有权限控制且可回滚。

在 Ahmed 看来，查找知识库答案、升级套餐或办理退款这类常见的支持任务只是起点。「我们想真正兑现自助服务的承诺，」他说。

凭借 OpenAI 的前沿智能，DevRev 正朝着让 Computer 和 Operator 把更复杂的请求办理到解决的方向构建，辅以公司知识和相应管控，让智能体能够代表个人采取行动。

## OpenAI <3 初创公司
