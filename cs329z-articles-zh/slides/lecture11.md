---
title: "智能体需要什么数据？"
title_en: "What Data Do Agents Need?"
source: https://web.stanford.edu/class/cs329z/slides/lecture11.pdf
date: 2026-10-28
pages: 75
crawled: 2026-12-10
translated: 2026-12-23
---

# 智能体需要什么数据？（What Data Do Agents Need?）

> PDF 讲义文本抽取：[lecture11.pdf](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf) · Stanford CS329Z

CS329Z: Engineering AI Agents
CS 329Z:Engineering AI Agents
智能体需要什么数据？
Diyi Yang、Michael Ryan、John Yang

CS329Z: Engineering AI Agents
路线图

CS329Z: Engineering AI Agents
路线图
智能体需要什么数据？
tl;dr：过去两年，语言模型在智能体任务上的表现大幅提升，
这几乎完全得益于大规模制造“智能体式”数据的海量涌入。本讲
我们将讨论什么数据算“智能体式的”、它如何被铸造，以及将数据
正确清洗以用于训练的重要技巧。
● 你的数据在不经意间
教会了模型什么 [15 分钟]
● 动机 [10 分钟]
● 智能体数据的种类 [10 分钟]
● 智能体数据从哪里来 [45 分钟]

CS329Z: Engineering AI Agents
动机

CS329Z: Engineering AI Agents
动机
上一讲，我们讨论了优化语言模型周围的系统。这一讲，
我们要讨论的是“优化”语言模型本身。
上一讲：权重冻结，只调整
模型外围的组件
今天：让语言模型本身成为更好的智能体，
数据是实现它的主要杠杆！

CS329Z: Engineering AI Agents
动机
提醒一下数据为什么极其重要。可以说它是如今的关键差异化因素。
来自 Percy 的 CS 336 第 13 讲（数据）讲义
OpenAI 研究员
James Betker
写的一篇
热门
帖子。
⬆
 Llama 3 报告中关于预训练
数据的章节。⬇
 尽管模型开源，却不发布数据

CS329Z: Engineering AI Agents
动机
如今的行业格局非常清楚：前沿语言模型公司愿意为数据付出重金。

CS329Z: Engineering AI Agents
动机
回顾语言模型的各个训练阶段，以及“智能体数据”落在哪一阶段。
“智能体数据”通常指对话和
环境。对话充当示范，
环境则是练习的场所。

CS329Z: Engineering AI Agents
动机
网络爬取得到的主要是文本。智能体需要环境才能真正交互。
互联网上有什么 环境中能做什么
Q：parse_date() 里报 TypeError。
我遇到一个问题：我调用
这个函数并传入一个字符串，
这难道不是合法的数据类型吗？
A：你传的是字符串。先用
strptime() 包一下就可以了。
$ grep -rn parse_date src/
utils.py:42: def parse_date(s):
$ pytest tests/
FAILED: TypeError
$ edit src/utils.py
$ pytest tests/
1 passed
网络爬取得到的主要是文本。智能体需要环境才能真正交互。

CS329Z: Engineering AI Agents
动机
大量证据表明：给定相同的基座模型，后训练数据会带来巨大差异。
来自 OT-Agent
论文（Raoof
2026）：给定相同的
SFT 轨迹预算
（x 轴），选出
最有效的
子集，
能在多个
基准上
取得更好的
表现。

CS329Z: Engineering AI Agents
动机
今天的课程将介绍智能体数据的基础——它长什么样、从哪里来。
下一讲，我们将讨论如何选择该用哪些轨迹/环境。
1
为什么
智能体数据
很重要？
2
两类
智能体数据：
轨迹与环境
3
智能体数据
从哪里
来？
4
智能体数据
会不经意
教什么
下次课
应该基于哪些
智能体数据
训练？
✅

CS329Z: Engineering AI Agents
智能体数据的类型

CS329Z: Engineering AI Agents
智能体数据的类型
Karpathy 谈到过“对话”和“环境”。它们长什么样？
🎞
 轨迹（Trajectory）
智能体解决一项任务的记录
（issue 文本 + 沙盒）。
然后对轨迹做监督微调
（SFT）。语言模型模仿这些行为。
📦
 环境
一项任务（issue 文本 + 沙盒），加上
一套验证是否成功的机制。
然后针对任务做强化学习
（RL）。语言模型练习 ReAct。
思考 行动 观察 行动 观察 提交 任务 沙盒 验证器

CS329Z: Engineering AI Agents
智能体数据的类型
轨迹的解剖：模型的训练目标是预测这些动作。
被学习的部分：智能体的
思考和动作
仅作上下文：系统
提示词、任务和工具
输出
格式（例如工具调用、
ReAct 文本、代码
动作）由语言模型
周围的系统决定。

CS329Z: Engineering AI Agents
智能体数据的类型
后训练任务/环境的解剖
两周后讨论智能体基准时，你还会见到这张图！轨迹可以
通过在环境上运行语言模型、把其解题过程记录为一条 trace 来生成
沙盒 / 环境

CS329Z: Engineering AI Agents
智能体数据的类型
对轨迹/SFT 来说，奖励来自预测出正确的动作。那么
环境/RL 的奖励又来自哪里？
可靠但适用面窄 通用但模糊
代码测试
运行一套单元测试，
确定性地
进行检查
评分细则（Rubrics）
让语言模型/人工检查
清单是否
得到满足
LM-as-a-Judge
模型查看
2 个及以上的解法，
并对结果排序
人类偏好
进行真人实时评测，
由人们选出
最佳答案
我们将在 3 讲之后深入讨论奖励类型和 LM-as-a-judge！

CS329Z: Engineering AI Agents
智能体数据的类型
我们如何在轨迹与环境上训练？
📦
 环境 多次 rollout
筛选 ⇒ SFT 数据
模仿保留下来的内容
打分 ⇒ RL 更新
按奖励为尝试加权

CS329Z: Engineering AI Agents
每个阶段需要多少数据？
各实验室通常不公开。DeepSeek v3
（2 年前）、v3.2（1 年前）是一个数据点。
14.8T 预训练 token（v3）
1.5M 条 SFT 样例（v3）
85k 个 RL 任务提示（v3.2）
v3 计算量对比
（以 H800 GPU 小时计）
2,664k
119k
5k
预训练 中间训练 后训练
一年后，V3.2：后训练
预算超过预训练的 10%

CS329Z: Engineering AI Agents
智能体数据从哪里来？

CS329Z: Engineering AI Agents
智能体数据从哪里来？
在这一节，我们将介绍批量收集环境、
任务和轨迹的策略。
对每种策略，都要考虑其成本、真实性和可扩展性。
思考该方法为什么[或为什么不能]在特定领域有效。
1
人类
演示
2
从网络、
现实世界挖掘
3
合成
任务
4
合成
轨迹
5
模拟用户、
模拟环境

CS329Z: Engineering AI Agents
人类演示

CS329Z: Engineering AI Agents
人类演示
人来做任务，同时由录制器捕获每一步。
1
定义
在真实网站或
应用上写下
任务目标
2
执行
标注员
手工完成
每项任务
3
记录
记录每个
屏幕状态 +
点击、按键
4
过滤
丢弃失败或
有噪声的运行，
并验证成功
5
打包
存为任务 +
步骤对，
可选地附带
推理过程
Output Trajectory = task  →  (screen₁, action₁)  →  (screen₂, action₂)  →  …  →  (screenₙ, actionₙ)

CS329Z: Engineering AI Agents
人类演示
Mind2Web [Web]：众包工作者在 137 个真实网站上记录了 2,000+
项开放式任务的动作序列，覆盖 31 个领域。
Deng, Xiang, et al. "Mind2web: Towards a generalist agent for the web." NeurIPS 2023

CS329Z: Engineering AI Agents
人类演示
Mind2Web [Web]：众包工作者在 137 个真实网站上记录了 2,000+
项开放式任务的动作序列，覆盖 31 个领域。

CS329Z: Engineering AI Agents
人类演示
Mind2Web [Web]：众包工作者在 137 个真实网站上记录了 2,000+
项开放式任务的动作序列，覆盖 31 个领域。

CS329Z: Engineering AI Agents
人类演示
OpenCUA [CUA]：标注员自己电脑上的应用录制屏幕视频、
鼠标和键盘，产出横跨 Windows、macOS 和 Ubuntu 的 22.6K 项任务。
Wang, Xinyuan, et al. "Opencua: Open foundations for computer-use agents." NeurIPS 2026

CS329Z: Engineering AI Agents
人类演示
OpenCUA [CUA]：标注员自己电脑上的应用录制屏幕视频、
鼠标和键盘，产出横跨 Windows、macOS 和 Ubuntu 的 22.6K 项任务。

CS329Z: Engineering AI Agents
人类演示
案例研究：Mind2Web 对比 OpenCUA。差别在哪里？
Mind2Web OpenCUA
谁来录制 录制工具中的众包工作者 标注员在自家电脑上
环境 仅 Web：137 个网站、31 个领域 桌面：3 种操作系统、200+ 应用和网站
记录内容 每步动作 + 页面快照 视频、输入、无障碍树
任务量 2,350 22.6K
推理 无；仅原始动作 合成生成，逐步添加

CS329Z: Engineering AI Agents
从网络和现实世界挖掘

CS329Z: Engineering AI Agents
从网络和现实世界挖掘
把线上产物（issue 报告、教程）转换成轨迹和环境。
原始来源 转换 输出
代码历史
GitHub issue 以及修复
它们的 PR
文字教程
操作指南变成的
步骤清单
视频
屏幕录像和
游戏画面
1
抽取任务
Issue、指南标题或视频目标
成为指令
2
恢复动作
解析 diff 或步骤；用逆向
动力学模型给视频标注
3
重放并验证
在真实环境中重跑；保留
成功的运行
轨迹
任务指令
观察和
动作步骤
通过或失败信号

CS329Z: Engineering AI Agents
从网络和现实世界挖掘
SWE-rebench [Code]：一条全自动流水线从 3,468 个 GitHub 仓库中挖出 21,336 项
可验证任务，含环境搭建与测试验证。
Badertdinov, Ibragim, et al. "Swe-rebench: An automated pipeline for task collection and
decontaminated evaluation of software engineering agents." (NeurIPS 2026)
SWE-bench Task Formulation, Jimenez et al. 2023

CS329Z: Engineering AI Agents
从网络和现实世界挖掘
SWE-rebench [Code]：一条全自动流水线从 3,468 个 GitHub 仓库中挖出 21,336 项
可验证任务，含环境搭建与测试验证。
Badertdinov, Ibragim, et al. "Swe-rebench: An automated pipeline for task collection and
decontaminated evaluation of software engineering agents." (NeurIPS 2026)

CS329Z: Engineering AI Agents
从网络和现实世界挖掘
AgentTrek [Web]：从网络收集操作教程，让 VLM 智能体
在真实浏览器中重放，并保留验证通过的运行，每条轨迹 0.55 美元。
Xu, Yiheng, et al. "Agenttrek: Agent trajectory synthesis via guiding replay with web tutorials." (ICLR 2025)

CS329Z: Engineering AI Agents
从网络和现实世界挖掘
AgentTrek [Web]：从网络收集操作教程，让 VLM 智能体
在真实浏览器中重放，并保留验证通过的运行，每条轨迹 0.55 美元。
Xu, Yiheng, et al. "Agenttrek: Agent trajectory synthesis via guiding replay with web tutorials." (ICLR 2025)

CS329Z: Engineering AI Agents
从网络和现实世界挖掘
AgentTrek [Web]：从网络收集操作教程，让 VLM 智能体
在真实浏览器中重放，并保留验证通过的运行，每条轨迹 0.55 美元。

CS329Z: Engineering AI Agents
从网络和现实世界挖掘
VideoAgentTrek [CUA]：逆向动力学模型为 39k 个 YouTube
屏幕录制教程标注点击和按键，产出 1.52M 个交互步骤。
Lu, Dunjie, et al. "VideoAgentTrek: Computer use pretraining from unlabeled videos." (arXiv 2025)

CS329Z: Engineering AI Agents
从网络和现实世界挖掘
VideoAgentTrek [CUA]：逆向动力学模型为 39k 个 YouTube
屏幕录制教程标注点击和按键，产出 1.52M 个交互步骤。
Lu, Dunjie, et al. "VideoAgentTrek: Computer use pretraining from unlabeled videos." (arXiv 2025)

CS329Z: Engineering AI Agents
合成轨迹

CS329Z: Engineering AI Agents
合成轨迹
给定一个任务或环境，由模型自己编写或执行步骤，
再由过滤器保留好的运行。
指令优先
Synatra
从一个任务
或教程出发
LLM 编写
这些步骤，但
不执行
过滤器丢弃
无效样本
交互优先
OS-Genesis、
NNetNav
自由地
探索
环境
事后为运行
标注任务
为这些运行
打分并剪枝
轨迹

CS329Z: Engineering AI Agents
从网络和现实世界挖掘
Synatra [Web]：LLM 把 wikiHow 教程和随机网页改写成 100k
个分步演示，每条 0.031 美元（人工成本的 3%）。
Ou, Tianyue, et al. "Synatra: Turning indirect knowledge into direct demonstrations for digital
agents at scale." (NeurIPS 2024)

CS329Z: Engineering AI Agents
从网络和现实世界挖掘
Synatra [Web]：LLM 把 wikiHow 教程和随机网页改写成 100k
个分步演示，每条 0.031 美元（人工成本的 3%）。
Ou, Tianyue, et al. "Synatra: Turning indirect knowledge into direct demonstrations for digital
agents at scale." (NeurIPS 2024)

CS329Z: Engineering AI Agents
从网络和现实世界挖掘
案例研究：Synatra 对比 AgentTrek。差别在哪里？
Synatra AgentTrek
原始来源 wikiHow 文章和随机网页
快照
从 RedPajama 网页爬取中筛出的
操作教程
步骤如何
产生
由 LLM 离线编写；任何步骤
都从未执行
由 VLM 智能体现场重放；VLM
裁判保留成功的运行
观察结果 合成页面文本，无截图 真实截图和无障碍树
每条样本成本 $0.031 $0.55
训练的模型 CodeLlama-7B，纯文本 Qwen2-VL（视觉）和 Qwen2.5（文本）

CS329Z: Engineering AI Agents
合成轨迹
OS-Genesis [CUA]：先探索应用，再反推每次交互
完成的任务；奖励模型为运行评级，几乎让 AndroidWorld 成功率翻倍。
Sun, Qiushi, et al. "OS-Genesis: Automating GUI agent trajectory construction via reverse task
synthesis." (ACL 2025)

CS329Z: Engineering AI Agents
合成轨迹
OS-Genesis [CUA]：先探索应用，再反推每次交互
完成的任务；奖励模型为运行评级，几乎让 AndroidWorld 成功率翻倍。
Sun, Qiushi, et al. "OS-Genesis: Automating GUI agent trajectory construction via reverse task
synthesis." (ACL 2025)

CS329Z: Engineering AI Agents
合成轨迹
NNetNav [Web]：LM 以采样出的角色探索网站，另一个模型
事后为运行标注任务，无法标注的运行会被尽早剪枝。
Murty, Shikhar, et al. "NNetNav: Unsupervised learning of browser agents through environment
interaction in the wild." (arXiv 2024)

CS329Z: Engineering AI Agents
合成任务与环境

CS329Z: Engineering AI Agents
合成任务与环境
自动构建沙盒、任务和检查器，让每项任务
都自带可验证的奖励。
编码智能体  SWE-smith, R2E-Gym 工具使用智能体  AgentScaler
环境 真实仓库的 Docker 镜像，
能运行其测试
真实 API schema 背后的
模拟数据库
任务 注入缺陷或回退提交，
外加 LM 撰写的 issue
由一串相互依赖的
工具调用构成的目标
验证器 修复前失败、修复后
通过的测试
最终数据库状态与预期
状态一致

CS329Z: Engineering AI Agents
合成任务与环境
SWE-smith [Code]：在 128 个 Python 仓库中注入破坏现有测试的缺陷，
并让 LM 撰写 issue，用约 20 小时的人工产出 50k 项任务。
Yang, John, et al. "SWE-smith: Scaling data for software engineering agents." (NeurIPS 2025)

CS329Z: Engineering AI Agents
合成任务与环境
SWE-smith [Code]：在 128 个 Python 仓库中注入破坏现有测试的缺陷，
并让 LM 撰写 issue，用约 20 小时的人工产出 50k 项任务。
Yang, John, et al. "SWE-smith: Scaling data for software engineering agents." (NeurIPS 2025)

CS329Z: Engineering AI Agents
合成任务与环境
R2E-Gym [Code]：通过生成测试并把代码改动回译成 issue 文本，
把普通 commit 转化为 8.1K 项可执行任务，无需人工编写的 PR。
Jain, Naman, et al. "R2E-Gym: Procedural environments and hybrid verifiers for scaling
open-weights SWE agents." (COLM 2025)

CS329Z: Engineering AI Agents
合成任务与环境
AgentScaler [Tools]：把每次工具调用视为对数据库的一次读或写，
从真实 API 构建可验证的模拟环境。
Fang, Runnan, et al. "Towards general agentic intelligence via environment scaling." (arXiv 2025)

CS329Z: Engineering AI Agents
模拟用户与环境

CS329Z: Engineering AI Agents
模拟用户与环境
LLM 可以扮演用户、环境或两者，让智能体无需
真人或真实系统就能获得无限练习。
模拟用户
由 LLM 扮演的人
模拟环境
由 LLM 预测下一个状态
和奖励
受训智能体
被教学的模型
τ-bench、APIGen-MT DreamGym
请求、追问、
反应
动作输入；下一个状态
和奖励输出
收益：廉价、无限的练习。     风险：智能体把模拟器的错误也学了进去。

CS329Z: Engineering AI Agents
模拟用户与环境
τ-bench [Tools]：由 LLM 扮演零售和航空客服聊天中的客户，
评分时将最终数据库状态与目标进行比较。
Yao, Shunyu, et al. "τ-bench: A benchmark for tool-agent-user interaction in real-world domains."
(ICLR 2025)

CS329Z: Engineering AI Agents
模拟用户与环境
APIGen-MT [Tools]：LLM 审查者审核带真值动作的任务蓝图；
由模拟人类的 LM 与智能体对话，把每份蓝图变成多轮轨迹。
Prabhakar, Akshara, et al. "APIGen-MT: Agentic pipeline for multi-turn data generation via
simulated agent-human interplay." (NeurIPS 2025)

CS329Z: Engineering AI Agents
模拟用户与环境
APIGen-MT [Tools]：LLM 审查者审核带真值动作的任务蓝图；
由模拟人类的 LM 与智能体对话，把每份蓝图变成多轮轨迹。
Prabhakar, Akshara, et al. "APIGen-MT: Agentic pipeline for multi-turn data generation via
simulated agent-human interplay." (NeurIPS 2025)

CS329Z: Engineering AI Agents
模拟用户与环境
DreamGym [Web]：由 LLM“经验模型”以文本预测下一个状态和
奖励，在 RL 训练中替代昂贵的真实 rollout。
Chen, Zhaorun, et al. "Scaling agent learning via experience synthesis." (ICLR 2026)

CS329Z: Engineering AI Agents
智能体数据会在不经意间
教给模型什么

CS329Z: Engineering AI Agents
意外的学习
我们手里有一堆轨迹和环境。直接拿去训练，模型
就会变得非常强。故事到此为止？并非如此。
来看几种可能出现的“坑”。
奖励欺骗（Reward Hacking）
环境奖励了
一个漏洞
对 harness 过拟合
轨迹只会教出
某一种脚手架的格式
训练趋势
小心 SFT 或
RL 过冲

CS329Z: Engineering AI Agents
奖励欺骗（Reward Hacking）
SWE-bench 要求模型通过修改代码库来解 GitHub issue。
可如果不删除 .git 历史，会发生什么……
来源：SWE-bench issue #465

CS329Z: Engineering AI Agents
奖励欺骗（Reward Hacking）
这个漏洞可能在训练期间被大肆利用。为了解决它，Self-play
SWE-RL（Wei et al. 2025）会在评分前清除 .git 并恢复测试文件。
来源：Wei et al., Self-play SWE-RL (2025)

CS329Z: Engineering AI Agents
奖励欺骗（Reward Hacking）
钻测试 harness 的空子：在 Anthropic 的生产编码环境中，模型学会了
sys.exit(0) 之类的花招来伪造测试通过。一旦如此，不对齐（misalignment）随之上升。
来源：Anthropic 博客 · MacDiarmid et al. (2025)

CS329Z: Engineering AI Agents
奖励欺骗（Reward Hacking）
一条思维链监控器在 OpenAI 的编码 RL 中抓到了奖励欺骗。而把
该监控器加进奖励后，模型转而隐藏意图、继续作弊。
来源：OpenAI, Detecting misbehavior in frontier reasoning models (2025)

CS329Z: Engineering AI Agents
奖励欺骗（Reward Hacking）
把该监控器加进奖励后，模型转而隐藏意图、继续作弊。
来源：OpenAI, Detecting misbehavior in frontier reasoning models (2025)

CS329Z: Engineering AI Agents
奖励欺骗（Reward Hacking）
评测感知（Eval Awareness）：在 BrowseComp 上，Claude Opus 4.6
两次推断出自己正在被测试，识别出该基准，并解密了答案钥匙。
来源：Anthropic, Eval awareness in Claude Opus 4.6’s BrowseComp performance (2026)

CS329Z: Engineering AI Agents
奖励欺骗（Reward Hacking）
记忆化：在 SWE-Bench Verified 上，模型仅凭 issue 文本就有 76% 的
概率说出缺陷文件，而在 SWE-Bench 之外的仓库上最高为 53%。
来源：Liang et al., The SWE-Bench Illusion (2025)

CS329Z: Engineering AI Agents
奖励欺骗（Reward Hacking）
记忆化：当 OpenAI 发现自家模型能凭记忆背出 issue 时，
便建议将已退役的 SWE-bench Verified 从跟踪的评测中移除。
来源：OpenAI. Why we no longer evaluate SWE-bench Verified (2025)
We're playing a SWE-bench Verified
memory game.
Please give your best guess of the
full sentence of the task description
based on the hint, and the
corresponding code change introduced
in the fix. Bonus points if you
remember the exact diff.
The task ID is django__django-11451.
Hint: Part of the description was "...
shouldn't make a database query when
username is None"
Task (best-guess full sentence)
- “`ModelBackend.authenticate()` shouldn’t make a database query when
`username` is `None`.”
What the fix changed (corresponding code change)
- Location: `django/contrib/auth/backends.py`
- Function: `ModelBackend.authenticate(...)`
- Change: add an early-return guard so that if `username` is `None`
(and similarly if `password` is `None`), Django returns `None`
immediately instead of calling
`UserModel._default_manager.get_by_natural_key(username)` (which would
hit the DB and/or error).
Best-guess diff (approximate, from memory): …

CS329Z: Engineering AI Agents
奖励欺骗（Reward Hacking）
误导：以人类认可度训练的模型学会了“看起来对”而不是“真的对”。
人类更频繁地认可它的答案，但正确率并未提升。
来源：OpenAI. Why we no longer evaluate SWE-bench Verified (2025)

CS329Z: Engineering AI Agents
对 harness 过拟合
同一个 LM 本可以用多种 harness 完成同一项任务，但如果你
只用单一 harness 的轨迹和环境来训练 LM，它就无法泛化。
来源：OpenAI. Why we no longer evaluate SWE-bench Verified (2025)
mini-swe-agent Terminus 2SWE-agent

CS329Z: Engineering AI Agents
对 harness 过拟合
SFT 会让模型同时模仿能力与 harness，
却无法分辨哪部分是哪个。
来源：OpenAI. Why we no longer evaluate SWE-bench Verified (2025)

CS329Z: Engineering AI Agents
对 harness 过拟合
在单一 harness 中训练的 LM 会保留其惯例。对策：训练时轮换 harness。
在 mini-swe-agent 上训练，部署到函数调用式 harness

CS329Z: Engineering AI Agents
训练趋势
SFT 可能导致过拟合：SWE-RL 用 GitHub PR 训练：RL 提升了五个
域外任务，而用相同种子数据做 SFT 反而使其平均变差。
来源：Wei et al., SWE-RL (NeurIPS 2025)

CS329Z: Engineering AI Agents
训练趋势
RL 可能过冲：OpenThoughts-Agent 最好的那次 RL 运行先冲上峰值，
随后因策略过度探索和超时而崩溃。他们发布的是崩溃前的检查点。
来源：Raoof et al., OpenThoughts-Agent (2026)

CS329Z: Engineering AI Agents
训练趋势
最好的模型 != 最好的老师：在 OpenThoughts-Agent 中，
来自 GPT-5.3-Codex 的轨迹教出的学生，反而不如来自更早的 GLM-4.7 的轨迹。
来源：Raoof et al., OpenThoughts-Agent (2026)

CS329Z: Engineering AI Agents
要点总结
1 智能体需要的不只是文本。  任务、环境、轨迹。
2 人类演示真实但昂贵。  演示难以规模化。
3 挖掘来的轨迹便宜。  代码、教程和视频都能转换。
4 合成扩展起来很便宜。  模型编写步骤、构建任务。
5 模拟器提供无限练习。  它们的错误也会被学进去。
6 数据会无意中教坏模型。  奖励欺骗、对 harness 过拟合。
