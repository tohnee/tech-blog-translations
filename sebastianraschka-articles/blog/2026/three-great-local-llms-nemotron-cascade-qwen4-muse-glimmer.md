---
title: "Cascade 3, Qwen4, and Muse Glimmer 1.5"
source: https://sebastianraschka.com/blog/2026/three-great-local-llms-nemotron-cascade-qwen4-muse-glimmer.html
crawled: 2026-12-25
---

# Cascade 3, Qwen4, and Muse Glimmer 1.5

Merry Christmas! There’s lots to be grateful for this year. For instance, we just got 3 great open-weight LLMs in recent weeks that run super well locally.

[![Nemotron Cascade 3 combines Mamba-2 with global attention. Qwen4 combines Gated DeltaNet with sparse attention. Muse Glimmer 1.5 uses 3 sliding-window layers for every global attention layer.](https://sebastianraschka.com/images/blog/2026/three-great-local-llms-nemotron-cascade-qwen4-muse-glimmer/figure-01-local-llm-architectures.webp)](https://sebastianraschka.com/images/blog/2026/three-great-local-llms-nemotron-cascade-qwen4-muse-glimmer/figure-01-local-llm-architectures.webp)

Figure 1. All 3 LLMs have a context window of 1,048,576 tokens. Click on the image to enlarge the architecture diagrams.

Muse, for example, even exceeds the not-so-long-ago Fable 5 on some of them (e.g., AutomationBench-AA, DeepSWE 1.1, and some others)

[![Muse Glimmer 1.5 led Claude Fable 5 on 5 of 7 benchmarks, including AutomationBench-AA (65% vs. 54%) and DeepSWE v1.1 (74.1% vs. 70%). The DeepSWE runs used different agent setups.](https://sebastianraschka.com/images/blog/2026/three-great-local-llms-nemotron-cascade-qwen4-muse-glimmer/figure-02-glimmer-vs-fable.svg)](https://sebastianraschka.com/images/blog/2026/three-great-local-llms-nemotron-cascade-qwen4-muse-glimmer/figure-02-glimmer-vs-fable.svg)

Figure 2. Glimmer scored about 11 percentage points higher on AutomationBench-AA. On Terminal-Bench 4.1, Fable 5 scored 7 percentage points higher. [Source](https://x.com/Layton_Gott/status/2134063633269403738)

Interestingly, they also follow 3 different attention paradigms:

- Nemotron: 23 Mamba-2 + 6 global attention
- Qwen4: 30 Gated DeltaNet + 10 sparse attention
- Muse Glimmer: 39 sliding-window + 13 global attention

If you are curious about how these different attention mechanisms work, I covered most of them in [A Visual Guide to Attention Variants in Modern LLMs](https://magazine.sebastianraschka.com/p/visual-attention-variants).

Benchmark performance and real-world everyday performance are different beasts, but I can say they all work relatively well (a huge leap from last year).

Hardware-wise, I ran some comparisons on llama.cpp (see below). Of course, there are tricks to make it faster (more quantization of the main model from 4 to 2 bits, quantization of the KV cache, more this and that), but overall, the takeaway is they all run well on non-crazy consumer hardware setups (here: DGX Spark in my case).

[![Estimated KV cache, measured RAM use, and speculative decoding speed on a DGX Spark. RAM includes model weights, the KV cache, any recurrent state, and temporary memory for attention and other operations. 0 refers to zero input tokens. At 1M tokens, Cascade 3 used 32.8 GiB above idle, Qwen4 used 49.1 GiB, and Glimmer 1.5 used 34.5 GiB. In separate speed tests they generated 26.3, 17.4, and 8.1 tokens per second, respectively.](https://sebastianraschka.com/images/blog/2026/three-great-local-llms-nemotron-cascade-qwen4-muse-glimmer/figure-03-dgx-spark-memory-and-speed.webp)](https://sebastianraschka.com/images/blog/2026/three-great-local-llms-nemotron-cascade-qwen4-muse-glimmer/figure-03-dgx-spark-memory-and-speed.webp)

Figure 3. I ran each 4-bit LLM once per context length on my DGX Spark and measured RAM use and generation speed separately. Why the jump to 48 tokens/s at 768K? I asked Cascade 3 for a weather report, but it kept adding rows to the weather log. It accepted 201 draft tokens, up from 122 at 512K.

Anyways, lots of progress, and lots to play with!

![](https://sebastianraschka.com/images/podcast/ahead-of-ai-to-go-400w.webp?v=20261221)
[Ahead of AI to Go](https://sebastianraschka.com/podcast/)

PS: I also just started a podcast for bite-sized technical LLM discussions you can listen to on the go :)
