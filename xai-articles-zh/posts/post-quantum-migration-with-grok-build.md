---
title: "用 Grok Build 迁移到后量子密码学"
title_en: "Migrate to Post-Quantum Cryptography with Grok Build"
date: 2026-12-04
source: https://grok.com/news/post-quantum-migration-with-grok-build
crawled: 2026-12-22
translated: 2026-12-22
---

# 用 Grok Build 迁移到后量子密码学

> 原文：[Migrate to Post-Quantum Cryptography with Grok Build](https://grok.com/news/post-quantum-migration-with-grok-build) · xAI

**全新「后量子升级 Project」模板、更新后的安全智能体以及前线部署工程师，帮助团队更快地迁移到后量子密码学。**

12 月 2 日，[美国国家安全局（NSA）敦促各组织](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/)立即加快向后量子密码学（PQC）的过渡。

大多数工程团队一直把 PQC 迁移当作一项需要多年才能完成的工作。以下是 Grok Build 如何帮助团队更快完成过渡：

1. **后量子升级 Project：** 一个[全新的 Grok Build Project 模板](https://cursor.com/projects/templates/pqc)，它协调多个智能体来审计你的代码库、制定按优先级排序的迁移计划，并发起供团队协作与评审的升级 PR。现有的付费 Teams 和 Enterprise 组织如果使用这个新 Grok Build Project 模板启动项目，每个组织将**获得一次性 1,000 美元的额度赠送**，用于抵扣后量子升级 Project 内的 Grok 模型用量。
2. **更新后的安全智能体：** Security Review 现在能够捕获削弱后量子防护的 PR，而 Vulnerability Remediation 会扫描整个代码仓库，并为现有缺口提出补丁。
3. **前线部署工程（FDE）快速通道：** 我们的前线部署工程师可以帮助团队连接云环境、运行初步审计，并在 Grok Build 中启动迁移。

## 后量子升级 Project

打开[后量子升级 Project 模板](https://cursor.com/projects/templates/pqc)并选择你的云环境。一个协调智能体会与你的团队配合，逐项落实该公告中的六项行动：

1. **盘点密码学的使用位置**，涵盖 TLS、IPsec、SSH、证书、代码签名和身份凭据，以及各自依赖的算法。公告中点名的弱算法（包括 P-384 和 P-521 之外的椭圆曲线、EdDSA、已弃用的 Diffie-Hellman 组，以及低于 3072 位的 RSA 密钥）会被自动标记。
2. **将 TLS 升级到 1.3**，在可用的情况下采用后量子或混合密钥交换，并移除较弱的回退方案。
3. **建立后量子证书颁发机构和信任根**，或者确定运营它们的提供商。
4. **重新签发证书，并用获批的算法重新签名**软件、固件和更新包。
5. **更新依赖和产品**以启用 PQC，然后移除非 PQC 的默认设置。正如公告所言：「不要保留非 PQC 的默认设置。」
6. **对尚无法升级的部分进行分级处理**，为每个受阻的系统记录缓解计划。

该项目会产出一份可执行的迁移计划，智能体可以直接实施的变更会以拉取请求的形式呈现，供你的团队评审。

### 面向 Teams 和 Enterprise 的额度

符合条件的付费 Teams 和 Enterprise 计划，在使用[后量子升级 Project 模板](https://cursor.com/projects/templates/pqc)启动项目时，每个组织将获得一次性 1,000 美元的 Grok 额度赠送，用于覆盖初步审计和第一轮修复。该额度将在 PQC Project 启动后立即计入你的账户，并在 30 天内适用于该项目内的 Grok 模型用量。1,000 美元用完之后，额外的 token 用量将向你收费。

## 安全智能体的更新

如果后来的某个拉取请求悄悄重新引入了降级，那么只迁移一次是不够的。Grok Build 的 Security Review 智能体现在会标记削弱后量子防护的 PR，包括 TLS、SSH 或 IPsec 的降级、移除混合密钥交换，以及在已有后量子选项的敏感路径上新增仅使用经典算法的加密。

Security Review 评估的是 PR 的差异，与此同时，我们已把同样的检查引入 Vulnerability Remediation 智能体，用于全仓库扫描。Vulnerability Remediation 会找出代码库中现有的弱密码学用法，并提出有针对性的补丁，确保遗留路径不会被遗漏。

## 前线部署工程支持

对于环境复杂或受监管的组织，我们的前线部署工程师可以帮助你连接云环境、运行初步的跨仓库审计，并在 Grok Build 中搭建后量子升级 Project 工作流。

请联系你的客户团队；如果你是 Grok Build 的新用户或没有专属代表，请[联系我们的销售团队](https://grok.com/contact-sales)开始使用。

## 今天就开始你的迁移

全行业范围的密码学迁移（例如从 SHA-1 到 SHA-256，从 TLS 1.0 到 1.3）历来都需要数年时间。审计每一个服务、升级每一个依赖，并把回归挡在生产环境之外，需要数年的人工工程工作。

后量子密码学的时间表更为紧迫，今天被记录下来的加密流量，将来可以被解密。这一次的不同之处在于，你的团队不必再手动梳理和修补每一个代码仓库。

打开[后量子升级 Project 模板](https://cursor.com/projects/templates/pqc)，今天就审计你的代码库并生成迁移计划。

**适用条款**

**优惠条款：** 本优惠面向截至 2026 年 12 月 2 日处于有效状态的付费 Teams 和 Enterprise 组织，且须在 2027 年 1 月 31 日之前使用[后量子升级 Project 模板](https://cursor.com/projects/templates/pqc)启动项目。每个客户组织可获得一次 1,000 美元额度。额度仅适用于后量子升级 Project 内的 Grok 模型用量，自赠送之日起 30 天后过期，不具现金价值，且不可转让。额度用完后，客户额外的 token 用量将被收费。受管辖该账户的条款约束。我们可能随时修改或终止本优惠。
