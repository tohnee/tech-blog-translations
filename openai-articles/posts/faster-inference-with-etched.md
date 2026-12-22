---
title: "From better models to faster inference with Etched"
date: 2026-12-18
source: https://openai.com/index/faster-inference-with-etched/
crawled: 2026-12-22
---

Developing and optimizing kernels for new silicon has traditionally required a deep understanding of the target hardware and painstaking kernel engineering.

OpenAI and Etched collaborated to demonstrate how our models can dramatically accelerate this process, automatically developing and optimizing inference software for an architecture absent from the models’ training data in a matter of hours.

Given documentation for Etched’s programming model and architecture, our models created a numerically accurate Kimi-K3 Gated MLA kernel and optimized it to **97% of roofline in 28 hours**.

OpenAI models were also able to improve inference performance of already optimized models like Kimi-K3-2.8T and DeepSeek-V3.1 on Etched hardware, across both prefill and decode.

These early results demonstrate the potential of our models to generalize across heterogeneous compute platforms.

## Reaching near-roofline performance from scratch

Our models can develop software for newly supported models much faster than engineers can alone.

Given documentation for Etched’s programming model and architecture, our models created a numerically accurate Gated MLA kernel and optimized it to **97% of roofline in 28 hours**. Roofline estimates the performance ceiling for a workload given the hardware’s compute and memory-bandwidth limits.

*97% of roofline on Kimi K3 MLA kernel for Etched, with*>0.999*cosine similarity.*

This demonstrates how our models can accelerate development on new hardware, achieving in hours and days what historically has taken teams weeks and months.

## Optimizing for unfamiliar hardware

Etched’s architecture and programming environment were not included in our models’ training data. Starting from a Kimi-K3 implementation already optimized by both expert kernel engineers and AI agents, our models increased **prefill throughput per chip by 14.2% in 30 hours**. Strong prefill performance is key for modern inference workloads, which process increasingly long context lengths and prompt sizes. The optimized version produced nearly identical outputs to the original, scoring above 0.999 on cosine similarity.

*14.21% increased prefill throughput for engineer-optimized Kimi K3 2.8T, with*>0.999*cosine similarity.*

After prefill comes decode, the phase of inference where a model generates an output to return to the user. For DeepSeek-V3.1 671B, we improved decode performance across concurrencies **C=1****(27%),****C=16****(49%), and****C=256****(116%)**.

*Increased decode speed for DeepSeek-V3.1 on concurrencies 1, 16, and 256, with KL divergences of*≤ 0.015*each.*

The approach generalized well to different classes of kernels within the model. For the Kimi KDA Decode kernel at concurrency 8, we saw a 21.25% improvement over the engineer-optimized baseline.

*21.25% improvement in Kimi KDA decode performance at concurrency 8, relative to the engineer baseline.*

These results show the models applying optimization techniques to hardware outside their training data, using measured feedback to discover which changes work.

Model capabilities continue to improve with generalization across heterogeneous compute platforms being an important new skill.

We’re excited to continue collaborating with Etched to unlock the best possible performance on their first-gen system as they scale into mass production.
