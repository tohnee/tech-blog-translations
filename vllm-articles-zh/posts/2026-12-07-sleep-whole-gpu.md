---
title: "vLLM 休眠如今把整块 GPU 让给训练器，只留 3 MiB"
title_en: "vLLM Sleep Now Gives the Trainer the Whole GPU, Leaving Just 3 MiB"
date: 2026-12-07
source: https://vllm.ai/blog/2026-12-07-sleep-whole-gpu
crawled: 2026-12-10
translated: 2026-12-22
---

# vLLM 休眠如今把整块 GPU 让给训练器，只留 3 MiB

> 原文：[vLLM Sleep Now Gives the Trainer the Whole GPU, Leaving Just 3 MiB](https://vllm.ai/blog/2026-12-07-sleep-whole-gpu) · vLLM 博客

作者：Zhixin Huo（阿里云）、Nils Matteson（Inferact）、NVIDIA 团队、Ao Shen（Inferact）、Pengrong Xie（上海交大）（按姓氏字母序）

在共置（colocated）RL 中，vLLM 在两次 rollout 之间休眠，把 GPU 让给训练器。vLLM 休眠时留在 GPU 上的任何东西，都是训练器拿不到的内存。我们与 NVIDIA 和阿里云合作，把一套配置——GB300 节点（驱动 610）上 DP4EP4 的 DeepSeek-V4.1-Flash——在一级休眠（level 1 把权重保留在主机内存并丢弃 KV 缓存）期间最繁忙 GPU 上的占用从 **16,730 MiB** 降到了 **3 MiB**。第一个周期之后，休眠耗时 3–6 s、唤醒 4–7 s，准确率没有变化。

[引擎休眠时每块 GPU 的显存](https://vllm.ai/blog-assets/interactive_pages/sleep-whole-gpu-memory-steps.html)

*图 1：休眠时每块 GPU 的显存，DeepSeek-V4.1-Flash DP4EP4。每行建立在前一行之上。*

**如今已进入 vLLM。**已合入 main：API 服务器不再创建 CUDA 上下文（[vllm#67756](https://github.com/vllm-project/vllm/pull/67756)）、`cudaHostAlloc` 备份（[vllm#72037](https://github.com/vllm-project/vllm/pull/72037)）、graph 池释放（[vllm#59909](https://github.com/vllm-project/vllm/pull/59909)）、NCCL 挂起（`--enable-nccl-comm-suspend`）以及面向单节点 TP 的 `CUDACheckpointExecutor`（[vllm#64186](https://github.com/vllm-project/vllm/pull/64186)）。vLLM 中仍未合入：备份与 worker 内存的锁定（[vllm#72093](https://github.com/vllm-project/vllm/pull/72093)、[vllm#67898](https://github.com/vllm-project/vllm/pull/67898)）、锁页中转（[vllm#67899](https://github.com/vllm-project/vllm/pull/67899)）和执行器的 NUMA 绑定（[vllm#67900](https://github.com/vllm-project/vllm/pull/67900)）。下文 DeepSeek 运行所用的 DP + EP 检查点，以及[第 4 步](#第-4-步与-nvidia-一起走向单节点-tp-之外)中的其他配置，需要我们 fork（aoshen02/vllm）中的补丁和仍开放的 NCCL PR。[试一试](#试一试)展示了 main 上能跑什么。

## 这能换来什么

训练器拿回了每一个字节。我们在同样四块 GPU 上用 FSDP2、序列长度 8,192 训练了一个 46B 稠密模型（Qwen3 架构，64 层，隐藏维度 6,144）：

| vLLM 休眠时，每 GPU | micro-batch | 每 GPU tokens/s |
|---|---|---:|
| 16.3 GiB（nightly） | 1 | 3,041 |
| 12.6 GiB（第 1 步的一部分） | 2 | 3,235 |
| 4.8 GiB（第 1 步之后） | 2 | 3,236 |
| 3–129 MiB（第 2 步之后） | 2 | 3,257 |

只要 vLLM 占用不超过 12.6 GiB，micro-batch 2 就能装下，这值 6–7%。释放更多只增加不到 1%。

唤醒也比重启快得多。重启要重新加载权重（135–175 s）并重新捕获 118 个 CUDA graph（79–118 s，每块 GPU 9 GiB）。第一个周期之后，下表中的唤醒只需 2–7 s 并保留 graph；带检查点的第一次唤醒最长 17.1 s。

我们还在一个更小的模型上跑了完整的共置 RL 步：同一批 GPU 上 vLLM TP4 服务 Qwen3-8B、4 rank 的 PyTorch 训练器训练。休眠耗时 1.7 s，唤醒 2.2–3.0 s，且每次权重同步后 vLLM 的对数概率都与训练器一致。

## 第 1 步：释放 vLLM 自己占用的部分（→ 4,887 MiB）

两个 vLLM 修复释放了最繁忙 GPU 上的前 3,779 MiB，其中 3,410 MiB 是只落在 GPU0 上的 CUDA 上下文：API 服务器不再创建 CUDA 上下文（[vllm#67756](https://github.com/vllm-project/vllm/pull/67756)），主机权重备份改用 `cudaHostAlloc` 分配并锁定（[vllm#72037](https://github.com/vllm-project/vllm/pull/72037)、[vllm#72093](https://github.com/vllm-project/vllm/pull/72093)）。一级休眠本就会丢弃工作区并把运行时状态移到主机，因此每块 GPU 上还剩三样东西。图 2 逐一介绍它们。最后一样是 4,887 MiB 的 CUDA 上下文、graph 可执行文件和驱动状态，只能靠检查点或重启释放。

[一级休眠期间 GPU 上还剩什么](https://vllm.ai/blog-assets/interactive_pages/sleep-whole-gpu-step1.html)

*图 2：休眠时一块 GPU 上的各组成部分。*

权重仍在主机上有备份。二级休眠会连它们一起丢弃，训练器则要在每次唤醒时把它们送回来。

## 第 2 步：对每个 worker 做检查点（4,887 → 3 MiB）

CUDA 驱动可以对进程做检查点：它把进程剩余的 GPU 内存复制到主机 RAM，之后再放回相同地址，因此捕获的 graph 仍能工作。vLLM 的 `CUDACheckpointExecutor` 在正常的一级休眠之后对每个 worker 执行这一操作。@AlanFokCo（阿里云）在我们的单 GPU 原型（[vllm#56373](https://github.com/vllm-project/vllm/pull/56373)）之上实现了它（[vllm#64186](https://github.com/vllm-project/vllm/pull/64186)）。

有一个坑。检查点不能包含任何指向另一个进程、GPU 或网卡的东西，比如从其他 GPU 导入的内存，或向网卡注册过的缓冲区。我们把这类东西称为链接（link）。已合入的执行器通过关闭 custom all-reduce、NVLS 和对称内存来避开它们。我们保留了 custom all-reduce 和 NVLS：在 Checkpoint 之前释放这些链接、保留其地址，并在 Restore 之后重建（图 3）。跨节点 NCCL 对称内存仍然必须关闭（见[限制](#限制与下一步)）。

[一个 worker 的检查点与恢复](https://vllm.ai/blog-assets/interactive_pages/sleep-whole-gpu-ckpt.html)

*图 3：一个 worker 的 Checkpoint 与 Restore。*

之后每块 GPU 在 `nvidia-smi` 中显示 3 MiB，但没有进程拥有它。worker 不持有任何 GPU 内存。这 3 MiB（实测 2.5 MiB）是 UVM——NVIDIA 驱动中管理 CPU 与 GPU 共享内存的部分——为该 GPU 保留的状态；只要主机上有任何进程初始化过 CUDA（这里是 vLLM 的检查点辅助程序），它就在那里。空闲 GPU 读数为 0。许多 GPU 会多显示约 128 MiB（我们最初运行时 28 块中有 24 块）；第 3 步会去掉它。

## 第 3 步：去掉 128 MiB 残留（→ 每块 GPU 3 MiB）

多出来的 128 MiB 属于 NVIDIA 的 UVM 驱动。它出现在 GPU 反复读取同一段可分页（未锁页）主机内存时。[为什么有些 GPU 会留下 128 MiB](#为什么有些-gpu-会留下-128-mib)解释了机制。三项改动可以去掉它：

- **锁页中转。** 权重加载器原来对每一层都复用可分页 CPU 缓冲区。[vllm#67899](https://github.com/vllm-project/vllm/pull/67899) 让这些拷贝经由锁页内存中转。有残留的 GPU 从 28 块中的 24 块降到 40 块中的 6 块。
- **worker 上的 NUMA 内存策略**，把每个 worker 的内存绑定到它的 NUMA 节点。在两台主机内存压力很小的节点上，它去掉了其余残留：有策略时 88 块 GPU 中 0 块有残留，无策略时 24 块中 5 块（[结果](#结果)中的第二张表）。在压力最大的两台节点上，严格绑定仍让 40 块中的 3 块留有残留（[结果](#结果)中的第一张表）。[vllm#67900](https://github.com/vllm-project/vllm/pull/67900) 合入后，vLLM 的自动绑定会为检查点执行器设置软策略（见[试一试](#试一试)）。
- **一项驱动设置。** 以 `uvm_disable_sam_migration=1` 加载 `nvidia_uvm`，阻止驱动把普通主机内存搬进 GPU 内存，可以完全去掉残留，即使主机内存压力很大（两台节点上 33 次休眠、全部 132 个 GPU 采样均为 3 MiB）。它需要在每台主机上重新加载模块，vLLM 无法替你完成。

## 第 4 步：与 NVIDIA 一起走向单节点 TP 之外

已合入的执行器覆盖关闭 custom all-reduce 的单节点 TP。我们还需要 DP+EP、跨节点 IB 和 RoCE、MNNVL（NVL72 机架内跨节点的 NVLink）、NVLS（NVLink SHARP 集合通信）、custom all-reduce 以及驱动 580。每一种都以自己的方式破坏检查点。我们把每个失败都缩减成一个小型 CUDA 驱动程序，与 NVIDIA 的 CUDA 和 NCCL 工程师逐一解决，大多数通过在拥有该资源的库中释放并重建资源来修复。

其中一个是驱动 bug：Restore 之后，进程失去对 IMEX——负责 FABRIC 内存（经 MNNVL 跨节点共享的 GPU 内存）中介的 NVIDIA 服务——的订阅，无法分配或导入 FABRIC 内存（[NVIDIA/cuda-checkpoint#64](https://github.com/NVIDIA/cuda-checkpoint/issues/64)）。现已正式发布的驱动 r620 修复了它并支持 MNNVL 检查点。在 610 上，一个非官方的 `LD_PRELOAD` shim（[cuda-ckpt-fabric-restore](https://github.com/aoshen02/cuda-ckpt-fabric-restore)）可以绕过它。

NCCL 现在能自己处理它的部分。其 dev 分支加入了 `ncclCommSuspend(comm, NCCL_SUSPEND_GPU)`（[commit](https://github.com/NVIDIA/nccl/commit/314a8723de1559a1b75e5296ad5c347ffd2ad1b9)），在 Checkpoint 之前释放 peer 映射，之后在相同地址重建。NVIDIA 已用它运行 DeepSeek-V4 TP4。NVLS、带 FABRIC 句柄的 MNNVL 和 GIN（GPU 发起的网络）尚未覆盖。

[每个修复所在的位置](https://vllm.ai/blog-assets/interactive_pages/sleep-whole-gpu-partners.html)

*图 4：每个修复所在的位置及其状态。*

### 带 checkpoint 能跑什么

有下面的补丁，剩下的只是驱动限制：

✅ 已在 vLLM 中端到端测试 · 🧪 仅用驱动 API 或 NCCL 程序测试 · ❌ 被驱动阻塞 · – 未测试

| | 驱动 580 | 驱动 610 |
|---|---|---|
| 单节点 TP | ✅ | ✅ |
| DP + EP | ✅ | ✅ |
| 跨节点 IB / RoCE | 🧪 | ✅ RoCE |
| MNNVL | ❌ | ✅ 需 IMEX shim |
| NVLS | ❌ | ✅ 原型 |
| custom all-reduce | – | ✅ |

补丁均未合入。我们的 vLLM fork 上：[aoshen02/vllm#216](https://github.com/aoshen02/vllm/pull/216)（DP + EP、跨节点 IB）、[aoshen02/vllm#215](https://github.com/aoshen02/vllm/pull/215)（适配大模型的拷贝阶段截止时间）、[aoshen02/vllm#220](https://github.com/aoshen02/vllm/pull/220)（custom all-reduce）、[aoshen02/vllm#239](https://github.com/aoshen02/vllm/pull/239)（NVLink 多播缓冲、融合 all-reduce/mHC）、[aoshen02/vllm#221](https://github.com/aoshen02/vllm/pull/221)（驱动 580）和 [aoshen02/vllm#222](https://github.com/aoshen02/vllm/pull/222)（带 DP 的 Engram all-to-all）。NCCL 侧：[NVIDIA/nccl#2530](https://github.com/NVIDIA/nccl/pull/2530)（IB/GDR）、[NVIDIA/nccl#2533–#2536](https://github.com/NVIDIA/nccl/pulls?q=is%3Apr+author%3Aaoshen02)（MNNVL、peer 导入、驱动 580）和 [NVIDIA/nccl#2537](https://github.com/NVIDIA/nccl/pull/2537)（NVLS），其中一部分可能被 `NCCL_SUSPEND_GPU` 取代。在驱动 610 上，MNNVL 还需要上面的 IMEX shim。

### 面向库作者

DeepEP、NVSHMEM、PyTorch SymmetricMemory 以及向网卡注册内存的 KV connector 都需要同样的释放-重建钩子。驱动错误码很含糊，因此下表只列出我们见过的情况：

| 错误 | 出现场景 | 解决办法 |
|---|---|---|
| Checkpoint 304（610）/ 999（r615） | 旧式 `cudaIpc` 导出 | 释放它，或按文件描述符共享 cuMem 内存 |
| Checkpoint 挂起 | NVLink 多播对象 | 检查点前释放，之后重建 |
| Checkpoint 2（内存不足） | 从未挂起的通信器 | 挂起所有通信器 |
| Restore 2（内存不足） | 导入的 FABRIC 句柄 | 检查点前释放该导入 |
| Restore 1（610）/ 801（580） | 映射的 peer 内存导入 | 检查点前释放 |
| Restore 801（580） | 锁页主机内存 | 在检查点前后注销 |
| 恢复后 FABRIC 800 | IMEX 订阅丢失（驱动 bug） | 驱动 620，或 610 上的 IMEX shim |
| 恢复后 FABRIC 重复导入 400 | 再次导入同一段 FABRIC 内存 | 暂无 |

## 结果

DeepSeek-V4.1-Flash，单 GB300 节点 DP4EP4，每次运行三个休眠/唤醒周期，首次休眠前和每次唤醒后各测一次 gsm8k（1,319 题）。休眠与唤醒时间按周期给出（第一 / 第二 / 第三，多行运行则给第一 / 之后）。`--numa-bind` 是 vLLM 对 worker 做严格 NUMA 绑定的开关。这些运行早于启动时锁定 worker 内存（[vllm#67898](https://github.com/vllm-project/vllm/pull/67898)），因此其首次唤醒显示了它所要解决的慢首次唤醒问题。软件：vLLM nightly 镜像 `vllm/vllm-openai:nightly-153dc046` 加上我们 [aoshen02/vllm:blog-validation-fin9](https://github.com/aoshen02/vllm/tree/blog-validation-fin9)（143e7db7d）的改动，NVIDIA 驱动 610.43.02，Linux 6.14.0-1013-nvidia-64k（64 KiB 页）。

| 配置 | 休眠时每 GPU | 休眠（s） | 唤醒（s） | gsm8k 唤醒前 → 后 |
|---|---:|---|---|---|
| Nightly，一级 | 16,730 MiB（首次休眠） | 6.9（首个周期） | 145（首个周期） | 0.908 → 0.906 / 0.903 / 0.897 |
| + 第 1 步 | 4,887 MiB | 8.5 / 2.0 / 1.8 | 4.4 / 2.3 / 2.2 | 0.912 → 0.911 / 0.904 / 0.904 |
| + 第 2 步（检查点） | **3 MiB**（部分 GPU 上 125–129） | 9.9 / 4.1 / 4.3 | 5.6 / 6.1 / 6.2 | 0.904 → 0.896 / 0.908 / 0.908 |
| + 第 3 步：锁页中转，10 次运行 | **3 MiB**（40 块中 6 块为 129） | 10.8–14.7 / 3.6–5.6 | 4.9–14.0 / 4.6–6.7 | 0.894–0.913 |
| + 第 3 步：锁页中转加 `--numa-bind`，10 次运行 | **3 MiB**（40 块中 3 块为 129） | 9.8–10.9 / 3.1–4.1 | 4.7–13.5 / 4.4–6.5 | 0.895–0.912 |

对 nightly，我们只给出首个周期的内存和时间。它的 145 s 唤醒是[慢的第一次唤醒](#慢的第一次唤醒)最严重的样子：nightly 把主机权重备份放在用 `cudaHostRegister` 注册的可分页内存里，没有东西锁定它们，在 reclaim 把它们老化之后，把 80 GiB 权重拷回 GPU 就很慢。第 1 步锁定的 `cudaHostAlloc` 备份消除了这个问题。保留 129 MiB 的那几次 `--numa-bind` 运行发生在主机内存压力最大的两台节点上。

在另外两台主机内存压力很小的节点上，我们逐次轮换三种 NUMA 策略（gsm8k 用 200 题）。严格（`--numa-bind`）只从 worker 自己的节点取内存；软策略即 vLLM 的自动绑定，优先该节点但可以溢出。

| NUMA 策略 | 运行次数 | 休眠时每 GPU | 休眠（s） | 唤醒（s） | gsm8k |
|---|---:|---:|---|---|---|
| 无 | 6 | **3 MiB**（24 块中 5 块为 129） | 9.9–15.3 / 4.1–5.6 | 5.6–16.6 / 5.1–6.6 | 0.865–0.910 |
| 严格，`--numa-bind` | 14 | **3 MiB**（全部 56 块） | 10.0–15.1 / 3.1–3.8 | 4.8–17.1 / 4.6–6.2 | 0.860–0.920 |
| 软，自动 | 8 | **3 MiB**（全部 32 块） | 11.5–13.6 / 3.4–4.3 | 4.7–6.5 / 4.9–6.8 | 0.855–0.910 |

在完整的 1,319 题上，同一引擎的各次运行之间 gsm8k 波动约 ±0.01–0.02，休眠与否都一样（一个标准误为 0.008）。200 题的运行波动约 ±0.04，有无 NUMA 策略都一样。我们把这些都视为没有变化。

其他配置（带检查点）：

| 驱动 | 配置 | 休眠时每 GPU | gsm8k 唤醒前 → 后 |
|---|---|---:|---|
| 610 | DP8EP8，2 节点，MNNVL | 3–129 MiB | 0.904 → 0.900 / 0.905 / 0.906 |
| 610 | DP8EP8，2 节点，RoCE | 3–129 MiB | 0.898 → 0.908 / 0.901 / 0.903 |
| 580 | TP4 | 3 MiB | 0.904 → 0.908 / 0.897 / 0.904 |
| 580 | DP4EP4 | 3 MiB | 0.898 → 0.901 / 0.898 / 0.895 |

**速度。** 按已合入执行器的要求关闭 custom all-reduce，会让 TP4 解码在并发 1 下慢 41%（每 token 6.02 对 4.26 ms）。[aoshen02/vllm#220](https://github.com/aoshen02/vllm/pull/220) 找回了 custom all-reduce（5.03 ms），[aoshen02/vllm#239](https://github.com/aoshen02/vllm/pull/239) 还保留了融合 all-reduce/mHC 内核，与默认持平（4.20 ms）。

### main 上的第二个模型：MiniMax-M3.1-Flash

我们还在第二个模型上运行了已合入的执行器：单 GB300 节点（驱动 610.43.02）上 TP4 的 MiniMax-M3.1-Flash，使用带三处改动的 vLLM nightly `3d7020db`。`--disable-custom-all-reduce` 现在也会关掉 MiniMax 的融合 MoE-finalize 内核，否则其 NVLink 多播缓冲会让 Checkpoint 挂起（[vllm#71959](https://github.com/vllm-project/vllm/pull/71959)，已合入）。我们加入了第 1 步的锁定 `cudaHostAlloc` 备份（[vllm#72037](https://github.com/vllm-project/vllm/pull/72037)，在该 nightly 之后合入，以及 [vllm#72093](https://github.com/vllm-project/vllm/pull/72093)）。稀疏注意力预热中的一处修复让每个 worker 不再在 GPU 0 上打开 CUDA 上下文（[vllm-project/MSA#54](https://github.com/vllm-project/MSA/pull/54)，开放中）。我们用 BF16 KV 缓存替代了 NVFP4，后者的预填充需要比该镜像更新的 CUDA 工具链。

| 配置 | 休眠时每 GPU | 休眠（s） | 唤醒到首 token（s） |
|---|---:|---|---|
| Nightly + 三处改动 | 一块 GPU 上 3 MiB，三块上 127–129 MiB | 3.1–3.7 | 4.3–6.0 |
| + [vllm#67898](https://github.com/vllm-project/vllm/pull/67898)、[vllm#67900](https://github.com/vllm-project/vllm/pull/67900)、[aoshen02/vllm#215](https://github.com/aoshen02/vllm/pull/215) | 每块 GPU **3 MiB** | 2.6–3.1 | 4.2–4.4 |

每行为五个休眠/唤醒周期，请求以每秒 0.5 个到达。这些节点上一次正常启动需要 270–350 s。每次唤醒后，八个提示词给出与首次休眠前相同的 token、所选 token 的对数概率和 top-5 token，KV 缓存容量没有变化。每次 Checkpoint 和 Restore 在每个 worker 上 0.9–2.0 s 内完成，远在 main 的 30 s 截止时间内。在 custom all-reduce 已关闭的基础上，再关闭融合 finalize 内核使并发 1、8 和 32 下的输出吞吐损失 5.8–6.1%。在 main 上，引擎休眠时客户端断开连接会停掉引擎，[vllm#71958](https://github.com/vllm-project/vllm/pull/71958) 修复了这一点。

### 休眠与唤醒的时间花在哪里

按 rank 计，取上面检查点运行的第 2–3 个周期：

| 阶段 | 时间（s） | 做什么 |
|---|---:|---|
| **休眠** | **4.1–4.3** | |
| 权重拷贝到主机 | 0.75–1.26 | 80 GiB |
| 解除映射、释放 KV 缓存和 graph 池、挂起 NCCL | 0.6–0.8 | |
| Checkpoint | 1.8–2.2 | 拷贝 4.8 GiB 并拆除上下文 |
| **唤醒** | **6.1–6.2** | |
| Restore | 2.2–3.0 | 重建上下文并把 4.8 GiB 拷回 |
| 映射权重内存 | 0.9–1.2 | 532 次 `cuMemMap`/`cuMemSetAccess` 调用 |
| 权重拷贝到 GPU | 0.5–1.1 | |
| 恢复 NCCL | 1.1–1.9 | 重新注册通信器缓冲 |

第一次休眠多花 5–12 s，因为它要分配并锁定主机备份（每块 GPU 86 GB，即 80 GiB）。Restore 的大部分时间用于逐页重访 worker 向 GPU 注册的主机内存（`cudaHostRegister`/`cudaHostAlloc`），因此它随注册的主机内存量增长，而不是随拷贝量增长。有 NUMA 绑定时，权重拷贝单程只需 0.4–0.5 s，而不是 0.5–1.3 s。

第一次唤醒有时很慢：上表中最长 17.1 s，而带检查点的后续唤醒为 4.4–6.8 s。[慢的第一次唤醒](#慢的第一次唤醒)解释了原因。

## 为什么：在 Grace 上 GPU 使用 CPU 的页表

在 Grace 上，GPU 通过 CPU 自己的页表读取主机内存。内核一直在修改这些表项：NUMA 平衡会短暂把它们设为不可访问，以查看谁在访问某个页面；reclaim 会清除其访问标志来找出没人用的页面，这称为老化（aging）。数据没有移动，但 GPU 一侧必须跟上。剩下的两个问题——128 MiB 残留和慢的第一次唤醒——都源于此，每个修复都是为了让内核远离 worker 的内存。

### 为什么有些 GPU 会留下 128 MiB

当 GPU 触到一条刚被 NUMA 平衡或老化修改过的表项时，会触发缺页。UVM 驱动把它当作可分页内存上的普通缺页处理，可能把该页面搬进 GPU 内存。为此它会一次性占用 128 MiB GPU 内存（64 × 2 MiB），并保留到进程退出。NUMA 内存策略能消除 NUMA 平衡这个诱因，因为内核会跳过任何设置了该策略的进程的 NUMA 平衡；但在主机内存压力很大时，老化仍可能触发它。驱动 580 从不出现残留：它总是把缺页的页面放进 CPU 内存。

### 慢的第一次唤醒

第一次休眠会分配数百 GB 主机内存。在内存紧张的节点上，reclaim 随后会把 worker 注册的主机内存老化。唤醒时，Restore 要遍历全部这些内存。对每个老化过的页面，内核会重新设置访问标志并刷新 TLB（页表项的缓存）。在 Grace 上，每次刷新还要等待 SMMU（负责把 GPU 的访问翻译到主机内存）和 GPU 内部的失效完成。在一个测试程序中，把 16 GiB 注册内存老化使 Restore 从 0.41 s 变成 2.43 s。

三件事决定它是否发生：

- **swap。** reclaim 只会老化它能移入 swap 的内存。在一台 swap 已经占满的节点上，首次唤醒从不慢。要给单个容器同样的效果，就不要给它 swap：`docker run --memory X --memory-swap X`。
- **何时锁定。** 锁定（`mlock`）让页面留在内存里，锁定的页面不会被老化，但锁定一个已经老化的页面并不能撤销老化。[vllm#67898](https://github.com/vllm-project/vllm/pull/67898) 在每个 worker 一启动时就锁定其内存。
- **严格绑定。** 它只从 worker 自己的节点取内存，reclaim 也发生在那里；软绑定可以溢出。严格绑定反而更糟：14 次严格绑定运行中有 8 次出现慢的首次唤醒，而 8 次软绑定运行中为 0 次。

## 试一试

要让每块 GPU 只剩 3 MiB 且首次唤醒快，请应用 [vllm#72093](https://github.com/vllm-project/vllm/pull/72093)、[vllm#67898](https://github.com/vllm-project/vllm/pull/67898)、[vllm#67899](https://github.com/vllm-project/vllm/pull/67899) 和 [vllm#67900](https://github.com/vllm-project/vllm/pull/67900)，再加上[第 4 步](#带-checkpoint-能跑什么)中适合你配置的补丁。设置 `VLLM_WORKER_MULTIPROC_METHOD=spawn` 让 vLLM 把 worker 绑定到其 NUMA 节点，Docker 中加上 `--cap-add SYS_NICE` 和 `--ulimit memlock=-1`。日志中应出现 `numactl --cpunodebind=N --preferred=N`。如果主机有 swap，也让容器不用 swap 运行（`--memory X --memory-swap X`）。主机内存压力很大时，再以 `uvm_disable_sam_migration=1` 加载 `nvidia_uvm`。

如今 main 上能跑的是不带专家并行的单节点 TP，驱动 610。大模型可能触到 main 的 30 秒 Restore 截止时间（见 [aoshen02/vllm#215](https://github.com/aoshen02/vllm/pull/215)）。执行器在启动时检查下面的 NCCL 与 all-reduce 设置，并点名缺失项；在 [NVIDIA/nccl#2537](https://github.com/NVIDIA/nccl/pull/2537) 合入之前 NVLS 保持关闭：

```bash
export VLLM_SERVER_DEV_MODE=1 NCCL_IB_DISABLE=1 NCCL_NVLS_ENABLE=0 \
  NCCL_CUMEM_ENABLE=1 NCCL_CUMEM_HOST_ENABLE=0 VLLM_USE_NCCL_SYMM_MEM=0 \
  VLLM_ALLREDUCE_USE_SYMM_MEM=0 VLLM_ALLREDUCE_USE_FLASHINFER=0 \
  VLLM_ALLREDUCE_USE_FLASHINFER_PCIE_IPC=0 VLLM_FLASHINFER_ALLREDUCE_BACKEND=trtllm
vllm serve deepseek-ai/DeepSeek-V4.1-Flash --tensor-parallel-size 4 \
  --enable-sleep-mode --enable-nccl-comm-suspend --disable-custom-all-reduce \
  --distributed-executor-backend vllm.v1.executor.cuda_checkpoint_executor.CUDACheckpointExecutor
```

服务器起来后，在另一个 shell 里执行：

```bash
curl -X POST 'localhost:8000/sleep?level=1'
curl -X POST 'localhost:8000/wake_up'
```

## 限制与下一步

- **驱动限制。** Restore 之后，进程无法再次从另一节点导入同一段 FABRIC 内存（错误 400），带 peer 访问映射的 FABRIC 内存无法恢复，因此跨节点 NCCL 对称内存必须保持关闭。
- **范围。** 这是同一主机上的就地休眠，不是迁移。NCCL 计划支持 CRIU（Checkpoint/Restore In Userspace）并在另一节点恢复。
- **没有驱动设置时的残留。** 主机内存压力很大时，仅靠 NUMA 策略仍可能在 GPU 上留下 128 MiB。
- **偶发的慢首次唤醒。** 启动时锁定 worker 内存后，四台节点上的 32 次运行中仍有 2 次首次唤醒慢，我们还没找出哪些页面先被老化。不用 swap 运行可以完全避免老化。
- **下一步。** 合入 vLLM PR，把 NCCL 侧迁移到 `NCCL_SUSPEND_GPU`，并在驱动 580 上跑跨 IB 的 DP8EP8。

## 致谢

感谢 [@penguin-wwy](https://github.com/penguin-wwy)（Wizard Intelligence Learning Lab，WILL）提出最初的 issue（[vllm#59055](https://github.com/vllm-project/vllm/issues/59055)），并感谢 vLLM 维护者的评审。

## 附录：细节

**运行时状态。** 它保持卸载状态（每 GPU 主机内存 438 MiB），因为它把临时缓冲与启动时构建的常量混在一起。其中 168 MiB 从不变化，247 MiB 是填充的 CUDA graph 行会读取的逐步索引缓冲，因此丢弃它们需要在唤醒时清零，并改动每个注意力后端，最多只为省 247 MiB 主机内存。

**128 MiB 残留从哪里来。** 我们通过拦截 `cudaMemcpyAsync` 找到了加载器的拷贝：`copy_` 中转的路由专家分片和 MXFP8 scale 加载器的 `repeat_interleave` 构建了可分页 CPU 临时对象，分配器对每一层都返回相同地址。改用锁页中转后，其余残留来自 worker `malloc` 堆里的小型可分页张量：每个 worker 在启动期间对可分页内存发生约 7,700 次 GPU 缺页，在有残留的 GPU 上，其中一次拿走了 128 MiB。确切数量 125–129 MiB 是 2.5 MiB 驱动状态加上批量中每个未用块 2 MiB。对测试缓冲清除访问位（`madvise(MADV_COLD)`）可在 24 块中的 24 块 GPU 上复现；把其页面移到另一个 NUMA 节点则不能（24 块中 0 块）。从进程启动就锁定内存没有帮助（8 块中 2 块），因为 NUMA 平衡也会扫描锁定的内存。在另外两台压力很大的节点上（页缓存 630–670 GB），未绑定的 worker 在 24 块中的 5 块上留下残留，严格绑定 24 块中 0 块，软绑定 24 块中 1 块。使用 `uvm_disable_sam_migration=1` 时，测试程序在 16 块中 0 块上留下残留（对照组 16 块中 15 块），完整设置在两台节点的全部 33 次休眠中都是 3 MiB，gsm8k 和耗时没有变化。

**为什么驱动 580 没有残留。** 两款驱动都以 CDMM 模式运行 Grace 内存，由驱动管理 GPU 内存，而不是把它作为 NUMA 节点交给 Linux。在驱动 580 中，UVM 的缺页路径总是为缺页选择最近的 CPU 节点（`uvm_ats_faults.c`）；驱动 610 可能选择 GPU 内存。

**慢首次唤醒的实测。** 在不锁定主机备份或 worker 内存的情况下，带检查点的首次唤醒耗时 18–24 s，nightly 上为 145 s。用 bpftrace 以 499 Hz 采样驱动的检查点线程，两次慢运行（16.9 和 15.9 s）在 CPU 上花了约 10 s，66% 的额外样本落在标志重置与 TLB 刷新路径（快速运行中一个也没有）。在 16 GiB 测试中，失效次数从 1.78 万升到 28 万，约每 64 KiB 页一次。同样的老化过程在 swappiness 0 下（即内核在 swap 占满时的行为）让 Restore 保持 0.42 s。从不慢的节点其 8 GB swap 已占满；慢的节点有 7.6 GB 空闲；没有任何 worker 页面被换出。先锁定后老化得到 0.40 s；先老化后锁定得到 2.45 s。vllm#67898 的第一版在首次休眠时才锁定，28 次首次唤醒中 3 次仍慢；启动时锁定（`mlockall(MCL_CURRENT | MCL_FUTURE | MCL_ONFAULT)`，还覆盖检查点镜像）在慢节点上得到 4/4 次快速运行。严格绑定让 `numa_miss` 接近 0，因此所有 reclaim 都发生在一个节点上。

**Restore 的时间花在哪里。** 每次恢复在每个 worker 上发生约 900 万次次级缺页（四个 worker、三次恢复的一次运行共 1.072 亿次，六个被追踪运行的偏差在 0.1% 以内），每次都在 1 µs 以内重建一个已在内存中的页面的页表状态。其中 69% 落在 DeepSeek-V4.1 的 Engram 内存模块的两张表上，它们保存在 `/dev/shm` 的主机内存中（94 GiB，用 `cudaHostRegister` 注册），30% 落在 `cudaHostAlloc` 缓冲（如权重备份）上。

**带检查点的解码速度。** 并发 1、驱动 610 下每输出 token 时间（TPOT），检查点对默认：带 custom all-reduce 和融合 all-reduce/mHC 的 TP4 为 4.20 对 4.26 ms（aoshen02/vllm#239）；原型：带 NVLS 的 TP4 为 5.60 对 5.60 ms，保留 Engram peer 交换的 DP4EP4 为 7.15 对 7.13 ms（另一个原型；aoshen02/vllm#222 会把它关掉）。关闭 custom all-reduce 时，TP4 为 6.02 ms。

**自动 NUMA 绑定。** 它起初没有生效，原因有三个：Docker 默认的 seccomp 配置会屏蔽 `get_mempolicy` 和 `set_mempolicy`（`--cap-add SYS_NICE` 可以放开）；它需要 `spawn` 启动方式；而且它只接受 `mp` 和 `uni` 两个执行器名称，[vllm#67900](https://github.com/vllm-project/vllm/pull/67900) 把它扩展到了其子类。否则 vLLM 会记录 "Automatic NUMA binding unavailable on this host" 并以未绑定状态启动。没有 vllm#67900 时，`--numa-bind` 用严格绑定同样能达到 3 MiB，但主机内存紧张时会有更多慢首次唤醒。