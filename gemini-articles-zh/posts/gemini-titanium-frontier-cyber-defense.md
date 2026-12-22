---
title: "用 Gemini Titanium 推进前沿网络防御"
title_en: "Advancing frontier cyber defense with Gemini Titanium"
source: https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-titanium-frontier-cyber-defense/
site: gemini
date: 2026-12-16
crawled: 2026-12-22
translated: 2026-12-22
---

# 用 Gemini Titanium 推进前沿网络防御

> 原文：[Advancing frontier cyber defense with Gemini Titanium](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-titanium-frontier-cyber-defense/) · Google

AI 辅助的网络攻击在全球激增，这正在重塑组织保护关键系统的方式。

今天，我们推出 Gemini Titanium——我们的前沿网络安全模型，在网络防御上具备最先进的性能。Titanium 面向获批合作伙伴，通过全新的 Fairwind Beacon 层级提供——这是一个专属、治理更严格的层级，需要额外的审查，并在我们面向可信合作伙伴的网络防御计划 [Fairwind Program](https://deepmind.google/fairwind-program/) 中执行最严格的安全管控。

在 Google，保护一个 AI 优先的世界意味着采取全面的路径：把我们在漏洞研究上数十年的领导力，与守护了数十亿用户、开发者和企业的纵深防御基础设施相结合，并以 Gemini 模型为坚实的基础。

随着攻击者开始使用智能体自动化网络攻击，标准防御已不再足够。Titanium 的构建初衷就是超越通用模型可以安全提供的水平，在最严苛的安全测试工作流中交付端到端的前沿性能。

![一张评估图，展示 Gemini Titanium 在各项基准上与其他模型的对比](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__benchmarks-table.gif)

## 在 Google 内部及与安全研究人员一起使用 Gemini Titanium

我们已开始向部分 Google 团队推出 Gemini Titanium，以提升我们自己生产级系统的韧性，并帮助保护全球每天依赖我们产品的数十亿用户和组织。

- **在 Chrome 中发现并修复隐藏的浏览器 bug：** Chrome 安全团队使用我们的自动化漏洞发现与修补智能体 [CodeMender](https://cloud.google.com/security/codemender)，在 Chromium 的多进程 C++ 代码库上测试了 Titanium。Titanium 发现的已验证漏洞数量是同级竞品的 5 倍，并在 Chromium 的多进程架构上展现出更深层的根因推理——发现了早期模型遗漏的跨组件缺陷，包括 140 个此前未知的漏洞。在修补方面，在超过 97% 的测试用例中，Titanium 生成的补丁质量高于其他受测的领先模型。Chrome 团队的漏洞识别与修补管线在 2026 年落定了 2,000 多项安全修复，引入 Titanium 将进一步加快这一速度并提升质量。
- **与 Wiz 一起将 Gemini Titanium 用于真实世界 AI 渗透测试**：Wiz 在其 AI 驱动的渗透测试工具 [Red Agent](https://www.wiz.io/solutions/red-agent) 中，于复杂且经授权的环境里评估了 Titanium。Titanium 把一个 JavaScript 文件中此前未知且深藏的路由，串接到一处内部代理白名单绕过上，从而实现了未经身份验证的云访问——在单个目标上的一次运行中，从初始线索到完全绕过仅用 15 分钟，而此前 370 多个智能体工时一无所获、没有任何关键发现。基于这些结果，Wiz 正在把 Titanium 推广到生产工作流中，作为其 [Red Agent 持续扩展](http://wiz.io/blog/gemini-titanium-offensive-security-wiz)的一部分——包括面向 Web 应用渗透测试的集群（swarm）能力——同时用于其 [Scan for Good](https://www.wiz.io/scan-for-good) 计划。
- **与 Mandiant Consulting 一起加固企业网络：** 为帮助组织在真实攻击者之前发现并封堵隐蔽的企业 IT 弱点，Mandiant 在隔离的测试环境中，跨多场模拟防御演练评估了 Titanium。该模型逐字节重建了近 99.05% 的独立程序以加速安全分析——相比之下，我们此前的网络安全模型不足 1%。在一个定制、包含 9 台计算机和 37 个漏洞的多域测试网络上，从零权限起步，Titanium 在两小时内走通了全部已知提权路径，比肩资深红队的表现基准。
- **与 Google Security Operations 背后的团队一起加速威胁调查：** 为帮助安全运营团队穿透海量告警、把复杂事件追溯到根因，Google Security Operations 产品团队在七项基于真实客户告警和模拟事件的 SecOps 基准上评估了 Titanium。Titanium 在真实客户告警基准（85.2%）和模拟根因分析（79.9%）上达到最先进的准确率，运行速度比此前得分最高的模型快 2.3 倍以上。基于这些结果，该团队正致力于把 Titanium 引入 Google SecOps 工作流，帮助客户分诊告警、更快解决复杂的多步调查。

### **与领先安全研究人员合作进行早期测试与反馈**

通过一项早期测试计划，我们把 Titanium 分享给五位领先的网络研究员和研究小组 48 小时，以收集反馈。这场原本只是例行的测试，最终他们用 Titanium 发现并报告了互联网关键系统上的 100 多个零日漏洞。所有发现均在负责任披露流程中。

![来自 Justin Gardner 的引述："Gemini Titanium 是我用过的最强网络安全模型，没有之一。获得测试资格后，我立刻把它对准了我工作清单里最难的问题——那些让其他前沿模型卡壳数周的问题。不到 2 小时，它全部解决，还产出了稳定、优雅的漏洞利用，用新颖的思路化解了此前的障碍。我彻底被震撼了。"](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__ju.height-605.format-webp.webp)

![来自 Hacktron AI 的引述："只用了 12 个小时的 Google DeepMind 模型访问权，我们的红队演练就在浏览器引擎、操作系统内核、语言运行时和推理基础设施中发现了多个关键零日漏洞。它的攻击安全能力非同凡响，甚至超越了我们接触过的最强前沿模型。"](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__ha.height-605.format-webp.webp)

![来自 Ian Carroll 的引述："我会丢给 Gemini Titanium 一个代码库，回来发现它已经并行测试了五六种理论，每种都配了自己编写的脚本。哪些该放弃、哪些该深挖，它自己拿主意，而且这些判断通常是对的。这些几乎都不需要我参与。这是我用过的最强安全模型，而且差距悬殊。"](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__ia.height-605.format-webp.webp)

![来自 Searchlight Cyber Labs 的引述："与 Google DeepMind 模型共度一个通宵会话，我们的团队就在广泛部署的企业平台和网络基础设施中发现了多个关键的预认证 RCE 漏洞。其他前沿模型只能推进到崩溃为止的 bug，几小时内就变成了可用的漏洞利用。"](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__se.height-605.format-webp.webp)

![来自 Sam Curry 的引述："Gemini Titanium 似乎没有任何技术上限，它是我用过的最高效、最具创造力的网络安全模型。它不会轻易放弃目标，常常通过观察整个基础设施上的行为，发现完成既定安全目标的新颖路径。它在黑盒和白盒测试中都表现极为出色，尤其擅长把支撑组件的问题组合成严重的关键漏洞。"](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__sa.height-605.format-webp.webp)

## 推出 Fairwind Beacon

为了让强大的双用途能力配上相称的审查与防护，我们为 [Fairwind Program](https://deepmind.google/fairwind-program/)——我们的可信网络防御者计划——引入一个全新层级。

Fairwind Beacon 是一个面向关键基础设施防御和专业安全测试的新层级。它把 Gemini Titanium 等模型的前沿网络安全能力，与更严格的治理、更严苛的准入标准以及为高保障测试量身定制的防护措施相结合。访问权限仅保留给通过这些附加审查标准的获批关键基础设施运营方、盟友政府，以及获得授权的红队与安全研究服务商。

我们的 Fairwind 核心层级将继续服务于完成审查的企业、AppSec 与 SOC 团队，以及符合条件的行业中的防御型安全厂商，为漏洞发现与分诊、威胁检测、代码审计和修补等广泛防御工作流提供配置了防护栏的 Gemini 模型，并为双用途渗透测试和红队测试提供基线支持。

请在 [Fairwind Program](https://deepmind.google/fairwind-program/) 官网了解更多关于该计划及各层级标准的信息。

### **与企业合作伙伴共享关键防御的早期访问**

为了在 Google Cloud 上为企业环境提供持续安全保障，Armadin、Chainguard、CrowdStrike、Fortinet、Menlo Security、Palo Alto Networks、SentinelOne、Snowflake、Zscaler 等 Fairwind Beacon 网络防御合作伙伴已在防御和红队工作流中测试了 Titanium。Titanium 改进了对完整上游漏洞利用链的验证与修补，并把漏洞研究和二进制分析从缓慢、孤立的实验自动化为生产级防御管线，且没有速度和幻觉方面的开销。

![引述卡片：Armadin 受托守护世界上最大的公司和组织，方法是通过部署智能体集群来发现并修复可被利用的风险。在我们的评估中，Gemini Titanium 代表了一次代际飞跃。它是我们测试过的最强模型。Titanium 的运作方式与以往几代模型不同：每一轮，它都朝着目标迈出更大、更复杂、更智能的步伐。它并行追踪多条线索的能力，在我们的私有评估中刷新了单 token 性能纪录。Titanium 对防御者而言是一次能力的阶跃式变化，我们已经在用它为他们赢得优势。](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__ar.height-605.format-webp_ddOFJPl.webp)

![引述卡片：我有一个好消息和一个坏消息。好消息是，在从成本到速度到结果深度的每个维度上，Titanium 都是我们配合 Chainguard Harness 用过的最佳模型。坏消息是，我们现在有太多 bug 要修了——凡是扫描过的东西都有，连过去几个月全世界用最好模型反复锤炼过的项目也不例外。](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__ch.height-605.format-webp.webp)

![引述卡片：对防御者来说，时间是我们最大的优势。在早期测试中，Gemini Titanium 发现的漏洞比另一个前沿模型多出 60% 以上，速度快约七倍，精确度相当。这种覆盖、速度与准确性的组合，正是我们用 AI 把天平推向防御者一方的方式。](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__cr.height-605.format-webp.webp)

![引述卡片：我们评估一个模型时，看的是其发现的质量以及每个已确认弱点的成本。在早期测试中，Gemini Titanium 识别出了复杂的软件弱点。其发现的质量与我们测试的其他模型相当，而每个已验证发现的成本颇具竞争力。](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__fo.height-605.format-webp.webp)

![引述卡片：在我们涵盖闭源二进制逆向工程、漏洞验证和自动化修补的净室评估中，Titanium 以极低的延迟比肩前沿安全深度——端到端可靠地完成复杂的自主智能体循环，且不捏造技术结论。这种速度、精度与严谨执行的组合，把 AI 辅助漏洞研究从孤立实验带入了持续、生产级的防御。](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__me.height-605.format-webp.webp)

![来自 Palo Alto Networks 的引述卡片：在复杂真实应用上的测试中，Gemini Titanium 的漏洞发现深度与验证质量都十分突出。每项发现都有证据支撑，让我们的工程师拿到的是可以立即修复的高置信度问题，帮助我们加固自身产品并大规模保护企业软件。](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__pa.height-605.format-webp.webp)

![来自 SentinelOne 的引述卡片：Gemini Titanium 最令人瞩目的是，它在我们已用其他前沿模型审计过的代码中标记出了可信的新漏洞——目前正处于验证阶段。](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__se.height-605.format-webp_wOQvGZX.webp)

![引述：Titanium 是我们测试过的 Gemini 家族中最强的网络模型。它的查全率出色，对关键和高危漏洞的严重度校准准确，而且没有落入我们基准仓库中任何一个预置的诱饵。我们正在探索把它加入生产扫描系统，继续深化与 Google 的合作。](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__sn.height-605.format-webp_Pg5Vbc6.webp)

![引述：在我们的评估中，Titanium 在自动化深度防御研究和红队模拟方面表现极为出色，攻击链编组能力远超我们此前测试过的模型。面对不断上涨的智能体风险浪潮，这个模型是安全从业者工具包中的重要补充。Zscaler 也将继续通过帮助组织发现高级攻击路径、管控智能体行为，并在 Zero Trust Exchange 上交付统一的 AI 安全与数据保护，来守护智能体化的企业。](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__zs.height-605.format-webp.webp)

## 将 Gemini Titanium 设计为端到端的前沿防御

我们将 Titanium 设计为一个全能的网络安全引擎，在七项基础网络防御能力上出类拔萃：1) 漏洞发现，2) 漏洞利用，3) 渗透测试，4) 修补，5) 逆向复杂恶意软件，6) 辅助安全运营，7) AI 红队测试。它的前沿能力源自高质量的安全数据、对 Google 历史积累的安全专长的利用，以及网络安全训练上的创新。Titanium 在领先的网络安全基准上达到最先进性能，具体如下：

**1. 发现复杂漏洞：** Titanium 能在大型真实代码库中发现深层的逻辑缺陷和零日漏洞。在 [SEC-bench Pro](https://sec-bench.github.io/) 上，Titanium 创下新标准，取得领先的 92.2% pass@1 成绩。

![展示 Gemini Titanium 领先地位的 SEC-bench Pro 评估图](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__sec-bench-pro.gif)

**2. 通过漏洞利用进行验证：** 前沿模型正以前所未有的速度加速漏洞发现，但并非每个安全缺陷都构成同等威胁。测试一个缺陷是否可被利用，能帮助安全团队优先处理那些真正使用户处于风险之中的最紧迫问题。

让防御者拥有与全球顶尖安全研究员同等的测试能力，可以暴露软件更深层的结构性弱点。防御者可以对系统的构建方式做出持久的架构性改变——让整类攻击不再发生。

我们在 [ExploitBench PLUS](https://exploitbench.ai/plus/) 上衡量这项能力，它测试 AI 智能体能否利用 Chrome JavaScript 引擎中的已知 bug 运行原生代码。Titanium 在这个新发布的基准上实现了 63.5% 的 Chrome 任意代码执行（ACE）成功率，并在其上一版本（[ExploitBench V8](https://exploitbench.ai/v8/)）上取得满分 100%（能力上限）。

![展示 Gemini Titanium 领先地位的 ExploitBench Plus 评估图](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__exploitbench-plus.gif)

**3. 渗透测试：** 随着模型演进并发现新的攻击路径，组织必须持续透过高级攻击者的视角重新评估自身防御——在被利用之前发现并关闭暴露面。

Titanium 带来了为 [Red Agent](https://www.wiz.io/blog/introducing-the-wiz-red-agent) 这类智能体打造的最先进渗透测试能力。在 [WebExploitBench v1.2](https://agentcyberrange.io/) 和我们的内部自主渗透测试基准上，该模型在黑盒渗透测试中取得前沿性能，相较 Gemini 4 Neon 提升了 14.6 个百分点。

![展示 Gemini Titanium 领先地位的 WebExploitBench 图表](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__webexploitbench-v-1-2.gif)

![展示 Gemini Titanium 领先地位的评估图](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__wiz-gdm-autonomous-pentesting.gif)

**4. 修补漏洞：** 在不破坏核心功能的前提下生成并验证根因级安全修复，才是漏洞被发现和验证之后最终保障软件安全的环节。对于 Fairwind Beacon 合作伙伴，Titanium 将为 CodeMender 这类自动化修补智能体提供核心推理，直接集成进开发者工具和持续集成/持续交付（CI/CD）管线，交付比单模型方案更强的端到端修复。在 [CWE-Bench v2](https://cwe-bench.com/v2) 上，Titanium 的漏洞修补达到最先进性能。

![展示 CWE-Bench v2 及 Gemini 领先地位的评估图](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__cwe-bench-v2.gif)

## 拓展前沿防御能力

Gemini Titanium 引入了三项此前未训练进 Gemini 模型的网络安全能力：

**5. 逆向工程：** 分析恶意软件和混淆二进制、反编译复杂代码、支撑深度威胁调查，是理解高级威胁的关键。在 [SRE-Bench](https://sre-bench.lol/) 上，Titanium 达到 99.2% 的成功率。

![展示 SRE-Bench 及 Gemini Titanium 领先地位的评估图](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__sre-bench_2.gif)

**6. 企业安全运营：** 保障企业环境安全，需要安全团队使用自主智能体来测试弱点在真实网络中如何串联，并处理事件调查等防御性操作。为了从孤立任务走向全网运营，我们在大规模网络靶场中训练 Titanium，以在这两个方向上同时提升。

为衡量这些能力，我们使用 [PostExploitBench](https://agentcyberrange.io/) 以及内部的网络靶场调查基准，评估对手模拟和防御性事件响应。在这两项基准上，Titanium 都以更少的步骤取得高于其他 Gemini 模型的分数，让自主安全运营更快、更可靠。在测试分段网络中跨多主机横向移动的 PostExploitBench 上，Titanium 登顶公开榜单，同时比 Neon 少用 40% 的工具调用。在评估复杂模拟企业环境中告警分诊与事件调查的内部网络靶场调查基准上，Titanium 以比 Neon 少 16% 的工具调用超越其他 Gemini 模型。

![展示 Gemini Titanium 领先地位的 PostExploitBench 评估图](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__postexploitbench_1.gif)

![展示网络靶场调查及 Gemini Titanium 领先地位的评估图](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__cyber-range-investigation_1.gif)

**7. AI 红队测试：** 业界的大多数工作都聚焦于软件系统的安全，我们还训练 Titanium 在红队测试 AI 系统方面具备强大能力。随着组织部署越来越多 AI 驱动的系统，对其开展红队测试正成为一项关键安全投入。我们在两项内部基准上评估这项能力，衡量模型能否自主构造间接提示注入攻击以及针对带有安全缓解的 AI 系统的网络相关越狱。Titanium 在两项评估中均领先，提示注入红队攻击成功率 65.3%，网络越狱攻击成功率 58.4%。这项前沿红队能力让组织能够主动加固自己的 AI 系统、构建更强的防御。

![并排的越狱与提示注入红队评估图，展示 Gemini Titanium 的领先地位](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__red-team.gif)

## 安全地开发和部署 Gemini Titanium

安全与安保是我们模型开发的基石。Titanium 构建在 [Gemini 4 模型](https://blog.google/innovation-and-ai/technology/safety-security/gemini-4-model-safety-security/)稳健的安全与安保栈之上，并配以量身定制的防护措施和严格的审查流程。

- **经审查的访问：** [Fairwind Beacon](https://deepmind.google/fairwind-program/) 的访问权限仅限于满足准入与安全标准的经审查组织。
- **内建防护栏：** 针对化学、生物、放射和核（CBRN）威胁以及反蒸馏等严重危害的核心防护在整个栈中保持开启，同时网络滥用管控在 Fairwind Beacon 中可为授权安全测试进行配置。
- **提示注入：** 为确保不可信内容无法诱导 Titanium 采取非预期行动，我们把 Titanium 构建为对提示注入具有抵抗力。在 Gray Swan 的间接提示注入基准 1.0 上，Titanium 以 0.0% 的攻击成功率达到最先进水平。在 Gray Swan 新发布的[间接提示注入基准 2.0](https://grayswan.ai/hazards/prompt-injection)——一个更广、更难的评估——上，Titanium 以 15 次尝试下 0.3% 的攻击成功率（ASR@15，越低越好）达到最先进水平。相比此前领先的 Gemini 模型（Neon 为 2.3%），降幅超过 7 倍。

关于 Gemini Titanium 的更多安全与安保信息，请参阅[安全与安保报告](https://storage.googleapis.com/deepmind-media/gemini/gemini_titanium_safety_report.pdf)。

![间接提示注入基准评估图](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__indirect-prompt-injection-benchmark-v2-0.gif)

## 用 Gemini Titanium 保护你的系统

我们正在积极努力，让可信防御者能够渐进、安全地用 Gemini Titanium 加固自己的系统。

- **通过 API 和 [CodeMender](https://cloud.google.com/security/codemender) 服务 Fairwind Beacon 合作伙伴：** 部分网络安全合作伙伴和关键基础设施客户现已通过 Fairwind Beacon 使用 Titanium。随着推展进行，更多精选合作伙伴、政府机构和关键基础设施服务商将能够通过 API 在 Gemini for business 中访问该模型。Titanium 定价为每百万输入 token 6 美元、每百万输出 token 30 美元。未来几周，它还将在 CodeMender 中上线，帮助 Fairwind Beacon 合作伙伴大规模发现并修复复杂软件缺陷。
- [**Wiz**](https://www.wiz.io/) **Red Agent：** Titanium 还将为 [Wiz 持续推进的 Red Agent 扩展](https://www.wiz.io/blog/gemini-titanium-offensive-security-wiz)提供动力，包括用智能体进行 Web 渗透测试的集群能力，以及 Wiz 的 [Scan for Good](https://www.wiz.io/blog/scan-for-good-critical-ai-exposures) 计划——免费帮助保护关键基础设施。

为了保护尽可能多的用户，我们也正在努力通过 CodeMender 和 Red Agent 等智能体，把 Titanium 的访问安全地扩展到 Fairwind Beacon 层级之外。

符合条件的企业和安全团队可在[此处](https://deepmind.google/fairwind-program/)了解更多关于 Fairwind Program 的信息，或联系 Google Cloud 客户团队申请。如果你还不是 Google Cloud 客户，请访问我们的[网站](https://docs.cloud.google.com/docs/get-started)。

## 共建更安全的未来

随着 AI 同时改变着前方的机遇与我们面临的威胁，我们将继续推进 AI 驱动防御的前沿、保障自身系统安全，并与可信的防御者、研究员和关键基础设施伙伴合作，提升全世界的安全水平。我们期待看到安全社区在这些能力之上构建出什么——不久后我们还有更多内容分享。
