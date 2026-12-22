---
title: "在 OpenAI 保护 OpenClaw 这类常驻智能体"
title_en: "Securing persistent agents like OpenClaw at OpenAI"
date: 2026-11-12
source: https://developers.openai.com/blog/securing-persistent-agents-like-openclaw-at-openai/
crawled: 2026-12-22
translated: 2026-12-22
---

# 在 OpenAI 保护 OpenClaw 这类常驻智能体

> 原文：[Securing persistent agents like OpenClaw at OpenAI](https://developers.openai.com/blog/securing-persistent-agents-like-openclaw-at-openai/) · OpenAI 开发者博客

OpenClaw 将近一年前发布时，向世界展示了常驻智能体（persistent agent）的能力。与围绕固定目标和人类引导展开的常规 Codex 会话不同，常驻智能体全天候运行，职责范围宽泛，并能在没有用户输入的情况下主动采取行动。

常驻智能体虽然能力极强，但迄今为止在现实世界的部署仍然有限。与传统软件相比，这类部署带来了许多全新的挑战。对于传统软件，我们依赖配置和代码的确定性，威胁（主要）来自外部攻击者。而常驻智能体可以更改自身配置、编写任意代码来达成目标。当智能体采取失准（misaligned）行动时，攻击来自内部。

在 OpenAI，我们目前在整个公司范围内部署了常驻智能体，其中包括数百个 OpenClaw 智能体。本文介绍我们为在 OpenAI 落地 OpenClaw 部署而采用的一些管控措施。

## 隔离可信执行与不可信执行

为了保护常驻智能体，我们需要把可信的确定性逻辑与不可信的 LLM 执行隔离开来。可信逻辑包括网络、身份、沙箱等关键组件。这是传统的静态代码，除了软件 bug 之外，其行为应当与配置一致。智能体本身、它们的执行环境以及它们编写的代码都被视为不可信。在这个环境里，智能体可以动态生成代码来达成目标，而行为没有任何硬性保证。

为了在 OpenClaw 中支持这一点，我们最终在开源项目中实现了[远程 harness 执行](https://docs-enterprise.openclaw.org/guides/topics/remote-harness/#gateway-and-harness)（remote harness execution）。这使得 [OpenClaw Gateway](https://github.com/openclaw/openclaw) 可以在与智能体 harness 不同的容器（在我们的部署中甚至是不同的集群）中运行。

通过实现这种拆分，我们可以把负责配置智能体的网关组件视为可信的确定性代码，并专注于把智能体工作负载当作不可信代码来沙箱化。

## 施加硬性安全边界

智能体工作负载的安全边界通过沙箱来施加，沙箱会限制智能体能采取的行动。

在我们的 OpenClaw 部署中，我们使用了以下沙箱管控：

- network（网络）：控制智能体能访问哪些端点——我们使用组织统一管理的允许列表，并对受限端点显式拒绝
- workspace（工作区）：控制智能体能访问哪些文件——我们只允许写入智能体的工作目录
- process（进程）：控制智能体能访问哪些进程——我们依赖 codex linux sandbox 的进程隔离
- secrets（密钥）：控制智能体能访问哪些密钥——我们通过凭据代理（credential broker）管理密钥，因此智能体本身看不到密钥

在我们的 OpenClaw 部署中，我们使用了 codex harness 内置的沙箱。以下是我们采用的一些配置，分为 [`requirements.toml`](https://developers.openai.com/codex/enterprise/managed-configuration#admin-enforced-requirements-requirementstoml)（限制 codex 配置中可用的选项）和 [`config.toml`](https://developers.openai.com/codex/config-basic#codex-configuration-file)（实际的 codex 配置）两部分。注意，我们还启用了一些额外的安全管控——移除了使用 [`danger-full-access`](https://developers.openai.com/codex/agent-approvals-security#common-sandbox-and-approval-combinations) 模式的能力，并改用[缓存式网页搜索](https://developers.openai.com/codex/config-basic#web-search-mode)（cached web search），让网页搜索经由 OpenAI 自己的索引完成。

**`requirements.toml`**

```
# 排除不受限制的 "danger-full-access" 沙箱模式。
allowed_sandbox_modes = ["read-only", "workspace-write"]

# 允许缓存式托管搜索，不允许实时托管搜索。
allowed_web_search_modes = ["cached"]

# 要求使用托管网络代理。
experimental_network.enabled = true

# 防止用户级配置扩展域名允许列表。
experimental_network.managed_allowed_domains_only = true

# 仅允许这些目标；请替换为你的工作负载所需的主机。
experimental_network.allowed_domains = [
  "github.com",
  "api.github.com",
  "codeload.github.com",
]

# 显式封禁这些目标，包括云元数据端点。
experimental_network.denied_domains = [
  "pastebin.com",
  "*.pastebin.com",
  "webhook.site",
  "metadata.google.internal",
  "169.254.169.254",
]
```

**`config.toml`**

```
# 选择下方定义的权限配置。
default_permissions = "openclaw"

# 使用缓存式托管搜索。
web_search = "cached"

[permissions.openclaw.filesystem]
# 允许最小运行时环境所需的读取。
":minimal" = "read"

# 允许读取和修改智能体的工作区。
"/home/dev-user/openclaw-workspaces" = "write"

# 允许读取托管资产但不修改。
"/home/dev-user/read-only" = "read"

# 阻止访问 SSH 凭据。
"/home/dev-user/.ssh" = "deny"

[permissions.openclaw.network]
# 允许通过管理员强制要求的代理进行网络访问。
enabled = true

# 不继承上游代理。
allow_upstream_proxy = false

# 保持代理的本地/私有地址防护处于开启状态。
allow_local_binding = false

# 禁用 SOCKS5 监听器。
enable_socks5 = false

# 禁用 SOCKS5 UDP 支持。
enable_socks5_udp = false

# 不允许在非环回地址上开启代理监听。
dangerously_allow_non_loopback_proxy = false

# 不允许不受限制的 Unix 套接字访问。
dangerously_allow_all_unix_sockets = false

[shell_environment_policy]
# 保留对敏感环境变量的默认过滤。
ignore_default_excludes = false

# 从智能体命令环境中移除 GitHub 凭据。
# 这不会隐藏存储在可访问文件中的凭据。
exclude = [
  "GH_TOKEN",
  "GITHUB_TOKEN",
  "OPENCLAW_GITHUB_BASIC_AUTH",
  "OPENCLAW_GITHUB_READONLY_BASIC_AUTH",
]

[apps._default]
# 除非单独启用，否则禁用 apps。
enabled = false

# 默认禁用破坏性 app 操作。
destructive_enabled = false

# 默认禁用开放世界（open-world）app 操作。
open_world_enabled = false
```

## 增加基于模型的防护

到目前为止我们讨论的所有管控都是静态的，即依赖传统的确定性代码来阻止智能体采取失准行动。随着模型越来越聪明，我们也必须拥有能随算力一起扩展的防御——也就是其他模型。

借助 [Auto-review](https://alignment.openai.com/auto-review/)，第二个智能体可以监视并批准主智能体的行动。如果事事都要求人工审查，会造成审查疲劳：人会养成盲目接受所有权限提示的习惯。用基于 LLM 的审查者作为过滤器，我们可以把人的注意力留给高价值的审批。这是 OpenClaw 和 Codex 都原生支持的特性。

在我们的 OpenClaw 部署中，我们对所有智能体行动强制启用 auto review。

## 将智能体身份与用户身份分离

当智能体采取行动时，我们需要能够审计该行动、给智能体授予资源访问权限，并区分该行动是由智能体还是由用户发起。智能体身份（agent identity）给了我们实现这些目标的手段。目前有一些新兴规范，如 [WAG](https://datatracker.ietf.org/doc/draft-carleton-workload-authz-grant/) 让智能体拥有自己的资源访问权，另一些如 [XAA](https://datatracker.ietf.org/doc/draft-ietf-oauth-identity-assertion-authz-grant/) 允许智能体通过 OAuth 委托代表用户行事。注意，智能体身份不同于服务账号（service account）——服务账号为 bot 提供独立的 API 访问。两者应当配合使用——例如，你的智能体应以自己的智能体身份行事，并通过与该身份关联的服务账号访问第三方服务。

在我们的 OpenClaw 部署中，每个智能体都有一个与 [ChatGPT Service Account](https://learn.chatgpt.com/docs/enterprise/service-accounts) 关联的唯一身份。这为每个智能体提供了独立于用户的推理凭据，并允许团队把自定义插件接入智能体。这也让我们能够审计智能体行动，并在必要时切断推理。

## 观测一切

全面的可观测性让运维者能够了解智能体的完整生命周期——从它们如何被配置，到它们采取了哪些行动。对于常驻智能体，为了追踪和检测失准行动，这种覆盖至关重要。

在我们的 OpenClaw 部署中，我们记录一切——控制平面上的每一次配置变更，以及智能体的所有轮次。由于智能体轮次可能包含敏感信息，这些日志被严格锁定，只有安全团队中少数特定人员可以访问。

## 结语

在部署常驻智能体这件事上，我们仍处于普及曲线的起点。由于缺乏成熟的最佳实践，如今许多企业难以采用智能体。

当我们在 OpenAI 内部试点推出 OpenClaw 时，我们目睹了生产率和采用率的巨大跃升，公司内技术和非技术团队皆是如此。我们现在有超过 500 个智能体在后台主动执行有意义的工作——从根据产品反馈自动开启 PR，到对新功能持续运行数据实验，无所不包。

在 OpenAI dev day 期间，我们[发布了 OpenClaw Enterprise（OCE）](https://openclaw.ai/blog/openclaw-enterprise)——一个开源的、厂商中立的智能体控制平面。如果你使用 OCE，在使用[标准 codex 预设](https://github.com/openclaw/openclaw-enterprise/blob/main/docs/guides/topics/standard-codex-preset.md)启动智能体时，本文谈到的许多防护措施都已内置其中。请注意，该项目目前仍处于试点阶段，我们计划在年底前发布 1.0 版本。

我们相信，AI 在产业界的许多最大收益都将来自常驻智能体。通过分享我们的经验并公开构建 OCE，我们希望让所有人都能更安全地部署它们。
