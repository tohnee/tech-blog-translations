---
title: "迈向任意 NVIDIA GPU 组合上的零失配 RL"
title_en: "Toward Zero-Mismatch RL on Any Mix of NVIDIA GPUs"
date: 2026-12-18
source: https://vllm.ai/blog/2026-12-18-zero-mismatch-gb200-h200-deepseek-v41
crawled: 2026-12-22
translated: 2026-12-23
---

# 迈向任意 NVIDIA GPU 组合上的零失配 RL

> 原文：[Toward Zero-Mismatch RL on Any Mix of NVIDIA GPUs](https://vllm.ai/blog/2026-12-18-zero-mismatch-gb200-h200-deepseek-v41) · vLLM 博客

作者：Zhen Guo（NVIDIA）、Qiaorui Chen（NVIDIA）、Yan Bai（NVIDIA）、Ao Shen（Inferact）

[#reinforcement-learning](https://vllm.ai/blog/tags/reinforcement-learning)[#deepseek](https://vllm.ai/blog/tags/deepseek)[#hardware](https://vllm.ai/blog/tags/hardware)[#performance](https://vllm.ai/blog/tags/performance)

大规模强化学习（RL）严重受限于 GPU 容量——尤其是主导墙钟时间的 rollout 生成。在真实生产集群中，团队很少能拥有一种最新一代 GPU 的无限同构池。务实的做法是**把手头所有 GPU 都池化起来**：在 Blackwell（**GB200**）上跑策略训练，同时把充裕的 Hopper（**H200** / **H20-3e**）产能投入 rollout。

直到现在，团队一直对异构 RL 敬而远之，担心**数值精度与训练-推理失配**——这份担忧并非多余。在分离式 RL 中，**权重滞后**带来平滑漂移，普通重要性采样即可轻松处理；而跨 GPU 或算子后端的**内核失配**会制造尖刺状分歧，破坏策略梯度更新的稳定性。不同代际和 SKU 的 GPU 在 Tensor Core 舍入与归约顺序上各不相同（也普遍被怀疑在特殊函数单元上同样如此）——因此即使权重完全一致，也可能悄悄产生不同的 token 概率。

我们的目标是移除这道数值屏障：**把严格的 `0 bit diff` 前向对齐扩展到混合 NVIDIA GPU 机群，让团队在不牺牲精度的前提下安全池化异构硬件**，同时用无损增量压缩解决跨集群权重传输。使用完整的 **552B DeepSeek-V4.1-Flash** 检查点，本文走读我们的硬件真值测量（跨 8 款在售 GPU、7 个 SM 架构的 Tensor Core 一致性，以及跨 8 个 SM 架构的 SFU 一致性）、GB200 ↔ H200 上的两条跨代路线、同代 H20-3e ↔ H200 验证，以及硬件无关的跨集群增量权重同步。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/gb200-h200-xarch-fig1-rl-loop.html)

*图 1：解耦异构 RL 验证总览——前向比特一致（`0/240` 位置，`0/480` 全词表张量）在 8× H200 `DP8` ↔ 8× GB200 `PCP8` 上验证；硬件无关的 `sparse_disk/2`（变更张量负载压缩 `6.33×`）在另一个独立的 552B 40 层 2 步 RL 检查点上单独验证（[全屏打开](https://vllm.ai/blog-assets/interactive_pages/gb200-h200-xarch-fig1-rl-loop.html)）。*

---

## 1. 硬件真值：哪些原生一致、哪些不一致

在尝试让两块不同 GPU 逐位对齐之前，不能靠猜——必须直接探测芯片，测量每条指令的真实输出。

### 1.1 为什么两块 GPU 在同一矩阵乘上有分歧：`(G, F)` 模型

为什么同一条矩阵乘在不同 GPU 架构上常常差 1 个比特？因为 Tensor Core 累加不是无限精度：硬件把每 `G` 个精确乘积分成一组，把它们的指数与累加器 `C` 对齐，**只保留 `F` 个小数位、其余向零截断**，以整数求和后写回 `C`。在**8 款在售数据中心 GPU、跨 7 个 SM 架构**（**A100 `SM80` / A10 `SM86` / L40S `SM89` / H100 与 H200 `SM90` / B200 `SM100` / B300 `SM103` / RTX PRO 6000 `SM120`**，约 1,515 万次比特级输出比较）上，每条 Tensor Core 指令都符合这条统一的 `(G, F)` 规则：`(G, F)` 相同的指令逐位一致；任一不同，输出就可能分歧。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/gb200-h200-xarch-fig2-tensor-core.html)

*图 2：8 款在售 GPU / 7 个 SM 架构（`SM80–SM120`，H100 与 H200 同为 `SM90`）上的 Tensor Core 比特等价类与统一的 `(G, F)` 块定点模型（[全屏打开](https://vllm.ai/blog-assets/interactive_pages/gb200-h200-xarch-fig2-tensor-core.html)）。*

由此立刻得到两条硬件结论：

- **同家族 Blackwell（`B200 / B300 / SM120`）**：硬件共享相同的等价类——只要锁定 K 分块、归约顺序和指令 `kind`，原生 FP8 / MXFP8 / MXFP4 即可以全速逐位一致。
- **跨代 Hopper ↔ Blackwell（`H200 ↔ GB200`）**：原生 FP8 处于完全不同的精度档位——Hopper 保留 **13 个小数位**（输出按 14 位截断），Blackwell 保留 **25 个小数位**，因此原生 FP8 无法直接对齐。虽然两代共享同一 FP16/BF16 等价类（`F=25`），第 2 节会说明，真实的端到端加速仍然严重依赖 scale 布局、转换开销和非 GEMM 时间。

### 1.2 破除 SFU / MUFU 迷思：8 个 SM 架构上完全一致

跨 GPU 漂移常被归咎于硬件特殊函数单元（**SFU**，在 NVIDIA SASS 中称 **MUFU**）的 `exp / rsqrt / sin / cos / tanh`。在固定的 CUDA/驱动工具链下（`--fmad=false`、不开 `--use_fast_math`、固定 FTZ/舍入模式），对 **8 个公开 SM 架构（`SM75` Turing 到 `SM120` Blackwell）**穷举测试每一个 FP32 的 `2^32` 和 FP16/BF16 的 `2^16` 比特模式（含 NaN），覆盖 **41 条 PTX `.approx` 硬件 MUFU 指令、`rcp.f64` 和 CUDA 数学库函数（`expf`/`logf`）**，结果表明：

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/gb200-h200-xarch-fig3-sfu-parity.html)

*图 3：8 个公开 SM 架构（`SM75–SM120`）上 41 条 PTX `.approx` 与数学算子的穷举一致矩阵，以及 NVIDIA 跨代 vs 跨厂商的边界（[全屏打开](https://vllm.ai/blog-assets/interactive_pages/gb200-h200-xarch-fig3-sfu-parity.html)）。*

- **在指令受到支持的范围内，每条被测算子在全部 8 个 SM 架构上对所有输入都产生逐位一致的输出**（注意 `ex2/tanh.bf16x2` 在 `SM75–SM89` 上不可用，而 B300 `SM103` 把 `f16x2/bf16x2 ex2` 打包成一条指令但保持逐位一致）。硬件 MUFU `.approx` 算子在芯片层面就是一致的；只要 CUDA 工具链、驱动和浮点标志固定，库函数（`expf`/`logf`）和 `rcp.f64` 也逐位一致。
- **SFU 不是 NVIDIA 跨代漂移的元凶**——非确定性归约顺序（Stream-K / Split-K / 原子操作）、Tensor Core 累加器精度和后端派发才是。
- **工程边界**：由于 PTX 对 SFU 逼近和 Tensor Core 舍入都官方*未加规定*，**NVIDIA 跨代**技术栈可以安全复用原生 MUFU，只需在每次 CUDA/驱动/SKU 更新时用几秒钟的穷举 CI 扫描把关。跨不同 GPU 厂商时，硬件 SFU 查找表不同，因此仍需要 0-SFU 软件多项式。

---

## 2. 完整 552B DeepSeek-V4.1-Flash：GB200 ↔ H200 的两条路线

在完整 552B DeepSeek-V4.1-Flash 检查点（40 层、384 个路由专家、词表 129,280）上，我们在 8× H200 与 8× GB200 上以纯默认 `DP8/EP8` 评估了两条跨代对齐策略。*（当前范围只覆盖前向比特一致与跨架构服务成本——独立的 Megatron 反向和 GB200 ↔ H200 权重更新尚未运行；完整方法与范围细节见[附录 B](#附录-b方法归因细节与完整表格)。）*

### 路线 A：对称统一协议（完整 552B 达成 `0 bit diff`）

由于 H200 与 GB200 在原生累加长 FP8 归约时存在分歧，路线 A 把矩阵乘拆成 **`K=32` 块**：每块计算一个共享语义的 FP32 点积，再乘以块 scale 并以固定顺序按标准 FP32 跨块累加。因为每块的算术契约在两块 GPU 上一致，输出逐位一致——**完全跑在浮点 Tensor Core 上，NVIDIA 跨代完全不需要 INT8**：

- **稠密（`MXFP8 × MXFP8`）**：H200 把 E4M3 在片上提升为 FP16 并跑两遍 `wgmma.f16`；GB200 跑 `mma.sync.e4m3`，产生逐位一致的 `K=32` 块结果。
- **MoE（`MXFP4 × MXFP8`）**：H200 把 FP4 在片上解包为 FP8 并跑 `mma.sync.e4m3`；GB200 跑带硬件 `block_scale` 的第五代 `tcgen05`。
- **非 GEMM**：固定 `CHUNK_KV=256` 的确定性稀疏 MLA、固定升序 rank 的 EP combine，以及原生 MUFU。

**一致性结果**：SM90 与 SM100 之间 `101/101` 个算子 SHA-256 摘要一致；**8× H200（`DP8`）↔ 8× GB200（`PCP8` teacher-forced 预填充）**达到 **`0/240` 位置差异、`0/480` 全词表（129,280 维 FP32）张量差异**，以及 `0/12` 个 CP8 重排差异。*（关于共享路径 `0 bit diff` 与无限精度精确舍入的区别，见[附录 A](#附录-a数值契约与-1-ulp-见证)的 1-ULP 见证。）*

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/gb200-h200-xarch-fig4-xarch-tpot.html)

*图 4：完整 552B 纯默认 `DP8/EP8` 跨架构 TPOT，相对各集群自身 `BI=0` 基线（`100%`）。在图内切换表格（或见附录 B）查看实测输出吞吐降幅（[全屏打开](https://vllm.ai/blog-assets/interactive_pages/gb200-h200-xarch-fig4-xarch-tpot.html)）。*

- **当前代价**：跨架构 TPOT 相对纯默认 `BI=0` 增加 **`+50.7%` 到 `+147.9%`**（纯解码 `pr=8/32/64`：H200 `+55.4% / +59.0% / +84.7%`，GB200 `+74.8% / +111.7% / +147.9%`；实测输出 TPS 下降 `-35.9%` 到 `-71.6%`），**尚未达到 `≤ 20%` 的目标**。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/gb200-h200-xarch-fig5-sweepline-roofline.html)

*图 5：`pr=64`（`agg=512`）时同一 trace 的 40 层独占步归因——(A) H200 单 rank（`DP8/EP8` 的 `rank 7`）Sweep-Line；(B) GB200 8-rank 均值的全步独占分解，其中非 GEMM 已占 `17.49 ms`（[全屏打开](https://vllm.ai/blog-assets/interactive_pages/gb200-h200-xarch-fig5-sweepline-roofline.html)）。*

- **时间实际花在哪（两个反直觉发现）**：
  - **H200——表面上的通信变慢其实是掉队者偏斜**（`32.24 → 55.99 ms`，`+23.75 ms`）：`MoE（+12.34 ms）` + `Dense（+5.79 ms）` + `EP（+3.84 ms）`合计占 **`92.5%`**。表面上 EP 通信增长 3.84 ms，但一次 8-rank 屏障对照实验证明 fabric 并没有变慢——更慢的 MoE 内核拉大了 rank 间到达偏斜（`+5.01 ms`），让更快的 rank 干等最慢的那个。
  - **GB200——只加速 GEMM 到不了 `≤ 20%`**（`14.079 → 35.404 ms`，`+21.325 ms`）：GEMM 只占该步的一半（`17.91 ms`），而**非 GEMM 一项就吃掉 `17.49 ms`**（`Attention/KV/Indexer` 5.44 ms、`EP/DP Comm` 4.44 ms、`mHC/Norm/Q/Aux` 4.37 ms——其中 `mHC/Norm/Engram` 2.42 ms、`Quant/Aux` 1.95 ms——外加 `3.23 ms` 的 `Other/Overlap/Idle`）。即使 GEMM 免费，该步也到不了 `+20%` 以内——而且我们的 40 层两遍 FP16 Dense 微基准因 scale/布局开销反而更慢（见附录 B）。缩小差距需要统一 GEMM 布局与非 GEMM 路径的协同优化。

### 路线 B：非对称仿真（保持 H200 高速，让 GB200 模仿 H200）

一个诱人的替代方案是**让 H200 原封不动地跑全速生产版 `humming 0.1.20`**（只关闭非确定性的 Stream-K，预填充代价 `+0.7%`），让更快的 **GB200 在软件里复现 Hopper 的低精度 K32 截断**。我们在单个 EP 分片（`48/384` 个专家）上用真实 552B `layers.6` 权重加合成高斯激活把这条路推到了极限：

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/gb200-h200-xarch-fig6-route-b-humming.html)

*图 6：路线 B 结果——(A) 五代 K256 内核冲刺，收窄了与原生 UTCMMA 差距的 `76.7%`；(B) Layer-6 单 EP 分片重放 vs GB200 的芯片截断下限（[全屏打开](https://vllm.ai/blog-assets/interactive_pages/gb200-h200-xarch-fig6-route-b-humming.html)）。*

- **为什么我们为训练否决了路线 B**：五代内核优化把仿真提速 `2.90×–3.48×`、保持严格 `0 / 8,581,120` BF16 差异，但小批 `bs8` 仍慢 **`3.36×`**，大批 `prefill` 慢 **`18.23×`（对 UMMA 为 `36.37×`）**。由于 Blackwell 的 `tcgen05` 没有模仿 Hopper 更粗截断的硬件模式，仿真只能落到 CUDA Core 上，且已达到 **GB200 芯片截断上限的 `71.6%`**（预填充绝对下限约 `12.8 ms`）。RL 训练器的前向天生就是大批预填充，软件调优无法突破这堵硬件墙——**路线 A 是跨代对齐唯一可行的前进道路**。

---

## 3. 同代 Hopper 跨 SKU：8× H20-3e ↔ 8× H200

混合**同一 GPU 代际的不同 SKU** 则简单得多。我们验证了 **141 GB HBM3e H20-3e** 与 **141 GB H200** 之间的完整 552B 一致性*（注意：标准 **96 GB H20** 的原生批验证仍在进行中；H20-3e 不能替代标准 H20 的签核）*：

- **一致性**：在原生批量 `TP8/EP8` 和 `DP8 ↔ PCP8` 下，**只要两个 SKU 运行相同的构建、模式和算子后端，输出就逐位一致**——`101/101` 个算子摘要一致，三种被测模式下全部 `3,072/3,072` 个选中位置一致，并且 `CROSS_ARCH=1`（`DP8 ↔ PCP8`）下的全部 **`600/600` 个全词表（129,280 维）捕获文件**按 SHA-256 与 H200 一致。混用模式或后端则全部 `3,072` 个位置立即分歧。
- **服务成本**：在当前跨架构构建、`8K→1K (agg=64)` 下，实测 E2E 输出吞吐在 H20-3e 上从 `2,318.0` 降至 `687.5 tok/s`（`-70.3%`），在 H200 上从 `3,849.2` 降至 `1,215.5 tok/s`（`-68.4%`）；完整三臂分解与稳态窗口速率见[附录 B](#附录-b方法归因细节与完整表格)。

---

## 4. 跨集群增量权重同步：`sparse_disk/2`

异构或跨集群 RL 无法共享 GPU 上的 CUDA IPC，而每步传输完整 552B 检查点会拖停训练。幸运的是，**一次 RL 步之后，近一半的模型张量完全不变，变化的权重通常也只翻转最低几位**。受 Baseten 比特 XOR + Zstd 增量权重同步设计启发（[Optimizing Delta Weight Syncs for Managed Rollouts](https://www.baseten.co/blog/optimizing-delta-weight-syncs-for-managed-rollouts/)、[The Fastest Delta Weight Syncs in the World](https://www.baseten.co/blog/the-fastest-delta-weight-syncs-in-the-world/)），并直接构建于 vLLM 上游 `sparse_disk` 后端（[vllm#69112](https://github.com/vllm-project/vllm/pull/69112)）之上，我们在 [aoshen02/vllm#373](https://github.com/aoshen02/vllm/pull/373) 中实现了 **`sparse_disk/2`**——一种**硬件无关**的字节级增量格式，并在一个**独立的 8-GPU 552B 40 层 2 步 RL 循环**（区别于上文 GB200 ↔ H200 前向研究）中单独验证了其 4 阶段流水线：

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/gb200-h200-xarch-fig7-delta-weight-load.html)

*图 7：`sparse_disk/2` 四阶段流水线、一个解耦 552B 40 层 2 步 RL 循环上全部 8 个 EP rank 的变更张量总负载压缩（`48.81 → 7.71 GiB`，`6.33×` 无损负载缩减），以及 `8/8 EP` 零 SHA 失配门（[全屏打开](https://vllm.ai/blog-assets/interactive_pages/gb200-h200-xarch-fig7-delta-weight-load.html)）。*

1. **块级比特 XOR + 自适应 `dense_fallback`**：冻结的 Engram 嵌入表先经 `frozen_prefixes` 排除（不在 `15,590` 个发布张量之内）。在 `15,590` 个发布张量中，**`7,328` 个（`47.0%`）未变化、直接跳过**——包括主导原始检查点字节的多数未路由 MXFP4 专家权重。对其余 `8,262` 个变化张量，新旧权重异或后几乎所有高位字节归零——稀疏更新存 32B 块坐标，稠密更新则回退到整张量 XOR 以避免索引膨胀。
2. **无损 `SDZ1`（Zstd）流式压缩**：流式 Zstd 把全部 8 个 EP rank 上 `8,262` 个变化张量的 **`48.81 GiB`** 原始总负载（以 40 层 × 8 rank 的 `320` 个逐层 EP 分片加 `1` 个 rank-0 常驻分片 = 共 **`321` 个 `.sdz` 分片**导出）无损压缩到 **`7.71 GiB`**（**变更张量负载压缩 `6.33×`**）。
3. **两阶段后台暂存（`stage_only` → `publish_diff`）**：rollout worker 在后台解码到来的增量分片，并在步边界原子切换权重。
4. **失败关闭的三重 SHA-256 门**：每次重载都在全部 `8/8` 个 EP rank 上校验 `base`、`target` 和 `gpu_post_reload` 三个 SHA-256 摘要，**0 次 SHA 失配**。

---

## 5. 协议选择与三条关键工程经验

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/gb200-h200-xarch-fig8-protocol-tree.html)

*图 8：按硬件亲近度选择三层协议——同代（保持原生）、NVIDIA 跨代（统一 FP 协议 + 原生 MUFU）、跨厂商（可结合整数锚点 + 0-SFU 多项式）（[全屏打开](https://vllm.ai/blog-assets/interactive_pages/gb200-h200-xarch-fig8-protocol-tree.html)）。*

除图 8 的三层地图外，扩展到 552B 时最要紧的是三个实战陷阱：

1. **先消除单块 GPU 上的隐藏非确定性，再跨 GPU 对齐**：动态 Stream-K、依赖 M 的 Split-K（如 `deep_gemm.mega_mhc` 在 `M>=200` 时切换）和原子 scatter（`do_finalize=True`）即使在单块 GPU 内也会破坏确定性。先在所有批大小上锁死分块与归约顺序。
2. **锁死编译器标志与带符号零边界**：强制 `--fmad=false` / `-ffp-contract=off`，禁止 `--use_fast_math` 和 `--ftz=true`，使用固定升序 rank 的集合通信，并规范化 `-0.0 → +0.0`。
3. **把未规定的硬件行为变成几秒钟的 CI 门**：由于 PTX 对 Tensor Core 舍入和 SFU 逼近*未加规定*，请在每次驱动、CUDA 或 SKU 升级时自动运行 Tensor Core 探测和穷举 SFU 扫描。

---

## 代码与可复现性

- **vLLM 跨架构（`SM90 ↔ SM100`）+ Hopper BI + `sparse_disk/2`**：[vllm-project/zero-mismatch-rl@`vllm/deepseek-v4.1-flash-xarch`](https://github.com/vllm-project/zero-mismatch-rl/tree/vllm/deepseek-v4.1-flash-xarch)（固定于 `vllm-project/vllm@203b1554d0` / `vLLM 0.35.0rc1`）
- **路线 B 独立基准（K256 / Layer-6 重放）**：[vllm-project/zero-mismatch-rl@`perf/deepseek-v4.1-flash-humming-k256`](https://github.com/vllm-project/zero-mismatch-rl/tree/perf/deepseek-v4.1-flash-humming-k256)
- **案例笔记**：[vllm-project/zero-mismatch-rl `xarch-gb200-h200.md`](https://github.com/vllm-project/zero-mismatch-rl/blob/main/cases/deepseek-v4.1-flash/xarch-gb200-h200.md)
- **增量权重同步（`sparse_disk/2`）PR**：[aoshen02/vllm#373](https://github.com/aoshen02/vllm/pull/373)（扩展 [vllm#69112](https://github.com/vllm-project/vllm/pull/69112) 中的上游 `sparse_disk`）

## 致谢

我们感谢 **Baseten** 团队开创并分享了面向托管 RL rollout 的比特 XOR + Zstd 增量权重同步架构（[Optimizing Delta Weight Syncs for Managed Rollouts](https://www.baseten.co/blog/optimizing-delta-weight-syncs-for-managed-rollouts/)、[The Fastest Delta Weight Syncs in the World](https://www.baseten.co/blog/the-fastest-delta-weight-syncs-in-the-world/)），它直接启发了第 4 节的 `sparse_disk/2` XOR + Zstd 格式。我们也感谢 **Shuolei Wang**（`@ShuoleiWang`）和 **Aravind Kurapati**（`@AravindKurapati`）设计并上游了 vLLM 的 `sparse_disk` 权重传输引擎（[vllm#69112](https://github.com/vllm-project/vllm/pull/69112)、[#61083](https://github.com/vllm-project/vllm/pull/61083)）。

---

## 附录 A：数值契约与 1-ULP 见证

有必要区分**跨架构 `0 bit diff`**、**在所选算术路径上达成一致**和**数学无限精度的精确舍入（`0 ULP`）**。路线 A 保证两块 GPU 在所选 `K=32` 浮点算术路径上逐位一致，而不是无限精度的精确点积：

在一个用真实 layer-0 `wq_a` 权重加合成 BF16 激活构造的见证用例中，只有第一个 `K=32` 块非零，该非零块的全部 **32 种激活字节编码**都无损通过生产量化器。然而**在操作数量化之后**，精确的缩放整数点积是 `−23.0625014...`（最近 BF16 为 **`−23.125`**，`0xc1b9`），而 H200 与 GB200 都返回 **`−23.0`**（`0xc1b8`，差 1 ULP）。这 1-ULP 的差距产生于量化之后，证实两块 GPU 是在所选的硬件算术语义上彼此逐位一致，而不是与某个无限精度的基准一致。

---

## 附录 B：方法、归因细节与完整表格

### B.1 方法与范围披露

- **纯默认基线**：所有 `BI=0` 基线 100% 使用 vLLM 默认值（`FULL_AND_PIECEWISE` 可断开 CUDA Graph、`kv=auto`、零 CLI 覆盖）；`BI=1` 与跨架构模式只切换环境标志。所有 `DP8` 解码运行经服务器调度日志验证在 `pr=8/32/64`（`agg=64/256/512`）下逐 rank 饱和。
- **GB200 ↔ H200 范围**：仅验证前向一致性（`8× H200 DP8`，每 rank 51 个默认 graph 对 `8× GB200 PCP8` teacher-forced 预填充；`548` / `516` 次全 graph 重放外加 `0/12` 个 CP8 重排差异）。独立的 Megatron 反向和 GB200 ↔ H200 权重同步尚未运行。
- **归因与微基准细节**：H200 Sweep-Line 来自 8-rank `DP8/EP8` 部署中 `rank 7` 在同一 trace 窗口内的数据（`11` 个 `BI=0` / `12` 个 `BI=1` 解码步；Attention 快了 `0.21 ms`，`7.22 → 7.01 ms`；H200 缺少硬件性能计数器访问，因此该拆分是经验性 trace 分解而非已证实的芯片下限）；GB200 归因对 `14` 个 `BI=0` / `12` 个 `BI=1` 解码步取全部 8 个 rank 的平均。在 GB200 40 层扩展规模 Dense 微基准（`pr=64`）上，一个与 H200 匹配的两遍 FP16 候选（先 `D=0` 后 `D=1`）耗时 `14.73 / 16.13 ms`，而当前 `K=32` 路径为 `10.01 ms`（独立的 `D=0` 两半在 `17,113/49,152` 个输出上分歧）。路线 B 的最佳内核使用零溢出流式 `f2i_stream` + 非对角 `tcgen05` `HMNMX2` 混合派发，达到 GB200 `F2I.RZ` 上限（`98B K32-slabs/s`）的 `71.6%`。
- **H20-3e 子范围**：在每个 SKU 内部，同引擎 autograd DAPO 评分逐模式验证 `0 / 12,288`（合计 `0 / 36,864`，`KL = 0.0`），验证的是评分一致性而非外部训练器。早期运行时在标准 96 GB H20 上观察到批量重评分漂移；标准 H20 的原生批验证仍在进行中。

### B.2 路线 A：完整 552B 纯默认 `DP8/EP8` 跨架构开销

| 工作负载（`每 rank` / `聚合` 并发） | 8× H200（TPOT / 延迟 Δ / 实测输出 TPS Δ） | 8× GB200（TPOT / 延迟 Δ / 实测输出 TPS Δ） |
| --- | --- | --- |
| 纯解码 `pr=8 (agg=64)` | `14.64 → 22.76 ms`（**`+55.4%`** / **`-36.8%`**） | `9.49 → 16.59 ms`（**`+74.8%`** / **`-43.3%`**） |
| 纯解码 `pr=32 (agg=256)` | `22.47 → 35.73 ms`（**`+59.0%`** / **`-35.9%`**） | `11.86 → 25.10 ms`（**`+111.7%`** / **`-54.0%`**） |
| 纯解码 `pr=64 (agg=512)` | `28.54 → 52.71 ms`（**`+84.7%`** / **`-44.0%`**） | `13.77 → 34.14 ms`（**`+147.9%`** / **`-58.9%`**） |
| `1K/4K`（`pr=8 / 32`，`agg=64 / 256`） | `14.21→21.60` / `23.79→37.60`（**`+52.0% / +58.0%`**，TPS **`-36.3% / -39.6%`**） | `9.27→16.35` / `11.57→25.35`（**`+76.5% / +119.1%`**，TPS **`-46.4% / -57.5%`**） |
| `8K/1K`（`pr=1 / 4 / 8`，`agg=8 / 32 / 64`） | `11.03→16.62` / `12.68→22.34` / `15.02→35.16`（**`+50.7% / +76.2% / +134.1%`**，TPS **`-45.7% / -59.6% / -68.0%`**） | `7.89→13.78` / `8.60→17.67` / `9.42→22.05`（**`+74.7% / +105.5% / +134.0%`**，TPS **`-52.6% / -65.4% / -71.6%`**） |

### B.3 路线 B：Layer-6 单 EP 分片重放（真实权重 + 合成高斯激活）

| Layer-6 重放（`E_local=48 / 384` 个专家） | H200 `BI=0` / `BI=1`（Graph） | GB200 原生 FP8-128 / UMMA | GB200 精确最优（Graph） | GB200 相对原生（FP8-128 / UMMA） | 跨架构比特差异 |
| --- | --- | --- | --- | --- | --- |
| `bs8`（`M=34`，18/48 E） | `148.6 / 173.5 µs` | `186.2 / 125.3 µs` | **`624.9 µs`** | **`3.36×`** / `4.99×` | `0 / 133,120` |
| `bs32`（`M=150`，28/48 E） | `239.9 / 281.4 µs` | `280.4 / 173.4 µs` | **`2021.2 µs`** *(f2i\_stream)* | **`7.21×`** / `11.66×` | `0 / 634,880` |
| `bs64`（`M=306`，34/48 E） | `329.3 / 356.6 µs` | `369.7 / 204.9 µs` | **`3812.7 µs`** | **`10.31×`** / `18.61×` | `0 / 1,223,680` |
| `prefill`（`M=1608`，39/48 E） | `826.6 / 832.6 µs` | `981.0 / 491.7 µs` | **`17881.0 µs`** | **`18.23×`** / `36.37×` | `0 / 6,589,440` |

### B.4 Hopper 跨 SKU：8× H20-3e 与 8× H200 三臂服务成本（纯默认 `DP8/EP8`）

*（在 `vllm/deepseek-v4.1-flash-xarch` 上，SM90 的 MoE 跑 `Block32Mxfp4GroupedExperts`，Dense 跑 `wgmma.f16`；较早的 `HummingIndexedExperts` 同代原生 BI 路径未纳入本三臂表。）*

| 集群（完整 552B `DP8/EP8`） | 指标与范围 | `BI=0` 默认 | `BI=1` 原生（`CROSS_ARCH=0`） | `BI=1 + CROSS_ARCH=1` |
| --- | --- | --- | --- | --- |
| **8× H20-3e**（141 GB） | 稳态解码窗口 `pr=64 (agg=512)` *（客户端 `perf_counter` ÷ 40；推导的窗口速率）* | `51.28 ms` *（9,985 tok/s）* | `80.45 ms` *（6,364 tok/s）* | `87.61 ms` *（5,844 tok/s）* |
| **8× H20-3e**（141 GB） | **E2E `8K→1K (agg=64)` 实测输出吞吐** | **`2,318.0 tok/s`** | **`750.3 tok/s`**（`-67.6%`） | **`687.5 tok/s`**（`-70.3%`） |
| **8× H200**（141 GB） | 稳态解码窗口 `pr=64 (agg=512)` *（客户端 `perf_counter` ÷ 40；推导的窗口速率）* | `30.55 ms` *（16,758 tok/s）* | `49.23 ms` *（10,400 tok/s）* | `54.44 ms` *（9,406 tok/s）* |
| **8× H200**（141 GB） | **E2E `8K→1K (agg=64)` 实测输出吞吐** | **`3,849.2 tok/s`** | **`1,391.6 tok/s`**（`-63.8%`） | **`1,215.5 tok/s`**（`-68.4%`） |
