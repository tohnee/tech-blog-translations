---
title: "健康与 AI：十年来我们坚持公开展示研究工作"
title_en: "10 years of showing our work in health and AI"
source: https://blog.google/innovation-and-ai/technology/health/10-years-health-ai-research/
site: google-blog
date: 2026-12-11
authors: Dr. Michael Howell
crawled: 2026-12-22
translated: 2026-12-22
---

# 健康与 AI：十年来我们坚持公开展示研究工作

> 原文：[10 years of showing our work in health and AI](https://blog.google/innovation-and-ai/technology/health/10-years-health-ai-research/) · Google

10 年前，Google 在 *JAMA* 上[发表了一篇论文，研究用深度学习检测糖尿病视网膜病变](https://jamanetwork.com/journals/jama/fullarticle/2588763)——这种疾病是导致可预防失明的主要原因——随即引起了临床医生的关注。

这支团队并没有许诺从外部"颠覆"医疗行业，而是把方法、数据集细节和局限性直接摆在了医学同行评审专家面前。10 年过去，[超过 50 万次浏览和 1 万次引用](https://research.google/blog/a-decade-of-ai-eye-screenings-built-on-local-partnerships/)之后，当初"收集严谨证据、公开方法论与局限性"的选择，至今仍在定义我们思考健康领域 AI 的方式。

在医学领域赢得信任，要求我们对 AI 的不足与它的助益同样坦率。正因如此，在健康领域，我们会做测试并分享结果。过去 10 年里，Google 内部各团队与外部临床合作伙伴一直在展示我们的工作——严谨、公开，并通过同行评审和开放获取的预印本（如今[已涵盖 300 多篇科学出版物](https://health.google/publications)）。

## 从单一任务工具走向通用医疗 AI

回顾十年来发表的工作，可以看到一个清晰的转变——从 *JAMA* 上[所描述](https://jamanetwork.com/journals/jama/article-abstract/2813874)的任务专用深度学习（把一件事做得非常好），到无需重新训练即可处理多种任务的通用研究模型。

十年来，我们在 *JAMA*、*Science*、*Nature* 和 *The Lancet* 等期刊上的工作中有三条重要的研究主线：

- **临床感知、筛查与预测：** 2016 年里程碑之后，这一领域迅速爆发，我们的团队和整个行业都是如此。我们的研究者取得了许多关键发现，与临床医生合作评估深度学习在[摩尔菲尔德眼科医院的三维视网膜扫描](https://doi.org/10.1038/s41591-018-0107-6)、[低剂量 CT 肺癌筛查](https://doi.org/10.1038/s41591-019-0447-x)、[皮肤科](https://doi.org/10.1038/s41591-020-0842-3)和[乳腺癌筛查](https://doi.org/10.1038/s41586-019-1799-6)中的应用——这些工作后来也在[英国 NHS 筛查仲裁工作流](https://doi.org/10.1038/s43018-026-01128-z)中得到研究。除了[基于电子健康记录的预测建模](https://doi.org/10.1038/s41746-018-0029-1)和[急性肾损伤](https://doi.org/10.1038/s41586-019-1390-1)，研究者还[发现了临床医生通常无法自行察觉的生物信号](https://doi.org/10.1038/s41551-018-0195-0)：通过直接从视网膜照片估计心血管风险因素，助推了"眼组学"（oculomics）领域的兴起。
- **缩短科学突破之间的时间：** 在基因组学和结构生物学领域，[DeepVariant](https://doi.org/10.1038/nbt.4235)、[人类泛基因组参考图谱草稿](https://doi.org/10.1038/s41586-023-05896-x)和 [AlphaMissense](https://doi.org/10.1126/science.adg7492) 等基础工具让科学家解读遗传变异的能力更加敏锐。与此同时，我们的 [AlphaFold](https://deepmind.google/science/alphafold/) 工作——涵盖 [AlphaFold 2](https://doi.org/10.1038/s41586-021-03819-2)（被引用约 5.7 万次，并获得 2024 年诺贝尔化学奖）、开放的 [AlphaFold 数据库](https://doi.org/10.1093/nar/gkab1061)以及 [AlphaFold 3](https://doi.org/10.1038/s41586-024-07487-w)——加快了研究者绘制蛋白质和生物分子相互作用图谱的速度。
- **通用与多模态临床 AI：** 近来，研究从单一用途算法扩展到广泛的临床推理与协作，从 [Med-PaLM](https://doi.org/10.1038/s41586-023-06291-2) 和 [Med-PaLM 2](https://doi.org/10.1038/s41591-024-03423-7)，到研究放射科医生与 AI 在胸部 X 光报告上的协作（[Flamingo-CXR](https://www.nature.com/articles/s41591-024-03302-1)），再到与 AMIE 开展的实验性[临床对话研究](https://www.nature.com/articles/s41586-025-08866-7)。

## 通过同行评审保持研究透明

在医学领域，最核心的问题很简单：它有效吗？

我们并不把同行评审发表仅仅看作一种学术仪式。同行评审的本质是对透明度的承诺：让更广泛的科学与临床共同体审视我们的数据集、评估方法和失败模式。这能让我们的工作变得更好。

在回顾性基准上得分很高的算法，与改善真实患者的诊疗之间有天壤之别——我们的同事早在 2019 年就在 *BMC Medicine* 中[清楚阐述了这种转化鸿沟](https://doi.org/10.1186/s12916-019-1426-2)。算法并非存在于真空中，这正是研究它们如何与临床医生及其他人交互如此重要的原因。这可能意味着衡量临床医生与模型共同捕捉有临床意义的胸部 X 光错误的水平，或者测试 AI 如何在乳腺癌筛查工作流中为放射科医生提供支持。我们还发表了 Google Health App 中日常可穿戴和消费级大众健康功能背后基础研究的证据：[个人健康教练](https://www.nature.com/articles/s41586-026-11161-8)（Personal Health Coach）、[个人健康记录](https://arxiv.org/abs/2605.18937)、[症状理解](https://arxiv.org/abs/2605.04012)和[就诊准备](https://arxiv.org/abs/2610.41437v1)，以及我们的 [Health Guardian 功能](https://blog.google/products-and-platforms/products/google-health/pixel-watch-health-guardian/)
[1](#footnote-1)
：[血压趋势](https://www.nature.com/articles/s41586-026-11336-3)和[胰岛素抵抗趋势](https://www.nature.com/articles/s41586-026-10179-2)。

每一个认真对待自身健康的人，都值得拥有建立在真实证据而非臆测之上的工具。

## 为检验下一步构建安全的方法

如果说过去十年让我们懂得严谨有多么重要，那么下一个十年将对这种自律提出更高要求。

能力正在快速进步。[Med-PaLM](https://doi.org/10.1038/s41586-023-06291-2) 作为首个在医学执照考试式问题上表现出色的模型，定义了当时的前沿——这是一项里程碑式的成就。但仅仅 13 个月后，这已成为常规操作。而 [AMIE 则定义了新的研究前沿](https://research.google/blog/from-diagnosis-to-treatment-advancing-amie-for-longitudinal-disease-management/?_gl=1*1e4ffgd*_ga*MTY2ODM3NTA3OC4xNzgwOTM2Njg5*_ga_163LFDWS1G*czE3OTY5MjE0ODIkbzk5JGcwJHQxNzk2OTIxNDgyJGo2MCRsMCRoMA..)：在与标准化病人演员进行的基于文本的多轮、开放式疾病管理对话中（类似医学生教育中客观结构化临床考试 OSCE 所用的形式），它在多个评估维度上比肩甚至超越初级保健医生。随着智能体系统和新型人机协作团队的出现，我们预计进步的步伐只会继续加快。

这也引出了未来最具决定性的研究挑战。建立证据基础确实很难。在能力快速变化的同时设计安全的测试框架（testing harness）同样不易。更难的是现实：即便经过数十年的努力，我们衡量临床医生水平的能力仍然[远谈不上完善](https://www.nejm.org/doi/10.1056/NEJMp1802595)。

解决这一问题需要循序渐进、坦诚务实的路径。我们必须在静态基准、模拟测试框架（例如采用标准化病人演员的盲态 OSCE）与真实临床诊疗之间划出清晰界限，然后谨慎地从受控模拟走向前瞻性的真实世界临床评估。对我们而言，这包括与临床合作伙伴共同开展一项[全国性随机研究](https://research.google/blog/collaborating-on-a-nationwide-randomized-study-of-ai-in-real-world-virtual-care/)，在真实世界的虚拟诊疗中评估 AI。

## 患者和临床医生优先

人们很容易忘记所有这些方法论上的严谨究竟为何重要。[大约每年有 1560 万人](https://pubmed.ncbi.nlm.nih.gov/30195398/)死于公共卫生和医学界早已知道如何预防、治疗或治愈的疾病；在美国，等待时间已导致 [55% 的美国人](https://westhealth.gallup.com/explore/questions)推迟或干脆放弃就医，还有超过 [8700 万美国人](https://news.gallup.com/poll/716420/healthcare-costs-force-one-three-americans-skip-needed-care.aspx)仅仅因为负担不起而为自己或家人放弃了必要的诊疗。

技术从来不是故事的主角。患者、家属和临床医生才是。我们的北极星很简单：帮助数十亿人过上更健康的生活。我们很荣幸能在过去 10 年里参与构建这个领域的证据体系，也对未来充满期待。

欲了解更多，请浏览我们[已发表健康研究的完整文库](https://health.google/publications)。
