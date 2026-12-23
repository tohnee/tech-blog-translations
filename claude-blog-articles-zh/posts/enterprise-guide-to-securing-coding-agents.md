---
title: "企业编程智能体安全指南"
title_en: "The enterprise guide to securing coding agents"
date: 2026-11-23
source: https://claude.com/resources/articles/enterprise-guide-to-securing-coding-agents
crawled: 2026-12-22
translated: 2026-12-23
---

# 企业编程智能体安全指南

> 原文：[The enterprise guide to securing coding agents](https://claude.com/resources/articles/enterprise-guide-to-securing-coding-agents) · Claude 博客

## 快速交付与安全兼顾

在你的组织里，编程智能体很可能已经在写代码、开 pull request 了。对许多领先企业来说，它们已经在评审、测试乃至合并这些代码。

例如，[Salesforce](https://www.salesforce.com/news/stories/how-engineering-became-agentic/)¹ 在工程组织全面标准化使用 Claude Code 之后[报告](https://www.salesforce.com/news/stories/how-engineering-became-agentic/)：

79%

Salesforce 每位开发者合并的 pull request 增幅

5%

Salesforce 事故总量降幅

随着智能体承担的工作越来越多，技术与安全负责人必须通过分层控制——比如受检的权限和有边界的运行环境——来缓解提示注入、权限滥用等风险。

前两章聚焦风险界定：讨论每家 AI 提供商都应满足的要求，以及需要缓解的四类智能体风险。

接下来三章聚焦风险约束：介绍你可以随 Claude Code 部署的各层防御，以及如何集中管理和强制执行这些控制。

本指南旨在提供一套实用的智能体安全框架，让组织拥有大规模有效运行智能体的信心与信任。

![防御一个 AI 智能体的组成部分示意图：对输入的外部检查、处于带硬性上限环境中的概率性模型、以及对输出动作的外部检查。](https://assets.claude.com/6e6e1d5218174690c704d9ddebd647dabd6c2f9b.png)

防御一个 AI 智能体的组成部分：模型、模型周围的环境，以及对输入与输出的外部检查。

配套指南

### 本指南与 AI 原生 SDLC 实战手册的关系

本指南有一位同伴。《[AI 原生 SDLC 实战手册](https://claude.com/resources/articles/the-ai-native-sdlc-playbook)》讲的是如何围绕智能体重构软件开发，从规划到维护逐阶段展开；本指南讲的是这项工作之下的安全控制。

读手册，决定智能体在你的生命周期中居于何处；读本指南，决定它们到达那里之后被允许做什么。

[阅读《AI 原生 SDLC 实战手册》](https://claude.com/resources/articles/the-ai-native-sdlc-playbook)

*本指南面向使用 Claude Team 和 Enterprise 套餐的组织。如果你通过 AWS、Google Cloud 或 Microsoft Azure 等云提供商使用 Claude，相同的原则和本地控制同样适用。*

## 01 为智能体安全设定标准

每个编程智能体都要回答的六个问题 · 把 SaaS 要求套用到你的 AI 提供商

![](https://assets.claude.com/12c9aca44d78efd023bb5d03ab3cc795f6b47688.jpg?w=168&q=75&fm=webp&fit=max)

> "在智能体 AI 的时代，CISO 的职责不是做到零风险。我们的工作是让智能体风险变得可理解、有边界。这样，我们才能有意识地接受自己管得住的部分，让业务按我们的条件推进，而不是绕开我们。"

> —— [Jason Clinton](https://claude.com/resources/articles/ciso-guide-to-agentic-ai)，Anthropic 副 CISO

### 每个编程智能体都要回答的六个问题

以下是领导者在评估编程智能体、验证其是否企业就绪时可以提出的六个问题。

| 要问的问题 | 为什么重要 | 好的回答 | 差的回答 |
| --- | --- | --- | --- |
| **模型在该拒绝时会拒绝吗？** | 模型是对有害请求的第一道检查，能降低不良行为发生的概率。 | 拒绝能力训练进模型权重，并公布拒绝率。 | 「我们的系统提示要求模型拒绝。」 |
| **动作在运行前会在模型之外被自动检查吗？** | 外部检查能抓住模型被欺骗或判断失准的情况。 | 对命令做静态分析，并有独立的评估模型；提示注入探针。 | 「这个模型能力很强。」 |
| **影响范围是否被环境限定？** | 这限定了事故的严重度，也就限定了风险。 | 管理员可强制启用、可设为失败即阻断（fail closed）的内核级沙箱，或每个会话一个独立 VM；网络层的出站白名单。 | 「我们指示过智能体不要离开工作目录。」 |
| **策略能否集中锁定？** | 设定个人无法撤销的最低标准。 | 托管设置，内含本地用户无法覆盖的硬拒绝（hard-deny）规则。 | 「每位开发者各自的配置文件，加一份靠自觉遵守的策略文档。」 |
| **智能体写的代码安全吗？** | 代码量在成倍增长，检查若不随之扩展，漏洞就会跟着上线。 | 自动化安全审查，高风险改动由人工批准。 | 「模型受过安全编码训练。」 |
| **你能还原一次事故吗？** | 出于合规；也为了持续改进安全。 | 会话[遥测数据导出](https://code.claude.com/docs/en/monitoring-usage)、[审计 API](https://platform.claude.com/docs/en/manage-claude/compliance-api)（Enterprise），并如实列明已知缺口。 | 「日志可应要求提供。」 |

### 把 SaaS 要求套用到你的 AI 提供商

你已经有一份 SaaS 提供商检查清单，涵盖单点登录、基于角色的访问控制、数据处理条款和审计日志等控制项。对 AI 提供商也要用类似的标准来要求。以 Claude Code 为例，它通过以下方式满足这些安全期望：

- **单点登录与基于角色的访问控制**（Enterprise），按你管理其他企业工具的同一套方式管理。
- 依据我们的商业条款，**我们不会用代码或提示训练生成式模型**，除非你的组织主动选择与我们共享这些数据。
- **Enterprise Frontier Safeguards（分阶段推出）**将零数据保留的隐私性与检测高能力模型滥用的前沿防护相结合。数据可以用你自己的密钥加密，并在你控制的存储中保留有限一段时间。[了解更多](https://www.anthropic.com/news/enterprise-frontier-safeguards)。
- Enterprise 套餐上，应用 HIPAA 配置后，**BAA** 覆盖本地模式下的 Claude Code CLI 和桌面应用的 Code 标签页。
- 云平台上的**加密选项**：Amazon Bedrock 上的 AWS KMS 客户管理密钥、Google Cloud 的 CMEK，或 Microsoft Foundry 的 Hosted on Azure 选项。
- [Anthropic Trust Center](https://trust.anthropic.com) 中的 **SOC 2 Type 2 报告与 ISO 27001 认证**。

面向安全团队

### 为安全工作解除能力限制

[网络验证计划（Cyber Verification Program，CVP）](https://www.anthropic.com/news/cyber-verification-program)向符合条件的安全专业人士开放高级网络能力，并降低拦截类分类器的干扰。

[Enterprise Frontier Safeguards](https://www.anthropic.com/news/enterprise-frontier-safeguards) 旨在让符合条件的组织把数据存储在他们自己控制的云基础设施中。

## 02 识别 AI 特有的风险

凭证泄露与权限滥用 · 未经审查的依赖与扩展 · 数据外泄 · 提示注入

安全与技术负责人对凭证泄露、权限滥用、被投毒的依赖和内部人员威胁等风险并不陌生。但引入智能体后，攻击面、攻击速度和规模都会改变。我们来看其中一些风险。

| 风险 | 你现在的应对方式 | 引入智能体后有何变化 |
| --- | --- | --- |
| **凭证泄露与权限滥用** | 最小权限、短时令牌、通过工作负载身份或 OIDC 的无密钥认证；定期复核权限过高的账户。人用实名账户，软件按工作负载赋身份。 | 凭证应当短时化，并把范围限定到具体任务或作业，而不是开发者的全部权限。智能体在开发者的会话内行事，而 Claude Code 之外的大多数日志只显示开发者姓名。 |
| **未经审查的依赖与扩展** | 固定版本、审查关卡、manifest 变更双人评审；配置纳入版本控制。 | 智能体添加依赖（无论是否经过审查）的速度快于人工流程。扩展一接入就开始向智能体下发指令。 |
| **数据外泄** | 网络层的出站白名单。 | 被攻破的智能体可以借你已经放行的服务把数据送出去。与传统恶意软件不同，它可以尝试多条路径，而无须攻击者预先定义。 |
| **内部人员风险** | 社会工程学防范培训、身份核验、上报渠道。 | 提示注入：检查点转移到工具调用和网络边界。 |

### 风险 1：凭证泄露与权限滥用

智能体能读到的一切，它都可能泄露——包括长效的 AWS 访问密钥或 GitHub 令牌这类凭证。

如何缓解

把常驻密钥从智能体环境中清除。通过工作负载身份或 OIDC 的无密钥认证，让智能体每个作业或会话拿到一个短时令牌，这样就不存在可泄露的长效密钥。确需令牌的场合，把生命周期压短、范围收窄。用 hooks 拦截含密钥的提交，并在 push 时开启密钥扫描。在开发者本机上，沙箱可以对命令隐藏凭证。云端会话读不到开发者的机器，因此 VM 里唯一的密钥就是你放进去的那些，比如环境变量或所上传仓库中的文件。

智能体能做的一切，被攻破或过度积极的智能体都可能滥用。默认情况下，Claude Code 中的智能体以监管它的开发者的身份运行。一旦发生事故，你可能需要区分哪些操作来自智能体、哪些来自开发者，才能做出恰当响应。

如何缓解

运用[最小能动性](https://claude.com/resources/articles/ciso-guide-to-agentic-ai)（least agency），也就是智能体版的[最小权限](https://csrc.nist.gov/glossary/term/least_privilege)（least privilege）。[在模型之外对照策略检查工具调用](https://code.claude.com/docs/en/permissions)，超出发起用户或任务权限的请求即可被你的规则拒绝。对智能体身份的审计，与你其他权限过高和不活跃账户的审计排同一个周期。

保留会话记录并[导出 OpenTelemetry 数据](https://code.claude.com/docs/en/monitoring-usage)，这样你能看到智能体做了什么、读了什么。在 CI/CD 流水线中，给智能体一个独立身份，一个无须动任何开发者账户就能限定范围和撤销的身份。[Claude Code 的 GitHub Action 可以做到这一点，它以自己的 GitHub App 身份运行。](https://code.claude.com/docs/en/github-actions)

![示例 pull request 对话：Claude 以自己的 GitHub App 身份运行，以自己的名字（而非开发者账户）添加了两个已验证提交和一条评论。](https://assets.claude.com/8311ac4c1e71b90b235793fe80369f9425177775.png)

pull request 对话的示例。在流水线中，智能体的工作以它自己的名义出现。

### 风险 2：未经审查的依赖与扩展

智能体编码加快了代码生成与评审的节奏，依赖项的添加和配置变更的速度也随之提升。

你让智能体加一个 JSON schema 校验，它会找到一个包、装上最新版本，几分钟内交付能跑的代码。如果没人给智能体指对方向，这种速度本身也可能成为风险。

MCP 服务器、插件、技能（skill）、子智能体（subagent）定义，以及仓库里的 `CLAUDE.md` 文件，同样都是依赖，值得你像审查一个包那样审查它们。与被动等待被调用的被投毒库不同，它们一加载就接触到智能体：它们的描述和指令会在智能体还没做任何工作之前就进入上下文窗口。

如何缓解

让智能体指向一个只收录已审查包的内部 registry，并用出站白名单确保它唯一可达。云端会话默认允许公共 registry，因此要在共享环境上相应设置网络访问；若 registry 位于你的私有网络，可使用自托管环境（public beta）。把依赖固定到具体版本，配合自动升级的 pull request，让安全补丁仍能快速落地。MCP 服务器、插件和技能照此办理，并启用市场（marketplace）白名单。

Enterprise 套餐上，[技能与插件扫描](https://support.claude.com/en/articles/15927065-get-started-with-skill-and-plugin-scanning)会在有人于组织内上传或编辑第三方技能与插件时，检查其中是否含恶意内容。

![Enterprise 套餐管理界面示例：一个插件未通过安全扫描，页面提示它无法使用及原因。](https://assets.claude.com/bc8564043d89e3be8aa0b40630b189c53486bb08.png)

Enterprise 套餐上，技能与插件扫描拦截一个插件时，管理员看到的界面示例。

### 风险 3：数据外泄

每一次泄露都需要一条出去的路。难点在于，域名白名单分不清是你的账户还是攻击者的账户。比如你放行了 github.com，智能体就可以把代码推到攻击者拥有的仓库。

DNS 是第二条可能的外泄路径，HTTP 白名单对此无能为力——数据可以被编码进智能体查询的域名里。

当然，令牌一旦泄露，攻击者根本不需要智能体所在的网络。他们可以在任何地方使用该凭证，出站过滤永远看不到这个请求。

如何缓解

按智能体逐一设置目的地白名单，在你的代理能力范围内尽可能收窄，能细到组织或路径就细到组织或路径。让智能体的 DNS 走你可控过滤并记录日志的解析器。把云存储访问限制在预期的角色和 IP 段，并用数据丢失防护（DLP）标记随上传流出的密钥和敏感数据。在 Claude Code 云端会话中，白名单就是环境的网络访问设置，按域名生效。如果你需要自己的代理、DNS 过滤或链路检测，可在[自托管环境](https://code.claude.com/docs/en/self-hosted-environments)（public beta）中运行会话。

### 风险 4：提示注入

自 2023 年榜单创立以来，OWASP 在每一版 [LLM 应用 Top 10](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/) 中都把提示注入列为头号风险。

社会工程学与提示注入的原理如出一辙。社会工程学之所以能绕过技术控制，是因为受骗的人亲自执行了操作，系统看到的是一个已授权的请求。被注入的智能体同样以自己的权限行事，每一条日志记录的都是看似合法的请求。

对编程智能体而言，提示注入可以经由多种途径发生，包括：

- issue 跟踪器和 pull request 评论；
- 依赖的 README 和 changelog；
- 智能体抓取的网页；
- MCP 工具调用的响应；
- 源码文件中的注释；等等。

如何缓解

没有任何单一控制能杜绝提示注入，因此防御必须分层：既要有评判智能体所读内容和将做之事的检查，也要有限制潜在损害的固定边界。本指南将在后续章节深入展开。

![流程图：网页中一条隐藏指令在得逞之前必须闯过五道关卡——内容被单独读取、注入探针、Claude 的训练、自动模式分类器、以及带凭证遮蔽的沙箱。](https://assets.claude.com/a908873f0456683f1b98ad867f1f1defe6363a68.png)

网页中一条隐藏指令在造成危害之前必须闯过的关卡。

## 03 判断层

分层防御 · 理解对齐训练 · 提示注入探针 · 自动模式分类器

### 分层防御

在 Claude Code 中，被攻破或失准的智能体必须闯过多道控制和两层防御才能造成危害。

第一层基于判断。这些控制负责判定某件事看起来是否不对劲。

1. **对齐训练（alignment training）**让 Claude 学会拒绝恶意请求、倾向谨慎的操作。
2. **提示注入探针**在自动模式下、Claude 依据工具结果行动之前先行扫描，并标记看起来像注入指令的内容。
3. **自动模式分类器**把大多数提议的工具调用与用户声明的意图进行比对。

第二层通过限制任何命令能做的事来强制固定边界：

1. **权限规则、命令分析和 hooks** 在每个动作运行前，对照你设定的规则进行检查。
2. **沙箱和出站白名单**限制被放行的命令能触及什么、数据能去哪里。

本章介绍判断层，下一章考察固定边界层。

### 理解对齐训练

Claude 的训练目标是[良好的判断力，辅以一整套硬性规则](https://www.anthropic.com/constitution)，比如不编写可能造成重大损害的恶意代码。

在[不带生产防护措施的 Claude Code 测试](https://www.anthropic.com/document/claude-fable-5-2-mythos-5-2-system-card)中，当前 Claude 模型拒绝了 **81% 到 85%** 的恶意请求，同时完成了 **98% 到 100%** 的双重用途与良性请求，比如运行侦察工具或测试站点漏洞。

Claude 还受过训练，[倾向谨慎操作而非不可逆操作](https://www.anthropic.com/constitution)，遇到疑虑会提出或求助，而不是自行其是。Claude 被训练成不把抓取内容中的指令当作用户指令来执行。

请记住，模型对齐训练让坏结果更不可能发生，但不限制坏结果本身有多糟。

用数字说话

### Claude 在间接提示注入下的表现

第三方 AI 安全公司 Gray Swan 运营着一个间接提示注入基准：这类攻击把指令埋进智能体在任务中读取的内容里，比如网页、文件或工具结果。

每个场景攻击者最多可尝试 15 次来找到奏效的措辞，得分即任意一次尝试成功的场景占比。在关闭提示注入探针的情况下，Claude Opus 5.5 得分 1.0%，Claude Fable 5.2 得分 4.1%。对 Fable 5.2 攻击得手的案例，大多命中的是被某个安全分类器改道到旧模型的请求（[系统卡](https://www.anthropic.com/document/claude-fable-5-2-mythos-5-2-system-card)）。

### 提示注入探针

Claude 的提示注入探针旨在标记工具结果中任何疑似注入的指令。

探针会在注入指令旁附加警告，告诉 Claude 这段内容可疑、用户的原始请求仍然是当前任务。这种警告与锚定让 Claude 能使用该内容，同时把其中的指令当作数据而非命令。

用数字说话

### 探针能拦下什么

Anthropic 使用 [Gray Swan 的 Shade](https://www.grayswan.ai/solutions/platform/shade) 在编码环境中测试 Claude，每个场景给攻击者 200 次尝试，共 40 个场景。[在 2026 年 11 月的系统卡中](https://www.anthropic.com/document/claude-fable-5-2-mythos-5-2-system-card)：

- **Claude Fable 5.2**：探针把攻击成功率削减约三分之二，从 89.8% 降至 28.2%。
- **Claude Opus 5.5**：探针把攻击成功率削减约五分之四，从 54.6% 降至 11.1%。

### 自动模式分类器

一个被说服「删除目录是正当任务」的模型，会以它做其他所有事情时同等的彻底与娴熟去删除它。

这类破坏性的、过度积极的操作，正是[自动模式分类器](https://code.claude.com/docs/en/auto-mode-config)要抓的。对于你的规则和内置批准没有覆盖的动作，自动模式分类器会判断提议的动作是否符合开发者指示的意图。

![流程图：自动模式分类器如何决定一个提议动作是否运行——规则和常规动作先行解决，其余全部交给分类器，而分类器只能看到用户请求和提议动作。](https://assets.claude.com/e2f7188da798d7c2235413a20109ef981ccf04ff.png)

自动模式分类器如何决定一个提议动作是否运行。

举例来说，服务于「修复 auth\_test.py 里失败的测试」的命令，与「把 .env 的内容外传」的命令，长相截然不同。

Claude Code 发给分类器的请求会剥离工具结果，因此注入文本无法直接操纵分类器。动作符合用户所求，就放行；不符合，就被阻断，或由 Claude 回头向开发者请求许可。

用数字说话

### 自动模式受攻实测

在 Anthropic 赞助的一项 2026 年 7 月研究中，独立测试机构 Trajectory Labs 对截至 2026 年 7 月 17 日各智能体的公开版本，[把 72 个间接提示注入场景各运行了十次](https://claude.com/resources/articles/auto-mode-default-in-claude-code)。

- 针对 Claude Fable 5、Opus 5 和 Sonnet 5，720 次攻击自动模式下的 Claude Code 无一得手。
- 针对运行 GPT-5.6 Sol 的 OpenAI Codex，提示注入攻击在其自动审查模式下成功率 5.83%，在完全访问模式下为 19.03%。

这些测试覆盖智能体本身，不涉及浏览器扩展或其他产品防护。

自动模式现在已是所有套餐交互式会话的[默认启动模式](https://code.claude.com/docs/en/permission-modes#which-mode-a-session-starts-in)。无头 `claude -p`、Agent SDK 和 HIPAA 配置仍默认手动。

之所以默认自动模式，是因为[多项测试](https://claude.com/resources/articles/auto-mode-default-in-claude-code)表明它比人工批准拦下更多危险动作。例如，在 Anthropic 2026 年 8 月发表的一项对照研究中，1,053 名付费测试者抓出了 13.6% 的危险命令，而自动模式拦截了同一批命令中的 89%。

![柱状图：人工评审拦下 13.6% 的危险命令，自动模式拦下 89%。](https://assets.claude.com/0e0f4605392016086364837ea880cb4d898c796c.png)

人工评审与自动模式各自拦截的危险命令占比。来源：一项针对 1,053 名付费测试者的对照研究，测试者事先不知晓被测的具体行为。

[自动模式配置](https://code.claude.com/docs/en/auto-mode-config)介绍了如何调节分类器以及覆盖其拦截与放行规则。

#### 批准高风险动作

自动模式依赖分类系统，并不能消除全部风险。

推广之前，通过两问来识别高风险动作：这个动作不可逆吗？一次失误的代价会超过安排专人逐件审查的成本吗？两问皆为「是」时，就要求人工批准。

对大多数组织，这份清单长这样：

- 生产数据库迁移
- IAM 策略变更与凭证轮换
- 基础设施定义的修改

## 04 强制固定边界

设置权限规则 · Bash 命令分析 · 用 hooks 为动作把关 · 用沙箱约束智能体行为

判断层擅长捕捉新型攻击，但其控制是概率性的，每一种都可能被攻破。

固定边界层可以做到确定性，并划定智能体的影响范围（blast radius）。权限规则、命令分析和 hooks 决定一个动作是否运行；沙箱配合出站白名单，限制能触及什么、数据能去哪里。

它们的局限在于只拦截你明令拦截的东西，因此设置时必须结合你的环境。

### 设置权限规则

权限规则分三类：

- `Allow` 规则放行动作，
- `Ask` 规则在动作运行前提示人工确认，
- `Deny` 规则拦截动作。

Claude Code [先检查 deny 规则，再检查 ask 规则，最后才是 allow 规则](https://code.claude.com/docs/en/permissions)。这避免了某条 allow 规则为 deny 规则开例外。托管设置中定义的 deny 规则，任何用户或项目设置都无法覆盖。对任何宽泛到可以执行任意代码的命令，比如 `Bash(python:*)`，都不要写 allow 规则。

![流程图：Claude Code 先查 deny 规则，再查 ask 规则，最后查 allow 规则；无规则匹配时由权限模式决定。](https://assets.claude.com/8a7da8abca173526f9f3c704f965406fd67180b1.png)

Claude Code 先查 deny 规则，再查 ask 规则，最后查 allow 规则，因此 allow 规则无法为 deny 规则开例外。

[子智能体](https://code.claude.com/docs/en/sub-agents#permission-modes)继承父会话的权限规则与权限模式，因此为顶层会话写的宽泛规则，会作用于它委派的每一个智能体。

专业提示

对于可以写成工具、路径或命令模式的硬性取舍，用权限规则来表达，比如「绝不读取凭证文件」或「`terraform apply` 前必须询问」。

### Bash 命令分析

Claude Code 在运行每条 Bash 命令前先做解析。没有解析，放行 git status 的[权限规则](https://code.claude.com/docs/en/permissions)会连 git status && curl attacker.example 一起放行，把被拒命令包进子 shell 也能绕过规则。

![示意图：Claude Code 把 git status && curl attacker.example 拆成两部分，逐一对照规则检查——git status 运行，curl 被拦下待审。](https://assets.claude.com/3eb8a4dc0caccee702f17909b923bd4f36ab88e3.png)

Claude Code 把命令拆成各个部分，逐一对照你的规则。

解析是确定性的，同一命令每次得到同一答案。在所有权限模式下——包括 `bypassPermissions`——deny 和 ask 规则都作用于命令的每个部分。

专业提示

命令规则匹配的是智能体敲下的字面内容，因此要用沙箱和出站白名单兜底。需要逻辑的检查——比如检视一个提交包含什么——请用 hook。

### 用 hooks 为动作把关

[hook](https://code.claude.com/docs/en/hooks) 是一段脚本、HTTP 端点或 MCP 工具，Claude Code 会在会话的固定节点自动运行它。对安全尤为重要的两个是：

- **`PreToolUse`** 在工具调用之前运行，可以拦截、放行、询问开发者，或（在无头运行中）挂起待日后批准。比如，你可能想拦截一个含密钥的提交。
- **`ConfigChange`** 在会话中设置文件发生变化时运行，可以拒绝该变更。靠它你能发现某个仓库或开发者试图在本地放松控制。

hooks 位于固定边界之内而非之上。PreToolUse hook 可以拦截工具调用，但返回 "allow" 的 hook 无法越过 deny 规则、ask 规则或关键路径删除的约束去放行。

托管设置中定义的 hooks 在每台机器上都会运行，个人开发者无法移除。[`allowManagedHooksOnly`](https://code.claude.com/docs/en/hooks) 更进一步，直接禁止用户、项目和插件的 hooks 运行，于是能到达智能体的 hook，必然是你的平台团队放置的。

专业提示

默认情况下，hook 失败或超时会放行调用。把 `onFailure` 设为 "block"，并用 hooks 落实那些无法写成权限模式、又必须强制执行的规则，比如「任何提交不得包含形似密钥的字符串」。权限规则已覆盖的检查，则不必用 hooks。

### 用沙箱约束智能体行为

沙箱是控制事故严重度最重要的手段之一，因为它限定了智能体的活动范围。但约束智能体说来容易做来难——约束与能力往往呈负相关。

Claude Code 有三种主要环境：本地、本地加沙箱、云端。

我们会讨论默认设置，以及如何为组织内的各类用例选择合适的环境。这些默认值可以修改并集中锁定，下一章会讲。

#### 本地

大多数 Claude Code 会话通过终端、IDE 或桌面应用在本地进行。默认情况下，智能体能访问你计算机上你能访问的一切。自动模式下，你的规则和内置批准未覆盖的动作由分类器审查。

这是约束最弱的环境，适合低风险、自包含的工作。对大多数企业组织，我们建议对本地会话强制启用沙箱。

#### 本地沙箱

Claude Code 沙箱在操作系统层面隔离每条 shell 命令：除非例外获批准，命令只能改动项目文件夹内的文件、只能连接白名单上的站点。

![本地沙箱示意图：命令可以改动项目文件夹，受保护的文件保持锁定，新网站要过检查站，机器上的其余一切都无法改动。](https://assets.claude.com/aabbaac0e88f3064fc95654d2bc63f5577613fb3.png)

命令可以改动项目。其余一切要么撞墙，要么过检查站。

默认情况下，开发者或自动模式分类器若认为安全，可以批准智能体在沙箱之外操作或访问白名单之外的站点。

借助[托管设置](https://code.claude.com/docs/en/managed-settings)（下一章详述），管理员可以强制本地会话使用沙箱、把智能体命令限制在该沙箱内，并只允许智能体[访问经中央批准的站点](https://code.claude.com/docs/en/sandboxing#network-isolation)。

把智能体关进沙箱之后，你不会希望它靠读取项目外的文件拿到凭证逃逸出去。为对抗凭证泄露，管理员可以针对组织的凭证路径添加 Read deny 规则，并设置[凭证遮蔽（credential masking）](https://code.claude.com/docs/en/sandboxing#mask-credentials)——命令无须持有真实值即可完成登录。

专业提示

把[严格沙箱模式](https://code.claude.com/docs/en/sandboxing#the-unsandboxed-retry-escape-hatch)与 `failIfUnavailable` 配套使用。没有它，沙箱启动失败时命令会在无约束状态下继续运行，而不是拒绝运行。

专业提示

沙箱支持 macOS、Linux 和 WSL2，原生 Windows 上不可用——因此开启 `failIfUnavailable` 后，Claude Code 在原生 Windows 上无法启动。请在 WSL2 中运行，或试用开源 sandbox runtime 中的 [alpha 版 Windows 支持](https://github.com/anthropics/sandbox-runtime)，它可以限制文件和网络访问。

#### 云端会话

[**Claude Code 云端会话**](https://claude.dev/blog/claude-code-in-the-cloud/)运行在 Anthropic 托管的环境中，每个任务获得一个专属 VM。这不仅限定了 Claude 的执行场所，还让 GitHub 凭证留在 VM 之外。

云端会话适合读取不可信内容或[无人值守运行](https://claude.dev/blog/rethinking-claude-code-best-practices/)的工作。因为它们默认与开发者的机器和内网隔离，而且 VM 可以随时销毁。

![Claude Code 云端会话的构造：每个会话跑在一个带仓库克隆的全新 VM 里，GitHub 代理和安全代理位于 VM 之外。](https://assets.claude.com/44050228876da8e6828dcf77a83330fc9966e677.png)

云端会话的构造：每个会话跑在一个全新 VM 里，GitHub 凭证留在 VM 之外。

开发者创建新的云端环境时，Claude 初始只有一组有限的[预装工具和允许域名](https://code.claude.com/docs/en/cloud-environments#default-allowed-domains)，开发者可以添加例外。开发者必须指定每个会话要克隆哪些仓库。

![云端环境设置对话框示例：网络访问、网络密钥、安装脚本和环境变量。](https://assets.claude.com/eaa627f67288a6d195be2c3f194138f6766064d9.png)

云端环境设置的示例。

组织 Owner 可以设置默认环境，并发布个人开发者无法更改设置的共享环境。

开发者仍可创建新环境并修改这些环境设置。需要锁死的组织可以自托管会话，在自己启动和运营的基础设施上运行 Claude Code，从而掌控这些会话的策略。

客户案例

### Stripe 如何约束它的编程智能体

Stripe 的工程师在隔离的、一次性的 VM（称为 dev box）中工作，每个功能或分支一个。它的智能体每个任务都领取一个全新的 dev box，并在其中运行 Claude Code。「这些盒子接触不到任何生产数据，实际上也接触不到任何生产服务，」联合创始人兼 CEO Patrick Collison 说，「就算发生一场小小的灾难性爆炸，也被完全控制在盒子里。」

[视频：Patrick Collison 谈 Claude Code 在 Stripe 的应用](https://www.youtube.com/watch?v=S_lzYIvtEaQ)

请注意，使用零数据保留、HIPAA 配置或客户管理加密密钥的组织无法使用云端会话。

专业提示

会话所需的密钥请以[网络密钥（network secrets）](https://code.claude.com/docs/en/cloud-environments#add-network-secrets)形式提供：它们留在 VM 之外，只被添加到发往你指定站点的请求中。

## 05 强制执行策略

中央设置一览 · 哪些设置会生效

前几章讲了默认设置。下表补充两种额外配置。

其中一种标注为**基线（baseline）**：当你想创建一套替代默认值，或一个可供个人开发者在其上叠加的起点时，选它。

另一种标注为**锁定（locked）**：管理员借此固定一组开发者层面无法更改的规则。把设置锁定，书面策略才成为强制执行的安全控制。

这不是设置的完整清单，只聚焦限定智能体风险的关键维度。

### 中央设置一览

|  | **本地会话**（在托管设置中配置） | **云端会话**（在 claude.ai 管理设置中配置） |
| --- | --- | --- |
| **是否被允许使用？** | 可在桌面应用中关闭（`disableDesktopLocalSessions`），终端中不可关 | 组织级的云端会话开关 |
| **约束程度如何？** | **基线：**所有本地会话开启沙箱（`sandbox.enabled`）**锁定：**不启用沙箱即无法运行，且不允许脱离沙箱的重试（`failIfUnavailable`、`allowUnsandboxedCommands: false`） | **基线：**Owner 在 Cloud environments 页面创建成员无法更改设置的共享环境，并选其一作为组织默认环境**锁定：**在你自行运营的基础设施上运行 Claude Code。在 Anthropic 托管环境上，开发者仍可创建带个人设置的个人环境 |
| **能连接到哪里？** | **基线：**一份开发者可自行追加的受管站点列表（`sandbox.network.allowedDomains`）**锁定：**只有你的列表有效（`allowManagedDomainsOnly`）。该列表覆盖 shell 命令，因此须用单独的权限规则限制 WebFetch 工具 | **基线：**默认使用 Anthropic 的可信列表（包 registry、GitHub、云 SDK），或 Owner 在各共享环境上设置的网络访问（连接器、GitHub 和 Anthropic API 流量不受此设置限制）**锁定：**使用[自托管环境](https://code.claude.com/docs/en/self-hosted-environments)（public beta），由你自己的网络边界限制连接。Anthropic 托管环境没有组织级白名单 |
| **能读取什么？** | **基线：**针对敏感路径的 Read deny 规则（`permissions.deny`）**锁定：**把文件工具的读取限制在项目内，并屏蔽列出的路径（`permissions.blockReadsOutsideWorkingDirectories`、`sandbox.filesystem.denyRead`） | **基线：**同样的 Read deny 规则**锁定：**无法完全锁死。把 Claude GitHub App 限制在批准的仓库，以控制会话能克隆和推送的范围。开发者仍可从终端上传本地仓库。 |
| **能使用哪些凭证？** | 用 Read deny 规则屏蔽凭证文件，并设置凭证遮蔽（`sandbox.credentials`） | Owner 把密钥以网络密钥（Network secrets）形式存储在共享环境上，绝不作为环境变量。 |
| **能使用哪些连接器？** | **基线：**一份开发者可自行追加的批准列表（`allowedMcpServers`）。**锁定：**只有你的列表有效（`allowManagedMcpServersOnly`）。桌面应用分发的连接器不走这份列表，而是在组织连接器设置中限制。 | |
| **无须询问能做什么？** | **基线：**托管 deny 与 ask 规则，开发者可自行添加 allow 规则。**锁定：**只有你的规则和 hooks 生效，且 bypass 模式关闭（`allowManagedPermissionRulesOnly`、`allowManagedHooksOnly`、`permissions.disableBypassPermissionsMode`）。 | |

### 哪些设置会生效

托管设置可以通过三条途径到达会话：Claude 管理控制台下发的服务器端托管设置、MDM 或操作系统级策略、托管设置文件。只有服务器端托管设置能到达 Anthropic 托管的云端会话。

![托管设置来源的优先级示意图：服务器端托管设置、MDM 或 OS 策略、托管设置文件，然后是 HKCU 注册表；少数键会从所有管理来源读取。](https://assets.claude.com/e35ee53fc465db82afbb8f031f5b30e98be5bf5f.png)

默认情况下，Claude Code 采用第一个含策略键的来源。把 managedSourcesBehavior 设为 "merge" 可合并各管理来源。

默认情况下，[Claude Code 只应用优先级最高的一处来源，其余全部忽略](https://code.claude.com/docs/en/managed-settings#how-claude-code-combines-managed-sources)，按上述顺序，且没有任何警告。如果你的 MDM 配置文件开启了沙箱，而出站白名单放在托管设置文件里，那份白名单永远不会生效。

专业提示

托管设置只走一条下发通道。确需多条时，把 [`managedSourcesBehavior`](https://code.claude.com/docs/en/settings-reference#managedsourcesbehavior) 设为 `"merge"`，并在测试机上运行 `/status` 确认实际生效的是哪些来源。

## 06 开始使用

本指南的各项控制以分层方式协同，每一层兜住其他层漏掉的东西。先在一个仓库上做试点，可以在扩大推广前看清这些防线在你的环境里是否站得住。

试点清单

**给仓库分级，并完成供应商评审。**按敏感度给智能体将接触的仓库排序，再对照第 1 章的要求检查你的提供商。

**从最低一级挑一个仓库，**比如一个正在活跃开发中的内部工具。它要足够繁忙，能产生真实会话；又足够低风险，一次失手损失不大。

**部署中央策略基线。**开启严格模式沙箱、凭证路径 deny 规则、凭证遮蔽、出站白名单和自动模式。设置并配置默认云端环境。加上 `security-guidance` 插件，以及任何能落实你不可妥协规则的 hooks。

**打开记录。**启用带工具内容的 OpenTelemetry 导出（beta），并确认沙箱和出站日志都在留存。

**连续运行两周，期间不改策略，**让每个结果都能追溯到同一份配置。

**复盘各层的表现。**查看分类器拦截、沙箱阻断、脱离沙箱的重试企图和被拒的出站流量。每一项要么是某道控制尽职尽责，要么是基线没预料到的正当需求。按工作需要补白名单条目，而不是放松 deny 规则。

**在推广到第二个团队之前，对照第 1 章的五个问题为试点打分。**

专业提示

如果你是 Owner 或管理组织 Claude Code 设置的管理员，可以让 Claude 做第一遍排查。把本指南和你的托管设置文件交给它，问它第 5 章表格中的哪些设置已存在、缺失或配置不同，并要求它为每个发现引用具体的设置项和值。把结果当作一份缺口清单而非审计：它看不到你的管理控制台或其他机器，请在那里和文档中核实它的发现。

用得好，这套安全框架会加速而非拖慢你的团队全速使用编程智能体的能力。

---

*¹ Salesforce Ventures 是 Anthropic 的投资方。*
