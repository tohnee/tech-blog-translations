---
title: "Muse Glimmer 1.5 vs. Qwen4 on the DGX Spark"
date: 2026-12-20
source: https://sebastianraschka.com/blog/2026/muse-glimmer-1-5-vs-qwen4.html
crawled: 2026-12-22
---

# Muse Glimmer 1.5 vs. Qwen4 on the DGX Spark

Ok, that was quick! About 2 weeks ago, I mentioned that [Qwen4-35B-A3B](https://sebastianraschka.com/blog/2026/good-morning-qwen4.html) might be my next daily driver on the DGX Spark. And I think it’s already time to update that recommendation.

If you’re looking for an open-weight LLM in the 30B range, especially for coding, I’d try Meta’s [Muse Glimmer 1.5](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B) first.

I just went back to [my notes on the original Muse Glimmer](https://sebastianraschka.com/blog/2026/muse-glimmer-30b-architecture-notes.html) from August. The first item on my list was that it “only” had a 131k-token context window. Well, I can cross that one off the list. It’s now 8× as long (1,048,576 tokens).

Architecture-wise, I could pretty much reuse my old figure. Meta kept the [same text decoder architecture](https://dev.meta.ai/docs/muse-glimmer#architecture) and added a new vision encoder that also supports video. And this time around, they distilled Glimmer from Muse Wonder instead of Muse Spark.

[![Muse Glimmer 1.5 has a 1M-token context window. In each group of 4 layers, 3 use sliding-window attention and 1 uses global attention.](https://sebastianraschka.com/llm-architecture-gallery/images/architectures/muse-glimmer-1-5-30b.webp)](https://sebastianraschka.com/llm-architecture-gallery/images/architectures/muse-glimmer-1-5-30b.webp)

Figure 1. The [2 versions of Muse Glimmer](https://sebastianraschka.com/llm-architecture-gallery/?compare=muse-glimmer-30b,muse-glimmer-1-5-30b#architecture-diff-tool) use the same 52-layer architecture. Only 13 of the layers attend to the entire input. The other 39 use a sliding window of 2,048 tokens. I omitted the vision encoder here.

What caught my eye was the improvement on Terminal-Bench 4.1, a benchmark for coding agents. Glimmer went from 0.5% to 34.8%. For comparison, Qwen4-35B-A3B scored 21.2%.

Overall, Glimmer went from 6 to 31 points on the [Artificial Analysis (AA) Intelligence Index v5.1](https://artificialanalysis.ai/articles/meta-muse-glimmer-1-5). As of December 19, that’s the highest score of any open-weight LLM under 40B parameters. Qwen4-35B-A3B comes in second with 24 points.

I also updated my step plot below. I used AA’s [Progress Index](https://artificialanalysis.ai/evaluations/artificial-analysis-progress-index) here so I could include the earlier Qwen models. Back in August, Glimmer was about on par with Qwen3.6-27B. With this one update, it passed both Qwen3.8-27B and Qwen4-35B-A3B.

[![Glimmer rose from 268.1 to 323.6 on the AA Progress Index, passing Qwen4 at 305.0. The inset compares their Intelligence Index scores and average output tokens per task.](https://sebastianraschka.com/images/blog/2026/muse-glimmer-1-5-vs-qwen4/glimmer-qwen-progress.webp)](https://sebastianraschka.com/images/blog/2026/muse-glimmer-1-5-vs-qwen4/glimmer-qwen-progress.webp)

Figure 2. Each step marks a new high for that model family among the models shown. The open circles are the other releases. The table shows AA’s Intelligence Index v5.1 results at high reasoning effort for Glimmer 1.0 and xhigh for Glimmer 1.5 and Qwen4.

Now, how fast is Glimmer 1.5 on my DGX Spark? I reran the experiment from my Qwen4 post with the 4-bit (`Q4_K_M`) versions of [Glimmer 1.5](https://huggingface.co/ggml-org/Muse-Glimmer-1.5-30B-GGUF) and [Qwen4](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF).

For Qwen4, I used `--lazy-mode on` in llama.cpp. As I mentioned in [my previous post](https://sebastianraschka.com/blog/2026/good-morning-qwen4.html), this lets me leave Qwen4’s 20B-parameter n-gram table on the SSD and load only the rows I need.

[![With 512 and 4,096 input tokens, Glimmer generated 11.8 and 11.6 tokens per second, respectively. Qwen4 with lazy mode on generated 54.6 and 54.1. Qwen4 also processed prompts more than twice as fast.](https://sebastianraschka.com/images/blog/2026/muse-glimmer-1-5-vs-qwen4/dgx-spark-throughput.webp)](https://sebastianraschka.com/images/blog/2026/muse-glimmer-1-5-vs-qwen4/dgx-spark-throughput.webp)

Figure 3. Prompt processing (left) and text generation (right) on my DGX Spark. Each bar shows the median of 5 runs after a warmup, with 256 output tokens per run. I used [llama.cpp b12977](https://github.com/ggml-org/llama.cpp/releases/tag/b12977) with an 8,192-token context window, a 16-bit KV cache, and one request at a time.

With a 4,096-token prompt, I got 54.1 tokens/s for Qwen4 vs. 11.6 tokens/s for Glimmer.

Why is Qwen4 so much faster even though it’s the larger model? Glimmer is a dense 30B model. [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) is a mixture-of-experts model, and the A3B in the name means that only 3B parameters are active per token.

And how much memory do the 2 models use? For comparison, I also ran Qwen4 with lazy mode turned off.

[![Glimmer used 19.4 GiB and took 26.1 seconds. Qwen4 used 21.8 GiB and took 6.4 seconds with lazy mode on, compared with 32.5 GiB and 6.3 seconds with it off.](https://sebastianraschka.com/images/blog/2026/muse-glimmer-1-5-vs-qwen4/dgx-spark-memory.webp)](https://sebastianraschka.com/images/blog/2026/muse-glimmer-1-5-vs-qwen4/dgx-spark-memory.webp)

Figure 4. I sampled unified memory every 0.1 seconds and plotted the peak above the Spark’s idle baseline (left). On the right is the median time it took to process 4,096 input tokens and generate 256 tokens. I ran each experiment 5 times.

If we include the time it took to process the prompt, Qwen4 was about 4× as fast as Glimmer (6.4 seconds with lazy mode on vs. 26.1 seconds).

So yeah, memory-wise, Muse and Qwen4 use about the same (assuming you use lazy mode to offload the n-gram table). More on that in [my other write-up](https://sebastianraschka.com/blog/2026/good-morning-qwen4.html).

## Speculative decoding update

I ran the experiments above without speculative decoding (`--spec-type none` in llama.cpp). So, how much of the speed difference in Figure 3 is left if we turn it on for both models?

The idea behind speculative decoding is to draft several tokens and have the LLM check them in a single forward pass. For example, if the LLM agrees with the first 2 tokens but disagrees with the 3rd, we keep the first 2 and use the LLM’s prediction for the 3rd.

Now, where do the draft tokens come from?

- Meta trained a separate draft model, [DFlash-2](https://dev.meta.ai/docs/muse-glimmer/spec-decode), specifically for Glimmer 1.5. I used Meta’s recommended settings to draft up to 15 tokens in parallel.  
  `--spec-type draft-dflash2` `--spec-draft-n-max 15`
- Qwen4 already has a [multi-token prediction (MTP) layer](https://sebastianraschka.com/llm-architecture-gallery/mtp/). I used the [updated weights](https://huggingface.co/Qwen/Qwen4-35B-A3B) for this layer to draft up to 3 tokens in succession, as in [Hugging Face’s llama.cpp example](https://huggingface.co/blog/qwen4#llamacpp).  
  `--spec-type draft-mtp` `--spec-draft-n-max 3`

I illustrated MTP and DFlash side by side in [Section 15 of *How US and Chinese LLMs Build on Each Other*](https://magazine.sebastianraschka.com/p/how-us-and-chinese-llms-build-on#%C2%A715-dflash-and-parallel-speculative-decoding).

For the comparisons below, I reran each model with speculative decoding off and on. I loaded the matching 4-bit (`Q4_0`) draft weights via `--spec-draft-model` and kept `--lazy-mode on` for Qwen4 in both cases.

I asked each model to summarize synthetic weather station readings and used greedy decoding to generate 256 tokens per run. As in Figures 3 and 4, I report the median generation speed and the highest memory use above the Spark’s idle baseline across 5 runs after a warmup.

### Muse Glimmer 1.5 with and without DFlash-2

With 512 input tokens, Glimmer went from 11.7 tokens/s without DFlash-2 to 43.4 tokens/s with it. So, I got 3.7× as many tokens per second (43.4 ÷ 11.7).

And how much extra memory did I need to run DFlash-2 alongside Glimmer? 2.6 GiB (22.0 vs. 19.4 GiB).

| DFlash-2 | Tokens/s | Speedvs. off | Peak RAM |
| --- | --- | --- | --- |
| 512 input tokens | | | |
| --- | --- | --- | --- |
| Off | 11.7 | 1.0× | 19.4 GiB |
| On | 43.4 | 3.7× | 22.0 GiB |
| 4,096 input tokens | | | |
| --- | --- | --- | --- |
| Off | 11.6 | 1.0× | 19.5 GiB |
| On | 27.9 | 2.4× | 22.0 GiB |

The speedup depends on how many draft tokens the LLM accepts in a row. Take the 5 runs with 512 input tokens, for example. In the slowest run (36.0 tokens/s), Glimmer accepted 192 of the 256 output tokens from DFlash-2. In the fastest one (77.7 tokens/s), it accepted 226.

### Qwen4 with and without MTP

Here, I used Qwen4’s own generation speed with MTP turned off as the 1× baseline. With 4,096 input tokens, Qwen4 generated 1.6× as many tokens per second with MTP and used an extra 1.4 GiB of memory.

| MTP | Tokens/s | Speedvs. off | Peak RAM |
| --- | --- | --- | --- |
| 512 input tokens | | | |
| --- | --- | --- | --- |
| Off | 55.1 | 1.0× | 21.8 GiB |
| On | 106.7 | 1.9× | 23.2 GiB |
| 4,096 input tokens | | | |
| --- | --- | --- | --- |
| Off | 54.4 | 1.0× | 21.8 GiB |
| On | 88.7 | 1.6× | 23.2 GiB |

### Muse Glimmer 1.5 vs. Qwen4 with speculative decoding

Now, how does Glimmer with DFlash-2 compare to Qwen4 with MTP? In this last table, 1× is Glimmer’s generation speed with DFlash-2 at the same prompt length.

| Model | Tokens/s | Speedvs. Glimmer | Peak RAM |
| --- | --- | --- | --- |
| 512 input tokens | | | |
| --- | --- | --- | --- |
| Glimmer 1.5 | 43.4 | 1.0× | 22.0 GiB |
| Qwen4 | 106.7 | 2.5× | 23.2 GiB |
| 4,096 input tokens | | | |
| --- | --- | --- | --- |
| Glimmer 1.5 | 27.9 | 1.0× | 22.0 GiB |
| Qwen4 | 88.7 | 3.2× | 23.2 GiB |

So, Glimmer benefited more from speculative decoding. With 4,096 input tokens, Qwen4 was still 3.2× as fast at generating text, down from 4.7×. It used about 1.2 GiB more memory than Glimmer.

For the same 4,096-token prompts, turning on speculative decoding cut the total time (including prompt processing) from 26.3 to 13.4 seconds for Glimmer and from 6.4 to 4.7 seconds for Qwen4.

As a side note, I kept the output length fixed at 256 tokens, but even with greedy decoding, I got identical text with speculative decoding off and on in only 3 of the 20 comparisons.
