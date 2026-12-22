---
title: "Nano Banana 3 为你的图像带来精准的创意控制"
title_en: "Nano Banana 3 brings precise creative control to your images"
source: https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/
site: gemini
date: 2026-12-08
crawled: 2026-12-10
translated: 2026-12-22
---

*最后更新于 2026 年 12 月 9 日*

今天我们推出 [Nano Banana 3](http://deepmind.google/models/nano-banana/nano-banana-3)——我们迄今最强的图像模型，旨在让人们对自己的作品拥有更高的精准度和掌控力。它直接回应了过去一年用户反馈中最集中的诉求，带来更细粒度的控制、透明背景、可靠的角色一致性以及高质量的多轮编辑。

Nano Banana 3 让你一步一步地微调、搭建和打磨作品。更换海报标题而不破坏版式，移动商品而光照自动调整，用精确的十六进制色值重新着色，或在透明背景上导出干净的标志。

以下是模型内置的全部新能力。今天即可在 [Gemini 应用](http://gemini.google.com/images)、[Google AI Studio / Gemini API](https://ai.studio/nanobanana3)、[Gemini for business](https://cloud.google.com/blog/topics/developers-practitioners/devs-guide-to-nano-banana-3)、[Google Flow](http://flow.google.com/) 等处试用 Nano Banana 3。可用性与具体功能因产品而异。

[一段展示 Nano Banana 3 的 YouTube 视频](https://www.youtube.com/watch?v=Np09kWcQXzU)

## Nano Banana 3 有哪些新功能？

Nano Banana 3 对图像中的内容有更好的理解。它能识别出一个个对象、主体和细节，并把它们拆分成独立的部件。这意味着你可以一次只改动一个部件，而不必在每次想要不同效果时从头再来。

- **轻点一下或一句话即可抠出任何东西：** Nano Banana 3 利用空间理解能力，通过简单的轻点、涂鸦或提示词描述，识别并分离出对象的像素边界。这让用户可以只针对单个对象进行编辑，而画面的其余部分完全不受影响。

[点击改变青蛙的材质，并把三朵蘑菇从图中一处拖到另一处。](https://storage.googleapis.com/deepmind-media/DeepMind.com/Models/nano-banana/drag/index.html)

**把任何图像拆成图层：** 用一句话把一张扁平的图像拆成独立图层：背景、对象和文字。Nano Banana 3 会补全每件东西背后被遮挡的部分，让你可以只处理一个图层而不干扰其他图层。

[点击把图片展开成不同图层：牛仔帽、野花、人物、左侧巨石、马鞍与巨石、苔藓前景、起伏的丘陵、山脊和天空背景。再点一次可折叠回单张图像。](https://storage.googleapis.com/deepmind-media/DeepMind.com/Models/nano-banana/layers/index.html)

**颜色与字体控制：** 用指定的十六进制色值为对象重新着色，或直接报出字体名称来改造文字样式。

[一只手拿着唱片。点击改变唱片封套上的字体或颜色。](https://storage.googleapis.com/deepmind-media/DeepMind.com/Models/nano-banana/brand/index.html)

**让任何背景变透明：** 在透明背景上创建贴纸、图标和素材，或从现有图像中抠出主体。

![带透明背景的贴纸](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/04_-_Transparent_stickers.width-1200.format-webp.webp)

- **实时可编辑文字与场景感知效果：** 在 API 或 Google Flow 中请求 SVG 输出，从静态图层升级为实时可编辑文字和场景感知效果，得到的不是扁平图像，而是分层、可自定义的文件。
  - **完全可编辑的文字：** 直接在矢量文件内部改写、改样式、重新排版文案。
  - **自适应场景效果：** 阴影动态偏移，标签贴合弯曲表面，倒影随水面等背景元素实时变化。

[文字编辑](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana____live-text-editing__silver-soda-can-text-3840x2160_1.mp4)

[自适应光照](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana__demo-svg-light__16-9__under-32mb_1.mp4)

[倒影](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana__demo-svg-reflection__16-9_cHjct1d.mp4)

[包裹贴合](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana__demo-svg-wrapping__16-9_EeppKSS.mp4)

[阴影](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana__demo-svg-shadow__16-9.mp4)

## Nano Banana 3 改进了什么？

我们也打磨了你最依赖的那些能力，无论你在哪里使用 Nano Banana 3。

- **多轮一致性：** 一步一步地完善你的画面。模型更紧密地跟随不断变化的请求，而构图中的其余部分保持不变。

[精准编辑](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana____precision-editing__fashion-shoot-image-comparison-3840x21_L3H1Cr5.mp4)

- **主体一致性：** 让角色和商品在场景之间保持可辨识。
- **文字渲染与本地化：** 渲染清晰易读的文字，或在现有画面中翻译文案。
- **视觉质量与放大：** 在原生 1K 和 2K 输出上体验更丰富的光照、更细腻的纹理和更好的指令遵循，并可选择放大到 4K 和 8K。

![多张图中展示的一副眼镜](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/Consistency.height-605.format-webp.webp)

![原始语言文字](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/nano-banana-text-rendering-09-wm.height-605.format-webp.webp)

![本地化后的文字](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/Translation.height-605.format-webp.webp)

![高质量视觉](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/nano-banana-visual-quality-03-wm.height-605.format-webp.webp)

- **品牌与风格控制：** 用多张参考图让一组图像保持风格一致，让整套视觉遵循同一套设计体系。
- **真实世界知识：** 以 Gemini 模型的真实世界知识和网络搜索为 grounding，Nano Banana 3 能更准确地渲染特定主体和真实世界概念。
- **宽高比：** 让图像适配不同的宽高比。

![一组展示礼盒、书本和一个房间的拼贴，其上带有相似的 "trace" 字样](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/BrandControl.height-605.format-webp.webp)

![一块吸引细小金属颗粒的磁铁](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/nano-banana-world-knowledge-02-w.height-605.format-webp.webp)

![不同宽高比下的花瓶](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/nano-banana-aspect-ratios-03-wm.height-605.format-webp.webp)

## 与创意人群一起、为创意人群而构建

Nano Banana 3 的构建初衷是拓展设计与创意开发的边界，放大人的手艺，成为创作者手中的工具。我们倾听了创意人士、构建者和设计师的需求来塑造这个模型，并很高兴把这些能力直接带进他们日常工作和创作的产品中。我们首先在 Adobe、Figma Weave、Comfy 和 Unreal Engine 等平台中陆续推出集成，让用户在既有工作流中更自由地探索。

凭借空间智能、原生图层和精确的品牌控制，该模型为各领域开辟了新的创作路径——从建筑、时尚到游戏设计、字体排印乃至更广。

我们正与其中一些领域的领先创意人紧密合作，比如 [ZHA](https://www.zha.com/) 和 [Temi Coker](https://temicoker.co/)，在真实世界创意工作流中用 Nano Banana 3 进行创作。我们期待在未来几个月分享更多他们的作品。

[建筑](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana__architecture_16.9.mp4)

[nano banana 游戏](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana__game_16.9_MOxwbU4.mp4)

[Nano Banana 环境](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana__environment_16.9_7LNh1dr.mp4)

[纳米香蕉贴纸](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana__stickers_16.9_tepKU3v.mp4)

[NB 台灯](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana_lamp-print-3D-demo_1.mp4)

## 合作伙伴怎么说

我们已经看到开发者、创意平台和企业团队把 Nano Banana 3 集成进他们的产品。以下是早期合作伙伴的评价：

> Adobe Firefly 是我们的 AI 创意工作室，让创意人士可以在他们最信任的工具中直接选用业界领先的 AI 模型来完成最重要的工作，而 Gemini Nano Banana 3 延续了这一点，让创意人士在迭代式图像编辑中获得更高的准确性和一致性。
>
> —— Forest Key，Adobe Firefly 与 Agentic AI 副总裁，Adobe

> 我们的用户是在"指挥"他们的图像，因此需要一个能精确理解他们意图的模型。Nano Banana 3 的智能程度格外突出。它是我们评估过的最精准的模型之一，对创作意图、细节指令和空间关系的把握非常出色。它明白用户想创作什么，也知道该怎么塑造。
>
> —— Mor Lifshits，产品负责人，Artlist

> 大多数图像模型都只以单张漂亮图片论高下，而 ComfyUI 的标准是：能否围绕一个模型搭起一条团队管线。Google 的新图像模型两者兼备：约一分钟出真 8K 图像，编辑严格限定在蒙版之内，抠图自带真正的透明度。
>
> —— Yannik Marek，联合创始人，Comfy

> Gemini Nano Banana 3 抬高了创意工作的门槛，在一致性和空间理解上实现了一大步跨越。在 Figma Weave 中，创作者可以把图像和参考素材变成一整套写真拍摄或营销战役，把场景拆成独立图层来编辑单个元素，同时在视角和构图变化中保留关键细节。随着 AI 模型的进步，Weave 中的工作流会变得更加强大。
>
> —— Itay Schiff，创意总监，Figma Weave

> 我们一直在用客户每天实际运行的那类任务测试最新的图像模型：商品图、包装、品牌营销战役。它非常擅长守住品牌工作所依赖的那些细节，而且速度快。我们很期待把它带到 FLORA 画布上，看看创意团队能用它做出什么！
>
> —— Alex Li，创始人，Flora AI

> 如今越来越多的创意指导发生在对话里。Magnific 上的团队像给设计师下需求一样给智能体下 brief，所以图像必须贴合 brief。Google 的新图像模型让我们做到了这一点：你要的文字一字不差，同一个角色从一张图到下一张图始终如一。这正是让智能体胜任客户工作的关键。
>
> —— Omar Pera，首席产品官，Magnific（Freepik）

> Nano Banana 3 是图像编辑领域的一大步。你要求改哪里，它就只改哪里，照片的其余部分原封不动。它支持最高 8K 输出，创作者还可以对同一张图反复编辑而不损失质量。对 Picsart 的创作者来说，这意味着毫不妥协的专业级效果。
>
> —— Irina Ter-Simonyan，产品高级总监，Picsart

> 在 Pixelcut，卖家依赖大规模、快速且精准的商品视觉。Nano Banana 3 把 4K 渲染时间缩短了 30%，同时交付清晰的包装排版、对齐的前景与背景图层，以及保留 alpha 通道的编辑，让商家可以把任何抠图直接放进成品场景。
>
> —— Dominique Yahyavi，联合创始人兼 CEO，Pixelcut

> 对 KLIPY 来说，生成自带原生 alpha 透明度、表现力强的高质量贴纸尤其有价值。Nano Banana 3 带来更丰富的角色表情、动态姿势和干净的透明边缘，同时减少了后期处理的需求，让大规模为消息和社交平台创作内容变得更容易。
>
> —— Givi Beridze，CEO 兼联合创始人，Klipy

## 提供清晰的验证内容途径

随着图像模型越来越强大，我们认为必须让人们拥有判断图像是否由 AI 创建或编辑的工具。用 Nano Banana 3 生成或编辑的每张图像都带有我们不可察觉的 [SynthID 水印](https://deepmind.google/models/synthid/)和 [C2PA Content Credentials](https://blog.google/technology/ai/google-gen-ai-content-transparency-c2pa/)，可以查看一件视觉作品的来源和编辑历史。你可以直接在 Gemini 应用、Google Search 和 Chrome 中的 Gemini 里核验图像来源，或将媒体上传到 [SynthID Detector](https://synthid.com/)。

## 试用 Nano Banana 3

从今天起，Nano Banana 3 在全球陆续推出：

- **面向所有人**
  [1](#footnote-1)
  **：** 在 [Gemini 应用](https://blog.google/innovation-and-ai/products/gemini-app/nano-banana-3-gemini-app/)、[Google Search](https://blog.google/products-and-platforms/products/search/nano-banana-3-search/)和 [Gemini Notebook](https://blog.google/innovation-and-ai/products/gemini-notebook/comic) 中试用。如果你是 Google AI Pro、Ultra 或 AI Pro for Education 订阅者，还可在 [Google Pics](https://blog.google/products-and-platforms/products/workspace/nano-banana-google-pics/) 应用以及 Google Docs、Slides 和 Drive 中试用。
- **面向创意人士与设计师：** 在 [Google Flow](https://blog.google/innovation-and-ai/models-and-research/google-labs/google-flow-nano-banana-3/) 中试用，[Google AI Pro 和 Ultra 订阅者](https://one.google.com/about/google-ai-plans/#creativity)可使用更多工具；也可以在你已惯用的创意工具中试用，如 Adobe、Comfy、Figma Weave 等等。
- **面向构建者：** 在 [Google Antigravity](https://antigravity.google/blog/nano-banana-3/) 中试用，用 Gemini API 付费层构建；持有付费 API 密钥或为 Google AI Pro、Ultra 订阅者时，也可在 [Google AI Studio](https://ai.studio/nanobanana3) 中试用。
- **面向企业：** 通过 API 在 [Gemini for business](https://cloud.google.com/blog/products/ai-machine-learning/announcing-nano-banana-3) 中试用并陆续向智能体推出；在 [Google Pics](https://blog.google/products-and-platforms/products/workspace/nano-banana-google-pics/) 应用以及 Google Docs、Slides 和 Drive 中向部分 Google Workspace Business 和 Enterprise 订阅推出；并可在 [Google Ads](https://ads.google.com/aw/assetstudio) 中使用。

Nano Banana 3 把图像生成变成了真正的编辑工作流。我们期待看到用户把可能性边界推到多远。
