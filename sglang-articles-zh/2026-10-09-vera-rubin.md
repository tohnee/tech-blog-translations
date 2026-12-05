---
title: "SGLang 与 Miles 登陆 NVIDIA Vera Rubin"
title_en: "SGLang and Miles on NVIDIA Vera Rubin"
author: "SGLang & Miles Team"
date: "October 9, 2026"
source: https://lmsys.org/blog/2026-10-09-vera-rubin/
translated: 2026-12-05
previewImg: /images/blog/vera-rubin/mla-pipeline.png
type: blog
---

# SGLang 与 Miles 登陆 NVIDIA Vera Rubin

我们提前拿到了两个 NVIDIA Vera Rubin 节点（8 张 GPU），用它们把 SGLang 与 Miles 带到该平台：SGLang 负责推理，Miles 负责 RL 训练。推理侧，我们为 Kimi K3 NVFP4 调优了 SGLang：本文介绍我们在注意力、MoE/通信与 KDA kernel 上的改动，以及每项改动带来的收益。训练侧，Miles（用 SGLang 做 rollout、Megatron 做训练）在 Vera Rubin 上开箱即用地跑通端到端 RL，包括在 Vera CPU 上带沙箱的智能体化 RL。

NVIDIA Vera Rubin 是 NVIDIA Blackwell Ultra（GB300 NVL72）之后的 GPU 世代。对 kernel 工作而言，影响最大的变化是每 CTA 共享内存增大（327 KiB，此前 Hopper 与 Blackwell 为 227 KiB）、SM 更多（我们的节点为 212 个），以及 NVIDIA NVLink 6。我们的一些改动是把 Blackwell 时代的 kernel 按这些新上限重新调优；其余则是消除在 Rubin 上剖析 Kimi K3 时发现的开销，如 kernel 启动、屏障停顿与隐藏拷贝。

Cognition 已用其自有的 SGLang 栈部署 Vera Rubin NVL72，并[报告总 token 吞吐较 GB200 NVL72 最高提升 4.8 倍](https://www.coreweave.com/blog/cognition-becomes-first-customer-for-nvidia-vera-rubin-nvl72-on-coreweave-cloud)。[1](#cognition-note)

## 推理：服务 Kimi K3 NVFP4

Kimi K3 是 2.8T 参数的混合模型，上下文窗口 100 万 token。其 93 个注意力层交替排布 69 个 KDA 线性注意力层与 24 个 MLA 层，每个注意力输出按块通过 Attention Residuals 汇聚。FFN 是 LatentMoE，896 个专家、top-16 路由，运行在 3584 维潜在空间。我们以 [RadixArk 的 DSpark](https://huggingface.co/RadixArk/Kimi-K3-DSpark) 块投机解码服务 NVFP4 检查点，因此每个解码步是一次短草稿前向，随后对草稿 token 做一次验证。

### 注意力

**更深的 MLA 流水线。** 在长上下文场景，MLA 解码大部分时间花在等 HBM 的 KV 读取上，隐藏它的办法是让更多读取同时在途。在 Blackwell 上，FP8 kernel 已用 3 个 K 阶段与 2 个 V 阶段填满了 227 KiB 共享内存。Vera Rubin 把每 CTA 上限提到 327 KiB，刚好容下第四个 K 阶段和另外两个 V 阶段。更深的流水线让 MLA 在批量 16、128k 上下文下**快 16%**，输出逐位一致。

![利用 Vera Rubin 共享内存的更深 MLA 流水线](/images/blog/vera-rubin/mla-pipeline.png)

***图 1.** 使用超大共享内存的更深 MLA 流水线。*

**更快的 split-KV 归约。** 低并发时，一个请求的 KV 缓存被切到许多 CTA 上，第二个 kernel 合并它们的部分输出。原来的合并是读一个 split 的部分结果、等它、再读下一个，每个 split 付一次 L2 延迟。改为先发出全部读取、再从寄存器累加，完整 FP8 MLA 在批量 1、128k 上下文下**快 20%**。

**64 路 split-KV。** 批量 1 的解码请求给注意力 kernel 的并行工作很少，默认 32 个 split 时 Vera Rubin 的 212 个 SM 大部分闲置。按 K3 的形状翻倍到 64 个 split 让它们忙起来，FP8 KV 下端到端收益 **1.9%**。

**原生 FP8 转换。** MLA 的 KV/Q 准备中一个小细节很关键。不带饱和的 FP8 转换让编译器无法用打包的硬件转换指令，落入慢速软件路径。改用饱和转换（溢出钳到 ±448 而非变成 NaN）后，准备 kernel **快 2.5 倍**。

### MoE 与通信 kernel

**融合的 MoE 尾部。** 每个 MoE 层结尾都一样：完成专家输出、加共享专家、8 卡 all-reduce、再 RMSNorm。每个 kernel 都很小，启动开销占主导，而 K3 在全部 92 个 MoE 层都要付。我们推迟 finalize，把四步折叠进一个集合通信 kernel。每个解码步减少 276 次启动，端到端收益 **5.9%**。

**更高并发下的 push all-reduce。** 融合尾部对小批量用 push 式 all-reduce，大批量用 pull 式。在 Vera Rubin 上，push 到 256 行都更快，我们把分界点移到那里，32 并发请求下解码吞吐提升 **3.6%**。

**潜在 all-gather GEMM 上张量核。** 剖析显示 MoE 潜在上投影的时间耗在生产者的算术上：每线程一千多次标量 FMA 和数十次 warp shuffle。把这部分移到 mma.m16n8k16 张量核指令处理 4–8 行，解码步时间减少 **1.1%**。

### KDA

**减少 KDA 验证停顿。** KDA 的融合验证 kernel 大量时间花在等屏障而非计算。每个 CTA 把卷积权重拷进共享内存，然后在块级屏障等待。改为每个 warp 把权重留在寄存器；只在单个 warp 内的状态交接不需要 CTA 屏障。v warp 提前完成预计算，于是用这段空闲计算输出归一化门控。输出保持逐位一致。在 Vera Rubin 上，生产验证 kernel 提速 20%。

![减少停顿的 KDA 验证重构](/images/blog/vera-rubin/kda-verify.png)

***图 2.** 为减少停顿重构 KDA 验证。*

**跨步输出门控。** 每个 KDA 层的门控 RMSNorm 从融合 QKVG 投影的一个列切片取门控。由于切片不连续，PyTorch 每次调用前都悄悄复制：2.6 µs，每步 69 次。让 norm kernel 按步长直接读门控消除了复制，解码步时间减少 **1.8%**。

## RL 训练：Miles 登陆 NVIDIA Vera Rubin

Miles 在 NVIDIA Vera Rubin 上端到端运行 RL 训练，SGLang 做 rollout、Megatron 做训练，全部来自单个容器镜像。在 [Rubin 启用 PR](https://github.com/radixark/miles/pull/3700) 就位后，这些 RL 运行用 Miles 在单个托盘（4 张 GPU）上开箱启动：

- **Qwen3-30B-A3B** 在 GSM8K 上（每次 rollout 256 个提示 × 8 个样本，最多 1,024 响应 token）：训练按预期收敛，50 次 rollout 中奖励从约 45% 升到 95%（图 3），与 GB300 的奖励增长曲线完全吻合。
- **DeepSeek-V4-Flash**（4 层，FP8）在 GSM8K 上（每步 32 个提示 × 8 个样本，最多 256 响应 token）：FP8 路径在 rollout 与训练两端都端到端跑通。

![GB300 与 Vera Rubin 上 50 次 rollout 的 GSM8K 奖励](/images/blog/vera-rubin/gsm8k-reward.png)

***图 3.** 50 次 rollout 的 GSM8K 训练奖励，Qwen3-30B-A3B（每次 rollout 256 提示 × 8 样本，最多 1,024 响应 token），GB300 对比 Vera Rubin。*

这些是有希望的初步结果，表明 Miles 已就绪于 Vera Rubin。下一阶段将聚焦扩展规模与进一步提升性能。

### Vera CPU 上的智能体化 RL

作为迈向 Vera Rubin 智能体化 RL 的第一步，我们在单个托盘上运行 [NeMo Gym](https://github.com/NVIDIA-NeMo/Gym) 的 mini-SWE-agent 环境：每个 episode 在托盘的 **Vera CPU** 上获得独立沙箱，与服务和训练 **Qwen3.5-35B-A3B** 的 GPU 相邻，同时运行 64 个沙箱。选 SWE-bench Verified 是因为它自带预构建的 arm64 任务镜像，我们验证了评分可用。每步从 64 任务池采样 8 个任务 × 8 次尝试，每 episode 最多 64K token。训练在所有环境位于 Arm 架构 Vera CPU 上正常运行：奖励稳定在约 0.6，episode 缩短约 30%，rollout 与训练保持紧密匹配（图 4）。一旦 Vera CPU 服务器规模化可用，我们期待并发环境多得多的智能体化训练。

![智能体化 RL 奖励、响应长度与训练-rollout KL](/images/blog/vera-rubin/agentic-rl.png)

***图 4.** 单个 Vera Rubin 托盘上的智能体化 RL，沙箱位于 Arm 架构 Vera CPU：Qwen3.5-35B-A3B 在 SWE-bench Verified（arm64 任务，每步 8 任务 × 8 尝试，每 episode 最多 64K token）。从左到右：训练奖励、每 episode 响应 token 中位数、训练-rollout KL。深色线：8 步均值。*

## 下一步

这只是 SGLang 与 Miles 在 Vera Rubin 上的初步尝试。推理侧，我们将继续推出优化，在更广的生产负载上充分利用该平台。训练侧，Miles 将聚焦扩展规模与性能提升；待 Vera CPU 服务器规模化可用后，还将推进并发环境多得多的智能体化 RL。

## 致谢

本工作由 RadixArk 的 SGLang 与 Miles 团队和 NVIDIA 紧密合作完成。

1 Cognition 的结果来自其私有 SGLang 分支与基准设置。
