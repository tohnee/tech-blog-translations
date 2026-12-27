# Claude Code 技术博客中文翻译（Anthropic Engineering Blog）

## 说明

英文归档由 HTML 转为 Markdown，保留图片与链接。

- **范围**：Anthropic 工程博客（Engineering 团队）的全部文章——2026-09-11 建库时为 2024-09 至 2026-05 的 25 篇；2026-12-27 补收工程博客迁址到 `/research/` 后检测器漏检的 5 篇（最新至 2026-11-25）。内容覆盖 Claude Code 最佳实践、沙箱与自动模式、权限体系、上下文工程、工具设计与 MCP、Agent Skills、长时运行智能体执行框架、多智能体系统、评估方法（evals）、事故复盘等。其中《上下文检索》《Desktop Extensions》等少数篇目并非 Claude Code 专属，为保持全量收录一并译出。2026-09-14 起，与安全工程同类的 Anthropic News 文章（对齐与安全实践、企业防护）也纳入收录。
- **claude-code-best-practices**：原博客 URL 现重定向至 code.claude.com/docs/en/best-practices（官方现行版本），本档按该页面存档；原 2025-04 博客版本因 Wayback Machine 在当前网络环境不可达而未采用，frontmatter 的 `note` 字段有记录。
- **翻译原则**：全文翻译不缩写；代码块、命令、图片 URL、链接 URL 原样保留；术语全文统一（见规范文件术语表）。
- **原文链接**：每篇译文开头的引用行均带原文 URL，可点击对照阅读。

首批 25 篇完成于 2026-09-11；2026-09-14 增补 2 篇 Anthropic News 安全工程类文章。

## 去重说明

`claude-code-sandboxing` 与 Claude 博客的 `beyond-permission-prompts-making-claude-code-more-secure-and-autonomous` 是同一篇文章；本目录为规范来源，Claude 博客侧已标 alias。

<!-- BEGIN GENERATED INDEX -->

> 原文归档 **52** 份 · 中文 **52** 份 · 待译 **0** 份 · [翻译规范](../TRANSLATION_GUIDE_CLAUDECODE.md) · [原文目录](../claudecode-articles)

## 归档目录

| 日期 | 标题 | 归档入口 | 状态 |
|---|---|---|---|
| 2026-12-21 | 为 AI 自我改进试行「限速」 | [中文](piloting-a-speed-limit.md) · [原文归档](../claudecode-articles/piloting-a-speed-limit.md) · [出处](<https://www.anthropic.com/news/piloting-a-speed-limit>) | 译文 |
| 2026-12-21 | 更新 Claude 的宪法 | [中文](updating-claudes-constitution.md) · [原文归档](../claudecode-articles/updating-claudes-constitution.md) · [出处](<https://www.anthropic.com/news/updating-claudes-constitution>) | 译文 |
| 2026-12-18 | 扩展我们在 AI 研究上的保障措施 | [中文](expanding-safeguards-ai-research.md) · [原文归档](../claudecode-articles/expanding-safeguards-ai-research.md) · [出处](<https://www.anthropic.com/news/expanding-safeguards-ai-research>) | 译文 |
| 2026-12-16 | 与 Arm 共同推进模型硬件标准 | [中文](model-hardware-standard-arm.md) · [原文归档](../claudecode-articles/model-hardware-standard-arm.md) · [出处](<https://www.anthropic.com/news/model-hardware-standard-arm>) | 译文 |
| 2026-12-15 | 打击在俄罗斯对乌克兰战争欺骗性招聘行动中对 Claude 的使用 | [中文](disrupting-deceptive-recruitment-russia.md) · [原文归档](../claudecode-articles/disrupting-deceptive-recruitment-russia.md) · [出处](<https://www.anthropic.com/news/disrupting-deceptive-recruitment-russia>) | 译文 |
| 2026-12-15 | 在前沿 AI 公司中嵌入独立评估者的政策原则 | [中文](policy-principles-embedded-evaluators.md) · [原文归档](../claudecode-articles/policy-principles-embedded-evaluators.md) · [出处](<https://www.anthropic.com/news/policy-principles-embedded-evaluators>) | 译文 |
| 2026-12-10 | 更新八月风险报告中的对齐与 AI 研发风险评估 | [中文](risk-report-updates.md) · [原文归档](../claudecode-articles/risk-report-updates.md) · [出处](<https://www.anthropic.com/news/risk-report-updates>) | 译文 |
| 2026-12-05 | Anthropic 与 OpenAI 关于近期密码学进展的联合声明 | [中文](joint-statement-cryptography.md) · [原文归档](../claudecode-articles/joint-statement-cryptography.md) · [出处](<https://www.anthropic.com/news/joint-statement-cryptography>) | 译文 |
| 2026-12-02 | 关于向后量子密码学过渡的联合声明 | [中文](joint-statement-post-quantum-cryptography.md) · [原文归档](../claudecode-articles/joint-statement-post-quantum-cryptography.md) · [出处](<https://www.anthropic.com/news/joint-statement-post-quantum-cryptography>) | 译文 |
| 2026-11-25 | 将 Messages API 迁移到 Rust | [中文](migrating-api-to-rust.md) · [原文归档](../claudecode-articles/migrating-api-to-rust.md) · [出处](<https://www.anthropic.com/research/migrating-api-to-rust>) | 译文 |
| 2026-11-20 | Anthropic 宣布首次公开募股交割完成，承销商全额行使购买额外股份的期权，同步进行的私募配售亦告完成 | [中文](ipo-close.md) · [原文归档](../claudecode-articles/ipo-close.md) · [出处](<https://www.anthropic.com/news/ipo-close>) | 译文 |
| 2026-11-18 | Anthropic 确定首次公开募股发行价 | [中文](anthropic-prices-initial-public-offering.md) · [原文归档](../claudecode-articles/anthropic-prices-initial-public-offering.md) · [出处](<https://www.anthropic.com/news/anthropic-prices-initial-public-offering>) | 译文 |
| 2026-11-13 | 构建扎实的安全评估 | [中文](building-strong-safety-evaluations.md) · [原文归档](../claudecode-articles/building-strong-safety-evaluations.md) · [出处](<https://www.anthropic.com/research/building-strong-safety-evaluations>) | 译文 |
| 2026-11-10 | Anthropic 启动拟议首次公开募股的路演 | [中文](roadshow-launch.md) · [原文归档](../claudecode-articles/roadshow-launch.md) · [出处](<https://www.anthropic.com/news/roadshow-launch>) | 译文 |
| 2026-11-06 | 智能体记忆的组成部分 | [中文](components-of-agent-memory.md) · [原文归档](../claudecode-articles/components-of-agent-memory.md) · [出处](<https://www.anthropic.com/research/components-of-agent-memory>) | 译文 |
| 2026-10-27 | 拓展与美国总务管理局（GSA）的合作，将 Claude 带给各级政府 | [中文](expanding-partnership-gsa.md) · [原文归档](../claudecode-articles/expanding-partnership-gsa.md) · [出处](<https://www.anthropic.com/news/expanding-partnership-gsa>) | 译文 |
| 2026-10-26 | Anthropic 向美国证券交易委员会提交 S-1 文件，启动拟议首次公开募股 | [中文](s1-sec.md) · [原文归档](../claudecode-articles/s1-sec.md) · [出处](<https://www.anthropic.com/news/s1-sec>) | 译文 |
| 2026-10-22 | Agent Skills 捐赠给 Agentic AI 基金会 | [中文](donating-agent-skills-to-the-agentic-ai-foundation.md) · [原文归档](../claudecode-articles/donating-agent-skills-to-the-agentic-ai-foundation.md) · [出处](<https://www.anthropic.com/news/donating-agent-skills-to-the-agentic-ai-foundation>) | 译文 |
| 2026-10-15 | 关于独立评估者的最新进展 | [中文](an-update-on-independent-evaluators.md) · [原文归档](../claudecode-articles/an-update-on-independent-evaluators.md) · [出处](<https://www.anthropic.com/news/an-update-on-independent-evaluators>) | 译文 |
| 2026-10-13 | 在 Anthropic 重新设计版本控制 | [中文](redesigning-source-control.md) · [原文归档](../claudecode-articles/redesigning-source-control.md) · [出处](<https://www.anthropic.com/research/redesigning-source-control>) | 译文 |
| 2026-10-12 | 强化针对蒸馏攻击的防御 | [中文](distillation-defenses.md) · [原文归档](../claudecode-articles/distillation-defenses.md) · [出处](<https://www.anthropic.com/news/distillation-defenses>) | 译文 |
| 2026-10-08 | 2026 Usage Policy 更新 | [中文](2026-usage-policy-update.md) · [原文归档](../claudecode-articles/2026-usage-policy-update.md) · [出处](<https://www.anthropic.com/news/2026-usage-policy-update>) | 译文 |
| 2026-09-23 | Claude 发现具有类 CRISPR 重复序列的新型酶系统 | [中文](claude-discovers-novel-enzyme-system.md) · [原文归档](../claudecode-articles/claude-discovers-novel-enzyme-system.md) · [出处](<https://www.anthropic.com/news/claude-discovers-novel-enzyme-system>) | 译文 |
| 2026-09-18 | 与 Accenture 合作开展嵌入式评估 | [中文](accenture-embedded-evaluation.md) · [原文归档](../claudecode-articles/accenture-embedded-evaluation.md) · [出处](<https://www.anthropic.com/news/accenture-embedded-evaluation>) | 译文 |
| 2026-09-10 | 改进我们的对齐与安全工作 | [中文](improving-alignment-security-efforts.md) · [原文归档](../claudecode-articles/improving-alignment-security-efforts.md) · [出处](<https://www.anthropic.com/news/improving-alignment-security-efforts>) | 译文 |
| 2026-09-01 | 与我们的客户共同开发 Enterprise Frontier Safeguards | [中文](enterprise-frontier-safeguards.md) · [原文归档](../claudecode-articles/enterprise-frontier-safeguards.md) · [出处](<https://www.anthropic.com/news/enterprise-frontier-safeguards>) | 译文 |
| 2026-05-25 | 我们如何在各产品中约束 Claude | [中文](how-we-contain-claude.md) · [原文归档](../claudecode-articles/how-we-contain-claude.md) · [出处](<https://www.anthropic.com/engineering/how-we-contain-claude>) | 译文 |
| 2026-04-23 | 关于近期 Claude Code 质量报告的更新 | [中文](april-23-postmortem.md) · [原文归档](../claudecode-articles/april-23-postmortem.md) · [出处](<https://www.anthropic.com/engineering/april-23-postmortem>) | 译文 |
| 2026-04-08 | Managed Agents 的规模化之道：把大脑与双手解耦 | [中文](managed-agents.md) · [原文归档](../claudecode-articles/managed-agents.md) · [出处](<https://www.anthropic.com/engineering/managed-agents>) | 译文 |
| 2026-03-25 | 我们如何构建 Claude Code 自动模式：一种更安全的免提示方式 | [中文](claude-code-auto-mode.md) · [原文归档](../claudecode-articles/claude-code-auto-mode.md) · [出处](<https://www.anthropic.com/engineering/claude-code-auto-mode>) | 译文 |
| 2026-03-24 | 面向长时运行应用开发的执行框架设计 | [中文](harness-design-long-running-apps.md) · [原文归档](../claudecode-articles/harness-design-long-running-apps.md) · [出处](<https://www.anthropic.com/engineering/harness-design-long-running-apps>) | 译文 |
| 2026-03-06 | Claude Opus 4.6 在 BrowseComp 上的评估觉察现象 | [中文](eval-awareness-browsecomp.md) · [原文归档](../claudecode-articles/eval-awareness-browsecomp.md) · [出处](<https://www.anthropic.com/engineering/eval-awareness-browsecomp>) | 译文 |
| 2026-02-05 | 用一支并行 Claude 团队构建 C 编译器 | [中文](building-c-compiler.md) · [原文归档](../claudecode-articles/building-c-compiler.md) · [出处](<https://www.anthropic.com/engineering/building-c-compiler>) | 译文 |
| 2026-02-05 | 量化智能体编码评估中的基础设施噪声 | [中文](infrastructure-noise.md) · [原文归档](../claudecode-articles/infrastructure-noise.md) · [出处](<https://www.anthropic.com/engineering/infrastructure-noise>) | 译文 |
| 2026-01-21 | 设计抗 AI 的技术评估 | [中文](AI-resistant-technical-evaluations.md) · [原文归档](../claudecode-articles/AI-resistant-technical-evaluations.md) · [出处](<https://www.anthropic.com/engineering/AI-resistant-technical-evaluations>) | 译文 |
| 2026-01-09 | 解密 AI 智能体评估（evals） | [中文](demystifying-evals-for-ai-agents.md) · [原文归档](../claudecode-articles/demystifying-evals-for-ai-agents.md) · [出处](<https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents>) | 译文 |
| 2025-11-26 | 面向长时运行智能体的高效执行框架 | [中文](effective-harnesses-for-long-running-agents.md) · [原文归档](../claudecode-articles/effective-harnesses-for-long-running-agents.md) · [出处](<https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents>) | 译文 |
| 2025-11-24 | Claude 开发者平台高级工具使用功能发布 | [中文](advanced-tool-use.md) · [原文归档](../claudecode-articles/advanced-tool-use.md) · [出处](<https://www.anthropic.com/engineering/advanced-tool-use>) | 译文 |
| 2025-11-04 | 用 MCP 做代码执行：构建更高效的智能体 | [中文](code-execution-with-mcp.md) · [原文归档](../claudecode-articles/code-execution-with-mcp.md) · [出处](<https://www.anthropic.com/engineering/code-execution-with-mcp>) | 译文 |
| 2025-10-20 | 超越权限提示：让 Claude Code 更安全、更自主 | [中文](claude-code-sandboxing.md) · [原文归档](../claudecode-articles/claude-code-sandboxing.md) · [出处](<https://www.anthropic.com/engineering/claude-code-sandboxing>) | 译文 |
| 2025-10-16 | 用 Agent Skills 把智能体武装到现实世界 | [中文](equipping-agents-for-the-real-world-with-agent-skills.md) · [原文归档](../claudecode-articles/equipping-agents-for-the-real-world-with-agent-skills.md) · [出处](<https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills>) | 译文 |
| 2025-09-29 | 面向 AI 智能体的高效上下文工程 | [中文](effective-context-engineering-for-ai-agents.md) · [原文归档](../claudecode-articles/effective-context-engineering-for-ai-agents.md) · [出处](<https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents>) | 译文 |
| 2025-09-17 | 三次近期事故的复盘 | [中文](a-postmortem-of-three-recent-issues.md) · [原文归档](../claudecode-articles/a-postmortem-of-three-recent-issues.md) · [出处](<https://www.anthropic.com/engineering/a-postmortem-of-three-recent-issues>) | 译文 |
| 2025-09-11 | 为智能体编写高效工具——用智能体来写 | [中文](writing-tools-for-agents.md) · [原文归档](../claudecode-articles/writing-tools-for-agents.md) · [出处](<https://www.anthropic.com/engineering/writing-tools-for-agents>) | 译文 |
| 2025-06-26 | Desktop Extensions：为 Claude Desktop 带来一键安装 MCP 服务器 | [中文](desktop-extensions.md) · [原文归档](../claudecode-articles/desktop-extensions.md) · [出处](<https://www.anthropic.com/engineering/desktop-extensions>) | 译文 |
| 2025-06-18 | 基于可信虚拟机的保密推理 | [中文](confidential-inference-trusted-vms.md) · [原文归档](../claudecode-articles/confidential-inference-trusted-vms.md) · [出处](<https://www.anthropic.com/research/confidential-inference-trusted-vms>) | 译文 |
| 2025-06-13 | 我们如何构建多智能体研究系统 | [中文](multi-agent-research-system.md) · [原文归档](../claudecode-articles/multi-agent-research-system.md) · [出处](<https://www.anthropic.com/engineering/multi-agent-research-system>) | 译文 |
| 2025-04-18 | Claude Code：智能体编码最佳实践 | [中文](claude-code-best-practices.md) · [原文归档](../claudecode-articles/claude-code-best-practices.md) · [出处](<https://www.anthropic.com/engineering/claude-code-best-practices>) | 译文 |
| 2025-03-20 | 「think」工具：让 Claude 在复杂工具使用场景中停下来思考 | [中文](claude-think-tool.md) · [原文归档](../claudecode-articles/claude-think-tool.md) · [出处](<https://www.anthropic.com/engineering/claude-think-tool>) | 译文 |
| 2025-01-06 | 用 Claude 3.5 Sonnet 刷新 SWE-bench Verified 纪录 | [中文](swe-bench-sonnet.md) · [原文归档](../claudecode-articles/swe-bench-sonnet.md) · [出处](<https://www.anthropic.com/engineering/swe-bench-sonnet>) | 译文 |
| 2024-12-19 | 构建高效智能体 | [中文](building-effective-agents.md) · [原文归档](../claudecode-articles/building-effective-agents.md) · [出处](<https://www.anthropic.com/engineering/building-effective-agents>) | 译文 |
| 2024-09-19 | 上下文检索（Contextual Retrieval）介绍 | [中文](contextual-retrieval.md) · [原文归档](../claudecode-articles/contextual-retrieval.md) · [出处](<https://www.anthropic.com/engineering/contextual-retrieval>) | 译文 |

<!-- END GENERATED INDEX -->
