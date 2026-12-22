---
title: "用 Google Antigravity 加速抗菌肽的搜索"
title_en: "Accelerating the search for antimicrobial peptides with Google Antigravity"
source: https://deepmind.google/blog/accelerating-antimicrobial-discovery/
site: deepmind
date: 2026-10-15
authors: Pengfei Tian, Maxwell L. Bileschi, Zoi Tsangalidou, Sukhdeep Singh, Lucy J. Colwell
crawled: 2026-12-22
translated: 2026-12-22
---

# 用 Google Antigravity 加速抗菌肽的搜索

> 原文：[Accelerating the search for antimicrobial peptides with Google Antigravity](https://deepmind.google/blog/accelerating-antimicrobial-discovery/) · Google DeepMind

抗菌素耐药性水平不断上升，我们迫切需要新的抗生素，但寻找新疗法往往是一个缓慢而劳动密集的过程。借助我们的智能体化开发平台 Google Antigravity，这一过程如今可以变得更轻松。

Google Antigravity 提供了一个智能体化科学工作台，让生物学家能够快速发现、从结构上评估并排出有前景目标的优先级，把过去需要横跨多个数据库的碎片化搜索压缩到一次会话中。它还能帮助研究人员借助 ProtNLM 扫描 UniProt 数据库中数以百万计此前未被表征的蛋白质——这是一个能从氨基酸序列预测生物功能的模型。

本篇技术走读展示了生物学家如何使用 Google Antigravity 发现了一种新颖的抗菌肽候选物，预测其对呼吸道感染相关病原体具有活性。这里识别出的先导物目前正在接受湿实验室验证。

## 寻找新的抗菌肽

[抗菌素耐药性](https://www.gov.uk/government/publications/health-matters-antimicrobial-resistance/health-matters-antimicrobial-resistance)的不断上升是我们这个时代最紧迫的全球健康危机之一，据估计到 2050 年每年可能在全球造成 1000 万人死亡。为了防止这一局面，我们迫切需要发现新的疗法。抗菌肽（antimicrobial peptides，AMP）——尤其是细菌素（bacteriocin）——为传统抗生素提供了一个有前景的替代选择，因为它们在自然演化中形成了对竞争菌根本弱点的靶向能力，从细胞外膜到关键的胞内机制，使病原体难以产生耐药性。

基因组和宏基因组测序的指数级增长，已让全球数据库积累了数十亿条天然氨基酸序列。这批天然数据已经催生出在全球广泛使用的细菌素 Nisin，以及近年从基因组中挖掘出的突破性分子，如 Darobactin、Dynobactin 和 Lariocidin。

然而，许多序列仍被锁在蛋白质数据库中未注释的「暗物质」里，其功能因与已知蛋白不相似而未被表征。例如，全球领先的蛋白质序列与功能信息公共资源 [UniProt](https://www.uniprot.org/) 就收录了数百万条功能未知的序列，它们直接来自基因组测序项目。

为了弥合这一差距，Google 开发了 [ProtNLM（Protein Natural Language Model，蛋白质自然语言模型）](https://www.uniprot.org/help/ProtNLM)，这是一个经过训练、能直接解读氨基酸序列背后演化「语法」的深度学习模型。它可以直接从原始蛋白质序列预测生物功能，以高置信度的功能性标签充实了数百万条此前没有命名的 UniProt 条目。

![此图展示了一个生物信息学工作流：输入的蛋白质序列经 seq-to-seq transformer 完成功能注释，随后由证据管线为预测的名称、功能、亚细胞定位和 GO 词条添加支持性证据（如序列与结构相似性）。](https://lh3.googleusercontent.com/cctih6oTmgTVb0qWHy2X0TLKnI9oZLOvQJKeiOFwwW29DCQCtketIeWf0CJQSrgwMvkxF_FpgBbgEhgBqjekmTsqmndhZ2_CzTlOeV1oNGh7LCNbog=w1440)![此图展示了一个生物信息学工作流：输入的蛋白质序列经 seq-to-seq transformer 完成功能注释，随后由证据管线为预测的名称、功能、亚细胞定位和 GO 词条添加支持性证据（如序列与结构相似性）。](https://lh3.googleusercontent.com/4QUcD860AfbhWj3rwdIdnFGrrxnqXW2Q1bBxX5nyH5gf318bdSq3j-l6Su1THy8_nLDgJJ4dKrtNBnAR7gmPYVXzJrM1VSanBls6CRLXm9kCgOh27ZQ=w1440)

ProtNLM 管线概览：将原始氨基酸序列翻译为自然语言的生物学注释，用于未经人工审阅的 UniProtKB/TrEMBL 条目。该系统的功能注释范围除关键词外，还覆盖蛋白质名称、功能说明、亚细胞定位和 GO 词条。

## 协同智能

科学发现很少是一蹴而就的过程；要找到可行的候选蛋白，需要人类的直觉以及不断纳入新经验证据的迭代。在 Antigravity 中，研究人员与 AI 智能体首先设定一个聚焦的生物学目标：在 *Streptococcus pseudopneumoniae* 中寻找并通过计算验证新颖的 AMP。在交互式的多轮会话中，研究人员把控科学策略，决定提出哪些问题、收集哪些证据，而智能体则承担跨数据库编排、结构分析和文献综合等繁重工作。

第 1 张，共 6 张

![聊天界面截图，显示一条发给 Gemini 3.8 Flash 的提示，要求在 UniProt 数据库中查找特定蛋白质。](https://lh3.googleusercontent.com/I6-x5Sp8EpQG9Kgas50ZDrM7EA54uJHfQs6GOs6CQsWJo2VpNZB0toOQKY93YkTo9VcAjoYAP9HgIF15Rp8lAQFAjlMp9V4xeYTIWPYF9jx_lP_UrA=w1440-h810-n-nu)![深色主题 Gemini 3.8 Flash 界面中的文本提示框截图，要求在 UniProt 数据库中查找特定的 Streptococcus pseudopneumoniae 蛋白质。](https://lh3.googleusercontent.com/Co43MyE3hVgdwX-PPVCxImRA65YNMVl1SmoLhqPu3XIJTvSeSxJjhT9-7ldC6V86ciEg5HnnkjTZt4OkITDHNBfxjUqRUvQh_Gkvdn6eqZLKryZ-qQ=w1440-h810-n-nu)

**在庞大的搜索空间中导航：**

智能体查询数据库，将数百万条条目过滤为少数几个值得关注的候选。在这里，智能体发现了一个来自 Lactococcin 972 家族的细菌素（UniProt ID：[A0A0U0D591](https://www.uniprot.org/uniprotkb/A0A0U0D591/entry)），长度为 97 个氨基酸。

![界面截图：文本提示框中请求使用 BLAST 将候选分子与 Swiss-Prot 数据库进行交叉比对，下方下拉菜单中选择了 Gemini 3.8 Flash。](https://lh3.googleusercontent.com/RgOKQUwgaGjmlY4Y7c6m2oAT8JcXe4v8unGan1LIl8mmaWeyJGWcnf9_TplOCt1ciBccTTjQVH0WpIjlI9soEbwv3lIkgqNwR7tGmyflbJ9UXWXokA=w1440-h810-n-nu)![界面截图：文本提示框中请求使用 BLAST 将候选分子与 Swiss-Prot 数据库进行交叉比对，下方下拉菜单中选择了 Gemini 3.8 Flash。](https://lh3.googleusercontent.com/IQxHOTXw0lHIkCXjsy7R8N71tGsIqcBf_-KJbLYSPpUGyAa27SaqxzY2zbQBKXDy6ykj2neWlgiyRXVUJb_jkY1Pd4jUqZUC9uDQGd3M_wx7tzwv0g=w1440-h810-n-nu)

**验证发现的新颖性：**

为验证这一发现的新颖性，研究人员引导智能体通过 EMBL-EBI 的 NCBI-BLAST 服务，将候选分子与 Swiss-Prot 中经人工整理的知识进行比对，确认这条肽在人工审阅的蛋白质中没有实质意义上的序列同源物。

![AI 界面提示框，要求 Gemini 3.8 Flash 分析 AlphaFold 预测、运行 Foldseek 搜索并对齐蛋白质结构。](https://lh3.googleusercontent.com/OGV6UV_55ztijNbLEkd0v3TEPl5ej3IQIDTP8Qjl_imDJXNq9x9Z7Hzqg9h7DJ_Vz6xgmCri0YFwZV7Q2rlYUgCYp3kOQqYSrqB0SH2j4IsQ5t7NCw=w1440-h810-n-nu)![AI 界面提示框，要求 Gemini 3.8 Flash 分析 AlphaFold 预测、运行 Foldseek 搜索并对齐蛋白质结构。](https://lh3.googleusercontent.com/1gFj2bWVy4Hk_1QHd7RQyXFOA9mg_tT4Ul625KWNrDHWvo99wC5SFYtzNWh6mfSBQ9An1YL1EMbQUtW8Qxa5wLkAxzaQwZpcjNyxnO_XvyUNzgNTdQ=w1440-h810-n-nu)

**基于三维蛋白质结构的推理：**

研究人员将分析引向结构证据。智能体从 [AlphaFold 蛋白质结构数据库](https://alphafold.ebi.ac.uk/)中获取候选分子的三维模型，将其与实验测定的结构比对以识别远缘同源物，并叠加模型以评估相似性。这里的结构证据印证了 ProtNLM 的预测：候选分子的折叠与一个经实验测定的细菌素高度吻合。Antigravity 中的结构查看器让这类结构分析可以在一个地方无缝完成。

![简洁用户界面提示框截图，其中文本为：「找出该候选基因周围的基因组邻居。它们是否支持这是一个真正抗菌肽的预测？」下拉菜单选中 Gemini 3.8 Flash。](https://lh3.googleusercontent.com/4D_xPyNIUjQopNvBLR8EdR7ig0xvRWGU8-cTp6zLdJrB2DhJiElM6D27pwXaOceUeabVDygGPU9ND1Z1RhqU8tVGjAKGSZ-4wxNyrLrqImJLhfC4=w1440-h810-n-nu)![简洁用户界面提示框截图，其中文本为：「找出该候选基因周围的基因组邻居。它们是否支持这是一个真正抗菌肽的预测？」下拉菜单选中 Gemini 3.8 Flash。](https://lh3.googleusercontent.com/_iDLqwz3sRQ1KtPCAjys155V24ZUyjwKnVIwMDugiJIxeugW7mc-lm5-AKyZmKZvcSr6GYS_HiMqVfhr5san-e6Vtu6ebH2K7Bf5p5Foqgx2hfrj910=w1440-h810-n-nu)

**解读基因周围的生物学背景：**

智能体的目光越过分子本身，投向它的基因组邻域，推理周围的机制是否支持 AMP 假说。在检查侧翼基因时，它发现了一个极具提示性的模式：我们此前未表征的候选分子位于一个紧密偶联的操纵子上游，仅比一个 ABC 转运蛋白透性酶及其潜在的搭档 ATP 结合蛋白提前 6 个碱基对，旁边还有一个已注释的细菌素和一个 XRE 转录调节因子。这提供了强有力的情境证据，表明它是正常运转的细菌素系统的一部分。

![AI 聊天输入框，提示语为「回顾文献并预测该候选物可能清除哪些病原体」，下拉菜单选中 Gemini 3.8 Flash。](https://lh3.googleusercontent.com/STTPrLj9keupwd5iP48zF8Do2jZqbtPvP7wfz4X8xONJyhWY3y6dMnFQhkWr5McYm5dXbHI7Nqc_oSkA79uSz-8TOgC4eemOu3RPaJFm6WOtAi9fdQ=w1440-h810-n-nu)![AI 聊天输入框，提示语为「回顾文献并预测该候选物可能清除哪些病原体」，下拉菜单选中 Gemini 3.8 Flash。](https://lh3.googleusercontent.com/04iumxYNbMR_OBn_XarizrEVBPetULVjBQqPXKwG2L4sMcLZ3TEv8VfIQ7wcmQ8X7h1VCa6PCcS-7jpAmpvkJtpUSuS_z9kXOvs-n_Hi4hZ3K-VYWg=w1440-h810-n-nu)

**从文献中构建机制假说**：

通过回顾现有文献，智能体提出该分子可能如何起作用、可能作用于哪些病原体。在本例中，现有证据提示其作用机制靶向细菌细胞分裂，且预测的效力谱覆盖多种耐药病原体。

![AI 聊天界面截图，提示框文本为「回顾文献并制定检验该候选物的湿实验计划」，模型选择 Gemini 3.8 Flash。](https://lh3.googleusercontent.com/F-q2TuFfd7iORkbVOJTxCQpWBBuWTNRjNColej_M52jQLz4rxBb22ZB8MHW-XlHFLDTHfqnzPXcAUQACrv1NZznV-fMFI9n-V7nfgp0fywUpKKP2-cM=w1440-h810-n-nu)![AI 聊天界面截图，提示框文本为「回顾文献并制定检验该候选物的湿实验计划」，模型选择 Gemini 3.8 Flash。](https://lh3.googleusercontent.com/O32RjmYtaWtzXyZgPYO6QdLRDZcj6MDwxPbEGzQiLek5vR2BIpydb1oy0RJpqNEiy32ELwBoDGHwkRZC9ECM_qpNsEYgH2KfkVw4x8B0R1OvE6dRmw=w1440-h810-n-nu)

**生成实验计划：**

最后，智能体将其计算（in silico）发现转化为可执行的实验台方案，涵盖蛋白质表达、抗菌药物敏感性测试、靶点结合（target engagement）以及体外毒性测试，从而在计算预测与湿实验室实验之间架起桥梁。这一步已在推进之中：该候选分子——连同通过同一管线发现的其他若干候选——目前正在接受湿实验室验证，实验结果将为智能体的分析提供终极检验。

我们在本次走读中发现的候选物，是一个有结构和基因组证据支撑、生物学上合理的先导物，但仍需湿实验室验证。这件事的意义在于，它极大地降低了日常生物学工作流的门槛，把过去数天的碎片化数据库分诊变成一次协作会话。虽然本次会话聚焦于 *Streptococcus pseudopneumoniae* 中一个很窄的氨基酸窗口，但研究人员可以把对话带向任何方向，例如叠加新的过滤标准、探索不同的序列长度，或瞄准其他优先病原体。通过把搜索范围从人类共生菌拓展到环境微生物乃至更广，科学家可以引导智能体遍历 UniProt，规模化地发现新的 AMP 候选物。

## 用于交互协作的共享三维画布

蛋白质的三维结构能帮助我们理解它的生物功能，在空间中审视候选分子的预测折叠是关键一步。为了在单一工作区中提供这套端到端工作流，我们推出 **Biomolecular Structure Viewer（生物分子结构查看器）**——一个直接嵌入 Antigravity 的三维可视化工具。

研究人员与智能体围绕共享的可视状态协同工作。当智能体从 AlphaFold 数据库或科学家自己的预测中获取结构时，它可以动态操控查看器，例如高亮关键功能区域，以可视化方式阐释其假说。关键在于，这种感知是双向的：高亮特定残基、在结合口袋上直接钉住批注等操作，都会同步回传给智能体。研究人员只需在三维空间中标记一个感兴趣的区域，然后问一句「这根 β 折叠链可能会如何影响 Lipid II 的结合？」，智能体就能立即针对科学家正注视的具体结构情境进行推理。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

Antigravity 中的 Biomolecular Structure Viewer 正展示候选细菌素的 AlphaFold 预测结构，为研究人员和智能体提供一块共享的三维画布，用以检视和注释功能区域。

## 加速科学发现

过去，要获得上述工作流中的洞察，需要依赖碎片化的专业软件：编写自定义脚本查询数据库、手动导出文件到三维建模程序、管理彼此割裂的基因组工具，并与多位专家合作设计湿实验室测定。由于湿实验室验证仍然耗费资源，事先就把搜索空间收窄到置信度最高的先导物至关重要。使用 Google Antigravity，研究人员既能高效穿行于庞大的生物学搜索空间，又能利用领域专用模型提供的准确蛋白质功能预测。

Google Antigravity 在一处完成这种端到端的科学推理，让科学家能把更多时间花在评估高质量假说、在实验室里做实验以及解决研究难题上。

## 致谢

我们要感谢以下团队成员的贡献：Maria Gabriela Cardoso、Victoria Johnston、Lexi Walker、Gena Hong、James King、Richard Green、Filip Radlinski、Artem Sobolev、Michael V. LeVine、Ruijie K. Zhang、Zachary Wu、Luca Schulz、Amy Danson、Tristan Oliver Kwan、Ryan Krueger、Oleg Kovalevskiy、Doug Fritz、Yunhan Xu、Sebastian Nowozin。特别感谢 EMBL-EBI 的 Stephanie Lo 提供的宝贵反馈。

[在 Google Antigravity 中探索科学工作流](https://antigravity.google/use-cases/science?utm_source=deepmind.google&utm_medium=referral&utm_campaign=gdm&utm_content=)
