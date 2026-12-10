---
title: "MiniMax Open-Sources MFlashKV: Chinese-Made SSDs Cut KV Cache Costs by About 99%"
date: 2026-12-07
source: https://www.minimax.io/blog/mflashkv-open
crawled: 2026-12-10
---

# MiniMax Open-Sources MFlashKV: Chinese-Made SSDs Cut KV Cache Costs by About 99%

Today we’re open-sourcing MFlashKV, a high-performance infrastructure module that powers MiniMax M4, enabling accelerators to directly issue asynchronous reads and writes of KV cache blocks on remote NVMe SSDs.

![MFlashKV overview showing estimated KV cache capacity costs and 14.2 ms median time per output token.](https://file.cdn.minimax.io/public/mflashkv-overview-1-1796705006025.png?x-oss-process=image/format,webp)

Many large language models use sparse attention to speed up inference. This creates a mix of hot and cold blocks in the KV cache.

Built on a prefill–decode (PD) disaggregation architecture, MFlashKV is a complete, production-grade solution that dynamically loads KV blocks from SSDs on the decode side. This **increases total KV cache capacity and substantially reduces average high-bandwidth memory (HBM) usage per request.** In high-concurrency agent sessions, **a higher runtime limit on concurrent requests pushes up peak output-token throughput on decode nodes.**

![Decode throughput by batch size per rank for SSD, DRAM and HBM KV caches.](https://file.cdn.minimax.io/public/mflashkv-architecture-2-1796705006025.png?x-oss-process=image/format,webp)

We’re open-sourcing the remote NVMe SSD read/write engine developed for long-context inference as part of MFlashKV. MFlashKV uses the KV blocks that MSA2 (MiniMax Sparse Attention 2) selects two layers in advance. **This lets the accelerator fetch the data it needs from the SSD pool in batches while the model continues computing.**

In our MiniMax M4 tests, the SSD-backed KV cache matched the all-HBM baseline on metrics such as time per output token.

**A Chinese-made SSD solution can cut costs by about 99.4% per gigabyte compared with HBM, greatly reducing the industry’s reliance on HBM and DRAM.**

![Historical KV storage cost per gigabyte for GPU HBM, host DRAM and NVMe SSD, showing 99.4% lower cost for SSD than HBM.](https://file.cdn.minimax.io/public/mflashkv-cost-comparison-3-1796705006025.png?x-oss-process=image/format,webp)

*Unit costs are based on average prices in November 2026.*

**MFlashKV now supports Huawei’s Ascend 950DT. The open-source implementation lets Ascend AIV cores issue batched reads and writes directly to local NVMe SSDs over UDMA.**

The source code and paper are available on GitHub.

- [MFlashKV](https://github.com/MiniMax-AI/MFlashKV)
- [MFlashKV: LLM Model and Storage Infrastructure Co-Design for High-Performance Sparse Attention Serving](https://github.com/MiniMax-AI/MFlashKV/blob/main/docs/MFlashKV-MiniMax.pdf)

We believe greater intelligence does not have to depend on more—and more expensive—hardware. There is still enormous room to explore co-innovation between model architecture and infrastructure. We hope this open-source release provides a new foundation for the community to explore efficient training, long-context inference, and diverse hardware ecosystems.

Intelligence with Everyone.

![Animated MiniMax logo with the words “Intelligence with Everyone.”](https://file.cdn.minimax.io/public/mflashkv-closing-4-1796705006025.gif?x-oss-process=image/format,webp)
