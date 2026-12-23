---
title: "六个团队如何评估新模型"
title_en: "How six teams evaluate new models"
date: 2026-12-17
source: https://claude.com/resources/articles/how-teams-evaluate-new-models
crawled: 2026-12-22
translated: 2026-12-23
---

# 六个团队如何评估新模型

> 原文：[How six teams evaluate new models](https://claude.com/resources/articles/how-teams-evaluate-new-models) · Claude 博客

公共基准测试是了解模型能力的一个有用起点。但正如我们在发布 [Claude Opus 5.5](https://www.anthropic.com/claude-opus-5-5)时指出的，在如今的能力水平上，基准测试的差距本身讲不完整个故事。先进模型开始让许多基准测试趋于饱和。例如，在 SWE-bench Pro 的一个子集上，[Claude Opus 5.5 解决了 89.9% 的任务，Claude Fable 5.2 解决了 93%](https://assets.claude.com/27d60918d218125e7504bc7354c4b4626ec56b11.pdf)。有时，这些微小的差距来自[基础设施噪声](https://www.anthropic.com/engineering/infrastructure-noise)，而不是性能差异。

我们关于[AI 智能体 eval](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)的指南介绍了评分器、试验次数和通过率的机制。但要了解 eval 在实践中的样子，我们考察了六个团队（一家交易公司、一家对冲基金、一家咨询公司和三家软件公司）如何用他们真正在做的工作来测试新模型。

这些团队用真实工作构建 eval、跑遍每一个 effort 设置、在准确性之外同时给速度、成本和一致性打分，并且持续检视 eval 本身。下面是他们的做法，以及你可以借鉴的部分。

## 1. 用真实工作构建 eval

要了解模型在你的工作上表现如何，就用真实世界的任务构建 eval，并按你自己的人被要求达到的标准打分。Rogo 和 Walleye Capital 就是这样设计 eval 的：由真正做这项工作的领域专家创建任务、参考答案和量规。

### Rogo：用与分析师相同的标准要求模型

Rogo 运营一个面向投资银行、私募股权公司和其他金融机构的 AI 平台。

公共金融基准测试通常在把原文直接交给模型的前提下，测试一项子技能或一个最终数字。“金融业对从业者的要求更高。”Rogo Applied AI 团队的 Alex Wang 说，“金融中的判断在核心分析开始之前就要行使——从确定合适的信息来源（财报、电话会纪要还是市场数据），到调和每家公司或每笔交易所特有的细节。”

为了复刻金融工作，Rogo 构建了 BigFinance Bench：928 道由金融从业者撰写的开放式研究任务，覆盖估值、可比公司分析、并购、盈利质量和筛选。在 Rogo 的 eval 中，模型带着工具开卷作答，就像金融从业者会做的那样。

围绕这份基准，Rogo 制定了 15,656 条独立评分标准，由 52 位金融从业者撰写，并经 12 位资深评审独立审计。每道任务平均有 17 条加权标准，评估的是底层研究的质量、金融概念的应用和分析的严谨性，而不只是最终答案的准确性。通过给每一步打分，Rogo 能更清晰地看出模型的真实表现。

“推导过程干净但答案错了，一分钟就能改好；答案正确但没有推导，就没法信任，也就没法用。”Wang 说。

### Walleye Capital：在工作发生的地方测试

对冲基金 Walleye Capital 用它的研究员实际处理的那类任务、在他们实际使用的环境里构建 eval。“公共基准在这里说明不了什么，因为它们没有跑在我们的数据、代码和惯例上。”Walleye Capital 中央股票量化研究工程负责人 Frank Corrao 说。

任务从常规数据分析，到 alpha 建模和组合优化。智能体在 Walleye 代码的一份真实 checkout 中工作，可以访问真实市场数据。

这些 eval 帮助 Walleye 的团队了解工作流的哪些环节可以信赖模型、哪些环节人仍需更紧密地参与，也帮助 Walleye 判断模型周围的指令、工具和执行框架应当如何改进。

## 2. 新模型发布后，重新测试每一个 effort 等级

新模型发布后，你会想重新审视你的 effort 设置——它决定模型在回答之前推理、检查和探索的程度。更高的 effort 通常意味着更多的 token，所以为你的工作找到合适的默认设置，就是在质量和成本之间取得平衡。

Optiver、Deloitte 和 Factory 各自发现：新模型在较低的 effort 设置下，追平或超过了旧模型在较高 effort 下的表现。（我们已经详细写过如何[选择模型与 effort 设置](https://claude.com/resources/articles/claude-model-and-effort-level-in-claude-code)。）

### Optiver：同样的准确率，一半的推理预算

在多项评估之外，全球交易公司 Optiver 用它给交易实习生的考试测试新模型：88 道题，覆盖市场机制、衍生品定价和风险对冲。Optiver 让每个模型在每个 effort 等级（从低到超高）各完整考五次，不许使用工具。

| Effort | Claude Opus 5.5 | Claude Opus 5 |
| --- | --- | --- |
| 低 | 74.3% | 68.4% |
| 中 | 75.7% | 72.0% |
| 高 | 75.9% | 73.4% |
| 超高 | 76.8% | 75.0% |

结果来自 Optiver 2026 年 9 月对 Opus 系列模型的内部测试

对比两款 Opus 模型时，Optiver 发现：Opus 5.5 在中等 effort 下得到 75.7%，而 Opus 5 在超高 effort 下为 75.0%，且 Opus 5.5 少用了 53% 的输出 token。新模型以更低的 effort 设置、大约一半的推理预算，追平了旧模型的超高 effort 成绩。

在 Optiver 的智能体编码套件上（结果在运行之间的波动更大），Opus 5.5 在相同设置下同样以少胜多。两个模型都以高 effort 运行，Opus 5.5 以少 31% 的智能体轮次和少 21% 的输出 token，追平了 Opus 5 的评审质量。

### Deloitte：找到仍能达标的最低设置

Deloitte 在其咨询顾问常做的两类工作上测试 Opus 5.5。一是评审代码找 bug，二是分析一个业务问题并给出行动建议。对每类任务，Deloitte 都设定质量标准，并找到能稳定达标的最低 effort 设置。“我们看平均值，也看模型错在了哪里。漏掉一个 bug 或算错一次，都可能要紧。”Deloitte Consulting LLP 的 CIO Carl Bennett 说。

在代码评审中，Opus 5.5 在其最低 effort 设置下捕获了 72% 的已知 bug，相比之下 Opus 5 在高 effort 下为 56%。在业务分析上，Deloitte 问三个问题：

- 计算是否正确？
- 证据显示了什么、模型假设了什么，是否说得清楚？
- 分析是否支撑得住给出的建议？

在 Deloitte 测试的许多任务上，Opus 5.5 以低 effort 达到了这一标准。每出现一类新工作，Deloitte 都会重新跑一遍评估。

Deloitte 还统计人们花在审查和修正上的时间。“如果答案付的钱更少，却要重跑一遍或花更多时间修，这笔活儿反而可能更贵。”Bennett 说。

### Factory：收益是一个新的默认值

对面向企业构建 AI 编程智能体的 Factory 来说，effort 设置直接影响客户付多少钱、等多久。“我们默认采用在成本和结果之间取得最佳平衡的推理等级。”Factory 技术团队成员 Zimu Li 说。

虽然从历史上看这个默认一直是高 effort，但 Factory 发现在内部 eval 中，Opus 5.5 的 medium 追平了 Opus 5 的 high，同时少用 20% 到 25% 的输出 token——这使它成为第一个 Factory 愿意默认设为中等 effort 的 Anthropic 模型。

## 3. 不只给通过与不通过打分

选择合适的 effort 等级意味着在质量和成本之间找到平衡，所以打分必须超越简单的通过率。Box 和 Deloitte 度量的因素包括：模型耗时多久、工作成本几何、结果的可重复性如何，以及过程中哪里出了错。

### Box：重复运行揭示一致性

在模型评估中，智能内容管理平台 Box 用专家构建的测试用例（而非真实客户内容）给 AI 智能体产出的交付物打分。

专家为每个任务写一份带加权标准的量规，其中包括一些「陷阱」——惩罚模型言之凿凿地说出文档并不支持的内容。同一次运行中，Box 跟踪 token、成本、完成时间和工具调用。Box 还度量重复运行之间的一致性，因为客户往往会把同一个任务跑到每一份合同或发票上。

“一次运行告诉你模型能做什么，重复运行告诉你它将会做什么。”Box 的 AI 产品副总裁 Yashodha Bhavnani 说，“不一致的代价不只是那份糟糕的交付物，而是你连好的那份也不敢信了。”

在 Box 的评估中，Opus 5.5 达到同样的质量水平，只用了 Opus 5 三分之一的 token。

### Deloitte：把漏报和误报放在一起统计

评估代码评审时，Deloitte 构建带已知缺陷的案例，从而看到模型抓住了哪些 bug、漏掉了哪些，以及多频繁地标记并不存在的问题。

“如果只度量抓到的 bug，你会奖励一个把所有可能的疑点都提一遍的模型。如果只度量误报，一个几乎不说话的模型看起来很好，却漏掉重要缺陷。”Bennett 说。

Deloitte 发现，Opus 5.5 抓住了更多已知 bug，同时留给评审者梳理的噪声更少。

## 4. 检查 eval，而不只是模型

eval 和其他工具一样需要维护。读一读模型如何处理你最难的任务，就能看出 eval 是否仍在度量你当初想度量的东西，以及什么时候该抬高标准。

### Optiver：一个此前所有模型都没发现的坑

Optiver 的市场数据评估给模型几路数据源的成交消息，问哪些值得合并。这些消息带有纳秒级时间戳，分析时必须不损失精度。人类和模型都经常把这些时间戳转换成标准浮点类型，这一步的舍入会用一个并不存在的时序模式扭曲下游分析。

Opus 5.5 注意到自己的第一次计算产生了异常规律的模式。它检查了原始时间戳，发现了舍入问题，并以全精度重新运行比较。它拿到了 96.3% 的可得分数，而 Opus 5 为 93.2%，同时少用 39% 的输出 token，在 Optiver 测试的八个模型中排名第一。

“我们知道这是以往任何模型在任何一次 eval 中都没有发现的一个特定考点，所以看到一个模型发现它并正确处理，既有趣又令人兴奋。”Optiver 的资深 AI 工程师 Rohan Mirchandani 说。

这个坑是模型在其分析 eval 中最后一批始终如一失败的考点之一，该基准如今已接近饱和。Optiver 计划在同一领域构建一份更难的 eval。

### Rogo：让所有模型都能通过的题目退役

Rogo 的做法相同：为产品新增的每项能力添加足以证明它的任务，并让如今所有模型都能通过的题目退役。“把 eval 当产品对待，而不是一次性报告。”Wang 说。

## 一份下一次模型评估的清单

纵观这些团队，同样的最佳实践反复出现：

1. **从真实工作的输入和标准出发。**
2. **扫过每一个 effort 等级，设定默认值，并随每个新模型重新检视。**
3. **在任务通过率之外打分，包括延迟、成本和方差。**
4. **eval 接近饱和时，让旧任务退役，构建更难的新任务。**

“对任何构建 AI 的公司来说，eval 都应该是一种执念。”Rogo 的 Alex Wang 说。

要构建你的第一套 eval，请观看我们的按需课程[AI 智能体的 eval](https://claude.com/resources/webinars/evals-for-ai-agents-how-product-builders-get-the-most-out-of-every-new-model)。
