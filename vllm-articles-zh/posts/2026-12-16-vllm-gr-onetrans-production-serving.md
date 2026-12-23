---
title: "vLLM-GR 在生产环境：TikTok 的 OneTrans 服务"
title_en: "vLLM-GR in Production: Serving OneTrans at TikTok"
date: 2026-12-16
source: https://vllm.ai/blog/2026-12-16-vllm-gr-onetrans-production-serving
crawled: 2026-12-22
translated: 2026-12-23
---

# vLLM-GR 在生产环境：TikTok 的 OneTrans 服务

> 原文：[vLLM-GR in Production: Serving OneTrans at TikTok](https://vllm.ai/blog/2026-12-16-vllm-gr-onetrans-production-serving) · vLLM 博客

作者：TikTok 全球电商 + vLLM-GR 团队

[#generative-recommendation](https://vllm.ai/blog/tags/generative-recommendation)[#production-serving](https://vllm.ai/blog/tags/production-serving)[#performance](https://vllm.ai/blog/tags/performance)

在[我们的第一篇 vLLM-GR 文章](https://vllm.ai/blog/2026-11-24-vllm-gr-announcement)中，我们介绍了面向生成式推荐的引擎。本文探讨 TikTok 生产环境中用 vLLM-GR 服务 OneTrans 背后的设计选择，包括低开销请求路径、偏向前缀缓存复用的路由，以及带过载保护的批处理。我们还介绍服务承载流量的同时如何更新模型权重和商品目录。

## 1. OneTrans 检索负载

**OneTrans** 基础模型支撑 TikTok 电商的候选检索。单一模型检索全部三类电商内容（商品、短视频和直播）：给定用户的交互历史和当前请求上下文，它为下游排序返回候选。本文通篇以商品 SID 检索为例。

OneTrans 把每次交互编码为上下文 token 加上商品的三 token 语义 ID（SID）。一个 decoder-only Transformer 学习预测该序列中的下一个 token。由应用侧提供的可选 CoT token 将检索引导向相关性或探索发现等目标。

![OneTrans 的上下文与 SID token、可选 CoT 输入、带分组查询注意力和稀疏 MoE 的解码器层，以及三个 SID 输出头。](https://vllm.ai/blog-assets/figures/vllm-gr-production-serving/onetrans.svg)

OneTrans 的上下文与 SID token、可选 CoT 输入、带分组查询注意力和稀疏 MoE 的解码器层，以及三个 SID 输出头。

一个典型请求包含**数千个输入 token**。OneTrans 对历史做一次预填充，然后只在三个 SID 位置上跑一次宽束搜索，返回**约 1,000 个带评分且目录有效的候选**。

## 2. 生产服务架构

![在线 SID 检索：多 GPU 服务副本、共享缓存、近线回退，以及负责模型与目录更新的 sidecar。](https://vllm.ai/blog-assets/figures/vllm-gr-production-serving/online_serving.svg)

在线 SID 检索：多 GPU 服务副本、共享缓存、近线回退，以及负责模型与目录更新的 sidecar。

代理基于用户 ID 的一致性哈希选择服务副本。这让重复请求有机会在同一主机上复用缓存结果和前缀。当首选副本的在途请求数相对同级偏高时，代理可以在其溢出预算内选择另一个副本。如果 Batcher 返回过载响应或 RPC 失败，代理可以回退到近线作业预计算的候选。

每个副本运行一个 Batcher。每块 GPU 运行一个 vLLM-GR worker。Batcher 命中时直接返回缓存结果，把未命中的请求组成批次，交给一个空闲 worker 服务。同一用户的请求可能到达副本内的不同 GPU，我们的生产部署让 worker 通过共享主机内存复用前缀 KV 块。

## 3. 在线服务的关键设计

### 3.1 低开销服务路径

LLM 服务栈通常把 API 前端与 EngineCore 分开以最大化吞吐。前端可以在 GPU 运行当前批次时准备下一批，但每个批次都要为进程间往返付出开销。搜索与推荐服务需要在紧凑的尾延迟预算内实现高吞吐。一条检索请求可能携带数千个 token ID，却只在几个解码步内生成候选，因此解析输入并交给引擎可能占掉预算的相当一部分。

**打包输入输出的 gRPC。**vLLM-GR 从服务路径的三个环节削减开销。

- **打包输入。**前端通过零拷贝 NumPy 视图读取打包的 token ID，避免为每个 token 创建一个 Python 对象和随后的列表转张量拷贝。
- **打包输出。**宽束搜索下，为每个候选构造并序列化一个 Python 对象尤其昂贵。四个请求、每个 1,000 个候选的批次需要 4,000 个这样的对象。vLLM-GR 以连续二进制数组返回 token ID 和评分，避免逐候选的对象构造和反 token 化。
- **协议开销。**gRPC 接口用 Protobuf 以二进制字段承载这些数组，避免输入的 JSON 解析和输出的 JSON 序列化。

在单块 H20 上，我们用一个随机初始化的 Qwen3-MoE 模型做基准：批大小 4、每请求 4K 输入 token、每请求 1,000 个候选。平均客户端往返延迟从 **HTTP/JSON 的 152 ms 降至 gRPC 的 114 ms**。我们从发送编码后的请求测到接收完整响应为止。两条路径都使用独立的 EngineCore 进程。

**进程内执行。**前端在同一进程内直接调用 EngineCore，消除请求提交与结果获取的进程间往返。我们估计这额外节省**平均 2 ms 延迟**。

![HTTP/JSON 构建 Python 列表、跨进程发送批次、把 token 拷贝进 CPU 张量，并为每个候选序列化一个 JSON 对象。优化后的 gRPC 路径使用 NumPy 视图、进程内 EngineCore 调用，以及打包的 token ID 和评分数组。两条路径都把输入传到 GPU 做预填充和束搜索。](https://vllm.ai/blog-assets/figures/vllm-gr-production-serving/serving-path.svg)

HTTP/JSON 构建 Python 列表、跨进程发送批次、把 token 拷贝进 CPU 张量，并为每个候选序列化一个 JSON 对象。优化后的 gRPC 路径使用 NumPy 视图、进程内 EngineCore 调用，以及打包的 token ID 和评分数组。两条路径都把输入传到 GPU 做预填充和束搜索。

### 3.2 高效批处理与过载保护

#### 高效批处理

请求协议把批处理元数据与编码后的样本负载分离。Batcher 只反序列化元数据，并在组成批次时转移负载缓冲的所有权，避免一次额外拷贝。其自身处理时间在 P99 低于 1 ms（不含排队时间）。

副本内的全部 GPU worker 共享一个队列。批次达到目标大小或最老请求达到冲刷阈值即就绪。Batcher 把每个就绪批次派发给下一个空闲的 GPU worker。每个 worker 一次处理一个批次。

#### 过载保护

- **LIFO 调度。**对延迟敏感的在线服务，可持续吞吐由 P99 目标和允许超时的请求比例决定。负载高时，Batcher 优先取最新的请求，因为它们剩余的完成时间更多。这有助于维持成功吞吐并控制尾延迟。
- **感知截止时间的逐出。**Batcher 在上游超时预算中为推理保留时间。它移除耗尽排队等待预算的请求，并在派发前再次检查截止时间。

在持续过载下，LIFO 调度和主动逐出帮助维持成功 QPS，并让成功请求的平均与 P99 延迟都保持可控。没有过载保护时，我们测试中的 P99 延迟迅速恶化，服务实质不可用。随着队列增长，引擎继续优先处理最老的请求，排队时间开始主导端到端延迟。

![按发送速率统计的成功 QPS](https://vllm.ai/blog-assets/figures/vllm-gr-production-serving/batcher-throughput.svg)

按发送速率统计的成功 QPS

![按发送速率统计的平均与 P99 延迟](https://vllm.ai/blog-assets/figures/vllm-gr-production-serving/batcher-latency.svg)

按发送速率统计的平均与 P99 延迟

*测试设置：1 个代理、4 个 Batcher、每个 Batcher 1 块 GPU。上游服务在生产中执行严格超时。*

### 3.3 贯穿服务栈的缓存

#### 有界一致性哈希

用户的下一次请求往往只是在同样的交互历史上延长几个 token。把它路由回同一副本，让模型复用已缓存的前缀、只计算新的后缀。我们用用户 ID 上的一致性哈希保留这种局部性。

固定映射也会制造瓶颈。某个副本可能收到更多流量，或处理其请求更慢。它的队列会增长，而其他副本仍有余力。在尾延迟目标下，这个热点副本会限制整个服务能承载的流量。我们的代理用第二层路由决策处理：

1. **选主副本。**把用户 ID 哈希到环上。正常负载下，请求发给其主副本。
2. **检测热点。**追踪每个副本的在途请求。过载阈值随各副本均值浮动，低流量时设下限。主副本超出阈值越多，代理越可能尝试溢出。
3. **有界溢出。**每次尝试需要一个令牌。预算 10% 时，每秒 1,000 个进入请求补充每秒 100 个令牌。一旦拿到令牌，代理沿环扫描有限个条目，把请求发给负载阈值内的第一个可用副本。没有令牌或没有合格副本时，由主副本服务该请求。

![代理把用户映射到热点主副本，并使用溢出令牌在哈希环上选择一个合格副本。](https://vllm.ai/blog-assets/figures/vllm-gr-production-serving/hash.svg)

代理把用户映射到热点主副本，并使用溢出令牌在哈希环上选择一个合格副本。

#### 跨 GPU 共享前缀 KV

**结果与前缀复用。**当用户的行为序列和请求上下文未变时，Batcher 可以直接返回缓存的候选和评分。序列变化时，模型生成新候选，但仍可为未变的前缀复用 KV。

**副本级路由。**把每个用户固定到一块 GPU 可以保留缓存局部性，但在同样的延迟预算下，每块 GPU 组批时可选的请求会变少。我们把用户路由到副本，让副本内的 GPU 从共享队列取请求。回访用户因此可能落在不同 GPU 上。我们的生产部署中，每个副本运行在单台多 PCIe GPU、无 NVLink 互连的主机上。因此我们用共享主机内存让前缀 KV 对所有 GPU worker 可见。

**本地 HBM 与共享主机内存。**每块 GPU 把热前缀块保留在 HBM 中。共享主机缓存保存由同一主机上 worker 写入的完整前缀页。所有 worker 映射同一段共享内存。后台写者预留空间、从 GPU 显存拷贝 KV，并在拷贝完成后提交预留。另一个 worker 随后可以查找前缀，用返回的偏移在自己的映射中定位页。

![GPU worker 映射同一段主机内存。缓存管理器提供页偏移用于读写，worker 在主机内存与 HBM 之间直接传输 KV。](https://vllm.ai/blog-assets/figures/vllm-gr-production-serving/hostram.svg)

GPU worker 映射同一段主机内存。缓存管理器提供页偏移用于读写，worker 在主机内存与 HBM 之间直接传输 KV。

**调度时查找前缀。**与典型 LLM 服务不同——vLLM 可以在后台恢复 KV 并在传输完成后重新调度请求——实时检索没有再走一轮调度的余地。检查完本地 HBM 后，我们的调度器只为一次短暂的主机缓存查找阻塞，以找到匹配的块 ID 及其偏移。worker 随后在同一次预填充中逐层异步恢复 KV。

**逐层异步恢复。**在下面的例子中，页 A 已在 HBM，页 B 和 C 在共享内存。worker 在专用 CUDA 流上一次一层地拷贝 B 和 C 的 KV。第一层的 KV 一就绪，注意力就可以在新后缀上运行，同时后面的层还在传输。对支持的预填充形状，CUDA Graph 重放保持同样的逐层等待。为保护异步读取，管理器在每次查找后即使页被逐出，也会延迟一段宽限期再复用内存。vLLM-GR 验证传输在安全窗口内完成，万一超时，就重算受影响的前缀。

![页 A 命中本地 HBM。页 B 和 C 在注意力运行于新后缀的同时从共享内存逐层恢复。](https://vllm.ai/blog-assets/figures/vllm-gr-production-serving/scheduler-host-kv-restore.svg)

页 A 命中本地 HBM。页 B 和 C 在注意力运行于新后缀的同时从共享内存逐层恢复。

**主机内存命中的代价。**在单块 H20、128-token KV 页下，从共享主机内存恢复同样数量的缓存 token，相对本地 HBM 命中给平均 EngineCore 批延迟增加 **0.27–3.85 ms**。4K-token 历史、批大小 4 时，完整前缀命中把延迟从 103.83 ms 降至主机内存的 37.75 ms 和 HBM 的 33.91 ms。测量包含预填充、束搜索解码（束宽 256、512 和 1,024）以及 top-k 选择。

![单块 H20 上 1K 与 4K 历史、批大小一到四的平均 EngineCore 批延迟。每个面板在匹配的前缀命中率下比较冷基线、本地 HBM 与共享主机内存。](https://vllm.ai/blog-assets/figures/vllm-gr-production-serving/prefix-cache-latency.png)

单块 H20 上 1K 与 4K 历史、批大小一到四的平均 EngineCore 批延迟。每个面板在匹配的前缀命中率下比较冷基线、本地 HBM 与共享主机内存。

#### 服务稳定性

缓存结果和复用前缀 KV 提升吞吐，但对缓存命中率的依赖可能引入或加剧稳定性问题，尤其是在副本意外重启之后。

两道保护让缓存在预热期间检索仍可用：

1. **Batcher 的过载保护。**Batcher 限制队列深度和等待时间，使 GPU worker 在过载下仍能持续服务请求。每个完成的批次都帮助回填缓存。
2. **代理的回退。**当 Batcher 拒绝请求或 RPC 失败时，代理可以返回近线预计算的候选。它对回退查找限速，以在恢复期间保护近线存储。

在一次压力测试中，我们在峰值负载下同时重启所有服务副本。整个恢复过程中，包含近线回退响应在内的总体请求成功率保持高位。随着副本重新上线、缓存回暖，回退占比在几分钟内从接近 100% 降至接近零。

### 3.4 模型与目录的在线更新

商品不断上架下架，约束检索的 trie 必须保持最新。一个 sidecar 在服务承载流量的同时，独立验证并应用目录与模型更新。

- **模型检查点。**worker 逐个重载权重。每个 worker 排空在途请求、重载权重、恢复服务，其余 worker 继续承接流量。
- **目录 trie。**worker 在继续服务请求的同时并行刷新 trie。每个 worker 把新 trie 加载到独立缓冲、原子切换过去，并延迟回收旧缓冲以保护在途 GPU 操作。

可插拔的文件系统、灰度策略和逐 worker 更新流程，让我们能把 sidecar 适配到不同的存储后端和部署形态。

![滚动检查点更新与并行在线 trie 更新。](https://vllm.ai/blog-assets/figures/vllm-gr-production-serving/weight_update_sidecar_flow.svg)

滚动检查点更新与并行在线 trie 更新。

**更新期间的缓存一致性。**滚动更新期间，worker 可能短暂运行不同模型版本。

- **结果缓存。**条目同时按模型检查点和 trie 版本化。任一变化都会在 Batcher 观察到新版本后使缓存结果失效。
- **本地 HBM KV 缓存。**每个 worker 在重载权重前清空本地 KV 缓存。
- **共享主机内存 KV 缓存。**KV 条目按检查点版本命名空间隔离，新旧版本可以安全共存。

## 4. 实际服务效率

**GPU 利用率。**在 H20 上回放生产请求的基准中，GPU 利用率平均 **86.1%**，其中 **SM 活动率 77.6%**、**Tensor Core 活动率 56.2%**。服务保持在延迟预算之内。生产中的利用率通常略低，因为全天实时流量有波动。

**缓存复用。**跨地域和推荐面，Batcher 的结果缓存为 **30–50% 的请求**直接提供服务而不运行模型。对到达引擎的请求，前缀缓存复用 **35–60% 的输入 token**。假设结果缓存命中与未命中请求的输入长度相近，两个缓存合计为估计 **55–80% 的输入 token**免除了预填充。

## 5. 接下来

本文所述的部分设计（主要是共享主机内存缓存和 Batcher）已运行在我们的生产分支，我们正在把它们带入 vLLM-GR 的主分支。与此同时，OneTrans 的部署为在缓存局部性、批处理和尾延迟之间做类似权衡的团队提供了一个参考。欢迎在 [vLLM-GR 2027 年第一季度路线图讨论](https://github.com/vllm-project/vllm-gr/issues/578)中反馈服务负载与优先级。
