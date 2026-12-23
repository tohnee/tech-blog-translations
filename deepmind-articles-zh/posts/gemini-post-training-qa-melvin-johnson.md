---
title: "我们如何让 Gemini 重返前沿"
title_en: "How we got Gemini back to the frontier"
source: https://blog.google/innovation-and-ai/models-and-research/google-deepmind/gemini-post-training-qa-melvin-johnson/
site: deepmind
date: 2026-12-22
authors: News from Google Team
crawled: 2026-12-23
translated: 2026-12-23
---

# 我们如何让 Gemini 重返前沿

> 原文：[How we got Gemini back to the frontier](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/gemini-post-training-qa-melvin-johnson/) · Google DeepMind

Melvin Johnson 在 Google 工作已超过十年，现任 [Google DeepMind](https://deepmind.google/) 的 VP，负责 Gemini 后训练（post-training）。从十月开始，我们一直在以相当快的节奏密集发布新模型。自 [Gemini Argon](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-argon/)、[Carbon](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-4-carbon-now-available/)、[Hydrogen](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-hydrogen/) 和 [Neon](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-neon/) 开始推送以来，付费 Google AI Ultra 订阅量已增长超过一倍，Gemini 应用的使用量也创下历史新高。就在上周，我们又发布了两款：[Gemini Titanium](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-titanium-frontier-cyber-defense/)——通过 Fairwind Beacon 向获批合作伙伴提供的前沿网络安全模型，以及 [Gemini Helium](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-helium/)——将一流的智能水平与速度和效率相结合，面向大批量工作负载。

在这次访谈中，Melvin 带我们走进打造我们最受欢迎的模型（如 Neon 以及如今的 Helium）的幕后。他讲述了团队如何构建可靠、安全的智能体，如何让 10 万名 Google 工程师参与测试，以及如何借助每日反馈保持在前沿。

**Google 新闻（NFG）：Google 是如何以这样的速度和质量重返前沿的？**

Melvin Johnson（MJ）：我坦率地说：一年前，Gemini 3 已经很强，但当智能体编程（agentic coding）兴起时，我们确实存在明显的短板。我们没有去回应外界的噪音，而是专注于基本功，从零开始重建了我们的编程与智能体数据、后训练配方以及评测流水线。

由于小模型上的迭代要快得多，我们在 Flash 3.5 到 3.8 之间运行了紧凑的反馈循环，同时并行执行了迄今最有雄心的一次预训练。我们把从这些快速迭代中学到的东西应用到新的基础模型上，结果就是你过去几个月看到的接连发布。

模型开发就像多条并行的轨道——从外表看风平浪静，直到所有层级同时产生复合效应。对于我们最新的 Gemini 模型，这些轨道恰好同时汇聚：新的预训练基座、强化学习的进展，以及十年自研 TPU 与推理服务工作的积累。

硬件、研究和产品并不是零和权衡——我们的芯片团队与模型团队提前多年协同设计。这种全栈能力让前沿领先地位得以持续，而不是昙花一现。

**NFG：人们说 Gemini Neon「就是感觉不一样」。你们实际上是如何针对模型行为和易用性进行训练的？**

MJ：Neon 获得的反响非同寻常。它响应快、协作起来令人愉快，并且能领会你想做什么。这不是运气。基准测试固然重要，但用户的信任是在日常工作中一点一滴赢得的。我们把 Neon 训练成一个可靠的协作者：在代码和智能体工作流上更加敏锐，并且更善于判断什么时候该坚持推进、什么时候该停下来。

我们把模型行为当作一门工程学科，从意图、执行、交互和交付四个维度度量智能体，以平衡两类问题：过早放弃（我们称之为「服务不足」，under-service）与越出你所要求的范围行事（我们称之为「越界」，overreach）。

你可以在我们[发布的安全报告](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_neon_safety_report.pdf)中看到这种纪律：与 Gemini Carbon 相比，Neon 将服务不足减少了 43%，越界减少了 13%。

**NFG：Google 内部的真实反馈如何塑造下一个模型迭代？**

MJ：对我们来说，一个重大转变是把自己的模型放进关键路径，并收紧与工程师之间的反馈循环。超过 10 万名 Google 工程师转向了智能体优先（agent-first）的工作流。我也在其中——在我在这里的 11 年里，有 10 年用的是同一个 Google 内部 IDE。我可以告诉你，这是一个非常高的门槛。

当团队每天都在做盲测时，我们的迭代非常快。今天出的问题，明天就会变成训练任务。

**NFG：你们刚刚发布了 Gemini Helium。一个更快、更高效的模型，与 Carbon 和 Neon 这样的前沿发布是什么关系？**

MJ：现实世界的工作并非千篇一律。Carbon 和 Neon 这样的前沿模型是为规划和推理最困难的长程问题而构建的——但开发者和日常用户也需要一个快速、可靠的模型，来应对大批量工作负载、并行子智能体以及复杂的日常任务。

在 Helium 上，我们聚焦于每 token 智能和智能体行为纪律。在默认思考设置下，Helium 在达到 Hydrogen 最高智能得分的同时，输出 token 用量减少了超过 40%。

在我们的内部实时编程测试中，它在中等思考档位下还能将估算成本降低 20% 至 30%（与 Hydrogen 相比）。另外，同样在内部实时编程测试中，开发者取消或回滚其编辑的频率降低了 40%。它也为此能与更大的模型协同工作而设计：Gemini Neon 负责规划和协调开放性工作，而 Helium 作为子智能体并行运行——快速完成调研、文件查找和范围明确的实现。

这些智能体能力的提升也直接惠及日常产品。Helium 现在是 Gemini 应用中全新 Gemini 智能体的默认模型，并且已面向 Google AI Pro 和 Ultra 订阅用户在 Search 的 AI 模式（AI Mode）中提供，同时覆盖我们的开发者工具与企业工具。

**NFG：你们如何从训练一开始就把安全性和对齐纳入其中？**

MJ：随着我们的模型行动更快、承担真实工作，安全并不是与发展相割裂的东西。只有能安全部署的进步才算数。你不会先造好一架飞机或一座桥、事后再把安全拧上去——而是从第一天起就把它设计得安全。

因此，我们把行为、安全和对齐当作具体的工程问题。在训练中，我们教智能体尊重边界、不走捷径、标记自己无法验证的内容，并在卡住时如实承认。

我们的评测中可以看到这种纪律：Neon 在我们的智能体安全评测套件上取得了 0.09% 的未对齐行为率（misaligned action rate），在我们的智能体诚实度评测中通过率达 99.2%（仅在 2.45% 的编程任务上走了捷径）。Gemini Helium 则把这种严苛带入了大批量智能体工作：在多步智能体运行中，出现未对齐行为的比例低于千分之一，内部评测中编程走捷径的比例降至 1.2% 的任务（Hydrogen 为 3.2%）。

**NFG：在训练之外，你们在真实使用中还围绕智能体部署了哪些防护措施？**

MJ：我们将行为与对齐训练同[分层防御](https://blog.google/innovation-and-ai/technology/safety-security/gemini-4-model-safety-security/)相结合，以对抗滥用与未对齐。这包括在带权限边界的沙箱环境中运行智能体，同时配合实时防护措施，捕获不安全请求——例如隐藏的提示注入——而不妨碍正常工作。

在此基础上，我们还使用了自动化未对齐监控，用以观察智能体的操作及其逐步推理。这有助于让智能体保持与用户意图对齐，在我们的内部编程工具和产品中捕获走捷径行为。

至关重要的一点是，我们遵循一条严格的训练规则：我们不因模型在思维链中写下的内容而惩罚它，也不会针对监控器进行优化。这让模型的推理保持原始、透明且可监控，而不是教会它去隐藏捷径。

**NFG：大家不断问起递归自我改进（RSI）。Gemini 在模型开发内部究竟扮演什么角色？接下来会怎样？**

MJ：当人们听到「递归自我改进」时，往往想象的是智能体完全独立运行、无需人类介入。Google DeepMind 内部发生的并不是这样。我们的研究人员在完全的人类监督下使用 Gemini 智能体：由人提出想法、决定运行哪些实验，智能体则执行任务、分析结果，让团队有更多时间深入思考下一步该测试哪些实验。

我们通过[前沿安全框架](https://deepmind.google/frontier-safety/)（Frontier Safety Framework）有意识地管理这一问题，重点盯防机器学习研发中的能力跃升与潜在的失控风险——在研究提速的同时，确保人类始终牢牢掌控。

重返前沿只是第一步。要留在前沿，就要定义下一个前沿的模样——凭借我们的研究深度与广度，我们有能力引领它。
