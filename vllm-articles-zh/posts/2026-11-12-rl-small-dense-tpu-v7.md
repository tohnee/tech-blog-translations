---
title: "强化学习：用 vLLM 在 TPU v7 上优化 0.6B 稠密模型"
title_en: "Reinforcement Learning: Optimizing 0.6B Dense Models on TPU v7 via vLLM"
date: 2026-11-12
source: https://vllm.ai/blog/2026-11-12-rl-small-dense-tpu-v7
crawled: 2026-12-22
translated: 2026-12-22
---

# 强化学习：用 vLLM 在 TPU v7 上优化 0.6B 稠密模型

> 原文：[Reinforcement Learning: Optimizing 0.6B Dense Models on TPU v7 via vLLM](https://vllm.ai/blog/2026-11-12-rl-small-dense-tpu-v7) · vLLM 博客

作者：Loki Chen、Yang Song、Hongye Xie、Ming Lei、Greg Rehm、Chongyang Bai、Dre Olgiati、Bob Kamma、Tej Choudhary、Hang Cui、Imed Zitouni、Hamed Firooz（Meta ASA）；Mingfu Liang、Kavosh Asadi、Yufei Li、Frank Shyu、Parish Aggarwal、Senthil Manickavelu、Xi Liu、Luke Simon（Meta Ranking AI Research）

[#reinforcement-learning](https://vllm.ai/blog/tags/reinforcement-learning)[#performance](https://vllm.ai/blog/tags/performance)[#hardware](https://vllm.ai/blog/tags/hardware)

*作者 —*
***ASA：**Loki Chen、Yang Song、Hongye Xie、Ming Lei、Greg Rehm、Chongyang Bai、Dre Olgiati、Bob Kamma、Tej Choudhary、Hang Cui、Imed Zitouni、Hamed Firooz。*
***Ranking AI Research：**Mingfu Liang、Kavosh Asadi、Yufei Li、Frank Shyu、Parish Aggarwal、Senthil Manickavelu、Xi Liu、Luke Simon。*

**要点**

- 在小稠密模型的 RL 中，解码调度、同步、注意力几何与 KV 缓存生命周期成为一阶瓶颈。
- 我们在开源 TPU 技术栈（vLLM、Tunix、MaxText 与 Pallas）上做了跨层协同设计并把改动上游化，Google Cloud TPU v7 上的开发者可以用已合并的 [tpu-recipes 配方](https://github.com/AI-Hypercomputer/tpu-recipes/pull/387)和[附录 B](#附录-b--如何复现)列出的标志达到 56 秒（约 183K tokens/s）的路径，而不必重做我们的上线工作。
- 完整的 rollout 到更新周期在 Google Cloud TPU v7 上快了 107×，从约 100 分钟降到约 56 秒，同时保留完整的 8,192-token 响应预算。

## 为什么小模型对研究很重要

生成式推理正在重塑排序与决策系统。GR2（Generative Reasoning Re-ranker）[[arXiv:2606.31984](https://arxiv.org/abs/2606.31984)] 等模型已经证明，生成式推理可以显著改善重排序质量。下一个问题是：*对大规模排序与决策系统而言，策略模型可以小到什么程度而不失去这种生成式推理能力？*

一个从更强教师蒸馏而来的 0.6B 稠密学生模型可以以低得多的延迟和成本服务，带来更广的流量覆盖、更快的模型刷新，以及每天更多的 RL 实验。这要求整个训练周期都足够快，而模型 FLOPs 只是其中一部分。在 0.6B 参数规模下，rollout 生成、同步与框架开销在墙钟时间中的占比越来越大。

由于 0.6B 模型每层的矩阵运算远少于前沿稠密或 MoE 模型，固定的系统开销（host 调度、同步与 KV 缓存生命周期）把瓶颈从 FLOPs 推向了协调。

## 研究挑战

![](https://vllm.ai/blog-assets/figures/2026-10-09-rl-small-dense-tpu-v7/why-small-dense-needs-co-design.webp)

我们在一个 64 芯片的 Google Cloud TPU v7（Ironwood）切片上为一个 6 亿参数模型跑 RL。这个模型的权重远少于通常驱动分布式训练工作的大型稠密与混合专家系统，而它的小尺寸让负载难以高效运行。

对大型稠密或 MoE 模型来说，每一层的矩阵计算量足够大，设备利用率往往取决于那些熟悉的问题：如何切分参数、搬运激活、路由专家、让大型矩阵单元保持忙碌。这些问题很难，但其成本随模型规模可见地增长。

小稠密模型改变了这个平衡。每台设备上有用的矩阵工作收缩了，但许多固定成本没有：

- host 仍在调度解码迭代；
- 每个 token 仍要穿过注意力栈；
- 每一层仍要启动或进入编译好的内核；
- 每个 rollout 步仍要更新并同步权重；
- 运行时仍要跟踪数千条序列及其停止条件；
- RL 周期仍包括奖励计算、训练、缓存失效与分布式编排。

模型越小，这些固定成本在每步中占的份额就越大。几毫秒的调度开销、一个过大的注意力计算块，或每次更新都重复的一次缓存分配，都可能压过我们希望 TPU v7 完成的工作。

因此，小稠密模型的 RL 是一个对协调敏感、拥有自己瓶颈的负载，它受益于硬件-软件-模型协同设计。

## 为什么协同设计很重要

![](https://vllm.ai/blog-assets/figures/2026-10-09-rl-small-dense-tpu-v7/co-design-rl-0p6b-dense.webp)

与任何分布式加速器栈一样，第一步是把基础配置参数（并行度、批次并发、mesh 形状与 HBM 上限）对齐到我们的负载几何，建立干净的基线。剩下的瓶颈藏在开源栈更深处，专属于长上下文、高并发、小模型且频繁 on-policy 权重同步的 RL。

随后我们剖析了完整 RL 周期，找出每个新瓶颈背后的机制，并沿 MaxText、Tunix、vLLM/tpu-inference、Pathways/XLA 与 Pallas 分三个阶段向下推进：配置调优；跨 XLA 设备循环、Pallas VMEM 流水线与 host-设备调度器的解码协同设计；以及对 host 侧开销、KV 缓存生命周期、训练注意力几何与 rollout 形状的全周期优化。配置调优在约 30K tokens/s 处触顶，解码协同设计把全批解码速率提高到约 130.5K tokens/s，最终配置在整个 rollout 上平均维持约 183K tokens/s。

整个过程中，我们保持模型、GRPO 配方、每步 completions 数与 8,192-token 响应上限固定（提示词上限改动过一次；见基准方法），并把快速路径上游化。多数是选用（opt-in）设置；附录 B 列出了最终配置使用的那些。

## 基准方法与数据集

由于 Meta 的广告排序与生成式推荐（GR）专有模型和用户交互日志不能公开，我们用公开数学推理提示词上的 Qwen3-0.6B 构建了一个开放、可复现的基准代理。它镜像了生产生成式排序的系统几何：一个不到十亿参数的稠密策略，跨数千个并发候选生成长多步推理轨迹（最长 8,192 token）。

我们的主打负载是 Qwen3-0.6B 组相对策略优化（GRPO）true-8K：256 个提示词 × 8 次生成（每个 rollout 2,048 条 completions）、最长 8,192 个生成 token、BF16、同步 on-policy 执行。上线与阶段 I–II 里程碑（至 299 s）在 NuminaMath 与 OpenMath 提示词上以 16,384-token 提示词上限（最大 24K 上下文）运行。自 88 秒里程碑起，运行使用 [OpenMathInstruct-2](https://huggingface.co/datasets/nvidia/OpenMathInstruct-2)（`train_1M`），提示词上限 4,096 token（上下文 12,288 token）。模型、GRPO 配方、每步 completions 数与 8,192-token 响应上限完全相同，两边真实提示词都很短（NuminaMath 约 170 token，OpenMathInstruct-2 平均 149 token），因此每步的生成工作量可比；更大的提示词上限主要是为每条序列预留更多 KV 容量。我们报告稳态的完整周期墙钟时间，不含编译、预热与检查点写入。我们在整个优化过程中跟踪 rollout 吞吐与全周期延迟，再用受控消融分离单个机制。

**指标定义。***步长时间*是一个完整 rollout 到更新周期的稳态墙钟时间（TensorBoard `perf/train/global_step_time`，取一次 20 步运行第 3 步及以后的中位数）；对最终配置，标题的 56 s 是其最快的稳态步（p10 55.7 s），中位数为 57.9 s。*解码吞吐（tokens/s）*只计生成（completion）token，不含预填充，并在整个 64 芯片切片上汇总。至 299 秒的里程碑上它是受控运行中测得的全批解码速率。88 秒里程碑与最终配置上，它是一个 rollout 的生成 token 数除以整个 rollout 阶段（68 s 内约 9.2M token；49.1 s 内约 9.0M token），其中包含低占用的长尾，因此是全批速率的保守下界。

**里程碑一览。**Rollout 主导着每一步。到 299 秒里程碑为止它占每步的 80–90%，因此那些行给出的是近似（~）阶段时间；88 秒与最终的分阶段数字来自逐阶段计时器。至 299 s 的各行使用 16K 提示词上限契约；88 秒与最终行使用 4K 提示词上限契约（见基准方法）。

| 里程碑 | 步长时间 | 解码吞吐 | Rollout | 其余全部 |
| --- | --- | --- | --- | --- |
| 未调优的上线 | ~6,000 s | ~4K tok/s | ~5,100 s | ~900 s |
| 配置与 mesh 调优 | 1,260 s | ~30K tok/s | ~1,070 s | ~190 s |
| 受控基线（共置、TP/DP 再平衡） | 616 s | ~30K tok/s | ~525 s | ~90 s |
| + Continue Decode | 369 s | ~64.9K tok/s | ~315 s | ~55 s |
| + RPA 块拆分 + EOS 检查间隔 | 299 s | ~130.5K tok/s | ~255 s | ~45 s |
| + 连续批解码、分片采样、奖励池、packing、GC 控制 | 88 s | ~135K tok/s | 68 s | 20 s（训练 8 s，权重同步 7 s） |
| 最终配置（TP1×DP128） | **56 s** 最快稳态步（p10 55.7 s）；20 步中位数 57.9 s | **~183K tok/s** | 49.1 s | 8.4 s |

在最终配置中，一次 rollout 生成约 9.0M token（2,048 条 completions × 平均约 4.4K completion 长度；27.8% 的 completions 触到 8,192-token 上限），阶段中位时间为 49.1 s 的 rollout 与 8.4 s 的训练、权重同步、奖励与缓存生命周期合计（rollout 占 85%）。

## 在 Google Cloud TPU v7 上优化

我们在一个 64 芯片的 Google Cloud TPU v7（4×4×4）切片上运行 true-8K 参考负载，使用 TP1×DP128 rollout 并行：128 个独立 vLLM 引擎，每台 TPU 设备一个（每芯片两个），各自持有完整的 0.6B 模型（BF16 下 1.2 GB）和全部八个 KV 头，请求经轮询（round-robin）数据并行路由分摊到各引擎。优化活动的早期我们使用 4 路张量并行来为 KV 缓存汇集 HBM；转向 TP1×DP128 的量化见阶段 III。完整的步包括：

- rollout 生成；
- 奖励计算与优势构造；
- MaxText 训练；
- 策略权重同步；
- KV 缓存与请求状态生命周期；
- 为下一个 rollout 做准备。

我们刻意从串行全批设计开始。它让策略归属、权重版本、缓存失效与计时边界变得显式。Pathways 管理多 host mesh 与内存中的转场，学习者与采样器在整个周期上共享 64 芯片资源。我们后来也搭建过一个异步 RL 原型，但把主要性能阶梯保留在串行路径上，以便计时边界保持显式，优化之间的比较也不用增加硬件。

下面所有里程碑都反映稳态步。为了把亚秒级的内核与运行时差异从集群拓扑方差中隔离出来，我们使用专属切片与同窗口对照。

### 阶段 I：对齐基础工作负载配置，建立合适的基线

我们最初未调优的上线（2,048 个同步 24K 上下文 rollout，尚未做 mesh 定尺寸或持续的设备侧解码）生成约 4K rollout tokens/s，即每个完整 RL 周期约 100 分钟。在改动任何运行时或内核代码之前，我们先调优现有栈的配置空间。

工作包括：

- 张量与数据并行 mesh 扫描；
- rollout 批大小与并发；
- 最大活跃序列数与 token 预算；
- HBM 分配与 host 内存上限；
- 提示词与响应几何；
- 采样器与训练器的资源平衡；
- Pathways JobSet 放置、编译、检查点与暂存行为。

第一阶段把解码吞吐从约 4K 提高到约 30K tokens/s（7.5×），把完整周期从约 100 分钟（6,000 s）缩短到 21 分钟（1,260 s，4.8×）。随后共置与 TP/DP host-mesh 再平衡建立了 616 秒的受控基线，我们进入栈的协同设计。

这些步骤把基础配置参数（mesh 拓扑、批次并发与 HBM 上限）对齐到 24K 上下文、2,048 rollout 的工作负载形状。缓慢的起点来自尚未针对这个负载形状调优的配置；修好它给了我们一个配置得当的基线，也暴露出真正的运行时瓶颈。

解码吞吐的改善远大于全周期延迟：全批解码速率只是 rollout 时间的一部分，预填充、host 返回与长 completions 的低占用长尾并没有随之加速。

### 阶段 II：跨栈解码协同设计，从 MaxText 与 vLLM 直到 XLA 与 Pallas

在约 30K tokens/s 处，配置扫描不再有收益。剖析显示 TPU v7 上的设备执行每个解码步只需几毫秒，而端到端 rollout 时间被 host-设备调度往返、Flax NNX 路径上 XLA 编译与 runner 的开销，以及 24K-token 上下文上 Pallas 内核流水线的停顿所主导。

阶段 II 的改动落在 tpu-inference 与 MaxText 中（PR 见本阶段末的表格），作用于这条执行路径：

MaxText → Tunix → vLLM/tpu-inference（Runner 与 Scheduler）→ Ragged Paged Attention（RPA v3）/Pallas → Pathways/XLA

这一阶段把稳态解码吞吐（2,048 个同步 rollout、每条序列最多 24K 上下文 token 的注意力）提高到约 130.5K tokens/s（30K 运行点的 4.35×），把受控阶梯中的全步延迟从 616 秒降到 299 秒。

#### 跨 Flax NNX、vLLM 与 XLA 编译多步设备解码循环

自回归解码在 token 之间是串行的，但对 0.6B 模型来说，每个 token 都重新进入 Python host 调度器太贵了：host-设备调度、请求状态簿记与 trace 序列化的固定成本超过了前向本身的矩阵计算。

vLLM 的 Continue Decode 把许多解码迭代搬进单个编译好的 XLA 设备循环，这需要改动 MaxText、Flax NNX 与 tpu-inference 编译和运行该循环的方式。我们修复了 `flax_nnx` 服务路径上的 `continue_decode`，并防止运行时丢弃 XLA 编译选项（[tpu-inference #3374](https://github.com/vllm-project/tpu-inference/pull/3374)），消除了编译好的线性层之间可变元数据状态的泄漏（[tpu-inference #3101](https://github.com/vllm-project/tpu-inference/pull/3101)），阻止 vLLM runner 把步填充到超过 `max_num_batched_tokens`（[tpu-inference #3466](https://github.com/vllm-project/tpu-inference/pull/3466)），并把每步请求 ID trace 序列化开销限制在 2,048 个并发 rollout 以内（[tpu-inference #3510](https://github.com/vllm-project/tpu-inference/pull/3510)）。

在受控的 MaxText 生产阶梯中，这条跨栈路径把 616 秒的干净步缩短到 369 秒，降幅 40.1%。

这个结果说明了时间去了哪里：小模型在等待运行时与编译器栈把不间断的设备工作交给 TPU v7 的 MXU。

#### 为 24K 上下文缓存拆分 RPA v3 的 KV 取数与计算块

host 调度被摊销之后，设备上的注意力内存搬运成为首要瓶颈。用 Pallas 编写的 Ragged Paged Attention v3（RPA v3）用双缓冲 VMEM 流水线把 HBM 到 VMEM 的 DMA 传输与 TensorCore 计算重叠。但它的默认启发式把 KV 取数块大小与计算块大小耦合为单一的整体值（约 16K token）。在我们的 24K 上下文 RL 负载上，16K 的计算块饿坏了 Pallas 双缓冲流水线：每个计算阶段都要等一大块 KV tile 传输完成，压低了 DMA 与 MXU 执行之间的流水线深度。

我们重构了内核接口，把 HBM 取数几何与 VMEM 计算分块在解码、预填充与混合路径上解耦（[tpu-inference #3102](https://github.com/vllm-project/tpu-inference/pull/3102)），并把这些内核控制一路接到 tpu-inference 的 MaxText 服务桥（[tpu-inference #3395](https://github.com/vllm-project/tpu-inference/pull/3395)）与 MaxText RL 训练器配置（[MaxText #5100](https://github.com/AI-Hypercomputer/maxtext/pull/5100)）。保留 16,384-token 的 HBM 取数块以最大化突发 DMA 带宽，同时把执行切成 4,096-token 的 VMEM 计算块，恢复了深度的 DMA/MXU 重叠，把解码吞吐从 64,929 提升到 96,273 tokens/s（+48%）。

内核的默认启发式无从知晓这个负载的块几何；把块大小暴露为设置让我们得以匹配它。

上面的拆分是在 4 路张量并行下测量的。在最终的 TP1×DP128 配置中每颗芯片持有全部八个 KV 头，因此 tile 重新调为 2,048-token 的解码块（`RPA_V3_DECODE_BLOCK_SIZES=1,2048,1,2048`，预填充与混合路径有相应覆盖；见附录 B）：TP1 下 4,096-token 的解码 tile 更慢，8,192-token 的 tile 超出 VMEM。

#### 在融合解码循环内降低 EOS 检查频率

即便在融合的设备循环内部，Continue Decode 仍要在每个 token 步上执行一次设备上的归约（任一序列命中 EOS）并评估提前退出条件。在 2,048 个并发 rollout 下，这个逐 token 的归约在编译好的循环里制造了不必要的同步屏障。

我们修改了编译循环，在检查关闭时跳过每步的设备侧 EOS 归约（[tpu-inference #3509](https://github.com/vllm-project/tpu-inference/pull/3509)），并暴露节奏控制以在设备执行与 host 调度之间取得平衡（[tpu-inference #3174](https://github.com/vllm-project/tpu-inference/pull/3174)），同时用逐序列掩码保持真实的 EOS 边界。

间隔是一个权衡：每步检查带来设备侧同步开销，而每 32 步检查又推迟了回到 vLLM host 调度器去淘汰已完成序列、释放批次槽位的时机。8 步的间隔在不受打断的 XLA 循环执行与及时的调度器回收之间取得了平衡。它与 RPA 块拆分一起，把步长从 369 秒带到 299 秒的 true-8K 里程碑；我们没有为两者各自保留单独的步长测量。

在最终配置中我们完全关闭了循环内 EOS 检查（`CONTINUE_DECODE_EOS_CHECK_INTERVAL=0`），转而把融合循环拉长到每 512 个解码步才返回一次 host 调度器（`max_decode_steps=512`）；逐序列掩码仍保持每个 EOS 边界（见阶段 III 的连续批解码窗口）。

阶段 II 一览：

| 机制 | PR | 实测影响 |
| --- | --- | --- |
| Continue Decode（编译好的 XLA 解码循环） | tpu-inference [#2507](https://github.com/vllm-project/tpu-inference/pull/2507)、[#3374](https://github.com/vllm-project/tpu-inference/pull/3374)、[#3101](https://github.com/vllm-project/tpu-inference/pull/3101)、[#3466](https://github.com/vllm-project/tpu-inference/pull/3466)、[#3510](https://github.com/vllm-project/tpu-inference/pull/3510) | 616 s → 369 s 每步（−40.1%） |
| RPA v3 HBM 取数 / VMEM 计算拆分 | tpu-inference [#3102](https://github.com/vllm-project/tpu-inference/pull/3102)、[#3395](https://github.com/vllm-project/tpu-inference/pull/3395)；MaxText [#5100](https://github.com/AI-Hypercomputer/maxtext/pull/5100) | 64.9K → 96.3K 解码 tok/s（+48%） |
| EOS 检查间隔（8 步） | tpu-inference [#3068](https://github.com/vllm-project/tpu-inference/pull/3068)、[#3174](https://github.com/vllm-project/tpu-inference/pull/3174)、[#3509](https://github.com/vllm-project/tpu-inference/pull/3509) | 369 s → 299 s，与 RPA 拆分合计 |

![](https://vllm.ai/blog-assets/figures/2026-10-09-rl-small-dense-tpu-v7/decode-co-design.svg)

### 阶段 III：优化整个 RL 周期

解码达到 130.5K tokens/s 之后，其他成本决定了步长：299 秒的步大部分仍是 rollout，被低占用长尾拉长，其余花在 KV 缓存重分配与权重同步、host 侧奖励/去 token 化/GC 开销，以及训练注意力内核上。

阶段 III 分两个阶段。第一阶段在 8 月底把步长从 299 秒降到 88 秒（rollout 68 s、训练 8 s、权重同步 7 s）。rollout 侧，一个连续批解码窗口让融合循环保持满载——已完成的序列作为惰性掩码槽位退役，而不是在 EOS 上退出——词表分片采样移除了每个解码迭代中的全词表 logits all-gather（每个数据并行 rank 约 78 MB）与 top-k/top-p 扫描。rollout 路径之外，实测每步约 30 s 的串行奖励打分移进了进程池，序列 packing 与可配置的垃圾回收缩短了训练与 host 时间。这一阶段内各项改动的贡献没有单独隔离。转向 4K 提示词上限也发生在这里（见基准方法）。KV 持久化、更快的权重同步与去 token 化、Splash Attention 重调，以及最终的 rollout 配置，随后把步长从 88 秒带到 56 秒。

#### 把逻辑缓存失效与物理分配分离

每个 RL 步都会改变策略权重。旧策略下算出的 KV 值绝不能被新策略看到。保守的生命周期会重置前缀缓存、删除物理 KV 分配、同步权重、再重新分配缓存。

我们观察到，重置前缀映射已经让每个旧块在逻辑上不可达。只要 HBM 余量允许，物理分配就可以在权重更新之后安全保留，即使其内容已经失效。下一个 rollout 会先重新预填充并覆盖这些块，再读取它们。

在更早的 TP4 栈上，一条选用的 KV 持久化路径把实测的准备阶段从约 37 秒降到 3 秒。在最终配置上，打开它（`free_kv_cache_during_weight_sync=false`）仍把 20 步中位数从 60.3 s 挪到 57.9 s。权重同步展开（[Tunix #2232](https://github.com/google/tunix/pull/2232)）与去 token 化、log-prob 提取同解码的重叠（[Tunix #2233](https://github.com/google/tunix/pull/2233)）与 KV 持久化一起落在 88 → 56 s 阶段。奖励进程池（[Tunix #1904](https://github.com/google/tunix/pull/1904)、[MaxText #5255](https://github.com/AI-Hypercomputer/maxtext/pull/5255)）与可配置垃圾回收（[Tunix #2086](https://github.com/google/tunix/pull/2086)、[MaxText #5236](https://github.com/AI-Hypercomputer/maxtext/pull/5236)）落得更早，在 299 → 88 s 阶段。

[公开实现](https://github.com/google/tunix/pull/2231)默认关闭，需要两个安全条件：每次策略更新都必须重置前缀映射，且权重重分片不能依赖释放缓存分配来腾出 HBM 余量。

#### 为训练形状重调 Splash Attention

训练占 88 秒步中的 8 s。在 299 → 88 s 阶段启用 RL 序列 packing（[MaxText #5100](https://github.com/AI-Hypercomputer/maxtext/pull/5100)）之后，我们把训练切到 flash attention，并为生产序列几何重调 Splash Attention 块大小，作为 MaxText 配置覆盖写在 RL 训练器命令行上：

```
attention='flash' \
  sa_block_q=1024 sa_block_q_dkv=1024 sa_block_q_dq=1024 \
  sa_block_kv=2048 sa_block_kv_compute=2048 \
  sa_block_kv_dkv=2048 sa_block_kv_dkv_compute=2048 sa_block_kv_dq=2048 \
  sa_use_base2_exp=false
```

在同窗口对照中，这次重调每步节省约 2 秒。

#### 最终 rollout 配置

下表列出 88 → 56 s 阶段的其余改动。一部分收益随软件本身到来：把 88 秒启动器原样跑在以上游 head 构建的镜像上（包含 Tunix #2232、#2233、#2309 与 MaxText #5235），在第二个集群上测得 74 s，再在该镜像上做启动器调优走完剩下的路；集群间差异没有分离。除非某行另有说明，每项改动都是针对更早镜像上的同窗口对照测量，未在最终镜像上重测。KV 持久化一行是在最终配置上测量的。

| 改动 | 效果 |
| --- | --- |
| `max_decode_steps` 128 → 512（每次返回 host 的融合解码步数） | rollout 减少约 4 s（128 → 256：约 1.6 s；256 → 512：约 2.6 s） |
| TP4 → TP1×DP128，配轮询 DP 路由 | 每步约 1 s（两对受控实验 −1.3 s 与 −0.9 s）；默认的最少负载路由在 DP128 下每步多花约 35 s |
| 训练的 flash attention 与 Splash 块大小 | 每步约 2 s |
| 权重更新间 KV 持久化 | 60.3 s → 57.9 s 20 步中位数 |
| 奖励 worker（`reward_num_workers=32`、`math_verify_num_procs=64`） | 小 |
| 权重同步展开与去 token 化重叠（[Tunix #2232](https://github.com/google/tunix/pull/2232)、[#2233](https://github.com/google/tunix/pull/2233)） | 未单独隔离 |

![](https://vllm.ai/blog-assets/figures/2026-10-09-rl-small-dense-tpu-v7/bottleneck-migration.webp)

## 什么没有奏效

这次优化也产生了若干负面结果。我们把它们写出来，是因为它们阻止了貌似合理却错误的解释变成路线图承诺。

### 权重与 KV 字节数削减几乎没有加速解码

我们验证了一条仅权重的 INT8 路径，没有观察到有意义的解码改善。对长上下文的 0.6B 模型来说，模型权重只是数据搬运与固定执行成本的一小部分。

我们还通过检查缓存容量翻倍验证了一条 FP8 KV 缓存路径。延迟收益远小于按带宽等比的速度提升。这排除了一种假设：在这个运行点上，解码时间依赖的不只是 HBM 字节。调度、融合、每次迭代的固定成本与其他内核一起构成了一道地板，单靠削减字节无法消除。

量化在权重或 KV 流量占主导时最有帮助，而当另一条 roofline 控制负载时帮助甚微。

### 共享前缀级联注意力在生产规模下没有净收益

同一提示词的八次生成看似显式共享前缀注意力的理想案例。早期原型相对朴素的 JAX 基线很有希望。但与生产规模下真实的流水线化 RPA 内核相比，优势急剧下降。组合式前缀/后缀级联没有测得净收益，因为现成的分页注意力路径已经从共享物理页中获益良多，额外的调用与合并开销吃掉了剩余的机会。

这个负面结果省下了一个更大的内核项目。它也强化了一条基准准则：要在生产镜像上、以生产批次大小与生产内核比较，因为数学上等价的参考实现（这里的朴素 JAX 基线）会高估收益。

### 更大的训练 microbatch 没有缩短训练

内存调优之后可以装下更大的训练 microbatch，但梯度累积循环减半并没有减少总训练 FLOPs。步长保持平坦。类似地，更轻的重计算（rematerialization）腾出了 HBM，却没有缩短受计算限制的训练路径。

### 更短的响应上限收益递减

把响应上限从 8,192 降到 6,144 去掉了大块低占用长尾，达到约 56 秒，但它改变了 RL 配方，因此仍是单独的候选。进一步降到 5,120 没有带来可靠的额外收益。到那时，训练与准备时间构成了地板。

这是在最终 Splash 与 rollout 改动之前的栈上做的独立实验。后来的 Splash、KV 持久化、权重同步与最终 rollout 改动在保留 true 8,192-token 上限的同时达到了大致相同的延迟；本文的每一个标题数字都使用完整的 8,192-token 上限。

## 我们的优化循环

性能曲线来自重复同一个工程循环：

- 度量完整周期。孤立的 tokens/s 有用，但决策指标是 rollout 到更新的时间。
- 剖析当前的胜者。每次成功的优化都会改变阶段占比。
- 提出机制假设。我们追问是哪种具体的同步、分配、块形状或数据搬运制造了墙钟时间。
- 尽可能一次只改一个机制；有风险的路径用环境变量门控并默认关闭。在 299 → 88 s 阶段，若干改动一起落地，没有单独隔离。
- 使用专属切片或同窗口对照。集群放置与争用可能淹没小的差异。
- 验证语义。EOS 边界、策略版本、token/log-prob 对齐、有限损失、缓存失效与奖励行为都是性能测试的一部分。
- 存下负面结果。一个关闭了大型工程分支的零结果也被视为成功的实验。
- 再次剖析。下一个瓶颈很少是上一轮里重要的那个。

保留与放弃的改动：

| 改动 | 结局 |
| --- | --- |
| Continue Decode（编译好的 XLA 解码循环） | 采用：616 s → 369 s |
| RPA v3 块大小覆盖 | 采用：TP4 下解码 tok/s +48%；TP1 下 2K 解码块 |
| 8 步的 EOS 检查间隔 | 被取代：阶段 II 与 RPA 拆分一起 369 s → 299 s；最终配置关闭检查（`CONTINUE_DECODE_EOS_CHECK_INTERVAL=0`）并每 512 个解码步返回一次 host |
| 权重更新间 KV 持久化 | 采用：更早的 TP4 栈上准备 ~37 s → 3 s；最终配置上 60.3 s → 57.9 s |
| 进程池中的奖励打分 | 采用（299 → 88 s 阶段）：串行打分实测约 30 s/步；节省未单独隔离 |
| 连续批解码窗口；词表分片采样 | 用于 299 → 88 s 阶段（贡献未单独隔离）；最终配置跑在上游代码上，解码窗口由 `CONTINUE_DECODE_EOS_CHECK_INTERVAL=0` 覆盖，分片采样尚待上游化 |
| 序列 packing；flash/Splash 重调 | 采用：Splash 重调每步约 2 s |
| 512 步解码循环；轮询路由的 TP1×DP128 | 采用：每步约 4 s 与约 1 s |
| 仅权重 INT8 | 未采用：解码无有意义的收益 |
| FP8 KV 缓存 | 未采用：容量 2×，延迟收益小 |
| 组合式前缀/后缀级联注意力 | 未采用：生产规模下无净收益 |
| 更大的训练 microbatch | 未采用：步长持平 |
| 更短的响应上限（8,192 → 6,144，再 5,120） | 未采用：6,144 在更早的栈上达到约 56 s 但改变 RL 配方；5,120 无可靠的进一步收益 |

## 当系统优化暴露出学习瓶颈

56 秒的结果是在没有 SFT 热启动的情况下从原始 0.6B 检查点跑 RL，这对系统一侧是压力测试：2,048 条 completions 中 27.8% 触到 8,192-token 上限，平均 completion 长度约 4.4K token。经 SFT 热启动的策略会收敛到更简洁的推理轨迹，因此它们的训练周期比这里测量的步更快（最快 56 s，中位 57.9 s）。

把轻量的格式与任务 SFT 热启动、奖励塑形与 on-policy RL 后训练（GRPO / 解耦裁剪与动态采样策略优化，DAPO）结合起来，能教会紧凑的策略以更短的平均 completion 长度解决推理与排序任务，这叠加在系统加速之上。

更短的 completions 也缩短 rollout——它在最终配置中占每步的 85%——于是在 RL 后训练中，策略的行为本身就是硬件所见负载的一部分。

## 接下来

接下来，我们计划在 Google Cloud TPU v7 上的 vLLM、Tunix 与 MaxText 中做这些事：

- 把多阶段 SFT + RL（GRPO/DAPO）配方扩展到更广的生成式排序与推理模型家族；
- 自动调优 Pallas RPA v3 与 Splash Attention 启发式，让 DMA/计算块大小与布局根据模型和上下文形状自动选择；
- 上游化重放精确的分片采样，为大规模多 host RL 评估提供确定性与可复现性；
- 扩展到 128 芯片（4×4×8）及更大的 TPU v7 切片，获得更高的 rollout 并发与解码吞吐；
- 带严格策略版本与行为 log-prob 保证的异步与智能体 RL（AgenticAsync）；
- 多程序多数据（MPMD）分离式 rollout 与训练，在专属 TPU 子 mesh 之间重叠生成与学习者更新。

我们计划把这些也上游化，让它们同样无需自定义补丁即可运行。

## 结论

项目开始于一个看似容易运行的小稠密模型，和一个耗时约 100 分钟的完整 RL 周期。

配置与 mesh 调优带来了解码吞吐的第一个 7.5×。tpu-inference（包括 Pallas RPA v3 内核）与 MaxText 中的解码路径改动把步长从 616 s 降到 299 s。rollout 侧的连续批解码窗口与词表分片采样，加上奖励进程池、序列 packing 与 GC 控制，把它带到 88 s。KV 持久化、权重同步与去 token 化改动、Splash 重调与 TP1×DP128 rollout 把它带到 56 s。

在 Google Cloud TPU v7 的整个项目中，解码吞吐从约 4K 提升到约 183K tokens/s（终值是整个 rollout 的平均，因此这是一个保守的对比），端到端周期时间从约 100 分钟降到约 56 秒。这大约是 46× 的吞吐提升和 107× 的全周期加速。

附录 A 中的全部运行时、训练器与内核 PR 都已合并进 tpu-inference、Tunix 与 MaxText，而带附录 B 标志的 [tpu-recipes 配方](https://github.com/AI-Hypercomputer/tpu-recipes/pull/387)可复现 56 秒（约 183K tokens/s）的配置。

## 致谢

我们感谢 Tianyu Gu（@gutianyu-google）、Alisa Chen、Pysith Vanuptikul、Summer Yang、Hossein Sarshar、Jianting Cao、Weiren Yu 以及 Google Cloud TPU、vLLM、Tunix 与 MaxText 工程团队在协同设计并上游化这些优化中的密切合作。

## 附录 A —— 已合并上游的 PR

下面的 23 个 PR 全部合并上游（最后一个在 2026 年 9 月 21 日），横跨本次优化活动中的 **vllm-project/tpu-inference**、**google/tunix** 与 **AI-Hypercomputer/maxtext**：

**vLLM / tpu-inference —— 已合并 10 个 PR**

- [#2507](https://github.com/vllm-project/tpu-inference/pull/2507) continuous decoding
- [#3068](https://github.com/vllm-project/tpu-inference/pull/3068) continuous decoding EOS
- [#3101](https://github.com/vllm-project/tpu-inference/pull/3101) fix(linear): mutable default kernel\_metadata/bias\_metadata dicts leak state
- [#3102](https://github.com/vllm-project/tpu-inference/pull/3102) feat(rpa-v3): env override for decode/prefill/mixed block sizes
- [#3174](https://github.com/vllm-project/tpu-inference/pull/3174) feat(continue\_decode): env-gated EOS-check interval for the fused decode loop
- [#3374](https://github.com/vllm-project/tpu-inference/pull/3374) Fix continue\_decode on the flax\_nnx path and stop dropping compile options
- [#3395](https://github.com/vllm-project/tpu-inference/pull/3395) Forward RPA v3 block-size overrides on the MaxText serving path
- [#3466](https://github.com/vllm-project/tpu-inference/pull/3466) [Runner] Never pad a step past max\_num\_batched\_tokens
- [#3509](https://github.com/vllm-project/tpu-inference/pull/3509) [continue\_decode] Skip the per-step EOS reduction when the EOS check is off
- [#3510](https://github.com/vllm-project/tpu-inference/pull/3510) [Runner] Cap the request ids attached to the execute\_model trace annotation

**Tunix —— 已合并 7 个 PR**

- [#1904](https://github.com/google/tunix/pull/1904) Add optional process-pool evaluation of reward functions
- [#2086](https://github.com/google/tunix/pull/2086) Make the per-step gc.collect() in RLEngine configurable
- [#2088](https://github.com/google/tunix/pull/2088) Disable the profiler on an empty profiling window instead of raising
- [#2231](https://github.com/google/tunix/pull/2231) Make freeing the vLLM KV cache around the weight sync optional
- [#2232](https://github.com/google/tunix/pull/2232) Unroll scanned layers with one jitted call per parameter in the weight sync
- [#2233](https://github.com/google/tunix/pull/2233) Overlap detokenization and logprob extraction with decode in VllmSampler
- [#2309](https://github.com/google/tunix/pull/2309) Fix packed-row conversion failing on TPU/GPU with copy=False

**MaxText —— 已合并 6 个 PR**

- [#5100](https://github.com/AI-Hypercomputer/maxtext/pull/5100) Add RL sequence-packing and vLLM block-size knobs
- [#5235](https://github.com/AI-Hypercomputer/maxtext/pull/5235) Make extract\_answer linear in the response length
- [#5236](https://github.com/AI-Hypercomputer/maxtext/pull/5236) Plumb tunix gc\_collect\_after\_weight\_sync into the RL trainer
- [#5255](https://github.com/AI-Hypercomputer/maxtext/pull/5255) Plumb tunix reward\_num\_workers into the RL trainer with a picklable reward wrapper
- [#5270](https://github.com/AI-Hypercomputer/maxtext/pull/5270) Restore needs\_layout\_passes=False on the SC ragged\_gather\_reduce v2 kernel (fixes TPU unit tests on main)
- [#5289](https://github.com/AI-Hypercomputer/maxtext/pull/5289) Add free\_kv\_cache\_during\_weight\_sync to the RL config and forward it to tunix

若干优化同时需要运行时改动与训练器配置：奖励 worker（Tunix #1904 / MaxText #5255）、GC 控制（#2086 / #5236）与 KV 缓存生命周期（#2231 / #5289）。

## 附录 B —— 如何复现

**配方。**56 秒配置作为已合并配方发布在 [AI-Hypercomputer/tpu-recipes#387](https://github.com/AI-Hypercomputer/tpu-recipes/pull/387)（[README](https://github.com/AI-Hypercomputer/tpu-recipes/blob/main/rl/ironwood/qwen3-0.6b-grpo/math-bf16-tpu7x-4x4x4/k8s/README.md)）：一个面向单个 tpu7x 4×4×4 切片的 Pathways JobSet 清单、带依赖固定的镜像构建、检查点转换，以及一个步长读取器。它不使用源码补丁，因为这个数字背后的一切都已合并上游，其验证运行测得 56.94 s 的中位步长（p10 55.2 s，n = 18）。下面的设置与之匹配。

**软件。**全部 23 个 PR 都包含在 [MaxText v0.2.6](https://github.com/AI-Hypercomputer/maxtext/releases/tag/maxtext-v0.2.6) 中，连同它固定的后训练依赖：Tunix [`385551df`](https://github.com/google/tunix/commit/385551df4643ee3ac3205e813a93c2ff217dffa5)、tpu-inference [`73d7342d`](https://github.com/vllm-project/tpu-inference/commit/73d7342da057ecc4d4f453df85cb036976701efd)、vLLM [`5df63a72`](https://github.com/vllm-project/vllm/commit/5df63a7203cdb9328d824a27b682e77c7b9928be)、JAX/jaxlib 0.11.0 与 libtpu 0.0.44。本文数字测自包含相同改动的更早构建（MaxText `78aa1555`、Tunix `28ad56f7`、tpu-inference `1224e9fb`、vLLM `51da0ca6`、JAX 0.11.0、libtpu 0.0.44、Python 3.12）。

**硬件。**一个 Google Cloud TPU v7 4×4×4 切片（64 芯片、16 host），由 Pathways 管理多 host mesh。

**负载。**Qwen3-0.6B、[OpenMathInstruct-2](https://huggingface.co/datasets/nvidia/OpenMathInstruct-2) `train_1M`、每步 256 个提示词 × 8 次生成的 GRPO、一次 20 步运行，步长取第 3 步及以后的中位数。

**环境变量**（tpu-inference）：

```
export RPA_V3_DECODE_BLOCK_SIZES="1,2048,1,2048"
export RPA_V3_MIXED_BLOCK_SIZES="512,1024,256,512"
export RPA_V3_PREFILL_BLOCK_SIZES="512,1024,256,512"
export CONTINUE_DECODE_EOS_CHECK_INTERVAL="0"
export DP_SCHED_ROUTING=round_robin
```

**MaxText RL 训练器命令**，在 MaxText 仓库根目录运行（用 `load_parameters_path=...` 加上你的检查点路径）：

```
PYTHONPATH=src python3 -m maxtext.trainers.post_train.rl.train_rl src/maxtext/configs/post_train/rl.yml \
  model_name=qwen3-0.6b tokenizer_path=Qwen/Qwen3-0.6B \
  dataset_name=nvidia/OpenMathInstruct-2 train_split=train_1M \
  hf_train_files='hf://datasets/nvidia/OpenMathInstruct-2/data/train_1M-*.parquet' \
  batch_size=256 rl.num_generations=8 \
  rl.grpo_beta=0.0 rl.grpo_epsilon=0.2 rl.epsilon_high=0.28 learning_rate=1e-6 \
  max_prefill_predict_length=4096 max_target_length=12288 kv_cache_buffer=4352 \
  decode_sampling_temperature=0.8 decode_sampling_top_k=50 decode_sampling_nucleus_p=0.95 \
  rollout_data_parallelism=128 rollout_tensor_parallelism=1 \
  max_num_seqs=256 max_num_batched_tokens=33280 hbm_utilization_vllm=0.3 \
  vllm_block_size=128 enable_prefix_caching=false async_scheduling=False \
  vllm_additional_config='{"enable_continue_decode": true, "max_decode_steps": 512}' \
  max_seq_token_per_tpu=12288 train_micro_batch_size=32 \
  free_kv_cache_during_weight_sync=false gc_collect_after_weight_sync=false \
  reward_num_workers=32 math_verify_num_procs=64 \
  attention=flash \
  sa_block_q=1024 sa_block_q_dkv=1024 sa_block_q_dq=1024 \
  sa_block_kv=2048 sa_block_kv_compute=2048 \
  sa_block_kv_dkv=2048 sa_block_kv_dkv_compute=2048 sa_block_kv_dq=2048 \
  sa_use_base2_exp=false
```

启用 Continue Decode 时请保持 `async_scheduling=False`，因为融合设备循环路径需要同步的 host 调度。

