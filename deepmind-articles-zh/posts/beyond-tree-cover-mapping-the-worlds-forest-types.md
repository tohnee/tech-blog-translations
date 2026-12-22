---
title: "超越森林覆盖：绘制世界森林类型地图"
title_en: "Beyond tree cover: mapping the world’s forest types"
source: https://deepmind.google/blog/beyond-tree-cover-mapping-the-worlds-forest-types/
site: deepmind
date: 2026-10-22
authors: Maxim Neumann, Charlotte Stanton
crawled: 2026-12-22
translated: 2026-12-22
---

# 超越森林覆盖：绘制世界森林类型地图

> 原文：[Beyond tree cover: mapping the world’s forest types](https://deepmind.google/blog/beyond-tree-cover-mapping-the-worlds-forest-types/) · Google DeepMind

一幅新的 10 米分辨率地图展示了世界森林中哪些是天然林、哪些是人工种植、哪些以农场方式经营，以及它们如何随时间变化。

保护地球森林始于一个简单的问题：我们眼前的是哪种类型的森林？从太空俯瞰，一片原始雨林、一座桉树种植园和一处油棕庄园看上去可能是同一块绿色。但它们储存的碳和生物多样性截然不同。把它们区分开来，并了解每一块林地随时间的变化，就能让我们看清保护工作在哪里奏效、天然林在哪里被转化为种植园和农场。

今天，Google DeepMind 与 Google Research 携手世界资源研究所（WRI）和国际应用系统分析研究所（IIASA），发布 [Forest Typology（森林类型，ForTy）2020](https://www.nature.com/articles/s41597-026-08299-5)——一幅把地球上每块 10×10 米土地归入六种不同森林与土地利用类型的全球地图，也是欧盟毁林法规的关键基线。与此同时，我们还在分享一个早期时间序列，追踪这些森林 2017 至 2025 年间逐年的变化，包括天然林被种植园或农场取代的位置。用户首次能够在全球范围以 10 米精度逐年查看：不仅森林在哪里消失，还有什么取代了它——木材种植园、木本作物农场还是其他土地。

## 为什么「森林覆盖」还不够

所有森林都能储存碳，而且森林整体上是世界大多数陆地动植物物种的家园。但森林的生态价值也取决于它的历史：一片从未被砍伐过的原生林，其碳储量和生物多样性远高于每隔十来年就采伐一次的单树种木材种植园。

大多数全球地图只标明是否有树木存在。这对试图保护天然林的人是一个挑战。例如，欧盟《零毁林产品条例》（EUDR）要求咖啡、可可、棕榈油等产品不得源自 2020 年时是森林、随后被转为农业用地的土地。类似地，家具等木制品还必须不涉及森林退化：它们不能来自此后被转化为种植园林或人工种植林的原生林，也不能来自此后被转化为种植园林的天然更新林。因此，企业和监管者需要知道的不只是树木在哪里，还有它们构成的是哪种森林（原生还是再生，人工种植还是种植园，森林还是农场），以及森林被采伐后由什么取代。

去年，我们联合发布了 [《世界天然林 2020》](https://research.google/blog/separating-natural-forests-from-other-tree-cover-with-ai-for-deforestation-free-supply-chains/)，一幅 10 米分辨率的全球地图，将天然林与其他所有森林覆盖区分开来。它为帮助企业和监管者落实欧盟零毁林条例、支持大宗商品生产者履行不转化天然林的承诺提供了起点。那幅地图对每块土地回答一个问题：2020 年它是不是天然林？ForTy 更进一步，展示那里到底是哪种森林——从原生林到木材种植园再到木本作物——并且借助新的时间序列，展示这一分类如何逐年变化。

## ForTy 如何划分世界森林

具体而言，ForTy 依据联合国粮食及农业组织（FAO）的定义，把土地划分为六类：

1. 原生林（primary forest）：无明显人类干扰迹象的本地森林。
2. 天然更新林（naturally regenerating forest）：自行恢复生长的森林，例如在采伐或火灾之后。
3. 人工种植林（planted forest）：由人栽种或播种、按长周期经营管理的森林。
4. 种植园林（plantation forest）：速生、集约经营的树木农场，通常为单一树种。
5. 木本作物与农林复合（tree crops and agroforestry）：种植木材以外作物的农场，如油棕、橡胶、可可或水果。
6. 其他土地（other land）：其余一切土地，从草地、农田到城市和水域。

![世界地图，展示按原生林、天然更新林、人工种植林、种植园林和农林复合划分的全球森林类型。](https://lh3.googleusercontent.com/wAQ6wnzu6Lr-VMuS6ielTWpKEcpB2PkjN0XTdby80-NtefdPj9-ZKCrVPk-CSPuZ6GN8B4sScphV7sUd9dwrgprBrijy8wj3Z9fIv7eg2QAcMUMGPA=w1440-h810-n-nu)

2020 年森林类型图。每种颜色表示每平方公里内最常见的森林或土地类型。可在我们的 [Earth Engine 应用](https://nature-trace.projects.earthengine.app/view/forest-typology-2020)中以 10 米精度浏览。

训练我们的 ForTy 模型颇具挑战，因为这些类别部分取决于土地的使用方式，而不仅仅是它的外观。为了让模型学会区分，我们构建了一个大规模森林类型样本集，包含约 170 万个标注地点，来源包括专家调查、国家和区域数据集，以及对模型易错地点的针对性复核。模型采用为遥感数据的挑战量身定制的架构，并以 [AlphaEarth Foundations 嵌入](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL)作为关键输入——这是对每个 10 米像素多年卫星观测的数据紧凑汇总——从而能够捕捉种植模式、生长周期和采伐节奏等微妙线索。

![五张卫星图像，分别展示不同森林类别：天然更新林、原生林、人工种植林、种植园林和木本作物/农林复合。](https://lh3.googleusercontent.com/l0vzsdd-HHJUPQaQCHx4yzAOG-ULvQ20EM0HypoHdYpj-LMesy8I_dHhGwGtxjY1mRfa44OkiD_An7SgiHHXfaKQhgelgfZcdHWd9aPLGg_0wGyshw=w1440-h810-n-nu)![五张卫星图像，分别展示不同森林类别：天然更新林、原生林、人工种植林、种植园林和木本作物/农林复合。](https://lh3.googleusercontent.com/DXeFT7pXdtFFuJZZ1J5faBxrXdkh8D4RXX3LZy592ZkN1hySD6Kr6WkqrcaE5dkj4IVAx1UPOPZlrB8ZfYxNNuSIqmZaLHrSWLHCijYHp0qWx481ulk=w1440-h810-n-nu)

从上方俯瞰，这五类森林和木本作物可能颇为相似。ForTy 能够识别把它们区分开来的结构与季节模式上的细微差异，并在全球地图数据库中准确归类。影像来源：© Google Earth、Maxar Technologies、Airbus。

## 检验这幅地图

地图只有让人信服才有用。因此，我们与 IIASA 和 WRI 合作，在全球随机抽取的 9,000 多个地点上对 ForTy 进行了验证。在每个地点，两名受训专家研究高分辨率影像和多年的卫星记录，判断那里实际是哪种土地类型。ForTy 有 90% 的情况选对了森林类型，区分森林与非森林土地的准确率为 95%，优于其他全球森林地图。

在准确率之外，我们知道全球保护并没有放之四海皆准的方案。ForTy 不是对某块土地给出非此即彼的标签，而是为每个类别提供概率分数，让用户能够根据区域语境和具体应用所需的精度权衡来调整分类。例如，一家在 EUDR 下评估毁林风险的公司可能设置严格的阈值，只接受模型高度确定的像素，以规避监管风险；而一位估算森林总面积的研究者可能会使用完整的概率谱，以获得对潜在景观更完整的图景。

## 从时间切片到变化的故事

单一年份的地图是有用的基线，但森林在变化。我们新发布的早期版本[时间序列](https://nature-trace.projects.earthengine.app/view/forest-typology)对 2017 至 2025 年的每一年应用了类似方法。它不仅显示森林在哪里消失、在哪里恢复，还显示了发生了哪种变化：例如天然林变成了木材种植园，或弃耕地在缓慢重生成森林。

这种区分很重要，因为一些最重要的变化很难从太空发现。当天然林被采伐并作为种植园重新种上树木时，土地很快又会变绿，标准的森林覆盖地图可能捕捉不到这种变化。ForTy 的时间序列让这些隐藏的变化——无论损失还是增加——变得可见。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

## 下一步

发表于《科学数据》（*Scientific Data*）的森林类型 2020 地图与新的时间序列，现已在 Google Earth Engine 上以开放许可证免费提供。我们希望政府、企业、保护组织和科学家利用它们帮助构建零毁林供应链、把森林资金引向最需要的地方，并保护最重要的天然林。未来几个月，我们将与合作伙伴和用户一起持续改进时间序列，也欢迎告诉我们你的使用方式。ForTy 是我们 [AI for Nature（AI 服务自然）](https://deepmind.google/blog/mapping-modeling-and-understanding-nature-with-ai/)研究[组合](https://developers.google.com/earth-engine/datasets/publisher/nature-trace)的一部分，该组合还包括绘制森林丧失驱动因素、预测毁林风险、模拟全球物种分布以及实地监测生物多样性。ForTy 也是 [Google Earth AI](https://ai.google/earth-ai/) 的最新成员——这是 Google 的地理空间模型与数据集集合，旨在帮助应对地球最关键的环境挑战。

[浏览森林类型 2020 地图](https://nature-trace.projects.earthengine.app/view/forest-typology-2020)[浏览时间序列](https://nature-trace.projects.earthengine.app/view/forest-typology)[下载数据](https://plus.figshare.com/articles/dataset/_i_Forest_Typology_2020_v1_i_/32288616)[在 Earth Engine 中使用](https://developers.google.com/earth-engine/datasets/catalog/projects_nature-trace_assets_forest_typology_forest_typology_2020_v1_0_collection)

## 致谢

这项工作由 Google DeepMind 与 Google Research 联合世界资源研究所和国际应用系统分析研究所共同完成。我们要感谢论文共同作者 Anton Raichuk、Peter Potapov、Myroslava Lesiv、Matthew Overlan、Mélanie Rey、Ravindran Rajakumar、Michelangelo Conserva、Radost Stanimirova、Michelle Sims、Sarah Carter、Elizabeth Goldman、Yuchang Jiang、Linus Scheibenreif、Ivelina Georgieva、Maria Shchepashchenko、Steffen Fritz、Nicholas Clinton、Dan Morris 和 Drew Purves，以及帮助改进地图的信任测试者。
