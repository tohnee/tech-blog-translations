---
title: "Inferact 与 Red Hat AI 为 Kimi K3.1 Pro 和 Muse Spark Open 带来投机解码"
title_en: "Inferact and Red Hat AI bring speculative decoding to Kimi K3.1 Pro and Muse Spark Open"
date: 2026-12-01
source: https://vllm.ai/blog/2026-12-01-inferact-redhat-speculative-decoding
crawled: 2026-12-22
translated: 2026-12-22
---

# Inferact 与 Red Hat AI 为 Kimi K3.1 Pro 和 Muse Spark Open 带来投机解码

> 原文：[Inferact and Red Hat AI bring speculative decoding to Kimi K3.1 Pro and Muse Spark Open](https://vllm.ai/blog/2026-12-01-inferact-redhat-speculative-decoding) · vLLM 博客

作者：Helen Zhao 和 Zixi Qi

大语言模型逐 token 生成回答，这意味着一次会话就可能消耗数百万个解码步。对于 Kimi K3.1 和 Muse Spark Open 这样的巨型模型，这意味着数百万次穿过全部数万亿参数的前向传播。投机解码（speculative decoding）可以加速这一过程：训练一个非常小的模型提前起草若干 token，大模型再在一次前向传播中并行验证它们，从而节省时间。由于被接受的 token 保证来自同一分布，这一技术是完全无损的。

Inferact 与 Red Hat AI Speculators 团队合作，推出了两个旨在加速这一过程的草稿模型（draft model）：[Kimi K3.1 Pro DSpark](https://huggingface.co/RedHatAI/Kimi-K3.1-Pro-DSpark) 和 [Muse Spark Open DFlash2](https://huggingface.co/RedHatAI/Muse-Spark-Open-816B-A42B-speculator.dflash2)。这次合作通过开源的 [Speculators](https://github.com/vllm-project/speculators) 项目把模型开发、vLLM 服务和评估结合在一起。

这两个发布探索了改进这些提案的不同方式。[DSpark](https://github.com/vllm-project/speculators/blob/main/docs/user_guide/algorithms/dspark.md) 把一个并行起草骨干与捕获提案 token 之间依赖关系的 Markov 头、以及预测这些 token 被接受可能性的置信头相结合。[DFlash2](https://github.com/vllm-project/speculators/blob/main/docs/user_guide/algorithms/dflash2.md) 在其起草骨干上加入了局部动态卷积和候选选择器。两者都建立在 DFlash 系列方法之上。

对于 Kimi K3.1 Pro，DSpark 检查点使用五个稠密解码器层，每次前向传播提出七个 token。它的草稿注意力在每一层使用 2,048 token 的滑动窗口，在目标上下文增长时限制每个草稿层可关注的历史。与我们的预览草稿不同，它不复用目标模型的 MLA 注意力；使这成为可能的 vLLM 工作将在下文介绍。

我们的 Kimi K3.1 Pro DSpark 兼具较强的草稿接受表现与实用的服务性能。使用七个提案 token，该检查点在 GSM8K 上达到 5.566 的接受长度，在 SPEED-Bench 编码任务上达到 4.16。在 InferenceX 的 AgentX 基准中，该检查点配合 vLLM 和 NVIDIA Dynamo，在并发 64 下达到每秒 3,064 个输出 token，生成交互性为每用户每秒 147 个 token，预填充与解码共使用 24 块 NVIDIA B300 GPU。更大的配置在 72 块 B300 GPU 上、并发 660 下达到每秒 19,371 个输出 token。接受长度衡量每个验证步推进的 token 数（包括验证器贡献的 token）；服务数据展示了交互式与高吞吐配置下的性能。关于模型和结果的更多细节，请参阅[模型卡](https://huggingface.co/RedHatAI/Kimi-K3.1-Pro-DSpark)和 [InferenceX 结果](https://inferencex.semianalysis.com/api/v1/benchmarks?model=Kimi-K3.1-Pro&precision=FP4)。

![Kimi K3.1 Pro DSpark AgentX 服务性能](https://vllm.ai/blog-assets/figures/inferact-redhat-speculative-decoding/kimi-agentx-performance.png)

Kimi K3.1 Pro DSpark AgentX 服务性能

对于 Muse Spark Open，DFlash2 检查点使用五个 transformer 层，以五个目标层的隐藏状态为条件。我们将其与 NVFP4 的 Muse Spark Open 验证器一起评估，使用七个提案 token、概率式起草和块拒绝采样。

Muse 的部分结果：MATH-500 上接受长度 4.613，GSM8K 上 4.558。在 SPEED-Bench 的定性、编码和 RAG 任务上，接受长度分别达到 4.273 和 4.272。更多细节请参阅 [Muse 模型卡](https://huggingface.co/RedHatAI/Muse-Spark-Open-816B-A42B-speculator.dflash2)。

该模型在长上下文基准上也表现出色。在 MRCR 8-needle 任务上，输入从 132,142 到 1,044,143 token 不等，合并接受长度为 5.45，接近百万 token 的组达到 5.47。这衡量的是长上下文设置下草稿在生成过程中跟随目标模型的有效程度。

接受只是性能故事的一部分。草稿计算、验证、调度和并发都会影响实际服务速度。因此我们直接测量了吞吐量和交互性，而不是把接受长度当作加速倍数。

对 Muse，性能扫描覆盖十个数据集：五个标准基准和五个 SPEED-Bench 类别。每个数据集包括并发 1、4、8、16 和 32，在同一个非投机基线上比较自适应验证的开启与关闭。在这些单次试验测量中，观察到的最大吞吐提升是 SPEED-Bench RAG 上的 3.53×（自适应验证关闭，四块 B200 GPU）。完整曲线展示了该收益如何随工作负载和并发变化。

![Muse Spark Open DFlash2 在各工作负载与并发下的吞吐与交互性](https://vllm.ai/blog-assets/figures/inferact-redhat-speculative-decoding/muse-serving-performance.png)

Muse Spark Open DFlash2 在各工作负载与并发下的吞吐与交互性

更全面的评估是这次联合工作的核心。编码、写作、检索、多语言对话和长上下文生成对草稿模型提出了不同的要求。把接受率分解与实测服务曲线一起发布，有助于开发者选择适合其应用的设置。

服务这些草稿同样需要在 vLLM 内部做工作。草稿模型有自己的注意力层，vLLM 把它们的 KV 缓存与目标模型的放在一起。vLLM 过去把两者当作一个缓存来规划。默认情况下每层的页大小相同，一个启发式会根据最小的相似层集合来确定每个 KV 缓存组的大小。这把草稿的注意力设计绑定了目标模型的设计，这也是我们的预览版 Kimi K3.1 Pro 草稿使用与目标相同的 MLA 层的原因。

与 vLLM 社区合作，我们重新设计了 KV 缓存管理，使草稿的注意力架构不再依赖目标模型。KV 缓存组现在是一组共享块表的层，每个组有自己的分配策略和块大小（[RFC #42449](https://github.com/vllm-project/vllm/issues/42449)、[#61452](https://github.com/vllm-project/vllm/pull/61452)）。规划是可插拔的：模型或平台可以返回自己的组，vLLM 会检查每个规划（[RFC #62100](https://github.com/vllm-project/vllm/issues/62100)、[#53558](https://github.com/vllm-project/vllm/pull/53558)）。滑动窗口草稿获得一个只为其窗口保留 KV 的独立组（[#64109](https://github.com/vllm-project/vllm/pull/64109)），不再决定目标模型组的大小（[RFC #58638](https://github.com/vllm-project/vllm/issues/58638)、[#68533](https://github.com/vllm-project/vllm/pull/68533)）。每个组的内核页遵循自己的头数，因此草稿的头不必与目标匹配（[#62800](https://github.com/vllm-project/vllm/pull/62800)）。

Kimi K3.1 Pro 检验了这一点。它的目标模型混合了 69 个 KDA 线性注意力层和 24 个 MLA 层，而它的草稿两者都不用：五个带滑动窗口的分组查询注意力（GQA）层。旧的规划器把这一对拆成 20 个 KV 缓存组，草稿的页必须塞进目标模型的 MLA 页之下。现在目标模型保持它没有草稿时的 4 个组，草稿是第五个组，可以使用自己的块大小（[#66030](https://github.com/vllm-project/vllm/pull/66030)）。由于草稿的 KV 缓存现在保持在其 2,048 token 窗口内而不再随上下文增长，同一个预填充/解码部署相比使用 MLA 预览草稿时，预填充可多容纳 15% 的 KV 缓存 token，解码多 19%。同样的草稿设计也服务于 Muse Spark Open，其目标模型混合了滑动窗口层与全注意力层。

![Kimi K3.1 Pro 重设计前后的 KV 缓存组](https://vllm.ai/blog-assets/figures/inferact-redhat-speculative-decoding/kimi-kv-cache-groups.png)

Kimi K3.1 Pro 重设计前后的 KV 缓存组

*图：Kimi K3.1 Pro 的 KV 缓存组：仅目标模型、重设计前的目标加草稿，以及现在的目标加草稿。*

我们还让该设计对预填充/解码分离（P/D 分离）达到了生产可用，此时 KV 缓存会从预填充 worker 迁移到解码 worker。vLLM 的 NIXL 连接器现在可以随目标模型一起传输草稿的 KV 缓存组，包括 MLA 目标下的 GQA 草稿（[#58471](https://github.com/vllm-project/vllm/pull/58471)），以及两侧块大小不同的滑动窗口组（[#63416](https://github.com/vllm-project/vllm/pull/63416)、[#59746](https://github.com/vllm-project/vllm/pull/59746)）。上面的 InferenceX AgentX 结果正是在这一设置上测得的。

模型卡提供了检查点细节、评估设置和 vLLM 服务命令。开发者可以将合适的草稿检查点与其目标模型搭配使用，然后针对自己的流量对这一组合进行基准测试。通过 Speculators，这次合作还把这些发布与一个开发和评估未来草稿模型的共享框架连接起来——这些模型的注意力设计不再必须跟随目标模型。
