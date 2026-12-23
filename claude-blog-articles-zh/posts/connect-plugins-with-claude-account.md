---
title: "让用户使用 Claude 账户注册并连接你的插件"
title_en: "Let users sign up and connect to your plugin with their Claude account"
date: 2026-12-16
source: https://claude.com/resources/articles/connect-plugins-with-claude-account
crawled: 2026-12-22
translated: 2026-12-23
---

# 让用户使用 Claude 账户注册并连接你的插件

> 原文：[Let users sign up and connect to your plugin with their Claude account](https://claude.com/resources/articles/connect-plugins-with-claude-account) · Claude 博客

从今天起，用户可以使用他们的 Claude 账户注册或登录受支持的插件。插件的作用是把 Claude 连接到各类应用和工具。当 Claude 在对话中推荐相关插件时——比如一个用于引用来源的科研数据库——新用户往往需要先注册一个账户。现在，他们可以直接用 Claude 账户创建一个，这让添加插件更容易，需要管理的登录凭证也更少。

![用 Claude 账户登录插件](https://assets.claude.com/351e749e390db86636d0175755defecfe2260e55.gif)

## 面向插件开发者：触达更多 Claude 用户

Claude 可以在用户正需要的那一刻向其推荐插件。如果用户对这个产品还很陌生，注册这一步往往是潜在新用户流失的地方。为了让这一步更简单，开发者现在可以在自己插件的 MCP 服务器端添加「使用 Claude 登录」选项。

这能帮助开发者：

- **获取新用户。** 让 Claude 用户更容易第一次试用产品，减少注册环节的流失。
- **让更多存量用户完成连接。** 已有插件账户的用户，可以用 Claude 账户与之关联。

除插件之外，开发者还可以在自己应用或网站的登录页上添加 Claude 登录选项。如果他们的客户使用 Claude Platform，开发者还可以让符合条件的组织[关联其计费](https://claude.com/resources/articles/linked-billing-on-claude-platform)。

「使用 Claude 登录」可以与 [auto-connect](https://claude.com/docs/connectors/building/enterprise-managed-auth)（自动连接）配合使用——后者允许 Team 和 Enterprise 管理员为组织内的所有人统一连接插件。两者都支持，能让个人和组织各自以更简单的方式完成连接，从而扩大插件的覆盖面。

## 面向 Claude 用户：少管理一些登录

无论是注册一款新应用还是连接一个插件，使用 Claude 登录都意味着少管理一套登录凭证。目前支持使用 Claude 登录的插件来自 Airtable、Apollo、Clerk、Consensus、Descript、Evernote、Harvest、HyperFrames、Lucid、monday.com、Netlify、Runway、Sentry、Supabase、Supermetrics、Vercel、vidIQ、Webflow、Wix、WordPress.com、Zapier 和 Zoho，HubSpot 和 Plaud 也即将加入。

![「使用 Claude 登录」已在受支持的插件上提供](https://assets.claude.com/6ceee4355c1b4931cfa1f454cb6d7041ee9f2efc.png)

## 开始使用

该测试版已在 Free、Pro、Max、Ultra 和 Team 套餐上开放。「使用 Claude 登录」仅用于创建账户和登录，不涉及 Claude 积分，也不消耗 Claude 套餐用量。

开发者若要添加「使用 Claude 登录」支持，可在 [Claude Console](https://platform.claude.com/customers/oauth-apps) 中创建应用，并按照[文档](https://platform.claude.com/docs/en/manage-claude/oauth-apps/sign-in-with-claude)中的步骤操作。
