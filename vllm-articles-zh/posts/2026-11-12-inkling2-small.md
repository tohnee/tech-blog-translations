---
title: "vLLM 为 Inkling 2 Small 提供 Day-0 支持"
title_en: "Inkling 2 Small on vLLM: Day-0 Support"
date: 2026-11-12
source: https://vllm.ai/blog/2026-11-12-inkling2-small
crawled: 2026-12-22
translated: 2026-12-22
---

# vLLM 为 Inkling 2 Small 提供 Day-0 支持

> 原文：[Inkling 2 Small on vLLM: Day-0 Support](https://vllm.ai/blog/2026-11-12-inkling2-small) · vLLM 博客

作者：Inferact 与 Thinking Machines

[#model-support](https://vllm.ai/blog/tags/model-support)[#performance](https://vllm.ai/blog/tags/performance)[#multimodal](https://vllm.ai/blog/tags/multimodal)[#speculative-decoding](https://vllm.ai/blog/tags/speculative-decoding)

![](https://vllm.ai/blog-assets/figures/2026-11-12-inkling2-small/hero.png)

vLLM 在发布当天支持了 Thinking Machines 的 [Inkling 2 Small](https://thinkingmachines.ai/news/inkling-2-small/)。它是一个多模态（文本与视觉）MoE 模型，总参数 594B、激活参数 17B，上下文最长 1M token。模型还自带原生 DSpark 投机模型（speculator）。vLLM 以经过优化的性能支持它（TP4、接受长度 3.5 时高达 630 TPS/用户），并支持 LoRA。

## TL;DR

- **总参数 594B、激活 17B、上下文 1M。**一个 48 层 MoE，384 个专家（top-8），接收图像与文本、输出文本。
- **相对 Inkling 的架构升级。**块注意力残差、attention sink、门控注意力与 ViT 图像编码器。
- **混合精度 MoE。**MoE 使用 NVFP4（第 0–39 层）与 MXFP8（第 40–47 层），因此单节点即可服务该模型。
- **原生 DSpark 投机模型。**带 RNN 头的 DSpark 每步起草 7 个 token。
- **大量优化。**内核融合、PDL、深度调优的 Gluon 注意力内核与序列并行，在 GB200 上以 TP4、接受长度 3.5 达到每用户 630 TPS。
- **支持 RL 与 LoRA。**vLLM 支持该模型的 RL（经 SkyRL）与 LoRA。

你可以这样服务该模型：

```
vllm serve thinkingmachines/Inkling-2-Small \
  --tensor-parallel-size 8 \
  --reasoning-parser inkling --tool-call-parser inkling --enable-auto-tool-choice \
  --speculative-config '{"method":"dspark","num_speculative_tokens":7,"draft_sample_method":"probabilistic"}'
```

## 模型架构

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/inkling2-arch-layer.html)

*图 1. Inkling 2 Small 的架构。金色标记相对 Inkling 新增或改变的部分。*

|  | Inkling | Inkling 2 Small |
| --- | --- | --- |
| 层数 | 66（55 滑动窗口 + 11 全注意力） | 48（40 滑动窗口 + 8 全注意力） |
| 残差路径 | 残差流 | 块注意力残差（8 个 6 层块） |
| 注意力 | 带相对偏置的 GQA，无 RoPE | 相同 |
| 头数（查询 / KV） | 全注意力 64 / 8，滑动 64 / 16 | 所有层 48 / 8 |
| 滑动窗口 | 512 | 1,024 |
| 注意力输出 | 普通 | sigmoid 门与逐 token sink |
| 短卷积 | 每层 4 个（K、V、attention out、MLP out），核尺寸 4 | 相同 |
| MoE | 256 路由（top-6）+ 2 共享专家汇聚，前 2 层稠密 | 384 路由（top-8），无共享专家，所有层 MoE |
| 专家精度 | NVFP4 | NVFP4（第 0–39 层），MXFP8（第 40–47 层） |
| 模态 | 文本、图像、音频输入；文本输出 | 文本、图像输入；文本输出 |
| 图像编码器 | 40×40 patch 上的 4 层 hMLP | 20×20 patch 上的 23 层 ViT（宽 1,024） |
| 投机解码 | 8 个链式 MTP 头 | DSpark 起草，每步 7 个 token |

**Inkling 骨干 + 近期进展。**Inkling 2 Small 保留了 Inkling 的骨干：滑动窗口与全注意力 5:1 的配比、用学到的相对偏置替代 RoPE 的 GQA、每层四个短卷积，以及一个 sigmoid 路由的 MoE。在此基础上它加入了近期进展。[块注意力残差](https://arxiv.org/abs/2603.15031)取代残差流：每个子层之前，一个学到的查询混合较早的 6 层块的输出。[门控注意力](https://arxiv.org/abs/2505.06708)在每个头的输出上加了 sigmoid 门，连同逐 token 的 [attention sink](https://arxiv.org/abs/2309.17453)。图像编码器从 hMLP 换成了 23 层 ViT。

**四-六 NVFP4 的混合精度 MoE。**在 Inkling 2 Small 的 48 层中，前 40 层的专家用 NVFP4，最后 8 层用 MXFP8。NVFP4 激活使用逐 token 的全局缩放加双候选块缩放（[Four Over Six](https://arxiv.org/abs/2512.02010)）：对每个 16 元素块，量化器分别尝试把块最大值缩放到 6 和 4，保留重建误差（MAE）更低的那个。

**带 RNN 头的 DSpark 投机模型。**检查点还附带一个 DSpark 起草器，取代 Inkling 的 8 个链式 MTP 头。投机模型有 5 层，每步起草 7 个 token。其头部是 [DeepSeek 的 DSpark 论文](https://arxiv.org/abs/2607.05147)描述的 RNN 变体。

## vLLM 集成与优化

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/inkling2-fused.html)

*图 2. 解码与大规模预填充时，一个解码器层中的内核。*

**内核融合与 PDL。**vLLM 把子层之间的集合通信与内存受限算子激进地融合进单个内核。有了注意力残差，每个边界需要一次 all-reduce、一次短卷积、一次残差更新、一次注意力残差混合与一次 RMSNorm：对同一份隐藏状态的五个内存受限步骤。融合内核 `allreduce_conv_mix`（图 2 中的金色）经 NVLink 多播运行 all-reduce，其后的一切都留在寄存器里。GEMM、注意力、路由与激活内核以程序化依赖发射（programmatic dependent launch，PDL）启动，每个内核的序言与上一个内核的尾巴重叠——在小 batch size 下这很重要，此时一个解码步是一长串短内核。

**带融合激活量化的 MoE。**vLLM 在产出专家激活的内核内部完成量化（NVFP4 或 MXFP8，随层匹配），因此没有单独的量化过程再碰隐藏状态：路由内核在 gate/up 投影之前量化 token，softcap 的 SwiGLU 在 down 投影之前量化自己的输出。专家 GEMM 跑在 TensorRT-LLM 的批处理 GEMM 内核上，随 FlashInfer 一起发布。

**面向预填充的序列并行。**在纯张量并行下，每次 all-reduce 之后每块 GPU 都要对全部 token 跑短卷积、注意力残差混合与 RMSNorm：同样的工作在每个 rank 上重复。解码里这很便宜，预填充里却很贵。vLLM 用序列并行消除这份冗余（图 2 中的紫色与金色）。每块 GPU 做 reduce-scatter，在只属于自己的 token 切片上用一个融合的 `conv_mix` 内核跑短卷积、残差更新、注意力残差混合与 RMSNorm，再 all-gather 结果给下一个 GEMM。这让一个 8K-token 预填充步在 TP4 下缩短 22%、TP8 下 26%，并为 KV 缓存腾出每 GPU 1.3–1.9 GiB。

**为解码优化的 Gluon 相对注意力内核。**Inkling 的 FlashAttention-4 解码路径对 Inkling 2 Small 来说太慢：6:1 的 GQA 比例会静默禁用 GQA 打包。为解决它，我们为解码与验证写了一个 warp 专用化的 Gluon 内核：把 6 个头打包进一个 64 行的分块、只读一次 KV：一个 TMA warp 流式读 KV，一个 tcgen05 warp 跑 MMA，四个 softmax warp 施加相对偏置。100K 上下文的 batch-1 解码步从 15.1 ms 降到 4.8 ms。预填充保留 Inkling 的 sheared-bias FlashAttention-4 路径。

### 性能

我们在 TP8（两个 4-GPU 节点）、DSpark（概率起草）与前缀缓存下，用智能体负载为 Inkling 2 Small 做了基准。每个会话保持长上下文，每一轮都追加上一轮回答与约 2K token 的工具输出，因此每轮只有约 3K token 是新的；随后每轮在温度 1.0、开启推理的情况下生成 1,024 token。表中给出每个用户得到 100 tokens/s 的那个并发度下的每 GPU 输出吞吐。

| 会话上下文 | 100 tok/s/用户 时的每 GPU 输出 tok/s | 并发会话 | 前缀缓存命中率 | 接受长度 |
| --- | --- | --- | --- | --- |
| 32K | ~1,070 | ~84 | 91% | 3.3 |
| 64K | ~915 | ~72 | 95% | 3.4 |
| 128K | ~700 | ~55 | 98% | 3.5 |
| 256K | ~450 | ~37 | 99% | 3.5 |

TP4 单用户时，该模型以 3.5 的接受长度解码到约 630 tok/s。

## 准确率评测

vLLM 保持了参考实现的数值行为：每一步的数据类型相同、FP32 注意力输出与路由器、相同的 NVFP4/MXFP8 激活量化，只有归约顺序与 all-reduce 的 BF16 部分和不同。端到端，我们用 [inkling-verify](https://github.com/thinking-machines-lab/inkling-verify) 在最长 1M token 的 NIAH、MMMU-Pro 与 HLE 上验证了准确率，开启 DSpark；分数与我们不带投机解码的运行一致。

## 致谢

我们感谢 Thinking Machines 团队在 vLLM 中集成并优化 Inkling 2 Small 的密切协作。这项工作由 Aurick Qiao（Thinking Machines）与 Woosuk Kwon（Inferact）主导。
