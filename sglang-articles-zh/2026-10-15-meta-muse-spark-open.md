---
title: "SGLang 与 Miles 为 Muse Spark Open 提供 Day‑0 支持"
title_en: "SGLang and Miles Add Day‑0 Support for Muse Spark Open"
author: "SGLang Team"
date: "October 15, 2026"
source: https://lmsys.org/blog/2026-10-15-meta-muse-spark-open/
translated: 2026-12-22
previewImg: /images/blog/meta-muse-spark-open/muse-spark-architecture.svg
type: blog
---

# SGLang 与 Miles 为 Muse Spark Open 提供 Day‑0 支持

> 原文：[SGLang and Miles Add Day‑0 Support for Muse Spark Open](https://lmsys.org/blog/2026-10-15-meta-muse-spark-open/) · LMSYS Blog · SGLang Team

SGLang 团队 2026 年 10 月 15 日

本页目录

- [亮点](#亮点)
- [Muse Spark Open 架构](#muse-spark-open-架构)
- [GQA 与滑窗注意力](#gqa-与滑窗注意力)
- [文本、音频、图像与视频](#文本音频图像与视频)
- [带池化器、反池化器与逐专家归一化的 MoE](#带池化器反池化器与逐专家归一化的-moe)
- [特性支持](#特性支持)
- [运行时优化](#运行时优化)
- [内核优化](#内核优化)
- [性能结果](#性能结果)
- [OpenHands 智能体编码扫描](#openhands-智能体编码扫描)
- [AgentX 智能体编码扫描](#agentx-智能体编码扫描)
- [多平台支持](#多平台支持)
- [AMD 支持](#amd-支持)
- [Intel Xeon 平台支持](#intel-xeon-平台支持)
- [TPU 支持](#tpu-支持)
- [强化学习](#强化学习)
- [可训练的 Muse Spark Open 后端](#可训练的-muse-spark-open-后端)
- [token 一致的多轮 rollout](#token-一致的多轮-rollout)
- [训练结果](#训练结果)
- [致谢](#致谢)
- [附录](#附录)
- [复现](#复现)
- [AgentX 复现](#agentx-复现)

## 亮点

- **模型：** Muse Spark Open 是一个开放权重的多模态专家混合（MoE）模型。它使用一个 **816B 参数的文本 Transformer 主干**，每个 token 约激活 **420 亿个参数**。它接受**文本、图像、视频和音频输入**，并支持 **1M token 的上下文窗口**。checkpoint 提供 **NVFP4 和 BF16** 两种版本。
- **性能：** 在使用 NVFP4 checkpoint、运行于 **8 张 NVIDIA B300 GPU** 上的 [OpenHands 多轮智能体编码回放](#openhands-智能体编码扫描)中，SGLang 达到 **并发 1 时每 GPU 14.8K 总 tokens/sec、每用户 543 tokens/sec（p50）**，以及 **并发 128 时每 GPU 80.3K 总 tokens/sec、每用户 61 tokens/sec（p50）**。
- **硬件：** 目标部署平台包括 NVIDIA Blackwell GPU（**GB300、B300、GB200、B200**）、**NVIDIA H200**、**AMD MI350X、MI355X**，以及 **配备 P-core 的 Intel® Xeon® 6**。
- **特性：** 用于加速预填充的 **序列并行 + NVFP4 MegaMoE**、**多模态预处理优化**，以及用于提升交互性的 **DFlash V2 投机解码**。

## Muse Spark Open 架构

Muse Spark Open 将稀疏的语言解码器与视觉编码器和音频编码器结合在一起，把多模态输入纳入一条共享的 token 生成流水线。

![Muse Spark Open 将文本、图像/视频和音频输入映射到一个采用 GQA 与滑窗/全局注意力的共享解码器；其 MoE 块对全宽度的输入进行路由，同时对专家特征做池化，在加权求和之前对每个专家输出做归一化，并用反池化器恢复模型宽度。](/images/blog/meta-muse-spark-open/muse-spark-architecture.svg)

*多模态编码器为一个共享的语言解码器提供输入。展开的 MoE 块展示了聚合之前的特征宽度压缩与逐专家归一化。*

### GQA 与滑窗注意力

为了实现 1M token 的上下文窗口，Muse Spark Open 将**分组查询注意力**（grouped-query attention, GQA）与**滑窗注意力与全局注意力的混合**结合起来。GQA 在若干组查询头之间共享 key/value 头，从而减小 KV 缓存占用。滑窗层只关注一段有界的近期上下文，而周期性出现的全局层则保留对完整序列的访问。这在局部注意力效率与长程信息流动之间取得了平衡，而无需每一层都维持全上下文注意力。

### 文本、音频、图像与视频

Muse Spark Open 将**文本、音频、图像和视频作为输入**交给其语言解码器处理。图像与视频帧共用一个 NaViT 视觉编码器，而波形音频则经过一个专门的音频编码器。它们的输出被投影到解码器的隐藏维度，并与文本嵌入并排放置，使语言模型能够生成立足于多种模态的回复。

### 带池化器、反池化器与逐专家归一化的 MoE

MoE 块用学习得到的**池化器（pooler）与反池化器（unpooler）投影**包住其被路由到的 SwiGLU 专家。池化器把每个 token 的隐藏向量从模型宽度压缩到更小的专家宽度；反池化器则在专家聚合之后恢复模型宽度。这些投影改变特征宽度，但保持 token 数量不变。路由器基于全宽度表示选择专家，池化后的专家输入在专家执行之前会被归一化。

一个关键细节是**逐专家 RMSNorm**：每个被选中专家的输出会在与其路由权重相乘、再与其他专家求和**之前**被归一化。得到的组合向量随后被反池化。这个顺序很重要，因为若对组合后的输出做归一化，就会改变模型的计算。

## 特性支持

### 运行时优化

#### 序列并行

序列并行（SP）沿 token 维度把激活值切分到各个张量并行（TP）rank 上，使每个 rank 只对序列中属于自己的部分执行 token 局部操作。我们把 [Korthikanti 等人，*Reducing Activation Recomputation in Large Transformer Models*](https://arxiv.org/abs/2205.05198) 中描述的方法适配到 Muse Spark Open 的预填充上。

这一点很重要，因为仅靠张量并行时，Muse Spark Open 的池化器、反池化器和边界层归一化在每个 rank 上都要处理同一个完整的 token 批。有了 SP，`P` 个 rank 中的每一个在这些区域只需处理约 `S/P` 个 token，同时保留每个 token 完整的隐藏向量。这样就把投影和归一化的工作分摊到各个 rank 上，并减少了长提示词预填充期间冗余的激活值存储。

在注意力输出处，**reduce-scatter** 生成 token 分片。归一化、路由和池化在这些分片上局部进行。随后 **NVFP4 MegaMoE** 通过其集成的 all-to-all 分发（dispatch）与合并（combine）把序列并行与专家并行衔接起来：分发把每个 token 发送到持有其被选中专家的 rank 上；专家计算各自的输出，并**在路由加权之前应用逐专家 RMSNorm**；合并把完整的加权结果返回到该 token 原本的 rank。反池化以及随后的归一化/残差运算保持按序列分片的状态，直到**为下一个 QKV 投影供数的 all-gather**。

![四个 TP/EP rank 各自持有 token 分片，把它们分发给 NVFP4 MegaMoE 的专家所属 rank，并在局部反池化之前把归一化后的专家输出合并回原来的 rank。](/images/blog/meta-muse-spark-open/muse-spark-sequence-parallel.svg)

我们在 4 张 GB300 GPU 上测量了三种配置，使用 NVFP4 目标模型、DFlash V2 草稿模型、TP4/EP4 拓扑、FP8 KV 缓存和 16K 的预填充分块。在每个测量点上，我们发送 8 个请求组，每组包含 8 个请求，标称输入 80K token、输出 20 token。同一组内的请求共享一个 73,360 token 的生成式前缀；不同组使用各自独立生成的前缀。客户端最大并发从 1 变化到 64。

![在 4 张 GB300 GPU 上使用 DFlash V2，TP4、带预填充 SP 的 TP4，以及带预填充 SP 与 MegaMoE 的 TP4 三种配置在最大并发 1 到 64 下的 p90 TTFT。](/images/blog/meta-muse-spark-open/sequence-parallel-p90-ttft.svg)

在这次扫描中，与 TP4 相比，SP + MegaMoE 在全部七个并发级别上都把 p90 TTFT 降低了 28.3–41.9%。在并发 64 时，p90 TTFT 从 29.03 s 降到 19.47 s，降幅 32.9%。

#### 多模态优化

Muse Spark Open 的多模态流水线在 CPU 上用 Rust 或 Pillow 做尺寸缩放来预处理图像和视频帧，随后使用 SGLang 优化过的注意力后端进行视觉编码。当相同的图像在不同对话轮次中出现时，会复用缓存的结果，避免重复计算。

SGLang 为 Muse Spark Open 支持独立的编码器、预填充与解码 worker（[EPD 分离](https://docs.sglang.io/docs/advanced_features/epd_disaggregation)）。编码器处理图像和视频，然后把得到的特征传给预填充 worker。解码 worker 接收 KV 缓存并生成回复。把这些阶段分开，使部署可以按照负载为媒体处理、提示词处理和生成分配资源。

#### 使用 DFlash V2 的投机解码

SGLang 支持使用 DFlash V2 为 Muse Spark Open 进行投机解码，它建立在 [DFlash 的并行起草架构](https://lmsys.org/blog/2026-06-15-next-generation-speculative-decoding-dflash-v2/) 之上。一个独立的草稿模型利用来自 Muse Spark Open 的隐藏状态填充自己的 KV 缓存，然后在一次前向传播中提出一段未来 token。它共享目标模型的 token 嵌入和 LM head，Muse Spark Open 用一次前向传播验证提出的 token 块，使多个被接受的 token 可以一起推进。

DFlash V2 增加了动态卷积，用来在草稿块内的相邻位置之间混合信息，还增加了一个轻量级的候选选择器，用于考虑被提出 token 之间的依赖关系。SGLang 把起草和候选选择集成到同一个 CUDA 图（CUDA Graph）中，并支持重叠调度，以减少 GPU 操作之间 CPU 调度的开销。通过 `--speculative-algorithm DFLASH` 并搭配兼容的 Muse Spark Open DFlash V2 checkpoint 即可使用这条路径。

对于经过采样的 DFlash V2 提议，SGLang 还支持[块验证（block verification）](https://arxiv.org/abs/2403.10444)，通过 `--speculative-use-block-verification` 启用。它同时利用目标模型和草稿模型的概率对草稿前缀进行联合评估，因此可比逐 token 验证接受更长的前缀。验证器保留最长的被接受前缀，并在部分接受之后采样一个纠正 token，或在完全接受之后采样一个目标模型的奖励 token（bonus token），从而保持目标采样分布不变。

#### 兼容性

为了提升真实推理服务场景下的性能，我们还让 Muse Spark Open 支持以下 SGLang 推理服务特性：

- **[预填充/解码分离（PD 分离）](https://docs.sglang.io/docs/advanced_features/pd_disaggregation)：** 把预填充 worker 与解码 worker 分开并在二者之间传输 KV 状态，可以减少两个阶段之间的相互干扰，有助于满足首 token 延迟（TTFT）和每 token 生成时间（TPOT）的服务等级目标（SLO）。
- **[HiCache](https://docs.sglang.io/docs/advanced_features/hicache)：** GPU/主机两级 KV 缓存层次结构通过更高的前缀缓存命中率提升推理服务性能，并复用缓存的全注意力状态与滑窗状态以避免重复的预填充计算。
- **[可中断 CUDA 图（Breakable CUDA graphs）](https://docs.sglang.io/docs/advanced_features/breakable_cuda_graph)：** 被捕获的预填充计算在 eager 注意力调用的前后重放，在减少 CPU 启动开销的同时保留了注意力边界处的灵活性。

### 内核优化

我们减少了内核启动次数和内存流量，替换了 BF16 专家循环，把在每个 GPU 上都重复执行的投影分散到各 GPU 上，并让相互独立的工作重叠执行。图中展示了这些改动在 TP4/EP4、8K 输入 token、1K 输出 token 且不使用投机解码时的累积效果。

- **融合逐元素运算链。** 我们把 FFN 之后的归一化、带门控的残差加法和注意力之前的归一化合并成一个内核。Q/K 归一化直接按行跨度读取融合后的 QKV 张量，避免了布局拷贝，同时把查询缩放折叠进注意力的 softmax 缩放系数中。
- **分两步替换 BF16 专家循环。** 第 0 层和第 61 层使用 BF16 专家权重。我们先把 64 个本地专家批成一组分组 GEMM，把主要的中间结果限制在 64 MiB 以内。随后我们改用 FlashInfer 的 `trtllm_bf16_routed_moe`，只计算被路由到的专家的工作，并在加载时把专家后归一化绑定到 finalize 操作上。
- **融合归一化并去掉路由中的格式转换。** CUDA 边界内核让每一行在两次 RMS 归约期间都留在寄存器中。专家前的归一化被折叠进 NVFP4 量化，复用量化器的行访问，避免了单独的一遍读写。路由还会直接以专家内核所消费的格式输出打包好的 ID 和权重。
- **融合 RoPE 与 KV 缓存更新。** Q/K 归一化同时应用 RoPE 并写入解码 KV 缓存，去掉了独立的内核和重复的内存遍历。
- **把路由和归一化/门控移到 CUDA。** CUDA 内核处理 top-k 路由，并把逐头归一化与门控结合起来，其中包括一个快速求倒数的实现。这一步还使得可以共用一条图流。Verify-KV 融合对投机验证路径有好处；在这个不使用投机的基准中它并不生效。
- **在行内并行化 RMS 归一化。** 一个 CTA 簇通过分布式共享内存进行协作，比每行一个 CTA 暴露出更多并行性。
- **先对反池化器分片，再对池化器分片。** 这些投影原本在每个张量并行 rank 上都重复完整的矩阵计算。现在二者都使用 BF16 分发器计算输出的一个切片，随后通过 all-gather 拼装出完整结果。我们对池化器分片使用了 TGV，这让最终配置在双流重叠下有所改进。
- **重叠独立的 MoE 工作。** 路由器 GEMM 和 top-k 选择可以独立于池化器和激活准备过程运行。我们把路由放在一条侧流上，并在专家执行之前立即把两条分支汇合。
- **调优 BF16 投影的分发。** 我们为解码期间出现的小 token 数和矩阵形状选择了经过调优的 GEMM 实现。Warp split-K 内核通过把归约维度切分到多个 warp 上来加速投影。
- **更早启动有依赖关系的内核。** 我们针对小内核调优 PDL，把启动触发点移到其最后一次输入加载之后。

![在 BS1、TP4/EP4、8K 输入 token 和 1K 输出 token、不使用投机解码的条件下的累积内核优化](/images/blog/meta-muse-spark-open/kernel-optimizations.svg)

#### MegaMoE 的功能与优化

DeepGEMM 的 MegaMoE 把分发、两个专家 GEMM、激活和合并融合成一个持久化内核。跨 rank 传输使用对称内存，使通信可以与计算重叠，而无需单独的 all-to-all 启动。

支持 Muse Spark Open 需要 60 层使用 NVFP4 的专家权重和激活值、两层使用 BF16 专家，以及在路由加权求和之前做逐专家 RMS 归一化。MegaMoE 还必须读取 TensorRT-LLM 常驻的权重布局，以便两种后端可以共享权重。

##### 作为第三种 MMA 类型的 NVFP4

NVFP4 路径在 `fp8xfp4` 和 `mxfp4xmxfp4` 之外增加了 `nvfp4xnvfp4`。它保留稠密的 FP4 操作数，但使用每 16 个元素一个的 UE4M3 块缩放系数，而不是 MXFP4 每 32 个元素一个的 UE8M0 缩放系数。逐 token 的 FP32 输入缩放系数会应用到第一个 GEMM 的累加器上，分发前则支持从 BF16 到 NVFP4 的量化。

此外，作为这次扩展的一部分，我们重构了这个类。现在 MMA 类型在对称缓冲区分配时就是显式的，并贯穿整个执行路径，使格式选择更容易理解。

##### 融合的专家后归一化

每个专家的输出都必须在应用其路由权重之前进行归一化。由于第二个 GEMM 把一个隐藏行分散到多个 CTA 上，其 epilogue 无法独立计算出整行的 RMS。因此归一化在合并阶段进行，即在 NVLink Barrier 之后、对端写入已可见之时。

**专家后归一化的部分和：** 为了避免仅仅为了在合并阶段计算 RMS 而重新读取完整的专家输出行，每个第二个 GEMM 的 tile 都从它已经持有在寄存器中的 BF16 值累加出一个平方和的部分结果。这些部分结果会在 token 的源 rank 上以原子方式累加；随后合并阶段对每个被选中的专家只需读取一个标量。

![专家后归一化](/images/blog/meta-muse-spark-open/post-expert-norm.svg)

##### 读取 TensorRT-LLM 的权重

共享 TensorRT-LLM 的常驻缓冲区可以避免权重和缩放因子的重复，同时保留了在解码时使用其 MoE 内核的选择。每种布局都需要不同的处理方式：

- **NVFP4 权重**：第一个 GEMM 的 `row ^ 8` 重排会在每个 16 行的组内交换 gate 半部分和 up 半部分。MegaMoE 按存储原样加载 tile，并在 SwiGLU epilogue 中选择对应的寄存器槽位，用一次加载取代了原先每个 K 原子要做十六次小 TMA 加载的朴素做法。第二个 GEMM 的行置换由其 tensor-map 描述符处理。
- **NVFP4 块缩放系数：** 一个 3D tensor map 直接读取第一个 GEMM 的缩放系数；一个 5D map 还会撤销第二个 GEMM 的组内置换。调整共享内存的源偏移量，以保留现有的 `UTCCP 4×32` 转置。
- **BF16 权重：** TensorRT-LLM 使用 `BlockMajorK` 存储，物理形状为 [E, K/64, N, 64]。一个 5D tensor map 处理第一个 GEMM 的分组反转，每个 32 行的块只需一次 TMA 加载，而 SwiGLU 则吸收了剩余的 gate/up 交换。第二个 GEMM 使用 4D map。

![MegaMoE 读取 TRT-LLM 布局](/images/blog/meta-muse-spark-open/megamoe-layouts.svg)

*TRT-LLM 与 MegaMoE 的权重和缩放系数布局。TMA 寻址和 SwiGLU 寄存器选择让两种布局得以对齐，而无需复制常驻缓冲区。*

##### NVFP4 重新量化的倒数表

在两个 GEMM 之间，SwiGLU 的输出会被重新量化为 NVFP4。此前，每个 16 元素的组都用 `__frcp_rn` 来计算块缩放系数的倒数。`__frcp_rn` 并不便宜：它遵循 IEEE 就近舍入，因此需要一个 MUFU 种子值、一条 Newton 精化链，再加上特殊情形处理。由于缩放系数字节只有 256 种取值，共享内存中的一张 256 项 FP32 表可以用一次查表取代重复的转换和倒数计算。在一个独立的 B300 微基准中，这块共享内存表把缩放系数到倒数的计算在分散访问下加速了约 2.9×，在 warp 一致访问下加速了 4.8×。

## 性能结果

### OpenHands 智能体编码扫描

我们使用 OpenHands 多轮智能体编码负载，在 8 张 B300 GPU 上以 TP8/EP8 收集了 Muse Spark Open NVFP4 的性能结果。每段对话以一个约 74K token 的提示词开始，每轮输出约 220 个 token，共 13 轮。后续各轮复用前缀，总缓存命中率约为 92%。我们把并发从 1 到 128 段对话进行扫描，并绘制每 GPU token 吞吐量（tok/s/GPU）随 p50 交互性（tok/s/user）的变化曲线。

![在 8 张 B300 GPU 上使用 DFlash v2 时，Muse Spark NVFP4 的每 GPU 吞吐量与 p50 交互性的关系。](/images/blog/meta-muse-spark-open/openhands-b300-throughput.svg)

### AgentX 智能体编码扫描

我们使用 [AgentX](https://github.com/SemiAnalysisAI/agentx-harness)——SemiAnalysis 出品的、用于回放录制的多轮智能体编码 trace 的回放器——在 8 张 B300 GPU 上以 TP8/EP8 收集了 Muse Spark Open NVFP4 的性能结果。AgentX 复现了真实编码智能体会话的提示词大小、前缀共享、子智能体扇出和轮间时序，因此这些结果反映的是"真实的智能体负载"。同一会话中的请求共享一个长前缀，因此 96.9% 到 98.0% 的输入 token 命中前缀缓存。我们把并发从 1 到 48 个会话进行扫描，并绘制每 GPU token 吞吐量（tok/s/GPU）随 p90 交互性（tok/s/user）的变化曲线。在并发 48 时，吞吐量达到 34,509 tok/s/GPU，对应 73.0 tok/s/user；单个会话以 457.8 tok/s/user 运行。

![在 8 张 B300 GPU 上使用 AgentX 时，Muse Spark NVFP4 的每 GPU 总吞吐量与 p90 交互性的关系。](/images/blog/meta-muse-spark-open/agentx-throughput-interactivity.svg)

## 多平台支持

### AMD 支持

#### Day-0 支持

- **平台：** MI350X、MI355X Instinct GPU
- **Meta 的两个模型 ckpt 均受支持：** `meta-models/Muse-Spark-Open-816B-A42B`（BF16）和 `meta-models/Muse-Spark-Open-816B-A42B-NVFP4`。
- **支持 AMD/Quark aot 量化的 MXFP4 模型：** `amd/Muse-Spark-Open-816B-A42B-Quark-MXFP4`——由 Meta NVFP4 模型逐项对应（apple-to-apple）量化而来的 MXFP4 模型。
- **注意力内核**：解码使用 aiter unified-attention 3D，并配合 page-16 的 CK batch-prefill。
- **FlyDSL MoE：** 专家 GEMM 加上一个在同一内核中完成 unpermute、逐专家 RMSNorm 和加权求和的 finalize。
- 解码路径上的**内核融合**：跨层 FFN 边界、融合的 Q/K RMSNorm、split-K 路由器 GEMV、用于池化器/反池化器的 aiter 调优 GEMM。
- **预填充优化：** 用一个 LDS 内核替换了基于 atomic-add 的专家排序。
- **aiter 补丁**（必需）：page-scatter VM 故障修复、unified-attention 3D，以及 FlyDSL 的 Muse MoE 内核。`docker/muse_spark/muse-spark-rocm.Dockerfile` 会在 aiter 内核预构建之前应用这些补丁，因此由它构建的镜像无需在运行时打补丁。只有在由普通 ROCm 镜像构建的容器中，才使用 `3rdparty/amd/muse_spark/apply_aiter_patches.sh`。

#### Day-0 性能（MI355X | MI350X）

`amd/Muse-Spark-Open-816B-A42B-Quark-MXFP4`，8 张 MI355X，TP8/EP8，IL8192/OL1024，random range ratio 0.8，每个点测量 4 个请求，开启基数树缓存（**带预热运行**）。

**triton attn + triton moe**（基线）：

| 并发 | 平均 ITL (ms) | 平均 TPOT (ms) | 总吞吐量 (tok/s) |
| --- | --- | --- | --- |
| 4 | 14.55 | 14.55 | 2,384.71 |
| 8 | 15.43 | 15.42 | 4,317.23 |
| 16 | 17.84 | 17.84 | 7,460.37 |
| 32 | 22.14 | 22.13 | 12,396.21 |

**aiter attn + flydsl moe**：

| 并发 | 平均 ITL (ms) | 平均 TPOT (ms) | 总吞吐量 (tok/s) |
| --- | --- | --- | --- |
| 4 | 12.29 | 12.29 | 2,812.75 |
| 8 | 13.88 | 13.87 | 4,777.36 |
| 16 | 16.04 | 16.03 | 8,311.38 |
| 32 | 19.76 | 19.75 | 13,880.93 |

**aiter attn + flydsl moe + DFlash V2**（真实接受率；ITL 按每个验证步骤计）：

| 并发 | 平均 ITL (ms) | 平均 TPOT (ms) | 总吞吐量 (tok/s) |
| --- | --- | --- | --- |
| 4 | 22.16 | 7.19 | 4,544.71 |
| 8 | 27.11 | 8.46 | 7,542.14 |
| 16 | 32.42 | 10.62 | 12,056.10 |
| 32 | 45.42 | 15.11 | 17,081.46 |

#### 准确率

| 基准 | MXFP4 (TP4) | MXFP4 (TP8) | NVFP4 Requant (TP4) | BF16 (TP8) | NVFP4 参考值 (GB300) |
| --- | --- | --- | --- | --- | --- |
| GSM8K | 97.42% | 97.57% | 97.95% | 97.73% | 97.80% |
| AIME26 (30×8) | pass@1 95.83%, pass@8 100% | pass@1 95.83%, pass@8 100% | pass@1 95.42%, pass@8 100% | pass@1 95.83%, pass@8 100% | pass@1 95.83%, pass@8 100% |
| GPQA Diamond | 89.90% | 89.90% | 88.38% | 88.89% | 90.04% |
| MindCube tinybench | 81.33% | 80.19% | 81.24% | 82.86% | 81.62% |
| Video-MME short | 89.67% | 88.89% | 89.11% | 88.78% | 89.78% |

参考值的来源：GPQA Diamond 和 Video-MME 来自模型卡，MindCube 来自已发表的 SGLang 测试结果，GSM8K 来自验收门槛。MindCube 使用了 SGLang 的测试配置：`ff_rsn`、`reasoning_effort=high`、300k token 预算。一段 24 kHz 的波形通过 `input_audio` 和 `audio_url` 两种方式都被正确转写，而无音频的对照组也正确地予以拒绝。

所有模态均已确认可用：文本、图像、视频、音频和长上下文。

#### 服务端脚本

```
export SGLANG_USE_AITER=1
export SGLANG_USE_AITER_UNIFIED_ATTN=1
export MUSE_MOE_BACKEND=flydsl

# BF16 model:  meta-models/Muse-Spark-Open-816B-A42B
# MXFP4 model: amd/Muse-Spark-Open-816B-A42B-Quark-MXFP4
python3 -m sglang.launch_server \
  --model-path {MODEL_PATH} \
  --tp-size 8 --ep-size 8 \
  --attention-backend aiter --page-size 16 \
  --kv-cache-dtype fp8_e4m3 \
  --mem-fraction-static 0.85 \
  --max-running-requests 128 \
  --speculative-algorithm DFLASH \
  --speculative-draft-model-path RadixArk/Muse-Spark-Open-DFlash2 \
  --speculative-draft-attention-backend triton \
  --speculative-num-draft-tokens 8 \
  --reasoning-parser muse --tool-call-parser muse \
  --host 0.0.0.0 --port {PORT}

# NVFP4 model: meta-models/Muse-Spark-Open-816B-A42B-NVFP4
python3 -m sglang.launch_server \
  --model-path {MODEL_PATH} \
  --quantization quark_mxfp4 \
  --tp-size 4 --ep-size 4 \
  --attention-backend aiter --page-size 16 \
  --kv-cache-dtype fp8_e4m3 \
  --mem-fraction-static 0.85 \
  --max-running-requests 128 \
  --speculative-algorithm DFLASH \
  --speculative-draft-model-path RadixArk/Muse-Spark-Open-DFlash2 \
  --speculative-draft-attention-backend triton \
  --speculative-num-draft-tokens 8 \
  --reasoning-parser muse --tool-call-parser muse \
  --host 0.0.0.0 --port {PORT}
```

### Intel Xeon 平台支持

SGLang 在 Intel® Xeon® CPU 平台上支持高效的 INT4 仅权重量化（Weight-Only Quantization, WOQ）推理，在借助 Intel® Advanced Matrix Extensions（Intel® AMX）加速 AI 计算的同时，显著降低了模型内存需求。为了在不损害模型质量的前提下最大化效率，Intel 使用 [Intel AutoRound 量化算法](https://github.com/intel/auto-round) 直接从 Muse Spark Open 的原始 BF16 checkpoint 生成了 INT4 变体，该算法在 SGLang 中已得到良好支持。

为了充分发挥 Muse Spark Open INT4 推理的优势，SGLang CPU 在注意力（滑窗）、BF16 GEMM 和 INT4 WOQ FusedMoE 计算中利用了 Intel AMX 加速。此外，针对其他一些组件的融合优化——包括所有归一化、RoPE、MoE 路由和 finalize 操作等——进一步提升了吞吐量并降低了推理开销。

鉴于 Muse Spark Open 模型的规模，SGLang CPU 为 Intel Xeon 平台上的离线推理提供了一条切实可行的部署路径，尤其是在配备 P-core 的 Intel® Xeon® 6 上。借助 Intel Xeon 平台可用的大内存容量，各机构可以高效地运行私有离线推理，并在现有数据中心基础设施上扩展部署。

### TPU 支持

我们首次通过 SGLang-TorchTPU——一个用于在 TPU 上对 LLM、VLM 和扩散模型进行推理的原生 PyTorch 后端——为一个开放权重模型带来 day-0 的 TPU 支持。它把 TPU 加速与 SGLang 的 RadixAttention、HiCache 等特性结合起来，为智能体负载提供高性价比、可用于生产环境的推理服务。

Muse Spark Open 的 TPU 配方（recipe）以及 SGLang-TorchTPU 的使用权限即将开放。请通过这份 [Google 表单](https://docs.google.com/forms/d/e/1FAIpQLSe2Y8hzyU3KGB2StA-0huulrVsq79A0tSxcBQwjj8vlhLhYuQ/viewform?usp=publish-editor) 注册，以获取最新动态。

## 强化学习

### 可训练的 Muse Spark Open 后端

Miles 通过 Megatron-Core 为 Muse Spark Open 提供分布式训练支持，覆盖该模型的压缩 MoE、归一化和残差门控。每个专家的输出独立归一化，然后在 FP32 中以路由加权和的形式合并。训练后端保持了这一计算顺序和这些精度边界，并支持用于全参数更新的反向传播。

Muse Spark Open 复用了 Miles 现有的 Muon 和 Adam 支持来进行全参数 RL。Miles 的分布式 Muon 和 Adam 实现支持分块的 GPU 更新，以及把优化器状态卸载到 CPU 或 NVMe，以管理大模型的 CPU 内存占用。

### token 一致的多轮 rollout

多轮 RL 必须保留模型实际采样得到的 token 序列。当工具结果或后续消息被追加时，重新渲染聊天模板可能会改变已有的前缀，导致训练序列偏离原始轨迹。我们把 Muse Spark Open 与 TITO 集成，并修复了一处会追溯改变早先某条消息结束标记的模板行为。

### 训练结果

我们在 DAPO-Math-17K 上使用 GRPO，在 64 张 H200 GPU 和 32 张 NVIDIA B300 GPU 上训练了完整的 Muse Spark Open 语言模型，使用 CPU 卸载的 Muon 或 Adam，优化器状态流式写入磁盘。每一步为 32 个提示词各采样 16 个回复，一批共 512 个回复，回复长度上限为 4,096 个 token，推理努力程度为 `xhigh`。在 H200 和 B300 上 rollout 均使用 BF16 checkpoint。rollout 路由回放（rollout routing replay, R3）在训练中复用 rollout 时的专家路由，大幅降低了训练与 rollout 之间的对数概率差异：启用 R3 的各次运行中为 0.0044–0.0071，而未启用的那次运行中为 0.015–0.020。每次权重同步之后，所有 rollout 引擎都持有逐位相同的权重。

![两次 Muon 运行和两次 Adam 运行，其中一次在 B300 上：未平滑的训练奖励、训练–rollout KL 以及绝对对数概率差异。图例标明了各自的 GPU 类型、训练拓扑以及是否启用 rollout 路由回放。](/images/blog/meta-muse-spark-open/muse-spark-rl-main.svg)

*在 DAPO-Math-17K 上进行全语言模型 RL：训练奖励、训练–rollout KL 以及 token 对数概率的平均绝对差异。所有曲线均为未平滑的逐步原始值。*

我们还用同样的 Adam 设置和 `medium` 推理努力程度，在冻结 ViT 的情况下训练了一个视觉语言任务 Geometry3K。经过 30 次更新，测试准确率从 88.2% 上升到 94.9%。

![冻结 ViT 的 Geometry3K RL：第 0、5、…、30 次更新后的测试准确率，以及逐步的训练–rollout KL 和绝对对数概率差异。](/images/blog/meta-muse-spark-open/muse-spark-rl-vlm.svg)

*冻结 ViT 的 Geometry3K RL：每五次更新测一次的测试准确率（601 道题，每题采样四次），以及未平滑的逐步训练–rollout KL 和 token 对数概率平均绝对差异。*

## 致谢

这项工作是 SGLang 社区与 Meta、AMD、Nvidia 和 Intel 的协作成果。

SGLang 社区：Baizhou Zhang, Chunan Zeng, Jimmy Shong, Mao Cheng, Jiajun Li, Yuhao Yang, Alex Nails, Zijie Xia, Liangsheng Yin, Ziang Li

Meta: Sidhartha Reddy Potu, Clement Anthonioz Blanc, Ethan Che, Beto de Paola, Varun Vontimitta

AMD: Thomas Wang, Zijie Chen, Jacky Cheng, Wun-guo Huang, Hai Xiao

Nvidia: Wookje Han, Andrew Briand, Anik Afibuzzaman

Intel: Guobing Chen, Jianan Gu, Fan Zhao

## 附录

### 复现

OpenHands 扫描背后的脚本位于公开的 `bench-openhands-b300-sweep` 分支的 [`benchmark/muse_spark_openhands`](https://github.com/sgl-project/sglang/tree/bench-openhands-b300-sweep/benchmark/muse_spark_openhands) 目录中。请用公开的 `muse-spark` 分支中的 `docker/muse_spark` Dockerfile 构建推理服务镜像，然后运行该脚本以安装客户端、构建数据集，并在一台 8 x B300 节点上把并发从 128 逐级降到 1 进行测试。

服务端是该分支的 SGLang。客户端是 commit 为 `acd09b44` 的 [evalscope](https://github.com/modelscope/evalscope)，使用其 `swe_smith` 多轮插件。

该负载是一个 OpenHands 多轮智能体回放，由 `nebius/SWE-rebench-openhands-trajectories` 构建并用 `nvidia/OpenScienceReasoning-2` 的文本填充：每段对话 13 轮，第一轮 74,160 个 token，之后每轮 753 个 token（每个请求约 80k 提示词 token），每轮输出 220 个 token，总前缀缓存命中率约为 92%。DFlash 的接受长度通过 `SGLANG_SIMULATE_ACC_LEN` 固定为 4.5，因此解码开销反映的是这一接受长度，而不是草稿模型实测的质量。

服务端启动命令如下，其中 `<cc>` 设为该梯级的并发数：

```
export SGLANG_SIMULATE_ACC_LEN=4.5 SGLANG_SIMULATE_ACC_METHOD=match-expected SGLANG_SIMULATE_ACC_TOKEN_MODE=real-draft-token
export SGLANG_TIMEOUT_KEEP_ALIVE=600 SPT_NOENV=1
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 PYTHONNOUSERSITE=1 TZ=UTC
export SGLANG_ALLOW_OVERWRITE_LONGER_CONTEXT_LEN=1 SGLANG_OPT_DEEPGEMM_MEGA_MOE_NUM_MAX_TOKENS_PER_RANK=8192

# concurrency 16 and above: HiCache 160 GB per rank
python3 -m sglang.launch_server \
    --model-path meta-models/Muse-Spark-Open-816B-A42B-NVFP4 \
    --served-model-name meta-models/Muse-Spark-Open-816B-A42B-NVFP4 \
    --quantization modelopt_fp4 \
    --moe-runner-backend flashinfer_trtllm \
    --tp-size 8 \
    --ep-size 8 \
    --attention-backend trtllm_mha \
    --kv-cache-dtype fp8_e4m3 \
    --page-size 128 \
    --mem-fraction-static 0.9 \
    --reasoning-parser muse \
    --tool-call-parser muse \
    --enable-layernorm-sp \
    --enable-megamoe-for-layernorm-sp \
    --speculative-algorithm DFLASH \
    --speculative-draft-model-path RadixArk/Muse-Spark-Open-DFlash2 \
    --speculative-draft-attention-backend fa4 \
    --speculative-num-draft-tokens 8 \
    --enable-hierarchical-cache \
    --hicache-size 160 \
    --max-running-requests <cc> \
    --cuda-graph-max-bs-decode <cc> \
    --context-length 131072 \
    --enable-cache-report \
    --tokenizer-worker-num 4 \
    --enable-http2 \
    --host 0.0.0.0 \
    --port 30100

# concurrency 8 and below: no HiCache
python3 -m sglang.launch_server \
    --model-path meta-models/Muse-Spark-Open-816B-A42B-NVFP4 \
    --served-model-name meta-models/Muse-Spark-Open-816B-A42B-NVFP4 \
    --quantization modelopt_fp4 \
    --moe-runner-backend flashinfer_trtllm \
    --tp-size 8 \
    --ep-size 8 \
    --attention-backend trtllm_mha \
    --kv-cache-dtype fp8_e4m3 \
    --page-size 128 \
    --mem-fraction-static 0.9 \
    --reasoning-parser muse \
    --tool-call-parser muse \
    --enable-layernorm-sp \
    --enable-megamoe-for-layernorm-sp \
    --speculative-algorithm DFLASH \
    --speculative-draft-model-path RadixArk/Muse-Spark-Open-DFlash2 \
    --speculative-draft-attention-backend fa4 \
    --speculative-num-draft-tokens 8 \
    --max-running-requests <cc> \
    --cuda-graph-max-bs-decode <cc> \
    --context-length 131072 \
    --enable-cache-report \
    --tokenizer-worker-num 4 \
    --enable-http2 \
    --host 0.0.0.0 \
    --port 30100
```

### AgentX 复现

AgentX 扫描使用 commit 为 `89b21867` 的 AgentX，采用 `semianalysis_cc_traces_weka_062126` trace 的固定 token 模式，temperature 为 1、top-p 为 0.95。每个并发级别发送请求一小时，且只运行一次。总吞吐量统计输入 token（包括命中前缀缓存的部分）加上输出 token，p90 交互性等于 1000 除以请求级 p90 token 间延迟（以毫秒计）。AgentX 保留了录制 trace 的 token 数量和前缀结构，但生成的是合成提示词文本，因此草稿模型在回放中的接受情况无法反映真实文本。为此我们通过 `SGLANG_SIMULATE_ACC_LEN` 把 DFlash 的接受长度固定为 4.16。这个值是测出来的，而不是选出来的：它是 AgentX 的 token 加权接受长度，即 1 + 被接受的草稿 token 数 / 验证步数 = 1 + 96,198 / 30,415，由 DFlash v2 草稿模型在 80 条输入长度为 158 到 1,581 个 token 的真实编码首轮提示词上测得。

服务端启动命令如下。并发 16 及以上会启用序列并行、MegaMoE 和 HiCache；在并发 16 时把 `<hicache_gb>` 设为 120，在并发 32 和 48 时设为 216。

```
export SGLANG_SIMULATE_ACC_LEN=4.16 SGLANG_SIMULATE_ACC_METHOD=match-expected SGLANG_SIMULATE_ACC_TOKEN_MODE=fixed
export SGLANG_TIMEOUT_KEEP_ALIVE=1800 OMP_NUM_THREADS=8 TVM_FFI_CUDA_ARCH_LIST=10.3a
export SGLANG_ALLOW_OVERWRITE_LONGER_CONTEXT_LEN=1 SGLANG_UNIFIED_RADIX_TREE_CORE_BACKEND=python

# concurrency 16 and above: sequence parallelism, MegaMoE and HiCache
export SGLANG_OPT_DEEPGEMM_MEGA_MOE_NUM_MAX_TOKENS_PER_RANK=8192
python3 -m sglang.launch_server \
    --model-path meta-models/Muse-Spark-Open-816B-A42B-NVFP4 \
    --served-model-name meta-models/Muse-Spark-Open-816B-A42B-NVFP4 \
    --quantization modelopt_fp4 \
    --kv-cache-dtype fp8_e4m3 \
    --moe-runner-backend flashinfer_trtllm \
    --tp-size 8 \
    --ep-size 8 \
    --attention-backend trtllm_mha \
    --page-size 128 \
    --mem-fraction-static 0.9 \
    --reasoning-parser muse \
    --tool-call-parser muse \
    --enable-layernorm-sp \
    --enable-megamoe-for-layernorm-sp \
    --speculative-algorithm DFLASH \
    --speculative-draft-model-path RadixArk/Muse-Spark-Open-DFlash2 \
    --speculative-draft-attention-backend fa4 \
    --speculative-num-draft-tokens 8 \
    --speculative-use-block-verification \
    --enable-hierarchical-cache \
    --hicache-size <hicache_gb> \
    --max-running-requests 192 \
    --cuda-graph-max-bs-decode 128 \
    --cuda-graph-backend-prefill breakable \
    --swa-full-tokens-ratio 0.4 \
    --enable-cache-report \
    --enable-metrics \
    --tokenizer-worker-num 4 \
    --enable-http2 \
    --host 0.0.0.0 \
    --port 30100

# concurrency 8 and below: no sequence parallelism, MegaMoE or HiCache
python3 -m sglang.launch_server \
    --model-path meta-models/Muse-Spark-Open-816B-A42B-NVFP4 \
    --served-model-name meta-models/Muse-Spark-Open-816B-A42B-NVFP4 \
    --quantization modelopt_fp4 \
    --kv-cache-dtype fp8_e4m3 \
    --moe-runner-backend flashinfer_trtllm \
    --tp-size 8 \
    --ep-size 8 \
    --attention-backend trtllm_mha \
    --page-size 128 \
    --mem-fraction-static 0.9 \
    --reasoning-parser muse \
    --tool-call-parser muse \
    --speculative-algorithm DFLASH \
    --speculative-draft-model-path RadixArk/Muse-Spark-Open-DFlash2 \
    --speculative-draft-attention-backend fa4 \
    --speculative-num-draft-tokens 8 \
    --speculative-use-block-verification \
    --max-running-requests 192 \
    --cuda-graph-max-bs-decode 128 \
    --cuda-graph-backend-prefill breakable \
    --swa-full-tokens-ratio 0.4 \
    --enable-cache-report \
    --enable-metrics \
    --tokenizer-worker-num 4 \
    --enable-http2 \
    --host 0.0.0.0 \
    --port 30100
```
