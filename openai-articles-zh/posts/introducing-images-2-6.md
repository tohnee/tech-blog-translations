---
title: "Images 2.6 发布"
title_en: "Introducing Images 2.6"
date: 2026-11-04
source: https://openai.com/index/introducing-images-2-6/
crawled: 2026-12-22
translated: 2026-12-24
---

# Images 2.6 发布

> 原文：[Introducing Images 2.6](https://openai.com/index/introducing-images-2-6/) · OpenAI 博客

我们在 ChatGPT、Codex 和 API 中推出 Images 2.6，更快地把你的想法变成现实。借助它，你可以用 GIF 为图像注入动感——从让品牌吉祥物或角色动起来，到把产品图变成吸引眼球的循环动画。你也可以更快地创建精致的视觉内容，并以更高精度加以打磨——在编辑时保持角色、产品和品牌细节的一致性。

如今，全球用户每周在 ChatGPT、Codex 和 API 中创建 40 亿张图像，平均每天超过 5 亿张。

## 更快的迭代与更专业的视觉

Images 2.6 的生图速度比之前快 50%。在 API 中，我们提供 GPT-Image-2.6 Flare 和 Sunburst 供开发者选择。质量设为 low 时，Flare 最快可在六秒内生成图像。对于需要更高细节和精度的工作，GPT-Image-2.6 Sunburst 带来更高质量的图像生成，并在质量设为 medium 或 high 时提供更高的跨编辑一致性。Flare 还改进了海报、产品图等专业视觉内容的排版质量。

## 用 GIF 让想法动起来

在需要动感的时刻，GIF 为你的想法增添另一个维度。营销人员和创作者可以为活动让品牌吉祥物动起来，为社交媒体制作表情和梗图，或在视频制作前用动态故事板探索角色运动。

—— Coco Mao，OpenArt CEO 兼联合创始人

而且不需要精致的设计才能起步——哪怕一张简单的素描，也能变成视频、游戏等场景中富有表现力的动画角色。

![横线纸上用钢笔手绘的猫头鹰。](https://images.ctfassets.net/kftzwdyauwt9/7xC8whl4xN2cOTxQSLMfQ8/60b25185d53ca63f000341f0acbfba7a/owl-sketch-square.png?w=3840&q=90&fm=webp)

从个人表情到品牌吉祥物和产品视觉，GIF 为个人和企业提供了一种俏皮的沟通方式。Town 是一家打造 AI 工作助手的创业公司，它使用 API 中的 Images 2.6 探索动画角色如何为日常工作互动增添个性。

## API 中更多的创建与编辑方式

借助 Images 2.6，开发者可以更好地控制图像的创建、编辑，以及把它们带入项目下一阶段的方式。已在 ChatGPT 中提供的图像标注（image markup）登陆 API，让团队精确指出在哪里做特定修改。SVG 导出让设计可以直接用于网站、应用和印刷。

一个新的复杂度（complexity）参数让开发者调整模型为满足请求所做规划的多少，较低的设置适合快速编辑。图像质量（quality）控制视觉细节和保真度，而复杂度决定画面中放入多少内容。

—— Itay Schiff，Figma Weave 创意总监

对大多数编辑任务，我们建议使用低复杂度以获得更快的编辑，并搭配你的工作流所需的图像质量。对包含许多元素或约束的场景，可尝试 medium 或 high 的复杂度投入。

看看早期访问客户用 Images 2.6 生成的作品：

## 定价与可用性

Images 2.6 即日起在全球的 ChatGPT 和 Codex 中面向所有订阅档位提供，覆盖桌面、移动和网页。

GPT-Image-2.6 Sunburst 和 GPT-Image-2.6 Flare 已在 API 中提供。定价详情见[此处](https://developers.openai.com/api/docs/pricing#image-generation)。

关于我们针对 Images 2.6 的安全评测与防护机制的更多信息，见[系统卡片](https://deploymentsafety.openai.com/chatgpt-images-2-6)。
