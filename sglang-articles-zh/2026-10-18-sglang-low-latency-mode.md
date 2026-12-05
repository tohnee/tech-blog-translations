---
title: "SGLang 低延迟模式：内核与运行时"
title_en: "SGLang Low-Latency Mode: Kernels and Runtime"
author: "SGLang, NVIDIA and AMD teams"
date: "October 18, 2026"
previewImg: /images/blog/sglang-vendor-kernel-runtime/figure-1.svg
source: https://lmsys.org/blog/2026-10-18-sglang-low-latency-mode/
translated: 2026-12-05
type: blog
---

# SGLang 低延迟模式：内核与运行时

> 原文：[SGLang Low‑Latency Mode: Kernels and Runtime](https://lmsys.org/blog/2026-10-18-sglang-low-latency-mode/) · LMSYS Blog · SGLang, NVIDIA and AMD teams

SGLang、NVIDIA 与 AMD 团队 2026 年 10 月 18 日

本页目录

- [面向低延迟推理的内核](#kernels-for-low-latency-inference)
- [NVIDIA 低延迟内核](#nvidia-low-latency-kernels)
- [时间花在哪里](#where-the-time-goes)
- [低延迟专项优化](#low-latency-specific-optimizations)
- [推理服务结果](#serving-results)
- [AMD 低延迟内核](#amd-low-latency-kernels)
- [每层两次持久化启动](#two-persistent-launches-per-layer)
- [在单次启动内重叠各阶段](#overlapping-stages-inside-a-launch)
- [把 all-reduce 搬进内核](#bringing-the-all-reduce-into-the-kernel)
- [推理服务结果](#serving-results-1)
- [插件系统：设计与集成](#plugin-system-design-and-integration)
- [未来规划](#future-plans)
- [更广泛的模型支持](#broader-model-support)
- [CI 与性能验证](#ci-and-performance-validation)
- [演进中的共享插件接口](#evolving-shared-plugin-interfaces)

低延迟推理为针对特定模型、硬件与负载的优化提供了大量机会。这些优化往往需要大量的内核融合，并在不同实现之间重复代码，因而难以维护。为支持这种专门化，我们推出 **SGLang 低延迟模式**。它通过插件框架把专用内核引入 SGLang，并在 NVIDIA 与 AMD GPU 上都带来了显著的延迟下降。在四张 NVIDIA GB300 GPU 上的 AgentX 轨迹回放中，单并发会话下 P90 每用户 token 生成速度从 **671.2 提升至 928.4 tokens/s（1.38×）**。在四张 AMD MI355X GPU 上，四并发会话下该速度从 **331.6 提升至 516.0 tokens/s（1.56×）**。每项结果都是在相同硬件上将低延迟模式与 SGLang 基线进行对比。

![AgentX 在 NVIDIA GB300 与 AMD MI355X 上、1、4、8 并发会话下的性能表现。](/images/blog/sglang-vendor-kernel-runtime/figure-1.svg)

*AgentX · DeepSeek-V4.1-Flash 搭配 DSpark · NVIDIA GB300 与 AMD MI355X。*

**目录**

1. [面向低延迟推理的内核](#kernels-for-low-latency-inference)
   - [NVIDIA 低延迟内核](#nvidia-low-latency-kernels)
   - [AMD 低延迟内核](#amd-low-latency-kernels)
2. [插件系统：设计与集成](#plugin-system-design-and-integration)
3. [未来规划](#future-plans)

## 面向低延迟推理的内核

### NVIDIA 低延迟内核

在 NVIDIA GPU 上，我们通过重叠相互依赖的内核与通信来降低延迟，并针对小批量对注意力、MoE 与草稿采样进行专门化。这些内核位于 [sgl-nvidia-mega](https://github.com/sgl-project/sgl-nvidia-mega)，它在 NVIDIA GB300 GPU 上同时加速 DeepSeek-V4.1-Flash 搭配 DSpark 的目标验证与草稿执行。

#### 时间花在哪里

在单请求下，DSpark 每步验证六行 token，每个内核可用的工作量很小，而依赖关系与跨 GPU 通信又带来延迟。在预热后的 CUDA 图性能分析中，该插件把验证图从 1,205 个内核减少到 1,189 个，但把解码器层的延迟中位数从 96.8 µs 降至 68.4 µs。收益主要来自减少等待与重叠工作，其中注意力区域的降幅最大。下表在我们逐一讲解主要优化之前，先给出这些变化的分解。

| 单解码器层的各区域，单请求（中位数） | SGLang | 启用插件后 |
| --- | --- | --- |
| 注意力，从上一个 MoE 输出到输出投影 | 33.4 µs | 18.3 µs |
| 注意力输出投影与张量并行归约 | 10.9 µs | 9.4 µs |
| MoE，从路由到归约后的输出 | 44.4 µs | 36.5 µs |
| 整层，从一次路由步骤到下一次 | 96.8 µs | 68.4 µs |

*在 4 张 GPU 上、每组 780–800 个实例取中位数。各区域的中位数之和并不等于整层中位数。性能分析会影响计时；这些测量用于解释机制，而非报告线上推理服务性能。*

#### 低延迟专项优化

**1. 在其输入尚未就绪前就启动下一个内核。** 程序化依赖启动（PDL）允许一个内核在其前驱仍在运行时就开始执行。它可以在等待所需输入之前先准备屏障、设置张量内存并加载权重。SGLang 已经在使用 PDL。该插件把依赖释放点提前，让更多此类准备工作与正在进行的计算重叠。例如，MoE 归约在开始轮询对端结果的那一刻，就释放下一层的第一个投影。

注意力路径还使用针对小批量专门化的投影 GEMM，并在加载查询（query）的同时应用 RoPE，从而省掉一个独立内核。在依赖关系允许的地方，注意力会在等待查询之前就开始收集 KV 数据。在单请求下，插件还会在该步开始时，把相互独立的 Engram 查找与投影移到旁路流上。它们的全规约（all-reduce）仍留在主流上，以保持各 GPU 之间的通信顺序。

**2. 在 GEMM 尾声中直接发布投影输出。** 注意力输出投影之后，每张 GPU 都持有一个必须在各 GPU 之间归约的部分结果。SGLang 的标准路径使用两个内核：GEMM 写出其输出，然后一个融合内核读回它、发送给对端，并执行归约、mHC 更新与归一化。

该插件保留两个内核，但把发送动作移进 GEMM 的尾声（epilogue）。每个 CTA 在其他 tile 仍在计算时，就通过 NVLink 多播存储把自己完成的 tile 从寄存器直接发布到对端 GPU。消费方通过 PDL 启动，并等待已发布的结果再做归约。这让通信更早开始，也避免了为了发送而重新读取部分输出。消费方的计算保持不变。

![SGLang 与 NVIDIA 插件在 GB300 上运行 DeepSeek-V4.1-Flash 时的注意力输出交接](/images/blog/sglang-vendor-kernel-runtime/nvidia-output-handoff.svg)

*该插件把跨 GPU 发送移入 GEMM 尾声。两条路径都使用两个内核；方框大小不代表时长。*

**3. 在路由完成前就启动专家 GEMM。** 在低并发下，路由可能占据 MoE 路径相当大的一部分。在最多八行时，每个专家被选中的 token 都能放进一个八行 tile。该插件使用位图（bitmap）与 population count 来放置这些 tile，无需扫描或排序，同时保留 SGLang 的 top-k 选择。它提前启动第一个专家 GEMM，让准备工作与路由重叠，并跳过填充权重中的全零 tile。标准内核已经使用八行 tile；收益来自更简单的路由、更早的执行与更少的无效工作。在性能分析的运行中，MoE 窗口的中位数从 44.4 µs 降至 36.5 µs，而第二个 GEMM 与归约几乎不变。

![有无 NVIDIA 插件时、单请求下的实测 MoE 时间线](/images/blog/sglang-vendor-kernel-runtime/nvidia-moe-timeline.svg)

*来自同一块 GPU、同一层、同一次回放的一对匹配轨迹。GEMM1 的条形包含了它等待路由的时间，因此更早的开始可能产生更长的条形，同时缩短整体 MoE 窗口。*

**4. 把顺序式草稿采样保持在单个内核中。** DSpark 的马尔可夫头按顺序提出 token。该插件把全部五个提案合并为每张 GPU 一次内核启动，并在跨 GPU 协调 token 选择的同时把头部权重保存在寄存器中。这将性能分析得到的提案阶段耗时从 85.1 µs 降至 34.2 µs，且不改变 SGLang 的投机工作器或接受逻辑。

#### 推理服务结果

在 8K 输入 / 1K 输出的负载下，NVIDIA 插件在四张 GB300 GPU 上、1–8 并发请求时把每用户解码速度提升了 12–38%。两次运行使用相同的设置与 3.51 的模拟平均接受长度，仅切换插件开关。

![DeepSeek-V4.1-Flash 在四张 GB300 GPU 上、有无 NVIDIA 插件时，每用户解码速度随每 GPU 聚合输出吞吐的变化](/images/blog/sglang-vendor-kernel-runtime/nvidia-low-concurrency.svg)

*DeepSeek-V4.1-Flash 搭配 DSpark · 4 × GB300 · 8K 输入 / 1K 输出。*

### AMD 低延迟内核

在 AMD GPU 上，我们通过把一个解码器层的大部分计算与通信合并到少数几个持久化内核中来降低延迟。这些内核位于 [sgl-amd-mono](https://github.com/sgl-project/sgl-amd-mono)，它在 AMD Instinct MI355X 与 MI350X GPU 上同时加速 DeepSeek-V4.1-Flash 搭配 DSpark 的目标验证与草稿执行。

在低并发下，每个解码器层要运行数十个小内核和两次张量并行 all-reduce。三项成本占主导：

- **启动开销：** HIP 图消除了 CPU 的启动工作，但每个小内核在 GPU 上仍要花费 2–4 µs。
- **边界空闲：** 每个内核必须完成后下一个才能开始，因此在一个内核收尾、下一个内核爬升期间，计算单元处于空闲，权重加载也随之暂停。
- **通信停顿：** 每层要两次等待跨 GPU 的 all-reduce，期间没有任何计算在运行。

![批大小为 1 时一个 DeepSeek-V4.1 层的示意时间线。标准路径运行数十个小内核，每次启动边界都有空闲间隙，并有两次使计算停顿的 all-reduce。使用 AMD 插件后，该层以 K1、K2 两次 FlyDSL 启动运行，不依赖路由的权重提前加载，部分和也在计算继续的同时发往对端 GPU。](/images/blog/sglang-vendor-kernel-runtime/amd-mono-layer.svg)

*该插件把数十个小内核替换为两次持久化启动，提前加载权重，并把跨 GPU 求和与计算重叠。方框大小不代表时长。*

#### 每层两次持久化启动

持久化 FlyDSL 内核把每层的大部分合并为两次启动。**K1** 负责 mHC 更新、查询与 KV 投影以及 KV 缓存写入。**K2** 负责注意力、输出投影、剩余的 mHC 更新、MoE 以及两次 all-reduce。索引层（Index 层）在两者之间加入压缩、**K2i** 打分与 top-k。启动边界使 K1 的 KV 写入在整个 GPU 上对 K2 可见之后再被读取。

#### 在单次启动内重叠各阶段

每个阶段产生的值都会连同当前解码步的标签（tag）一起存储，因此下一阶段——无论在同一 GPU 还是另一块 GPU 上——只要标签匹配就能立即开始处理该值。无需单独的旗标，也无需步间重置。不依赖路由的权重在其输入到达之前就完成加载：K1 的投影权重在归一化完成前加载；在 K2 中，mHC 混合权重与共享专家的权重在它们要乘的数据到达前加载。路由专家的权重则在路由器选定专家后加载。

#### 把 all-reduce 搬进内核

每算出一个输出投影 tile，K2 就把它推送到每张 GPU 的内存，每张 GPU 按 rank 顺序对各分片求和，而此时其他工作组仍在产出 tile（见[推送与归约阶段](https://github.com/sgl-project/sgl-amd-mono/blob/e952b221aafc05ef5adb84d2caf942f7283c1f0b/sgl_amd_mono/deepseek_v41/gfx950/stages/seam.py)）。MoE 输出也以同样方式归约。每次跨 GPU 等待都设有低于 SGLang 看门狗超时的截止时间；一旦错过截止时间，该启动会在每张 GPU 上停止，而不是让服务器挂起。

AMD 实现与解码图兼容，并直接集成到 SGLang 的图运行器中。内核在初始化时编译，缓冲区也在初始化时准备好。随后 SGLang 为每个受支持的形状捕获专用执行路径，并通过现有的推理服务流程回放它。

#### 推理服务结果

在 AgentX 轨迹回放中，AMD 插件在四张 MI355X GPU 上、1、4、8 并发会话下把 P90 每用户 token 生成速度提升了 45–56%，如开头概览图所示。两次运行使用相同的 AgentX 配方，均采用 DSpark 投机解码与 TP4。

## 插件系统：设计与集成

专用内核可能需要大量代码。硬件、模型架构与并行配置的每种组合都可能需要自己的实现。不同的负载还会带来进一步的专门化。组合越多，需要评审、测试与维护的代码就越多。如果把每一种实现都纳入 SGLang，核心代码库将变得越来越难维护，并给评审者与维护者带来越来越重的工作负担。

![外部内核库向 SGLang 注册模型规格，由 SGLang 校验配置、构建插件并分派受支持的步骤。](/images/blog/sglang-vendor-kernel-runtime/plugin-architecture.svg)

*外部内核库通过注册、校验、构建与运行时分派接入 SGLang。图中展示的是共享设计；AMD 与 NVIDIA 的接口仍在演进中。*

插件系统通过模型规格（model specification）把这些外部库连接到 SGLang，规格中声明了实现的要求与支持配置。内核团队可以独立开发自己的实现，同时复用 SGLang 的调度与运行时资源。

该集成把启动准备与执行分离开来：

- **注册（Register）：** 插件为其支持的每种模型架构注册一个规格。该规格描述实现的要求，并提供构建它的入口。这让 SGLang 能够发现外部实现，同时把模型支持的细节留在拥有这些内核的库中。
- **守卫（Guard）：** 专用内核对硬件、精度、并行与服务特性做出假设。SGLang 在加载权重之前检查声明的要求，使不兼容的配置尽早失败。在插件构建之前，还会对已加载的模型运行额外检查。这些检查把「不支持的服务器配置」与「受支持的服务器遇到插件覆盖范围之外的步骤」区分开来。
- **构建（Build）：** 权重准备与执行资源在初始化期间设置好，供请求复用。该集成可容纳每种实现的需求：AMD 可以在权重转换之前保留 checkpoint 张量，而 NVIDIA 则获得一个绑定，借此在运行时状态可用时访问它们。SGLang 在确定 KV 缓存大小之前构建插件，以便把这些分配计入其中，然后在模型的前向路径中安装分派器。
- **运行时（Runtime）：** 专用执行与通用执行可以共存，因为插件可能只覆盖特定的步骤类型与 token 数量。安装好的分派器利用插件的支持条件来选择走插件的前向还是 SGLang 原有的前向。各张量并行 rank 必须就覆盖范围达成一致，以避免进入不兼容的集合通信。这种选择融入了 ModelRunner 现有的执行流程。在图捕获期间，选定的路径会按该形状记录下来；推理服务随后可以回放该图，而无需重复 Python 分派。

这一设计让内核团队能够交付聚焦的优化，而不必把每一种专门化实现都加进 SGLang 的核心代码库。它把集成工作集中在显式接口上，并允许每个库逐步扩大自己的覆盖范围。专用内核可以服务于它们所优化的场景，而 SGLang 的通用前向则处理受支持配置中其余的步骤。

## 未来规划

### 更广泛的模型支持

GLM-5.3、K3、MiniMax M3 及其他模型在 NVIDIA 与 AMD GPU 上的 Megakernel/Monokernel 开发正在进行中。我们计划在这些实现就绪后将它们集成到插件框架中。这些低延迟内核展现出进一步提升性能的可观潜力。

### CI 与性能验证

外部内核实现处于 SGLang 常规代码评审流程之外。因此在插件接口处建立强有力的 CI 覆盖，对于验证这些实现满足 SGLang 的正确性与运行时要求至关重要。我们计划测试兼容性检查、权重绑定、前向输出与状态更新，包括 KV 缓存写入。随着 SGLang 与外部库的演进，端到端测试还将覆盖图执行、回退行为与性能回归。

### 演进中的共享插件接口

尽管插件框架已经就位，它仍处于早期阶段。随着我们集成更多内核并从其生产使用中汲取经验，我们预期将通过长期迭代不断完善其接口与设计。
