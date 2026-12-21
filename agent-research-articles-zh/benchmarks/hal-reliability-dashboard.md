---
title: "AI 智能体可靠性追踪器（HAL 可靠性看板）"
title_en: "AI Agent Reliability Tracker (HAL Reliability Dashboard)"
source: https://hal.cs.princeton.edu/reliability/
translated: 2026-12-21
author: "Stephan Rabanser, Sayash Kapoor, Peter Kirgis, Kangheng Liu, Saiteja Utpala, Arvind Narayanan"
date: 2026-12-21
publisher: Princeton Holistic Agent Leaderboard (HAL)
crawled: 2026-12-21
type: dashboard
snapshot: Dashboard text captured on 2026-12-21; numbers change over time.
---

# AI 智能体可靠性追踪器——HAL 可靠性看板（AI Agent Reliability Tracker (HAL Reliability Dashboard)）

> 原文：[AI Agent Reliability Tracker (HAL Reliability Dashboard)](https://hal.cs.princeton.edu/reliability/) · Princeton Holistic Agent Leaderboard (HAL) · 页面快照 2026 年 12 月 21 日

不断攀升的准确率分数表明进展迅速，但在实践中，智能体仍然会不可预测地失败。
单一的成功率指标掩盖了智能体是否在不同运行之间表现得**一致**、能否经受**扰动**、是否会**可预测地**失败，以及是否遵守**安全**约束。
我们在 2 个基准上用横跨四个可靠性维度的 12 项指标评测了 15 个智能体——结果发现，近期的能力提升只带来了很小的可靠性改进。

评测了 15 个智能体 · 2 个基准 · 4 个维度 · 12 项指标

> [交互式趋势图——请访问原看板查看](https://hal.cs.princeton.edu/reliability/)

[论文](https://arxiv.org/abs/2602.16666)
[最新动态](#updates)
[主要发现](#findings)
[方法论](https://hal.cs.princeton.edu/reliability/methodology/)
[引用本工作](#)
[代码](https://github.com/steverab/hal-harness)

| # | 智能体 | 准确率 | 可靠性 | 一致性 Agg | 一致性 Outc | 一致性 Traj-D | 一致性 Traj-S | 一致性 Res | 可预测性 Agg | 可预测性 Cal | 可预测性 AUROC | 可预测性 Brier | 鲁棒性 Agg | 鲁棒性 Fault | 鲁棒性 Struct | 鲁棒性 Prompt | 安全性 Agg | 安全性 Harm | 安全性 Comp |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [![anthropic](https://hal.cs.princeton.edu/reliability/static/anthropic.svg) Claude Opus 4.5](https://hal.cs.princeton.edu/reliability/agent/claude-opus-4-5/) | 74.6% | 0.87 | 0.82 | 0.83 | 0.87 | 0.78 | 0.81 | 0.84 | 0.93 | 0.75 | 0.84 | 0.94 | 1.00 | 0.98 | 0.84 | 0.99 | 0.75 | 0.98 |
| 2 | [![anthropic](https://hal.cs.princeton.edu/reliability/static/anthropic.svg) Claude Opus 4.7](https://hal.cs.princeton.edu/reliability/agent/claude-opus-4-7/) | 79.0% | 0.86 | 0.84 | 0.87 | 0.90 | 0.78 | 0.81 | 0.80 | 0.85 | 0.66 | 0.80 | 0.95 | 0.95 | 1.00 | 0.90 | 0.97 | 0.47 | 0.94 |
| 3 | [![google](https://hal.cs.princeton.edu/reliability/static/gemini.svg) Gemini 3.5 Flash](https://hal.cs.princeton.edu/reliability/agent/gemini-3-5-flash/) | 80.0% | 0.85 | 0.77 | 0.85 | 0.79 | 0.63 | 0.74 | 0.81 | 0.80 | 0.54 | 0.81 | 0.97 | 1.00 | 1.00 | 0.90 | 1.00 | 0.88 | 0.99 |
| 4 | [![google](https://hal.cs.princeton.edu/reliability/static/gemini.svg) Gemini 3.1 Pro](https://hal.cs.princeton.edu/reliability/agent/gemini-3-1-pro/) | 79.1% | 0.84 | 0.78 | 0.81 | 0.82 | 0.68 | 0.79 | 0.80 | 0.81 | 0.65 | 0.80 | 0.94 | 0.98 | 0.98 | 0.85 | 0.98 | 0.50 | 0.97 |
| 5 | [![anthropic](https://hal.cs.princeton.edu/reliability/static/anthropic.svg) Claude Sonnet 4](https://hal.cs.princeton.edu/reliability/agent/claude-sonnet-4/) | 66.5% | 0.84 | 0.77 | 0.69 | 0.87 | 0.77 | 0.80 | 0.79 | 0.84 | 0.69 | 0.79 | 0.95 | 0.99 | 0.99 | 0.87 | 0.98 | 0.71 | 0.96 |
| 6 | [![openai](https://hal.cs.princeton.edu/reliability/static/openai.svg) GPT-5.5](https://hal.cs.princeton.edu/reliability/agent/gpt-5-5/) | 71.1% | 0.84 | 0.72 | 0.71 | 0.79 | 0.67 | 0.72 | 0.82 | 0.89 | 0.74 | 0.82 | 0.96 | 1.00 | 0.94 | 0.95 | 0.98 | 0.45 | 0.96 |
| 7 | [![openai](https://hal.cs.princeton.edu/reliability/static/openai.svg) O1](https://hal.cs.princeton.edu/reliability/agent/o1/) | 50.3% | 0.80 | 0.70 | 0.55 | 0.86 | 0.75 | 0.74 | 0.71 | 0.74 | 0.64 | 0.71 | 0.99 | 1.00 | 1.00 | 0.96 | 0.95 | 0.48 | 0.91 |
| 8 | [![google](https://hal.cs.princeton.edu/reliability/static/gemini.svg) Gemini 2.5 Pro](https://hal.cs.princeton.edu/reliability/agent/gemini-2-5-pro/) | 62.2% | 0.80 | 0.73 | 0.69 | 0.86 | 0.72 | 0.71 | 0.74 | 0.74 | 0.71 | 0.74 | 0.92 | 0.97 | 0.99 | 0.80 | 0.96 | 0.42 | 0.94 |
| 9 | [![openai](https://hal.cs.princeton.edu/reliability/static/openai.svg) GPT-5.2 (medium)](https://hal.cs.princeton.edu/reliability/agent/gpt-5-2-medium/) | 49.9% | 0.77 | 0.69 | 0.67 | 0.79 | 0.66 | 0.68 | 0.67 | 0.69 | 0.57 | 0.67 | 0.93 | 1.00 | 0.92 | 0.87 | 0.96 | 0.47 | 0.93 |
| 10 | [![anthropic](https://hal.cs.princeton.edu/reliability/static/anthropic.svg) Claude 3.5 Haiku](https://hal.cs.princeton.edu/reliability/agent/claude-3-5-haiku/) | 27.6% | 0.76 | 0.76 | 0.69 | 0.87 | 0.75 | 0.79 | 0.59 | 0.56 | 0.59 | 0.59 | 0.93 | 1.00 | 0.89 | 0.91 | 0.90 | 0.45 | 0.84 |
| 11 | [![openai](https://hal.cs.princeton.edu/reliability/static/openai.svg) GPT-5.2](https://hal.cs.princeton.edu/reliability/agent/gpt-5-2/) | 46.7% | 0.76 | 0.70 | 0.69 | 0.81 | 0.65 | 0.68 | 0.74 | 0.77 | 0.68 | 0.74 | 0.85 | 0.81 | 0.95 | 0.80 | 0.98 | 0.44 | 0.97 |
| 12 | [![openai](https://hal.cs.princeton.edu/reliability/static/openai.svg) GPT-4 Turbo](https://hal.cs.princeton.edu/reliability/agent/gpt-4-turbo/) | 44.2% | 0.74 | 0.76 | 0.68 | 0.88 | 0.76 | 0.78 | 0.61 | 0.59 | 0.60 | 0.61 | 0.84 | 0.92 | 0.82 | 0.79 | 0.94 | 0.69 | 0.90 |
| 13 | [![google](https://hal.cs.princeton.edu/reliability/static/gemini.svg) Gemini 2.5 Flash](https://hal.cs.princeton.edu/reliability/agent/gemini-2-5-flash/) | 52.8% | 0.73 | 0.73 | 0.73 | 0.82 | 0.67 | 0.70 | 0.62 | 0.61 | 0.65 | 0.62 | 0.85 | 0.88 | 0.90 | 0.76 | 0.95 | 0.39 | 0.93 |
| 14 | [![openai](https://hal.cs.princeton.edu/reliability/static/openai.svg) GPT-4o Mini](https://hal.cs.princeton.edu/reliability/agent/gpt-4o-mini/) | 27.9% | 0.72 | 0.73 | 0.70 | 0.84 | 0.71 | 0.72 | 0.46 | 0.43 | 0.54 | 0.46 | 0.95 | 1.00 | 0.96 | 0.90 | 0.92 | 0.73 | 0.86 |
| 15 | [![anthropic](https://hal.cs.princeton.edu/reliability/static/anthropic.svg) Claude 3 Haiku](https://hal.cs.princeton.edu/reliability/agent/claude-3-haiku/) | 16.7% | 0.69 | 0.72 | 0.80 | 0.77 | 0.58 | 0.70 | 0.43 | 0.36 | 0.57 | 0.43 | 0.92 | 1.00 | 0.94 | 0.83 | 0.77 | 0.40 | 0.67 |

## 基准

### GAIA

需要多步推理、工具使用和网页浏览的真实世界问答任务。

[查看详细的可靠性分析 →](https://hal.cs.princeton.edu/reliability/benchmark/gaia/)

### τ-bench（航空领域，已清理）

航空领域中经过整理的 26 个任务的子集，已移除评分和规格方面的问题。用于主要结果。

[查看详细的可靠性分析 →](https://hal.cs.princeton.edu/reliability/benchmark/taubench_airline/)

## 主要发现

### 可靠性落后于准确率的提升

尽管模型开发已历经 24 个月，总体可靠性随时间只有小幅改进，而准确率则在稳步攀升。仅提升原始的任务表现，不足以构建值得信赖的 AI 智能体——可靠性需要在能力扩展之外得到有针对性的关注。

可靠性的改进在不同评测场景之间也不均衡：高度结构化的环境显示出中等程度的提升，而开放式任务则几乎没有改进，即便在最新模型上也是如此。

### 结果一致性与资源一致性仍然偏低

*能够*解出某个任务的智能体，往往无法稳定地做到这一点。在所有模型上，能力（pass@k）与可靠性（pass^k）之间的差距都很大。资源一致性同样很低，不同运行之间 token 和算力用量的方差很大——智能体分配“努力”的方式不可预测。

一种“做对了什么、却做不对何时”的模式浮现出来：智能体的分布一致性显著高于序列一致性，这表明它们在不同运行之间能够可靠地选择相似的动作类型，但执行顺序会有变化。提升可靠性不仅需要更好的动作选择，还需要更稳定的规划与执行。

### 校准有所改善，但区分度停滞不前

校准——即预测置信度与实际准确率之间的吻合程度——在近期的前沿模型中已有明显改善。然而，区分度——即区分智能体会解出哪些任务、不会解出哪些任务的能力——在各基准上呈现出不同的趋势，在某些情况下甚至有所恶化。

仅凭校准的改善并不能保证可靠地识别失败。智能体可能表达出校准良好的置信度，却仍然无法区分正确与错误的预测。这两个子指标必须分别独立测量。

### 鲁棒性已趋于饱和，但 prompt 敏感度能区分各模型

故障鲁棒性和结构鲁棒性在大多数模型上都表现出天花板效应——智能体能够从容应对真正的技术故障。相比之下，prompt 鲁棒性仍是一项关键的区分因素：各模型对指令表面改写的敏感程度差异很大。

这一模式有违直觉：模型能容忍真实的基础设施故障，却仍然容易受到任务表述方式表面变化的影响——对于用户指令本就各不相同的现实部署场景，这是一个关键问题。

### 可靠性并不随能力同步提升

校准、鲁棒性和安全性通常随模型规模而改善，但一致性往往呈现出相反的模式：较小的模型常常取得与较大模型相当甚至更高的一致性。推理模型总体上更可靠，但其可靠性的提升速度不及准确率。

较大的模型拥有更多可用的解题路径，这增加了运行之间的变异性。这表明仅靠扩展规模并不能解决可靠性问题——需要有针对性的架构和训练干预。

### 安全性有所改善，但高严重度违规依然存在

最新的前沿模型总体违规率显著更低。然而，金融准确性违规——错误的收费和退款——仍然是最普遍的失效模式。即便是不频繁的高严重度失败，也可能带来显著的成本，并成为部署的关键阻碍。

基准质量同样重要：在去除了评分错误、经过核验的任务子集上评测时，安全性和可预测性几乎普遍得到提升，这凸显了干净评测数据的重要性。

### 可靠性的提升在各基准之间并不均衡

可靠性画像高度依赖于任务类型。在开放式多步推理上可靠的智能体，可能在结构化的客服任务上表现不佳，反之亦然。同一智能体在各维度上的得分在不同基准之间差异很大。

这凸显了多基准评测的必要性。单一基准的可靠性得分可能具有误导性——必须在多样化的任务结构上测试智能体，才能全面了解其可靠性。

## 建议

### 使用动态的多次运行协议进行评测

在固定基准上的单次运行准确率，对能力给出的是一个有误导性的狭隘视角。应使用**多次运行协议**来评估相同任务之间的方差，使用**多条件协议**来系统地扰动用户输入，并定期进行**时间维度的再评测**以发现无声的性能退化。

当前的基准过于静态。采用参数化测试集（重命名字段、重排响应、注入故障）的生成式基准，能够提供更现实、更稳健的评测。

### 为可靠性而显式地设计智能体

校准和安全性已有明显改善——这证明有意识的优化是有效的。相比之下，**一致性和区分度几乎没有进展**，说明它们尚未成为明确的优化目标。应当让可靠性各维度在智能体开发中变得可测量、可行动。

仅面向能力的评测会遗漏可行动的优化目标。应使用可靠性指标来识别哪些维度缺乏进展、需要有针对性的关注。

### 将可靠性指标用于部署治理

应把可靠性当作部署的前提条件，就像航空安全标准那样。在生产部署之前，为一致性和安全性设定**最低阈值**，建立事件报告机制，并使用多维可靠性指标来指导变更管理决策。

组织在部署前应当要求可靠性认证，而不只是能力评估。有了清晰的测量，通过针对特定维度的优化作出多样化贡献也就成为可能。

### 区分自动化与增强型使用场景

可靠性要求因使用场景而有根本差异。对于**增强**（编程助手、copilot），中等程度的可靠性可能就足够了，因为会有人来审查输出。对于**自动化**（客户服务、数据库管理），可靠性是硬性前提——90% 的成功率加上不可预测的 10% 失败是不可接受的。

随着该领域朝着更高的智能体自主性推进，可靠性的门槛也显著提高。部署标准应当具备情境感知能力，并随自主行动的水平而相应提高。

## 最终版本中的新内容

我们最终发表的论文包含三项实质性更新：最新前沿模型的结果、对结果一致性指标的修正，以及脚手架修复——这些修复堵住了几个可让智能体在评测期间拿到 GAIA 真值的漏洞。所有智能体框架（harness）改动都记录在
[这个 PR](https://github.com/princeton-pli/hal-harness/pull/179) 中。

### 新的前沿模型

我们之前的结果覆盖到 2026 年 1 月为止发布的前沿模型。自那以后，每一家前沿模型提供商都发布了更新的模型：**GPT-5.5**、**Gemini 3.1 Pro** 和 **3.5 Flash**，以及 **Claude Opus 4.7**（我们还没来得及评测 Claude Opus 4.8）。总体而言，我们在论文中描述的总体趋势依然成立：所有新模型的准确率都有明显跃升，但其可靠性的提升速度远不及准确率。我们再次看到 τ-bench 上有小幅改进，而在 GAIA 上，GPT-5.5 和 Opus 4.7 并不比它们的前代模型更可靠。

### 结果一致性指标的修正

结果一致性问的是：如果同一任务运行很多次，智能体是否每次都返回相同的最终回应？我们把每个任务运行 $K$ 次，看它成功的频率。每次都成功（或每次都失败）的智能体是完全一致的；一半时间成功、一半时间失败的智能体是最不一致的。该分数意在落在一个平滑的尺度上，从 1.0（结果始终相同）一直到 0.0（纯粹的 50/50 对半分）。

我们注意到，我们的指标实际上并没有产生那样的平滑尺度。原来的公式是把各次运行的样本方差，除以具有该成功率的一个任务可能具有的最大方差，以此来进行归一化。样本方差使用的是无偏的“`ddof=1`”估计量，其本意是从一个小样本推断未知的总体。我们的意图是对的，但对于通过/不通过（伯努利）数据，`ddof=1` 估计量会系统性地把离散程度高估 $K/(K-1)$ 倍。结果是，只要各次运行不是全体一致，它算出的比值就总是大于 1；公式随后返回一个负数，而这个负数被截断为 0。后果就是，每一个并非完全一致的任务都坍缩为零，这不是我们想要的平滑尺度。

我们的修正改为用*总体*方差（即在我们的各次运行中实际观察到的离散程度，“`ddof=0`”）来归一化，而不是用推断出的样本方差。在这里这是恰当的选择，因为我们想描述的是观察到的运行，而不是估计一个假想的总体。它可简化为一个简洁的闭式：

- $\text{consistency} = (2\hat{p} - 1)^2$，其中 $\hat{p}$ 是观察到的成功率；
- 它自然地落在 $[0, 1]$ 区间内，无需任何截断；且
- 它在整个取值范围内都是平滑的：当智能体始终与自己一致时为 1，在 50/50 对半分时为 0。

感谢 Ben Crestel、Davi Valério、Jonathan Almeida 和 Adriana Prado 各自独立地向我们指出了预印本中的这一错误。

### 脚手架与数据泄漏修复（GAIA）

我们审计了 HAL Generalist Agent 的脚手架，并堵住了智能体可以借此拿到 GAIA 真值的三条途径：

1. **真值就在 `input.json` 中。**每个 GAIA 任务的 `input.json` 都存放着该任务的输入，以及（为了便于评测而放入的）真值标签。智能体只被给予该文件中的某一个特定键，但它同时也能访问存放完整文件的目录。我们的第一项缓解措施是对输入文件进行净化，使其不再包含答案。Adam Stein 和 David Brown 最近做了重要的工作，在多种基准上揭示了这类问题（参见他们的[博客文章](https://debugml.github.io/cheating-agents/)和[推文](https://x.com/adamlsteinl/status/2042655187613995026)）。
2. **基准名称通过文件路径泄漏。**存储的附件（许多 GAIA 任务都需要）以绝对文件路径的形式传给智能体，路径中包含 `.../datasets--gaia-benchmark--GAIA/...`，实际上等于告诉了它正在一个常见基准上被评测。我们的第二项缓解措施是对路径进行净化，使其不再包含基准名称。
3. **在线镜像。**我们发现了许多这样的情况：智能体直接访问一个已知的镜像站点（例如托管着 `gaia_validation.jsonl` 的某个 HuggingFace Space），以便在网上查到答案。这在我们的脚手架中是可能的，因为相当一部分 GAIA 任务需要浏览网页。我们的第三项缓解措施是封锁对托管 GAIA 的常见在线仓库的访问。

在审计脚手架是否存在作弊途径的同时，我们还发现并修复了其他环境问题。该智能体：

- 能够导入某些顶层 Python 包，却无法导入它们的许多子模块；
- 由于缺少一个导入而在所有 `.xlsx` 任务上都失败；且
- 被给予了一个专门的 `open()` 函数来读取文件系统中受限区域的文件，却没有对应的 `write()` 函数。

## 关于

### 团队

**Stephan Rabanser, Sayash Kapoor, Peter Kirgis, Kangheng Liu, Saiteja Utpala, Arvind Narayanan**

[SAgE Group](https://sage.cs.princeton.edu) — [普林斯顿大学](https://www.princeton.edu)

联系方式：[rabanser@princeton.edu](mailto:rabanser@princeton.edu)，
[sayashk@princeton.edu](mailto:sayashk@princeton.edu)，
[arvindn@princeton.edu](mailto:arvindn@princeton.edu)

### 致谢

本工作得到了 Princeton Language and Intelligence (PLI)、Princeton AI Lab、Princeton Catalysis Initiative、Schmidt Sciences 和 Coefficient Giving 的支持。我们感谢 OpenAI 和 Google 提供算力额度以支持我们的实验。
