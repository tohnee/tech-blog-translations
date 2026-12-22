---
title: "从谱图到结构：用 Google Antigravity 的 Mass Spec Skills 识别分子"
title_en: "From spectrum to structure: Identifying molecules with Mass Spec Skills for Google Antigravity"
source: https://deepmind.google/blog/interpreting-mass-spectra-with-google-antigravity/
site: deepmind
date: 2026-11-25
authors: Robert Brunck, Stefan Ganscha, Swaroop Guntupalli, Dariusz Lasecki, Gabriella Marfani, Jack Mason, Hussain Masoom, Rose Mirshafian, Eliseo Papa, Zoi Tsangalidou
crawled: 2026-12-22
translated: 2026-12-22
---

# 从谱图到结构：用 Google Antigravity 的 Mass Spec Skills 识别分子

> 原文：[From spectrum to structure: Identifying molecules with Mass Spec Skills for Google Antigravity](https://deepmind.google/blog/interpreting-mass-spectra-with-google-antigravity/) · Google DeepMind

Mass Spec Skills 与分析化学家合作构建、基于社区开发的工具，让使用 Google Antigravity 的科学家能够解读串联质谱（MS/MS）谱图、梳理化学证据，即便使用轻量级模型也能达到前沿水平的检索准确率。

每一份血液、土壤或植物组织样本中都含有大量的小分子——例如营养素、激素、药物及其分解产物、污染物，或具有治疗潜力的生物活性化合物。一台现代质谱仪可以在一滴样本提取物中检测到数万个这样的分子信号，测量带电分子的质量；而在串联质谱（MS/MS）中，还能测量分子碎裂后形成的碎片。

然而，这些测量结果并不能直接揭示分子结构。研究人员无法立刻判断某个信号来自哪种化合物，也无法将其与生物学功能或下游用途关联起来。

小分子的多样性在很大程度上仍是未知的疆域；要完整绘制这幅版图，研究者需要能大规模地将质谱图翻译成分子结构的方法。标准做法是将每张谱图与已测过分子的参考谱图进行比对。然而即使经过十年的参考库扩充，谱图检索平均只能注释约 5% 的实测谱图（人体样本约为 10%）；其余部分一直被称为质谱分析领域的「暗物质」。

产生这些未被注释信号的分子，许多已收录于公共化学数据库中，但它们的谱图从未被记录过，因此没有可供比对的参考谱图。要解析它们，就必须直接从观测到的碎片离子推断分子结构。

对于如何从串联质谱（MS/MS）谱图出发逐步缩小候选结构范围，分析化学家有一套经过充分检验的工作流程：查询谱图参考库，确定分子式并从化学数据库中检索候选结构，然后将每个候选结构与观测到的碎片峰逐一比对。

每个步骤所需的工具都已存在且开放可用，但若要跑完全流程，领域专家在每张谱图上都要花费大量时间。由于一项研究就可能产生数千张谱图，人工分析根本跟不上，大部分信号因此未被注释。

今天，我们发布面向 [Google Antigravity](https://antigravity.google/use-cases/science) 的 Mass Spec Skills——一套领域技能组合，它将 Gemini 的化学推理能力与运行成熟质谱分析工具、代表用户查询公共化学数据库的能力结合在一起。Antigravity 运行这些技能、汇总结果并对化学问题进行推理，把证据完整呈现给化学家审阅。

对于已收录在数据库中的分子，鉴定速度会快得多。对于未被发现的分子，这个智能体同样能帮上忙：它会缩小分子式范围、指出碎片所支持的结构片段，以引导完整的分子结构解析。语言模型无法独立完成这件事，因为把碎片与结构匹配起来需要精确的质量计算、在数百万化合物的数据库中检索，以及模拟化学键的断裂方式。将 Gemini 的推理与专门的化学工具配对，可以把这些步骤整合进同一个工作流程。

> Antigravity 与 Mass Spec Skills 有潜力彻底改变我们基于天然产物的药物发现工作流程，大幅加速从复杂植物提取物中识别生物活性化合物的过程。它们在预测 even 高度复杂分子结构上的出色准确率（在我们的大多数评估中超过 90%），加上对 MS/MS 碎裂模式的细致解读，可以显著缩短化合物注释所需的时间，让我们能够更快速、更自信地优先筛选有前景的生物活性候选物。

Dr Phanankosi Moyo

比勒陀利亚大学（University of Pretoria）

![一张信息图流程，展示从谱图识别分子的四个步骤：Prepare（准备）、Libraries（谱图库）、Formula to Structure（分子式到结构）和 Cross-check（交叉验证）。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/ZC6JSXIz2lVOvhwl/AGY_Mass-spec_fig-1__light.svg)![一张信息图流程，展示从谱图识别分子的四个步骤：Prepare（准备）、Libraries（谱图库）、Formula to Structure（分子式到结构）和 Cross-check（交叉验证）。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/s22C91WLRrNRVyLF/AGY_Mass-spec_fig-1__dark.svg)

图 1. 如何从串联质谱图识别分子：准备信号、检索参考谱图库、推断分子式并对候选结构排序，最后交叉验证与细化。每一步都由我们的 Mass Spec Skills 基于成熟的开放可用工具执行。

研究者可以用平实的语言描述任务和任何仪器相关的容差，而无需逐一配置底层工具。智能体会选择并串联相关技能，降低了不熟悉计算工具的科学家的技术门槛。只需一条提示词，智能体就能把一张未注释的串联质谱图一路推进到建议的化学结构和一份可审计的报告（图 2）。

![一张用户界面文本输入卡片，其中包含对 MS2 谱图文件运行结构解析的提示词。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/uA0uODt1WDAW73Tw/Antigravity__prompt_figure_02__light.svg)![一张用户界面文本输入卡片，其中包含对 MS2 谱图文件运行结构解析的提示词。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/yrnv1csua3qQTBpH/Antigravity__prompt_figure_02__dark.svg)

图 2. 智能体对原始记录进行预处理，鉴定出分子式 C20H21ClN6O，将 PubChem 中的 845 个同分异构体与模拟碎片和中性丢失比对排序，并汇总证据与最佳候选结构。它还编写了一份详细报告，将预测的碎片子结构映射到 19 个信号峰中的 14 个（占碎片总强度的 97.7%）。

![一张深色模式化学分析界面的截图，展示 MS2 质谱结构解析报告，包含分子结构、带注释的谱图和数据表格。](https://lh3.googleusercontent.com/05L6anjVe9-5UuaQUuZcHq4gTVgYtSp_vzPsKnDPJG6yA2wDwbxG1TzDyscUw59HefkHA06VguB-NmGKIiYlFiltIJEUIwIMfatFqhbWKxKZHpYwfA=w1440)

对于较小的日常任务，工作流程的各个阶段也可以单独运行——从清理嘈杂的记录到注释峰或比对候选同分异构体：

第 1 张，共 6 张

![一个 Gemini 提示框，其中包含提示词「Clean this spectrum.」（清理这张谱图），带有「Carbon」下拉选择器和麦克风图标。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/hfHGXtlfSy-wGvAq/Antigravity__prompt-carousel__16x9__light_01.svg)![一个 Gemini 提示框，其中包含提示词「Clean this spectrum.」（清理这张谱图），带有「Carbon」下拉选择器和麦克风图标。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/UvDO7poyLUAzBN3j/Antigravity__prompt-carousel__16x9__dark_01.svg)

识别前体离子并去除基线噪声：智能体将负离子模式下 m/z 395.1387 处的前体峰（[M−H]−）换算为 396.1459 Da 的中性分子质量。它使用 [matchms](https://github.com/matchms/matchms) 并配合可配置的强度阈值，从原始记录中剔除了 1,700 多个低强度背景噪声尖峰，留下一张干净的碎片信号谱图，可供结构分析使用。

![一个 Gemini 提示框，包含提示词「Search reference libraries for this spectrum.」（在这张谱图中检索参考谱图库）。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/MjC0_dNBw38OqMfQ/Antigravity__prompt-carousel__16x9__light_02.svg)![Antigravity__prompt-carousel__16x9A Gemini prompt box containing the prompt "Search reference libraries for this spectrum."__dark_02](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/kMpth7ODLgqJY0Ry/Antigravity__prompt-carousel__16x9__dark_02.svg)

在公共谱图库中查找已知化合物：智能体使用用户指定的或与仪器匹配的质量容差，查询实验 MS/MS 参考谱图库（[GNPS](https://www.nature.com/articles/nbt.3597) 和 [MoNA](https://mona.fiehnlab.ucdavis.edu/)），按余弦相似度对去噪后的碎片峰打分。在这个例子中，检索没有返回高置信度的谱图库匹配，于是智能体转而采用分子式预测和化学数据库检索。

![一个 Gemini 提示框，显示提示词「Predict the molecular formula for this spectrum.」（预测这张谱图的分子式），带有「Carbon」下拉按钮和麦克风图标。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/tMXd-snp1ssBu6qj/Antigravity__prompt-carousel__16x9__light_03.svg)![Antigravity__prompt-carousel__16x9A Gemini prompt box containing the prompt "Search reference libraries for this spectrum."__dark_02](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/nQmugcM4jwOtgnWN/Antigravity__prompt-carousel__16x9__dark_03.svg)

锁定确切的元素组成：将中性质量与 [SIRIUS](https://bio.informatik.uni-jena.de/software/sirius/) 的碎裂树（fragmentation-tree）打分（覆盖十种候选元素）相结合，智能体以 −1.5 ppm 的质量误差鉴定出含氯分子式 C20H21ClN6O（得分 37.86，远高于第二名 28.33），并确认主要碎片分子式加和恰好等于完整分子。

![一个文本输入框，包含提示词「Annotate the peaks in this LC-MS/MS spectrum.」（注释这张 LC-MS/MS 谱图中的峰），底部带有「Carbon」下拉、加号图标和麦克风图标。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/V2JqvRZ8F3Zz9gs-/Antigravity__prompt-carousel__16x9__light_04.svg)![Antigravity__prompt-carousel__16x9A Gemini prompt box containing the prompt "Search reference libraries for this spectrum."__dark_02](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/XmfwMx2RYUbH0scL/Antigravity__prompt-carousel__16x9__dark_04.svg)

指认碎片与诊断性中性丢失：借助 [MAGMa](https://github.com/NLeSC/MAGMa)、[MetFrag](https://ipb-halle.github.io/MetFrag/) 以及成对中性丢失查询，智能体解释了占碎片总强度 97.7% 的信号（匹配 19 个预处理峰中的 14 个）。它通过依次丢失氯化氢（HCl）和异氰酸（HNCO）的中性丢失把实测峰串联起来，把一个氯原子和一个脲基定位在分子的同一半边。

![一个文本输入框，显示提示词「Compare the evidence of two structure candidates.」（比较两个候选结构的证据），带有「Carbon」选项和麦克风图标。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/PAE8mYmvn9In6hMb/Antigravity__prompt-carousel__16x9__light_05.svg)![一个文本输入框，显示提示词「Compare the evidence of two structure candidates.」（比较两个候选结构的证据），带有「Carbon」选项和麦克风图标。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/9jUT9vQWmF_iY8DN/Antigravity__prompt-carousel__16x9__dark_05.svg)

用反应化学打破得分平局：当 [PubChem](https://pubchem.ncbi.nlm.nih.gov/) 中排名靠前的同分异构体对预处理谱图的解释份额完全相同（19 个峰中的 14 个，占碎片总强度 97.7%）时，智能体会检验它们的键连接和官能团是否与观测到的碎裂路径吻合，排除缺少中央脲基连接的候选，找出能解释主要断裂的最佳候选。

![一个 Gemini 提示框，包含文本「Visualise the predicted structure.」（可视化预测的结构），底部有加号图标、「Argon」下拉菜单和麦克风图标。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/xPwvb6zuVcAWEkif/Antigravity__prompt-carousel__16x9__light_06.svg)![一个文本输入框，显示提示词「Compare the evidence of two structure candidates.」（比较两个候选结构的证据），带有「Carbon」选项和麦克风图标。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/zCTgfjW-vBCY-Hvf/Antigravity__prompt-carousel__16x9__dark_06.svg)

验证最终分子及其断裂位点：智能体用 [RDKit](https://www.rdkit.org/) 核验胜出的结构化学上有效、且与精确质量和分子式吻合，然后绘制出 2D 分子图，并高亮产生主导碎片对的中央键断裂。

> Antigravity 和 Mass Spec Skills 相比我们目前处理 MS/MS 数据的能力向前迈出了一大步。它能够给出全新的（de novo）结构预测，并由智能体 AI 挖掘的既有知识提供支撑，把一个过去需要数天甚至数月分析与文献调研的复杂流程缩短到几个小时。对天然产物研究而言，这立刻给了化学家一件工具，可以优先或降权处理数据中指向目标代谢物类别的特征，从而以更聪明、快得多的工作流程推进药物发现。

Dr Scott Jarmusch

丹麦技术大学（DTU）助理教授

## 从原始谱图到结构的端到端解析

要看化学证据在实践中如何环环相扣，请看图 2 端到端运行中的那张负离子模式串联质谱图（前体 [M−H]− 位于 m/z 395.1387；图 3）。

![Google Antigravity 质谱结构解析界面截图，展示详细的 MS2 谱图和分析过的中性丢失，以响应用户提示词。](https://lh3.googleusercontent.com/tfASjYIZzUxSNgnsX6ckv9WJemi0esg5LI4MzkFhF5qY3odc2K_JuSDfjSvyf-A9RmBBdz8FdPfI4EPzNu9_uFds_5kX6z-AbC9l7wLANdjKDAHGeg=w1440)

图 3. 上：负离子模式串联质谱图（前体 [M−H]− 位于 m/z 395.1387；1,761 个原始峰过滤为 19 个预处理峰），参与已知中性丢失配对的峰以红色高亮，包括中央脲基断裂产生的两个互补半块：m/z 162.1037（45.1%）和 m/z 232.0283（6.8%）。下：放大后的碎片区（m/z 85–245）标注了文献中的中性丢失，显示从 m/z 232.0283 出发（经 m/z 196.0511 和 m/z 189.0238 到 m/z 153.0453）闭合的 HCl 与 HNCO 丢失环路，以及次级的 NH3 和 H2 丢失。

由于参考谱图库有限、碎裂机制的表征也不如正离子模式充分，负离子谱图的注释历来比正离子记录困难得多。在禁用谱图库检索的情况下，智能体使用 SIRIUS 确定了分子式 C20H21ClN6O。在碎裂树中，分子在 m/z 162.1037（[C9H12N3]−）和 m/z 232.0283（[C11H7ClN3O]−）处干净地裂解为两个互补半块，二者的分子式加和正好等于完整前体。从 m/z 232.0283 这一半出发，以两种顺序依次丢失 HCl 和异氰酸（HNCO）形成一个闭环，指向一个中央脲基连接。

在分子式和这些碎裂线索确立之后，智能体检索了 PubChem 中全部 845 个 C20H21ClN6O 同分异构体并打分。若干高分候选——包括一个稠合三唑并苯并氮杂卓醇异构体（CID 154638626）——都解释了 19 个预处理峰中 14 个的碎片总强度（97.7%），于是这个由 Gemini 驱动的智能体检验了它们在化学上是否与观测到的丢失一致。三唑并苯并氮杂卓醇异构体缺少脲基连接，无从丢失 HNCO；而且尽管它带有一个仲醇，谱图在预期的失水质量处（m/z 377.1281 和 m/z 214.0178）只有基线噪声。在 845 个异构体中筛选带有中央脲键、且能断裂为两个实测半块的结构，排除了紧随其后的酰胺类异构体（CID 55558151；图 4）等候选，把名单缩小到五个脲基位置异构体；来自氯苯基-吡唑一侧的次级碎片（m/z 206.0485 和 m/z 126.0114）则锁定了真正的分子（[CID 137835447](https://pubchem.ncbi.nlm.nih.gov/compound/137835447)）。经过验证的结构与两个被否决的非脲基异构体解释了同样的 97.7% 碎片总强度，因此区分它们必须检验各自的碎裂路径。

![Google Antigravity 界面，并排比较两个化学候选物的分子结构并高亮差异。](https://lh3.googleusercontent.com/bjGvBMiAMrU7RQH0n5TI8wfeFZwO-b9Zmu0202SqJBFPZrv_3Ab2EUh3B2isXEHI5DVorSZhXIQ-U1353UO5dzrkes3M9v-4nvfXJpJQsDGW3i2kPA=w1440)

图 4. 排名前二的 C20H21ClN6O 异构体候选的并排比较，二者在 MAGMa 中都匹配 19 个预处理峰中的 14 个（碎片强度 97.7%），差别在于中央哌啶环的连接方向相反。左：经过验证的第一名结构（CID 137835447），其不对称脲基 C−N 键直接断裂为 m/z 162.1037 和 m/z 232.0283，其 C 连接的嘧啶在不破坏芳香环的情况下形成低质量碎片（m/z 93.0463–119.0611）（断键总分 26.0）。右：第二名（CID 55558151），哌啶环方向反转使脲基变成酰胺（需要 C−C 断裂），留下的 N 连接嘧啶没有可附着的碳，无法在不破坏芳香环的情况下形成 [C5H5N2]−（m/z 93.0463）（断键总分 49.0；分数越低断裂代价越小）。

谱图覆盖率衡量的是一个候选结构仅凭质量就能匹配多少峰强度，并不检验其官能团和键连接能否合理地产生这些碎片。让 Antigravity 像分析化学家那样对照诊断性中性丢失和键断裂来核查候选，它就能自行排除高分错误匹配，并验证最终结构。

## 即便使用轻量级模型，也能可靠地完成谱图库鉴定与验证

即使某个化合物的参考谱图已经存放在公共谱图库中，找到并验证它也比「给 AI 智能体连上网」难得多。为了检验 Antigravity 端到端鉴定与验证的可靠性，我们从 MoNA 的 Enamine REAL MS/MS 收藏中抽取了 100 个化合物（其结构也收录于 PubChem）进行评估，并事先过滤掉碎裂不充分的记录，例如几乎未断裂的完整前体或二聚体。

我们比较了三种配置：(1) 无互联网访问、无技能的 Antigravity（检验模型仅凭峰列表能推断出什么）；(2) 用户授权联网、可代用户查询公共谱图库和数据库的 Antigravity；(3) 在此基础上加装 Mass Spec Skills 的 Antigravity；并横跨三个模型测试：轻量级的 **Gemini 3.8 Flash**，以及两个前沿模型 **Gemini 4 Argon** 和 **Gemini 4 Carbon**。

在无网络、无技能的条件下，三个模型的准确率都低于 4%，证实它们无法仅凭峰列表可靠地推断分子结构。给智能体有限的联网权限后，它可以查询在线谱图库，但临时从头编写的检索脚本在前体窗口、加合物和噪声峰附近表现脆弱，导致前沿模型漏掉四分之一到三分之一的谱图，轻量级模型更是漏掉超过四分之三。

加上 Mass Spec Skills 后，三个模型都在约 97% 的尝试中完成鉴定并验证了确切分子，轻量级模型达到了与前沿模型持平的准确率（图 5a）。

技能还削减了 token 成本和工作量。在无网络、无技能时，模型每次尝试消耗的 token 最多——它们试图从原始峰列表推断结构；而仅有联网权限时，它们仍要把大量 token 花在临时拼凑 API 查询和调试一次性脚本上。有了 Mass Spec Skills，Antigravity 中的智能体转而调用经过验证的现成技能，每个模型每次尝试的生成 token 都有所下降：Flash 降至近四分之一，Argon 降一半，Carbon 降近五分之一（图 5b）。

![一张柱状图，比较三个 AI 模型（Gemini 3.8 Flash、Gemini 4 Argon、Gemini 4 Carbon）在三种条件下的精确匹配准确率（%）——「无网络、无技能」（极低）、「有网络」（中到高）、「网络 + 技能」（稳定接近 100%）。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/IsxadwTjRmxuf9LN/AGY_Mass-spec_fig-7__light.svg)![一张柱状图，比较三个 AI 模型（Gemini 3.8 Flash、Gemini 4 Argon、Gemini 4 Carbon）在三种条件下的精确匹配准确率（%）——「无网络、无技能」（极低）、「有网络」（中到高）、「网络 + 技能」（稳定接近 100%）。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/FjACnUOCWdBPOhF5/AGY_Mass-spec_fig-7__dark.svg)

图 5a. 在 100 张公共参考谱图库可查的基准谱图上的精确匹配鉴定准确率（每张谱图三次尝试），比较 Antigravity 单独运行（无网络、无技能）、仅联网、以及联网加 Mass Spec Skills 三种配置（均值与 95% 置信区间）。超出 1 小时实际用时预算的尝试计为失败（准确率 0%）；瞬时的基础设施和配额错误已剔除。

![一张柱状图，展示三个 Gemini 模型（3.8 Flash、4 Argon、4 Carbon）在三种配置下的相对生成 token 数：「无网络、无技能」（灰色，相对 token 最高）、「有网络」（浅蓝，中等）、「网络 + 技能」（蓝色，最少）。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/2aj6bbgSOGsnalbJ/AGY_Mass-spec_fig-8__light.svg)![一张柱状图，展示三个 Gemini 模型（3.8 Flash、4 Argon、4 Carbon）在三种配置下的相对生成 token 数：「无网络、无技能」（灰色，相对 token 最高）、「有网络」（浅蓝，中等）、「网络 + 技能」（蓝色，最少）。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/6U_Qu8EI0ypc3ApI/AGY_Mass-spec_fig-8__dark.svg)

图 5b. 同一批基准运行中每次尝试的生成 token 数，相对于「Gemini 4 Argon 仅联网」基线（虚线 1.0×；均值与 95% 置信区间，已剔除瞬时的基础设施和配额错误）。

> 我最近一直在测试配备了 Mass Spec 技能的 Antigravity，体验非常出色。它降低了使用门槛，让没有编程经验、不精通专门领域工具或没有生物化学背景的用户也能用上高级分析。它也远不止是一个自动化软件工具。Gemini + AI 智能体 + Mass Spec Skills 构成了「黄金三角」，感觉就像雇了一支 in silico 团队——为快速构建和测试定制化工作流程、提出新想法、攻克棘手难题解锁了巨大潜力，惠及每一位推进科学发现的人。

Dr Xi Xing

普林斯顿大学专业研究员（Rabinowitz 实验室）

## 一位协作式的分析助手

Antigravity 的 Mass Spec Skills 将社区信赖的质谱工具与透明的智能体推理相结合，承担谱图解读中耗时的基础工作，同时把需要科学判断的决策权留给化学家。

不过，有些问题无论如何都无法从 LC-MS/MS 谱图得到答案，例如镜像分子和一些高度相近的异构体。这些分子的断裂方式几乎完全相同；要区分它们需要其他测量手段，如色谱保留时间、离子迁移谱或核磁共振（NMR）。

真正全新的分子（包括许多天然产物）不在任何现有数据库中，因此 Antigravity 无法自行检索或确认其结构。但它确实能为化学家提供一个有依据的起点：预测的分子式、峰指认，以及一份详细的注释表。

把自动化谱图解读从单张谱图扩展到完整的代谢组学研究，可以帮助研究者在人类健康、环境科学和天然产物发现领域识别出远多于今天的未知小分子。

## 致谢

Mass Spec Skills 让科学家能够通过智能体工作流程运行端到端的谱图解读，使研究者得以调用分析化学和化学信息学社区开发的软件与公共科学基础设施。我们感谢 [matchms](https://github.com/matchms/matchms)、[SIRIUS](https://bio.informatik.uni-jena.de/software/sirius/)、[MAGMa](https://github.com/NLeSC/MAGMa)、[MetFrag](https://ipb-halle.github.io/MetFrag/) 和 [RDKit](https://www.rdkit.org/) 的创建者与维护者，以及公共谱图库和化学数据库 [GNPS / GNPS2](https://gnps2.org/)、[MoNA](https://mona.fiehnlab.ucdavis.edu/) 和 [PubChem](https://pubchem.ncbi.nlm.nih.gov/) 背后的团队。他们的工作使这些技能能够把领域最佳实践直接编码进智能体的工作流程。

我们还要感谢以下团队成员的贡献：Joao Madeira Araujo、Andrew Campbell、Valentin De Bortoli、Antoine Dedieu、Arnaud Doucet、Julian Eisenschlos、Romu Elie、Doug Fritz、Gena Hong、Dan Horgan、Victoria Johnston、Anna Koivuniemi、Ira Korshunova、Agata Laydon、Vlad Mnih、Filip Radlinski、Sukhdeep Singh、Artem Sobolev、Lexi Walker 以及 Biocompatibility 团队。

## 开始使用

Mass Spec Skills 即日起在 Google Antigravity 上可用。下载 Antigravity 应用并安装 Mass Spec 插件，即可开始使用这些技能。

企业用户从今天起也可以在 Antigravity 上使用 Mass Spec Skills：选择「Use Business Account」并使用 Google Cloud 凭据登录应用即可。

为进一步加快研究步伐，我们将向 10,000 名科学家免费提供 6 个月 Google Antigravity 最高使用档位（滚动分批接入），视资格、容量和遴选结果而定。申请[现已开放](http://forms.gle/WvmBbPvRbpKG1BPn9)。

[探索 Google Antigravity 上的科学应用](https://antigravity.google/use-cases/science)[申请 Google Antigravity 最高使用档位](http://forms.gle/WvmBbPvRbpKG1BPn9)
