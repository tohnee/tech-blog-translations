---
title: "Amazon Ergo 1.1T Architecture Notes"
source: https://sebastianraschka.com/blog/2026/amazon-ergo-1-1t-architecture-notes.html
crawled: 2026-12-04
---

# Amazon Ergo 1.1T Architecture Notes

Practically out of nowhere, Amazon just shared a 1.1T-parameter open-weight LLM yesterday.

Amazon’s founder said, “Fine-tune it, modify it, and build it into your commercial products,” which is a well-timed take after Dario Amodei’s (Anthropic’s) “pacing the frontier” letter earlier this week.

Performance-wise, [Amazon Ergo 1.1T](https://sebastianraschka.com/llm-architecture-gallery/models/amazon-ergo-1-1t-a55b/) also just took the lead in US open-weight models on the [Artificial Analysis Intelligence Index](https://artificialanalysis.ai/models/amazon-ergo) (just behind Kimi K3.1 Pro).

Size-wise, it ranks fifth among open-weight models.

1. Kimi K3 (2.8T total, 104B active)
2. Kimi K3.1 Pro (2.8T total, 104B active)
3. DeepSeek V4-Pro (1.6T total, 49B active)
4. LongCat-2.5 (1.6T total, ~48B active)
5. Amazon Ergo (1.1T total, 55B active)

Architecturally, Ergo uses the classic sliding-window attention + grouped-query attention approach. Also, it’s another RoPE + NoPE hybrid.

It’s a relatively classic but proven design, and I’d say the good performance speaks for itself.

Maybe one thing that stands out is the squared ReLU instead of the SwiGLU approach in the FFN / MoE experts (e.g., similar to Nemotron 3 Nano and Super 30B-A3B).

Anyway, it’s a pretty nice launch and addition to the open-weight ecosystem!

[![Amazon Ergo diagram with local and global attention and squared ReLU experts, above an Artificial Analysis chart highlighting Ergo's score of 38](https://sebastianraschka.com/images/blog/2026/amazon-ergo-1-1t-architecture-notes/amazon-ergo-architecture-and-benchmarks.webp)](https://sebastianraschka.com/images/blog/2026/amazon-ergo-1-1t-architecture-notes/amazon-ergo-architecture-and-benchmarks.webp)

Amazon Ergo's architecture and its Artificial Analysis Intelligence Index result at launch. Click the figure to view it at full resolution. [Amazon Ergo in the LLM Architecture Gallery](https://sebastianraschka.com/llm-architecture-gallery/#card-amazon-ergo-1-1t-a55b).

Originally posted on [Substack Notes](https://substack.com/profile/27393275-sebastian-raschka-phd/note/c-402276047).
