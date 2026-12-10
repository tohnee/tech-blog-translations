---
title: "Gemini Notebook 提升回答质量"
title_en: "Raising the bar on quality in Gemini Notebook"
source: https://blog.google/innovation-and-ai/products/gemini-notebook/better-quality-speed-gemini-notebook/
site: google-blog
date: 2026-12-09
authors: Anuja Agrawal
crawled: 2026-12-10
translated: 2026-12-10
---

# Gemini Notebook 提升回答质量

> 原文：[Raising the bar on quality in Gemini Notebook](https://blog.google/innovation-and-ai/products/gemini-notebook/better-quality-speed-gemini-notebook/) · Google 博客

[Gemini Notebook](https://notebook.google.com/?e=0%3Fht%3Dpt) 旨在给出清晰、可信的答案。过去几周，我们陆续升级了 Gemini Notebook 的聊天功能，让复杂研究更精准、更快，也更易于控制。这些更新以最新的 [Gemini 4](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-hydrogen/) 推理模型为核心，现已面向所有 Google AI 订阅用户开放。

## 得到更准确、可核实的答案

实际研究很少能用一条提示词完成。如今，Notebook 能更可靠地综合多份文档、处理复杂数据并进行分步推理。

- **推理能力和引用质量提升。** NotebookBench 是一项覆盖日常工作和学习情境的评估。与 Gemini 3 相比，Gemini 4 的输出在近 10 次中的 9 次更受偏好。同时，幻觉总量下降了 93%，整体引用准确率提高，引用频次增加了 21%。
- **信息检索能力增强。** 对于复杂问题，面对最多包含 600 个来源的大型笔记本，Notebook 能更好地把提示词拆成有针对性的查询、评估各项结果，并将回答合并。升级后，被用户标记为没有帮助的回复比例下降了 33%。
- **数学计算和数据检索更准确。** 处理电子表格、预算或计算任务时，Notebook 编写并运行自定义代码的可靠性约为原来的两倍，可直接从来源中计算总数、平均值与趋势。聊天中的表格、代码块、数学公式和从右到左书写的语言现在也能更清晰地显示。
- **长会话更能保持上下文。** 在长时间的多轮聊天中，Notebook 可以更有效地管理上下文。即使回答中途断网，或者关闭浏览器、笔记本电脑或应用，任务也会在后台自动完成。返回时即可看到答案。

![Gemini 4 在 Gemini Notebook 中近 10 次中的 9 次更受偏好，学习、工作和日常任务的偏好率分别为 92%、89% 和 88%。重大事实错误减少 100%，事实不准确和引用归属错误减少 93%。](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/02_Quality_Preference_and_Accura.width-1200.format-webp.webp)

## 缩短等待答案的时间

更深层的推理也能更快作答。与以前的版本相比，Gemini 4 完成回答的速度提高了 13%，复杂查询的完成速度提高了 33% 以上。这些改进让 Notebook 聊天的响应更加迅速。

接下来几周，我们还将把 [Gemini Decisions API](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/) 接入 Gemini Notebook 聊天。该 API 自动把简单的追问路由到更快的计算路径，把更深度的推理留给最复杂的提示词。在内部测试中，这种方式使许多查询的初始答案呈现速度最高可提高 40%。

![Gemini Notebook 的速度提升。Gemini 4 目前常见问题的作答速度提高 13%，复杂查询提高 33%，首个响应的速度接下来将提高 40%。](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/03_Speed_Stopwatch_Arcs_2400x135.width-1200.format-webp_ZHkiXXn.webp)

## 控制 Notebook 在哪些来源中搜索

不同项目需要设定不同的搜索边界。除了改进大型笔记本中的多步搜索，你现在还能更精确地控制 Notebook 到哪里寻找答案。

- **让聊天专注于笔记本中的材料。** 新的控制项允许彻底关闭聊天中的网页搜索，以便在需要时严格根据你提供的来源回答。即使启用了网页搜索，Notebook 也只会在你明确要求时搜索网页。
- **将你的文件与可信参考资料结合。** 查找权威背景资料时，可以利用 [Expert Intelligence](https://blog.google/innovation-and-ai/products/gemini-notebook/new-access-textbooks/) 查阅 300 本开放教材，主题涵盖代数到世界史。

[搜索范围控制演示](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/04_Source_Control_LaunchVideo_v8_1080p30_wMY07Ka.mp4)

Gemini Notebook 的聊天质量与速度升级正逐步向 Google AI 订阅用户开放。所有用户均可使用网页搜索控制项，并将在接下来几周获得 Gemini Decisions API 带来的更快路由。下一个项目可以在 [notebook.google](https://notebook.google/) 试用这些功能。
