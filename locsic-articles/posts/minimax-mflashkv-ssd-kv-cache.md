---
title: "Serving Long Context from SSD: MiniMax MFlashKV's Model–Storage Co-Design"
date: 2026-12-09
source: https://locsic.com/thinking/minimax-mflashkv-ssd-kv-cache/
crawled: 2026-12-10
---

# Serving Long Context from SSD: MiniMax MFlashKV's Model–Storage Co-Design

> 原文：[Serving Long Context from SSD: MiniMax MFlashKV's Model–Storage Co-Design](https://locsic.com/thinking/minimax-mflashkv-ssd-kv-cache/) · Locsic Thinking

---

![Serving Long Context from SSD: MiniMax MFlashKV's Model–Storage Co-Design](https://locsic.com/media/articles/minimax-mflashkv-ssd-kv-cache/en-cover-site.png)

The smallest read unit of an SSD is 4 KiB, and a single random read has a median latency of 32.3 microseconds on a local NVMe drive, or 65.6 microseconds across machines over RoCEv2, a protocol that carries RDMA over Ethernet. Yet at 768 concurrent sessions, with KV stored on SSD, MiniMax's MFlashKV pushes decode-stage throughput — the per-token generation phase — to 99.3% of all-HBM: 38.5K versus 38.8K tokens/s.

SSDs did not get faster, and HBM did not get cheaper. What MFlashKV changed is where the KV lives and when it is read. The key is on the model side: the indexer of MSA2 (MiniMax Sparse Attention 2, a form of block-sparse attention) selects KV blocks two layers ahead, and the model is trained so that the blocks selected in advance are the blocks that will actually be used. The storage engine only has to asynchronously read the chosen 4 KiB blocks into HBM. SSD latency is hidden inside the two-layer lookahead, and at 768 sessions, read stalls account for just 1.7% of decode time.

An earlier [M4 article](https://locsic.com/zh/thinking/minimax-m4-compute-constrained-inference/) treated MFlashKV as one component of M4 and closed with two open questions: the hit rate and latency reported in the companion paper. The paper and the code are now public. This piece takes MFlashKV apart on its own and answers three questions. First, how it hides SSD reads inside computation. Second, under what conditions these numbers hold. Third, whether the approach transfers to another model such as GLM, and what alternatives exist without changing the model.

## 1. Why the KV cache fills HBM

A coding agent that works for hours appends history to its context with every tool call. To generate each token, the model must retain the keys and values of the history tokens; that is the KV cache. Its purpose is to avoid recomputing attention over the whole history at every step. The longer the history, the more HBM a single request occupies, and the fewer requests one card can serve at once.

The KV cache differs from model weights. Weights are shared by all requests, while the KV is private to each session. Weights can be quantized, sharded and offloaded; the KV's lifetime is bound to the session. The HBM of a decode instance must hold weights, index and the KV of active sessions at the same time. M4's routed expert weights are about 1.35 TB, estimated at FP4, while a single card carries tens to just over a hundred GB of HBM. On that basis, an instance needs somewhere between a dozen and several dozen cards. Once the weights take most of the capacity, the space left for KV sets the concurrency ceiling.

In M4's test workload, a session usually contains multiple request turns. The average input is 114.4K tokens, of which 113.8K is session history, and the average output is 0.77K tokens. The median cumulative KV cache for a single session is 5.48 GB. At November 2026 average prices, HBM costs about 220 USD/GB, host DRAM about 10 to 34 USD/GB, and NVMe SSD about 1.25 USD/GB. The media cost of 5.48 GB of KV comes to roughly 1,206 USD on HBM, 55 to 186 USD on DRAM, and 6.85 USD on SSD.

Capacity and bandwidth are two different things for HBM. MSA2's 4× compression saves KV capacity per token per layer. The bandwidth for reading expert weights is unchanged, index reads still grow with history, and the index carries its own separate 4× compression. MFlashKV likewise only relieves HBM capacity pressure; the bandwidth for hot blocks, index and expert weights still has to keep up.

Putting cold KV on SSD is an obvious direction, and the engineering difficulty comes down to three things:

- **The CPU bounce.** A CPU driving 4 KiB random reads saturates about 42 cores at 20.6M IOPS (I/O operations per second). Issuing them directly from the GPU reaches 28.2M IOPS. With the CPU involved in every I/O, storage bandwidth is nowhere near its limit while the CPU is already the bottleneck.
- **Page misalignment.** The KV of one token in one layer is 256 bytes, while the smallest SSD read unit is 4 KiB. Read entry by entry, 93.8% of the bandwidth is wasted on padding, and every read also pays a round trip and an issue cost.
- **Prefetching too late.** If the read is issued only after attention has computed the target block, the 65.6 microseconds of a remote 4 KiB read lands on the critical path. Generating one token in decode takes milliseconds, and tens of microseconds of stall per step accumulate into a direct drop in throughput.

The three amplify one another. Only solving them together brings the read stall down to 1.7% at 768 sessions. MFlashKV's answer is exactly this: the model picks blocks in advance, the 4 KiB blocks are aligned, and the accelerator drives I/O directly.

## 2. MSA2: moving block selection two layers ahead

MiniMax's M4 is a 2.74-trillion-parameter MoE (mixture-of-experts) model with 66B active parameters and a 1M context. All 68 of its attention layers use MSA2. Each query performs exact attention over only 128 blocks, 16 tokens per block, 2,048 tokens in total. That budget does not grow with context length. The KV of each token in each layer is stored at 8 bits as 256 bytes. Sixteen tokens come to exactly 4 KiB, aligned with one SSD page.

Each layer has an Index Branch that scores the history blocks and selects the top 128. The conventional approach computes block scores at layer n from layer n's input. MSA2 instead uses the hidden state of layer n−2 while keeping layer n's own indexer parameters. That way, the blocks layer n will read can be computed at layer n−2.

MSA2 maps 128 query heads onto a single KV head, merging K and V into one 256-dimensional shared vector. This cuts duplicate reads and explains why each token in each layer takes only 256 bytes. The main attention of each query looks at just 128 blocks, so its compute is independent of context length. Index scoring still grows with history; that cost is counted separately. The 4× compression of the main KV cache comes from MSA2's architectural change relative to MiniMax-M3 and is not something MFlashKV introduced on its own. The index side carries another, independent 4× Softmax Pool compression: every four index keys are merged into one, and what is compressed is the index key. The two compressions act on different objects and must not be lumped together.

More important, the blocks selected ahead are the blocks finally used. The paper states this as early selection becomes final selection: the main attention of layer n consumes directly the blocks selected by layer n−2, with no second selection and no corrective read after a prediction. Speculative prefetch of the Janus kind guesses first, then verifies, and reads again on a miss. The corrective read returns to the critical path and cancels out the time the prefetch saved.

The paper compares several lookahead variants of one or two layers and settles on 2-M: take the pre-MoE state of layer n−2, leaving layer n the time of layer n−2's MoE plus layer n−1's computation. The comparison numbers quoted below come from the 2-M row of Table 4. This lead is the cross-layer pipeline window: between the index computation of layer n−2 and the attention of layer n sit layer n−2's MoE and layer n−1's computation. Whether the window is wide enough depends on model architecture and hardware, and any model change requires fresh measurement.

For the early selection to be accurate, the model must be trained. The Index Branch is separated from the backbone, and a KL loss aligns its block-selection distribution with the blocks the main attention actually attends to. MSA2's index heads share a single normalizer. At inference, block scoring skips softmax and uses max-pooling over logits. The compressed index resides permanently in HBM at FP4 (4-bit floating point). The paper introduces the lookahead during mid-training; it cannot be added at inference time with a plug-in.

The paper also offers a representation-space argument: after target-layer normalization of the layer n−2 state, its cosine similarity with layer n's input is above 0.85, peaking above 0.90. The paper reports that the state two layers back still carries enough information for the indexer to learn which blocks the target layer will need. That also means the model must be trained into this usage; an old checkpoint cannot simply be plugged in.

Table 4 of the paper gives the price of adapting without training. On RULER-32K multi-key retrieval, the baseline accuracy is 81.8%. Moving selection two layers ahead alone (2-M) drops it to 70.2%. Adding the 4× Softmax Pool on top drops it to 32.8%. With training adaptation, the paper reports that about 420 billion tokens of continued training restore accuracy to parity with the baseline, with some long-context metrics slightly higher.

Against the MSA used by M3, the attention kernel throughput is 4.48× for FP8 prefill and 8× for FP8 decode. Both are vendor self-tests and exclude the indexer and block selection, so they are not end-to-end numbers. This article uses them to explain the mechanism, not to derive end-to-end performance. Details of MSA2 are in the [paper](https://arxiv.org/abs/2612.07395).

## 3. MFlashKV: reading 4 KiB blocks from SSD

The first step on the storage side is aligning blocks with pages. M4's 16 tokens × 256 bytes come to exactly 4 KiB, so every miss issues a single 4 KiB read with no read amplification. Implementing 4 KiB alignment requires changing the KV storage layout. M4 packs K and V at 8-bit precision, and 16 tokens fill exactly one page. If a model uses FP16 or BF16, or a different number of KV heads, the bytes per token change and the block size must be recalculated. A block larger than 4 KiB means multiple page reads; a block smaller than 4 KiB means read amplification.

The second step is accelerator-driven I/O. On the CUDA path, a GPU warp drives RoCEv2 RC queues through DOCA GPUNetIO. On the Ascend 950DT path, AIV cores drive UDMA queues. Neither end does per-I/O CPU processing.

This path bypasses the file system and the page cache. A conventional SSD read goes through the kernel block layer, the file system and the page cache, then over PCIe to the GPU. MFlashKV has a target kernel module take over the NVMe controller, mapping these queues and data slots directly to the accelerator, which submits commands and collects completions itself. This removes the CPU from every I/O and avoids polluting the page cache. The price is that the kernel module, raw disks and permission management become your responsibility.

The third step is cache tiering. Each GPU has an exact-LRU (exact least-recently-used) HBM pool shared across layers and requests. HBM holds the compressed index, resident sink blocks (pinned and never evicted), local blocks and recent history; SSD holds the full history. Selection during prefill warms this pool. MFlashKV does not use host DRAM as a KV cache tier; the DRAM version serves only as a comparison baseline.

The fourth step is making each batched read land inside the prefetch window. The blocks of layer 32 must be ready 0.12 to 0.28 milliseconds before attention needs them. A single remote 4 KiB read takes 65.6 microseconds, and a batch of 64 blocks takes 137 microseconds, still inside the window. Another measurement completed 16 blocks serially in 802 microseconds. A single batched read can hide inside the window; a serial wait cannot. Batched submission, queue depth and completion checking together decide whether the scheme holds up.

The deployment premise is PD separation, with prefill and decode deployed separately. Prefill processes input tokens, computes KV and warms the cache; decode generates tokens and reads from the shared SSD pool on demand. The paper's testbed has three parts connected over RoCEv2:

- 3 prefill instances with pipeline parallelism.
- 1 multi-node decode instance with 16-way data-parallel (DP) attention plus expert parallelism (EP).
- A storage side of 4 nodes and 32 NVMe SSDs.

![Figure 1 | MFlashKV data path: prefill computes KV, decode fetches 4 KiB blocks from a shared SSD pool, and HBM keeps only the index and hot blocks](https://locsic.com/media/articles/minimax-mflashkv-ssd-kv-cache/en-fig1-mflashkv-path.png?locsic_rev=943a407ac9c62bcc)

Figure 1 | MFlashKV data path: prefill computes KV, decode fetches 4 KiB blocks from a shared SSD pool, and HBM keeps only the index and hot blocks

*[Redrawn from the MFlashKV paper. The topology and numbers are the paper's testbed, not a general deployment configuration.]*

What the MFlashKV repository provides is a 4 KiB block I/O engine with read and write examples. Turning that engine into a complete KV cache service still requires a block directory, prefix validation, request-to-block mapping, an eviction policy, cross-tenant isolation, failure recovery and a write-back policy, all supplied by the layer above. The cache planner and exact-LRU pool in the paper belong to the serving layer and must be implemented along with the integration. For teams hoping to reuse this, that work should not be underestimated.

## 4. Vendor measurements: when SSD catches up with HBM

The paper's workload is built from 429 DeepSWE sessions and 51,225 requests, each session replayed 10 times in closed loop. The average input is 114.4K tokens, of which 113.8K is history and 0.65K is new input. The average output is 0.77K tokens. The speculative-sampling acceptance rate is 0.8, with 4.16 tokens per step on average. This workload leans toward long history and multi-turn tool calls and does not represent short-conversation scenarios.

**At 768 concurrent sessions, the KV still fits in HBM.** MFlashKV reaches 38.5K tokens/s, 99.3% of all-HBM's 38.8K tokens/s and above the DRAM baseline — MFlashKV's DRAM version — at 37.0K. SSD read stalls take 1.7% of decode time, versus 23.4% for Janus. Against Janus, MFlashKV improves throughput by 1.71× and cuts median TPOT (time per output token) by 48.9%.

**At 1,152 concurrent sessions, HBM can no longer hold the full history.** Each decode rank carries about 7.7M tokens of history, beyond the roughly 5.45M-token HBM pool, about 48 requests of 114K each. All-HBM triggers eviction and recomputation, prefill saturates, and throughput collapses to 2.1K tokens/s. HiCache, a baseline that tiers KV into host DRAM, recovers from DRAM, copying 29.9 TB within 600 seconds across all 16 ranks, about 3.1 GB/s/rank. The batch grows to 56/rank, TPOT is 23.3 milliseconds, and throughput is 38.6K. MFlashKV reaches about 47.6K.

**At a 25-millisecond median TPOT target, MFlashKV reaches about 53.8K tokens/s.** That is 1.25× the DRAM version of MFlashKV, 1.39× HiCache and 1.39× all-HBM. Janus meets this target only when idle.

**With per-rank concurrency fixed, MFlashKV reaches 95.1% to 97.5% of all-HBM.** At 128 requests/rank it reaches 59.1K. The DRAM version's best result is 51.2K at 64 requests/rank; the concurrency differs, so this is not a like-for-like comparison. Single-step read volume per rank grows from 5.9 MB to 205.9 MB, and the deduplicated miss rate rises from below 0.9% to 2.32%, yet the KV of layer 32 still becomes ready within the same window.

| Scenario | All-HBM | MFlashKV | Notes |
| --- | --- | --- | --- |
| 768 sessions | 38.8K tok/s | 38.5K (99.3%) | KV still fits in HBM, read stall 1.7% |
| 1,152 sessions | 2.1K (eviction and recompute) | 47.6K | HBM pool about 5.45M tokens, cannot hold 7.7M |
| 25 ms median TPOT | 38.8K | 53.8K (1.39×) | Highest throughput under the latency constraint |
| 128 requests/rank | Baseline (100%) | 59.1K | MFlashKV at 95.1–97.5% of all-HBM |

![Figure 2 | The capacity cliff: SSD keeps up at 768 sessions; all-HBM collapses to 2.1K tokens/s at 1,152 sessions; MFlashKV reaches about 53.8K at the 25 ms target](https://locsic.com/media/articles/minimax-mflashkv-ssd-kv-cache/en-fig2-capacity-cliff.png?locsic_rev=2ca8b1b736d9d676)

Figure 2 | The capacity cliff: SSD keeps up at 768 sessions; all-HBM collapses to 2.1K tokens/s at 1,152 sessions; MFlashKV reaches about 53.8K at the 25 ms target

*[Vendor self-test data. The all-HBM figure at 1,152 sessions is throughput after capacity overflow, not a same-capacity comparison.]*

The regime where capacity becomes the bottleneck says more than any single peak. At 768 sessions, with the cache warmed, SSD read stalls are not a bottleneck. At 1,152 sessions, HBM overflows, all-HBM falls into recomputation, and SSD capacity turns directly into effective throughput. Under the 25-millisecond constraint, the same latency budget carries more concurrency.

The difference between Janus and MFlashKV is the corrective read. Janus guesses blocks and must read back when the guess is wrong, putting those reads on the critical path. MFlashKV fixes the final blocks two layers ahead and has no corrective read. The model-side distinction: MFlashKV brings block selection into training, Janus does not.

All of these numbers are MiniMax's own tests. The M4 weights were not public as of December 9, 2026, so no third party can reproduce them. The testbed consists of NVIDIA GPUs, 32 SSDs and a RoCEv2 network. The Ascend 950DT code path is in the repository, but the public material gives no end-to-end numbers under equivalent test conditions. The workload is coding-agent replay and does not represent all long-context tasks. This article did not run the system on hardware. Full test conditions and tables are in the [MFlashKV paper](https://arxiv.org/abs/2612.09588).

## 5. 99.4% is a media cost, not the total cost

MiniMax's official figure is that a Chinese-made SSD solution costs about 99.4% less per GB of media than HBM. It indicates the direction of capacity cost; it does not mean that system cost or per-token inference cost also drops by 99.4%.

Estimated at the scale of the paper's testbed, hardware and facilities must be counted as well: 32 enterprise low-latency NVMe SSDs, 4 storage nodes, RoCEv2 network equipment, GPU compute nodes, CPUs, rack power and operations. Redundancy and erasure coding, SSD write endurance, tail latency and failure rates each need their own accounting. Consumer SSDs have a different role and a different endurance class.

SSD lowers the cost per unit of capacity. MFlashKV's value is that it brings cheap media onto the decode critical path without noticeably slowing latency. Total cost will not fall by the same proportion.

## 6. Two routes compared: DeepSeek's 3FS and MiniMax's SSD

An earlier [DeepInfer piece](https://locsic.com/zh/thinking/deepinfer-ascend-production-readiness/) on this site analyzed DeepSeek's KV cache route: at the bottom is the 3FS distributed file system, and `kvcache-store` handles metadata, prefix validation, fetch/swap-in and write-back. The cache directory is global and does no prefix affinity. Decode does not offload KV outside the card, but the KV produced by decode is written to disk so later requests can hit it. 3FS has about 100 PiB of SSD, 10+2 erasure coding, about 14.4 TB of logical capacity per card, and at least 40 GB/s of read bandwidth per storage node.

MiniMax's route runs the other way: on the model side, MSA2's two-layer lookahead decides which blocks to read; on the storage side, two tiers of HBM plus SSD, with the GPU or AIV driving NVMe directly and no host DRAM as a KV cache tier. DeepSeek turns storage into a general layer and leaves the model largely untouched. MiniMax builds the selection timing into model training, and the storage engine serves it.

The tradeoff between the two routes is clear. DeepSeek's 3FS can serve any model, but the KV cache service has to be written by the user. If 3FS is used as an SSD KV tier on the decode side, it has no model-side lead. MiniMax's MFlashKV can hide SSD reads inside computation, but it requires a model with a block-sparse indexer and a team willing to continue training. The former is closer to infrastructure; the latter is closer to co-design of model and infrastructure.

The two routes are also not at the same layer. 3FS is a file system; MFlashKV is a block-level I/O engine. To combine them, you would either put a block device under 3FS or add a directory layer above MFlashKV, redesigning interfaces, metadata and cache coherence. For a team building its own stack, pick one main route first, then consider combining them; do not run both control planes at once.

## 7. Changing the model: can MSA2's approach be copied?

Before moving MFlashKV to GLM or another model, check three preconditions: whether attention is block-sparse, whether there is a trainable indexer, and whether the KV layout can align to 4 KiB. Miss one, and both the payoff and the amount of change shift.

| Model shape | MFlashKV's role | Additional work needed | Expected effect |
| --- | --- | --- | --- |
| Dense / full attention | Capacity tier only | No block selection; every step reads the full history KV | Neither bandwidth nor latency reaches HBM-class behavior |
| Block-sparse + indexer | Can serve as the core I/O engine | Lookahead training, block alignment, cache management | Plausibly close to HBM-class behavior |
| MLA / compressed KV | Requires a new storage layout | New block format, indexer, cache management | Heavy rework; evaluate the cost-benefit |
| Sliding-window / hybrid | A relatively good fit | Put only cold history outside the window on SSD | Fairly direct integration; payoff depends on the out-of-window share |

GLM's exact attention shape should be taken from its technical report. If it is dense, MFlashKV can only be a capacity tier: every token must read the full history, and neither bandwidth nor latency is sufficient. If it has a block-sparse indexer, the route above applies: add lookahead, re-lay out blocks, continue training. If it uses MLA (an attention variant that compresses KV into latent vectors) or compressed KV, both 4 KiB alignment and block selection must be redone. If it is sliding-window or hybrid attention, it is the easiest: just put the cold history outside the window on SSD.

The paper's unadapted numbers give a direct answer. The earlier RULER-32K multi-key retrieval result, falling from 81.8% to 70.2% and then to 32.8%, is the price of adapting without training. Restoring it takes about 420 billion tokens of continued training. For a model like GLM that must preserve existing capabilities, that means a real continued-training project, not a configuration change.

There are practical constraints as well. MFlashKV's CUDA path requires Hopper or newer GPUs, DOCA GPUNetIO and RoCEv2. The Ascend path requires 950 AIV and UDMA/URMA. Ordinary GPUs and ordinary NICs do not support this path. Kernel modules and raw-disk operation also bring operational risk.

If you decide to adapt GLM, the engineering work comes down to roughly five steps.

1. **Confirm the attention shape.** Check whether GLM's attention is block-sparse and whether block size and KV layout map to 4 KiB. If it is dense, first do training-free sparsification, or give up MFlashKV's latency target.
2. **Add an index head.** Add a lightweight index head at each layer, taking the hidden state of layer n−1 or n−2 as input and outputting block scores. Distill from the existing attention first, then fine-tune jointly with the main model.
3. **Choose the lookahead distance.** Run a long-context evaluation at 1, 2 and 3 layers each, and pick the setting where both accuracy and window are sufficient.
4. **Re-lay out KV storage.** Pack K/V into 4 KiB blocks and add the cache planner, the exact-LRU pool and PD-separation scheduling.
5. **Measure I/O on the target hardware.** Measure IOPS for 4 KiB random reads, P99 (99th-percentile latency) and batched submission, then run real agent traces to see the share of read stalls. Validate every step with RULER, LongBench and business metrics. If quality drops at any step, the throughput gains downstream do not hold.

## 8. How far you can get without changing the model

Without changing GLM's weights or architecture, MFlashKV can still be used, but its role changes: from "SSD as HBM" to "SSD for capacity, with inference-side prediction hiding as much latency as possible." The levers fall into four layers.

**Request layer.** Prefix caching stores and reuses the KV of common prefixes such as system prompts, tool definitions and long documents. vLLM's Automatic Prefix Caching and SGLang's RadixAttention are of this kind. Cache-aware routing sends requests sharing a prefix to the same instance, or uses a global directory so any instance can hit. PD separation splits prefill and decode to raise utilization, but it does not reduce KV capacity.

**KV layer.** KV quantization (FP8, FP4, INT8, 2-bit; KIVI, KVQuant) and eviction (StreamingLLM, H2O, SnapKV, PyramidKV) need no weight changes, but they do need kernel support and quality evaluation. They shrink the working set and make DRAM/SSD tiering more feasible.

**Selection layer.** Quest selects blocks per query, H2O and SnapKV select tokens or blocks by attention score or heavy hitter, and InfLLM and RetrievalAttention use block-level retrieval. The selection layer scores blocks and orders the reads; it does not delete KV. The KV layer can borrow the same scores to decide which tokens to evict. These methods are training-free and can generate block lists for MFlashKV. But if the selector computes at layer n, the SSD read sits on the critical path. To prefetch one layer early, use its scores at layer n−1, or train an external predictor.

**Storage layer.** HBM holds hot blocks, DRAM holds warm blocks, SSD holds cold history, and MFlashKV serves as the I/O engine. Without model-side lookahead, prefetching can only rely on heuristics or training-free selectors, and the latency gain is conditional.

Take a GLM service with 100K context targeting 1,000 concurrent sessions: per-session KV varies with layer count, KV head count and dimension. Estimated from those parameters, it is usually in the range of a few GB to the low teens of GB. Putting 1,000 sessions entirely in HBM means several TB to more than ten TB, which is unrealistic. With FP16/BF16 as the baseline, 4-bit quantization can cut it to about a quarter, but it is still in the TB range. After prefix caching removes common prefixes such as system prompts and tool definitions, active KV may drop to a few hundred GB. Then put cold history on DRAM or SSD and keep only hot blocks in HBM. This combination needs no weight changes, but hit rate, the quality loss from quantization and eviction, and tail latency must all be measured.

| Lever | Changes model weights | Main benefit | Main cost | Fits |
| --- | --- | --- | --- | --- |
| Prefix caching / cache routing | No | Less prefill, higher hit rate | Directory and routing complexity | Agents, multi-turn chat, many common prefixes |
| KV quantization / eviction | No | Lower capacity and bandwidth use | Accuracy risk, kernel adaptation | Limited memory capacity or memory bandwidth |
| Training-free sparse attention | No | Fewer KV reads | Accuracy-latency tradeoff | Long context with acceptable approximate retrieval |
| External predictor + MFlashKV | No (a separate small side model is trained; the main model's weights are unchanged) | Hides part of the SSD latency | Extra training and inference cost | Representative traces available and tunable |
| DRAM/SSD tiering | No | More capacity, lower cost per unit | Latency, drive endurance, operations | Lots of cold history, capacity-bound |
| PD separation | No | Better overall resource utilization | Scheduling and network complexity | High concurrency, imbalanced prefill/decode ratio |

Evaluate SSD tiering and model changes only when the KV capacity bottleneck is clear and same-prefix reuse is already well exploited. If prefix caching, quantization with eviction, and a DRAM warm tier already meet the targets, there is no need to take on MFlashKV's rework and operational cost too early.

For a GLM rollout, the suggested order: first prefix caching and cache-aware routing, verifying the hit rate. Then KV quantization and eviction to shrink the working set. Then a DRAM warm tier. Finally SSD and MFlashKV. When integrating MFlashKV, start with training-free selectors such as Quest and SnapKV to generate 4 KiB-aligned blocks and prefetch them asynchronously. If read stalls remain high, then evaluate training an external predictor. Throughout, verify quality, TPOT, SSD bandwidth and wear with RULER, LongBench and real agent traces. The boundary of this route is capacity and cost: a dense model can only be a capacity tier, and only a block-sparse model has a chance to put SSD on the decode critical path.

## 9. Conclusion: the method is copyable, the engine is not

MFlashKV's central insight is to move the timing of KV block selection earlier and bring it into model design. The engine-level pieces, 4 KiB block alignment, GPU/AIV direct drive, the exact-LRU pool and PD separation, are visible engineering. What is hard to copy is the model side: MSA2's indexer, the two-layer lookahead, and about 420 billion tokens of continued training.

Three engineering principles are reusable:

- Align KV blocks to the storage's smallest read unit.
- Let the accelerator issue I/O directly, avoiding the CPU bounce.
- Provide block selection ahead of time on the model or inference side, hiding slow-storage latency inside computation.

What cannot be copied directly is MSA2's indexer and M4's sparsity pattern.

Putting KV on SSD is not a new idea. MFlashKV's value is that it publishes model selection timing, KV layout and the I/O path together, and breaks storage optimization into four layers, model, I/O path, kernel module and cluster configuration, with a complete testbed configuration in the paper. Readers can judge layer by layer what is reusable.

For model vendors, this is a route worth following. If a model is going to do sparse attention anyway, designing selection timing and storage layout together may be more effective than speculative prefetch outside the model. For business teams, MFlashKV is more of a reference design that requires model changes; deploying it as-is will not produce a 1.7% read-stall share at 768 sessions.

The 99.4% media cost gap versus HBM is not a 99.4% inference cost gap. The real accounting has to be done: GPU cost usually dominates, and SSD and network are only a part. What MFlashKV saves is HBM capacity, and against a DRAM tiering scheme it saves the DRAM too, in exchange for possibly higher SSD operational complexity and longer tail latency. For teams with long sessions, high concurrency and KV capacity as the bottleneck, that trade may pay off. For teams with short context, low concurrency and low GPU utilization, getting prefix caching and quantization right first delivers more directly.

Four things are worth watching next: whether third parties can reproduce the 768- and 1,152-session numbers, whether long-context retrieval quality holds once the M4 weights are public, end-to-end numbers on Ascend 950DT, and SSD wear and tail latency under long-term writes. Only when all four have results can SSD become the capacity tier for long-context inference in scenarios where capacity is constrained and both hit rate and prefetch window are suitable. MFlashKV has already validated this route on M4 in vendor self-tests. Whether it works on other models depends on whether a team is willing to change training for storage.

---

**Sources and notes:** This article draws on MiniMax's [MFlashKV paper](https://arxiv.org/abs/2612.09588) of December 6, 2026, the [MSA2 paper](https://arxiv.org/abs/2612.07395), the [MiniMax official blog](https://www.minimax.io/blog/mflashkv-open) and the [GitHub repository](https://github.com/MiniMax-AI/MFlashKV), as well as the [M4 technical report](https://github.com/MiniMax-AI/MiniMax-M4). All performance numbers are MiniMax's own tests and were not independently reproduced here; the M4 weights were not public as of December 9, 2026; this article did not run measurements on Ascend hardware. The methods in the no-model-change section come from each project's public documentation, and their effect depends on the model and workload.
