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

![NRI](https://assets.claude.com/87eccb62a8552a148a3618d137e3bb04c424966c.svg)
> “Claude Managed Agents for Amazon Bedrock 让我们能在早已依赖的 AWS 控制之下运行先进的智能体平台，比如 IAM 角色、VPC 终端节点和终端节点策略。在我们的评估中，智能体运行在无互联网访问的封闭 VPC 中，带人工审批的异步业务流程在隔夜等待后也能正确恢复。对于数据所在位置和推理运行位置都至关重要的行业，我们预计这项服务将产生重大影响。”
> —— Yuki Kitamura，Nomura Research Institute AI 解决方案推进部总经理

![Ripple](https://assets.claude.com/e0009ab286325bc35ae6ddd45b44fa19d5ec17d1.svg)
> “在 Ripple，我们正在把 AI 智能体整合到工程工作流中，在保持对安全与审批的掌控的同时加速软件开发。借助 Claude Managed Agents for Amazon Bedrock，我们只用了几天时间，就从初始测试走到了运行定时发布和部署后审查智能体的阶段。”
> —— Zach Taylor，Ripple 高级 Staff 工程师

![KnowBe4](https://assets.claude.com/d98d8a4084320b27fa5effc6ba76939dac01c9bb.svg)
> “安全正是 KnowBe4 的立身之本，所以我们的智能体必须达到同样的标准。借助 Claude Managed Agents for Amazon Bedrock，智能体循环（agent loop）由 Amazon Bedrock 运营，而我们智能体的工具都留在自己的 AWS 账户里，一切都在我们已在使用的 IAM、VPC 和审计控制之下。在早期测试中，我们无需自行构建编排，就看到了软件工厂的可衡量改进。”
> —— Brandon Vicinus，KnowBe4 赋能工程高级总监

![Above ](https://assets.claude.com/559a15aa24a4c97b4f1fc1348eae6b4f9c86362e.svg)
> “我们只用了几天时间，就把 Discovery——我们要求最严苛的智能体之一——迁移到了 Claude Managed Agents for Amazon Bedrock 上。我们得以保留已在 AWS 上构建的所有工具，并在模型成本降低 41% 的同时保持了原有的准确率，而且每个会话都会在 AWS CloudTrail 中留下痕迹。”
> —— Amir Boldo，Above Security CPTO

## 为你的企业选择合适的部署选项

AWS 客户可以通过两种方式运行 Claude Managed Agents，区别在于由谁来运营服务、处理数据。

**Claude Managed Agents for Amazon Bedrock** 适合需要 AWS 担任数据处理方、或希望将推理保留在受支持地理区域内的企业。该服务由 AWS 运营。

**Claude Platform on AWS 上的 Claude Managed Agents** 适合想要完整 Claude Platform 的团队，新功能通常在发布当天即可使用。该服务由 Anthropic 运营并处理数据，访问和计费都通过你的 AWS 账户进行，用量计入你的 AWS 支出承诺。

**Claude Managed Agents 同样可以在原生 Claude Platform 上使用**，基础设施由 Anthropic 运行。你还可以通过自托管的 Claude Managed Agents 在自己的环境中运行智能体，该版本目前处于私测阶段。

## 开始使用

Claude Managed Agents 本身不收取额外费用。Claude 模型用量（包括智能体的用量）按现有 Amazon Bedrock 定价计费，智能体使用的 AWS 资源按各自现有定价计费，全部通过你的 AWS 账户结算。

想了解更多并部署你的第一个智能体，请阅读 [Claude Managed Agents 文档](https://platform.claude.com/docs/en/managed-agents/amazon-bedrock)或 [Amazon Bedrock 文档](https://docs.aws.amazon.com/bedrock/latest/userguide/claude-managed-agents-bedrock.html)。
