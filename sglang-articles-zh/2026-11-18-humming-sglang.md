---
title: "SGLang 中的 Humming：面向高效 MoE 推理服务的灵活低比特算子"
title_en: "Humming in SGLang: Flexible Low-Bit Kernels for Efficient MoE Serving"
author: "Ant Group Venus and SCT Teams, and the SGLang Team"
date: "November 18, 2026"
source: https://lmsys.org/blog/2026-11-18-humming-sglang/
translated: 2026-12-21
previewImg: /images/blog/humming-sglang/humming_sgl_preview.png
type: blog
---

# SGLang 中的 Humming：面向高效 MoE 推理服务的灵活低比特算子

> 原文：[Humming in SGLang: Flexible Low-Bit Kernels for Efficient MoE Serving](https://lmsys.org/blog/2026-11-18-humming-sglang/) · LMSYS Blog · Ant Group Venus and SCT Teams, and the SGLang Team

Ant Group Venus 与 SCT 团队及 SGLang 团队 2026 年 11 月 18 日

本页目录

- [一套后端覆盖多种量化表示](#一套后端覆盖多种量化表示)
- [一次准备，按负载特化](#一次准备按负载特化)
- [Hopper：紧凑的 MXFP4 存储，FP8 计算](#hopper紧凑的-mxfp4-存储fp8-计算)
- [Blackwell：更多原生计算路径](#blackwell更多原生计算路径)
- [将 Humming 接入 SGLang](#将-humming-接入-sglang)
- [在 SGLang 中使用 Humming](#在-sglang-中使用-humming)
- [H20-3e 上的推理服务结果](#h20-3e-上的推理服务结果)
- [预填充](#预填充)
- [解码](#解码)
- [理解这些结果](#理解这些结果)
- [基准测试细节](#基准测试细节)
- [后续计划](#后续计划)
- [Humming](#humming)
- [SGLang 集成](#sglang-集成)
- [致谢](#致谢)

[Humming](https://github.com/vllm-project/humming/tree/v0.1.18) 是一个轻量级、JIT 编译的算子库，面向量化的稠密模型与专家混合（MoE）推理。它与 SGLang 的集成将低比特检查点接到专用算子上，同时保留框架自身的路由、调度与分布式执行。

在 Humming 0.1.18 中，这一集成扩展到了更多的量化方案与 GPU 架构。本文介绍 Humming 如何准备权重、处理激活值，以及如何将计算映射到 Hopper 与 Blackwell。我们还为 SGLang 的 MoE runner 引入了一个共享的激活表达接口，并给出启用该集成后的结果。

在 [DeepSeek-V4.1-Flash-1017](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017) 上，在测试的长上下文场景中，Humming 相对 Marlin 在**相同 A16 精度下取得了 1.07–1.23× 的预填充加速**。我们将 FP8 专家激活作为一种部署选项单独评估，并同时给出其质量与投机解码接受率结果。

## 一套后端覆盖多种量化表示

MoE 推理同时面临两个挑战：庞大的专家权重存储，以及分配给每个专家的 token 数量不断变化。四比特权重减少了存储与访存流量，但要实现高效推理服务，还需要合适的反量化、Tensor Core 指令以及足够多的并行工作。对于同一个检查点，预填充与解码可能各自倾向于不同的执行策略。

Humming 将量化数据的表示与其执行策略分离开来。相互兼容的格式共享数据搬运、反量化、矩阵乘法与输出处理等组件。该库支持稠密与 MoE GEMM、低比特整数与浮点权重，以及多种激活精度。具体支持哪些组合取决于 GPU、缩放因子格式与张量布局；[带版本号的配置指南](https://github.com/vllm-project/humming/blob/v0.1.18/docs/config.md) 定义了这些约定。

检查点可以保持其紧凑表示，由运行时为当前设备与负载选择兼容的计算路径。

## 一次准备，按负载特化

在模型加载时，Humming 将受支持的检查点张量与元数据转换为统一的权重与输入 schema。填充、转置、交织与缩放因子重排等操作在请求热路径之外完成，为执行做好准备。

三个配置层让这些职责保持清晰。`LayerConfig` 描述形状、数值格式、量化与存储布局。`ComputeConfig` 描述稠密、索引或分组执行以及累加语义。`TuningConfig` 选择分块（tile）形状、数据传输、流水线级数与调度。相互兼容的计算选择可以复用已准备好的权重；而更改存储布局或目标架构则需要重新准备。

在推理时，统一的 [`process_input`](https://github.com/vllm-project/humming/pull/68) 接口处理激活计算、Hadamard 变换、布局处理与量化的各种兼容组合。输入量化包括静态张量缩放因子、动态的按 token 或按组缩放因子，以及受支持的二级缩放因子组合。具体选择哪些操作取决于层；某些缩放因子的计算需要多趟完成。

随后 Humming 组合并 JIT 编译所选的 GEMM。针对设备与形状的具体选择在并行度、权重复用与流水线深度之间取得平衡，编译出的二进制文件会被缓存以供后续调用。[0.1.18 版本](https://github.com/vllm-project/humming/releases/tag/v0.1.18) 对这些选择做了改进，包括 MoE 调度与权重逐出。这样就避免了为每一种格式和推理服务形状预先编译。

## Hopper：紧凑的 MXFP4 存储，FP8 计算

一条具有代表性的 Hopper 路径将 MXFP4 权重与按 token 的 FP8 激活结合使用。权重在全局内存与共享内存中始终保持四比特打包状态；Humming 在 Tensor Core 计算之前立即重建 FP8 操作数。

![Hopper 上 MXFP4AFP8 的执行过程：加载时分解缩放因子、在寄存器侧重建 FP8，以及 WGMMA](/images/blog/humming-sglang/humming_hopper_w4a8_case.png)

***图 1.** 一条具有代表性的按 token FP8 路径：在加载时准备好缩放因子，在寄存器中重建权重，并在累加之后应用剩余的缩放因子。*

该路径有三个关键步骤：

1. **在加载时分解缩放因子。** 从概念上讲，每个 UE8M0 组缩放因子被分解为 `s_g = s_base × 2^Δg`。该路径为每个专家和子层保留一个基准缩放因子，并为每个组保留一个残差指数编码。该编码包含了重建所需的偏移量。如果指数跨度超出了所支持的 FP8 范围，准备阶段会对受影响的 FP4 值进行调整并重新量化。
2. **在寄存器中重建 FP8 权重。** FP4 的半字节（nibble）与残差指数在 MMA 之前立即组合成 FP8 E4M3 操作数。通过转置映射，权重寄存器被放在 WGMMA 的 A 操作数位置，共享内存中的激活分块被放在其 B 操作数位置，从而避免在内存中生成一份物化的八比特权重张量。
3. **在收尾（epilogue）阶段应用剩余的缩放因子。** FP8 WGMMA 累加到 FP32。收尾阶段应用激活缩放因子与分解出的基准缩放因子；残差指数已经并入权重操作数之中。

例如，取四个组缩放因子 `[1, 2, 4, 8]`，其基准缩放因子 `s_base=1` 留下残差指数 `[0, 1, 2, 3]`。缩放因子为 4 的组中一个 FP4 值 `1.5` 被重建为 E4M3 操作数 `0.1875`；剩余的权重因子为 `32`，还原得到 `0.1875 × 32 = 6 = 1.5 × 4`。这些数值已包含固定的 FP4 到 FP8 指数偏置调整。激活缩放因子则单独应用。

对于 E4M3，该路径无需缩放范围调整即可支持 **11** 的指数跨度。跨度更大时，最小缩放因子会被抬高到 `max_scale / 2^11`；受影响的组中的权重会除以相应的 2 的幂并舍入回 FP4，这可能引入舍入误差或下溢。

使用 Humming 0.1.18 在 TP8/EP1 下进行加载时检查，发现**0% 的有效目标模型组和 11.27% 的有效草稿模型组**触发了缩放范围调整，主要原因在于填充的缩放因子影响了草稿模型的范围选择。这一由填充引起的问题已在上游通过 [Humming PR #193](https://github.com/vllm-project/humming/pull/193) 修复。我们将在后续的 Humming 依赖升级中合入该修复。

[融合 E8M0 配置](https://github.com/vllm-project/humming/blob/v0.1.18/docs/config.md#use_fused_e8m0_scale) 将准备与执行衔接起来。其他缩放因子布局使用各自对应的算子与准备规则。Humming 0.1.18 还改进了 FP8\_BLOCK 的[分组连续（grouped-contiguous）](https://github.com/vllm-project/humming/pull/95)与[索引（indexed）](https://github.com/vllm-project/humming/pull/115) MoE 路径。这些路径使用按块缩放的激活；下文的 AFP8 结果使用的是**动态按 token 的 E4M3 缩放因子（`group_size=0`）**，因此并未测量这些按块缩放的路径。

## Blackwell：更多原生计算路径

本文中的所有实测结果均在 Hopper H20-3e 上得到；本节描述的是对 Blackwell 架构的支持。

Humming 的架构通过 [BF16 UMMA](https://github.com/vllm-project/humming/pull/71) 以及符合条件的 [FP8、FP4 与 INT8 UMMA 路径](https://github.com/vllm-project/humming/pull/105) 扩展到 Blackwell。受支持的 SM10x 配置可以使用 UMMA，而受支持的 SM12x 按块缩放配置使用 MXMMA。

这些都是针对特定设备与格式的选择。并非每款 Blackwell 设备都提供 INT8 UMMA，且缩放因子布局必须与所选的指令路径相匹配。同一套配置框架在处理这些约束的同时，也负责为不同的推理服务形状选择分块与流水线。

## 将 Humming 接入 SGLang

最初的集成通过 [SGLang PR #23754](https://github.com/sgl-project/sglang/pull/23754) 合入，随后 [PR #46018](https://github.com/sgl-project/sglang/pull/46018) 将其更新以适配 Humming 0.1.18。SGLang 负责专家路由、分发、token 对齐、输出归约与 token 顺序；Humming 提供兼容的输入处理与 GEMM 执行。

量化加载与专家执行是相关但不同的职责。SGLang 可以在兼容的量化线性层上使用 Humming，也可以选择其 MoE runner 而为稠密层保留另一条原生路径。它会读取检查点元数据，并保留所选方案所需的输入缩放因子。选择 Humming 并不会自动把 A16 激活转换为 FP8，静态量化仍然需要经过校准的缩放因子。

[SGLang PR #48524](https://github.com/sgl-project/sglang/pull/48524) 中提出的更新通过可选的 `activation_type` 与 `activation_impl` 字段，将带门控的 MoE 激活接入 `process_input`。调用方指明 gate/up 输入是分离的还是交织的，并提供激活函数的 CUDA 表达式。内置的 SiLU、截断 SiLU（clamped SiLU）、基于 erf 的 GELU 与 SiTU 共用这一接口。

因此，对于 down projection，兼容的激活计算、Hadamard 变换与量化可以通过同一条输入处理路径来表达。当激活与量化可以合并时，该实现会保留 BF16/FP16 的舍入边界，并避免多余的中间激活缓冲区。这一接口让各模型特有的激活函数能够复用同一条输入处理路径。

Humming 为 DeepSeek-V4-Flash、DeepSeek-V4-Pro（包括 V4-Pro-0813）与 DeepSeek-V4.1-Flash 提供原生的 MXFP4 专家执行。所提出的共享输入处理接口还覆盖了 GLM-5.2/5.3 与 Kimi-K2.x/K3 所使用的门控激活路径。其中对 Kimi-K3 的支持包括原生 MXFP4 加载器桥接，改编自尚未合入的 [PR #33884](https://github.com/sgl-project/sglang/pull/33884)。

[PR #49873](https://github.com/sgl-project/sglang/pull/49873) 中另行提出的修复，让标准 EP 分发在为 GEMM 调优估算每个 rank 的路由工作量时，同时完整计入复制的共享专家。下文的 Humming EP8 测量包含了这一修复。

本文的端到端结果**仅覆盖 DeepSeek-V4.1-Flash-1017**。兼容的专家并行部署还可以使用 [DeepEP FP8 分发](https://github.com/sgl-project/sglang/pull/31429)，将量化后的激活及其缩放因子传入 Humming。

## 在 SGLang 中使用 Humming

Humming 0.1.18 的基础支持已随 SGLang 提交 [ca939407](https://github.com/sgl-project/sglang/commit/ca939407423088dffd33304e0ea7d092cba355d2) 合入。下文的基准测试还包含了所提出的输入处理集成，并对 Humming EP8 配置应用了 EP 调优修复。确切的源码版本列于[基准测试细节](#基准测试细节)。所报告的环境固定使用 Humming **0.1.18**；0.1.19 尚未针对这些结果进行验证。

安装与你所用 CUDA 大版本相匹配的编译器附加组件（extra）：

```
# CUDA 13
pip install "humming-kernels[cu13]==0.1.18"
# CUDA 12: use this instead
# pip install "humming-kernels[cu12]==0.1.18"
```

选择后端的作用范围。`--moe-runner-backend humming` 在检查点的原生量化路径支持 Humming 的情况下选择由 Humming 执行专家计算。`--quantization humming` 则为兼容的线性层与专家层选择 Humming 的模型级量化适配器。对于使用该适配器的兼容 MoE 模型，两者都要选择。

若要保留检查点的原生稠密层路径，同时在其 Humming 专家中显式使用 FP8 E4M3 激活：

```
SGLANG_HUMMING_INPUT_QUANT_CONFIG='{"dtype":"float8e4m3"}' \
python -m sglang.launch_server \
  --model-path /path/to/supported-checkpoint \
  --moe-runner-backend humming
```

再加上该模型通常使用的并行参数。使用投机解码时，还需为草稿模型选择 `--speculative-moe-runner-backend humming`。使用 `{"dtype":"bfloat16"}` 可显式选择 BF16 激活。仅设置后端参数并不会请求 FP8 激活。

Humming 还支持在加载时从未量化的 FP16/BF16 检查点**在线进行权重量化**。例如，以下配置请求使用 32 元素分组与 UE8M0 缩放因子的 MXFP4 权重，并同时使用 FP8 激活：

```
SGLANG_HUMMING_ONLINE_QUANT_CONFIG='{"dtype":"float4e2m1","group_size":32,"scale_dtype":"float8e8m0"}' \
SGLANG_HUMMING_INPUT_QUANT_CONFIG='{"dtype":"float8e4m3"}' \
python -m sglang.launch_server \
  --model-path /path/to/supported-bf16-moe-checkpoint \
  --quantization humming \
  --moe-runner-backend humming
```

权重 schema 接受 `dtype`、`group_size` 与 `scale_dtype`；SGLang 还支持 `ignored_layers`，用于让指定的层保持不转换。对于受支持的已量化检查点，在线转换需要在权重配置中显式给出 `"force_requant":true`。这些设置只决定加载行为；它们不会为静态激活量化提供经过校准的缩放因子。[0.1.18 的 schema](https://github.com/vllm-project/humming/blob/v0.1.18/humming/schema/humming.py) 定义了格式字段与兼容性规则。

下文的结果使用的是现有的原生 FP8 稠密层/MXFP4 专家层检查点，采用显式的激活选择，而非在线权重量化。

## H20-3e 上的推理服务结果

我们在**八张 H20-3e GPU 上评估 DeepSeek-V4.1-Flash-1017**，配置为 TP8、预填充 CP8 interleave、16K token 的预填充分块，以及 DSpark 块大小 5。目标模型与草稿模型使用相同的 MoE 后端。稠密层保留其原生 FP8 路径，专家权重使用 MXFP4。**A16 表示 BF16 专家激活；AFP8 表示 FP8 E4M3 专家激活。**

EP1 各列在 A16 下比较 Marlin 与 Humming，并同时报告 Humming 的 AFP8 选项。EP8 各列比较 Humming 与 FlashInfer 0.7.2，二者的目标模型与草稿模型均使用 FP8 专家激活。Humming EP8 包含了来自 [PR #49873](https://github.com/sgl-project/sglang/pull/49873) 的调优修复。[基准测试细节](#基准测试细节) 列出了源码版本与复现命令。

### 预填充

下表报告的是精确长度的合成 token-ID 输入下的 **TTFT（秒）**。每个条目都是在预热并清空前缀缓存之后、并发为 1 时三次请求的中位数；K 表示 1,024。

| 输入 token 数 | Marlin A16 (EP1) | Humming A16 (EP1) | Humming AFP8 (EP1) | Humming AFP8 (EP8) | FlashInfer AFP8 (EP8) |
| --- | --- | --- | --- | --- | --- |
| 4K | 0.338 | 0.274 | 0.215 | 0.241 | 0.219 |
| 64K | 4.533 | 3.762 | 3.026 | 3.381 | 3.306 |
| 128K | 10.033 | 8.495 | 7.024 | 7.693 | 7.565 |
| 256K | 23.843 | 20.813 | 17.894 | 19.358 | 19.155 |
| 512K | 63.443 | 57.398 | 51.554 | 54.496 | 54.109 |
| 1016K | 188.064 | 175.969 | 164.350 | 170.134 | 169.391 |

在 EP1 的对比中，Humming A16 相对 Marlin A16 取得了 **1.07–1.23× 的预填充加速**。FP8 专家激活进一步降低了 TTFT。在 EP8 的对比中，FlashInfer 在全部六个测量长度上的 TTFT 中位数都更低，且输入越长，相对差异越小。

### 解码

解码测试使用 ShareGPT 的首轮内容，经重复或截断至 **4K 输入 token**，随后生成 **1K 输出 token**，并禁用前缀缓存。输出吞吐量包含预填充与推理服务开销。数值为**三次运行的输出 token/s 均值 ± 样本标准差**。

| 并发 | Marlin A16 (EP1) | Humming A16 (EP1) | Humming AFP8 (EP1) | Humming AFP8 (EP8) | FlashInfer AFP8 (EP8) |
| --- | --- | --- | --- | --- | --- |
| 1 | 323.7 ± 3.6 | 314.3 ± 3.2 | 367.1 ± 5.0 | 328.8 ± 16.5 | 315.4 ± 6.7 |
| 32 | 1661.5 ± 22.2 | 1721.6 ± 6.2 | 2314.1 ± 18.0 | 2269.4 ± 28.9 | 2261.6 ± 50.4 |
| 64 | 2044.1 ± 5.6 | 2200.4 ± 13.7 | 2865.8 ± 7.4 | 2839.5 ± 3.6 | 2883.0 ± 17.2 |

在 EP1 与 A16 精度下，Humming 的平均吞吐量相对 Marlin 从 **C1 时低 2.89%** 到 **C64 时高 7.65%** 不等。在 Humming EP1 内部，选择 AFP8 而非 A16 可将吞吐量提升 **16.79–34.41%**。

在应用 EP 调优修复后，Humming AFP8 在 EP8 下的实测平均吞吐量相对 FlashInfer AFP8 参考值**在 C1 时高 4.25%**、**在 C32 时高 0.34%**、**在 C64 时低 1.51%**。[下文的详细指标](#基准测试细节) 报告了 TTFT、TPOT、DSpark 接受率以及每个验证步的估计解码时间。

保留下来的 EP1 完整 GSM8K 评估得分为**Marlin A16 97.12%、Humming A16 97.04%、Humming AFP8 96.82%**。在一次有针对性的 RULER v1 检索检查中，Marlin A16 与 Humming AFP8 在标称 32K 与 128K 下均取得 200/200。这些结果只描述所评估的这些配置；它们并不能确立一般性的精度等价，也不代表 1016K 性能测试点上的质量。

## 理解这些结果

预填充的性能剖析将后端的影响与激活精度的选择区分开来。在相同 A16 精度下，在 4K、128K 与 1016K 三个长度上，Humming 的路由专家 GEMM 所消耗的**累计算子时间比 Marlin 少 31.6–32.4%**。在 Humming 内部，选择 AFP8 又将该 GEMM 时间进一步减少**约 47.6%**。

在 1016K 下，其余 GPU 算子在**三种配置下均耗时约 151 秒**。这有助于解释为什么路由 GEMM 时间的减少只换来幅度更小的端到端预填充加速。剩余部分包括注意力、稠密/共享专家计算、路由、激活与通信；它并不是仅针对注意力的测量。

![预填充算子耗时分解，比较 Marlin W4A16、Humming W4A16 与 Humming W4AFP8 在 4K、128K 与 1016K 输入长度下的表现](/images/blog/humming-sglang/humming_prefill_breakdown.png)

***图 2.** TP8/EP1 下的预填充算子耗时：每个长度取一次预热后的采样，并在全部八个 rank 上取平均。A16 这一对保持激活精度固定；AFP8 是单独的精度选择。总计值为 GPU 算子耗时之和，而非客户端测得的 TTFT。*

在 C1 下，A16 的 trace 显示，**Humming 的路由 GEMM 在每次目标模型验证中耗时 3.77 ms，而 Marlin 为 4.21 ms**；草稿模型的 GEMM 则分别为 0.195 ms 与 0.181 ms。两者均使用 M=8 的 MoE 分块。完整的解码周期对比见[基准测试细节](#基准测试细节)。

## 基准测试细节

**环境与服务器命令**

测试在八张 H20-3e GPU 上使用 **CUDA 13.0、Humming 0.1.18 与 FlashInfer 0.7.2**。检查点为 [DeepSeek-V4.1-Flash-1017](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017)，包括其自带的 DSpark 草稿模型。

所有列均使用 [SGLang `f644444`](https://github.com/guzekai01/sglang/tree/f644444260a6caf2cc4a4d5357dc17edaa6c8e64)，其中包含 #48524 中提出的输入处理集成。Humming AFP8 EP8 还额外应用了来自 [PR #49873](https://github.com/sgl-project/sglang/pull/49873) 的运行时变更，对应提交 [`6a7ea3f`](https://github.com/guzekai01/sglang/commit/6a7ea3f13451b7dec944af37e7068c29b56213c7)。

从下表中选择一个配置，并将 `PYTHONPATH` 指向对应的源码。目标模型与草稿模型使用相同的 MoE 后端；这些运行未设置 `--quantization humming`。

| 配置 | `BACKEND` | `EP` | 专家激活 |
| --- | --- | --- | --- |
| Marlin A16 | `marlin` | 1 | `bfloat16` |
| Humming A16 | `humming` | 1 | `bfloat16` |
| Humming AFP8 | `humming` | 1 | `float8e4m3` |
| Humming AFP8 | `humming` | 8 | `float8e4m3` |
| FlashInfer AFP8 | `flashinfer_mxfp4` | 8 | `float8e4m3` |

设置 `MODE=prefill` 对应 TTFT 表，或 `MODE=decode` 对应吞吐量表。Humming 在 AFP8 下使用索引 GEMM 与动态按 token 的 FP8 缩放因子。

脚本中的 `ACTIVATION` 变量用于配置 Humming。FlashInfer 的 FP8 激活路径通过 `--flashinfer-mxfp4-moe-precision fp8` 选择。

```
export MODEL_PATH=/path/to/DeepSeek-V4.1-Flash-1017
export PYTHONPATH=/path/to/selected-sglang-source/python
export LD_LIBRARY_PATH="/usr/local/cuda/compat/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7
export OMP_NUM_THREADS=1
export SGLANG_OPT_FP8_WO_A_GEMM=1
export SGLANG_JIT_DEEPGEMM_PRECOMPILE=0
BACKEND=humming
EP=8
ACTIVATION=float8e4m3
MODE=decode

EXTRA_ARGS=()
unset SGLANG_HUMMING_INPUT_QUANT_CONFIG SGLANG_HUMMING_MOE_GEMM_TYPE
if [[ "$BACKEND" == humming ]]; then
  export SGLANG_HUMMING_MOE_GEMM_TYPE=indexed
  export SGLANG_HUMMING_INPUT_QUANT_CONFIG="{\"dtype\":\"$ACTIVATION\"}"
elif [[ "$BACKEND" == flashinfer_mxfp4 ]]; then
  EXTRA_ARGS+=(--flashinfer-mxfp4-moe-precision fp8)
fi
if [[ "$MODE" == decode ]]; then
  EXTRA_ARGS+=(--disable-radix-cache --stream-interval 1)
fi

python -m sglang.launch_server \
  --model-path "$MODEL_PATH" --served-model-name dsv41-flash-1017 \
  --host 127.0.0.1 --port 31018 --trust-remote-code --language-model-only \
  --tp-size 8 --ep-size "$EP" --enable-prefill-cp --cp-strategy interleave \
  --enable-cp-decode-attn-tp --moe-a2a-backend none \
  --engram-config '{"placement":"cpu","replication":"none"}' \
  --no-enable-decoder-swa-bounded-replay --swa-full-tokens-ratio 0.05 \
  --speculative-algorithm DSPARK --speculative-dspark-block-size 5 \
  --mem-fraction-static 0.84 --max-running-requests 64 \
  --cuda-graph-max-bs-decode 64 --chunked-prefill-size 16384 \
  --enable-cache-report --enable-metrics \
  --reasoning-parser auto --tool-call-parser auto --random-seed 1 \
  --moe-runner-backend "$BACKEND" --speculative-moe-runner-backend "$BACKEND" \
  "${EXTRA_ARGS[@]}"
```

**基准测试命令与解码指标**

在第二个 shell 中运行客户端，按上文所述设置 `MODEL_PATH`，并让 `PYTHONPATH` 指向基线 `f644444` 源码。

**预填充。** 对于表中的每个长度，报告在一次预热并清空前缀缓存之后三次请求的 TTFT 中位数。此示例在 C1 下使用 128K 输入与 32 个输出 token：

```
export SGLANG_IS_IN_CI=0
mkdir -p results
LENGTH=131072
python -m sglang.benchmark.serving \
  --backend sglang --host 127.0.0.1 --port 31018 \
  --model "$MODEL_PATH" --served-model-name dsv41-flash-1017 \
  --dataset-name random-ids --random-input-len "$LENGTH" \
  --random-output-len 32 --random-range-ratio 1 \
  --num-prompts 3 --max-concurrency 1 --request-rate inf \
  --seed 1024 --temperature 0 --warmup-requests 1 --flush-cache \
  --cache-report --output-details --tokenize-prompt \
  --output-file "results/ttft-${LENGTH}.jsonl"
```

**解码。** 使用 [ShareGPT](https://huggingface.co/datasets/anon8231489123/ShareGPT_Vicuna_unfiltered)，提示词通过重复或截断统一为 4,096 个输入 token，并恰好生成 1,024 个 token。对于 C1/C32/C64，分别使用 10/160/320 个被测请求。预热与测量成对运行三次；下面的示例使用 C32。

```
export SGLANG_IS_IN_CI=0
mkdir -p results
export SHAREGPT_PATH=/path/to/ShareGPT_V3_unfiltered_cleaned_split.json
C=32
N=160
DECODE_ARGS=(
  --backend sglang --host 127.0.0.1 --port 31018
  --model "$MODEL_PATH" --served-model-name dsv41-flash-1017
  --dataset-name random --dataset-path "$SHAREGPT_PATH"
  --random-input-len 4096 --random-output-len 1024 --random-range-ratio 1
  --max-concurrency "$C" --request-rate inf --temperature 0 --warmup-requests 0
  --cache-report --output-details --tokenize-prompt
)
python -m sglang.benchmark.serving "${DECODE_ARGS[@]}" \
  --num-prompts "$C" --seed 0 --output-file results/warmup.jsonl
python -m sglang.benchmark.serving "${DECODE_ARGS[@]}" \
  --num-prompts "$N" --seed 1 --output-file "results/decode-c${C}.jsonl"
```

**解码延迟与接受率。** 数值为三次运行的均值 ± 样本标准差。TTFT 包含排队时间；TPOT 度量的是首个 token 之后每个输出 token 的时间。接受率为每个验证步的平均输出 token 数，按请求取平均。

估计的每步解码毫秒数（decode ms/step）为每次运行内的 `1,000 × Σ(E2E − TTFT) / Σ(verify steps)`。验证次数按请求由输出长度除以接受率恢复得到。这一指标将周期开销与每个周期产出的 token 数分离开来，同时包含草稿、验证、调度与传输；它并不是 GPU 算子时间。

| 配置 | C | TTFT (ms) | TPOT (ms) | 接受率 | 解码 ms/step（估计） |
| --- | --- | --- | --- | --- | --- |
| Marlin A16 (EP1) | 1 | 321.238 ± 0.687 | 2.776 ± 0.036 | 5.139 ± 0.058 | 13.947 ± 0.007 |
| Marlin A16 (EP1) | 32 | 1558.744 ± 1.860 | 16.768 ± 0.079 | 5.159 ± 0.035 | 84.089 ± 0.614 |
| Marlin A16 (EP1) | 64 | 3435.942 ± 29.612 | 26.989 ± 0.050 | 5.205 ± 0.004 | 136.640 ± 0.327 |
| Humming A16 (EP1) | 1 | 263.333 ± 1.423 | 2.924 ± 0.031 | 5.115 ± 0.047 | 14.578 ± 0.013 |
| Humming A16 (EP1) | 32 | 1294.003 ± 37.182 | 16.335 ± 0.061 | 5.153 ± 0.022 | 81.480 ± 0.501 |
| Humming A16 (EP1) | 64 | 2900.157 ± 45.025 | 25.159 ± 0.036 | 5.211 ± 0.001 | 127.437 ± 0.117 |
| Humming AFP8 (EP1) | 1 | 207.182 ± 1.233 | 2.522 ± 0.039 | 5.142 ± 0.051 | 12.612 ± 0.001 |
| Humming AFP8 (EP1) | 32 | 1001.886 ± 4.787 | 12.234 ± 0.093 | 5.191 ± 0.029 | 61.830 ± 0.273 |
| Humming AFP8 (EP1) | 64 | 2231.068 ± 25.516 | 19.354 ± 0.021 | 5.201 ± 0.004 | 97.812 ± 0.039 |
| Humming AFP8 (EP8) | 1 | 221.653 ± 0.589 | 2.830 ± 0.157 | 5.106 ± 0.170 | 13.966 ± 0.010 |
| Humming AFP8 (EP8) | 32 | 1057.362 ± 27.748 | 12.320 ± 0.109 | 5.172 ± 0.030 | 61.958 ± 0.532 |
| Humming AFP8 (EP8) | 64 | 2334.429 ± 5.345 | 19.505 ± 0.073 | 5.220 ± 0.019 | 99.194 ± 0.267 |
| FlashInfer AFP8 (EP8) | 1 | 208.612 ± 2.625 | 2.968 ± 0.065 | 5.089 ± 0.091 | 14.696 ± 0.014 |
| FlashInfer AFP8 (EP8) | 32 | 1019.455 ± 10.509 | 12.469 ± 0.130 | 5.179 ± 0.033 | 62.803 ± 0.133 |
| FlashInfer AFP8 (EP8) | 64 | 2279.674 ± 16.318 | 18.990 ± 0.030 | 5.221 ± 0.013 | 96.522 ± 0.410 |

**质量检查。** 所报告的 GSM8K 得分使用全部 1,319 道测试题，采用八样本（eight-shot）提示。RULER 检查使用 `niah_multikey_2`，对 Marlin A16 与 Humming AFP8 各在 32K 与 128K 下使用 200 个样例。两者均使用温度 0 与 `thinking=false`。这些保留的质量结果覆盖所述的 EP1 配置。

## 后续计划

### Humming

- **自动调优。** Humming 计划引入 autotune，在目标设备上对候选配置进行基准测试，为每种负载找到更好的执行参数。这将是对现有启发式规则的补充。
- **更广泛的硬件支持。** 后续工作包括 Rubin Locality Domains、T-Head 的 Zhenwu M890 以及更多 CUDA 兼容加速器，并让算子适配它们各自的计算与内存特性。

### SGLang 集成

- **更简便的模型集成。** 在统一输入处理的基础上支持更多原生量化检查点与自定义激活，同时减少权重加载期间的填充、重打包与峰值内存。
- **更好的并行执行。** 改进 EP 感知调优、量化 DeepEP 分发与动态专家迁移。将端到端覆盖范围扩展到这些路径以及 **B300 部署**。

集成进展请关注 [SGLang Humming 跟踪 issue #46579](https://github.com/sgl-project/sglang/issues/46579)。

## 致谢

本工作由 Ant Group Venus 与 SCT 团队以及 SGLang 社区的成员共同完成。

- **Ant Group Venus 团队：** Jinzhen Lin
- **Ant Group SCT 团队：** Zekai Gu, ZhiLin Huang
- **SGLang 团队：** Peng Zhang, Xiaoyu Zhang

感谢帮助将量化、MoE 与 DeepEP 集成推向生产环境的 SGLang 维护者与评审者。我们也感谢 Jiang Shao 与 NVIDIA 团队在 [FlashInfer PR #3738](https://github.com/flashinfer-ai/flashinfer/pull/3738) 中采用并改编了 Humming 的 MXFP4 × FP8 缩放因子融合方法。
