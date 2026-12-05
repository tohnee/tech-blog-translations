---
title: "Good morning, Qwen4! What a week!"
source: https://sebastianraschka.com/blog/2026/good-morning-qwen4.html
crawled: 2026-12-05
---

# Good morning, Qwen4! What a week!

Like Qwen3.6-35B-A3B, Qwen4 uses Gated DeltaNet in 30 of its 40 layers. In the other 10, Qwen4 moved from full gated attention to Qwen Sparse Attention (QSA).

Sure, Qwen3.8-Flash-Next used this architecture design previously, but Qwen4 now brings that more experimental design to a nice, compact 35B model (down from 125B in Flash-Next).

Btw, the 35B may be a bit misleading as it uses a 20B n-gram table and you get about 55B for the core and embeddings.

[![Qwen4 scores 300.7 on the Progress Index. Beside its architecture diagram, a DGX Spark chart shows 54.5 output tokens/s for Qwen4 and 11.4 for Qwen3.8-27B.](https://sebastianraschka.com/images/blog/2026/good-morning-qwen4/qwen4-architecture-and-benchmarks.webp)](https://sebastianraschka.com/images/blog/2026/good-morning-qwen4/qwen4-architecture-and-benchmarks.webp)

The DGX Spark chart shows decoding speed and peak RAM above idle for 4,096 input tokens and 256 output tokens. Click the figure to enlarge it.

I just ran Qwen4 and the good old dense Qwen3.8-27B on my DGX Spark using llama.cpp for some comparisons (8K context and 4-bit `Q4_K_M` weights).

- Qwen4 generated about 55 tokens/s versus 11.5 for Qwen3.8-27B. That’s 4.8x as fast.
- It processed prompts 2.5x as fast.
- Peak RAM was 32.5 GiB for Qwen4 and 20.2 GiB for Qwen3.8-27B.

I also compared Qwen3.6-35B-A3B (no n-gram table) with Qwen4-35B-A3B using the same 4-bit settings on my DGX Spark. Qwen4 used about 12 GiB more memory, and the gap was already there before I sent a prompt.

| Model | Loaded and idle | Peak during inference |
| --- | --- | --- |
| Qwen4-35B-A3B | 32.0 GiB | 32.5 GiB |
| Qwen3.6-35B-A3B | 20.4 GiB | 20.8 GiB |

Each model ran on its own. The numbers show unified memory used above the Spark’s idle baseline. [Original screenshot](https://sebastianraschka.com/images/blog/2026/good-morning-qwen4/dgx-spark-memory-qwen4-vs-qwen36.png)

Most of those extra 12 GiB come from Qwen4’s 20B-parameter n-gram table. I tried `--lazy-mode on` in llama.cpp to leave the table on the Spark’s SSD and load rows as needed. This saved 10.9 GiB of peak RAM. Generation was 5% slower with a 512-token prompt and 3.5% slower with a 4,096-token prompt.

| Metric | Lazy off | Lazy on | Change |
| --- | --- | --- | --- |
| Unified RAM (GiB) | | | |
| --- | --- | --- | --- |
| Loaded and idle | 32.0 | 21.2 | −10.8 |
| Inference peak | 32.7 | 21.8 | −10.9 |
| 512-token input (tokens/s) | | | |
| --- | --- | --- | --- |
| Prompt processing | 1,867 | 1,814 | −2.9% |
| Generation | 57.5 | 54.7 | −5.0% |
| 4,096-token input (tokens/s) | | | |
| --- | --- | --- | --- |
| Prompt processing | 2,432 | 2,413 | −0.8% |
| Generation | 56.8 | 54.8 | −3.5% |

I tested Qwen4-35B-A3B at `Q4_K_M` on one DGX Spark. Speeds are medians of six warm runs per setting and prompt length, with 256 tokens generated per run. The 32.7 GiB peak came from a separate Python prompt. [Original lazy-mode screenshot](https://sebastianraschka.com/images/blog/2026/good-morning-qwen4/dgx-spark-qwen4-lazy-mode.png)

Qwen4-35B-A3B has only been out a day, but it might be my next daily driver when it comes to local models on the DGX Spark.

As always, for more info and higher-res figures, see my [LLM gallery](https://sebastianraschka.com/llm-architecture-gallery/).

Originally posted on [Substack Notes](https://substack.com/profile/27393275-sebastian-raschka-phd/note/c-404069493).
