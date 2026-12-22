---
title: "更快完成 RL 训练：按位一致、高性能、智能体驱动"
title_en: "Finish RL Training Faster: Bitwise-Consistent, High-Performance, Agent-Driven"
date: 2026-10-14
source: https://vllm.ai/blog/2026-10-14-train-inference-consistency
crawled: 2026-12-22
translated: 2026-12-22
---

# 更快完成 RL 训练：按位一致、高性能、智能体驱动

> 原文：[Finish RL Training Faster: Bitwise-Consistent, High-Performance, Agent-Driven](https://vllm.ai/blog/2026-10-14-train-inference-consistency) · vLLM 博客

作者：Yan Bai（NVIDIA DevTech）、Ao Shen（Inferact）

[#reinforcement-learning](https://vllm.ai/blog/tags/reinforcement-learning)[#deepseek](https://vllm.ai/blog/tags/deepseek)

**TL;DR**

- **问题**：高性能 RL 中的推理侧优化会改变数值行为，于是训练优化的策略并不是采样的那个策略。在 DeepSeek-V4-Flash 上，高性能基线的训练-推理 KL 从 2e-3 升至 29.9，奖励随之回落。
- **方法**：训练前向直接调用 vLLM 的推理内核，并对这些高性能内核加以改造，使 rollout 与训练对每个被采样的 token 产生按位一致（bitwise-identical）的 logprob（diff = 0）。
- **结果**：在超过 100 个 DeepSeek-V4-Flash 训练步上，每一步 diff 均为 0，同时 rollout 吞吐量达到基线的 91.3%。迁移到 Nemotron（Mamba 混合架构 + NVFP4）后，一致性版本的 SWE-bench Pro 分数保持稳定，而基线从 0.56 跌至 0.22。
- **开源**：整个流程被打包为一个智能体技能（agent skill），随配方和代码一起发布，降低在新模型上复刻这套方法的成本。
- **进行中**：DeepSeek-V4.1 已达到 0 diff；性能工作正在收尾，将另发一篇博文。

![两侧使用相同内核：不一致为 0，训练保持稳定](https://vllm.ai/blog-assets/figures/2026-10-14-train-inference-consistency/hero.png)

两侧使用相同内核：不一致为 0，训练保持稳定

*DeepSeek-V4-Flash 率先达到 0 diff；随后该流程成为智能体技能，并被应用到 Nemotron-3.5（一个 Mamba-2 混合架构）上。左：DeepSeek-V4-Flash 训练-推理 KL；基线从 2e-3 攀升至 29.9，而一致性版本每一步都为 0。右：Nemotron-3.5 在 SWE-bench Pro 上的训练分数（5 步滚动均值）；一致性版本稳定在 0.6 附近，而基线跌至 0.23。*

Rollout 在 RL 训练耗时中占大头，因此训练系统会采用低精度计算、低精度 KV 缓存，以及通信与内核优化。这些都会改变推理侧的数值行为。推理引擎生成响应；训练引擎重新计算其概率并更新模型。在权重相同的情况下，两侧如今对同一个 token 给出不同的概率，于是训练优化的策略并不是采样的那个策略。这个差距会随更新不断累积，并使训练失稳。在我们的 DeepSeek-V4-Flash-Base 实验（未使用 TIS 等算法性修正）中，高性能基线的训练-推理 KL 从 2e-3 升至 29.9，奖励随之回落。

训练不稳定意味着更多崩溃、回滚与重跑，有效训练的占比更小，达到同样结果的总时间更长。我们的目标是**更快完成有效的 RL 训练**：通过减少崩溃和重跑，用更少的端到端时间得到结果。

我们的方法：在高性能数值路径上，让训练与推理对每个被采样的 token 产生**按位一致**的 logprob（diff = 0；第 2 节给出精确定义），这才是真正的 on-policy RL。实现方式是让训练前向直接调用 vLLM 的推理内核，并改造这些高性能内核，使其结果不随 batch 组成、预填充或解码阶段、并行布局而变化（第 3、4 节）。随后，一个智能体技能降低了在新模型上复刻的成本，也让整套流程可迁移：它告诉智能体如何找到两侧出现分歧的第一个算子、将其归约为最小复现、修复并重跑回归测试。在 DeepSeek-V4-Flash 上，我们在高性能基线 rollout 吞吐量的 91.3% 水平上达到 0 diff，并把方法迁移到了 Nemotron——一个使用 NVFP4 的 Mamba 混合架构。

本文度量数值一致性、训练曲线和 rollout 吞吐量。端到端收益来自更少的崩溃和重跑，这只有在长周期运行中才能显现；该墙钟对比留待后续。此外，两个基线都没有经过充分调优或探索：各自只跑了单一配置，带 R3 但没有 TIS 或 MIS 等算法性修正。本文展示的基线崩塌只反映那一套配方；经过调优之后，基线未必这么容易崩。

## 1. 已有方法：它们如何权衡这三者

更快完成有效的 RL 训练需要同时满足三个性质：

- **A，高性能**：快速 rollout 与训练，低精度计算、低精度 KV 缓存和通信优化都可用；
- **B，高一致性**：相同的权重下，训练与推理计算出同一个策略；
- **C，低成本与通用性**：在新模型、精度或硬件上同时拿到 A 和 B，所需开发时间是可接受的。

三者很少同时成立。放弃 B，你可以自由优化，但训练有失稳风险。放弃 A，你可以使用一致性内核，但推理会慢得多（数字见下表）。同时保住 A 和 B 意味着逐模型、逐算子地对齐，于是 C 失败。

训练-推理不一致并不是新问题；已有方法对 A、B、C 的取舍各不相同：

| 方法 | 保住了什么 | 放弃或付出了什么 |
| --- | --- | --- |
| **算法性修正**：TIS、MIS、FlashREINFORCE、Score Centering | A 和 C：不动推理引擎，与模型无关，采纳成本低 | B：数值差异仍在；只是限制了它对更新的影响。代价：偏差、被丢弃的样本，且低精度拉大差距后修正更难 |
| **R3**（rollout 专家路由重放） | A，外加 MoE 路由层面的 B | 只消除路由翻转；其他数值差异仍在 |
| **QAT**（训练前向模拟部署量化） | A：rollout 可以安全使用低精度；缩小量化带来的那部分差异（改善 B） | 训练必须模拟量化，反向传播使用直通估计器（STE：反向把量化视为恒等）；只模拟权重的话，来自激活、KV、内核与归约的差异仍然存在 |
| **严格数值对齐**（Thinking Machines、slime、IsoExec、本文） | B | A 或 C：通用 batch 不变内核牺牲 A（Thinking Machines 负载：26 s 到 55 s，改进注意力内核后 42 s）；在高性能路径上对齐保住 A 但付出 C（slime、IsoExec、本文：逐模型、逐算子地对齐与验证） |

算法性修正涵盖多种机制：

- **TIS**（截断重要性采样，[Yao et al.](https://fengyao.notion.site/off-policy-rl)）：用训练/rollout 概率比对梯度加权并设置截断上界，以少量偏差换取有界方差；
- **MIS**（掩码重要性采样，[When Speed Kills Stability](https://yingru.notion.site/When-Speed-Kills-Stability-271211a558b7808d8b12d403fd15edda)）：不截断；直接丢弃序列级概率比超过阈值的整条序列；
- **FlashREINFORCE**（[Hu, Zhang et al.](https://github.com/yifanzhang-pro/FlashREINFORCE)）：面向异步智能体 RL；轨迹级漂移过滤（序列信任域）剔除偏离过远的轨迹；
- **Score Centering**（[Marek & Ryabinin](https://arxiv.org/abs/2609.20807)）：通过一个加性修正项抵消每次更新累积的训练-推理漂移；可与重要性采样叠加。

这些方法减小了不一致的影响，但没有消除它：不一致把 on-policy 训练变成 off-policy 训练（[Yao et al.](https://fengyao.notion.site/off-policy-rl)）；当不一致很大且来源众多时，token 级重要性采样是有偏的，训练更容易崩塌（[Li & Liu](https://yingru.notion.site/Part-1-Why-Mismatch-Breaks-LLM-RL-295211a558b780b8bb4cc8e367d906d0)）；在 [P1-VL](https://arxiv.org/abs/2602.09443) 中，截断重要性采样只是推迟了崩塌。R3（Rollout Routing Replay，[Ma et al.](https://arxiv.org/abs/2510.11370)）记录 rollout 的专家路由并在训练中重放，只消除路由翻转那一部分。

最后一行中，Thinking Machines Lab 用 batch 不变内核（[Defeating Nondeterminism in LLM Inference](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference)）实现了真正的 on-policy RL，代价是表中的推理耗时，其中很大一部分来自尚未充分优化的 FlexAttention 集成；[vLLM and TorchTitan](https://vllm.ai/blog/2025-11-10-bitwise-consistent-train-inference) 在训练中复用 vLLM 的前向内核，其按位一致运行用更少步数达到了更高奖励；[slime](https://github.com/THUDM/slime) 在 GLM-5 架构（MLA + DSA，与 DeepSeek-V3.2 同构）上对齐 logprob；Alexander Jiang 与 SkyRL 团队的 [IsoExec](https://vllm.ai/blog/2026-08-21-isoexec) 则覆盖线性注意力（第 6 节）。

这些方法大多可以叠加：有的针对同一权重版本下引擎之间的数值差异，有的针对不同权重版本之间的策略差异。在异步训练中，权重陈旧带来的 off-policy 仍然交给 TIS、MIS 或 Score Centering，但在这些权重上引擎之间仍可数值对齐，而按位一致运行成为度量这类修正的基线。QAT 也属于严格对齐：只有当训练前向施加同样的量化时，低精度 rollout 与训练才能按位一致；我们的反向使用 STE。

我们选择保住 A 的最后一行路径，并给 A 定下这条标准：**rollout 吞吐量至少达到同等调优的高性能基线的 70%**（rollout 是 RL 训练中最耗时的部分；训练侧开销未单独测量，见 3.2）。C 是这条路径的短板；第 5 节讲 Agent + 技能如何弥补。

## 2. 训练-推理一致性要求什么

本文中，diff 指每次更新前、在相同权重版本和 token 前缀下，rollout 对每个有效 token（响应掩码内被采样的 token）的 logprob 与训练侧重算的 old-logprob 之间的差异。验收要求逐 token 差异 |p\_rollout − p\_train| 的最大值、均值和标准差，以及 k3 KL，全部精确为 0。这是精确相等而非某个阈值，在每次更新前检查；mini-batch 更新本身当然会改变策略，这不属于该定义的范围。它在我们验收过的任务（数学推理、多轮工具调用）和并行布局上成立，包括两侧使用不同布局的情况。

"训练与推理计算同一个东西"可以拆成四个维度，外加一个共享的数值契约：

```
train-inference consistency ⇐ kernel determinism + batch independence + phase consistency + cross-GPU consistency + same numerical contract on both sides

```

**内核确定性（单 GPU）。** 同一内核对同一输入总是给出同一输出。GPU 默认并不保证这一点。split-K 矩阵乘法就是一个例子：累加顺序不同则结果不同，因为浮点加法不满足结合律。

**Batch 无关性。** 一个请求的结果不能依赖于同 batch 的邻居。推理时，引擎为了吞吐量会动态合并与拆分 batch。训练中，micro-batch 大小、packing 和逐专家的 MoE token 计数也会改变路径。各种优化（按 batch 大小选择内核、动态 split 数）使某个请求的结果依赖于同 batch 的其他请求。

**阶段一致性。** 同一个 token 在预填充（一次多个 token）和解码（一次一个）中必须得到相同结果。推理引擎为每个阶段配备最快的内核；强制共用一条路径是一致版本变慢的主要来源，也是优化的重点。

**跨 GPU 一致性。** 跨 GPU 归约（AllReduce、reduce-scatter，以及 MoE all-to-all 之后专家输出的合并）也必须固定，分两个层面。

- 两侧**并行布局相同**时，通信结果不能随时序和调度而变化（固定通信库的算法、归约分块与精度，以及专家合并顺序）。
- **并行布局不同**（例如 TP/EP 度数不同）时，结果还必须不随并行度变化，这需要一棵固定的归约树，代价更高。DeepSeek-V4 配方转而把跨 GPU 归约移出被比较的路径（4.5）。

每个维度防范两种根因之一：运算顺序不同（并行累加或归约顺序跟随调度），或计算路径不同（两侧或不同 batch 形状运行了不同的内核或分支）。达到 0 diff 意味着先消除静态差异，再钉死动态路径选择，使其无视负载。

除这四个维度外，达到 diff = 0 还需要几件事：

- **两侧数值契约相同**：相同的量化与舍入、相同的累加精度、相同的内核算术。两个引擎可以满足全部四个维度，但如果计算方式不同，仍然不一致。
- **离散选择相同**：Top-K 与 MoE 路由会把上游一个 ulp（浮点数最后一位的一个单位）的差异变成不同的 token 集合或专家组合。上游一致之后，平局裁决、输出顺序和合并规则也必须一致。
- **每步 1 次更新（step batch 等于 mini-batch）**：每步多次 mini-batch 更新时，从第二次起训练权重就不同于采样权重，这不在 diff = 0 的覆盖范围内，训练因此不再是严格的 on-policy（在每步 4 次更新的数学任务上，每次更新后约有 7% 的 token 更换了专家组合）。
- **正确的反向与恢复**：四个维度只保证前向一致。反向仍须正确，且 checkpoint 恢复后的第一步也必须仍然一致。

第 4 节的主要算子各自满足其中一项要求：稠密 GEMM 为 batch 无关性钉死内核选择（4.1）；FP8 KV 缓存统一预填充与解码的读取以实现阶段一致性（4.2）；Top-K 固定平局与顺序使离散选择一致（4.3）；专家 GEMM 在两种布局间保持同一数值契约（4.4）；跨 GPU 归约移出被比较路径以实现跨 GPU 一致性（4.5）。

**diff = 0 只说明两侧计算同一个东西，不代表它适合训练**：每步多次更新时，diff = 0 依然成立，但路由会在更新之间漂移。diff = 0 是我们的工程目标，不是训练质量的充分条件，后者需要单独验收。

## 3. 参考配方：DeepSeek-V4-Flash

DeepSeek-V4-Flash 集低精度计算、稀疏注意力与多节点专家并行于一身，是一个颇具挑战性的配置。我们从 FP8 底座出发，在 GB200 上训练了两个 100 步的运行：一个调优过的高性能基线，一个 diff = 0 的一致性版本。

任务：数学推理，DAPO 格式数据，GRPO，奖励带超长惩罚（因此可能为负）。每个运行使用 8 台机器（32 GPU），每步 128 个 prompt × 8 个响应，每步 1 次更新（step batch = mini-batch）。两个运行都不使用 TIS、MIS 之类的修正，直接暴露引擎差异。

并行：DP 数据、EP 专家、CP 上下文（序列切分）、TP 张量。一致性版本的 rollout 运行 4 个 vLLM 引擎，每个 DP8/EP8、TP=1；训练使用 EP32、CP4、TP=1。**两侧使用不同的并行布局**（4.5）。

相关结构：**MLA**（多头潜在注意力，缓存前先压缩 KV）；**DSA**（DeepSeek 稀疏注意力：轻量索引器为历史位置打分，Top-K 最多保留 2048 个，MLA 只注意这些位置）；**CSA 压缩器**（把历史 KV 压缩成更少的行）；**mHC**（跨残差流的混合，混合矩阵经 Sinkhorn 迭代归一化）；以及 43 层 MoE。SM100 是 Blackwell（本文所用的 GB200）；SM90 是 Hopper。

### 3.1 核心决策：推理内核定义数值，训练只增加反向

两个引擎最容易一致的方式是运行同一份代码；问题在于哪一侧迁就哪一侧。Rollout 占 RL 时间的大头，每个算子都为吞吐量调优过；让训练做参照就会放弃这些优化。因此，**推理内核是数值参照：训练前向调用同样的 vLLM 内核取值，训练只增加反向**。推理也不切换到通用的 batch 不变内核：它保留高性能部署内核并加以改造，以满足第 2 节的要求。第 4 节的每个算子都遵循这一取舍。

这个决策的挑战在于推理内核没有反向，FP8 量化也不可微。因此前向与反向分开处理，前向取值永远来自 vLLM 内核。每个模块把内核包进一个自定义 `autograd.Function`，其反向对 BF16 主权重求导，FP8 量化被视为恒等（直通估计器，STE）。反向大多复用现有内核：线性层与专家 GEMM 用 Transformer Engine 的 BF16 GEMM，稀疏注意力用 cuDNN frontend 的 DSA 反向，all-to-all 用 DeepEP 的反向；只有 mHC、RMSNorm、SwiGLU 等小算子手写了 FP32 导数。少数融合内核的输出无法这样求导（注意力 q/k、压缩 KV、路由权重、最终 logprob）；对这些，我们只在 PyTorch 里重跑同一计算来取梯度，同时保留内核的取值：`visible + (graph - graph.detach())`。每个反向先检查主权重自前向以来是否改变，以免重计算或异步更新混入不同的权重版本。

所有代价都落在训练侧，分两类。**工程与验证**：梯度是代理，不是量化算子的精确导数，所以按位一致的前向对梯度说明不了什么，技能会用独立参照检查反向（第 5 节）；反向只需正确，不必确定。每个布局入口（如 4.4 的 masked / contiguous）也各自需要验证。**性能与显存**：训练前向必须为反向保存推理内核的输入输出；显存压力正是该配方开启全量重计算的原因，它把前向跑了两遍。

### 3.2 结果与谁买单

![DeepSeek-V4-Flash 100 步训练奖励](https://vllm.ai/blog-assets/figures/2026-10-14-train-inference-consistency/ds4-reward.png)

DeepSeek-V4-Flash 100 步训练奖励

*逐步训练奖励。橙色：基线；蓝色：一致性版本。粗线：当前步与前 4 步的滑动平均；细线：原始值。*

![DeepSeek-V4-Flash 逐步训练-推理差异](https://vllm.ai/blog-assets/figures/2026-10-14-train-inference-consistency/ds4-train-infer-mismatch.png)

DeepSeek-V4-Flash 逐步训练-推理差异

*上：逐步训练-推理概率差异最大值；下：训练-推理 KL（全文使用 k3 估计量 r − 1 − log r；对数对称刻度，零附近线性）。最大差异对一个路由翻转或 Top-K 交换就有反应，所以基线从第 1 步起就不小；KL 反映总体水平。橙色：基线；蓝色：一致性版本。一致性版本的两项指标每一步都是 0。*

100 步上，一致性版本的 rollout 平均为 24.22 token/ms，是基线（26.53）的 91.3%：

![DeepSeek-V4-Flash rollout 吞吐量](https://vllm.ai/blog-assets/figures/2026-10-14-train-inference-consistency/ds4-rollout-throughput.png)

DeepSeek-V4-Flash rollout 吞吐量

*逐步 rollout 吞吐量（输出 token/ms，对 32 个 GPU 求和）。橙色：基线；蓝色：一致性版本。粗线：当前步与前 4 步的滑动平均；细线：原始值。*

基线的训练-推理 KL 增长（2e-3 到 29.9）而奖励回落；一致性版本保持 diff 0，奖励稳定。另一个潜在收益是少一次前向：我们每步重算 old-logprob 只是为了度量 diff；验收之后，训练可以直接使用 rollout logprob。

**Rollout 侧**，来自本次运行实测：平均吞吐量是基线的 91.3%（约低 9%），高于第 1 节的 70% 下限。90 步之后基线吞吐量下降，抬高了比值；同样步数内其平均响应长度从约 3,000 token 降到约 1,600 token。前 89 步的比值是 88.6%。两个运行的响应长度在整个训练过程中都不同，所以该比值也反映了不同的工作负载，而不仅是引擎差异。

这个差距尚未归因到具体算子；第 4 节指向 MoE LL 通信与后端、注意力 gather 与反量化、以及逐请求 launch。

**训练侧**，未单独测量：按第 4 节，开销来自每次前向重量化 FP8 权重、逐请求串行的注意力与 Top-K、一次额外的路由元数据分发，以及全量重计算（3.1，前向跑两遍）。

一个单独的 verl 配方 PR 预览（32 个 GB200 GPU）报告约 10% 端到端开销：rollout 接近持平，差距主要在训练侧。训练侧优化是下一步。

## 4. 逐算子拆解：DeepSeek-V4 配方中的技术选择

每个小节讲保留了什么、放弃了什么、如何找回速度、以及还剩什么代价。每个算子两侧各用哪个内核、反向怎么写，见[技能](https://github.com/vllm-project/vllm/pull/61551)。

### 逐算子总表

代价主要在 MoE 通信与后端（4.4、4.5），其次是注意力 gather 与反量化（4.2、4.3）；稠密部分很便宜。

| 模块 | 保留 | 放弃 | 代价 |
| --- | --- | --- | --- |
| 稠密 GEMM（4.1） | 部署的 W8A8 与 DeepGEMM；每个输出一种累加顺序 | M<32 时的 FlashInfer 分支、小 batch gate 内核、融合 mHC 内核 | rollout：失去更快的小 batch 内核；训练：每次前向重量化权重 |
| FP8 KV 缓存（4.2） | FP8 存储 | 直接读 FP8 的解码内核 | rollout：解码多出 gather 与反量化；训练：一份私有缓存 |
| Top-K（4.3） | DSA 稀疏注意力 | 默认 Top-K 平局裁决与输出顺序 | 两侧各多一次排序，通过融合找回；预填充中多次逐请求 launch；训练：注意力与 Top-K 逐请求串行 |
| 专家 GEMM（4.4） | FP8 grouped GEMM；路由按构造即一致，无需 R3 | FlashInfer TRT-LLM MoE | rollout：主要的吞吐量差距；训练：对齐填充 |
| 跨 GPU 归约（4.5） | 训练与 rollout 使用不同并行布局 | TP>1 | rollout：LL 通信无法与计算重叠；训练：一次额外的路由元数据分发 |
| CUDA Graph（4.6） | Graph | 纯性能捷径分支 | workspace 按上界预留 |
| 其他（embedding、RMSNorm、o\_proj、lm\_head + logprob） | 现有内核，固定归约顺序 | — | 小 |

### 4.1 稠密 GEMM：保住 FP8，每个 M 只有一种累加顺序

**保留。** DeepSeek-V4-Flash-Base 以 block-FP8 发布，部署路径是 W8A8 加 DeepGEMM。一致性版本两侧都用它：每次训练前向按部署规则把 BF16 主权重量化为 block FP8，然后调用推理 GEMM。BF16 rollout 会同时多耗计算和带宽；训练侧单独搞一套 MXFP8 之类的方案只能接近部署数值，这正是第 1 节 QAT 一行的局限。

**放弃。** 推理引擎按形状选内核：FP8 线性层在 M<32 时用 FlashInfer，否则用 DeepGEMM；router gate 在 16 token 及以下切换到小 batch 内核；mHC 的 split 数随 token 数增长。浮点加法不满足结合律，这些都使一个请求的结果取决于邻居。一致性版本移除这些分支：FP8 线性层始终以 batch 不变模式使用 DeepGEMM，router gate 在所有 batch 大小下用同一个 FP32 输出的 GEMM，小 BF16 矩阵乘用固定求和顺序的 Triton 内核，mHC split 固定为 1。我们统一到 DeepGEMM 而非 FlashInfer，是因为 DeepGEMM 有 batch 不变模式、本就是部署内核、且训练的 M 很大。

![稠密 GEMM：同一个请求在不同大小的 step 中各用哪个内核](https://vllm.ai/blog-assets/figures/2026-10-14-train-inference-consistency/ds4-dense-gemm.png)

稠密 GEMM：同一个请求在不同大小的 step 中各用哪个内核

*横轴：每 step 的 token 数（示意）。默认路径在 32 处切换内核，于是同一请求在 8-token 和 200-token 的 step 中分别走过 FlashInfer 与 DeepGEMM，最后一位不同。batch 不变模式只有一种求和顺序。*

**代价。** Rollout 失去更快的小 batch 内核和一次 mHC 融合，但 Tensor Core 仍在使用。训练每次前向（包括重计算）都重量化权重；缓存 FP8 权重可以省下这份时间，代价是多驻留一份副本。

### 4.2 FP8 KV 缓存：保住 FP8 存储，统一读取路径

**保留。** KV 缓存以 FP8 存储，约为 BF16 的 57%，直接决定并发度。两个运行共享写入路径。

**放弃。** 默认解码用一个直接读 FP8、按 batch 划分工作的 FlashMLA 内核；预填充则反量化到 BF16 跑稀疏注意力。两个阶段跑不同算法，解码的划分还依赖它的 batch。一致性版本让解码走预填充的路径：把选中的 KV 反量化并 gather 到一个 BF16 workspace，再调用同一个 `flash_mla_sparse_fwd`。workspace 逐请求分配，只按模型上限决定大小。这个解码内核必须显式选择；仅打开一致性开关并不会换用它。

![FP8 KV 缓存：预填充、解码与训练共享一条读取路径](https://vllm.ai/blog-assets/figures/2026-10-14-train-inference-consistency/ds4-fp8-kv.png)

FP8 KV 缓存：预填充、解码与训练共享一条读取路径

*上：之前，预填充与解码用两种算法读同一份 FP8 历史，解码的划分依赖 batch。下：预填充、解码与训练（带一份私有缓存副本）共享一条读取路径。*

训练没有真正的缓存，但 K 必须做同样的 FP8 往返：同一个融合内核把它写进一份私有 FP8 缓存，同一种反量化再读回来。

**代价。** 解码多出 gather 与反量化，训练多出一份缓存。这是阶段一致性的代价；存储精度未动。当前每个请求每步生成一个 token；多 token 预测（MTP）与投机解码未覆盖。

### 4.3 稀疏注意力中的 Top-K：固定平局与顺序

**问题。** DSA 索引器为每个历史位置打分，Top-K 最多选 2048 个做注意力。这个离散选择会把上游一个 ulp 的差异变成不同的上下文。先对齐打分：索引器用同一个 DeepGEMM 内核，预填充读连续 KV、解码读分页 KV，两种读取按位一致。

![Top-K：相同分数、相同选择、相同顺序](https://vllm.ai/blog-assets/figures/2026-10-14-train-inference-consistency/ds4-topk.png)

Top-K：相同分数、相同选择、相同顺序

*上：64 位选择键的布局。下：K = 2 的例子，位置 17 与 42 平局时，键中的位置位选中 42；被选位置随后按位置降序排序，无效条目排最后。*

**固定选择与顺序。** 默认 Top-K 靠线程调度打破平局。一致性版本把分数与请求内位置组合成唯一键，平局时选更大的位置。这里用的是请求内位置而非全局 batch 位置；否则在 batch 中移动一个请求就会改变平局结果。集合相同还不够：索引顺序决定注意力的累加顺序，所以被选索引按位置降序排序，无效条目排最后。

R3 式的替代方案是记录 rollout 的索引并在训练中重放，但那是每层每 token 最多 2048 个索引：长响应下每序列达 GB 级。

**训练侧。** 训练前向以同样的打分与 Top-K 选出同样的位置，但索引器不参与训练，主要是为了简单。这与现有做法一致：[DeepSeek-V3.2](https://arxiv.org/abs/2512.02556) 训练 DSA 时切断索引器的输入，RL 损失从不触及它；[GLM-5](https://arxiv.org/abs/2602.15763) 在 RL 中默认冻结索引器。

**代价与找回。** 两侧各多做一次排序。确定性 Top-K 每次调用约 5.9 µs；把它与索引排序融合后，一致性版本在推理基准上的吞吐量提升 6.7%（配置见 4.4）。剩余代价是预填充中多次逐请求 launch。

### 4.4 专家 GEMM：两种布局，同一行结果

**保留。** 路由专家的 FP8 grouped GEMM 占 MoE 层的大头，而两侧喂给它不同的布局。Rollout 用 DeepEP 低延迟（LL）模式（原因见 4.5），给出按专家分块、每块固定容量的 masked 布局。训练用 DeepEP normal 模式处理大量 token，给出按专家打包的 contiguous 布局。

**后端选择。** 两个一致侧都用 batch 不变模式的 DeepGEMM：它开源、有 batch 不变模式、且本就是高性能部署内核。基线的 FlashInfer TRT-LLM MoE 以预编译 cubin 发布，我们既无法修改它，也无法验证它是否 batch 不变；cutlass 缺 block-FP8，triton 则落入未声明 batch 不变性的 batched 实现。单个专家 GEMM 的耗时两侧差不多；基线更快，是因为 TRT-LLM MoE 在多流流水线中让通信与计算重叠。

**两种布局得到同一行结果。** 必须满足三个条件：

1. **专家收到相同的 FP8 输入。** LL 在分发时量化、normal 模式在其后量化，原本舍入方式不同；我们统一为逐元素 round-to-nearest。
2. **每行的结果与布局无关。** 量化逐 token 进行，batch 不变的 DeepGEMM 以固定方式累加每一行，因此一行的结果不依赖邻居。按位 router + MoE 测试证实了这一点。
3. **激活只舍入一次。** 两个 GEMM 之间的 SiLU(gate) × up 以 FP32 计算，只有乘积被舍入到 BF16，再量化到 FP8。先于乘法把 SiLU 舍入到 BF16 可能差一个 ulp，再经 FP8 量化放大成一个码字翻转。

![专家 GEMM：两种布局，同一行结果](https://vllm.ai/blog-assets/figures/2026-10-14-train-inference-consistency/ds4-expert-gemm.png)

专家 GEMM：两种布局，同一行结果

*同一个 token（橙色）在 rollout 的 masked 布局与训练的 contiguous 布局中处于不同位置，但三个条件使它的专家 GEMM 结果按位一致。灰色：空槽；斜线：对齐填充。*

**无需 R3。** Router 的打分 GEMM 在按位一致的输入上、于所有 batch 大小下使用同一个 FP32 输出内核，因此重算的路由与 rollout 一致。这以每步 1 次更新为前提（第 2 节）。

**代价。** Rollout 放弃了 TRT-LLM MoE，但 GEMM 并不是差距的大头。在推理基准（GB200、DP8/EP8、256 并发、每请求 150 输入 / 3000 输出）上，一致性版本起初比基线慢 33%，其中约 83% 来自无法重叠的 LL 通信（4.5）。训练为反向保存中间结果，并为每个专家的行做填充。下文引用的推理基准数字来自不同优化阶段；只能在同一句话内做比较。

比较性能之前，还要先确认基线跑的是哪个内核：只要共享库存在，vLLM 就会启用 batch 不变的 SiLU·mul·量化内核，与一致性开关无关，所以任何带该库的镜像在基线里同样运行它。

### 4.5 跨 GPU 归约：移出被比较的路径

**问题。** Rollout 要低延迟，用 DP8/EP8；训练要装下长序列激活，用 EP32 加 CP4。如第 2 节所述，不同布局要求结果对并行度不变，通常要靠一棵固定而昂贵的归约树。

**选择。** 本配方**让跨 GPU 归约离开被比较的数值路径**，其余通信只搬数据、不改数值：

- **TP=1。** 线性层没有 all-reduce。vLLM 的 all-reduce 按消息大小选算法，TP 会把这种依赖带回来；该配方在启动时拒绝 TP>1。
- **EP 合并是局部的。** All-to-all 只搬数据。专家输出回到 token 所属的 rank，按 top-k 槽位顺序以 FP32 累加，与 EP=8 还是 32、哪个 rank 先应答无关。
- **CP 不做归约。** 相邻 rank 只交换边界 hidden state，压缩 KV 在 CP 组内 all-gather：是拼接而非求和。

![不同并行布局，按位一致的结果](https://vllm.ai/blog-assets/figures/2026-10-14-train-inference-consistency/ds4-cross-rank.png)

不同并行布局，按位一致的结果

*一个 token 的路径：all-to-all 只搬数据，唯一的求和发生在 token 所属的 GPU 上，按 top-k 槽位顺序以 FP32 进行，所以 EP8 与 EP32 结果相同。*

**让数据搬运变得确定。** Rollout 中每个 rank 每次调用最多发送固定数量的 token，所有 rank 齐步分段，因此通信形状固定。只有 LL 实现了这一点，而 DeepEP normal 模式在 DP>1 时禁用 CUDA Graph，所以 rollout 必须用 LL。训练中 normal 模式没有固定的到达顺序，于是路由元数据再多分发一次，用按位哈希把每个专家输出匹配到它的 token 和槽位。

**代价与找回。** LL 模式每步跑 43 层 × 2 = 86 次串行 all-to-all，无法与计算重叠。我们尝试的跨层重叠方案会在输入就绪前就开始计算，破坏 batch 无关性。交错两个 micro-batch（DBO）慢了 39%：每层的专家权重被读两次，而权重读取已经用掉 84% 的 HBM 带宽。

我们最终在推理基准上抹平了通信差距。先确认两个运行用同一传输方式：我们曾损失两天，因为一个脚本把一致性版本的 DeepEP 钉在以太网 RDMA（RoCE）上，而基线用快得多的 MNNVL。传输对齐并把共享专家放到辅助流上之后，一致性版本比基线快 3.2%（16834 对 16313 tok/s）。

TP>1 与解码上下文并行会把跨 GPU 归约带回被比较路径，暂不支持。

### 4.6 CUDA Graph：保留 Graph 并让它与一致性共存

**为什么保留。** 解码在每请求一个 token 时，每层每步要运行几十个小内核，launch 开销会占主导；我们保留 CUDA Graph 以达到性能目标。Graph 与按位一致性有三处冲突。

![CUDA Graph 与按位一致性的三处冲突](https://vllm.ai/blog-assets/figures/2026-10-14-train-inference-consistency/ds4-cuda-graph.png)

CUDA Graph 与按位一致性的三处冲突

*三种 step 在各模式下走的路径，右侧是推理基准吞吐量。一个请求会依据其 batch 在 graph 与 eager 之间切换，所以两条路径必须按位一致。*

**冲突 1：graph 还是 eager。** 一个 step 的总 token 数不超过最大捕获尺寸就走 graph，否则走 eager，这取决于 step 里的其他 token，所以两条路径必须按位一致。那是我们的第一处不一致：索引器的一个短上下文捷径在捕获时基于 dummy 输入的长度被固化进了 graph。让该检查只依赖一个静态上界后修复了它。

模式也有影响。PIECEWISE 不捕获注意力，而 FULL 在 DeepSeek-V4 上只捕获纯解码 step。推理基准上 FULL\_AND\_PIECEWISE 达 16409 tok/s，FULL 16068，PIECEWISE 10423；FULL 让每个与预填充混合的 step 都走 eager，首 token 时间从 764 ms 升至 1792 ms。我们用 FULL\_AND\_PIECEWISE：纯解码 step 用完整 graph，混合 step 用分段捕获；100 步运行中 diff 保持 0。

**冲突 2：graph 内不能有 host 同步或依赖 batch 的形状。** 这与一致性是一致的，许多设计同时服务两者：MoE 调度提示用静态容量，而不是把逐专家 token 数读回 host（4.4）；LL 固定通信形状（4.5）；workspace 只按模型上限定尺寸，捕获前分配后锁定；纯性能捷径分支在捕获时禁用。

**冲突 3：graph 捕获地址，权重每步都变。** Rollout 必须把新权重拷回原存储、就地重算由权重导出的参数，而不是分配新内存把 graph 留在旧地址上。只在第一步匹配不够，所以技能在更新、导出和重载之后再比较一次。

**代价。** workspace 按上界预留花费一些显存。其他速度找回（从 rollout 中去掉不必要的调试填充与冷启动、更快的 KV 缓存清零）对两个运行同样适用；基线也必须拿到它们，否则性能损失数字没有意义。

## 5. 用 Agent + 技能降低工程成本

A 与 B 可以共存，但第 4 节的总表及其中的关键选择需要专家判断：哪个后端是 batch 不变的、离散选择需要对齐平局与顺序、如何在不同通信模式之间对齐量化与合并顺序、通信差距先要排除传输差异。新模型、精度或硬件意味着从头再来，所以 C 不成立。

DeepSeek-V4-Flash 之后，我们看到这类工作大多落入两类，各有可度量的目标：

- **把 diff 修到 0。** 固定权重和输入，找到两侧分歧的第一个算子，归约成可重跑的最小复现，修复，然后在真实训练中验证。直接比较输出。
- **在 diff 保持 0 的前提下优化性能。** 分析热点、对单个算子做 A/B，每次改动后重新验证一致性。改变结果的加速、或只出现在微基准而非真实 rollout 里的加速，都不算数；靠拖慢基线来缩小差距不被允许。

读代码、追调用链、定位分歧、写复现、改内核、重跑回归，是适合智能体的长周期工作，成败由一致性比较和性能测量裁决。

我们把它打包成 [train-inference-consistency 技能](https://github.com/vllm-project/vllm/pull/61551)：它告诉智能体按什么顺序做什么、每一步必须达到什么才算通过，使流程可以迁移到其他模型。

该技能有 11 个关卡（C0–C10），带明确的通过条件。为加快冷启动，我们**先从完整模型切几层出来做小模型，在那里解决大部分问题，再回到完整模型**。五个步骤：

1. **设定目标与基线（C0–C1）。** 列出模型的模块及其精度与并行方式。把普通、非一致版本（基线）调到正常高性能，供人工评审。它是"一致版本慢了多少"的分母。
2. **在小模型上让推理自洽（C2–C4）。** 小模型（通常从完整模型挑 4–6 层）必须包含每类算子、保留相邻层交互、并匹配逐层尺寸与量化，从而复现大部分局部数值问题。全深度、长上下文、多 GPU 布局与显存压力仍须在完整模型上验收。先让推理引擎内部自洽：一个请求单独跑和在 batch 里跑结果相同，整段输入处理与逐 token 处理结果相同。与此同时，寻找会拖慢一致版本的结构问题。
3. **接通训练（C5–C7）。** 训练调用与推理相同的算子、重算推理生成的数据、逐 token 比较；出现不一致时逐层比较找第一个分歧层。然后加上反向，并对照一个独立于被测代码的参照实现检查梯度：前向一致不代表梯度正确。
4. **跑 RL，再切换到完整模型（C8–C9）。** 在小模型上于真实训练框架中连续跑两次更新，在每次更新前后的同一权重版本下比较。人工评审后切换到完整模型并逐步放大规模，包括检查 checkpoint 恢复后的第一步。
5. **找回性能（C10）。** 逐个优化最昂贵的算子，每次都复查一致性，然后在交付镜像上与基线做配对比较。

两个设计最重要。第一，**两个智能体并行推进基线与一致性**：一个把基线做快，另一个构建一致版本。调优后的基线被冻结供人工评审，智能体无法靠拖慢它来缩小差距。第二，**我们踩过的坑被写进流程**：运行中的程序必须与正在读的源码匹配；checkpoint 需要验证恢复后的第一步，而不只是保存；每个性能结论都需要公平的基线和可溯源的原始数据；比较通信瓶颈之前，先确认两个运行用同一传输方式（4.5 的教训）。

该技能降低了定位与回归的成本（节省幅度本文未量化）；它不取代人的判断：人仍然评审基线、精度取舍与配方。一个例子是每步多次更新时的路由漂移：智能体从症状构建小规模复现、做判别实验并排除假设，由人决定改成每步 1 次更新。

## 6. 迁移：Nemotron，一个 Mamba 混合架构 + NVFP4

我们随后在一个结构上差异很大的模型上测试了参考配方与技能。

**Nemotron-3.5-Lightning-30B-A3B（NVFP4）** 是 GB200 上的 Mamba-2 / attention / MoE 混合架构（NVFP4 W4A16 路由专家、FP8 Mamba 投影、注意力用 FP8 KV 缓存）。基线使用 NVFP4 QAT 训练（量化规则与导出来自 NVIDIA ModelOpt）+ R3 路由重放；一致性版本共享 vLLM 的前向，不做路由重放。两个运行都用 BF16 主权重、每步 1 次更新。

循环结构有先例。在 vLLM 社区，Alexander Jiang 与 SkyRL 团队在 [IsoExec](https://vllm.ai/blog/2026-08-21-isoexec) 中为 Qwen3.5-35B-A3B 的 Gated DeltaNet（GDN）设计了分块并行循环（CPR）：保持循环形式但分块并行计算，使训练、预填充与解码共享同一舍入顺序，其**统一模型**给训练与推理一个模型定义和一套对齐的内核。IsoExec 的"零不一致"在其执行契约内成立；端到端它仍报告一个极小的非零 logprob 差异（平均绝对差约 1e-7），不同于本文的"按位一致"。Mamba-2 是同类线性递归。我们让解码精确重放预填充的分块算术而非自己的单步递归，并让训练导入与推理相同的算子，如同统一模型那样。这项对齐由 Agent + 技能完成。

在 vLLM 中，每个可能依赖 batch 组成的算子都有了 batch 不变实现，训练（一个轻量 Megatron-LM fork）导入它们：

| 算子 | 一致版本 |
| --- | --- |
| Mamba-2 SSD 扫描 | 解码精确重放预填充的分块算术，固定 autotune 配置，fp32 状态 |
| 注意力 | FlashAttention 固定 split-KV，split 数与 batch 无关 |
| 路由专家（NVFP4 W4A16：4 比特权重、16 比特激活） | CuTe-DSL grouped GEMM，单一 tactic，无 split-K，fp32 按槽位顺序合并 |
| MoE all-to-all | 单边通信，固定合并顺序 |
| Router GEMM | Batch 不变持久矩阵乘，fp32 输出 |
| 归一化 / FP8 量化 | 统一 batch 不变内核；禁止改变数值的融合 |

### 结果：在 SWE-bench Pro 上训练

我们在远程沙箱中于 SWE-bench Pro 上跑智能体 RL：每步 32 个任务 × 8 条轨迹，平均每条轨迹约 57K token，GRPO，每个运行 8 个 GB200 节点。训练集是 375 个 SWE-bench Pro 任务——底座模型的 4 次采样尝试既非全对也非全错、且 gold 补丁能在我们的沙箱中通过——因此下述分数是该子集上的训练奖励。两个运行使用相同镜像与配方，不带 TIS 或 MIS 等修正。每步 1 次更新时，更新前 rollout logprob 与训练侧重算之间的 KL 就是该步的训练-推理 KL。

![Nemotron SWE-bench Pro：训练-推理 KL、训练分数与熵](https://vllm.ai/blog-assets/figures/2026-10-14-train-inference-consistency/nemotron-swe.png)

Nemotron SWE-bench Pro：训练-推理 KL、训练分数与熵

*上：逐步训练-推理 KL；中：训练分数（当前步与前 4 步的滑动平均）；下：actor 熵。橙色：基线；蓝色：一致性版本。一致性版本第 10 步只有少数轨迹从沙箱返回，因此该分数被剔除。*

- **一致性版本**：训练-推理 KL 每一步都精确为 0，熵保持在 0.05 附近，分数从 0.56（前 10 步）升到 0.59（后 10 步），没有下滑。
- **基线**：训练-推理 KL 从 ~0.015 降到 ~0.002，但熵从 0.05 升至 2.6，分数从 0.56 跌到 0.22（前 10 步对比后 10 步）。
- **rollout 速度**：前 30 步、两个运行都健康时，一致性版本的 rollout 吞吐量是基线的 87.5%，只慢 12.5%。

![Nemotron SWE-bench Pro：rollout 吞吐量](https://vllm.ai/blog-assets/figures/2026-10-14-train-inference-consistency/nemotron-swe-rollout.png)

Nemotron SWE-bench Pro：rollout 吞吐量

*逐步 rollout 吞吐量（token/ms，当前步与前 4 步的滑动平均）。橙色：基线；蓝色：一致性版本。*

## 7. 开源

我们将其开源，让其他人可以借助该技能、现成代码和一个智能体，在自己的模型上达到训练-推理一致性，而较少依赖资深工程师逐算子排查。发布内容：

- **[train-inference-consistency 技能](https://github.com/vllm-project/vllm/pull/61551)**：完整工作流（C0–C10）、十份指南，以及 logprob 比较、梯度交叉检查等关键实践；
- **DeepSeek-V4**：在 Megatron 与 vLLM 上达到 0 diff 的真 on-policy RL 配方，[verl-project/verl#7688](https://github.com/verl-project/verl/pull/7688)；
- **Nemotron-3.5-Lightning-30B-A3B**（BF16 主权重，训练前向与权重同步时量化到部署的 NVFP4）：
  - 与训练对齐的 vLLM 按位一致推理：[aoshen02/vllm#85](https://github.com/aoshen02/vllm/pull/85)；
  - 与 vLLM 对齐的训练 actor：[aoshen02/Megatron-LM#7](https://github.com/aoshen02/Megatron-LM/pull/7)；
  - 两项 verl 改动：[aoshen02/verl#11](https://github.com/aoshen02/verl/pull/11)；
  - 训练-推理一致性配方与统一镜像 Dockerfile：[aoshen02/verl#12](https://github.com/aoshen02/verl/pull/12)。

欢迎 issue、PR，以及在你自己的模型上使用该技能的反馈。

下一篇：DeepSeek-V4.1 的训练-推理一致性已达到 0 diff；性能优化正在进行，将另发一篇博文。

## 致谢

感谢（机构按字母序）：

- **NVIDIA**：NVIDIA Research 的 [Jian Hu](https://hijkzzz.notion.site/)、Nemotron 团队的 [Nolen Liang](https://github.com/NolenLiang) 和 [Tomer](https://github.com/TomerBN-Nvidia)
- **slime**：[slime](https://github.com/THUDM/slime) 社区
- **TikTok**：[Mingrui](https://github.com/mingruimingrui)
- **Verda**：沙箱支持
- **verl**：[verl](https://github.com/verl-project/verl) 团队
