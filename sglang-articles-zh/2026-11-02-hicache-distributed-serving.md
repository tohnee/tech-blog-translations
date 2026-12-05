---
title: "HiCache：跨多种并行策略与分布式推理服务"
title_en: "HiCache Across Multi-Parallelism and Distributed Serving"
author: "Zhangheng Huang, Shunkang Zhang, Shangming Cai, Yanbo Yang, Ke Bao, Chao Shi, Zhiqiang Xie, Shuwen Wang, Tingwei Huang, Zhiyang Huang, Ishan Dhanani"
date: "November 2, 2026"
source: https://lmsys.org/blog/2026-11-02-hicache-distributed-serving/
translated: 2026-12-05
previewImg: /images/blog/hicache-distributed-serving/cover.jpg
type: blog
---

# HiCache：跨多种并行策略与分布式推理服务

> 原文：[HiCache Across Multi‑Parallelism and Distributed Serving](https://lmsys.org/blog/2026-11-02-hicache-distributed-serving/) · LMSYS Blog · Zhangheng Huang, Shunkang Zhang, Shangming Cai, Yanbo Yang, Ke Bao, Chao Shi, Zhiqiang Xie, Shuwen Wang, Tingwei Huang, Zhiyang Huang, Ishan Dhanani

Zhangheng Huang, Shunkang Zhang, Shangming Cai, Yanbo Yang, Ke Bao, Chao Shi, Zhiqiang Xie, Shuwen Wang, Tingwei Huang, Zhiyang Huang, Ishan Dhanani 2026 年 11 月 2 日

本页目录

- [1. CP × HiCache：基于页的 KV 分片](#1-cp--hicache-page-based-kv-sharding)
- [1.1 逻辑基数树与页归属](#11-logical-radix-tree-and-page-ownership)
- [1.2 读取分片 KV：逐层收集](#12-reading-sharded-kv-gather-one-layer-at-a-time)
- [1.3 HiCache 集成：先恢复各分片再收集](#13-hicache-integration-restore-each-shard-before-gathering)
- [1.4 性能实践](#14-performance-practices)
- [2. PP × HiCache：让各阶段的缓存操作保持一致](#2-pp--hicache-keeping-cache-operations-consistent-across-stages)
- [2.1 主机缓存：协调异步传输](#21-host-cache-coordinating-asynchronous-transfers)
- [2.2 外部存储：就缓存前缀达成一致](#22-external-storage-agreeing-on-the-cached-prefix)
- [3. 投机解码 × HiCache](#3-speculative-decoding--hicache)
- [4. 统一 KV 缓存布局：在兼容的拓扑之间复用](#4-unified-kv-cache-layout-reuse-across-compatible-topologies)
- [5. P/D × HiCache：解码侧前缀复用](#5-pd--hicache-decode-side-prefix-reuse)
- [结语](#closing-perspective)
- [用 `rank_consensus_checker` 调试](#debugging-with-rank_consensus_checker)
- [致谢](#acknowledgements)

智能体化负载会反复把冗长且基本不变的历史记录发送给模型。基数树缓存复用在 GPU 显存中的前缀 KV 缓存，而 [HiCache](https://lmsys.org/blog/2025-09-10-sglang-hicache/) 把这种复用扩展到主机内存和外部存储。在生产环境中，这套机制还必须与并行、投机解码和预填充-解码分离（prefill-decode disaggregation）协同工作。这要求各 rank 之间的缓存决策保持一致、草稿状态能够被恢复，并且本地缓存复用与远程 KV 传输之间能够相互协调。

本文说明 HiCache 如何应对这些要求：

- **上下文并行（Context Parallelism，CP）**：在存储与恢复 KV 页时保持一份共享的逻辑前缀，并始终把页放在其归属 rank 上。
- **流水线并行（Pipeline Parallelism，PP）**：在异步传输各自独立完成的情况下，让各阶段的缓存决策保持一致。
- **投机解码**：在恢复目标模型缓存的同时，一并恢复草稿模型所需的状态。
- **统一 KV 布局**：让存储的 KV 缓存在相互兼容的并行配置之间共享。
- **预填充-解码分离（Prefill-decode disaggregation，P/D）**：复用解码侧的前缀，使预填充只需传输缺失的 KV。
- **调试**：用 `rank_consensus_checker` 定位各 rank 之间不一致的缓存决策。

在生产推理服务中，讯飞 Astron MaaS 团队把流水线并行、预填充-解码分离与 MTP 结合起来，服务 GLM-5.1/5.2 CodingPlan 负载。请求通常包含 30K 到 200K 个输入 token，部分达到 1M。没有 HiCache 时，该部署的缓存命中率约为 30%，用户需要长时间等待响应。该团队报告称，加入带外部存储的 HiCache 后，命中率提升到 95%，TTFT 中位数降到 3 秒以下。

## 1. CP × HiCache：基于页的 KV 分片

上下文并行把预填充计算分散到各个 rank 上，但 KV 缓存仍可能在这些 rank 之间被复制。基于页的 KV 分片消除了这些重复副本，同时为每个请求保留一份共同的逻辑视图。HiCache 在备份和恢复缓存时必须保持这种页归属关系。

### 1.1 逻辑基数树与页归属

在图 1a 中，请求 A/B/C 与 A/B/E 共享 A/B 这个前缀节点，随后走向不同的分支。每个 CP rank 都维护同一棵逻辑基数树，包含相同的逻辑页 ID。因此，命中 A/B/C 时在每个 rank 上都定位到同样的三个缓存页，尽管它们的 KV 数据存放在不同的 GPU 上。

右侧的 GPU 内存池按逻辑 ID 存放各个页。在两个 rank 的情形下，偶数编号的页归属 rank 0，奇数编号的页归属 rank 1。rank 0 把 A、C、E 分别存放在本地页 1、2、3；rank 1 把 B 存放在本地页 1。树与请求表保留逻辑索引，内存池再把它们转换成归属 rank 与本地地址。

对于 N 个分片 rank、页大小 p 个 token，以及一个已分配的逻辑槽位 x：

$$q = \lfloor x / p \rfloor$$

$$r = q \bmod N$$

$$\ell = \lfloor q / N \rfloor \times p + (x \bmod p)$$

这里，$q$ 是逻辑缓存页 ID，rank $r$ 把该 token 的 KV 存放在本地行 $\ell$。这一映射完全基于算术，不需要逐页查找表。[[页放置与分片分组]](https://github.com/sgl-project/sglang/blob/d8f852234850ac01a36adbb1c337a0acc0ff3912/python/sglang/srt/mem_cache/page_interleave.py#L79)

当一个请求复用 A/B/C 并新增页 D 时，分配器沿着前缀的归属序列继续推进：0、1、0，然后是 1。在该示例中，D 获得逻辑页 ID 5，并在 rank 1 上占据本地页 2。树会记录这种归属轮转，使后续扩展沿着已缓存路径进行；若插入会混合互不兼容的轮转序列，树会拒绝该插入。

启用 prefill CP 后，归属关系分布在整个 CP 组内。Interleave 与 zigzag 决定分配给各 rank 的计算量，与这种页放置方式相互独立。CP 关闭时，MLA 也可以把复制出来的 latent KV 分片到各个 attention-TP rank 上。

![两个 CP rank 共享的一棵逻辑基数树：逻辑页 ID 按 q mod 2 映射到 rank 0 或 rank 1，扩展 A/B/C 前缀时在 rank 1 上分配页 D。](/images/blog/hicache-distributed-serving/cp-page-ownership.png)

**图 1a.** 每个 CP rank 都维护同一棵逻辑基数树。逻辑页 ID $q$ 决定其归属 rank 以及该 rank 本地的页。请求共享 A/B，并分支到 C 或 E；扩展命中的 A/B/C 前缀时，D 被分配到 rank 1 上，保持了归属轮转周期。虚线轮廓标出了新分配的部分。

### 1.2 读取分片 KV：逐层收集

分片之后，一个 rank 的本地缓存只包含注意力所需历史的一部分。在读取某一层的缓存前缀之前，各 rank 会把自己拥有的页贡献给一次 all-gather。结果被放入该层专属的临时缓冲区。

沿用同一示例，rank 0 贡献 A 与 C，rank 1 贡献 B 与一个填充页。收集后的缓冲区按归属 rank 对页分组。借助页表映射，注意力可以按逻辑顺序读取 A、B、C，而不必在物理上重排这些页。当前 chunk 的 KV 与来自缓存写入边界处已完整可用的 chunk 的前缀一并暂存。

两个临时缓冲区在各层之间交替使用，使得下一层的收集可以与当前层的计算重叠进行。这让组装后的 KV 只需占用两个层缓冲区。它们占用的显存计入缓存预算，调度器在接纳每个 batch 之前会检查是否放得下。

在受支持的配置上，收集使用 GPU copy engine 而不是 NCCL SM 内核，从而减少与模型计算的资源竞争。因此，前缀命中虽然仍要付出收集其分布式 KV 的代价，但省下了重新计算。[[零 SM 收集](https://github.com/sgl-project/sglang/pull/44029)]

![每个 rank 把自己的页加上填充页贡献给逐层的 all-gather；两个 rank 构建出同样的按归属排序的暂存缓冲区，两个暂存槽位让下一层的收集可以与当前层的注意力重叠。](/images/blog/hicache-distributed-serving/cp-per-layer-gather.png)

**图 1b.** 每个 rank 为当前层贡献自己的页。All-gather 在两个 rank 上产生同样的按归属排序的前缀缓冲区；页表映射保留了 A、B、C 的逻辑顺序。两个暂存槽位让下一层的收集可以与当前层的注意力重叠。

### 1.3 HiCache 集成：先恢复各分片再收集

HiCache 在 GPU 内存与主机内存之间搬运 KV 时，必须保持页归属关系。否则，恢复出来的页可能被放到一个不会在下一次收集中贡献它的 rank 上。在三页示例里，rank 0 把 A 与 C 备份到自己的主机内存池，rank 1 备份 B。重新加载时会分配归属相同的 GPU 页，即使它们的物理地址已经改变。

缓存树与传输队列依然使用逻辑索引。在拷贝边界处，各 rank 挑出自己的源页—目标页配对，并把它们转换成本地地址。随后各 rank 就能通过本地的 GPU—主机路径并发搬运各自不同的分片。

收集操作还必须等待恢复完成的数据。HiCache 在传输流上加载 KV，而前缀收集运行在另一条独立的流上。对每一层，收集等待该层的恢复完成事件；随后注意力再等待收集好的缓冲区。顺序是：恢复本地页 → 收集前缀 → 执行注意力。调度器在排队一次重新加载之前，会先预留所需的收集缓冲区。

![rank 0 备份并重新加载 A 与 C，rank 1 备份并重新加载 B；在每个 rank 上，传输流、收集流与计算流按恢复、收集、注意力的顺序执行。](/images/blog/hicache-distributed-serving/cp-hicache-restore.png)

**图 1c.** 主机备份与重新加载保持页归属关系。在每个 rank 上，收集流等待当前层的恢复完成事件，注意力等待收集好的缓冲区。所要求的顺序是：恢复本地页 → 收集前缀 → 执行注意力。

### 1.4 性能实践

关于同时启用 CP 分片与 HiCache 的 GLM-5.3 部署示例，请参见 [PR #46789 中的配置说明](https://github.com/sgl-project/sglang/pull/46789/changes#diff-f9e557da7c88d004d7a2f473a9950200f07059edc801b431c6eb85b410533ac4)。下面的性能评测使用 GLM-5.2-NVFP4。

**使用生产流量的性能对比**

我们把开源的 CP 分片 HiCache 实现与一个基线做对比，该基线在 GPU 上复制 KV、并在主机内存中对 MLA KV 去重。两套部署都使用 GLM-5.2-NVFP4、TP4/CP4、EAGLE MTP，静态显存比例为 0.9。每套部署包含两个 prefill 引擎，每个引擎运行在四张 NVIDIA GB300 GPU 上。

每套部署的主机缓存预算目标都是每个引擎 960 GB：基线是一个去重后的内存池，而 CP 分片方案是在四个分片 rank 上各 240 GB。在三小时的流量窗口内，每种配置处理了约 24.5K 个可确定缓存层级归属的请求。平均输入长度为 136K–137K token，总输入量的差异为 1.8%。

![token 命中率与 prefill 阶段的均值：带 HiCache 的 CP 分片 KV 把 L1 命中率从 42.83% 提升到 83.31%，把 L2 命中率从 50.27% 降到 9.62%，合计命中率保持在 93% 左右，并把平均 prefill 排队时间从 14.64 s 缩短到 6.42 s、前向时间从 3.15 s 缩短到 2.16 s。](/images/blog/hicache-distributed-serving/cp-production-results.png)

**图 1d.** 启用 CP 分片后，更多缓存 token 由 GPU 显存提供、更少由主机内存提供；合计命中率保持在 93% 左右。对同一个请求而言，prefill 阶段的 TTFT 等于排队时间加前向时间。图中绘出的均值来自不同的请求群体，不应把它们相加当作实测 TTFT。

启用 CP 分片后，GPU token 命中率提升了 40.48 个百分点，而 GPU 与主机合计命中率保持在 93% 左右。由主机内存提供的 token 从 1.712B 降到 0.322B，减少了 81.2%。平均 prefill 排队时间降低 56.2%，平均 prefill 前向时间降低 31.3%。

**CP 分片仍在优化之中，逐层 KV 收集也会带来一些额外开销。我们会继续改进其性能，并把 HiCache 集成扩展到 GLM-5 家族之外的更多模型。**

## 2. PP × HiCache：让各阶段的缓存操作保持一致

CP 分片决定每个页由哪个 rank 拥有。流水线并行按层分发 KV，并要求各阶段在请求穿过流水线时一致地应用缓存操作。每个阶段都维护自己的基数树。在仅使用 GPU 缓存时，只要各阶段从相同状态出发、并以相同顺序应用相同操作，经典的 `RadixCache` 就会产生相同的逻辑树与相同的缓存决策。各阶段到达这些操作的时间点可以不同，而结果不会改变。

![四个流水线阶段在连续的时间步 t0 到 t3 上处理请求 4，每个阶段遵循相同的逻辑缓存操作序列，同时把 KV 张量保留在各自阶段本地。](/images/blog/hicache-distributed-serving/pp-stage-history.png)

**图 2a.** 每个流水线阶段只存储自己那些层的 KV。各阶段在不同时刻处理同一请求，却遵循相同的逻辑缓存操作序列。

HiCache 在这套执行模型之上引入了异步传输与存储读取。它们的结果会影响缓存账本和后续的调度决策，因此各阶段必须在流水线中对应的位置应用它们。否则，细微的差异就可能演变成前缀长度或张量形状不匹配，正如 [#22607](https://github.com/sgl-project/sglang/issues/22607) 中所报告的。

### 2.1 主机缓存：协调异步传输

主机缓存的不一致，始于各阶段各自独立地判断哪些传输已经完成。假设 PP0 看到备份 A 已完成，而 B 仍在传输途中。等 PP1 到达对应的缓存检查点时，A 与 B 在本地都已经完成。若把每一条就绪的条目都处理掉，PP0 只会释放 A 的锁，而 PP1 会把 A、B 都释放掉。这样一来，两者的逐出资格就出现分歧，尽管它们收到的是相同的请求、下发的是相同的缓存操作。

在每个阶段自身的 TP 组内做 `all_reduce(MIN)`，无法弥合这些跨 PP 阶段的分歧。PR [#27285](https://github.com/sgl-project/sglang/pull/27285) 引入了 `pp_sync`：PP0 先在 TP 组内归约各自的就绪计数，再把达成一致的计数沿流水线向下传递。后续阶段接收并转发这些计数，而不再自行决定。

![失败案例：PP0 消费了 A，而 PP1 消费了 A 与 B，导致锁与逐出资格出现分歧。修复方式：PP0 选定 n = 1 并通过 pp_sync 传递；PP1 消费 A 并把 B 继续留在队列中，PP2 则等待本地的 A 完成后再消费它。](/images/blog/hicache-distributed-serving/pp-host-cache-sync.png)

**图 2b.** 各自轮询会让 PP0 消费 A、而 PP1 消费 A 与 B，从而在不同逻辑时点改变锁与逐出状态。有了 `pp_sync`，每个阶段消费的都是队列中相同的前缀。PP1 会多保留一条就绪 ACK；PP2 会等待自己选中的那次本地传输完成后才应用它。时间线仅为示意。

对于每一条被选中的 ACK，阶段必须先让本地的 `finish_event.synchronize()` 完成，才能更新缓存账本。若某阶段还有多余的就绪 ACK，就把它们继续留在队列中；若某阶段选中的传输仍在进行中，就等待它完成。这一规则同时适用于 GPU 到主机的备份和主机到 GPU 的加载。

该计数通过点对点消息传递，因此各 PP 阶段可以在不同时间到达检查点。这套协议在不施加跨 PP 调度器同步屏障的前提下，保持了已应用缓存操作的顺序。

### 2.2 外部存储：就缓存前缀达成一致

使用外部存储时，每个 PP 阶段只加载自己那些层的 KV。如果一个阶段加载了四页，而另一个阶段复用了六页，两者对「还有哪些 token 需要计算」的理解就不一致。这可能是因为各阶段找到的缓存数据量不同，也可能是因为在两次调度决策之间又有更多数据加载完成。因此，对同一个请求，所有阶段必须使用相同的缓存前缀长度。

PR [#27010](https://github.com/sgl-project/sglang/pull/27010) 在后台线程与调度器中协调这件事：

- **后台线程确定所有 rank 上已加载的内容。** 在读取之前，它们取各 rank 存储命中长度的最小值，以确定共同缓存前缀。在读取过程中，它们取各 rank 已完成长度的最小值，以兼顾缓慢或失败的读取。每次达成一致的进度更新都会放入一个有序的 ACK 队列，供调度器使用。
- **调度器以相同顺序消费这些进度。** 在每次缓存检查时，PP0 决定消费多少条 ACK，并通过 `pp_sync` 把该计数传给后续阶段。后续阶段消费同样的队列条目，把更新的进度留给下一次检查。它们同时遵循 PP0 的超时与停止决策。

例如，如果 PP0 在消费了一条「加载四页」的 ACK 之后停止等待，那么所有后续阶段都会为该请求使用同样的四页。PP1 到达时可能已经有一条「六页」的 ACK 排在队列中，但这不会改变那个决策。在所有阶段保持相同缓存前缀与相同剩余计算量的同时，后台读取可以继续进行。

![后台线程计算各 rank 上命中长度与完成长度的最小值，并依次发布 ACK(4) 与 ACK(6)；PP0 消费 ACK(4) 后停止等待，PP1 通过 pp_sync 跟随 PP0，消费同样的 ACK(4)，并把 ACK(6) 留在队列中。](/images/blog/hicache-distributed-serving/pp-storage-prefetch.png)

**图 2c.** 后台线程通过有序 ACK 队列发布达成一致的读取进度。在对应的缓存检查点，PP0 与 PP1 消费同一条 ACK(4)，为该请求使用四个缓存页。PP1 稍后到达时已经可用的 ACK(6) 仍然留在队列中。页数为示意值。

## 3. 投机解码 × HiCache

前缀命中让目标模型可以跳过 prefill，但草稿模型仍然需要该前缀背后的历史。只恢复目标模型的 KV，会让草稿模型缺少状态，进而降低投机接受的比率。

因此，HiCache 在保存目标前缀的同时，也会保存草稿模型所需的 KV、indexer 缓冲区，以及单独归属的循环状态。它以两种方式组织这些状态。

- **打包式（图 3a）** 把兼容的草稿层追加到对应的目标模型主机内存池上，与目标模型共享槽位映射，同时保留各自独立的 GPU 内存池。这要求行形状、dtype 与 token 索引相互兼容。
- **旁挂式（图 3b）** 保留独立的主机内存池与独立的载荷布局，传输索引由一个声明的来源（如目标模型 KV 或 SWA）推导得到。

两条路径都会随目标前缀一起备份与恢复草稿状态，并在读取缓冲区之前把所需的拷贝纳入传输完成事件。

![草稿缓存状态的两种布局：打包式集成把草稿层追加到目标模型的 KV 与 indexer 主机内存池上，旁挂式集成则保留独立的草稿内存池并从目标 KV 继承索引；两者都把主机槽位 7、12、19 恢复到 GPU 槽位 42、8、27。](/images/blog/hicache-distributed-serving/spec-draft-cache.png)

**图 3.** 打包式集成把草稿层追加到对应的 KV 与 indexer 主机内存池。旁挂式集成保留独立的草稿内存池，并继承其来源内存池的传输索引。示例把三个缓存页为两个模型都恢复到了新的 GPU 槽位。

## 4. 统一 KV 缓存布局：在兼容的拓扑之间复用

生产推理服务通常会按上下文长度或延迟要求把请求分流到不同的桶中，每个桶使用不同的并行配置。例如，短上下文桶可能运行 TP2/PP1，而长上下文桶使用 TP4/PP2，把更大的 KV 占用摊到更多 GPU 上。随着一个智能体的对话不断变长，后续轮次可能切换到另一个桶，同时仍然保留着大部分相同的前缀。如果存储的 KV 绑定了写入方所在的 rank 与本地布局，新的桶就无法直接复用。**统一 KV 布局为这些部署提供了共享的存储表示，使每个读取方都能取回自己所需的层与头。**

每个 token 页被划分为若干 chunk，这些 chunk 共享相同的层边界与头边界，从而让不同部署能够从同一批存储对象中组装出各自的本地缓存。

图 4 使用的是一个 60 层、8 个 KV 头的模型。每个 chunk 覆盖 30 层与两个头，因此每个 token 页产生八个对象。TP4/PP2 的写入方每个 rank 贡献一个对象。TP2/PP1 的读取方每个 rank 需要四个对象：TP0 在两个层区间上分别组合 H0 与 H1，TP1 则组合 H2 与 H3。

![一个 TP4/PP2 的写入方把每个 rank 的一个 chunk 存进八个共享的 L3 对象中，TP2/PP1 的读取方每次组装四个 chunk；展开后的对象把 30–59 层、4–5 号头的 K 与 V 存放为一段连续区间。](/images/blog/hicache-distributed-serving/unified-kv-layout.png)

**图 4.** 写入方与读取方共享固定的层—头网格。展开后的对象同时包含 30–59 层、4–5 号头的 K 与 V，并以一段连续的字节区间存放。

每个对象由其 token 前缀与全局坐标标识：

```
{page_hash}_{namespace_digest}_L{start_layer}-{end_layer}[_H{head_group}]
```

命名空间包含模型、逻辑 KV dtype、页大小、复制模式、分区网格与对象布局。共享这些对象的部署必须对这些字段达成一致，并且它们的本地分片要与 chunk 边界对齐。

物理布局遵循同样的划分方式。对 MHA 而言，各个轴为：

```
(page, head_group, layer, K/V, token_in_page, head_in_group, head_dim)
```

在一个头组内部，每一层的 K 与 V 存放在一起，随后是下一层。正如展开后的对象所示，选择 30–59 层也就等于选择了一段连续的字节区间。存储后端只需给出一个偏移与一个长度即可传输这个 chunk。

MLA 使用如下布局，没有单独的头组轴或 K/V 轴：

```
(page, layer, token_in_page, dim)
```

在备份过程中，一个 GPU 重排内核会把选中的页按这一顺序打包到可复用的暂存缓冲区中，然后再拷贝到锁页主机内存。得到的主机页可以直接切分成那些共享的 L3 对象。

**配置与当前适用范围**

以下选项需要使用[统一布局集成构建](https://github.com/sgl-project/sglang/pull/39728)。对于 60 层、8 头的示例，请在两套部署中都加上这些选项：

```
--enable-hierarchical-cache \
--hicache-storage-backend file \
--hicache-storage-key-scheme unified \
--hicache-storage-head-partition 2 \
--hicache-storage-layer-partition 30
```

统一 key scheme 会自动选中 `page_unified` 主机布局与 kernel I/O 后端。

当前统一的 L3 路径支持 file 后端，以及单个 MHA 或 MLA KV 内存池。对 CP 的支持仅限于整页副本；DCP 以及按层或按页分片的 CP 还需要进一步集成。混合模型缓存组件与草稿模型缓存状态在下一步计划之中。

## 5. P/D × HiCache：解码侧前缀复用

在 P/D 推理服务中，prefill worker 上的前缀缓存命中可以节省计算，但 decode worker 仍需要相应的 KV 才能生成 token。如果没有解码侧复用，这些 KV 在后续轮次中就必须再次传输。对于历史很长且高度共享的智能体化负载，重复传输会不断累积到每次响应的等待时间里。

解码侧的基数树让 worker 能够保留早先请求的 KV，并把它们与新进来的提示做匹配。HiCache 把这种复用扩展到主机内存，因此某个前缀在其 KV 离开 GPU 之后依然可以复用。在后续请求中，decode 恢复本地缓存的前缀，并只让 prefill 发送缺失的后缀。

![一个 12K token 的提示被切分为三个 4K 的片段：A 常驻在 decode GPU 上，B 从 decode 的主机内存池恢复，只有缺失的后缀 C 会通过 P/D 链路从 prefill worker 传过来。](/images/blog/hicache-distributed-serving/pd-decode-prefix-reuse.png)

**图 5.** 高亮的树路径匹配到一个 8K 前缀：A 在 GPU 上，B 在主机内存中。Decode 在本地恢复 B，并且只从 prefill 接收 4K 的后缀 C。灰色分支表示其他已缓存的前缀；C 尚未被缓存。解码会同时等待恢复与接收完成。

对每个请求，decode 会在自己的基数树上匹配提示，并锁定驻留在 GPU 上的前缀。它为本地恢复的 KV 与传入的后缀预留 GPU 空间，然后以 `decode_prefix_len` 的形式把可复用的边界告知 prefill。Prefill 只发送该边界之后的 KV；它自己的前缀缓存会独立决定能跳过多少计算。如果配置了外部存储，一个 L3 区间只有在其预取被接受之后，才能扩展可复用的前缀。

在图 5 中，12K token 的提示包含三个 4K 片段。A 已经在 decode GPU 上，B 在它的主机缓存里，而 C 缺失。树把 A 与 B 匹配为一个 8K 前缀。Decode 在从主机内存恢复 B 的同时接收来自 prefill 的 C，把远程传输量从 12K 降到 4K。

本地恢复与远程接收都必须先完成，解码才能开始。如果恢复无法提供向 prefill 承诺的那段前缀，该请求就会失败。示例使用的是 Full-KV 缓存。复用边界必须尊重页对齐以及模型所需的缓存状态。混合模型可能需要额外的传输，例如一份全新的 SWA 尾部。

**对多轮请求的影响**

为了衡量重复前缀带来的收益，评测使用 GLM-5.2-FP8，每个 worker 配备八张 NVIDIA B300 GPU，prefill 与 decode 两侧均为 TP8/EP8。测试跑了 32 路并发对话、共 86 轮。四组、每组八路对话共享一个 32K token 的初始前缀。每一轮后续对话增加 1K 个输入 token，并为每次响应生成 512 个输出 token，最终每个对话的上下文达到 160K token。

我们把解码侧的 GPU 与主机前缀复用，与关闭了解码侧前缀复用的基线做对比。在该负载下，启用两层缓存使平均 TTFT 降低了 25.4%（2.07 → 1.54 s），TTFT 中位数降低了 60.3%（0.681 → 0.271 s），同时输出吞吐量提升了 2.9%。这些结果体现的是 GPU 与主机前缀复用共同带来的收益。

复现配置

使用上面的 GLM-5.2-FP8 配置（每个 worker 八张 NVIDIA B300 GPU，TP8/EP8）。在 Bash 中运行这些命令，在两台主机上定义共享选项，并使用已经配置好的 P/D router。每次只比较一种 decode 配置，prefill 保持不变。

**环境变量（Bash）**

```
export MODEL=/path/to/GLM-5.2-FP8
export SERVED_MODEL_NAME=your-served-model-name
export IB_DEVICES=your-comma-separated-rdma-device-names
export PREFILL_URL=http://your-prefill-host:30000
export DECODE_URL=http://your-decode-host:30000
export ROUTER_HOST=your-pd-router-host
export ROUTER_PORT=your-pd-router-port
```

**共享的服务端选项**

```
COMMON="--trust-remote-code --model-path $MODEL \
  --served-model-name $SERVED_MODEL_NAME --tp-size 8 --ep-size 8 \
  --context-length 262144 --max-running-requests 64 \
  --host 0.0.0.0 --port 30000 --schedule-policy fcfs \
  --reasoning-parser glm45 --kv-cache-dtype fp8_e4m3 \
  --disaggregation-transfer-backend mooncake \
  --disaggregation-bootstrap-port 30200 \
  --disaggregation-decode-retraction-backup cpu_tensor \
  --disaggregation-ib-device $IB_DEVICES"
HICACHE="--disaggregation-decode-enable-radix-cache \
  --enable-hierarchical-cache --hicache-host-memory-fraction 1.0"
```

**启动 prefill 与一种 decode 配置**

```
# Prefill host: unchanged for both runs.
python3 -m sglang.launch_server $COMMON \
  --disaggregation-mode prefill --mem-fraction-static 0.899 \
  --enable-hierarchical-cache

# Decode host: baseline.
# Radix caching is off by default in the tested version.
python3 -m sglang.launch_server $COMMON \
  --disaggregation-mode decode --mem-fraction-static 0.963

# Stop baseline services, then restart both hosts.
# Keep prefill unchanged; use this decode command for GPU + host reuse.
python3 -m sglang.launch_server $COMMON $HICACHE \
  --disaggregation-mode decode --mem-fraction-static 0.963
```

**清空缓存并跑基准测试**

```
# Before each measured run: no active requests; flush both caches.
curl --fail-with-body -X POST "$PREFILL_URL/flush_cache"
curl --fail-with-body -X POST "$DECODE_URL/flush_cache"

# Use the configured P/D router; set ARM=tree for the second run.
ARM=baseline
python3 -m sglang.bench_serving \
  --backend sglang-oai-chat --host "$ROUTER_HOST" --port "$ROUTER_PORT" \
  --model "$MODEL" --served-model-name "$SERVED_MODEL_NAME" \
  --tokenizer "$MODEL" --dataset-name generated-shared-prefix \
  --gsp-num-groups 4 --gsp-prompts-per-group 8 \
  --gsp-system-prompt-len 32768 --gsp-question-len 1024 \
  --gsp-output-len 512 --gsp-num-turns 86 --gsp-range-ratio 1 \
  --max-concurrency 32 --num-prompts 32 --request-rate inf \
  --seed 1 --warmup-requests 0 --output-details \
  --output-file "${ARM}-full.jsonl"
```

## 结语

可靠的前缀复用同时取决于数据放置与执行顺序。CP 分片在由各 rank 拥有的页之间保持了共同的逻辑前缀，PP 则跨阶段协调缓存事件。投机解码要求在恢复目标模型缓存的同时恢复草稿状态。统一 KV 布局为兼容的拓扑提供了共享表示，而 P/D 推理服务只传输解码侧缓存中缺失的后缀。在每一种情况下，只有当所需状态已就绪可用时，缓存命中才能真正省下计算。

## 用 `rank_consensus_checker` 调试

把这些特性组合起来，也让故障更难追踪。各 rank 完成缓存传输的时间可能不同，但它们仍必须对「一段前缀能复用多少」这类决策达成一致。一旦这些决策出现分歧，暴露出来的症状可能是随后发生的形状不匹配，或者集合通信挂起。

SGLang 的 `rank_consensus_checker` 可以帮助定位更早的那处分歧。它按逻辑顺序跨 rank 比较选定的调度器调用及其返回值，也覆盖那些在不同时刻到达同一操作的 PP 阶段。

在启动之前，先在每个调度器进程上启用它，然后重放会出错的负载：

```
export SGLANG_ENABLE_RANK_CONSENSUS_CHECKER=1
```

![在一个 TP2 × PP2 的组里，四个 rank 都记录了 check_prefetch_progress(req42)；rank A、B、C 返回 True，而 rank D（PP1/TP1）返回 False，检查器把这报告为第一处分歧。](/images/blog/hicache-distributed-serving/rank-consensus-checker.png)

**图 6.** PP1/TP1 对同一个请求返回了不同的决策。把匹配的调用与返回不一致的那条做对比，可以缩小排查范围。

当检查器报告「Found rank divergence」时，收集所有 rank 的日志，查看第一条不相等的记录。调用顺序不同，通常指向调度或缓存事件的消费方式；参数不同，则说明更早之前就出现了状态不匹配。如果输入一致而结果不同，就要进一步检查缓存操作本身。既可以在一个 PP 阶段内部比较 TP 同伴，也可以跨阶段比较对应的 TP 位置。

装饰器选项、字段选择器与示例请参见[检查器源码](https://github.com/sgl-project/sglang/blob/main/python/sglang/srt/utils/rank_consensus_checker.py)。

## 致谢

我们感谢阿里云 Tair KVCache 团队、阿里百炼团队、蚂蚁集团 SCT Inference 团队、RadixArk，以及 NVIDIA DevTech 与 Dynamo 团队的支持。我们也感谢讯飞 Astron MaaS 团队分享他们的生产经验与结果。我们衷心感谢 Baizhou Zhang、Teng Ma、Jiajing Geng、Guangda Liu、Hongjia Zhang、Vladislav Nosivskoy 与 Shijin Zhang 在实现、评审、测试与反馈方面的贡献，也感谢相关路线图 [#43098](https://github.com/sgl-project/sglang/issues/43098) 与 [#21846](https://github.com/sgl-project/sglang/issues/21846) 的所有贡献者。
