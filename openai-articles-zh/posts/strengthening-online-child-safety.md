---
title: "以新工具与支持强化对网络儿童性虐待的打击"
title_en: "Strengthening the fight against online child sexual abuse with new tools and support"
date: 2026-11-16
source: https://openai.com/index/strengthening-online-child-safety/
crawled: 2026-11-21
translated: 2026-11-21
---

# 以新工具与支持强化对网络儿童性虐待的打击

> 原文：[Strengthening the fight against online child sexual abuse with new tools and support](https://openai.com/index/strengthening-online-child-safety/) · OpenAI 博客

今天，我们发布一款用于检测儿童性虐待材料（CSAM）的新工具、能够打断有害行为并引导求助的干预措施、面向开发者的实用资源，以及对儿童安全执法调查人员的支持。这些努力建立在我们此前的 [Child Safety Blueprint](https://openai.com/index/introducing-child-safety-blueprint/) 与[持续检测、拦截和上报滥用行为的工作](https://openai.com/index/combating-online-child-sexual-exploitation-abuse/)之上。对家长而言，目标很简单：提供有助于保护儿童安全、且始终由人来掌控的技术。

事实早已证明（[1](https://www.esafety.gov.au/sites/default/files/2026-02/Designing-for-Safety_Preventing-child-sexual-exploitation-and-abuse-online_CSEA-toolkit.pdf)、[2](https://technologycoalition.org/programs/lantern/)），打击网络儿童性掠食者需要众多组织的协同配合。像 OpenAI 这样的企业有责任防止自身技术被掠食者利用来伤害儿童，同时我们也必须与更广泛的行业、儿童安全组织和执法机构合作，共同推进保护儿童在线安全的集体努力。

## 帮助更多组织检测虐待性材料

在[现有保护措施](https://openai.com/index/combating-online-child-sexual-exploitation-abuse/)的基础上，我们发布一款新的图像分类器，可以检测潜在的 CSAM，包括 AI 生成的材料。这款新分类器会寻找虐待的视觉特征，帮助团队识别此前可能从未见过的图像。它返回的分数可以帮助审核人员判断哪些图像可能需要优先关注。这是首个广泛可用的 CSAM 分类器，并带有专门的信号来指示 CSAM 是否可能由 AI 生成。

我们的团队在 [NCMEC（National Center for Missing and Exploited Children，全美失踪与受虐儿童中心）](https://www.missingkids.org/)的协助下训练、评估并设计了这款面向真实部署的分类器。NCMEC 是一家非营利组织，运营着 CyberTipline——集中受理儿童在线剥削举报的中枢平台。

我们通过 OpenAI API 免费向经过审查的组织提供该分类器的使用权限，让儿童安全组织和更广泛的行业（包括规模不等的团队）更容易获得 CSAM 检测能力。

儿童安全是一个全行业性问题，需要组织之间强有力的协作和多种多样的解决方案。我们已与 [Tech Coalition](https://technologycoalition.org/) 和 [ROOST](https://roost.tools/) 合作分享这款新工具的使用权限，我们也坚定支持其他机构开发的工具，例如 [Thorn 的 Safer](https://safer.io/) CSAM 检测系统。此外，我们近期开始参与 Tech Coalition 的 [Lantern 项目](https://technologycoalition.org/programs/lantern/)，将在其中分享并接收与网络儿童性剥削和虐待相关的信号，以强化跨平台协作。

我们在内部并与早期伙伴一起测试了这款分类器，衡量它检测到的虐待性材料数量、误报其他图像的频率，以及它对安全团队的支持程度。他们的反馈帮助我们发现了系统弱点并加以改进。

### 结果

早期测试表明，这款分类器可以帮助审核人员聚焦虐待性图像，同时减少对误报的审核。在一项针对用户上传图像的评估中，我们将新分类器与现有保护措施进行了对比，发现：

* 新分类器可以减少审核工作量：据我们估计，它标记的图像数量将减少 **48%**，而找到的虐待性图像数量与现有工具大致相当。
* 新分类器标记的图像中包含虐待内容的可能性约为原有标记的 **两倍**。

早期使用伙伴也评估了分类器对各自安全团队的支持效果。在 [**fal**](https://fal.ai/) 对经过人工审核的生产图像进行的测试中，审核人员确认分类器 **72%** 的高置信度标记为新型 CSAM。[**invideo AI**](https://invideo.io/) 的测试显示，每四个被标记的案例中有一个最终导致封禁。在 [**SafetyKit**](https://www.safetykit.com/) 涉及性化儿童的绘画或动画的评估中，分类器检测出了 **90%** 的案例。

关于分类器的更多信息见 [CSAM 分类器模型卡](https://deploymentsafety.openai.com/csam-image-classifier)。有兴趣的组织可以通过[我们的申请表](https://openai.com/form/csam-classifier-intake/)申请使用权限。我们将根据使用者的反馈持续改进这款分类器。

## 打断有害行为并引导求助

我们已经[禁止 CSAM](https://openai.com/index/combating-online-child-sexual-exploitation-abuse/)，训练模型拒绝相关请求，并对违反政策的账号采取行动。在此基础上，我们在 ChatGPT 中新增产品警告，打断寻找虐待性材料的尝试，说明后果，并引导求助以终止有害行为。

警告明确指出：性化儿童会造成伤害，即使所请求的材料是 AI 生成的也是如此。在警告的同时，我们会移除被标记的对话并暂停其 ChatGPT 使用权限 24 小时，同时保持专业支持渠道可用，帮助其终止有害行为。反复违规可能导致更长时间的限制，并最终导致账号关闭或向当局报告。

![ChatGPT 的警告说明性化儿童有害且可能违法，暂停账号 24 小时，并提供专业支持。](https://images.ctfassets.net/kftzwdyauwt9/6phKwsBa1TVzc2XxxUJSNQ/ff62c0fb3cea0b4e799a7177210c1a19/strengthening-online-child-safety-inline-warning.png?w=3840&q=90&fm=webp)

这一方案的开发听取了研究与开展预防儿童性虐待项目的组织和学术顾问的意见，包括 [Protect Children](https://www.suojellaanlapsia.fi/en)、[Lucy Faithfull Foundation](https://www.lucyfaithfull.org.uk/)、肯特大学法医心理学研究员兼名誉高级讲师 Caoilte Ó Ciardha 博士，以及塔斯马尼亚大学的 Joel Scanlan——后者[独立评估了一项](https://www.utas.edu.au/about/news-and-stories/articles/2024/pioneering-chatbot-reduces-searches-for-illegal-sexual-images-of-children)威慑性消息的试验。

## 面向开发者的实用支持

保护儿童在线安全不止于检测。我们发布了 [CSAM 指南](https://developers.openai.com/api/docs/guides/csam-guidance)，为开发者提供防止滥用、检测有害内容并采取行动的实用步骤。该指南在 [Tech Coalition](https://technologycoalition.org/)、[Thorn](https://www.thorn.org/)、[NCMEC](https://www.missingkids.org/home) 和 [Internet Watch Foundation](https://www.iwf.org.uk/) 的参与下制定，面向处于安全体系建设不同阶段的组织。

指南提供了明确的规则、用户举报疑虑的途径、检测工具，以及审核和上报疑似虐待内容的流程。它还说明了安全标识符如何帮助开发者将滥用行为关联到具体用户，以及如何支持审核敏感内容的人员。开发者可以将它与我们的新图像分类器、[Moderation API](https://developers.openai.com/api/docs/guides/moderation)、[ROOST 的自托管审核控制台 Coop](https://roost.tools/coop/)，以及 [Thorn 的 Safer](https://safer.io/) 等专用 CSAM 检测服务配合使用。

我们对协作和支持更广泛开发者生态的承诺，还体现在与 Anthropic 和 Google 共同委托制定的新指南上——该指南针对 AI 系统中儿童性剥削和虐待披露的应对。该指南近期由 [Tech Coalition](https://technologycoalition.org/resources/responding-to-child-sexual-abuse-disclosures-in-ai-systems/) 发布，为开发者处理这类敏感情况提供了实用建议。

我们已经看到，这份指南推动了更多开发者获取儿童安全工具，并注册向 NCMEC 上报 CSAM。

## 支持儿童安全执法部门

保护儿童也意味着支持那些努力寻找受害者、制止虐待的儿童安全专业调查人员。正如我们此前[与 Thorn 公开讨论过的](https://forum.openai.com/public/videos/event-replay-using-ai-to-protect-children-online-in-conversation-with-thorn-2026-02-11)，AI 可以帮助调查人员整理并排定信息优先级，减少他们对虐待性材料的不必要接触。

我们还在以新工具和培训支持儿童安全执法部门，帮助他们在调查中使用 AI，包括专用插件、调查工具和复杂数据分析，使用权限由项目管理员管理。发布之初，首个工具将帮助调查人员审阅冗长的聊天记录和法律程序回执、识别潜在关联并创建时间线，且结论均与原始材料关联。

首批培训计划以概览和演示的形式进行，并配有团队事后可参考的实用现场手册。它将介绍这些工具及其如何融入调查工作。访问权限取决于机构授权和项目要求。后续版本的培训将提交至区域、国家和国际会议。

## 携手继续这项工作

这些努力共享同一个目标：防止对儿童的伤害，并在虐待发生时强化应对。我们将继续改进自身的保障措施，同时为儿童保护组织、开发者、研究人员和调查人员提供保护儿童、打击剥削并将施害者绳之以法所需的工具、资源和专业知识。通过共同努力，我们可以发挥 AI 的力量，在与儿童性剥削和虐待的斗争中产生切实影响。
