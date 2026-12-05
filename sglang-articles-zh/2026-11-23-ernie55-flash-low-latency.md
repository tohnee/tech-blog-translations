---
title: "逼近解码极限：ERNIE 5.5 Flash 在 SGLang 上达到 1074 tokens/s"
title_en: "Toward the Decode Limit: ERNIE 5.5 Flash at 1074 tokens/s on SGLang"
author: "Baidu ERNIE Team and SGLang Team"
date: "November 23, 2026"
source: https://lmsys.org/blog/2026-11-23-ernie55-flash-low-latency/
translated: 2026-12-05
previewImg: /images/blog/ernie55-flash-low-latency/decode-progress.png
type: blog
---

# 逼近解码极限：ERNIE 5.5 Flash 在 SGLang 上达到 1074 tokens/s

> 原文：[Toward the Decode Limit: ERNIE 5.5 Flash at 1074 tokens/s on SGLang](https://lmsys.org/blog/2026-11-23-ernie55-flash-low-latency/) · LMSYS Blog · Baidu ERNIE Team and SGLang Team

我们为 SGLang 增加了对 ERNIE 5.5 Flash 的低延迟解码支持，并做了端到端优化。在 4 张 SM100 GPU 上，BS=1、55K 输入 token、1K 输出 token，我们引入低延迟 GEMM 与张量并行，集成 DSpark 投机解码，迭代调优计算-通信融合、多流执行与 PDL，并完成了 MegaLLMoE、注意力数据流重构与 One-Pass mHC 等优化。在注意力 TP4 与 MoE TP4 的最终配置下，**解码在模拟平均 DSpark 接受长度 5.5 时达到 1074 tokens/s，在 DSpark 块大小 7、模拟接受长度 7.2 时达到约 1310 tokens/s。**

![ERNIE 5.5 Flash 每合并一项优化后的解码速度](/images/blog/ernie55-flash-low-latency/decode-progress.png)

每个点显示按合并顺序、某项优化合并后的端到端解码速度，并标注若干关键优化。第一个点是朴素 DP/EP 实现，从第二个点起使用 TP4。DSpark 启用后的所有测量都使用 5.5 的模拟接受长度。

## 低延迟解码的瓶颈

LLM 解码是自回归的：每一步都依赖上一步的输出。把解码速度推向极限，通常意味着针对低并发做激进优化——每步参与的 token 极少：常规解码中为 1，即使有投机解码也仅有少量。按 roofline 模型衡量，其算术强度远低于饱和，是典型的内存受限负载。ERNIE 5.5 Flash 是使用 mHC 在层间维持多条残差流的大型稀疏 MoE 模型。在这种设定下，每一个细粒度架构细节都会增加内存流量、同步与通信开销。因此这里的解码本质上是延迟受限而非算力受限。每步时间由一条串行关键路径决定，它承载三类主要开销：受 HBM 带宽限制的权重读取；与计算量无关的调度、同步等开销；以及多 GPU 协作引入的通信延迟。计算量越小，后两类占比越大，直至主导延迟。

解码速度是每步产出的 token 数除以每步延迟，因此优化工作分为两个方向。一是减少解码步数：投机解码在一次前向内并行验证多个候选 token，以很小额外成本产出更多 token，同时提高算术强度。二是降低每步延迟：针对关键路径上的三类开销，我们把权重读取推向带宽极限、通过算子融合削减固定开销、并把通信延迟与计算重叠以隐藏之。

## 低延迟基础：并行策略、硬件利用、算子融合与 kernel 重叠

**脱离 DP/EP：更少通信、更好负载均衡。** 低延迟场景中，并行策略由关键路径延迟而非吞吐驱动。我们的分析表明：若注意力用数据并行，所有内存访问与计算都落在部分 rank 上，其余 rank 空闲等待重载者。张量并行则把计算与权重读取均匀分摊到所有 rank，代价是少量通信，既用满每张 GPU 的算力，又缩短重载 rank 的串行时间。MoE 同理。EP 需要在专家计算前后各一轮跨 GPU 交换，而每步计算量太少，藏不住等待。TP 只需归约专家输出，既降低通信量也减少同步次数；它还把每个专家均匀切分到所有 GPU，消除 EP 下不均路由造成的负载倾斜，层延迟不再由最重的 GPU 决定。

**细粒度 GEMM：让 SM 保持忙碌。** Blackwell 新的 FP8 UMMA 指令面向大矩阵设计：每条指令覆盖大矩阵块，与 TMA 结合时 tile 划分较粗。在 TP 切分下批量为 1 时矩阵维度很小，按此粒度切的 tile 无法填满所有 SM，大量算力与内存带宽闲置。我们模拟 m16n8k32 MMA 指令以更细粒度切分 tile，让更多 SM 参与；当 token 少于 8 个时再施加 swapAB，把 token 维映射到 N 维以减少填充。这使小 GEMM 相比 DeepGEMM 的 FP8 GEMM 在 TP4 解码中最高快 1.9 倍（2048×1024 GEMM、6 个 token：4.30 → 2.23 µs，两者均开启 PDL）。对路由专家，权重读取占主导，我们进一步采用 W4A8 混合精度，FP4 权重配 FP8 激活。这比 FP8 减半权重内存流量，在带宽极限下直接缩短读取时间。

**算子融合：通信与计算之间的紧凑交接。** 模型推理包含许多分散的小算子，如 Norm、RoPE 与 merge。它们计算量都很小，却各自要付 kernel 启动、读写中间激活的开销，这些开销在低延迟场景尤为突出。我们合并相邻小算子，去掉每个解码步数千次 kernel 启动与内存读写。跨 GPU 通信也折进计算：借助对称内存，通信避开集合通信库的开销，退化为相邻计算 kernel 尾部的几条远程写指令，到达由数据本身示意，无需额外同步。

**多流执行与 PDL：关键路径决定延迟。** 即便工作分布更均衡、算子已融合，推理延迟仍受关键路径上的串行 kernel 启动调度限制。因此我们把相互独立的计算派发到不同流并行执行，并限制非关键路径 kernel 可用的 SM 数量，避免它们抢占关键路径 kernel 的资源。此外，模型前向中几乎所有 kernel 都以 PDL（Programmatic Dependent Launch）启动，使相邻 kernel 的启动与拆除开销相互重叠。部分 kernel 还会提前发出不依赖前序结果的内存访问，进一步隐藏关键路径上的串行开销。

## 注意力数据流重构：让稀疏操作离开关键路径

ERNIE 5.5 Flash 的注意力使用 HCA 与 MLA-DSA 稀疏结构，并包含两个独特设计：跨头低秩后混合（VHA post-mix），让不同头的输出相互作用；以及门控注意力，用门控投影提升模型质量。VHA 引入的跨头交互也塑造了注意力后处理的计算方式。

在注意力内部，超过 80% 的 ERNIE 5.5 Flash 层使用 HCA 注意力。常规实现中，注意力依赖当前层的 query 以及 SWA 窗口与压缩器给出的 keys 与 values。我们观察到：压缩器只有在累积满一个压缩块的 token 后才产生新的压缩 keys 与 values，然而其执行链位于注意力 kernel 之前并延迟 kernel 启动；同时压缩器本身的 GPU 利用率极低。因此我们把压缩器连同依赖新压缩 KV 的那一个 KV 块上的注意力（late tile attention）从注意力主体中分离出来，用空闲 SM 在旁路流上运行。随后一个轻量的 release/acquire 信号通知主流上的 combine kernel 收集结果，避免 kernel 级同步。这把压缩器移出 HCA 层的关键路径。

![把压缩器与 late tile 移到旁路流前后的 HCA 注意力流水线](/images/blog/ernie55-flash-low-latency/hca-pipeline.png)

在这条流水线之上，我们为 TP 下每 rank 16 个头设计注意力 kernel 并折叠尾部块：keys/values 缓存块独立调度；query 的 RMSNorm 与 RoPE 融合进注意力前导，用 TMA 隐藏其成本；合并后的注意力输出直接广播到每个 rank，消除单独通信步骤。

VHA post-mix 结构在注意力输出应用逆 RoPE 之后线性混合各头。在这个顺序下，逆 RoPE 结果必须先写回 HBM 再被 post-mix 读入，这是一次无法避免的 HBM 往返。我们观察到逆 RoPE 在每个头内施加相同旋转，而 post-mix 作用在正交维度上，因此由结合律两者顺序可交换。利用这一性质，我们交换逆 RoPE 与 post-mix 的顺序，并把逆 RoPE 与输出投影的量化合并进 post-mix 阶段，避免两次 HBM 往返。加上 combine kernel 中的跨 GPU 回写，原本被通信隔开的四个后处理步骤被压缩为两个 kernel。

![交换 post-mix 与逆 RoPE 以融合注意力后处理](/images/blog/ernie55-flash-low-latency/attention-postprocess.png)

## MegaLLMoE：低延迟 MoE Megakernel

在 ERNIE 5.5 Flash 的 Multi-Router Latent MoE 层，两组 router 为每个 token 从 512 个专家中选出 10 个。路由专家在 2048 维潜在空间计算，共享专家处理 4096 维隐藏输入。小批量解码时各阶段计算量很少，kernel 启动、阶段间等待与中间读写显著抬高每步延迟。**MegaLLMoE** 把路由、专家计算与跨 GPU 归约融合成单个 CUDA kernel，使每个 rank 只需一次 kernel 启动就完成整层前向。它从三个方面攻击每步延迟：任务并行、专家负载均衡与跨 GPU 通信。

![MegaLLMoE 跨 CTA 的任务布局](/images/blog/ernie55-flash-low-latency/megallmoe.jpg)

- **按数据依赖做任务编排。** Router、Latent Down 与共享专家读取相同输入，可由不同 CTA（线程块）并行计算。Latent Down/Up 与专家计算都支持 Split-K 以提高任务并行度，部分和在线程块集群内累加。Kernel 用计数器与位图标记数据就绪，并以轻量 release/acquire 语义在阶段间高效同步。
- **权重分块与动态任务调度。** 小批量解码时活跃专家处理的 token 很少，权重读取成为主要瓶颈。模型使用 W4A8 混合精度方案（FP4 权重、FP8 激活），减少整体读取数据量。Gate 与 Up 权重交错存储，由 TMA 按整块加载并用 UMMA 相乘。8 个 CTA 一组协作处理同一专家：组内 CTA 沿输出通道并行计算该专家的投影，组间则动态调度 Up/Gate 与 Down 任务以均衡负载。
- **通信与计算重叠。** MegaLLMoE 用张量并行切分路由与共享专家的 FFN 权重，在潜在空间与隐藏空间各做一次 AllReduce。两次归约都用单轮 NVLS 组播，并通过 Lamport slot 协议检测数据就绪。第一次归约逐块传输就绪的路由专家输出，使通信与其余块的计算重叠。

## One-Pass mHC：用双线性展开打破串行依赖

ERNIE 5.5 Flash 用 mHC（Manifold-Constrained Hyper-Connections）在层间构建多条残差流：每个子层的输入由残差流加权聚合并归一化得到。聚合权重与归一化尺度都依赖全局归约，二者构成串行数据依赖，这条两遍执行链限制推理性能。小批量解码中 mHC 计算量可忽略，其性能几乎完全受串行归约链延迟限制。

内积的双线性提供了一条打破依赖的路径：把聚合结果平方范数展开为聚合权重在残差流 Gram 矩阵上的二次型。由于 Gram 矩阵只依赖输入，我们在与聚合权重同一次归约中计算它，归一化尺度随后由廉价的标量算术得出。于是两次串行归约在代数上合并为一遍，mHC 不再是瓶颈。

![One-Pass mHC 消除一次网格同步](/images/blog/ernie55-flash-low-latency/one-pass-mhc.png)

在此之上，我们把层间、mHC 与低精度量化之间的跨 GPU 通信融合进单个 kernel，归约结果通过对称内存直接写入对等内存。把残差混合矩阵投影到双随机流形的 Sinkhorn 迭代与 MoE 无数据依赖，因此调度到独立流并行执行，移出关键路径。

## DSpark 投机解码：一次前向产出多个 token

我们在 ERNIE 5.5 Flash 的后训练阶段引入 DSpark——一种并行投机解码方案。与逐 token 自回归起草的 MTP 不同，DSpark 在单次前向中并行生成整块候选，因此起草成本不随投机长度线性增长。目标模型在一次前向内验证多个 token，这移动了关键路径瓶颈；我们相应调整了注意力与 LM head 的切分以适配多 token 验证。每步时间增加不到一半，而每步产出的 token 数成倍增长。

## 性能数据与复现

我们使用 4 张 SM100 架构 GPU、CUDA 13.0、PyTorch 2.14.1 与 HALOps 0.2.0。SGLang 由 [PR #52603](https://github.com/sgl-project/sglang/pull/52603) 构建。FP4 检查点可在 [Hugging Face](https://huggingface.co/baidu/ERNIE-5.5-Flash-Preview) 与 [ModelScope](https://modelscope.cn/models/baidu/ERNIE-5.5-Flash-Preview) 获取。它内置 DSpark 草稿，因此 `--model-path` 与 `--speculative-draft-model-path` 都指向它。

启动服务并运行基准如下。设置 `SGLANG_ERNIE55_LOW_LATENCY_DECODE=1` 启用低延迟后端，另外三个环境变量模拟 5.5 的接受长度：

```
export SGLANG_ERNIE55_LOW_LATENCY_DECODE=1
export SGLANG_SIMULATE_ACC_LEN=5.5
export SGLANG_SIMULATE_ACC_GREEDY=1
export SGLANG_DSPARK_SIMULATE_FOLD=1

python -m sglang.launch_server \
  --model-path <model_path> \
  --speculative-algorithm DSPARK \
  --speculative-draft-model-path <model_path> \
  --speculative-dspark-block-size 5 \
  --tp-size 4 --quantization fp8 --bf16-gemm-backend torch \
  --max-running-requests 1 --cuda-graph-max-bs-decode 1 \
  --mem-fraction-static 0.8 --context-length 131072 \
  --trust-remote-code --port 30085
```

用 55K 输入 token 与 1K 输出 token 复现性能数据：

```
python -m sglang.benchmark.serving \
  --backend sglang-oai-chat --base-url http://127.0.0.1:30085 \
  --dataset-name random --dataset-path <ShareGPT_V3_unfiltered_cleaned_split.json> \
  --random-input-len 56320 --random-output-len 1024 --random-range-ratio 1.0 \
  --num-prompts 10 --max-concurrency 1 --warmup-requests 1 \
  --extra-request-body '{"ignore_eos": true, "temperature": 0.0, "top_p": 1.0, "seed": 42}'
```

下表给出各主要优化阶段的性能。DSpark 集成后，数据按 5.5 的模拟接受长度测量。由于优化是渐进落地的，我们记录了每个阶段的解码速度与每步时间。解码速度由基准的平均 TPOT（每输出 token 时间，不含首 token）取 1 / TPOT 得出，每步时间为 TPOT 乘以接受长度。

| **优化** | **每步时间（毫秒）** | **解码速度（tokens/s）** |
| --- | --- | --- |
| 朴素 DP/EP 实现 | 9.80 | 102 |
| 低延迟后端 / TP | 7.52 | 133 |
| DSpark 投机解码 | 10.5 | 524 |
| 通信-计算融合 / 多流 / PDL | 7.27 | 757 |
| One-Pass mHC / 量化融合 | 6.58 | 836 |
| 注意力数据流重构 / 多流管理 | 5.80 | 948 |
| MegaLLMoE | 5.12 | **1074** |

在 DSpark 块大小 7（`--speculative-dspark-block-size 7`）与 7.2 的模拟接受长度（`SGLANG_SIMULATE_ACC_LEN=7.2`）下，每步时间升到 5.50 毫秒，但每步产出更多 token，解码达到约 1310 tokens/s。

本工作的一部分借助 AI RSI 完成。ERNIE Evolve 贡献了许多宝贵的优化思路与实践，AI RSI 的能力与创造力正在重塑我们的研发方式。本文的核心 kernel——包括低延迟 GEMM、MegaLLMoE 融合算子与 One-Pass mHC——已在 [HALOps 仓库](https://www.github.com/paddlepaddle/halops)开源，该仓库还包含我们更多面向高效 LLM 推理的高性能工作。欢迎讨论与贡献。

## 致谢

我们感谢 SGLang 社区提供高性能开源推理框架；本文的投机解码、CUDA Graph 与基准测试工作流都直接构建在 SGLang 之上。我们感谢 DeepSeek 开源 FlashMLA 与 DeepGEMM，为我们的注意力与 GEMM 优化提供了起点与基线。我们感谢 Triton 团队，其 Gluon 让我们能在 Blackwell 上快速编写并迭代通信融合 kernel。我们感谢 NVIDIA 提供 Blackwell 平台与 CUDA 生态；PDL 等特性支撑了本文许多重叠优化。
