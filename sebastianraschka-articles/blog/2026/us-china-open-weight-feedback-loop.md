---
title: "The US-China Open-Weight Feedback Loop"
source: https://sebastianraschka.com/blog/2026/us-china-open-weight-feedback-loop.html
crawled: 2026-11-21
---

# The US-China Open-Weight Feedback Loop

I seriously think US open-weight models wouldn’t be this good without Chinese open-weight models and vice versa. And proprietary models wouldn’t be this good (and cheap) without open-weight models.

Competition is a good thing.

[![Timeline of US and Chinese LLMs from 2021 to 2026, with arrows tracing rotary embeddings, grouped-query attention, and other ideas between models](/images/blog/2026/us-china-open-weight-feedback-loop/how-llms-build-on-each-other-preview.webp?v=2)](/images/blog/2026/us-china-open-weight-feedback-loop/how-llms-build-on-each-other.webp?v=2)

LLaMA uses rotary embeddings from RoFormer. In the other direction, DeepSeek LLM 67B uses grouped-query attention from Google, and so on. Click the figure to enlarge.

## References

Here are the references for the connections shown in the figure above. (Note that the figure is not a comprehensive list, but just a selection.)

| Model | Which idea did it use? |
| --- | --- |
| [LLaMA](https://arxiv.org/abs/2302.13971) (2023) | LLaMA uses [RoFormer’s rotary position embeddings](https://arxiv.org/abs/2104.09864) to implement the popular RoPE method, which encodes token positions by rotating queries and keys in each attention layer. (Also see my full article, [Understanding Positional Embeddings in Modern LLMs](https://magazine.sebastianraschka.com/p/understanding-positional-embeddings)) |
| [DeepSeek LLM 67B](https://arxiv.org/html/2401.02954v1) (2023) | [Grouped-query attention](https://arxiv.org/abs/2305.13245), is now a standard technique where query heads share sets of keys and values. (For more info, see my [GQA page](https://sebastianraschka.com/llm-architecture-gallery/gqa/)) |
| [OLMoE](https://arxiv.org/html/2409.02060v1) (2024) | [DeepSeekMoE’s popularized the fine-grained expert design](https://arxiv.org/abs/2401.06066), which OLMoE (and many others) adapted. |
| [DeepSeek-V3](/llm-architecture-gallery/models/deepseek-v3/) (2024) | DeepSeek adapted [Meta’s multi-token prediction objective](https://arxiv.org/abs/2404.19737). During training, an extra module predicts one token beyond the usual next-token target. |
| [Kimi K2](/llm-architecture-gallery/models/kimi-k2/) (2025) | [DeepSeek-V2’s multi-head latent attention (MLA)](https://arxiv.org/abs/2405.04434), popularized the MLA mechanism as alternative to GQA+sliding window approaches for KV-cache reduction. Here, keys and values share a compressed representation in the cache. See my [MLA page](https://sebastianraschka.com/llm-architecture-gallery/mla/) for more details. |
| [Qwen3-Next](/llm-architecture-gallery/models/qwen3-next-80b-a3b/) (2025) | [Qwen3-Next](https://sebastianraschka.com/llm-architecture-gallery/#card-qwen3-next-80b-a3b) was one of the first architectures to use an attention hybrid design with the [gated delta rule from Gated DeltaNet](https://arxiv.org/abs/2412.06464). Also see my [page on Hybrid Attention](https://sebastianraschka.com/llm-architecture-gallery/hybrid-attention/). |
| [Trinity Large](/llm-architecture-gallery/models/arcee-ai-trinity-large-400b/) (2026) | [Arcee’s Trinity](https://sebastianraschka.com/llm-architecture-gallery/#card-arcee-ai-trinity-large-400b) uses a [learned sigmoid gate](https://arxiv.org/abs/2505.06708) from Qwen’s gated attention work to scale the attention output before the output projection. |
| [Instella-MoE](/llm-architecture-gallery/models/instella-moe-16b-a3b/) (2026) | AMD’s Instella combines [DeepSeek-style MLA](https://arxiv.org/abs/2405.04434) with [attention output gating](https://arxiv.org/abs/2505.06708). The input determines how much of the MLA output passes through. |
| [Marin Mochi](/llm-architecture-gallery/models/marin-mochi-535b-a23b/) (2026) | Open Athena uses [Jianlin Su’s quantile balancing method](https://openathena.ai/blog/quantile-balancing/). It bins the raw router scores to estimate how to adjust each expert’s routing bias. |

Originally posted on [Substack Notes](https://substack.com/@rasbt/note/c-393239969).
