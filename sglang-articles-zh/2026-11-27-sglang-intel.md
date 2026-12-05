---
title: "SGLang 把 Intel Xeon CPU 与 Intel GPU 作为一等平台：执行路径与低精度推理"
title_en: "SGLang on Intel Xeon CPUs and Intel GPUs as First-Class Platforms: Execution Paths and Low-Precision Inference"
author: "RadixArk & Intel"
date: "November 27, 2026"
source: https://lmsys.org/blog/2026-11-27-sglang-intel/
translated: 2026-12-05
previewImg: /images/blog/2026-11-25-sglang-intel/architecture.png
type: blog
---

# SGLang 把 Intel Xeon CPU 与 Intel GPU 作为一等平台：执行路径与低精度推理

> 原文：[SGLang on Intel Xeon CPUs and Intel GPUs as First-Class Platforms: Execution Paths and Low-Precision Inference](https://lmsys.org/blog/2026-11-27-sglang-intel/) · LMSYS Blog · RadixArk & Intel

在 Intel Xeon CPU 与 Intel GPU 上高效做 LLM 推理，取决于针对各架构量身定制的优化。本文考察 [RadixArk 与 Intel 的合作工作](https://www.intc.com/news-events/press-releases/detail/1787/intel-radixark-collaborate-to-advance-open-ai-inference-on)：在 Intel Xeon 上基于 Intel Advanced Matrix Extensions（Intel AMX）的计算、线程放置与编译执行，以及在 Intel GPU 上的注意力与 MoE kernel 和图执行。特别地，我们深入看 Xe2 MXFP4 路径——它把专家权重以压缩形式留在设备内存，并在计算 kernel 内部转换权重 tile。我们还描述了这些路径所支持的配置与限制。

## 共享的服务接口，专用的执行路径

SGLang 提供统一的服务接口，而各后端在其下专化执行与计算路径。如下图，计算 kernel 实现注意力、专家 GEMM 等操作；执行层组织运行它们所需的线程、缓冲与数据放置。二者如何交互很重要：kernel 效率取决于周围执行路径产生的形状、布局与内存访问模式。

![共享的 SGLang 服务接口之上是分开的 Intel Xeon CPU 与 Intel GPU 执行路径，并按后端分别验证。](/images/blog/2026-11-25-sglang-intel/architecture.png)

***图 1.** 共享服务接口、硬件专用执行。支持按后端与配置分别验证；该图不暗示功能对等或自动的 CPU-GPU 负载放置。*

Intel 在 SGLang 的上游工作始于 CPU 使能，随后逐步扩展到 Intel CPU 与 Intel GPU（XPU）两个后端，涵盖优化 kernel、注意力与 MoE、量化、图执行、分布式推理、模型使能，以及持续集成以在 Intel 硬件上验证改动。这些努力同时处理性能关键的执行路径与维持后端支持所需的集成工作。

在 Intel Xeon 上，这意味着把 Intel AMX 计算与线程放置、NUMA 局部性结合。在 Intel GPU 上，设备派发与缓冲组织支撑 SYCL kernel，包括分组 MoE GEMM。两条路径都必须在框架边界保持张量与模型语义，并通过算子测试与模型级验证检查正确性。下面几节更细致地考察这些 CPU 与 GPU 执行路径。

## Intel Xeon：CPU 原生推理

SGLang 的 Xeon 路径把矩阵计算加速与 CPU 专用执行控制结合起来。这些优化既针对算子内部的算术，也针对围绕算子的拓扑与运行时开销：

- **Intel AMX 加速的矩阵计算。** 在受支持的 Xeon 处理器上，Intel AMX 在 CPU 后端加速矩阵运算。这对 dense 投影与专家计算有意义，尽管收益取决于矩阵形状与批量大小。
- **W8A8 INT8 推理。** CPU 路径支持 8 位权重与激活的兼容检查点，通过 `--quantization w8a8_int8` 选择。这相对 BF16 减少操作数存储；量化缩放与模型兼容性仍是执行契约的一部分。
- **NUMA 感知执行与内存局部性。** SGLang 按 NUMA 或 L3 缓存拓扑对物理核心分组，在暴露该信息的 Xeon 子 NUMA 集群上亦然。`SGLANG_CPU_OMP_THREADS_BIND` 提供显式的每 rank 亲和性控制。让核心指派与内存局部性对齐有助于限制远程内存流量；而增加张量并行 rank 也会引入通信成本。
- **编译式 CPU 执行。** 在 Intel AMX 系统上，`--enable-torch-compile` 启用 CPU 图执行以减少 Python 开销。解码使用批量大小分桶；可选的 prefill 图使用总 token 分桶。完整 prefill 后端仍是实验性，需要显式启用。

这些控制项应结合模型、上下文长度与并发一起调优。仅靠更快的矩阵 kernel 并不能消除 KV 缓存流量、NUMA 效应或并行通信开销。

## Intel GPU：构建原生 XPU 服务栈

SGLang 的 Intel GPU 支持走过类似进程，从 PyTorch XPU 设备使能走向更广的优化服务后端。SGLang 的 Intel GPU 后端通过 PyTorch 的 XPU 路径把 SYCL kernel 与服务级执行优化结合起来。工作覆盖注意力、专家计算、低精度与生成开销：

- **优化注意力 kernel。** XPU kernel 库包含 Flash Attention 与多头潜在注意力（MLA）实现，并有专门的 prefill 与 decode 路径。这些路径针对不同的 query 规模与 KV 缓存访问模式，而不是把所有注意力负载当作同一种计算。
- **MoE 加速。** 分组 GEMM kernel 处理 token 数各异的专家计算。外围 GPU 操作组织输入并合并专家结果，让 MoE 执行路径留在设备上，而不是用 Python 循环驱动专家计算。
- **低精度计算。** kernel 库包含 FP8 与 MXFP4 专家计算路径。这些实现把量化权重与所需的缩放处理、GEMM kernel 配对。可用性取决于 GPU 架构、检查点格式与所选执行路径；有文档的 Xe2 MXFP4 示例详见下文。
- **投机解码。** EAGLE 式的起草-验证流程在目标模型验证前提出多个候选 token。XPU 实现包含树构建、验证与投机采样 kernel。潜在解码收益取决于候选接受率与起草、验证的成本；模型与后端兼容性仍需验证。
- **XPU 图执行。** 图捕获与重放减少重复的主机侧 kernel 启动开销。实验性 XPU 路径按批量大小捕获解码图、按 token 长度分桶捕获 prefill 图，并提供分段 prefill 选项。解码与 prefill 图执行均为可选，且取决于所选模型与后端配置。

这些优化针对不同瓶颈：设备计算、目标模型解码步数与主机启动开销。它们的合并效果必须在服务层评估。下一节考察低精度专家计算背后的格式与 kernel 契约。

## 低精度 MoE：细看 MXFP4

Xe2 MXFP4 MoE 路径把专家权重以压缩形式保留在设备内存，并在分组 GEMM 内转换权重 tile。这避免物化一份完整的 BF16 专家权重副本，同时保留 BF16 激活。

![打包的 MXFP4 权重与 BF16 激活送入 W4A16 分组 GEMM；一个 32 权重块含缩放共 17 字节，而 BF16 为 64 字节。](/images/blog/2026-11-25-sglang-intel/mxfp4-moe.jpg)

***图 2.** 打包权重执行与每 32 权重块的原始存储。存储对比不是模型内存或吞吐的测量。*

- **紧凑的专家权重存储。** 每 32 个 MXFP4 值的块用 16 字节存权重、1 字节存缩放，而 BF16 权重需 64 字节（均未计对齐填充）。
- **在计算 kernel 内转换。** W4A16 把 4 位存储权重与 16 位激活结合。在这条 Xe2 路径上，权重 tile 在 kernel 内解包并缩放到 BF16；W4A16 不意味原生 FP4 算术。
- **选择性量化。** 在有文档的 GPT-OSS-20B 示例中，MoE 专家权重使用 MXFP4，而注意力、router、嵌入与输出头层保持 BF16。KV 缓存、激活与工作区仍计入总内存。

这条有文档的路径面向 Xe2 / BMG（Arc B 系列与 Arc Pro B 系列）。专家并行尚未对它验证；其他设备与检查点需要单独验证。

## 用 EPD 探索异构推理

异构推理可以指把请求的不同阶段指派给不同资源，而不是整条流水线只选一种设备。SGLang 的 Encoder-Prefill-Decode（EPD）分离为视觉语言模型服务中拆分这些阶段提供了框架：

- **Encoder。** 把视觉输入处理为嵌入。其计算需求取决于视觉 encoder、图像分辨率以及图像或视频帧数量。
- **Prefill。** 处理文本 token 与视觉嵌入以初始化语言模型的 KV 缓存。更长的提示会提高这一阶段的计算与内存需求。
- **Decode。** 自回归生成 token，反复访问权重与不断增长的 KV 缓存。内存带宽与延迟常成为重要约束。

一个值得评估的候选部署是：把尺寸合适的视觉 encoder 放在 Intel Xeon 上，prefill 与 decode 放在独立的 Intel GPU 工作池。角色分离让容量可随视觉输入、提示长度与输出长度组合的变化而独立配置。

![示意性的 EPD 部署：候选 Intel Xeon encoder 与独立的 Intel GPU prefill、decode 池；这不是经过验证的 Intel EPD 配置。](/images/blog/2026-11-25-sglang-intel/epd-heterogeneous.jpg)

***图 3.** 示意性的异构 EPD 放置，非经验证的 Intel 配置。箭头表示逻辑数据流；路由、控制面细节与相关请求状态传输从图中省略。*

代价是额外的嵌入与 KV 缓存传输，以及工作池之间的协调。该映射需要验证 CPU 上的 encoder 支持、GPU 执行路径、张量与 KV 缓存格式以及跨后端传输。它是一个架构示例，而非宣称任意 CPU-GPU 组合已经可用或能提升性能。

对 Intel Xeon 部署，先看 CPU 服务器指南并检查处理器能力、核心拓扑、内存容量与预期精度。对 Intel GPU，用 XPU 指南选择有文档的设备与模型配置。sgl-kernel-xpu 仓库包含底层 kernel、测试与基准；仅构建该库并不构成完整的 SGLang 服务安装。

## 共同工程开放 AI 基础设施的未来

把 Intel CPU 与 GPU 做成 SGLang 的一等平台，是 RadixArk 与 Intel 深度、战略性共同工程的结果。

我们的工程团队并非各自为战，而是跨整个 AI 栈协作——从重新定义服务架构到共同设计硬件感知的计算抽象。这种联合创新确保 SGLang 框架能无缝释放 Intel 全面的 Xeon 与 XPU 产品线的潜力，让开发者以前所未有的灵活性部署可扩展的 AI 方案。

我们在最有效的层次上共同解决复杂的部署瓶颈。无论是为 Intel 硬件共同开发高度调优的 kernel、为复杂 CPU 拓扑精炼内存管理，还是把 SGLang 的共享抽象提升到原生支持高级异构工作流，共同目标都是交付统一、无摩擦的开发者体验。

这段合作的基石是我们对「上游优先」理念的共同承诺。通过把这些协同创新直接集成进 SGLang 核心仓库，我们确保 Intel 平台支持与框架快速演进的功能一道自然演进。这种持续的联合努力让更广泛的开源社区受益：强化设备抽象、拓宽平台验证，并为真正硬件无关的 AI 服务生态铺路。

> "高效推理要求系统性的解法：kernel、内存管理与服务执行必须针对硬件一起调优。我们与 Intel 的合作把这项工作带进上游 SGLang，并配有针对 Intel Xeon CPU 与 Intel GPU 的定制优化。随着模型与推理技术演进，维护并验证这些执行路径同样重要。我们与 Intel 及 SGLang 社区一起，为开发者打造更坚实的基础，让他们能选择适合自身负载的硬件。"

—— **Banghua Zhu**，RadixArk CTO

> "我们与 RadixArk 的工作把开发者体验放在首位。通过在上游 SGLang 直接共同工程，我们在 Intel CPU 与 GPU 上提供高度优化、开箱即用的推理。我们希望开发者能通过同样的 SGLang 体验部署最先进的开放模型，并能在不同硬件后端间迁移负载，而无需大规模重构或人为限制。"

—— **Bill Pearson**，英特尔数据中心软件副总裁

## 下一步

对 Intel GPU，持续的工作包括新兴 LLM 与扩散负载、新注意力架构、量化 GEMM 与 MoE、图执行、分布式服务以及未来的 Intel GPU 平台。

对 Intel Xeon，关注方向包括低精度计算、GEMM 与 MoE、缓存与 NUMA 优化、图执行、长上下文负载以及即将到来的 Xeon 平台。

在两个平台上，RadixArk 与 Intel 合作的目标都很直接：

让 Intel CPU 与 GPU 成为 SGLang 的一等平台，同时保持让 SGLang 引人注目的开发者体验——开放的服务框架、对最先进模型与推理技术的快速支持，以及挑选最适合负载的硬件的日益灵活性。

要覆盖全部模型与 SGLang 特性以实现这一愿景，前方还有更多工作。RadixArk 与 Intel 期待继续在上游做这些工程，并与 SGLang 社区一道让异构推理越来越实用。

## 在 Intel 平台上开始

SGLang 为在 Intel Xeon CPU 与 Intel GPU 上部署提供平台专用指南。按下列指南完成环境准备、安装与服务引擎启动：

- [Intel Xeon CPU](https://docs.sglang.io/docs/hardware-platforms/cpu_server)：配置 CPU 环境与服务进程，涵盖 Intel AMX 执行、线程亲和性、NUMA 放置与受支持的量化路径。
- [Intel GPU（XPU）](https://docs.sglang.io/docs/hardware-platforms/xpu)：配置 GPU 驱动与 PyTorch XPU 依赖，安装 SGLang，并为你的部署选择注意力与量化设置。

先从有文档的模型与精度配置开始，再针对你的负载调优并行策略与可选特性。模型专用示例与 kernel 开发参见：

- [SGLang 模型部署 cookbook](https://docs.sglang.io/cookbook/intro)
- [sgl-kernel-xpu：kernel、测试与基准](https://github.com/sgl-project/sgl-kernel-xpu)
