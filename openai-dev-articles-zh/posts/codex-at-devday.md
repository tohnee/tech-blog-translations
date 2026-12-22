---
title: "Codex 如何撑起 OpenAI DevDay 2025"
title_en: "How Codex ran OpenAI DevDay 2025"
date: 2025-10-10
source: https://developers.openai.com/blog/codex-at-devday/
crawled: 2026-12-22
translated: 2026-12-22
---

# Codex 如何撑起 OpenAI DevDay 2025

> 原文：[How Codex ran OpenAI DevDay 2025](https://developers.openai.com/blog/codex-at-devday/) · OpenAI 开发者博客

本周，我们在旧金山办完了第三届、也是规模最大的一届 OpenAI DevDay。这场活动是全公司许多人辛勤工作的成果。但随着 DevDay 临近，有一句话在讨论中反复出现：「没有 [Codex](https://developers.openai.com/codex)，这件事我根本做不完。」

今年是第一个有 Codex 参与的 DevDay。我们构建的一切都用到了它：从舞台演示（甚至包括那些与 Codex 无关的演示），到社区大厅里的街机，再到产品本身，Codex 都是打造 DevDay 2025 的关键一环。

下面简要带你看几段幕后故事，看看 Codex 如何帮我们节省时间、解决问题、多线并行、排定优先级、理顺组织工作。

## 控制摄像机与打造场馆灯光 MCP

先从最显眼的项目说起：Romain Huet 的主题演讲 Codex 演示。如果你错过了，可以[在这里观看](https://www.youtube.com/live/hS1YqcewH0c?si=gw-CPYc-bZ9f0huh&t=2067)。

正如 Romain 所说，这场演示中除了使用我们的 [Realtime agents 入门应用](https://github.com/openai/openai-agents-js/tree/main/examples/realtime-next)之外，你看到的一切都是由 Codex 构建的。

这个演示最初的想法，是想展示 Realtime 如何控制观众区的摄像机和灯光。但随着 Romain 深入这个项目，他遇到了一个难题：如何以编程方式控制摄像机和灯光。

Codex 找到了用 VISCA 协议（一个诞生于 90 年代早期的协议！）控制网络摄像机的方案，完全独立地实现了这个协议，还顺势构建了一个控制灯光协议的 MCP 服务器。

借助 [Codex CLI](https://developers.openai.com/codex/cli)，Romain 得以并行处理这两个问题，一个下午就让初始版本跑了起来，全程无需碰键盘——省去了原本可能相当漫长的调研和折腾。

## 带来节拍

DevDay 的一大发布是 [Apps SDK](https://developers.openai.com/plugins)，它让你可以直接在 ChatGPT 内部构建丰富的应用体验。对于 Katia Gil Guzman 的「Developer State of the Union（开发者现状）」演讲演示，想法是在 Codex 为 Romain 构建的灯光 MCP 服务器基础上再进一步，做一个丰富的节拍垫（beat pad）界面。

这意味着既要构建一个美观的界面，又要保证功能真正可用，包括处理与灯光 MCP 服务器的连接来控制灯光，并让它能够演奏不同的乐器。

多亏了 [Codex Cloud](https://developers.openai.com/codex/cloud) 和 best-of-N，Katia 不仅快速做出了可用的应用，还能并行迭代多套不同设计。从更具未来感的现代外观，到更有 OpenAI DevDay 品牌味的 UI，她都尝试了个遍，还试验了各种不同功能，而且没有浪费时间和精力。

## 多线并行的游戏设计

如果你在 DevDay 的走廊里逛过，可能见过 ArcadeGPT：两台街机，让用户用 GPT-5 混搭一批现有电子游戏，定制属于自己的游戏。

Kevin Whinnery 在搭建基础框架时，需要一批供 GPT-5 混搭的初始游戏——而且要得很急。为了快速创建和迭代，他同时开了七个（！！）终端，每个终端里跑着一个 Codex CLI 实例，各自实现一款单文件 Phaser 游戏。

得益于 Codex CLI，他可以异步迭代每一款游戏，同时测试所有游戏，为到场观众提供了大量可供游玩和混搭的作品。

## 重建演示应用

就我个人而言，DevDay 筹备期间的几乎所有任务我都用了 Codex。很难一一列举每一个让我感激 Codex 的瞬间，但有一个格外突出。

我当时在为我的 [Open Models 演讲](https://www.youtube.com/watch?v=1HL2YHRj270)准备微调演示，整个 demo 都是用 Streamlit 写的。但那个 Streamlit 应用显得很绕，观众难以理解，还有一些不太好修的行为 bug。我截了几张图，用 v0 快速做了个初始设计，然后下载了 mock [Next.js](https://nextjs.org) 应用，让 Codex IDE 扩展开工。

我让它把我的 Streamlit 应用改造成一个完成同样工作的 FastAPI 服务器，并连接到我的 [Next.js](https://nextjs.org) 前端。任务派出去之后，我去吃了顿午饭，回来就得到了一个完整实现且能正常运行的应用。随后我让 Codex 继续处理更多任务，创建了若干额外页面，帮我把演示讲得更清楚。

没有 Codex，这个演示绝对赶不上上线时间。

## 让它成真

Erika Kettleson 用 Codex IDE 扩展把一整个展位演示变成了现实，省下了大量时间。她先画了一张草图喂给 Codex 生成初始 UI，还让 Codex 编写 evals，帮助在权衡速度与质量的同时挑选最适合生成 SVG 的模型。Codex 帮 Erika 评估了演示采用单智能体还是多智能体架构的利弊，然后把整个代码库重构为单智能体架构。

在全部构建完成之后，Codex 还绘制了详细的 Mermaid 图，Erika 在展位上用它们向人们讲解这个应用是如何工作的。

## 大规模评审

[AgentKit 发布](https://openai.com/index/introducing-agentkit/)的一部分，是我们面向 [Python](https://pypi.org/project/openai-guardrails/) 和 [TypeScript](https://www.npmjs.com/package/@openai/guardrails) 的新 Guardrails SDK。这些 SDK 设计为与我们的 [Python](https://openai.github.io/openai-agents-python) 和 [TypeScript](https://openai.github.io/openai-agents-js) Agents SDK 以及 Agent Builder 协同工作。为了确保开发者在使用这些 SDK 时有良好的体验，Kazuhiro（Kaz）Sera 加入项目，帮团队把它送过终点线。

他用 Codex 快速摸清了两个 SDK 的代码库，找出他和 Codex 共同发现的一些 bug 的根因，用 Codex CLI 和 IDE 扩展修复它们，并借助 Codex 代码评审找出遗留的 bug。

多亏了 Codex，他完成了这一切，帮团队把 SDK 顺利发布，同时还用同样的工具打磨了我们在同一天发布的 [ChatKit](https://platform.openai.com/docs/guides/chatkit) 示例应用。

## 同时处理多个项目

临近 DevDay，我们很多人都在同时推进越来越多的项目。Codex 让我们可以跨本地和云端任务分派工作，用 IDE 扩展和 CLI 一次处理好几件事。

你经常能看到我们同时跑 3-4 个完全独立的任务。举个例子，我自己就曾让 Codex 同时：为 [gpt-oss 服务器](https://github.com/openai/gpt-oss)构建 Jupyter notebook 支持、重构并修复我智能体演示里的一些 bug、整理部分 Codex 文档、调试我的微调运行。

为了在我们这一侧快速切换上下文，我们不会花很多时间精心打磨提示词——而是用短句把问题描述给 Codex，把任务派出去，立刻切换到下一件事，晚些时候再回来看 Codex 的状态。就连很快要离开工位，也养成了「起身前再派一个 Codex 任务」的习惯。

## 理顺组织工作

为开发者发布多个新产品，意味着大量新文档在早期分散写在各处：有的在 GitHub 仓库里，有的在 Google Docs，有的在 Notion。这些文档往往被反复修改到最后一刻。这次发布也不例外。

多亏了 Codex Cloud，团队把这些零散的文档交给 Codex，附上一段关于如何拆分并组织进我们文档体系的粗略说明，剩下的交给 Codex 处理。Codex 拆分了文件，把它们转换成 MDX 文件，搭好了必要的导航结构，还开了一个 PR，借助 deploy preview 供各团队评审和迭代。

如果没有 Codex，这些工作在 DevDay 前通常要花上好几个小时（甚至好几天）。

## 处理支线任务

最后，我们都经历过这种时刻——你正在做最重要的任务，却突然想起一件一直计划要做、却总被打断的事。

DevDay 前夜也不例外。彩排间隙，我们都在为大赛日做最后的准备。Katia 正准备上台排练她的演示，突然意识到自己计划更新的 404 页面还没有发布。

她迅速在 Codex Web 上开了个新标签页，派了个任务让 Codex 实现新的 [developers.openai.com/404](https://developers.openai.com/404)，同时用 best-of-n 功能让 Codex 同时生成两版方案。

五分钟后 Katia 上台前，她已经借助 Codex 里的预览截图审阅了两个方案，用 IDE 扩展快速打开页面做了几处修改，然后发布了重新设计的 404 页面。

## 冰山一角

关于 Codex 如何帮我们打造 DevDay，我们大概能聊上好几个小时，更别提它如何帮助我们每个人的日常工作了——但这只是我们在 OpenAI 内部使用 Codex 的一个缩影。

如果你想进一步了解我们如何使用 Codex 以及一些最佳实践，可以[观看我们关于 Codex 的 DevDay 演讲](https://www.youtube.com/watch?v=Gr41tYOzE20)，或者[查阅我们的文档](https://developers.openai.com/codex)。
