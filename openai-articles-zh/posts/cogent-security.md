---
title: "Cogent 与 OpenAI 为企业打造网络防御工厂"
title_en: "Cogent and OpenAI build cyber defense factories for enterprises"
date: 2026-11-10
source: https://openai.com/index/cogent-security/
crawled: 2026-11-21
translated: 2026-12-04
---

# Cogent 与 OpenAI 为企业打造网络防御工厂

> 原文：[Cogent and OpenAI build cyber defense factories for enterprises](https://openai.com/index/cogent-security/) · OpenAI 博客

Cogent 将 OpenAI 模型与企业上下文结合，用智能体自动修复漏洞。

![深色拉丝金属表面上的白色 Cogent 标志，带暖赭色反光。](https://images.ctfassets.net/kftzwdyauwt9/1b77wWqxMlNBg59VRDTuuQ/46601ae75270e4d037359127eb09a76c/cogent-security-cover-sienna.png?w=3840&q=90&fm=webp)

公司规模：初创企业　地区：北美　行业：科技　产品：API、Codex、Daybreak

**75%** 漏洞平均修复时间降低

**5x** 漏洞分诊量提升

Cogent Security 看到企业面临前所未有的安全风险，也发现最难的部分不是发现漏洞，而是修复漏洞。修复工作复杂且横跨多个团队，需要对公司的环境有上下文理解：攻击者会如何利用某个漏洞、哪些业务系统处于风险中、以及哪些改动可以安全实施。

Cogent 为企业构建「网络防御工厂」（Cyber Defense Factory），自主发现并消除这些风险。这些工厂旨在帮助防御方以机器速度行动，以应对漏洞发现与利用的加速。

公司的 AI 智能体把 GPT‑6.1 Sol 与 GPT‑5.6 同企业上下文与管控相结合，覆盖从调查到经验证的修复。智能体评估暴露面、执行被允许的改动，并确认风险已消除。Cogent 还利用 Cyber 与 Daybreak 开展内部研究，探索攻击路径与防御能力。

> "OpenAI 模型维持长程任务的能力，为企业防御解锁了新的自主水平：AI 智能体现在可以把工作从调查一路推进到经验证的修复。"

——Geng Sng，Cogent 联合创始人兼 CTO

![Cogent 网络防御工厂把企业云、代码、终端、身份与扫描器数据连接到智能体，由其调查、排序、修复并验证风险，由 OpenAI 模型、上下文与客户管控驱动。](https://images.ctfassets.net/kftzwdyauwt9/78WRVzMMXnkXRcl48nSNt/b37e2ab0da4eadbeca2e6a5ae384d248/cogent-security-diagram-light.png?w=3840&q=90&fm=webp)

## 给智能体上下文与行动许可

对每个客户，Cogent 的 Context Engine 维护一张企业知识图谱，涵盖资产、漏洞、身份、归属关系与依赖。专用后台智能体持续在各类安全工具与系统之间对账信息，让调查与修复智能体对环境有共同的理解。

GPT‑6 Astra 负责前期规划与复杂推理。这让 Cogent 联合创始人兼 CTO Geng Sng 所说的「企业记忆框架」成为可能。他说："我们不必每次有新任务时都重新学习世界长什么样。"复用上下文降低了延迟、推理成本和不一致的结果。

Cogent 的 Agent Policies 定义每个企业允许的改动与审批要求，其策略执行引擎 TRACE 在执行前检查工具调用是否符合策略。这些检查是确定性的，无需单独的模型推理。

Agent Gateway 独立检查授权，更高风险的工作可在隔离沙箱中运行。客户可以委派调查、要求改动需审批，或允许有边界的自主修复。

## 从漏洞披露到经验证的修复

当名为 PHP2Shell 的关键安全漏洞在 PHP（用于运行网站的编程语言）中被披露时，客户转向了 Cogent 已在其环境中部署的网络防御工厂。

GPT‑6.1 Sol 与 GPT‑6 Astra 为调查与修复规划提供深度推理。利用 Cogent 的上下文层，智能体识别受影响的系统、评估暴露面，并制定考虑了应用依赖与运维约束的计划。随后它们用客户定义的审批与执行工作流编排修复，并验证问题已解决。

Cogent 报告称，客户正用其网络防御工厂更快地解决漏洞并扩大调查能力。借助 Cogent，一家《财富》1000 强汽车客户把关键漏洞的平均修复时间降低了 75%，一家《财富》500 强 IT 服务客户实现了 5 倍漏洞分诊吞吐。

全球电子交易平台 MarketAxess 借助 Cogent 强化其基于风险的暴露管理方法。"Cogent 把漏洞数据、业务上下文、安全控制与攻击路径分析结合起来，帮助我们验证真实暴露面，并把修复优先放在最重要的地方。最突出的是 Cogent 团队对新兴威胁的响应速度，以及把我们的反馈迅速转化为实用能力，"MarketAxess 首席信息安全官 Vijay Bala 说。

## 为什么 Cogent 用 OpenAI 模型与 Codex 构建

Cogent 持续评估闭源与开源替代方案，并报告 OpenAI 模型在长程安全任务上推理更强、保真度更高、在技术代码库上幻觉更少、执行更可靠。这些模型可以串行或并行地链式调用工具，同时在修复工作流中保持上下文。

Cogent 为复杂调查优先考虑推理质量，为更直接的工作优先考虑成本。它用 GPT‑6.1 Sol 做通用执行，用 GPT‑5.6 处理对高级推理要求较低的常规漏洞管理任务。

> "相对于其他提供商，OpenAI 模型更具成本效率。这对我们是很大的加分，尤其是在运行这些庞大的智能体集群时。"

——Geng Sng，Cogent 联合创始人兼 CTO

使用 OpenAI 模型还减少了 Cogent 为修复与打补丁所需构建的配套软件。"我们过去必须在框架层面做的很多工作不再需要了，"Geng 说。他还分享说，OpenAI API"简化了请求路由与智能体编排，显著降低了内部工程开销，并加快了复杂安全工作流的上市时间"。

Cogent 的大多数工程师也选择用 Codex 开发。Geng 说，把 Codex 与 OpenAI 模型搭配，比在开源编码环境里使用同样的模型更高效。"Codex 自带的工具让我们不必自己构建，"Geng 说。

## 扩展自主网络防御

通过 Trusted Access for Cyber 与 Daybreak，Cogent 为其内部红队与攻击路径研究获得技术支持。Daybreak Red 是 Daybreak 内的一个访问层级，为团队提供专用的 OpenAI 模型，用于获授权的攻击性与漏洞研究。"好的防御需要好的进攻，"Geng 说。

> "通过 Trusted Access for Cyber 与 Daybreak，我们可以探索漏洞如何跨身份、资源和网络控制被串联利用。我们用这些研究来理解我们的智能体能做什么，以及接下来该构建哪些防御能力。"

——Geng Sng，Cogent 联合创始人兼 CTO

Cogent 计划扩展能力，成为企业构建自有网络防御工厂的关键伙伴。其路线图包括日益自主的修复，扩大智能体可执行修复的范围与复杂度——从简单的配置变更到横跨不同企业系统的多步工作流。

公司还在开发自主发现与验证。其目标是形成闭环系统：发现并消除风险，同时从每个漏洞中持续学习，以改进未来的调查与修复。

## OpenAI <3 初创企业

[加入社区](/leads/startup/)[开始构建（在新窗口打开）](/startups)
