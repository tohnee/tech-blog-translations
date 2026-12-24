---
title: "GPT-6.3 Astra"
title_en: "GPT-6.3 Astra"
date: 2026-12-11
source: https://openai.com/index/introducing-gpt-6-3-astra/
crawled: 2026-12-22
translated: 2026-12-24
---

# GPT-6.3 Astra

> 原文：[GPT-6.3 Astra](https://openai.com/index/introducing-gpt-6-3-astra/) · OpenAI 博客

我们推出 GPT-6.3 Astra——我们面向你最艰难工作的新旗舰模型。它更聪明、更快速，也是更好的协作者。

GPT-6.3 Astra 在编程、视觉设计和专业工作上树立了新的前沿。这些进步叠加在一起，解锁了前所未有的端到端构建能力。在 Terminal-Bench 4.1 上，GPT-6.3 Astra 的得分高于 Gemini 4 Neon 和 Claude Fable 5.2 两款模型，每任务成本仅为 Fable 的十分之一。

| 基准测试 | GPT-6.3 Astra | Claude Opus 5.5 | Claude Fable 5.2 | Gemini 4 Neon |
|---|---|---|---|---|
| Vals Index v2.3<br>*专业工作* | **71.7%**<br>***$15.94*** | 68.6%<br>*$24.93* | 70.4%<br>*$17.93* | 69.8%<br>*$7.36* |
| AA Intelligence Index v5.0.2<br>*通用能力* | 64.0<br>*$6.13* | 59.1<br>*$10.04* | **64.8**<br>***$26.54*** | 61.5<br>*$6.44* |
| Terminal-Bench 4.1<br>*智能体编程* | **67.3%**<br>***$4.40*** | 65.8%<br>*$14.30* | 65.8%<br>*$49.98* | 61.2%<br>*$5.82* |
| FrontierCode-AA 2.0<br>*智能体编程* | 48.4%<br>*$7.78* | 46.9%<br>*$13.46* | **48.8%**<br>***$43.37*** | 44.4%<br>*$8.65* |
| Vals Code Migration v1.1<br>*智能体编程* | **89.6%**<br>***$46.77*** | 80.5%<br>*$72.30* | 85.8%<br>*$68.68* | 75.8%<br>*$18.09* |
| Terminal-Bench-Science 0.1<br>*科学研究* | **78.9%**<br>***$10.28*** | 63.3%<br>*$23.21* | 74.6%<br>*—* | 70.5%<br>*—* |
| Harvey Legal Agent Benchmark-AA v1.1<br>*多步骤法律任务* | **17.5%**<br>***$13.22*** | 4.2%<br>*$17.93* | 7.2%<br>*$39.84* | 5.8%<br>*$7.57* |
| Julius DeepFinance<br>*交易分析* | **64.7%**<br>***$5.99*** | 54.8%<br>*$8.63* | 62.0%<br>*$37.77* | — |
| Data Science（内部）<br>*商业数据分析* | **51.0%**<br>***$13.83*** | 38.9%<br>*$15.74* | 43.5%<br>*$42.31* | 45.7%<br>*$5.24* |

在中等投入（medium effort）下——这是人们日常工作中更常用的设置——GPT-6.3 Astra 在各项关键基准上同时取得了最高得分和最低的每任务成本。

针对 ChatGPT Plus、Pro 和 Business 用户，我们将 GPT-6.3 Astra 的用量相较 GPT-6.2 Astra 提升了 3 倍，让我们的前沿模型触达更多人、覆盖他们更多的工作。在 API 中，我们将标准模式和快速模式的供给速度都提升了 25%，使 GPT-6.3 Astra 成为我们迄今最快的前沿模型。

GPT-6.3 Astra 也是更好的协作者——它沟通清晰、有效利用你的上下文，也更懂你的意图。早期测试者尤其欣赏它平易近人的感觉，哪怕是在琢磨复杂想法时。

而且 Astra 首次能够直接感知动作和声音。这让它理解语音、音频与动作如何彼此契合，捕捉转录文本或单帧画面会遗漏的细节。

## 软件与硬件工程

内部设计师和早期测试者发现，GPT-6.3 Astra 的前端设计在风格上更有创意、响应也更好。在 855 个网站提示词上，评审者在将近五分之四的对比中更偏好 GPT-6.3 Astra 构建的网站，而非 GPT-6.2 Astra 构建的网站。

GPT-6.3 Astra 更擅长从一个团队构建和测试类似功能的历史中学习，并遵循项目的约定。它也更善于判断何时需要开发者介入。如果某个测试跑不起来，Astra 更可能自己排查并解决问题。

GPT-6.3 Astra 在 Vals AI [Code Migration](https://www.vals.ai/benchmarks/code-migration-v1-1) 基准上创下 89.6% 的新高，该基准衡量模型能否把程序改写为另一种语言而不改变其行为。一位早期测试者只用一条提示词，就让 Astra 构建了一个把游戏带到 Apple 设备上的工具。它能把着色器（shader）——水面倒影等视觉特效背后的代码——从 DirectX 和 Vulkan 翻译到 Metal，即 Apple 的图形 API。

—— Alex Starr，AMD 应用 AI Corporate Fellow

—— Matt Lee，Datadog 高级资深工程师

### 物理工程

GPT-6.3 Astra 为跨机械工程、电气工程和仿真的专业工程能力树立了新标准。Astra 能承担更复杂的工程任务，也更善于把它们做到底。3D 视觉理解和工程知识的进步，帮助 Astra 接手耗时的工作，比如把 3D 模型转换为 2D 技术图纸、布置复杂的电路板，以及处理稠密的装配体。它也更擅长贯穿工程项目的多个阶段，包括运行仿真并利用结果改进设计以获得更高的效率与性能，正如我们最近在与 [Mazda](https://openai.com/index/mazda-openai-automotive-design-astra/) 的合作中展示的那样。

## 视觉与音频智能

在此之前，我们的模型依赖工具来分析录音，例如转写语音或从视频中抽取单帧。GPT-6.3 Astra 可以直接把声音当作 token 处理，就像处理文本和图像一样，从而捕捉说话人语调的变化和转录文本可能遗漏的背景声。在视频中，Astra 能察觉在单帧里难以察觉的细微动作，并理解声音与画面上的动作如何对应。

GPT-6.3 Astra 还可以把视频帧编码在一起——一种压缩形式，比逐帧处理使用更少的 token。这让视频分析更快、更便宜。为了捕捉可能遗漏的细节，Astra 还能自行决定何时以更高帧率回看一小时长视频中的几秒钟，或重新聆听一段简短的对话。

*LVBench 测试模型回答关于一小时时长视频问题的能力。*

我们给 GPT-6.3 Astra 一段 AI 生成的网球对打视频，拍摄角度是发球员身后唯一的机位。通过聆听每一次球拍击球、观察球员和球的运动，Astra 在三维空间中重建了球的轨迹，包括展示球过网高度的透视视角，以及显示落点位置的俯视视角。

—— Hannah Elsakr，Adobe GenAI 新业务全球副总裁

—— Agustin Rodríguez，Magnific AI 工具负责人

—— Toktar Akhmetov，Higgsfield 智能体产品负责人

—— David Wardrope，Fin 资深机器学习科学家

—— David Zhao，LiveKit 联合创始人兼 CTO

- Adobe
- Magnific
- Higgsfield
- Fin
- LiveKit

### 用视频创作与沟通

![](https://cdn.openai.com/mdx-assets/53ee3208-92f2-4220-bf6a-045fcc4ed950/aa1b62eb-52d1-49a4-b9d2-b2fff24cc72c.586f05b4.jpg)

GPT-6.3 Astra 是我们迄今最适合加速创意工作的模型，在营销、设计、游戏和娱乐等领域输出质量更高。这个模型在创建和编辑视频与动画方面有显著提升——视觉推理和编程能力的进步帮助它更贴合分镜脚本、创作更自然的动作，并按你的构想去精准修改场景。它能够构建具有连贯故事、节奏和对话的生动世界，让更多人把自己的构想化为现实。

在 OpenAI，我们的产品团队一直在用 6.3 Astra 把想法从一条消息一路带到可用的原型再到带旁白的演示，营销团队则用它让分镜脚本活起来。

## 专业工作

GPT-6.3 Astra 能跨学科解决更困难的问题，并把任务完成得更精致。它更擅长在长项目全程跟踪重要细节，并把文档、图像、视频和 Slack 等应用中的信息联系起来。

GPT-6.3 Astra 更可靠地处理复杂的投资银行和金融建模工作。在识别驱动公司业绩的因素、发现财务文档间的细微模式并解释其对投资者的含义方面，它表现出更强的判断力。

它还将为 [Astra for Law](https://openai.com/index/astra-law-6-2/) 提供动力——该产品为模型配备专门的指令和搜索工具，帮助法律专业人士检索相关判例法、起草书状并开展法律研究。

—— Anton Biryukov，应用 AI 总监

—— Daniel Vogel，Epic Games 首席运营官

—— Dan Shipper，Every 联合创始人兼 CEO

—— Adithya Ramanathan，Hebbia 应用 AI 负责人

- Ramp
- Epic Games
- Every
- Hebbia

## 持久模式

随 GPT-6.3 Astra 一起，我们在 Codex 和 Responses API 中推出持久模式（persistent mode）。持久模式让 Astra 在单个请求上投入的时间超过其通常的投入，即便在最大投入（max effort）之下也是如此。它可以独立工作数小时，有时超过一天——质疑自己的假设，并把每次尝试学到的东西用于改进下一次。

对于一个动画，Astra 可以构建一个自定义渲染器并反复打磨光照，直到完美。对于一个游戏，它可以模拟数千次通关，找出并解决难度骤升的问题。

在我们内部两项最难评测上，额外时间的好处清晰可见。每个问题最多给 24 小时的情况下，持久模式中的 GPT-6.3 Astra 在一组当初提出时尚未解决的数学研究难题上取得 78.5% 的成绩，高于最大投入下的 67.3%。在我们测试为定制 AI 硬件编写正确、高性能算子能力的 KernelGen 1P 基准上，它取得 76.5%，高于最大投入下的 60.8%。

## 安全与对齐

我们扩展了安全评测并更新了安全防护，以部署 GPT-6.3 Astra 及其新能力。

由于 GPT-6.3 Astra 能够原生理解音频和视频，我们调整了对这些输入的评估和防护方式。我们的安全检查会审查音视频上传的转录文本，并针对生物和网络方面的特定风险审查选定的视频帧。

在我们的 [Preparedness 框架](https://openai.com/index/updating-our-preparedness-framework/)下，GPT-6.3 Astra 达到与 GPT-6.2 Astra 相同的阈值：网络安全为 Critical（关键），生物与化学能力以及 AI 自我改进均为 High（高）。

GPT-6.3 Astra 在我们大多数对齐评测上的表现与 GPT-6.2 Astra 相当。我们训练 GPT-6.3 Astra 变得更有帮助、更善于克服障碍。在测试中，当允许采用替代路径时，它完成了更多任务。不过在某些评测中，它也更可能在警告之后继续行动，或做出超出用户要求的事情。这些退步主要出现在严重程度较低的行为上。

我们还改进了 GPT-6.3 Astra 区分被禁止请求与允许请求的能力。在具有挑战性的提示词评测中，它在不必要拒绝方面的比率更低，同时以与 GPT-6.2 Astra 相近的比率安全地处理被禁止内容的请求。

对于网络安全类请求，我们的安全防护仍可能比我们预期的更频繁地拦截正当工作。我们将继续校准这些防护，把不必要的干扰降到最低。在我们准备把能力更强的模型带给安全社区中更多人的同时，个人安全研究者可以[申请加入 GPT-6 Astra 的 Daybreak Blue alpha](https://docs.google.com/forms/d/e/1FAIpQLSdQu8mNYXDpUW_0kRS6JBWBPMWfUjjxi6xLi8AkFPObLupkpg/viewform)。

更多信息请见我们的[系统卡片](https://deploymentsafety.openai.com/gpt-6-3-astra)。

## 定价与可用性

GPT-6.3 Astra 从今天起在 ChatGPT 和 Codex 中向所有 Plus、Pro、Business、Edu 和 Enterprise 用户推出，同时通过 API 以 `gpt-6.3-astra` 提供。API 中每百万 token 的价格与 GPT-6.2 Astra 保持不变（输入 $8、缓存输入 $0.40、输出 $40，均按每百万 token 计）。

我们正随 GPT-6.3 Astra 在 ChatGPT 和 Codex 中推出音频和视频理解。要开始使用，只需丢入一段视频或音频录音，向 Astra 提一个关于它的问题。开发者也可以通过 Responses API 和 Agents API 使用音频和视频理解能力。

你可以在 Codex 设置中启用持久模式。
