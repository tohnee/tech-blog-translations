---
title: "Agents API 发布"
title_en: "Introducing the Agents API"
date: 2026-09-10
source: https://openai.com/index/introducing-the-agents-api/
crawled: 2026-12-22
translated: 2026-12-24
---

# Agents API 发布

> 原文：[Introducing the Agents API](https://openai.com/index/introducing-the-agents-api/) · OpenAI 博客

在把 Codex 和 ChatGPT for Work 扩展到全球数百万人使用的过程中，我们学到了让长时间运行的智能体在实践中良好运转需要什么。有用的智能体需要一个强大的执行框架（harness）来管理上下文、高效使用工具并协调子智能体。它们还需要能让自己可靠运行数日的基础设施，以及可以处理文件、运行代码和保存中间结果的环境。

今天，我们推出公测版 [Agents API](https://developers.openai.com/api/docs/guides/agents-api/overview)，把驱动 Codex 的同一套执行框架和基础设施，通过一个简单、灵活的 API 交给开发者。

## 客户对 Agents API 的评价

—— Jack Weissenberger，Ciridae CTO

—— Rasmus Wissmann，Long Lake CTO

—— Cole Striler，WithCoverage 工程总监

—— Bhavyansh Sabharwal，SafetyKit 技术团队成员

—— Dmitry Khanukov，Dwelly 联合创始人兼 CTO

—— Serhii Shchoholiev，Hypha 首席工程师

—— Maks Operlejn，deepsense.ai 高级机器学习工程师

—— Aziz Alghunaim，Nash.ai 联合创始人兼 CTO

## 一次 API 调用构建云智能体

借助 Agents API，你可以通过一次 API 调用创建生产可用的智能体，只需指定任务、模型、工具和环境：

#### JavaScript

```
1import OpenAI from "openai";23const client = new OpenAI();45const session = await client.beta.agents.sessions.create({6  agent: {7    model: "gpt-6-astra",8    tools: [9      {10        type: "mcp",11        server_label: "observability",12        transport: {13          type: "http",14          server_url: "https://observability.example.com/mcp",15        },16      },17    ],18    multi_agent: { enabled: true, max_concurrent_subagents: 3 },19  },20  vault_ids: ["vault_YOUR_VAULT_ID"],21  environment: {22    type: "openai_hosted",23    capability_directories: ["/workspace/capabilities/skills"],24  },25  input:26    "Investigate service-api’s elevated 5xx rate over the last 30 minutes. " +27    "Delegate deployment, error, and dependency analysis to subagents. " +28    "Save findings, evidence, and recommended mitigation in /workspace/outputs.",29});
```

OpenAI 托管并维护该执行框架。由你选择智能体的计算环境：OpenAI 管理的沙箱、你自己的基础设施，或我们的沙箱合作伙伴之一。Agents API 为你在我们优化的智能体执行框架和基础设施之上构建智能体提供坚实基础，让你可以专注于让智能体与众不同的工具、知识和工作流。

![应用向 Agents API 发送任务并接收事件和输出。Agents API 运行受管理的 Codex 执行框架，向沙箱发送工具调用并接收工具结果。应用控制自托管计算。](https://images.ctfassets.net/kftzwdyauwt9/7oiK2YZ2Dx7hujorDOOj6R/47ba63c3fc77253118db0dbba04e19e4/agents-api_16x9_light_1.png?w=3840&q=90&fm=webp)

Agents API 用 Codex 背后的同一套执行框架和基础设施为你的智能体供能。

## 选择你的智能体环境

不同的工作负载需要不同的计算、存储和部署选项。Agents API 让你选择适合应用的沙箱。

我们正与生态提供商[合作](https://developers.openai.com/api/docs/guides/agents-api/environments/self-hosted#sandbox-providers)，包括 Blaxel、Cloudflare、Daytona、DigitalOcean、E2B、Modal、Oracle、Runloop 和 Vercel，为一系列需求提供一流集成：

- 完全托管的环境，或你 VPC 内的部署
- 特定的文件和机密存储机制
- 不同的 CPU、GPU 和内存配置，附带与你公司工作流匹配的性能、冷启动和成本特征

![沙箱合作伙伴：Modal、Cloudflare、Daytona、Blaxel、Runloop、Vercel、Oracle、E2B 和 DigitalOcean。](https://images.ctfassets.net/kftzwdyauwt9/7C7hj4p2tMhGIzv52HcvNR/f8f03bc716d9ad680b96dce7bfa66ab2/partners-light.png?w=3840&q=90&fm=webp)

Agents API 与热门生态提供商提供一流集成。

## OpenAI 托管沙箱

对于想快速起步并高效扩展的开发者，我们还推出了 [OpenAI 托管沙箱](https://developers.openai.com/api/docs/guides/agents-api/environments/openai-hosted)。它复用了驱动 Codex 和 ChatGPT 的沙箱基础设施。

OpenAI 负责供给和管理沙箱，为你的智能体提供安全高效的环境来运行代码、处理文件并产出制品。这些沙箱可以灵活配置你的文件、软件包、技能和插件，给智能体完成任务所需的一切。

## 基于持续进化的 Codex 执行框架构建

利用新的模型能力往往意味着重做你的执行框架，占用本可用于改进应用的宝贵时间。Agents API 在每次模型发布时提供这些能力的版本化访问。我们与模型一起维护并持续改进该框架，帮助你的智能体从每次升级中获得更好的表现。例如，该框架近期的改进包括：

### 让智能体在长会话中持续工作

为支持模型连续工作数小时，我们构建了上下文管理，帮助智能体在更长的会话中携带相关信息。当会话接近上下文上限时，Agents API 会[自动压缩](https://developers.openai.com/api/docs/guides/compaction)较早的上下文，保留智能体继续所需的信息。开发者可以构建跨多个上下文窗口的工作流，而无需自己实现压缩逻辑。

### 帮助智能体高效使用更多工具

Agents API 帮助智能体找到合适的工具并高效使用。[工具搜索](https://developers.openai.com/api/docs/guides/tools-tool-search)按需加载相关工具定义，帮助降低 token 用量和成本，同时保留模型缓存。工具就绪后，[程序化工具调用](https://developers.openai.com/api/docs/guides/tools-programmatic-tool-calling)让智能体并行运行调用、串联相关操作，并在代码中过滤或合并结果，从而处理大量数据，只把相关结果带回上下文。Agents API 支持 MCP、自定义函数以及网络搜索等内置工具。

#### JSON

```
1"agent": {2  "tools": [3    {4      "type": "mcp",5      "server_label": "openai_docs",6      "transport": {7        "type": "http",8        "server_url": "https://developers.openai.com/mcp"9      }10    },11  ]12}
```

### 让智能体用子智能体并行工作

借助[多智能体支持](https://developers.openai.com/api/docs/guides/agents-api/multi-agent)，Agents API 可以把复杂任务拆分为独立部分，委托给并行工作的子智能体。每个子智能体维护自己的上下文，帮助其专注于所分配的任务，主智能体则协调它们的工作并汇总结果。这可以加速受益于并行的研究、分析和编程任务，而无需你构建自己的编排。

#### JSON

```
1"agent": {2  "model": "gpt-6-astra",3  "multi_agent": {4    "enabled": true,5    "max_concurrent_subagents": 3,6  }7}
```

## 开源根基

Agents API 由开源的 Codex 执行框架驱动，让开发者可以看到协调模型调用、工具和上下文的核心逻辑。在 Agents API 中，OpenAI 运营并维护该框架，开发者则可以检视并学习其[公开代码库](https://github.com/openai/codex)。

## 开始构建

Agents API 即日起面向所有开发者开放公测。使用 Agents API 无额外费用——你只需按[定价页面](https://developers.openai.com/api/docs/pricing)所列，为智能体使用的 token 和工具付费。

浏览 [Agents API 概览](https://developers.openai.com/api/docs/guides/agents-api/overview)了解更多，或跟随[快速上手](https://developers.openai.com/api/docs/guides/agents-api/quickstart)开始使用，把 Codex 背后的执行框架带进你自己的智能体。

公测期间，我们会根据你的反馈快速迭代，朝正式发布迈进。请告诉我们哪些好用、你在哪里遇到摩擦，以及你在生产中构建和运行智能体还需要什么。
