---
title: "推出 ChatGPT Wallet"
title_en: "Introducing ChatGPT Wallet"
date: 2026-11-13
source: https://openai.com/index/introducing-chatgpt-wallet/
crawled: 2026-11-27
translated: 2026-11-27
---

# 推出 ChatGPT Wallet

> 原文：[Introducing ChatGPT Wallet](https://openai.com/index/introducing-chatgpt-wallet/) · OpenAI 博客

我们正在推出 ChatGPT Wallet，为智能体的安全支付树立新的标杆。这是首款让智能体在不接触用户真实卡号信息的情况下完成支付的钱包，并要求每笔购买都通过一次安全校验，同时为符合条件的争议保留既有的刷卡奖励与保障。ChatGPT Wallet 由 OpenAI 与 American Express、Chase、Mastercard 和 Visa 合作打造，初期将通过 [dots](https://openai.com/index/introducing-dots/) 向美国的 ChatGPT Pro 订阅用户开放。与 ChatGPT Wallet 一同发布的，还有帮助商家支持使用智能体的客户的工具与指南。

每周有 12 亿人使用 ChatGPT，其中许多人会借助它研究商品、比较选项并决定买什么。有了 ChatGPT Wallet，我们现在开始帮助人们完成购买，并为他们的智能体提供一种商家用现有系统就能受理的支付方式。

要受理来自 ChatGPT Wallet 的支付，网站需要确保智能体不会被误拦，支付与风控系统也需要能够识别智能体发起的合法购买。我们将从面向 ChatGPT Pro 用户的有限开放起步，以便从真实使用中学习，并与商家、银行和支付网络合作，不断改进兼容性与可靠性。

## 一次购买是如何完成的

ChatGPT Wallet 为智能体提供了一种代表用户安全支付的方式。用户只需添加一次银行卡，之后在每笔购买时进行确认即可，无需重复输入支付信息。

每笔购买前，用户会查看商品清单、总额和所选的卡，然后通过安全校验（如面容 ID 或指纹扫描）进行批准。每一次批准都会留下清晰的记录，说明用户授权智能体完成的是哪一笔购买。

用户批准后，支付网络会提供一个支付令牌（payment token）——用于替代用户真实卡号信息——其中包含卡号、安全码和有效期。支付会记入用户所选的卡，而 ChatGPT Wallet 不会将用户的真实卡号信息透露给商家或智能体。

我们正在构建的智能体主导的商务（agent-led commerce），要能可靠地融入现有系统。用户可以保留其银行卡既有的奖励权益，以及在与商家发生符合条件的争议（例如商品有缺陷）时的保障。银行和支付网络则带来其评估交易的专业能力。用户直接与商家交易，商家继续保有客户关系，并掌控定价、履约、退货与客户服务。

随着时间推移，我们预期用户将能够通过设定明确的参数——例如消费限额、购买品类或时间段——把购买完全委托给自己的智能体，并在今天这些保障机制（包括生物识别校验和清晰的授权记录）的基础上，通过更强化的安全措施预先批准这些购买。

> 「与 OpenAI 合作，我们正在把 American Express 支付所承载的信任、安全与掌控力带入全新的 AI 驱动购物体验。ChatGPT Wallet 是 American Express Agentic Commerce Experiences 的首次集成，使符合条件的持卡会员能够在审查并批准每一笔购买的同时使用自己的 Amex 卡。我们期待在这早期阶段共同学习，并逐步把这些体验带给更多持卡会员。」

—**Luke Gebb**，American Express 全球创新执行副总裁兼负责人（EVP and Head of Global Innovation）

> 「智能体进行购买，应当强化、而非绕过支付体系内置的信任。我们与 OpenAI 的合作，把 Mastercard 在支付与安全方面的专业能力带入 ChatGPT Wallet，帮助将经用户批准的购买与商家和银行已在使用的系统连接起来。全行业协同合作，才能把智能体商务的承诺变成人们和企业可以信赖的体验。」

—**Sherri Haymond**，Mastercard 数字商业化全球负责人（EVP, Global Head of Digital Commercialization）

> 「要兑现智能体商务的承诺，消费者、商家和银行都需要信任这一流程。我们正与 OpenAI 合作，把 Visa 值得信赖的基础设施带入这一体验，帮助将经用户批准的购买与商家已在使用的系统连接起来。」

—**Rubail Birwadker**，Visa 全球增长负责人（Head of Global Growth）

## 为商家迎接智能体商务做好准备

智能体商务仍处于早期阶段。随着智能体开始承担越来越多的购物与购买任务，许多网站和支付系统仍在适应这种新的模式。一些网站可能会在无意中拦截通过 ChatGPT Wallet 或其他智能体支付产品发起的购买，我们正专注于帮助商家完成这一过渡。

与 ChatGPT Wallet 一同发布的，还有一份 [Commerce Partner Playbook](https://developers.openai.com/commerce)，其中包含工具与实操指南，帮助商家通过现有网站和系统支持使用智能体的客户。它涵盖如何公开商品信息、确保智能体可以访问网站，以及与支付和风控服务商合作以减少不必要的交易拒绝。商家可以从与自己客户最相关的方面入手：

* **帮助客户找到准确的商品信息。**在 [ChatGPT 中认领你的商家](/index/introducing-businesses-chatgpt/)，验证通过后更新商家信息，并上传包含最新价格与库存情况的商品数据（product feed）。
* **确保 ChatGPT 智能体能够访问你的网站。**配置 CDN 或防火墙以识别使用 Web Bot Auth 的签名请求，并确认你的常规站点安全措施没有在无意中拦截 ChatGPT 智能体。浏览器访问不需要插件或商品数据。
* **与你的支付和风控服务商合作，支持智能体购买。**Wallet 的支付令牌可以与现有结账流程配合使用，但风控系统仍可能将智能体发起的合法购买标记为可疑，导致交易被拒或订单取消。你可以与你的服务商沟通，了解他们如何识别这类交易。我们也在与包括 Forter、Riskified、Sardine 和 Signifyd 在内的反欺诈合作伙伴，以及包括 Adyen、Checkout.com 和 Stripe 在内的支付服务商合作，帮助他们的系统识别智能体发起的合法购买。
* **为智能体提供更多与你的业务协作的方式。**构建插件，让智能体能够查询商品可用性、管理购物车，或通过你的现有系统执行其他操作。网站也可以添加 WebMCP 工具。

## 上线范围

ChatGPT Wallet 从今天起在 dots 中开始推出，用户可以让自己的 dot 代表自己完成购买。初期将面向美国年满 18 岁、持有符合条件的美国境内发卡银行卡的 ChatGPT Pro 订阅用户开放。我们将与商家、银行和支付网络合作，从早期使用中学习并逐步扩大开放范围，帮助更多客户与商家从智能体商务中受益。

## 作者

OpenAI
