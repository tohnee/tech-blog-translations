---
title: "缓解电网拥堵"
title_en: "Easing power grid congestion"
source: https://deepmind.google/blog/canos-pst-and-canos-switch-easing-power-grid-congestion/
site: deepmind
date: 2026-12-11
authors: The Energy Grids Team
crawled: 2026-12-22
translated: 2026-12-22
---

# 缓解电网拥堵

> 原文：[Easing power grid congestion](https://deepmind.google/blog/canos-pst-and-canos-switch-easing-power-grid-congestion/) · Google DeepMind

介绍两种帮助在毫秒级时间内缓解电网拥堵的新方法。

今天，我们介绍两个新的机器学习模型 [CANOS-PST](https://arxiv.org/pdf/2612.08029) 和 [CANOS-Switch](https://doi.org/10.48550/arXiv.2612.11860)，它们可以帮助电网运营者以传统工具所需时间的一小部分来缓解电力拥堵。通过寻找更聪明的绕开瓶颈输送电力的方式，这些模型可以支撑更经济、更可靠、更清洁的能源。

随着电力需求增长，电网面临一个问题：即使拥有足够的电力满足需求，也常常缺乏把电力输送到所需之处的输电容量。这个问题被称为拥堵：每条输电线只能承载有限的电力，超过这一限值线路就会开始过热。由于哪怕一条过载线路都会威胁整个电网的安全，运营者必须采取行动应对拥堵，例如削减或调整电厂出力。

这些行动往往代价高昂：2025 年，美国电网拥堵成本[超过 170 亿美元](https://www.researchgate.net/publication/388034154_Grid-enhancing_technologies_for_clean_energy_systems)，而欧洲的拥堵管理费用在 2024 年估计达到 [89 亿欧元](https://cms-production.auroraer.com/wp-content/uploads/2025/12/The-State-of-European-Power-Grids%E2%80%94A-Meta-Analysis-.pdf)。不幸的是，消费者常常要承担这些成本，或是直接体现在账单上，或是间接通过供应合同中内置的溢价。

在日常运行中，运营者通常通过对发电计划做临时调整来缓解拥堵：压低瓶颈一侧的出力，同时在另一侧抬升。虽然存在无需这种成本的电力改道方法，但它们往往太慢，难以用于实践。CANOS-PST 和 CANOS-Switch 正是针对这一权衡：在基于现实网络的模拟中，我们的模型在毫秒级时间内找到路由选择——比常规方法快若干数量级，且不依赖代价高昂的发电调整。

## 攻克能源电网拥堵

电网常常存在未开发的容量：只有少数线路过载，而邻近线路仍有裕度。电网运营者可以采用两种策略把电力转移到这些不拥堵的线路上：潮流控制（power flow control），即引导每条输电线上的电力流量；以及拓扑优化（topology optimization），即改变电网的连接方式。我们的模型专注于操控实现这两种方法的硬件：用于潮流控制的移相变压器（phase-shifting transformer，PST），以及通过开合变电站内连接来实现拓扑优化的开关。

调整一台 PST 或一个开关会影响整个网络，并可能在电网中产生更广泛的影响。传统优化器能够追踪这些影响，但它们必须在海量可能的设置组合中同时求解交流电的物理过程。由于这一过程非常缓慢，即使现有硬件本可以消除瓶颈，运营者仍会退而求其次，采用昂贵的发电机调整。

[CANOS-PST](https://arxiv.org/abs/2612.08029) 和 [CANOS-Switch](https://arxiv.org/abs/2612.11860) 是物理约束模型，能够以足够快的速度求解这些优化问题，满足现实世界的电网规模。

两个模型都以电网快照作为输入，特征包括整体布局以及特定节点的需求和发电量。随后，它们通过图神经网络与内嵌的可微分潮流求解器相配合，预测物理上有效的电网控制设置——CANOS-PST 输出 PST 设置，CANOS-Switch 输出变电站开关的开合状态——这意味着它们能够准确建模和预测电力在网络中的流动。

我们在仿照美国现实输电网络构建的合成数据集以及 [ARPA-E 电网优化竞赛](https://arpa-e.energy.gov/programs-and-initiatives/view-all-programs/go-competition)的数据上测试了这两个模型。在一个拥有一千多个变电站、数千条线路和 29 台 PST 的合成网络上，CANOS-PST 将线路总过载削减了 31%，与传统优化器持平，但快了 2–3 个数量级。在一个配备 15 个开关的类似网络上，CANOS-Switch 将过载削减 21%——是快速近似求解器（10%）的两倍多，与较慢的精确优化器（20%）相当——加速幅度也相近。

这些结果表明，我们的模型可以通过研究数千种优化 PST 设置和网络拓扑的可能场景来帮助电网运营者——这类分析对传统优化器而言太慢而无法完成。

## 携手合作，产生现实影响

CANOS-PST 和 CANOS-Switch 是我们日益壮大的电网机器学习工具家族的一部分，它们建立在我们优化机组调度以降低成本的 [CANOS 模型](https://arxiv.org/abs/2403.17660)之上。

把求解时间降到毫秒级，改变了电网工具能做的事。短期来看，它可以帮助运营者在不浪费清洁电力、不增加消费者成本的情况下清除日常瓶颈。长期来看，它可以通过证明可再生能源项目不会受制于拥堵，从而打开更多可再生能源选择。例如，当规划者运行模拟以筛查新建太阳能或风电场提案的拥堵情况时，一个原本可能被否决的项目，可以通过对 PST 或开关的精细控制得到容纳。传统方法对这种筛查过程而言太慢，而 CANOS-PST 和 CANOS-Switch 可以帮助发掘那些未开发的容量。

从研究走向实际电网运行仍有大量工作要做。这两个新模型分别控制 PST 和开关，而真实的控制室需要协同协调多种类型的设备。把这一方法扩展到联合协调更多电网控制手段，是释放现有线路更多容量的自然下一步。在任何模型部署到控制室之前，都必须由领域专家进行评估，开展严格的离线测试并与实际运行进行对比。

我们期待与输电系统运营者、能源研究者以及更广泛的电力系统社区合作。结合我们在能源[天气预报](https://deepmind.google/science/weathernext/)方面的工作，我们希望这些工具为人人享有可靠、经济、清洁的电力开辟新的道路。如有问题，请联系：[canos-grid-ai@google.com](mailto:canos-grid-ai@google.com)

[阅读 CANOS-PST 论文](https://arxiv.org/pdf/2612.08029)[阅读 CANOS-Switch 论文](https://doi.org/10.48550/arXiv.2612.11860)
