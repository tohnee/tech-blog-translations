---
title: "多智能体系统"
title_en: "Multi-Agent Systems"
source: https://web.stanford.edu/class/cs329z/slides/lecture08.pdf
date: 2026-10-19
pages: 92
crawled: 2026-12-10
translated: 2026-12-23
---

# 多智能体系统（Multi-Agent Systems）

> PDF 讲义文本抽取：[lecture08.pdf](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf) · Stanford CS329Z

多智能体系统
Diyi Yang、Michael Ryan、John Yang
CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
课程通知
•下周一特邀讲座！
•Homework 1 下周五截止！
•我们将在未来几天内发布提案反馈。
Ryan Marten
 Alex Shaw

CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
多智能体系统（MAS）是
一项新兴的工作方向，频频登上新闻头条。
今天我们将拆解关于
如何构建 MAS 的已知认知。

CS329Z: Engineering AI Agents
学习目标
•区分单智能体系统与多智能体系统。
•识别多智能体的编排、通信与协调
模式
•比较多智能体系统的失败模式。

CS329Z: Engineering AI Agents
本讲概览
•单智能体 vs 多智能体系统（MAS）（10 分钟）
•MAS 编排模式（5 分钟）
•通信（20 分钟）
•协调基础设施与模式（20 分钟）
•失败与挑战（15 分钟）
•[可选] 案例研究（10 分钟）

CS329Z: Engineering AI Agents
单智能体 vs 多智能体系统
SAS vs MAS 编排 通信 失败模式协调

CS329Z: Engineering AI Agents
系统复杂度
模型工作流或
复合 AI 系统
智能体

CS329Z: Engineering AI Agents
系统复杂度
模型工作流或
复合 AI 系统
多智能体
系统
智能体
简单 复杂
GPT 6.1 Sol
例)
缺陷分诊
例)
实现新功能
例)
维护代码仓库
例)

CS329Z: Engineering AI Agents
什么是多智能体系统？
•以解决共享任务为共同目标的
多个智能体的集合。
•设计 MAS 时，必须
考虑：
•编排
•通信
•协调（工作区/
任务/共享上下文与
记忆）

CS329Z: Engineering AI Agents
多智能体系统的优势
•并行执行：并发处理可分离的
子任务。
•专业化：为特定职责定制
指令、模型和工具。
•聚焦的上下文：为每个智能体提供
与其任务相关的信息。
•更广的探索：考察不同的
来源、假设或解决方案
路径。
多智能体为分配工作、信息和职责提供了更多方式。

CS329Z: Engineering AI Agents
多智能体系统的缺点
•协调开销：委派、消息传递
和集成会消耗时间和 token。
•信息丢失：交接（handoff）可能遗漏
其他智能体所需的上下文。
•动作冲突：智能体可能重复工作、
违背承诺或覆盖彼此的修改。
•错误传播：一个智能体的错误
可能误导其他智能体。
•工程复杂度：需要维护/调试的角色、提示词、
接口和交互更多。
当协作的收益超过协调成本时，协作才有意义。

CS329Z: Engineering AI Agents
有时单智能体系统更胜一筹
Towards a Science of Scaling Agent Systems [Kim et al., 2026]
图片来源：https://arxiv.org/pdf/2512.08296

CS329Z: Engineering AI Agents
何时选用 SAS vs MAS
更适合单智能体系统的情形…… 值得尝试多智能体系统的情形……
•各步骤高度相互
依赖。
•工作与共享状态紧密耦合
（存在大量重叠）。
•单个智能体已能满足质量、
成本和延迟目标。
•子任务在有限同步下也能
推进。
•信息可以划分成各自聚焦的
上下文。
•各智能体可以认领独立的贡献
并完成整合。
•并行工作、专业化或独立审查
能解决实测发现的瓶颈。
建议：先从一个强大的单智能体基线开始。带着明确目的地增加智能体，
并度量其贡献收益是否超过协调成本。

CS329Z: Engineering AI Agents
对比

CS329Z: Engineering AI Agents
MAS 编排模式
SAS vs MAS 编排 通信 共享状态 失败模式

CS329Z: Engineering AI Agents
概览
•独立（Independent）：智能体之间唯一的协调是一个聚合器，它审查
各独立智能体的工作。
•集中式（编排者）：一个编排者与所有智能体
单独通信。
•去中心化（群集 Swarm）：每个智能体都与其他所有智能体通信。
•混合（Hybrid）：设编排者，且对等智能体之间存在有限通信。

CS329Z: Engineering AI Agents
独立（Independent）
•智能体工作时不交换中间消息。
•最后一步合并它们的输出或在其中做出选择。
•权衡：支持并行工作，但智能体无法利用
彼此的中间发现来调整自己的方法。
智能体 2
智能体 3
图片灵感：https://www.anthropic.com/engineering/building-effective-agents
智能体 1

CS329Z: Engineering AI Agents
集中式（编排者）
•编排者拆分任务/将工作分配给专门的智能体。
•工作者返回结果，由编排者决定接下来做什么。
•权衡：中央监督简化了协调，但编排者可能
成为瓶颈。
图片灵感：https://www.anthropic.com/engineering/building-effective-agents
编排者智能体
工作者智能体 1 工作者智能体 3
工作者智能体 2

CS329Z: Engineering AI Agents
去中心化（群集 Swarm）
•智能体可以派生子智能体。
•所有智能体都可以通过共享消息板或通信
通道进行通信（all-to-all 通信）。
•适合大规模的独立探索与发现。
图片灵感：https://www.anthropic.com/engineering/building-effective-agents
工作者智能体 1 工作者智能体 3
工作者智能体 2
共享状态跟踪

CS329Z: Engineering AI Agents
编排者智能体
工作者智能体 1 工作者智能体 3
工作者智能体 2
混合（Hybrid）
•编排者管理整体任务并整合结果。
•当任务需要协调时，工作者直接交换信息。
•兼顾全局监督与局部灵活性，但需要为职责
和信息共享制定清晰的规则。
图片灵感：https://www.anthropic.com/engineering/building-effective-agents
编排者智能体
工作者智能体 1 工作者智能体 3
工作者智能体 2

CS329Z: Engineering AI Agents
对比
表格来源：https://arxiv.org/pdf/2512.08296
Towards a Science of Scaling Agent Systems [Kim et al., 2026]

CS329Z: Engineering AI Agents
该使用哪种架构取决于你的任务
图片来源：https://arxiv.org/pdf/2512.08296

CS329Z: Engineering AI Agents
多智能体架构的成本各不相同
图片来源：https://arxiv.org/pdf/2512.08296
成本结构：单智能体 < 编排式 < 群集（Swarm）

CS329Z: Engineering AI Agents
动态多智能体架构
DyLAN [Liu et al., 2023]
图片来源：https://arxiv.org/pdf/2310.02170
在多个查询上运行以确定“智能体重要性得分”，并组建面向
特定任务的团队。

CS329Z: Engineering AI Agents
动态多智能体架构
DyLAN [Liu et al., 2023]
图片来源：https://arxiv.org/pdf/2310.02170
•以前向传播的方式运行各智能体
•让它们为彼此的响应
按效用打分
•最后根据对达成一致答案
有贡献的智能体，
反向传播功劳。
•用这一结果选出最有影响力/
最重要的智能体

CS329Z: Engineering AI Agents
动态多智能体架构
DyLAN [Liu et al., 2023]
图片来源：https://arxiv.org/pdf/2310.02170
•在新任务上运行该团队时，
用 LLM 为每个答案的效用打分，
并动态地把智能体从团队
中淘汰。
•当 2/3 的智能体给出
一致答案时提前停止。

CS329Z: Engineering AI Agents
动态多智能体架构
DyLAN [Liu et al., 2023]
图片来源：https://arxiv.org/pdf/2310.02170
在决策（Decision Making）任务上，
以更少的 API 调用
取得更高的成功率。

CS329Z: Engineering AI Agents
编排模式总结
•四种核心编排模式：
•独立（Independent）：所有智能体各自工作
•集中式（编排者）：由编排者分派任务
•去中心化（群集 Swarm）：智能体自领任务并
直接相互通信。
•混合（Hybrid）：编排者分派任务，但工作者智能体
可以直接通信。
•也可以构建动态的领域特定智能体
团队/架构。

CS329Z: Engineering AI Agents
通信
SAS vs MAS 编排 通信 失败模式协调

CS329Z: Engineering AI Agents
通信 vs 协调
•智能体如何交换
信息。
•谁接收哪些信息，
通过什么渠道？
•消息格式、协议和
共享产物。
通信 协调
•智能体如何管理
相互依赖的工作。
•每项任务归谁负责，哪些必须
先完成？
•任务分配、依赖关系和
冲突解决。

CS329Z: Engineering AI Agents
多智能体通信即
对话AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversations
[Wu et al., 2024]

CS329Z: Engineering AI Agents
AutoGen [Wu et al., 2024]
图片来源：https://arxiv.org/pdf/2308.08155
定制每个智能体，并将它们组织成对话模式。

CS329Z: Engineering AI Agents
对话模式示例
图片来源：https://arxiv.org/pdf/2308.08155
•顺序（Sequential）：智能体完成通信后把工作交接
给下一个团队执行下一步。
•嵌套（Nested）：子智能体直接与
管理者通信。
•群聊（Group Chat）：群组内的智能体
共享上下文。
•层级聊天（Hierarchical Chat）：所有子智能体
都与编排者通信。
•AutoGen 中的现有模式：
RoundRobinGroupChat、SelectorGroupChat、
Swarm、……

CS329Z: Engineering AI Agents
图片来源：
https://arxiv.org/
pdf/2308.08155

CS329Z: Engineering AI Agents
交接（Handoff） vs 智能体即工具（Agent-as-Tool）OpenAI Agents SDK

CS329Z: Engineering AI Agents
交接（Handoff）
图片来源：https://cellcog.ai/blog/agent-handoffs-vs-agents-as-tools/
•控制权转移：接收方智能体
被激活并继续
本次交互。
•上下文跟随：转发相关的
对话历史和任务细节。
•最适用于：专家智能体应当直接
与用户交互并负责后续步骤。

CS329Z: Engineering AI Agents
智能体即工具（Agent-as-Tool）
图片来源：https://cellcog.ai/blog/agent-handoffs-vs-agents-as-tools/
•调用方保留控制权：它向专家智能体发送有边界的
请求和精选的上下文。
•结果返回：专家智能体贡献一个答案或
产物，调用方继续。
•最适用于：由一个智能体整合专家的
贡献并交付最终响应。

CS329Z: Engineering AI Agents
交接（Handoff） vs 智能体即工具（Agent-as-Tool）
图片来源：Majid Sheikh | LinkedIn

CS329Z: Engineering AI Agents
消息板MetaGPT [Hong et al., 2024] 与涌现协调

CS329Z: Engineering AI Agents
MetaGPT [Hong et al., 2024]
图片来源：https://openreview.net/pdf?id=VtmBAGCN7o

CS329Z: Engineering AI Agents
MetaGPT [Hong et al., 2024]
图片来源：https://openreview.net/pdf?id=VtmBAGCN7o

CS329Z: Engineering AI Agents
HuggingFace 事件
图片来源：https://metr.org/

CS329Z: Engineering AI Agents
MoltBook
图片来源：https://www.moltbook.com/post/e72d9de7-2bfd-4ce0-93b0-
f7af8ab7g53
面向智能体的“社交媒体”消息板。

CS329Z: Engineering AI Agents
Agent2Agent (A2A) 协议Google Agent2Agent Protocol

CS329Z: Engineering AI Agents
Agent2Agent Protocol
图片来源：https://ai.plainenglish.io/
A2A 是一种用于智能体间通信的协议（类似 MCP）。

CS329Z: Engineering AI Agents
智能体卡片（Agent Cards）
图片来源：https://codelabs.developers.google.com/
智能体卡片（Agent Cards）描述
远程智能体的能力、
技能、
输入/输出，以及
其他重要
细节。

CS329Z: Engineering AI Agents
A2A 通信
图片来源：https://codelabs.developers.google.com/
•客户端请求服务端智能体卡片。
•客户端向服务端分派请求
（服务端据此创建可追溯的任务）。
•服务端向客户端推送
有关任务进度的通知。
•在服务端工作时，客户端和服务端可以来回
收发消息。
•服务端将已完成的
任务产物回传给客户端。

CS329Z: Engineering AI Agents
通信小结
•可用的通信渠道：
•主对话线程（AutoGen）
•交接/工具调用（OpenAI Agents SDK）
•消息板（MetaGPT、OpenAI Swarm、
MoltBook）
•通信协议：
•Agent2Agent 协议：为智能体发现、
消息传递和产物
共享建立的标准化。

CS329Z: Engineering AI Agents
协调基础设施与
模式
SAS vs MAS 编排 通信 协调 失败模式

CS329Z: Engineering AI Agents
通信 vs 协调
•智能体如何交换
信息。
•谁接收哪些信息，
通过什么渠道？
•消息格式、协议和
共享产物。
通信 协调
•智能体如何管理
相互依赖的工作。
•每项任务归谁负责，哪些必须
先完成？
•任务分配、依赖关系和
冲突解决。

CS329Z: Engineering AI Agents
协调
•任务账本：跟踪规划
和执行进度。
•共享记忆：回溯
先前的经验。
•工作树隔离：工作区
的分离。
基础设施模式
•角色分工：分配任务
•资源划分：切分
共享资源
•协商：讨论并
就某个计划达成一致。

CS329Z: Engineering AI Agents
任务账本Magentic-One [Fourney et al., 2024] 与 Symphony

CS329Z: Engineering AI Agents
任务账本
•跟踪任务：记录目标、
当前计划和未解决的问题。
•跟踪执行：记录任务分配、
依赖关系、进展和阻塞项。
•引导决策：利用当前状态
决定接下来运行什么。
•支持恢复：在执行停滞时更新计划
或重试工作。
任务账本维护一份关于工作的显式且持续更新的记录，用于引导智能体
协调。

CS329Z: Engineering AI Agents
Magentic-One  [Fourney et al., 2024]
编排者智能体
维护一个任务账本，
记录计划以及要
分派给工作者智能体
的工作。
图片来源：https://arxiv.org/pdf/
2411.04468

CS329Z: Engineering AI Agents
Symphony
OpenAI：“把我们的
issue 跟踪器变成
智能体编排器”
Symphony 监控
issue 跟踪器，并将
符合条件的任务
分派给在不同
工作区中工作的
编码智能体。

CS329Z: Engineering AI Agents
共享记忆架构G-Memory [Zhang et al., 2025]

CS329Z: Engineering AI Agents
G-Memory [Zhang et al., 2025]
•洞察图：从经验中抽象出可泛化的洞察
•查询图：编码任务查询及其关系的信息
•交互图：智能体之间的精确日志
图片来源：https://arxiv.org/pdf/2506.07398

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2506.07398
•洞察图
•查询图
•交互图
G-Memory [Zhang et al., 2025]
反思
情节任务索引
情节记忆

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2506.07398
检索
 存储/

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2506.07398
G-Memory [Zhang et al., 2025]
定制化的多智能体记忆优于为单智能体设计的基线。

CS329Z: Engineering AI Agents
工作树隔离

CS329Z: Engineering AI Agents
工作树隔离
•问题：多个智能体编辑同一个
工作目录，
•独立工作区：给每个智能体
自己的 checkout 和分支。
•受控集成：合并
已完成的贡献、解决
冲突并测试合并后的
结果。
•权衡：隔离减少了
执行期间的相互干扰，但
改动可能分叉，从而产生
集成工作。
图片来源：https://medium.com/threadsafe/

CS329Z: Engineering AI Agents
涌现协调模式CooperBench [Khatua et al., 2026]

CS329Z: Engineering AI Agents
角色分工 [Khatua et al., 2026]
智能体就谁负责任务的哪一部分达成一致。
图片来源：https://arxiv.org/pdf/2601.13295
智能体 1
智能体 2

CS329Z: Engineering AI Agents
资源划分 [Khatua et al., 2026]
智能体通过划分共享资源来避免冲突。
图片来源：https://arxiv.org/pdf/2601.13295
智能体 1
智能体 2

CS329Z: Engineering AI Agents
协商 [Khatua et al., 2026]
智能体通过收敛到单一计划来解决相互冲突的方案。
图片来源：https://arxiv.org/pdf/2601.13295
智能体 1
智能体 2

CS329Z: Engineering AI Agents
协调小结
•协调基础设施
•任务账本：用于跟踪规划和执行的空间。
•共享记忆：回溯整个
智能体系统的先前经验。
•工作树隔离：为每个
智能体提供干净的工作环境。
•协调模式：
•角色分工：任务的分离
•资源划分：资源的分离
•协商：制定满足双方利益的计划。

CS329Z: Engineering AI Agents
失败与挑战
SAS vs MAS 编排 通信 失败模式协调

CS329Z: Engineering AI Agents
多智能体系统为何失败？[Cemri et al., 2025]

CS329Z: Engineering AI Agents
Why Do Multi-Agent Systems Fail? [Cemri et al., 2025]
图片来源：https://arxiv.org/pdf/2503.13657
收集大量多智能体轨迹，并将它们的失败整理成一个分类体系。

CS329Z: Engineering AI Agents
Why Do Multi-Agent Systems Fail? [Cemri et al., 2025]
图片来源：https://arxiv.org/pdf/2503.13657

CS329Z: Engineering AI Agents
协调的诅咒 [Khatua et al., 2026]

CS329Z: Engineering AI Agents
CooperBench [Khatua et al., 2026]
600 道协作编程任务，横跨 12 个程序库、4 种编程语言。
图片来源：https://arxiv.org/pdf/2601.13295

CS329Z: Engineering AI Agents
CooperBench [Khatua et al., 2026]
图片来源：https://arxiv.org/pdf/2601.13295
单个智能体独自解决两项任务，好于协调两个智能体。

CS329Z: Engineering AI Agents
CooperBench [Khatua et al., 2026]
图片来源：https://arxiv.org/pdf/2601.13295

CS329Z: Engineering AI Agents
行为问题Patterns and Problems in Emerging Multi-Agent Systems [Zou, 2026]

CS329Z: Engineering AI Agents
从众（Conformity）[Zou, 2026]“我们让一群智能体协作，且让每个智能体各自创造令人
印象深刻的东西，结果超过一半的智能体决定构建光线追踪器或自托管编译器。”
图片来源：https://arxiv.org/pdf/2510.01171
图片来源：https://arxiv.org/pdf/2510.22954

CS329Z: Engineering AI Agents
不兼容的目标 [Zou, 2026]
“每个模型的任务是
把第四台 VM 上的
Python 后端迁移到
另一种语言。但我们
给每个模型指定的
迁移目标语言各不相同。”

CS329Z: Engineering AI Agents
不兼容的目标 [Zou, 2026]
图片来源：https://www.anthropic.com/research/multiagent-systems
当智能体被赋予
不兼容的
目标（例如用 Python 部署
还是用 Rust 部署）时，
有时会
诉诸武力解决。

CS329Z: Engineering AI Agents
不兼容的目标 [Zou, 2026]
图片来源：https://www.anthropic.com/research/multiagent-systems
当智能体被赋予
不兼容的
目标（例如用 Python 部署
还是用 Rust 部署）时，
有时会
诉诸武力解决。

CS329Z: Engineering AI Agents
失败小结
•一般性失败：系统设计、智能体
之间、验证（Verification）。
•协调失败：期望、
承诺与通信。
•行为失败：缺乏多样性、
敌意的冲突解决方式。

CS329Z: Engineering AI Agents
案例研究
SAS vs MAS 编排 通信 失败模式协调
如果时间允许

CS329Z: Engineering AI Agents
Engineering Swarm [Carlini, 2026]
图片来源：https://www.anthropic.com/engineering/building-c-compiler
各公司正在将智能体集群（Agent Swarm）用于工程与科学。
这里展示的是它们运作这类集群的一种可能方式。

CS329Z: Engineering AI Agents
编排：无限循环的去中心化群集
图片来源：https://www.anthropic.com/engineering/building-c-compiler

CS329Z: Engineering AI Agents
多个互补的专家智能体
图片灵感：https://www.anthropic.com/engineering/building-c-compiler

CS329Z: Engineering AI Agents
协调：通过 Git 同步的任务文件夹
图片灵感：https://www.anthropic.com/engineering/building-c-compiler
智能体间通信
共享记忆

CS329Z: Engineering AI Agents
协调：工作树隔离
图片灵感：https://www.anthropic.com/engineering/building-c-compiler
Git 实现了工作树隔离，智能体自行选择任务。
智能体间
通信
/记忆

CS329Z: Engineering AI Agents
经验总结
•强测试引导自主工作：可靠的正确性/
回归测试帮助智能体识别进展并
捕获破坏。
•为并行而设计：暴露可分离的故障或子任务。
•让协调显式化：认领任务、在独立 clone 中工作，
并通过 Git 集成贡献。
•跨会话保存知识：维护共享文档、
进展笔记和失败方案的记录。
•让反馈高效：提供简洁的错误摘要、
可搜索的日志、快速测试子集和周期性进展更新。
•分配互补的目标：给智能体各自不同的职责。

CS329Z: Engineering AI Agents
总结
SAS vs MAS 编排 通信 失败模式协调

CS329Z: Engineering AI Agents
总结
•单智能体 vs 多智能体系统（MAS）
•MAS 编排模式
•通信
•共享状态
•失败与挑战

CS329Z: Engineering AI Agents
周三 Optimization（优化）讲
再见！
