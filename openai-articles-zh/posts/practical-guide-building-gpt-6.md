---
title: "GPT-6 系列模型选用指南"
title_en: "A model guide for the GPT‑6 family"
date: 2026-10-02
source: https://openai.com/index/practical-guide-building-gpt-6/
crawled: 2026-12-22
translated: 2026-12-24
---

# GPT-6 系列模型选用指南

> 原文：[A model guide for the GPT‑6 family](https://openai.com/index/practical-guide-building-gpt-6/) · OpenAI 博客

GPT-6 是[我们迄今最先进的模型套件](https://openai.com/index/introducing-gpt-6-1-sol/)，为不同种类的工作提供多种模型选择。

无论你是在把一个想法变成可运行的原型、构建并测试一个功能，还是在代码仓库、数据库和外部 API 之间编排多步骤工作流，本指南都会讲解如何选择 GPT-6 模型、给它有效的指令、管理长时间运行的工作，以及为生产环境做好准备。

| 模型 | 说明 | 输入 | 输出 | 缓存输入 |
|---|---|---|---|---|
| GPT-6 Astra | 我们最智能的模型，带来最佳结果。 | $10.00 | $50.00 | $1.00 |
| GPT-6.1 Sol | 接近 Astra 的智能，价格只有五分之一。 | $2.00 | $10.00 | $0.10 |
| GPT-6 Luna | 快速高效，适合大规模的日常工作。 | $0.10 | $0.50 | $0.01 |

## TL;DR

- **在生产中高效运行。** 使用[缓存](https://developers.openai.com/api/docs/guides/prompt-caching)和[上下文压缩（compaction）](https://developers.openai.com/api/docs/guides/compaction)来管理上下文和成本。度量任务成功率和延迟，并为监控与数据管控做好规划。
- **为工作负载匹配合适的模型。** 通过选择适合任务的模型、[推理投入力度（reasoning effort）](https://developers.openai.com/api/docs/guides/reasoning)和速度，在能力、成本和延迟之间取得平衡。
- **调整你的提示词和技能。** 让提示词、技能（skills）和仓库指令在以下方面保持一致：模型应交付什么、它可以独立完成什么、以及怎样才算完成。
- **让长时间运行的工作保持在正轨上。** 使用[引导（steering）](https://developers.openai.com/api/docs/guides/steering)、[异步工具](https://developers.openai.com/api/docs/guides/async-tool-calling)和[委派](https://developers.openai.com/api/docs/guides/responses-multi-agent#overview)来处理更新和独立工作。为模型何时应请求人工输入设定清晰边界。

## 1. 在生产中高效运行

### 为生产环境准备你的工作流

部署之前，有几项检查和最佳实践需要先落实。

- 把效率放在心上。任务不需要的上下文要[裁剪掉](https://developers.openai.com/api/docs/guides/cost-optimization#cost-and-latency)，需要的证据要保留。在应用支持的地方，[把独立任务一起运行](https://developers.openai.com/api/docs/guides/latency-optimization#parallelize)，避免一个慢步骤拖住无关的工作。
- 对重复性的工作，通过[提示缓存](https://developers.openai.com/api/docs/guides/prompt-caching)复用共享上下文。视模型而定，缓存输入 token 的成本最多可比未缓存输入[低 95%](https://developers.openai.com/api/docs/guides/prompt-caching#why-prompt-caching-matters)。把稳定的指令和参考材料放在会变化的任务细节之前，并保持工具定义一致。[缓存仪表盘](https://platform.openai.com/usage?usage_section=prompt-caching)和[诊断指南](https://developers.openai.com/api/docs/guides/prompt-caching/diagnostics)能帮你看出复用在哪些环节失效。估算完整工作流的成本时，要把缓存写入以及任何长上下文费率算进去。
- 对较长的对话，[上下文压缩](https://developers.openai.com/api/docs/guides/compaction)能在保留继续所需状态的同时缩减上下文规模。
- 决定你将如何[监控模型行为](https://developers.openai.com/api/docs/guides/safety-checks/misalignment-monitoring)，并查看适用于你应用的[数据管控](https://developers.openai.com/api/docs/guides/your-data)。
- 部署前先测试：运行有代表性的任务，度量任务成功率、延迟和每个成功任务的成本。可参考我们的 [API 部署检查清单](https://developers.openai.com/api/docs/guides/deployment-checklist#choose-a-model-for-the-workload)。

### 为工作负载匹配合适的模型

把模型选择和推理级别视为「智能/价格」之间的权衡。

- **模型：**[GPT-6 Astra](https://developers.openai.com/api/docs/models/gpt-6-astra) 用于最困难、需要最高智能的推理工作；[GPT-6.1 Sol](https://developers.openai.com/api/docs/models/gpt-6.1-sol) 用于复杂编程、研究和计算机使用（computer use）；[GPT-6 Luna](https://developers.openai.com/api/docs/models/gpt-6-luna) 用于大规模的聚焦任务，以及目标明确的日常重复工作，例如提取发票字段、分类请求或生成结构化摘要。

在评估最适合任务的模型时，请[比较各模型的定价](https://developers.openai.com/api/docs/models/compare)。

- **推理级别：** 在 API 中，选择模型在任务上投入多少精力。
  - Low：日常任务，例如提取事实或做小的修改。
  - Medium：需要判断力的工作，例如规划一个功能或比较多个方案。
  - High：困难调试、更深入的分析或细致审查。
  - Extra high / Max：当 High 不够用时，在支持的场合进行测试，且只在提升足以抵偿额外的时间和成本时才保留。

在 API 中，你可以[在对话中途更改推理投入力度](https://developers.openai.com/api/docs/guides/reasoning#change-reasoning-mid-conversation)而不破坏缓存。

在 Codex 中，先用该模型的默认推理级别，然后对较简单的任务调低，或对更深入的分析调高。

- **速度：** 在 API 中，当响应时间很重要时（例如聊天应用或编程工具），使用 [Fast 模式](https://developers.openai.com/api/docs/guides/fast-mode)。相比标准处理，它以更高的每 token 成本提供更快、更一致的响应时间。在 Codex 和 API 中，当更快的响应值得这份溢价时（例如快速编程迭代），使用 [Ultrafast](https://developers.openai.com/api/docs/guides/ultrafast-mode)。它独立于推理投入力度加速 token 生成。[目前可用于 GPT-6 Astra](https://x.com/OpenAIDevs/status/2104996045482778973)。

![Paul Solt 讲述使用 Ultrafast 和实时引导构建应用并修复 iPad 兼容性问题。](https://images.ctfassets.net/kftzwdyauwt9/6nQdXeHQXmiZChoipK4uRH/36e1a5934003392045ae4cdfa58d5957/paul-solt-tweet-textured-light.png?w=3840&q=90&fm=webp)

## 2. 调整你的提示词和技能

### 给模型一个清晰的任务

[*「模型理解细微差别和歧义的能力已经大幅提升，因此过去有帮助的过度具体的指导，现在反而可能妨碍结果。」*](https://x.com/pvncher/status/2095991462416490862)

—— Eric Provencher，OpenAI 开发者体验团队

从一个清晰的任务开始：你想要的结果、面向谁、相关上下文和约束，以及怎样才算完成。然后检视以下四个方面（总结自[*《重新思考 GPT-6 Astra 的技能与提示词》*](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra#better-skills)），深入了解如何更新你的指令：

- **创建更好的技能：** 描述保持简短，并明确说明每项技能应在何时运行；只在需要时加载支撑细节；把僵硬的固定套路替换为适合你团队所用模型的指导。
- **更新你的 AGENTS.md：** 说明哪些文档和测试在何时相关，并明确授权安全的常规工作流，例如用一次性数据运行本地测试且不访问生产环境。
- **设定决策边界：** 说明哪些操作可以独立进行、哪些需要审批，用清晰的边界取代「凡事都问」的一刀切规则。
- **对贯彻到底给出明确规定：** 定义「完成」包含什么——实现改动、运行它、检查结果、修复失败——并指出哪些决策需要你审查。

更多指导请见[推理最佳实践](https://developers.openai.com/api/docs/guides/reasoning-best-practices#how-to-prompt-reasoning-models-effectively)。

### 定义你需要的输出

无论你是在 Codex 中工作还是用 API 构建，都要说明模型可以做哪些决定、何时应请求输入，以及有用的回答是什么样子。

给模型足够的指引，让工作持续推进，又不必去猜那些重要的决定。[告诉它哪些选择可以自己做、什么时候要问你](https://developers.openai.com/api/docs/guides/latest-model#initiative-and-follow-through)：例如，它可以自行决定摘要如何组织，但在改变项目范围之前应先与你确认。[描述有用的回答是什么样子](https://developers.openai.com/api/docs/guides/latest-model#personality-and-writing-style)：例如使用平实语言、技术细节贴合受众，以及一份简短的交接说明，涵盖改了什么、检查了什么、还有哪些需要关注。

## 3. 优化长时间运行的任务

### 让复杂工作持续推进

有了 GPT-6 系列模型，你现在可以承担跨越数小时或数天的任务。使用以下功能更好地管理长时间运行任务中的智能体。

#### API

在 API 中，使用引导、异步工具和并行工作来让长时间运行的任务保持推进。

- **在运行期间更新指令：**[中途引导](https://developers.openai.com/api/docs/guides/steering#send-a-steering-message)让你可以在模型工作的同时，通过 [Responses WebSocket API](https://developers.openai.com/api/docs/guides/websocket-mode) 发送纠正。更新会排队；它们不会取消正在运行的工具，也不会撤销已完成的操作。
- **工具运行期间继续工作：**[异步工具调用](https://developers.openai.com/api/docs/guides/async-tool-calling#how-async-tools-work)让你的应用运行较慢的任务（例如测试）时，模型可以继续独立工作。你的应用在结果就绪后返回它。在开始依赖该结果的工作之前，请先等待它。
- **委派独立子任务：**GPT-6.1 Sol 支持 [Responses API 中的多智能体工作流](https://developers.openai.com/api/docs/guides/responses-multi-agent#overview)。它可以把独立工作分配给子智能体（例如调查代码库的不同部分），并把它们的发现合并成最终回复。Multi-agent 目前处于 beta 阶段。

#### Codex

长时间运行的任务可能暴露出你在初始提示词中未必预料到的决策点。利用澄清和引导让工作保持在正确方向上。

- **随工作推进回答问题：**有了 GPT-6 Astra，Codex 可以[在工作过程中请求澄清](https://developers.openai.com/api/docs/guides/latest-model#initiative-and-follow-through)。解决影响下一步的问题，并指明在你决定期间哪些独立工作可以继续。如果你要离开一段时间，告诉 Codex 哪些任务可以继续、何时应暂停等待你的答复。
- **需求变化时重定向工作：**用新信息[引导当前任务](https://developers.openai.com/blog/mastering-codex-remote-for-engineering#2-learn-the-difference-between-queue-and-steer)，说明哪些应改变、哪些应保持不变。这有助于避免在已不再满足需求的方向上继续投入时间。

![Peter Steinberger 讲述使用 Astra 完成一次向异步 worker 的长期重构。](https://images.ctfassets.net/kftzwdyauwt9/2OX0vajCJwQiYaxHP7gP6k/98f40c01020b65b1c6f999fd21616d8c/peter-steinberger-tweet-textured-light.png?w=3840&q=90&fm=webp)

### 利用计算机使用完成更多工作

[**计算机使用（computer use）**](https://developers.openai.com/api/docs/guides/tools-computer-use)让 GPT-6 Astra、GPT-6.1 Sol 和 GPT-6 Luna 直接与网站和桌面应用交互，甚至是那些没有 API 的应用。例如，你可以让模型调查一个 bug、修复代码，然后在浏览器中打开你的产品，验证修复是否生效。

为每个步骤选择最简单可靠的方式：

- API 或已连接的工具能直接完成时，就使用它。
- 当模型需要替你读屏幕、点按钮或填写表单时，使用计算机使用。

如果你打算在自己的应用中集成计算机使用，请给模型一个能运行代码来控制浏览器或桌面的工具。[Playwright 可用于控制浏览器](https://developers.openai.com/api/docs/guides/tools-computer-use#code-execution-harness-examples)；PyAutoGUI 适用于桌面应用。

![Higgsfield AI 演示 GPT-6.1 Sol 在 ChatGPT 中多任务并行与计算机使用。](https://images.ctfassets.net/kftzwdyauwt9/4hpVcAhs91d4pc8IFCucvF/e22b669e9d4de0ff54464d997d39d0d7/higgsfield-tweet-textured-light.png?w=3840&q=90&fm=webp)

### 从测试到生产：团队如何用 GPT-6 Astra 构建
