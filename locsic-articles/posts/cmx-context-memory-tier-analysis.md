---
title: "CMX and Distributed Memory: Which Tier Should Context Live In"
date: 2026-07-12
source: https://locsic.com/thinking/cmx-context-memory-tier-analysis/
crawled: 2026-11-21
---

# CMX and Distributed Memory: Which Tier Should Context Live In

> 原文：[CMX and Distributed Memory: Which Tier Should Context Live In](https://locsic.com/thinking/cmx-context-memory-tier-analysis/) · Locsic Thinking

![CMX and Distributed Memory: Which Tier Should Context Live In](/media/articles/cmx-context-memory-tier-analysis/en-cover-site.png)

## CMX and Distributed Memory: Where Should Context Live?

**When to expand DRAM, when to add shared flash, and when to make the two work together**

Technical Analysis | Sources verified as of October 26, 2026

> **How to read this article** Material in this piece comes from three kinds of sources: public products and code, test results published by others, and assumption models we built for derivation. Any number marked "illustrative" or "assumed" is not a CMX measurement, a procurement quote, or a performance commitment; we will not repeat this disclaimer each time it applies.

---

An agent session has reached round 40, and the prefix already carries more than 200,000 tokens. The user goes off to a meeting and comes back 40 minutes later to continue. Is that KV Cache still there? If it is, on which machine, at which layer? If it has been evicted, how many GPU-seconds does recomputing it once cost? (Illustrative scenario.)

This used to be a single-node VRAM management problem; it increasingly looks like cluster capacity planning. NVIDIA's answer is CMX: between the compute nodes and traditional shared storage, add one more layer of shared flash dedicated to holding inference context. But for teams that already run a distributed DRAM cache, one more layer does not automatically mean faster. Lookup, data movement, queueing, operations: every one of them costs.

In the second half of this year, the question became concrete. On one side, the STX reference architecture enters its delivery window with Vera Rubin [1], but partner progress varies: in Dell's October 1 write-up, CMX still ran a software path on Grace, and BlueField-4 dedicated hardware is not yet commercially available [2]. On the other side, memory is getting more expensive: traditional DRAM contract prices rose more than 90% quarter-over-quarter in the first quarter [3], and the premise of "how much DRAM can we afford" is itself shifting.

This article first asks whether CMX can bring useful state back within the time budget, then whether the recompute it saves can offset a slower data path, then whether the GPUs freed up turn into budget savings or service capacity. The final sections cover multi-storage APIs, interface responsibilities, and how NVIDIA is building out the ecosystem.

## 1 What should CMX be compared against?

When people talk about KV acceleration, they tend to split "memory solutions" and "storage solutions" into two separate routes. In real deployments they look more like one continuous hierarchy: GPUs hold the active state being computed, CPU memory stages recently used state, distributed memory lets reusable state outlive any single machine, and SSDs extend retention to a larger, colder working set. Whatever the medium, the serving side ultimately wants the same thing: state that matches the current model and the current request, and can take part in computation directly.

So when evaluating CMX, the control group should be distributed DRAM, not "no cache, recompute from scratch every time." Distributed DRAM already delivers cross-node sharing, low-latency recovery, and high concurrency. Comparing against a no-cache setup only proves that cache reuse has value; it cannot answer the question teams actually care about: on top of an existing memory cache, is CMX still worth buying?

The experiments need to be designed right, too. Keep the existing DRAM hot tier untouched and add a flash layer on top, and you measure how many more expensive misses you recover; replace DRAM with flash, and you change the data path of hot requests. The first adds capacity and retention time; the second touches the most latency-sensitive traffic. The benefits and the risks are entirely different.

Distributed memory itself comes in two kinds. One borrows idle memory from existing servers: almost free in the short term, but it grows and shrinks along with the inference fleet, and it fights other host workloads for NUMA bandwidth, pinned memory, and NICs. The other is memory nodes purchased on purpose: more stable, but servers, NICs, switch ports, electricity, and maintenance all need separate accounting. Shared flash has the same fork in the road: reusing spare capacity in existing storage and building a dedicated system with DPUs, networking, and software services are very different cost structures, and comparing SSD unit prices alone is meaningless.

Counted this way, there are at least six candidate options: keep current DRAM, expand DRAM, add local SSD, add shared flash, tier DRAM with flash, and the one most often left off the list, recompute. When GPUs sit idle, prefixes are short, or storage is congested, recomputing directly can be faster than restoring from cache, and cheaper.

![Figure 1: Context tiers and two routes. Distributed DRAM carries the hot state, shared flash extends how long warm state is retained; active decode still uses the execution state the GPU can access directly.](/media/articles/cmx-context-memory-tier-analysis/en-fig1-context-tiers.png)

Figure 1: Context tiers and two routes. Distributed DRAM carries the hot state, shared flash extends how long warm state is retained; active decode still uses the execution state the GPU can access directly.

## 2 What does CMX actually add?

NVIDIA calls CMX a G3.5 tier: it sits between local SSD (G3) and traditional shared storage (G4), a flash layer attached over Ethernet, implemented jointly by BlueField-4, DOCA Memos, NIXL/Dynamo, Grove, and Spectrum-X. The official phrasing is "seamlessly extend GPU memory across the entire POD"; the concrete mechanism is that a KV manager prestages KV blocks from CMX into host memory (G2) or HBM (G1) before decode [4].

Put bluntly, the GPU never reads the flash directly. CMX retains more context and lets more machines share that context, but before anything uses it, the data still has to be moved back into host memory or HBM.

We think the most valuable part is that compute and context can scale separately: a request does not have to return to the machine that first generated the KV, and an idle session does not have to keep holding a GPU just to preserve its state. The cost lands on the shared layer. Cross-node metadata lookup, network contention, tenant isolation, and failure recovery are all its job, and none of them show up in single-node peak-bandwidth tests.

Whether CMX is useful depends first on whether anyone comes back for the extra state it retains. If cache entries are almost all reused within minutes and existing DRAM already covers the working set, the newly added flash is mostly receiving data that will never be read again. If many sessions come back after tens of minutes or even hours, memory is too small, and states keep getting recomputed, then one more slow-but-large storage tier may improve average response.

Real workloads contain both patterns. The Mooncake team analyzed production traces from Alibaba Cloud's Bailian platform [5]:

| Scenario | Blocks reused within 10 minutes | Cold reuse beyond 30 minutes |
| --- | --- | --- |
| Code generation | 69.2% | 10.3% |
| Reasoning-style chat | 83.0% (short-cycle reuse) | 5.0% |

Most reuse happens within ten minutes, but past the half-hour mark there is still a cold tail that is not thin. LRU or fixed-TTL policies are precisely the ones most likely to evict these "cold but still useful" blocks early.

NVIDIA's published "up to 5x" refers to TPS and energy efficiency against traditional storage [4]; against optimized distributed DRAM it is a different matter. When purchasing, the follow-up questions matter more: on the same request trace, how much of the gain comes from capacity, how much from the network and data path, how much from prefetch or routing. Even if the whole-appliance solution works, you still need to know which part is doing the work.

## 3 How big is the KV state, really?

There is no universal answer to "how much KV do a million tokens need." For an ordinary multi-layer attention model with uncompressed KV, estimate like this:

> token count × layer count × KV head count × per-head dimension × bytes per element × 2

The trailing 2 covers K and V. Several common slips occur when applying the formula. GQA has fewer KV heads than query heads, so computing straight from the hidden dimension overestimates. MLA, cross-layer sharing, sliding windows, and quantization all change the shape of the state. The formula itself also leaves out page management, alignment, replicas, and other runtime state.

From a serving-system standpoint, separate three quantities: logical context length, the physical KV bytes you retain, and the bytes actually moved to restore one request. Shared prefixes can be deduplicated, and blocks can be sharded by layer or by rank; but a restore may require a layout transform, and you may need only part of a large object yet have no choice but to read the whole thing. Capacity planning looks at physical footprint, network planning at actual transfer volume, latency evaluation at when usable state arrives on the critical path.

For an engineering estimate, work in two steps: multiply the deduplicated token count by actual bytes per token, then add TP sharding or replication, block padding, storage replicas, capacity headroom, staging, and metadata. TP does not necessarily split state evenly across cards, and replication items must be checked against the specific implementation. Adding up context lengths across all sessions without deducting shared prefixes inflates the total, too.

DeepSeek-V4.1-Flash is a good example. The paper splits occupancy into two classes [6]. One is the global KV cache resident in HBM: with CSA2's cross-layer KV reuse and FP4 KV caching, it drops to 890 bytes per token, about 1/4 of V4-Flash. The other is the persistent KV cache kept on SSD or host memory: with a deployment optimization called SWA Bounded Replay, it drops to roughly 1/8 of V4-Flash. The two classes are not parallel new states: per §3.2.1 of the paper, the persistent tier stores exactly the global KV that was persisted for prefix reuse, and starting from V4.1 it no longer contains SWA KV. Global KV in the persistent cache is retained for at least 72 hours; SWA-related state goes into a distributed pool made up of roughly 10% of each machine's host DRAM, with a TTL at the scale of minutes, and is rebuilt via bounded replay on a miss. The paper also notes that what gets rebuilt is an approximate SWA KV Cache and cannot be treated as an exact replacement in every scenario [6].

In other words, tiering can happen inside a single request: state that stays useful long and is expensive to rebuild goes into the high-capacity tier, short-term hot state stays in DRAM, and whatever supports bounded replay gets rebuilt only when it is needed.

Changes in model algorithms also move the boundary of storage investment. After KV compression, more of the working set fits in DRAM and the case for adding flash weakens; but fewer bytes also come back from flash, so the shared tier meets deadlines more easily. The two effects push against each other, and the final outcome depends on the workload. Once KV shrinks, the storage tier's value needs to be re-estimated, not casually marked down.

## 4 What do the existing tests actually show?

Mooncake's SSD offload experiment shows the capacity cliff very clearly. To isolate prefill latency, the test pinned output length at 1 token and split results round by round: for the first six rounds the memory pool sufficed, and both configurations, with or without SSD, kept hit rates above 80%; from round seven on, the configuration without SSD started evicting KV, hit rate fell from 83% to 36%, and TTFT rose from about 6 s to about 16 s; in the configuration with SSD, evicted blocks stayed on NVMe, hit rate was still above 84% at round eight, and TTFT was held to 9.4 s [5]. Once the working set exceeds memory capacity, a slower tier can pull overall response back by cutting misses.

But this is not the strict control of "same memory size, only the medium swapped." The test ran on a single DGX (8×A100-SXM4-40GB, dual RDMA NICs) and compared four configurations in total (combinations including HiCache L1+L2, the Mooncake DRAM pool, and added SSD); only the two configurations, with and without SSD, were broken down round by round [5]. So the delta should not be pinned entirely on the SSD, and this TTFT result should not be extrapolated to long-output serving.

LMCache's Raw Block TP=4 validation gives data pointing in the other direction [7][8]:

| Backend | Throughput | Average TTFT |
| --- | --- | --- |
| Local CPU memory | 10.82 req/s | 723 ms |
| Buffered local file | 8.55 req/s | 931 ms |
| Raw Block | 7.17 req/s | 1,110 ms |
| O\_DIRECT local file | 1.95 req/s | 4,096 ms |

This set of numbers is neither a CMX test nor a comparison against remote distributed DRAM; it suits observing where different media and implementation paths reach their limits. The original author's explanation: when host memory is ample and the working set fits, the page cache can be very effective [7]. The last two rows are worth a look as well: both are direct I/O that bypasses the page cache, yet Raw Block's throughput is more than three times that of the O\_DIRECT file configuration. Implementation details can open a gap no smaller than the gap between media.

The data closest to production comes from the vLLM team. In May this year, they reported measured results after wiring the Mooncake distributed KV pool into vLLM [9]. Replaying real Codex agent traces on 12 GB200s (1P1D): cache hit rate rose from 1.7% (system prompt only) to 92.2%, per-GPU throughput went from 2,012 to 7,669 token/s (3.8x), P50 TTFT fell from 82.93 s to 1.80 s (46x), and end-to-end latency dropped by 8.6x. A second scaling experiment used synthetic load with Codex-aligned parameters and round-robin routing, scaled from 12 to 60 GPUs, with throughput growing near-linearly and hit rate above 95% throughout [9].

The real production numbers come from the Mooncake paper. The arXiv version says this architecture let Kimi handle about 75% more requests under real traffic [10]. The FAST '25 version is more granular: while meeting SLOs, effective request capacity rose 59%–498% over baseline methods; in actual deployment, the A800 and H800 clusters handled 115% and 107% more requests respectively; the system runs on thousands of nodes and processes more than 100 billion tokens per day [11].

Every one of these numbers compares against "no distributed cache." What they prove is that pooling and reuse save recompute; they are not a controlled comparison of flash against distributed DRAM. As of this writing, we have not found a published controlled comparison of CMX against distributed DRAM.

The experiments do not contradict one another: one shows how expensive a miss becomes when capacity runs short, the other shows how much serving cost differs across data paths. Read together, a performance report should at least state how the working set relates to capacity, how much host memory was actually used, whether the cache was cold or warm, and the output length and concurrency. Without that information, both "flash beats memory" and "flash is useless" can be nothing more than artifacts of test conditions.

## 5 How long does one restore take?

Between a cache hit and the first output token there is far more than one read. The system first authenticates the request and matches prefixes to obtain location metadata; then it reserves target buffers, issues remote reads, and waits for data to arrive; then it decompresses, verifies, or transforms layout, placing state where execution needs it; only after computing the new, uncached suffix does it enter decode. If any step stalls, no medium is fast enough to make up the time.

One way to decompose it:

> TTFT = routing and queueing + prefix restore or recompute + new-suffix prefill + first decode step + return overhead

The formula expresses dependencies; its terms do not have to add serially. Streaming chunking, layer-by-layer loading, and prefetching can all overlap part of the work, and how much overlap is possible depends on the inference engine and the model layout. The API being asynchronous does not make transfer time disappear.

![Figure 2: The critical path of a restore request. Compare the time until GPU state is usable, not the time until an SSD read finishes; a prefetch window only counts as real benefit if it covers the dependency.](/media/articles/cmx-context-memory-tier-analysis/en-fig2-restore-critical-path.png)

Figure 2: The critical path of a restore request. Compare the time until GPU state is usable, not the time until an SSD read finishes; a prefetch window only counts as real benefit if it covers the dependency.

An illustrative example. A restore has 8 GiB of data to push through one bottleneck, with 32 GiB/s of effective aggregate throughput available to it: transfer alone needs at least 250 ms. The byte count and the bandwidth here are already in the same statistical scope; do not divide by the number of TP cards a second time. Metadata, queueing, storage read latency, and GPU-side processing are not yet counted.

Two distortions are common in comparisons. One uses "tens of microseconds" to represent this kind of large-object restore, when that number usually describes small I/O or device access. The other sets nanosecond chip-level DRAM access against end-to-end SSD restore, forgetting that remote DRAM also has to go through the network, registered buffers, and rank aggregation.

If storage reads, network sends, and copies pipeline stably, steady-state time for large objects approaches "data volume ÷ throughput of the slowest stage," plus startup overhead and the processing that cannot overlap; if there are strict serial dependencies in the middle, the corresponding stages must be added up. Which case applies has to be confirmed with a trace. Summing the bandwidth time of every stage and then deducting one vague "asynchronous benefit" at the end is wrong at both ends.

Prefetching is another road. While an agent is calling an external tool, the server often already knows which prefix the next round needs, and can move KV from flash into DRAM ahead of time. What the user experiences is that work continues the moment the tool returns; the storage read was hidden inside the tool call. But prefetch can also read the wrong thing, read too early, or hold on too long and squeeze out genuinely hot objects. Evaluate coverage, effective utilization, extra traffic, and occupancy duration together; coverage alone overstates the benefit.

The impact of writes should be evaluated separately from reads. If every generated round has to wait for a remote persistence acknowledgment, storage latency lands directly in the user's wait time. For cache that can be recomputed, the common pattern is to make it visible in memory first and demote to flash asynchronously, accepting the loss of some state on failure. Whether that is allowed is a service contract and must be written down; business facts must not exist only in a cache.

## 6 Running the latency numbers

Start with a deliberately simplified model. hD is the share of all requests that hit DRAM; hF is the share that miss DRAM but hit flash (counted over all requests), and the rest recompute; D and F are the restore times from DRAM and flash; R is the recompute time after a miss; O is the average marginal overhead added by the new layer.

D, F, and R each stand for one complete, mutually exclusive prefix path, and the lookups and waits ahead of them must be counted in the corresponding path or in O, not dropped. Assuming costs are uniform within each branch:

> E\_prefix = hD × D + hF × F + (1 − hD − hF) × R + O

It computes the average service time of a reusable prefix; it is neither a complete TTFT nor GPU busy time. The shared new suffix, decode, network return, and load-induced queueing are left out for now, and every request gets equal weight. A real system needs to model separately by prefix length and branch distribution.

Plug in a set of illustrative assumptions: existing DRAM hit rate 80%, DRAM restore 20 ms, recompute after a miss 2 s; adding flash recovers another 15% of requests for a total hit rate of 95%; flash restore 300 ms, average extra overhead O of 20 ms, with O counted only in the hybrid option.

| Illustrative option | DRAM hit | Flash hit | Recompute | Average prefix service time |
| --- | --- | --- | --- | --- |
| Existing DRAM | 80% | 0 | 20% | 416 ms |
| DRAM + shared flash | 80% | 15% | 5% | 181 ms |
| Expanded DRAM | 95% | 0 | 5% | 119 ms |
| Flash restore degraded to 2.2 s | 80% | 15% | 5% | 466 ms |

![Figure 3: Average prefix service time in the hypothetical model, showing how hit rate, restore cost, and extra overhead relate. Not a product benchmark.](/media/articles/cmx-context-memory-tier-analysis/en-fig3-prefix-latency-model.png)

Figure 3: Average prefix service time in the hypothetical model, showing how hit rate, restore cost, and extra overhead relate. Not a product benchmark.

Falling from 416 ms to 181 ms shows a tiered option really can beat a memory option that is out of capacity. But if the budget suffices to keep the same effective working set in DRAM, expanding DRAM needs only 119 ms and is still faster. This comparison assumes the two sides have the same total usable capacity and retain the same cacheable working set. The last row shows that a storage hit is not automatically better than a miss: with flash restore slowed to 2.2 s, the whole thing regresses to 466 ms.

So how fast does flash restore have to be before it pays? Holding the DRAM hit rate fixed, the average benefit of adding flash is:

> hF × (R − F) − O

Plugging in this example, F being merely shorter than 2 s is not enough; it must satisfy:

> F < 2 − 0.02 / 0.15 ≈ 1.867 s

before the average extra overhead is earned back. If the tiered buffer crowds out existing memory, also deduct the loss from the lower DRAM hit rate: a hot hit that used to cost 20 ms gets pushed into the slow tier, and the new capacity's benefit is eaten up quickly.

hF also cannot be copied straight from "the second tier's hit rate." If the second tier hits on 75% of DRAM misses, and DRAM misses are 20% of all requests, then hF over all requests is only 15%.

The model also hides a selection bias. What lands in flash is usually not a random sample of requests but the batch with long reuse intervals and large prefixes, and both their R and F can sit above average. In practice, compute conditional benefits separately by request class, and count the lookup and wait costs of flash misses on their own. Starting the clock only at flash hits systematically overstates the tiering effect.

## 7 Good averages, uncertain tails

Average prefix service time went down; P99 does not necessarily improve with it. The illustrative distribution above still has 5% of requests on the 2 s recompute branch, and a 181 ms average does not imply a P99 under 200 ms.

Percentiles cannot be averaged with hit rates as weights; they must be computed from the complete request distribution. If every hit branch is faster than the miss branch, 5% misses put the overall P99 near the P80 point inside the miss branch, because 95% + 5% × 80% = 99%. Treating every branch in this example as fixed delay and ignoring queueing entirely, the hybrid option's prefix P99 is 2.02 s, higher than the original option's 2 s. This is only a toy model, but it is enough to show that averages and tails have to be accepted separately.

More troublesome than tails is queueing. Flash reads, network transfers, and GPU prefill are all shared resources. After one layer expands, recompute that used to be scattered can turn into concentrated restore traffic. A single request got faster; under sustained pressure it may not stay fast. Hit rate tells you whether the data exists; bandwidth and queues tell you whether it can be fetched in time. Watch both.

Steady-state bandwidth can be roughly estimated:

> flash read bandwidth requirement ≈ request arrival rate q × share of requests that must read from flash pF × average bytes read by such requests

For instance, if 20% of requests at 100 req/s each need to read 8 GiB, you need about 160 GiB/s of effective read capability, before prefetch, duplicate reads, replication, writes, and failure rebuilds are counted. If the network cannot carry that volume, a 250 ms per-request demo has little reference value.

Bandwidth also has to be checked against topology. Total cluster bandwidth may suffice, but if one rack's uplink, one storage target, or the replica count behind one hot prefix falls short, local queueing shows up all the same. When many requests share one prefix, merged restores or hot-spot replication cut duplicate reads; the other way around, if every request first reads the same large object and trims it locally, dedup happened logically while the network kept re-reading the same bytes.

Batching hits the three classes of options differently, too. Recompute can raise GPU throughput with large batches, at the price of longer queueing; storage can amortize metadata costs with batched requests, but has to wait for batches to fill; DRAM serves small batches faster, but is still bounded by NICs, registered memory, and scheduling threads. So a comparison should report both the response at low load and a capacity curve under stepped load, marking which resource saturates first. Every vendor picking the concurrency point most favorable to itself and reporting that number is meaningless. Multi-rank restores wait for the slowest shard, batched restores wait for the last required block, and the tail latency at these convergence points never shows up in locally averaged read latency.

Restore strategies therefore need deadlines: if the predicted restore completion is later than the request's remaining budget, or later than direct recompute, skip, shorten, or cancel the read. You can also race the read against recompute and take whichever finishes first, but that consumes double resources and must be capped. On an already overloaded system, unconstrained hedged requests tend to stretch tail latency even further.

## 8 How to compare costs

Costs need to be compared under three scopes, one pass each; comparing only price per TB leads to the wrong conclusion.

### Same effective capacity

Three systems retain the same usable state; after deducting replicas, reserved space, metadata, alignment waste, and unusable capacity, compare restore latency, service capability, and cost. This scope fits evaluating the efficiency of the medium and the architecture themselves, but it does not necessarily match a real purchasing option, because an all-DRAM plan of the same capacity may simply blow the budget.

### Same budget

Given the same annual cost, buy either the all-DRAM plan or the DRAM-plus-flash plan, then measure hit distribution, SLO attainment, and supportable arrival rate on the same trace. For how the capacity-versus-speed tradeoff shakes out, this scope shows things most clearly. Both systems' logical capacity, reliability, and operational boundaries still need to be disclosed; if the price advantage comes from weaker data protection, that must be stated.

### Same SLO

Fix the model, the request trace, the peak arrival rate, and the P99 target, find the smallest configuration at which each architecture stably meets the target, then compare full TCO. We think this scope comes closest to production decisions. If the flash plan needs extra DRAM, more network ports, or more GPU concurrency to hide read latency, those costs belong to the flash plan.

### How far does the TCO go?

Full TCO includes annualized device cost, servers and DPUs, networking, software support, power and cooling, racks, operations, spares, capacity redundancy, and failure impact; incremental TCO compares only what the current decision truly adds or saves. Both sides must use the same scope: existing memory cannot be counted at zero cost in one plan and at new-purchase price in the other; the new system cannot quote bare drive prices while treating client memory and the network as free.

### Price rises rewrote the DRAM math

Per TrendForce, traditional DRAM contract prices rose 45%–50% QoQ in the fourth quarter of 2025, and 50%–55% on a blended basis including HBM [12]; the first quarter of 2026 actually rose about 93%–98%, above the revised 90%–95% forecast from February [13][3]; the second quarter is forecast to rise another 58%–63% [3].

Flash is rising too: February's forecast had NAND contract prices up 55%–60% in the first quarter [13]. But flash's per-GB price base is far lower, and extrapolating from these numbers, the absolute per-GB gap between the two is still widening. One major supply-side reason is HBM crowding out wafer capacity. Distributor Fusion Worldwide's analysis says HBM already takes about 23% of global DRAM wafer capacity (about 8% in 2024), and one HBM wafer consumes the capacity equivalent of 3–4 DDR5 wafers [14]. This figure currently has a single source; treat it as reference only.

### Illustrative worked example: cache-tier cost

The numbers below are all teaching assumptions, with no measured correspondence to the latency model in Section 6. All three options provide 10 TiB of usable logical KV capacity; blocks duplicated across tiers are counted once; replicas, reservations, and necessary staging are already inside the hardware budget. Straight-line amortization over 36 months with zero residual value, 730 hours per month, electricity at $0.12/kWh.

| Option | Servers and media | Network share | DPU | Software support | Allocated power | Extra drive-replacement reserve |
| --- | --- | --- | --- | --- | --- | --- |
| DRAM capacity tier | $120,000 | $12,000 | — | $200/mo | 3.0 kW | — |
| Flash capacity tier | $18,000 | $12,000 | — | $200/mo | 1.1 kW | $150/mo |
| Hybrid (2 TiB DRAM + 8 TiB flash) | $50,000 | $12,000 | $8,000 | $400/mo | 1.8 kW | $120/mo |

Giving the hybrid option a DPU is purely a cost assumption, unrelated to real CMX configuration or pricing.

| Assumed option | Usable capacity | Hardware budget | Monthly cache cost | Cache cost per million requests |
| --- | --- | --- | --- | --- |
| DRAM capacity tier | 10 TiB | $132,000 | $4,129.47 | $412.95 |
| Flash capacity tier | 10 TiB | $30,000 | $1,279.69 | $127.97 |
| DRAM + flash | 10 TiB | $70,000 | $2,622.12 | $262.21 |

> Monthly cache cost = hardware budget / 36 + software support + allocated power × 730 × 0.12 + extra drive-replacement reserve

A few cautions for reading these two tables. The last column amortizes over 10 million requests per month; it is a cost conversion only and does not mean the options reach the same peak throughput or SLO. "Flash capacity tier" means media dedicated to carrying cache capacity; the system still needs host memory, staging, and GPU HBM. The prices in the tables are static assumptions and do not reflect the price rises above; if the DRAM capacity tier's servers-and-media budget rises 50%, its monthly cost climbs to about $5,796.

This is also only the cache tier's cost subtotal. Shared GPUs, base host memory, data-center PUE uplift, labor, financing, taxes, and other repairs are all left out; the initial SSDs are already inside depreciation, and the drive-replacement reserve covers only additional replacement, so the same batch of drives must not be billed twice. At the same-SLO acceptance stage, the extra GPUs consumed by restores, failed retries, and support overhead also need to enter full-system cost, with effective requests that satisfy all service constraints as the denominator.

### Illustrative worked example: incremental investment

Suppose the existing 2 TiB DRAM has a hardware budget of $52,000, software support of $200 per month, and power of 1.2 kW; the monthly cost is $1,749.56. Its per-TiB cost is higher than the 10 TiB option's, and we assume the reason is that a small configuration has to amortize more fixed server cost.

Upgrading to the hybrid option above costs $872.56 more per month. That is the amortized difference between two complete configurations, which amounts to pricing existing DRAM at replacement cost. Treat it as a sunk cost instead, and the increment covers only the new flash, DPU, and network, tilting the conclusion further toward the hybrid option. Which scope to choose depends on your own asset position.

The benefit side can be worked out like this: of the 10 million requests per month, an added 15% are effective flash hits, each saving 1.6 GPU·s of prefill, while the restore itself consumes 0.1 GPU·s. The theoretically freed compute is 10,000,000 × 15% × (1.6 − 0.1) / 3,600 = 625 GPU·hours. Note that this and the prefix's wall-clock latency are two different measures. At $2 per GPU·hour, the theoretical value is $1,250 per month.

The problem is realizing it. A cluster already bought or reserved does not refund you because some compute sits idle. Assume only 60% genuinely reduces billing or defers planned purchases: the realized value is $750, below the added cost, a net loss of $122.56 per month. To break even, the realization ratio needs to reach about 69.8%; with neither downsizing nor new demand, the cash savings may come out to exactly zero.

The freed-up capacity may show up as peak headroom, a better SLA, or postponed expansion, but with the arrival rate unchanged it cannot be booked as newly sold tokens; and the same compute saving cannot both offset the GPU bill and be counted again as new revenue. The right order is to first confirm the whole system meets targets under the target load, then look at which expense can truly be cancelled.

## 9 Which blocks are worth writing to disk?

Request hit rate is the most intuitive metric and also the easiest to be misled by. One request hits a short system prompt, another hits a session prefix of several hundred thousand tokens; each counts as one in "requests hit," yet the compute saved can differ by orders of magnitude. So watch at least request hit rate, token hit rate, byte hit rate, and GPU work avoided together. For block-level reuse, record the longest usable contiguous prefix; do not count the whole request as a hit because a single block matched.

Weighting by token is still not enough. Per-token prefill cost differs across models, lengths, and batches; the same token count, after different compression and layout processing, restores as a different byte count. The more practical move is to estimate the cache's value directly:

> expected future reuse count × avoidable compute cost per use − write, read, occupancy, and maintenance costs

Add the probabilities of expiry and of model switches, too.

Blocks evicted from DRAM are not all worth writing to SSD. A one-off long request can occupy a large amount of capacity and never be read again, while a frequently reused medium-sized prefix is worth more. A tiered system needs an admission policy that decides "where to demote" and "whether it is worth keeping" separately. Dropping state whose session has ended and whose chance of return is low is often a better deal than demoting everything.

Flash also brings write amplification and endurance. Overwriting the whole session every round versus appending only newly completed immutable blocks can differ enormously in write volume; device-level garbage collection, system-level replicas, object repacking, and failure rebuilds keep amplifying physical writes further. Host writes, actual NAND writes, peak write bandwidth, and expected replacement cycles belong on the same ledger; sequential read bandwidth alone reveals none of this.

Hot and cold are dynamic, too. The same session is hot while the user fires follow-up questions, temporarily cold while a long-running tool executes, and easy to predict again as the tool is about to return. A fixed TTL treats these three phases identically. The more sensible approach is to adjust retention tier by reuse interval, restore cost, business priority, and the trustworthiness of the prediction, while setting a cap you can explain, so that a few extremely long sessions cannot occupy all resources.

How much capacity to buy can be derived from reuse distances in the trace. For a given block, add up the bytes of distinct valid blocks that appear between its two consecutive accesses, and you approximate the capacity a byte-wise LRU would need to hit it again. Aggregate these distances into a "hit rate versus capacity" curve, and you can see how much benefit further DRAM expansion still holds and how long a tail flash can catch. Real policies also carry TTL, prefetch, tenant quotas, and variable-length blocks; use simulation or replay to calibrate.

## 10 How to coexist with the existing DRAM

Systems already running distributed memory mostly do not need to start with replacement. What we recommend instead: keep the DRAM hot tier and treat CMX, or any other shared flash, as a warm tier that can be bypassed.

### Read path

Check local and remote DRAM for a valid prefix first, then decide whether to read flash based on deadline, object size, and queue state; if a read is not worth it, recompute directly. Metadata can be queried in parallel, but a request that already hit DRAM should not wait extra for flash's confirmation.

### Write path

Organize writes around completed blocks: new KV becomes visible in the hot tier first, stable blocks worth keeping are written to flash in the background, and the readable location is published only after the object is written and verified. During reads, protect blocks with leases, reference counts, or similar mechanisms so they are not evicted or reused mid-read. Whether a block read back from flash should be promoted to DRAM depends on its probability of being used again; unconditionally writing back to the hot tier on every read evicts genuinely hot data.

### Routing

Cross-node routing can consult cache location, but it must consider compute queueing at the same time. Sending a request to the node where "all the caches live" but which is busy is not necessarily faster than sending it to an idle node and reading from the shared tier. Scheduling should optimize predicted completion time; hit rate is only a means. One benefit of shared flash is reducing a request's dependence on any single machine, which makes load balancing in the compute pool easier.

### Failures and releases

Failure handling demands extra care. Lost cache can usually be recomputed, but corrupted state or tenant cross-contamination must never be treated as acceptable degradation. Mass simultaneous loss triggers a prefill storm; after storage recovers, a warm-up storm may follow, contending with foreground reads for the same links. Foreground requests, background writes, warm-up, and rebuild should each have their own budget. During recovery, rescue high-value hot objects first instead of scanning everything and moving it all back at once.

Model version releases create similar shocks: when weights, the tokenizer, or the KV layout change, old state cannot be reused even if byte-complete. During a rolling release, keep multiple namespaces per version, warm up the new version gradually, and slow down reclamation of old-version state. We suggest planning an upgrade as a deliberate cache cold start.

![Figure 4: Selection map. Whether the hot working set fits in DRAM, whether restore beats recompute and the deadline, and whether the savings can be realized together decide whether to expand memory, add flash, or stay with recompute.](/media/articles/cmx-context-memory-tier-analysis/en-fig4-selection-map.png)

Figure 4: Selection map. Whether the hot working set fits in DRAM, whether restore beats recompute and the deadline, and whether the savings can be realized together decide whether to expand memory, add flash, or stay with recompute.

## 11 What NIXL covers, and what it doesn't

To read CMX's API, start by separating responsibilities. The inference framework knows tokens, the model, KV layout, and execution dependencies; the cache control layer knows keys, locations, replicas, retention policy, and the value of each hit; transport and storage plugins are only responsible for moving specified bytes safely to specified places. NIXL sits at the critical position for data movement, but it is a transport interface and does not manage the cache lifecycle on any backend's behalf [15].

On the northbound interface, users work with agents, registered memory, and transfer descriptors: prepare source-side and target-side descriptions, create requests, issue READ or WRITE, check completion status, and finally release requests and memory. When a remote agent is involved, metadata must be exchanged as well. The asynchronous design allows compute and transfer to overlap, but buffer lifetimes and dependencies remain the responsibility of the layer above [16].

On the southbound interface, plugins declare name, version, supported memory types, and configuration parameters, and provide entry points to create and destroy backend instances. The NIXL v1.5.0 plugin header states that plugin and core must use the same C++ standard (currently C++20) and a compatible libstdc++ ABI [17]. In the backend engine interface, registerMem, prepXfer, postXfer, checkXfer, and releaseReqH are mandatory responsibilities, while optional methods like queryMem and estimateXferCost return "not supported" by default [18]. Identical method names can carry very different semantics across backends.

Integration also has a few hard constraints, worth noting one by one when reading the source:

* Plugin API versions are validated with strict equality; once the core version upgrades, out-of-tree plugins must be recompiled [15];
* A backend declaring remote transport support must also support notifications, or it cannot be created [19];
* GDS and GDS\_MT cannot coexist inside the same agent [19];
* Only one instance per backend type can be created, and the backend preference order per memory type is set by creation order [19];
* With automatic backend selection, the source code takes the first matching candidate [19];
* There is no ordering guarantee between transfer requests and no locks on memory regions; avoiding concurrent writes to the same location is the user's responsibility [15].

For storage vendors, implementing a few virtual functions is only the opening; what follows is long-term maintenance of packaging, version matrices, driver dependencies, diagnostics, and upgrade compatibility. For users, the current implementation's "auto-select backend" is far from the federated scheduling that spans multiple storage clusters and compares cost and queue depth in real time. With several storage systems side by side, cataloging, routing, failure domains, and capability selection all have to be designed one layer up.

![Figure 5: Interface responsibility boundaries. A unified transport API lowers integration cost; state identity, the cache catalog, lifecycle, and SLO policy still need a clear owner.](/media/articles/cmx-context-memory-tier-analysis/en-fig5-interface-responsibility.png)

Figure 5: Interface responsibility boundaries. A unified transport API lowers integration cost; state identity, the cache catalog, lifecycle, and SLO policy still need a clear owner.

| Interface layer | Must own | Cannot guarantee on its own |
| --- | --- | --- |
| Inference engine and connectors | KV format, execution dependencies, available prefixes | Global placement and storage failure recovery |
| Cache control layer | Identity, catalog, leases, admission and eviction | Identical performance across media |
| NIXL and plugins | Capability declaration, registration, asynchronous data movement | Cross-vendor TTL, deletion, and consistency |
| Storage service | Actual objects, capacity, isolation, data protection | Automatically understanding the reuse conditions of model state |

Data paths also differ from plugin to plugin. By their respective documentation, POSIX supports DRAM and file, OBJ supports DRAM and object, while INFINIA's documentation lists DRAM, VRAM, and object as its memory types [20]. NIXL's overall design document still says, to this day, "The currently supported backends in NIXL are UCX and NVIDIA Magnum IO GPUDirect Storage. Support for other file systems (including DFS), block and object storage are in development." [21]. The official overview has fallen behind the plugins' actual progress; for selection, trust each plugin's own documentation and source code.

The S3 acceleration engine added in the OBJ plugin (an S3-over-RDMA data path built on cuObject) declares VRAM segment support when the fast path is ready; the default S3/CRT engine still supports CPU only [22]. LMCache's Raw Block backend also states outright that its I/O path runs from CPU buffers to storage, not GPUDirect Storage from NVMe straight to the GPU [7]. So "uses NIXL" does not imply "bypasses host memory," and certainly does not imply "deployed CMX." Whether something is zero-copy has to be checked segment by segment along the complete data path.

## 12 Once the interface works

A multi-storage system meant to run for years must first define "the same KV block" precisely. Keys should bind at least the model weights or an immutable version number, the tokenizer and preprocessing rules, the token prefix, positional encoding settings, adapters, and the KV precision and layout version; multimodal state may also need to bind image or audio preprocessing. Tenant isolation belongs in the namespace or access control as well, so that two tenants who happen to use the same prompt do not share state that was never meant to be shared. S3, GDS, and NVMe-oF solve access and transport. Bytes making it across, and the target inference engine using those bytes correctly, are two different contracts.

Blocks are best designed immutable: new data goes under new keys, published only once writing completes. Then the same key always maps to the same semantics, and repeated writes can be handled idempotently. Content hashes help with locating things, but version descriptors, checksums, and access permissions remain indispensable. If interface limits force you to truncate keys, you also need to define how collisions are handled and how full identity is verified; a short key proves nothing about correctness on its own.

Read failures should be handled by type. Miss, expired, mid-write, corrupted, permission denied, backend timeout, and congestion each call for different follow-up actions: a miss can recompute, corruption requires isolating the object and raising an alert, and a permission error must not simply be retried against another backend. Batch reads also need a definition of partial success; otherwise one failed block forces all the data already transferred to be sent again.

The lifecycle has a classic race in it: between the control layer confirming the object exists and actually issuing the read, the storage layer may already have evicted it. The options include short leases, pin/unpin, versioned read tokens, or allowing failure with a safe fallback. Whichever you pick, spell out who owns the source data and the target buffers during transfer, and when they can be reused after a timeout. Rely on contains plus get alone, and that window never closes.

LMCache's CMX integration is a concrete observation point. DOCA\_MEMOS enters as an object-style backend, keys have to fit a 128-bit constraint, and the related PR was merged on June 2, 2026 [23]. That said, in the existing NIXL storage code several semantics deserve item-by-item verification [24]: the static path's contains depends on the local map; the dynamic path can call query\_memory after a local metadata miss, with the exact behavior shaped by configuration; an object remove's local bookkeeping and whether the remote actually deleted the data physically are two different things; and semantics like dynamic pin/unpin also still need one-by-one confirmation.

This legacy integration also requires DOCA\_MEMOS to use CPU buffers, so on this path, direct GPU reads and writes are out of the question. The corresponding in-process official documentation is already marked deprecated. Plugin support, test coverage, and deployment for the new multi-process (MP) path need separate confirmation; the old connector merging does not mean the new path is ready [24].

These details do not negate the integration progress; they show that "connector supported" and "fully compatible lifecycle" are two different finishing lines. When procuring or integrating, we suggest demanding a capability matrix from vendors, covering at minimum object size and alignment, CPU/GPU buffer restrictions, completion visibility, cancellation and timeout, leases, deletion, TTL and quotas, restart recovery, and statistics and error semantics. This list is our suggestion, not a ready-made CMX feature table.

The open-source side is closing the gaps item by item. LMCache's new multi-process architecture has turned supports\_query, supports\_delete, and atomic publication into backend capability bits. A backend configured with an eviction policy that does not support deletion now errors out directly instead of failing silently [25]. Control-plane requirements that used to live only in papers are turning into configuration items you can check.

Two more progress points deserve attention. In NIXL v1.5.0's published plugin build list, DOCA\_MEMOS is not listed together with the regular backends [20]; SGLang's relevant PR was not yet merged at verification time, and it explicitly calls out requirements like huge pages, layout, and buffer alignment [26]. Before deploying, confirm the framework version, how the plugin is obtained, and the hardware it pairs with. Code on a development branch is not a works-out-of-the-box product promise.

## 13 How NVIDIA is building the ecosystem

Judging from the available material, NVIDIA's push works in several layers. At the bottom, the STX reference architecture and BlueField set the direction for hardware and data paths; above that, software interfaces like NIXL lower the cost for inference frameworks to adopt different backends; above that, framework connectors, official packages, and partners form deployable combinations; finally, certification and production validation reduce procurement risk. The partner list published at the STX launch was long [1], but each name on it sits at a different point in implementation and delivery.

The software distribution link matters most. DDN's INFINIA plugin PR was merged on June 5, 2026 [27]. DDN subsequently said the plugin has entered the official NIXL distribution and the Dynamo containers, and users only need to install DDN's client package separately [28]. That lifts the burden of independently maintaining a connector off the vendor, but the storage server side did not become open source because of it. For a vendor, getting into the default distribution channel tends to drive sustained adoption better than any one joint demo.

Distribution channels are also absorbing open-source de facto standards. TensorRT-LLM merged a native Mooncake Store connector (KVCMv2) on October 10; before that, vLLM, SGLang, and LMDeploy had each shipped built-in Mooncake support, and FlexKV, built by Tencent with NVIDIA and the community, also implements distributed KV reuse on the Mooncake Transfer Engine [29]. NVIDIA is building its own CMX/Dynamo data path while keeping its inference stack compatible with the open-source distributed memory pool; the two routes coexist at the software layer.

Partner progress has to be read separately. Dell, as mentioned earlier: in the October 1 material, CMX is still a Grace-based emulation, plus software validation targeting Vera ARM64 [2]. WEKA splits its own status into three parts: the commercially available Augmented Memory Grid, validation completed on Grace/BlueField-3, and future integration aimed at BlueField-4 STX [30]. VAST's published HiCache guide takes yet another route: data transits through host DRAM, with the NIXL POSIX plugin and NFS over RDMA reaching storage [31]. It shows that ordinary storage can also join KV tiering through the shared interface, but it uses neither CMX's dedicated hardware nor DOCA Memos.

Viewed together, the CMX ecosystem is being validated partner by partner and delivered in batches. When selecting, ignore whatever label the vendor wears and ask which path the data actually takes.

![Figure 6: The ecosystem chain. Hardware reference architecture, transport plugins, framework connectors, software distribution, and production certification each mature on their own schedule; no single item substitutes for end-to-end validation.](/media/articles/cmx-context-memory-tier-analysis/en-fig6-ecosystem-chain.png)

Figure 6: The ecosystem chain. Hardware reference architecture, transport plugins, framework connectors, software distribution, and production certification each mature on their own schedule; no single item substitutes for end-to-end validation.

On the broader accelerated-storage-interface front, NVIDIA announced in September that the cuObject client and server libraries are generally available (GA), while also advancing xio-sig and the SCADA Server SDK; SCADA's collaboration examples include prototypes, and the protocol interoperability work has its own evolution stages [32]. The intent is readable: NVIDIA wants to gather the industry's bespoke interfaces toward a more stable ecosystem entrance. But cuObject, SCADA, and DOCA Memos are three different things; support for one does not confer the capabilities of the other two.

The value of certification is moving the conversation from peak numbers to sustained operation. The NVIDIA-Certified Storage documentation stresses real workloads, p50-to-p99 distributions, failure recovery, and support response, and states that certification applies only to the specific product and configuration tested [33]. So a general storage certification cannot prove conformance for every CMX API, nor does it carry over directly across product lines.

For users, the thing to demand most is evidence of portability: can catalogs and objects be exported, who controls the state format, how much data must be re-warmed after switching backends, and who is responsible when something breaks, the framework side or the storage side. A unified interface saves writing a few adapters, but these questions remain. Writing these clauses into the procurement contract beats watching peak numbers in a demo.

## 14 How to test it

The most useful test input is a production trace, one that preserves arrival times, session gaps, prefix reuse, and length distributions; hand-repeated prompts cannot replace it. When anonymizing, keep the reuse relationships, otherwise the cache problem degenerates into a pile of random I/O. Fix the model version, input and output lengths, TP configuration, precision, and serving targets too, otherwise result differences cannot be explained.

The first round of testing draws the curve for your existing distributed DRAM. Sweep capacity from small to large, watching how byte hit rate, compute avoided, TTFT distribution, and GPU utilization change, and look for two spots: where marginal benefit starts to decline, and whether an obvious knee appears once the working set exceeds capacity. Without this curve, you cannot tell whether the new flash layer is filling a capacity gap or papering over hot-tier policy problems.

The second round keeps the hot tier unchanged and adds shared flash. Count buffer, page cache, and prefetch occupancy, and report four scenarios separately: a true cold start, metadata restored but data still cold, warmed-up steady state, and cross-node migration. Then re-test under the same-capacity, same-budget, and same-SLO scopes, raise the arrival rate step by step, and keep traffic bursts and large-object mixtures in the mix.

Metrics cannot stop at TTFT. Inter-token latency, total completion time, effective requests completed within SLO, per-tier hit rates and bytes actually read, prefetch waste and write amplification, cancellation ratio and recompute volume, and per-link queues all need recording. String the control layer, transport, and GPU execution time into one complete request trace, and you will know where optimization should start.

Failure drills can look like this: shut down a storage target, restart the catalog service, create network congestion, expire a subset of objects, switch model versions, then watch whether service degrades in a bounded way, whether a global recompute or warm-up storm gets triggered, and whether the system returns to steady state after recovery.

For launch, start with flash bypassed: first only record "would reading flash have helped," then enable for the small set of requests where the benefit is clear, ramp up gradually, and always keep a one-switch fallback to "DRAM + recompute." The LMCache paper discusses how the crossover between storage restore and recompute shifts with bandwidth [34], but the long-context threshold in its configuration is not a universal rule. Measure the threshold from your own model, network, and workload.

## 15 How to choose

Our view is that for teams already running distributed DRAM pools, CMX today belongs in a validation project rather than directly on a procurement list. First, public data still contains no controlled comparison against distributed DRAM. Second, the worked example in Section 8 shows that if the saved compute cannot be realized, the math does not close.

If the hot working set fits economically in DRAM and interactive P99 requirements are strict, optimizing or expanding distributed memory is usually the most direct move. If insufficient memory is already causing large amounts of expensive recompute and the reuse distribution has a clear long tail, DRAM plus shared flash is worth a serious validation. If requests barely reuse, recompute is cheap, or restore has long been network-bound, staying with recompute may be the more reasonable choice.

| Workload profile | Validate first | Prefer | Avoid |
| --- | --- | --- | --- |
| Hot set fits in memory, strict P99 | DRAM capacity curve and tails | Optimize or expand DRAM | Routing hot hits through flash |
| Insufficient capacity, clear long-term reuse | New effective hits and restore deadlines | DRAM hot tier + shared flash | Writing every evicted block to disk |
| Low reuse, cheap recompute | Reuse value and actual GPU cost | Recompute, cache a few hot spots | Buying capacity for retention that never pays |
| PD disaggregation, network near saturation | Combined traffic of migration and restore | Locality, merged transfers, selective tiering | Adding SSD without fixing the network |
| Lots of idle host memory already | Availability, contention, incremental cost | Use distributed DRAM first | Treating idle memory as permanently free |

CMX's significance is putting context capacity, the network data path, and inference scheduling into one infrastructure design. Proving its value depends neither on the slogan "flash replaces memory" nor on multiples measured against a no-cache baseline, but on two demonstrations: while holding hot-tier response steady, the new capacity recovers valuable misses in time; and the money saved can actually be realized.

For teams already running distributed KV memory pools, we think the most realistic target is a combination that degrades gracefully: DRAM carries hot state, shared flash keeps the warm state worth keeping, and recompute takes what is cheap to rebuild or impossible to recover, with state contracts, deadlines, and a cost model connecting the three. Get there, and the storage hierarchy genuinely serves the inference system instead of being one more line on the procurement list.

---

## References

1. NVIDIA. [NVIDIA Launches BlueField-4 STX Storage Architecture With Broad Industry Adoption, 2026-03-16](https://investor.nvidia.com/news/press-release-details/2026/NVIDIA-Launches-BlueField-4-STX-Storage-Architecture-With-Broad-Industry-Adoption/default.aspx)
2. Dell. [Breaking the AI Inference Context Memory Barrier with Dell Storage, 2026-10-01](https://www.dell.com/en-us/infohub/articles/breaking-the-ai-inference-context-memory-barrier-with-dell-storage)
3. TrendForce. [Rapid Contract Price Surge Drives 1Q26 DRAM Industry Up 81% QoQ, 2026-06-01](https://www.trendforce.com/presscenter/news/20260601-13070.html) (traditional DRAM actually up about +93–98% QoQ; 2Q26 forecast +58–63%)
4. NVIDIA. [Introducing NVIDIA BlueField-4-Powered CMX Context Memory Storage Platform for the Next Frontier of AI, 2026-03-16](https://developer.nvidia.com/blog/introducing-nvidia-bluefield-4-powered-inference-context-memory-storage-platform-for-the-next-frontier-of-ai)
5. Mooncake Community. [Scaling KV Cache Beyond Memory with Mooncake SSD Offloading, 2026-07-15](https://kvcache.ai/blog/scaling-kv-cache-beyond-memory) (SSD offload experiment configuration and per-round results in the article text and figures)
6. DeepSeek-AI. [DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression, arXiv:2609.19969, 2026-09-17](https://arxiv.org/abs/2609.19969) (§3.2)
7. LMCache / Samsung. [Raw Block in LMCache: Building a Fast, Recoverable NVMe Tier for KV Cache, 2026-09-22](https://blog.lmcache.ai/en/2026/09/22/raw-block-in-lmcache-building-a-fast-recoverable-nvme-tier-for-kv-cache)
8. LMCache. [PR #2948: [Feat][RawBlock] Add TP>1 support and compact batched retrieval path](https://github.com/LMCache/LMCache/pull/2948) (TP4 end-to-end validation)
9. vLLM Team. [Serving Agentic Workloads at Scale with vLLM x Mooncake, 2026-05-06](https://vllm.ai/blog/2026-05-06-mooncake-store)
10. Qin et al. [Mooncake: A KVCache-centric Disaggregated Architecture for LLM Serving, arXiv:2407.00079](https://arxiv.org/abs/2407.00079) (v5, revised 2026-10-08, abstract)
11. Qin et al. [Mooncake: Trading More Storage for Less Computation (FAST '25)](https://www.usenix.org/system/files/fast25-qin.pdf)
12. TrendForce. [Price Rally Drives 4Q25 DRAM Revenue Up 29.4%; Samsung Regains No. 1 Market Share, 2026-02-26](https://www.trendforce.com/presscenter/news/20260226-12937.html)
13. TrendForce. [Memory Price Outlook for 1Q26 Sharply Upgraded; QoQ Increases of All Product Categories to Hit Record Highs, 2026-02-02](https://www.trendforce.com/presscenter/news/20260202-12911.html)
14. Fusion Worldwide (Czuczwa, A.). [Why DDR5 Prices Have Nearly Quadrupled in 2026, 2026-07-23](https://info.fusionww.com/blog/why-ddr5-prices-have-nearly-quadrupled-in-2026) (distributor research)
15. NVIDIA NIXL. [Backend Plugin Interface Overview (BackendGuide.md)](https://github.com/ai-dynamo/nixl/blob/main/docs/BackendGuide.md)
16. NVIDIA NIXL v1.5.0. [Northbound C++ API (src/api/cpp)](https://github.com/ai-dynamo/nixl/tree/v1.5.0/src/api/cpp)
17. NVIDIA NIXL v1.5.0. [backend\_plugin.h](https://github.com/ai-dynamo/nixl/blob/v1.5.0/src/api/cpp/backend/backend_plugin.h)
18. NVIDIA NIXL v1.5.0. [backend\_engine.h](https://github.com/ai-dynamo/nixl/blob/v1.5.0/src/api/cpp/backend/backend_engine.h)
19. NVIDIA NIXL v1.5.0. [nixl\_agent.cpp](https://github.com/ai-dynamo/nixl/blob/v1.5.0/src/core/nixl_agent.cpp) (backend creation and matching logic)
20. NVIDIA NIXL v1.5.0. [Plugin directory and build manifest (src/plugins, incl. per-plugin READMEs)](https://github.com/ai-dynamo/nixl/tree/v1.5.0/src/plugins)
21. NVIDIA NIXL. [NVIDIA Inference Xfer Library (nixl.md)](https://github.com/ai-dynamo/nixl/blob/main/docs/nixl.md)
22. NVIDIA NIXL. [OBJ plugin README](https://github.com/ai-dynamo/nixl/blob/main/src/plugins/obj/README.md) (S3 acceleration engine and memory-type table)
23. LMCache. [PR #3486: DOCA\_MEMOS Storage Backend](https://github.com/LMCache/LMCache/pull/3486) (merged 2026-06-02)
24. LMCache. [NIXL storage backend implementation (dev branch) and Legacy NIXL Backend documentation](https://github.com/LMCache/LMCache/blob/dev/lmcache/v1/storage_backend/nixl_storage_backend.py) (verified 2026-10-25)
25. LMCache. [Multi-process architecture backend capability bits (nixl\_native\_l2\_adapter.py, dev branch)](https://github.com/LMCache/LMCache/blob/dev/lmcache/v1/distributed/l2_adapters/nixl_native_l2_adapter.py)
26. SGLang. [PR #26073: DOCA Memos Support](https://github.com/sgl-project/sglang/pull/26073) (not merged as of verification on 2026-10-25)
27. NVIDIA NIXL. [PR #1569: DDN Infinia Plugin](https://github.com/ai-dynamo/nixl/pull/1569) (merged 2026-06-05)
28. DDN. [DDN Becomes the First Storage Vendor Natively Integrated into NVIDIA KV Cache Management](https://www.ddn.com/blog/ddn-becomes-the-first-storage-vendor-natively-integrated-into-nvidia-kv-cache-management)
29. kvcache-ai. [Mooncake GitHub project updates](https://github.com/kvcache-ai/Mooncake) (TensorRT-LLM KVCMv2 2026-10-10; FlexKV 2026-01-28)
30. WEKA. [WEKA Maximizes Token Output With Lower Cost Per Token on NVIDIA BlueField-4 STX, 2026-03-16](https://www.weka.io/news/neuralmesh-nvidia-stx)
31. VAST Data. [SGLang HiCache Using NIXL](https://kb.vastdata.com/docs/sglang-hicache-using-nixl-nvidia) (updated 2026-10-22)
32. NVIDIA. [Expanding AI Storage Access with NVIDIA cuObject and the NVIDIA SCADA Server SDK, 2026-09-30](https://developer.nvidia.com/blog/expanding-ai-storage-access-with-nvidia-cuobject-and-the-nvidia-scada-server-sdk)
33. NVIDIA. [NVIDIA-Certified Storage](https://docs.nvidia.com/certification-programs/certified-storage/latest/nvidia-certified-storage.html)
34. Cheng et al. [LMCache: An Efficient KV Cache Layer for Enterprise-Scale LLM Inference, arXiv:2510.09665, 2025-10-08](https://arxiv.org/abs/2510.09665)
