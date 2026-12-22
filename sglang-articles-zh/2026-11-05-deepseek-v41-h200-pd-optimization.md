---
title: "在 H200 上基于 SGLang PD 分离优化 DeepSeek‑V4.1"
title_en: "Optimizing DeepSeek‑V4.1 on H200 with SGLang PD Disaggregation"
author: "Bingjia Wang, Siyuan Chen, Bofeng Jiang, Jincong Chen, Yongxu Ai and Kaixin Shen — Ant International AI Infra Team"
date: "November 10, 2026"
source: https://lmsys.org/blog/2026-11-05-deepseek-v41-h200-pd-optimization/
translated: 2026-12-22
previewImg: /images/blog/deepseek-v41-h200-pd/cover.png
type: blog
---

# 在 H200 上基于 SGLang PD 分离优化 DeepSeek‑V4.1

> 原文：[Optimizing DeepSeek‑V4.1 on H200 with SGLang PD Disaggregation](https://lmsys.org/blog/2026-11-05-deepseek-v41-h200-pd-optimization/) · LMSYS Blog · Bingjia Wang, Siyuan Chen, Bofeng Jiang, Jincong Chen, Yongxu Ai and Kaixin Shen — Ant International AI Infra Team

Bingjia Wang, Siyuan Chen, Bofeng Jiang, Jincong Chen, Yongxu Ai and Kaixin Shen — Ant International AI Infra Team 2026 年 11 月 10 日

本页目录

- [TL;DR](#tldr)
- [背景：找出 PD 流水线中的瓶颈](#背景找出-pd-流水线中的瓶颈)
- [测量设置](#测量设置)
- [优化背后的模型运算](#优化背后的模型运算)
- [1. 对齐 BF16 Prefill Indexer 分数宽度](#1-对齐-bf16-prefill-indexer-分数宽度)
- [2. Indexer 消费者只对候选位置打分](#2-indexer-消费者只对候选位置打分)
- [3. 融合 BF16 Indexer 分数 epilogue](#3-融合-bf16-indexer-分数-epilogue)
- [三项 Indexer 改动如何组合](#三项-indexer-改动如何组合)
- [4. 更大的 Prefill chunk 与 Decode 图元数据](#4-更大的-prefill-chunk-与-decode-图元数据)
- [数据小结：8,192 → 16,384 Prefill token](#数据小结8192--16384-prefill-token)
- [5. 用 reduce-scatter 处理 CP MoE 输出分片](#5-用-reduce-scatter-处理-cp-moe-输出分片)
- [6. 在 CP 与 DSpark 下启用 bounded replay](#6-在-cp-与-dspark-下启用-bounded-replay)
- [性能结果：区分单个 PR 对比与组合配置](#性能结果区分单个-pr-对比与组合配置)
- [组合配置的 GSM8K 准确率](#组合配置的-gsm8k-准确率)
- [复现](#复现)
- [Prefill 与 Decode 启动命令](#prefill-与-decode-启动命令)
- [Router 启动命令](#router-启动命令)
- [准确率评估脚本](#准确率评估脚本)
- [性能基准测试脚本](#性能基准测试脚本)
- [附录：证据与 PR 链接](#附录证据与-pr-链接)

## TL;DR

我们在一个八卡 H200 的 SGLang 部署上以 1P1D 配置优化了 DeepSeek-V4.1-Flash：四张 GPU 用于 Prefill（预填充），四张用于 Decode（解码）。这项工作是沿着 profiling 发现的瓶颈展开的：对形状敏感的 Indexer GEMM、后段层中不必要的 token 计算、MoE 输出通信、候选消费者中的全上下文打分，以及分数 epilogue 反复产生的内存流量。

- **对齐 BF16 分数宽度：** 微基准测试中的打分延迟下降约 40%（已计入 padding 开销）。
- **直接对候选位置打分：** 把候选筛选移到点积之前。该 PR 报告的 E2E 降幅最高达 22.1%。
- **融合分数 epilogue：** 把 ReLU、头加权、头间归约和 FP32 转换合并到一起，同时保持经测试验证的 BF16 舍入行为。报告的 E2E 降幅最高达 18.2%。
- **尝试更大的 Prefill chunk：** 记录下来的 8,192 → 16,384 token 对比显示 TTFT 最高降低 **31.3%**。其 E2E 和 TPOT 的变化属于配置层面的观察结果；表格并未单独分离出各自的原因。相关的 Decode 图元数据（graph metadata）工作记录在 PR #46777 中。
- **用 reduce-scatter 返回 MoE 输出：** 在符合条件的 DeepSeek-V4.1 CP 返回路径上去掉完整输出的复制。各 rank 经 profiling 的 MoE 输出通信时间平均下降 19.4%–21.7%。
- **在 CP 与 DSpark 下启用 bounded replay：** 修复紧凑输出的收集，使 eager 模式的 CP Prefill 能够使用后段层的尾部计算。报告的 TTFT 降幅最高达 46.7%。
- **组合后的推理服务配置：** 在记录的八个用例中，E2E 约降低 **15%–64%**，TTFT 降低 **41%–79%**，而 TPOT 升高 **3%–52%**，GSM8K 准确率从 **96.74% 降到 95.38%（−1.36 个百分点）**。这一对比包含运行时改动、**8K → 16K 的 Prefill chunk** 以及 **bounded replay**，而不是单独衡量某一项优化的贡献。

## 背景：找出 PD 流水线中的瓶颈

[DeepSeek-V4.1 Day-0 发布博文](/blog/2026-09-10-deepseek-v41/)介绍了该模型的共享压缩 KV、共享 Indexer 候选和滑窗注意力。本文聚焦于 H200 上的推理服务路径，以及让这些特性在 Prefill/Decode 分离部署下真正发挥作用所需的工程工作。

这一部署把提示词处理与 token 生成分开。Prefill worker 使用 TP4 / CP4 / EP4；Decode worker 使用 TP4 / DP4 / EP4。TP 对张量计算做分片，CP 对提示词计算做划分，EP 分发专家，DP 在 Decode 侧提供相互独立的注意力副本。这些并行维度共享分配给每个 worker 的四张 GPU。

![八卡 H200 的 PD 推理服务拓扑，每个 worker 分配四张 GPU](/images/blog/deepseek-v41-h200-pd/pd-topology.svg)

***图 1.** 实测的 1P1D 拓扑。交接内容包括继续生成所需的 KV 和模型状态。客户端可见的 TTFT 除了 Prefill 计算之外，还包括排队和交接的开销。*

我们首先发现 P 侧存在供给问题。即使并发不高，请求也会在 Prefill 队列中堆积，而 Decode worker 的可用缓存容量并不能解释这种排队。因此我们先把精力放在缩短 Prefill 服务时间上，之后才考虑调整 P/D 比例。

被评估的 H200 配置使用 Torch BF16 的 Prefill Indexer 打分路径。它的瓶颈不同于 Blackwell 上使用 DeepGEMM 执行相关 Indexer 运算的路径。一份有代表性的早期 profile 显示，在报告的单次前向耗时拆分中，**Indexer 占了 209.47 ms，即 39.06%**。MoE 计算和 NCCL 各占另外约 18%。

![早期 Prefill profile，突出显示 Indexer 计算及其余主要开销](/images/blog/deepseek-v41-h200-pd/initial-profile.png)

***图 2.** 一份有代表性的早期 Prefill profile，与请求 E2E 延迟是分开的。归到 NCCL 的时间包含等待其他 rank 的时间。Attention 类别合并了报告中的 projection 与 core-attention 两个类别；其余较小的计算类别归为一组。*

### 测量设置

本文的优化是在我们早先的 [PR #40323](https://github.com/sgl-project/sglang/pull/40323) 基础上开发的。

本文所有基线实验和优化后实验都使用 Hugging Face 上 [deepseek-ai/DeepSeek-V4.1-Flash](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash) 的 **同一份模型权重**。

负载使用标称的 **65,536 token 输入和 512 token 输出**。用例标签 **50%、70% 和 90%** 分别对应配置的共享前缀长度 **32,768、46,080 和 61,440 token**，各请求专属的后缀则分别为 32,768、19,456 和 4,096 token。它们对应的并发度分别是 4 和 8；8 和 16；以及 8、16、24 和 32。这些都是标称的用例标签；实际配置的前缀占比是 50.0%、70.3% 和 93.75%。图 7 原图中标注的 0.93 指的就是这个 61,440 token 前缀的用例，在别处记作标称的 90%。

本文每个基线和优化后的推理服务配置，都在 **每个负载用例上基准测试三次**，**每次运行 512 个请求外加 10 个预热请求**。每次运行产出一组请求级平均延迟，记作 **TTFT-mean、TPOT-mean 和 E2E-mean**。对每个指标，我们计算 **三次运行均值之间的均值和样本标准差（SD）**。SD 用 Python 的 `statistics.stdev()` 计算，等价于 **`ddof=1`**，分母为 **`3 − 1 = 2`**。因此报告的延迟均值是三次运行均值的平均；SD 描述的是运行之间的波动，而不是单次运行内部各个请求延迟的离散程度。

更新后的性能截图把优化后的 TTFT 和 TPOT 显示为 **mean/SD**。SD 与对应延迟指标的单位相同。基线列和 E2E 列显示的是三次运行的均值，不带相应的 SD 值。均值的微小差异应结合运行之间的波动来解读；仅凭这些汇总并不能确立统计显著性。这套推理服务基准测试流程与算子微基准测试、GPU trace 采样以及 GSM8K 评估是相互独立的。最初的 Indexer 实验显式禁用了 Prefill BCG。

在基准测试截图中，TTFT 和 E2E 延迟以毫秒为单位；TPOT 以每输出 token 的毫秒数为单位。我们按 `(baseline − optimized) / baseline` 由图中显示的绝对值计算降幅。这些计算出的降幅可能与原始截图中打印的百分比略有出入。

这些实验共享同一个开发起点。第 1–3 节各自从提交 `d0a75654368a470d8484e3ea45b06e500fee57af` 出发，独立评估各自的优化。第 4 节从同一提交出发，并把三项 Indexer 优化一并 cherry-pick 进来。第 5 节和第 6 节建立在第 1–4 节的优化之上，分别评估 MoE 输出 reduce-scatter 和 bounded replay。第 5 节报告的是一组单独进行的基准测量；第 6 节以第 4 节报告的结果作为基线。运行时改动和 chunk 设置以下文各项实验的描述为准，并非每张表格都有完整的逐次运行 SGLang 版本记录。

**优化前的性能基线。** 图 3 报告的是在提交 `d0a75654368a470d8484e3ea45b06e500fee57af` 处测得的原始推理服务基线，早于本文所述的各项优化。**SWA bounded replay 处于禁用状态**：没有传入 `--enable-decoder-swa-bounded-replay`。两个 Prefill token 上限都是 **8,192**：**`--chunked-prefill-size 8192`** 和 **`--max-prefill-tokens 8192`**。第 1–3 节的对比以及整体的组合对比都使用这组原始基线值；后续各节则各自标明自己的基线，其中已包含此前应用的优化。

![原始开发提交处优化前的推理服务性能](/images/blog/deepseek-v41-h200-pd/baseline-perf.png)

***图 3.** `d0a7565` 处优化前的性能基线，SWA bounded replay 禁用，两个 Prefill token 上限均设为 8192。TTFT 和 E2E 以毫秒为单位；TPOT 以每输出 token 的毫秒数为单位。数值为三次运行的均值；未显示 SD。*

下面展示的基线 GSM8K 评估使用 **1,319 道 single-shot（单次作答）题目**，得分 **96.74%**，没有请求错误，也没有被截断的输出。

![基线在 1,319 道题目上的 GSM8K single-shot 准确率](/images/blog/deepseek-v41-h200-pd/baseline-acc.png)

***图 4.** 基线 GSM8K 评估：1,319 道 single-shot 题目上准确率 96.74%，错误率和截断率均为 0.00%。*

### 优化背后的模型运算

DeepSeek-V4.1 把 **128 个位置的滑动窗口（SWA）** 与对压缩历史的稀疏访问结合在一起。被选定的源层（source layer）产生压缩 KV 和 Indexer key；消费者层复用最近一个源层存下的历史，同时维护自己的局部窗口 KV。最后一个压缩 KV 源层是第 20 层。因此第 21–39 层可以直接读取这份历史，而不必再产生新的压缩表示。这些层角色在[模型介绍](/blog/2026-09-10-deepseek-v41/)中有说明。

**Indexer 决定注意力将读取哪些压缩历史位置**。在本文讨论的 BF16 路径上，它计算逐头的 query–key 点积，施加 ReLU 和依赖 query 的头权重，并在 top-k 选择之前对各个头求和。这些是检索分数：随后的注意力运算会在选中的压缩 KV 和局部窗口上计算它自己的注意力权重，再合并 value 得到注意力输出。

这里的「共享」有两层不同的含义。KV 消费者层共享来自某个源层的压缩 KV 和 Indexer key。第 20 层发布最多 2,048 个候选块，每块包含八个压缩位置，同时从所有可见位置中选出自己的 top-512。后面的 Indexer 源层共享这些 **候选块 ID**，并在该范围内计算自己的分数和最终 top-k。它们不会复制发布者的分数或最终 top-k。没有自己 Indexer 的层则复用最近一次的选择结果。

**Bounded replay（有界重放）** 利用后段层固定不变的压缩历史，把第 21–39 层的 Prefill 计算限制在每个请求的尾部窗口内。它会重建这些层的局部 SWA KV 和保留下来的隐藏状态；压缩历史则已经现成可用。投机块草稿器 **DSpark** 还会额外使用从目标模型的选定层捕获的隐藏状态来填充其草稿 KV 状态并条件化提案。它的辅助状态必须与保留的模型输出指向同一批 token 位置。第 6 节会解释重放边界处的近似以及 CP 输出的修复。[DSpark 的 Prefill 注入路径](https://github.com/BJWang-ant/sglang/blob/f274754cb12fdefba511c05137257410df00dea5/python/sglang/srt/speculative/dspark_components/dspark_worker_v2.py#L887)同时消费隐藏状态及其 token 索引。

![模型执行阶段以及六项优化所在的位置](/images/blog/deepseek-v41-h200-pd/model-execution.svg)

*图 5. 模型执行过程，与图 1 的 GPU 分配是分开的。各处标出的节号对应六项改动。Indexer 的各个分支代表可供替代的打分实现；对齐、候选打分与 epilogue 融合三者能否兼容的细节在第 3 节之后说明。在每个模型层内部，MoE 位于注意力之后。后段层尾部是一种需显式启用的 Prefill 近似，而 Decode 元数据改动属于第 4 节。*

## 1. 对齐 BF16 Prefill Indexer 分数宽度

**基线与对比。** 两种配置都从提交 `d0a75654368a470d8484e3ea45b06e500fee57af` 出发，并包含同一项 CP 请求行映射修复。优化后的运行额外加入了来自 PR #45794 的分数宽度对齐改动。这是一次使用 8,192 token Prefill chunk 的独立对比。

[PR #45794](https://github.com/sgl-project/sglang/pull/45794) 处理的是一个出人意料的观察：相邻的 Indexer 分数宽度，GEMM 开销可能相差很大。跨 rank 的 profiling 显示，64 对齐的宽度比相邻未对齐的宽度执行起来快得多。维度几乎相同、stride 也很接近，内核行为却仍然不同。

打分运算取出跨各个头的 query 行，把它们与请求可见的压缩 key 做比较。它的大型中间结果形状为 `[query_rows, heads, visible_keys]`。对物理 key 范围做 padding 可以改善 GEMM 的形状，尽管这会多出少量算术运算。例如，多加一列就把宽度 28,799 变成 28,800，即 64 的倍数。测得的改进与形状有关。更有利的内核分发（dispatch）、分块（tiling）或内存对齐都可能解释它，但现有的 trace 并不能确定具体的硬件原因。

对于可见位置不少于 1,024 个的 CUDA BF16 key，该补丁把反量化后的 key 张量 pad 到 `ceil(visible_keys / 64) × 64`。每个请求只做一次，并在各 query chunk 之间复用该张量。在因果掩码和 top-k 选择之前，分数会被切片回逻辑范围。chunk 大小的计算使用 padding 后的宽度，从而保持现有的中间内存预算不变。

![分数宽度对齐前后的对比，逻辑选择范围保持不变](/images/blog/deepseek-v41-h200-pd/score-alignment.svg)

***图 6.** 物理 padding 改善了 GEMM 形状，而选择仍作用于原始的逻辑位置。被 pad 出来的列永远不会成为合格的候选。*

该 PR 的打分微基准测试计入了 epilogue 和 padding 的开销：

| Query 行数 | 逻辑分数宽度 | 基线 | 对齐后 | 降幅 |
| --- | --- | --- | --- | --- |
| 582 | 28,799 | 4.113 ms | 2.462 ms | 40.1% |
| 292 | 57,343 | 4.088 ms | 2.472 ms | 39.5% |
| 582 | 28,800 | 2.443 ms | 2.445 ms | 基本不变 |

当 CP 没有提供显式的 `req_rows` 时，该补丁还会重建各 rank 本地的请求行映射。基线运行和优化后的运行都包含这项映射修复，从而使本实验能够单独衡量分数宽度的改动。

![PR 45794 中的原始推理服务基准测试表](/images/blog/deepseek-v41-h200-pd/pr-45794-source.png)

***图 7.** [PR #45794](https://github.com/sgl-project/sglang/pull/45794) 的推理服务基准测试。优化后的数值排在各自基线列之前。TTFT 和 TPOT 显示为三次运行的 mean/SD；E2E 列和基线列只显示均值。TTFT 和 E2E 以毫秒为单位，TPOT 以每 token 的毫秒数为单位。*

在图示的八个用例中，TTFT 下降 **12.3%–18.2%**，E2E 延迟下降 **4.4%–14.8%**。在缓存命中标签 50%、并发 4 的情况下，TTFT 从 **6,245 ms 降到 5,108 ms**，E2E 从 **7,402 ms 降到 6,327 ms**。90%/并发 8 这一用例的 E2E 收益较小，这说明打分内核的改进为什么应当放到整条请求路径上去检验。

![宽度对齐后 CP rank 0 的打分 trace](/images/blog/deepseek-v41-h200-pd/pr-45794-source-cp-rank0-after.png)

***图 8.** [PR #45794 的 trace](https://github.com/sgl-project/sglang/pull/45794)，已做分数宽度对齐。*

![宽度对齐前 CP rank 0 的打分 trace](/images/blog/deepseek-v41-h200-pd/pr-45794-source-cp-rank0-before.png)

***图 9.** [PR #45794 的 trace](https://github.com/sgl-project/sglang/pull/45794)，分数宽度对齐之前。*

CP rank 0 的截图在相同逻辑形状下对比了打分内核：其耗时从 **1.88 ms 降到 362 µs**。

分数宽度对齐所附的 GSM8K 评估在 **1,319 道 single-shot 题目**上得分 **96.74%**，没有请求错误，也没有被截断的输出。

![PR 45794 分数宽度对齐后的 GSM8K 准确率](/images/blog/deepseek-v41-h200-pd/pr-45794-acc.png)

***图 10.** 第 1 节分数宽度对齐后的 GSM8K 评估：1,319 道 single-shot 题目上准确率 96.74%，错误率和截断率均为 0.00%。*

*启动设置：第 1 节使用[共享命令与配置表](#prefill-与-decode-启动命令)。*

## 2. Indexer 消费者只对候选位置打分

**基线与对比。** 两种配置都从提交 `d0a75654368a470d8484e3ea45b06e500fee57af` 出发。优化后的运行额外加入了来自 PR #46003 的仅候选打分，评估时与第 1 节和第 3 节的 Indexer 优化相互独立。两次运行都使用 8,192 token 的 Prefill chunk。

[PR #46003](https://github.com/sgl-project/sglang/pull/46003) 去掉了消费者选择范围之外的工作。

DeepSeek-V4.1 在各个 Indexer 源层之间共享候选块。发布者产生候选块 ID；后面的消费者只用自己各自的 query、头权重和分数，在这些已发布的块内选出最终的 top-k。被共享的对象是 **候选范围（candidate domain）**。原来的 Torch 消费者在收集候选分数之前，仍然对每一个可见 key 都打分。那些永远不可能被选中的位置白白消耗了 GEMM 工作量和中间结果的内存带宽。

举一个小例子，假设共有 **16 个逻辑上的压缩 Indexer key 位置**，编号 0–15，发布者给出的块是 `[1, 3]`。这里为了说明方便取块大小为 4；模型实际路径使用的块大小是 8。这些索引指向的是压缩后的 Indexer key，而不是原始提示词 token，后者与压缩位置的对应关系取决于压缩方式。

| 已发布的块 | 合格的逻辑 key 位置 | 紧凑分数列 |
| --- | --- | --- |
| 1 | 4, 5, 6, 7 | 0, 1, 2, 3 |
| 3 | 12, 13, 14, 15 | 4, 5, 6, 7 |

消费者本来就被限制在 `[4…7, 12…15]` 之内。旧实现每个头计算 16 个分数，再从中收集这 8 个；新实现则直接计算这 8 个合格分数。如果紧凑的 top-k 选中了第 **5** 列，它在候选列表中的索引是 `5 // 4 = 1`，指向已发布的块 **3**，块内偏移是 `5 % 4 = 1`。因此逻辑 key 位置是 `3 × 4 + 1 = 13`，随后再由请求把逻辑 key 位置 13 映射到物理 KV 槽位。如果把紧凑列 5 当成 key 位置 5，就会选错历史。

该补丁把这一限制移到了打分之前。一个 Triton 内核利用块 ID 直接加载对应的 key，生成宽度为 `C` 的紧凑逐头分数张量，而不是完整可见宽度 `L` 的张量。ReLU、头加权和头间归约沿用参考实现中的运算。因果掩码和无效候选掩码在 top-k 之前作用于紧凑分数。

![感知候选的 key 加载与紧凑分数选择](/images/blog/deepseek-v41-h200-pd/candidate-scoring.svg)

***图 11.** 候选筛选移到了点积之前。发布者、候选预算和消费者的选择范围都保持不变。*

被选中的紧凑列随后必须正确地还原回去。每个被选中的列对应一个候选块以及该块内的一个偏移；`block_id × block_size + offset` 重建出请求本地的 key 位置，再由它映射到物理 KV 槽位。紧凑分数数组中的索引本身并不是一个 KV 缓存地址。

优化后的路径要求操作数为 CUDA BF16、头维度为 128、头数不超过 64，并且 **候选宽度不大于可见 key 长度的一半**。候选集更宽时仍走原路径。这样，当候选限制只能去掉很少的打分工作量时，就不必白白付出间接加载的开销。

![PR 46003 中的原始推理服务基准测试表](/images/blog/deepseek-v41-h200-pd/pr-46003-source.png)

***图 12.** [PR #46003](https://github.com/sgl-project/sglang/pull/46003) 的推理服务基准测试。这一独立实验与第 1 节和第 3 节使用相同的开发起始版本。*

图示的 TTFT 降幅为 **22.9%–32.5%**，E2E 延迟降低 **8.3%–22.1%**。在 70% 标签、并发 8 的情况下，TTFT 从 **8,061 ms 变为 5,944 ms**，E2E 从 **9,228 ms 变为 7,191 ms**。在 90% 标签、并发 16 的情况下，TTFT 从 **2,846 ms 变为 1,922 ms**，降幅为 **32.5%**。

![仅候选打分后 CP rank 0 的 trace](/images/blog/deepseek-v41-h200-pd/pr-46003-source-rank0-after.png)

***图 13.** [PR #46003 的 trace](https://github.com/sgl-project/sglang/pull/46003)，已采用仅候选打分。*

![仅候选打分之前 CP rank 0 的 trace](/images/blog/deepseek-v41-h200-pd/pr-46003-source-rank0-before.png)

***图 14.** [PR #46003 的 trace](https://github.com/sgl-project/sglang/pull/46003)，仅候选打分之前。*

在相同的逻辑问题形状下，图示 CP rank 0 的打分内核耗时从 **1.88 ms 降到 1.147 ms**。优化后的内核计算的是更小的候选范围，因此其物理输出形状与基线的稠密分数张量不同。

本地验证报告称，在测试的模型式 FP4 输入上分数/top-k 完全一致，在集成用例中 Indexer/KV 槽位的回写也相吻合。附带的 1,319 题 GSM8K 结果为 **96.74%**，请求错误为零。

![PR 46003 仅候选打分后的 GSM8K 准确率](/images/blog/deepseek-v41-h200-pd/pr-46003-acc.png)

***图 15.** 第 2 节仅候选打分后的 GSM8K 评估：1,319 道 single-shot 题目上准确率 96.74%，错误率和截断率均为 0.00%。*

*启动设置：第 2 节使用[共享命令与配置表](#prefill-与-decode-启动命令)。*

## 3. 融合 BF16 Indexer 分数 epilogue

**基线与对比。** 两种配置都从提交 `d0a75654368a470d8484e3ea45b06e500fee57af` 出发。优化后的运行额外加入了来自 PR #45807 的分数 epilogue 融合，评估时与第 1 节和第 2 节的 Indexer 优化相互独立。两次运行都使用 8,192 token 的 Prefill chunk。

[PR #45807](https://github.com/sgl-project/sglang/pull/45807) 保留现有的分数 GEMM，并减少其后继的工作。

原来的流程会实例化大型 BF16 逐头分数，然后施加 ReLU、乘以头权重、跨头归约，再把结果转换为 FP32。彼此独立的逐元素运算反复读写 `[query_rows, heads, context]` 形状的张量。Profiling 显示，乘法、clamp/ReLU 和归约运算在一次有代表性的前向中大约占 **104.8 ms**，这使得在检查完 GEMM 本身之后，这里成为一个相当重要的优化目标。

该补丁在受支持的 32 头 CUDA BF16 路径上，用一个 Triton 内核取代了这段 epilogue。GEMM 的逐头输出依然存在；后面那些全尺寸的中间结果则消失了。

![彼此独立的分数后处理运算与单个融合 Triton epilogue 的对比](/images/blog/deepseek-v41-h200-pd/epilogue-fusion.svg)

***图 16.** 融合去掉了中间结果的内存流量，并在 GEMM 之后启动。它保留了参考运算的数值效果。*

数值行为很重要，因为 top-k 消费的就是这些分数。两个得分几乎持平的 key，在一次微小的舍入变化之后可能在选择阈值处交换先后顺序，从而改变注意力读取的 KV 条目。该内核保留了乘法和归约之后的 BF16 舍入，并使用四个交错的累加器来复现经测试的 Torch/CUDA 32 头累加顺序。最后一步转换为 FP32 并不能恢复早先 BF16 类型转换时已经丢失的精度。因此，保持数学公式不变，但改变这些舍入点或求和顺序，仍然可能改变选择结果。报告的一致性适用于经测试的参考实现和受支持的布局。

随上下文变化的行 stride 和头 stride 仍然是运行时参数，避免为每一种与上下文相关的 stride 单独做内核特化。对于不受支持的设备、dtype、头数、宽度和布局，实现会回退到 Torch 路径。特别地，宽度为一的布局和头连续（head-contiguous）的归约布局需要各自的回退，因为参考实现的归约顺序不同。

![PR 45807 中的原始推理服务基准测试表](/images/blog/deepseek-v41-h200-pd/pr-45807-source.png)

***图 17.** [PR #45807](https://github.com/sgl-project/sglang/pull/45807) 的推理服务基准测试。融合 epilogue 的对比保留了现有的 GEMM。*

在图示的各个用例中，TTFT 下降 **19.8%–25.8%**，E2E 下降 **4.3%–18.2%**。在 50% 标签、并发 4 的情况下，TTFT 从 **6,245 ms 变为 4,850 ms**，E2E 从 **7,402 ms 变为 6,099 ms**。在 90% 标签、并发 16 的情况下，TPOT 保持 **3.17 ms/token** 不变；在其余七个图示用例中则有所上升。

![CP rank 0 上 GEMM 与融合 epilogue 的 trace](/images/blog/deepseek-v41-h200-pd/pr-45807-source-rank0-after.png)

***图 18.** [PR #45807 的 trace](https://github.com/sgl-project/sglang/pull/45807)，显示 GEMM 之后接着融合的 epilogue。*

![CP rank 0 上 GEMM 与独立分数后处理的 trace](/images/blog/deepseek-v41-h200-pd/pr-45807-source-rank0-before.png)

***图 19.** [PR #45807 的 trace](https://github.com/sgl-project/sglang/pull/45807)，显示 GEMM 与彼此独立的分数后处理。*

截选的 CP rank 0 trace 区间覆盖 GEMM 和分数后处理，其耗时从 **4.243 ms 降到 2.26 ms**。这是图中所选区域的实际耗时，而不是单独 epilogue 的耗时，也不是整个前向的耗时。

该 PR 报告其本地打分、舍入边界和集成检查均完全一致，GSM8K 为 **96.59%**，而基线运行为 **96.74% 和 96.36%**。

![PR 45807 融合分数 epilogue 后的 GSM8K 准确率](/images/blog/deepseek-v41-h200-pd/pr-45807-acc.png)

***图 20.** 第 3 节融合分数 epilogue 后的 GSM8K 评估：1,319 道 single-shot 题目上准确率 96.59%，错误率和截断率均为 0.00%。*

### 三项 Indexer 改动如何组合

这三项改动针对三种不同的开销：第 1 节改变稠密打分的 **物理宽度**；第 2 节减少 **参与打分的 key 集合**；第 3 节减少 **打分之后的内存流量**。它们的调用路径决定了哪些收益可以叠加：

| 打分路径 | 点积 | 后处理 | 适用的组合 |
| --- | --- | --- | --- |
| 稠密发布者或稠密回退路径 | 对可见 key 执行常规的 `indexer.scores` GEMM，可选地由第 1 节做 padding | 第 3 节的融合版 `reduce_head_scores`（当其 32 头 BF16/布局门控条件通过时）；否则为 Torch | 对齐与 epilogue 融合可以在符合条件的稠密路径上叠加。 |
| 符合条件的候选消费者 | 仅对候选 key 执行第 2 节的 `_candidate_matmul` | 自身的 Torch ReLU、加权和头间归约 | 仅候选打分取代了稠密 GEMM；经检查的实现并未调用第 3 节的融合 epilogue。 |

这一区分依据的是所检查的[稠密打分代码](https://github.com/BJWang-ant/sglang/blob/619d461d452445dbeb171d4f6f9a9e788513e40e/python/sglang/srt/layers/attention/dsv4/dsv41_sparse.py#L284)和[候选打分代码](https://github.com/BJWang-ant/sglang/blob/772a4a1c754c9c85edfec8aabef9b9edee460545/python/sglang/kernels/ops/attention/dsv4/candidate_scores.py#L90)。对于候选消费者，上游仍然可以准备好带 padding 的 key 存储，但其紧凑输出宽度由候选块决定；它并不会执行第 1 节中测得对齐收益的那个稠密 GEMM。一次模型运行可以在发布者或回退路径上使用对齐且融合的稠密路径，同时在符合条件的消费者上使用单独的候选内核。

*启动设置：第 3 节使用[共享命令与配置表](#prefill-与-decode-启动命令)。*

我们把第 1–3 节的优化 cherry-pick 到提交 `d0a75654368a470d8484e3ea45b06e500fee57af` 上，并用 8K 的 Prefill chunk 对组合配置做了基准测试。相对于共同的早期基线，在八个用例中 TTFT **降低 29.7%–46.3%**，E2E **降低 9.5%–34.5%**，而 TPOT **升高 8.1%–20.6%**。这一组合配置构成了第 4 节的基线。

![第 1–3 节组合后的推理服务基准测试结果](/images/blog/deepseek-v41-h200-pd/Chapter-123-Aggregation-result.png)

***图 21.** 第 1–3 节组合后的结果，使用 8K 的 Prefill chunk。基线列中显示的是原始基线；组合后的结果成为第 4 节的 8K 基线。*

## 4. 更大的 Prefill chunk 与 Decode 图元数据

**基线与对比。** 两种配置都从提交 `d0a75654368a470d8484e3ea45b06e500fee57af` 出发，并已把来自 PR #45794（第 1 节）、PR #46003（第 2 节）和 PR #45807（第 3 节）的 Indexer 改动一并 cherry-pick 进来。在这一组合配置下，基线使用 8,192 token 的 Prefill chunk，优化后的对比使用 16,384 token 的 chunk。相关的 Decode 图元数据工作在下文说明。

使用 8,192 token 的 chunk 时，一段较长的未缓存后缀需要多次 Prefill 前向和多轮调度。把 chunk 增大到 16,384 token，每次前向就能处理更多的后缀内容，从而减少轮数。这是在前面优化过的内核工作之外，针对调度和 chunk 边界所做的优化。

同一轮调查还暴露了 Decode 侧的一个 CUDA 图元数据问题：在图捕获期间用 `.tolist()` 把 CUDA 序列长度读回主机可能失败，并迫使元数据路径以 eager 模式运行。这项工作记录在 [PR #46777](https://github.com/sgl-project/sglang/pull/46777) 中。

已合并的该 PR 会在后端需要主机侧序列长度时阻止草稿元数据的粘合图（glue graph）运行，并移除了 Decode 图捕获期间一次未被使用的 `seq_lens.sum().item()` 读取。其描述指出，最初针对主机读取的修复已分别在 #46891 和 #46897 中合入。在当前的 DSpark 配置下，这个主机长度防护属于防御性代码，因为 `needs_cpu_seq_lens` 本来就是 false。下表报告的是 chunk 大小的实验；它并未单独衡量该防护对性能的影响。

![更大的 Prefill chunk 减少调度轮数，而 Decode 图元数据避免了不必要的主机读取](/images/blog/deepseek-v41-h200-pd/chunk-prefill-graph.svg)

***图 22.** 以一段 16,384 token 的未缓存后缀为例，它需要两个 8,192 token 的 chunk，或者一个 16,384 token 的 chunk。[PR #46777](https://github.com/sgl-project/sglang/pull/46777) 中记录的 Decode 元数据工作处理的是图捕获方面的约束，与 Prefill chunk 大小的选择是分开的。*

### 数据小结：8,192 → 16,384 Prefill token

优化后各列使用 16,384 token 的 chunk；基线各列使用 8,192 token 的 chunk。TTFT 和 E2E 以毫秒为单位；TPOT 以每输出 token 的毫秒数为单位。E2E 百分比按 `(16K result / baseline − 1) × 100%` 计算，因此负值表示延迟降低。

![对比 8,192 token 与 16,384 token Prefill chunk 的推理服务基准测试](/images/blog/deepseek-v41-h200-pd/Chapter-4-source.png)

***图 23.** 第 4 节的 chunk 大小对比。基线是带第 1–3 节三项 Indexer 改动的 8K 配置；优化后各列使用 16K 的 chunk。优化后的 TTFT 和 TPOT 为三次运行的 mean/SD；E2E 列和基线列只显示三次运行的均值。*

在所有图示用例中 TTFT 都有下降，最大降幅 **31.3%** 出现在 90% 标签、并发 24 处。E2E 在 **八个用例中的七个** 里得到改善，最大降幅 **15.8%** 出现在 90% 标签、并发 32 处。在 50% 和 70% 标签下，TPOT 也下降了约 **20.1%–21.4%**。

然而在 90% 标签、并发 16 的情况下，TTFT 改善了 **4.1%**，TPOT 却上升了 **7.4%**。生成侧的上升超过了输入侧的收益，E2E 从 **3,396 ms 升到 3,471 ms**，这是一次 **2.2% 的回退**。在并发 24 和 32 时 TPOT 也有所上升，不过它们更大的 TTFT 降幅仍然带来了更低的 E2E 延迟。

在这项 chunk 大小对比中 TTFT 下降而 TPOT 上升的那些用例里，我们的推理服务指标显示，把 Prefill chunk 大小从 **8,192 提高到 16,384**，使 **每个 Decode DP rank 上平均运行请求数增加了约 10%–20%**。我们认为更高的 Decode 并发度是 TPOT 上升的原因之一：更快的 Prefill 更早地把请求送到 Decode，使得 token 生成期间每个 rank 上活跃的请求更多。

第 4 节配置所附的 GSM8K 评估在 **1,319 道 single-shot 题目**上得分 **96.59%**，输出截断率为 **0.15%**，请求错误率为 **0.00%**。

![第 4 节更大 chunk 配置的 GSM8K 准确率](/images/blog/deepseek-v41-h200-pd/Chapter-4-acc.jpg)

***图 24.** 第 4 节的 GSM8K 评估：1,319 道 single-shot 题目上准确率 96.59%，截断率 0.15%，错误率 0.00%。*

*启动设置：第 4 节使用[共享命令与配置表](#prefill-与-decode-启动命令)。*

## 5. 用 reduce-scatter 处理 CP MoE 输出分片

**基线与对比。** 基线从提交 `d0a75654368a470d8484e3ea45b06e500fee57af` 出发，并 **已应用第 1–4 节的全部优化**：来自 PR #45794、PR #46003 和 PR #45807 的 Indexer 改动，以及第 4 节所述的更大 chunk 和 Decode 图元数据设置。两种配置都使用 16,384 token 的 Prefill chunk。优化后的配置额外加入了来自 PR #47247 的 MoE 输出 reduce-scatter 改动。

在最大的几项 Indexer 开销被压下去之后，后续一轮 profiling 把注意力转向了 MoE 和集合通信。[PR #47247](https://github.com/sgl-project/sglang/pull/47247) 审视的是 MoE 输出行的归属问题。

在 DeepSeek-V4.1 的 CP MoE 返回路径上，原实现先对完整的专家输出做 all-reduce。每个 rank 都收到全部归约后的行，再选出自己的 CP 分片并把它变成连续的。当 TP=CP=4 且二者覆盖同一组 GPU 时，每个 rank 最终只需要其中四分之一的行。

这里，**连续的返回行** 与 **交错的 token 归属** 描述的是两种不同的布局。启动选项 `--cp-strategy interleave` 以轮询（round-robin）方式把原始提示词位置分配给各个 CP rank。在 MoE 之前，`attn_cp_interleave_gather` 按 rank 顺序把这些本地分片打包起来。因此每个 rank 的行在收集后的缓冲区里占据一个连续的块，尽管它们的原始提示词位置是交错分布的。以 CP4 下的 16 个 token 为例，缓冲区为 `[0,4,8,12 | 1,5,9,13 | 2,6,10,14 | 3,7,11,15]`；rank 0 拥有缓冲区的前四行，它们对应提示词位置 `[0,4,8,12]`。

模型根据 `model_type == "deepseek_v41"` 来设置 `cp_return_contiguous`，与 CLI 的策略名无关。因此以 interleave 方式启动时也可以走到这个连续返回分支。这一结论依据的是所检查的[模型传输方式选择](https://github.com/BJWang-ant/sglang/blob/f065f3d1747afacdca9982208e3d2e952dd08f09/python/sglang/srt/models/deepseek_v4_boundary.py#L513)和[按 rank 顺序的 gather](https://github.com/BJWang-ant/sglang/blob/f065f3d1747afacdca9982208e3d2e952dd08f09/python/sglang/srt/layers/cp/interleave.py#L57)。

对于四个 rank，设 `Y_r` 为 rank `r` 的部分完整行输出，它们的和为 `Y = [S0 | S1 | S2 | S3]`。使用 all-reduce 时，每个 rank 都收到全部四个归约后的分片，然后只保留 `S_r`。使用 reduce-scatter 时，rank 0 收到 `S0`，rank 1 收到 `S1`，依此类推。输入的贡献仍然可以覆盖完整的行范围；但 **每个 rank 上存储的归约输出** 只有原来的四分之一大。这并不意味着网络流量减少 75%，也不意味着延迟降低到四分之一。

Reduce-scatter 直接表达了这一需求：对完整的输入贡献做归约，只返回接收 rank 所拥有的那些行。该优化去掉了完整结果的复制，以及随后本地输出切片/拷贝的步骤。

![all-reduce 加切片与直接 reduce-scatter 的对比](/images/blog/deepseek-v41-h200-pd/moe-reduce-scatter.svg)

***图 25.** 这项改动针对的是 DeepSeek-V4.1 中不使用 MoE all-to-all 后端的 `cp_return_contiguous` MoE 分支。在按 rank 为主序打包的缓冲区中，每个分片都是连续的；其原始提示词位置可以保持交错。另一个独立的 `cp_return_contiguous=False` 分支已经在使用 reduce-scatter 辅助函数。这一分支的选择与 CLI 选项 `--cp-strategy interleave` 是两回事。*

该门控条件要求张量为 CUDA（非 HIP）张量、TP/CP/通信组大小相互匹配，且行数非零并能被 CP 大小整除。其他配置保留原来的回退路径。CP4 下四分之一大小的输出描述的是归属关系，而不是集合通信提速四倍。

在匹配的 profiling 步骤中，BF16 输入形状为 `[16240, 5120]`，每个 rank 有 40 次 MoE 输出集合通信，通信内核耗时之和如下：

| Rank | All-reduce，40 次调用之和（ms） | Reduce-scatter，40 次调用之和（ms） | 降幅 |
| --- | --- | --- | --- |
| 0 | 68.346 | 52.673 | 22.9% |
| 1 | 71.672 | 57.369 | 20.0% |
| 2 | 59.915 | 50.691 | 15.4% |
| 3 | 60.526 | 44.981 | 25.7% |

在另一组相邻的采样步骤中（基线六步、优化后七步），各 rank 的平均降幅为 **19.4%–21.7%**。GPU 平均前向耗时（每步取最慢 rank 的时间跨度）从 **606.244 ms 降到 595.320 ms**：即 **10.924 ms，约 1.8%**。这些均值与上面匹配的集合通信总和所用的样本范围不同。

分母本身已经解释了这一表面差距的大部分：举个简单的例子，把一个占前向耗时十分之一的阶段削减 20%，即使不考虑重叠，也只会让总时间减少约 2%。这只是量级上的直觉，而不是对前向关键路径的实测分解。

![PR 47247 中的原始推理服务基准测试表](/images/blog/deepseek-v41-h200-pd/pr-47247-source.png)

***图 26.** [PR #47247](https://github.com/sgl-project/sglang/pull/47247) 的推理服务基准测试，其基线已包含第 1–4 节的优化。这里讨论的百分比是根据图示的绝对值重新计算的。*

这些推理服务测量是独立于第 4 节的 chunk 大小对比记录的，其基线延迟与图 23 中的结果有所不同。这些运行最终的确切运行时版本并未在本文中固定标明，因此这里无法把剩余的数值差异归因于某一项具体的运行时改动。

推理服务表格显示 E2E 延迟降低 **0.8%–3.4%**。在 90% 标签、并发 24 的情况下，TPOT 从 **5.18 ms/token 改善到 4.79 ms/token**，但 TTFT 从 **1,829 ms 升到 1,993 ms**。因此 E2E 仅改善 **0.8%**，从 **4,476 ms 降到 4,441 ms**。

MoE reduce-scatter 所附的完整 GSM8K 评估在 **1,319 道 single-shot 题目**上得分 **96.59%**，没有请求错误，也没有被截断的输出。

![PR 47247 MoE reduce-scatter 后的 GSM8K 准确率](/images/blog/deepseek-v41-h200-pd/pr-47247-acc.png)

***图 27.** 第 5 节 MoE reduce-scatter 后的 GSM8K 评估：1,319 道 single-shot 题目上准确率 96.59%，错误率和截断率均为 0.00%。*

*启动设置：第 5 节使用[共享命令与配置表](#prefill-与-decode-启动命令)。*

## 6. 在 CP 与 DSpark 下启用 bounded replay

**基线与对比。** 两种配置都从提交 `d0a75654368a470d8484e3ea45b06e500fee57af` 出发，并已把来自 PR #45794、PR #46003 和 PR #45807 的 Indexer 改动一并 cherry-pick 进来。基线就是由此得到的第 4 节配置，包括其 16,384 token 的 Prefill chunk。优化后的运行额外 cherry-pick 了来自 PR #47406 的 CP 与 DSpark 兼容性修复，并在 Prefill worker 上启用了 bounded replay。

DeepSeek-V4.1 最后一个压缩 KV 源层是 **第 20 层**。一旦该层处理完整个 chunk，第 21–39 层所需的长程压缩 KV 和 Indexer key 就都已经存在了。这些后面的层在复用共享历史的同时，产生自己的窗口 KV。这就带来一个机会：保留共享的长程历史，只重建生成所需的局部状态。

已有的 **解码侧 bounded replay** 优化让完整的提示词 chunk 过一遍第 0–20 层，然后只对每个请求最多最后 **128 个 token** 执行第 21–39 层。这里的 128 是配置的 SWA 窗口长度，而不是 CP 分区大小或 Indexer 的 top-k 预算。尾部执行利用已经算好的第 20 层历史，重建每个后段层的窗口 KV 和保留下来的隐藏状态。尽管名字里带 decoder，这个选项却是在 **Prefill worker** 上启用的。

这在尾部边界处是一种近似。靠近尾部起始位置的保留 token，正常情况下会注意到该边界之前的一些局部窗口 key，但那些后段层的行并没有被重建。因此它的隐藏状态可能会有差异，而差异会沿着后面的层传播下去。保留压缩的长程历史并不能恢复被省略的局部窗口计算，也不能让结果等价于完整的 Prefill。这种速度/质量的取舍是 bounded replay 本身所固有的。

[PR #47406](https://github.com/sgl-project/sglang/pull/47406) 通过修复紧凑输出的布局，让这项已有优化能够在 **eager 模式的 CP 与 DSpark** 下使用。它并没有引入有界尾部算法，也没有消除其边界近似。

在启用 CP 和 DSpark 辅助状态捕获时，模型返回的是紧凑的尾部输出。此前 eager 模式的 CP 运行器按原始的整 chunk 布局来收集它们。对于 CP4 下的单个 16,384 token chunk，该布局预期有 4,096 个本地行；而 128 token 的尾部每个 rank 只提供 32 行。于是输出张量和 gather 元数据描述的是不同的 token 集合。

对于没有缓存前缀、提示词位置从零开始编号为 `0…16383` 的单个请求，保留下来的尾部映射如下：

| CP gather 之后的紧凑行 | 原始提示词位置 |
| --- | --- |
| 0 | 16,256 |
| 1 | 16,257 |
| 127 | 16,383 |

因此紧凑行 `0…127` 对应原始位置 `16256…16383`。最终的隐藏状态和 DSpark 的辅助隐藏状态都必须保持这一映射：紧凑行 0 不能被解释为提示词位置 0。在 gather 之前，每个 CP rank 上的 32 个本地行遵循该 rank 的尾部布局；它们的本地行号并不是全局提示词位置。缓存前缀偏移、多个请求和 padding 都需要显式的逐请求/逐 token 映射，而不是整个批次共用一个偏移。

![面向 bounded replay 与 DSpark 的尾部感知 CP gather](/images/blog/deepseek-v41-h200-pd/bounded-replay.svg)

***图 28.** 兼容性修复保留了紧凑的隐藏状态、DSpark 辅助状态及其原始的全局 token 索引。图中所示的 32 行本地尾部是单请求的例子；混合的多个请求需要各自独立的尾部元数据。*

该补丁添加了一个模型专属的 `postprocess_cp_output` 钩子。DeepSeek 的钩子使用尾部专用的 CP 元数据来收集隐藏状态和辅助状态，让 logits 和 DSpark 的消费者与原始的全局 token 索引对齐，并在 `finally` 块中恢复原始的批次元数据。普通前向路径和 eager 模式的 CP 路径共用这段输出后处理。

这样一来，就可以为 eager 模式的 CP Prefill 显式启用 bounded replay。默认的 CP 策略没有变化，而 CP、bounded replay 与 Prefill CUDA 图三者的组合仍然不受支持。

![PR 47406 中的原始推理服务基准测试表](/images/blog/deepseek-v41-h200-pd/pr-47406-source.png)

***图 29.** [PR #47406](https://github.com/sgl-project/sglang/pull/47406) 的推理服务基准测试。其基线是由第 4 节得到的配置。*

报告的 TTFT 降幅为 **13.6% 到 46.7%**。在 70% 标签、并发 8 的情况下，TTFT 从 **4,301 ms 降到 2,294 ms**，E2E 从 **5,358 ms 降到 3,588 ms**。最大的 E2E 降幅为 **34.3%**，出现在 50% 标签、并发 8 处。

表格还记录到，在 70%/并发 8 这一用例中，TPOT 从 **2.07 ms/token 升到 2.53 ms/token**。因此 Prefill 的收益并不意味着 token 生成更快。现有的测量并未单独分离出这次 TPOT 变化的原因。

该 PR 报告了在四个 rank 上对 token 映射和元数据恢复的验证、九次全模型功能请求，以及一次 32 题的 GSM8K 冒烟测试。下面展示的 **完整的 1,319 题 single-shot 评估** 得分为 **95.38%**，输出截断率为 **0.08%**，请求错误率为 **0.00%**。完整的 GSM8K 运行把证据扩展到了最初的冒烟测试之外，但并不能证明上文的边界近似在广泛的长上下文准确率上保持一致。

**SWA bounded replay 是一种近似算法。** 我们怀疑这条执行路径上数值计算的差异是 GSM8K 得分较低的原因之一。这一点尚未通过其他条件匹配的开/关重放准确率对比得到确认。截图显示 **平均 86 个输入 token**，低于 128 token 的尾部。

![PR 47406 的 bounded replay 与 CP DSpark 修复后的完整 GSM8K 准确率](/images/blog/deepseek-v41-h200-pd/pr-47406-acc.png)

***图 30.** 第 6 节 bounded replay 配置的完整 GSM8K 评估：1,319 道 single-shot 题目上准确率 95.38%，截断率 0.08%，错误率 0.00%。*

*启动设置：第 6 节使用[共享命令与配置表](#prefill-与-decode-启动命令)。*

## 性能结果：区分单个 PR 对比与组合配置

第 1–3 节、第 5 节和第 6 节中的五项 PR 对比分别作用在不同的层面：张量形状、候选打分范围、内存流量、集合通信输出的归属，以及后段层的 token 范围。第 1–3 节从共同的起始版本出发，独立评估各项改动。第 4 节把三项 Indexer 改动组合起来，再评估更大的 Prefill chunk。第 5 节和第 6 节各自在第 1–4 节改动的基础上评估一项额外的优化；第 5 节报告的是单独测量的基线数据，而第 6 节使用第 4 节报告的结果。chunk 大小实验在第 4 节单独报告，因为它还涉及配置和图元数据方面的工作。报告的百分比使用的是这些各不相同的基线，因此不能把它们相加得到累计收益。

![八个已报告的缓存命中率与并发用例中各项 PR 的 E2E 降幅](/images/blog/deepseek-v41-h200-pd/pr-e2e-comparison.png)

*图 31. 根据五张逐 PR 的推理服务基准测试截图重新绘制。各行保持 #45794、#47406、#47247、#46003 和 #45807 的顺序，分别对应第 1、6、5、2、3 节。每个单元格显示降幅以及基线 → 优化后三次运行的平均 E2E 延迟（毫秒）。第 1–3 节使用的是从共同起始版本出发的独立对比。第 5 节和第 6 节的基线包含第 1–4 节的优化；第 5 节使用单独记录的测量结果，第 6 节使用第 4 节报告的结果。各行的百分比不能相加或相乘来推断组合后的结果。*

下面的 **表格** 比较了图 3 所示的原始基线（在提交 `d0a75654368a470d8484e3ea45b06e500fee57af` 处测得）与记录下来的组合推理服务配置，显示的是三次运行的均值延迟，不带相应的 SD 值。基线禁用了 SWA bounded replay，`--chunked-prefill-size` 和 `--max-prefill-tokens` 都使用 8,192；组合配置则启用了 bounded replay 并使用 16,384 token 的 chunk。这些是配置层面的结果，而不是对任何单项运行时改动的单独测量。

| 缓存命中标签 / 并发 | TTFT，基线 → 组合（ms） | TPOT，基线 → 组合（ms/token） | E2E，基线 → 组合（ms） | E2E 降幅 |
| --- | --- | --- | --- | --- |
| 50% / 4 | 6,245 → 1,876 | 2.27 → 2.56 | 7,402 → 3,182 | 57.0% |
| 50% / 8 | 13,583 → 4,249 | 2.30 → 2.36 | 14,759 → 5,457 | 63.0% |
| 70% / 8 | 8,061 → 2,097 | 2.28 → 2.46 | 9,228 → 3,352 | 63.7% |
| 70% / 16 | 17,160 → 5,359 | 2.27 → 2.47 | 18,322 → 6,623 | 63.9% |
| 90% / 8 | 1,368 → 807 | 3.07 → 3.30 | 2,938 → 2,495 | 15.1% |
| 90% / 16 | 2,846 → 1,104 | 3.17 → 3.94 | 4,465 → 3,115 | 30.2% |
| 90% / 24 | 5,058 → 1,302 | 3.09 → 4.32 | 6,637 → 3,511 | 47.1% |
| 90% / 32 | 7,189 → 1,512 | 3.16 → 4.80 | 8,803 → 3,967 | 54.9% |

最高的 E2E 降幅为 **63.9%**，出现在 70% 标签、并发 16 处，该记录用例的 **基线/组合延迟比为 2.77**。最大的 TTFT 降幅为 **79.0%**，出现在 90% 标签、并发 32 处。这两个最大值出现在不同的用例中。它们并不能证明吞吐量有所提升，也不能证明满足某种联合的尾延迟 SLA。

在全部八个用例中，TPOT 都 **升高了 2.6%–51.9%**。在 90%/并发 32 时，它从 **3.16 ms/token 升到 4.80 ms/token**，尽管 TTFT 从 7,189 ms 降到了 1,512 ms。一种可能的解释是，更快的 Prefill 增加了 Decode 上同时活跃的请求数；要验证这一假设，需要与之匹配的 Decode 运行批次指标。每个验证步的 DSpark token 数则有助于区分是投机接受率发生了变化，还是 Decode 负载发生了变化。本文没有报告这些匹配的测量结果，因此 TPOT 上升的原因仍未确定。总体延迟收益描述的是这种以输入为主的 64K 输入/512 输出负载，应当结合生成侧的开销一起解读。

### 组合配置的 GSM8K 准确率

所附的 **最终组合配置** 在 **1,319 道 single-shot GSM8K 题目**上得分 **95.38%**，而基线截图中为 **96.74%**，观察到的差异为 **1.36 个百分点**。最终运行有 **0.00% 的请求错误**，输出截断率为 **0.08%**。得分较低的原因仍未确认；第 6 节讨论了我们关于 bounded replay 的假设及其局限。这些截图报告的是 GSM8K 的结果；它们本身并不能证明长上下文质量一致或数值等价。

![所有优化组合后的 GSM8K 准确率](/images/blog/deepseek-v41-h200-pd/Final-optimization-integration-acc.png)

***图 32.** 所有优化组合后的 GSM8K 评估：1,319 道 single-shot 题目上准确率 95.38%。基线结果见图 4。*

## 复现

要复现这些 1P1D 实验，请从共同的开发提交 `d0a75654368a470d8484e3ea45b06e500fee57af` 出发，并应用相应章节开头列出的改动和设置。每项对比都按照该章节的基线配置和优化后配置进行。

启动 Prefill 和 Decode 服务器，再启动 router，然后运行下面的准确率评估和性能评估。全程使用「测量设置」中链接的共享模型权重。对每次运行，记录确切的 SGLang 版本及所应用的补丁、模型权重版本、tokenizer 版本，以及 CUDA 和各依赖项的版本。

### Prefill 与 Decode 启动命令

为 Prefill 分配四张 H200 GPU，使用 TP4 / CP4 / EP4；为 Decode 分配四张，使用 TP4 / DP4 / EP4。下面所有配置都使用 **interleave 模式的 CP，并禁用 Prefill CUDA 图**。按各章节的描述选择实验所用的代码和设置；此表汇总了启动参数上的差异。

| 对比项 | Prefill chunk 大小，基线 → 优化后 | Prefill 上的 bounded replay，基线 → 优化后 |
| --- | --- | --- |
| 原始基线（图 3） | 8192（仅基线） | off（仅基线） |
| 第 1 节：分数宽度对齐 | 8192 → 8192 | off → off |
| 第 2 节：仅候选打分 | 8192 → 8192 | off → off |
| 第 3 节：epilogue 融合 | 8192 → 8192 | off → off |
| 图 21：第 1–3 节组合 | 8192 → 8192 | off → off |
| 第 4 节：更大的 chunk | 8192 → 16384 | off → off |
| 第 5 节：MoE reduce-scatter | 16384 → 16384 | off → off |
| 第 6 节：bounded replay 与 CP/DSpark 修复 | 16384 → 16384 | off → on |
| 整体组合对比 | 8192 → 16384 | off → on |

把 `CHUNK_SIZE` 设为表中对应列所要求的值。bounded replay 关闭时保持 `BOUNDED_REPLAY_ARGS=()`；开启时把它设为 `(--enable-decoder-swa-bounded-replay)`。对于图 3 中的原始基线，使用提交 `d0a75654368a470d8484e3ea45b06e500fee57af`、`CHUNK_SIZE=8192` 和 `BOUNDED_REPLAY_ARGS=()`。共享的 Prefill 命令把 `CHUNK_SIZE` 同时应用于 `--chunked-prefill-size` 和 `--max-prefill-tokens`。尽管名字里带 decoder，bounded-replay 这个 flag 是在 Prefill worker 上启用的。在这套 CP/bounded-replay 配方中，请保持 Prefill 图处于禁用状态。

服务器命令和基准测试脚本使用 `/models/DeepSeek-V4.1-Flash/` 存放「测量设置」中链接的模型权重的本地副本。如果你本地的目录不同，请同时更新 `--model-path` 和 `MODEL_PATH`。

共享的 Prefill 启动命令

```
# Default: original baseline, Sections 1–3, Figure 21, or Section 4's 8K baseline.
CHUNK_SIZE=8192
BOUNDED_REPLAY_ARGS=()
# Set CHUNK_SIZE=16384 where required by the table.
# When bounded replay is on, also use:
# BOUNDED_REPLAY_ARGS=(--enable-decoder-swa-bounded-replay)

GLOO_SOCKET_IFNAME=bond0 NCCL_SOCKET_IFNAME=bond0 CUDA_VISIBLE_DEVICES=0,1,2,3 MC_TE_METRIC=1 MC_SLICE_SIZE=262144 MC_TE_METRIC_INTERVAL_SECONDS=1 MC_INTRA_NVLINK=true \
MC_INTRANODE_NVLINK=true SGLANG_MOONCAKE_CUSTOM_MEM_POOL=INTRA_NODE_NVLINK SGLANG_DISAGGREGATION_ALL_CP_RANKS_TRANSFER=1 SGLANG_HUMMING_INPUT_QUANT_CONFIG='{"dtype": "float8e4m3"}' \
sglang serve --trust-remote-code --language-model-only --model-path /models/DeepSeek-V4.1-Flash/ --tp 4 --ep 4 --enable-prefill-cp --cp-strategy interleave \
--cuda-graph-backend-prefill disabled --moe-runner-backend humming --moe-a2a-backend none --nnodes 1 --node-rank 0 --disaggregation-mode prefill \
--dist-init-addr 127.0.0.1:5557 --disaggregation-transfer-backend mooncake --speculative-algorithm DSPARK --max-running-requests 256 \
--chunked-prefill-size "${CHUNK_SIZE}" --max-prefill-tokens "${CHUNK_SIZE}" --swa-full-tokens-ratio 0.05 --mem-fraction-static 0.85 --detokenizer-worker-num 8 \
--tokenizer-worker-num 8 "${BOUNDED_REPLAY_ARGS[@]}" --host 127.0.0.1 --port 30011
```

共享的 Decode 启动命令（在另一个终端中运行）

```
GLOO_SOCKET_IFNAME=bond0 NCCL_SOCKET_IFNAME=bond0 CUDA_VISIBLE_DEVICES=4,5,6,7 MC_TE_METRIC=1 MC_SLICE_SIZE=262144 MC_TE_METRIC_INTERVAL_SECONDS=1 MC_INTRA_NVLINK=true \
MC_INTRANODE_NVLINK=true SGLANG_MOONCAKE_CUSTOM_MEM_POOL=INTRA_NODE_NVLINK SGLANG_DISAGGREGATION_ALL_CP_RANKS_TRANSFER=1 SGLANG_HUMMING_INPUT_QUANT_CONFIG='{"dtype": "float8e4m3"}' \
SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE=1 SGLANG_DSV41_ENGRAM_HOST_TABLE_LAYOUT=per_rank \
sglang serve --trust-remote-code --language-model-only --model-path /models/DeepSeek-V4.1-Flash/ --tp 4 --dp 4 --ep 4 --enable-dp-attention --enable-dp-lm-head \
--moe-runner-backend humming --moe-a2a-backend none --disaggregation-mode decode --cuda-graph-max-bs-decode 256 --disaggregation-transfer-backend mooncake \
--speculative-algorithm DSPARK --max-running-requests 384 --swa-full-tokens-ratio 0.05 --mem-fraction-static 0.85 --detokenizer-worker-num 8 --tokenizer-worker-num 8 \
--host 127.0.0.1 --dist-init-addr 127.0.0.1:5757 --port 30012
```

### Router 启动命令

等两个 worker 都就绪后再启动 router，使用它们各自的 Prefill 和 Decode 端点。让准确率请求和性能请求都经过 router，以便它们走完整的 PD 推理服务路径。在每组基线/优化后对比内部，保持 router 配置固定不变。

```
python -m sglang_router.launch_router \
    --pd-disaggregation \
    --prefill-policy round_robin \
    --decode-policy round_robin \
    --prefill http://127.0.0.1:30011 8761 \
    --decode http://127.0.0.1:30012 \
    --host 127.0.0.1 \
    --disable-circuit-breaker \
    --port 8009
```

### 准确率评估脚本

通过 router 端点运行 GSM8K。使用与所要复现的结果相对应的评估配置和样本数，并在基线运行和优化后运行之间保持提示词格式和生成设置一致。记录准确率、请求错误和被截断的输出。

```
sgl-eval run gsm8k --base-url http://127.0.0.1:8009/v1 --num-threads 64 --max-tokens 2048
```

### 性能基准测试脚本

对于所选的服务器配置，下面的脚本会 **对每个缓存命中率与并发用例各调用基准测试三次**，**每次运行 512 个请求外加 10 个预热请求**。把负载发送到 router，并在单独衡量某项优化时保持输入数据、模型权重、生成设置和流式配置固定不变。保留每次运行的 TTFT-mean、TPOT-mean、E2E-mean 以及成功和失败的请求计数。三次运行结束后，用 `statistics.mean()` 和 `statistics.stdev()`（样本标准差，等价于 `ddof=1`）对每个指标的三次运行均值做汇总，在同时报告两个统计量的地方沿用截图中的 mean/SD 格式。脚本只负责运行基准测试；对其结果做汇总是单独的一步。对基线配置和优化后配置应用同一套流程。

```
MODEL_PATH="/models/DeepSeek-V4.1-Flash"
DATASET_PATH="/dataset/ShareGPT_V3_unfiltered_cleaned_split.json"

HOST="127.0.0.1"
PORT="8009"
BACKEND="sglang"

SYS_INPUT_LENS=(61440 46080 32768)
QUE_INPUT_LENS=(4096 19456 32768)
OUTPUT_LENS=(512)
NUM_PROMPTS=512

for i in "${!SYS_INPUT_LENS[@]}"; do
  sys_input_len=${SYS_INPUT_LENS[$i]}
  que_input_len=${QUE_INPUT_LENS[$i]}

  if [[ $i -eq 0 ]]; then
    CONCURRENCY_LIST=(8 16 24 32)
  elif [[ $i -eq 1 ]]; then
    CONCURRENCY_LIST=(8 16)
  else
    CONCURRENCY_LIST=(4 8)
  fi

  for osl in "${OUTPUT_LENS[@]}"; do
    for concurrency in "${CONCURRENCY_LIST[@]}"; do

      for ((iii=1; iii<=3; iii++)); do
        python3 -m sglang.bench_serving \
          --model "${MODEL_PATH}" \
          --host "${HOST}" \
          --port "${PORT}" \
          --backend "${BACKEND}" \
          --dataset-path "${DATASET_PATH}" \
          --num-prompts "${NUM_PROMPTS}" \
          --dataset-name generated-shared-prefix \
          --gsp-num-groups 1 \
          --gsp-prompts-per-group "${NUM_PROMPTS}" \
          --flush-cache \
          --gsp-system-prompt-len "${sys_input_len}"  \
          --gsp-question-len "${que_input_len}"  \
          --gsp-output-len "${osl}" \
          --max-concurrency "${concurrency}" \
          --warmup-requests 10
      done
    done
  done
done
```

## 附录：证据与 PR 链接

共同的开发起始提交是 `d0a75654368a470d8484e3ea45b06e500fee57af`。第 1–3 节从这一版本出发，独立评估各自的改动。第 4 节从这一版本出发，并把第 1–3 节的改动一并 cherry-pick 进来。第 5 节和第 6 节各自建立在第 1–4 节的优化之上，分别加入 MoE 输出 reduce-scatter 和 bounded replay。第 5 节的基线测量是单独报告的；第 6 节以第 4 节报告的结果作为基线。

截至 2026 年 11 月 10 日，基础性的 [PR #40323](https://github.com/sgl-project/sglang/pull/40323) 以及本文讨论的全部六个 PR（[#45794](https://github.com/sgl-project/sglang/pull/45794)、[#46003](https://github.com/sgl-project/sglang/pull/46003)、[#45807](https://github.com/sgl-project/sglang/pull/45807)、[#47247](https://github.com/sgl-project/sglang/pull/47247)、[#46777](https://github.com/sgl-project/sglang/pull/46777) 和 [#47406](https://github.com/sgl-project/sglang/pull/47406)）均已合并。main 分支上的提交 ID 2d93fbfe5115131dd443dcbccde4426270119d6b 已经包含上述所有 PR。下面列出的被检查版本固定了用于讲解的实现；它们并不是一份完整的基准测试版本清单，并且可能早于某个 PR 的最终 head：

- [#45794: 9a8995ba0064ace674b9186404194268273ec575](https://github.com/BJWang-ant/sglang/commit/9a8995ba0064ace674b9186404194268273ec575)
- [#47406: f274754cb12fdefba511c05137257410df00dea5](https://github.com/BJWang-ant/sglang/commit/f274754cb12fdefba511c05137257410df00dea5)
- [#47247: f065f3d1747afacdca9982208e3d2e952dd08f09](https://github.com/BJWang-ant/sglang/commit/f065f3d1747afacdca9982208e3d2e952dd08f09)
- [#46003: 772a4a1c754c9c85edfec8aabef9b9edee460545](https://github.com/BJWang-ant/sglang/commit/772a4a1c754c9c85edfec8aabef9b9edee460545)
- [#45807: 619d461d452445dbeb171d4f6f9a9e788513e40e](https://github.com/BJWang-ant/sglang/commit/619d461d452445dbeb171d4f6f9a9e788513e40e)
- [#46777: 70e5eccaf1e70045654074d175bcc7680051267a](https://github.com/BJWang-ant/sglang/commit/70e5eccaf1e70045654074d175bcc7680051267a)
