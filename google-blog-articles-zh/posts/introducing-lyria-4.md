---
title: "Google Flow Music 推出 Lyria 4"
title_en: "Introducing Lyria 4 in Google Flow Music"
source: https://blog.google/innovation-and-ai/models-and-research/google-labs/introducing-lyria-4/
site: google-blog
date: 2026-12-15
authors: Myriam Hamed Torres
crawled: 2026-12-22
translated: 2026-12-22
---

# Google Flow Music 推出 Lyria 4

> 原文：[Introducing Lyria 4 in Google Flow Music](https://blog.google/innovation-and-ai/models-and-research/google-labs/introducing-lyria-4/) · Google

[Google Flow Music](https://flowmusic.google/) 是我们为音乐人打造的家园。艺术家、制作人和爱好者在这里用我们最新的 AI 模型起草、编辑和分享音乐。

今天，随着我们最新音乐生成模型 [Lyria 4](https://deepmind.google/models/lyria/) 的发布，创意表达将更进一步：它就是音乐界的 Nano Banana。在 Google Flow Music 中，Lyria 4 让你对音乐拥有更多控制权，从初始创作到迭代编辑一以贯之。你现在可以上传自己唱歌或演奏乐器的录音作为音频参考，把哼出的旋律变成乐器声，还可以对特定段落、风格或单独的分轨（stem）做精确编辑，而无需从头再来。

**新能力包括：**

- **音频输入与参考：** 上传人声采样、乐器即兴段、鼓点循环或哼唱旋律，引导歌曲的旋律、人声和风格
[1](#footnote-1)
，同时在歌手和配器之间保持一致性。
- **分轨生成与替换：** 精确地隔离或替换乐器或人声。
- **定点局部重绘与歌词：** 无需从头再来即可修改某个瞬间，并在保持旋律完整的同时改写特定歌词行。
- **跨风格与多语言改编：** 将歌词翻译成其他语言，或在保留原旋律、节奏和歌词的同时改变音乐风格。

![Google Flow Music 中分离出的分轨](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/Gemini_Generated_Image_9m6dgd9m6.width-1200.format-webp.webp)

## 幕后

[Lyria 4](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/lyria-4/) 的设计初衷是像录音棚里的合作者那样工作。通过结合深度的音乐理解、增强的词曲创作和音频生成能力，Lyria 4 让创作者能够多轮次地规划、构建和打磨歌曲。

在生成任何一个音符之前，Lyria 4 会先勾勒出结构化大纲——为最长五分钟的曲目设定结构、速度、乐器、风格和歌词——这样你就可以通过对话掌舵方向，并在试听后细化特定段落。

Lyria 4 专注于富有表现力的词曲创作和人声演绎。它生成的歌词生动细腻，刻意避免落入可预期的俗套表达，同时紧扣节奏与韵律。

在整个 Google，我们的目标是支持创意生态系统、成就伟大的艺术——无论你是完全用原声乐器录音，还是把 AI 引入自己的工作流。我们自始至终都在负责任地构建 Lyria 4。每一条生成或编辑的音轨都带有不可察觉的 [SynthID](https://deepmind.google/models/synthid/) 音频水印以支持透明度，任何人都可以在 Gemini 应用中使用音频验证，或通过我们的 [SynthID 检测门户](https://synthid.com/)进行查验；我们也在持续支持生态系统中可互操作的溯源标准。负责任是根基，始终贯穿于 Lyria 4 的设计与训练——所用素材均为 YouTube 和 Google 依据我们的服务条款、合作伙伴协议和适用法律有权使用的内容。

为保护原创表达，如果提示词中提到了某位艺术家的名字，模型只会将其作为宽泛的灵感来源。此外，我们部署了过滤器将输出与既有内容进行比对，用户也必须遵守服务条款和生成式 AI 禁止使用政策——这些政策禁止侵犯他人的知识产权和隐私权。我们将继续与音乐人、词曲作者和行业伙伴紧密合作，让我们的创意工具和政策审慎演进。

## 艺术家如何在 Google Flow Music 中使用 Lyria 4

过去几周，我们与 Mathame——国际 DJ、电子音乐人和 emotech 先驱——合作，看看 Flow Music 中的 Lyria 4 能否融入他们的音乐创作流程、在录音棚里激发灵感。他们用它勾勒粗略的想法、把声音推向新的方向。借助音频参考，他们能把脑海中的旋律随手重塑——他们把这一过程称为"变形"（shapeshifting）。

制作人兼词曲作者 Patrick Jordan-Patrikios 通过 Lyria 4 的早期体验开发了一张新专辑 *Hallucinations*，灵感来自"在一首歌存在之前先听到它"的感觉。Patrick 使用了 Flow Music 的对话式提示和语音模式，并借助 Drum Machine Pro 与 Flow Music Spaces，为专辑构建了节奏档案、合成器音色和镜像音轨。

Patrick 专辑中的每首歌都会附上 Lyria 的原始输出，因此你可以听到 Patrick 用 Lyria 创作的第一条分轨，以及他最终完成的歌曲。

今天就到 [Google Flow Music](https://flowmusic.google/) 体验 Lyria 4，让你的下一个音乐灵感成真吧。
