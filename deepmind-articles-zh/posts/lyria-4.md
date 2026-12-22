---
title: "Lyria 4：让音乐生成进化为联合制作"
title_en: "Lyria 4: Evolving music generation into co-production"
source: https://blog.google/innovation-and-ai/models-and-research/google-deepmind/lyria-4/
site: deepmind
date: 2026-12-15
authors: The Lyria Team
crawled: 2026-12-22
translated: 2026-12-22
---

# Lyria 4：让音乐生成进化为联合制作

> 原文：[Lyria 4: Evolving music generation into co-production](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/lyria-4/) · Google DeepMind

今天，我们发布 Lyria 4——我们最新的音乐模型，它像录音棚里的一位合作者一样工作。

一首歌很少一次成型。它在来回往复的创作过程中逐渐成形：一段哼出的 hook、一轨鼓点律动、一版重写的副歌、一遍遍调整直到严丝合缝的编曲。早期的 AI 音乐模型跳过了这一切。你输入一条提示词，得到一段音频，哪里不对就从头再来。

Lyria 4 改变了这一点。它会在生成之前先规划整首歌，围绕你自己的录音进行构建，并允许你只修改某一个段落或某一件乐器，而保留其余已经成立的部分。

从今天起，它开始在 [Google Flow Music](https://flowmusic.google/)、[Gemini API](http://ai.google.dev/gemini-api/docs/models/lyria-4)、[Google AI Studio](http://aistudio.google.com/new_music?model=lyria-4) 以及 Gemini 应用中向符合条件的 Google AI Ultra 订阅用户推出（更广泛的访问和功能将陆续开放）。它也通过 API 在 [Gemini for business](https://cloud.google.com/gemini) 中进行非公开预览。

## 第一个音符之前的歌曲规划

要编辑一首歌又不破坏已经成立的部分，模型首先需要理解音乐是如何组织起来的。

我们在开发 Lyria 4 时赋予了它强大的音乐理解能力。在分析音频时，它会把音轨切分为带时间戳的段落，并识别每一部分中的乐器、过渡、速度（BPM）、风格与歌词。

在创作任何一个音符之前，Lyria 4 就会利用这种理解帮助拟定一份结构化的歌曲大纲：从 intro、build-up 到 verse、chorus、bridge 和 outro 的各个段落，连同时长 45 秒到 5 分钟音轨的 BPM、配器、风格与歌词。由于这份底层规划保持结构化并带有时间戳，你可以通过对话式的交互来把控方向，并在试听后修改特定的段落、乐器或歌词。

在生成音频之前，Lyria 4 会先拟定一份结构化、带时间戳的歌曲规划——为每个段落定义 BPM、配器、过渡和歌词。

!["Cool Right Down"（48 秒，92 BPM）的 Lyria 4 歌曲规划图示，展示全局配器提示以及带时间戳的 Verse 1、Pre-Chorus 和 Chorus 段落，附带声音提示与歌词。](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/lyria_blog_song-plan.width-1200.format-webp.webp)

## 以你自己的录音为起点

歌曲很少从一段文字开始。它们通常从一个声音开始：你编好的一段鼓点节奏、用手机录下的一段吉他 riff，或脑中挥之不去的一段旋律。

借助音频参考（audio references），你可以把这些录音直接带入 Lyria 4。上传一条单独的分轨（stem）——比如一轨鼓点、一段吉他循环、一条合成器音序或一轨人声
[1](#footnote-1)
——然后在其周围逐层叠加新的乐器或人声，或以这条剪辑为锚生成完整音轨。你也可以用一段哼唱的旋律
[2](#footnote-2)
或 5 至 20 秒的风格片段作为锚点，把哼唱的旋律或人声 riff 转换为一件乐器，或从一段人声录音出发，以那种嗓音风格生成一首原创歌曲
[3](#footnote-3)
。

音频参考：从你自己的录音开始——比如一段人声 riff、鼓点节奏或循环——让 Lyria 4 围绕它构建完整的编曲。

## 段落编辑、分轨编辑与曲风切换

通过与音乐人的密切合作，我们更深入地理解了他们在打磨一首歌时真正想要什么。Lyria 4 把编辑能力做进了模型本身，将生成与带时间戳的大纲绑定，让你可以只重做特定片段，而不必从头重新生成。

当音轨已接近你想要的效果时，你可以只重做某个区间——重写某段歌词或重塑一段器乐过门——同时保持歌曲其余部分不变。借助提示词控制的分轨编辑（stem editing），你可以在人声或旋律周围提取、替换或重新配器，或者创作保留人声
[1](#footnote-1)
、替换伴奏编曲的翻唱版本。你还可以把整首音轨翻入新的曲风——把 Island Pop 律动转为 R&B，或把原声情歌改成电子舞曲混音。

曲风翻转：用新风格重新演绎整首音轨，从 Island Pop 无缝切换到 R&B，同时保持原始旋律与人声不变。

局部重绘（In-painting）：在音轨中选择特定区间，重写歌词或重塑器乐过门，而不重新生成歌曲的其余部分。

分轨替换：在人声或旋律周围隔离、替换或重新编排单个乐器层，同时锁定音轨的其余部分。

## 富于表现力的歌词、全球化人声与更长的作品

Lyria 4 专注于富于表现力的歌曲创作与人声演绎。它生成的歌词生动细腻，刻意避开俗套的措辞，同时帮助保持与节奏和节拍的严丝合缝。

借助歌词翻译，你可以在多种语言之间翻译副歌或整首歌曲——包括英语、西班牙语、法语、意大利语、葡萄牙语和日语——同时保持歌者的音色、旋律与节奏律动不变。音轨以 48kHz 音频渲染，最长可达五分钟，音乐性与人声更加丰富，因此你可以把一段 15 秒的合成器动机或哼唱的 hook 扩展成完整编曲，带有自然的 intro、build-up、bridge 和 outro。

## 在 Google 各产品中的可用性

我们打造 Lyria 4，是为了让经验丰富的音乐人获得更深入的录音棚级控制，同时让任何想把玩灵感的人都能轻松上手：

- [**Google Flow Music**](https://flowmusic.google/)**：**一个协作式录音棚环境（今日可用），音乐人和艺术家可以带入自己的录音，以对话方式引导歌曲结构，编辑分轨和段落，并导出到 DAW 工作流。
- [**Gemini API**](https://aistudio.google.com/docs/music-generation)**、**[**Google AI Studio**](https://aistudio.google.com/new_music?model=lyria-4)** 以及**[**Gemini for business**](https://cloud.google.com/gemini)**：**通过 Gemini API 和 Google AI Studio 中的 Music Playground 使用生成与编辑能力（含器乐上传，人声上传即将推出），同时通过 API 在 Gemini for business 中进行非公开预览，未来几个月内将更广泛开放。
- [**Gemini app**](http://gemini.google/)**：**今日起作为早期预览向符合条件的 Google AI Ultra 订阅用户推出，提供 Lyria 4 升级后的音乐性和音频上传（编辑能力与更广泛的访问将在未来几个月内提供）。
- **YouTube：**在 Dream Track 中使用 Lyria 4，为短视频和长视频内容创作定制配乐，现已在 Shorts 中推出，即将登陆 Studio。

## 负责任的音乐生成方式

自十年前发布 [Magenta](https://magenta.withgoogle.com/) 以来，通过 YouTube 的 Music AI Incubator 和 [Music AI Sandbox](https://deepmind.google/blog/music-ai-sandbox-now-with-new-features-and-broader-access/?googsrc=ai-uk) 与音乐人和艺术家持续交流，我们始终专注于开发支持他们创造力的技术。

以下是音乐人、制作人和音乐科技创作者在测试 Lyria 4 后的评价：

我们从零开始以负责任的方式构建 Lyria 4。每条生成或编辑的音轨都携带不可感知的 [SynthID](https://deepmind.google/models/synthid/) 音频水印以支持透明性，任何人都可以在 Gemini 应用中通过音频验证或在我们的 [SynthID 检测门户](https://synthid.com/)进行查验；我们也在持续支持整个生态系统中可互操作的内容溯源标准。负责任是根基，并始终贯穿于 Lyria 4 的设计与训练——所使用的素材均为 YouTube 和 Google 依据我们的服务条款、合作协议与适用法律有权使用的材料。

为保护原创表达，如果提示词中提到了某位艺术家的名字，模型只会将其作为宽泛的灵感来源
[4](#footnote-4)
。此外，我们部署了过滤器将输出与既有内容进行比对核查，用户也必须遵守服务条款和 Gen AI 禁止使用政策——这些政策禁止侵犯他人的知识产权与隐私权。我们将继续与音乐人、词曲作者和行业合作伙伴紧密合作，让我们的创作工具与政策审慎演进。

虽然 Lyria 4 是我们最新的音乐模型，但一些局限仍是活跃的研究方向。段落编辑、分轨编辑、曲风翻转、翻唱和音频参考已能交付出色的结果，但密集混音中的超短局部微调、精细的混音调整、复杂的拍号变化，以及某些语言的歌词发音等方面仍在改进之中。

我们迫不及待想看到音乐人、故事讲述者和开发者用 Lyria 4 创造出什么。在 [deepmind.google](https://deepmind.google/models/lyria/) 上了解该模型，在 [Google Flow Music](https://flowmusic.google/) 中试用，在 [Google AI Studio](https://aistudio.google.com/) 中开始构建，或阅读 [Lyria 4 提示词指南](https://deepmind.google/models/lyria/prompt-guide/)探索提示技巧。
