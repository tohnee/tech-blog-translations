---
title: "MCP 服务器现在可以在 Claude 中交付 skills、运行 tasks 及更多"
title_en: "MCP servers can now ship skills, run tasks, and more with Claude"
date: 2026-11-24
source: https://claude.com/resources/articles/skills-over-mcp-tasks-and-more
crawled: 2026-12-22
translated: 2026-12-23
---

# MCP 服务器现在可以在 Claude 中交付 skills、运行 tasks 及更多

> 原文：[MCP servers can now ship skills, run tasks, and more with Claude](https://claude.com/resources/articles/skills-over-mcp-tasks-and-more) · Claude 博客

***更新（2026 年 12 月 18 日）：**Skills over MCP 现已正式发布。[了解更多](https://claude.com/changelog/skills-from-mcp-servers-are-generally-available)。*

Skills over MCP 现已在 Claude 中进入公测，MCP 服务器可以随工具一起交付 skills。我们也在为服务器提供与 Claude 一起处理更长时间、更交互式工作的方式：Tasks 和 Elicitation 现已正式发布，File Uploads 即将推出。

两年前，Anthropic [发布了 Model Context Protocol（MCP）](https://www.anthropic.com/news/model-context-protocol)，把它作为连接 AI 智能体与数据所在系统的新标准。此后规范不断演进，以满足智能体在生产环境中的连接需求，并正在成为智能体消息传递和编排的基础。

借助今天的更新，Claude 与服务器的协作方式变得更像与另一个智能体协作：向它学习、向它委派任务，并在过程中交换输入和文件。

## 用 Skills over MCP 随工具一起交付专业知识

工具名称和描述告诉 Claude 一个服务器能做什么，但不涉及如何处理具体用例。通过 [Skills over MCP](https://modelcontextprotocol.io/extensions/skills/overview)，服务器可以在工具之外发布 skills，帮助 Claude 承接更长的多步骤工作。Claude 只在需要时才加载 skill，保持较低的上下文占用。Skills 随服务器更新，因此开发者可以同时交付工具和指引，用户也不需要单独安装任何东西。

Skills 可以涵盖最佳实践、分步骤的工作流，甚至为用户账号或组织定制的操作手册。使用 Skills over MCP 的例子：

- [Shopify](https://claude.com/marketplace/connectors/shopify) 帮助 Claude 端到端地设计和更新商户的在线商店。
- [HubSpot](https://claude.com/marketplace/connectors/hubspot) 引导客户上手，并在 Claude 中完成配置。
- [Atlassian](https://claude.com/marketplace/connectors/atlassian) 帮助 Claude 利用深入的组织上下文进行洞察和工作分析。
- [Carta](https://claude.com/marketplace/connectors/carta) 将帮助 Claude 根据上传的文档起草并发行股权（即将推出）。

Skills over MCP 已在 Claude 和 Claude Code 中正式发布，对 Pro、Max 和 Ultra 套餐默认开启。在 Team 和 Enterprise 套餐中默认关闭，你的组织可以自行开启。

![Skills over MCP（beta）：MCP 服务器向 Claude 交付三层内容。Skills 承载为每个用户或组织定制的领域知识，tools 是 Claude 可以执行的动作，resources 是 Claude 可以拉取的上下文。Skills 只在需要时加载，并随服务器更新。](https://assets.claude.com/c801d50355ebd35519eb1d82598a4c903298e966.png)

## MCP 服务器现在可以与 Claude 一起承接长时间运行的交互式工作

生产环境中的智能体正在承接更长、影响更大的工作。服务器现在可以通过在后台运行工作、向用户征询意见和从 Claude 接收文件，来支持这类工作。

**用 [Tasks](https://modelcontextprotocol.io/extensions/tasks/overview) 交接长时间运行的工作。**过去，工具调用必须先完成，Claude 才能继续。有了 Tasks，服务器可以运行耗时的操作、甚至完整的智能体循环，而 Claude 继续工作，等结果就绪再取回。使用 Tasks，[ZoomInfo](https://claude.com/marketplace/connectors/zoominfo) 能完成更深入的账户和联系人调研，过去这需要好几个 prompt。

![Tasks：Claude 把一项长时间运行的任务交给 MCP 服务器，继续工作，等结果就绪再取回。](https://assets.claude.com/e53adba43ded0a4377bdd900155891633b3edbc7.png)

**用 [Elicitation](https://modelcontextprotocol.io/specification/2026-07-28/client/elicitation) 在调用中途请求输入。**有些动作需要用户签核，比如花钱或删除数据。有了 Elicitation，服务器可以暂停，通过表单或链接向用户请求输入，然后从暂停处继续。使用 Elicitation：

- [Supabase](https://claude.com/marketplace/connectors/supabase) 在创建付费项目和运行破坏性 SQL 之前确认费用。
- [Railway](https://claude.com/marketplace/connectors/railway) 在做出潜在破坏性变更（比如删除服务）之前先询问。
- [GitHub](https://claude.com/marketplace/plugins/github) 让用户在智能体删除仓库前输入仓库名称。

Tasks 和 Elicitation 现已在 Claude 和 Claude Code 中面向 Pro、Max 和 Ultra 套餐正式发布，并正在向 Team 和 Enterprise 组织推出。

**用 [File Uploads](https://github.com/modelcontextprotocol/experimental-ext-file-uploads) 收发文件。**Claude 将能把文件（而不仅是文本）传给 MCP 服务器。File Uploads 扩展把 PDF、电子表格和图像发送给服务器，而无需经过上下文窗口。

File Uploads 即将在 Claude 和 Claude Code 中向 Pro、Max、Ultra 以及符合条件的 Team 和 Enterprise 套餐推出。

## 今天就为你的插件添加支持

这些功能属于开放的 MCP 规范及其扩展，因此支持它们的服务器可以在任何兼容客户端中工作，而不只是 Claude。要添加支持，请参阅 [Skills over MCP](https://code.claude.com/docs/en/mcp#use-skills-from-mcp-servers)、[Tasks](https://code.claude.com/docs/en/mcp#mcp-tasks-for-server-authors)、[Elicitation](https://code.claude.com/docs/en/mcp#respond-to-mcp-elicitation-requests) 和 [File Uploads](https://claude.com/docs/connectors/building/files?open_in_browser=1) 的文档。

## 建立在更坚实的生产级智能体连接基础之上

感谢整个 AI 生态的贡献，MCP 的 SDK 月下载量已超过 7 亿次，Claude 的 MCP 连接器也已超过 10,000 个。我们与 MCP 社区合作，改进了 MCP 在 Claude 中的工作方式。过去一年，它变得更：

- **省 token：**[Tool search](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool) 只在需要时加载工具定义，在多服务器场景中可以把它们占用的上下文减少 85% 以上。
- **更易扩展：**[最新的 MCP 规范](https://claude.com/resources/articles/bringing-mcp-2026-07-28-to-claude)是无状态的，并在 Claude 各产品中得到支持，让服务器的构建及其随规模增长的可靠性维护都更容易。
- **更易授权：**[Enterprise Managed Auth](https://claude.com/docs/connectors/building/enterprise-managed-auth) 扩展让管理员一次授权受支持的服务器，用户即可自动连接。
- **更交互：**[MCP Apps](https://claude.com/docs/connectors/building/mcp-apps/quickstart) 扩展把完整界面带入 Claude，可位于对话旁或全屏展示。

这些改进让 MCP 更容易构建和采用，也为该标准持续演进以满足生产环境中智能体的需求打下了坚实基础。

## 感谢 MCP 社区

MCP 是一个开放标准，由 [Agentic AI Foundation](https://aaif.io/) 主办，由在其上构建的人们塑造。[两年来的进展](https://blog.modelcontextprotocol.io/posts/mcp-turns-two)来自编写规范、构建 SDK、交付服务器和添加客户端支持的维护者、贡献者和开发者。感谢你们让 MCP 成为今天的样子。
