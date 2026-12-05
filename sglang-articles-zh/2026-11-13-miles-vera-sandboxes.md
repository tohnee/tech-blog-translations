---
title: "RadixArk Miles 在 NVIDIA Vera CPU 上跑智能体化 RL 训练：更快的沙箱，更快的训练"
title_en: "RadixArk Miles runs agentic RL training on NVIDIA Vera CPUs: faster sandboxes, faster training"
author: "RadixArk Miles Team"
date: "November 13, 2026"
source: https://lmsys.org/blog/2026-11-13-miles-vera-sandboxes/
translated: 2026-12-05
previewImg: /images/blog/miles-vera-sandboxes/preview.png
type: blog
---

# RadixArk Miles 在 NVIDIA Vera CPU 上跑智能体化 RL 训练：更快的沙箱，更快的训练

> 原文：[RadixArk Miles runs agentic RL training on NVIDIA Vera CPUs: faster sandboxes, faster training](https://lmsys.org/blog/2026-11-13-miles-vera-sandboxes/) · LMSYS Blog · RadixArk Miles Team

在智能体化 RL 中，模型做的不只是写文本：它在沙箱里跑命令、编译代码并运行测试，再根据结果决定下一步。一次训练运行可以同时保持数百个沙箱或更多，而运行它们的 CPU 会影响训练的速度与规模。

RadixArk 与 NVIDIA 合作，用 NVIDIA Vera CPU 承载 [Miles](https://miles.radixark.com/)——我们面向 LLM 与 VLM 的开源 RL 后训练框架——的每一个沙箱。据我们所知，这是首个「沙箱全部运行在 Vera CPU 服务器上」的端到端智能体化 RL 训练公开结果。我们还把 Vera 与当代的 AMD EPYC Turin、Intel Xeon 6 做了系统比较。[1](#note-1) 结论很明确：**Vera 即使满载也跑得快，而且训练规模越大、推理越快，其优势越大。**

## 每个沙箱都在 Vera 上的端到端训练

![推理与训练留在 GPU 集群；每个 episode 的沙箱运行在 Vera 上](/images/blog/miles-vera-sandboxes/fig1-pipeline.svg)

我们在开源 [AgentENV](https://github.com/kvcache-ai/AgentENV) 之上构建沙箱服务：每个沙箱是一个轻量 Firecracker 虚拟机，比容器隔离性更强，不到 0.1 秒即可从快照启动。训练期间，推理（由 [SGLang](https://www.sglang.io/) 提供服务）与训练留在我们的 GPU 集群上。每个 episode（模型对某个任务的一次尝试）都会在 Vera 上获得一个全新沙箱。在其中，一个智能体在数十轮中协调这次尝试：它先把任务发给模型，模型决定下一步做什么并返回命令；智能体在沙箱中执行该命令，再把输出发回模型，由模型选择下一个动作。这个循环持续到尝试完成。随后验证器在同一沙箱中运行该任务的测试以打分，奖励回到训练。因为 RL 通过比较每个任务的多次尝试来学习，一次训练运行会同时保持数百个这样的沙箱。

Miles 支持多种智能体框架与沙箱后端，因此把所有沙箱迁到另一种 CPU 架构无需改动训练代码；全部工作都在环境侧。Terminal-Bench 与 SWE-bench 只发布 x86 镜像，于是我们为其中 530 个任务重建了 arm64 环境，并逐个与其参考解核对。[2](#note-2)

用 Miles，我们在 Terminal-Bench 与 SWE-bench 任务上训练了 GLM-4.7-Flash，同步与完全异步两种模式都跑了：68 个训练步、超过 2,400 个 episode，全部沙箱在 Vera 上。同步训练中，GPU 轮流生成 episode 并在其上训练；完全异步训练中，生成与训练在不同 GPU 上同时进行，因此总有数十个 episode（各带自己的沙箱）在飞。

训练也确实有效：模型随着训练不断变好。例如在一个要求搭建 gRPC 服务的任务上，其通过率从训练前半程的 40% 升到后半程的 82%，学会了把服务跑起来。[3](#note-3)

## episode 在真实 RL 训练中更早结束

为观察 CPU 变化在真实训练运行中的影响，我们分别在 Vera 与 Turin 上各训练一次（沙箱位置不同）。生产沙箱集群通常同时服务多个训练任务，因此我们先把机器跑满：每个 CPU socket 持续运行 176 个其他任务，正好填满一个 Vera socket 的 176 个线程，[4](#note-4) 然后在此之上训练。训练使用 SWE-bench 任务，智能体在其中反复运行测试。相同模型、任务、GPU 与设置下，各训练 5 步、160 个 episode。[5](#note-5)

沙箱在 Turin 上时，每个 episode 平均长 12%，四个任务各长 9%–15%。**模型思考时间在两边相同，所以差异几乎全部来自沙箱内的工作。** 按每个 episode 计算，Turin 多花 53 秒：

- 智能体的命令多花 26 秒，比 Vera 高 60%；两边运行的相同测试命令，在 Turin 上长 54%–56%。[6](#note-6)
- 验证器（重跑测试以计算奖励）多花 11 秒，比 Vera 高 24%。
- 沙箱内其余工作多花 12 秒：智能体本身（也在沙箱内运行）与沙箱启动。
- 等模型只多花 4 秒。

![在繁忙机器上训练，同时有 176 个其他任务在跑](/images/blog/miles-vera-sandboxes/fig2-busy-training.svg)

## Vera 满载时依然快

![同时运行的 episode 越多，x86 命令越慢；Vera 几乎不变](/images/blog/miles-vera-sandboxes/fig3-under-load.svg)

为什么沙箱内的工作在 Vera 上更快？即便只跑一个沙箱，Vera 的表现也与今天的 x86 处理器相当或更好：视基准而定，典型命令在 Turin 上长 8%–19%，在 Xeon 6 上长 29%–50%。[7](#note-7) 真正的差距在满载时打开：同时运行的 episode 越多，每个 x86 核心越慢，而 Vera 几乎不受影响。在一个 Vera socket 上同时跑 176 个 episode（每硬件线程一个），其命令仍快于 Turin 只跑 24 个、或 Xeon 6 只跑 48 个的情形（见圈出的点）。原因在于：当每个核心都忙时，每个 Vera 核心在主导这些智能体命令的 Python 与编译工作上只慢 5%–22%，而每个 Turin 核心慢 40%–70%。

![同一延迟门槛内一个 CPU socket 能完成多少工作](/images/blog/miles-vera-sandboxes/fig4-capacity.svg)

为看每台 CPU 能承载多少负载，我们设了一条延迟门槛：95% 的命令耗时不超在参考机器上单独运行时的 1.5 倍。[8](#note-8) 这就是本节第一张图中的虚线。在此门槛内，一个 Vera socket 承载的负载是 Xeon 6 的 1.3–1.5 倍、是 Turin 的 1.4–2.1 倍。[9](#note-9) 对保持大量沙箱同时打开的 RL 训练而言，这意味着同样数量的 CPU 能支撑更大的训练运行。[10](#note-10)

## 这对 RL 训练意味着什么

在上面的训练对比中，SGLang 用 8 张 NVIDIA H200 GPU 服务模型，一个 episode 平均花约 5.3 分钟等模型，加上 Vera 上 1.8 分钟（Turin 上 2.6 分钟）在沙箱里。更快的推理只会压缩前一部分。下面这张图压缩了模型那一部分、保持沙箱工作按实测：在推理快 8 倍时，沙箱在 Turin 上的 episode 会比 Vera 长 33%；推理快 32 倍时长 41%。[11](#note-11) 快 8 倍的推理，最新 GPU 与服务技术或许已经能做到，并可能在数月内成为常态；32 倍或许两年内到来。[12](#note-12) 而且随着训练运行变大、每台 CPU 塞入更多 episode，它们就越接近上面的满载情形。

![推理越快，episode 中沙箱那部分越突出，CPU 差距越大](/images/blog/miles-vera-sandboxes/fig5-faster-inference.svg)

如果更长的 episode 只意味着每小时完成更少，那在更多服务器上同时跑更多可以补回来。但在 RL 中，还在于每个 episode 更早完成，而这有三方面收益：[13](#note-13)

- **样本更新鲜**：在完全异步训练中，episode 跑得越久，被用于训练时权重已经移动得越远，训练需要纠正的也越多。下面的图展示我们在 Vera 上的训练：episode 长度因任务而异，运行超过 20 分钟的 episode 开始时权重落后超过 3 步；5 分钟内完成的落后不到 2 步。同时跑更多 episode 也能加快训练，但会让样本更陈旧；更短的 episode 则在无此代价下加快训练：在 Vera 上 episode 短 11%，同样陈旧度下训练最多可快 12%。[14](#note-14)
- **更少 GPU 内存闲置**：episode 等待命令结果时，其 KV 缓存仍占着 GPU 内存。在上述训练对比中，沙箱在 Turin 上时，这部分闲置 KV 缓存比 Vera 上大近 50%：占全部在用 KV 缓存的 17.9%，而 Vera 上是 12.1%。
- **更少等待最慢的 episode**：GRPO 把每个 episode 与组内其余对比，因此一个组要等最慢的 episode 完成才能进入训练，即便在完全异步训练中也是如此。在我们的训练里，已完成的 episode 有 38%–52% 的时间在等待其组占用槽位。更快的命令缩短这条尾部，更早释放整组的槽位。

![episode 越长，样本越陈旧](/images/blog/miles-vera-sandboxes/fig6-staleness.svg)

所以在智能体化 RL 中，更快的 CPU 服务器不只是省下跑命令的几秒：它让整次训练运行更高效。

## 结论

用 Miles，我们在 NVIDIA Vera 上端到端跑了智能体化 RL 训练——每个沙箱都在 Vera 上，同步与完全异步两种模式都跑过，且无需修改训练代码。Vera 在只跑一个沙箱时与 x86 相当甚至更好，而负载越重其领先越大：在同一延迟门槛内，一个 socket 承载的负载是当代 x86 的 1.3–2.1 倍。因此在我们测试的任务上、在沙箱机器保持繁忙的条件下，沙箱放在 Vera 上比放在当代 x86 CPU 上快 12%。而推理越快，这件事越重要：我们预计当推理比我们运行中快 8 倍时，差距会扩大到 33%。在 RL 中，更短的 episode 还意味着更新鲜的学习样本与更充分的 GPU 利用，减少闲置内存并减少等待每组中最慢的 episode。

**归根结底，更快的沙箱意味着更快抵达质量。把沙箱放在 NVIDIA Vera 上运行，使用 RadixArk Miles 的团队能在同样时间内完成更多 episode、拿到更多在线策略数据，从而用同样的 GPU 在更短时间内把智能体模型训练到同等质量。随着 SGLang 推理持续变快，这一收益未来只会更大。**

试一试：<https://miles.radixark.com/>

---

1 每台机器都运行同一套沙箱服务（相同的 AgentENV 代码、Firecracker 与客户内核），我们比较的是一个 CPU socket 对一个 socket。一个 Vera socket 有 88 核 176 线程。Turin 是 AWS m8a.metal-24xl，96 核且无同步多线程。Xeon 6 是 AWS m8i.metal-48xl，每 socket 96 核 192 线程。x86 机器使用 AWS 默认设置，Vera 使用 NVIDIA 调优过的启动参数。

2 两种架构的镜像在同一天从同源构建，我们记录了哪些任务在哪种架构上通过及原因。在沙箱服务侧，我们增加了对 Vera 64K 内存页的支持，并为 arm64 构建了 Firecracker。

3 我们比较了该任务训练前半程的 40 个 episode 与后半程的 40 个。早期多数失败来自验证器无法连到 gRPC 服务；后期极少再发生，因此模型确实学会了把服务跑起来。我们检查了每个解出 episode 的命令，没有一条触碰评分文件。

4 后台任务是 SWE-bench 评估（应用参考补丁再跑测试），完成一个就替换一个，两台机器都是每次 176 个。在同样的 176 并发下，Vera 每分钟完成 1,057 次评估，Turin 为 638，因此 Vera 还多承担了三分之二的背景工作。当后台只有 96 个（Turin 的线程数）时，Turin 上跑命令长 44%，而 176 个时长 60%：机器越忙，差距越大。

5 模型是 GLM-4.7-Flash，跑在同一台带 8 张 H200 的 GPU 机器上；GRPO 在每步相同的 4 个 SWE-bench Verified 任务上，每任务 8 个 episode，每 episode 最多 100 轮。两侧到 GPU 机器走不同网络路径，因此我们按每轮等待模型的时长对齐（推理相同，多出的时间即网络）：Vera 上 3.31 秒，Turin 上 3.32 秒。我们比较的是 episode 平均时长而非步时长：每步要等其最慢的几个 episode，波动很大，而 5 步无法分辨几个百分点的差异。episode 时长逐任务对比，Turin ÷ Vera 的 90% 置信区间为 1.04–1.22。

6 两侧都跑了 136 条命令，每条至少 0.3 秒：按每命令中位数，Turin 长 56%；按时间加权，长 54%。

7 这些区间是 Terminal-Bench 2.0、Terminal-Bench 4.0 与 SWE-bench Verified 上的每命令中位数。对比重放真实智能体轨迹与 SWE-bench 参考解。我们让智能体解出 Terminal-Bench 与 SWE-bench 任务并记录每条命令与命令间的思考时间；随后每台机器重放同样的命令，我们检查每条命令的结果与最终奖励是否一致。这比较的是机器，而不是模型某次幸运的运行。使用 AWS 默认设置时，Xeon 6 启用了深度睡眠状态（C6），使多次读文件的命令慢得多；此处所有 Xeon 6 数字都是关闭 C6 后测得。

8 参考机器是 AWS m7i（上一代 Xeon）。每台机器的延迟都除以同一命令在参考机上单独运行的耗时，因此数值可直接比较。每次测试都重复多次。

9 不设延迟门槛时，Vera 的峰值吞吐比 Turin 高 39%–46%。有门槛时差距更大，因为接近满载时 x86 命令已慢到越过门槛。

10 内存也不是瓶颈：一个 Vera socket 可容纳 4,096 个空闲沙箱。连续负载 90 分钟，无失败、延迟也无漂移。

11 该推算假设只有模型思考时间随推理变快而缩短，沙箱内工作（跑命令、验证器等）保持实测值。实践中，更快的推理会更高密度地发命令、让机器更忙，这只会让 Turin 更慢，因此该估计偏保守。

12 解码主要受内存带宽限制，每 GPU 从 H200 的 4.8 TB/s 到 Blackwell 的 8 TB/s，NVIDIA 2026 世代 Rubin 公布约 20 TB/s。FP4 权重字节数是 FP8 的一半。投机解码用 DeepSeek-V3 的多 token 预测把解码提速 1.8 倍（[报告](https://arxiv.org/abs/2412.19437)），NVIDIA 报告在 Blackwell 上为 Llama 4 Maverick 加上 EAGLE-3 等优化后每用户解码快 4 倍（[博客](https://developer.nvidia.com/blog/blackwell-breaks-the-1000-tps-user-barrier-with-metas-llama-4-maverick)）。相乘后，最佳情况下 Blackwell 约 6–13 倍、Rubin 约 15–35 倍。RL 推演可能把这样的收益用于同时跑更多 episode，而非让每个更快，因此这些是上界。

13 KV 缓存数字是每轮上下文长度乘以等命令的时间，来自上述加载的训练运行。另两项来自 Vera 上的 Terminal-Bench 训练。陈旧度取 896 个受训样本各自第一轮的权重，来自 64 个样本在飞的完全异步训练；等待时间占比以每组 8 个 episode 测得，同步与完全异步各测一次。

14 这是估计而非测量。在固定批量下，样本落后多少随在飞 episode 数增长（我们运行中 64 个在飞时约落后 2.75 步，32 个时 1–1.75 步，每步 32 个样本），训练速度等于该数除以每个 episode 的时间。所以在同样陈旧度下，训练速度与 1 ÷ episode 时长成比例，482 ÷ 429 秒给出 12%。它假设 GPU 能跟上，并使用上述同步对比的 episode 时长。
