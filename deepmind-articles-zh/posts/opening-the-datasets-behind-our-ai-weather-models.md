---
title: "开放我们 AI 天气模型背后的数据集"
title_en: "Opening the datasets behind our AI weather models"
source: https://deepmind.google/blog/opening-the-datasets-behind-our-ai-weather-models/
site: deepmind
date: 2026-11-13
authors: WeatherNext team
crawled: 2026-12-22
translated: 2026-12-22
---

# 开放我们 AI 天气模型背后的数据集

> 原文：[Opening the datasets behind our AI weather models](https://deepmind.google/blog/opening-the-datasets-behind-our-ai-weather-models/) · Google DeepMind

我们发布 PARDIG 和 SatWeave，帮助研究者和开发者构建新的天气、水文与气候应用。

理解并预测地球的天气与水循环，首先要看我们此刻观测地球的能力如何。卫星和地面仪器持续而细致地监测着这颗星球。但要把这些原始测量转换为连贯的全球图景并快速提供使用，是一项重大的科学与工程挑战。

今天，我们发布两个基础数据集——SatWeave 和 PARDIG——支持全球社区构建天气、水文与气候应用。这两个数据集都是我们最近发布的 [WeatherNext 3](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/introducing-weathernext-3/) 模型取得进步的关键。SatWeave 是一个地球静止卫星影像的全球镶嵌图，为模型提供云系与风暴发展实况。PARDIG 是一个基于 AI 的全球降水数据集，用于训练模型的降水预报。我们将同时开放两个数据集的历史档案和实时数据流，供研究者和开发者用于建模及下游应用。

## SatWeave：来自太空的统一地球视图

SatWeave 融合了五颗卫星的影像，它们覆盖地球的不同区域：GOES-East 和 GOES-West、Meteosat 0 和 Meteosat Indian Ocean，以及 Himawari。由于每颗卫星使用不同的地图投影、文件格式、传感器和扫描周期（从 10 到 30 分钟不等），要拼出一张连贯的全球地图并不容易。大多数现有的全球合成图会丢弃不兼容的部分，只提供四个或更少的通道，或者每几小时才更新一次。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

SatWeave 将六颗地球静止卫星的观测融合为一幅全球镶嵌图，涵盖 17 个可见光、水汽和红外通道。

SatWeave 每小时更新一次，因此 WeatherNext 3 得以产出新的全球预报——相比之下，基于每六小时刷新一次的分析数据初始化的模型则做不到。我们将开放这条每小时更新的实时数据流，以及跨度超过十年的历史档案。

我们已将 SatWeave 用于 WeatherNext 3 的中期天气预报，同时也热切期待与更广泛的研究和开发者社区一起探索太阳能发电、野火监测等预报应用。

## PARDIG：全球范围精确、高分辨率的降水

降水影响着从食物和供水到洪水与干旱风险的一切，然而在全球范围内精确追踪降水仍是一大难题。地面雷达和密集的雨量计网络可以提供高质量数据，但并非在所有地区都可用或覆盖良好。

为弥合这一缺口，我们开发了 PARDIG（Precipitation AI Reanalysis: Densely Inferred GPM，降水 AI 再分析：稠密推断 GPM）。PARDIG 构建于与 WeatherNext 3 相似的 AI 架构之上，直接在 NASA 全球降水测量（GPM）核心观测卫星的稀疏星载雷达观测上训练，以 SatWeave 影像和 ECMWF 的大气场作为输入。其成果是一张高度精确的全球降水图：时间分辨率 15 分钟、空间分辨率约 10 公里，平均延迟约五小时更新。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

2025 年 7 月得克萨斯丘陵地带山洪期间的逐小时降雨，对比地基 NOAA MRMS 雷达（左，约 1 km）、近实时的 PARDIG（中，约 10 km）与 IMERG-Final（右，约 10 km）。

我们在美国、欧洲和日本的三大大陆雷达网络以及全球超过 36,000 个气象站上对 PARDIG 进行了评估。在所有分析过的降雨率区间，PARDIG 都优于领先的全球基线，包括 NASA 的 IMERG-Final——一个对无数应用都极其重要的研究级降水估计数据集。在小到中强度降水上，PARDIG 的逐小时降水探测技巧相比 IMERG-Final 提升超过 30%。它在捕捉极端降水方面尤其有效——而这正是现有全球产品难以探测的情形。

![三张图表，比较三种模型（PARDIG（近实时）、IMERG-Final、IMERG-Early）在美国、欧洲和日本的小雨、中雨、大雨强度下的降水探测技巧（CSI）。在所有地区，PARDIG 模型始终表现出最高准确率。](https://lh3.googleusercontent.com/P6lvX3pIN1jLx_j7byAX0u2Oo7Li51SvMofLoQLEo5qzK0j29XK7ltohjO40_nZRstZakysVVycXgnIU0QLYzwJKh7RcTCdBBTJ6BdQIXuV6eQkzGg=w1440)![三张图表，比较三种模型（PARDIG（近实时）、IMERG-Final、IMERG-Early）在美国、欧洲和日本的小雨、中雨、大雨强度下的降水探测技巧（CSI）。在所有地区，PARDIG 模型始终表现出最高准确率。](https://lh3.googleusercontent.com/n0mrNQGfGNHYAiV3nbqrSMB7PJeuJSrn8S_dsX1YDyzECjWVs_xMpJ59McIfrgr75a7n9uePl3ptnpjQ0V-eux2J6PdVQsNiLvdC46y1FDgvJ-4YCA=w1440)

2016 至 2023 年间针对美国、欧洲和日本地基雷达网络评估的逐小时降水探测技巧（临界成功指数，CSI）。降水强度阈值以对数刻度绘制，范围 0.2 至 25 mm/h，坐标轴上标注了小雨（0.3 mm/h）、中雨（2.5 mm/h）和大雨（20 mm/h）。

由于 PARDIG 直接向卫星学习，而非仅仅依赖地面测量，我们预计它在地球上的任何地方都能保持可靠的准确性——即使在缺乏此类地面测量的区域也不例外。

连同实时数据流，我们还将开放 PARDIG 自 1999 年至 2026 年的历史档案。WeatherNext 3 已将 PARDIG 用于中期天气预报，而我们同样期待与社区合作，支持大家为洪水、滑坡和干旱构建更好的模型——尤其是在没有稠密地基雷达网络的地区。

## 赋能天气与气候生态系统

SatWeave 与 PARDIG 的实时和历史数据集现已在 Google Cloud Storage 上开放。PARDIG 的历史目录也可以在 Google Earth Engine 中获取。作为 Google [Earth AI](https://ai.google/earth-ai/) 产品组合的最新成员，我们希望这些数据集能赋能世界各地的研究者，开拓连接天气观测与关键现实世界应用的新途径。

## 了解更多

[WeatherNext 开发者文档](https://developers.google.com/weathernext)[访问历史数据与实时数据](https://developers.google.com/weathernext)[阅读 PARDIG 研究论文](https://arxiv.org/abs/2611.13941)[访问 PARDIG 历史档案](https://earthengine.google.com/)

## 致谢

这项工作由 Google DeepMind 和 Google Research 的多个团队完成，并与 Google Cloud 和 Google Geo 合作。我们感谢那些以开放的卫星计划和数据集使这项工作成为可能的机构，包括 ECMWF、NASA、JAXA、NOAA、EUMETSAT、KMA、JMA、KNMI 和 Synoptic Data。
