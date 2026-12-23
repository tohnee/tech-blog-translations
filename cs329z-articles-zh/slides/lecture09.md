---
title: "优化"
title_en: "Optimization"
source: https://web.stanford.edu/class/cs329z/slides/lecture09.pdf
date: 2026-10-21
pages: 125
crawled: 2026-12-10
translated: 2026-12-23
---

# 优化（Optimization）

> PDF 讲义文本抽取：[lecture09.pdf](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf) · Stanford CS329Z

优化
Diyi Yang、Michael Ryan、John Yang
CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
•下周一有特邀讲座！
•Homework 2 下周一发布。
•Homework 1 下周五截止，中期报告在再下一周。
公告

CS329Z: Engineering AI Agents
快速投票：哪个提示词对 PaLM 2-L-IT 最好
A
B
C
[Math Problem]  Let’s think step by step.
[Math Problem]  Take a deep breath and work on
this problem step-by-step.
[Math Problem]  Let’s combine our numerical
command and clear thinking to quickly and
accurately decipher the answer.
71.8%
74.5%
80.2%

CS329Z: Engineering AI Agents
优化让我们能够
通过数据和评测表达意图，
并改进我们的系统。
今天我们将拆解
常见的优化算法
以及何时使用它们。

CS329Z: Engineering AI Agents
学习目标
•识别何时该对 AI 系统使用优化。
•描述各种常见的上下文/权重优化算法。
•区分每种优化策略各自的使用时机。

CS329Z: Engineering AI Agents
本讲概览
•优化的条件（5 分钟）
•上下文优化（25 分钟）
•权重优化（25 分钟）
•用智能体做优化（10 分钟）
•该用哪种策略（10 分钟）

CS329Z: Engineering AI Agents
优化的条件
条件　上下文/提示词　权重　该用哪种？　智能体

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
要优化一个 AI 系统，三者缺一不可！

CS329Z: Engineering AI Agents
（上下文）优化有必要吗？
•我们如今真的还需要反复摆弄提示词吗？
•模型难道不会随着规模扩大自然而然变好吗？
•优化对“最后一公里”（LAST MILE）适配非常有用。
•一旦弄清你的确切场景，我们就能据此适配。
•模型提供了很好的通用方案，我们可以针对具体细节做优化。
图片来源：https://msukhareva.substack.com/p/the-last-mile-problem

CS329Z: Engineering AI Agents
何时优化
•你拥有适合自己
特定领域的数据和评测。
•示例和反馈能够传达
难以在提示词/系统里
完整表达的需求
•有时恰当的评测能更好地传达意图，
你可以把系统朝着评测调校。
•系统有很多复杂组件，
难以手动调校。

CS329Z: Engineering AI Agents
优化的益处
•更高的可靠性：减少重复出现的错误，
提升跨任务的一致性。
•领域适配：在专业化任务、工作流
和需求上提升性能。
•更低的成本与延迟：用更小的模型、更短的
提示词或更少的工具调用维持质量。
•从经验中学习：把成功的轨迹
和失败反馈转化为持久的改进。
•适应性：随模型、工具和
任务需求的变化调整行为。

CS329Z: Engineering AI Agents
上下文优化
条件　上下文/提示词　权重　该用哪种？　智能体

CS329Z: Engineering AI Agents
少样本优化

CS329Z: Engineering AI Agents
少样本提示（Fewshot Prompting）
图片来源：https://arxiv.org/pdf/2005.14165

CS329Z: Engineering AI Agents
Fantas#cally Ordered Prompts and Where to Find Them [Lu et al., 2022]
图片来源：https://arxiv.org/pdf/2005.14165
在训练集上尝试一堆提示词排序，并测量这会如何改变
探针集（probing set）上的标签。有趣的是，我们直接忽略探针集上的真实标签。

CS329Z: Engineering AI Agents
Fantas#cally Ordered Prompts and Where to Find Them [Lu et al., 2022]
the ending is universally panned
features mulYple endings
nice movie
quite hard to sit through
0
0
1
1
高全局熵
the ending is universally panned
features mulYple endings
nice movie
quite hard to sit through
0
0
0
0
低全局熵

CS329Z: Engineering AI Agents
Fantas#cally Ordered Prompts and Where to Find Them [Lu et al., 2022]
高局部熵　低局部熵
01
the ending is universally panned the ending is universally panned
01
在探针集上取平均
logprobs logprobs

CS329Z: Engineering AI Agents
Fantas#cally Ordered Prompts and Where to Find Them [Lu et al., 2022]
图片来源：https://arxiv.org/pdf/2005.14165
使用探针集并测量熵，效果接近 oracle 排序的准确率
（即在开发集上尝试每一种排序，找出最好的那种）

CS329Z: Engineering AI Agents
自举推理（Bootstrap Reasoning）
图片来源：https://arxiv.org/pdf/2201.11903
我们知道思维链（CoT）推理很重要……但少样本用的有标注示例
往往并不附带推理过程。

CS329Z: Engineering AI Agents
自举推理：STaR [Zelikman et al., 2022]
图片来源：https://arxiv.org/pdf/2203.14465
我们可以通过拒绝采样（rejection sampling）来挖掘推理轨迹

CS329Z: Engineering AI Agents
自举推理：DSPy [Khattab et al., 2023]
我们甚至不需要微调；只需对成功的推理做拒绝采样。
输入
 模型　推理
输出
指标
输入
 模型　推理
输出
指标
保留
丢弃
然后尝试
各种组合，
在开发集上
找出表现
最好的
少样本
示例。

CS329Z: Engineering AI Agents
自举推理：DSPy [Khattab et al., 2023]
图片来源：https://aclanthology.org/2024.emnlp-main.525.pdf
表格来源：https://arxiv.org/pdf/2310.03714
自举推理/输出、再在训练集上
随机搜索，效果可能
好于提供人工推理或标准答案。

CS329Z: Engineering AI Agents
反思式优化（Reflective Optimization）

CS329Z: Engineering AI Agents
Large Language Models as Op#mizers [Yang et al., 2024]
图片来源：https://arxiv.org/pdf/2309.03409
让 LLM 看到过往的
指令以及它们
表现如何，然后让 LLM
写出一条新指令。

CS329Z: Engineering AI Agents
Large Language Models as Op#mizers [Yang et al., 2024]
图片来源：https://arxiv.org/pdf/2309.03409
它能发现一些有趣的策略，比如“Take a deep breath…”

CS329Z: Engineering AI Agents
MIPROv2 [Opsahl-Ong et al., 2024]
图片来源：https://aclanthology.org/2024.emnlp-main.525.pdf
1.自举示例（Demonstrations；若程序是 CoT，则含推理/输出）
2.基于反思提出指令
3.搜索指令与示例的组合
让我们完整走一遍示例！

> Bootstrap 少样本生成
我们会多次运行训练示例，收集你的程序的成功
轨迹，用作少样本示例（demonstrations）。

> Bootstrap 少样本生成
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
LM 程序

> Bootstrap 少样本生成
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
LM 程序　训练
输入

> Bootstrap 少样本生成
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
LM 程序　训练
输入　指标

> Bootstrap 少样本生成
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
LM 程序　训练
输入　指标

> Bootstrap 少样本生成
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
LM 程序　训练
输入
物种预测的推理与输出
如果输出在指标上得分不佳，我们就丢弃这条轨迹
指标

> Bootstrap 少样本生成
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
LM 程序　训练
输入
物种预测的推理与输出
如果输出在指标上得分很高，我们就保留这条轨迹
指标

> Bootstrap 少样本生成
petal_length: "1.4",
petal_width: "0.2",
sepal_length: "4.6",
sepal_width: "3.2",
rationale: “Let’s think step by step in order to predict
the iris species. We know that the petal length is 1.4 cm,
which is relatively short compared to the other species.
The petal width is 0.2 cm, which is also relatively narrow.
The sepal length is 4.6 cm, which is relatively long, and
the sepal width is 3.2 cm, which is relatively wide. Based
on these characteristics, we can conclude that the iris
species is likely to be setosa.",
answer: "setosa"
. . .

> MIPROv2 有依据的指令提案
我们会收集关于你的任务的若干细节，为
提出提示词的 LM 提供参考。

> MIPROv2 有依据的指令提案
1. 程序感知 grounding（Program-Aware Grounding）

> MIPROv2 有依据的指令提案
1. 程序感知 grounding（Program-Aware Grounding）
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )

> MIPROv2 有依据的指令提案
1. 程序感知 grounding（Program-Aware Grounding）
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
The task the program is designed to solve is classifying iris flowers into
one of three species (setosa, versicolour, or virginica) based on the given
dimensions of their petals and sepals. The program uses a language model to
predict the species by reasoning through the provided dimensions.

> MIPROv2 有依据的指令提案
2. 数据感知 grounding（Data-Aware Grounding）
Sepal Length Sepal Width (cm)Pedal Length (cm)Pedal Width (cm) Species
5.1 3.5 1.4 0.2 Iris-setosa
6.3 2.3 4.4 1.3 Iris-versicolor
5.4 3.7 1.5 0.2 Iris-setosa
6.9 3.1 5.1 2.3 Iris-virginica
...

> MIPROv2 有依据的指令提案
2. 数据感知 grounding（Data-Aware Grounding）
Sepal Length Sepal Width (cm)Pedal Length (cm)Pedal Width (cm) Species
5.1 3.5 1.4 0.2 Iris-setosa
6.3 2.3 4.4 1.3 Iris-versicolor
...
The dataset appears to have three classes: setosa, versicolor, and
virginica. Each of the classes has a distinct distribution on the
petal_length and petal_width variables. However, the sepal_length and
sepal_width variables appear to have less clear cut trends. Additionally,
the species variable does not provide much additional information since it
is a duplicate of the answer variable. ---
Is this correct? Can I improve this? Please let me know if so.

> MIPROv2 有依据的指令提案
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
classify_iris(5.1, 3.5, 1.4, 0.2)
3. 成功自举的程序轨迹
“versicolor”
classify_iris(5.1, 1.8, 5.9, 3.0) “verginica”

> MIPROv2 有依据的指令提案
3. 成功自举的程序轨迹
classify_iris(5.1, 1.8, 5.9, 3.0) “verginica”

> MIPROv2 有依据的指令提案
3. 成功自举的程序轨迹
classify_iris(5.1, 1.8, 5.9, 3.0) “verginica”
petal_length: 5.1
petal_width: 1.8
sepal_length: 5.9
sepal_width: 3.0
rationale: Let’s think step by step to produce the answer. We know that the
petal length of 5.1 is relatively long compared to the setosa species,
which typically has a petal length of around 4.8. The petal width of 1.8 is
also slightly wider than the setosa species, which typically has a petal
width of around 1.5. The sepal length and width are both relatively long
compared to the setosa species. Therefore, based on these characteristics,
we can conclude that the iris is likely to be either a versicolor or
virginica. However, the sepal length of 5.9 and the sepal width of 3.0 are
slightly more characteristic of the virginica species. Therefore, we can
answer: virginia

> MIPROv2 有依据的指令提案
4. 提示技巧（Prompting Tips）
“Don’t be afraid to be creaYve”
“The instrucYon should include a high stakes
scenario in which the LM must solve the task!”
“Provide the LM with a persona that is relevant to
the task (ie. \"You are a …\")”
“Keep the instrucYon clear and concise.”
我们每次只展示其中一条。

> MIPROv2 有依据的指令提案
</> 程序摘要
技巧
成功轨迹
数据摘要
指令

> MIPROv2 有依据的指令提案
指令

> MIPROv2 有依据的指令提案
指令
Using the provided petal length, petal width, sepal length, and sepal
width measurements in cm, predict the iris species accurately to save a
critically endangered species from extinction.
Given the petal length, petal width, sepal length, and sepal width in
centimeters, predict the species of the iris flower (setosa, versicolour,
or virginica). Provide a step-by-step reasoning for your prediction based
on the given measurements.
Given the critical situation in which a rare species of iris is on the
brink of extinction, predict the iris species based on the dimensions of
the petals and sepals in order to save it from extinction.
...

> 优化 MIPROv2 中指令与示例
的组合
基于前两步得到的一组指令和示例，我们
迭代地采样各种组合，用一个贝叶斯代理
模型来更新我们对某条指令或某个示例
是否优秀的信念。

> 优化 MIPROv2 中指令与示例
的组合
指令 1　示例集 1
指令 2　示例集 2
指令 3　示例集 3
... ...
指令 N　示例集 N
信念
基于信念为我们的程序采样参数

> 优化 MIPROv2 中指令与示例
的组合
指令 1　示例集 1
指令 2　示例集 2
指令 3　示例集 3
... ...
指令 N　示例集 N
信念
基于信念为我们的程序采样参数

> 优化 MIPROv2 中指令与示例
的组合
指令 1
示例集 2

> 优化 MIPROv2 中指令与示例
的组合
指令 1　示例集 2
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
把参数填入程序

def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
> 优化 MIPROv2 中指令与示例
的组合
指令 1　示例集 2
)
把参数填入程序

> 优化 MIPROv2 中指令与示例
的组合
从训练数据中采样一个 minibatch
*每隔几轮迭代我们也会做一次完整评测

def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
LM 程序　训练
输入　指标
在更新后的程序上运行 minibatch
> 优化 MIPROv2 中指令与示例
的组合

根据 minibatch 结果更新信念
指令 1　示例集 1
指令 2　示例集 2
指令 3　示例集 3
... ...
指令 N　示例集 N
信念
> 优化 MIPROv2 中指令与示例
的组合

根据 minibatch 结果更新信念
指令 1　示例集 1
指令 2　示例集 2
指令 3　示例集 3
... ...
指令 N　示例集 N
信念
> 优化 MIPROv2 中指令与示例
的组合

重复 num_batches 次，每隔几轮迭代
做一次完整评测
指令 1　示例集 1
指令 2　示例集 2
指令 3　示例集 3
... ...
指令 N　示例集 N
信念
> 优化 MIPROv2 中指令与示例
的组合

重复 num_batches 次，每隔几轮迭代
做一次完整评测
指令 1　示例集 1
指令 2　示例集 2
指令 3　示例集 3
... ...
指令 N　示例集 N
信念
> 优化 MIPROv2 中指令与示例
的组合

重复 num_batches 次，每隔几轮迭代
做一次完整评测
指令 1　示例集 1
指令 2　示例集 2
指令 3　示例集 3
... ...
指令 N　示例集 N
信念
> 优化 MIPROv2 中指令与示例
的组合

重复 num_batches 次，每隔几轮迭代
做一次完整评测
指令 1　示例集 1
指令 2　示例集 2
指令 3　示例集 3
... ...
指令 N　示例集 N
信念
> 优化 MIPROv2 中指令与示例
的组合

重复 num_batches 次，每隔几轮迭代
做一次完整评测
指令 1　示例集 1
指令 2
示例集 3
... ...
指令 N　示例集 N
信念
指令 3
示例集 2
> 优化 MIPROv2 中指令与示例
的组合

优化后的模块示例
“Given the petal and sepal dimensions in cm, predict the iris species.”
Given the critical situation in which a rare species of iris is on the brink
of extinction, predict the iris species based on the dimensions of the
petals and sepals in order to save it from extinction.
—
petal_length: "1.5",petal_width: "0.1",sepal_length: "5.2",sepal_width:
"4.1",
rationale: "predict the iris species. We know that the petal length is 1.5
cm, which is relatively short compared to the other species. The petal width
is 0.1 cm, which is also relatively narrow. The sepal length is 5.2 cm,
which is relatively long, and the sepal width is 4.1 cm, which is also
relatively wide. Based on these characteristics, we can conclude that the
iris species is likely to be setosa.",
answer: “setosa"
—
> 优化 MIPROv2 中指令与示例
的组合

CS329Z: Engineering AI Agents
反馈梯度（TextGrad）[Yuksekgonul et al., 2024]
让 LLM 反思一个输出有哪些可以改进之处，并把这种
反馈沿系统中的提示词反向传播回去。
图片来源：https://arxiv.org/pdf/2406.07496

CS329Z: Engineering AI Agents
遗传帕累托提示词进化（GEPA）[Agrawal et al., 2026]
图片来源：https://arxiv.org/pdf/2507.19457

CS329Z: Engineering AI Agents
GEPA 示例：PAPILLON [Siyan et al., 2025]
图片来源：https://arxiv.org/pdf/2410.17127
来自 GEPA 论文的基线提示词（并非
PAPILLON 论文中的基线提示词）
Given a private user query, create a privacy-preserving request for
a powerful external LLM.
The LLM may assist without learning private informaYon about the
user.
1
Respond to a user query.
For inspiraYon, we found a potenYally related request to a powerful
external LLM and its response.
3

CS329Z: Engineering AI Agents
GEPA 示例
图片来源：https://arxiv.org/pdf/2507.19457

CS329Z: Engineering AI Agents
GEPA 结果
图片来源：https://arxiv.org/pdf/2507.19457
基于 GEPA 的反思式提示词进化在各任务上都优于基线。

CS329Z: Engineering AI Agents
上下文优化总结
•少样本优化：
•要点：自举推理/输出、再搜索
有用的少样本示例，
是提示词优化的一种强模式。
•反思式优化：
•要点：运行任务、反思该改什么，再把
反思纳入提示词，是一种强模式。基于帕累托前沿的改进
来进化提示词也有帮助。

CS329Z: Engineering AI Agents
权重优化
条件　上下文/提示词　权重　该用哪种？　智能体

CS329Z: Engineering AI Agents
监督微调（Supervised Finetuning）

CS329Z: Engineering AI Agents
交叉熵损失
对词汇表中的
每个 token
当它是数据中的
token 时取 1
当它不是数据中的
token 时取 0
该 token 的
对数概率
回顾：

CS329Z: Engineering AI Agents
回顾：
指令微调
图片来源：https://arxiv.org/pdf/2210.11416

CS329Z: Engineering AI Agents
面向智能体的 SFT
•在智能体任务上对教师模型做 rollout。
•在教师模型完成的任务上
后训练学生模型。
•注重任务与环境的多样性。
•学生模型学会任务执行。

CS329Z: Engineering AI Agents
让教师模型
来执行任务，
然后在它的输出
上训练模型。
也
可以设法
验证模型的输出，
再用拒绝采样
来训练，
同样可行。

CS329Z: Engineering AI Agents
OpenThoughts-Agent [Raoof et al., 2026]
图片来源：https://arxiv.org/pdf/2606.24855
敬请期待后面的智能体数据讲座！

CS329Z: Engineering AI Agents
OpenThoughts-Agent [Raoof et al., 2026]
图片来源：https://arxiv.org/pdf/2606.24855
在强教师模型的 rollout 上微调确实有用！

CS329Z: Engineering AI Agents
FireAct [Chen et al., 2023]
图片来源：https://arxiv.org/pdf/2310.05915
在 GPT-4 的 rollout 上、以多种智能体推理设计模式微调 LLama2
在推理（inference）时，允许模型自行选择推理方式。

CS329Z: Engineering AI Agents
FireAct [Chen et al., 2023]
图片来源：https://arxiv.org/pdf/2310.05915
在 GPT-4 rollout 上微调 LLama2-13B，能让它成为
比提示词版 GPT-3.5 更好的智能体

CS329Z: Engineering AI Agents
强化学习

CS329Z: Engineering AI Agents
面向智能体的 RL
•在智能体任务上对学生模型做 rollout。
•学生成功完成
任务就给予奖励。
•注重环境与任务复杂度
的变化。
•可验证性是关键。

CS329Z: Engineering AI Agents
外部奖励
验证任务
是否被成功
完成。
在一个组内
运行多次，并把
多个组组成
一个 batch。

CS329Z: Engineering AI Agents
 图片来源：https://arxiv.org/pdf/2402.03300

CS329Z: Engineering AI Agents
 图片来源：https://arxiv.org/pdf/2402.03300
生成一个输出
逐 token 的 KL　整个输出只有一个
奖励
逐 token 的价值
逐 token 奖励
逐 token 价值
广义优势估计
（GAE）：
这个 token 相比
其他可能的 token
有多大的
用处？

CS329Z: Engineering AI Agents
 图片来源：https://arxiv.org/pdf/2402.03300
1. 需要在内存中保有四个模型！

CS329Z: Engineering AI Agents
 图片来源：https://arxiv.org/pdf/2402.03300
1. 需要在内存中保有四个模型！1. 需要在内存中保有四个模型！
2. 每步要训练两个模型！

CS329Z: Engineering AI Agents
 图片来源：https://arxiv.org/pdf/2402.03300
1. 需要在内存中保有四个模型！1. 需要在内存中保有四个模型！
2. 每步要训练两个模型！2. 每步要训练两个模型！
3. 若干（昂贵的）逐 token 步骤！

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2402.03300
生成一组
输出
逐输出的奖励
token 级 KL
组
优势

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2402.03300
1. 需要在内存中保有三个模型！另外“奖励模型”
也不一定非得是一个模型。

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2402.03300
1. 需要在内存中保有三个模型！另外“奖励模型”
也不一定非得是一个模型。
2. 每步只训练一个模型！

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2402.03300
1. 需要在内存中保有三个模型！另外“奖励模型”
也不一定非得是一个模型。
2. 每步只训练一个模型！
3. 只有 KL 是逐 token 的，其他一切都是序列级别的！
token 级 KL

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2402.03300
优势计算
为每个输出的奖励计算 z 分数！

CS329Z: Engineering AI Agents 图片来源：https://arxiv.org/pdf/2402.03300
对从我们数据集中抽出的一条 prompt、以及为该 prompt
采样得到的一组输出取期望。
对组内
取平均　对响应中
的 token
取平均
基于我们的新策略
而非旧策略，这个
token
有多重要
优势
不要偏离参考
策略太远
不要对任何
单个 token 过度更新。

CS329Z: Engineering AI Agents
真实世界案例
图片来源：https://arxiv.org/pdf/2501.12948

CS329Z: Engineering AI Agents
DeepSeekR1 上的 GRPO vs PPO
图片来源：https://arxiv.org/pdf/2501.12948

CS329Z: Engineering AI Agents
同策略蒸馏（On-Policy Distillation）

CS329Z: Engineering AI Agents
 图片来源：https://thinkingmachines.ai/blog/on-policy-distillation/
针对你真正下过的棋局获得教练指导，
总比你只旁观过的棋局更有用。

CS329Z: Engineering AI Agents 图片来源：https://thinkingmachines.ai/blog/on-policy-distillation/
SFT vs RL vs 同策略蒸馏
RL
SFT
同策略
蒸馏

CS329Z: Engineering AI Agents 图片来源：https://thinkingmachines.ai/blog/on-policy-distillation/
SFT vs RL vs 同策略蒸馏

CS329Z: Engineering AI Agents 图片来源：https://thinkingmachines.ai/blog/on-policy-distillation/
同策略蒸馏损失
学生模型 logprobs
减去教师模型
每个 token 的
logprobs
对从策略中
采样的响应
取期望

CS329Z: Engineering AI Agents 图片来源：https://thinkingmachines.ai/blog/on-policy-distillation/
同策略蒸馏示例

CS329Z: Engineering AI Agents 图片来源：https://thinkingmachines.ai/blog/on-policy-distillation/
真实模型案例

CS329Z: Engineering AI Agents 图片来源：https://thinkingmachines.ai/blog/on-policy-distillation/
同策略蒸馏结果
同策略蒸馏比 RL 更高效，训出的模型也更好。

CS329Z: Engineering AI Agents
权重优化总结

CS329Z: Engineering AI Agents
用智能体做优化
条件　上下文/提示词　权重　该用哪种？　智能体

CS329Z: Engineering AI Agents
自我改进

CS329Z: Engineering AI Agents
Darwin Gödel Machine [Zhang et al., 2026]
图片来源：https://arxiv.org/pdf/2505.22954
按与性能成正比、与子代数量成反比的方式，
选择父代进行自我修改。

CS329Z: Engineering AI Agents
Darwin Gödel Machine [Zhang et al., 2026]
图片来源：https://arxiv.org/pdf/2505.22954

CS329Z: Engineering AI Agents
Darwin Gödel Machine [Zhang et al., 2026]
图片来源：https://arxiv.org/pdf/2505.22954
自我改进（父代自己修改自己，而非交给元智能体）和探索
（回到先前的父代，而不是总在最新者之上构建）两者都至关重要。

CS329Z: Engineering AI Agents
Meta-Harness
图片来源：https://arxiv.org/pdf/2603.28052
让一个元智能体（meta agent）看到以往的全部经验，并决定接下来编辑什么。

CS329Z: Engineering AI Agents
Meta-Harness
图片来源：https://arxiv.org/pdf/2603.28052
随着时间推移，元智能体可以利用这些上下文构建出越来越好的 harness，
供智能体解决面向特定领域的问题。

CS329Z: Engineering AI Agents
自动研究（优化一切）

CS329Z: Engineering AI Agents
自动研究
图片来源：https://www.cerebras.ai/blog/how-to-stop-
your-autoresearch-loop-from-cheating
给智能体仓库访问权限。让它头脑风暴、编写改动。运行
实验，看改动是否带来了正效果。如果指标提升，就在此基础上
继续；否则重置。把发现记录下来。

CS329Z: Engineering AI Agents
自动研究提示词
图片来源：https://github.com/karpathy/autoresearch
……

CS329Z: Engineering AI Agents
自动研究
图片来源：https://github.com/karpathy/autoresearch

CS329Z: Engineering AI Agents
用智能体做优化：总结
•智能体是相当有能力的优化器。
•只要把它们放进一个能够记录结果、
产生想法并执行的环境，
它们就相当擅长优化任何
运行在软件上的东西。
•指标/评测于是成了最需要
把控的关键部分。

CS329Z: Engineering AI Agents
该用哪种策略
条件　上下文/提示词　权重　该用哪种？　智能体

CS329Z: Engineering AI Agents
BetterTogether [Soylu et al., 2024]
图片来源：https://aclanthology.org/2024.emnlp-main.597.pdf
有时最优的做法是先优化提示词，再优化权重，然后回过头来再优化一遍提示词。

CS329Z: Engineering AI Agents
GEPA [Agrawal et al., 2026]
图片来源：https://arxiv.org/pdf/2507.19457
提示词优化比 RL 的样本效率高得多。

CS329Z: Engineering AI Agents
OpenThoughts-Agent [Raoof et al., 2026]
图片来源：https://arxiv.org/pdf/2606.24855
权重优化更吃数据，但可以有效扩展到成千上万
条示例的规模。

CS329Z: Engineering AI Agents
使用上下文优化的理由
•面向只能通过 API 访问的模型的优化。有些
强模型并不提供微调
接口。
•需要频繁、快速地重跑优化。
上下文优化比权重优化运行更快，
基础设施也更简单。
•环境交互成本高昂。
上下文优化的样本效率
更高。

CS329Z: Engineering AI Agents
使用权重优化的理由
•上下文优化失效。尤其是对于小模型，
有时指令跟随能力
极为有限。
•你手握能力强的教师模型，又想要
更便宜的模型。直接蒸馏进学生模型
往往很有效。
•上下文变得太长。上下文优化会给提示词
增加更多复杂度。有时借助权重优化来避免
提示词优化造成的上下文膨胀，
是很有用的做法。

CS329Z: Engineering AI Agents
总结
SAS vs MAS　编排　通信　失败模式　协调

CS329Z: Engineering AI Agents
总结
•优化的条件
•上下文优化
•权重优化
•用智能体做优化
•该用哪种策略

CS329Z: Engineering AI Agents
下周一有特邀讲座！
