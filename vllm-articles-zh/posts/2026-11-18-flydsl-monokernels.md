---
title: "让智能体保持快速：在 vLLM 中用 FlyDSL mono 内核实现高交互性解码"
title_en: "Keeping Agents Fast: High-Interactivity Decode with FlyDSL MonoKernels in vLLM"
date: 2026-11-18
source: https://vllm.ai/blog/2026-11-18-flydsl-monokernels
crawled: 2026-12-22
translated: 2026-12-22
---

# 让智能体保持快速：在 vLLM 中用 FlyDSL mono 内核实现高交互性解码

> 原文：[Keeping Agents Fast: High-Interactivity Decode with FlyDSL MonoKernels in vLLM](https://vllm.ai/blog/2026-11-18-flydsl-monokernels) · vLLM 博客

作者：Felix Li、Lingpeng Jin、Hattie Wu、Carlus Huang、Fangzhou Ai、Zaidy Ali、Amanzhol Salykov、Hyukjoon Lee、Ziming Huang、Jun Chen、Yifeng Huang、Bin Ding、Xiaobing Zhang、Yi Gan、Vinayak Gokhale、Hongxia Yang、Doug Lehr、Richard Li、Andy Luo、Peng Sun 和 Emad Barsoum

[#performance](https://vllm.ai/blog/tags/performance)[#hardware](https://vllm.ai/blog/tags/hardware)

## 引言

交互式 LLM 应用的表现取决于解码延迟的高低。编程智能体必须先完整生成当前动作才能调用下一个工具，因此解码处在任务的关键路径上。在低并发下服务这类负载，要把单用户响应速度置于总吞吐之上。

一个解码步会执行一串 GPU 内核，完成投影、注意力、专家计算等操作。在小 batch 尺寸下，其中许多内核只做很少的工作，却仍要各自承担 GPU 侧的调度、启动和收尾开销。有依赖关系的内核必须等输入就绪才能继续，因此整内核边界也限制了重叠。这些开销在长链条上反复出现，可占解码延迟的相当一部分，而少量的并行工作又让 GPU 算力闲置。HIP graph 降低了 CPU 启动开销，却消除不了这些 GPU 侧开销。图 1 展示了反复出现的各阶段；宽度与间隔只是示意，不是实测时长或开销分解。

[![GPU 侧的内核 A、B、C 链条，每个内核都包含启动（Start）、工作（Work）和收尾（Drain）阶段。](https://vllm.ai/blog-assets/figures/2026-11-18-flydsl-monokernels/kernel-overhead.svg)

GPU 侧的内核 A、B、C 链条，每个内核都包含启动（Start）、工作（Work）和收尾（Drain）阶段。](https://vllm.ai/assets/figures/2026-11-18-flydsl-monokernels/kernel-overhead.svg "Open full-size figure")

图 1. 短内核周围反复出现的启动与收尾。

本文探讨用 [FlyDSL](https://github.com/ROCm/FlyDSL) 编写的 **mono 内核（MonoKernel）**如何在 AMD Instinct GPU 上降低 vLLM 交互式 LLM 服务的解码延迟。我们先解释这一方法及其与 vLLM 的集成，再考察性能与精度。

## mono 内核如何降低解码延迟

**mono 内核（MonoKernel）**把多个相互依赖的算子阶段合并进一次 GPU 内核启动，采用显式设计的调度，而不是在每个算子边界各启动一次。这里 *mono* 指的是单一内核执行边界，不是把整个模型塞进一个内核。一个模型的 mono 解码路径可以包含多个 mono 内核，一个解码器层也不必恰好对应一次启动。

目标不只是让单个算子更快，而是缩短算子之间的等待。受 [TileRT](https://github.com/tile-ai/TileRT) 启发，本文讨论的实现采用**持久启动（persistent launch）**：一个固定的 GPU 线程块网格连续处理多个阶段。线程块（thread block）是一组一同执行的 GPU 线程；一旦所需依赖得到满足，它就可以继续做后续的工作。

图 2 中的两条路径都可以在 HIP graph 下重放。区别在于：一边是多个相互独立的内核，另一边是一次启动之内由作者设计的持久调度。一些整内核边界变成了计算各部分之间更细粒度的交接。

[![概念性执行对比：分开的、由 graph 重放的内核 vs 带权重预取和数据就绪交接的持久调度。](https://vllm.ai/blog-assets/figures/2026-11-18-flydsl-monokernels/decode-schedule.svg)

概念性执行对比：分开的、由 graph 重放的内核 vs 带权重预取和数据就绪交接的持久调度。](https://vllm.ai/assets/figures/2026-11-18-flydsl-monokernels/decode-schedule.svg "Open full-size figure")

图 2. 缩短一个解码层内部的等待。仅为示意：块的宽度与间距不是实测时长，也不是加速比估计。内核边界并不代表每个算子都有一次新的 CPU 启动。

- **跨阶段复用线程块。**一个线程块完成当前工作后，无需单独的内核启动就可以接手下一阶段已就绪的工作。这减少了 GPU 内核反复的启动与收尾。
- **在前段计算的同时读取后面的权重。**例如输出投影或专家 up/gate 权重可以在较早的计算期间预取。只要调度和资源允许，这就能让一部分 HBM 流量与有用工作重叠，而不是全部暴露在关键路径上。它并不消除权重读取，也不保证所有内存延迟都被隐藏。
- **按消费方所需的粒度交接数据。***tile* 是张量的一部分。**带标记的信箱（tagged mailbox）**保存一个中间结果和一个指示就绪的标记。一旦所需数据就绪，下游阶段或对等 GPU 上的归约即可继续，而不必等待生产阶段中无关的工作。消费方仍要等自己计算所需的全部输入。

### 选择因模型而异的内核边界

一个关键的设计挑战是决定 **mono 内核从哪里开始、到哪里结束**：哪些操作共用一次启动，哪些留在单独的内核里。融合更多阶段并不必然更好。边界必须契合模型的数据依赖、通信模式和 GPU 资源限制。因此 mono 内核的边界是因模型而异的，而不是普适的“一层一内核”模板。

例如，最初的 DeepSeek-V4.1-Flash 实现（[#60397](https://github.com/vllm-project/vllm/pull/60397)）把标准解码器层路径划分为 K1 和 K2。图 3 展示的是每个边界内的操作，而非它们的执行时序。

[![DeepSeek-V4.1-Flash 示例：K1 包含注意力前段；K2 包含注意力后段、一次 TP all-reduce、MoE 和第二次 TP all-reduce。](https://vllm.ai/blog-assets/figures/2026-11-18-flydsl-monokernels/deepseek-boundaries.svg)

DeepSeek-V4.1-Flash 示例：K1 包含注意力前段；K2 包含注意力后段、一次 TP all-reduce、MoE 和第二次 TP all-reduce。](https://vllm.ai/assets/figures/2026-11-18-flydsl-monokernels/deepseek-boundaries.svg "Open full-size figure")

图 3. DeepSeek-V4.1-Flash 示例中的两个启动边界。两个张量并行（TP）all-reduce 都在 K2 内。这是一个因模型而异的划分，不是普适的双内核配方；箭头表示逻辑顺序，不是实测调度。

K1 准备注意力输入并更新 KV 缓存。K2 完成注意力并继续做完前馈部分，两个 TP all-reduce 都在内核内使用对称的对等内存。这些归约按 rank 顺序以 fp32 求和，再转换成 bf16，并与周围的工作重叠。把它们放进 K2 并不意味着通信或跨 rank 同步消失了。

本示例的算子级映射

| 启动 | 阶段 |
| --- | --- |
| **K1** | 注意力前的 mHC（超连接）混合 → 注意力前段：`wqkv`、q/kv 归一化、KV 缓存插入、`wq_b` |
| **K2** | 注意力后段（split attention、combine、`wo_a`、`wo_b`）→ TP all-reduce → FFN 前的 mHC 混合 → MoE（路由器、top-6、共享专家、MXFP4 专家）→ TP all-reduce |

**更窄的边界：MiniMax-M3。**最初的实现（[#62712](https://github.com/vllm-project/vllm/pull/62712)）只融合 FFN 部分（含其前后的通信），注意力仍走原生（stock）路径。与 DeepSeek 示例相比，它只选取该层的一部分做 mono 执行。这些示例说明的是不同的边界选择，不存在一套原样照搬到每个模型都成立的固定配方。

## 为什么 FlyDSL 契合这种执行模型

边界和调度由内核作者设计，并不会因为选了一门语言就自动生成。[FlyDSL](https://github.com/ROCm/FlyDSL) 是 AMD 面向高性能 ROCm 内核的 Python DSL 与 MLIR 编译器，提供了表达并编译这一设计所需的控制手段。**作者设计，FlyDSL 编译，vLLM 选择并集成执行路径。**图 4 展示了图 2 中两个线程块之间的交接，以及每一步背后的 FlyDSL 原语。

[![线程块 i 为 token t 计算阶段 A，把 q 存入 HBM，然后置起标志 t。线程块 j 提前加载它的阶段 B 权重，轮询标志 t，标志置起后立即计算阶段 B。](https://vllm.ai/blog-assets/figures/2026-11-18-flydsl-monokernels/flydsl-handoff.svg)

线程块 i 为 token t 计算阶段 A，把 q 存入 HBM，然后置起标志 t。线程块 j 提前加载它的阶段 B 权重，轮询标志 t，标志置起后立即计算阶段 B。](https://vllm.ai/assets/figures/2026-11-18-flydsl-monokernels/flydsl-handoff.svg "Open full-size figure")

图 4. 一次 mono 内核启动内部两个线程块之间的交接，以及每一步对应的 FlyDSL 原语。

线程块 i 存储结果，等到写入真正落地（`s_waitcnt` 加屏障），再通过一次信箱写入为每个 token 置起一个标志。线程块 j 更早发出了阶段 B 的权重加载，因此权重在它轮询所需标志期间到达；标志一置起它就开始阶段 B，中间没有内核边界。FlyDSL 按写下的顺序编译，它不会自行融合或重排阶段。vLLM 中的 [DeepSeek-V4.1-Flash 注意力前段](https://github.com/vllm-project/vllm/blob/7691ff6e5b70930b80d09ec14fed84d1a2ea612f/vllm/models/deepseek_v41/amd/mono/attention/front.py)遵循这一模式。模型、GPU 架构和支持的步宽仍然决定哪些变体可以运行。下一节解释 vLLM 如何在不替换服务引擎其余部分的前提下集成它们。

实现细节：布局、编译与支持的配置

**控制数据搬运与同步。**要让阶段重叠，实现必须决定工作如何划分到块、wave 和线程、加载何时发出、结果何时可用。FlyDSL 让作者在需要之处把这些选择一直表达到具体的缓冲区和矩阵指令。收益来自由此得到的调度，而不是 Python 语法本身。

**为每个阶段匹配布局与低精度计算。**投影、注意力和专家并不都使用同一数据布局。FlyDSL 让作者选择每个阶段如何划分和访问它的张量，并把低精度计算映射到 GPU 的矩阵指令。在 MI355X 上，mono 实现可以就地读取 vLLM 已加载的权重（包括 AITER 的重排 MXFP4 专家布局），而不必保留第二份拷贝。这些控制也支持移植，但不会让移植自动化：CDNA3 需要适合其更小共享内存（LDS）的 tile 尺寸，以及与 CDNA4 不同的矩阵指令路径。

**针对支持的配置做特化与编译。**用 `@flyc.kernel` 和 `@flyc.jit` 写的内核在首次使用时编译并缓存。实现针对其模型、TP 规模和支持的步宽做了特化——步宽指一个前向步处理的 token 行数，包括投机位置和 graph 填充。vLLM 在预热期间构建所需的宽度变体，并在 HIP graph 下重放。这是有针对性的特化，并不保证一个调度能服务任意模型或 batch 尺寸。

内核源码仍放在该模型的 vLLM 目录下，`flydsl` wheel 是它新增的运行时依赖。确定性编译也便于评审时比较 ISA 和资源占用。

## vLLM 中的特化解码

在 vLLM 看来，一条 mono 内核路径是一种*特化解码（specialized decode）*：藏在 vLLM 常规接口之后、针对特定模型和硬件的解码前向通路。调度器、KV 缓存管理器、采样、投机解码和 HIP graph 都保持不变；只有解码器层的运行方式不同，而且只在内核能服务的步上如此。每个已合并的 mono PR 都遵循 RFC [#60904](https://github.com/vllm-project/vllm/issues/60904) 中约定的规则：

- **可选择开启，不支持时拒绝启动。**该路径默认关闭；`--monokernel` 将其打开（等价于 `--additional-config '{"decode_backend": "latency_specialized"}'`，Kimi-K3 读取的是后者）。内核无法服务的部署会在启动时失败并列出全部原因。
- **代码归模型所有。**内核、运行时和测试都放在 `vllm/models/<model>/amd/` 下。Kimi-K3 只在自己已有的模型文件里加了 26 行，vLLM 核心一行未动。
- **每层每步在 mono 与原生之间选择。**每步由一次 `plan()` 决定。Prefill、混合 batch 以及对内核来说过宽的步都走原生层。mono 层使用 vLLM 的权重和 KV 缓存并返回相同的张量，因此两者可以在同一步内混用。
- **与 HIP graph 和投机解码协同工作。**捕获尺寸不变，投机验证步也可以跑在 mono 路径上。

## 结果

图 5 汇总的各已合并 PR 评估由其作者在 MI355X 或 MI325X 上测得。单独的 GLM-5.2 小节报告的是 MI350X 上的 RFC 测量；那些结果未计入图 5。AgentX 是 InferenceX 基于多轮、长上下文智能体会话构建的基准。每个 AgentX 数据点是一次 3,600 秒的运行。**交互性（interactivity）**即 1 / token 间延迟（除注明外取 P90），单位 tokens/s/user（越高越好）。图 5a 展示每个已合并 PR 相对同节点原生基线的并发 1 加速比；DeepSeek-V4-Pro 未计入，因为它的对比用的是一次历史 InferenceX 运行。图 5b 跟踪相对同节点原生基线做并发扫描的三个 PR；它们在 5a 中的柱与在 5b 中的线同色。每个数值都是该 PR 所报告指标的比值，方向统一为越高越好：交互性取 mono / 原生，TPOT 和解码步时间取原生 / mono。下面按模型分节给出绝对数值并附 PR 链接。

[![两个子图。(a) 六个已合并 PR 的 mono 解码相对原生 vLLM 的并发 1 加速比，从 1.20× 到 2.26×。(b) 加速比随并发的变化：DeepSeek-V4.1-Flash TP2 从 1.35× 收窄到并发 8 时的 1.14×，MiniMax-M3 TP4 从 1.20× 到并发 16 时持平，Muse Spark TP8 保持在 1.35× 与 1.57× 之间。](https://vllm.ai/blog-assets/figures/2026-11-18-flydsl-monokernels/mono-speedups.png)

两个子图。(a) 六个已合并 PR 的 mono 解码相对原生 vLLM 的并发 1 加速比，从 1.20× 到 2.26×。(b) 加速比随并发的变化：DeepSeek-V4.1-Flash TP2 从 1.35× 收窄到并发 8 时的 1.14×，MiniMax-M3 TP4 从 1.20× 到并发 16 时持平，Muse Spark TP8 保持在 1.35× 与 1.57× 之间。](https://vllm.ai/assets/figures/2026-11-18-flydsl-monokernels/mono-speedups.png "Open full-size figure")

图 5. mono 解码相对原生 vLLM 的加速：(a) 各已合并 PR 在并发 1 下相对同节点原生基线；(b) 随并发增长的情况。

### DeepSeek-V4.1-Flash

[#60397](https://github.com/vllm-project/vllm/pull/60397) 将 30 个标准层以 K1 + K2 运行；在同一个 TP2 MI355X 节点上，打开 mono 把并发 1 的 P90 交互性从 318.1 提升到 429.1 tok/s/user。在整个扫描区间内，总吞吐提升 1.04–1.16×，P90 TTFT 最多变化 0.1 s，因为 prefill 不走 mono 路径。同一 PR 为其余 10 层加入的 FFN 启动又带来 1.02–1.19×；在 TP4 下，并发 1 / 2 / 4 / 8 的 P90 交互性是 InferenceX 公开的同配方运行结果的 **1.66× / 1.56× / 1.64× / 1.38×**。[#61082](https://github.com/vllm-project/vllm/pull/61082) 进而将全部 40 层以 K1 + K2 运行，在 TP4、并发 1 下达到 **562.6 tok/s/user**（比早先的 mono 路径再高 3.9%）。

**MI300X/MI325X 移植**（[#60731](https://github.com/vllm-project/vllm/pull/60731)）把一个标准解码器层从 320 µs 内的 32 个内核削减为 115 µs 内的 2 个。在 MI325X 上以 TP4 跑 AgentX 时，并发 1 的 P90 交互性从 182.25 升至 411.26 tok/s/user，每 GPU 总吞吐提升 1.63×；在并发 2 / 4 / 8 下，P90 交互性分别是 InferenceX 公开的 MI325X 数据点的 2.41× / 2.22× / 1.99×。

在 **MI355X 的 TP8**（[#64101](https://github.com/vllm-project/vllm/pull/64101)）下，每个 rank 流式读取的权重只有 TP4 的一半，而 K1/K2 链条长度不变，因此 mono 解码在并发 1 仍有收益。在一台只切换了 `--monokernel` 的 TP8 服务器上，带 DSpark 投机解码的一个解码步从 8.59 ms 降到 5.36 ms（392 → 580 tok/s）。这些步时测量使用了 3.87 的合成接受长度，以把步时与接受率隔离开；该 TP8 配置的精度仍在评估中（见 PR）。**DSpark 起草模型**运行在同样的内核上（[#62131](https://github.com/vllm-project/vllm/pull/62131)）：它的三层每步约 227 µs，而原先约 640 µs，接受长度不变。

### DeepSeek-V4-Pro

更大的 Pro 模型有一份自己的 mono 包拷贝，按其维度特化（[#61482](https://github.com/vllm-project/vllm/pull/61482)，MI355X 上 TP8）。并发 1 / 4 / 8 下 AgentX P50 交互性为 **+28.7% / +26.5% / +11.9%**，但基线是旧软件栈上的一次历史 InferenceX 运行，因此这些数字既包含内核的贡献也包含栈的变化。

### MiniMax-M3

MiniMax-M3 的 MXFP4 PR（[#62712](https://github.com/vllm-project/vllm/pull/62712)）表明部分融合已有收益：只把第 3–59 层的 FFN 一半（all-reduce、RMSNorm、路由器、共享与路由专家、最后的 all-reduce）作为一次启动，注意力仍走原生路径。在 MI355X 上以 TP4 跑随机 1k/1k 提示词时，并发 1 的 TPOT 从 5.12 ms 降到 4.27 ms。M3 与 M3.1 的全层 mono 解码（还融合注意力与稀疏索引器）正在评审中（[#59705](https://github.com/vllm-project/vllm/pull/59705)、[#65638](https://github.com/vllm-project/vllm/pull/65638)）。

### Kimi-K3

Kimi-K3 混合使用 KDA 线性注意力层与 MLA 层。[#60683](https://github.com/vllm-project/vllm/pull/60683) 把 KDA 层以 K1 + K2 运行，MLA 层的输出投影和 MoE 作为 K2；[#61435](https://github.com/vllm-project/vllm/pull/61435) 增加了 MLA 的 prologue 与 epilogue 内核，并在无解码上下文并行（DCP1）的情况下把一个 FlyDSL MLA 解码注意力阶段融合进 K2，使一个 MLA 层只需两次启动。在 MI355X 上 TP8、并发 1、七个投机 token 下，8k 输入的 P50 TPOT 从 5.47 ms（原生）到 4.35 ms（#60683）再到 **3.44 ms**（加上 DCP1 下的 #61435，1.59×）；64k 输入从 5.67 降到 3.58 ms（1.58×）。原生与 #60683 的数字是 #60683 公布的结果；#61435 的数字是两个种子的均值。

### Muse Spark

Muse Spark Open MXFP4（[#63440](https://github.com/vllm-project/vllm/pull/63440)）在 8× MI355X 上以 TP8 加专家并行，把每个 DSpark 验证步的第 1–60 解码器层作为持久启动运行，测量使用 AgentX 的 agentic-coding 轨迹（输入长度中位数 159k token）。基线在并发 1 取该配方原生的 TP8 配置，在并发 8 取其原生 TEP8 配置（TP8 加专家并行，与 mono 运行相同），介于两者之间时取两者中较快者。并发 1 的交互性从 263.1 升至 413.8 tok/s/user，每 GPU 总吞吐在整个扫描区间提升 21–29%。

### GLM-5.2：RFC 测量

RFC [#60904](https://github.com/vllm-project/vllm/issues/60904) 在 8× MI350X 上以 TP8 测量了正在评审中的 GLM-5.2 mono 内核（[#60889](https://github.com/vllm-project/vllm/pull/60889)），模型为 GLM-5.2-MXFP4。vLLM 的 graph 模式解码步从约 **2,459 个内核**降到约 **210 个**（75 次 MonoKernel 启动，加上稠密层、输入准备和输出头），默认 BF16 注意力下每 token 时间在 batch 1 从 13.70 降至 5.92 ms（**2.31×**；FP8 注意力为 2.85×），在 batch 8 从 17.33 降至 11.44 ms（1.51×）。在 FP8 注意力的 AgentX 上，token 间隔在 1 个用户时从 15.0 降至 6.5 ms（2.31×），8 个用户时从 20.4 降至 12.7 ms（1.61×）。

### 精度

融合内核的量化、累加和归约顺序与原生路径不同，因此必须针对每个模型和配置、在同一台服务器上开/关 mono 各评一次精度。对下面列出的配置，差异都在噪声范围内：

- **DeepSeek-V4.1-Flash，TP2**（RFC [#59665](https://github.com/vllm-project/vllm/issues/59665) 协议，按题目配对）**：**GPQA-Diamond 85.3 → 85.1（Δ −0.2 ± 0.6），AIME25 99.4 → 98.3（Δ −1.0 ± 0.7），RULER NIAH 每格均 40/40。
- **DeepSeek-V4.1-Flash，MI325X：**GSM8K 92.5 → 92.7（p = 0.49）。
- **MiniMax-M3：**GSM8K 89.7 → 90.5（p = 0.37）。
- **Kimi-K3：**GSM8K 96.0 → 96.3，GPQA-Diamond 92.4 → 93.9；打开 mono 后，RULER NIAH 在直到 256K 的每个长度上均为 1.0。
- **Muse Spark**（RFC [#59665](https://github.com/vllm-project/vllm/issues/59665) 协议）**：**GPQA-Diamond 88.5 → 88.7，AIME25 98.3 → 98.6。

每个配置的完整结果见所链接的 PR。

在端到端评估之下，mono 层还会对照 vLLM 自己的算子链和一个精确的 fp32 参考实现做测试，例如 DeepSeek-V4.1-Flash 的逐 token 余弦相似度 ≥ 0.999，以及 300 次 HIP graph 重放结果逐位一致。

## 试用

自 2026 年 10 月起，mono 解码已合并进 vLLM `main`，覆盖 MI355X 上的 **DeepSeek-V4.1-Flash**、**DeepSeek-V4-Pro**、**MiniMax-M3**、**Kimi-K3** 和 **Muse Spark**，DeepSeek-V4.1-Flash 另有 MI325X 支持。GLM-5.x、Qwen3.8 和 MiniMax-M3.1 的移植正在评审中。

mono 解码需要显式开启，在受支持的配方上加 `--monokernel` 即可。例如，各 PR 在 MI355X 上使用的 DeepSeek-V4.1-Flash 配置：

```
VLLM_ROCM_USE_AITER=1 \
vllm serve deepseek-ai/DeepSeek-V4.1-Flash \
  --tensor-parallel-size 4 \
  --tokenizer-mode deepseek_v41 --trust-remote-code --language-model-only \
  --max-num-seqs 8 --block-size 128 \
  --attention_config.indexer_kv_dtype=mxfp4 \
  --moe-backend aiter \
  --speculative-config '{"method":"dspark","num_speculative_tokens":5}' \
  --monokernel
```

如果部署不受支持，vLLM 会拒绝启动并列出所有原因。每个模型支持的配置记录在其 `vllm/models/<model>/amd/` 下的包中。

## 适用范围与局限

mono 解码是一项延迟优化，有三个限制：

- **在低并发下收益最大。**并发 1 时收益最大，并发越高收益越小（图 5b）。对 DeepSeek-V4.1-Flash 而言，TP8 mono 解码是并发 1 的配置：并发 4 时，一台 TP8 服务器的吞吐比两个 TP4 副本低 26%（[#64101](https://github.com/vllm-project/vllm/pull/64101)）。
- **步宽有限。**投机 token 和 graph 填充都计入限制：DeepSeek-V4.1-Flash 在 MI355X 上最多 48 行（LDS 较少的 MI325X 上为 42 行），MiniMax-M3 和 Kimi-K3 为 16 行。更宽的步走原生路径。
- **MI300X/MI325X 上有权重拷贝。**没有缩放版 FP4/FP8 MFMA，这些内核要保留自己的一份权重：DeepSeek-V4.1-Flash 在 TP4 下每 rank 170 GiB，而不是 99 GiB。这在 MI325X 上仍能留下很大的 KV 缓存，但在 MI300X 上余量很小。

## 总结

小 batch 解码的大量时间花在内核之间：启动它们、等整个阶段结束、以及在 GPU 空转时流式读取权重。FlyDSL mono 内核把每个解码器层（或其一部分）作为少数几次持久启动来运行——跨阶段复用线程块、预取权重、通过带标记的信箱把就绪数据向后传递、并在内核内完成跨 GPU 归约——从而消除了其中很多时间。FlyDSL 让这一切可行：作者可以逐指令地控制每个阶段的布局、数据搬运和同步，每个内核都针对其模型、TP 规模和步宽即时特化并编译。

在 vLLM 中，mono 解码已为五个模型合并，并遵循统一的可选择开启标准。它把并发 1 的交互性或每 token 输出时间提升 1.20× 到 2.26×，且每个 PR 都报告了 mono 开/关两种情况下的精度。我们邀请 vLLM 社区在 AMD Instinct GPU 上试用 `--monokernel`、评审进行中的移植，并使用（评审中的）[编写指南](https://github.com/vllm-project/vllm/pull/62256)把 mono 解码带到新模型。

## 参考文献

1. [FlyDSL 语言与编译器](https://github.com/ROCm/FlyDSL)
2. [RFC #60904：`vllm/models` 中特化（MonoKernel）解码的标准](https://github.com/vllm-project/vllm/issues/60904)
3. DeepSeek-V4.1-Flash mono 解码：[#60397](https://github.com/vllm-project/vllm/pull/60397)、[#61082](https://github.com/vllm-project/vllm/pull/61082)、[#60731](https://github.com/vllm-project/vllm/pull/60731)、[#62131](https://github.com/vllm-project/vllm/pull/62131)、[#64101](https://github.com/vllm-project/vllm/pull/64101)
4. DeepSeek-V4-Pro mono 解码：[#61482](https://github.com/vllm-project/vllm/pull/61482)
5. MiniMax-M3 mono 解码：[#62712](https://github.com/vllm-project/vllm/pull/62712)
6. Kimi-K3 特化解码：[#60683](https://github.com/vllm-project/vllm/pull/60683)、[#61435](https://github.com/vllm-project/vllm/pull/61435)
7. Muse Spark mono 解码：[#63440](https://github.com/vllm-project/vllm/pull/63440)
8. 共享的特化解码抽象：[#61311](https://github.com/vllm-project/vllm/pull/61311)；MonoKernel 编写指南（评审中）：[#62256](https://github.com/vllm-project/vllm/pull/62256)
9. [TileRT](https://github.com/tile-ai/TileRT)
10. [InferenceX AgentX 指标定义](https://github.com/SemiAnalysisAI/InferenceX/blob/8b25006fa0b23c7e157438996a3d2a90ff5e8cd2/inferencex-e2e/infx/results/agentic/request_metrics.py)

## 免责声明

本博客中的性能与精度数字取自所链接的 vLLM pull request 和 RFC #60904。它们由各自作者在 AMD Instinct™ MI355X（gfx950，288 GB HBM3E）、AMD Instinct™ MI350X（gfx950，288 GB HBM3E）和 AMD Instinct™ MI325X（gfx942，256 GB HBM3E）系统上测得，所用模型、软件版本、服务标志和基准设置见各 PR 或该 RFC。AgentX 结果使用 InferenceX 的基准客户端，每个数据点一次 3,600 秒的运行。凡 PR 是与已发布的 InferenceX 运行而非同节点基线对比的，本博客均已注明。

第三方内容由拥有该内容的第三方直接授权给你，并非由 AMD 授权给你。所有链接的第三方内容均“按原样”提供，不附带任何形式的保证。使用此类第三方内容由你自行斟酌，且在任何情况下 AMD 都不对任何第三方内容向你承担责任。你自担全部风险，并为因使用第三方内容可能产生的任何损害独自负责。

所示结果来自特定的测试配置，可能因负载、模型和系统配置而异。

本文档所载信息仅供参考，可能包含技术性不准确、遗漏和排版错误。本文所含信息可能发生变化，并可能因诸多原因而失准，包括但不限于产品和路线图变更、组件和主板版本变更、新模型和/或新产品发布、不同制造商之间的产品差异、软件变更、BIOS 刷新、固件升级等。任何计算机系统都存在无法完全预防或缓解的安全漏洞风险。AMD 不承担更新、更正或修订此信息的义务。
但 AMD 保留随时修订此信息、更改其内容的权利，且无义务将此类修订或更改通知任何人。
本信息“按原样”提供。AMD 不对本信息的内容作任何陈述或保证，也不对其中可能出现的任何不准确、错误或遗漏承担责任。AMD 特别否认任何有关不侵权、适销性或特定用途适用性的默示保证。无论是否被告知发生此类损害的可能性，AMD 对任何人因使用本文所含任何信息而产生的任何直接、间接、特殊或其他后果性损害概不负责。
AMD、AMD 箭头标志、AMD Instinct、AMD EPYC、AMD ROCm 及其组合是 Advanced Micro Devices, Inc. 的商标。本出版物中使用的其他产品名称仅用于识别目的，可能是其各自公司的商标。Linux 是 Linus Torvalds 在美国及其他国家的注册商标。PyTorch、PyTorch 标志、vLLM 及相关标志是 The Linux Foundation 的商标。Ubuntu 是 Canonical Ltd. 的注册商标。本出版物中引用的所有其他商标和产品名称（包括 MiniMax、DeepSeek、Kimi、Muse Spark、InferenceX 和 Hugging Face）均为其各自所有者的财产。
© 2026 Advanced Micro Devices, Inc. 版权所有。
