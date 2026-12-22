---
title: "Updated LLM Memory Calculator"
date: 2026-12-14
source: https://sebastianraschka.com/blog/2026/updated-llm-memory-calculator.html
crawled: 2026-12-22
---

# Updated LLM Memory Calculator

Want to know how much memory an open-weight LLM uses and what you can run on your machine?

The [LLM Memory Calculator](https://sebastianraschka.com/llm-architecture-gallery/memory-calculator/) has been one of the most visited resources in my [LLM Architecture Gallery](https://sebastianraschka.com/llm-architecture-gallery/), so I gave it a visual overhaul this weekend. Now when you select a model, you also get to see its architecture diagram. I think it’s just nicer to use overall.

[![The LLM Memory Calculator estimates 28.07 GB for Qwen3.8 27B at 32K tokens with 8-bit weights and an 8-bit KV cache, 4.07 GB over a 24 GB budget.](https://sebastianraschka.com/images/blog/2026/updated-llm-memory-calculator/memory-calculator-light.webp)](https://sebastianraschka.com/llm-architecture-gallery/memory-calculator/?model=qwen3-8-27b&tokens=32768&batch=1&weight=8&kv=8&display=GB&budget=24&unit=GB)

By the way, you can also start with the GPU you have. For example, [which models fit on a 24 GB GPU at 32K tokens?](https://sebastianraschka.com/llm-architecture-gallery/memory-calculator/?model=qwen3-8b&tokens=32768&batch=1&weight=4&kv=16&budget=24&unit=GB&rank=v5_1&reserve=10#memory-rankings) I set aside 10% of the memory in this example, so that leaves 21.6 GB for the weights and KV cache.

And if you’re curious how fast a model might run, here’s a [back-of-the-envelope calculation for Qwen3 8B on my DGX Spark](https://sebastianraschka.com/llm-architecture-gallery/memory-calculator/?model=qwen3-8b&tokens=32768&batch=1&weight=4&kv=16&bandwidth=273&utilization=70#memory-speed). Try changing the context length from 32K to 4K and see what happens to the number of tokens per second.

[Substack Note](https://substack.com/@rasbt/note/c-412443352)
