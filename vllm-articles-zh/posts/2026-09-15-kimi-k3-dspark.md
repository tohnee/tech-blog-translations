---
title: "我们如何用 GB300 NVL72 训练出最快的 Kimi-K3 DSpark"
title_en: "How we trained the fastest DSpark for Kimi-K3 using GB300 NVL72"
date: 2026-09-15
source: https://vllm.ai/blog/2026-09-15-kimi-k3-dspark
crawled: 2026-12-22
translated: 2026-12-22
---

# 我们如何用 GB300 NVL72 训练出最快的 Kimi-K3 DSpark

> 原文：[How we trained the fastest DSpark for Kimi-K3 using GB300 NVL72](https://vllm.ai/blog/2026-09-15-kimi-k3-dspark) · vLLM 博客

作者：Helen Zhao、Fynn Schmitt-Ulms、Yuchen Fama、Antonio J. Dominguez 和 Kevin Li

[#speculators](https://vllm.ai/blog/tags/speculators)[#speculative-decoding](https://vllm.ai/blog/tags/speculative-decoding)[#performance](https://vllm.ai/blog/tags/performance)[#distributed](https://vllm.ai/blog/tags/distributed)

6 月，DeepSeek 发布了 [DSpark](https://arxiv.org/abs/2607.05147)，这是对 DFlash 块级投机解码算法的扩展。新算法承诺更强的 token 间连贯性，从而带来更好的接受长度。但开源社区真正的问题总是一样的：你能不能在没有一名博士生看守 checkpoint 的情况下把它训练出来、打包并部署？

得益于 vLLM 项目的 [**Speculators** 训练库](https://github.com/vllm-project/speculators)，答案是一个响亮的「能」！用 Speculators 可以轻松地以标准的、Hugging Face 兼容的格式训练、打包和部署 DSpark 草稿模型，vLLM 可直接加载。该实现已经在 [**Qwen3.6-35B-A3B**](https://huggingface.co/RedHatAI/Qwen3.6-35B-A3B-speculator.dspark)、[**Gemma-4-31B-it**](https://huggingface.co/RedHatAI/gemma-4-31B-it-speculator.dspark)、[**GLM-5.2**](https://huggingface.co/RedHatAI/GLM-5.2-speculator.dspark) 等模型上得到验证。这篇博客探讨我们如何把训练库扩展到 Kimi K3——一个 2.8T 参数的前沿模型。我们新的 DSpark speculator 把数学推理下的单流交互性从约 110 提升到约 435 tok/s/用户，并在并发负载下以相当的交互性提供最高 **约 3.5× 的输出吞吐量**。

![Kimi K3 在有无 DSpark speculator 时的输出吞吐量与交互性对比](https://vllm.ai/blog-assets/figures/2026-09-15-kimi-k3-dspark/throughput-vs-interactivity.png)

Kimi K3 在有无 DSpark speculator 时的输出吞吐量与交互性对比

*图 1. Kimi K3 DSpark speculator 在数学推理负载下同时提升了单流交互性和总输出吞吐量。*

## 什么是 DSpark？

大语言模型每次前向只生成一个 token。投机解码让一个轻量级起草模型（drafter）提出若干 token，再由完整的目标模型一起验证，从而加速这一过程。

[EAGLE-3](https://arxiv.org/abs/2503.01840) 是一个很强的基线，但它仍是自回归式起草：提出七个 token 需要七次串行起草步骤。[DFlash](https://arxiv.org/abs/2602.06036) 则用一次非因果的骨干前向预测一整个块，报告的加速比 EAGLE-3 高达 2.5×。

代价是并行位置之间无法互相条件化。对于提示词「Thank you!」，模型可能在第一个位置同时偏好「Of」和「No」，在下一个位置同时偏好「course」和「problem」，从而产生「Of problem」这样的错配。由于验证会在第一个被拒绝的 token 处停止，一个错误还会使其后的后缀全部无效——[DSpark 论文](https://arxiv.org/abs/2607.05147)把这个问题称为*后缀衰减（suffix decay）*。

DSpark 保留了 DFlash 的并行骨干，同时加入两个轻量组件：

- **Markov logit 偏置头**串行采样 token，并用上一次选中的 token 调整每个位置的 logits。它的低秩转移矩阵恢复了重要的局部依赖，而不需要再一次 transformer 前向。
- **置信头（confidence head）**估计每个 token 被接受的概率。一个硬件感知的调度器利用这些估计，在负载轻时验证更长的前缀，在系统繁忙时裁剪不太可能被接受的后缀。

因此，DSpark 通过继承单次骨干前向保留了并行起草的主要优势，同时恢复了自回归生成的部分连贯性。在 Qwen3 目标模型上，它报告的接受序列比 DFlash 长 16–18%，比 EAGLE-3 长 27–31%。在 DeepSeek-V4 生产服务中，它在相同吞吐量下把每用户生成速度相对之前的 MTP-1 基线提升了 60–85%。

![DSpark 架构：结合并行起草、串行修正、置信度评分与硬件感知验证](https://vllm.ai/blog-assets/figures/2026-09-15-kimi-k3-dspark/dspark-architecture.png)

DSpark 架构：结合并行起草、串行修正、置信度评分与硬件感知验证

*图 2. DSpark 在目标模型验证之前，结合了并行块、串行修正和硬件感知的前缀调度。*

## 推理期间的性能

DSpark 的半自回归设计只有在额外串行工作的成本远低于又一次草稿模型前向时，才能改善推理。已发布的 [Kimi K3 DSpark speculator](https://huggingface.co/RedHatAI/Kimi-K3-speculator.dspark) 使用一个五层、五十亿参数的草稿模型，每个解码步提出八个 token。

在九个评测领域上，它实现了每轮验证 4.11 token 的宏平均接受长度。结构化任务上表现最强：数学推理 6.42 token、HumanEval 4.96、翻译 4.65。加速在请求数较少时尤为显著。

这个模型对长上下文提示词尤其有效。在 LongBench-v2 这样有挑战性的领域数据集上，我们的 Kimi K3 DSpark 在 378K token 的提示词上达到每个解码迭代最多 5.31 个输出 token。即使放眼更大的负载，前 10% 的请求也达到了每次迭代至少 3.76 token，说明在真正的长上下文长度下深度投机运行依然可行。

随着同时到达的请求增多，它也能有效扩展。并发从 1 提高到 16，总输出吞吐量从 177 提升到 683 token/s。

关键的是，负载下的响应启动仍然很快。尽管并发请求多了 16 倍，首 token 中位时间只增加了 100 毫秒，从 379 毫秒到 479 毫秒。

部署很简单。按照 vLLM 官方 [recipe](https://recipes.vllm.ai/moonshotai/Kimi-K3)，根据你的硬件和使用场景操作：

```
docker run --gpus all \
  --privileged --ipc=host -p 8000:8000 \
  -v ~/.cache/huggingface:/root/.cache/huggingface \
  -e GLOO_SOCKET_IFNAME=$IFACE_NAME \
  -e NCCL_SOCKET_IFNAME=$IFACE_NAME \
  -e VLLM_ALLREDUCE_USE_FLASHINFER=1 \
  -e VLLM_ENGINE_READY_TIMEOUT_S=3600 \
  -e VLLM_USE_V2_MODEL_RUNNER=1 \
  -e VLLM_USE_RUST_FRONTEND=1 \
  vllm/vllm-openai:latest moonshotai/Kimi-K3 \
  --trust-remote-code \
  --gpu-memory-utilization 0.95 \
  --tensor-parallel-size 16 \
  --nnodes 2 \
  --node-rank 0 \
  --master-addr $HEAD_IP \
  --load-format fastsafetensors \
  --no-enable-flashinfer-autotune \
  --max-model-len 1048576 \
  --kv-cache-dtype fp8 \
  --attention-config '{"use_prefill_query_quantization":true,"mla_prefill_backend":"TOKENSPEED_MLA"}' \
  --enable-prefix-caching \
  --attention-backend TOKENSPEED_MLA \
  --prefix-match-unit 128 \
  --reasoning-parser kimi_k3 \
  --language-model-only \
  --speculative-config '{"model":"RedHatAI/Kimi-K3-speculator.dspark", "num_speculative_tokens":8, "method":"dspark", "draft_sample_method":"probabilistic", "rejection_sample_method":"block"}'
```

## 硬件配置

这个模型是在 Verda 慷慨提供的一台 GB300 机架上训练的。Verda 是一家欧洲 AI 云，从数据中心到托管服务全栈自持，并 100% 使用可再生能源。Verda 是欧洲最早部署 GB300 NVL72 机架的服务商之一，其自研 AI Lab 也在同样的机架上开展推理研究。

GB300 机架保持 NVIDIA 参考设计并裸机运行，不使用虚拟化，操作系统为 Ubuntu 24.04.4 LTS，运行 NVIDIA 的 64K 页内核 6.14。

Verda 把优化重点放在最要紧的系统级配置选择上，让研究人员可以使用前沿级环境。系统使用 NVIDIA 的 610.57.04 开放内核 GPU 驱动（R610）。CUDA 13.4.0 Developer Preview 与 CUDA 13.1 和 12.9 并列安装，NCCL 2.31.2 则全系统可用。

选择 CUDA 13.4.0 是因为它的 Blackwell 新编程特性，也因为它是[第一个包含 Rubin 支持](https://github.com/pytorch/pytorch/pull/190654)（`sm_107`）的工具链。这有助于确保今天在 GB300 上编写和剖析的代码，可以为下一代硬件构建而不会遇到意外的兼容性问题。基于硬件计数器的 GPU 剖析同样无需 root 即可使用，让每位研究人员都能对训练和推理负载做剖析。

我们一直与 Verda 合作，帮助开源训练和推理基础设施扩展到最新的 GPU 架构，当前重点是横跨 GB300 到 VR200 的机架级系统。很高兴看到这项合作的成果逐步成形。

## 大规模提取隐藏状态

投机解码草稿模型虽然小却如此强大，部分原因是它们常常以目标模型的隐藏状态作为输入来指导预测。这大大改善了它们的可用上下文，使起草模型能够让预测与目标模型紧密对齐。

问题在于，训练这些起草模型需要一个由隐藏状态输入和目标模型 log 概率输出组成的数据集。幸好，vLLM 有一套隐藏状态提取系统，可以按需为数据集样本拿到目标模型的内部隐藏状态。该系统使用一个虚拟草稿模型，复用 vLLM 的草稿模型管线来接收目标隐藏状态，并把它们插入一个虚拟 attention 层的 KV 缓存。从这里，一个实现了 `KVConnector` 接口的类可以把隐藏状态取出 vLLM。目前 vLLM 自带的 `ExampleHiddenStatesConnector` 就是做这件事的，它把隐藏状态异步写到磁盘。

这套系统在单节点的 vLLM+训练配置下工作良好。例如，节点的一半 GPU 用于训练，另一半在 vLLM 中服务目标模型并按需提取隐藏状态。几个月来，该系统在 Speculators 和 vLLM 中都得到了良好支持。然而，对于像 Kimi K3 这样 2.8T 参数的模型，即使模型权重做了 4-bit 量化，最先进的加速器也会开始触及 VRAM 上限。我们需要一套能扩展到单节点之外、支持分离式训练与隐藏状态提取的系统。

![Speculators 训练进程与 vLLM 推理进程之间的 Mooncake 隐藏状态传输](https://vllm.ai/blog-assets/figures/2026-09-15-kimi-k3-dspark/mooncake-hidden-state-transfer.png)

Speculators 训练进程与 vLLM 推理进程之间的 Mooncake 隐藏状态传输

*图 3. Mooncake connector 把控制路径与隐藏状态数据路径分开，使用 RDMA 或 TCP 在 vLLM 与 Speculators 数据加载器之间传输。*

基于这些需求，我们构建了 `MooncakeHiddenStatesConnector`，它以 Mooncake 传输引擎为后端，在进程间和节点间流式传输隐藏状态。新系统使用一个 Mooncake master 代理进程来管理与 vLLM 以及注册为客户端的训练实例之间的通信。建立之后，训练进程可以向 vLLM 前端发送请求，并收到一个 Mooncake store key 作为响应。该 key 随后交给 Mooncake master，由它撮合一次从 vLLM 引擎到 Speculators 数据加载器的传输。这一切都由 Mooncake 服务器自动管理，并视配置而定，使用高速 RDMA 传输或普通 TCP 在同节点或跨节点进程之间发送数据。

## 训练 Kimi K3 DSpark

![十二节点的 Kimi K3 DSpark 训练拓扑：分离式 vLLM 推理与 Mooncake 传输](https://vllm.ai/blog-assets/figures/2026-09-15-kimi-k3-dspark/training-topology.png)

十二节点的 Kimi K3 DSpark 训练拓扑：分离式 vLLM 推理与 Mooncake 传输

*图 4. 每组四个节点中，一个四 GPU 节点专用于训练，两个四 GPU 节点用于 vLLM 推理，Mooncake 负责传输隐藏状态。*

有了新的 `MooncakeHiddenStatesConnector`，我们就有了一套能扩展到大模型多节点训练的系统。即使 Kimi K3 量化到 4-bit，模型仍需要至少两个 GB300 节点（各四 GPU）来服务。我们尝试了不同的训练与 vLLM 配置，发现三个节点一组——两个推理、一个训练——吞吐量最好。带 Mooncake connector 的 Speculators 的另一个优势，是可以非常容易地独立扩缩任一组件以获得最佳性能。

## 结论

[Speculators](https://github.com/vllm-project/speculators) 是一个用于构建、训练、评测和分享投机解码模型的开源库，这些模型可直接与 vLLM 等推理引擎集成。无论你是在训练新的草稿模型、探索 DFlash、DSpark 或 DFlash2 等算法，还是想改进生产推理性能，我们都欢迎你的想法和贡献。加入 [vLLM 社区 Slack](https://slack.vllm.ai/)，在 `#speculators` 和 `#feat-spec-decode` 找到我们，提问、分享结果、讨论新算法并与社区协作。欢迎对代码、文档、示例、模型支持和评测工具的各种贡献。
