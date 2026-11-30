---
title: "AWS 挑战者：Trainium3 推理与微架构深度解析"
title_en: "AWS Challenger: Trainium3 Inference and Microarchitecture Deep Dive"
subtitle: "对比 NVIDIA GB300 性能 TCO 更优、基于第一性原理物理的架构、高 MFU 与 MBU、UBenchX、低延迟、Alisa Liu vs Eileen Gu"
date: 2026-11-27
source: https://newsletter.semianalysis.com/p/trainium3-inferencex
crawled: 2026-12-01
authors: ["Kimbo Chen", "Bryan Shan", "Wenyao Gao", "Cam Quilici", "Alec Ibarra", "Daniel Nishball", "Tony Sung", "Dylan Patel"]
tags: []
audience: only_paid
paywalled: true
translated: 2026-12-01
---

# AWS 挑战者：Trainium3 推理与微架构深度解析

> 原文：[AWS Challenger: Trainium3 Inference and Microarchitecture Deep Dive](https://newsletter.semianalysis.com/p/trainium3-inferencex) · SemiAnalysis

> ⚠️ 付费订阅文章：以下为公开可见的预览部分翻译，正文在付费墙处截断，并非全文。

**对比 NVIDIA GB300 性能 TCO 更优、基于第一性原理物理的架构、高 MFU 与 MBU、UBenchX、低延迟、Alisa Liu vs Eileen Gu**

NVIDIA 的 GPU 最初是为着色像素而生，2017 年以来的每一代 NVIDIA 产品都在原有架构上再焊上一块 AI 专用硬件，以修补上一代暴露的瓶颈。Volta 加入了张量核心（Tensor Core），Hopper 加入了 TMA 用于 HBM 与 SRAM 之间的 tile 数据搬运，Blackwell 则加入了用于累加的 Tensor Memory。NVIDIA 在其数据中心 GPU 上删掉了大量渲染图形所需的硬件单元。

相比之下，Trainium 的微架构是从零开始专为机器学习负载设计的，把 tile 作为一等公民的原语，而不是先铺一片线程的海洋、再往上外挂张量/tile 计算与数据搬运引擎。Trainium3 的行为方式符合物理规律应有的样子。过去这意味着软件是巨大的挑战，但如今已不再是。

![](https://substack-post-media.s3.amazonaws.com/public/images/0b7d76c0-28dd-44fb-932f-8dff6120ce6f_1456x819.png)
*来源：Dwarkesh Podcast*

7 个月后，Trainium 3 与 TPU 已上线 [InferenceX](https://inferencex.semianalysis.com/infx/inference/glm-5-3)，两者在按 TCO 计算的 token 生成成本上都与 NVIDIA GB300 互有攻守、甚至取胜。下文将深入这些细节。

这一优势并非纯粹来自亚马逊超低成本的供应链，也来自微架构层面的决策，本文会逐一展开。例如，借助 Trainium 的描述符生成引擎（Descriptor Generation Engine，DGE）——相当于 NVIDIA 的 TMA 与 AMD MI455X 的 TDM——我们的微基准显示，Trainium 能在很小的消息尺寸下达到 HBM 带宽利用率（MBU）峰值，这在 NVIDIA GPU 上做不到。

此外，我们的测试覆盖周期级 SRAM 暂存器延迟与带宽测试（SBUF 到 PSUM）、机柜级带宽与延迟微基准、注意力指数运算测试，以及不同形状下精确的周期级延迟，包括不同注意力 head_dim（K）如何影响 roofline 达成的百分比。

所有结果都来自 UBenchX——我们的微基准套件；在动手测量之前，我们先从第一性原理出发对每个单元建模。感谢 Nafea Bshara（AWS Annapurna Labs 联合创始人）、Ron Diamant（Trainium 首席架构师）、Michael Shteinbok、Armin Ebrahim 及其团队其余成员，帮助我们理解其架构并验证基准实验。

[如果你觉得我们的开源基准与数据有用，请给 InferenceX & UBenchX 的 GitHub 仓库点个 star](https://github.com/SemiAnalysisAI/InferenceX)！InferenceX 是全球唯一同时覆盖 TPUv7、OpenAI Jalapeño、NVIDIA Rubin NVL72、AMD，以及如今 Trainium3 的推理基准。

![](https://substack-post-media.s3.amazonaws.com/public/images/d29cc251-6168-4475-aa11-7044be532472_1808x1342.png)
*来源：SemiAnalysis*

# Trainium 每美元推理性能更优 - AgentX

AgentX 在生产级的端到端智能体推理负载上测量 Trainium3：方法是对 Trainium3 服务器回放真实的编码智能体会话，目的是对比各加速器*贴近真实*的推理性能，即你在实际智能体负载中可能观察到的水平。

不熟悉 InferenceX 的读者：帕累托前沿（曲线）代表吞吐与延迟之间根本性的推理权衡。曲线上的每个点是一种不同的推理配置，瞄准不同的延迟—吞吐目标。在 x 轴的每一个切片上，单位 TCO 性能越高越好，并直接对应更高的推理毛利率。

🔗 [[嵌入内容]](https://bf47b537-ecac-446a-babd-2d76953f31db.substackcode.com/api/v1/code-embeds/render/3b22379b032ecfd154686323f60175b90087676613519f1be2453a0b492df22c/ab5d64fcfcbb?token=eyJ1dWlkIjoiYmY0N2I1MzctZWNhYy00NDZhLWJhYmQtMmQ3Njk1M2YzMWRiIiwiaGFzaCI6IjNiMjIzNzliMDMyZWNmZDE1NDY4NjMyM2Y2MDE3NWI5MDA4NzY3NjYxMzUxOWYxYmUyNDUzYTBiNDkyZGYyMmMiLCJwb3N0X2lkIjoyMjYyODE2NTMsInZpZXdlcl9yb2xlIjoicmVhZGVyIiwidmlld2VyX2lkIjpudWxsLCJpYXQiOjE3OTYwNjE1MTIsImV4cCI6MTc5NjE0NzkxMiwiaXNzIjoicHViLTYzNDk0OTIiLCJzdWIiOiJjb2RlLWVtYmVkIn0.V_Cyr_1uySkiDPsAWtIQlgzs4K15UA4WDxCpSb1qV6c)

今天我们很高兴地分享：Trainium 3 PDS + vLLM 在整条前沿曲线上都实现了出色的 perf/$ TCO。事实上，在整条 TCO 对 p90 交互性曲线上，除 Vera Rubin 之外它优于所有其他加速器。这是一项了不起的成就。

![](https://substack-post-media.s3.amazonaws.com/public/images/3be5b51d-209b-47b0-a776-0701b901dfa5_2048x1431.png)
*来源：SemiAnalysis*

从端到端延迟看，Trainium 在整条曲线上也极具竞争力。话虽如此，仍有改进空间，尤其是在 TTFT 方面。

![](https://substack-post-media.s3.amazonaws.com/public/images/5d47730d-6e12-4646-b881-f49f1bc3061d_2048x1192.png)
*来源：SemiAnalysis*
![](https://substack-post-media.s3.amazonaws.com/public/images/d3a200e2-f2f7-4537-b850-7c8b5e74a98a_2048x1201.png)
*来源：SemiAnalysis*

Trainium 在某些 p90 TTFT 场景落后于 GB300 并不奇怪，因为这一指标很大程度上由预填充（prefill）决定，而预填充是计算受限的操作。Trainium3 的理论 FP4 算力只有 Blackwell Ultra 的 17%（2,517 TFLOPS 对 15,000 TFLOPS）。它在交互性上更有竞争力，因为解码是内存受限，而 Trainium3 每颗芯片有 4.9 TB/s，GB300 为 8.0 TB/s——以约 30% 的 TCO 拿到 61% 的带宽。此外，流水线式预填充（Trainium 依赖的方式，后文将讨论）通常更偏向吞吐而非延迟。

事实上，在 p90 交互性 135 tok/s/user（你在 OpenRouter 上常见的典型速度）下，Trainium3 + vLLM 的利润率最高，达 73.5%；第二名 GB300 + SGLang 为 53%（按 3 年租赁价格计）。这里假设 token 定价按 Z.ai 目录价、硬件机队利用率为 60%。

Trainium3 在每颗芯片 144GB HBM 的条件下实现了这些利润率，仅为 GB300 每 GPU 容量的一半。这印证了我们的「Short King」论点：额外的 HBM 容量必须在目标延迟下带来足够的额外吞吐，才能证明其成本合理。这也是 4-Hi 在整个行业范围内成为有吸引力选项、而下一代加速器主要采用 8-Hi 的原因。

![](https://substack-post-media.s3.amazonaws.com/public/images/1e34f421-bb84-410e-a462-21ad39e44473_2048x1557.png)
*来源：SemiAnalysis*

这些结果对本文的意义在于：软件与我们第 2 节测量的硬件贴合得多么直接。预填充与解码运行在相互独立的节点上，各自把同样的 16 颗芯片按拓扑编排。

## 预填充

先做个快速铺垫：一颗 Trainium3 芯片有 8 个 NeuronCore，每两个共享一个 HBM 堆栈，一个节点为 16 颗芯片。第 2 节将详述硬件。更深入的分析见我们的 Trainium3 深度解析文章。

![](https://substack-post-media.s3.amazonaws.com/public/images/9b0925e8-5512-434e-b894-64a084fc3b10_2048x928.png)
*来源：SemiAnalysis*

一个预填充节点就是一条流水线。模型各层被切成 16 个 stage，每个 stage 一颗芯片，一段 prompt token 从芯片流向芯片。在 stage 内部，该芯片的 8 个 NeuronCore 分担这一段，因此该 stage 的张量并行与专家并行全部留在同一颗芯片上。

这正是我们的集合通信基准所支持的布局。芯片级集合通信明显领先于我们测试过的所有更大范围的分组；而 MoE 层需要的 all-to-all 一旦跨出芯片就会变慢。把重交换留在单芯片内之后，限制一个 stage 的就是 TensorE——后文覆盖的 MXFP4 矩阵乘模式正是在这里发挥作用。

## 解码

![](https://substack-post-media.s3.amazonaws.com/public/images/0e5403f9-37f7-4e33-a80d-796f6d9b27e1_2048x817.png)
*来源：SemiAnalysis*

解码时，模型的一份副本分布到全部 128 个 NeuronCore（跨 16 颗芯片）的各个 rank 上，每个核心都参与每个 token 的计算。熟悉 NVIDIA 架构的人可以这样理解：NVIDIA 通常每个 GPU 是一个独立 rank，而 Trainium 把全部 128 个核心视为逻辑设备、各自独立的 EP rank。在多用户 GLM-5.3 的场景下，这相当于给每个 NeuronCore 分配两个路由专家。解码以 LNC=1 运行，因此每个物理 NeuronCore 自成 rank；本文其余部分使用默认的 LNC=2。

再次强调，每个 NeuronCore 都是带本地 HBM 的独立设备，除非软件发起集合通信，否则芯片内不存在跨核心同步。NVIDIA 在 [CUDA 13.4 中加入了 locality domains](https://docs.nvidia.com/cuda/cuda-programming-guide/04-special-topics/locality-domains.html)，用同样的方式把 Rubin 的 kernel 绑定到单片 die 的内存上。

![](https://substack-post-media.s3.amazonaws.com/public/images/ac0368de-add7-4d0b-b794-39c6ad5eb260_2048x1187.png)
*来源：SemiAnalysis*

但并非所有交换都横跨整个节点。解码会声明嵌套的核心分组：半颗芯片、一颗芯片、一个 tray 的两颗芯片、两个 tray、半个节点、整个节点；此外还有另一族分组，取每颗芯片上相同位置的核心。较小的交换，例如 dense 层与共享专家，可以在小分组上完成。8 个核心为一颗芯片，16 个核心为一个 tray，tray 内两颗芯片直连，因此这些交换从不经过交换机。但激活要在全部 128 个核心上做 gather，专家输出要在全部 128 个核心上做 reduce，所以这部分流量在每一层都会穿过交换机。

# Trainium 性能分析器的细粒度精度——优于 NVIDIA 与 AMD

Trainium 的性能分析器（profiler）目前是业界领先、处于 SOTA 水平。Anthropic 的所有性能工程师都钟爱 Trainium 的 profiler。Anthropic 的性能负责人公开表示，在 Trainium 上做性能分析远好于在 NVIDIA GPU 上做性能分析（显然也好于 AMD GPU）。为了展示其 profiler 的细粒度，我们在真实的 Trainium3 硬件 profile 上复刻了湾区之光 Alysa Liu 的奥运表演。主要灵感来自 Daniel Liu（Anthropic 性能工程师）的 Bad Apple 帖。这把纯艺术、表演艺术与芯片架构合成了一个视频。

![](https://substack-post-media.s3.amazonaws.com/public/images/44e8aa88-9eb0-4615-bd70-509323a5b3d4_960x754.png)
*来源：SemiAnalysis*

完整视频：

# 第 2 节：微基准测试

## 硬件与编程模型

Trainium3 由 8 个 NeuronCore-v4 组成，每 2 个 NeuronCore 共享一个 HBM 堆栈。默认情况下，共享同一 HBM 堆栈的 2 个 NeuronCore 构成一个逻辑 NeuronCore（LNC）。用户编写的 kernel 映射到 LNC；在 LNC=2 下遵循单程序多数据（SPMD）范式：同一 LNC 内的 NeuronCore 执行同一个 kernel 程序，除 HBM 外硬件资源各自独立。在 NKI（Neuron Kernel Interface）kernel 中，程序员可用 API `nl.program_id` 给 LNC 内的 NeuronCore 分配工作，并用 barrier 机制 `nisa.core_barrier` 做同步。

数据搬运中最重要的概念之一是**分区维度**（partition dimension，pdim）与**自由维度**（free dimension，fdim）。每个张量都有一个指定的分区维度，其余维度称为自由维度。原则上，分区维度与硬件组件的维度对齐，数据可并行处理。本文会逐一解释各组件的维度。

## 内存

### HBM 带宽

这里我们考察 Trainium3 可达到的 HBM 带宽。在 Trainium3 的内存层级中，我们用 API [`nki.isa.dma_copy`](https://awsdocs-neuron.readthedocs-hosted.com/en/latest/nki/api/generated/nki.isa.dma_copy.html) 将数据从 HBM 搬到 SBUF。每个 NeuronCore 配有 16 个主 DMA（Direct Memory Access）引擎，负责在 HBM 与 SBUF 之间搬运数据。每次数据传输时，主 DMA 引擎读取一个 DMA 描述符，其中包含源地址与目的地址信息。Trainium3 中有三种生成 DMA 描述符的模式：静态（None）、基于软件的 DGE（swdge）与基于硬件的 DGE（hwdge）。三种模式生成与存储描述符的方式各不相同。

![](https://substack-post-media.s3.amazonaws.com/public/images/ece77ba7-3c55-41db-9fd6-d01fe10b4679_2378x692.png)
*来源：SemiAnalysis*

从 NeuronCore-v3（Trainium2）开始，GpsimdE 每个处理器集成一个 DMA 引擎，合计 8 个集成 DMA 引擎。借助这些集成 DMA 引擎，程序员可以在使用主 DMA 引擎的同时并行做数据搬运，同时支持间接访问模式，例如 gather 与 scatter。NeuronCore-v3 还配有两个[描述符生成引擎（DGE）](https://awsdocs-neuron.readthedocs-hosted.com/en/latest/nki/deep-dives/nki-dge.html#how-ap-affects-dge-mode)。DGE 用硬件加速描述符生成：让 GpsimdE 腾出来做其他计算、节省内存空间，并加速地址生成。DGE 类似 NVIDIA 架构中的 TMA（Tensor Memory Accelerator）与 AMD 架构中的 TDM（Tensor Data Mover）。TMA 专注于加速大数据拷贝，代价是更高的延迟；而基于硬件的 DGE 相比软件 DGE 没有性能折损。不过，TMA 能执行 gather 与 scatter，而最新的 NeuronCore DGE 仍做不到。因此，NKI 在执行间接内存访问时把 DMA copy 模式限制为 swdge。

![](https://substack-post-media.s3.amazonaws.com/public/images/b702ca3d-ec29-4eb5-a361-5ae5556786d5_2048x853.png)
*来源：SemiAnalysis*

这里我们对比单个 Trainium3 NeuronCore 在三种描述符模式下达到的内存带宽。静态模式由于描述符提前编译，描述符生成开销最低，达到的内存利用率也最高。在测试的最小消息尺寸 64 KiB 下，静态模式 load 达到 492 GB/s（利用率 80%），store 达到 544 GB/s（利用率 88.8%）；在约 256 KiB 时也接近峰值内存带宽。硬件 DGE 是 DMA copy 的默认模式，紧随静态模式之后：在 64 KiB 消息下 load 为 398 GB/s（利用率 65%），store 为 476 GB/s（利用率 77.7%），这大概源自地址生成开销。随消息尺寸增大，差距收窄，256 KiB 之后硬件 DGE 与静态模式持平。另一方面，软件 DGE 明显逊于另外两者。这很可能意味着间接内存访问模式会承受显著性能损失，因为它们被限制在软件 DGE 模式。

Trainium3 有 8 个物理 NeuronCore，它们各有独立的 DMA 引擎，但每对 NeuronCore 共享一个 HBM 堆栈。因此我们测量 8 个 NeuronCore 程序并发时达到的内存带宽，以了解满载下的利用率。总体来看，HBM 能维持高利用率，较大消息尺寸下仅下降约 3%。

![](https://substack-post-media.s3.amazonaws.com/public/images/f36d522e-c6b4-42d4-b6d1-b974c1072cc5_2048x853.png)
*来源：SemiAnalysis*

### PSUM 到 SBUF 带宽

在 Trainium3 中，PSUM 与 SBUF 以 128 条 lane 的二维网格排列，容量分别为 16 KiB / 256 KiB。128 lane 的配置即分区维度，数据沿分区维度并行访问。

PSUM 与 SBUF 之间的数据搬运主要有两类：

- SBUF 到 PSUM：调用 `nki.isa.nc_matmul` 时，TensorE 将两个输入矩阵从 SBUF 搬到 PSUM
- PSUM 到 SBUF：epilogue 操作，例如数据类型转换、激活与量化。这类操作大多基于 `nki.isa.tensor_copy` API

本节聚焦 PSUM 到 SBUF。有两个引擎具备 PSUM 读权限：ScalarE 与 VectorE。我们测量两个引擎在不同 tile 形状下达到的内存带宽，使用全部 128 个分区并变化每个分区的大小。

![](https://substack-post-media.s3.amazonaws.com/public/images/be489b09-8ea2-4560-95a5-d1a3a7b63235_1600x1040.png)
*来源：SemiAnalysis*

结果显示，在 32 KiB 消息尺寸下，PSUM 读带宽从 ScalarE 的 453.9 字节/周期、VectorE 的 413.9 字节/周期起步；在约 256 KiB 消息尺寸下，两者都接近理论带宽 512 字节/周期（每 lane 每周期 4 字节，128 lane）。折算下来，每个引擎的带宽为 614.4 GB/s。从 NeuronCore-v3（Trainium2）起，两个引擎可并行执行 PSUM 读。我们的基准显示并行访问带来的带宽损失接近零，说明 PSUM 的设计能很好地支撑并行访问。两个引擎并行时，达到 1024 字节/周期。

![](https://substack-post-media.s3.amazonaws.com/public/images/8c08930d-9805-4f0c-9298-e8754204d519_1600x1040.png)
*来源：SemiAnalysis*
![](https://substack-post-media.s3.amazonaws.com/public/images/852edb00-910d-41f4-bd62-f401f41b7284_1860x1080.png)
*来源：SemiAnalysis*

较小消息尺寸下两个引擎的带宽差距，反映的是指令发射开销不同：ScalarE 约有 8 个周期的开销，VectorE 约 16 个周期。

## 张量引擎

张量引擎（Tensor Engine，TensorE）是执行矩阵乘法的硬件单元。架构上，TensorE 是一个脉动阵列（systolic array），由 128×128 的处理单元（PE）网格构成。128 这一维度与 SBUF、PSUM 的分区数一致；又因为 TensorE 从 SBUF 读取两个矩阵输入、把结果写入 PSUM，编程因此得以简化。TensorE 采用近存累加：输出在 PSUM 中累加，避免往返 HBM，对 epilogue 操作与连续矩阵乘尤为有用。NVIDIA Blackwell 也有同样的设计，Tensor Core 的输出在 TMEM 中累加。

我们用 API [`nisa.nc_matmul`](https://awsdocs-neuron.readthedocs-hosted.com/en/latest/nki/api/generated/nki.isa.nc_matmul.html) 调用 TensorE。对于 x @ y = z 的矩阵乘，输入维度如下：

- 驻留矩阵 x.T：[K, M]。M（驻留 fdim）的最大值为 128；TensorE 在 K=128 时达到满性能
- 流动矩阵 y：[K, N]。N（流动 fdim）的最大值为 4096。原因是 PSUM 每个分区 16 KiB，最多容纳 16384 B / 4B = 4096 个 FP32 元素
- 输出 z：[M, N]

注意 TensorE 要求驻留矩阵 x 转置，即硬件以 x.T 作为输入，但计算的是 x @ y。这源于 TensorE 的脉动阵列设计：脉动阵列计算的是 x 的行与 y 的列之间的点积。

### 简化的脉动阵列性能模型

在脉动阵列中，y 的每一列相对前一列错开一个元素。每次 TensorE 矩阵乘包含两步：LoadStationary（LS）把驻留矩阵载入阵列，MovingMultiply（MM）执行计算。MM 的每个周期，每个 PE 计算一个部分和，把 y 元素传给右侧的 PE，把部分和传给下方的 PE。

🔗 [[嵌入内容]](https://d1aa0887-81bc-406c-934e-168cbef765a8.substackcode.com/api/v1/code-embeds/render/a6b9224292af32408725ad34ba9c68283a4e515481d9cf2268448a43fbf73860/2ca6af812413?token=eyJ1dWlkIjoiZDFhYTA4ODctODFiYy00MDZjLTkzNGUtMTY4Y2JlZjc2NWE4IiwiaGFzaCI6ImE2YjkyMjQyOTJhZjMyNDA4NzI1YWQzNGJhOWM2ODI4M2E0ZTUxNTQ4MWQ5Y2YyMjY4NDQ4YTQzZmJmNzM4NjAiLCJwb3N0X2lkIjoyMjYyODE2NTMsInZpZXdlcl9yb2xlIjoicmVhZGVyIiwidmlld2VyX2lkIjpudWxsLCJpYXQiOjE3OTYwNjE1MTIsImV4cCI6MTc5NjE0NzkxMiwiaXNzIjoicHViLTYzNDk0OTIiLCJzdWIiOiJjb2RlLWVtYmVkIn0.VEl04P2Tf8HOQtBFO1jAziNaCwd0uZ3JxVDsSuJYCEc)

Trainium3 脉动阵列性能模型动画。来源：SemiAnalysis

理解脉动阵列之后，我们可以把指令延迟建模为 N+254 个周期。矩阵乘中，右下角元素最后完成计算，其完成时间取决于把 y 的左下角元素移入右下 PE 需要多少周期。聚焦 y 左下角元素的动态，可以看到三个阶段：填充（fill）、流动（stream）与排空（drain）。填充阶段指由于错位导致输入边缘未填满的时期，为 R-1 个周期，R 为 PE 网格的行数。流动阶段指最后一行进入 PE 网格的过程，左下角元素到达输入边缘需要 N 个周期。最后，排空阶段是 PE 消耗流动矩阵输入的阶段，y 的左下角元素到达右下 PE 需要 C-1 个周期，C 为 PE 网格的列数。总体上，延迟为 (R-1)+N+(C-1)=127+N+127=N+254 个周期。

当 N 足够大时，我们也可以把启动间隔（initiation interval）建模为约 N 个周期。启动间隔指连续发射多条相同指令时，指令发射之间的时间间隔。这里我们建模的是一系列 MM 指令发射之间的周期数。从脉动阵列的视角看，我们可以按同样的错位方式连续流入多个输入矩阵 y1、y2、……，下一条 MM 指令的计算会在下一个输入矩阵的元素流入 PE 时立即开始。在忽略填充与排空阶段的稳态下，每个 PE 在每条 MM 指令中流经输入矩阵 y 的一行，因此启动间隔为 N 个周期。不过，由于稳态假设，这仅在 N 较大时成立。

## nisa.nc_matmul 性能

我们收集实验结果验证建模。延迟结果可以几乎无误差地拟合到公式 N+393，说明 MM 指令存在约 140 个周期的开销，可能包含把结果写入 PSUM 等动作。

![](https://substack-post-media.s3.amazonaws.com/public/images/1ea66e84-6ca1-4468-b604-11e8a7809e59_1600x1040.png)
*来源：SemiAnalysis*

至于启动间隔，实验显示在加上固定 6 个周期开销后，我们能够可靠地预测 N >= 64、M=128 的矩阵乘形状的启动间隔。正如预期，模型在小 N 下失效：N=8 时观察到的启动间隔为 30 个周期，可能被其他开销主导。

![](https://substack-post-media.s3.amazonaws.com/public/images/e64cc1ab-490b-4be2-9612-96bd83379e7e_1600x1040.png)
*来源：SemiAnalysis*

我们的模型还预测 M 与两项性能指标都无关，实验也证实了这一点。在 N=512 时，延迟与启动间隔在所有 M 尺寸下保持不变。这对性能意义重大：LLM 推理的解码负载中矩阵乘往往 M 很小，而 M 不是性能的主要因素，这缓解了优化解码负载时的许多困难。

![](https://substack-post-media.s3.amazonaws.com/public/images/6656d7ea-1867-4250-bcb6-6cd246766bb3_2048x968.png)
*来源：SemiAnalysis*

我们还测量了更贴近实际的场景：驻留矩阵与流动矩阵都发生变化，kernel 在 LS 与 MM 指令之间交替，不同矩阵乘的两类指令可以重叠。结果显示，N=64 时利用率超过 90%；形状大于 N=128 时接近理论吞吐。

![](https://substack-post-media.s3.amazonaws.com/public/images/ed7bd215-4670-4fef-85d6-9d85b59deb88_1600x1040.png)
*来源：SemiAnalysis*

## 双行 FP8 矩阵乘性能

从 NeuronCore-v3（Trainium2）开始，TensorE 支持 FP8 矩阵乘。编程上，用户把参数 `perf_mode` 设为 `nisa.matmul_perf_mode.double_row`，双行模式支持的收缩维度为 K=256，是标准 K=128 的 2 倍。但脉动阵列仍是 128×128 的 PE 网格，因此底层实现上，双行模式把输入沿 K 维切成两块 tile 并行计算。计算过程中，每个 PE 从流动矩阵中一次取两个 FP8 元素，每周期完成两次乘加。

![](https://substack-post-media.s3.amazonaws.com/public/images/f08b6c0d-e790-4142-9c3b-c635c3d59881_1480x1243.png)
*来源：SemiAnalysis*

因此，FP8 双行模式的延迟与 BF16 版本几乎相同，我们在下面的实验中展示这一点。理论上 TensorE 可以把 FP8 矩阵乘的吞吐翻倍，因为延迟仍受同一脉动阵列网格约束。现实中我们看到 FP8 的指令延迟与启动间隔都与 BF16 版本几乎一致。

![](https://substack-post-media.s3.amazonaws.com/public/images/d6ba4b85-82d7-4d54-9c0b-5d56dc531578_1700x1080.png)
*来源：SemiAnalysis*
![](https://substack-post-media.s3.amazonaws.com/public/images/79dca9ae-235e-420d-9b2c-ea2013502c7c_1700x1080.png)
*来源：SemiAnalysis*

然而在 LS 与 MM 指令交替的现实场景中，double_row 模式 FP8 的表现喜忧参半。相同形状对比下，FP8 在 N=96 之前都不如 BF16，要到 N=256 之后才达到 2 倍计算吞吐——这说得通，因为 FP8 实际执行的 N 尺寸只有一半。若考虑有效 N 尺寸，双行模式 FP8 要到 N=64 才开始显现吞吐优势。

FP8 比 BF16 更频繁地触发功耗降频，这意味着典型性能可能不如我们满速测量的结果理想。

![](https://substack-post-media.s3.amazonaws.com/public/images/49679706-89c7-41d9-9ae8-8d544d51ff07_1700x1080.png)
*来源：SemiAnalysis*

## 微缩放矩阵乘性能

NeuronCore-v4（Trainium3）通过新 API [`nisa.nc_matmul_mx`](https://awsdocs-neuron.readthedocs-hosted.com/en/latest/nki/api/generated/nki.isa.nc_matmul_mx.html) 引入微缩放格式（MXFP4、MXFP8）矩阵乘支持。

### Quad-MX 矩阵乘

进一步扩展 FP8 矩阵形状，`nc_matmul_mx` 通过 quad-MXFP8 数据类型支持 K 维 512（标准值的 4 倍）。用户把矩阵传入 API `nisa.quantize_mx`，沿 K 维压缩矩阵，每 4 个 MXFP8 元素打包成一个 quad-MXFP8 元素，使 K 变为 128。Trainium3 把量化步骤交给用户，而不是由 TensorE 完成，这与 NVIDIA、AMD GPU 等主要支持 MX 的硬件不同。这减少了矩阵乘指令内的量化开销，但把量化步骤暴露给用户去优化。

使用 quad-MXFP8 数据类型时，LS 载入驻留矩阵、MM 流入流动矩阵的方式都更接近标准 `nc_matmul`，只是每个元素宽 4 字节。`nc_matmul_mx` 接受 quad-MXFP8 输入，理论上与 BF16 `nc_matmul` 具有相同的性能特征，因此吞吐为 4 倍。现实中，quad-MXFP8 的延迟与启动间隔确实与 BF16 `nc_matmul` 相近，但仍有轻微开销——考虑到反量化步骤，这可以理解。计算吞吐方面，quad-MXFP8 在大多数形状下优于 BF16 版本，但只有 N 大于 128 时才达到 4 倍吞吐。

![](https://substack-post-media.s3.amazonaws.com/public/images/315424ad-b040-4d30-9420-39659fe40c57_1700x1080.png)
*来源：SemiAnalysis*
![](https://substack-post-media.s3.amazonaws.com/public/images/f6f4ef00-6e87-4ee3-a086-dc26af58f9c4_1700x1080.png)
*来源：SemiAnalysis*
![](https://substack-post-media.s3.amazonaws.com/public/images/14aced3b-c5d7-4959-b4d1-4b987ee2a18c_1700x1080.png)
*来源：SemiAnalysis*

### 行分块模式

行分块模式是 NeuronCore-v4（Trainium3）中 `nc_matmul_mx` 独有的另一项新特性。行分块模式允许用户并发执行多个 K 维更小的矩阵乘，提高 TensorE 的利用率。TensorE 的实现方式是沿行切分脉动阵列，输出结果时不让部分和贯穿整个阵列向下传递。行分块模式提供多种配置，包括 tile 尺寸 (32, 128) 与 (64, 128)。一个 tile 代表切分后的脉动阵列，因此 tile 尺寸指的是 quad 元素的数量，打包后的 K 维本质上就是分区大小，我们记为 Kp。

理论上，行分块模式应提供 T 倍吞吐，T 为 tile 数量。这里我们对比未分块、已分块与标准全阵列三种配置。

![](https://substack-post-media.s3.amazonaws.com/public/images/3107d9fd-7145-4837-b9b2-d6aaf6a0a70b_1800x1120.png)
*来源：SemiAnalysis*

结果显示，行分块模式确实提升了利用率、实现了更高吞吐，在 N >= 128 时接近理论上的 2 倍 / 4 倍提升。与标准全阵列配置相比，行分块模式保留了约 90% 的全阵列吞吐，并在 N=512 时追平差距。行分块模式的一个限制是：由于输出矩阵元素数量翻倍 / 翻四倍，受 PSUM 容量所限，某些形状可能不被支持。

## 全芯片性能与功耗降频

我们进一步考察功耗降频对 TensorE 性能的影响：以整颗芯片激活的方式做基准，具体是在一颗芯片的 8 个 NeuronCore 上跑 8 个矩阵乘 kernel。我们对比所有数据类型，包括 BF16、双行 FP8、MXFP8 与 MXFP4，并采用 (M, N) = (128, 512) 的典型形状，每种数据类型取最大 K 尺寸。

总体上，BF16 接近最大计算吞吐，双行 FP8 与 MXFP4 约在 90% MFU，MXFP8 则被严重降频至 68.6% MFU。为了建立不受功耗降频影响的对照，我们用 AWS 的电源配置工具施加限频配置，把最大加速时钟从 2.4 GHz 降至 2 GHz。如下所示，除 MXFP8 外所有精度都接近 2 GHz 频率下的最大吞吐，但相比原始 MFU 约被降频到 80%。MXFP8 则达到 2 GHz 频率下 84.5% 的 MFU，真实 MFU 提升 1.9 个百分点。这表明功耗降频是使用 TensorE 跑 MXFP8 矩阵乘的关键问题。

![](https://substack-post-media.s3.amazonaws.com/public/images/bd572d8f-fc3f-4871-b417-f08487cad514_2048x892.png)
*来源：SemiAnalysis*

# 超越函数

超越函数（transcendental function）是模型激活中用到的数学运算；由于自身数学计算的复杂性，这类运算对 kernel 性能至关重要。默认情况下由 ScalarE 计算超越函数；要对 ScalarE 编程，我们调用 [`nisa.activation`](https://awsdocs-neuron.readthedocs-hosted.com/en/latest/nki/api/generated/nki.isa.activation.html) 并把数学运算（例如 `nl.gelu`）作为参数传入。从 NeuronCore-v4（Trainium3）起，[其他引擎也支持少量超越函数](https://awsdocs-neuron.readthedocs-hosted.com/en/latest/nki/api/nki.api.shared.html#nki-act-func)。例如 GpsimdE 支持 sigmoid 等函数，VectorE 通过新 API [`nisa.exponential`](https://awsdocs-neuron.readthedocs-hosted.com/en/latest/nki/api/generated/nki.isa.exponential.html) 支持指数函数。

我们先测指数函数，因为[指数函数的吞吐是 FlashAttention 操作的一大性能瓶颈](https://tridao.me/blog/2026/flash4/#feeds-and-speeds)。这里对比 VectorE 与 ScalarE，看 VectorE 能带来多少性能提升。基准设置遵循最常见的 softmax 精度：FP32 输入 / BF16 输出，以及 BF16 输入 / BF16 输出。根据文档（[此处](https://awsdocs-neuron.readthedocs-hosted.com/en/latest/nki/guides/architecture/trainium_inferentia2_arch.html#scalar-engine)与[此处](https://awsdocs-neuron.readthedocs-hosted.com/en/latest/nki/guides/architecture/trainium_inferentia2_arch.html#vector-engine)），两个引擎都有 128 条计算 lane，与 PSUM、SBUF 的分区维度一致。每个周期，ScalarE 处理 1 个元素，VectorE 处理 2 个 FP32 元素 / 4 个 BF16 元素。我们保持分区维度为 128，遍历不同自由维度尺寸，元素处理吞吐如下。

基准显示，ScalarE 与 VectorE 的 FP32 输入在 fdim=256 左右就迅速接近理论吞吐；而 BF16 输入要到 fdim=1024 才接近 512 元素/周期。指令延迟方面，ScalarE 在 fdim=16 就迅速饱和，之后延迟随 fdim 增长；VectorE 则在 FP32 输入下 fdim=64、BF16 输入下 fdim=128 饱和。

![](https://substack-post-media.s3.amazonaws.com/public/images/fddcd92e-1761-425d-a239-8348d6fd2a76_1600x1040.png)
*来源：SemiAnalysis*
![](https://substack-post-media.s3.amazonaws.com/public/images/5e2eb2ff-4991-45c8-968f-1ecd21848bce_1600x1040.png)
*来源：SemiAnalysis*

`nisa.exponential` API 提供了许多与 FlashAttention 相关的特性，包括为稳定 softmax 而做的减最大值，以及用于累加指数和计算的输入求和。看到这样的人体工学改进，我们非常欣慰。

我们进一步基准了 LLM 中常用的激活函数。令人惊讶的是，所有激活函数表现完全一致，在 fdim=256 时达到接近最大 128 元素/周期的性能。

![](https://substack-post-media.s3.amazonaws.com/public/images/74418762-817d-4764-9261-9103dc85c145_2270x1110.png)
*来源：SemiAnalysis*
![](https://substack-post-media.s3.amazonaws.com/public/images/e8f38e6a-d14a-47ae-a6b0-a665aa2b6f69_1600x1040.png)
*来源：SemiAnalysis*

# 逻辑 NeuronCore 内部通信

Trainium 支持把 2 个物理 NeuronCore 归组为一个逻辑 NeuronCore（LNC）。物理上，一个 LNC 映射到共享同一 HBM 堆栈的两个 NeuronCore。LNC 内的物理 NeuronCore 有两种通信方式：通过 DMA 引擎在 SBUF 上交换数据；以及借助信号量（semaphore）机制访问共享 HBM。

[`nisa.sendrecv`](https://awsdocs-neuron.readthedocs-hosted.com/en/latest/nki/api/generated/nki.isa.sendrecv.html) 实现双向数据交换，本质上是一次两 rank 的 all-gather。sendrecv 支持使用主 DMA 引擎以及 GpsimdE 中的 DMA 引擎。经由 GpsimdE 的 sendrecv（GpSIMD DMA）延迟更低，但有消息尺寸限制。我们的基准显示，在 512 字节的小消息下 GpSIMD DMA 的延迟最多比主 DMA 低 2.6 倍，但随着消息尺寸增大优势收窄，两种传输方式在 32 KiB 处交叉。对主 DMA 引擎而言，消息尺寸超过 128 KiB 后延迟大幅上升，带宽在 14 MiB 时接近饱和，达到 572 GB/s。消息尺寸再往上加就会报错，很可能是因为 SBUF 容量为 32 MiB。

![](https://substack-post-media.s3.amazonaws.com/public/images/39bb27a0-69ca-41f9-9f91-9bf62bc877f4_2048x819.png)
*来源：SemiAnalysis*

Neuron 还支持 all-reduce 版本 `nisa.sendrecv_compute`：传入一个 NKI 算子，NeuronCore 会执行融合的 all-gather 与 reduce 操作。这里我们对比朴素的 sendrecv + tensor_tensor add 与 sendrecv_compute add。较小消息尺寸下有小幅改善，但在大消息下出现性能损失。

![](https://substack-post-media.s3.amazonaws.com/public/images/79d8d7ae-7314-4cb9-afbe-d685f6b9d4f6_2048x819.png)
*来源：SemiAnalysis*

共享 HBM 模式是一种 all-gather：用 `nl.shared_hbm` 访问共享 HBM，用 `nisa.core_barrier` 同步 NeuronCore。两个 NeuronCore 各自把 tile 从自己的 SBUF 写到共享 HBM，等待信号量，再把对方的 tile 从共享 HBM 拷回自己的 SBUF。为了解信号量机制的开销，我们还基准了本地拷贝作为对照。

![](https://substack-post-media.s3.amazonaws.com/public/images/e3cf6996-9cb6-48c2-a292-110c11ead6bd_2048x819.png)
*来源：SemiAnalysis*

总体来看，core barrier 信号量带来 10-20% 的延迟开销。相比共享 HBM + 信号量，sendrecv 是执行两 rank all-gather 更高性能的选择，因为它跳过 HBM、直接在 SBUF 之间传输。

延迟曲线在 8 KiB 附近出现一个奇怪的凹陷，我们探究了原因。我们假设这一凹陷是因为分区大小恰好匹配 HBM 的突发写尺寸。更小的尺寸会频繁触发读—改—写操作，从而增加延迟；另一方面，更大尺寸下延迟由数据传输时间主导。

看起来，成因是分区大小而非消息大小。当我们固定消息尺寸、改变分区数量与分区大小时，分区大小从 16 字节增至 32 字节，延迟下降 2-3 倍。

![](https://substack-post-media.s3.amazonaws.com/public/images/a43d5d65-68ea-4555-9cba-3d67f7f2794b_1800x1080.png)
*来源：SemiAnalysis*

在 128 分区配置下遍历分区大小，我们看到分区大小为 32 的倍数时延迟下降。这暗示 HBM 的写突发可能是 32 字节。

![](https://substack-post-media.s3.amazonaws.com/public/images/2e0e88a7-dc97-4ad7-ae23-42371298692c_2000x1080.png)
*来源：SemiAnalysis*

## LNC 间集合通信

Neuron 通过集合通信 API `nki.collectives` 支持 LNC 级通信，范围从芯片内一直到整个 UltraServer。我们使用 Neuron 集合基准 nccom-test 测试了主要集合操作，包括 all-gather、all-reduce、reduce-scatter 与 all-to-all。

## 芯片内 LNC 集合通信

对芯片内 LNC，NKI 集合 API 支持两类数据传输的源与目的：HBM 到 HBM，以及 SBUF 到 SBUF。对 HBM 到 HBM 的集合操作，我们看到所有操作的带宽在消息尺寸约 256 MiB 时进入平台期，并保持到 4 GiB。具体运行哪种算法取决于 Neuron 的集合算法选择。[Neuron 节点内集合通信文档](https://awsdocs-neuron.readthedocs-hosted.com/en/latest/neuron-runtime/explore/intranode-collective-comm.html#algorithm-summary)指出，Neuron 对不同消息尺寸选择不同算法：小消息用 Mesh，中等消息用 Recursive Doubling Halving（RDH），大消息用 KangaRing，Ring 作为兜底。

![](https://substack-post-media.s3.amazonaws.com/public/images/14d46d8e-d5b5-4872-9662-c7a34575e705_1614x706.png)
*来源：Neuron 节点内集合通信文档*

在单芯片上，all-gather 在 2 MiB 及以下使用 Mesh，从 4 MiB 起使用 RDH。all-reduce、reduce-scatter 与 all-to-all 在我们测试的所有尺寸上都停留在 Mesh。

SBUF 到 SBUF（sb2sb）集合操作把输入、输出与缓冲区都分配在 SBUF 而非 HBM 上。sb2sb 避免往返 HBM，对通信—计算重叠的 kernel 降低延迟有利。测试中我们发现，sb2sb 最多可跑 24 MiB 的 all-gather、reduce-scatter 与 all-to-all，以及 16 MiB 的 all-reduce——尽管 SBUF 容量为 32 MiB；我们认为集合操作的中间步骤可能需要额外内存。目前，sb2sb 在约 2 MiB 以内与 HBM 到 HBM 表现相当；超过之后，all-to-all 仍持平，其余三种操作趋于平坦而 HBM 继续攀升。不过，亚马逊工程师正在优化 sb2sb 集合操作，我们预期其性能未来会快速改善。

![](https://substack-post-media.s3.amazonaws.com/public/images/4cc7191f-639b-4a55-aca7-b920b0a55c59_2048x602.png)
*来源：SemiAnalysis*

## 跨节点集合通信

为展示 Trainium3 在集合操作上的可扩展性，我们用四种 world size 基准了主要集合操作：1 颗芯片（4 rank）作为基线、1 个节点（64 rank）、1 个机柜（128 rank）与 1 个 UltraServer（256 rank）。我们看到芯片级集合操作显著优于其他 world size，在 16 MiB 以下尺寸时带宽约为后者的 1.5 倍到 3 倍。其余三种配置表现相近，1 节点配置在较小消息尺寸下略优。这说明机柜设计在扩展时不会损失性能。对 all-to-all，芯片级带宽约为节点级与机柜级的 9 倍到 10 倍，意味着在单芯片内做 all-to-all 极具优势。

![](https://substack-post-media.s3.amazonaws.com/public/images/06fee2f4-224c-4162-8580-3857f79dce3b_2048x592.png)
*来源：SemiAnalysis*

**我们将在 CollectiveX 中进一步测试，它运行更复杂、更真实的集合通信模式，几周后将公开发布。**

我们对比了不同链路类型下 2 节点集合操作的性能，包括机柜内 NeuronLink、跨机柜对等 NeuronLink 与跨机柜非对等 EFA。总体上，两种 NeuronLink 表现大致相同，机柜内链路只在 256 MiB 及以上的消息尺寸下才明显优于跨机柜。对比 NeuronLink 与 EFA，NeuronLink 类型带宽约为 EFA 的 1.65 倍。all-to-all 是特例：只有机柜内 NeuronLink 支持 128 rank 的 all-to-all，而 EFA 只支持受限的 2 rank、64 组 all-to-all。机柜内 NeuronLink 最高达到 31 GB/s，而跨机柜非对等 EFA 只能达到 8 GB/s。

![](https://substack-post-media.s3.amazonaws.com/public/images/fb39c679-8db0-4ce4-b980-651ef34df2ce_2048x592.png)
*来源：SemiAnalysis*

## Trainium3n

在[《AWS Trainium3 深度解析》](https://newsletter.semianalysis.com/p/aws-trainium3-deep-dive-a-potential)一文中，我们解释了 Trainium3 NL32x2 Switched 的不同网络架构。我们所有基准都运行在 [gen1 交换机 tray 上的 Trainium3 NL32x2 Switched](https://newsletter.semianalysis.com/i/180683426/trainium3-nl32x2-switched-with-gen1-switch-trays)，但本节呈现 [gen2 交换机 tray 上的 Trainium3 NL32x2 Switched](https://newsletter.semianalysis.com/i/180683426/trainium3-nvl32x2-switched-on-gen2-switch-trays) 的集合操作基准结果，并与 gen1 版本对比。

Gen1 使用 160 lane 的 Astera Scorpio X 交换机连接一个机柜内的 32 颗芯片，lane 数量约束导致双交换机平面设计。另一方面，gen2 在 AWS 文档中标注为 Trainium3n（trn3n），采用 320 lane 的 Astera Scorpio X 交换机，8 台交换机组成单一交换机平面来连接机柜内所有芯片。双交换机平面意味着机柜内部分芯片之间相隔两跳（一跳交换机加一段 tray 链路）；而单一交换机平面让机柜内每颗芯片都只隔一跳交换机。理论上这会降低节点级、机柜级与 UltraServer 级通信的延迟，实验结果如下。

在大消息尺寸下，Trainium3n 的设计还提升了所有集合操作的带宽。最引人注目的是，Trainium3n 的 all-to-all 带宽达到 2.8 倍，这对混合专家（MoE）模型负载非常有帮助。

![](https://substack-post-media.s3.amazonaws.com/public/images/4da8c166-d438-4d13-965e-f9724c023956_2048x660.png)
*来源：SemiAnalysis*

在小消息尺寸下，延迟给出同样的结论——此时每次操作的耗时主要是固定成本而非带宽。收益最大的是机柜级：在 Trainium3n 上，跨一个机柜两个节点的 all-reduce 与 reduce-scatter 集合操作，耗时几乎与单节点内相同；而 gen1 每跨出节点就要付出明显的台阶式代价。这正是省掉的那一跳交换机直接体现出来。收益一直延续到整个 UltraServer：两种操作都比 gen1 快约五分之一到四分之一。

![](https://substack-post-media.s3.amazonaws.com/public/images/4702035f-3f60-41ee-89b1-4496ace8ffa1_3600x1160.png)
*SemiAnalysis*

all-to-all 在节点级与机柜级有适度改善。唯一能跑起来的跨机柜 all-to-all 是 EFA 上两个非对等节点之间的 2 rank 小分组，在这一场景下两代产品表现完全一致，延迟约为机柜内的 3 倍。

# 芯片内与纵向扩展的周期级延迟与带宽拓扑

## 芯片内 NeuronCore 到 NeuronCore

![](https://substack-post-media.s3.amazonaws.com/public/images/84521e43-2ef8-4dcf-8642-dd01c714876f_1608x920.png)
*来源：SemiAnalysis*

一颗 Trainium3 芯片由 2 个 die 组成，每个 die 含 2 个 SENG。SENG 是「共享引擎」（shared engine）的缩写，由共享一个 HBM 堆栈的两个 NeuronCore 构成，因此一颗芯片有 8 个核心、4 个堆栈。每个核心还有自己的 SRAM：SBUF 存放 kernel 的工作 tile，PSUM 存放矩阵乘的部分和。一个 HBM 堆栈只服务自己那一对核心，因此这对核心永远不会与其他核心争抢内存带宽。代价是每颗芯片有四个独立的 HBM 域：需要在 SENG 之外使用的数据，必须通过 DMA 拷贝或集合操作搬移。

在核心到核心的交换延迟/带宽图中，可以看到 SENG 内的传输更快，跨 die 最慢——因为没有对角连线。

![](https://substack-post-media.s3.amazonaws.com/public/images/bd0f0c73-205b-4323-99c9-55ad7c57edd5_2048x1101.png)
*来源：SemiAnalysis*

## 节点级周期级延迟与带宽拓扑

如我们在上一篇 Trainium3 文章中所说，一个 tray 内的两颗芯片直连，tray 之间通过每个机柜的两个交换机平面连接：一个用于偶数编号芯片，一个用于奇数编号芯片。因此，不同 tray 中偶数芯片与奇数芯片之间的流量要多走一跳，在芯片到芯片矩阵中呈现为棋盘格图案。

![](https://substack-post-media.s3.amazonaws.com/public/images/c497b863-ace1-4111-a748-9caf7ec08fe1_2048x1082.png)
*来源：SemiAnalysis*

更新的机柜改用单平面设计，一个交换机平面连接机柜内全部 32 颗芯片。这些机柜使用 Gen2 PCIe 交换机 tray，消除了棋盘格图案。

![](https://substack-post-media.s3.amazonaws.com/public/images/9a429261-0ea3-4f98-a861-3388c34f53e0_2048x1082.png)
*来源：SemiAnalysis*

## UltraServer 机柜级周期级延迟与带宽拓扑
