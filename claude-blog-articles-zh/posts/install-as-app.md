---
title: "把 artifacts 变成 Mac 和 Windows 应用"
title_en: "Turn artifacts into Mac and Windows apps"
date: 2026-11-24
source: https://claude.com/resources/articles/install-as-app
crawled: 2026-12-22
translated: 2026-12-23
---

# 把 artifacts 变成 Mac 和 Windows 应用

> 原文：[Turn artifacts into Mac and Windows apps](https://claude.com/resources/articles/install-as-app) · Claude 博客

从今天起，你可以用 Claude artifacts 来创建、运行和分享桌面应用。「Install as app」（以应用形式安装）功能正在 Claude for Mac 和 Windows 上以 beta 逐步推出。

一个 artifact 安装为 Mac 或 Windows 应用后，会拥有自己的图标，并在自己的窗口中打开，而不是嵌在 Claude 里。你可以把它分享给别人；它要与你的计算机交互之前，需要先获得你的许可。允许多少，由你决定。

每个应用都可以使用 Claude 和你的连接器，并且在底层 artifact 被编辑后自动更新。这简化了知识工作者和开发者构建与维护应用的过程。应用向 Claude 发起的请求，计入你计划的用量限额。

artifacts 最初是一种可以分享的工作产出，比如一张图表或一个网页。现在人们把它们当作日常工作的工具，比如一个定期从日历和邮件拉取数据的会议准备页，或一个追踪当天待发货订单的看板。

如果一个工具是你工作所依赖的，它就应该像其他应用一样打开，并在需要你注意时提醒你。

## 安装后的应用能做什么

安装后的应用可以发送通知，或者把条目加到你的菜单栏或系统托盘。你为每个应用选择权限，Team 和 Enterprise 的管理员可以为整个组织开关应用权限和完全访问。

Anthropic 内部的人已经用这些做出了：

- [Wryneck](https://claude.ai/artifact/HPtmhTpoSdHmRKNCJEUsoS)，一个完整的分层图像编辑器
- [Phosphor](https://claude.ai/artifact/UtJhPrH24ejRTTWRtohwbx)，一个看起来像为电影片场打造的文件管理器
- [Sift](https://claude.ai/artifact/BDCr8b2L6rbJQXhsztAL2x)，设置文件夹规则并用 Claude 保持你的文件井井有条
- [Tern](https://claude.ai/artifact/7QjDeZEKPQUsDUCmFEjvyy)，一个终端，Claude 随侍在侧帮你讲解
- [Vitals](https://claude.ai/artifact/NSkw2jaPZdkdqkrVfswSGc)，一个窥探计算机性能的菜单栏和托盘应用

你可以在[这里](https://claude.ai/artifact/9j53nCVcrSdZyCHtxUZkWJ)看到我们一位工程师做的更多演示应用。

![用 artifacts 做出的演示应用的复古像素风桌面，Library 应用的菜单打开，另有四个应用窗口](https://assets.claude.com/b79fdaacb4bebc3752c9cf51eecf1304984e7278.png)

## 权限

权限分三级：

- **默认：**安装后的应用只能做它们在浏览器里也能做的事。
- **应用权限：**应用可以请求使用 Claude 能够严格管控的常见能力，比如创建置顶窗口、监听全局快捷键或发送通知。
- **完全计算机访问：**应用可以请求运行程序、读取、更改或删除你的文件，而无须每次询问。

你的许可只覆盖应用的当前版本，所以每次更新之后 Claude 都会再次询问，包括你自己的编辑在内。如果应用的一部分来自另一个网站，那部分内容的变化不会再征询你。

你只能给自己制作的应用、或者在 Team 和 Enterprise 上给组织内成员制作的应用授予完全访问。Anthropic 不会在安装前审查应用，所以只给你信任的应用完全访问。

## 开始使用

向 Claude 描述你的应用，先作为 artifact 试用，然后点击「Install as app」。你不需要打包或签名，它使用你的 Claude 账户，所以没有 API 密钥，也不需要单独登录。

Install as app 正在所有套餐以 beta 逐步推出。HIPAA 就绪组织和混合部署无法使用。它在 Team 套餐默认开启（完全访问关闭）。在 Enterprise 上默认关闭，直到 Owner 将其开启。打开应用需要联网并登录 Claude。部分 artifact 无法安装，包括 Claude Docs、Slides 和 Sheets。

更新 Claude for Mac 或 Windows，打开一个你每天都在用的 artifact，从 Share 菜单选择「Install as app」。
