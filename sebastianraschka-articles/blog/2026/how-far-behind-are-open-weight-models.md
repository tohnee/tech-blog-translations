---
title: "How Far Behind Are Open-Weight Models?"
source: https://sebastianraschka.com/blog/2026/how-far-behind-are-open-weight-models.html
crawled: 2026-12-04
---

# How Far Behind Are Open-Weight Models?

With today’s cryptography announcements, I got curious about how far open-weight models are behind the proprietary frontier and wanted to back this up with some numbers.

So I plotted the open-weight lag from May 2024 to December 2026. The Artificial Analysis Intelligence Index is useful for comparing new releases, and the evaluations it uses change between versions. To compare models over time on a common scale, I used the [Artificial Analysis Progress Index v1](https://artificialanalysis.ai/evaluations/artificial-analysis-progress-index).

How to read this chart below? For each major pen-weight model release listed there, it takes the day its weights became public and then looked back to the first day a (publicly available) proprietary model matched or exceeded its score. The difference between those dates is the lag at release. To give a concrete example using [Kimi K3.1 Pro](https://sebastianraschka.com/llm-architecture-gallery/#card-kimi-k3-1-pro), the day it was released it was on par with Claude Fable 5.1, which was released 64 days ago.

Several flagship open-weight releases were roughly 2 to 6 months behind at launch. Llama 3.1 405B was 71 days behind, [DeepSeek-R1](https://sebastianraschka.com/llm-architecture-gallery/#card-deepseek-r1) was 130 days behind, [Kimi K3](https://sebastianraschka.com/llm-architecture-gallery/#card-kimi-k3) was 95 days behind, and [Amazon Ergo](https://sebastianraschka.com/llm-architecture-gallery/#card-amazon-ergo-1-1t-a55b) was 175 days behind.

[![Timeline of proprietary model scores and open-weight release lags. On December 3, 2026, Kimi K3.1 Pro was 93 days behind and Amazon Ergo was 177 days behind.](https://sebastianraschka.com/images/blog/2026/how-far-behind-are-open-weight-models/open-weight-model-lag.webp)](https://sebastianraschka.com/images/blog/2026/how-far-behind-are-open-weight-models/open-weight-model-lag.webp)

The stepped line tracks the best publicly available proprietary score. Each dot marks the day an open-weight model's weights became public. Its horizontal line goes back to the first proprietary model to reach that score. Click the figure to enlarge it.

- 64 days in the plot is the lag when Kimi’s weights became public on November 4.
- 93 days in the table is the lag as of December 3, 29 days after the weights release.

On December 3, 2026, Claude Fable 5.2 led the proprietary frontier with a score of 368. How far back do we have to go to find the scores of the open-weight leaders?

- [Kimi K3.1 Pro](https://sebastianraschka.com/llm-architecture-gallery/#card-kimi-k3-1-pro) led open-weight models overall with a score of 337, a level Claude Fable 5.1 had reached 93 days earlier (about 3 months). The gap was 64 days when Kimi’s weights came out on November 4.
- [Amazon Ergo](https://sebastianraschka.com/llm-architecture-gallery/#card-amazon-ergo-1-1t-a55b) led US open-weight models with a score of 323, a level Claude Fable 5 had reached 177 days earlier (about 6 months). The gap was 175 days when Ergo’s weights came out on December 1.

That puts the Chinese and US open-weight leaders about 3 months apart by this measure. Labs may have reached these scores earlier with private models.

(Source: I originally posted this on [LinkedIn](https://www.linkedin.com/feed/update/urn:li:activity:7534276015804624896/).)
