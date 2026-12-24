---
title: "在 API 中用 GPT-Live-1 构建更自然的语音体验"
title_en: "Build more natural voice experiences with GPT-Live-1 in the API"
date: 2026-09-10
source: https://openai.com/index/introducing-gpt-live-1-in-the-api/
crawled: 2026-12-22
translated: 2026-12-24
---

# 在 API 中用 GPT-Live-1 构建更自然的语音体验

> 原文：[Build more natural voice experiences with GPT-Live-1 in the API](https://openai.com/index/introducing-gpt-live-1-in-the-api/) · OpenAI 博客

我们在 API 中推出 GPT-Live-1，为开发者提供一个强大、自然的语音模型，用于构建语音应用和业务工作流。GPT-Live-1 [最初在 ChatGPT 中亮相](https://openai.com/index/introducing-gpt-live/)，能够同时听和说，并且正如 [Codex 和 ChatGPT Work 所展示](https://www.youtube.com/watch?v=E0ZMOschrTU)的那样，可以把更深入的推理和行动委托给与之搭配的模型和工具。

针对 GPT-Live-1 的 API 发布，我们专注于让开发者围绕自己的用户、工作流和目标来引导和定制语音体验的新能力。GPT-Live-1 的一项核心优势——流畅的打断处理——已经在产生业务影响：在早期评测中，Speak 发现 GPT-Live-1 给了学习者更多在语言导师回应前思考的时间，相较以往的基于轮次的系统把打断减少了近 80%。

GPT-Live-1 在 API 中的关键优势：

- **打断处理：**通过单一模型同时对输入和输出音频进行推理来改进打断处理，避免级联式 STT–LLM–TTS 架构带来的延迟和脆弱交接。
- **推理与工具调用委托：**GPT-Live-1 可以把推理和工具调用委托给 GPT-6 Astra 这样的后端文本模型或第三方模型。
- **语气、节奏与风格：**让开发者通过系统提示词塑造智能体的语气、节奏和会话风格。
- **静默上下文管理与背景噪音：**更好地处理背景噪音和静默，不打断对话，也不把每一步都出声解说。
- **长会话可靠性：**改进长时交互中的上下文保持和会话质量。
- **电话支持：**支持部署全双工语音智能体接听电话，从餐厅预订到客户支持。

## 试试 GPT-Live-1

- **随意插话——自然地。**请求帮助，然后在回应中途打断，修改问题或补充细节。
- **随身携带。**在户外散步或日常背景噪音中尝试对话，看看它如何始终跟上你。
- **玩起来。**大笑、犹豫、用简短的附和，或短暂地和旁边的人说话——然后继续对话。

本演示有时间限制。使用即表示你同意 OpenAI 的[条款](https://openai.com/policies/terms-of-use/)并知悉我们的[隐私政策](https://openai.com/policies/privacy-policy/)。

## 简化语音智能体架构，降低语音延迟

传统语音智能体把语音转文本、推理模型和文本转语音拼接在一起。每一次交接都会增加延迟，也带来更多丢失时机、上下文或对话自然节奏的机会。开发者往往要负责协调这些阶段，包括有人打断、停顿或改变方向时会发生什么。

GPT-Live-1 在单个模型内处理听和说，简化了语音层。它可以在打断和附和发生的同时即时响应，并把更深入的推理委托给后端。这让对话得以继续，工作在后台完成。

—— Tony Stoyanov，联合创始人兼 CTO

开发者来选择对话背后的模型、工具和智能体执行框架（harness）。例如，可以把 GPT-Live-1 与 Luna 这类模型搭配处理排程或订单更新等大流量任务，而用 Astra 这类模型处理需要推理的复杂客户问题。这种灵活性让开发者能按任务匹配推理深度、速度和成本。

GPT-Live-1 原生提供 ASR 转录文本和回复文本。它还具备强大的字母数字理解能力，并支持关键词偏置（keyword biasing）。虽然 GPT-Live-1 不是基于轮次的模型，但它原生支持轮次检测，开发者仍可围绕显式的轮次边界进行构建。

## 度量全双工优势

在我们的各项评测中，GPT-Live-1 的 Full Duplex Bench 表现较 GPT-Realtime-2.1 提升 30 个百分点，在话轮转换延迟和交互行为上提升显著。搭配 medium 推理投入的 GPT-6 Astra 时，它还在 Tau3 上排名第一——该基准衡量前沿语音智能体在端到端任务上的智能。

评测航空、零售和电信领域的口语客服任务。Pass@1 衡量任务成功率；标题数字为各领域等权汇总。

* GPT Live 后端：Astra（medium）。

评测带知识检索和账户工具的口语银行客服。Pass@1 为 97 项 banking_knowledge 任务成功完成的比例。

* GPT Live 后端：Astra（medium）。

评测停顿处理、会话话轮转换、打断与附和语。

测试对背景语音、对他人说话、听众附和与打断的反应。

度量智能体在用户结束一轮后多快开始回复。

测试从含自然停顿、犹豫和自我更正的口语请求中进行工具使用。Pass@1 对工具调用序列打分。

* GPT Live 后端：Terra（low）。

评测对含停顿、犹豫和自我更正的工具使用请求的口语回答。衡量回答与参考意图的匹配程度。

* GPT Live 后端：Terra（low）。

## 客户怎么说

—— Alex Levy，首席技术官

—— Andrew Hsu，联合创始人兼 CTO

—— Jordan Neill，COO

—— Walden Yan，联合创始人兼 CPO

## 全新语音选项

开发者需要契合自己产品、且在使用者听来自然的语音。借助 GPT-Live-1，我们从一小组实时语音扩展到覆盖更多口音、方言和语言的更广选择，让开发者在助手的声音上拥有更多选择。

收听全新语音

未来几个月我们将继续扩展语音选项和语言可用性。

## 定价与可用性

GPT-Live-1 即日起[在 API 中提供](https://developers.openai.com/api/docs/guides/live)，前端语音层每分钟 $0.05。为它搭配合适的后端模型和智能体执行框架，构建能随所需工作量扩展的语音体验。

#### 将 GPT-Live-1 连接到 Codex

```
1import { Codex } from "@openai/codex-sdk";23const thread = new Codex().startThread({4  workingDirectory: "./repo",5  sandboxMode: "read-only",6  approvalPolicy: "never",7});89async function answer(live, delegationId, context) {10  const { finalResponse } = await thread.run(11    `Answer the latest question using this repo.12     Reply in two short spoken sentences.\n${context}`13  );1415  live.send({16    type: "session.commentary.append",17    delegation_id: delegationId,18    content: finalResponse,19  });20}
```

将 GPT-Live-1 连接到 Codex。此摘录展示应用如何把对话上下文传给 Codex，并把它的答案返回给 GPT-Live-1。连接建立和委托处理已省略。

如需定制语音访问，请[联系销售](https://openai.com/contact-sales/)了解资格与申请流程。

在 GPT-Live-1 之上构建语音工作流的另一种方式是 [OpenAI Presence](https://openai.com/index/introducing-openai-presence/)，它使用该模型驱动实时语音交互。Presence 帮助企业部署可信的 AI 智能体，回答问题、解决议题、使用公司系统、执行获批操作，并在需要时上报给人工。请联系你的 OpenAI 客户总监了解更多。
