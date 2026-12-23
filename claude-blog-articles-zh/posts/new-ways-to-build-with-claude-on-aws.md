---
title: "在 AWS 上用 Claude 构建的新方式"
title_en: "New ways to build with Claude on AWS"
date: 2026-12-02
source: https://claude.com/resources/articles/new-ways-to-build-with-claude-on-aws
crawled: 2026-12-22
translated: 2026-12-23
---

# 在 AWS 上用 Claude 构建的新方式

> 原文：[New ways to build with Claude on AWS](https://claude.com/resources/articles/new-ways-to-build-with-claude-on-aws) · Claude 博客

本周在 re:Invent 大会上，我们宣布在 AWS 上使用 Claude 构建的两种新方式：Claude Managed Agents for Amazon Bedrock，以及通过 AWS AI Factories 使用 Claude。

[Claude Managed Agents for Amazon Bedrock](https://claude.com/resources/articles/claude-managed-agents-for-amazon-bedrock) 让团队构建并运行可以连续工作数小时的智能体，由 AWS 运营该服务并处理数据。

[Claude via AWS AI Factories](https://claude.com/resources/articles/run-claude-on-premises-via-AWS-AI-factories) 把 Claude 模型带进客户自己的数据中心，运行在由 AWS 部署和运营的基础设施上。

## **新功能：Claude Managed Agents for Amazon Bedrock**

要长时间运行一个智能体，通常意味着既要搭建运行它的环境，也要有保存其进度的机制。Claude Managed Agents for Amazon Bedrock（现为公开预览版）由 AWS 运营，该服务把这两件事都包了下来。团队可以在他们已在使用的 AWS 治理控制之下使用 Claude Managed Agents 进行构建，包括用 IAM 管理智能体访问权限、用 CloudTrail 记录活动日志。

Claude Managed Agents 非常适合跨越多个系统、长时间运行的复杂工作。例如，一家制造商可以构建一个智能体，在工程师评审变更的同时，把一套有几十年历史的系统迁移到现代语言。一家金融服务公司可以用智能体在审计前测试控制措施，并报告需要修复的问题。软件公司可以把智能体内置到面向自己客户的产品中，比如一个项目管理工具：智能体根据项目的任务和文件起草一份营销活动简报，然后交回评审。

## **新功能：通过 AWS AI Factories 使用 Claude**

监管和主权规则要求一些组织把最敏感的数据保存在自己的数据中心里，而 Claude 此前一直无法进入这些环境。通过 Claude via AWS AI Factories，AWS 和 Anthropic 首次把 Claude 模型带到本地。

客户将可以使用 Claude Opus、Claude Sonnet 和 Claude Haiku 模型。Claude Fable 的可用性因地区而异。在 AWS AI Factories 中，推理完全在客户自己的数据中心内运行，因此提示词和输出默认留在本地。

例如，一家银行所在国家的法规要求账户记录必须留在其自建数据中心内，它也可以用 Claude 处理关键工作，比如反欺诈或反洗钱调查——这类调查需要在数百万笔交易之间关联敏感的金融活动。

## **面向 AWS 客户的 Enterprise Frontier Safeguards**

在客户决定如何在 AWS 上使用 Claude 构建时，金融服务和医疗健康等受监管行业中的许多客户需要防止 AI 被滥用，同时又不放弃对数据存储位置和访问权限的控制。[Enterprise Frontier Safeguards](https://www.anthropic.com/news/enterprise-frontier-safeguards)（EFS）由 100 多家客户以及包括 AWS 在内的云伙伴共同开发，提供对复杂滥用的前沿检测，同时与零数据保留（ZDR）兼容。在 EFS 下，自动化安全监控分析的是直接存储在客户所控制基础设施上的数据。

EFS 现以公开 beta 面向符合条件的客户提供，也将登陆 AWS AI Factories。在 Amazon Bedrock 上，这些防护措施由 AWS 运营。客户连接自己的 Amazon S3 存储桶后，提示词和响应都留在 AWS 边界之内、存储在客户控制的存储中，检测结果则发送给客户自己的团队。Anthropic 和 AWS 都不保留客户数据。EFS 目前不覆盖 Claude Managed Agents 会话。

## **用 Claude 和 AWS 构建的其他方式**

许多公司会根据谁将与 Claude 协作来选择方案——是构建产品的开发者，还是处理日常工作的员工。他们还会考虑希望由 AWS 还是 Anthropic 来运营服务。客户可以随着需求变化组合使用这些方案。

- **Claude on Amazon Bedrock**：开发者通过 AWS 自己的服务使用 Claude 模型进行构建。该方案适合希望由 AWS 担任数据处理者、或希望推理保持在受支持地理区域内的客户，并包括 AWS GovCloud（US）中的部分模型。
- **Claude Platform on AWS**：开发者可以使用由 Anthropic 运营的完整 Claude Platform。新功能和 beta 通常与原生 Claude Platform 同日上线。
- **Claude Enterprise in AWS Marketplace**：企业可以让员工在单一席位内同时使用 Chat、Claude Cowork 和 Claude Code，并享有企业管理控制。
- **Claude Desktop on Amazon Bedrock**：员工使用 Claude 桌面应用，包括 Chat、Claude Cowork 和 Claude Code，请求通过公司自己 AWS 账户中的 Amazon Bedrock 运行。

如需开始使用，请联系你的 AWS 或 Anthropic 客户团队。
