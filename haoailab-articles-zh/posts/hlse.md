---
title: "HLSE：人类最后的推理服务引擎"
title_en: "HLSE: Humanity's Last Serving Engine"
date: 2026-12-21
source: https://haoailab.com/blogs/hlse/
crawled: 2026-12-24
translated: 2026-12-24
---

# HLSE：人类最后的推理服务引擎

> 原文：[HLSE: Humanity's Last Serving Engine](https://haoailab.com/blogs/hlse/) · Hao AI Lab @ UCSD

# HLSE：人类最后的推理服务引擎

2026 年 12 月 21 日 · 26 分钟 · Hao AI Lab

目录

- [引言](#引言)
- [HLSE 总览](#hlse-总览)
- [P1. 以显式所有权分离可变逻辑与长存状态](#p1-以显式所有权分离可变逻辑与长存状态)
- [P2：用经形式化验证的核心保护共享状态](#p2用经形式化验证的核心保护共享状态)
- [P3：先测试新代码，一旦出问题就隔离](#p3先测试新代码一旦出问题就隔离)
  - [整合起来：在生产时段演进 HLSE](#整合起来在生产时段演进-hlse)
- [HLSE 评测](#hlse-评测)
  - [1. 静态工作负载](#1-静态工作负载)
    - [[待定图表位] DeepSeek-V4.1-Flash AgentX Pareto 前沿对比最新 SGLang 与 vLLM](#)
  - [2. 在线调优](#2-在线调优)
  - [3. 生产环境中的自我优化闭环：模型优化自己的在线引擎](#3-生产环境中的自我优化闭环模型优化自己的在线引擎)
- [推理 RSI 的黎明](#推理-rsi-的黎明)
- [参考文献](#参考文献)
- [致谢](#致谢)
- [引用](#引用)

![GitHub: HLSE](https://img.shields.io/badge/GitHub-HLSE-181717?style=for-the-badge&logo=github&logoColor=white)

![X: @haoailab](https://img.shields.io/badge/Follow-@haoailab-000000?style=for-the-badge&logo=x&logoColor=white)

**TL;DR：** 我们构建了**人类最后的推理服务引擎（Humanity's Last Serving Engine，HLSE）**——一个智能体原生（agent-native）、可在生产时段递归自我改进的 LLM 推理引擎。HLSE 假设代码库的任何部分都可以在运行中被修改，允许智能体在真实生产流量下持续重写和热替换各类组件，而无需冷重启或中断服务。

借助 HLSE，我们展示了智能体集群在四个前沿开源模型上可以比 vLLM 和 SGLang 快 1.11 ~ 1.43x。在跨多种请求分布变化的在线流量下，智能体将 RL rollout 的完成时间（makespan）缩短了 53.6%，将代码补全的尾延迟降低了 5 倍以上。

更有意思的是，当我们让一个 DeepSeek-V4.1-Flash 智能体在为它自己提供 token 服务的 HLSE 引擎上重写自身时，HLSE 在约 1.5 小时内通过 28 次热更新获得 1.39 ~ 1.79x 的加速，全程没有丢弃请求，也没有重启服务器。

我们相信，HLSE 是迈向自我改进推理技术栈的一个良好开端。

[交互式图表：cover.html](https://haoailab.com/blogs/hlse/anim/cover-story/cover.html?v=3)

***封面图。** DeepSeek-V4.1-Flash 在 4× NVIDIA GB200 上用 90 分钟重写自己正在运行的 HLSE 推理服务引擎。该智能体在 `BS=1` 到 `BS=4+` 区间取得了 **1.39×–1.79×** 的接受解码吞吐加速。*

---

## 引言[#](#引言)

智能体已经成为演进 LLM 推理服务引擎的主要作者。如今，它们已在优化 GPU 内核与系统代码上展现出超越人类专家的能力[1][1] Agent-Assisted SGLang Development: An Initial ExplorationSGLang Team · LMSYS Blog · July 2026[Open source ↗](https://www.lmsys.org/blog/2026-07-02-agent-assisted-sglang-development)[2][2] Serving Reflection Beam on vLLM from Day 0Inferact, Reflection, and NVIDIA · vLLM Blog · October 2026[Open source ↗](https://vllm.ai/blog/2026-10-16-reflection-beam)[3][3] Hyper Optimizing Kimi K3 in vLLM: Moving Fast and ResponsiblyBenjamin Chislett · vLLM Blog · October 2026[Open source ↗](https://vllm.ai/blog/2026-10-16-kimi-k3-megakernel). 因此，支持一个由智能体持续驱动的优化闭环，正在成为推理服务引擎架构的一等需求。在这个闭环中，智能体不断以有希望的改动编辑代码库，针对特定工作负载进行评测与性能分析，并依据评测结果提交或回滚改动。要让这个闭环真正可行，尤其是在生产环境中，推理服务引擎必须高效且正确地运行每一次迭代。

但当今的推理服务引擎准备好迎接智能体原生的优化闭环了吗？实践中，有两个结构性问题横在面前：

- **迭代缓慢：**每次代码修改都要触发数分钟的冷重启，成为快速试错实验的瓶颈。
- **生产环境中灵活性与可靠性的权衡：**在线调优要么被限制在狭窄的预设旋钮里，要么在应用到运行中的引擎时并不可靠。

下面我们分别解释这两个问题。

首先，**每次代码修改都需要重启系统，这一开销是实验的巨大瓶颈。**

图 1 给出一个具体例子：一个智能体修改某个 GPU 内核，并通过检查一个固定请求的输出是否与基线 logits 一致来端到端地验证它。运行这项*真实测试*只需 5 秒。然而每一次这样的修改都迫使引擎冷重启数分钟（约 5 分钟），智能体才能看到结果。

独立的单元测试通常无法替代这种端到端检查。即使一个孤立的内核通过了单元测试，张量布局、量化尺度或与真实模型权重交互中的隐蔽 bug 往往只在端到端运行中才会暴露。总体而言，在完整引擎内部做端到端验证，是确认一个改动保持输出不变的唯一可靠方法。

一些现有机制，如权重缓存 IPC（[vLLM](https://docs.vllm.ai/en/latest/training/weight_updates/engines/ipc/)、[SGLang](https://www.lmsys.org/blog/2026-08-21-sglang-fast-recovery/)）或 [NVIDIA Dynamo GMS](https://developer.nvidia.com/blog/nvidia-dynamo-snapshot-fast-startup-for-inference-workloads-on-kubernetes/#optimization_#3_gpu_memory_service)，解决了权重加载开销（25%），但其余开销仍不可忽视。用 eager 模式关闭某些特性（自动调优 26%、CUDA graph 捕获 16%）可以加快重启时间，但牺牲了性能。

借助 NVIDIA Snapshot 和影子引擎可以在数秒内重启引擎，但通常要求代码被冻结。由于大多数短实验只需几秒就能完成，重启引擎的耗时明显更长，成为限制实验频率的瓶颈。

[交互式图表：overhead-callouts.html](https://haoailab.com/blogs/hlse/anim/overhead-callouts/overhead-callouts.html?case=nemotron-warm&v=6)

***图 1.** 在 Nemotron Super 120B（nvfp4）上使用 4× GB200 的一次实验时间线的开销分析。*

其次，**生产时段的代码修改要么作用范围太窄，要么应用到运行中的系统风险太高。**

支持生产时段性能调优的一个显而易见的方法，是把这类逻辑直接内建到推理引擎中。例如，若一个系统想通过观察流量变化来动态选择正确的 P/D 比例（如 Together 的 TKCC 与 Evolving Infra），开发者可以先在引擎中实现一条窄的调优逻辑，再让智能体或运维人员在观察在线流量的同时调整预设旋钮。

然而，若要把这种方式推广到整个技术栈——为每一个复杂策略（例如替换某个 GPU 内核、调度策略或 KV 缓存内存布局）都通过手工构建的 hook 暴露出来——其构建和维护成本都很高（即便有编码智能体帮忙）。此外，预构建的接口只能覆盖工程师事先预料到的优化，这限制了智能体在运行时能够改进的内容。

另一种可能，是支持在运行中的引擎内不受限制地修改代码，直接让智能体在运行时改动它。在技术上，vLLM 里可以用 Python 的动态执行（例如 Python 内置的 `exec` 或 monkey-patching）在不依赖预构建 hook 的情况下，向一个在线 worker 动态加载原生代码。这样一来，假设智能体观察流量后找到了某个 GPU 内核更好的实现，它就可以热替换代码并立即应用该优化。

然而，若没有适当防护就这样做，很容易让生产服务器崩溃，甚至更糟——引入无息的 bug，在无人察觉的情况下劣化生产流量。例如，一个触发非法 GPU 内存访问的错误内核补丁可能让 worker 崩溃；一个有 bug 的内核可能读错 KV 缓存条目，使引擎不断流出损坏的输出却不报任何错误。回滚这类坏改动同样困难：智能体需要找出受影响的条目（这本身可能已难以识别），并重新计算或恢复这些条目。这种回滚耗费的时间和资源可能比重启系统还多。RSInfer[8][8] RSInfer: Re-architecting LLM Serving Engines for Fast, Safe, and Accountable Self-ImprovementTianyuan Wu et al. · arXiv:2612.05815 · 2026[Open source ↗](https://arxiv.org/abs/2612.05815)等现有系统并不针对这种在线场景，因为服务真实流量意味着存在活跃的客户端连接、在途请求以及 worker 崩溃，无法简单地等待引擎空闲或等待重启。

[交互式图表：index.html](https://haoailab.com/blogs/hlse/draft/knobs-or-patching/index.html)

***图 2.** 生产环境中可靠性与灵活性的对比：预设调优旋钮（左）只能触达带有预构建 hook 的组件，而不受限制的在线补丁（右）可能让一个错误内核污染在线 KV 缓存条目——即使回滚代码后，这些条目仍会持续毒化解码输出。*

简而言之，现有系统无法把快速的全栈修改与不中断的在线服务结合起来。我们需要的是这样一个推理服务引擎：在数秒内应用代码修改，在坏改动影响在线输出之前捕获或隔离它，并在不丢弃活跃请求的前提下干净地回滚。

这促使我们设计了 HLSE。

[交互式图表：quadrant.html](https://haoailab.com/blogs/hlse/anim/quadrant/quadrant.html?v=3)

***图 3.** 智能体能改什么（预设旋钮 vs. 全栈）、在哪里测试（独立测试环境 vs. 真实生产流量）。悬停或点击任一系统可查看详情。*

## HLSE 总览[#](#hlse-总览)

我们意识到，所有限制都源自同一个根因：在状态与代码之间划出清晰边界很难，因此当今的引擎把这条边界留成了隐式的。1注 1对 vLLM 和 SGLang 而言，把所有东西都放在同一个 worker 进程、同一个 CUDA 上下文里对开发很方便，因为工程师发布新模型、新特性时无需追踪状态所有权或跨组件依赖。代价是，没有任何显式规则约束每份状态归谁所有、何时可以改变，因此替换代码要么迫使重启，要么就要冒着污染遗留状态的风险。

为了让这条边界显式化，HLSE 把推理服务引擎拆成三层：

- **持久状态（数据平面）：**必须在代码更新后存活的长生命周期状态，包括模型权重、已提交的 KV 缓存，以及活跃的客户端连接与请求记录。
- **经形式化验证的核心：**一小部分安全攸关的控制逻辑，负责强制维护服务不变式，包括请求生命周期状态转换、KV 缓存所有权、批次准入与分布式提交协调。
- **可替换插件（控制平面）：**由智能体自由重写的可变服务逻辑，包括调度器、请求处理器、模型执行器和 GPU 内核。

HLSE 分三步建立并守护这条边界：

- **以显式所有权分离可变逻辑与长存状态。**这让热替换迅速、崩溃回滚干净，且不会污染持久状态。
- **用一个小的经形式化验证的核心保护共享状态。**由于可替换代码仍可能引入逻辑 bug，核心强制执行插件无法违反的关键不变式。
- **对新代码做影子验证，并在真实流量下安全切换。**由于形式化验证无法覆盖每一个 GPU 内核或在线切换的时机，HLSE 先在隔离环境中测试候选改动，再在安全边界处逐步上线，让生产服务持续流转。

下面我们逐一展开这三个步骤，展示我们的架构如何演进。

## P1. 以显式所有权分离可变逻辑与长存状态[#](#p1-以显式所有权分离可变逻辑与长存状态)

首先，HLSE 把控制平面与数据平面分离，使可变代码不持有持久状态。模型权重、KV 缓存、活跃请求等持久状态可以在代码崩溃后存活，并被更新后的逻辑组件快速复用。2注 2事实上，HLSE 借鉴了操作系统社区的**[「微内核架构」](https://en.wikipedia.org/wiki/Microkernel)概念**。其原则是按照生命周期与对系统的关键程度来分离事物。

**控制平面。**控制平面包含调度器、请求处理器、模型执行器等逻辑。每个逻辑都位于一个独立的**插件**中——插件是一个可替换的组件，当智能体提出改动时可以被热替换。

当智能体修改调度器代码时，HLSE 会在下一个调度步安装更新后的插件。新策略随即生效，而活跃请求保留其进度，模型权重也留在 GPU 显存中。通常该策略在一秒内生效。3注 3如果改动涉及多个 rank，我们会应用类似[两阶段提交（2PC）](https://en.wikipedia.org/wiki/Two-phase_commit_protocol)的算法，确保不同 rank 之间的一致性。

**数据平面。**数据平面保存那些寿命必须比引擎 worker 更长的持久状态。在数据平面中，一个**主控守护进程**把客户端连接、活跃请求 token 等元数据保存在 CPU 内存中。若某个引擎崩溃，守护进程会利用持久的请求记录，在一台替代引擎上恢复该请求，并在同一条客户端连接上继续流出 token。在每个 GPU 节点上，一个**存储服务器**把模型权重和 KV 缓存保留在任何 worker GPU 上下文之外，这样 worker 可以被热替换或重启，而无需重新加载 GPU 显存。

存储服务器如何置身于任何 CUDA 上下文之外（CUDA VMM 与传输服务器）

**CUDA 上下文隔离。**在标准 CUDA 应用中，设备内存分配隶属于创建它的进程的 CUDA 上下文。一旦某个有缺陷的候选内核触发粘性 CUDA 错误（如非法内存访问或设备端 assert），该上下文就被永久污染；重启进程或在升级期间关闭 worker，都会毁掉其中的全部权重与 KV 缓存缓冲区。

CUDA 提供了**CUDA 虚拟内存管理（VMM）**，它把 GPU 内存变成文件描述符，可以被其他进程导出和映射，而不绑定到创建它的 CUDA 上下文。在 HLSE 中，存储服务器在不初始化任何 CUDA 上下文的情况下持有这些 VMM 句柄。当某个控制平面 worker 失败时，接替它的 worker 会向存储服务器请求这些文件描述符并直接重新挂接。

**传输与存储解耦。**在没有 CUDA 上下文的情况下持有 VMM 句柄让存储服务器保持健壮，但集群仍需要活跃的 CUDA 上下文来分配新的设备内存块、注册主机缓冲区，以及执行跨 GPU 或跨节点拷贝（经由 copy engine、NVLink、NIXL 或 Mooncake）。若把这个拷贝上下文直接放进存储服务器，会重新把它耦合到驱动停顿、传输 bug 或 RDMA 传输崩溃上——任何致命的拷贝故障都会终止节点守护进程，丢弃持有的句柄和打开的客户端连接。HLSE 的做法是把所有设备内存分配与数据传输委托给一个一次性的**传输服务器**子进程，它严格只运行在 copy engine 和网卡上。传输失败时只有该子进程重启，存储服务器与所有物理内存分配都完好无损。

[交互式图表：index.html](https://haoailab.com/blogs/hlse/draft/two-planes/index.html?v=2)

***图 4.** HLSE 的架构分离（P1）。持久状态位于数据平面（持有打开的 socket 与请求状态的主控守护进程，以及保留物理 GPU 内存句柄的存储服务器），而控制平面插件通过两阶段提交在一秒内完成替换，不触碰权重、KV 内存块或在线客户端流。*

**内存所有权与权限。**为确保有缺陷的 worker 永远不会就地覆写已提交的状态，HLSE 采用 Rust 的**所有权模型**来追踪每份状态，并在整个技术栈上强制执行严格的访问权限。在控制平面，每个引擎持有一个私有工作区，短生命周期的 GPU 内存（CUDA Graph、激活值、内核 scratch）与 worker 同生共死。在数据平面，权重与已提交的 KV 缓存保持只读，由存储服务器管理。

硬件强制的只读权重、双区 KV 缓存与保护页

*模型权重。*HLSE 把模型权重当作静态只读内存。当某个 worker 通过 CUDA VMM 把共享权重映射进自己的地址空间时，它会用 `cuMemSetAccess (CU_MEM_ACCESS_FLAGS_PROT_READ)` 把这些页的权限设为只读。由于 GPU MMU 直接实施保护（相当于 GPU 版的 POSIX `mprotect(..., PROT_READ)`），任何试图修改权重的错误内核都会立即在它自己的 CUDA 上下文里触发硬件故障（`CUDA_ERROR_ILLEGAL_ADDRESS`），而底层 HBM 对其他所有进程完好如初。

*KV 缓存。*KV 缓存在每次解码迭代中都会增减，但一个错误内核绝不能污染此前已计算好的 KV 块。在热路径上用 `cuMemSetAccess` 翻转页权限太慢，还会使已捕获的 CUDA graph 失效。

HLSE 通过在单一 GPU 虚拟地址空间内把 KV 缓存划分成*不可变区（immutable arena）*与*可变区（mutable arena）*，来同时满足这两个约束。新的 KV 条目写入私有的可变区，该区只保存下一个块边界之前的未提交尾部。一旦某个活跃块被填满（或对 recurrent/SSM 层到达检查点边界），HLSE 就通过**发布即拷贝（copy-on-publish）**将其提升：一个小型、受信任的拷贝内核把已完成的块复制进不可变区，并更新块表，使后续步骤从不可变区读取它。两个区之间是一页未映射的*保护页（guard page）*，因此任何不小心越过任一边界读写的内核都会触发硬件故障（`CUDA_ERROR_ILLEGAL_ADDRESS`），而不是无声地破坏输出。

这种分离让回滚快速而精确。如果新提升的内核在生成中途崩溃或劣化输出，不可变区中的每个块都由硬件保证干净：HLSE 丢弃该 worker 的可变区，并把块表重新指回不可变块。

[交互式图表：index.html](https://haoailab.com/blogs/hlse/draft/guard-page/index.html)

***图 5.** 硬件只读双区保护（P1）。活跃步骤只写入私有的 `kv_rw`，再按流序发布进硬件 `PROT_READ` 的 `kv_ro`。越界的 TMA 访问会撞上未映射的 `GuardPage`（`TRAP #700`），而不是无声地读到相邻 KV；对共享前缀块的非法写入则会被 `PROT_READ` 弹回。*

有了显式的内存所有权与生命周期，回滚变得干净，无需追查哪些 KV 条目被污染。假设一个新提升的 GPU 内核在生成中途崩溃：HLSE 只需杀掉该 worker 进程、丢弃其未提交的工作区，并把未完成的请求交给一个健康（或备用）的 worker。4注 4守护进程会维护一份预写日志（WAL），因此请求元数据与相关信息很容易恢复。

把状态与代码分离让热替换迅速、崩溃恢复干净，但这并不能阻止一个有 bug 的插件违反核心服务不变式。

## P2：用经形式化验证的核心保护共享状态[#](#p2用经形式化验证的核心保护共享状态)

由于 HLSE 允许智能体修改整个服务技术栈中的代码，它必须防止任意的插件改动破坏关键不变式、使系统状态变得不健全。

为此，HLSE 引入了一个经形式化验证的**核心**，把控制平面与数据平面中安全攸关的逻辑集中到一起，并从构造上强制执行这些不变式。核心负责请求生命周期状态转换、KV 缓存所有权、批次准入与分布式提交协调。5注 5其实现使用 Verus 验证局部状态不变式，使用 TLA+（以 TLAPS 检查）验证分布式协调协议。注意，智能体仍然可以修改核心——与插件一样，核心更新也通过热替换应用。不过修改核心的开销更高，因为在更新后的核心生效之前，需要重新运行完整的形式化验证。

例如，调度器插件可以提议接下来运行哪些请求，但不能直接派发或提交批次。核心会检查被提议的批次：确认这些请求在 token 预算之内，且每个还有未完成工作的请求仍留在其当前 worker 组上。检查通过后，核心授权该批次运行，并且只在所有相关 rank 完成、相应的请求状态转换被记录之后，才提交生成的 token。

## P3：先测试新代码，一旦出问题就隔离[#](#p3先测试新代码一旦出问题就隔离)

形式化验证无法覆盖服务技术栈中的全部逻辑。有些组件依赖语义与数值正确性，例如优化过的注意力和 matmul 内核。这一限制对 GPU 设备代码尤其重要，因为设备代码原生运行在加速器上，无法被限制在软件沙箱（如 WebAssembly）里。因此，一个错误内核可能污染 GPU 内存、令设备运行时崩溃，或者无声地产出错误结果。

**影子验证器。**HLSE 引入了**影子验证器**：一个在候选改动进入生产之前、于隔离环境下对其进行检验的进程。影子验证器在拥有专用可写内存的隔离进程中运行每个候选，监视其运行时故障（如非法内存访问或挂起），并把它的输出与生产参考实现比对。

例如，一个有缺陷的 GPU 内核可能读错 KV 缓存条目，却依然正常结束而不报错。当这样的内核进入影子验证器时，HLSE 会把镜像的真实流量重放到它上面，并将其输出与生产参考比对。若候选在多次迭代中不报错、输出在数值容差内一致，它就通过隔离检疫，被提升去服务真实流量。

[交互式图表：index.html](https://haoailab.com/blogs/hlse/draft/shadow-validator/index.html)

***图 6.** 影子验证器的隔离边界（P3）。镜像的真实流量在只读 VMM 权重与 KV、加上私有可写 scratch 内存上评估一个新的内核候选。(a) 新版本的输出 logit 偏差过大，被影子验证器拒绝；(b) 另一个内核保持在误差限内且性能更好，因此被提升。*

通过形式化验证与影子验证，HLSE 把关键控制逻辑的可证明保证，与阻止错误内核拖垮系统的经验性检查结合了起来。

**安全边界切换与渐进上线。**即便通过了形式化验证与影子验证，一个已提升的改动在未见过的真实流量下仍可能表现异常，而在请求在途时骤然切换也可能扰乱生产服务。

干净的状态/代码边界让 HLSE 能在安全边界处应用每个改动，或渐进上线而不损害服务质量。HLSE 不会一次性切换全部流量，而是把一小部分请求发给新版本，其余仍由旧版本服务；集群级策略（如 P/D 比例）则逐步迁移，让活跃请求持续流动。一旦延迟攀升或出现错误，HLSE 立即回退到旧版本。此外，HLSE 常备一个待命 worker，崩溃的引擎可以就地替换，无需承担冷初始化开销。

[交互式图表：index.html](https://haoailab.com/blogs/hlse/draft/failure-recovery/index.html)

***图 7.** HLSE 节点上的回滚单元与嵌套故障边界（环 1–5）。点击或悬停任一环可查看其波及范围与恢复路径；环 4 演示了 Worker A 崩溃后，待命的 Worker B 以零拷贝方式挂接未受影响的 `kv_ro` 前缀，并在相同的客户端连接上只重放主机内存 `Wal` 中那段短的未提交尾部。*

### 整合起来：在生产时段演进 HLSE[#](#整合起来在生产时段演进-hlse)

这三步结合在一起，使 HLSE 能在不重启服务器、不丢弃活跃请求的前提下，对控制逻辑、GPU 内核与集群拓扑实施在线更新：

***表 1.** HLSE 的三大支柱如何协同，让生产服务在控制逻辑、内核与拓扑的在线更新下持续运转。*

[交互式图表：index.html](https://haoailab.com/blogs/hlse/draft/expert-reshard/index.html)

***图 8.** 在 4 块 GPU 上对 DeepSeek-V4.1-Flash 演示在线并行度重分片与 EPLB。*

## HLSE 评测[#](#hlse-评测)

我们在静态工作负载与真实流量两类场景下评测 HLSE，以展示智能体有足够的灵活性去修改代码、让推理引擎变得更好。

### 1. 静态工作负载[#](#1-静态工作负载)

**设置。**我们启动了一个智能体集群，从零开始优化四个开源模型（Qwen3.6-35B-A3B、DeepSeek-V4.1-Flash、Qwen3.8-Flash-Next、Amazon Ergo），并直接面向单个在线 HLSE 服务器迭代它们的服务性能。

**结果。**在全部四个模型的所有实测并发点上，HLSE 以 1.11× 到 1.43× 的优势取胜，构成吞吐–交互性 Pareto 前沿。收益主要来自：(1) 削减 GPU 内核启动与布局开销；(2) 用 PDL 重叠内核并移除集合通信屏障；(3) 让内核派发匹配真实流量；(4) 叠加底层内存与指令层面的清理。

[交互式图表：pareto.html](https://haoailab.com/blogs/hlse/anim/pareto/pareto.html?v=2)

***图 9.** 四个前沿开源模型在 GB200 上的解码 Pareto 前沿（c1 到 c64 的每用户 tok/s 对每 GPU tok/s，SM 时钟锁定 1,800 MHz，128K 缓存前缀 + 4K 后缀 → 8K 贪心解码）。HLSE 在全部 20/20 个实测并发点上胜过 vLLM 0.34.0 与 SGLang。我们在 NVIDIA GB200 GPU 上、以固定协议对比 HLSE 与 vLLM/SGLang：SM 时钟锁定 1,800 MHz，128K token 提示（124K 缓存前缀 + 4K 独有后缀），8K 贪心输出 token，固定接受长度（对齐 DeepInfer 的 1 个 bonus + 3 个 proposal × 0.75 = 3.25；对 Amazon Ergo 为 3.0），并发度 {1, 8, 16, 32, 64}。*

| 模型与配置 | 基线 | c1 tok/s/user | 中等并发 tok/s/GPU | c64 tok/s/GPU | c1–c64 加速比 |
|---|---|---|---|---|---|
| Qwen3.6-35B-A3B BF16 · TP4 · 3 MTP drafts · τ=3.25 | vLLM 0.34.0 | 1,190.9 (1.43×) vs. 832.4 | 3,078.4 (1.13×) c32 vs. 2,714.4 | 4,134.1 (1.17×) vs. 3,531.9 | 1.13×–1.43× |
| DeepSeek-V4.1-Flash TP4 · 3 DSpark drafts · τ=3.25 | vLLM 0.34.0 | 819.2 (1.34×) vs. 612.2 | 2,452.1 (1.15×) c32 vs. 2,130.8 | 3,506.8 (1.11×) vs. 3,161.5 | 1.11×–1.40× |
| Qwen3.8-Flash-Next NVFP4 · TP8 (2 trays) · 3 MTP drafts · τ=3.25 | vLLM 0.34.0 | 627.7 (1.38×) vs. 456.3 | 1,320.1 (1.25×) c32 vs. 1,059.5 | 1,914.8 (1.12×) vs. 1,715.8 | 1.11×–1.38× |
| Amazon Ergo MXFP4 · TEP8 (2 trays) · 7 DSpark drafts · τ=3.0 | SGLang | 329.6 (1.27×) vs. 259.0 | 363.2 (1.18×) c16 vs. 306.7 | 765.8 (1.14×) vs. 669.1 | 1.14×–1.27× |

表 2。

### 2. 在线调优[#](#2-在线调优)

我们在两种场景下测试在线调优：其一，HLSE 能否在不干扰活跃流量的情况下重塑在线集群的拓扑与 P/D 比例；其二，当生产工作负载发生变化时，智能体能否自主地调整引擎。

**在线集群重分片与 P/D 配置切换。**由于权重与已提交的 KV 缓存常驻存储服务器，HLSE 可以在线改变并行布局与副本角色，无需排空或重启 worker。我们跨 8 台 GB200 主机服务 Qwen3.6-35B-A3B（BF16），在 64 个并发解码请求下，于约 20 分钟内连续执行了 24 次在线更新。这些在线更新包括热替换内核、在不同并行设置间重塑并行度，以及翻转 P/D 比例（如 1P3D → 2P2D → 3P1D）。

所有在线更新均顺利完成，没有客户端错误，也没有错误 token 输出。如图 10 所示，解码吞吐的过渡也很平滑，没有突刺或颠簸。P/D 角色翻转在不到一秒内完成，对输出 token 吞吐影响极小——最坏情况下，整个 24 次更新序列中的停顿约 800 ms（实测 757.5 ms），P99 实测为 29.5 ms。

[交互式图表：live-tuning.html](https://haoailab.com/blogs/hlse/anim/live-tuning/live-tuning.html?view=updates&v=2)

***图 10.** 在 8× NVIDIA GB200 上以 64 个并发解码请求服务 Qwen3.6-35B-A3B（BF16）时，22.5 分钟内的在线更新，涵盖内核热替换、并行度重分片（TP8、TEP8、2×TP4、4×TP2、DP8）与 P/D 比例翻转（1P3D、2P2D、3P1D）。全部 24 次在线更新过渡均以 0 客户端错误和 757.5 ms 的最坏停顿完成。*

**工作负载漂移下的自主在线调优。**接下来，我们让一个智能体在一个 4× 4-GB200 集群上对 `Qwen3.6-35B-A3B`（BF16）做在线调优，同时流量在三种工作负载之间切换——没有任何单一静态配置能同时很好地服务它们：

- **W1：**同步 RL rollout
- **W2：**多模态桌面 GUI 智能体
- **W3：**带重度后台 RAG 的交互式 IDE 代码补全

为模拟生产流量，我们按固定间隔切换工作负载。选择这些负载，就是为了保证没有任何单一静态配置能同时最优地服务它们。

**结果。**在三种工作负载上，智能体把 RL rollout 波次的完成时间缩短了 53.6%（W1），把 GUI 智能体吞吐提升 15.0%、P95 TTFT 加快 38%（W2），并让交互式 IDE 前台 SLA 的尾延迟降低超过 5 倍（W3）。在 77.7 万次服务请求中，它交付了 13 次被接受的在线更新（外加安全回滚），没有失败请求，也没有输出停顿（表 3）。

- *W1（RL rollout）：*HLSE 的 RL rollout 波次快了 2 倍以上。智能体观察到掉队者尾部在拖延同步波次，于是开启多 token 预测（尝试更深的 drafting 并干净回滚），并打包稠密的小批次解码 graph，把波次完成时间砍掉一半以上。
- *W2（GUI 智能体）：*HLSE 实现了 15% 的吞吐提升和 38% 的 P95 TTFT 加快。智能体发现截图 prefill 在拖延活跃解码，于是回滚了一条死胡同式的拷贝预算调整，并从零编写了一个带节奏控制准入（paced-admission）的自定义调度器，在线调整其突发节奏，直到吞吐和首 token 延迟双双跳升。
- *W3（IDE + 后台 RAG）：*HLSE 将前台 SLA 提高 24 倍，尾延迟降低超过 5 倍。看到交互式 IDE 补全被重度后台 RAG 压垮，智能体热插入了自带的 SLA 与停滞探针，编写了带后台抢占的优先级调度器，收紧 prefill 上限，并丢弃不必要的后台检查点。这使 P95 TTFT 干净地降到目标以下，交互尾延迟削减超过 5 倍，且没有丢弃任何请求。

***表 3.** 在 16 块 NVIDIA GB200 GPU 上用 HLSE 服务 Qwen3.6-35B-A3B（BF16）的自主在线调优结果。每项指标在 60 秒稳态窗口上测量（W1：完整波次）。在线更新计数只含被接受的非回滚更新；失败请求覆盖整个运行；无输出的 1 秒区间针对调优阶段统计。*

[交互式图表：index.html](https://haoailab.com/blogs/hlse/anim/workloads/index.html?v=2)

***图 11.** 一个运行中的 HLSE 引擎在 16× GB200 上跨三种工作负载的自主在线调优（777,056 个请求，0 失败）。*

### 3. 生产环境中的自我优化闭环：模型优化自己的在线引擎[#](#3-生产环境中的自我优化闭环模型优化自己的在线引擎)

为了展示在线优化能力，我们给出一个用例：**一个模型优化运行着它自身 token 生成的推理服务引擎。**它发现的每一项内核加速都会被立即热替换进 HLSE，加速它自己的下一次 token 生成，而无需重启服务器或依赖外部模型。

**设置。**我们在 4× NVIDIA GB200 GPU 上部署 HLSE 服务 DeepSeek-V4.1-Flash（TP4、思考模式、1M 上下文、启用原生 K=5 DSpark 投机解码），并把一个多智能体编码集群指向该服务器，作为它唯一的在线 token API。在 90 分钟的在线窗口内，集群持续对自身的 CUDA 内核与执行图做性能分析、重写和热更新。

**结果。**在 90 分钟的优化窗口内，集群在不同并发区段上将解码吞吐提升了 1.39×–1.79×。

智能体集群共提出 46 项代码改动，其中 28 项以在线热更新的形式落进引擎，大约每 3.2 分钟一次。在此过程中，HLSE 的热重载接受了每一项通过验证的改动，并让服务器免于重启。没有任何请求被丢弃。HLSE 的影子验证器在切换前拦截并阻止了 18 个错误候选，捕获了数值 logit 漂移（最大达 0.685 nats）、沙箱内 GPU 故障与无效 graph 捕获，既没有让真实流量暴露于风险，也没有污染已提交的 KV 缓存。

**Trace 分析。**检视这 28 次被提升的更新，可以看到 Blackwell SM100 系统工程的三个阶段：

- **消除波尾、MoE 回退与启动串行化。**模型注意到多请求批次正从快速融合路径滑落到六个独立内核，使 GPU 核心在启动间隙闲置。它提高了批次切换阈值，把工作在 GPU 上均匀铺开，并让首尾相接的内核相互重叠。高批次吞吐跳升 24.6%，单请求速度跳升 29.5%。
- **替换发生寄存器溢出的 Triton 注意力内核并移除 AllReduce 暂存。**性能分析随后显示，Triton 的 draft-attention 内核用尽了快速寄存器、正向外溢到慢速内存。模型从零写了一个零溢出的原生 Blackwell CUDA 内核，带来最大的单次跳升（BS=4+ 上 +26.9%）。它还削减了 GPU 同步结果时的冗余内存拷贝。
- **预重排 FP8 尺度并扩展到 330K 上下文。**最后，它移除了多余的数据重排 pass，并为长提示加了一个轻量索引，使注意力在超过 300K token 后读取的内存减少 8 倍。即便上下文变长，速度仍保持在 1.79×（BS=4+）与 1.39×（BS=1）。

[交互式图表：index.html](https://haoailab.com/blogs/hlse/anim/cover-climb/index.html?v=8&dev=0&static=1)

***图 12a.** DeepSeek-V4.1-Flash 在 4× NVIDIA GB200 上用 90 分钟优化自己正在运行的 HLSE 推理服务引擎（`TP4`、`1M` 上下文、原生 `K=5` DSpark）。每一步都是 28 次被接受的在线更新之一，零重启；叉号标出切换前被拒绝的 18 个错误候选。`BS=4+` 的总解码吞吐从 1,037 爬升到 1,855 tok/s（1.79×），`BS=1`–`3` 上升 1.39×–1.53×。悬停或点击任一步可查看其改动。*

[交互式图表：index.html](https://haoailab.com/blogs/hlse/anim/gpu-gains/index.html?v=1)

***图 12b.** DeepSeek-V4.1-Flash 在 90 分钟在线闭环中完成的六项硬件优化，同一时钟下展示前后对比。*

## 推理 RSI 的黎明[#](#推理-rsi-的黎明)

沿着「苦涩的教训」[9][9] The Bitter LessonRich Sutton · Essay · March 2019[Open source ↗](https://www.cs.utexas.edu/~eunsol/courses/data/bitter_lesson.pdf)的思路，我们预计今天由人类实现的逻辑与结构，大部分将被更强的智能体取代。推理优化的未来，将由这样的推理引擎架构塑造：它允许智能体在真实流量下自由重写、正确验证并部署技术栈的任何部分，而不会危及持久状态或服务连续性。

我们认为 HLSE 是我们朝这一架构迈出的一步。我们希望 HLSE 能影响 vLLM、SGLang 等 LLM 推理服务引擎的未来设计，也正与这些社区合作，探索 HLSE 如何融入主流生产技术栈。

## 参考文献[#](#参考文献)

[1] SGLang Team. *Agent-Assisted SGLang Development: An Initial Exploration.* LMSYS Blog, July 2026. [https://www.lmsys.org/blog/2026-07-02-agent-assisted-sglang-development](https://www.lmsys.org/blog/2026-07-02-agent-assisted-sglang-development)

[2] Inferact, Reflection, and NVIDIA. *Serving Reflection Beam on vLLM from Day 0.* vLLM Blog, October 2026. [https://vllm.ai/blog/2026-10-16-reflection-beam](https://vllm.ai/blog/2026-10-16-reflection-beam)

[3] Benjamin Chislett. *Hyper Optimizing Kimi K3 in vLLM: Moving Fast and Responsibly.* vLLM Blog, October 2026. [https://vllm.ai/blog/2026-10-16-kimi-k3-megakernel](https://vllm.ai/blog/2026-10-16-kimi-k3-megakernel)

[4] Zhen Xu, Jingyu Liu, Zongze Li, Tahseen Rabbani, and Ce Zhang. *SEIS: Self-Evolving Inference Systems.* arXiv:2610.04646, 2026. [https://arxiv.org/abs/2610.04646](https://arxiv.org/abs/2610.04646)

[5] Jesse Cai, Huimin Zeng, Yuxuan Lu, Dakuo Wang, and Kai-Wei Chang. *InferenceForge: Agents Optimizing Agentic Serving.* Agent Economics, November 2026. [https://agenteconomics.org/posts/inference-forge](https://agenteconomics.org/posts/inference-forge)

[6] Youhe Jiang et al. *Autopoiesis: A Self-Evolving System Paradigm for LLM Serving Under Runtime Dynamics.* arXiv:2604.07144, 2026. [https://arxiv.org/abs/2604.07144](https://arxiv.org/abs/2604.07144)

[7] Luping Wang et al. *Herschel: Continuous Optimization of Production LLM Inference through On-Demand Profiling.* arXiv:2609.40247, 2026. [https://arxiv.org/abs/2609.40247](https://arxiv.org/abs/2609.40247)

[8] Tianyuan Wu et al. *RSInfer: Re-architecting LLM Serving Engines for Fast, Safe, and Accountable Self-Improvement.* arXiv:2612.05815, 2026. [https://arxiv.org/abs/2612.05815](https://arxiv.org/abs/2612.05815)

[9] Rich Sutton. *The Bitter Lesson.* [https://www.cs.utexas.edu/~eunsol/courses/data/bitter_lesson.pdf](https://www.cs.utexas.edu/~eunsol/courses/data/bitter_lesson.pdf)

## 致谢[#](#致谢)

我们特别感谢 [vLLM 项目](https://vllm.ai/)、[NVIDIA](https://www.nvidia.com/en-us/)和 [MBZUAI](https://mbzuai.ac.ae/) 持续的赞助与支持。

## 引用[#](#引用)

```
@misc{hlse2026blog,
  title        = {{HLSE}: Humanity's Last Serving Engine},
  author       = {{Hao AI Lab}},
  year         = {2026},
  month        = dec,
  howpublished = {Hao AI Lab Blog},
  url          = {https://haoailab.com/blogs/hlse/}
}

@software{hlse2026code,
  title        = {{HLSE}: Humanity's Last Serving Engine},
  author       = {{Hao AI Lab}},
  year         = {2026},
  month        = dec,
  url          = {https://github.com/hao-ai-lab/hlse}
}
```
