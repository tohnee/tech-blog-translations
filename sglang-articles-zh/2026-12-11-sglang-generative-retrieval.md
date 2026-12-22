---
title: "SGLang 中的生成式检索：生产规模的约束束搜索"
title_en: "Generative Retrieval in SGLang: Production‑Scale Constrained Beam Search"
author: "NVIDIA and the SGLang team"
date: "December 11, 2026"
source: https://lmsys.org/blog/2026-12-11-sglang-generative-retrieval/
translated: 2026-12-22
previewImg: /images/blog/sglang-generative-retrieval/fig1-gr-overview.png
type: blog
---

# SGLang 中的生成式检索：生产规模的约束束搜索

> 原文：[Generative Retrieval in SGLang: Production‑Scale Constrained Beam Search](https://lmsys.org/blog/2026-12-11-sglang-generative-retrieval/) · LMSYS Blog · NVIDIA and the SGLang team

NVIDIA and the SGLang team 2026 年 12 月 11 日

本页目录

- [要点](#要点)
- [什么是生成式检索？](#什么是生成式检索)
- [论文案例研究：LinkedIn 中的 GR](#论文案例研究linkedin-中的-gr)
- [为什么用 SGLang 做生成式检索](#为什么用-sglang-做生成式检索)
- [结果：相同延迟下承载 4–9 倍的负载](#结果相同延迟下承载-49-倍的负载)
- [这对成本意味着什么](#这对成本意味着什么)
- [OneRec 在四款 GPU 上的延迟](#onerec-在四款-gpu-上的延迟)
- [宽束路径是如何工作的](#宽束路径是如何工作的)
- [束组：作为请求参数的束搜索](#束组作为请求参数的束搜索)
- [Trie-Head：把目录放进模型内部](#trie-head把目录放进模型内部)
- [共享上下文注意力：提示词只读一次](#共享上下文注意力提示词只读一次)
- [降低束解码的启动开销](#降低束解码的启动开销)
- [正确性与局限](#正确性与局限)
- [快速上手](#快速上手)
- [在上游的一年](#在上游的一年)
- [下一步与如何参与贡献](#下一步与如何参与贡献)
- [致谢](#致谢)
- [基准测试配置](#基准测试配置)
- [参考文献](#参考文献)

## 要点

借助 [SGLang v1.0.0](https://github.com/sgl-project/sglang/releases/tag/v1.0.0)，开发者现在可以直接在 SGLang 中服务用于搜索和推荐的生成式检索（generative retrieval, GR）模型，使用的正是他们已经用于聊天和评分的同一套推理引擎。这些模型生成的不是文本，而是有效目录条目的排序列表，从商品、视频到职位信息和候选人档案。

SGLang 原生支持受目录约束的宽束搜索（beam search），无需专门的推理引擎就能让这类负载在生产规模下实际可服务。主要改进包括：

- **相同延迟下每 GPU 的负载提升 4-9 倍。** 例如，在 LinkedIn，单张 NVIDIA H200 GPU 在资格检索上的 QPS 从 3 提升到 28，在 Hiring Assistant 候选人寻源上的 QPS 从 6 提升到 24 [[1]](https://arxiv.org/abs/2611.22309)。这相当于用 11% 到 25% 的推理 GPU 承载同样的负载。
- **束搜索现在是一个请求参数。** 只需在 SGLang 原生的 HTTP 和 Python API 上设置 `beam_width`，它就能与聊天和评分流量一同运行。这里的目录约束只需额外增加一个随模型一起发布的文件。
- **目录就在模型内部。** Trie-Head [[1]](https://arxiv.org/abs/2611.22309) 是一个模型原生的输出头，它让解码始终落在有效的目录 ID 上，同时保留全词表分数，既没有 Python 回调，也不需要重新训练。
- **共享上下文注意力（shared-context attention）** [[1]](https://arxiv.org/abs/2611.22309) 让每个最多包含 128 个束的分块只读取一次请求的提示词，而不是每个束读一次。
- **束解码的启动开销更低。** NVIDIA 的无同步启动（sync-free launch）在 NVIDIA RTX PRO 6000 Blackwell 上（1 到 4 个在途请求）把平均延迟降低了 12.2% 到 22.5%；将在下一个版本推出的束 CUDA 图在 NVIDIA B300 上（0.6B 模型，一个在途请求）最多可降低 66.9%，且产生的结果与 eager 解码逐位一致。在一项不带目录约束的独立 [OneRec-1.7B 基准测试](#onerec-在四款-gpu-上的延迟)中，评审中的 SGLang 构建相对此前公开的 SGLang 结果，在 L20 上实现了 **1.7–5.7 倍加速**，在 H20 上实现了 **1.9–4.7 倍加速**，以整批 P99 延迟衡量。

## 什么是生成式检索？

生成式检索（GR）使用语言模型直接生成目录条目的 ID，适用于任何需要一份有效条目候选清单的应用场景，无论是招聘搜索的候选人、信息流中的视频或文章、竞价的广告、商店里的商品，还是求职者的职位。

设想这样一个场景：招聘人员输入他们要找的人：*一位资深后端工程师，具备分布式系统的深度功底、有 Kubernetes 经验，并且偏好奥斯汀*。在搜索框背后，模型只有不到一秒钟的时间把这一意图转化为一个包含一千名值得筛选的候选人的池子，而且每个候选人都必须是目录中真实有效的成员。

在这些工程师中，有的人把 Kubernetes 列为一项技能，有的人则描述了自己构建和运维过的集群。GR 则生成候选，增添了另一个候选人来源。随后它把布尔检索和语义检索的结果合并起来，并在招聘人员看到结果之前进行排序和重排。

从技术角度看，运行嵌入搜索的一种常见方式是使用**双塔模型**（two-tower model）。一个编码器会事先把档案转换成向量，这样当招聘人员搜索时，**近似最近邻（approximate nearest-neighbor, ANN）** 索引就会找出相近的向量并返回它们的**条目 ID**（item ID），供系统查找对应的档案。在这里，每份档案只得到一个相似度分数，所以*一位有深厚 Kubernetes 经验的资深工程师*即使不住在奥斯汀，也能得到很高的分数。

生成式检索为每个目录条目赋予一个**语义 ID（semantic ID, SID）**，也就是一串简短的码，例如 `(17, 4, 9)`，每个码都取自一个小型码本。相关的条目共享前缀，模型以整个请求为条件，一次一个码地*生成* ID。注意，GR 在这里充当的是一个补充性的候选来源，最终用户看到什么，仍由下游的排序和人工审核决定。

服务 GR 之所以困难，有两个原因 [[1]](https://arxiv.org/abs/2611.22309)。首先，大多数 SID 码组合没有任何含义，因此最终构成 **trie**（前缀树）的有效 ID 会约束可以解码出的具体条目。其次，候选池需要大量 ID，因此引擎必须运行**束搜索**（beam search），在每一步保留最好的 B 个部分 ID。在论文的两个 LinkedIn 负载中，B 分别设为 1,800 和 2,000 [[1]](https://arxiv.org/abs/2611.22309)。

![一张图看懂生成式检索：一个招聘意图请求经过 GR 解码器模型，宽度为 4 的束在一个三层 SID trie 中展开，剪掉没有对应目录条目的前缀，并把完成的 SID 解析为目录条目](/images/blog/sglang-generative-retrieval/fig1-gr-overview.gif)

**图 1.** 束前沿在一个三层 SID trie 中展开，正如论文中的三步 trie 约束束搜索。没有对应目录条目的前缀会被剪掉，完成的 SID 则解析为条目。解码只有三步深，但非常宽，并且每一步都要检查有效性。

与聊天不同，一个 GR 请求只有一个由所有束共享的提示词、仅三个解码步骤，以及数千条候选序列。论文指出了两个主要开销 [[1]](https://arxiv.org/abs/2611.22309)。第一，模型为每个束对整个词表打分，随后约束检查又把其中几乎全部丢弃。第二，每个束都要重新读取同一个提示词，尽管各束之间只相差一两个 token。SGLang 的 GR 技术栈把这两者都消除了。

### 论文案例研究：LinkedIn 中的 GR

论文评估了两个源自 LinkedIn 生产环境、在目录、输入和服务目标上各不相同的负载 [[1]](https://arxiv.org/abs/2611.22309)：

| 负载 | 模型输入 | SID 所指代的对象 | 服务目标 |
| --- | --- | --- | --- |
| LinkedIn Hiring Assistant 候选人寻源 | 招聘人员的招聘意图，可以组合角色、技能、经验和地点，并在校准过程中加以细化 | 会员（稀疏 trie，每个码本 8,192 个码） | 在线服务；负载下的 p95 延迟 |
| 资格检索平台 | 一份会员档案（平均约 1,653 个 token） | 资格：技能、经验、教育、执照（稠密 trie，256 个码） | 面向全目录标注的吞吐量 |

在这两个负载中，每个 SID 都是由 3 个码本取出的 3 个码，只有很小一部分码三元组指代真实条目 [[1]](https://arxiv.org/abs/2611.22309)。根据论文，把生成的 SID 映射到会员记录是在一个独立的、受访问控制的服务中完成的，解析出的候选会与现有布尔寻源和语义寻源得到的候选汇合，再进入下游的排序和招聘人员审核。论文还指出，预测出的资格标签不会被单独用来做出关于会员的决策。

同样的形态远不止适用于招聘：新闻或媒体信息流的文章和视频、竞价的广告候选、商店里的商品、求职者的职位。TIGER [[6]](https://arxiv.org/abs/2305.05065) 为推荐引入了基于 SID 的检索，OneRec [[5]](https://arxiv.org/abs/2502.18965) 等工业界生成式推荐系统则用束搜索解码语义 ID。换掉目录、码本和 trie，服务路径保持不变。

## 为什么用 SGLang 做生成式检索

采用 GR 的团队往往最终得维护一个 fork 或一个单模型引擎。我们想要的恰恰相反：让 GR 成为团队已经在运行的服务器上的一项普通功能。

**用起来很简单。** 在原生 `/generate` HTTP API 或 Python `sgl.Engine` 上，束搜索就是一个采样参数 `beam_width`；目录约束只需增加一个 trie 文件和一个配置 flag。排好序的 ID 和每个序列的分数通过 `meta_info.beam_results` 返回。

**它灵活且可扩展。** 任何词表中包含 SID token 的 Hugging Face 因果语言模型（causal LM）都可以使用。trie 是可选的，束宽按请求设置（已测试至多 5,000 个束），束搜索、聊天和评分请求共用同一台服务器。目录是一个有文档说明、随模型一起发布的张量文件，快速路径通过 flag 切换，trie 无法表达的约束仍然可以使用自定义 logit processor。

**它的性能也很出色，而且是 SGLang 主线的一部分。** 每 GPU 可承载的负载提升数倍（见下文[结果](#结果相同延迟下承载-49-倍的负载)），并且默认保留全词表分数。束搜索、Trie-Head 和共享上下文注意力都随 [SGLang v1.0.0](https://github.com/sgl-project/sglang/releases/tag/v1.0.0) 一起发布，而不是在某个 fork 里，因此 GR 用户可以继承每一次发布、每一项硬件适配和每一轮 CI 运行。

采用它的方式有几种。把 SGLang 作为你的**检索服务**来运行并调用 `/generate`。保留现有的推理引擎处理聊天或排序，把 SGLang **作为检索边车（sidecar）部署在它旁边**；GR 返回的是一个 ID 列表，因此下游什么都不用改。使用 `sgl.Engine` 运行诸如资格标注之类的**离线批处理**任务。如果你还运行一个 LLM 重排器，也可以通过 SGLang 的 Score API 来服务它。我们此前与 LinkedIn 合作的文章展示了如何将它用于 JEV 类决策模型 [[2]](https://lmsys.org/blog/2026-09-25-sglang-decision-models/)。

## 结果：相同延迟下承载 4–9 倍的负载

Trie-Head 论文 [[1]](https://arxiv.org/abs/2611.22309) 在单张 H200 上回放了这两个 LinkedIn 负载，并与 [SGLang 0.5.19](https://github.com/sgl-project/sglang/releases/tag/v0.5.19) 的束搜索进行对比，后者使用 Python 自定义 logit processor（custom logit processor, CLP），这是约束解码的常规做法。模型和 checkpoint 保持不变。容量是指每次运行的平均 p95 延迟保持在 1.2 s 以内且至少 98% 的请求得以完成时所能施加的最高负载。这些数字来自论文所用的、包含 Trie-Head 和共享上下文注意力的构建版本，早于 NVIDIA 的无同步启动和 NVIDIA CUDA™ 图相关工作落地。

![单张 H200 上的 LinkedIn 负载：资格检索与 Hiring Assistant 候选人寻源在并发 1 到 32 下的闭环吞吐量，以及开环 p95 延迟随施加负载的变化，对比 SGLang 0.5.19 束搜索加 Python CLP 与 Trie-Head 加共享上下文注意力](/images/blog/sglang-generative-retrieval/fig2-linkedin-capacity.png)

**图 2.** 论文中源自生产环境的 LinkedIn 回放。左图：并发 1 到 32 下完成的 QPS。右图：每次运行的平均 p95 延迟随施加负载的变化（对数坐标）；当 p95 保持在 1.2 s 以内且至少 98% 的请求完成时，该负载视为通过。通过标准的最高负载用圆圈标出。B 为束宽；C 为每个码本的码数。  
**值得注意：** 在目标约束内的容量从 3 个施加 QPS 上升到 28 个（资格检索平台），从 6 个上升到 24 个（LinkedIn Hiring Assistant）。

论文报告说，下文[解释](#宽束路径是如何工作的)的这两种机制可以协同工作。在资格检索平台上，并发 4 时单独使用 Trie-Head 可带来 1.21× 的闭环吞吐量，单独使用共享上下文注意力时为 2.52×，两者同时使用时为 4.23×。在 LinkedIn Hiring Assistant 上，并发 8 时单独使用各自为 1.50×，两者同时使用为 2.37×。论文指出这些行来自不同的构建版本，因此不是同一构建下的消融。

### 这对成本意味着什么

固定延迟目标下的容量可以直接换算为 GPU 数量。服务同样的 LinkedIn Hiring Assistant 负载现在只需约 25% 的推理 GPU，资格检索平台则只需约 11%。对于离线标注，把论文中资格检索平台的闭环增益（3.63–5.57×）取倒数 [[1]](https://arxiv.org/abs/2611.22309)，推理 GPU 小时数可降至基线的 18–28%。这些是推导出来的、仅针对推理的估计，而不是实测的节省：如前所述，分词、标识符解析和其他 CPU 侧工作并不随 GPU 推理时间等比例变化 [[1]](https://arxiv.org/abs/2611.22309)。

### OneRec 在四款 GPU 上的延迟

这些加速在一个公开模型上同样可见。在 OneRec-1.7B [[5]](https://arxiv.org/abs/2502.18965) 上，不带目录约束，我们在 NVIDIA H20、RTX PRO 6000 Blackwell、A100 和 L20 GPU 上，于 1,024 个输入 token、128 或 256 个束、batch 为 1、4 或 8 的条件下，把此前公开报告的 SGLang 延迟与当前 SGLang 加上评审中的无 trie 选择分支的运行结果进行了比较。这里是整批 P99，而不是上文的 p95 生产指标，并且构建版本和一些设置有所不同，因此应把它看作一次端到端的升级，而不是对某一项单独优化的度量。

![OneRec-1.7B 的整批 P99 延迟，新旧 SGLang 对比，在 H20、RTX PRO 6000、A100 和 L20 上，batch 大小为 1、4 和 8，束数为 128 或 256](/images/blog/sglang-generative-retrieval/fig3-onerec-latency.png)

**图 3.** 在 GPU、batch 大小和束宽匹配时的整批 P99；橙色为旧版，蓝色为新版，各面板的坐标轴独立缩放。构建版本和一些设置有所不同，因此这是端到端比较，而不是同一构建下的消融。  
**值得注意：** 在全部 24 组配对中，新版 SGLang 快 1.43–6.58×。

## 宽束路径是如何工作的

有三项改动让受约束的宽束变得可以负担：

- 束组（beam group）让束搜索成为 SGLang 中一个普通的请求，
- Trie-Head 把目录条目移入模型，使得每一步只对有效条目打分，而不是对整个词表打分，以及
- 共享上下文注意力 [[1]](https://arxiv.org/abs/2611.22309) 让每个束分块只读取一次共享提示词，而不是每个束读一次。

NVIDIA 随后的运行时工作则让 GPU 保持繁忙。

### 束组：作为请求参数的束搜索

我们首先让束搜索成为 SGLang 的一个普通组成部分，而不是一种特殊模式。`beam_width` 可由请求设置，`n` 参数则控制返回多少条序列。在内部，该请求会变成一个*束组*（beam group）：它的各行共享提示词的 KV 缓存，而不是复制一份，并由一个协调器在所有行之间选出下一个前沿。这里的束组与其他请求共用同样的连续批和内存池，因此束宽可以按请求变化而无需重启。论文 [[1]](https://arxiv.org/abs/2611.22309) 描述了这种共享提示词加私有束尾（beam tail）的设计，以及在共享的调度和内存之上实现按请求设置束宽。调度器恰好预留一个束组所需的解码槽位，并且绝不会只抢占一个束组的一部分。

![混合束宽的连续批处理：带有 16、64、256 和 2,000 个束的请求与三个聊天请求在同一个解码批中运行，每个束组指向一个共享的提示词 KV 块，全束解码步骤回放下一个已捕获的 CUDA 图尺寸](/images/blog/sglang-generative-retrieval/fig4-mixed-width-batching.gif)

**图 4.** 准入之后，带有 16、64、256 和 2,000 个束的请求与聊天请求在同一个解码批中运行；每个束组的各行指向一个共享的提示词 KV 块，并且在混合束宽回放（评审中）下，仅含束行的步骤只回放下一个已捕获的 CUDA 图尺寸，并对余下部分进行填充。  
**值得注意：** 一台服务器和一个内存池就能服务所有束宽以及普通流量。

### Trie-Head：把目录放进模型内部

约束解码的常规方式是通过 CLP，即一个 Python 回调，它在 trie 中查找每个部分 ID 并屏蔽其他所有 token。在 2,000 个束的宽度下，它正处于循环中最热的部位。LM head 对每个束上的每个词表 token 都打分，Python 构建一个覆盖整个词表的掩码，然后选择操作再遍历所有这些。

Trie-Head 在 [[1]](https://arxiv.org/abs/2611.22309) 中提出，它把约束移入模型的输出路径，用一个模型原生的输出头取代 Python 回调。trie 以一个小型张量文件的形式随模型一起发布，SGLang 在加载时对其进行校验，并把它保留在 GPU 上。每一步只投影当前活跃的码本，也就是几百到几千个 token，而不是整个词表，并在设备上检查有效的子节点。

这里微妙的地方在于*打分*。由于各个束要争夺槽位，每个束仍然必须在*整个*词表上做归一化。Trie-Head 把这个归一化因子分块流式地送过 LM head，每处理完一块就将其丢弃，因此每个有效 token 都保留其全词表分数，也就是稠密解码所算出的同一个值，且无需重新训练。另外，由于 SID 的各步没有停止 token，它每一步只保留 B 个候选（B 为束宽），而不是 2B 个。

![Trie-Head 在 GPU 上的数据流：隐藏状态经过一个活跃码本头和一个流式的全词表归一化因子，然后是 GPU 上的 trie 成员检查和按请求的 top-B 选择，解码路径上没有 Python](/images/blog/sglang-generative-retrieval/fig5-trie-head.gif)

**图 5.** 使用 Trie-Head 之后：每一步只投影活跃码本，流式地计算全词表归一化因子，并在 GPU 上检查 trie，取代了基线中稠密的全词表分数、Python 回调和 top-2B 选择。  
**值得注意：** 保留的分数从 N × V 缩减到 N × C，Python 退出了解码循环，而模型的分数没有变化。

### 共享上下文注意力：提示词只读一次

正如论文所描述的 [[1]](https://arxiv.org/abs/2611.22309)，在第一步之后，一个请求的所有束都关注同一个提示词，只是尾部相差一两个 token。普通的解码注意力把每个束当作独立的序列处理，因此提示词要按束各读一次。

共享上下文注意力 [[1, §4]](https://arxiv.org/abs/2611.22309) 把 Hydragen [[4]](https://arxiv.org/abs/2402.05099) 等先前工作中的共享前缀思想应用到束组上。它把束的查询按块切分，每块只读取一次提示词的 K/V；SGLang 的内核使用最多 128 个束的分块。它单独关注每个尾部，并用在线 softmax 合并把两部分结合起来，这一合并在数学上是精确的；结果与其他注意力后端的差异仅来自浮点运算顺序。使用 128 束的分块时，2,000 个束每一步只需读取 16 次提示词，而不是 2,000 次，并且节省的量随提示词长度和束宽而增长。

![共享上下文注意力：共享的提示词 K/V 每个包含 128 个束的分块只流式读取一次，每个束的私有尾部单独读取，两个 softmax 状态被精确合并](/images/blog/sglang-generative-retrieval/fig6-shared-context-attention.gif)

**图 6.** 共享上下文注意力每个束分块只流式读取一次提示词，单独读取每个束的短私有尾部，并合并两个 softmax 状态。作为起点的逐行注意力则把整个提示词流式地传给每个束。  
**值得注意：** 在 B = 2,000 时使用 128 束的分块，每步的提示词读取次数从 2,000 次降到 16 次。

## 降低束解码的启动开销

数学层面的问题解决之后，一个新的瓶颈出现了：在 NVIDIA RTX PRO 6000 上，对于一个 256 束的请求，GPU 有 69% 的时间处于空闲，因为主机在启动内核、做同步和回收垃圾。NVIDIA 的 Xinyu Liu 为 SGLang 带来了无同步启动和束解码 CUDA 图。

首先，束解码路径不再等待主机。输入上传不再阻塞，纯束批会跳过不必要的算子，因此束选择几乎立即就能启动 GPU 工作，而主机同时准备下一步。其次，束解码步骤变成了 CUDA 图，其回放结果与 eager 解码逐位一致。这两项都是在 v1.0 发布分支切出之后才合并的，因此将随下一个 SGLang 版本发布。评审中的后续工作把回放扩展到混合束宽，并在没有 trie 时加速选择，对于 RTX PRO 6000 上 256 束的 OneRec-1.7B，可将批延迟降低 8.9%–15.3%。

![从 GPU 气泡到图回放：一个束请求的 CPU 和 GPU 泳道，以及四张测量卡片，分别对应 eager 解码、无同步启动、束解码 CUDA 图和适用于任意束宽组合的图](/images/blog/sglang-generative-retrieval/fig7-cuda-graphs.gif)

**图 7.** 最终阶段的 CPU 和 GPU 泳道：借助可变束宽的图（评审中），每一个解码步骤，包括混合束宽的批，都是一次图回放。它建立在三个更早的阶段之上：eager 解码，由主机启动每一个内核而 GPU 等待；无同步启动；以及固定束宽的束 CUDA 图。  
**值得注意：** 每个阶段都标注了各自的测试设置；各阶段的收益不能相乘。

## 正确性与局限

快速路径不会改变模型返回的结果。在论文中，trie 产物会对照它所编码的目录进行检查，一个稠密评分 oracle 证实 Trie-Head 的紧凑分数与稠密评分相匹配 [[1, §5.3; Appendix B]](https://arxiv.org/abs/2611.22309)。还存在一种对全词表归一化因子做近似的更快模式，但它是可选项，从不是默认设置。相对于 Python CLP 基线，论文报告资格检索平台的全束 SID 集合一致率为 97.50%，LinkedIn Hiring Assistant 为 93.58%，这是对每个负载 1,000 条提示词取平均的结果。集合一致率并不是逐位等价的保证：差异来自浮点求和顺序，它会在截断边界处重排分数几乎打平的束，而每个返回的 ID 都是有效的目录条目。

目前仍有一些局限。束搜索只在原生 API 上开放，尚未支持 OpenAI 兼容 API。SID 的深度是固定的，因此 `max_new_tokens` 必须等于码本的数量。在混合束宽回放落地之前，束解码图在每台服务器上只能回放一种固定束宽。束搜索尚不能与投机解码、PD 分离或 DP 注意力结合，而 trie 无法表达的约束（例如按请求的资格限制）仍然需要自定义 logit processor。其中大多数都列在[下一步](#下一步与如何参与贡献)的路线图中。

## 快速上手

安装 [SGLang v1.0.0](https://github.com/sgl-project/sglang/releases/tag/v1.0.0)（`uv pip install -U "sglang==1.0.0.*"`）即可开始！它包含了上文提到的围绕束搜索、Trie-Head 和共享上下文注意力的各项改进。要服务一个带目录约束的 GR 模型，只需在其 `config.json` 中添加 `"beam_trie_output_head": true`，并指定包含相应权重的 `trie_output_head.safetensors`。该格式在 `python/sglang/srt/beam_search/trie_config.py` 中有文档说明。然后你就可以在启用共享上下文注意力的情况下启动服务，并提交指定了 `beam_width` 的请求：

```
SGLANG_ENABLE_BEAM_SHARED_CONTEXT_ATTENTION=1 \
python -m sglang.launch_server --model-path <your-gr-model> \
  --attention-backend flashinfer \
  --cuda-graph-bs-decode 256 512 1024 2048 --max-running-requests 2560

curl -s localhost:30000/generate -H 'Content-Type: application/json' -d '{
  "text": "<request context>",
  "sampling_params": {"beam_width": 256, "n": 256, "max_new_tokens": 3}}' \
  | jq '.meta_info.beam_results[:3]
        | map({ids: .output_ids, score: .meta_info.sequence_score})'
```

对于离线批处理任务，Python 引擎接受同样的采样参数：

```
import sglang as sgl

llm = sgl.Engine(model_path="<your-gr-model>", attention_backend="flashinfer")
out = llm.generate("<request context>",
                   {"beam_width": 256, "n": 256, "max_new_tokens": 3})
top3 = out["meta_info"]["beam_results"][:3]
```

注意，每个束都会作为一行计入 `--max-running-requests` 和 CUDA 图尺寸，因此 `max_new_tokens` 应当等于码本的数量。

NVIDIA 的束解码 CUDA 图将在下一个 SGLang 版本中推出。届时，请在上面的启动命令中添加两个变量：

```
SGLANG_ENABLE_BEAM_DECODE_GRAPH=1 \
SGLANG_BEAM_DECODE_GRAPH_FIXED_WIDTH=256 \
SGLANG_ENABLE_BEAM_SHARED_CONTEXT_ATTENTION=1 \
python -m sglang.launch_server ...
```

在混合束宽回放落地之前，请把 `SGLANG_BEAM_DECODE_GRAPH_FIXED_WIDTH` 设为你最常用的束宽；其他束宽将以 eager 模式运行。

## 在上游的一年

这不是由某一个团队或某一个 pull request 单独完成的。它靠的是群策群力：来自各家公司和 SGLang 社区的贡献者在彼此的工作之上不断构建。

2025 年 12 月，腾讯为 SGLang 提出了一个完整的束搜索设计，包括按请求设置的束宽、按序列的分数以及 OpenAI 兼容的端点。那个 pull request 没有被合并，但它的设计影响了后来的工作。

2026 年年中，LinkedIn 的开发者对这项工作做了变基，使之达到生产可用水平；SGLang 的 Liangsheng Yin 将其重写为一等的请求参数，并于 8 月合并。11 月，LinkedIn 的开发者加入了 Trie-Head 和共享上下文注意力，配套论文对此做了描述 [[1]](https://arxiv.org/abs/2611.22309)；两者都是 [SGLang v1.0.0](https://github.com/sgl-project/sglang/releases/tag/v1.0.0) 的一部分。不到两周之后，NVIDIA 的无同步启动和 CUDA 图相关工作也接踵而至。

![2025 年 1 月至 2026 年 12 月 SGLang 束搜索工作时间线，按贡献者群体着色：腾讯、LinkedIn 的开发者、SGLang 团队、NVIDIA、北京大学和社区](/images/blog/sglang-generative-retrieval/fig8-timeline.gif)

**图 8.** 2025 年 1 月至 2026 年 12 月的里程碑，按贡献者群体着色，社区的修复和扩展 PR 聚集在其下方。  
**值得注意：** 这项工作在腾讯、LinkedIn 的开发者、SGLang 团队、NVIDIA、北京大学和社区之间接力推进。

已有近 20 位贡献者提交过束搜索相关的 pull request，从调度器修复到张量并行选择。

## 下一步与如何参与贡献

SGLang 中的 GR 推理服务仍处于起步阶段。剩余的工作——也是你的贡献最能发挥作用的地方——在[这份 RFC](https://github.com/sgl-project/sglang/issues/48766)中跟踪。

如果你在生产环境中运行生成式检索或推荐，欢迎在 [sgl-project/sglang](https://github.com/sgl-project/sglang) 中开 issue 或提交 pull request，也可以在 [SGLang Slack](https://slack.sglang.io) 频道上找到我们。

## 致谢

我们感谢腾讯的 Wu Yinguang，他的束搜索设计为这项工作奠定了基础；感谢 SGLang 的 Liangsheng Yin，他落地了束搜索，并在此后把关每一次重大变更。

我们感谢来自 LinkedIn 的贡献者（论文、PR）：Vedant Jhaveri、Arashpreet Singh Mor、Satyam Kumar、Alex Tsun、Qing Lan、Shaunak Mishra、Sriram Vasudevan、Chunnan Yao、Fedor Borisyuk 和 Shirisha Singh。

我们感谢 NVIDIA 的 Xinyu Liu、Junyi Qiu、Yulu Liu（实习生）、Bin Chai 和 Alex Liu，感谢他们为 SGLang 贡献的多次讨论和 GPU 优化。

我们也感谢社区贡献者：laixinn、LingZ315、chenxb002、ishandhanani、yych0745、joshuuuasu、davidliuk、deep1blue、apex-mochen、wangwu-30、kjuuii、GEJXD 和 Haoyang Ping（北京大学）。

最后，我们感谢 SGLang 的 Lingyan Hao 和 NVIDIA 的 Lomis Chen，感谢他们把社区凝聚在一起，并在产品、优先级排序和协调对齐方面提供的更广泛支持。

## 基准测试配置

**论文中报告的源自生产环境的回放** [[1, §6.1, Table 1; Appendix C, Table 10]](https://arxiv.org/abs/2611.22309)：

- **硬件：** 每次运行使用一张 H200，权重和 KV 缓存均为 BF16。
- **资格检索平台：** 0.6B 模型，B = 1,800，基于 3 个各含 256 个码的码本的稠密 trie，提示词平均 1,653 个 token，前缀缓存开启。
- **LinkedIn Hiring Assistant：** 1.7B 模型，B = 2,000，基于 3 个各含 8,192 个码的码本的稀疏 trie，提示词 252 个 token，前缀缓存关闭。
- **协议：** 五次运行，每次测量 1,000 个请求。当每次运行的 p95 平均值保持在 1.2 s 以内且至少 98% 的请求完成时，该负载视为通过。
- **基线：** [SGLang 0.5.19](https://github.com/sgl-project/sglang/releases/tag/v0.5.19) 原生束搜索加 Python CLP。新路径为论文所用的构建。
- **组件增益** 为并发 4（资格检索平台）和并发 8（LinkedIn Hiring Assistant）下的闭环吞吐量。

**图回放：** B300，Qwen3-0.6B 配合一个包含一百万个条目的 trie，2,048 个 token 的提示词，256 个束，三个新生成的 token。结果为一个在途请求时的平均延迟。

**无同步启动：** RTX PRO 6000（SM120），并发 1–4。**混合束宽图：** H100，Qwen3-0.6B，一个在途请求在 16/64/256 几种束宽之间循环。**无 trie 选择：** RTX PRO 6000，OneRec-1.7B（词表 176,384），1,024 个输入 token，3 个输出 token，整批延迟。

**四款 GPU 上的 OneRec P99：** OpenOneRec/OneRec-1.7B，BF16，1,024 个输入 token，三个生成的 SID token，全词表，目录约束关闭。新的运行使用评审中的无 trie 选择分支（版本 a3551f5），在禁用前缀缓存、预热三次之后对 48 个整批计时。较早的数值是此前公开发表的 SGLang 结果，从图表中读出，因此设置和样本数量有所不同。

**成本估计** 用基线的 GPU 需求除以实测的容量比或吞吐量比。它们只覆盖 GPU 推理，不包括分词、ID 解析或其他流水线阶段。

## 参考文献

1. Jhaveri 等，[*Efficient Wide-Beam Generative Retrieval with Model-Native Trie Decoding and Shared-Context Attention*](https://arxiv.org/abs/2611.22309)。arXiv:2611.22309, 2026。
2. Ramachandran 等，[*Scaling JEV-like Decision Models with SGLang*](https://lmsys.org/blog/2026-09-25-sglang-decision-models/)。LMSYS 博客，2026 年 9 月。
3. NVIDIA recsys-examples，[*SID-GR Inference*](https://github.com/NVIDIA/recsys-examples/tree/main/examples/sid-gr-inference)。
4. Juravsky 等，[*Hydragen: High-Throughput LLM Inference with Shared Prefixes*](https://arxiv.org/abs/2402.05099)。arXiv:2402.05099, 2024。
5. Deng 等，[*OneRec: Unifying Retrieve and Rank with Generative Recommender and Iterative Preference Alignment*](https://arxiv.org/abs/2502.18965)。arXiv:2502.18965, 2025。
6. Rajput 等，[*Recommender Systems with Generative Retrieval*](https://arxiv.org/abs/2305.05065)。NeurIPS 2023。
