---
title: "从 Day 0 起在 vLLM 上服务 Reflection Beam"
title_en: "Serving Reflection Beam on vLLM from Day 0"
date: 2026-10-16
source: https://vllm.ai/blog/2026-10-16-reflection-beam
crawled: 2026-12-22
translated: 2026-12-22
---

# 从 Day 0 起在 vLLM 上服务 Reflection Beam

> 原文：[Serving Reflection Beam on vLLM from Day 0](https://vllm.ai/blog/2026-10-16-reflection-beam) · vLLM 博客

作者：Inferact、Reflection 与 Nvidia

[#reflection](https://vllm.ai/blog/tags/reflection)[#performance](https://vllm.ai/blog/tags/performance)[#kernels](https://vllm.ai/blog/tags/kernels)[#speculative-decoding](https://vllm.ai/blog/tags/speculative-decoding)

![](https://vllm.ai/blog-assets/figures/2026-10-16-reflection-beam/hero.png)

**TL;DR：** Reflection 公司的 Beam（Reflection Beam）是一个 501B 参数的 MoE 模型，每 token 激活 23B 参数。vLLM 从 Day 0 起支持它，并在 NVIDIA Blackwell 上做了优化：

- **完整功能支持。** 推理、工具调用与结构化输出开箱即用，模型可以按张量、数据或专家并行运行。
- **智能体驱动的优化。** 编码智能体自主优化了该模型，batch-1 解码比我们的第一版实现快 2.71×，预填充快 1.87×。
- **带自适应验证的 DFlash2。** 配合 Beam 的 DFlash2 起草器，单个请求在 TP8 上达到 **708 tokens/s**，接受长度 3.7。自适应验证逐步决定多少个草稿 token 值得验证，在高并发下再增加 **10% 吞吐量**。

想要尝试，请使用我们的 Docker 镜像 `vllm/vllm-openai:reflection-beam`：

```
docker run --gpus all --ipc=host -p 8000:8000 \
  -v ~/.cache/huggingface:/root/.cache/huggingface \
  vllm/vllm-openai:reflection-beam \
  reflection/Beam-1.0-501B-A23B-NVFP4 \
  -tp 4 \
  --max-num-seqs 128 \
  --reasoning-parser beam \
  --tool-call-parser beam --enable-auto-tool-choice \
  --kv-cache-dtype fp8 \
  --attention-config '{"backend":"FLASHINFER"}' \
  --kernel-config '{"enable_flashinfer_autotune":false}' \
  --speculative-config '{
    "method": "dflash",
    "model": "reflection/Beam-1.0-501B-A23B-DFlash2",
    "num_speculative_tokens": 7,
    "attention_backend": "FLASH_ATTN"
  }'
```

## 模型架构

Beam 是一个 52 层的 MoE 解码器，hidden size 为 5120。MoE 路由沿用 DeepSeek-V3。主要差异在注意力层以及残差流的归一化方式。

[交互式图解](https://vllm.ai/blog-assets/interactive\_pages/beam-arch.html)

*图 1：Beam 的层堆栈与一个稀疏解码层。金色标出与标准 pre-norm MoE 不同的部分。[全屏打开](https://vllm.ai/blog-assets/interactive_pages/beam-arch.html)。*

### 注意力

- **滑动窗口与 NoPE 层混合。** 43 层在最近 512 个 token 上做带 RoPE 的滑动窗口注意力。另外 9 层（每第六层加最后一层）以**无位置编码（NoPE）**注意完整上下文。
- **NoPE 层上的 SSMax。** 没有 RoPE 时，注意力会随 key 数量增长而变平。SSMax 将每个 query 乘以 `(1 + p/2048)^0.1`，其中 `p` 是从 1 起计的位置，使 softmax 随上下文增长而变锐。
- **带逐头 Q/K 归一化的 GQA。** 48 个 query 头、8 个 KV 头、头维 128。Q 和 K 在 RoPE 或 SSMax 之前逐头做 RMS 归一化。
- **Sigmoid 输出门。** 在 `o_proj` 之前，每个头的输出乘以 σ(gate + bias)，其中 gate 来自它自己的全宽投影并带可学习的逐头偏置。一个头可以被逐 token 地调低或关闭。
- **小 KV 缓存。** 只有 9 个满注意力层为整段序列保留 KV：
  - 每 token 9 × 2 × 8 × 128 个值，BF16 下 36 KiB，FP8 下 18 KiB。
  - 完整 1M-token 上下文约 18 GiB 的 FP8 KV（切分之前）。

### MoE 与残差流

- **DeepSeek-V3 风格的 MoE。** 256 个路由专家（d\_ff 2,560，NVFP4），路由方式与 DeepSeek-V3 相同：sigmoid 分数加修正偏置先从 8 个专家组中选出最好的 4 组，再取前 8 个专家，重归一化后的权重乘以 2.5。与 DeepSeek-V3 不同，这里没有共享专家。第 0–2 层改用稠密 SwiGLU MLP（d\_ff 20,480）。
- **FP32 路由器。** 5120 × 256 的路由器权重、累加和 logits 全部是 FP32。
- **三明治归一化。** 每个子层前后各有一个 RMSNorm。
- **按深度缩放的残差。** 第 *n* 个残差加法计算 `h ← √((n−1)/n)·h + x/√n` 而不是 `h + x`。在子层输出单位方差的情况下，残差流在每个深度都保持单位方差，而不是随深度增长。

## 智能体驱动的优化

我们的初始实现是该模型几乎纯 PyTorch 的未优化版本。随后我们用编码智能体自主完成了优化：它们剖析模型、编写内核，并对每项改动做基准测试。在 TP8 上，下面的七项改动把 batch-1 解码从每步 8.95 ms 降到 3.30 ms，把 8 × 2K 预填充从 328 ms 降到 176 ms。

[交互式图解](https://vllm.ai/blog-assets/interactive\_pages/beam-opt-chart.html)

*图 2：GB300 上每次改动后的 TP8 模型前向延迟，分别为 batch-1 解码与约 100K 上下文下的 8 × 2,048-token 预填充。两个面板刻度不同。显示表格可查看精确数值，或[全屏打开](https://vllm.ai/blog-assets/interactive_pages/beam-opt-chart.html)。*

1. **融合的 归一化 → 残差 → 归一化**（解码 −40%）。104 个子层边界处的 post-norm、缩放残差加法与下一个 pre-norm，现在作为一个 Triton 内核运行，采用 FP32 运算和参照实现的 BF16 舍入点。
2. **融合的 Q/K 归一化、RoPE/SSMax 与输出门。** 逐头 Q/K RMSNorm 与 RoPE（或 SSMax）作为一个内核运行，sigmoid 门作为另一个。
3. **All-reduce 融合进归一化。** 每层的两个 TP all-reduce 都在归一化内核内运行，基于 FlashInfer 的多播 all-reduce 构建。MoE 之后，同一个内核还合并 top-8 专家输出。
4. **FP32 路由器的专用 GEMM 内核。** 路由器原本回落到通用路径。vLLM 的小 batch FP32 路由器内核现在支持 Beam 的 5120 × 256 形状，保持 FP32 权重、累加和 logits。
5. **合并 QKV + 门投影的低延迟 GEMM。** Q、K、V 和门权重在加载时打包成一个矩阵，四个投影作为一次 GEMM 运行。小 batch 下使用低延迟 CuTe DSL GEMM 或 FlashInfer 的 TinyGEMM。
6. **融合的 KV 缓存更新。** Q/K 归一化与 RoPE 内核现在同时把 K 和 V 写入 KV 缓存，不再有单独的缓存写内核。
7. **稠密 MLP 激活一个内核**，用于三个稠密层。

## 融合后的计算图

经过这些改动，一个 MoE 层在 TP8 的 batch-1 解码中以 **13 个内核**运行。

[交互式图解](https://vllm.ai/blog-assets/interactive\_pages/beam-fused-graph.html)

*图 3：batch-1 TP8 解码的 rank-0 trace 中，一个 MoE 层按 launch 顺序排列的内核。金色内核是为 Beam 编写、融合或扩展的。每个内核列出它计算的操作。[全屏打开](https://vllm.ai/blog-assets/interactive_pages/beam-fused-graph.html)。*

- **6 个内核为 Beam 编写、融合或扩展。** 每个 Beam 特有的小算子都被并入相邻内核，两个 all-reduce 都在归一化内核内。
- **7 个内核来自库：** TRTLLM-gen attention、cuBLAS 输出投影，以及 TRTLLM NVFP4 MoE 路径（量化、两个路由内核、两个 grouped GEMM）。剩余时间大多在这里，所以它们是下一步。

## Attention DP + MegaMoE

![](https://vllm.ai/blog-assets/figures/2026-10-16-reflection-beam/megamoe.png)

*图 4：FlashInfer CuteDSL NVFP4 MegaMoE 可以把通信与专家计算融合。*

在高并发区间，把 Attention DP 与 MegaMoE 结合可以进一步提升 Beam 的性能，由 FlashInfer 的 CuTe DSL NVFP4 MegaMoE 内核驱动。Finalize + 归一化的边界融合依然适用。

| 配置 | 峰值输入 token 吞吐量 |
| --- | --- |
| Attention DP + MegaMoE | 168.8K tokens / second |
| TP（`flashinfer_trtllm`、`flashinfer_nvlink_one_sided`） | 98.7K tokens / second |

Attention DP 加 MegaMoE 带来了比 TP4 高 1.71× 的峰值预填充吞吐量。基准设置：4×GB300，输入序列长度 32K token、输出序列长度 1 token，以单独考察预填充性能。

要启用 Attention DP + MegaMoE，把 MoE 与并行设置换成：

```
  --moe-backend flashinfer_moe_ep_cutedsl \
  --data-parallel-size 4 \
  --enable-expert-parallel
```

## DFlash2 投机解码

Beam 自带 **DFlash2** 起草头，vLLM 从 Day 0 起支持。它不是一次起草一个 token，而是从目标模型的 hidden states 一次前向预测一整块 token。

- **起草器。** 5 个滑动窗口层，读取 5 个目标层的 hidden states，并共享目标的 embedding 和 LM Head。一个分组卷积和一个小型候选选择器，找回了一些并行起草器丢失的从左到右依赖。
- **自适应验证。** 开启 `"enable_adaptive_verification": true` 后，vLLM 预测每个草稿 token 被接受的可能性，只验证那些值得其代价的 token，而不是每步固定数量。DFlash2 没有置信度头，接受率估计来自起草器自身的 logits（见我们[近期关于自适应验证的文章](https://vllm.ai/blog/2026-10-14-adaptive-verification-online-estimator)）。
- **内核。** 起草器的卷积、归一化和 KV 写入被融合，整个草稿步在一张 CUDA graph 中运行。FP8 KV 缓存对起草器同样适用，接受率没有变化。

TP8 上的服务结果，带与不带自适应验证，基于 [SPEED-Bench](https://huggingface.co/datasets/nvidia/SPEED-Bench) `throughput_1k` 分片的低熵类别：约 1K-token 的 prompt，多为代码补全与文本排序，贪心解码、最多 4K 输出 token。低熵文本更容易预测，在开放聊天场景下预期接受率会更低。

| 并发 | 固定草稿 (tok/s) | 自适应 (tok/s) | 变化 | 接受长度 |
| --- | --- | --- | --- | --- |
| 1 | 708 | 707 | −0.1% | 3.71 → 3.61 |
| 8 | 3,232 | 3,221 | −0.3% | 3.67 → 3.57 |
| 32 | 7,744 | 8,275 | +6.9% | 3.68 → 3.29 |
| 128 | 15,012 | 16,632 | +10.8% | 3.68 → 3.23 |

自适应验证在高负载下有回报。并发 128 时它把输出吞吐量提高 10.8%，把 p99 TPOT 降低 9%，同时每步验证更少的草稿 token——这会略微降低接受长度，但省下的计算多于损失。在低并发下，额外的草稿 token 几乎免费，因此它是中性的。

## AgentX 基准测试

![](https://vllm.ai/blog-assets/figures/2026-10-16-reflection-beam/agentx.png)

*图 5：Beam 1.0 NVFP4 AgentX 基准测试，在 GB300 上达到每 GPU 最高 88K 总 tok/s、每用户最高 350 tok/s。*

我们还在 AgentX 上测试了 Beam，它回放多轮编码会话来度量服务性能。配合 DFlash2，vLLM 在 96 个并发请求下达到大约每 GPU 88K 总 tokens/s。总吞吐量计入输入与输出 token，包括被缓存的输入。整个扫描中输入 token 缓存命中率在 91.4% 到 95.6% 之间。

AgentX 基准配置：Beam 1.0 NVFP4 运行于 4× GB300，TP4/EP1，目标模型与起草器都用 FP8 KV 缓存。DFlash2 使用真实接受率（各测点平均 AL 3.6）、block size 8 与概率采样。AgentX 使用 0.55–0.75 的轨迹比例、最大推理努力、温度 1.0、每点 20 分钟。总吞吐量包括被缓存的输入 token。源码提交：vLLM 8e0922。

## 快速上手

本文顶部的命令是一个不错的默认配置：单 GB300 节点 TP4，带 DFlash2 与 FP8 KV 缓存。要启用自适应验证，在 `--speculative-config` 中加入 `"enable_adaptive_verification": true`。上述其他优化默认开启。

- **选择并行方案。**
  - 追求最低延迟，用 TP4 或 TP8。
  - 追求更高吞吐量，用数据并行注意力加专家并行，例如 `-dp 4 --enable-expert-parallel`。
- **推理与工具调用。** `beam` 解析器读取 checkpoint 自带的响应模板。默认情况下，vLLM 还会把每个响应约束到该模板，因此工具调用总能解析并匹配每个工具的 JSON schema。`response_format` 和 `thinking_token_budget` 照常工作。要关闭默认约束，设置 `VLLM_BEAM_ALWAYS_CONSTRAIN_OUTPUT=0`。

## 与 SkyRL 一起提供 RL 的 Day 0 支持

我们还与 SkyRL 团队合作，为 Beam 上的 RL 提供了 Day 0 支持。LoRA、BF16 全量微调与 MXFP8 RL 开箱即用，并为 500B 规模升级了 RL 栈。

SkyRL 团队用 vLLM 做推理、Megatron 做训练，以 DAPO 配方对 Beam 做了后训练。LoRA、全量微调与 MXFP8 RL 在 50 个训练步（100 次优化器更新，推理 `minimal`）内取得相近的性能提升，AIME25 上的平均准确率（avg@8）从约 61% 跃升至约 79%。LoRA 与 BF16 全量微调开启 Rollout Routing Replay（R3）时，Megatron 与 vLLM 之间的平均绝对 log 概率差保持在 0.01 以下，MXFP8 RL 下保持在 0.03 以下。

![](https://vllm.ai/blog-assets/figures/2026-10-16-reflection-beam/skyrl-rl.png)

更多细节请看 SkyRL 的[博客](https://blog.skyrl.ai/day-0-beam)！

## 致谢

这项工作是 Inferact、Reflection 与 Nvidia 三个团队的紧密合作：

- **Inferact：** Woosuk Kwon, Ziqi Zhao, Ao Shen, Tiezhen Wang
- **Reflection：** Kaixing Wu, Yoni Gozlan, Neil Gollapudi, Thibaut Barroyer, Aymen Kallala, Matthias Reso, Florent Gbelidji
- **Nvidia：** Siyuan Fu, Jinze Xue
