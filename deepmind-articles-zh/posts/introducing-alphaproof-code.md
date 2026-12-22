---
title: "发布 AlphaProof Code：深度验证复杂软件的突破"
title_en: "Introducing AlphaProof Code: a breakthrough in verifying complex software at depth"
source: https://deepmind.google/blog/introducing-alphaproof-code/
site: deepmind
date: 2026-11-10
authors: Pushmeet Kohli, Swarat Chaudhuri
crawled: 2026-12-22
translated: 2026-12-22
---

# 发布 AlphaProof Code：深度验证复杂软件的突破

> 原文：[Introducing AlphaProof Code: a breakthrough in verifying complex software at depth](https://deepmind.google/blog/introducing-alphaproof-code/) · Google DeepMind

Google DeepMind 的研究者如何构建了一个全新的智能体框架，对 Signal 加密协议的代码完成了形式化验证——这一直被视为一项重大安全挑战。

今天，我们要分享一项长期以来被视为重大挑战的软件安全里程碑：Google DeepMind 的研究者引导 AI 智能体，对 Signal 协议底层实际代码的关键安全性质完成了数学证明——Signal 协议正是保护 Signal 和 Google Messages 等应用中数十亿私人对话的技术。

这一突破性成果借助 **AlphaProof Code** 取得——**一个以前所未有的深度进行形式化验证的全新智能体框架，将人类专业知识与 AI 智能体相结合**。形式化验证（formal verification）——即用数学方法证明代码运行无误——是最高标准的安全保障；但它难度极高，且往往耗费大量人力。

我们的工作标志着 AI 首次被用于在这个深度上对广泛部署的加密协议进行形式化验证。这也是此类广泛部署协议的实现，首次通过任何方法（无论是否借助 AI）得到形式化验证。

## 我们如何验证 Signal

AlphaProof Code 是一个多 LLM 智能体框架，它像一支研究团队那样划分形式化验证的工作：人类专家与 AI 协作决定*证明什么*，而一组 AI 智能体负责去证明。

首先，我们的研究者与多个模型协作，把 Signal 的安全目标翻译成形式化的数学规约（specification），并由人类专家逐条审阅。随后，由 [Gemini Carbon](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-carbon/) 驱动的智能体执行证明，生成了超过六百万行 Lean——一种以数学方式证明代码正确性的计算机语言。

接下来，智能体对证明进行审计，并标记出需要人类再看一遍的部分——仅占代码库的百分之一，节省了大量时间。其余部分由 Lean 自动检查，我们的专家得以把审阅精力集中最需要人类判断的地方。

加密协议支撑着几乎所有数字通信，从网上银行到网页浏览，一个缺陷就可能一次性暴露数百万用户。这正是专家们数十年来对它们进行形式化分析的原因。

但大多数协议验证都止步于设计层面。我们的智能体走得更远：它们证明了编译后的代码确实满足关键安全性质——例如在设备被暂时攻破前后消息仍受保护——并一直落实到设备上实际运行的确切代码。由于现实世界的漏洞往往藏匿于设计与实现之间的缝隙，弥合这道缝隙会让证明的复杂度大增。

即便在如此复杂度下，我们的验证过程只用了四周——历史上这类任务往往需要专家团队数年时间——证明了 Signal 的核心加密代码确实交付了我们专家所规约的安全保护。

为了确认 AlphaProof Code 能分辨正确代码与有缺陷的代码，我们把两个真实存在、此前已修复的 bug 重新注入到 Signal 代码的一个隔离版本中。两种情况下，系统都产出了经机器检验的证明，证实有缺陷的版本是不安全的。

![一张工作流示意图，展示三步系统验证流程：1) 规约（Specification），起草并批准 Lean 规约；2) 代码（Code），编译后的机器代码在 Lean 处理器模型上运行；3) 证明（Proof），证明者团队生成证明并由守门人（gatekeeper）验证。](https://lh3.googleusercontent.com/kF75VKGl2JdnK6eQJxqPLwQNsMq0CumACxUSMF5WoUME3lAw2-PBaQWpsOxaD1bTaXYhJd46zDMrx9s3kPW_oL9rg2rKh_HoCzYxN8Xd5XRIPQ2Vsg=w1440-h810-n-nu)![一张示意图，展示使用 Lean 的三步形式化验证工作流（规约、代码、证明），其中规约与编译后的代码由不可信的证明者团队处理，并由可信的守门人验证，最终产出经过验证的定理与证明。](https://lh3.googleusercontent.com/MDMzvVe-rCqQEhYj9cz5RtbJpBztll4a_s7rILP4PLBsa1nX2LIajuGae8FL0vMj8IUS3U4zSVytl1wXenGanSp2Qmp5Igbp5-6NS25wN8hsKw5a6A=w1440-h810-n-nu)

*在 AlphaProof Code 中，AI 智能体帮助用户编写规约，然后自主证明实现满足规约。每个证明都由 Lean 检验，以核验智能体的工作。*

> 以往的形式化验证只能聚焦于代码的较小片段，而 Google DeepMind 的方法带来了显著的扩展。用 AI 智能体把线上代码翻译为有效的 Lean 定理是一项重大突破。随着 AI 驱动的安全威胁不断增长，对 Signal 协议实现进行严格验证，让我们对其代码的隐私承诺有了更大的信心。

Ehren Kret

Signal 首席技术官

以往的形式化验证工作必然只能局限于较小范围，而这种新方法带来了显著扩展。传统上，要验证生产代码严格符合其密码学设计需要大量人工，因此用 AI 智能体自动把线上代码翻译为有效的 Lean 定理，是一项了不起的突破。随着 AI 驱动的安全威胁不断增长，通过自动化定理证明对 Signal 核心协议进行严格验证，让我们更加确信代码兑现了它的隐私承诺。

## 安全的未来

完成这项长期挑战表明，AI 能够为企业、政府和关键基础设施带来精英级别的安全保障，帮助抵御智能体驱动的网络威胁。

对 Signal 核心密码学的验证，为保护其他关键系统奠定了基础——从医疗设备固件到电网软件。

扩展这些技术需要持续的研究。与 [CodeMender](https://deepmind.google/blog/introducing-codemender-an-ai-agent-for-code-security/) 等自动化防御智能体配合，形式化验证有助于对抗现代网络威胁的速度与规模，造出能以数学方式证明其防护有效的软件。

我们正在开源我们的[形式化验证工件](https://google-deepmind.github.io/code-verification)供社区使用。请阅读下面的技术论文。

[阅读技术论文](https://deepmind.google/documents/36/Formal_Verification_of_Signal_6_1.pdf)

## 致谢

本研究由 Swarat Chaudhuri、Andrew Ferraiuolo、Anton Kovsharov、Tej Chajed、Sam Schlesinger、Karn Seth、Jonathan Katz、Charles Sutton 和 Pushmeet Kohli 完成。

我们感谢 Eric Wieser 在代码开源方面的帮助，感谢 Owen Jones 的项目管理支持，感谢 Martín Abadi、Christopher Henson、Katerina Hristova、Henryk Michalewski、Jonathan Protzenko 和 George Tsoukalas 的有益讨论。我们感谢 Signal 的 Rolfe Schmidt、Michael Rosenberg 和 Ehren Kret 对我们方法论的反馈。同时感谢 Tulsee Doshi、Four Flynn、Kate Olszewska、Alicia Huang、Andy Liu、Benoit Schillings、Raluca Ada Popa、Melvin Johnson、Koray Kavukcuoglu、Demis Hassabis 和 Sundar Pichai 对本项目的支持。
