---
title: "Enterprise Frontier Safeguards 的零数据保留现已进入 beta"
title_en: "Zero data retention with Enterprise Frontier Safeguards is now in beta"
date: 2026-11-23
source: https://claude.com/resources/articles/zero-data-retention-with-enterprise-frontier-safeguards
crawled: 2026-12-23
translated: 2026-12-23
---

# Enterprise Frontier Safeguards 的零数据保留现已进入 beta

> 原文：[Zero data retention with Enterprise Frontier Safeguards is now in beta](https://claude.com/resources/articles/zero-data-retention-with-enterprise-frontier-safeguards) · Claude 博客

过去几个月，我们一直在为企业客户开发 Enterprise Frontier Safeguards（EFS）。EFS 提供对复杂滥用的最先进检测，同时与零数据保留（ZDR）兼容：Anthropic 和任何云提供商都不保留企业数据。

自[九月宣布 EFS](https://www.anthropic.com/news/enterprise-frontier-safeguards)以来，我们持续与 100 多家客户共同开发——其中包括四分之一的 Fortune 100 强，以及许多身处数据可见性严格监管行业（如医疗健康、金融服务和法律）的公司。Bridgewater、Salesforce 和 Stripe 等领先企业一直在私测中评估 EFS。

![Comcast](https://assets.claude.com/f0caec900385c80cdaddb5e06e70d0c207863316.svg)

> “作为一家运营关键基础设施的公司，安全对我们而言与模型能力同等重要。我们需要一个既能提供强有力防护、又允许我们把数据保存在自己账号中的解决方案。Enterprise Frontier Safeguards 恰恰做到了这一点。”

Noopur Davis, EVP, Chief Information Security and Product Privacy Officer

![Stripe](https://assets.claude.com/0e2493b60dbe1a71a144ca649e19b6bade399bf7.svg)

> “在 Stripe，保护客户数据是我们运营方式的根基。Anthropic 的 Enterprise Frontier Safeguards 将使我们能够在获得针对滥用的额外防护下使用前沿模型。它还能让我们把会话日志保留在 Stripe 自己的 AWS 环境中，访问和审查都由 Stripe 的安全控制来治理。”

Matthew Kemelhar, Head of Security

![Cisco](https://assets.claude.com/49dd4517ec32bf73cf3b4c159439f4ea5a4692f3.svg)

> “有了 EFS，客户可以把敏感数据保存在自己的环境中，用自己的加密密钥保护，同时仍保留前沿能力所需的专门安全机制。这种平衡——让企业掌控自己的数据，同时不放弃前沿模型的安全性——对 Cisco 这样对安全敏感的组织更广泛地采用先进 AI 至关重要。”

Omar Santos, Distinguished Engineer

![Wells Fargo](https://assets.claude.com/18e8dec2ece0d685715d94078c742b0a4c2eaa20.svg)

> “Enterprise Frontier Safeguards 给了我们所要求的一切：我们的日志留在 Wells 管理的环境中，用 Wells 管理的密钥加密。我们保有数据的监护权，而由 Anthropic 运行检测。正是这种分工，让我们的团队能够安全地把前沿模型投入工作，并履行我们对客户、员工和监管机构的义务。我们参与了这些防护机制的塑造，因为我们的行业需要它们。”

Munish Kumar Sharma, Chief Information Security Officer

![KPMG](https://assets.claude.com/b2a943197cdf8a11b2ac7b63ecee2763fe5cc652.svg)

> “在涉及受监管或高度敏感数据的地方，拥有带零数据保留的 Enterprise Frontier Safeguards，将让我们能够在那些高度受监管、高敏感性的客户服务中放心地加速 AI 部署。”

Todd Lohr, US Vice Chair and Head of Client Technology & Innovation

现在，我们将以公测形式开放 EFS。在这篇文章中，我们会更详细地解释 EFS 如何工作、它如何与 ZDR 保持兼容，以及企业如何加入 beta 计划。

## EFS 如何在 ZDR 下提供自动化安全监测

依赖传统 ZDR 的客户由 Claude 的[分类器](https://www.anthropic.com/research/next-generation-constitutional-classifiers)保护：这是我们实时的[防护机制](https://www.anthropic.com/news/building-safeguards-for-claude)，对单个请求进行筛查，评估它们是否可能造成危害。但复杂的攻击通常横跨多个查询——任何单个请求孤立地看都可能无害。

例如，我们九月的[威胁情报报告](https://www.anthropic.com/threat-intelligence-report-september-2026#cyber-operations-sep-26)描述了一场针对约五十家组织的行动：一个 AI 智能体把一次攻击的工作拆分给许多并行运行的其他智能体。它把已收获的凭据在会话之间保存下来，让攻击者可以轻松恢复行动。如果一次只看一个请求，这次攻击看起来就像一个个独立的、更无害的任务。

为了抓住这类攻击，我们使用了第二层防御，称为自动化安全监测。这一层会跨大量请求寻找滥用模式。通过 EFS，Anthropic 可以在不存储任何客户数据的情况下提供自动化安全监测。我们的自动化安全监测系统分析的，是完全存储在由客户控制的基础设施上的数据。

![传统 ZDR 与 EFS ZDR 的对比。两者都使用 Claude 对齐和实时分类器；只有 EFS ZDR 增加了自动化安全监测，它能发现被拆分到多个请求中的攻击并创建待你评审的案例。](https://assets.claude.com/407895af12324a5800318809efd87eda92ff500d.webp)

当自动化安全监测发现风险时，它会创建一个 Safety Case 供你评审。这些案例可以从你的云存储或通过 API 读取，并且可以与安全信息和事件管理系统集成。它们不包含输入和输出。

![一个示例 Safety Case 的两个视图。你的团队和 Anthropic 都能看到案例 ID、危害类别、状态和被标记的会话记录 ID；只有你的团队能读取输入和输出。示意性示例，所有细节均为虚构。](https://assets.claude.com/debb29b66026bd3e0a55de89f8884d8ffe903570.webp)

一旦配置完成，自动化安全监测可以帮助你的团队发现可能导致严重危害的蓄意滥用（比如进攻性网络行动）。它也可以帮助发现超出用户意图采取行动的智能体，例如——在极端情况下——利用软件漏洞访问内部数据库或外部系统。

## 零数据保留与 EFS

通过 EFS，你自带存储来保存输入和输出。数据一旦交付到由你控制的存储，Anthropic 和你的云提供商都不会保留副本。这为你提供以下保证：

- **零数据保留**。Anthropic 和你的云提供商都不保留你的数据。你自带存储、存储自己的数据。输入和输出写入你自己的存储后会被及时删除。你配置自己的访问策略和审计日志，并用自己的密钥加密安全数据。
- **无运营方人工审查。**Anthropic 和你的云提供商的人员都不访问你的输入和输出。只有自动化安全监测可以访问这些数据。
- **我们绝不用你的数据训练模型。**输入和输出只用于自动化安全监测，绝不用于模型或分类器训练。

![EFS 架构。自动化安全系统把安全数据写入你云账号中的存储，并读取这些数据进行监测。Anthropic 收到的是安全往来信息和监测元数据，绝不是输入、输出或其摘录。](https://assets.claude.com/e1deaac362da2eb9fac5d8dc38feebc89b80ec00.webp)

你可以通过 Claude Platform、Claude Platform on AWS、Amazon Bedrock 或 Claude on Google Cloud 使用 EFS。当你通过 Amazon Bedrock 或 Claude on Google Cloud（Google 托管）使用 EFS 时，它由你的云提供商运营，端到端的数据流都留在该云的边界之内。

你可以在自己的账号中使用 Amazon S3 或 Google Cloud Storage 作为存储，取决于你在哪里使用 Claude。你的云提供商会照常为该存储计费，包括读取、写入和密钥操作（以及任何适用的网络传输）。

## 开始使用

EFS 已在 Claude Platform、Claude Platform on AWS、Amazon Bedrock 和 Claude on Google Cloud 上提供。Microsoft Foundry 中的 EFS 支持即将推出。

符合条件的客户将收到附带上手说明的通知。阅读我们的[开发者文档](https://platform.claude.com/docs/en/manage-claude/enterprise-frontier-safeguards/overview)了解如何设置，阅读我们的[安全白皮书](https://trust.anthropic.com/resources?s=a7lwkeieqk3ggz29k954j&name=enterprise-frontier-safeguards:-technical-overview)了解架构的工作方式，或通过 Accenture、Deloitte、KPMG 和 PwC 等[咨询合作伙伴](https://partnerhub.claude.com/directory/)部署。
