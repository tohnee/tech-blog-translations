---
title: "Europe’s Role in Open-Weight LLM Design"
date: 2026-12-13
source: https://sebastianraschka.com/blog/2026/open-weight-llms-mistral-llama-qwen.html
crawled: 2026-12-22
---

# Europe’s Role in Open-Weight LLM Design

By popular request, here’s the US/China ↔ Europe version of my chart showing how open-weight LLMs build on each other.

[![Timeline of LLM architecture ideas. Two arrows lead from Europe to LLaMA via RMSNorm and to Qwen3-Next via Gated DeltaNet.](https://sebastianraschka.com/images/blog/2026/open-weight-llms-mistral-llama-qwen/us-china-europe.webp)](https://sebastianraschka.com/images/blog/2026/open-weight-llms-mistral-llama-qwen/us-china-europe.webp)

The solid arrows indicate citations. The dotted lines connect models that share a design. Click the figure to enlarge.

Take [Mistral 7B](https://arxiv.org/abs/2310.06825), for example. It uses [grouped-query attention (GQA)](https://arxiv.org/abs/2305.13245) from Google in the US and [rotary position embeddings (RoPE)](https://arxiv.org/abs/2104.09864) from the RoFormer team in China.

Now, what about the other direction? I had a much harder time coming up with examples here. In fact, I could only think of 2 for this chart.

The first one is RMSNorm. [Biao Zhang and Rico Sennrich](https://arxiv.org/abs/1910.07467) from the Universities of Edinburgh and Zurich proposed it in 2019. Four years later, Meta used it in place of LayerNorm in the [original LLaMA](https://arxiv.org/abs/2302.13971).

The second one is DeltaNet. In 2021, [Schlag, Irie, and Schmidhuber](https://proceedings.mlr.press/v139/schlag21a.html) at the Swiss AI Lab IDSIA applied the delta rule to linear attention. [Yang et al.](https://arxiv.org/abs/2412.06464) later combined this update with a decay gate from Mamba-2 to get Gated DeltaNet, which [Qwen3-Next](https://huggingface.co/Qwen/Qwen3-Next-80B-A3B-Instruct) uses in 36 of its 48 layers.

I wrote more about these connections in Section 20 of my article, [How US and Chinese LLMs Build on Each Other](https://magazine.sebastianraschka.com/p/how-us-and-chinese-llms-build-on).

If you know of a paper that would add another arrow pointing to the left, please send it my way!

PS: In case you’re wondering why some connections are missing, the chart above only covers US/China ↔ Europe. For reference, here’s the updated version of the US ↔ China chart I shared a while back (Figure 1 in my article).

[![Timeline showing how US and Chinese LLMs adopted ideas from each other, including rotary position embeddings in LLaMA and grouped-query attention in DeepSeek LLM 67B.](https://sebastianraschka.com/images/blog/2026/open-weight-llms-mistral-llama-qwen/us-china-overview.webp)](https://sebastianraschka.com/images/blog/2026/open-weight-llms-mistral-llama-qwen/us-china-overview.webp)

Click the figure to enlarge.

[Substack Note](https://substack.com/@rasbt/note/c-411634400)
·
[Earlier US-China timeline on Substack](https://substack.com/@rasbt/note/c-407501081)
