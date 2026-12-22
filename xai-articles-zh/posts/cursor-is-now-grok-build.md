---
title: "Cursor 现已更名为 Grok Build"
title_en: "Cursor is now Grok Build"
date: 2026-11-30
source: https://grok.com/news/cursor-is-now-grok-build
crawled: 2026-12-22
translated: 2026-12-22
---

# Cursor 现已更名为 Grok Build

> 原文：[Cursor is now Grok Build](https://grok.com/news/cursor-is-now-grok-build) · xAI

**SpaceXSI 与 Cursor 的编程产品统一归于 Grok Build 品牌。**

[![▶ 视频：Grok Build 发布影片](https://grok.com/grok-marketing-site/images/news/cursor-is-now-grok-build/launch-film-poster-e0e7b193.png)](https://media.x.ai/v1/website/grokbuild-launch-1d9d8257.mp4)

今天，我们将 SpaceXSI 与 Cursor 的 AI 编程产品统一到同一个名字之下：Grok Build。

Cursor 变为 Grok Build 桌面应用，性能得到提升，并新增了帮助团队协作的功能。Grok Build TUI 成为其配套的终端产品，现已内置 Cursor 的智能体 harness 和第三方模型。核心应用体验保持不变：IDE、你的智能体会话以及第三方模型都和以前一样运作。

今年 8 月，SpaceX 完成了对 Cursor 的收购，把 SpaceXSI 与 Cursor 两个团队合到一处。我们已经整合了产品和机器学习团队，作为一个团队，我们正在把品牌统一到 Grok 之下：

- **Grok：** 通用聊天助手
- **Grok Build：** 面向开发者和企业团队的编程应用
- **Grok Bot：** 面向通用知识工作的 AI 队友
- **Grok API：** 语音、图像等产品
- **Grok Origin：** 智能体优先的代码仓库

*插图*

## 全新的 Grok Build

在这次发布中，我们彻底重写了 Agents Window，这是在 Grok Build 中用智能体编程的主界面。新的 Agents Window 加载更快，内存占用更少，响应速度提升至 3 倍。

切换漫长的智能体对话过去需要多达几秒钟，现在则是瞬间完成。

为了实现这一点，我们对应用做了架构重构，把繁重的工作移到独立的工作线程中，让渲染器能够尽快响应用户操作。Agents Window 也不再构建于 IDE 的 VS Code 内部实现之上，而是从头设计，用于并行管理数十乃至数百个智能体。

网页版 Grok Build 现在也运行在与新 Agents Window 相同的基础之上，因此云智能体和 Projects 在浏览器中的体验与桌面端一样好。

这次重写本身就是用 Grok Build Projects 完成的。一支由工程师、产品经理和设计师组成的小团队在一个团队项目中协同工作，共享上下文，并在成员之间进行多智能体协调。重写在几周内完成，而最初计划的是几个月。

最近几周，我们还为 Grok Build 新增了许多功能，包括：

- **Projects，为多人协作重新构建。** 多名团队成员现在可以在共享空间中与智能体一起工作，共享上下文，交付复杂功能或迁移任务。
- **Apps。** 把你构建的东西部署为托管应用，并通过 URL 分享。
- **Agents SDK。** 在驱动 Grok Build 的同一套 harness 上构建你自己的智能体和应用。
- **Computer use，本地与云端皆可。** Grok Build 智能体可以在你的机器或云虚拟机上操作桌面应用并检查 UI 效果。
- **通过 SSH 运行的智能体**现在也能持续工作，即使合上了笔记本电脑。

*插图*

Grok Build 全新的 Agents Window 今天进入公开测试版，并将在未来几周内逐步扩大推送范围。

## Grok Build TUI

*插图*

终端是许多用智能体进行构建的开发者更喜欢工作的地方。新的 Grok Build TUI 保留了开发者喜爱的原版 Grok Build TUI 界面，底层运行的则是 Cursor 智能体 harness 的全新改进版本。从 Cursor CLI 过来的用户将获得一系列新能力，包括智能体之间的协调、工作流和记忆。

### 本次发布的新内容

- **第三方模型支持。** 直接在终端中使用来自 Anthropic、Google 的最新模型以及开放模型。
- **代码模式与工作流。** 自动拆分大型任务，在数百个智能体上并行运行，验证工作成果，并将结果汇总为一份报告。
- **动态记忆。** 智能体从你的会话中学习并把这些知识延续下去，因此每个会话都从上一个会话结束的地方开始。
- **智能体间消息传递。** 会话中的子智能体可以直接相互对话，相互协调、相互解除阻塞，你随时可以在任何层级介入并引导其中任何一个。
- **远程控制。** 在笔记本电脑上启动会话，然后通过 Grok Build 移动应用继续引导它。命令、文件编辑和测试仍然在你的机器上运行。

Grok Build TUI 可与其他编程 CLI 互操作。运行 `/import-claude` 一步导入你的 Claude Code 设置，包括权限、环境变量、MCP 服务器和 hooks。运行 `/resume-claude` 或 `/resume-codex` 可在 Grok Build 中接续你之前的 Claude Code 或 Codex 会话。

## 自 12 月 7 日起，用 @Build 替代 @Cursor

如果你目前在 Slack、GitHub、Linear、Jira 或其他应用中标记 `@Cursor`，请从 12 月 7 日起改用 `@Build`。调用 `agent` 的命令行和 API 自动化将按现有写法继续工作。

## 展望未来

全新的 Grok Build 是我们迄今构建的最完整、最强大的编程工具集，把最出色的智能体、桌面应用、终端界面和模型汇聚于一处。展望 2027 年，我们计划上线额外 10 GW 的算力，并发射我们的首颗 Starmind 卫星，让天基算力成为现实。这意味着，对于每一个用 Grok Build 进行构建的人来说，都会有更聪明的模型和更强大的智能体。

欢迎在桌面端或终端中试用全新的 Grok Build。欢迎参加我们 12 月 3 日的[工作坊](https://luma.com/n347hljj)了解更多。我们期待你的反馈。

试用全新的 Grok Build

[获取 Grok Build](https://grok.com/product/download#build)[阅读更新日志](https://grok.com/product/build/changelog)
