---
title: "Salesforce 的 Meir Amiel 谈防护机制为何应内建于架构"
title_en: "Salesforce’s Meir Amiel on why safeguards belong in architecture"
date: 2026-12-18
source: https://claude.com/resources/articles/salesforce-meir-amiel-on-why-safeguards-belong-in-architecture
crawled: 2026-12-22
translated: 2026-12-23
---

# Salesforce 的 Meir Amiel 谈防护机制为何应内建于架构

> 原文：[Salesforce’s Meir Amiel on why safeguards belong in architecture](https://claude.com/resources/articles/salesforce-meir-amiel-on-why-safeguards-belong-in-architecture) · Claude 博客

Salesforce 在销售、服务、营销、商务等领域连接企业与他们的客户。公司总裁兼首席信任与基础设施官（President and Chief Trust and Infrastructure Officer）Meir Amiel 负责这些客户每天依赖的信任与基础设施底座：可用性、安全、治理和合规。Salesforce 与 Anthropic 的安全团队在新安全和隐私能力上紧密合作，这些能力旨在让前沿 AI 在企业中更实用。

我们与 Amiel 谈了 Salesforce 需要前沿模型的防护具备什么、Claude 的 [Enterprise Frontier Safeguards](https://www.anthropic.com/news/enterprise-frontier-safeguards) 中的自动化评审将如何处理客户数据，以及他会向任何 AI 提供商提出的问题。

## **能力更强的模型，如何改变你对周边系统的要求？**

这些模型的能力越来越强。但随着能力的提升，对周边系统的要求也必须水涨船高。安全、隐私和控制必须从一开始就内建于架构之中。

## **为什么 Salesforce 要与 Anthropic 合作构建前沿模型的防护？**

二十多年来，客户一直信任我们，把数据托付给我们。正因为有这样的经历，我们才希望与 Anthropic 一起把这件事想清楚，而不是袖手旁观。

我们需要针对前沿模型带来的最严重风险的防护。但我们也必须保护客户每天要为之负责的东西：数据的隐私、监管义务，以及运行、审计和证明自身控制措施的能力。我们不希望解决一个问题的同时制造另一个问题。架构必须以同等的分量同时交付这两者。

## **Enterprise Frontier Safeguards 有什么不同？**

我们参与了 Enterprise Frontier Safeguards 私测，令我振奋的是，我们得以在架构层面（而不仅是策略层面）与 Anthropic 共同打磨安全和隐私能力。

自动评审就是一个好例子。评审被设计为仅由机器执行且用后即弃。客户内容在内存中为完成当前任务而被分析，不会被评审系统保留。输出的内容被刻意限定为定义明确的发现和运营信号，而非客户内容。

这是朝着企业所需的架构迈出的实质性一步：在推进安全的同时保住客户的隐私和控制。要满足某些组织的完整信任预期，还有很多工作要做，但这是重要的一步。

## **为什么要在此刻优先做防护？**

每个人都看到了 AI 的时代性潜力和它能为组织创造的价值，所以他们总会找到使用它的办法。如果我们不给客户一条可信的路径，他们会自己找出路。而那正是失误可能引入真实的安全、隐私和合规风险的地方。

这就是为什么信任必须内建于基础层，而不是事后补上。我们需要从一开始就给组织一条安全、受治理的 AI 使用路径，让他们不必引入不必要的风险就能收获红利。

## **对正在权衡前沿 AI 的其他安全负责人，你会说什么？**

不要停留在策略层面。深入架构，提出尖锐的问题。问清楚：密钥在谁手里，数据究竟存在哪里，操作人员能否在你不知情的情况下进入运行中的系统，以及如果软件本身故障或被攻破会发生什么。

安全监测很重要，但如何构建它同样重要。你必须问：分析了什么数据，谁能访问它，保留了什么，评审产出了什么，以及这些信号最终存在哪里。目标应当是强化防护，同时不放弃企业所期待的隐私和控制。

## **你接下来想实现什么？**

让我兴奋的是这将为客户带来的可能。仍有一些工作负载，组织出于可以理解的原因对把它们交给前沿 AI 犹豫不决——数据高度敏感、环境受监管，或信任要求特别高。现在的机会是持续抬高安全、隐私、治理和客户控制方面的信任标准，让更多组织能安全、放心地使用这些能力。

还有更多工作要做，但这是我们需要继续推进的方向：在安全、隐私、治理和客户控制上抬高标准，让组织能放心使用这些能力。二十多年来，客户一直信任我们，把数据托付给我们。随着风险越来越高，我们的责任是继续赢得这份信任。

*了解现已进入公测的 [Enterprise Frontier Safeguards](https://www.anthropic.com/news/enterprise-frontier-safeguards)。*

*Salesforce Ventures 是 Anthropic 的投资者。*
