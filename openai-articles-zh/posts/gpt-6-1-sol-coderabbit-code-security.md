---
title: "GPT‑6.1 Sol 助力 CodeRabbit 在复杂代码库中强化安全"
title_en: "GPT‑6.1 Sol helps CodeRabbit strengthen security across complex codebases"
date: 2026-10-26
source: https://openai.com/index/gpt-6-1-sol-coderabbit-code-security/
crawled: 2026-12-22
translated: 2026-12-23
---

# GPT‑6.1 Sol 助力 CodeRabbit 在复杂代码库中强化安全

> 原文：[GPT‑6.1 Sol helps CodeRabbit strengthen security across complex codebases](https://openai.com/index/gpt-6-1-sol-coderabbit-code-security/) · OpenAI 博客

随着 AI 加速软件开发，工程和应用安全团队需要相应的方法来调查代码变更并解决漏洞，同时让人保持掌控。CodeRabbit 正在使用 [GPT‑6.1 Sol](https://openai.com/index/introducing-gpt-6-1-sol/) 作为其安全智能体的主模型，把评审扩展到单次变更之外，帮助开发者理解复杂代码库中潜藏的风险。

一个拉取请求（pull request）可能影响共享库、依赖项以及应用中其他位置的防护措施。GPT‑6.1 Sol 帮助 CodeRabbit 跨文件、跨组件地关联行为，浮现潜在的安全问题。CodeRabbit 的评审独立于编写代码的智能体，并与既有的扫描器形成互补。其系统还使用了其他前沿模型和安全工具。

在拉取请求评审中，Sol 帮助开发者在编写代码的同时分析变更。在 Deep Scan 中，它支持跨仓库的更广泛调查，包括依赖项以及组件之间的交互方式。CodeRabbit Secure 则把调查延伸到关联仓库，例如一个共享的身份验证库，帮助团队理解某个弱点可能如何波及更大范围的系统。

CodeRabbit 报告称，其使用 GPT‑6.1 Sol 在数千个仓库和组织中标记了安全相关问题。这些发现汇入开发者已经在用的拉取请求工作流，供其评审和改进代码。

CodeRabbit Secure 把调查与修复衔接起来。对用户选定的发现，它可以在隔离沙箱中尝试漏洞利用验证，而不会触碰生产系统。对受支持的问题，它可以起草一个带有建议修复方案的拉取请求，交由人工评审和批准。

这项工作展示了前沿推理（reasoning）如何支撑软件安全：理解单次变更之外的风险，帮助验证发现并把它们转化为建议的修复。哪些变更可以上线，最终仍由人类评审者负责决定。

欢迎在[这里](https://openai.com/index/introducing-gpt-6-1-sol/)了解更多关于 GPT‑6.1 Sol 的信息，在[这里](https://www.coderabbit.ai/security)了解更多关于 CodeRabbit Secure 的信息。
