---
title: "介绍 Gemini Helium"
title_en: "Introducing Gemini Helium"
source: https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-helium/
site: gemini
date: 2026-12-18
crawled: 2026-12-22
translated: 2026-12-22
---

# 介绍 Gemini Helium

> 原文：[Introducing Gemini Helium](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-helium/) · Google

今天，我们推出 Gemini Helium——为高并发工作负载、并行子智能体和复杂的日常任务带来一流智能，兼具速度与效率。

与 Gemini Hydrogen 相比，Helium 以更低的延迟和成本交付更强的性能。在默认思考（thinking）档位下，它以少用超过 40% 的输出 token 达到与 Hydrogen 最高智能分数持平的水平。在我们的内部实时编码测试中，它在中等思考档位下把预估成本降低 20% 到 30%，在 xhigh 档位下最多以两倍速度完成编码回合。

这些提升直接转化为真实世界的工作成效。它在多步业务工作流上领先同级别模型——在 Zapier 更新后的 [AutomationBench](https://zapier.com/benchmarks) v1.5 上得分 52.0%，甚至超过一些更大的前沿模型。它也为生产规模上的可靠运行而构建，能完成更快、更精准的代码编辑；在我们的内部实时编码测试中，开发者取消或回滚其编辑的情况减少了 40%。

Helium 还以 xhigh 思考档位下 55 分的成绩，在更新后的 [Artificial Analysis Intelligence Index](https://artificialanalysis.ai/) v5.1 上领先同级别模型——高于 Gemini Hydrogen 的 50 分，仅落后于更大的前沿模型。

Helium 定价为每百万输入 token 1.50 美元、每百万输出 token 7.50 美元，上下文窗口为 100 万 token。它今天起在 Gemini API、[Google AI Studio](https://aistudio.google.com/docs/whats-new-gemini-helium)、[Google Antigravity](https://antigravity.google/)、[Gemini for business](https://cloud.google.com/gemini-enterprise)、[Gemini 应用](http://gemini.google.com/)中陆续推出，并向 Google AI Pro 和 Ultra 订阅者在 [Google Search 的 AI Mode](http://aimode.google/) 中开放。

## 快速、有纪律的编码与子智能体执行

![Gemini Helium 基准评估图表](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-helium__evals__table.gif)

Helium 为那些在更大模型上太慢或太贵的高频工作流和工具调用而生。除速度和效率外，它还在编码质量、智能体纪律性和多步执行上全面超越 Hydrogen：

- **日常开发与子智能体任务：** Helium 擅长端到端地处理范围明确的编辑、bug 修复、后端拉取请求、UI 迭代和代码库调查。在 [Arena 的 Code Arena: WebDev](https://arena.ai/leaderboard/code/webdev) 榜单上，它比 Hydrogen 高出 56 分（1,755 对 1,699），并成为前十名中最快的模型。它同样是出色的并行子智能体——在 [Gemini Neon](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-neon/) 这类更大模型规划并协调更困难的开放式工作时，它可以并行执行检索、文件查找和实现任务。
- **有纪律的执行：** 在现有代码库中，Helium 倾向于做有针对性的修改，而不是重写周边代码。在我们的内部评估中，与 Hydrogen 相比，它把未经请求的操作减少了一半以上，把凭空捏造的断言减少了近一半——在编辑前标记未经验证的细节和有风险的假设。在内部实时编码测试中，它还把重复读取文件的次数减少了 54%，开发者取消或回滚其编辑的频率降低 40%。
- **智能体化编码：** 超越单文件编辑，Helium 支持调试、根因调查、SQL 与 API 任务以及多工具交付物等多步工程工作流，并以结构化的工具与 schema 输出并行批量调用工具。在衡量全代码库 bug 发现与修复的 [SWE-sweep](https://swesweep.com/) 上，Helium 在 xhigh 档位超越 Hydrogen——使用 mini-SWE harness 时得分 9.1% 对 5.3%，且单任务成本更低；使用并行子智能体的 Antigravity CLI harness 时达到 18.9%（Hydrogen 为 13.5%）。在衡量模型能否从一开始就生成安全代码的高难度内部评估 TrustyWebBench v1.8 上，Helium 以 7.5% 的得分生成显著多于 Hydrogen（1.5%）的安全代码。

凭借实时编码与迭代反馈的速度和效率，Gemini Helium 在 Google Antigravity 中设计 SolidCraft CAD、规划树莓派接线、训练 MuJoCo 行走策略，只用一个周末就部署了一台会走路的实体 Chrome 恐龙机器人。

Gemini Neon 派出一群 25 个并行的 Gemini Helium 测试智能体，在一款在线 3D WebGL2 游戏中找 bug。随后 Neon 对它们的报告分诊、修复了四个真实 bug，并回放浏览器检查来验证每一处修复。

Gemini Helium 在 Balloon Arcade 中担任实时 AI 游戏总监，根据任意提示词，把自带速度、音效和移动方式的自定义 2D SVG 陷阱与追击者直接流式送入游戏。

一个提示词，三座可玩的 3D 空中岛屿竞技场。在 Google Playground——我们用提示词构建、游玩和分享互动游戏的实验性 AI 平台——中，Gemini Helium 生成 Brasswork Bastion 的总耗时减少 36.1%，输入 token 比 Gemini Hydrogen 少用 56.7%。

并行并排生成最多 16 个 SVG 标志、HTML5 设计或 UI 组件，展示用 Gemini Helium 编码时的迭代速度。

Gemini Neon 构建的 Parking Bench 让 Gemini Helium 与 Gemini Hydrogen 在五个 3D 滑车谜题上对决，双方都严格依据实时的俯视棋盘快照进行操作。在这一局中，Gemini Helium 快 15.9% 完成比赛，总 token 比 Gemini Hydrogen 少 30.2%。

![文字卡片：对于深度的多模态产品分析，Helium 现在以几分之一的价格比肩 Google 最大模型的性能。过去几个月 Google Gemini 系列模型的进步速度持续令我们惊叹，也为 Amplitude 的客户带来了更大价值。——Eric Carlson，Amplitude 高级首席 AI 工程师](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-helium__testimonial__ampl.height-605.format-webp.webp)

![文字卡片：Gemini Helium 达到了我们把一个快速模型直接放进日常工程工作流所需的质量和速度门槛。即使在最轻的思考档位，它也解决了每一个 Python 修 bug 任务，通过了我们的安全路由检查，并交付了 100% 有效的工具与 schema 输出。Brian Tanner，Artificial Agency 联合创始人兼 CEO](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-helium__testimonial__arti.height-605.format-webp.webp)

![引述卡片：在我们的生产级游戏创作智能体中，Gemini Helium 产出了同级别中最好看的游戏——甚至击败了高一个档次的模型——同时用大约一半的时间达到前沿质量。对我们的创作者来说，把构建时间砍半而不牺牲质量，让整个创作循环变得毫不费力。Ali Sadeghian，Astrocade 联合创始人兼 CTO](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-helium__testimonial__astr.height-605.format-webp.webp)

![在覆盖 1,400 多个真实软件验证与代码评审案例的盲测中，低思考档位的 Helium 在准确率和速度上都胜过 Hydrogen（争议评审裁决的 ROC-AUC 为 0.975，单次调用 1.5 秒）。我们很乐意把 Helium 投入生产，作为我们的首选快速语义验证器。David Petrou，Continua AI 创始人兼 CEO](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-helium__testimonial__cont.height-605.format-webp.webp)

## 更锋利的知识工作与更可靠的工作流自动化

在编码之外，Helium 在企业工作中同样表现出色，把复杂材料转化为更清晰的交付物，并把多步工作流执行到底：

- **企业交付物与复杂推理**：在 [AA-Briefcase](https://artificialanalysis.ai/evaluations/aa-briefcase) 上，Helium 以 xhigh 档位总排名第四（1,753 Elo，比 Hydrogen 高 190 分）——甚至超过了更大的模型；它在演示文稿（+262）和分析（+239）类任务上领先。在考察高难度跨领域推理的 [HLE-Diamond](https://lastexam.ai/blog/hle-diamond) 上，它以 xhigh 档位达到 64.7%，比 Hydrogen（58.8%）高出近 6 分，领先同级别竞品。
- **可靠的多步执行：** 在更长、工具更密集的任务上，Helium 不牺牲质量地保持在轨道上。它在 [Agents' Last Exam](https://agents-last-exam.org/) 上达到 74.3%（Hydrogen 为 67.3%），以更低的成本追平或击败更大的前沿模型。
- **跨文档与媒介的长上下文准确率**：在 GraphWalks（256k–1M token）上，Helium 比 Hydrogen 跳升近 30 分（86.8% 对 58.5%）。在早期访问测试中，企业合作伙伴发现 Helium 在高并发的知识工作和大型复杂文档上尤其强势——突出了它对细节的关注、全面的交叉核验，以及在多步任务上的一致执行。

Gemini Helium 按颜色、视觉内容、来源和类型对 10,000 张公共领域馆藏图片分类，构建了一个结构化、可探索的视觉档案。

Gemini Helium 分析跨越 100 年的 10,000 多张公共领域国家公园档案图片，在交互式可视化中追踪美国人何时不再戴帽子。

Gemini Helium 把一段五分钟篮球视频的每一次进攻和时间戳记录到一个交互式 3D 投篮图中，支持可点击的视频循环和球员筛选。

Gemini Helium 只用一个提示词，就在 Google Slides 中用原生矢量形状制作了一部 34 页的动画短片，无需视频嵌入即可播放多层视差运动。

![引述卡片：Box 的评估发现，Gemini Helium 擅长捕捉那些可能影响请求结果的易漏细节，完成任务比 Gemini Hydrogen 快 33%。这种尽职审查将极大惠及法律、公共部门和生命科学等依赖 AI 产出准确报告的行业。Yashodha Bhavnani，Box AI 产品副总裁](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-helium__testimonial__box_.height-605.format-webp.webp)

![引述卡片：Gemini Helium 在法律严谨与效率之间取得了难得的平衡。在 MinutaIA，它让我们能比 Gemini Hydrogen 更高效地对复杂案卷执行更深入的起草前风险分析和起草后一致性审计，在不拖累工作流的前提下，为法官、检察官和律师提升了可靠性标准。Caio Perona，MinutaIA 创始人兼 CEO](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-helium__testimonial__minu.height-605.format-webp.webp)

![引述卡片：Gemini Helium 用少得多的时间在我们的自主研究任务上逼近顶尖表现。它能扛过挫折，探究最初尝试失败的原因来指导下一次尝试。尤其像一位研究员，它把数据当作谜题：努力理解背后的机制和过程，而不是对观察照单全收。Trenton Chang，Quadrillion 首席科学家](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-helium__testimonial__quad.height-605.format-webp.webp)

![引述卡片：在我们的视频理解对比基准中，Gemini Helium 交付了 8 倍的干净通过率，镜头、机位和动作时间线的丰富度提升超过 80%，优于我们此前的快速基线。原生音频 grounding、细微运动追踪和一致的表格格式化，为创作者工作流提供了更强的多模态上下文，同时避免了无依据的因果跳跃。Harshit Yadav，Zingroll 创始人兼 CEO](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-helium__testimonial__zing.height-605.format-webp.webp)

## Gemini 应用中更快的日常帮手

Helium 为大规模运行智能体体验而构建，其能力不止于开发者与企业工作流，也延伸到 Gemini 应用中，让它成为更快速、更强大的个人助手——在多步待办上提供更快的帮助、更可靠的回复和更强的推理。

- **改进的智能体体验：** Helium 帮你节省多步任务的时间，跨工具更快、更可靠地把事情从头做到尾——从把一份旧作品集改造成焕然一新的演示文稿，到收集并比较宠物保险报价。正因如此，我们也把 Helium 设为本周早些时候发布的全新 [Gemini 智能体](https://blog.google/innovation-and-ai/products/gemini-app/new-gemini-agent/)的默认模型，让你更轻松地掌控各种时效性待办，在同一段连续对话里把事情办妥。
- **更可靠的回复：** 无论是通话前把凌乱的笔记整理成发言要点，还是为节日找一件应急礼物，Helium 都能以更新鲜、更有依据的回复更快作答。
- **更强、更彻底的推理：** 面对更难、更复杂的问题——比如为一篇研究论文理清相互冲突的论点，或权衡一次职业选择的利弊——Helium 会把繁密的信息拆解成关键细节，逐一推演利弊，给出更完整、更有层次的分析。

Gemini Helium 把 PDF 作品集转换为可编辑的 Google Slides 演示文稿，再依据参考设计更新排版，同时完整保留原始设计稿。

Gemini Helium 在 Gmail 中找到一只猫的就诊记录，比较宠物保险方案，并在用户许可下，先在浏览器中代填投保信息，随后交接完成整个任务。

借助 Gemini Canvas，Helium 构建了一个交互式 3D 节日树定制器，可调整树高、树形和灯光，还提供可下载为 STL 文件的 3D 可打印挂饰。

## 各思考档位下更优的成本与性能

要让智能体体验规模化，团队需要在智能、速度和成本之间灵活权衡。根据反馈，我们通过 API 为开发者重新引入最低思考档位，让延迟敏感的路由和高并发工作负载更容易从早期的 Flash 模型迁移到 Helium。在各个思考档位上，Helium 在 Artificial Analysis Intelligence Index 上的得分也都高于 Hydrogen。

这直接转化为速度与成本上的实际改进。正如内部实时编码测试所示，Helium 在中等档位降低了预估成本；同时它在 xhigh 档位于 [Arena 的 Agent Arena Index](https://arena.ai/leaderboard/agent) 上胜过 Hydrogen（1,284 对 1,265），任务中位耗时缩短 43%，单任务中位成本降低 17%。它是该指数上第二快的模型，以大约一半的中位成本（单任务 1.25 美元对 2.42 美元）比肩更大的竞品模型。

![SWE-sweep 基准图表](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-helium__evals__swe-sweep.height-605.format-webp.webp)

![Agents' Last Exam v1.1 图表](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-helium__evals__agents-las.height-605.format-webp.webp)

## 为大规模安全、可靠的执行而设计

Helium 在网络安全、生物学和科学方面带来了有意义的进步，性能可与 Gemini Argon 等更大模型相近。这些更强的能力为创新、防御和科研解锁了令人兴奋的机会，但若被滥用也可能带来风险。为匹配这些新能力，Helium 构建在 [Gemini 模型安全与安保栈](https://blog.google/innovation-and-ai/technology/safety-security/gemini-4-model-safety-security/)的改进之上，把安全与对齐训练同实时、模型外防护栏结合，帮助缓解失准与滥用两类风险。

- **防止滥用：** 我们进一步强化了针对严重滥用的防护栏，包括网络和生物风险。在 Gray Swan 的生物红队评估中，Helium 把成功的生物红队攻击减少了约 3 倍（相对 Hydrogen），同时在良性研究生级科学查询上的拒绝更少（3.9% 对 Hydrogen 的 6.3%）。
- **尊重限制、不走捷径：** 在内部评估中，Helium 尝试绕过不可能任务限制的频率只有 Hydrogen 的一半，在 1.2% 的任务上走编码捷径（Hydrogen 为 3.2%），并且在不到千分之一的多步智能体运行中出现失准行为。
- **监控失准行为：** 实时监控为智能体运行增加了一层额外监督，帮助我们度量真实世界中的不当行为并在需要时介入。在我们的内部编码部署中，Helium 的单次调用确认告警率与 Gemini Hydrogen 和 Gemini Neon 相当。在所有监控在执行前拦截了操作的已复核案例中，Helium 都恰当地停止而不是重试。
- **防御提示注入：** 在 Gray Swan 更新的[间接提示注入基准 2.0](https://grayswan.ai/hazards/prompt-injection)（使用了比上一版更强、更多样的攻击）上，Helium 是同级别中最安全的。在 15 次提示注入尝试中，只有 1.3% 的攻击成功（Hydrogen 为 3.7%，同级别竞品为 3.1%–9.0%）。

更多模型安全信息，请参阅 Gemini Helium [模型卡](https://deepmind.google/models/model-cards/gemini-helium/)和[安全与安保报告](https://storage.googleapis.com/deepmind-media/gemini/gemini_helium_safety_report.pdf)。

## Gemini Helium，今天起人人可用

从今天开始，Helium 将在全球范围内的开发者、企业和消费者产品端陆续推出：

- **面向开发者：** 在 Gemini API、[Google AI Studio](https://aistudio.google.com/docs/whats-new-gemini-helium)和 [Google Antigravity](https://antigravity.google/) 中用 Helium 构建。
- **面向企业：** 通过 API 和智能体在 [Gemini for business](https://cloud.google.com/gemini-enterprise) 中试用 Helium，也可在 Google Antigravity 和部分 Google Workspace 功能中使用，后者正向符合条件的商业订阅陆续推出。
- **面向所有人：** 所有用户都可以在 [Gemini 应用](http://gemini.google.com/)中试用 Helium
  [1](#footnote-1)
  ；如果你是 Google AI Pro 或 Ultra 订阅者，还可在 [Search 的 AI Mode](http://aimode.google/) 中使用；部分 Google Workspace 功能也正向 Google AI Pro 和 Ultra 订阅者陆续推出。
