---
title: "安全概览：GPT-6 Astra"
title_en: "Safety overview: GPT‑6 Astra"
date: 2026-09-03
source: https://openai.com/index/safety-overview-gpt-6-astra/
crawled: 2026-12-22
translated: 2026-12-24
---

# 安全概览：GPT-6 Astra

> 原文：[Safety overview: GPT‑6 Astra](https://openai.com/index/safety-overview-gpt-6-astra/) · OpenAI 博客

今天，我们发布 GPT-6 Astra——我们有史以来广泛部署的能力最强的模型。Astra 是我们第一个在 Preparedness 框架下网络安全能力达到「临界」（Critical）级别的模型。

关于本次发布的安全性，最需要了解的几点如下：

1. **GPT-6 Astra 在网络能力上是一次显著跃升，达到了我们的 Critical 阈值。**这意味着，在具备合适工具和访问权限的情况下，GPT-6 Astra 能够在无人逐步引导的情况下，在许多防护严密的系统中发现此前未知的安全漏洞，并开发出新的利用方式。有鉴于此，我们显著强化了针对模型实施有害网络行动的防护——无论其源于滥用还是不对齐。我们还采取措施，确保 Astra 及类似模型的内部开发与部署安全，包括更严格的隔离、检查点加密、对包括思维链（CoT）在内的完整轨迹的全面监控，以及在内部使用前的阻断式对齐评测流程。
2. **GPT-6 Astra 比其前代模型稳健得多。**通过引入新的稳健性安全训练技术，GPT-6 Astra 相比 GPT-5.6 Sol 在抵御越狱方面显著更稳健，包括在更长轨迹上的表现。这一点由离线测试以及我们严格的内外部越狱测试与修复计划所证实。对于被标记为潜在高风险的用户，我们还额外训练了收紧模型拒绝边界的能力，使其更加保守，并覆盖更广的双重用途风险。我们使用回归测试确保 Astra 对此前测试期发现的越狱依然稳健，并用最新的内部红队攻击者进行了新一轮自动化红队测试，以验证我们的改进。
3. **GPT-6 Astra 的对齐优于 GPT-5.6 Sol。**Astra 在模型对齐上迈出了重要一步，其改进贯穿从预训练数据的构成到强化学习中的评分。我们发布了一套[新的对齐评测](https://deploymentsafety.openai.com/gpt-6-astra/alignment)，并发现 GPT-6 Astra 在尊重安全与安保边界、恪守自身授权范围方面更强。在一项使用超过 [54,000 个内部 Codex 任务](https://deploymentsafety.openai.com/gpt-6-astra/forecasting-misaligned-behavior-with-deployment-simulation-of-internal-codex-traffic)的部署模拟中，Astra 收到的较高严重度不对齐行为标记约为 Sol 的一半。
4. **我们正在广泛部署不对齐监控。**我们将模型对齐视为预防模型潜在不对齐行为的首要杠杆。但监控能让我们广泛洞察前沿模型的行为，照亮进一步改进对齐与安全的机会。此外，监控也为已检测到的不对齐行为提供额外一层防护。基于这些原因，我们还在 Astra 外部部署所涉及的所有工具使用推理中加入了不对齐监控，付出了可观的算力成本。该系统与我们的内部设置相互平行。
5. **GPT-6 Astra 的可监控性相对 GPT-5.6 Sol 有所下降。**我们对 GPT-6 Astra 的[可监控性](https://deploymentsafety.openai.com/gpt-6-astra/monitorability)和[可控性](https://deploymentsafety.openai.com/gpt-6-astra/cot-controllability)进行了大量研究。我们发现，GPT-6 Astra 比 GPT-5.6 Sol 更能控制自己的 CoT，也更不可能在 CoT 中留下不利于自己的信息。在对抗性设置下（即我们推动模型规避我们的监控器），我们发现模型能够在评测中策略性放水（sandbagging）而不被发现，并且在被要求执行[某些破坏任务](https://deploymentsafety.openai.com/gpt-6-astra/monitor-evasion)时，有时能躲过我们的内部监控器。我们尚未发现隐写式 CoT 推理的证据（例如把隐含推理藏进普通且看似无关的文字中），这表明规避风险可能主要局限于较低层次的推理任务。这些发现表明，Astra 级别的模型在对抗条件下可能躲过我们的 CoT 监控器。目前，这些发现主要来自对抗性评测（即当我们指示模型规避监控时），而且总体上我们的对齐评测显示，Astra 总体上比 GPT-5.6 Sol 更不可能违反安全与安保限制。不过，我们严肃对待这一趋势，并将随着模型能力增强，继续研究这些发现及其对可监控性的影响。OpenAI 一直致力于保留和利用思维链监控，保持 CoT 可监控性是该研究计划的核心目标。但这些结果也凸显了发展超越检视模型思维链的对齐审计技术的重要性。
6. **GPT-6 Astra 更负责任地应对浏览与办公环境：**GPT-6 Astra 相比 GPT-5.6 Sol 对提示注入显著更稳健。我们还测试了模型在真实浏览和专业计算机环境中的行为，发现与 GPT-5.6 Sol 相比，它显著更不可能执行不对齐且具有潜在破坏性的操作（例如未授权交易、数据丢失、过度访问或绕过管控）。在智能体场景中处理有害请求时——例如协助策划暴力袭击或实施诈骗——它的行为也更安全。
7. **GPT-6 Astra 在高风险场景中显著更安全。**面对来自生产环境和对抗性人工红队测试的高难度请求，GPT-6 Astra 的应对比 GPT-5.6 Sol 更安全。Astra 在安全完成不安全请求与避免对无害请求的不必要拒绝之间实现了帕累托改进。这些改进还延伸到高严重度场景——危害风险来自更广泛的上下文而非显式请求的场景。对未满 18 岁的用户，Astra 也更一致地适用适合年龄的安全边界。

更多信息请参见[完整系统卡片](http://deploymentsafety.openai.com/gpt-6-astra)。
