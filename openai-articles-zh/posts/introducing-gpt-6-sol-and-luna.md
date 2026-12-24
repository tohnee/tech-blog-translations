---
title: "GPT-6 Sol 与 Luna 发布"
title_en: "Introducing GPT-6 Sol and Luna"
date: 2026-12-21
source: https://openai.com/index/introducing-gpt-6-sol-and-luna/
crawled: 2026-12-22
translated: 2026-12-24
---

# GPT-6 Sol 与 Luna 发布

> 原文：[Introducing GPT-6 Sol and Luna](https://openai.com/index/introducing-gpt-6-sol-and-luna/) · OpenAI 博客

**Update on November 17, 2026：**了解 OpenAI 面向专业工作的最新模型：[GPT-6.2 Astra 与 Sol](https://openai.com/index/introducing-gpt-6-2-astra-sol/)。

**Update on September 29, 2026：**了解 OpenAI 的最新模型：[GPT-6.1 Sol](https://openai.com/index/introducing-gpt-6-1-sol/)。

---

本月早些时候，我们发布了 [GPT-6 Astra](https://openai.com/index/gpt-6-astra/)——世界上智能程度最高、对齐最好的模型。最苛刻、最重要的项目依然需要 Astra 的全部深度，但工作有不同的规模、节奏和预算。

因此，我们用 **GPT-6 Sol** 和 **GPT-6 Luna** 扩展 GPT-6 家族。GPT-6 Astra 开启了新一代智能——这两款模型通过在成本效率上推进前沿，帮助把这份智能的红利分发出去。我们采用与 GPT-6 Astra 相似的方法训练 GPT-6 Sol 和 Luna，把 Astra 在专业工作、事实性、编程、计算机使用和对齐上实现最先进表现的进步，带给更快、更便宜的模型。

GPT-6 系列模型在整个成本–智能曲线上领先，在每个档位都兼具卓越能力与能大规模高效交付它们的基础设施。缓存和推理的改进让我们能以更低成本提供这些模型，我们也把节省直接让利用户和客户——**Sol 和 Luna 的 API 价格相较其 GPT-5.6 促销价降低 50%**。这些改进加在一起，让先进 AI 在规模化前提下适用于更多日常任务和应用。

### GPT-6 API 定价

| **模型** | **输入** | **输出** | **降价幅度** |
|---|---|---|---|
| GPT-5.6 Sol → **GPT-6 Sol** | $4 → **$2** | $20 → **$10** | 降价 50% |
| GPT-5.6 Luna → **GPT-6 Luna** | $0.20 → **$0.10** | $1.20 → **$0.50** | 降价 50% |

*价格为每 100 万 token 计。*

**GPT-6 Astra** 依旧是我们全方位最强的模型。当你想要最好的结果和不妥协的体验时，选它。

## 全家族的进阶

GPT-6 Sol 和 Luna 为你已经熟悉并在使用的模型带来智能升级和成本效率，覆盖最能帮助你完成复杂工作的各项能力。

### 专业工作

GPT-6 Sol 能承担困难的工作任务，同时以更高的用量限额和更低成本给你更多迭代空间，相较同价位的竞品模型提供更多智能和更好的结果。

在测试跨应用业务工作流的 **AutomationBench** 上，xhigh 投入的 GPT-6 Sol 胜过 max 投入的 Claude Opus 5，而每任务成本仅为 Opus 5 的 9%。在 high 投入下，GPT-6 Luna 较前代提升 5.4 个百分点，每任务成本低 58%。

*在 [AutomationBench 1.0.6](https://zapier.com/benchmarks) 中，AI 智能体使用 47 个工具，在销售、市场营销、运营、客服支持、财务和人力资源的端到端工作流上接受测试。Claude Fable 5.1 的数据点低估了其实际成本，因为未计入 Opus 5 回退的成本，而回退发生在约 40% 的任务上。*

GPT-6 Sol 还以远低于 Claude Fable 5.1 的成本超过它，甚至胜过低投入的 GPT-6 Astra。

| **模型（及投入）** | **得分** | **每任务成本** |
|---|---|---|
| GPT-6 Sol（xhigh） | 33.2% | $0.27 |
| GPT-6 Astra（low） | 30.3% | **3.9x** GPT-6 Sol |
| Claude Opus 5（max） | 26.9% | **11.1x** GPT-6 Sol |
| Claude Fable 5.1 含 Opus 5 回退（max） | 31.4% | **>8.9x** GPT-6 Sol *（回退成本未报告）* |

在评测智能体处理复杂专业工作流能力的 **Agents' Last Exam** 上，max 投入的 GPT-6 Sol 得分 56.4%，高于 Claude Opus 5 在该评测中的最高分，且每任务成本低 60%。

*在 [Agents' Last Exam V1](https://agents-last-exam.org/) 中，AI 智能体在横跨 55 个子行业的长时程、具有经济价值的任务上接受评测，覆盖在计算机上完成的大多数主要专业工作领域。*

### 事实性

回答是否有用取决于把事实搞对，我们在事实可靠性上持续推进。在我们的内部事实性评测（基于用户标记出我们模型错误的去标识真实对话）上，GPT-6 Sol 的错误约为前代的一半，以低得多的成本逼近 Astra 级别的可靠性。GPT-6 Luna 也有大幅改进；在较高投入档位，它以约百分之一的成本匹敌 GPT-5.6 Sol。

*我们在这里基于去标识的 ChatGPT 对话评测事实性，这些对话中用户标记了先前模型的事实错误。这些诱发错误的对话不代表典型使用场景——典型场景中事实错误更为罕见。得分未按长度控制；不过我们的冗长度扫描显示，结果与回答长度几乎无关。*

### 编程

今年，编程智能体开始处理比以往任何时候都更复杂、范围更广、耗时更长的任务。在 OpenAI，我们的内部使用呈指数级增长。按 API 价格折算，日 token 用量中位数研究员已超过 600 美元，第 90 百分位研究员超过 7,000 美元（[Research acceleration: The view inside OpenAI](https://openai.com/index/research-acceleration-view-inside-openai/)）。随着编程智能体承担更长、更苛刻的任务，持续使用的成本愈发重要。GPT-6 Sol 和 Luna 将强劲的编程表现与更低的 API 价格结合，给开发者更多迭代空间，也让团队更有底气把更宏大的任务交给 Codex。

在评测编程智能体能否产出可合入真实代码库的变更的 **FrontierCode** 上，GPT-6 Sol 较 GPT-5.6 Sol 大幅提升，并能以低得多的成本匹敌 Claude Fable 5.1 xhigh。

*在 [FrontierCode 1.1 Main](https://cognition.com/frontiercode) 中，AI 智能体编写的代码不仅按正确性评分，还按「可合入性」评分：例如测试质量、范围控制、代码风格和对代码库标准的遵守。*

在测试真实代码库中复杂软件工程任务的 **DeepSWE v1.1** 上，max 投入的 GPT-6 Sol 得分 68.8%，与 Claude Fable 5 在该评测中的最高分——xhigh 投入下的 69.9%——相差在 1.1 个百分点以内，而每任务成本约低 80%。

max 投入的 GPT-6 Luna 得分 66.6%，与 medium 投入的 Claude Opus 5 和 Fable 5 相当。在这些对比中，Luna 每任务成本比 Opus 5 低 93%，比 Fable 5 低 96%。

*在 [DeepSWE 1.1](https://deepswe.datacurve.ai/) 中，AI 智能体解决原创的长时程软件工程任务。*

### 计算机使用

虽然 GPT-6 Astra 仍是世界上最好的计算机使用模型，GPT-6 Sol 和 Luna 提供了比前代更具成本效率的表现。在 **OSWorld 2.0 offline** 上，xhigh 投入的 GPT-6 Sol 取得与 medium 投入的 Claude Opus 5 相近的分数——60.5% 对 60.3%——而每任务成本约低 80%。GPT-6 Luna（max）能以十分之一的成本超过 GPT-5.6 Sol（medium）。

*在 [OSWorld 2.0](https://osworld-v2.xlang.ai/) 中，AI 智能体尝试横跨日常与专业任务的长时程计算机使用工作流。我们报告 v2026.08.08 版本离线集上的部分奖励（partial reward）。*

### 协作风格

我们也把 GPT-6 Astra 改进的沟通风格带到了 Sol 和 Luna，我们认为这在技术和编程对话中会尤其明显。可以期待：更清晰、更少行话、更少奇怪的措辞、更少低价值的细节，以及整体上略短而不失实质的回答。

*风格固然主观，但我们更偏好 GPT-6 Sol 在这里的回复。它不那么急于下结论，花更少时间复述对提问者可能显而易见的细节（例如网站有四个页面），使用更少含糊的语言（例如 "bento feel"、"reshaping… around that system"），更坦率地说明自己查了什么、没查什么，也不会不必要地分享实现细节（比如它的图像工具提示词）。*

## 改进面向智能体与长对话的缓存

在降低 token 价格之外，我们也在帮助基于 GPT-6 构建的开发者在其应用复用的上下文上节省更多。我们改进了 GPT-6 的提示词缓存，默认带来更高的缓存命中率，帮助智能体复用更多上下文、更快响应，并享受缓存输入 token 读取 90% 的折扣。

开发者也有更多方法来度量和优化缓存表现：

- **监控与诊断。**[提示词缓存仪表盘](https://platform.openai.com/usage?usage_section=prompt-caching)显示多少输入被缓存以及它随时间的变化。[诊断工具](https://developers.openai.com/api/docs/guides/prompt-caching/diagnostics)帮助解释错失的缓存机会以及该如何修复。
- **在不破坏缓存的情况下调整推理投入和工具可用性。**为更难的任务调高[推理投入](https://developers.openai.com/api/docs/guides/reasoning#change-reasoning-mid-conversation)，或为更简单的后续对话调低它；随着智能体需求变化[启用或禁用工具](https://developers.openai.com/api/docs/guides/prompt-caching#how-to-optimize-prompt-caching)。这两种控制现在都会保留早先的上下文以供缓存复用。
- **优化哪些前缀被缓存。**显式断点让开发者选择缓存提示词前缀在哪里结束。这给开发者更多缓存复用控制权，也能提升表现。

GitHub 报告称，过去几个月里，这些改进使其面向 OpenAI 模型的数十亿请求中需要全新处理的提示词 token 份额降低了超过 50%，帮助 Copilot 更快响应。

## 持续改进对齐

GPT-6 Sol 和 Luna 建立在 Astra 引入的对齐工作之上——Astra 是我们迄今对齐最好的模型。在我们的对齐评测中，Sol 和 Luna 相较各自的 GPT-5.6 前代都有改进，包括更低的关于自身编程工作的误导性声明率。

下面的评测刻意测试挑战性情境，并不度量典型使用中的失败率。完整结果见[系统卡片](https://deploymentsafety.openai.com/gpt-6-astra)。

## 可用性

GPT-6 Sol 和 GPT-6 Luna 即日起在 ChatGPT Work 和 Codex 中面向所有 Plus、Pro、Business、Enterprise 和 Edu 用户开放。Free 和 Go 用户可在桌面应用中使用 GPT-6 Luna。这些模型尚未在 Chat 中提供。在 OpenAI API 中，它们以 `gpt-6-sol` 和 `gpt-6-luna` 提供。

为了让服务对每个人保持稳定，我们计划在一天内逐步在 ChatGPT 中推出这些模型。如果你在 ChatGPT Work 或 Codex 中还没有看到新模型，请稍后再试。

---

*GPT 的评测在我们的研究环境中或通过我们的 API 进行，由于系统提示词、可用工具等差异，其输出可能与生产环境 ChatGPT 略有不同。竞品模型的评测取自公开报告。Claude Fable 5.1 分数缺失时采用 Claude Fable 5 的报告分数。*
