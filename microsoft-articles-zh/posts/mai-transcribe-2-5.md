---
title: "MAI Transcribe 2.5：语音识别的新前沿"
title_en: "MAI Transcribe 2.5: The new frontier of speech recognition"
source: https://microsoft.ai/news/mai-transcribe-2-5/
site: microsoft
date: 2026-12-03
crawled: 2026-12-04
translated: 2026-12-04
---

# MAI Transcribe 2.5：语音识别的新前沿

今天我们发布 MAI Transcribe 2.5。它在所有维度上都超越了本就属于最强语音识别模型之一的 MAI Transcribe 2：更快，转写与说话人分离都更准确，支持多达 **10,000 个关键词**，覆盖 65 种语言，而价格是**每音频小时 $0.10**。

它为「每个字都重要」的工作而造。从业务专属术语到嘈杂的通话和拥挤的会议，MAI Transcribe 2.5 都能捕捉每个细节，并在**不到 6 秒内处理一小时的音频**。

## 全面升级

- **10,000 词关键词偏置：** MAI Transcribe 2.5 支持的关键词数量是多数竞品的*十倍*。你可以在一次请求中提供整份产品目录、药品目录、CRM 联系人列表或法律术语表。而那些容易听错的低频词——如药名、SKU、股票代码和街道名——第一次就能拼写正确。
- **更好的说话人分离：** 它比上一代模型更准确地追踪「谁说了什么」。这对依赖说话人归属的下游任务影响尤大，例如会议纪要或医患问诊记录。
- **更高准确率：** 在原先支持的 60 种语言集合上，MAI Transcribe 2.5 相对 MAI Transcribe 2 将词错误率降低了 23%。
- **改进的词级时间戳：** 每个词的起止时间更准确。
- **支持 65 种语言：** 自动语言检测下保持一致的准确率。
- **不到 6 秒转写一小时音频：** MAI Transcribe 2.5 在更高准确率的同时，运行速度是竞品的数倍。

## 跨语言最准确

MAI Transcribe 2.5 在覆盖 64 种语言的 FLEURS 上排名第一[1](#fn-1)，平均词错误率 4.5%，领先 Scribe v3、Gemini 3.5 Transcribe 和 GPT-Transcribe。

它在 [David AI](https://research.withdavid.ai/blog/dai-asr-i18n#leaderboard) 的独立语音识别排行榜上排名**第一**。该榜单用 21 种语言的真实、杂乱、无脚本的母语者对话来测试模型。

## 既对词，也对人

MAI Transcribe 2.5 在说话人分离上是一大飞跃。它比上一代模型更准确地把词归到正确的说话人名下，在复杂会议中将词级说话人分离错误率（WDER）降低 **66%**。

在各项评测中，MAI Transcribe 2.5 始终是最擅长区分每位说话人及其语句的模型之一。

例如，在 David AI 基准上，MAI Transcribe 2.5 的表现是：

- 作为分离错误率最低的领先模型之一。
- 作为「拼接最小排列词错误率」（同时衡量转写与说话人归属错误）的*绝对*领先模型。

对许多应用而言，如呼叫中心交互、播客或会议转写，高质量说话人分离至关重要。

## 在最严苛的音频条件下测试

在干净基准上看起来近乎完美的模型，面对嘈杂、带口音的真实音频仍可能吃力，有时甚至会幻觉出没人说过的词。

[WildASR](https://arxiv.org/abs/2603.25727) 正是一个用来暴露这些失败的基准。它巧妙地分别测试各因素：环境噪声、说话人人口特征与口音、语言多样性。

在该数据集的样例上，MAI Transcribe 2.5 拥有**所有被测模型中最低的错误率**。

## 最快的顶级质量模型

MAI Transcribe 2.5 位于 Artificial Analysis 的准确率-延迟帕累托前沿：准确率更高，同时比 Scribe v3 快 **7.5 倍**、比 GPT-Transcribe 快 **8.7 倍**、比 Gemini 3.5 Transcribe 快 **3.7 倍**。[2](#fn-2)

这样的速度改变了可能性。**一小时音频不到 6 秒转写完成**，会议刚结束纪要点即就绪，通话一结束呼叫中心分析立刻到位，视频和播客一上传就配上字幕。

## 开始使用

MAI Transcribe 2.5 现已通过 [Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/mai-transcribe?pivots=programming-language-rest)、[OpenRouter](http://openrouter.ai/microsoft/mai-transcribe-2.5)、[Microsoft Labs](https://labs.microsoft.ai/?model=mai-transcribe-2-5) 和 [Vercel](https://vercel.com/ai-gateway/models/microsoft/mai-transcribe-2.5) 提供。

**关于这些结果**

1. 塞尔维亚语未计入 FLEURS 平均值，因为各模型输出的文字系统不同（西里尔字母 vs 拉丁字母）。WER 为 FLEURS 测试集上逐样例词错误率的均值。
2. 速度对比基于 Artificial Analysis 的速度因子。吞吐与延迟数字基于内部测量。
