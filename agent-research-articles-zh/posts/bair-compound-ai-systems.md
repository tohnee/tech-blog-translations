---
title: "从模型到复合 AI 系统的转向"
title_en: "The Shift from Models to Compound AI Systems"
source: https://bair.berkeley.edu/blog/2024/02/18/compound-ai-systems/
translated: 2026-12-21
author: "Matei Zaharia, Omar Khattab, Lingjiao Chen, Jared Quincy Davis, Heather Miller, Chris Potts, James Zou, Michael Carbin, Jonathan Frankle, Naveen Rao, Ali Ghodsi"
date: 2024-02-18
publisher: Berkeley Artificial Intelligence Research (BAIR)
crawled: 2026-12-21
type: blog
---

# 从模型到复合 AI 系统的转向（The Shift from Models to Compound AI Systems）

> 原文：[The Shift from Models to Compound AI Systems](https://bair.berkeley.edu/blog/2024/02/18/compound-ai-systems/) · Berkeley Artificial Intelligence Research (BAIR) · 发布日期 2024 年 2 月 18 日

Matei Zaharia, Omar Khattab, Lingjiao Chen, Jared Quincy Davis, Heather Miller, Chris Potts, James Zou, Michael Carbin, Jonathan Frankle, Naveen Rao, Ali Ghodsi · 2024 年 2 月 18 日

2023 年，大语言模型（LLM）让 AI 成为万众瞩目的焦点：只需通过提示（prompting），就能指挥它们完成翻译、编程等通用任务。这自然使人们把高度集中的注意力放在模型上，将其视为 AI 应用开发的首要要素，所有人都在猜测新的 LLM 会带来哪些能力。
然而，随着越来越多的开发者开始基于 LLM 进行构建，我们相信这一关注点正在迅速转变：**最先进的 AI 成果越来越多地来自由多个组件构成的复合系统，而不仅仅是单体模型**。

例如，Google 的 [AlphaCode 2](https://storage.googleapis.com/deepmind-media/AlphaCode2/AlphaCode2_Tech_Report.pdf) 通过一个精心设计的系统在编程领域取得了最先进的结果，该系统利用 LLM 为一道题生成多达 100 万个候选解，然后再对解集进行筛选。同样，[AlphaGeometry](https://deepmind.google/discover/blog/alphageometry-an-olympiad-level-ai-system-for-geometry/) 将 LLM 与传统的符号求解器结合起来攻克奥赛题。在企业中，我们在 Databricks 的同事发现，60% 的 LLM 应用使用了某种形式的[检索增强生成（RAG）](https://arxiv.org/pdf/2005.11401.pdf)，30% 使用了多步链。
就连从事传统语言模型任务的研究者——他们过去报告的结果都来自单次 LLM 调用——现在也在报告由日益复杂的推理策略得出的结果：Microsoft [撰文](https://www.microsoft.com/en-us/research/blog/the-power-of-prompting/)介绍了一种链式策略，在医学考试上的准确率比 GPT-4 高出 9%；[Google 的 Gemini 发布文章](https://blog.google/technology/ai/google-gemini-ai/#performance)则用一种名为 CoT@32 的新推理策略来测量其 MMLU 基准成绩，该策略要调用模型 32 次，这也让人们对其与 GPT-4 单次调用结果的对比产生了疑问。向复合系统的转变引出了许多有趣的设计问题，但同样令人兴奋，因为它意味着领先的 AI 成果可以凭借巧妙的工程手段取得，而不只是靠扩大训练规模。

在本文中，我们分析复合 AI 系统（compound AI systems）这一趋势及其对 AI 开发者的意义。开发者为什么要构建复合系统？随着模型不断改进，这一范式会长期存在下去吗？开发与优化这类系统的新兴工具有哪些——这是一个研究成果远少于模型训练的领域？我们的论点是：**复合 AI 系统很可能是未来最大化 AI 成果的最佳方式**，并且可能是 2024 年 AI 领域最具影响力的趋势之一。

![](https://bair.berkeley.edu/static/blog/compound-ai-systems/compound-ai-systems.png)

*越来越多的新 AI 成果来自复合系统。*

## 为什么使用复合 AI 系统？

我们将复合 AI 系统定义为这样一种系统：它使用多个相互交互的组件来完成 AI 任务，其中包括对模型、检索器或外部工具的多次调用。与之相对，AI 模型只是一个[统计模型](https://en.wikipedia.org/wiki/Statistical_model)，例如一个预测文本中下一个 token 的 Transformer。

尽管 AI 模型在不断变好，其规模扩展也看不到明显的尽头，但越来越多的最先进成果是通过复合系统取得的。这是为什么？我们观察到了几个不同的原因：

1. **有些任务通过系统设计更容易改进。** 尽管 LLM 似乎遵循着显著的[缩放定律](https://arxiv.org/pdf/2001.08361.pdf)，算力越多、结果就可预测地越好，但在许多应用中，与构建复合系统相比，扩大规模的成本回报率更低。例如，假设当前最好的 LLM 能在 30% 的情况下解出编程竞赛题，而把训练预算增加到三倍只能把这一比例提升到 35%；这仍然不够可靠，不足以赢得一场编程竞赛！相比之下，设计一个对模型进行多次采样、逐一测试每个样本等的系统，用今天的模型就可能把性能提升到 80%，[AlphaCode](https://storage.googleapis.com/deepmind-media/AlphaCode2/AlphaCode2_Tech_Report.pdf) 等工作已经证明了这一点。更重要的是，迭代系统设计往往比等待训练运行快得多。我们相信，在任何高价值应用中，开发者都会希望利用一切可用的手段来最大化 AI 质量，因此除了扩大规模之外，他们也会运用系统层面的思路。我们在 LLM 用户身上经常看到这种情况：一个好的 LLM 做出了一个很有吸引力、却令人沮丧地不可靠的首次演示，随后工程团队继续系统性地提升质量。
2. **系统可以是动态的。** 机器学习模型有固有的局限，因为它们是在静态数据集上训练的，所以其“知识”是固定的。因此，开发者需要将模型与其他组件（如搜索和检索）结合起来，以纳入及时的数据。此外，训练会让模型“看到”整个训练集，因此要构建带访问控制的 AI 应用（例如，仅根据用户有权访问的文件来回答用户的问题），就需要更复杂的系统。
3. **借助系统更容易提升可控性与可信度。** 单靠神经网络模型是很难控制的：虽然训练会影响模型，但几乎不可能保证模型一定避免某些行为。使用 AI 系统而非单个模型，可以帮助开发者更严格地控制行为，例如通过过滤模型输出。同样，即便是最好的 LLM 也仍然会产生幻觉，而一个将 LLM 与检索等组件结合的系统，可以通过提供引用或[自动核实事实](https://arxiv.org/pdf/2305.14292.pdf)来提升用户信任。
4. **性能目标差异很大。** 每个 AI 模型都有固定的质量水平和成本，但应用往往需要改变这些参数。在某些应用（例如行内代码补全建议）中，最好的 AI 模型太昂贵，因此 Github Copilot 这类工具使用[精心调优的较小模型和各种搜索启发式方法](https://thakkarparth007.github.io/copilot-explorer/posts/copilot-internals.html)来提供结果。在另一些应用中，即便是 GPT-4 这样的最大模型也太便宜了！许多用户愿意为一份正确的法律意见支付几美元，而不是向 GPT-4 提问只需花费的几美分，但开发者需要设计一个 AI 系统才能利用这笔更大的预算。

生成式 AI 向复合系统的转变，也与其他 AI 领域（如自动驾驶汽车）的行业趋势相吻合：大多数最先进的实现都是由多个专用组件构成的系统（[此处有更多讨论](https://maithraraghu.com/blog/2023/does-one-model-rule-them-all/)）。基于这些原因，我们相信即便模型不断改进，复合 AI 系统仍将是一种主导范式。

## 开发复合 AI 系统

复合 AI 系统虽然能带来明显的好处，但设计、优化和运维它们的方法仍在形成之中。表面上看，AI 系统是传统软件与 AI 模型的组合，但其中存在许多有趣的设计问题。例如，整体的“控制逻辑”应该用传统代码来写（例如调用 LLM 的 Python 代码），还是应该由 AI 模型来驱动（例如调用外部工具的 LLM 智能体）？同样，在复合系统中，开发者应该把资源投到哪里——例如在 RAG 流水线中，是把更多算力（FLOPS）花在检索器上还是 LLM 上更好，还是甚至多次调用 LLM？最后，我们如何才能像训练神经网络那样，对由离散组件构成的 AI 系统进行端到端优化以最大化某个指标？在本节中，我们详细介绍几个示例 AI 系统，然后讨论这些挑战以及相关的最新研究。

### AI 系统的设计空间

下面是几个近期的复合 AI 系统，用以展示设计选择的广度：

| AI 系统 | 组件 | 设计 | 结果 |
| --- | --- | --- | --- |
| [AlphaCode 2](https://storage.googleapis.com/deepmind-media/AlphaCode2/AlphaCode2_Tech_Report.pdf) | - 用于对程序进行采样和打分的微调 LLM - 代码执行模块 - 聚类模型 | 为一道编程题生成多达 100 万个解法，然后进行过滤和打分 | 在编程竞赛中达到人类第 85 百分位的水平 |
| [AlphaGeometry](https://deepmind.google/discover/blog/alphageometry-an-olympiad-level-ai-system-for-geometry/) | - 微调 LLM - 符号数学引擎 | 通过 LLM 迭代地为几何题给出辅助构造建议，并检查符号引擎推导出的事实 | 在限时测试中介于国际数学奥林匹克银牌与金牌得主之间 |
| [Medprompt](https://www.microsoft.com/en-us/research/blog/the-power-of-prompting/) | - GPT-4 LLM - 在正确示例数据库中进行最近邻搜索 - LLM 生成的思维链示例 - 多次采样与集成 | 通过搜索相似示例来构建 few-shot 提示以回答医学问题，为每个示例添加模型生成的思维链，并生成和评判多达 11 个解答 | 优于使用较简单提示策略的 Med-PaLM 等专用医学模型 |
| [Gemini on MMLU](https://blog.google/technology/ai/google-gemini-ai/#performance) | - Gemini LLM - 定制的推理逻辑 | Gemini 针对 MMLU 基准的 CoT@32 推理策略从模型中采样 32 个思维链回答，如果有足够多的回答一致就返回其中得票最高的选项，否则使用不带思维链的生成 | MMLU 上达到 90.04%，相比之下，GPT-4 使用 5-shot 提示为 86.4%，Gemini 使用 5-shot 提示为 83.7% |
| [ChatGPT Plus](https://openai.com/chatgpt/pricing) | - LLM - 用于获取时效性内容的网页浏览器插件 - 用于执行 Python 的 Code Interpreter 插件 - DALL-E 图像生成器 | ChatGPT Plus 这项服务可以调用网页浏览等工具来回答问题；由 LLM 在回应时决定何时以及如何调用每个工具 | 拥有数百万付费用户的流行消费级 AI 产品 |
| [RAG](https://arxiv.org/pdf/2005.11401.pdf)、[ORQA](https://arxiv.org/pdf/1906.00300.pdf)、[Bing](https://bing.com)、[Baleen](https://arxiv.org/pdf/2101.00436.pdf)等 | - LLM（有时会被多次调用） - 检索系统 | 以各种方式将 LLM 与检索系统结合，例如让 LLM 生成搜索查询，或直接针对当前上下文进行搜索 | 搜索引擎和企业应用中广泛使用的技术 |

### 复合 AI 系统的关键挑战

与 AI 模型相比，复合 AI 系统在设计、优化和运维方面提出了新的挑战。

#### 设计空间

针对某一任务可能的系统设计范围极其庞大。例如，即便是在由一个检索器和一个语言模型组成的检索增强生成（RAG）这一简单情形下，也有：(i) 许多检索模型和语言模型可供选择；(ii) 其他可用来提升检索质量的技术，如查询扩展或重排序模型；(iii) 可用来改进 LLM 生成输出的技术（例如，运行另一个 LLM 来[检查](https://arxiv.org/pdf/2305.14292.pdf)输出是否与检索到的段落相关）。开发者必须在这个庞大的空间中探索，才能找到好的设计。

此外，开发者需要在系统各组件之间分配有限的资源，如延迟和成本预算。例如，如果你想在 100 毫秒内回答 RAG 问题，你应该把预算定为检索器 20 毫秒、LLM 80 毫秒，还是反过来？

#### 优化

在机器学习中，要最大化复合系统的质量，往往需要对各组件进行协同优化，使它们能够良好地配合。例如，考虑一个简单的 RAG 应用：LLM 看到用户的问题，生成一个发送给检索器的搜索查询，然后生成答案。理想情况下，应当对 LLM 进行调优，使其生成的查询*对那个特定的检索器*效果良好，同时应对检索器进行调优，使其偏好的答案*对那个 LLM*效果良好。

在 PyTorch 式的单模型开发中，用户可以轻松地对模型进行端到端优化，因为整个模型都是可微的。然而，复合 AI 系统包含搜索引擎或代码解释器之类不可微的组件，因此需要新的优化方法。优化这类复合 AI 系统仍是一个新的研究领域；例如，[DSPy](https://arxiv.org/pdf/2310.03714.pdf) 为由预训练 LLM 和其他组件组成的流水线提供了一个通用优化器，而 [LaMDA](https://arxiv.org/pdf/2201.08239.pdf)、[Toolformer](https://arxiv.org/pdf/2302.04761.pdf) 和 [AlphaGeometry](https://deepmind.google/discover/blog/alphageometry-an-olympiad-level-ai-system-for-geometry/) 等其他系统则在模型训练过程中使用工具调用，使模型针对这些工具进行优化。

#### 运维

对于复合 AI 系统而言，机器学习运维（MLOps）变得更具挑战性。例如，追踪垃圾邮件分类器这类传统 ML 模型的成功率很容易，但对于执行同一任务的 LLM 智能体——它可能使用次数不定的“反思”步骤或外部 API 调用来对一条消息进行分类——开发者应该如何追踪和调试其性能？我们相信，人们将开发出新一代 MLOps 工具来解决这些问题。有趣的问题包括：

- **监控：**开发者如何才能最高效地记录、分析和调试来自复杂 AI 系统的轨迹（traces）？
- **数据运维（DataOps）：**由于许多 AI 系统包含向量数据库之类的数据服务组件，而其行为又取决于所提供数据的质量，因此对这类系统运维的任何关注都应同时覆盖数据流水线。
- **安全：**研究表明，与单个模型相比，复合 AI 系统（例如带内容过滤器的 LLM 聊天机器人）可能带来[事先预料不到的安全风险](https://arxiv.org/pdf/2309.05610.pdf)。保障这些系统的安全需要新的工具。

### 新兴范式

为了应对构建复合 AI 系统的挑战，业界和研究领域正在出现多种新方法。我们重点介绍其中几种使用最广泛的方法，以及我们自己应对这些挑战的研究示例。

**设计 AI 系统：组合框架与策略。**许多开发者现在正在使用[“语言模型编程”](https://www.twosigma.com/articles/a-guide-to-large-language-model-abstractions/)框架，这些框架让他们能够通过对 AI 模型和其他组件的多次调用来构建应用。其中包括 [LangChain](https://www.langchain.com) 和 [LlamaIndex](https://www.llamaindex.ai) 这类由开发者在传统程序中调用的组件库，[AutoGPT](https://autogpt.net) 和 [BabyAGI](https://github.com/yoheinakajima/babyagi) 这类让 LLM 来驱动应用的智能体框架，以及 [Guardrails](https://www.guardrailsai.com/)、[Outlines](https://outlines-dev.github.io/outlines/)、[LMQL](https://lmql.ai) 和 [SGLang](https://arxiv.org/pdf/2312.07104.pdf) 这类用于控制语言模型输出的工具。与此同时，研究者们正在开发大量新的推理策略，利用对模型和工具的调用来生成更好的输出，例如[思维链](https://arxiv.org/pdf/2201.11903.pdf)、[自一致性](https://arxiv.org/pdf/2203.11171.pdf)、[WikiChat](https://arxiv.org/pdf/2305.14292.pdf)、[RAG](https://arxiv.org/pdf/2005.11401.pdf) 等。

**自动优化质量：DSPy。**[DSPy](https://arxiv.org/pdf/2310.03714.pdf) 来自学术界，是首个旨在对由 LLM 调用和其他工具组成的系统进行优化、以最大化目标指标的框架。用户用对 LLM 和其他工具的调用编写应用，并提供一个目标指标（例如验证集上的准确率），然后 DSPy 通过为每个模块创建提示指令、few-shot 示例和其他参数选择来自动调整流水线，以最大化端到端性能。其效果类似于在 [PyTorch](https://pytorch.org) 中对多层神经网络进行端到端优化，只不过 DSPy 中的模块并不总是可微的层。为此，DSPy 以一种干净利落的方式利用了 LLM 的语言能力：要指定每个模块，用户需编写一个自然语言签名，例如 `user_question -> search_query`，其中输入和输出字段的名称是有意义的，而 DSPy 会自动将其转化为带有指令、few-shot 示例的合适提示，甚至是对底层语言模型的权重更新。

**优化成本：FrugalGPT 与 AI 网关。**可供选择的 AI 模型和服务种类繁多，要为应用挑选合适的模型和服务并非易事。此外，不同的模型在不同输入上可能有更好的表现。[FrugalGPT](https://arxiv.org/pdf/2305.05176.pdf) 是一个框架，可在满足目标预算的前提下，自动将输入路由到不同的 AI 模型级联，以最大化质量。它基于一小批示例学习路由策略，在成本相同的情况下最多可比最好的 LLM 服务高出 4%，或在保持质量相当的同时将成本降低最多 90%。FrugalGPT 是 AI 网关或路由器这一更广泛的新兴概念的一个例子，这一概念已在 [Databricks AI Gateway](https://docs.databricks.com/en/generative-ai/external-models/index.html)、[OpenRouter](https://openrouter.ai) 和 [Martian](https://withmartian.com) 等软件中实现，用于优化 AI 应用中每个组件的性能。当 AI 任务在复合系统中被拆分成更小的模块化步骤时，这些系统的效果甚至更好，因为网关可以为每个步骤分别优化路由。

**运维：LLMOps 与 DataOps。**AI 应用一直都要求对模型输出和数据流水线两方面进行仔细监控，才能可靠运行。然而，对于复合 AI 系统而言，系统在每个输入上的行为可能复杂得多，因此追踪应用所采取的全部步骤和中间输出就非常重要。[LangSmith](https://www.langchain.com/langsmith)、[Phoenix Traces](https://docs.arize.com/phoenix/quickstart/llm-traces) 和 [Databricks Inference Tables](https://www.databricks.com/blog/announcing-inference-tables-simplified-monitoring-and-diagnostics-ai-models) 等软件可以细粒度地追踪、可视化和评测这些输出，在某些情况下还能将它们与数据流水线质量及下游指标关联起来。在研究领域，[DSPy Assertions](https://arxiv.org/pdf/2312.13382.pdf) 试图将监控检查的反馈直接用于 AI 系统中以改进输出，而 [MT-Bench](https://arxiv.org/pdf/2306.05685.pdf)、[FAVA](https://arxiv.org/pdf/2401.06855.pdf) 和 [ARES](https://arxiv.org/pdf/2311.09476.pdf) 等基于 AI 的质量评测方法则致力于实现质量监控的自动化。

## 结论

生成式 AI 通过自然语言提示解锁了广泛的能力，让每一位开发者都为之兴奋。然而，随着开发者的目标从演示原型转向最大化 AI 应用的质量，他们正越来越多地转向复合 AI 系统，将其作为控制和增强 LLM 能力的一种自然方式。开发复合 AI 系统的最佳实践是什么，这仍是一个悬而未决的问题，但已经有了一些令人兴奋的方法来辅助设计、端到端优化和运维。我们相信，复合 AI 系统今后仍将是最大化 AI 应用质量与可靠性的最佳方式，并且可能是 2024 年 AI 领域最重要的趋势之一。

本文的 BibTex：

```
@misc{compound-ai-blog,
  title={The Shift from Models to Compound AI Systems},
  author={Matei Zaharia and Omar Khattab and Lingjiao Chen and Jared Quincy Davis
          and Heather Miller and Chris Potts and James Zou and Michael Carbin
          and Jonathan Frankle and Naveen Rao and Ali Ghodsi},
  howpublished={\url{https://bair.berkeley.edu/blog/2024/02/18/compound-ai-systems/}},
  year={2024}
}
```
