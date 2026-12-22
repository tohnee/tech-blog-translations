---
title: "AI 究竟消耗多少水和电？"
title_en: "How much water and electricity does AI use?"
date: 2026-12-09
source: https://openai.com/index/how-much-water-and-electricity-does-ai-use/
crawled: 2026-12-10
category: "Global Affairs"
translated: 2026-12-22
---

# AI 究竟消耗多少水和电？

> 原文：[How much water and electricity does AI use?](https://openai.com/index/how-much-water-and-electricity-does-ai-use/) · OpenAI 博客

[阅读报告](https://cdn.openai.com/pdf/inference-energy-and-water-use.pdf)

自四年前推出 ChatGPT 以来，人们一直想知道：AI 回答一个问题究竟要消耗多少水和电。

早期的一些估算称，生成一封 100 字的电子邮件，耗水量相当于[一瓶水](https://www.washingtonpost.com/technology/2024/09/18/energy-ai-use-electricity-water-data-centers/)；生成一段五秒的 AI 视频，耗电量相当于[微波炉](https://www.technologyreview.com/2025/05/20/1116327/ai-energy-usage-climate-footprint-big-tech/)运行一个多小时。最近，各 AI 公司公布的数字要小得多，比如处理一次典型提示词仅消耗[五滴水](https://cloud.google.com/blog/products/infrastructure/measuring-the-environmental-impact-of-ai-inference)。

那么，究竟哪个数字才对？为什么这些数字相差如此之大？

简而言之，不同的研究衡量的对象不同。有些研究只看直接消耗——即运行数据中心并为其冷却所需的水和电——另一些研究还包括间接消耗——比如发电厂为发电而消耗的水。而且每项研究所用的假设、地点和能源来源都不相同。

正因如此，我们想基于真实请求以及处理这些请求的数据中心的记录，给出我们对 2026 年 7 月在 ChatGPT 和 Codex 中回答一次查询实际消耗多少水和电力的最佳估算。[1](https://openai.com/index/how-much-water-and-electricity-does-ai-use/#citation-bottom-1)我们相信，这是业界首项同时报告数据中心耗水量和为回答 AI 查询而发电所耗水量的研究。

你可以在此阅读[完整技术报告](https://cdn.openai.com/pdf/inference-energy-and-water-use.pdf)，下面我们分享其中的要点：

## 我们的发现

这听起来也许显而易见，但回答一次 ChatGPT 或 Codex 查询所需的水和电力，取决于查询本身。如果你在彻底重构代码，所消耗的资源会远远多于向 ChatGPT 询问菜谱建议。

因此，我们对每项指标都报告三个数字：中位数，即典型查询（一半查询的消耗更少，一半更多）；平均值；以及第 90 百分位数，其中包含了一些最大的查询。

一次查询计为一个请求，加上回答它所需的一切（即多个步骤、网络搜索、图像、音频），再加上为提供该服务所需的冷却和备用设备。另外，由于各个中位数是分别统计的，而不是同一次查询的不同部分，因此不应把它们相加。

电力：

- **中位数**：0.33 瓦时，大约相当于一台电视机 15 秒的耗电量。
- **平均值**：2.9 瓦时，略多于两分钟的电视用电。
- **第 90 百分位数**：2.7 瓦时，约为两分钟的电视用电。

数据中心耗水：

- **中位数**：0.002 毫升，约为一粒芝麻大小的一滴水。
- **平均值**：0.97 毫升，约为五分之一茶匙。
- **第 90 百分位数**：1.0 毫升，同样约为五分之一茶匙。

发电耗水（仅限美国站点）：[2](https://openai.com/index/how-much-water-and-electricity-does-ai-use/#citation-bottom-2)

- **中位数**：0.91 毫升，约为五分之一茶匙。
- **平均值**：11 毫升，略多于两茶匙。
- **第 90 百分位数**：11 毫升，略多于两茶匙。

排放（仅限美国站点）：

- **中位数**：0.15 克 CO₂ 当量，大约相当于一辆汽油车行驶两英尺的排放量。
- **平均值**：1.5 克，约相当于行驶 20 英尺。
- **第 90 百分位数**：1.5 克，约相当于行驶 20 英尺。

电力的中位数与平均值相差很大，是因为有一小部分耗时长的重负载任务——比如让 Codex 根据实验数据选出最有希望的候选药物——耗电远多于典型查询。这拉高了平均值，某些情况下甚至高过了第 90 百分位数。

用水量的差异更大，部分原因是我们研究中的数据中心使用不同的冷却系统。有些采用闭环冷却，反复循环使用同一批水，持续耗水量极小。另一些则通过蒸发来冷却，这会消耗水，但用电可能更少。我们的数字反映的正是这种混合情况。

## 累加起来是多少

瓦时、毫升和克 CO₂ 很难让人有直观感受，尤其是在谈论不止一次查询的时候。所以我们试着把事情变得更直观一些：

### 数据中心的用水

以下比较按体积计算，不包括发电所消耗的水。

- **一瓶半升装的水**：约 250,000 次中位数查询，或 500 次第 90 百分位数查询。
- **洗一次澡（约 60 升）**：3000 万次中位数查询，或 60,000 次第 90 百分位数查询。
- **普通美国人一天的家庭用水（约 310 升）**：1.55 亿次中位数查询，或 310,000 次第 90 百分位数查询。[3](https://openai.com/index/how-much-water-and-electricity-does-ai-use/#citation-bottom-3)

**ChatGPT 用多少水？**

典型（中位数）现场用水量：每次 ChatGPT 查询 0.002 毫升。1 个方格 = 500 次查询。1 个区块 = 50,000 次查询。一瓶水，500 mL，250,000 次查询。煮意面用水，6 杯，700,000 次查询。洗一次澡，60 升，3000 万次查询。

| 活动 | 数量 | 相当于多少次 ChatGPT 查询 |
| --- | --- | --- |
| 一瓶水 | 500 mL | 250,000 次查询 |
| 煮意面用水 | 6 杯 | 700,000 次查询 |
| 洗一次澡 | 60 升 | 3000 万次查询 |

[交互式图表](https://openai.com/index/how-much-water-and-electricity-does-ai-use/#chart-4mFudE5DCvqAMi4DtCTbRS)

### 电力

- **微波炉运行一分钟**：51 次中位数查询，或约 6 次平均值查询。
- **煮一壶咖啡**：364 次中位数查询，或约 40 次平均值查询。
- **用电动烘干机烘干一机衣物**：9,700 次中位数查询，或约 1,100 次平均值查询。[4](https://openai.com/index/how-much-water-and-electricity-does-ai-use/#citation-bottom-4)

**ChatGPT 用多少能源？**

典型（中位数）用电量：每次 ChatGPT 查询 0.33 瓦时。一次中位数 ChatGPT 查询所消耗的能源。1 个区块 = 100 次查询。微波炉加热 1 分钟，≈17 Wh，51 次查询。煮一壶咖啡，≈120 Wh，364 次查询。电动烘干机烘干一机衣物，≈3,200 Wh，约 9,700 次查询。

| 活动 | 数量 | 相当于多少次 ChatGPT 查询 |
| --- | --- | --- |
| 微波炉加热 1 分钟 | ≈17 Wh | 51 次查询 |
| 煮一壶咖啡 | ≈120 Wh | 364 次查询 |
| 电动烘干机烘干一机衣物 | ≈3,200 Wh | 约 9,700 次查询 |

[交互式图表](https://openai.com/index/how-much-water-and-electricity-does-ai-use/#chart-6Gt96UqxrQjX4zx4VCyuF4)

### 排放

美国驾驶者平均每天行驶约 22 英里。这段行驶产生的 CO₂e，大约与为 58,000 次中位数查询（或约 5,800 次平均值查询）发电所产生的排放相当。[5](https://openai.com/index/how-much-water-and-electricity-does-ai-use/#citation-bottom-5)

### 大规模来看

假设有 10 亿次查询，其构成与我们研究中的相同，那么其用电量将不到美国家庭电视机在平均一天内用电量的 3%。[6](https://openai.com/index/how-much-water-and-electricity-does-ai-use/#citation-bottom-6)

## 我们仍不清楚的地方

这项研究是我们迄今为止对 AI 资源消耗最清晰的一次审视，但它并未回答所有问题。

- **这是一个样本。** 我们的数据仅覆盖我们推理容量的四分之一略多。就我们核查过的指标而言，所研究的数据中心与我们其余机群相当，但在其他方面可能存在差异。
- **电网耗水与排放数据仅限美国。** 我们没有其他地区可比的电网数据。
- **排放反映的是当地电网，而非清洁能源采购。** 就 Google 的站点而言，若计入我们的供应商所购买的可再生能源，排放量可降低 89%。
- **这只是一个时间切片。** 这些是单月的数字，而模型、芯片和使用情况都在变化。
- **它并不完整。** 标题中的数字不包括训练（就最近的一个旗舰模型而言，到目前为止预训练摊到每次查询约为 2.43 瓦时，随着模型服务的查询增多，这一数字还会下降）、API 流量、数据中心建设或芯片制造。
- **它衡量的是查询，而不是社区。** 这项研究没有展示我们的总足迹，也没有展示某个特定数据中心如何影响一个社区的水源供应或电网。由于我们是租用容量而非自建，我们没有这方面的数据。

## 我们如何改进

这些数字并非一成不变：我们的效率一直在提升。

**每次查询的平均能耗**

| 月份 | 每次查询的平均能耗（Wh） |
| --- | --- |
| 2026-03 | 3.9529467390401214 |
| 2026-04 | 3.2256313413025643 |
| 2026-05 | 3.1685848278452706 |
| 2026-06 | 3.261539914977493 |
| 2026-07 | 2.904753986662123 |

[交互式图表](https://openai.com/index/how-much-water-and-electricity-does-ai-use/#mean-energy-per-turn)

**每次查询的平均现场用水量**

| 月份 | 每次查询的平均现场用水量（mL） |
| --- | --- |
| 2026-03 | 1.9145685657209994 |
| 2026-04 | 1.462880959411379 |
| 2026-05 | 1.163550648316804 |
| 2026-06 | 1.2561315024761983 |
| 2026-07 | 0.9694829999228096 |

[交互式图表](https://openai.com/index/how-much-water-and-electricity-does-ai-use/#mean-onsite-water-per-turn)

从 3 月到 7 月，每次查询的平均用电量下降了 27%，数据中心的平均用水量下降了 49%，尽管平均每次查询使用的 token 更多了。这主要来自我们软件方面的改进。当然，随着更多人使用我们的产品并向它们提出更多要求，总用量仍可能增长。

我们如何建设同样重要。对于我们设计的每一个数据中心，用水方案都反映当地条件，包括在合理之处采用闭环冷却或低耗水冷却。

这些选择涉及权衡——不用水的冷却可能耗用更多电力，而发电又会在别处消耗水——这也是我们同时衡量直接消耗和间接消耗的原因之一。在能源方面，我们为项目所需的电网升级和电力服务付费，并与公用事业公司合作，在不把成本转嫁给当地用户的前提下支持可靠的电力供应。

## 未来的方向

如果你住在一个数据中心附近，或者附近有一个正在建设的数据中心，你很可能有另一个问题：那一个数据中心会用多少水和电？根据我们的[《全国社区公约》](https://cdn.openai.com/pdf/community-compact.pdf)，我们拥有并运营的每一个未来数据中心都将制定定制用水计划，并且我们将公开报告我们的实际用水量。

在一些数据中心园区，目标将是回补的水多于其消耗的水。例如，在得克萨斯州米拉姆县（Milam County），OpenAI 与 SB Energy 的目标是通过支持当地的水资源保护和修复，在开始运营的头五年内实现“水正效益”（water positive）。在威斯康星州华盛顿港（Port Washington）的 Project Lighthouse，Oracle 和 Vantage 也在努力实现同样的目标。

人们关心运行 AI 需要消耗什么，这是理所应当的。通过衡量我们的消耗与排放，我们将能够做出更好的决策，并为用户、社区和政策制定者提供所需的信息，让他们也能这样做。

- [2026](https://openai.com/news/?tags=2026)
- [ChatGPT](https://openai.com/news/?tags=chatgpt)
- [Codex](https://openai.com/news/?tags=codex)

## 脚注

1. 流量数据为匿名化的推理请求元数据，例如 token 数、套餐类型以及处理该请求的站点。
2. 间接耗水与排放仅针对美国站点进行分析。能源与直接耗水则来自全球站点的一个样本。
3. 来源：平均淋浴用水（[EPA 2017](https://www.epa.gov/sites/default/files/2017-02/documents/ws-ourwater-shower-better-learning-resource_0.pdf)），家庭每日用水量（[USGS, Estimated Use of Water in the United States in 2015](https://pubs.usgs.gov/circ/1441/circ1441.pdf)，Circular 1441，2018 年，第 22 页及表 6：人均每日 82 美制加仑）。
4. 来源：1,000 W 微波炉，见 [Wirecutter 的最佳平价微波炉之选](https://www.nytimes.com/wirecutter/reviews/best-microwave/)；煮咖啡，见 [Silicon Valley Power](https://www.siliconvalleypower.com/residents/save-energy/appliance-energy-use-chart)；电动烘干机根据 [EIA RECS 调查数据](https://www.eia.gov/consumption/residential/data/2020/index.php?view=microdata)计算得出。
5. 来源：平均每日行驶里程（[FHWA, Summary of Travel Trends: 2022 National Household Travel Survey](https://www.fhwa.dot.gov/policyinformation/2022Summary_of_Travel_Trends_Report.pdf#page=23)，2024 年 1 月，表 2-9，第 16 页：每位驾驶者每天 21.84 英里的车辆行驶里程）。
6. 美国能源信息署（U.S. Energy Information Administration），[Table CE5.1b, “Detailed household site electricity end-use consumption, part 2: totals, 2020”](https://www.eia.gov/consumption/residential/data/2020/c%26e/pdf/ce5.1b.pdf)，2020 Residential Energy Consumption Survey（2024 年 3 月修订），第 5 页，“All homes”行。据报告，使用最多的电视机、第二台和第三台电视机在 2020 年共耗电 25.2 + 9.1 + 3.7 = 38.0 十亿千瓦时，折合每天（366 天）103.8 百万千瓦时。
