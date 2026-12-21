---
title: "SGLang Summit 2026 回顾：共建开放 AI 基础设施"
title_en: "SGLang Summit 2026 Recap: Building Open AI Infrastructure Together"
author: "The SGLang Team"
date: "November 17, 2026"
source: https://lmsys.org/blog/2026-11-17-sglang-summit-recap/
translated: 2026-12-21
previewImg: /images/blog/sglang-summit-2026/summit-opening-hall.webp
type: blog
---

# SGLang Summit 2026 回顾：共建开放 AI 基础设施

> 原文：[SGLang Summit 2026 Recap: Building Open AI Infrastructure Together](https://lmsys.org/blog/2026-11-17-sglang-summit-recap/) · LMSYS Blog · The SGLang Team

SGLang 团队 2026 年 11 月 17 日

本页目录

- [重要发布](#重要发布)
- [九家创始成员加入 SGLang Consortium](#九家创始成员加入-sglang-consortium)
- [SGLang v1.0 树立生产推理的下一个里程碑](#sglang-v10-树立生产推理的下一个里程碑)
- [Miles v0.2 将强化学习扩展到更多硬件与负载](#miles-v02-将强化学习扩展到更多硬件与负载)
- [SGLang 驱动 NVIDIA NIM Certified 微服务](#sglang-驱动-nvidia-nim-certified-微服务)
- [与 Intel 的合作及 AWS Trainium 预览版扩展了硬件支持](#与-intel-的合作及-aws-trainium-预览版扩展了硬件支持)
- [呼吁安全合作伙伴](#呼吁安全合作伙伴)
- [演讲中的主题](#演讲中的主题)
- [硬件伙伴推动 SGLang 走向更多平台](#硬件伙伴推动-sglang-走向更多平台)
- [生产环境经验成为焦点](#生产环境经验成为焦点)
- [AI 领袖探讨未来方向](#ai-领袖探讨未来方向)
- [分组会议：打造智能体时代的引擎](#分组会议打造智能体时代的引擎)
- [动手工作坊让 SGLang 与 Miles 落地实践](#动手工作坊让-sglang-与-miles-落地实践)
- [与 SGLang 社区的点滴](#与-sglang-社区的点滴)
- [博览会展位](#博览会展位)
- [GPU 博览区](#gpu-博览区)
- [展位之外](#展位之外)
- [致谢](#致谢)

11 月 12–13 日，2,000 多名开发者、研究者与行业领袖齐聚旧金山 Fort Mason，参加首届 SGLang Summit。这场活动把构建 SGLang 与 Miles 的人、在生产环境中运行它们的团队，以及帮助它们登陆新平台的硬件伙伴汇聚到一起。在主舞台、技术分会场、动手工作坊与博览区，社区分享了当下行之有效的做法以及接下来需要做的事。

[![与会者坐满 Fort Mason 的两层，上方是 SGLang Summit 2026 的标志。](/images/blog/sglang-summit-2026/summit-opening-hall.webp)](/images/blog/sglang-summit-2026/summit-opening-hall.webp)

Fort Mason 的 SGLang 社区。

本次峰会标志着若干里程碑：由九家创始成员组成的 SGLang Consortium 正式成立、SGLang v1.0 正式发布，以及 Miles v0.2 正式推出。与这些公告同样宝贵的，是围绕它们展开的工程经验与对话，从前沿模型的推理服务、强化学习的扩展，到为能力日益增强的智能体构建基础设施。以下是这两天共同构建、共同学习的精彩内容。

**回顾内容**
[重要发布](#重要发布)
[演讲](#演讲中的主题)
[分组会议](#分组会议打造智能体时代的引擎)
[工作坊](#动手工作坊让-sglang-与-miles-落地实践)
[社区](#与-sglang-社区的点滴)

## 重要发布

### 九家创始成员加入 SGLang Consortium

NVIDIA、AMD、Intel、Google、Meta、Thinking Machines Lab、Cloudflare、Modal 与 RadixArk 作为创始成员加入 SGLang Consortium，该消息在开场演讲中宣布。

[![SGLang Consortium 的宣传图，带有创始成员组织的标志。](/images/blog/sglang-summit-2026/sglang-consortium.webp)](/images/blog/sglang-summit-2026/sglang-consortium.webp)

SGLang Consortium 汇集了九家创始成员。

该联盟为成员创建了一个常设论坛，与 SGLang 的维护者共同商定工程优先级，贡献生产部署经验、测试资源并开展联合开发。其重点包括前沿模型支持、推理（reasoning）与多模态负载、分布式推理以及硬件优化。

[联盟成立公告](https://www.lmsys.org/blog/2026-11-12-sglang-consortium) 发布的同时，还播放了 AMD 董事长兼 CEO Lisa Su 博士的录播视频致辞。

Lisa Su 博士表示：“在 AMD，我们是开放的坚定信奉者。我们很高兴通过 SGLang Consortium 扩展与 SGLang 社区的合作。我们期待更直接地为框架做出贡献，并帮助开发者充分发挥其 AMD 平台的能力。”

[![SGLang Summit 主舞台上方正在播放视频致辞。](/images/blog/sglang-summit-2026/keynote-video-message.webp)](/images/blog/sglang-summit-2026/keynote-video-message.webp)

Lisa Su 博士的视频致辞在 Vamsi Boppana 与 Lianmin Zheng 的炉边谈话之后播放。

成员将指派技术代表，并参与定期的路线图讨论。SGLang 的维护者继续负责技术决策与代码验收，项目也依然向更广泛的社区开放。

### SGLang v1.0 树立生产推理的下一个里程碑

SGLang v1.0 的发布把效率与生产可扩展性置于项目下一个版本的中心。相关工作聚焦于夯实现有功能、清晰地暴露配置问题，并为 SGLang 的下一步确立兼容性预期。

开场演讲将这项工作与新一代模型和智能体的需求联系在一起。混合模型架构要求将不同类型的状态放在一起管理，而长时间运行的智能体会积累可能超出 GPU 内存的历史记录。统一内存管理与分层缓存支持跨不同类型状态与存储的复用，有助于应对这些约束。

SGLang v1.0 也标志着项目向 AI 驱动开发的转变，目前项目合并的 PR 大多由智能体完成。接下来，SGLang 团队将致力于让 AI 工具编写代码、评审 PR、构建测试、管理兼容性，甚至提出路线图。社区正在朝着一个能够持续自我改进的生态迈进。

[![一张主题演讲幻灯片宣布 SGLang V1.0 并列出推理服务特性。](/images/blog/sglang-summit-2026/sglang-v1-release.webp)](/images/blog/sglang-summit-2026/sglang-v1-release.webp)

Ying Sheng 宣布 SGLang v1.0。

发布进度与迁移指南记录在 [SGLang 1.0 发布跟踪](https://github.com/sgl-project/sglang/issues/50045) 中。

### Miles v0.2 将强化学习扩展到更多硬件与负载

Miles v0.2 将基于 SGLang 的生产级 RL 后训练带到更多硬件与更多负载上。它可以在 NVIDIA GPU、AMD GPU 与 Google TPU 上运行，AWS Trainium 支持即将推出，并可使用 Megatron-LM、FSDP 或 TorchTitan 进行训练。

在文本之外，Miles 现在还能处理图像、视频与音频的 RL，Miles-Diffusion 进一步将其扩展到扩散模型。借助 Multi-LoRA，为一个基座模型同时定制多种任务变得切实可行。

代码与实现细节见 [Miles v0.2 发布说明](https://github.com/radixark/miles/releases/tag/v0.2.0)。

[![一位演讲者在主舞台上展示宣布 Miles V0.2 的幻灯片。](/images/blog/sglang-summit-2026/miles-v02-release.webp)](/images/blog/sglang-summit-2026/miles-v02-release.webp)

Banghua Zhu 介绍 Miles v0.2。

### SGLang 驱动 NVIDIA NIM Certified 微服务

NVIDIA 与 SGLang 团队宣布，SGLang 现已驱动 NVIDIA NIM Certified 微服务。NIM 将推理引擎与经过验证的容器、面向受支持模型与 NVIDIA GPU 的优化配置以及持续的安全维护打包在一起，为企业团队提供了一个经过测试的部署起点。可通过有效的 NVIDIA AI Enterprise 订阅获得可选的企业级支持。

请阅读 [NVIDIA NIM 公告](https://www.lmsys.org/blog/2026-11-13-sglang-nvidia-nim)。

### 与 Intel 的合作及 AWS Trainium 预览版扩展了硬件支持

Intel 与 RadixArk [宣布合作](https://www.intel.com/content/www/us/en/newsroom/news/artificial-intelligence/radixark-open-ai-inference.html)，为包括 CPU、GPU 与加速器在内的 Intel 平台优化 SGLang。这项工作强调将优化直接贡献给开源框架，让开发者通过 SGLang 获得更多部署选择。

此次合作将针对特定硬件的工程工作引入共享的软件栈，目标是在 Intel 基础设施上实现更高效、更具成本效益的生产推理。

另外，SGLang-Neuron v0.1.0 已开源并提供公开预览。这一 PyTorch 原生插件由 RadixArk 的 SGLang 团队与 Amazon Annapurna Labs 联合开发，将 SGLang 的推理服务栈带到 AWS Trainium 上，支持相应的语言模型与扩散模型。

预览版包含异步运行时、优化过的算子以及缓存能力。开发者可以通过适用于 SGLang-Neuron 的 AWS Deep Learning Container 以及[公开发布公告](https://www.lmsys.org/blog/2026-11-12-sglang-neuron-v0.1.0)上手。

[![蓝色公告幻灯片上的 RadixArk 与 Intel 标志。](/images/blog/sglang-summit-2026/radixark-intel-announcement.webp)](/images/blog/sglang-summit-2026/radixark-intel-announcement.webp)

Intel 与 RadixArk 宣布在开放 AI 推理方面的合作。

[![SGLang 与 AWS 宣布面向 AWS Trainium 的 SGLang-Neuron v0.1.0 的宣传图。](/images/blog/sglang-summit-2026/sglang-neuron-release.webp)](/images/blog/sglang-summit-2026/sglang-neuron-release.webp)

SGLang-Neuron v0.1.0 将 SGLang 的推理服务栈带到 AWS Trainium。

### 呼吁安全合作伙伴

随着 AI 加速软件开发，安全审查也需要跟上步伐。主题演讲重点介绍了 Cloudflare 与 NEAR AI 报告的漏洞、由此促成的修复，以及正在进行的加强请求间隔离与保护管理访问的工作。

[![Ying Sheng 展示一张呼吁安全合作伙伴的主题演讲幻灯片。](/images/blog/sglang-summit-2026/security-partners-keynote.webp)](/images/blog/sglang-summit-2026/security-partners-keynote.webp)

Ying Sheng 呼吁安全合作伙伴。

## 演讲中的主题

### 硬件伙伴推动 SGLang 走向更多平台

硬件伙伴分享了它们如何让 SGLang 适配不同架构与智能体负载。

NVIDIA AI 与 HPC 框架及库副总裁 Ujval Kapasi 重点介绍了在 Vera Rubin 上的工作、面向缓存感知路由与分布式推理服务的 Dynamo 集成，以及通过 Dynamo Snapshot 与 Model Express 实现的更快副本启动。他还讨论了用于智能体沙箱与 RL 负载的 Vera CPU。

[![一位演讲者在舞台上讨论 NVIDIA Dynamo Snapshot。](/images/blog/sglang-summit-2026/nvidia-dynamo-talk.webp)](/images/blog/sglang-summit-2026/nvidia-dynamo-talk.webp)

NVIDIA 的 Ujval Kapasi 谈 Vera Rubin 与推理基础设施。

[![SGLang 的图表，标题为 Kimi K3.1 Pro on Vera Rubin，包含性能数据与对比曲线。](/images/blog/sglang-summit-2026/kimi-vera-rubin-performance.webp)](/images/blog/sglang-summit-2026/kimi-vera-rubin-performance.webp)

在 Vera Rubin 上借助 NVIDIA Dynamo 与 SGLang 运行 Kimi K3.1 Pro：在交互性相当的条件下，相比 GB300 NVL72，在 AgentX 上每 GPU 总 token 吞吐量（含缓存的输入 token）最高达 6×。

NVIDIA AI 系统软件与编译器副总裁 Luis Ceze 探讨了智能体如何加速算子优化：由编译器反馈与独立正确性检查引导开发，并通过 FlashInfer 将改进后的算子带入 SGLang。

[![一位演讲者在一张关于 GPU 编程与抽象的幻灯片前做手势。](/images/blog/sglang-summit-2026/gpu-programming-presentation.webp)](/images/blog/sglang-summit-2026/gpu-programming-presentation.webp)

NVIDIA 的 Luis Ceze 谈智能体、编译器与算子优化。

AWS Annapurna Labs 技术与软件副总裁 Colin Brace 介绍了 Trainium 上的原生 SGLang，该项工作与 RadixArk 合作完成，使用 PyTorch 和优化过的 Neuron 算子，包括对 Kimi K3.1 Pro 的 Day-0 支持。Cerebras 推理工程副总裁 Nancy Zheng 展示了 GPU 预填充与晶圆级解码相搭配如何应对推理中不同的计算与内存需求，把高效的输入处理与快速的 token 生成结合起来。

[![一位演讲者在一张展示基础设施架构图与 EFA 的幻灯片前发言。](/images/blog/sglang-summit-2026/aws-infrastructure-presentation.webp)](/images/blog/sglang-summit-2026/aws-infrastructure-presentation.webp)

AWS 的 Colin Brace 谈 Trainium 上的原生 SGLang。

[![一位主题演讲者在舞台上手持一个带框物品做手势。](/images/blog/sglang-summit-2026/keynote-speaker.webp)](/images/blog/sglang-summit-2026/keynote-speaker.webp)

Cerebras 的 Nancy Zheng 谈 GPU 预填充与晶圆级解码。

AMD AI 高级副总裁 Vamsi Boppana 重点介绍了 Muse Spark Open 的优化以及在 AMD GPU 上对 Kimi K3.1 Pro 的 Day-0 支持，还有在 MI455 与 Miles 方面的合作。与 Google 核心 ML/AI 工程副总裁 Bill Jia 的炉边谈话探讨了 TorchTPU 与 SGLang 及 Miles 的合作、面向特定负载的 TPU 设计以及 AI 生成的算子。

[![两位演讲者坐在主舞台的扶手椅上讨论话题。](/images/blog/sglang-summit-2026/main-stage-fireside-chat.webp)](/images/blog/sglang-summit-2026/main-stage-fireside-chat.webp)

AMD 的 Vamsi Boppana 与 Lianmin Zheng 对谈。

[![一位演讲者坐在主舞台的扶手椅上做手势。](/images/blog/sglang-summit-2026/fireside-speaker-on-stage.webp)](/images/blog/sglang-summit-2026/fireside-speaker-on-stage.webp)

Google 的 Bill Jia 谈 TPU 与开放 AI 基础设施。

这些演讲共同表明，开放软件与联合工程让开发者在训练与部署模型的方式上拥有更多灵活性。

### 生产环境经验成为焦点

过去一年，SGLang 从少数早期采用者成长为覆盖 AI 生态系统中 332 家组织的项目。这一增长离不开持续的工程投入：帮助团队跑通新负载、一起调试生产环境问题、支持更多硬件，并在一次次部署中赢得信任。每一个给过 SGLang 机会、分享反馈或贡献修复的团队，都促成了这一进展。

[![开场主题演讲中，一位演讲者站在一张布满公司标志的幻灯片旁。](/images/blog/sglang-summit-2026/sglang-community-keynote.webp)](/images/blog/sglang-summit-2026/sglang-community-keynote.webp)

Lianmin Zheng 分享 SGLang 增长至 332 家组织的历程。

在 Meta，SGLang 为服务数十亿用户的产品提供生产推理。Meta 的 Lianmin Zheng 在主舞台上展示了 SGLang 运行时如何支撑 Muse App、Muse Code、Model API、Meta 系列应用以及图像与视频负载，其基础设施覆盖 NVIDIA GPU、AMD GPU、Google TPU 与 Meta MTIA。

Meta 还报告称，从先前的推理方案迁移后节省了超过 2× 的 GPU，并已在多种硬件平台上经大规模验证。该团队强调了选择 SGLang 的三个原因：反馈迅速、共享工程的强大社区；围绕调度、缓存与算子构建的高效引擎核心；以及可面向生产集成进行扩展的灵活性。

这些结果共同展示了 SGLang 在大规模生产需求下能够交付什么：在多样化的应用与硬件上可度量的基础设施节省。

[![一张主舞台幻灯片介绍使用 SGLang 为 Muse 与 Meta 系列应用提供推理服务。](/images/blog/sglang-summit-2026/meta-serving-presentation.webp)](/images/blog/sglang-summit-2026/meta-serving-presentation.webp)

SGLang 支撑 Meta 各类产品与硬件平台上的推理。

[![一位演讲者站在一张标题为 Why Meta chooses SGLang 的幻灯片旁。](/images/blog/sglang-summit-2026/meta-sglang-talk.webp)](/images/blog/sglang-summit-2026/meta-sglang-talk.webp)

Meta 的生产环境经验：社区、引擎效率与灵活性。

在这两天里，来自 Modal、Cloudflare、Crusoe、Fireworks、Baseten、DigitalOcean、LinkedIn 等公司的团队分享了各自生产环境中的视角。他们的演讲让实际的工程问题变得清晰：如何服务高要求的负载、如何将推理集成到完整应用中，以及如何在真实运行条件下保持性能。

关于生产环境的讨论从推理延伸到训练与后训练，将 SGLang 的推理服务能力与围绕 Miles 开发的强化学习工作流联系起来。关于 Meta 使用 TorchTitan 与 Miles 的工作的演讲，探讨了这些工作流背后的训练基础设施。

与此同时，humans& CEO Eric Zelikman 讨论了构建能够与人长期协作的 AI 所需的训练与基础设施。来自 humans&、Applied Compute 与 Mercor 的演讲者探讨了后训练方面的进展，从扩展强化学习基础设施到训练面向现实工作的智能体。

[![六位座谈嘉宾坐在舞台上，身后是标题为 AI Compute Panel 的幻灯片。](/images/blog/sglang-summit-2026/ai-compute-panel.webp)](/images/blog/sglang-summit-2026/ai-compute-panel.webp)

AI Compute Panel 汇集了来自生产部署的各方视角。

[![Eric Zelikman 在 SGLang Summit 的主舞台上演讲。](/images/blog/sglang-summit-2026/eric-zelikman-talk.webp)](/images/blog/sglang-summit-2026/eric-zelikman-talk.webp)

humans& CEO Eric Zelikman 谈训练与人协作的 AI。

这些例子有助于塑造 SGLang 与 Miles 的工程议程。生产环境经验为项目带回具体的要求：改进必须经得起完整应用、多样硬件、不断变化的负载以及完整训练运行的检验。感谢每一个既分享成果、也分享其背后工程经验的团队。

### AI 领袖探讨未来方向

主舞台环节安排了与 Intel CEO Lip-Bu Tan、OpenAI 的 Lilian Weng、Thinking Machines Lab CTO Soumith Chintala 以及 Periodic Labs 联合创始人兼联合 CEO Liam Fedus 的炉边谈话，还有 Perplexity 联合创始人兼 CEO Aravind Srinivas 的演讲“Building the Next Computer”。

Intel CEO Lip-Bu Tan 谈到了需要新的芯片架构来降低 AI 的功耗需求。他将大型计算系统所需的能量与人脑作了比较，并指出人脑的功耗约为 20 瓦。他希望在接下来的 10 到 15 年里帮助开发 CPU 与 GPU 之外的架构，并提出神经形态计算是以低得多的功耗提供更高性能的一种可能方向。

Lilian Weng 描述了编码智能体如何改变研究人员的工作方式。曾经因时间或资源有限而不得不等待的想法，现在可以更快地得到验证。她将研究员的角色比作团队负责人：在智能体负责实现的同时加以指导，从而有更多时间探索更高层次的问题。

[![两位演讲者坐在 SGLang Summit 2026 的舞台背景板下。](/images/blog/sglang-summit-2026/fireside-chat-summit-stage.webp)](/images/blog/sglang-summit-2026/fireside-chat-summit-stage.webp)

Intel 的 Lip-Bu Tan 探讨 AI 硬件的未来。

[![两位演讲者坐在一张标题为 Fireside Chat with Lilian Weng 的舞台幻灯片下。](/images/blog/sglang-summit-2026/lilian-weng-fireside-chat.webp)](/images/blog/sglang-summit-2026/lilian-weng-fireside-chat.webp)

Lilian Weng 探讨编码智能体如何改变研究。

Thinking Machines Lab CTO Soumith Chintala 讨论了前沿模型能力可能如何演进，包括超越人类能力的可能性。他反思了预测那个未来会是什么样子的难度，以及以往的技术革命是否能提供有益的参照。

Periodic Labs 联合创始人兼联合 CEO Liam Fedus 讨论了开源基础设施如何帮助加速科学发现。他的炉边谈话探讨了新兴 AI 实验室将模型能力的进步转化为科学进展的机遇，以及能够支撑这项工作的共享工具与基础设施。

Aravind Srinivas 描绘了一种愿景：智能体在本地与云环境中持续开展工作。他的演讲将这一愿景与具体要求联系起来：以搜索为根基开展工作、保留可恢复的状态，以及对执行施加边界。演讲还介绍了本地智能体在保持控制权的同时有选择地向云端寻求帮助。

[![两位演讲者坐在扶手椅上进行主舞台对话。](/images/blog/sglang-summit-2026/main-stage-conversation.webp)](/images/blog/sglang-summit-2026/main-stage-conversation.webp)

Thinking Machines Lab 的 Soumith Chintala 谈前沿模型能力。

[![两位演讲者坐在扶手椅上于主舞台讨论话题。](/images/blog/sglang-summit-2026/fireside-conversation-main-stage.webp)](/images/blog/sglang-summit-2026/fireside-conversation-main-stage.webp)

Periodic Labs 的 Liam Fedus 谈 AI 与科学发现。

[![一位演讲者站在一张标题为 The next computer is search-grounded 的幻灯片旁。](/images/blog/sglang-summit-2026/search-grounded-computing-talk.webp)](/images/blog/sglang-summit-2026/search-grounded-computing-talk.webp)

Perplexity 的 Aravind Srinivas 发表演讲“Building the Next Computer”。

## 分组会议：打造智能体时代的引擎

AI 正在从回答问题转向把事情做成，而 SGLang 正在成为这一转变背后的引擎。在三个分组会场、90 多场技术演讲中，结果本身就足以说明问题。在速度方面，一个经过优化的 SGLang 部署以约每秒 1,800 token 的速度向单个用户提供某个领先开源模型的推理服务，比开箱即用的方案快 1.8×，且推理准确率保持不变。在可靠性方面，一个生产团队报告称 SGLang 运行了 500 天、历经八次重大升级，未观察到性能回退。对于每一步都必须重新读取不断增长的历史记录的智能体，SGLang 的 HiCache 复用已存储的上下文而非重新计算，[在多轮基准测试中将首 token 延迟中位数降低了 60%](https://www.lmsys.org/blog/2026-11-02-hicache-distributed-serving)。在强化学习方面，由 SGLang 驱动的 Miles 框架在使用 32 个训练节点与 32 个 rollout 节点的情况下，将万亿参数 Kimi-K2 模型的权重更新停顿[从 53 秒缩短到约 7 秒](https://www.lmsys.org/blog/2026-04-29-p2p-update)。

更令人兴奋的是，AI 开始帮助改进 SGLang 自身。由 AI 智能体编写的 GPU 超级内核（megakernel）使解码最高提速 2×，其输出已针对原算子进行验证。两名工程师与 AI 智能体协作，在不到一周的时间内将 SGLang 移植到另一款 AI 加速器上，性能达到生产水平的 1% 以内。当 AI 开始帮助构建运行 AI 的引擎时，进展只会越来越快。一个更快、更开放、随处可运行的 SGLang 正在路上，而这仅仅是开始。

[![一排排与会者在分组会场观看演讲。](/images/blog/sglang-summit-2026/breakout-room-audience.webp)](/images/blog/sglang-summit-2026/breakout-room-audience.webp)

技术演讲让社区围绕推理栈凝聚在一起。

[![与会者坐在分组会场里，其中几人拿着打开的笔记本电脑。](/images/blog/sglang-summit-2026/breakout-session-discussion.webp)](/images/blog/sglang-summit-2026/breakout-session-discussion.webp)

与会者在各分组会场之间交流想法。

[![在分组会场中，一位演讲者站在两块屏幕之间向听众演讲。](/images/blog/sglang-summit-2026/breakout-room-presenter.webp)](/images/blog/sglang-summit-2026/breakout-room-presenter.webp)

工程师分享实现细节与工作中的经验教训。

[![一位演讲者在 SGLang Summit 背景板旁向就座的与会者演讲。](/images/blog/sglang-summit-2026/breakout-session-presentation.webp)](/images/blog/sglang-summit-2026/breakout-session-presentation.webp)

分组演讲将新技术与实际部署联系起来。

## 动手工作坊让 SGLang 与 Miles 落地实践

除主舞台外，六场由合作伙伴主导的工作坊让与会者有机会亲自运行整套技术栈。NVIDIA 带领大家从 Miles 的介绍直接进入一个可运行的 RL 循环，每位与会者在 Jupyter notebook 中使用两块 H100 运行真实的训练。AMD 展示了在 Instinct MI355X 上智能体 RL 的时间都花在了哪里，以及一系列优化如何将吞吐量提升 3.5×，随后与会者自己启动了多轮 RL 训练。

在推理方面，由 SGLang 与 NVIDIA 团队主办的 Local AI Coding Lab 让参与者使用一个完全本地运行的编码智能体（由单张 RTX PRO 6000 Blackwell 上的 Qwen3.8-27B 驱动）来调试并修复 Mini-SGLang 中的优化。Nebius 讲解了贯穿整个技术栈的推理优化，从 Vera Rubin 的硬件特性与模型压缩，到 GB300 上的推理服务与智能体编写的 CUDA 内核。Crusoe 让与会者在 Managed Kubernetes 上部署 SGLang 并在负载下进行调优。Modal 则回答了“为什么”，从第一性原理推导当今的模型与推理服务系统是如何设计的。

[![一位演讲者向带着笔记本电脑就座的工作坊参与者讲话。](/images/blog/sglang-summit-2026/technical-workshop-presenter.webp)](/images/blog/sglang-summit-2026/technical-workshop-presenter.webp)

在动手工作坊中一起钻研技术栈。

[![一位讲师对着麦克风讲话，工作坊参与者在笔记本电脑上操作。](/images/blog/sglang-summit-2026/hands-on-workshop.webp)](/images/blog/sglang-summit-2026/hands-on-workshop.webp)

工作坊讨论把概念与可运行的代码联系起来。

[![工作坊参与者一边在打开的笔记本电脑上操作一边聆听。](/images/blog/sglang-summit-2026/workshop-audience.webp)](/images/blog/sglang-summit-2026/workshop-audience.webp)

与会者将推理与训练技术付诸实践。

## 与 SGLang 社区的点滴

SGLang 的成长离不开整个技术栈上各方的协作。这种广度贯穿峰会全程，从 AI 硬件与推理基础设施，到训练、智能体、实时 AI、科学与机器人。

把这些社区汇聚在一起，为跨团队、跨学科的对话创造了空间：分享生产环境中的挑战、比较不同方法，并寻找合作机会。

### 博览会展位

这些对话在博览区里延续。赞助商展位让团队与会者围绕演示、技术问题以及构建 AI 系统的实际挑战聚在一起。对于那些通过代码、issue 或线上讨论彼此相识的人来说，峰会也是一个终于能够面对面交流的机会。

[![与会者聚集在上层露台沿线的参展商展位旁。](/images/blog/sglang-summit-2026/upstairs-exhibition-area.webp)](/images/blog/sglang-summit-2026/upstairs-exhibition-area.webp)

对话在博览区各处延续。

[![参展商在 Google Cloud 展位与一位与会者交谈。](/images/blog/sglang-summit-2026/google-cloud-booth.webp)](/images/blog/sglang-summit-2026/google-cloud-booth.webp)

Google Cloud

[![五位与会者一起站在 PyTorch 与 Meta 的展位前。](/images/blog/sglang-summit-2026/pytorch-meta-booth.webp)](/images/blog/sglang-summit-2026/pytorch-meta-booth.webp)

Meta and PyTorch

[![与会者与参展商在 Intel 展位交谈。](/images/blog/sglang-summit-2026/intel-booth.webp)](/images/blog/sglang-summit-2026/intel-booth.webp)

Intel

[![与会者在 LanceDB 展位讨论一场演示。](/images/blog/sglang-summit-2026/lancedb-booth.webp)](/images/blog/sglang-summit-2026/lancedb-booth.webp)

LanceDB

[![一位参展商在 Snowflake 展位向与会者讲解一张图表。](/images/blog/sglang-summit-2026/snowflake-booth.webp)](/images/blog/sglang-summit-2026/snowflake-booth.webp)

Snowflake

[![参观者在参展商展位观看演示。](/images/blog/sglang-summit-2026/hardware-booth-demonstration.webp)](/images/blog/sglang-summit-2026/hardware-booth-demonstration.webp)

演示与讨论

[![与会者在阳光明媚的展厅里参观展位并交谈。](/images/blog/sglang-summit-2026/exhibition-floor-conversations.webp)](/images/blog/sglang-summit-2026/exhibition-floor-conversations.webp)

与工具背后的团队见面

[![四位参展商一起站在 Crusoe 展位。](/images/blog/sglang-summit-2026/crusoe-booth.webp)](/images/blog/sglang-summit-2026/crusoe-booth.webp)

Crusoe

[![四位参展商一起站在 ai& 展位。](/images/blog/sglang-summit-2026/aix-booth.webp)](/images/blog/sglang-summit-2026/aix-booth.webp)

ai&

[![两位参展商站在绿色的 Baseten 展位后。](/images/blog/sglang-summit-2026/baseten-booth.webp)](/images/blog/sglang-summit-2026/baseten-booth.webp)

Baseten

[![两位参展商站在 Novita 展位后。](/images/blog/sglang-summit-2026/novita-booth.webp)](/images/blog/sglang-summit-2026/novita-booth.webp)

Novita

[![一位参展商拿着一摞书站在 Liquid 展位后。](/images/blog/sglang-summit-2026/liquid-booth.webp)](/images/blog/sglang-summit-2026/liquid-booth.webp)

Liquid

[![两位参展商站在 Arcee 展位后。](/images/blog/sglang-summit-2026/arcee-booth.webp)](/images/blog/sglang-summit-2026/arcee-booth.webp)

Arcee

[![两位参展商坐在 Netpreme 展位后。](/images/blog/sglang-summit-2026/netpreme-booth.webp)](/images/blog/sglang-summit-2026/netpreme-booth.webp)

Netpreme

[![与会者在展厅的展位上与参展商交谈。](/images/blog/sglang-summit-2026/expo-booth-visitors.webp)](/images/blog/sglang-summit-2026/expo-booth-visitors.webp)

一起逛展

[![与会者在展厅明亮的区域交流。](/images/blog/sglang-summit-2026/community-networking.webp)](/images/blog/sglang-summit-2026/community-networking.webp)

博览区一个热闹的下午

看到这么多团队汇聚在同一地点，SGLang 生态系统的广度变得触手可及。从硬件、云基础设施到模型与应用，大家围绕共同的挑战带来不同的视角，也获得了直接相互学习的机会。

感谢每一位把工作带到现场的参展商与工作坊主办方，感谢他们引导与会者观看演示，并抽出时间回答问题。这些交流是这个生态系统不断前进的重要组成部分。

### GPU 博览区

GPU Expo 聚焦于生态系统的硬件一面，让与会者得以近距离了解支撑 AI 训练与推理的 GPU。除峰会的技术演讲之外，它提供了另一种探索基础设施的途径，正是这些基础设施支撑着用 SGLang 构建的模型与应用。

[![展厅中陈列着一台高大的服务器机架。](/images/blog/sglang-summit-2026/server-rack-display.webp)](/images/blog/sglang-summit-2026/server-rack-display.webp)

近距离了解 AI 训练与推理背后的系统。

[![GPU Expo 上展出的一块 AMD Instinct GPU 板卡，身后是 NVIDIA 及其他展品。](/images/blog/sglang-summit-2026/nvidia-hardware-display.webp)](/images/blog/sglang-summit-2026/nvidia-hardware-display.webp)

GPU Expo 让硬件触手可及。

### 展位之外

峰会也为人们留出了放松、结识新朋友、共度美好时光的空间。在会议间隙，与会者可以在 Kyoto Matcha 或 Hedge Coffee 买杯饮品，尝尝糖葫芦，并在早餐与午餐时继续交流。

赞助商与社区伙伴在峰会前后组织了 25 场社区活动，总计约 3,000 人参加。

[![两位与会者站在展厅里一张摆满糖葫芦的桌子后。](/images/blog/sglang-summit-2026/community-snack-table.webp)](/images/blog/sglang-summit-2026/community-snack-table.webp)

会议间隙的糖葫芦

[![两位与会者演示一套由 SGLang 驱动的可穿戴 DeepSeek 装置。](/images/blog/sglang-summit-2026/exo-hardware-demo.webp)](/images/blog/sglang-summit-2026/exo-hardware-demo.webp)

可穿戴 DeepSeek，由 SGLang 驱动

[![峰会咖啡吧前举着两杯外带咖啡。](/images/blog/sglang-summit-2026/coffee-break.webp)](/images/blog/sglang-summit-2026/coffee-break.webp)

在 Hedge Coffee 喝咖啡、聊聊天。

[![俯瞰坐满与会者的分组会场。](/images/blog/sglang-summit-2026/breakout-session-overview.webp)](/images/blog/sglang-summit-2026/breakout-session-overview.webp)

与会者齐聚 Fort Mason 参加一场会议。

[![与会者在明亮的峰会大厅里围坐在桌旁与参展商展位前。](/images/blog/sglang-summit-2026/summit-exhibition-hall.webp)](/images/blog/sglang-summit-2026/summit-exhibition-hall.webp)

Fort Mason 座无虚席。

咖啡间的交谈、与新朋友的合影以及分享的零食，同样是峰会的一部分。感谢每一位让峰会成为一个宜人场所的人，让大家能与 SGLang 社区共度两天。

## 致谢

我们感谢帮助促成这次聚会的赞助商与社区伙伴。他们的支持为这场围绕分享与协作的活动带来了场地、资源与专业经验。

感谢我们的白金赞助商：Google、Intel、RadixArk、NVIDIA、Meta 与 AMD；金牌赞助商：AWS、Crusoe、DigitalOcean、Fireworks AI、Inco AI、LanceDB、Modal、Nebius 与 Snowflake；以及所有 Silver、Star、Spark 与 Community 级别的合作伙伴。

[![SGLang Summit 赞助商展板，展示各赞助商的标志。](/images/blog/sglang-summit-2026/summit-sponsors.webp)](/images/blog/sglang-summit-2026/summit-sponsors.webp)

感谢 SGLang Summit 2026 的赞助商与社区伙伴。

最重要的是，感谢每一位到场的人。感谢分享经验的演讲者、改进软件的贡献者、使用 SGLang 构建产品的团队，以及帮助活动顺利举办的志愿者：你们每一个人都为这两天增添了一份力量。

峰会把一个广泛的生态系统汇聚到了一起。工作将在不同团队、组织与时区之间继续，我们期待继续共同建设它。

感谢你成为 SGLang 的一部分。

[![场馆内一段楼梯上方竖立着大型 SGLang Summit 2026 标志。](/images/blog/sglang-summit-2026/summit-staircase-original.webp)](/images/blog/sglang-summit-2026/summit-staircase-original.webp)

Fort Mason 的 SGLang Summit 2026。

演讲录像与演示幻灯片即将上线，请访问 [sglang.io/summit](https://sglang.io/summit)。
