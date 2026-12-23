---
title: "Claude Enterprise 支持 Microsoft Purview 敏感度标签（MIP）"
title_en: "Claude Enterprise supports Microsoft Purview sensitivity labels (MIP)"
date: 2026-12-09
source: https://claude.com/resources/articles/microsoft-purview-sensitivity-labels
crawled: 2026-12-22
translated: 2026-12-23
---

# Claude Enterprise 支持 Microsoft Purview 敏感度标签（MIP）

> 原文：[Claude Enterprise supports Microsoft Purview sensitivity labels (MIP)](https://claude.com/resources/articles/microsoft-purview-sensitivity-labels) · Claude 博客

Claude Enterprise 现已支持 Microsoft Purview 敏感度标签（MIP），因此你可以把公司已用于文件和电子邮件的分类，延伸到员工使用 Claude 的方式上。你可以在 Microsoft 365 连接器和 Claude for Microsoft 365 中拦截带标签的内容，通过 inference hooks 实时检查上传到聊天和项目中的文件，并通过 Compliance API 追溯查看已上传文件上的标签。

安全中心（security center）也现已对 Claude Enterprise 正式发布，管理员还可以通过 Admin API 和 Compliance API（beta）查看其组织的连接器。

### 在 Microsoft 365 连接器和 Claude for Microsoft 365 中拦截带标签的文件和电子邮件

Owner 现在可以选择要拦截哪些 Microsoft Purview 敏感度标签。在组织设置中连接你的 Microsoft Entra 租户、选择标签后，Claude 就不会在 Microsoft 365 连接器或 Claude for Excel、PowerPoint、Word 和 Outlook 中处理带有这些标签的文件和电子邮件。一份列表同时覆盖 Microsoft 365 连接器和每个 Office 应用的加载项。

当 Claude 尝试通过 Microsoft 365 连接器打开被拦截的文件或电子邮件时，Claude 收到的是一条提示而非内容本身。在加载项中，用户会看到一条消息，说明该文档或电子邮件暂不支持使用 Claude。拦截某个标签不会改变任何人在 Microsoft 365 中的访问权限。

标签拦截依赖 Microsoft 报告的标签信息，且并不覆盖所有文件或所有界面，请查阅[帮助中心](https://support.claude.com/en/articles/18549037-block-files-and-email-from-claude-by-sensitivity-label)了解相关局限。

### 通过 inference hooks 检查上传到聊天和项目中的文件

[inference hooks](https://support.claude.com/en/articles/16059458-inference-hooks-overview) 把 Claude 与你的组织已在使用的数据安全工具连接起来。借助现已进入 beta 的文件检查（file checks），当有人在聊天或项目中附加文件时（包括统一 Claude 体验中的聊天），你的工具可以根据文件的 Microsoft Purview 敏感度标签或其内容允许或拒绝该文件。被拒绝的文件不会被存储，也不会传给 Claude。

规则由你在自己的工具中设置。对现有的 inference hooks 客户，文件检查默认关闭，而发送文件内容是一项单独的设置，因此你可以只检查标签而不发送文件本身。文件检查并不覆盖每个文件和每个 Claude 界面。哪些会检查、哪些不会，请参阅我们的[文档](https://platform.claude.com/docs/en/manage-claude/inference-hooks-file-checks)。

### 在 Compliance API 中查看已上传文件的标签

你的团队还可以在用户上传文件之后看到标签。对于 Word、Excel、PowerPoint 和 PDF 文件，Compliance API 的 Activity Feed 中的上传事件现在可以包含从文件中读取的敏感度标签 ID。并非每个标签和每次上传都被覆盖。这些 ID 出现在上传事件的一个新字段中，因此你的 SIEM 可以从同一条数据流中读取它们，无需新的端点。例如，你可以为"高度机密"（Highly Confidential）标签的 ID 设置告警。

### 在安全中心审查你的安全态势

除了敏感度标签，安全中心现也已对 Claude Enterprise 客户正式发布。它会把你的组织的 Claude Enterprise 设置与 Anthropic 的配置最佳实践进行比对。你可以查看每项控制措施的状态、为 Claude 无法检查的控制项记录合规声明，并下载 PDF 报告。借助基于角色的访问控制，你现在可以创建自定义角色（例如安全审计员），让相关人员查看安全中心，而无需授予他们 Owner 身份。在帮助中心[了解更多](https://support.claude.com/en/articles/18246629-review-your-organization-s-security-posture-with-the-security-center)关于安全中心的信息。

### 通过 Admin API 和 Compliance API 查看你组织的连接器

管理员现在可以使用 Admin API 和 Compliance API 查看组织中每个连接器的配置方式、由谁创建以及最近由谁更新。该功能以 beta 提供，适用于 Claude Enterprise（HIPAA 就绪型组织除外）。

### 开始使用

标签拦截已对 Claude Enterprise 正式发布，而[文件检查](https://platform.claude.com/docs/en/manage-claude/inference-hooks-configuration)、Compliance API 中的[标签 ID](https://platform.claude.com/docs/en/manage-claude/compliance-content-data#sensitivity-labels) 和[连接器可见性](https://platform.claude.com/docs/en/api/beta/organization/connectors)处于 beta 阶段，可用性因组织而异。
