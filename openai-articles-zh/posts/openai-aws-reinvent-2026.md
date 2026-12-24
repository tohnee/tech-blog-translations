---
title: "OpenAI 与 AWS 在 re:Invent 大会上扩展合作"
title_en: "OpenAI and AWS expand partnership at re:Invent"
date: 2026-12-01
source: https://openai.com/index/openai-aws-reinvent-2026/
crawled: 2026-12-22
translated: 2026-12-24
---

# OpenAI 与 AWS 在 re:Invent 大会上扩展合作

> 原文：[OpenAI and AWS expand partnership at re:Invent](https://openai.com/index/openai-aws-reinvent-2026/) · OpenAI 博客

今天，我们正在扩展与 AWS 的合作，通过 Amazon Bedrock 上的 Cyber 模型、面向符合条件的客户的抵扣额度以及联合工程支持，帮助企业强化网络防御、把 AI 投入生产。在 Bedrock 上线的不到 6 个月里，OpenAI 模型的增长速度超过了其他任何提供商。

上个月，我们让企业能够更便捷地[通过 AWS Marketplace 购买 ChatGPT Enterprise](https://openai.com/index/chatgpt-enterprise-aws-marketplace/)。这是我们与 AWS 更广泛合作的一部分：帮助客户在他们已经信任的环境中使用 OpenAI。开发者可以用 Astra 和我们的其他前沿模型进行构建，并在 Amazon Bedrock 上使用 Codex。Amazon Bedrock Managed Agents for OpenAI 已开放公开预览，帮助团队构建能在较长任务中保持上下文的智能体。AWS 的工程团队正在使用 Codex 构建内部工具，让代码变更在评审流程中持续推进。

符合条件的 AWS 客户现在可以通过 Daybreak Red 使用 [GPT-6 Cyber](https://openai.com/index/introducing-gpt-6-cyber/)，通过 Daybreak Blue 使用 GPT-6 Sol 和 GPT-6 Luna，在自己的应用中查找可被利用的缺陷并检验自身防御。GPT-6.2 Cyber 也即将登陆 Bedrock，它在网络安全任务上性能更强，token 使用效率也更高。

例如，JPMorgan Chase 正在 Amazon Bedrock 上将 OpenAI Cyber 模型用于红队测试和渗透测试。这家银行的安全团队希望加快从发现潜在弱点到评估应对方案的进程。至于要做哪些变更，则由团队自行决定。

为了[帮助团队上手 Daybreak](https://openai.com/business/partners/aws/#daybreak-credit-interest)，我们将向民生服务行业中符合条件的 AWS 客户提供总额最高 2,500 万美元、由 OpenAI 出资的 AWS 抵扣额度。每位符合条件的客户可获得 50,000 美元额度，用于 Amazon Bedrock 上符合条件的 Daybreak 模型。额度于 2027 年 3 月 31 日到期。

面向代码漏洞的 AWS Continuum 现已在 Daybreak 中正式可用。团队可以用它来排列漏洞的修复优先级，并在发布前测试修复方案。一个面向公众、能访问客户记录的服务中的缺陷，可能值得立即修复；而同样的缺陷在隔离的测试环境中可能根本无法触达。AWS Continuum 利用来自客户 AWS 环境的证据（包括网络路径和访问权限），在排列优先级之前先验证哪些漏洞真正可被利用。这能帮助安全团队判断，何时一个风险才值得打断计划中的工程工作。

拥有 AWS Continuum 访问权限的开发者，可以通过 Daybreak 把一项发现及其背后的证据带入 Codex。当 Continuum 提出一个补丁时，开发者可以把它适配到受影响的代码上，并测试它是否既堵住了漏洞、又保留了客户所依赖的行为。在决定是否合并之前，开发者既能看到这个修复为什么重要，也能看到测试结果。

—— Evan McHenry，Robinhood Markets, Inc. 首席信息安全官

—— Jacob Brackett，Notion 平台安全负责人

企业客户希望我们与 AWS 携手，把他们的 AI 项目推向生产。为此，我们正在推出一项联合工程计划。AWS 与 OpenAI 是第一对在客户自有环境中共同配备人员并交付前线部署工程（forward deployed engineering）的云提供商与 AI 实验室，帮助企业把 AI 投入生产并创造可衡量的业务成果。来自 AWS、OpenAI 和 OpenAI Deployment Company 的前线部署工程师（FDE）将与客户并肩工作，在客户自己的 AWS 环境中，依托他们的数据、系统和管控，解决高价值业务问题。

我们还在通过 Amazon Bedrock，借助 AWS AI Factories 把 OpenAI 模型以本地部署方式带入客户自己的数据中心。AWS 负责部署并运营专用基础设施，推理（包括提示词和响应）都在客户的安全边界内处理。这让那些对安全、监管或数据主权有严格要求的政府和企业，能够通过他们在 AWS 区域中使用的同一套 Bedrock API，在自己的数据中心里用上前沿 AI。

在此[了解更多并开始使用](https://openai.com/business/partners/aws/)。
