---
title: "Claude Tag 现已在 Slack 正式发布"
title_en: "Claude Tag is now generally available in Slack"
date: 2026-12-08
source: https://claude.com/resources/articles/claude-tag-generally-available-in-slack
crawled: 2026-12-22
translated: 2026-12-23
---

# Claude Tag 现已在 Slack 正式发布

> 原文：[Claude Tag is now generally available in Slack](https://claude.com/resources/articles/claude-tag-generally-available-in-slack) · Claude 博客

![Mila 在 Slack 中请 @Claude 总结本周反馈，Claude 回复了一份已完成的清单](https://assets.claude.com/2d4ad15aee741526041fa24df17a825b7e721d37.png)

Claude Tag 现已在 Slack 正式发布，你可以在话题中标记 **@Claude**，把工作交给它——就在你团队日常聊天的地方。

当你把 Claude 邀请到某个频道后，它能理解对话和话题，因此无须任何人解释更大的背景，它就能加入讨论或接手工作。Claude 像团队的另一名成员一样参与，并随着新消息不断调整，因此你的团队可以共同引导它，它也可以接续别人留下的工作。

如今，100 多个国家的 20,000 多个组织每周都在使用 Claude Tag。自 6 月首次发布[测试版](https://www.anthropic.com/news/introducing-claude-tag)以来，我们为它新增了多项功能和管理控制。用户可以让 Claude 在处理自己的请求时使用他们的[个人连接器](https://claude.com/docs/claude-tag/concepts/personal-connectors)，还可以把它加入群组私信。管理员现在可以在 [Slack Connect 频道](https://claude.com/changelog/claude-tag-slack-connect)中开启 Claude Tag。在 Enterprise 上，管理员还获得了委派管理功能，以及测试版的 [Claude Tag API](https://claude.com/changelog/claude-tag-api)，用于管理 Claude Tag 及其访问权限。

## 团队在话题中完成什么

Claude 会根据频道的近期消息、它的记忆以及你团队给出的指示，来决定何时介入。它为每个频道记录可供成员纠正的笔记，随着时间推移积累起对你团队工作方式的了解，并据此判断是否[在未被标记时主动加入](https://claude.com/changelog/claude-tag-reads-the-channel)。若要关闭这一行为，可将频道设置为「仅在被 @提及时」（Only when @-mentioned）。

通过与它交谈给出具体指示，Claude 还能承担更多你组织独有的行为和角色。连接了 GitHub 的工程团队可以报告一个 bug，然后[收到一份草稿 pull request](https://claude.com/resources/articles/claude-tag-guide-for-startups)。连接了 Snowflake 之类数据仓库后，频道里的任何人都能用自然语言提出数据问题并[得到查询语句和图表](https://claude.com/resources/articles/self-service-data-analytics-in-slack-how-anthropic-deploys-claude-tag-for-ad-hoc-questions)——我们自己的团队就是这样用的。

![Theo 在 Slack 中向 @Claude 询问每周注册数，Claude 回复了一张连续四周上涨的柱状图](https://assets.claude.com/c1d6c7c8e49ddc9d0a9ed0dd6c574e5eeb8608fd.png)

许多团队已把 Claude 设为分诊和调查值班告警、bug 报告和支持请求的第一响应者。它的事件调查约有五分之四，是在没有任何人标记它的情况下主动展开的。

一旦你[把它设置为监视你的告警](https://claude.com/docs/claude-tag/admins/setup-oncall)，Claude 就能用你已连接的工具展开调查，而且接到告警后通常不到一分钟就会回复。

“我们的团队正在用 Claude Tag 打通从 Slack 中的生产告警，到调查、pull request、人工审核直至最终解决的完整链路。”Carvana 工程与分析高级副总裁 Alex Devkar 表示。在其零售科学频道中，告警量[下降了 56%](https://claude.com/customers/carvana)，因为 Claude 帮助团队解决反复出现的根本原因，而不是一遍遍清除同样的告警。

当 Anthropic 我们自己的一个新服务上大约 44 个测试停止运行时，Claude [追踪到当天早上开启的一个功能开关](https://claude.com/resources/articles/ai-ci-cd-on-call)，并确认团队回滚该开关后，错误率已回到基线。

## 以可控、可见的方式推行

![访问分配表，为 #eng-oncall 和 #incidents 授予只读监控权限](https://assets.claude.com/22fa64d14946379153dbc4b5f754024ee181830a.png)

Claude 起初对自己的外部系统没有任何访问权限，由管理员选择每个新增连接器共享给哪些频道。在连接器标签页上为某项服务保存的第一份凭据，会在整个 Slack 范围内生效。每个成员也可以连接自己的账户（如日历、网盘或 CRM），让 Claude 为他们做更多事。Claude 可以设置成在频道中使用[它自己的服务账户](https://claude.com/resources/articles/agent-identity-access-model)，这些账户会显示在每个工具的审计日志中；它使用成员个人连接器所做的任何操作，都会记录在该成员名下。

由 Anthropic 托管的频道会话运行在沙箱中，管理员添加的凭据不会进入沙箱。默认情况下，Claude 可以搜索它未加入的公开频道。Owner 可以限制这一搜索权限，且搜索不包含私有频道。

在 Owner [加以限制](https://claude.com/docs/claude-tag/admins/restrict-access)之前，配对工作区中的任何人都可以标记 Claude；它在访客频道和 Slack Connect 频道中默认保持关闭，直到管理员开启。频道中的权限检查器还可以标记或阻止 Claude 即将执行的操作。

将 Claude 加入 Slack 不收取按席位的费用；频道和群组私信中的工作，在可用的情况下按[支出限额](https://claude.ai/admin-settings/usage/claude-tag)之内的用量计费。从已连接账户发起的一对一私信，则计入该用户的席位，不受这些限额约束。

![对照组织范围限额与单频道限额的支出情况，#eng-oncall 已接近其限额](https://assets.claude.com/b0c88c2a4f09b887f90cd69a92c7134ae23e1919.png)

## 开始使用

Claude Tag 适用于 Team 和 Enterprise 套餐。Owner 通过[配对工作区并设置支出限额](https://claude.ai/admin-settings/claude-tag)，来完成 Claude Tag 的设置并开启。Team 套餐需要先购买使用额度。

使用零数据保留、客户管理加密密钥，或 Claude Code 与 Cowork 的 HIPAA 配置的组织，无法使用 Claude Tag，它也不支持数据驻留。它不在 BAA 覆盖范围内，因此仅适用于不涉及受保护健康信息（PHI）的工作。详情见[帮助中心](https://support.claude.com/en/articles/15594475-what-is-claude-tag)和[安全与数据文档](https://claude.com/docs/claude-tag/concepts/security-and-data)。

从一个繁忙的分诊或值班频道开始：把 Claude 加进去，在下一次请求时标记它。
