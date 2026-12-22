---
title: "vLLM 支持 NVIDIA Vera Rubin NVL72：相对 GB200 NVL72 的 7.8 倍吞吐量"
title_en: "vLLM Support for NVIDIA Vera Rubin NVL72: 7.8x Throughput over GB200 NVL72"
date: 2026-10-09
source: https://vllm.ai/blog/2026-10-09-vera-rubin-preview
crawled: 2026-12-22
translated: 2026-12-22
---

# vLLM 支持 NVIDIA Vera Rubin NVL72：相对 GB200 NVL72 的 7.8 倍吞吐量

> 原文：[vLLM Support for NVIDIA Vera Rubin NVL72: 7.8x Throughput over GB200 NVL72](https://vllm.ai/blog/2026-10-09-vera-rubin-preview) · vLLM 博客

作者：vLLM 团队、Inferact、Red Hat 与 NVIDIA

[#hardware](https://vllm.ai/blog/tags/hardware)[#performance](https://vllm.ai/blog/tags/performance)

![vLLM on NVIDIA Vera Rubin NVL72](https://vllm.ai/blog-assets/figures/2026-10-09-vera-rubin-preview/social-preview.png)

vLLM on NVIDIA Vera Rubin NVL72

## vLLM 现已支持 Vera Rubin NVL72！

NVIDIA Vera Rubin 是为智能体推理打造的下一代平台。自发布以来，Inferact、NVIDIA、Red Hat 和 vLLM 社区一直在把 vLLM 带上 Vera Rubin NVL72，如今 vLLM 已经可以在 Vera Rubin NVL72 上运行，提供每日容器构建，并支持来自 DeepSeek、Moonshot AI、Z.ai 和 MiniMax 的模型。

这篇文章是对当前进展的一次早期预览，以下是这项工作迄今的几个亮点：

- **Vera Rubin NVL72 硬件：**NVFP4 FLOPS 为 5 倍，HBM 带宽约 2.4 倍，双向 NVLink 带宽为 GB200 NVL72 的 1.7 倍，softmax 所需的指数运算快 2–4 倍。
- **发布首日（Day-0）支持：**Rubin 建立在 Blackwell 架构家族之上，因此 vLLM 的 Blackwell kernel 与 Rubin 兼容。得益于此，vLLM 已在 Rubin 上支持 DeepSeek、Kimi、GLM、MiniMax 等多种模型。
- **面向 Rubin 调优的 kernel：**通过 FlashInfer 0.7.0，vLLM 获得了针对 Rubin 调优的注意力、GEMM 和 MoE kernel。我们还为 Rubin 调优了 MiniMax 稀疏注意力（MSA）预填充 kernel。
- **局部性感知 MoE：**为充分利用 Rubin 提升的 HBM 带宽，我们利用 CUDA 13.4 的局部性域（locality domain）来切分 MoE 权重，使 SM 只从离自己最近的内存读取权重。
- **早期性能：**早期结果已经显示出 vLLM 的可观收益：在 AgentX 上以相同交互性对比 GB200 NVL72，**每 GPU 吞吐量为 7.8 倍**；在 MLPerf 中 VLM 吞吐量相比 GB300 NVL72 最高提升 **3.7 倍**。这只是开始，随着优化继续，我们预计还会看到更多性能提升。

## Rubin 为推理带来了什么变化

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/vera-rubin-vs-gb200-specs.html)

*图 1. NVIDIA Vera Rubin NVL72 与 GB200 NVL72 的单 GPU 对比。悬停某个指标可高亮它在 GPU 中的对应部分；“Show table” 列出所有数值。来源：NVIDIA [Vera Rubin NVL72](https://www.nvidia.com/en-us/data-center/vera-rubin-nvl72/) 与 [GB200 NVL72](https://www.nvidia.com/en-us/data-center/gb200-nvl72/) 规格页，以及 NVIDIA Rubin 开发者博客。*

### Vera Rubin 平台

![图 2. NVIDIA Vera Rubin 平台概览（来源：NVIDIA Vera Rubin Platform）。](https://vllm.ai/blog-assets/figures/2026-10-09-vera-rubin-preview/vera-rubin-platform.png)

图 2. NVIDIA Vera Rubin 平台概览（来源：NVIDIA Vera Rubin Platform）。

Vera Rubin 平台通过机架组件的极致协同设计带来出色性能——它附带五个全新、各不相同、专门构建的机架级系统，面向智能体 AI 负载：Vera Rubin NVL72、Vera CPU 机架、Groq 3 LPX、Spectrum-6 SPX 和 BlueField-4 STX Storage。

单台 Vera Rubin NVL72 的 NVFP4 推理 FLOPS 是 GB200 NVL72 的 5 倍以上，内存带宽高 2.4 倍。在纵向扩展（scale-up）网络侧，第六代 NVLink 提供比 Blackwell 高至多 1.7 倍的带宽，在生产智能体服务场景中带来显著更好的用户体验。

**Softmax。**值得注意的是，Rubin 还改进了 softmax 性能，这是 LLM 注意力中的核心运算。Rubin 提高了指数吞吐，相比 NVIDIA GB200，FP32 吞吐为 2 倍、BF16/FP16 吞吐为 4 倍，帮助 softmax 跟上更快的矩阵运算。

**内存。**Rubin 的 HBM 从 HBM3e 升级到 HBM4，带宽相比 GB200 NVL72 最高提升 2.4 倍。结合更强的算力，Rubin GPU 加速了 GEMM、MoE（Mixture of Experts）和注意力等关键 LLM 推理运算，带来高得多的整体吞吐量和更低的解码延迟（[细节见下](#性能)）。

**网络。**Rubin 平台的 GPU 间网络也大幅改进。第六代 NVLink 的网络带宽比上一代高 1.7 倍。这将加速集合通信（如 AllReduce 和 All2all）及其他通信操作，提升大规模 LLM 推理（如预填充/解码分离、宽专家并行）的速度和可扩展性。

## vLLM 的 Rubin 支持状态

自 Rubin 公开发布起，vLLM 社区就一直在做 Rubin 适配。作为 vLLM 社区的重要成员，来自 NVIDIA、Inferact 和 Red Hat 的工程师通力协作与贡献，确保所有用户都能在 Rubin 平台上轻松部署任意模型。

本节我们重点介绍 vLLM 正在进行的 Rubin 专项支持，即对局部性域（locality domain）的利用，以及为在 Rubin 硬件上开箱即用所做的易用性改进。

### 局部性域支持

自 Ampere 起，NVIDIA GPU 就具备非统一的全局内存访问。NVIDIA CUDA 13.4 的[局部性域特性](https://docs.nvidia.com/cuda/cuda-programming-guide/04-special-topics/locality-domains.html)允许应用把计算和数据放在同一个局部性域内，从而充分利用非统一全局内存访问。SM 访问自己局部性域内的全局内存，比访问其他域的 HBM 带宽更高、延迟更低。借助 [Green Contexts](https://docs.nvidia.com/cuda/cuda-programming-guide/04-special-topics/green-contexts.html) 和 CUDA 流，我们可以在每个局部性域中各启动一个 kernel，使每个 kernel 都能访问本地内存。该特性主要加速 MoE 解码这类内存受限负载。局部性域仍处于活跃设计与开发中。本节以 MoE 解码为例做深入剖析。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/vera-rubin-moe-split-n-locality.html)

*图 3. 两个局部性域上 MoE 前向的 Split-N。权重 W 在 N/2 处按列切分，每个域的 SM 只读取位于自己 HBM 中的那一半 W，因此每个域都在用自己的本地内存带宽。输入 X 和输出 C 跨两个域。可用暂停、上一步/下一步或步骤标签逐步查看。*

MoE 解码受从 HBM 读取权重的限制，所以我们的目标是优化跨局部性域的内存吞吐。作为对 Rubin 新局部性域特性的初步尝试，我们在 FC1 和 FC2 中都采用 split-N 策略，如图 3 所示。我们按列切分权重，把每个分片放进各自局部性域的全局内存，并把每个域的 SM 限制在本地分片上。这消除了大部分跨域内存访问，带来 kernel 性能提升和功耗节省。由于解码期间激活内存相对较小，让它在两个内存域之间保持非本地化只会带来极小的开销。

SM 不总能被划分成相等的域。默认情况下，局部性域创建在尝试均等分区时不会包含这些 SM。为了让两个分区拥有相等的 SM，我们需要在创建域时启用 `cudaDevSmResourceGroupBackfill`（backfill 模式）（更多细节请读者参考官方局部性域文档）。在性能研究中，我们同时测试了默认模式（两个域合计只使用 200 个 SM）和 backfill 模式（使用全部 212 个 SM）。

图 4 比较了不同并行策略下开启与关闭局部性域的 MoE 层前向时间（FC1 + FC2）初步结果。我们以 MiniMax M3 的 MoE 形状为例。开启局部性域后，在小 token 前向设置下我们能稳定获得平均 1.2 倍加速。其他 TP 和 EP 服务策略下趋势大致相同。即使在只使用 212 个 SM 中 200 个的默认模式下，开启局部性域也能获得相近的收益。主要原因在于小 token 解码的前向由权重加载主导，而局部性域带来了更高的 HBM 吞吐。这些早期结果只是一个起点，还有进一步调优和优化的空间，以在 Rubin 上最大化局部化的性能收益。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/vera-rubin-moe-locality-latency.html)

*图 4. Rubin 上 MiniMax M3 MoE 层每 rank 的 FC1 + FC2 初步延迟，非本地化 vs 本地化（越低越好），每对柱上方标注加速比（非本地化 ÷ 本地化延迟）。标签页切换并行策略（TP2、TP4、EP2、EP4）；开关在 backfill 模式（全部 212 个 SM）与默认模式（212 个中的 200 个）之间切换。均衡路由；不含通信时间。*

### 发布首日易用性

易用性始终是 vLLM 的第一优先级。截至今天，用户已经可以从 vLLM 的 Docker Hub 拉取并使用以 CUDA 13.4 和 PyTorch 2.15 构建的 nightly 镜像，即 [`vllm/vllm-openai:cu134-nightly`](https://hub.docker.com/layers/vllm/vllm-openai/cu134-nightly/images/sha256-5f74ee1fb3cec4f248e5ac3ad57d05c5a1af70c61787821795137372865e84fd)，用于 Rubin 硬件。

**Blackwell 软件栈兼容性。**Rubin 建立在 Blackwell 架构家族之上，扩展了 `tcgen05` 张量核心指令。它是一个新的 GPU 编译目标（sm107），但为 Blackwell 家族目标（sm100f）构建的 kernel 也可以在其上运行。实践中，vLLM 的 Blackwell kernel，尤其是 GEMM 密集型的那些（如注意力和 MoE），已经可以不做任何修改就在 Rubin 上运行。

**每日容器构建。**面向 Rubin 的每日容器构建已经可用（[#55953](https://github.com/vllm-project/vllm/pull/55953)），这得益于为 CUDA 13.4 上 Rubin 构建路径铺路的 [#53443](https://github.com/vllm-project/vllm/pull/53443) 和 [#54640](https://github.com/vllm-project/vllm/pull/54640)，以及 Rubin 依赖更新的 [#56545](https://github.com/vllm-project/vllm/pull/56545) 和 [#59288](https://github.com/vllm-project/vllm/pull/59288)。

**模型覆盖。**有了这些部分，vLLM 现在可以在 Rubin 上服务多种模型，包括 DeepSeek、Kimi、GLM 和 MiniMax。

### 面向 Rubin 调优的 kernel

利用 Rubin 特有硬件能力和特性的 kernel 正在逐步发布并上游到 FlashInfer、vLLM 的 MSA fork（`vllm-project/MSA`）、Humming（`vllm-project/humming`）等 kernel 库。截至今天，vLLM 已集成若干重要 kernel 来最大化 Rubin 性能，包括稠密 NVFP4 或 MXFP4 GEMM、NVFP4 MoE、FP8 注意力、FP8 MSA 预填充等等。

## 性能

我们用两个代表性基准评估 vLLM 在 Vera Rubin NVL72 GPU 上的性能：SemiAnalysis AgentX（详见我们的[上一篇文章](https://vllm.ai/blog/2026-09-08-vllm-agentx)）和 [MLPerf Inference v6.1](https://mlcommons.org/)。

在 AgentX 上，vLLM 在 Vera Rubin NVL72 上运行 MiniMax M3，在相同交互性下实现了相对每块 NVIDIA GB200 最高 7.84 倍的吞吐量，在 150 TPS 约束下吞吐量高 5.18 倍。这只是对该平台推理能力的一次非常早期的观察。随着我们获得更多 Vera Rubin NVL72 节点，我们将扩大测试并加速优化，随着这项工作推进，性能还有望进一步提升。

MLPerf Inference v6.1 这一轮是把 vLLM 带上 NVIDIA Vera Rubin NVL72 平台的第一次实战。在视觉语言模型（VLM）基准上，通过 vLLM 作为后端推理引擎、Dynamo 作为前端路由器部署 Qwen3-VL-235B-A22B 模型，Vera Rubin NVL72 在离线、服务器和交互三类场景下的吞吐量相比 GB300 NVL72 最高提升 **3.7 倍**。已发布的 MLPerf Inference v6.1 结果的更多细节见 [NVIDIA 的博客文章](https://blogs.nvidia.com/blog/vera-rubin-nvl72-mlperf-inference/)。

![图 5. vLLM 在 NVIDIA Rubin 上的 SemiAnalysis AgentX 结果，使用 MiniMax M3 测量。](https://vllm.ai/blog-assets/figures/2026-10-09-vera-rubin-preview/agentx-results.png)

图 5. vLLM 在 NVIDIA Rubin 上的 SemiAnalysis AgentX 结果，使用 MiniMax M3 测量。

## 下一步

“罗马不是一天建成的”，打磨 Vera Rubin NVL72 GPU 上的易用性和性能将是一段充满惊喜的持续旅程。近期，我们将以社区协作的方式为 Rubin GPU 启用更多新特性，包括但不限于：

- 通过 FlashInfer 把 sm107 FlashInfer MegaMoE 集成进 vLLM。
- 为 MoE 层全面启用局部性域。
- 通过 PDL 和 Lamport Sync 发掘并利用不同层或 kernel 之间更多的重叠机会。
- 探索面向延迟敏感场景的 mega kernel。
- 为 Kimi K3 优化 Rubin 上的 KDA 和 MLA kernel。
- 为 DeepSeek-V4.1-Flash 集成 Rubin CSA 和 HCA kernel。
- 完成并集成 Rubin MSA 解码 kernel。
- 通过 FlashInfer 把 CFT counted-write MoE all-to-all kernel 集成进 vLLM。

## 致谢

这项工作是 Inferact、NVIDIA、Red Hat 以及更广泛的 vLLM 社区协作的成果。我们特别感谢：

- NVIDIA，提供 Vera Rubin NVL72 的早期访问，并在整个开发过程中紧密协作。
- Inferact 与 NVIDIA，牵头 Rubin 协作、推进性能调优、集成 MSA kernel，并剖析局部性感知 MoE 的性能。
- NVIDIA 与 Red Hat，搭建并启用 Rubin 的每日 Docker 构建。
- vLLM 社区，全程持续的支持与贡献。

## 附录：在 Vera Rubin NVL72 上运行 vLLM

显示 Rubin 的 kernel 配置

vLLM 已经为 Rubin 集成了若干高度优化的 kernel。本节介绍启用它们以在 Rubin GPU 上获得最大性能的相应配置。

- CuTe-DSL 稠密 NVFP4 或 MXFP4 GEMM。对 NVFP4/MXFP4 模型 checkpoint 默认开启，但你可以设置 `--linear-backend flashinfer_cutedsl`（NVFP4）或 `--linear-backend flashinfer_cutlass`（MXFP4）来确保它已启用。
- CuTe-DSL NVFP4 MoE。可通过 `--moe-backend flashinfer_cutedsl` 开启。
- 面向 NVFP4 W4A4 MoE（“batched” 专家格式）的 CuTe-DSL masked grouped GEMM。适用于 `--enable-expert-parallel --data-parallel-size N --all2all-backend deepep_low_latency|nixl_ep` 且 `N>1` 的部署。此时 `--moe-backend auto|flashinfer_cutedsl` 两者都会解析到该 kernel。
- 面向静态 per-tensor FP8 W8A8 线性层的 CuTe-DSL FP8 BMM。默认开启，可被 FlashInfer autotuner 选中。
- Trtllm-gen FP8 注意力。要开启，你需要通过 `--kv-cache-dtype fp8` 或指定 FP8 KV 缓存的 checkpoint 启用 FP8 KV 缓存，并设置 `--attention-backend FLASHINFER|FLASHINFER_MLA`。对 DeepSeek 风格的 MLA 预填充，还请加上 `-ac.mla_prefill_backend=TRTLLM_RAGGED -ac.use_prefill_query_quantization=true`。
- CuTe-DSL FP8 MSA 预填充。要开启，你需要通过 `--kv-cache-dtype fp8` 或指定 FP8 KV 缓存的 checkpoint 启用 FP8 KV 缓存，并设置 `--attention-config.minimax_m3_msa_decode_backend=cutlass`。
