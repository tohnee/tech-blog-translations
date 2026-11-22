---
title: "Google AI 大地震：当研究领袖退场，工程交付上位"
title_en: ""
date: 2026-11-20
source: https://locsic.com/zh/thinking/google-ai-leadership-shakeup/
zh_source: official
crawled: 2026-11-21
---

# Google AI 大地震：当研究领袖退场，工程交付上位

> 原文：[Google AI 大地震：当研究领袖退场，工程交付上位](https://locsic.com/zh/thinking/google-ai-leadership-shakeup/) · Locsic 观点（官方中文版）

8 月 5 日，Google 同时调整了 AI 体系里几名最重要人物的位置。Demis Hassabis 卸任 Google DeepMind CEO，转任董事长和 Alphabet 首席科学家；工作 27 年的首席科学家 Jeff Dean 离职，带走 Sanjay Ghemawat、Quoc Le、Oriol Vinyals 三位核心研究员创办 Discovery Loop；CTO Koray Kavukcuoglu 接管日常运营——注意，他的新头衔不是 CEO，是高级副总裁，直接向 Sundar Pichai 汇报。

Alphabet 股价当天跌超 4%，市值蒸发约 1860 亿美元。

市场把这读成"人才危机"。这个解读不够深。真正发生的，是 Google 主动把 AI 从"实验室"改造成"交付机器"——研究领袖移出日常执行，工程交付领袖拉进核心指挥链。这个动作背后有一个冰冷的事实：AI 竞争正在从"谁更聪明"变成"谁的系统更强"。

![Gemini 从巅峰到危机的时间线 + 四家旗舰迭代节奏对比](/media/articles/google-ai-leadership-shakeup/fig1-trajectory.png)

Gemini 从巅峰到危机的时间线 + 四家旗舰迭代节奏对比

## 一、从巅峰到危机：Gemini 的五个月

要理解这次人事地震，需要回看 Gemini 的轨迹。这条曲线比任何人事变动都更能说明问题。

**2025 年 11 月：Gemini 3 Pro 发布。** 被业内视为 Google"重回 AI 第一阵营"的标志。LMArena 排名第一，多模态能力领先，发布首周访问量突破 3 亿。连 Sam Altman 和 Elon Musk 都第一时间发来祝贺。那段时间，舆论的主旋律是"Google 醒了"。

**2026 年 2 月：Gemini 3.1 Pro 发布。巅峰时刻。** ARC-AGI-2（目前公认最难的抽象推理基准）从上一代 31.1% 飙到 77.1%——2.5 倍跃升。在 Artificial Analysis 综合智能指数上以 57 分登顶，超越 Anthropic Claude Opus 4.6（53 分）。200 万 token 上下文终于"真能用了"。开发者社区集体叫好，Cursor 用户实测发现工具调用失效率暴降，跨文件重构和完整前端项目一发成功。Gemini 在推理、编程、多模态三个维度上同时领先。

这是 Google DeepMind 的最高点。

**2026 年 5 月：Google I/O。** Pichai 发布 Gemini 3.5 Flash（中端），承诺旗舰 3.5 Pro"下月发布"。台下没有掌声，只有嘘声。

**6 月过去了。** API 更新日志里没有任何 gemini-3.5-pro 的模型 ID。

**7 月 16 日：Bloomberg 报道。** 援引 10 名现任及前员工称，Gemini 3.5 Pro 因编程能力未达内部目标而延期数月，团队 6 月仍在调整训练数据。Alphabet 当日收跌 4.4%，市值蒸发约 2000 亿美元。

**7 月 21 日。** Google 连发三款 Flash 模型（3.6 Flash、3.5 Flash-Lite、3.5 Flash Cyber），旗舰 Pro 依然缺席。边角料更新反而凸显了旗舰的缺席有多刺眼。

**7 月 31 日。** Gemini 3.5 Pro 在 Arena 评测平台短暂上线约 30 分钟后被撤下。有用户只来得及做一次 SVG 渲染测试就再也找不到了。一场迟到两个月的发布，以不到半小时的"闪现"收场。

**同期，人才开始走了。**

从 3.1 Pro 巅峰到 3.5 Pro 难产，只有五个月。这条曲线说明的事比任何人事变动都更根本：**Google 的瓶颈不是研究能力，是工程交付能力。** 3.1 Pro 证明了 Hassabis 的团队依然能做出世界级的研究突破。但 3.5 Pro 的连续跳票证明了：从研究突破到产品交付的距离，Google 走得太慢。

这才是 Koray 上位的真正原因——不是换一个更聪明的人，是换一个更擅长交付的人。

## 二、发布节奏的横向对比：Google 在掉队

Gemini 3.5 Pro 的难产不是孤例。把它放到四家头部公司的发布节奏里看，Google 的交付短板更清晰。

**OpenAI：** 2025.08 GPT-5 发布；2026.04 GPT-5.5（代号 Spud，首个从零重训的下一代模型，Agentic 能力大幅提升）；2026.07 GPT-5.6 已在排行榜出现。迭代间隔从 GPT-5→5.5 的约 8 个月压缩到 5.5→5.6 的约 2-3 个月，加速明显。Terminal-Bench 2.0 达到 82.7%，SWE-bench Pro 58.6%。

**Anthropic：** 2026.02 Claude Opus 4.6；2026.04 Claude Opus 4.7；2026.05 Claude Opus 4.8；2026.06 Claude Fable 5；2026.07 Claude Opus 5。半年内五次旗舰级迭代，平均间隔约 42 天。Claude 在编程和 Agent 任务上持续领先，Fable 5 进入 Mythos 级（长周期自主运行）。同时还在 2026 年秘密递交 IPO 招股书，预计秋季上市。

**Google：** 2025.11 Gemini 3 Pro；2026.02 Gemini 3.1 Pro（巅峰）；2026.05 Gemini 3.5 Flash（中端）；旗舰 3.5 Pro 至今未发。从 3.1 Pro 巅峰到现在已经六个月没有旗舰更新。Pichai 在 Q2 财报电话会上确认 Gemini 4 已开始预训练，目标是"几乎每月发布一个新模型"——但这个目标跟 3.5 Pro 连续跳票的事实形成了刺眼的矛盾。

**Meta：** 2026 年凭借 Muse Spark 1.1 在部分排行榜上超过 Gemini 3.6 Flash。Meta 首席 AI 官 Alexandr Wang 在 X 上只回了两个字："gemini who?"

把四家放在一起：

| 公司 | 2026 旗舰迭代次数 | 平均迭代周期 | 当前旗舰状态 |
| --- | --- | --- | --- |
| OpenAI | 3 次（5→5.5→5.6） | ~2-8 个月（加速中） | GPT-5.6 在线 |
| Anthropic | 5 次（4.6→4.7→4.8→Fable 5→Opus 5） | ~42 天 | Claude Opus 5 在线 |
| Google | 0 次（3.5 Pro 未发） | >180 天 | 3.5 Pro 闪现 30 分钟后撤下 |
| Meta | — | — | Muse Spark 1.1 部分超越 |

这张表说明的问题比任何分析都直接。OpenAI 的迭代间隔从 8 个月压缩到 2-3 个月，Anthropic 半年内五次旗舰更新、平均 42 天一次。Google 却在六个月内没拿出一款新的旗舰模型。SWE-bench Verified 上 Gemini 3.1 Pro 的 80.6% 曾经领先，但 Claude Opus 5 和 GPT-5.6 已经在同一基准上追平或超越。模型能力的窗口期正在缩短——你停在巅峰的时间只要超过三个月，别人就跟上来了。

Google 的问题不是做不出好模型。3.1 Pro 证明了这一点。问题是做出来之后，下一步的交付速度跟不上。模型训练、数据优化、后训练对齐、产品集成、基础设施扩容——每一步都需要工程化执行。研究突破可以靠少数天才的灵感，但连续交付只能靠系统。

这才是 Koray 上位的真正原因——不是换一个更聪明的人，是换一个更擅长交付的人。

## 三、不是突然的——Google AI 人才流失已经持续两年

先看一张时间线。

| 时间 | 事件 | 人物 |
| --- | --- | --- |
| 2024 | Google 花 $27 亿从 [Character.AI](http://Character.AI) 买回 Noam Shazeer（Transformer 论文作者），共同负责 Gemini | Shazeer |
| 2026.06 | Shazeer 再次离开 Google，加入 OpenAI | Shazeer |
| 2026.06 | John Jumper（AlphaFold、2024 诺贝尔化学奖）宣布加入 Anthropic | Jumper |
| 2026.06 | Gemini 研究员 Jonas Adler、Alexander Pritzel 被曝计划转投 Anthropic | Adler, Pritzel |
| 2026.08 | Jeff Dean、Sanjay Ghemawat、Quoc Le、Oriol Vinyals 集体离开，创办 Discovery Loop | Dean 等 4 人 |

不到两年，Google DeepMind 流失的人才覆盖了 Transformer 架构（Shazeer）、蛋白质结构预测（Jumper）、Gemini 模型设计（Vinyals）、以及 Google 全部分布式基础设施（Dean 和 Ghemawat）。这不是某个项目的成败问题——每次变动的方向都不同。但背后的动因相同：顶级研究人员正在用大公司的稳定资源，交换创业公司的控制权和上升空间。

Google 的应对不是单纯加薪。它一面收紧 Gemini 的交付节奏（模型、应用、开发者业务收进更短的指挥链），一面投资离职者的公司（Discovery Loop 获得 Alphabet、Radical Ventures、Khosla Ventures 投资，Google 承诺至少一年内提供算力）。把雇佣关系换成投资关系——人在外面，算力还在 Google 手里。

## 四、CEO 职位消失了——这才是关键细节

媒体报道的焦点是 Hassabis 和 Dean。但最重要的组织信号被忽略了：**Google DeepMind 不再设 CEO 职位**。

Koray Kavukcuoglu 的头衔是高级副总裁（SVP），不是 CEO。他直接向 Pichai 汇报，不再有一个"DeepMind CEO"作为中间层。这意味着 Google DeepMind 不再是一个相对独立的实验室，而被正式吸收为 Google 的核心业务部门——跟 Search、Cloud、YouTube 同级。

这个结构变化说明了三件事。

**第一，Google 对 AI 的定位从"探索"转向"交付"。** CEO 这个头衔暗示独立性和长期视角。SVP 暗示执行和交付。Google 正在要求 Gemini 团队像 Search 团队一样运作：有明确的发布节奏、收入目标和竞争对标。

**第二，Hassabis 退到"AGI 战略"意味着短期交付不归他管了。** 他的新角色是 Alphabet 首席科学家，关注 AGI 和长期科学研究。翻译成管理语言：Google 把 AI 分成了两条线——短期必须交付的模型和产品（Koray 负责），长期探索性的研究（Hassabis 名义上负责）。优先级很清楚。

**第三，Google Cloud 内部普遍欢迎 Koray 接任。** 据 media 报道，相比偏重基础研究的 Hassabis，Koray 已经深度参与 DeepMind 与 Google Cloud 的商业合作。他的上位意味着 Gemini 会更聚焦商业化和产品落地，更快转化为云收入。

## 五、Discovery Loop：研究被"释放"到外面

Jeff Dean 创办的 Discovery Loop 值得单独看。

四名联合创始人的背景覆盖了 Google 两代核心技术。Dean 和 Ghemawat 设计了 MapReduce、BigTable、Spanner——支撑 Google 搜索全球基础设施的分布式系统。两人是 Google 仅有的两名 Senior Fellow（最高技术级别）。Dean 在 2011 年创立 Google Brain，Quoc Le 是联合创始成员（seq2seq 论文共同作者），Vinyals 是 Gemini 联合负责人（也参与过 AlphaStar、AlphaFold）。

Discovery Loop 的使命是研究"递归式自我改进"（Recursive Self-Improvement, RSI）——让 AI 以最少人类干预参与提出假设、运行实验和改进模型，再把同一套方法用于芯片设计、药物研发和新材料研究。公司注册为公益企业（跟 Anthropic、OpenAI 一样），已获得 Radical Ventures、Khosla Ventures 和 Alphabet 投资。

RSI 是当前 AI 研究最前沿的方向之一。Anthropic 在 2026 年发过长文《When AI builds itself》讨论这个话题。如果 Dean 团队的方向走通，AI 将能够在科学和工程领域实现指数级的自我加速。

有趣的是 Google 的处理方式。它没有把 Dean 团队留在内部做这个方向，而是让他们独立出去，然后通过投资和算力供应保持联系。这是一种"分工"：短期必须交付的模型和产品留在 Google DeepMind（Koray 负责），长期探索性研究放到外面（Dean 团队）。Google 既是 Discovery Loop 的投资者，又是它的云服务供应商——人离开了，钱和算力还在 Google 手里。

对于一家长期被批评"研究强、产品慢"的公司，这是一个聪明的拆分：把交付压力留在内部用工程化管理解决，把探索自由用独立公司的形式给到研究人员。代价是：如果 Discovery Loop 的 RSI 方向真的跑通了，最大的受益者不一定是 Google。

## 六、工程化交付阶段：焦点是什么

"AI 竞争进入工程化交付阶段"——这个判断需要展开。它不是一句口号，而是一个可以拆解的结构性变化。

研究阶段和工程交付阶段的成功逻辑完全不同。

**研究阶段**的核心产出是"能力突破"——一个新架构、一个训练技巧、一个 benchmark 分数的跃升。这个阶段的成功靠人才密度和算力投入。领导者是研究员（Hassabis、Sutskever、Dean），关键资源是 GPU/TPU 和数据。时间表不可预测——你不知道下一个突破什么时候来。组织形式是实验室：小团队、长周期、容许失败。

**工程交付阶段**的核心产出是"按时发布的产品"——一个可用的 API、一个稳定的推理服务、一个不断迭代的模型系列。这个阶段的成功靠流程、工具链和基础设施。领导者是工程管理者（Koray 式的 SVP），关键资源是训练管线、数据流水线、评测体系和推理优化。时间表可以预测——或者说，必须可以预测。组织形式是产品部门：明确的发布节奏、收入目标、竞争对标。

四个焦点决定了工程交付阶段的速度。

**① 训练管线的可靠性。** 前沿模型的训练不是一次性的——每一次迭代都需要在数据配比、架构调整、强化学习策略上做实验。一个成熟的训练管线应该能"像工厂一样"处理这些实验：提交配置 → 自动训练 → 自动评测 → 输出结果。OpenAI 在 GPT-5.5 的发布中展示了这种能力——它在训练前就已经规划好了完整的实验矩阵。Google 的 Gemini 3.5 Pro 之所以延期，据 Bloomberg 报道是因为编码能力未达内部目标，团队 6 月仍在调整训练数据——这说明训练管线还没有足够成熟，无法在预定周期内完成数据→训练→评测→发布的闭环。

**② 推理优化和成本控制。** 模型训练出来之后，推理效率和成本决定了它能不能大规模部署。OpenAI 把 Token 效率作为 GPT-5.5 的核心指标——"每个任务消耗的 Token 比 5.4 更少"。Google 在 I/O 上也开始强调 Gemini 的推理成本优势。当模型能力接近时，推理成本成为采购决策的关键变量。这不是研究问题，是系统工程问题：量化、KV Cache 优化、speculative decoding、模型蒸馏——每一步都需要工程团队持续投入。

**③ 评测和反馈闭环。** 模型发布前需要通过大量评测——不只是 benchmark 分数，还有安全性、幻觉率、真实场景表现。OpenAI 和 Anthropic 已经建立了自动化评测流水线：模型训练完成 → 自动跑数百个评测 → 生成报告 → 人工审核关键指标 → 决定是否发布。如果评测体系不成熟，模型可能在训练完成后还要反复返工。Gemini 3.5 Pro 的延迟据报道部分原因是编码能力测试未达标——这暗示评测和训练之间的反馈闭环效率不够。

**④ 产品集成和开发者生态。** 模型不是孤立的——它需要变成产品。Claude Code 的快速迭代（半年内超过 10 个版本）、OpenAI Codex 的开发者工具链、Cursor 对多家模型的集成支持——这些都是工程化的产品能力。Google 有 Search、Cloud、Workspace、Android 四个入口，但模型到产品的集成速度反而不如更小的公司。Koray 之前的角色正是 DeepMind 与 Google Cloud 的商业合作对接人——他上位意味着产品集成的优先级在上升。

这四个焦点共同回答了一个问题：**为什么 OpenAI 和 Anthropic 能在 52-60 天内迭代一次旗舰模型，而 Google 做不到？**

不是因为 OpenAI 和 Anthropic 的研究员更聪明。是因为它们的工程交付系统更成熟——训练管线更自动化、推理优化更深入、评测闭环更短、产品集成更紧密。研究阶段比的是"谁能做出突破"，工程交付阶段比的是"谁能把突破变成产品，然后重复这个过程"。

Jeff Dean 离开 Google 创办 Discovery Loop，从另一个角度验证了这个判断。他选择的研究方向是 RSI（递归式自我改进）——这是纯粹的前沿研究，需要的是少数顶级研究员的自由探索，不是工程化交付。他离开 Google DeepMind 恰恰说明：Google DeepMind 正在变成一个工程交付组织，不再是最适合做前沿研究的地方。

## 七、更大的图景：AI 竞争的范式迁移

把 Google 的人事地震放到行业层面看，一个更大的趋势浮现出来。

**AI 竞争正在从研究驱动转向工程驱动。** 过去三年（2023-2026），头部 AI 公司比的是谁有更聪明的模型、更前沿的研究突破。这个阶段，研究领袖（Hassabis、Dean、Sutskever）是核心资产。但 2026 年的竞争焦点已经变了：模型之间的能力差距在缩小（Claude、GPT、Gemini 在大多数 benchmark 上咬得很紧），真正的差距在推理成本、交付速度、产品集成和基础设施效率。

在这个新阶段，研究领袖的边际价值在下降，工程交付领袖的边际价值在上升。Koray 接替 Hassabis 不是因为 Koray 是更好的研究者，而是因为 Google 需要 Gemini 更快地交付和商业化。

**AI 公司的垂直整合在加速。** 同一天（8 月 5 日），Anthropic 首次公开确认正在组建内部芯片团队，为 Claude 设计定制 AI 芯片，岗位年薪 32-48.5 万美元。加上 OpenAI 的 Jalapeño（与博通合作）、Google 的 TPU、Amazon 的 Trainium、Meta 的 MTIA，所有头部 AI 模型公司都在走向"模型+芯片+基础设施"的垂直整合。

但 Google 的独特之处在于：它一面在收紧工程交付（Koray 上位），一面在把研究外推（Dean 离开）。其他公司还在补研究能力，Google 已经在做"研究-工程"的分工。

**研究人才的市场定价正在重新发现。** 过去三年，顶级 AI 研究员在大公司里的价值被高估了——大公司愿意付天价留住他们。但 2026 年的现实是：一个 Koray 式的工程交付者，可能比一个 Hassabis 式的研究领袖更能帮公司赢竞争。Dean 选择创业而不是留在 Google，也许正是因为他看到了这一点：RSI 这种前沿研究，在创业公司里比在工程化管理的大公司里更容易推进。

## 八、三个判断

**判断一**：Google DeepMind 在 Koray 主导下会更像产品部门而非实验室。Gemini 的发布节奏会加快，商业化会更激进，但研究突破的长期后劲可能减弱。如果 Gemini 下一代在能力上被 Claude/GPT 拉开差距，Google 可能会重新调整天平。

**判断二**：Discovery Loop 的 RSI 方向是 AI 领域下一个大赌注。如果"AI 用 AI 改进自身"在 2-3 年内出现实质突破，Dean 团队的独立公司结构比大公司内部实验室更有可能跑通——更少官僚、更少交付压力、更专注长期目标。Google 用投资+算力锁定关系，是合理的对冲。

**判断三**：AI 行业的人才流动模式正在从"大公司留住人才"变成"大公司投资人才"。Google 投资 Discovery Loop、微软投资 OpenAI、Amazon 投资 Anthropic——头部公司越来越倾向于用资本和算力而非雇佣关系来绑定顶尖研究能力。这意味着未来会有更多"独立 AI 研究公司"获得大厂的战略投资。对研究者来说，创业+大厂算力支持的路径，正在变得比大厂终身教职路径更有吸引力。

---

**数据来源**：Axios（2026-08-05 Demis Hassabis 职位调整 / Jeff Dean 离职）、SiliconANGLE（2026-08-05 Google AI 重组分析）、DeepTech 深科技 / 新浪科技（2026-08-06 Discovery Loop 团队背景及组织变迁 timeline）、Google 官方博客 / Sundar Pichai 内部备忘录（2026-08-05）、Artificial Analysis（2026-02 Gemini 3.1 Pro 智能指数 #1 / ARC-AGI-2 77.1% / 2026-07 模型排行榜）、腾讯科技 / 云开发社区（2026-02 Gemini 3.1 Pro 评测汇总）、BloombergLaw（2026-07-16 Gemini 3.5 Pro 延期 / 编码能力未达标 / 援引 10 名现任及前员工）、钛媒体（2026-07-31 Gemini 3.5 Pro Arena 闪现 30 分钟）、搜狐 / 彭博社（2026-07 Gemini 3.5 Pro "难产"背景 / Alphabet Q2 财报电话会 Pichai 确认 Gemini 4 预训练）、新浪财经（2026-07-28 Pichai “几乎每月一模型”目标 / TPU 算力优先 AGI）、CSDN（2026-07-24 Meta Alexandr Wang “gemini who?” / Muse Spark 1.1 vs Gemini 3.6 Flash）、百度百科（GPT-5 系列发布时间线 / Claude 系列发布时间线 / Anthropic IPO 招股书）、腾讯科技（GPT-5.5 Terminal-Bench 2.0 82.7% / SWE-bench Pro 58.6%）、财联社（2026-08-05 Anthropic 确认组建芯片团队）、智通财经 / 同花顺（2026-08-06 Alphabet 市值蒸发 ~$1860 亿 / Koray 接任细节）、雪球（2026-08-06 Discovery Loop 融资：Radical Ventures + Khosla Ventures + Alphabet）。本文不构成投资建议。数据截至 2026 年 8 月 6 日。
