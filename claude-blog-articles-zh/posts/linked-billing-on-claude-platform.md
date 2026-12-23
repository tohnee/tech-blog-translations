---
title: "Claude Platform 上的关联计费"
title_en: "Linked billing on the Claude Platform"
date: 2026-11-17
source: https://claude.com/resources/articles/linked-billing-on-claude-platform
crawled: 2026-12-23
translated: 2026-12-23
---

# Claude Platform 上的关联计费

> 原文：[Linked billing on the Claude Platform](https://claude.com/resources/articles/linked-billing-on-claude-platform) · Claude 博客

今天，我们以 beta 形式推出 Claude Platform 上的关联计费（linked billing）。编程智能体、工作流自动化工具等第三方平台，可以让它们的终端客户为 Claude API 用量付费，而无需共享 API 密钥。终端客户保留其现有的 Anthropic 计费关系并自行设置支出限额，平台也获得一种更简单、更安全的方式来提供 Claude。

## 一种比共享 API 密钥更安全的替代方案

在第三方平台上为 Claude API 用量付费，通常意味着共享一个 API 密钥，而密钥的工作方式就像密码：任何持有它的人都可以发起计入客户账单的请求，因此平台必须妥善保管。

有了关联计费，客户改为关联自己的 Claude Platform 组织，用量直接计入该组织。没有 API 密钥经手，平台因此无需存储、加密或轮换任何客户密钥，客户的 API 密钥也永远不会离开其组织。

平台可以看到每个已关联客户的用量。客户批准每个要关联的平台、设置支出限额，并可以随时取消关联。

![Claude Platform 上的关联计费](https://assets.claude.com/d5dce5584f3e356c5938201534cd671ac1c50687.png)

Claude Platform 上的关联计费

## 平台无需自建计费即可向客户提供 Claude

关联计费为平台提供了一种向客户提供 Claude 的新方式。平台发送请求，Anthropic 直接向终端客户计费。借助关联计费，平台可以：

- **更快上线。**审批流程和计费由 Anthropic 托管，无需自行构建计量或开票。
- **按客户了解用量。**在 Console 中查看每个已关联客户的请求数、token 用量和所用模型，或通过 [Usage and Cost Analytics API](https://platform.claude.com/docs/en/manage-claude/usage-cost-analytics-api)（beta）以编程方式获取。
- **选择由谁付费。**逐请求决定由平台还是终端客户付费，这样平台既可以把 Claude API 成本转嫁给客户，也可以按产品或实例自行承担部分功能的成本。

## 客户获得更多可见性与控制力

客户可以通过 Anthropic 的托管流程轻松关联平台，然后从自己现有的 Anthropic 承诺额度中扣减，或按量付费。借助关联计费，客户还可以：

- **一次关联，全组织生效。**由具有 Owner、Admin 或 Billing 角色的 Console 用户批准关联，因此个人开发者和大型团队的使用方式完全一致。
- **为每个平台设置限额。**客户可以为每个平台设置月度支出限额，也可以设置适用于所有平台的默认值。
- **看清 API 支出的去向。**Console 会显示每个已关联平台的支出。
- **随时取消关联。**客户可以直接在 Console 中取消关联。

请求在平台的组织中运行，因此客户组织中的设置（例如 IP 允许列表、加密密钥和数据保留）不会生效。

目前支持关联计费的平台包括 Asana、ClickHouse、Factory、Gumloop、Harness、Higgsfield AI、Kilo Code、Linear、Major、Mintlify、Omni、OpenArt、Niteshift、Railway、Ramp、Runlayer、Tessera、Tines 和 Warp。

## 开始使用

关联计费今天起在 Claude Platform 上以 beta 提供。第三方平台可以在 [Console](https://platform.claude.com/settings/oauth-apps) 中创建应用，并按照[文档](https://platform.claude.com/docs/en/manage-claude/oauth-apps/organization-billing-connections)中的步骤添加支持。Claude Platform 客户可以从任何受支持的平台关联自己的组织，并在 [Claude Marketplace](https://claude.com/marketplace/agents-products?howYouPay=linkedBilling) 上找到提供关联计费的平台。

![Tessera AI](https://assets.claude.com/6d781cd38e4d23ff513cc6f163a4177e56ef9895.svg)

> "我们的客户中包括一些全球最大的公司。关联计费让他们在 Tessera 中使用自己的 Claude 组织，无需管理任何新密钥"

Anirudh Sriram, CTO, Tessera

![Tines](https://assets.claude.com/9a3c4cfd245bebefdf4bbef1944dd9d7fb32cfec.svg)

> "Claude 正在不断拓展 AI 的可能性边界，而 Tines 帮助整个业务的团队安全地构建、部署和运营这些工作，并提供 IT 和安全团队所需的可见性与控制力。关联计费让客户通过其现有的 Claude Platform 组织把 Claude 和 Tines 结合起来，无需共享 API 密钥，更容易控制支出，也更容易在整个业务中扩大 AI 采用。"

Charlie Ardagh, Vice President, Strategic Partnerships, Tines

![Warp](https://assets.claude.com/399915ee2f0b3513a52ff63e61b1da17ed7eb078.svg)

> "工程团队应该能自由选择模型和基础设施来构建自己的软件工厂。关联计费让这一切更简单、也更安全：客户可以把自己的 Claude Platform 组织无缝关联到 Warp，而不必管理 API 密钥或复杂的计费安排。我们很高兴把这一体验带到 Warp。"

Zach Lloyd, Founder and CEO, Warp

![Linear](https://assets.claude.com/02794cae131d86ae8d46e3238f14d1a7ad685181.svg)

> "手工复制 API 密钥本质上就不安全。有了关联计费，管理员现在只需一键，就能把自己承诺的 Claude 消费额度直接用于 Linear 云端编程智能体。"

Tom Moor, Member of Technical Staff, Linear

![Ramp](https://assets.claude.com/6db782273272dd89f11df7b54089328994fe718e.svg)

> "在 Ramp，我们希望帮助客户在他们工作的任何地方节省时间和金钱。关联计费让客户更方便地通过 Ramp Router 使用其现有的 Claude Platform 账户，免去共享 API 密钥的麻烦。"

Amanda Carroccio, Director of AI Partnerships, Ramp

![Railway](https://assets.claude.com/2dea27bb68e069958a1993a8ed54b8671ad4fddd.svg)

> "Claude Platform 的关联计费让使用 Railway Agent 的开发者专注于构建和部署应用，而不是手动管理 API 密钥。把他们的 Claude Platform 组织与 Railway 关联，让开发者能以更安全的方式使用自己的模型和支出限额。"

Cody De Arkland, GM, Agent Experience, Railway

![Asana](https://assets.claude.com/b8ffecd4a133f2860151d51156002816a54772e7.svg)

> "我们的客户希望把 AI 引入更多工作，同时不给 IT 和财务增加负担。关联计费让他们用现有的 Claude 承诺额度驱动 Asana 的智能体化工作管理（Agentic Work Management，包括 AI Studio 和 AI Teammates），设置工作更少，并能在采用增长的同时自己控制支出限额。"

Arnab Bose, Chief Product Officer, Asana

![ClickHouse](https://assets.claude.com/002d4e2a6b94d0409b6dd64c8e91ac1e1fac0bd8.svg)

> "关联计费让 ClickHouse Cloud 中的 Claude 计费变成开箱即用：关联你的 Claude Platform 组织，无需管理密钥，Claude API 用量就按你已有的条款计入你的组织。"

Ryadh Dahimene, Director of Product Management, AI/ML, ClickHouse

![Factory](https://assets.claude.com/87ed06e3a5284cc3cc54b2e40051da1d15a205af.svg)

> "关联计费简化了我们企业客户的接入流程。管理员只需关联一次他们的 Claude Platform 组织，而不必创建 Anthropic API 密钥并与我们共享。我们无需持有他们的密钥，进一步增强了这项集成的安全性。"

Leo Tchourakov, Member of Technical Staff, Factory

![Gumloop (Marketplace)](https://assets.claude.com/c2759ca02bacb5170c47b5828241683046275739.svg)

> "Gumloop 非常重视安全，有了关联计费，我们的客户不再需要把 API 密钥交给第三方。他们把 Claude Platform 组织关联到 Gumloop 一次，其 Claude API 用量就直接计入该组织。"

Rahul Behal, Chief Technology Officer, Gumloop

![Harness](https://assets.claude.com/d459c27c7d38eb7c8c7b5cdcd39c05ac5bb97873.svg)

> "软件工厂是工程工作的下一章，我们的许多客户正在用 Claude 构建它们。使用关联计费，他们可以把 Claude Platform 组织关联到 Cosmos by Harness，Cosmos 中的 Claude API 用量计入该组织。我们很高兴为 Claude Platform 提供关联计费支持。"

Sanjay Nagaraj, SVP of Engineering, Harness

![Higgsfield](https://assets.claude.com/89a7f4137c4cc871d03fdf313ee00edceb773b8e.png)

> "我们的客户期待在他们用来创作的工具中获得 Claude 的智能体能力。关联计费让他们把 Claude Platform 组织关联到 Higgsfield，Claude API 用量直接计入其组织。运营上的简单性让他们的创意团队得以专注于自己最擅长的事。"

Alex Mashrabov, CEO, Higgsfield AI

![Mintlify](https://assets.claude.com/17e354acbdb212465bbff93d971f04b1e480b324.svg)

> "关联计费意味着，客户关联他们的 Claude Platform 组织之后一切就直接可用。我们可以把时间花在构建产品上，而不是管理凭据上。"

Kyle Finken, Engineer Manager, Mintlify

![Niteshift](https://assets.claude.com/b52f6e78c14b8ca19d3970f16e1c9bd2b8b152f3.svg)

> "Niteshift 用全栈开发环境编排云端编程智能体。随着智能体使用在量和范围上不断增长，我们的客户越来越关注成本控制和安全。关联计费让他们可以设置月度支出限额、保持与 Anthropic 的计费关系，而无需共享长期有效的 API 密钥。"

Sajid Mehmood, CEO & Co-Founder, Niteshift

![OpenArt](https://assets.claude.com/d6b1a30aedb8c8276e8c5646878cf9b20247e89e.svg)

> "Claude 是 OpenArt 智能体层的核心模型。有了关联计费，我们的客户无需共享任何 API 密钥即可把 Claude Platform 组织关联到 OpenArt，OpenArt 中的 Claude API 用量直接计入该组织。这让 OpenArt 更容易在其团队中推广。"

Coco Mao, Co-founder and CEO of OpenArt

![Omni](https://assets.claude.com/ade4bc4e76a4151d0e0ba0e7c78fa7eaf24f39c3.svg)

> "Claude Platform 的关联计费让客户无需共享 API 密钥即可把他们的 Claude 组织关联到 Omni。配合 Omni 自身的用量跟踪，他们可以把 Claude token 用量追溯到 Omni，获得更好的可审计性。"

Marc Dupuis, Director of Product, Omni

![Runlayer](https://assets.claude.com/8fb16c1ab5b1ddf0c974e424f3630431c0e15aac.svg)

> "Runlayer 与站在 AI 前沿的企业合作，我们很高兴为 Claude Platform 上的关联计费提供支持。无需共享 API 密钥，意味着少了一个攻击面。"

Andy Berman, CEO, Runlayer
