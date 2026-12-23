---
title: "检索增强生成（RAG）"
title_en: "Retrieval-Augmented Generation (RAG)"
source: https://web.stanford.edu/class/cs329z/slides/lecture03.pdf
date: 2026-09-30
pages: 63
crawled: 2026-12-10
translated: 2026-12-23
---

# 检索增强生成（RAG）（Retrieval-Augmented Generation (RAG)）

> PDF 讲义文本抽取：[lecture03.pdf](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf) · Stanford CS329Z

CS 329Z:Engineering AI Agents
RAG + 智能体
Diyi Yang

课程通知
• 候补与旁听
• 算力（见 Canvas/邮件）
• Office hours（混合形式：一半 Zoom，一半线下）
• Homework 1 将于 10 月 5 日发布
• 项目提案 10 月 9 日截止
2

本讲概览
● 项目（5 分钟）
● 为什么需要 RAG（5 分钟）
● RAG 流水线（10 分钟）
● 索引：分块、上下文检索（15 分钟）
● 检索：BM25、DPR、ColBERT（20 分钟）
● Agentic RAG：Self-RAG、Search-R1（10 分钟）
● 失败模式（15 分钟）
3

选一个你感兴趣的主题
• 你的智能体做什么任务？
• 驱动它的研究问题是什么？
• 它需要什么数据或 API？
• 你会使用哪些框架？
• 你将如何评测它？
4

选一个你感兴趣的主题
• 目标：设计、构建并评测一个属于你自己的智能体系统
• 方向：构建智能体（检索、工具使用、记忆、多智能体系统、优化）、
智能体所需的数据，或者对智能体进行评测并保障其安全。
• 严格的评测：
• 只成功一次的 demo 拿不到高分
• 尽早定义：任务、数据从哪里来、什么算成功
• 度量：代码评分器、LLM-as-judge、人工打分或组合使用
• 报告：大量任务、基线，以及智能体在哪里失败、为什么失败
5

CS329Z 课程项目示例主题
研究主题
从成本、延迟和安全性角度评测智能体
适应新工具、API 或 UI
对提示词注入和工具错误的鲁棒性
智能体为何误用工具
从少量数据中学习工具使用
解读智能体行为
长尾与长程边界情况
人-智能体/智能体-智能体组队
多智能体系统、记忆、规划、
监督、reward hacking
6
示例点子
把截止日期写进你日历的课程大纲阅读器
下季度课程表优化器
研究论文发现与摘要智能体
校园活动聚合与推荐器
专攻某一代码库、框架
或语言的编码智能体
对现有智能体的严格评测，
暴露其失败模式

项目组队与关键考量
• 建议 1-3 人
• 在团队成员间明确分工
• 有任何需要尽管联系我们
• 尽管和邻座交流，或使用 Ed Discussion
• 考虑数据、智能体框架、算力和评测手段的
可获得性
• 示例项目点子本周晚些时候发布
7

成功项目的建议
• 尽早开始、每周推进，而不是最后赶工
• 先把数据搞定！
• 有一个清晰、定义明确的研究问题（有创意的更佳）
• 结果应能让我们学到东西
• 把结果展示和可视化做好
• 来 Office hours 找我们聊！
8

本讲概览
● 项目（5 分钟）
● 为什么需要 RAG（5 分钟）
● RAG 流水线（10 分钟）
● 索引：分块、上下文检索（15 分钟）
● 检索：BM25、DPR、ColBERT（20 分钟）
● Agentic RAG：Self-RAG、Search-R1（10 分钟）
● 失败模式（15 分钟）
学习目标：了解 RAG 流水线如何搭建、在哪里
出问题，索引什么，以及如何检索
9

为什么需要检索？
“这周哪个 Office hours 人最少？”
10
仅用 LLM
“试试周三下午的
场次——周中的
时段通常
最清静。”
LLM + 检索
检索到：“排队记录，最近 3 周——
周二下午 4 点：平均 14 人等候；周四上午 9 点：3 人。”
“周四上午 9 点——你前面
大约有 3 位同学。”

用检索弥补 LM 的短板
• 与其要求 LM 记住一切，我们能否在恰好的时机
• 向 LM 提供相关且有用的内容？
• 检索是识别这类相关信息的一种
• 常见机制。
• 动态：向检索系统更新/添加文档很容易
• 可解释：LM 可以生成指向所检索文档的指针，
• 便于人类校验其生成内容（引用）

检索常用于开放域问答
文档
阅读器
文档
检索器
833,500
https://github.com/facebookresearch/DrQA
Chen et al., 2017. Reading Wikipedia to Answer Open-domain Questions
1933 年华沙有多少
居民说波兰语？

检索器-阅读器框架
输入：一个大型文档集合 𝒟 = 𝐷1, 𝐷2, … , 𝐷𝑁 以及 𝑄
输出：一个答案字符串 𝐴
这是一个阅读理解问题！
K 是预先定义的（例如 100）检索器：𝑓(𝒟, 𝑄) ⟶ 𝑃1, … , 𝑃𝐾
阅读器：　　𝑔(𝑄, {𝑃1, … , 𝑃𝐾}) ⟶ 𝐴
检索器 = 一个标准的 TF-IDF 信息检索稀疏模型（固定模块）
阅读器 = 一个神经阅读理解模型
• 既可以在 SQuAD 及其他远程监督 QA 数据集上训练
• 也可以是零样本 LLM（ChatGPT 等）

检索增强生成（RAG）
另见 REALM、DPR 等工作。[Lewis et al., 2021]

本讲概览
● 为什么需要 RAG（5 分钟）
● RAG 流水线（10 分钟）
● 索引：分块、上下文检索（15 分钟）
● 检索：BM25、DPR、ColBERT（20 分钟）
● Agentic RAG：Self-RAG、Search-R1（10 分钟）
● 失败模式（15 分钟）
15

深入剖析 RAG
● 一个检索器 𝑝(𝑧|𝑥)，为查询 𝑥 返回 top-K 段落
● 一个生成器 𝑝(𝑦|𝑥, 𝑧)，在给定查询 𝑥 和检索到的
段落 𝑧 的情况下，一次一个 token 地写出答案
16
按检索器给该段落评出的可能性高低，
对每个段落的答案加权
RAG-Sequence：选定一个段落，用它生成整个答案。
RAG-Token：在答案的每个 token 处重新挑选段落
𝑝(𝑦|𝑥) ≈ ෍
𝑧∈top−𝐾
𝑝(𝑧|𝑥)𝑝(𝑦|𝑥, 𝑧)

深入剖析 RAG
● 一个检索器 𝑝(𝑧|𝑥)，为查询 𝑥 返回 top-K 段落
● 一个生成器 𝑝(𝑦|𝑥, 𝑧)，在给定查询 𝑥 和检索到的
段落 𝑧 的情况下，一次一个 token 地写出答案
● 联合训练检索器与生成器，以最小化负边际
对数似然 σ𝑗 −log 𝑝(𝑦𝑗|𝑥𝑗)
17

检索器：DPR
● 一个检索器 𝑝(𝑧|𝑥)，为查询 𝑥 返回 top-K 段落
18
𝑝(𝑧|𝑥) ∝ exp(𝐝(𝑧)⊤ 𝐪(𝑥)) 𝐝(𝑧) = BERT𝑑(𝑧), 𝐪(𝑥) = BERT𝑞(𝑥)
• top-𝑘(𝑝(· |𝑥))：得分最高的 k 个段落，
用最大内积搜索（MIPS）求解

生成器：BART
● 一个生成器 𝑝(𝑦|𝑥, 𝑧)，在给定查询 𝑥 和检索到的
段落 𝑧 的情况下，一次一个 token 地写出答案
● 生成器可以用任意 encoder-decoder 来建模
● 从 BART 生成时，会把 𝑥 和 𝑧 拼接起来
19

RAG 在开放域问答上的表现
20
RAG 在 Natural Questions（NQ）、TriviaQA
（TQA）、WebQuestions（WQ）和
CuratedTrec（CT）上的结果，使用 Exact Match 分数
针对 Jeopardy 问题
生成任务的人类
评估

RAG 的不同变体
22
(Gao et al, 2024)

本讲概览
● 为什么需要 RAG（5 分钟）
● RAG 流水线（10 分钟）
● 索引：分块、上下文检索（15 分钟）
● 检索：BM25、DPR、ColBERT（20 分钟）
● Agentic RAG：Self-RAG、Search-R1（10 分钟）
● 失败模式（15 分钟）
23

什么造就好的检索器？嵌入
类型　示例　一个向量覆盖
静态词向量　word2vec、GloVe　一个词型
上下文　BERT、RoBERTa　上下文中的一个 token
段落　Sentence-BERT、DPR、E5　一个块
多模态　CLIP　文本或图像，共享空间
图　node2vec、GNN 编码器　一个节点或关系
检索既需要每个块有一个固定维度的向量，也需要一个相似度
度量（余弦或内积）。

分块：检索的基本单元
固定大小分块：
● 按大小切分（例如 100–500 个 token）
○ 太小：向量缺乏上下文
○ 太大：一个向量把多个主题平均掉了
● 重叠：10–20%；分块边界处不丢句子
语义分块：按逻辑边界（如句子、章节）切分
上下文增强分块：为每个块附带额外的元数据或摘要
AI 驱动的动态分块：用 LLM 检测自然断点
25https://community.databricks.com/t5/technical-blog/the-ultimate-guide-to-chunking-strategies-for-rag-applications/ba-p/113089

分块：同一段文本，三种切法
26
评分。项目里程碑截止于第 6 周周四 23:59。迟交天数不可
用于里程碑。最终报告截止于第 10 周。
固定大小分块（50 个 token）
… 项目里程碑截止于
第 6 周周四
23:59。迟交天数不可
用于里程碑 …
固定大小分块 + 重叠
… 项目里程碑截止于
第 6 周周四 23:59。
… 截止于第 6 周周四
23:59。迟交天数不可
用于 …
按结构（按标题切分）
评分——里程碑：第 6 周
周四 23:59。迟交天数：
里程碑不可用。
最终报告：第 10 周。

为什么需要上下文检索
27
块
“公司收入较上一季度
增长了 3%。”
上下文化后的块
“来自 ACME Corp 2023 年 Q2 的 SEC
文件；2023 年 Q1 收入为 3.14 亿美元。
公司收入较上一季度
增长了 3%。”
查询：“ACME Corp 2023 年 Q2 的收入增长是多少？”

上下文检索
28
https://www.anthropic.com/engineering/contextual-retrieval
混合检索：嵌入捕捉
语义，TF-IDF/BM25
捕捉精确词项；
结果被合并

上下文检索
29
https://www.anthropic.com/engineering/contextual-retrieval
{{WHOLE_DOCUMENT}}
Here is the chunk we want to situate
within the whole document
{{CHUNK_CONTENT}}
Please give a short succinct context to
situate this chunk within the overall
document for the purposes of improving
search retrieval of the chunk. Answer
only with the succinct context and
nothing else.

上下文嵌入降低了检索失败率
30

Late Chunking
• Late chunking：用长上下文
编码器嵌入整个文档；然后
对每个块跨度内的 token
向量做均值池化
（mean pooling）
• 与上下文检索相比：
不需要 LLM 调用，每个块也不
增加 token；上下文
都承载在向量里
31
(Günther et al., 2024)

不同块大小下长 Late Chunking 的检索结果
32

层级化/树结构索引：RAPTOR
33
• 对于答案散落在整篇文档各处的问题，单一块表示无能为力
• 自下而上建树：嵌入块 → 聚类 → 用 LLM 汇总每个簇
→ 嵌入摘要 → 重复
• 跨层级检索：细节问题匹配叶子，主题问题匹配中间节点
(Sarthi et al., 2025)

灰姑娘问题：Q1“故事的中心主题是什么？”和 Q2“她是如何找到幸福结局的？”
高亮 = RAPTOR 的选择；箭头 = DPR 的叶子。
RAPTOR 的上下文通常已经包含 DPR 的上下文，要么直接包含，要么藏在某条摘要里。
层级化/树结构索引：RAPTOR

GraphRAG：在 LLM 构建的图上以查询为中心
(Edge et al., 2024)
检测到的图社区

GraphRAG：更多变体（Han et al., 2025）
36

向量搜索
• 任务：给定一个查询向量，返回 N 个块向量中的 top-k
• 精确搜索：暴力扫描，每次查询 𝑂(𝑁 ⋅ 𝑑)
• 近似最近邻（ANN）：用一点召回换取大量速度
○ 倒排文件索引（IVF）：对索引做聚类，只探测最近的质心
○ 乘积量化（PQ）：把每个向量压缩成一个短码
○ HNSW：多层邻近图，从粗层开始贪心下降

HNSW
(Hierarchical Navigable Small World)
• 层：所有向量在最底层，
越往上采样越稀
• 搜索：从顶层开始，向查询
方向贪心跳，卡住就
下降一层
• 快：约 log N 跳，高召回

HNSW
图是如何构建的（备查页）
• 一次插入一个向量
• 随机选定其最高层：大多数
节点留在第 0 层，少数到达顶层
• 在每一层连接它：M 个最近邻，
外加一条跨到另一个簇的启发式连接，
让贪心游走不会
被困住

本讲概览
● 为什么需要 RAG（5 分钟）
● RAG 流水线（10 分钟）
● 索引：分块、上下文检索（15 分钟）
● 检索：BM25、DPR、ColBERT（20 分钟）
● Agentic RAG：Self-RAG、Search-R1（10 分钟）
● 失败模式（15 分钟）
40

不同类型的检索器
我们的检索系统该如何检索相关段落？
● 词重叠（BM25）
● 向量检索（DPR、句向量）
● 其他神经检索系统（ColBERT）

BM25：使用最广泛的方法（至今仍是）
score(𝐷, 𝑄)  =  ෍
𝑖=1
𝑛
IDF(𝑞𝑖) · 𝑓(𝑞𝑖, 𝐷) · 𝑘1  +  1
𝑓(𝑞𝑖, 𝐷) + 𝑘1  · 1 −  𝑏 +  𝑏 · |𝐷|
avgdl
IDF(𝑞𝑖)  =  ln 𝑁 −  𝑛(𝑞𝑖) +  0.5
𝑛(𝑞𝑖) +  0.5
𝑞𝑖 在 𝐷 中出现的频率
文档长度 vs. 平均长度
集合中的文档总数
包含 𝑞𝑖 的文档数
𝑞𝑖 有多稀有

IDF 对比与词频饱和
图片来源：https://mbrenndoerfer.com/writing/bm25-search-algorithm-elasticsearch-implementation

DPR：稠密段落检索（Karpukhin et al., 2020）
44

DPR：稠密段落检索（Karpukhin et al., 2020）
45

给检索器打分：Hit@k、Failed@k、nDCG@k
Hit@𝑘 = 1
𝑄 ෍
𝑞∈𝑄
𝟙 𝑅𝑞 ∩ Top𝑘 𝑞 ≠ ∅
Failed@𝑘 = 1
𝑄 ෍
𝑞∈𝑄
𝟙 𝑅𝑞 ∩ Top𝑘 𝑞 = ∅ = 1 − Hit@𝑘
nDCG@𝑘 = 1
𝑄 ෍
𝑞∈𝑄
DCG𝑞@𝑘
IDCG𝑞@𝑘 DCG𝑞@𝑘 = ෍
𝑖=1
𝑘
rel𝑞,𝑖
log2 𝑖 + 1
若 top k 中有任一相关段落则为 1，否则为 0
在 top k 中的位置无关紧要
top k 中没有相关段落的查询
按理想排序的 DCG 归一化
排名第 i 位段落的相关度
按排名位置打折

给检索器打分：MRR@k、Recall@k
MRR@𝑘 = 1
𝑄 ෍
𝑞∈𝑄
1
rank𝑞
Recall@𝑘 = 1
𝑄 ෍
𝑞∈𝑄
𝑅𝑞  ∩ Top𝑘(𝑞)
𝑅𝑞
第一个相关段落的排名
若不在 top k 中记为 0
在 top k 中找到的相关段落
该查询的所有相关段落
对所有查询取平均

DPR 在 5 个数据集中的 4 个上击败 BM25（Karpukhin et al., 2020）
训练：使用批内负样本 + BM25 困难负样本的对比损失
48
测试集上的 Top-20 与 Top-100 检索准确率。Single 与 Multi 表示我们的稠密
段落检索器（DPR）分别用单个或合并的训练数据集训练

1,000 对问答就足以击败 BM25
无需额外预训练：DPR
端到端上也胜过
ORQA 和 REALM

混合搜索与倒数排名融合
• 两种方法的失败方式不同：BM25 漏掉改写，稠密检索漏掉
罕见字面量（如错误码、商品 ID）
• 混合搜索：两个检索器都跑，然后融合两个排名列表
• 倒数排名融合：合并位置而不是原始分数
o 无需按语料调参，且适用于任意数量的检索器
50
RRF(𝑑) = ෍
𝑟∈𝑅
1
𝑘 + rank𝑟(𝑑) 𝑘 = 60

交叉编码器与重排序
• 双编码器（检索）：查询和段落分别编码
• 交叉编码器（重排序）：查询和段落一起过模型，
两者之间做完整注意力
51
(Humeau et al., 2020)

迟交互：为 token 打分，而非为文档打分
52
迟交互（late interaction）：每个 token 保留一个向量，查询和
段落独立编码，只在打分时交互；打分采用 MaxSim
𝑆q,d = ෍
𝑖∈q
max
𝑗
𝐪𝑖 ⋅ 𝐝𝑗

ColBERT 的总体架构
Khattab, Omar, and Matei Zaharia. "Colbert: Efficient and effective passage search via contextualized late interaction over bert." SIGIR 2020.

ColBERT 与其他方法的对比

快与慢的检索器
检索器　离线预计算
　查询延迟　赢在　败在
BM25（稀疏）　倒排索引　62 毫秒　快　精确词项：ID、
名称、错误码
改写、
同义词
DPR（双编码器）　每段落
一个向量　数十毫秒　快　语料
规模上的语义匹配
罕见字面量；需要
标注对
ColBERT
（迟交互）
每 token 一个
向量
端到端 458 毫秒
中
规模化的 token 级
证据
索引大小：按 token
而非文档
交叉编码器
（BERT-base）　无　每 1k 段落
10,700 毫秒　慢
短名单上的
准确率
无法扫描
整个语料库
延迟数据来自 Khattab & Zaharia (2020)，MS MARCO；DPR 来自 Karpukhin et al. (2020)，硬件不同

本讲概览
● 为什么需要 RAG（5 分钟）
● RAG 流水线（10 分钟）
● 索引：分块、上下文检索（15 分钟）
● 检索：BM25、DPR、ColBERT（20 分钟）
● Agentic RAG：Self-RAG、Search-R1（10 分钟）
● 失败模式（15 分钟）
56

Agentic RAG：循环中的检索
到目前为止讲的一切都能回答好一个问题。它们都不能
决定是否检索、问什么、何时停止。
• 检索应该是智能体采取的一种行动
• 三个决策：(1) 检索还是直接回答；(2) 发出什么查询；
(3) 结果是否足够好
57

Self-RAG：自反思 RAG（Asai et al., 2024）
58
SELF-RAG learns to
retrieve, critique, and
generate text
passages
to enhance overall
generation quality,
factuality, and
verifiability.

CRAG：由批评者给检索结果打分（Yan et al., 2024）
59
To evaluate the relevance
of the retrieved docs to
the input, and estimate a
confidence based on
which different
knowledge retrieval
actions can be triggered.

Search-R1：用 RL 学习搜索策略（Jin et al., 2025）
60
Search-R1 optimizes LLM reasoning trajectories with multi-turn search interactions

61
Search-R1：用 RL 学习搜索策略（Jin et al., 2025）

62
Search-R1：用 RL 学习搜索策略（Jin et al., 2025）

本讲概览
● 为什么需要 RAG（5 分钟）
● RAG 流水线（10 分钟）
● 索引：分块、上下文检索（15 分钟）
● 检索：BM25、DPR、ColBERT（20 分钟）
● Agentic RAG：Self-RAG、Search-R1（10 分钟）
● 失败模式（15 分钟）
63

RAG 的问题
64
检索侧
召回率上限
证据缺失会限制智能体
索引过期
嵌入未更新
权限泄漏
使用无权访问的内容
阅读器侧
迷失在中间（lost in the middle）
位置偏差
干扰
相似但不相关的内容
证据冲突
来源或知识冲突
循环侧
误差复合
早期错误影响后续决策
无停止规则
缺乏明确的完成条件
提示词注入
检索到的文本操纵智能体
