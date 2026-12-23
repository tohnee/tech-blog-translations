---
title: "利用 Amazon Ergo 中的激活稀疏性"
title_en: "Exploiting Activation Sparsity in Amazon Ergo"
date: 2026-12-22
source: https://vllm.ai/blog/2026-12-22-ergo-activation-sparsity
crawled: 2026-12-23
translated: 2026-12-23
---

# 利用 Amazon Ergo 中的激活稀疏性

> 原文：[Exploiting Activation Sparsity in Amazon Ergo](https://vllm.ai/blog/2026-12-22-ergo-activation-sparsity) · vLLM 博客

作者：Roberto L. Castro（Red Hat）

[#sparsity](https://vllm.ai/blog/tags/sparsity)[#kernels](https://vllm.ai/blog/tags/kernels)[#moe](https://vllm.ai/blog/tags/moe)[#performance](https://vllm.ai/blog/tags/performance)

## TL;DR

- **Ergo 对平方 ReLU（ReLU²）的使用带来了可利用的激活稀疏性。**我们的实验发现，其路由专家下投影的输入中有 84–97% 恰好为零。我们为 [Blackwell](https://github.com/vllm-project/vllm/pull/73735) 和 [Hopper](https://github.com/vllm-project/humming/pull/281) 实现的实验性 vLLM 内核无需剪枝或微调即可利用这些零。
- **在 AgentX 上，我们的 B200 原型在 4–32 个并发编程智能体会话下将每用户解码速度提升 7–10%。**使用随机提示词时，我们测得解码最快提升 **16%**。
- **收益取决于工作负载。**随着更多 token 抵达同一专家，可跳过的权重随之减少。对较大的解码步而言，稠密路径仍然更快。

## 引言

Amazon Ergo [1] 在其混合专家（MoE）层中使用平方 ReLU（ReLU²）[2] 作为激活函数。ReLU² 把所有负值变成零，这在 Ergo 中意味着每个专家下投影的输入大多恰好为零（图 1）。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/ergo-overview.html)

*图 1：穿过 Ergo MoE 层的一次真实解码步（上），以及其中一个专家的内部（下）。ReLU² 把 GEMM2（下投影）的大部分输入置零。*

稠密内核会加载下投影权重矩阵的每一行，即使路由到该专家的每个 token 都会把它乘以零。由于 GPU 在解码期间的大量时间都花在读取权重上，我们为 [Blackwell](https://github.com/vllm-project/vllm/pull/73735) 和 [Hopper](https://github.com/vllm-project/humming/pull/281) 构建了专用内核，让 vLLM 跳过这些加载。

## Ergo 的 MoE 架构

Ergo 是一个 1.1 万亿参数的 MoE 模型，它把每个 token 发送给 256 个路由专家中的 8 个以及 1 个共享专家（图 2）。每次前向传播中，每 token 约激活 550 亿参数。

在每个专家内部，我们先将隐藏状态乘以 $W_{1}$（GEMM1），施加 ReLU²，再乘以 $W_{2}$（GEMM2）。路由专家使用 MXFP4 权重，共享专家使用 BF16。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/ergo-arch.html)

*图 2：在每个专家内部，ReLU² 在 GEMM2 之前把 GEMM1 的负输出变成零。*

此前关于激活稀疏性的工作探索过跳过低于某个调优阈值的激活值 [3]，或对预训练模型微调以使用 ReLU [4]。Ergo 训练时就使用了 ReLU²，因此我们无需上述任何一步就能跳过精确为零的值。

## 刻画 Ergo 的激活稀疏性

为了测量 Ergo 有多稀疏，我们在 GSM8K 提示词上运行 vLLM（TP8/EP8），在 1 到 128 的批大小下捕获 32 个解码步内的每一次路由（一个 token 发送给一个专家算一次）。在批大小 16 下，**Ergo 路由专家的 GEMM2 输入中有 84–97% 恰好为零**，且越靠前的层越稀疏（图 3）。这些数字几乎不依赖于工作负载：换用其他提示词或更靠后的解码步，最多只会让它们变动六个百分点。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/ergo-shared.html)

*图 3：路由专家与共享专家按层和批大小统计的零输入比例与可跳过行比例。*

$W_{2}$ 中有多少可以跳过？对单个 token 而言，每个为零的输入都让我们可以跳过 $W_{2}$ 中对应的行。当多个 token 抵达同一专家时，只有当某个通道对**每个 token** 都为零时，我们才能跳过对应的行，因为专家读取的是其所有 token 所需行的并集（图 4）。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/ergo-gemm2.html)

*图 4：一次解码步中，服务不同数量 token 的专家所需的 $W_{2}$ 行。*

在批大小 16 下，路由专家可以跳过其 $W_{2}$ 行的 76–97%（取决于所在层，图 3），这是因为路由到同一专家的 token 往往会激活许多相同的通道。在图 4 中选择 **16 routes** 可以看到一个例子：这 16 个 token 总共只需要该专家 67% 的行。

即使在批大小 128 下，每个路由专家平均也只见到 4 个 token。例如在第 32 层，我们可以跳过路由专家 $W_{2}$ 行的 **59%**，而面对全部 128 个 token 的共享专家只能跳过 **7%**（图 3）。因此我们专注于路由专家，共享专家保持稠密。

## 端到端结果

我们在两个 8×B200 节点上运行 SemiAnalysis 的 AgentX 基准，一个节点负责预填充，一个负责解码。在 4–32 个并发编程智能体会话下，我们的原型在总吞吐量相近的情况下将每用户解码速度提升了 **7–10%**。在 16 个会话时，解码速度从每用户每秒 **295 token 提升到 325 token**（图 5）。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/ergo-pareto.html)

*图 5：AgentX（B200）、随机提示词与 GSM8K（H200 和 GB200）上的每用户解码速度与总吞吐量。*

### 什么时候跳过权重才划算？

随着更多 token 抵达同一专家，它们需要该专家更多的权重。最终，稀疏内核的额外开销会超过跳过行所节省的时间。

默认情况下，当每步超过 64 个 token（含草稿 token）时，我们会切换回稠密路径。我们提高了这一阈值来寻找交叉点。当每个请求有 1,024 个随机输入 token 和 1,024 个输出 token 时，稠密路径在 96 到 128 个并发请求之间反超（图 5）。

## 内核设计

理论上，跳过 $W_{2}$ 的行足够简单，但实践中，编写能高效利用这种稀疏性的内核颇具挑战。本节介绍我们如何在 Hopper 和 Blackwell 上实现这些内核。

Ergo 以 MXFP4 存储其路由专家的权重，每 32 个连续输入通道共用一个缩放系数。由于每个输入通道对应 $W_{2}$ 的一行，我们可以每次跳过 32 行来保持 MXFP4 组完整。

对于图 6 中第 32 层的典型路由，只有 **15%** 的输入通道是活跃的，但它们散布在 128 个组中的 127 个里。如果整组加载，我们最终会读取 $W_{2}$ 的 99%。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/ergo-route.html)

*图 6：某条路由的前 128 个通道（上），以及按每 32 个一组排成列的全部 4,096 个通道（下）。*

我们可以只加载需要的行，但要把它们打包到一起送给 Tensor Core 就没那么简单了。来自不同 MXFP4 组的行可能有不同的缩放系数，因此把行合并进单个 tile 时必须把这些系数考虑进去。具体做法取决于硬件。

两个内核都采用**收集式 GEMM（gathered GEMM）**的方法。设 $S$ 为一组 token 中至少对一个 token 活跃的通道列表。我们打包激活矩阵 $A$ 的这些列，并收集 $W_{2}$ 中对应的行。这样既缩短了归约维度 $K$，又不改变乘积。

$Y=AW_{2}=A[:,S]\cdot W_{2}[S,:]$

我们的 [Hopper](https://github.com/vllm-project/humming/pull/281) 和 [Blackwell](https://github.com/vllm-project/vllm/pull/73735) 内核的区别在于在哪里构建 $S$ 并打包激活（图 7）。在 Hopper 上，由一个单独的**准备内核（prep kernel）**为每个专家构建一个列表。在 Blackwell 上，GEMM2 边运行边构建列表，一次处理来自同一专家的多达 16 个 token 和 512 个通道。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/ergo-format.html)

*图 7：四个 token 使用该专家 16 个通道中的 6 个。把鼠标悬停在某个通道索引上，可以看到有多少 token 使用 $W_{2}$ 的那一行。*

### Hopper

Hopper 的 Tensor Core 缺少原生 MXFP4 支持，因此 GEMM 内核必须在软件中反量化权重。我们利用这一步把来自不同 MXFP4 缩放组的行打包进同一次 Tensor Core 运算（图 8）。

在模型加载时，我们对 $W_{2}$ 转置，使每个输入通道占据一整块连续的行。准备内核在以 BF16 打包激活值的同时施加 ReLU²。

GEMM 把列表中的行收集进共享内存。在寄存器中，它把每个 4 位权重转换为 BF16 并施加其原始的组缩放系数，然后发射 Tensor Core 矩阵乘加（MMA）指令。

我们对每个 32 位寄存器中的两个 BF16 权重施加相同的缩放系数，因此把来自同一 MXFP4 组的行成对打包。如果剩下单独一行，我们重复其索引，并把重复项对应的激活值置零，使它对求和没有贡献。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/ergo-gather.html)

*图 8：收集 128 行中的 16 行，把乘法从八次 Tensor Core 步骤减少到两次。*

在我们测量的各解码批大小下，GEMM2 都是受内存带宽限制的（见 [Roofline 分析](#roofline-分析)）。跳过行减少了权重流量，但从 BF16 改用块缩放 FP8 激活仍然需要加载同样的 4 位权重，还会增加在软件中处理 FP8 激活缩放系数的开销。因此我们预计 FP8 带来的加速很有限。

### Blackwell

Blackwell 的第五代 Tensor Core 原生支持块缩放算术。在 Blackwell 上，vLLM 默认的 Ergo 实现使用 MXFP4 权重和 MXFP8 激活，由 Tensor Core 在乘法期间直接施加缩放系数。

图 9 中的 16 个活跃通道横跨四个 MXFP4 块，但 Tensor Core 每个块只接受一组权重缩放系数。在模型加载时，我们把 $W_{2}$ 从 MXFP4 上转换为 FP8（E4M3），并对权重重新缩放，使每个输出通道拥有一个在所有输入通道之间共享的单一缩放系数。这样一来，我们就能从该专家的 $W_{2}$ 矩阵中收集任意 32 行并打包进单个块，即使它们来自不同的 MXFP4 缩放组。

在每个解码步，我们把活跃通道打包成 32 个一组的块，并按 token 为每个打包块计算相应的 MXFP8 缩放系数。内核随后收集 $W_{2}$ 中对应的行并以 FP32 累加。

由于 MXFP4 缩放系数是 2 的幂，重新缩放权重通常只是移动指数。这一转换在 63 层中的 61 层是无损的；在其余两层中，全部权重里只有约 $1.7\times10^{-5}$% 需要舍入（相对 L2 误差 $2.4\times10^{-8}$）。在我们的测试中，稀疏与稠密路径的准确率没有统计学上的显著差异。请注意，在 Hopper 上，Humming 的*稠密* W4A8 内核本来就会在每次 GEMM 调用内部执行类似的转换；由于我们把每一列的缩放系数设为用满 FP8 的整个范围，我们的实现需要舍入的权重甚至更少。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/ergo-reencode.html)

*图 9：在 Blackwell 上，把与图 8 相同的 16 个通道打包进一个 32 通道块。*

当我们在 FlashInfer 融合的 TRT-LLM MoE runner 之外运行稀疏 GEMM2 时，GB200 上的解码端到端比 vLLM 默认的稠密路径**慢 10–13%**。我们为重排 token、量化激活和合并专家输出而额外启动的内核，耗掉的时间超过了在 GEMM2 中节省的时间。

我们在 runner 内部紧随 GEMM1 之后添加了一个钩子，以便复用 TRT-LLM 的路由和 GEMM1 内核，然后运行稀疏 GEMM2，并在同一条 CUDA 流上合并专家输出。在 B300 上，这让整个 MoE 阶段提速 **1.12–1.30×**。

## 微基准测试结果

### 内核加速

我们在第 8 层重放捕获的 32 个解码步，并在冷 L2 缓存下对稀疏与稠密路径做基准测试（图 10）。

在 H200 上，稀疏 GEMM2 阶段比 vLLM 默认的 Humming W4A8 路径**快 1.7–2.1×**，比 Marlin W4A16 **快 2.1–2.9×**。随着批大小增大，Marlin 减速更快，差距还会进一步拉大。

在 B300 上，我们为整个融合 MoE 流水线计时。即使把保持不变的路由和 GEMM1 也计算在内，我们也取得了相对 TRT-LLM **1.24–1.30× 的加速**。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/ergo-micro.html)

*图 10：H200 上 GEMM2 与 B300 上完整 MoE 阶段在第 8 层的加速。*

### Roofline 分析

在我们测量的每一个批大小下，GEMM2 阶段都受内存带宽而非 Tensor Core 的限制（图 11）。跳过行用更少的字节得到相同的结果，从而抬高了内存带宽设定的性能上限。问题是内核能利用新上限的多少。

在 H200 上，稀疏内核对此利用得很少：最好情况下只能达到其上限的约三分之一，而稠密内核接近三分之二。在 B300 上，从批大小 16 起，稀疏内核可以像稠密内核一样接近其上限。然而 8 位的行要耗费两倍的字节，因此上限本身提升得较少。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/ergo-roofline.html)

*图 11：GEMM2 阶段的 Roofline。跳过行把每个点向右移，落到一条更高的上限之下。在 H200 上，这部分空间大多未被利用。*

### 为什么 8 位行在 Blackwell 上胜过 4 位行

在图 12 的所有批大小下，8 位稀疏内核都更快。在批大小 16 下，它每步读取 82 MB，几乎是 4 位内核 45 MB 的两倍，却以 **18.7 µs 而非 25 µs** 完成。

4 位内核只加载它需要的行，但这些行几乎横跨每一个 MXFP4 缩放组。它必须把权重扩展成 Tensor Core 期望的布局，处理的行数几乎与稠密内核一样多。Tensor Core 只有大约 2% 的时间在忙碌，大部分开销来自为其准备输入。

8 位内核可以把行直接复制成所需的布局，并把来自不同组的活跃行打包到一起。在批大小 16 下，它喂给 Tensor Core 约 10,000 行而不是 33,000 行，读取量也显著低于稠密 MXFP4 内核的 146 MB。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/ergo-fp4fp8.html)

*图 12：B300 上 4 位与 8 位稀疏行的对比。4 位行读取的字节最少，但 Tensor Core 仍会拿到几乎每一行，其中大多数为零。重新编码后的行读取更多字节，却只把真正要紧的行交给它。*

> **注意：**字节更少是必要条件但并不充分：在 Hopper 上，4 位解码限制了内核；在 Blackwell 上，MoE 阶段的其余部分（路由和 GEMM1）决定了天花板。

## 结论

Ergo 的 ReLU² 激活使大多数路由专家的输入恰好为零。要把这些零转化为更快的解码，需要能在处理 MXFP4 缩放系数的同时跳过单个权重行的内核。最佳收益出现在中等解码批大小下，此时读取权重占主导；对更大的解码步，稠密执行仍是更好的选择。

实验性的稀疏路径在提议的 [vLLM 实现](https://github.com/vllm-project/vllm/pull/73735)中默认关闭，Hopper 内核位于 [Humming](https://github.com/vllm-project/humming/pull/281)。相关工作正在通过 [vLLM](https://github.com/vllm-project/vllm/pull/75278) 和 [amd-kernels](https://github.com/Inferact/amd-kernels/pull/49) 把激活稀疏性带到 ROCm。

早期迹象似乎表明，类似的方法也能加速 [Mistral 5](https://mistral.ai/news/mistral-5/)。我们正将其作为后续工作研究。

## 致谢

感谢 Tyler Michael Smith（Red Hat）和 Lucas Wilkinson（Red Hat）对 Ergo 激活稀疏性的早期实验，以及他们对本文的审阅。

## 参考文献

1. Inferact and Amazon Frontier Model Research, "Day 0 support for Amazon Ergo on vLLM," vLLM Blog, Dec. 2026. [vllm.ai/blog/2026-12-01-amazon-ergo](https://vllm.ai/blog/2026-12-01-amazon-ergo)
2. D. R. So et al., "Primer: Searching for Efficient Transformers for Language Modeling," NeurIPS 2021. [arxiv.org/abs/2109.08668](https://arxiv.org/abs/2109.08668)
3. Z. Zhang et al., "ReLU² Wins: Discovering Efficient Activation Functions for Sparse LLMs," 2024. [arxiv.org/abs/2402.03804](https://arxiv.org/abs/2402.03804)
4. I. Mirzadeh et al., "ReLU Strikes Back: Exploiting Activation Sparsity in Large Language Models," ICLR 2024. [arxiv.org/abs/2310.04564](https://arxiv.org/abs/2310.04564)
