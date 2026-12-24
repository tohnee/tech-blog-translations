---
title: "FastPAN2：用 VSA2 把 29B 世界模型蒸馏到 8 步"
title_en: "FastPAN2: Distilling a 29B World Model to 8 Steps with VSA2"
date: 2026-12-09
source: https://haoailab.com/blogs/fastpan2/
crawled: 2026-12-10
translated: 2026-12-24
---

# FastPAN2：用 VSA2 把 29B 世界模型蒸馏到 8 步

> 原文：[FastPAN2: Distilling a 29B World Model to 8 Steps with VSA2](https://haoailab.com/blogs/fastpan2/) · Hao AI Lab @ UCSD

我们如何把 PAN 2 的 100 次前向采样器变成 8 次稀疏前向：DMPDD 配方、VSA2 注意力、训练数据，以及它在速度与人类偏好上换来的收益。

2026 年 12 月 9 日 · 23 分钟 · FastVideo 团队

![FastPAN2 视频的一帧：一名游泳运动员跃入泳池，画面一半在水上一半在水下。](https://haoailab.com/blogs/fastpan2/img/cover.jpg)

[![](https://img.shields.io/github/stars/hao-ai-lab/FastVideo?style=social)](https://github.com/hao-ai-lab/FastVideo)[![Slack](https://img.shields.io/badge/Slack--4A154B?style=social&logo=slack&logoColor=blue)](https://join.slack.com/t/fastvideo/shared_invite/zt-3f4lao1uq-u~Ipx6Lt4J27AlD2y~IdLQ)

[PAN 2](https://github.com/ifm-ai/PAN2) 是一个 29B 参数的世界模型：给定一张起始图像（或不给），再加上一段对接下来发生什么的描述，它最多能模拟 20 秒的视频。它的发布版采样器对每个视频要跑 **100 次** transformer：50 个去噪步，每步为无分类器引导（classifier-free guidance）各做一次条件与无条件前向。10 秒片段在单张 GPU 上要花六分钟。

**FastPAN2** 只跑 **8 次**同一个 transformer，guidance 已蒸馏进模型，并跳过其 90% 的视频注意力。在八张 B300 GPU 上，它渲染一段 5 秒、704×1248 的 MP4 片段只需 **2.69 秒**，10 秒片段 **4.71 秒**，20 秒片段 **9.03 秒**——在同一个 FastVideo 栈上最多比 50 步 PAN 2 快 **19.9 倍**。在盲测人类偏好竞技场中，它被选中的频率不低于它所蒸馏自的 50 步 PAN 2。

[主视觉游泳视频](https://haoailab.com/blogs/fastpan2/media/hero-swimmer.mp4)

FastPAN2，8 次 transformer 调用，704×1248、10 秒。「一名三十岁出头的游泳运动员跃入水中，随着他在比赛中奋力前进，视角在水上与水下之间切换。」

## TL;DR

- **用 8 次前向替代 100 次。**单一蒸馏阶段 **DMPDD** 把分布匹配（DMD2）与并行解码蒸馏（Parallel Decoding Distillation，PDD）结合起来。学生模型在细时间网格上有 32 个输出头，每次调用融合其中 4 个。guidance 也被蒸馏进模型。
- **蒸馏的同时用稀疏注意力。**学生以 90% 稀疏度的 **VSA2** 做注意力：一个基于 2×2×2 窗口的无梯度路由器决定每个 4×4×8 视频瓦片读取哪些瓦片，一条带门控的粗粒度分支保留全局上下文。注意力只做稠密 FLOPs 的 13–17%，20 秒片段的一次前向便宜 1.67 倍。
- **数据与训练。**100 万条 704×1248、5–20 秒的片段，70% 文生视频、30% 图生视频，单阶段蒸馏，batch size 512。
- **速度。**以下均为 B300 GPU 上的端到端 MP4 耗时：对比同样运行在 FastVideo、相同 GPU 上的 50 步 PAN 2，FastPAN2 最多快 **19.9 倍**（单卡 `12.39×, 15.05×, 19.86×`；8 卡 `7.94×, 9.85×, 13.49×`），比 PAN 2 的发布版启动器快 **56–108 倍**。对比 1–8 张 B300 GPU 上的外部基线，它比 Cosmos3-Super 快 **14.53×–40.61×**，在 5–10 秒上比 UniServe 中的 FastH3 快 **1.59×–2.22×**（[详情](https://haoailab.com/blogs/fastpan2/#part-4-speed)）。
- **质量。**在盲测配对竞技场中，FastPAN2 赢下 **60%** 的对比，PAN 2 为 58%、FastH3 为 43%、Cosmos3-Super 为 34%（[详情](https://haoailab.com/blogs/fastpan2/#part-5-the-arena)）。
- **基准测试。**RBench 上 FastPAN2 得 **56.97**，PAN 2 为 54.71；我们的内部基准上得 **83.95**，对比 84.48；Physics-IQ Verified 上得 **48.24**，对比 50.41（[详情](https://haoailab.com/blogs/fastpan2/#part-6-benchmarks)）。

## 本文结构

- **[Part 1](https://haoailab.com/blogs/fastpan2/#part-1-fewer-passes-dmpdd)** 讲 transformer 调用次数如何从 100 降到 8：PDD 的多头学生、DMD 那一半，以及两个损失如何共享一次前向。
- **[Part 2](https://haoailab.com/blogs/fastpan2/#part-2-cheaper-passes-vsa2)** 讲每次调用如何变得更便宜：VSA2 的路由器、它的精细与粗粒度分支，以及 Blackwell 上的融合训练 kernel。
- **[Part 3](https://haoailab.com/blogs/fastpan2/#part-3-data-and-training)** 是数据、配比与训练设置。
- **[Part 4](https://haoailab.com/blogs/fastpan2/#part-4-speed)** 是 FastPAN2 的推理延迟，以及剩余时间都花在哪里。
- **[Part 5](https://haoailab.com/blogs/fastpan2/#part-5-the-arena)** 是人类偏好竞技场。
- **[Part 6](https://haoailab.com/blogs/fastpan2/#part-6-benchmarks)** 是 Physics-IQ Verified、RBench 与我们内部基准上的得分。
- **[Appendix A](https://haoailab.com/blogs/fastpan2/#appendix-a-attention-cost)** 完整推演注意力的 FLOPs。

## Part 0：一次 PAN 2 调用的成本

PAN 2 的世界模拟器是一个 29B 的多模态扩散 transformer：44 个联合注意力块（每块 32 个头 × 128 维通道）在一条由文本与视频 token 拼成的序列上工作，外加一个 4 层的文本 refiner。视频先经过 Wan2.2 VAE，其 latent 有 48 个通道，在每个空间方向上比帧小 16 倍、时间上小 4 倍；transformer 再把它按 2×2 切成 patch。在 704×1248 下，每个 latent 帧是 22 × 39 = **858 个 token** 的网格，而 24 fps 下 *T* 秒的片段有 6*T* + 1 个 latent 帧。

| 片段 | 帧数 | latent 帧数 | 视频 token | 文本 token |
| --- | --- | --- | --- | --- |
| 5 秒 | 121 | 31 | 26,598 | 至多 1,536 |
| 10 秒 | 241 | 61 | 52,338 | 至多 1,536 |
| 20 秒 | 481 | 121 | 103,818 | 至多 1,536 |

提示词是 PAN 2 的结构化 JSON：视频风格、光照、视角、主体列表、首帧描述、带时间戳的事件与质量说明，由一个 9B 的 Qwen3.5 文本编码器编码。图生视频的条件不增加 token：干净的第一个 latent 帧与一个单通道掩码会堆叠在带噪 latent 的通道上（48 + 48 + 1 = 97 个输入通道）。

发布版采样器以 50 个 Euler 步、flow shift 9 积分 rectified flow。每一步分别在提示词与 PAN 2 的结构化负向提示词（一段描述要避免的伪影、按片段长度渲染的文字）上各求一次 transformer，并以 guidance 2.5 混合两者：

$$
x_{k+1} = x_k + (\sigma_{k+1} - \sigma_k)\,\big[v_\theta(x_k, \sigma_k, c_-) + 2.5\,\big(v_\theta(x_k, \sigma_k, c_+) - v_\theta(x_k, \sigma_k, c_-)\big)\big], \quad k = 0, \dots, 49.
$$

这相当于在 2.7 万到 10.4 万个 token 上做 100 次 transformer 求值，10 秒片段单是注意力每次求值就约 2 PFLOP（[Appendix A](https://haoailab.com/blogs/fastpan2/#appendix-a-attention-cost)）。我们同时攻击两个因子：更少的求值（Part 1）与更便宜的求值（Part 2）。

## Part 1：减少调用次数（DMPDD）

### 1.1 一个有 32 个输出头的学生模型

并行解码蒸馏（[Shaul et al. 2026](https://arxiv.org/abs/2607.26004)）只改动 transformer 的最后一层。PAN 2 的输出投影被复制 **32 份**，因此一次前向产出 32 个速度预测 $q_0, \dots, q_{31}$，对应固定细时间网格的每个区间各一个：

$$
u_j = 0.999\,(1 - j/32), \qquad \sigma(u) = \frac{s\,u\,M}{u\,(s-1) + M}, \quad s = 9,\ M = 0.999.
$$

该网格在基时钟 $u$ 上均匀分布，每个区间的噪声水平由 PAN 2 自己的 flow shift 给出。头 $j$ 是在第 $j$ 个区间上保持常数的速度 $\epsilon - x_0$，因此一个从节点 $n$ 出发、持有头 $n, \dots, n+b-1$ 的调用把 latent 推进为

$$
x_{u_{n+b}} = x_{u_n} + \sum_{j=n}^{n+b-1} \big[\sigma(u_{j+1}) - \sigma(u_j)\big]\, q_j(x_{u_n}, u_n).
$$

全部 $b$ 个头都来自调用起点处的**一次**前向：学生模型学会了并行地预测轨迹在接下来 $b$ 个区间内的走向。推理时，一个块内的各头在线性层内部混合，因此一次调用的开销不超过一次 PAN 2 前向。$b = 4$ 时，8 次调用即可覆盖整个网格。

![噪声水平随采样进程的变化。PAN 2 走 50 个小步；FastPAN2 走 8 次调用，每次积分 32 区间网格中的 4 个子区间。](https://haoailab.com/blogs/fastpan2/img/fig_schedule.svg)

图 1. PAN 2 的 50 步对比 FastPAN2 的 8 次调用。每次调用预测 4 个头，积分 32 区间网格中的 4 个区间。

![32 个细网格头被分成 8 组、每组 4 个头，每组一次调用。](https://haoailab.com/blogs/fastpan2/img/fig_heads.svg)

图 2. FastPAN2 的 32 个头被划分成 8 个融合块，每块 4 个头。

### 1.2 一次前向，两个损失

DMPDD 同时用两个目标训练学生。学生的每一步都抽取一条训练片段，在 8 次调用的划分上选一个调用边界 $u_n$，把片段的 latent 加噪到该水平，然后把稀疏学生模型跑**一次**。这一个预测会被使用两次。

**DMD 一半（分布匹配）。**从 $u_n$ 积分学生全部的头到网格末端，得到一个干净估计 $\hat x_0$，即 DMD2 单步预测的多头版本。$\hat x_0$ 被重新加噪到一个随机 score 时刻 $\tau$，再由两个网络为它打分：冻结的**教师**（PAN 2，稠密注意力），以 guidance 2.5 对抗结构化负向提示词；以及一个可训练的 **critic**（PAN 2 的稠密副本），追踪学生自身输出的分布。学生的梯度是两个分数之差，再经 $\hat x_0$ 回传：

$$
\nabla_\theta \mathcal{L}_{\text{DMD}} \;\propto\; \mathbb{E}_{\tau,\,\epsilon}\Big[\big(s^{\,\text{cfg}=2.5}_{\text{critic}}(\tilde x_\tau, \tau) - s^{\,\text{cfg}=2.5}_{\text{teacher}}(\tilde x_\tau, \tau)\big)\,\frac{\partial \hat x_0}{\partial \theta}\Big], \qquad \tilde x_\tau = (1-\sigma_\tau)\,\hat x_0 + \sigma_\tau\,\epsilon.
$$

这正是 8 次调用也能产出锐利样本的原因：对学生的评判基于它产出的分布，而不是对某条教师轨迹的复现。

**PDD 一半（轨迹匹配）。**在当前调用的块内采样一个头 $k$。学生自己的各头从 $u_n$ 积分到 $u_k$（不带梯度），教师同样以 guidance 2.5 给出该点的速度。头 $k$ 向它回归：

$$
\mathcal{L}_{\text{PDD}} = \big\| q_k(x_{u_n}, u_n) - v^{\,\text{cfg}=2.5}_{\text{teacher}}(x_{u_k}, u_k) \big\|^2 .
$$

这把每个头都锚定在教师的流上，使学生保持在 PAN 2 的轨迹上，同时 DMD 让它更锐利。学生损失为 $\mathcal{L}_{\text{DMD}} + 0.3\,\mathcal{L}_{\text{PDD}}$。

**critic** 在其余步骤上训练，对学生干净估计做流匹配（其损失在 $x_0$ 空间计算）。学生每更新一次，它更新四次。它的条件 dropout 是关闭的，因此保留教师的无条件分支，而不是从学生样本重新学一个。

![DMPDD 循环：一条训练片段被加噪并跑一次稀疏学生；它的各头给出一个干净估计，由教师与 critic 打分（DMD 损失），另有一个头与教师的速度做匹配（PDD 损失）。](https://haoailab.com/blogs/fastpan2/img/fig_dmpdd.svg)

图 3. 学生的一次前向同时喂给两个损失。教师与 critic 保持稠密；只有学生是稀疏的。

### 1.3 蒸馏 guidance 与条件信息

- **guidance 被蒸馏。**教师的分数、critic 的分数与 PDD 目标都使用 guidance 2.5 对抗 PAN 2 的结构化负向提示词——这正是 PAN 2 自己的发布设置。三处使用同一尺度很重要：尺度不一致会把学生往两个方向拉。学生采样时完全不做无条件前向。
- **图生视频。**与 PAN 2 自己的训练和采样器一样，干净的第一个 latent 帧只通过条件通道进入；状态本身在每一帧都被加噪并积分。无论哪个角色，guidance 都不碰首帧：只取条件预测。在因果的 Wan2.2 VAE 下，预编码片段的第一个 latent 帧只编码其第一个像素帧，因此训练无需单独的图像编码。
- **score 时刻。**score 时刻的基时钟 $u$ 在 $[0.001, 0.999]$ 上均匀抽取，不做额外的 score 时刻偏移，再由 PAN 2 的 flow shift 9 映射到噪声水平，因此大部分打分发生在高噪声处。

## Part 2：降低单次调用成本（VSA2）

经过 Part 1，每次调用仍要对多达 10.4 万个视频 token 做注意力。注意力随序列长度的平方增长：20 秒时它是前向中最大的一块。FastPAN2 在蒸馏的同时，把学生的稠密注意力替换为 **VSA2**（[Zhang et al., ICML 2026](https://arxiv.org/abs/2609.32882)）——我们的[视频稀疏注意力](https://arxiv.org/abs/2505.13389)（Video Sparse Attention）的后继者。教师与 critic 保持稠密。

### 2.1 块与瓦片

序列被切成 128 行一块。文本在最前，作为稠密的前缀块。视频随后，在 latent token 网格上切成 **4 × 4 × 8 的瓦片**（时间 × 高 × 宽）。不完整的瓦片在时间维排在最前、在高度与宽度维排在最后，因此当片段有 4*k* + 1 个 latent 帧时（每个偶数秒长度都是如此，比如 10 秒），第一个 latent 帧独占一个时间瓦片。10 秒时，61 × 22 × 39 的网格变成 16 × 6 × 5 = **480 个瓦片**。

### 2.2 路由器、精细分支、粗粒度分支与门控

![VSA2 层：按 128 行分块；一个基于 2x2x2 窗口的无梯度路由器逐头挑选瓦片对；精细分支在被保留的瓦片内做注意力，粗粒度分支在块均值之间做注意力，一个零初始化的门控把二者合并。](https://haoailab.com/blogs/fastpan2/img/fig_vsa2.svg)

图 4. VSA2 的一个注意力层，按单个头绘制。

- **路由器（无梯度）。**query 与 key 在 2×2×2 的窗口上做均值池化，每个瓦片 16 个窗口。每个 query 窗口对所有 key 窗口做一次 softmax，概率再池化回瓦片对。每个头保留 $N_v^2$ 个视频瓦片对中最优的 $N_v \times K$ 个，外加对角线，其中 $K = \lceil 0.1\,N_v \rceil$（稀疏度 0.9）。预算按得分摊到各 query 瓦片：内容繁忙的瓦片可以多读，静态的少读。文本 key 始终保留。
- **精细分支。**每个 query 行对它保留的瓦片内的各行做精确注意力。10 秒时一个视频 query 大约读取 52,850 个 key 中的 6,650 个。
- **粗粒度分支。**Q、K、V 按 128 行的块做均值池化，所有块均值之间的注意力是稠密的。这很便宜（10 秒时约 480 个块），并承载精细分支跳过的全局上下文。
- **门控合并。**一个学习到的投影为每行、每个头、每个通道给出一个门控：

$$
\text{out} = \text{Attn}\big(q, K_{\text{kept}}, V_{\text{kept}}\big) + g \odot \text{Attn}\big(\bar q, \bar K, \bar V\big), \qquad g = W_g\, x .
$$

$W_g$ 初始化为零，因此蒸馏开始时，学生的每个块都在 PAN 2 的权重上计算纯稀疏注意力，门控再学习补回多少全局上下文。路由器把它的池化粒度（2×2×2 窗口）与注意力粒度（4×4×8 瓦片）解耦，这正是让无梯度路由足够精确的原因。从一个稠密检查点出发用 VSA2 蒸馏，接近论文中所说的 *sparse rebasing*（稀疏换基）：让稀疏注意力从一个稠密预训练的模型手中接管。

### 2.3 Blackwell 上的单个融合 kernel

训练需要按 PAN 2 的形状跑 VSA2 的前向与反向，在 8 路序列并行下每张 GPU 4 个头。我们的 sm\_100a/sm\_103a kernel 把整层跑成**一次前向加一次反向**：路由器、top-K、粗粒度分支、精细分支与门控合并。它基于 `tcgen05` tensor core 指令构建，用上 tensor memory、TMA 与 cluster launch control。在单张 GB200 GPU 上，单独一层的前向加反向：

| 片段 | token 数 | VSA2（本 kernel） | 128-token 瓦片版 VSA | 稠密 flash SDPA |
| --- | --- | --- | --- | --- |
| 8 秒 | 42,554 | **1.94 毫秒** | 4.56 毫秒 | 8.75 毫秒 |
| 12 秒 | 63,146 | **3.71 毫秒** | 6.17 毫秒 | 18.85 毫秒 |
| 16 秒 | 83,738 | **6.30 毫秒** | 8.94 毫秒 | 40.06 毫秒 |
| 20 秒 | 104,330 | **9.85 毫秒** | 12.21 毫秒 | 61.90 毫秒 |
| 几何平均 |  | **4.05 毫秒** | 6.80 毫秒（1.68×） | 20.6 毫秒（5.1×） |

- **时间去向。**两个精细分支 kernel 占一次调用的 83–90%。反向那个在每个被保留的瓦片对上跑到其 tensor core 理想值的约 68%；瓶颈在于把 fp32 的 dQ 部分和排空过共享内存。
- **精确路由。**top-K 在阈值处按索引而非到达顺序打破平局，因此重复运行选中的瓦片相同。
- **两个值得了解的 bug。**这些 kernel 最初只为 sm\_100 做了架构守卫。在 B300（sm\_103）上，它们被编译成空函数体：正常启动、什么也不写、也不报错。现在每个 kernel 在未适配的架构上都会主动陷入（trap）。其二，一个早期的 128 瓦片 VSA kernel 在 B300 上因手工解码的 cluster-launch-control 响应而丢失工作项；VSA2 改用文档化的解码方式，在始终有一个 all-gather 在途的情况下通过了 346 万次前向与反向调用，没有 NaN，也没有运行间差异。

在 B300 的完整注意力层（含把各行放入瓦片）上，5–20 秒片段中 VSA2 的前向与反向比之前的 128 瓦片 VSA 层快 1.24–1.48 倍。

### 2.4 稀疏性为每次前向省下什么

![单张 B300 上每次采样前向的 transformer 时间：稠密为 1.10、2.81、7.97 秒，VSA2 为 1.02、2.17、4.77 秒，分别对应 5、10、20 秒。](https://haoailab.com/blogs/fastpan2/img/fig_forward.svg)

图 5. 单张 B300 上每次采样每次前向的 transformer 时间，稠密 PAN 2 对比 VSA2 学生。

注意力只做稠密 FLOPs 的 13–17%，但一次前向还要跑 29B 参数的线性层，稀疏性动不了它们。因此节省随片段变长而增大：5 秒 1.08 倍、10 秒 1.29 倍、20 秒 **1.67 倍**。（稠密 PAN 2 会把两次 guidance 前向合并成批，使其单样本成本略低，因此这些比值偏保守。）

## Part 3：数据与训练

### 3.1 数据

FastPAN2 在 **100 万条视频片段**上训练，分辨率 704×1248、24 fps、长 5 至 20 秒，来自 PAN 2 的监督微调分布。

- **只预编码一次。**每条片段用 Wan2.2 VAE 编码一次，存为形状 [48, T, 44, 78] 的 latent。训练从共享存储读取 latent，从不解码视频。
- **全长训练。**片段按全长在精确长度桶中训练：每一步每个副本训练同长的片段，序列并行组无需 padding 即可步调一致。
- **提示词在线编码。**提示词是 PAN 2 的结构化 JSON，训练时由 9B 文本编码器编码，每次从锁页主机内存流式传入一层，因此两次编码之间不占 GPU 显存。
- **任务配比沿用 PAN 2。**每条片段以 0.3 的概率为图生视频，否则为文生视频，即 PAN 2 自己的预训练与微调比例。抽样是随机种子与片段 id 的固定函数，因此序列并行组的每个 rank 和每次续训运行的结果都一致。

![片段长度配比：19.6% 为 5-8 秒，26.4% 为 8-12 秒，24.2% 为 12-16 秒，29.4% 为 16-20 秒；任务配比 70% 文生视频、30% 图生视频。](https://haoailab.com/blogs/fastpan2/img/fig_data.svg)

图 6. 100 万条训练片段的长度与任务配比。平均片段长 12.7 秒。

从提示词看，片段大多是第三人称视角（约 85%），约 10% 第一人称，少量航拍。生活方式、电影感、纪录片、自然、野生动物、教程与烹饪是最大的几类风格。另有一个 64 条片段的验证集，跨 14 个世界模型与物理主题（液体、碰撞、可变形体、断裂、火焰、颗粒介质、工具、载具、第一人称与航拍镜头运动、动物、体育、天气与机械）挑选，从不参与训练。

### 3.2 训练设置

|  |  |
| --- | --- |
| 并行 | 每个模型副本内部为序列并行 + FSDP，副本之间为数据并行 |
| 全局 batch | **512 条片段** |
| 优化器 | AdamW，β = (0.9, 0.999)，权重衰减 0.01，学生与 critic 恒定学习率 **5e-6** |
| 更新比例 | 学生每更新一次，critic 更新 4 次 |
| 损失 | DMD + 0.3 × PDD；教师分数、critic 分数与 PDD 目标均为 guidance 2.5 |
| 精度 | 学生与 critic 用 fp32 主权重与 bf16 计算；冻结教师以 bf16 存储 |
| 稳定性 | 梯度裁剪阈值 1.0 |

- **显存。**每个模型副本里住着三个 29B 角色：两个可训练角色带 fp32 主权重、梯度与两份 Adam 矩估计，加上 bf16 的教师，激活之前的模型状态约每卡 123 GB。每个副本都在 NVLink 域内，因此序列 all-to-all 与权重 gather 保持本地，只有梯度 all-reduce 跨网络。
- **通信。**跨数据并行副本的梯度 all-reduce 每步只跑一次，而不是每个 micro-batch 一次。FSDP 在本地对前面各 micro-batch 的分片求和。
- **融合 kernel。**每个块的 Q/K RMSNorm + RoPE 与 LayerNorm + 调制作为融合 Triton kernel 运行，前向反向皆是。学生推理时沿用同一批融合 kernel。
- **容错。**定期保存可恢复的训练状态，任何中断的运行都能从最新完整状态干净地续训。

## Part 4：速度

以下所有耗时均为 B300 GPU 上预热后的端到端文生视频 **MP4** 延迟（从提示词到保存的 MP4 文件），覆盖 1、2、4、8 张 GPU 与 5、10、20 秒片段，24 fps。图生视频的耗时与之相差不超过 0.1–0.3 秒。**FastVideo 中的基础 PAN 2** 是 50 步、guidance 2.5 的采样器（`1248×704`），与 FastPAN2 用完全相同的解码与融合 kernel 运行。**Cosmos3-Super** 跑在 `1280×720`（35 步、CFG 6.0、shift 10.0、SeaCache 关、guardrails 关、`--parallelism-preset=latency`）。**UniServe 中的 FastH3**（`FastVideo-FastH3-8-Step-V2`、BF16 `quality`、8 步、VSA-H3 0.8 + CUDA graphs）跑在 `1344×768`、带同步音频，并被 UniServe 硬性限制在 **15 秒**。

![八张 B300 GPU 上的端到端 MP4 延迟。5 秒：Cosmos3-Super 39.0 秒，基础 PAN 2 21.32 秒，FastH3 UniServe 5.22 秒，FastPAN2 2.69 秒。10 秒：88.5、46.42、8.48、4.71 秒。20 秒（FastH3 上限 15 秒）：250.0、121.87、13.32、9.03 秒。](https://haoailab.com/blogs/fastpan2/img/fig_latency.svg)

图 7. 八张 B300 GPU 上每个视频的端到端 MP4 延迟（对数刻度；越低越好）。

| GPU 数 | 片段 | **FastPAN2（MP4 ↓）** | FastH3 UniServe（MP4 ↓） | FV 中的基础 PAN 2（MP4 ↓） | Cosmos3-Super（MP4 ↓） | 对基础 PAN 2 ↑ | 对 Cosmos3 ↑ | 对 FastH3 ↑ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 8 | 5 秒 | **2.69 秒** | 5.22 秒 | 21.32 秒 | 39.0 秒 | **7.94×** | 14.53× | 1.95× |
| 8 | 10 秒 | **4.71 秒** | 8.48 秒 | 46.42 秒 | 88.5 秒 | **9.85×** | 18.78× | 1.80× |
| 8 | 20 秒 *（H3：15 秒）* | **9.03 秒** | 13.32 秒 *（15 秒）* | 121.87 秒 | 250.0 秒 | **13.49×** | 27.68× | 1.47× *（1.97×/秒）* |
| 4 | 5 秒 | **3.66 秒** | 5.80 秒 | 36.75 秒 | 64.0 秒 | **10.05×** | 17.50× | 1.59× |
| 4 | 10 秒 | **6.97 秒** | 12.12 秒 | 85.94 秒 | 159.0 秒 | **12.32×** | 22.80× | 1.74× |
| 4 | 20 秒 *（H3：15 秒）* | **13.99 秒** | 21.18 秒 *（15 秒）* | 231.29 秒 | 467.0 秒 | **16.53×** | 33.37× | 1.51× *（2.02×/秒）* |
| 2 | 5 秒 | **5.95 秒** | 9.98 秒 | 67.59 秒 | 106.0 秒 | **11.36×** | 17.82× | 1.68× |
| 2 | 10 秒 | **11.52 秒** | 21.37 秒 | 163.09 秒 | 283.0 秒 | **14.15×** | 24.56× | 1.85× |
| 2 | 20 秒 *（H3：15 秒）* | **24.16 秒** | 37.85 秒 *（15 秒）* | 445.68 秒 | 871.0 秒 | **18.44×** | 36.05× | 1.57× *（2.09×/秒）* |
| 1 | 5 秒 | **9.12 秒** | 18.16 秒 | 113.02 秒 | 197.0 秒 | **12.39×** | 21.59× | 1.99× |
| 1 | 10 秒 | **18.94 秒** | 42.00 秒 | 285.12 秒 | 546.0 秒 | **15.05×** | 28.83× | 2.22× |
| 1 | 20 秒 *（H3：15 秒）* | **41.54 秒** | 74.66 秒 *（15 秒）* | 824.89 秒 | 1,687.0 秒 | **19.86×** | 40.61× | 1.80× *（2.40×/秒）* |

表 1. 在 1、2、4、8 张 B300 GPU 上的端到端 MP4 延迟（↓ 越低越好）与 FastPAN2 加速比（↑ 越高越好）。

在单张 B300 上，FastPAN2 生成 5、10、20 秒片段（MP4）分别需要 **9.12 秒、18.94 秒和 41.54 秒**——比 50 步的基础 PAN 2 最多快 19.9 倍（20 秒时 `19.86×`），比 Cosmos3-Super 最多快 40.6 倍（20 秒时 `40.61×`）。即使只有一张 B300 跑 FastPAN2（`41.54 秒`），也比 8 张 B300 的 Cosmos3-Super（`250.0 秒`）快 6.0 倍、比 8 张 B300 的基础 PAN 2（`121.87 秒`）快 2.9 倍。在 8 张 B300 GPU 上，FastPAN2 用 **4.71 秒**（`2.12×` 实时）渲染一段 10 秒 MP4、用 **9.03 秒**（`2.21×` 实时）渲染一段 20 秒 MP4，比 PAN 2 的单卡发布版启动器（`149.7 / 361.5 / 975.6 秒`）快 **56–108 倍**。对比 UniServe FastH3（它在 `1344×768` 下多渲染 `1.175×` 像素，还带经 CUDA graph 的同步音频），FastPAN2 在对齐的 5–10 秒上快 **1.59×–2.22×**，并且生成一段 20 秒片段的总耗时比 FastH3 的 15 秒上限少 **1.47×–1.80×**（按每视频秒计快 `1.97×–2.40×`）。

相对基础 PAN 2 的加速比随片段变长和 GPU 数减少而增大——从 8× B300、5 秒的 **7.94×** 到 1× B300、20 秒的 **19.86×**——因为固定的非 transformer 成本（文本编码、VAE 解码、主机传输与 MP4 编码）在 8 卡短片段中占比更大，而 VSA2 的 90% 稀疏度避免了稠密注意力在 20 秒时的平方级爆炸（图 5）。

![FastPAN2 八次调用的 MP4 延迟拆解（8 张 B300）：5 秒 2.69 秒（去噪 1.23、文本+VAE+主机 0.89、MP4 编码 0.57），10 秒 4.71 秒（去噪 2.37、文本+VAE+主机 1.26、MP4 编码 1.08），20 秒 9.03 秒（去噪 4.97、文本+VAE+主机 2.10、MP4 编码 1.96）。](https://haoailab.com/blogs/fastpan2/img/fig_breakdown.svg)

图 8. 八张 B300 GPU 上 FastPAN2 端到端 MP4 时间的去向。

只有 8 次调用之后，transformer 之外的部分开始变得重要。对 FastVideo 的 PAN 2 流水线的三处改动把它们压得很小：

- **一个 Wan2.2 VAE 解码 kernel。**它取代参考流水线的 fp32 解码。单卡上一段 20 秒片段的解码从 20.1 秒降到 2.7 秒，与 fp32 解码的 SSIM 为 0.998–0.999。
- **拆分解码。**解码被切分到序列并行的各张 GPU 上，8 张卡解码一段 20 秒片段只需 0.47 秒。
- **推理时的融合 kernel。**学生用与训练时相同的融合 Q/K-norm + RoPE 与 LayerNorm + 调制 kernel 采样，其 VSA2 瓦片直接写进 kernel 的布局。

## Part 5：竞技场

基准测试只能捕捉质量的某些侧面。为了弄清人们是否真的更偏好这些视频，我们办了一场盲测配对竞技场（arena）。评分者并排看到同一提示词下的两个视频，来自随机抽取的两个模型，选出更好的一个或判为平局。

- **提示词。**141 条，5–20 秒，文生视频与图生视频皆有：人体运动、体育、手部操作、物理、镜头运动与美学。
- **PAN 2 系模型。**FastPAN2 与 PAN 2（50 步，guidance 2.5）用相同的随机种子渲染相同提示词，提示词被改写为 PAN 2 的结构化提示词。
- **外部基线。**
  - **[FastH3](https://haoailab.com/blogs/fasth3-v21/)**，8 步，仅文生视频，最长 15 秒、1344×768。
  - **Cosmos3-Super**，35 步，guidance 6，1280×720 下 8.2 秒，提示词经其自带模板扩写。
- **编码。**所有视频都经同一编码器重新编码。

![竞技场胜率与 95% 区间：FastPAN2 0.60，PAN 2 0.58，FastH3 0.43，Cosmos3-Super 0.34。](https://haoailab.com/blogs/fastpan2/img/fig_arena.svg)

图 9. 对阵池中其余模型的胜率，平局计半分，附 95% bootstrap 区间。

| FastPAN2 的对手 | FastPAN2 胜率（平局 = ½） | 胜 | 负 | 平 |
| --- | --- | --- | --- | --- |
| PAN 2，50 步 + CFG | **56%** | 40% | 28% | 32% |
| FastH3，8 步 | **61%** | 57% | 35% | 9% |
| Cosmos3-Super | **70%** | 61% | 21% | 18% |

表 2. FastPAN2 的正面对决（平局计半分的胜率，以及胜/负/平的分布）。

FastPAN2 与它的教师在统计上打平：两者的区间几乎完全重叠，正面对决中 FastPAN2 以 56% 的胜率（平局计半分）略占上风。**前向次数少 12.5 倍、注意力 90% 稀疏，没有带来任何可测得的偏好损失。**两者都优于 FastH3 与 Cosmos3-Super。按任务拆分，FastPAN2 在文生视频上的胜率是 0.60，图生视频上也是 0.60。

### 并排对比

[对比视频：柔道](https://haoailab.com/blogs/fastpan2/media/compare-judo.mp4)

左：PAN 2，100 次前向。右：FastPAN2，8 次前向。「两名武者在软垫上缠斗抢把；蓝衣女子转身切入，把白衣男子扛上自己的髋，将他摔背着地，并保持抓袖控制。」

[对比视频：游泳](https://haoailab.com/blogs/fastpan2/media/compare-swimmer.mp4)

左：PAN 2。右：FastPAN2。提示词与随机种子与顶部视频相同。

### 更多 FastPAN2 样例

以下均为来自竞技场集合的 8 次调用 FastPAN2 渲染结果。说明文字给出的是简短提示词，采样前会被改写为 PAN 2 的结构化提示词。

[样例视频：猫](https://haoailab.com/blogs/fastpan2/media/gallery-cat.mp4)

10 秒。「一只猫跳上厨房台面，嗅了嗅一杯水，用一只爪子轻碰杯沿，看着杯子原地晃动。」

[样例视频：敏捷赛](https://haoailab.com/blogs/fastpan2/media/gallery-agility.mp4)

6.2 秒。「一只黑白花色的边牧与身穿紫色服装的训犬员在室内敏捷赛道上并肩奔跑，跨越栏架、进出弧形隧道，并通过一个转动的跷跷板。」

[样例视频：缆车](https://haoailab.com/blogs/fastpan2/media/gallery-cable-car.mp4)

10 秒。「在一处高海拔观景台，崎岖的地势倾入雾气弥漫的山谷。一辆缆车悄然滑过一道深壑。」

[样例视频：轮胎](https://haoailab.com/blogs/fastpan2/media/gallery-tire.mp4)

10 秒，图生视频。「一只沉重的汽车轮胎在混凝土上碾过一个绿色瓶子，把它压扁。被困的液体从破碎的瓶子中迸出，在地面蔓延成一滩不断扩大的水洼。」

[样例视频：下坡骑行](https://haoailab.com/blogs/fastpan2/media/gallery-downhill.mp4)

20 秒。「一名第一人称视角的下坡骑行者从拥挤的高架出发点出发，沿人工修建的坡道下降，穿过下层广场，继续驶入一条狭窄的砖石楼梯小巷。」

[样例视频：鞍马](https://haoailab.com/blogs/fastpan2/media/gallery-pommel-horse.mp4)

10 秒。「一名男子在鞍马上做体操动作，双臂支撑身体、双腿做流畅的圆周摆动，最后以干净的下法结束。」

## Part 6：基准测试

竞技场问人们更喜欢哪个视频。基准测试则用自动评分问更窄的问题：物理是否正确延续、机器人是否完成任务、视频是否遵循提示词。我们在其中三个基准上为 FastPAN2 打分。每个都沿用与 PAN 2 自己评估时相同的协议、提示词、首帧与随机种子，只换模型。

- **[Physics-IQ Verified](https://github.com/google-deepmind/physics-IQ-benchmark)。**198 条真实物理事件的图生视频片段，每条从事件开始的那一帧延续，并与真实影像对比。用上游评估器在 4 个随机种子下打分，使用 PAN 2 最佳提交的提示词。
- **RBench。**650 个机器人图生视频任务（单臂与双臂、人形、四足、操作、长时程规划），按任务完成度与运动质量评判。8 秒片段、3 个随机种子，用 PAN 2 的评判器与设置。在我们这套栈上重新为 PAN 2 自己的片段打分为 54.71，其自报值为 54.54。
- **内部基准。**500 条提示词、3 个随机种子，由一个视觉语言模型评判。
  - **能力（Capability）：**300 条文生与图生视频提示词，10–20 秒。
  - **TSR：**200 条 20 秒的多步规划，按已完成步骤的比例打分。

| 基准测试 | PAN 2，100 次前向 | **FastPAN2，8 次前向** | FastPAN2 − PAN 2 |
| --- | --- | --- | --- |
| Physics-IQ Verified（198 条片段 × 4 个 seed） | 50.41 ± 0.77 | **48.24 ± 0.93** | −2.17 [−3.97, −0.32] |
| RBench（650 个任务 × 3 个 seed） | 54.71 ± 0.84 | **56.97 ± 0.86** | +2.25 [+0.72, +3.80] |
| 内部能力基准（300 条提示词 × 3 个 seed） | 84.48 ± 0.08 | **83.95 ± 0.10** | −0.53 |
| 内部 TSR 步骤完成率（200 条规划 × 3 个 seed） | 75.10 ± 1.51 | **74.17 ± 0.16** | −0.93 |

表 3. FastPAN2 对比 PAN 2（50 步 + CFG）。各 seed 上的均值 ± 标准差；配对差值附 95% bootstrap 区间。

在我们的内部基准上，FastPAN2 两项指标都与教师相差不到一分。RBench 上它领先 2.3 分，区间远离零，单臂与四足任务提升最大。Physics-IQ 上它落后 2.2 分，这一差异同样真实。缺口来自追踪运动随时间变化的两项分数，而学生在「物体最终位置」上得分更高。这与评分者的观感一致：FastPAN2 的文生视频片段比 PAN 2 的动得略少。

## 综合来看

- **更少的调用。**PDD 的 32 头学生与 DMD critic 把 50 个带引导的步变成 8 次无引导调用。
- **更省的调用。**同一阶段训练的 VSA2 去掉 83–87% 的注意力 FLOPs。
- **单阶段训练。**直接在 100 万条全长 5–20 秒片段上蒸馏，一次运行同时对齐文生视频与图生视频。
- **推理。**快速 VAE 解码与融合 kernel 让流水线其余部分不至吃掉收益。

最终，8 张 B300 GPU 用 **4.71 秒**渲染一段 10 秒、704×1248 的 MP4 世界模型 rollout（20 秒为 **9.03 秒**）——比 50 步 PAN 2 最多快 19.9 倍——而人们偏好它的频率与偏好它源模型的频率相当。

## 附录 A：注意力成本

按每个层、每个头计，头维度 $d = 128$，$N_v$ 个视频 token，$L$ 个文本 token（下文 $L = 512$），$N = N_v + L$：

$$
F_{\text{dense}} = 4\,d\,N^2,
$$
$$
F_{\text{VSA2}} = \underbrace{4\,d\,\big[N_v\,(128K + L) + L\,N\big]}_{\text{fine}} + \underbrace{4\,d\,\lceil N/128 \rceil^2}_{\text{coarse}} + \underbrace{2\,d\,(N_v/8)^2}_{\text{router}}, \qquad K = \lceil 0.1\, n_t \rceil,
$$

其中 $n_t$ 是视频瓦片数。文本 query 稠密地做注意力，每个视频 query 保留全部文本 key。

| 片段 | $N_v$ | 瓦片数 $n_t$ | $K$ | 每个视频 query 读取的 key | 稠密，每次前向（44 层 × 32 头） | VSA2 / 稠密 |
| --- | --- | --- | --- | --- | --- | --- |
| 5 秒 | 26,598 | 270 | 27 | 27,110 中的 3,968 | 0.52 PFLOP | 17.0% |
| 10 秒 | 52,338 | 480 | 48 | 52,850 中的 6,656 | 2.01 PFLOP | 14.2% |
| 20 秒 | 103,818 | 930 | 93 | 104,330 中的 12,416 | 7.84 PFLOP | 13.1% |

- **路由器很便宜。**它只花费稠密注意力的 0.8%：它只为池化后的窗口打分，每个窗口 8 个 token。
- **算术上的节省不等于时间上的节省。**瓦片在网格边缘有填充，softmax 与门控增加工作量，kernel 只跑到其下限的约一半。实测的 transformer 节省（图 5）还包含线性层，而稀疏性动不了线性层。

## 致谢

FastPAN2 构建于 [PAN 2](https://github.com/ifm-ai/PAN2) 及其发布版之上。PDD 来自 NVIDIA 的 FastGen 团队，VSA2 来自 [Zhang et al.](https://arxiv.org/abs/2609.32882)。感谢在竞技场中投票的各位评分者。

## 引用

```
@misc{fastpan2_2026,
  title  = {FastPAN2: Distilling a 29B World Model to 8 Steps with VSA2},
  author = {IFM PAN \& FastVideo Team},
  year   = {2026},
  month  = {December},
  url    = {https://ifm.ai/blog/fastpan2 \& https://haoailab.com/blogs/fastpan2/}
}
```
