---
title: "Cov-EPLB：面向 vLLM MoE 服务的协方差感知专家负载均衡"
title_en: "Cov-EPLB: Covariance-Aware Expert Load Balancing for MoE Serving in vLLM"
date: 2026-12-12
source: https://vllm.ai/blog/2026-12-12-cov-eplb-expert-load-balancing
crawled: 2026-12-22
translated: 2026-12-22
---

# Cov-EPLB：面向 vLLM MoE 服务的协方差感知专家负载均衡

> 原文：[Cov-EPLB: Covariance-Aware Expert Load Balancing for MoE Serving in vLLM](https://vllm.ai/blog/2026-12-12-cov-eplb-expert-load-balancing) · vLLM 博客

作者：Ziqi Yin、Bowen Wang、Jiachen Shi、Bin Cui

[#moe](https://vllm.ai/blog/tags/moe)[#performance](https://vllm.ai/blog/tags/performance)[#large-scale-serving](https://vllm.ai/blog/tags/large-scale-serving)[#eplb](https://vllm.ai/blog/tags/eplb)[#kernels](https://vllm.ai/blog/tags/kernels)

**TL;DR：** 在专家并行（EP）下，跨 rank MoE 负载方差的主要来源是**二阶**的逐步波动，而非一阶的均值偏斜。例如，被放在同一 rank 的共激活专家会一起飙高，于是某个 rank 在这一块负载过热、另一个 rank 在下一块过热，即使每个 rank 的长期平均负载是均衡的。我们提出 **Cov-EPLB**，用两种互补技术应对这些**二阶**波动，且不需要额外的专家副本。两者均在 vLLM 评审中。

- **加载时分散**（[PR #73053](https://github.com/vllm-project/vllm/pull/73053)）：仅依据检查点权重把共激活专家分散到各 rank，无需预热数据，服务开销为零。
- **在线协方差感知交换**（[PR #73582](https://github.com/vllm-project/vllm/pull/73582)）：随着流量变化动态重平衡共激活专家，采用异步迁移，不额外占用 HBM。

在 8 块 NVIDIA B200 GPU 的基准测试中，两种技术结合在三个工作负载上把分离式预填充吞吐相对 Static EP 提升：Inkling-FP8 **5.04%**、DeepSeek-V4.1-Flash **3.29%**；高并发批量解码吞吐（batch 分别为 512 和 768，Native MTP `K=3`）提升：Inkling-FP8 **1.07%**、DeepSeek-V4.1-Flash **2.29%**。

## 动机

![图 1. Inkling-FP8，第 22 层。每行是一个 EP rank，每列是一个预填充块。红色越深表示负载越高，最高达理想份额的 2 倍或更多。右侧柱状图给出 64 块的均值，虚线标在 1× 处。](https://vllm.ai/blog-assets/figures/2026-12-12-cov-eplb/fig_motivation.svg)

图 1. Inkling-FP8，第 22 层。每行是一个 EP rank，每列是一个预填充块。红色越深表示负载越高，最高达理想份额的 2 倍或更多。右侧柱状图给出 64 块的均值，虚线标在 1× 处。

在 vLLM 默认的 `linear` 放置下，每个专家并行（EP）rank 拥有一段连续的专家。当一个预填充块激活了同一 rank 上的多个专家时，该 rank 的完成时间会长得多，迫使其他所有 rank 在 MoE combine 步等待。

为缓解这种偏斜，[vLLM](https://docs.vllm.ai/en/latest/serving/expert_parallel_deployment/#expert-parallel-load-balancer-eplb) 和 [SGLang](https://docs.sglang.io/docs/advanced_features/expert_parallelism#workload-balancer) 支持[专家并行负载均衡（EPLB）](https://github.com/deepseek-ai/EPLB)。常规 EPLB 策略在一个步骤窗口内跟踪每个专家的平均 token 数，周期性地跨 rank 迁移专家，并在有空闲槽位时复制热门专家。然而，均衡均值负载并不能消除逐步尖峰。窗口均值相近的专家仍可能在不同步骤上飙高，让各 rank 轮流过热，而在窗口内看起来是均衡的。

图 1 展示了瓶颈如何移动。Rank 7 在窗口早期过热，rank 0 在后期过热。它们的平均负载接近理想（分别为 1.06× 和 1.02×）。全部八个 rank 的均值范围为 **0.89× 到 1.06×**。但每个块中最繁忙 rank 负载与平均 rank 负载之比平均为 **1.79×**，峰值达 **2.21×**。窗口平均值掩盖了这些尖峰。

### 窗口平均值掩盖了多少不均衡？

固定 $E$ 个专家在 $R$ 个 rank 上的任意放置 $π$，rank $r$ 上拥有专家集 $E_{r}$。在第 $t$ 步，设 $l_{i}(t)$ 为专家 $i$ 的负载除以每 rank 平均负载，于是 rank $r$ 的相对负载 $L_{r}(t)=\sum i∈Erl_{i}(t)$ 的跨 rank 均值为 $1$。令 $L ̄_{r}=E_{t}[L_{r}(t)]$ 表示其在窗口上的平均值，跨 rank 负载方差的期望可分解为：

$Et[Varr(Lr(t))]Total imbalance$
$=Varr(L ̄r)Mean skew$
$+1R\sum r=0R-1\sum i,j∈ErCovt(li,lj)Step fluctuation.$

图 1 中，柱状图展示**一阶均值偏斜**，而移动的热点揭示了**二阶逐步波动**。把一起飙高的专家分开，就从求和中去掉了它们的正协方差。

我们在端到端评估所用的同一批预填充 trace 上测量了这两项，涵盖 `C1`（PG-19 书籍）、`C2`（LongBench）和 `C3`（混合网关流量）。两个模型每套数据平均每个数据并行（DP）rank 约 2.1M 提示词 token。

- **Inkling-FP8**（`TP=8`、`DP=1`、`E=256`）有 64 个 MoE 层。我们记录了 **768 步**。
- **DeepSeek-V4.1-Flash**（`DP=8`、`E=384`）有 40 个 MoE 层。我们记录了 **830 步**。

在 `linear` 放置下，两个模型的**逐步波动占方差的 70%–76%**。

| 模型 | 总方差 | 均值偏斜 | 逐步波动 |
| --- | --- | --- | --- |
| Inkling-FP8 | 0.2088 | 0.0506（24.2%） | 0.1583（75.8%） |
| DeepSeek-V4.1-Flash | 0.0605 | 0.0181（29.9%） | 0.0424（70.1%） |

逐步最大/平均负载比的均值（`avg_hm`，`1.00×` 为理想）在 Inkling-FP8 上达到 **`1.811×`**（p95 层 `2.066×`，最差 `2.355×`），在 DeepSeek-V4.1-Flash 上达到 **`1.405×–1.422×`**（最差 `1.646×–1.714×`）。

**随机打乱专家会有帮助吗？** 对 10 个种子取平均，`RandomPerm` 在 Inkling-FP8 上只把 `avg_hm` 降低 **1.66%**，在 DeepSeek-V4.1-Flash 第 `0–19` 层反而升高 **1.28%**、第 `20–39` 层升高 **0.08%**。随机放置仍可能把一起到达峰值的专家放在同一个 rank 上。

Cov-EPLB 利用共激活来决定哪些专家应该分开。[技术一](https://github.com/vllm-project/vllm/pull/73053)在加载时从路由器权重估计共激活。[技术二](https://github.com/vllm-project/vllm/pull/73582)随工作负载变化交换专家。两种技术可以独立或一起运行，不需要额外的专家副本。

---

## 技术一：加载时 EP 分散

第一个请求到来之前应该分开哪些专家？一阶均值偏斜主要由尚未出现的服务工作负载决定——特定输入域会持续激活特定专家——因此流量到来之前无法知晓。加载时，我们聚焦于通过最小化每个 MoE 层 $l$ 内的 rank 内协方差和来降低二阶逐步波动。对每对专家，

$Cov_{t}(l_{i},l_{j})=σ_{i}σ_{j}corr_{t}(l_{i},l_{j}).$

负载标准差 $σ_{i}$ 取决于我们尚未见过的流量。加载时，我们**假设各专家负载方差相等**，因此每一对都有相同的缩放因子。这把目标简化为最小化每 rank $E/R$ 个专家的 rank 内相关系数。

$minπ:|Er|=E/R\sum r=0R-1\sum i,j∈Ercorr_{t}(l_{i},l_{j}).$

### 步骤 1：用跨层路由器探针估计专家共激活

有了 token 隐藏状态 $X∈R^{M\times H}$，我们可以对 $W_{l}X^{⊤}$ 的每一列应用 `Top-k`，观察哪些专家一起触发。我们首先对路由器权重 $W_{l}∈R^{E\times H}$ 做跨专家中心化。这里 $1_{n}$ 表示 $n$ 个 1 组成的向量。

$W~_{l}=W_{l}-\frac{1}{E}1_{E}1_{⊤}^{E}W_{l}.$

中心化对给定 token 的每个 logit 减去相同的偏移，不改变 `Top-k`。对中心化后的得分跨 token 取内积得到

$(W~_{l}X^{⊤})(W~_{l}X^{⊤})^{⊤}$
$=W~_{l}(X^{⊤}X)W~_{⊤}^{l}.$

加载时缺失的是 $X^{⊤}X$。我们只有检查点的路由器权重。单层基线使用 $W~_{l}W~_{⊤}^{l}$，隐式地把 $X^{⊤}X$ 替换为 $I_{H}$。这对全部 $H$ 个维度等权重，尽管非路由特征占据了隐藏空间的大部分，可能稀释路由信号（[Elhage et al., 2021](https://transformer-circuits.pub/2021/framework/index.html)；[Chi et al., NeurIPS 2022](https://arxiv.org/abs/2204.09179)）。

**为什么要用全部层？** 每个 MoE 层都读取同一条残差流。我们预期路由方向在各层间复现，而层特有噪声被平均掉。为了看出哪些方向在 $L$ 个 MoE 层中脱颖而出，我们从检查点的 `gate.weight` 张量计算层平均路由器协方差。

$Σ_{route}=\frac{H}{L}\sum l=0L-1\frac{W~_{⊤}^{l}W~_{l}}{‖W~_{l}‖_{2}^{F}}.$

该缩放使每层的 Gram 矩阵平均特征值为 1。少数几个方向主导了谱（图 2）。最大特征值在 Inkling-FP8 上是中位数的 **54.9 倍**（30.71 对 0.559），在 DeepSeek-V4.1-Flash 上是中位数的 **82.1 倍**。

![图 2. 层平均路由器协方差的前 64 个特征值。Inkling-FP8 有 64 个 MoE 层，DeepSeek-V4.1-Flash 有 40 个。](https://vllm.ai/blog-assets/figures/2026-12-12-cov-eplb/fig2-routing-spectrum.svg?v=2)

图 2. 层平均路由器协方差的前 64 个特征值。Inkling-FP8 有 64 个 MoE 层，DeepSeek-V4.1-Flash 有 40 个。

**从路由器权重到合成探针。** 我们可以用这些共享方向近似缺失的输入 $X$。每个专家贡献一个探针。我们把 $W~_{l}$ 的每一行 $w~_{⊤}^{l,i}$ 归一化为单位长度，使权重范数大的专家不至于主导。单位行 $p_{⊤}^{l,i}$ 组成 $P_{l}∈R^{E\times H}$。堆叠全部 $L$ 层得到 $P∈R^{(LE)\times H}$ 中的 $LE$ 个探针。

$p_{l,i}=\frac{w~_{l,i}}{‖w~_{l,i}‖_{2}},$
$P=[P_{⊤}^{0},...,P_{⊤}^{L-1}]^{⊤},$
$P^{⊤}P=\sum l=0L-1P_{⊤}^{l}P_{l}.$

我们把 $P$ 送入第 $l$ 层的中心化路由器，测量每个专家对来自所有层的方向的响应强度。对这些探针得分取内积得到

$(W~_{l}P^{⊤})(W~_{l}P^{⊤})^{⊤}$
$=W~_{l}(P^{⊤}P)W~_{⊤}^{l}.$

现在 $P^{⊤}P$ 替代了缺失的 $X^{⊤}X$。它是 $Σ_{route}$ 的行归一化版本，更看重跨层共享的方向。

**为什么要用 ReLU？** 由于路由器权重已跨专家中心化，每个探针的得分在逐行重缩放之前均值为零。在 $k≪E$ 时，我们假设负分很少进入 top $k$。但同一探针上的两个负分乘积为正，看起来像共激活。硬 `Top-k` 选择会让每个探针只留下 $k$ 个活跃专家，增加对我们所选探针过拟合的风险。

我们用 ReLU 保留正响应的强度，再减去每个专家在 $LE$ 个探针上的平均响应。

$Z_{l}=max(0,W~_{l}P^{⊤}),$
$Z~_{l}=Z_{l}-\frac{1}{LE}Z_{l}1_{LE}1_{⊤}^{LE}.$

设 $z~_{⊤}^{i}$ 为 $Z~_{l}$ 的第 $i$ 行。两个归一化行的内积给出它们的 Pearson 相关系数 $ρ_{ij}$，作为 $corr_{t}(l_{i},l_{j})$ 的代理。

$z^_{i}=\frac{z~_{i}}{‖z~_{i}‖_{2}},$
$ρ_{ij}=z^_{⊤}^{i}z^_{j}.$

**实现计算的是什么？** [代码](https://github.com/vllm-project/vllm/blob/59ec63a9d46c282d7b5a73b24e035cbc8b2e8c9f/vllm/distributed/eplb/init_disperse.py#L66-L82)计算 $max(0,P_{l}P^{⊤})$，从而复用 $P$ 而不必单独存储 $W~_{l}$。原因如下：设 $w~_{l,i}=c_{i}p_{l,i}$，其中 $c_{i}=‖w~_{l,i}‖_{2}>0$。对任意探针 $p$，

$ReLU(w~_{⊤}^{l,i}p)=c_{i}ReLU(p_{⊤}^{l,i}p).$

因子 $c_{i}$ 同时缩放响应和其行均值，在我们对中心化行做归一化时会消掉。逐行缩放可能改变专家排名，但对非常数响应曲线，两种形式给出相同的 $ρ_{ij}$。

### 步骤 2：方差最小化

把 $ρ_{ij}$ 代入目标，每个 rank 的相关系数和变成向量范数的平方。

$\sum i,j∈Erρ_{ij}$
$=\sum i,j∈Erz^_{⊤}^{i}z^_{j}$
$=∥\sum i∈Erz^_{i}∥_{2}^{2}.$

我们最小化这些平方范数在各 rank 上的总和。正相关的专家相互增强，因此求解器倾向于把它们分开。负相关的专家部分抵消，是共享一个 rank 的好候选。

对每个专家，求解器考虑还有空槽的 rank，并选择其中与其专家总相关度最低的那个。随后只要一次交换能降低目标值，它就跨 rank 交换专家对。

各 EP rank 并行求解互不相交的层集合。对路由器行和专家 FFN 权重应用同一置换可保持 MoE 输出不变。整个放置步骤耗时 **3.54–4.53 s**，占含检查点 I/O 在内的启动时间的 **0.7%–1.5%**。

---

## 技术二：在线协方差感知的动态专家交换

随着流量变化，一些专家平均变得更忙，新的专家组开始一起触发。服务期间，我们可以测量这两种效应，并让放置适应当前工作负载。

### 步骤 1：按每步的工作占比加权

考虑一个 MoE 层。我们把第 $t$ 步专家 $i$ 的 token 数 $c_{i}(t)$ 换算成 Grouped-GEMM tile 成本。内核决定 M-tile 大小 $B_{M}$（MegaMoE 为 `16`，FP8 块量化的 DeepGEMM 为 `128`，兜底为 `32`）。

$φ(c)$
$={1+⌈c/BM⌉,c>00,c=0$

其中的 `1` 对应从 HBM 读取一个活跃专家的权重。两个专家各跑一个 tile 花费 $2+2=4$，而一个专家跑两个 tile 花费 $1+2=3$。

设 $φ_{t}$ 汇集各专家成本，$T_{t}=\sum iφ(c_{i}(t))$ 为第 $t$ 步的总工作量。对窗口内 $N$ 个活跃步（$T_{t}>0$），设 $D=\sum tT_{t}$。我们把每个专家的负载按理想每 rank 成本 $T_{t}/R$ 归一化，并按每步的工作占比加权。

$l_{i}(t)=\frac{Rφ(c_{i}(t))}{T_{t}},$
$L_{r}(t)=\sum i∈Erl_{i}(t),$
$w_{t}=\frac{T_{t}}{D}.$

用这些权重套用动机部分的方差分解，得到一个同时涵盖**均值偏斜**和**逐步波动**的目标。

$V(π)$
$=\sum t=1Nw_{t}Var_{r}(L_{r}(t)).$

### 步骤 2：用成对交换最小化加权方差

**这与技术一有什么联系？** 用窗口上 $N$ 维负载曲线向量 $x_{i}$ 表示每个专家 $i$，第 $t$ 步的元素为 $x_{i}(t)=\sqrt{wt√}l_{i}(t)$。取两个专家向量的内积，两个平方根相乘得到 $w_{t}$，从而恢复出共激活 Gram 矩阵 $G$：

$G_{ij}=x_{⊤}^{i}x_{j}=\sum t=1Nw_{t}l_{i}(t)l_{j}(t)$
$=μ_{i}μ_{j}+Cov_{w}(l_{i},l_{j}),$

其中 $μ_{i}=\sum Nt=1w_{t}l_{i}(t)$ 是专家 $i$ 的加权平均负载，$Cov_{w}(l_{i},l_{j})$ 是加权协方差（由标准恒等式 $E_{w}[l_{i}l_{j}]=μ_{i}μ_{j}+Cov_{w}(l_{i},l_{j})$ 得到，因为 $\sum tw_{t}=1$）。

现在把它应用于工作加权的跨 rank 方差 $V(π)=\sum tw_{t}Var_{r}(L_{r}(t))$。由于每一步 $t$ 各 rank 的平均负载恒为 $1$，有 $Var_{r}(L_{r}(t))=\frac{1}{R}\sum rL_{r}(t)^{2}-1$。展开 $L_{r}(t)^{2}=(\sum i∈Erl_{i}(t))^{2}$ $=\sum i,j∈Erl_{i}(t)l_{j}(t)$ 并先对步 $t$ 求和，可把 $G_{ij}$ 与放置 $π$ 分离：

$V(π)=\sum t=1Nw_{t}(\frac{1}{R}\sum r=0R-1L_{r}(t)^{2}-1)$
$=\frac{1}{R}\sum r=0R-1\sum i,j∈Er(\sum t=1Nw_{t}l_{i}(t)l_{j}(t))-1$
$=\frac{1}{R}\sum r=0R-1\sum i,j∈ErG_{ij}-1.$

由于因子 $1/R>0$ 和偏移 $-1$ 不依赖 $π$，去掉它们不改变最优放置。此外，代入 $G_{ij}=x_{⊤}^{i}x_{j}$ 后，每个 rank 的成对和变成其向量和的范数平方：$\sum i,j∈Erx_{⊤}^{i}x_{j}=∥\sum i∈Erx_{i}∥_{2}^{2}$。因此在每 rank $E/R$ 个专家的均衡放置上，三个目标拥有**完全相同的最小化子**：

$arg⁡minπV(π)$
$=arg⁡minπ\sum r=0R-1\sum i,j∈ErG_{ij}$
$=arg⁡minπ\sum r=0R-1∥\sum i∈Erx_{i}∥_{2}^{2}.$

从几何上看，rank 和 $\sum i∈Erx_{i}$ 的第 $t$ 个元素是 $\sqrt{wt√}L_{r}(t)$，即 rank $r$ 在窗口内的加权负载轨迹，因此最小化平方范数之和会推动每个 rank 的负载在每一步都趋向 $1$。这与技术一的向量范数目标完全相同，只有一个关键升级：加载时我们没有流量数据，用中心化的单位长度探针向量 $z^_{i}$ 表示每个专家，它剥离了平均负载和尺度，只在等方差假设下捕获成对相关（$ρ_{ij}$）。在线阶段，$x_{i}$ 既不中心化也不归一化，因此保留了每个专家实测的平均负载（$μ_{i}$）和波动尺度——使同一个成对交换求解器能在不假设专家方差相等的情况下，联合最小化一阶均值偏斜（$μ_{i}μ_{j}$）和二阶逐步波动（$Cov_{w}(l_{i},l_{j})$）。

**如何计算和存储 $G$？** 每次重平衡时，主 GPU 流用约 10 µs 对负载窗口做快照，随后恢复推理。一个后台 worker 把快照复制到锁页主机内存，把物理槽位映射到逻辑专家，并用 Gloo 跨 rank 聚合 token 计数。[CPU 实现](https://github.com/vllm-project/vllm/blob/924a0eeed6e0a02df014478fa7c679ce7c1a4c3d/vllm/distributed/eplb/policy/covariance.py#L54-L106)堆叠行 $U_{t,:}=φ_{⊤}^{t}/\sqrt{Tt√}$，用一次批量矩阵乘法算出所有层的 Gram 矩阵。

$G=\frac{R^{2}}{D}\sum t\frac{φ_{t}φ_{⊤}^{t}}{T_{t}}$
$=\frac{R^{2}}{D}U^{⊤}U.$

每个专家只有一份副本时，$W$ 步的快照每层保存 $W\times E$ 个 token 计数。CPU 以**每层 $O(E^{2})$ 空间**存储 $G$。由于 $G$ 只依赖观测到的负载，我们可以对每个候选放置复用它而无需重放窗口。

**如何为一次交换打分？** $G$ 的对角元对每个放置的贡献相同。[求解器](https://github.com/vllm-project/vllm/blob/924a0eeed6e0a02df014478fa7c679ce7c1a4c3d/vllm/distributed/eplb/policy/covariance.py#L139-L173)跳过它，并在 $E\times R$ 表 $C_{ir}=\sum k∈Er,k\ne iG_{ik}$ 中缓存每个专家对每个 rank 的得分。

设想把 rank $a$ 上的专家 $i$ 与 rank $b$ 上的专家 $j$ 交换。它们的合并得分从 $C_{ia}+C_{jb}$ 变为 $C_{ib}+C_{ja}-2G_{ij}$。减去 $2G_{ij}$ 是因为两个专家仍留在不同 rank。每对在目标中出现两次，因此把得分降幅乘以 $2/R$ 得到方差下降 $ΔV_{swap}$。

从当前布局出发，求解器以常数时间为每个候选打分，选择方差下降最大者，并只更新 $C$ 的第 $a$ 列和第 $b$ 列。

**什么时候值得迁移？** 当最佳交换不再超过噪声底 $2/(E\sqrt{N√})$，或完成 $⌊E/2⌋$ 次交换后，求解器停止。随后它比较当前与提议的层方差 $V_{old}$ 和 $V_{new}$。只有两项检查都通过，我们才迁移第 $l$ 层的专家。

$\frac{V_{old}-V_{new}}{V_{old}}\ge\frac{1}{2\sqrt{N√}},$
$N^_{rank}(\sqrt{Vold√}-\sqrt{Vnew√})>Km_{l}.$

- **统计噪声底。** 相对方差下降必须超过 $N$ 个活跃步的采样噪声阈值。
- **迁移成本。** 我们把负载标准差的下降乘以未来 $S$ 步内每 rank 预期的路由 token 数 $N^_{rank}$。估计的节省必须超过迁移的 $m_{l}$ 个专家每个 $K=1500$ 个路由 token。在繁忙预填充区间划算的交换，在解码期间可能不划算。

---

## 评估

### 1. 数据集

我们在八块专用 NVIDIA B200 GPU 上对分离式预填充和纯解码做基准测试，设置 `num_redundant_experts=0` 和 `CompilationMode.NONE`。这些运行不能确立开启编译后收益是否保持。Inkling-FP8 用 `TP=8`，其 64 个 MoE 层每层 256 个专家。DeepSeek-V4.1-Flash 用 `DP=8`，其 40 个 MoE 层每层 384 个专家。

下面的端到端结果来自 [PR #73582 报告的基准运行](https://github.com/vllm-project/vllm/pull/73582)。**PR #1** 使用[#73053 的 ReLU 探针](https://github.com/vllm-project/vllm/commit/59ec63a9d46c282d7b5a73b24e035cbc8b2e8c9f)。**PR #2** 加入在线协方差感知交换。线性探针的早期结果使用了不同的估计器，此处未收录。

| 套件 | 阶段 | 工作负载 | 提示词 token | 输出 token |
| --- | --- | --- | --- | --- |
| **C1** | 预填充 | 单一领域书籍 | 64K | 1 |
| **C2** | 预填充 | 七领域混合 | 32K–128K | 1 |
| **C3** | 预填充 | 混合生产网关（短 `math`/`chat` + 长上下文） | 2K–128K | 1 |
| **D1** | 解码 | 六波高并发且领域漂移 | 4K–8K | 1,024 |

- **C1** 在 DeepSeek 上用 256 个请求（16.8M token），Inkling 上 32 个（2.1M token）。
- **C2** 混合七个长上下文领域（`book`、`code`、`dialogue`、`icl`、`multi_qa`、`single_qa` 和 `struct`；DeepSeek 上 161 个请求 / 16.8M token，Inkling 上 18 个 / 2.1M token）。
- **C3** 模拟混合生产网关（DeepSeek 上 `794` 个请求 / `16.8M` token，Inkling 上 `89` 个 / `2.05M` token），把高频 `math` 和 `chat` 流量（约 85% 请求）与来自 `C2` 全部七个领域、`2K–128K` 提示词长度的长上下文请求交错，制造持续的长度与领域漂移。
- **D1** 在第 0–2 波用 `math`，第 3–5 波切换为八领域混合。每波在 DeepSeek 上运行 768 个并发请求（共 4,608），Inkling 上 512 个（共 3,072）。为分离纯 D 节点行为，每波把所有提示词预填充进 GPU KV 缓存并在 token 1 之后挂起，然后同时把全部 $B$ 个请求释放进 100% `FULL_DECODE_ONLY` 解码阶段（`0` 个混合预填充步、`0` 次抢占）。

---

### 2. 分离式预填充结果

对在线策略，`W` 是负载窗口的步数，`S` 是两次重平衡之间的步数。

**Inkling-FP8（`TP=8`，`W=256, S=256`）**

| 配置 | C1 | C2 | C3 | 三套件均值 | 相对 Static 的吞吐 |
| --- | --- | --- | --- | --- | --- |
| Static EP | 41.003 s | 42.399 s | 41.613 s | 41.672 s | `0.00%` |
| **PR #1（`#73053`）** | 39.746 s | 41.371 s | 41.028 s | 40.715 s | **`+2.35%`** |
| PR #1 + `DefaultEPLB` | 38.904 s | 41.380 s | 41.140 s | 40.474 s | `+2.96%` |
| **PR #1 + PR #2（`#73053 + #73582`）** | **38.480 s** | **40.095 s** | **40.444 s** | **39.673 s** | **`+5.04%`** |
| *零不均衡 Oracle* | *38.180 s* | *39.130 s* | *39.782 s* | *39.031 s* | *`+6.77%`* |

**DeepSeek-V4.1-Flash（`DP=8`，8 个 API 服务器，`W=256`，DefaultEPLB 为 `S=256`，PR #2 为 `S=128`）**

| 配置 | C1 | C2 | C3 | 三套件均值 | 相对 Static 的吞吐 |
| --- | --- | --- | --- | --- | --- |
| Static EP | 29.375 s | 30.376 s | 32.199 s | 30.650 s | `0.00%` |
| **PR #1（`#73053`）** | 28.624 s | 30.150 s | 31.941 s | 30.238 s | **`+1.36%`** |
| PR #1 + `DefaultEPLB`（`W=256, S=256`） | 27.655 s | 30.603 s | 32.384 s | 30.214 s | `+1.44%` |
| **PR #1 + PR #2（`#73053 + #73582`，`W=256, S=128`）** | **27.486 s** | **29.928 s** | **31.611 s** | **29.675 s** | **`+3.29%`** |
| *零不均衡 Oracle* | *26.882 s* | *29.339 s* | *30.756 s* | *28.992 s* | *`+5.72%`* |

---

### 3. 分离式纯解码结果

吞吐严格在同步的纯解码阶段上测量（不含预填充热身和 token 1），使用 Native MTP（`K=3`）、`FULL_DECODE_ONLY`、`W=512, S=768`，`0` 次抢占。

**DeepSeek-V4.1-Flash（`DP=8`，`B=768`，Native MTP `K=3`）：**

| 配置 | 相对 Static 的吞吐 |
| --- | --- |
| Static EP | `0.00%` |
| **PR #1（`#73053`）** | **`+1.11%`** |
| **PR #1 + PR #2（`#73053 + #73582`）** | **`+2.29%`** |

**Inkling-FP8（`TP=8`，`B=512`，Native MTP `K=3`）：**

| 配置 | 相对 Static 的吞吐 |
| --- | --- |
| Static EP | `0.00%` |
| **PR #1（`#73053`）** | **`+0.93%`** |
| **PR #1 + PR #2（`#73053 + #73582`）** | **`+1.07%`** |

## 结论

仅均衡专家平均负载会在 MoE 服务中留下大量逐步不均衡。Cov-EPLB 通过加载时专家分散和在线协方差感知交换解决这一问题，在所评估模型上把预填充吞吐最高提升 **5.04%**、解码吞吐最高提升 **2.29%**，且不需要额外专家副本。

## 致谢

感谢 vLLM 维护者 [**@abmfy**](https://github.com/abmfy) 和 [**@aoshen02**](https://github.com/aoshen02)，以及更广泛的 vLLM 社区提供的宝贵反馈、细致评审和持续支持。