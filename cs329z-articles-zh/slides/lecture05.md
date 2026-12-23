---
title: "框架与编排"
title_en: "Frameworks & Orchestration"
source: https://web.stanford.edu/class/cs329z/slides/lecture05.pdf
date: 2026-10-07
pages: 132
crawled: 2026-12-10
translated: 2026-12-23
---

# 框架与编排（Frameworks & Orchestration）

> PDF 讲义文本抽取：[lecture05.pdf](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf) · Stanford CS329Z

框架与编排
Diyi Yang、Michael Ryan、John Yang
CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
公告
•项目提案（Project Proposal）将于 10 月 9 日（周五）23:59 在 Gradescope 截止！
•请以小组为单位提交，请不要把同一份提案再单独提交一遍！
•请在本周五之前申请 Google 算力额度！选课学生应该已经收到
John 发来的邮件。
•承蒙 Laude 慷慨支持，你现在应该已经能够访问 OpenRouter 额度了！
•Homework 1 已发布，10 月 30 日（周五）23:59 截止。
•尽早开始！这是一份全新的作业，而且相当长！

CS329Z: Engineering AI Agents
快速投票
这个教室里有谁用过
？

CS329Z: Engineering AI Agents
框架中的抽象
手写反向传播（Backprop）
 用 PyTorch 编写反向传播

CS329Z: Engineering AI Agents
框架会抽象掉一部分
底层的系统细节。
在本课程余下的部分，你必须自己
实现/理解这些系统细节。
今天的目标是学习
这些抽象。

CS329Z: Engineering AI Agents
学习目标
•识别智能体系统工程中的常用框架。
•把这些框架引入的抽象，与本课程中讨论过的
底层系统设计联系起来。
•评估不同工具在智能体编排与可靠性方面
的有用程度。

CS329Z: Engineering AI Agents
本讲概览
•何谓“工程化”智能体？（10 分钟）
•工作流与程序框架（25 分钟）
•开源智能体 harness（15 分钟）
•编排与遥测（15 分钟）
•最佳实践与挑战（15 分钟）

CS329Z: Engineering AI Agents
今天想跟着代码一起动手吗？
本讲的 notebook 大约只会消耗 1 美元或更少的 OpenRouter 额度。

CS329Z: Engineering AI Agents
何谓“工程化”
智能体？
“工程化”智能体？　工作流　智能体 harness　编排　最佳实践

CS329Z: Engineering AI Agents
AI 系统的三大支柱
数据
•训练数据
•Rollouts
•示例（Demonstrations）
•人类反馈
•……
系统或
模型
•语言模型
•复合 AI
系统 /
工作流
•智能体系统
•……
评测 +
指标
•通过率
•精确匹配
•LLM 评委
•成本/延迟
•……

CS329Z: Engineering AI Agents
AI 系统的三大支柱
数据
•训练数据
•Rollouts
•示例（Demonstrations）
•人类反馈
•……
系统或
模型
•语言模型
•复合 AI
系统 /
工作流
•智能体系统
•……
评测 +
指标
•通过率
•精确匹配
•LLM 评委
•成本/延迟
•……
AI 系统

CS329Z: Engineering AI Agents
AI 系统的三大支柱
数据
•训练数据
•Rollouts
•示例（Demonstrations）
•人类反馈
•……
系统或
模型
•语言模型
•复合 AI
系统 /
工作流
•智能体系统
•……
评测 +
指标
•通过率
•精确匹配
•LLM 评委
•成本/延迟
•……
AI 系统工程

CS329Z: Engineering AI Agents
本课程
导论——什么是智能体系统？　面向构建者的 LLM
检索增强生成（RAG）　工具使用与函数调用
框架与编排　智能体设计模式与脚手架
智能体记忆架构　多智能体系统
优化　智能体需要什么数据？
数据选择与质量　评测基础与基准设计
LLM-as-Judge 与评测基础设施　智能体安全与护栏
编码与软件智能体　主动型智能体
前沿与开放问题
系统或
模型
数据
评测 +
指标
新兴
主题

CS329Z: Engineering AI Agents
框架全景图
模型　工作流或
复合 AI 系统
智能体
作为更大
系统的
一小部分
逻辑与
编排
位于
程序之中
控制流
是 AI 模型
的职责
……
控制流谱系（自主性）
OpenAI API
Anthropic API
……
 ……

CS329Z: Engineering AI Agents
框架全景图
模型　工作流或
复合 AI 系统
智能体
作为更大
系统的
一小部分
逻辑与
编排
位于
程序之中
控制流
是 AI 模型
的职责
OpenAI API
Anthropic API
……
 ……
 ……
可靠性：
 … 可观测性：
 …, ,,

CS329Z: Engineering AI Agents
框架全景图
模型　工作流或
复合 AI 系统
智能体
作为更大
系统的
一小部分
逻辑与
编排
位于
程序之中
控制流
是 AI 模型
的职责
OpenAI API
Anthropic API
……
 ……
 ……
可靠性：
 … 可观测性：
 …, ,,
第 1 部分　第 2 部分
第 3 部分

CS329Z: Engineering AI Agents
这些框架真的有人在实际使用吗？

CS329Z: Engineering AI Agents
回顾
•工程化 AI 系统需要三个核心组成部分：数据、系统、评测。
•AI 系统的自主性谱系涵盖模型
➡ 工作流
➡ 智能体。
•谱系的每一层都有对应的框架。
•有些框架专门用来提升智能体的可靠性与
可观测性。

CS329Z: Engineering AI Agents
工作流与程序
的框架
“工程化”智能体？　工作流　智能体 harness　编排　最佳实践

CS329Z: Engineering AI Agents
框架全景图
模型　工作流或
复合 AI 系统
智能体
作为更大
系统的
一小部分
逻辑与
编排
位于
程序之中
控制流
是 AI 模型
的职责
OpenAI API
Anthropic API
……
 ……
 ……
可靠性：
 … 可观测性：
 …, ,,

CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
签名（Signature）
模块（Module）
优化器（Optimizer）
严格定义语言模型的输入/输出。
（What）
（How）
把签名与程序逻辑组合成可调用的函数。
改进程序的提示词或权重，以最大化指标。

CS329Z: Engineering AI Agents
现场编程演示

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
签名（Signature）

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
签名（Signature）

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
签名（Signature）
这些没有遵循相同的格式，这可不好……

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
签名（Signature）

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
签名（Signature）

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
模块（Module）

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
模块（Module）

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
模块（Module）

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
模块（Module）

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
模块（Module）

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
模块（Module）

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
优化器（Optimizer）

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
优化器（Optimizer）
数据
•训练数据
•Rollouts
•示例（Demonstrations）
•人类反馈
•……
系统或
模型
•语言模型
•复合 AI
系统 /
工作流
•智能体系统
•……
评测 +
指标
•通过率
•精确匹配
•LLM 评委
•成本/延迟
•……

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
优化器：数据

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
优化器：数据

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
优化器：指标

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
优化器（Optimizer）

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
优化器（Optimizer）

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
优化器（Optimizer）

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
优化器（Optimizer）

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
优化器（Optimizer）

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
智能体

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
智能体

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
智能体

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
智能体

CS329Z: Engineering AI Agents
React
图片来源：https://arxiv.org/pdf/2210.03629

CS329Z: Engineering AI Agents
RLM
图片来源：https://arxiv.org/pdf/2210.03629

CS329Z: Engineering AI Agents
DSPy 总结
•签名定义输入/输出契约
•模块负责组合，并指明如何履行签名契约
•dspy.Predict、dspy.ChainOfThought、dspy.BestOfN、……
•优化器可以在给定数据和指标的情况下，改进程序的
提示词/权重。
•DSPy 内置了帮助智能体履行签名的模块。
•dspy.ReAct、dspy.RLM

CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
LangGraph 工作流概览
State（状态）是图的一个共享工作区。你
可以把它想象成一个会被图不断修改的对象。

CS329Z: Engineering AI Agents
LangGraph 工作流概览
State（状态）是图的一个共享工作区。你
可以把它想象成一个会被图不断修改的对象。
Start　End每个图都需要有 Start 节点和 End 节点

CS329Z: Engineering AI Agents
LangGraph 工作流概览
State（状态）是图的一个共享工作区。你
可以把它想象成一个会被图不断修改的对象。
Start End
节点（Node）是对共享状态进行读写的一类函数

CS329Z: Engineering AI Agents
LangGraph 工作流概览
State（状态）是图的一个共享工作区。你
可以把它想象成一个会被图不断修改的对象。
Start End
边（Edge）定义控制流
有些边是条件边

CS329Z: Engineering AI Agents
LangGraph 工作流概览
State（状态）是图的一个共享工作区。你
可以把它想象成一个会被图不断修改的对象。
Start End

CS329Z: Engineering AI Agents
LangGraph 智能体概览
State（可以是消息历史）
Start
Tools
LLM
End

CS329Z: Engineering AI Agents
现场编程演示

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
构建 Graph

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
结构化 I/O

CS329Z: Engineering AI Agents
State（状态）
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
Node（节点）
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
Graph（图）
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
Graph（图）
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
条件边与工作流
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
State（状态）
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
节点（Nodes）
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
条件边（Conditional Edge）
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
Graph（图）
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
Graph（图）
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
Graph（图）
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
智能体

CS329Z: Engineering AI Agents
智能体
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
智能体
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
LangGraph 总结
•LangGraph 在图（Graph）之上基于共享状态运行
•节点对状态进行读写
•边定义节点之间的控制流
•有些边可以是条件边（以支持分支工作流）
•LangGraph 内置了创建智能体的工具 `create_agent`

CS329Z: Engineering AI Agents
回顾
……
•工作流把模型调用、工具和
程序逻辑组合成一个更大的 AI 系统。
•不同的框架暴露不同的抽象：
DSPy 用签名和模块；
LangGraph 用状态、节点和边。
•我们设计控制流，并选择
让模型在哪些地方做决策。
•改进需要数据和评测。
DSPy 通过优化器把这一点显式化。

CS329Z: Engineering AI Agents
开源智能体 harness
“工程化”智能体？　工作流　智能体 harness　编排　最佳实践

CS329Z: Engineering AI Agents
框架全景图
模型　工作流或
复合 AI 系统
智能体
作为更大
系统的
一小部分
逻辑与
编排
位于
程序之中
控制流
是 AI 模型
的职责
OpenAI API
Anthropic API
……
 ……
 ……
可靠性：
 … 可观测性：
 …, ,,

CS329Z: Engineering AI Agents
什么是智能体 harness？
图片来源：CS329Z 第 1 讲
Introduction — What Are Agentic Systems?

CS329Z: Engineering AI Agents
是什么区分了不同的智能体 harness？
•构建智能体涉及一系列设计抉择：工具、记忆、上下文
管理与执行。
•不同的 harness 为适配各自的任务和运行
环境做出了不同的权衡。
•一个好的 harness 会在任务成功率、成本、延迟和用户控制之间取得平衡。恰当的
平衡点取决于具体用例。

CS329Z: Engineering AI Agents
Mini SWE-Agent
•除了 bash 之外没有任何工具
•历史完全线性——智能体的每一步只是把内容追加到
消息里，仅此而已。
•用 subprocess.run 执行操作——每个操作都完全
独立（而不是维持一个有状态的 shell 会话持续运行）

CS329Z: Engineering AI Agents
Open Hands
•把每一步存储为一个事件——磁盘上每个事件对应一个 JSON 文件，
每一步发给模型的消息都由这些事件重新构建而来。
•保持一个持久终端——一个 tmux 会话，因此 cd、环境变量和
virtualenv 在多条命令之间都会保留
•卡住时会自己停下来——一个检测器会在同一操作与结果重复 4 次
之后终止本次运行。

CS329Z: Engineering AI Agents
Pi Agent
•只有四个工具——read、write、edit 和 bash，系统提示词不到
1,000 个 token。
•没有权限系统——它以你启动它时所用的权限运行。
•历史以树而非列表的形式存储——你可以回到更早的一条消息，
并从那里分出分支
•刻意保持简单——没有计划模式，也没有子智能体工具

CS329Z: Engineering AI Agents
Open Claw
•每 30 分钟自己醒来一次——心跳轮次按计划运行，
智能体回复 NO_REPLY 以保持沉默。
•作为一个长驻 Gateway 运行——单个进程持有所有聊天频道。
•用 Markdown 文件构建身份——AGENTS.md、SOUL.md、
IDENTITY.md、USER.md 和 MEMORY.md 会被注入系统提示词
•每晚存储记忆——凌晨 3 点，一个后台任务会通读
当天的笔记，把值得保留的部分移入 MEMORY.md

CS329Z: Engineering AI Agents
harness 能带来巨大差异
图片来源：https://arena.ai/blog/coding-agents-harness-tax

CS329Z: Engineering AI Agents
Meta-Harness
图片来源：https://arxiv.org/pdf/2603.28052

CS329Z: Engineering AI Agents
Meta-Harness
图片来源：https://arxiv.org/pdf/2603.28052

CS329Z: Engineering AI Agents
融会贯通
•构建智能体没有唯一的方法。
•在本课程中，你将亲自实验所有这些设计决策。
•也许下一个流行的智能体 harness 就出自你手 :D

CS329Z: Engineering AI Agents
编排与遥测（Telemetry）
“工程化”智能体？　工作流　智能体 harness　编排　最佳实践

CS329Z: Engineering AI Agents
框架全景图
模型　工作流或
复合 AI 系统
智能体
作为更大
系统的
一小部分
逻辑与
编排
位于
程序之中
控制流
是 AI 模型
的职责
OpenAI API
Anthropic API
……
 ……
 ……
可靠性：
 … 可观测性：
 …, ,,

CS329Z: Engineering AI Agents
为什么需要编排/遥测？
图片来源：https://metr.org/time-horizons/

CS329Z: Engineering AI Agents
为什么需要编排/遥测？
•智能体会长时间运行（尽管前面几页幻灯片说的是“人类
时间”尺度），支撑它们的基础设施必须可靠。
•拥有日志和可观测性工具，对调试很有帮助。
•这些是优秀软件工程实践中来之不易的教训，
它们同样可以迁移到智能体上。

CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
Temporal 执行模型
你的代码（客户端）
活动（Activity）是可能失败的功能单元。

CS329Z: Engineering AI Agents
Temporal 执行模型
你的代码（客户端）
活动（Activity）是可能失败的功能单元。
工作流把活动连接在一起。

CS329Z: Engineering AI Agents
Temporal 执行模型
你的代码（客户端）　服务器
活动（Activity）是可能失败的功能单元。
工作流把活动连接在一起。
Activity
Workers
Workﬂow
WorkersWorkers

CS329Z: Engineering AI Agents
Temporal 执行模型
你的代码（客户端）　服务器
活动（Activity）是可能失败的功能单元。
工作流把活动连接在一起。
Execution
History &
State
Storage
Activity Queue
Workﬂow Queue
Task Queue
Activity
Workers
Workﬂow
WorkersWorkers

CS329Z: Engineering AI Agents
现场编程演示

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
持久工作流

CS329Z: Engineering AI Agents
构建持久工作流：活动（Activities）
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
构建持久工作流：工作流（Workflow）
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
构建持久工作流：Worker
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
构建持久工作流：运行它
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
构建持久工作流
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
构建持久工作流
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
重试

CS329Z: Engineering AI Agents
重试偶发失败的 Activity
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
重试偶发失败的 Activity
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
重试偶发失败的 Activity
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
重试偶发失败的 Activity
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents 这是在无法进行现场演示时使用的备用幻灯片。
基于服务器的编排

CS329Z: Engineering AI Agents
基于服务器的计时
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
基于服务器的计时
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
基于服务器的计时
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
基于服务器的计时
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
基于服务器的计时
这是在无法进行现场演示时使用的备用幻灯片。

CS329Z: Engineering AI Agents
更多可观测性框架

CS329Z: Engineering AI Agents
MLFlow
图片来源：https://notebooks.databricks.com/devrel/mlﬂow/2024-11-27-dspy.html

CS329Z: Engineering AI Agents
LangSmith
图片来源：https://www.langchain.com/blog/announcing-langsmith

CS329Z: Engineering AI Agents
LangFuse
图片来源：https://langfuse.com/

CS329Z: Engineering AI Agents
回顾
•编排让智能体保持可靠
•可观测性支撑调试与监控
•从软件工程中借鉴的最佳实践和工具，同样会延续到
智能体工程之中。
•搭建评测、监控、持久执行等，正是“构建智能体”与“工程化智能体”
的分野所在。

CS329Z: Engineering AI Agents
最佳实践与挑战
“工程化”智能体？　工作流　智能体 harness　编排　最佳实践

CS329Z: Engineering AI Agents
保持简单
模型　工作流或
复合 AI 系统
智能体
作为更大
系统的
一小部分
逻辑与
编排
位于
程序之中
控制流
是 AI 模型
的职责
•你未必总需要构建智能体。有时工作流才是适合
任务的选择。
•确实要构建智能体时，请仔细思考应该纳入
哪些工具。
•如果你有大量数据，甚至可以对模型进行端到端的优化。

CS329Z: Engineering AI Agents
让失败可观测、可恢复
……
•追踪模型调用、工具调用、状态变更
和错误。
•设置超时、重试次数上限和执行
预算。
•记录输出并诊断失败。
•监控系统的状态。
你可以把错误抛回给智能体，让它再试一次。

CS329Z: Engineering AI Agents
示例：Shepherd
图片来源：https://arxiv.org/pdf/2605.10913

CS329Z: Engineering AI Agents
运行评测
•做出设计决策的最佳方式，是让决策
立足于评测。
•评测支撑优化
•搭建一个像样的评测，是构建 AI 系统
最重要的步骤之一。
•明智地选择指标（准确率、成本、
延迟等）
•测试代表性任务、边界情况
和失败场景。

CS329Z: Engineering AI Agents
运行评测
你的自定义
领域评测！
……除非你是在构建一个通用的编码智能体 harness，或
者在测试一种通用的智能体系统改进，否则标准
编码基准并不是你该攀比的对象。

CS329Z: Engineering AI Agents
挑战与局限
图片来源：https://hamel.dev/blog/posts/prompt/
•抽象会让你离
底层系统细节更远，所以务必
弄清楚表象之下发生了什么。
•构建复杂 AI 系统时，要定位
失败来自哪里并不容易。务必
去查看调用轨迹（trace）！
•在框架之上构建会引入
依赖，还要指望外部库
得到持续维护。

CS329Z: Engineering AI Agents
回顾
•通过 构建 -> 运行 -> 评测 -> 改进 来工程化智能体。
工程过程是一个循环！
•从简单开始，为新增的复杂度给出充分理由。
•为失败与恢复而设计。
•用证据和评测来评估质量、成本与延迟。
•完全理解你的系统是如何工作的。

CS329Z: Engineering AI Agents
总结
“工程化”智能体？　工作流　智能体 harness　编排　最佳实践

CS329Z: Engineering AI Agents
总结
•何谓“工程化”智能体？
•工作流与程序框架（DSPy、LangGraph）
•开源智能体 harness
•编排与遥测（Temporal）
•最佳实践与挑战
