---
title: "Greptile 借助 GPT‑6 Astra 把缺陷检测带向代码评审之外"
title_en: "Greptile takes bug detection beyond code review with GPT‑6 Astra"
date: 2026-10-26
source: https://openai.com/index/greptile-code-review-codex-astra/
crawled: 2026-12-22
translated: 2026-12-23
---

# Greptile 借助 GPT‑6 Astra 把缺陷检测带向代码评审之外

> 原文：[Greptile takes bug detection beyond code review with GPT‑6 Astra](https://openai.com/index/greptile-code-review-codex-astra/) · OpenAI 博客

[Greptile](https://www.greptile.com/) 构建的 AI 智能体能够在完整代码库上下文下评审并测试代码变更。「我们的主业就是减少缺陷、让全世界的软件更可靠。」联合创始人兼 CEO Daksh Gupta 说。

在 Daksh 看来，要完成这一使命，不仅要阅读应用的代码，还要测试应用的实际行为，而 GPT‑6 Astra 的计算机使用（computer use）能力为 Greptile 提供了大规模自动化测试的途径。

—— Daksh Gupta，联合创始人兼 CEO，Greptile

## 用 GPT‑6 Astra 大规模测试应用

验证一个拉取请求，需要检查代码在逻辑上是否正确、是否符合开发者的意图、是否安全，以及会不会破坏既有功能。其中一部分测试必须真正把应用跑起来，因为只读代码未必能暴露问题。

Daksh 举了一个例子：某个按钮在用 iPhone 访问网站时消失了。借助 GPT‑6 Astra，Greptile 可以为一个拉取请求启动开发服务器，把浏览器调整到 iPhone 尺寸的视口，并模拟用户在应用中一路操作。模型的视觉理解能力让它能够检查屏幕、发现那个被隐藏的按钮。

「考虑到如今我们借助这些模型发布代码的速度，让一家 QA 公司测试你的所有变更，慢得不切实际。」他说。有了 GPT‑6 Astra，Greptile 可以大规模地自动化这类应用测试。

## 用 Daybreak 加固客户的防线

Daksh 说，更强大的模型也让攻击者更容易利用应用漏洞，让企业面临风险——甚至是那些过去并不算典型目标的企业。

「我们希望让一家初创公司也能轻松地保护自己的系统，」Daksh 说。「借助 Daybreak，我们能以一种非常安全的方式做到这一点，并确保我们的客户拥有比对手攻击手段更精细的防御机制。」

## 用 Codex 减少缺陷与返工

Greptile 的 Knowledge Base 会对公司的代码库建索引，并以人和智能体都可读的形式记录其工作方式。该公司通过模型上下文协议（Model Context Protocol，MCP）服务器把这些文档提供给 Codex。

这让 Codex 写出的代码能够遵循客户既有的模式。据 Daksh 介绍，已有数千家客户把 Codex 接入了 Greptile 的知识库。

为了衡量效果，团队会追踪 AI 生成代码被回退（revert）的频率。「当我们为智能体提供上下文时，回退更少发生，客户既省时间又省推理成本。」Daksh 说。客户可以把省下的资源投入新工作，而不是反复返工同样的变更。

Greptile 自己也用 Codex 构建软件和智能体。「我们是 Codex 的重度用户，」Daksh 说，「每一个职能都有大量使用，工程团队尤其如此。」

## 用 Ultrafast 展望更快的开发

Daksh 解释说，对 Greptile 而言，唯一真正的瓶颈是团队能多快把想法变成可运行的软件。他说，模型智能对许多任务来说已经足够，因此他把 Ultrafast 视为加快开发的方式。

—— Daksh Gupta，联合创始人兼 CEO，Greptile

他的长期目标是让关键企业软件的变更和发布像发布一个副业项目一样容易，而 OpenAI 正在帮助 Greptile 构建实现这一目标所需的验证体系。

## 加入工作的新时代
