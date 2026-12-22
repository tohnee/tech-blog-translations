---
title: "Gemini 4 如何帮助科学家加速研究"
title_en: "How Gemini 4 is helping scientists accelerate their research"
source: https://blog.google/innovation-and-ai/models-and-research/google-deepmind/gemini-4-accelerating-science/
site: deepmind
date: 2026-12-15
authors: Google DeepMind Science team
crawled: 2026-12-22
translated: 2026-12-22
---

# Gemini 4 如何帮助科学家加速研究

> 原文：[How Gemini 4 is helping scientists accelerate their research](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/gemini-4-accelerating-science/) · Google DeepMind

科学进步长期以来都依赖研究者手中的工具。我们的目标很简单：通过我们的 AI 智能体平台 Google Antigravity 中的 Gemini 模型赋能科学家，去攻克世界上最重要的科学挑战，造福人类。

最先利用智能体化工作流的研究者来自计算领域，编码智能体在那里编写分析脚本并运行模拟。如今，生物学、化学和材料科学等领域的研究者也在与智能体协作以加速发现。

我们将分享科学家在 [Antigravity](https://antigravity.google/use-cases/science/) 中使用 Gemini 模型的新案例研究，涵盖量子计算、开源模拟软件，以及蛋白质结构预测、工程与设计；同时介绍世界各地的研究者——包括我们免费访问试点中超过 10,000 名研究者——如何使用这些工具。

科学的信任建立在可验证的证据之上，智能体化 AI 不会改变这一点。我们与领域专家和开源维护者并肩工作，并将结果锚定于形式化证明、已合并进上游的代码、基准测试，以及至关重要的湿实验室验证。

## 回答量子物理学中一个数十年的老问题

传统硬盘以被动方式保护数据：数万亿个相邻原子通过磁性锁定在一起，使文件在断电数年后依然完好。量子比特（qubit）则脆弱得多，这正是当今量子计算机围绕主动纠错来设计的原因。

自 20 世纪 90 年代以来，物理学家已经证明被动量子存储在四维空间中数学上可能，但在我们生活的三维空间中不行。今年早些时候，研究人员设计出了一种在临界温度以下能抵御热噪声——热量导致的随机扰动——的三维模型。但要在物理上成立，被动存储还必须能扛住微小缺陷。斯坦福物理学家、Google DeepMind 访问研究员 Patrick Hayden 教授在 Antigravity 中与 Gemini 协作，确立了能够同时抵御两者的一族显式三维局域量子模型，并在 Lean 4 中对证明做了形式化验证。这一成果在同行评审前以[预印本](https://arxiv.org/pdf/2611.21749)形式分享，首次表明[三维被动量子存储](https://github.com/pmhayden/passive-quantum-memory)在数学上是可能的。

## 改进 AlphaFold 的蛋白质结构预测

[AlphaFold](https://deepmind.google/science/alphafold/) 革新了三维蛋白质结构预测，但许多情形仍然难以准确预测。最困难的情形往往是稀有或演化迅速、已知演化近亲极少的蛋白质，或者由许多蛋白质拼接而成的大型组装体。

[CASP17](https://predictioncenter.org/casp17/index.cgi) 是 2026 年度的蛋白质结构预测竞赛。在 11 月底结果和真实结构公布之前，我们在具有挑战性的 CASP17 靶标上运行了一个自主的 Gemini 智能体集群。AlphaFold 模型需要演化相关序列作为输入，而 Gemini 为每个靶标采用了定制的方法来生成这些序列。例如，它在未注释数据集中挖掘远缘演化亲属，过滤掉无关序列，并利用演化推理来配对同一基因组中邻近基因的共同演化序列。

在 15 个已公布实验结构的 CASP17 靶标上，Gemini 将使用 AlphaFold 3 时的平均三维精度（TM-score）从 0.66 提升到 0.84，把达到近实验精度（TM-score ≥ 0.90）的靶标数量从 5 个翻倍到 10 个。另外，对于一个让基线 AlphaFold 3 折叠出扭曲、开口形态的 17 亚基环，Gemini 指挥 AlphaFold 3 折叠出一段高置信度的 4 亚基片段，并利用其几何结构组装出一个闭合、无冲突（clash-free）的环，预测置信度大幅提高。

这种智能体化工作流适合特定的高难度情形，我们正在分享更多细节，供研究者复现和拓展。

[阅读完整报告](https://antigravity.google/blog/gemini-extends-protein-structure-prediction/)。

H2423——流行株 C. difficile R20291 的表面被膜

## 工程化酶——从工业反应到 Rubisco

酶是充当分子催化剂的蛋白质，支撑着生命必需的化学过程。它们也广泛用于工业场景，例如药品制造和食品生产。设计或改进酶始终是生物学最严峻的考验之一。地球上含量最丰富的酶是 Rubisco，这种植物体内的酶把空气中的二氧化碳转化为地球上几乎全部生物质。由于 Rubisco 演化于几乎不含氧的远古大气，它在今天富氧的空气中举步维艰：反应缓慢，还会混淆氧气和二氧化碳，这限制了作物能产出的食物数量。

我们在 Antigravity 中与 Gemini 模型协作，围绕三种复杂度递增的反应设计并实验测试了 800 多种酶。我们尝试了多种多样的方法：让 Gemini 运用生化推理为现有酶提议局部编辑；让它使用基于蛋白质序列的工具进行更大规模的改动；或者提供生成式蛋白质设计模型来制造全新的蛋白质。

- **在标准酯酶反应上测试：** 从一个现有酶出发，Gemini 生成了 30 个带定向编辑的设计；全部保持活性，速度最高提升 1.6 倍。步子再大一些，Gemini 无论独立工作还是与蛋白质语言模型（pLM）配合，都生成了与任何天然近亲相差 90 多个突变的可工作酶。最后，在给定既往数据的情况下，Gemini 学到了更好的筛选指标，产出了已知最快的完全从头（de novo）设计的丝氨酸酯酶。
- **分解有毒塑料添加剂 [DEHP](https://en.wikipedia.org/wiki/Bis(2-ethylhexyl)_phthalate)：** 在带有多个突变的 DEHP 降解酶工程变体中，Gemini 让 92% 保持活性（可溶蛋白产量最高提升 2.6 倍，密码子优化可能也有贡献）。面对令人困惑的数据，Gemini 找出了湿实验方案的改进点，把测量噪声降低了六倍。
- **细菌 Rubisco 的第一步：** 我们设计了来自细菌 *R. rubrum* 的 Rubisco 改造版本——它的效率不如植物版本，但在实验室里更易处理。总体上，约 300 个设计中大约三分之一转化二氧化碳的速度超过了天然酶（最快快 1.37 倍），初步测量提示特异性得以保持。这些只是针对细菌 Rubisco 而非复杂得多的植物版本的早期步骤——要取得作物产量突破，还需要多个领域的大量后续研究。

[阅读完整报告](https://antigravity.google/blog/exploring-enzyme-sequence-structure-space-with-gemini/)。

与 Gemini 一同遨游酶的序列–结构空间。A，三种酶设计方法：通过局部编辑攀登邻近峰值（绿色）、借助蛋白质语言模型跃迁序列空间（橙色）、生成从头折叠（蓝色）。B，在所有三种方法中与 Gemini 协作。C，我们研究了三个尺寸和复杂度递增的目标酶：模型酯酶（25 kDa）、降解有毒污染物的 DEHP 酯酶（34 kDa）和细菌 Rubisco（103 kDa）。彩色圆点表示每个目标所用的方法。

![标注 A、B、C 的示意图，展示用 Gemini 4 在不同复杂度下进行蛋白质设计。面板 A 展示序列–结构空间与期望性质的三维地形图。面板 B 比较三种方法——局部编辑（局部序列改动）、蛋白质语言模型（全局序列改动）和从头折叠（全新序列）——并展示其结构表示。面板 C 列出复杂度递增的三个例子：模型酯酶、DEHP 酯酶和细菌 Rubisco。](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-4-accelerating-science-bl.width-1200.format-webp.webp)

## 加速开源科学模拟

我们与维护者并肩，在 Antigravity 中使用 Gemini 模型，将被引用最多的 10 款开源模拟引擎中的 9 款提速。这类软件是现代计算科学安静而共享的地基，用途从测试新药和新材料到模拟天气、气候和水系统。此类模拟器每年被超过 37,000 篇论文引用，估计每年消耗数百亿个超算 CPU 核心小时。然而它们中的大多数由小型科学家团队在自身研究之余维护数十年，几乎没时间做速度调优。

为了让这些团队便于采纳我们的贡献，我们把每一项提速打包成紧凑的补丁，确保通过完整回归测试套件并合并进上游。目前，八个软件包家族（[CP2K](https://github.com/cp2k/cp2k)、[xTB](https://github.com/grimme-lab/xtb)/[tblite](https://github.com/tblite/tblite)、[APBS](https://github.com/Electrostatics/apbs)/[PDB2PQR](https://github.com/Electrostatics/pdb2pqr)、[AutoDock Vina](https://github.com/forlilab/AutoDock-Vina)、[LAMMPS](https://github.com/lammps/lammps)、[GROMACS](https://gitlab.com/gromacs/gromacs)、[SWAT+](https://github.com/swat-model/swatplus) 和 [CESM®](https://github.com/ESCOMP/CESM)）已合并 63 个 pull request，更多补丁（包括 [WRF®](https://github.com/wrf-model/WRF/) 的）正在评审中。在代表性工作流上，运行时间平均最多缩短 54%，个别情形最多缩短 96%。如果所有这些工作都被合并并采用，我们估计相当于新增一台全年满负荷运行的中型国家超算——每年额外带来数十亿个 CPU 核心小时的研究容量。

更快的工具不只是省下算力，还拓展了一个实验室能提出的问题范围。标准 xTB 工作流的耗时平均缩短 44%，把两周的构象搜索压缩到大约一周，实验室从而可以检索更大的化学库、升级到更高精度的方法，或为训练 ML 模型生成更大的数据集。

我们还向科学开源维护者提供了在 Antigravity 中使用 Gemini 的权限，让他们能直接处理更大的工程项目——从并行化 [SWAT+](https://github.com/swat-model/swatplus) 中的全球流域模拟，到把 [RASPA3](https://github.com/iRASPA/RASPA3) 中能量网格计算的速度提升一倍。

[阅读完整报告](https://antigravity.google/blog/accelerating-simulation-engines-with-gemini/)。

![一张题为「开源模拟软件节省的时间」的水平条形图，展示九个软件包节省时间的平均与最大百分比。](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-4-accelerating-science-bl.width-1200.format-webp_hksBbW7.webp)

## 如今科学家如何在 Antigravity 中使用 Gemini

今年 10 月，伴随 Gemini 4 的发布，我们开放了一项试点，在 Antigravity 中以最高使用档位免费提供最新 Gemini 模型的访问权限。申请已达到约 50,000 份，我们已让超过 10,000 名学术界和非营利研究者加入进来，他们来自 100 多个国家和地区、1,800 多家机构，涵盖从早期科研人员到理论、计算、临床研究和湿实验室领域的项目负责人（PI）。

研究者已经让 Antigravity 中的 Gemini 干起活来：

我们正在探索扩大可用性的方式。如需加入免费访问候补名单，请[在此申请](https://forms.gle/WvmBbPvRbpKG1BPn9)。

## 展望未来：智能体时代的科学

研究者已经用 Gemini 模型和 Antigravity 做出的成果令我们备受鼓舞。这些结果，以及越来越多把 AI 智能体引入实验室的科学家，标志着发现的新纪元。

如何构建这些工具与其能力同样重要，因此我们有三个优先事项。第一，赋能科学家。我们的使命是为研究者配备更好的仪器，消除日常摩擦，提高每位研究者所能完成的科学上限，让他们去追求更多——也更宏大——的问题。第二，为信任而设计。为科学构建的工具必须经得起科学怀疑——展示工作过程、产出可评审的代码和可验证的证明，让主张立足于证据。第三，与社区负责任地共建。任何一个机构都不能也不应独占下一个科学进步的时代。把 Antigravity 中的 Gemini 模型带给更多研究者，须与强有力的防护措施、清晰的内容溯源和负责任的数据管理同行。

这是科学令人兴奋的时刻，也是一个转型时期，对研究如何开展、验证和共享提出了关键问题。我们中许多构建这些模型和工具的人本身就是科学家，我们知道要把这件事做好，需要谦逊、严谨和紧密协作。我们致力于与全球研究社区一道审慎地驾驭这一转变，走向那些能加深我们对世界的理解、改善人们生活的发现。

在 [Google Antigravity](https://antigravity.google/use-cases/science) 中探索科学工作流。
