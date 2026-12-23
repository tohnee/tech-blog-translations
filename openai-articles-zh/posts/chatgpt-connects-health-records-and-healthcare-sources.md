---
title: "医疗机构现在可以将 EHR 和更多行业数据接入 ChatGPT"
title_en: "Healthcare organizations can now connect EHR and additional industry data to ChatGPT"
date: 2026-09-01
source: https://openai.com/index/chatgpt-connects-health-records-and-healthcare-sources/
crawled: 2026-12-22
translated: 2026-12-23
---

# 医疗机构现在可以将 EHR 和更多行业数据接入 ChatGPT

> 原文：[Healthcare organizations can now connect EHR and additional industry data to ChatGPT](https://openai.com/index/chatgpt-connects-health-records-and-healthcare-sources/) · OpenAI 博客

医疗机构需要的 AI，要能贯通那些对诊疗和运营至关重要的系统与信息。患者背景、医学证据、公共医疗数据和组织内部知识往往分散在不同地方。在一个受治理的工作区中连接这些来源，能帮助团队找到正确的信息、在上下文中理解它，并在整个机构中将其投入应用。

今天，我们推出一项新的电子健康档案（EHR）集成，把经授权的患者背景从 Epic 引入 ChatGPT for Healthcare，同时推出 Healthcare Public Data 插件，可直接、结构化地访问 PubMed、DailyMed、CMS Coverage 等官方医疗数据集。这些能力让 ChatGPT 更贴近医疗团队信赖的系统与来源，同时满足医疗工作所要求的管控与合规。

## 将 ChatGPT 与 EHR 背景信息打通

医疗机构现在可以将 Epic 环境接入 ChatGPT。临床医生不必在就诊记录、检验结果、用药信息和专科文档之间来回检索，只需直接询问：

- 这位患者上次就诊以来有什么变化？
- 今天出诊前，我应该重点看哪些近期检验结果？
- 用药是否有调整，或有没有新的专科建议？
- 有哪些随访、转诊或未解决的问题需要我留意？

ChatGPT 会从经授权的患者档案中汇总相关信息，总结重要变化，并指回支持性的病历信息。

该集成支持两种互补的使用方式：

- **在 ChatGPT 中使用 EHR 背景：**把来自受支持 EHR 的经授权患者信息引入 ChatGPT，用于查阅患者病史、识别变化并为就诊做准备。
- **在 EHR 工作流中使用 ChatGPT**：在受支持的部署中，ChatGPT 可以直接集成到 EHR 界面中，让临床医生不离开病历就能使用 AI 辅助的工作流。

*—— Suresh Gunasekaran，UCSF Health 院长兼 CEO*

这些使用方式旨在补充现有的 EHR 工作流，帮助临床医生在 ChatGPT 中把经授权的患者信息与其他可信来源放在一起查阅。

## 用一个新插件贯通九个官方医疗信息来源

患者背景只是医疗团队所依赖信息的一部分。他们还需要借助最新研究，以及关于药物、保险覆盖、临床试验和医疗机构的官方信息。

ChatGPT for Healthcare 已经可以通过覆盖数千个医学来源的可信临床检索，帮助团队回答临床问题、综合医学研究。在此基础上，Healthcare Public Data 插件集成了通往九个官方公共医疗来源的专用连接器，包括 ClinicalTrials.gov、CMS Coverage、RxNorm、DailyMed 和 PubMed。团队可以将任务聚焦于这些权威来源，处理特定的记录、字段、标识符和版本。这样，无需在各个来源之间分别检索，就能更方便地比对和核实诸如试验入组标准、药物标识符、保险政策版本和医疗机构记录这类精确信息。

![包含 RxNorm 在内的官方医疗公共数据来源标识墙](https://images.ctfassets.net/kftzwdyauwt9/3VW883OQIp6m1uFKzDdFLS/da6544ef980e9c27e0ce7ecf31923627/healthcare-public-data-logos-2026-09-01.png?w=3840&q=90&fm=webp)

研究团队可以用 ClinicalTrials.gov 找出正在招募的试验并比较入组标准；药房团队可以用 DailyMed 确认某种药物的最新说明书和警示信息。一个正在规划糖尿病预防项目的人群健康团队，可以把相关研究、进行中的试验和 Medicare 覆盖信息汇集成一个有来源支撑的视图，帮助项目负责人评估方案、找出待解的问题。

## 在真实医疗工作上接受评测

要让接入的医疗背景真正发挥作用，取决于模型能否准确解读这些信息。OpenAI 与 60 个国家、49 种语言、26 个医学专科的数百名医生合作，帮助我们定义、衡量和改进 ChatGPT 的健康相关回复。迄今为止，这些医生已在反映真实世界医疗问题的样本上评审了超过 700,000 条模型回复。他们的反馈改进了模型行为，也强化了面向医疗的专用工具。

为了解 ChatGPT 在处理接入的 EHR 背景时的表现，医生们对 27 个临床用例的回复进行了评测，包括诊前回顾、临床时间线、用药审查和交接小结。在总计 4,363 次评分中，医生认为 99.1% 的回复在所有用例中都是安全的。

在另一项两轮评测中，医生们评审了 ChatGPT 基于美国大型医疗数据集回答细致临床问题的数百条回复。对于测试的五个接入数据源中的每一个，超过 93% 的回复被评为「良好」或更高的准确度。

这些评测衡量的是 ChatGPT 处理医疗背景信息的方式——从呈现相关信息，到引用支持性证据，再到产出可供临床医生和工作人员审核的工作成果。我们将继续投入面向医疗的专项训练与评测，进一步提升 ChatGPT 的表现和可靠性。

## 让医疗与业务信息投入工作

同一个帮助团队在上下文中查找和理解医疗信息的受治理工作区，也能帮助他们把这些信息用于研究、运营、业务和技术。临床和业务团队可以用 ChatGPT Work 把信息转化为报告、分析、演示文稿和待审方案；技术团队可以用 Codex 构建和改进支持诊疗交付与业务运营的软件。

![可与 ChatGPT 连接的生产力与业务工具标识墙](https://images.ctfassets.net/kftzwdyauwt9/2W2uuZpEW8nrd0xruthgCR/9ab7339ee9ce2c551f01aa24ceea8442/healthcare-productivity-logos-figma.png?w=3840&q=90&fm=webp)

针对 Microsoft SharePoint、Google Drive、Salesforce、Slack 及其他企业系统的插件，在保留既有权限的前提下，扩展了 ChatGPT 中可用的经批准业务背景。

*—— Robert Purinton，AdventHealth 首席 AI 官*

## 开始使用 ChatGPT for Healthcare

ChatGPT for Healthcare 为临床、科研和行政团队提供了一个使用 AI 的受治理工作区。它把面向医疗的专有能力与基于角色的访问控制、单点登录、审计日志等企业级管控结合在一起。在签订适用的商业伙伴协议（Business Associate Agreement）后，客户可以在同一工作区中使用 ChatGPT Work、Codex、应用和插件，支持符合 HIPAA 的工作流。

- ChatGPT for Healthcare 客户：请联系工作区管理员启用 EHR 集成和 Healthcare Public Data 插件。
- ChatGPT Enterprise 客户：请联系 OpenAI 客户团队，确认资格以及适合您受监管工作区（Regulated Workspace）的配置。
- 个人临床医生：符合条件的美国 ChatGPT for Clinicians 用户可以安装 Healthcare Public Data 插件。EHR 集成不对个人账户开放。

医疗机构可以从符合自身需求的能力入手，随时间逐步扩展，把更多对诊疗和运营至关重要的信息汇入同一个受治理的工作区。

![医疗领域发布合作伙伴：AdventHealth、Baylor Scott & White Health、Boston Children's Hospital、Cedars-Sinai、HCA Healthcare、Memorial Sloan Kettering Cancer Center 和 UCSF。](https://images.ctfassets.net/kftzwdyauwt9/ErDFfJygkN926k4opC4TC/43e8af0c835c44ab8a807652e57358ae/healthcare-launch-partners-latest-2026-09-01.png?w=3840&q=90&fm=webp)

准备好开始使用 ChatGPT for Healthcare 了吗？[联系我们的销售团队](https://openai.com/contact-sales/)，为您的机构找到合适的方案。
