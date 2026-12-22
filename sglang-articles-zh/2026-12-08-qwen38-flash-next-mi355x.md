---
title: "Qwen3.8‑Flash‑Next 在 AMD Instinct™ MI355X 上：基于 SGLang 的快速推理服务与优化"
title_en: "Qwen3.8‑Flash‑Next on AMD Instinct™ MI355X: Fast Serving and Optimization with SGLang"
author: "Nikolai Protasov, Christian Gilli, Chang Liu, Amanzhol Salykov, Chun Fang, and Andy Luo — AMD"
date: "December 8, 2026"
source: https://lmsys.org/blog/2026-12-08-qwen38-flash-next-mi355x/
translated: 2026-12-22
previewImg: /images/blog/qwen38-flash-next-mi355x/inferencex_qwen3.8_flash_next.png
type: blog
---

# Qwen3.8‑Flash‑Next 在 AMD Instinct™ MI355X 上：基于 SGLang 的快速推理服务与优化

> 原文：[Qwen3.8‑Flash‑Next on AMD Instinct™ MI355X: Fast Serving and Optimization with SGLang](https://lmsys.org/blog/2026-12-08-qwen38-flash-next-mi355x/) · LMSYS Blog · Nikolai Protasov, Christian Gilli, Chang Liu, Amanzhol Salykov, Chun Fang, and Andy Luo — AMD

Nikolai Protasov, Christian Gilli, Chang Liu, Amanzhol Salykov, Chun Fang, and Andy Luo — AMD 2026 年 12 月 8 日

本页目录

- [InferenceX AgentX 上的吞吐量与交互性](#inferencex-agentx-上的吞吐量与交互性)
- [模型架构与 checkpoint](#模型架构与-checkpoint)
- [在 MI355X 上剖析解码](#在-mi355x-上剖析解码)
- [1. QSA 解码在 batch 8 时让 256 个计算单元中的 240 个空闲](#1-qsa-解码在-batch-8-时让-256-个计算单元中的-240-个空闲)
- [把 KV 位置拆分到多个工作组](#把-kv-位置拆分到多个工作组)
- [直接从 KV 缓存读取](#直接从-kv-缓存读取)
- [2. 八个 wave 计算了同一个 HC 下投影](#2-八个-wave-计算了同一个-hc-下投影)
- [让每个 wave 拥有自己的 k 切片](#让每个-wave-拥有自己的-k-切片)
- [3. 一个 dtype 检查在 ROCm 上禁用了融合的 QSA 索引器](#3-一个-dtype-检查在-rocm-上禁用了融合的-qsa-索引器)
- [低并发下的 FlyDSL monokernel](#低并发下的-flydsl-monokernel)
- [致谢](#致谢)
- [测试配置与免责声明](#测试配置与免责声明)

在单张 AMD Instinct™ MI355X GPU 上，我们用 SGLang 服务 Qwen3.8-Flash-Next，在 80 个并发编码智能体下达到了 **232,600 tokens/s** 的总吞吐量。只有 1 个智能体时，P90 交互性达到 **每用户 391 tokens/s**。这两项数据都是在 InferenceX AgentX 上测得的，它会回放多轮编码会话。

Qwen3.8-Flash-Next 是一个开放权重的专家混合（MoE）模型，预览了 Qwen4 架构。它把强大的编码与智能体能力和超稀疏架构结合在一起。当上下文在多轮对话中不断增长时，Gated DeltaNet（GDN）和 Qwen 稀疏注意力（QSA）有助于保持推理的高效。

在 AMD，我们与 SGLang 社区合作，针对交互式编码和高吞吐推理服务两种场景对 Qwen3.8-Flash-Next 进行了优化。我们针对 MI355X 的 256 个计算单元调优了内核网格，把矩阵运算映射到其 MFMA 指令上，并为低并发场景把多层融合成一个 FlyDSL 单内核（monokernel）。你可以按照 [SGLang cookbook](https://docs.sglang.io/cookbook/autoregressive/Qwen/Qwen3.8-Flash-Next#hw=mi355x&variant=default&quant=mxfp4&strategy=balanced&nodes=single&pleOffload=auto) 中的命令复现我们的 AgentX 结果。

## InferenceX AgentX 上的吞吐量与交互性

AgentX 的 trace 包含带共享前缀的长提示词以及对子智能体的调用。我们在六个并发级别（1、2、12、24、48 和 80 个智能体）上各回放了一小时。总吞吐量统计的是每 GPU 的输入与输出 token 总数。

AgentX 把 [P90 交互性](https://github.com/SemiAnalysisAI/InferenceX/blob/5f14ee3db67556db26abd0117f6a1ab750ca17d2/inferencex-e2e/infx/results/agentic/request_metrics.py)定义为第 90 百分位的 token 间延迟（以秒计）的倒数。它衡量的是用户收到输出 token 的速度。

我们使用原生多 token 预测（MTP），3 个草稿步（4 个草稿 token）。对于这一配置，AgentX 使用 [每个验证步骤 2.32 个 token](https://github.com/SemiAnalysisAI/InferenceX/blob/main/inferencex-e2e/infx/golden_al_distribution/qwen3.8-flash-next-fp8__mtp__native__default-default.yaml) 的合成接受长度。InferenceX 是在 SPEED-Bench 编码提示词上测得这一平均值的。交互性取决于这一假设，在只有一两个智能体时尤其如此。NVIDIA B200 和 B300 的运行则使用各自草稿长度对应的平均值。

![MI355X、B300 和 B200 上每 GPU 总吞吐量与 P90 交互性的关系](/images/blog/qwen38-flash-next-mi355x/inferencex_qwen3.8_flash_next.png)

***图 1.** 2026 年 12 月 7 日采集的 Qwen3.8-Flash-Next 在 SGLang 中的 InferenceX AgentX 结果。*

在图 1 右侧单智能体的那个点上，MI355X（TP1）的总吞吐量为 16,400 tokens/s。最接近的 B300 数据点约为每用户 370 tokens/s、每 GPU 5,000 tokens/s。[B300 基准](https://github.com/SemiAnalysisAI/InferenceX/pull/4683)在低并发下同时使用了单 GPU 和四 GPU 两种配置。图中并未标明这个点来自哪一种配置。

当我们把并发从 24 个智能体增加到 80 个时，MI355X 的吞吐量从约 125,000 tokens/s 上升到 232,600 tokens/s。在 80 个智能体时，P90 交互性约为每用户 27 tokens/s。在这一范围内，MI355X 在相近的交互性下达到或超过了 B300 的吞吐量，并且始终高于 B200 的曲线。

在高并发下，带共享前缀的长提示词占据了大部分工作。预填充速度和缓存容量与解码速度同样重要。在 48 和 80 个智能体时，我们使用 HiCache 把 KV 数据卸载到主机内存。对于一两个智能体的情况，我们把多层融合成一个内核来缩短每个验证步骤。

## 模型架构与 checkpoint

Qwen3.8-Flash-Next 有 48 层，分为 12 个块。在每个块中，三层 Gated DeltaNet 之后接一层 Qwen 稀疏注意力。

![三层 Gated DeltaNet 和一层 Qwen 稀疏注意力构成一个块。四条残差流贯穿整个块。](/images/blog/qwen38-flash-next-mi355x/architecture.png)

***图 2.** Qwen3.8-Flash-Next 的 12 个块之一。*

36 个 GDN 层中的每一层都为每个请求维护一个大小固定的循环状态，因此随着上下文增长，其解码开销保持不变。在 12 个 QSA 层中，一个学习得到的索引器为每个查询选择过去的位置。24 个查询头共享 2 个维度为 256 的 KV 头。

该模型让四条宽度为 2,560 的残差流贯穿全部 48 层。一个门控超连接（gated hyper-connection, HC）在注意力之前把四条流混合成一个输入，在 MoE 之前再混合一次。这个混合操作本身很小，但每一步在每一层都要为它付出两次代价。

对于投机解码，一个内置的 MTP 层负责起草 token，由目标模型在一次前向传播中验证。我们使用 [AMD Quark](https://github.com/amd/quark) 把草稿模型和目标模型中的 MoE 专家都量化为 MXFP4，使二者可以使用相同的内核。该 [checkpoint](https://huggingface.co/amd/Qwen3.8-Flash-Next-Quark-MXFP4-AttnFP8-PLEFP8) 占用 MI355X 288 GB HBM3E 中的约 116 GB，为大容量 KV 缓存留出了空间。

## 在 MI355X 上剖析解码

我们用 `rocprofv3` 抓取 Perfetto trace，按 GPU 耗时对内核排序，并用 `rocprof-compute` 对最昂贵的那些内核做性能分析。下面三项改动各自有单独的 AgentX 基准，使用各自的基线和并发级别。

### 1. QSA 解码在 batch 8 时让 256 个计算单元中的 240 个空闲

SGLang 使用 `_sparse_gqa_chunk_prefill`——一个 Triton 预填充内核——来做 QSA 解码。在 batch 为 8 时，它运行了 69.5 µs。把 batch 翻倍几乎不改变耗时（69.7 µs）。

这里的 *batch* 指的是查询行数，每个查询 token 一行。在普通解码中，每个请求贡献一行。按照我们的 MTP 设置，每个请求在每个验证步骤贡献四行，因此两个请求就是 8 行。

MI355X 有 256 个计算单元（CU），每个可容纳 32 个 wave。该内核为每个查询行和每个 KV 头启动一个含 8 个 wave 的工作组。由于有两个 KV 头，8 行只对应 16 个工作组。

| Triton 内核 | 8 个查询行 | 16 个查询行 |
| --- | --- | --- |
| 工作组 | 16 | 32 |
| 有工作的 CU | 256 个中的 16 个（6%） | 256 个中的 32 个（13%） |
| 启动的 wave 数（8,192 个槽位） | 128 | 256 |
| CU 利用率 | 5.4% | 10.8% |
| 内核耗时 | 69.5 µs | 69.7 µs |

*表 1. Triton 内核在 8 个和 16 个查询行时的表现，分别对应并发 2 和 4 时的 MTP 验证。*

在 8 行时，256 个 CU 中有 240 个在整个 70 µs 期间都处于空闲状态。在 16 行时，有 224 个如此。把 batch 翻倍让忙碌的 CU 数量翻倍，但每个工作组仍须独自遍历全部 2,051 个被选中的位置。需要 128 行才能让每个 CU 都分到一个工作组。

每个忙碌的 CU 只运行一个工作组，仅占其 32 个 wave 槽位中的 8 个。内核把共享同一个 KV 头的 12 个查询头填充到 16 个。这 16 个恰好可以放进一个矩阵融合乘加（matrix fused multiply-add, MFMA）tile，因此 8 个 wave 算出的注意力分数完全相同。每 32 个位置，工作组发出 144 条 MFMA，而它实际只需要 32 条。

#### 把 KV 位置拆分到多个工作组

我们把遍历 2,051 个位置的循环拆分到多个工作组上。在 batch 8 时，我们对每行、每个 KV 头使用 11 个分片（split），因此网格从 16 个工作组增加到 176 个。每个工作组有 4 个 wave，每个 wave 处理一组不同的 16 个位置。三轮下来每个分片最多可覆盖 192 个位置。

[AITER 的 FlyDSL 内核](https://github.com/ROCm/aiter/pull/6670) 根据 CU 数量和 batch 大小选择 `num_splits`。每个工作组写出一个部分输出 `O`、一个最大值 `m` 和一个和 `l`。一个归约内核使用在线 softmax 公式把这些部分结果合并起来。[SGLang 在 gfx950 上使用这个 split-KV 内核做 QSA 解码](https://github.com/sgl-project/sglang/pull/45196)。

| 启动配置 | Triton | FlyDSL split-KV |
| --- | --- | --- |
| 网格 | 8 行 × 2 个 KV 头 | 8 行 × 2 个 KV 头 × 11 个分片 |
| 工作组 | 16 | 176 |
| 每个工作组的 wave 数 | 8 | 4 |
| Tile | 16 个头 × 32 个位置 | 每个 wave 16 个头 × 16 个位置（一个 16 × 16 × 32 的 MFMA tile） |
| 每个工作组的循环 | 65 步，每步 32 个位置 | 3 轮，每轮 64 个位置 |

*表 2. 拆分 KV 位置前后 batch 8 时的 QSA 解码。*

![batch 8 时 QSA 解码的工作划分，split-KV 之前与之后](/images/blog/qwen38-flash-next-mi355x/shape_qsa_split_kv.svg)

***图 3.** batch 8 时两种内核如何为一个查询行和一个 KV 头划分工作。*

![Triton 和 FlyDSL 在 batch 大小 1 到 128 时的 CU 利用率](/images/blog/qwen38-flash-next-mi355x/shape_qsa_batch.png)

***图 4.** 32K 上下文长度下的 QSA 解码。图中标注给出了每个 batch 大小下的工作组数量（`rocprof-compute`）。*

在 batch 8 时，CU 利用率从 5.4% 上升到约 46%。在 batch 32 及以上时超过了 70%。在 batch 1 时，即使是 split-KV 也只达到 8%，因为 128 个位置的最小分片大小把网格限制在了 34 个工作组。

如果我们只在 batch 128 下做性能分析，就会漏掉这个问题。在那种情况下两种内核都启动 256 个工作组。请在你实际服务的 batch 大小下查看 `Grid Size` 和 `CU Utilization`。

#### 直接从 KV 缓存读取

![四个 Triton 内核耗时 103 µs。FlyDSL 的注意力内核和归约内核合计耗时 25.9 µs。](/images/blog/qwen38-flash-next-mi355x/shape_qsa_trace.png)

***图 5.** batch 16、32K 上下文长度下的一次 QSA 解码调用（`rocprofv3`）。*

在这份 trace 中，原来的注意力内核耗时 69.1 µs（表 1 中那次单独运行为 69.7 µs）。FlyDSL 注意力内核耗时 22.3 µs，归约又用去 3.5 µs。即使算上归约，注意力也快了 2.7×。

整个调用从 103 µs 降到了 25.9 µs（4.0×），因为我们还去掉了三个用来准备输入的内核。Triton 预填充内核原本期望每一行的 key 和 value 在一个缓冲区中首尾相接地排布，并为每一行给出一个偏移量。

- `_fa2_valid_counts` 和 `_fa2_prefix_sum` 统计每一行中的有效位置（`0 ≤ position < sequence length`）并计算偏移量（约 9 µs）。
- `_compact_kv` 在 `req_to_token` 中查找每个被选中的位置，并把 key 和 value 复制到缓冲区中（24.8 µs）。在 batch 16 时，这意味着要向 HBM 写入 67 MB，而目的仅仅是让注意力内核再把它读回来。

FlyDSL 内核读取每一行的 top-k 位置，跳过无效的位置，并使用 `req_to_token` 直接从缓存中加载 key 和 value。整个调用耗时 25.9 µs，仅比原来那次 67 MB 的复制多一点点。

在启用 MTP 的情况下，我们对 32K 上下文长度、8 个请求的 40 个解码步骤做了性能分析。QSA 注意力在 GPU 时间中的占比从 9.4% 降到了 2.8%。

在 AgentX 并发 16 时，中位交互性上升了 12.6%，从每用户 127.4 tokens/s 升至 143.5 tokens/s。token 间延迟中位数下降了 11.2%，从 7.85 ms 降至 6.97 ms；吞吐量上升了 3.3%，从每 GPU 78,957 tokens/s 升至 81,530 tokens/s。我们在一张 MI355X 上分别把新内核和基线（`main` 分支的 `e5739babc1`）各运行了一小时，两次运行的模拟接受长度均为 2.32。

### 2. 八个 wave 计算了同一个 HC 下投影

在 batch 1 时，我们在每个超连接上花费的 43.5 µs 中，有 32 µs 花在了 `_hc_mix_persistent_kernel` 上。`rocprof-compute` 中的指令计数暴露了问题所在。我们预期是 12,800 条 MFMA，实际却看到 57,600 条。

HC 混合使用两个矩阵-向量乘法（GEMV）。下投影把四条残差流从 10,240 个值缩减到 320 个。上投影再把它们扩展回 10,240 个。在 batch 1 时，Triton 把唯一的输入行填充到 16 行。

每条 MFMA 对归约维度 `k` 的 32 个元素计算一个 16 × 16 的输出 tile。用输出 tile 的数量乘以 `k / 32`，两个投影得到的指令数是相同的。

```
down    320 outputs      20 tiles × (10,240 / 32) = 6,400 MFMAs
up   10,240 outputs     640 tiles × (   320 / 32) = 6,400 MFMAs
```

Triton 内核对这两个乘积都使用每个工作组 8 个 wave。对于 `tl.dot`，Triton 以整个 16 × 16 tile 为单位把输出划分给各个 wave，而不会在它们之间拆分 `k`。

上投影每一步产生 128 个输出。这是 8 个 tile，每个 wave 一个，所以它发出的正好是我们预期的 6,400 条 MFMA。下投影一次只产生 32 个输出。8 个 wave 全都计算这两个 tile，因此仅下投影就发出 8 × 6,400 = 51,200 条 MFMA。两个投影合计发出的指令数是数学所需数量的 4.5×。

在 batch 1 时，GEMV 是受内存限制的。矩阵核心有余力，但一个忙于计算副本的 wave 不会去加载下一批权重。在一张带宽为 8 TB/s 的 GPU 上，我们读取权重的速度只有 0.43 TB/s。

#### 让每个 wave 拥有自己的 k 切片

我们为下投影和上投影分别设置了独立的内核，这样就可以按照各自计算的乘积来调整每个工作组的规模。`hc_mix` 的 [AITER FlyDSL 实现](https://github.com/ROCm/aiter/pull/5993) 引入了这种拆分，我们把它[集成到了 SGLang 中](https://github.com/sgl-project/sglang/pull/41880)。我们做性能分析的是[融合版本](https://github.com/sgl-project/sglang/pull/48648)。该版本还把每条残差流的 RMSNorm 以及合并步骤中的 inject 投影也折叠进了这个混合操作。

在 batch 1 时，下投影有 20 个输出 tile。inject 投影为其填充到 16 个的 4 个输出再增加一个 tile。我们把 `k` 拆成 32 个切片，并为每个 tile 与切片的组合分配一个专属的 wave。这就是 21 × 32 = 672 个单 wave 工作组。

在 trace 中我们启动了 704 个工作组。多出来的 32 个计算 RMSNorm 所需的平方和，每条残差流一个。当上一个合并步骤已经算出这些和时，我们就跳过网格中的那一列。

一个归约内核把每个 tile 的 32 个部分结果相加。上投影在 640 个 wave 中运行，每个 16 列的 tile 一个。

![HC 下投影 GEMV，之前与之后](/images/blog/qwen38-flash-next-mi355x/mma_hc_waves.svg)

***图 6.** 在 Triton 中，全部 8 个 wave 都计算两个输出 tile。在 FlyDSL 中，每个 wave 只为自己那个 k 切片计算一个 tile。*

![原混合内核的 MFMA 数为 57,600，两个新内核分别为 6,720 和 6,400](/images/blog/qwen38-flash-next-mi355x/mma_hc_mfma.png)

***图 7.** batch 1 时 HC 混合的 wavefront 数和 MFMA 数（`rocprof-compute`）。*

下投影内核现在发出 6,720 条 MFMA，其中包括 inject 投影的 320 条。计算平方和的工作组一条也不发出。上投影仍然使用 6,400 条 MFMA。总体上，指令数从 57,600 降到了 13,120，减少了 4.4×。

权重带宽上升到了 1.6–1.8 TB/s。即使算上多出来的归约内核，batch 1 时每个超连接的耗时也从 43.5 µs 降到了 16.0 µs（2.7×）。

对于并发 24 时的 AgentX 对比，我们使用 `SGLANG_ROCM_OPT_QWEN4_FUSED_HC=1` 运行了一次，并与 `main` 分支 `3fa242f27c` 上两次运行的平均值进行比较。三次运行都在一张 MI355X 上进行了一小时，模拟接受长度均为 2.32。

P90 交互性上升了 15.0%，从每用户 53.9 tokens/s 升至 62.0 tokens/s；P90 token 间延迟下降了 13.0%，从 18.56 ms 降至 16.14 ms。吞吐量上升了 5.6%，从每 GPU 108,512 tokens/s 升至 114,575 tokens/s。

### 3. 一个 dtype 检查在 ROCm 上禁用了融合的 QSA 索引器

在 CUDA 上，SGLang 使用两个融合内核来为 QSA 索引器准备查询和键。在 ROCm trace 的同一位置，我们数出了 44 个 PyTorch 内核。其中 38 个只在一两个工作组上运行。在 batch 8 时，这 44 个内核合计每层耗时 125 µs。

两个融合内核都以 `const float*` 的形式读取 RoPE 的正弦和余弦表，因此 `_use_fused_prep()` 会检查 `cos_sin_cache` 是否为 fp32。在 HIP 上，我们发现了三处旋转位置编码可能把它转换成 bf16 的地方。

- 在初始化时，旋转位置编码只在 CUDA 和 XPU 上把缓存保持为 fp32。
- 在第一次前向传播时，`base.py` 和 `mrope.py` 中的 `_match_cos_sin_cache_dtype` 会把缓存转换为查询的 dtype。
- `fallback_rotary_embedding` 同样会把缓存转换为查询的 dtype。

这些转换中的任何一个都足以触发回退到 eager 模式的 PyTorch。输出是正确的，日志中也没有任何异常。我们是通过对两份 trace 逐层统计内核数量才发现这一回退的。

我们[在 HIP 上于初始化时把缓存保持为 fp32](https://github.com/sgl-project/sglang/pull/41282)，并让后两条路径在设备之间移动它而不改变其 dtype。这张只读表为 256K 个位置各保存 64 个值。以 fp32 存储时它占用 64 MB，比 bf16 多 32 MB。

![QSA 索引器的准备工作，修复之前与之后](/images/blog/qwen38-flash-next-mi355x/dispatch_qsa_indexer.svg)

***图 8.** `cos_sin_cache` 的 dtype 决定了 SGLang 运行哪些内核。*

![使用 bf16 缓存时 QSA 索引器要用 44 个 eager 内核，使用 fp32 缓存时只需两个融合内核](/images/blog/qwen38-flash-next-mi355x/dispatch_qsa_indexer_trace.png)

***图 9.** batch 8 时一层的 QSA 索引器准备工作，包括图中紫色的查询和键投影（`rocprofv3`）。*

这两个融合内核合计耗时 10.7 µs。

- `qsa_index_q_prep_kernel`（5.8 µs）对索引查询应用 RMSNorm 和 MRoPE，把旋转过和未旋转的两半拼接起来，并把该 token 的键和 RoPE 位置存入一个可容纳四个 token 的环形缓冲区。
- 当缓冲区填满时，`qsa_index_k_compress_kernel`（4.9 µs）对四个键取平均，应用 RMSNorm 和 MRoPE，并把结果写入压缩键缓存。

两条路径也都运行相同的查询和键投影。把那个 GEMM 算在内，内核数从 45 个降到了 3 个，每层耗时从 131.3 µs 降到了 16.6 µs（7.9×）。

大多数 eager 内核运行 2–5 µs，其中很大一部分是启动和爬坡时间。在这份 trace 中，每层多出的 115 µs 累计起来，在 12 个 QSA 层上约为 1.4 ms 的 GPU 时间。在一次单独的服务端测量中，这一回退使每个解码步骤多花约 2.3 ms，大约占该步骤的 20%。

在并发 8 时，这一改动在一张 MI355X 上为时一小时的 AgentX 运行中把 P90 交互性提升了 75%。

| 指标 | bf16 缓存 | fp32 缓存 | 变化 |
| --- | --- | --- | --- |
| 中位交互性（每用户 tokens/s） | 91.2 | 117.1 | +28% |
| P90 交互性（每用户 tokens/s） | 45.3 | 79.4 | +75% |
| token 间延迟中位数 (ms) | 11.0 | 8.5 | −23% |
| 首 token 延迟中位数 (ms) | 1,020 | 739 | −28% |
| 吞吐量（每 GPU tokens/s） | 31,611 | 34,291 | +8.5% |

*表 3. 把 RoPE 缓存保持为 fp32 之前与之后并发 8 时的 AgentX 结果。*

## 低并发下的 FlyDSL monokernel

只有 1 个智能体时，单个 MTP 验证步骤耗时将近 14 ms。我们在这一步中数出了 1,600 多次内核启动。

![单个验证步骤跨越 1,600 多个内核，耗时近 14 ms](/images/blog/qwen38-flash-next-mi355x/before_mono.png)

***图 10.** 并发 1 时不使用 monokernel 的 MTP 验证。*

HIP 图已经处理了大部分启动开销。但 GPU 仍然必须把中间结果写入 HBM，供下一个内核读取。由于每个内核的工作量太少，这些读写占去了该步骤的大部分时间。

我们编写了一个[持久化 FlyDSL 内核](https://github.com/sgl-project/sgl-amd-mono/tree/main/sgl_amd_mono/qwen38_flash_next)，它用一次启动运行完整的一个四层块。第一个块是例外。我们把 token 嵌入、n-gram 历史更新和第一个 GDN 层放在一起运行，然后在第二次启动中运行其余三层。其余 11 个块各用一次启动。

![使用 FlyDSL monokernel 的 trace 显示同一个验证步骤耗时约 4 ms](/images/blog/qwen38-flash-next-mi355x/after_mono.png)

***图 11.** 并发 1 时使用 FlyDSL monokernel 的 MTP 验证。*

这使得[全部 48 层只需 13 次启动](https://github.com/sgl-project/sgl-amd-mono/blob/48b650ef3c794c4872a83048d5158932e9ac0356/sgl_amd_mono/qwen38_flash_next/gfx950/runner.py)。验证步骤耗时约 4 ms，比之前快了 3× 以上。对于图 1 中的运行，我们只在并发 1 和 2 时设置了 `--enable-amd-monokernel`。

## 致谢

我们感谢 Qwen 团队、SGLang 社区，以及本文工作所依托的 AMD SGLang、AITER、FlyDSL、Quark、ROCm 和 InferenceX 的贡献者。其中，我们要特别感谢来自 AMD 的 Fan Wu、Giovanni Guasti、Chun-Hung Yeh、Thomas Wang、Kanglin Wang、Bingxu Chen、Yi-Chih Cheng、Emmanuel Hung、Wun-guo Huang、Lingpeng Jin、Soga Lin 和 Hai Xiao。尤其感谢来自 SGLang 团队的 BBuf（Xiaoyu Zhang）、Kevin Mi 和 Zijie Xia。

## 测试配置与免责声明

图 1 中的 MI355X 结果于 2026 年 12 月在一台八 GPU AMD Instinct MI355X 节点的一张 GPU 上采集。[InferenceX 运行 47581187386](https://github.com/SemiAnalysisAI/InferenceX/actions/runs/47581187386) 使用 AIPerf 回放 AgentX trace，每个数据点 3,600 秒，并采用合成的 MTP 接受长度。

我们使用未打补丁的 cookbook 镜像 `lmsysorg/sglang-rocm:v1.0.0-rocm10-mi35x-20261202`。它包含 `00112d6981` 处的 SGLang `main` 分支、`581579ab` 处的 AITER 以及 `48b650ef` 处的 `sgl-amd-mono`。

结果会随硬件、软件版本、设置和负载而变化。这些数字仅用于说明，不构成任何性能保证。
