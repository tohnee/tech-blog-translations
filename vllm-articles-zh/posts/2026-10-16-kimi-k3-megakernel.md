---
title: "在 vLLM 中极致优化 Kimi K3：快速而负责地推进"
title_en: "Hyper Optimizing Kimi K3 in vLLM: Moving Fast and Responsibly"
date: 2026-10-16
source: https://vllm.ai/blog/2026-10-16-kimi-k3-megakernel
crawled: 2026-12-22
translated: 2026-12-22
---

# 在 vLLM 中极致优化 Kimi K3：快速而负责地推进

> 原文：[Hyper Optimizing Kimi K3 in vLLM: Moving Fast and Responsibly](https://vllm.ai/blog/2026-10-16-kimi-k3-megakernel) · vLLM 博客

作者：Benjamin Chislett（NVIDIA）

[#performance](https://vllm.ai/blog/tags/performance)[#hardware](https://vllm.ai/blog/tags/hardware)[#NVIDIA](https://vllm.ai/blog/tags/NVIDIA)

![Kimi K3 在 NVIDIA GB300 上的解码性能。](https://vllm.ai/blog-assets/figures/2026-10-16-kimi-k3-megakernel/kimi-k3-intro-results.png?v=ebcd3c8d4a5a)

Kimi K3 在 NVIDIA GB300 上的解码性能。

编码智能体如今可以帮忙做模型优化中一些最难的部分：编写复杂的 GPU 内核、做跨算子融合、让计算与通信重叠、以及在不同的 batch 大小和 GPU 配置上调优执行。针对 Kimi K3，我们用智能体辅助开发在 NVIDIA GB300 上构建了一条统一的 CuTe DSL 解码路径，覆盖注意力、MoE 以及 8 或 16 卡间的通信。这些优化在 16 块 NVIDIA GB300 GPU、batch 1、DSpark（合成 AL=6）下带来超过 **840 tokens/s**，在多个测试配置中解码吞吐量提升 **1.5–2×**，并在 AgentX 负载上带来最高 **1.8×** 的 P90 交互性提升。

智能体优化出的推理代码正超出我们评审与维护流程的处理能力。人工评审流程——理解每个内核的每一行、梳理潜在问题、测试每一种受支持的配置——是非常耗时的工作。另一方面，如果省掉这些工作，我们又有把带缺陷的软件发到生产环境的风险。

如何同时达成两个目标，路线是清晰的：我们需要改变组织性能工作的方式。在智能体优化的同时，我们需要设计能自动验证可靠性与性能的系统，并从软件结构上强制实现隔离与风险最小化。

提议中的[快速通道模型优化 RFC](https://github.com/vllm-project/vllm/issues/59665)为这一方法提供了基础。我们的指导原则是在管理*风险*的同时降低评审负担。为此我们：

1. **隔离变更。** 把优化限制在模型自身的代码内。
2. **限定范围，保留核心功能。** 定义受支持的硬件与负载，同时保留生产级 LLM 使用必须具备的功能。
3. **系统性地验证正确性。** 运行一套成熟的性能与正确性基准，确保完整性与可靠性，并在所有受支持配置上严格优于原有性能。
4. **规模化验证。** 让贡献者先在自己的 GPU 上运行标准评测、分享可复现的结果，再请求维护者关注。

Kimi K3 是我们按照这一方法完成的第一项贡献。本文介绍我们如何优化 Kimi K3、如何建立发布和维护这些优化所需的信心，以及性能结果。

## 目录

- [第 1 部分：优化 Kimi K3](#第-1-部分优化-kimi-k3)
- [第 2 部分：快速而负责地推进](#第-2-部分快速而负责地推进)
- [第 3 部分：性能深度解析](#第-3-部分性能深度解析)
- [下一步](#下一步)
- [致谢](#致谢)

## 第 1 部分：优化 Kimi K3

这项贡献为 Kimi K3 引入了一条新的解码路径，用针对特定子问题调优的定制 CuTe DSL 内核融合并替代了几乎所有算子。它面向配备 8 或 16 块 GPU 的 NVIDIA Blackwell，解码 batch 从 1 到 64，并可选支持长上下文的解码上下文并行。这些 GPU 共享一个支持多播的 NVLink 域。[更多细节请参阅 PR](https://github.com/vllm-project/vllm/pull/61867#issue-5869895165)。

![Kimi K3 内核时间线：原版 vLLM 每层用 130 微秒和 23 个内核；专用解码用 69 微秒和 13 个内核。](https://vllm.ai/blog-assets/figures/2026-10-16-kimi-k3-megakernel/kimi-k3-kernel-timeline.png?v=250506bea01d)

Kimi K3 内核时间线：原版 vLLM 每层用 130 微秒和 23 个内核；专用解码用 69 微秒和 13 个内核。

### 1. 为负载调优形状

不同的 batch 大小需要不同的内核选择。对于注意力输入投影，我们在 batch 大小 1–2 时使用专门的小矩阵内核，在更大 batch 时使用 split-K 内核，把矩阵乘法拆分到更多 GPU 工作单元上。所有此类投影都经过细致调优，launch 尺寸合适的内核，充分利用 GPU 资源，并尽可能让显存读取/通信与计算重叠。

[KDA](https://github.com/benchislett/vllm/blob/620c50482d15d092ad6086c106ce42916efc39cc/vllm/models/kimi_k3/nvidia/specialized_decode/cutedsl/kda/prepared.py) 也使用一个优化的 CuTe DSL 解码内核，其调度针对每块 GPU 的 batch 大小与注意力头数做了调优。

对于长上下文，解码上下文并行（DCP）把 KV 缓存切分到多块 GPU。每块 GPU 在本地一段上计算注意力，再由一个调优过的融合内核把部分结果与 v-proj 和门控合并。

### 2. 让计算与通信重叠

我们把注意力输出投影直接融合进它的 all-reduce 以及后续的注意力-残差计算。GPU 内核把部分结果发布到 NVLink 可访问的缓冲区，接收方内核把它们合并后继续计算。一些小 batch 配置把生产者和消费者融合进同一个内核。数据交换采用无 fence 的方式，开销极小。

在更大 batch 下，实现切换为[两段式归约](https://github.com/benchislett/vllm/blob/620c50482d15d092ad6086c106ce42916efc39cc/vllm/models/kimi_k3/nvidia/specialized_decode/cutedsl/oproj/prepared.py)：各 GPU 先合并各自负责的输出部分，再分发结果。这减少了 GPU 之间的数据搬运。

### 3. 改进 MoE 调度与重叠

尽管专家已经使用张量并行，基线仍在每块 GPU 上计算完整的路由分数和 latent 输入投影。我们把这些计算拆分到各个 TP rank，把每个 rank 的份额合并成一次矩阵乘法，再通过 NVLink 交换结果。这减少了专家执行开始前的重复计算、权重读取和内核 launch。

共享专家在一条独立的流上运行。依据配置不同，它的工作与路由计算或路由专家计算重叠。调度器控制每个算子使用的 GPU 资源量，并经过仔细调优以确保无争用的均衡并行。细节见 [experts\_runtime](https://github.com/benchislett/vllm/blob/620c50482d15d092ad6086c106ce42916efc39cc/vllm/models/kimi_k3/nvidia/specialized_decode/cutedsl/moe/experts_runtime.py)。

### 4. 把即将使用的权重预取进缓存

在小 batch 推理中，我们常常受限于显存带宽：瓶颈是从显存加载权重的速度。有些阶段无法充分利用可用显存带宽，例如通信；趁这段时间，我们可以在一条旁路上运行一个专用内核，确保通信一结束，下一个算子的权重就会有高得多的缓存命中率。

## 第 2 部分：快速而负责地推进

Kimi K3 只是第一批例子之一。我们相信社区可以共同建设，把更多模型、GPU 和负载推向光速。

不同的贡献者/智能体会发现不同的机会：一个更好的通信调度，或者一个对特定部署有帮助的融合。但如果每项贡献都带着不同的假设、不完整的测试和难以复现的基准，验证与维护工作很快会成为瓶颈，否则我们就有发布坏代码的风险。我们需要一种共同的方式，把这些想法转化为用户可以长期生产场景信赖的改进。

这改变了我们对智能体交付物的要求。我们应当对测试、验证和代码智能体产出的要求设定清晰预期。智能体将构建测试、运行全面的评测与基准、调查失败、并记录优化生效的条件。人类评审者仍然判断设计与证据，但可以从较高的抽象层次入手，而不是逐行代码评审。

在提议中的[快速通道 RFC](https://github.com/vllm-project/vllm/issues/59665)基础上，我们围绕四条原则组织这项工作。

### 1. 隔离变更

把模型专属的优化限制在模型自身的代码内。这使受影响的路径更容易识别，也缩小了评审者需要考虑的影响范围。

隔离在运行时也必须成立。评审者应能追踪优化路径何时被选中、它改变了哪些状态、以及执行如何回到标准路径。

这一约束*确实*排除了一些优化：输入准备、采样和 KV 缓存管理可能带来被隔离排除的开销。这是设计的后果，而且大体上是有意为之：这些组件被绝大多数 vLLM 部署共享，为特定负载改动它们，有破坏其他几十种稳定 vLLM 配置的风险。这些组件上的工作很重要，但应该让核心维护者以远比快速通道更紧密的方式参与。

### 2. 限定范围，但保留用户的功能

一项优化不需要改进每一个部署才有用。它可以面向特定的 GPU、并行设置或 batch 大小区间。清晰的边界让工作更容易调优，也给了我们一组明确的待验证配置。

对 K3 而言，初始硬件验证覆盖 GB300 的 TP8 与 TP16、最高 64 的解码 batch、带各种草稿长度的投机解码，以及单个 NVLink 域内的解码上下文并行配置。

这些边界描述优化适用于何处，但不削减"功能覆盖"。生产部署需要让服务端点真正有用的基本功能。全上下文服务、温度采样和结构化输出这类功能不能被"优化掉"或"选择退出"，它们是一等服务功能，与内核形状和数值检查一起属于验证计划。

### 3. 验证正确性

内核测试和模型评测回答不同的问题。内核测试检查各种形状和输入值下的数值结果。模型评测检查完整执行路径是否保持模型的答案。两者都需要。

测试必须真正执行被改动的代码。小 batch 优化需要在小 batch 下评测。注意力内核改动需要长上下文覆盖。静默使用标准路径的测试对优化提供不了什么证据，是常见的陷阱。

K3 的开发说明了这为什么重要。我们的审计发现编译器把激活读取挪到了一个同步等待之前。修复方案把该类读取限制为静态权重。这类错误能通过简单的功能检查存活下来，需要针对性的排查。

此外，MRCR 和 AIME25 这类长上下文、长生成评测暴露了注意力和通信内核中敏感的数值问题，这些问题在使用 mock 输入和/或一致 launch 时序的独立内核测试中无法复现。

### 4. 广泛检查性能

一个标题级的加速比只是起点。我们还需要知道改动在它影响的所有负载下的表现。这意味着扫过 batch 大小、上下文长度和受支持的并行配置。MoE 度量应包含真实 prompt，因为专家选择会影响读取哪些权重以及有多少工作可以复用。纯解码结果也应与混合预填充和解码的负载区分开。

可靠的验证也需要 GPU 时间。相关的[自带 GPU 评测 RFC](https://github.com/vllm-project/vllm/issues/61698)提议标准的评测镜像，让贡献者能在自己的硬件上运行。可复现的结果包和与 GitHub PR 关联的提交会让证据更容易获取。不同的评测层级和共享的社区算力有助于在管理 GPU 需求、减轻项目资助 CI 压力的同时扩大覆盖面。

## 第 3 部分：性能深度解析

### 配合 DSpark 的解码性能

配合 DSpark，Kimi K3 在受控的 AL=6 基准中于 **16 块 NVIDIA GB300 GPU** 上达到 **842 tokens per second**。在相同投机解码设置下比原版 vLLM **快 1.73×**。[完整结果表请参阅 PR。](https://github.com/vllm-project/vllm/pull/61867)

![Kimi K3 在 TP16、DSpark DL7、合成 AL=6、batch 1 下：842 解码 tokens/s，原版 vLLM 为 488，加速 1.73 倍。](https://vllm.ai/blog-assets/figures/2026-10-16-kimi-k3-megakernel/kimi-k3-dspark-al6.png?v=f7de47b931f9)

Kimi K3 在 TP16、DSpark DL7、合成 AL=6、batch 1 下：842 解码 tokens/s，原版 vLLM 为 488，加速 1.73 倍。

*设置：TP16，DSpark 七个草稿 token，合成接受长度 6，DL=7，ISL=1，OSL=1k，batch size 1。TPS 度量总解码吞吐量，不含预填充。*

### 无投机解码的解码性能

改进贯穿整个测试的 batch 区间。TP16 在 batch 16–64 保持 **1.62–1.71× 提升**，TP8 在同一区间带来 **1.31–1.43×**。

| Batch size | TP8 tokens/s | TP8 加速比 | TP16 tokens/s | TP16 加速比 |
| --- | --- | --- | --- | --- |
| 1 | 193.3 | 1.58× | 256.4 | 1.88× |
| 2 | 317.8 | 1.50× | 436.7 | 1.92× |
| 4 | 540.6 | 1.55× | 702.5 | 1.81× |
| 8 | 820.1 | 1.45× | 1,157.9 | 1.79× |
| 16 | 1,274.8 | 1.43× | 1,758.3 | 1.71× |
| 32 | 1,702.6 | 1.33× | 2,550.9 | 1.64× |
| 64 | 2,375.9 | 1.31× | 3,606.1 | 1.62× |

*无投机解码。吞吐量按整个 TP 组计。*

### 在 AgentX 上的改进

我们优化后的 Kimi K3 实现还在 AgentX 上于并发 1 带来 **1.8× 的 P90 交互性提升**：**403.2 对 223.7 tokens/s/user**。这是 16 块 GB300 GPU 上的优化运行与此前 8 块 GB300 GPU 上 vLLM 结果的对比。

AgentX 回放来自真实编码智能体会话的流量模式，包括长上下文、多轮会话、工具暂停、并行子智能体和 KV 缓存复用。它在保留这些负载模式的同时用合成文本替换私密内容，在真实的智能体流量下测试服务系统。[AgentX 方法论](https://inferencex.semianalysis.com/agentx)。

![Kimi K3 AgentX 结果：P90 交互性对比每 GPU 总吞吐量，比较此前的 GB300 vLLM 曲线与专用解码。](https://vllm.ai/blog-assets/figures/2026-10-16-kimi-k3-megakernel/kimi-k3-agentx.png?v=bc3e36a7c869)

Kimi K3 AgentX 结果：P90 交互性对比每 GPU 总吞吐量，比较此前的 GB300 vLLM 曲线与专用解码。

## 下一步

对 DeepSeek-V4.1-Flash，[#61868](https://github.com/vllm-project/vllm/pull/61868) 沿用了 K3 的设计模式：在同一个主动启用的 `decode_backend: latency_specialized` 开关背后，实现同样支持最多 64 个并发请求、预填充与混合 batch 的无缝回退以及投机解码。该执行器不追求单一热点，而是削减内核数量与 host 端工作：它在每个子层边界融合 all-reduce + mHC，用为低延迟构建的 CuTe DSL 内核替换大 batch MoE 和 GEMM，对索引器的工作去重并分片，并把原版 vLLM 在 CPU 上即时执行的每步工作改为以 CUDA graph 重放。

![DeepSeek 在四块 GB300 GPU 上的 AgentX 结果：开启与不开启优化解码的 P90 交互性对比每 GPU 总吞吐量。](https://vllm.ai/blog-assets/figures/2026-10-16-kimi-k3-megakernel/deepseek-v41-flash-agentx.png?v=fb6493531579)

DeepSeek 在四块 GB300 GPU 上的 AgentX 结果：开启与不开启优化解码的 P90 交互性对比每 GPU 总吞吐量。

在 Meta 发布 [Muse Spark Open](https://huggingface.co/meta-models/Muse-Spark-Open-816B-A42B-NVFP4) 两天之内，我们的早期结果就已超过 **950 tokens per second per user**（七个草稿 token，K=7；接受长度 6，AL=6）。更多优化正在进行。

我们也在发布一套类似机制，用于优化 GLM5.3 在低并发场景下的解码延迟。其优化细节与性能结果将在后续文章中分享。

对每一项贡献，我们都将继续聚焦具体的性能收益、生产功能支持，以及可复现的正确性与性能检查。

## 致谢

我们感谢 Rohan Varma（NVIDIA）和 Alex Steiner（NVIDIA）对本工作的贡献。

我们也感谢 Woosuk Kwon（Inferact），以及 Michael Goin 和 Lucas Wilkinson（Red Hat）提供的模型重构、宝贵反馈与支持。
