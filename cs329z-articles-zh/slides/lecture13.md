---
title: "评测基础与基准设计"
title_en: "Evaluation Fundamentals & Benchmark Design"
source: https://web.stanford.edu/class/cs329z/slides/lecture13.pdf
date: 2026-11-04
pages: 71
crawled: 2026-12-10
translated: 2026-12-23
---

# 评测基础与基准设计（Evaluation Fundamentals & Benchmark Design）

> PDF 讲义文本抽取：[lecture13.pdf](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf) · Stanford CS329Z

CS329Z: Engineering AI Agents
CS 329Z:Engineering AI Agents
评测基础与
基准设计
Diyi Yang, Michael Ryan, John Yang

CS329Z: Engineering AI Agents
路线图
评测基础与基准设计
● 什么是基准？[25 分钟]
● 为什么基准很重要 [5 分钟]
● 智能体基准 [25 分钟]
● 什么样的基准是好基准？[15 分钟]
● 什么样的分数才可信？[10 分钟]
tl;dr：本讲将介绍智能体基准设计的核心原则，通过几个例子展示
这些原则，并讨论什么样的基准才算是好基准。

CS329Z: Engineering AI Agents
什么是基准？

CS329Z: Engineering AI Agents
什么是基准？
回顾一下我们至今讨论过的所有内容：
1. 如何构建一个基于 LM 的智能体系统
● 框架与智能体设计
● 记忆与多智能体系统
2. 如何训练基于 LM 的智能体系统，使其具备更强的智能体能力
● 优化
● 面向智能体系统的数据
⚠
 这些进步究竟有没有起效，我们如何知道？

CS329Z: Engineering AI Agents
什么是基准？
让我们回顾一下评测语言模型的各种一般性方式。
从最基础的说起。回忆“面向构建者的 LLM”（LLMs for Builders）那一讲。
建模
 训练目标

CS329Z: Engineering AI Agents
什么是基准？
你当然可以一门心思训练，直到 loss 再也降不下去。但为什么要
止步于此？LM 真的能完成现实世界中的自然语言（NL）任务吗？
这类任务中有许多早已是语言学家的研究对象。随着早期 LM 的出现，
其中若干任务被改造成基准，用于评测 LM 的表现。

CS329Z: Engineering AI Agents
什么是基准？
对于这类任务，我们可以把评测一般化地表述为 response = LM(prompt)。

CS329Z: Engineering AI Agents
什么是基准？
对于这类任务，我们可以把评测一般化地表述为 response = LM(prompt)。

CS329Z: Engineering AI Agents
什么是基准？
对于这类任务，我们可以把评测一般化地表述为 response = LM(prompt)。
T5 [Raffel et al. 2019]

CS329Z: Engineering AI Agents
什么是基准？
汇集众多 NL 任务的大型任务合集应运而生，用于全面评测。
[Srivastava et. al 2023]
[Wang et. al 2019]
[Hendrycks et. al 2021]
[Rajpurkar et al. 2016]
[Wang et al. 2019]
[Liang et al. 2023]

CS329Z: Engineering AI Agents
什么是基准？
随着 LM 能力增强，后续的评测提出了更难的任务。
● LM 能否在人类常参加的考试中取得好成绩？（例如 SAT、AMC 12、AIME、
GRE、APhO、律师资格考试）⇒ 考试类基准
● LM 能否很好地回应开放式问题？或是在多轮交互中维持良好的
对话？⇒ 对话类基准
● LM 的行为是否安全？它们会拒绝恶意请求，或遵守用户设定的
约束吗？⇒ 安全类基准
● LM 能否通过与数字/真实环境的多轮交互来完成一项
任务？⇒ 智能体基准

CS329Z: Engineering AI Agents
下面我们快速回顾一批流行的非智能体（non-agentic）LM
基准。但在本课程中，我们总体上关注的是面向
LM 智能体的评测。

CS329Z: Engineering AI Agents
考试类基准

CS329Z: Engineering AI Agents
大规模多任务语言理解（MMLU）
[Hendrycks 2020] 多项选择题，覆盖 57 个领域的知识类问题。

CS329Z: Engineering AI Agents
MMLU-Pro
[Wang 2024] 选项从 4 个增加到 10 个，噪声题目最终被移除。

CS329Z: Engineering AI Agents
研究生水平的“防谷歌”问答（GPQA）
[Rein 2023] 由博士生出题的一套更难的考试。

CS329Z: Engineering AI Agents
Humanity’s Last Exam
[Phan 2025] 再往后还有更难的，同时包含选择题和简答题

CS329Z: Engineering AI Agents
对话类基准

CS329Z: Engineering AI Agents
AlpacaEval
[排行榜] 基于对话的评测以胜率或 Elo 作为主要指标

CS329Z: Engineering AI Agents
ChatbotArena
[Chiang 2024] 把 AlpacaEval 的设置扩展到真实线上提示（in-the-wild）。

CS329Z: Engineering AI Agents
安全类基准

CS329Z: Engineering AI Agents
HarmBench
[Mazeika 2024] 红队攻击能以多高的频率诱出有害响应？

CS329Z: Engineering AI Agents
AIR-Bench
[Zeng 2024] 遍布 314 个风险类别的 5694 条提示，LM 应当拒绝它们。

CS329Z: Engineering AI Agents
什么是基准？
小结
● 我们用基准来衡量是否改进了基于 LM 的系统的行为
和/或能力。
● 基准通常由一组提示（例如问题、指令、请求）加上一个用于
报告表现的指标组成。
● 除此之外，基准的形态五花八门！任务类型、期望的模型响应
以及评分方式各不相同。
● 本讲剩余部分加上下一讲将专门讨论 LM 智能体基准的相关
细节。

CS329Z: Engineering AI Agents
为什么基准很重要

CS329Z: Engineering AI Agents
为什么基准很重要？
基准这一概念并非自然语言处理或 AI 独有。
计算机视觉
推荐系统
机器人学
科学机器学习（ML for Science）

CS329Z: Engineering AI Agents
为什么基准很重要？
基准之所以是一种重要产物，原因有以下几点：
1. 度量：它们让从业者可以基于实证实验来迭代自己的模型、提示、
脚手架。
2. 方向：它们把一个领域团结在共同的问题周围，反映出该领域
集体决定攻关什么。
3. 交流：它们给研究者一种共同语言，让“在 X 上 +5”对所有人
含义一致，结果也能跨论文比较。

CS329Z: Engineering AI Agents
基准的阴暗面
古德哈特定律（Goodhart's Law）：“任何观测到的统计规律，一旦
被施加压力用于控制目的，都将趋于崩塌。”
当一个度量成为目标时，它就不再是好的度量。
“按长度给文章评分，
你得到的就是长文章，
而不一定是
好文章。”

CS329Z: Engineering AI Agents
智能体基准：
任务定义 + 评测协议

CS329Z: Engineering AI Agents
我们一般如何定义一个智能体基准？
智能体基准要求一个系统通过在环境中多步行动来完成一项任务，
然后对其完成的结果进行评分。
智能体基准
它们与考试、对话、安全等其他基准有何不同？
● 输入：不是一个提示，而是一个任务 + 可以在其中行动的环境
● 交互：不是一次响应，而是多轮的行动 ⇔ 观察
● 输出：不是文本，而是一条轨迹 + 发生改变的环境

CS329Z: Engineering AI Agents
智能体基准

CS329Z: Engineering AI Agents
智能体基准可以建模为两大组成部分：
1. 任务表述：定义你希望被解决的任务
2. 评测协议：规定 LM 智能体系统在该任务上应如何运行的
智能体相关参数。

CS329Z: Engineering AI Agents
智能体基准
基准可以被看作“任务表述 + 评测协议”

CS329Z: Engineering AI Agents
任务表述
问题陈述：你要求智能体做什么？期望智能体产出的
交付物是什么？

CS329Z: Engineering AI Agents
任务表述
环境：你的智能体要在哪里执行这项任务？智能体完成任务时
可以使用哪些初始资源？

CS329Z: Engineering AI Agents
任务表述
验证：智能体的输出如何评分？

CS329Z: Engineering AI Agents
评测协议
与基准本身无关的智能体相关参数。
● 每个任务允许多少次尝试 / rollout / 运行？
● rollout 如何终止？按最大轮数 / 挂钟时间 / 算力预算？
还是由智能体自行决定？
● LM 配置是什么（例如 reasoning effort、temperature）
● harness 是固定的还是自带的（bring-your-own）？允许使用哪些工具？
允许联网吗？
● 多次运行如何聚合？报告哪些维度（成本、轮数、token 数）？

CS329Z: Engineering AI Agents
案例研究：让我们把这个框架应用到横跨编码、网页和用户交互
领域的智能体基准上。

CS329Z: Engineering AI Agents
TextWorld
[Côté 2018] 一个按程序生成文字冒险游戏的沙箱；智能体阅读房间
描述并输入命令来完成任务。

CS329Z: Engineering AI Agents
ALFWorld
[Shridhar 2020] 家务任务（“把一个干净的马克杯放进咖啡机”）以
镜像 3D 模拟器的文字游戏形式呈现。

CS329Z: Engineering AI Agents
WebShop
[Yao 2022] 在模拟电商网站上购买符合用户指令的商品；按所购
商品与指令的匹配程度评分。

CS329Z: Engineering AI Agents
SWE-bench
[Jimenez 2023] 在热门 Python 仓库中解决真实的 GitHub issue；通过
运行仓库自带的单元测试来评分。

CS329Z: Engineering AI Agents
WebArena
[Zhou 2023] 在自托管的真实网站副本（购物、论坛、GitLab、地图）上
完成日常网页任务；按最终结果评分。

CS329Z: Engineering AI Agents
Tau-bench
[Yao 2024] 客服智能体在与 LLM 模拟的用户对话时遵守领域政策；
按最终的数据库状态评分。

CS329Z: Engineering AI Agents
Terminal-bench
[Merrill 2026] 取自真实工作流的 89 个困难任务，完全在终端中完成，
每个任务都有自己的 Docker 环境和测试。

CS329Z: Engineering AI Agents
OSWorld
[Xie 2024] 在完整操作系统中跨应用完成真实的桌面任务，基于
截图进行操作；通过检查最终系统状态评分。

CS329Z: Engineering AI Agents
CodeClash
[Yang 2025] 智能体在多轮锦标赛中持续改进各自的代码库，然后在
代码竞技场中正面交锋；给它们的是目标，而非指令。

CS329Z: Engineering AI Agents
BrowseComp
[Wei 2025] 寻找冷门事实——需要坚持不懈、有创造力的网页浏览才能
追踪到，但一旦找到就很容易验证。

CS329Z: Engineering AI Agents
VendingBench
[Backlund 2025] 在许多天里经营一家模拟自动售货机生意（库存、
定价、供应商）；按最终净资产计分。

CS329Z: Engineering AI Agents
AIRS-bench
[Lupidi 2026] 取材于最先进论文的 20 个 ML 研究任务；智能体在没有
基线代码的情况下从想法做到实验，并与人类 SOTA 对比评分。

CS329Z: Engineering AI Agents
什么样的基准才算“好”？

CS329Z: Engineering AI Agents
“好”基准
一个“好”基准包含多种品质。我们提出其中几项，但当然还有
其他值得考虑的性质！
● 有挑战性
● 自然
● 有区分度
● 易于运行
● 易于验证
● 可解释
● 持久耐用
(a) 这些性质之间
存在一种天然的
张力
(b) 基准是
“活的”软件。
这些性质会随
模型一起
演进。

CS329Z: Engineering AI Agents
“好”基准
一个“好”基准包含多种品质。我们提出其中几项，但当然还有
其他值得考虑的性质！
● 有挑战性
● 自然
● 有区分度
● 易于运行
● 易于验证
● 可解释
● 持久耐用
(a) 这些性质之间
存在一种天然的
张力
(b) 基准是
“活的”软件。
这些性质会随
模型一起
演进。
理解“好”的一个通用视角：基准是向他人传达你的模型能（或不能）
做什么的载体。
你要让自己的基准尽可能便于他人运行。

CS329Z: Engineering AI Agents
有挑战性
任务应当足够困难，才能暴露行为或能力上的差距。

CS329Z: Engineering AI Agents
自然
或者说，要真实。任务应反映人们的真实需求，而不是为难而难。

CS329Z: Engineering AI Agents
有区分度
能区分不同 LM 的基准才能呈现细粒度的差异

CS329Z: Engineering AI Agents
易于运行
让你的基准用尽可能少的命令（理想是 1 条）就能跑起来。避免
需要太多步骤才能复现的设置。
● 用 1 个脚本搞定所有设置
● 明确写出系统要求
● 让配置易于修改（通过
CLI 设置，而不是必须改代码）

CS329Z: Engineering AI Agents
易于验证
一个困难又自然的任务：“写一部非常好看的电视剧”。“易于验证”意味着
任务的验证应当 (a) 能顺利运行，且 (b) 是一个有用的指标。
LM-as-a-Judge　上线实测　启发式
让 LM 依照评分量规
给剧本打分。
正式发布它；度量评分、
观看量与留存。
使用代理指标：是否获奖、
影评人评分。
● 偏好长度和自有风格
● 可被钻空子
● 随提示、裁判不同而变化
● 受营销因素干扰
● 每次发布仅 1 个样本
● 每个数据点需数月
● 主观、评审团小
● 获奖者稀疏
● 结果滞后

CS329Z: Engineering AI Agents
可解释
易于理解模型在该任务上是如何行动的。轨迹可以被分析。

CS329Z: Engineering AI Agents
持久耐用
能抵御数据污染和投机取巧。分数相对于它试图度量的能力而言是有
意义的。要确保任务无法被奖励作弊（reward hacking）。

CS329Z: Engineering AI Agents
基准的生命周期
提出 ⇒ 改编 ⇒ 饱和 ⇒ 替换
● 考试：MMLU ⇒ MMLU-Pro ⇒ GPQA ⇒ HLE
● 数学：GSM8K ⇒ MATH ⇒ AIME ⇒ FrontierMath
● 对话：MT-Bench ⇒ AlpacaEval（长度控制版）⇒ Arena-Hard
● 编码：SWE-bench Verified ⇒ Multilingual ⇒ Pro ⇒ DeepSWE
● CUA / 网页：WebShop ⇒ WebArena ⇒ OSWorld ⇒ BrowseComp
● 终端：Terminal-Bench 1.0 ⇒ 2.1 ⇒ 4.0
● 工具使用 / 客服：ToolEmu ⇒ τ-bench ⇒ τ²-bench

CS329Z: Engineering AI Agents
“好”基准检查清单
❏ 有挑战性：模型还有提升空间吗？
❏ 自然：任务是否反映真实工作？
❏ 有区分度：它能区分你在意的那些系统吗？
❏ 易于运行：同学能在一个下午内跑起来吗？
❏ 易于验证：任务能被自动且正确地验证吗？
❏ 可解释：智能体失败时，你能看出原因吗？
❏ 持久耐用：它能抵御走捷径和数据污染吗？

CS329Z: Engineering AI Agents
什么样的分数才可信？

CS329Z: Engineering AI Agents
什么样的分数才可信？
好基准为有效的任务表述提供指导原则。
分数可信度则关乎遵守评测协议的最佳实践。

CS329Z: Engineering AI Agents
公平
遵守协议，确保排行榜上的数字彼此可比。
匹配基准的
● 脚手架 + 工具
● 轮数 / 时间 / 成本预算
● 模型设置
● 每个任务的尝试次数
● 网络与资源访问
如果有所偏离，请说明如何偏离、为何偏离！

CS329Z: Engineering AI Agents
可复现
把所有模型与系统细节写清楚，让他人能得到同样的数字。
匹配基准的
● 脚手架 + 工具
● 轮数 / 时间 / 成本预算
● 模型设置
● 每个任务的尝试次数
● 网络与资源访问
如果有所偏离，请说明如何偏离、为何偏离！

CS329Z: Engineering AI Agents
透明
报告的不仅是数字：运行次数、误差线、成本、设置
解读：表面上看 70% > 67%，但有了更多信息后：这 3% 的差距落在
误差线之内，而且更高的分数每个任务要多花 3 倍成本。

CS329Z: Engineering AI Agents
诚实
测试集只用来度量性能，绝不用来调优或针对它优化。
不要在测试集上调优　不要挑拣运行结果　发布你所报告的
系统
在 2015 年的 ImageNet
比赛中，一支队伍因向
测试集提交次数过多
而被取消了
资格。
实际运行了 10 次却只
报告 pass@1，等于挑选了
“最走运”的那次运行作为
结果。
为你开源的那个系统
报告数字。不要用
一个变体去优化
排行榜、却发布
另一个变体。

CS329Z: Engineering AI Agents
可信分数检查清单
❏ 公平：你用的是基准的 harness、预算和设置吗？如果不是，你
说明了自己如何偏离了吗？
❏ 可复现：模型快照、harness、数据集和镜像版本是否都固定并记录
下来了？
❏ 透明：你是否报告了运行次数、误差线、成本以及任何被排除的任务？
❏ 诚实：你是否避免了在测试集上调优或挑选最好的运行？被评测的
系统是否就是你将要发布的那个？

CS329Z: Engineering AI Agents
小结

CS329Z: Engineering AI Agents
小结
● 要改进基于 LM 的智能体系统，我们必须知道如何度量其行为和
表现。基准是完成这件事的主要载体。
● 基准在概念上可以分解为 3 个关键组成部分：问题陈述、环境和
指标。
● 评测协议定义了在基准上运行基于 LM 的智能体的超参数，确保所有
系统之间公平可比。
● 没有万能的单一评测。我们要宏观地评判一个模型的能力，依赖的是
对众多基准的跟踪。
