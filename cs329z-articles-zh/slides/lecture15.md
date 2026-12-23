---
title: "LLM-as-Judge 与评测基础设施"
title_en: "LLM-as-Judge & Evaluation Infrastructure"
source: https://web.stanford.edu/class/cs329z/slides/lecture15.pdf
date: 2026-11-11
pages: 88
crawled: 2026-12-10
translated: 2026-12-23
---

# LLM-as-Judge 与评测基础设施（LLM-as-Judge & Evaluation Infrastructure）

> PDF 讲义文本抽取：[lecture15.pdf](https://web.stanford.edu/class/cs329z/slides/lecture15.pdf) · Stanford CS329Z

CS329Z: Engineering AI Agents
CS 329Z:Engineering AI Agents
LLM-as-Judge 与
评测基础设施
Diyi Yang, Michael Ryan, John Yang

CS329Z: Engineering AI Agents
路线图
LLM-as-Judge 与评测基础设施
tl;dr：上一讲我们讨论了智能体基准相关的高层概念与最佳实践。这一讲
我们将深入校验（verification）的种种细节：
通用方法、其运作机制，以及如何确保可靠性与客观性。
● 偏差与校验裁判 [20 分钟]
● 处理非确定性 [5 分钟]
● 动机 [7 分钟]
● 评分器类型 [13 分钟]
● LM-as-a-Judge [35 分钟]

CS329Z: Engineering AI Agents
动机

CS329Z: Engineering AI Agents
动机
回顾上一讲：基准任务形式化的 3 个组成部分

CS329Z: Engineering AI Agents
动机
回顾上一讲：基准任务形式化的 3 个组成部分

CS329Z: Engineering AI Agents
动机
有哪些不同类型的校验技术？一种流行的技术是把预期行为
编码为单元测试形式的确定性检查。
查找事实
BrowseComp
修复 Bug
SWE-bench
下订单
Tau-bench
answer == gold pytest all pass order in orders.db?
用代码检查　用代码检查　用代码检查
但仅用代码检查就够了吗？

CS329Z: Engineering AI Agents
动机
但许多智能体任务并没有确定的、单一的解。
确定性、代码　抽象、判断
查找事实
BrowseComp
修复 Bug
SWE-bench　写一篇论文　更好的代码
可读性
制作一档出色的
电视节目
单元测试可能覆盖不到……
● 存在 2 个以上有效答案，超出参考答案之外
● 过程，而不仅是结果
● 质量，而不仅是正确性
● 部分得分，而不仅是通过/失败

CS329Z: Engineering AI Agents
动机
校准不当的评分器还可能人为压低或抬高基准分数。
真正例
假阴性：在 τ²-bench 上，
Claude Opus 4.5 找到了
一个评分器没有考虑到的
更优解。[A Blog]
假阳性：在 SWE-bench 中，
一些补丁通过了 F2P 测试，
却在未登记的 P2P 测试上失败
[Wang 2025]
True Negative
正确
错误
现实中，
解是否正确
按评分器的判断
正确　错误

CS329Z: Engineering AI Agents
动机
智能体是非确定性的。在同一任务的多次尝试中，有的尝试
会失败，有的会成功，我们该如何刻画这种方差？
假设你在某任务上运行智能体的 5 次 rollout / 试验，得到：❌
 ✅
 ❌
 ❌
 ✅
你该如何报告这一结果？
● 平均（40%）：传达每次尝试的预期成功率。
● 至少成功一次（是）：说明智能体究竟有没有能力解出该任务。
● 每次都解出（否）：说明你是否能信赖该智能体

CS329Z: Engineering AI Agents
动机
假设你把一个任务运行 5 次，得到：❌
 ✅
 ❌
 ❌
 ✅
你该如何报告这一结果？
● 平均（40%）：传达每次尝试的预期成功率。
⇒ 掩盖了：每次尝试是不是像抛硬币？还是任务要么全过要么全挂？
● 至少成功一次（是）：说明智能体究竟有没有能力解出该任务。
⇒ 掩盖了：运气和重试成本。如果无限制地重试 k 次呢？
● 每次都解出（否）：说明你是否能信赖该智能体
⇒ 掩盖了：差一点就成功的情形和潜在的基础设施故障。k 越大越趋近 0%。

CS329Z: Engineering AI Agents
动机
今天课程的每个部分都围绕几个关键问题展开，核心是如何为基准/任务
搭建可靠、公平的校验器（verifier）：
● 评分器类型：有哪些种类的评分器？各在什么时候用？
● LM-as-a-Judge：什么时候需要 LM-as-a-judge？如何搭建？
● 偏差与校验裁判：如何确保裁判结论可信？
● 处理非确定性：多次运行之间存在方差。我们
该如何刻画它？

CS329Z: Engineering AI Agents
评分器类型

CS329Z: Engineering AI Agents
评分器类型
视任务而定，在不同的成本考量下，不同评分器对任务产出物
进行有意义分析的效果各有高低。
　成本　速度　可靠性　灵活性　规模化　细腻度
代码　便宜　快　是　低　高　低
人工　昂贵　慢　部分　高　低　高
LM 裁判　中等　快　部分　高　高　高
这些评分器各自可以考察两样东西：
最终环境状态　轨迹

CS329Z: Engineering AI Agents
基于代码的评分器
以可运行脚本形式编码的确定性检查，作用于环境或对话记录（transcript）。
常见检查
● 字符串 / 正则匹配
● 单元测试（F2P、P2P）
● 环境状态检查
● 静态分析
● 工具调用检查（有没有调用 X？）

CS329Z: Engineering AI Agents
基于代码的评分器
不同任务的单元测试检查任务上一次 rollout 的不同组成部分。
检查代码库　检查环境
SWE-bench
检查仓库自身的
F2P + P2P
测试
Terminal-Bench
检查
任务专属测试
在容器中
运行
OSWorld
检查逐任务的
脚本，检查文件、
配置、应用
状态
τ-bench
检查最终
数据库状态与
预期状态是否
一致

CS329Z: Engineering AI Agents
基于代码的评分器
但面向代码的评分并不完美！它们恰好只覆盖所检查的内容，
多一分也没有。
规定性
如果检查了某个函数
或类，那么解法
必须含有该函数
或类。
静态
测试不会随时间推移
而演化。一旦写好，
便“刻在石上”、
不再改变。
缩减性
测试未覆盖的
任何内容都会被
隐式地记为
“通过”。

CS329Z: Engineering AI Agents
人工评分器
由人直接评判工作成果，对更开放的工作可能很有效。
常见做法
● 专家评审（领域
专家）
● 众包投票（大量
非专家）
● 成对偏好：A 对比 B
● 真实使用：真实用户与智能体
协作，然后为其打分

CS329Z: Engineering AI Agents
人工评分器
不同的评测会依主题不同，征询不同的人群。
Chatbot Arena
谁：匿名大众
怎么做：在两个匿名
模型的回复之间投票
分数：投票聚合
成 Elo 评分
GDPval
谁：职业专家
（覆盖 44 个职业）
怎么做：对模型与人类
专家的交付物
做盲评对比
分数：相对专家的胜率
Co-Gym (Real)
谁：带着自己任务的
真实用户
怎么做：在共享工作区中
与智能体协作，
然后为其打分
分数：结果 +
协作过程

CS329Z: Engineering AI Agents
人工评分器
人类投票是黄金标准（对现实高度保真），但收集需要时间。
昂贵
每个新模型都需要
新一轮评分者。
每次评测需要数天
到数周
分歧
两位评分者可能
得出不同结论。
报告标注者之间的
一致性
难以重跑
评分者群体和情境
会变化；结果无法
精确复现。
会话无法重放

CS329Z: Engineering AI Agents
LM-as-a-Judge 评分器
用 LM 顶替人类评分者！用评分量规（rubric）提示 LM。
常见检查
● 基于参考答案：它与
标准答案一致吗？
● 量规打分：评 1-10 分
● 成对比较：哪个更好？
● 断言：关于输出的这个
陈述是否为真？

CS329Z: Engineering AI Agents
LM-as-a-Judge 评分器
不同基准对模型所要求的判断量各不相同。
特定：是否匹配？　开放式偏好
BrowseComp / HLE
裁判看到
回复 + 标准答案
裁定
最终答案是否
等价？
MT-bench
裁判看到
多轮对话
裁定
打 1-10 分，或选出两者中
更好的一个
AlpacaEval
裁判看到
模型回复 vs. 参考回复
裁定
哪个更好
（长度控制的胜率）

CS329Z: Engineering AI Agents
LM-as-a-Judge 评分器
像代码一样可扩展，像人一样会评判，但也继承了两者的问题。
非确定性
相同输入可能得到
不同结论。
运行多个裁判或
多次采样
有偏
偏爱特定位置、
更长的回答、
自己的风格。
如何应对偏差？
需要校准
好坏取决于它与
人类的一致程度。
我们将探讨如何
对齐裁判。

CS329Z: Engineering AI Agents
小结
评测有时会组合使用多种评分器：可能之处用确定性的、基于代码的单元
测试；必要之处用 LM；人工则审慎使用。
有多种方式可以把评测结果
聚合在一起：
● 全部通过：测试通过且 LM
量规认定代码整洁
● 加权：分数加总达到阈值
● 校准：人工抽查 LM 的裁判结果
以维持一致性

CS329Z: Engineering AI Agents
LM-as-a-Judge

CS329Z: Engineering AI Agents
LM-as-a-Judge
我们来回顾 LM-as-a-judge 评分的兴起与发展。
● [阶段 1] NLP 指标：LM 能否取代传统 NLP 任务（如对话生成、
文本摘要）的既有指标？
● [阶段 2] 人类偏好：LM 能否以忠于人类倾向的方式判断哪个
续写更好？
● [阶段 3] 人类行动：LM 能否像我们人类一样与数字世界或真实世界交互，
并基于此类交互做出有意义的判断？

CS329Z: Engineering AI Agents
[阶段 1] NLP 指标

CS329Z: Engineering AI Agents
G-Eval
动机：LLM 评估开放式文本能否胜过 n-gram 重叠？
文本摘要
对话生成
Liu et al., “G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment,” EMNLP 2023

CS329Z: Engineering AI Agents
G-Eval
方法：把评判标准（如“连贯性”）给 GPT-4，让它先写出打算如何评判，
再要求给 1–5 分。得分 = 对 1、2、3、4、5 的似然取平均。
给定新闻文章 + AI
摘要，GPT-4 为事实
一致性打 1-5 分。

CS329Z: Engineering AI Agents
G-Eval
发现：在摘要任务上与人类的 Spearman 相关系数为 0.514，大幅超越
此前的指标。早期预警：它可能偏爱 LLM 写的文本。

CS329Z: Engineering AI Agents
GPTScore
动机：生成式 LM 能否仅凭对某一方面的自然语言描述，
就为文本的任意方面打分？
Fu et al., “GPTScore: Evaluate as You Desire,” NAACL 2024 (arXiv Feb 2023)

CS329Z: Engineering AI Agents
GPTScore
方法：用描述该方面的指令（如“写一份……的摘要”）提示 LM，
再按 LM 认为候选文本作为续写的概率高低打分。

CS329Z: Engineering AI Agents
GPTScore
发现：在 4 个任务、22 个方面、37 个数据集上测试了 19 个 LM（80M–175B）：
在指令中描述任务 + 方面会让分数更可靠。

CS329Z: Engineering AI Agents
LLM 能取代人类评估吗？
动机：人类评估难以复现且不稳定。LLM 能填写人类评分者
拿到的那份完全相同的问卷吗？
Chiang & Lee, “Can Large Language Models Be an Alternative to Human Evaluations?” ACL 2023

CS329Z: Engineering AI Agents
LLM 能取代人类评估吗？
方法：在故事生成和对抗攻击任务上，给 LLM 与专家评分者（英语
教师）完全相同的指令、样本和问题。

CS329Z: Engineering AI Agents
LLM 能取代人类评估吗？
发现：LLM 排列文本的方式与专家一致，且在不同指令措辞和采样下保持
稳定。但在不自然文本上比专家更宽容。

CS329Z: Engineering AI Agents
[阶段 2] 人类偏好

CS329Z: Engineering AI Agents
[阶段 2] 人类偏好
阶段 1 问的是 LM 能否取代文本指标。阶段 2 问的是：LM 能否判断
人们会更喜欢哪个输出？
1. 我们能从人类偏好中学出一个裁判吗？
2. 提示词驱动的 LM 能顶替人类评分者吗？
3. 我们如何让这些裁判更好、更可信？
Tl;dr：同一个偏好裁判既可以给模型打分（评测），也可以奖励它（训练）。
我们会在接下来的论文里都讲到！

CS329Z: Engineering AI Agents
简要入门
开发模仿人类的神经方法由来已久。
Christiano, Paul F., et al. "Deep reinforcement learning from human preferences." NeurIPS 2017.

CS329Z: Engineering AI Agents
从人类反馈中学习做摘要
动机：ROUGE 和参考摘要只是质量的粗糙代理。我们能否训练一个模型
来预测人类偏好什么，并转而优化它？
Stiennon et al., “Learning to summarize from human feedback,” NeurIPS 2020

CS329Z: Engineering AI Agents
从人类反馈中学习做摘要
方法：收集摘要之间的
人类比较数据，
训练一个奖励模型
来预测更受偏好的
那一个，然后
将其用作奖励，
通过 RL
微调一个
摘要器。

CS329Z: Engineering AI Agents
从人类反馈中学习做摘要
发现：摘要胜过人类参考和更大的监督模型；奖励模型预测人类
偏好比 ROUGE 更准，并能迁移到新闻领域。

CS329Z: Engineering AI Agents
InstructGPT
动机：把“Learning to Summarize……”的策略推广到
摘要之外的任务。
Ouyang, Long, et al. "Training language models to follow instructions with human feedback." NeurIPS 2022

CS329Z: Engineering AI Agents
InstructGPT
方法：“从人类反馈中学习
做摘要”引入的 3 步
在一般情况下也
适用！

CS329Z: Engineering AI Agents
InstructGPT
发现：标注者更偏爱 1.3B InstructGPT 的输出，胜过 175B GPT-3——
一个大 100 倍的模型。而且更真实、毒性更低，性能回退极小。

CS329Z: Engineering AI Agents
MT-Bench + Chatbot Arena
动机：LM 在给聊天机器人评分时代替得了人类偏好吗？
Zheng et al., “Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena,” NeurIPS 2023

CS329Z: Engineering AI Agents
MT-Bench + Chatbot Arena
方法：
● 收集人类偏好（80 道
多轮 MT-Bench 问题 +
Chatbot Arena 投票）
● 然后测试 3 种裁判格式：

CS329Z: Engineering AI Agents
MT-Bench + Chatbot Arena
发现：GPT-4 与人类的一致率超过 80%，与人类彼此之间的一致率相同。
但存在位置、冗长、自我增强偏差。

CS329Z: Engineering AI Agents
MT-Bench + Chatbot Arena
发现：GPT-4 与人类的一致率超过 80%，与人类彼此之间的一致率相同。
但存在位置、冗长、自我增强偏差。

CS329Z: Engineering AI Agents
Prometheus
动机：能否训练一个开源模型按量规做裁判？（替代 GPT-4）
Kim et al., “Prometheus: Inducing Fine-grained Evaluation Capability in Language Models,” ICLR 2024

CS329Z: Engineering AI Agents
Prometheus
方法：在 Feedback Collection（1K 量规、20K 指令、100K GPT-4 反馈）上
微调 Llama-2-Chat-13B；输入包含量规和参考答案。

CS329Z: Engineering AI Agents
Prometheus
发现：在 45 条自定义量规上与人类的
Pearson 相关系数为 0.897，
与 GPT-4（0.882）持平，远超 GPT-3.5（0.392）。

CS329Z: Engineering AI Agents
顺便一提，量规长什么样？[点式 vs. 成对]
问裁判有两种方式：“这个有多好？”或“哪个更好？”
提示词：向一个 10 岁的小孩解释天空为什么是蓝色的。
回答 A：“阳光照射到空气分子上，
波长更短的成分发生更强的
瑞利散射，大致 ∝ 1/λ⁴。”
回答 B：“阳光里混着所有颜色。
空气把蓝光弹得到处都是，所以蓝光
从天空四面八方进入你的眼睛。”
点式（Pointwise）：按量表给每个回答打分
成对（Pairwise）：比较，哪个更好？

CS329Z: Engineering AI Agents
[阶段 2] 人类偏好
LM 能判断人们会更喜欢哪个输出吗？
1. 我们能从人类偏好中学出一个裁判吗？
从摘要任务学习、InstructGPT
2. 提示词驱动的 LM 能顶替人类评分者吗？
 MT-bench 与 ChatbotArena
3. 我们如何让这些裁判更好、更可信？
Prometheus

CS329Z: Engineering AI Agents
[阶段 3] 人类行动

CS329Z: Engineering AI Agents
[阶段 3] 人类行动
阶段 2 非常聚焦于单轮/对话。阶段 3 问的是：LM 能否评判智能体
的行动及其效果，而不只是它的话？
● LM 能判断一个智能体的轨迹是否成功吗？
● 裁判能否像智能体一样行动，亲自检查环境？
● 与人类专家相比，这些裁判有多可靠？
Tl;dr：让我们试着评判行动、环境和轨迹（而不止于消息）。
与阶段 2 一样，同一个裁判既可以给智能体打分（评测），也可以奖励它（训练）

CS329Z: Engineering AI Agents
WebVoyager
动机：真实网站没有标准答案或数据库可查。VLM 能否查看智能体
做了什么，并判断它是否成功？
He et al., “WebVoyager: Building an End-to-End Web Agent with Large Multimodal Models,” ACL 2024

CS329Z: Engineering AI Agents
WebVoyager
方法：保存智能体导航过程的截图，然后让 GPT-4V 裁判轨迹和最终
答案；由人类给相同任务打分以检验该裁判。

CS329Z: Engineering AI Agents
WebVoyager
发现：WebVoyager 在真实网站上达到 59.1% 的成功率（纯文本为 40.1%），
GPT-4V 裁判的分数总体上紧贴人类标注（57.1%），
不过单个网站可能相差 10 个点以上。

CS329Z: Engineering AI Agents
WebVoyager
发现：GPT-4V 裁判与人类的一致率为 85.3%（κ = 0.70），
让真实网站评测变得可扩展。

CS329Z: Engineering AI Agents
数字智能体的自主评测
动机：Web 智能体和设备智能体只能靠手写的基准检查来评分。
模型能否裁判一条轨迹，并借此改进智能体？
Pan et al., “Autonomous Evaluation and Refinement of Digital Agents,” COLM 2024

CS329Z: Engineering AI Agents
数字智能体的自主评测
方法：视觉-语言评测器阅读指令和智能体轨迹的截图，
输出成功或失败。

CS329Z: Engineering AI Agents
自主评测
方法：视觉-语言评测器阅读指令
和智能体轨迹的截图，
输出成功或失败。

CS329Z: Engineering AI Agents
数字智能体的自主评测
发现：与 oracle 指标的一致率为 74.4% 到 92.9%。用作奖励时，
可将 WebArena 智能体提升 29%（相对），iOS 智能体提升约 75%。

CS329Z: Engineering AI Agents
Agent-as-a-Judge
动机：智能体产出的是工作区，而不只是答案。裁判本身可以是一个智能体吗？
Zhuge et al., “Agent-as-a-Judge: Evaluate Agents with Agents,” ICML 2025

CS329Z: Engineering AI Agents
Agent-as-a-Judge
方法：DevAI：55 项 AI 开发任务、365 条层级化需求。裁判智能体
探索工作区（定位、读取、搜索、检查轨迹）来完成校验。

CS329Z: Engineering AI Agents
Agent-as-a-Judge
发现：与人类专家的一致率约 90%，LLM-as-a-Judge 为约 70%，
而时间和成本比三位专家组成的评审组少约 97%。

CS329Z: Engineering AI Agents
[阶段 3] 人类行动
阶段 3：LM 能否评判智能体的行动及其效果，而不只是它的话？
● LM 能判断一个智能体的轨迹是否成功吗？
WebVoyager：读截图的 VLM 与人类的一致率为 85%，
与 oracle 检查的一致率为 74–93%。
● 裁判能否像智能体一样行动，亲自检查环境？
Agent-as-a-Judge：让裁判探索工作区，把与专家的
一致率从约 70% 提升到约 90%。

CS329Z: Engineering AI Agents
[阶段 3] 人类行动
阶段 3：LM 能否评判智能体的行动及其效果，而不只是它的话？
● 与人类专家相比，这些裁判有多可靠？
好到足以用来训练（Pan：WebArena 上 +29%），但在某些切片上
偏差超过 10 个点（WebVoyager 的分站点差距）

CS329Z: Engineering AI Agents
偏差与校验裁判

CS329Z: Engineering AI Agents
偏差与校验裁判
LM 裁判可能带有各种偏差。我们来看其中一些，以及我们是如何
应对它们的。
● LM 裁判可能因答案的先后顺序而产生偏差。
● LM 裁判可能因答案的长短而产生偏差。
● 如何为我的任务构建一个与人类判断相符的裁判？

CS329Z: Engineering AI Agents
LLM 不是公平的评测者
动机：当裁判比较两个答案时，先展示哪一个有影响吗？
Wang et al., “Large Language Models are not Fair Evaluators,” ACL 2024 (arXiv May 2023)

CS329Z: Engineering AI Agents
LLM 不是公平的评测者
方法：DevAI：55 项 AI 开发任务、365 条层级化需求。裁判智能体
探索工作区（定位、读取、搜索、检查轨迹）来完成校验。

CS329Z: Engineering AI Agents
LLM 不是公平的评测者
方法：DevAI：55 项 AI 开发任务、365 条层级化需求。裁判智能体
探索工作区（定位、读取、搜索、检查轨迹）来完成校验。

CS329Z: Engineering AI Agents
LLM 不是公平的评测者
发现：与人类专家的一致率约 90%，LLM-as-a-Judge 为约 70%，
而时间和成本比三位专家组成的评审组少约 97%。

CS329Z: Engineering AI Agents
Length-Controlled AlpacaEval
动机：LLM 裁判偏爱更长的回答，模型也学会了利用这一点。
我们能否在事后剔除一个已知偏差？
Dubois et al., “Length-Controlled AlpacaEval: A Simple Way to Debias Automatic Evaluators,” COLM 2024

CS329Z: Engineering AI Agents
Length-Controlled AlpacaEval
方法：拟合一个回归，从 LM、指令和长度差异预测裁判的偏好；
然后问：若长度相等，它会偏好哪一个。

CS329Z: Engineering AI Agents
Length-Controlled AlpacaEval
发现：想靠冗长钻空子难多了，与 Chatbot Arena 的 Spearman
相关系数从 0.94 升至 0.98。

CS329Z: Engineering AI Agents
Length-Controlled AlpacaEval
发现：想靠冗长钻空子难多了，与 Chatbot Arena 的 Spearman
相关系数从 0.94 升至 0.98。

CS329Z: Engineering AI Agents
AutoMetrics
动机：真实用户反馈是黄金标准，但新任务上很稀缺。一小撮人工标注
能否产出一个与他们的判断相符的裁判？
Ryan et al., “AutoMetrics: Approximate Human Judgments with Automatically Generated Evaluators,” ICLR 2026

CS329Z: Engineering AI Agents
AutoMetrics
方法：从 48 个现有指标（MetricBank）加上自动生成的 LLM 裁判
标准中获得候选，再对人工标签拟合回归来挑选并加权。

CS329Z: Engineering AI Agents
AutoMetrics
发现：与人类评分的 Kendall 相关系数比 LLM-as-a-Judge 高 33.4%，
只需不到 100 个标签；既可作代理奖励，也可作可校验奖励。

CS329Z: Engineering AI Agents
偏差与校验裁判
● LM 裁判可能因答案的先后顺序而产生偏差。
位置、长度、自我偏好：总是朝同一方向倾斜的误差，
再多样本也无法抵消。
● LM 裁判可能因答案的长短而产生偏差。
Wang et al. 2023（位置）、Length-Controlled AlpacaEval（长度）
● 如何为我的任务构建一个与人类判断相符的裁判？
AutoMetrics：用一小组人工标签构建并校验裁判。

CS329Z: Engineering AI Agents
处理非确定性

CS329Z: Engineering AI Agents
处理非确定性
回顾：假设你把一个任务运行 5 次，得到：❌
 ✅
 ❌
 ❌
 ✅
你该如何报告这一结果？
● 平均（40%）：传达每次尝试的预期成功率。
⇒ 掩盖了：每次尝试是不是像抛硬币？还是任务要么全过要么全挂？
● 至少成功一次（是）：说明智能体究竟有没有能力解出该任务。
⇒ 掩盖了：运气和重试成本。如果无限制地重试 k 次呢？
● 每次都解出（否）：说明你是否能信赖该智能体
⇒ 掩盖了：差一点就成功的情形和潜在的基础设施故障。k 越大越趋近 0%。

CS329Z: Engineering AI Agents
pass@k
在 HumanEval（Chen et al 2023）中提出，pass@k = “k 次独立解题尝试中
至少有一次成功的概率”。

CS329Z: Engineering AI Agents
pass^k
在 tau-bench（Yao et al 2024）中提出，pass@k = “从 n 次试验中挑 k 次的
所有方式里，全部通过的组合占多大比例？”。

CS329Z: Engineering AI Agents
为什么不直接报告平均值？
两个智能体可能有相同的平均值，行为却完全不同。
　平均　pass@2　pass^2
A 50% 83% 17%
B 50% 50% 50%
A：重试帮助很大，但任何
单次运行都靠不住。
B：重试没有帮助，但它能
解的，每次都能解出。

CS329Z: Engineering AI Agents
该用哪一个？
这取决于你的智能体是怎么被使用的。
pass@k
你可以重试，由检查挑出
胜者。
● 带测试的编程：采样 k 个
补丁，保留通过的那个
● 研究或搜索：任何
正确的发现就够了
pass^k
每次尝试都会到达用户
或改变世界。
● 客服：每位
客户只有 1 次机会
● 一般来说，如果智能体采取
真实行动（购买、发邮件）
无论哪种：都要报告 k + 试验次数 n。不给出 k，这个数字就没有意义。
