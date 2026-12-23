---
title: "工作负载授权许可：面向安全智能体访问的开放标准"
title_en: "Workload Authorization Grant: an open standard for secure agent access"
date: 2026-12-08
source: https://claude.com/resources/articles/workload-authorization-grant
crawled: 2026-12-10
translated: 2026-12-23
---

# 工作负载授权许可：面向安全智能体访问的开放标准

> 原文：[Workload Authorization Grant: an open standard for secure agent access](https://claude.com/resources/articles/workload-authorization-grant) · Claude 博客

今天，我们推出对工作负载授权许可（Workload Authorization Grant，WAG）的支持。这是一个构建在 OAuth 之上的开放标准，让智能体以可追溯的身份和受限定的范围访问工具和系统。它让企业对自己的智能体拥有更多控制和可见性，从而更容易安全地扩展它们。

WAG 由 Anthropic 参与共同撰写，现已在 Claude Tag 和 Claude Managed Agents 中以 beta 形式获得支持。

## 智能体需要自己的凭据，才能可扩展且安全地访问系统

今天的授权往往假设每个请求背后都有一个人。当智能体替单个人执行操作、可以使用这个人的登录身份时，这行得通；但当智能体代表团队和组织工作时，就难以为继——它们往往依赖共享的 API 密钥或服务账号。当凭据不绑定到单个智能体时：

- 系统无法分辨是哪个智能体在调用
- 智能体往往获得超出所需的访问权限
- 切断一个智能体意味着为所有智能体更换密钥

有了 WAG，每个智能体都会从其平台（如 Claude Tag 或 Claude Managed Agents）获得自己的短期凭据。智能体把它出示给系统的授权服务器，后者验证它来自受信任的平台并返回一个访问令牌。没有共享密钥，访问范围也限定在智能体的权限之内。

![](https://assets.claude.com/ad97449b42696d0167a462f2a3a7d2a9e41f7530.png)

这种方式让企业拥有更多可见性和控制力。每个智能体都可以跨系统被追踪，并只获得所需的访问。没有共享密钥，撤销访问不会影响其他部署。

## 智能体平台、MCP 服务器和身份提供商纷纷添加支持

WAG 是一个开放标准，任何智能体平台、MCP 服务器或身份提供商都可以采用：

- **智能体平台**签发 WAG，让智能体能在组织内运转，其安全团队可以看到并控制这些访问。Claude Managed Agents 从凭据保管库签发 WAG，因此长时间运行的智能体无需存储 API 密钥就能访问 MCP 服务器。在 Claude Tag 中，管理员使用[联合智能体访问](https://claude.com/docs/claude-tag/admins/federated-access/overview)来选择哪些 Slack 频道可以访问某个系统。
- **MCP 服务器**接受 WAG，智能体便能在其中执行操作，且每个请求都绑定到具体的智能体。Datadog 和 PostHog 在它们的 MCP 服务器中支持 WAG。Datadog 基于 Claude Managed Agents 构建的智能体使用 WAG 登录其 MCP 服务器，为用户完成任务。
- **身份提供商**位于智能体和 MCP 服务器之间，服务器只需信任一家公司的身份提供商，而不必分别信任每一个智能体平台。智能体身份提供商 Defakto 已支持 WAG，Okta 正在构建支持。

CVS Health 使用 WAG 把基于 Claude Managed Agents 构建的智能体连接到其内部 MCP 服务器。通过把这套设置纳入其受支持的参考架构，组织内的各团队无需管理员逐个手工配置就能构建智能体。

## 作为一个开放标准构建

WAG 以 [IETF 草案](https://datatracker.ietf.org/doc/html/draft-carleton-workload-authz-grant)的形式提出，由来自 Anthropic、Defakto、Okta、OpenAI 和 Ping Identity 的工程师共同撰写。它构建在 OAuth 之上——大多数应用已经用这个标准来授予访问。我们鼓励智能体平台和 MCP 服务器的开发者了解更多关于支持 WAG 的信息。

## 开始使用

WAG 今天在 Claude Tag 中以公测提供，在 Claude Managed Agents 中面向[托管](https://platform.claude.com/docs/en/managed-agents/overview)和[自托管](https://platform.claude.com/docs/en/managed-agents/self-hosted)部署以私测提供。要开始使用，请[浏览文档](https://claude.com/docs/claude-tag/admins/federated-access/authorization-server)，或为 Claude Managed Agents [申请访问](https://claude.com/form/workload-authorization-grants)。

如果你在构建 MCP 服务器，可以了解如何[接受来自 Claude Managed Agents 的 WAG](https://platform.claude.com/docs/en/managed-agents/accept-workload-authorization-grants)，或使用[协议扩展](https://github.com/modelcontextprotocol/ext-auth/blob/main/specification/experimental/workload-identity-federation.mdx)为任何智能体平台添加支持。

要在智能体平台或其他工具中采用 WAG，请阅读[规范](https://datatracker.ietf.org/doc/draft-carleton-workload-authz-grant/)，并在 [GitHub](https://github.com/pcarleton/draft-carleton-workload-authz-grant) 上关注其进展。
