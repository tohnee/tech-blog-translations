---
title: "全新 ChatGPT for Financial Services 借助 GPT‑6.3 Astra 变得更智能"
title_en: "The new ChatGPT for Financial Services gets smarter with GPT‑6.3 Astra"
date: 2026-12-22
source: https://openai.com/index/chatgpt-financial-services-updates/
crawled: 2026-12-23
translated: 2026-12-23
---

# 全新 ChatGPT for Financial Services 借助 GPT‑6.3 Astra 变得更智能

> 原文：[The new ChatGPT for Financial Services gets smarter with GPT‑6.3 Astra](https://openai.com/index/chatgpt-financial-services-updates/) · OpenAI 博客

本月早些时候，我们发布了 [GPT‑6.3 Astra](https://openai.com/index/introducing-gpt-6-3-astra/)，它在金融推理与判断上带来显著提升。在模型开发过程中，我们还训练它更有效地使用金融搜索工具，帮助它在复杂的金融文档中查找并综合信息。

今天，我们在这些进展的基础上推出 ChatGPT for Financial Services 的更新。公司筛选器（Company Screeners）和更精准的金融搜索帮助投资者找到符合其投资标准的公司，并理解驱动其表现的因素。我们还在新增来自 LSEG 的共识预期，以及来自 Grata Intelligence 的私营公司数据。

通过与 [BBVA](https://openai.com/index/bbva/)、Evercore、[Millennium](https://openai.com/index/millennium-expands-openai-access/)、Cantor Fitzgerald 和 a16z 等领先金融机构与投资公司的合作，我们深知，让 AI 创造价值的最大挑战之一，是把前沿智能应用于金融工作的细微之处。为弥合这一差距，我们与金融专家紧密合作，把他们的洞见融入模型训练、表现评测，以及金融专业人士日常工具的构建之中。

—— Sandeep Saini，Evercore 首席信息官

## GPT‑6.3 Astra 带来更强的金融推理能力

财务分析常常需要看透公司报告数字之外的东西。例如，一家公司可能报告了两位数的营收增长，但其中大部分增长来自近期的一笔收购。理解增长中有多少来自主营业务，会实质性地改变分析师对这家公司的评估。GPT‑6.3 Astra 为这类问题带来了更强的推理与判断能力，帮助分析师把金融文档中的信息联系起来，更好地理解驱动公司表现的因素。

我们在 56 项内部投行任务上评测了 GPT‑6.3 Astra。每个模型都拿到了完成任务所需的全部信息，以便我们聚焦于它推演财务问题、行使判断的能力。GPT‑6.3 Astra 平均得分 50.9%，相比之下 Claude Fable 5.2 为 46.8%，且每项任务成本约低 70%。

## 内部投行评测

—— Elena Alfaro，BBVA 全球 AI 采纳负责人

## 改进的金融搜索

金融研究常常需要在数百页的监管文件、财报电话会议记录和投资者演示材料中查找并串联信息。一条脚注就可能实质性地改变分析师对公司财务状况的理解。例如，公司年报可能显示次年有 8 亿美元债务到期，而后续季报中的一条脚注可能披露其中 5 亿美元已完成再融资、到期时间推迟了五年。找到这条披露，能让分析师对公司近期再融资需求有更准确的把握。

**我们基于驱动 ChatGPT 网页搜索的同一套基础设施，构建了全新的金融搜索索引。**在 ChatGPT for Financial Services 中，我们的模型现在会在用户检索之前花更多时间处理和摘要金融文档，让 ChatGPT 更容易找到相关信息，包括深藏在冗长文件和脚注中的细节。

**我们还训练了 GPT‑6.3 Astra 更有效地检索我们的金融索引。**通过取材自真实金融交易的任务，模型学会了在金融文档之间查找并核对信息，从而推演复杂的财务问题。

为衡量新搜索索引的影响，我们在 FrontierFinance 和 Vals AI 的 Finance Agent v2.1 两个外部基准上，分别用旧索引和新索引评测了 GPT‑6.3 Astra。在两项基准上，GPT‑6.3 Astra 使用新索引时，在我们测试的全部五个推理力度（reasoning effort）级别上得分都更高。

## ChatGPT for Financial Services 的新功能

在推理和搜索改进之外，我们还在推出新的工具和金融数据集，帮助团队研究公司、评估投资机会，并为客户会谈做准备。

## 找到符合你投资标准的公司

借助公司筛选器，投资者可以快速列出符合其投资标准的公司候选名单。一位对冲基金分析师可以筛出年营收增长超过 10% 且经营利润率为正的上市软件公司，然后询问 ChatGPT 是什么在驱动这一增长，并获得指向底层财务披露的引用。

## 在收件箱中为客户会谈做准备

Email with ChatGPT 让投行银行家把放贷机构的原始和修订版条款清单（term sheet）转发给 ChatGPT，并在收件箱中收到并排对比。ChatGPT 可以高亮利率、费用和借款额度的变化，帮助银行家找出值得与客户讨论的条款。

## 在 ChatGPT 和 Office 之间延续你的分析

我们正在更新 Excel、Word 和 PowerPoint 插件，使其共享 ChatGPT 历史记录、技能、插件、账户记忆和智能推荐提示词。分析师可以在 ChatGPT 中研究一家公司，然后转到 Excel 中继续这段对话，测试更慢的营收增长将如何影响其估值，或在 PowerPoint 中用自家公司的模板准备客户演示。

## 读透财报电话会议记录

借助 Earnings Calls & Live Events，股票研究员可以从财报记录中的一句话直接跳到录音中对应的时刻。在修改营收预测之前，他们可以回放管理层关于某笔延迟订单的评论，核实公司是确认了新的发货日期，还是只给出了一个估计值。

## 探索新的金融数据

在 Daloopa、PitchBook Data Essential Feed、LSEG News、Quartr、Crunchbase、Nasdaq、FMP 和 Fiscal.ai 等既有数据之外，我们为 ChatGPT for Financial Services 新增两个数据集，扩展其内置金融数据。

- **LSEG I/B/E/S** 提供共识预期，让分析师可以把公司报告的财务结果与市场预期进行比较，并探究差异的成因。
- **Grata Intelligence** 提供私营公司画像、股权信息和营收估计，帮助企业发展团队识别并比较潜在的收购标的。

## 接入你现有的金融数据和工具

ChatGPT 的插件目录收录了超过 10,000 个插件。在 ChatGPT for Financial Services 内置金融数据之外，我们正与 S&P Global、MSCI、Moody's 等合作，让团队用自己的 ChatGPT 登录凭证访问其公司既有订阅所涵盖的数据。

- **扩展后的 Datasite 集成**让经授权的交易团队通过其与 Datasite 的 MCP 连接，直接在 ChatGPT 中打开并分析尽调文档；该连接会校验访问权限，并确保内容安全地留在 Datasite 内。

![金融服务合作伙伴包括 Crunchbase、Fiscal.ai、Daloopa、FMP、Grata Intelligence、Datasite、Dow Jones Factiva、FactSet、LSEG、Moody's、MSCI、Quartr、S&P Global、Nasdaq 和 PitchBook。](https://images.ctfassets.net/kftzwdyauwt9/2BgqRHDp0PdzadQ5Ekl7yY/f19524e2f594a435e8b60bdfb9868e51/FinServ_PartnerLogos_12.14.png?w=3840&q=90&fm=webp)

## 企业安全与管控

管理员可以控制员工能访问哪些应用和数据源，按角色限定团队可执行的操作，并发布经批准的 Excel 和 PowerPoint 模板。公司还可以使用相互独立的工作区，在团队之间维持信息隔离。

符合条件的公司可以选择 [ChatGPT 将其内容存储在何处](https://help.openai.com/en/articles/9903489-data-residency-and-inference-residency-for-chatgpt)，在受支持的地区还可以选择模型推理（inference）运行的位置。对于 ChatGPT 桌面应用中的本地工作流，公司可以配置 ChatGPT Work，使用既有的 AWS 权限把受支持模型的请求直接发送到 [Amazon Bedrock](https://learn.chatgpt.com/docs/amazon-bedrock)。构建自有金融应用的公司，也可以通过 [Azure 上的 Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry/models/openai) 和 [Google Cloud](https://developers.openai.com/api/docs/guides/google-cloud) 访问 OpenAI 模型，沿用既有的基础设施和访问控制。

我们对公司业务数据进行传输中和静态加密，默认不使用这些数据训练我们的模型。管理员可以设置数据保留策略，合规团队可以把受支持的工作区日志导出到既有的审计系统。

## 开始使用

ChatGPT for Financial Services 现已面向银行、资产管理公司和投资公司等金融机构开放。现有的 ChatGPT Enterprise 客户可以通过客户团队申请访问。新客户可以[联系销售团队](https://openai.com/business/contact-sales-financial-services/)开始使用。

贵公司获得访问权限后，你可以[设置工作区](https://help.openai.com/en/articles/20001613-setting-up-and-using-chatgpt-for-financial-services?utm_source=chatgpt.com)、管理金融数据和已连接工具的访问权限，并配置公司模板和风格指南，帮助团队以贵公司的格式和口吻产出工作成果。
