---
title: "H3 家族：模型、社区与下一步"
date: 2026-11-26
source: https://minimax.io/blog/minimax-h3-family
crawled: 2026-11-27
title_en: "The H3 Family: Models, Community, and What's Next"
translated: 2026-11-27
---

# H3 家族：模型、社区与下一步

> 原文：[The H3 Family: Models, Community, and What's Next](https://minimax.io/blog/minimax-h3-family) · MiniMax

2026-11-26

H3 Family

开放，是把一项技术变成一个生态的关键。少数有天赋的人可以发明一项技术、造出一个工具，但只有当人们分享自己的成果、作为一个网络协同工作时，创造力才能蓬勃生长，并改变我们的生活方式。

AI 生态始于开源。**在我们开源 MiniMax H3 后的 100 天里，开发者们把一个 H3 变成了 1,472 个衍生模型，对应 1,472 种不同的需求与用途。这些模型累计下载量已超过 1.48 亿次，平均每秒超过 17 次下载。**新的衍生模型还在不断出现。

H3 为爱好者、开发者与企业提供了一个共同的起点。NVIDIA、腾讯、阿里巴巴等领先科技公司都出于各自的目的训练了自己的 H3 版本；fal、Suno、HeyGen、Pika、Creatify 等 AI 应用与平台领军者，以及麻省理工学院（MIT）、新加坡国立大学、香港理工大学的研究团队也是如此。目前已有十余家全球领先企业与 MiniMax 达成授权合作，正在用 H3 强化电商、游戏、影视、动漫、短剧、工业设计等领域的生产工作流。

今天，我们推出 H3 家族（H3 Family），包括旗舰级的 H3 与 H3-Image 系列，以及一系列扩展模型。旗舰模型与部分扩展模型已可直接通过 MiniMax 开放平台、MiniMax Code 等平台使用。

我们将持续开源我们的工作，并支持开发者基于 H3 系列进行创作。我们希望与大家一起，构建 AI 时代多模态创作的标志性社区之一。感谢每一位用户与开发者的信任、想法与付出。

## 旗舰模型

**更强的能力、更快的速度、更多的选择**

### MiniMax H3

高端商业制作，画质优先

2K 或 768P 输出，每秒 $0.08 起

[](https://filecdn.minimax.chat/public/h3-family-01-1795536000000-1795533544734.mp4)

哪怕想法还很模糊，你也可以告诉 H3 你希望一个场景给人什么样的感受。它能理解广告中的极简格调、电影中的神秘与宿命感，或动画中的东方美学。它能分辨一个角色是愤怒、是委屈、还是无法接受事情的结局，并以贴合角色的方式推动故事，最高以 2K 渲染呈现。

H3 还能在一连串精细编辑中严格遵循指令。你可以替换人物、一件衣服或一个物体，也可以改变镜头中某一处的光影，其余画面保持原样，供你继续打磨。

### MiniMax H3-Highspeed

日常商业制作与大规模量产的首选

768P 或 480P 输出，每秒 $0.04 起

[](https://filecdn.minimax.chat/public/h3-family-02-1795536000000-1795533544834.mp4)

H3-Highspeed 在速度与成本之间取得平衡，同时保有日常制作所需的质量与可靠性。生成一段 5 秒的短片平均只需约 11 秒；15 秒以内的短片，从提示词到成片不超过一分钟。模型支持最长 30 秒的短片。

我们与合作伙伴一起压低了推理成本。电商、游戏、动态图形与实拍广告团队常常需要稳定、大批量的素材供给。H3-Highspeed 能以更低的成本批量产出，同时保持质量——就像日常工作中一位可以信赖的同事。

### MiniMax H3-Lite

更低成本的试错方式

768P 或 480P 输出，每秒 $0.025 起

[](https://filecdn.minimax.chat/public/h3-family-03-1795536000000-1795533538353.mp4)

在某些硬件上，H3-Lite 生成一段 5 秒的 768P 短片约需 8 秒，该短片的视频输出成本约 $0.20，大批量使用价格更低。

H3-Lite 的速度与低成本让高效工作更容易。项目早期，你可以用更少的时间与金钱测试多个创意、比较结果、选定方向。它也非常适合批量生产重复性的商业素材，比如同一产品在不同场景下的数十条广告，或不同角色演绎相似剧情。

### MiniMax H3-Image

生成快、画质高、指令遵循紧

图像输出价格为每百万 token $3.80

![MiniMax H3-Image example](https://filecdn.minimax.chat/public/h3-family-04-1795536000000-1795533542661.gif)

H3-Image 生成的图像细节丰富、真实、质量高，指令遵循能力超过所有其他开源模型，并支持最多 16 张参考图。性价比同样出色：以主流模型 150% 到 200% 的速度、50% 到 70% 的价格生成图像。

### MiniMax H3-Image Highspeed

10 秒生成 4K 图像

图像输出价格为每百万 token $7.60

![MiniMax H3-Image Highspeed example](https://filecdn.minimax.chat/public/h3-family-05-1795536000000-1795533544520.webp?x-oss-process=image/format,webp)![MiniMax H3-Image Highspeed example](https://filecdn.minimax.chat/public/h3-family-06-1795536000000-1795533546125.webp?x-oss-process=image/format,webp)![MiniMax H3-Image Highspeed example](https://filecdn.minimax.chat/public/h3-family-07-1795536000000-1795533546802.webp?x-oss-process=image/format,webp)![MiniMax H3-Image Highspeed example](https://filecdn.minimax.chat/public/h3-family-08-1795536000000-1795533536179.webp?x-oss-process=image/format,webp)![MiniMax H3-Image Highspeed example](https://filecdn.minimax.chat/public/h3-family-09-1795536000000-1795533546808.webp?x-oss-process=image/format,webp)![MiniMax H3-Image Highspeed example](https://filecdn.minimax.chat/public/h3-family-10-1795536000000-1795533547364.webp?x-oss-process=image/format,webp)

在 Highspeed 模式下，H3-Image 最快可在 10 秒内生成一张 4K 图像，速度达到同档主流模型的 3 到 4 倍，让 4K 成为日常工作的实用选择。

## 扩展模型

**面向专门需求的选择**

### fal: H3 Max

[](https://filecdn.minimax.chat/public/h3-family-11-1795536000000-1795533554928.mp4)

来源：fal 官网

H3 Max 生成一段 5 秒的 768P 短片不到 3 秒。训练时特别注重提示词遵循，因此这个模型既快，又能切实响应你的要求。

### fal: H3-Max Turbo

[](https://filecdn.minimax.chat/public/h3-family-12-1795536000000-1795533553263.mp4)

来源：fal 官网

H3-Max Turbo 的视频生成速度是 H3 Max 的两倍，让实时交互、虚拟试穿、不间断直播与推理解谜游戏成为可能。它可能还有我们尚未想到的更多用法。

### MachGen: MiniMax H3

[](https://filecdn.minimax.chat/public/h3-family-13-1795536000000-1795533551313.mp4)

来源：MachGen 官网

借助 MachGen 的托管模型，你可以更快预览结果，并用自己的 LoRA 控制视觉风格。

### Nunchux AI: MiniMax-H3-Fast (Radical Speed)

![Nunchux AI: MiniMax-H3-Fast (Radical Speed) example](https://filecdn.minimax.chat/public/h3-family-14-1795536000000-1795533557931.gif)

来源：Nunchux AI 官网

Nunchux AI 与硬件合作伙伴一起对该模型做了优化。它生成一段 15 秒的 768P 短片约需 6.5 秒，非常适合需要反复尝试与修改的创作工作。

### RunningHub: MiniMax H3 RH

[](https://filecdn.minimax.chat/public/h3-family-15-1795536000000-1795533570858.mp4)

来源：RunningHub 官网

MiniMax H3 RH 非常适合短剧、动漫番剧与电商。它的强项是连续性：即使是一镜到底的长镜头、复杂场景，也能保持角色、场景与剧情的一致。

### HeyGen: Video 1

[](https://filecdn.minimax.chat/public/h3-family-16-1795536000000-1795533607259.mp4)

来源：HeyGen 官网

AI 数字人是 HeyGen 最大的业务，因此团队格外重视电商等应用场景。Video 1 可以一次生成最长 30 秒的完整视频，包含画面、对话与音效。

### Utopai Studios: Utopai X

![Utopai Studios: Utopai X example](https://filecdn.minimax.chat/public/h3-family-17-1795536000000-1795533569390.gif)

来源：Utopai Studios 官网

Utopai Studios 团队在电影制片厂内部开发了 Utopai X，专为影视创作者打造，重点保证光影与运动符合物理规律。

### Suno: H3 Move

[](https://filecdn.minimax.chat/public/h3-family-18-1795536000000-1795533584896.mp4)

来源：Suno 官网

全球领先的 AI 音乐平台 Suno 专为音乐视频开发了 H3 Move。它能依据歌曲的风格与歌词，生成口型与歌曲精确对齐的表演，或优雅、另类、空灵、现代风格的 MV。

### Creatify: Boreal-H3

[](https://filecdn.minimax.chat/public/h3-family-19-1795536000000-1795533573849.mp4)

来源：Creatify 官网

Creatify 专为电商广告训练了 Boreal-H3。它格外关注画面中的产品、产品的使用效果，以及出镜模特的外形与口音。

### Pika: H3 Flex

![Pika: H3 Flex example](https://filecdn.minimax.chat/public/h3-family-20-1795536000000-1795533581456.gif)

来源：Pika 官网

Pika H3 Flex 只需六步即可生成视频，并让创作者精细控制运镜、动作与音效。非常适合制作广告或短片的人。

### LightX2V / ModelTC: MiniMax-H3 Turbo

![LightX2V / ModelTC: MiniMax-H3 Turbo example](https://filecdn.minimax.chat/public/h3-family-21-1795536000000-1795533588917.gif)

来源：LightX2V / ModelTC 官方模型页

MiniMax-H3 Turbo 把视频生成缩减到四步或八步，并可在本地运行。它专为拥有自有部署环境、希望等待时间更短的专业用户而设计。

### Akatz Labs: Character Swap V1.5

![Akatz Labs: Character Swap V1.5 example](https://filecdn.minimax.chat/public/h3-family-22-1795536000000-1795533596097.gif)

来源：Akatz Labs 官方模型页

Akatz Labs 基于 H3 改进了替换画面中单个元素的能力。Character Swap 主要为一件事而设计：选定要替换的人物，参考角色便会做出原人物的动作与表情，场景其余部分保持不变。

这些第三方与社区模型各有千秋，在各自的特定任务上表现出色。

以上模型均可通过 MiniMax 开放平台 API 使用。H3 家族页面展示了更多人们用 H3 构建的作品示例。

在 <https://www.minimax.io/h3-family> 探索 H3 家族

MiniMax 开放平台定价见 <https://platform.minimax.io/docs/pricing/overview#h3-series-extended-models>

当一个 H3 长成 H3 家族，我们看到的是一项新技术如何与其用户及他们的作品共同进化。H3 家族正是从这些经历与大家分享的反馈中生长出来的。

我们将继续欢迎基于 H3 的衍生模型加入 H3 家族。这项合作向全球的开发者与企业开放。如果你对 AI 数字人、影视、电商、游戏或其他领域的视频生成有新想法，欢迎在 H3 上构建定制模型。想成为合作伙伴，请填写 <https://platform.minimax.cn/console/contact> 的申请表。你也可以在我们的讨论群或其他渠道分享你的想法与需求，参与 H3 社区。

我们会继续开源模型、打磨工具，让个人更容易表达创意，让团队与行业更高效地解决真实的业务问题，也让更多人随着多模态 AI 开源社区的成长而受益。

在万维网诞生 25 周年之际，其发明者 Tim Berners-Lee 博士用一句话总结了他对其未来的期望：“What you create is limited only by your imagination.”（你所创造的，只受想象力限制。）

我们期待与用户一起打造创作的工具。愿技术、开放与想象力，带我们走向更广阔的世界，并最终抵达 AGI。

Intelligence with Everyone.
