---
title: "用 Daybreak 让网络防御力量规模化"
title_en: "Scaling cyber defenders with Daybreak"
date: 2026-08-21
source: https://developers.openai.com/blog/scaling-cyber-defenders-with-daybreak/
crawled: 2026-12-22
translated: 2026-12-22
---

# 用 Daybreak 让网络防御力量规模化

> 原文：[Scaling cyber defenders with Daybreak](https://developers.openai.com/blog/scaling-cyber-defenders-with-daybreak/) · OpenAI 开发者博客

当你在安全积压工作里发现一个疑似问题之后，还需要判断它是否影响你的软件、收集证据，并落下一个安全的修复。随着代码、告警和漏洞报告不断涌来，这件事越来越难。

我们最近为这条流程增加了更多配合 ChatGPT、Codex Security 和开源 Codex Security CLI 工作的方式。你可以在合并之前评审一个 pull request、调查一个仓库或既有的漏洞积压，并把周期性检查加入 CI。这些能力属于 [OpenAI Daybreak](https://openai.com/daybreak/)——它为获批准的防御人员把模型、安全工具、负责任的访问和安全生态汇聚在一起。

在[此前公布的结果](https://openai.com/index/daybreak-securing-the-world/)中，Codex Security Cloud 已在超过 30,000 个代码库中分析了超过 3,000 万次提交。下面我会讲讲我会如何选择切入点、收集证据、评审修复，同时保持访问范围受控、由人对重要决策负责。

请根据你的组织、用例、风险状况和数据处理实践调整这些工作流。为你的环境选择合适的配置、防护措施和部署方式。

## 从 ChatGPT 里的一次调查开始

如果你手头已经有一段日志摘录、一份安全通告或一条事件时间线，[ChatGPT](https://chatgpt.com/) 是着手推理的好地方。可以尝试的几件事：

- 调查一段可疑日志，指出还缺少哪些证据。
- 总结一份漏洞通告，并梳理它对你系统的可能影响。
- 还原事件时间线，或起草一条检测规则。
- 为新功能准备威胁模型，并比较各种修复方案。
- 把一个技术发现转化为面向工程团队或管理层的指引。

核对底层的证据，遵循你组织的数据处理政策，再决定采取哪些行动。当你需要检查一个仓库、pull request、安全积压或建议的补丁时，请使用 [Codex Security](https://developers.openai.com/codex/security)。

## 在代码合并之前评审安全问题

[Codex Security Review](https://developers.openai.com/codex/security/security-review) 把聚焦的安全分析带进 GitHub pull request，所以当你本来就在那里评审一次改动时，它是很自然的起点。工作区获得访问权限并连上仓库之后，评论以下内容即可请求评审：

```
@codex security review
```

如果这契合你团队的工作流，可以在 pull request 打开时、每次推送之后、或既有的 Codex 代码评审运行时[配置自动评审](https://developers.openai.com/codex/security/security-review#configure-security-review)。仓库威胁模型或其他安全指引在这里是很有用的上下文：它能帮助评审考虑到你应用的资产、信任边界和假设。

Codex 会综合考量 pull request 的 diff 和相关的仓库上下文。关联 Codex 任务的**安全报告（Security Report）**包含严重程度、支撑证据、攻击路径、验证细节和修复指引。注意报告的阈值设置：发布到 GitHub 的发现会继承 pull request 的可见性。

一次 pull request 评审把发现与证据及建议修复连接起来。
示意界面。

Codex Security Review 面向 ChatGPT Enterprise、Business、Edu 和 Pro 账户提供。

## 用 Codex Security 调查一个仓库

当问题超出单个 pull request 的范围时，[Codex Security 插件](https://developers.openai.com/codex/security/plugin)可以评估整个仓库、某个组件、分支、提交或本地改动。做首次评估或例行评审时，我会从[标准扫描](https://developers.openai.com/codex/security/plugin/scans)开始。对关键系统或限定的目录，当更广泛、反复的分析值得投入更多时间和算力时，[深度扫描](https://developers.openai.com/codex/security/plugin/deep-scans)更合适。

[Security workbench](https://developers.openai.com/codex/security/plugin/workbench) 在 Codex 桌面体验中把扫描、发现和仓库汇聚在一起。接受一个发现之前，先看它的源证据、严重程度、置信度、攻击路径和覆盖范围。你还可以跨多次运行比较发现，并把已接受的发现推进到建议补丁。

启动扫描之前，先选择仓库、范围和威胁模型。
示意界面。

[近期的 workbench 更新](https://developers.openai.com/codex/security/plugin/changelog)会显示实时的扫描阶段、已审阅文件、活动 worker、耗时和实测 token 用量。被中断的深度扫描可以恢复执行而不必重复已完成的工作，可复用的摘要也降低了开销。

## 让重要仓库保持持续评审

如果某个仓库需要持续关注，可从插件市场安装 **Daybreak Defense Factory（预览版）**并[连接你的 GitHub 仓库](https://developers.openai.com/codex/security/setup)。选择 **Repository** 做一次性的扫描，或选择 **Commit changes** 做持续监控。选一个 Codex 云环境，然后在插件中查看扫描进度和发现。

在可行的情况下，疑似问题会在隔离环境中得到验证。审阅代码摘录、调用路径、复现输出和修复指引。随着架构和优先级的变化保持[威胁模型](https://developers.openai.com/codex/security/threat-model)更新，并在发起 pull request 之前检查建议的补丁。

Daybreak Defense Factory 以研究预览版提供。对较大的仓库，一次扫描可能耗时数小时。启用提交监控之后，Codex 会继续评审新提交；你可以在仓库的 **Monitoring settings** 中更改历史窗口和威胁模型。

## 把既有告警变成可执行的队列

你可能已经有大量待调查的发现。如果你的团队有静态分析结果、依赖告警、漏洞赏金报告、安全通告或工单，你可以针对当前仓库[分诊（triage）这份积压](https://developers.openai.com/codex/security/plugin/triage-backlog)，而不必再启动一次扫描。

Codex Security 可以处理 SARIF 报告、GitHub code-scanning 和 Dependabot 发现、安全通告、Jira 或 Linear 工单，以及其他漏洞报告。它会审查每条主张，追踪相关的输入和代码路径，检查既有的管控措施，并说明证据是支持采取行动、提示问题不适用，还是需要进一步审查。

这些证据帮你把注意力集中到真正影响你在用软件的问题上。我会让既有扫描器继续在场：Codex Security 以仓库级的调查和酌情的额外验证来补充确定性扫描。

## 从可信发现走向已验证的修复

一旦某个发现看起来可信，下一个问题就是你能否安全地修复它。对已接受的发现，可以[让 Codex Security 准备修复](https://developers.openai.com/codex/security/plugin/fix-findings)。在安全且可行的情况下，它可以复现问题、生成聚焦的补丁，并提供证据表明该改动解决了原始问题。

可行时，工作流会添加一个修复前失败、修复后通过的回归测试。如果无法安全地创建可靠的测试，它会记录哪些内容仍未得到验证。

既有发现经过有据可依的分诊、经审阅的补丁和回归验证。
示意界面。

是否应用改动，仍然由工程师决定。检查发现和建议的 diff，决定是否应用，并验证结果。你也可以[导出发现和报告](https://developers.openai.com/codex/security/plugin/export-findings)，或在明确批准之后把它们路由进既有的工单管理流程。

## 把安全检查嵌入既有工具

如果你更愿意从终端、CI 流水线或内部工具出发，开源的 [Codex Security CLI](https://developers.openai.com/codex/security/cli) 和 [TypeScript SDK](https://developers.openai.com/codex/security/sdk) 支持这些工作流。[`@openai/codex-security` 包](https://github.com/openai/codex-security)是公开的，但运行扫描需要 Codex Security 访问权限。

第一次运行，请按照 [CLI 前置条件和登录步骤](https://developers.openai.com/codex/security/cli)操作，然后从你拥有或有权评估的仓库启动扫描：

```
npx @openai/codex-security login
npx @openai/codex-security scan .
```

扫描之前，请查看[本地扫描权限](https://developers.openai.com/codex/security/cli/reference#local-scan-permissions)。本地扫描使用你操作系统的权限，不会暂停等待批准。请从环境中移除无关的凭据，并把结果保存在私密位置：报告可能包含源代码摘录和漏洞细节。

本地工作流好用之后，可以用 [GitHub Actions 或 GitLab CI/CD 检查](https://developers.openai.com/codex/security/cli/ci)把它变成可重复的。你可以评审 pull request 或 merge request、导出 SARIF、留存安全证据，并可选择在发现达到选定严重程度阈值时让检查失败。如果你在构建自己的应用，TypeScript SDK 暴露了扫描、进度上报、取消和成本控制能力。

仓库分析、验证、人工审阅的修复和 CI 检查构成一条工作流。
示意界面。

## 扫描多个仓库和大型代码库

当同一套评审需要覆盖一个仓库组合时，CLI 的[批量扫描工作流](https://developers.openai.com/codex/security/cli/bulk-scans)是顺理成章的下一步。你可以从已授权的 GitHub 账户或组织发现仓库，也可以准备一份 [CSV 清单](https://developers.openai.com/codex/security/cli/bulk-scans#create-a-repository-csv)，包含仓库 URL 或本地路径、固定的修订版本、可选的范围，以及每个目标的标准或深度扫描模式。

准备好清单之后，在一个位于仓库之外的私有输出目录里发起一轮扫描活动（campaign）：

```
npx @openai/codex-security bulk-scan repositories.csv \
  --output-dir /path/outside/repositories/security-portfolio \
  --workers 4 --max-attempts 3
```

扫描活动会按仓库分别保留进度和结果。你可以恢复被中断的工作，调整并发和重试，提供共享的架构文档或安全策略，并留存发现、覆盖范围和可移植的 SARIF 结果。支持的模型、推理力度（reasoning effort）、扫描深度和预估成本上限，让你决定每个目标值得投入多少分析。请把预估成本上限当作估计值，而不是硬性支出上限。

对大型 monorepo，我会把首次扫描限定在你拥有的服务、包或其他有意义的安全边界内。先做标准扫描，再对敏感服务或复杂组件有选择地使用深度扫描。对已连接的 GitHub 仓库，Daybreak Defense Factory 可以评审选定的提交历史窗口，并继续评审新提交。

把首轮扫描活动作为基线。更新威胁模型，在既有系统中跟踪发现，并验证经审阅的修复，让这个过程可重复。

## 与你已在用的安全生态协作

Codex Security 与既有扫描器、漏洞管理系统、工单跟踪器、服务提供商和开源项目并肩工作。你可以导入既有发现、导出可移植的结果，并把审阅后的问题路由回这些流程。

通过 OpenAI Daybreak，我们还与安全组织、研究人员、开源维护者和[合作伙伴](https://openai.com/daybreak/partners/)协作，让模型辅助防御出现在更多工具和服务中。高级网络能力的访问仅限于从事授权工作的获批准用户，并配有与活动相称的保障措施。

## 让访问权限和保障与工作相称

大多数防御性工作从通用模型和 Codex Security 就能开始。对获批准的网络防御人员，[Daybreak Blue](https://developers.openai.com/codex/cyber-safety) 支持漏洞分诊、恶意软件分析、检测工程、安全调查和补丁验证等授权工作。Daybreak Red 面向更窄的一组专门授权活动，包括高级漏洞研究、受控的漏洞利用验证和红队演练。它需要单独的批准和保障措施。

请参照[当前的模型与 Trusted Access 指引](https://developers.openai.com/codex/cyber-safety)选择合适的服务，并确认你的身份、工作区或 API 组织、模型和产品界面均已获批准。访问批准不会替你配置环境。请界定范围内的系统和操作，酌情使用最小权限和隔离执行，并对重要决策保留人工审阅。

## 选择起点

如果你在决定先试什么，我会从你团队手头已有工作的地方开始：

- 打开 [ChatGPT](https://chatgpt.com/) 做初步调查。
- [安装 Codex Security 插件](https://developers.openai.com/codex/security/plugin)，评估仓库或分诊既有积压。
- [配置 Codex Security Review](https://developers.openai.com/codex/security/security-review)，在合并之前检查 pull request。
- [把仓库连接到 Daybreak Defense Factory](https://developers.openai.com/codex/security/setup)，进行持续分析。
- [探索 CLI](https://developers.openai.com/codex/security/cli) 和 [TypeScript SDK](https://developers.openai.com/codex/security/sdk)，把检查加入既有工具。
- 查看 [Trusted Access for Cyber](https://developers.openai.com/codex/cyber-safety#trusted-access-for-cyber) 和 [OpenAI Daybreak](https://openai.com/daybreak/)，从事高级的授权工作。

无论你尝试哪条工作流，都要确认风险是否真实存在、检视证据、评审建议的改动，并验证修复。
