---
title: "Google Antigravity 上的智能体化化学信息学"
title_en: "Agentic cheminformatics with Google Antigravity"
source: https://deepmind.google/blog/agentic-cheminformatics-with-google-antigravity/
site: deepmind
date: 2026-11-03
authors: Zoi Tsangalidou, Ruijie (Kelly) Zhang, Sukhdeep Singh, Michael V. LeVine
crawled: 2026-12-22
translated: 2026-12-22
---

# Google Antigravity 上的智能体化化学信息学

> 原文：[Agentic cheminformatics with Google Antigravity](https://deepmind.google/blog/agentic-cheminformatics-with-google-antigravity/) · Google DeepMind

设计新药需要从图表、插图和文献中整理复杂数据、训练预测模型，并提出可供合成的候选分子——这样一轮工作流通常需要数天时间。

本文将展示配备了我们全新化学信息学技能（Cheminformatics Skills）的 [Google Antigravity](https://antigravity.google/use-cases/science) 如何加速药物发现工作流。以真实世界的肺癌治疗药物为例，一个智能体在短短一小时内检索数千个化合物、完成匹配分子对分析，并提出带有合成路线的新颖刚性化大环分子。

化学是科学界最丰富的公共记录之一*——*数百万个结构散布于期刊论文和供应商目录之中。它提供了一种通用表示，把物理学和数学与生命科学、环境科学联系起来。分子及其转化无处不在，塑造着日常世界。

尽管化学信息学已取得数十年的进展，化学家仍要花太多时间与数据搏斗。这一过程之所以复杂，是因为分子有多种表示方式：从文本描述到图像再到数据结构。同一个分子可以以 [IUPAC](https://en.wikipedia.org/wiki/IUPAC_nomenclature_of_organic_chemistry) 名称出现在论文中、以 [Markush 结构](https://en.wikipedia.org/wiki/Markush_structure)出现在专利中，或以结构数据文件（SDF）出现在目录中。先进的化学信息学系统必须能够统一这些来源，并处理其中可能出错的各种情况。这项任务容不得半点差错——改动一个原子或一根化学键，你描述的就是另一种化合物，可能让一个有前景的抑制剂或催化剂完全失活。

为了让科学家专注于假说而非数据整理，我们为 [Google Antigravity](https://antigravity.google/use-cases/science) 构建了一套**化学信息学技能（Cheminformatics Skills）**，把这个界面变成一个协作科学工作台，让计算化学家和实验台化学家都能完整使用本地工具。

这些技能还形成了一种分工：底层语言模型负责工作流编排、数据库导航和科学推理，而确定性的化学工具负责执行分子计算。这些技能以 [RDKit](https://www.rdkit.org/) 为基础——这个开源化学信息学基础工具包由全球贡献者社区历经二十余年开发——并配有连接 [ChEMBL](https://www.ebi.ac.uk/chembl/) 和 [PubChem](https://pubchem.ncbi.nlm.nih.gov/) 精选资源的接口，将领域最佳实践直接编入智能体的工作流。

## 让松软的分子刚性化

在这篇技术走读中，我们重点介绍一种提升药物效价的经典药物化学技术：刚性化（rigidification）。

药物分子可能相当复杂，常常通过可旋转键把多个子结构连接在一起。这些键让分子可以扭转出许多三维形状（构象），使其在溶液中显得「松软」。然而，要与靶点结合，松软的分子必须锁定到单一活性形状上。失去这种运动自由度会带来熵惩罚，削弱结合亲和力并降低效价。

为解决这一问题，药物化学家常通过增加新键来使分子刚性化。由单根可旋转键连接的两个子结构可以扭转出许多构象，但再加一根键把它们拴在一起，就会严格限制它们在三维空间中的运动。把这根键放在正确的位置，化学家就能把分子锁定为与靶点结合所需的精确形状。这一策略常被称为「预付熵代价」，可以大幅提升效价。

这里，我们聚焦一个著名的刚性化成功案例。药物克唑替尼（crizotinib）是一代小分子酪氨酸激酶抑制剂（TKI），用于治疗某些类型的非小细胞肺癌。克唑替尼有五根主要的可旋转键。洛拉替尼（lorlatinib）是与克唑替尼相似的第三代小分子 TKI，但其末端经过了成环处理，使有效可旋转键数量降为零，带来了更高的效价及其他效果。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

## 协同智能

我们会要求智能体在文献中检索这些药物及其类似物。借助 Antigravity 中的化学信息学技能，智能体能够从这些文档中提取分子、把它们与文献报道的数据关联起来，并为下游分析准备好这些化合物。

![图中是一个简洁浅色主题界面里的文本输入框。输入框中的提示要求在学术和专利文献中检索克唑替尼与洛拉替尼系列的大环和非环化合物。左下角下拉菜单显示已选择 Gemini 1.5 Flash。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/VAJFBujOnymZ8a_L/Antigravity__prompt-carousel__16x9__light.svg)![深色界面文本框，显示一条提示，要求检索与克唑替尼和洛拉替尼相关的大环和非环化合物，底部选中 Gemini 3.8 Flash。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/mxB3ngWX5s6el9Eu/Antigravity__prompt-carousel__16x9__dark.svg)

几分钟内，智能体检索到数千个化合物，过滤掉无关分子（如缓冲液和溶剂），并在一份报告中记录它们的来源。报告还对检索到的化合物集给出了初步分析，例如指出这些大环分子大多被预测具有血脑通透性——鉴于目标肺癌经常转移至脑部，这是一项重要性质。

![Google Antigravity 界面：左侧是基于聊天的助手，右侧是数据仪表板。仪表板上的四张图表分别可视化 568 个精选化合物的化学空间、CNS 理想性、构象刚性和效价分布。](https://lh3.googleusercontent.com/xPSpWQxbjrJMyHBI5jfRNm0AND2P0itnDlVpkJnKY-TkfZDR90Apc8tYmitx1ocedXUHJtQNi1v17fnN_aEyz5Iw7Zge1vblv0DMp_mgxt7E8Wjmwg=w1440)

为了更深入地探索，智能体启动了一个交互式查看器，展示精选化合物、其关联数据以及可自定义的散点图。例如，以可旋转键为横轴、效价为纵轴作图，并按是否为大环着色，立刻可以看出洛拉替尼这类大环往往可旋转键更少、效价更高。归根结底，我们设计这些技能不仅是为了扩展智能体的化学能力，也是为了让用户与智能体的协作无缝顺畅。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

在交互式查看器中，科学家可以浏览从文献中检索到的每一个化合物，点击单个分子查看其元数据，并在整个数据集上绘制关系图。例如，以可旋转键为横轴绘制细胞效价、按大环状态着色，可以清楚看到效价最高的化合物正是最刚性的那些。

在下载并整理完所有数据后，智能体就能执行更高级的分析，为计算化学家的工作提供支持。下一步，我们将进行匹配分子对分析（matched molecular pair analysis）——一种药物化学中用来分离分子小型、离散改动之效果的技术，做法是比较仅在该处不同的分子对。智能体此前也独立提议了这项分析，因为我们预期数据集中包含许多有信息量的分子对。我们还将要求智能体利用其分子机器学习能力构建一个预测模型。

匹配分子对分析（MMPA）比较了许多以「是否成环」为差异的分子对。分析结果显示，成环减少了可旋转键的数量，同时总体上提高了效价，与预期一致。智能体还使用不同的特征集和模型架构构建了大量效价模型，并在留出集上进行了验证。这些技能为智能体提供了如何最好地构建分子机器学习模型的指导——例如，在相关信息可用时，智能体通常会采用按时间顺序的划分，用较老的化合物训练来预测较新的化合物；也可以退而使用骨架划分（scaffold split），以更好地估计泛化能力。

![文本输入界面，显示发给 Gemini 3.8 Flash 的提示，要求进行匹配分子对分析并构建效价预测模型。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/PSVQdefYKzHJ8LxF/Antigravity__prompt-carousel__16x9__light_02_1.svg)![深色主题聊天界面，用户提示要求进行匹配分子对分析并构建与大环化相关的效价预测模型，模型选择 Gemini 3.8 Flash。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/va5RVhN_D0qMwziy/Antigravity__prompt-carousel__16x9__dark_02_1.svg)

![blog__antigravity_science__figure__05 (1)](https://lh3.googleusercontent.com/82huaAyakuIjwhoVbtdRYasDD1UvjpR1qf88uadZAn7igXa6OEMJoaHUUAZ_DkNHOGfJUBZvxQrg-e6H7DH641es-7zsLKWirvYbyJ9Dg5ceusBO=w1440-h810-n-nu)

智能体在四种不同的实验读出上，对使用不同特征集的多种机器学习架构进行了基准测试，并采用骨架划分来更好地衡量分布外性能。统计与可视化输出相结合，让科学家得以评估模型表现，进而与智能体迭代改进。

最后，我们要求智能体基于所学设计新的改进大环，它推荐了涉及不同化合物的多种反应和合成路线。智能体可以为进一步的分析准备好这些化合物，例如用 AlphaFold 或分子动力学模拟等基于物理的技术。

![Gemini 3.8 Flash 聊天提示界面截图，文本输入要求设计新的改进大环，包括官能化前体和成环反应的建议。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/qu9TNTPy8PvHAaHc/Antigravity__prompt-carousel__16x9__light_03_1.svg)![深色主题界面截图，文本提示框要求设计新的改进大环、建议官能化前体和成环反应。框底部有若干选项，包括标有 Argon 的下拉菜单和一个麦克风图标。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/BTkhTjQe8pJRHlIb/Antigravity__prompt-carousel__16x9__dark_03_1.svg)

该技能为智能体提供了操作和验证反应、生成弯箭头电子推动图、以及从公共数据库中查询相似反应所需的工具。智能体结合自身知识与先前建立的 MMPA 和效价预测模型，生成了一些有趣的设计，解释了其药物化学依据，并提出了与已记录程序一致的潜在合成路线。它还使用上一轮训练的模型预测了每个设计的效价。

![化学设计界面截图，展示 LOR-PRE-3 转化为 12 元环醚 LOR-DES-3 的分子内反应机理。](https://lh3.googleusercontent.com/7h02P4ZYAS1XJny85hsFgHLOYw9xNl9FuMKA5jz-QE3X0H7hVr13cLIEOmP-r5ybYLOEOwWt9iz2k190CzbTcyQjoSX1Fmm-Y50Je7VBXzobLEeegrI=w1440-h810-n-nu)

智能体在提出新的合成方案时能够进行化学推理。这里，智能体提出了一个成环反应，并为科学家提供了电子推动图来演示机理。

分析完成后，结果可以导出为多种格式，便于载入众多行业标准的化学软件包。

与此同时，了解这些工具做不到什么同样重要。稀疏的数据、实验室间的测定噪声和狭窄的动态范围，限制了即使是最强大模型的预测精度；计算设计是可检验的假说，而非成品药物。有了 Antigravity 中的化学信息学技能，药物发现科学家可以更快地生成支持更充分的设计假说，但每一个提议的设计都必须经过合成和实验验证。

研究者做出有意义的科学决策的速度正在加快。不久之前，这里演示的工作流还需要数天时间和大量计算专业能力。把 Antigravity 用作科学工作台，让计算化学家和实验化学家都能加速各自的工作流，专注于真正重要的问题。

## 致谢

化学信息学技能现已在 Google Antigravity 上线。下载 Antigravity 应用并安装 Science 插件即可开始使用这些技能。在[这里](https://antigravity.google/use-cases/science)探索科学用例。

企业用户现在也可以使用 Antigravity 上的化学信息学功能：选择「Use Business Account（使用企业账户）」并用你的 Google Cloud 凭据登录应用即可。

为了进一步加快研究步伐，我们将向 10,000 名科学家免费提供 Google Antigravity 最高使用档位 6 个月（滚动入驻），视资格、容量和遴选情况而定。申请[现已开放](http://forms.gle/WvmBbPvRbpKG1BPn9)。

我们要感谢以下团队成员的贡献：Filip Radlinski、Artem Sobolev、Victoria Johnston、Hannah Kiely-Collins、Zachary Wu、Jue Wang、Jack Dunger、Adriana Fernandez Lara、Ngân Vũ、Doug Fritz、Yunhan Xu、Sebastian Nowozin、Pushmeet Kohli。

[申请 Google Antigravity 最高使用档位](http://forms.gle/WvmBbPvRbpKG1BPn9)[在 Google Antigravity 上探索科学](https://antigravity.google/use-cases/science)
