---
title: "Claude for Microsoft 365 再进一步"
title_en: "Advancing Claude for Microsoft 365"
date: 2026-12-16
source: https://claude.com/resources/articles/claude-for-microsoft-365-enterprise
crawled: 2026-12-22
translated: 2026-12-23
---

# Claude for Microsoft 365 再进一步

> 原文：[Advancing Claude for Microsoft 365](https://claude.com/resources/articles/claude-for-microsoft-365-enterprise) · Claude 博客

[Claude for Outlook](https://marketplace.microsoft.com/en-us/product/WA200010724?tab=Overview) 现已在所有付费套餐上正式发布，与 [Claude for Excel、PowerPoint 和 Word](https://marketplace.microsoft.com/en-us/product/WA200010725) 汇合。

我们还重新设计了 Word 中的红线修订（redlining），并改进了 Claude 在 PowerPoint 中制作幻灯片的方式。

### Outlook、Word 和 PowerPoint 的新功能

**Outlook 中的邮件与会议。**Claude 帮你跟进未读邮件并起草回复。借助这次更新，当某封草稿不符合你的写作风格时——比如过于正式或太长——你可以告诉它，并把这条反馈保存下来，用于今后的邮件草稿。我们还新增了对重复会议的支持。

**Word 中的红线修订。**我们希望让 Claude 的编辑更容易跟进，尤其是对于处理合同的法律团队。它的修订（tracked changes）现在集中列在一处，供你逐一接受或拒绝。还新增了一个扩展侧边栏，在聊天旁边显示这些编辑，方便你就其中任何一处提问。

![显示修订记录的截图](https://assets.claude.com/5e911ef188dcd5372ad34a3fab6a625252e2e868.png)

Claude 现在把所有修订集中列在一处，并在聊天旁的扩展侧边栏中显示编辑内容。此截图使用演示信息生成，仅作示意。

**PowerPoint 中的幻灯片制作。**Claude 现在更擅长遵循你公司的模板，并选择适合你数据的图表。它还可以同时处理多张幻灯片，用最先构建的那张作为整套幻灯片的风格基准。

![显示 Claude 在 PowerPoint 中工作的截图](https://assets.claude.com/64fc467f059229331bce9025e993c389d5c23b60.png)

一张示意截图，展示 Claude 正在制作 PowerPoint 幻灯片。

> “在内部评估中，Claude for PowerPoint 的进步显而易见，视觉工艺和基础格式都有提升。我们的顾问也看到了这一点，反馈称它对版式的理解明显改善，幻灯片更接近可直接交付的水平。”
> —— Abhirath Sharma，Bain & Company TSG 产品管理经理

> “在 PwC，我们的团队在他们每天赖以工作的 Microsoft 365 工具中使用 Claude for PowerPoint，提升了我们把复杂分析转化为清晰、有说服力的客户故事的水准。我们的员工把精力集中在客户认可高价值的地方：检验思路、打磨洞察、塑形建议。每份交付物在到达客户手中之前，仍会经过人工审核。这就是我们以信任扩展 AI 的方式。”
> —— Sanjay Subramanian，PwC US Anthropic 联盟负责人兼 Principal

### 面向安全团队的控制措施

在 Enterprise 套餐上，你的安全团队可以通过 [Compliance API](https://support.claude.com/en/articles/13015708-access-the-compliance-api) 审查加载项会话，或将活动流式传输到你自己的 [OpenTelemetry collector](https://support.claude.com/en/articles/14447276-configure-a-custom-opentelemetry-collector-for-office-agents)。他们还可以使用客户管理的密钥对加载项数据加密。如果你使用 [Microsoft Purview](https://claude.com/resources/articles/microsoft-purview-sensitivity-labels)，可以选择哪些敏感度标签禁止 Claude 访问。

### 开始使用

管理员可以从 Microsoft 365 管理中心安装这些加载项。[Excel、PowerPoint 和 Word](https://marketplace.microsoft.com/en-us/product/WA200010725) 是一个上架条目，[Outlook](https://marketplace.microsoft.com/en-us/product/WA200010724?tab=Overview) 是另一个。如需规划推行的帮助，请[联系销售](https://claude.com/contact-sales)。

通过 Amazon Bedrock、Google Cloud Vertex AI、Microsoft Foundry 或自有网关运行 Claude 的客户，现在可以通过 [Enterprise Admin Console](https://claude.com/docs/office-agents/admin-console)（测试版）管理这些加载项。
