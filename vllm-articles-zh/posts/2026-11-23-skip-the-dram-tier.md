---
title: "跳过 DRAM 层级：用 MoRI UMBP 在 NVMe 上运行智能体 KV 缓存"
title_en: "Skip the DRAM Tier: MoRI UMBP Runs the Agentic KV Cache on NVMe"
date: 2026-11-23
source: https://vllm.ai/blog/2026-11-23-skip-the-dram-tier
crawled: 2026-12-22
translated: 2026-12-22
---

# 跳过 DRAM 层级：用 MoRI UMBP 在 NVMe 上运行智能体 KV 缓存

> 原文：[Skip the DRAM Tier: MoRI UMBP Runs the Agentic KV Cache on NVMe](https://vllm.ai/blog/2026-11-23-skip-the-dram-tier) · vLLM 博客

作者：AMD 和 Embedded LLM

[#performance](https://vllm.ai/blog/tags/performance)[#rocm](https://vllm.ai/blog/tags/rocm)[#amd](https://vllm.ai/blog/tags/amd)[#prefix caching](https://vllm.ai/blog/tags/prefix caching)

智能体服务（agentic serving）的流量大多来自反复重发长前缀的多轮会话。在回放真实 Claude Code 会话的 [AgentX](https://inferencex.semianalysis.com/agentx) 基准中，轮次输入 token 中位数为 142K，其中超过 96% 是服务器已经见过的前缀 [[3]](#ref-3)。

KV 缓存命中意味着 prefill 节点只需处理那一小段增量。未命中则迫使前缀被完整重算，既烧掉 GPU 时间又推迟首 token。在我们 42 次 Kimi-K3 on vLLM 运行中，把 KV 缓存命中率提高提示词 token 的 1%（例如从 95% 到 96%），约值 10% 的吞吐（图 3）。

KV 缓存命中要求会话的前缀在下一轮到来时仍在内存里。几十个会话同时打开，内存很快耗尽。GPU 显存最先用完，主机 DRAM 是通常的下一层级。但 DRAM 也会被填满：在我们的运行中，Kimi-K3 每小时向池写入 2.3 到 4.6 TB 的 KV，因此一个标价约 76,000 美元的 1.8 TB DRAM 池，只能装下最近 23 到 47 分钟的量。

由此我们想到一个简单的问题：为什么不跳过 DRAM 层级，把 vLLM 的 KV 池直接放到 NVMe 上？我们在 AMD Instinct™ MI355X GPU 上用 UMBP——AMD 开源 MoRI 库中的 KV 缓存池——做了尝试。同等容量下，Kimi-K3 上 NVMe 与 DRAM 的吞吐差距在 1% 以内，两组运行在不同的机器上进行（图 1）。在另一个提示词更长的负载上，NVMe 与同容量 DRAM 池的差距也在 1% 以内。NVMe 池没有 DRAM 层级：DRAM 只在 KV 写往盘的途中做缓冲、并为读取做暂存，约 80 GB，而 DRAM 池是 1.8 TB。而 NVMe 的成本随其写入的 KV 走，不是随其保存的 KV 走，因此额定寿命承受得住 Kimi-K3 写入量的盘，价格低于那个 DRAM 池，还能装下整整一天的 KV。

大型 GPU 集群的运维者面对的是同样的问题：

> “智能体负载让会话一开就是几分钟或几小时，其 KV 缓存很快就会超出 GPU 显存和主机 DRAM。这样的结果——同等池容量下 NVMe 追平 DRAM——改变了我们为 AI 集群规划 KV 缓存容量的思路。很高兴看到这项工作在 vLLM 和 MoRI 中以开放方式完成。”
>
> ——Dennis Kennetz，Oracle Cloud Infrastructure 首席基础设施工程师

DeepSeek 已经把智能体 KV 缓存放到了 SSD 上：其 DeepInfer 引擎的部署说明描述了智能体流量三天的保留期，每 GPU 约 14.4 TB SSD [[4]](#ref-4)。本文借鉴了 DeepInfer 把 KV 缓存放在 SSD 上的思路，以及它的两项技术——逐层加载（layer-wise loading）和有界重放（bounded replay）——下文会在 vLLM 上加以检验。

![Kimi-K3 在 vLLM 上、AgentX 轨迹、1.8 TB 池的分组柱状吞吐图。48 会话时：DRAM 池每 GPU 12,240 tok/s，NVMe 池 12,275（+0.3%）。70 会话时：DRAM 13,380，NVMe 13,492（+0.8%）。96 会话时：DRAM 13,313，NVMe 13,284（−0.2%）。KV 缓存命中率 DRAM / NVMe 分别为：96.62% / 96.67%、95.57% / 95.65% 和 94.50% / 94.48%。](https://vllm.ai/blog-assets/figures/2026-11-23-skip-the-dram-tier/fig1-same-size.png)

Kimi-K3 在 vLLM 上、AgentX 轨迹、1.8 TB 池的分组柱状吞吐图。48 会话时：DRAM 池每 GPU 12,240 tok/s，NVMe 池 12,275（+0.3%）。70 会话时：DRAM 13,380，NVMe 13,492（+0.8%）。96 会话时：DRAM 13,313，NVMe 13,284（−0.2%）。KV 缓存命中率 DRAM / NVMe 分别为：96.62% / 96.67%、95.57% / 95.65% 和 94.50% / 94.48%。

**图 1。** *vLLM 上的 Kimi-K3：1.8 TB DRAM 池与 1.8 TB NVMe 池在三种负载下的吞吐。NVMe 池在盘前保留了 64 GB 的 DRAM 写缓冲。*

## TL;DR

- **同容量，同吞吐。**在 vLLM 上，1.8 TB NVMe KV 池追平了 1.8 TB DRAM 池：Kimi-K3 的吞吐在 48、70 和 96 个并发会话下差距都在 1% 以内，两组运行在不同的机器上进行。更长的提示词下，70 会话时 NVMe 与同容量 DRAM 池的差距也在 1% 以内。
- **没有 DRAM 层级。**KV 池的全部 1.8 TB 都在 NVMe 上。DRAM 只缓冲最后一两分钟的写入（64 GB）并为来自盘的读取做暂存（16 GiB）：约 80 GB，不足池容量的 5%。70 会话时去掉写缓冲运行也没有代价；更重的负载下请保留它。
- **原因。**吞吐跟随 KV 缓存命中率，而以相同方式驱逐的同容量池留下相同的 KV。vLLM 异步加载 KV，因此在繁忙的引擎上，NVMe 较慢的加载在请求等待 prefill 期间就完成了。
- **NVMe 买到什么。**保留时长。DRAM 按保有的 TB 计费；NVMe 按写入的 TB 计费。按挂牌价，额定承受 Kimi-K3 每天 83 TB 写入的盘，花约 59,000 美元即可保留一天的 KV；76,000 美元的 DRAM 池只保得住 31 分钟。
- **局限与路线图。**GPU 算出的每一块 KV 都会写到盘上，造成磨损，我们将用池的分布式版本把这些写入分摊到更多 SSD 上。

## KV 池在 vLLM 上如何工作

vLLM 把最近提示词的 KV 保存在 GPU 显存的前缀缓存里。GPU 显存填满后，vLLM 丢弃最久未使用的块，之后回来的会话就必须重算其前缀。KV 池把这些 KV 放到更大的地方：主机 DRAM 或本地 NVMe。prefill 引擎把它算出的每个 KV 块存入池。当后续轮次的前缀不再在 GPU 显存中时，vLLM 从池里把它加载回来，而不是重算（图 2）。本文中的 KV 缓存命中率把两处都计入：即提示词 token 中 KV 来自 GPU 显存或池的份额。

我们使用的是 [MoRI](https://github.com/ROCm/mori)（AMD 的 RDMA GPU 通信开源库）中的 KV 缓存池 UMBP。vLLM 已在 AMD GPU 上用 MoRI 把 KV 从 prefill 节点送往解码节点；Kimi 在 AMD Instinct™ GPU 上的智能体服务也由 UMBP 驱动，由 AMD 与 Moonshot AI 联合设计 [[3]](#ref-3)。UMBP 全称统一内存与带宽池（unified memory and bandwidth pool），按键存储 KV 块，并决定每个块放在哪里、满了以后驱逐什么。在我们的测试中，它作为独立的服务器进程运行在 vLLM prefill 引擎旁边，后者通过 KV 连接器 `UMBPStoreConnector` 访问它。

我们对比了两个相同容量（1.8 TB）的池：

- **DRAM 池。**UMBP 把所有块保存在主机内存中，满了就驱逐最久未使用的 KV。
- **NVMe 池。**新 KV 先落入一个小的 DRAM 写缓冲（多数运行中为 64 GB），缓冲填满后转移到两块本地 NVMe 盘上。仍在缓冲中的块命中则从 DRAM 加载；命中盘上的块则先读入 16 GiB 的暂存缓冲，再从那里拷贝到 GPU 显存。

这些盘是本地 NVMe SSD：每节点两块 Micron 7450 PRO，每块 3.84 TB，额定约每日一次整盘写入，各自格式化为 ext4，无 RAID。UMBP 在这些文件系统上以段文件保存 KV，并通过 io\_uring 的直接 I/O 读取，因此 Linux 页缓存永远不会用 DRAM 服务读取。没有 NVMe-oF，也没有共享或网络文件系统；当一个池跨越两个节点时，UMBP 自己通过 RDMA 在节点间移动块。

图 3 和图 5 中的许多运行在盘前放了更大的 DRAM 层级；我们称之为 DRAM + NVMe 池。

![prefill 节点上的两条数据路径。DRAM 池：vLLM prefill 引擎把 KV 存入/加载自一个 UMBP 池服务器，后者把 1.8 TB 保存在主机内存中并驱逐最久未使用的 KV。NVMe 池：引擎把 KV 存入 64 GB（或 4 MiB）的 DRAM 写缓冲并从它加载较新的块；缓冲把块继续写到两块盘上的 1.8 TB NVMe，以 256 MiB 段文件存放；命中已在盘上的块时，用直接 I/O 读入 16 GiB 暂存缓冲，引擎再从那里加载。](https://vllm.ai/blog-assets/figures/2026-11-23-skip-the-dram-tier/fig2-datapath.png)

prefill 节点上的两条数据路径。DRAM 池：vLLM prefill 引擎把 KV 存入/加载自一个 UMBP 池服务器，后者把 1.8 TB 保存在主机内存中并驱逐最久未使用的 KV。NVMe 池：引擎把 KV 存入 64 GB（或 4 MiB）的 DRAM 写缓冲并从它加载较新的块；缓冲把块继续写到两块盘上的 1.8 TB NVMe，以 256 MiB 段文件存放；命中已在盘上的块时，用直接 I/O 读入 16 GiB 暂存缓冲，引擎再从那里加载。

**图 2。** *KV 池的位置：DRAM 池与 NVMe 池。*

我们的大多数测试使用混合模型 Kimi-K3。它的 93 层中，69 层使用线性注意力（KDA），保存固定大小的运行状态而非逐 token 的 KV；其余 24 层使用 MLA，为每个 token 保存压缩 KV。因此 Kimi-K3 的池既装 KV 块，也装 KDA 状态的检查点，后续轮次可以从中在提示词中途恢复。DeepSeek-V4-Pro 和 DeepSeek-V4.1-Flash 提供了几个佐证数据点，完整数字见附录：DeepSeek-V4-Pro 重复了 DRAM 与 NVMe 的对比并为 KV 加载计时，DeepSeek-V4.1-Flash 测试了一项面向滑动窗口层的技术。

我们将 Kimi-K3 和 DeepSeek-V4-Pro 以 1P1D 部署在 16 块 MI355X GPU 上：TP8 prefill + TP8 解码。prefill 节点经 RDMA 把每个请求的 KV 发往解码节点，多数测试中它同时承载池。AgentX 背后的负载发生器 AIPerf 按录制的时间节奏回放了两个公开的智能体负载：

- **AgentX 轨迹：**SemiAnalysis 为 AgentX（其 InferenceX 套件中的智能体基准）录制的 393 个 Claude Code 会话。
- **kvlab 40 天语料：**约 3,200 个 WEKA 自家智能体流量会话，录制于 2026 年 9 月 5 日至 10 月 14 日，随 [kvlab](https://github.com/weka/kvlab)（WEKA 的开源智能体回放基准）发布。它的提示词更长：我们运行所回放的请求中位数为 165K token，而 AgentX 为 142K。

负载指同时回放的会话数。附录给出完整设置。

## 同等容量下，NVMe 追平了 DRAM

在 48、70 和 96 个会话下，NVMe 与 DRAM 的差距保持在 1% 以内（图 1）。每项对比回放 AgentX 轨迹一小时，两种池各跑一次，在同一批机器上背靠背进行，镜像与设置相同，且两个池都经历了填满与驱逐。在另一对机器上重复全部三种负载，NVMe 领先 0.4%、0.5% 和 0.9%；同一对机器上重复同一配置的波动为 0.3% 到 0.45%。吞吐按 AgentX 的口径统计：全部 16 块 GPU 上每 GPU 每秒的输入与输出 token 数，含命中的提示词 token。

KV 缓存命中率的差异最多为提示词 token 的 0.08%。首 token 时间（TTFT）中位数在 48 和 70 会话下相差不超过 0.3 s，96 会话下不超过 0.8 s——此时请求要排队约 24 s。

这些运行主要依赖 GPU 显存：三种负载下它分别服务了 96%、90% 和 79% 的提示词 token，池只服务 1%、5% 和 16%。盘每小时承受 2.3 到 3.5 TB 写入，是读取量的 17、3.8 和 1.5 倍；读取峰值每小时 2.3 TB，约 0.64 GB/s。

### DRAM 只缓冲写入、暂存读取

NVMe 池在两处使用 DRAM：一个 64 GB 写缓冲，接收发往盘途中的新 KV；一个 16 GiB 暂存缓冲，在 GPU 拷贝前接收来自盘的读取。按图 1 的写入速率，写缓冲只装得下最近一到两分钟的新 KV，而且只服务了池读取的 0.6% 到 1.6%。因此我们也试着去掉它运行：把它设为 4 MiB（UMBP 分层策略接受的最小值），盘上仍保留 1.8 TB：

| **Kimi-K3，AgentX，70 会话** | **每 GPU tok/s** | **KV 缓存命中率** | **TTFT p50 / p90** |
| --- | --- | --- | --- |
| 1.8 TB DRAM 池 | 13,380 | 95.57% | 5.19 / 23.40 s |
| 1.8 TB NVMe 池，64 GB DRAM 写缓冲 | 13,492（+0.8%） | 95.65% | 4.89 / 21.26 s |
| 1.8 TB NVMe 池，无写缓冲 | 13,847（+3.5%） | 95.79% | 5.53 / 19.18 s |

去掉写缓冲后，NVMe 池比 DRAM 池快 3.5%。在另一对机器上的重复又加了 96 会话：

| **Kimi-K3，AgentX，另一对机器** | **每 GPU tok/s** | **KV 缓存命中率** | **TTFT p50 / p90** |
| --- | --- | --- | --- |
| 70 会话，1.8 TB DRAM 池 | 13,730 | 95.64% | 4.73 / 21.36 s |
| 70 会话，1.8 TB NVMe 池，无写缓冲 | 14,078（+2.5%） | 95.83% | 4.27 / 16.08 s |
| 96 会话，1.8 TB DRAM 池 | 13,296 | 94.43% | 24.60 / 67.20 s |
| 96 会话，1.8 TB NVMe 池，无写缓冲 | 12,403（−6.7%） | 94.00% | 23.38 / 94.56 s |

70 会话下，两对机器上的池都不需要写缓冲，下面的长提示词对比也没有用它。96 会话时写缓冲就重要了：池服务了约 15% 的提示词 token，盘每小时承受 3.2 TB 写入；去掉缓冲后，KV 缓存命中率低了提示词 token 的 0.43%，按图 3 的拟合约值 4%，请求等 prefill 的时间更长，吞吐低 6.7%。有 64 GB 缓冲时，NVMe 在 96 会话下追平 DRAM（图 1）。以上每次结果都是单次运行。

### 更长的提示词

KV 加载量随提示词增长，因此我们也跑了 kvlab 语料。70 会话下，无写缓冲的 1.8 TB NVMe 池达到每 GPU 8,110 tok/s；1.8 TB DRAM 池为 8,162，NVMe 落后 0.6%。NVMe 池的 KV 缓存命中率高出提示词 token 的 0.29%（91.89% 对 91.60%）。其 TTFT 中位数为 88.8 s 对 92.6 s，TTFT p90 为 156.9 s 对 149.1 s。每项都是单次运行，所在集群上同一配置的逐次波动约 ±2.5%。

| **Kimi-K3，kvlab 语料，70 会话** | **每 GPU tok/s** | **KV 缓存命中率** | **TTFT p50 / p90** |
| --- | --- | --- | --- |
| 1.8 TB DRAM 池 | 8,162 | 91.60% | 92.6 / 149.1 s |
| 1.8 TB NVMe 池，无写缓冲 | 8,110（−0.6%） | 91.89% | 88.8 / 156.9 s |

DeepSeek-V4-Pro 在 kvlab 语料上的三项对比与 DRAM 的差距都在 1.2% 以内，其中两项的池从未填满（附录）。

## NVMe 为什么跟得上

从 NVMe 读取比从 DRAM 读取慢。三个事实阻止了这一点传导到吞吐上。

**吞吐跟随 KV 缓存命中率，而同容量的池留下相同的 KV。**每个未命中的提示词 token 都会变成 prefill 节点上的工作。96% 命中率下 prefill 节点计算 4% 的提示词 token；95% 时计算 5%，同样流量下多了 25% 的 prefill 工作。在 AgentX 轨迹上 70 会话的 42 次 Kimi-K3 运行中（池分布在 DRAM、NVMe 或两者，容量与设置各异），仅 KV 缓存命中率一项就解释了吞吐方差的 96%；去掉唯一一次 0.9 TB 池的运行则为 92%（图 3）。提示词 token 多 1% 由 KV 缓存服务，约值每 GPU 1,280 tok/s。

![70 会话、42 次 Kimi-K3 运行的散点图：每 GPU 吞吐对 KV 缓存命中率。各运行沿一条 R² 为 0.96 的直线上升，从 92.56% KV 缓存命中率下的每 GPU 9,851 tok/s 到接近 96% 时的约 14,200。DRAM 池、两节点 DRAM 池、DRAM + NVMe 池和 NVMe 池都靠近这条线；使用 4 GiB 段文件的 NVMe 池偏离最远。](https://vllm.ai/blog-assets/figures/2026-11-23-skip-the-dram-tier/fig3-hit-rate.png)

70 会话、42 次 Kimi-K3 运行的散点图：每 GPU 吞吐对 KV 缓存命中率。各运行沿一条 R² 为 0.96 的直线上升，从 92.56% KV 缓存命中率下的每 GPU 9,851 tok/s 到接近 96% 时的约 14,200。DRAM 池、两节点 DRAM 池、DRAM + NVMe 池和 NVMe 池都靠近这条线；使用 4 GiB 段文件的 NVMe 池偏离最远。

**图 3。** *AgentX 轨迹上的 Kimi-K3：吞吐对 KV 缓存命中率，每个点一次运行。*

池留下什么取决于它的容量和驱逐策略，而不是介质。两种池运行相同的驱逐规则：最冷的 KV 先走，检查点比 KV 老化更快。因此同容量下它们留下的 KV 几乎相同：AgentX 轨迹上的六次 Kimi-K3 对比中，KV 缓存命中率相差不超过提示词 token 的 0.08%。这需要对 NVMe 池释放空间的方式做一处修复，即下面的第一条经验。

**一次命中的价值远高于它的加载开销。**在 MoRI 指南的单请求测试中，128K token 前缀下，DRAM 命中后 0.45 s 出首 token，NVMe 命中后 0.84 s，重算则要 7.7 s（SGLang 下的 Kimi-K2.6，八块盘，其中六块在第二个节点上）[[1]](#ref-1)。完全没有排队时，NVMe 给一次命中增加约 0.4 s；一次未命中增加约 7 s。

**加载在请求等待 prefill 期间完成。**vLLM 的 KV 连接器 API 允许连接器异步加载 KV：调度器把该请求压后到其 KV 到达，同时继续调度其他请求。UMBP 的连接器还异步查找 KV。在繁忙的引擎上，请求本来就要在 prefill 队列里等，加载正好装进这段等待（图 4）。DeepSeek-V4-Pro 在 64 会话下，从 DRAM 加载耗时 0.80 s、从 NVMe 0.85 s，并比该请求的 prefill 开始提前约 2 s 完成。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/skip-dram-async-load.html)

**图 4。** *KV 加载藏在对 prefill 槽位的等待之中。*

vLLM 的连接器 API 让我们直接获得了这种重叠；在 SGLang 下，我们的 NVMe 池运行需要额外的、未上游化的补丁才能做到。

DeepInfer 的逐层加载走的是另一条路：在前向传播期间一次一层地把 KV 拷入 GPU 显存。我们把它实现到了带 NVMe 池的 Kimi-K3 的 vLLM 中。在空闲引擎上，它服务单次池命中快 14% 到 55%（一项测试中 0.91 s 对 1.32 s），但在负载下，它在我们跑过的每个会话数上都只与异步加载的平均 TTFT 和 prefill 吞吐打平（附录）。发起加载的请求确实更早开始，但批内其余请求也相应多等了那么多。

## NVMe 买到的是什么：保留时长

NVMe 买到的是保留时长（retention）：更大的池把每个会话的 KV 留得更久，轮间暂停的会话仍能找到自己的前缀。

**会话超出层级的容量时，该层的吞吐会崩塌。**图 5 跟踪 kvlab 语料上随会话增长的 Kimi-K3。只用 GPU 显存时，KV 缓存命中率从 32 会话的 90% 跌到 48 会话的 41%，吞吐下降 80%。1.0 TB DRAM 池在 32 会话后开始下滑，到 70 会话损失了 81% 的吞吐。4.6 TB NVMe 池分布在两节点的盘上，在其运行的每种负载下都把 KV 缓存命中率保持在 92.7% 到 95.8% 之间。70 会话时它达到每 GPU 8,813 tok/s（是 1.0 TB DRAM 池的 5.1 倍），KV 缓存命中率保持 93%，而 DRAM 为 52%。差距来自容量而非介质：另一次运行中，1.8 TB DRAM 池在 70 会话仍保持 91% 的命中率（附录）。1.0 TB DRAM 前置 1.8 TB NVMe 的池，在与 4.6 TB NVMe 池共同的每种负载下差距都在 3% 以内。

![kvlab 语料上每 GPU 吞吐对并发会话数。仅 GPU 显存：8、16、32、48 和 70 会话时分别为 6,261、8,255、7,210、1,439 和至多 1,062 tok/s/GPU，KV 缓存命中率跌至 41% 和约 6%。加 1.0 TB DRAM 池：6,681、9,274、9,077、5,783 和 1,725，命中率 48 会话 88%、70 会话 52%。1.0 TB DRAM 加 1.8 TB NVMe：6,643、9,520、11,064、9,345 和 9,074。4.6 TB NVMe 池：8、16、32 和 70 会话时为 6,608、9,466、10,928 和 8,813，70 会话命中率 93%。](https://vllm.ai/blog-assets/figures/2026-11-23-skip-the-dram-tier/fig5-load-sweep.png)

kvlab 语料上每 GPU 吞吐对并发会话数。仅 GPU 显存：8、16、32、48 和 70 会话时分别为 6,261、8,255、7,210、1,439 和至多 1,062 tok/s/GPU，KV 缓存命中率跌至 41% 和约 6%。加 1.0 TB DRAM 池：6,681、9,274、9,077、5,783 和 1,725，命中率 48 会话 88%、70 会话 52%。1.0 TB DRAM 加 1.8 TB NVMe：6,643、9,520、11,064、9,345 和 9,074。4.6 TB NVMe 池：8、16、32 和 70 会话时为 6,608、9,466、10,928 和 8,813，70 会话命中率 93%。

**图 5。** *kvlab 语料上的 Kimi-K3：各内存层级组合下吞吐对并发会话数。*

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/skip-dram-agents-at-scale.html)

下跌之所以陡峭，是因为每次未命中会引发更多未命中：重算拖住 prefill 节点，队列变长，会话轮间等待更久，其 KV 必须在池中存活更久。70 会话时 DRAM 池的 TTFT 中位数达到 743 s。

**池能保留 KV 的时长等于容量除以写入速率。**按每小时 2.3 到 4.6 TB 的写入，1.8 TB 池能保留 23 到 47 分钟的 Kimi-K3 KV：AgentX 轨迹上 70 会话为 36 分钟，96 会话为 31 分钟。够不够取决于会话轮间暂停多久。我们把 AgentX 轨迹的录制时间节奏回放进一个最近最少使用（LRU）池的模型（图 6）。保留 36 分钟的池比从不驱逐的池多漏掉约 1% 的提示词 token；一小时时额外未命中率为 0.7%，三小时时为 0.3%。把池从 1.8 TB 扩到 3.0 TB 时，模型预测增益为提示词 token 的 0.34%，实测 0.32%。

![AgentX 轨迹的双对数曲线：相对从不驱逐的池的额外提示词 token 未命中份额，对池在最后一次使用后保留 KV 的时长。1 分钟时约 14%，5 分钟时 4%，36 分钟时 1.0%，1 小时 0.7%，3.2 小时 0.27%，24 小时 0.03%。](https://vllm.ai/blog-assets/figures/2026-11-23-skip-the-dram-tier/fig6-retention.png)

AgentX 轨迹的双对数曲线：相对从不驱逐的池的额外提示词 token 未命中份额，对池在最后一次使用后保留 KV 的时长。1 分钟时约 14%，5 分钟时 4%，36 分钟时 1.0%，1 小时 0.7%，3.2 小时 0.27%，24 小时 0.03%。

**图 6。** *额外未命中的提示词 token 对池保留 KV 的时长：在 AgentX 轨迹录制时间节奏上运行的 LRU 池模型。*

## 成本几何：DRAM 按保有 TB 计费，NVMe 按写入 TB 计费

[DatacenterDisk](https://datacenterdisk.com/tools/ai-memory-capex-calculator/) 的报价约为服务器 DDR5 每 GB 42 美元、企业级 SSD 每 TB 666 美元（2026 年 11 月 13 日的挂牌价中位数）。DRAM 池的成本就是购置价：每保有一 TB 约 42,000 美元。NVMe 池则因写入而磨损：额定每日整盘写一次的盘五年内可写 1,825 次，因此每写入一 TB 约消耗 0.36 美元的盘（666 ÷ 1,825）。

**按写入量为 NVMe 配容。**prefill 引擎算出的每个块都会进池，无论后续轮次是否读回。AgentX 轨迹 96 会话下，Kimi-K3 每小时写入 3.5 TB，即每天 83 TB。我们的 1.8 TB 测试池压在两块 3.84 TB、额定约每日一写的盘上。96 会话时这对盘每天约写 11 次，额定寿命约五个半月耗尽。我们将通过池的分布式版本把这些写入分摊到更多 SSD 上。额定每日一写的盘加起来须达到 83 TB，而这个容量恰好装下一天的 KV。因此最多一天的保留时长内，更大的 NVMe 池不额外花钱，而更大的 DRAM 池每 TB 花 42,000 美元（图 7）。

NVMe 池的五年成本取两者较大者——盘的购置价，或其写入消耗的盘寿命——再加约 3,400 美元的 DRAM：64 GB 写缓冲加 16 GiB 暂存。这就是为什么 1.8 TB NVMe 池（磨损后更换）与保留一整天的 83 TB 池成本相同，约 59,000 美元。1.8 TB DRAM 池约 76,000 美元，保留一天的 DRAM 池约 350 万美元。保留时长低于约 24 分钟（此写入速率下 1.4 TB）时，DRAM 反而是更便宜的池。

![Kimi-K3 96 会话、AgentX 轨迹、每小时写 3.5 TB 下，五年成本对池保留 KV 时长的双对数图。DRAM 线从 12 分钟的约 30,000 升至一天的 350 万；NVMe 线在一天之前保持在约 59,000 平坦，之后随容量上升。标注点：1.8 TB DRAM 保 31 分钟花 76,000；1.8 TB NVMe 保 31 分钟花 59,000；83 TB NVMe 保一天花 59,000。](https://vllm.ai/blog-assets/figures/2026-11-23-skip-the-dram-tier/fig7-cost.png)

Kimi-K3 96 会话、AgentX 轨迹、每小时写 3.5 TB 下，五年成本对池保留 KV 时长的双对数图。DRAM 线从 12 分钟的约 30,000 升至一天的 350 万；NVMe 线在一天之前保持在约 59,000 平坦，之后随容量上升。标注点：1.8 TB DRAM 保 31 分钟花 76,000；1.8 TB NVMe 保 31 分钟花 59,000；83 TB NVMe 保一天花 59,000。

**图 7。** *AgentX 轨迹 96 会话 Kimi-K3 的五年成本对保留时长。我们按挂牌价做的算术。*

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/skip-dram-retention-cost.html)

一天的保留能买到什么？按图 6 的模型，相对 31 分钟，一天能把 AgentX 轨迹上的未命中减少约 1% 的提示词 token；按图 3 的拟合，约值 10% 的吞吐。这一估计串联了两个拟合模型：保留模型我们只在 36 分钟到一小时之间校验过，吞吐拟合则来自 70 会话的运行。

更少的写入需要更少的盘。Kimi-K3 的写入一多半是检查点，下面的经验 3 展示了丢弃旧检查点能把写入砍掉多少。

这些成本是按挂牌价做的算术，不是测量：它们假设负载五年不间断运行，且未计入电力、机架空间和承载硬盘的服务器。

## 我们做了什么：三条经验

在 NVMe 上，有一个设置很关键。用 UMBP 默认的段文件，NVMe 池在 AgentX 轨迹 70 会话的 Kimi-K3 上比 DRAM 慢 12.8%；更小的文件弥合了这一差距。另外两项改动无论什么介质都能提高 KV 缓存命中率；我们在 DRAM 和 DRAM + NVMe 池上测了它们。各项都在各自的设置上单独测量，因此收益不可叠加。

**1. 用小段文件释放 NVMe 空间。**在 NVMe 上，UMBP 只做追加：把每个块写在某个段文件的末尾。驱逐一个块本身并不释放空间；只有 UMBP 删除整个文件，空间才回来。为了腾出空间，UMBP 挑选活块最少、最久未用的文件，并把其中仍存活的内容一并驱逐 [[1]](#ref-1)。默认的 4 GiB 文件下，每删一个文件都会连同陈旧 KV 一起扔掉会话仍在使用的 KV。改用 256 MiB 文件（我们唯一改动的设置）后，Kimi-K3 在 70 会话的 KV 缓存命中率从 94.45% 升到 95.65%，TTFT p90 从 63.0 s 降到 21.3 s，吞吐提升 15.6%，从每 GPU 11,672 到 13,492 tok/s。这使 NVMe 从落后 DRAM 12.8% 变为领先 0.8%。更小的文件要打开更多文件。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/skip-dram-segment-files.html)

**2. 告诉池 GPU 还在服务哪些 KV。**GPU 显存自己服务最热的前缀，池从未见到它们被读取。在池看来它们无人使用，于是最先被驱逐；等 GPU 显存后来丢掉某个块时，池里的副本早已不在。有了 touch 之后，vLLM 的连接器把每次 GPU 前缀命中上报给池，池将这些块标记为最近使用（[MoRI #779](https://github.com/ROCm/mori/pull/779) 和 [charxwu/vllm-upstream#19](https://github.com/charxwu/vllm-upstream/pull/19)）。在 70 会话、DRAM + NVMe 池的 Kimi-K3 上，touch 在两次测试中分别带来 2.1% 和 3.9% 的吞吐提升，并把 TTFT p99 从 70–77 s 降到 35–43 s。图 1 的两种池都用了 touch，采用的版本还会刷新盘上的副本（[MoRI #882](https://github.com/ROCm/mori/pull/882)）。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/skip-dram-touch.html)

**3. 更频繁地为混合模型做检查点。**只有当 GPU 显存或池在该位置持有模型的完整状态时，一轮才能复用前缀，而 Kimi-K3 的 KDA 状态只存在于 vLLM 留下检查点的地方。默认情况下 vLLM 在每个提示词末尾留一个检查点，因此只与早前提示词部分重叠的一轮，在两者分岔处找不到检查点，只能重算。每 7,168 token 加一个检查点（`--prefix-cache-retention-interval 7168`）后，KV 缓存命中率从 91.4% 升至 95.6%，吞吐提升 33%，从每 GPU 5,113 到 6,791 tok/s（kvlab 语料，8 会话，DRAM 池）。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/skip-dram-checkpoints.html)

检查点是要花写入的：即便按 vLLM 默认间距，它们也占 AgentX 轨迹上 Kimi-K3 NVMe 写入的一半以上。一旦后续轮次从某个检查点恢复并远远越过它，连接器就可将其标记为已替换，UMBP 会在它离开 DRAM 时直接丢弃，而不是搬到 NVMe。盘前有 1.8 TB DRAM 时，这在 70 会话下把 NVMe 写入削减 53%，从每小时 2.26 降到 1.05 TB。KV 缓存命中率不变，但吞吐下降 1.0%，TTFT p99 从 38 s 升到 62 s。在小的写缓冲后面，能在到达 NVMe 前被替换掉的检查点更少。图 1 的运行一个也没丢。

滑动窗口层有同样的问题。DeepSeek-V4.1-Flash 的窗口只有 128 token，因此 DeepInfer 的有界重放不保存窗口检查点，命中时用最后 128 个 token 重建窗口。相比每 2K token 一个窗口检查点，这带来了 2.2× 的吞吐（DRAM 池，288 会话，kvlab 语料）。DeepSeek-V4-Pro 的结果见附录。

## 按你的负载为池配容

1. **测量写入速率。**跑你的峰值负载，读出池每小时向盘写入多少 TB；UMBP 在 `/metrics` 上提供计数器，单节点从池服务器读取，跨节点的池从其 master 读取。
2. **选定保留时长。**容量等于写入速率乘以 KV 必须存活的时长。要为你的流量给某个保留时长定价，取每个后续请求会复用的提示词块，度量它距上次使用的时间：保留时长为 T 的池会漏掉所有间隔超过 T 的块。图 6 就是这么做出来的。
3. **检查盘的磨损。**如果池会写满它的盘，每日写入次数等于 24 除以以小时计的保留时长。保留一整天的池每天把每块盘写一遍；更小的池需要额定寿命更高的盘，或者更少的写入。

## 局限

- **重读取。**同容量运行中，池最多服务了 16% 的提示词 token。我们尚未在池服务大部分提示词 token 的场景下对比 NVMe 与 DRAM。DeepSeek-V4-Pro 的池在 64 会话以上就会如此，DRAM 池读取峰值接近 27 GB/s、服务 64% 到 86% 的提示词 token，而我们的 DeepSeek-V4-Pro 对比止于 64。
- **轻流量。**没有队列可以隐藏时，NVMe 加载会把额外时间加到 TTFT 上：MoRI 的测试中，128K token 前缀约 0.4 s。
- **单次运行。**多数结果（包括无写缓冲的运行和长提示词对比）都是单次运行。
- **规模。**我们最大的 NVMe 池为 4.6 TB，跨两个节点；保留一天的池是算术推算。每次运行都在 MI355X GPU 上使用 UMBP，DeepSeek-V4.1-Flash 尚未在 NVMe 上运行过。
- **上游代码。**我们运行中的一些改动仍在进入上游的路上。其中几项已是开放的 pull request，我们正在把其余的落入 vLLM 和 MoRI；附录逐项列出了状态。
- **每 token KV 更多的模型。**Kimi-K3 和 DeepSeek-V4-Pro 每 token 存的 KV 很少。Kimi-K3 每 token 约 14 KB KV（24 个 MLA 层在 FP8 KV 下各 576 字节），DeepSeek-V4-Pro 在 FP8 KV 下约 5.5 KB、BF16 下约 9.9 KB（不含检查点）。本文所有运行对两个模型都用 FP8 KV。不带 MLA 的稠密模型每 token 要存许多倍，所需的盘带宽也成比例增加。

## 在 vLLM 上运行

`UMBPStoreConnector` 已进入 vLLM main；它由始于 [#61789](https://github.com/vllm-project/vllm/pull/61789)、终于 11 月 13 日的十连发 pull request 落地。prefill 引擎把它加到与 `MoRIIOConnector`（负责把 KV 发往解码节点）并列的 KV 传输配置里；解码引擎只保留 MoRIIO 的消费端。我们 Kimi-K3 运行的相关标志如下：

```
vllm serve moonshotai/Kimi-K3 --tensor-parallel-size 8 \
  --enable-prefix-caching --prefix-cache-retention-interval 7168 \
  --kv-transfer-config '{"kv_connector": "MultiConnector", "kv_role": "kv_both",
    "kv_connector_extra_config": {"connectors": [
      {"kv_connector": "MoRIIOConnector", "kv_role": "kv_producer",
       "kv_connector_extra_config": {"backend": "rdma"}},
      {"kv_connector": "UMBPStoreConnector", "kv_role": "kv_both",
       "kv_connector_extra_config": {"mode": "standalone", "endpoint": "/run/umbp/pool.sock",
         "load_async": true, "lookup_async": true, "enable_partial_hash_hits": true}}]}}'
```

我们的 kvlab 运行设置了 `--prefix-cache-retention-interval 7168`；图 1 的 AgentX 运行保留 vLLM 默认值。`enable_partial_hash_hits` 允许命中在任意哈希块处结束，哈希块可以小于 KV 缓存块。

UMBP 池服务器与引擎同节点运行。其分层策略（`policy.json`）指明各盘及其容量，并把 64 GB 写缓冲放在它们前面。缓冲驱逐块时才把块移到盘上（`"offload_trigger": "on_evict"`），且从不拷回（`"promote_trigger": "never"`），因此命中盘上的块总是从盘读取。服务器命令：

```
UMBP_BACKEND_POLICY=policy.json UMBP_DRAM_CAPACITY=64000000000 UMBP_DRAM_USE_HUGEPAGES=1 \
UMBP_SSD_SEGMENT_SIZE=268435456 UMBP_SSD_VERIFY_CRC=0 UMBP_SSD_DURABILITY=relaxed \
  umbp_standalone_server unix:///run/umbp/pool.sock
```

`UMBP_SSD_SEGMENT_SIZE=268435456` 设定 256 MiB 段文件。分层策略只在 MoRI #967（11 月 17 日合并）起才遵循那三个 `UMBP_SSD_*` 设置；旧版本构建中，盘会静默保持 4 GiB 段文件、校验和与同步写。`UMBP_SSD_VERIFY_CRC=0` 跳过校验和验证——与不做校验和的 DRAM 对比时，MoRI 指南建议如此；生产池可能需要打开，指南测得验证占一次读取时间的 51% 到 67%。要去掉写缓冲运行（70 会话下它撑得住），设 `UMBP_DRAM_CAPACITY=4194304`（4 MiB，策略接受的最小值），并把策略中 DRAM 层的容量设为 `4194304B`；重负载下请保留 64 GB。

## 致谢

特别感谢 Pin Siang Tan、Tian Di、Ma Ning、Wu Yutong、Wu Yanglong、Zhang Figo、Xiaorui Wu、Bill He、Gilbert Lei、Badr Sowid、Maral Bahari、Ye Hur Cheong、Jun Kang Chow、Tun Jian Tan、HongXia Yang、Sun Peng。同时感谢 DeepSeek 发布 DeepInfer 及其部署说明，这项工作很大程度上受其启发；感谢 SemiAnalysis 的 AgentX 与 InferenceX；感谢 WEKA 的 kvlab 及其 40 天语料。

## 附录：我们如何测试

- **硬件与拓扑。**1P1D 部署在 16 块 AMD Instinct™ MI355X GPU 上：TP8 prefill + TP8 解码，各占一个节点。Kimi-K3 在两个节点上还使用 DCP8（解码上下文并行）。prefill 节点经 RDMA 用 MoRIIO（vLLM 的 MoRI 连接器）把每个请求的 KV 发往解码节点。每次 Kimi-K3 运行中，解码都使用带 4 个起草 token、合成接受长度 3.36 的 DSpark 投机解码，与 AgentX CI 配方一致。每个节点有两块 Micron 7450 PRO NVMe 盘（MTFDKCC3T8TFR，各 3.84 TB，额定约每日 1 次整盘写入），格式化为 ext4、无 RAID；主机配备两颗 AMD EPYC™ 9575F 64 核 CPU 和 3 TB DRAM。节点运行 Linux 6.8，UMBP 通过 io\_uring 的直接 I/O 访问盘。所有运行对两个模型都使用 FP8 KV 缓存。
- **负载。**AgentX 轨迹含 393 个会话、98,827 个请求和 216 亿提示词 token，以 64-token 块的哈希形式发布，因此前缀匹配无需内容即可成立 [[6]](#ref-6)。kvlab 的 40 天语料含 3,190 个会话和 370,658 个请求 [[7]](#ref-7)。转换为 AIPerf 的 `weka_trace` 格式后保留 3,164 个会话和 325,755 个请求、916 亿输入 token，丢弃了 44,903 个无输入的请求。我们运行所回放的请求提示词中位数 165K token、90 分位 306K。AIPerf 以固定数量会话同时运行的方式、按录制的时间节奏回放两个负载。它按内置名称加载 AgentX 轨迹：`--public-dataset semianalysis_cc_traces_weka_062126`；kvlab 运行使用 `wekaio/replay-40d-oct14-337a03810637` 中的文件 `replay-40d-oct14-337a03810637.jsonl`。
- **运行。**AgentX 运行在 37 到 46 分钟预热后测量一小时。kvlab 运行在预热后测量一小时（70 会话时预热约 65 分钟），但每个 8 会话运行和不含检查点改动的 16 会话行测量 30 分钟；DeepSeek-V4-Pro 的窗口检查点测试测量 20 分钟。两种池使用相同的调优。DRAM 层在 97% 满时开始驱逐、93% 停止，NVMe 层为 95% 和 90%。NVMe 运行关闭校验和并使用宽松持久性。一个驱逐类别让 Kimi-K3 的检查点以两倍于 KV 的速度老化；带下列检查点改动的 kvlab 运行使其八倍速老化、不放到 NVMe、并在一次查找后保留五分钟。每项 AgentX 对比中只有池不同：相同镜像和设置，在同一批机器上背靠背运行。第一组 AgentX 对比为每种负载使用不同的一对机器，重复组则全部三种负载用同一对。第一行无写缓冲数据与第一次 70 会话对比共用其 DRAM 运行，其策略在两块盘间对 1.8 TB 的划分略有不同（374 和 1,426 GB，对比 485 和 1,313 GB）。另一对机器上的无写缓冲重复使用相同镜像、设置和划分，每对运行背靠背，池放在两块格式化为 xfs 的 3.84 TB 盘上。图 3 的 42 次运行覆盖 11 对机器上的 26 种配置；后来的重复不在其中。kvlab 运行使用共享集群，同一配置的逐次波动约 ±2.5%。两次无写缓冲的 70 会话对比使用相同的机器和构建。
- **软件。**图 5 的运行与下面最后四行使用 vLLM `0.33.0rc1.dev1065+g083fbac02`。最后四行不含下列检查点改动，其 DRAM 与 NVMe 运行之间的 MoRI 构建相差一个修复，且其 8 会话 DRAM 运行每节点有 2.0 TB DRAM。每节点约 2 TB 的 DeepSeek-V4-Pro 对比运行在与其他 DeepSeek-V4-Pro 行不同的构建上。
- **进入上游途中的改动。**touch 的连接器侧、异步查找的等待和混合模型前缀的恢复位于 [charxwu/vllm-upstream#19](https://github.com/charxwu/vllm-upstream/pull/19)（开放中）。UMBP 的驱逐类别（让 Kimi-K3 检查点快于 KV 老化、可丢弃已替换者）以及设定从 DRAM 向盘移动块的 worker 数的 `UMBP_TRANSITION_WORKERS`，将随后以 pull request 形式给出。kvlab 运行中的检查点改动也是如此：在每条提示词最后 14,336 token 上每 896 token 加检查点（UMBP 直接删除而不写入 NVMe）、查找后暂留检查点，以及一次前向写出多个检查点的 KDA 内核。每个 AgentX 镜像都带有 [vllm#59966](https://github.com/vllm-project/vllm/pull/59966)（开放中；仅影响解码速度），DeepSeek-V4-Pro 运行需要 [#63002](https://github.com/vllm-project/vllm/pull/63002)（开放中）。
- **其他检查点结果。**池中的窗口检查点把 DeepSeek-V4-Pro 的 KV 缓存命中率从 78.4% 提高到 89.9%，吞吐比 vLLM 默认高 76%，从每 GPU 5,298 到 9,326 tok/s（kvlab 语料，64 会话，20 分钟测量）。DeepSeek-V4.1-Flash 上的有界重放从每 GPU 53,011 升至 115,834 tok/s，并把池的每提示词 token 字节数从 1,626 降到 396。

每行是一次对比：一次 DRAM 池运行加一次 NVMe 池运行。

| **工作负载与池** | **负载** | **DRAM，tok/s/GPU** | **NVMe，tok/s/GPU** | **NVMe 相对 DRAM** | **KV 缓存命中率，DRAM / NVMe** | **TTFT p50，DRAM / NVMe** | **TTFT p90，DRAM / NVMe** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **同容量，两池均填满并驱逐** |  |  |  |  |  |  |  |
| Kimi-K3，AgentX，各 1.8 TB | 48 会话 | 12,240 | 12,275 | +0.3% | 96.62% / 96.67% | 1.57 / 1.57 s | 7.92 / 7.15 s |
|  | 70 会话 | 13,380 | 13,492 | +0.8% | 95.57% / 95.65% | 5.19 / 4.89 s | 23.40 / 21.26 s |
|  | 96 会话 | 13,313 | 13,284 | −0.2% | 94.50% / 94.48% | 24.95 / 24.39 s | 62.57 / 56.33 s |
| Kimi-K3，AgentX，各 1.8 TB，另一对机器上重复 | 48 会话 | 12,387 | 12,440 | +0.4% | 96.63% / 96.68% | 1.61 / 1.63 s | 7.63 / 7.38 s |
|  | 70 会话 | 13,639 | 13,710 | +0.5% | 95.61% / 95.69% | 4.73 / 4.80 s | 22.23 / 20.83 s |
|  | 96 会话 | 13,182 | 13,304 | +0.9% | 94.44% / 94.47% | 23.63 / 24.38 s | 73.11 / 55.89 s |
| Kimi-K3，AgentX，各 1.8 TB，无写缓冲 | 70 会话 | 13,380 | 13,847 | +3.5% | 95.57% / 95.79% | 5.19 / 5.53 s | 23.40 / 19.18 s |
| Kimi-K3，AgentX，各 1.8 TB，无写缓冲，另一对机器 | 70 会话 | 13,730 | 14,078 | +2.5% | 95.64% / 95.83% | 4.73 / 4.27 s | 21.36 / 16.08 s |
|  | 96 会话 | 13,296 | 12,403 | −6.7% | 94.43% / 94.00% | 24.60 / 23.38 s | 67.20 / 94.56 s |
| Kimi-K3，kvlab，各 1.8 TB，无写缓冲 | 70 会话 | 8,162 | 8,110 | −0.6% | 91.60% / 91.89% | 92.6 / 88.8 s | 149.1 / 156.9 s |
| DeepSeek-V4-Pro，kvlab，每节点各约 2 TB | 32 会话 | 15,459 | 15,474 | +0.1% | 0.1% 以内 | – | 24.03 / 23.43 s |
| **池从未填满：测试的是加载而非容量** |  |  |  |  |  |  |  |
| DeepSeek-V4-Pro，kvlab，4 TB DRAM / 2.8 TB NVMe | 32 会话 | 17,067 | 17,235 | +1.0% | 0.1% 以内 | – | 14.80 / 14.17 s |
|  | 64 会话 | 20,262 | 20,502 | +1.2% | 0.1% 以内 | – | 54.96 / 52.71 s |
| **未含检查点改动，70 会话已被上方 kvlab 行取代** |  |  |  |  |  |  |  |
| Kimi-K3，kvlab，各 1.8 TB | 8 会话 | 6,791 | 6,570 | −3.2% | 95.57% / 95.49% | 1.59 / 1.74 s | 9.70 / 11.17 s |
|  | 16 会话 | 9,493 | 9,377 | −1.2% | 94.20% / 94.25% | 3.04 / 3.36 s | 17.05 / 17.37 s |
|  | 32 会话 | 10,424 | 9,873 | −5.3% | 93.58% / 93.64% | 27.07 / 28.50 s | 49.57 / 56.39 s |
|  | 70 会话 | 7,677 | 6,639 | −13.5% | 91.10% / 90.49% | 96.80 / 116.06 s | 165.03 / 211.27 s |

逐层加载对比 vLLM 的异步加载，带 NVMe 池的 Kimi-K3。GPU 缓存较少的几行通过缩小 GPU 显存，使更多请求从池加载。

| **Kimi-K3，NVMe 池** | **从池加载的请求占比** | **平均 TTFT，异步 / 逐层** | **Prefill tok/s，异步 / 逐层** |
| --- | --- | --- | --- |
| 16 会话 | 2.5% | 7.6 / 7.2 s | 7,791 / 7,764 |
| 32 会话 | 5.3% | 32.7 / 32.5 s | 9,935 / 9,986 |
| 70 会话 | 13% | 128.1 / 130.3 s | 10,699 / 10,583 |
| 16 会话，8.2 GiB GPU 缓存 | 42% | 7.26 / 7.20 s | 7,661 / 7,601 |
| 16 会话，5.7 GiB GPU 缓存 | 65% | 7.54 / 7.30 s | 7,637 / 7,508 |
| 8 会话，4.5 GiB GPU 缓存 | 48% | 3.75 / 3.87 s | 未记录 |

## 参考文献

1. MoRI UMBP：[概览](https://github.com/ROCm/mori/blob/main/docs/umbp-overview.md)、[纯 SSD 模式指南](https://github.com/ROCm/mori/blob/main/src/umbp/doc/pure-ssd-mode.md)和[运行时设置](https://github.com/ROCm/mori/blob/main/src/umbp/doc/runtime-env-vars.md)；pull request [#779](https://github.com/ROCm/mori/pull/779)、[#882](https://github.com/ROCm/mori/pull/882)、[#901](https://github.com/ROCm/mori/pull/901)、[#902](https://github.com/ROCm/mori/pull/902) 和 [#967](https://github.com/ROCm/mori/pull/967)。
2. vLLM：始于 [#61789](https://github.com/vllm-project/vllm/pull/61789) 的 UMBP 连接器系列；ROCm™ 上的 Kimi-K3，[#58743](https://github.com/vllm-project/vllm/pull/58743) 和 [#59966](https://github.com/vllm-project/vllm/pull/59966)；standalone 模式下的 DeepSeek-V4-Pro，[#63002](https://github.com/vllm-project/vllm/pull/63002)；连接器 pull request [charxwu/vllm-upstream#7](https://github.com/charxwu/vllm-upstream/pull/7) 和 [#19](https://github.com/charxwu/vllm-upstream/pull/19)；[Kimi K3 on MI355X](https://vllm.ai/blog/2026-10-16-kimi-k3-mi355x)。
3. AMD，[MoRI UMBP Empowers AMD Instinct MI355X GPU to Demonstrate Token-per-Dollar TCO Leadership on the Public AgentX Leaderboard](https://www.amd.com/en/developer/resources/technical-articles/2026/mori-umbp-empowers-amd-instinct-gpus.html)，2026 年 10 月；以及 2026 年 7 月关于 Kimi 使用 MoRI 和 UMBP 做智能体服务的[技术文章](https://www.amd.com/en/developer/resources/technical-articles/2026/rebuilding-agentic-ai-for-amd-gpu.html)。
4. DeepSeek，[DeepSeek V4.1 Flash Inference Deployment Q&A](https://github.com/deepseek-ai/DeepInfer/blob/553741557a57df44a46fb3ab72b6aafeaf945337/doc/inference_deployment_qa.md)：三天 KV 保留、每 GPU 14.4 TB SSD、逐层加载和有界重放。
5. SGLang：我们的 SGLang 运行所需的 KV 加载重叠补丁，未上游化：TianDi101/sglang 的 [umbp-ci48-cp-prefetch](https://github.com/TianDi101/sglang/tree/umbp-ci48-cp-prefetch) 分支最上面四个提交，位于提交 `031f5ce3`，基于上游提交 `1e86143bf`，构建自 `lmsysorg/sglang-rocm:v0.5.21-rocm724-mi35x-20261007` 镜像。
6. SemiAnalysis，[AgentX v1.0 方法论](https://inferencex.semianalysis.com/agentx)，InferenceX 的一部分。
7. WEKA，[kvlab](https://github.com/weka/kvlab) 与 [Meet kvlab](https://www.weka.io/article/meet-weka-kvlab)：回放基准及其 40 天语料。
8. 负载：[SemiAnalysis aiperf](https://github.com/SemiAnalysisAI/aiperf) `89b21867` 加 ai-dynamo/aiperf#1348 的向后移植；AgentX 轨迹 [semianalysisai/cc-traces-weka-062126](https://huggingface.co/datasets/semianalysisai/cc-traces-weka-062126)（SemiAnalysis 的 Claude Code 轨迹；尽管名字如此，它不是 kvlab 语料）；kvlab 40 天语料 [wekaio/replay-40d-oct14-337a03810637](https://huggingface.co/datasets/wekaio/replay-40d-oct14-337a03810637)，已转换为 3,164 个 aiperf 轨迹文件。
9. DatacenterDisk，[AI Data Center Memory CAPEX Calculator](https://datacenterdisk.com/tools/ai-memory-capex-calculator/)，2026 年 11 月 13 日的挂牌价中位数（DDR5 RDIMM 每 GB 42.15 美元，企业级 SSD 每 TB 666.04 美元）。
10. 其他系统：[vLLM 分层 KV 卸载](https://vllm.ai/blog/2026-09-10-tiered-kv-offloading)、[SGLang HiCache](https://www.lmsys.org/blog/2025-09-10-sglang-hicache)、[Mooncake](https://kvcache.ai/blog/scaling-kv-cache-beyond-memory/)。
