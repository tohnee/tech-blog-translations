---
title: "Grok Build 企业版更新：Windows 虚拟机、自定义 RBAC 等"
title_en: "Grok Build enterprise updates: Windows VMs, custom RBAC, and more"
date: 2026-12-16
source: https://grok.com/news/grok-build-enterprise-updates
crawled: 2026-12-22
translated: 2026-12-22
---

# Grok Build 企业版更新：Windows 虚拟机、自定义 RBAC 等

> 原文：[Grok Build enterprise updates: Windows VMs, custom RBAC, and more](https://grok.com/news/grok-build-enterprise-updates) · xAI

**Grok Build 12 月更新一览**

最新发布的 Grok Build 新增了多项关键的企业功能，帮助团队在 Windows 上运行云智能体、让凭据远离智能体虚拟机，并为每位团队成员自定义角色：

- **Windows 云智能体测试版：** 启动运行在 Windows 虚拟机上的智能体
- **声明式环境：** 以代码形式定义环境
- **增量构建：** 更快的环境构建，无需从零开始
- **团队基础配置：** 为你的团队或组织一次性设置共享的基础安装脚本
- **HTTP 密钥：** 防止智能体直接看到凭据
- **智能体设置：** 通过向智能体提问来更改设置
- **Project API：** 从工单、CI 或内部工具以编程方式启动 Project
- **自定义 RBAC 角色：** 创建带有自定义权限集的角色

所有功能即日起可用，其中 Windows 云智能体以测试版发布。

[立即试用](https://grok.com/build)

## 在 Windows 上运行云智能体

云智能体是使用 Grok Build 最强大的方式之一，也是我们自己的工程师如今默认的工作方式。在此之前，它们只能在 Linux 上运行。从今天起，云智能体也可以[在 Windows 上运行](https://docs.grok.com/build/agents-window/cloud-agent/windows)，每个智能体都拥有自己的 Windows 虚拟机，因此可以构建和测试 .NET Framework 服务与 Windows 桌面应用。

[▶ 视频：一个 Grok Build 云智能体在自己的 Windows 虚拟机上工作](https://media.x.ai/v1/website/grokbuild_windowsvm_1-fb2dcc93.mp4)

当你分配一项任务时，智能体可以构建你的应用、运行你的测试套件，并通过计算机操作（computer use）在自己的机器上验证 UI。你可以让多个 Windows 智能体并行处理不同的功能和 bug 修复。你可以在智能体运行时设置操作系统，也可以在云环境中设置。

## 以代码形式定义环境

此前，Grok Build 把环境保存为磁盘状态的虚拟机快照，这让人看不清装了什么，也很难追踪更新。现在，借助[声明式环境](https://docs.grok.com/build/agents-window/cloud-agent/setup)，你可以直接在 `.cursor/environment.json` 中声明系统配置和依赖。

```
{
  "baseInstall": "sudo apt-get update && sudo apt-get install -y build-essential",
  "install": "pnpm install --frozen-lockfile",
  "start": "pnpm dev"
}
```

像审查其他代码一样，在拉取请求中审查环境变更。现有的云环境可以继续工作，无需迁移，你也可以随时使用 `/env-setup` 技能把某个环境迁移过去。

## 让环境构建更快

为了让云环境与新的提交保持同步，Grok Build 会在后台重建它们。如果每次构建都从零开始，就要重复完整的克隆、系统配置和依赖安装。借助[增量构建](https://docs.grok.com/build/agents-window/cloud-agent/builds/incremental)，Grok Build 会从上一次成功的构建继续，拉取新的提交，并且只重新运行 `install`，不再重复 `baseInstall`。在我们自己的内部环境中，增量构建比完整构建最快快了 7 倍。

## 整个组织共用一份基础配置

基础配置是由团队或组织为其所有环境一次性设置的共享基础安装脚本。在[控制面板](https://docs.grok.com/build/agents-window/cloud-agent/base-configuration)中设置好安装脚本，每个环境都会自动继承这一基线。

*插图：控制面板的「基础配置」区域：团队基础配置和组织基础配置，各自带有一个「管理」按钮。*

## 在不暴露凭据的情况下使用云智能体

你的云智能体常常需要密钥才能调用外部或内部服务，但把真实凭据放到虚拟机上有泄露的风险。密钥注入的做法是给智能体一个占位符，从而让凭据不落到智能体机器上。你现在可以通过 [HTTP 密钥](https://docs.grok.com/build/agents-window/cloud-agent/http-secrets)来配置这项功能。

*插图：云智能体虚拟机中只有云智能体和一个占位符令牌。出口代理把占位符换成真实令牌，并检查其主机白名单：对于白名单中的主机，会注入真实令牌；对于其他任何主机，则不会注入。*

当请求离开虚拟机时，出口代理会把占位符换成真实凭据，并且只把它发送到你配置的主机。你的真实凭据永远不会出现在日志、提交中，也不会出现在发往白名单之外主机的请求里。

## 通过向智能体提问来更改设置

现在你无需在控制面板的菜单和设置里翻找，而是可以直接在 Grok Build 中与智能体对话，让它替你更改设置。只需在聊天中让你的智能体更新某项团队设置，它就会以内联方式提出变更，供你审查。

*插图：网页版 Grok Build 的聊天界面：一位管理员让智能体为 Jordan 设置每月 1,500 美元的支出上限，并关闭个人 API 密钥的创建。智能体在一张卡片中列出每项设置变更前后的值，该卡片 3 分钟后过期，上面有「取消」和「批准」按钮。*

[智能体设置](https://docs.grok.com/build/agents-window/account/teams/agentic-settings)的更新始终需要管理员批准。每一项已应用的变更都会连同批准人一起记入你的审计日志。隐私模式（Privacy Mode）和网络出口等敏感控制项仍然不对智能体开放。

## 通过 API 使用 Project

开发者采用 Project 后，吞吐量提升了 50-75%。Project 把一个强大的协调智能体与共享上下文结合起来，帮你交付最复杂的软件构想。借助 [Project API](https://docs.grok.com/build/agents-window/cloud-agent/api/endpoints)，你现在可以通过编程方式配置和管理 Project。

```
curl -X POST https://api.cursor.com/v1/projects \
  -H "Authorization: Bearer $GROK_BUILD_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": {"text": "Migrate our web app to the new design system"},
    "repos": [{"url": "https://github.com/your-org/web-app"}]
  }'
```

从一张工单、一次 CI 失败或一个内部工作流触发 Project，智能体会拆分工作，你的同事则可以全程跟进。

## 为每种角色自定义 RBAC

你现在可以自定义 Grok Build 的访问控制，不再局限于管理员和成员。在团队或组织层面，通过基于角色的访问控制（RBAC）创建[自定义角色](https://docs.grok.com/build/agents-window/enterprise/custom-roles)。从一个内置角色（例如管理员角色）出发，精确选择要授予或移除哪些权限，比如管理云智能体或云智能体环境，然后在控制面板中、通过 API 或以 CSV 批量分配该角色。

*插图：控制面板成员页面上的「创建角色」对话框，已滚动到权限部分：选中了团队级别，角色的起始模板选择了「无」，在「范围」下，「查看分析」已勾选，「查看成员用量」未勾选，这是七个已选项之一。*

## 开始使用

这些更新今天起在所有付费计划上可用，其中 Windows 云智能体处于测试版，macOS 虚拟机即将推出。请更新到最新版本的 Grok Build 进行试用，并[阅读我们的文档](https://docs.grok.com/build/)了解更多。
