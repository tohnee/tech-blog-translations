---
title: "AlphaGenome 2：解码细胞如何读取 DNA，以更好地理解疾病"
title_en: "AlphaGenome 2: Deciphering how cells read DNA to better understand disease"
source: https://deepmind.google/blog/alphagenome-2-deciphering-how-cells-read-dna-to-better-understand-disease/
site: deepmind
date: 2026-11-11
crawled: 2026-12-21
translated: 2026-12-21
---

# AlphaGenome 2：解码细胞如何读取 DNA，以更好地理解疾病

> 原文：[AlphaGenome 2: Deciphering how cells read DNA to better understand disease](https://deepmind.google/blog/alphagenome-2-deciphering-how-cells-read-dna-to-better-understand-disease/) · Google DeepMind

我们的下一代 DNA 序列模型连接了单细胞生物学与人类遗传学，能够预测遗传变异如何影响数百种人类细胞类型。

今天，我们发布 AlphaGenome 2——我们的下一代模型，它可以预测 DNA 序列及其变异如何影响特定的人类细胞类型，为科学家提供了一个揭示疾病细胞层面驱动因素的强大新工具。

细胞是生命的基石。我们体内的每个细胞都携带着同一份 DNA 蓝图，但每一种细胞类型和状态——比如心肌细胞，或正在对抗感染的免疫细胞——都会开启或关闭不同的基因来完成各自的工作。人类细胞图谱（Human Cell Atlas）这样的全球性计划正在为数百万个细胞绘制这种基因表达的图谱，但要预测细微的 DNA 变异如何影响细胞中的这种表达，仍是一个未解的难题，而它正是人类性状与疾病的一个关键驱动因素。

去年，我们发布了 [AlphaGenome](https://deepmind.google/blog/alphagenome-ai-for-better-understanding-the-genome/)，用于预测 DNA 变异如何影响广泛组织中的分子活动。随后我们推出了 [AlphaGenome Atlas](https://deepmind.google/blog/alphagenome-atlas-a-predictive-map-of-every-possible-dna-letter-change-in-the-human-genome/)，把它的覆盖范围进一步扩大——这是一个包含人类基因组全部 90 亿种可能的单字母变化的预测的平台。这些工具帮助研究者对变异效应进行优先级排序和解读，推动了罕见病、复杂性状和基础生物学方面的发现。

通过从宽泛的组织平均水平深入到单个细胞类型和细胞状态，并重新设计模型架构，[AlphaGenome 2](https://www.biorxiv.org/content/10.64898/2026.11.11.765857) 在变异预测性能上实现了阶跃式提升。重要的是，它让研究者能够预测疾病相关细胞中的变异效应——这些效应在宽泛组织模型中会被遗漏——还能对模型此前从未见过的细胞状态和疾病状态做出预测。

与我们此前最先进的模型相比，AlphaGenome 2 识别出的能够改变细胞中基因表达的变异数量几乎是原来的两倍。该模型在来自 68 种组织的超过 1 亿个单细胞谱上训练，把静态的细胞图谱变成了人类遗传学的预测引擎。AlphaGenome 2 今天起可通过 AlphaGenome API 用于非商业研究，并通过 Google Cloud 以非公开预览版用于商业研究。

## 为特定细胞类型重新设计 AlphaGenome

![用于比较 AlphaGenome 1 与 AlphaGenome 2 预测性能的图表。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/EUdRzfXXT2oOcMoR/ag1_vs_ag2_expr_cond_gdm_light_no_outline.gif)![用于比较 AlphaGenome 1 与 AlphaGenome 2 预测性能的图表。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/i5gr1FY7VEAlDutm/ag1_vs_ag2_expr_cond_gdm_dark_no_outline.gif)

**AlphaGenome 1 与 2 处理细胞类型的方式对比。** AlphaGenome 从一段 100 万个字母的 DNA 序列出发，并行输出关于混合组织（bulk tissue）和细胞系的固定结果。AlphaGenome 2 则是一个条件模型，在接收输入 DNA 序列的同时接收一个特定的生物学条件——它既可以选自细胞类型参考目录，也可以由科学家自己的单细胞实验通过我们的细胞编码器即时生成。

第一代 AlphaGenome 模型接收一段 100 万个字母的 DNA 序列，一次性预测来自许多组织的数千项实验的属性。这种方式虽然高效，但并行的做法分散了模型的能力，使其难以捕捉相近细胞类型之间的细微差异。

为了改进这一点，我们从根本上重新设计了模型处理细胞类型的方式。AlphaGenome 2 不再并行预测，而是一个条件模型，每次预测一种*条件*——定义为一种组织、细胞类型或状态——下的 DNA 效应。在 100 万个字母的 DNA 序列之外，它在架构的每个阶段都把目标生物学条件作为输入。这使它能够学习同一段 DNA 在不同细胞类型中如何被不同地读取。

条件模型还支持跨模态插补，使 AlphaGenome 2 能够预测缺失的实验数据。该模型把细胞的生物学状态与其输出分离开来，因此如果科学家只输入一种测量数据（比如单细胞基因活性），AlphaGenome 2 就能进而预测未经测量的属性，例如染色质可及性。这可以帮助研究者确定接下来优先做哪些实验。

我们在来自人类和小鼠样本的混合组织数据与单细胞数据上训练了 AlphaGenome 2，其中包括超过 1.07 亿个单细胞谱。第一代模型止步于混合组织的平均水平，而 AlphaGenome 2 超越了这一点，能够分辨特化细胞内部的活动——比如不同的心肌细胞或血液免疫细胞——从而帮助发现只在特定细胞类型中起作用的关键 DNA 变异。

该模型预测的 DNA 功能核心实验读出与 AlphaGenome 相同——例如基因表达、组蛋白修饰和染色质可及性——同时还预测 DNA 甲基化这一广受期待的读出。

> AlphaGenome 2 令人兴奋之处在于，它无需重新训练就能直接适应新的单细胞数据，仅凭少量细胞样本就能预测 DNA 变异在新描绘的细胞状态中如何发挥作用
>
> — **Sarah Teichmann** 教授，人类细胞图谱联盟联合创始人、剑桥大学干细胞医学教授

## 最先进的细胞类型预测与变异召回

AlphaGenome 2 在预测特定细胞中的基因调控方面明显更强，可帮助研究者精确定位与疾病相关的变异。

- **更强的细胞类型特异性。** 在训练数据之外的基因组区域上，AlphaGenome 2 对组织内各细胞类型之间基因表达差异的解释力显著更高——能够追踪基因表达的连续变化，例如人类造血干细胞成熟为红细胞和各免疫谱系的过程。
- **更强的变异效应预测。** 在 TenK10K 数据集（一个涵盖 28 种初级免疫细胞类型的大型单细胞图谱）上，与在单细胞数据上微调的初代 AlphaGenome 及其他专用工具相比，AlphaGenome 2 可靠地识别出的因果变异（30% 对 16%）和带方向的基因效应（43% 对 23%）数量都接近原来的两倍。这种精度有助于研究者找到被忽视的候选变异，获得新发现。
- **精确定位疾病相关变异。** 最近一项[里程碑式研究](https://www.nature.com/articles/s41586-024-07501-1)表明，一个位于远端调控开关中的变异，通过在肠道免疫细胞（巨噬细胞）中过度激活 *ETS2* 基因来驱动炎症性肠病（IBD）。AlphaGenome 2 对肠道中多种免疫细胞类型做出预测，用计算方法重现了这一发现。它找出了这个因果变异，并表明它选择性地增强了 *ETS2* 基因在肠道巨噬细胞中的表达，而其他细胞类型和基因基本不受影响。

![三张热图比较了实测基因表达与 AlphaGenome 2、AlphaGenome 1 的预测。每张热图显示七个基因在九种造血细胞类型中的 Z 分数标准化表达水平，从红系细胞（顶部）到 B 细胞（底部），蓝到红的色阶表示从低到高的表达。](https://lh3.googleusercontent.com/GlrX7yqP50KbOCbZdDJv_HKbpkebQ8TzvNJEDwETeqPFEw6TYw6VYaGx55CNxggP7z8N3IgXzbRTPDe5Mrho_pUZot5fcdb7-ln-cj3q708Jc_bBsA=w1440)![三张热图比较了实测基因表达与 AlphaGenome 2、AlphaGenome 1 的预测。每张热图显示七个基因在九种造血细胞类型中的 Z 分数标准化表达水平，从红系细胞（顶部）到 B 细胞（底部），蓝到红的色阶表示从低到高的表达。](https://lh3.googleusercontent.com/av8Wtz_NpjG1MU-g8YYjIcvZkurqVzH8Hhs8XF01H1-EX4gF89ywla3WIGapEq7RyCHWOZFC4v258eNbt4PfwHzE22DQum0FQxigCEnCReYRghCWeA=w1440)

**AlphaGenome 2 的预测更接近实测的基因表达。** 这是一张红细胞成熟过程（即造血）的基因表达热图，依次显示按行标准化（Z 分数）的实测结果（左）、AG2 的预测（中）以及在单细胞数据上微调的 AG1 的预测（右）。在每张热图中，横轴为不同基因，纵轴为造血分化过程中的各个连续阶段。

## 无需重新训练即可分析新的细胞类型和状态

AlphaGenome 2 还能泛化到全新的单细胞实验，而无需重新训练。科学家只需上传几十个细胞的单细胞 RNA 测序（RNA-seq）基因活性快照；这些基因活性随后被压缩成一种细胞状态表示，再用于把模型条件化到未见过的状态上。AlphaGenome 2 的表现可以媲美甚至超过直接在这些数据集上训练或微调的模型。

这使 AlphaGenome 2 能够预测新细胞状态下的变异效应和基因调控，比如由疾病或疫苗接种引起的细胞状态。例如，给定一项 COVID-19 mRNA 疫苗研究中未见过的单细胞数据，AlphaGenome 2 区分出了被疫苗激活的免疫 T 细胞与处于静息状态的 T 细胞。它还揭示出，一个与重症 COVID-19 相关的变异在细胞处于这种激活状态时对基因活动的破坏更强——而这种效应在未激活的细胞中会被遗漏。

## 连接人类遗传学与单细胞生物学

更好地理解疾病的一种方式，是把人类遗传学与细胞生物学联系起来。建立这种联系的一个重要环节，是把全基因组关联研究（GWAS）中发现的上千个与性状和疾病相关的变异，与不断扩充的人体单细胞图谱对应起来。

为了帮助研究者无需自己运行大规模计算就能建立这些联系，我们针对数百种人类细胞和组织条件，预先计算了 AlphaGenome 2 对性状相关变异的预测，应对了两大挑战：

- **在真实的人类细胞类型中绘制增强子—基因连接：** 许多与疾病相关的变异位于被称为增强子的远端调控开关中，使其效应难以追溯。由于实验性 CRISPR 筛选大多使用稳定的实验室培养细胞系，科学家往往缺少人体内特定细胞的这类接线图。AlphaGenome 2 把增强子—基因映射扩展到了原代人类细胞类型——比如为神经元提供支持和保护的大脑星形胶质细胞——帮助研究者在疾病发生的具体细胞中，把调控变异与其目标基因联系起来。
- **精确定位 GWAS 中的因果变异及其发挥作用的细胞：** 全基因组关联研究标示出与疾病相关的大段 DNA 区域，但研究者并不总能随之以高置信度找到确切的因果变异、目标基因和细胞类型。在从身高到 2 型糖尿病等一系列复杂性状上，AlphaGenome 2 预先计算的变异分数有助于精确定位最有可能参与其中的具体变异和细胞类型。在有把握的情况下，模型还能准确预测一个变异是调高还是调低某个基因的活性——这是理解该基因如何促成疾病的关键线索。

> 人类遗传学是药物发现中最强大的工具之一。GWAS 是其中的核心，但要从关联信号推进到药物项目所需要的东西却很困难。DNA 序列预测模型是帮助弥合这一鸿沟的重要工具，而 AlphaGenome 2 代表了该领域一次令人瞩目的进展。我们期待把它纳入我们的 Mystra 平台。
>
> — **Peter Donnelly**，Genomics Limited 首席执行官

## 与科学界一起展望未来

随着科学家在单细胞水平上绘制更多的人体图谱，AI 模型将继续变得更强大。通过持续的合作——包括与韦尔科姆基金会桑格研究所（Wellcome Sanger Institute）研究者的合作——我们正在努力刻画更广泛的人类细胞类型、发育谱系和受扰动的细胞状态。我们期待看到各界研究者如何使用 AlphaGenome 2 及其改进的细胞类型特异性预测，揭示遗传变异如何在各种细胞中发挥作用，以及这能让我们对基础生物学和疾病有什么新的认识。

AlphaGenome 2 以及用于表达条件化的交互式 Colab 教程，今天起可通过 AlphaGenome API 用于非商业研究，并以非公开预览版用于商业研究。此外，我们很快将在我们的智能体开发平台 Google Antigravity 中发布 AlphaGenome 2 技能。像 AlphaGenome 2 这样的专用模型，与 Antigravity 中 Gemini 4 这样强大的智能体科学工具相结合，将帮助科学家加快研究、做出新发现。

[阅读论文](https://www.biorxiv.org/content/10.64898/2026.11.11.765857)[使用 AlphaGenome 2 API](https://www.alphagenomedocs.com/)[加入社区论坛](https://www.alphagenomecommunity.com/)[表达商业使用意向](https://docs.google.com/forms/d/e/1FAIpQLSc6zpYTeQT8tXiew-9raMaHAVPPGj1ugPSOcsn82tDavV7sHw/viewform)

我们衷心感谢受信任测试者社区对 AlphaGenome 2 的反馈，也感谢众多帮助创建其训练数据集的个人和研究者。我们很乐意重点介绍值得社区借鉴的有趣 AlphaGenome 2 用例。请在 11 月 30 日前通过这个[表单](https://forms.gle/ftBfHGH7NUrCZEjN6)与我们联系；入选的项目可能有资格获得额外的配额和额度。我们也希望在社区意见的指引下规划未来的路线图，请在我们的[社区论坛](https://www.alphagenomecommunity.com/)分享你的反馈和想法。

*请注意，AlphaGenome 和 AlphaGenome 2 仅供研究使用，尚未经过验证，也未获准用于临床或诊断目的。*

## 致谢

核心研究工作得以完成，要感谢 Adam Gayoso、Anne Mottram、Alexander Karollus、Guido Novati、Pavol Drotár、John Reid、Laetitia Meng-Papaxanthos、Adam Kosiorek、Eirini Arvaniti、Vincent Dutordoir、Soham De、Tom Ward、Lai Hong Wong、Matteo Perino、Kyle Taylor、Jun Cheng、Natasha Latysheva、Joshua Pan、Dhavanthi Hariharan、Clare Bycroft、Lauren Nicolaisen、Demis Hassabis、Pushmeet Kohli 和 Žiga Avsec 的贡献。

我们要感谢以下人士的支持和反馈，包括 Gabriella Stanton、Charlie Taylor、Raina Thomas、Lucas Tenório、Antonio García、Joseph Powell、Angli Xue、Trygve Bakken、Nelson Johansen、Junyue Cao、Ziyu Lu、Jacob Hepkema、Leopold Parts、Irina Voineagu、Souradeep Basu、Michal Zielinski、Jeff Cao、Ioannis Sarropoulos、Sarah Teichmann、Amanda Stafford、Eliseo Papa。

最后，我们要感谢 Evie Gray、Adriana Fernandez Lara、Alex Wilkins、Danielle Breen、Dimple Vijaykumar、Muinat Abdul、Chris Kwaku-Abdullahi、Kathryn Seager、Ryan Smith、Ross West 和 Gaby Pearl 在传播这项工作方面的专业支持。
