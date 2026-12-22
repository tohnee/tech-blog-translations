---
title: "vLLM 上的 Inkling 2 Mini：对一款循环（looped）模型的 Day-0 支持"
title_en: "Inkling 2 Mini on vLLM: Day-0 Support for a Looped Model"
date: 2026-11-20
source: https://vllm.ai/blog/2026-11-20-inkling2-mini
crawled: 2026-12-22
translated: 2026-12-22
---

# vLLM 上的 Inkling 2 Mini：对一款循环（looped）模型的 Day-0 支持

> 原文：[Inkling 2 Mini on vLLM: Day-0 Support for a Looped Model](https://vllm.ai/blog/2026-11-20-inkling2-mini) · vLLM 博客

作者：Inferact、Thinking Machines 和 NVIDIA

[#model-support](https://vllm.ai/blog/tags/model-support)[#performance](https://vllm.ai/blog/tags/performance)[#multimodal](https://vllm.ai/blog/tags/multimodal)[#speculative-decoding](https://vllm.ai/blog/tags/speculative-decoding)

![](https://vllm.ai/blog-assets/figures/2026-11-20-inkling2-mini/hero.png)

Thinking Machines 今天[宣布推出](https://thinkingmachines.ai/news/inkling-2-mini/) [Inkling 2 Mini](https://huggingface.co/thinkingmachines/Inkling-2-Mini)。vLLM 在 day 0 即支持它及其可变循环研究检查点 [TML-d24-varloop-research](https://huggingface.co/thinkingmachines/TML-d24-varloop-research)，可在 NVIDIA Blackwell、Hopper 和 DGX Spark 上运行。Inkling 2 Mini 是一个**循环（looped）**模型：中间的 12 层以共享权重对每个 token 运行三趟（pass），每趟有自己的 KV 缓存，并接收来自上一趟的门控消息。它是一个多模态 MoE，总参数 26B、每 token 激活 3.5B，上下文最长 1M token，并自带原生 DSpark 投机器（speculator）。

## TL;DR

- **循环层。**第 6–17 层以共享权重运行三趟。每趟保留自己的 KV 缓存，并读取来自上一趟的门控消息。
- **总参数 26B、激活 3.5B、1M 上下文、原生 DSpark。**一个用 Inkling 2 Small 组件构建的多模态 MoE，专家为 NVFP4（最后 4 层为 MXFP8），并自带原生 DSpark 投机器。
- **Blackwell、Hopper 和 DGX Spark 上经过优化的 day-0 支持。**vLLM 像管理其他缓存层一样管理每一趟的缓存，融合了消息读取与控制器，并复用 Inkling 2 Small 的融合内核。
- **支持 RL。**vLLM 可配合 [SkyRL](https://github.com/NovaSky-AI/SkyRL) 为强化学习服务 Inkling 2 Mini。
- **可变循环研究检查点。**vLLM 也能服务 TML-d24-varloop-research：趟数、以及各趟是否共享一个 KV 缓存，都在启动时指定。

我们提供了支持 Inkling 2 Mini 的 Docker 镜像 `vllm/vllm-openai:inkling-2-mini`。可以这样启动模型：

```
docker run --gpus all --ipc=host -p 8000:8000 \
  -v ~/.cache/huggingface:/root/.cache/huggingface \
  vllm/vllm-openai:inkling-2-mini thinkingmachines/Inkling-2-Mini \
  --reasoning-parser inkling --tool-call-parser inkling --enable-auto-tool-choice \
  --speculative-config '{"method":"dspark","num_speculative_tokens":7,"draft_sample_method":"probabilistic"}'
```

可变循环研究检查点则这样启动，这里设为 2 趟并让各趟共享一个 KV 缓存：

```
docker run --gpus all --ipc=host -p 8000:8000 \
  -v ~/.cache/huggingface:/root/.cache/huggingface \
  vllm/vllm-openai:inkling-2-mini thinkingmachines/TML-d24-varloop-research \
  --reasoning-parser inkling --tool-call-parser inkling --enable-auto-tool-choice \
  --hf-overrides '{"text_config": {"loop_num_passes": 2, "loop_share_cache": true}}'
```

## 循环结构

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/inkling-loop.html)

*图 1：前奏（prelude）与尾声（coda）各运行一次；循环体运行三趟，每趟读取上一趟的消息。*

**前奏、循环体、尾声。**24 层划分为前奏（第 0–5 层）、循环体（第 6–17 层）和尾声（第 18–23 层）。前奏与尾声各运行一次；循环体以共享权重运行三趟，尾声从最后一趟继续。每组六层是 Inkling 2 Small 所用[块注意力残差](https://arxiv.org/abs/2603.15031)的一个块，因此循环体一趟恰好产生两个块。

**每一趟都从前奏的输出出发。**普通的循环模型会把第 p 趟的输出送入第 p + 1 趟。这里三趟都从同一个输出出发，第 p + 1 趟只能通过消息看到第 p 趟。

**每个子层都要读消息。**从第二趟起，循环体的每个子层输入（注意力的 query、key、value 输入和 MLP 输入）都有自己的消息，由一次注意力残差读取从上一趟的两个块中读出，每种层和输入类型各有一个可学习的 query。随后一个秩为 64 的控制器按通道把消息合并进输入：

```
h   = W_down · [rms(input), rms(message)]
out = (1 − tanh(W_forget · h)) · input + tanh(W_gain · h) · message

```

循环体有 12 层、每层 4 个输入，因此后面的每一趟要为每个 token 读取 48 条消息。由于 query、key、value 输入得到不同的消息，滑动窗口层在第一趟从一个输入投影出全部三者，在后面的趟则要接收三个分开的输入。

**每一趟保留自己的记忆。**循环体的每层每趟都有一个 KV 缓存和一个卷积状态（conv-state）缓存，因此第 p 趟关注的是第 p 趟为更早 token 计算的 key 和 value。模型有 24 层，却有 48 个 KV 缓存和 48 个卷积状态缓存。

**从循环内部起草 DSpark。**3 层的 DSpark 起草器在四处读取目标模型的隐藏状态：前奏一处、第二和第三趟各一处、以及最终输出。

**各层本身沿用 Inkling 2 Small。**每层使用 Inkling 2 Small 的组件，隐藏维度 2,304：块注意力残差、带门控与 sink 的相对偏置注意力（20 个滑动窗口层和 4 个全注意力层，24 个 query 头和 8 个 KV 头）、短卷积，以及 NVFP4（第 0–19 层）和 MXFP8（第 20–23 层）的 128 个路由专家（top-8）。图像经过一个按 Inkling 2 Small 配置的 23 层 ViT 编码器。

## 在 vLLM 中服务循环

**把每趟的缓存当作普通缓存层。**vLLM 把循环体每层的每个额外趟注册为独立的注意力层，拥有自己的 KV 和卷积状态缓存。KV 缓存管理器和前缀缓存像对待其他缓存一样对待它们，因此服务这一循环结构不需要新的缓存管理逻辑。

**融合的消息读取与控制器。**直接的实现要为后面每一趟的每个循环体层启动 4 次消息读取和 4 个控制器，各自又是多个内核。vLLM 用一个注意力残差内核读出该层全部四条消息，并把四个控制器的权重堆叠起来，使它们的 down 与 gain/forget 投影以批量 GEMM 运行。一个 Triton 内核计算各控制器的 RMS 归一化，另一个把门控合并与消息馈入的子层的 RMSNorm 融合在一起。合并在 FP32 中进行、不做 FMA 收缩，与参考实现一致。

**每个子层周围的融合内核。**对 Inkling 2 Small，vLLM 把每个子层的 all-reduce、短卷积、残差更新、注意力残差混合和 RMSNorm 融合成一个内核。vLLM 把这些内核从隐藏维度 4,608 推广到 2,304，并新增一种在 RMSNorm 之前返回 FP32 混合结果的模式，供后面的趟把消息合并进去。Inkling 2 Mini 在所有张量并行规模下（包括 TP1）都使用它们；TP > 1 时，小 batch 还会经由 NVLink multicast 融合 all-reduce。

## 可变循环研究检查点

Thinking Machines 还发布了 [TML-d24-varloop-research](https://huggingface.co/thinkingmachines/TML-d24-varloop-research)，一个训练为可变趟数运行的研究检查点。vLLM 通过 `--hf-overrides` 暴露它的两个选项：

```
docker run --gpus all --ipc=host -p 8000:8000 \
  -v ~/.cache/huggingface:/root/.cache/huggingface \
  vllm/vllm-openai:inkling-2-mini thinkingmachines/TML-d24-varloop-research \
  --reasoning-parser inkling --tool-call-parser inkling --enable-auto-tool-choice \
  --hf-overrides '{"text_config": {"loop_num_passes": 2, "loop_share_cache": true}}'
```

- `loop_num_passes` 设定趟数（至少为 1；默认为检查点的 3）。趟数越少越快；越多质量越高。DSpark 要求使用默认值，因为起草器读取的层访问位置是固定的。
- `loop_share_cache` 让循环体每层的所有趟共享一个 KV 缓存：每趟覆盖自己 token 的 key 和 value，因此后面的 token 读到的是最后一趟的。卷积状态仍按趟分开。

这两个选项在 Inkling 2 Mini 这类固定循环检查点上会被拒绝。在一台 GB200 上（TP1、4K 上下文、仅前向）：

| 趟数 | 解码步，batch 1 | 解码步，batch 32 | KV 缓存容量 |
| --- | --- | --- | --- |
| 1 | 1.51 ms | 3.81 ms | 352K token |
| 2 | 2.67 ms | 5.92 ms | 233K token |
| 3 | 3.85 ms | 8.11 ms | 175K token |
| 3，共享 KV 缓存 | 3.86 ms | 8.10 ms | 194K token |

共享 KV 缓存释放的内存少于去掉一趟，因为按趟的卷积状态缓存仍在。

## 精度评估

vLLM 保持了参考实现的数值特性：每一步的数据类型相同、NVFP4 和 MXFP8 激活量化相同、消息合并在 FP32 中进行，只有归约顺序不同。在固定提示词下，vLLM 在全部 48 处层访问的隐藏状态与参考实现的差异，大约相当于参考实现自身 FlashAttention-4 路径与 PyTorch 注意力路径之间的差异；给定相同输入，MoE 输出逐位一致。

端到端方面，我们在开启 DSpark 的情况下，用 [inkling-verify](https://github.com/thinking-machines-lab/inkling-verify) 测试了最长 1M token 的大海捞针（needle-in-a-haystack）、MMMU-Pro 和 HLE，并测试了 GSM8K。

## 致谢

感谢 Thinking Machines 和 NVIDIA 团队在将 Inkling 2 Mini 引入 vLLM 过程中的紧密合作。特别感谢 Aurick Qiao（Thinking Machines Lab）、Eric Tang（Anyscale）、Drew Botwinick（NVIDIA）和 Woosuk Kwon（Inferact）。
