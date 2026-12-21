---
title: "导论——什么是智能体系统？"
title_en: "Introduction — What Are Agentic Systems?"
source: https://web.stanford.edu/class/cs329z/slides/lecture01.pdf
date: 2026-09-23
pages: 71
crawled: 2026-12-10
translated: 2026-12-21
---

# 导论——什么是智能体系统？（Introduction — What Are Agentic Systems?）

> PDF 讲义文本抽取：[lecture01.pdf](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf) · Stanford CS329Z

CS 329Z：Engineering AI Agents
智能体系统（agentic systems）导论
Diyi Yang、Michael Ryan、John Yang

欢迎来到 CS329Z：Engineering AI Agents
2

欢迎来到 CS329Z：Engineering AI Agents
● 联系方式：
○ 在 Ed 上发帖
○ 其他问题请发送邮件至 cs329z-staff@lists.stanford.edu
● 课程网站：http://web.stanford.edu/class/cs329z
● Ed 讨论区：https://edstem.org/us/courses/106723/discussion
3

本讲概览
● 课程事务（10 分钟）
● 智能体简史（15 分钟）
● 智能体架构（20 分钟）
● 复合 AI 系统（compound AI systems）：RAG、工具使用、MCP（10 分钟）
● 关键挑战：训练、评测、安全性（15 分钟）

为什么开设 CS329Z：Engineering AI Agents
在 LLM 智能体时代兼顾建模与系统两种视角
● LLM 研究者知道模型是如何训练、提示、对齐和
评测的
● 系统研究者知道如何构建可靠的软件：工具、API、
环境、基础设施……
预期：
● 课堂讲授基础知识 + 动手构建/评测智能体
5

CS329Z 快速一览：基础部分
● 面向构建者的 LLM
● 检索增强生成
● 工具使用与函数调用
● 智能体设计与脚手架
● 智能体记忆
● 多智能体系统
6
● 优化与智能体框架（harness）
● 面向智能体系统的数据
● 评测与基准
● 智能体安全性与护栏
● 编码智能体
● 主动型智能体
第 1 周–第 5 周 第 5 周之后

CS329Z 快速一览：特邀嘉宾
7

课堂活动
● 项目（40%）
○ 项目提案（5%）
○ 中期报告（5%）
○ 期中演示（5%）
○ 最终提交（15%）
○ 最终系统演示（10%）
● 作业（15%）
● 基于作业的测验（15%）
● 论文视频（10%）
● 同行互评（20%）
8

关于课堂活动的说明［细节待定］
● 基于作业的测验
○ 15 分钟的口头检查，可涉及你提交内容中的任何部分
● 论文视频
○ 选一篇课上未讲过的智能体论文
○ 录制一段 10 分钟的视频来介绍它
● 同行互评
○ 对象包括论文视频、期中演示、智能体评测、最终系统演示
○ 给出有建设性、具体的反馈
○ 评分依据是反馈是否有用，以及作者是否采纳
9

任课教师答疑时间（Office Hours）
https://cs329z.stanford.edu/logistics.html#office-hours
10

课程政策
● 请熟悉斯坦福大学的荣誉准则（honor code）。
● 你应当使用 AI 来学习。
● 强烈不建议在讲课期间使用笔记本电脑。
● 每位学生总共有 3 天的免费迟交额度（按日历日计）。
○ 同行互评和最终项目论文在任何情况下都
不得迟交。
11

先修要求与算力
● 强烈建议修过：CS 224N、224V、CS 336 或同等课程
● 你应当掌握 LLM 的基础知识：即能够
理解训练集/开发集/测试集、预训练、微调、
对齐、提示（prompting）等概念。（本课程不会涵盖这些内容！）
● 算力：Laude Institute 提供 200 美元、
Thinking Machine 提供 250 美元的资助
12

选课与候补名单
● 很遗憾，本课程已经满员
● 前两周经常会有名额空出
● 讲课幻灯片和视频将发布到网上
13

14

隐藏的代价：技能退化
随机对照试验（RCT）：52 名工程师学习一个新的 Python 库，对比使用与不使用 AI 辅助
使用 AI 的人在后续测验中的得分低 17%（约两个字母等级）
差距在调试上最为明显，而调试正是资深工程师
的看家本领
Shen & Tamkin（Anthropic，2026）
https://www.anthropic.com/research/AI-assistance-coding-skills
“我们发现，使用 AI
辅助导致了
掌握程度的
统计学显著下降”

用 AI 来学会如何学习 : )
这关乎你，以及你的 CS329Z
16

本讲概览
● 课程事务（10 分钟）
● 智能体简史（15 分钟）
● 智能体架构（20 分钟）
● 复合 AI 系统（compound AI systems）：RAG、工具使用、MCP（10 分钟）
● 关键挑战：训练、评测、安全性（15 分钟）
学习目标：熟悉建立在 LLM 之上的智能体循环（agent loop）、智能体的关键
组成部分，以及有关智能体训练与评测的开放问题

智能体
18

智能体简史（1990 年之前）
● “agent”一词源自拉丁语 agens，出现于 15 世纪晚期；意为“行动者”
● 有索引可查的首次“AI 用法”出自 Hewitt、Bishop 和 Steiger，1973 年
"A Universal Modular ACTOR Formalism," IJCAI 1973

智能体简史（1990 年之前）
● “agent”一词源自拉丁语 agens，出现于 15 世纪晚期；意为“行动者”
● 有索引可查的首次“AI 用法”出自 Hewitt、Bishop 和 Steiger，1973 年
● 1980 年，Contract Net Protocol 研究智能体如何就任务进行协商
● 1986 年，Marvin Minsky 提出心智社会（Society of Mind）

智能体简史（20 世纪 90 年代）
21
（Pattie Maes，Designing
Autonomous Agents，1994）
Wooldridge 和 Jennings 以自主性、社会能力、
反应性和主动性来定义
智能体（1995）
Russell 和 Norvig 的教科书（1995）
将智能体定义为任何
通过传感器进行感知、
通过执行器采取行动的事物

智能体简史：强化学习（RL）时代
22
智能体–环境循环
（Sutton 和 Barto，1998）
DQN 玩 Atari（Mnih et al., 2015）

智能体简史：LLM 时代
23
GPT-3 与上下文学习（in-context learning）

LLM 使之成为可能的能力：推理与工具使用
24
模块化推理、
知识与
语言（MRKL，2022）

“智能体”的涌现
2022 年 10 月
ReAct
2022 年 11 月 30 日
ChatGPT
2023 年 3 月 14 日
GPT-4
2023 年 3 月 28 日
BabyAGI
2023 年 3 月 30 日
AutoGPT
（Yao et al., 2022）
 https://github.com/yoheinakajima/babyagi_archive

LLM 变得越来越强：模型能力
https://epoch.ai/data-insights/gpt-capabilities-progress

智能体变得越来越强：智能体能力

本讲概览
● 课程事务（10 分钟）
● 智能体简史（15 分钟）
● 智能体架构（20 分钟）
● 复合 AI 系统（compound AI systems）：RAG、工具使用、MCP（10 分钟）
● 关键挑战：训练、评测、安全性（15 分钟）

智能体的解剖结构
（ReAct：Yao et al., 2022）
模型 → LLM 核心
Think[…] → 规划与推理
迄今轨迹 → 记忆
Act: → 工具
Obs: → 环境

30
LLM 核心
规划与推理 记忆
工具
检索、计算器、代码、搜索、文件操作……
智能体动作：工具调用、交互、回复用户
环境
（外部世界）
桌面操作系统、
网页浏览器、
移动应用、
游戏、
数据库、
等
行动
观察
智能体：关键组成部分

智能体的类似定义
https://lilianweng.github.io/posts/2023-06-23-agent/
认知语言智能体（Cognitive Language Agents）
（Sumers 和 Yao，2024）

智能体：关键组成部分
32
LLM 核心
规划与推理 记忆
工具
检索、计算器、代码、搜索、读/写记忆……
智能体动作：工具调用、交互、回复用户
环境
（外部世界）
桌面操作系统、
网页浏览器、
移动应用、
游戏、
数据库、
等
行动
观察

推理与规划
• 对人类而言：演绎、
类比和
规划之类的心理
过程
• 对 LLM 而言：模仿
多种（但并非全部）
人类心理过程的
中间生成内容
• 对智能体而言：更新
智能体自身状态的
内部动作
33
行动
观察

为什么推理对智能体有帮助？
34
Obs
Act
从观察到行动的映射可能很难
“这道菜应该有咸味，既然盐
用完了，我应该改找酱油。它就在
我右边的橱柜里……”
推理
推理以行动
1. 泛化
2. 对齐
你看到一个橱柜和一张桌子……
你正在做一道菜，发现盐用完了……Obs t
右转 Act t
Obs t+1
打开橱柜 Act t+1

只推理、不行动
35
答案：iPod
标准提示
思考：让我们一步步来想。Apple Remote 最初是为
与 Apple TV 交互而设计的。Apple TV 可以由 iPhone、iPad 和 iPod
Touch 控制。所以答案是 iPhone、iPad 和 iPod Touch。
答案：iPhone、iPad、iPod Touch
仅推理
问题：除了 Apple Remote，还有哪个设备可以控制
Apple Remote 最初设计用来交互的那个程序？

推理与行动结合
36
问题：除了 Apple Remote，还有哪个设备可以控制
Apple Remote 最初设计用来交互的那个程序？
ReAct (Reason + Act)
✓
思考 1：我需要搜索 Apple Remote，找出它最初设计用来交互的程序。
行动 1：Search[Apple Remote]
观察 1：Apple Remote 是 Apple 于 2005 年 10 月推出的一款遥控器……最初设计用于控制
Front Row 媒体中心程序……（长文本已省略）
思考 2：Apple Remote 最初设计用于控制 Front Row 媒体中心程序。接下来我需要搜索
Front Row，找出还有哪些设备可以控制它。
行动 2：Search[Front Row]
观察 2：找不到 [Front Row]。相似结果：['Front Row Seat to Earth', 'Front Row Motorsports','Front Row
(software)', …]
思考 3：没有找到 Front Row。我需要搜索 Front Row (software)。
行动 3：Search[Front Row (software)]
观察 3：Front Row 是一款已停止开发的媒体中心软件……（长文本已省略）
思考 4：Front Row (software) 由 Apple Remote 或键盘功能键控制。所以答案是
键盘功能键。
行动 4：Finish[keyboard function keys]

ReAct 与 CoT、SC 的比较
• ReAct 始终优于 Act
• 幻觉是 CoT 的一个严重问题，
而 ReAct 有助于缓解这一问题
37

自一致性（Self-Consistency）[Wang et al., 2023]
• 用思维链（CoT）提示来提示语言模型
• 生成一组多样化的推理路径
• 在最终答案集合中选择最一致的答案来进行聚合

Reflexion：智能体通过自然语言反馈进行反思
（Shinn et al., 2023）
Reflexion 智能体对任务反馈信号进行言语反思，然后维护
自己的反思文本，以促成更好的决策。
39

利用自我反思，把冗长的失败轨迹提炼为日后可用作“自我提示”的相关经验，
从而减少出错情形
40
Reflexion：智能体通过自然语言反馈进行反思

通过多智能体辩论改进推理 [Du et al.,
2023]
41

通过多智能体辩论改进推理 [Du et al., 2023]
42

通过编排器进行协调
https://www.microsoft.com/en-us/research/publication/magentic-one-a-generalist-multi-agent-system-for-solving-complex-tasks/

智能体：关键组成部分
44
LLM 核心
规划与推理 记忆
工具
检索、计算器、代码、搜索、读/写记忆……
智能体动作：工具调用、交互、回复用户
环境
（外部世界）
桌面操作系统、
网页浏览器、
移动应用、
游戏、
数据库、
等
行动
观察

对记忆的需求
上下文窗口不可能装下所有事件流
即便装得下，也可能难以关注到相关事件，或难以对它们加以消化
45
生成式智能体（Generative agents）
（Park et al., 2025）

不同类型的记忆
注：我们仅依据记忆内容进行分类，这受到了人类长期记忆系统的启发
按内容划分的类型 定义 示例
情景记忆 存储经验 生成式智能体（Generative agents）
[Park et al., 2023]
语义记忆 存储知识
程序性
记忆
存储技能 Voyager
[Wang et al., 2023]

情景记忆
• 写入：仅追加的事件流
• 读取：基于启发式评分的检索
47

语义记忆
• 写入：LLM 对事件进行推理
• 读取：检索
48

程序性记忆 [Wang et al., 2023]
• 写入：基于代码的技能
• 读取：嵌入检索
49

智能体：关键组成部分
50
LLM 核心
规划与推理 记忆
工具
检索、计算器、代码、搜索、读/写记忆……
智能体动作：工具调用、交互、回复用户
环境
（外部世界）
桌面操作系统、
网页浏览器、
移动应用、
游戏、
数据库、
等
行动
观察

Toolformer：LLM 可以自学使用工具
• Toolformer 训练语言模型
决定调用哪些 API、
何时调用、传入什么
参数，以及如何
最好地融入其结果。
• 工具：计算器、问答系统、
搜索引擎、翻译
系统、日历。
51

Gorilla：接入海量 API 的 LLM（Patil et al., 2023）
52

把所有部分整合到一起：智能体的骨架
53
LLM 核心
规划与推理 记忆
工具
检索、计算器、代码、搜索、读/写记忆……
智能体动作：工具调用、交互、回复用户
环境
（外部世界）
桌面操作系统、
网页浏览器、
移动应用、
游戏、
数据库、
等
行动
观察

本讲概览
● 课程事务（10 分钟）
● 智能体简史（15 分钟）
● 智能体架构（20 分钟）
● 复合 AI 系统（compound AI systems）：RAG、工具使用、MCP（10 分钟）
● 关键挑战：训练、评测、安全性（15 分钟）

智能体：三个层次
尽管组成部分众多，智能体工程可以分为：
系统（架构设计等）
数据（训练样例、示范、上下文）
评测（ + 指标）

工作流与智能体：谁来决定步骤？
二者都是复合 AI 系统（compound AI systems）：一个 LLM 加上其他组件
• 工作流：由代码固定步骤（例如 Agentless、AlphaCode 2）
• 智能体：由 LLM 决定步骤（例如 SWE-agent）
Zaharia et al., The Shift from Models to Compound AI Systems, BAIR, 2024 (https://bair.berkeley.edu/blog/2024/02/18/compound-ai-systems/)
AlphaCode2：用微调后的
LLM 对程序进行采样和
打分；再加上代码
执行模块。它
会为一道编程题生成多达
100 万个解法，
然后对其进行过滤和打分。

检索增强生成（RAG）
57
1. 检索（RETRIEVE）
在你的
文档中搜索
相关信息
2. 增强（AUGMENT）
为用户的
问题添加上下文
3. 生成（GENERATE）
LLM 利用检索到
的事实作答
RAG 将 LLM 与外部知识源实时连接起来

工具使用：一次调用的解剖
58
选择
用哪个工具，依据
上下文中的
schema
→
参数
带类型的字段，
根据任务
填充
→
校验
schema 检查、
受限
解码
→
执行
在沙箱中进行；
结果返回到
上下文
示例：“test.py 包含什么内容？”
read_file
从上下文中的
工具里选出
{“path”: “test.py”}
根据任务
填充
path: string
在调用前
进行检查
def add(a, b): …
返回到
上下文

模型上下文协议（Model Context Protocol，MCP）
59
https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture

本讲概览
● 课程事务（10 分钟）
● 智能体简史（15 分钟）
● 智能体架构（20 分钟）
● 复合 AI 系统（compound AI systems）：RAG、工具使用、MCP（10 分钟）
● 关键挑战：训练、评测、安全性（15 分钟）

构建智能体的关键挑战
可靠性：错误在智能体架构中会层层累积
训练：奖励稀疏、时程长、rollout 昂贵
长时程：上下文不断增长并发生漂移
安全性：任务成功 ≠ 行为安全
评测：评测什么、如何评测

可靠性 vs. 评测
01
跨运行的
一致性
给定同一任务两次，
智能体会产生
相同的结果吗？
02
对扰动的
鲁棒性
面对 prompt、工具等的
微小而现实的变动，
智能体会如何反应？
03
可预测的
失败模式
智能体失败时，是以
可读、可恢复的方式失败，
还是不可预测地失败
https://hal.cs.princeton.edu/

能力–可靠性差距
HAL 可靠性看板（https://hal.cs.princeton.edu/reliability/）

任务完成 ≠ 安全合规
64
HarnessAudit Bench（https://harnessaudit.github.io/）

缺乏协作意识与自主性
65
https://www.platformer.news/openai-operator-ai-agent-hands-on/

针对智能体的弹窗导致 87% 的攻击成功率
（也就是说，AI 智能体被分散注意力，无法完成原任务）
66
对抗攻击
Zhang, Yanzhe, Tao Yu, and Diyi Yang. "Attacking Vision-Language Computer Agents via Pop-ups." arXiv preprint arXiv:2411.02391 (2024).

隐私与安全隐患
67
Shao, Yijia, Tianshi Li, Weiyan Shi, Yanchen Liu, and Diyi Yang. " PrivacyLens: Evaluating Privacy Norm Awareness of Language Models in Action.” NeurIPS D&B 2024

错位（misalignment）与谄媚
68
https://www.anthropic.com/research/reward-tampering
错位（misalignment）与谄媚

多智能体合谋
69
https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/#core-takeaways-about-this-incident

多智能体合谋
70

本讲小结
✅ 课程事务
✅ 智能体简史
✅ 智能体架构
LLM 核心、规划与推理、记忆、工具、环境
✅ 复合 AI 系统（compound AI systems）：RAG、工具使用、MCP
✅ 关键挑战
可靠性、训练、长时程、安全性、评测
