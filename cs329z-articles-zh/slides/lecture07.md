---
title: "智能体记忆架构"
title_en: "Agent Memory Architectures"
source: https://web.stanford.edu/class/cs329z/slides/lecture07.pdf
date: 2026-10-14
pages: 103
crawled: 2026-12-10
translated: 2026-12-23
---

# 智能体记忆架构（Agent Memory Architectures）

> PDF 讲义文本抽取：[lecture07.pdf](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf) · Stanford CS329Z

智能体记忆架构
Diyi Yang、Michael Ryan、John Yang
CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
课程通知
•Laude Institute 通过与 AWS 的合作
又为每个人额外提供了 200 美元 Amazon 额度！
•获取方式的详细信息将于近期发送。
•HW1 于 10 月 30 日截止（还剩 2 周零 2 天！）

CS329Z: Engineering AI Agents
…
图片来源：https://andonlabs.com/blog/ai-bosses-2

CS329Z: Engineering AI Agents 图片来源：https://x.com/summeryue0/status/2025774069124399363
“也检查一下这个收件箱，并建议你会把哪些邮件
归档或删除，在我告诉你之前不要采取行动。”

CS329Z: Engineering AI Agents
记忆对于长时间运行、
多会话的智能体至关重要。
今天我们将介绍智能体记忆的类型，
以及几种具体的
智能体记忆架构。

CS329Z: Engineering AI Agents
学习目标
•认识到记忆在多会话/面向用户的
智能体系统中的重要性。
•能够根据设计模式区分不同的
智能体记忆架构。
•识别智能体记忆面临的开放挑战。

CS329Z: Engineering AI Agents
本讲概览
•为什么要引入智能体记忆（5 分钟）
•回顾：智能体记忆的类型（10 分钟）
•智能体记忆架构（35 分钟）
•评测智能体记忆（15 分钟）
•挑战与开放问题（10 分钟）

CS329Z: Engineering AI Agents
引入智能体记忆的动机
动机　记忆类型　架构　评测　挑战

CS329Z: Engineering AI Agents
没有记忆的问题
•流程丢失：每次你
都需要重新教智能体这个任务。
•知识丢失：重要事实、
规则和偏好可能会在
会话之间丢失。
•进度丢失：随着会话
越来越长，智能体可能忘记自己做过什么、
之前的目标、之前的指令等。

CS329Z: Engineering AI Agents
智能体记忆的益处
•个性化：智能体可以学习你的
个人偏好。
•从经验中学习：智能体可以在
一个会话中学会技能，
并在之后应用。
•有状态性：你可以在新对话中
从上次中断的地方继续（例如
“把我们之前一直在做的
那份提案再打开”）

CS329Z: Engineering AI Agents
个性化：示例 [Jiang et al., 2025]
图片来源：https://arxiv.org/pdf/2504.14225v2#page=2

CS329Z: Engineering AI Agents
从经验中学习：示例 [Wang et al., 2024]
图片来源：https://arxiv.org/pdf/2409.07429

CS329Z: Engineering AI Agents
有状态性：示例 [Du et al., 2025]
图片来源：https://arxiv.org/pdf/2505.20231v2#page=1

CS329Z: Engineering AI Agents
智能体记忆的类型
动机　记忆类型　架构　评测　挑战

CS329Z: Engineering AI Agents
语言智能体的
认知架构（CoALA）
[Sumers et al., 2024]

CS329Z: Engineering AI Agents
CoALA [Sumers et al., 2024]
图片来源：https://arxiv.org/pdf/2309.02427

CS329Z: Engineering AI Agents
工作记忆
图片来源：https://www.anthropic.com/engineering/building-effective-agents
•通常就是上下文窗口（Context Window）。
•智能体当前所看到
并进行推理的内容
•包括观察、目标、用户
输入和内部推理。

CS329Z: Engineering AI Agents
情景记忆
图片来源：https://arxiv.org/pdf/2304.03442
•智能体过去行为
的序列（轨迹）
•在聊天机器人中，这是所有
先前对话的存储。
•通常是所发生内容的
原始日志。

CS329Z: Engineering AI Agents
语义记忆
图片来源：https://openai.com/index/memory-and-
new-controls-for-chatgpt/
•存储关于世界的事实。
•关于用户的细节、
偏好、一般知识
等也都属于
语义记忆。
•这就是人们通常所认为的
聊天机器人记忆。

CS329Z: Engineering AI Agents 图片来源：https://platform.claude.com/cookbook/skills-
notebooks-01-skills-introduction
程序性记忆
•一组可以应用于工作记忆、
用于决定智能体行为的
规则。
•本质上就是智能体的技能。
•关于“如何（HOW）”完成
任务的知识。

CS329Z: Engineering AI Agents
参数化记忆 vs 上下文记忆
参数化　上下文
•内置于模型权重中
•语义：预训练知识
•程序性：指令遵循
•情景：不适用
•可以通过微调增加更多
知识或技能。
•添加到模型上下文中
•语义：检索到的事实
•程序性：检索到的技能
•情景：检索到的对话
•由上下文管理器管理，
以调取合适的记忆。

CS329Z: Engineering AI Agents
回顾
表格来源：CS329Z 第 1 讲

CS329Z: Engineering AI Agents
智能体记忆架构
动机　记忆类型　架构　评测　挑战

CS329Z: Engineering AI Agents
关键问题：What、When、How？
•什么内容会被存入记忆/从记忆中检索？
•我们何时触发记忆的存储/检索？
•我们如何存储记忆/从记忆中检索？
•事实（具体与一般）、流程、对话进展、……
•智能体工具（按需）、后台工作进程、事件驱动、……
•文件系统、数据库（检索）、知识图谱、……

CS329Z: Engineering AI Agents
如何做：三大记忆系统
•在记忆系统底层，我们需要某种方式把信息
存取到磁盘上。
•三种最常见的方案是：文件系统、数据库和
知识图谱。

CS329Z: Engineering AI Agents
记忆系统：文件系统
图片来源：https://www.langchain.com/blog/
how-we-built-agent-builders-memory-system
•每条记忆都是一个文件。
•可以让智能体
管理它自己的记忆。
•默认就带有
层级结构。
•Grep、ls 和其他
bash 命令就是
记忆工具。

CS329Z: Engineering AI Agents
记忆系统：数据库
•可以构建一个向量数据库并
从中检索记忆。
•如果想在元数据上做搜索，
使用 SQLite 数据库
也很常见。
•精确词项查找可以使用
BM25。
•回顾我们的 RAG 那一讲！

CS329Z: Engineering AI Agents
记忆系统：知识图谱 [Rasmussen et al., 2025]
图片来源：https://blog.dailydoseofds.com/p/
hands-on-build-an-ai-agent-with-human
图片来源：https://www.getzep.com/
Zep

CS329Z: Engineering AI Agents
模式概览
•从经验中学习流程：回忆过去成功的
轨迹。
•分层记忆层级：组织长期和短期
记忆。
•反思式记忆巩固：在存储记忆之前
先对其进行反思。
•记忆维护：清理并删除/更新旧记忆。

CS329Z: Engineering AI Agents
模式 1：从经验中学习
流程

CS329Z: Engineering AI Agents
Voyager [Wang et al., 2023]
图片来源：https://arxiv.org/pdf/2305.16291

CS329Z: Engineering AI Agents
Voyager 技能库
图片来源：https://arxiv.org/pdf/2305.16291

CS329Z: Engineering AI Agents
Voyager 技能库
图片来源：https://arxiv.org/pdf/2305.16291
技能库使 Voyager 能在 102 次 prompt 迭代内制作出
钻石工具。没有技能库时这一目标从未实现过。

CS329Z: Engineering AI Agents
Voyager 技能库
图片来源：https://arxiv.org/pdf/2305.16291

CS329Z: Engineering AI Agents
Agent Workflow Memory (AWM) [Wang et al., 2024]
图片来源：https://arxiv.org/pdf/2409.07429

CS329Z: Engineering AI Agents
AWM 归纳“工作流”
图片来源：https://arxiv.org/pdf/2409.07429

CS329Z: Engineering AI Agents
AWM 的“工作流”
图片来源：https://arxiv.org/pdf/2409.07429
这些工作流会在求解任务时作为上下文包含在系统提示词中。

CS329Z: Engineering AI Agents
AWM 结果
图片来源：https://arxiv.org/pdf/2409.07429

CS329Z: Engineering AI Agents
技能文件
图片来源：https://platform.claude.com/cookbook/skills-
notebooks-01-skills-introduction

CS329Z: Engineering AI Agents
技能文件
图片来源：https://platform.claude.com/docs/en/agents-
and-tools/agent-skills/overview

CS329Z: Engineering AI Agents
局限
•这些程序性记忆存储
对动态环境并不鲁棒。
[Cao et al., 2026]
•技能文件是面向用户的通用
智能体的常见解决方案
（也可以更新）。
???

CS329Z: Engineering AI Agents
模式 2：分层记忆
层级

CS329Z: Engineering AI Agents
MemGPT [Packer et al., 2024]
图片来源：https://arxiv.org/pdf/2310.08560
关键洞察：给 LLM 管理其自身记忆的工具

CS329Z: Engineering AI Agents
MemGPT [Packer et al., 2024]
图片来源：https://arxiv.org/pdf/2310.08560
关键洞察：给 LLM 管理其自身记忆的工具
向量数据库　字符串/日期查找
消息遵循 FIFO

CS329Z: Engineering AI Agents
记忆函数：写入/替换
图片来源：https://arxiv.org/pdf/2310.08560
工作上下文写入　工作上下文替换
归档记忆有类似的工具，但回忆记忆没有。

CS329Z: Engineering AI Agents
记忆函数：搜索
图片来源：https://arxiv.org/pdf/2310.08560
回忆存储　归档存储
工作记忆无需搜索，因为它就在上下文中。

CS329Z: Engineering AI Agents
MemGPT 结果
幻灯片来源：CS224N

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2506.06326
Memory OS [Kang et al., 2025]

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2506.06326
Memory OS [Kang et al., 2025]
短期
记忆
中期
记忆
长期
人格记忆

CS329Z: Engineering AI Agents
模式 3：反思式
记忆巩固

CS329Z: Engineering AI Agents
回顾：Reflexion [Shinn et al., 2023]
图片来源：https://arxiv.org/pdf/2303.11366

CS329Z: Engineering AI Agents
回顾：反思的重要性
图片来源：https://arxiv.org/pdf/2303.11366

CS329Z: Engineering AI Agents
Generative Agents [Park et al., 2023]
图片来源：https://arxiv.org/pdf/2304.03442

CS329Z: Engineering AI Agents
Generative Agents [Park et al., 2023]
图片来源：https://arxiv.org/pdf/2304.03442

CS329Z: Engineering AI Agents
Generative Agents [Park et al., 2023]
图片来源：https://arxiv.org/pdf/2304.03442

CS329Z: Engineering AI Agents
Generative Agents [Park et al., 2023]
图片来源：https://arxiv.org/pdf/2304.03442

CS329Z: Engineering AI Agents
模式 4：记忆维护

CS329Z: Engineering AI Agents
Sleep Time Compute [Lin et al., 2025]
图片来源：https://arxiv.org/pdf/2504.13171

CS329Z: Engineering AI Agents
Sleep Time Compute [Lin et al., 2025]
图片来源：https://www.letta.com/blog/sleep-time-compute/

CS329Z: Engineering AI Agents
Sleep Time Compute [Lin et al., 2025]
图片来源：https://arxiv.org/pdf/2504.13171

CS329Z: Engineering AI Agents
A-Mem: Agentic Memory for LLM Agents [Xu et al., 2025]
图片来源：https://arxiv.org/pdf/2502.12110
关键思想：专门构建一个用于记忆管理的智能体

CS329Z: Engineering AI Agents
A-Mem: Agentic Memory for LLM Agents [Xu et al., 2025]
图片来源：https://arxiv.org/pdf/2502.12110

CS329Z: Engineering AI Agents
Mem0 [Chhikara et al., 2025]
图片来源：https://arxiv.org/pdf/2504.19413

CS329Z: Engineering AI Agents
Mem0 [Chhikara et al., 2025]
图片来源：https://arxiv.org/pdf/2504.19413
一个后台记忆工作流会检测冲突并自动更新记忆。
四种用于解决冲突的记忆操作：ADD、UPDATE、DELETE 和 NOOP

CS329Z: Engineering AI Agents
回顾

CS329Z: Engineering AI Agents
回顾

CS329Z: Engineering AI Agents
评测智能体记忆
动机　记忆类型　架构　评测　挑战

CS329Z: Engineering AI Agents
理想特性
•真实：记忆源（haystack）和
查询都应反映真实场景。
•长上下文：无需在短对话上
对记忆做基准评测。
•有挑战性：如果基准太容易，就无法
区分各系统的失败。
•可验证：我们应当能知道系统
在任务上何时成功或失败。

CS329Z: Engineering AI Agents
概览
•LoCoMo：在许多由智能体扮演用户的
长模拟对话上进行的多任务基准。
•PersonaMem：在许多偏好不断演化的模拟用户对话上
进行基于个人偏好的多选题测试。
•LongMemEval-v2：用多样化的人工编写查询
回忆 Web 智能体轨迹细节。
•MemoryArena：带有渐进构建子任务的
多任务可验证完成基准。

CS329Z: Engineering AI Agents
LoCoMo [Maharana et al., 2024]
Evaluating Very Long-Term Conversational Memory of LLM Agents

CS329Z: Engineering AI Agents
LoCoMo [Maharana et al., 2024]
图片来源：https://aclanthology.org/2024.acl-long.747.pdf

CS329Z: Engineering AI Agents
构建 LoCoMo
图片来源：https://aclanthology.org/2024.acl-long.747.pdf
使用“生成式智能体
（Generative Agents）”架构。

CS329Z: Engineering AI Agents
LoCoMo RAG 结果
图片来源：https://aclanthology.org/2024.acl-long.747.pdf
即便模型拿到了正确的记忆，也未必总能加以利用。

CS329Z: Engineering AI Agents
LoCoMo 的特性
•真实：用户之间的模拟对话并不完全是我们
关心的智能体检索对象。
•长上下文：每段对话 16.6k token
•有挑战性：多任务、对抗性
•可验证：问答有标准答案
🟨
🟨
✅
✅
人们会有多次对话，且偏好会随时间变化
我们可以改为模拟与助手智能体的对话，而不是用户之间的对话
➡

CS329Z: Engineering AI Agents
PersonaMem [Jiang et al., 2025]

CS329Z: Engineering AI Agents
PersonaMem [Jiang et al., 2025]
图片来源：https://arxiv.org/pdf/2504.14225

CS329Z: Engineering AI Agents
PersonaMem [Jiang et al., 2025]
图片来源：https://arxiv.org/pdf/2504.14225

CS329Z: Engineering AI Agents
PersonaMem [Jiang et al., 2025]

CS329Z: Engineering AI Agents
PersonaMem [Jiang et al., 2025]
图片来源：https://arxiv.org/pdf/2504.14225
记忆/RAG 至关重要，而 Mem0 有助于处理偏好演化和近期偏好

CS329Z: Engineering AI Agents
PersonaMem 的特性
•真实：用户与智能体之间的模拟对话更好，但
选择题并不能真实反映智能体
实际需要使用这些信息的方式。
•长上下文：单段对话最多接近 1M token
•有挑战性：带干扰项的多选题
•可验证：多选题有标准答案
🟨
🟨
✅
✅
如果我们能对智能体轨迹而不仅仅是对话
拥有记忆呢？
 ➡

CS329Z: Engineering AI Agents
LongMemEval-v2 [Wu et al., 2026]

CS329Z: Engineering AI Agents
LongMemEval-v2 [Wu et al., 2026]
图片来源：https://arxiv.org/pdf/2605.12493

CS329Z: Engineering AI Agents
LongMemEval-v2 [Wu et al., 2026]
图片来源：https://arxiv.org/pdf/2605.12493

CS329Z: Engineering AI Agents
LongMemEval-v2 的构建
图片来源：https://arxiv.org/pdf/2605.12493
•在四个 WebArena 环境上用 Codex
（GPT-5.2 和
GPT-5-mini）获取 rollouts。
•人工筛选覆盖 5 个类别的
问题。
•确保只有少数几条轨迹
能回答该问题。
•生成 haystack（100-500 条
不包含答案的轨迹）

CS329Z: Engineering AI Agents
LongMemEval-v2 结果
图片来源：https://arxiv.org/pdf/2605.12493
基于文件系统的记忆，使用 GPT-5.4-mini基于检索的记忆，使用 Qwen3.5 9B
文件系统记忆在这里胜过检索，不过更好的模型也是一种优势

CS329Z: Engineering AI Agents
LongMemEval-v2 的特性
•真实：智能体轨迹对智能体而言更真实，但
仍是在就旧观察提出选择题
•长上下文：轨迹中有数亿 token
•有挑战性：巨大 haystack 中只有少数轨迹包含答案
•可验证：多选题有标准答案
🟨
✅
✅
我们能否测试智能体求解真实/多样问题的能力，
而不是做选择题？
 ➡
✅

CS329Z: Engineering AI Agents
MemoryArena [He et al., 2026]

CS329Z: Engineering AI Agents
MemoryArena [He et al., 2026]
图片来源：https://arxiv.org/pdf/2602.16313

CS329Z: Engineering AI Agents
MemoryArena [He et al., 2026]
图片来源：https://arxiv.org/pdf/2602.16313

CS329Z: Engineering AI Agents
MemoryArena [He et al., 2026]
图片来源：https://arxiv.org/pdf/2602.16313

CS329Z: Engineering AI Agents
MemoryArena [He et al., 2026]
图片来源：https://arxiv.org/pdf/2602.16313
记忆控制器
是这里*最弱的*
方法。
提升空间很大！
由于这是一个真实且
复杂的任务，失败
不能完全
归因于记忆。

CS329Z: Engineering AI Agents
MemoryArena 的特性
•真实：四个不同的真实评测环境。
•长上下文：轨迹中有数十万 token。
•有挑战性：在许多构建约束下求解真实任务。
•可验证：对解的约束是可验证的。
✅
✅
✅
✅

CS329Z: Engineering AI Agents
回顾

CS329Z: Engineering AI Agents
回顾好的智能体记忆评测应当是真实的、长上下文的、有挑战性且可验证的。
图片来源：https://arxiv.org/pdf/2605.12493
这些都是流行且相当不错的例子！

CS329Z: Engineering AI Agents
挑战与开放问题
动机　记忆类型　架构　评测　挑战

CS329Z: Engineering AI Agents
挑战与开放问题
•选择记住什么、忘记什么：记忆创建时，
其未来相关性是未知的。
•信任、隐私与用户控制：记忆是智能体的一个攻击向量。
此外，用户记忆有重要的隐私影响。
•正确使用记忆：许多过度个性化的实例
源于对记忆的误用。

CS329Z: Engineering AI Agents
选择记住什么、忘记什么
•记忆创建时，
其未来相关性未知。
•保留一切会增加
检索、上下文和
维护成本。
•遗忘可能会移除有用的
证据或未解决的
承诺。
[Ma et al., 2026]
记忆还是玩笑？？？该记住哪个方面？

CS329Z: Engineering AI Agents
信任、隐私与用户控制 [Chen et al., 2024]
有可能触发模型
依据被投毒的
程序性记忆
采取
危险行为。
图片来源：https://arxiv.org/pdf/2407.12784

CS329Z: Engineering AI Agents
信任、隐私与用户控制 [Shao et al., 2025]
智能体在并不完全
理解你希望
保密的内容的
情况下与世界交互。
带着记忆这样做
可能会暴露
个人细节。
图片来源：https://arxiv.org/pdf/2409.00138

CS329Z: Engineering AI Agents
正确使用记忆 [Hu et al., 2026]
•LLM 有时过于急切地
使用上下文中的内容。
•这可以通过更好的
检索或更好地
训练 LLM 忽略
不重要的上下文来解决，
但两者都尚未完全解决。
•有些用户比其他用户
更喜欢个性化。
图片来源：https://arxiv.org/pdf/2601.13722v2#page=33

CS329Z: Engineering AI Agents
总结
动机　记忆类型　架构　评测　挑战

CS329Z: Engineering AI Agents
总结
•为什么要引入智能体记忆
•智能体记忆的类型
•智能体记忆架构
•评测智能体记忆
•挑战与开放问题

CS329Z: Engineering AI Agents
我们下周一见，届时将讲多智能体
系统！
