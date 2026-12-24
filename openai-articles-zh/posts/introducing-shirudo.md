---
title: "OpenAI 与 Cisco 联合推出 Shirudo"
title_en: "OpenAI and Cisco introduce Shirudo"
date: 2026-11-23
source: https://openai.com/index/introducing-shirudo/
crawled: 2026-12-22
translated: 2026-12-24
---

# OpenAI 与 Cisco 联合推出 Shirudo

> 原文：[OpenAI and Cisco introduce Shirudo](https://openai.com/index/introducing-shirudo/) · OpenAI 博客

OpenAI 与 Cisco 正在发布 Shirudo——一个开源运行时，帮助团队在滚动推出补丁期间保护 Linux 系统。在一项[受控测试](https://isovalent.com/blog/post/cisco-openai-shirudo/)中，由 Codex 生成的护盾阻止了针对运行中 Elasticsearch 服务的 Java4Shell 漏洞利用企图，且无需重启。

我们邀请全行业的开发者、安全研究员和基础设施运维者帮助进一步发展该项目。该项目汇聚了 OpenAI 的前沿 AI、安全与基础设施研究，以及 Cisco 的基础设施与安全专长，帮助保护人们每天依赖的系统。

测试和部署一个补丁仍可能需要数天或数周。在此期间保护一项服务颇具挑战，因为漏洞利用和合法请求可能依赖同一个 Linux 操作。完全阻断该操作可能让服务下线。

Shirudo（日语中意为「护盾」）旨在帮助安全团队驾驭这一权衡。团队可以测试一种称为护盾（shield）的临时防护是否阻断了暴露漏洞的行为、同时放行合法请求。运维者批准护盾后，可以在服务持续运行的同时将其部署。

—— Greg Brockman，OpenAI 总裁兼联合创始人

## Shirudo 的工作原理

Shirudo 使用 eBPF——一种允许小程序在操作系统内部特定位置运行的 Linux 技术。这让我们得以观察可疑活动，并对运行中的系统施加有针对性的安全防护。

![守护智能体使用 eBPF 探针观察内核与网络活动，并使用 eBPF 控制施加针对性防护。](https://images.ctfassets.net/kftzwdyauwt9/bScTLq9smNJq5XAlaHIQW/fab0e70b1aab8ca8dffb70a747056fd7/guardian-agent-desktop-light.png?w=3840&q=90&fm=webp)

守护智能体如何用 eBPF 观察并保护运行中的系统。

OpenAI 和 Cisco 围绕四项核心能力设计 Shirudo：

- **实时防护：**eBPF 护盾无需重启系统即可阻断存在漏洞的代码路径。安全团队可以在强制执行前，监测拟议护盾会对应用造成什么影响。
- **机器速度的防御：**OpenAI 和 Cisco 在设计 Shirudo 时为智能体提供可编程控制，用于调查漏洞、开发有针对性的护盾，并对照漏洞利用和真实工作负载验证其有效性。部署什么由安全团队掌控。
- **可信部署：**护盾在加载前经过密码学签名和验证。Linux 的 eBPF 验证器按其安全规则检查 eBPF 程序，内核安全控制则限制未授权的更改。
- **硬件背书的验证：**Shirudo 使用可信平台模块（TPM）来支持对防护加载或移除的可验证记录。运维者可以利用这一证据检查系统是否满足其安全要求。

Linux Plumbers Conference 的 [Shirudo 技术详解](https://lpc.events/event/20/contributions/2437/)展示了如何[在目标主机上应用护盾并加以验证](https://www.youtube.com/watch?v=4v2xA_NJHt0)。Java4Shell 漏洞是另一个例子，说明有针对性的护盾如何在准备永久补丁期间保护运行中的应用。团队使用 OpenAI 的 Codex 生成了一个护盾，为 Java 的 Base64 解码器添加输入检查，并将其直接挂载到运行中的 Elasticsearch 进程上。当攻击者试图利用该漏洞时，护盾拒绝了恶意输入，在 Elasticsearch 持续运行的同时阻断了攻击。你可以[在此](https://isovalent.com/blog/post/cisco-openai-shirudo/)阅读更多。

## 重新思考基础设施

Shirudo 是迈向既能适应新兴威胁、又保持可靠的基础设施的第一步。我们希望强化大规模部署这些防护所需的操作系统基础，包括加固内核与核心服务、限制工作负载权限，以及让更新与恢复更安全。

我们的长期目标是让防御者和 AI 智能体快速定位受影响的系统、验证防护，并部署能在不干扰工作负载的情况下阻断漏洞利用的 eBPF 护盾。应用应只以所需的最小权限运行，由自动生成和维护的策略加以治理。

我们将把前沿 AI 与安全和基础设施研究结合起来，发现漏洞并用真实攻击检验防御。我们的目标是让运维者更容易检测和遏制入侵、阻止攻击者跨系统横移，并把服务恢复到经过验证的已知良好状态。即使个别系统失陷，硬件背书的证明和独立的网络控制也能提供额外保障。

## 开放构建

OpenAI 和 Cisco 将 [Shirudo](https://github.com/shirudo-dev/shirudo) 开源，让开发者、安全研究员和基础设施运维者可以检视代码、测试防护并参与开发。Shirudo 采用 BSD 2-Clause 许可证，其 BPF 程序在 BSD 和 GPL 双许可下发布。

我们的目标是让经过测试的护盾随漏洞披露一同提供，让运维者在准备永久补丁的同时，有办法评估和部署临时防护。

- **试用 Shirudo：**按照 [VM 快速上手](https://docs.shirudo.dev/start/quickstart.html)签名、加载并验证一个测试防护。
- **动手实践：**通过 [Isovalent 自主引导实验](https://labs.isovalent.com/#/lab/shirudo-getting-started)探索 Shirudo。
- **加入技术深入探讨：**报名参加 [12 月 15 日网络研讨会](https://isovalent.site/4t8Pjxc)。

我们正在与构建、运行和保护 Linux 系统的人们一起开放构建 Shirudo。欢迎对运行时、新护盾以及 Linux 和 eBPF 改进的贡献。如果你想参与，请看看 [GitHub 上的代码](https://github.com/shirudo-dev/shirudo)、阅读[文档](https://docs.shirudo.dev/index.html)，并[告诉我们你的发现](https://docs.shirudo.dev/contribute/support.html)。
