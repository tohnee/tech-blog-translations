---
title: "让 Claude Science 更易用、更易共享"
title_en: "Making Claude Science easier to use and share"
date: 2026-12-15
source: https://claude.com/resources/articles/claude-science-easier-to-use-and-share
crawled: 2026-12-22
translated: 2026-12-23
---

# 让 Claude Science 更易用、更易共享

> 原文：[Making Claude Science easier to use and share](https://claude.com/resources/articles/claude-science-easier-to-use-and-share) · Claude 博客

Claude Science 正从独立应用迁入网页端和桌面端的 Claude，其核心功能也随之而来。检索科学数据库，在你自己的计算集群上运行长达数小时的分析和 GPU 任务，把原始数据变成可复现的图表。每张图表都附带生成它的代码，你可以核对结果是如何得来的。

迁入 Claude 也让 [Claude Science](https://claude.com/product/claude-science) 更易使用。在 Team 和 Enterprise 套餐上，你现在可以共享自己的工作，让同事从你停下的地方接着做。无须安装单独的软件，而且完成设置后，你可以在另一台电脑或 Claude 移动应用上查看长时间运行的分析。

Claude Science 已被用于天体物理、化学和物理等领域：

- [天体物理](https://www.anthropic.com/research/the-missing-map-of-the-sky)：将各自只覆盖部分天区的巡天数据合并与校准，再预测其中约三分之一从未被观测过的区域，构建出首张全天紫外图。整个过程耗时数天，而人工处理需要数周。
- [化学](https://www.anthropic.com/research/Claude-accelerates-protein-design#claude-runs-the-analytical-chemistry-workflow)：在 25 分钟内处理并解读了一份常规质检样品的原始数据文件。其结果与实验室自己的处理结果吻合：纯度测得 96.4%，实验室测得 96.33%。
- [物理](https://www.anthropic.com/research/yes-claude-can-do-nine-loops)：仅凭一条简单的提示计算出九圈散射振幅，比此前的纪录多出一圈。结果由曾参与创造该纪录的一位物理学家验证。

我们会持续新增专为科学研究打造的能力。正如本月早些时候告知应用用户和管理员的那样，独立版 Claude Science 应用在 Pro、Max、Ultra 和 Team 套餐上将可用至 2026 年 12 月 16 日，在 Enterprise 套餐上将可用至 2027 年 1 月 8 日。

## 如何迁移现有工作

应用访问结束后，你在 Claude Science 应用中的工作不会被删除。这些工作保存在安装 Claude Science 应用的电脑或服务器上，而不是你的 Claude 账户里，因此 Anthropic 无法自动迁移。要把你的项目、对话、文件和项目记忆迁入 Claude，请在使用过该应用的电脑上访问 [claude.ai/move-claude-science](https://claude.ai/move-claude-science)。

- **Pro、Max 和 Ultra 套餐**：可以随时迁移你的工作。
- **Team 和 Enterprise 套餐**：可能需要管理员先允许你迁移工作。

如果你连接过实验室机器或集群，需要[重新设置](https://claude.com/docs/claude-science-in-claude/your-own-compute)它们。

## 可用性

Claude Science 目前为测试版，包含在付费套餐中，定价不变。

- **Pro、Max 和 Ultra 套餐**：在 [claude.ai/science](https://claude.ai/science) 开启。
- **Team 和 Enterprise 套餐**：Owner 可以在[组织设置](https://claude.ai/admin-settings/claude-science)中开启，管理员可能还需要允许连接你实验室的电脑。之后，成员可以在 [claude.ai/science](http://claude.ai/science) 开启。如果你的组织尚不可用，请参阅[我们的 FAQ](https://claude.com/docs/claude-science/migration-faq)。

**面向生命科学研究**

添加[生命科学插件](https://claude.com/docs/claude-science-in-claude/connectors-and-skills)，将 Claude 连接到 PubMed、UniProt 和 GEO 等数据库。开展生物学研究的组织还可以[申请](https://claude.com/form/life-sciences-verification-program)加入我们的 [Life Sciences Verification Program](https://www.anthropic.com/news/life-sciences-verification-program)（生命科学验证计划），该计划会调整 Claude 使用的防护措施，让这些团队可以开展范围更广的工作。
