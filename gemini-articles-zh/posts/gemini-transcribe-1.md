---
title: "面向真实世界音频的精准、鲁棒转写"
title_en: "Accurate, robust transcription for real-world audio"
source: https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-transcribe-1/
site: gemini
date: 2026-12-10
crawled: 2026-12-22
translated: 2026-12-22
---

# 面向真实世界音频的精准、鲁棒转写

> 原文：[Accurate, robust transcription for real-world audio](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-transcribe-1/) · Google

今天我们发布 Gemini Transcribe Live 1 和 Gemini Transcribe 1，它们构建在我们此前发布的[转写模型](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-3-5-transcribe/)之上。这是我们首批采用全新命名体系的 [Gemini Audio](https://deepmind.google/models/gemini-audio/) 模型；随着我们在这一领域的研究持续加速，音频模型的新纪元就此开启。两款模型都提供更高的准确率，并支持添加最多 1,000 个自定义词表以改善识别，专为两大核心转写工作流打造：

- **Gemini Transcribe Live 1**：面向实时流式级联语音智能体和实时通话（8kHz 电话语音）构建，对简短、嘈杂的口语应答和字母数字串有更强的识别力。
- **Gemini Transcribe 1**：面向最长 8 小时音频的批量转写构建，提供词级时间戳，并可在 15 分钟以内的录音中识别最多 8 位说话人。

## 真实世界音频上更高的精度

转写质量体现在细节里：药品名称拼写正确、账号数字按正确顺序捕获，或是在背景噪声中听懂一句应答。在外部基准上，Gemini Transcribe Live 1 和 Gemini Transcribe 1 无论在流式还是预录音频场景中，都相较我们的[此前转写模型](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-3-5-transcribe/)取得了明显的准确率提升。

在 [Voice Arena](https://voicearena.com/entity-bench) 上，Gemini Transcribe Live 1 在流式场景的词错误率（WER）和实体准确率双双排名第一，即便在背景人声中依然保持准确，预录音频场景排名第三。两款模型在 Artificial Analysis 上也较前代——Gemini 3.5 Transcribe Live 和 Gemini 3.5 Transcribe——取得了大幅准确率提升。在 [Artificial Analysis](https://artificialanalysis.ai/speech-to-text/streaming) 上，Gemini Transcribe Live 1 的流式 WER 达到 2.6%（总榜第三），Gemini Transcribe 1 的非流式 WER 从 2.6% 降至 2.2%。

![Gemini Transcribe Live 1 的 Voice Arena 流式基准图表](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-transcribe__benchmark__Vo.height-605.format-webp.webp)

![Artificial Analysis 流式准确率基准图表](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-transcribe__benchmark__Ar.height-605.format-webp.webp)

![Artificial Analysis 批量准确率基准图表](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-transcribe__benchmark__Ar.height-605.format-webp_yEuWKU3.webp)

Gemini Transcribe Live 1 在日常背景噪声下同样站得住。在覆盖 12 个语言区域的简单语音查询（[SVQ](https://huggingface.co/datasets/google/mseb_svq)）流式基准上，它领先各竞品，并在各种真实世界音频条件下超越我们的上一代转写模型 Gemini 3.5 Transcribe Live，准确率始终接近其纯净语音水平。

![展示 Gemini Transcribe Live 1 噪声稳健性的评估图](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-transcribe__benchmark__No.width-1200.format-webp.webp)

## 跨语言、跨口音的一致准确率

Gemini Transcribe Live 1 支持 88 种语言，Gemini Transcribe 1 支持 93 种语言。在 Voice Arena 上，Gemini Transcribe Live 1 在全部七种受测口音的 WER 和实体准确率上均名列前茅。在 FLEURS 上，两款模型在 25 种主要语言上都保持了较低的词错误率，其中 19 种语言的 WER/CER 低于 5%。

它们还会自动识别并返回语音音频的语言标签，让下游应用可以跳过手动选择语言，自动路由来电、选择区域格式，并触发区域合规流程。

![Voice Arena 口音 WER 评估图](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-transcribe__benchmark__Vo.height-605.format-webp_Pj1iQP2.webp)

![FLEURS 评估图](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-transcribe__benchmark__FL.height-605.format-webp.webp)

## 嘈杂电话线上的实时语音智能体

客服与实时支持中心是实时语音转文字真正接受考验的地方：压缩的 8kHz 电话音频、背景人声，以及只用一个"好"或寥寥数词作答的来电者。Gemini Transcribe Live 1 能在嘈杂电话线上跟住语音智能体的快速轮流对话，不会提前截断说话人。它还能准确捕获随口报出的字母数字账号编码。

观看 Gemini Transcribe Live 1 应对嘈杂的 8kHz 电话音频、背景人声和快速的语音智能体轮流对话。

## 最长 8 小时、带词级时间戳的转写

会议、财报电话会和播客动辄数小时。Gemini Transcribe 1 可以处理最长 8 小时的连续音频而不丢失对录音的追踪，处理预录音频比 Gemini 3.5 Transcribe 快约 30%。词级时间戳让团队开箱即可构建同步字幕、字幕对齐和合规审查工具。

一个请求转写 6 小时 37 分钟的录音，附带词级时间戳和准确的实体。Gemini Transcribe 1 支持最长 8 小时的录音。

## 支持最多 1,000 个词表的自定义上下文偏置

在金融、法律和客服等领域，一个拼写错误的词就可能改变记录的含义——无论是药名、股票代码还是法律引注。借助自定义词表偏置（custom vocabulary biasing），团队可以在单个请求中传入最多 1,000 个领域专属词表，让 Gemini Transcribe Live 1 和 Gemini Transcribe 1 在这些词被说到时正确拼写，没被提到时也不会凭空出现。

在 Gemini Transcribe 1 中使用自定义医学词表（支持最多 1,000 个词表）准确拼写复杂的药品名称。

## 面向最多 8 位说话人的升级多说话人识别

准确区分不同说话人对视频转写至关重要。对于 15 分钟以内的录音，Gemini Transcribe 1 可以在单个请求中干净地分离最多 8 位说话人。

借助词级时间戳，干净地归属最多 8 位说话人的发言轮次。

## 来自合作伙伴、开发者与企业的早期成果

无论你是在构建全新的级联语音智能体，还是在扩展高并发的客服中心与媒体转写管线，Gemini Transcribe 1 和 Gemini Transcribe Live 1 都能直接融入 [Google AI Studio](https://aistudio.google.com/) 和 [Gemini for business](https://cloud.google.com/ai) 上现有的生产技术栈。Pipecat、Agora、LiveKit、Stream 等实时语音平台已在集成 Gemini Transcribe Live 1，团队可以把流式转写直接嵌入语音智能体、电话管线和 Web 应用：

早期访问团队已经把 Gemini Transcribe 1 和 Gemini Transcribe Live 1 用在多语言言语治疗、有声书质检、客服中心和实时语音智能体字幕等场景：

### 开始使用我们最新的转写模型

Gemini Transcribe Live 1 和 Gemini Transcribe 1 从今天起陆续推出：

- **面向开发者：** 今天即可通过 [Gemini API](https://ai.google.dev/gemini-api/docs/audio) 和 [Google AI Studio](https://aistudio.google.com/) 使用。
- **面向企业：** 在 [Gemini for business](https://cloud.google.com/ai) 中正式可用，入口为 [API](https://docs.cloud.google.com/gemini/platform/models/gemini/transcribe-1) 和[控制台](https://console.cloud.google.com/agent-platform/studio/multimodal-live?model=gemini-transcribe-live-1)。
- **面向消费者：** 今天起在 [Gemini 应用](https://gemini.google/about/)和 [YouTube](https://www.youtube.com/) 上可用，为所有视频（包括 Shorts）提供自动字幕，并陆续登陆 [Chrome](https://www.google.com/chrome/) 和 [Google Antigravity](https://antigravity.google/)。
