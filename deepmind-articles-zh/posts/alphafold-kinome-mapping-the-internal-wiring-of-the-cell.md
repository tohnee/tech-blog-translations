---
title: "AlphaFold Kinome：绘制细胞内部的“接线图”"
title_en: "AlphaFold Kinome: Mapping the internal wiring of the cell"
source: https://deepmind.google/blog/alphafold-kinome-mapping-the-internal-wiring-of-the-cell/
site: deepmind
date: 2026-12-10
crawled: 2026-12-21
translated: 2026-12-21
---

# AlphaFold Kinome：绘制细胞内部的“接线图”

> 原文：[AlphaFold Kinome: Mapping the internal wiring of the cell](https://deepmind.google/blog/alphafold-kinome-mapping-the-internal-wiring-of-the-cell/) · Google DeepMind

我们的新模型能够预测激酶如何开启和关闭蛋白质以协调细胞决策，有助于加深我们对疾病的理解

今天，我们推出 AlphaFold Kinome——我们新的分子生物学模型，它揭示了生命的细胞信息传递网络。生物学的根本挑战之一，是弄清细胞如何解读并响应不断变化的外部条件（如温度或食物匮乏）和内部信号（如细胞应激与 DNA 损伤）。AlphaFold Kinome 构建在 [AlphaFold 3](https://blog.google/innovation-and-ai/products/google-deepmind-isomorphic-alphafold-3-ai-model/) 之上，可以预测细胞的信号传导酶——称为激酶，统称为激酶组（kinome）——如何扳动协调细胞反应的分子开关，帮助我们更好地理解细胞如何运作，以及癌症等疾病的机理。

我们与 EMBL 的欧洲分子生物学实验室欧洲生物信息学研究所（[EMBL-EBI](https://www.ebi.ac.uk/)）合作，在 [AlphaFold 数据库](https://alphafold.ebi.ac.uk/)中发布了覆盖六个物种——人类和五种模式生物——的超过 1.5 亿条激酶信号预测，同时推出的还有面向 [Google Antigravity](https://antigravity.google/use-cases/science/) 的 AlphaFold Kinome 科学技能（Science Skill）。

## 通过蛋白质结构解码细胞信号

激酶通过在特定位点附加化学磷酸基标签来作用于目标蛋白。目前，要确切证实是哪种激酶修饰了某个蛋白质，需要进行复杂且耗时的湿实验室测定。还有一条更快的近似途径：逐个考察激酶，用被称为肽的短蛋白质片段对其进行测试，据此预测激酶与蛋白质的相互作用。

然而，即使是这种短肽筛选方法也很费时且成本高昂，而且无法完整体现全长蛋白质在三维空间中如何折叠、如何相遇。AlphaFold 这样的 AI 模型已经能够准确预测蛋白质的三维结构，但这些预测并不能显示蛋白质在活体生物中如何发生瞬时的相互作用。

因此，在各物种已知的蛋白质磷酸化位点中，超过 95% 的位点科学家仍不知道是哪种激酶扳动了开关。没有这张细胞“接线图”，我们就无法追踪细胞如何协调复杂决策——例如何时生长、分裂或修复 DNA 损伤——也无法理解错误的信号传导如何驱动癌症等疾病。

借助 AlphaFold Kinome，我们现在可以开始绘制细胞的接线图，预测激酶在各物种中如何调控蛋白质，并为每一次短暂的激酶相互作用给出置信度分数，从静态结构迈向网络生物学。为此，该模型利用 AlphaFold 3，在三维空间中对激酶、全长目标蛋白以及必需的化学辅因子一并建模。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![ 你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

**AlphaFold Kinome 预测这张接线图中缺失的连接，其中大部分至今未知。** 细胞通过一条条激酶链传递信号（如生长提示或 DNA 损伤），由激酶开启或关闭目标蛋白。

由于该模型把多个组分视为三维空间中一个相互作用的整体，它能够捕捉到肽筛选遗漏的物理效应，包括激酶与蛋白质底物之间远距离的对接相互作用。

为了在实验数据最丰富的地方检验模型，我们在未见的人类位点上，针对全部 372 种有活性的人类丝氨酸/苏氨酸激酶——它们贡献了细胞中超过 90% 的磷酸基标签——对模型进行了评估。AlphaFold Kinome 的表现优于湿实验室肽筛选和领先的基于序列的模型。

## 科学家可以信赖的先进预测

单个蛋白质目标位点可能受一种或多种激酶调控。对每个位点，AlphaFold Kinome 会把所有候选激酶按可能性从高到低排序。我们测量了排名最高的已知激酶在这些排序中出现的位置，发现在受测位点上，已知激酶通常出现在前 12 个预测之中，而湿实验室肽筛选对应的数字是前 33。这可以让生物学家需要测试的典型候选名单缩短近三分之二。

不过，并非每个位点的可预测性都相同。对某些位点而言，正确的激酶排在名单最前面；而另一些则难判断得多。与 AlphaFold 数据库十分相似，AlphaFold Kinome 在给出排序的同时附上两个分数，帮助生物学家判断模型何时对预测有把握、何时应当谨慎：

- **成对相互作用概率**（Pairwise interaction probability）：为每种激酶与给定目标位点的匹配强度打分。
- **位点可信度分数**（Site trust score）：估计在某个蛋白质位点最可能的 10 种激酶中有多少个真正的激酶伙伴，并将其归入从“极低”到“极高”的五个等级。位点可信度分数越高，对模型预测的置信度也越高。

在模型可信度的前四个等级中，包含了已编目的人类蛋白质位点中的大约 80%。在人类“极高”可信度等级中，真实激酶的中位排名为第 5 位，接近真实情况（ground truth）的准确度。

这些置信度分数让研究者可以确定优先在实验室测试哪些激酶—目标配对。重要的是，对于可信度“极低”的位点，可信度等级会把这些预测标记为应予弃权（abstention），而不是促使科学家去依赖一个不可靠的猜测。在人类的质谱测量数据中，低可信度分数与噪声较大的实验室检测结果相关，因此弃权还能保护科学家，使其不至于去追逐实验假象和较弱的预测。

#### AlphaFold Kinome 优于湿实验室肽筛选、基于序列的模型和通用的 AlphaFold 3，并给出有置信度支撑的激酶排序

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![ 你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

对受测位点，AlphaFold Kinome 平均能把一种已知激酶排在 372 个候选中的前 12 名。数值越低越好。

![折线图显示模型准确率随位点可信度分数提高而提升：真实激酶排名（MTKR，蓝色）从 50 降至 5，而 Acc@10（橙色）从 20% 升至 80%。](https://lh3.googleusercontent.com/UtBh_xvDmIZi37gYPlwYervc9_MdDohTpdvtw1CP85gPC4FFizyBdDupF6wWCfNkKKSHQsMjS9l06oEI5Zt2wf1lw8--mHekhuK83bw4NK6XI9MN_Q=w1440)![双轴折线图，纵轴为“准确率”，横轴为“位点可信度分数”（从“极低”到“极高”分级）。蓝线表示“真实激酶排名（MTKR）”，随可信度分数提高从约 60 降至 5，并用带标注的菱形高亮（50、31、17、8 和 5）。黄线表示“Acc@10（%）”，从 20% 升至 80%。底部的彩色密度图显示了各等级中可信度分数的分布。](https://lh3.googleusercontent.com/m1dyoSoG_dIHR99lec_swaQ3kFCntHWxPGpcU7IS2tCSN9ATAdSb04uat0k3sWiSxAoN4qJe0udIB1-i3d-YmHKUPEJRz6wD8ID9ZFwfdO1XpOMZYQ=w1440)

AlphaFold Kinome 会给自己的置信度打分。可信度越高，它的预测越好；而对可信度最低的位点，它会加以标记，而不是硬猜。

## 重建跨越 10 亿多年演化的信号通路

全激酶组规模的肽筛选资源消耗很大，因此历来偏向人类和小鼠的激酶。这意味着其他物种的信号传导图几乎不存在。尽管 AlphaFold Kinome 仅使用人类和小鼠的数据训练，但它学到的是激酶如何识别其目标的、共通的三维物理规律，因此能够预测它从未见过的物种中的信号传导。

为了展示这种泛化能力，我们用该模型预测了裂殖酵母 *Schizosaccharomyces pombe* 中的信号传导。这种生物在 10 亿多年前就与哺乳动物分化，我们与它的蛋白质序列相似性很低。

在没有任何酵母训练样本的情况下，AlphaFold Kinome 的表现优于肽筛选预测：在全部 109 种有活性的酵母激酶中，它把真实激酶排在中位第 4 名，并且在可信位点上的表现接近真实情况。这样的准确度足以从头复原酵母的经典信号通路，并发现一条保守且必不可少的细胞分裂通路中缺失的连接。

为了在活细胞中检验这些预测，我们与[弗朗西斯·克里克研究所](https://www.crick.ac.uk/) Paul Nurse 爵士的实验室合作，他们对活体裂殖酵母进行了工程改造，使一种必不可少的细胞分裂激酶 Ark1 可以按需被快速关闭。在关闭 Ark1 后的几分钟内，我们新预测的目标蛋白就失去了它们的磷酸基标签。这些活细胞实验证实，先前未与 Ark1 建立关联、参与染色体分离和核内 RNA 加工的目标蛋白会迅速失去磷酸基标签，这表明 Ark1 在细胞分裂过程中发挥着更广泛的作用，也说明 AlphaFold Kinome 能够帮助研究者发现新的生物学知识。

![示意图展示了按生物学过程（如应激反应、营养感知和有丝分裂进入）分组的六个蛋白质激酶—底物相互作用网络。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/8OMimMmfNd7QYbTl/af-kinome__figure-03__light.svg)![示意图展示了按生物学过程（如应激反应、营养感知和有丝分裂进入）分组的六个蛋白质激酶—底物相互作用网络。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/ZeTFReoK5nEC6SXB/af-kinome__figure-03__dark.svg)

**在活细胞中检验 AlphaFold Kinome 的预测** AlphaFold Kinome 以零样本方式复原了酵母的经典信号通路。虚线箭头表示此前未被注释的连接，其中包括经活细胞实验印证的细胞分裂激酶 Ark1 的新预测目标。

## 在六个物种中解锁新的生物学知识

为了让这些预测广泛可用、惠及各地科学家，我们在 [AlphaFold 数据库](https://alphafold.ebi.ac.uk/)中发布了预先计算好的 AlphaFold Kinome 预测结果，覆盖人类和五种模式生物——小鼠、果蝇、线虫、芽殖酵母和裂殖酵母——供非商业研究免费使用。

在数据库中，任何相关三维蛋白质结构上的磷酸基标签位点，现在都附有一份经过排序、带有置信度分数的候选激酶名单，以帮助从头绘制信号通路。

三维化学告诉我们一种激酶能否修饰某个目标，但在活细胞内，两种蛋白质还必须在正确的组织、正确的区室和正确的时刻相遇。在 Google Antigravity 中使用我们的 AlphaFold Kinome 技能，有助于把分子尺度之间的生物学联系起来：可解释的 AI 智能体把我们的三维预测与细胞表达和定位数据结合起来，并配合 [AlphaGenome](https://deepmind.google/blog/alphagenome-ai-for-better-understanding-the-genome/) 等互补模型一起使用。

例如，我们让 Antigravity 中的一个 Gemini 智能体把 AlphaFold Kinome 与公开的癌症数据集结合起来，追踪抑癌基因中的突变如何经由激酶信号传导关联到一个代谢调控因子。它复原了一条在生物学上已被确立的通路，而这条通路中的激酶连接很容易被肽筛选模型漏掉，这展示了研究者如何从一个癌症突变快速得出一个具体、可检验的信号传导假设。

## 解码细胞

AlphaFold Kinome 能够考察其所建模的全部激酶的完整预测概率集合，这使细胞信号传导成为一个在演化尺度上可以用计算方法处理的研究领域，也意味着我们能更好地理解一个复杂的细胞如何运作。

把基因组、静态三维结构和动态信号网络联系起来，也让生物学向虚拟细胞更进一步：那是一个预测性的模型，描述数千种分子如何作为一个整合的生命系统协同工作。

我们期待看到研究者如何利用 AlphaFold 数据库的这些新增内容，绘制尚未被描绘的通路，把数月的筛选变成数天的定向实验，并加深我们对健康、农业和疾病中生命的理解。

## 进一步了解 AlphaFold Kinome

- [在 EMBL-EBI 的 AlphaFold 数据库中探索 AlphaFold Kinome 预测](https://alphafold.ebi.ac.uk/)
- [阅读我们的预印本](https://storage.googleapis.com/deepmind-media/DeepMind.com/Blog/alphafold-kinome-mapping-the-internal-wiring-of-the-cell/Structure-based%20prediction%20of%20kinase%20signalling%20across%20evolution.pdf)
- 在 [Google Antigravity](https://antigravity.google/use-cases/science/) 上探索 AlphaFold Kinome 技能

[阅读论文](https://www.biorxiv.org/content/10.64898/2026.12.10.772706v1)[探索 AlphaFold Kinome 预测](https://alphafold.ebi.ac.uk/)[在 Google Antigravity 的结构生物学插件中探索 AlphaFold Kinome 技能](https://antigravity.google/use-cases/science/)

## 致谢

核心研究工作由 Souradeep Basu、Michal Zielinski 和 Yannis Assael 完成，弗朗西斯·克里克研究所的 Joseph Curran 与 Paul Nurse 爵士参与合作；Anne Mottram、Natasha Latysheva、Josh Abramson、Nigel Leung、Zoi Tsangalidou、Charlie Taylor、Sebastian Nowozin、Lindsay Willmore、Andrew Cowie、Akvilė Žemgulytė、John Jumper、Demis Hassabis 和 Pushmeet Kohli 提供了贡献和指导，Google DeepMind 与 Isomorphic Labs 的各位同事也给予了更广泛的支持。

我们感谢弗朗西斯·克里克研究所质谱与蛋白质组学科学技术平台提供的实验支持，并感谢 EMBL-EBI 的 Sameer Velankar、Jen Fleming 以及 AlphaFold 数据库、PDBe 和 UniProt 团队整合并托管这些激酶组预测。

我们还要感谢 Žiga Avsec、Adam Gayoso、Ali Cowen-Rivers、Agata Laydon、Joshua Pan、Matteo Perino、Alexander Karollus、Kyle Taylor、Augustin Žídek、James Spencer、Jacob Kelly、Jean-Baptiste Lespiau、Sebastian Bodenstein、Sukhdeep Singh、Abi Ramanan、Uchechi Okereke、Francesca Pietra、Rebecca Cripps、Risha Patel 和 Elisa Wong 的支持、工程贡献和反馈。

最后，我们感谢 Adriana Fernandez Lara、Alex Wilkins、Chris Kwaku-Abdullahi、Danielle Breen、Dimple Vijaykumar、Evie Gray、Kathryn Seager 和 Muinat Abdul 在传播这项工作方面的专业支持。
