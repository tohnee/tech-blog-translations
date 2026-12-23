---
title: "Amazon Bedrock 上的 Claude Managed Agents"
title_en: "Claude Managed Agents for Amazon Bedrock"
date: 2026-12-02
source: https://claude.com/resources/articles/claude-managed-agents-for-amazon-bedrock
crawled: 2026-12-22
translated: 2026-12-23
---

# Amazon Bedrock 上的 Claude Managed Agents

> 原文：[Claude Managed Agents for Amazon Bedrock](https://claude.com/resources/articles/claude-managed-agents-for-amazon-bedrock) · Claude 博客

Claude Managed Agents for Amazon Bedrock 现已进入公共预览。Bedrock 客户可以构建自主智能体，其基础设施和数据处理由 AWS 管理。

此次发布为 AWS 客户提供了除 [Claude Platform on AWS](https://platform.claude.com/docs/en/build-with-claude/claude-platform-on-aws) 之外，使用 Claude Managed Agents 进行构建的又一种方式。

## 在 Amazon Bedrock 上用 Claude 构建智能体

[Claude Managed Agents](https://claude.com/resources/articles/claude-managed-agents) 是一套可组合的 API，用于大规模构建和部署智能体，自带让长期运行的智能体进入生产环境所需的执行框架（harness）、安全控制和基础设施。该执行框架针对 Claude 调优，因此工具调用、上下文处理和重试都与模型的行为方式相匹配。Amazon Bedrock 上的团队现在可以在他们已在使用的治理和基础设施之下，使用 Claude Managed Agents 进行构建。

### Bedrock 治理

Claude Managed Agents for Amazon Bedrock 由 AWS 运营。你的提示、输出、智能体记忆和会话历史都留在 AWS 之内，智能体用来运行代码的工具和环境则保留在你自己的 AWS 账户中。安全和合规团队可以通过他们惯常的 Bedrock 审查与策略来治理智能体。静态加密、IAM 策略和 CloudTrail 均包含在内。

### AWS 基础设施

Claude Managed Agents for Amazon Bedrock 继承了你的团队如今赖以构建的同类 AWS 基础组件，使他们能够把智能体加入现有工作流：

- 智能体工具在你自己 AWS 账户的 AgentCore Runtime 沙箱中运行，每个会话一个容器。
- 智能体可以使用从你的 Amazon S3 存储桶挂载的文件，并通过 AgentCore Gateway 访问 MCP 工具和内部系统——该网关保管凭据，并应用你定义的 IAM 角色。

## Claude Managed Agents for Amazon Bedrock 的使用场景

Claude Managed Agents 非常适合跨越众多系统、长期运行的复杂工作。

开发者可以构建智能体来：

- 用新语言重写代码库、重构逻辑或替换过时的 API，让遗留系统现代化。
- 管理事件、修补漏洞并编写检测规则，以防范威胁。
- 运行实验、分析结果并反复迭代直至达到目标，从而加速研究。
- 在审计时收集证据、测试控制措施，并报告需要修复的问题。

虽然 Claude Managed Agents for Amazon Bedrock 可以服务于任何行业，但公共部门团队尤其会发现它行之有效：让智能体承担诸如准备待人工审核的福利案例、文档处理或 IT 现代化等任务，而且全部处于他们已在使用的 AWS 安全控制之下。

早期访问客户包括 Above Security、Ripple、Nomura Research Institute 和 KnowBe4，他们一直在构建和测试处理复杂、长期运行工作（包括带审批步骤的任务）的智能体。
