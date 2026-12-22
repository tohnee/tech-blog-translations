---
title: "在 OpenAI 用 Codex 自动化重复性工作"
title_en: "Automating repetitive work at OpenAI with Codex"
date: 2026-08-25
source: https://developers.openai.com/blog/automating-repetitive-work-at-openai-with-codex/
crawled: 2026-12-22
translated: 2026-12-22
---

# 在 OpenAI 用 Codex 自动化重复性工作

> 原文：[Automating repetitive work at OpenAI with Codex](https://developers.openai.com/blog/automating-repetitive-work-at-openai-with-codex/) · OpenAI 开发者博客

我的软件工程师生涯，大部分时间都在做两件事：要么亲手摇曲柄——部署和运维软件，要么编写软件来替我摇这根曲柄。

我在 OpenAI 的第一份工作是在云基础设施团队，为应用团队搭建新的 Kubernetes 集群。我会花一周时间准备一批集群，处理私有连接、配额和 Terraform 的各种问题。这批集群刚就绪，我就开始下一批。

下一份工作在 API 团队，负责对我们最新的模型跑评估（evaluation）。我要解决评分器（grader）、配额、配置和 PyTorch 的种种问题。评估跑通、模型上线之后，我又开始张罗下一个模型。

现在我使用 Codex 来帮忙处理这些重复性工作。我仍然在构建软件——或者更准确地说，Codex 帮我构建——但我不再为每个任务单独造一套自动化，而是构建 [Runme](https://web.runme.dev/) 来：

- 收集并整理围绕一个工作流的上下文。
- 保持恰当的审阅与审批边界。
- 用此前运行学到的东西改进 Codex 之后的运行。

## 用 Codex 跑评估

在 OpenAI，我们发布新模型和新功能时会跑评估，以确认它们符合预期。要跑一次评估，我会创建一个 Runme 笔记本，写下简短的目标大纲：

```
# Goal: Run the evaluation against the current model

- Review a previous run to understand the workflow.
- Write a detailed plan in this notebook.
- Wait for me to review and approve the plan before beginning.
- Document the commands you run, their output, and how you interpret the results.
```

然后我让 Codex 把那个笔记本单元格当作它的目标：

```
Read the goal cell in the Runme notebook open in the browser. Treat it as the
goal, write your plan in the notebook, and wait for my approval before starting.
```

Codex 会阅读笔记本，并随着工作推进不断更新它。计划就绪后，我进行审阅，必要时加以修订。通常，我参与的价值在于帮 Codex 在备选方案之间做决断：用哪套评估系统、是否新开基础设施，还是现有资源就够用。

Codex 工作期间，我会盯进度——有时是在手机上——偶尔在它卡住时推一把。比如开发环境因配额耗尽而无法开通，我可能建议复用现有环境，或寻找另一个已获批准的选项。

最终产出的是一个笔记本，记录了完成这项任务所需的步骤，也包括走过的死胡同。收尾之前，我会和 Codex 一起把那些原本会湮没在对话里的决策固化下来：为什么选了这个方案、现在更偏好哪种做法、下次别人该换个什么方式做。

## 与 Codex 在笔记本上协作

[Runme](https://github.com/runmedev/web) 项目是一个开源 Web 应用，用于和 Codex 一起创建笔记本。和 Jupyter、Colab 一样，它支持 Markdown、代码单元格和 HTML，因此可以创建把指令、命令、结果、表格和图表组合在一起的文档。

笔记本可以直接保存到 Google Drive。这让与我共事的人能用熟悉的方式查找和分享产出的制品，而不必引入又一个文档仓库。

对每个笔记本，Runme 还会写一份名为 `*.index.md` 的伴随式 Markdown 索引。Google Drive 可以索引这个文件，让智能体在需要示例、运维上下文或此前某次运行结果时，更容易发现以往的笔记本。

智能体通过 [WebMCP](https://github.com/webmachinelearning/webmcp) 与 Runme 交互。应用加载时，它会[注册一组浏览器侧工具](https://github.com/runmedev/web/blob/4a74e79efa18d78d63930112818b560bb10a0bb3/app/src/components/WebMcp/WebMcpToolRegistrationHost.tsx#L65)，智能体可以用它们来：

- 阅读使用 Runme 及其笔记本的说明。
- 运行有界的 JavaScript 程序来读取或更新笔记本内容。
- 阅读应用的文档。

这个架构很重要，因为 Runme 是一个以静态网站形式提供的客户端应用。如果仅为暴露一个传统 MCP 端点而加一台服务器，会引入额外的基础设施与运维复杂度，还会改变笔记本数据的处理位置。WebMCP 让应用直接从浏览器暴露自身的能力。

## 收集并整理有用的上下文

每跑一次评估，我都有机会把这项工作是如何完成的记录下来，让下一次运行更轻松。随着工作流改进，它产出更有用的上下文；这些上下文反过来又帮助 Codex 更有效地处理任务的下一个版本。

很多本可以帮助智能体的信息其实已经存在于日常工作之中，只是散落在终端历史、Slack、运行手册、文档和仪表盘里。难点不在于证明文档有用，而在于让文档的创建便宜到可以与工作同步、随手完成。

Runme 把意图、行动、决策和结果放进同一份制品。[持久化的目标](https://developers.openai.com/codex/long-running-work)让 Codex 专注于任务，[自动审批审阅](https://developers.openai.com/codex/sandboxing/auto-review)则能在不改变现有权限边界的前提下审阅符合条件的操作。

什么时候计划算就绪、什么时候重大抉择需要人的判断，仍然由我决定。Codex 负责重复性的执行，并把过程记录得比我亲自动笔更详尽。由于产出的笔记本易于分享，这些实用知识不必再困在某一个人的聊天记录里。

## 找回我的心跳

我职业生涯的相当一部分时间，都花在寻找那些能让难伺候的机器照我意思办事的咒语上。云基础设施和 Kubernetes 本应让软件的部署与运维更轻松，结果我们还得到了一个铺开的工具生态，[CNCF landscape](https://landscape.cncf.io/) 对此刻画得入木三分。解决一个问题常常催生一个新问题：选择、学习并运维解决它所需的那些工具。

对我来说，Codex 的吸引力在于：它能帮忙处理那些重复性的运维工作，同时让我继续参与真正重要的决策。

但愿我能找回一些这样的心跳——把它们花在陪狗玩上。
