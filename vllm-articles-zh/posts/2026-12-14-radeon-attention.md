---
title: "切分、共享、压缩：vLLM 注意力后端如何在 AMD Radeon 上读取 KV 缓存"
title_en: "Split, Share, Compress: How vLLM Attention Backends Read the KV Cache on AMD Radeon"
date: 2026-12-14
source: https://vllm.ai/blog/2026-12-14-radeon-attention
crawled: 2026-12-22
translated: 2026-12-23
---

# 切分、共享、压缩：vLLM 注意力后端如何在 AMD Radeon 上读取 KV 缓存

> 原文：[Split, Share, Compress: How vLLM Attention Backends Read the KV Cache on AMD Radeon](https://vllm.ai/blog/2026-12-14-radeon-attention) · vLLM 博客

作者：AMD 与 Embedded LLM

[#performance](https://vllm.ai/blog/tags/performance)[#rocm](https://vllm.ai/blog/tags/rocm)[#amd](https://vllm.ai/blog/tags/amd)[#radeon](https://vllm.ai/blog/tags/radeon)[#attention](https://vllm.ai/blog/tags/attention)

本文包含以下章节：

- [1. 先数清并行度：一个请求能拿到多少个 work group？](#1-先数清并行度一个请求能拿到多少个-work-group)
- [2. 把历史切分给多个 work group：R9700 上 32K TPOT 从 108.4 降至 38.0 到 42.4 ms](#2-把历史切分给多个-work-groupr9700-上-32k-tpot-从-1084-降至-380-到-424-ms)
- [3. 跨查询头共享 KV 读取：8K 分块下 1.01 到 1.11×，16 token 下 1.37 到 3.14×](#3-跨查询头共享-kv-读取8k-分块下-101-到-11116-token-下-137-到-314)
- [4. 用 Octave 压缩 KV 缓存：同等显存容纳 1.86 到 3.59 倍 KV token](#4-用-octave-压缩-kv-缓存同等显存容纳-186-到-359-倍-kv-token)
- [5. 六个后端一览](#5-六个后端一览)
- [6. 实验](#6-实验)
- [7. 总结与如何运行](#7-总结与如何运行)
- [致谢](#致谢)
- [附录：我们的测量方法](#附录我们的测量方法)
- [来源](#来源)

假设你在两块 32 GB 的 AMD Radeon™ AI PRO R9700 GPU 上服务 `Qwen3.8-27B-FP8`。短提示词立刻就能返回。然后某个编码 agent 的对话历史达到 **32,768 token**，用 `ROCM_ATTN` 时每个新 token 要花 **108.4 ms**。显存和带宽都很充裕；是注意力内核让 GPU 一次能做的工作太少。

这篇文章讲解面向 AMD Radeon™ Graphics 的 vLLM 注意力后端更快读取 KV 缓存的三种方式：

1. **切分（Split）**：把每个请求的历史切分给多个 work group，再合并部分结果。
2. **共享（Share）**：让每份 KV 读取被所有用到它的查询头共享。
3. **压缩（Compress）**：用 Octave 压缩 KV 缓存，让每个 token 的 key 和 value 占更少字节。

本文比较六个 vLLM 注意力后端：`ROCM_ATTN`、`TRITON_ATTN`、`ROCM_SEGMENTED_ATTN`、`ROCM_AITER_UNIFIED_ATTN`、`ROCM_OCTAVE` 和 `ROCM_RDNA_ATTN`。

我们在三代 AMD Radeon™ Graphics 上测量这些注意力后端：

- AMD Radeon™ AI PRO R9700（RDNA™ 4 架构，gfx1201），两块 GPU
- AMD Radeon™ RX 7900 XTX（RDNA™ 3 架构，gfx1100），两块 GPU
- AMD Ryzen™ AI Max+ 395 中的 AMD Radeon™ 8060S Graphics，又称 Strix Halo（RDNA™ 3.5 架构，gfx1151），一块 GPU

**TL;DR：**

- **该运行什么：**
  - 在 **R9700** 和 **RX 7900 XTX** 上保持默认的 `TRITON_ATTN`。切分解码内核已经把 `32K` 单请求解码从 **108.4 → 38.0 ms**（`2.85×`）和 **93.2 → 18.6 ms**（`5.01×`）降下来（相对不切分的 `ROCM_ATTN`）。
  - 在 **Strix Halo** 上，请关掉默认的不切分 `ROCM_ATTN`（137.1 ms / 182.9 s TTFT）：`ROCM_RDNA_ATTN`、`ROCM_SEGMENTED_ATTN` 和 `ROCM_AITER_UNIFIED_ATTN` 只要 82.1–85.3 ms / 150.7–156.0 s，而在这块 GPU 上运行未调优设置的 `TRITON_ATTN` 为 103.0 ms / 397.9 s。
  - 只有在 KV 显存不够时才加上 `ROCM_OCTAVE`（`octave_k3v4`）：压缩后的缓存在单请求速度相近的前提下能容纳 **1.86×–3.59×** 的 token，代价是有损的 3/4-bit 压缩。
- **继续读下去你会学到：**
  - 为什么**切分**贡献了解码收益的 **97%**，使注意力只占 R9700 token 时间的 3–11%。
  - 为什么**共享** KV 读取的收益从 8K 预填充分块的 **1.01–1.11×** 增长到 16-token 分块的 **1.37–3.14×**。
  - vLLM 的六个 Radeon 后端各自如何切分历史、共享 KV 读取和存储 KV 缓存。

**免责声明：**本文中的每个示例、数字和图表都使用同一个模型 `Qwen3.8-27B`，在 R9700 上为 FP8，在 RX 7900 XTX 和 Strix Halo 上为 W4A16。work group 数量、切分尺寸和加速比取决于模型、提示词长度和 GPU，其他模型可能表现不同。[第 6.1 节](#61-实验设置)列出了机器和配置。

---

## 1. 先数清并行度：一个请求能拿到多少个 work group？

想象一家杂货店有 **64 名收银员**，两人一组工作，而一位购物者推着两辆非常大的购物车。每辆购物车去一组收银员那里，所以最多 **4 名收银员**逐件扫码，至少 **60 名收银员**闲着。多开几条通道没有用。让闲置收银员忙起来的唯一办法，是把购物车拆开分到空着的收银台上。

在 GPU 上，收银员是**计算单元（CU）**，购物车是 **work group**：GPU 调度到 CU 上的独立线程块。一个 work group 最多能用 2 个 CU [[13](#src-13)]，因此只启动少量 work group 的内核会让大多数 CU 闲置。两个 work group 最多让 R9700 的 64 个 CU 中的 4 个忙起来。

我们把 `Qwen3.8-27B` 的数字代入。在 **64** 个 transformer 层中，**48** 层使用常数状态的 Gated DeltaNet 递推，**16** 层使用完整的因果分组查询注意力（GQA）。每个全注意力层有 **24** 个查询头和 **4** 个 KV 头，因此每个 KV 头被 `G = 6` 个查询头共享。头维度为 **`D = 256`**。在两块 GPU 间做张量并行（`TP = 2`）时，每块 GPU 在每层拥有 **两个 KV 头**。

解码期间，每个请求每步新增一个 token。如果后端不切分历史，其解码内核会为每个 `(请求, KV 头)` 对创建一个 work group，因此在 R9700 上一个请求在每块 GPU 上产生 `1 × 2 = 2` 个 work group。下表对三台机器套用同一规则：

| 机器 | GPU（架构） | 每 GPU CU 数 | TP | 每 GPU KV 头数 | 并发 1 时不切分的 work group 数 |
| --- | --- | --- | --- | --- | --- |
| 2× Radeon AI PRO R9700 | gfx1201（RDNA 4） | 64 | 2 | 2 | **2** |
| 2× Radeon RX 7900 XTX | gfx1100（RDNA 3） | 96 | 2 | 2 | **2** |
| Ryzen AI Max+ 395（Strix Halo） | gfx1151（RDNA 3.5） | 40 | 1 | 4 | **4** |

即使在 Strix Halo 这个这里的最佳情况下，4 个 work group 也最多只能让 40 个 CU 中的 8 个忙起来。

[图 1](#visual-anim1_cu_starvation) 展示了 R9700 解码一个带 32,768-token 历史的请求。`ROCM_ATTN` 启动 2 个 work group，因此最多 64 个 CU 中的 4 个在工作。`ROCM_SEGMENTED_ATTN` 把每个 KV 头的历史切成 32 片（[第 2 节](#2-把历史切分给多个-work-groupr9700-上-32k-tpot-从-1084-降至-380-到-424-ms)解释具体做法）并启动 64 个 work group，让全部 64 个 CU 都忙起来。按层测量，时间从 4.37 ms 降到 0.099 ms。

图 1

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/radeon-attention/anim1-cu-starvation.html)

![图 1：64-CU 的 R9700 处理 32,768 token、一个请求：不切分的 ROCM_ATTN 用 2 个 work group（每层 4.37 ms）对阵每个 KV 头 32 片、64 个 work group 的 ROCM_SEGMENTED_ATTN（0.099 ms）。](https://vllm.ai/blog-assets/figures/2026-12-13-radeon-attention/figure-1-work-groups.png)

图 1：64-CU 的 R9700 处理 32,768 token、一个请求：不切分的 ROCM\_ATTN 用 2 个 work group（每层 4.37 ms）对阵每个 KV 头 32 片、64 个 work group 的 ROCM\_SEGMENTED\_ATTN（0.099 ms）。

**图 1：**在一块 64-CU 的 R9700 GPU 上处理 `32K` 的一个请求，该 GPU 持有模型四个 KV 头中的两个：`ROCM_ATTN` 启动两个 work group（每个 KV 头一个），每个读取全部 32,768 token（每层 4.37 ms）。`ROCM_SEGMENTED_ATTN` 把每个 KV 头的历史切成 32 片、每片 1,024 token，因此启动 2 × 32 = 64 个 work group（含合并共 0.099 ms）。时间来自[第 6 节](#6-实验)的内核 trace；动画本身做了减速以便观察。用并发按钮可以看到片数如何随请求增加而下降。动画中的读取速率标签与 R9700 的理论 640 GB/s 对比；相对于实测的 623.5 GB/s，不切分读取仍只有 1.2%，切分读取为 56%。

### 一个不切分的层有多慢？

为了看清闲置 CU 的代价，我们用 AMD 的分析器 `rocprofv3` 对注意力内核计时，它记录每个 GPU 内核的运行时长（trace 在[第 6 节](#6-实验)描述）。我们在每台机器上都用 `ROCM_ATTN` 作参考，即使它不是默认后端，因为它在该模型上不切分历史（接下来几个小节解释原因）。

每块 GPU 只有 2 个 work group 时，不切分的 `ROCM_ATTN` 内核只用到 R9700 实测内存带宽的 **1.2%**。这是 R9700 在 `32K`、解码、并发 1 下的算术：

- **读取的数据：**一个 KV 头的 key 和 value 在 FP8 下占 `32,768 × 256 × 2 × 1 B = 16.8 MB`。每块 R9700 GPU 持有两个 KV 头，因此每块 GPU 在每个全注意力层、每个解码步读取 **33.55 MB**。
- **时间：**`ROCM_ATTN` 内核每层花 **4.37 ms**，等效读取速率为 **7.7 GB/s**。
- **GPU 的能力：**规格值（由内存时钟和总线位宽推得的理论峰值）为 640 GB/s。一个 512 MiB 的持续读取探测（大于片上 AMD Infinity Cache™，独立于 vLLM）测出 GPU 实际能维持的速率：**623.5 GB/s** [[12](#src-12)]。本文中的百分比均使用实测速率。
- **结果：**7.7 ÷ 623.5 = **1.2%**。

下表给出三台机器的相同步骤。在这三台机器上，探测达到规格值的 93.5%–97.4%。R9700 使用 FP8 缓存；RX 7900 XTX 和 Strix Halo 使用 16-bit 缓存。

| 解码 `32K`、并发 1 | R9700 | RX 7900 XTX | Strix Halo |
| --- | --- | --- | --- |
| 每层每解码步的 KV 读取量 | 33.55 MB | 67.1 MB | 134.2 MB |
| `ROCM_ATTN` 每层内核时间 | 4.37 ms | 4.71 ms | 5.16 ms |
| 等效读取速率 | 7.7 GB/s | 14.3 GB/s | 26.0 GB/s |
| 规格值 | 640 GB/s | 960 GB/s | 256 GB/s |
| 实测持续读取 | 623.5 GB/s | 897.4 GB/s | 241.1 GB/s |
| **等效速率占实测的百分比** | **1.2%** | **1.6%** | **10.8%** |

### 哪个后端默认运行

一个请求是否会遇到闲置 CU 问题，取决于注意力后端。本文比较 vLLM 在 Radeon GPU 上的六个注意力后端。上面用到的 `ROCM_ATTN` 在该模型上不切分历史；本文中的另外五个都会切分（[第 2 节](#2-把历史切分给多个-work-groupr9700-上-32k-tpot-从-1084-降至-380-到-424-ms)）。所以下一个问题是你拿到的是哪个后端。

如果你不传 `--attention-backend`，vLLM 会根据 GPU 类型和一些设置选择后端。选择逻辑在 `vllm/platforms/rocm.py` 中：

- **R9700 和 RX 7900 XTX：**`TRITON_ATTN`。[PR #60418](https://github.com/vllm-project/vllm/pull/60418) 在这两块 GPU 上把 `TRITON_ATTN` 排到了 `ROCM_ATTN` 前面 [[4](#src-4)]。
- **Strix Halo：**`ROCM_ATTN`。[PR #67445](https://github.com/vllm-project/vllm/pull/67445) 会让 `ROCM_RDNA_ATTN` 在这里成为默认，但该 PR 仍处于打开状态 [[6](#src-6)]。因此在 Strix Halo 上，除非你选择其他后端，否则请求以不切分方式运行。

其余四个后端 `ROCM_SEGMENTED_ATTN`、`ROCM_AITER_UNIFIED_ATTN`、`ROCM_RDNA_ATTN` 和 `ROCM_OCTAVE` 只在你传标志时运行。两个设置会改变默认值：`VLLM_ROCM_USE_AITER=1` 在 R9700 上把 `ROCM_AITER_UNIFIED_ATTN` 排到第一，`fp8_e5m2` KV 缓存让 `ROCM_ATTN` 在 R9700 和 RX 7900 XTX 上保持第一。我们的 R9700 运行使用 `fp8`（e4m3）。按照本文的设置，服务器在 R9700 和 RX 7900 XTX 上选择 `TRITON_ATTN`，在 Strix Halo 上选择 `ROCM_ATTN`。

**`ROCM_ATTN` 只在其原生内核上切分。**它有一个确实会切分的原生解码内核：把历史切成 256-token 的片并合并。在 RDNA 上，vLLM 只在设置通过以下检查时才使用该原生内核 [[2](#src-2)]：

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

Qwen3.8-27B 因三个原因未通过该检查：

- **头大小（三台机器皆是）。**Qwen3.8-27B 的头大小为 256（每个注意力头的宽度，随模型而异）。HIP 内核本身支持头大小 64 和 128，同一函数的 CDNA 分支两种都启用；只有 RDNA 分支把 HIP 内核限制为 128。
- **FP8 KV 缓存（R9700）。**在 R9700 上，FP8 KV 缓存也导致检查失败。
- **页大小（16-bit 运行）。**调用方还加了一个检查：页大小（KV 缓存中一起存储的 token 数）必须是 2 的幂（`chunked_prefill_paged_decode.py`，第 420–421 行）。Qwen3.8-27B 混合了注意力和线性注意力层，在我们的 16-bit 运行中 vLLM 给模型分配了 784-token 的页，同样不通过。

检查失败时，`ROCM_ATTN` 回退到一个不切分的 Triton 内核。该内核给每个请求和 KV 头各一个 work group，读取全部历史。在 Strix Halo 上，[PR #69521](https://github.com/vllm-project/vllm/pull/69521) 为宽头的 Triton 内核加了 16-token tile [[5](#src-5)]，但该内核仍不切分。

[第 2 节](#2-把历史切分给多个-work-groupr9700-上-32k-tpot-从-1084-降至-380-到-424-ms)展示其他后端如何切分历史，给 GPU 更多 work group。

---

## 2. 把历史切分给多个 work group：R9700 上 32K TPOT 从 108.4 降至 38.0 到 42.4 ms

为了利用闲置的计算单元（CU），**split-KV** 解码把每个 KV 头的历史切成多片，每片有自己的 work group，这样一个解码步启动更多 work group。这个思路类似于让一个团队总结一份长报告：不是一个人读完每一页，而是每人读一节并写一段小结，再由编辑把各段小结合并起来。

解码中，一次切分经过四步（[图 2](#visual-fig2_split_merge)）：

1. **切。**后端把历史分成互不重叠的片。
2. **读。**每个 work group 只读自己那一片，各 work group 同时运行。分成相等的四片时，每片读历史的四分之一。
3. **交回。**单个 work group 无法返回最终答案，因为 softmax（把注意力分数变成总和为 1 的权重的那一步）需要整个历史的分数。work group 交回自己那一片的部分答案和一个**片分数（piece score）**，后者说明该片段持有多少注意力权重。
4. **合并。**合并步骤把每个片分数变成权重，对部分答案取加权平均。结果与一个 work group 读完整个历史得到的结果相同，仅差浮点舍入。

图 2

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/radeon-attention/fig2-split-merge.html)

![图 2：16 页的历史被切成四片、每片四页；四个 work group 各读一片并交回带权重 1、0.25、0.5 和 0.125 的部分答案；加权合并得到一个输出。](https://vllm.ai/blog-assets/figures/2026-12-13-radeon-attention/figure-2-split-merge.png)

图 2：16 页的历史被切成四片、每片四页；四个 work group 各读一片并交回带权重 1、0.25、0.5 和 0.125 的部分答案；加权合并得到一个输出。

**图 2：**解码中切分的四个步骤：切、读、交回、合并。四个 work group 共享一份 16 页的历史；每个交回一个部分答案和一个权重（1、0.25、0.5 和 0.125，即下面算例中的值），合并把它们组合成一个输出。本例按 `ROCM_SEGMENTED_ATTN` 的做法以 2 的幂计算权重。

### 图 2 中的权重从何而来

work group 读取自己那一片时，会为每个查询头维护三个运行值：

- **最大分数：**该片段到目前为止最大的注意力分数。
- **权重和：**到目前为止已读 token 的权重之和。
- **值和：**各 token 的 value 向量之和，每个向量乘以其 token 的权重。

该片段的部分答案是 `值和 ÷ 权重和`。work group 在[图 2](#visual-fig2_split_merge)中交回的分数即片分数，为 `最大分数 + log2(权重和)`：它越大，该片段持有的注意力权重越多。（内核代码把片分数称为 log-sum-exp，即 LSE。）

假设[图 2](#visual-fig2_split_merge)中的四个片段交回片分数 10、8、9 和 7。合并过程：

1. 减去最大的片分数（10）并对结果取 2 的幂：`2^0, 2^−2, 2^−1, 2^−3` = 权重 1、0.25、0.5 和 0.125。减去最大值使每个权重都不超过 1，因此不会溢出。
2. 把权重相加：1 + 0.25 + 0.5 + 0.125 = 1.875。
3. 每个权重除以 1.875，得到每个片段的注意力份额：53.3%、13.3%、26.7% 和 6.7%。输出是每个部分答案乘以其份额后之和。

这个除法让份额加起来是 100%，因此输出是部分答案的加权平均。不做除法的话，输出会是正确值的 1.875 倍。

### 各后端如何切分与合并

本文中每个会切分的后端都遵循[图 2](#visual-fig2_split_merge)的四个步骤。各后端在四个细节上不同：历史怎么切、work group 交回什么、合并在哪里运行、token 权重按 2 的幂还是 *e* 的幂计算。下面解释其中三个细节，其后的表格列出每个后端的全部四个细节 [[2](#src-2)][[3](#src-3)][[7](#src-7)]。

**历史怎么切。**大多数后端把历史切成等长的连续片段，起止对齐内核的 tile 边界（tile 是一个 work group 一次处理的数据块）；下表列出了 tile 大小。`ROCM_OCTAVE` 也切成等长的连续片段。在 R9700 上这些片段不对齐 tile，因此一个片段可以从 KV 页的中间开始。`ROCM_RDNA_ATTN` 像发牌一样分发历史：分五片时，每片从每 80 个 token 中取连续的 16 个，于是片段 1 读取 token 0–15、80–95、160–175，依此类推。

**work group 交回什么。**有两种形式。二者在舍入范围内给出相同输出；区别在于何时除以权重和。

- **合并前已做除法：**部分答案（`值和 ÷ 权重和`）和片分数。合并过程如上面的例子。
- **合并后才做除法：**原样的值和、权重和与最大分数。合并过程把每个片段的值和与权重和缩放到所有片段中最大的最大分数，再相加，最后用总权重和除总值和。

**2 的幂还是 *e* 的幂。**token 的权重可以按 `2^(分数 − 最大值)` 或 `e^(分数 − 最大值)` 计算。GPU 算 2 的幂更快。使用 2 的幂的后端先把每个分数乘以 `log2(e) ≈ 1.4427`；因为 `e^x = 2^(1.4427 × x)`，得到的权重相同。

下表列出本文中每个后端的四个细节。

| 后端 | 历史怎么切 | work group 交回什么 | 合并在哪里运行 | 权重以谁的幂计算 |
| --- | --- | --- | --- | --- |
| `TRITON_ATTN` | 按 32-token（R9700）或 16-token tile 切成连续片段 | 合并后才做除法 | 第二个内核 | *e* |
| `ROCM_SEGMENTED_ATTN` | 按 32-token tile 切成连续片段 | 合并前已做除法，32-bit 浮点 | 第二个内核，历史未切分时不启动 | 2 |
| `ROCM_AITER_UNIFIED_ATTN` | 按 64-token tile 切成连续片段 | 合并后才做除法 | 第二个内核 | 2 |
| `ROCM_RDNA_ATTN`（Strix Halo） | 以 16 token 为一组发牌式分发 | 合并后才做除法 | 同一个内核：最后完成的 work group 执行合并 | 2 |
| `ROCM_OCTAVE`（RX 7900 XTX） | 连续片段，长度为 16 token 的整数倍 | 合并后才做除法 | 第二个内核，同时撤销 value 的旋转 | 2 |
| `ROCM_OCTAVE`（R9700） | 连续片段，不对齐 tile | 合并前已做除法，旋转已撤销 | 第二个内核 | *e* |

展开更多合并细节

- `ROCM_RDNA_ATTN`：每个 work group 保存自己的结果并给共享计数器加 1。把计数器加到片段数的那个 work group 知道自己最后完成，由它执行合并。这为每个全注意力层省下一次内核启动 [[8](#src-8)]。
- `ROCM_OCTAVE` 以旋转形式存储 key 和 value（[第 4 节](#4-用-octave-压缩-kv-缓存同等显存容纳-186-到-359-倍-kv-token)），因此输出必须反向旋转回去。在 RX 7900 XTX 上，合并内核在合并之后统一反向旋转一次。在 R9700 上，每个 work group 在交回之前先把自己那部分答案旋转回去。R9700 的合并内核还会检查每个部分答案是否含有无效数字（无穷或 NaN），一旦发现，就对该输出不切分地重新计算。

### 各后端选择多少片

每个后端按自己的规则挑选片段数。大多数规则瞄准一个目标 work group 数，让 GPU 的 CU 保持忙碌。下表列出每个后端的规则，以及一个带 `32K` 历史的请求得到的结果。

| 后端 | 如何挑选片段数 | R9700（gfx1201） | RX 7900 XTX（gfx1100） | Strix Halo（gfx1151） |
| --- | --- | --- | --- | --- |
| `ROCM_ATTN` | `D = 256` 时不切分（见[第 1 节](#1-先数清并行度一个请求能拿到多少个-work-group)的检查） | 2 个 work group | 2 个 work group | 4 个 work group |
| `ROCM_SEGMENTED_ATTN` | 目标 64 个 work group | 32 片，64 个 work group | 32 片，64 个 work group | 16 片，64 个 work group |
| `ROCM_AITER_UNIFIED_ATTN` | 目标每 CU 16 个 work group，至多 128 片 | 128 片，256 个 work group | 128 片，256 个 work group | 128 片，512 个 work group |
| `TRITON_ATTN` | 默认 16 片，按 GPU 代次调优 | 32 片，64 个 work group | 64 片，128 个 work group | 16 片，64 个 work group |
| `ROCM_RDNA_ATTN` | 固定的逐形状表 | — | | 5 片，120 个 work group |
| `ROCM_OCTAVE` | RX 7900 XTX：32 片。R9700：由并发和页表长度决定 | 256 片，512 个 work group | 32 片，16 个 work group（每个 work group 4 片） | — |

展开各后端的条件与例外

- `ROCM_SEGMENTED_ATTN`：片段数 = 64 ÷（请求数 × KV 头数），向上取整到 2 的幂，至多 64。短历史得到更少的片。
- `ROCM_AITER_UNIFIED_ATTN`：历史不超过 512 token 时不切分，或者不切分的启动本就会超过一个上限（R9700 上 256，RX 7900 XTX 上 24，Strix Halo 上 160）时也不切分。
- `TRITON_ATTN`：在 RDNA 4（R9700）上，FP8 查询时 work group 数增长到约 64。在 RDNA 3（RX 7900 XTX）上，片段数为 128 ÷（请求数 × KV 头数），向上取整到 2 的幂，条件是结果大于 16。Strix Halo 用 16。
- `ROCM_RDNA_ATTN`：一个请求用 5 片、每个查询头一个 work group；两个及以上请求时每个请求和 KV 头用 2 片。它只为 16- 和 784-token 的 KV 页构建；其他页大小转而运行 `TRITON_ATTN`。
- `ROCM_OCTAVE`：在 RX 7900 XTX 上，每个 work group 处理多片。在 R9700 上，页表长度由 `--max-model-len` 设定（`--max-model-len 65536` 时一个请求为 256 片）。

表格展示的是一个请求的情况。一个解码步中请求更多时，每个请求带来自己的 work group，因此每个请求更少的片就能达到同样目标。`TRITON_ATTN` 只要解码步中的请求不超过 16 个就会切分，覆盖了本文中的所有并发（1 到 8）。[图 3](#visual-fig3-split-counts)绘制了 R9700 在并发 1、2、4 和 8 时每 GPU 的 work group 数。

图 3

![图 3：2× R9700 在 32,768 token、并发 1、2、4 和 8 时每 GPU 的 work group 数，与每 GPU 64 个 CU 对照。ROCM_ATTN 2 到 16，ROCM_SEGMENTED_ATTN 64，TRITON_ATTN 64 到 256，ROCM_AITER_UNIFIED_ATTN 256 到 1,024，ROCM_OCTAVE 512 到 2,048 并在并发 8 时回到 1,024。](https://vllm.ai/blog-assets/figures/2026-12-13-radeon-attention/figure-3-split-counts.png)

图 3：2× R9700 在 32,768 token、并发 1、2、4 和 8 时每 GPU 的 work group 数，与每 GPU 64 个 CU 对照。ROCM\_ATTN 2 到 16，ROCM\_SEGMENTED\_ATTN 64，TRITON\_ATTN 64 到 256，ROCM\_AITER\_UNIFIED\_ATTN 256 到 1,024，ROCM\_OCTAVE 512 到 2,048 并在并发 8 时回到 1,024。

**图 3：**并发增长时每 GPU 的 work group 数，在 2× R9700（gfx1201，每 GPU 64 CU）上，针对带 32,768-token 历史的一个全注意力层。`ROCM_RDNA_ATTN` 运行在 Strix Halo（gfx1151，40 CU）上，不在图中。

- `ROCM_ATTN` 不切分运行，每个请求和 KV 头一个 work group，因此保持在 2 到 16 之间。
- `ROCM_SEGMENTED_ATTN` 在所有并发下保持 64 个 work group。
- `TRITON_ATTN` 和 `ROCM_AITER_UNIFIED_ATTN` 随并发增长使用更多 work group。
- `ROCM_OCTAVE` 使用 512 到 2,048 个 work group。其片段数取决于 `--max-model-len` 设置的页表长度，而非历史长度。
- `ROCM_RDNA_ATTN`（Strix Halo）在并发 1 时用 120 个 work group，并发 2 时用 16 个，此时它切换到另一个内核。

切分增加了一个步骤：合并，它读取每个片段的一个部分答案。在 R9700、`32K`、并发 1 下，合并的代价（来自[第 6 节](#6-实验)的内核 trace）：

- `ROCM_SEGMENTED_ATTN`：每层用 96 µs 读完 32 片并用 2.5 µs 合并，共 99 µs。关闭切分时，同一内核耗时 2,590 µs，是 26 倍。
- `TRITON_ATTN`：用 3.4 µs 合并 32 片。
- `ROCM_AITER_UNIFIED_ATTN`：用 28.8 µs 合并 128 片，约占其每层 300 µs 的 10%。

### 预填充切分吗？

在模型生成第一个 token 之前，GPU 必须对提示词做**预填充**：为每个提示词 token 计算注意力，每次处理至多 `--max-num-batched-tokens` 个 token 的分块。GPU 把每个分块划成**查询块**（分块内 token 的组），每个查询块有自己的 work group，因此一个 `8,192`-token 的分块不用切分历史就已经启动数百个 work group。长历史之上的短分块查询块很少，而每个查询块必须读完整个历史。针对这种情况，一些后端在预填充时也切分历史，并像解码那样合并片段。

每个后端用自己的规则决定：

- `ROCM_ATTN`：预填充时把历史当作一整片读取。
- `TRITON_ATTN`：只切分不超过 8 token 的分块。
- `ROCM_AITER_UNIFIED_ATTN`：套用解码规则，但按分块内的每个查询 token 而非每个请求一个来计数。
- `ROCM_SEGMENTED_ATTN`：预填充使用单独的 work group 目标，依据分块长度、**总上下文**（已在 KV 缓存中的历史加新分块）以及其临时缓冲的大小。
- `ROCM_RDNA_ATTN`（Strix Halo）：单请求时以每对 CU 四个 work group 为目标（Strix Halo 的 40 个 CU 即 80 个），当分块的查询块不够时就切分历史。
- `ROCM_OCTAVE`：不超过 128 token 的分块运行解码内核并像解码那样切分。更长的分块遵循依赖 GPU 的规则。

展开各规则背后的数字

- `ROCM_SEGMENTED_ATTN`：
  - 在 R9700（FP8 缓存）上，短于 256 token 的分块以约 192 个 work group 为目标，因此 128-token 的分块（48 个查询块）得到 4 片。
  - 从 256 token 起，在总上下文 `32,768` token 或更多时，内核使用更宽的 tile 并以约 512 个 work group 为目标，受其临时缓冲限制。512-token 的分块得到 8 片，甚至 `2,048`-token 的分块也会切分。
- `ROCM_RDNA_ATTN`：
  - 单请求：每个预填充构建设最大片段数，短于 64 token 的分块为 4 片。
  - 一批请求：内核把工作量超过平均份额的查询块切成至多 16 片。在因果提示词中，这些是最后的查询块，它们读取的历史最多。
- `ROCM_OCTAVE`：
  - RX 7900 XTX 上不超过 128 token 的分块：分块的全部查询 token 共享解码切分缓冲，16 token 得到 32 片，128 token 得到 4 片。
  - RX 7900 XTX 上更长的分块：预填充内核把已缓存的历史切成至少 2,048 token 的片段，至多 16 片，以约 1,024 个 work group 为目标。
  - R9700 上更长的分块、单请求：内核先把已缓存的历史在暂存缓冲中扩展为 16-bit 值，然后一整片读取。

举个例子：一个请求已有 `32,768` token 被缓存、无滑动窗口（[第 1 节](#1-先数清并行度一个请求能拿到多少个-work-group)中三台机器上的 Qwen3.8-27B）。

下表列出分块长度从 16 token（长对话中的一条短新消息）到 8,192 token（我们运行中的分块大小）的片段数。每个单元格表示在新分块被预填充时，已缓存的历史被切成多少片；新分块本身保持完整。1 表示历史一整片读取。

| 后端 | GPU | 新分块为下列 token 数时，32,768-token 的历史按此片数读取： | | | | |
| --- | --- | --- | --- | --- | --- | --- |
| 16 token | 128 token | 512 token | 2,048 token | 8,192 token |
| `ROCM_ATTN`、`TRITON_ATTN` | 三者皆是 | 1 | 1 | 1 | 1 | 1 |
| `ROCM_SEGMENTED_ATTN` | R9700（gfx1201） | 16 | 4 | 8 | 2 | 1 |
| RX 7900 XTX（gfx1100） | 16 | 2 | 1 | 1 | 1 |
| Strix Halo（gfx1151） | 8 | 1 | 1 | 1 | 1 |
| `ROCM_AITER_UNIFIED_ATTN` | R9700（gfx1201） | 64 | 8 | 1 | 1 | 1 |
| RX 7900 XTX（gfx1100） | 128 | 1 | 1 | 1 | 1 |
| Strix Halo（gfx1151） | 32 | 1 | 1 | 1 | 1 |
| `ROCM_RDNA_ATTN` | Strix Halo（gfx1151） | 4 | 1 | 1 | 1 | 1 |
| `ROCM_OCTAVE` | R9700（gfx1201） | 64 | 64 | 1 | 1 | 1 |
| RX 7900 XTX（gfx1100） | 32 | 4 | 16 | 6 | 2 |

一般规律：分块越短，片数越多。在 16 token 时，除 `ROCM_ATTN` 和 `TRITON_ATTN` 之外的所有后端都切分历史；在 8,192 token 时，只有 RX 7900 XTX 上的 `ROCM_OCTAVE` 仍切分（2 片）。

---

## 3. 跨查询头共享 KV 读取：8K 分块下 1.01 到 1.11×，16 token 下 1.37 到 3.14×

在 `Qwen3.8-27B` 中，**六个查询头**（`Q1..Q6`）关注**同一个 KV 头**。后端可以只读取该 KV 头的历史一次并供六个查询头使用，也可以每个查询头各读一次。本节展示哪些后端共享读取，以及共享节省了多少时间。

图 4

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/radeon-attention/anim3-gqa-shared-reads.html)

![图 4：六个查询头共享一个 KV 头；把它们打包进一个 tile 使历史只被读取一次而不是六次。](https://vllm.ai/blog-assets/figures/2026-12-13-radeon-attention/figure-4-shared-kv-loads.png)

图 4：六个查询头共享一个 KV 头；把它们打包进一个 tile 使历史只被读取一次而不是六次。

**图 4：**在预填充中，`ROCM_ATTN` 对每个查询头各读取一次 KV 头的历史（Qwen3.8-27B 是六次）；把六个查询头打包进一个 tile 的后端只读取一次并共享。用按钮比较每个 KV 头 1、4 和 6 个查询头的情况。

在解码中，本文的所有后端都只读取每个 KV 头的历史一次供全部六个查询头使用。`ROCM_ATTN` 的解码内核通过每个 KV 头一个 work group 实现这一点。各后端在预填充中不同 [[2](#src-2)]：

- **读取六次：**`ROCM_ATTN`。其预填充内核（`_fwd_kernel`）中每个 work group 处理一个查询头，因此六个 work group 读取同样的 key 和 value。
- **读取一次：**`ROCM_SEGMENTED_ATTN`、`ROCM_AITER_UNIFIED_ATTN`、`TRITON_ATTN` 和 `ROCM_RDNA_ATTN`（仅 Strix Halo）把一个 KV 头的六个查询头放进同一个 tile：tile 的每一行是一个 token 与六个查询头之一的配对。一个 work group 为全部六个头只读取每块 key 和 value 一次。
- **取决于 GPU：**`ROCM_OCTAVE`。在 R9700 上，`ROCM_OCTAVE` 像上一组那样只读取一次。在 RX 7900 XTX 上，其预填充分两步：读取已缓存历史的那一步为全部六个头读取一次，读取新分块自身 key 和 value 的那一步每个查询头一个 work group。

我们用 `rocprofv3` 内核 trace 测量了预填充注意力内核时间，使用并发 1 的一条 `32,768`-token 提示词。提示词分四个 `8K`-token 分块预填充；每个单元格是一个注意力层中一个分块的时间，取四个分块的平均。表格给出每个后端和机器的时间。

| 后端 | 预填充是否共享 KV 读取 | R9700（gfx1201） | RX 7900 XTX（gfx1100） | Strix Halo（gfx1151） |
| --- | --- | --- | --- | --- |
| `ROCM_ATTN` | 否 | 94.4 ms | 60.1 ms | 823.7 ms |
| `TRITON_ATTN` | 是 | 34.0 ms | 37.6 ms | 4,949.9 ms\* |
| `ROCM_SEGMENTED_ATTN` | 是 | 28.5 ms | 30.6 ms | 313.3 ms |
| `ROCM_AITER_UNIFIED_ATTN` | 是 | 17.9 ms | 48.0 ms | 283.3 ms |
| `ROCM_RDNA_ATTN` | 是 | — | — | 169.4 ms |
| `ROCM_OCTAVE`（`octave_k3v4`） | R9700：是。RX 7900 XTX：已缓存历史是，新分块否 | 15.9 ms | 32.6 ms | — |

展开表格注释（\* 与 `ROCM_OCTAVE` 单元格）

**`TRITON_ATTN`（Strix Halo）上的 \*：**

- 在 Strix Halo 上，`TRITON_ATTN` 运行其默认预填充 tile。vLLM Docker 镜像为 R9700 和 RX 7900 XTX 提供了调优的预填充设置：4,096 token 及以上的分块每 tile 128 个查询行。默认是 16 行，六个查询头时即每个 work group 两个查询 token。一个 `8,192`-token 的分块于是为每个 KV 头启动 4,097 个 work group，每个都读取历史到自己所在的位置。
- 其解码也使用默认设置，即 16 个历史片段和默认 tile：每层 2.20 ms，而同样 64 个 work group 的 `ROCM_SEGMENTED_ATTN` 为 0.733 ms。
- 其在 Strix Halo 上的 `32K` TTFT 为 397.9 s，其他后端为 150.7 到 182.9 s。在 `32K`、并发 2 到 8 时，其 TPOT 为 989.6 到 8,932.1 ms，因为解码步与其他请求的预填充分块共享 GPU。

**`ROCM_OCTAVE` 单元格**把一个分块、一层的全部预填充注意力内核加总。在 R9700 上这些是 `expand_prefill`（把已缓存历史扩展为 16-bit 值）、两次 `dense_prefill` 启动和 `finish_prefill`。在 RX 7900 XTX 上它们是 `prefix_attn`（已缓存历史）、`chunk_attn`（新分块）和四次 `rotate` 启动（query、key、value 和输出）。

`TRITON_ATTN`、`ROCM_SEGMENTED_ATTN` 和 `ROCM_AITER_UNIFIED_ATTN` 与 `ROCM_ATTN` 在两方面同时不同：

1. **共享：**它们为全部六个查询头只读取每块 key 和 value 一次。
2. **tile 设置：**它们使用自己的 tile 大小，即一个 work group 一次相乘多少查询行和多少历史 token，以及每个 tile 的 wave 数（32 线程的组）。

两者都会改变预填充时间，因此上表显示的是合并效果。下一部分单独测量共享。

### 单是共享能省多少？

为了把两者分开，我们做了一个实验：用相同的 tile 设置调用 `ROCM_SEGMENTED_ATTN` 预填充内核两次，一次把六个查询头**打包**进一个 tile，一次**不打包**、每个查询头一个 work group。只有打包方式不同，两次输出一致。我们测试两种 KV 布局：

- 六个查询头共享一份 KV 数据。它能装进 R9700（64 MB）和 RX 7900 XTX（96 MB）的 Infinity Cache，与 Strix Halo 的 32 MB 接近。
- 六份独立副本。装不下，因此重复读取要访问 GPU 显存。

时间是十次运行的中位数，历史为 `32,768` token。表格给出内核时间"打包 → 不打包"；括号中的数字是不打包时间除以打包时间。

| 新分块 | KV 布局 | R9700（gfx1201） | RX 7900 XTX（gfx1100） | Strix Halo（gfx1151） |
| --- | --- | --- | --- | --- |
| 8,192 token | 一份共享副本 | 22.81 → 23.14 ms（1.01） | 26.71 → 26.90 ms（1.01） | 74.56 → 75.31 ms（1.01） |
| 六份副本 | 47.20 → 49.58 ms（1.05） | 55.87 → 57.09 ms（1.02） | 86.65 → 95.78 ms（1.11） |
| 16 token | 一份共享副本 | 0.160 → 0.220 ms（1.37） | 0.251 → 0.442 ms（1.76） | 0.444 → 0.617 ms（1.39） |
| 六份副本 | 0.225 → 0.449 ms（1.99） | 0.328 → 0.858 ms（2.62） | 0.434 → 1.360 ms（3.14） |

结果取决于分块大小：

- **8,192-token 分块**（我们运行中的分块大小）：不打包内核耗时为 1.01 到 1.11 倍，共享节省 1 到 10%。不打包时每个 tile 已被查询 token 填满，因此决定时间的是矩阵运算而非读取。相对 `ROCM_ATTN` 的预填充收益大部分来自 tile 化。
- **16-token 分块**（例如长对话中的一条短新消息）：tile 中查询行很少，共享的影响更大。不打包内核耗时为 1.37 到 3.14 倍。

---

## 4. 用 Octave 压缩 KV 缓存：同等显存容纳 1.86 到 3.59 倍 KV token

切分和共享改变内核读取 KV 缓存的方式。**Octave** 改变缓存中每个 token 存储的字节数：`ROCM_OCTAVE` 把 key 和 value 打包为 3-bit 或 4-bit 编码 [[1](#src-1)]。缓存格式名为 `octave_k3v4`：`k3` 表示 3-bit 的 key 编码，`v4` 表示 4-bit 的 value 编码。原生 Octave 内核已合并到三代 GPU [[9](#src-9)][[10](#src-10)][[11](#src-11)]：

- RDNA 3（gfx1100）：[PR #59774](https://github.com/vllm-project/vllm/pull/59774)。
- RDNA 4（gfx1201）：[PR #67844](https://github.com/vllm-project/vllm/pull/67844) 和 [#70859](https://github.com/vllm-project/vllm/pull/70859)。
- Strix Halo（gfx1151）：[PR #65696](https://github.com/vllm-project/vllm/pull/65696)，在本文使用的 Docker 镜像之后合并，因此 Strix Halo 不在本文的 Octave 结果之内。

对于 `D = 256`，每 token 每 KV 头存储的字节数（key 和 value 合计）为：

| `--kv-cache-dtype` | 每 token 每 KV 头字节数 | 相对 16-bit | 本文中的用途 |
| --- | --- | --- | --- |
| `auto`（16-bit） | 1,024 | 1.00× | RX 7900 XTX 和 Strix Halo 上的参考 |
| `fp8` | 512 | 0.50× | R9700 上的参考 |
| `octave_k3v4` | 248 | 0.24× | R9700 和 RX 7900 XTX 上的 Octave 组 |

`octave_k3v4` 按如下方式存储每个 token：

- **Key：**每个 key 有 256 个值，存储为四个 64 值的块。
  - 第一块是 **RoPE 块**：Qwen3.8-27B 对 256 个值中的前 64 个应用 RoPE（旋转位置编码，按依赖 token 位置的角度旋转成对的 key 值）。
  - 每个块与固定的随机符号翻转和 Walsh-Hadamard 变换（一种把块的值均匀铺开的旋转）混合。
  - 每个混合后的块以 3-bit 编码存储，每块一个 scale。RoPE 块改用 4-bit 编码。
- **Value：**以同样方式旋转并以 4-bit 编码存储。
- **注意力：**分数在旋转后的空间中计算，query 像 key 一样旋转，输出在每个查询头反向旋转一次 [[2](#src-2)]。

**输出质量。**本文测量 `octave_k3v4` 的速度和容量。ROCm™ Octave 文章 [[1](#src-1)]在 4× RX 7900 XTX 上用 `Qwen3.8-27B` W4A16 测量了 `octave_k3v4` 的输出质量：

- GSM8K：91.4，16-bit 缓存为 91.8（运行间噪声约 ±1.2 分）。
- 下一 token NLL：在一份 380K-token 文档上比 16-bit 缓存高 0.00086 nats。

每 token 字节更少意味着同样的 KV 显存装得下更多 token。容量实验（[第 6 节](#6-实验)）在每台机器上固定 KV 显存预算，比较 `octave_k3v4` 与参考格式各能容纳多少 token，以及对 TPOT 和 TTFT 的影响。每 GPU 8 GiB KV 显存下，`octave_k3v4` 在 R9700 上容纳的 token 数是 FP8 的 1.86 倍，在 RX 7900 XTX 上是 16-bit 缓存的 3.59 倍（[第 6.4 节](#64-等量-kv-显存下的-octave-容量)）。

---

## 5. 六个后端一览

下表在本文的三个思路上比较六个后端，针对 `Qwen3.8-27B`（`D = 256`，每个 KV 头六个查询头）：共享 KV 读取（[第 3 节](#3-跨查询头共享-kv-读取8k-分块下-101-到-11116-token-下-137-到-314)）、切分历史（[第 2 节](#2-把历史切分给多个-work-groupr9700-上-32k-tpot-从-1084-降至-380-到-424-ms)）和压缩 KV 缓存（[第 4 节](#4-用-octave-压缩-kv-缓存同等显存容纳-186-到-359-倍-kv-token)）。

| 后端 | 预填充是否共享 KV 读取（每次读取的查询头数） | 解码是否切分历史？ | KV 缓存格式 | 如何选择 |
| --- | --- | --- | --- | --- |
| `ROCM_ATTN` | 1（每个查询头一个 work group） | 否：`D = 256` 时回退到不切分的 Triton 内核，每个请求和 KV 头一个 work group | 16-bit、FP8 | Strix Halo 上的默认；其他机器用 `--attention-backend` |
| `TRITON_ATTN` | 6 | 是：默认 16 片（R9700 / RX 7900 XTX / Strix Halo 单请求分别为 32 / 64 / 16） | 16-bit、FP8 | RX 7900 XTX 和 R9700 上的默认 |
| `ROCM_SEGMENTED_ATTN` | 6 | 是：目标 64 个 work group | 16-bit、FP8 | `--attention-backend` |
| `ROCM_AITER_UNIFIED_ATTN` | 6 | 是：目标每 CU 16 个 work group，至多 128 片 | 16-bit、FP8 | `--attention-backend` |
| `ROCM_RDNA_ATTN`（仅 Strix Halo） | 6 | 是：单请求 5 片，多请求时每请求每 KV 头 2 片 | 16-bit | `--attention-backend` |
| `ROCM_OCTAVE`（R9700、RX 7900 XTX） | 6（RX 7900 XTX：已缓存历史 6，新分块 1） | 是：RX 7900 XTX 上 32 片，R9700 单请求 256 片 | `octave_*` | `--kv-cache-dtype octave_k3v4 --attention-backend ROCM_OCTAVE` |

---

## 6. 实验

### 6.1 实验设置

所有运行使用同一个 vLLM Docker 镜像、每台机器相同的模型版本，以及每次对比中相同的服务器标志；只有 `--attention-backend`（或 Octave 的 KV 缓存格式）变化。配置细节见[附录](#附录我们的测量方法)。所有数字四舍五入到所示小数位（例如 12.446 tok/s 变为 12.4），文中的比率和差值由取整后的值计算。

模型名中，W4A16 表示 4-bit 权重加 16-bit 激活。

| 机器 | 模型 | 参考 KV 缓存 | TP | 后端 |
| --- | --- | --- | --- | --- |
| 2× R9700（gfx1201） | Qwen/Qwen3.8-27B-FP8 | FP8 | 2 | `ROCM_ATTN`、`TRITON_ATTN`、`ROCM_SEGMENTED_ATTN`、`ROCM_AITER_UNIFIED_ATTN`、`ROCM_OCTAVE` |
| 2× RX 7900 XTX（gfx1100） | dbirks/Qwen3.8-27B-W4A16-AutoRound | 16-bit | 2 | `ROCM_ATTN`、`TRITON_ATTN`、`ROCM_SEGMENTED_ATTN`、`ROCM_AITER_UNIFIED_ATTN`、`ROCM_OCTAVE` |
| Strix Halo（gfx1151） | dbirks/Qwen3.8-27B-W4A16-AutoRound | 16-bit | 1 | `ROCM_ATTN`、`TRITON_ATTN`、`ROCM_SEGMENTED_ATTN`、`ROCM_AITER_UNIFIED_ATTN`、`ROCM_RDNA_ATTN` |

### 6.2 三台机器上的随机提示词：并发 1、2、4 和 8 下的 `2K` 与 `32K`

每个场景使用以下设置：

- **提示词与输出：**`2,048` 或 `32,768` token 的随机提示词，`256` 个输出 token。
- **并发：**同时在途请求 1、2、4 或 8 个。
- **运行：**4 个预热请求，然后 32 个测量请求，运行一次。

指标为：

- **TPOT：**第一个 token 之后每个输出 token 的时间。
- **TTFT：**到第一个 token 的时间。
- **输出吞吐：**所有请求的输出 token 除以运行时间，单位 tok/s。

下表展示其中一个场景：`32K`、并发 1。[图 5](#visual-fig5-random-prompts)展示所有场景，附录列出每个数值。

| 后端，`32K` 提示词，并发 1 | R9700（gfx1201） | | | RX 7900 XTX（gfx1100） | | | Strix Halo（gfx1151） | | |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TPOT（ms） | TTFT（s） | 输出吞吐（tok/s） | TPOT（ms） | TTFT（s） | 输出吞吐（tok/s） | TPOT（ms） | TTFT（s） | 输出吞吐（tok/s） |
| `ROCM_ATTN` | 108.4 | 14.5 | 6.1 | 93.2 | 21.0 | 5.7 | 137.1 | 182.9 | 1.18 |
| `TRITON_ATTN` | 38.0 | 10.8 | 12.5 | 18.6 | 19.4 | 10.6 | 103.0 | 397.9 | 0.60 |
| `ROCM_SEGMENTED_ATTN` | 38.1 | 10.4 | 12.7 | 19.2 | 19.0 | 10.7 | 82.9 | 154.4 | 1.46 |
| `ROCM_AITER_UNIFIED_ATTN` | 42.4 | 9.7 | 12.4 | 19.7 | 20.2 | 10.2 | 85.3 | 156.0 | 1.44 |
| `ROCM_RDNA_ATTN` | — | — | — | — | — | — | 82.1 | 150.7 | 1.49 |
| `ROCM_OCTAVE`（`octave_k3v4`） | 38.5 | 9.6 | 13.2 | 19.4 | 19.1 | 10.6 | — | — | — |

图 5

![图 5，32,768-token 提示词：并发 1、2、4 和 8 下的 TPOT、TTFT 和输出吞吐，每台机器一行。并发 8 时（TPOT、TTFT、输出吞吐）：2× R9700：ROCM_ATTN 513.3 ms、47.59 s、11.45 tok/s；TRITON_ATTN 269.9 ms、29.25 s、20.85 tok/s；ROCM_SEGMENTED_ATTN 265.3 ms、28.29 s、21.31 tok/s；ROCM_AITER_UNIFIED_ATTN 269.9 ms、25.00 s、21.79 tok/s；ROCM_OCTAVE 246.5 ms、26.19 s、22.96 tok/s。2× RX 7900 XTX：ROCM_ATTN 560.1 ms、72.17 s、9.34 tok/s；TRITON_ATTN 422.4 ms、58.13 s、12.21 tok/s；ROCM_SEGMENTED_ATTN 421.6 ms、58.07 s、12.23 tok/s；ROCM_AITER_UNIFIED_ATTN 438.6 ms、60.30 s、11.76 tok/s；ROCM_OCTAVE 443.1 ms、49.26 s、12.62 tok/s。Strix Halo：ROCM_ATTN 4,624.9 ms、484.25 s、1.23 tok/s；TRITON_ATTN 8,932.1 ms、942.52 s、0.64 tok/s；ROCM_SEGMENTED_ATTN 3,622.9 ms、406.96 s、1.54 tok/s；ROCM_AITER_UNIFIED_ATTN 3,547.8 ms、384.99 s、1.59 tok/s；ROCM_RDNA_ATTN 3,482.4 ms、360.53 s、1.64 tok/s。](https://vllm.ai/blog-assets/figures/2026-12-13-radeon-attention/figure-5-random-prompts-32k.png)

图 5，32,768-token 提示词：并发 1、2、4 和 8 下的 TPOT、TTFT 和输出吞吐，每台机器一行。并发 8 时（TPOT、TTFT、输出吞吐）：2× R9700：ROCM\_ATTN 513.3 ms、47.59 s、11.45 tok/s；TRITON\_ATTN 269.9 ms、29.25 s、20.85 tok/s；ROCM\_SEGMENTED\_ATTN 265.3 ms、28.29 s、21.31 tok/s；ROCM\_AITER\_UNIFIED\_ATTN 269.9 ms、25.00 s、21.79 tok/s；ROCM\_OCTAVE 246.5 ms、26.19 s、22.96 tok/s。2× RX 7900 XTX：ROCM\_ATTN 560.1 ms、72.17 s、9.34 tok/s；TRITON\_ATTN 422.4 ms、58.13 s、12.21 tok/s；ROCM\_SEGMENTED\_ATTN 421.6 ms、58.07 s、12.23 tok/s；ROCM\_AITER\_UNIFIED\_ATTN 438.6 ms、60.30 s、11.76 tok/s；ROCM\_OCTAVE 443.1 ms、49.26 s、12.62 tok/s。Strix Halo：ROCM\_ATTN 4,624.9 ms、484.25 s、1.23 tok/s；TRITON\_ATTN 8,932.1 ms、942.52 s、0.64 tok/s；ROCM\_SEGMENTED\_ATTN 3,622.9 ms、406.96 s、1.54 tok/s；ROCM\_AITER\_UNIFIED\_ATTN 3,547.8 ms、384.99 s、1.59 tok/s；ROCM\_RDNA\_ATTN 3,482.4 ms、360.53 s、1.64 tok/s。

![图 5，2,048-token 提示词：并发 1、2、4 和 8 下的 TPOT、TTFT 和输出吞吐，每台机器一行。并发 8 时（TPOT、TTFT、输出吞吐）：2× R9700：ROCM_ATTN 53.1 ms、2.84 s、124.86 tok/s；TRITON_ATTN 49.7 ms、2.83 s、131.83 tok/s；ROCM_SEGMENTED_ATTN 49.3 ms、2.82 s、132.80 tok/s；ROCM_AITER_UNIFIED_ATTN 51.2 ms、2.74 s、129.57 tok/s；ROCM_OCTAVE 49.9 ms、2.83 s、131.60 tok/s。2× RX 7900 XTX：ROCM_ATTN 45.9 ms、5.40 s、119.65 tok/s；TRITON_ATTN 41.5 ms、5.37 s、128.39 tok/s；ROCM_SEGMENTED_ATTN 41.6 ms、5.38 s、128.05 tok/s；ROCM_AITER_UNIFIED_ATTN 42.6 ms、5.27 s、126.99 tok/s；ROCM_OCTAVE 41.9 ms、5.31 s、128.11 tok/s。Strix Halo：ROCM_ATTN 181.6 ms、45.56 s、22.28 tok/s；TRITON_ATTN 195.1 ms、49.11 s、20.71 tok/s；ROCM_SEGMENTED_ATTN 174.9 ms、43.59 s、23.22 tok/s；ROCM_AITER_UNIFIED_ATTN 178.5 ms、44.58 s、22.72 tok/s；ROCM_RDNA_ATTN 182.0 ms、45.53 s、22.27 tok/s。](https://vllm.ai/blog-assets/figures/2026-12-13-radeon-attention/figure-5-random-prompts-2k.png)

图 5，2,048-token 提示词：并发 1、2、4 和 8 下的 TPOT、TTFT 和输出吞吐，每台机器一行。并发 8 时（TPOT、TTFT、输出吞吐）：2× R9700：ROCM\_ATTN 53.1 ms、2.84 s、124.86 tok/s；TRITON\_ATTN 49.7 ms、2.83 s、131.83 tok/s；ROCM\_SEGMENTED\_ATTN 49.3 ms、2.82 s、132.80 tok/s；ROCM\_AITER\_UNIFIED\_ATTN 51.2 ms、2.74 s、129.57 tok/s；ROCM\_OCTAVE 49.9 ms、2.83 s、131.60 tok/s。2× RX 7900 XTX：ROCM\_ATTN 45.9 ms、5.40 s、119.65 tok/s；TRITON\_ATTN 41.5 ms、5.37 s、128.39 tok/s；ROCM\_SEGMENTED\_ATTN 41.6 ms、5.38 s、128.05 tok/s；ROCM\_AITER\_UNIFIED\_ATTN 42.6 ms、5.27 s、126.99 tok/s；ROCM\_OCTAVE 41.9 ms、5.31 s、128.11 tok/s。Strix Halo：ROCM\_ATTN 181.6 ms、45.56 s、22.28 tok/s；TRITON\_ATTN 195.1 ms、49.11 s、20.71 tok/s；ROCM\_SEGMENTED\_ATTN 174.9 ms、43.59 s、23.22 tok/s；ROCM\_AITER\_UNIFIED\_ATTN 178.5 ms、44.58 s、22.72 tok/s；ROCM\_RDNA\_ATTN 182.0 ms、45.53 s、22.27 tok/s。

**图 5：**并发 1、2、4 和 8 下的 TPOT、TTFT 和输出吞吐。用按钮在 32,768-token 和 2,048-token 提示词之间切换。每行是一台机器，每个面板有自己的刻度。附录列出每个数值。

`ROCM_ATTN` 与其他后端的差距取决于提示词长度和并发：

- **`2K` 提示词、并发 1：**`ROCM_ATTN` 的 TPOT 在 R9700 上是其他后端的 1.07 到 1.11 倍，在 RX 7900 XTX 上是 1.25 到 1.28 倍。
- **`32K` 提示词、并发 1：**`ROCM_ATTN` 的 TPOT 在 R9700 上是其他后端的 2.56 到 2.85 倍，在 RX 7900 XTX 上是 4.73 到 5.01 倍。
- **`32K` 提示词、并发 8：**`ROCM_ATTN` 的 TPOT 在 R9700 上是其他后端的 1.90 到 2.08 倍，在 RX 7900 XTX 上是 1.26 到 1.33 倍。在此并发下，新请求的预填充分块与其他请求的解码在相同的步中运行，因此 TPOT 还包含预填充时间。

差距随提示词长度增长，因为每个解码步的注意力都要读整个历史，而 `ROCM_ATTN` 用每 GPU 两个 work group 来读。

在 Strix Halo 上，`32K` 提示词、并发 1 时：

- **TPOT：**`ROCM_ATTN` 的 TPOT 为 137.1 ms，是其他后端（82.1 到 103.0 ms）的 1.33 到 1.67 倍。
- **TTFT：**`ROCM_ATTN` 花 182.9 s。`ROCM_RDNA_ATTN`、`ROCM_SEGMENTED_ATTN` 和 `ROCM_AITER_UNIFIED_ATTN` 花 150.7 到 156.0 s，`TRITON_ATTN` 花 397.9 s。
- **为什么 `TRITON_ATTN` 最慢：**在此镜像中，它只有 R9700 和 RX 7900 XTX 的调优预填充和解码设置，在 Strix Halo 上运行默认设置。这使它在四个会切分的后端中 TTFT 和 TPOT 都最长。

#### 时间去哪了：内核 trace

更换后端同时改变两件事：内核代码（tile、FP8 处理）和 work group 数。为了分开二者，我们用一台机器和一个后端作为算例：

- **设置：**2× R9700 加 `ROCM_SEGMENTED_ATTN`，用 `rocprofv3` 在并发 1 下 trace 一个 `32K` 请求。
- **对照：**关闭切分的 `ROCM_SEGMENTED_ATTN`（一片，work group 数与 `ROCM_ATTN` 相同）。
- **端到端数字：**TPOT 和 TTFT 来自不带分析器的独立运行。

| 每个全注意力层的解码注意力，2× R9700，`32K` C1 | work group 数 | 每层时间（ms） |
| --- | --- | --- |
| 1. `ROCM_ATTN`（不切分） | 2 | 4.37 |
| 2. `ROCM_SEGMENTED_ATTN`，切分关闭 | 2 | 2.59 |
| 3. `ROCM_SEGMENTED_ATTN`，默认切分 | 64 | 0.099 |
| `TRITON_ATTN` | 64 | 0.070 |
| `ROCM_AITER_UNIFIED_ATTN` | 256 | 0.299 |
| `ROCM_OCTAVE` | 512 | 0.086 |

第 1 行到第 2 行分离内核代码；第 2 行到第 3 行分离切分：

- **内核代码：**该层快 1.69 倍（第 1 行到第 2 行）。
- **切分：**该层再快 26 倍（第 2 行到第 3 行）。

时间包含合并内核，是两块 GPU 和全部 4,080 次解码启动（255 步 × 16 层）的平均。其他机器上的 trace 显示相同步骤：

- **RX 7900 XTX：**每层 4.71 → 3.45 → 0.145 ms。
- **Strix Halo：**不切分 5.16 ms 对切分 0.733 ms。
- **其他会切分的后端：**64 到 512 个 work group，每层 0.070 到 0.299 ms。

验证 trace 到的注意力时间能否解释端到端差异，对解码和预填充分别做：

- **解码：**预测 = 16 层 ×（`ROCM_ATTN` 层时间 − `ROCM_SEGMENTED_ATTN` 层时间）= 16 × (4.373 − 0.099) ms = 68.4 ms。实测 = `ROCM_ATTN` TPOT − `ROCM_SEGMENTED_ATTN` TPOT = 108.4 − 38.1 ms = 70.3 ms。
- **预填充：**预测 = 16 层 × 4 个分块 × (94.38 − 28.54) ms = 4.21 s。实测 = `ROCM_ATTN` TTFT − `ROCM_SEGMENTED_ATTN` TTFT = 14.54 − 10.41 s = 4.13 s。

16 个注意力层解释了解码差距 70.3 ms 中的 68.4 ms（97%），预填充预测与实测差距相差不到 0.08 s。对 R9700 和 RX 7900 XTX 上其他后端的同样验证，解码相差 0.8 到 1.9 ms、预填充相差 0.02 到 0.13 s。

[图 6](#visual-fig6-decode-time)展示解码的这项验证，以及每台机器上各后端的 TPOT。

图 6

![图 6：32,768 token、并发 1 的 TPOT。2× R9700：ROCM_ATTN 108.4 ms，TRITON_ATTN 38.0，ROCM_SEGMENTED_ATTN 38.1，ROCM_AITER_UNIFIED_ATTN 42.4，ROCM_OCTAVE 38.5。2× RX 7900 XTX：ROCM_ATTN 93.2 ms，TRITON_ATTN 18.6，ROCM_SEGMENTED_ATTN 19.2，ROCM_AITER_UNIFIED_ATTN 19.7，ROCM_OCTAVE 19.4。Strix Halo：ROCM_ATTN 137.1 ms，TRITON_ATTN 103.0，ROCM_SEGMENTED_ATTN 82.9，ROCM_AITER_UNIFIED_ATTN 85.3，ROCM_RDNA_ATTN 82.1。R9700 内核步骤：每层 4.37、2.59 和 0.099 ms；瀑布图：ROCM_ATTN TPOT 108.4 ms，减去 trace 到的节省 68.4 ms（16 x 4.27 ms），预测 40.0 ms；ROCM_SEGMENTED_ATTN 实测 38.1 ms，因此 trace 解释了 70.3 ms 中的 68.4 ms（97%）。](https://vllm.ai/blog-assets/figures/2026-12-13-radeon-attention/figure-6-decode-time.png)

图 6：32,768 token、并发 1 的 TPOT。2× R9700：ROCM\_ATTN 108.4 ms，TRITON\_ATTN 38.0，ROCM\_SEGMENTED\_ATTN 38.1，ROCM\_AITER\_UNIFIED\_ATTN 42.4，ROCM\_OCTAVE 38.5。2× RX 7900 XTX：ROCM\_ATTN 93.2 ms，TRITON\_ATTN 18.6，ROCM\_SEGMENTED\_ATTN 19.2，ROCM\_AITER\_UNIFIED\_ATTN 19.7，ROCM\_OCTAVE 19.4。Strix Halo：ROCM\_ATTN 137.1 ms，TRITON\_ATTN 103.0，ROCM\_SEGMENTED\_ATTN 82.9，ROCM\_AITER\_UNIFIED\_ATTN 85.3，ROCM\_RDNA\_ATTN 82.1。R9700 内核步骤：每层 4.37、2.59 和 0.099 ms；瀑布图：ROCM\_ATTN TPOT 108.4 ms，减去 trace 到的节省 68.4 ms（16 x 4.27 ms），预测 40.0 ms；ROCM\_SEGMENTED\_ATTN 实测 38.1 ms，因此 trace 解释了 70.3 ms 中的 68.4 ms（97%）。

**图 6：**A：每台机器上各后端在 `32K`、并发 1 下的每输出 token 时间。B：在 2× R9700 上，一个全注意力层解码注意力内核时间的三个步骤。C：从 `ROCM_ATTN` TPOT（108.4 ms）到 `ROCM_SEGMENTED_ATTN` TPOT（38.1 ms）的瀑布图。trace 解释了 70.3 ms 差距中的 68.4 ms（97%）。

[图 7](#visual-fig7-attention-time)展示 R9700 上五个后端各自的 TPOT 和 TTFT 中注意力占多少。

图 7

![图 7：2× R9700 在 32,768 token、并发 1 下 TPOT 和 TTFT 中的注意力内核时间。2× R9700 解码：ROCM_ATTN 108.4 ms 中的 70.0（65%），TRITON_ATTN 38.0 中的 1.1（3%），ROCM_SEGMENTED_ATTN 38.1 中的 1.6（4%），ROCM_AITER_UNIFIED_ATTN 42.4 中的 4.8（11%），ROCM_OCTAVE 38.5 中的 1.4（4%）；预填充：14.54 s 中的 6.04（42%），10.78 中的 2.18（20%），10.41 中的 1.83（18%），9.74 中的 1.14（12%），9.64 中的 1.02（11%）。](https://vllm.ai/blog-assets/figures/2026-12-13-radeon-attention/figure-7-attention-time.png)

图 7：2× R9700 在 32,768 token、并发 1 下 TPOT 和 TTFT 中的注意力内核时间。2× R9700 解码：ROCM\_ATTN 108.4 ms 中的 70.0（65%），TRITON\_ATTN 38.0 中的 1.1（3%），ROCM\_SEGMENTED\_ATTN 38.1 中的 1.6（4%），ROCM\_AITER\_UNIFIED\_ATTN 42.4 中的 4.8（11%），ROCM\_OCTAVE 38.5 中的 1.4（4%）；预填充：14.54 s 中的 6.04（42%），10.78 中的 2.18（20%），10.41 中的 1.83（18%），9.74 中的 1.14（12%），9.64 中的 1.02（11%）。

**图 7：**在 2× R9700 上、`32K`、并发 1 时，TPOT 和 TTFT 中注意力占多少。每根柱是实测的 TPOT（左）或 TTFT（右）；彩色部分是 16 个全注意力层的注意力内核时间，灰色部分是其余一切。

历史被切分之后，注意力只占每个解码步的一小部分。同一批 trace 显示了步内其余时间去向。每个单元格给出每个解码步的时间及其在 GPU 忙碌时间中的占比，取两块 GPU 的平均。All-reduce 时间包括一块 GPU 等待另一块的时间。

展开各行如何相加

每行各自取整，因此各行相加可能比总计多 0.1 ms（102.3 对 102.2 ms，33.5 对 33.4 ms），占比之和可能为 98% 或 101%。

| 每解码步 GPU 时间占比，2× R9700，`32K` C1 | `ROCM_ATTN` | `ROCM_SEGMENTED_ATTN` |
| --- | --- | --- |
| 稠密矩阵乘（线性层、LM 头） | 21.9 ms（21%） | 21.9 ms（66%） |
| 全注意力（16 层，含合并） | 70.0 ms（68%） | 1.6 ms（5%） |
| 两块 GPU 之间的 all-reduce | 3.4 ms（3%） | 2.9 ms（9%） |
| Gated DeltaNet（48 层） | 1.5 ms（1%） | 1.5 ms（4%） |
| 其他（norm、RoPE、激活、KV 写入） | 5.5 ms（5%） | 5.6 ms（17%） |
| GPU 忙碌总计 | 102.2 ms | 33.4 ms |
| 实测 TPOT | 108.4 ms | 38.1 ms |

切分之后，稠密矩阵乘占 GPU 忙碌时间的 66%，全注意力占 5%，因此即使完全去掉注意力，每步 GPU 忙碌时间也只降 1.6 ms。

### 6.3 2× R9700 案例研究：多轮对话与 Agent 回放

下面两个实验在 2× R9700 上运行该机器的五个后端。它们使用另外两种请求模式：

- **多轮对话：**历史每轮增长（GuideLLM）。
- **Agent 回放：**一段录制的 agent 负载（`agentperf-local`）。

#### 多轮对话（GuideLLM）

每次运行使用以下设置：

- **每段对话：**八轮。每轮新增 `2,048` 个提示词 token 并生成 `512` 个输出 token，因此历史逐轮增长。
- **并发：**一次一段对话（并发 1）和一次八段（并发 8）。
- **表格列：**整个运行的每秒输出 token，以及平均 TPOT。

**这里的 TPOT 遵循 GuideLLM 的定义：整轮时间（含 TTFT）除以 512 个输出 token。**这与随机提示词运行的 TPOT 不同，后者从第一个 token 之后开始计。

展开吞吐与 TPOT 为何一致

每段对话在上轮一结束就发送下一轮，因此始终有一轮或八轮在运行，每行的每秒输出 token 与 并发 × 1000 / TPOT 相差不超过 0.2%。

| 后端，2× R9700（gfx1201） | 并发 1 | | 并发 8 | |
| --- | --- | --- | --- | --- |
| 输出吞吐（tok/s） | TPOT（ms） | 输出吞吐（tok/s） | TPOT（ms） |
| `ROCM_ATTN` | 16.8 | 59.6 | 98.1 | 81.5 |
| `TRITON_ATTN` | 25.2 | 39.7 | 133.6 | 59.8 |
| `ROCM_SEGMENTED_ATTN` | 25.2 | 39.7 | 132.0 | 60.6 |
| `ROCM_AITER_UNIFIED_ATTN` | 24.4 | 41.0 | 123.8 | 64.5 |
| `ROCM_OCTAVE` | 24.8 | 40.3 | 126.4 | 63.1 |

- **并发 1：**`ROCM_ATTN` 产出 16.8 tok/s，四个切分历史的后端产出 24.4 到 25.2 tok/s。
- **并发 8：**`ROCM_ATTN` 产出 98.1 tok/s，四个切分后端产出 123.8 到 133.6 tok/s。

#### Agent 回放

我们在 R9700 上向五个后端分别回放同一段录制的 agent 负载：

- **工具：**`agentperf-local` 0.3.4。
- **负载：**来自八个任务的 168 轮：三个来自 Django 和 Sphinx issue 的编码任务，另外五个如会议纪要和 Kubernetes 调试。
- **提示词与输出：**提示词平均 14,878 token，每轮精确生成录制数目的输出 token（总计 30,883）。
- **运行：**轮次逐个运行，工具调用不执行。
- **缓存：**前缀缓存开启，每次运行用自己的缓存命名空间，因此不会有运行复用别的运行的缓存提示词。

| 后端 | 总时间（min） | 输出 tok/s | 每轮中位时间（s） | 中位 TTFT（ms） |
| --- | --- | --- | --- | --- |
| `ROCM_ATTN` | 48.2 | 10.7 | 5.16 | 649 |
| `TRITON_ATTN` | 21.7 | 23.8 | 3.59 | 514 |
| `ROCM_SEGMENTED_ATTN` | 21.8 | 23.6 | 3.69 | 522 |
| `ROCM_AITER_UNIFIED_ATTN` | 23.1 | 22.3 | 3.71 | 484 |
| `ROCM_OCTAVE` | 22.2 | 23.2 | 3.68 | 781 |

- **总时间：**`ROCM_ATTN` 用时 48.2 分钟，是其他四个后端（21.7 到 23.1 分钟）的 2.1 到 2.2 倍。
- **中位 TTFT：**从 `ROCM_AITER_UNIFIED_ATTN` 的 484 ms 到 `ROCM_OCTAVE` 的 781 ms。

### 6.4 等量 KV 显存下的 Octave 容量

在每台机器上，我们给 `octave_k3v4` 和参考格式相同的 KV 显存预算：

- **预算：**`--kv-cache-memory-bytes 8589934592`（每 GPU 8 GiB）。
- **格式：**`octave_k3v4` 对参考格式（R9700 上 FP8，RX 7900 XTX 上 16-bit）。
- **场景：**`32K`，并发 1。
- **后端：**参考格式用 `ROCM_SEGMENTED_ATTN`，`octave_k3v4` 用 `ROCM_OCTAVE`。

| 机器 | 每 GPU KV 预算 | 参考：KV token 数 | `octave_k3v4`：KV token 数 | 能容纳的 65,536-token 请求数，参考 → `octave_k3v4` |
| --- | --- | --- | --- | --- |
| 2× R9700 | 8 GiB | 486,422（FP8） | 903,850 | 7.42 → 13.79 |
| 2× RX 7900 XTX | 8 GiB | 251,597（16-bit） | 903,850 | 3.84 → 13.79 |

token 数和请求数来自 vLLM 启动日志。在相同显存中：

- **R9700：**`octave_k3v4` 容纳的 token 数是 FP8 的 1.86 倍。
- **RX 7900 XTX：**`octave_k3v4` 容纳的 token 数是 16-bit 缓存的 3.59 倍。

这些比率低于每 token 字节数的比率（512 / 248 = 2.06 和 1,024 / 248 = 4.13），原因有二：

- **固定大小的状态：**每个请求还要为全注意力之外的模型层持有固定大小的状态，该状态在 Octave 下大小不变。
- **整请求与整页：**vLLM 以整份 65,536-token 请求计数，且每个请求占用整数个 KV 页（`octave_k3v4` 下每页 3,264 token，65,536 token 需 21 页）。

在此预算下，`32K`、并发 1 的速度很接近。TPOT 差异在 R9700 上为 0.8 ms，在 RX 7900 XTX 上为 0.2 ms：

- **R9700：**`octave_k3v4` TPOT 38.9 ms 对 FP8 的 38.1 ms，TTFT 9.6 s 对 10.4 s。
- **RX 7900 XTX：**`octave_k3v4` TPOT 19.4 ms 对 16-bit 缓存的 19.2 ms，TTFT 19.2 s 对 19.0 s。

---

## 7. 总结与如何运行

**切分历史：**单请求解码受限于 work group 太少，切分解决了这个问题。

- **原因：**`ROCM_ATTN` 在 R9700 上每 GPU 启动 2 个 work group，因此最多 64 个 CU 中的 4 个在工作。会切分的后端在那里启动 64 到 512 个 work group。
- **注意力：**`32K`、并发 1 下每层，R9700 上解码注意力在 `ROCM_ATTN` 下花 4.37 ms，在 `TRITON_ATTN`、`ROCM_SEGMENTED_ATTN`、`ROCM_AITER_UNIFIED_ATTN` 和 `ROCM_OCTAVE` 下为 0.070 到 0.299 ms。
- **TPOT：**同样的四个后端在 R9700 上为 38.0 到 42.4 ms 对 `ROCM_ATTN` 的 108.4 ms，在 RX 7900 XTX 上为 18.6 到 19.7 对 93.2 ms。在 Strix Halo 上，`TRITON_ATTN`、`ROCM_SEGMENTED_ATTN`、`ROCM_AITER_UNIFIED_ATTN` 和 `ROCM_RDNA_ATTN` 为 82.1 到 103.0 对 137.1 ms。
- **验证：**在 R9700 上，trace 到的注意力时间解释了 70.3 ms 差距中的 68.4 ms。

**共享 KV 读取：**在用 `ROCM_SEGMENTED_ATTN` 预填充内核做的实验中，为六个查询头只读取每个 KV 头一次，在 8,192-token 分块下节省预填充内核时间的 1 到 10%。在 16-token 分块下，不共享的内核耗时为 1.37 到 3.14 倍。

**压缩 KV 缓存：**每 GPU 8 GiB KV 显存下，使用 `octave_k3v4` 的 `ROCM_OCTAVE` 容纳的 token 数在 R9700 上是 FP8 的 1.86 倍，在 RX 7900 XTX 上是 16-bit 缓存的 3.59 倍。在 `32K`、并发 1 下，其 TPOT 与参考格式相差不超过 0.8 ms。

在会切分的后端中，`32K`、并发 1 的 TPOT 跨度在 R9700 上为 4.4 ms，在 RX 7900 XTX 上为 1.1 ms，在 Strix Halo 上为 20.9 ms。

没有哪个后端在所有场景中都领先：在每台机器上，TPOT 最低、TTFT 最短或吞吐最高的后端都随提示词长度和并发而变。部署之前，请用你自己的提示词长度、并发和硬件测量候选后端。

### 可直接复制的 `vllm serve` 命令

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

## 致谢

- **特别感谢：**[Jun Kang Chow](https://github.com/junkang1991)、[Pin Siang Tan](https://github.com/tanpinsiang)、[Ye Hur Cheung](https://github.com/vllmellm)、[Geramy Loveless](https://github.com/Geramy)、Mei Ling Leung、[Hongxia Yang](https://github.com/hongxiayang)、[Chuan (Richard) Li](https://github.com/ChuanLi1101) 和 [Peng Sun](https://github.com/sunway513)。
- **GPU 硬件：**感谢 [Nextify](https://www.nextifynow.com/) 提供 AMD Radeon AI PRO R9700 GPU 服务器。
- **Octave KV 与 Radeon 技术栈：**
  - [Neurothic.io](https://www.linkedin.com/company/neurothic-io/) 与 [In Cloud Solutions](https://www.linkedin.com/company/incloud-solutions/) 的 [Miguel Ángel Hidalgo Mora](https://github.com/JartX) 创建了 Octave KV（PR `#59774`），并与 [Douglas Lehr](https://github.com/dllehr-amd) 合著了 AMD 的 ROCm Octave KV 博客。
  - [Embedded LLM](https://www.linkedin.com/company/embedded-llm/) 的 [Yutthana Boonpalit](https://github.com/wildwestoat) 完成了 Strix Halo PR `#65696`。
  - [Embedded LLM](https://www.linkedin.com/company/embedded-llm/) 的 [Tun Jian Tan](https://github.com/tjtanaa) 和 [Jeff Aw](https://github.com/big-yellow-duck) 落地并维护 Radeon Octave 技术栈与 RDNA 4 支持。
- **其他 AMD ROCm（`TheRock`、`AITER`、`FlyDSL`、`rocm-libraries`）、vLLM 与 Radeon 贡献者：**[Robert Esclapez](https://github.com/roberteg16)、[Jipeng Li](https://github.com/lijipeng787)、[nemanjaudovic](https://github.com/nemanjaudovic)、[Zohaib Moti](https://github.com/zohaibm-amd)、[Micah Williamson](https://github.com/micah-wil)、[Matthias Gehre](https://github.com/mgehre-amd)、[Andreas Karatzas](https://github.com/AndreasKaratzas) 和 [James E T Smith](https://github.com/jamesETsmith)。
- **开源模型与量化：**Qwen 和 [David Birks](https://github.com/dbirks)。

---

## 附录：我们的测量方法

展开机器、配置与完整结果

| 机器 | GPU 与显存 | 主机 CPU / RAM | 操作系统与内核 |
| --- | --- | --- | --- |
| **2× R9700** | 2× Radeon AI PRO R9700（gfx1201，32 GB，各 64 CU） | Xeon w7-3565X，251.3 GiB | Fedora 45，Linux `7.3.6` |
| **2× RX 7900 XTX** | 2× Radeon RX 7900 XTX（gfx1100，24 GB，各 96 CU） | Ryzen 7 9700X，61.4 GiB | Ubuntu 26.04.1，Linux `7.0.0` |
| **Strix Halo** | Radeon 8060S（gfx1151，40 CU，统一内存） | Ryzen AI Max+ 395，124.9 GiB | Fedora 44，Linux `7.2.13` |

- **镜像与版本：**`vllm/vllm-openai-rocm:nightly`，索引摘要 `sha256:46ec9cdee83e7dc01e7557d38f3e1923e149c93bd968446f8d3abf0c1de002c1`（amd64 manifest `sha256:b95fb88d…`）；vLLM `0.35.0rc1.dev342+gc0e35334b`；PyTorch `2.14.0+rocm10.1.0`，HIP `7.16.26385`，Triton `3.8.0+git669b31ac`，amd-aiter `0.1.30.post2`。所有主要服务器基准、逐后端 trace、代码引用和行号都指向这一镜像，三台机器保持不变（被引用为 [[12](#src-12)] 的硬件与配置测量使用较早的镜像 `vLLM 0.35.0rc1.dev208+g9bf392079`）。Strix Halo 的 `ROCM_OCTAVE` 支持（[PR #65696](https://github.com/vllm-project/vllm/pull/65696)）在提交 `c0e35334` 之后合并，因此本文的 `ROCM_OCTAVE` 结果只覆盖 R9700 和 RX 7900 XTX；有 Strix Halo 的读者可以用更新的镜像尝试 `ROCM_OCTAVE`。后续版本可能表现不同 [[2](#src-2)][[3](#src-3)]。
- **模型：**`Qwen/Qwen3.8-27B-FP8` @ `c3a462cc`；`dbirks/Qwen3.8-27B-W4A16-AutoRound` @ `1f05c441`（compressed-tensors，group size 128，对称）。
- **服务器标志：**所有机器：`--max-model-len 65536 --max-num-seqs 8 --max-num-batched-tokens 8192 --load-format safetensors --kernel-config.enable_rocm_segmented_attn_autotune=False`（最后一个标志重复默认值），并固定模型版本。R9700：`--tensor-parallel-size 2 --gpu-memory-utilization 0.92 --kv-cache-dtype fp8`。RX 7900 XTX：`--tensor-parallel-size 2 --gpu-memory-utilization 0.9`，16-bit KV 缓存。Strix Halo：`--tensor-parallel-size 1 --gpu-memory-utilization 0.8`，16-bit KV 缓存。随机提示词、trace 和容量运行关闭前缀缓存，GuideLLM 和 agent 回放开启。GuideLLM 和 agent 回放服务器还传 `--enable-auto-tool-choice --tool-call-parser qwen3_xml --reasoning-parser qwen3 --mm-encoder-tp-mode data`。容量运行加 `--kv-cache-memory-bytes 8589934592`。
- **随机提示词：**每个场景 4 个预热和 32 个测量请求，运行一次，`256` 个输出 token，temperature 0，`--ignore-eos`。预热和健康探测不计入。数值为单次运行结果。种子 `20260715`。
- **GuideLLM：**`0.7.3`，种子 `20260715`，八轮，每轮 `2,048` 个新提示词 token 和 `512` 个输出 token，并发 1 和 8。
- **Agent 回放：**`agentperf-local` 0.3.4，套件 `agentperf-local-attached`（摘要 `sha256:7d9b1dae…`），来自八个任务的 168 轮，逐个运行，65,536-token 上下文，temperature 0.7，top-p 0.8，top-k 20，精确的录制输出长度，工具调用不执行，前缀缓存开启且每次运行独立缓存命名空间，仅 R9700。
- **后端检查：**只有当某后端在该机器上运行自己的内核时才纳入其结果，本文中每个后端与机器的组合都通过。每次运行中，服务器都选择了所请求的后端。在 Strix Halo 上，`ROCM_RDNA_ATTN` 用自己的内核处理每一次预填充和解码调用，KV 页为 784 token。`ROCM_OCTAVE` 在 R9700 和 RX 7900 XTX 上运行其原生内核。
- **内核 trace：**在预热后的 `32K` 并发 1 运行上执行 `rocprofv3 --kernel-trace`；端到端数字来自不带分析器的独立运行。
- **共享隔离：**直接调用 `ROCM_SEGMENTED_ATTN` 内核，打包（`G = 6`）对不打包（`G = 1`），两者 tile 设置相同，五次预热和十次 GPU 事件计时的中位数，输出经核对一致；在主镜像内、空闲 GPU 上运行。硬件缓存计数器无法用于这项检查：在较早的配置镜像下，`rocprofv3 --pmc` 加 `FETCH_SIZE` 在 gfx1100 上中止 [[12](#src-12)]，因此该检查依赖计时。
- **内存带宽探测：**512 MiB FP32 HIP 读取与拷贝测试，大于 Infinity Cache；每台机器测一次，独立于 vLLM 镜像 [[12](#src-12)]。
- **启动探测：**在双 GPU 机器上每次服务器启动后，发五个 2K 并发 1 的请求；如果 TPOT 比该后端第一次探测高约 20 ms，则重启服务器。在用于早期运行的虚拟化 R9700 主机上，某些启动会让每步多花约 35 ms，因为小内核每次至少约 19.7 µs [[12](#src-12)]。探测不计入结果。本文中没有服务器在启动探测后需要重启。
- **Segmented autotune：**所有运行中关闭。这里使用的两个镜像中关闭都是默认（结果镜像 `vllm 0.35.0rc1.dev342+gc0e35334b`，配置测量镜像 `dev208+g9bf392079`）。在配置镜像的 RX 7900 XTX 上，打开它使启动时间从 97 s 增至 589 s（+492 s），而稳态 32K TPOT 不变（关闭 → 打开：19.18 → 19.12 ms）[[12](#src-12)]。
- **完整随机提示词矩阵：**下表列出每台机器上的全部场景：五个后端、两种提示词长度（2K 和 32K）、四个并发（1、2、4 和 8）。每个单元格为 TPOT（ms）/ TTFT（s）/ 输出吞吐（tok/s）。Strix Halo 用 `ROCM_RDNA_ATTN` 替代 `ROCM_OCTAVE`。

**2× R9700（gfx1201）**

| 后端 | 提示词 | 并发 1 | 并发 2 | 并发 4 | 并发 8 |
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

**2× RX 7900 XTX（gfx1100）**

| 后端 | 提示词 | 并发 1 | 并发 2 | 并发 4 | 并发 8 |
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

**Strix Halo（gfx1151）**

| 后端 | 提示词 | 并发 1 | 并发 2 | 并发 4 | 并发 8 |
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

## 来源

展开全部 13 条来源

1. **ROCm 博客（2026-12-04）：**[*Octave KV: A Native 3-bit KV Cache for AMD GPUs in vLLM*](https://rocm.blogs.amd.com/software-tools-optimization/octave-kv/README.html)。
2. **上游 `vllm-project/vllm`** @ `c0e35334`：`vllm/platforms/rocm.py`、`vllm/config/cache.py`、`vllm/v1/attention/ops/segmented_attention.py`、`segmented_attention_config.py`、`rocm_segmented_attn.py`、`rocm_rdna_attn.py`、`csrc/rocm/rdna_decode_attn.cu`、`csrc/rocm/rdna_prefill_attn.cu`、`vllm/v1/attention/ops/rocm_octave.py`、`csrc/attention/octave_format.cuh`、`octave_prefill_rdna3.cu`、`octave_rdna4/prefill.hip`、`octave_rdna4/prefix.hip`。
3. **上游 `ROCm/aiter`** @ `0.1.30.post2`：`aiter/ops/triton/attention/unified_attention.py`、`unified_attention_utils.py`、`configs/aiter/gfx1201/DEFAULT.json`。
4. **[vLLM PR #60418](https://github.com/vllm-project/vllm/pull/60418)（`@nemanjaudovic`，`2026-11-03` 合并）：**调优的 `TRITON_ATTN` 配置；在 gfx1100 和 gfx1201 上 `TRITON_ATTN` 排在 `ROCM_ATTN` 之前。
5. **[vLLM PR #69521](https://github.com/vllm-project/vllm/pull/69521)（`@lijipeng787`，`2026-12-03` 合并）：**`kernel_paged_attention_2d` 中面向宽头的 gfx115x 16-token tile。
6. **[vLLM PR #67445](https://github.com/vllm-project/vllm/pull/67445)（`@roberteg16`）：**在 `gfx1150..gfx1153` 上启用 `ROCM_RDNA_ATTN` 并在 gfx115x 上设为默认优先级。截至 2026-12-08 处于打开状态。
7. **[vLLM PR #59132](https://github.com/vllm-project/vllm/pull/59132)（`@big-yellow-duck`，`2026-10-06` 合并）：**面向 RDNA 3、RDNA 3.5 和 RDNA 4 的 `ROCM_SEGMENTED_ATTN`。切分与合并代码：`vllm/v1/attention/ops/segmented_attention.py`，第 374–398 和 429–436 行。
8. **[vLLM PR #63383](https://github.com/vllm-project/vllm/pull/63383)（`@roberteg16`，`2026-11-11` 合并）：**gfx1151 的 `ROCM_RDNA_ATTN` 单次启动解码注意力（与 [PR #67344](https://github.com/vllm-project/vllm/pull/67344)，`@zohaibm-amd`，16-token KV 块）。
9. **[vLLM PR #59774](https://github.com/vllm-project/vllm/pull/59774)（`@JartX`，`2026-10-26` 合并）：**原生 3-bit `ROCM_OCTAVE` KV 缓存（RDNA 3，gfx1100）。
10. **[vLLM PR #67844](https://github.com/vllm-project/vllm/pull/67844)（`@big-yellow-duck`，`2026-11-29` 合并）与 [PR #70859](https://github.com/vllm-project/vllm/pull/70859)（`@micah-wil`，`2026-11-30` 合并）：**RDNA 4 上的原生 `ROCM_OCTAVE` 及一个构建修复。
11. **[vLLM PR #65696](https://github.com/vllm-project/vllm/pull/65696)（`@wildwestoat`，`2026-12-06` 合并）：**Strix Halo（gfx1151）上的原生 `ROCM_OCTAVE`；在本文使用的镜像之后合并。
12. **硬件与配置测量（`vllm 0.35.0rc1.dev208+g9bf392079`，`sha256:bb3c4f05…`，2026-12-06/07）：**三台机器的内存带宽探测、segmented autotune 启动计时、`rocprofv3 --pmc` 计数器检查和 R9700 慢启动分析。与主要结果的镜像不同；这里仅用于方法、硬件带宽和配置选择。
13. **AMD HIP 文档：**[*CU mode vs WGP mode*](https://rocm.docs.amd.com/projects/HIP/en/develop/how-to/hip_rtc.html#cu-mode-vs-wgp-mode)。在 RDNA GPU 上，一个 work group 运行在一个 CU（CU 模式）或一对 CU（WGP 模式）上。

*AMD、AMD 箭头标志、Radeon、RDNA、Ryzen、ROCm、Infinity Cache 及其组合是 Advanced Micro Devices, Inc. 的商标。本出版物中使用的其他产品名称仅用于识别目的，可能是其各自公司的商标。*
