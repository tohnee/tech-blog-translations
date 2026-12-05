---
title: "NVIDIA Vera Rubin 上的 SGLang 与 Miles"
title_en: "SGLang and Miles on NVIDIA Vera Rubin"
author: "SGLang & Miles Team"
date: "October 9, 2026"
source: https://lmsys.org/blog/2026-10-09-vera-rubin/
translated: 2026-12-05
previewImg: /images/blog/vera-rubin/mla-pipeline.png
type: blog
---

# NVIDIA Vera Rubin 上的 SGLang 与 Miles

> 原文：[SGLang and Miles on NVIDIA Vera Rubin](https://lmsys.org/blog/2026-10-09-vera-rubin/) · LMSYS Blog · SGLang & Miles Team

SGLang & Miles 团队 2026 年 10 月 9 日

本页目录

- [摘要](#summary)
- [推理：部署 Kimi K3 NVFP4](#inference-serving-kimi-k3-nvfp4)
- [注意力](#attention)
- [MoE 与通信算子](#moe-and-communication-kernels)
- [KDA](#kda)
- [RL 训练：NVIDIA Vera Rubin 上的 Miles](#rl-training-miles-on-nvidia-vera-rubin)
- [Vera CPU 上的智能体 RL](#agentic-rl-on-the-vera-cpu)
- [下一步](#whats-next)
- [致谢](#acknowledgements)

## 摘要

我们提前获得了两个 NVIDIA Vera Rubin 节点（8 个 GPU），并用它们把 SGLang 与 Miles 带到了该平台上：SGLang 负责推理，Miles 负责 RL 训练。在推理侧，我们针对 Kimi K3 NVFP4 调优了 SGLang：本文将介绍我们在注意力、MoE/通信与 KDA 算子上所做的改动，以及每项改动带来的收益。在训练侧，Miles（以 SGLang 做 rollout、以 Megatron 做训练）可以在 Vera Rubin 上开箱即用地端到端运行 RL，包括沙箱运行在 Vera CPU 上的智能体 RL。

NVIDIA Vera Rubin 是 NVIDIA Blackwell Ultra（GB300 NVL72）之后的下一代 GPU。对于算子开发而言，影响最大的变化包括：每个 CTA 拥有更多共享内存（327 KiB，高于 NVIDIA Hopper 与 Blackwell 上的 227 KiB）、更多 SM（我们的节点上有 212 个），以及 NVIDIA NVLink 6。我们的部分改动是针对这些新上限重新调优 Blackwell 时代的算子；其余改动则消除了我们在 Rubin 上 profile Kimi K3 时发现的额外开销，例如 kernel 启动、barrier 停顿与隐藏拷贝。

Cognition 已基于其自研的 SGLang 栈部署了 Vera Rubin NVL72，并[报告了相对 GB200 NVL72 最高 4.8 倍的总 token 吞吐提升](https://www.coreweave.com/blog/cognition-becomes-first-customer-for-nvidia-vera-rubin-nvl72-on-coreweave-cloud)。[1](#cognition-note)

## 推理：部署 Kimi K3 NVFP4

Kimi K3 是一个 2.8T 参数的混合模型，上下文窗口为 1M token。其 93 个注意力层由 69 个 KDA 线性注意力层与 24 个 MLA 层交错组成，每个注意力输出都会按块经由 Attention Residuals 缓存并聚合。FFN 是一个 LatentMoE，包含 896 个专家、top-16 路由，运行在 3584 维的潜空间中。我们以 NVFP4 checkpoint 结合 [RadixArk 的 DSpark](https://huggingface.co/RadixArk/Kimi-K3-DSpark) 块级投机解码进行服务，因此每个解码步都是一次短草稿前向，随后是一次针对草稿 token 的验证前向。

### 注意力

**更深的 MLA 流水线。** 在长上下文场景中，MLA 解码的大部分时间都在等待从 HBM 读取 KV，而隐藏这段等待的办法是让更多读取操作同时在途。在 Blackwell 上，FP8 算子已经把 227 KiB 共享内存填满了 3 个 K stage 和 2 个 V stage。Vera Rubin 将每 CTA 上限提升到 327 KiB，刚好够增加第四个 K stage 与两个额外的 V stage。借助更深的流水线，batch 16、128k 上下文下的 MLA 运行速度提升 **16%**，且输出逐比特一致。

![利用 Vera Rubin 共享内存实现的更深 MLA 流水线](/images/blog/vera-rubin/mla-pipeline.png)

***图 1.** 利用超大 SMEM 的更深 MLA 流水线。*

**更快的 split-KV 归并。** 在低并发下，单个请求的 KV 缓存会被切分到多个 CTA 上，再由第二个 kernel 归并它们的部分输出。原来的归并实现每次加载一个 split 的部分结果、等待它完成、再加载下一个，每个 split 都要付出一次 L2 延迟。我们现在先发出所有加载，再从寄存器中累加，这使得完整 FP8 MLA 在 batch 1、128k 上下文下快 **20%**。

**64 路 split-KV。** batch 1 的解码请求给注意力算子提供的并行工作量很小，因此使用默认的 32 路 split 时，Vera Rubin 的 212 个 SM 大部分处于闲置。针对 K3 的形状将 split 数翻倍到 64，可以让更多 SM 保持忙碌，在使用 FP8 KV 时带来端到端 **1.9%** 的收益。

**原生 FP8 转换。** MLA 的 KV/Q 准备过程中一个不起眼的细节被证明很重要。不使用饱和语义的 FP8 转换会让编译器无法使用打包的硬件转换指令，从而走上缓慢的软件路径。改用饱和转换后（溢出现在会钳制到 ±448，而不是变成 NaN），准备算子的速度提升 **2.5 倍**。

### MoE 与通信算子

**融合的 MoE 尾部。** 每个 MoE 层都以同样的方式收尾：finalize 专家输出、加上共享专家、在 8 个 GPU 上做 all-reduce，然后 RMSNorm。这些算子每个都很小，因此启动开销占主导，而 K3 的全部 92 个 MoE 层都要付出这份开销。我们将 finalize 延后，并把全部四个步骤折叠进一个集合通信算子。这每次解码步消除了 276 次启动，带来 **5.9%** 的端到端收益。

**在更高并发下使用 push 式 all-reduce。** 融合尾部对小 batch 使用 push 式 all-reduce，对较大 batch 使用 pull 式。在 Vera Rubin 上，push 式在最多 256 行时仍然更快，因此我们把切换点移到了那里，使 32 并发请求的解码吞吐提升 **3.6%**。

**为 latent all-gather GEMM 启用张量核。** Profiling 显示，MoE latent 上投影的时间花在了生产者的算术运算上：每个线程超过一千次标量 FMA 和数十次 warp shuffle。我们把这部分工作移到 mma.m16n8k16 张量核指令上处理 4–8 行，使解码步时间缩短 **1.1%**。

### KDA

**减少 KDA verify 中的停顿。** KDA 的融合 verify 算子大量时间耗在 barrier 等待上而不是计算上。每个 CTA 都会把自己的 conv 权重拷贝进共享内存，然后在全 block 的 barrier 处等待。现在每个 warp 把自己的权重保存在寄存器中。留在单个 warp 内的状态交接不需要任何 CTA barrier。v warp 会提前完成预计算，因此现在可以利用这段空闲时间计算 output-norm 门控。输出保持逐比特一致。在 Vera Rubin 上，生产环境的 verify 算子提速 20%。

![为减少停顿而重构的 KDA verify](/images/blog/vera-rubin/kda-verify.png)

***图 2.** 重构 KDA verify 以减少停顿。*

**跨步（strided）输出门控。** 每个 KDA 层中的 gated RMSNorm 从融合 QKVG 投影的一个列切片中取门控值。由于该切片不连续，PyTorch 会在每次调用前静默地复制它：每次 2.6 µs，每步 69 次。让 norm 算子学会按 stride 读取门控值消除了这次拷贝，使解码步时间缩短 **1.8%**。

## RL 训练：NVIDIA Vera Rubin 上的 Miles

Miles 在 NVIDIA Vera Rubin 上端到端运行 RL 训练，以 SGLang 做 rollout、Megatron 做训练，全部来自同一个容器镜像。有了 [Rubin 支持 PR](https://github.com/radixark/miles/pull/3700)，以下 RL 任务在单个 tray（4 个 GPU）上用 Miles 开箱即用地启动：

- **Qwen3-30B-A3B** 在 GSM8K 上（每次 rollout 256 个 prompt × 8 个样本，最多 1,024 个响应 token）：训练按预期收敛，奖励在 50 次 rollout 内从约 45% 升至 95%（图 3），与 GB300 的奖励增长曲线完全吻合。
- **DeepSeek-V4-Flash**（4 层，FP8）在 GSM8K 上（每步 32 个 prompt × 8 个样本，最多 256 个响应 token）：FP8 路径在 rollout 与训练两侧均端到端跑通。

![GB300 与 Vera Rubin 上 50 次 rollout 的 GSM8K 奖励](/images/blog/vera-rubin/gsm8k-reward.png)

***图 3.** 50 次 rollout 内的 GSM8K 训练奖励，Qwen3-30B-A3B（每次 rollout 256 个 prompt × 8 个样本，最多 1,024 个响应 token），GB300 对比 Vera Rubin。*

这些初步结果令人鼓舞，展示了 Miles 在 Vera Rubin 上的就绪程度。下一阶段将聚焦于规模化扩展与进一步的性能提升。

### Vera CPU 上的智能体 RL

作为迈向 Vera Rubin 上智能体 RL 的第一步，我们在单个 tray 上使用 **NeMo Gym** 的 mini-SWE-agent 环境运行它：每个 episode 在 tray 的 **Vera CPU** 上获得独立沙箱，紧邻负责服务与训练 **Qwen3.5-35B-A3B** 的 GPU，最多同时运行 64 个沙箱。我们选择 SWE-bench Verified，因为它附带预构建的 arm64 任务镜像，并且我们验证了评分在其中可以正常工作。每步从 64 个任务的池子中采样 8 个任务 × 8 次尝试，每个 episode 最多 64K token。所有环境都运行在基于 Arm 的 Vera CPU 上时训练一切正常：奖励稳定在约 0.6，episode 长度缩短约 30%，rollout 与训练保持高度一致（图 4）。一旦 Vera CPU 服务器规模化可用，我们期待开展并发环境数量多得多的智能体训练。

![智能体 RL 的奖励、响应长度与 train–rollout KL](/images/blog/vera-rubin/agentic-rl.png)

***图 4.** 单个 Vera Rubin tray 上的智能体 RL，沙箱位于基于 Arm 的 Vera CPU 上：Qwen3.5-35B-A3B 在 SWE-bench Verified 上（arm64 任务，每步 8 个任务 × 8 次尝试，每个 episode 最多 64K token）。从左到右：训练奖励、每个 episode 的响应 token 中位数、train–rollout KL。深色线为 8 步均值。*

## 下一步

这只是 SGLang 与 Miles 在 Vera Rubin 上能力的一次初步展示。在推理侧，我们将持续推出优化，在更广泛的实际生产负载上充分发挥该平台的能力。在训练侧，Miles 将聚焦于规模化与性能提升；待 Vera CPU 服务器规模化可用后，还将开展并发环境数量多得多的智能体 RL。

## 致谢

本工作由 RadixArk 的 SGLang & Miles 团队与 NVIDIA 紧密合作完成。

1 Cognition 的结果来自其私有 SGLang fork 与基准测试设置。
