---
title: "零失配、简单的异步 RL：REINFORCE Zero、DeepSeek-V4.1 与 Kimi K3.1"
title_en: "Zero Mismatch, Simple Async RL: REINFORCE Zero, DeepSeek-V4.1 and Kimi K3.1"
date: 2026-11-06
source: https://vllm.ai/blog/2026-11-06-zero-mismatch-async-rl
crawled: 2026-12-22
translated: 2026-12-22
---

# 零失配、简单的异步 RL：REINFORCE Zero、DeepSeek-V4.1 与 Kimi K3.1

> 原文：[Zero Mismatch, Simple Async RL: REINFORCE Zero, DeepSeek-V4.1 and Kimi K3.1](https://vllm.ai/blog/2026-11-06-zero-mismatch-async-rl) · vLLM 博客

作者：Ao Shen（Inferact）、Jian Hu（NVIDIA Research）、Yan Bai（NVIDIA DevTech）、Shekhar Pandey（AMD）及 REINFORCE Zero 的作者们

[#reinforcement-learning](https://vllm.ai/blog/tags/reinforcement-learning)[#deepseek](https://vllm.ai/blog/tags/deepseek)[#kimi](https://vllm.ai/blog/tags/kimi)

**TL;DR**

- 异步 RL 更快，但它训练的是由较旧权重生成的样本。
- rollout 与学习器之间的差距有两部分。权重滞后（weight lag）平滑变化，不截断的重要性采样（IS）可以控制它。内核失配（kernel mismatch）——rollout 与训练对相同权重算出不同的数值——则上下波动，IS 压不住它。
- 把内核对齐之后，不截断的 IS 就能校正剩余的权重滞后，无需任何样本拒绝门。[REINFORCE Zero](https://github.com/hijkzzz/REINFORCE-Zero)（NVIDIA Research 与 Inferact）稳定训练了 **20,000 次更新**，在**策略滞后 64** 下仍在学习，并在内核对齐时达到同步训练训练步吞吐的 **2.40×**。
- 零失配目前已覆盖 **DeepSeek-V4.1-Flash**（DAPO rollout 步距快速基线 10% 以内）、发布当天的 **Kimi K3.1**，以及 **AMD MI355X** 上的 DeepSeek-V4-Flash 和 Kimi K3.1。
- 一切都在 [vllm-project/zero-mismatch-rl](https://github.com/vllm-project/zero-mismatch-rl)。

## 1. 从同步到异步

上个月，[我们展示了](https://vllm.ai/blog/2026-10-14-train-inference-consistency) rollout 与训练可以精确一致。在 DeepSeek-V4-Flash 上，vLLM 与训练器对每个被采样的 token 逐位产出相同的 logprob，快速内核下 rollout 吞吐量只损失 8.7%。现在有一个智能体技能（agent skill）替每个新模型完成这项对齐。

那篇文章讲的是同步 RL：没有权重滞后，零失配消除了 rollout 与训练之间唯一的差距。这篇文章讲的是异步 RL：它更快，但天然离策略。零失配在那里还重要吗？

我们用 NVIDIA Research 与 Inferact 的一篇新论文回答（Jian Hu 等）：[REINFORCE Zero: Kernel Alignment Unlocks Stable Asynchronous RL with Importance Sampling](https://github.com/hijkzzz/REINFORCE-Zero)。第 2 到 4 节的所有数字都来自这篇论文。

## 2. 异步 RL：更快，但离策略

在同步 RL 中，rollout 与训练轮流执行，彼此等待。异步 RL 让它们同时运行：学习器更新的同时，rollout 持续生成。

代价是**权重滞后**。用版本 v 的权重生成的样本，要在版本 k > v 上训练。差距 k − v 并不小：REINFORCE Zero 在数学推理上以滞后 2 和 8 运行，在智能体工具使用上以滞后 64 运行。

于是学习器总是在用较旧策略的样本训练。标准的修正是重要性采样（IS）：把每个 token 按 π / μ 重新加权，即学习器对它的概率除以 rollout 采样时记录的概率。问题是这个修正是否覆盖了全部差距。

## 3. 行为迥异的两种失配

学习器与 rollout 之间的 logprob 差距可以拆成两项：

```
log π_θk − log μ_v  =  (log π_θk − log π_θv)  +  (log π_θv − log μ_v)
                        weight lag                kernel mismatch

```

π 是学习器的计算，μ 是 rollout 引擎的计算。第二项比较的是两者在相同权重 θv 下的输出。

**权重滞后平滑变化。**它在最近的各次更新上逐级相消（telescope），当每次更新都很小时，它沿一条平滑变化的策略轨迹演进。这正是 IS 本来要校正的差距。

**内核失配上下波动。**它取决于批次构成与数值执行方式，因此即使 rollout 与学习器使用完全相同的权重，它也会引入波动。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/zero-mismatch-async-two-mismatches.html)

*图 1：DeepSeek-R1-Distill-Qwen-1.5B 上两次异步运行的重要性权重偏差 D3 峰值-中位数比（对数刻度）：内核对齐 + IS 的 REINFORCE Zero，与标准内核 + IS。来源：REINFORCE Zero，表 2。*

REINFORCE Zero 论文用 D3 度量这一点：token 上 w − 1 − log w 的每次更新平均值，其中 w 是重要性权重。w = 1 时每个 token 的项为 0，w 离 1 越远它越大。内核对齐时，D3 的峰值是其中位数的 1.50×：不截断的 IS 让剩余的权重滞后失配保持平滑、可控。标准内核下，峰值达到 442.54×：IS 之后，大幅的重要性权重波动仍然存在。

**所以先把内核那一项去掉。**剩下的就是权重滞后，而朴素的不截断 IS 能校正它——没有截断，也没有拒绝门。

## 4. REINFORCE Zero

REINFORCE Zero 就是第 3 节结论所得出的配方。它有三个部分。

### 配方

1. **对齐内核。**rollout 与学习器对相同的权重和 token 算出相同的 logprob，做法同我们上一篇文章。内核那一项精确为 0，因此剩下的任何差距都是权重滞后。
2. **用 token 级、不截断的 IS 校正权重滞后。**rollout 本来就记录了它采样的每个 token 的 logprob。学习器用自己的概率除以那个记录值，并把比值原样使用：不截断、不过滤。
3. **优化朴素的 REINFORCE。**每条回答的优势等于它的奖励减去它所在组的平均奖励。token 在一条回答内取平均。没有价值模型，没有拒绝门。

对 B 条回答的批次，设 A\_i 为第 i 条回答的优势：

```
L(θ) = − (1/B) Σ_i (1/T_i) Σ_t  A_i · π_θ(a_it | h_it) / μ_i(a_it | h_it)

```

这就是全部算法。

### 为什么用不截断的 IS

在固定历史下，把每个被采样的 token 按精确比值 w = π / μ 加权，可以使期望更新等于当前策略下的更新。截断权重通常会引入偏差。

正确的平均梯度并不足以保证训练稳定。论文在一个高斯模型中推导出精确的更新误差，表明失配会放大更新方差、收窄稳定的步长范围，即使 IS 无偏也是如此：同一个步长在没有失配时能学习，有失配时就会损失奖励。实验指出内核失配正是大幅偏移的来源（图 1），因此消除它才让不截断的 IS 保持稳定。

### 不做对齐会发生什么

论文用标准内核跑同样的异步 IS：

- rollout 到学习器的 KL 中位数在前 1,000 次与最后 1,000 次更新之间上升 **83.33×**，在线 AIME24 pass@1 从 34.27% 跌至 13.96%。内核对齐时它保持平稳。
- 截断前最大梯度范数达到 **38.27**，而内核对齐时为 **0.0555**。
- 加上序列门可以稳住训练，但到最后 1,000 次更新时它拒绝了 **24.48%** 的序列。REINFORCE Zero 一个都不拒绝。

### 在滞后 64 下学习

论文把滞后推到 64。使用 Qwen3-4B、Python 工具和 16K 上下文，REINFORCE Zero 在策略滞后 64 下训练：一个样本可以来自比学习器旧 64 个版本的权重。它在 5,000 次更新中持续学习：平均奖励从最初 100 次更新的 0.287 升至约 0.78，同一次运行中 AIME24/25/26 pass@1 也在提升。

![REINFORCE Zero 在滞后 64 下：训练奖励与 AIME pass@1](https://vllm.ai/blog-assets/figures/2026-11-06-zero-mismatch-async-rl/lag64.png)

REINFORCE Zero 在滞后 64 下：训练奖励与 AIME pass@1

*图 2（REINFORCE Zero，图 6）：Qwen3-4B 加 Python 工具在滞后 64 下学习，贯穿 5,000 次更新。左：训练奖励，100 更新均值。右：200 更新检查点（点）与平滑趋势（曲线）下等权 AIME24/25/26 pass@1。*

### 结果

| 设置 | 结果 |
| --- | --- |
| 吞吐量，16 GPU，12K 次更新 | 内核对齐时同步训练训练步吞吐的 **2.40×**（68.55 对 164.77 小时），质量相当 |
| 20K 次更新推理，DeepSeek-R1-Distill-Qwen-1.5B | 滞后 2 和 8 下稳定；rollout 到学习器的 KL 保持平稳 |
| 高滞后，Qwen3-4B + Python 工具 | 滞后 64 下学习贯穿 5,000 次更新；平均奖励 0.287 → 约 0.78 |
| 带工具的 MoE，Qwen3-30B-A3B | 3,000 次更新内宏平均 pass@1 从 31.29% 升至 71.55% |
| 计算机使用，OSWorld 上的 Nemotron-3-Nano-Omni-30B | 428 次更新后 pass@1 从 50.97% 升至 56.16% |

在 6,000 次更新的 1.5B 推理任务上，各变体的排序与分析的预测一致：

| 配方 | 内核对齐 | 异步 | 宏平均 pass@1 |
| --- | --- | --- | --- |
| 基座模型 | — | — | 40.29% |
| 同步 | ✓ |  | 48.91% |
| IS |  | ✓ | 45.32% |
| IS + 序列门 |  | ✓ | 46.79% |
| IS + token 门 |  | ✓ | 44.59% |
| Score Centering，无 IS | ✓ | ✓ | 47.50% |
| **REINFORCE Zero，滞后 2** | ✓ | ✓ | **48.80%** |
| **REINFORCE Zero，滞后 8** | ✓ | ✓ | **48.53%** |

异步的 REINFORCE Zero 追平了同步训练。所有标准内核变体都落后，不管用哪种修正；内核对齐时，不用 IS 的 Score Centering 落在中间。

![REINFORCE Zero：推理准确率与 rollout 到学习器的 KL](https://vllm.ai/blog-assets/figures/2026-11-06-zero-mismatch-async-rl/figure1.png)

REINFORCE Zero：推理准确率与 rollout 到学习器的 KL

*图 3（REINFORCE Zero，图 1）。左：宏平均 pass@1。右：rollout 到学习器的 KL。标准内核的 IS 向上漂移；REINFORCE Zero 贯穿 20,000 次更新保持平稳。*

### 对齐在这里的代价

对齐的内核比最快的标准内核慢。在 OSWorld 上，REINFORCE Zero 的平均步长为 944.25 s，对比带序列门的标准内核 IS 的 884.17 s，多 6.8%。论文中的模型是用我们上一篇文章的智能体技能对齐的；训练代码在 [NVIDIA-NeMo/labs-molt](https://github.com/NVIDIA-NeMo/labs-molt)。

## 5. 旗舰模型：DeepSeek-V4.1 与 Kimi K3.1

REINFORCE Zero 从对齐的内核出发，而每个新模型都带来需要对齐的新算子。自上一篇文章以来，又有两个旗舰发布达到了零失配：DeepSeek-V4.1-Flash，以及发布当天的 Kimi K3.1。下面的运行验证了这些模型上的对齐；它们上面的长时间异步运行是下一步。

下文中，diff 0 指 rollout 与训练器对每个被采样的 token 逐位算出相同的 logprob。

### DeepSeek-V4.1-Flash：发布精度

一致路径端到端保持发布精度：FP8 与 MXFP4 权重、MegaMoE、带滑动窗口的稀疏注意力、DSpark 投机解码，并开启 CUDA graphs。Megatron-LM 训练器（mLite，由 NVIDIA DevTech 的 Yan Bai 开发）以相同的顺序调用 rollout 自己的内核。关键算子是前缀缓存下的滑动窗口：智能体 RL 需要开启前缀缓存，而缓存命中必须给出与未命中相同的 logprob。

在 16 节点 × 4 GB200 上，128K 上下文的 SWE-bench Pro 智能 RL 每一步都保持 diff 0。对 DAPO 数学 rollout，每节点 128 条轨迹、回答最长 8K token 时，一致 rollout 步距快速基线保持在 **10%** 以内。

### Kimi K3.1：发布当天

Kimi K3.1 发布时自带[第 0 天 vLLM 支持](https://vllm.ai/blog/2026-11-04-kimi-k31-pro)，零失配 RL 也包括在内。难点在 KDA 线性注意力：预填充逐块计算，解码逐 token 计算，两者的舍入方式不同。现在解码对同一块行复用预填充的算术，于是预填充、解码与训练器三方一致——对基座模型和对挂在每个模块上的 LoRA 适配器都成立。在 4 节点 × 4 GB300 上，带 LoRA 的 100 个 DAPO 步全程 diff 0，AIME 24/25/26 mean@8 从 0.451 升至 0.664。性能优化仍在进行。

## 6. 超越 NVIDIA：AMD MI355X

零失配是内核的属性，不是某一家厂商的。在 MI355X 上，与 NVIDIA 上一样，训练器的前向直接调用 vLLM 自己的模块和内核，`VLLM_BATCH_INVARIANT` 在一致版本与快速版本之间切换。

**DeepSeek-V4-Flash** 在 4 节点 × 8 MI355X 上 36 个 GRPO 步保持 diff 0，包括跨越一次断点续训。仅打开批不变模式起初没有任何变化：二分排查找到了十个批次方差的来源。一半是库按形状选择内核（hipBLASLt、AITER/CK、Triton、TileLang）；其余包括索引器的 top-k、解码使用与预填充不同的内核，以及一个按到达顺序对各 rank 求和的专家并行 combine。随后保位（bit-preserving）优化把 serving 吞吐损失从 62–66% 降到 7.4–10.1%。配方与镜像：[verl#8505](https://github.com/verl-project/verl/pull/8505)。

**Kimi K3.1** 在 2 节点 × 8 MI355X 上运行 GB300 的配置（每层含专家在内的 LoRA r32、冻结的 MXFP4 基座），每一步都逐 token 检查为 diff 0。它需要两个修复：把训练器的 bmm 和索引器 linear 从 hipBLASLt 引开——它在 4,096 行与 4,097 行处选择了不同的分块；以及唤醒后对 KDA 状态槽写入去重——一次逐出和一次复用可能在同一步写同一个槽。一条保位的 MoE 路径把 RL 步从约 2,300 s 缩短到 1,350 s；相对快速基线的代价仍在测量。配方与补丁：草稿 [verl#8574](https://github.com/verl-project/verl/pull/8574)。

## 7. 开源

REINFORCE Zero：论文与代码在 [hijkzzz/REINFORCE-Zero](https://github.com/hijkzzz/REINFORCE-Zero)，训练代码在 [NVIDIA-NeMo/labs-molt](https://github.com/NVIDIA-NeMo/labs-molt)。

零失配：[vllm-project/zero-mismatch-rl](https://github.com/vllm-project/zero-mismatch-rl) 收录了那个智能体技能，并为本文中的每个模型收录了配方、哪里坏了、如何修复，以及代码。

**下一步**：这些大模型上的长时间异步运行，以及 Kimi K3.1 上的性能优化。

## 致谢

感谢（按组织字母序）：

- Verda，提供 SWE-bench Pro 智能 RL 运行背后的沙箱
- [verl](https://github.com/verl-project/verl) 团队
