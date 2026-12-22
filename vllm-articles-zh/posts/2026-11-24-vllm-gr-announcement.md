---
title: "vLLM-GR 发布：面向生成式推荐的高效推理"
title_en: "Announcing vLLM-GR: Efficient Inference for Generative Recommendation"
date: 2026-11-24
source: https://vllm.ai/blog/2026-11-24-vllm-gr-announcement
crawled: 2026-12-22
translated: 2026-12-22
---

# vLLM-GR 发布：面向生成式推荐的高效推理

> 原文：[Announcing vLLM-GR: Efficient Inference for Generative Recommendation](https://vllm.ai/blog/2026-11-24-vllm-gr-announcement) · vLLM 博客

作者：vLLM-GR 团队

[#performance](https://vllm.ai/blog/tags/performance)[#generative-recommendation](https://vllm.ai/blog/tags/generative-recommendation)

![vLLM-GR logo](https://vllm.ai/blog-assets/figures/2026-11-24-vllm-gr-announcement/vLLM-GR.jpg)

vLLM-GR logo

## 关于

今天我们发布 [**vLLM-GR**](https://github.com/vllm-project/vllm-gr)：一个构建在 vLLM 之上、面向生成式推荐模型的开源推理与服务框架。

设想一个视频信息流。给定观众的观看历史，OneRec 这类模型可以生成一个语义 ID（SID），代表观众接下来可能观看的视频。要组装信息流，应用需要一组候选。vLLM-GR 在 vLLM 的模型执行和分页键值（KV）缓存之上扩展了束搜索（beam search），在单个请求中探索多个候选 ID。

![交互历史与任务专属输入流经输入表示、推荐模型和候选预测。模型示例包括 OneRec-1.7B、HSTU 和 OneTrans。输出包括候选 ID 和排序分数。](https://vllm.ai/blog-assets/figures/2026-11-24-vllm-gr-announcement/framework-overview.png)

交互历史与任务专属输入流经输入表示、推荐模型和候选预测。模型示例包括 OneRec-1.7B、HSTU 和 OneTrans。输出包括候选 ID 和排序分数。

总览图展示了推荐模型如何生成物品 ID 或为给定候选打分。下面的 OneRec-1.7B 示例走生成路径：从观众历史到 128 个候选 SID。

## 为什么选择 vLLM-GR？

推荐服务必须在单个请求的延迟预算内，把很长的交互历史转化为一组候选。生成每个物品 ID 可能只需要几个 token，但引擎必须探索大量路径，并返回应用可以服务的内容。

1. **在 vLLM 技术栈上运行推荐模型。**团队从离线评估转向在线服务时，可以复用 vLLM 的模型执行、调度和分页 KV 缓存，运行在 NVIDIA GPU 和昇腾 NPU 上。
2. **降低宽候选搜索的成本。**候选路径共享已缓存的用户历史。引擎在单个请求内连续执行束搜索步，并在加速器上完成候选选择，减少重复工作和每步与主机的协调。
3. **让推荐与物品目录保持一致。**目录约束引导搜索走向能映射到真实物品的 ID。对模型和目录更新的支持，让团队在模型和库存变化时刷新服务的推荐内容。

## 架构内部

vLLM-GR 把推荐搜索构建进 vLLM 引擎。vLLM 提供调度器、模型执行和分页 KV 缓存。vLLM-GR 增加了一个贯穿整个搜索的 beam 会话（beam session），跟踪候选路径如何分叉。

![蓝色标出复用的 vLLM 组件，如 HTTP 入口和模型前向。黄色标出对 EngineCore 调度和 worker 执行的扩展。粉色标出 vLLM-GR 新增的部分，包括离线与 gRPC 入口、beam 会话、BeamAttn、后缀 KV，以及目录约束和全词表两种束选择。](https://vllm.ai/blog-assets/figures/2026-11-24-vllm-gr-announcement/gr-inference-architecture.png)

蓝色标出复用的 vLLM 组件，如 HTTP 入口和模型前向。黄色标出对 EngineCore 调度和 worker 执行的扩展。粉色标出 vLLM-GR 新增的部分，包括离线与 gRPC 入口、beam 会话、BeamAttn、后缀 KV，以及目录约束和全词表两种束选择。

EngineCore 从准入到完成持有每个 beam 会话。调度器把 prefill 和 decode 阶段派发给 worker。在每个阶段，模型运行器为下一个 token 打分，束选择记录每条存活路径的分数与父节点。下一次 decode 用这些父索引读取正确的 KV 状态。

### 关键特性

- **简单。**通过离线 Python 接口、OpenAI 兼容 HTTP 或 gRPC 提交完整的束搜索。引擎运行解码循环，并在一次响应中返回候选序列与分数。
- **灵活。**可以在全词表上搜索，也可以把生成限制在物品目录中的语义 ID 内。逐阶段束宽和逐父节点候选上限，让服务能探索比最终返回更多的部分 ID。
- **性能。**各 beam 共享提示词 KV，避免为每个候选拷贝观众历史。加速器执行一个阶段的同时，主机准备下一个阶段，缩短解码步之间的等待。

![一个请求先探索两条、再三条、再两条目录合法路径。虚线分支表示被拒绝的前缀。响应包含两个完成的 SID 及其示例分数。](https://vllm.ai/blog-assets/figures/2026-11-24-vllm-gr-announcement/catalog-beam-search.png)

一个请求先探索两条、再三条、再两条目录合法路径。虚线分支表示被拒绝的前缀。响应包含两个完成的 SID 及其示例分数。

*一个请求以 2 → 3 → 2 的束宽返回两个候选。目录过滤掉了 `A1 · B1`，因为没有物品以该前缀开头。全词表搜索会跳过此过滤。SID 与分数仅为示意。*

![BeamSearch PDD 负载优化。调度器准入一个请求，准备提示词，并把 prefill 派发给设备端 Beam Decoder。随后在每个设备阶段期间准备下一次 decode。束选择保留两个前缀，再三个，最终返回两个完整 SID。](https://vllm.ai/blog-assets/figures/2026-11-24-vllm-gr-announcement/00-async-pipeline-time-aligned.png)

BeamSearch PDD 负载优化。调度器准入一个请求，准备提示词，并把 prefill 派发给设备端 Beam Decoder。随后在每个设备阶段期间准备下一次 decode。束选择保留两个前缀，再三个，最终返回两个完整 SID。

*在 prefill–decode–decode（PDD）流水线中，调度器准入一个 `BeamSearch()` 请求，并把其 prefill 阶段派发给 worker。Prefill 为第一个 SID 组成部分打分，同时主机准备 decode 1。decode 1 期间，主机准备 decode 2。第二次 decode 继承所选父节点的后缀 KV 并完成两个 SID。绿色标出每个阶段选中的组件。*

## 性能评估

基准测量 P99 延迟，以展示束宽和 batch 大小如何影响生成式推荐的尾延迟。两张总览图把输入长度固定为 1,024 token，在四款 NVIDIA GPU 和两款昇腾 NPU 上比较束宽 256 与 128 在 batch 大小 1、4、8 下的表现。这些图汇总自多次彼此独立的基准运行，其计时定义、样本数和后端设置各不相同。

在 RTX PRO 6000 上，vLLM-GR、SGLang Beam 和 NVIDIA SID-GR 以 BF16 运行 OneRec-1.7B，从相同的合成输入生成三个 token，并关闭目录约束。每个点为三次预热后 48 个计时 batch 的整批 P99。计时包括把候选 ID 和分数返回主机，不包括 HTTP。束宽记为 *W*、候选池大小记为 *K* 时，vLLM-GR 和 NVIDIA SID-GR 取 *K* 等于 *W*；SGLang Beam 使用其原生 *2W* 候选池。

在昇腾 A2 和 A5 上，vLLM-GR 和 xLLM 使用了目录约束表。基准摘要中未记录 SGLang 的约束设置。记录在案的 L20 样本数为每种配置 100 到 1,000 个计时 batch。现有摘要未说明这些对比的确切后端版本，也未说明 RTX PRO 6000 之外的预热次数。

![六款加速器上、束宽 256、1,024 输入 token、batch 大小 1、4 和 8 的 P99 延迟。昇腾 NPU 平台（A2 和 A5）上，vLLM-GR 和 xLLM 使用了目录约束表。](https://vllm.ai/blog-assets/figures/2026-11-24-vllm-gr-announcement/p99/overview.svg)

六款加速器上、束宽 256、1,024 输入 token、batch 大小 1、4 和 8 的 P99 延迟。昇腾 NPU 平台（A2 和 A5）上，vLLM-GR 和 xLLM 使用了目录约束表。

![六款加速器上、束宽 128、1,024 输入 token、batch 大小 1、4 和 8 的 P99 延迟。昇腾 NPU 平台（A2 和 A5）上，vLLM-GR 和 xLLM 使用了目录约束表。](https://vllm.ai/blog-assets/figures/2026-11-24-vllm-gr-announcement/p99/overview-bw128.svg)

六款加速器上、束宽 128、1,024 输入 token、batch 大小 1、4 和 8 的 P99 延迟。昇腾 NPU 平台（A2 和 A5）上，vLLM-GR 和 xLLM 使用了目录约束表。

束宽 256 下，在全部六款加速器上，vLLM-GR 在 batch 大小 4 和 8 都是所示后端中 P99 最低的。H20 上束宽 256、batch 大小 8 时，vLLM-GR 的 P99 为 369.4 ms，SGLang 为 1,280.1 ms，NVIDIA SID-GR 为 428.1 ms。

RTX PRO 6000 上束宽 256、batch 大小 1 时，NVIDIA SID-GR 报告 28.25 ms，vLLM-GR 为 29.21 ms。A2 上同束宽、batch 大小 8 时，vLLM-GR 与 xLLM 分别报告 312.69 ms 和 324.60 ms（两者均启用目录约束）。束宽 128 时，延迟最低的后端因加速器和 batch 大小而异。

展开下面的硬件小节，查看延迟在更宽的束宽和输入长度范围内的变化。测试范围因加速器和 batch 大小而异。

H20 · B=1、B=4 与 B=8

束宽 256、batch 大小 4 时，vLLM-GR 与 NVIDIA SID-GR 的 P99 均约 191 ms。batch 大小 8 时，两者 P99 分别为 369.4 ms 和 428.1 ms。

![H20 batch-1 在各束宽和输入长度下的 P99 延迟（毫秒）。](https://vllm.ai/blog-assets/figures/2026-11-24-vllm-gr-announcement/p99/h20-b1.png)

H20 batch-1 在各束宽和输入长度下的 P99 延迟（毫秒）。

![H20 在 batch 大小 4（上）和 8（下）的 P99 延迟。图给出 1,024 与 8,192 输入 token 下延迟对束宽的关系，以及束宽 64 和 1,024 下延迟对输入长度的关系。](https://vllm.ai/blog-assets/figures/2026-11-24-vllm-gr-announcement/p99/h20.png)

H20 在 batch 大小 4（上）和 8（下）的 P99 延迟。图给出 1,024 与 8,192 输入 token 下延迟对束宽的关系，以及束宽 64 和 1,024 下延迟对输入长度的关系。

RTX PRO 6000 · B=1、B=4 与 B=8

两个总览束宽下，NVIDIA SID-GR 在 batch 大小 1 时 P99 最低；vLLM-GR 在 batch 大小 4 和 8 时 P99 最低。

![RTX PRO 6000 在 batch 大小 1、4 和 8（自上而下）的 P99 延迟（毫秒）。每个面板在各束宽和输入长度上比较 vLLM-GR、SGLang Beam 和 NVIDIA SID-GR。](https://vllm.ai/blog-assets/figures/2026-11-24-vllm-gr-announcement/p99/rtx-pro-6000.png)

RTX PRO 6000 在 batch 大小 1、4 和 8（自上而下）的 P99 延迟（毫秒）。每个面板在各束宽和输入长度上比较 vLLM-GR、SGLang Beam 和 NVIDIA SID-GR。

A100 · B=1、B=4 与 B=8

batch 大小 8 时，束宽 128 下 NVIDIA SID-GR 为 199.0 ms、vLLM-GR 为 209.7 ms；束宽 256 下 vLLM-GR 为 274.5 ms、NVIDIA SID-GR 为 451.5 ms。

![A100 batch-1 在各束宽和输入长度下的 P99 延迟（毫秒）。](https://vllm.ai/blog-assets/figures/2026-11-24-vllm-gr-announcement/p99/a100-b1.png)

A100 batch-1 在各束宽和输入长度下的 P99 延迟（毫秒）。

![A100 在 batch 大小 4（上）和 8（下）的 P99 延迟。图给出 1,024 与 8,192 输入 token 下延迟对束宽的关系，以及束宽 64 和 1,024 下延迟对输入长度的关系。](https://vllm.ai/blog-assets/figures/2026-11-24-vllm-gr-announcement/p99/a100.png)

A100 在 batch 大小 4（上）和 8（下）的 P99 延迟。图给出 1,024 与 8,192 输入 token 下延迟对束宽的关系，以及束宽 64 和 1,024 下延迟对输入长度的关系。

L20 · B=1、B=4 与 B=8

batch 大小 8、束宽 256 时，vLLM-GR 的 P99 为 474.3 ms，其次是 NVIDIA SID-GR 的 790.7 ms。

![L20 batch-1 在各束宽和输入长度下的 P99 延迟（毫秒）。](https://vllm.ai/blog-assets/figures/2026-11-24-vllm-gr-announcement/p99/l20-b1.png)

L20 batch-1 在各束宽和输入长度下的 P99 延迟（毫秒）。

![L20 在 batch 4（上）和 batch 8（下）的 P99 延迟。束宽扫描对两个 batch 都用 1,024 输入 token，batch 4 另加 8,192，batch 8 另加 4,096。batch 8 在束宽 64 和 1,024 下的输入长度扫描覆盖 256 到 4,096 token。](https://vllm.ai/blog-assets/figures/2026-11-24-vllm-gr-announcement/p99/l20.png)

L20 在 batch 4（上）和 batch 8（下）的 P99 延迟。束宽扫描对两个 batch 都用 1,024 输入 token，batch 4 另加 8,192，batch 8 另加 4,096。batch 8 在束宽 64 和 1,024 下的输入长度扫描覆盖 256 到 4,096 token。

A2 · B=1、B=4 与 B=8

部分曲线在最终配置之前终止，因为那些运行超出了设备内存。8,192 输入 token、batch 大小 8 时，vLLM-GR 完成了直到束宽 1,024 的扫描。

![A2 batch-1 在各束宽和输入长度下 vLLM-GR、SGLang 和 xLLM 的 P99 延迟。vLLM-GR 和 xLLM 使用了目录约束表。](https://vllm.ai/blog-assets/figures/2026-11-24-vllm-gr-announcement/p99/a2-b1.png)

A2 batch-1 在各束宽和输入长度下 vLLM-GR、SGLang 和 xLLM 的 P99 延迟。vLLM-GR 和 xLLM 使用了目录约束表。

![A2 在 batch 大小 4（上）和 8（下）、相同束宽与输入长度扫描下的 P99 延迟。vLLM-GR 和 xLLM 使用了目录约束表。](https://vllm.ai/blog-assets/figures/2026-11-24-vllm-gr-announcement/p99/a2.png)

A2 在 batch 大小 4（上）和 8（下）、相同束宽与输入长度扫描下的 P99 延迟。vLLM-GR 和 xLLM 使用了目录约束表。

A5 · B=1、B=4 与 B=8

batch 大小 8 时，vLLM-GR 在束宽 128 下 P99 为 101.67 ms，束宽 256 下为 126.96 ms。在两个总览束宽下，它在全部三个 batch 大小上都是所示后端中 P99 最低的。

![A5 batch-1 在各束宽和输入长度下的 P99 延迟（毫秒）。vLLM-GR 和 xLLM 使用了目录约束表。](https://vllm.ai/blog-assets/figures/2026-11-24-vllm-gr-announcement/p99/a5-b1.png)

A5 batch-1 在各束宽和输入长度下的 P99 延迟（毫秒）。vLLM-GR 和 xLLM 使用了目录约束表。

![A5 在 batch 大小 4（上）和 8（下）的 P99 延迟。图给出 1,024 与 8,192 输入 token 下延迟对束宽的关系，以及束宽 64 和 1,024 下延迟对输入长度的关系。vLLM-GR 和 xLLM 使用了目录约束表。](https://vllm.ai/blog-assets/figures/2026-11-24-vllm-gr-announcement/p99/a5.png)

A5 在 batch 大小 4（上）和 8（下）的 P99 延迟。图给出 1,024 与 8,192 输入 token 下延迟对束宽的关系，以及束宽 64 和 1,024 下延迟对输入长度的关系。vLLM-GR 和 xLLM 使用了目录约束表。

## 未来路线图

我们正朝着一个既能服务候选生成、也能服务排序的框架努力，覆盖从长用户历史到宽束搜索。

- **更广的模型支持。**把候选打分扩展到 HSTU、MTGR 和 RankMixer，为 OneTrans 增加原生服务，并探索对总参数量更大的推荐模型（包括混合专家 MoE 模型）的服务优化。
- **更灵活的束搜索。**探索价值感知的候选选择和面向语义 ID 的额外输出头。支持跨设备类型的更深层 SID 层级，以及可变长生成——单条 beam 可在 EOS 处停止、释放其槽位和 KV，并准入新请求。
- **在线批处理与调度。**探索一个在线调度器，决定何时组批、纳入哪些排队请求，让用户历史长度不同的请求可以同跑，同时在过载时保持队列有界。把形状相近的 batch 分组，以便复用同一张捕获的计算图做重放，减少填充。
- **长历史与 KV 复用。**为 10,000 token 以上的历史优化 prefill，并探索使用线性或稀疏注意力的束搜索。随着用户历史增长，跨请求为未变的前缀复用 KV 块，避免对这些 token 重复 prefill。
- **分布式推理与 KV 缓存。**探索分布式 KV 缓存，让服务实例能复用同节点或跨节点其他设备上的 KV 块。并在两种设置下评估模型分片与 KV 传输成本。
- **与上游 vLLM 更紧密的集成。**基于 vLLM 的引擎与平台接口，把上游在调度和 KV 缓存管理上的改进带给推荐负载。定期把 vLLM-GR 升级到更新的 vLLM 稳定版，并在所有支持的设备上验证引擎正确性、推荐质量和服务性能。

## 开始使用

vLLM-GR 0.30.0 基于 vLLM 0.30.0 构建，支持 NVIDIA GPU 和昇腾 NPU。

### 安装

按照你的加速器的安装指南操作：[NVIDIA CUDA](https://github.com/vllm-project/vllm-gr/blob/main/docs/getting_started/installation/gpu.md) 或 [昇腾 NPU](https://github.com/vllm-project/vllm-gr/blob/main/docs/getting_started/installation/npu.md)。

### 服务生成式推荐模型

运行 OneRec-1.7B [离线推理](https://github.com/vllm-project/vllm-gr/blob/main/examples/offline_inference/beam_search/README.md)，或参考 [HTTP 服务示例](https://github.com/vllm-project/vllm-gr/blob/main/examples/online_serving/beam_search/README.md) 和 [CUDA 的 gRPC 服务示例](https://github.com/vllm-project/vllm-gr/blob/main/examples/online_serving/grpc/README.md)。

## 加入社区

如果你想把另一个推荐模型带到 vLLM-GR，请告诉我们它如何表示交互历史、预测什么。如果你在报告服务瓶颈，请附上模型、历史长度、束宽和硬件，以便他人复现。[GitHub 仓库](https://github.com/vllm-project/vllm-gr) · [提 issue](https://github.com/vllm-project/vllm-gr/issues) · [贡献指南](https://github.com/vllm-project/vllm-gr/blob/main/CONTRIBUTING.md)

## 致谢

感谢 InferMatrix 团队的 Hongsheng Liu 和 Han Zhang 首先提出让 vLLM 支持生成式推荐的高性能推理。感谢 Inferact 的 Roger Wang 和 Zhipeng Wang 的深入讨论，帮助塑造了 vLLM-GR 的路线图与架构。

同时感谢以下团队和社区成员为 vLLM-GR 做出贡献，并分享来自大规模生产部署的经验与反馈。

- [Inferact](https://inferact.ai/)：[Zhipeng Wang](https://github.com/princepride)、[Roger Wang](https://github.com/ywang96)
- [InferMatrix 团队](https://infermatrix.si/)：[Han Zhang](https://github.com/zhanghanleo10)、[Shucheng Zhang](https://github.com/candanzg)、[Xiaodong Tian](https://github.com/parallel-star8)、[Yunpeng Zhi](https://github.com/ZhiYunpenghuawei)、[Yi Ding](https://github.com/DINGEde)、[Jierui Yu](https://github.com/JerryTcl)、[Hongsheng Liu](https://github.com/hsliuustc0106)
- openPangu：[Xinming Han](https://github.com/Lechmere-1)、[Zhiwei Yi](https://github.com/zhiweiyi11)、[Mengyuan Ma](https://github.com/mengyuanuom)、[Yongxiang Feng](https://github.com/fxy18)
- TikTok-Global 电商：[Bin Wang](https://github.com/wangbin-cs)、[Junhua Long](https://github.com/LJHG)
- ByteDance-商业与广告：[Haoran Ma](https://github.com/MaTwickenham)、[Wenqiang Zhou](https://github.com/SENGEL-code)、[Junwen Guo](https://github.com/CrazyKing5023)
- Lingquai：[Chunxu Jin](https://github.com/Trenx-J)、[Wuping Liu](https://github.com/wupingL)
