---
title: "GPT-6.1 Sol"
title_en: "GPT-6.1 Sol"
date: 2026-09-22
source: https://openai.com/index/introducing-gpt-6-1-sol/
crawled: 2026-12-22
translated: 2026-12-24
---

# GPT-6.1 Sol

> 原文：[GPT-6.1 Sol](https://openai.com/index/introducing-gpt-6-1-sol/) · OpenAI 博客

## 以五分之一的价格获得接近 Astra 的智能

我们推出 **GPT-6.1 Sol**，它是 GPT-6 Sol 的一次升级，在智能体编程、计算机使用（computer use）和专业工作上接近 GPT-6 Astra 的智能，而输入和输出 token 价格仅为 Astra 标准价格的五分之一。缓存输入的价格仅为**每百万 token $0.10**——比标准输入价格低 95%，比 GPT-6 Sol 的缓存输入价格低 50%——给开发者留出更大空间，去构建和运行跨请求复用上下文的高能力智能体。

| 模型 | 说明 | 输入（$/百万 token） | 输出（$/百万 token） | 缓存输入（$/百万 token） |
|---|---|---|---|---|
| GPT-6 Astra | 我们最智能的模型，用于获得最佳结果。 | $10.00 | $50.00 | $1.00 |
| GPT-6.1 Sol | 以五分之一的价格获得接近 Astra 的智能。 | $2.00 | $10.00 | $0.10 |
| GPT-6 Luna | 快速高效，支撑大规模的日常工作。 | $0.10 | $0.50 | $0.01 |

## 在各类任务上更强的 Sol

GPT-6.1 Sol 为重要的日常工作提供了能力与成本的新平衡。相较 GPT-6 Sol，它在复杂专业任务上有大幅提升——从编写和调试代码，到理解文档、执行多步骤业务工作流。在其中若干评测上，它以低得多的成本逼近 GPT-6 Astra 的表现。

### 编程

在评估真实代码库中复杂软件工程任务的 **DeepSWE v1.1** 上，GPT-6.1 Sol 以约五分之一的成本追平 GPT-6 Astra，同时以更低的推理投入（reasoning effort）和成本，超出 GPT-6 Sol 的最佳成绩 6.4 个百分点。

*在 [DeepSWE 1.1](https://deepswe.datacurve.ai/) 中，AI 智能体解决原创的长周期软件工程任务。*

### 专业工作

在 **GDP.pdf** 上——该基准衡量模型使用复杂 PDF 文档（包括表格、图表、示意图和细则细节）回答专业问题的准确性——在测试的各项推理设置下，GPT-6.1 Sol 的得分都高于带回退（fallback）的 Opus 5.5，且每任务成本不到其一半。它还以约五分之一的每任务成本，逼近 GPT-6 Astra 的当前最佳表现。

*在 [GDP.pdf](https://surgehq.ai/benchmarks/gdp-pdf) 中，模型须回答关于复杂 PDF 的真实提示词，这些 PDF 取自金融、医疗、法律及其他七个专业领域的实际工作流。*

在衡量智能体能否正确完成多步骤业务工作流的 **AutomationBench** 上，GPT-6.1 Sol 在中等推理投入下比 Opus 5.5 高出 2.2 个百分点，成本约为其三分之一。同一设置下，该分数也比 GPT-6 Sol 高 4.8 个百分点。

*在 [AutomationBench 1.0.6](https://zapier.com/benchmarks) 中，AI 智能体使用 47 个工具，接受覆盖销售、营销、运营、支持、财务和人力资源的端到端工作流测试。Claude Fable 5.1 的数据点低估了其实际成本，因为它未计入回退的成本，而回退发生在约 40% 的任务上。*

### 计算机使用（computer use）

GPT-6.1 Sol 在需要与计算机应用程序交互的任务上也取得了长足进步。在 **OSWorld 2.0** 离线集——它在高难度计算机使用工作流上评估智能体——GPT-6.1 Sol 在最大推理投入下比 GPT-6 Sol 高出 7 个百分点，成本却不到其一半。它与 Astra 在最大推理投入下的得分相差在 2.1 个百分点之内，每任务成本约为其七分之一。

*在 [OSWorld 2.0](https://osworld-v2.xlang.ai/) 中，AI 智能体尝试涵盖日常任务与专业任务的长周期计算机使用工作流。我们报告的是 v2026.08.08 版本离线集上的部分奖励（partial reward）。*

### 科学研究

在评估科学工作流（包括数据分析、仿真和定理证明）的 **Terminal-Bench Science 0.1** 上，GPT-6.1 Sol 在最大推理投入下的得分是 GPT-6 Sol 的两倍多，每任务成本却不到其一半。在最大投入下，GPT-6.1 Sol 平均每任务花费 $5.47，相比之下 Opus 5.5 为 $23.21、Astra 为 $23.80——以低逾 75% 的成本交付了强大的科学能力。

GPT-6 Astra 仍以 68.1% 的成绩在受测模型中名列第一，最困难的科学研究任务仍应使用它。

*在 [Terminal-Bench Science 0.1](https://www.terminal-bench-science.ai/) 中，智能体使用代码和终端工具完成科学研究工作流，包括分析数据、运行仿真和拟合模型。*

### 事实性

GPT-6.1 Sol 还提升了困难提示词下的事实准确性。相较 GPT-6 Sol，它最大的事实性改进出现在低推理投入下：包含事实错误的回答占比从 11.4% 降至 7.7%，降幅约 32%。在测试的各项推理设置下，其错误率与 GPT-6 Astra 相差保持在 1.9 个百分点以内，而每任务成本不到其五分之一。

这项评测衡量的是：在用户标记过早前模型错误的去标识化对话中，至少包含一处事实错误的回答占比。这些刻意设置的高难度提示词并不代表典型使用情形。

*我们在去标识化的 ChatGPT 对话上评估事实性，这些对话中用户曾标记先前模型的事实错误。这类易诱发错误的对话并不代表典型使用情形——在典型使用中，事实错误要少见得多。*

## 安全地部署 GPT-6.1 Sol

在我们的对齐评测中，GPT-6.1 Sol 相比 GPT-6 Sol 有显著改进，进一步向 GPT-6 Astra 靠拢。

GPT-6.1 Sol 对自身局限更透明，在尊重用户意图和安全约束上也更可靠。在高难度评测中，它对搜索工具损坏的透明度、对显式限制的遵守，以及在智能体任务中避免未授权结果方面的失败率都低于 GPT-6 Sol。我们未观察到绕过自动化安全审查器的尝试，与 GPT-6 Astra 和 GPT-6 Sol 持平。完整细节见 [GPT-6.1 Sol 系统卡片附录](https://deploymentsafety.openai.com/gpt-6-1-sol)。

下列评测刻意测试高难度情境，并不衡量典型使用下的失败率。

## 定价与可用性

GPT-6.1 Sol 从今天起面向 ChatGPT Work 和 Codex 中的所有 Plus、Pro、Business、Enterprise 和 Edu 用户开放。GPT-6.1 Sol 尚未在 Chat 中提供。开发者也可以通过 OpenAI API 以 gpt-6.1-sol 访问它。其标准 API 价格为每百万输入 token $2、每百万缓存输入 token $0.10、每百万输出 token $10。未来几天内，我们还将提供 GPT-6.1 Sol [Ultrafast](https://openai.com/index/devday-2026-recap)，在 Codex 中的 token 生成速度最高可达标准速度的 8 倍。
