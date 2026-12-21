---
title: "Paged Experts：在 SGLang 中服务超出 GPU 显存容量的 MoE 模型"
title_en: "Paged Experts: Serving MoE Models Larger Than Your GPU in SGLang"
author: "Jan Schalkamp (bitside), Xiaoyu Zhang (RadixArk), SGLang Team"
date: "December 2, 2026"
source: https://lmsys.org/blog/2026-12-02-paged-experts/
translated: 2026-12-21
previewImg: /images/blog/sglang-paged-experts/cover.png
type: blog
---

# Paged Experts：在 SGLang 中服务超出 GPU 显存容量的 MoE 模型

> 原文：[Paged Experts: Serving MoE Models Larger Than Your GPU in SGLang](https://lmsys.org/blog/2026-12-02-paged-experts/) · LMSYS Blog · Jan Schalkamp (bitside), Xiaoyu Zhang (RadixArk), SGLang Team

Jan Schalkamp (bitside), Xiaoyu Zhang (RadixArk), SGLang 团队 2026 年 12 月 2 日

本页目录

- [1. 核心思路：把 GPU 显存当作专家的缓存](#1-核心思路把-gpu-显存当作专家的缓存)
- [2. 性能结果](#2-性能结果)
- [3. 为什么有效](#3-为什么有效)
- [3.1 一个 token 只读取少数几个专家，并不断复用它们](#31-一个-token-只读取少数几个专家并不断复用它们)
- [3.2 一个解码步骤本质上是一个字节问题](#32-一个解码步骤本质上是一个字节问题)
- [3.3 链路比 VRAM 慢 16 倍，所以只有未被读取的权重才能离开 GPU](#33-链路比-vram-慢-16-倍所以只有未被读取的权重才能离开-gpu)
- [4. 基本构件](#4-基本构件)
- [4.1 每个专家有两个存放位置](#41-每个专家有两个存放位置)
- [4.2 MoE 内核始终不知情](#42-moe-内核始终不知情)
- [4.3 在 GPU 上、在图内完成决策与复制](#43-在-gpu-上在图内完成决策与复制)
- [4.4 大于 K 的步骤：波次](#44-大于-k-的步骤波次)
- [4.5 NVMe 上的第三层级](#45-nvme-上的第三层级)
- [5. 试用](#5-试用)
- [6. 我们如何测量](#6-我们如何测量)

专家混合（Mixture-of-Experts, MoE）模型如今是开源权重 LLM 的一种流行形态，而它们的大部分参数都是专家。一个 token 在每一层只使用 `E` 个专家中的 `top_k` 个，但每个专家都必须放在 GPU 能够快速访问的地方，而消费级 GPU 的 VRAM 只有 8–16 GB：4-bit 的 Qwen3-30B-A3B 为 17 GB，其 FP8 版本为 31 GB，NVFP4 的 Qwen3-Next-80B-A3B 约为 48 GB。

**Paged Experts** 让 SGLang 只把 MoE 模型的一部分专家保留在 GPU 显存中，其余放在主机内存中，而每个专家仍在 GPU 上计算。这使得以前装不下的模型得以服务，并且把专家占用的 VRAM 变成可以取舍的东西：可以让给 KV 缓存以换取更长的上下文或更多的并发请求，也可以花在一个更大、精度更高的 checkpoint 上。该功能已合并进 SGLang main 分支，通过一个 flag `--enable-paged-experts` 启用。

**TL;DR**

- **运行显存装不下的 MoE 模型。** 在 16 GB 的 RTX 5070 Ti 上，Qwen3-Next-80B-A3B NVFP4（48 GB）在专家位于主机内存时解码速度为 **116 tok/s**；在主机内存之后再接一块 NVMe 盘时，DeepSeek-V4-Flash（167 GB）在同一张显卡、62 GB 内存的配置下以 13.0 tok/s 运行。
- **它带来新的取舍。** 即使模型能够装进 VRAM，也可以用 Paged Experts 限制专家数量，从而腾出 VRAM，用于例如更长的上下文或更多的并发请求。
- **工作原理。** 每个 MoE 层把 K 个专家保留在 GPU 上，并把全部专家保留在锁页（pinned）主机内存中。在该层运行之前，GPU 将被路由到的专家与常驻专家进行比对，把缺失的专家复制进来并替换最久未使用的专家，这一切都在解码步骤的 CUDA 图（CUDA Graph）内完成。
- **有效的原因。** 一个 token 每层只读取少数几个专家，并且连续的 token 会不断回到同一批专家：在 128 个专家中常驻 91 个时，当 token 到达该层时有 0.8 % 的被路由专家不在 GPU 上。而且解码步骤中除这些复制之外的一切，已经以 GPU 读取其权重的极限速度运行。

## 1. 核心思路：把 GPU 显存当作专家的缓存

以 Qwen3-30B-A3B 的一个 MoE 层为例：它有 128 个专家，每个 token 使用其中 8 个。在 16 GB 的显卡上，128 个专家无法与注意力部分和 KV 缓存放在一起，但 91 个可以。Paged Experts 把这 91 个专家保留在 GPU 上的**槽位**（slot）中（即*常驻*专家），并把全部 128 个专家保留在位于锁页内存中的**主机存储**（host store）里。路由器并不知情：它仍然在全部 128 个专家上进行路由。在该层运行之前，一个小的 *decide*（决策）内核会检查路由器选出的 8 个专家与槽位的对应情况：常驻专家就在原位被使用，缺失的专家则通过 PCIe **复制**到最久未使用的专家的槽位中，然后该层自己的融合 MoE（fused-MoE）内核基于这些槽位运行。在 K = 91 时，0.8 % 的被路由专家未命中。

如果这听起来像虚拟内存，那正是有意为之。专家是一块固定大小的权重，token 要么整个读取、要么完全不读，这使它天然就是一个页；未命中就是一次缺页，而分页只决定专家在 GPU 读取它时位于何处，从不决定哪些专家运行。有两点与操作系统不同：GPU 自己处理缺页，并且是在解码步骤的 CUDA 图内处理；而且从不在 CPU 上计算任何东西：页总是被送到 GPU。当主机内存用尽时，同一套方案再向下延伸一个层级，在主机存储之后放一块 NVMe 盘（见 4.5 节）。

![解码步骤中的一个 MoE 层：路由器、decide 内核、只把未命中的专家从锁页主机内存搬入 K 个槽位的 copy 内核，以及基于槽位运行的融合 MoE 内核，全部位于 CUDA 图内](/images/blog/sglang-paged-experts/architecture.svg)

**图 1：** 一个 MoE 层，一个解码步骤。蓝框内的一切都在 GPU 上、在解码 CUDA 图内运行。

**它能带来什么。** 没有分页时，每一层的每个专家都必须放在 VRAM 里，而专家会占掉其中大部分。有了分页，常驻多少个专家是一个可选项，它们没有用到的 VRAM 可以另作他用：让给 KV 缓存以换取更长的上下文或更多的并发请求，或者用在一个更大、精度更高的 checkpoint 上。在 Qwen3-30B GPTQ 上，10,240 token 的 KV 缓存下 128 个专家中有 K = 91 个常驻（241.5 tok/s），模型完整的 40,960 token 上下文下 K = 62（218.3 tok/s），四个 16,384 token 的请求下 K = 44（183.1 tok/s）。SGLang 在分配好你要求的 KV 缓存之后，根据剩余显存来选取 K。作为代价，分页需要主机内存中有每个专家的一份副本（Qwen3-30B GPTQ 为 13.9 GiB，Qwen3-Next-80B NVFP4 为 40.5 GiB），或者用一块 NVMe 盘存放其余部分。

![Qwen3-30B-A3B GPTQ-Int4 在 RTX 5070 Ti 16 GB 上的解码 tok/s 与所保留 KV 缓存的关系：10,240 token 时 K 91，241.5 tok/s；16,384 token 时 K 84，238.3；40,960 token 时 K 62，218.3；65,536 token 时 K 44，183.1](/images/blog/sglang-paged-experts/tradeoff.svg)

**图 2：** KV 缓存没有占用的 VRAM 用来存放专家。上下文越长，常驻专家越少，解码越慢。

## 2. 性能结果

一台台式机（RTX 5070 Ti 16 GB、PCIe 5.0、62 GB 内存、一块 PCIe 5.0 NVMe 盘）和一台笔记本（RTX 4070 Laptop 8 GB、WSL2 下 54 GB 内存）。笔记本的 GPU 连接在 PCIe 4.0 x8 上，而不是台式机的 5.0 x16：其所在行应作为一个链路较慢的数据点来解读。解码在预热之后一次处理一个请求，K 自动选取，内存层级（RAM tier）各行保留 10,240 token 的 KV 缓存。`a / b` 表示同一配置的两次运行。首 token 延迟（TTFT）为短 ShareGPT 提示词以及约 1,470 token 的自然、非重复提示词下的中位数；台式机的磁盘层级（disk tier）各行仅用长提示词测量。完整设置见第 6 节。

| 模型（大小） | GPU | GPU 上的 K（共 E 个专家） | 专家占用的主机内存 | 解码 tok/s，1 个请求 | TTFT p50，短提示词 | TTFT p50，约 1.5k token 提示词 |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen3-30B-A3B GPTQ-Int4 (17 GB) | 16 GB 台式机 | 128 个中的 91 个 | 13.9 GiB | **241.5** | 43 ms | 259 ms |
| gpt-oss-20b MXFP4 (14 GB) | 16 GB 台式机 | 32 个中的 28 个 | 10.3 GiB | **173.5** | 38 ms | 200 ms |
| Qwen3-Next-80B-A3B NVFP4 (48 GB) | 16 GB 台式机 | 512 个中的 99 个 | 40.5 GiB | **116.2** | 191 ms | 687 ms |
| Qwen3-30B-A3B FP8 (31 GB) | 16 GB 台式机 | 128 个中的 44 个 | 27.0 GiB | **113.0** | 191 ms | 398 ms |
| DeepSeek-V4-Flash-0731 (167 GB) | 16 GB 台式机 | 256 个中的 8 个 | 45 GiB + NVMe | **13.0 / 13.0** | – | 8.88 / 8.91 s |
| Qwen3.8-Flash-Next-FP8 (186 GB) | 16 GB 台式机 | 512 个中的 10 个 | 36 GiB + NVMe | **14.9 / 14.9** | – | 7.40 / 7.41 s |
| Qwen3-Next-80B-A3B NVFP4 (48 GB) | 8 GB 笔记本 | 512 个中的 17 个 | 18 GiB + NVMe | **16.2 / 16.5** | 1.35 s | 4.56 / 4.72 s |

分页不会改变模型计算的内容：4.2 节表明分页层与未分页层逐位相同。在此之上，GSM8K 作为一道合理性检查（关闭 thinking 模式）：在全部 1,319 道题上（一个标准误约为 0.6 个百分点），Qwen3-30B GPTQ 为 0.938，其 FP8 版本为 0.951，Qwen3-Next 为 0.954，gpt-oss-20b 为 0.950；在 200 道题上（约 1.4 个百分点），DeepSeek-V4-Flash 为 0.98，Qwen3.8 为 0.965。第 1 节展示了更长上下文的代价。

![RTX 5070 Ti 16 GB 上单请求的解码 tok/s：Qwen3-30B-A3B GPTQ-Int4 241.5，gpt-oss-20b 173.5，Qwen3-Next-80B-A3B NVFP4 116.2，Qwen3-30B-A3B FP8 113.0](/images/blog/sglang-paged-experts/decode-speed.svg)

**图 3：** 16 GB GPU 上单请求的解码速度，K 自动选取。

在表格的设置下，这些模型没有一个能以全部专家常驻的方式运行。最小的 gpt-oss-20b（14 GB）仅权重就需要至少 0.92 的 `--mem-fraction-static`；在 0.95 下，配合同样的 10,240 token KV 缓存，它确实能以全部专家常驻的方式运行，解码速度为 179.4 tok/s。在同一设置下启用分页，它在 GPU 上保留 32 个专家中的 31 个，解码速度为 176.8 tok/s，慢 1.5 %。

## 3. 为什么有效

三个事实让专家分页变得可行，而每一个事实都决定了第 4 节设计中的一部分。

### 3.1 一个 token 只读取少数几个专家，并不断复用它们

Qwen3-30B-A3B 的 48 个 MoE 层中每一层都有 128 个专家；在 GPTQ-Int4 下它们占用 13.9 GiB，相当于 16 GB 显卡的全部可用 VRAM。但每个 token 在每一层只被路由到 128 个专家中的 8 个：它只读取这 13.9 GiB 中的 0.87 GiB。

而连续的 token 会不断回到同一批专家。如果路由是均匀的，一个被路由到的专家未命中槽位的概率为 1 − K/E；实测的路由未命中要少得多。我们把均匀未命中率 ÷ 实测未命中率称为*集中因子*（concentration factor；按第 2 节的 K、在关闭预复制（pre-copy）时于 3.2 节所追踪的请求上测得，图 4 展示了预复制把其中多大一部分移出了关键路径）：

| 模型，E 中的 K | 每个被路由专家的未命中率 | 均匀路由 1 − K/E | 集中因子 |
| --- | --- | --- | --- |
| Qwen3-30B GPTQ，128 个中的 91 个 | 0.80 % | 28.9 % | 36x |
| Qwen3-30B FP8，128 个中的 44 个 | 9.9 % | 65.6 % | 6.6x |
| Qwen3-Next-80B NVFP4，512 个中的 99 个 (top-10) | 12.4 % | 80.7 % | 6.5x |

集中因子在缓存相对于 E 较大时最高：小缓存容纳的是热门的头部，而尾部则很宽。

![未命中 GPU 的被路由专家占比随 K 的变化，main 分支上预复制已开启。Qwen3-30B GPTQ（128 个专家）：K 16 时预复制前为 41.1 %，按需复制为 16.0 %；K 92 时为 0.7 % 和 0.4 %。Qwen3-Next-80B NVFP4（512 个专家）：K 20 时为 40.9 % 和 20.4 %，K 100 时为 13.2 % 和 5.4 %。均匀路由 1 - K/E 远高于两者。](/images/blog/sglang-paged-experts/ksweep.svg)

**图 4：** 在每一个 K 下，实测路由未命中 GPU 的频率都远低于均匀路由。在 SGLang main 上，在上一层运行期间对本层预测专家的预复制把剩余未命中的一部分移出了关键路径；只有橙色的那部分仍需等待。

然而，哪些专家热门会随负载而变化。在三个散文提示词上，Qwen3-Next 每层触及了 512 个专家中的 169 个，此时由最热门专家组成的冻结集合的表现与能够自适应的缓存一样好。十二个混合提示词（散文、代码、数学、JSON、德语、法语）触及了 450 个，此时冻结集合在用它被评分的同一条 trace 上拟合时命中率损失 28 个百分点，在用其他数据拟合时损失 53 个百分点：中位数专家在 22 次访问后回归，第 99 百分位的专家则在 4,723 次访问后、当话题摆回来时回归。因此，GPU 上的专家副本必须是一个跟随负载变化的缓存，而不是一个固定的热门集合。至于使用哪种替换规则则关系不大：在 Qwen3-Next 路由、96 个常驻专家上的模拟中，LRU-2、带衰减的 LFU 和按路由器分数的平均值都与朴素 LRU 的复制次数相差不到 5 %，而多 32 个槽位能将其减少 25 %。

### 3.2 一个解码步骤本质上是一个字节问题

分页恰好增加了一项开销：复制 token 所需的、非常驻的专家。对每个 token 而言，这个开销是

```
bytes copied per token = miss rate(K) × top_k × MoE layers × bytes per expert
```

在关闭预复制、使每次复制都留在关键路径上的情况下，Qwen3-30B GPTQ 在 K = 91（共 128）时每个 token 复制 3.06 个专家（7.4 MB），即在一个 4.376 ms 的步骤中占 0.195 ms 的复制（4.5 %）；其 FP8 版本在 K = 44 时复制 38.0 个（179 MB），在一个 9.824 ms 的步骤中占 3.525 ms（36 %）。SGLang main 通过对每层预测专家的预复制（[#51279](https://github.com/sgl-project/sglang/pull/51279)）隐藏了其中一部分：相比关闭预复制，GPTQ 上解码快 2.4 %，FP8 上快 9.5 %，Qwen3-Next 上快 12.4 %。

一个步骤中的其余部分是分页无法改变的下限。我们用 CUPTI 追踪了每个模型一整个请求被捕获的 256 个解码步骤（关闭预复制），并把每个复制内核与它所复制的专家对应起来；每一部分都是实测的内核时间，而不是两个总量之差：

![关闭预复制时一个解码步骤内核时间的堆叠柱状图：Qwen3-30B GPTQ 的复制 0.195、decide 0.110、路由 GEMM 1.417、其余 2.654 ms；Qwen3-30B FP8 为 3.525、0.124、2.606、3.569 ms；Qwen3-Next-80B NVFP4 为 1.964、0.086、1.304、6.357 ms](/images/blog/sglang-paged-experts/step-split.svg)

**图 5：** 一个解码步骤，按实测内核时间拆分。只有橙色部分是分页新增的。

除复制之外的一切都已运行在 GPU 的读取下限上。Qwen3-Next 的线性注意力（GDN）投影以达到该显卡实测 843 GB/s 的 90 % 的速度读取，其 `lm_head` 达到 97 %；一个稠密 bf16 模型以其字节下限的 98.6 % 解码；Qwen3-30B GPTQ 的路由 Marlin GEMM 耗时 1.417 ms，而读取下限为 1.11 ms：一个完美的内核能节省该步骤的 7 %。剩下可以继续优化的是复制（一个步骤的 4.5–36 %）和内核之间的开销（启动、同步、小的簿记内核）。这也是为什么在较高取值处 Qwen3-30B GPTQ 的解码几乎不依赖于 K（K = 84 时 238.3 tok/s，K = 91 时 241.5 tok/s）：它的复制已经只是一个舍入误差。

本文讨论的是一次只有一个流的情形。批处理是另一种运行模式：它每个步骤只需为所有请求专家的并集付一次代价，而从一个场景得出的结果很少能套用到另一个场景。

### 3.3 链路比 VRAM 慢 16 倍，所以只有未被读取的权重才能离开 GPU

在我们的显卡上，VRAM 中的一个字节以 843 GB/s 的速度读取，而经 PCIe 5.0 传输的一个字节为 52.8 GB/s，慢 16 倍。每个 token 都要读取的权重在每个 token 上都要跨越链路，因此仅卸载一个稠密模型 6 % 的字节就会使其步骤时间翻倍。只有 token 不读取的权重才能逃过这一点，而大多数 MoE 专家恰恰如此：这就是专家分页能够奏效、而每个步骤都要复制所有被卸载权重的 `--cpu-offload-gb` 无法奏效的原因。

利用这种稀疏性的另一种方式是在 CPU 上计算被卸载的专家，此时起决定作用的是集中因子。在相同的 VRAM 下，CPU 卸载在 CPU 上计算的专家比例约为 `1 − K/E`，而分页复制的比例为 `m`；大致在满足以下条件时分页更优

```
(1 − K/E) / m   >   B_cpu / B_link
 concentration      CPU expert bandwidth / host-to-GPU copy bandwidth
```

均匀路由使左边为 1；实测路由使其为 6.5–36（3.1 节），因此这个不等式预示：只要链路速度接近内存速度，分页就获胜，PCIe 5.0 x16 相对双通道 DDR5 正是如此。本文没有测量 CPU 卸载。CPU 卸载占优的地方是短提示词的 TTFT：一次预填充（prefill）会路由到几乎每个专家，因此分页要在每个预填充块中把每个非常驻专家都复制一次，而 CPU 卸载则就地计算它的专家。

## 4. 基本构件

五个部件让这一思路得以实现。前三个对应解码步骤中的一个 MoE 层，如图 1 所示；后两个把它扩展到更大的步骤和第三个层级。

### 4.1 每个专家有两个存放位置

分页方法包装了层自身的融合 MoE 方法。在 GPU 上，该层的专家张量有 K 行而不是 E 行：这些就是槽位。在锁页主机内存中，一个主机存储保存全部 E 个专家。专家在进入主机存储之前，先经过 SGLang 自己的逐专家加载器和该格式自己的加载后处理步骤（例如 Marlin 的重排），因此主机存储中的每个专家都已经处于内核读取所需的布局中，一次未命中只是从主机内存到槽位的一次普通复制。新增一种量化格式只需一个小子类；[文档](https://docs.sglang.io/docs/advanced_features/paged_experts)列出了支持的格式。

### 4.2 MoE 内核始终不知情

路由器仍然从全部 E 个专家中选择。在该层内核运行之前，每个被路由的专家 id 都被替换为容纳它的槽位的 id，然后该层自己的融合 MoE 内核运行起来就像这一层只有 K 个专家一样。不需要新的 MoE 内核，因此每种格式和 runner 都保留自己的内核，计算也与未分页层的计算相同：对于 bf16、FP8 和 INT8 专家，分页层与未分页层逐位相同（需开启 `--enable-deterministic-inference`，未分页层本身也需要它才可复现）。Marlin 的 MoE 内核在 SM90 及更新的架构上无论是否分页都不能在多次运行间复现，因此对于 Marlin 格式，我们改为检查字节：在一个测试构建中，每一步之后都把每个槽位与主机存储比对（83,850 次检查中 0 次不匹配），再加上 GSM8K。

### 4.3 在 GPU 上、在图内完成决策与复制

分页层在 MoE 内核之前增加了两个小内核，这么小的内核在 GPU 上运行很便宜，但从 CPU 上逐个启动却很昂贵。因此在解码时两者都在 GPU 上运行，并与该层的其余部分一起被捕获到解码步骤的 CUDA 图中：

- **decide** 将被路由的专家与槽位进行匹配：常驻专家保留其槽位，每个缺失的专家占用该步骤本身不需要的最久未使用的槽位。它写出复制列表以及 MoE 内核要读取的槽位 id。
- **copy** 把列出的专家从主机内存搬入它们的槽位，由 GPU 直接读取锁页主机内存。它从 GPU 显存中读取要复制的专家数量，因此图的每次重放都恰好复制其自身 decide 所选中的内容，CPU 从不需要等待决策。

这覆盖了被路由专家能装进槽位的每一个解码步骤，最多支持 `K // top_k` 个并发请求。一旦 CPU 不再参与，剩下的问题就是每层的内核数量：让 decide 同时写出 MoE 内核的输入（而不是用一个单独的重映射步骤），把一个分页层的图从 21 个节点减少到 10 个，并在 Qwen3-30B GPTQ 上带来了 +10.3 % 的解码速度提升（[#46457](https://github.com/sgl-project/sglang/pull/46457)）。

### 4.4 大于 K 的步骤：波次

一个预填充块，或者超过 `K // top_k` 个请求的解码批次，会路由到比槽位数量更多的不同专家。这样的步骤以每波最多 K 个专家的**波次**（wave）运行，由 CPU 规划；在 SGLang 的预填充 CUDA 图下，分页层在已捕获的区段之间以未捕获的方式运行，两条路径共享同一份 LRU 状态。每一波的内核调用都会返回每个被路由的 (token, expert) 输出，已按其路由器权重加权，但尚未对该 token 的各专家求最终的和；所有波次写入同一个缓冲区，求和在最后只执行一次。因此结果不依赖于专家是如何划分成波次的。

### 4.5 NVMe 上的第三层级

内存层级要求每个专家都在锁页主机内存中。DeepSeek-V4-Flash 是一个 167 GB 的 checkpoint，其被路由的专家占 137.1 GiB；在我们 62 GB 内存的机器上，大约有 45 GiB 可以在服务其余部分之外被锁页。磁盘层级（[#49195](https://github.com/sgl-project/sglang/pull/49195)）为每一层提供三个层级：K 个专家在 GPU 槽位中，R 个在锁页的**主机行**（host row）中，全部专家都在 NVMe 盘上的一个文件中，该文件在首次启动时按内核的布局一次性写入。只存在于磁盘上的专家通过一次直接（`O_DIRECT`）读取进入主机行，然后像任何其他未命中一样被复制到它的槽位中。

![DeepSeek-V4-Flash 一个 MoE 层的三个层级：256 个专家中的 8 个在 GPU 槽位中，71 个在锁页主机行中，全部 256 个在 NVMe 盘上的一个文件中；未命中时通过一次 O_DIRECT 读取和一次经 PCIe 的复制向上移动，不回写任何内容](/images/blog/sglang-paged-experts/tiers.svg)

**图 6：** DeepSeek-V4-Flash 在配有 62 GB 内存的 16 GB GPU 上的磁盘层级。

三条经验塑造了它的设计：

- **永不回写。** 主机存储保留每个专家，因此被逐出的槽位只是被直接覆盖。磁盘层级的第一版把每个专家只保留在恰好一个层级中，于是每次复制都是一次交换，会把被逐出的专家送回主机内存；两个方向共享主机 DRAM（合计约 62 GB/s），交换在一个 90.6 ms 的 GPU 步骤中占了 57.7 ms。让主机行保留自己的副本（文件中始终有每个专家）之后，每次移动都变成了单向：**解码速度 +24.9 %**（13.75 tok/s 对比 11.01 tok/s，后者是未启用该改动时两次运行的平均值），代价是磁盘读取多 18 %。这是该改动合入时在 K = 9 下测得的；main 分支在这台机器上选取 K = 8，解码速度为 13.0 tok/s（第 2 节）。
- **让 CPU 不参与步骤，即使是磁盘读取也是如此。** GPU 上的一个规划内核标记出哪些专家只在磁盘上；一个主机线程在该层的其他复制运行时读取它们，被捕获的图在该层处等待，直到它们进入各自的槽位。在 PCIe 5.0 盘上，这比重新播放该步骤快 33 %。
- **预填充会读取整个层级。** 一个几百 token 的提示词就已经会路由到每一层的几乎每个专家，因此一次预填充会读取几乎整个层级（在 DeepSeek-V4 上，这类提示词之一约读取 93 GB），而 TTFT 就是这次按磁盘速度（此处约 11 GB/s）读取的耗时：对于一个自然的约 1.5k token 提示词为 8.88 / 8.91 s。分块预填充会为每个块重新读取该层级，因此该配置方案对每个提示词只使用一个块。

## 5. 试用

最简启动方式：

```
python -m sglang.launch_server \
  --model-path Qwen/Qwen3-30B-A3B-GPTQ-Int4 \
  --enable-paged-experts
```

这会为模型完整的 40,960 token 上下文的一个请求保留 KV 缓存，在 16 GB 显卡上剩下 K = 62（218 tok/s，第 1 节）；日志会给出它选取的 K。在 Qwen3-Next 等混合模型上，除非 `--max-running-requests` 另有指定，它同样一次只运行一个请求。若要用上下文换取常驻专家，请按需设置 KV 缓存；以下是第 2 节的配置：

```
# Qwen3-30B-A3B GPTQ-Int4 (K = 91 of 128 here): 241 tok/s
python -m sglang.launch_server --model-path Qwen/Qwen3-30B-A3B-GPTQ-Int4 \
  --enable-paged-experts --paged-experts-num-resident auto \
  --context-length 4096 --max-running-requests 4 --max-total-tokens 10240 \
  --mem-fraction-static 0.88 --attention-backend triton --disable-radix-cache

# Qwen3-30B-A3B FP8 (31 GB; K = 44 of 128): 113 tok/s
python -m sglang.launch_server --model-path Qwen/Qwen3-30B-A3B-FP8 \
  --enable-paged-experts \
  --context-length 4096 --max-running-requests 4 --max-total-tokens 10240 \
  --mem-fraction-static 0.88 --attention-backend triton --disable-radix-cache

# Qwen3-Next-80B-A3B NVFP4 (48 GB, experts in host RAM; K = 99 of 512): 116 tok/s
python -m sglang.launch_server --model-path nvidia/Qwen3-Next-80B-A3B-Instruct-NVFP4 \
  --enable-paged-experts --moe-runner-backend marlin --disable-shared-experts-fusion \
  --kv-cache-dtype bf16 --disable-radix-cache \
  --context-length 4096 --max-running-requests 4 --max-total-tokens 10240 \
  --mem-fraction-static 0.88 --attention-backend triton

# gpt-oss-20b (MXFP4; K = 28 of 32): 173 tok/s
python -m sglang.launch_server --model-path openai/gpt-oss-20b \
  --enable-paged-experts --moe-runner-backend marlin \
  --context-length 4096 --max-running-requests 4 --max-total-tokens 10240 \
  --mem-fraction-static 0.88 --disable-radix-cache
```

超出主机内存容量的专家会放到磁盘层级。第 2 节的磁盘层级各行，从同一块 16 GB GPU、62 GB 内存上的 DeepSeek-V4-Flash（137 GiB 专家）开始：

```
SGLANG_OPT_FP8_WO_A_GEMM=1 python -m sglang.launch_server \
  --model-path deepseek-ai/DeepSeek-V4-Flash-0731 \
  --enable-paged-experts --paged-experts-enable-disk --paged-experts-host-memory-gb 45 \
  --moe-runner-backend marlin --mem-fraction-static 0.92 --max-running-requests 1 \
  --context-length 4096 --json-model-override-args '{"max_position_embeddings":4096}' \
  --chunked-prefill-size 4096 --swa-full-tokens-ratio 0.5 --cuda-graph-max-bs-decode 1 \
  --cuda-graph-backend-prefill disabled --disable-radix-cache

# Qwen3.8-Flash-Next-FP8 (186 GB; experts and the 51 GB per-layer embedding table on the NVMe drive)
python -m sglang.launch_server --model-path Qwen/Qwen3.8-Flash-Next-FP8 \
  --enable-paged-experts --paged-experts-enable-disk --paged-experts-host-memory-gb 36 \
  --ple-offload-embedding --ple-offload-backend file --ple-offload-dir /path/on/the/nvme/drive \
  --mem-fraction-static 0.90 --max-running-requests 1 --context-length 4096 \
  --chunked-prefill-size 4096 --cuda-graph-max-bs-decode 1 \
  --cuda-graph-backend-prefill disabled --disable-radix-cache

# Qwen3-Next-80B-A3B NVFP4 on the 8 GB laptop (54 GB of RAM under WSL2)
python -m sglang.launch_server --model-path nvidia/Qwen3-Next-80B-A3B-Instruct-NVFP4 \
  --enable-paged-experts --paged-experts-enable-disk --paged-experts-host-memory-gb 18 \
  --moe-runner-backend marlin --disable-shared-experts-fusion --kv-cache-dtype bf16 \
  --attention-backend triton --disable-radix-cache \
  --context-length 4096 --max-running-requests 1 --max-total-tokens 4096 \
  --mem-fraction-static 0.88 --cuda-graph-max-bs-decode 1 --cuda-graph-backend-prefill disabled
```

在 Qwen3-Next 上，`--disable-radix-cache` 把前缀缓存的额外状态内存让给专家：开启前缀缓存时，K 从 99 降到 85（113 tok/s）。`--attention-backend triton` 在 Qwen3-30B GPTQ 上带来 3.6 % 的提升，在其他模型上没有差别。

`SGLANG_OPT_FP8_WO_A_GEMM=1` 让 DeepSeek-V4 的 `wo_a` 在 SM120 上保持为 FP8；每个提示词一个预填充块，使每个专家只从磁盘读取一次（4.5 节）。

要求：一块 GPU（尚不支持投机解码，也不支持张量并行或专家并行）；磁盘层级需要 x86-64 主机以及每个专家为一个张量的 safetensors checkpoint。其余内容见 [Paged Experts 文档](https://docs.sglang.io/docs/advanced_features/paged_experts)。

## 6. 我们如何测量

**机器。**

|  | 台式机 | 笔记本（Dell XPS 16 9640） |
| --- | --- | --- |
| GPU | RTX 5070 Ti 16 GB (SM120), 300 W | RTX 4070 Laptop GPU 8 GB (SM89), 60 W 功耗上限 |
| GPU 链路 | PCIe 5.0 x16 | PCIe 4.0 x8 |
| CPU | AMD Ryzen 7 9800X3D (8 核) | Intel Core Ultra 9 185H |
| 内存 | 2 x 32 GB DDR5-6000, 双通道 (62 GB 可用) | 64 GB LPDDR5x-7467 (WSL2 可见 54 GB) |
| NVMe（专家缓存，磁盘层级） | Kingston FURY Renegade G5 2 TB, PCIe 5.0 x4 | SK hynix PVC10 1 TB, 经 WSL2 的虚拟磁盘 |
| 操作系统 | Ubuntu 26.04 LTS, Linux 7.0, 原生 | Windows 11 (build 26300), WSL2 2.7.8 (Linux 6.18), Ubuntu 24.04 |
| NVIDIA 驱动 | 595.91.07 (CUDA 13.2) | 621.14 (CUDA 13.5) |
| SGLang | `lmsysorg/sglang` 的 nightly-dev-cu13-20261121 镜像上的 main (1bad592d4c, 2026-11-22) | 相同 |

**设置。** 第 5 节的命令：`--enable-paged-experts`，K 自动选取，关闭前缀缓存，内存层级上 `--mem-fraction-static` 为 0.88。解码 tok/s 是对 8 个逐个发送的 ShareGPT 提示词（每个 256 个输出 token）取的中位数，其中每个请求用首 token 之后的 token 数除以首 token 之后的时间。GSM8K 在关闭 thinking 模式下运行，内存层级各行在全部 1,319 道题上运行，磁盘层级各行在 200 道题上运行。

图 5 用 CUPTI 追踪一个请求被捕获的 256 个解码步骤；被追踪的步骤与未被追踪的步骤相差在 2–4 % 以内。

四条规则，每一条都是因为曾经违反过一次并得到了错误的数字才写在这里：

- **把第一个配置留到最后重跑一次。** 小于其两次运行之间差距（GPTQ 解码为 ±0.2 %）的差异不算是差异。
- **清除页缓存并丢弃预热阶段**（16 个 ShareGPT 请求）。冷的专家池会使读数偏低 5–11 %，而一次被填满的页缓存曾让我们的吞吐量降至原来的 1/2.6，且没有报任何错误。
- **用自然提示词，绝不用拼接平铺的提示词。** SGLang 的 `random` 数据集会把一个简短的 ShareGPT 对话轮次平铺成一个长提示词；重复的文本会路由到更少的专家，使得分页模式下 2k 的 TTFT 读数为 261–265 ms，而不是 327 ms。
- **两个仪器读数之比不是测量结果。** 我们追查了一阵子的一个“复制缺陷”，其实是被 profiler 放大的内核时间除以另一个工具给出的字节数；该内核一直以链路速度运行。
