---
title: "Playco 用 GPT-6 Astra 做游戏原型，手工修复减少 50%"
title_en: "Playco cut manual fixes 50% prototyping games with GPT‑6 Astra"
date: 2026-09-03
source: https://openai.com/index/playco-game-prototyping-with-astra/
crawled: 2026-12-22
translated: 2026-12-24
---

# Playco 用 GPT-6 Astra 做游戏原型，手工修复减少 50%

> 原文：[Playco cut manual fixes 50% prototyping games with GPT‑6 Astra](https://openai.com/index/playco-game-prototyping-with-astra/) · OpenAI 博客

Playco 正在使用 GPT-6 Astra 构建 Playbot——一个面向专业游戏开发者的 AI 驱动 IDE。它直接连接 Unity、Godot 等引擎，让 AI 模型能够编辑场景、游玩并测试游戏、验证改动，并在开发者已有的工具中并行工作。

在游戏开发中，模型要做的不仅仅是写代码。它必须能对空间、视觉参考、响应式界面、游戏手感（game feel），以及改动在游戏实际游玩时是否真正有效进行推理。Playbot 让这成为可能：模型可以在引擎中构建、运行测试、发现 bug，并改进自己创建的内容。

> 「GPT-6 Astra 在空间推理、以合理的方式摆放元素方面强了很多。另外，它的视觉能力似乎也有提升。我们还看到了游戏引擎中 UI 响应性的改进。」

## 从一个灰盒构建三个可玩世界

Playco 团队使用 GPT-6 Astra，用简单的基础几何体搭出一个无主题的灰盒（grey box）原型，然后对玩法和创意细节做了几轮迭代。从这个共同基础出发，团队开发出三个带主题的游戏原型。Playco 表示，GPT-6 Astra 一次性产出了全部三个。

大多数原型也一次就能运行。「用 Astra，第一个原型就已经相当扎实了。我们唯一需要做的改动，只是根据自己的玩法偏好来调整，」首席产品工程师 Joao Vieira 说。其中一个赛博朋克版本需要一次性能修复，其余的无需额外迭代就完成了。

## 手工修复减半

用上一个模型时，Playco 的初始灰盒不够完善。反复用提示词让模型去修正最终适得其反，工程师只好亲自介入，手工修复游戏。而用 GPT-6 Astra，Playco 报告手工修复减少了 50%。

团队还看到空间推理、复现参考图、Unity 内响应式 UI 以及游戏手感方面的改进。由于 Playbot 能让模型游玩游戏并验证自己的改动，Playco 表示 Astra 还能更轻松地发现 bug，并找出可以改善玩家体验的地方。

对 Playco 来说，最大的影响是能把更多想法变成开发者可以游玩和比较的东西。用首席产品工程师 Joao Vieira 的话说：「如果你对一个游戏有 10 个想法，你可以把 10 个全都做出来，真正玩一玩、看看它们的手感，而不只是停留在想象。」

## OpenAI ♥ 初创公司
