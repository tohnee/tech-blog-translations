---
title: "Mistral 5 Architecture Notes"
date: 2026-12-18
source: https://sebastianraschka.com/blog/2026/mistral-5-architecture-notes.html
crawled: 2026-12-22
---

# Mistral 5 Architecture Notes

What a week (again)! Just 3 days after [DeepSeek-V4.1-Flash-1214](https://sebastianraschka.com/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash.html) came out, Mistral [released two models](https://mistral.ai/news/mistral-5/) in their new Mistral 5 series, [Mistral 5 Flash (422B-A24B)](https://huggingface.co/mistralai/NemoChonk-Flash-422B-A24B-Preview) and a smaller [Mistral 5 Nano (95B-A7B)](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview).

I added both models to my [LLM Architecture Gallery](https://sebastianraschka.com/llm-architecture-gallery/?compare=mistral-5-flash-preview-422b-a24b,mistral-5-nano-preview-95b-a7b#architecture-diff-tool). Let’s take a look at the larger one first.

[![Mistral 5 Flash has 52 decoder blocks with 40 Gated DeltaProduct layers and 12 sparse multi-query attention layers. The routed experts use a shortcut.](https://sebastianraschka.com/llm-architecture-gallery/images/architectures/mistral-5-flash-preview-422b-a24b.webp)](https://sebastianraschka.com/llm-architecture-gallery/images/architectures/mistral-5-flash-preview-422b-a24b.webp)

Figure 1. [Mistral 5 Flash Preview](https://sebastianraschka.com/llm-architecture-gallery/models/mistral-5-flash-preview-422b-a24b/). Of the 422B parameters, about 24B are active for each token. I omitted the vision encoder and the multi-token prediction head in both drawings.

By the way, why does the model card list 92 sublayers when I only drew 52 decoder blocks? If you look at the middle column in Figure 1, 36 blocks have a mixture-of-experts (MoE) layer, 4 have a dense feed-forward layer, and 12 skip the feed-forward layer altogether. Counting the feed-forward layers separately, we get 52 + 36 + 4 = 92.

[![Mistral 5 Nano has 40 decoder blocks. Of these, 28 have shortcut latent MoE layers, 4 have dense feed-forward layers, and 8 skip the feed-forward layer.](https://sebastianraschka.com/llm-architecture-gallery/images/architectures/mistral-5-nano-preview-95b-a7b.webp)](https://sebastianraschka.com/llm-architecture-gallery/images/architectures/mistral-5-nano-preview-95b-a7b.webp)

Figure 2. Applying the same math to [Mistral 5 Nano Preview](https://sebastianraschka.com/llm-architecture-gallery/models/mistral-5-nano-preview-95b-a7b/), we get 40 + 28 + 4 = 72 sublayers. Here, about 7B of the 95B parameters are active per token.

Overall, the two architectures remind me a lot of [Nemotron 3.5 Super VL](https://sebastianraschka.com/llm-architecture-gallery/models/nemotron-3-5-super-vl-120b-a12b/), which makes sense given that Mistral and NVIDIA’s Nemotron team [pretrained the models together](https://mistral.ai/news/mistral-5/). But there are a few interesting tweaks.

> Mistral 5 - the NemoChonks - were created with NVIDIA on the DSX AI Factory Platform as part of the Nemotron Coalition. Specifically, the model was pre-trained in partnership between the Mistral and Nemotron pretraining teams, and post-trained by Mistral.
>
> Mistral, [*Mistral 5. Nano and Flash*](https://mistral.ai/news/mistral-5/)

First, similar to Nemotron 3.5, Mistral 5 uses a [hybrid architecture](https://sebastianraschka.com/llm-architecture-gallery/hybrid-attention/). For example, only 8 of Nano’s 40 decoder blocks use softmax attention. The other 32 use linear attention (more on that below).

For the softmax attention layers, Nemotron uses [grouped-query attention (GQA)](https://sebastianraschka.com/llm-architecture-gallery/gqa/), and Mistral uses [multi-query attention (MQA)](https://arxiv.org/abs/1911.02150). You can think of MQA as an extreme form of GQA where all query heads share a single key head and a single value head.

In addition, they borrowed the “sparse” part from [DeepSeek Sparse Attention (DSA)](https://sebastianraschka.com/llm-architecture-gallery/deepseek-sparse-attention/). That is, for each new token, an indexer selects up to 2,048 token positions, which are also shared across all query heads.

[![Multi-query attention shares one key and value head. A sparse attention mask selects positions 1, 4, and 6 for all 16 query heads in the last row.](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/sparse-mqa.webp)](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/sparse-mqa.webp)

Figure 3. I used 3 instead of 2,048 positions to keep the figure small. For the 6th token, all 16 query heads in Nano attend to tokens 1, 4, and 6. Each head can, of course, assign different attention weights to these 3 tokens.

So, if we fill up the 1M-token context window, each query head attends to about 0.2% of the tokens. (We still have to keep the other keys and values in the KV cache since we may need them for the next token.)

Second, you may remember [Gated DeltaNet](https://sebastianraschka.com/llms-from-scratch/ch04/08_deltanet/) from [Qwen3-Next](https://qwen.ai/blog?id=qwen3-next). In Nano’s other 32 blocks, Mistral uses a variation of Gated DeltaNet called [Gated DeltaProduct](https://arxiv.org/abs/2502.10297). (Nemotron 3.5 uses Mamba-2 here.)

In Gated DeltaNet, we apply the delta rule once per token to update a fixed-size memory matrix. In Mistral 5, we [update the same matrix 3 times](https://github.com/mistral/Mistral5-NemoChonk-Preview/blob/16916ca8d880553d3fa46e40715654c1b6d2f2c3/vllm/models/mistral/mistral_large5/nvidia/gdp.py#L159-L203) in a row, each time with a different key, value, and update strength. We then read from the matrix once. If we write out the 3 updates as a single equation, we get a product of 3 state transition matrices (hence the name DeltaProduct).

[![Qwen3-Next applies the delta rule once per token and RMSNorm before the output gate. Mistral 5 applies the rule three times and RMSNorm after the gate.](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/gated-deltaproduct.webp)](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/gated-deltaproduct.webp)

Figure 4. If you look closely, there’s another small difference. Qwen3-Next applies RMSNorm before the output gate, whereas Mistral 5 applies it afterward.

Third, they modify the [Latent MoE](https://sebastianraschka.com/llm-architecture-gallery/latent-moe/) from Nemotron and add a shortcut connection (hence the name Shortcut Latent MoE). As in Nemotron, the routed experts operate in a lower-dimensional space (1,536 instead of 5,632 dimensions in Mistral 5 Flash).

The interesting part here is that the router and the routed experts [get their input before the attention module](https://github.com/mistral/Mistral5-NemoChonk-Preview/blob/16916ca8d880553d3fa46e40715654c1b6d2f2c3/vllm/models/mistral/mistral_large5/nvidia/model.py#L433-L444) (see the orange arrow in Figure 5). So, we can run 10 of the 11 active experts in parallel with the attention module. Only the shared expert has to wait for the attention output.

[![In Nemotron 3 Super both expert branches follow Mamba-2 or attention. In Mistral 5 Flash a shortcut routes the block input to 10 selected experts in parallel with attention.](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/shortcut-latent-moe.webp)](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/shortcut-latent-moe.webp)

Figure 5. Both [Nemotron 3 Super](https://sebastianraschka.com/llm-architecture-gallery/models/nemotron-3-super-120b-a12b/) and Mistral 5 have 512 routed experts per MoE layer. Nemotron selects 22 of these for each token, and Mistral selects 10. The shared expert processes every token.

**How do the two Flash models compare?**

The Mistral 5 models just came out, so I can’t comment on their real-world performance yet. But we already have the independent [benchmark results from Artificial Analysis (AA)](https://artificialanalysis.ai/leaderboards/models).

I added both models to the plots from [my previous note](https://sebastianraschka.com/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash.html). As you can see in Figure 6, [Mistral 5 Flash](https://artificialanalysis.ai/models/mistral-5-0-flash) and [DeepSeek V4.1 Flash 1214](https://artificialanalysis.ai/models/deepseek-v4-1-flash) are pretty much tied on the Intelligence Index (40.38 vs. 40.64). The much smaller [Mistral 5 Nano](https://artificialanalysis.ai/models/mistral-5-0-nano) scores 35.64.

[![Intelligence Index scores by release date. Mistral 5 Flash scores 40.38, DeepSeek V4.1 Flash 1214 scores 40.64, and Mistral 5 Nano scores 35.64.](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/intelligence-index.webp)](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/intelligence-index.webp)

Figure 6. [AA’s Intelligence Index v5.0.2](https://artificialanalysis.ai/methodology/intelligence-benchmarking) as of December 17, 2026. The steps connect each model family’s best scores to date. I used the max reasoning effort setting for both Mistral 5 models in Figures 6 and 7.

However, there’s one caveat here, at least for DeepSeek. As I mentioned in the [update to my previous note](https://sebastianraschka.com/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash.html), AA ran mini-swe-agent without context compaction on Terminal-Bench-Science. DeepSeek ran out of context in [about 41% of its attempts](https://x.com/ArtificialAnlys/status/2132946751778955542), and AA counted those as failures. How many of these tasks would DeepSeek have solved with compaction? We don’t know.

Now, how do the two Flash models compare if we use them in their respective coding harnesses? On AA’s Coding Agent Index, the gap widens to almost 6 points. DeepSeek V4.1 Flash 1214 in [DeepSeek Harness](https://artificialanalysis.ai/agents/coding-agents/deepseek-harness) scores 48.99 vs. 43.07 for Mistral 5 Flash in [Mistral Vibe](https://artificialanalysis.ai/agents/coding-agents/mistral-vibe).

[![On the Coding Agent Index, DeepSeek V4.1 Flash 1214 scores 48.99 in DeepSeek Harness. Mistral 5 Flash and Nano score 43.07 and 31.27 in Mistral Vibe.](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/coding-agent-index.webp)](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/coding-agent-index.webp)

Figure 7. [AA’s Coding Agent Index v2.1](https://artificialanalysis.ai/methodology/coding-agents-benchmarking) as of December 17, 2026. Nano scores 31.27 in Mistral Vibe. Since AA also changed the set of benchmarks compared to Figure 6, we can’t attribute the larger gap to the harnesses alone.

**Mistral 5 Nano on my DGX Spark**

Hardware requirement-wise, Mistral 5 Nano runs comfortably on my DGX Spark. Using [llama.cpp](https://github.com/ggml-org/llama.cpp/pull/35025) and [this text-only GGUF version](https://huggingface.co/ox-ox/NemoChonk-Nano-95B-A7B-Preview-GGUF) (4-bit MXFP4 expert weights and a BF16 backbone), I’m getting about 22 tokens/sec.

For comparison, I dug up the numbers from [my Qwen4 experiments](https://sebastianraschka.com/blog/2026/good-morning-qwen4.html) two weeks ago. I ran the same 4-bit version of Qwen4-35B-A3B (`Q4_K_M`) with and without its 20B-parameter n-gram table offloaded to the Spark’s SSD. With `--lazy-mode on`, llama.cpp loads the rows as needed. With `--lazy-mode off`, it keeps the entire table in RAM.

| Model | Mistral 5 Nano95B‑A7B | Qwen44-bit, SSD | Qwen44-bit, RAM |
| --- | --- | --- | --- |
| AA Intelligence Index | [35.64](https://artificialanalysis.ai/models/mistral-5-0-nano) | [24.71](https://artificialanalysis.ai/models/qwen4-35b-a3b) | [24.71](https://artificialanalysis.ai/models/qwen4-35b-a3b) |
| Unified RAM above idle (GiB) | | | |
| --- | --- | --- | --- |
| Model loaded | 55.9 | 21.2 | 32.0 |
| Peak during inference | 56.2 | 21.8 | 32.7 |
| 512-token input (tokens/sec) | | | |
| --- | --- | --- | --- |
| Prompt processing | 896 | 1,814 | 1,867 |
| Generation | 22.2 | 54.7 | 57.5 |
| 4,096-token input (tokens/sec) | | | |
| --- | --- | --- | --- |
| Prompt processing | 1,034 | 2,413 | 2,432 |
| Generation | 21.9 | 54.8 | 56.8 |

Table 1. The first row shows AA’s Intelligence Index scores for Nano (Max) and Qwen4 (Xhigh). I listed Qwen4’s score twice since both columns refer to the same model. I measured RAM usage and speed on my DGX Spark using different llama.cpp builds for the two models, an 8,192-token context window, an FP16 KV cache, and no speculative decoding. I generated 256 tokens per prompt. The speeds are from one warm run per prompt length for Nano and the median of 6 for each Qwen4 setting.

So, even with the n-gram table offloaded to the SSD, Qwen4 generated tokens about 2.5× as fast as Nano and used 34.4 GiB less RAM at peak.

And how much RAM does Nano use if we set the context length to 1 million tokens? I measured 77.5 GiB with the context window set to 1,048,576 tokens vs. 56.2 GiB at 8,192 tokens.

By the way, I didn’t feed it a million tokens. My longest prompt was 30,720 tokens. I ran that same prompt with a 32k context window, and peak RAM usage dropped to 56.8 GiB. Of the 20.7 GiB I saved, about half came from the smaller KV cache and the other half from smaller compute buffers in llama.cpp.

[Substack Note](https://substack.com/@rasbt/note/c-415577988)
