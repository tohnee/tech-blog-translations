---
title: "以安全的服务器端记忆推进 Private AI Compute"
title_en: "Advancing Private AI Compute with secure, server-side memory"
source: https://deepmind.google/blog/advancing-private-ai-compute-with-secure-server-side-memory/
site: deepmind
date: 2026-09-23
authors: Google Private AI Compute Team
crawled: 2026-12-22
translated: 2026-12-22
---

# 以安全的服务器端记忆推进 Private AI Compute

> 原文：[Advancing Private AI Compute with secure, server-side memory](https://deepmind.google/blog/advancing-private-ai-compute-with-secure-server-side-memory/) · Google DeepMind

这是对我们 Private AI Compute 架构的一次技术更新，它将以设备端级别的隐私标准，实现持久、跨设备的 AI 记忆。

AI 正变得更强大、更善解人意——记住重要的事、理解你周围的世界、按你的指示行事。隐私与信任是实现这一切的核心，它们确保随着 AI 系统不断演进、在你的各台设备上提供更持续的协助，你的数据始终保持私密并受到保护。

今天，我们将分享如何把私密的服务器端记忆带入 [Private AI Compute](https://blog.google/innovation-and-ai/products/google-private-ai-compute/) 平台。这一突破解决了现代 AI 一个长期存在的两难问题：如何让助手在各设备间保持长期连续性，同时坚守通常只有设备端处理才能达到的严格隐私标准。

## 把设备端隐私带到云端级记忆

凭借这项新的技术能力，一个新的持久记忆层将能够像云端的安全数字保险库一样运作。在这一模型下，协助你所需的信息被封存在专用的加密存储中，而解锁所需的加密密钥则只保存在你的个人设备上——确保其他任何人都无法访问你的数据，包括 Google 在内。

下图展示了 Private AI Compute 的这次更新将如何运作。当 AI 模型需要访问信息来协助你时，一条经认证的端到端加密通道会把你的设备连接到云端一个受保护的隔离环境。这个空间——即「安全飞地（secure enclave）」——会在隔离内存中临时解密你的数据以处理请求，保存任何新上下文，并立即重新加密，使你的信息保持私密，仿佛从未离开过你的设备。

![架构图：展示从用户客户端出发，经由负责推理和服务器端记忆的安全飞地，到记忆存储的安全数据流，包含加密通信通道与密钥管理（KEK、DEK 和 Wrapped DEK）。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/2PZyth5TZFwDmlfY/Diagram_-_Light_-_Sealed_memory.svg)![架构图：展示从用户客户端出发，经由两个安全飞地（推理管线和服务器端记忆）到记忆存储的安全数据流，下方附有加密通信通道与密钥管理（KEK 与 DEK）的细节。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/2PZyth5TZFwDmlfY/Diagram_-_Dark_-_Sealed_memory.svg)

通过将硬件强制隔离的安全飞地、加密通道以及由设备派生加密密钥保护的单用户数据库相结合，这一架构确保你的数据完全私密并处于你的掌控之下。

这一演进是满足 AI 时代计算需求所必需的。本地设备端处理历来是隐私保护的黄金标准，但前沿 AI 模型所需的算力往往远超任何单台设备所能提供。要把高级 AI 带给个人助手，就要解决如何利用云端算力，同时确保个人数据能得到如同从未离开设备一般的保护。

为此，我们此前推出了 [Private AI Compute](https://blog.google/innovation-and-ai/products/google-private-ai-compute/) 平台，让用户能够在硬件隔离的云端飞地中处理复杂任务。但直到现在，这项技术——连同整个行业的类似方案——都是严格「无状态」的，即任务一结束就清除全部上下文。诸如让 AI 保存一份个人事实与偏好清单之类的权宜之计，不足以支撑人们对个人 AI 所期待的丰富、连续的体验。要实现那种程度的协助，就要设计出一种方法，让云端规模的 AI 能够跨时间、跨设备地安全保留上下文。

## 构建信任，展望未来

想象一下：在笔记本电脑上打开你之前通过智能眼镜查看过的组装说明，或者在手机与网页之间继续复杂的对话。Private AI Compute 的设计目标就是让这种无缝协助成为可能——把它需要记住的内容安全地锁起来。但用户对该系统隐私的*信任*同样重要。

构建这种信任，要从透明开始。因此，在更新版技术白皮书之外，我们还将发布服务器软件的防篡改公开记录。运行 Private AI Compute 的设备在发送任何个人数据之前，都能验证我们的软件是真实且未被篡改的。此外，我们还提供了技术方法的最新进展，包括一家顶尖网络安全公司进行的独立审计结果。通过分享这些资源，我们邀请更广泛的隐私社区来验证 Private AI Compute 的保护措施。

为 Private AI Compute 增加私密、持久的记忆，展示了深度个性化的协助如何做到「隐私内建于设计」。我们邀请社区审阅更新后的 [Private AI Compute 技术简报](https://services.google.com/fh/files/misc/private_ai_compute_technical_brief.pdf)以及我们的系统架构、安全性证明和验证协议。

## 致谢

这项研究由 Google DeepMind 与 Platforms & Devices、Core 和 Cloud 团队共同开发。我们还要感谢 Four Flynn、Jay Yagnik 和 David Kleidermacher 对这项工作的高层支持。
