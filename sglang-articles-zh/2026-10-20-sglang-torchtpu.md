---
title: "SGLang-TorchTPU：TPU 上的 PyTorch 原生生产级推理服务"
title_en: "SGLang-TorchTPU: PyTorch-Native Production Serving on TPUs"
author: "RadixArk, Google and Meta"
date: "October 20, 2026"
previewImg: /images/blog/sglang-torchtpu/hero.png
source: https://lmsys.org/blog/2026-10-20-sglang-torchtpu/
translated: 2026-12-05
type: blog
---

# SGLang‑TorchTPU：TPU 上的 PyTorch 原生生产级推理服务

> 原文：[SGLang‑TorchTPU: PyTorch‑Native Production Serving on TPUs](https://lmsys.org/blog/2026-10-20-sglang-torchtpu/) · LMSYS Blog · RadixArk, Google and Meta

RadixArk、Google 与 Meta 2026 年 10 月 20 日

本页目录

- [TL;DR](#tldr)
- [引言](#introduction)
- [工作原理](#how-it-works)
- [特性与模型覆盖](#feature-and-model-coverage)
- [可靠性](#reliability)
- [在 Miles 上使用 TPU 训练](#training-with-tpu-on-miles)
- [与 Google 和 Meta 共同构建](#built-with-google-and-meta)
- [快速上手](#get-started)
- [社区](#community)
- [致谢](#acknowledgments)

![SGLang-TorchTPU](/images/blog/sglang-torchtpu/banner.png)

## TL;DR

- [SGLang-TorchTPU](https://github.com/sgl-project/sglang-torchtpu) 于今日开源，由 RadixArk 的 SGLang 团队与 Google、Meta 合作构建。
- 首发支持的模型包括 Muse Spark Open、GLM-5.3 Flash、GLM-5.3、Kimi K3、DeepSeek V4、Ling 3.1 Flash、Qwen3.8、Gemma 4 与 MiniMax H3。
- 该插件把完整的 SGLang 特性集带到 TPU，已可为智能体负载做好准备。
- 它已在 Meta 的大规模生产环境中得到验证。
- 基于 TPU 的 RL 训练可通过 Miles 中的 SGLang-TorchTPU 与 TorchTitan 实现。
- 贡献者可以申请 RadixArk [社区 TPU 算力池](https://docs.google.com/forms/d/e/1FAIpQLSenGavH0yrQWfcaMnVbcTg9cPyPHxMZG2LUegYJUYfai828hA/viewform)提供的免费 TPU 算力。

## 引言

今天我们正式发布 SGLang-TorchTPU：一个原生 PyTorch 后端，把 SGLang 的完整推理服务栈带到 Google Cloud TPU。SGLang 的推理引擎与模型实现都构建在 PyTorch 之上，有了 TorchTPU，同一份代码库即可同时服务 GPU 与 TPU，让你可以为每项负载及其部署经济性选择最合适的硬件。

TPU 专用组件被隔离在插件中。因此，SGLang 新增的任何模型与特性都有望通过单一实现直接在 TPU 上可用。

## 工作原理

![SGLang 核心（调度器、RadixAttention、API 服务器）之下是 sglang-tpu 插件（Pallas 不规则分页注意力、分页 KV 缓存池、Pallas 分组矩阵乘 MoE、按桶只编译一次的图运行器），再往下是 TorchTPU（每个 TPU 核一个 PyTorch 进程，经 torch.compile 降至 XLA），最底层是 Cloud TPU v7x。](/images/blog/sglang-torchtpu/stack.png)

**图 1：** sglang-tpu 插件如何嵌入 SGLang。

SGLang-TorchTPU 是一个树外（out-of-tree）插件。安装 sglang-tpu 包会通过 `sglang.srt.platforms` 入口点向 SGLang 注册一个 TPU 平台，并以 `SGLANG_PLATFORM=tpu_oot` 选中它。调度器、RadixAttention 与 API 服务器都是 SGLang 自己的。插件补全的正是 SGLang 本来就向每个硬件平台索要的部分：注意力后端、KV 缓存池、MoE 内核与图运行器。

每个 TPU 核通过 TorchTPU 运行自己的 PyTorch 进程，正如 CUDA 上每块 GPU 一样。模型在 torch.compile 下运行并降至 XLA。这里没有图捕获：取而代之的是，运行器把每次前向填充到一组固定的 token 数桶（prefill）与批大小桶（decode）。每个桶只编译一次，后续的步按形状分派到已缓存的程序。

注意力与 MoE 运行在 Pallas 内核上，这些内核注册为 torch.library 自定义算子，Dynamo 在编译图中把它们当作不透明调用：分页 KV 缓存上的不规则分页注意力（ragged paged attention），以及 MoE 在排序后的专家组上执行的分组矩阵乘。

当 KV 必须离开设备时——无论是把 KV 缓存卸载到主机内存，还是跨主机做 PD 分离——它都可以通过 [TPU Sync](https://github.com/google/tpu-sync)（Google 的开源 TPU DMA 库）传输。卸载通过直接 PJRT DMA 在 HBM 与固定（pinned）主机池之间整页搬移 KV 页。对于分离部署，传输采用消费方拉取（consumer-pull）：随着每个分块预填充步骤提交其页面，预填充侧会宣告这些页面，解码侧在下一块仍在计算的同时拉取该块，因此预填充完成时只剩下最后一块需要传输。解码侧自己前缀缓存中已有的页面永远不会被发送。当预填充与解码使用不同的张量并行大小时，TPU Sync 会在传输途中完成重分片（reshard）：每个预填充 rank 把自己的 KV 头切片按跨步（strided）方式推入解码 rank 的页面布局。

![使用 TPU Sync 的 KV 缓存传输：解码侧在下一块计算的同时拉取每个预填充块，因此只有最后一块需要等待；TP 16 到 TP 8 的重分片以跨步方式搬移 KV 头；卸载则通过 DMA 在 TPU HBM 与主机池之间搬移 KV 页。](/images/blog/sglang-torchtpu/kv-transfer.png)

**图 2：** 使用 TPU Sync 的 KV 缓存传输。

## 特性与模型覆盖

以下是发布时 TPU 上可用的主要 SGLang 推理服务特性：

| 领域 | 支持的特性 |
| --- | --- |
| 核心推理服务 | 兼容 OpenAI 的 API；连续批处理；分块预填充；结构化输出与函数调用（实验性） |
| 智能体与多轮 | RadixAttention 前缀缓存，包括混合滑窗与线性注意力模型；KV 缓存卸载到主机内存；每晚在智能体工具调用负载上测试 |
| 交互式、低延迟 | 使用 EAGLE-3、DFlash、DFlash2、DSPark 与 MTP 草稿器的投机解码 |
| 高吞吐批处理 | 数据并行注意力搭配专家并行 |
| 长上下文 | FP8 KV 缓存；面向预填充与解码的上下文并行 |
| 分离式服务 | 预填充与解码位于不同主机，并支持在不同张量并行大小之间进行 KV 重分片 |
| 多模态 | 支持图像输入的视觉语言模型：Qwen3-VL、Qwen3.5-VL、Kimi MoonViT 与 Gemma 4 视觉 |
| 超大模型 | 跨主机的张量并行与专家并行、数据并行注意力；FP8、MXFP4 与 INT4 checkpoint；流水线并行与 NVFP4 MoE（实验性） |

我们一直在努力让最流行的开放模型在发布时就能在 TPU 上运行。其中一些最新模型仍处于实验性阶段，我们正在对其进行充分测试并纳入 CI。

| 模型 | 类型 |
| --- | --- |
| Muse Spark Open | LLM |
| GLM-5.3 Flash、GLM-5.3 | LLM |
| Kimi K3 | LLM |
| DeepSeek V4 | LLM |
| Ling 3.1 Flash、Ling 3.0 系列 | LLM |
| Qwen3.8 | LLM |
| Gemma 4 | LLM |
| MiniMax H3 | 扩散 |
| Wan2.2 | 扩散 |

同时支持：gpt-oss、Qwen3-Coder-480B、Qwen3.5、DeepSeek-V3.1 与 R1、Kimi-K2.6、MiMo-V2.5-Pro 以及 Qwen3-VL。

我们将持续添加新模型并优化已支持的模型，DeepSeek V4.1 Flash 与 Reflection Beam 将紧随其后。从 2027 年第一季度起，我们的目标是新开放模型发布首日的 TPU 支持（Day 0 支持）。

完整列表（含支持层级与各模型说明）见 [SUPPORT.md](https://github.com/sgl-project/sglang-torchtpu/blob/main/SUPPORT.md)。

## 可靠性

每个标记为已支持的模型与特性都有在真实 TPU 硬件上运行的 CI 测试，支持矩阵正是由这些测试注册信息生成的。仍在验证中的内容会一直保持「实验性」，直到其测试通过。

![SGLang-TorchTPU 支持层级：实验性层级在拥有夜间测试后进入「已支持」，「已支持」在通过精度与性能测试后进入「已优化」，全部在 TPU v7x 上对每个 PR 和每晚运行。](/images/blog/sglang-torchtpu/ci-tiers.png)

**图 3：** 模型与特性如何在支持层级中流转。

每个 PR 都会在单主机 TPU v7x 切片上运行一套 TPU 测试套件；加上 nightly 套件，CI 覆盖单主机与多主机 TPU v7x 上的 15 个模型，目前已注册 193 项 TPU 测试。它们检查：

- 内核正确性
- 模型在 GSM8K、GPQA、AIME、MMLU-Pro、MMMU 等标准评测上的精度
- 推理服务特性：投机解码、前缀缓存、KV 缓存卸载、DP 注意力、多主机执行，以及带 KV 重分片的 PD 分离
- 特性组合，例如投机解码搭配 PD 分离，以及前缀缓存搭配 KV 缓存卸载
- 多主机部署上的智能体工具调用负载

每晚的运行会对每个受支持的模型重复这些检查，使支持矩阵保持最新。

## 在 Miles 上使用 TPU 训练

推理服务只是闭环的一半。要用强化学习（RL）训练模型，同样的「GPU 还是 TPU」的选择也必须对训练器成立，因此我们使用同一套 PyTorch 栈在 TPU 上运行了端到端的 RL 训练。

训练器是 TorchTitan——PyTorch 的原生训练库——它运行在 TorchTPU 上，不含任何 TPU 专用模型代码。与服务侧一样，每个 TPU 设备运行自己的 PyTorch 进程。RadixArk 的 RL 框架 [Miles](https://github.com/radixark/miles) 把两侧连接起来：SGLang-TorchTPU 生成推演，TorchTitan 在其上训练，每一步（或每几步）之后，Miles 把新权重从训练器同步到推理引擎。

![在单台 TPU v7x 主机上用 Miles 进行 RL 训练：SGLang-TorchTPU 在 2 个芯片上生成推演，TorchTitan 在 2 个芯片上训练，新权重通过共享内存、磁盘或 ICI（规划中）回传到引擎。](/images/blog/sglang-torchtpu/miles-rl.png)

**图 4：** 在单台 TPU v7x 主机上用 Miles 进行 RL 训练。

Miles 可以通过三种方式把新权重从训练器传到引擎：

- 共享内存，当训练器与引擎在同一台主机上时。我们目前的运行采用这种方式。
- 磁盘，写出一个完整 checkpoint 由引擎重新加载。它可以跨主机工作，但速度最慢。
- ICI（规划中），通过 TPU 互连在设备之间直接搬移权重。我们的测试测得其速度约为共享内存的 50 倍。

我们在单台 4 芯片的 TPU v7x 主机上用 GRPO 在 DAPO-Math-17k 上训练了 Qwen3-4B：一半芯片用于训练器，一半用于推演。作为参照，我们在 6 块 H200 GPU 上运行了相同的配方与超参数，每个平台各跑两个种子以检验一致性。

![Qwen3-4B 在 DAPO-Math-17k 上的 GRPO：6 块 H200 GPU 对比 4 个 TPU v7x 芯片](/images/blog/sglang-torchtpu/qwen3-4b-grpo-tpu-vs-gpu.png)

**图 5：** Qwen3-4B 在 DAPO-Math-17k 上的 GRPO，6 块 H200 GPU 对比 4 个 TPU v7x 芯片。

TPU 上的奖励曲线与响应长度曲线在种子间差异范围内与 GPU 一致，AIME-24 也保持在评测噪声范围内。

Miles 的 TPU 训练目前处于预览阶段。这个小规模实验展示了 TPU 上的端到端 RL 工作流，其早期学习行为与 GPU 基线相近。下一步，我们计划开展：

- 更多模型，包括更大的稠密模型与 MoE 模型，如带路由回放（routing replay）的 Qwen3-30B-A3B
- 多主机训练，扩展到单台 TPU v7x 主机之外
- 更快的权重传输，通过 ICI 而非主机共享内存同步权重
- 性能，缩小与 GPU 的单步耗时差距
- 更大规模的验证，在更长运行与长时程智能体任务上做一致性检查
- 训练与推理一致性，使两者的 logprob 逐位相同

## 与 Google 和 Meta 共同构建

SGLang-TorchTPU 由 Google、Meta 与 RadixArk 的 SGLang 团队联合开发。

> “随着智能体负载的增长，推理效率比以往任何时候都更重要，而开发者希望在 TPU 上实现这一点且不离开 PyTorch。与 RadixArk 和 Meta 共同开发 SGLang-TorchTPU，为他们提供了一个面向主流开放模型、生产就绪的引擎，并兼具 Cloud TPU 的成本效益。”
>
> **Qi Zhou，Google AI 推理技术负责人**

> “SGLang-TorchTPU 今天已在 Meta 的生产环境中运行，而这背后是 Meta、Google 与 SGLang 团队三方紧密协作、共同打磨这套技术栈的结果。它为我们提供了一套异常成熟、PyTorch 原生的推理服务栈，能够毫不费力地融入我们现有的 AI 基础设施，并具备我们在 TPU 上高效运行前沿负载所需的性能、可靠性与灵活性。”
>
> **Zongwei Zhou，Meta PyTorch-TPU 负责人**

## 快速上手

在 TPU v7x 主机上，启动预构建镜像、拉起一个模型并发送请求：

```
# Start the container
docker run -it --rm --privileged --net=host --shm-size=64g \
  -e SGLANG_PLATFORM=tpu_oot lmsysorg/sglang:v0.1.0-tpu

# Inside the container, launch GPT-OSS-20B
python -m benchmark.tpu.launch_server \
  --config recipe/configs/gpt_oss_20b/server.py

# From another terminal, send a request
curl http://localhost:30000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "gpt-oss-20b", "messages": [{"role": "user", "content": "Hello"}]}'
```

如需用 pip 或从源码安装，请参阅 [README](https://github.com/sgl-project/sglang-torchtpu#get-started)。[TPU 指南](https://docs.sglang.io/docs/hardware-platforms/tpu)介绍了部署方法，[配方（recipes）](https://github.com/sgl-project/sglang-torchtpu/blob/main/benchmark/tpu/recipe/README.md)提供了可直接运行的服务器配置，[SUPPORT.md](https://github.com/sgl-project/sglang-torchtpu/blob/main/SUPPORT.md) 列出了支持的模型与特性。

## 社区

RadixArk 正在为 SGLang-TorchTPU 的贡献者提供免费的 TPU 算力。[在此申请社区 TPU 算力池](https://docs.google.com/forms/d/e/1FAIpQLSenGavH0yrQWfcaMnVbcTg9cPyPHxMZG2LUegYJUYfai828hA/viewform)。

如有疑问，请加入 [SGLang Slack](https://slack.sglang.io) 的 #torchtpu 频道。如需请求模型或提议新特性，请[在 GitHub 上提交 issue](https://github.com/sgl-project/sglang-torchtpu/issues)。

[SGLang-JAX](https://github.com/sgl-project/sglang-jax) 仍然是 SGLang 在 TPU 上的重要项目。它将继续得到维护与支持，并继续供社区使用和二次开发。

Google、Meta 与 RadixArk 将在 [SGLang Summit 2026](https://sglang.io/summit) 上分享更多内容。峰会将于 11 月 12 日至 13 日在旧金山 Fort Mason 举行。

## 致谢

SGLang-TorchTPU 由 RadixArk、Google 与 Meta 众多优秀的同事共同构建并维护。

**RadixArk：** Haolin Fu、Qinghan Chen、Wenhao Zhang、Yunlong Liu、Alex Nails、Cheng Wan、Zhichen Zheng、Hejian Sang、Baizhou Zhang、Khoa Pham、Haoguang Cai、Mingyi Lu、Katherine Wang

**Google：** Wangyuan Zhang、Yin Lin、Parker Holloway、Charles Chen、Jincheng Chen、Junyan Xu、Benliang Wang、Kai Maeda、Chandra Devarakonda、Yixin Shi、Linkun Chen、Richard Liu、Chintan Shah、Brittany Rockwell、Chris Chan、Qi Zhou

**Meta：** Zongwei Zhou、Jongsok Choi、Richard Zou、Angela Yi、Chenran Li、Dunfan Lu、Frederik Gossen、Bangsheng Tang、Jaewon Lee、Yanning Chen、Chengji Yao、Chris Thi、Praj Bhargava、Ravieta Chinta、Rupeng Liu、Yejin Lee、Yichao Fu、Alban Desmaison
