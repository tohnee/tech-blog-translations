---
title: "vLLM TorchTPU 发布"
title_en: "Introducing vLLM TorchTPU"
date: 2026-10-20
source: https://vllm.ai/blog/2026-10-20-vllm-torchtpu
crawled: 2026-12-22
translated: 2026-12-22
---

# vLLM TorchTPU 发布

> 原文：[Introducing vLLM TorchTPU](https://vllm.ai/blog/2026-10-20-vllm-torchtpu) · vLLM 博客

作者：Inferact 与 Google 团队

[#hardware](https://vllm.ai/blog/tags/hardware)

![](https://vllm.ai/blog-assets/figures/2026-10-20-vllm-torchtpu/vllm-torchtpu.png)

今天我们发布 [vLLM TorchTPU](https://github.com/vllm-project/vllm-torchtpu)（`vllm-torchtpu`），一个在 Google Cloud TPU 上运行 vLLM 的新后端。它构建在 Google 的 [TorchTPU](https://developers.googleblog.com/torchtpu-running-pytorch-natively-on-tpus-at-google-scale/) 栈之上，运行的是 vLLM 中已有的模型定义，因此今天在 vLLM 中可用的多数模型无需改动模型代码就能在 TPU 上服务。

这项工作来自我们上个月宣布的 [Inferact 与 Google 的工程合作](https://inferact.ai/news/google-tpu-partnership)。项目的目标是：

1. 复用 vLLM 现有的模型代码，让新模型上 TPU 变得容易。
2. 在开源中推进 TPU 推理性能，为注意力、混合专家（MoE）和量化矩阵乘提供 Pallas 内核。
3. 保持 vLLM 体验不变：与其他硬件上相同的 CLI、OpenAI 兼容服务器、调度器和 KV 缓存管理器。

### 工作原理

`vllm-torchtpu` 是一个树外（out-of-tree）vLLM 平台插件。安装后，vLLM 会通过 `vllm.platform_plugins` 入口点自动发现它。

模型经由 vLLM 标准的 model runner 运行，并用 `torch.compile(backend="tpu")` 编译，再 lowered 到 XLA。每个 TPU 设备各有一个 worker 进程，与 vLLM 在 GPU 上的运行方式相同，设备间通信走 `torch.distributed`。这意味着调度器、worker、KV 缓存管理器和 API 服务器都是未经修改的上游 vLLM。TPU 特有的工作在它们之下，主要是一组以自定义算子注册、在编译后的 graph 内部被调用的 JAX/Pallas 内核。

#### 快速上手

1. 安装

   ```
   pip install vllm-torchtpu
   ```

   这要求 Cloud TPU VM 上使用 Python 3.12，并随插件一起安装匹配版本的 vLLM、`torch`、`torch_tpu` 和 `libtpu`。[安装指南](https://github.com/vllm-project/vllm-torchtpu/blob/main/docs/getting_started/installation.md)还覆盖 `uv`、源码构建和 [Docker](https://github.com/vllm-project/vllm-torchtpu/blob/main/docs/getting_started/docker.md)。
2. 服务一个模型

   ```
   vllm serve Qwen/Qwen3-Coder-30B-A3B-Instruct-FP8 \
     --tensor-parallel-size 8 \
     --enable-expert-parallel \
     --kv-cache-dtype fp8 \
     --max-model-len 16384 \
     --async-scheduling
   ```

   首次启动会为配置的形状编译 TPU graph，可能需要几分钟。设置 `VLLM_XLA_CACHE_PATH` 可以在重启之间复用编译产物（见[编译与预热缓存](https://github.com/vllm-project/vllm-torchtpu/blob/main/docs/user_guide/compilation_cache.md)）。

投机解码、前缀缓存、多 LoRA、结构化输出和多模态输入都用平常的 vLLM 参数开启。更多示例（包括离线批量推理、多模态模型和多 LoRA）见[快速入门](https://github.com/vllm-project/vllm-torchtpu/blob/main/docs/getting_started/quickstart.md)。

### 内核

`vllm-torchtpu` 为那些能从 TPU 手工调优中获益的复杂算子使用定制的 Pallas 内核。一些例子：

- 面向 MHA/GQA 模型的 Ragged Paged Attention v3
- 面向 DeepSeek、Kimi 和 GLM 的稠密与稀疏多头潜在注意力（MLA）
- 面向混合线性注意力模型的 Gated DeltaNet 与 Kimi Delta Attention
- 带专家并行的融合混合专家（MoE）
- FP8、INT8、MXFP4 与 NVFP4 量化矩阵乘

### 规模扩展

我们把重点放在当今对服务系统压力最大的负载上，尤其是多轮智能体与多模态流量——上下文不断增长，工具输出可能很长。

#### 并行

vLLM 的全部六个并行维度都受支持，单主机与多主机 TPU slice 均可，并且可以组合：

| 维度 | 参数 |
| --- | --- |
| 张量并行（TP） | `--tensor-parallel-size` |
| 数据并行（DP） | `--data-parallel-size` |
| 流水线并行（PP） | `--pipeline-parallel-size` |
| 专家并行（EP） | `--enable-expert-parallel` |
| 预填充上下文并行（PCP） | `--prefill-context-parallel-size` |
| 解码上下文并行（DCP） | `--decode-context-parallel-size` |

对大型 MoE 模型，数据并行注意力加专家并行通常能带来最佳吞吐量（例如在单台 v7x 主机上用 `DP=8, TP=1` 加 EP）。这让注意力留在每个设备本地，而把专家摊到整个 slice 上。对长上下文，PCP 和 DCP 把预填充与 KV 缓存切分到多个设备。[并行指南](https://github.com/vllm-project/vllm-torchtpu/blob/main/docs/user_guide/parallelism.md)有更多细节和示例配置。

#### KV 缓存卸载与分离式服务

`vllm-torchtpu` 使用 [TPU Sync](https://github.com/google/tpu-sync)，一个开源 C++ 库，能在 Python 运行时之外直接读取 TPU 设备缓冲区。通过 vLLM 的 KV connector 接口，它带给我们：

- 零拷贝的 KV 缓存卸载到主机 DRAM，让长多轮会话的前缀缓存不受 HBM 限制。
- 跨 TPU 主机的分离式预填充/解码服务，KV 传输开销很低。预填充与解码可以使用不同布局，例如预填充用 `PCP=4, TP=2`、解码用 `DP=8, TP=1`，KV 缓存在传输期间重新分片。

搭建方法见[分离式服务指南](https://github.com/vllm-project/vllm-torchtpu/blob/main/docs/user_guide/disaggregated_serving.md)。

#### 投机解码与前缀缓存

投机解码支持 MTP、EAGLE-3、DFlash、DSpark、n-gram 与后缀解码（[指南](https://github.com/vllm-project/vllm-torchtpu/blob/main/docs/user_guide/speculative_decoding.md)）。自动前缀缓存也适用于 Qwen3.5 和 Kimi K3 这类混合模型，线性注意力状态随 KV 缓存一起缓存。

### 模型、功能与未来计划

`vllm-torchtpu` 可以服务 vLLM 支持的多数模型，并为 Qwen、DeepSeek、Kimi、GLM、Llama、GPT-OSS 和 Gemma 家族做了 TPU 特有的内核、量化与并行工作。TPU v7x（Ironwood）是推荐硬件，并在 CI 中对每个 pull request 进行测试；v6e、v5e 和 v5p 为实验性支持。

[受支持的模型与功能](https://github.com/vllm-project/vllm-torchtpu/blob/main/docs/user_guide/supported_models.md)页面有已验证 checkpoint 与功能的完整清单及各自开启方法。[每夜支持矩阵](https://github.com/vllm-project/vllm-torchtpu/tree/main/support_matrices/nightly)跟踪 CI 中的 TPU v7x 正确性与基准结果。

#### 接下来是什么？

我们希望各大家族（Qwen、DeepSeek、GLM、Kimi、Gemma、GPT-OSS）的新开放模型在发布当天就能在 TPU 上运行。根据[公开路线图](https://github.com/vllm-project/vllm-torchtpu/blob/main/docs/roadmap.md)，即将到来的部分工作包括：

- 一条自动化 CI 流水线，在新开放权重模型发布后 24 小时内完成接入、基准测试并发布支持矩阵。
- 前缀、缓存与会话感知路由，以及 llm-d 的 TPU 内存分层路由。
- [Tokamax](https://github.com/openxla/tokamax) 内核的 PyTorch 接口，与 TorchTPU 生态中的其他项目共享。
- 通过 `vllm-omni` 服务扩散模型。

[欢迎贡献！](https://github.com/vllm-project/vllm-torchtpu/blob/main/CONTRIBUTING.md)

### 面向贡献者的 TPU 算力

我们还在开放一个社区贡献 TPU 算力池。如果你在 `vllm-torchtpu` 之上构建，可以申请免费 TPU 时间，Inferact 的核心 vLLM 维护者会协助设计与 PR 评审。

[在此申请贡献者 TPU 访问权限。](https://docs.google.com/forms/d/1Jm0uUXvcwYJRrvRojfS2RzMLjaqlt2a7lNyALFZs-nQ/viewform)

### 动手试试

- [快速入门](https://github.com/vllm-project/vllm-torchtpu/blob/main/docs/getting_started/quickstart.md)
- [Cloud TPU 设置](https://github.com/vllm-project/vllm-torchtpu/blob/main/docs/getting_started/tpu_setup.md)
- [TPU v7x（Ironwood）服务配方](https://github.com/vllm-project/vllm-torchtpu/blob/main/docs/deployment/v7x_recipes.md)
- [Ironwood 上的 vLLM TorchTPU 配方](https://github.com/AI-Hypercomputer/tpu-recipes/tree/main/inference/ironwood/vLLM/vLLM-TorchTPU)
- [Kubernetes 部署](https://github.com/vllm-project/vllm-torchtpu/blob/main/docs/deployment/kubernetes.md)
- [贡献指南](https://github.com/vllm-project/vllm-torchtpu/blob/main/CONTRIBUTING.md)

如果你有问题或想参与，请在 [vLLM Developer Slack](https://slack.vllm.ai) 的 `#sig-tpu` 频道找到我们。
