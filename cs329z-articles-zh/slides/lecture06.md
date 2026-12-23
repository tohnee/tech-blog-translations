---
title: "智能体设计模式与脚手架"
title_en: "Agent Design Patterns & Scaffolds"
source: https://web.stanford.edu/class/cs329z/slides/lecture06.pdf
date: 2026-10-12
pages: 86
crawled: 2026-12-10
translated: 2026-12-23
---

# 智能体设计模式与脚手架（Agent Design Patterns & Scaffolds）

> PDF 讲义文本抽取：[lecture06.pdf](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf) · Stanford CS329Z

智能体设计模式与脚手架
Diyi Yang、Michael Ryan、John Yang
CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
课程通知
•Google 额度申请请尽快提交。如果还没有做，
今天就做！详情见 Ed。
•请留意 ICLR 投稿格式。对这份提案我们会
基本从宽处理，但中期/最终报告将严格执行。
•Homework 1 于 10 月 30 日（周五）截止。
•中期演示于 11 月 4 日截止，报告于 11 月 6 日截止。

CS329Z: Engineering AI Agents
 图片来源：https://refactoring.guru/design-patterns/singleton

CS329Z: Engineering AI Agents
Martin Fowler——《Patterns of Enterprise Application Architecture》的作者
“模式是半成品——意思是
你总得自己完成收尾，
并使其适应你自己的环境。”

CS329Z: Engineering AI Agents
在构建智能体系统时，
你必须做出许多设计决策。
今天我们将介绍设计模式。
实践中你会对自己的
解决方案做出定制。

CS329Z: Engineering AI Agents
学习目标
•定义工作流与智能体的常见设计模式。
•比较和对比不同的智能体上下文
管理设计模式。
•分析生产级智能体 harness 中
存在的设计决策（例如 Pi）

CS329Z: Engineering AI Agents
本讲概览
•回顾：工作流 vs 智能体（5 分钟）
•工作流设计模式（15 分钟）
•智能体设计模式：推理/行动（20 分钟）
•智能体设计模式：上下文（20 分钟）
•案例研究：Pi（10 分钟）

CS329Z: Engineering AI Agents
回顾：工作流与智能体
工作流 vs 智能体　工作流设计　推理设计　上下文设计　案例研究

CS329Z: Engineering AI Agents
控制流在哪里？
模型工作流或
复合 AI 系统
智能体
更大系统中的
一个
小组成部分
逻辑与
编排
位于
程序之中
控制流
是 AI 模型的
职责
GPT-6 Sol
Claude Fable 5.1
例）
邮件分类器
新闻流摘要器
例）
客服
智能体
编码智能体
例）

CS329Z: Engineering AI Agents
控制流在哪里？
图片来源：https://www.langchain.com/blog/how-to-
think-about-agent-frameworks
•工作流比智能体更可预测，
因为控制流
位于程序逻辑中。
•智能体比工作流适应性/灵活性更强，
因为控制流
由 LLM 的决策决定。

CS329Z: Engineering AI Agents
工作流 vs 智能体（示例）

CS329Z: Engineering AI Agents
工作流 vs 智能体
工作流　智能体
控制流　代码　LLM
适应性　固定的（程序化）分支、
路由与循环
根据观察选择
下一步
最适合　有清晰、可重复
结构的任务
需要探索和灵活
决策的任务
示例　对客服工单分类 -> 检索
政策 -> 起草自动回复
使用工具调查/解决
客服工单问题。
真实系统常常组合工作流与智能体。

CS329Z: Engineering AI Agents
工作流设计模式
工作流 vs 智能体　工作流设计　推理设计　上下文设计　案例研究

CS329Z: Engineering AI Agents
Anthropic 工作流分类法https://www.anthropic.com/engineering/building-effective-agents

CS329Z: Engineering AI Agents
工作流设计模式
•提示词链（Prompt Chaining）：把问题分解为更小的步骤。
•路由（Routing）：把任务路由到合适的 LLM。
•并行化（Parallelization）：把工作分配到多个线程。
•编排者–工作者（Orchestrator-Workers）：识别子任务并派发工作者去完成它们。
•评估者–优化器（Evaluator-Optimizer）：生成输出、批评或回应，并对该
输出进行迭代。

CS329Z: Engineering AI Agents
提示词链（Prompt Chaining）
图片来源：https://www.anthropic.com/engineering/building-effective-agents
•把更大的任务分解为一系列更小的步骤
•以延迟换准确性
•当任务复杂且能从分解中受益时很有用

CS329Z: Engineering AI Agents 图片来源：https://www.anthropic.com/engineering/building-effective-agents
•对输入分类并路由到合适的 LLM（可以在
模型或提示词上变化以处理不同情况）
•当一个复杂任务有多个类别、适合
用不同方式处理时很有帮助
•也可用来省钱/省时（简单情况用更弱的模型）
路由（Routing）

CS329Z: Engineering AI Agents 图片来源：https://www.anthropic.com/engineering/building-effective-agents
•分区（Sectioning）：拆分并行且相互独立的工作（例如在处理某个查询的
同时把它标记为安全/不安全）
•投票（Voting）：一种推理时扩展，即对同一输入处理多次，
由聚合器做出最终结论
•让每次调用都能专注于单个方面
并行化（Parallelization）

CS329Z: Engineering AI Agents 图片来源：https://www.anthropic.com/engineering/building-effective-agents
•由一个 LLM 动态分解任务并委派给工作者 LLM
•当难以预先判断所需子任务的
性质和数量时很有用
•与并行化类似，但这里的子任务是
动态创建的。
编排者–工作者（Orchestrator-Workers）

CS329Z: Engineering AI Agents 图片来源：https://www.anthropic.com/engineering/building-effective-agents
•一个 LLM 生成回复，另一个在循环中提供评估
和反馈。
•两个必要条件：(1) 清晰、可表达的反馈，(2) 存在
能给出这种反馈的 LLM。
•同样重要的是，生成器能够基于反馈改进。
评估者–优化器（Evaluator-Optimizer）

CS329Z: Engineering AI Agents
工作流模式的组合真实系统是这些基本模式的组合。

CS329Z: Engineering AI Agents 图片来源：https://github.com/stanford-oval/storm/tree/NAACL-2024-code-backup
示例：STORM

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2402.14207
示例：STORM

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2402.14207
示例：STORM
近似“评估者–优化器”
提示词链　并行化
编排者–工作者*
*在本例中这接近于并行化

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2402.14207
示例：STORM

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2409.15254
Archon: An Architecture Search Framework for
Inference-Time Techniques

CS329Z: Engineering AI Agents 表格来源：https://arxiv.org/pdf/2409.15254
Archon
output

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2409.15254
Archon

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2409.15254
Archon

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2409.15254
回顾
•工作流比智能体更容易复现和
调试
•我们讲了五种常见的工作流模式：
提示词链、路由、并行化、
编排者–工作者和
评估者–优化器
•实践中真实的工作流往往是单个组件
的更大组合

CS329Z: Engineering AI Agents
智能体设计模式：
推理/行动
工作流 vs 智能体　工作流设计　推理设计　上下文设计　案例研究

CS329Z: Engineering AI Agents
智能体
图片来源：https://www.anthropic.com/engineering/building-effective-agents
除了工具本身，我们还
需要设计 LLM *如何*推理
并与环境交互。

CS329Z: Engineering AI Agents
ReAct（2023）关键洞察：行动之前先推理

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2210.03629
ReAct：推理 + 行动

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2210.03629
ReAct：面向智能体的微调
有趣的是，原论文发现需要微调才能获得最佳性能。
如今在后训练阶段微调模型以充当智能体已是常规做法。

CS329Z: Engineering AI Agents 表格来源：https://arxiv.org/pdf/2210.03629
ReAct：推理的重要性
•在行动之前
先推理是有用的。
•在行动之前加入思考
如今仍然非常普遍。

CS329Z: Engineering AI Agents
Reflexion（2023）关键洞察：自我反思很有用

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2303.11366
Reflexion：算法
关键洞察：把评测/反思转化为执行 LLM 的“记忆”（上下文）。

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2303.11366
Reflexion：示例轨迹

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2303.11366
Reflexion
Reflexion 随尝试次数提升准确率
 起作用的是 LLM 的反思，
而不只是过去的轨迹

CS329Z: Engineering AI Agents 表格来源：https://arxiv.org/pdf/2310.01798
自我反思的局限
•让 LLM 评估
自己的回复会导致
性能下降。
•Reflexion 通过使用
外部环境反馈绕开了这一点。
•这一发现早于推理模型，
后者在推理过程中展现了
令人印象深刻的
自我纠正能力。
•如今，自我反思通常内建
在 LLM 推理本身之中，而不是
被显式地强制执行。

CS329Z: Engineering AI Agents 表格来源：https://arxiv.org/pdf/2310.01798
CRITIC (2024)
给验证器加上外部工具很有用！（打造一个智能体化的验证器）

CS329Z: Engineering AI Agents
CodeAct（2024）关键洞察：代码是动作的正确形态

CS329Z: Engineering AI Agents
图片来源：https://arxiv.org/pdf/2402.01030
JSON 动作
Instruction:
Determine the most
cost-effective country
to purchase the
smartphone model
“CodeAct1”.  The
countries to consider
are the USA, Japan,
Germany, and India.

CS329Z: Engineering AI Agents
图片来源：https://arxiv.org/pdf/2402.01030
代码动作
Instruction:
Determine the most
cost-effective country
to purchase the
smartphone model
“CodeAct 1”.  The
countries to consider
are the USA, Japan,
Germany, and India.
 Japan 904.0
“CodeAct 1”, country)

CS329Z: Engineering AI Agents
CodeAct：更准确也更高效
图片来源：https://arxiv.org/pdf/2402.01030
以代码作为动作有更高的成功率，且能用更少的轮次完成任务。

CS329Z: Engineering AI Agents
先规划后执行关键洞察：规划能把智能体动作的执行重新变回工作流

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2305.18323
ReWOO: Reasoning WithOut Observation (2023)

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2305.18323
ReWOO
先规划后执行能以更少的 token 实现更高的准确率

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2312.04511
LLMCompiler (2024)
与 ReWOO 的差异：
并行执行与动态重规划

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2312.04511
LLMCompiler

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2312.04511
LLMCompiler

CS329Z: Engineering AI Agents
回顾

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2409.15254
回顾
•ReAct：先推理后行动是有用的。
•Reflexion：如今自我反思已融入
推理之中。
•CodeAct：代码是动作的
好形态。
•ReWOO/LLMCompiler：如今工作流编译
主要通过并行工具调用完成。
规划仍然重要。
•有时工作流仍被用于
“子智能体”编排。

CS329Z: Engineering AI Agents
智能体设计模式：
上下文管理
工作流 vs 智能体　工作流设计　推理设计　上下文设计　案例研究

CS329Z: Engineering AI Agents
智能体：上下文
图片来源：https://www.anthropic.com/engineering/building-effective-agents
上下文
管理器

CS329Z: Engineering AI Agents
上下文工程
图片来源：https://www.anthropic.com/engineering/
effective-context-engineering-for-ai-agents

CS329Z: Engineering AI Agents
 图片来源：https://github.com/gkamradt/needle-in-a-haystack

CS329Z: Engineering AI Agents 图片来源：https://github.com/gkamradt/needle-in-a-haystack
上下文工程：原则
聚焦上下文　保持连续性
•只把当前任务所需的
内容保留在上下文
窗口中。
•完整的历史并不需要
都放进上下文。
•过量的信息就是上下文
膨胀。
•操控上下文以
保留需求、目标、
约束、进度等。
•实践上，这也意味着
保留 KV Cache

CS329Z: Engineering AI Agents
上下文管理模式

CS329Z: Engineering AI Agents
上下文模式概览
•持久事件日志：从系统事件重建上下文
•记忆卸载：把知识存入记忆以便剪枝
•压缩（Compaction）：把先前的上下文总结为压缩的描述
•观察掩码：隐藏/截断工具调用的旧输出
•上下文隔离：用子智能体处理特定任务，只在上下文中
包含当前任务真正需要的内容。

CS329Z: Engineering AI Agents
持久事件日志：OpenHands
图片来源：https://arxiv.org/pdf/2407.16741v3

CS329Z: Engineering AI Agents 图片来源：https://docs.openhands.dev/sdk/arch/events
•即便必须更改 LLM 输入，一切也都会按实际发生的样子保留。事件日志历史可以
是不可变的（仅追加）。
•每次调用 LLM 时，输入都从事件日志重建。
•事件日志还让外部观察者可以通过 hooks 监控
系统状态。
持久事件日志：OpenHands

CS329Z: Engineering AI Agents
记忆卸载：MemGPT
把东西存入记忆或文件可以释放部分上下文以便剪枝
图片来源：https://arxiv.org/pdf/2310.08560

CS329Z: Engineering AI Agents
压缩（Compaction）
•让 LLM 总结先前的
推理、动作、观察
实例。
•把历史压缩成更少的
token。
•让压缩本身做成智能体式的
也会有帮助。

CS329Z: Engineering AI Agents
观察掩码
图片来源：https://arxiv.org/pdf/2508.21433v3

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2508.21433v3
观察掩码
•与其让 LLM 把上下文压缩成
摘要，也可以把旧的
观察拿出来
截断。
•对编码智能体尤其有用，
因为它们的观察
可能相当长。

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2508.21433v3
观察掩码

CS329Z: Engineering AI Agents
上下文隔离
图片来源：https://www.langchain.com/blog/context-engineering-for-agents

CS329Z: Engineering AI Agents
上下文隔离：渐进式披露
图片来源：https://www.anthropic.com/engineering/
equipping-agents-for-the-real-world-with-agent-skills
你不需要把所有工具
和上下文都放进初始
提示词，可以之后
按需逐步披露
（例如技能文件）

CS329Z: Engineering AI Agents
上下文管理
注意：这些策略都是兼容的。你可以
先把知识卸载到记忆，再压缩
上下文。你也可以既用事件日志构建
上下文，又截断观察。真实系统
是这些策略中许多个或全部的组合。

CS329Z: Engineering AI Agents
回顾

CS329Z: Engineering AI Agents
上下文管理分类法
图片来源：https://www.langchain.com/blog/context-engineering-for-agents

CS329Z: Engineering AI Agents
上下文管理分类法
图片来源：https://www.langchain.com/blog/context-engineering-for-agents
本周三　下周一

CS329Z: Engineering AI Agents 图片来源：https://www.anthropic.com/engineering/building-effective-agents
回顾
•事件日志、记忆、压缩、
观察掩码和上下文隔离
构成了上下文管理的
几个关键设计模式。
•真实系统组合这些模式
来管理上下文。
•上下文工程由两条核心原则驱动：
保持上下文聚焦并
保持连续性。

CS329Z: Engineering AI Agents
案例研究：Pi
工作流 vs 智能体　工作流设计　推理设计　上下文设计　案例研究

CS329Z: Engineering AI Agents
Pi：极简智能体 harness

CS329Z: Engineering AI Agents
Pi 的设计哲学
“Pi 是一个极简的智能体 harness。让 Pi 适应你的工作流，而不是反过来。”
Pi 是一个极其基础的 harness，人们在它之上构建了大量扩展，
以补齐其他主流 harness 的全部功能。
Pi 缺少的东西：
•没有子智能体
•没有权限检查
•没有计划模式
•没有智能体待办清单
•没有后台 bash

CS329Z: Engineering AI Agents
Pi 的工具
•默认只启用了 read、bash、
edit 和 write
这几个工具。
•极少的工具冗余。
•所有其他工具
都是 bash 的子集。
图片来源：https://pi.dev/docs/latest/cli#tools

CS329Z: Engineering AI Agents
Pi 的智能体循环
Pi 采用 ReAct 式循环：在执行 JSON 工具调用前先推理。
上下文构建为一棵树，你可以回到之前的分支继续
对话的另一条线索。

CS329Z: Engineering AI Agents
Pi 的上下文管理
图片来源：https://pi.dev/docs/latest/compaction
1. 事件日志到 LLM 输入的转换
2. 通过技能文件渐进式披露
3. 压缩（Compaction）

CS329Z: Engineering AI Agents
Pi 的安全性
Pi 以与所属进程相同的权限运行，并且
没有请求许可的弹窗，所以可以认为
它始终处于无保护的自动模式。

CS329Z: Engineering AI Agents
回顾
•Pi 被设计为极简 harness。
•社区已经构建了若干扩展。
•默认工具是 bash、read、write 和
edit。
•Pi 是 ReAct 式智能体。
•上下文通过事件日志、
渐进式披露和压缩来管理。
•Pi 没有内置防护。

CS329Z: Engineering AI Agents
总结
工作流 vs 智能体　工作流设计　推理设计　上下文设计　案例研究

CS329Z: Engineering AI Agents
总结
•回顾：工作流 vs 智能体
•工作流设计模式
•智能体设计模式：推理/行动
•智能体设计模式：上下文
•案例研究：Pi

CS329Z: Engineering AI Agents
记得周三来上课，
我们要讲记忆！
