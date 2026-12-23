---
title: "面向构建者的 LLM"
title_en: "LLMs for Builders"
source: https://web.stanford.edu/class/cs329z/slides/lecture02.pdf
date: 2026-09-28
pages: 176
crawled: 2026-12-10
translated: 2026-12-23
---

# 面向构建者的 LLM（LLMs for Builders）

> PDF 讲义文本抽取：[lecture02.pdf](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf) · Stanford CS329Z

Diyi Yang, Michael Ryan, John Yang
面向构建者的 LLM（LLMs for Builders）
CS 329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
CS329Z: Engineering AI Agents
LLM
应用
LLM
适配
LLM
工程
GPU 内核
预训练
架构
后训练
分布式计算
缩放定律（Scaling Laws）
微调
聊天机器人
上下文学习
智能体
RAG
从反馈中学习（RLHF/DPO）
LoRA
蒸馏
LLM 技术栈（The LLM Stack）
CS336
CS224N
CS329Z
RLTokenizer
智能体框架
多智能体
智能体记忆
主动型智能体
智能体评测
……智能体设计

CS329Z: Engineering AI Agents
我们将在 LLM 技术栈的最高层
开展工作，但多少理解一点它们
背后是如何工作的，仍然
很重要……
CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
学习目标
•理解并解释现代大语言模型（LLM）训练与
推理（inference）所涉及的核心设计决策。
•融会贯通地理解这些设计决策如何带来种种限制，
进而影响应用利用 LLM 的方式。

CS329Z: Engineering AI Agents
本讲概览
•什么是语言模型？
•语言模型架构
•训练
•推理
•面向智能体的 LLM

CS329Z: Engineering AI Agents
什么是语言模型？
语言模型？　架构　训练　推理　面向智能体的 LLM

CS329Z: Engineering AI Agents
一个 token 序列的
概率　等于　从第一个
到最后一个 token
每个 token 在给定前文
条件下的概率的连乘

CS329Z: Engineering AI Agents
class was about agents .
TheP(                     ) = 0.0377
The
TheP(                     |                  ) = 0.0001class
TheP(                     |                  ,                 ) = 0.0344classwas
…
TheP(                     |                  ,                 ,                ,                ,                )    0.0252class. was about agents
0.0377
0.0001
0.0344
…
x=
1.2e-17*在实践中，出于数值稳定性考虑，我们通常改取这些概率的对数之和。

CS329Z: Engineering AI Agents
这就是语言
模型

CS329Z: Engineering AI Agents
生成式与判别式
模型

CS329Z: Engineering AI Agents
学习区分类别　学习数据分布
-朴素贝叶斯
-扩散模型
-逻辑回归
-SVM
E.g. E.g.
图片来源：Akanksha Malhotra | medium.com

CS329Z: Engineering AI Agents
知识检测　像下面这样对 token 序列概率建模的语言模型，
是生成式的还是判别式的？
本意并不是出陷阱题，但这里的记号确实容易让人犯迷糊。

CS329Z: Engineering AI Agents
语言模型是生成式的，这意味着
我们可以从中采样。

CS329Z: Engineering AI Agents
语言模型采样

CS329Z: Engineering AI Agents
class was aboutThe
to
as
the
a
two
“
time
three
getting
how

CS329Z: Engineering AI Agents
was about
to
as
the
a
two
“
time
three
getting
how
P(               |               ,               ,               ,               ) = 0.3171 The classto was about
P(               |               ,               ,               ,               ) = 0.0491 The classas was about
P(               |               ,               ,               ,               ) = 0.036 The classthe was about
P(               |               ,               ,               ,               ) = 0.033 The classa was about
P(               |               ,               ,               ,               ) = 0.0147 The classtwo was about
P(               |               ,               ,               ,               ) = 0.0124The classhow was about
P(               |               ,               ,               ,               ) = 0.0101The classgetting was about
P(               |               ,               ,               ,               ) = 0.01 The classthree was about
P(               |               ,               ,               ,               ) = 0.0091 The classtime was about
P(               |               ,               ,               ,               ) = 0.0081 The class“ was about

CS329Z: Engineering AI Agents
was about
to 0.3171
as 0.0491
the 0.036
a 0.033
two 0.0147
how 0.0124
getting 0.0101
three 0.01
time 0.0091
“ 0.0081

CS329Z: Engineering AI Agents
was about to
be
begin
go
start
get
graduate
end
take
enter
become
0.1501
0.0855
0.0627
0.0496
0.0390
0.0342
0.0313
0.0220
0.0192
0.0180
我们并不总要去选概率最高的
下一个 token。存在多种不同的
采样（解码）策略。
•贪心
•核采样（top-p）
•Top-k
•……

CS329Z: Engineering AI Agents
class was aboutThe to begin .

CS329Z: Engineering AI Agents
温度（Temperature）
图片来源：https://towardsdatascience.com/
decoding-the-temperature-parameter-in-llms/
将所有概率
除以某个温度 T，
再重新归一化，
使概率之和
等于 1。

CS329Z: Engineering AI Agents
束搜索（Beam Search）
图片来源：https://medium.com/@chawthirisan/
beam-search-navigating-possibilities-with-controlled-
exploration-dde901e9baa7

CS329Z: Engineering AI Agents
采样的考量
•每种采样策略都有不同的权衡
•温度与 Top-p/Top-k 有助于提升多样性
•具体采用哪种策略取决于任务
•数学/代码更可预测（用更低的温度）
•创意写作可能受益于更高的多样性
•策略还取决于你的预算（束搜索的时间和
内存复杂度更高）

CS329Z: Engineering AI Agents
延伸阅读
•Decoding Strategies in Large Language Models: https://huggingface.co/
blog/mlabonne/decoding-strategies
•Tokenizers: https://huggingface.co/learn/llm-course/en/chapter2/4
•Generative Models: https://deepgenerativemodels.github.io/notes/
introduction/

CS329Z: Engineering AI Agents
语言模型架构
语言模型？　架构　训练　推理　面向智能体的 LLM

CS329Z: Engineering AI Agents
语言模型架构简史
•N-gram 模型（2010 年代以前）
•首个神经语言模型（2003）
•循环神经网络语言模型（2010）
•长短期记忆（LSTM；1997 年提出，2014 年起广泛用于语言模型）

CS329Z: Engineering AI Agents
Transformers
图片来源：DeltaNet Explained (Part III) |
Songlin Yang

CS329Z: Engineering AI Agents
Transformers：Attention Is All You Need（2017）　Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Lukasz Kaiser, Illia Polosukhin
图片来源：Attention Is All You Need
Decoder
Encoder

CS329Z: Engineering AI Agents
仅解码器（Decoder-only）Transformer
wasclass aboutThe

CS329Z: Engineering AI Agents
仅解码器（Decoder-only）Transformer
wasclass aboutThe
… … … …
嵌入

CS329Z: Engineering AI Agents
仅解码器（Decoder-only）Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
… +
位置
嵌入

CS329Z: Engineering AI Agents
仅解码器（Decoder-only）Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
… +
…
…
…
…

CS329Z: Engineering AI Agents
如果在这里跟丢了，本讲后面的大部分内容
都会让你非常困惑！
重要！请在这里集中注意力！

CS329Z: Engineering AI Agents
wasclass aboutThe
… … … …… + … + … +
… … … …
… +
…
…
…
…
注意力
层

CS329Z: Engineering AI Agents
wasclass aboutThe
… … … …… + … + … +
… … … …
… +
…
…
…
…
Layer Norm( )
注意力
层

CS329Z: Engineering AI Agents
注意力
层
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
矩阵
乘法，用于
得到 Q、K、V
激活值
…
…
…
…

CS329Z: Engineering AI Agents
注意力
层
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
+ +
X
… +
…
…
…
…

CS329Z: Engineering AI Agents
注意力
层
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
+ +
X
… +
因果
注意力
掩码
…
…
…
…

CS329Z: Engineering AI Agents
注意力
层
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
+ +
X
… +
)÷(
…
…
…
…

CS329Z: Engineering AI Agents
注意力
层
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
+ +
X
… +
)÷(
Softmax( )=
…
…
…
…

CS329Z: Engineering AI Agents
注意力
层
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
+ +
X
… +
)÷(
Softmax( )= X
…
…
…
…

CS329Z: Engineering AI Agents
)=
注意力
层
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
…
…
…
X
X÷
… +
Softmax(
矩阵
乘法，用于
投影回
模型的
维度
…
…
…
…

CS329Z: Engineering AI Agents
)=
注意力
层
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
…
…
…
X
X÷
… +
Softmax(
+
残差
连接
…
…
…
…

CS329Z: Engineering AI Agents
)=
注意力
层
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
…
…
…
X
X÷
… +
Softmax(
+
多头
注意力
层
…
…
…
…

CS329Z: Engineering AI Agents
)=
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
+ +
X
X÷
… +
Softmax(
多头
注意力
层
1. 多组
权重
矩阵
…
…
…
…

CS329Z: Engineering AI Agents
多头
注意力
层
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
+ +
X
X÷dk)=
… +
WQWQ WKWK WVWV
++ ++ ++
÷dk)=Softmax( ÷.
)=
1. 多组
权重
矩阵
…
…
…
…

CS329Z: Engineering AI Agents
多头
注意力
层
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
+ +
X
X÷dk)=
… +
WQWQ WKWK WVWV
++ ++ ++
÷dk)=Softmax( ÷.
)=
1. 多组
权重
矩阵
2. 拼接
注意力
输出
…
…
…
…

CS329Z: Engineering AI Agents
多头
注意力
层
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
…
…
…
X
X÷dk)=
… +
WQWQ WKWK WVWV
++ ++ ++
÷dk)=Softmax( ÷.
+
)=
1. 多组
权重
矩阵
2. 拼接
注意力
输出
3. 更大的
投影矩阵
…
…
…
…

CS329Z: Engineering AI Agents
多头
注意力
层
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
…
…
…
X
X÷dk)=
… +
WQWQ WKWK WVWV
++ ++ ++
÷dk)=Softmax( ÷.
+
)=
…
…
…
…

CS329Z: Engineering AI Agents
仅解码器（Decoder-only）
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
…
…
…
…
…
…
…
…

CS329Z: Engineering AI Agents
仅解码器（Decoder-only）
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
多头、因果
自注意力层
…
…
…
…
…
…
…
…

CS329Z: Engineering AI Agents
仅解码器（Decoder-only）
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
多头、因果
自注意力层
…
…
…
…
Layer Norm( )
…
…
…
…

CS329Z: Engineering AI Agents
仅解码器（Decoder-only）
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
多头、因果
自注意力层
…
…
…
…
Layer Norm( )
+
…
…
…
…

CS329Z: Engineering AI Agents
仅解码器（Decoder-only）
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
多头、因果
自注意力层
…
…
…
…
Layer Norm( )
+
前馈网络
…
…
…
…
…
…
…
…

CS329Z: Engineering AI Agents
仅解码器（Decoder-only）
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
多头、因果
自注意力层
…
…
…
…
Layer Norm( )
+
前馈网络
…
…
…
…
+
…
…
…
…

CS329Z: Engineering AI Agents
…
…
…
…
仅解码器（Decoder-only）
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
…
…
…
…

CS329Z: Engineering AI Agents
仅解码器（Decoder-only）
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
Transformer
块
× N
…
…
…
…
…
…
…
…

CS329Z: Engineering AI Agents
仅解码器（Decoder-only）
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
Transformer
块
× N
…
…
…
…
Layer Norm( )
LM Head
…
…
…
…

CS329Z: Engineering AI Agents
仅解码器（Decoder-only）
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
Transformer
块
× N
…
…
…
…
Layer Norm( )
LM Head
…
…
…
…
…
…
…
…

CS329Z: Engineering AI Agents
仅解码器（Decoder-only）
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
Transformer
块
× N
…
…
…
…
Layer Norm( )
LM Head
…
…
…
…
Softmax( )
…
…
…
…

CS329Z: Engineering AI Agents
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
Transformer
块
× N
…
…
…
…
Layer Norm( )
LM Head
…
…
…
…
Softmax( )
…Softmax( )…Softmax( ) …Softmax( )…Softmax( )
…
…
…
…

CS329Z: Engineering AI Agents
注意力 vs 循环
表格来源：Attention Is All You Need
顺序操作量为 O(1)，这对 GPU 上的并行训练意义重大！
序列长度上为 O(n²)，意味着长上下文的代价会变得很高。

CS329Z: Engineering AI Agents
Transformer 更好也更便宜
表格来源：Attention Is All You Need

CS329Z: Engineering AI Agents
线性注意力
图片来源：DeltaNet Explained (Part III) |
Songlin Yang

CS329Z: Engineering AI Agents
)=
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
X
X÷
… +
Softmax(
+
…
注意力
层
线性
注意力

CS329Z: Engineering AI Agents
)=
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
X
X÷
… +
Softmax(
+
…
线性
注意力

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
X
X
… +
+
…
线性
注意力
“Drop Softmax”

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
X
X
… +
+
…
线性
注意力
“Drop Softmax”
现在这里全部
都是线性运算！
我们可以改变
结合顺序。
改为先把 K 和
V 相乘。

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
…
线性
注意力

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
…
线性
注意力
X
S1

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
…
线性
注意力
X
S1
X

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
…
线性
注意力
X
S1
X
…+
WO
…
+

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
…
线性
注意力
更新
规则 X
S1
X
…+
WO
…
+

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
线性
注意力
更新
规则 X
S1
X
…+
WO
+
清除
不重要的
记忆

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
线性
注意力
更新
规则 X
S1
X
…+
WO
+
保存状态

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
线性
注意力
更新
规则 X
X
…+
WO
+
S1
classThe
…… +
…
…

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
线性
注意力
更新
规则 X
X
…+
WO
+
S1
classThe
…… +
…
…

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
线性
注意力
更新
规则 X
X
…+
WO
+
S1
classThe
…… +
…
…

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
线性
注意力
更新
规则 X
X
…+
WO
++
S1
classThe
…… +
…
…
S2
+

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
线性
注意力
更新
规则 X
X
…+
WO
++
S1
classThe
…… +
…
…
S2
+
…

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
线性
注意力
更新
规则 X
X
…+
WO
+
清除
不重要的
记忆
S2
class
…… +
…

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
线性
注意力
更新
规则 X
X
…+
WO
++
S2
classThe
…… +
…
S3
+
…
was
…… +
…
…

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
线性
注意力
更新
规则 X
X
…+
WO
++
S3
classThe
…… +
…
S4
+
…
was
…… +
…
…
about
…… +
…

CS329Z: Engineering AI Agents
线性注意力快得多，内存占用也更优
图片来源：Transformers are RNNs Fast
Autoregressive Transformers with Linear Attention

CS329Z: Engineering AI Agents
然而……它在更长上下文上更吃力
图片来源：RULER: What’s the Real Context
Size of Your Long-Context Language Models?

CS329Z: Engineering AI Agents
关于上下文长度的一点说明
无论是 Transformer 还是线性注意力，其实都没有强制严格的上下文长度……
唯一的约束来自模型处理位置嵌入的方式。
实践中，我们需要模型学会使用位置嵌入，
因此上下文长度受限于训练模型时所用的大小。

CS329Z: Engineering AI Agents
把这些串起来
图片来源：DeltaNet Explained (Part III) |
Songlin Yang

CS329Z: Engineering AI Agents
完整 Softmax 注意力 vs 线性注意力
完整 Softmax 注意力　线性注意力
- 上下文长度上为 O(n²)　- 上下文长度上为 O(n)
-所有 token 都能回看此前的
全部 token
-有利于长上下文
-新 token 只与一个压缩的
状态表示交互
-不利于长上下文
- KV Cache（内存）随 O(n) 增长　- 状态表示只占用
常数内存

CS329Z: Engineering AI Agents
实践中人们会混合使用全局注意力与线性注意力
图片来源：DeltaNet Explained (Part III) |
Songlin Yang

CS329Z: Engineering AI Agents
实践中人们会混合使用全局注意力与线性注意力
图片来源：DeltaNet Explained (Part III) |
Songlin Yang

CS329Z: Engineering AI Agents
Kimi K3
图片来源：Kimi K3: Open Frontier
Intelligence | arxiv 2607.24653
前馈网络
前馈网络
多头
（潜在）注意力
线性注意力

CS329Z: Engineering AI Agents
这些内容为什么对智能体很重要？
•智能体可能要处理极其漫长的上下文
•推理效率是构建智能体系统时的一项设计考量
•了解底层模型架构有助于你为自己的智能体应用
选对合适的模型
•围绕你所用模型的优缺点来开发 harness 与
脚手架，会让你成为更出色的智能体工程师！

CS329Z: Engineering AI Agents
LLM 训练
语言模型？　架构　训练　推理　面向智能体的 LLM

CS329Z: Engineering AI Agents
定义损失

CS329Z: Engineering AI Agents
The class was about how
agents work, and how to
build AI systems that use
tools, retrieve information,
and carry out tasks across
multiple steps…
训练数据（示例）
Engineering

CS329Z: Engineering AI Agents
class was aboutThe
to
as
the
a
two
“
time
three
getting
how

CS329Z: Engineering AI Agents
about
to
as
the
a
two
“
time
three
getting
how
0.3171
0.0491
0.036
0.033
0.0147
0.0124
0.0101
0.01
0.0091
0.0081
The class was about
how agents work…

CS329Z: Engineering AI Agents
about
to
as
the
a
two
“
time
three
getting
how
0.3171
0.0491
0.036
0.033
0.0147
0.0124
0.0101
0.01
0.0091
0.0081
The class was about
how agents work…

CS329Z: Engineering AI Agents
about
how 0.0124
The class was about
how agents work…

CS329Z: Engineering AI Agents
about
how 0.0124
The class was about
how agents work…
Loss = - log(0.0124) =1.907

CS329Z: Engineering AI Agents
交叉熵损失
对词表中的
每一个 token
当它就是数据中的
token 时取 1
当它不是数据中的
token 时取 0
该 token 的对数概率
token

CS329Z: Engineering AI Agents
预训练

CS329Z: Engineering AI Agents
数据
HTML
文本
抽取
 去重
语言识别
最终训练
数据
基于规则的
过滤器
质量
过滤器

CS329Z: Engineering AI Agents
数据
图片来源：DataComp-LM: In Search of the
Next Generation of Training Sets for Language
Models. arXiv:2406.11794.

CS329Z: Engineering AI Agents
数据
图片来源：Nemotron-CC-Math: A 133 Billion-
Token-Scale High Quality Math Pretraining
Dataset. arXiv:2508.15096

CS329Z: Engineering AI Agents
AnimeSuki Forum (
-   Suggestions (
-   -   trying something new (
tedybearsoka 2013-06-27 00:21
trying something new
anybody know of a hacking anime. ide like it to involve a person who is a legendary hacker or
something like that.the only other thing is can the anime be dubbed (well actually ide prefer it to be
dubbed) :)
SeijiSensei 2013-06-27 08:07
Watch the movie Summer Wars. It's been dubbed by Funimation.
All the kids in the extraordinary Dennou Coil are hackers of varying skills. It's only subtitled, though.
Shirow Masamune's Real Drive also has hacking, but it's presented in an very unconventional way.
Also subtitled.
Of course, there's always the .hack series based on the video game franchise. It was dubbed by
It's 7 a.m. at the Culinary Institute of America at Greystone. Chef John Diﬁlippo is in front of his
baking and pastry class, explaining the diﬀerence between a pie and a tart. “This is not a pie, it’s a
tart,” he tells the students, who are surprisingly alert and maybe even a little hyper for so early in the
morning. They lean forward in their seats. “A tart is more reﬁned than a pie, while a pie is more rustic,”
he tells them. RECIPE: Pear ...
Register to view this Article
Why Register for FREE?
Already registered? here.
Next: , Previous: DTIME, Up: Intrinsic Procedures
8.48 EOSHIFT — End-oﬀ shift function
EOSHIFT(ARRAY , SHIFT[,BOUNDARY , DIM]) performs an end-oﬀ shift on elements of ARRAY along
the dimension of DIM. If DIM is omitted it is taken to be 1. DIM is a scaler of type INTEGER in the
range of 1 /leq DIM /leq n) where n is the rank of ARRAY . If the rank of ARRAY is one, then all
elements of ARRAY are shifted by SHIFT places. If rank is greater than one, then all complete rank
one sections of ARRAY along the given dimension are shifted. Elements shifted out one end of each
rank one section are dropped. If BOUNDARY is present then the corresponding value of from
BOUNDARY is copied back in the other end. If BOUNDARY is not present then the following are
copied in depending on the type of ARRAY .
Array Type Boundary Value
Numeric 0 of the type and kind of ARRAY .
Logical .FALSE..
Character(len) len blanks.
数据
Engineering
来自 DCLM 的数据示例

CS329Z: Engineering AI Agents
数据
图片来源：The Pile: An 800GB Dataset of Diverse
Text for Language Modeling. arXiv: 2101.00027

CS329Z: Engineering AI Agents
数据混合
图片来源：Olmix: A Framework for Data
MixingThroughout LM Development | arxiv 2602.12237

CS329Z: Engineering AI Agents
中期训练（Midtraining）
Engineering

CS329Z: Engineering AI AgentsEngineering
调整数据配比，使其更聚焦于
你的目标领域（数学、代码等）
图片来源：Curating 25 Trillion Tokens for LLM
Pretraining | https://openathena.ai

CS329Z: Engineering AI AgentsEngineering Image Credit: The Finetuner's Fallacy: When to
Pretrain with Your Finetuning Data.  arxiv 2603.16177
把更多目标领域的数据
混入“预训练”往往会有帮助

CS329Z: Engineering AI AgentsEngineering
 图片来源：Midtraining Bridges Pretraining and
Posttraining Distributions.  arxiv 2510.14865

CS329Z: Engineering AI Agents
后训练

CS329Z: Engineering AI Agents
指令微调
图片来源：Scaling Instruction-Finetuned
Language Models.  arxiv 2210.11416

CS329Z: Engineering AI Agents
从人类偏好中学习
图片来源：Training language models to follow
instructions with human feedback.  arxiv 2203.02155

CS329Z: Engineering AI Agents
人类反馈存在的问题
幻灯片参考：CS329X
•人类标注者可能不可靠
•每个人的偏好各不相同
•会给模型优化带来不良激励（谄媚、
故作权威）
•数据本身的获取方式可能有悖伦理

CS329Z: Engineering AI Agents
基于可验证奖励的
强化学习（RLVR）
•让奖励变得可验证
•非常适合数学和代码！
•需要小心验证器的
设计
可验证奖励
-单元测试
-Lean 证明
-精确匹配
-系统状态
-……
图片来源：DeepSeekMath: Pushing the Limits of Mathematical
Reasoning in Open Language Models | arxiv 2402.03300

CS329Z: Engineering AI Agents
面向智能体的专门训练（例如 SWE-Smith）
图片来源：SWE-smith: Scaling Data for Software
Engineering Agents | arxiv 2504.21798

CS329Z: Engineering AI Agents
SWE-Smith
图片来源：SWE-smith: Scaling Data for Software
Engineering Agents | arxiv 2504.21798

CS329Z: Engineering AI Agents
LLM 推理
语言模型？　架构　训练　推理　面向智能体的 LLM

CS329Z: Engineering AI Agents
Prefill 与 Decode

CS329Z: Engineering AI Agents
GPU
图片来源：https://developer.nvidia.com/blog/cuda-
refresher-reviewing-the-origins-of-gpu-computing/

CS329Z: Engineering AI Agents
Roofline 性能模型
图片来源：https://docs.nersc.gov/tools/
performance/rooﬂine/

CS329Z: Engineering AI Agents
Prefill 与 Decode
图片来源：https://huggingface.co/blog/tngtech/llm-
performance-preﬁll-decode-concurrent-requests

CS329Z: Engineering AI Agents
)=
Preﬁll
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
…
…
…
X
X÷
… +
Softmax(
+
…
…
…
…

CS329Z: Engineering AI Agents
)=
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
X
X÷
… +
Softmax(
+
…
Decode

CS329Z: Engineering AI Agents
)=
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
X
X÷
… +
Softmax(
+
清除
不重要的
记忆
Decode

CS329Z: Engineering AI Agents
)=
classThe
… …
+
… +
… …
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
X
X÷
… +
Softmax(
+
…
Decode

CS329Z: Engineering AI Agents
)=
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
X
X÷
… +
Softmax(
+
清除
不重要的
记忆
class
…… +
…
Decode

CS329Z: Engineering AI Agents
)=
wasclassThe
… … …
+
… + … +
… … …
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO…
X
X÷
… +
Softmax(
+
…
Decode

CS329Z: Engineering AI Agents
)=
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
X
X÷
… +
Softmax(
+
清除
不重要的
记忆
class
…… +
…
was
…… +
…
Decode

CS329Z: Engineering AI Agents
)=
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
X
X÷
… +
Softmax(
+
…
Decode

CS329Z: Engineering AI Agents
)=
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
X
X÷
… +
Softmax(
+
清除
不重要的
记忆
wasclass aboutThe
… … …… + … + … +
… … …
Decode

CS329Z: Engineering AI Agents
wasclass aboutThe
… … … …… + … + … +
… … … …
… +
KT
V KV Cache

CS329Z: Engineering AI Agents
Roofline 性能模型
图片来源：https://docs.nersc.gov/tools/
performance/rooﬂine/
PreﬁllDecode

CS329Z: Engineering AI Agents
指标
图片来源：https://docs.nersc.gov/tools/
performance/rooﬂine/

CS329Z: Engineering AI Agents
投机解码
图片灵感来源：Speed Up LLM Inference with
Speculative Decoding | medium.com
aupon timeOnce
草稿
模型
草稿
模型
草稿
模型
草稿
模型
timea thereupon
aupon timeOnce
timea thereupon
目标模型

CS329Z: Engineering AI Agents
投机解码
图片来源：Accelerating Large Language Model
Decoding with Speculative Sampling | arxiv 2302.01318
有些领域比其他领域
更好预测

CS329Z: Engineering AI Agents
推理时扩展（测试时扩展）

CS329Z: Engineering AI Agents
思维链（Chain-of-Thought）
图片来源：Chain-of-Thought Prompting Elicits
Reasoning in Large Language Models | arxiv 2201.11903

CS329Z: Engineering AI Agents
推理 LLM
一件夹克售价 80 美元。商店先将
价格提高 25%，随后又按新价格
打 25% 的折扣。
最终价格是多少？
提价 25% 之后，夹克的
价格为：
$80 × 1.25 = $100。
25% 的折扣作用于
这个新价格：
$100 × 0.75 = $75。
传统 LLM
图片灵感来源：https://magazine.sebastianraschka.com/p/
controlling-reasoning-eﬀort-in-llms
查询
先加 25% 再减 25%，看起来正好相互抵消，
因此最终价格似乎应该是
80 美元。

等等……要使这种抵消成立，两个百分比必须基于同一个
基数。而这里，折扣是作用在提价后的
价格上的。

所以涨价部分是 80 美元的 25%，即 20 美元，
价格变为 100 美元。然后折扣是 100 美元的
25%，即 25 美元，价格变为 75 美元。

核对一下：$80 + $20 − $25 = $75。没问题。

夹克的最终价格是 75 美元，比原价
低 5 美元。
推理 LLM

CS329Z: Engineering AI Agents
推理 LLM
图片来源：https://magazine.sebastianraschka.com/p/
controlling-reasoning-eﬀort-in-llms

CS329Z: Engineering AI Agents 图片来源：https://openai.com/index/introducing-
gpt-6-sol-and-luna/
中
最高
低

CS329Z: Engineering AI Agents
设置推理级别（GPT-OSS）
系统提示词
Reasoning: low
系统提示词
Reasoning: medium
系统提示词
Reasoning: high
用户提示词
Solve this math problem...

CS329Z: Engineering AI Agents
一些具体做法：
Inkling（Thinking Machines）
推理力度低时把 Lambda 调高
推理力度高时把 Lambda 调低
Kimi K3（Moonshot）
答对奖励为 1，答错为 0，
答错且超出预算则为 -1
学生
通用任务
教师（高）
通用任务
教师（中）
通用任务
教师（低）
通用智能体
教师（高）
通用智能体
教师（中）
通用智能体
教师（低）
编码智能体
教师（高）
编码智能体
教师（中）
编码智能体
教师（低）
多教师蒸馏

CS329Z: Engineering AI Agents
通过重复采样进行扩展
图片来源：Large Language Monkeys: Scaling Inference
Compute with Repeated Sampling | arxiv 2407.21787

CS329Z: Engineering AI Agents
通过重复采样进行扩展
图片来源：Large Language Monkeys: Scaling Inference
Compute with Repeated Sampling | arxiv 2407.21787

CS329Z: Engineering AI Agents
没有验证器怎么办？自洽性（Self-Consistency）
图片来源：Self-Consistency Improves Chain of Thought
Reasoning in Language Models | arxiv 2203.11171

CS329Z: Engineering AI Agents
没有验证器怎么办？自洽性（Self-Consistency）
图片来源：Self-Consistency Improves Chain of Thought
Reasoning in Language Models | arxiv 2203.11171

CS329Z: Engineering AI Agents
面向智能体的 LLM
语言模型？　架构　训练　推理　面向智能体的 LLM

CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
结构化 I/O

CS329Z: Engineering AI Agents
结构化 I/O 的动机
图片来源：https://bair.berkeley.edu/blog/2024/02/18/
compound-ai-systems/
需要一份共享契约，规定这些系统组件之间如何通信。

CS329Z: Engineering AI Agents
受约束解码
强制语言模型按特定结构输出
图片来源：SGLang: Eﬃcient Execution of Structured
Language Model Programs | arxiv 2312.07104

CS329Z: Engineering AI Agents
受约束解码
强制语言模型按特定结构输出
图片来源：SGLang: Eﬃcient Execution of Structured
Language Model Programs | arxiv 2312.07104
SGLang 用有限状态机进行解码（此外还有其他优化）

CS329Z: Engineering AI Agents
DSPy 签名
图片来源：https://dspy.ai/current/

CS329Z: Engineering AI Agents
DSPy 签名：一窥内部　System Prompt
用户提示词
[[ ## message ## ]]
I'm Sarah(sarah@acme.co). Meet Thursday?
Respond with the corresponding output ﬁelds, starting with the ﬁeld `[[ ## name ## ]]`, then `[[ ## email ## ]]` (must be formatted as a valid Python Union[str,
NoneType]), then `[[ ## intent ## ]]` (must be formatted as a valid Python Literal['meeting', 'intro', 'follow-up']), and then ending with the marker for `[[ ##
completed ## ]]`.
Your input ﬁelds are:
1. `message` (str):
Your output ﬁelds are:
1. `name` (str):
2. `email` (Union[str, NoneType]):
3. `intent` (Literal['meeting', 'intro', 'follow-up']):
All interactions will be structured in the following way, with the appropriate values ﬁlled in.
[[ ## message ## ]]
{message}
[[ ## name ## ]]
{name}
[[ ## email ## ]]
{email}        # note: the value you produce must adhere to the JSON schema: {"anyOf": [{"type": "string"}, {"type": "null"}]}
[[ ## intent ## ]]
{intent}        # note: the value you produce must exactly match (no extra characters) one of: meeting; intro; follow-up
[[ ## completed ## ]]
In adhering to this structure, your objective is:
        Extract contact info.

CS329Z: Engineering AI Agents
约束模型：分类器　在嵌入之上训练一个小输出头，把嵌入映射到类别标签
图片来源：https://jalammar.github.io/a-visual-guide-to-
using-bert-for-the-ﬁrst-time/

CS329Z: Engineering AI Agents
约束模型：System One Models
眼下的流行说法，但大致就是带可调选项的分类器（用于“决策”）
图片来源：https://contrastive-lm.notion.site/

CS329Z: Engineering AI Agents
Example: Tool Calling
图片来源：Toolformer: Language Models Can
Teach Themselves to Use Tools | arxiv 2302.04761

CS329Z: Engineering AI Agents
上下文工程

CS329Z: Engineering AI Agents 图片来源：https://www.anthropic.com/engineering/
eﬀective-context-engineering-for-ai-agents

CS329Z: Engineering AI Agents
智能体的上下文里放些什么？
•系统提示词
•消息历史
•记忆
•工具调用结果
•附加文件

CS329Z: Engineering AI Agents
为什么不把所有东西都放进去？上下文腐烂（Context Rot）
图片来源：OOLONG: Evaluating Long Context
Reasoning and Aggregation Capabilities | arxiv 2511.02817

CS329Z: Engineering AI Agents
为什么不把所有东西都放进去？上下文腐烂（Context Rot）
图片来源：OOLONG: Evaluating Long Context
Reasoning and Aggregation Capabilities | arxiv 2511.02817

CS329Z: Engineering AI Agents
构建上下文并没有唯一的方法，
这一点你在 HW1 中
会亲自实验。
这里我们只提供一些实用技巧
与考量。
图片来源：OOLONG: Evaluating Long Context
Reasoning and Aggregation Capabilities | arxiv 2511.02817

CS329Z: Engineering AI Agents
避免臃肿
图片来源：https://arena.ai/blog/coding-agents-harness-tax
有时寥寥几个工具就足够了。Pi 只有 read、write、edit 和 bash。

CS329Z: Engineering AI Agents
避免臃肿
图片来源：https://developer.nvidia.com/blog/build-a-rag-
agent-with-nvidia-nemotron/
用检索找回最相关的记忆或文件
下一讲会详细展开！

CS329Z: Engineering AI Agents
wasclass aboutThe
… … … …… + … + … +
… … … …
… +
KT
V
顺序追加
避免使 KV Cache 失效

CS329Z: Engineering AI Agents
wasclassThe
… … …… + … +
… … …
… +
KT
V KV Cache
顺序追加
避免使 KV Cache 失效
实际上
…
…
… +
所有这些位置嵌入都变了。
已失效

CS329Z: Engineering AI Agents
用实验来评测上下文方面的选择
你可以搭建基准/评测来测试你的改动
图片来源：Toolformer: Language Models Can Teach
Themselves to Use Tools | arxiv 2302.04761

CS329Z: Engineering AI Agents
上下文压缩（Compaction）
•等到需要压缩时，上下文已经增长得极长。
•新的决策是：新上下文里保留什么。
•保留太多，很快就得再次压缩。
•丢掉太多，又可能丢失完成任务所需的关键上下文。
图片来源：https://www.threads.com/@therundownai

CS329Z: Engineering AI Agents
 图片来源：Recursive Language Models | arxiv 2512.24601
另一种思路：
递归语言模型
（RLM）

CS329Z: Engineering AI Agents 图片来源：https://alexzhang13.github.io/blog/2025/rlm/
递归语言模型（RLM）

CS329Z: Engineering AI Agents
总结
语言模型？　架构　训练　推理　面向智能体的 LLM

CS329Z: Engineering AI Agents
•什么是语言模型？
•语言模型架构（Transformer、线性注意力）
•语言模型训练（预训练、中期训练、后训练、智能体
训练）
•语言模型推理（Prefill/Decode、推理时扩展）
•面向智能体的 LLM（结构化 I/O、上下文工程）
总结

CS329Z: Engineering AI Agents
周三见，下一讲讲 RAG！
