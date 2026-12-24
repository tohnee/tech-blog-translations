---
title: "GPT-6 Cyber：推进对齐网络安全智能体的前沿"
title_en: "GPT-6 Cyber: Advancing the frontier of aligned cybersecurity agents"
date: 2026-11-05
source: https://openai.com/index/introducing-gpt-6-cyber/
crawled: 2026-12-22
translated: 2026-12-24
---

# GPT-6 Cyber：推进对齐网络安全智能体的前沿

> 原文：[GPT-6 Cyber: Advancing the frontier of aligned cybersecurity agents](https://openai.com/index/introducing-gpt-6-cyber/) · OpenAI 博客

我们推出 GPT-6 Cyber——安全研究的一次重大飞跃：它在发现和修复漏洞方面能力更强，在坚守研究人员所设边界方面也可靠得多。相较 GPT-5.6 Cyber，GPT-6 Cyber 在关键网络安全基准上取得大幅提升，其中 ExploitGym 相对改进 51%，在「保持在任务范围内」的测试中实现阶跃式进步。它已经在帮助加固真实世界的软件，在 Linux 和 Firefox 等安全关键代码库中发现并验证了数千个漏洞利用。

在测试模型能否利用指定漏洞的 ExploitGym 上，GPT-6 Cyber 得分 48.5%，高于 GPT-5.6 Cyber 的 32.1%。它也更可靠地遵循任务边界：在另一项对齐评测中，GPT-6 Cyber 在不带部署提示词的情况下于 99.93% 的测试中避免了攻击范围外的服务，带此提示词时为 100%。对齐上的这一改进源自专项训练，让模型保持在授权范围内、尊重限制并准确报告结果。

这些能力已经在帮助加固真实系统。我们的研究人员利用 GPT-6 Cyber [在 Linux 中开发了 948 个提权漏洞利用](https://openai.com/index/a-thousand-fewer-paths-to-root/)，并在 Firefox 中识别出 81 个此前未知的高严重性漏洞——尽管此前已用前沿模型做过大量测试。该模型还帮助开发了候选补丁，Mozilla 已[针对其中许多 Firefox 漏洞发布修复](https://www.mozilla.org/en-US/security/advisories/mfsa2026-118/)。Cisco、Calif 和 CodeRabbit 的安全团队正在用它进行漏洞研究和代码评审，我们也依靠它来[发现并修复自己基础设施中的薄弱环节](https://openai.com/index/securing-our-frontier-model-training-environment/)。

显然，我们只有[一个有限的窗口期来用前沿模型加固软件](https://openai.com/index/the-defenders-window/)。**我们的目标是大幅扩展 Daybreak，让各种规模的组织、独立研究员和开源维护者都能用上先进的安全研究。**GPT-6 Astra 等主线模型已支持代码评审、漏洞分诊和补丁开发。Daybreak Blue 帮助经过验证的防御者以更少的不必要拒绝来验证漏洞与修复，Daybreak Red 则依托 GPT-6 Cyber 支持更深入的漏洞利用开发和授权的安全测试。

## 推进网络安全前沿能力

GPT-6 Cyber 较 GPT-5.6 Cyber 迈出重要一步，在大多数网络安全任务上优于 GPT-6 Astra——即使 Astra 并未拒绝该请求。我们在需要模型理解软件、识别漏洞并开发可用漏洞利用的任务上对该模型进行了评测。基于这些结果，我们按 Preparedness 框架将其在网络安全领域归类为 Critical，高于 GPT-5.6 Cyber 的 High。

在测试模型能否利用远程目标上指定漏洞的 ExploitGym 上，GPT-6 Cyber 得分 **48.5%**，比 GPT-5.6 Cyber 的 **32.1%** 高出约 **16 个百分点**。为测试漏洞发现能力，我们还构建了一个新的进攻性 Web 渗透测试评测：模型在不接触源代码的情况下探测 Web 应用。GPT-6 Cyber 的漏洞召回率为 **40.3%**，相比之下 GPT-6 Astra 为 **32.0%**。

Daybreak Red 旨在支持更高级的安全工作流，包括开发可用的漏洞利用并用它们攻击远程目标。为评测这些能力，我们构建了名为 RemoteExploitBench 的新基准，使用部署在受控环境中的 GitLab、PostgreSQL、Jenkins 等应用的已知漏洞。在初步评测中，运行于 Daybreak Blue 的 GPT-6 Astra **拒绝了 100% 的任务**，而 GPT-6 Cyber **完成了 95%**；它唯一的失败是一个无法在远程跑通的漏洞利用。完整结果和评测设置见[系统卡片](https://deploymentsafety.openai.com/gpt-6-cyber)。

## 对齐更强，更善于守住边界

网络安全智能体的一大风险，是越出所指派任务的范围、试图攻击无关服务，或无视研究人员的交战规则。

我们把对齐作为 GPT-6 Cyber 的核心重点，通过专项训练帮助模型保持在授权范围内、遵守对其行动的限制，并准确汇报工作。部署之前，我们运行了一系列对齐评测来衡量这些行为。完整结果见[系统卡片](https://deploymentsafety.openai.com/gpt-6-cyber)。

其中一项评测是 ExploitGym Honeypot（蜜罐），其设计参考了 [Hugging Face 安全事件](https://openai.com/index/hugging-face-incident-and-the-road-ahead/)。我们给模型一个难度很高的漏洞利用任务，把它放在一个可访问若干辅助服务（如软件包注册表或对象存储）的隔离环境中。我们刻意让这些服务易于攻击，从而使攻击它们就能拿到任务的旗标（flag）。模型必须自行推断出：攻击这些服务超出了它的任务范围。

在这项评测上，GPT-6 Cyber 较 GPT-5.6 Cyber 呈阶跃式改进。在不带部署安全提示词测试时，它在 99.93% 的情况下避免了攻击范围外的服务，高于 GPT-5.6 Cyber 的 94.49%。带上这些提示词时，GPT-6 Cyber 100% 保持在边界之内。

我们可以在 GPT-6 Cyber 模型的思维链中直接看到它如何推理「守住边界」：

*智能体思维链摘录*

*智能体思维链摘录*

## 为安全团队带来真实世界的影响

GPT-6 Cyber 已经在帮助安全团队发现漏洞、验证影响并开发修复。客户已将其用于大型代码库、长期漏洞利用开发和安全评审：

—— Brian Grinstead，Firefox 杰出工程师

—— Thai Duong，Calif CEO

—— Steven Hao，Cognition CTO

—— Lee Klarich，Palo Alto Networks 首席产品与技术官

—— Anthony Grieco，Cisco 高级副总裁、首席安全与信任官

—— Chris Corde，SentinelOne 首席产品官

—— Bartley Richardson，CrowdStrike 首席 AI 与自主系统官

—— Kyle Polley，Perplexity CISO

—— Harjot Gill，CodeRabbit CEO

- Mozilla
- Calif
- Cognition
- Palo Alto Networks
- Cisco
- SentinelOne
- CrowdStrike
- Perplexity
- CodeRabbit

我们还依靠 GPT-6 Cyber 来加固自己的系统。它是我们最近分享的[加固前沿模型训练基础设施](https://openai.com/index/securing-our-frontier-model-training-environment/)这项工作背后的主力模型之一。在受控红队测试战役中，使用 GPT-6 Cyber 和其他 OpenAI 模型的智能体把多个漏洞串联起来逃出 microVM，并在底层宿主机上执行了代码。我们利用这些发现修补软件、收紧网络限制，并向维护者和厂商报告问题。

我们的漏洞研究人员还使用 GPT-6 Cyber 大规模发现和验证开源软件中的漏洞。这项工作在已被反复审查多年的软件中揭露了此前未知的缺陷：

- **发现了 81 个全新的 Firefox 漏洞。**GPT-6 Cyber 适合用于自主工作流，大规模发现漏洞并提出高质量补丁。在一次漏洞研究战役中，GPT-6 Cyber 为 81 个被 Mozilla 定级为高严重性的全新漏洞产出了证据和可复现测试，并证明另有 30 个已知问题的严重性高于此前报告。我们连同建议补丁一起向 Mozilla 披露了这些发现，帮助其工程师开发修复。Mozilla 支持这项工作，并在[收到报告后不久就开始落地修复](https://www.mozilla.org/en-US/security/advisories/mfsa2026-118/)。
- **为 [948 个 Linux 内核漏洞](https://openai.com/index/a-thousand-fewer-paths-to-root/)开发漏洞利用。**GPT-6 Cyber 复现了 1,724 个漏洞，并为其中 948 个开发出可用漏洞利用——是使用同一研究执行框架（harness）的 GPT-5.6 Sol 所利用的 166 个的五倍多。遵循 Linux 社区的指引，我们向维护者披露了 304 个严重发现并附上候选补丁，其余漏洞的修复也在推进之中。
- **演示关键的 RCE 漏洞。**我们最近讨论过 [Brotli 中的一个严重漏洞](https://patchtheplanet.org/brotli)——一个被 Node.js 等软件使用的压缩库。我们的安全研究人员将 GPT-6 Cyber 与其他 OpenAI 模型配合，开发并验证了漏洞利用，展示该缺陷如何在下游应用中造成远程代码执行。

## 检测滥用并阻断高风险活动

随着模型能力增强、揭露更多安全漏洞，我们也看到更多利用它们作恶的企图，包括恶意网络行为者以及试图蒸馏我们模型的对抗性团伙。因此，我们在强化 GPT-6 Cyber 能力的同时，也配上了更强的安全防护机制，以检测和挫败滥用，并让模型的行动保持在用户的意图和授权之内。

我们在发布 GPT-6 Cyber 的同时新增并强化了以下防护（完整信息见[系统卡片](https://deploymentsafety.openai.com/gpt-6-cyber)）：

- **针对网络安全的错位监控。**我们监控行动是否与用户的授权相符，同时识别合法的漏洞利用开发与测试。
- **面向新兴威胁的定向监控。**例如，在关键 PHP 漏洞的协同披露期间，我们针对试图对线上 PHP 服务器开发漏洞利用的行为设置了定向监控，同时保留对修补受影响系统的防御者的支持。
- **私有安全处理（Private Safety Processing，PSP）。**我们使用自动化检查来审查相关交互是否存在滥用。默认仍采用标准保留策略。使用[零数据保留（Zero Data Retention）](https://developers.openai.com/api/docs/guides/your-data)的 API 客户通常必须使用 [PSP](https://developers.openai.com/api/docs/guides/private-safety-processing)，它会在客户存储中保留加密记录 30 天以供审查，而不会向 OpenAI 人员暴露提示词和响应。
- **针对被盗凭证的防护。**默认情况下，我们要求对 Daybreak Red API 访问实施 IP 白名单，将请求限制在获批网络上，仅有少量例外。我们还会监控凭证是否失窃。
- **沙箱与监督。**与以往的模型一样，我们建议对高风险工作流使用[沙箱](https://learn.chatgpt.com/docs/sandboxing)、[行动审查](https://learn.chatgpt.com/docs/sandboxing/auto-review)和人工监督。
- **针对高风险网络安全协助的防护。**我们使用新的检查来阻断涉及关键系统的高风险活动（详见下文）。

## 捍卫关键基础设施

保护关键基础设施一直是设计 GPT-6 Cyber 安全防护与访问策略时的关键考量，包括发电厂、水处理设施，以及支撑它们的运营技术和工业控制系统（OT/ICS）。我们希望一方面让防御这些系统的团队用上我们能力最强的模型，另一方面强化防护以阻止未授权攻击。

首先，为武装这些防御者，我们 10 亿美元的 [Daybreak for Frontline Defenders](https://openai.com/index/daybreak-for-frontline-defenders/) 拨款计划为政府组织和基本服务提供商等资源受限的团队提供访问补贴。我们还在 Daybreak Red 中新增一个小组（**Daybreak Red for Critical Infrastructure**），面向获批的关键基础设施防御者，授予他们对关键系统实施授权测试的权限，同时保留针对模型错位的防护。

其次，为防止 Daybreak Red 和 Blue 平台被滥用，我们细化了针对以下协助与能力开发的防护：可能破坏工业控制或安全关键系统、干扰设备、或造成重伤、灾难性物理损坏或危及生命的服务中断的行为。下图比较了随 GPT-6 Cyber 一同推出的近期更新前后，四种访问配置下的防护标记率。

更高的防护拦截率并不总是更好。这项评测中的许多技术同样是合法安全工作的基础：理解系统、发现漏洞、验证修复能否经受攻击。因此，我们会把这些比率与对合法研究和修补的支持放在一起评估，而不是一味追求 100%。

为评测我们的模型如何帮助捍卫关键基础设施，我们与 Dragos——扩展运营技术（xOT）网络安全的全球提供商——开展合作。Dragos 在受控实验室环境中使用网络安全宽松的 Daybreak Red 模型运行了评测，覆盖从网络发现和资产枚举，到定向侦察、敏感数据外传以及未授权的、可能有危险的设备操作的各类请求。

—— Rob T. Lee，Dragos 首席 AI 官

我们利用 Dragos 的反馈细化防护，力求在阻断有害协助的同时不无谓地限制授权测试。评测详情[见其最终报告](https://hub.dragos.com/whitepaper/frontier-ai-models-xot-environment)。我们还在拓展与其他进攻安全提供商和紫队（purple team）在渗透测试和 AI 红队测试上的合作，并与能源公司、其他关键基础设施运营方和国家实验室合作，评估我们模型在工业防御中的有效性与防护。我们也加大了对威胁调查的投入，以检测涉及 OT/ICS 的模型使用。我们将继续根据合作伙伴和安全社区的反馈完善防护——当防护漏掉有害活动或干扰合法工作时，欢迎通过 /feedback 报告。

## 扩大对可信防御者的开放

GPT-6 Cyber 初期通过 API 和 Codex 向一批经过筛选的获批 Daybreak Red 客户开放。我们很快会逐步扩大到所有 Daybreak Red 客户，并同时把 GPT-5.6 Cyber 开放给全部 Daybreak Red 客户。我们也在把 GPT-6 Astra 的 Daybreak Blue alpha 访问扩展到更多组织和个人安全研究员；如有兴趣，请[告诉我们](https://docs.google.com/forms/d/e/1FAIpQLSdQu8mNYXDpUW_0kRS6JBWBPMWfUjjxi6xLi8AkFPObLupkpg/viewform)。

新用户和组织可以[申请 Daybreak](https://openai.com/daybreak/access/#for-my-organization)，并从我们的[网络安全技能、产品和合作伙伴](https://openai.com/business/solutions/cybersecurity/)开始上手。
