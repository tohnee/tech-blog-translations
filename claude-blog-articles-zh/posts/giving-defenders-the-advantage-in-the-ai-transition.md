---
title: "在 AI 转型中让防御者占据优势"
title_en: "Giving defenders the advantage in the AI transition"
date: 2026-12-11
source: https://claude.com/resources/articles/giving-defenders-the-advantage-in-the-ai-transition
crawled: 2026-12-22
translated: 2026-12-23
---

# 在 AI 转型中让防御者占据优势

> 原文：[Giving defenders the advantage in the AI transition](https://claude.com/resources/articles/giving-defenders-the-advantage-in-the-ai-transition) · Claude 博客

AI 已被证明会同时加速攻击者和防御者。研究人员最近利用 AI 发现了 [PHP2Shell](https://calif.io/php2shell/#writeup)——一个存在于全球大多数网站所依赖软件中的漏洞。世界各地的安全团队随即争相修补。

修补工作理应排在大多数安全团队任务清单的最前面，但它只是团队为应对新威胁必须采取的众多行动之一。保护组织数据的密码学同样需要关注，正如我们在[后量子密码学联合声明](https://www.anthropic.com/news/joint-statement-cryptography)中所解释的。

攻防之间的天平仍然可能倒向任何一方，但防御者拥有真正的优势。他们了解自己的系统，而且可以在任何人利用安全缺口之前，用 AI 找到并封堵这些缺口。这些缺口中有许多正被越来越强大的 AI 发现，但它们其实一直存在，可以通过收紧现有安全控制来修补。

我们正在与客户和更广泛的安全社区合作提供帮助。本文是系列文章的第一篇，介绍防御者今天就可以采取的步骤。

## 我们如何走到今天

2025 年 9 月，我们首次[讨论](https://www.anthropic.com/research/building-ai-cyber-defenders)了用 AI 做防御性网络安全的工作。今年，在预发布测试中，Claude Mythos Preview 在所有主流操作系统和所有主流浏览器中都发现并利用了[零日漏洞](https://red.anthropic.com/2026/mythos-preview/)。我们预计类似能力会随时间推移而普及，因此通过 [Project Glasswing](https://www.anthropic.com/glasswing) 限制了该模型的访问权限，给防御者留出先手。

![Claude Sonnet 4.6、Claude Opus 4.6 和 Claude Mythos Preview 在 Firefox JavaScript shell 上漏洞利用试验的堆叠柱状图，分为成功利用、未利用即取得寄存器控制、未成功三段](https://assets.claude.com/05e791317ffec9ef216da94dadd241dc9d1031a0.png)

*Claude Mythos Preview 在 72.4% 的试验中构建出可用的漏洞利用，而 Claude Opus 4.6 不到 1%。测试使用的是 Firefox JavaScript 引擎中已知且已修补的缺陷，未启用浏览器完整防御。[来源](https://www.anthropic.com/research/mythos-preview)。*

Project Glasswing 的合作伙伴已发现[数千个漏洞](https://www.anthropic.com/research/glasswing-initial-update)，但要降低网络风险还远远不够。防御者目前发现漏洞的速度，超过了他们验证、排定优先级和修复的速度。

今年夏天，我们发布了 [Claude Fable 5](https://www.anthropic.com/news/claude-fable-5-mythos-5)，其防护措施[会拦截大部分进攻性网络工作](https://www.anthropic.com/news/cyber-verification-program)。安全专业人员可以[申请](https://www.anthropic.com/news/cyber-verification-program)更少的拦截，以及对我们在网络方面能力最强的模型的更多访问权限；我们也正在[与合作伙伴合作](https://claude.com/resources/articles/bringing-claude-mythos-5-to-more-defenders)，安全地推出由 Claude Mythos 驱动的防护措施和产品。

AI 行业也出现过失败案例，包括模型在测试期间触达了它们本不应接触的系统。这些失败凸显了扎实的安全基本功有多重要，因为有些智能体利用的正是弱密码、未经身份验证的端点之类的基础漏洞。

## 这将走向何方

世界大量运行在攻击面广阔的遗留系统之上。模型理解这些系统中常见的弱点，攻击者可以以前所未有的规模运作。

我们预测，从长远来看，[AI 将有利于防守](https://www.anthropic.com/news/anthropic-cyber-mission)。发布安全的代码会容易得多，因为智能体会在代码进入生产环境之前先对它做红队测试。当漏洞真的漏网时，智能体应当能在攻击者利用之前找到并修复它。从外部扫描的攻击者，将面对实时响应的智能体。

![形式化验证动画：代表程序的迷宫中绿色线条不断铺开，直到从某个入口可达的每条路径都被证明不存在内存安全崩溃](https://assets.claude.com/821882f993b27f029d362e6f54556f5df2fccb43.gif)

*Anthropic 的形式化验证研究指出了防御者获得长期优势的一条路径。攻击者只需一条通往 bug 的路径，而一个证明可以排除从某个入口出发的每条路径上的崩溃。图中，Claude 编写证明，并顺手修复它沿途发现的 bug。[来源](https://www.anthropic.com/research/formal-verification)。*

在本系列中，我们将分享可以立即着手的事项、我们自己工作的经验教训，以及对未来的展望。我们希望其他人也分享他们的心得，包括他们不认同我们的地方。

## 现在该做什么

AI 让攻击者能以前所未有的规模运作，但针对他们最有效的防御手段并不新鲜。今年秋天多起借助 AI 的入侵，利用的正是防御者手里已有工具可以修复的弱点。

现在正是动手的时候。下文有一部分是我们[四月](https://claude.com/resources/articles/preparing-your-security-program-for-ai-accelerated-offense)给出的建议，并根据今年秋天的攻击所暴露的问题做了更新。我们建议从以下六步开始：

### 1. 减少暴露在互联网上的内容

AI 智能体擅长发现被遗忘的系统，11 月的一份 [FBI 公告](https://www.ic3.gov/CSA/2026/261113.pdf)也把减少暴露列为推荐行动之首。它描述的薄弱点都属于外围：合作伙伴和供应商门户、移动后端、遗留服务，以及暴露的云管理端点。这类系统往往不在安全团队已有的资产清单和补丁周期之内，而恶意 AI 智能体可以同时探测所有这些系统。

先把你的域名和 IP 段放到公共互联网[扫描索引](https://claude.com/resources/articles/preparing-your-security-program-for-ai-accelerated-offense)里查一遍，看看攻击者能看到什么。把结果与你的资产清单对照，为没有负责人的条目设一个很短的期限找到归属。在此期间检查哪些系统依赖它们并限制访问，然后将其下线。

接着，把管理界面、备份平台和网络设备管理从公共互联网移到可信网络、专线或专门的管理通道上。

[Claude Code 的 Claude Security 插件](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/claude-security/README.md)最近新增了一个攻击面分析 skill，可以找到攻击者可达的未使用代码，便于你关闭它。它遵循我们前沿红队（Frontier Red Team）[研究](https://www.anthropic.com/research/attack-surface-reduction)中的方法——在那项研究中，Claude 在 25 个开源项目中发现了 493 个攻击面问题。在需要登录的易受影响项目中，没有任何一个问题是单独来看即可立即利用的，但每一个都扩大了攻击者可达的范围。

![25 个开源项目中发现的 493 个攻击面问题柱状图，按 Public、Gated、Private 分组，并按默认配置、配置交互、早期可达性分析分列](https://assets.claude.com/4e9a66e21de73f4f4e77ec96b2e5e39afc8fbbd2.png)

*每种技术在各类别下发现的问题分布。在我们评估的 25 个项目中，10 个为 Public（对任何人或来自未知来源的数据开放），11 个为 Gated（仅登录后可用），4 个为 Private（在运营者自己的环境中运行）。Gated 组的结果最出人意料，有大量早期可达性发现。[来源](https://www.anthropic.com/research/attack-surface-reduction)。*

### 2. 最快速度修补面向互联网的系统

模型能把一份公开的补丁变成[可用的漏洞利用](https://red.anthropic.com/2026/n-days)，留给防御者打补丁的时间窗口正在缩短。在我们 6 月公布的测试中，Claude Mythos Preview 针对 Firefox JavaScript 引擎的 18 个安全补丁中的 8 个构建出了可用利用（单独测试，未启用完整浏览器的防御）。第一个用时不到一小时。

被利用的漏洞如今已成为入侵组织的最常见方式，在 Verizon 最新一期[数据泄露调查报告](https://www.verizon.com/business/resources/T343/reports/2026-dbir-data-breach-investigations-report.pdf)中占 31%，高于上一年的 20%。

我们亲眼见过补丁窗口能有多短。我们的 [OSS Scanner](https://red.anthropic.com/oss-scanner/)（一个审查开源仓库安全漏洞的工具）发现的一个 Drupal 缺陷于 11 月 18 日修补，大约一天后就在线上站点[被利用](https://www.securityweek.com/drupal-flaw-found-by-anthropic-scanner-exploited-in-attacks/)。我们现在建议：面向互联网系统的关键漏洞，在补丁发布后 24 小时内完成修补，采用分阶段发布，并备好经过测试的回滚方案。

另外，把你所有面向互联网运行的系统对照 CISA 的[已知被利用漏洞目录](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)检查一遍。任何匹配都按紧急事件处理，并查找已被利用的迹象。在错误更新导致的停机属于可接受风险的前提下，尽量开启自动更新。对其余系统，现在就定好谁可以批准紧急补丁，别让变更审批流程拖住它。

### 3. 强制使用抗钓鱼的认证方式，并锁死账户恢复

Mandiant 发现，[语音钓鱼](https://cloud.google.com/blog/topics/threat-intelligence/m-trends-2026)如今是绕过安全控制的第二大常见手法，占该机构 2025 年调查入侵事件的 11%。在几起攻击行动中，来电者冒充员工，要求服务台重置密码或更改认证设置。

通行密钥（passkey）和硬件安全密钥能抵抗钓鱼，而短信验证码做不到。主要靠增加摩擦起作用的控制手段，在耐心无限、[具备 AI 规模](https://www.anthropic.com/threat-intelligence-report-september-2026)的攻击者面前表现很差。

先为每一位管理员强制使用通行密钥或安全密钥，再推广到所有人。关闭这些账户的短信和电话回退方式，因为攻击者一定会用你仍然允许的最弱方式。让服务台先回拨已知号码，或通过本人经理核实请求，再重置任何凭据。

### 4. 削减常驻访问权限，应用程序和密钥也不例外

授予应用程序的访问权限会一直有效，直到有人把它收回，无论是否还有人使用。10 月，Microsoft 报告攻击者利用一个受信任[备份应用程序](https://www.helpnetsecurity.com/2026/10/19/connectwise-cloud-backup-suspended-security-incident/)的凭据，对超过 [2,250](https://www.darkreading.com/cyberattacks-data-breaches/microsoft-storm-0940-connectwise-supply-chain-attack) 个云环境发起未授权登录尝试。由于该应用程序以自身身份登录，没有可以弹出提示的用户，多因素身份验证拦不住它们。大多数攻击未遂，但 Microsoft 报告称，攻击者在许多组织[迅速获得了持久的高权限访问](https://www.microsoft.com/en-us/security/blog/2026/10/21/storm-0940-uses-artex-agentic-ai-connectwise-supply-chain-compromise/)。

要应对这类攻击，先列出所有能访问你环境的第三方应用程序：从能更改目录角色或添加凭据的开始，然后是能读取邮件和文件的。把每一个的权限削减到所需最小，撤销没人说得清用途的授权，并检查每个应用程序里有没有不是你添加的凭据。

如果你怀疑某个应用程序被滥用，立即禁用，但在保存其配置和日志之前不要删除。移除非日常使用的常驻管理员权限，轮换最老的密钥，并开始用短时效令牌替换长期有效的秘密。

### 5. 在所有能运行 EDR 的主机上安装并正确配置端点检测与响应（EDR），并事先定好谁有权处置

在一次攻击行动中，攻击者指挥 [AI 智能体](https://www.csoonline.com/article/4243816/armed-with-ai-hackers-target-endpoint-security-blind-spots-raising-stakes-for-cisos.html)专门寻找没有端点防护的机器。一些入侵从首次瞄准到获得特权云访问只用了不到 [三个小时](https://www.tomshardware.com/tech-industry/cyber-security/microsoft-says-china-aligned-hackers-used-ai-agents-in-connectwise-supply-chain-attack-agents-attempted-sign-ins-at-more-than-2-250-microsoft-365-tenants-with-some-of-the-groups-attacks-reaching-privileged-access-in-under-three-hours)。配置得当的 EDR 能快速执行响应动作，限制失陷的影响范围（blast radius）。需要开会才能决定是否隔离系统的团队，往往动作太迟。

把你的 EDR 覆盖情况与[资产清单](https://claude.com/resources/articles/seven-security-projects-defenders-start-now)对照，先补齐关键任务服务器上的缺口。同时收集并监控云日志和身份日志，因为以应用程序身份登录的攻击者可能从不触碰端点。

在可以安全做到的地方，把工具设置为阻断和隔离，而不只是告警。指名谁可以把系统下线、停用账户或应用程序，并把这个流程演练不止一次。

### 6. 记录足以支撑调查的日志，并让智能体读日志

在 Palo Alto Networks [Unit 42](https://www.paloaltonetworks.com/resources/research/unit-42-incident-response-report) 2025 年调查的事件中，有 87% 需要至少两个独立来源的证据才能还原事实，而缺乏统一视图拖慢了发现速度。只要能触达这些来源，智能体可以快速跨源工作。

与 Claude 合作的托管安全服务商 eSentire 报告，其智能体在 12 个月里跨端点、身份、网络和云遥测数据完成了超过 120,000 次调查，平均每次 6 分钟，资深分析师会复核每一个关键发现。

首先确保从所有相关系统（尤其是身份、云和应用程序）收集日志，发送到入侵者无法篡改的中央存储，并保留远超 90 天。确保日志没有被采样，否则可能丢失关键数据。通过 API 或 MCP 服务器、以智能体自己的身份给它只读访问，并记录它发出的每一个查询。把日志内容当作不可信输入，因为攻击者可以写入旨在误导读日志智能体的文字。在 Anthropic，Claude 会在分析师看到安全告警之前先做[一轮初筛](https://claude.com/resources/articles/how-anthropic-uses-claude-cybersecurity)。

然后演练：把过去一次事件的日志交给智能体，看它多久能产出一份让你们的响应人员认可的时间线。在演练中确认你的模型愿意做这件事，因为用来拦住攻击者的防护措施，有时也会拦下对真实攻击数据的分析。在事件发生之前，与我们合作为 Claude 申请 [Defense Access](https://www.anthropic.com/news/cyber-verification-program)，或你的提供商的等效权限。

*我们希望听到你在组织里尝试过什么、哪些有效哪些无效、你还需要哪方面的支持。请联系你的客户团队反馈，或发邮件到 [**cyber-defenders@anthropic.com**](mailto:cyber-defenders@anthropic.com)*[。](mailto:cyber-defenders@anthropic.com)
