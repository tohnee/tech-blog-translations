---
title: "携手科学家与临床医生，推进癌症研究"
title_en: "Partnering with scientists and clinicians to advance cancer research"
source: https://blog.google/innovation-and-ai/technology/health/ai-cancer-research-partnerships/
site: google-blog
date: 2026-12-09
authors: Michael Howell
crawled: 2026-12-22
translated: 2026-12-22
---

# 携手科学家与临床医生，推进癌症研究

> 原文：[Partnering with scientists and clinicians to advance cancer research](https://blog.google/innovation-and-ai/technology/health/ai-cancer-research-partnerships/) · Google

每年有超过 2000 万人被诊断出癌症，涉及数百种不同的疾病。我职业生涯的大部分时间都在大型癌症中心从事临床工作，亲眼见证了许多了不起的进展从实验室里的想法走向日常实践。而且，和几乎所有人一样，我自己的家庭也曾与癌症抗争过——有的成功了，有的（比如我母亲，她于 2019 年死于胃癌）没有。无论你处在听诊器的哪一端，有一点是清楚的：治疗癌症是一段整体性的旅程，需要兼顾生物学、科学和个体需求。科学和技术的进步已经深刻改变了我们今天治疗癌症患者的方式，但持续进步的需求依然存在。

过去十年，Google 与全球生物医学界合作开展研究，产出了数十篇同行评审论文，涵盖乳腺癌、结直肠癌、肺癌、前列腺癌、皮肤癌和胃肠道癌症，以及为理解和攻克癌症相关的生物学研究提供支撑的成果。我们的健康相关模型仓库的下载量也已超过 1300 万次。

值此癌症筛查周（Cancer Screen Week），我们正在扩展这方面的工作——与 Cancer Research UK 共同设立[全新的 Google DeepMind 博士后奖学金](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/cancer-research-uk-fellowship)，落地于 Cancer Research UK 苏格兰研究所（Cancer Research UK Scotland Institute），把关键研究信息汇聚起来，转化为清晰、可执行的洞见，帮助研究者发现隐藏模式、检验新假设，并加速更早的检测和更精准的治疗。

在实验室、影像中心和诊所里，这些合作与 AI 工具正在帮助研究者和临床医生应对数十年来一直困扰肿瘤学的三个问题：如何更完整地看清癌症的隐藏突变？如何尽可能早地发现预警信号？当肿瘤对治疗产生耐药性时，下一步还有什么办法？

## 如何更完整地看清癌症的隐藏突变？

![DNA 链](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/Google_DNA-Strand.width-1200.format-webp.webp)

理解生物学始于准确读取 DNA。在 Google 十年基因组学工作的基础上，研究者正在攻克肿瘤学中最棘手的一些盲区。随着肿瘤的发展、生长和适应，它们可能获得肿瘤特有的（体细胞）突变，其中一些可能藏在基因组中难以读取的区域，标准工具历来都会漏掉它们。Google Research 的 [DeepSomatic](https://research.google/blog/using-ai-to-identify-genetic-variants-in-tumors-with-deepsomatic/) 等模型能在肿瘤的基因序列中识别癌症相关突变，帮助定位驱动癌症的原因。对于侵袭性强、难治的癌症，填补这些测序盲区尤为紧迫。

胰腺癌是疑难疾病的典型例子，其[全球死亡率](https://pmc.ncbi.nlm.nih.gov/articles/PMC13343830/)（每年 49.1 万人死亡）几乎与发病率（每年 53.1 万例）持平。Google 研究者与美国国家标准与技术研究院（NIST）及 Genome in a Bottle 联盟合作，运用 [DeepSomatic](https://research.google/blog/using-ai-to-identify-genetic-variants-in-tumors-with-deepsomatic/) 协助构建了首个[接近完整的胰腺癌基因组基准（HG008）](https://www.biorxiv.org/content/10.64898/2026.05.01.722316v3)。这一开放基准解析出 8000 多个此前无法获取的体细胞突变，包括重复区域的复杂变异以及标准参考基因组中完全缺失的序列。HG008 展示了更完整揭示体细胞改变全景的能力，进而让研究者得以探索新的治疗靶点，揭示驱动侵袭性癌症的完整突变谱。

## 如何尽可能早地发现预警信号？

![乳腺 X 光筛查](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/Mammogram_Screening_3.width-1200.format-webp.webp)

揭示肿瘤 DNA 内部发生的事情只是图景的一部分——另一个挑战是在疾病进展之前足够早地发现这些线索并采取行动。早发现癌症有赖于让既有的筛查项目更有效、更可持续。在今年与伦敦帝国理工学院及英国国家医疗服务体系（NHS）合作发表于 [*Nature Cancer*](https://www.nature.com/articles/s43018-026-01127-0) 的一项研究中，Google Research 团队评估了我们用于乳腺 X 光摄影的实验性研究 AI 系统。该系统[识别出了 25% 的间隔癌](https://blog.google/innovation-and-ai/technology/health/google-ai-breast-cancer-detection/)，即此前被常规方法漏检的病例，且特异性非劣效；另一项针对 5 万名女性的[研究](https://www.nature.com/articles/s43018-026-01128-z)发现，AI 辅助工作流作为有效的第二阅片者，可将放射科医生的筛查工作量削减约 40%。

## 当肿瘤对治疗产生耐药性时，下一步还有什么办法？

![办公室中的一位科学家](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/Google_Scientist_Office_jRrXLxb.width-1200.format-webp.webp)

癌症可能很"狡猾"：即便使用当今最好的治疗，它仍可能复发或产生耐药。理解癌症的演化对于制定更有效的治疗和诊断策略至关重要。如今的 AI 工具正在帮助科学家和临床医生解开其中一些底层的生物学复杂性。

丹麦生物技术研究与开发中心（Biotech Research and Innovation Centre）和 IRB Barcelona 的研究者将他们的 [DiffInvex 框架](https://github.com/AISKhalil/diffinvex)与 Google DeepMind 开放的 [AlphaMissense](https://deepmind.google/blog/a-catalogue-of-genetic-mutations-to-help-pinpoint-the-cause-of-diseases/) 目录相结合，分析数千个肿瘤基因组中的遗传变化。DiffInvex 会估计背景突变率以及突变富集的区域，帮助研究者[识别耐药的候选驱动因素](https://www.nature.com/articles/s41467-025-59397-8)。研究者随后用 AlphaMissense 深入检验这些发现，重点关注化疗后出现致病变异的基因。

在应对耐药的另一条路径中，我们与学术合作伙伴利用 [CellGemma](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/cellgemma/) 对候选药物进行虚拟筛选和排序，这些药物被预测能够增强耐药肿瘤细胞上一种目标表面蛋白的表达。实验室检测显示，用这些药物预处理肿瘤细胞可使其致敏，从而使针对该目标表面蛋白的 CAR T 细胞疗法能更有效地清除它们。

虽然这两项研究都还处于早期阶段，但它们展示了 AI 如何帮助实验台前的科学家确定湿实验的优先级，并揭示值得探索的新治疗路径。

## 一步步推进癌症研究

放眼全球的学术机构和国家实验室、医疗初创企业以及研究所，可以看到：攻克癌症最难的问题很少能靠一次飞跃完成，而是源于把复杂的生物学转化为更清晰的信号、更早捕捉细微的预警信号，并最终为研究者和临床医生提供更好的个体化诊疗手段。随着更多团队在这一基础上测试、改造和构建，这些渐进式的进展将汇聚成更快的发现，最终帮助改善全球健康结果。

想进一步了解这些工作，可以在 [health.google/publications](https://health.google/publications) 查阅我们过去十年在健康与 AI 领域的科学出版物。你也可以在 [ai.google/societal-impact](https://ai.google/societal-impact) 阅读我们在健康与科学方面更广泛的工作，并通过 [Health AI Developer Foundations](https://developers.google.com/health-ai-developer-foundations) 获取 [MedGemma 2](https://blog.google/innovation-and-ai/technology/health/medgemma-2/) 等开放开发者模型。放眼全球生物医学生态系统，来自 DeepMind、Research、Cloud 和 Health 的 Google 人致力于推进严谨、可复现的研究，构建帮助科学家加速癌症研究进展的开放工具。
