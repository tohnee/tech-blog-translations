---
title: "MiniMax 开源 MFlashKV：国产 SSD 将 KV 缓存成本降低约 99%"
title_en: "MiniMax Open-Sources MFlashKV: Chinese-Made SSDs Cut KV Cache Costs by About 99%"
date: 2026-12-07
source: https://www.minimax.io/blog/mflashkv-open
crawled: 2026-12-10
translated: 2026-12-10
---

# MiniMax 开源 MFlashKV：国产 SSD 将 KV 缓存成本降低约 99%

> 原文：[MiniMax Open-Sources MFlashKV: Chinese-Made SSDs Cut KV Cache Costs by About 99%](https://www.minimax.io/blog/mflashkv-open) · MiniMax

今天，我们开源为 MiniMax M4 提供支撑的高性能基础设施模块 MFlashKV。加速器可以通过它直接向远端 NVMe SSD 发出异步读写请求，访问 KV 缓存块。

![MFlashKV 概览，展示了估算的 KV 缓存容量成本及 14.2 毫秒的输出 token 耗时中位数。](https://file.cdn.minimax.io/public/mflashkv-overview-1-1796705006025.png?x-oss-process=image/format,webp)

许多大语言模型使用稀疏注意力加速推理，KV 缓存中因此同时存在热块和冷块。

MFlashKV 基于预填充与解码分离（PD 分离）架构，是一套完整的生产级方案。它能在解码端从 SSD 动态加载 KV 块，**扩大 KV 缓存总容量，并显著降低每个请求平均占用的高带宽内存（HBM）**。在高并发智能体会话中，**运行时并发请求上限提高后，解码节点的峰值输出 token 吞吐量也随之提高。**

![对比使用 SSD、DRAM 和 HBM 存放 KV 缓存时，各 rank 在不同批大小下的解码吞吐量。](https://file.cdn.minimax.io/public/mflashkv-architecture-2-1796705006025.png?x-oss-process=image/format,webp)

我们将 MFlashKV 中面向长上下文推理开发的远端 NVMe SSD 读写引擎开源。MFlashKV 使用 MSA2（MiniMax Sparse Attention 2）提前两层选出的 KV 块。**这样，加速器可以在模型继续计算的同时，从 SSD 池批量读取所需数据。**

在 MiniMax M4 测试中，由 SSD 支撑的 KV 缓存在每个输出 token 耗时等指标上与全 HBM 基线持平。

**国产 SSD 方案的每 GB 成本比 HBM 低约 99.4%，大幅降低了行业对 HBM 和 DRAM 的依赖。**

![GPU HBM、主机 DRAM 和 NVMe SSD 每 GB KV 存储的历史成本。SSD 比 HBM 低 99.4%。](https://file.cdn.minimax.io/public/mflashkv-cost-comparison-3-1796705006025.png?x-oss-process=image/format,webp)

*单位成本基于 2026 年 11 月的平均价格。*

**MFlashKV 现已支持华为昇腾 950DT。开源实现让昇腾 AIV 核心通过 UDMA 直接向本地 NVMe SSD 发起批量读写。**

源代码和论文均已在 GitHub 上发布。

- [MFlashKV](https://github.com/MiniMax-AI/MFlashKV)
- [MFlashKV：面向高性能稀疏注意力服务的大语言模型与存储基础设施协同设计](https://github.com/MiniMax-AI/MFlashKV/blob/main/docs/MFlashKV-MiniMax.pdf)

我们相信，更强的智能不一定依赖更多、更昂贵的硬件。模型架构与基础设施的协同创新仍有很大探索空间。我们希望这次开源发布为社区探索高效训练、长上下文推理和不同硬件生态提供新的基础。

智能，与每个人同行。

![MiniMax 动画标识，配有「Intelligence with Everyone.」字样。](https://file.cdn.minimax.io/public/mflashkv-closing-4-1796705006025.gif?x-oss-process=image/format,webp)
