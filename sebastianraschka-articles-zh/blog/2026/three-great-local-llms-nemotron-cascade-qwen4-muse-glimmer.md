---
title: "Cascade 3、Qwen4 与 Muse Glimmer 1.5"
title_en: "Cascade 3, Qwen4, and Muse Glimmer 1.5"
source: https://sebastianraschka.com/blog/2026/three-great-local-llms-nemotron-cascade-qwen4-muse-glimmer.html
crawled: 2026-12-25
translated: 2026-12-25
---

# Cascade 3、Qwen4 与 Muse Glimmer 1.5

> 原文：[Cascade 3, Qwen4, and Muse Glimmer 1.5](https://sebastianraschka.com/blog/2026/three-great-local-llms-nemotron-cascade-qwen4-muse-glimmer.html) · Sebastian Raschka

圣诞快乐！今年有很多值得感恩的事。比如，最近几周我们刚迎来了 3 个可以在本地跑得非常顺畅的优秀开放权重 LLM。

[![Nemotron Cascade 3 将 Mamba-2 与全局注意力结合。Qwen4 将 Gated DeltaNet 与稀疏注意力结合。Muse Glimmer 1.5 每 3 层滑动窗口注意力对应 1 层全局注意力。](https://sebastianraschka.com/images/blog/2026/three-great-local-llms-nemotron-cascade-qwen4-muse-glimmer/figure-01-local-llm-architectures.webp)](https://sebastianraschka.com/images/blog/2026/three-great-local-llms-nemotron-cascade-qwen4-muse-glimmer/figure-01-local-llm-architectures.webp)

图 1. 这 3 个 LLM 的上下文窗口都是 1,048,576 token。点击图片可放大架构图。

以 Muse 为例，它在其中一些基准上甚至超过了没发布多久的 Fable 5（例如 AutomationBench-AA、DeepSWE 1.1 等）。

[![Muse Glimmer 1.5 在 7 项基准中的 5 项上领先 Claude Fable 5，包括 AutomationBench-AA（65% 对 54%）和 DeepSWE v1.1（74.1% 对 70%）。DeepSWE 运行使用了不同的智能体设置。](https://sebastianraschka.com/images/blog/2026/three-great-local-llms-nemotron-cascade-qwen4-muse-glimmer/figure-02-glimmer-vs-fable.svg)](https://sebastianraschka.com/images/blog/2026/three-great-local-llms-nemotron-cascade-qwen4-muse-glimmer/figure-02-glimmer-vs-fable.svg)

图 2. Glimmer 在 AutomationBench-AA 上高出约 11 个百分点。在 Terminal-Bench 4.1 上，Fable 5 高出 7 个百分点。[来源](https://x.com/Layton_Gott/status/2134063633269403738)

有意思的是，它们还分别遵循 3 种不同的注意力范式：

- Nemotron：23 层 Mamba-2 + 6 层全局注意力
- Qwen4：30 层 Gated DeltaNet + 10 层稀疏注意力
- Muse Glimmer：39 层滑动窗口 + 13 层全局注意力

如果你好奇这些不同的注意力机制是如何工作的，我在[《现代 LLM 中注意力变体的可视化指南》](https://magazine.sebastianraschka.com/p/visual-attention-variants)里讲过其中的大多数。

基准成绩和日常真实使用是两回事，不过我可以说它们都表现得相当不错（比去年是一大飞跃）。

硬件方面，我在 llama.cpp 上做了一些对比（见下文）。当然，还有让它更快的技巧（把主模型从 4-bit 量化到 2-bit、对 KV 缓存做量化、诸如此类），但总体结论是：它们都能在不算夸张的消费级硬件上流畅运行（我这里用的是 DGX Spark）。

[![DGX Spark 上估算的 KV 缓存、实测内存占用与投机解码速度。内存包括模型权重、KV 缓存、循环状态，以及注意力和其它操作的临时内存。0 指零个输入 token。在 1M token 时，Cascade 3 超出空闲状态 32.8 GiB，Qwen4 为 49.1 GiB，Glimmer 1.5 为 34.5 GiB。在单独的速度测试中，它们的生成速度分别为每秒 26.3、17.4 和 8.1 个 token。](https://sebastianraschka.com/images/blog/2026/three-great-local-llms-nemotron-cascade-qwen4-muse-glimmer/figure-03-dgx-spark-memory-and-speed.webp)](https://sebastianraschka.com/images/blog/2026/three-great-local-llms-nemotron-cascade-qwen4-muse-glimmer/figure-03-dgx-spark-memory-and-speed.webp)

图 3. 我在 DGX Spark 上对每个上下文长度各运行一次 4-bit LLM，分别测量内存占用和生成速度。为什么 768K 时会跳到 48 token/s？我让 Cascade 3 写一份天气报告，但它不停地往天气日志里加行。它接受了 201 个草稿 token，高于 512K 时的 122 个。

总之，进步很多，可玩的东西也很多！

![](https://sebastianraschka.com/images/podcast/ahead-of-ai-to-go-400w.webp?v=20261221)
[Ahead of AI to Go](https://sebastianraschka.com/podcast/)

附：我还刚开始做一档播客，专讲可以路上听的小体量 LLM 技术话题 :)
