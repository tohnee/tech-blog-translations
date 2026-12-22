---
title: "用 SGLang 扩展 JEV 类决策模型"
title_en: "Scaling JEV‑like Decision Models with SGLang"
author: "Sundara Raman Ramachandran, Chuanrui Zhu, Qing Lan, Shri Rajamanikandan Vasudevan, Jian Sheng, I-Ting Chen, Fedor Borisyuk"
date: "September 25, 2026"
source: https://lmsys.org/blog/2026-09-25-sglang-decision-models/
translated: 2026-12-22
previewImg: /images/blog/sglang-decision-models/title-card.png
type: blog
---

# 用 SGLang 扩展 JEV 类决策模型

> 原文：[Scaling JEV‑like Decision Models with SGLang](https://lmsys.org/blog/2026-09-25-sglang-decision-models/) · LMSYS Blog · Sundara Raman Ramachandran, Chuanrui Zhu, Qing Lan, Shri Rajamanikandan Vasudevan, Jian Sheng, I-Ting Chen, Fedor Borisyuk

Sundara Raman Ramachandran, Chuanrui Zhu, Qing Lan, Shri Rajamanikandan Vasudevan, Jian Sheng, I-Ting Chen, Fedor Borisyuk 2026 年 9 月 25 日

本页目录

- [TL;DR](#tldr)
- [决策 LLM 的本质](#决策-llm-的本质)
- [提出决策问题的两种方式](#提出决策问题的两种方式)
- [Open-Jev 让逐点模式具体化](#open-jev-让逐点模式具体化)
- [为什么决策负载需要一个评分接口](#为什么决策负载需要一个评分接口)
- [基准测试：逐点决策](#基准测试逐点决策)
- [匹配目标负载下的延迟](#匹配目标负载下的延迟)
- [候选数量增长时的延迟](#候选数量增长时的延迟)
- [为什么 MIS 有助于逐点决策](#为什么-mis-有助于逐点决策)
- [基准测试：Fused-Choice 对比 Setwise 评分](#基准测试fused-choice-对比-setwise-评分)
- [示例：相同的候选，不同的读出位置](#示例相同的候选不同的读出位置)
- [共享的服务器配置](#共享的服务器配置)
- [匹配目标负载下的延迟](#匹配目标负载下的延迟-1)
- [候选数量增长时的延迟](#候选数量增长时的延迟-1)
- [选择推理服务路径](#选择推理服务路径)
- [Score API 入门](#score-api-入门)
- [部署服务器](#部署服务器)
- [发送评分请求](#发送评分请求)
- [总结](#总结)
- [致谢](#致谢)
- [环境准备](#环境准备)
- [启动 Generate/SIS 服务器](#启动-generatesis-服务器)
- [闭环：Generate 与 SIS](#闭环generate-与-sis)
- [开环：Generate 与 SIS](#开环generate-与-sis)
- [重启为 MIS，再运行相同的负载](#重启为-mis再运行相同的负载)
- [其他模型与客户端](#其他模型与客户端)
- [Setwise 研究：共享服务器配置](#setwise-研究共享服务器配置)
- [读取结果并检查测量](#读取结果并检查测量)

客户询问某个订单是否已经发货。一个智能体已经拿到了订单 ID，并且有三种可能的下一步动作：查询订单状态服务、搜索通用的配送政策文档、或者向客户索要这个 ID。在能够采取行动之前，它需要先做出选择。

JEV 类决策模型可以返回一个类别或分数，而不是一段散文式的解释。应用代码利用这个信号来采取行动。高效的推理服务始于两个选择：**每次判断应该看到哪些信息**，以及**如何返回应用所需的分数**。

在本文中，我们解释逐点（pointwise）提示词与集合式（setwise）提示词，以 Open-Jev 的候选评估作为具体例子，并展示 SGLang 的 Score API 和共享上下文执行在哪些地方改善了逐点推理服务。然后，我们比较所有候选一起出现时 Fused-Choice 与 Setwise 评分的表现。全文关注的都是因果语言模型的下一 token 标签评分，而非长文本生成。

## TL;DR

- **让输出契约显式化。** 借助 `/v1/score`，调用方可以请求特定标签 token 的分数，而不必依赖这些标签出现在生成响应的 top-k logprobs 中。
- **把提示词语义与执行方式分开。** 逐点与集合式描述的是一次判断能够看到哪些信息；SIS 与 MIS 描述的是运行时如何执行评分请求。
- **复用重复的查询。** 多项评分（multi-item scoring, MIS）在请求内部共享查询计算，同时保持逐点候选彼此隔离。在图中所示的负载下，其延迟随候选数量和供给负载增长的速度要慢得多。
- **在预期负载下衡量推理服务性能。** 收益因模型和配置而异。请比较实际达成的吞吐量和尾延迟，而不只是供给的请求速率。

## 决策 LLM 的本质

在我们的例子中，输入是当前状态、一个问题和可用的动作。选择一个类别是分类；给各个动作赋予合适度分数是评分，这些分数可以驱动选择或排序。这一抽象描述的是一种推理服务负载，而不是某个专有 JEV 模型的内部细节。它并不能替代训练出一个好的决策模型。

LLM 可以通过一个训练过的分类头来产生这一信号，也可以通过 Yes/No 或 A/B/C 这类答案 token 的分数来产生。我们关注的是后者。在**答案边界**（即答案将要开始的位置）处，因果语言模型已经给出了一个关于可能的下一 token 的分布。如果模型在该位置表达出了所需的判断，应用就能直接读取相关分数，而无需请求一段解释。

下一个问题就是：每次判断应该看到哪些信息。

## 提出决策问题的两种方式

保持动作不变：A 是“查询订单状态服务”，B 是“搜索通用配送政策文档”，C 是“向客户索要订单 ID”。我们可以用两种方式来组织这些输入，在推荐和排序系统中通常分别称为**逐点**和**集合式**。

[![逐点提示词把每个候选隔离开；集合式提示词把所有选项放在同一个答案边界之前。](/images/blog/sglang-decision-models/pointwise-vs-setwise.svg)](/images/blog/sglang-decision-models/pointwise-vs-setwise.svg)

***图 1.** 逐点与集合式提示词的构造。*

**需要注意：** 这里的区别在于**每次判断能看到什么**，而不是由哪个 API 来提供服务。逐点评分为每个候选生成一行 Yes/No 分数，其他候选被隐藏；图中所示的集合式写法则在看过全部选项之后生成一行 A/B/C 分数。两者都可以使用显式标签评分，但它们的分数含义不同。用 MIS 共享查询计算是一种执行层面的优化，并不是从逐点推理切换到了集合式推理。

这些提示词构造方式不一定会得出相同的决策。请根据任务和模型的训练方式来选择写法，包括候选之间是否应该相互影响。

### Open-Jev 让逐点模式具体化

Open-Jev 的[公开请求编译器](https://github.com/Zefan-Cai/Open-Jev/blob/main/jev/api.py)为选择题任务构建相互独立的候选提示词。每条提示词包含一个共享的“上下文 + 问题”前缀、一个候选答案，以及一条要求回答 Yes 或 No 的指令。

这给了我们一种有用的推理服务负载：重复的状态、多次独立的评估，以及非常小的输出。

## 为什么决策负载需要一个评分接口

带有 logprobs 的单 token 生成是一个可行的基线，但其 top-k 响应可能会漏掉应用需要的某个标签。SGLang 的 `/v1/score` 让调用方能够通过 `label_token_ids`（与 `query` 和 `items` 一起）显式声明这些标签。普通的下一 token 评分为每个条目返回一行分数，并按请求的标签顺序排列。

对于因果语言模型的标签评分，一种显式的“只评分”负载让运行时可以跳过 token 采样、避免为输入 token 计算不必要的 logprobs、批量收集标签分数，并减少反复的 GPU 到 CPU 传输。这种标签选择性抽取**并不会**移除词表投影或全分布归一化。

评分和现代的单 token 生成都可以直接从预填充返回结果；生成本身并不一定需要额外的一次模型前向传播。在输出路径之外，SGLang 还支持**单项评分**（single-item scoring, SIS）和**多项评分**（multi-item scoring, MIS）两种执行方式：

- **SIS：** 每个“查询 + 条目”对都是一个独立的逻辑序列。一个 API 请求仍然可以包含多个条目。
- **MIS：** 运行时在请求内部显式复用共享查询，并把每个候选的注意力限制在该查询及其自身 token 之上。

Score API 还开箱即用地支持 SequenceClassification 类模型，例如 `Qwen3ForSequenceClassification`、`Qwen2ForSequenceClassification` 和 `LlamaForClassification`，使用的是它们的分类头（[PR #22118](https://github.com/sgl-project/sglang/pull/22118)）。下文的基准测试关注的是因果语言模型的下一 token 标签评分。

## 基准测试：逐点决策

我们使用 [Open-Jev 数据集](https://huggingface.co/datasets/ZefanCai/Open-Jev)中的选择题任务，其中状态和问题在各候选评估之间共享。

| 组件 | 设置 |
| --- | --- |
| 模型 | Qwen3-0.6B、Qwen3-8B 和 Qwen3.5-4B |
| 加速卡 | 一张 NVIDIA H200 GPU |
| 软件 | CUDA 13.0 上的 SGLang，使用按模式区分的服务器配置 |
| 推理服务方式 | `max_tokens=1` 的 Generate、SIS 和 MIS |
| 延迟指标 | 完成一个问题全部候选评估的 p95 端到端时间 |
| 负载单位 | 每秒问题数，而不是每秒单个候选数 |

当一个问题的所有候选都评估完毕时，该问题即视为完成。我们报告的是**p95 决策时间**，即覆盖 95% 成功问题的延迟阈值，而不是给单个候选打分的时间。

这些图比较的是不同的推理服务配置，而不是孤立的 API 变化：MIS 对后端和缓存的要求与普通生成和 SIS 不同。[附录](#附录复现步骤)描述了客户端、服务器设置和测量检查。

### 匹配目标负载下的延迟

[![针对 Qwen3-0.6B、Qwen3-8B 和 Qwen3.5-4B 的三幅子图比较了 Generate、SIS 和 MIS 的 p95 延迟随目标问题速率增加的变化，延迟轴使用对数坐标。](/images/blog/sglang-decision-models/pointwise-latency-by-load.png)](/images/blog/sglang-decision-models/pointwise-latency-by-load.png)

***图 2.** 三个模型在匹配目标负载下的逐点 p95 端到端延迟（对数坐标）。*

**需要注意：** MIS 的最大优势出现在负载上升时；在低负载下它并不总是更快。

- **Qwen3-0.6B：** 在整个绘图范围内，其 p95 始终低于大约 100 ms，而 Generate 和 SIS 则攀升到了秒级。
- **Qwen3-8B：** MIS 在直到 90 questions/s 之前都保持在 130 ms 附近，然后在下一个负载点急剧上升：它推迟了饱和，而不是消除了饱和。
- **Qwen3.5-4B：** 优势较小，而且在低负载下 Generate 更快。在图中最高的负载点，MIS 的 p95 延迟大约是另外两条路径的三分之一。

这些是在相同*供给*负载下的延迟比，而不是吞吐量倍数，而且各子图使用的每秒问题数（QPS）范围不同。单看供给 QPS，并不能说明服务器每秒完成了多少问题，也不能说明客户端能否维持所请求的到达速率。

### 候选数量增长时的延迟

[![分组柱状图比较了 Qwen3-0.6B、Qwen3-8B 和 Qwen3.5-4B 在 2、5、9 和 16 个候选下的 p95 决策延迟。](/images/blog/sglang-decision-models/pointwise-latency-by-candidates.svg)](/images/blog/sglang-decision-models/pointwise-latency-by-candidates.svg)

***图 3.** 逐点 p95 决策时间（按候选数量）。*

**需要注意：** 当选项数量从 2 增加到 16 时，MIS 的延迟几乎保持平稳，这与共享查询计算被摊销到各候选之上是一致的。在 16 个选项时，**Qwen3-0.6B** 使用 MIS 耗时 18.7 ms，而 Generate 为 39.6 ms、SIS 为 24.3 ms；**Qwen3-8B** 为 20.6 ms，而另外两者分别为 54.1 ms 和 53.1 ms。在 **Qwen3.5-4B** 上增益较小：分别为 55.7 ms 对 84.8 ms 和 74.4 ms。在只有两个选项时，SIS 在 Qwen3-0.6B 和 Qwen3.5-4B 上比 MIS 略快。

不同候选数量的分组包含的是不同的问题，token 长度也各不相同，因此这只是一条观测到的负载趋势，而不是一个单独分离出候选数量影响的实验。

这些基准测试只评估推理服务性能；它们并不能证明不同提示词写法或执行模式会得出等价的决策。

## 为什么 MIS 有助于逐点决策

逐点候选重复着相同的状态和问题。SIS 把它们当作独立的逻辑序列来处理，即使一个请求中包含多个条目也是如此。连续批处理和前缀缓存能起到一定帮助，但仅靠批处理并不能保证计算被共享。

MIS 在请求内部显式复用共享查询。在受支持的模型和后端上，候选隔离注意力让每个条目只能关注该查询及其自身的 token。预期收益是在不改变每次判断可用信息的前提下减少重复工作。

MIS 需要受支持的模型、后端和服务器配置；仅仅选择 `/v1/score` 并不会启用它。单一边界的集合式提示词已经把所有选项放在同一个逻辑输入里，不需要候选隔离的 MIS。

[![Score API 显式返回所请求的标签，而 MIS 另行为相互独立的逐点候选启用共享查询执行。](/images/blog/sglang-decision-models/scoring-contract.svg)](/images/blog/sglang-decision-models/scoring-contract.svg)

***图 4.** 显式标签评分与共享查询执行解决的是推理服务负载的不同部分。*

**需要注意：** 这是两项相互独立的收益：**显式请求标签**避免了依赖可能漏掉所需标签的 top-k 响应，而 **MIS 复用查询计算**则作用于本来相互独立的候选之间。SIS 可以在一个请求中批处理多个候选，而不融合它们的逻辑序列。这两项收益都不依赖于省掉额外的一次生成前向传播，而且标签选择性抽取仍然需要词表投影和全分布归一化。

## 基准测试：Fused-Choice 对比 Setwise 评分

当两种方法都在一个提示词里看到每个候选时，生成与评分的表现如何？我们另外做了一组对比，一方是通过 `/v1/completions` 的 **Fused-Choice**，另一方是通过 `/v1/score` 的**基于锚点的 Setwise 评分**。两者都在一个提示词中包含了完整的候选文本，但读取决策的方式不同：

| 方法 | 在哪里读取分数 | 如何选择候选 |
| --- | --- | --- |
| Fused-Choice | 在一个答案边界处读取 A/B/C 式的 logprobs | 分数最高的候选字母 |
| 基于锚点的 Setwise | 在每个候选的分数提取标记处读取一行 Yes/No 分数 | Yes 分数最高的候选 |

对于 Setwise，提示词以每个候选一个 `<|object_ref_start|>` 标记结尾。这与图 1 中单一边界的例子是不同的输出契约。图表中的标签 **Setwise (SIS)** 指的是禁用 MIS 的基于锚点的评分，而不是图 2 和图 3 中独立的逐点 SIS 请求。**在这组对比中，MIS 不适用。**

**本组对比的范围：** 下面的结果只评估推理服务延迟和吞吐量；它们并不能证明 Fused-Choice 与 Setwise 之间具有等价的决策质量。

### 示例：相同的候选，不同的读出位置

使用引言中的订单状态场景，基准测试的两种提示词构造如下所示。

**Fused-Choice：整个决策共用一个答案边界**

```
Context:
The customer supplied an order ID and wants to know whether that order has shipped.

Question: Which action should the agent take next?

Options:
A) Query the order-status service.
B) Search general delivery-policy documentation.
C) Ask the customer for the order ID.

Choose the single correct option above. Your entire response must be exactly one letter: A, B, or C. Do not include any other words, punctuation, or explanation.
```

这段文本是用户消息的正文。客户端套用模型的非思考对话模板，然后把得到的 token ID 以 `max_tokens=1` 和 `logprobs=20` 发送到 `/v1/completions`。它在那一个答案边界处选择可用字母 logprob 最高的候选。

**Setwise：每个候选一次 Yes/No 读出**

```
Context:
The customer supplied an order ID and wants to know whether that order has shipped.

Question: Which action should the agent take next?

For each candidate answer below, decide whether it is correct. Respond with Yes or No at each marker.

A) Query the order-status service.
B) Search general delivery-policy documentation.
C) Ask the customer for the order ID.
Scores:<|object_ref_start|><|object_ref_start|><|object_ref_start|>
```

对于 `/v1/score`，上下文、问题和指令构成 `query`；候选列表和标记构成 `items` 中的**一个**条目。请求中指定 `score_extraction_token="<|object_ref_start|>"`、分词器中 Yes/No 的 ID（放在 `label_token_ids` 里），以及 `apply_softmax=True`。

三个标记依次对应 A、B 和 C。响应中包含一个条目，带有三行标签分数：

```
scores[0] = [
    [yes_score_A, no_score_A],
    [yes_score_B, no_score_B],
    [yes_score_C, no_score_C],
]
```

应用选择 Yes 分数最高的那一行。**所有标记都位于完整候选列表之后**，因此每次读出都能关注到每个候选。这些标记指明的是在哪里提取分数；它们本身并不会教会 checkpoint 做出准确的逐候选判断。

### 共享的服务器配置

两个端点在**每个模型的同一台服务器**上运行，使用其默认的 **FA3** 注意力后端，并且**两者都禁用了基数树缓存并设置 `chunked_prefill_size=-1`**。Fused-Choice 在客户端套用模型的非思考对话模板；测量前先用冒烟测试把它与 chat-completions 端点的提示词 token 数和输出做了比对。

| 组件 | 设置 |
| --- | --- |
| 模型 | Qwen3-0.6B、Qwen3-8B 和 Qwen3.5-4B |
| 加速卡 | 一张 NVIDIA H200 GPU |
| 软件 | CUDA 13.0 上的 SGLang |
| 推理服务方式 | Fused-Choice 与 Setwise (SIS) |
| 延迟指标 | 完成一个问题全部候选评估的 p95 端到端时间 |
| 负载单位 | 每秒问题数，而不是每秒单个候选数 |

我们使用 [Open-Jev 数据集](https://huggingface.co/datasets/ZefanCai/Open-Jev)中的选择题任务，从其训练划分中抽取，以便在每个目标 QPS 下提供足够多的不同问题来支撑大约 **20 秒的计划到达**。Fused-Choice 和 Setwise 收到的是完全相同的问题和到达计划，这使得实验内部可以进行受控对比。逐点负载结果使用的是测试划分，应当被看作一个独立的实验。

### 匹配目标负载下的延迟

[![三幅子图比较了 Qwen3-0.6B、Qwen3-8B 和 Qwen3.5-4B 上 Fused-Choice 与 Setwise SIS 的 p95 延迟随供给 QPS 的变化，三幅图共用对数延迟坐标。](/images/blog/sglang-decision-models/setwise-latency-by-load.svg)](/images/blog/sglang-decision-models/setwise-latency-by-load.svg)

***图 5.** 共享服务器配置下 Fused-Choice 与 Setwise 的 p95 端到端延迟。目标 QPS 是供给负载，而不是实际达成的吞吐量。*

**需要注意：** 两种方法没有一种能在所有负载下都胜出。

- **Qwen3-0.6B：** Setwise 在 60 和 150 QPS 下 p95 更低；从 300 QPS 开始两者都堆积起大量队列。
- **Qwen3-8B：** Setwise 在 120 QPS 下更低（330 对 528 ms），而 Fused 在 196 QPS 下更低（5.7 对 9.8 秒）。
- **Qwen3.5-4B：** Setwise 在 20 到 90 QPS 之间更低，但 Fused 在 133 和 249 QPS 下胜出。Fused 这些非单调的点也提示我们，在选择部署阈值之前应当重复测量。

在 0.6B 上以 668 供给 QPS 运行时，实际达成的吞吐量仅为 **Fused 182 questions/s、Setwise 167 questions/s**。大量的客户端派发前排队是高负载延迟的一个成因：这些点刻画的是完整的客户端/服务器组合，而不是孤立的 GPU 吞吐量上限。每个负载只跑一轮扫描，并不构成置信区间。

### 候选数量增长时的延迟

[![分组柱状图展示了三个模型在 2、5、9 和 16 个候选下 Fused-Choice 与 Setwise SIS 的 p95 延迟，共用从 0 起的 0 到 60 毫秒坐标。](/images/blog/sglang-decision-models/setwise-latency-by-candidates.svg)](/images/blog/sglang-decision-models/setwise-latency-by-candidates.svg)

***图 6.** 低负载下 Fused-Choice 与 Setwise 的 p95 决策延迟（按候选数量），使用测试划分、并发度 1。*

**需要注意：** 两种方法对候选数量的依赖都很弱，因为每个问题都是作为一个逻辑序列来处理的。在 16 个候选时，**Qwen3-0.6B** 的 Fused 耗时 25.5 ms，Setwise 为 31.0 ms；**Qwen3-8B** 为 36.0 ms 对 32.2 ms；**Qwen3.5-4B** 为 48.9 ms 对 50.5 ms。在这一配置下，Fused-Choice 并没有稳定的两倍优势。与图 3 一样，不同候选数量的分组包含的是不同的问题和 token 长度。

## 选择推理服务路径

为你的应用选好提示词写法和输出契约，然后在预期负载下比较各种推理服务路径：

- **相互独立的候选判断：** 使用 Score API 获得显式的标签分数。当上下文重复出现且模型/后端支持时，可以评估用 MIS 来复用共享查询。
- **在候选之间做一个联合选择：** 在相同的服务器配置下比较 Fused-Choice 与 Setwise 评分，并把两者不同的输出契约考虑进去。
- **有生产环境的延迟目标：** 在预期负载下测量实际达成的吞吐量和尾延迟，并配备足够的客户端容量，以免把负载生成器的极限误当成服务器的极限。

## Score API 入门

下面的逐点示例为开篇场景中的每个可能动作返回一行 Yes/No 分数。

### 部署服务器

为 SIS 启动一个标准服务器。每个“查询 + 条目”对都作为一个独立的序列来评估：

```
python -m sglang.launch_server \
  --model-path Qwen/Qwen3-0.6B \
  --host 127.0.0.1 \
  --port 30000
```

若要在这个模型上使用 MIS，请启用 FlashInfer，并禁用基数树缓存和分块预填充：

```
python -m sglang.launch_server \
  --model-path Qwen/Qwen3-0.6B \
  --host 127.0.0.1 \
  --port 30000 \
  --attention-backend flashinfer \
  --disable-radix-cache \
  --chunked-prefill-size -1 \
  --enable-mis
```

在所选端口上一次只运行一种配置。这些示例要求 SGLang 构建版本包含 Score API 以及相关的 MIS 支持。

- MIS 复用共享查询，同时保持候选条目相互隔离。
- FlashInfer 为这一配置提供了所需的注意力掩码支持。
- 对于这条 MIS 执行路径，基数树缓存和分块预填充都被禁用。

### 发送评分请求

发送一个 `/v1/score` 请求，其中包含共享查询和所有选项。标签 token ID 要从 checkpoint 的分词器推导得到，而不是在模型之间照抄 ID：

```
import requests
from transformers import AutoTokenizer

model = "Qwen/Qwen3-0.6B"
tokenizer = AutoTokenizer.from_pretrained(model)
labels = ["Yes", "No"]
encoded_labels = [
    tokenizer.encode(label, add_special_tokens=False) for label in labels
]
if any(len(ids) != 1 for ids in encoded_labels):
    raise ValueError("Each scoring label must encode to exactly one token.")
label_token_ids = [ids[0] for ids in encoded_labels]

query = (
    "Context:\n"
    "The customer supplied an order ID and wants to know whether "
    "that order has shipped.\n\n"
    "Question: Which action should the agent take next?\n"
)

items = [
    "Proposed answer: Query the order-status service.\n"
    "Is this proposed answer correct? Answer Yes or No.",
    "Proposed answer: Search general delivery-policy documentation.\n"
    "Is this proposed answer correct? Answer Yes or No.",
    "Proposed answer: Ask the customer for the order ID.\n"
    "Is this proposed answer correct? Answer Yes or No.",
]

response = requests.post(
    "http://localhost:30000/v1/score",
    json={
        "model": model,
        "query": query,
        "items": items,
        "label_token_ids": label_token_ids,
        "apply_softmax": True,
    },
    timeout=60,
)
response.raise_for_status()

scores = response.json()["scores"]
if len(scores) != len(items) or any(len(row) != len(labels) for row in scores):
    raise ValueError("Expected one [Yes, No] score row per candidate.")
selected = max(range(len(items)), key=lambda index: scores[index][0])
print(items[selected])
```

各列遵循请求的标签顺序：索引 0 是 Yes，索引 1 是 No。设置 `apply_softmax=True` 后，分数是在每个候选内部对这些标签做归一化，而不是在候选之间归一化。它们并不自动是经过校准的正确性概率。

这只是一个最小化的推理服务示例。生产环境中的提示词应当与 checkpoint 的训练方式以及应用所要求的输出契约相匹配。

## 总结

决策负载需要的往往是一个小而有结构的信号，而不是生成出来的散文。SGLang 的 Score API 把这一输出契约显式化，而 MIS 则另外提供了一种复用逐点候选之间重复上下文的机会。

这些测量说明了这种复用在哪些地方有价值：候选更多、供给负载更高的时候。收益在不同架构之间并不均匀；请在预期负载下测量实际达成的吞吐量和尾延迟，以评估部署容量。

对于把所有候选一起暴露出来的提示词，单独进行的 Fused-Choice/Setwise 研究表明，当两个端点共用同一服务器配置时，延迟是可以相当的。哪一个更快取决于模型和供给负载。

关于高性能、仅预填充（prefill-only）决策模型的更多背景，请参阅[这篇论文](https://arxiv.org/abs/2512.07846)。我们欢迎为 [SGLang](https://github.com/sgl-project/sglang) 的评分支持与性能做出更多贡献，包括 [prefill-only 路线图](https://github.com/sgl-project/sglang/issues/15344) 中列出的工作。

## 致谢

本文是与 SGLang 团队和 LinkedIn 团队合作完成的。

**LinkedIn：** Chuanrui Zhu, Sundara Raman Ramachandran, Shri Rajamanikandan Vasudevan, Qing Lan, Jian Sheng, I-Ting Chen, Fedor Borisyuk

**SGLang：** Liangsheng Yin, Qiaolin Yu, Lingyan Hao, Mingyi Lu

性能优化的其他贡献者：

- **NVIDIA：** Po-Han Huang，贡献了 Qwen3.5 的 MIS
- **TikTok：** Hongyu Lu

附录：复现步骤

基准测试客户端可在 [chuanrui/sglang-benchmark 的 `lmsys_blog/jev_bench` 目录下](https://github.com/chuanrui/sglang-benchmark/tree/main/lmsys_blog/jev_bench)获取。下面的示例使用**一张 H200 上的 Qwen3-0.6B**，并覆盖逐点实验：一个带候选数量细分的闭环并发扫描，以及一个开环 QPS 扫描。单独的 Setwise 研究的服务器配置和协议差异在下文描述。

这些是重新运行负载的说明，并不保证复现图中的每一个数值。脚本版本在下面已固定，但要复现原始数字还需要匹配原始的 SGLang 构建和资源分配。这些示例使用了更大的客户端 worker 池，并在计时的开环流量期间避免周期性的缓存刷新；这些设置与部分原始运行有所不同。

### 环境准备

使用一台 Linux GPU 主机，配备 Python 3.12 以及一个兼容的 CUDA 13.0 SGLang 环境。请按照 [SGLang 安装说明](https://docs.sglang.io/get_started/install.html) 选择合适的 CUDA 构建。所有方法都使用**相同的 SGLang 版本和模型快照**，并把安装的包版本与结果一起保存下来。

克隆客户端代码，并在该环境中安装其额外依赖：

```
git clone https://github.com/chuanrui/sglang-benchmark.git
cd sglang-benchmark
git checkout 1a5972c601d0d6bae33a651c7bd951538c7b0ddc
cd lmsys_blog/jev_bench

python -m pip install pandas pyarrow transformers huggingface_hub
```

下载数据集和模型。数据集目录必须包含相应划分的 Parquet 文件，而不只是数据集仓库的根目录：

```
export MODEL_ID=Qwen/Qwen3-0.6B
export DATA_ROOT="$PWD/data/open-jev"

python - <<'PY'
import os
from huggingface_hub import snapshot_download

snapshot_download(
    "ZefanCai/Open-Jev",
    repo_type="dataset",
    revision="c67699e13d0ae25e35b77165a4b6b079bedc8aba",
    allow_patterns=["data/release-v2-redistributable/*"],
    local_dir=os.environ["DATA_ROOT"],
)
PY

export DATA="$DATA_ROOT/data/release-v2-redistributable"
export MODEL="$(python -c 'import os; from huggingface_hub import snapshot_download; print(snapshot_download(os.environ["MODEL_ID"]))')"
export SERVER=http://127.0.0.1:30000
export OUT="$PWD/results/qwen3-0.6b"
mkdir -p "$OUT"

python -m pip freeze > "$OUT/packages.txt"
git rev-parse HEAD > "$OUT/benchmark-revision.txt"
printf '%s\n' "$MODEL" > "$OUT/model-snapshot.txt"
```

模型下载会解析为一个本地快照目录；请保留该路径和版本，而不是在后续对比时悄悄下载一个更新的 checkpoint。

在服务器终端和客户端终端中使用相同的变量和已激活的环境。

### 启动 Generate/SIS 服务器

在服务器终端中，启动已发布的 Generate/SIS 驱动脚本所使用的调优配置：

```
python -m sglang.launch_server \
  --model-path "$MODEL" \
  --host 127.0.0.1 --port 30000 \
  --schedule-policy lpm \
  --chunked-prefill-size 4096 \
  --enable-mixed-chunk \
  --max-running-requests 256
```

等待启动和预热完成。在客户端终端中，验证就绪状态并记录实际生效的配置：

```
curl --fail --show-error "$SERVER/health"
curl --fail --show-error "$SERVER/get_server_info" \
  > "$OUT/server-info-generate-sis.json"
```

下面的逐点 Generate 基线使用**批量补全**（batched completions）：一个 `/v1/completions` 请求包含一个问题的各个独立候选提示词。客户端在发送前套用模型的对话模板。这不是 Fused-Choice——后者是把所有选项放进一个多选提示词里。

### 闭环：Generate 与 SIS

针对同一台服务器依次运行两个客户端：

```
for C in 1 8 16 32 64 128; do
  python benchmark_sglang_batched_completions.py \
    --dataset-dir "$DATA" --model-path "$MODEL" \
    --split test --num-questions 200 --seed 42 \
    --warmup 1 --repetitions 10 --concurrency "$C" \
    --top-logprobs 5 --flush-cache-each-round \
    --server "$SERVER" --output "$OUT/closed_generate_c$C"

  python benchmark_sglang_score_api.py \
    --dataset-dir "$DATA" --model-path "$MODEL" \
    --split test --num-questions 200 --seed 42 \
    --warmup 1 --repetitions 10 --concurrency "$C" \
    --flush-cache-each-round \
    --server "$SERVER" --output "$OUT/closed_sis_c$C"
done
```

这里的并发度统计的是在途的**问题**数，而不是候选提示词数。使用并发度为 1 的输出中的 `latency_ms_by_candidate_count` 字段，可以得到类似图 3 的细分。在轮次之间刷新缓存可以消除跨轮次的缓存复用，但并不能消除同一轮次内各提示词之间的复用。

### 开环：Generate 与 SIS

开环客户端使用泊松到达来调度问题。它们的端到端延迟从计划到达时刻开始计算，因此既包括等待客户端 worker 的时间，也包括随后的 HTTP 请求。

```
QPS_TARGETS="20 40 60 150 300 450 600 668"
DURATION=20
QPS_PER_WORKER=2

for Q in $QPS_TARGETS; do
  curl --fail --show-error -X POST "$SERVER/flush_cache"
  python benchmark_sglang_batched_completions_openloop.py \
    --dataset-dir "$DATA" --model-path "$MODEL" \
    --split test --num-questions 100000 --seed 42 \
    --qps "$Q" --duration "$DURATION" \
    --qps-per-worker "$QPS_PER_WORKER" \
    --top-logprobs 5 --flush-cache-interval 0 \
    --server "$SERVER" --output "$OUT/open_generate_qps$Q"

  curl --fail --show-error -X POST "$SERVER/flush_cache"
  python benchmark_sglang_score_api_openloop.py \
    --dataset-dir "$DATA" --model-path "$MODEL" \
    --split test --num-questions 100000 --seed 42 \
    --qps "$Q" --duration "$DURATION" \
    --qps-per-worker "$QPS_PER_WORKER" --flush-cache-interval 0 \
    --server "$SERVER" --output "$OUT/open_sis_qps$Q"
done
```

只在前一次运行完全排空、服务器上没有其他流量之后再刷新缓存。已发布的驱动脚本对 Generate/SIS 每五秒刷新一次缓存；本示例禁用了这一行为，以免把缓存维护的影响混进计时的负载扫描中。不同的问题仍然可能共享前缀，因此这两种策略都不应被描述为消除了所有缓存复用。

### 重启为 MIS，再运行相同的负载

在其终端中停止 Generate/SIS 服务器，并等待其 worker 退出、释放 GPU 内存。改为启动 MIS 配置；不要在同一张 GPU 上同时运行这两个服务器：

```
python -m sglang.launch_server \
  --model-path "$MODEL" \
  --host 127.0.0.1 --port 30000 \
  --attention-backend flashinfer \
  --disable-radix-cache \
  --chunked-prefill-size -1 \
  --enable-mis
```

再次验证就绪状态。MIS 使用与 SIS **相同的 Score API 客户端**；改变执行方式的是服务器 flag：

```
curl --fail --show-error "$SERVER/health"
curl --fail --show-error "$SERVER/get_server_info" \
  > "$OUT/server-info-mis.json"

for C in 1 8 16 32 64 128; do
  python benchmark_sglang_score_api.py \
    --dataset-dir "$DATA" --model-path "$MODEL" \
    --split test --num-questions 200 --seed 42 \
    --warmup 2 --repetitions 20 --concurrency "$C" \
    --server "$SERVER" --output "$OUT/closed_mis_c$C"
done

for Q in $QPS_TARGETS; do
  python benchmark_sglang_score_api_openloop.py \
    --dataset-dir "$DATA" --model-path "$MODEL" \
    --split test --num-questions 100000 --seed 42 \
    --qps "$Q" --duration "$DURATION" \
    --qps-per-worker "$QPS_PER_WORKER" --flush-cache-interval 0 \
    --server "$SERVER" --output "$OUT/open_mis_qps$Q"
done
```

MIS 已禁用基数树缓存，因此不需要在运行之间刷新缓存。这些示例遵循原始的闭环重复次数：Generate/SIS 为 1 轮预热加 10 轮测量，MIS 为 2 轮预热加 20 轮测量。保持问题样本固定不变，并在比较输出时报告这些不同的重复次数。

### 其他模型与客户端

换用新的模型快照和单独的输出目录，重复上述服务器/客户端流程：

| 模型 | 与图中范围相匹配的建议 `QPS_TARGETS` |
| --- | --- |
| `Qwen/Qwen3-0.6B` | `20 40 60 150 300 450 600 668` |
| `Qwen/Qwen3-8B` | `20 40 65 90 115 139` |
| `Qwen/Qwen3.5-4B` | `20 40 60 90 110 133` |

不要假设相同的 worker 数量在每个模型上都能提供足够的余量，尤其是在接近饱和的时候。

仓库还为 **N 次调用 Generate 基线**提供了 `benchmark_sglang_jev.py` 和 `benchmark_sglang_jev_openloop.py`，该基线为每个候选发送一个单独的对话补全请求。若要在 Generate/SIS 服务器上测量这一替代方案：

```
python benchmark_sglang_jev.py \
  --dataset-dir "$DATA" --split test --num-questions 200 --seed 42 \
  --warmup 1 --repetitions 10 --question-concurrency 1 \
  --flush-cache-each-round \
  --server "$SERVER" --output "$OUT/closed_generate_ncalls_c1"

python benchmark_sglang_jev_openloop.py \
  --dataset-dir "$DATA" --split test --num-questions 100000 --seed 42 \
  --qps 20 --duration 20 --qps-per-worker 2 --flush-cache-interval 0 \
  --server "$SERVER" --output "$OUT/open_generate_ncalls_qps20"
```

这里，`--question-concurrency 1` 会并发派发一个问题的各个候选并等待它们全部完成；而这个 N 次调用客户端中的普通 `--concurrency` 统计的则是单个候选请求。请把这一替代方案与批量补全的结果分开保存。Fused-Choice 和基于锚点的 Setwise 客户端也包含在[仓库 README](https://github.com/chuanrui/sglang-benchmark/blob/1a5972c601d0d6bae33a651c7bd951538c7b0ddc/lmsys_blog/jev_bench/README.md)中；它们改变了提示词/输出契约，不属于上面的逐点复现的一部分。

### Setwise 研究：共享服务器配置

图 5 和图 6 使用的是 [sgl-project/sglang#41188](https://github.com/sgl-project/sglang/pull/41188) 在提交 `0bf2d16316c4fce8cf969e43ee53112c02b19842` 处的 CausalLM Setwise 实现，而不是上面的逐点服务器配置。在兼容的 CUDA 13.0 环境中安装该版本后，为**两个**端点启动同一台服务器：

```
python -m sglang.launch_server \
  --model-path "$MODEL" \
  --host 127.0.0.1 --port 30000 \
  --disable-radix-cache \
  --chunked-prefill-size -1
```

不要启用 MIS，也不要覆盖注意力后端；请验证这些 checkpoint 实际生效的后端是 FA3。对于负载扫描，使用 `--split train`、名义上 20 秒的到达、随机种子 42，以及以下目标速率：

| 模型 | Setwise 研究的目标 QPS |
| --- | --- |
| Qwen3-0.6B | `60 150 300 450 600 668` |
| Qwen3-8B | `20 40 80 120 160 196` |
| Qwen3.5-4B | `20 40 60 90 133 249` |

已发布的 `benchmark_sglang_setwise_openloop.py` 包含基于锚点的请求构造器。已发布的 Fused-Choice 客户端使用 `/v1/chat/completions`；本研究把它改造成使用 `/v1/completions`，方法是在客户端套用 `tokenizer.apply_chat_template(..., tokenize=True, return_dict=False, add_generation_prompt=True, enable_thinking=False)`，然后把这些 token ID 以 `max_tokens=1` 和 `logprobs=20` 发送出去。仅仅切换端点而不套用模板，并不能复现该实验。两种模式都使用 `max(64, QPS)` 个 worker，低负载研究对每种模式都使用相同的 200 个测试问题，并各做 1 轮预热和 10 轮测量。

生成 SVG 图形的脚本保存了绘图所用的测量值和版本元数据，包括负载图提示框（tooltip）中的实际达成 QPS。

### 读取结果并检查测量

每个输出目录都包含 `summary.json` 和逐请求的 `samples.jsonl`。对于图 2 风格的对比，使用**匹配目标 QPS 下的 `end_to_end_latency_ms.p95`**，并同时给出实际达成 QPS 和错误数。对于图 3 风格的对比，使用**并发度为 1 的闭环运行中的 `latency_ms_by_candidate_count`**。

```
import json
import os
from pathlib import Path

for path in sorted(Path(os.environ["OUT"]).glob("open_*/summary.json")):
    result = json.loads(path.read_text())
    print(
        path.parent.name,
        "achieved_qps=", result["achieved_qps"],
        "p95_ms=", result["end_to_end_latency_ms"]["p95"],
        "errors=", result["num_errors"],
        "workers=", result["num_workers"],
    )
```

在解读一次扫描的结果之前：

- **检查实际持续时间。** 开环调度不会循环重复使用问题。固定版本数据集的测试划分有 2,408 道选择题，因此名义上 20 秒、668 QPS 的运行实际上只调度了大约 **3.6 秒**的到达。`--num-questions 100000` 请求的是整个问题池；它并不会创造出额外的样例。请使用 `samples.jsonl` 中的时间戳来报告实际到达的时间跨度和总排空时间。若要进行持续容量测量，请使用一个足够大且有记录的负载，而不是把这段短暂的突发称为 20 秒测试。
- **检查客户端余量。** 在该脚本版本中，`num_workers = max(1, round(qps / qps_per_worker))`。取值为 2 时，20 QPS 下有 10 个 worker，668 QPS 下有 334 个。这比默认的除数 10 更宽松，但仍不是保证：请检查 `queueing_delay_ms`、`service_latency_ms`、客户端 CPU 利用率以及实际达成 QPS。如果派发受客户端限制，请用更多 worker 重复实验。
- **区分延迟的各个组成部分。** `service_latency_ms` 包括 HTTP 往返和服务器侧的等待；它并不是纯 GPU 执行时间。`queueing_delay_ms` 度量的是客户端派发前的延迟。
- **统计失败和缺失的标签。** 延迟百分位数是在成功的请求上计算的。请同时报告 `num_errors` 和缺失标签的数量；一个 top-k 响应可能在没有产生 HTTP 错误的情况下漏掉 Yes。
- **记录实验本身，而不只是图。** 保留包版本、模型与数据集版本、实际生效的服务器参数、原始样本以及缓存策略。在得出容量结论之前，请在饱和点附近重复测量。
