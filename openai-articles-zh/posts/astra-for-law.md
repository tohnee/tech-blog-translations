---
title: "推出 Astra for Law"
title_en: "Introducing Astra for Law"
date: 2026-09-17
source: https://openai.com/index/astra-for-law/
crawled: 2026-12-22
translated: 2026-12-23
---

# 推出 Astra for Law

> 原文：[Introducing Astra for Law](https://openai.com/index/astra-for-law/) · OpenAI 博客

今天，我们推出 Astra for Law：一个全新的基础，供律师事务所和法律科技公司围绕自身专业能力构建 AI 产品和工作流。它将我们最新、最强大的模型 GPT‑6 Astra，与专为专业法律工作定制的设置、工具和上下文结合在一起。

包括 Harvey 和 Legora 在内的 API 客户将能够基于 Astra for Law 进行构建，把这种智能引入他们自己的产品和工作流。随着我们前沿模型的进步，我们将把这些法律能力带到我们最新的模型中。

我们还在扩展隐私与治理方面的工作，为律师事务所提供针对保密客户工作的专门控制措施。律所还可以使用我们新推出的 26 个生态系统插件来定制 Astra for Law——这些插件把 ChatGPT 连接到律所已在使用的专业工具，如 Relativity 和 Clio。

## 面向法律的前沿智能

Astra for Law 将 GPT‑6 Astra 与强大的法律搜索索引以及法律分析与写作指令相结合。三者结合，放大了 Astra 在法律实务中的能力，同时让律所和法律科技公司可以自由构建自己的应用和工作流。

### 法律检索：从事实到有据可依的答案

我们全新的法律搜索索引是 Astra for Law 可以使用的工具之一。法律检索往往从找到恰如其分的权威依据开始：定位相关段落，并理解它们与当前情形的相关性和约束力。这个索引帮助 Astra for Law 完成这些工作，并与律所所依赖的、来自 Thomson Reuters 等供应商的授权内容和专业产品形成互补。

借助法律搜索索引，Astra for Law 可以在一个超过 2.3 亿个 URL 的语料库中检索美国判例法、制定法、法规、法院规则和行政裁决，且每天都有新的来源加入。我们与 CourtListener 背后的非营利组织 Free Law Project 的合作，将其覆盖[已发布美国先例判例法 99.9% 以上](https://wiki.free.law/c/courtlistener/help/data-coverage/case-law)的判例法收藏纳入了这一研究体验。

为了衡量这一配置对法律检索的改进，我们在 [Vals AI 的 Legal Research Bench](https://vals.ai) 私有验证集的 200 道美国法律检索问题上，测试了 Astra for Law 的完整设置。该基准衡量模型能否找到相关的来源和段落，以及其研究答案能在多大程度上满足评估标准。

在两套系统均使用最高推理强度时，Astra for Law 在 54.0% 的问题上通过了评估的整体正确性检查，而仅使用网络搜索的 GPT‑6 Astra 为 38.7%——相对提升 40%。Astra for Law 给出的答案也更为全面。

在侧重判例法的问题上，以最高推理强度比较，Astra for Law 找到的参考案例比仅使用网络搜索的 GPT‑6 Astra 多 24%。在经审计的目标段落集合上，以相同推理强度比较两套系统时，它从正确的法院意见书中检索到的相关段落最多多出 54%。

其结果是一个更坚实的研究基础——无论是为交易提供建议、评估争议还是制定法律策略，律师都可以亲自查验可靠的权威依据。

Astra for Law 与 GPT‑6 Astra 在 Vals AI Legal Research Bench 验证集上不同推理强度设置下的表现。

### 提升端到端法律工作流上的表现

法律检索只是第一步。针对法律分析与写作的定制指令，引导 Astra for Law 把检索结果应用于客户的事实、展开论证或交易条款，并识别薄弱之处和不确定性。这可能意味着区分法院的判决要旨（holding）与其他论述、处理削弱论证的案例，或者解释某项合同例外如何在双方之间转移风险。

例如，当被要求识别具有相似事实模式的良好判例（good law）时，Astra for Law 既能精准定位相关先例，又能比其他前沿模型更好地匹配事实模式：

Astra for Law 将首先通过 ChatGPT 和 Codex 中的 Trusted Access 提供给入选的律师事务所，并即将登陆 API。它在模型选择器中将显示为「GPT‑6 Astra Law」，在 API 中为 gpt-6-astra-law。

—— John Savva，合伙人，**Sullivan & Cromwell**

—— Niko Grupen，Harvey 应用研究负责人

## 法律级的信任与控制

律师事务所需要保护客户机密，并控制 AI 在其实务中的使用方式。我们为符合条件的律所创建了一个专门的 Trusted Access 计划，让律师及其监督下的人员能够在专业法律工作中使用 Astra for Law。对于符合条件的律所，该服务在我们的 API 上包含零数据保留（ZDR），并且 ChatGPT Enterprise 的使用默认不纳入人工审查。

我们还在与 AI 治理领域的领军律所 **Latham & Watkins** 合作，针对信息权限、隔离墙（ethical walls）、客户指示和律所监督进行设计。

—— Michael Rubin，**Latham** AI 战略委员会主席

## 围绕律所的专业能力定制 ChatGPT

有了前沿智能和合适的控制措施，律所可以把自己的先例、方法和判断，转化为按自身标准构建的 AI 工具和工作流。

我们的现场部署工程师一直与入选律所合作，通过定制界面和专有数据集成来改造 ChatGPT Enterprise，为每家律所的工作流打造工具：

- **Sullivan & Cromwell** 构建了一个协议分析器，把律所的谈判策略手册和精选先例纳入新交易的审查。它帮助律师发现条款放在一起阅读时才会浮现的风险，再把这些发现转化为建议的修订标记和客户意见草稿，供律师质疑和打磨。
- **Ropes & Gray** 围绕其律师梳理资料室、判断哪些内容对交易至关重要的工作方式，构建了一套交易尽调系统。它帮助律师把发现追溯回原始出处，并精确定位可能影响收购的问题，例如关键客户合同是否需要通知或同意。
- **Cooley** 构建了 GO Public，把其资本市场专长注入公司上市筹备的全程——从起草 IPO 申报文件，到识别值得管理层关注的风险。当交易发生变化时，它会把变化贯穿到整个申报文件中，让律师可以一并审阅其影响。

—— Dave Peinsipp，合伙人、**Cooley** 全球资本市场业务联席主席

—— Robert Giuffra Jr. 与 Scott Miller，联席主席，**Sullivan & Cromwell**

**Ropes & Gray**

Skadden

- Cooley
- Sullivan & Cromwell
- Ropes & Gray
- Skadden

律所可以依托自己的团队和合作伙伴产品进行构建，并为相应工作明确许可的来源和评审流程。

## 前沿智能，连接法律领域最可信赖的工具

我们很自豪能与推动法律 AI 进步的专业公司合作。今天，我们发布 [26 个合作伙伴构建的插件](https://openai.com/business/plugins/?tab=plugins-legal)，帮助律所更深入地使用他们已有的工具和知识。这些插件覆盖法律的实务与经营两个层面。借助 iManage，律师可以在 ChatGPT 中起草谈判简报并保存到案件档案；Intapp 可以浮现可能需要补录工时的活动供审阅；DeepJudge 可以把过往交易纳入比较。Thomson Reuters 正在把 HighQ 案件上下文引入 ChatGPT，并预览即将推出的 CoCounsel Legal 连接器。

—— Joel Hron，首席技术官，Thomson Reuters

本次发布还包括来自 LegalQuants、LECG 和 Skills.law 的律师与法律工程师构建的 9 个社区插件，附带 47 个自定义技能，从业者可以对它们进行改造、扩展，或从中获得灵感，以便在 ChatGPT 中完成工作。社区插件让最贴近工作一线的人得以持续为这些技能设立标准。我们还在今天正式发布 ChatGPT for Word，律师可以在他们本就依赖的起草工具中校对文本、获取修改建议并标记格式问题。

我们的方式是开放且可组合的：律所可以使用专业产品，带上自己的工具和知识，并把社区构建的技能改造得适合自己的实务。合作伙伴可以继续开发自己的应用和工作流，而由律所来决定这些能力如何组合。基于 OpenAI 构建应当意味着从生态中获得更多，而不是取代生态。

## 与我们一起构建

OpenAI 正在法律领域做长期投入。我们将以严格的评估以及律师和法律科技合作伙伴的反馈为指引，持续共同推进 Astra for Law 的模型、设置、工具和指令。我们也会持续改进 ChatGPT，让律所能够围绕自身专长进行构建，并连接他们所使用的工具。

我们与 **Wachtell, Lipton, Rosen & Katz** 的合作，将这家律所的诉讼与公司业务专长同我们的前沿研究和工程结合起来，探索 AI 如何为提供精深法律判断所需的工作提供支撑。

**Wachtell, Lipton, Rosen & Katz**

最有雄心的应用将来自执业律师以及与他们并肩构建的公司。我们致力于与这个生态合作，让律所能够把自己的专长、标准和判断带入 AI——并以只有他们能做到的方式服务客户。

如需探索 Astra for Law 的早期访问、将其集成到你的产品中，或围绕律所专长开发工具，请联系 OpenAI。
