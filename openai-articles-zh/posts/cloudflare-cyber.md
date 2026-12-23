---
title: "Cloudflare 借助 OpenAI 把漏洞发现与防御连接起来"
title_en: "Cloudflare links vulnerability discovery to defense with OpenAI"
date: 2026-10-21
source: https://openai.com/index/cloudflare-cyber/
crawled: 2026-12-22
translated: 2026-12-23
---

# Cloudflare 借助 OpenAI 把漏洞发现与防御连接起来

> 原文：[Cloudflare links vulnerability discovery to defense with OpenAI](https://openai.com/index/cloudflare-cyber/) · OpenAI 博客

Cloudflare 运营着全球最大的网络之一，代理着大约 20% 的网络流量。各组织依赖这张网络来保障其应用和服务的安全性、速度与可靠性。

在 [Vulnerability Discovery and Remediation](https://www.cloudflare.net/news/news-details/2026/Cloudflare-Partners-with-OpenAI-Daybreak-Models-to-Redefine-Vulnerability-Management-with-AI-Powered-Edge-Defense/default.aspx)（漏洞发现与修复）这项通过 Cloudflare Managed Defense 提供的早期访问服务中，Cloudflare 把通过 Daybreak 访问的 OpenAI 模型与自身的全球网络及威胁上下文相结合。模型负责调查代码、评估潜在漏洞；Cloudflare 再叠加实时流量数据、安全信号和验证，对发现进行优先级排序，并为客户准备可供评审的缓解措施和补丁建议。

Codex 则把 OpenAI 的作用延伸到 Cloudflare 的整个工程组织，开发者用它来提高产出并改善代码质量。

> 「Daybreak 和 Codex 提供的自动化之美在于，你可以把苦力活分配给机器，让人类把判断力用在最重要的工程和安全决策上。」

## 用 Daybreak 规模化安全分析

安全团队面对的是源源不断的漏洞信息和告警。人工筛选这些数据费时费力，让团队调查和处置关键问题的产能所剩无几。「传统安全团队手里有大量有用的数据，他们只是没有足够的人手和时间去处理，」Anderson 说。

Cloudflare 的做法是把源代码中的漏洞与生产环境的实际状况关联起来：受影响的路由是否处于活跃状态？是否正在接收可疑流量？现有安全控制是否已经在保护它？这些信号为安全团队决定先调查什么提供了更多上下文。

通过 [Vulnerability Discovery and Remediation](https://blog.cloudflare.com/vulnerability-discovery-remediation/)，Cloudflare 使用经 Daybreak 访问的 OpenAI 模型调查客户授权的代码，识别潜在漏洞，并核查支持每项发现的证据。该服务会准备建议的代码补丁，并在适当的情况下定制 Web 应用防火墙（WAF）规则，以便在开发者评审修复方案期间降低暴露面。Cloudflare 会对这些建议运行自动化检查，并由团队评审后才与客户共享。

对 Cloudflare 客户而言，好处在于从识别漏洞到保护受影响应用之间有了一条清晰的路径。该服务为客户提供确定漏洞优先级的依据、降低暴露面的边缘防护建议和可供评审的代码修复，而实施哪些变更的控制权始终在客户手中。

## 用 Codex 在 3 天内重建一个产品

保护应用同样依赖于团队编写和维护的代码。Anderson 把 Cloudflare 对 Codex 的使用与更高的开发者生产力、更好的代码质量以及开发过程中引入的更少缺陷联系在一起。

> 「在 Cloudflare，公司三分之一的人是软件开发者，为我们的平台构建服务和功能，他们当中 100% 都在使用 Codex 来提升产出并交付更好的代码。」

Anderson 讲述了团队最近完成的一项此前被搁置的重建工作。「我们一直拖着不做，因为没有足够的人力，」他说。有了 Codex 对开发者生产力的放大，问题就从「我们做得动吗？」变成了「为什么不呢？」

Anderson 估计，按传统方式这项工作需要数月的排期和「可能多 10 倍的开发者」。而借助 Codex，Cloudflare 一个四人开发者团队就接下了这次构建。「我们三天就建完了，随后上线并测试，花在 token 上的钱是 1,100 美元，」他说。

## 围绕 AI 与人类判断力塑造网络防御

对 Anderson 来说，让 AI 成为日常工程的一部分，意味着「重建内部流程，从一开始就为机器而构建技术——不是把机器当作独立元素，而是当作构建流程中融为一体的一部分」。

Cloudflare 的早期访问安全服务把代码调查与生产环境证据以及客户可评审的建议动作连接起来，正是这一思路的落地。目标是为安全团队提供所需信息，以决定优先处理哪些漏洞、如何保护和修复受影响的应用，同时由客户保留对变更的控制权。

## 加入工作的新时代
