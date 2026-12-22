---
title: "Dragon Copilot 中的 MAI Transcribe：每月支撑 1000 万次临床对话"
title_en: "MAI Transcribe in Dragon Copilot: Powering 10 million clinical conversations a month"
date: 2026-12-14
source: https://microsoft.ai/news/mai-transcribe-in-dragon-copilot/
crawled: 2026-12-22
site: microsoft
translated: 2026-12-22
---

# Dragon Copilot 中的 MAI Transcribe：每月支撑 1000 万次临床对话

> 原文：[MAI Transcribe in Dragon Copilot: Powering 10 million clinical conversations a month](https://microsoft.ai/news/mai-transcribe-in-dragon-copilot/) · Microsoft AI

![抽象水彩图像，柔和的渐变背景上呈现蓝紫色的竖直声波状图形。](https://microsoft.ai/wp-content/uploads/2026/12/1MAI_Transcribe_in_Dragon_Copilot.jpg)

临床医生每天有很大一部分时间花在行政事务上，而不是直接与患者相处。像 Microsoft 的 Dragon Copilot 这样的工具现在可以承担其中大部分工作，从口述记录、转诊和报告，到在诊室中记录患者对话。

其中许多临床工作流都依赖准确的语音转写。上个月，我们把经过医疗领域调优的 MAI Transcribe 版本推广到了 Dragon Copilot 在全球范围内的每一次医患对话。这相当于覆盖 59 种语言、每月超过 **1000 万次临床就诊**。相比本已强大的生产模型，它带来了明显提升，并在三个公开基准上优于领先的医疗转写模型。

## MAI Transcribe 为 Dragon Copilot 带来什么

- **现已在全球范围内支撑 100% 的医患就诊：** 这不是试点，而是临床医生每天都在依赖的模型。
- **医学术语准确率提升 20%（按所评测语言汇总）：** 药品名称、诊断和手术操作是最容易被误识、出错代价也最高的词。
- **临床医生的修正工作减少：** 在美国的生产环境 A/B 测试中，更好的转写减少了临床记录的编辑工作，从而可以为更有价值的诊疗活动腾出时间。
- **多语言错误率减半：** 在多语言临床工作流中，与此前处理长尾语言的 Whisper 模型相比，MAI Transcribe **将词错误率和语言检测错误都降低了 50%**。医生和患者可以在就诊中途切换语言，而记录依然准确。
- **一个模型取代多个模型：** Dragon Copilot 过去需要针对不同语言和用例调用多个模型。现在单个模型就能完成全部工作。架构更简单，同时依然能处理困难的多语言临床对话，预计可将**模型服务成本降低约 83%**。

这些提升在药品名称和其他高难度医学术语上最为重要，因为这些词上的错误往往很难被发现。正因如此，我们在人工转写的、覆盖多种语言的真实临床音频上衡量准确率，而不仅仅是在小规模或合成的基准上衡量。

**MAI Transcribe for Dragon 在医学术语上的错误减少 20%**

在人工转写临床音频的内部基准上的医疗实体词错误率（WER）。越低越好。

测量集涵盖英语、法语、德语、西班牙语和荷兰语。

| 系列 | 数值 |
| --- | --- |
| MAI Transcribe for Dragon | 8.1 |
| 上一代 Dragon Copilot 模型 | 10.1 |

*内部临床基准上按模型统计的医疗实体词错误率。越低越好。*

## 为什么医疗是最艰难的考验

临床医生说的是他们自己的语言，从 *thrombocytopenia*（血小板减少症）到 *myocardial infarction*（心肌梗死）。而患者则用日常用语、各种口音和习语来描述症状，而且往往正处于恐惧、沮丧之中，或正在努力接受难以承受的消息。对话发生在繁忙、嘈杂的房间里，有时要通过口译员，有时还会使用不止一种语言。

美国有三分之一的临床医生依靠 Dragon Copilot 在后台倾听并记录每一次就诊。这就是 MAI Transcribe 在每一次对话中都必须达到的标准。

## 在外部医疗基准上领先

我们在三个公开的医疗语音基准上测试了 Dragon Copilot 背后的模型 MAI Transcribe for Dragon：

- **MedDictate：** 40 段以英语、德语和法语口述的医疗记录录音。以词错误率（WER）评分。
- **Eka：** 3,619 段英语录音，涵盖医学术语以及充满药品名称的对话。以语义 WER 评分。
- **MedTerm：** 600 段以英语、德语和法语录制的医疗口述录音，带有标注的医学术语。以医学术语 WER 评分。

MAI Transcribe for Dragon 在全部三个基准上错误率都最低，领先于 ElevenLabs 的 Scribe v2 Medical、Gemini 3.5 Transcribe、Speechmatics Oak-1 Medical 和 Deepgram Nova-3 Medical multilingual。在 Eka 这个富含医学术语和药品名称、术语密集的基准上，它的语义词错误率比 Scribe v2 Medical 和 Gemini 3.5 Transcribe 都低约 **10%**。

**在全部三个公开医疗基准上错误率最低**

| 图表 | 系列 | 数值 |
| --- | --- | --- |
| WER (%) | MAI Transcribe for Dragon | 3.31 |
| WER (%) | Google Gemini 3.5 Transcribe | 3.71 |
| WER (%) | ElevenLabs Scribe v2 Medical | 3.78 |
| WER (%) | Speechmatics Oak-1 Medical | 8.43 |
| WER (%) | Deepgram Nova-3 Medical multilingual | 9.68 |
| 语义 WER (%) | MAI Transcribe for Dragon | 5.88 |
| 语义 WER (%) | ElevenLabs Scribe v2 Medical | 6.50 |
| 语义 WER (%) | Google Gemini 3.5 Transcribe | 6.51 |
| 语义 WER (%) | Deepgram Nova-3 Medical multilingual | 8.51 |
| 语义 WER (%) | Speechmatics Oak-1 Medical | 8.62 |
| 医学术语 WER (%) | MAI Transcribe for Dragon | 10.33 |
| 医学术语 WER (%) | ElevenLabs Scribe v2 Medical | 10.45 |
| 医学术语 WER (%) | Google Gemini 3.5 Transcribe | 12.63 |
| 医学术语 WER (%) | Speechmatics Oak-1 Medical | 13.03 |
| 医学术语 WER (%) | Deepgram Nova-3 Medical multilingual | 17.45 |

*MAI Transcribe for Dragon、ElevenLabs Scribe v2 Medical、Google Gemini 3.5 Transcribe、Speechmatics Oak-1 Medical 和 Deepgram Nova-3 Medical multilingual 在三个公开医疗语音基准上的错误率。越低越好。*

## 将 MAI Transcribe 引入临床口述

临床医生不只是与患者交谈，他们还要口述记录、转诊和报告。我们正在把同一个 MAI Transcribe 模型引入 Dragon Copilot 的口述功能，即将开始推出。

在 Dragon 的内部临床口述测试集（使用头戴式麦克风录制）上，MAI Transcribe for Dragon 的词错误比次优模型 Gemini 3.5 Transcribe 少约 **18%**。它在医学术语上的领先幅度更大：医疗实体错误比该指标上最强的竞争对手 ElevenLabs 的 Scribe v2 Medical 少约 **44%**。

**MAI Transcribe for Dragon 的口述错误比次优模型少 18%**

使用头戴式麦克风录制的临床口述测试集上的词错误率（WER）和医疗实体 WER。越低越好。

| 图表 | 系列 | 数值 |
| --- | --- | --- |
| WER (%) | MAI Transcribe for Dragon | 3.90 |
| WER (%) | Google Gemini 3.5 Transcribe | 4.78 |
| WER (%) | Deepgram Nova-3 Medical multilingual | 5.25 |
| WER (%) | ElevenLabs Scribe v2 Medical | 5.75 |
| WER (%) | Speechmatics Oak-1 Medical | 6.16 |
| 医疗实体 WER (%) | MAI Transcribe for Dragon | 1.31 |
| 医疗实体 WER (%) | ElevenLabs Scribe v2 Medical | 2.31 |
| 医疗实体 WER (%) | Google Gemini 3.5 Transcribe | 2.42 |
| 医疗实体 WER (%) | Deepgram Nova-3 Medical multilingual | 3.62 |
| 医疗实体 WER (%) | Speechmatics Oak-1 Medical | 4.10 |

*临床口述测试集（头戴式麦克风）上按模型统计的词错误率和医疗实体词错误率。越低越好。*

在基于超过 23,000 次会话、合计超过 370 小时音频的现场数据构建的内部评测中，MAI Transcribe for Dragon 的词错误减少 22%，在症状、诊断、手术操作和解剖结构等医疗实体上的错误减少 15%。

**MAI Transcribe for Dragon 在现场口述数据上的词错误减少 22%**

Dragon 内部医生口述基准上的词错误率（WER）和医疗实体 WER，与上一代 Dragon Copilot 模型对比。越低越好。

| 图表 | 系列 | 数值 |
| --- | --- | --- |
| WER (%) | MAI Transcribe for Dragon | 3.45 |
| WER (%) | 上一代 Dragon Copilot 模型 | 4.45 |
| 医疗实体 WER (%) | MAI Transcribe for Dragon | 2.84 |
| 医疗实体 WER (%) | 上一代 Dragon Copilot 模型 | 3.34 |

*Dragon 内部医生口述基准上的词错误率和医疗实体词错误率，MAI Transcribe for Dragon 与上一代 Dragon Copilot 模型对比。越低越好。*

## 下一步

我们的重点是通过 Dragon Copilot 让更多临床医生用上这个模型。它已经支撑着全球范围内的每一次环境对话（ambient conversation），接下来我们将把它引入口述功能，即将开始推出。到那时，临床医生的对话、记录、转诊和报告背后将是同一个模型。随着覆盖范围扩大，我们将继续在不同语言的真实临床音频上衡量准确率。
