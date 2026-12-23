---
title: "通往 AI 原生 SDLC 之路：从哪里开始、如何开始"
title_en: "The path to an AI-native SDLC: where and how to start"
date: 2026-12-17
source: https://claude.com/resources/articles/the-path-to-an-ai-native-sdlc-where-and-how-to-start
crawled: 2026-12-22
translated: 2026-12-23
---

# 通往 AI 原生 SDLC 之路：从哪里开始、如何开始

> 原文：[The path to an AI-native SDLC: where and how to start](https://claude.com/resources/articles/the-path-to-an-ai-native-sdlc-where-and-how-to-start) · Claude 博客

Claude.com 上最受欢迎的文章——[AI 原生 SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook)——为企业管理软件开发生命周期在每个阶段（计划、设计、构建、测试、部署、维护）都由 AI 全面赋能时的样子，绘制了一幅全面而实用的蓝图。目标是确保一个阶段的加速不会卡在另一个阶段上。

![工作流经六个 SDLC 阶段的动画示意图。代码在 Build 阶段几分钟内写完，然后在 Deploy 阶段等待数天，被评审队列、变更委员会和发布窗口拖住。](https://assets.claude.com/e06aa338c47e34675821feb136bfa08c9494c038.gif)

***只加速一个阶段是不够的。**AI 辅助编码让更多工作流动起来，却堆积在代码评审和发布证据处。*

它的写作依据是[我们在 Anthropic 的经验](https://claude.dev/blog/solving-code-review-at-anthropic/)——我们节奏很快——以及我们与正在进行大刀阔斧转型的大型受监管企业的合作。治理和可审计性是每一步中必不可少的组成部分。

自它发布以来，有两件事促使我们扩展它的指引：

1. 我们与更多团队合作过，它们在成熟度、技术债务、预算和组织结构上各不相同。
2. 我们发布了 [Claude Ship](https://claude.com/product/claude-ship)，并对 [Claude Security](https://claude.com/product/claude-security) 做了重大更新，为团队提供了从构建到维护精简流程的更多可选方案。

原文和免费的 [Claude Academy 课程](https://academy.claude.com/courses/ai-native-sdlc-playbook)仍然是理解最终状态的最佳入口——本文将更深入地探讨我们在这个话题上从技术和业务负责人那里最常听到的问题：“我们该怎么开始？”

我们将介绍这一演进的先决条件，以及确定从哪里入手的三个步骤，让你能展示有意义的进展（并在这份进展之上继续构建）。

![从首次使用 Claude Code 到 AI 原生 SDLC 的三步示意图。开始之前：让它成为团队习惯。第 1 步：就目标达成一致。第 2 步：找到你的瓶颈。第 3 步：修复你选定的瓶颈。第一个变更上线后，清除一个瓶颈，再找下一个。](https://assets.claude.com/b4b0f7cccf71c3fe4de56d7b8e7e831746480565.png)

你不必一次改变一切。找到工作等待最长的阶段，用一个团队修好它，然后进入下一个。先从先决条件说起。

## 开始之前：先决条件

当以下说法对至少一个团队成立时，你就为第 1 步做好了准备：

**1. 团队每周在真实工作中使用 Claude Code。**换句话说，构建阶段先行。如果你是首次推广 Claude Code，要把配置变简单。[Stripe 以零配置的方式向 1,370 名工程师部署了 Claude Code](https://claude.com/customers/stripe)，在每位开发者的机器上即刻可用。

**2. 智能体能够阅读和检查你的代码库与工单系统。**从一个 Claude 更容易带着完整上下文行动的仓库开始。比如，一个有已修正合并的仓库地图和一份简短共享 `CLAUDE.md` 的仓库。确保你能追踪那里的所有会话，以便产出评估（eval）来迭代下游。Claude 还应能连接你的编码团队所使用的工具，无论是内部工具还是第三方插件。

你还需要审视不同功能如何与你的技术栈配合。例如，[Code Review](https://claude.com/resources/articles/code-review-is-now-generally-available) 是 [Claude Ship](https://claude.com/product/claude-ship) 的一部分，需要 GitHub 仓库和 Claude Team 或 Enterprise 套餐。Claude Ship 不支持 Zero Data Retention、HIPAA 配置或客户自管加密密钥。弄清你的团队是直接使用 Claude 还是通过云提供商使用。确定哪些东西必须留在你的网络内。有些功能[取决于提供商](https://code.claude.com/docs/en/feature-availability)，所以要在选择工具之前决定。

![Claude Ship 动画示意图。Code Review 在 PR 上发现问题，PR Steward（beta）推送修复，Claude Approvals（beta）按团队策略批准，直到 PR 可以合并。](https://assets.claude.com/661fd2a607b0192047ecec819716174113fd5443.gif)

**3. Claude Code 会话[导出遥测数据](https://code.claude.com/docs/en/monitoring-usage)到你已在监控的系统。**你可以看到每个团队的用量、成本和工具失败情况。这些数据帮助你识别瓶颈、构建业务案例，并快速发现技术问题。

**4. 在给智能体更多自主权之前，先限制它们能触达的范围。**Claude Code 的沙箱限制 shell 命令能写入的位置和能访问的站点。在我们的内部使用中，沙箱[把权限提示减少了 84%](https://www.anthropic.com/engineering/how-we-contain-claude)。Anthropic 的工程师在远程虚拟机（VM）上编码，智能体只能访问[一份经批准的目的地清单](https://claude.com/resources/articles/how-anthropic-secures-its-ai-native-software-development-lifecycle)。[企业级编程智能体安全指南](https://claude.com/resources/articles/enterprise-guide-to-securing-coding-agents)提供了详细的最佳实践指引。

**5. 你在技术上为成功做好了准备。**测试和构建一条命令就能跑起来，让 Claude 能检查自己的工作。如果你在手工重复某项代码检查，把它做成一个[验证 skill](https://claude.com/resources/articles/building-verification-loops-in-claude-code-with-skills)。Claude 能通过你的团队设计的工具（比如一个 [MCP 服务器](https://code.claude.com/docs/en/mcp)）查询至少一个内部系统。这给了 Claude 关于你的技术栈、公司和领域的内部知识。

**6. 有一名直接责任人（DRI）或一个特定团队负责推广**，并且一位高层领导者已同意担任整个倡议的倡导者。

## 第 1 步：就总体目标达成一致

工程、安全、产品和发布必须对齐到相同的目标和期望结果上，否则团队可能开始相互掣肘。你也可以设定阶段性的特定目标，但总体目标有助于聚焦努力和范围。

### 设定可衡量的目标

为速度选一个数字，为质量选一个数字。前者用于识别瓶颈，后者确保额外的速度不是靠牺牲最终产出的完整性换来的。

示例

### 一个有效目标设定的例子

在接下来 30 天里，从工单到部署的中位天数将从 20 天降到 15 天，且回归率（回退 PR 数除以总合并 PR 数）不上升。

Claude Code 团队的目标是[大多数 PR 最多一人参与即合并](https://claude.dev/blog/solving-code-review-at-anthropic/)（含作者本人），且回退和事故不增加。

从 6 月到 9 月，合并到 Claude Code 代码库的 PR 翻了一倍以上，而我们必须回退的占比下降了超过 40%。

[Intercom](https://www.intercom.com/blog/ai-is-approving-our-pull-requests-heres-how-we-made-it-safe) 用了略微不同的速度与质量指标：研发（R&D）全员人均合并 PR 数，以及破坏性代码变更造成的停机时间。

注

### 用 PR 作指标：优点与缺点

对大多数团队来说，PR 是一个容易获得的指标，能提供生产力的方向性感，但它并不完美。在速度上，我们看到更多组织开始关注“有效产出”这类力求更好衡量已交付代码价值的指标。例如，Salesforce 与 Stanford 共同创建的[有效产出](https://www.salesforce.com/news/stories/agentic-shift-for-salesforce-engineers/)指标会考察每次提交的质量、复杂度和投入。

### 设定你的风险等级

每个组织衡量和容忍风险的方式各不相同。这是关键一步，因为就像质量目标一样，它为你能移除哪些瓶颈划定了必要的约束。

让一位资深工程师和你的控制所有者把近期的变更连同理由分进三份清单：探索、常规和关键。理想情况下，这些决定应来自对行业法规和影响范围的审视，也来自对过往事故、问题、回退和前向修复（fix forward）数据的分析。

尽管听起来显而易见，还是要说：如果团队不去努力让更多变更走向更少的人工批准，瓶颈就会一直在。这应当成为明说的目标。而常见的误解是，这意味着企业要承担更多风险。

如果每个变更都得到同等水平的评审，瓶颈不会消失。目标是把评审者的注意力集中到风险最高的变更上，并在数据支持时减轻对低风险变更的评审。

要达到这一步，先从更强的防护开始。先部署防护栏（guardrail）来监控变更，并用 AI（比如代码评审）减轻评审者的负担，然后再减少批准。

正如[《我们的 PR 每 45 天翻一番，代码评审如何跟上》](https://claude.dev/blog/our-prs-doubled-every-45-days/)一文所述，Claude Code 团队用一个分类器根据其对产品和风险的描述来识别高风险变更（目前可以用处于 beta 的 [Claude Approvals](https://code.claude.com/docs/en/approvals-classifiers) 来做这件事）。他们还做了一些设计选择，比如开始精简 Claude Code CLI 的启动路径，把风险隔离在更小的组件中。

注

### 仍然可以由人来批准每一次变更

这些清单告诉那个人该看得多仔细。同一场迁移在一个代码库里风险低，在另一个代码库里可能风险高。在第 3 步，你可以测试低风险变更是否能安全地减少批准。

例如，Block 一次迁移可能会合并上千个由智能体编排的 pull request。但他们的 AI 能力负责人说：[“我们始终把合并到 main 和部署到生产交给人来决定。”](https://claude.com/resources/articles/how-block-orchestrates-claude-fable-across-thousands-of-pull-requests)

![团队代码的三个风险层级示意图，从低风险到高风险。探索，如原型和一次性脚本：人评审产出。常规，如小而经过充分测试的变更：人评审测试结果和发现。关键，如支付和认证：人评审从规格到发布的每一步。](https://assets.claude.com/e1f48a39ea7300e27e9cc7cde17a246f550807f7.png)

### 构建一个小型评估集

评估（eval）是为你的团队定义正确结果的测试用例。到你的仓库里去找。我们[用过去引发过事故的 PR 构建评审者的评估集](https://claude.dev/blog/solving-code-review-at-anthropic/#how-we-make-the-reviewer-better)，连同它们的回退和前向修复。了解代码的工程师确认了每个 bug。[`/eval-builder`](https://code.claude.com/docs/en/eval-builder)（beta）可以帮助你从自己的 PR 构建一个。从这些开始：

- 事故、回退和前向修复
- 评审漏掉的 bug
- 发现了真实问题的评审意见

如果你保存了会话记录，可以让 Claude 去读它们，并询问工程师实际是如何使用你想评估的那个 skill 或工作流的。它能提取出人们给它的任务、在哪里纠正过它，以及涉及哪些模型、设置和成本。这些纠正本身是很好的测试用例。

用一小份样本作为你的第一个评估集。用你自己的代码和评审者来测试 Claude 的工作。这一步保持简短。

### 指定你的负责人

大多数组织需要：

- **一位工程、安全和保障的高管发起人。**此人是优先事项的 DRI，并同意为所有团队统一一种方法。
- **一位产品负责人**，负责规格和意图（intent）。意图说明要构建什么。
- **一位技术负责人**，编写评审策略。
- **一位安全负责人**，从第一天就参与。Claude Code 的[安全工具](https://code.claude.com/docs/en/claude-security)在你现有扫描器之外运行。如果你无法使用我们的托管产品，这些实践依然适用。你可以自己运行 /security-review 和开源的安全评审 GitHub Action。
- **一位平台工程师和一位发布或变更经理**，构建并运行批准门禁。

## 第 2 步：找到你的瓶颈

这一步结束时，你应该已经识别出一个瓶颈，并有了负责人和基线。

### 绘制现状，找出最长的等待

识别该团队产出的工作从想法到生产的路径。收集过去一到三个月各阶段的数据。

| **阶段** | **测量从……的时间** | **数据来源** |
| --- | --- | --- |
| **Plan（计划）** | 请求创建 → 需求批准 | 工单系统 |
| **Design（设计）** | 需求批准 → 规格批准 | 工单系统或设计文档 |
| **Build and test（构建与测试）** | 可开工 → PR 可供评审 | 工单系统和 PR 历史 |
| **Deploy: CI** | CI 触发 → 最终结果（含排队时间和重跑） | CI 历史 |
| **Deploy: review（评审）** | PR 可供评审 → 必需批准完成 | PR 历史 |
| **Deploy: release（发布）** | PR 合并 → 生产上线 | PR 历史和部署日志 |
| **Maintain（维护）** | 问题发现 → 修复生产上线 | 事故系统和部署日志 |

找出等待最长的阶段。确保它有一位愿意投入的负责人，每周都留出时间。

![该先修哪个阶段的图表。一个变更的 20 天中，有 15 天在等待：Plan 2 天，Design 2 天，Build 无等待，Test 1 天，Deploy 评审 7 天（最长的等待），Deploy 发布 3 天。第二列显示智能体在 crawl/walk/run 尺度上各阶段做到的程度，其中 Deploy 评审上移了一级。](https://assets.claude.com/6e87fe684a0d638014ae2a7f9205b4af408c9d37.png)

然后确定你目前所处的成熟度阶段和期望的终态。一般来说：

- **Crawl（爬）：**人发 prompt
- **Walk（走）：**人批准
- **Run（跑）：**人设定限制和/或策略

### 诊断问题并规划你的 AI 原生方案

![AI 原生 SDLC 中谁做什么的示意图。Claude 起草意图、编写规格、规划后写代码、运行测试并修复失败、评审每个 PR、诊断事故。人接受意图、签核规格、批准计划、检查结果、批准 PR 和发布、决定修什么。生产问题回馈到规划。](https://assets.claude.com/518503145eb631ee8c3c81c423694f0600216e79.png)

每个阶段和方案的实现细节见 [AI 原生 SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook)，但概括来说：

| **阶段** | **常见问题** | **建议的进阶路径** |
| --- | --- | --- |
| **Plan（计划）** | 想法（包括来自客户和一线的）在产品负责人能够决策之前丢失上下文或停滞。 | **Crawl：**产品负责人与 Claude 合作起草 PRD。**Walk：**人让 Claude 用一个受治理的 skill 起草 [`intent.md`](https://claude.com/resources/articles/the-ai-native-sdlc-playbook#sd-s1)。由产品负责人接受或关闭。**Run：**你的产品组织定义意图长什么样，并把这个定义作为插件分发。产品负责人引入业务上下文和需求时，Claude 自动起草 intent.md，并合并到 git 仓库的特性分支，供 Claude Code 作为唯一事实来源参考。 |
| **Design（设计）** | 计划与设计阶段之间丢失时间和细节。安全、合规、品牌或 UX 评估耗时冗长，流程后期仍会出问题。团队在没有可试的东西之前，就花太长时间争论某件事应该如何工作。 | **Crawl：**工程师与 Claude 合作产出设计文档。安全、合规和隐私影响评估各自独立。**Walk：**Claude 以被接受的 `intent.md` 为触发，编写一份覆盖需求和设计的 [`spec.md`](https://claude.com/resources/articles/the-ai-native-sdlc-playbook#sd-s2)。Claude 在编写规格时应用由安全、合规和隐私团队维护的策略。**Run：**对 Claude Code，我们[现在更多](https://claude.com/resources/articles/running-an-ai-native-engineering-org)在 PR 和原型中做规划，更少在设计文档中做。许多内部用户试用原型，我们根据反馈行动。如果 Claude 评定一个发布为低风险，团队可以批准自己的项目安全评审。 |
| **Build（构建）** | 工程师必须指导和批准每一步，所以一次只能管理少量任务。代码质量和一致性参差不齐。 | **Crawl：**工程师在任何代码编写之前与 Claude 商定方法，包括会改哪些文件、跑哪些测试。Claude 工作时，他们逐条评审每次编辑和命令。**Walk：**Claude 在 auto 模式下从 `spec.md` 构建，使用共享 skills、hooks 和一份维护良好的 `CLAUDE.md`。**Run：**工程师[同时运行多个会话](https://claude.com/resources/articles/projects-redesigned)，每个会话都在[你设定的限制之内](https://claude.com/resources/articles/enterprise-guide-to-securing-coding-agents)的独立环境中，并有清晰的完成定义。 |
| **Test（测试）** | 缺陷发现得太晚，人们不得不多次检查 Claude 的工作。 | **Crawl：**工程师在开 PR 前跑一些检查，但不一致、不成体系。**Walk：**`CLAUDE.md` 告诉 Claude 在宣称工作完成前先跑[构建、测试和 lint](https://claude.com/resources/articles/the-ai-native-sdlc-playbook#sd-s4)。Claude 修复问题并展示结果。Claude 卡住或需要决策时由工程师介入。**Run：**开 PR 之前，Claude 还使用带 skills 的[验证回路](https://claude.com/resources/articles/building-verification-loops-in-claude-code-with-skills)，比如 `/code-review` 找 bug、`/verify` 检查变更在应用中是否有效。[评估](https://claude.com/resources/articles/the-ai-native-sdlc-playbook#sd-s4)用真实任务展示对 Claude 设置的改动让它的工作变好还是变坏。 |
| **Deploy（部署）** | CI 运行超过必要的测试，或任务等待可用机器，导致耗时长。PR 数量超过人们的评审能力。 | **Crawl：**CI 对每个 PR 跑相同的测试。工程师手动并借助 Claude 评审同行的 PR。作者修改后再次请求评审。**Walk：**Claude [帮助诊断 CI 失败](https://claude.com/resources/articles/the-ai-native-sdlc-playbook#sd-s5)，并[使用团队的 `REVIEW.md` 评审每个 PR](https://claude.com/resources/articles/the-ai-native-sdlc-playbook#sd-s5)。工程师运行 [`/ship`](https://code.claude.com/docs/en/ship-command) 这样的斜杠命令开 PR，并让 Claude 处理评审意见和失败的检查。代码所有者批准每个 PR。一个 hook 阻止 Claude 的 Bash 部署命令，直到发布经理批准。**Run：**团队使用[测试影响分析](https://claude.com/resources/articles/agentic-coding-is-straining-ci-heres-how-we-scaled-test-impact-analysis-at-anthropic)来选择每个 PR 要跑哪些测试。[PR Steward](https://claude.dev/blog/the-work-after-you-open-a-pr/)（beta）处理评审反馈和失败的 CI 检查。[Claude Approvals](https://code.claude.com/docs/en/approvals)（beta）用团队设定的规则和风险等级决定谁需要批准每次变更、以及 Claude 何时可以自行批准。 |
| **Maintain（维护）** | 紧急事故等人响应。扫描之间发现新漏洞。 | **Crawl：**人们对涌入的告警和事件做出响应。安全扫描在发布或审计前运行。**Walk：**当某个指标超出正常范围时，一个脚本以只读权限[启动 Claude](https://claude.com/resources/articles/the-ai-native-sdlc-playbook#sd-s6)。Claude 调查并写一份 `intent.md`，然后由服务负责人或值班工程师决定现在修、排期修还是忽略。[Claude Security](https://claude.com/product/claude-security)（beta）定期扫描代码、核查发现并建议补丁供人评审。**Run：**对严重问题，Claude 可以开 PR 供评审，或启动预批准的 runbook。[Claude Tag](https://claude.com/resources/articles/ai-ci-cd-on-call)是 Slack 中对事故的第一响应者。人引导它并授权其行动。团队为修过的每起事故和发现的每类漏洞添加一个评估。 |

## 第 3 步：修复你选定的瓶颈

把你选定的方案应用到一次真实变更上，用你自己的代码和控制措施。这一步结束时，变更已进入生产，你可以把结果与基线比较。

### 为新流程做准备

一种做法是办一场工作坊，让你的团队一起构建一个功能。以下事项要尽早启动，因为有些比工作坊本身更花时间：

现有仓库上的一个核心功能，产品负责人在场。一份含八个功能的产品需求文档（PRD）太大了。单人变更对一个 pod（四到六人的小组）来说又太小。

系统输入的真实、脱敏样例，以及至少 10 个带预期结果的验收用例

仓库中你的策略和标准，每项都有具名所有者

所有参与者的仓库和 CI 访问权限，以及一条部署到生产的途径

工具和系统的安全、单点登录和连接器审批

所有人到场。当人们远程时，一个人共享屏幕，并行工作就停了。

工作坊前两天一起核对这份清单。如果缺文档或测试用例，就换一个用例。工作坊期间没有时间现做。

### 运行变更

对你选定的阶段，按第 2 步的进阶路径执行。先手工为每一步发 prompt，再把那些可靠运行的步骤自动化。先把一项策略写成 skill，再去强制执行它。对每条没有例外的规则使用 hook。

![自动化之前测试智能体的三种方式。手工：你为每一步发 prompt，直到它能抓住你过去的 bug。影子：Claude 只评审不行动，直到你的评审者能抓到的严重问题它一个不漏。自动化：Claude 在你批准前评审，回退率上升就暂停。](https://assets.claude.com/5203a5b59b0831064286980f2756027c94051433.png)

**先以影子模式运行新智能体：**

1. 在你的评估集上给它打分。
2. 让它评估线上变更但不采取行动。
3. 把它的输出与你团队的决策对比。

在 Anthropic，新的 AI 评审者[先在影子模式中运行](https://claude.com/resources/articles/how-anthropic-secures-its-ai-native-software-development-lifecycle)，人们批准它们的意见，直到信任这个评审者。[Claude Approvals](https://code.claude.com/docs/en/claude-ship)（beta）为同样目的提供了仅观察模式。第一次变更上线后，影子模式可以继续。当你修改规则、skill 或模型时，重新跑一遍评估集。

### 比较与扩展

把结果与基线比较并记录差距。如果你达到了速度目标且回退率保持平稳，就把更多团队加进来。

![上线 30 天后检验试点是否成功的 2x2 网格。15 天上线且回退率未升：推广到更多团队。15 天上线且回退率上升：为漏掉的 bug 加测试。耗时更长且回退率未升：重新检查瓶颈。耗时更长且回退率上升：回到影子模式。](https://assets.claude.com/0cfe6b77599c42167eff7cd77a8772832b014395.png)

**从你的第一批团队分享标准。**当他们就一个框架达成一致，领导者应支持它并帮助新团队采用。没有统一标准，团队会各用各的方法。

所有团队使用相同的意图格式、评审策略和批准门禁。在这些限制之内，团队自行选择工作方式，并对标准提出修改建议。

把你们学到的东西记录在全公司都能用的地方。为此，把私人的笔记本配置迁移到共享 skills、插件和托管设置中。

给共享插件明确的所有者。我们建议由来自不同团队的两三名工程师审批内容并保持更新。至少，[给一个人对设置和插件的权限](https://claude.com/resources/articles/how-claude-code-works-in-large-codebases-best-practices-and-where-to-start)。[托管设置](https://code.claude.com/docs/en/plugins/org)可以为所有人安装插件。

## 这一切辛劳的回报？一个新的瓶颈。

修复一个瓶颈之后，往往会冒出一个新的。我们的副 CISO [写道](https://claude.com/resources/articles/how-anthropic-secures-its-ai-native-software-development-lifecycle)，以他的经验，对完成这种转变的工程团队来说，测试和 CI 是最痛的瓶颈。

这并不意味着你的工作白费了。每消除一个瓶颈，都离完成向 AI 原生 SDLC 的演进更近一步。

## 致谢

*感谢 Andrei Korchagin、Bernard Park、Morgan Westlee Lunt、Tom Deaney 和 Akshay Surve 审阅并为本指南做出贡献。*

---

## 附录：常见问题

### 我们已经在其他工具里跟踪工作了。必须把一切都搬到 git 里的 markdown 吗？

不必。你可以把现有工具和 markdown 结合使用。对每件产物（比如一份规格或一张工单），选择一个唯一事实来源，并把两份副本链接起来。从每条记录链接到它的提交开始。

### 我们以后会不再读代码吗？

对某些代码，很可能。今天已经没什么工程师读汇编了，某些源代码也会走上同样的路。没有放之四海而皆准的答案——每个组织和团队应根据自己的需要决定。

### 如何让我们的代码库易于被智能体阅读和检查？

智能体需要两样东西：关于你代码的上下文，以及能显示其工作是否正确的确定性检查（如测试和 lint 规则）。根据你代码库的类型选择方法。

对团队经常变更的现代应用，让 Claude 阅读仓库并起草地图。仓库所有者修正并合并它，供后续步骤使用。地图应包含：

- 代码的主要区域
- 每个区域如何构建和测试
- 团队的约定
- 新工程师常见的问题

对遗留应用和 monorepo，一份地图可能不够。把最新的技术和非技术文档放在 Claude 能访问的地方，比如 wiki。可以包括：

- API 文档
- 业务规则和逻辑
- 关键工作流如何运行

还要测量你的测试命令耗时。如果超过大约两分钟，就为计划变更的区域找一个更快的子集。

### 我们的代码库有几十年历史。从哪里开始？

这是我们看到的最难的情形。不要从你最脆弱的系统开始。从一个小任务开始，比如测试覆盖、值班分诊或一次迁移。我们的[AI 驱动代码现代化准备指南](https://claude.com/resources/articles/how-to-prepare-for-ai-driven-code-modernization-projects)涵盖了更大的工程。

### 我们有一个非常大的 monorepo。Claude Code 能在上面工作吗？

能，但更大的仓库需要更细致的设置：

- 从一个包或子系统开始。从那个目录启动 Claude，让它加载本地的 `CLAUDE.md` 和共享的根文件。
- 给每个区域自己的测试和 lint 命令。
- 禁止读取生成代码和 vendored 代码。
- 加一个代码智能插件，让 Claude 无需文件扫描就能找到符号。
- 如果一个变更跨包，先规划并把它放在一个会话中完成。
- 给共享配置指定唯一所有者。

[大型代码库指南](https://code.claude.com/docs/en/large-codebases)有具体设置。[我们关于大型代码库的文章](https://claude.com/resources/articles/how-claude-code-works-in-large-codebases-best-practices-and-where-to-start)涵盖推广和归属。

### 我们的工作分散在很多仓库和工具里。Claude 怎么找到需要的东西？

在调整评审之前，先把 Claude 连接到一个变更所涉及的系统：

1. 取一个真实变更。列出存有它信息的每个地方，比如仓库、工单系统和设计文档。
2. 让 Claude 在你现有的访问规则下查询每个地方。
3. 用你的资深工程师能回答的问题测试 Claude。如果答案错了，修工具或删掉过时文档。

### 如果一个变更横跨多个服务和团队怎么办？

给规格指定唯一所有者。每个团队编写一个链接到规格的子规格，说明本团队的职责。在构建开始前比对各子规格，找出缺口和重叠。[playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook)建议只有当意图横跨很多仓库时才使用专门的意图仓库。
