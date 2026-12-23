---
title: "当 trace 把矛头指向 all-reduce：用物理上界校验 vLLM 性能分析器"
title_en: "When the Trace Blamed All-Reduce: Checking a Profiler Against Physical Bounds in vLLM"
date: 2026-12-15
source: https://vllm.ai/blog/2026-12-15-when-the-trace-blamed-all-reduce
crawled: 2026-12-22
translated: 2026-12-23
---

# 当 trace 把矛头指向 all-reduce：用物理上界校验 vLLM 性能分析器

> 原文：[When the Trace Blamed All-Reduce: Checking a Profiler Against Physical Bounds in vLLM](https://vllm.ai/blog/2026-12-15-when-the-trace-blamed-all-reduce) · vLLM 博客

作者：AMD 团队

[#performance](https://vllm.ai/blog/tags/performance)[#hardware](https://vllm.ai/blog/tags/hardware)[#rocm](https://vllm.ai/blog/tags/rocm)[#moe](https://vllm.ai/blog/tags/moe)

![](https://vllm.ai/blog-assets/figures/2026-12-04-when-the-trace-blamed-all-reduce/hero.png?v=20261214-4)

## TL;DR

一份 TP8 `rocprof` trace 显示 QuickReduce 占去近一半预填充时间、俨然是主要瓶颈时，我们差一点就要重写 vLLM 的 all-reduce 实现。然而基于 Roofline（屋顶线）分析的一道计算让我们停了下来：这些数据传输本应只需 0.16–0.26 ms，而 trace 显示 rank 之间有 7.81 ms 的延迟。这说明该集合通信并不慢，而是把大部分时间花在等待上。图 1 展示了某一个 all-reduce 位置上的这种差异。

延迟其实源自主机侧。不完整的 HIP graph 捕获和 CPU 争用导致 GPU 一次闲置 130–160 ms。解决该问题后，新的 profile 揭示了真正的 GPU 瓶颈：W4A8 分组 MoE GEMM。随后 Roofline 分析帮助确定了针对解码和预填充的关键优化机会。

vLLM 与 AMD AITER 中的软件优化，在单台 8-GPU AMD Instinct™ MI355X 节点上，相对此前发布的 AMD Instinct™ MI355X 基线，重解码负载吞吐最高提升 63%，重预填充负载最高提升 48%。[1](#user-content-fn-1) 该基线是 InferenceX 仪表盘在本工作之前发布的 MI355X vLLM 结果集合，比较覆盖了其中有结果的 32 个测试配置。

这个教训超出了本案例本身。性能 trace 告诉你时间花在了哪里，但不告诉你为什么。这篇文章展示我们如何通过 Roofline 分析弥合 trace 与真实原因之间的鸿沟。

![](https://vllm.ai/blog-assets/figures/2026-12-04-when-the-trace-blamed-all-reduce/hero-trace-vs-bound.png)

*图 1：一个实测的 TP8 预填充 all-reduce 位置。七个 rank 提前到达并等待约 6–8 ms，而 rank 0 最后到达并在 0.17 ms 内通过。右侧图中只有绿色带是数据搬运：对 39 MB 两遍 BF16 流量、按 150–240 GB/s 计算的解析上界。它比跨 rank 等待（蓝色）小约 30–49 倍，比另行观测到的主机停顿（红色）小约 500–1,000 倍。*

本图使用的输入数据随文章一并提供：[`iter8_l1p0_per_rank_ar.csv`](https://vllm.ai/assets/figures/2026-12-04-when-the-trace-blamed-all-reduce/iter8_l1p0_per_rank_ar.csv)。

## 实验设置

模型是 [`gpt-oss-120b`](https://openai.com/index/introducing-gpt-oss/)：36 层、128 个专家、每 token 激活 4 个专家。AMD 检查点以 MXFP4 存储 MoE 权重、使用 FP8 激活，我们称之为 W4A8。我们把它用作测试负载，因为一个模型就同时呈现多种常见瓶颈：解码中的低强度 GEMM、预填充中的高强度 GEMM、大量小的张量并行集合通信、形状依赖的 graph 捕获，以及更高 TP 度下更小的 K。

本文的分析、内核调优与服务基准于 2026 年年中在单节点 8 块 [AMD Instinct™ MI355X](https://www.amd.com/en/products/accelerators/instinct/mi350/mi355x.html) GPU 上采集；文中引用的所有 vLLM 和 AITER 改动均已在后续合并到上游。基准覆盖 TP1、TP2、TP4 和 TP8，并发从 4 到 256，ISL/OSL 为 1K/1K 和 8K/1K。分析方面，我们在 TP4 和 TP8 上采集了完整 `rocprof` trace，包括每个 rank 的 GPU 与主机时间线。

### Roofline 分析模型

我们用三个模型设定性能上界：

- **内核与 HBM Roofline：**把 GPU 内核的算术强度与算力和内存带宽上限比较。对 W4A8 专家 GEMM，MI355X 规格屋顶分别为 5.0 PFLOP/s 和 8 TB/s，对应约 625 FLOP/byte 的脊点。
- **集合通信延迟与带宽：**把启动与同步延迟、数据传输时间，以及等待其他 rank 或主机进展的时间分开。大预填充消息更看重带宽，而微小的解码消息由延迟主导。
- **主机时间线与对照实验：**通过对比 GPU 时间与端到端时间、重复运行、捕获与 eager 路径、CPU 放置和每 rank 到达时间来诊断主机派发间隙。

## 当性能 trace 指向 all-reduce 时

图 2 展示了后续分析推翻的最初假设，来自第一份 trace 的解码视图。在我们的首批 TP8 预填充 trace 中，不一致更加明显。集合通信区间占被分析步的约一半，最慢的 rank 在其中花的时间约为最快 rank 的两倍，对应约 61% 的跨 rank 不均衡。这里的不均衡定义为最慢 rank 与最快 rank 之差除以各 rank 的均值。对图 3 中被分析的基线窗口，同一定义给出 28.1%。

我们几乎就要开始重写 all-reduce。动手之前，我们先根据负载大小和带宽估计了预期传输时间。

![](https://vllm.ai/blog-assets/figures/2026-12-04-when-the-trace-blamed-all-reduce/fig_bottleneck_reframed.png)

*图 2：最初的 TP8 解码归因。all-reduce 段是分析器区间的时长，包含同步等待；它不是线上时间的分解。在一次干净运行中，集合通信约占解码内核时间的 14%。*

## 给传输分量设上界

对一个 4096-token 预填充分块，all-reduce 负载为 $4096\times2880\times2 bytes\approx22.5 MB$。在 TP8 下，两遍 all-reduce 大约搬运负载的 $2\frac{p-1}{p}=2\frac{7}{8}=1.75$ 倍，即约 39 MB 的估计线上流量。这是一个上界：被分析的 all-reduce 运行在量化的 INT4 路径上，其搬运字节数少于 16-bit 负载。该系统上一次干净的两遍集合通信实测约 150–240 GB/s 的有效带宽。按此速率，字节传输分量约为 $\frac{39 MB}{150–240 GB/s}\approx0.16–0.26 ms$。

被分析的跨 rank 错峰为 7.81 ms。即使取带宽范围的保守端，错峰也约为传输分量的 30 倍。启动延迟固然有影响，但它无法让 39 MB 变成 7.81 ms 的链路活动——毕竟该路径在干净运行中能达到高得多的带宽。

这道计算支持一个具体结论：

> **对这个负载和这个执行窗口，带宽无法解释观测到的 rank 间时间差。该集合通信把区间的大部分时间花在等待上，而不是传输上。**

## 检验第一种解释

随后我们把同一条服务命令背靠背运行两次，并分解每次迭代。结果改变了诊断：

- 每次迭代的 GPU 计算重复性在 **0.7%** 以内。
- 端到端吞吐变化约 **24%**，从 **53.3 降至 42.9 请求/s**。
- 慢的那次运行包含**同时影响全部八个 rank 的 130-160 ms 主机间隙**。
- 间隙集中在 `_fused_add_rmsnorm_pad` 附近，而不是在某个长时运行的数据传输内核里。

在一台没有嘈杂邻居负载的机器上，同一配置没有出现任何灾难性停顿。最坏主机间隙为 2.7 ms，中位数为 32 us。

性能分析显示 GPU 执行一致，吞吐波动可追溯到主机侧系统效应而非 GPU 计算性能。[2](#user-content-fn-6) 每 rank 时间线揭示了主机延迟如何伪装成通信问题：一个 rank 迟到进入阻塞的 all-reduce，其余 rank 于是在集合通信区间内等待。

## 修复：不完整的 HIP graph 覆盖加上 CPU 争用

服务路径使用固定的 graph 捕获窗口。一部分形状被捕获进 HIP graph，其余形状回退到 eager 的逐内核派发。当一个形状走 eager 路径时，CPU 必须提交更长的启动链。被争用的主机可能打断这条链，使 GPU 空闲。

阻塞式集合通信暴露了到达时间偏斜。分析器的归因没有错——时间确实流逝在 all-reduce 区间内——但我们最初对原因的解释是错的。

修复分两部分：

1. **为受影响的算子改用 AITER 内核。**把受影响的 Triton 路径切换为 AITER 内核减少了执行波动，让 graph 捕获更一致。
2. **加宽 graph 捕获并编译更多服务形状。**`widegraph` 配置捕获了更大区域，减少了 eager 回退。

每个改动的效果不同，每个效果都有自己的证据：

- **无竞争负载的主机：**130-160 ms 的主机间隙不再出现。最坏间隙为 2.7 ms。
- **AITER 内核路径：**瓶颈 rank 时间从 6.11 s 降至 3.97 s，提升 **1.54x**，样本迭代的跨 rank 错峰从 7.81 ms 降至 0.017 ms，约 **460x**。[2](#user-content-fn-6)
- **更宽的 graph 捕获：**瓶颈 rank 时间从 3.97 s 变为 3.94 s，残余的通信不均衡带从 **22.5% 降至 6-12%**。
- **分组 GEMM 调优与 swizzle 门控**（后续小节介绍）：这些改动带来服务吞吐增益。

内核路径改变后 rank 错峰下降 460 倍，说明原始区间并非带宽受限。任何互连优化都不可能把一次真正带宽受限的 39 MB 传输加快 460 倍。图 3 的阶梯使用**所选分析窗口内累计的瓶颈 rank 时间**。它不分解集合通信传输时间，也不代表可加总的端到端吞吐消融。

![](https://vllm.ai/blog-assets/figures/2026-12-04-when-the-trace-blamed-all-reduce/fig_stage_ladder_reframed.png)

*图 3：AITER 内核路径改动带来累计瓶颈 rank 时间的大幅下降，从 6.11 s 到 3.97 s。更宽的 HIP graph 捕获在该窗口内对总 GPU 时间改变很小，从 3.97 s 到 3.94 s，但收紧了跨 rank 一致性。130-160 ms 的主机停顿在无竞争负载的主机上没有出现。百分比报告每个阶段的跨 rank 不均衡。*

## 重新 profile：真正的瓶颈是 W4A8 MoE

主机侧噪声消除后，最大的 GPU 块变得清晰：W4A8 MoE 路径中的分组专家 GEMM。我们随后用常规的算力/HBM Roofline 模型分析该内核。

### 一个内核，两种运行状态

图 4 把**实测的调优后内核时间**与**建模的算术强度**结合在一起。y 轴来自每个调优后 W4A8 MoE GEMM 形状的最佳实测 `best_us` 值。x 轴由字节模型计算而非从 HBM 计数器实测：MXFP4 权重按每元素 0.5 字节加每 32 个权重一个 scale 字节计，FP8 激活按每元素 1 字节计，BF16 输出按每元素 2 字节计。

该图是**带实测内核点的规格 Roofline**；它不直接测量 HBM 流量。在低 `M` 下，路由碰撞可能激活少于上界模型假设的专家数，使点右移。解码侧结论仍然成立，因为该点仍远低于 625 FLOP/byte 的规格脊点，但精确的算术强度值并非硬件计数器测量。在代表解码的 **M = 16**，算术强度约为 **3.8 FLOP/byte**，内核达到 **8 TB/s 规格内存 Roofline 的约 76%**[3](#user-content-fn-7)。由于该结果已接近带宽屋顶，仅靠更快的算术无法带来大幅收益。解码优化应聚焦减少字节、改进内存访问、避免 padding，以及消除 GEMM 周围的延迟。

![](https://vllm.ai/blog-assets/figures/2026-12-04-when-the-trace-blamed-all-reduce/fig_roofline.png)

*图 4：全模型 TP1 gate/up 与 down 形状的 W4A8 MoE GEMM Roofline。倾斜的 8 TB/s 线与水平的 5.0 PFLOP/s 线是 MI355X 规格屋顶；蓝色和橙色点使用实测的调优后 AITER 内核时间。灰色 FP4 与 BF16 线仅作参照。x 轴遵循上文给出的字节模型。*

在代表预填充的高 `M`，建模算术强度升至约 **680 FLOP/byte**。在该模型中，该点恰好越过 625 FLOP/byte 的规格脊点。实测吞吐为 **1.19 PFLOP/s**，约为 **5.0 PFLOP/s 规格算力屋顶的 24%**。

这并不能证明所有生产预填充形状都明确无误地受算力限制：路由均衡、padding、元数据以及 TP 特有的小 K 形状都可能移动工作点。它确实表明大 M 的 TP1 内核扫描比解码状态有可观得多的算力余量。tile 形状、流水线级数、占用率、scale 处理和小 K 行为因此值得调优。

### 优化 1：按服务形状调优分组 GEMM

我们为 gfx950 上的 gpt-oss 专家形状添加了逐形状配置，并改进了 AITER 中的回退选择。AITER 改动为相关 gfx950 形状加入了调优的 `(block_m, N, K)` 条目，并让未调优形状回退到适合 CDNA4 scale 处理的配置。

#### 输出缓冲布局：为 padding 后的 tile 留足输出

内核在 padding 后的 N 上计算 tile，因此输出缓冲按 padding 后的 N 分配，同时保留呈现给调用者的逻辑输出形状。这是正确性/布局要求而非速度优化，我们不计入性能收益。

### 优化 2：按张量并行度门控 MX-scale swizzle

CDNA4 可以使用对某些形状高效的 swizzled MX-scale 布局。但 swizzle 带来块大小和 padding 约束。张量并行缩小每 GPU 的收缩维度：

- **TP4：**K = 720
- **TP8：**K = 360

在那些小 K 值下，swizzled 路径的块大小约束可能得不偿失。对两条路径重新调优后，普通 strided 布局在 **28 个 TP4/TP8 测试配置中赢了 23 个**（图 5），swizzled 布局在重解码的 1K/1K 测试配置上最多慢 **19%**。swizzled 路径在 TP1/TP2 以及一个小的高并发预填充角落仍有价值。

因此 vLLM 的门控选择：

- TP1 和 TP2 开启 swizzle；
- TP4 和 TP8 使用 strided 布局。

权重加载布局和内核参数使用同一个 `should_use_cdna4_mx_scale_swizzle()` 辅助函数。集中这一决策很重要，因为不匹配可能悄悄损坏 scale 张量。

![](https://vllm.ai/blog-assets/figures/2026-12-04-when-the-trace-blamed-all-reduce/swizzle-gate-heatmap.png)

*图 5：每个方块是一个测试配置，以两种重新调优布局之间的实测 A/B 测试呈现。测试使用同一容器镜像，并在每个测试配置前清空 vLLM 的 torch-compile、Triton 与 inductor 缓存。把 2% 以内的结果视为平局，strided 布局赢 23 个测试配置，swizzled 布局赢 3 个，2 个平局。Swizzle 在全部 14 个重解码 1K/1K 测试配置中落后，最多落后 18.9%。它只在 128 和 256 并发的重预填充 8K/1K 流量上保持优势。*

图 5 的下面板从两份调优 dispatch JSON 推导 `BLOCK_K` 约束。两条路径在比较前都重新调优过，因此这是同等调优质量下的布局 A/B，而非调优对未调优的伪影。swizzled MX-scale 布局让 scale 加载更高效，但要求 `BLOCK_K` 至少 256。在 TP8（`K = 360`）下，调优的 swizzled 条目以 512 元素的步长覆盖范围，而 strided 条目为 384，每趟留下 152 个被掩码的元素而不是 24，因此被丢弃的工作量超过了 scale 加载的节省。在 TP4（`K = 720`）下，两条路径都 padding 到 768 并掩码同样的 48 个元素；padding 解释不了 TP4 的退化——那里 swizzled 约束使 K 步长翻倍（`BLOCK_K = 256` 对 `128`），strided 布局在重解码配置中仍然全胜。门控遵循测量结果：TP4 和 TP8 用 strided，TP1 和 TP2 用 swizzled。

本图使用的输入数据随文章一并提供：[`swizzle_ab_28cell.csv`](https://vllm.ai/assets/figures/2026-12-04-when-the-trace-blamed-all-reduce/swizzle_ab_28cell.csv)。

## 更高 TP 度的代价：更小的 K 与更多 padding

张量并行切分 MoE 下投影的收缩维度：`K = 2880/TP`（TP4 为 720，TP8 为 360）。随着 K 缩小，每次内核启动在归约维度上的工作量变少，padding 占 tile 范围的份额变大：

- **TP8 下 padding 急剧增长。**在 swizzled 布局的 `BLOCK_K >= 256` 约束下，`K = 360` 膨胀到 512（+42.2% 被掩码的 padding），而 strided 为 384（+6.7%）。在 TP4（`K = 720`）下，两种布局都同样 padding 到 768（+6.7%）。
- **更小的 K 降低矩阵单元效率。**从 TP4 到 TP8，专家 GEMM 只达到约 **61% 的强扩展效率**[4](#user-content-fn-8)。

另外两项开销不随 GPU 增加而缩小：

- **路由 GEMM 是复制的，不是切分的。**在 TP8 下它转入两遍 split-K 路径，从约 **200 us 升至 411 us**。
- **集合通信多了一个阶段。**TP8 使用两阶段 all-reduce。这给每个 token 步约 73 次集合通信各增加一笔固定开销。

在代表性 trace 中，MoE 块耗时 **TP4 4,363 us、TP8 4,466 us**，慢约 2.4%[4](#user-content-fn-8)。TP8 的净收益来自注意力而非 MoE 块。图 6 比较 4 GPU（TP4）与 8 GPU（TP8）的**单实例总吞吐**：并发 4 时 TP4 胜出，并发 8 及以上时 TP8 在单实例吞吐上反超，并发 256 时达到 1K/1K 上 1.12x、8K/1K 上 1.28x。由于 TP8 用了两倍 GPU，这些比率折合相对 TP4 约 **每 GPU 0.56x 与 0.64x 的吞吐**；在 8-GPU 节点上，两个 TP4 副本（DP2×TP4）能提供更高的每 GPU 聚合吞吐，而 TP8 是用 GPU 效率换取单实例容量或延迟。

![](https://vllm.ai/blog-assets/figures/2026-12-04-when-the-trace-blamed-all-reduce/tp4-tp8-crossover.png)

*图 6：56 配置扫描中并发阶梯上 TP4（4 GPU）与 TP8（8 GPU）的单实例总吞吐。并发 4 时 TP8 在两种形状上都落后（1K/1K 上 0.93x，8K/1K 上 0.95x）。它在并发 4 到 8 之间反超，在并发 256 时达到 1.12x（1K/1K）和 1.28x（8K/1K）的总吞吐，使用了 2 倍 GPU（约每 GPU 0.56x 和 0.64x）。*

不存在普适的最优张量并行度。请根据你的延迟目标、KV 缓存需求和每 GPU 吞吐预算，在 TP8 与复制的 TP4（DP2×TP4）之间做选择。

## vLLM 与 AITER 改了什么

收益来自多层协同。

| 层 | 改动 | 目的 |
| --- | --- | --- |
| vLLM 运行时 | 更宽的 HIP graph 捕获和更多编译的服务形状 | 减少 eager 回退与主机启动间隙 |
| vLLM 派发 | 感知 TP 的 CDNA4 MX-scale swizzle 门控 | 在 TP4/TP8 选择 strided 布局（避免 TP8 padding 开销和 TP4 解码退化）并保持布局决策一致 |
| AITER 内核路径 | 用 AITER 替换受影响的 Triton 算子 | 减少波动、改进捕获执行 |
| AITER 分组 GEMM | gfx950 W4A8 逐形状调优与更精细回退 | 改进热点专家 GEMM 形状，并为未调优形状选择合适配置 |
| AITER 输出布局 | 为 padding 后的 N 分配 W4A8 MoE 输出 | 让缓冲大小匹配 padding 后的尾部 tile |
| 基准操作 | CPU 隔离/绑核与重复运行 | 把主机噪声与 GPU 执行分开 |

上游改动包括：

- [AITER PR #3428：W4A8 调优 dispatch、安全回退与 padding-N 输出分配](https://github.com/ROCm/aiter/pull/3428)
- [AITER PR #3580：更多 gpt-oss 形状与回退加固](https://github.com/ROCm/aiter/pull/3580)
- [vLLM PR #44804：混合 CDNA4 swizzle 门控](https://github.com/vllm-project/vllm/pull/44804)

### 消融：把每个修复对到它的指标

各优化之间相互作用，因此收益不可相加。每个改动用与其最相关的指标评估。

| 阶段 | 证据 | 观测效果 |
| --- | --- | --- |
| 基线 trace | TP8 预填充 | 6.11 s 瓶颈 rank 时间；7.81 ms 样本 rank 错峰；嘈杂运行中的灾难性主机间隙 |
| AITER 内核路径 | 同一分析窗口 | 3.97 s 瓶颈 rank 时间；0.017 ms 样本 rank 错峰 |
| 更宽的 graph 捕获 | 重复 TP8 运行 | 3.94 s 瓶颈 rank 时间；残余不均衡降至 6-12% |
| 无竞争负载的主机 | 同一服务配置 | 无 130-160 ms 主机间隙；最坏间隙 2.7 ms，中位 32 us |
| 分组 GEMM 调优 | 内核 dispatch 与热点形状 | 更好的 gfx950 tile/级数选择（未单独剥离独立全扫描贡献） |
| Swizzle 门控 | 28 个 TP4/TP8 测试配置 | strided 布局赢 23 个测试配置；swizzled 布局在 1K/1K 测试配置上最多慢 19% |
| 完整栈 | 已发布基线覆盖的 32 个测试配置 | 重解码几何平均 1.63x；重预填充几何平均 1.48x；[1](#user-content-fn-1) 单个测试配置最高 2.3-2.4x[5](#user-content-fn-2) |

---

## 端到端结果

一个测试配置是 TP 度、并发和请求形状的一种组合。我们在从 4 到 256 的七个并发级别上评估 TP1、TP2、TP4 和 TP8，覆盖两种请求形状，共 56 个测试配置。每次运行从冷缓存开始，输入输出长度匹配。

基线是 InferenceX 仪表盘在本工作之前发布的 MI355X vLLM 结果集合。它覆盖我们 56 个测试配置中的 32 个：TP1 12 个、TP4 10 个、TP8 10 个，TP2 为零。几何平均覆盖这 32 个测试配置，每种请求形状各 16 个。相对该基线，优化后的技术栈取得如下结果（图 7）：

- 重解码 1K/1K 流量上**几何平均吞吐提升 1.63x**；[1](#user-content-fn-1)
- 重预填充 8K/1K 流量上**几何平均吞吐提升 1.48x**；[1](#user-content-fn-1)
- 最佳单个测试配置上 **2.3-2.4x**。[5](#user-content-fn-2)

这些是完整技术栈的结果。它们合并了更完整的 graph 捕获、AITER 内核路径、分组 GEMM 调优和感知 TP 的布局选择。

![](https://vllm.ai/blog-assets/figures/2026-12-04-when-the-trace-blamed-all-reduce/fig_boost.png)

*图 7：在匹配的测试配置上，相对此前发布的 MI355X-vLLM 快照的最终完整栈加速。深色柱是跨测试配置的几何平均；浅色柱是最佳单个测试配置。本图汇总完整技术栈的结果，不把收益归因到单项改动。*

图 8 和图 9 把同样的 32 个测试配置画成吞吐-交互性前沿，每种请求形状一张图。每个点是一个测试配置。连线连接位于前沿上的配置，标注给出每个前沿点的 TP 度。

![](https://vllm.ai/blog-assets/figures/2026-12-04-when-the-trace-blamed-all-reduce/before-after-frontier-1k1k.png)

*图 8：MI355X 上重解码 1K/1K 流量，前后对比。灰色虚线是此前发布的 MI355X-vLLM 基线的前沿。蓝线是优化后技术栈在同样 16 个测试配置上的前沿。*

![](https://vllm.ai/blog-assets/figures/2026-12-04-when-the-trace-blamed-all-reduce/before-after-frontier-8k1k.png)

*图 9：MI355X 上重预填充 8K/1K 流量，前后对比，同样 16 个测试配置。交互性是每输出 token 中位时间的倒数。*

### 精度

AMD 优化后的服务路径在同等评估条件下保持了与基线配置相当的精度，同时交付了更高性能。[6](#user-content-fn-5)

我们发布评估清单而不只是一个分数。复现一个 GSM8K 结果需要评估器、指标定义、解码参数和样本数：

| 项目 | 取值 |
| --- | --- |
| 评估框架 | `lm-evaluation-harness` 0.4.9.2 |
| 任务 | `gsm8k`，任务版本 3.0，5-shot，1319 / 1319 样本 |
| 接口 | 对被服务的 OpenAI 兼容端点的 `local-chat-completions` |
| 解码 | `temperature=0`，`top_p=1`，`max_tokens=1152` |
| 指标 | 同时按 `strict-match` 和 `flexible-extract` 报告 `exact_match` |

优化路径上的一次代表性运行得分为 **strict-match 0.961**、**flexible-extract 0.961**，标准误各为 0.005。重复运行的分数范围为 0.951 到 0.965。由于该波动与标准误相当，我们把范围内的差异视为运行间噪声。

基线是 [InferenceX 仪表盘](https://inferencex.semianalysis.com/evaluation)上此前发布的 MI355X 运行，与吞吐基线出自同一轮扫描。它使用相同的任务定义和样本数。该运行在 TP1 上得 **strict-match 0.954**、**flexible-extract 0.954**，TP8 上为 0.942 和 0.942，标准误各为 0.006。

两个指标在此相差不超过 0.001。但对以散文作答的模型，`strict-match` 可能骤降而 `flexible-extract` 仍高。因此未注明过滤方式的 GSM8K 分数是有歧义的。

我们不把这个分数当作头条结果。它是服务路径改动的回归护栏，不是对模型推理能力的断言。

---

## 服务配方

以下命令复现本文测量所用的优化服务路径。由于 nightly 镜像会变化，发布结果时请固定镜像摘要和源码提交 SHA。

```
# vLLM 0.23.1-dev + AITER 0.1.16 + Triton 3.6.0 used for these measurements
# The command below was verified on this current image (vLLM 0.35.0rc1)
IMAGE=vllm/vllm-openai-rocm:nightly-44d15cc43dd72c1ef9eca8e37ff08704897eb7b8
MODEL=amd/gpt-oss-120b-w-mxfp4-a-fp8

export VLLM_ROCM_USE_AITER=1
export VLLM_ROCM_USE_AITER_TRITON_ROPE=1
export VLLM_ROCM_QUICK_REDUCE_QUANTIZATION=INT4
export AMDGCN_USE_BUFFER_OPS=0

vllm serve "$MODEL" \
  --tensor-parallel-size 8 \
  --attention-backend ROCM_AITER_UNIFIED_ATTN \
  --compilation-config '{"pass_config": {"fuse_rope_kvcache": true}}' \
  --block-size 64 \
  --gpu-memory-utilization 0.95 \
  --no-enable-prefix-caching \
  --reasoning-parser openai_gptoss
```

此处使用的 vLLM 0.23.x 配置要求 `--reasoning-parser openai_gptoss`。缺少合适的 gpt-oss 解析器时，Harmony 通道输出可能不出现在预期的 chat-completions 内容字段中，使精度测试无效。

感知 TP 的 CDNA4 MX-scale 布局决策是内部行为。无需用户标志：TP1/TP2 选择 swizzled 路径，TP4/TP8 选择 strided 路径。

`VLLM_ROCM_QUICK_REDUCE_QUANTIZATION=INT4` 仅在其派发条件满足时启用量化集合通信路径。在被分析的 TP8 trace 中，每次 all-reduce 都运行在该 INT4 路径上。

---

## 结论

第一份 trace 讲了一个很有说服力的故事：all-reduce 似乎占主导，通信看起来就是瓶颈。一个简单的上界表明字节数无法解释观测到的延迟。对照实验随后把缺失的时间定位到主机。修复 HIP graph 覆盖和不稳定执行路径移除了假瓶颈，暴露出真瓶颈：W4A8 分组 MoE GEMM——解码时受内存限制，预填充时未达算力屋顶。

这个顺序比任何单项内核改动都重要。

- **分析器区间告诉我们时间被归因到哪里。**
- **性能上界告诉我们该归因能否解释运行时间。**
- **对照实验确立原因。**
- **重新 profile 揭示下一个瓶颈。**
- **同一个内核可能需要相反的修复。**专家 GEMM 在解码时达到内存 Roofline 的 76%[3](#user-content-fn-7)，在预填充时只达算力 Roofline 的 24%。解码需要更少的字节。预填充需要更好的 tile 和流水线选择。
- **在一个 TP 度上赢的布局可能在下一个 TP 度上输。**TP8（`K = 360`）下 swizzled 布局每趟 padding 152 个元素而 strided 为 24；TP4（`K = 720`）下尽管 padding 同为 48 个元素，strided 在重解码配置中仍胜过 swizzled。

vLLM 与 AITER 的合并改动把 MI355X 服务扫描在重解码流量上提升几何平均 1.63x、重预填充流量上 1.48x，[1](#user-content-fn-1)全部改动均已合入上游。更重要的是，这次调查给下一个模型、下一个内核、下一个加速器留下了一条教训：

> **trace 展示实测时间。Roofline 展示内核本应花费的时间。两者的差距之处，才是真正瓶颈藏身之地。**

---

## 致谢

我们感谢所有为这项工作做出贡献的人，包括 Xiaohu Guo、Chang Liu、Chun Fang、Rohan Potdar、Lixun Zhang、Peng Sun、Andy Luo 和 Hongxia Yang。

## 资源

- [vLLM](https://github.com/vllm-project/vllm)
- [AMD AITER](https://github.com/ROCm/aiter)
- [InferenceX 仪表盘](https://inferencex.semianalysis.com/)（此前发布的 MI355X vLLM 基线结果来源）
- [AMD Instinct™ MI355X 规格](https://www.amd.com/en/products/accelerators/instinct/mi350/mi355x.html)
- [AMD W4A8 gpt-oss-120b 检查点](https://huggingface.co/amd/gpt-oss-120b-w-mxfp4-a-fp8)
- [OpenAI gpt-oss 模型介绍](https://openai.com/index/introducing-gpt-oss/)
- [AITER PR #3428](https://github.com/ROCm/aiter/pull/3428)
- [AITER PR #3580](https://github.com/ROCm/aiter/pull/3580)
- [vLLM PR #44804](https://github.com/vllm-project/vllm/pull/44804)

## 基准测试免责声明

测量在 AMD Instinct™ MI355X 平台上按以下配置运行。

**硬件配置**

8× AMD Instinct™ MI355X GPU（gfx950），配 2× AMD EPYC™ 9575F 64 核处理器。

**软件配置**

Ubuntu 22.04.5 LTS，ROCm/HIP 运行时 7.2.53211，vLLM 0.23.1rc1.dev1120+g0f0f28b53，PyTorch 2.11.0+gitd0c8b1f，Transformers 5.13.1，Python 3.12.13，AITER 0.1.16，Triton 3.6.0。

结果仅适用于本文所述的硬件、软件、模型、请求形状、张量并行度和测量流程。服务器配置、固件、框架与 vLLM 版本、内核选择、时钟、驱动、优化或并发系统活动的差异都可能实质性改变性能。

## Footnotes

## Footnotes

1. Testing conducted by AMD as of July 2026 on a single 8-GPU AMD Instinct™ MI355X system serving gpt-oss-120b (W4A8). Results compare the optimized software stack with previously published AMD Instinct™ MI355X vLLM results, for the 32 of 56 test configurations that have a previously published result. The test configurations include tensor-parallel settings, concurrency levels, and prompt/request shapes. Performance improvements reflect a combination of vLLM, AITER, kernel, tuning, and software optimizations. System manufacturers may vary configurations, yielding different results. MI350-082. [↩](#user-content-fnref-1) [↩2](#user-content-fnref-1-2) [↩3](#user-content-fnref-1-3) [↩4](#user-content-fnref-1-4) [↩5](#user-content-fnref-1-5)
2. Based on detailed profiling and controlled validation testing conducted by AMD on the same AMD Instinct™ MI355X system. Analysis determined that the observed delay was attributable to host-side execution and synchronization effects rather than network or data-transfer bandwidth limitations. Reported cross-rank stagger reduction reflects a profiled-window synchronization metric, not an end-to-end application throughput measurement. Results may vary. MI350-087. [↩](#user-content-fnref-6) [↩2](#user-content-fnref-6-2)
3. Testing conducted by AMD as of May 2026 using a representative decode workload configuration (M=16). Measured kernel performance was 22.9 TFLOP/s. Arithmetic intensity was modeled at approximately 3.8 FLOP/byte for the W4A8 (MXFP4-weight/FP8-activation) path. Roofline analysis using the AMD Instinct™ MI355X peak HBM3E bandwidth specification of 8 TB/s indicated approximately 76% memory-bandwidth utilization. Results are derived from measured kernel execution times and modeled workload characteristics and are not based on direct HBM bandwidth-counter measurements. Results may vary. MI350-088. [↩](#user-content-fnref-7) [↩2](#user-content-fnref-7-2)
4. Testing conducted by AMD on a single 8-GPU AMD Instinct™ MI355X system using the amd/gpt-oss-120b-w-mxfp4-a-fp8 model and official vLLM serving harness. Results were measured across tensor-parallel configurations and serving workloads. Observed throughput and scaling efficiency depended on workload shape, concurrency level, and serving configuration. Results may vary. MI350-089. [↩](#user-content-fnref-8) [↩2](#user-content-fnref-8-2)
5. Testing conducted by AMD as of July 2026 on the system configuration shown, comparing the optimized software stack with previously published AMD Instinct™ MI355X vLLM results using the same GPU configuration and serving harness. Results are based on the best-performing configuration from a 56-configuration serving benchmark sweep. The reported 2.3×–2.4× throughput improvement reflects the highest result observed; aggregate benchmark results are reported separately in MI350-082. System manufacturers may vary configurations, yielding different results. MI350-083. [↩](#user-content-fnref-2) [↩2](#user-content-fnref-2-2)
6. Testing conducted by AMD as of July 2026 using identical evaluation settings for optimized and baseline serving configurations. Accuracy results of 0.9613 strict-match and 0.9606 flexible-extract (standard error 0.0053) showed no statistically significant accuracy regression under the tested conditions. Results may vary. MI350-086. [↩](#user-content-fnref-5)
