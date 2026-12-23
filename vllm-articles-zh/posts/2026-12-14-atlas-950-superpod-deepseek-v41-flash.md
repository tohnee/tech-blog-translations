---
title: "用 vLLM Ascend 在 Atlas 950 SuperPoD 上服务 DeepSeek-V4.1-Flash"
title_en: "Serving DeepSeek-V4.1-Flash on Atlas 950 SuperPoD with vLLM Ascend"
date: 2026-12-14
source: https://vllm.ai/blog/2026-12-14-atlas-950-superpod-deepseek-v41-flash
crawled: 2026-12-22
translated: 2026-12-22
---

# 用 vLLM Ascend 在 Atlas 950 SuperPoD 上服务 DeepSeek-V4.1-Flash

> 原文：[Serving DeepSeek-V4.1-Flash on Atlas 950 SuperPoD with vLLM Ascend](https://vllm.ai/blog/2026-12-14-atlas-950-superpod-deepseek-v41-flash) · vLLM 博客

作者：vLLM 昇腾团队

[#hardware](https://vllm.ai/blog/tags/hardware)[#performance](https://vllm.ai/blog/tags/performance)[#models](https://vllm.ai/blog/tags/models)

我们用 vLLM Ascend 在 64 NPU 的 Atlas 950 SuperPoD 配置上评估了 DeepSeek-V4.1-Flash 解码。128K/1K 基准覆盖六个 batch 大小。我们还测量了解码从 DEP8 到 DEP64 的扩展性，并考察了塑造这些结果的框架、MegaMoE 与硬件选择。

## Atlas 950 SuperPoD 上的解码性能

图 1 展示了 Atlas 950 SuperPoD 上 DEP64 的实测解码工作点。每个标记代表一种每 NPU batch 大小。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/atlas-950-superpod-deepseek-v41-flash.html?figure=1)

**图 1.** vLLM-Ascend 在 128K/1K 工作负载上的测量（W4A4 路径），并附官方 DeepInfer 点作参考。

Show tableHide table

| 每 NPU batch | vLLM-Ascend W4A4 tok/s/user | vLLM-Ascend W4A4 输出 tok/s/NPU | DeepInfer tok/s/user | DeepInfer 输出 tok/s/NPU |
| --- | --- | --- | --- | --- |
| 8 | 319.88 | 2,559.02 | 332 | 2,660 |
| 16 | 276.31 | 4,420.92 | 295 | 4,730 |
| 32 | 206.40 | 6,604.65 | 213 | 6,810 |
| 64 | 132.96 | 8,509.57 | 131 | 8,390 |
| 128 | 77.84 | 9,964.15 | 71.3 | 9,130 |
| 256 | 43.21 | 11,062.70 | 38.8 | 9,940 |

DeepInfer 数值是从[官方解码图](https://github.com/deepseek-ai/DeepInfer/blob/main/doc/images/decode_pareto_ascend.png)上读取的大致坐标。

### 测量设置

我们用 **vLLM-Ascend** 运行 DeepSeek-V4.1-Flash 解码基准，在八个节点的 64 个 NPU 上使用 **DEP64**。这里 DEP64 指 **DP64 加 EP64 和 TP1**。目标模型有 384 个路由专家，每 rank 一个副本，即每 NPU 七个物理专家。128K/1K 工作负载使用 **131,072 token** 的逻辑输入长度（Mock KV）和每请求 **1,024 token** 的输出长度。DSpark 每步提出三个草稿 token，合成接受长度为 3.25。

六个 batch 大小都在稳态下评估：全部 64 个 rank 以目标 batch 大小运行，没有排队请求。我们把输出吞吐报告为每 NPU 每秒生成的 token 数，并用每 NPU 吞吐除以每 NPU batch 大小得出等效的每用户速度。

## 用更宽的专家并行扩展解码

在 **128K 输入的宽 EP 基准**、**每 NPU 32 个并发请求**下，**vLLM-Ascend** 在 DEP64 达到 **6,604.65 输出 tok/s/NPU**，从 DEP8 的 **3,409.63** 提升（测试配置范围内 **+93.7%**）。同一范围内，平均解码步从 **30.13 ms 降至 15.80 ms**。四个配置都使用强制均衡路由、每 NPU 一个冗余目标专家，以及三个草稿 token、合成接受长度 3.25 的 DSpark。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/atlas-950-superpod-deepseek-v41-flash.html?figure=2)

**图 2.** EP8 到 EP64 各阶段的平均解码步耗时分解，每根柱上方标注每 NPU 输出吞吐。

Show tableHide table

| 解码配置 | 并发请求数 | 每 NPU 目标专家数 | Engram 放置 | 输出 tok/s/NPU | 平均步长（ms） | 目标 MegaMoE（ms/步） |
| --- | --- | --- | --- | --- | --- | --- |
| DEP8 | 256 | 49 | CPU 卸载 | 3,409.63 | 30.13 | 18.16 |
| DEP16 | 512 | 25 | HBM | 4,738.41 | 21.46 | 10.45 |
| DEP32 | 1,024 | 13 | HBM | 5,988.60 | 17.32 | 6.69 |
| DEP64 | 2,048 | 7 | HBM | 6,604.65 | 15.80 | 5.06 |

### 更宽的 EP 在哪里省时间

更宽的 EP 组把目标模型的 384 个路由专家摊到更多设备上。每 NPU 一个冗余专家时，本地专家数从 **EP8 的 49 个**降至 **EP16 的 25 个**、**EP32 的 13 个**和 **EP64 的 7 个**。目标 MegaMoE 每步耗时从 **18.16 ms** 降至 **5.06 ms**。

EP8 对 Engram 使用 CPU 卸载。从 EP16 到 EP64，Engram 保持在 HBM 中。在这些 HBM 配置中，EP64 的每 NPU 吞吐高 **39.4%**，平均步长短 **5.66 ms**。目标 MegaMoE 耗时下降 **5.39 ms**，约占净步时降幅的 **95%**。目标模型其余部分保持在每步约 8 ms（**EP16 为 8.17 ms**，**EP64 为 8.22 ms**）。

### DEP64 带来了什么

从 DEP32 到 DEP64，在相同每 NPU batch 大小下总并发翻倍，从 **1,024 增至 2,048 个请求**。每 NPU 输出吞吐上升 **10.29%**，平均步长从 **17.32 ms 降至 15.80 ms**。这一步的吞吐增幅小于 EP16 到 EP32 观察到的 **26.4%**。到 EP64 时，目标 MegaMoE 每步 **5.06 ms**，目标模型其余部分 **8.22 ms**，整个步中留给进一步 MoE 优化去压缩的空间已经不多。

## 面向解码的框架优化

### 降低注意力元数据开销

我们每 batch 只计算一次请求边界和逻辑窗口位置，并在各 KV 缓存组之间共享。对兼容的缓存组，我们用两个批量内核取代一串小启动，一个用于槽位映射，一个用于滑动窗口索引。我们还在同一 graph 形状的各次重放之间复用预分配缓冲的视图。

元数据优化减少了主机侧停顿，在**每 DP rank 8 个请求**时把中位解码步延迟削减 **20%**，在高吞吐服务中**每步节省超过 400 µs**。

我们还把索引器元数据准备捕获到解码 graph 内部的另一条流上。它在一批输入就绪后启动，与主流上更早的模型层并行运行。graph 在前向传播后段索引器需要结果时同步两条流。

![KV 缓存组之间共享注意力元数据，并在单独的 graph 流上准备](https://vllm.ai/blog-assets/figures/atlas-950-superpod-deepseek-v41-flash/framework-attention-metadata.png)

KV 缓存组之间共享注意力元数据，并在单独的 graph 流上准备

**图 3.** 兼容的 KV 缓存组共享元数据并使用两个批量内核。索引器元数据准备与更早的模型层并行运行，在索引器消费结果之前有一个 graph 依赖。

### 绑定 CPU 线程以加速宽 EP 解码

更短的解码步让主机准备和提交下一批的时间更少。在宽 EP 下，一个 rank 的迟到提交会让其他 rank 在下一次专家交换处等待。我们把每个 rank 的 EngineCore 和 worker 绑定到其 NPU 本地 NUMA 节点上的专用 CPU 池。把这些线程留在同一个池里限制了 CPU 迁移，有助于减少内核提交抖动。给服务器上每个 rank 独立的池也降低了 rank 之间的 CPU 争用。

在每个 rank 内部，我们把调度和内核启动与运行时杂务分开。在典型的小 batch 配置中，EngineCore 和 worker 共享**五个逻辑 CPU** 处理请求调度、batch 准备和内核启动，而 worker 的 ACL、release 和 runtime recycle 线程各自运行在该池之外的一个专用逻辑 CPU 上。

![每个 rank 的 NUMA 本地 CPU 池，以及运行时杂务专用的逻辑 CPU](https://vllm.ai/blog-assets/figures/atlas-950-superpod-deepseek-v41-flash/framework-wide-ep-cpu-affinity.png)

每个 rank 的 NUMA 本地 CPU 池，以及运行时杂务专用的逻辑 CPU

**图 4.** 每个 rank 有自己的 CPU 池。展开视图展示小 batch 放置：EngineCore 和 worker 共享五个逻辑 CPU，三个专用逻辑 CPU 处理杂务。

### 注意力输出投影的细粒度 TP

纯 DP 解码在每个 rank 上复制注意力输出投影。vLLM Ascend 可以把该投影切分到 DP rank 的一个子组上，同时每个 rank 仍拥有自己的请求。对两段式 DSA 投影，`wo_a` 沿注意力输出组切分，`wo_b` 沿匹配的输入通道切分。这减少了每个 NPU 存储和读取的投影权重。[vLLM Ascend 细粒度 TP 指南](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/Fine_grained_TP.html#working-principle)

一次 **All-to-All** 把每个激活组发送到持有其权重分片的 rank。每个 rank 把自己的 `wo_a` 和 `wo_b` 分片应用于子组中所有 rank 的 token。一次 **Reduce-Scatter** 对部分投影求和，并把每个 token 的完整输出返回给其原始 rank。DSA 路径使用按解码 graph 尺寸设定的固定容量交换缓冲。

![DSA 输出投影的细粒度 TP，展示两个数据并行 rank 之间的 All-to-All 与 Reduce-Scatter](https://vllm.ai/blog-assets/figures/atlas-950-superpod-deepseek-v41-flash/framework-oproj-fine-grained-tp.png)

DSA 输出投影的细粒度 TP，展示两个数据并行 rank 之间的 All-to-All 与 Reduce-Scatter

**图 5.** 每个 rank 为两个 batch 投影其被分配的注意力输出组，然后接收自己 token 的完整投影。

### LM 头的细粒度 TP

LM 头把最终隐藏状态映射为词表 logits。vLLM Ascend 可以把 LM 头权重沿**词表维度**切分到 DP 子组。每个 rank 只存储和读取自己的词表分片。runner 把隐藏状态行填充到固定容量，用 **All-Gather** 在组内共享。一次本地 GEMM 用一个词表分片为收集到的行打分。一次 **All-to-All** 把 logit 分片送回每个请求的持有者，由它为自己那些行重组完整词表 logits 并从中采样。[vLLM Ascend LM 头实现](https://github.com/vllm-project/vllm-ascend/blob/main/vllm_ascend/ops/vocab_parallel_embedding.py)

用 `finegrained_tp_config.lmhead_tensor_parallel_size` 配置切分。LM 头 TP 支持 eager 与 graph 执行，包括独立 MoE 服务和分离式解码。它还可以与标准 TP 组合。在该配置下，最后一次 TP All-Gather 为每个持有者的行补全词表。

![LM 头的细粒度 TP，展示隐藏状态 All-Gather、词表分片 GEMM 和 logits All-to-All](https://vllm.ai/blog-assets/figures/atlas-950-superpod-deepseek-v41-flash/framework-lmhead-fine-grained-tp.png)

LM 头的细粒度 TP，展示隐藏状态 All-Gather、词表分片 GEMM 和 logits All-to-All

**图 6.** 本例中标准 TP 为 1。每个 rank 用自己的词表分片为两个 batch 打分，并接收自己请求的全词表 logits。

## 幕后 · 用 W4A4 优化 MegaMoE

宽 EP 扫描说明了 MegaMoE 值得优化。即使到 EP64，在每 NPU 32 个请求下，目标模型 MegaMoE 阶段仍占 15.80 ms 平均解码步中的 5.06 ms。我们优化了路由路径的三个部分：从 MegaMHC 到 dispatch 的交接、两次专家矩阵乘之间的激活处理，以及专家输出向 token 持有者的返回。

### 从 MegaMHC 直接交给路由专家

MegaMHC 把归一化后的激活量化为两路输出。对路由专家，它把打包的 MXFP4 E2M1 激活和 scale 直接写入 MegaMoE 通信缓冲。Dispatch 从源 rank 拉取该表示，gate/up 分组矩阵乘（GMM1）在 Cube 核（AIC）上以 FP4 × FP4 运行，使用打包的 W4 权重及其 scale。

共享专家在源 rank 本地运行，使用 MXFP8 激活和单独一组 scale。这在让路由专家使用 W4A4 的同时保留了 A8W8 共享专家路径。

### 融合 GMM1 与 GMM2 之间的工作

Vector 核（AIV）上的路由 epilogue 应用 SwiGLU、乘以路由权重，并把结果重量化为 MXFP4。下投影（GMM2）直接消费打包的 FP4 值和 E8M0 scale，因此两次路由矩阵乘都是 FP4 × FP4。Combine 把路由输出送回 token 的原始 rank，在那里与本地共享专家输出相加。

![融合的 MegaMoE 路由与共享专家数据路径](https://vllm.ai/blog-assets/figures/atlas-950-superpod-deepseek-v41-flash/megamoe-a4w4-fused-kernel.png)

融合的 MegaMoE 路由与共享专家数据路径

**图 7.** MegaMHC 为路由分支写 MXFP4，为本地共享分支写 MXFP8。路由 epilogue 为 GMM2 打包输入，随后 Combine 返回结果。

### 用 URMA 返回专家输出

**URMA（统一远程内存访问）**在 UnifiedBus 之上提供远程内存操作。在 MegaMoE Combine 中，专家 rank 从全局内存读取每个完成的 GMM2 输出 tile，直接写入 token 持有者的接收缓冲，绕过发送方的 Unified Buffer 中转拷贝。每个 tile 一就绪即提交，因此写入可以与后续 tile 的计算重叠。算子负责完成检查和缓冲复用。[openEuler 的 URMA 文档](https://docs.openeuler.org/en/docs/24.03_LTS_SP3/server/releasenotes/key_features.html)

### Data-as-Flag 完成机制

接收方 rank 用一个保留的 **BF16 哨兵值**初始化每个接收槽。到达的 URMA 载荷会覆盖该值。Vector 核在同一次遍历载荷中检查就绪性并累加已就绪的专家输出。一旦某个 token 选中的全部专家都已返回，它就提交该 token 的路由结果，然后加上本地共享专家输出。快速路径用双缓冲接收槽跟踪最多 16 个候选 token，因此还有路由在途的 token 可以等待，同时其他 token 先完成。

![MegaMoE Combine 流程：直接 URMA 写入 token 持有者、BF16 哨兵替换和逐 token 归约](https://vllm.ai/blog-assets/figures/atlas-950-superpod-deepseek-v41-flash/megamoe-combine-urma-data-as-flag.png)

MegaMoE Combine 流程：直接 URMA 写入 token 持有者、BF16 哨兵替换和逐 token 归约

**图 8.** 每个完成的专家 tile 直接写入其目标槽。在 token 持有者处，Data-as-Flag 检查到达情况，并在每个 token 就绪时对其专家输出做归约。

### 相同输入规模下的 EP64 内核测量

EP64 内核基准以 W4A8 路径为基线，在匹配的每 rank batch 大小下测量。报告的 MegaMoE 加速从 **batch 128 的 1.065×** 提高到 **batch 1,024 的 1.276×**。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/atlas-950-superpod-deepseek-v41-flash.html?figure=9)

**图 9.** 相同每 rank batch 大小下，MegaMoE W4A4 内核对 W4A8 基线（虚线）的相对加速。

## 走进 Atlas 950 SuperPoD

Atlas 950 SuperPoD 使用昇腾 950DT NPU、鲲鹏 950 主机处理器和华为的 UnifiedBus 互连。华为给出的规格是**每个计算机柜 64 个昇腾 950DT NPU 和 16 颗主机 CPU**。[华为 Atlas 950 SuperPoD 发布](https://www.huawei.com/en/news/2026/3/mwc-superpod-ai) · [Atlas 950 SuperPoD 产品规格](https://www.hiascend.com/en-sg/hardware/cluster)

### 昇腾 950DT 的算力与内存

| 公布规格 | 64 NPU 计算机柜 |
| --- | --- |
| 昇腾 950DT NPU | 64 |
| HBM 容量 | 每 NPU 96 GB（每机柜 64 × 96 GB） |
| HBM 峰值带宽 | 每 NPU 4.0 TB/s |
| FP16 / BF16 理论峰值算力 | 每机柜 31.1 PFLOPS |
| MXFP8 / HiF8 理论峰值算力 | 每机柜 58.8 PFLOPS |
| MXFP4 理论峰值算力 | 每机柜 114.1 PFLOPS |

华为按机柜口径公布算力峰值。FP16/BF16 数字摊到 64 个 NPU 上约合**每 NPU 486 TFLOPS**。[Atlas 950 SuperPoD 产品规格](https://www.hiascend.com/en-sg/hardware/cluster)

第三代达芬奇 AI 核心把负责矩阵乘的 Cube 核与负责激活、缩放、量化等操作的 Vector 核配对。直接数据交换和共享片上内存让两种核心类型在传递中间结果时移动更少数据。Cube 核原生支持 MXFP8 和 MXFP4。在上面的 MegaMoE 路径中，Cube 核运行两次专家矩阵乘，Vector 核应用融合的 SwiGLU、路由权重和重量化 epilogue。打包的 MXFP4 直接喂给第二次矩阵乘。

### 64 NPU 机柜内的 UnifiedBus

每个昇腾 950DT NPU 通过其 I/O die 提供 15 条 112 GB/s 的链路用于高速 NPU 间互连，带来**每 NPU 高达 1.68 TB/s 的双向 UnifiedBus 带宽**。在每个 64 NPU 计算机柜内，每块刀片上的八个 NPU 通过**直连全互连链路**相连，任何 NPU 都能直达其七个同伴，而八块刀片之间通过 **Clos 交换**互连（图 10）。[Atlas 950 SuperPoD 产品规格](https://www.hiascend.com/en-sg/hardware/cluster)

![Atlas 950 SuperPoD 计算机柜与 UnifiedBus 拓扑，展示八 NPU 全互连与跨刀片的 Clos 结构](https://vllm.ai/blog-assets/figures/atlas-950-superpod-deepseek-v41-flash/atlas-950-superpod-hardware.png)

Atlas 950 SuperPoD 计算机柜与 UnifiedBus 拓扑，展示八 NPU 全互连与跨刀片的 Clos 结构

**图 10.** Atlas 950 SuperPoD 机柜架构与 UnifiedBus 拓扑。

更宽的 EP 同时改变专家放置和通信。在 EP64，每个 rank 承载**七个物理专家**，路由激活被分发给拥有所选专家的 rank。专家矩阵乘之后，Combine 把输出送回原始 rank。机柜内的网络为这些流量同时提供直连和交换路径。EP64 结果反映了 dispatch/combine 通信开销与每 rank 承载更少专家带来的计算节省之间的净平衡。

## 展望

我们感谢 DeepSeek 开源并分享 DeepSeek-V4.1-Flash 及其优化内核——它们是这项工作的基础，也感谢其发布 DeepInfer 及性能结果，为我们提供了学习和对齐的强参考。

接下来，我们将在系统层面（包括内核与调度）针对不同工作负载进一步优化性能。
