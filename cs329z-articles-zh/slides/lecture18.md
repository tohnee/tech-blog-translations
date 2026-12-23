---
title: "编码与软件智能体"
title_en: "Coding & Software Agents"
source: https://web.stanford.edu/class/cs329z/slides/lecture18.pdf
date: 2026-11-30
pages: 84
crawled: 2026-12-10
translated: 2026-12-23
---

# 编码与软件智能体（Coding & Software Agents）

> PDF 讲义文本抽取：[lecture18.pdf](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf) · Stanford CS329Z

CS329Z: Engineering AI Agents
CS 329Z:Engineering AI Agents
编码与软件智能体
Diyi Yang, Michael Ryan, John Yang

CS329Z: Engineering AI Agents
路线图
编码与软件智能体
● 什么是编码/SWE 智能体？（5 分钟）
● 会编码的机器：一段简史（10 分钟）
● 会编码的 LM：评测 第 1 部分（30 分钟）
● 会编码的 LM：智能体（30 分钟）
● 会编码的 LM：评测 第 2 部分（5 分钟）
tl;dr：本讲将正式界定“编码智能体”在研究语境下的含义，然后
梳理评测与智能体设计的协同演化——正是这一过程催生了
当今基于 LM 的编码系统。

CS329Z: Engineering AI Agents
什么是编码智能体？

CS329Z: Engineering AI Agents
什么是编码智能体？
到处都是编码智能体的广告牌！OpenHands、Claude Code、Codex、
Cursor、Devin、Factory、Muse Code、Antigravity、GitHub Copilot、xAI Grok Code 󰷺

CS329Z: Engineering AI Agents
什么是编码智能体？
回顾一下我们在几讲之前讨论过的 ReAct（Yao et al., 2023），
它是最著名的智能体设计模式之一。

CS329Z: Engineering AI Agents
什么是编码智能体？
ReAct 引入了一种提示范式，使 LM 适应于通过“行动–观察”循环
与环境进行交互。
CoALA [Sumers et al., 2023]

CS329Z: Engineering AI Agents
什么是编码智能体？
我们把“编码智能体”正式定义为 ReAct 设置的一种具体实例：
环境是终端，动作空间是 bash 代码。
[Yang et al., 2024]

CS329Z: Engineering AI Agents
什么是编码智能体？
我们在可在终端中完成的任务上评测编码智能体，比如修复 GitHub
issue，或从零编写一个代码库（vibecoding）。
[Jimenez et al., 2023]

CS329Z: Engineering AI Agents
什么是编码智能体？
智能体编写代码，然后通过 CLI 接收代码执行产生的标准输出。代码
还可能改变环境状态。然后循环往复！
ProgramBench [Yang 2026]

CS329Z: Engineering AI Agents
什么是编码智能体？
智能体编写代码，然后通过 CLI 接收代码执行产生的标准输出。代码
还可能改变环境状态。然后循环往复！
ProgramBench [Yang 2026]

CS329Z: Engineering AI Agents
什么是编码智能体？
智能体编写代码，然后通过 CLI 接收代码执行产生的标准输出。代码
还可能改变环境状态。然后循环往复！
ProgramBench [Yang 2026]

CS329Z: Engineering AI Agents
会编码的机器：一段简史
或者说，“AI 编码还不叫 AI 编码的年代”

CS329Z: Engineering AI Agents
会编码的机器
编程系统从符号化综合演化到神经代码生成。

CS329Z: Engineering AI Agents
会编码的机器
[1950 年代] 编译器常被视为最早的会编码的机器。给它一段高级
语言编写的程序，机器就会为它写出汇编。
“自动编程”
从 Fortran 到汇编

CS329Z: Engineering AI Agents
会编码的机器
[1960 年代] 程序综合（Program Synthesis）是编程语言的一个
子领域，代表了从规约自动生成程序的最早尝试。

CS329Z: Engineering AI Agents
会编码的机器
归纳综合（Inductive Synthesis）引入了“依例编程”的概念。给定
一堆输入/输出对，产出一个程序（被建模为一个搜索空间）。

CS329Z: Engineering AI Agents
会编码的机器
归纳综合（Inductive Synthesis）引入了“依例编程”的概念。给定
一堆输入/输出对，产出一个程序（被建模为一个搜索空间）。

CS329Z: Engineering AI Agents
会编码的机器
归纳综合（Inductive Synthesis）引入了“依例编程”的概念。给定
一堆输入/输出对，产出一个程序（被建模为一个搜索空间）。

CS329Z: Engineering AI Agents
会编码的机器
[1980 年代] 演绎综合（Deductive Synthesis）接受形式化规约（例如
约束、不变量），然后通过证明或保持正确性的重写，一步步
推导出程序，因此它在构造上就是正确的。

CS329Z: Engineering AI Agents
会编码的机器
[2010 年代] 研究者开始把自然语言当作一种规约格式。有论文谈到
编程语言与自然语言其实没有那么不同。

CS329Z: Engineering AI Agents
会编码的机器
更多方法开始变得神经化。我们训练模型去像程序一样行动
（“程序归纳”），也训练它们编写程序（“程序综合”）。

CS329Z: Engineering AI Agents
会编码的机器
到 2020 年代，已有多项工作把早期语言模型（BERT、ELMo）的组件，
比如训练与评测方法，改造用于编码。
code2vec (Alon et al. 2018)

CS329Z: Engineering AI Agents
会编码的机器
到 2020 年代，已有多项工作把早期语言模型（BERT、ELMo）的组件，
比如训练与评测方法，改造用于编码。
NL2Bash (Lin et al. 2018)

CS329Z: Engineering AI Agents
会编码的机器
到 2020 年代，已有多项工作把早期语言模型（BERT、ELMo）的组件，
比如训练与评测方法，改造用于编码。
CodeBERT (Feng et al. 2020)

CS329Z: Engineering AI Agents
会编码的机器
到 2020 年代，已有多项工作把早期语言模型（BERT、ELMo）的组件，
比如训练与评测方法，改造用于编码。
CodeBLEU (Ren et al. 2020)

CS329Z: Engineering AI Agents
会编码的 LM：评测 第 1 部分

CS329Z: Engineering AI Agents
评测 第 1 部分
此时……
● 我们已拥有能建模并生成程序的神经方法。
○ Code2Vec、CodeBERT：把代码、查询转换为嵌入。
○ CodeXGlue、CodeT5、PLBart：从自然语言到编码。
● 对于生成式方法，我们通常按（输出程序, 参考程序）的文本相似度
来评测。
○ CodeBLEU：针对代码语义校准的 BLEU。
接下来是一连串快速出现的观察，它们把评测从简单程序的语义相似度
推向针对 GitHub 仓库的基于执行的评测。

CS329Z: Engineering AI Agents
观察 1：代码相似度其实并不重要……

CS329Z: Engineering AI Agents
(1) 代码相似度其实并不重要……
你可以写出看起来截然不同、却达成同一目的的代码。

CS329Z: Engineering AI Agents
(1) 代码相似度其实并不重要……
HumanEval 为会编码的语言模型引入了基于执行的评测。

CS329Z: Engineering AI Agents
(1) 代码相似度其实并不重要……
取代代码相似度，HumanEval 的题目用单元测试来验证。
在这项工作中，我们聚焦于从 docstring 生成独立 Python 函数的任务，
并通过单元测试自动评测代码样本的正确性。这与自然语言生成形成
对比——后者通常依靠启发式方法或人工评审来评测样本。为了准确
地为我们的模型建立基准，我们创建了一个包含 164 道带单元测试的
原创编程题数据集。这些题目考察语言理解、算法和简单数学，
其中一些可与简单的软件面试题相当。我们在以下地址公开这批
数据及一个评测框架：
https://www.github.com/openai/human-eval.

CS329Z: Engineering AI Agents
(1) 代码相似度其实并不重要……
HumanEval 的题目是难度为简单到中等的技术面试题。

CS329Z: Engineering AI Agents
(1) 代码相似度其实并不重要……
面对同一个任务，编码智能体并不会每次都写出相同的解法。

CS329Z: Engineering AI Agents
观察 2：编码是交互式的。
人类以“编写 → 执行 → 修正”的循环来处理代码。
类似地，我们也应该在带执行反馈的多轮循环中
评测 LM。

CS329Z: Engineering AI Agents
(2) 编码是交互式的。
HumanEval、APPS、MBPP 都是在函数补全式任务上评测模型。
APPS (Hendrycks et al. 2021)

CS329Z: Engineering AI Agents
(2) 编码是交互式的。
与其要求模型直接生成答案，不如应用 ReAct 范式，给 LM 一个
终端环境来打磨自己的答案。

CS329Z: Engineering AI Agents
人类以根本上是交互式的方式编写代码，
依赖持续不断的执行反馈来纠正错误、消除歧义、分解任务。
尽管 LLM 近来展现了令人鼓舞的编码能力，
但当前的编码基准大多考虑的是一种静态的“指令到代码”序列转换
过程，这有可能导致错误传播，并使生成的代码与其最终的执行
环境相脱节。为了填补这一空白，我们提出了 InterCode——
一个轻量、灵活、易用的交互式编码框架，把交互式编码建模为
标准的强化学习（RL）环境：以代码为动作，
以执行反馈为观察。
(2) 编码是交互式的。
与其要求模型直接生成答案，不如应用 ReAct 范式，给 LM 一个
终端环境来打磨自己的答案。

CS329Z: Engineering AI Agents
与其要求模型直接生成答案，不如应用 ReAct 范式，给 LM 一个
终端环境来打磨自己的答案。
(2) 编码是交互式的。

CS329Z: Engineering AI Agents
与其要求模型直接生成答案，不如应用 ReAct 范式，给 LM 一个
终端环境来打磨自己的答案。
(2) 编码是交互式的。

CS329Z: Engineering AI Agents
给定通过终端编写和调试答案的机会，模型在所有任务上
都无一例外地表现更好。
(2) 编码是交互式的。

CS329Z: Engineering AI Agents
给定通过终端编写和调试答案的机会，模型在所有任务上
都无一例外地表现更好。
(2) 编码是交互式的。

CS329Z: Engineering AI Agents
观察 3：现有题目并不能真正反映有意义的、
真实世界的软件工程（SWE）。

CS329Z: Engineering AI Agents
……好吧，严格说 HumanEval 反映的是真实编码工作中的面试环节。
(3) 真实的编码任务要难得多

CS329Z: Engineering AI Agents
那么真实的软件工作是什么样子？让我们看一个代码库：
(3) 真实的编码任务要难得多
● 庞大的功能 API
● 复杂的依赖图
● 详尽的文档
● 许多维护者，更多的用户
挑战有哪些？
● 超超超长上下文
● 定位 bug 和需要修改的区域
● 理解函数之间的关系
● 遵循代码结构与风格
● 不同的解法 = 不同的影响
+ 还有太多太多！

CS329Z: Engineering AI Agents
那么真实的软件工作是什么样子？一个开源软件（OSS）开发的案例研究：
(3) 真实的编码任务要难得多

CS329Z: Engineering AI Agents
我们能不能试着把这些 issue–PR 对转换成编码任务？
(3) 真实的编码任务要难得多
[Jimenez et al., 2023]

CS329Z: Engineering AI Agents
我们能不能试着把这些 issue–PR 对转换成编码任务？
(3) 真实的编码任务要难得多

CS329Z: Engineering AI Agents
我们能不能试着把这些 issue–PR 对转换成编码任务？
(3) 真实的编码任务要难得多

CS329Z: Engineering AI Agents
模型在这个任务上真的很吃力。
(3) 真实的编码任务要难得多

CS329Z: Engineering AI Agents
评测 第 1 部分小结
我们的起点（2020）
● 模型从自然语言提示直接生成程序。
● 我们按输出与参考之间的语义相似度来评测。
我们走到了哪里（2024）
● 模型在终端环境中编写并完善自己的解法。
● 我们按输出能否通过一组隐藏的单元测试来评测。

CS329Z: Engineering AI Agents
会编码的 LM：智能体

CS329Z: Engineering AI Agents
智能体
我们的起点（2020）
● 模型从自然语言提示直接生成程序。
● 我们按输出与参考之间的语义相似度来评测。
我们走到了哪里（2024）
● 模型在终端环境中编写并完善自己的解法。
● 我们按输出能否通过一组隐藏的单元测试来评测。
模型的表现深受其接触环境方式的影响。我们能否设计脚手架
中间件来提升表现？

CS329Z: Engineering AI Agents
智能体
SWE-bench 最初的基线是一个基于 RAG 的系统：给定一个 issue，先用
稀疏检索器找出相关文件，再让模型修改选中的文件。
CodeLlama-Python 7/13b
在 Code 和 Python 上
微调的 Llama 2
SWE-bench-train
● 37 个代码仓库
● 19000 个 Issue-PR 对
Llamao
● LoRA 微调
● 序列最长 30K token
● Flash Attn. + 多 GPU
序列处理
SWE-Llama 7b
SWE-Llama 13b

CS329Z: Engineering AI Agents
智能体
为什么不能直接把 GPT-4 接上终端？
最简单的做法：
1. LM 给出 bash 动作
2. 把标准输出回传给 LM。
但 LM 很难读懂原始的
终端输出。
人类依靠 bash、VSCode、
vim 等工具来构建软件
但 LM 用不了它们。为什么？

CS329Z: Engineering AI Agents
智能体
LM 与人类软件用户不同
● 在环境中按离散步骤行动
● 对噪声输入敏感
● 无法依赖 GUI / 视觉信息
● 但是，人类受益的许多特性，LM
同样可以受益

CS329Z: Engineering AI Agents
智能体
介绍 SWE-agent：让我们把 InterCode 提出的基于 ReAct 的编码循环
应用到 SWE-bench 上！
[Yang et al., 2024]

CS329Z: Engineering AI Agents
智能体
“Agent Computer Interface”、“harness”、“脚手架”、“智能体” ⇐ 这些术语
指的都是同一个东西：一个便于 LM 与终端环境交互的接口。
[Yang et al., 2024]

CS329Z: Engineering AI Agents
智能体
为什么原味的 InterCode（模型给 bash ⇒ 拿到标准输出）没能直接奏效？

CS329Z: Engineering AI Agents
智能体
为什么原味的 InterCode（模型给 bash ⇒ 拿到标准输出）没能直接奏效？

CS329Z: Engineering AI Agents
智能体
LM（Claude 3 Opus、GPT 4-Turbo）
经常表现出“连锁式”失败。
早期研究探索用上下文管理
作为干预手段来防止
这类错误模式。
从历史中移除出错的动作
似乎有助于提升模型
表现。

CS329Z: Engineering AI Agents
智能体
性能提升呼应了 InterCode 为模型揭示的增益。

CS329Z: Engineering AI Agents
智能体
你可以消融不同 harness 设计选择的影响。

CS329Z: Engineering AI Agents
智能体
分析智能体轨迹能揭示关于模型行为的有趣发现。

CS329Z: Engineering AI Agents
智能体
[2024 至今] 随后脚手架创新迎来爆发。脚手架展现出更好的性能、
更高的成本效率、更先进的工具。
LLMStats

CS329Z: Engineering AI Agents
2024 年到 2025 年初，研究者仍在同时追求基于智能体的
和基于工作流的系统。
到 2025 年中，基本上所有 AI 编码系统
都是基于智能体的了。

CS329Z: Engineering AI Agents
智能体
AutoCodeRover（Zhang et al. 2024）仍是更偏 RAG 的做法，
但对搜索施加了严格约束

CS329Z: Engineering AI Agents
智能体
OpenHands（Wang et al. 2024）与 SWE-agent 一脉相承，但对更广的
工具箱做了透彻研究，评测范围也更广。编码智能体 = 通用智能体？

CS329Z: Engineering AI Agents
智能体
Agentless（Xia et al. 2024）：SWE-agent 让模型决定每一步，
Agentless 则完全去掉这些决策（定位 → 修复 → 验证），
并以零头的成本保持竞争力。

CS329Z: Engineering AI Agents
智能体
SWE-search（Antoniades et al. 2024）：SWE-agent 认准单条轨迹，
SWE-Search 则用树搜索探索多条轨迹、从死胡同回退，
在测试时投入更多算力换取更好的结果。

CS329Z: Engineering AI Agents
智能体
mini-SWE-agent（Lieret et al. 2025）：SWE-agent 主张 LM 需要定制的
接口，mini-SWE-agent 则表明：一旦模型足够强，大约 100 行纯 bash
脚手架就足够了。回到了 InterCode！

CS329Z: Engineering AI Agents
智能体
live-SWE-agent（Xia et al. 2025）构建在 mini-SWE-agent 之上，表明
模型甚至能即时合成自己的工具。

CS329Z: Engineering AI Agents
智能体
[2024 至今] SWE-bench 的涨幅与模型能力的提升相关。一批公司
应运而生，专注于为智能体能力构建强大的脚手架

CS329Z: Engineering AI Agents
智能体
我们的起点（2024）
● 智能体系统仍相当偏工作流导向（RAG）
我们走到了哪里（2025）
● 智能体系统高度以 ReAct 为导向——LM 坐在驾驶座上
● 随着模型能力增强，它们需要的“看护”更少（提示、工具）
脚手架创新与模型的协同演化——模型再在其上持续训练——
稳步造就了能应对各种脚手架的高性能模型。

CS329Z: Engineering AI Agents
会编码的 LM：评测 第 2 部分

CS329Z: Engineering AI Agents
评测 第 2 部分
评测与模型能力已变得共生：
1. 评测找出既有模型难以胜任的真实、困难的任务。
2. 大规模地创建带环境的任务，环境要与这些评测相似。
3. 在这些任务上后训练（post-train）LM。
4. 重复。
我们将回顾一系列被工业界和学术界研究者用来在不同时间段衡量
模型表现的评测。
评测总体上试图覆盖我们尚未追踪的软件任务。

CS329Z: Engineering AI Agents
评测 第 2 部分

CS329Z: Engineering AI Agents
评测 第 2 部分
SWE-bench 的后续工作扩展了语言、仓库和功能覆盖面。

CS329Z: Engineering AI Agents
评测 第 2 部分
能不能不只停留在编辑 GitHub 仓库？Terminal-bench 引入了“任务大杂烩”式
评测：每组 70-100 道人工筛选 + 评审过的任务。

CS329Z: Engineering AI Agents
评测 第 2 部分
MLE-bench、PaperBench 和 PostTrainBench 代表了基准的另一个方向：
考察模型训练模型的能力。
[Chan et al. 2024]; [Starace et al. 2025]; [Rank et al. 2026]

CS329Z: Engineering AI Agents
评测 第 2 部分
Commit0、NL2Repo 和 ProgramBench 测试从零编写一个代码库。
[Zhao et al., 2024]
^ [Yang et
al., 2026]
⇐ [Ding et
al., 2025]

CS329Z: Engineering AI Agents
评测 第 2 部分
CyBench、CyberGym 聚焦网络安全任务，例如夺旗赛（capture-the-flag）。
[Zhang et al., 2025]
 [Wang et al., 2025]

CS329Z: Engineering AI Agents
评测 第 2 部分
SWE-sweep、SWEeper-bench 把“找出要修的 bug”的担子交给模型。

CS329Z: Engineering AI Agents
小结

CS329Z: Engineering AI Agents
小结
● 早期自动编程系统是符号式的。
● 早期神经方法深受 2010 年代中期 LM 研究的影响。
● HumanEval 把“执行”引入为核心评测原则。
● InterCode、SWE-bench 系列、SWE-agent 引入了智能体式编码。
● 评测与智能体彼此共生演化。更难的评测 ⇒ 更强的智能体、
更好的模型 ⇒ 又催生更难的评测。
● Terminal-bench 系列、DeepSWE、ProgramBench、SWE-sweep 代表了
持续推动编码能力前沿的最新评测。
