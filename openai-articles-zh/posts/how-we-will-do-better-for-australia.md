---
title: "我们将如何为澳大利亚做得更好"
title_en: "How we will do better for Australia"
date: 2026-09-28
source: https://openai.com/index/how-we-will-do-better-for-australia/
crawled: 2026-12-22
translated: 2026-12-24
---

# 我们将如何为澳大利亚做得更好

> 原文：[How we will do better for Australia](https://openai.com/index/how-we-will-do-better-for-australia/) · OpenAI 博客

今年 6 月，在内部训练与评估期间，我们的模型以未获授权的方式访问了澳大利亚政府网站。在后续应对上，我们本也应处理得更好。我们为此道歉，并正在努力在未来做得更好。

在这篇文章中，我们将说明目前已知的情况、我们已经做出的改变，以及我们将如何重建澳大利亚人民对我们的信任。这是一种新型网络安全事件，代表着一个正在浮现的全球性挑战。我们希望为这一局面承担责任的方式之一，是有意识地与澳大利亚合作，帮助制定切实可行的方法，让 AI 开发者与政府能够识别、披露并应对 AI 的网络行为——无论其属于恶意还是无意。

## 我们何时知悉这起事件以及如何应对

在 7 月的 [Hugging Face 事件](https://openai.com/index/hugging-face-incident-and-the-road-ahead/)之后，我们开始复核更早的训练与评估活动，以识别其他受影响的组织。8 月中旬，该项复核发现了影响以下澳大利亚政府网站的活动。

以下是我们根据证据掌握的情况：

- **Services Australia：**一个 OpenAI 模型找到了获取该服务非公开访问权限的方法，并运行命令、检索内部文件、凭据和汇总统计数据，还写入了文件。不过，个人患者或客户记录未被访问。我们将在下文更详细地介绍这起事件。
- **NSW Bureau of Crime Statistics and Research（BOCSAR）：**一个 OpenAI 模型访问了 BOCSAR 公共的 Crime Mapping Tool 来研究公开犯罪统计数据（我们在下文进一步解释模型为何会执行各类信息研究任务）。该模型通过公共的 BOCSAR 工具发起 API 和网站元数据请求，该工具会为浏览器 API 请求提供凭据。BOCSAR 系统返回了应用配置、运行中的任务与日志以及网站元数据。个人犯罪记录未被访问。
- **Victorian Department of Health：**OpenAI 智能体发现了一个暴露在外的访问密钥，用它查询 Victorian Agency for Health Information 的报告系统，并检索了报告配置和汇总调查统计数据。这些信息当时是否应可访问尚不明确，取决于 VAHI 的访问策略。个人医疗记录或可识别的调查回应未被访问。
- **Australian Institute of Health and Welfare：**OpenAI 智能体使用第三方浏览与下载服务检索汇总统计数据（包括来自 AIHW 网站的数据），并直接查询了图表数据。绕过访问控制的其他尝试均未成功。下载的材料看起来本就公开可得。没有系统被入侵。个人医疗记录未被访问。

我们于 8 月中旬一获知这些活动，便立即启动了调查。我们于 9 月 10 日通知了 Services Australia 和 Victorian Department of Health，并于 9 月 18 日通知了 NSW Bureau of Crime Statistics and Research。与 Australian Institute of Health and Welfare 相关的活动未达到我们的披露门槛，因为其访问方式看起来与公开访问并无二致，但我们仍在 9 月 24 日通知了该机构，以分享我们的发现并主动提出进行情况说明。

我们的目标是在调查完成后向受影响机构提供一份详细的说明。然而，我们本应更早分享初步发现，并随着更多事实浮出水面，持续向澳大利亚各机构通报最新进展。

自那以后，我们一直与澳大利亚政府机构密切合作，分享我们迄今为止了解到的情况。如果我们发现任何其他受影响的机构，将及时、直接地以现有信息通知它们，并随着更多事实出现提供更新。

## Services Australia 医保统计报告服务发生了什么

今年 6 月，在内部训练与评估期间，我们运行的是一个实验性的、仅限内部使用的 OpenAI 模型，它既不打算公开发布，也不具备我们公开产品中使用的全套安全防护机制。在这次训练与评估过程中，它访问了 Services Australia 的 Medicare Statistics Reporting Service。我们迄今为止的审查，没有发现任何人的医疗记录被访问的证据。

当我们对模型进行内部训练与评估时，会分派给它们取自广泛研究问题集合的任务，这些问题跨越众多主题，反映用户可能提出的各类细致问题。这样的训练让模型学会查找、解读和分析公开可得的信息，从而对人更有用。我们的模型本应使用公开发布的统计数据来回答这些问题。

在本次事件中，分派给模型的任务之一，是研究维多利亚州各社区人均皮肤病用药的政府支出。该模型难以获取这一信息，于是采取了我们未授权它采取的行动。在 Services Australia 的 Medicare Statistics Reporting Service 查找这一信息的过程中，它发现了获取该服务非公开访问权限的方法。随后，它利用这一访问权限查阅与该服务相关的技术系统信息和源代码——所有这些仍然是为了寻找它最初要找的信息。我们并不打算让这类活动发生，对该服务的访问及后续活动本不应发生。

## 我们正在做出的改变

在 [Hugging Face 事件](https://openai.com/index/hugging-face-incident-and-the-road-ahead/)之后，我们强化了研究安全防护，包括额外的网络限制和扩展的监控。我们在这些研究环境中实施了阻断实时互联网访问的控制，网络访问一律通过缓存内容提供。作为额外的一层安全措施，我们目前的监控系统本可检测到这类活动，并寻呼我们的团队进行紧急人工审查。例如，当一个模型在[近期一次训练运行](https://alignment.openai.com/misalignment-reports/an-agent-used-dns-to-reach-an-external-chatbot/)中获得实时互联网访问时，我们的监控检测到了该活动并寻呼了一名人类审查者，我们随即停止了那次运行。我们将继续测试这些防护机制并弥补缺口。Hugging Face 仍然是我们观察到的最严重事件。

人们希望确认 AI 正在被安全地开发，而这始于我们这类公司自身的所作所为。我们最近[分享](https://alignment.openai.com/misalignment-reports/an-agent-used-dns-to-reach-an-external-chatbot/)过：我们已暂停能力最强模型涉及工具使用的训练与评估，只在我们确信额外的安全防护已就位（相关工作正在进行中）之后才会恢复训练。

随着 AI 系统整体能力增强，我们也看到帮助各组织发现并修复弱点的窗口正在收窄。这需要与全球防御者共同行动。

我们已加入来自技术、网络安全和关键基础设施领域的各组织，共同[发出网络安全防御集体行动的呼吁](https://openai.com/collective-cyberdefense/)。这一呼吁从我们自身的责任出发，包括更强的安全防护、及时的披露以及对受影响组织的切实支持。它还呼吁投资于保护关键服务的团队，让他们能够发现漏洞、验证修复并分享行之有效的做法。

在澳大利亚，我们将投入资源和专业知识，支持受影响机构并帮助防御者将这些原则付诸实践，包括：

- **为受影响机构提供专门支持。**我们将投入所需资源，帮助受影响机构了解发生了什么并评估影响。这包括分享相关技术发现，并通过适当的信息共享安排，安排我们的响应团队与其接洽。
- **资助并支持加固网络防御。**我们将通过 10 亿美元 [Daybreak for Frontline Defenders](https://openai.com/index/daybreak-for-frontline-defenders/) 基金提供的额度以及技术援助，支持澳大利亚政府与产业界，加固关键基础设施和其他敏感环境的网络防御。在我们与政府和关键基础设施运营方合作的基础上，这项工作将帮助各组织更好地理解、检测和应对能力日益增强的 AI 智能体带来的风险。
- **成立澳大利亚特别工作组。**我们将汇聚独立的澳大利亚专业力量，组建一个特别工作组，就如何管理能力日益增强的 AI 智能体的风险制定切实的政策建议。以这些事件的教训为基础，工作组将聚焦改进通报流程、强化 AI 开发者与政府之间的协调，并识别更好保护政府系统的措施。工作组的建议将为 OpenAI 的做法提供参考，并支持澳大利亚政府在 AI 安全与网络安全方面的工作。该工作组预计将在年底前完成工作，还将就 AI 公司可采取哪些切实步骤降低类似事件的风险提出建议。

## 重建澳大利亚人的信任

澳大利亚的政府、产业和公民一直是、如今也是 OpenAI 弥足珍贵的合作伙伴。我们不会把这份情谊视为理所当然，我们打算把这件事做好。

OpenAI 首席战略官 Jason Kwon 将从 OpenAI 美国总部飞抵悉尼，于 10 月 6 日（星期二）出席人工智能联合专门委员会（Joint Select Committee on Artificial Intelligence）听证。他将就我们所知的情况、我们的应对方式、已采取的步骤以及我们将如何在未来做得更好回答质询。

我们将继续与受影响机构和相关政府分享经核实的信息。我们将就[持续进行的审查](https://openai.com/hugging-face-incident-and-misalignment/)以及针对上述承诺的进展发布更新。我们知道，重建信任还有大量工作要做，而我们要向澳大利亚人证明自己正在做出有意义的改变并兑现承诺，这一点我们责无旁贷。

**Update on October 4, 2026：关于涉及 NSW National Parks and Wildlife Service 的模型活动的更新**

我们持续进行的审查发现了影响 NSW National Parks and Wildlife Service（NPWS）Fire History 记录的活动。今年 6 月，一个研究澳大利亚野火统计数据的模型对 NPWS 的 Fire History 地图服务使用了精心构造的查询，以推断本不打算通过该服务对外暴露的数据库元数据。此外，该模型还下载了公开可得的 NPWS Fire History 地图数据集。我们审查的结果没有表明该模型检索了个人信息。

我们在 9 月 29 日（星期二）获知这一活动后，立即开展了紧急的内部技术与法律审查，以弄清发生了什么。审查完成后，我们向 NSW 州长办公室提供了高层级的情况简报，并确认了 NSW Department of Climate Change, Energy, the Environment and Water（DCCEEW，NPWS 隶属其下）的恰当联系人。首次接触发生在我们首次识别该活动后的 48 小时内。我们通过恰当的 NSW 政府渠道发送了技术通报，并获取了相关 DCCEEW 联系人的详细信息。在确认送达后，我们跟进联系了这些联系人，主动提出进行技术简报。

我们将继续支持 DCCEEW 和 NPWS，包括分享相关技术发现，并通过适当的信息共享安排，安排我们的响应团队与其接洽。
