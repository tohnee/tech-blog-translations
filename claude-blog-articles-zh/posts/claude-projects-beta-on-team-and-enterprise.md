---
title: "Claude 项目功能现已在 Team 和 Enterprise 套餐开启测试"
title_en: "Claude projects now in beta on Team and Enterprise plans"
date: 2026-11-30
source: https://claude.com/resources/articles/claude-projects-beta-on-team-and-enterprise
crawled: 2026-12-22
translated: 2026-12-23
---

# Claude 项目功能现已在 Team 和 Enterprise 套餐开启测试

> 原文：[Claude projects now in beta on Team and Enterprise plans](https://claude.com/resources/articles/claude-projects-beta-on-team-and-enterprise) · Claude 博客

我们正在把[重新设计的项目（projects）体验](https://claude.com/resources/articles/projects-redesigned)带到 Team 和 Enterprise 套餐。每个项目为原本需要多个对话才能完成的工作——从研究、文档到代码——提供一个统一的对话。

有任何请求或修复需求，随时发给 Claude，它会各自归入独立的[线程](https://code.claude.com/docs/en/claude-projects)并并行处理。新工作建立在项目已知信息的基础上，因此你做过的决定会延续下去。哪些已完成、哪些需要你处理，在一处即可尽览。

Claude 项目可在网页端以及桌面和移动应用中使用，因此你可以在电脑或手机上引导任意线程。

![Claude 回应一个发布请求，在项目中启动三个线程](https://assets.claude.com/f25fb785329a24842bec1f32547c7ad9cb0f5f38.png)

## Team 和 Enterprise 成员会看到哪些变化

在此之前，项目只是把你的对话与文件、说明归拢在一起的文件夹，而且每个对话都要你自己发起。现在，每个新项目都有一个主对话，称为协调器（coordinator）：你在其中描述工作，Claude 通过创建线程来帮助管理和引导工作直至完成。

你可以在那个对话中跟进进度，也可以打开任意线程把控细节。每个新线程都从项目的说明起步，云端线程还会利用项目的记忆，因此它们已经知道你做过的决定，并且在你合上笔记本之后继续工作。每个新项目可以从 Chat 和 Code 两个标签页发起，且不与其他成员共享。

你现有的项目现在称为经典项目（classic projects），并且保持现状继续可用，成员仍可以创建它们，并在同一个列表中看到两种项目。

升级经典项目是可选的，而且只有创建它的成员才能操作；不过共享项目和某些其他项目无法升级，设有自定义数据保留的组织在发布时也无法升级。升级会将原项目归档，之后你可以恢复它，但在新项目中完成的工作不会迁回原项目。

## 项目能做什么

凡是原本要拆到多个对话里完成的工作，都适合放进一个项目。几种用法：

- **为发布做准备：**让 Claude 为一次发布做准备，它会在独立线程中分别构建发布页面、撰写支持 FAQ，并起草公告邮件。
- **挖掘工单中的规律：**上传一份工单导出文件，询问最常见的 10 种集成错误，Claude 会把结论写进项目，供后续线程在此基础上展开。
- **一次改遍所有代码库：**让 Claude 把每个服务都升级到新的 lint 配置，它会为每个代码库各运行一个线程，每个线程都有自己的 pull request。
- **完成一次迁移：**让 Claude 把一个应用从已弃用的库上迁走，它会把工作拆分成遵循项目说明的多个线程，而新出现的 bug 则进入同一个对话。

## 管理员可以控制什么

部分组织无法使用项目，包括采用 HIPAA 就绪配置、零数据保留（含 Claude Code）、客户管理加密密钥、某些自定义数据保留设置，或通过第三方提供商（如 Amazon Bedrock）访问的组织。

随着「项目协调器」设置逐步推出，Owners 可以在[组织设置 > Projects](https://claude.ai/admin-settings/projects) 中开启项目。

项目消耗套餐额度的速度比单个对话更快。用量按项目创建的位置计费（从 Chat 标签页创建按 Cowork 计，从 Code 标签页创建按 Claude Code 计），两种套餐的价格都不变。在 Enterprise 上，创建项目的成员可以为新项目添加项目标签（如成本代码），但有某些限制；11 月 30 日之后升级的项目会保留其标签。

## 开始使用

待 Owner 为你的组织[开启项目](https://claude.ai/admin-settings/projects)后，在网页端或 Claude 桌面/移动应用的侧边栏中打开 Projects，然后选择 New project（新建项目）。[Projects 文档](https://code.claude.com/docs/en/claude-projects)涵盖了设置与限制。
