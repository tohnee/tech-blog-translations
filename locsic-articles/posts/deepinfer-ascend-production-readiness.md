---
title: "DeepSeek Open-Sources Its Ascend Inference Code: How Production-Ready Is the Implementation?"
date: 2026-12-09
source: https://locsic.com/thinking/deepinfer-ascend-production-readiness/
crawled: 2026-12-10
---

# DeepSeek Open-Sources Its Ascend Inference Code: How Production-Ready Is the Implementation?

> 原文：[DeepSeek Open-Sources Its Ascend Inference Code: How Production-Ready Is the Implementation?](https://locsic.com/thinking/deepinfer-ascend-production-readiness/) · Locsic Thinking

---

![DeepSeek Open-Sources Its Ascend Inference Code: How Production-Ready Is the Implementation?](https://locsic.com/media/articles/deepinfer-ascend-production-readiness/en-cover-site.png)

> This article is based on the DeepInfer repository (pinned to commit 68f0edb of December 2, 2026), the repository's official deployment Q&A document, and DeepSeek's December 1, 2026 announcement published on WeChat. We did not open the original images in the announcement directly; the production figures in it come from a sentence-by-sentence transcription and were cross-checked against a summary excerpt of Wanlian Securities' research note, which agree. The code sections are based on static reading; we ran no tests on hardware. The points on the official benchmark curves carry no printed values, so we read approximate values by pixel measurement, with an error of about 1%; every place where they are used is marked as a pixel measurement.

On December 1, 2026, DeepSeek announced that it had open-sourced DeepInfer's "production-grade inference code" for the Huawei Ascend platform. The same announcement gave data for Ascend 950DT-PC16 UBL128 (the announcement's name for this variant of the Ascend 950DT) serving real traffic for DeepSeek V4.1 Flash. Median time to first token was 277 ms, per-user speed was 137.9 tokens/s, and revenue was CNY 117.9 per card per hour. When the repository was first made public on October 20, Ascend 950 was already on the supported hardware list. At that time the Q&A document gave revenue of USD 38 per GPU-hour (off-peak price), with no Ascend figure.

Our answer to the question in the title has three parts.

- **The inference engine layer is already running in production.** Inside DeepSeek's own system, this implementation serves real traffic. Median time to first token is 72 ms slower than the comparison system, and per-card throughput is roughly one third to one half of the comparison system.
- **The numbers rest on three premises.** A 97.2% input cache hit rate, an average input length of 98,000 tokens, and off-peak pricing. If the premises change, the numbers change.
- **Two items are still missing before third parties can use it directly.** First, the cache management and load balancing components are not open-sourced; second, several fault-tolerance mechanisms go only as far as DeepSeek's own production needs. Third parties deploying on their own must fill them in.

Section 6 turns to a different angle: if you were to use DeepInfer as the base for a service of your own, how to settle the design principles, the design approach, the architecture design, and the capacity estimate, and which parts open source can supply and which you must write yourself.

## 1. From the October release to early December, the repository changed 252 files, and Ascend went from "supported" to serving production traffic

The DeepInfer repository was first made public on October 20, and its supported hardware at the time already listed NVIDIA SM100 and Ascend 950. On November 3, the official deployment Q&A document was upgraded to v0.2, adding entries on how to deploy Engram and why context parallelism (CP) and tensor parallelism (TP) are not used. On December 1, a large update was merged into the repository; the README's release notes are dated November 28. On December 2, a two-line fix was merged.

Comparing the October 21 commit with the December 2 commit file by file, the four commits in between changed 252 files in total, adding 18,671 lines and removing 10,432. GitHub's comparison page shows the changes for only 120 of those files; this count comes from a local comparison. The changes are concentrated in five places:

- The operator layer. 27 files under the `tilelang_ops/asc/` directory were changed.
- The scheduler and memory block allocation.
- The new shared-memory broadcast and copy streams.
- Movement of expert weights on Ascend.
- Cluster topology binding.

The README's release notes have four items; the operator item is labeled Ascend directly, while the runtime item carries no platform label. The two are described below.

- **Operators and numerics.** Ascend implementations were completed for three classes of fused operators: fused attention, Mega Gate, and Mega-MHC, the latter two coming from the Ascend build of DeepGEMM. The output operator for FP8 einsum was added. DeepSelect now calls a native implementation. Batch-invariant inference and deterministic sampling were added. Expert weight movement for expert parallelism load balancing (EPLB) now uses UDMA, that is, a one-sided read issued through the SHMEM interface. KV cache allocation now uses huge pages.
- **Runtime.** Target-model sampling and draft verification were merged into device graph execution, and kernels write directly to pinned host memory. The post-processing of prefill overlaps with model execution. Context parallelism, sliding window attention, EPLB, and the startup process were also optimized.

The dependencies changed as well. The NVIDIA path requires CUDA 13.2 or later, and the Ascend path requires CANN 9.3. The October version required CUDA 13 and CANN 9.2. The README further states that Ascend requires an aarch64 host. The Python dependencies on the Ascend path are the CPU build of torch 2.13.0 plus torch-npu 2.13.0.

## 2. At the production architecture layer, the two platforms share one design

To judge how far "production-grade" goes, we first need to see which parts are independent of the chip. DeepInfer uses the same `platform.py` to select a backend for the two platforms: NVIDIA uses the CUDA backend and NCCL, while Ascend uses TileLang's asc backend and HCCL. The designs below come from a single Q&A document that does not separate the discussion by platform. The corresponding parts of the engine share the same code on the two platforms; the load balancing and cache management code is not open-sourced (see Section 5), and expert weight movement takes a different path on each platform (see Table 1).

**How a request travels.** The official Q&A document gives three design goals. First, support chips from several vendors. Second, run prefill on ordinary 8-card machines and decode on supernodes of 64 to 128 cards. Third, retain the KV cache for more than 72 hours. The request path is as follows: the entry point first converts the request into a token sequence and computes the prefix hit length against the local cache directory, then hands it to the prefill load balancer. After prefill completes, the decode load balancer dispatches the request to a decode instance, and the result returns along the same path. The vision encoder is deployed separately, and its output is fed into prefill. The prefill and decode services each carry an expert-parallel load balancer.

![Figure 1｜Request path and the three-layer KV cache (redrawn from the official architecture diagram)](https://locsic.com/media/articles/deepinfer-ascend-production-readiness/en-fig1-request-path.png?locsic_rev=562e3b5f08d01229)

Figure 1｜Request path and the three-layer KV cache (redrawn from the official architecture diagram)

*[Redrawn from DeepInfer's official deployment Q&A document and architecture diagram. The entry point, the cache directory, and the two load balancers in dashed boxes are not open-sourced]*

**How parallelism is divided.** The attention part uses data parallelism (DP), and the MoE part uses expert parallelism (EP), with the same group size for DP and EP. Prefill takes the smallest size that fits in device memory, EP2 to EP8. The reason is that at prefill time each expert already receives enough tokens, so a small group balances load better and generates less inter-card traffic. Decode takes the largest size the card count allows, EP64 to EP128. The official reason is that the larger the group, the less device memory each step has to read in the MoE expert part. The official documentation explains that CP is not used, meaning a long sequence is not split across multiple cards. Of the reasons it lists, the main one is that V4.1 is fast enough even on a complete cache miss to keep the tail of time to first token within an acceptable range; in addition, testing found CP at most 5% slower than data parallelism, and it worsens the balance of expert parallelism. TP is not used either, because its communication overhead is high.

**How experts are balanced.** In addition to the experts each card is responsible for, several redundant experts are deployed as replicas of hot experts. The system tracks each expert's load over the last N steps and re-ranks experts every M steps according to the statistics; re-ranking moves the expert weights once within the group. The default prefill setting is 4 redundant experts per card, a statistics window of 100 steps, and re-ranking every 1,000 steps. The measured balance metric (the load of the slowest card divided by the average load; the closer to 1, the better the balance) is 1.074 (EP4, DP4) and 1.045 (EP2, DP2). The decode setting is 1 redundant expert per card, a window of 1,000 steps, and re-ranking every 10,000 steps; this metric is 1.090.

**The cache has three layers.** KV blocks in use sit in the device memory of the inference cards. SWA (sliding window attention) KV sits in host memory, as a single replica, not on shared storage; on a cross-machine hit it is pulled back over the 400G network. Paged KV blocks sit on a dedicated 3FS storage cluster, about 100 PiB of SSD in total. 3FS is a distributed file system whose reliability relies on 10+2 erasure coding. Each inference card corresponds to about 14.4 TB of logical capacity. The official recommendation is 20 SSDs of 30.73 TB per storage machine, with read bandwidth of at least 40 GB/s. Retention after a cache entry becomes inactive is 3 days for agent traffic and 7 days for chat traffic. The decode stage does not offload the KV cache off the card, but the KV produced by decode is still written to disk, in order to raise the hit rate of later requests. Writes of paged KV blocks use a write-back policy; write failures are not reported to the engine, and reads are strictly validated.

**How the load balancers assign requests.** The prefill load balancer sorts requests into four tiers by context length: below 16K, 16K to 64K, 64K to 256K, and 256K and above. The number of engines for each tier is adjusted dynamically according to that tier's compute demand in the previous round. Engines pull requests actively according to their remaining compute quota (the share of compute pre-allocated to each engine), so fetching a request and preparing its input can overlap with the computation of the current step. Any engine can hit any prefix, so requests are not pinned to a particular engine and are not constrained by the load of a single engine. Each prefill step has a time budget; a fitted quadratic cost model determines how many tokens the step processes, with an upper limit of 32,768. A decode request stays on the instance it is assigned to once scheduled until it finishes, and the decode load balancer decides which instance that is. It aggregates each instance's request count and total KV length, pulling the instances' two metrics toward the average. The official Q&A gives one overall figure: the production result is about 80% of the offline benchmark with ideal balance. The Q&A does not say which metric is compared.

**Scaling and fault tolerance.** Prefill decides the machine count by the number of uncached tokens, and decode by the number of running requests. Each adjustment has a rate limit, and the machine count has upper and lower bounds. The deployment keeps a portion of redundant quota to absorb traffic fluctuations, and scale-down is prohibited when quota utilization is above 0.8. After a decode instance receives a shutdown notice it has a grace period of 1 minute to hand over its unfinished requests together with their KV to another instance all at once. Restarts take minutes; fault tolerance relies on quota redundancy and request-level rerouting. In a large-EP deployment all cards of one instance form a single communication domain, so a failure of any card makes the whole instance unavailable, and at restart the platform re-determines the EP size according to the number of healthy cards.

The differences between the two platforms lie in the implementation details covered in the next section.

## 3. The Ascend side completed the operators and changed memory, expert weight movement, and scheduling

**Operators.** There are three classes of compute kernels on Ascend. Of the kernels written in TileLang, the `asc/` and `cuda/` directories each define 55, the same count. The Ascend builds of external libraries supply fused operators. The fused attention named in the README is a kernel from FlashMLA. It fuses the RMSNorm and RoPE of the query vector q\_b into the attention computation beforehand, and fuses the RoPE conjugate of the output and FP8 quantization after the attention computation. The separate kernels before and after the attention kernel, along with the write-out and read-back of intermediate results, are all removed. Mega Gate, Mega-MHC, and the FP8 einsum output come from the Ascend build of DeepGEMM. DeepSelect now calls the native implementation directly. The third class consists of operators shipped with torch\_npu, used in only one place, the vision encoder's attention; a code comment states that it is a temporary substitute.

MoE has two compute paths. One dispatches tokens first, then does grouped matrix multiplication, and merges last; the other is Mega MoE, which completes all three steps in one call. In the code, Mega MoE on Ascend is enabled only for the "FP8 activation times FP4 weight" combination, while on the NVIDIA path all three precision combinations are enabled and the parallel group is required to lie within an NVLink domain. The weights of the experts that production MoE routes to are in MXFP4 format. Whether the activation is FP8 depends on the model configuration, which is not visible in the repository, so we can only infer from the weight format that production traffic takes the Mega MoE path (our inference).

**Memory.** The KV cache is allocated in 1 GiB huge pages of device memory, and the allocation size of each KV cache segment is rounded up to a multiple of 1 GiB. At startup each card averages the available KV memory and aligns it down to 1 GiB, giving a single budget. Then the smallest free space across all cards' huge page pools is compared with this budget; if it is lower, it replaces the budget. Finally this is converted into a block count by the size of each block, and all cards use the same block count. In other words, within one instance the KV cache capacity is determined by the card with the least free space in its huge page pool.

Engram is a component of the model; its vocabulary is split into multiple shards along the vocabulary dimension. On the NVIDIA path the vocabulary sits in host memory, each process (rank) keeps only one shard, and at the start of the forward pass it is moved into device memory with a one-sided RDMA read. Offload to host is not supported on Ascend, so the data stays entirely in NPU memory, and this portion of memory is no longer available to the KV cache.

**Expert weight movement.** As described in Section 2, re-ranking experts requires moving the weights once within the group; the repository calls this expert shuffle. In the October code, the NPU did not yet support intra-group transfer. The current procedure has six steps per layer:

1. Write this layer's weights into the card's mirror region. The mirror region is the copy of the weights on this card that is reserved for other cards in the group to read.
2. Synchronize the whole group to confirm that every card has finished writing.
3. Issue remote reads to the other cards in the group on a dedicated stream.
4. While the remote reads are in progress, complete the intra-card copy on the current stream.
5. Wait for the remote reads to complete.
6. After re-ranking, the same expert may occupy several positions on this card; these positions are copied from the replica that has already been filled, and the group then synchronizes once more.

With this arrangement, the remote reads and the intra-card copy can overlap. The number of queue pairs (the RDMA send and receive endpoints) used for communication is set by the number of cards in the group: 4 for no more than 8 cards, and 1 for more than 8. A code comment says 4 are for direct connection within one machine and 1 is for cross-machine. A 16-card host running EP16, with 16 cards in the group, has only 1 queue pair; the repository has no data on the effect on bandwidth. The number of queue pairs cannot be changed after initialization.

**Scheduling.** The October version's asynchronous scheduling only deferred the post-processing of decode steps to the next step. After this update, prefill steps work the same way. Taking step N, which is running on the device, as the reference, the official Q&A document describes this CPU sequence in four steps, and the order in the code is the same: schedule step N+1 (schedule(N+1)), launch its forward pass (launch\_forward(N+1)), process the result of step N (post-process(N)), and launch the sampling of step N+1 (launch\_sample(N+1)). The CPU processing of step N's result thus overlaps with the device computation of step N+1. When a prefill is split into multiple chunks, in-flight chunks count toward the "cached length", and both scheduling and KV reservation include them. After the last chunk completes, the sampled tokens and the placeholder draft tokens are handed to the first decode step directly on the device. Abandoning an in-flight prefill midway requires first finishing the writes of pending data, then releasing the KV blocks.

Sampling by the target model and verification by the draft model (the two steps of speculative decoding) are merged into one device graph. The graph includes output normalization, matrix multiplication, applying the bitmask for structured output, sampling, draft verification, and writing results back. The device graph is captured separately per batch size, and it shares a memory pool with the main model and the draft model. Tokens, logprobs, and the various counters are written by the kernels directly into pinned host memory; the bitmask for structured output is a pinned CPU tensor that the kernels inside the graph read directly. Post-processing then waits on a single event instead of copying each item from device to host. On the NPU, `torch.cuda.CUDAGraph` is still called, and torch\_npu maps it onto the NPU's graph mechanism.

The runtime has several other changes, of which the copy stream and the shared-memory broadcast are shared by the two platforms. The copy stream merges multiple small host-to-device copies within a step; those not exceeding 64 KiB are first assembled in pinned memory and then sent in one pass, while large tensors are still zero-copy. The shared-memory broadcast is used to send Python objects synchronously to all processes in a context parallelism group; in the October version it was 461 lines of Python, and it is now a lock-free byte-stream ring written in C++, with only 104 lines of Python left. The two-line fix of December 2 disables torch\_npu's host task queue during initialization on the Ascend platform. The repository gives no reason. One clue is in the copy stream code: before it calls an Ascend runtime interface directly, it must first drain torch\_npu's host task queue. This is our conjecture.

**Deployment constraints.** Processes divide the physical cores evenly by device and are bound to the NUMA node where the device sits. A 16-card host has three hard requirements, and the process fails to start if they are not met: the number of physical cores must be divisible by the number of devices, hyperthreading must be either fully on or fully off, and devices on the same CPU must belong to the same NUMA node. A 128-core 16-card host gives 8 cores per card, while a 56-core host cannot start (our calculation from the code's rules, not verified on hardware). The official documentation says that the first run on Ascend may take more than 20 minutes to compile kernels.

Table 1 puts the differences between the Ascend path and the NVIDIA path side by side.

| Item | Ascend path | NVIDIA path |
| --- | --- | --- |
| Engram's vocabulary | Entirely in NPU memory | Host memory, one-sided RDMA read |
| Enabling condition for Mega MoE | FP8 activation × FP4 weight only | All three precision combinations enabled, within an NVLink domain |
| Timing inside a device graph | Not supported | Supported |
| keep\_graph parameter of graph capture | Not supported | Supported |
| Fused matrix multiplication in the vision encoder | Absent | Present |
| Path for expert weight movement | SHMEM's UDMA one-sided read | Symmetric memory |

*Table 1｜Differences between the Ascend path and the NVIDIA path, based on the code at repository commit 68f0edb.*

## 4. The gap is in throughput: per-card throughput of roughly one third to one half of the comparison system, and median time to first token 72 ms slower

The production figures in the announcement come from real traffic between 16:00 and 18:00 on December 1. The comparison system column is not named; the repository's Q&A document mentions SM100 only in the revenue sentence, and the Wanlian Securities research note summary also names it as SM100. The offline benchmarks in the repository, in contrast, are labeled: Ascend 950 against SM100. This serves as supporting evidence that the comparison system in the production data is the SM100 (our inference).

| Stage | Metric | Ascend 950DT-PC16 UBL128 | Comparison system | Ascend / comparison system |
| --- | --- | --- | --- | --- |
| prefill | Per-card throughput at full load, excluding cache hits | 26,030 tokens/s | 77,740 tokens/s | 33.5% |
| prefill | Per-card throughput at full load, including cache hits | 929,600 tokens/s | 2,776,000 tokens/s | 33.5% |
| prefill | Time to first token P50 | 277 ms | 205 ms | 72 ms slower |
| prefill | Time to first token P90 | 459 ms | 380 ms | 79 ms slower |
| decode | Per-card throughput | 7,409 tokens/s | 17,840 tokens/s | 41.5% |
| decode | Per-user speed | 137.9 tokens/s | 238.9 tokens/s | 57.7% |
| Revenue | Per card per hour, off-peak price | USD 17.6 (CNY 117.9) | USD 47.5 (CNY 318.1) | 37.1% |

*Table 2｜Production data. The figures are taken from the table in the announcement; the ratio column is our calculation. Premises shared by both columns: average input cache hit rate of 97.20%, average input length of 98,440 tokens, KV cache retained for more than 72 hours after becoming inactive. The prefill-to-decode card ratio is 1.24:1 on the Ascend side and 1:1 for the comparison system. Revenue is converted at 80% prefill load.*

These numbers must be read together with three premises.

- **Most inputs are not recomputed.** The average input length is 98,440 tokens, and the average input cache hit rate is 97.2%. A rough calculation from Table 2: an average request has about 2,756 uncached tokens; at the per-card prefill throughput excluding cache hits, the two sides take about 106 and 35 ms respectively, a difference of about 70 ms, comparable to the 72 ms gap in median time to first token. After removing this part, what remains on both sides is around 170 ms. This estimate is crude: it assumes the uncached part is computed on one card at full-load throughput, ignores attention over the cached prefix, and a median is not the latency of the average request (our calculation).
- **The throughput gap is larger than the latency gap.** Per-card prefill throughput is 33.5% of the comparison system, decode is 41.5%, and per-user speed is 57.7%.
- **Revenue is converted at the off-peak price.** A footnote to the announcement gives the method. The off-peak unit prices per million tokens are CNY 0.02 for cache hits, CNY 1 for misses, and CNY 4 for output, with prefill computed at 80% load. The figures can be recomputed under these conditions. On the Ascend side, prefill yields about CNY 127.0 per card per hour and decode about CNY 106.7, which weighted by the 1.24:1 card ratio gives CNY 117.9. For the comparison system, the two sides yield about CNY 379.3 and CNY 256.9, which weighted 1:1 gives CNY 318.1. Both figures match the announcement (our calculation). Spread across the cards, Ascend's CNY 117.9 comes to about CNY 70.3 from prefill and CNY 47.6 from decode per card. This is revenue; hardware depreciation and electricity are not deducted.

![Figure 2｜Decode benchmark: per-card output throughput versus concurrency per replica (redrawn from the official curves)](https://locsic.com/media/articles/deepinfer-ascend-production-readiness/en-fig2-decode-pareto.png?locsic_rev=0cb07d64ca3a9f9c)

Figure 2｜Decode benchmark: per-card output throughput versus concurrency per replica (redrawn from the official curves)

*Redrawn from the decode benchmark chart in DeepInfer's official repository; values are our pixel measurements, with an error of about 1%. Each side uses 64 cards with the same configuration: EP64DP64, 384+64 experts, context 131,072, fixed nextn=3 (the number of draft tokens per round), acceptance rate assumed at 75%. This is the offline benchmark configuration and differs from production: in production the draft is 5 tokens at a time, with variable-length verification.*

The offline benchmark curves in the repository show where the gap appears. The decode test uses 64 cards on each side with the same configuration; see Table 3. The two sides are labeled Ascend 950 and SM100 in the repository.

| Concurrent requests per replica | Ascend per-card throughput | Comparison system per-card throughput | Ascend per-user speed | Comparison system per-user speed |
| --- | --- | --- | --- | --- |
| 8 | 2,650 tokens/s | 2,810 tokens/s | 332 tokens/s | 352 tokens/s |
| 16 | 4,730 tokens/s | 5,430 tokens/s | 295 tokens/s | 339 tokens/s |
| 32 | 6,810 tokens/s | 10,500 tokens/s | 213 tokens/s | 327 tokens/s |
| 64 | 8,380 tokens/s | 18,000 tokens/s | 131 tokens/s | 282 tokens/s |
| 128 | 9,140 tokens/s | 23,900 tokens/s | 71.4 tokens/s | 187 tokens/s |
| 256 | 9,950 tokens/s | 27,700 tokens/s | 39 tokens/s | 108 tokens/s |

*Table 3｜Per-card throughput and per-user speed at each decode concurrency level. Values are our pixel measurements of the official curves, with an error of about 1%; per-card throughput approximately equals concurrency times per-user speed, which holds at all six points.*

At low concurrency the per-card throughput of the two sides is close. The higher the concurrency, the wider the gap; at 256 concurrent requests Ascend's per-card throughput is about 36% of the comparison system (our calculation). From 64 to 256 concurrent requests, Ascend's per-card throughput gains only about 1,570 tokens/s, while per-user speed falls from about 131 to about 39 tokens/s. The prefill curves are similar. At 32,768 tokens processed per rank per step, per-card throughput is about 31,800 tokens/s on Ascend and about 88,000 tokens/s on the comparison system (also pixel measurements). In this test set Ascend uses 8 cards and the comparison system uses 4.

![Figure 3｜Composition of revenue per card per hour (our calculation)](https://locsic.com/media/articles/deepinfer-ascend-production-readiness/en-fig3-revenue-split.png?locsic_rev=5d592ef1ff5ce3d1)

Figure 3｜Composition of revenue per card per hour (our calculation)

*Recomputed from the unit prices, load, and card ratio in the announcement's footnote. Ascend's CNY 117.9 and the comparison system's CNY 318.1 can both be reproduced.*

Whether the gap comes from compute, bandwidth, or communication cannot be determined by this article. The repository has not published measured utilization data. The code does compute utilization, but the denominator is only a compute constant hard-coded by platform (432 for Ascend, 2,250 for SM100, with the code taking 2,500 on arm hosts, in BF16 TFLOPS), which by itself cannot distinguish the three possibilities.

## 5. What is open-sourced is the "good enough for our own production" form; third parties must add fault tolerance themselves

**Scope of the open source.** The official Q&A states that the KV cache management and load balancing components are tightly coupled with internal infrastructure and their code is not yet fully open-sourced. Functions such as prefix matching, cross-instance routing, and the global cache directory are designed in the documentation but not implemented in the repository.

**Three trade-offs and one gap.**

- **The shared-memory broadcast has no timeout.** A code comment states that waiting is a pure user-space spin with no liveness detection; if any peer exits abnormally, the current process spins forever. Single-node reconnection is not supported, and only a whole-group restart is possible. This broadcast is created only when the context-parallel group spans more than one card, and production does not use context parallelism, so it is not part of DeepSeek's production configuration (our inference). Only deployments that turn on context parallelism run into this limit.
- **When memory runs short, preempted requests end directly.** When KV blocks are insufficient, a preempted request by default ends directly, with the finish reason "insufficient system resources", and is not recomputed. Recompute is off by default in the configuration, and an assertion requires it to stay off. The point of the comment is that once KV usage passes the 90% watermark, multiple unfinished prefill chunks cannot resume, and recompute is not restored until this problem is solved. Retries must be handled by the caller (our inference).
- **Expert weight movement has no fallback.** A failed check on the movement path raises an exception directly; the Python code that calls it neither catches it nor has a fallback branch.
- **Features not yet available on Ascend.** Timing inside a device graph, the keep\_graph parameter of graph capture, and fused matrix multiplication in the vision encoder exist only on the NVIDIA path. The vision encoder's attention on Ascend calls an operator shipped with torch\_npu, a placeholder until the fused operator is ready. The platform layer has two comments marked as temporary: one waits for a torch\_npu fix, the other is a substitute implementation to be removed once the fused ViT operator is in place.

**One discrepancy between documentation and code.** The README says asynchronous scheduling is "enabled by default", but the code takes the default value by engine type, and engines of the PROMPT type (prefill-only engines) have it off by default.

## 6. Building an Online Service on DeepInfer: High-Level Design

This chapter is for engineering teams building their own inference service. It gives a design at high-level design (HLD) granularity, covering **overall design, flow design, and component design** as well as **capacity estimate and staged rollout**, and it fills in the architecture contracts, sequence boundaries, and the handles service engineering needs for go-live and troubleshooting. The interface divisions, architecture trade-offs, capacity examples, and operational recommendations here are engineering designs derived from the repository code, the official Q&A, and the architecture; none was measured on Ascend hardware. The production throughput comes from the announcement, the 0.8 scale-down threshold and the one-minute grace period come from the official Q&A, and the 90% watermark comes from the repository code.

### 6.1 Overall design

#### 6.1.1 Foundation boundary and core design principles

What DeepInfer's open-source code provides is a **compute and execution foundation**: Prefill/Decode inference execution, asynchronous scheduling, chunk splitting, Ascend-path 1 GiB huge-page KV allocation, EPLB's UDMA weight movement, and PD engine-side primitives such as `init_pd_split`, `send_processed_prompts`, and `copy_decode_states` together with storage hooks such as `do_save_kvcache`; **online access, routing and scheduling, KV cache management, cluster orchestration, and the fault-tolerance loop** are filled in by an external control plane and service layer.

The high-level design follows five key design ideas and principles:

1. **Minimal intrusion into the engine kernel, control plane hung outside:** keep the scheduler, graph execution, EP/DP group communication, and low-level operators as untouched as possible, so that repository upgrades bring fewer merge conflicts; wrap only three places in a thin layer, the **online Serving Wrapper**, the **KV cache hook adapter**, and **instance state and metrics exposure**, while fast-changing routing, scaling, and multi-tenancy logic all live outside.
2. **Contracts first:** lock down the state fields the engine reports, the KV check and read/write protocol, and the control plane's routing and orchestration interfaces, before developing or adopting external components.
3. **A weakly consistent directory finds candidates, strong validation decides reuse:** the global cache directory can be weakly consistent through TTL or sampling, used only to pick candidate instances and estimate load; the prefix length actually reusable must be confirmed by a hash-chain check (CHECK) over `kvcache-store` metadata plus read validation, and a stale directory at worst degrades to more computation, never to skipping recomputation on an approximation.
4. **Decouple the request path from the control plane:** entry routing, prefix check, and the two load-balancing tiers follow the low-latency request path; scaling, P/D ratio adjustment, re-deriving the EP size, draining, and tenant quota follow the control-plane lifecycle path, and neither blocks the other.
5. **Canaried and reversible:** each control-plane capability has its own switch and versioned traffic split; when the control plane misbehaves, the data plane automatically falls back to basic tiering plus round-robin or least connections.

#### 6.1.2 Overall architecture layering and responsibility consolidation

The system is divided into five cooperating layers, each with its own control and boundary:

- **Access and routing layer (stateless, replicated):** handles protocol access, tokenize, the prefix hash-chain CHECK, four context-length tiers (`<16K`, `16K–64K`, `64K–256K`, `≥256K`), and versioned canary routing.
- **Two-tier load-balancing layer:**
- **Prefill side:** routes requests by tier to the matching pool and queue, and engine instances holding the remaining compute quota or time budget pull them as needed (Pull) or receive them by quota, so that no single instance is overwhelmed by a long context or a burst of misses.
- **Decode side:** aggregates the candidate instances' active request counts and total KV length and routes toward the mean; once a request lands on a Decode instance it keeps strong stickiness until generation ends, avoiding frequent cross-instance state migration.
- **Cache and storage layer:** inference-card device memory (Ascend-path 1 GiB huge pages) holds active KV blocks; host memory holds the single-replica SWA KV (cross-machine hits are pulled over the 400G network); `kvcache-store` manages metadata, prefix CHECK, `fetch/swap-in`, and asynchronous write-back in one place, with 3FS distributed storage underneath (10+2 erasure coding, planning at roughly the 100 PiB level, with a storage-node read bandwidth reference of ≥40 GB/s).
- **Engine and operator execution layer:** runs the DeepInfer engine (on Ascend, an `aarch64` host + CANN 9.3 + TileLang `asc` backend + HCCL/SHMEM UDMA), executing the `schedule(N+1)` / `launch_forward(N+1)` / `post-process(N)` / `launch_sample(N+1)` asynchronous pipeline, plus device-graph sampling with draft verification.
- **Cluster orchestration and observability layer:** based on Kubernetes and a scheduler (in the spirit of Volcano or Kthena), it manages P/D instance start and stop, ratio adjustment, draining on scale-down, re-deriving the EP size from the healthy cards after a single-card failure, and tenant quota; Prometheus and Grafana collect metrics and drive alerting and high-watermark protection.

> **Ascend node admission and runtime hard constraints (SE admission checklist):**
>
> 1. The host architecture is `aarch64`; a 16-card host must satisfy core count divisible by device count, a consistent hyperthreading state, and devices on the same CPU in the same NUMA node, with process core and NUMA binding done properly;
> 2. The first run may spend over 20 minutes compiling operators and kernels; the image must warm and pin the compile cache, and the container `startupProbe` timeout must exceed the compile window (≥30 minutes, for example) so that the process is not killed and restarted during compilation;
> 3. The pod `terminationGracePeriodSeconds` must exceed the Decode offline migration grace period (≥90 seconds, for example, covering the 1-minute grace period and the wrap-up).

### 6.2 Flow design

#### 6.2.1 Main flow of an online request and the PD handoff

1. **Access and prefix check:** the entry point receives the request, completes tokenize and tenant authentication and quota checks, computes the prefix hash chain and issues a CHECK to `kvcache-store` to obtain the validated reusable prefix length and the miss interval, sorts the request into one of the four context-length tiers, and produces a versioned routing decision.
2. **Prefill pool selection and execution:** the entry point or Prefill load balancer picks the target Prefill pool from the tier and the cache candidate information; a Prefill instance with remaining compute quota pulls requests as needed or receives them by scheduling, solves for the per-step token limit (≤32,768) within the time budget using the quadratic cost model, splits chunks and runs the forward pass, and writes the resulting KV blocks to the matching cache or storage layer.
3. **PD state handoff and Decode routing:** once Prefill finishes its last chunk and the target KV and state are ready, the engine side triggers the PD handoff (passing prompt and state plus KV references and readiness signals through primitives such as `send_processed_prompts` / `copy_decode_states`); the Decode load balancer picks a Decode instance balanced by each instance's active request count and total KV length, and locks the following Decode steps until the request finishes. If the KV is not ready or validation fails, the handoff layer waits for readiness as agreed or degrades to recomputation, so that Decode never reads an unfinished state.
4. **Streaming output and cache write-back:** the Decode instance generates tokens step by step and streams them back to the client; newly generated KV blocks are written back asynchronously to `kvcache-store` through the `do_save_kvcache` hook (a write-back failure does not block the main request, and reads are strictly validated) for later requests to reuse.

#### 6.2.2 Scaling, draining, and failure recovery

- **Scaling and scale-down protection:** Prefill scales on the uncached-token demand and Decode on the in-flight request count, both with a per-step rate limit and instance bounds; scale-down is prohibited while the pool's quota utilization is above `0.8`.
- **Cache invalidation and stampede protection:** when a hot prefix misses or expires and the uncached tokens surge, the Prefill side applies queueing and admission control by tier and compute quota, so that a sudden full recomputation does not punch through the Prefill pool.
- **Graceful offline and KV and request migration:** after a Decode instance receives a shutdown notice it enters a grace period (1 minute, say), stops accepting new requests, and migrates unfinished requests together with their KV state to other healthy instances; if requests remain when the grace period expires, they are force-removed under the timeout policy and the client reconnects, so that nothing hangs forever.
- **High-watermark preemption and single-card failure recovery:**
- When KV occupancy approaches the high watermark (above 90%, say), the admission and Prefill scheduling layers apply backpressure and rate limiting early to reduce failed chunk resumptions; if preemption happens for lack of resources and the engine does not recompute by default, the gateway or client resends with **exponential backoff plus jitter and a retry cap**, avoiding a retry storm at the high watermark.
- In a large-EP instance a single failed inference card makes the whole communication domain unavailable: the orchestration layer marks the instance unhealthy, removes it from traffic, re-derives the EP size from the remaining healthy cards, rebuilds the instance, and reroutes requests.

### 6.3 Component design

#### 6.3.1 Specification of in-house and adapted core components

| Component | Role | Key inputs / interfaces | Key outputs / behavioural contract | Exception and degradation policy |
| --- | --- | --- | --- | --- |
| **Serving Wrapper** | Wraps the offline engine entry as an online service, taking requests, streaming responses, and the PD and KV hooks | Online requests, prefix hit length, PD handoff instructions, the `do_save_kvcache` hook | Drives engine execution, streams output tokens, triggers state handoff and KV write-back | Engine exceptions or timeouts return structured errors, triggering gateway rerouting and backoff retries |
| **State metrics collector** | In-engine instrumentation plus a lightweight metrics port, exposing the real runtime state to the control plane | Scheduler queues, KV block manager, device health | Exposes health, remaining compute quota or step budget, queued and in-flight requests, and KV occupancy | A metrics scrape timeout marks the instance stale; the LB lowers its weight and limits new dispatch |
| **Entry router** | Stateless routing front end for tokenize, prefix CHECK, four-tier sorting, and canarying | Raw request, tenant information, the `kvcache-store` CHECK interface | Versioned routing decision, tier label, validated prefix length | A CHECK timeout or failure degrades to context-length tiering plus round-robin fallback |
| **Two-tier load balancer** | Prefill schedules by tier and quota or pull; Decode picks by request count and KV length with stickiness | Four-tier requests, per-instance metric snapshots, cache candidate information | Prefill pool or pull permits, sticky Decode instance binding | Missing metrics degrade to least connections or round-robin, while Decode stickiness is still strictly held |
| **`kvcache-store` service** | Manages KV metadata, prefix hash-chain CHECK, on-demand `fetch/swap-in`, and write-back | Block and prefix hash chains, read and write requests, tenant and TTL policy, 3FS storage | Validated hit length, KV block data flow, asynchronous write-back results | A write-back failure raises an asynchronous alert without blocking inference; reads must be validated, and a failed validation recomputes |
| **PD cluster orchestrator** | Manages P/D instance lifecycle, P/D ratio, failure-triggered EP re-derivation, scaling, draining, and tenant quota | Cluster load metrics, node and NPU health events, tenant queue quota | Instance start, stop, and scaling instructions, 1-minute grace-period drains, EP re-derivation from the healthy cards | No scale-down above 0.8 utilization; a single-card failure isolates the whole domain and rebuilds; startup probes accommodate >20 min compilation |

#### 6.3.2 Division of labour for open source and ecosystem components (references from public material up to early December 2026)

- **Reused directly or connected to the foundation:** 3FS (MIT-licensed distributed storage, connected to `kvcache-store`), Prometheus/Grafana (metrics collection and dashboards), Kubernetes (basic orchestration, PDBs, graceful shutdown, node affinity), and Volcano (queueing and basic scheduling).
- **To build or adapt deeply:** the Serving Wrapper, engine state instrumentation and the metrics port, the complete `kvcache-store` service, four-tier sorting and prefix CHECK logic, the Prefill and Decode two-tier load balancing, a production endpoint picker (the bundled EPP is for conformance testing only), PD orchestration, and the controller that re-derives the EP size after a single-card failure.
- **Ecosystem references (not drop-in):** Gateway API Inference Extension (a gateway routing framework reference), Kthena (a reference for PD resource and instance-orchestration modelling), LMCache (a reference for multi-process caching on Ascend), and SGLang (a reference for prefix-tree and cache-aware routing; `llm-d` had no Ascend backend support at the time).

#### 6.3.3 Observability handles for service-engineering troubleshooting

In the early days after go-live, watch five groups of metrics (the metric names below are illustrative engineering names, not fixed names built into the repository) to locate quickly whether a bottleneck is compute, cache, or control plane:

- **Latency and queueing:** `ttft_p50_p90`, `tpot_p50_p99`, and Prefill and Decode queue depth and wait time.
- **Cache and storage:** `kvcache_check_latency`, prefix hit rate, KV validation failure and recomputation rate, and 3FS read and write throughput and latency.
- **Memory and preemption:** KV device memory and huge-page occupancy, high-watermark (above 90%, say) alert state, and preemption drop and retry counts.
- **Load balancing and stickiness:** how far each instance's active request count and total KV length deviate from the mean, Decode stickiness hit rate, and the routing version distribution.
- **Lifecycle and hardware:** how often scale-down was blocked by the `0.8` quota red line, Decode drain duration and timeout rate at the 1-minute mark, the number of EP re-derivations triggered by single-card failures, and kernel compile time.

### 6.4 Capacity estimate and staged rollout

#### 6.4.1 Capacity model and worked examples

Estimate the card requirement separately for Prefill, which handles uncached input tokens, and Decode, which generates output tokens (using the production Ascend baseline in the announcement: `26,030 tokens/s` for Prefill excluding cache hits and `7,409 tokens/s` for Decode; the figures below are an ideal steady-state calculation that ignores queueing, network, and integer instance granularity):

Prefill cards ≈ requests per second (QPS) × average input length × (1 − cache hit rate) ÷ 26,030; Decode cards ≈ requests per second (QPS) × average output length ÷ 7,409.

With **an average input of about 98,000 tokens (the Table 2 mean is 98,440; rounded to 98,000 for the calculation), a cache hit rate of 97.2%, and an average output of 600 tokens**:

- **10 QPS (ratio reference):** about `1.05` Prefill cards and about `0.81` Decode cards, a P/D ratio of about `1.3:1`.
- **Working back from the 64P + 64D economical unit:** at about `600 QPS`, about `63` Prefill cards and about `49` Decode cards (P/D ratio about `1.3:1`, with about `15` Decode cards left over).
- **Filling 64 Decode cards:** about `790 QPS`, corresponding to about `83` Prefill cards.

**Sensitivities and extra capacity items:** at `600 QPS`, if the cache hit rate drops from `97.2%` to `90%` or `80%`, Prefill demand rises from about `63` cards to about `226` or `452` (**the hit rate is the first sensitivity for Prefill**); if the average output rises from `600` to `1,000` tokens, Decode demand rises from about `49` cards to about `81` (**output length is the first sensitivity for Decode**). Real planning also has to assess:

- **KV device memory and host memory capacity:** combining the concurrent request count, context length, and KV bytes per token, estimate active KV device memory and SWA host memory headroom, aligned to 1 GiB huge pages;
- **KV storage capacity and read bandwidth:** combining retention periods (3 days for agents and 7 days for chat, say), write and hit-read volumes, and erasure-coding overhead, check whether 3FS capacity and node read bandwidth become the long-context bottleneck;
- **Supernode and redundancy headroom:** align to supernode specifications such as 64 or 128 cards, and reserve headroom for traffic fluctuation and the `0.8` scale-down red line.

#### 6.4.2 Staged rollout path (observability first, then routing and caching, finally orchestration and fault tolerance)

1. **Stage 0 (single instance and compile warm-up):** wrap the Serving Wrapper, complete Ascend host core and NUMA binding plus kernel compile cache warm-up, and verify single-instance output correctness.
2. **Stage 1 (observability + prefix CHECK + caching):** wire in metrics monitoring, entry-point tokenize, and prefix CHECK, and get local or shared KV cache working; **before the shared-cache hit rate is validated, reserve capacity at a `0%` hit rate**.
3. **Stage 2 (two-tier load balancing):** bring up four-tier sorting, Prefill quota and pulling, and Decode balancing by request count and KV length with stickiness, then recompute P/D capacity from the measured hit rate.
4. **Stage 3 (PD orchestration and the fault-tolerance loop):** bring up scaling, the 1-minute drain and migration, the 0.8 utilization scale-down protection, and EP re-derivation after a single-card failure, and land high-watermark backpressure and rate limiting, cache stampede protection, probe timeouts, and client backoff retries.
5. **Stage 4 (multi-tenancy and the global directory):** complete multi-tenant isolation and quota plus extension of the global cache directory, and finish versioned canary traffic splitting and the alerting loop.

## Conclusion

Back to the question in the title. The open-sourced implementation reaches different degrees of completeness on three things.

- **The inference engine is running in production.** The Ascend side has completed the operators, memory allocation, and scheduling, and its differences from the NVIDIA path are the items listed in Table 1. Ascend's per-card throughput is roughly one third to one half of the comparison system, median time to first token is 72 ms slower, and the latency, throughput, and revenue figures have all been published.
- **The numbers rest on three premises.** A 97.2% input cache hit rate, an average input length of 98,000 tokens, and off-peak pricing; see Section 4. For a workload with a lower cache hit rate, both the prefill compute and the revenue would change.
- **Two items are still missing before third parties can use it directly.** First, the cache management and load balancing components are not open-sourced, and third parties must implement them themselves. Second, several fault-tolerance mechanisms go only as far as DeepSeek's own production needs: preempted requests end directly, expert weight movement has no fallback, and third parties deploying on their own must fill these in. The broadcast's lack of a timeout is encountered only when context parallelism is turned on.

Four things are worth following up on:

- Whether the repository adds a timeout and liveness detection to the broadcast, and whether it restores recomputation of preempted requests.
- How the Ascend implementations of the external libraries are updated.
- When the temporary torch\_npu workaround and the placeholder implementation of the vision encoder's attention are removed.
- Whether any third party publishes data on deploying this code on Ascend.

## Sources and verification notes

The DeepInfer links in this article are pinned to commit 68f0edbe7f273b2465303b014a5b763b0d3643df (December 2, 2026). The source pages with line numbers, the evidence file matched item by item, and the measurement results for the four official curves (with annotated images) are stored along with this article's archive.

1. [DeepInfer README](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/README.md): dependency versions, supported hardware, release notes, benchmark hardware.
2. [DeepSeek V4.1 Flash Inference Deployment Q&A](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/doc/inference_deployment_qa.md): production architecture, parallelism strategy, expert load balancing, cache tiers, load balancing, scaling and fault tolerance, revenue per accelerator-hour by platform.
3. [platform.py](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/deepinfer/platform.py), [asc\_utils.cpp](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/csrc/asc_utils.cpp), [worker/base.py](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/deepinfer/worker/base.py): platform backends, huge page allocation, KV memory budget, task queue switch.
4. [mlp.py](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/deepinfer/model_executor/models/v4_modules/mlp.py), [parallel\_state.py](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/deepinfer/model_executor/parallel_utils/parallel_state.py), [attention\_backend.py](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/deepinfer/model_executor/layers/attention_backend.py): enabling condition for Mega MoE, call sites of fused attention.
5. [eplb/shuffle.py](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/deepinfer/model_executor/eplb/shuffle.py), [udma\_copy.cpp](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/csrc/eplb/asc/udma_copy.cpp): steps of expert weight movement and the number of queue pairs.
6. [worker.py](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/deepinfer/worker/worker.py), [scheduler.hpp](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/csrc/engine/scheduler.hpp), [arg\_utils.py](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/deepinfer/engine/arg_utils.py), [target\_sampling\_cuda\_graph\_runner.py](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/deepinfer/worker/target_sampling_cuda_graph_runner.py): per-step execution order, handling of in-flight prefill, default value of asynchronous scheduling, capture scope of the device graph.
7. [copy\_streams.cpp](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/csrc/copy_streams.cpp), [shm\_broadcast.cpp](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/csrc/shm_broadcast.cpp), [config.py](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/deepinfer/config.py), [sequence.hpp](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/csrc/engine/sequence.hpp): copy merging, fault-tolerance boundary of the broadcast, preemption configuration and finish reason.
8. [topology/cpu.py](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/deep_cluster/topology/cpu.py), [device.py](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/deep_cluster/hardware/device.py), [examples/README.md](https://github.com/deepseek-ai/DeepInfer/blob/68f0edbe7f273b2465303b014a5b763b0d3643df/examples/README.md): constraints on process binding, the utilization denominator constants, first-run compile time.
9. [Official benchmark curves](https://github.com/deepseek-ai/DeepInfer/tree/68f0edbe7f273b2465303b014a5b763b0d3643df/doc/images): Prefill and Decode Pareto charts, one set each for Ascend and SM100.
10. DeepSeek's WeChat announcement of December 1, 2026: the production data table and its footnotes. We did not open the original images directly; the figures are taken from a sentence-by-sentence transcription and cross-checked against a summary excerpt of Wanlian Securities' research note of December 2, 2026.
11. [vLLM documentation: Disaggregated Prefilling (experimental)](https://docs.vllm.ai/en/latest/features/disagg_prefill.html): how to configure KV connectors and PD disaggregation.
12. [vllm-ascend documentation: Using Volcano Kthena](https://docs.vllm.ai/projects/ascend/en/v0.13.0/user_guide/deployment_guide/using_volcano_kthena.html): deployment instructions for PD disaggregation with Kthena on Ascend NPUs.
13. [Kthena repository](https://github.com/volcano-sh/kthena): the code and examples entry point. The description of Kthena in this article is taken from source page 12 (the vLLM-Ascend deployment guide for Kthena).
14. [LMCache: Multi-Process Mode on Ascend NPUs](https://blog.lmcache.ai/en/2026/11/16/lmcache-x-ascend-part-two-multiprocess-mode-on-ascend-npus): a separate cache process, sharing across engines, and validation on 910B and 910C.
15. [DeepSeek 3FS](https://github.com/deepseek-ai/3FS): a distributed file system for AI workloads under the MIT license, providing high-throughput storage for inference KV caches.
16. [Gateway API Inference Extension](https://gateway-api-inference-extension.sigs.k8s.io/): InferencePool and the endpoint picker.
17. [SGLang documentation: DP, DPA and sgl-router](https://docs.sglang.ai/docs/advanced_features/sgl_model_gateway): the cache\_aware policy maintains a prefix tree from KV events.
18. [llm-d issue #2060](https://github.com/llm-d/llm-d/issues/2060): the maintainers' reply that there is no Ascend backend support at present.
