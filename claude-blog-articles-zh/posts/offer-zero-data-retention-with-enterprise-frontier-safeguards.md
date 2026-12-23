---
title: "为符合条件的客户提供带 Enterprise Frontier Safeguards 的零数据保留"
title_en: "Offer zero data retention with Enterprise Frontier Safeguards to your eligible customers"
date: 2026-12-17
source: https://claude.com/resources/articles/offer-zero-data-retention-with-enterprise-frontier-safeguards
crawled: 2026-12-23
translated: 2026-12-23
---

# 为符合条件的客户提供带 Enterprise Frontier Safeguards 的零数据保留

> 原文：[Offer zero data retention with Enterprise Frontier Safeguards to your eligible customers](https://claude.com/resources/articles/offer-zero-data-retention-with-enterprise-frontier-safeguards) · Claude 博客

在 Claude 之上构建产品的公司，现在可以为符合条件的客户提供带 [Enterprise Frontier Safeguards（EFS）](https://claude.com/resources/articles/zero-data-retention-with-enterprise-frontier-safeguards)的零数据保留（ZDR），即日起以公测形式推出。你的客户可以在你的产品中*以 ZDR 方式*使用我们最强大的模型（如 Claude Fable 5.2），同时获得自动化安全监测，帮助发现复杂的滥用行为。

我们一直在与超过 100 家客户共同开发 EFS，其中包括四分之一的 Fortune 100 强企业。此前，EFS ZDR 只覆盖企业自身的内部 Claude 使用。Blitzy、Grok Build 和 Harvey 等客户一直在私测中把它带给*他们的*客户。现在，你可以在基于 Claude Platform 构建的产品中把它提供给你的客户——无论那是编程智能体、分析工具、面向法务团队的合同评审工具，还是面向金融团队的研究工具。

![Blitzy](https://assets.claude.com/715620b4156dace31bb24630fbdb2a759066684b.svg)

> “对我们的银行客户来说，零数据保留不是可选项。有了 Enterprise Frontier Safeguards，我们看到了一条安全的路径，可以在满足客户要求的同时，让符合条件的客户用上 Claude 最强大的模型。”

Sid Pardeshi, CTO

![Harvey](https://assets.claude.com/9447073367b83132335cb2c191c36bef275f48e6.svg)

> “客户保密与安全是法律工作的根基，我们对这份责任的重视不亚于我们所服务的团队。Enterprise Frontier Safeguards 让我们能够在零数据保留和强安全控制之下，让客户用上前沿模型。”

John LaBarre, Chief Legal Officer

![Rogo](https://assets.claude.com/66a80d1b3afbd910e5065510a5acc304645ac015.svg)

> “金融机构既需要最强大的 AI 模型，也需要确信这些能力可以被安全地部署。我们很高兴与 Anthropic 合作，通过 Enterprise Frontier Safeguards 为我们的客户带来更多前沿 AI 能力。”

Strib Walker, Head of Product

## 向客户提供 ZDR

要安全地提供传统 ZDR，我们以往依赖[分类器](https://www.anthropic.com/research/next-generation-constitutional-classifiers)对单个请求进行滥用筛查。但复杂攻击往往横跨多个查询，任何一个单独的请求孤立地看都可能无害。为了抓住这类攻击，我们增加了一层额外的防御，称为自动化安全监测。这一层会跨大量请求寻找滥用模式。通过 EFS，Anthropic 可以在不存储任何客户数据的情况下提供自动化安全监测。自动化安全监测分析的数据，完全存储在由你的客户或你的公司控制的基础设施上。

![传统 ZDR 与 EFS ZDR 的对比。两者都使用 Claude 对齐和实时分类器；只有 EFS ZDR 增加了自动化安全监测，它能发现被拆分到多个请求中的攻击并创建待评审的 Safety Case。](https://assets.claude.com/c818e81a98fa6aa6e9405557321b81b18106fe7a.png)

自动化安全监测可以帮助企业发现可能导致严重危害的蓄意滥用（比如进攻性网络行动）。它也可以帮助发现超出用户意图采取行动的智能体。

通过 EFS，由你的客户或你的公司来提供输入和输出的存储，数据一旦交付到那里，Anthropic 和你的云提供商都不会保留副本。这带来以下保证：

- **零数据保留。**Anthropic 和你的云提供商都不保留你客户的数据。存储所有者（你的客户或你的公司）配置访问策略和审计日志，并用自己的密钥加密安全数据。
- **Anthropic 和你的云提供商不做人工审查。**只有自动化安全监测和存储所有者可以访问存储的输入和输出。
- **我们绝不用你的数据训练模型。**输入和输出只用于自动化安全监测，绝不用于模型或分类器训练。

要提供 EFS ZDR，你的公司和你的客户都需要符合条件。资格细节见[文档](https://platform.claude.com/docs/en/manage-claude/user-profiles/check-eligibility)。

如果你或你的客户暂不符合条件，可以[登记意向](https://claude.com/form/enterprise-frontier-safeguards)或联系你的客户团队。在此期间，这些客户可以在你的产品中按默认[数据保留政策](https://support.claude.com/en/articles/15425996-data-retention-practices-for-covered-models)使用 Claude 最强大的模型。

## 工作原理

通过 EFS ZDR，你可以控制由谁管理存储，并为每个客户分配一个 User Profile。随后，自动化安全监测会寻找滥用行为，并把潜在风险标记为 Safety Case，交由存储所有者评审。

### 选择由谁管理存储和评审

由谁管理存储、响应 Safety Case，有两种选择：

- **由你的客户管理。**你的客户把安全数据存储在自己的云账号中，由其团队评审案例。这种做法设置更多，但给客户更大的控制权。你的团队只能看到 Safety Case，其中不包含你客户的输入和输出。选择这种方式时，你的客户拥有 EFS ZDR。
- **由你管理。**你的团队替客户存储安全数据并评审案例，这意味着每个客户的设置工作量更少。你的团队可以访问被标记的输入和输出。选择这种方式时，你的公司拥有 EFS ZDR。

无论哪种方式，存储所有者都可以在自己的账号中使用 Amazon S3 或 Google Cloud Storage，存储、读取、写入、密钥操作以及任何网络传输，都由其云提供商照常计费。

![基于 Claude 构建的产品的 EFS ZDR 架构。自动化安全系统把安全数据写入你的客户或你自己的云账号中的存储，并读取这些数据进行监测。存储所有者评审 Safety Case。Anthropic 收到的是安全往来信息和监测元数据，绝不是输入、输出或其摘录。](https://assets.claude.com/f73b52d015e6602e04eaf6bf2eb4093c0f68db2a.png)

### 为每个客户分配 User Profile

[User Profile](https://platform.claude.com/docs/en/manage-claude/user-profiles) 是每个客户的一个 ID，你在代表他们发出的每个请求中随附它，我们就能把不同客户的流量区分开。它不需要包含客户的名字，你也不必告诉我们。你标记哪些客户符合条件，然后把它们的请求路由到一个 EFS 工作区。如果我们需要根据使用政策对滥用行为采取措施，User Profile 让我们可以只限制单个客户，而不是你的整个组织。你自己公司内部使用 Claude 不需要 User Profile。

### 评审 Safety Case

当自动化安全监测发现风险时，它会创建一个 Safety Case，由你的客户或你的团队来评审（取决于你的实现方式）。自管存储的客户可以从自己的云存储中访问案例。你可以通过 API（在支持的地方）读取，或者在你管理存储的情况下从你的云存储读取。Safety Case 也可以与安全信息和事件管理系统集成。只有管理存储的团队能访问被标记的输入和输出。Anthropic 和云提供商的任何人都看不到输入和输出。

## 开始使用

你可以在原生 Claude Platform、Claude Platform on AWS、Amazon Bedrock 和 Claude on Google Cloud 上，以公测形式向符合条件的客户提供 EFS ZDR。Microsoft Foundry 的支持即将推出。

符合条件提供 EFS ZDR 的公司将收到附带上手说明的通知。阅读[开发者文档](https://platform.claude.com/docs/en/manage-claude/enterprise-frontier-safeguards/platforms)了解如何设置 EFS，阅读[安全白皮书](https://trust.anthropic.com/resources?s=a7lwkeieqk3ggz29k954j&name=enterprise-frontier-safeguards:-technical-overview)了解架构的工作方式。你也可以通过 Accenture、KPMG 和 PwC 等[咨询合作伙伴](https://partnerhub.claude.com/directory/)部署 EFS。
