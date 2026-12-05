---
title: "在 MI355X 上用 Miles 训练 SWE 智能体：驯服长尾轨迹与复杂沙箱协同"
title_en: "Training SWE agents with Miles on MI355X: taming long-tail trajectories and complex sandbox coordination"
author: "AMD & Miles Team"
date: "October 29, 2026"
source: https://lmsys.org/blog/2026-10-22-miles-mi355x-agentic-rl/
translated: 2026-12-05
previewImg: /images/blog/miles-mi355x-agentic-rl/architecture.png
type: blog
---

# 在 MI355X 上用 Miles 训练 SWE 智能体：驯服长尾轨迹与复杂沙箱协同

> 原文：[Training SWE agents with Miles on MI355X: taming long-tail trajectories and complex sandbox coordination](https://lmsys.org/blog/2026-10-22-miles-mi355x-agentic-rl/) · LMSYS Blog · AMD & Miles Team

我们使用 Miles、SGLang、Megatron-LM 与 Harbor，在 AMD Instinct MI355X 上以完全异步的智能体化 RL 训练 Qwen3-30B-A3B-Instruct：在 SWE-bench Verified 的 100 任务分层子集上，pass@1 从 7.3% 提升到 27.5%，接近四倍。最大的瓶颈是长尾轨迹、CPU 沙箱与数据搬运。我们分享如何应对这些挑战以提升吞吐、加速学习，这些经验对 DeepSeek-V4-Flash、GLM-5.3、Kimi K3 等更大模型同样适用。

## TL;DR

- **SWE-bench Verified 子集 pass@1：7.3% → 27.5%。** Qwen3-30B-A3B-Instruct，在 100 个分层任务上评测，每任务 4 次尝试，经 SFT 与智能体化 RL 后。
- **推演吞吐约 4 倍：约 860 → 约 3,480 条轨迹/小时。** 模型与 RL 配方保持不变；推理从 1 个扩到 3 个 8-GPU MI355X 节点，配合云沙箱与并发修复。
- **RL 步快约 3 倍：850 秒 → 284 秒。** 在同一 8-GPU 推理节点上限制轨迹长度，压缩长尾。
- **384 个并发智能体沙箱。** 最大规模运行使用 3 个推理节点与 1 个训练节点，每个 8× MI355X。

## 背景

### 智能体化 RL 有何不同

在编码智能体化 RL 中，一个训练样本就是一个完整 episode。模型读一个 GitHub issue，在沙箱里跑 20 到 100 多条 shell 命令，编辑代码，只有仓库测试通过才拿到奖励。

![智能体化 RL 循环：SGLang 生成动作，CPU 沙箱执行并评分，Megatron-LM 用所得轨迹训练。](/images/blog/miles-mi355x-agentic-rl/agentic-rl-loop.png)

**图 1：** 智能体化 RL 循环。一个训练样本就是一个完整多轮 episode。

与单轮 RL 相比，这类负载带来新的问题：

- **长尾拖尾。** 同一任务的两次尝试长度可差 2.5 倍，而一个 GRPO 组必须等最慢的尝试结束才能评分，因此少数拖尾就能拖住训练。
- **关键路径上的 CPU 集群。** 每条轨迹都需要自己的沙箱来构建和测试代码。

### 架构

推理与训练运行在不同节点。推理节点运行八个单 GPU SGLang 引擎与 Harbor（管理沙箱）。训练节点运行 Megatron-LM，并把新权重推回引擎。训练完全异步，允许推演与训练重叠。trainer 在有足够已完成轨迹时即推进，而不是等待最慢的那些，减少空闲时间并提升总吞吐。

![推理与训练节点各 8 张 MI355X，通过 Miles 与 Harbor 相连。](/images/blog/miles-mi355x-agentic-rl/architecture.png)

**图 2：** 架构。Harbor 让每个智能体在沙箱中运行并调用 SGLang 引擎；Miles 把完成的轨迹批给 Megatron，后者再把新权重送回。

### 技术栈

每一层都开源，整个系统以单一 ROCm 容器发布。

![Qwen3-30B-A3B 与 mini-swe-agent 运行在 Miles、Megatron-LM、SGLang、Harbor、ROCm 7.2 与 AMD Instinct MI355X 之上。](/images/blog/miles-mi355x-agentic-rl/software-stack.png)

**图 3：** 软件栈。配方：先在约 4,000 条公开智能体轨迹（Open-SWE-Traces）上做 SFT，再在来自 47 个未出现在 SWE-bench Verified 中的仓库的约 1,350 个 SWE-smith 任务上做 RL。

### 实验设置

我们从 Qwen3-30B-A3B-Instruct 出发分两阶段训练。SFT 阶段在 Open-SWE-Traces 的约 4,000 条成功智能体轨迹上微调一个 epoch，教会模型工具格式。RL 阶段在约 1,350 个 SWE-smith 任务上运行完全异步 GRPO：每任务 8 次尝试，仓库测试通过奖励 1，无 KL 惩罚。每条轨迹每轮限 8,192 个生成 token、总计 65,536 token、80 轮。

| 项目 | 设置 |
| --- | --- |
| 模型 | Qwen3-30B-A3B-Instruct |
| 硬件 | AMD Instinct MI355X，每 GPU 288 GB HBM3E；1 个推理节点与 1 个训练节点，各 8 张 GPU（最大的 E2B 运行最多 4 节点） |
| 软件 | Miles（全异步 GRPO）、SGLang、Megatron-LM、Harbor、ROCm 7.2，同一容器 |
| 智能体 | mini-swe-agent，每条轨迹一个沙箱（本地 Docker 或 E2B microVM） |
| SFT 数据 | 约 4,000 条公开智能体轨迹（Open-SWE-Traces） |
| RL 数据 | 来自 47 个未出现在 SWE-bench Verified 中仓库的约 1,350 个 SWE-smith 任务 |
| 评估 | SWE-bench Verified，100 任务分层样本，每任务 4 次尝试，pass@1 |

## 时间都花在哪

### 步时分解

我们剖析了训练流水线。图 4 给出 trainer 侧的步时分解：actor 更新占实测步时的 63%，等待推演占 29%，log 概率重算占 8%。权重同步单独记录。我们也研究了推演时间，其中 LLM 调用与等待 CPU 沙箱启动是主要瓶颈。

![208 秒的平均训练步：actor 更新 131 秒、等待推演 60 秒、log 概率重算 16 秒。权重同步单独记录为 23 秒。](/images/blog/miles-mi355x-agentic-rl/training-step-breakdown.png)

**图 4：** 384 轨迹运行中的 trainer 侧步时分解（16 步均值）。实测步时平均 208 秒；权重同步单独记录。限制：每轮 8K 生成 token、每条轨迹 64K token、80 轮。

### 长尾问题

在 GRPO 中每个组都要等最慢的轨迹，而智能体经常耗尽每轮上下文：84% 的轨迹跑到轮次上限，而成功运行的中位数只需 8 轮。处于长尾时，引擎以接近 1 的批量解码少数序列，GPU 大部分时间闲置。32% 的推演时间花在 90% 轨迹已结束之后。

![两个任务各 8 次尝试显示推演时长不均；最慢的 AnyIO 尝试用了 28.8 分钟。](/images/blog/miles-mi355x-agentic-rl/long-tail-trajectories.png)

**图 5：** 长尾：两个任务各 8 次尝试，同模型同批量。最慢的 AnyIO 尝试用了 28.8 分钟。

我们尝试了多种策略缓解该问题。完全异步训练加更紧的长度上限带来大部分加速：步时快 3 倍，且对成功运行无影响。

### 上下文增长与 KV 缓存

每一轮都把工具输出加进上下文。按每 token 96 KB 计，一条 64K token 轨迹持有 6.3 GB KV 缓存。某次运行中引擎没有上下文上限：少数生成涨到 113K–186K token，其中约 10 条就把引擎的 150 万 token KV 缓存填满。该引擎上其余 99 个请求在超时前拿不到任何 token。把引擎上下文限制在 64K 解决了问题。以 288 GB HBM 计，一个 MI355X 引擎可同时容纳数十条 64K token 轨迹。

## CPU 侧：沙箱

### 沙箱生命周期

每条轨迹都需要自己的干净环境，含仓库、依赖与测试。数百条并发时，沙箱就是关键路径上的 CPU 集群：智能体等待时，其 GPU 槽位什么也做不了。

![本地 Docker 与 E2B microVM 的沙箱生命周期与扩展极限。](/images/blog/miles-mi355x-agentic-rl/sandbox-lifecycle.png)

**图 6：** 每条轨迹在 CPU 上经历这一沙箱生命周期。数百并发时每个阶段都以某种方式失败；底行显示各沙箱方案能扩展到多远。

### 384 条并发轨迹下的云沙箱

为把沙箱从推理节点移走，我们把它们迁到 E2B 云 microVM（各 2 vCPU、4 GB），在 4 个节点上同时跑 384 条轨迹（24 个单 GPU SGLang 引擎各 16 条）。中途重启后，推演吞吐达到约 3,480 条轨迹/小时，约为本地 Docker 基线的 4 倍。

![云轨迹时序与本地 Docker 对 E2B 的沙箱启动、安装、测试时间中位数对比。](/images/blog/miles-mi355x-agentic-rl/sandbox-timing.png)

**图 7：** 上：384 条并发轨迹下 E2B 轨迹的时间去向（稳态下正常完成的 4,211 条轨迹均值）。下：沙箱侧各步骤中位时间，本地 Docker 对 E2B。本地 Docker 数字来自同一 RL 配方的 278 条轨迹窗口。

- **沙箱启动不再是成本。** 云沙箱 1.9 秒就绪（中位，p99 为 3.7 秒），在 384 并发下保持平稳，而本地 Docker 负载下为 11.7 秒。
- **取数据与计算的步骤变慢。** 在 2 vCPU microVM 中安装智能体多花 7.5 秒、跑测试多花 8.5 秒，且每次 LLM 调用要穿过隧道（约 0.26 秒）。一条轨迹多花 15–40 秒，占其时间的 4–11%。
- **沙箱侧占轨迹的五分之一。** LLM 调用占云轨迹的 77%；测试、工具调用、智能体安装与启动合计占 22%。
- **GPU 还有余量。** 384 条轨迹时引擎队列为空，最多用了 23% 的 KV 缓存。瓶颈是沙箱并发，不是 GPU。
- **规模下可靠性保持。** 稳态下 2.6% 的轨迹失败，300,500 次隧道 LLM 调用中 0.09% 返回错误。

### 我们学到了什么

- **启动成本取决于平台。** 在自建 E2B 上一次启动 3 个沙箱，等待启动占轨迹时间 20%；E2B 云服务 1.9 秒启动一个。微基准中，新沙箱里的首次调用比重复调用慢 15 倍，因此暖池与快照比多加核心更重要。
- **基础设施故障会变成错误奖励。** 3.1% 的轨迹以基础设施错误结束，得分与错误修复一样为 0。策略因基础设施受罚，因此这类失败必须记录并过滤。
- **先崩的是隐藏上限，不是网络。** 随着我们加入更多智能体，每次失败都来自某个固定上限：每台机器最多 31 个 Docker 网络、整个集群每小时 100 次镜像下载、Miles 中 100 个智能体连接，以及一个 CPU 核心处理所有智能体请求。移除这些上限（而非增加带宽）才是扩展的关键。

## 关键修复

几乎每个问题起初都像 GPU 问题。几乎都不是。

| 修复 | 问题 | 效果 |
| --- | --- | --- |
| 限制轨迹长度 | 长度上限前，失败智能体可能循环 200 多轮并拖住整步 | 步时快 3 倍 |
| 移除隐藏并发上限 | HTTP 连接池把智能体限在 100；一个代理进程把全部 LLM 调用串行化 | 与推理扩容、云沙箱一起贡献了约 4 倍推演收益 |
| 共享沙箱网络 | Docker 每节点仅允许约 31 个沙箱网络 | 每节点数百个沙箱 |
| 在引擎中限制上下文 | 失控生成填满 KV 缓存 | 不再 KV 抖动 |
| 固定 NCCL 接口 | 跨节点权重同步选中重复 Docker IP 而挂起 | 同步可靠 |
| 保留 HIP graph，加看门狗 | 偶发 GPU 故障；关闭 graph 会让吞吐减半 | 全速、自动恢复 |

## 结果

### 解决率

图 8 跟踪配方各阶段的 SWE-bench Verified pass@1，在 500 个 Verified 任务的 100 任务分层子集上，每任务 4 次尝试。基座模型解出 7.3% 的任务，在约 4,000 条公开智能体轨迹上 SFT 后提升到 12.8%。智能体化 RL 再加 14.7 个百分点，达到 27.5%：它把 SFT 分数翻了一倍以上，占总增益的近四分之三。所有 RL 任务来自未出现在 SWE-bench Verified 中的 SWE-smith 仓库，因此这一增益是在策略 RL 期间从未见过的代码库上测得的。

![SWE-bench Verified 子集 pass@1 从基座模型的 7.3% 升至 SFT 后的 12.8%，再到智能体化 RL 后的 27.5%。](/images/blog/miles-mi355x-agentic-rl/swe-bench-solve-rate.png)

**图 8：** SWE-bench Verified 解决率（pass@1，100 任务分层样本，各 4 次尝试）：基座模型 7.3%，SFT 后 12.8%，智能体化 RL 后 27.5%。

### 吞吐

| 指标 | 之前 | 之后 |
| --- | --- | --- |
| 训练步时 | 850 秒 | 284 秒 |
| 推演吞吐 | 约 860 条轨迹/小时 | 约 3,480 条轨迹/小时 |
| 并发轨迹 | 约 100 | 384 |
| 负载下 LLM 调用延迟 | 12.6 秒 | 4.4 秒 |

这些测量来自 2 到 4 个 MI355X 节点的运行，模型与 RL 配方固定不变。约 4 倍的推演吞吐增益结合了推理从 1 个到 3 个 8-GPU 节点的扩容、云沙箱与并发上限移除。约 3 倍的步时增益来自在同一 8-GPU 推理节点上限制轨迹长度。这是两组独立对比，而非同一固定硬件的前后对比。

### 训练稳定性

该运行训练了 145 步，并从检查点重启三次后仍存活。曲线没有漂移也没有爆炸。

![145 个 RL 步与三次重启中的奖励、响应长度、梯度范数与 trainer 对 SGLang 的 log 概率差。](/images/blog/miles-mi355x-agentic-rl/training-stability.png)

**图 9：** 27.5% 结果背后的 RL 运行训练曲线。红色为推演上实测，紫色为 trainer 上实测。灰点为每批奖励（8 任务 × 8 尝试），线为 10 步均值。虚线标记从检查点恢复。梯度范数轴按常规范围缩放，那个越界的步以标记点绘制。

- **奖励缓慢稳定上升。** 10 步均值在训练任务上从 0.13 升到 0.17。单批在 0 到 0.47 之间摆动，因为每批抽取新任务。
- **更新保持小幅度。** 梯度范数中位数为 0.07。有一个步（140）达到 0.77，仍低于 1.0 的裁剪阈值，trainer–推理差距与有效样本量均无变化。下一步回到 0.09。有八个批次梯度为零，因为其中没有任务同时存在通过与失败的尝试。
- **Trainer 与推理引擎一致。** 每 token 平均 log 概率差保持在 0.011 附近且随运行略降。重要性权重的有效样本量平均 93%，离策略校正很少需要介入。
- **无长度漂移。** 响应稳定在每条轨迹约 30K token，既没有塌缩为短回答，也没有涨向上下文上限。

## 结论

智能体化 RL 在 AMD Instinct MI355X 上端到端跑通：在 SWE-bench Verified 的 100 任务分层子集上，Qwen3-30B-A3B-Instruct 的 pass@1 从 7.3% 提升到 27.5%，训练稳定。在模型与 RL 配方固定的前提下，推理从 1 节点扩到 3 节点、使用云沙箱、移除并发上限，带来约 4 倍更高的推演吞吐。另外，在同一 8-GPU 推理节点上限制轨迹长度，让训练步快约 3 倍。

## 下一步：前沿规模的智能体化 RL

- **更大的前沿模型：** 在 DeepSeek-V4-Flash、GLM-5.3 及其他已在 MI350 系列 GPU 上用 Miles 测试过的模型上运行同一配方。
- **规模：** 突破 384 个并发沙箱，把推理铺到更多节点。
- **停止浪费的推演：** 教会智能体直接提交，而不是循环到轮次上限。
- **更多特性：** 研究粘性会话与分层 KV 缓存的收益。
- **更多应用：** 把研究扩展到其他智能体化负载。

## 参考

- [Miles](https://github.com/radixark/miles)，RL 框架（SGLang + Megatron-LM）
- [Miles 的 ROCm 支持](https://www.lmsys.org/blog/2026-03-17-rocm-miles-rl-amd/)，LMSYS 博客
- [Harbor](https://github.com/harbor-framework/harbor)，智能体与沙箱框架
- [mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent) · [SWE-smith](https://github.com/SWE-bench/SWE-smith) · [Open-SWE-Traces](https://huggingface.co/datasets/nvidia/Open-SWE-Traces) · [SWE-bench Verified](https://www.swebench.com)
