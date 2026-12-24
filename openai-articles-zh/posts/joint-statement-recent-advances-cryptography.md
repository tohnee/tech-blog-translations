---
title: "OpenAI 与 Anthropic 关于密码学最新进展的联合声明"
title_en: "Joint statement from OpenAI and Anthropic on recent advances in cryptography"
date: 2026-12-05
source: https://openai.com/index/joint-statement-recent-advances-cryptography/
crawled: 2026-12-22
translated: 2026-12-24
---

# OpenAI 与 Anthropic 关于密码学最新进展的联合声明

> 原文：[Joint statement from OpenAI and Anthropic on recent advances in cryptography](https://openai.com/index/joint-statement-recent-advances-cryptography/) · OpenAI 博客

近几个月，OpenAI 和 Anthropic 的研究者在测试未发布模型时，各自独立地发现了保护互联网的部分密码学中存在的一些弱点。这些弱点位于底层数学之中，且一直存在。这些发现不影响 NIST 的后量子标准，也不构成对公众的直接威胁。

我们第一时间向美国政府报告了这些弱点，此后一直与政府紧密合作，包括就披露什么、何时披露进行密切磋商，同时强调负责任且迅速推进的必要性。政府在[其 12 月 2 日的公告](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/)中提及了这些发现。

我们坚决支持[政府的呼吁](https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities)，即加快向后量子密码学的迁移——新标准依赖的数学原理并不相同，不存在同样的弱点。这些弱点也与 [Anthropic 最近关于格密码学的论文](https://github.com/anthropics/formal-math/tree/main/lattices)无关。

AI 正在快速进步，而美国的实验室并不是世界上仅有的研究实验室。我们和所有其他各方都可以通过采取 NSA 列出的步骤来应对这些挑战。OpenAI 和 Anthropic 正在大力推进自身系统的迁移，把原本需要数年的日程提前到 2027 年上半年，关键系统会更早完成迁移。

我们测试模型的密码学能力，是为了在发布之前了解它们能做什么，也是因为尽早发现弱点能给防御者争取行动时间。这是密码学领域的最佳实践：系统通过经受住一次次破解尝试来赢得信任。正如图灵奖得主、密码学家 Shafi Goldwasser [本周所写](https://fortune.com/2026/12/04/ai-quantum-computing-cryptography-goldwasser-anthropic-lattice/?googsrc=ai-uk)，放慢正当研究的步伐，并不能阻止对手做出类似的发现。我们已限制对这些发现的访问，加强了围绕我们最强模型的安全防护，并且不会公布我们的方法或确切的发现时间线。两家公司也都在加强围绕我们的商用和内部模型的防护，以防止它们被用来帮助开发针对广泛使用密码学的新攻击。
