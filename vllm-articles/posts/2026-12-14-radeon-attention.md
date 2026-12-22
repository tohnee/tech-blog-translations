---
title: "Split, Share, Compress: How vLLM Attention Backends Read the KV Cache on AMD Radeon"
date: 2026-12-14
source: https://vllm.ai/blog/2026-12-14-radeon-attention
crawled: 2026-12-22
---

AMD and Embedded LLM

[#performance](https://vllm.ai/blog/tags/performance)[#rocm](https://vllm.ai/blog/tags/rocm)[#amd](https://vllm.ai/blog/tags/amd)[#radeon](https://vllm.ai/blog/tags/radeon)[#attention](https://vllm.ai/blog/tags/attention)

In this article

- [1. Count Parallelism First: How Many Work Groups Does One Request Get?](#count-parallelism-first)
- [2. Split the History Across Work Groups: 32K TPOT 108.4 → 38.0 to 42.4 ms on R9700](#split-the-history)
- [3. Share KV Loads Across Query Heads: 1.01 to 1.11× at 8K Chunks, 1.37 to 3.14× at 16 Tokens](#share-kv-loads)
- [4. Compress the KV Cache with Octave: 1.86 to 3.59 Times the KV Tokens in Equal Memory](#compress-the-kv-cache)
- [5. The Six Backends at a Glance](#backend-rules-at-a-glance)
- [6. Experiments](#experiments)
- [7. Summary and How to Run It](#summary-and-flags)
- [Acknowledgements](#acknowledgements)
- [Appendix: How We Measured](#appendix-how-we-measured)
- [Sources](#sources)

You serve `Qwen3.8-27B-FP8` across two 32 GB AMD Radeon™ AI PRO R9700 GPUs. Short prompts respond right away. Then one coding agent reaches **32,768 tokens** of conversation history, and with `ROCM_ATTN` each new token takes **108.4 ms**. Memory and bandwidth sit spare; the attention kernel gives the GPUs too little work to do at once.

This post explains three ways the vLLM attention backends for AMD Radeon™ Graphics read the KV cache faster:

1. **Split** each request's history across many work groups, then combine the partial results.
2. **Share** each KV load across all the query heads that use it.
3. **Compress** the KV cache with Octave, so each token's keys and values take fewer bytes.

The post compares six vLLM attention backends: `ROCM_ATTN`, `TRITON_ATTN`, `ROCM_SEGMENTED_ATTN`, `ROCM_AITER_UNIFIED_ATTN`, `ROCM_OCTAVE` and `ROCM_RDNA_ATTN`.

We measure the attention backends on three generations of AMD Radeon™ Graphics:

- AMD Radeon™ AI PRO R9700 (RDNA™ 4 architecture, gfx1201), two GPUs
- AMD Radeon™ RX 7900 XTX (RDNA™ 3 architecture, gfx1100), two GPUs
- AMD Radeon™ 8060S Graphics in the AMD Ryzen™ AI Max+ 395, also known as Strix Halo (RDNA™ 3.5 architecture, gfx1151), one GPU

**TL;DR:**

- **What to run:**
  - On **R9700** and **RX 7900 XTX**, keep the default, `TRITON_ATTN`. The split decode kernel already cuts `32K` single-request decode from **108.4 → 38.0 ms** (`2.85×`) and **93.2 → 18.6 ms** (`5.01×`) over unsplit `ROCM_ATTN`.
  - On **Strix Halo**, switch off the unsplit `ROCM_ATTN` default (137.1 ms / 182.9 s TTFT): `ROCM_RDNA_ATTN`, `ROCM_SEGMENTED_ATTN` and `ROCM_AITER_UNIFIED_ATTN` take 82.1–85.3 ms / 150.7–156.0 s, and `TRITON_ATTN`, which runs untuned settings on this GPU, 103.0 ms / 397.9 s.
  - Add `ROCM_OCTAVE` (`octave_k3v4`) only if you run out of KV memory: the compressed cache fits **1.86×–3.59×** as many tokens at similar single-request speed, at the cost of lossy 3/4-bit compression.
- **What you’ll learn if you read on:**
  - Why **splitting** drives **97%** of the decode gain, leaving attention at 3–11% of R9700 token time.
  - Why the gain from **sharing** KV loads grows from **1.01–1.11×** on 8K prefill chunks to **1.37–3.14×** on 16-token chunks.
  - How vLLM’s six Radeon backends split the history, share KV loads and store the KV cache.

**Disclaimer:** every example, number and figure in this post uses one model, `Qwen3.8-27B`, in FP8 on R9700 and W4A16 on RX 7900 XTX and Strix Halo. Work-group counts, split sizes and speed-ups depend on the model, the prompt length and the GPU, so other models can behave differently. [Section 6.1](#experiment-setup) lists the machines and the setup.

---

## 1. Count Parallelism First: How Many Work Groups Does One Request Get?

Imagine a grocery store with **64 checkout clerks** who work in pairs, and one shopper with two very large carts. Each cart goes to one pair of clerks, so at most **four clerks** scan items one by one while at least **60 clerks** stand idle. Opening more lanes does not help. The only way to use the idle clerks is to split the carts across the empty counters.

On a GPU, the clerks are **compute units (CUs)** and the carts are **work groups**: independent blocks of threads that the GPU schedules onto CUs. A work group can use at most 2 CUs [[13](#src-13)], so a kernel that launches few work groups leaves most CUs idle. Two work groups keep at most 4 of the R9700's 64 CUs busy.

Let us plug in the numbers for `Qwen3.8-27B`. Of the **64** transformer layers, **48** use constant-state Gated DeltaNet recurrence and **16** use full causal Grouped-Query Attention (GQA). Each full-attention layer has **24** query heads and **4** KV heads, so `G = 6` query heads share each KV head. The head dimension is **`D = 256`**. With tensor parallelism across two GPUs (`TP = 2`), each GPU owns **two KV heads** per layer.

During decode, each request adds one token per step. If the backend does not split the history, its decode kernel creates one work group per `(request, KV head)` pair, so one request gives `1 × 2 = 2` work groups per GPU on the R9700. The table applies the same rule to all three machines:

| Machine | GPU (architecture) | CUs per GPU | TP | KV heads per GPU | Unsplit work groups at concurrency 1 |
| --- | --- | --- | --- | --- | --- |
| 2× Radeon AI PRO R9700 | gfx1201 (RDNA 4) | 64 | 2 | 2 | **2** |
| 2× Radeon RX 7900 XTX | gfx1100 (RDNA 3) | 96 | 2 | 2 | **2** |
| Ryzen AI Max+ 395 (Strix Halo) | gfx1151 (RDNA 3.5) | 40 | 1 | 4 | **4** |

Even on Strix Halo, the best case here, 4 work groups can keep at most 8 of its 40 CUs busy.

[Figure 1](#visual-anim1_cu_starvation) shows the R9700 decoding one request with a 32,768-token history. `ROCM_ATTN` launches 2 work groups, so at most 4 of the 64 CUs work. `ROCM_SEGMENTED_ATTN` splits each KV head's history into 32 pieces ([Section 2](#split-the-history) explains how) and launches 64 work groups, which keeps all 64 CUs busy. Measured per layer, that cuts the time from 4.37 ms to 0.099 ms.

Figure 1

[Interactive figure](https://vllm.ai/blog-assets/interactive\_pages/radeon-attention/anim1-cu-starvation.html)

![Figure 1: 64-CU R9700 at 32,768 tokens, one request: unsplit ROCM_ATTN with 2 work groups (4.37 ms per layer) against ROCM_SEGMENTED_ATTN with 32 pieces per KV head and 64 work groups (0.099 ms).](https://vllm.ai/blog-assets/figures/2026-12-13-radeon-attention/figure-1-work-groups.png)

Figure 1: 64-CU R9700 at 32,768 tokens, one request: unsplit ROCM\_ATTN with 2 work groups (4.37 ms per layer) against ROCM\_SEGMENTED\_ATTN with 32 pieces per KV head and 64 work groups (0.099 ms).

**Figure 1:** One request at `32K` on one 64-CU R9700 GPU, which holds two of the model's four KV heads: `ROCM_ATTN` launches two work groups (one per KV head), each reading all 32,768 tokens (4.37 ms per layer). `ROCM_SEGMENTED_ATTN` cuts each KV head's history into 32 pieces of 1,024 tokens, so `ROCM_SEGMENTED_ATTN` launches 2 × 32 = 64 work groups (0.099 ms including the merge). Times are from the kernel traces in [Section 6](#experiments); the animation itself is slowed down to be visible. Use the concurrency buttons to see how the piece count drops as requests are added. The read-rate labels in the animation compare with the R9700’s theoretical 640 GB/s; against the measured 623.5 GB/s, the unsplit read is still 1.2% and the split read is 56%.

### How Slow is One Unsplit Layer?

To see what the idle CUs cost, we time the attention kernel with `rocprofv3`, AMD's profiler, which records how long each GPU kernel runs (the traces are described in [Section 6](#experiments)). We use `ROCM_ATTN` as the reference on every machine, even where it is not the default, because it does not split the history for this model (the next subsections explain why).

With only two work groups per GPU, the unsplit `ROCM_ATTN` kernel uses just **1.2%** of the R9700's measured memory bandwidth. Here is the arithmetic for R9700 at `32K`, decode, concurrency 1:

- **Data read:** one KV head's keys and values take `32,768 × 256 × 2 × 1 B = 16.8 MB` in FP8. Each R9700 GPU holds two KV heads, so each GPU reads **33.55 MB** per full-attention layer per decode step.
- **Time:** the `ROCM_ATTN` kernel takes **4.37 ms** per layer, an effective read rate of **7.7 GB/s**.
- **What the GPU can do:** the specification, the theoretical peak from the memory clock and bus width, is 640 GB/s. A 512 MiB sustained-read probe (larger than the on-chip AMD Infinity Cache™, independent of vLLM) measures what the GPU sustains in practice: **623.5 GB/s** [[12](#src-12)]. Percentages in this post use the measured rate.
- **Result:** 7.7 ÷ 623.5 = **1.2%**.

The table gives the same steps for all three machines. On these three machines, the probe reaches 93.5%–97.4% of the specification. R9700 uses an FP8 cache; RX 7900 XTX and Strix Halo use a 16-bit cache.

| Decode at `32K`, concurrency 1 | R9700 | RX 7900 XTX | Strix Halo |
| --- | --- | --- | --- |
| KV read per layer per decode step | 33.55 MB | 67.1 MB | 134.2 MB |
| `ROCM_ATTN` kernel time per layer | 4.37 ms | 4.71 ms | 5.16 ms |
| Effective read rate | 7.7 GB/s | 14.3 GB/s | 26.0 GB/s |
| Specification | 640 GB/s | 960 GB/s | 256 GB/s |
| Measured sustained read | 623.5 GB/s | 897.4 GB/s | 241.1 GB/s |
| **Effective rate as % of measured** | **1.2%** | **1.6%** | **10.8%** |

### Which Backend Runs by Default

Whether a request runs into the idle-CU problem depends on the attention backend. This post compares six of vLLM's attention backends on Radeon GPUs. `ROCM_ATTN`, used above, does not split the history for this model; the other five in this post do ([Section 2](#split-the-history)). So the next question is which backend you get.

If you do not pass `--attention-backend`, vLLM picks a backend based on the GPU type and a few settings. The selection logic is in `vllm/platforms/rocm.py`:

- **R9700 and RX 7900 XTX:** `TRITON_ATTN`. [PR #60418](https://github.com/vllm-project/vllm/pull/60418) moved `TRITON_ATTN` ahead of `ROCM_ATTN` on these two GPUs [[4](#src-4)].
- **Strix Halo:** `ROCM_ATTN`. [PR #67445](https://github.com/vllm-project/vllm/pull/67445) would make `ROCM_RDNA_ATTN` the default here, but the PR is still open [[6](#src-6)]. So on Strix Halo, a request runs unsplit unless you choose another backend.

The other four backends, `ROCM_SEGMENTED_ATTN`, `ROCM_AITER_UNIFIED_ATTN`, `ROCM_RDNA_ATTN` and `ROCM_OCTAVE`, run only when you pass the flag. Two settings change the default: `VLLM_ROCM_USE_AITER=1` puts `ROCM_AITER_UNIFIED_ATTN` first on the R9700, and an `fp8_e5m2` KV cache keeps `ROCM_ATTN` first on the R9700 and RX 7900 XTX. Our R9700 runs use `fp8` (e4m3). With the settings in this post, the server picks `TRITON_ATTN` on R9700 and RX 7900 XTX, and `ROCM_ATTN` on Strix Halo.

**`ROCM_ATTN` splits only on its native kernel.** It has a native decode kernel that does split: it cuts the history into 256-token pieces and merges them. On RDNA, vLLM uses the native kernel only when the setup passes this check [[2](#src-2)]:

```
# vllm/platforms/rocm.py, lines 495-506, RDNA branch
return (
    _ON_GFX1X                                                # an RDNA GPU
    and (sliding_window == 0 or sliding_window == (-1, -1))  # no sliding window
    and (qtype == torch.half or qtype == torch.bfloat16)     # 16-bit query
    and head_size == 128                                     # Qwen3.8-27B has 256: fails
    and block_size == 16                                     # page of 16 tokens
    and (gqa_ratio >= 3 and gqa_ratio <= 16)                 # 3 to 16 query heads per KV head
    and max_seq_len <= 128 * 1024                            # context up to 131,072 tokens
    and alibi_slopes is None                                 # no ALiBi
    and kv_cache_dtype == "auto"                             # 16-bit KV cache; FP8 on R9700: fails
    and sinks is None                                        # no attention sinks
)
```

Qwen3.8-27B fails this check for three reasons:

- **Head size (all three machines).** Qwen3.8-27B has a head size of 256 (the width of each attention head, which varies by model). The HIP kernel itself supports head sizes 64 and 128, and the CDNA branch of the same function enables both; only the RDNA branch limits the HIP kernel to 128.
- **FP8 KV cache (R9700).** On the R9700, the FP8 KV cache fails the check too.
- **Page size (16-bit runs).** The caller adds one more check: the page size (the number of tokens stored together in the KV cache) must be a power of 2 (`chunked_prefill_paged_decode.py`, lines 420–421). Qwen3.8-27B mixes attention and linear-attention layers, and in our 16-bit runs vLLM gave the model 784-token pages, which also fail.

When the check fails, `ROCM_ATTN` falls back to a Triton kernel that does not split. That kernel gives each request and KV head one work group, which reads the whole history. On Strix Halo, [PR #69521](https://github.com/vllm-project/vllm/pull/69521) added 16-token tiles for wide heads to the Triton kernel [[5](#src-5)], but the kernel still does not split.

[Section 2](#split-the-history) shows how the other backends split the history to give the GPU more work groups.

---

## 2. Split the History Across Work Groups: 32K TPOT 108.4 → 38.0 to 42.4 ms on R9700

To use the idle compute units (CUs), **split-KV** decoding cuts each KV head's history into pieces and gives each piece its own work group, so one decode step launches more work groups. The idea resembles asking a team to summarize a long report: instead of one person reading every page, each person reads one section and writes a short summary, and an editor combines the summaries.

In decode, a split takes four steps ([Figure 2](#visual-fig2_split_merge)):

1. **Cut.** The backend divides the history into pieces that do not overlap.
2. **Read.** Each work group reads only its own piece, and the work groups run at the same time. With four equal pieces, each reads a quarter of the history.
3. **Hand back.** A work group cannot return the final answer, because softmax (the step that turns the attention scores into weights that add up to 1) needs the scores of the whole history. The work group returns a partial answer for its piece and a **piece score**, which says how much attention weight the piece holds.
4. **Merge.** A merge step turns each piece score into a weight and takes the weighted average of the partial answers. The result equals what one work group reading the whole history would produce, up to floating-point rounding.

Figure 2

[Interactive figure](https://vllm.ai/blog-assets/interactive\_pages/radeon-attention/fig2-split-merge.html)

![Figure 2: a 16-page history cut into four pieces of four pages; four work groups each read one piece and hand back a partial answer with weight 1, 0.25, 0.5 and 0.125; a weighted merge gives one output.](https://vllm.ai/blog-assets/figures/2026-12-13-radeon-attention/figure-2-split-merge.png)

Figure 2: a 16-page history cut into four pieces of four pages; four work groups each read one piece and hand back a partial answer with weight 1, 0.25, 0.5 and 0.125; a weighted merge gives one output.

**Figure 2:** The four steps of a split in decode: cut, read, hand back and merge. Four work groups share one 16-page history; each hands back a partial answer and a weight (1, 0.25, 0.5 and 0.125, the values in the worked example below), and the merge combines them into one output. This example computes the weights as powers of 2, as `ROCM_SEGMENTED_ATTN` does.

### Where the Weights in Figure 2 Come From

While a work group reads its piece, it keeps three running values for each query head:

- **Maximum score:** the largest attention score in the piece so far.
- **Weight sum:** the sum of the weights of the tokens read so far.
- **Value sum:** the sum of the tokens' value vectors, each multiplied by its token's weight.

The piece's partial answer is `value sum ÷ weight sum`. The score that the work group hands back in [Figure 2](#visual-fig2_split_merge), the piece score, is `maximum score + log2(weight sum)`: the larger it is, the more attention weight the piece holds. (Kernel code calls the piece score the log-sum-exp, or LSE.)

Suppose the four pieces in [Figure 2](#visual-fig2_split_merge) hand back piece scores of 10, 8, 9 and 7. The merge:

1. Subtracts the largest piece score (10) and raises 2 to the result: `2^0, 2^−2, 2^−1, 2^−3` = weights 1, 0.25, 0.5 and 0.125. Subtracting the largest keeps every weight at 1 or below, so no number overflows.
2. Adds the weights: 1 + 0.25 + 0.5 + 0.125 = 1.875.
3. Divides each weight by 1.875 to get each piece's share of the attention: 53.3%, 13.3%, 26.7% and 6.7%. The output is the sum of each partial answer times its share.

The division makes the shares add up to 100%, so the output is a weighted average of the partial answers. Without the division, the output would be 1.875 times the correct value.

### How Each Backend Splits and Merges

Every backend in this post that splits follows the four steps in [Figure 2](#visual-fig2_split_merge). The backends differ in four details: how the history is cut, what a work group hands back, where the merge runs, and whether the token weights are computed as powers of 2 or powers of *e*. The parts below explain three of these details, and the table after them lists all four for each backend [[2](#src-2)][[3](#src-3)][[7](#src-7)].

**How the history is cut.** Most backends cut the history into consecutive pieces of equal length that start and end on the kernel's tile boundaries (a tile is the block of data a work group processes at a time); the table below lists the tile sizes. `ROCM_OCTAVE` also cuts consecutive pieces of equal length. On R9700 these pieces are not aligned to tiles, so a piece can start in the middle of a KV page. `ROCM_RDNA_ATTN` deals the history out like cards: with five pieces, each piece takes 16 consecutive tokens out of every 80, so piece 1 reads tokens 0–15, 80–95, 160–175 and so on.

**What a work group hands back.** There are two forms. Both give the same output up to rounding; they differ in when the division by the weight sum happens.

- **Divided before the merge:** the partial answer (`value sum ÷ weight sum`) and the piece score. The merge works as in the example above.
- **Divided after the merge:** the value sum, weight sum and maximum score as they are. The merge scales each piece's value sum and weight sum to the largest maximum score across the pieces, adds them up, and divides the total value sum by the total weight sum.

**Powers of 2 or *e*.** A token's weight can be computed as `2^(score − maximum)` or `e^(score − maximum)`. GPUs compute powers of 2 faster. A backend that uses powers of 2 first multiplies each score by `log2(e) ≈ 1.4427`; because `e^x = 2^(1.4427 × x)`, the weights come out the same.

The table below lists the four details for each backend in this post.

| Backend | How the history is cut | A work group hands back | Where the merge runs | Weights as powers of |
| --- | --- | --- | --- | --- |
| `TRITON_ATTN` | Consecutive pieces on 32-token (R9700) or 16-token tiles | Divided after the merge | A second kernel | *e* |
| `ROCM_SEGMENTED_ATTN` | Consecutive pieces on 32-token tiles | Divided before the merge, in 32-bit floating point | A second kernel, not launched when the history is not split | 2 |
| `ROCM_AITER_UNIFIED_ATTN` | Consecutive pieces on 64-token tiles | Divided after the merge | A second kernel | 2 |
| `ROCM_RDNA_ATTN` (Strix Halo) | Dealt out in groups of 16 tokens | Divided after the merge | The same kernel: the last work group to finish merges | 2 |
| `ROCM_OCTAVE` (RX 7900 XTX) | Consecutive pieces, a multiple of 16 tokens long | Divided after the merge | A second kernel, which also undoes the rotation of the values | 2 |
| `ROCM_OCTAVE` (R9700) | Consecutive pieces, not aligned to tiles | Divided before the merge, with the rotation already undone | A second kernel | *e* |

Show more merge details

- `ROCM_RDNA_ATTN`: each work group saves its results and adds 1 to a shared counter. The work group that brings the counter to the number of pieces knows it finished last, so it does the merge. This saves one kernel launch per full-attention layer [[8](#src-8)].
- `ROCM_OCTAVE` stores keys and values in a rotated form ([Section 4](#compress-the-kv-cache)), so the output has to be rotated back. On RX 7900 XTX, the merge kernel rotates back once, after merging. On R9700, each work group rotates back its own partial answer before handing it back. The R9700 merge kernel also checks each partial answer for invalid numbers (infinity or NaN) and, if it finds one, recomputes that output without splitting.

### How Many Pieces Each Backend Chooses

Each backend picks the number of pieces with its own rule. Most rules aim for a target number of work groups, so that the GPU's CUs stay busy. The table below lists each backend's rule and the result for one request with a `32K` history.

| Backend | How it picks the number of pieces | R9700 (gfx1201) | RX 7900 XTX (gfx1100) | Strix Halo (gfx1151) |
| --- | --- | --- | --- | --- |
| `ROCM_ATTN` | No split for `D = 256` (see the check in [Section 1](#count-parallelism-first)) | 2 work groups | 2 work groups | 4 work groups |
| `ROCM_SEGMENTED_ATTN` | Targets 64 work groups | 32 pieces, 64 work groups | 32 pieces, 64 work groups | 16 pieces, 64 work groups |
| `ROCM_AITER_UNIFIED_ATTN` | Targets 16 work groups per CU, at most 128 pieces | 128 pieces, 256 work groups | 128 pieces, 256 work groups | 128 pieces, 512 work groups |
| `TRITON_ATTN` | 16 pieces by default, tuned per GPU generation | 32 pieces, 64 work groups | 64 pieces, 128 work groups | 16 pieces, 64 work groups |
| `ROCM_RDNA_ATTN` | Fixed per-shape tables | — | | 5 pieces, 120 work groups |
| `ROCM_OCTAVE` | RX 7900 XTX: 32 pieces. R9700: from concurrency and page-table length | 256 pieces, 512 work groups | 32 pieces, 16 work groups (4 pieces per work group) | — |

Show the conditions and exceptions for each backend

- `ROCM_SEGMENTED_ATTN`: pieces = 64 ÷ (requests × KV heads), rounded up to a power of 2, at most 64. Short histories get fewer pieces.
- `ROCM_AITER_UNIFIED_ATTN`: does not split when the history is 512 tokens or less, or when the unsplit launch would already have more work groups than a limit (256 on R9700, 24 on RX 7900 XTX, 160 on Strix Halo).
- `TRITON_ATTN`: on RDNA 4 (R9700), the number of work groups grows to about 64 with an FP8 query. On RDNA 3 (RX 7900 XTX), the number of pieces is 128 ÷ (requests × KV heads), rounded up to a power of 2, when that is more than 16. Strix Halo uses 16.
- `ROCM_RDNA_ATTN`: one request uses 5 pieces with one work group per query head; two or more use 2 pieces per request and KV head. It is built for 16- and 784-token KV pages only; other page sizes run `TRITON_ATTN`.
- `ROCM_OCTAVE`: on RX 7900 XTX, each work group handles several pieces. On R9700, the page-table length is set by `--max-model-len` (256 pieces at one request with `--max-model-len 65536`).

The table shows one request. With more requests in a decode step, each request brings its own work groups, so fewer pieces per request reach the same target. `TRITON_ATTN` splits whenever a decode step has 16 requests or fewer, which covers every concurrency in this post (1 to 8). [Figure 3](#visual-fig3-split-counts) plots the work groups per GPU at concurrency 1, 2, 4 and 8 on R9700.

Figure 3

![Figure 3: Work groups per GPU at concurrency 1, 2, 4 and 8 on 2× R9700 at 32,768 tokens, against the 64 CUs per GPU. ROCM_ATTN 2 to 16, ROCM_SEGMENTED_ATTN 64, TRITON_ATTN 64 to 256, ROCM_AITER_UNIFIED_ATTN 256 to 1,024, ROCM_OCTAVE 512 to 2,048 and back to 1,024 at concurrency 8.](https://vllm.ai/blog-assets/figures/2026-12-13-radeon-attention/figure-3-split-counts.png)

Figure 3: Work groups per GPU at concurrency 1, 2, 4 and 8 on 2× R9700 at 32,768 tokens, against the 64 CUs per GPU. ROCM\_ATTN 2 to 16, ROCM\_SEGMENTED\_ATTN 64, TRITON\_ATTN 64 to 256, ROCM\_AITER\_UNIFIED\_ATTN 256 to 1,024, ROCM\_OCTAVE 512 to 2,048 and back to 1,024 at concurrency 8.

**Figure 3:** Work groups per GPU as concurrency grows, on 2× R9700 (gfx1201, 64 CUs per GPU), for one full-attention layer with a 32,768-token history. `ROCM_RDNA_ATTN` runs on Strix Halo (gfx1151, 40 CUs) and is not in the chart.

- `ROCM_ATTN` runs unsplit, with one work group per request and KV head, so it stays between 2 and 16.
- `ROCM_SEGMENTED_ATTN` keeps 64 work groups at every concurrency.
- `TRITON_ATTN` and `ROCM_AITER_UNIFIED_ATTN` use more work groups as concurrency grows.
- `ROCM_OCTAVE` uses 512 to 2,048 work groups. Its piece count follows the page-table length, which `--max-model-len` sets, not the history length.
- `ROCM_RDNA_ATTN` (Strix Halo) uses 120 work groups at concurrency 1 and 16 at concurrency 2, where it switches to a different kernel.

Splitting adds one step: a merge, which reads one partial answer per piece. On R9700 at `32K`, concurrency 1, the merge costs (from the kernel traces in [Section 6](#experiments)):

- `ROCM_SEGMENTED_ATTN`: reads the 32 pieces in 96 µs per layer and merges them in 2.5 µs, 99 µs in total. With splitting turned off, the same kernel takes 2,590 µs, 26 times as long.
- `TRITON_ATTN`: merges 32 pieces in 3.4 µs.
- `ROCM_AITER_UNIFIED_ATTN`: merges 128 pieces in 28.8 µs, about 10% of its 300 µs per layer.

### Does Prefill Split?

Before the model generates the first token, the GPU must **prefill** the prompt: compute attention for every prompt token, in chunks of up to `--max-num-batched-tokens` tokens. The GPU divides each chunk into **query blocks** (groups of the chunk's tokens) and gives each query block its own work group, so an `8,192`-token chunk already launches hundreds of work groups without splitting the history. A short chunk over a long history has few query blocks, and each query block must read the whole history. For that case, some backends also split the history during prefill and merge the pieces as in decode.

Each backend decides with its own rule:

- `ROCM_ATTN`: reads the history in one piece in prefill.
- `TRITON_ATTN`: splits only chunks of up to 8 tokens.
- `ROCM_AITER_UNIFIED_ATTN`: applies the decode rule, but counts every query token in the chunk instead of one per request.
- `ROCM_SEGMENTED_ATTN`: uses a separate work-group target for prefill, based on the chunk length, the **total context** (the history already in the KV cache plus the new chunk) and the size of its temporary buffer.
- `ROCM_RDNA_ATTN` (Strix Halo): for one request, aims for four work groups per pair of CUs (80 on Strix Halo's 40 CUs) and splits the history when the chunk's query blocks give fewer.
- `ROCM_OCTAVE`: chunks of up to 128 tokens run the decode kernel and split as in decode. Longer chunks follow a rule that depends on the GPU.

Show the numbers behind each rule

- `ROCM_SEGMENTED_ATTN`:
  - On R9700 (FP8 cache), chunks shorter than 256 tokens aim for about 192 work groups, so a 128-token chunk (48 query blocks) gets four pieces.
  - From 256 tokens, with a total context of `32,768` tokens or more, the kernel uses wider tiles and aims for about 512 work groups, limited by its temporary buffer. A 512-token chunk then gets eight pieces, and even a `2,048`-token chunk splits.
- `ROCM_RDNA_ATTN`:
  - One request: each prefill build sets a maximum number of pieces, four for chunks shorter than 64 tokens.
  - A batch of requests: the kernel splits each query block that has more than an average share of work into up to 16 pieces. In a causal prompt, these are the last query blocks, which read the most history.
- `ROCM_OCTAVE`:
  - Chunks of up to 128 tokens on RX 7900 XTX: all query tokens of the chunk share the decode split buffer, giving 32 pieces for 16 tokens and 4 for 128 tokens.
  - Longer chunks on RX 7900 XTX: the prefill kernel splits the cached history into pieces of at least 2,048 tokens, at most 16 pieces, aiming for about 1,024 work groups.
  - Longer chunks on R9700, for one request: the kernel first expands the cached history to 16-bit values in a scratch buffer and then reads it in one piece.

For example, take one request with `32,768` tokens already cached and no sliding window (Qwen3.8-27B on the three machines from [Section 1](#count-parallelism-first)).

The table below lists the number of pieces for chunk lengths from 16 tokens, the size of a short new message in a long conversation, up to 8,192 tokens, the chunk size in our runs. Each cell says how many pieces the cached history is cut into while the new chunk is prefilled; the new chunk itself stays whole. A 1 means the history is read in one piece.

| Backend | GPU | When the new chunk has this many tokens, the 32,768-token history is read in this many pieces: | | | | |
| --- | --- | --- | --- | --- | --- | --- |
| 16 tokens | 128 tokens | 512 tokens | 2,048 tokens | 8,192 tokens |
| `ROCM_ATTN`, `TRITON_ATTN` | All three | 1 | 1 | 1 | 1 | 1 |
| `ROCM_SEGMENTED_ATTN` | R9700 (gfx1201) | 16 | 4 | 8 | 2 | 1 |
| RX 7900 XTX (gfx1100) | 16 | 2 | 1 | 1 | 1 |
| Strix Halo (gfx1151) | 8 | 1 | 1 | 1 | 1 |
| `ROCM_AITER_UNIFIED_ATTN` | R9700 (gfx1201) | 64 | 8 | 1 | 1 | 1 |
| RX 7900 XTX (gfx1100) | 128 | 1 | 1 | 1 | 1 |
| Strix Halo (gfx1151) | 32 | 1 | 1 | 1 | 1 |
| `ROCM_RDNA_ATTN` | Strix Halo (gfx1151) | 4 | 1 | 1 | 1 | 1 |
| `ROCM_OCTAVE` | R9700 (gfx1201) | 64 | 64 | 1 | 1 | 1 |
| RX 7900 XTX (gfx1100) | 32 | 4 | 16 | 6 | 2 |

The general pattern: the shorter the chunk, the more pieces. At 16 tokens, every backend except `ROCM_ATTN` and `TRITON_ATTN` splits the history; at 8,192 tokens, only `ROCM_OCTAVE` on RX 7900 XTX still does (2 pieces).

---

## 3. Share KV Loads Across Query Heads: 1.01 to 1.11× at 8K Chunks, 1.37 to 3.14× at 16 Tokens

In `Qwen3.8-27B`, **six query heads** (`Q1..Q6`) attend to the **same KV head**. A backend can load that KV head's history once and use it for all six query heads, or load it once per query head. This section shows which backends share the load and how much time the sharing saves.

Figure 4

[Interactive figure](https://vllm.ai/blog-assets/interactive\_pages/radeon-attention/anim3-gqa-shared-reads.html)

![Figure 4: Six query heads share one KV head; packing them into one tile loads the history once instead of six times.](https://vllm.ai/blog-assets/figures/2026-12-13-radeon-attention/figure-4-shared-kv-loads.png)

Figure 4: Six query heads share one KV head; packing them into one tile loads the history once instead of six times.

**Figure 4:** In prefill, `ROCM_ATTN` loads each KV head's history once per query head (six times for Qwen3.8-27B); backends that pack the six query heads into one tile load it once and share it. Use the buttons to compare 1, 4 and 6 query heads per KV head.

In decode, every backend in this post loads each KV head's history once for all six query heads. `ROCM_ATTN`'s decode kernel does this with one work group per KV head. The backends differ in prefill [[2](#src-2)]:

- **Loads six times:** `ROCM_ATTN`. In its prefill kernel (`_fwd_kernel`), each work group handles one query head, so six work groups load the same keys and values.
- **Loads once:** `ROCM_SEGMENTED_ATTN`, `ROCM_AITER_UNIFIED_ATTN`, `TRITON_ATTN` and `ROCM_RDNA_ATTN` (Strix Halo only) put the six query heads of one KV head into the same tile: each row of the tile is one token paired with one of the six query heads. One work group loads each block of keys and values once for all six heads.
- **Depends on the GPU:** `ROCM_OCTAVE`. On R9700, `ROCM_OCTAVE` loads once, like the group above. On RX 7900 XTX, its prefill runs in two steps: the step that reads the cached history loads once for all six heads, and the step that reads the new chunk's own keys and values uses one work group per query head.

We measured the prefill attention kernel time with `rocprofv3` kernel tracing, with one `32,768`-token prompt at concurrency 1. The prompt is prefilled in four chunks of `8K` tokens; each cell is the time for one chunk in one attention layer, averaged over the four chunks. The table gives these times for each backend and machine.

| Backend | Shares KV loads in prefill | R9700 (gfx1201) | RX 7900 XTX (gfx1100) | Strix Halo (gfx1151) |
| --- | --- | --- | --- | --- |
| `ROCM_ATTN` | No | 94.4 ms | 60.1 ms | 823.7 ms |
| `TRITON_ATTN` | Yes | 34.0 ms | 37.6 ms | 4,949.9 ms\* |
| `ROCM_SEGMENTED_ATTN` | Yes | 28.5 ms | 30.6 ms | 313.3 ms |
| `ROCM_AITER_UNIFIED_ATTN` | Yes | 17.9 ms | 48.0 ms | 283.3 ms |
| `ROCM_RDNA_ATTN` | Yes | — | — | 169.4 ms |
| `ROCM_OCTAVE` (`octave_k3v4`) | R9700: yes. RX 7900 XTX: yes for the cached history, no for the new chunk | 15.9 ms | 32.6 ms | — |

Show the table notes (the \* and the `ROCM_OCTAVE` cells)

**The \* on `TRITON_ATTN` (Strix Halo):**

- On Strix Halo, `TRITON_ATTN` runs its default prefill tiles. The vLLM Docker image has tuned prefill settings for R9700 and RX 7900 XTX: 128 query rows per tile for chunks of 4,096 tokens or more. The default is 16 rows, which with six query heads is two query tokens per work group. An `8,192`-token chunk then launches 4,097 work groups per KV head, and each one reads the history up to its own position.
- Its decode also uses the default settings, 16 history pieces and default tiles: 2.20 ms per layer, against 0.733 ms for `ROCM_SEGMENTED_ATTN` with the same 64 work groups.
- Its `32K` TTFT on Strix Halo is 397.9 s, and 150.7 to 182.9 s with the other backends. At `32K` and concurrency 2 to 8, its TPOT there is 989.6 to 8,932.1 ms, because decode steps share the GPU with the other requests' prefill chunks.

**The `ROCM_OCTAVE` cells** add up all of its prefill attention kernels for one chunk and layer. On R9700 these are `expand_prefill` (which expands the cached history to 16-bit values), two `dense_prefill` launches and `finish_prefill`. On RX 7900 XTX they are `prefix_attn` (the cached history), `chunk_attn` (the new chunk) and four `rotate` launches (queries, keys, values and output).

`TRITON_ATTN`, `ROCM_SEGMENTED_ATTN` and `ROCM_AITER_UNIFIED_ATTN` differ from `ROCM_ATTN` in two ways at once:

1. **Sharing:** they load each block of keys and values once for all six query heads.
2. **Tile settings:** they use their own tile sizes, that is, how many query rows and how many history tokens one work group multiplies at a time, and their own number of waves (groups of 32 threads) per tile.

Both change the prefill time, so the table above shows their combined effect. The next part measures sharing alone.

### How Much Does Sharing Alone Save?

To separate the two, we ran an experiment that calls the `ROCM_SEGMENTED_ATTN` prefill kernel twice with the same tile settings: once with the six query heads **packed** into one tile, and once **unpacked**, with one work group per query head. Only the packing changes, and the two outputs match. We test two KV layouts:

- One copy of the KV data shared by the six query heads. It fits in the Infinity Cache of R9700 (64 MB) and RX 7900 XTX (96 MB) and is close to the 32 MB of Strix Halo.
- Six separate copies. They do not fit, so repeated loads go to GPU memory.

Times are medians of ten runs, with `32,768` tokens of history. The table gives the kernel time packed → unpacked; the figure in brackets is the unpacked time divided by the packed time.

| New chunk | KV layout | R9700 (gfx1201) | RX 7900 XTX (gfx1100) | Strix Halo (gfx1151) |
| --- | --- | --- | --- | --- |
| 8,192 tokens | One shared copy | 22.81 → 23.14 ms (1.01) | 26.71 → 26.90 ms (1.01) | 74.56 → 75.31 ms (1.01) |
| Six copies | 47.20 → 49.58 ms (1.05) | 55.87 → 57.09 ms (1.02) | 86.65 → 95.78 ms (1.11) |
| 16 tokens | One shared copy | 0.160 → 0.220 ms (1.37) | 0.251 → 0.442 ms (1.76) | 0.444 → 0.617 ms (1.39) |
| Six copies | 0.225 → 0.449 ms (1.99) | 0.328 → 0.858 ms (2.62) | 0.434 → 1.360 ms (3.14) |

The result depends on the chunk size:

- **8,192-token chunks** (the chunk size in our runs): the unpacked kernel takes 1.01 to 1.11 times as long, so sharing saves 1 to 10%. Each tile is already full of query tokens without packing, so matrix math, not loading, sets the time. Most of the prefill gain over `ROCM_ATTN` therefore comes from the tiling.
- **16-token chunks** (such as a short new message in a long conversation): a tile has few query rows, so sharing matters more. The unpacked kernel takes 1.37 to 3.14 times as long.

---

## 4. Compress the KV Cache with Octave: 1.86 to 3.59 Times the KV Tokens in Equal Memory

Splitting and sharing change how the kernel reads the KV cache. **Octave** changes how many bytes the cache stores per token: `ROCM_OCTAVE` packs keys and values as 3-bit or 4-bit codes [[1](#src-1)]. The cache format is called `octave_k3v4`: `k3` for 3-bit key codes and `v4` for 4-bit value codes. Native Octave kernels are merged for three GPU generations [[9](#src-9)][[10](#src-10)][[11](#src-11)]:

- RDNA 3 (gfx1100): [PR #59774](https://github.com/vllm-project/vllm/pull/59774).
- RDNA 4 (gfx1201): [PR #67844](https://github.com/vllm-project/vllm/pull/67844) and [#70859](https://github.com/vllm-project/vllm/pull/70859).
- Strix Halo (gfx1151): [PR #65696](https://github.com/vllm-project/vllm/pull/65696), merged after the Docker image used in this post, so Strix Halo is outside this post's Octave results.

For `D = 256`, the bytes stored per token per KV head (keys and values together) are:

| `--kv-cache-dtype` | Bytes per token per KV head | Relative to 16-bit | Used in this post |
| --- | --- | --- | --- |
| `auto` (16-bit) | 1,024 | 1.00× | Reference on RX 7900 XTX and Strix Halo |
| `fp8` | 512 | 0.50× | Reference on R9700 |
| `octave_k3v4` | 248 | 0.24× | Octave arm on R9700 and RX 7900 XTX |

`octave_k3v4` stores each token as follows:

- **Keys:** each key has 256 values and is stored as four blocks of 64 values.
  - The first block is the **RoPE block**: Qwen3.8-27B applies RoPE (rotary position encoding, which turns pairs of key values by an angle that depends on the token's position) to the first 64 of the 256 values.
  - Each block is mixed with fixed random sign flips and a Walsh-Hadamard transform (a rotation that spreads the block's values evenly).
  - Each mixed block is then stored as 3-bit codes with one scale per block. The RoPE block gets 4-bit codes instead.
- **Values:** rotated the same way and stored as 4-bit codes.
- **Attention:** scores are computed in the rotated space, with the query rotated like the keys, and the output is rotated back once per query head [[2](#src-2)].

**Output quality.** This post measures the speed and capacity of `octave_k3v4`. The ROCm™ Octave article [[1](#src-1)] measures the output quality of `octave_k3v4` on 4× RX 7900 XTX with `Qwen3.8-27B` W4A16:

- GSM8K: 91.4 against 91.8 with the 16-bit cache (run-to-run noise about ±1.2 points).
- Next-token NLL: 0.00086 nats above the 16-bit cache over one 380K-token document.

Fewer bytes per token means more tokens fit in the same KV memory. The capacity experiment ([Section 6](#experiments)) holds the KV memory budget fixed on each machine and compares how many tokens `octave_k3v4` and the reference format hold, and what that does to TPOT and TTFT. With 8 GiB of KV memory per GPU, `octave_k3v4` holds 1.86 times as many tokens as FP8 on R9700 and 3.59 times as many as the 16-bit cache on RX 7900 XTX ([Section 6.4](#octave-capacity)).

---

## 5. The Six Backends at a Glance

The table compares the six backends on the three ideas of this post, for `Qwen3.8-27B` (`D = 256`, six query heads per KV head): sharing KV loads ([Section 3](#share-kv-loads)), splitting the history ([Section 2](#split-the-history)) and compressing the KV cache ([Section 4](#compress-the-kv-cache)).

| Backend | Shares KV loads in prefill (query heads per load) | Splits the history in decode? | KV cache formats | How to select it |
| --- | --- | --- | --- | --- |
| `ROCM_ATTN` | 1 (one work group per query head) | No: at `D = 256` it falls back to an unsplit Triton kernel, with one work group per request and KV head | 16-bit, FP8 | Default on Strix Halo; `--attention-backend` elsewhere |
| `TRITON_ATTN` | 6 | Yes: 16 pieces by default (32 / 64 / 16 at one request on R9700 / RX 7900 XTX / Strix Halo) | 16-bit, FP8 | Default on RX 7900 XTX and R9700 |
| `ROCM_SEGMENTED_ATTN` | 6 | Yes: targets 64 work groups | 16-bit, FP8 | `--attention-backend` |
| `ROCM_AITER_UNIFIED_ATTN` | 6 | Yes: targets 16 work groups per CU, at most 128 pieces | 16-bit, FP8 | `--attention-backend` |
| `ROCM_RDNA_ATTN` (Strix Halo only) | 6 | Yes: 5 pieces at one request, 2 per request and KV head with more | 16-bit | `--attention-backend` |
| `ROCM_OCTAVE` (R9700, RX 7900 XTX) | 6 (RX 7900 XTX: 6 for the cached history, 1 for the new chunk) | Yes: 32 pieces on RX 7900 XTX, 256 on R9700 at one request | `octave_*` | `--kv-cache-dtype octave_k3v4 --attention-backend ROCM_OCTAVE` |

---

## 6. Experiments

### 6.1 Setup

All runs use the same vLLM Docker image, the same model revision per machine, and the same server flags within each comparison; only `--attention-backend` (or, for Octave, the KV cache format) changes. Setup details are in the [Appendix](#appendix-how-we-measured). All numbers are rounded half up to the decimal places shown (for example, 12.446 tok/s becomes 12.4), and ratios and differences in the text are computed from the rounded values.

In the model name, W4A16 means 4-bit weights with 16-bit activations.

| Machine | Model | Reference KV cache | TP | Backends |
| --- | --- | --- | --- | --- |
| 2× R9700 (gfx1201) | Qwen/Qwen3.8-27B-FP8 | FP8 | 2 | `ROCM_ATTN`, `TRITON_ATTN`, `ROCM_SEGMENTED_ATTN`, `ROCM_AITER_UNIFIED_ATTN`, `ROCM_OCTAVE` |
| 2× RX 7900 XTX (gfx1100) | dbirks/Qwen3.8-27B-W4A16-AutoRound | 16-bit | 2 | `ROCM_ATTN`, `TRITON_ATTN`, `ROCM_SEGMENTED_ATTN`, `ROCM_AITER_UNIFIED_ATTN`, `ROCM_OCTAVE` |
| Strix Halo (gfx1151) | dbirks/Qwen3.8-27B-W4A16-AutoRound | 16-bit | 1 | `ROCM_ATTN`, `TRITON_ATTN`, `ROCM_SEGMENTED_ATTN`, `ROCM_AITER_UNIFIED_ATTN`, `ROCM_RDNA_ATTN` |

### 6.2 Random Prompts on All Three Machines: `2K` and `32K` at Concurrency 1, 2, 4 and 8

Each case uses these settings:

- **Prompt and output:** random prompts of `2,048` or `32,768` tokens, and `256` output tokens.
- **Concurrency:** 1, 2, 4 or 8 requests in flight.
- **Runs:** 4 warmup requests, then 32 measured requests, once.

The metrics are:

- **TPOT:** the time per output token after the first.
- **TTFT:** the time to the first token.
- **Output throughput:** the output tokens of all requests divided by the run time, in tok/s.

The table below shows one case, `32K` at concurrency 1. [Figure 5](#visual-fig5-random-prompts) shows all cases, and the Appendix lists every value.

| Backend, `32K` prompt, concurrency 1 | R9700 (gfx1201) | | | RX 7900 XTX (gfx1100) | | | Strix Halo (gfx1151) | | |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TPOT (ms) | TTFT (s) | Output throughput (tok/s) | TPOT (ms) | TTFT (s) | Output throughput (tok/s) | TPOT (ms) | TTFT (s) | Output throughput (tok/s) |
| `ROCM_ATTN` | 108.4 | 14.5 | 6.1 | 93.2 | 21.0 | 5.7 | 137.1 | 182.9 | 1.18 |
| `TRITON_ATTN` | 38.0 | 10.8 | 12.5 | 18.6 | 19.4 | 10.6 | 103.0 | 397.9 | 0.60 |
| `ROCM_SEGMENTED_ATTN` | 38.1 | 10.4 | 12.7 | 19.2 | 19.0 | 10.7 | 82.9 | 154.4 | 1.46 |
| `ROCM_AITER_UNIFIED_ATTN` | 42.4 | 9.7 | 12.4 | 19.7 | 20.2 | 10.2 | 85.3 | 156.0 | 1.44 |
| `ROCM_RDNA_ATTN` | — | — | — | — | — | — | 82.1 | 150.7 | 1.49 |
| `ROCM_OCTAVE` (`octave_k3v4`) | 38.5 | 9.6 | 13.2 | 19.4 | 19.1 | 10.6 | — | — | — |

Figure 5

![Figure 5, 32,768-token prompts: TPOT, TTFT and output throughput at concurrency 1, 2, 4 and 8, one row per machine. At concurrency 8 (TPOT, TTFT, output throughput): 2× R9700: ROCM_ATTN 513.3 ms, 47.59 s, 11.45 tok/s; TRITON_ATTN 269.9 ms, 29.25 s, 20.85 tok/s; ROCM_SEGMENTED_ATTN 265.3 ms, 28.29 s, 21.31 tok/s; ROCM_AITER_UNIFIED_ATTN 269.9 ms, 25.00 s, 21.79 tok/s; ROCM_OCTAVE 246.5 ms, 26.19 s, 22.96 tok/s. 2× RX 7900 XTX: ROCM_ATTN 560.1 ms, 72.17 s, 9.34 tok/s; TRITON_ATTN 422.4 ms, 58.13 s, 12.21 tok/s; ROCM_SEGMENTED_ATTN 421.6 ms, 58.07 s, 12.23 tok/s; ROCM_AITER_UNIFIED_ATTN 438.6 ms, 60.30 s, 11.76 tok/s; ROCM_OCTAVE 443.1 ms, 49.26 s, 12.62 tok/s. Strix Halo: ROCM_ATTN 4,624.9 ms, 484.25 s, 1.23 tok/s; TRITON_ATTN 8,932.1 ms, 942.52 s, 0.64 tok/s; ROCM_SEGMENTED_ATTN 3,622.9 ms, 406.96 s, 1.54 tok/s; ROCM_AITER_UNIFIED_ATTN 3,547.8 ms, 384.99 s, 1.59 tok/s; ROCM_RDNA_ATTN 3,482.4 ms, 360.53 s, 1.64 tok/s.](https://vllm.ai/blog-assets/figures/2026-12-13-radeon-attention/figure-5-random-prompts-32k.png)

Figure 5, 32,768-token prompts: TPOT, TTFT and output throughput at concurrency 1, 2, 4 and 8, one row per machine. At concurrency 8 (TPOT, TTFT, output throughput): 2× R9700: ROCM\_ATTN 513.3 ms, 47.59 s, 11.45 tok/s; TRITON\_ATTN 269.9 ms, 29.25 s, 20.85 tok/s; ROCM\_SEGMENTED\_ATTN 265.3 ms, 28.29 s, 21.31 tok/s; ROCM\_AITER\_UNIFIED\_ATTN 269.9 ms, 25.00 s, 21.79 tok/s; ROCM\_OCTAVE 246.5 ms, 26.19 s, 22.96 tok/s. 2× RX 7900 XTX: ROCM\_ATTN 560.1 ms, 72.17 s, 9.34 tok/s; TRITON\_ATTN 422.4 ms, 58.13 s, 12.21 tok/s; ROCM\_SEGMENTED\_ATTN 421.6 ms, 58.07 s, 12.23 tok/s; ROCM\_AITER\_UNIFIED\_ATTN 438.6 ms, 60.30 s, 11.76 tok/s; ROCM\_OCTAVE 443.1 ms, 49.26 s, 12.62 tok/s. Strix Halo: ROCM\_ATTN 4,624.9 ms, 484.25 s, 1.23 tok/s; TRITON\_ATTN 8,932.1 ms, 942.52 s, 0.64 tok/s; ROCM\_SEGMENTED\_ATTN 3,622.9 ms, 406.96 s, 1.54 tok/s; ROCM\_AITER\_UNIFIED\_ATTN 3,547.8 ms, 384.99 s, 1.59 tok/s; ROCM\_RDNA\_ATTN 3,482.4 ms, 360.53 s, 1.64 tok/s.

![Figure 5, 2,048-token prompts: TPOT, TTFT and output throughput at concurrency 1, 2, 4 and 8, one row per machine. At concurrency 8 (TPOT, TTFT, output throughput): 2× R9700: ROCM_ATTN 53.1 ms, 2.84 s, 124.86 tok/s; TRITON_ATTN 49.7 ms, 2.83 s, 131.83 tok/s; ROCM_SEGMENTED_ATTN 49.3 ms, 2.82 s, 132.80 tok/s; ROCM_AITER_UNIFIED_ATTN 51.2 ms, 2.74 s, 129.57 tok/s; ROCM_OCTAVE 49.9 ms, 2.83 s, 131.60 tok/s. 2× RX 7900 XTX: ROCM_ATTN 45.9 ms, 5.40 s, 119.65 tok/s; TRITON_ATTN 41.5 ms, 5.37 s, 128.39 tok/s; ROCM_SEGMENTED_ATTN 41.6 ms, 5.38 s, 128.05 tok/s; ROCM_AITER_UNIFIED_ATTN 42.6 ms, 5.27 s, 126.99 tok/s; ROCM_OCTAVE 41.9 ms, 5.31 s, 128.11 tok/s. Strix Halo: ROCM_ATTN 181.6 ms, 45.56 s, 22.28 tok/s; TRITON_ATTN 195.1 ms, 49.11 s, 20.71 tok/s; ROCM_SEGMENTED_ATTN 174.9 ms, 43.59 s, 23.22 tok/s; ROCM_AITER_UNIFIED_ATTN 178.5 ms, 44.58 s, 22.72 tok/s; ROCM_RDNA_ATTN 182.0 ms, 45.53 s, 22.27 tok/s.](https://vllm.ai/blog-assets/figures/2026-12-13-radeon-attention/figure-5-random-prompts-2k.png)

Figure 5, 2,048-token prompts: TPOT, TTFT and output throughput at concurrency 1, 2, 4 and 8, one row per machine. At concurrency 8 (TPOT, TTFT, output throughput): 2× R9700: ROCM\_ATTN 53.1 ms, 2.84 s, 124.86 tok/s; TRITON\_ATTN 49.7 ms, 2.83 s, 131.83 tok/s; ROCM\_SEGMENTED\_ATTN 49.3 ms, 2.82 s, 132.80 tok/s; ROCM\_AITER\_UNIFIED\_ATTN 51.2 ms, 2.74 s, 129.57 tok/s; ROCM\_OCTAVE 49.9 ms, 2.83 s, 131.60 tok/s. 2× RX 7900 XTX: ROCM\_ATTN 45.9 ms, 5.40 s, 119.65 tok/s; TRITON\_ATTN 41.5 ms, 5.37 s, 128.39 tok/s; ROCM\_SEGMENTED\_ATTN 41.6 ms, 5.38 s, 128.05 tok/s; ROCM\_AITER\_UNIFIED\_ATTN 42.6 ms, 5.27 s, 126.99 tok/s; ROCM\_OCTAVE 41.9 ms, 5.31 s, 128.11 tok/s. Strix Halo: ROCM\_ATTN 181.6 ms, 45.56 s, 22.28 tok/s; TRITON\_ATTN 195.1 ms, 49.11 s, 20.71 tok/s; ROCM\_SEGMENTED\_ATTN 174.9 ms, 43.59 s, 23.22 tok/s; ROCM\_AITER\_UNIFIED\_ATTN 178.5 ms, 44.58 s, 22.72 tok/s; ROCM\_RDNA\_ATTN 182.0 ms, 45.53 s, 22.27 tok/s.

**Figure 5:** TPOT, TTFT and output throughput at concurrency 1, 2, 4 and 8. Use the buttons to switch between 32,768-token and 2,048-token prompts. Each row is one machine, and each panel has its own scale. The Appendix lists every value.

The gap between `ROCM_ATTN` and the other backends depends on the prompt length and the concurrency:

- **`2K` prompts, concurrency 1:** `ROCM_ATTN`'s TPOT is 1.07 to 1.11 times that of the other backends on R9700, and 1.25 to 1.28 times on RX 7900 XTX.
- **`32K` prompts, concurrency 1:** `ROCM_ATTN`'s TPOT is 2.56 to 2.85 times that of the other backends on R9700, and 4.73 to 5.01 times on RX 7900 XTX.
- **`32K` prompts, concurrency 8:** `ROCM_ATTN`'s TPOT is 1.90 to 2.08 times that of the other backends on R9700, and 1.26 to 1.33 times on RX 7900 XTX. At this concurrency, new requests' prefill chunks run in the same steps as the other requests' decode, so TPOT also includes prefill time.

The gap grows with prompt length because each decode step's attention reads the whole history, and `ROCM_ATTN` reads it with two work groups per GPU.

On Strix Halo, at `32K` prompts and concurrency 1:

- **TPOT:** `ROCM_ATTN`'s TPOT is 137.1 ms, 1.33 to 1.67 times that of the other backends (82.1 to 103.0 ms).
- **TTFT:** `ROCM_ATTN` takes 182.9 s. `ROCM_RDNA_ATTN`, `ROCM_SEGMENTED_ATTN` and `ROCM_AITER_UNIFIED_ATTN` take 150.7 to 156.0 s, and `TRITON_ATTN` takes 397.9 s.
- **Why `TRITON_ATTN` is slowest:** in this image, it has tuned prefill and decode settings for R9700 and RX 7900 XTX only, and runs its default settings on Strix Halo. That gives it the longest TTFT and TPOT among the four backends that split.

#### Where the Time Goes: Kernel Traces

Changing the backend changes two things at once: the kernel code (tiles, FP8 handling) and the number of work groups. To separate them, we use one machine and one backend as the worked example:

- **Setup:** 2× R9700 with `ROCM_SEGMENTED_ATTN`, tracing one `32K` request at concurrency 1 with `rocprofv3`.
- **Control:** `ROCM_SEGMENTED_ATTN` with splitting disabled (one piece, the same work-group count as `ROCM_ATTN`).
- **End-to-end numbers:** TPOT and TTFT come from separate runs without the profiler.

| Decode attention per full-attention layer, 2× R9700, `32K` C1 | Work groups | Time per layer (ms) |
| --- | --- | --- |
| 1. `ROCM_ATTN` (unsplit) | 2 | 4.37 |
| 2. `ROCM_SEGMENTED_ATTN`, splitting disabled | 2 | 2.59 |
| 3. `ROCM_SEGMENTED_ATTN`, default split | 64 | 0.099 |
| `TRITON_ATTN` | 64 | 0.070 |
| `ROCM_AITER_UNIFIED_ATTN` | 256 | 0.299 |
| `ROCM_OCTAVE` | 512 | 0.086 |

Row 1 to row 2 isolates the kernel code; row 2 to row 3 isolates splitting:

- **Kernel code:** the layer is 1.69 times as fast (row 1 to row 2).
- **Splitting:** the layer is 26 times as fast again (row 2 to row 3).

Times include the merge kernel and are averages over both GPUs and all 4,080 decode launches (255 steps × 16 layers). Traces on the other machines show the same steps:

- **RX 7900 XTX:** 4.71 → 3.45 → 0.145 ms per layer.
- **Strix Halo:** 5.16 ms unsplit against 0.733 ms split.
- **Other backends that split:** 64 to 512 work groups, and 0.070 to 0.299 ms per layer.

Check that the traced attention time explains the end-to-end difference, for decode and for prefill:

- **Decode:** predicted = 16 layers × (`ROCM_ATTN` layer time − `ROCM_SEGMENTED_ATTN` layer time) = 16 × (4.373 − 0.099) ms = 68.4 ms. Measured = `ROCM_ATTN` TPOT − `ROCM_SEGMENTED_ATTN` TPOT = 108.4 − 38.1 ms = 70.3 ms.
- **Prefill:** predicted = 16 layers × 4 chunks × (94.38 − 28.54) ms = 4.21 s. Measured = `ROCM_ATTN` TTFT − `ROCM_SEGMENTED_ATTN` TTFT = 14.54 − 10.41 s = 4.13 s.

The 16 attention layers account for 68.4 of the 70.3 ms decode gap (97%), and the prefill prediction is within 0.08 s of the measured gap. The same check for the other backends on R9700 and RX 7900 XTX agrees within 0.8 to 1.9 ms in decode and 0.02 to 0.13 s in prefill.

[Figure 6](#visual-fig6-decode-time) shows this check for decode, next to the TPOT of every backend on each machine.

Figure 6

![Figure 6: TPOT at 32,768 tokens, concurrency 1. 2× R9700: ROCM_ATTN 108.4 ms, TRITON_ATTN 38.0, ROCM_SEGMENTED_ATTN 38.1, ROCM_AITER_UNIFIED_ATTN 42.4, ROCM_OCTAVE 38.5. 2× RX 7900 XTX: ROCM_ATTN 93.2 ms, TRITON_ATTN 18.6, ROCM_SEGMENTED_ATTN 19.2, ROCM_AITER_UNIFIED_ATTN 19.7, ROCM_OCTAVE 19.4. Strix Halo: ROCM_ATTN 137.1 ms, TRITON_ATTN 103.0, ROCM_SEGMENTED_ATTN 82.9, ROCM_AITER_UNIFIED_ATTN 85.3, ROCM_RDNA_ATTN 82.1. R9700 kernel steps: 4.37, 2.59 and 0.099 ms per layer; waterfall: ROCM_ATTN TPOT 108.4 ms, minus a traced saving of 68.4 ms (16 x 4.27 ms), predicts 40.0 ms; ROCM_SEGMENTED_ATTN measures 38.1 ms, so the trace explains 68.4 of 70.3 ms (97%).](https://vllm.ai/blog-assets/figures/2026-12-13-radeon-attention/figure-6-decode-time.png)

Figure 6: TPOT at 32,768 tokens, concurrency 1. 2× R9700: ROCM\_ATTN 108.4 ms, TRITON\_ATTN 38.0, ROCM\_SEGMENTED\_ATTN 38.1, ROCM\_AITER\_UNIFIED\_ATTN 42.4, ROCM\_OCTAVE 38.5. 2× RX 7900 XTX: ROCM\_ATTN 93.2 ms, TRITON\_ATTN 18.6, ROCM\_SEGMENTED\_ATTN 19.2, ROCM\_AITER\_UNIFIED\_ATTN 19.7, ROCM\_OCTAVE 19.4. Strix Halo: ROCM\_ATTN 137.1 ms, TRITON\_ATTN 103.0, ROCM\_SEGMENTED\_ATTN 82.9, ROCM\_AITER\_UNIFIED\_ATTN 85.3, ROCM\_RDNA\_ATTN 82.1. R9700 kernel steps: 4.37, 2.59 and 0.099 ms per layer; waterfall: ROCM\_ATTN TPOT 108.4 ms, minus a traced saving of 68.4 ms (16 x 4.27 ms), predicts 40.0 ms; ROCM\_SEGMENTED\_ATTN measures 38.1 ms, so the trace explains 68.4 of 70.3 ms (97%).

**Figure 6:** A: time per output token at `32K`, concurrency 1, for each backend on each machine. B: on 2× R9700, the decode attention kernel time of one full-attention layer in three steps. C: a waterfall from the `ROCM_ATTN` TPOT (108.4 ms) to the `ROCM_SEGMENTED_ATTN` TPOT (38.1 ms). The trace explains 68.4 of the 70.3 ms gap (97%).

[Figure 7](#visual-fig7-attention-time) shows how much of TPOT and TTFT is attention for each of the five backends on R9700.

Figure 7

![Figure 7: Attention kernel time inside TPOT and TTFT on 2× R9700 at 32,768 tokens, concurrency 1. 2× R9700 decode: ROCM_ATTN 70.0 of 108.4 ms (65%), TRITON_ATTN 1.1 of 38.0 (3%), ROCM_SEGMENTED_ATTN 1.6 of 38.1 (4%), ROCM_AITER_UNIFIED_ATTN 4.8 of 42.4 (11%), ROCM_OCTAVE 1.4 of 38.5 (4%); prefill: 6.04 of 14.54 s (42%), 2.18 of 10.78 (20%), 1.83 of 10.41 (18%), 1.14 of 9.74 (12%), 1.02 of 9.64 (11%).](https://vllm.ai/blog-assets/figures/2026-12-13-radeon-attention/figure-7-attention-time.png)

Figure 7: Attention kernel time inside TPOT and TTFT on 2× R9700 at 32,768 tokens, concurrency 1. 2× R9700 decode: ROCM\_ATTN 70.0 of 108.4 ms (65%), TRITON\_ATTN 1.1 of 38.0 (3%), ROCM\_SEGMENTED\_ATTN 1.6 of 38.1 (4%), ROCM\_AITER\_UNIFIED\_ATTN 4.8 of 42.4 (11%), ROCM\_OCTAVE 1.4 of 38.5 (4%); prefill: 6.04 of 14.54 s (42%), 2.18 of 10.78 (20%), 1.83 of 10.41 (18%), 1.14 of 9.74 (12%), 1.02 of 9.64 (11%).

**Figure 7:** How much of TPOT and TTFT is attention on 2× R9700, at `32K`, concurrency 1. Each bar is the measured TPOT (left) or TTFT (right); the colored part is the attention kernel time of the 16 full-attention layers, and the gray part is everything else.

Once the history is split, attention is a small part of each decode step. The same traces show where the rest of the step goes. Each cell gives the time per decode step and its share of GPU busy time, averaged over both GPUs. All-reduce time includes time one GPU waits for the other.

Show how the rows add up

Each row is rounded on its own, so the rows can add up to 0.1 ms more than the total (102.3 against 102.2 ms, and 33.5 against 33.4 ms) and the shares to 98% or 101%.

| Share of GPU time per decode step, 2× R9700, `32K` C1 | `ROCM_ATTN` | `ROCM_SEGMENTED_ATTN` |
| --- | --- | --- |
| Dense matrix multiplies (linear layers, LM head) | 21.9 ms (21%) | 21.9 ms (66%) |
| Full attention (16 layers, including merge) | 70.0 ms (68%) | 1.6 ms (5%) |
| All-reduce between the two GPUs | 3.4 ms (3%) | 2.9 ms (9%) |
| Gated DeltaNet (48 layers) | 1.5 ms (1%) | 1.5 ms (4%) |
| Other (norms, RoPE, activations, KV writes) | 5.5 ms (5%) | 5.6 ms (17%) |
| Total GPU busy | 102.2 ms | 33.4 ms |
| Measured TPOT | 108.4 ms | 38.1 ms |

After splitting, dense matrix multiplies take 66% of GPU busy time and full attention takes 5%, so removing attention entirely would lower GPU busy time per step by only 1.6 ms.

### 6.3 Case Study on 2× R9700: Multi-Turn Conversations and Agent Replay

The two experiments below run on 2× R9700 with the five backends of that machine. They use two other request patterns:

- **Multi-turn conversations:** the history grows each turn (GuideLLM).
- **Agent replay:** a recorded agent workload (`agentperf-local`).

#### Multi-Turn Conversations (GuideLLM)

Each run uses these settings:

- **Each conversation:** eight turns. Every turn adds `2,048` new prompt tokens and generates `512` output tokens, so the history grows each turn.
- **Concurrency:** one conversation at a time (concurrency 1) and eight at a time (concurrency 8).
- **Table columns:** output tokens per second over the whole run, and the mean TPOT.

**Here TPOT follows GuideLLM: the whole turn time, including TTFT, divided by the 512 output tokens.** This differs from the TPOT of the random-prompt runs, which starts after the first token.

Show why throughput and TPOT agree

Each conversation sends its next turn as soon as the last one ends, so one or eight turns are always running, and output tokens per second is within 0.2% of concurrency × 1000 / TPOT on every row.

| Backend, 2× R9700 (gfx1201) | Concurrency 1 | | Concurrency 8 | |
| --- | --- | --- | --- | --- |
| Output throughput (tok/s) | TPOT (ms) | Output throughput (tok/s) | TPOT (ms) |
| `ROCM_ATTN` | 16.8 | 59.6 | 98.1 | 81.5 |
| `TRITON_ATTN` | 25.2 | 39.7 | 133.6 | 59.8 |
| `ROCM_SEGMENTED_ATTN` | 25.2 | 39.7 | 132.0 | 60.6 |
| `ROCM_AITER_UNIFIED_ATTN` | 24.4 | 41.0 | 123.8 | 64.5 |
| `ROCM_OCTAVE` | 24.8 | 40.3 | 126.4 | 63.1 |

- **Concurrency 1:** `ROCM_ATTN` produces 16.8 tok/s, and the four backends that split the history produce 24.4 to 25.2 tok/s.
- **Concurrency 8:** `ROCM_ATTN` produces 98.1 tok/s, and the four splitting backends produce 123.8 to 133.6 tok/s.

#### Agent Replay

We replay the same recorded agent workload against each of the five backends on R9700:

- **Tool:** `agentperf-local` 0.3.4.
- **Workload:** 168 turns from eight tasks: three coding tasks from Django and Sphinx issues, and five others, such as meeting notes and Kubernetes debugging.
- **Prompts and outputs:** prompts average 14,878 tokens, and each turn generates exactly the recorded number of output tokens (30,883 in total).
- **Run:** turns run one at a time, and tool calls are not executed.
- **Caching:** prefix caching is on, and each run uses its own cache namespace, so no run reuses another run's cached prompts.

| Backend | Total time (min) | Output tok/s | Median time per turn (s) | Median TTFT (ms) |
| --- | --- | --- | --- | --- |
| `ROCM_ATTN` | 48.2 | 10.7 | 5.16 | 649 |
| `TRITON_ATTN` | 21.7 | 23.8 | 3.59 | 514 |
| `ROCM_SEGMENTED_ATTN` | 21.8 | 23.6 | 3.69 | 522 |
| `ROCM_AITER_UNIFIED_ATTN` | 23.1 | 22.3 | 3.71 | 484 |
| `ROCM_OCTAVE` | 22.2 | 23.2 | 3.68 | 781 |

- **Total time:** `ROCM_ATTN` takes 48.2 minutes, 2.1 to 2.2 times as long as the four other backends (21.7 to 23.1 minutes).
- **Median TTFT:** from 484 ms with `ROCM_AITER_UNIFIED_ATTN` to 781 ms with `ROCM_OCTAVE`.

### 6.4 Octave Capacity at Equal KV Memory

On each machine we give `octave_k3v4` and the reference format the same KV memory budget:

- **Budget:** `--kv-cache-memory-bytes 8589934592` (8 GiB per GPU).
- **Formats:** `octave_k3v4` against the reference format (FP8 on R9700, 16-bit on RX 7900 XTX).
- **Case:** `32K`, concurrency 1.
- **Backends:** `ROCM_SEGMENTED_ATTN` for the reference format and `ROCM_OCTAVE` for `octave_k3v4`.

| Machine | KV budget per GPU | Reference: KV tokens | `octave_k3v4`: KV tokens | Requests of 65,536 tokens that fit, reference → `octave_k3v4` |
| --- | --- | --- | --- | --- |
| 2× R9700 | 8 GiB | 486,422 (FP8) | 903,850 | 7.42 → 13.79 |
| 2× RX 7900 XTX | 8 GiB | 251,597 (16-bit) | 903,850 | 3.84 → 13.79 |

The token counts and request counts come from the vLLM startup log. In the same memory:

- **R9700:** `octave_k3v4` holds 1.86 times as many tokens as FP8.
- **RX 7900 XTX:** `octave_k3v4` holds 3.59 times as many tokens as the 16-bit cache.

These ratios are below the ratios of bytes per token (512 / 248 = 2.06 and 1,024 / 248 = 4.13) for two reasons:

- **Fixed-size state:** each request also holds a fixed-size state for the model's layers other than full attention, and this state stays the same size with Octave.
- **Whole requests and pages:** vLLM counts capacity in whole 65,536-token requests, and each request takes whole KV pages (3,264 tokens per page with `octave_k3v4`, so 21 pages for 65,536 tokens).

Speed is close at `32K`, concurrency 1, with this budget. The TPOT difference is 0.8 ms on R9700 and 0.2 ms on RX 7900 XTX:

- **R9700:** TPOT 38.9 ms with `octave_k3v4` against 38.1 ms with FP8, and TTFT 9.6 s against 10.4 s.
- **RX 7900 XTX:** TPOT 19.4 ms with `octave_k3v4` against 19.2 ms with the 16-bit cache, and TTFT 19.2 s against 19.0 s.

---

## 7. Summary and How to Run It

**Split the history:** decode with one request is limited by too few work groups, and splitting fixes it.

- **Cause:** `ROCM_ATTN` launches 2 work groups per GPU on R9700, so at most 4 of its 64 CUs work. The backends that split launch 64 to 512 work groups there.
- **Attention:** per layer at `32K`, concurrency 1, decode attention on R9700 takes 4.37 ms with `ROCM_ATTN` and 0.070 to 0.299 ms with `TRITON_ATTN`, `ROCM_SEGMENTED_ATTN`, `ROCM_AITER_UNIFIED_ATTN` and `ROCM_OCTAVE`.
- **TPOT:** 38.0 to 42.4 ms against 108.4 ms with `ROCM_ATTN` on R9700, and 18.6 to 19.7 against 93.2 ms on RX 7900 XTX, for the same four backends. On Strix Halo, 82.1 to 103.0 against 137.1 ms, for `TRITON_ATTN`, `ROCM_SEGMENTED_ATTN`, `ROCM_AITER_UNIFIED_ATTN` and `ROCM_RDNA_ATTN`.
- **Check:** on R9700, the traced attention time accounts for 68.4 of the 70.3 ms gap.

**Share KV loads:** in the experiment with the `ROCM_SEGMENTED_ATTN` prefill kernel, loading each KV head once for its six query heads saves 1 to 10% of the prefill kernel time with 8,192-token chunks. With 16-token chunks, the kernel without sharing takes 1.37 to 3.14 times as long.

**Compress the KV cache:** with 8 GiB of KV memory per GPU, `ROCM_OCTAVE` with `octave_k3v4` holds 1.86 times as many tokens as FP8 on R9700 and 3.59 times as many as the 16-bit cache on RX 7900 XTX. At `32K` and concurrency 1, its TPOT is within 0.8 ms of the reference format.

Among the backends that split, TPOT at `32K` and concurrency 1 spans 4.4 ms on R9700, 1.1 ms on RX 7900 XTX and 20.9 ms on Strix Halo.

No single backend leads in every case: on each machine, the backend with the lowest TPOT, the shortest TTFT or the highest throughput changes with prompt length and concurrency. Before a deployment, measure the candidate backends with your own prompt lengths, concurrency and hardware.

### Copy-Paste `vllm serve` Commands

```
# Image: vllm/vllm-openai-rocm@sha256:46ec9cdee83e7dc01e7557d38f3e1923e149c93bd968446f8d3abf0c1de002c1

# 2x Radeon AI PRO R9700 (gfx1201): FP8 model, FP8 KV cache.
# The default backend is TRITON_ATTN; to compare, add
# --attention-backend ROCM_SEGMENTED_ATTN or ROCM_AITER_UNIFIED_ATTN.
NCCL_PROTO=Simple vllm serve Qwen/Qwen3.8-27B-FP8 \
  --tensor-parallel-size 2 --kv-cache-dtype fp8 \
  --max-model-len 65536 --max-num-seqs 8 --max-num-batched-tokens 8192 \
  --kernel-config.enable_rocm_segmented_attn_autotune=False

# 2x Radeon RX 7900 XTX (gfx1100): W4A16 model, 16-bit KV cache.
# The default backend is TRITON_ATTN; the same alternatives apply.
HSA_ENABLE_IPC_MODE_LEGACY=0 NCCL_P2P_DISABLE=0 \
vllm serve dbirks/Qwen3.8-27B-W4A16-AutoRound \
  --tensor-parallel-size 2 \
  --max-model-len 65536 --max-num-seqs 8 --max-num-batched-tokens 8192 \
  --kernel-config.enable_rocm_segmented_attn_autotune=False

# Ryzen AI Max+ 395 Strix Halo (gfx1151): W4A16 model, 16-bit KV cache.
# The default backend is ROCM_ATTN; this selects ROCM_RDNA_ATTN
# (ROCM_SEGMENTED_ATTN and ROCM_AITER_UNIFIED_ATTN also work).
vllm serve dbirks/Qwen3.8-27B-W4A16-AutoRound \
  --gpu-memory-utilization 0.8 \
  --max-model-len 65536 --max-num-seqs 8 --max-num-batched-tokens 8192 \
  --attention-backend ROCM_RDNA_ATTN \
  --kernel-config.enable_rocm_segmented_attn_autotune=False

# Octave KV cache on R9700 or RX 7900 XTX: add (on R9700, in place of
# --kv-cache-dtype fp8)
#   --kv-cache-dtype octave_k3v4 --attention-backend ROCM_OCTAVE

# Measure 32K concurrency-1 TPOT with the same protocol as Section 6.
# The servers below add --no-enable-prefix-caching, so every measured
# prompt is prefilled in full. Start the server, then run the benchmark
# from a second shell.

# 2x Radeon AI PRO R9700
NCCL_PROTO=Simple vllm serve Qwen/Qwen3.8-27B-FP8 \
  --tensor-parallel-size 2 --kv-cache-dtype fp8 \
  --max-model-len 65536 --max-num-seqs 8 --max-num-batched-tokens 8192 \
  --kernel-config.enable_rocm_segmented_attn_autotune=False \
  --no-enable-prefix-caching
vllm bench serve --model Qwen/Qwen3.8-27B-FP8 --dataset-name random \
  --random-input-len 32768 --random-output-len 256 --random-range-ratio 0 \
  --seed 20260715 --temperature 0 --ignore-eos \
  --num-warmups 4 --num-prompts 32 --max-concurrency 1

# 2x Radeon RX 7900 XTX
HSA_ENABLE_IPC_MODE_LEGACY=0 NCCL_P2P_DISABLE=0 \
vllm serve dbirks/Qwen3.8-27B-W4A16-AutoRound \
  --tensor-parallel-size 2 \
  --max-model-len 65536 --max-num-seqs 8 --max-num-batched-tokens 8192 \
  --kernel-config.enable_rocm_segmented_attn_autotune=False \
  --no-enable-prefix-caching
vllm bench serve --model dbirks/Qwen3.8-27B-W4A16-AutoRound --dataset-name random \
  --random-input-len 32768 --random-output-len 256 --random-range-ratio 0 \
  --seed 20260715 --temperature 0 --ignore-eos \
  --num-warmups 4 --num-prompts 32 --max-concurrency 1

# Ryzen AI Max+ 395 Strix Halo
vllm serve dbirks/Qwen3.8-27B-W4A16-AutoRound \
  --gpu-memory-utilization 0.8 \
  --max-model-len 65536 --max-num-seqs 8 --max-num-batched-tokens 8192 \
  --attention-backend ROCM_RDNA_ATTN \
  --kernel-config.enable_rocm_segmented_attn_autotune=False \
  --no-enable-prefix-caching
vllm bench serve --model dbirks/Qwen3.8-27B-W4A16-AutoRound --dataset-name random \
  --random-input-len 32768 --random-output-len 256 --random-range-ratio 0 \
  --seed 20260715 --temperature 0 --ignore-eos \
  --num-warmups 4 --num-prompts 32 --max-concurrency 1
```

---

## Acknowledgements

- **Special thanks:** [Jun Kang Chow](https://github.com/junkang1991), [Pin Siang Tan](https://github.com/tanpinsiang), [Ye Hur Cheung](https://github.com/vllmellm), [Geramy Loveless](https://github.com/Geramy), Mei Ling Leung, [Hongxia Yang](https://github.com/hongxiayang), [Chuan (Richard) Li](https://github.com/ChuanLi1101), and [Peng Sun](https://github.com/sunway513).
- **GPU hardware:** Thanks to [Nextify](https://www.nextifynow.com/) for providing the AMD Radeon AI PRO R9700 GPU server.
- **Octave KV & Radeon stack:**
  - [Miguel Ángel Hidalgo Mora](https://github.com/JartX) of [Neurothic.io](https://www.linkedin.com/company/neurothic-io/) and [In Cloud Solutions](https://www.linkedin.com/company/incloud-solutions/) for creating Octave KV (PR `#59774`) and co-authoring AMD's ROCm Octave KV blog with [Douglas Lehr](https://github.com/dllehr-amd).
  - [Yutthana Boonpalit](https://github.com/wildwestoat) at [Embedded LLM](https://www.linkedin.com/company/embedded-llm/) for Strix Halo PR `#65696`.
  - [Tun Jian Tan](https://github.com/tjtanaa) & [Jeff Aw](https://github.com/big-yellow-duck) at [Embedded LLM](https://www.linkedin.com/company/embedded-llm/) for landing & maintaining the Radeon Octave stack and RDNA 4 support.
- **Other AMD ROCm (`TheRock`, `AITER`, `FlyDSL`, `rocm-libraries`), vLLM, and Radeon contributors:** [Robert Esclapez](https://github.com/roberteg16), [Jipeng Li](https://github.com/lijipeng787), [nemanjaudovic](https://github.com/nemanjaudovic), [Zohaib Moti](https://github.com/zohaibm-amd), [Micah Williamson](https://github.com/micah-wil), [Matthias Gehre](https://github.com/mgehre-amd), [Andreas Karatzas](https://github.com/AndreasKaratzas), and [James E T Smith](https://github.com/jamesETsmith).
- **Open models & quantization:** Qwen and [David Birks](https://github.com/dbirks).

---

## Appendix: How We Measured

Show machines, setup and full results

| Machine | GPU & memory | Host CPU / RAM | OS & kernel |
| --- | --- | --- | --- |
| **2× R9700** | 2× Radeon AI PRO R9700 (gfx1201, 32 GB, 64 CUs each) | Xeon w7-3565X, 251.3 GiB | Fedora 45, Linux `7.3.6` |
| **2× RX 7900 XTX** | 2× Radeon RX 7900 XTX (gfx1100, 24 GB, 96 CUs each) | Ryzen 7 9700X, 61.4 GiB | Ubuntu 26.04.1, Linux `7.0.0` |
| **Strix Halo** | Radeon 8060S (gfx1151, 40 CUs, unified memory) | Ryzen AI Max+ 395, 124.9 GiB | Fedora 44, Linux `7.2.13` |

- **Image & versions:** `vllm/vllm-openai-rocm:nightly`, index digest `sha256:46ec9cdee83e7dc01e7557d38f3e1923e149c93bd968446f8d3abf0c1de002c1` (amd64 manifest `sha256:b95fb88d…`); vLLM `0.35.0rc1.dev342+gc0e35334b`; PyTorch `2.14.0+rocm10.1.0`, HIP `7.16.26385`, Triton `3.8.0+git669b31ac`, amd-aiter `0.1.30.post2`. All main server benchmarks, per-backend traces, code references, and line numbers refer to this image unchanged across all three machines (the hardware and setup measurements cited as [[12](#src-12)] use an earlier image, `vLLM 0.35.0rc1.dev208+g9bf392079`). Strix Halo support for `ROCM_OCTAVE` ([PR #65696](https://github.com/vllm-project/vllm/pull/65696)) was merged after commit `c0e35334`, so `ROCM_OCTAVE` results here cover R9700 and RX 7900 XTX; readers with a Strix Halo can try `ROCM_OCTAVE` with a newer image. Later versions may behave differently [[2](#src-2)][[3](#src-3)].
- **Models:** `Qwen/Qwen3.8-27B-FP8` @ `c3a462cc`; `dbirks/Qwen3.8-27B-W4A16-AutoRound` @ `1f05c441` (compressed-tensors, group size 128, symmetric).
- **Server flags:** all machines: `--max-model-len 65536 --max-num-seqs 8 --max-num-batched-tokens 8192 --load-format safetensors --kernel-config.enable_rocm_segmented_attn_autotune=False` (the last flag repeats the default), with a pinned model revision. R9700: `--tensor-parallel-size 2 --gpu-memory-utilization 0.92 --kv-cache-dtype fp8`. RX 7900 XTX: `--tensor-parallel-size 2 --gpu-memory-utilization 0.9`, 16-bit KV cache. Strix Halo: `--tensor-parallel-size 1 --gpu-memory-utilization 0.8`, 16-bit KV cache. Prefix caching is off for random prompts, traces and capacity runs, and on for GuideLLM and the agent replay. GuideLLM and agent-replay servers also pass `--enable-auto-tool-choice --tool-call-parser qwen3_xml --reasoning-parser qwen3 --mm-encoder-tp-mode data`. Capacity runs add `--kv-cache-memory-bytes 8589934592`.
- **Random prompts:** 4 warmups and 32 measured requests per case, one run, `256` output tokens, temperature 0, `--ignore-eos`. Warmups and health probes are excluded. Values are single-run results. Seed `20260715`.
- **GuideLLM:** `0.7.3`, seed `20260715`, eight turns, `2,048` new prompt tokens and `512` output tokens per turn, concurrency 1 and 8.
- **Agent replay:** `agentperf-local` 0.3.4, suite `agentperf-local-attached` (digest `sha256:7d9b1dae…`), 168 turns from eight tasks, one at a time, 65,536-token context, temperature 0.7, top-p 0.8, top-k 20, exact recorded output lengths, tool calls not executed, prefix caching on with a separate cache namespace per run, R9700 only.
- **Backend check:** a backend's results are included only if it runs its own kernels on that machine, and every backend and machine pair in this post passes. In every run, the server selected the requested backend. On Strix Halo, `ROCM_RDNA_ATTN` handled every prefill and decode call with its own kernels, with 784-token KV pages. `ROCM_OCTAVE` ran its native kernels on R9700 and RX 7900 XTX.
- **Kernel tracing:** `rocprofv3 --kernel-trace` on post-warmup `32K` concurrency-1 runs; end-to-end numbers come from separate runs without the profiler.
- **Sharing isolation:** direct calls to the `ROCM_SEGMENTED_ATTN` kernel, packed (`G = 6`) against unpacked (`G = 1`), same tile settings for both, five warmup runs and the median of ten GPU-event timings, outputs checked to match; run inside the main image on an idle GPU. Hardware cache counters were not usable for this check: with the earlier setup image, `rocprofv3 --pmc` with `FETCH_SIZE` aborted on gfx1100 [[12](#src-12)], so the check relies on timing.
- **Memory bandwidth probe:** 512 MiB FP32 HIP read and copy test, larger than the Infinity Cache; measured once per machine, independent of the vLLM image [[12](#src-12)].
- **Startup probe:** after each server start on the two-GPU machines, five requests at 2K concurrency 1; the server is restarted if TPOT is about 20 ms above the backend's first probe. On a virtualized R9700 host used for earlier runs, some boots added about 35 ms per step because small kernels took at least about 19.7 µs each [[12](#src-12)]. Probes are excluded from results. No server in this post needed a restart after its startup probe.
- **Segmented autotune:** off in all runs. Off is the default in both images used here (`vllm 0.35.0rc1.dev342+gc0e35334b` for the results and `dev208+g9bf392079` for the setup measurements). On RX 7900 XTX with the setup image, turning it on raised startup from 97 to 589 s (+492 s) and left steady-state 32K TPOT unchanged (19.18 → 19.12 ms, off → on) [[12](#src-12)].
- **Full random-prompt matrix:** the tables below list every case on each machine: five backends, two prompt lengths (2K and 32K) and four concurrencies (1, 2, 4 and 8). Each cell gives TPOT (ms) / TTFT (s) / output throughput (tok/s). Strix Halo runs `ROCM_RDNA_ATTN` in place of `ROCM_OCTAVE`.

**2× R9700 (gfx1201)**

| Backend | Prompt | Concurrency 1 | Concurrency 2 | Concurrency 4 | Concurrency 8 |
| --- | --- | --- | --- | --- | --- |
| `ROCM_ATTN` | 2K | 40.7 / 0.54 / 23.4 | 44.2 / 0.85 / 42.2 | 47.1 / 1.79 / 74.1 | 53.1 / 2.84 / 124.9 |
| 32K | 108.4 / 14.54 / 6.1 | 141.3 / 22.96 / 8.7 | 264.3 / 34.46 / 10.0 | 513.3 / 47.59 / 11.4 |
| `TRITON_ATTN` | 2K | 37.1 / 0.54 / 25.6 | 40.7 / 0.85 / 45.6 | 43.4 / 1.79 / 79.6 | 49.7 / 2.83 / 131.8 |
| 32K | 38.0 / 10.78 / 12.5 | 62.3 / 16.11 / 16.0 | 125.4 / 22.20 / 18.9 | 269.9 / 29.25 / 20.8 |
| `ROCM_SEGMENTED_ATTN` | 2K | 36.7 / 0.54 / 25.9 | 40.0 / 0.85 / 46.3 | 44.1 / 1.50 / 80.4 | 49.3 / 2.82 / 132.8 |
| 32K | 38.1 / 10.41 / 12.7 | 61.8 / 15.58 / 16.3 | 124.3 / 21.53 / 19.2 | 265.3 / 28.29 / 21.3 |
| `ROCM_AITER_UNIFIED_ATTN` | 2K | 37.9 / 0.54 / 25.1 | 41.7 / 0.85 / 44.5 | 44.7 / 1.78 / 77.7 | 51.2 / 2.74 / 129.6 |
| 32K | 42.4 / 9.74 / 12.4 | 66.2 / 14.56 / 16.3 | 129.6 / 19.42 / 19.5 | 269.9 / 25.00 / 21.8 |
| `ROCM_OCTAVE` | 2K | 37.9 / 0.54 / 25.1 | 40.9 / 0.85 / 45.3 | 43.8 / 1.79 / 79.1 | 49.9 / 2.83 / 131.6 |
| 32K | 38.5 / 9.64 / 13.2 | 60.2 / 14.39 / 17.2 | 117.7 / 19.81 / 20.5 | 246.5 / 26.19 / 23.0 |

**2× RX 7900 XTX (gfx1100)**

| Backend | Prompt | Concurrency 1 | Concurrency 2 | Concurrency 4 | Concurrency 8 |
| --- | --- | --- | --- | --- | --- |
| `ROCM_ATTN` | 2K | 21.7 / 1.03 / 39.0 | 26.2 / 1.58 / 61.9 | 29.1 / 3.36 / 95.0 | 45.9 / 5.40 / 119.7 |
| 32K | 93.2 / 20.98 / 5.7 | 165.1 / 25.16 / 7.6 | 308.0 / 37.08 / 8.9 | 560.1 / 72.17 / 9.3 |
| `TRITON_ATTN` | 2K | 17.0 / 1.02 / 47.8 | 21.4 / 1.57 / 72.8 | 24.6 / 3.34 / 106.4 | 41.5 / 5.37 / 128.4 |
| 32K | 18.6 / 19.43 / 10.6 | 60.5 / 29.15 / 11.5 | 181.5 / 38.57 / 12.1 | 422.4 / 58.13 / 12.2 |
| `ROCM_SEGMENTED_ATTN` | 2K | 17.0 / 1.02 / 47.7 | 21.7 / 1.57 / 72.1 | 24.7 / 3.34 / 106.3 | 41.6 / 5.38 / 128.1 |
| 32K | 19.2 / 18.97 / 10.7 | 61.3 / 28.54 / 11.6 | 196.7 / 38.58 / 11.5 | 421.6 / 58.07 / 12.2 |
| `ROCM_AITER_UNIFIED_ATTN` | 2K | 17.4 / 1.02 / 47.0 | 22.2 / 1.57 / 70.8 | 25.4 / 3.33 / 104.3 | 42.6 / 5.27 / 127.0 |
| 32K | 19.7 / 20.18 / 10.2 | 63.4 / 30.25 / 11.0 | 188.1 / 40.35 / 11.6 | 438.6 / 60.30 / 11.8 |
| `ROCM_OCTAVE` | 2K | 17.4 / 1.03 / 46.7 | 22.0 / 1.58 / 71.2 | 26.9 / 2.85 / 105.3 | 41.9 / 5.31 / 128.1 |
| 32K | 19.4 / 19.12 / 10.6 | 61.2 / 28.58 / 11.6 | 179.6 / 37.67 / 12.3 | 443.1 / 49.26 / 12.6 |

**Strix Halo (gfx1151)**

| Backend | Prompt | Concurrency 1 | Concurrency 2 | Concurrency 4 | Concurrency 8 |
| --- | --- | --- | --- | --- | --- |
| `ROCM_ATTN` | 2K | 77.8 / 5.03 / 10.3 | 89.1 / 7.76 / 16.8 | 110.7 / 25.32 / 19.1 | 181.6 / 45.56 / 22.3 |
| 32K | 137.1 / 182.86 / 1.18 | 665.0 / 254.14 / 1.21 | 1,917.8 / 317.64 / 1.27 | 4,624.9 / 484.25 / 1.23 |
| `TRITON_ATTN` | 2K | 75.6 / 5.42 / 10.4 | 90.7 / 8.35 / 16.3 | 116.3 / 27.29 / 18.0 | 195.1 / 49.11 / 20.7 |
| 32K | 103.0 / 397.90 / 0.60 | 989.6 / 576.51 / 0.62 | 3,860.3 / 649.42 / 0.63 | 8,932.1 / 942.52 / 0.64 |
| `ROCM_SEGMENTED_ATTN` | 2K | 74.1 / 4.57 / 10.9 | 85.6 / 7.07 / 17.7 | 107.4 / 24.16 / 19.9 | 174.9 / 43.59 / 23.2 |
| 32K | 82.9 / 154.40 / 1.46 | 413.5 / 240.45 / 1.48 | 1,510.3 / 288.57 / 1.52 | 3,622.9 / 406.96 / 1.54 |
| `ROCM_AITER_UNIFIED_ATTN` | 2K | 75.0 / 4.63 / 10.8 | 87.4 / 7.14 / 17.4 | 109.9 / 24.68 / 19.4 | 178.5 / 44.58 / 22.7 |
| 32K | 85.3 / 156.04 / 1.44 | 411.5 / 230.93 / 1.52 | 1,492.1 / 272.86 / 1.57 | 3,547.8 / 384.99 / 1.59 |
| `ROCM_RDNA_ATTN` | 2K | 73.7 / 4.55 / 11.0 | 85.8 / 7.50 / 17.4 | 106.6 / 23.71 / 20.1 | 182.0 / 45.53 / 22.3 |
| 32K | 82.1 / 150.71 / 1.49 | 391.9 / 225.09 / 1.58 | 1,408.4 / 267.79 / 1.63 | 3,482.4 / 360.53 / 1.64 |

---

## Sources

Show all 13 sources

1. **ROCm Blog (2026-12-04):** [*Octave KV: A Native 3-bit KV Cache for AMD GPUs in vLLM*](https://rocm.blogs.amd.com/software-tools-optimization/octave-kv/README.html).
2. **Upstream `vllm-project/vllm`** @ `c0e35334`: `vllm/platforms/rocm.py`, `vllm/config/cache.py`, `vllm/v1/attention/ops/segmented_attention.py`, `segmented_attention_config.py`, `rocm_segmented_attn.py`, `rocm_rdna_attn.py`, `csrc/rocm/rdna_decode_attn.cu`, `csrc/rocm/rdna_prefill_attn.cu`, `vllm/v1/attention/ops/rocm_octave.py`, `csrc/attention/octave_format.cuh`, `octave_prefill_rdna3.cu`, `octave_rdna4/prefill.hip`, `octave_rdna4/prefix.hip`.
3. **Upstream `ROCm/aiter`** @ `0.1.30.post2`: `aiter/ops/triton/attention/unified_attention.py`, `unified_attention_utils.py`, `configs/aiter/gfx1201/DEFAULT.json`.
4. **[vLLM PR #60418](https://github.com/vllm-project/vllm/pull/60418) (`@nemanjaudovic`, merged `2026-11-03`):** Tuned `TRITON_ATTN` configs; `TRITON_ATTN` ahead of `ROCM_ATTN` on gfx1100 and gfx1201.
5. **[vLLM PR #69521](https://github.com/vllm-project/vllm/pull/69521) (`@lijipeng787`, merged `2026-12-03`):** gfx115x 16-token tiles for wide heads in `kernel_paged_attention_2d`.
6. **[vLLM PR #67445](https://github.com/vllm-project/vllm/pull/67445) (`@roberteg16`):** `ROCM_RDNA_ATTN` on `gfx1150..gfx1153` and default priority on gfx115x. Open as of 2026-12-08.
7. **[vLLM PR #59132](https://github.com/vllm-project/vllm/pull/59132) (`@big-yellow-duck`, merged `2026-10-06`):** `ROCM_SEGMENTED_ATTN` for RDNA 3, RDNA 3.5 and RDNA 4. Split and merge code: `vllm/v1/attention/ops/segmented_attention.py`, lines 374–398 and 429–436.
8. **[vLLM PR #63383](https://github.com/vllm-project/vllm/pull/63383) (`@roberteg16`, merged `2026-11-11`):** `ROCM_RDNA_ATTN` single-launch decode attention for gfx1151 (with [PR #67344](https://github.com/vllm-project/vllm/pull/67344), `@zohaibm-amd`, 16-token KV blocks).
9. **[vLLM PR #59774](https://github.com/vllm-project/vllm/pull/59774) (`@JartX`, merged `2026-10-26`):** Native 3-bit `ROCM_OCTAVE` KV cache (RDNA 3, gfx1100).
10. **[vLLM PR #67844](https://github.com/vllm-project/vllm/pull/67844) (`@big-yellow-duck`, merged `2026-11-29`) & [PR #70859](https://github.com/vllm-project/vllm/pull/70859) (`@micah-wil`, merged `2026-11-30`):** Native `ROCM_OCTAVE` on RDNA 4 and a build fix.
11. **[vLLM PR #65696](https://github.com/vllm-project/vllm/pull/65696) (`@wildwestoat`, merged `2026-12-06`):** Native `ROCM_OCTAVE` on Strix Halo (gfx1151); merged after the image used in this post.
12. **Hardware and setup measurements (`vllm 0.35.0rc1.dev208+g9bf392079`, `sha256:bb3c4f05…`, 2026-12-06/07):** memory bandwidth probes on all three machines, segmented autotune startup timing, the `rocprofv3 --pmc` counter check, and the R9700 slow-boot analysis. Different image from the main results; used here only for methods, hardware bandwidth and setup choices.
13. **AMD HIP documentation:** [*CU mode vs WGP mode*](https://rocm.docs.amd.com/projects/HIP/en/develop/how-to/hip_rtc.html#cu-mode-vs-wgp-mode). On RDNA GPUs, a work group runs on one CU (CU mode) or on a pair of CUs (WGP mode).

*AMD, the AMD Arrow logo, Radeon, RDNA, Ryzen, ROCm, Infinity Cache, and combinations thereof are trademarks of Advanced Micro Devices, Inc. Other product names used in this publication are for identification purposes only and may be trademarks of their respective companies.*
