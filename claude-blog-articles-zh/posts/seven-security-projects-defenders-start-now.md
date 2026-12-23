---
title: "防御者现在就应启动的七个安全项目"
title_en: "Seven security projects for defenders to start now"
date: 2026-12-18
source: https://claude.com/resources/articles/seven-security-projects-defenders-start-now
crawled: 2026-12-22
translated: 2026-12-23
---

# 防御者现在就应启动的七个安全项目

> 原文：[Seven security projects for defenders to start now](https://claude.com/resources/articles/seven-security-projects-defenders-start-now) · Claude 博客

在本系列《让防御者占得先机》（*Giving defenders the advantage*）的[第一篇](https://claude.com/resources/articles/giving-defenders-the-advantage-in-the-ai-transition)中，我们介绍了防御者可以立即采取的六个步骤，用于发现并封堵安全缺口。其中大多数在几天或几周内就能由安全团队落地。现在我们来分享那些需要更多投入的工作。

这些项目需要时间和预算，其中许多还需要安全部门之外团队的认可。它们都不是新想法，真正变化的是：出事的时候，防御者还剩下多少时间。在我们九月的[威胁情报报告](https://www.anthropic.com/threat-intelligence-report-september-2026)中，我们描述了一起入侵：从一个被盗的开发者 token 到完全掌控一个云环境的管理权限，前后只用了大约三个小时。

我们知道大多数安全团队已经深陷于修复漏洞之中，一份跨多个季度的项目清单可能令人望而生畏。根据我们的经验，AI 现在可以承担过去让这类项目停滞的大量工作，我们在下文各节中会指出具体位置。每个项目都有一个现在就能迈出的第一步，而且一旦就位，都会让日常工作变得更容易。

## 1. 构建智能体可用的可观测性

*第一步：选出在事件发生后的第一个小时里你需要回答的 10 个问题，并测算如今回答每一个要花多久。*

这个身份过去 30 天碰过哪些东西？哪些主机与这个地址通信过？这个服务归谁所有，关掉它会弄坏什么？

在[上一篇文章](https://claude.com/resources/articles/giving-defenders-the-advantage-in-the-ai-transition)中，我们建议集中收集日志，保留时间远超 90 天，并给智能体只读访问权限。更长期的项目是让这些数据完整且易于取用。

Mandiant 的报告指出，攻击者会[刻意攻击](https://cloud.google.com/blog/topics/threat-intelligence/m-trends-2026)边缘和核心网络设备（如 VPN 和路由器），这些设备通常缺少端点检测与响应（EDR）遥测。把这些设备的日志，连同 hypervisor、SaaS 应用、构建系统以及你自己的 AI 智能体的日志，汇入同一条管道。

然后让数据易于理解和分析。尽可能把事件归一到通用 schema（如 [OCSF](https://ocsf.io/)），同步时钟并以 UTC 记录事件，为用户、主机和工作负载使用一致的标识符。记录每个字段的含义。智能体和新分析师一样，可能从一个没有文档的字段得出错误结论。

日志说明发生了什么，但说明不了是否要紧。给智能体只读访问那些分析师装在脑子里的上下文：源代码、资产清单、服务归属、网络拓扑、变更记录和历史事件报告。这种组合访问权限对攻击者同样有价值，所以要给每个智能体独立的身份，限制它只访问所需的来源，并把它在日志中读到的内容视为不可信输入。在 Anthropic，人类分析师可以用自然语言查询[所有安全关键日志](https://claude.com/resources/articles/how-anthropic-uses-claude-cybersecurity)，并且每次调查都可以审计出 Claude 究竟查看过什么。

还要记住，日志本身也可能被篡改或攻陷。至少要像保护你最关键的系统一样保护你的可观测性基础设施，并为它失守或变得不可信的情况准备后备预案。

## 2. 构建一张常青的资产地图

*第一步：从上周的告警里挑出 10 台主机、服务或云账号，逐一在你的资产清单里查找。数一数有多少条目存在、有现任所有者、说明了资产的功能，并展示了它们连接到哪些东西。*

许多资产清单不完整、已过期，或者智能体不容易访问。这在攻击期间会浪费时间——响应者必须先弄清被攻陷的系统是什么、它能触达什么，才能行动。而已经掌握这些答案的响应者能快得多地行动。

要让这些答案随时就绪，就要构建一张完整、实时的资产地图。把攻击者可能作为目标、用来进入或在组织内横向移动的一切都纳入其中。务必包含网络设备和运营技术（OT）设备，以及服务器和工作站。对每项资产，记录它是什么、归谁所有、做什么、持有哪些数据，以及它与其他一切的连接方式。对 OT 而言，CISA 及其合作伙伴的[资产清单指南](https://www.ic3.gov/CSA/2025/250813.pdf)是很好的起点。

让智能体维护这张地图以保持常青，使它随环境变化保持准确。它们可以比对云账号、身份提供商、EDR、网络扫描和代码仓库中的数据，并用调查中获知的信息更新地图。

你不需要构建或购买一个复杂系统。智能体可以创建地图并存储在你已有的基础设施上，比如云对象存储、git 仓库或数据库。如果你已经有清单系统，确保它以足够的细节覆盖每种资产类型，并且智能体可以访问。在核心基础设施之外保存一份带版本的备份副本。保护好这张地图并限制哪些人和哪些系统能读取它，因为它可能向攻击者指出下一步去哪里。

## 3. 为韧性和灵活性设计基础设施

*第一步：选一个关键服务，弄清在不使用生产身份提供商、也不使用入侵者可能持有的任何凭据的情况下，从零重建它需要多久。*

有些攻击总会得手，所以目标是限制入侵者能走多远、你恢复需要多久。

攻击者也明白这一点。Mandiant 发现勒索软件运营者在[主动攻击](https://services.google.com/fh/files/misc/m-trends-2026-executive-edition-en.pdf)备份基础设施、身份服务和虚拟化管理平面。把不可变备份放在一个独立的管理域中，凭据不依赖你的生产目录，并按计划测试完整恢复。

要限制爆炸半径，我们[建议](https://claude.com/blog/preparing-your-security-program-for-ai-accelerated-offense)团队对服务之间的每个请求进行认证和授权，就像它来自互联网一样。按工作负载身份隔离服务，以网络分段兜底，并默认拒绝出站流量，让被攻陷的主机几乎没有可以发送数据的地方。对你部署的智能体执行同样的标准：独立身份、最小权限和沙箱。

灵活性与加固同样重要。如果基础设施以代码定义、从已知良好的镜像构建，那么在采集完调查所需的证据后，你可以直接替换可疑主机而不是清理它。如果凭据是短期的、轮换是自动化的，你就能快速轮换。为签名密钥、CA 根和第三方保管的密钥单独规划。构建并测试你在紧急情况下希望拥有的开关，比如切断某个供应商的访问、禁用某项功能，或让服务以降级模式运行。

对无法重建的遗留系统，隔离它们、密切监控，并给替换定下日期。那些曾经因为太贵而不值得做的迁移，如今[值得重新考虑](https://claude.com/resources/articles/how-to-prepare-for-ai-driven-code-modernization-projects)，因为模型在阅读旧代码、编写文档、补写缺失的测试、确保迁移或重写通过测试这些方面正变得越来越高效。

## 4. 缩短漏洞和补丁时间线

*第一步：取你最近 20 个严重漏洞，画出从披露到生产环境验证修复之间时间都花在了哪里。把实际工作的小时数，与等待所有者、等待批准、等待测试环境或维护窗口的天数分开。*

在 Verizon 最新的[《数据泄露调查报告》](https://www.verizon.com/business/resources/T343/reports/2026-dbir-data-breach-investigations-report.pdf)中，组织在 2025 年对其环境中发现的 CISA 已知被利用漏洞（Known Exploited Vulnerabilities）完全修复的只有 26%，低于前一年的 38%。完全解决的中位时间从 32 天上升到 43 天。我们在 [Project Glasswing](https://www.anthropic.com/research/glasswing-initial-update) 中观察到了同样的压力：进展受限于漏洞能多快被验证、披露和修补。

![流程图：60,727 个候选发现，5,279 个已报告给维护者，截至 2026 年 12 月 5 日已修复 1,424 个。](https://assets.claude.com/d584c1f54d5e73898d7934ad7ac60cd8cc4d490d.png)

*截至 2026 年 12 月 5 日，Claude 模型已在开源软件中发现 60,727 个候选漏洞。Anthropic 已将其中 5,279 个报告给维护者，1,424 个已被修复。[来源](https://red.anthropic.com/2026/cvd/)。*

我们建议在补丁发布后 24 小时内修补面向互联网系统中的严重缺陷，其他被利用或可达的漏洞在数天内修补。补丁并不是唯一的路径。正如我们在[上一篇文章](https://claude.com/resources/articles/giving-defenders-the-advantage-in-the-ai-transition)中所述，配置或安全态势的变更有时可以独立缓解一个漏洞。

很少有组织能靠让人类更快干活达到这个目标。必须改变流程：

- 为每项资产和仓库指定所有者，让发现自动流转。
- 按你环境中的利用可能性和可达性排定优先级，使用 [EPSS](https://www.first.org/epss/) 和 [SSVC](https://www.cisa.gov/resources-tools/resources/stakeholder-specific-vulnerability-categorization-ssvc) 这类输入，而不是只看 [CVSS](https://www.first.org/cvss/) 分数。
- 约定预先批准的变更类别，比如操作系统更新、依赖的安全修复和基础镜像重建，让它们无需变更委员会这类慢流程就能发布。
- 对常规的依赖更新，固定版本并在采用新版本前等待一段合理时间，避免自动发布一个被投毒的包。升级前使用软件成分分析（SCA）工具扫描依赖的已知风险。
- 投资自动化测试、金丝雀部署和快速回滚。团队不敢打补丁是怕宕机，解决办法是让坏补丁的发现和撤销都变得便宜。上面推荐的韧性工作在这里至关重要：如果你能快速回滚或重建，就能放心地让智能体发布更多补丁。
- 在运行中的系统上验证修复。工单关闭不是漏洞消失的证据。

AI 可以在每个阶段帮忙：去重和验证发现、补写缺失的测试、提出修复方案。从低风险系统开始，测量修复的保持率，随证据支持扩大范围。

![防御者的循环：威胁模型和沙箱支撑起发现、验证、分诊和修补的循环。](https://assets.claude.com/247c4574829e2a236980f8b5e585a5e326069ef1.png)

*对威胁模型和沙箱的一次性投入，支撑起发现、验证、分诊和修补的不断循环。[来源](https://claude.com/resources/articles/using-llms-to-secure-source-code)。*

有时根本没有补丁。VulnCheck 发现，2025 年首次已知被利用的漏洞中，[近 29%](https://www.vulncheck.com/blog/state-of-exploitation-2026)在 CVE 发布当天或之前就遭到了攻击。提前决定你能在数小时内应用哪些缓解措施——是禁用功能、限制访问，还是让系统下线。询问你的供应商多快能发布修复，并把答案写进合同。

## 5. 对每次变更强制执行 AI 安全评审和威胁建模

*第一步：取你自有代码中最近发现的 10 个漏洞，让智能体对引入这些漏洞的 pull request 跑一次评审。*它能抓到的数量，说明强制评审本可以预防多少这类工作。

四月，我们建议[把 AI 代码评审加入 CI](https://claude.com/blog/preparing-your-security-program-for-ai-accelerated-offense)，并在高置信度安全发现上阻止合并。让智能体的安全评审在每个 pull request 上强制执行，包括其他智能体写的那部分，并覆盖基础设施即代码和流水线配置。先在少数仓库以建议模式运行，调优到开发者信任这些发现，再把它变成必需检查，并留有记录在案的例外通道。

在每个仓库中保留一份威胁模型，并在影响它的变更所在的同一个 pull request 中更新它。许多团队只在设计时做一次威胁建模，文档随代码变更逐渐过期。如果你还没有，[Claude Security 插件](https://claude.com/marketplace/plugins/claude-security)（beta）可以阅读你的代码并起草一版供你评审。

智能体可以把每次变更与模型比对，标记出模型未覆盖的新入口点、数据流、依赖或信任边界，然后为作者起草更新待其批准。一份最新的威胁模型也能给评审智能体提供上下文，让它判断哪些发现要紧。

## 6. 为更快、重叠的事件做准备

*第一步：列出你的事件响应计划中需要人采取行动的步骤。对每一个，问一句：它能否提前决定、委托给值班人员，或由智能体预先准备好，让人只需要批准或否决？*

许多计划假设一次只有一个事件，还有一两天时间组织应对。在 Palo Alto Networks Unit 42 调查的[最快四分之一案例](https://www.paloaltonetworks.com/resources/research/unit-42-incident-response-report)中，攻击者从初始访问到数据外泄只用了 72 分钟。CrowdStrike 发现，2025 年犯罪入侵者从攻陷的第一个系统转移到另一个系统平均[只需 29 分钟](https://www.crowdstrike.com/en-us/press-releases/2026-crowdstrike-global-threat-report/)，最快的只用了 27 秒。一条低严重度告警可能在任何人打开工单之前，就演变成严重事件。

决定并记录哪些遏制动作可以自动执行、哪些值班响应者可以独自执行、哪些需要升级。吊销一个会话或隔离一台笔记本很容易逆转，是自动化的好候选。关停一个营收系统是业务决策，应该由业务方在事件发生前做出，并把阈值记录在案。

尽你所能提前准备，让这成为高管一个轻松拍板的决定，而不需要进一步的商议。智能体很适合收集证据、构建时间线和起草通报。重大遏制决策、信息披露以及对客户的说法，仍应由人负责。

为失去你用来响应的工具做打算。建立带外通信、应急（break-glass）账号，以及 runbook 和联系人清单的离线副本。与事件响应公司和外部律所签订服务协议，弄清你的通知期限。如果 AI 是你响应的一部分，确认它已被批准用于事件数据，并现在就申请 Anthropic Cyber Verification Program 的 [Defense Access](https://www.anthropic.com/news/cyber-verification-program)。

与事件响应的关键人员一起做演练。在此前的一篇指南里，我们建议过[同一周五起事件](https://claude.com/blog/preparing-your-security-program-for-ai-accelerated-offense)的桌面推演，我们仍然认为这是正确的练习。把法务、通信以及必须做出艰难决策的高管纳入，并加一个关键供应商或身份提供商被攻陷的场景。[CISA 的桌面推演包](https://www.cisa.gov/resources-tools/services/cisa-tabletop-exercise-packages)和 [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final)是不错的起点。

## 7. 加速向后量子密码学的迁移

*第一步：为你的后量子密码学（PQC）迁移指定一名负责人，并开始清点，覆盖密钥交换和签名两个方面。*

本月早些时候，美国政府敦促各组织尽快迁移到 NIST 的后量子标准，我们与业内其他公司一起[明确支持](https://www.anthropic.com/news/joint-statement-post-quantum-cryptography)这一指引。我们与 OpenAI 的[联合声明](https://www.anthropic.com/news/joint-statement-cryptography)有更多背景，包括把我们自己的迁移提前到 2027 年上半年、关键系统更早完成的计划。

[NSA 的指引](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/)面向国家安全系统，但对任何安全团队都是很好的起点。先清点你在应用、基础设施和供应商中使用密码学的位置，然后评估风险、排定优先级并实施变更。智能体可以通过扫描代码和配置中的密码库、算法和证书来承担大部分搜索工作，并随系统变化保持清单最新。

NIST 关于[密码敏捷性](https://csrc.nist.gov/pubs/cswp/39/upd1/considerations-for-achieving-crypto-agility/final)的论文讨论了如何过渡到无需大改即可更换算法的系统，这是明智的做法。你的密码学大量存在于你购买的产品中，所以也要向供应商索取时间表。

这项工作依赖于本文的其他项目。一份好的清单、自动化的证书和密钥轮换，以及一条快速安全的生产路径，都会让迁移更短。

## 现在就启动

所有这些项目都需要时间，这正是现在就启动它们的理由。给每个项目一个具名的负责人、一条预算科目和一个跟踪指标：

1. **可观测性：**回答你的 10 个事件问题需要多久。
2. **资产地图：**已验证所有者且有近期更新的资产占比。
3. **韧性：**从零重建一个关键服务需要多久。
4. **补丁：**从披露到生产环境验证修复的中位时间。
5. **安全评审：**已配备强制智能体评审和最新威胁模型的仓库占比。
6. **事件响应：**上一次真实事件或实战演练中，从首条告警到遏制的用时。
7. **PQC：**密码学清单覆盖的系统占比。

即使数字不好看，也要测量你今天的基线，并把结果分享给你的管理层和董事会。你自己的基线通常是预算申请中最有用的证据。

我们仍然乐观地认为，长期来看 AI 会[利好防御](https://www.anthropic.com/news/anthropic-cyber-mission)。智能体能帮上多少忙，取决于它们能触达的数据和你安全发布变更的能力，而这七个项目正是为了改进这两点。

*我们希望听到你在组织里尝试了什么、哪些有效哪些无效、你还需要哪方面的支持。可以联系你的客户团队，或写信到 [cyber-defenders@anthropic.com](mailto:cyber-defenders@anthropic.com)。*
