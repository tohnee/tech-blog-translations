---
title: "Inkling 2 Mini Base, a Looped Transformer"
date: 2026-12-11
source: https://sebastianraschka.com/blog/2026/inkling-2-mini-base-looped-transformer.html
crawled: 2026-12-22
---

# Inkling 2 Mini Base, a Looped Transformer

Nice! Thinky just shared the open-weight [Inkling 2 Mini base model](https://huggingface.co/thinkingmachines/Inkling-2-Mini-Base).

Base model releases are rarer than we want them to be.

(P.S. This one happens to be a looped transformer.)

**From the model card**

- 24 layers. The middle 12 run 3 times with shared weights (48 layer applications per token)
- Mixture-of-Experts (MoE), 8 of 128 experts per token
- Hybrid local/global attention
- 26.4B total, 5.4B active (3.4B with a single pass, plus ~1.0B for each extra loop)
- ~20 GB checkpoint in NVFP4/MXFP8, runs on a single DGX Spark

Since it’s the checkpoint before SFT and RL, it’s maybe a nice testbed for researchers interested in looking at how much of the looping benefit is already there after pre-training vs. what post-training adds.

Below is the architecture drawing I posted a few weeks ago (the base model shares the same design).

[![Inkling 2 Mini architecture with six layers before the loop, 12 shared layers run three times, and six layers after the loop.](https://sebastianraschka.com/images/blog/2026/inkling-2-mini-base-looped-transformer/inkling-2-mini.webp)](https://sebastianraschka.com/images/blog/2026/inkling-2-mini-base-looped-transformer/inkling-2-mini.webp)

The 24 layers in [Inkling 2 Mini](https://sebastianraschka.com/llm-architecture-gallery/models/inkling-2-mini/) add up to 48 layer applications per token.

**Update (Dec 12)**

I was curious how much latency the extra passes add, so I just tested this on my DGX Spark with vLLM 0.35.0.

In Inkling 2 Mini, only the middle 12 layers (7–18) are looped. Since the number of passes is fixed at 3, I used Thinking Machines’ [variable-loop research checkpoint](https://huggingface.co/thinkingmachines/TML-d24-varloop-research) to compare 1, 2, and 3 passes.

With a 4,096-token prompt, I got the following decoding speeds.

- 1 pass: 68.0 tokens/s (14.7 ms/token)
- 2 passes: 48.6 tokens/s (20.6 ms/token)
- 3 passes: 37.8 tokens/s (26.4 ms/token)

I generated 128 tokens per run (batch size 1, no speculative decoding) and took the median of 5 runs per setting.

How come I lost 19.4 tokens/s going from 1 to 2 passes and only 10.8 tokens/s going from 2 to 3? Well, we get tokens/s by dividing 1,000 by the time per token in ms. If you look at the numbers in parentheses, each extra pass added about 5.9 ms per token.

And I’d say 37.8 tokens/s is still pretty snappy for a local LLM.

**Why not just add more layers?**

Looping doesn’t inherently give the model more latent reasoning capacity than adding the equivalent number of layers. Both approaches allow the model to perform more computation before generating the next token.

Let’s take [Nanbeige4.2-3B](https://sebastianraschka.com/llm-architecture-gallery/models/nanbeige-4-2-3b/) as a simpler example. It runs the same 22 transformer blocks twice. How does this compare to a regular transformer with 44 blocks of the same size?

| Architecture Layers × passes | Regular 44 × 1 | Looped 22 × 2 |
| --- | --- | --- |
| Unique layers | 44 | 22 |
| Layer applications | 44 | 44 |
| Relative block parameters | 2× | 1× |
| Approximate compute | 1× | 1× |

So, if we do roughly the same amount of computation either way, why bother with the loop?

1. Parameter efficiency. After block 22, the regular transformer goes on to block 23. In Nanbeige4.2-3B, we go back to block 1. The weights of block 1 are the same, but this time it gets the output of block 22 as input. So, for the 44 block applications, we only have to store 22 sets of weights.
2. Inductive bias. Suppose we have `a = 5`, `b = a`, and `c = b`. What’s the value of `c`? We have to look up `b`, which in turn tells us to look up `a`. Since we repeat the same operation here, it might actually help the model to reuse the same weights.

Does this help in practice? In [Table 3 of Saunshi et al. (ICLR 2025)](https://arxiv.org/pdf/2502.17416#page=6), the authors compared a 12-layer transformer looped twice with a regular 24-layer transformer at the same compute budget.

| Benchmark Layers × passes | Regular 24 × 1 | Looped 12 × 2 |
| --- | --- | --- |
| Validation perplexity ↓ | 7.40 | 7.90 |
| Closed-book QA ↑ | 11.2% | 9.3% |
| Math word problems ↑ | 29.3% | 34.3% |
| Reasoning primitives ↑ | 47.5% | 51.2% |

What I found particularly interesting here is that the model with the higher (i.e., worse) validation perplexity solved more math word problems.

The looped 12-layer model did 5 percentage points better (34.3% vs. 29.3%) with only half as many parameters in the transformer blocks. It also scored higher on the reasoning benchmarks. For closed-book QA, the regular 24-layer model did better.

For more on looped transformers, have a look at Figure 6 in my article [GPT-6 Astra, Looped Transformers, and Hidden Reasoning](https://magazine.sebastianraschka.com/p/gpt-6-astra-looped-transformers-and).

[Original note on Substack](https://substack.com/@rasbt/note/c-410447822)
