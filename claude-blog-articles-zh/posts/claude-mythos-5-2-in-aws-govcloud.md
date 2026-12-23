---
title: "经验证的美国公共部门网络防御者，现可在 AWS GovCloud 中用 Claude Mythos 查找并修复隐藏漏洞"
title_en: "Verified U.S. public sector cyber defenders can now find and fix hidden vulnerabilities with Claude Mythos in AWS GovCloud"
date: 2026-11-30
source: https://claude.com/resources/articles/claude-mythos-5-2-in-aws-govcloud
crawled: 2026-12-22
translated: 2026-12-23
---

# 经验证的美国公共部门网络防御者，现可在 AWS GovCloud 中用 Claude Mythos 查找并修复隐藏漏洞

> 原文：[Verified U.S. public sector cyber defenders can now find and fix hidden vulnerabilities with Claude Mythos in AWS GovCloud](https://claude.com/resources/articles/claude-mythos-5-2-in-aws-govcloud) · Claude 博客

经验证的美国公共部门安全团队，现在可以通过 Amazon Bedrock 在 AWS GovCloud (US) 中使用 Claude Mythos 5.2、Opus 5.5 和 Sonnet 5.5 开展网络防御。

这是 Anthropic 最先进的网络安全模型 Claude Mythos 首次登陆 AWS GovCloud (US)。这里也是获批客户首次可以在受 ITAR 管辖的工作负载中使用 Mythos 的区域。

账户所有者和管理员可以通过 Anthropic 的 [Cyber Verification Program](https://www.anthropic.com/news/cyber-verification-program)（网络验证计划）申请为安全团队开通访问权限。

## 发现水面之下的隐藏漏洞

政府机构必须保护其提供的服务免遭网络攻击破坏，其中包括支撑福利发放、应急响应和公共卫生的关键服务。

如果一次只检查一个服务的代码，严重的漏洞就可能一直藏而不露，包括那些源于系统之间连接与协作方式的漏洞。几个单独看来轻微的弱点，可以被串成一条[利用链](https://www.anthropic.com/research/mythos-preview)（exploit chain），让攻击者得以访问敏感信息、夺取系统控制权，或破坏关键服务。

Claude 帮助团队了解自己哪里薄弱、应该先修什么。Mythos 5.2 比我们之前的模型能发现更多漏洞，在复现和修复漏洞方面也更强。

“政府安全团队告诉我们，他们希望用前沿 AI 进行网络防御，同时不放弃其任务所要求的管控。随着 Claude Mythos 5.2 登陆 AWS GovCloud (US)，经过验证的防御者可以在专为 ITAR 工作负载构建、由美国公民运营的基础设施上，更快地发现并修复漏洞。”AWS 全球政府解决方案架构总监 Alex Martinez 表示。

## 网络防御者用 Mythos 模型发现了什么

我们此前有限访问计划中的一部分组织报告称，他们在 2026 年 4 月至 7 月间发现了[至少 129,000 个经验证的软件漏洞](https://www.anthropic.com/news/cyber-verification-program)。

Booz Allen 参与了该计划。使用 Claude Mythos Preview，一名分析师在十二天内审查了[横跨 138 个代码库的八个生产系统](https://claude.com/resources/articles/how-comcast-booz-allen-use-claude-mythos-to-secure-their-codebases)。Booz Allen 表示，如此规模的审查若换作更大的团队，也需要数月时间。

“为确保美国相对对手的优势，政府必须能够使用网络安全模型，主动加固以应对快速演变的威胁。”Booz Allen 国家网络安全业务总裁 Brad Medairy 表示，“[我们的研究](https://www.boozallen.com/insights/cyber/cyber-weapon-index.html)表明，漏洞发现能力仍是美国模型相对全球其他模型的明显优势——这是一个必须保持的重要差异化因素。”

## 提升验证与修复能力

Mythos 能够发现漏洞并起草修复方案，但仍然需要熟悉系统的人来核实这些发现、判断轻重缓急，并批准每一项修复。

随着发现数量的增长，这部分工作也随之增加。验证正在成为[新的瓶颈](https://claude.com/resources/articles/how-comcast-booz-allen-use-claude-mythos-to-secure-their-codebases)。IT 负责人在加快发现速度的同时，应当规划扩充验证与修复能力。

## Cyber Verification Program 现已覆盖 AWS GovCloud (US)

为了让先进能力掌握在防御者手中，AWS GovCloud (US) 中 Mythos 5.2 的访问权限，仅向通过 [Cyber Verification Program](https://www.anthropic.com/news/cyber-verification-program)（"CVP"）及额外资格要求验证的组织开放。并非每位申请者都能获得资格。

CVP 同样覆盖 Claude Opus 5.5 和 Sonnet 5.5。这两个模型已经在 AWS GovCloud (US) 正式发布，CVP 验证会调整它们的网络安全防护措施，让防御者能开展更多安全工作。

经验证的组织可以通过 Amazon Bedrock 在 AWS GovCloud (US) 中使用 Claude Mythos 5.2。

详细了解 Anthropic 的[政府解决方案](https://claude.com/solutions/government)，或阅读 [AWS 的公告](https://aws.amazon.com/about-aws/whats-new/2026/11/bedrock-claude-mythos-5-2-govcloud/)。
