---
title: "SGLang 中的弹性专家并行扩展：用 NIXL 扩容在线 MoE 部署"
title_en: "Elastic Expert Parallelism Scaling in SGLang: Growing a Live MoE Deployment with NIXL"
author: "Yoray Zack — Senior Software Architect at NVIDIA and SGLang contributor"
date: "October 21, 2026"
previewImg: /images/blog/elastic-ep-scaling-nixl/scaling-options.png
source: https://lmsys.org/blog/2026-10-21-elastic-ep-scaling-nixl/
translated: 2026-12-05
type: blog
---

# SGLang 中的弹性专家并行扩展：用 NIXL 扩容在线 MoE 部署

> 原文：[Elastic Expert Parallelism Scaling in SGLang: Growing a Live MoE Deployment with NIXL](https://lmsys.org/blog/2026-10-21-elastic-ep-scaling-nixl/) · LMSYS Blog · Yoray Zack — Senior Software Architect at NVIDIA and SGLang contributor

Yoray Zack —— NVIDIA 高级软件架构师、SGLang 贡献者 2026 年 10 月 21 日

本页目录

- [TL;DR](#tldr)
- [扩容如何建立在恢复机制之上](#how-scale-up-builds-on-recovery)
- [一个逻辑部署，三个协作层](#one-logical-deployment-three-cooperating-layers)
- [在线 EP 组如何增长](#how-a-live-ep-group-grows)
- [度量这次切换](#measuring-the-transition)
- [路线图](#roadmap)
- [扩容后的 EPLB](#eplb-after-scale-up)
- [CUDA 图重捕获](#cuda-graph-recapture)
- [多 rank DP 注意力分片](#multi-rank-dp-attention-shards)
- [缩容与恢复](#scale-down-and-recovery)
- [试用 Elastic EP 扩容](#trying-elastic-ep-scale-up)
- [结语](#conclusion)
- [参考文献](#references)
- [致谢](#acknowledgments)

推理部署在变化的负载下运行，必须在维持吞吐与延迟目标的同时调整自身容量。对于大型专家混合（MoE）模型，标准做法有两种：水平扩展——增加一整套完整副本；以及垂直扩展——以更宽的专家并行拓扑重启部署。

水平扩展能保持当前服务在线，但会增加完整的模型占用。垂直扩展可以用更小的增量达到所需拓扑，但需要重建分布式状态、重新加载模型并预热新部署。

弹性扩容（Elastic scale-up）建立在恢复流程中已实现的各项原则之上。在恢复中，活跃成员关系发生意外变化；而在扩容中，这一变化是计划内的，并在运行时加入新的 GPU rank。在下面的示例中，一个 20 GPU 的部署通过加入 4 个 rank 增长到 24 GPU，且无需替换正在运行的部署。

![水平扩展、基于重启的垂直扩展，以及从 20 到 24 GPU 的在线 Elastic EP 扩展三者对比。](/images/blog/elastic-ep-scaling-nixl/scaling-options.png)

**图 1：** 一个示意性的 20→24 GPU 示例。Elastic EP 扩展向正在运行的部署添加 4 个 rank，而不是再分配一个 20 GPU 的副本，也不是替换整个作业。

## TL;DR

- Elastic EP 扩容让 MoE 模型能够以细粒度增量添加 GPU，既无需部署完整副本，也无需重启正在运行的部署。
- `max_ep_size` 定义了部署可以达到的最大 EP 拓扑。元数据与通信缓冲区容量在启动时预留，而额外的 GPU rank 只在需要时才启动。
- 在所报告的对比中，Elastic EP 扩展达到首个完成请求的速度比重启快 5.3×–8.2×。

## 扩容如何建立在恢复机制之上

在每一次 MoE 前向中，token 激活值会发往拥有被选专家的 rank，输出再回到它们的源 rank。SGLang 的[大规模 EP 工作](https://www.lmsys.org/blog/2025-05-05-large-scale-ep/)解释了为什么这条专家派发路径对高并发与长上下文服务至关重要。在数据并行（DP）注意力下，每个逻辑 DP 工作器保有自己的调度器与 KV 缓存，而专家层在 EP 拓扑上通信。

运行时扩容直接建立在 SGLang 的 [Elastic EP 故障恢复工作](https://www.lmsys.org/blog/2026-03-25-eep-partial-failure-tolerance)之上。两者都使用活跃/非活跃成员关系、Mooncake 进程组（Mooncake PG）准入，以及前向结束时的切换钩子。恢复是把一个 rank 带回到现有槽位及其原有进程组；扩容则是在最大尺寸的 `active_ranks` 向量中激活未使用的尾部槽位，并准许加入的 rank 进入。

有一条约束塑造了整个设计：启动时创建的进程组是静态的。因此，原有 rank 与每个加入组各自保持固定的张量并行（TP）组与 bootstrap 组，而 Mooncake `WORLD` 与逻辑 EP 成员关系在它们之上增长。

![EP4 到 EP6 的成员扩展，包含固定的启动组、Mooncake WORLD 与 NIXL 对端。](/images/blog/elastic-ep-scaling-nixl/ep-membership.png)

**图 2：** EP4→EP6 保持原有 4 rank 启动组完整不变，把 2 个加入 rank 准许进 Mooncake WORLD，并扩大 NIXL 的目标对端集合。

## 一个逻辑部署，三个协作层

1. **SGLang 拥有服务控制平面。** 它等待所请求的加入 rank，把 `pending_ep_size` 与 `effective_ep_size` 分开跟踪，在前向结束时安装目标专家与 DP 状态，并且只在新拓扑提交之后才暴露新的调度器槽位。
2. **Mooncake PG 实现弹性成员关系与同步。** 其可扩展的 `WORLD` 准许加入者进入，并提供同时覆盖既有成员与加入者的屏障（barrier）。SGLang 还使用 Mooncake PG 的集合通信与 P2P 来协调扩容后的 EPLB。
3. **NIXL 提供专家数据平面。** [NIXL EP](https://github.com/ai-dynamo/nixl/tree/main/examples/device/ep) 在每一次 MoE 前向中派发 token 激活值并合并专家输出。SGLang 的集成位于 [NIXL 派发器](https://github.com/sgl-project/sglang/blob/77d23a796e94c37f8657bc261856db725fa35891/python/sglang/srt/layers/moe/token_dispatcher/nixl.py#L67-L117)。

在 SGLang 扩大 EP 组时，NIXL 保持已建立的既有对端连接。在 EP4→EP6 中，原有 rank 保留现有连接并新增 rank 4 和 5；加入者则连接到 EP6 的对端集合。SGLang 预先按 `max_ep_size` 配置 NIXL 元数据与 RDMA 缓冲区，但初始只连接活跃 rank。连接仍以惰性方式完成，因此首次更宽拓扑的派发可能包含一部分建立成本。

请把 `max_ep_size` 设置为部署预期达到的最大拓扑。更高的上限会在活跃 GPU 上预留更多通信缓冲区内存，留给 KV 缓存的内存就相应减少。

## 在线 EP 组如何增长

概括来说，SGLang 先准备好加入者，然后提交更宽的拓扑：

1. **预留上限。** 主实例通过 `max_ep_size` 分配元数据与通信缓冲区容量。非活跃槽位不会启动进程，也不占用 GPU。
2. **启动加入 rank。** 由外部编排器分配 GPU 并启动它们，而现有 EP 组继续提供服务。
3. **准入并提交。** SGLang 等待所请求的完整 rank 区间，扩展 Mooncake `WORLD`，安装目标的活跃 rank、专家、DP 与 NIXL 状态，并同步每个 rank。启用 CUDA 图时，各 rank 会在提交新尺寸之前重新捕获图。只有到这时，`commit_scale()` 才会推进有效尺寸。
4. **路由与再均衡。** 数据并行控制器（Data Parallel Controller）暴露新的逻辑工作器。NIXL 执行首次更宽拓扑的专家派发，随后 EPLB 可以重新分配专家。

一旦加入 rank 进入 Mooncake `WORLD`，目前尚不支持自动回滚；在最终化（finalization）期间发生故障可能需要重启整个部署。

## 度量这次切换

我们在 8×H100 上使用 DeepSeek-V3-Lite FP8 对比了 Elastic EP 扩展与重启。对于 Elastic EP 扩展，加入者在后台初始化，而现有部署继续提供服务。重启计时从终止源部署之前开始。在多次重复的 Elastic 运行中，每次切换都完成并通过了扩容后的 GSM8K 验证。图 3 报告了 Elastic 的平均耗时，并给出具有相同 CUDA 图捕获范围的重启基线。

终点是就绪之后发出的一条短金丝雀请求（canary）。Elastic 的就绪指 `/is_scaling_elastic_ep` 报告 `serving_expanded` 且达到目标尺寸；重启的就绪指 `/health_generate` 返回 HTTP 200。Elastic 的金丝雀请求指向新的逻辑 DP rank，而重启使用轮询（round-robin）路由。

![Elastic EP 扩容与重启后到达首个完成请求的时间对比。](/images/blog/elastic-ep-scaling-nixl/transition-time.png)

**图 3：** 从发起扩容或重启请求，到在目标拓扑上完成首个请求的时间。Elastic 条形为多次重复运行的平均值；重启条形为对比基线。CUDA 图各行捕获到批大小 16 为止的 5 种完整解码形状。

在拓扑切换期间，token 交付会暂停。图 3 度量的是从发起扩容请求到在扩展后的部署上完成首个请求的时间，其中包含任何首次使用的连接建立成本。

## 路线图

| **期次** | **能力** | **截至 2026 年 10 月 4 日的状态** |
| --- | --- | --- |
| 1/N | 运行时即时（eager）EP 扩容 | 已合入 [PR #30164](https://github.com/sgl-project/sglang/pull/30164) |
| 2/N | 扩容后的 EPLB | 已合入 [PR #30553](https://github.com/sgl-project/sglang/pull/30553) |
| 3/N | 完整解码 CUDA 图重捕获 | [已合入 PR #33723](https://github.com/sgl-project/sglang/pull/33723) |
| 4/N | 以 DP 注意力分片为粒度扩容 | [已合入 PR #33728](https://github.com/sgl-project/sglang/pull/33728) |
| 后续 | 缩容与回扩 | [评审中，PR #33111](https://github.com/sgl-project/sglang/pull/33111) |
| 后续 | 完全空闲时推进 | 已规划 |
| 后续 | 扩容后的恢复 | 已规划 |

### 扩容后的 EPLB

扩容提交之后，SGLang 会在扩展后的拓扑上恢复既有的 EPLB 重洗（reshuffle），让新准入的 rank 能够接收专家。

### CUDA 图重捕获

在 EP4 下捕获的图包含依赖拓扑的状态，无法在 EP6 下原样回放。最初的扩容路径只支持即时（eager）执行。随着 PR #33723 合入，SGLang 现在也会在提交之前为扩展后的拓扑重新捕获完整解码 CUDA 图。预填充与分段（piecewise）重捕获尚不支持。

在使用 256 条 GSM8K 样本、50 个请求线程的多次重复运行中，扩容后的平均输出吞吐为：

| **切换** | **即时执行（Eager）** | **完整解码 CUDA 图** |
| --- | --- | --- |
| EP4→EP6 | 371 tok/s | 1,241 tok/s |
| EP7→EP8 | 358 tok/s | 1,120 tok/s |

在这组配置下，完整解码 CUDA 图的平均输出吞吐是即时执行的 3.1×–3.3×。

### 多 rank DP 注意力分片

已合入的布局把一个物理 EP rank 映射到一个逻辑 DP 工作器。后续 [PR #33728](https://github.com/sgl-project/sglang/pull/33728) 让一个 DP 注意力副本可以横跨 `attention TP × attention CP` 个物理 rank，其中 CP 是上下文并行（Context Parallelism）。在 TP2、CP1 下，加入 rank 4–5 会把 DP2/EP4 增长到 DP3/EP6；再加入 rank 6–7 则达到 DP4/EP8。API 仍以物理 EP 单位来表达目标。

![加入一个 TP2/CP1 DP 注意力分片，把 DP2/EP4 扩展为 DP3/EP6。](/images/blog/elastic-ep-scaling-nixl/dp-attention-shards.png)

**图 4：** DP 注意力后续工作把 rank 4–5 作为一个 TP2/CP1 分片准入，使 DP2/EP4 增长到 DP3/EP6。

### 缩容与恢复

后续 [PR #33111](https://github.com/sgl-project/sglang/pull/33111) 探索了缩容与回扩，引入缩容前（pre-shrink）与已退役 rank 的状态。扩容后的恢复同样必须恢复到最后一次已提交的扩展拓扑，而不是启动时的拓扑。

## 试用 Elastic EP 扩容

扩容 API 只负责准入进程；它不分配 GPU。运维方必须：

1. 以 Mooncake、NIXL、初始 EP 尺寸以及更大的 `max_ep_size` 启动主实例。
2. 以 `--elastic-ep-join-mode scale` 和下一个连续 rank 偏移启动加入 rank。
3. 请求绝对目标尺寸，并轮询直到 `effective_ep_size` 达到该值。

下面的示例从 EP4 开始，加入 4 个 rank 达到 EP8。完整的启动与验证流程见[扩容测试](https://github.com/sgl-project/sglang/blob/546965fc72a73b147323fc839ad0aa955ef64aff/test/manual/ep/test_elastic_scale.py)。以下 flag 展示了即时执行下的扩容设置：

```
primary and joiners:
  --elastic-ep-backend mooncake
  --moe-a2a-backend nixl
  --elastic-ep-initial-size 4
  --max-ep-size 8
  --enable-dp-attention --enable-dp-lm-head
  --deepep-mode low_latency
  --load-balance-method round_robin
  --cuda-graph-backend-decode disabled
  --cuda-graph-backend-prefill disabled

joiners:
  --elastic-ep-join-mode scale
  --elastic-ep-join-rank-offset 4
```

然后发起请求并轮询：

```
curl -X POST http://<PRIMARY_HOST>:21000/scale_elastic_ep \
  -H 'Content-Type: application/json' \
  -d '{"new_ep_size": 8}'

curl http://<PRIMARY_HOST>:21000/is_scaling_elastic_ep
```

POST 只表示已受理，不代表已完成。一次完成的 EP8 切换会报告 `effective_ep_size: 8`、`pending_ep_size: null`、`scale_phase: serving_expanded`，且无错误。

## 结语

Elastic EP 扩展让 SGLang 可以在不替换正在运行的部署的情况下，把 GPU rank 增加到 `max_ep_size` 为止。它为大型 MoE 模型提供了更细粒度的扩缩单元：只添加下一个拓扑所需的 rank，而现有 rank 在准备期间继续提供服务。

剩余工作遵循同一套协议：准备依赖拓扑的状态，同步每个成员，并且只在新拓扑提交之后才将其暴露。更宽的 DP 注意力布局、缩容、空闲时推进以及扩容后的恢复，都建立在已经合入的扩容与图重捕获工作之上。

## 参考文献

- [运行时 EP 扩容，SGLang PR #30164](https://github.com/sgl-project/sglang/pull/30164)
- [扩容后的 EPLB，SGLang PR #30553](https://github.com/sgl-project/sglang/pull/30553)
- [完整解码图重捕获，SGLang PR #33723](https://github.com/sgl-project/sglang/pull/33723)
- [DP 注意力分片扩容，SGLang PR #33728](https://github.com/sgl-project/sglang/pull/33728)
- [缩容与回扩，SGLang PR #33111](https://github.com/sgl-project/sglang/pull/33111)
- [Elastic EP 部分故障容忍](https://www.lmsys.org/blog/2026-03-25-eep-partial-failure-tolerance)
- [NIXL EP 扩容缓冲区修复，NIXL PR #1451](https://github.com/ai-dynamo/nixl/pull/1451)

## 致谢

Cheng Wan 与 Shangming Cai 帮助合入了上游集成，Xun Sun 构建了本工作所扩展的恢复机制。同时感谢 SGLang、NIXL 与 Mooncake 团队对本次集成的评审与支持。
