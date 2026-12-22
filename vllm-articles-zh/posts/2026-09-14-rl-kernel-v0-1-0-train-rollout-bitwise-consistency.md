---
title: "vime × RL-Kernel × AMD：ROCm 上的训练-Rollout 逐位一致性"
title_en: "vime × RL-Kernel × AMD: Bitwise Train–Rollout Consistency on ROCm"
date: 2026-09-14
source: https://vllm.ai/blog/2026-09-14-rl-kernel-v0-1-0-train-rollout-bitwise-consistency
crawled: 2026-12-22
translated: 2026-12-22
---

# vime × RL-Kernel × AMD：ROCm 上的训练-Rollout 逐位一致性

> 原文：[vime × RL-Kernel × AMD: Bitwise Train–Rollout Consistency on ROCm](https://vllm.ai/blog/2026-09-14-rl-kernel-v0-1-0-train-rollout-bitwise-consistency) · vLLM 博客

作者：RL-Kernel 团队、vime 团队和 AMD 团队

[#reinforcement-learning](https://vllm.ai/blog/tags/reinforcement-learning)[#post-training](https://vllm.ai/blog/tags/post-training)[#performance](https://vllm.ai/blog/tags/performance)[#hardware](https://vllm.ai/blog/tags/hardware)[#ecosystem](https://vllm.ai/blog/tags/ecosystem)

- vime 把 Megatron 训练、vLLM rollout（RL 中的推理生成阶段）和 Data Buffer 连接成一个完整的 RL 后训练工作流。RL-Kernel 让 Megatron 和 vLLM 在计算 logprob（对数概率）时遵循同一个数值执行契约。
- 在 AMD Instinct MI300X 上的端到端 Qwen3-8B GRPO 实验中，vime + RL-Kernel 严格路径连续运行了 200 步，全程 mismatch\_count = 0 且 max\_abs\_diff = 0。
- 本文解释训练-Rollout 不一致为何会出现、vime 和 RL-Kernel 如何分工，以及我们如何在保留原生 ROCm 执行路径的同时实现并验证逐位（bitwise）一致性。

## 为什么 RL 训练需要训练-Rollout 数值一致性

训练和 rollout 通常使用不同的执行引擎和算子。即使模型、权重和输入完全相同，kernel、并行策略和归约顺序上的差异也可能产生不同的 logprob。

这是 RL 系统中长期存在的问题，因为它会影响重要性比率、rollout-训练 KL 诊断以及裁剪（clipping）。已有工作主要聚焦 NVIDIA 平台，而在 ROCm 上的系统性探索相对有限。

在 vime × RL-Kernel 的基础上，这项工作在 AMD Instinct MI300X 上对齐了 Attention、FFN、logprob 和通信路径，实现了逐位一致的训练-Rollout 结果。

具体来说，rollout 引擎从前缀 $h_{t}$ 生成 token $a_{t}$，并记录 rollout 侧的 logprob $l_{R}^{t}$。训练引擎随后在相同权重版本下重新计算同一 token，得到 $l_{T}^{t}$。我们跟踪差值 $δ_{t}=l_{T}^{t}-l_{R}^{t}$ 以及对应的重要性比率 $ρ_{t}=exp⁡(δ_{t})$。

在策略更新之前，双方应当以相同的权重给同一个 token 打分。因此理想目标是 $δ_{t}=0$ 且 $ρ_{t}=1$。任何非零差异都会引入额外的数值性策略偏移，并可能传播到 KL 和裁剪中。这次集成的严格目标是让 logprob 差值逐位为零。

## 为什么同一个模型会产生不同的结果

GPU 使用有限精度浮点运算，每一步都可能发生舍入。考虑一个简单例子：$a=100000000$、$b=-100000000$、$c=1$。计算 $(a+b)+c$ 得到 1，而 $a+(b+c)$ 可能得到 0，因为在有限精度下 $b+c$ 可能舍回 $-100000000$。

训练和推理都会遇到这个问题。训练面向打包序列、反向传播和多 GPU 并行优化；推理则面向预填充、解码、动态 batching 和分页 KV 缓存优化。即使模型、权重和输入完全一致，两侧也可能采用不同的 block 大小、Split-K 或 Split-KV 策略、归约顺序、融合模式以及中间精度。

因此，同一个模型在训练和 rollout 中执行的浮点计算不一定相同，也无法保证 logprob 完全一致。

我们用一个数值执行契约来描述计算节点 $v$ 的可观察数值行为：

$C_{v}=(D_{v},Π_{v},T_{v},P_{v},Q_{v},A_{v})$

- $D_{v}$：输出真正依赖的元素，连同归约域。
- $Π_{v}$：归约域如何被划分成部分结果。
- $T_{v}$：部分结果被合并的顺序。
- $P_{v}$：输入、累加器、中间状态和输出的精度。
- $Q_{v}$：舍入或降精度（downcast）发生的位置。
- $A_{v}$：实际使用的数值原语，例如 exp、log、rsqrt、SiLU 和 FMA。

逐位一致性要求训练和 rollout 在被比较的前向路径上遵循同一个可观察数值契约。

## vime 对齐时间线；RL-Kernel 对齐数值执行

两者的分工是：

- **vime 对齐训练时间线：** 哪个 token batch 属于哪一步、它由哪个权重版本生成、哪条 rollout 记录进入一次更新，以及新权重何时同步到 vLLM。
- **RL-Kernel 对齐数值执行：** 哪些值参与一次计算、它们如何被划分与合并、使用哪种中间精度，以及舍入发生在哪里。

这种分工在 CUDA 和 ROCm 上是一样的，但数值规则最终必须落实到每个平台的算子、编译器和通信栈中。因此，已在 CUDA 上验证过的路径必须在 ROCm 上重新适配和验证。我们加入了确定性的基于 MFMA 的 GEMM kernel、词表归约和 HIP IPC 通信；修正了 AITER/CK Attention 的执行调度；处理了数学函数和编译器融合引起的末位（last-bit）差异；并修复了分页 KV 布局与 HIP Graph 回放中的状态问题。

经过这些适配，由 vime 对齐的权重和 token 得以沿同一条数值路径穿过训练和推理。在 8× MI300X 的 Qwen3-8B 配置上，所得 logprob 在连续 200 个训练和 rollout 步中保持逐位一致。

### 确认双方计算的是同一个对象

在比较浮点结果之前，我们先验证以下各项完全一致：

- checkpoint 与权重版本；
- 前缀、token 和有效 mask；
- 位置、RoPE、因果 mask 和填充 mask；
- 分页 KV 缓存映射后的逻辑 K/V；
- 全局序列/头/词表索引以及分片到全局的映射；
- 真实词表范围以及与比较相关的任何随机状态。

任何一项不一致，该样本就会被标记为 $comparable=false$，最终差值不会被归因于 kernel。

### 为什么 Transformer 的数值发散必须一起处理

RMSNorm、GEMM、Attention、线性 logprob 和分布式集合通信看似彼此独立的模块，但它们都在合并部分结果。block 大小、Split-K 或 Split-KV、归约树、集合通信树、exp 与 log 的实现、中间精度和融合，都可能改变合并顺序与舍入边界。

因此，Attention 的 Split-KV 合并、线性 logprob 的跨 TP 词表合并、GEMM 的 K 维归约，以及 ROCm 集合通信，是同一条数值链上的不同环节。RL-Kernel 严格路径把这些边界放在一起固定；只钉死单个 kernel 或集合通信，并不足以保证逐位一致的 logprob。

## RL-Kernel 在 vime 中固定了哪些边界

RL-Kernel 严格路径覆盖决定 logprob 的主要前向边界：

| 计算边界 | 严格路径固定了什么 |
| --- | --- |
| RMSNorm | 归约域、epsilon、残差加法与输出边界 |
| Attention | 位置、mask、逻辑分页 KV、切分策略、LSE 精度与最终类型转换 |
| GEMM 与 SwiGLU | K 维归约、累加精度、epilogue、激活与物化边界 |
| 线性 logprob | 真实词表范围、目标归属、局部归约与跨 rank 的 LSE 合并 |
| 分布式集合通信 | 载荷归属、dtype 以及固定的 rank 归约顺序 |

该契约并不要求训练和 rollout 共享所有内存布局或调度策略。两个引擎仍然可以各自优化，只要这些优化不改变被比较结果的数值语义。

## 在 ROCm 上与 vime 一起完成的 200 步对齐实验

我们在完整 vime 工作流（Megatron 训练 + vLLM rollout）中，在 ROCm 上完成了严格的 200 步验证，全程零不匹配。vime 负责 rollout、训练、权重同步和样本生命周期，RL-Kernel 则对齐同一管线中计算 logprob 所用的数值执行路径。

### 实验设置

| 项目 | 配置 |
| --- | --- |
| 模型 / dtype | Qwen3-8B / BF16 |
| 硬件 | 1 节点，8× AMD Instinct MI300X 192GB |
| Megatron | TP4 / CP2 / PP1，使用 8 个 GPU |
| Rollout | 2 个 vLLM 引擎，各 TP4 |
| 部署 | Actor 与 rollout 同机共置 |
| 时长 | 200 个 rollout/训练步 |
| 数据集 | dapo-math-17k |
| 随机种子 | 训练 1234，rollout 1234 |
| 采样 | 每步 1 个 prompt × 8 个样本，全局 batch 为 8 |
| 响应上限 | 6,912 token |
| 动态 batching | 每 GPU 最多 4,096 token |
| vLLM 显存利用率 | 0.38 |
| HIP Graph | FULL\_AND\_PIECEWISE，保留生产环境的图执行路径 |
| KL 损失 | 启用，系数 0.001 |
| 验证 | 输入与源值在运行前后冻结；每一步都必须通过来源与不匹配检查 |

在严格路径的全部 200 步中，mismatch\_count 与 max\_abs\_diff 始终保持为零。

### 200 步训练轨迹

图 1 在同一条 200 步时间轴上绘制了训练-Rollout 不匹配计数和最大绝对 $Δlog⁡p$。RL-Kernel 严格路径全程保持为零，而原生 vime 每一步都出现不匹配。

![原生 vime 与 vime + RL-Kernel 的一致性对比](https://vllm.ai/blog-assets/figures/2026-09-14-rl-kernel-v0-1-0/rocm-bitwise-consistency.png)

原生 vime 与 vime + RL-Kernel 的一致性对比

*图 1：原生 vime 与 vime + RL-Kernel 的一致性对比。*

这些信号出现在同一区间内，与持续存在的训练-Rollout 不匹配相吻合。它们共同构成了严格对齐的端到端证据。实验表明，vime + RL-Kernel 能在 200 步运行中始终保持可验证的逐位一致性和更稳定的训练轨迹。

图 2 展示了 200 步内训练-Rollout logprob 平均绝对差。vime + RL-Kernel 全程保持为零。

![200 个 ROCm 步上的训练-Rollout logprob 平均绝对差](https://vllm.ai/blog-assets/figures/2026-09-14-rl-kernel-v0-1-0/rocm-mean-abs-logprob-diff.png)

200 个 ROCm 步上的训练-Rollout logprob 平均绝对差

*图 2：200 步内的训练-Rollout logprob 平均绝对差。*

## vime × RL-Kernel 在 ROCm 上的成果

- **逐位一致性：** 训练与 rollout 的 logprob 在 ROCm 上完全一致。全部 200 步中，mismatch\_count 保持为零，logprob 最大差值同样为零。
- **稳定的一致性保证：** 在 200 步端到端训练运行中始终保持零不匹配，结果更易验证和复现。
- **完整的 ROCm 执行证据：** 验证记录了运行时实际使用的 kernel、HIP Graph 执行、分页 KV、集合通信以及回退路径。
- **快速故障定位：** 算子消融（ablation）可以定位训练-Rollout 分歧开始的那个具体算子或系统边界。

在 8× AMD Instinct MI300X 上，RL-Kernel + vime 在全部 200 步中保持零不匹配。

## 当前范围与后续计划

目前的端到端验证覆盖 Qwen3-8B Dense、vime、vLLM、Megatron-LM 和 AMD Instinct MI300X。接下来，我们计划把这项工作扩展到更多 MoE 和多模态模型以及更多 AMD GPU 架构，同时继续优化 ROCm 严格路径。

## 致谢

vime、RL-Kernel 与 AMD 的这次集成离不开合作机构和开源社区的支持。

- **AMD：** Liz Li 和 Yuhan Yang，提供 AMD Instinct GPU 算力、深入的技术协作和长期支持，使 vime + RL-Kernel 在 ROCm 上的端到端验证成为可能。
- **Inferact：** Ao Shen，vime 维护者，感谢他在 vime 集成、社区协调和持续维护上的信任与支持。
- **Moore Threads：** Lei Ding，推进 RL-Kernel 的 MUSA 支持。
- **Huawei：** Yang Chen，推进 RL-Kernel 的 Ascend 支持。
- **Embedded LLM：** 支持本项目的开发与社区协作。
- **vLLM 社区：** 感谢与 RL-Kernel 的紧密协作。
- **RL-Kernel v0.1.0 核心贡献者：** Chutian Wang、Jiajie Li、Siru He、Xiaosong Ma、Kaijie Lin、Jian Zhang、Huihong Lu、Yunxiang Cai、Bosong Yang、Zhewei Liu、Houhong Liang、Ryan Huang 和 Vensen Mu。
- **PR 已合入 v0.1.0 的社区贡献者：** Xiaopeng Du、Yuepeng Pan、Yiyang Fei、Ziying Tao、Zhifu Liu、Zhengtao Chen、Mengjie Li、Zien Liu，以及 GitHub 用户 haoruilee、luoyueyuguang、hongleng 和 smarslou。

实现已在 [RL-Kernel](https://github.com/RL-Align/RL-Kernel) 仓库开源。欢迎通过 GitHub Issues 和 Pull Requests 反馈与讨论，也欢迎帮助把训练-Rollout 一致性支持扩展到更多模型、硬件平台和 RL 后训练负载。
