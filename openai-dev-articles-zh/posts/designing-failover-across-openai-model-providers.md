---
title: "跨 OpenAI 模型提供商设计故障转移"
title_en: "Designing failover across OpenAI model providers"
date: 2026-10-14
source: https://developers.openai.com/blog/designing-failover-across-openai-model-providers/
crawled: 2026-12-22
translated: 2026-12-22
---

# 跨 OpenAI 模型提供商设计故障转移

> 原文：[Designing failover across OpenAI model providers](https://developers.openai.com/blog/designing-failover-across-openai-model-providers/) · OpenAI 开发者博客

当一项业务依赖某个 AI 工作流时，哪怕提供商短暂宕机，也可能延误决策或中断服务。我们一直在与用 OpenAI 模型构建智能体应用和网络安全工作流的金融服务客户合作。本文以支付工作流中的一个只读欺诈评估为贯穿示例，讲解我们如何为关键负载设计生产路由与恢复。

本文中，第一方 **（1P）** 指直接的 OpenAI API；第三方 **（3P）** 指通过云提供商访问的 OpenAI 模型，与应用运行在哪里无关。我们将讨论直接访问对预览模型和功能的价值、工作负载需求与私有连接如何影响路由选择，以及哪些操作可以安全地故障转移。随后我们会提供一个用于在既有网关中实施该策略的 Codex 提示词，并说明启用故障转移之前需要验证什么。

## 为什么两条路由都用？

即使生产流量跑在云提供商上，直接访问 OpenAI 依然有价值。一个核心原因是对预览模型和功能的访问：当这些能力在直接 API 上可用时，符合条件的团队可以在所选云提供商支持之前，先对照自己的工作流加以评估。

工作流在哪里运行，往往决定了生产路由。第三方云服务可能契合应用既有的基础设施和运营管控，而直接访问 OpenAI 可能更符合另一个工作流的要求。请在所选路由上验证所需的模型、功能和行为，并用直接 OpenAI 访问做持续实验。具体可用性取决于提供商、端点、区域和你的账户。

对关键负载，我们还会考虑 1P 与 3P 之间经过验证的故障转移。提供商故障转移（provider failover）是指当主提供商无法服务某个请求时，通过另一个已批准的提供商重试该请求。只有当请求可以被安全地重复执行、且备选方案满足工作流要求时，它才有意义。

一家全球支付提供商可能用 [Responses API](https://developers.openai.com/api/docs/guides/migrate-to-responses) 做一个自包含的只读欺诈评估。如果调用在结果被使用之前超时，应用可以在交易时限内通过已验证的次要路由重试。

进行中的 [Agents API](https://developers.openai.com/api/docs/guides/agents-api/overview) 会话则需要不同的恢复方式。切换提供商本身并不能恢复它的对话和已保存的工作，也无法对账先前的操作。这种恢复要难得多，不在本文讨论范围之内。

正是这个区别，让我们把多提供商支持视为一种平台能力，而把故障转移视为一项工作流决策。

## 规划路由与故障转移

选择生产路由和批准故障转移是两个独立的决策。规划路由可以包括跨提供商分流，或把超额需求发送到另一条路由。这些模式需要各自独立的容量、成本、质量和恢复测试。

我们看到一些客户把 [Decisions API](https://developers.openai.com/api/docs/guides/decisions) 作为路由的可选输入。为了让工作流保持韧性，请定义该服务不可用时路由的行为。

示意图以 1P 为主路由、已批准的 3P 路由为次路由。两者谁做主路由都可以，取决于工作负载。

## 路由器的位置

*图 1. OpenAI API 为主；已批准的第三方为次。平台负责运营路由器；应用负责定义策略。模型、功能、容量、管控和可用性可能有所不同。*

如果现有的模型路由器或 LLM 网关能为每条路由执行独立规则，就可以直接沿用。正常流量发往主路由。仅当满足故障转移条件时，才使用经过测试的次要路由。

定义谁可以使用每条路由、在哪些区域、用哪些模型和 API。记录已批准的法律实体、团队、提供商账户或项目，以及数据处理规则。批准只对约定的工作负载和区域有效。

## 私有连接与路由选择

许多受监管行业的客户要求把私有连接作为安全管控的一部分。对这些客户来说，选择一条路由还意味着检查他们的应用云如何与每个提供商建立私有连接。示意图展示了客户私有网络中的应用和网关，分别通过独立的私有路径连接到每个提供商。

*图 2. OpenAI API（1P）为主；已批准的提供商（3P）为次，例如 Amazon Bedrock 或 Azure OpenAI。只有符合条件的恢复流量才使用次要路由。*

截至发稿时，1P 与 3P 的私有连接选项有所不同。直接 OpenAI 访问（1P）方面，[OpenAI Private Link](https://developers.openai.com/api/docs/guides/private-link) 使用 Azure Private Endpoint。AWS 和 Google Cloud 上的工作负载需要客户自管的通往 Azure 的连接，才能使用这条直达 OpenAI API 的私有路径。

第三方访问（3P）方面，[Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/vpc-interface-endpoints.html) 通过 AWS PrivateLink 使用按 API 划分的接口型 VPC 端点，而 [Azure OpenAI](https://learn.microsoft.com/en-us/azure/ai-services/cognitive-services-virtual-networks#use-private-endpoints) 使用 Azure 专用端点。启用故障转移之前，请在两条路由上验证 DNS、访问权限以及区域级的模型和 API 支持。[OpenAI Private Link](https://developers.openai.com/api/docs/guides/private-link#does-private-link-fail-over-between-regions-automatically) 不会在区域端点之间自动切换，因此区域恢复需要单独的配置和测试。任何回退到公共 HTTPS 的恢复同样需要明确批准。

提供商的支持情况可能变化。在选择或启用一条路由之前，请查阅官方文档。

## 哪些操作可以故障转移？

并非每个操作都有合适的次要路由。例如：

- **能力缺失：**某个工作流可能通过直接 OpenAI API 使用网页搜索来核对最新信息。如果次要路由不支持该能力，不要静默跳过搜索。要么验证一个替代实现，要么对该操作保持故障转移禁用。
- **未经验证的行为：**模型名称相同或 API 兼容并不足够。启用次要路由之前，先用工作流既有的测试组件和评估对它做验证。
- **驻留或状态约束：**不要切换到违反已批准数据位置要求、或无法访问安全完成操作所需状态的目的地。

当没有合格的次要路由时，在约定的时限内排队、走已批准的降级功能或人工路径，或者安全地停止。即使整个工作流不合格，一个可重试的推理步骤也可能合格。

一个超时的只读欺诈评估，如果结果尚未被使用且时间充裕，可以再尝试一次。一旦输出已到达其他系统，恢复就需要一条经过测试的重启路径。如果某个操作可能已经完成，重启之前要先确认其结果并防止重复操作。

## 何时以及如何故障转移

在支付的例子里，繁忙或不可用的模型可以换成另一个已批准的模型：这是模型兜底（model fallback）。把评估通过另一个提供商重试，则是提供商故障转移（provider failover）。有时两者同时改变。

我们首先要问：切换提供商是否有帮助。共享的网关、检索服务或身份系统可能同时影响两条路由。测试次要路由的连通性、访问和容量，并检查你的模型、托管工具和数据位置要求在区域恢复方面的支持。

如果失败或慢响应持续存在，熔断器（circuit breaker）可以暂停发往受影响路由的新请求。按提供商、模型、区域和工作负载分别设定错误率和响应时间阈值。每个请求仍然需要各自满足故障转移条件。

重试一个请求之前，先确认它可以被安全地重复执行，并能在工作流时限内完成。次要路由必须已获批准、已启用、状态健康、经过额外负载测试，且预算尚有余额。请查阅 OpenAI 的[错误码](https://developers.openai.com/api/docs/guides/error-codes)和[速率限制文档](https://developers.openai.com/api/docs/guides/rate-limits)；其他提供商的错误、重试、配额和计费规则也要一并检查。

下表给出了自动故障转移的一个保守起点。请依据每个提供商的错误详情判断，而不仅仅是 HTTP 状态码。

| 条件 | 路由决策 |
| 瞬时服务或连接故障 | 对可重试的提供商错误、连接重置或超时，**考虑故障转移**。 |
| 持续限流或响应缓慢 | 若继续等待会突破请求或工作流时限，**考虑故障转移**。要区分临时限流与需要整治的配额或计费问题。 |
| 无效请求、访问失败、拒绝或额度耗尽 | 对格式错误的请求、401/403 错误、安全拒绝、配额/信用额度/消费上限耗尽，**不要自动切换路由**。纠正或上报原因。未分类错误不应触发故障转移。 |
| 部分输出或不确定的工具操作 | **不要盲目重放**，也不要假设部分响应可以在另一条路由上继续。重启之前先对账操作结果并防止重复写入。 |
| 特定模型不可用或容量受限 | **尝试另一个**满足质量、功能和延迟要求的已批准模型。如果该提供商的共享服务路径受到影响，在满足上述前提的情况下**考虑提供商故障转移**。 |

应由单独一层统一控制应用、SDK 和网关之间的重试，避免重试次数成倍叠加。使用共享的重试预算，并遵循有效的 [Retry-After 指引](https://developers.openai.com/api/docs/guides/rate-limits)。否则使用[带抖动的有界指数退避](https://developers.openai.com/api/docs/guides/rate-limits#retrying-with-exponential-backoff)：拉长尝试间隔、加入随机性、限制尝试次数。只重试安全的推理调用，并同时遵守请求时限和工作流时限。

限制故障转移流量，避免压垮次要路由。当代表性请求在规定时段内持续满足错误率和响应时间阈值后，再逐步恢复主路由。一旦超出阈值就暂停放量。如果两条路由都受限，遵循工作流约定的恢复策略。

## 用 Codex 实施故障转移策略

现在我们可以用 Codex 把这些恢复规则变成对既有 LLM 网关的改动。在支付的例子中，我们把工作范围限制在那个自包含的只读欺诈评估步骤。主路由保持原样，故障转移在次要路由获得批准并验证之前保持禁用。

在 Codex 中打开拥有网关配置或应用路由的仓库，然后根据你的工作流和目标路由调整下面的提示词。

```
Add disabled-by-default provider failover for [workflow’s self-contained, read-only inference step] in [repository/gateway]. Preserve the primary route and reuse the existing gateway, approved platform routes, and workflow policy.

Inspect gateway, SDK, and adapter versions, deployment configuration, APIs, and current official documentation. Separate app and gateway changes by owner and required review. Provide configuration and integration tests for dependencies owned elsewhere. Flag unsupported controls. Do not guess approvals or limits; keep dependent failover paths disabled until verified.

Use tested provider-specific error mappings. Allow transient service/network failures and confirmed temporary throttling only when replay is safe and the approved, enabled, healthy secondary has required features, data controls, tested capacity, remaining budget, and time to finish. Block invalid requests, access failures, refusals, exhausted quota/credits/budget, unknown errors, and ambiguous 429s.

Use one retry controller across client, gateway, and SDK. Disable conflicting retry/failover chains; enforce one total attempt limit and both request and workflow deadlines. Use configured per-attempt timeouts within the overall deadline. Accept only one result per logical request and ignore late responses from earlier attempts. Respect valid Retry-After; otherwise use bounded exponential backoff with jitter. Never blindly replay partial output or uncertain actions, or assume provider state transfers. Apply the approved queue, reduced-result, or stop policy. Include manual disable, circuit breaking, and gradual failback.

Test the actual request path with local HTTP stubs and external networking blocked. Assert route order, call counts, and elapsed time for success, eligible failures, each blocked error class, failed eligibility, partial output, uncertain actions, exhausted budgets, both routes failing, and recovery controls. Blocked cases must make no secondary call. Keep synthetic limits in test fixtures and protect secrets. Make no live calls or deployments without authorization.

Return minimal patches, tests mapped to requirements, results, rollback instructions, and outstanding live checks. Leave all unverified failover paths disabled.
```

这段提示词要求 Codex 做一次聚焦的网关改动、给出何时应与不应调用次要路由的测试，以及仍需在真实路由上完成的检查清单。先审阅补丁和本地测试结果，再在启用故障转移之前，验证模型行为、数据管控、容量和负载下的恢复。

## 验证路由与恢复

这个支付例子所展示的检查，同样适用于其他关键负载。对照[工作流的验收标准](https://developers.openai.com/api/docs/guides/evaluation-best-practices#design-your-eval-process)，在两条路由上测试质量、安全性、输出格式、工具使用和上下文限制。记录经过测试的配置、可用性和访问要求——包括处理层级和托管功能——并定义何时复测。

评估的数据限制（包括提示词和输出日志方面的限制）在正常运行和恢复期间同样适用。启用任何一条路由之前，与法务、隐私、安全和数据治理的负责人一起审阅凭据、网络路径、检索、工具、存储状态和日志。

这项审阅需要服务文档和合同来确认数据在哪里处理和存储、保留多久、如何加密、谁掌握密钥和访问权。仅凭端点位置或一条私有连接是不够的。管控、资格和责任因端点而异——参见 [OpenAI 的数据管控](https://developers.openai.com/api/docs/guides/your-data)。

一条合适的路由还需要为恢复流量留出余量。提供商级仪表盘可能掩盖欺诈评估模型上的限流，因此要按每条路由的模型、账户或项目以及区域，分别跟踪请求和 token 速率、并发请求数、限流、响应时间和剩余的已批准预算。

要判断次要路由能否扛住，就把它的既有负载与预期的欺诈评估流量及重试放在一起做负载测试。用这些结果设定故障转移流量上限，并决定哪些请求可以等待、使用降级功能还是停止。光有配额并不能保证在时限之前完成。

迁移评估还可能改变它的成本和响应时间。比较每次成功评估的成本，包括缓存未命中、数据传输费用和连接成本。还要测量缓存未命中或跨云请求带来的额外延迟。

最后，在负载下测试表中的失败场景，再加上功能缺失以及次要路由繁忙或不可用的情况。确认恢复策略按预期工作，包括流量上限、手动停止和向主路由的逐步回切。

用多快恢复服务、多少评估在时限内完成、结果质量、成本和重复操作来评估恢复效果。定期演练可以让这些检查保持更新，因为凭据会过期、配置会变化、容量会转移。

## 谁拥有恢复职责

一个实用的模式是把路由服务的所有权与应用的所有权分开。平台团队可以运营提供商集成、路由器、监控和审计日志，负责路由服务的生产就绪，落实目的地、身份、数据、流量和消费管控，并指定值班负责人来停用路由和管理向主路由的回切。

在这个模式中，应用所有者定义哪些操作可以故障转移、服务和质量目标，以及可接受的降级功能。他们还拥有业务结果、保存的恢复上下文、工具权限、响应检查和防重复操作保护，包括状态或工具被共享的情形。

你的团队可以合并这些角色，或者换一种划分方式。启用故障转移之前，先约定谁批准管控、谁负责路由测试和运行手册，以及事件期间谁有权行动。

## 结论

即使生产流量跑在云提供商上，也请把直接 OpenAI 访问纳入你的工具箱。它让符合条件的团队能够评估预览模型和功能，并为关键负载提供一条潜在的恢复路由。生产环境选 1P 还是 3P，取决于工作流的能力需求、托管环境和管控要求——包括必要的私有连接。

对关键负载，从一个自包含的只读推理步骤做起。Codex 可以帮助实施网关策略和本地测试，而真实路由上的验证才能确定次要路由是否满足工作流要求。这样团队就有了一份具体的恢复计划：何时切换、何时停止、谁拥有决策权。
