---
title: "用 SSD Expert Pack 在消费级硬件上运行 DeepSeek‑V4‑Flash 和 Kimi‑K3"
title_en: "Running DeepSeek‑V4‑Flash and Kimi‑K3 on Consumer Hardware with SSD Expert Pack"
author: "WiCi AI Team, SGLang Team"
date: "August 29, 2026"
source: https://lmsys.org/blog/2026-08-29-sglang-ssd-expert-pack/
translated: 2026-12-22
previewImg: /images/blog/sglang-ssd-expert-pack/expert-pack-layout.png
type: blog
---

# 用 SSD Expert Pack 在消费级硬件上运行 DeepSeek‑V4‑Flash 和 Kimi‑K3

> 原文：[Running DeepSeek‑V4‑Flash and Kimi‑K3 on Consumer Hardware with SSD Expert Pack](https://lmsys.org/blog/2026-08-29-sglang-ssd-expert-pack/) · LMSYS Blog · WiCi AI Team, SGLang Team

WiCi AI 团队, SGLang 团队 2026 年 8 月 29 日

本页目录

- [1. 引言：把 VRAM 问题变成存储问题](#1-引言把-vram-问题变成存储问题)
- [MoE 计算是稀疏的，但模型容量不是](#moe-计算是稀疏的但模型容量不是)
- [容量成本差异](#容量成本差异)
- [SGLang 的 SSD Expert Pack 方案](#sglang-的-ssd-expert-pack-方案)
- [2. 为什么原生 GGUF 加载路径不够用](#2-为什么原生-gguf-加载路径不够用)
- [为什么原生 GGUF 不能直接使用专家级 O\_DIRECT](#为什么原生-gguf-不能直接使用专家级-o_direct)
- [3. Expert Pack：按专家组织权重](#3-expert-pack按专家组织权重)
- [连续的专家布局](#连续的专家布局)
- [直接 I/O 要求对齐](#直接-io-要求对齐)
- [4. 关键优化：移除 page cache -> pinned memory 拷贝](#4-关键优化移除-page-cache---pinned-memory-拷贝)
- [传统的缓冲 I/O](#传统的缓冲-io)
- [使用直接 I/O 的 Expert Pack](#使用直接-io-的-expert-pack)
- [5. GPU/VRAM 缓存：让工作集靠近计算](#5-gpuvram-缓存让工作集靠近计算)
- [6. 实验设置](#6-实验设置)
- [7. 正确性边界](#7-正确性边界)
- [8. 性能结果](#8-性能结果)
- [DeepSeek-V4-Flash 对比 Baseline](#deepseek-v4-flash-对比-baseline)
- [Kimi-K3 对比 llama.cpp](#kimi-k3-对比-llamacpp)
- [专家缓存命中率与 SSD 流量](#专家缓存命中率与-ssd-流量)
- [9. 详细复现](#9-详细复现)
- [9.1 DeepSeek-V4-Flash：SGLang 与 Ollama](#91-deepseek-v4-flashsglang-与-ollama)
- [9.2 Kimi-K3：SGLang 与 llama.cpp](#92-kimi-k3sglang-与-llamacpp)
- [10. 条件与限制](#10-条件与限制)
- [SSD 容量与准备时间](#ssd-容量与准备时间)
- [直接 I/O](#直接-io)
- [缓存与负载](#缓存与负载)
- [当前功能边界](#当前功能边界)
- [11. 结论](#11-结论)

> SGLang 把 SSD-LLaMA 的核心思路带进了 MoE 推理：把装不进 VRAM 和主机 RAM 的路由专家放在 NVMe SSD 上，只加载路由器选中的专家，并通过 Expert Pack 布局、直接 I/O、pinned 暂存、异步 H2D 传输和 GPU 缓存，把 SSD 容量变成一个实用的后备存储层。

## 1. 引言：把 VRAM 问题变成存储问题

DeepSeek-V4-Flash 和 Kimi-K3 的总参数容量远远超过单张消费级 GPU 的 VRAM。因此，传统部署方式需要多张 GPU，或者数百 GB 乃至有时数 TB 的主机内存。这一容量要求在前沿模型能力与本地硬件之间竖起了一道很高的壁垒。

SGLang 基于 SSD 的 Expert Pack 路径采用了不同的做法。路由专家权重留在 NVMe SSD 上。路由器为每个 token 只激活一小部分专家，因此运行时只会把尚未被缓存的选中专家搬到 GPU。Expert Pack 把每个「层/专家」对的权重重组为一个可直接寻址的连续专家块。运行时用直接 I/O 把该专家块读入一个对齐的 pinned 主机缓冲区，再异步传输到 GPU 缓存。

这条路径改变的是模型权重的存储与交付方式，而不是模型的计算。它不会剪除、替换、合并或跳过被选中的专家，也不会降低专家 Top-K。最终得到的是一种实用的方法，可以在一台配备 Intel Ultra5 230F CPU、32 GB 内存、一块 TiPro9000 2 TB 磁盘和一张 32 GB VRAM 的 RTX 5090 的机器上，运行 DeepSeek-V4-Flash 以及经过验证的纯文本 Kimi-K3 路径。

### MoE 计算是稀疏的，但模型容量不是

专家混合（Mixture-of-Experts, MoE）模型把前馈网络拆分成许多专家。路由器为某个 token 给各专家打分之后，只有一小部分专家会参与该 token 的计算，其余专家对这个 token 而言处于空闲状态。

路由器的选择会随 token 和提示词而变化。因此，尽管任一时刻只有一个小的工作集处于活跃状态，完整的专家池必须始终可用。量化可以缩小制品体积，却不能消除存储专家池的需要。于是，MoE 推理具有两个不同的特性：

- 单个 token 的计算是稀疏的；
- 必须存储和交付的专家总容量非常大。

这正是 SSD 能成为有用后备存储层的原因。它提供的容量远大于消费级 VRAM 或 RAM，而现代 PCIe 5.0 NVMe SSD 提供的顺序带宽足以让一条经过精心设计的交付路径成为可行方案。只有当布局、读取路径和缓存策略都匹配专家级的访问模式时，SSD 容量才会变成可执行的模型内存。

### 容量成本差异

一组容量成本对比让这种取舍一目了然。下面图中的数字只是按容量计算的下界，并非完整的系统价格：

![DeepSeek-V4-Flash 与 Kimi-K3 的容量成本对比（对数坐标）](/images/blog/sglang-ssd-expert-pack/price.png)

这张图并不意味着 SSD 与 DRAM 具有相同的延迟，也不意味着只买一块 SSD 就足以运行模型。它说明的是：把完整的专家池放进 VRAM 或 DRAM 很快就会变得不切实际，而用 SSD 提供容量、用一个有界的 GPU 缓存承载活跃工作集，则可以大幅降低硬件门槛。

### SGLang 的 SSD Expert Pack 方案

SSD-LLaMA 的核心思想是把 SSD、RAM 和 VRAM 作为一个由运行时控制的存储层级来管理。完整的专家池留在大容量层，而有限的 VRAM 保留观测到复用率最高的那些专家。

SGLang 的 Expert Pack 在 SGLang 的 MoE 运行时内部实现了这一思想中以专家为中心的最重要的部分：

1. Expert Pack 把每个「层/专家」对变成一个可独立寻址的连续专家块。
2. `O_DIRECT` 与对齐的 pinned 缓冲区消除了额外的页缓存暂存拷贝。
3. 一个按字节预算的 LFU/LRU GPU 缓存保留会被复用的完整专家。

当前的 SGLang 路径并不声称复现了 SSD-LLaMA 论文中的每一个机制。SGLang 的实现是以 GPU 为中心的：pinned 主机内存只是一个有界的传输暂存区，而不是一个持久化的主机专家缓存；当前特性也不需要论文中的 CPU 专家执行或无损 CUDA 解压缩。把这一区别讲清楚，可以让功能边界更加明确。

## 2. 为什么原生 GGUF 加载路径不够用

在原始的 GGUF 或多分片张量布局下，一个专家的 gate、up 和 down 权重可能位于文件的不同区域。因此，一次路由器命中就可能触发多次小读取、张量名查找和暂存操作。

显式的按需读取避免了投机性预取，却把完整的 SSD 与 H2D 延迟暴露在当前 MoE 层的关键路径上。路由器算出结果之后，GPU 必须等待被选中的专家。预取可以隐藏一部分延迟，但它有两个根本性的局限：

- 正确的专家仍可能到达得太晚，因为路由结果只有在上一步计算之后才知道；
- 错误的预测会消耗 SSD 带宽、暂存空间和 GPU 缓存容量，之后仍然必须读取真正被选中的专家。

因此，SGLang 首先改变专家的物理布局，然后降低每一次不可避免的缓存未命中的代价。

### 为什么原生 GGUF 不能直接使用专家级 O\_DIRECT

原生 GGUF 是一个面向张量的模型容器，而不是面向专家的直接 I/O 存储。它的元数据和张量负载都围绕单个张量来组织，单个专家的 `gate`、`up`、`down` 权重可能分散在不同的文件区域或多个分片之中。原始加载路径通常使用解析器、`mmap` 或带缓冲的文件读取，因此应用看到的是可换页的、由页缓存支撑的映射，而不是一个预先分配且对齐的 DMA 目标。

`O_DIRECT` 要求以下各项都由调用方控制：

- 与存储设备和文件系统约定对齐的文件偏移量；
- 与该约定对齐的读取长度；
- 由用户提供、地址同样对齐且适用于本次读取的缓冲区。

原生 GGUF 文件中任意一个张量切片都无法提供这种专家级约定。它的偏移量可能没有对齐，长度可能不是所需块大小的整数倍，而且一个专家所需的三个张量也不保证构成一段连续的范围。调用方可以带上填充、分别发起多次对齐的读取，然后在另一个缓冲区里重新拼装专家，但这样就放弃了主要收益：多次读取和额外的拼装工作又回来了，而原始的 mmap/页缓存路径依然无法把页缓存页本身用作 `O_DIRECT` 的目标。

Expert Pack 就是让直接 I/O 变得实用的离线转换。它把一个「层/专家」对的所有角色放进一个经过填充、对齐的专家块中，在清单（manifest）里记录其精确的偏移量和长度，并提供一个地址满足同一约定的 pinned 缓冲区。这样运行时就能读取并传输一个完整的专家，而无需要求原生 GGUF 布局表现得像直接 I/O 布局一样。

## 3. Expert Pack：按专家组织权重

### 连续的专家布局

SGLang Expert Pack v1 把一个 `(layer, expert)` 对视为一个完整的专家。一个 DeepSeek 专家包含 `gate`、`up`、`down` 三种角色。清单记录了每个角色的张量边界、格式、完整性信息和 pack 内偏移量。

逻辑布局如下：

![Expert Pack 的物理数据块布局：连续的专家字节流与显式的块对齐填充](/images/blog/sglang-ssd-expert-pack/expert-pack-layout.png)

运行时不会为了查找张量名而扫描文件。它从 pack 元数据推导出专家偏移量：

```
expert_offset = data_start
              + (layer * num_experts + expert) * expert_stride
```

专家块内部各角色的偏移量同样会经过校验。因此，一次清单查找就能解析出完整的专家读取范围。运行时可以根据 `read_splits` 把该范围拆分成有界数量的并行任务。

这一布局改变的是权重在 SSD 上的物理组织方式，而不是它们的张量内容、量化格式、路由决策或模型的数学运算。Kimi-K3 使用一个独立的 GGML Expert Pack 适配器。目前验证过的输入由 38 个 Q2\_K GGUF 分片组成；其路由专家的 gate/up 使用 Q2\_K，down 使用 Q3\_K。

### 直接 I/O 要求对齐

直接 I/O 不能像普通 `read()` 那样使用任意的文件偏移量、长度和用户缓冲区。SGLang 运行时会校验：

- 每个专家在 Expert Pack 中的偏移量；
- 每个读取范围的起点和长度；
- 每个 pinned 暂存缓冲区的地址。

当前实现检查 4096 字节对齐。如果 pack 或暂存缓冲区不满足该约定，初始化会直接失败，而不是在推理过程中悄悄回退到一条不受控制的路径。

## 4. 关键优化：移除 `page cache -> pinned memory` 拷贝

这是 Expert Pack 与传统文件读取路径之间最重要的差异之一。

### 传统的缓冲 I/O

传统文件读取通常要经过操作系统的页缓存：

![传统文件读取路径：先有一次从页缓存到 pinned 内存的同步拷贝，随后是异步 H2D](/images/blog/sglang-ssd-expert-pack/traditional_copy.png)

页缓存是由内核管理的文件缓存。它与 CUDA 可用于异步 H2D 的页锁定（page-locked）用户内存并不是一回事。要发起一次异步 H2D 传输，应用通常需要准备一个 pinned 缓冲区。因此，在 GPU 传输开始之前，文件数据必须先从页缓存拷贝到这个 pinned 缓冲区里。从应用的视角看，这次从页缓存到 pinned 内存的交接是一次同步的 CPU 内存拷贝：主机侧的暂存步骤必须先完成，H2D 操作才有有效的 pinned 源缓冲区。它本身并不是一次 `cudaMemcpyAsync` 操作。

这既不是 SSD 读取，也不是 H2D 传输，而是 CPU 在主机侧执行的一次额外的同步内存拷贝操作：它从页缓存支撑的内存中读出负载，再写入一个 pinned 暂存缓冲区。对于一个较大的专家，这意味着一次完整专家大小的读和一次同样大小的写，既消耗主机内存带宽，又在 GPU 传输得以继续之前引入了一次额外的从内核到用户态的暂存交接。

### 使用直接 I/O 的 Expert Pack

当 `direct_io=True` 时，SGLang 以 `O_DIRECT` 打开 Expert Pack，并把读取目标设为一个预先分配、已对齐的 pinned 暂存缓冲区：

![Expert Pack 直接 I/O 路径：一个对齐的 pinned 主机缓冲区在 MoE 计算之前为 GPU 专家缓存供给数据](/images/blog/sglang-ssd-expert-pack/expert_pack_copy.png)

读取目标本身就是 CUDA 所要求的 pinned 缓冲区，因此下面这个中间步骤被移除了：

```
page cache -> pinned memory
```

这并不是把那次拷贝实现得更快，而是把这次拷贝从数据路径中彻底移除了。一个简化的成本模型是：

```
Traditional path:
T = T(SSD -> page cache)
  + T(page cache -> pinned)
  + T(pinned -> GPU)
  + T(sync)

Expert Pack direct I/O:
T = T(SSD -> pinned)
  + T(pinned -> GPU)
```

`O_DIRECT` 并不会让 SSD 的物理带宽变大。它从端到端路径中移除了一次完整的主机内存遍历，这可以带来以下好处：

- 少一次主机内存的读和写，降低 CPU 与内存带宽压力；
- 少一次内核页缓存与用户态暂存之间的同步交接；
- 不会有大块专家负载污染页缓存、与无关数据争抢空间；
- 读取完成的专家块无需经过页缓存暂存拷贝即可进入 H2D 路径；
- 同一套专家级约定可被每个「层/专家」对复用。

关于移除页缓存拷贝的说法仅适用于 `direct_io=True`。当前的 SGLang Expert Pack 加载器以及 DeepSeek/Kimi 5090 启动器默认启用该选项。如果显式关闭直接 I/O，路径可能会重新经过页缓存，并再次出现一次额外的暂存拷贝。

## 5. GPU/VRAM 缓存：让工作集靠近计算

GPU 缓存正是把重复的专家访问变成本地 VRAM 命中的机制。Expert Pack 不是对单个张量片段做缓存：一个缓存条目包含一个 `(layer, expert)` 对的完整 `gate`/`up`/`down` 数据。把完整专家放在一起很重要，因为被选中的专家在计算时需要它的全部角色。只缓存其中一个角色，仍然会迫使其他角色被读取，并不能消除缓存未命中的代价。

该缓存按字节预算而不是按专家数量预算。由于不同模型和适配器的每个专家负载大小各不相同，运行时根据可用的 VRAM 预算推导出可用槽位的数量：

```
usable_vram = min(requested_cache, free_vram - reserve)
slot_count  = floor(usable_vram / expert_payload_bytes)
```

预留部分保护的是模型、CUDA 运行时、激活值以及其他非缓存分配所需的内存。如果算出的槽位数容不下一个完整的 top-k 工作集，初始化就会失败。这让缓存约定变得明确：缓存预算不得侵占当前 MoE 计算所需的内存。

缓存命中时，运行时直接复用驻留的专家，既不读取 Expert Pack，也不为该专家发起 H2D。如果之前的一次传输仍在进行中，会有一个 CUDA 事件保护消费方，使其不会观察到只安装了一部分的槽位。缓存未命中时，运行时选择一个牺牲槽位（victim slot），把完整专家读入一个可复用的 pinned 暂存缓冲区，再把专家拷贝到 GPU 槽位中，并且只有在传输事件就绪之后才发布该槽位。

替换策略结合了频率与时近性。运行时记录每个 `(layer, expert)` 被选中的频繁程度以及它最后一次被使用的时间。经常被选中的专家比冷门专家更难被逐出；在用处相近的条目之间，更早的条目是更好的牺牲者。当前 top-k 请求正在使用的活跃专家受保护而不会被逐出，因此缓存不会把它马上要执行的工作集逐出去。

源 Expert Pack 是不可变的。因此逐出一个 GPU 条目无需回写：专家总是可以根据记录的 SSD 偏移量重新构建。这使得 VRAM 缓存的管理比带脏数据的缓存更简单，并让替换策略专注于复用价值，而不是数据持久化。

运行时暴露了一些计数器，让缓存行为可以被度量：

- `cache_hits` 与 `cache_misses`；
- `cache_evictions`；
- `pack_read_bytes`；
- `h2d_bytes`；
- `fallback_count` 与 `io_errors`。

这些计数器可以把缓存问题与 I/O 问题区分开来。命中率低意味着 VRAM 预算或负载的局部性不足；而命中率良好但 `pack_read_bytes` 和 `h2d_bytes` 很高，则可能表明在某个阶段活跃集合大于缓存容量。`io_errors` 报告观测到的 I/O 失败，`fallback_count` 则是诊断遥测数据，其含义取决于一条带埋点的回退路径；两者都不是缓存性能指标。

当前的执行顺序把专家缓存未命中放在了它所服务的 MoE 计算的关键路径上。`acquire()` 把路由 ID 拷贝到 CPU，等待 SSD 读取的 future，入队专家级的 H2D 传输，并让当前 CUDA 流等待这些传输事件。只有当这些事件就绪之后，`apply()` 才会启动 MoE 内核。在交付阶段，不同缺失专家的读取与传输可以重叠进行，但当前路径不会把这一交付过程与消费这些专家的 MoE 计算重叠起来。

因此，当前路径的一个简化单步模型是：

```
T_step ~= T(miss delivery) + T(GPU compute)
```

其中，`T(miss delivery)` 包括路由 ID 的准备、SSD 读取、暂存、H2D 提交，以及让被选中专家可用所需的等待。在 GPU 缓存命中时，SSD 读取和 H2D 部分可以跳过。跨步骤的流水线可以改变这一模型，但这不属于这里所描述的执行路径。实际结果取决于 SSD 带宽、访问分布、缓存命中率、暂存槽位数量和专家形状。

## 6. 实验设置

我们在一台消费级机器上用 SGLang 的 SSD Expert Pack 路径评测了 DeepSeek-V4-Flash 和 Kimi-K3，配置为 Intel Ultra5 230F CPU、32 GB 内存、一块 TiPro9000 2 TB 磁盘和一张 32 GB VRAM 的 RTX 5090。该负载代表的是端点式推理而不是批量服务：十条固定请求逐条发送，上一条完成后才开始下一条。

测试集包含五条 Alpaca 请求和五条 MMLU 请求。两组对比都使用相同的提示词顺序、temperature 0、默认的 EOS 处理方式以及 200 token 的生成目标。结果部分报告了平均预填充速率与解码速率，以及 SGLang 的缓存命中率和 SSD 流量。精确的版本、文件准备过程和服务器命令都在结果之后给出。

Expert Pack 通过 `--load-format expert_pack` 显式选择；普通的 `auto`、`safetensors` 和 `gguf` 加载路径保持不变。DeepSeek-V4-Flash 和 Kimi-K3 的详细复现步骤见第 9 节。

## 7. 正确性边界

Expert Pack 是一种权重布局与交付优化，而不是近似推理算法。其正确性约定是：

- 路由器选中的每一个专家都会被执行；
- 专家 Top-K 保持不变；
- 被选中的专家不会被另一个驻留的专家所替代；
- 被选中的专家不会被剪除、跳过或合并；
- pack 和清单会按配置在结构、维度和密码学层面进行校验；
- `fallback_count` 与 `io_errors` 会被如实报告，而不是悄悄掩盖 I/O 失败。

验证表明，在多个提示词类别上，DeepSeek-V4-Flash 给出的答案与 Ollama 语义等价。Kimi-K3 与 200 token 的 SGLang 参考输出一致；全部 92 个路由层都以 `io_errors=0` 执行了 Top-16 专家。`fallback_count` 作为诊断遥测数据被保留下来，但当前路径并没有为每一种假想的回退都暴露带埋点的递增计数，因此零值并不被当作独立的正确性证明。正确性是由路由/输出审计以及 pack 结构检查来确立的。

## 8. 性能结果

所有 SGLang、Ollama 和 llama.cpp 的测量都使用第 9 节所记录的测试环境与版本。这些图描述的是在该硬件条件下的验证结果；token 数量以及各运行时特有的软件设置在每组对比中均保持所述状态。早先的汇总表格已不再使用；下图现在是 token 速率对比的权威呈现。

经过验证的权重文件与生成的 Expert Pack 所占用的空间如下：

| 模型 | 原始权重文件 | 权重大小 | Expert Pack 大小 |
| --- | --- | --- | --- |
| DeepSeek-V4-Flash | 一个 Ollama MXFP4 GGUF blob | 155.10 GB | 147.18 GB |
| Kimi-K3 | 38 个 Q2\_K GGUF 分片 | 1009.51 GB（约 1.01 TB） | 985.61 GB |

这些是经过验证的权重负载的文件大小。Pack 索引、锁、清单及其他元数据另计。

### DeepSeek-V4-Flash 对比 Baseline

这组对比使用十条共享请求：五条 Alpaca 和五条 MMLU。两个运行时对每条请求最多生成 200 个 token。图表报告了每个数据集的平均预填充与解码 token 速率。

![DeepSeek-V4-Flash：SGLang 对比 Baseline 在 Alpaca 和 MMLU 上的预填充与解码 token 速率](/images/blog/sglang-ssd-expert-pack/deepseek_v4_flash_sglang_vs_baseline_compare.png)

相对于 Baseline，SGLang 在 Alpaca 上的预填充提升了 2.28 倍，在 MMLU 上提升了 3.39 倍；解码分别提升了 6.92 倍和 6.55 倍。

各数据集的底层均值在下表中简要给出。速率单位为 token 每秒，是每个数据集中五条记录的算术平均值。

| 数据集 | Baseline 预填充 | SGLang 预填充 | 预填充增益 | Baseline 解码 | SGLang 解码 | 解码增益 |
| --- | --- | --- | --- | --- | --- | --- |
| Alpaca (n=5) | 1.108 | 2.532 | 2.28x | 0.288 | 1.992 | 6.92x |
| MMLU (n=5) | 1.223 | 4.141 | 3.39x | 0.282 | 1.846 | 6.55x |

### Kimi-K3 对比 llama.cpp

这组对比在两个运行时中使用相同的十条固定请求：五条 Alpaca 和五条 MMLU。两个客户端都使用 temperature 0 和默认的 EOS 处理方式；每条请求恰好生成 200 个补全 token，因此解码对比现在在提示词集合、停止行为和输出长度上都是匹配的。图表报告了每个数据集的平均预填充与解码 token 速率。

![Kimi-K3：SGLang 对比 llama.cpp 在 Alpaca 和 MMLU 上的预填充与解码 token 速率](/images/blog/sglang-ssd-expert-pack/kimi_k3_sglang_vs_llama_compare.png?v=20260904)

相对于 llama.cpp，SGLang 在 Alpaca 上的预填充提升了 6.96 倍，在 MMLU 上提升了 5.80 倍；解码分别提升了 3.30 倍和 3.52 倍。十请求汇总数据使用的是第 9 节所述的十条保留下来的请求记录。

### 专家缓存命中率与 SSD 流量

token 速率应当与缓存遥测数据一起解读。下面由 Python 生成的柱状图报告了按唯一键统计的 VRAM 缓存命中率以及每个生成 token 的平均 SSD 流量。`cache_hits` 和 `cache_misses` 统计的是 `acquire()` 在每次更新内对键去重后的唯一 `(layer, expert)` 键；它们并不是逐 token 的路由器边访问次数。缓存命中会省掉该专家的 SSD 读取和 H2D 传输。SSD 流量指标是跨预填充和解码的 `pack_read_bytes` 总量按请求取的未加权平均值，并以生成的补全 token 数归一化，因此它并不是仅解码阶段的流量。两张图都只展示 SGLang 的遥测数据，所以其中唯一的序列由周围的文字而非图例来标注。

![DeepSeek-V4-Flash：SGLang 的唯一键 VRAM 缓存命中率与每个生成 token 的平均 SSD 流量](/images/blog/sglang-ssd-expert-pack/deepseek_v4_flash_expert_cache_metrics.png)

DeepSeek 使用完整的十请求运行：五条 Alpaca 请求和五条 MMLU 请求，每条都带有 200 token 的补全。其按唯一键统计的 VRAM 缓存命中率在 Alpaca 上为 54.2%，在 MMLU 上为 46.4%。合并预填充与解码后的平均 SSD 流量，分别为每个生成 token 1.66 和 2.04 十进制 GB。

![Kimi-K3：SGLang 的唯一键 VRAM 缓存命中率与每个生成 token 的平均 SSD 流量](/images/blog/sglang-ssd-expert-pack/kimi_k3_expert_cache_metrics.png)

Kimi 的图使用了全部十条已完成的请求：五条 Alpaca 和五条 MMLU，每条都带有 200 token 的补全。按请求取的未加权唯一键 VRAM 缓存命中率分别为 17.0% 和 22.7%。对应的平均 SSD 流量（合并预填充与解码）为每个生成 token 22.10 和 27.63 十进制 GB。与 DeepSeek 的差异是在意料之中的：Kimi 的配置为 GPU 专家缓存预留了 5 GiB，而 DeepSeek 的运行预留了约 21 GiB，并且两个适配器的专家负载大小和路由行为也不相同。

这一提升并非来自某一个孤立的「更快的拷贝」原语，而是以下各项的综合效果：

1. Expert Pack 把分散的张量访问变成可寻址的连续专家读取；
2. 直接 I/O 移除了 `page cache -> pinned memory` 拷贝；
3. pinned 暂存为专家级 H2D 提供了一个与 CUDA 兼容的主机侧数据源，且无需页缓存暂存；
4. GPU 缓存在命中时跳过 SSD 读取和 H2D 传输。

## 9. 详细复现

本节给出结果表格之后的完整复现流程。两个小节使用相同的十条固定请求。它们是端点式测试：客户端按顺序发送十条 HTTP 请求，在发送下一条请求之前等待每条响应返回，并使用并发度 1。不使用任何请求批。

这些请求是五条 Alpaca 样本和五条 MMLU 样本，顺序如下：

| # | 样本 ID | 数据集 | 提示词 |
| --- | --- | --- | --- |
| 1 | `alpaca-37246` | Alpaca | 总结电影“Toy Story”的剧情。 |
| 2 | `mmlu-abstract_algebra-14` | MMLU | 回答这道选择题。选出正确选项并简要解释你的答案。  问题：求 n = 10 时 S\_n 中一个元素可能具有的最大阶。A. 6 B. 12 C. 30 D. 105 |
| 3 | `alpaca-50812` | Alpaca | 给定一组物品，建议一项有趣的活动。  输入：铅笔、纸、记号笔 |
| 4 | `mmlu-moral_disputes-8315` | MMLU | 回答这道选择题。选出正确选项并简要解释你的答案。  问题：按照 Hardin 的说法，“棘轮效应”指的是这样一个事实：A. 人口过剩并不影响贫困人口的数量。B. 人口过剩导致食物银行的建立，而这有助于遏制贫困率。C. 世界性的饥饿与贫困使人们承认了免于饥饿的权利。D. 用世界食物银行来养活饥饿者，会导致一系列不断升级的紧急状况。 |
| 5 | `alpaca-9907` | Alpaca | 把这个短语从西班牙语翻译成英语：El sol no brilla hoy。 |
| 6 | `mmlu-high_school_macroeconomics-3940` | MMLU | 回答这道选择题。选出正确选项并简要解释你的答案。  问题：政府借款产生的挤出效应最好被描述为 A. 紧缩性财政政策导致利率下降，进而引起 AD 右移。B. 扩张性财政政策导致利率上升，进而引起 AD 左移。C. 总统增加货币供给所产生的效应，这会降低实际利率并增加 AD。D. 听到央行行长说他或她认为经济正处于衰退之中，对经济产生的效应。 |
| 7 | `alpaca-40699` | Alpaca | 举一个可能存在于 AI 算法中的偏见的例子。 |
| 8 | `mmlu-professional_law-10971` | MMLU | 回答这道选择题。选出正确选项并简要解释你的答案。  问题：房主拥有一块处于自然状态、上面建有一座房屋的地产。该地产上没有任何形式的填土。邻居拥有东侧相邻的地产，修建了一条车道，其西边界沿着房主地产的边界。挖掘者把车道挖了五英尺深。土地开始沿着挖掘线下沉，房主约三英尺的土地塌进了车道，致使她的这部分地产失去了用处。房主要求邻居填土以支撑侵蚀造成的损坏。这并未做到，侵蚀继续发生。房主提起诉讼，请求发布禁令，强制邻居修建并维护一堵挡土墙。法院会判原告/房主胜诉吗？A. 会，因为挖掘是一种异常危险的活动，邻居对违反义务造成的任何损害承担绝对责任。B. 会，因为每一位土地所有者都有权让其土壤在自然状态下获得侧向支撑。C. 不会，因为邻居没有进入相邻的土地，所有挖掘都限于他自己的土地。D. 不会，侧向支撑权是一项普通法权利，几乎在所有州都已被成文法废除，该权利已不复存在。 |
| 9 | `alpaca-34440` | Alpaca | 为一家餐厅设计一道包含以下食材的菜品。  输入：三文鱼、牛油果、菠菜 |
| 10 | `mmlu-jurisprudence-6660` | MMLU | 回答这道选择题。选出正确选项并简要解释你的答案。  问题：以下哪一个是反对伦理相对主义敌视人权的最有力的论证？A. 功利主义 B. 共同体主义。C. 认知主义。D. 实证主义。 |

每条请求都使用 temperature 0、默认的 EOS 处理方式以及 200 token 的目标。客户端记录每条请求的提示词 token 数、补全 token 数、TTFT/预填充计时和解码计时。第 8 节中的表格报告的是每个数据集中五条请求的算术平均值。

在下面的 SGLang 命令中，`model-meta` 是一个轻量级目录，存放用于初始化服务器的模型配置和分词器元数据。它并不是原始的 GGUF 权重文件。原始 GGUF 仍然是源制品，Expert Pack 则提供路由专家负载；加载器通过 `source_path`、`pack_path` 和清单把两者连接起来。

### 9.1 DeepSeek-V4-Flash：SGLang 与 Ollama

#### 版本与负载

SGLang 的运行使用分支 `support_deepseek-v4_and_kimi-k3_on_ssd` 上的提交 `81c9f837f19ff8dfe1a9fcd1abfc6069dd28d2ec`。基线使用 Ollama `0.33.1`，其托管的 llama.cpp 运行器位于提交 `d222767c7`。双方都串行运行上述十条请求，一次一条，并使用相同的采样设置。

#### 启动 Ollama 基线服务器

在拉取模型和发送请求之前，先启动 Ollama 服务：

```
OLLAMA_HOST=127.0.0.1:11435 ollama serve >/tmp/deepseek-ollama.log 2>&1 &
```

#### 准备

1. 在基线服务运行的情况下，从 [Ollama 模型页面](https://ollama.com/frob/deepseek-v4-flash-0731) 拉取经过验证的 DeepSeek-V4-Flash MXFP4 GGUF blob，并用 `ollama show --modelfile` 获取其本地文件路径。对应的模型卡片是 [Hugging Face 上的 DeepSeek-V4-Flash-0731](https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash-0731)：

   ```
   ollama pull frob/deepseek-v4-flash-0731
   ollama show --modelfile frob/deepseek-v4-flash-0731
   ```

   记录的 blob SHA-256 为 `947ac34c08c0e5c5752ac76398f934b3b6b4075cfe915ba43dd5ac754900a4cd`，Ollama 清单 SHA-256 为 `882b1398c0ca4e7ec8ca0a501fd8c4372f780f690536a3ec17ffc75306569ed3`。
2. 安装 SGLang 代码检出，并手动构建 DeepSeek Expert Pack。为 `--model-config` 指定一份匹配的 DeepSeek 模型配置 JSON：

   ```
   cd /path/to/sglang-latest-deepseek-v4-kimi-k3-ssd
   python3 -m pip install -e 'python'
   python3 tools/expert_pack/prepare_deepseek_pack.py \
     --gguf /path/to/deepseek-v4-flash-0731.gguf \
     --model-config /path/to/deepseek-v4-flash-config.json \
     --safety-margin-gib 16
   ```

   这会在源 GGUF 旁边创建或复用 `DeepSeek-V4-Flash.expert-pack` 及其 `DeepSeek-V4-Flash.expert-pack.manifest.json`。
3. 校验生成的 Pack，并创建服务器使用的元数据。该命令不会启动服务；由于 Pack 已在上一步构建完成，校验阶段会直接复用它而不会重新构建：

   ```
   python3 examples/runtime/deepseek_v4/benchmark_deepseek_5090.py \
     --gguf /path/to/deepseek-v4-flash-0731.gguf \
     --validate-only
   ```

   生成的元数据文件存放在 `${XDG_CACHE_HOME:-$HOME/.cache}/sglang-expert-pack/deepseek-v4-flash/<fingerprint>/model-meta/` 下：`config.json`、`generation_config.json`、`tokenizer.json`、`tokenizer_config.json` 和 `metadata.json`。

   这里的 `<fingerprint>` 是一个由源 GGUF 状态和准备格式推导出的短哈希。它在本地生成，用于隔离不同源文件的制品；它既不是固定的模型名，也不是一个需要下载的目录。

#### 启动 SGLang

以下是直接使用 Expert Pack 的服务器命令。哈希值在启动前从生成的清单中读取。

```
GGUF=/path/to/deepseek-v4-flash-0731.gguf
ARTIFACT_DIR=${XDG_CACHE_HOME:-$HOME/.cache}/sglang-expert-pack/deepseek-v4-flash/<fingerprint>
MODEL_META="$ARTIFACT_DIR/model-meta"
PACK_PATH="$(dirname "$GGUF")/DeepSeek-V4-Flash.expert-pack"
MANIFEST_PATH="$(dirname "$GGUF")/DeepSeek-V4-Flash.expert-pack.manifest.json"
STATS_PATH="$ARTIFACT_DIR/deepseek-v4-expert-pack.stats.json"
SOURCE_SHA256="$(jq -r '.source.sha256' "$MANIFEST_PATH")"
OLLAMA_MANIFEST_SHA256="$(jq -r '.model.model_identity_sha256 // .model.ollama_manifest_sha256' "$MANIFEST_PATH")"
CONFIG_SHA256="$(jq -r '.model.config_sha256' "$MANIFEST_PATH")"

python3 -m sglang.launch_server \
  --model-path "$MODEL_META" \
  --tokenizer-path "$MODEL_META" \
  --trust-remote-code \
  --load-format expert_pack \
  --model-loader-extra-config "{\"pack_path\":\"$PACK_PATH\",\"manifest_path\":\"$MANIFEST_PATH\",\"source_path\":\"$GGUF\",\"source_sha256\":\"$SOURCE_SHA256\",\"ollama_manifest_sha256\":\"$OLLAMA_MANIFEST_SHA256\",\"config_sha256\":\"$CONFIG_SHA256\",\"cache_vram_mib\":21504,\"cache_vram_reserve_mib\":2048,\"stage_slots\":12,\"read_splits\":4,\"direct_io\":true,\"stats_flush_interval\":43,\"stats_path\":\"$STATS_PATH\"}" \
  --attention-backend dsv4 \
  --tp-size 1 --ep-size 1 \
  --disable-cuda-graph --disable-flashinfer-autotune \
  --disable-shared-experts-fusion --skip-server-warmup \
  --max-running-requests 1 --mem-fraction-static 0.96 \
  --watchdog-timeout 1800 --host 127.0.0.1 --port 30001
```

向正在运行的 Ollama `/api/generate` 端点发送同样的十行数据。保留下来的客户端使用 `num_predict=200`、`temperature=0`、固定随机种子，并且一次只发一条请求；它会写出结果表格所使用的逐请求 JSONL 记录和汇总。

### 9.2 Kimi-K3：SGLang 与 llama.cpp

#### 版本与负载

SGLang 的运行使用同一个提交 `81c9f837f19ff8dfe1a9fcd1abfc6069dd28d2ec`。基线使用 llama.cpp 提交 `5fff128451d7603857597ee1fc18ac1dfb90f148`。上述十条 Alpaca/MMLU 请求在两个运行时上都以串行方式逐条发送，并使用 temperature 0、默认的 EOS 处理方式和 200 token 的目标。

#### 准备

1. 从 [Blackfrost-AI/KIMI-K3-Q2\_K-GGUF-ABLITERATED](https://huggingface.co/Blackfrost-AI/KIMI-K3-Q2_K-GGUF-ABLITERATED) 下载 38 个纯文本的 Q2\_K GGUF 分片：

   ```
   hf download Blackfrost-AI/KIMI-K3-Q2_K-GGUF-ABLITERATED \
     --include "KIMI-K3-MXP4-DERISKED-Q2_K-*.gguf" \
     --local-dir /path/to/kimi-k3
   ```
2. 从 [记录版本的 moonshotai/Kimi-K3](https://huggingface.co/moonshotai/Kimi-K3/tree/9f62e4e9fffbd0a83ddd60e1c209d828994b3569) 下载分词器和配置文件：

   ```
   hf download moonshotai/Kimi-K3 \
     config.json tokenizer_config.json generation_config.json \
     tokenization_kimi.py encoding_k3.py tiktoken.model \
     --revision 9f62e4e9fffbd0a83ddd60e1c209d828994b3569 \
     --local-dir /path/to/kimi-k3-tokenizer
   ```
3. 手动构建 Kimi Expert Pack。`--gguf` 指向第一个带编号的分片；脚本会自动发现该目录下全部 38 个分片。Kimi 的模型配置就是下载的、包含 `text_config` 的 `config.json`：

   ```
   cd /path/to/sglang-latest-deepseek-v4-kimi-k3-ssd
   python3 tools/expert_pack/prepare_kimi_pack.py \
     --gguf /path/to/kimi-k3/KIMI-K3-MXP4-DERISKED-Q2_K-00001-of-00038.gguf \
     --model-config /path/to/kimi-k3-tokenizer/config.json \
     --safety-margin-gib 2
   ```

   这会在 GGUF 分片旁边创建 `KIMI-K3-MXP4-DERISKED-Q2_K.expert-major.pack`。它是一个独立的 GGML Expert Pack；经过验证的路由专家 gate/up 使用 Q2\_K，down 使用 Q3\_K。
4. 创建 SGLang 所需的模型元数据和清单。该准备模式不会启动服务：

   ```
   python3 examples/runtime/kimi_k3/benchmark_kimi_k3_5090.py \
     --gguf /path/to/kimi-k3/KIMI-K3-MXP4-DERISKED-Q2_K-00001-of-00038.gguf \
     --max-new-tokens 200 --direct-io --read-splits 1 --prepare-only
   ```

   它会在 `${XDG_CACHE_HOME:-$HOME/.cache}/sglang-expert-pack/kimi-k3/<fingerprint>/` 下创建 `model-meta/` 和 `kimi-k3-expert-pack.manifest.json`。元数据目录包含改写后的文本配置和复制过来的分词器文件。清单记录了分片清单、张量布局、Pack 索引、模型配置以及分词器哈希。一次正常的基准运行还会额外创建统计 JSON、报告 JSON 和服务器日志。

#### 启动 SGLang

```
GGUF_DIR=/path/to/kimi-k3
PACK_PATH="$GGUF_DIR/KIMI-K3-MXP4-DERISKED-Q2_K.expert-major.pack"
ARTIFACT_DIR="${XDG_CACHE_HOME:-$HOME/.cache}/sglang-expert-pack/kimi-k3/<fingerprint>"
MODEL_META="$ARTIFACT_DIR/model-meta"
MANIFEST_PATH="$ARTIFACT_DIR/kimi-k3-expert-pack.manifest.json"
STATS_PATH="$ARTIFACT_DIR/kimi-k3-expert-pack.stats.json"

python3 -m sglang.launch_server \
  --model-path "$MODEL_META" \
  --tokenizer-path "$MODEL_META" \
  --trust-remote-code \
  --load-format expert_pack \
  --model-loader-extra-config "{\"pack_path\":\"$PACK_PATH\",\"manifest_path\":\"$MANIFEST_PATH\",\"cache_vram_mib\":5120,\"cache_vram_reserve_mib\":1536,\"stage_slots\":16,\"read_splits\":1,\"direct_io\":true,\"stats_flush_interval\":92,\"stats_path\":\"$STATS_PATH\",\"verify_pack_sha256\":false}" \
  --tp-size 1 --ep-size 1 \
  --disable-cuda-graph --disable-shared-experts-fusion \
  --disable-radix-cache --mamba-radix-cache-strategy no_buffer \
  --disable-overlap-schedule --skip-server-warmup \
  --chunked-prefill-size 64 --watchdog-timeout 1800 \
  --max-running-requests 1 --mem-fraction-static 0.98 \
  --host 127.0.0.1 --port 30001
```

#### 启动 llama.cpp 基线服务器

启动固定版本的 llama.cpp 构建，并启用 CPU 专家执行：

```
/path/to/llama.cpp/build/bin/llama-server \
  -m /path/to/kimi-k3/KIMI-K3-MXP4-DERISKED-Q2_K-00001-of-00038.gguf \
  -ngl -1 --cpu-moe --host 127.0.0.1 --port 8081 \
  -t 16 -tb 16 --threads-http 16 -np 1 -c 4096 \
  --no-warmup --metrics \
  --log-file /path/to/kimi-k3-llama-cpp/server.log
```

llama.cpp 客户端把同样的十条提示词逐条发送到 `/completion`，使用 `cache_prompt=false`、`temperature=0` 和 `n_predict=200`。

## 10. 条件与限制

### SSD 容量与准备时间

Expert Pack 需要额外的 SSD 容量。该 PR 记录称，构建 DeepSeek-V4-Flash pack 预计需要 5-10 分钟，到首次运行就绪大约需要 8-15 分钟。在保留下来的测量中，Kimi-K3 pack 的构建耗时 29 分 42 秒，到首次就绪大约需要 35-45 分钟。38 个 Kimi 源分片和生成的 Expert Pack 总共占用约 1.814 TiB；这些测量使用的是 TiPro9000 2 TB 磁盘，而在实际部署中建议使用 4 TB SSD 以留出余量。

### 直接 I/O

`O_DIRECT` 需要平台支持，并且要求文件偏移量、读取长度和用户缓冲区地址都对齐。SGLang 在运行时初始化期间会以失败关闭（fail closed）的方式处理。如果平台不支持直接 I/O，或者 pack 不满足对齐约定，那么结果不应被描述为直接 I/O 的性能。

### 缓存与负载

- 更小的 GPU 缓存会造成更多未命中，使 SSD 读取和 H2D 传输更频繁地落在关键路径上。
- 提示词或负载分布的变化会改变热门专家，因此某一请求的热门集合并不保证适用于每一种负载。
- 如果完整的专家池已经能装进 GPU 内存，Expert Pack 就增添了一条不必要的数据路径，不是合适的部署模式。
- 如果负载以 GPU 计算为主，移除主机拷贝带来的收益可能会被计算时间掩盖。
- 如果 SSD 的随机读性能、排队情况或热稳定性不佳，增大 `read_splits` 和暂存槽数量可能带来的是排队和内存压力，而不是吞吐量。

### 当前功能边界

该特性专注于路由专家的 SSD 交付与 GPU 缓存。它不提供 SSD KV 缓存卸载，也不改变请求调度。它是一条需要显式启用的 Expert Pack 路径，而不是对所有 SGLang 模型加载格式的全局替代。

## 11. 结论

SSD Expert Pack 并不是简单地用一块更慢的磁盘去替代 GPU 内存。它围绕 MoE 推理的稀疏访问模式重新设计了权重交付方式：

```
router selects a small set of experts
  -> Expert Pack resolves their offsets
  -> O_DIRECT reads into aligned pinned buffers
  -> expert-level asynchronous H2D fills the GPU cache
  -> the complete expert becomes available for computation
```

移除 `page cache -> pinned memory` 拷贝是一个很容易被忽略的细节，但它是一项实实在在的端到端优化。传统路径先读入操作系统页缓存，再把负载拷贝到 CUDA 可用的 pinned 内存中。借助直接 I/O，Expert Pack 直接用预先分配的 pinned 缓冲区作为读取目标，从而去掉了那次完整的主机内存搬运和同步交接。

这就是 SGLang 把 SSD-LLaMA 的核心思想应用到真实的 DeepSeek-V4-Flash 和 Kimi-K3 集成中的方式：完整的专家池留在大容量 SSD 上，一个有界的 GPU 缓存保留当前的工作集，运行时只搬运路由器选中的专家。超大规模的 MoE 模型不再需要堆叠足以装下完整模型的 VRAM 或 DRAM，而是可以在一块消费级 GPU 搭配一块高速 NVMe SSD 的配置上运行。
