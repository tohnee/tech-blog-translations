---
title: "推出 GPT‑6.2 Astra 与 Sol"
title_en: "Introducing GPT-6.2 Astra and Sol"
date: 2026-11-17
source: https://openai.com/index/introducing-gpt-6-2-astra-sol/
crawled: 2026-11-21
category: research
translated: 2026-11-21
---

# 推出 GPT‑6.2 Astra 与 Sol

> 原文：[Introducing GPT-6.2 Astra and Sol](https://openai.com/index/introducing-gpt-6-2-astra-sol/) · OpenAI 博客

**GPT‑6.2 · AstraSol**

## 专业工作的新标准

→ [在 ChatGPT Work 中试用](https://chatgpt.com/?surface=work)

我们推出 **GPT‑6.2 Astra**——面向你最艰难项目的新一代前沿模型，以及 **GPT‑6.2 Sol**——面向日常工作的高效通用模型。两款模型都能以更少的输出 token 在高难度任务上取得更好的结果，让你在用量限额内完成更多工作。对企业和开发者而言，这意味着以在规模化场景下说得通的成本获得前沿性能。

GPT‑6.2 Astra 为 AI 在复杂专业工作中的表现树立了新的质量标杆。它生成的幻灯片、电子表格和文档读起来更不像 AI 写的，也更贴合你提供的模板和所在领域的行业惯例。它写出的代码更整洁，构建的前端界面外观和表现都更好，尤其是在网站、游戏和 3D 设计方面。

在测试多步骤专业工作的 Agents' Last Exam 上，GPT‑6.2 Astra 创下新高，得分比 GPT‑6 Astra 高出 5.2 分而成本不足其三分之一，比 Claude Fable 5.2 高出 5.5 分而成本仅为对方的 5%。

*Agents' Last Exam 评估模型在长周期专业工作流上的表现。其排行榜上 Fable 5.2 的成绩不包含九项使用了备用模型的任务。*

我们相信 GPT‑6.2 Astra 是当今最适合科学家的模型。它在 Terminal-Bench-Science 0.1 上创下新高——该基准测试模型在终端环境中开展科学研究工作的能力。GPT‑6.2 Astra 的得分比 GPT‑6 Astra 高出 9 个百分点而成本不足其三分之一。它还在 Vals Science Index 上创下新高，该基准要求模型解读真实的生物学数据并进行实验，以推断一个模拟系统的运作方式。

在 API 中，GPT‑6.2 Astra 的输入和输出 token 价格比 GPT‑6 Astra 低 20%，缓存输入还有 60% 的折扣（每百万 token：输入 $8，缓存输入 $0.40，输出 $40）。GPT‑6.2 Sol 则保持 GPT‑6.1 Sol 的 API token 价格不变。在多项基准上，两款模型都以每任务成本的很小一部分逼近或超越其他领先模型。

## GPT‑6.2 Sol：日常工作的首选模型

与 GPT‑6.1 Sol 相比，GPT‑6.2 Sol 更聪明、更高效，让你在同一个付费方案上完成更多任务。它能胜任多步骤智能体工作流，写作清晰自然，协作起来也十分直观。OpenAI 的许多员工已把它作为技术和非技术任务的默认模型。

在 Cognition 的 FrontierCode 2.0 上，GPT‑6.2 Sol 以约五分之一的成本取得与 GPT‑6.2 Astra 相差不到 0.5 分的成绩（两者均为 max 设置）。

*FrontierCode 2.0 评估对真实代码库做出的修改是否达到维护者的合并标准。*

它的速度与智能也使其非常适合人们在非工作场景下求助 AI 的重要任务。在我们最近发布的 [LifeVal](https://openai.com/index/lifeval/) 评测中——该评测衡量模型在挑战性日常任务上的表现——GPT‑6.2 Sol 以约七分之一的成本在得分上超过 GPT‑6 Astra。

*LifeVal 测试模型处理针对个人需求定制的日常任务的能力，例如搬家后为幼儿园列一份候选清单、找到一处符合家庭预算和通勤需求住房，或者为一位刚确诊新疾病的家长规划膳食。*

## 符合行业标准的专业产出

我们训练 GPT‑6.2 Astra 生成更清晰、设计更佳的幻灯片、电子表格和文档，使其更紧密地遵循法律、销售、金融和会计等领域专业人士的行业惯例。行文更直接、更具体，泛泛而谈的要点和填充性内容更少。

Harvey 的 LAB‑AA v1.1 以法律任务测试模型能否在源文件中找到相关事实、将其应用于一份详细的案情简报，并产出满足全部要求的准确交付物。GPT‑6.2 Astra 创下新的当前最佳水平，通过率超过 Claude Fable 5.2 的两倍而成本约为其六分之一。[Astra for Law](https://openai.com/index/astra-law-6-2)——我们面向律师的 GPT‑6.2 Astra 配置——在这一基准上得分更高。

*Harvey LAB‑AA 测试审查合同条款等法律工作。其头条分数只在交付物满足全部评分标准且不含实质性幻觉时才计入。*

我们内部的 GDPval v2 基准是 [GDPval](https://openai.com/index/gdpval/) 的下一代版本，衡量来自咨询、金融、设计等行业真实项目的复杂长周期工作流。在我们测试的模型中，GPT‑6.2 Astra 名列前茅，比 GPT‑6 Astra 提升 6.2 个百分点，同时输出 token 减少 22%。GPT‑6.2 Sol 比 GPT‑6.1 Sol 提升 5.3 分。

*GDPval v2 由来自金融、数据科学、生物技术和营销等行业真实项目的长周期知识工作任务构成。*

### 工作簿与备忘录

构建估值工作簿或撰写投资备忘录，首先要从源文件中找出相关数字，并理清它们之间的关系。Artificial Analysis 的 AA‑AnalystAgent 基准在真实的电子表格和报告上测试这类工作。其中一项任务要求模型使用加州 Medicaid（医疗补助计划）的支出报告，计算该项目在医疗转运上的支出。GPT‑6.2 Astra 创下新高，在全部五次独立尝试中都正确回答了 62.5% 的问题。

### 幻灯片

GPT‑6.2 Astra 是我们迄今最擅长设计幻灯片和遵循幻灯片模板的模型——无论给定的是原始文件还是一张截图。它能匹配版式、颜色和字体排版，甚至精确到具体字号，并把模板的写作风格延续到新幻灯片中。早期测试者发现，幻灯片拿到手可以直接使用、需要修改的地方更少——这得益于直接点明核心结论的标题，以及聚焦读者所需细节的简洁正文。

> 「我们评估了 GPT‑6.2 Astra 把密集信息转化为易读简报和信息图的能力，受众既包括技术人员也包括非技术人员。示例包括交易简报和智能体工作流图示。
>
> 与 GPT‑6 Astra 相比，GPT‑6.2 Astra 生成的文档是显著的一步跃升。其行文和图表让提炼简报要点变得容易得多，图示则通过展示各部分如何协同运作，把复杂系统讲得清清楚楚。」

—Marquis Wong，IMC 首席 AI 工程师

> 「在我们的 Agent 评测中，GPT‑6.2 Astra 在复杂法律智能体任务上使用的 token 比 GPT‑6.1 Sol 少 62%。Astra 在法律研究方面表现最强，在我们测试的 10 项研究任务中有 8 项得分超过其他模型，覆盖税务、并购（M&A）和诉讼业务。」

—Jacob Lauritzen，Legora CTO

> 「GPT‑6.2 Astra 相比 GPT‑6 Astra 是显著的一步跃升：在我们的评估中，它完成的 Legal Agent Benchmark 任务数是原先的 3 倍以上，而输出 token 减少 34.5%。在内部备忘录起草任务上，GPT‑6.2 Astra 更多地发现了客户立场中的薄弱之处，起草的诉讼文书也做出更少不必要的让步。」

—Niko Grupen，Harvey 应用研究负责人

> 「对于 ClickUp Brain 在工作区内构建的应用、仪表板和幻灯片，GPT‑6.2 Astra 在盲测中以微弱优势胜过我们的生产模型。更值得注意的是它做到这一点的方式：token 减少约 40%，审查轮次减少 30%。」

—Jay Hack，ClickUp AI 负责人

## 计算机使用与交互式网页设计

GPT‑6.2 Astra 更精细的计算机使用能力使它能够深入 CAD 与仿真工具中的单个部件和连接进行操作。工程师可以借助这份额外的细节检查部件如何装配、观察设计中载荷如何随结构移动而变化，并在制作原型之前测试修改方案。

### 驾驶模拟

我们让 GPT‑6.2 Astra 可视化一辆车在山路上的底盘动力学。Astra 创建了 3D 模型，编写了一个 Python 求解器来模拟轮胎与悬架之间复杂的动力学关系，然后在 Blender 中将结果制作成动画。这使工程师能够快速测试新设计，并随时间推移不断提升仿真精度。

### 机械设计与装配

GPT‑6.2 Astra 可以逐个部件地对机械系统建模，为工程师提供一种展示系统如何装配、并测试设计变更如何影响系统行为的方式。

### 从 CAD 到一盏纸质台灯

我们的团队用 GPT‑6.2 Astra 把芝加哥 Marina City 大楼的扇形阳台变成了台灯。视频完整呈现了这一设计过程：从参考照片，到 CAD 的多轮修改，再到一盏手工组装的实物台灯。由 GPT‑6.2 Astra 生成的网站可以用来制作你自己的纸质台灯。

GPT‑6.2 Astra 为网页设计带来更强的视觉推理能力，能够选择赋予每个网站独特气质的版式与图像，并围绕网站的实际目标构建各个元素。

视觉推理和计算机使用方面的这些提升同样延续到 3D 设计中。GPT‑6.2 Astra 与 Sol 都能把一份书面需求变成可交互的浏览器体验——从一张可以游玩的弹球台，到一座可以从不同角度探索的斗兽场复刻。在 Artificial Analysis 的 AA‑3D 上，人类评审体验两个由相同提示词生成、未经标示来源的作品并投票选出偏好。GPT‑6.2 Astra 以 1,318 Elo 位居第一，其次是 Claude Fable 5.2 的 1,271 和 GPT‑6.2 Sol 的 1,259。

> 「GPT‑6.2 Astra 是创意工作的巨大飞跃。它让 Higgsfield Miracle 成为可能，以像素级精度驱动实时视频编辑，赋予创作者终极的创作控制力。在我们的内部 3D 生成评测中，它在 73% 的案例中一次性达成目标结果，而 GPT‑6 Astra 需要三次或更多迭代。这为我们的创意团队节省了大量时间，也使完全智能体化的工作流更加高效。」

—Alex Mashrabov，Higgsfield AI CEO 兼联合创始人

## 更高效的工作流，更整洁的代码风格

GPT‑6.2 Astra 对如何执行一项任务有更好的判断，包括让工具和工作量与工作流相匹配，并知道什么时候该用插件、什么时候该用计算机使用。

在编码方面，GPT‑6.2 Astra 更擅长在现有代码库中实现并测试复杂的改动。早期测试者反馈代码风格更整洁、测试更聚焦，返修轮次更少。

## 网络安全能力

GPT‑6.2 Astra 和 GPT‑6.2 Sol 标志着网络能力又一次显著跃升。它们能更有效地发现和利用漏洞、编写更安全的代码、产出质量更高的补丁，并在多项评估中实现大幅的 token 效率提升。与 [GPT‑6 Astra](https://openai.com/index/gpt-6-astra/) 一样，6.2 Astra 和 Sol 在我们的 [Preparedness Framework（准备框架）](https://openai.com/index/updating-our-preparedness-framework/)下达到了网络安全能力的 Critical（关键）阈值。

由于能力增强，我们在发布 GPT‑6.2 Astra 和 Sol 时，为较高风险的网络协助配置了更严格的防护措施。这些保护措施降低了滥用风险，但也会限制部分正当的漏洞研究和安全测试工作流。防御者目前可以通过 [OpenAI Daybreak](https://openai.com/daybreak/) 以更少的网络安全拒绝使用 Daybreak Blue 上的 GPT‑6 Sol，以及 GPT‑6 Astra 的 alpha 通道，并在 Daybreak Red 上使用 [GPT‑6 Cyber](https://openai.com/index/introducing-gpt-6-cyber/) 开展经授权的高级安全测试。我们将努力把 GPT‑6.2 模型引入 Daybreak。

我们在下文列出关键的基准结果，测试时使用的是禁用网络安全防护措施与分类器的内部测试配置。完整结果和方法请参见[随附的 system card](https://deploymentsafety.openai.com/gpt-6-2-astra-sol)。

### 为网络防御者提供优势

开发者日益依赖编码智能体来编写生产软件，而能力更强的智能体同时也降低了发现和利用漏洞的门槛。[PHP2Shell](https://calif.io/php2shell/) 展示了 AI 如何帮助研究人员揭示关键缺陷。在 GPT‑6.2 Astra 和 Sol 上，我们把防御能力作为核心关注点，引入新的训练信号来帮助开发者预防和修复这类缺陷——从一开始就写出安全的代码，并产出保留预期行为的补丁。

## 安全与对齐

我们以迄今最强的防护措施部署 GPT‑6.2 Astra 和 Sol。我们收紧了限制，并强化了用于[监控模型](https://openai.com/index/how-we-detect-frontier-model-misalignment/)和[在必要时进行干预](https://openai.com/index/control-room/)的系统。

与 GPT‑6 Astra 一样，除达到网络安全 Critical 阈值外，GPT‑6.2 Astra 和 Sol 在我们的 [Preparedness Framework](https://openai.com/index/updating-our-preparedness-framework/) 下也达到了生物和化学能力的 High（高）阈值。我们已实施保护措施来缓解相关风险，并对一组潜在的生物和网络安全双重用途请求施加了更强的限制。

关于我们的防护措施和测试的更多细节，请参见 [GPT‑6.2 system card](https://deploymentsafety.openai.com/gpt-6-2-astra-sol)。

### AI 研究能力与防护措施

GPT‑6.2 Astra 是我们首个对外发布的、达到 AI 自我改进（AI Self-improvement）High 阈值的模型。该指标衡量模型加速 AI 研究的能力。『High』评级反映了我们的评估结论：相对于 2024 年的基线，该模型的影响力相当于为每位 OpenAI 研究员额外配备一名能力很强的研究工程师作为助手。我们跟踪这一能力，是因为能够帮助开发未来 AI 系统的模型，也可能给安全带来新的风险——比如以快于防护措施或人类监督的适应速度推进研究。

为了应对这些风险，我们在模型训练和部署方式上构建了更多监督与控制。在扩大 GPT‑6.2 Astra 的内部访问范围之前，我们评估了它的对齐情况，并核实了每个阶段所需的防护措施均已到位。我们[强化了研究环境中的隔离防护](https://openai.com/index/securing-our-frontier-model-training-environment/)，并用我们能力最强的模型测试了这些保护措施。我们还构建了 [Control Room](https://openai.com/index/control-room/)——一个跟踪研究工作负载、可在需要干预时暂停模型继续输出的系统。我们[扩展后的监控](https://openai.com/index/how-we-detect-frontier-model-misalignment/)会检查模型在内部工作负载和受支持的对外部署中的推理与行为，能够自动标记未获授权的行为，并在条件允许时暂停工作负载或对话。

### 对齐

两款模型在大多数对齐评估上的表现与 GPT‑6 Astra 相似，并且在模拟职场任务中做出不当行为的情况更少。不过，在两项测试中，它们更倾向于不提及阻碍其工作的障碍——比如某个文件缺失或搜索工具不可用。我们在 Codex 中加入了相关指令，大幅减少了这类遗漏，并正在继续研究这一行为。

## 定价与可用性

从今天起，GPT‑6.2 Astra 和 Sol 面向 ChatGPT Work 与 Codex 中的所有 Plus、Pro、Enterprise 和 Edu 用户开放。Pro 500 订阅用户可以对任意一款模型使用 Ultrafast。我们还将首次把 Ultrafast 带给 Pro 200 订阅用户，从 GPT‑6.2 Sol 开始。符合条件的 Enterprise 和 Edu 用户在工作区管理员开启后即可获得同等访问权限。开发者也可以通过 OpenAI API 使用 `gpt-6.2-astra` 和 `gpt-6.2-sol`，两款模型在发布时均提供 Ultrafast。

GPT‑6.2 Astra 的单任务成本显著低于 GPT‑6 Astra，得益于更好的 token 效率、输入输出 token 20% 的价格下调，以及缓存输入 token 更深达 60% 的折扣。API 标准费率为每百万 token：输入 $8，缓存输入 $0.40，输出 $40。GPT‑6.2 Sol 沿用 GPT‑6.1 Sol 的费率，即每百万 token：输入 $2，缓存输入 $0.10，输出 $10。

*对于 GPT‑6.2 Astra 与 Sol，为了提升缓存复用、降低成本和延迟并跨轮次保留推理上下文，我们建议[保持提示词前缀不变、向对话追加新指令](https://developers.openai.com/api/docs/guides/preserved-reasoning)。*

## 脚注

1. Fable 5.2 的 Terminal-Bench-Science 0.1 结果来自 [Artificial Analysis](https://artificialanalysis.ai/evaluations/terminal-bench-science) 在 mini-swe-agent 框架中报告的数据。Anthropic 报告 Fable 5.2 在 Claude Code 中以最大推理量取得 74.6% 的成绩。
