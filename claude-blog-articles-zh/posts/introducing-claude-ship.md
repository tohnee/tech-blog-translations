---
title: "推出 Claude Ship"
title_en: "Introducing Claude Ship"
date: 2026-11-23
source: https://claude.com/resources/articles/introducing-claude-ship
crawled: 2026-12-22
translated: 2026-12-23
---

# 推出 Claude Ship

> 原文：[Introducing Claude Ship](https://claude.com/resources/articles/introducing-claude-ship) · Claude 博客

开过 pull request 的人都知道接下来会怎样。你已经开始做下一件事了，评审意见回来了。于是你停下，翻回旧代码，推一个修复，等评审再跑一轮，然后去找人批准。

这样运转有充分的理由。大多数团队希望每个变更都由人批准，而当每一行代码都由人来写时，这个要求跟得上节奏。但现在很多开发者是和智能体一起构建的。在 Claude Code 团队，[Claude 写了我们的大部分代码](https://claude.dev/blog/solving-code-review-at-anthropic/)，我们希望 PR 之后的每一步也能跑得这么快。

这就是我们构建 [Claude Ship](https://claude.com/product/claude-ship)的原因——今天以 beta 发布。它可以评审 PR、修复 PR，并根据各团队设定的策略决定什么已经可以合并。团队仍然控制它在哪里运行、哪些变更需要人。目标：以团队写代码的速度交付代码。

> 符合条件的 Claude Enterprise 组织可申领至少 10,000 美元的 Claude Ship 额度，须在申领后 30 天内使用。申领截止 2027 年 1 月 15 日。[条款适用。](https://support.claude.com/en/articles/17603594-free-code-review-promotional-credits-for-claude-enterprise)

### Claude Ship 如何工作：评审、修复、批准

Claude Ship 由已经正式发布的 [Code Review](https://claude.com/resources/articles/code-review-is-now-generally-available)，加上两个新的 beta 智能体 PR Steward 和 Claude Approvals 组成。三者合力把一个 pull request 送过评审、修复和批准决策，团队不必再手工管理每一步。

![Claude Ship 帮助团队评审 PR、修复 PR 并决定什么可以合并。Claude Ship 使用 AI，可能会遗漏 bug、安全漏洞或其他问题。](https://assets.claude.com/2a72b687af32e0d798bd2859b12576be1f607f13.png)

**Code Review** 从多个视角对照代码库，对 pull request 做深入评审。它收集发现、以对抗方式验证它们、分类整理，然后发到 PR 上。在 Claude Code 团队，Claude 的评审只是更广泛流程中的一层：6 月到 9 月，合并的 PR 数量[翻了一倍以上](https://claude.dev/blog/solving-code-review-at-anthropic/)，同时被回退的占比下降了 40% 以上。Code Review 给团队快速评审、清晰的发现，并为每个仓库提供 Quick、Standard、Deep 三档评审级别可选。

![Code Review 在 pull request 上发布发现的示例。](https://assets.claude.com/a30243fe61e4cc224ebfdcdb8d693b69c125b060.png)

**PR Steward** 努力让 PR 保持绿灯，但被刻意设计为不批准、不合并 pull request。它在 CI 检查失败、合并冲突以及来自 Code Review、其他评审工具或团队成员的评审意见处介入。每次 push 之后，它会评论说明自己改了什么、如何撤销。开发者可以评论 `@claude` 加一条指令来引导工作，或用 `@claude stop` 让它退后。

![PR Steward 在 pull request 上处理修复的示例。](https://assets.claude.com/c6832086d36407567641b1b4de4d705f79ef3fca.png)

接下来，**Claude Approvals** 执行一份由团队以文件形式写在仓库里的批准策略。如果策略允许，Claude 可以自行批准例行变更，也可以对特定场景要求更深的人工签核。它像一个更聪明的 CODEOWNERS 文件。团队可以让 Claude Approvals 在决策过程中考虑多种信号，包括 Code Review 的发现，或团队自己用自然语言编写的分类器。对大多数客户，我们建议先以仅观察模式启用，建立信心之后，再把分支保护配置为要求 Claude Approvals 的绿灯。

![Claude Approvals 策略文件的示例。](https://assets.claude.com/6beae6085c1dc6bb43a62e6acf1f5563a14f4238.png)![满足批准策略的 pull request 的示例。](https://assets.claude.com/635a1675ea125007f1d5f686db25959d8485d5fc.png)

## 两种上手方式

### 开发者：在 Claude Code 里 `/ship`

开发者可以用 Claude Code 的新命令 `/ship` 在自己的 pull request 上试用 Claude Ship。变更就绪后运行 `/ship`，Claude 推送代码、开出 PR、评审变更，并跟进反馈和失败的检查，帮助它达到可合并状态。什么可以合并，取决于开发者的权限和仓库的分支规则。

![在 Claude Code 中运行 /ship 的示例。](https://assets.claude.com/3b5fa6d188937030373792607c2cc73fc01e52b1.png)

### 管理员与工程负责人：一次一个仓库定好规则

为整个仓库开启 Claude Ship 后，它会在团队的 pull request 上自动开工，受团队控制的设置和批准策略约束。开发者不需要手动调用 `/ship` 命令。

- **管理员选择它在哪里运行。**管理员为每个仓库分别开启 Code Review 和 PR Steward。当接入的仓库的默认分支上出现策略文件时，Claude Approvals 随之启动，管理员也可以把它关掉。
- **每个仓库获得自己需要的设置。**管理员选择评审级别（Quick、Standard 或 Deep）、评审何时运行，并配置支出限额。
- **团队保留既有的工具。**Claude Ship 与现有的分支保护和必需检查协同工作。

节奏由团队来定。可以从一个仓库起步，选择评审级别和评审触发时机，设一个月度支出限额，并在信任它之前让批准策略跑在观察模式下。

### Claude Code 团队如何 ship

我们在自己的许多 pull request 上运行 Claude Ship。最大的变化之一，是谁能处理客户反馈。比如 Claude Code 团队的一位产品经理，现在可以读完一条反馈，和 Claude Tag 讨论想法和取舍，让它开一个 PR，然后转身去做下一件事，剩下的评审、修复和批准决策由 Claude Ship 接手。

最近，一位客户被我们的 Analytics API 文档搞糊涂了——文档暗示 Admin 密钥可以拉取 Pro 和 Team 的用量。这位 PM 问 Claude Tag 是否已有修复在进行，它开了一个。Code Review 没有发现阻塞项，一位文档评审者签了字，Claude Approvals 通过，修复当晚就合并了。

### 客户怎么说

![TELUS](https://assets.claude.com/2ad8e82eaffc6a4868da5f81e11d8b6878fbea89.svg)

> “我们遇到过很多这样的情况：Claude Code Review 在人类评审者看到 pull request 之前就发现了真实问题，PR Steward 则帮助贡献者修复了这些问题。我们的评审者本来就在用 Claude Code 跟上评审量，因此让 Code Review、PR Steward 和 Claude Approvals 在 pull request 打开时自动启动，让这一切变得更简单。我们仍然让人留在回路中，而人的时间如今花在真正需要它的变更上。”

Vatsal Bhatt, Director of Engineering

![Carvana](https://assets.claude.com/6d55e4e27973e13fce3e66d63ef5618d65cb12ae.svg)

> “在我们的试点中，PR Steward 正在帮助团队把更少的时间花在处理代码评审反馈上，把更多的时间花在构建上。我们可以按照团队自己的流程对它进行定制，包括它建议变更和整理反馈的方式。这种灵活性让它成为开发工作流中有用的一环。”

Alex Devkar, Senior Vice President, Engineering and Analytics

### 可用性

Claude Ship 在 Claude Team 和 Enterprise 套餐上可用，适用于 GitHub 上的仓库。Code Review 已[正式发布](https://claude.com/resources/articles/code-review-is-now-generally-available)，PR Steward 和 Claude Approvals 处于 beta 阶段。

Claude Ship 的用量按 token 计费，因此开启它可能给组织增加成本。金额取决于覆盖的 pull request 的数量与大小、评审级别、评审运行的频率，以及 PR Steward 做了多少工作。管理员可以为 Code Review 和 PR Steward 设置支出限额。Claude Approvals 没有基础费用，但策略中的分类器按其使用的 token 计费；如果策略用到了 Claude 的评审，则会触发一次计费的 Code Review，即使在观察模式下也是如此。运行 `/ship` 计入常规的 Claude Code 用量。

Claude Ship 不适用于启用了 Zero Data Retention、HIPAA 配置或客户自管加密密钥的组织。

### 开始使用

开发者可以更新 Claude Code，在下一次变更上运行 `/ship`。`/ship` 从今天起在 Claude Code 和桌面应用中陆续推出。

已在使用 Code Review 的团队，可以在某个仓库上添加 PR Steward，并添加一份以观察模式运行的批准策略。

初次接触 Code Review 的团队，可以阅读[设置指南](https://code.claude.com/docs/en/code-review-setup)，接入 GitHub 并开启第一个仓库。

在[文档](https://code.claude.com/docs/en/claude-ship)中了解更多。
