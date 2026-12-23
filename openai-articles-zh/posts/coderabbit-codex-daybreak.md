---
title: "CodeRabbit 规模化智能体软件开发，交付量提升 20 倍"
title_en: "CodeRabbit scales agentic software development and ships 20x more"
date: 2026-11-09
source: https://openai.com/index/coderabbit-codex-daybreak/
crawled: 2026-12-22
translated: 2026-12-23
---

# CodeRabbit 规模化智能体软件开发，交付量提升 20 倍

> 原文：[CodeRabbit scales agentic software development and ships 20x more](https://openai.com/index/coderabbit-codex-daybreak/) · OpenAI 博客

对 [CodeRabbit](https://www.coderabbit.ai/) 联合创始人兼 CEO Harjot Gill 来说，信任并验证智能体生成的代码，正成为团队为日益增多的 AI 生成工作施加判断力的关键环节。「每家公司一旦采用编码智能体，最先撞上的瓶颈就是代码评审，」Harjot 说。

CodeRabbit 构建了一个 AI 驱动的治理与控制平台，用于验证并信任 AI 生成的代码。该平台已被超过 20,000 家组织和 150,000 多个开源项目使用，帮助团队理解、评审和保护 AI 智能体产出的代码，并判断哪些已达到可发布状态。

据 CodeRabbit 介绍，OpenAI 模型更优的性价比让它能在评审中加入更多 AI 智能体，并把红利让渡给客户；而 [Codex](https://openai.com/codex/) 帮助它以同一支工程团队交付 20 倍的软件。该公司还使用 [Daybreak](https://openai.com/daybreak/) 同时保护自身技术栈和客户的代码。其最新产品 CodeRabbit Secure 使用 Daybreak 搭配 Codex 模型，通过专注安全的智能体查找并修复漏洞。

> 「每一次 OpenAI 模型发布，尤其是推理模型，都让我们的产品在大规模发现问题方面的能力获得了巨大提升。」

## 用 OpenAI 推理模型改进代码评审

CodeRabbit 的第一款产品基于 GPT‑3.5 Turbo 构建。Harjot 说，GPT‑4 的到来让这款产品真正具备了评审代码的能力。公司随后早期就采用了 OpenAI o1 和 OpenAI o3。由于代码评审在云端异步运行，CodeRabbit 可以选用那些需要更长时间推理的模型，以换取更强的分析能力。

团队会用自建的已知问题基准来评估新模型。在接受采访时，Harjot 估计 [GPT‑6 Astra](https://openai.com/index/gpt-6-astra/) 能捕获该数据集中 50% 的问题，在该基准上位居所有模型之首。

随着智能体引入不同类型的错误、修复过程暴露出早期评审遗漏的问题，这个基准也在不断演进。「bug 的性质在持续变化，随着模型变强，我们的基准也在变，」Harjot 说。

## 让更强的智能体在经济上可部署

OpenAI 模型更优的性价比帮助 CodeRabbit 把研究中的能力落进产品。Harjot 特别提到模型定价和缓存方面的改进，让公司能用更多 AI、加更多子智能体（subagent），并把红利让渡给客户。

CodeRabbit 起步时只用一两个子智能体做代码导航。如今，GPT‑6 Luna 这类低成本模型支撑着平台各处更多的子智能体，而 GPT‑6 Astra 这类模型则负责规划和编排。

「现在我们在所有地方都用上了智能体，去覆盖那些过去根本负担不起的用例，」Harjot 说。这扩展了 CodeRabbit 能执行的验证以及能给开发者的解释，帮助他们理解和信任并非自己亲手写下的变更。

## 用 Codex 把软件交付量提升 20 倍

Harjot 说，借助 Codex，过去 6 个月公司在没有增加工程师的情况下交付了约 20 倍的软件。他个人估计，在接受采访前的 30 天里，自己推送了 2,500 到 3,000 个拉取请求。

走到这一步，仅靠采用 Codex 是不够的。运行多个智能体暴露了整个开发过程中的瓶颈，从笔记本电脑的内存和算力，到测试、编译打包软件的工具，再到依赖项。

团队精简了发布流程，重新考虑了哪些环节需要人工审批，同时用 CodeRabbit 自动发布那些无需人工干预的低风险变更。「我们实际上不得不彻底重新思考整个软件交付流程，」Harjot 说。

公司还构建了一个由 Codex 驱动的 Slack 机器人，对生产事故、Slack 消息和工单进行分诊，并能返回一个拉取请求供团队评审合并。Harjot 认为基于云的开发可以减少本地机器的限制，并让团队对访问和审计拥有更强的控制。

## 把 CodeRabbit 更多业务以代码方式运转

CodeRabbit 还把 Codex 用于工程之外的工作，包括通过代码管理市场和运营任务。「我们在尽可能地把公司当代码来运营，」Harjot 说。

在市场方面，公司通过拉取请求管理 Google 广告：团队开启并合并一个请求即可部署广告。公司还有一个内容工作室仓库，Codex 在其中制作幻灯片和面向客户的文档。「如果你能把营销问题翻译成代码问题，你的运转速度会快 10 倍，」Harjot 说。

## 用 Daybreak 保护应用代码

自 2023 年起，CodeRabbit 就在沙箱环境中运行智能体，克隆仓库并让智能体写代码来辅助完成评审。最近，CodeRabbit 又通过 Daybreak 使用 OpenAI 的 Cyber 模型来测试并加固自身平台。

团队用这个模型做内部渗透测试，探查自家平台可能被攻击者攻破的途径。Harjot 说，这次早期访问帮助 CodeRabbit 加固了自己的技术栈。「我们发现了多个漏洞——一些高级攻击手法，我们过去连想都想不到会发生，」Harjot 说。

此后，公司把这些能力推向市场，用最新产品 CodeRabbit Secure 帮助保护客户的代码。过去两周，公司开展了一次促销活动，为用户承担了价值 100 万美元的免费深度扫描，在 13,000 次深度扫描中发现了超过 43,000 个安全漏洞，全部由 Codex 模型驱动。其中数千个漏洞已被其客户修复，帮助提升了他们的代码安全。

## 让开发者始终掌控智能体生成的代码

随着后台智能体开始在无人逐项发起任务的情况下响应告警和事故，Harjot 预计团队将需要更多帮助来决定把哪些变更推进到完成。

展望未来，CodeRabbit 正向智能体软件开发扩展，帮助团队大规模地验证、排序、解释、保护和检验智能体生成的代码变更。

机会在于：当智能体承担越来越多的构建工作时，通过与之产出节奏相匹配的验证、解释和维护，帮助开发者保持掌控。

## OpenAI <3 初创企业
