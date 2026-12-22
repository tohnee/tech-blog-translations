---
title: "更新的 LLM 显存计算器"
title_en: "Updated LLM Memory Calculator"
date: 2026-12-14
source: https://sebastianraschka.com/blog/2026/updated-llm-memory-calculator.html
crawled: 2026-12-22
translated: 2026-12-22
---

# 更新的 LLM 显存计算器

> 原文：[Updated LLM Memory Calculator](https://sebastianraschka.com/blog/2026/updated-llm-memory-calculator.html) · Sebastian Raschka

想知道一个开放权重 LLM 要用多少显存、你的机器能跑什么吗？

[LLM 显存计算器](https://sebastianraschka.com/llm-architecture-gallery/memory-calculator/)一直是我的 [LLM Architecture Gallery](https://sebastianraschka.com/llm-architecture-gallery/) 里访问量最高的资源之一，所以这个周末我给它做了一次外观翻新。现在选中一个模型时，你还能看到它的架构图。我觉得整体用起来舒服多了。

[![LLM 显存计算器估算 Qwen3.8 27B 在 32K token、8-bit 权重和 8-bit KV 缓存下需要 28.07 GB，超出 24 GB 预算 4.07 GB。](https://sebastianraschka.com/images/blog/2026/updated-llm-memory-calculator/memory-calculator-light.webp)](https://sebastianraschka.com/llm-architecture-gallery/memory-calculator/?model=qwen3-8-27b&tokens=32768&batch=1&weight=8&kv=8&display=GB&budget=24&unit=GB)

顺便说一句，你也可以从手头的 GPU 出发。比如，[哪些模型能在 24 GB GPU 上以 32K token 跑起来？](https://sebastianraschka.com/llm-architecture-gallery/memory-calculator/?model=qwen3-8b&tokens=32768&batch=1&weight=4&kv=16&budget=24&unit=GB&rank=v5_1&reserve=10#memory-rankings)在这个例子里我预留了 10% 的显存，这样留给权重和 KV 缓存的就是 21.6 GB。

如果你好奇一个模型能跑多快，这里有一个[针对我 DGX Spark 上 Qwen3 8B 的粗略估算](https://sebastianraschka.com/llm-architecture-gallery/memory-calculator/?model=qwen3-8b&tokens=32768&batch=1&weight=4&kv=16&bandwidth=273&utilization=70#memory-speed)。试试把上下文长度从 32K 改成 4K，看看每秒 token 数会发生什么。

[Substack 笔记](https://substack.com/@rasbt/note/c-412443352)
