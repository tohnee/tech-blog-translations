---
title: "与学术社区合作，共建科学理解"
title_en: "Working with academic communities to build scientific understanding"
date: 2026-10-26
source: https://openai.com/index/building-scientific-understanding-with-academic-communities/
crawled: 2026-12-22
translated: 2026-12-23
---

# 与学术社区合作，共建科学理解

> 原文：[Working with academic communities to build scientific understanding](https://openai.com/index/building-scientific-understanding-with-academic-communities/) · OpenAI 博客

我们宣布数学、计算机科学和物理学领域的三项新发现，分别关乎调和分析、复杂性理论和量子场论。

我们的发布流程仍在根据相关学术社区的反馈不断演进。在我们看来，这些文稿最好被理解为一种原始研究数据。为了把这些原始研究数据转化为科学理解，我们在本次发布中尝试一种新方法。我们联系了外部专家，请他们担任牵头人（shepherd），组织小组来理解这些新结果。他们建议了三种不同的发布策略：

- 数学结果：公开发布 AI 产出，让研究者自由组织各自的力量来解释这一结果。
- 计算机科学结果：组建外部合作小组来解释这一结果，同时公开 AI 产出，供任何人检验和在其基础上继续构建。
- 物理结果：组建外部合作小组，材料发布事宜交由他们决定。

我们尚不清楚这三种方式哪一种最有用，也欢迎关于哪些有效、哪些可以改进的反馈。

外部合作将遵循四项原则：

1. **透明（Transparency）。**我们对合作的存在保持透明。参与者不会被要求签署保密协议，可以自由讨论这项工作、分享中间成果并发表自己的结论。
2. **不谋求学术功劳（No Academic Credit）。**对于由我们内部模型做出的发现，我们不谋求学术功劳。邀请一位研究者帮助牵头一项合作，也不意味着他们或他们的工作组做出了原始发现。
3. **获得认可（Recognition）。**这个小组应当因其发展的理解、撰写的文稿和其他创建的材料而获得认可。小组还将帮助确保这项工作恰当地致谢其所依赖的研究者、技术与思想。
4. **独立性（Independence）。**参与自愿且无报酬。工作组成员以独立身份参与，其结论由他们自己作出。他们不代表 OpenAI 发言，OpenAI 也不代表他们发言。

我们会把这些结果相关的材料和工件移交给各合作小组。计算机科学合作小组已决定立即公开自然语言证明与 Lean 形式化，我们正把它们直接发布到我们的 GitHub 仓库。物理合作小组则决定暂不发布 AI 产出的工件，转而自行撰写阐述。

所有这些方式都各有取舍。一方面，这些合作让专家得以推动对结果的拆解，并将其放进更广泛的学术共同体中加以诠释。另一方面，选定最初的牵头人必然会影响谁先参与进来，并造成信息不对称。我们欢迎关于如何扩大参与、让这一过程更有用的反馈。

## 局部平滑与 Kakeya 猜想

数学方面的结果关乎调和分析。1991 年，Sogge 提出了局部平滑猜想（local smoothing conjecture），它研究波在聚焦时的行为。具体而言，该猜想断言：最极端的聚焦必然是短暂的。在一个典型的随机时刻，聚焦的程度总是远小于最坏情形时刻可能出现的程度。这是数学中一个为人熟知的模式：最坏情形下可能发生的事情，比平均之后观测到的更为极端。由于这一猜想所指的现象极为根本，它在整个数学分析中都有广泛影响。例如，它蕴含 Kakeya 猜想（挂谷猜想）和 Stein 限制猜想。

2019 年，[Guth、Wang 和 Zhang](https://annals.math.princeton.edu/2020/192-2/p06) 在两个空间维度上证明了局部平滑猜想。2025 年，[Wang 和 Zahl](https://www.ias.edu/news/once-century-proof-settles-maths-kakeya-conjecture) 在三个维度上证明了 Kakeya 猜想。我们的模型给出了局部平滑猜想在所有维度上的证明，因此也解决了所有维度下的 Kakeya 猜想和 Stein 限制猜想。新证明基于一个新颖的辅助偏微分方程。

我们于 2026 年 10 月 18 日获得 AI 产出，次日在 Lean 中完成形式化，随后我们联系了一位专家，商讨围绕这一结果组建合作。按照他们的建议，我们决定公开发布 AI 产出，对这一结果采用与我们 2026 年 10 月 6 日[发布](https://openai.com/index/sharing-ai-progress-in-mathematics/)相同的策略。我们已在公开的 GitHub 仓库中发布了由我们模型生成的 [AI 自然语言产出文稿](https://github.com/openai/math/blob/main/preprints/Local-smoothing-for-the-Euclidean-wave-equation-October-25-2026/paper.pdf)和 [Lean 证明](https://github.com/openai/math/blob/main/lean/docs/079.md)。

## 指数时间假设是错误的

计算机科学合作小组将理解并解释一个关于指数时间假设（Exponential Time Hypothesis，ETH）的结果——一个关于布尔公式可满足性计算复杂性的长期猜想，而该问题与 P 与 NP 问题深度相关。ETH 长期以来被广泛相信为真，并被数百篇论文用来推导条件性计算难解结果，横跨图论、计算生物学、数据库、计算几何等众多领域。令人意外的是，我们的系统最近证明 ETH 是错误的，该结果随后在 Lean 中得到验证。对 ETH 的否定重新打开了「这些任务还能快多少」的问题，并可能为寻找更好的算法指引方向。找到这样的算法、把理论进展转化为实际改进，还需要大量进一步研究。

这项工作将由 Russell Impagliazzo（加州大学圣地亚哥分校）、Ramamohan Paturi（加州大学圣地亚哥分校）和 Ryan Williams（MIT）领导的小组负责验证与引导。三人都是算法设计与复杂性理论方面的专家。

- Impagliazzo 和 Paturi 连同 Francis Zane 是指数时间假设的最初提出者，并在过去 30 年里发表了[一系列](https://doi.org/10.1006/jcss.2001.1774)[有影响力的](https://doi.org/10.1006/jcss.2000.1727)[论文](https://link.springer.com/chapter/10.1007/978-3-642-11269-0_6)，持续深耕这一[主题](https://ieeexplore.ieee.org/document/1663742)。
- Williams 曾反驳过 ETH 的[更强](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CCC.2016.2)[版本](https://www.jair.org/index.php/jair/article/view/11859)，用 ETH 推导[难解性](https://epubs.siam.org/doi/10.1137/1.9781611973075.86)[结果](https://www.sciencedirect.com/science/article/pii/S0304397505005438?via%3Dihub)，并建立了[算法](https://epubs.siam.org/doi/10.1137/10080703X)与[下界](https://dl.acm.org/doi/abs/10.1145/2559903)之间的联系。

我们已同意小组的两项请求：公开这些结果的全部原始数据，以便社区独立验证；以及 OpenAI 承诺资助一场会议，以理解这项工作对整个领域的影响。小组邀请社区协助组织对 ETH 结论的公开检验，并讨论 AI 生成的突破在验证、获取、功劳归属和研究未来等方面引出的更广泛问题。

我们的 AI 于 2026 年 10 月 16 日找到 ETH 的自然语言反驳证明，随后我们在 2026 年 10 月 17 日于 Lean 中完成该结果的形式化，这促使我们建立了本文所述的合作。为此，我们已在公开 GitHub 仓库中发布了由我们模型生成的 [AI 自然语言产出文稿](https://github.com/openai/math/blob/main/preprints/The-Exponential-Time-Hypothesis-is-False-October-25-2026/paper.pdf)和 [Lean 证明](https://github.com/openai/math/blob/main/lean/docs/378.md)。

计算复杂性领域有许多悬而未决的问题与猜想，其证明或否定至今仍超出科学家们最出色的努力。我们希望人与 AI 携手能为这一领域带来新的理解，并照亮高效计算的内在能力与极限。

## 量子色动力学的存在性与标准模型的完备化

物理合作小组将理解并解释一个结果：它为四维情形下某些包含规范场与费米子的相互作用量子场论给出了数学上严格的存在性证明，其中包括量子色动力学（QCD）以及粒子物理标准模型的一个统一完备化。我们的工作建立在构造量子场论中 [Balaban 的方法](https://www.worldscientific.com/doi/abs/10.1142/S0129055X13300100)之上。作为子问题，这项工作还包含纯杨–米尔斯理论存在性的证明，而后者正是克雷数学研究所千禧年大奖难题[「量子杨–米尔斯理论」](https://www.claymath.org/wp-content/uploads/2022/06/yangmills.pdf)的一部分。

标准模型描述了基本亚原子粒子之间四种基本力中三种（引力除外）的相互作用。存在性证明适用于包含标准模型规范场与费米子的最简单大统一理论（因为标准模型本身无法外推到任意短的距离）。QCD 描述夸克和胶子等粒子通过强力的相互作用。纯杨–米尔斯理论只描述力的载体——胶子——的自相互作用，而不涉及夸克等物质。

David Gross 将领导一个包括 Michael Douglas、Arthur Jaffe、Igor Klebanov 和 Nikita Nekrasov 在内的小组，牵头引导这项工作。

- Gross 在 1973 年关于杨–米尔斯理论渐近自由的工作，帮助确立了 QCD 作为强力理论的地位，并为他赢得了 [2004 年诺贝尔物理学奖](https://www.nobelprize.org/prizes/physics/2004/gross/facts/)的一份。渐近自由也是这些理论作为数学严格对象得以存在的关键机制。
- Jaffe 与 Witten 共同表述了[「量子杨–米尔斯理论」千禧年大奖难题](https://www.claymath.org/wp-content/uploads/2022/06/yangmills.pdf)，还构想了千禧年大奖难题这一创意，并联合创办了克雷数学研究所。
- Douglas 在过去 20 年里一直是这个问题的守护者：2004 年[报告过其现状](https://www.claymath.org/library/annual_report/douglas_quantum_yang_mills.pdf)，又在今年年初[全面更新了进展](https://www.nature.com/articles/s42254-025-00909-2)。
- Klebanov 是将规范–弦对偶应用于禁闭（QCD 的一个重要性质）的先驱之一，现任 [Simons 禁闭与 QCD 弦合作项目](https://simonsconfinementcollaboration.org/)负责人，
- Nekrasov 在杨–米尔斯理论推广的精确方法方面做出了开创性工作，并于 2023 年获得 Dannie Heineman 数学物理奖。

小组要求，凡就这项工作与小组任何成员的一切联络，均请发往以下邮箱：YANGMILLS4D@gmail.com。

我们的模型于 2026 年 9 月 9 日产出了杨–米尔斯存在性的自然语言证明，随后又于 2026 年 9 月 18 日产出了 QCD 的证明。鉴于这项工作的长度与复杂性，我们推迟发布，直到 Lean 形式化完成。我们于 2026 年 10 月 16 日完成杨–米尔斯存在性的形式化，这也促使我们建立了本文所述的合作。

我们希望这些结果标志着一个转变的开端：量子场论——现代理论物理中最重要的框架——成为一个数学上严格的领域。我们很高兴为朝着这一目标、由学界主导的进展提供资源。

## 支持科学家

我们致力于支持理解这些成果并在其之上继续构建的更广泛工作。这些合作与我们最近宣布的 [500 万美元捐助](https://www.simonsfoundation.org/news/simons-foundation-launches-15m-effort-to-help-mathematicians-navigate-ai-era/)相辅相成，用于支持 Simons 基金会的一项新计划。该笔资金由 Simons 基金会管理和颁发，将支持工作坊、会议和专项计划，帮助研究者理解并在 AI 产出的结果之上继续构建。我们承诺确保研究者获得资金，以独立检验、解释并在上述结果之上继续构建。

我们继续欢迎关于披露结果、与科学家协作以加速发现的最佳方式的反馈。
