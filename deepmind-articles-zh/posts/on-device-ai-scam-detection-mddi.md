---
title: "Google DeepMind 与新加坡政府合作构建用于诈骗检测的微调 AI 模型"
title_en: "Google DeepMind and Singapore Government collaborate to build fine-tuned AI model for scam detection"
source: https://deepmind.google/blog/on-device-ai-scam-detection-mddi/
site: deepmind
date: 2026-10-14
authors: JJ Geewax, Miguel de Andrés
crawled: 2026-12-22
translated: 2026-12-22
---

# Google DeepMind 与新加坡政府合作构建用于诈骗检测的微调 AI 模型

> 原文：[Google DeepMind and Singapore Government collaborate to build fine-tuned AI model for scam detection](https://deepmind.google/blog/on-device-ai-scam-detection-mddi/) · Google DeepMind

与新加坡政府科技局（GovTech Singapore）合作，在不牺牲隐私的前提下保护用户。

投资诈骗、虚假工作邀约、冒充公职人员等诈骗行为占新加坡报案犯罪的一半以上，[自 2019 年以来造成的损失超过 40 亿新元](https://www.straitstimes.com/singapore/scam-tracker-what-are-the-trends-in-singapore-and-how-much-money-has-been-lost-in-2026)。与此同时，诈骗手法已从简单的钓鱼演变为复杂的社会工程：攻击者先以逼真的对话操纵受害者，再提出金钱要求。此类诈骗目前占全部损失的最多 80%。

为应对这一问题，Google DeepMind 与新加坡政府科技局（GovTech Singapore）在我们与新加坡政府的[国家 AI 伙伴计划](https://deepmind.google/blog/strengthening-singapores-ai-future-a-new-national-partnership/)框架下展开合作。我们共同微调出了一个保护隐私的端侧诈骗检测模型。

## 不牺牲隐私的端侧 AI 防护

通用模型往往难以应对本地化的欺骗手法，使诈骗检测更加困难。为此，我们在本地诈骗对话数据上微调了 Google 的轻量级 Gemma 模型。这些对话涵盖对公共机构、银行和本地知名人士的冒充，以及当地流行的诈骗套路。这确保微调后的模型在部署到市民安装的应用中时，能够区分无害的日常寒暄与真正的操纵行为。

与依赖云端服务器端扫描消息的传统威胁检测不同，这个模型可以直接在设备上处理对话数据。集成到应用中后，它能更快地分析对话模式以识别操纵意图，帮助市民在财产或凭据暴露之前采取行动。

该模型在应用中的落地将与新加坡政府合作，谨慎地分阶段推进。部署后，模型只有在用户同意的情况下、并遵循相应应用的使用条款，才能访问设备上的对话。由于模型完全在设备端运行，无论是新加坡政府还是 Google，都无法借由这次部署访问用户的对话。

> 反诈骗不应该以牺牲个人隐私为代价。通过与 Google DeepMind 合作，我们把先进的 AI 防护直接带到市民的设备上。这让我们能够实时捕获高度定向的本地诈骗企图，同时保证个人通信的私密性。

Mark Chen

GovTech Singapore 信任与安全总监

## 幕后细节：本地上下文与端侧效率

当模型检测到操纵性的对话模式时，它会直接在用户设备上触发实时警告，建议用户暂停并在分享敏感信息或资金之前保持警惕。

在现代智能手机上运行一个复杂的诈骗分类模型并非易事，电池效率是关键的顾虑。为此，我们采用了一个两阶段流水线：

![一张流程图，展示两阶段消息筛查系统。阶段 1 使用端上的「轻量快速筛查分类器」过滤传入消息；安全消息得到「良性判定」，可疑消息进入阶段 2。阶段 2 使用「微调 Gemma 模型」进行多轮对话分析，最终给出「诈骗警报」或「良性判定」。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/7e4maMVKyIrSjysg/Figure_1_-_light_1.svg)![一张流程图，展示两阶段消息筛查系统。阶段 1 使用端上的「轻量快速筛查分类器」过滤传入消息；安全消息得到「良性判定」，可疑消息进入阶段 2。阶段 2 使用「微调 Gemma 模型」进行多轮对话分析，最终给出「诈骗警报」或「良性判定」。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/7e4maMVKyIrSjysg/Figure_1_-_dark_1.svg)

- 阶段 1：一个轻量、高效的分类器筛查传入消息，功耗极小，专注于捕获潜在威胁。
- 阶段 2：用我们微调后的 Gemma 模型进行上下文分析，对更大片的对话快照进行分析，以确认威胁或排除误报。

## 建立在严格治理之上

这项合作在新加坡国际网络周（SICW 2026）上发布，为在用户保护与端到端加密之间寻求平衡的消息平台提供了一个范例。整个开发过程保持了严格的治理：

- 主权沙箱：微调在 GovTech Singapore 管理和维护的 GCP 环境中进行，训练数据保持隔离。
- 不使用公民数据：训练严格排除私人或个人可识别信息，使用来自诈骗报告和情报流的匿名化数据集。
- 压力测试：模型经受了合成对话和本地语料的测试，覆盖多样的诈骗类别和不断演变的冒充手法。

## 端侧安全的未来

这个项目展示了 AI 如何在不牺牲安全与隐私的前提下帮助打击犯罪，也展示了政府与模型提供方如何携手为公共利益构建技术。借助这个轻量级的端侧模型，我们证明了本地、实时的诈骗检测能力，同时确保聊天交互保持安全。我们期待很快分享更多与新加坡政府合作的进展，也期待探索类似技术在其他国家部署的潜力。

作为这项合作的下一步，GovTech Singapore 在 STACK 2026 上为新加坡的 Android 用户推出了 Anti-Scam Pango 应用的公开测试版。该应用运用我们的联合研究成果来标记可疑消息，同时让私人对话严格保留在用户设备上。在整个测试阶段，Google DeepMind 与 GovTech Singapore 将继续合作，测试并集成我们微调的轻量级模型。观看下面的视频，了解我们的团队如何携手对抗诈骗。
