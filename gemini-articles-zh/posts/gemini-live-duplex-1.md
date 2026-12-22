---
title: "以 Gemini Live 1 和 Gemini Live Duplex 1 推进自然对话的前沿"
title_en: "Pushing the frontier of natural conversations with Gemini Live 1 and Gemini Live Duplex 1"
source: https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-live-duplex-1/
site: gemini
date: 2026-12-16
crawled: 2026-12-22
translated: 2026-12-22
---

# 以 Gemini Live 1 和 Gemini Live Duplex 1 推进自然对话的前沿

> 原文：[Pushing the frontier of natural conversations with Gemini Live 1 and Gemini Live Duplex 1](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-live-duplex-1/) · Google

今天，我们推出 [Gemini Live 1](http://ai.studio/live-1) 和 [Gemini Live Duplex 1](http://ai.studio/live-duplex)，推进自然、实时的音视频对话前沿。

两款模型共享我们 [Gemini 4 Live 模型](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-4-live-gemini-4-live-translate/)的升级基础——声音更温暖、更自然、更具表现力，并具备实时视频与屏幕理解能力。它们还采用了 [Gemini Transcribe 1 发布](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-transcribe-1/)时引入的新命名体系，标志着音频模型新纪元的到来。每款模型各司其职：

- **Gemini Live 1：** 我们的下一代生产级实时对话模型，为全球规模的语音智能体提供支持，覆盖 70 多种语言、2000 多种声音；升级后具备更强的多语言任务完成能力，以及在思考和执行多步工具调用时更流畅的叙述。
- **Gemini Live Duplex 1：** 我们首款能够同时看、听、说的全双工（full-duplex）模型——作为实时协作者打造，会主动倾听、适时插话，并对你展示的内容实时作出反应。主要针对英语优化，同样支持 2000 多种声音。

从今天起，你可以在 [Google AI Studio](http://ai.studio/) 中试用 Gemini Live 1 和 Gemini Live Duplex 1，并通过 [Live Interactions API](https://aistudio.google.com/docs/live-api/live-interactions) 用它们进行构建。Gemini Live 1 今天已在 Gemini 应用的移动端 Gemini Live 中上线。

## 前沿级实时对话模型

在衡量音频对话模型任务完成、推理和人类偏好的 [Artificial Analysis Speech-to-Speech Index](https://artificialanalysis.ai/speech-to-speech#sts-quality-index) 上，Gemini Live Duplex 1 首次上榜即位列总榜第一，Gemini Live 1 升至第三。Gemini Live Duplex 1 还在对话质量与任务完成率的帕累托前沿上创下新标杆，将顶尖的人类偏好与强劲的任务准确率结合在一起。两款模型还双双领跑 Hume 的 [Real World VoiceEQ 总榜](https://www.hume.ai/benchmark?tab=sts)，该榜单衡量模型在困难与对抗条件下保持语音自然度和对话质量的能力。

两款模型现在都支持隐式上下文缓存，缓存输入 token 享受 95% 折扣，有助于降低长多轮语音智能体会话的成本。

![Artificial Analysis Speech-to-Speech Index 评估图表](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-live-duplex-1-gemini-live.height-605.format-webp.webp)

Artificial Analysis Speech-to-Speech Index 衡量音频对话模型的推理、任务完成和用户偏好

![Tau 2.0（英文）与 Arena Elo 帕累托散点图](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-live-duplex-1-gemini-live.height-605.format-webp_D9mrKWu.webp)

Tau 2.0（英文）任务准确率与 Arena Elo 人类偏好对比（右上为优）

![Hume Real World VoiceEQ 评估图表](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-live-duplex-1-gemini-live.height-605.format-webp_TY0l2wN.webp)

Hume Real World VoiceEQ 基准上的人工评估（语音自然度、表现力稳健性、问题重定向、情绪理解、情绪对齐五项会话因素按 1 到 5 分的总体均值）。

## 用 Gemini Live Duplex 1 驱动自然的实时音视频对话

超越轮流对话（turn-taking）改变了你与 AI 协作的方式。你可以把想法说出声、把眼前看到的东西展示给模型、实时碰撞灵感，而不必等着轮到你说话。

### 共享对话话语权

真实的人际协作往往混乱、半成型、彼此交叠。即便是最快的语音 AI 依然依赖僵化的轮流对话机制：你说完一个请求、等待回复；而如果模型正在说话时你快速应一句"嗯"或"收到"，它会突然截断、被迫停顿。

Gemini Live Duplex 1 采取了不同的方式，作为一个与你共享对话话语权的实时协作者：

- **自然的对话流：** 你可以边想边说、在句中停顿，或快速应声表示收到，而不会打断 Gemini 的思路；想调整方向时，也能随时快速把对话拉回来。
- **主动倾听：** 你说话时 Gemini 保持投入，给出"嗯嗯""对"或一声轻笑等简短回应，让你知道它在跟听；一有间隙，它也会自然插话。
- **主动、双向的打断：** Gemini Live Duplex 1 还能在你思考中途插话以揪出错误、在实时辩论中当场反驳，或在你们一起头脑风暴、点评想法时即时回应。

点评：用户说话时，Gemini Live Duplex 1 以简短的倾听回应跟随，随后即时给出点评和反驳。

辩论：Gemini Live Duplex 1 跟上快速的轮流对话，在用户陈述时给出简短倾听回应，并凭借快速反应全程保持流畅。

这种流畅性同样体现在基准测试上：Gemini Live Duplex 1 以 88.4% 的平均分领跑 [Full-Duplex-Bench v1.5](https://arxiv.org/abs/2507.23159)——该基准衡量模型如何处理打断、倾听回应和背景人声。

Full-Duplex-Bench v1.5 四项任务（用户打断、倾听回应、背景语音和旁路对话）平均分。

![Full Duplex Bench v1.5 交互能力图表](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-live-duplex-1__benchmark_.width-1200.format-webp.webp)

### 同时看、听、说

虽然两款 Gemini Live 模型在获得授权后都能看到你的摄像头和屏幕，但 Gemini Live Duplex 1 在自己说话时也持续注视画面，因此你可以分享眼前的内容并与它实时共同反应。打开视频后，凭借敏锐的实时视觉理解，对话依旧快速流畅。

Gemini Live Duplex 1 玩实时猜谜游戏，一边说话一边看着海盗船草图逐渐成形，并实时更新猜测。

Gemini Live Duplex 1 一边说一边看着苹果树下人物的素描徐徐展开，实时串联线索猜出艾萨克·牛顿。

在底层，Gemini Live Duplex 1 把传入的音频、实时视频和它自己的语音编织成一条连续的流，因此它在说话时也能持续观看，且不会因此变慢。

带视频的全双工是什么样子：三条连续轨道——你的视频、你的音频、Gemini 的音频——并行运行，而不是轮流上场。由于任何一路流都无需暂停，Gemini Live Duplex 1 即使在自己说话时也在持续观看和倾听——捕捉视觉错误、给出回应信号，并在你重新引导的那一刻让出话头。

### 推出 LiveAV-Bench：为实时音视频模型设立的新基准

大多数现有全双工基准只孤立地测试音频，对实时视频基本没有衡量。为测试 Gemini Live Duplex 1 的实时音视频能力，我们还推出了 LiveAV-Bench——一个为同时评估实时音频与视频对话而构建的新基准。

LiveAV-Bench 测试在实时视频流传输的同时，口语轮流对话与打断处理是否依然稳固。它还衡量实时视觉问答、屏幕理解，以及场景变化时模型规避视觉幻觉的能力。通过分享这项工作，我们希望为研究者与开发者提供一个衡量和推进全双工音视频 AI 的共同标准。完整方法论与结果请阅读[研究论文](https://storage.googleapis.com/gweb-uniblog-publish-prod/documents/liveav-bench__evaluating_real-time_audio-visual_full-duplex_assistants.pdf)。

LiveAV-Bench 结果，衡量实时视频流传输下的会话自然度、响应速度和视觉智能。

![LiveAV-Bench 表现评估图表](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-live-duplex-1-gemini-live.width-1200.format-webp.webp)

## 用 Gemini Live 1 规模化语音智能体

除 Gemini Live Duplex 1 之外，我们还推出了 Gemini Live 1，专为在全球规模上生产运行的语音智能体而构建。该模型回应了开发者最迫切的反馈：更好的语音质量、支持更可扩展定价的缓存，以及跨语言更强的任务完成能力。

- **更高的语音质量：** 与 Gemini Live Duplex 1 类似，Gemini Live 1 带来了可与我们的文本转语音模型媲美的实时对话语音质量，在长对话中交付更温暖、清晰、一致的语音。在 Hume 的 Real-World VoiceEQ 评估中，该模型也保持了语音自然度与对话流畅度。
- **推理时更流畅的叙述：** Gemini Live 1 在执行多步函数调用时说话更自然、让对话持续推进，避免反复说"我来帮您查一下"之类的重复语句。
- **更强的多语言任务完成：** Gemini Live 1 将 [Tau-Bench 3.0 Voice](https://taubench.com/leaderboard?benchmark=voice) 任务完成率提升至 88.0%（此前模型为 79.2%）。

Sierra Tau-Bench 3.0 Voice 多语言任务完成率，Gemini Live 1 以相对上一版本的大幅跃升领跑前沿语音模型

![Sierra Tau Voice 3.0 评估图表](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-live-1__benchmark__sierra.width-1200.format-webp.webp)

## 在 Gemini 应用中用 Gemini Live 完成更多事

Gemini Live 1 还为 Gemini 应用中的 Gemini Live 带来一次重大更新
[1](#footnote-1)
，帮助 Gemini Live 在异步处理任务的同时进行更流畅的对话，比如对你展示给它的内容采取行动、在你挂断后继续完成工作，以及一次交付出多项待办。

## 安全构建

全双工音频与实时视频带来了新的安全考量——从确保简短的主动倾听回应不会在无意间认可有害内容，到实时监控连续的音视频流。我们已针对这类连续交互调整了安全评估与防护栏。Gemini Live Duplex 1 和 Gemini Live 1 的每一路音频流都带有不可察觉的 [SynthID](https://deepmind.google/models/synthid/) 水印，使 AI 生成的语音保持可检测。关于评估、防护措施与安全测试的更多细节，请查阅 [Gemini Live Duplex 1](https://deepmind.google/models/model-cards/gemini-live-duplex-1) 和 [Gemini Live 1](https://deepmind.google/models/model-cards/gemini-live-1) 模型卡。

## 开始使用

- **试用并用 Gemini Live Duplex 1 构建：** 在 [Google AI Studio](http://ai.studio/live-duplex) 压力测试一个粗糙的提案、大声辩论一个想法，或共享屏幕获取实时反馈；也可以通过 [Live Interactions API](https://aistudio.google.com/docs/live-api/live-interactions)（gemini-live-duplex-1）基于 WebRTC 和 WebSocket 构建，支持异步工具调用和 Google Search grounding。
- **用 Gemini Live 1 面向全球发布：** 在 [Google AI Studio](http://ai.studio/live-1) 和 [Gemini API](https://aistudio.google.com/docs/models/gemini-live-1)（gemini-live-1）中升级生产语音智能体。查看[开发者文档](https://aistudio.google.com/docs/live-api)、[完整模型对比指南](https://aistudio.google.com/docs/live-api#choose-a-model)和[定价](https://aistudio.google.com/docs/pricing)。
- **在 Gemini 应用中试用 Gemini Live 1：** 在 Gemini 应用的移动端体验更新后的 Gemini Live，正在陆续推出。
  [1](#footnote-1)
- **用开发者平台部署：** 使用 [Agora](https://docs.agora.io/en/ai/models/mllm/gemini)、[Fishjam](https://docs.fishjam.io/tutorials/gemini-live-integration)、[LiveKit](https://docs.livekit.io/agents/models/realtime/plugins/gemini/)、[Pipecat](https://docs.pipecat.ai/pipecat/features/gemini-live)、[Stream Agents](https://getstream.io/agents/with/gemini/)和 [Vercel](https://vercel.com/docs/ai-gateway/modalities/realtime)，更快地构建并发布语音智能体——它们集成了 Gemini Live API，并开箱即用地处理实时媒体流基础设施。
