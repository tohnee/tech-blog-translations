---
title: "SSD 承载长上下文：MiniMax MFlashKV 的模型与存储协同设计"
title_en: "Serving Long Context from SSD: MiniMax MFlashKV's Model–Storage Co-Design"
date: 2026-12-09
source: https://locsic.com/zh/thinking/minimax-mflashkv-ssd-kv-cache/
zh_source: official
crawled: 2026-12-10
---

# SSD 承载长上下文：MiniMax MFlashKV 的模型与存储协同设计

> 原文：[SSD 承载长上下文：MiniMax MFlashKV 的模型与存储协同设计](https://locsic.com/zh/thinking/minimax-mflashkv-ssd-kv-cache/) · Locsic 观点（官方中文版）

---

![SSD 承载长上下文：MiniMax MFlashKV 的模型与存储协同设计](https://locsic.com/media/articles/minimax-mflashkv-ssd-kv-cache/cover-site.png)

SSD 的最小读单位是 4 KiB，一次随机读的中位延迟在本地 NVMe 上是 32.3 微秒，跨机走 RoCEv2（一种在以太网上承载 RDMA 的协议）是 65.6 微秒。MiniMax 的 MFlashKV 却在 768 个并发会话下，把用 SSD 存 KV 时的 decode 阶段（逐 token 生成）吞吐做到全 HBM 的 99.3%：38.5K 对 38.8K tokens/s。

SSD 没有变快，HBM 也没有变便宜。MFlashKV 改变的是 KV 放在哪里、什么时候读。它的关键在模型侧：MSA2（MiniMax Sparse Attention 2，一种块稀疏注意力）的索引器提前两层选出 KV 块，模型被训练成提前选出的块就是最终要用的块。存储引擎只负责把选好的 4 KiB 块异步读入 HBM。SSD 的延迟被藏在提前两层的计算里，在 768 会话下，读等待只占 decode 时间的 1.7%。

上一篇 [M4 文章](https://locsic.com/zh/thinking/minimax-m4-compute-constrained-inference/)把 MFlashKV 当作 M4 的一个组件，文末留下两个观察点：配套论文的命中率和延迟。现在论文和代码都公开了。这篇把 MFlashKV 单独拆开，回答三个问题。第一，它怎么把 SSD 读藏进计算。第二，这些数字在什么条件下成立。第三，换一个模型，比如 GLM，还能不能用，以及不改模型有哪些替代手段。

## 一、KV 缓存为什么会占满 HBM

一个 coding agent 连续工作几个小时，每次工具调用都会把历史追加到上下文里。模型在生成每个 token 时，要把历史 token 的键和值保存下来，这就是 KV 缓存。它的作用是避免每一步重算整段历史的注意力。历史越长，单个请求占用的 HBM 越多，单卡能同时服务的请求就越少。

KV 缓存和模型权重不同。权重是所有请求共享的，KV 是每个会话私有的。权重可以量化、切分、卸载，KV 的生命周期与会话绑定。一个 decode 实例的 HBM 要同时放权重、索引和活跃会话的 KV。M4 的路由专家权重约 1.35 TB（按 FP4 估算），单卡 HBM 在几十到一百多 GB。按这个范围估算，一个实例要十几到几十张卡。权重占去大部分容量之后，留给 KV 的空间决定了并发上限。

M4 的测试负载里，一个会话通常包含多轮请求。单个请求平均输入 114.4K token，其中 113.8K 是会话历史，平均输出 0.77K token。单会话的累计 KV 缓存中位数是 5.48 GB。按 2026 年 11 月均价估算，HBM 约 220 美元/GB，host DRAM 约 10 到 34 美元/GB，NVMe SSD 约 1.25 美元/GB。5.48 GB KV 的介质成本，在 HBM 上约 1,206 美元，在 DRAM 上约 55 到 186 美元，在 SSD 上约 6.85 美元。

HBM 的容量和带宽是两件事。MSA2 的 4× 压缩省的是每 token 每层的 KV 容量。读专家权重的带宽没有减少，索引读取仍随历史增长，索引另有 4× 压缩。MFlashKV 同样只缓解 HBM 容量压力，热块、索引与专家权重的带宽仍然要跟上。

把冷 KV 放到 SSD 上，方向很明确，工程难点集中在三件事：

- **CPU 中转。** CPU 驱动 4 KiB 随机读，到 20.6M IOPS（每秒 I/O 次数）就占满约 42 个核。GPU 直接发起能到 28.2M IOPS。每笔 I/O 都要 CPU 参与，存储带宽还没到上限，CPU 先成了瓶颈。
- **页不对齐。** 每个 token 每层的 KV 是 256 字节，SSD 的最小读单位是 4 KiB。按条目读，93.8% 的带宽浪费在填充上，每笔读还要付一次往返和发起成本。
- **预取太晚。** 如果等注意力算出目标块再发起读，跨机 4 KiB 读的 65.6 微秒就落在关键路径上。decode 每输出一个 token 的时间以毫秒计，几十微秒的停顿累积起来会直接拉低吞吐。

三者相互放大。只有同时解决，768 会话下的读等待才能压到 1.7%。MFlashKV 的应对正是模型提前选块、4 KiB 块对齐与加速器直驱。

## 二、MSA2：把选块提前两层

MiniMax 的 M4 是一个 2.74 万亿参数、66B 激活参数、1M 上下文的 MoE（混合专家）模型。它的全部 68 层注意力都用 MSA2。每个 query 只对 128 个块做精确注意力，每块 16 个 token，合计 2,048 个 token。这个预算不随上下文长度增加。每个 token 每层的 KV 按 8 位存储为 256 字节。16 个 token 正好 4 KiB，和一个 SSD 页对齐。

每层有一个 Index Branch（索引分支），负责给历史块打分、选出前 128 个。常规做法是在第 n 层用第 n 层的输入算块分数。MSA2 把输入换成第 n−2 层的 hidden state，但保留第 n 层自己的 indexer 参数。这样在第 n−2 层就能算出第 n 层要读哪些块。

MSA2 把 128 个 query head 映射到 1 个 KV head，K 和 V 合并成一个 256 维的共享向量。这减少了重复读取，也解释了为什么每 token 每层只有 256 字节。每个 query 的主注意力只看 128 个块，计算量与上下文长度无关。索引打分仍随历史增长，这部分成本另算。主 KV 缓存的 4× 压缩来自 MSA2 相对 MiniMax-M3 的架构改动，MFlashKV 没有单独引入。索引侧还有一层独立的 4× Softmax Pool 压缩：每 4 个 index key 合成一个，处理的是 index key。这两层压缩作用在不同对象上，不能混在一起算。

更关键的是，提前选出的块就是最终要用的块。论文把这一点写成 early selection becomes final selection：第 n 层的主注意力直接消费第 n−2 层选出的块，不再做第二次选择，也不做预测后的纠正读。Janus 那一类 speculative prefetch（推测式预取）是先猜、再核对、错了补读。补读会回到关键路径，把预取省下的时间又抵消掉。

论文比较了提前一层和两层的几种取法，最终采用 2-M：取第 n−2 层的 pre-MoE 状态，给第 n 层留出第 n−2 层 MoE 加第 n−1 层计算的时间。后文引用的对比数字取 Table 4 的 2-M 行。这个提前量就是跨层流水窗口：第 n−2 层的索引计算和第 n 层的注意力之间，隔着第 n−2 层 MoE 与第 n−1 层的计算。窗口够不够，取决于模型结构和硬件，换模型要重新实测。

要让提前选得准，模型要训练。Index Branch 和 backbone 分开，用 KL 损失把它的选块分布对齐到主注意力实际关注的块。MSA2 的 index head 共享一个 normalizer（归一化项）。推理时块打分不做 softmax，用 logits 的 max-pooling。压缩后的索引以 FP4（4 位浮点）常驻 HBM。论文把 lookahead 放在训练中期（mid-training）引入，推理时加一个插件做不到。

论文还给了一个表示空间上的依据：对第 n−2 层状态做目标层归一化后，它与第 n 层输入的余弦相似度在 0.85 以上，最高超过 0.90。论文报告，早两层的状态还保留着足够的信息，indexer 可以学着从它选出目标层要用的块。这也意味着，模型必须被训练成这种用法，不能直接把旧检查点拿来套。

论文的 Table 4 给了不训练适配的代价。RULER-32K 多键检索的准确率，baseline 是 81.8%。只把选择提前两层（2-M），降到 70.2%。再把 4× Softmax Pool 一起套上，降到 32.8%。训练适配后，论文报告约 4,200 亿 token 的继续训练把精度恢复到与基线相当，部分长上下文指标还略高。

相对 M3 所用的 MSA，FP8 prefill 的注意力内核吞吐是 4.48×，FP8 decode 是 8×。这两个数是厂商自测，且不含 indexer 和选块，不能当端到端数字。本文用它们说明机制，不用它们推导端到端性能。MSA2 的细节见[论文](https://arxiv.org/abs/2612.07395)。

## 三、MFlashKV：从 SSD 读取 4 KiB 块

存储侧的第一步是块与页对齐。M4 的 16 token × 256 字节正好 4 KiB，每次缺失只发一次 4 KiB 读，没有读放大。4 KiB 对齐的实现要改 KV 的存储布局。M4 把 K 和 V 按 8 位精度打包，16 个 token 正好一页。如果模型用 FP16 或 BF16，或者 KV head 数不同，每 token 的字节数就变，块大小要重新算。块大于 4 KiB 就发多次页读，块小于 4 KiB 就会读放大。

第二步是加速器直驱 I/O。CUDA 路径上，一个 GPU warp 通过 DOCA GPUNetIO 驱动 RoCEv2 的 RC 队列。昇腾 950DT 路径上，AIV 核驱动 UDMA 队列。两端都不做每笔 I/O 的 CPU 处理。

这条路径绕过了文件系统和 page cache。常规的 SSD 读要经过内核的块层、文件系统、页缓存，再走 PCIe 到 GPU。MFlashKV 让 target 内核模块接管 NVMe 控制器，这些队列和数据槽直接映射给加速器，由 GPU 或 AIV 直接提交命令、收取完成。这样做省掉了 CPU 逐笔参与，也避免了 page cache 的污染。代价是内核模块、裸盘和权限管理要自己负责。

第三步是缓存分级。每个 GPU 有一个 exact-LRU（精确最近最少使用）的 HBM 池，跨层、跨请求共享。HBM 存压缩索引、常驻的 sink 块（固定保留、不淘汰）、本地块和最近历史，SSD 存完整历史。prefill 阶段的选择会预热这个池。MFlashKV 不用 host DRAM 做 KV 缓存层，DRAM 版本只作为对比基线。

第四步是让每次批量读落在预取时间窗内。第 32 层的块要在注意力需要前 0.12 到 0.28 毫秒就绪。单次远端 4 KiB 读要 65.6 微秒，批量 64 块要 137 微秒，仍落在窗口内。另一组测量让 16 个块串行完成，耗时 802 微秒。单次批量读能藏进窗口，串行等待藏不进去。批量提交、队列深度和完成检查一起决定这套方案能不能成立。

部署前提是 PD 分离（prefill 和 decode 分开部署）。prefill 阶段处理输入 token、计算 KV、预热缓存，decode 阶段负责生成、从共享 SSD 池按需读。论文的测试台分三块，通过 RoCEv2 连接：

- 3 个流水线并行（pipeline-parallel）的 prefill 实例。
- 1 个多节点 decode 实例，16 路数据并行（DP）注意力加专家并行（EP）。
- 存储侧是 4 个节点、32 块 NVMe SSD。

![图 1｜MFlashKV 的数据路径：prefill 算 KV，decode 从共享 SSD 池按需读 4 KiB 块，HBM 只留索引与热块](https://locsic.com/media/articles/minimax-mflashkv-ssd-kv-cache/fig1-mflashkv-path.png?locsic_rev=faae70ce5933dd6d)

图 1｜MFlashKV 的数据路径：prefill 算 KV，decode 从共享 SSD 池按需读 4 KiB 块，HBM 只留索引与热块

*[据 MFlashKV 论文重绘。图中拓扑与数值为论文测试台，不是通用部署配置]*

MFlashKV 仓库提供的是 4 KiB 块的 I/O 引擎和读写示例。要把这套引擎接成完整的 KV 缓存服务，块目录、前缀校验、请求到块的映射、淘汰策略、跨租户隔离、故障恢复和写回策略，都需要上层补齐。论文里的缓存规划器（cache planner）和 exact-LRU 池属于服务层设计，接入时要一并实现。对想复用的团队，这部分工作量不能忽略。

## 四、厂商实测：SSD 什么时候能追平 HBM

论文的测试负载（workload）基于 429 个 DeepSWE 会话、51,225 个请求，每个会话回放 10 次，闭环回放。平均输入 114.4K token，其中 113.8K 是历史，0.65K 是新输入。平均输出 0.77K token。投机采样接受率 0.8，单步平均输出 4.16 token。这个测试负载偏向长历史和多轮工具调用，不能代表短对话场景。

**768 并发会话下，KV 还能放进 HBM。** MFlashKV 吞吐为 38.5K tokens/s，达到全 HBM 38.8K tokens/s 的 99.3%，高于 DRAM 基线（MFlashKV 的 DRAM 版本）的 37.0K。SSD 读等待占 decode 时间 1.7%，Janus 是 23.4%。相对 Janus，MFlashKV 吞吐提升 1.71×，中位 TPOT（每输出 token 时间）降低 48.9%。

**1,152 并发会话下，HBM 装不下全部历史。** 每个 decode rank 的历史约 7.7M token，超过约 5.45M token 的 HBM 池容量，大约相当于 48 个 114K 请求。全 HBM 触发驱逐和重算，prefill 饱和，吞吐跌到 2.1K tokens/s。HiCache（用 host DRAM 做 KV 分层缓存的基线）从 DRAM 恢复，16 个 rank 合计在 600 秒内拷贝 29.9 TB，约 3.1 GB/s/rank。batch 涨到 56/rank，TPOT 23.3 毫秒，吞吐 38.6K。MFlashKV 约 47.6K。

**25 毫秒中位 TPOT 目标下，MFlashKV 约 53.8K tokens/s。** 它是 MFlashKV 的 DRAM 版本的 1.25×、HiCache 的 1.39×、全 HBM 的 1.39×。Janus 只有在空载时才达到这个目标。

**把每 rank 并发数固定后，MFlashKV 达到全 HBM 的 95.1% 到 97.5%。** 128 requests/rank 时是 59.1K。DRAM 版本的最好成绩是 51.2K（64 requests/rank），两者并发不同，不是同条件对比。单步单 rank 读量从 5.9 MB 涨到 205.9 MB，去重后的 miss rate 从 0.9% 以下涨到 2.32%，但第 32 层的 KV 仍在同一窗口内就绪。

| 场景 | 全 HBM | MFlashKV | 说明 |
| --- | --- | --- | --- |
| 768 会话 | 38.8K tok/s | 38.5K（99.3%） | KV 仍可装入 HBM，读等待 1.7% |
| 1,152 会话 | 2.1K（驱逐重算） | 47.6K | HBM 池约 5.45M token，装不下 7.7M |
| 25 ms 中位 TPOT | 38.8K | 53.8K（1.39×） | 延迟约束下的最高吞吐 |
| 128 requests/rank | 基准（100%） | 59.1K | MFlashKV 为全 HBM 的 95.1–97.5% |

![图 2｜容量拐点：768 会话时 SSD 不拖后腿，1,152 会话时全 HBM 跌到 2.1K tokens/s，25 ms 目标下 MFlashKV 约 53.8K](https://locsic.com/media/articles/minimax-mflashkv-ssd-kv-cache/fig2-capacity-cliff.png?locsic_rev=627004ff91a3a20c)

图 2｜容量拐点：768 会话时 SSD 不拖后腿，1,152 会话时全 HBM 跌到 2.1K tokens/s，25 ms 目标下 MFlashKV 约 53.8K

*[数据为 MiniMax 自测。1,152 会话的全 HBM 是容量溢出后的吞吐，不是同容量公平对比]*

容量成为瓶颈的工况比单一峰值更能说明问题。768 会话时，缓存预热后，SSD 的读等待不构成瓶颈。1,152 会话时，HBM 溢出，全 HBM 陷入重算，SSD 的容量才直接变成有效吞吐。25 毫秒约束下，同样的延迟预算能承接更多并发。

Janus 与 MFlashKV 的差别在补读。Janus 先猜块，猜错要回读，补读落在关键路径。MFlashKV 提前两层选定最终要用的块，没有补读。模型侧的区别是：MFlashKV 把选块纳入训练，Janus 没有。

这些数字都是 MiniMax 自测。M4 权重截至 2026 年 12 月 9 日没有公开，第三方无法复现。测试台由 NVIDIA GPU、32 块 SSD 和 RoCEv2 网络组成。昇腾 950DT 的代码路径在仓库里，公开材料没有给出同等测试条件的端到端数字。测试负载是 coding-agent 回放，不代表所有长上下文任务。本文没有在硬件上实测这套系统。完整的测试条件和表格见[MFlashKV 论文](https://arxiv.org/abs/2612.09588)。

## 五、99.4% 是介质成本，不是总成本

MiniMax 官方给出的数字是：国产 SSD 方案每 GB 介质成本比 HBM 低约 99.4%。它说明容量成本的方向，不说明整机成本或每 token 推理成本也降 99.4%。

按论文测试台的规模估算，还要算硬件与机房：32 块企业级低延迟 NVMe SSD、4 个存储节点、RoCEv2 网络设备、GPU 算力节点、CPU、机架电力和运维成本。冗余与纠删码、SSD 写入寿命、尾延迟和故障率也要单独核算。消费级 SSD 的定位和耐久等级都不同。

SSD 降低了单位容量成本。MFlashKV 的价值，是让低成本介质进入 decode 关键路径而不明显拖慢延迟。总成本不会按同样比例下降。

## 六、两条路线的对照：DeepSeek 的 3FS 与 MiniMax 的 SSD

站内 [DeepInfer 篇](https://locsic.com/zh/thinking/deepinfer-ascend-production-readiness/)分析过 DeepSeek 的 KV 缓存路线：底层是 3FS 分布式文件系统，`kvcache-store` 负责元数据、前缀校验、fetch/swap-in 和写回。缓存目录是全局的，不做前缀亲和。decode 阶段不把 KV 卸载到卡外，但 decode 产生的 KV 会写盘，给后续请求命中。3FS 约 100 PiB SSD、10+2 纠删码、每卡约 14.4 TB 逻辑容量、存储节点读带宽至少 40 GB/s。

MiniMax 的路线相反：模型侧用 MSA2 的 2 层 lookahead 决定读哪些块，存储侧用 HBM 加 SSD 两级，GPU 或 AIV 直驱 NVMe，不用 host DRAM 做 KV 缓存层。DeepSeek 把存储做成一个通用层，模型基本不动。MiniMax 把选择时机做进模型训练，存储引擎为它服务。

两条路线的取舍很清楚。DeepSeek 的 3FS 可以服务任意模型，但 KV 缓存服务要自己写。如果要把 3FS 当成 decode 侧的 SSD KV 层，就没有模型侧的提前量。MiniMax 的 MFlashKV 能把 SSD 读藏进计算，但要求模型有块稀疏索引器、愿意继续训练。前者更像基础设施，后者更像模型和基础设施的协同设计。

两条路线也不在同一层。3FS 是文件系统，MFlashKV 是块级 I/O 引擎。要组合，需要在 3FS 下面接块设备，或者在 MFlashKV 上面加目录层，接口、元数据和缓存一致性都要重新设计。对自建团队，先选一条主路线，再考虑组合，不要把两套控制面同时铺开。

## 七、换一个模型：MSA2 的做法能不能复制

把 MFlashKV 迁移到 GLM 或其他模型前，先核对三项前提：注意力是不是块稀疏、有没有可训练的索引器、KV 布局能不能对齐 4 KiB。缺一项，收益和改动量都会变化。

| 模型形态 | MFlashKV 的角色 | 需补充的工作 | 预期效果 |
| --- | --- | --- | --- |
| Dense / 全注意力 | 仅作容量层 | 无块选择，每步读全量历史 KV | 带宽和延迟都达不到 HBM 级表现 |
| 块稀疏 + 索引器 | 可作核心 I/O 引擎 | lookahead 训练、块对齐、缓存管理 | 有望接近 HBM 级表现 |
| MLA / 压缩 KV | 需重构存储布局 | 新块格式、索引器、缓存管理 | 改造重，性价比需评估 |
| Sliding-window / 混合 | 较契合 | 仅将窗口外冷历史放 SSD | 接入相对直接，收益取决于窗口外比例 |

GLM 的具体注意力形态要以它的技术报告为准。如果它是 dense，MFlashKV 只能当容量层：每个 token 都要读全部历史，带宽和延迟都不足以支撑。如果它有块稀疏索引器，可以按上面的路线补 lookahead、重排块、继续训练。如果它用 MLA（把 KV 压成潜在向量的注意力变体）或压缩 KV，4 KiB 对齐和块选择都要重做。如果是 sliding-window 或混合注意力，最容易，只需要把窗口外的冷历史放 SSD。

论文的未适配数据给出了直接答案。前面那组 RULER-32K 多键检索从 81.8% 降到 70.2%、再到 32.8% 的结果，就是不训练适配的代价。要恢复，得做约 4,200 亿 token 的继续训练。对 GLM 这种需要保留既有能力的模型，这意味着一次真正的继续训练项目，不能靠改一个配置解决。

还有现实限制。MFlashKV 的 CUDA 路径要求 Hopper 或更新 GPU、DOCA GPUNetIO、RoCEv2。昇腾路径要求 950 AIV、UDMA/URMA。普通 GPU、普通网卡不支持这条路径。内核模块和裸盘操作也带来运维风险。

如果决定为 GLM 做适配，工程上大致是五步。

1. **确认注意力形态。** 看 GLM 的注意力是不是块稀疏，块大小和 KV 布局能不能映射到 4 KiB。如果是 dense，先做免训练的稀疏化，或者放弃 MFlashKV 的延迟目标。
2. **加 index head。** 在每层加一个轻量 index head，输入用第 n−1 或 n−2 层的 hidden state，输出块分数。先用现有注意力蒸馏，再和主模型联合微调。
3. **选 lookahead 距离。** 1 层、2 层、3 层各跑一组长上下文评测，选精度和窗口都够的那一档。
4. **重排 KV 存储。** 把 K/V 打包成 4 KiB 块，补缓存规划器、exact-LRU 池和 PD 分离调度。
5. **在目标硬件上测 I/O。** 测 4 KiB 随机读的 IOPS、P99（99 分位延迟）和批量提交，再跑真实 agent 轨迹（trace）看读等待占比。每一步都要用 RULER、LongBench 和业务指标验收。任何一步质量下降，后面的吞吐收益都不成立。

## 八、不改模型，能做到哪一步

如果不改 GLM 的权重和结构，MFlashKV 仍然可以用，但角色会变：从「把 SSD 当 HBM」变成「用 SSD 扩容量，用推理侧预测尽量藏延迟」。手段可以分四层。

**请求层。** 前缀缓存把系统提示、工具定义、长文档的公共前缀 KV 存下来复用。vLLM 的 Automatic Prefix Caching、SGLang 的 RadixAttention 都是这类。缓存感知路由让共享前缀的请求落到同一实例，或者用全局目录让任意实例命中。PD 分离把 prefill 和 decode 分开，提高利用率，但不减少 KV 容量。

**KV 层。** KV 量化（FP8、FP4、INT8、2-bit，KIVI、KVQuant）和淘汰（StreamingLLM、H2O、SnapKV、PyramidKV）不需要改权重，但需要 kernel 支持和质量评估。它们把工作集（working set）缩小，让 DRAM/SSD 分层更可行。

**选择层。** Quest 按 query 选块，H2O、SnapKV 用 attention score 或 heavy hitter 选 token 或块，InfLLM、RetrievalAttention 用块级检索。选择层负责给块打分、排出读取顺序，不删除 KV。KV 层可以借用同一套分数决定淘汰哪些 token。这些方法免训练，可以给 MFlashKV 生成块列表。但选择器如果在第 n 层才计算，SSD 读就在关键路径上。要在第 n−1 层用它的分数提前一层预取，或者训练一个外部预测器。

**存储层。** HBM 放热块，DRAM 放温块，SSD 放冷历史。MFlashKV 作为 I/O 引擎。没有模型侧 lookahead 时，预取只能用启发式或免训练选择器，延迟收益有条件。

以 100K 上下文、目标 1,000 并发的 GLM 服务为例：单会话 KV 随层数、KV head 数和维度变化。按这些参数估算，通常是几 GB 到十几 GB 量级。1,000 个会话全放 HBM 就是几 TB 到十几 TB，不现实。以 FP16/BF16 为基准，4-bit 量化能把它压到约四分之一，但仍是 TB 级。前缀缓存把系统提示、工具定义这些公共前缀去掉后，活跃 KV 可能降到几百 GB。再把冷历史放 DRAM 或 SSD，HBM 只留热块。这套组合不需要改模型权重，但必须实测命中率、量化和淘汰的质量损失，以及尾延迟。

| 手段 | 改模型权重 | 主要收益 | 主要代价 | 适用场景 |
| --- | --- | --- | --- | --- |
| 前缀缓存 / 缓存路由 | 否 | 减少 prefill、提高命中 | 目录与路由复杂度 | agent、多轮对话、公共前缀多 |
| KV 量化 / 淘汰 | 否 | 降低容量与带宽占用 | 精度风险、kernel 适配 | 显存容量或访存带宽受限 |
| 免训练稀疏注意力 | 否 | 减少 KV 读取量 | 精度与延迟折中 | 长上下文且可接受近似检索 |
| 外部预测器 + MFlashKV | 否（另训旁路小模型，主模型权重不变） | 隐藏部分 SSD 延迟 | 额外训练与推理开销 | 有代表性轨迹且可调优 |
| DRAM/SSD 分层 | 否 | 扩容、降低单位容量成本 | 延迟、盘片寿命、运维 | 冷历史多、容量成瓶颈 |
| PD 分离 | 否 | 提升整体资源利用率 | 调度与网络复杂度 | 高并发、prefill/decode 配比失衡 |

当 KV 容量瓶颈明显、同前缀复用率已经充分挖掘时，再评估 SSD 分层与模型改造。如果前缀缓存、量化淘汰和 DRAM 温层这三项就能满足指标，就不必过早引入 MFlashKV 的改造与运维成本。

对 GLM 的落地顺序建议：先做前缀缓存和缓存感知路由，验证命中率。再做 KV 量化和淘汰，压缩工作集。接着引入 DRAM 温层。最后部署 SSD 和 MFlashKV。接入 MFlashKV 时，先用 Quest、SnapKV 这类免训练选择器生成对齐 4 KiB 的块并异步预取。如果读等待仍然高，再评估训练外部预测器。全程用 RULER、LongBench 和真实 agent 轨迹核验质量、TPOT、SSD 带宽与磨损。这条路的边界是容量和成本：dense 模型只能当容量层，块稀疏模型才有机会把 SSD 放进 decode 关键路径。

## 九、结论：可复制的是方法，不是引擎

MFlashKV 最核心的启发，是把 KV 块的选择时机前移并纳入模型设计。引擎层的 4 KiB 块对齐、GPU/AIV 直驱、exact-LRU 池与 PD 分离是可见的工程实现。难复制的是模型侧：MSA2 的索引器、2 层 lookahead，以及约 4,200 亿 token 的继续训练。

可复用的工程原则有三条：

- 把 KV 块对齐到存储的最小读单位。
- 让加速器直接发 I/O，避免 CPU 中转。
- 在模型或推理侧提前给出块选择，把慢速存储的延迟藏进计算。

不可直接复用的是 MSA2 的索引器和 M4 的稀疏模式。

把 KV 放到 SSD 不是新想法。MFlashKV 的价值在于，它把模型选择时机、KV 布局和 I/O 路径一起公开出来，还把存储优化从模型、I/O 路径、内核模块、集群配置四个层面拆开讲，论文也给出了完整的测试台配置。读者可以逐层判断哪些能复用。

对模型厂商，这是一条值得跟进的路线。如果模型本来就要做稀疏注意力，把选择时机和存储布局一起设计，可能比在模型外面做推测式预取更有效。对业务团队，MFlashKV 更像一个需要模型改造的参考方案，直接部署并不能在 768 会话下做到 1.7% 的读等待占比。

相对 HBM 的 99.4% 介质成本差，不等于 99.4% 的推理成本差。真正的账要算：GPU 成本通常占主要部分，SSD 和网络只占一部分。MFlashKV 省的是 HBM 容量，相对 DRAM 分层方案还省下 DRAM，换来的可能是更高的 SSD 运维复杂度和更长的尾延迟。对长会话、高并发、KV 容量成为瓶颈的团队，这种取舍可能划算。对短上下文、低并发、GPU 利用率不高的团队，先把前缀缓存和量化做好，收益更直接。

接下来值得看四件事：第三方能不能复现 768 和 1,152 会话的数字，M4 权重公开后长上下文检索质量能不能保持，昇腾 950DT 上的端到端数据，SSD 在长期写入下的磨损和尾延迟。这几项都有结果之后，SSD 在容量受限、命中率和预取窗口都合适的场景里，才可能成为长上下文推理的容量层。MFlashKV 已经在 M4 上验证了这条路（厂商自测）。能不能在别的模型上走通，取决于团队是否愿意为存储改训练。

---

**来源与说明：** 本文依据 MiniMax 2026 年 12 月 6 日的 [MFlashKV 论文](https://arxiv.org/abs/2612.09588)、[MSA2 论文](https://arxiv.org/abs/2612.07395)、[MiniMax 官方博客](https://www.minimax.io/blog/mflashkv-open)和 [GitHub 仓库](https://github.com/MiniMax-AI/MFlashKV)，以及 [M4 技术报告](https://github.com/MiniMax-AI/MiniMax-M4)。所有性能数字为 MiniMax 自测，本文没有独立复现；M4 权重截至 2026 年 12 月 9 日未公开；本文没有在昇腾硬件上实测。不改模型部分的方法来自各项目公开文档，具体效果取决于模型和工作负载。
