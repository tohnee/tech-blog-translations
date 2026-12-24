---
title: "在 H200 上基于 SGLang PD 分离优化 DeepSeek‑V4.1‑Flash（二）"
title_en: "Optimizing DeepSeek‑V4.1‑Flash on H200 with SGLang PD Disaggregation — Part II"
author: "Bofeng Jiang, Bingjia Wang, Siyuan Chen, Jincong Chen, Xiangxiang Gao, Yongxu Ai, Kaixin Shen, Jingtong Wu, Chunmao Zhu and Jiangming Yang — Ant International AI Infra Team"
date: "December 23, 2026"
source: https://lmsys.org/blog/2026-12-23-deepseek-v41-flash-h200-1p1d/
translated: 2026-12-24
previewImg: /images/blog/deepseek-v41-flash-h200-1p1d/cover.png
type: blog
---

# 在 H200 上基于 SGLang PD 分离优化 DeepSeek‑V4.1‑Flash（二）

> 原文：[Optimizing DeepSeek‑V4.1‑Flash on H200 with SGLang PD Disaggregation — Part II](https://lmsys.org/blog/2026-12-23-deepseek-v41-flash-h200-1p1d/) · SGLang / LMSYS 博客

Bofeng Jiang, Bingjia Wang, Siyuan Chen, Jincong Chen, Xiangxiang Gao, Yongxu Ai, Kaixin Shen, Jingtong Wu, Chunmao Zhu and Jiangming Yang — Ant International AI Infra Team 2026 年 12 月 23 日

本页目录

- [TL;DR](#tldr)
- [背景](#背景)
- [回顾我们此前的 H200 优化](#回顾我们此前的-h200-优化)
- [推理服务架构与测量设置](#推理服务架构与测量设置)
- [新优化的适用环节](#新优化的适用环节)
- [1. 基线性能与准确率](#1-基线性能与准确率)
- [2. 用尾部可中断 CUDA 图加速 Prefill](#2-用尾部可中断-cuda-图加速-prefill)
- [3. 用 FP8 与键复用加速 Decode Indexer](#3-用-fp8-与键复用加速-decode-indexer)
- [3.1 FP8 Indexer 打分](#31-fp8-indexer-打分)
- [3.2 验证查询之间的键复用](#32-验证查询之间的键复用)
- [4. 用 MegaMoE 融合专家计算与通信](#4-用-megamoe-融合专家计算与通信)
- [5. 用 MegaMHC 融合超连接运算](#5-用-megamhc-融合超连接运算)
- [6. 用 MegaGate 加速专家路由](#6-用-megagate-加速专家路由)
- [7. 用 HiCache Linker 重叠 Prefill 与 KV 传输](#7-用-hicache-linker-重叠-prefill-与-kv-传输)
- [7.1 在握手完成前启动 Prefill](#71-在握手完成前启动-prefill)
- [7.2 在 Prefill 发送后缀的同时恢复前缀](#72-在-prefill-发送后缀的同时恢复前缀)
- [7.3 双机 AgentX 回放](#73-双机-agentx-回放)
- [8. 为 MXFP4 模型启用专家并行负载均衡](#8-为-mxfp4-模型启用专家并行负载均衡)
- [性能总结](#性能总结)
- [端到端推理服务性能](#端到端推理服务性能)
- [GSM8K 准确率](#gsm8k-准确率)
- [附录](#附录)
- [测量方法](#测量方法)
- [运行顺序与缓存校验](#运行顺序与缓存校验)
- [软件版本与 Pull Request](#软件版本与-pull-request)
- [复现](#复现)
- [Prefill 与 Decode 启动命令](#prefill-与-decode-启动命令)
- [Router 启动命令](#router-启动命令)
- [性能基准测试](#性能基准测试)
- [准确率评估](#准确率评估)
- [第 7 节 · 双机回放](#第-7-节--双机回放)
- [致谢](#致谢)

**SGLang 基础提交** [`fba287ba3613bb3d0d997b1c655bcaddd6f1e2d6`](https://github.com/sgl-project/sglang/commit/fba287ba3613bb3d0d997b1c655bcaddd6f1e2d6) · **Checkpoint** DeepSeek-V4.1-Flash-1017 · **硬件** 8 × NVIDIA H200

**上游状态（2026 年 12 月 18 日）。** 第 2–7 节使用实验性构建。若干 SGLang 改动仍在评审中，第 7 节还使用了修改过的 KV 传输协议。要复现第 1–6 节，请使用[锁定版本](#软件版本与-pull-request)及其配套 flag。仅靠 SGLang `main` 不包含完整设置。第 8 节的 EPLB 修复已经合并。

## TL;DR

在我们[此前的 H200 研究](https://www.lmsys.org/blog/2026-11-05-deepseek-v41-h200-pd-optimization/)中，我们降低了处理长提示词所需的工作量。本文关注的是：还有什么在让用户等待首个 token 以及其后的每一个 token。我们以 1P1D 配置（四张 H200 用于 Prefill、四张用于 Decode）在 SGLang 上运行 DeepSeek-V4.1-Flash。在单机内，我们针对 Prefill 尾部重复的算子启动、投机验证期间冗余的 key 读取，以及路由 token、运行专家和混合残差流的成本。我们还研究了如何跨主机重叠 KV 传输，以及当某张 GPU 收到比同伴更多工作时如何重新均衡专家。

在每个阶段都控制缓存状态的情况下，最终 1P1D 配置在目标命中率 0.93 的四个负载上相对基线将平均端到端延迟（E2E）降低 **21.05–24.12%**。0.50 和 0.70 下的四组历史对比显示降幅为 **20.40–30.90%**。在这两个命中率下，第 3–5 节的 worker 保留了预热缓存。双机 AgentX 回放和独立的专家负载均衡基准测试另行报告。

- **尾部 CUDA 图。** 重放 Prefill 尾部可减少 CPU 侧算子启动。在八个负载中，该图部署相对基线将均值 E2E 降低 **8.60–21.56%**。我们还固定了种子与 KV 容量，并显式设置与基线推断结果相同的 DSpark 验证窗口。
- **FP8 Decode Indexer。** 在 DSpark 验证期间，同一请求中符合条件的 query 共享一块从 FP4 缓存解包出的 key tile，并以 FP8 对其打分。在 61,440 token 前缀下，新配置在全部四个并发度上降低了每输出 token 时间（TPOT）。并发 16、24 和 32 下 E2E 下降 **1.42–1.95%**，但并发 8 下**上升 0.96%**，因为第一批请求等待首 token 的时间更长。
- **MegaMoE。** 融合分发、专家计算与合并，在 61,440 token 前缀的四个并发度上相对 Indexer 配置将均值 E2E 降低 **8.10–11.08%**。
- **MegaMHC。** 在子层边界融合残差混合与归一化，0.93 下相对 MegaMoE 将 E2E 降低 **3.11–4.35%**，0.50 和 0.70 下降低 **1.38–3.60%**。
- **MegaGate。** 在 Decode 上把专家路由与分发准备融合，在全部八个用例中相对 6A 对照组将均值 E2E 降低 **0.04–3.98%**（6A 使用同样的更新版 DSpark 草稿，但关闭 MegaGate）。
- **HiCache Linker。** Prefill 在握手完成前启动，Decode 并行接收缓存中的与新算出的 KV 块。在并发 96 的独立双机 AgentX 回放中，在优化后的引擎上加入 PD 协同使平均首 token 延迟（TTFT）降低 **4.80%**、中位 TTFT 降低 **9.36%**。
- **专家并行负载均衡（EPLB）。** 以字节形式传输 E8M0 缩放因子，使专家可以跨 rank 迁移。已合并 PR 的独立 Prefill 基准测试报告，启用均衡后 TTFT 最多降低 **9.3%**。

## 背景

### 回顾我们此前的 H200 优化

在第一项研究中，请求在 Prefill worker 上排队，而 Decode 侧仍有缓存容量可用。我们对齐了 BF16 Indexer 分数宽度、只对符合条件的候选打分，并融合了分数 epilogue。更大的 Prefill chunk 和 MoE 输出的 reduce-scatter 在其他环节降低了开销。Bounded replay（有界重放）让后段解码层复用压缩历史，并在一个短尾部上重建滑窗状态。[第一篇](https://www.lmsys.org/blog/2026-11-05-deepseek-v41-h200-pd-optimization/)

尾部待处理的 token 变少后，我们开始关注启动这些算子的成本。与此同时，Decode 在投机验证期间仍要对很长的历史打分，两个 worker 也都要把 token 路由到专家。我们依次优化每个阶段，并测量客户端延迟如何随之变化。

### 推理服务架构与测量设置

![八张 H200 GPU 上 Prefill 与 Decode 的分布](/images/blog/deepseek-v41-flash-h200-1p1d/topology.svg)

***图 1.** 在第 1–6 节中，一个 Prefill worker 和一个 Decode worker 共享八张 H200。虚线箭头标出每项改动在实测配置中的运行位置。*

| 设置 | 值 |
| --- | --- |
| 模型 | DeepSeek-V4.1-Flash-1017 |
| 硬件 | 单机 8 × NVIDIA H200 |
| SGLang 基础 | [`fba287ba36`](https://github.com/sgl-project/sglang/commit/fba287ba3613bb3d0d997b1c655bcaddd6f1e2d6) |
| Prefill | GPU 0–3 · TP4 / CP4 / EP4 |
| Decode | GPU 4–7 · TP4 / 注意力 DP4 / EP4 |
| 投机解码 | DSpark |
| KV 传输 | Mooncake |
| Prefill chunk 大小 | 16,384 token |
| 目标输入 / 输出 | 65,536 / 512 token |

张量并行（TP）对张量运算做划分，专家并行（EP）把专家分布到每个 worker 的四张 GPU 上。Prefill 使用交错式上下文并行（CP）切分提示词；Decode 使用四个注意力数据并行（DP）副本。

上表给出了目标命中率、前缀长度和后缀长度。实际命中率按每次运行中复用的 Prefill token 数除以实测输入 token 数计算。

| 目标命中率 | 共享前缀 | 请求后缀 | 每次运行请求数 | 并发 |
| --- | --- | --- | --- | --- |
| 0.50 | 32,768 | 32,768 | 256 | 4、8 |
| 0.70 | 46,080 | 19,456 | 512 | 8、16 |
| 0.93 | 61,440 | 4,096 | 512 | 8、16、24、32 |

### 新优化的适用环节

Prefill 处理提示词 chunk 并重建有界尾部。Decode 反复验证被提出的 token。在路由块内部，注意力读取 Indexer 选出的位置，gate 选择专家，专家处理分配给它们的 token。超连接（hyper-connection）在两个子层周围混合残差流。

![模型执行从 Prefill 经 KV 交接到 Decode 的过程，下方展开一个路由 transformer 块](/images/blog/deepseek-v41-flash-h200-1p1d/execution.svg)

***图 2.** 上排跟随一个请求的流程。下面板展开一个自带 Indexer 的路由块。第 7 节讲交接，第 8 节讲专家在各 rank 间的放置。*

## 1. 基线性能与准确率

我们从 16K Prefill chunk、启用 bounded replay 和 DSpark 的配置起步，在客户端测量首 token 延迟（TTFT）、TPOT 和 E2E。对于一个 512 token 的响应，首 token 之后还有 511 个 token 间隔。因此 TPOT 变化 0.2 ms 就可能使 E2E 移动约 102 ms。

**服务器设置。** 两个 worker 都使用 `--tp 4 --ep 4 --speculative-algorithm DSPARK --disaggregation-transfer-backend mooncake`，以及 `--moe-runner-backend humming --moe-a2a-backend none`。在 GPU 0–3 上设置 `--disaggregation-mode prefill`，在 GPU 4–7 上设置 `--disaggregation-mode decode`。路由器对两种角色都使用轮询（round robin）。

- **Prefill** 使用 `--enable-prefill-cp --cp-strategy interleave --enable-decoder-swa-bounded-replay`、`--chunked-prefill-size 16384 --max-prefill-tokens 16384` 和 `--cuda-graph-backend-prefill disabled`。
- **Decode** 使用 `--attn-dp-size 4 --enable-dp-lm-head --cuda-graph-max-bs-decode 256`。

我们在经过验证的 1017 checkpoint 上重跑了基线。八个用例各完成三次运行，总计 10,752 个成功请求。在 0.93、并发 32 下，基线的均值为 **TTFT 1,392.72 ms、TPOT 4.873 ms/token、E2E 3,882.58 ms**。

**性能结果**

| 目标命中率 | 并发 | TTFT (ms) | TPOT (ms/token) | E2E (ms) |
| --- | --- | --- | --- | --- |
| 0.50 | 4 | 1663.80 | 2.922 | 3156.70 |
| 0.50 | 8 | 3264.92 | 2.817 | 4704.57 |
| 0.70 | 8 | 1553.26 | 3.225 | 3201.38 |
| 0.70 | 16 | 3950.59 | 3.312 | 5642.88 |
| 0.93 | 8 | 843.50 | 3.565 | 2665.46 |
| 0.93 | 16 | 1047.32 | 4.054 | 3118.77 |
| 0.93 | 24 | 1199.39 | 4.629 | 3564.93 |
| 0.93 | 32 | 1392.72 | 4.873 | 3882.58 |

**准确率结果**

| 数据集 | 配置 | 正确 / 总数 | 准确率 |
| --- | --- | --- | --- |
| GSM8K | 基线 | 1,277/1,319 | 96.82% |

## 2. 用尾部可中断 CUDA 图加速 Prefill

Bounded replay 减少了后段层中待处理的 token 行数，但剩余的行仍需要一串 GPU 运算。重放一段捕获好的序列，可以减少逐个启动这些运算的 CPU 工作。

我们的 Prefill worker 把前缀各层保存在一个可中断（breakable）CUDA 图中，并为支持的尾部行数捕获单独的图。启动时，worker 准备好这些图；请求到来时，它选择匹配的桶（bucket），刷新有效行元数据并重放该图。依赖请求的注意力和 KV 元数据更新在 eager 中断段（eager break）中执行。交错式 CP 使局部行到全局 token 位置的映射变得重要，对 DSpark 消费的隐藏状态也是如此。[SGLang PR #51749](https://github.com/sgl-project/sglang/pull/51749)

![Prefill 选择一张捕获好的尾部图，或回退到 eager 执行](/images/blog/deepseek-v41-flash-h200-1p1d/tail-graph.svg)

***图 3.** Prefill 在启动时捕获支持的尾部尺寸。每个请求提供有效行及其全局位置。*

该 PR 包含尾部图重放前后的时间线。下面的计时覆盖整个请求。[捕获前](https://github.com/user-attachments/assets/95b785aa-67b8-4b01-bb3c-e7a908df5e3b) · [捕获后](https://github.com/user-attachments/assets/89188070-2a1f-416d-8560-5f313e305158)

**服务器设置。** 在 Prefill 上，把禁用的后端换成 `--cuda-graph-backend-prefill breakable --enable-decoder-tail-cuda-graph`，并设置 `--cuda-graph-max-bs-prefill 16384 --cuda-graph-prefill-max-context 1024000`。两个 worker 都保持 Humming。重跑时，在两个 worker 上设置 `--random-seed 42 --speculative-num-draft-tokens 6`，并把 `--max-total-tokens` 在 Prefill 上设为 `13147136`、在 Decode 上设为 `9927680`。

**基线。** 第 1 节使用同一 checkpoint，启用了 bounded replay，并禁用了 Prefill 图捕获。两个 worker 都把 [DSpark 验证窗口](https://github.com/sgl-project/sglang/blob/fba287ba3613bb3d0d997b1c655bcaddd6f1e2d6/python/sglang/srt/arg_groups/speculative_hook.py#L986-L1010)自动解析为 6 个 token（γ = 5）。显式设置 `--speculative-num-draft-tokens 6` 使该窗口保持不变。基线自动选择种子和 KV 容量（Prefill 上 14,363,392 token，Decode 上 11,144,192 token）。重跑固定了 `--random-seed` 和 `--max-total-tokens`，并启用了指标与请求计时。报告的降幅反映了所有这些部署变化；我们无法把全部改进都归因于尾部图捕获本身。

我们把尾部图配置部署了三次，每次部署都运行全部八个负载。24 次运行共覆盖 10,752 个被测请求。两个 worker 上总计 96 次直接缓存冲刷全部成功。

**性能结果**

| 目标命中率 | 并发 | 之前 TTFT (ms) | TTFT (ms) | 之前 TPOT (ms/token) | TPOT (ms/token) | 之前 E2E (ms) | E2E (ms) | E2E 降幅 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.50 | 4 | 1663.80 | 1213.51 | 2.922 | 3.177 | 3156.70 | 2836.90 | +10.13% |
| 0.50 | 8 | 3264.92 | 2148.10 | 2.817 | 3.018 | 4704.57 | 3690.45 | +21.56% |
| 0.70 | 8 | 1553.26 | 1094.76 | 3.225 | 3.517 | 3201.38 | 2891.80 | +9.67% |
| 0.70 | 16 | 3950.59 | 2653.34 | 3.312 | 3.535 | 5642.88 | 4459.50 | +20.97% |
| 0.93 | 8 | 843.50 | 503.30 | 3.565 | 3.691 | 2665.46 | 2389.46 | +10.35% |
| 0.93 | 16 | 1047.32 | 645.61 | 4.054 | 4.284 | 3118.77 | 2834.79 | +9.11% |
| 0.93 | 24 | 1199.39 | 755.59 | 4.629 | 4.897 | 3564.93 | 3258.19 | +8.60% |
| 0.93 | 32 | 1392.72 | 904.55 | 4.873 | 5.146 | 3882.58 | 3534.18 | +8.97% |

在全部八个负载中，TTFT 下降而 TPOT 上升。首 token 更短的等待超过了多出的生成时间，使均值 E2E 降低 **8.60–21.56%**。在 0.93、并发 32 下，首 token 提前 **488.17 ms** 到达；生成其余 token 多花 **139.77 ms**，每个请求净节省 **348.40 ms**。

**核查 TPOT 的上升。** 我们还在同样的八张 GPU 上、在禁用 Prefill 图的情况下重复了基线，使种子、KV 上限、验证窗口、DeepGEMM 构建和插桩都与第 2 节设置一致。两种配置分批测试。启用图后，八个负载的 TPOT 仍高出 **3.90–7.78%**。我们还观察到更高并发下排队更少：0.50、并发 8 时，平均 Prefill 排队时间从 **1,416.69 降至 646.88 ms**，平均 Prefill 计算时间从 **1,418.20 降至 1,103.54 ms**。更快的 Prefill 可能让更多请求同时在 Decode 上处于活跃状态。我们没有单独分离 TPOT 上升的原因。

在 0.93、并发 32 下，生成其余 token 仍占请求总时间的近四分之三。我们转而研究 Decode Indexer——当 DSpark 一起验证多个被提出的 token 时，它会反复读取相同的 key。

**准确率结果**

| 数据集 | 基线 | 基线准确率 | 配置 | 正确 / 总数 | 准确率 | 变化（百分点） |
| --- | --- | --- | --- | --- | --- | --- |
| GSM8K | 基线 | 96.82% | 尾部图 | 1,279/1,319 | 96.97% | +0.15 |

全部 1,319 个 GSM8K 请求都成功完成。报告的准确率包含一条在 4,096 token 上限处被截断的回复。

## 3. 用 FP8 与键复用加速 Decode Indexer

### 3.1 FP8 Indexer 打分

Indexer 在稀疏注意力读取压缩历史位置之前，先对这些位置排序。在 Prefill 侧，[SGLang #50719](https://github.com/sgl-project/sglang/pull/50719) 为选取完整 top-k 或发布候选块的层在 Hopper 上加入了 DeepGEMM FP8 打分。我们还为消费这些块的层启用了 FP8 打分（[#49066](https://github.com/sgl-project/sglang/pull/49066)）。

在 Decode 侧，我们的 SM90 路径利用现有的量化缩放因子生成 E4M3 query 和每个头的缩放。分页打分器随后可以使用 FP8 操作数，而 DSpark 保留其打包的 FP4 key 缓存。

FP8 Decode 工作分布在三个尚未合并的 PR 中。[#55269](https://github.com/sgl-project/sglang/pull/55269) 包含 SM90 index-K 算子和测试。[#58718](https://github.com/sgl-project/sglang/pull/58718) 在这些算子的基础上，让普通 Decode 期间展开的 key 可以跨层复用（不含 PD 与投机解码）。[#58719](https://github.com/sgl-project/sglang/pull/58719) 中独立的 DSpark 路径把符合条件的验证行分组，并直接从打包缓存以 FP8 对长上下文打分。

### 3.2 验证查询之间的键复用

在 DSpark 验证期间，同一请求的多条 query 行要对同一段历史打分。[SGLang #49068](https://github.com/sgl-project/sglang/pull/49068) 让这些行共享一块解包为 BF16 的 key tile。我们的实验分支把这种复用与 FP8 打分相结合，同时保留每一行的因果界限（causal limit）。在实测版本中，带掩码的调用使用[均衡打分器](https://github.com/sgl-project/sglang/pull/47387)，因为每行的候选位置可能不同。

![符合条件的 DSpark 验证行共享一块 key tile 进行 FP8 打分](/images/blog/deepseek-v41-flash-h200-1p1d/indexer.svg)

***图 4.** 符合条件的验证行复用一块 key tile，同时保留各自独立的分数和选择。*

**独立的 GPU profile。** 我们在四张 H200（TP4/EP4）上对我们实验分支的一个较早版本与其基线做了 profiling，配置为 64K 输入 token、2K 输出 token、已预热的共享前缀（命中率 94.92%）和种子 11。两种配置都使用 SM90 FP8 Prefill 和贪心 DSpark 解码（块大小 5，忽略 EOS）。我们在全部 64 个并发请求都在解码时捕获了三个验证步。表格对每个 rank 每步的分页打分事件求和，不含 query 准备和其他算子。同时启用 FP8 与分组后，该时间减少了 **19.55%**。

| 打分路径 | Balanced (ms) | Grouped (ms) | 总计 (ms) |
| --- | --- | --- | --- |
| BF16，分组关 | 19.957 | 0.000 | 19.957 |
| FP8，分组开 | 12.844 | 3.211 | 16.055 |

**服务器设置。** 保持尾部图启用。在 Prefill 上设置 `SGLANG_OPT_DSV41_SM90_DEEPGEMM_PREFILL=1`。在 Decode 上，设置 `SGLANG_OPT_DSV41_SM90_FP8_INDEX_DECODE=1` 启用 FP8 打分，设置 `SGLANG_OPT_DSV41_VERIFY_INDEXER_BF16_K_REUSE=1` 启用同请求 key 复用。[FP8 打分开关](https://github.com/JIANGBOFENG/sglang/blob/4a2515a1bfa8e4bb54f77dfb16a3fdbabf174aae/python/sglang/srt/environ.py#L2370)是该实验及其复现分支专用的，SGLang `main` 中没有等价开关。按照[上游评审](https://github.com/sgl-project/sglang/pull/55269#issuecomment-7479240557)的意见，[#58719](https://github.com/sgl-project/sglang/pull/58719) 会基于形状和上下文长度为符合条件的 SM90 验证组自动选择 FP8。

**基线。** 我们将该配置与第 2 节的尾部图重跑相比较。结果合并了 Prefill 候选打分、Decode FP8 打分和验证 key 复用的效果。

在 0.93 下，我们在同一主机上分批测量两种配置，服务器种子、KV 缓存容量以及预热前后的缓存冲刷完全一致。在 0.50 和 0.70 下，尾部图运行清空了预热缓存，而 Indexer 运行保留了它。

**性能结果**

| 目标命中率 | 并发 | 之前 TTFT (ms) | TTFT (ms) | 之前 TPOT (ms/token) | TPOT (ms/token) | 之前 E2E (ms) | E2E (ms) | E2E 降幅 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.50 | 4 | 1213.51 | 1179.26 | 3.177 | 3.180 | 2836.90 | 2803.87 | +1.16%† |
| 0.50 | 8 | 2148.10 | 2105.44 | 3.018 | 2.990 | 3690.45 | 3634.31 | +1.52%† |
| 0.70 | 8 | 1094.76 | 1088.96 | 3.517 | 3.430 | 2891.80 | 2843.57 | +1.67%† |
| 0.70 | 16 | 2653.34 | 2589.29 | 3.535 | 3.530 | 4459.50 | 4392.95 | +1.49%† |
| 0.93 | 8 | 503.30 | 551.72 | 3.691 | 3.641 | 2389.46 | 2412.35 | -0.96% |
| 0.93 | 16 | 645.61 | 632.39 | 4.284 | 4.231 | 2834.79 | 2794.64 | +1.42% |
| 0.93 | 24 | 755.59 | 783.43 | 4.897 | 4.745 | 3258.19 | 3208.13 | +1.54% |
| 0.93 | 32 | 904.55 | 896.26 | 5.146 | 5.028 | 3534.18 | 3465.39 | +1.95% |

† 在 0.50 下，均值 E2E 在并发 4 时低 **1.16%**、并发 8 时低 **1.52%**。在 0.70 下，并发 8 时低 **1.67%**、并发 16 时低 **1.49%**。这些差异包含缓存状态的变化，因此我们无法从这四组对比中单独分离 Indexer 的贡献。

在 0.93 下，四个并发度的 TPOT 全部下降。并发 32 时从 **5.146 降至 5.028 ms/token**；TTFT 也下降 8.29 ms，使 E2E 从 **3,534.18 降至 3,465.39 ms**。并发 16、24、32 下 E2E 分别下降 **1.42%**、**1.54%** 和 **1.95%**。

**并发 8 下 E2E 为何上升。** 在第一次 Indexer 运行中，最前面的八个请求平均等待 **10.43 秒**才收到首 token。我们把它们计入了均值。三次运行中，每次运行的首批请求贡献了均值 TTFT 增量 **48.43 ms** 中的 **42.71 ms**，约 **88%**。生成阶段每 token 0.050 ms 的节省只能挽回约 26 ms，使 E2E 高出 **0.96%**。

**准确率结果**

| 数据集 | 基线 | 基线准确率 | 配置 | 正确 / 总数 | 准确率 | 变化（百分点） |
| --- | --- | --- | --- | --- | --- | --- |
| GSM8K | 尾部图 | 96.97% | FP8 Indexer | 1,277/1,319 | 96.82% | -0.15 |

**FP8 结果的局限。** 一个[较早的 DSpark 补丁](https://github.com/sgl-project/sglang/pull/58719)还改变了带掩码的打分。在四张 H200 上的四组重启配对中，4K 输入、并发 1 时平均稳定 Decode 吞吐下降 10.73%，而 64K、并发 64 时上升 11.75%。4K 运行每个种子只有一个请求，波动很大。

在 61 个 LongBench v2 提示词上的[普通 Decode 测试](https://github.com/sgl-project/sglang/pull/58718)中，一个较早的构建在三次重启上平均比基线低 3.28 个百分点。之后在同一批提示词上的两次运行对比中，基线与修订后的 FP8 路径平均都是 50.82%。此前的差距尚无解释。两项对比都没有测量这种 1P1D 部署下的长文档准确率。

## 4. 用 MegaMoE 融合专家计算与通信

被分配给远端专家的 token 必须到达持有它们的 rank、经过专家投影，再返回做加权合并。在这些阶段之间物化并拷贝中间张量，给 Prefill 和 Decode 都增加了额外工作。

路由专家使用 MXFP4 权重。为了在 Hopper 上通过 MegaMoE 运行，我们的 SGLang 构建在加载时把 checkpoint 权重重新打包为 DeepGEMM 的 SM90 布局。推理期间，它在对称通信缓冲区中把激活量化为 FP8，并调用融合 MoE 内核。该内核把 token 分发、专家计算和专家输出返回合并在一起。把量化后的输入直接写入通信缓冲区，避免了单独的暂存拷贝。

[SGLang #54934](https://github.com/sgl-project/sglang/pull/54934) 使用 [deepseek-ai/DeepGEMM #473](https://github.com/deepseek-ai/DeepGEMM/pull/473) 的 SM90 内核，并经 [sgl-project/DeepGEMM #176](https://github.com/sgl-project/DeepGEMM/pull/176) 移植到 SGLang fork。

![SM90 MegaMoE 权重布局与激活分发](/images/blog/deepseek-v41-flash-h200-1p1d/megamoe.svg)

***图 5.** 专家权重只重新打包一次。每个批次为融合 MoE 路径提供新量化的激活。*

**服务器设置。** 在两个 worker 上选择 `--moe-runner-backend deep_gemm --moe-a2a-backend megamoe`。使用带有 SM90 FP8 激活/MXFP4 权重内核的 DeepGEMM 构建。

**基线。** 第 3 节使用 Humming runner 和 `none` all-to-all 后端。我们保留其 Indexer 设置，把两个 worker 都切换到 MegaMoE。

**性能结果**

| 目标命中率 | 并发 | 之前 TTFT (ms) | TTFT (ms) | 之前 TPOT (ms/token) | TPOT (ms/token) | 之前 E2E (ms) | E2E (ms) | E2E 降幅 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.50 | 4 | 1179.26 | 1085.45 | 3.180 | 2.980 | 2803.87 | 2610.59 | +6.89% |
| 0.50 | 8 | 2105.44 | 1828.37 | 2.990 | 2.840 | 3634.31 | 3281.08 | +9.72% |
| 0.70 | 8 | 1088.96 | 992.88 | 3.430 | 3.210 | 2843.57 | 2634.35 | +7.36% |
| 0.70 | 16 | 2589.29 | 2307.49 | 3.530 | 3.230 | 4392.95 | 3957.93 | +9.90% |
| 0.93 | 8 | 551.72 | 474.70 | 3.641 | 3.410 | 2412.35 | 2217.03 | +8.10% |
| 0.93 | 16 | 632.39 | 597.96 | 4.231 | 3.768 | 2794.64 | 2523.34 | +9.71% |
| 0.93 | 24 | 783.43 | 755.42 | 4.745 | 4.104 | 3208.13 | 2852.64 | +11.08% |
| 0.93 | 32 | 896.26 | 905.23 | 5.028 | 4.294 | 3465.39 | 3099.52 | +10.56% |

在 0.93 下，均值 E2E 在四个并发度上下降 **8.10–11.08%**。12 组配对运行全部改善。并发 32 时，TTFT 从 896.26 升至 905.23 ms，而 TPOT 从 5.028 降至 4.294 ms/token。按 511 个 token 间隔计算，这一差异相当于约 375 ms 生成时间。扣除额外增加的首 token 等待后，均值 E2E 从 **3,465.39 降至 3,099.52 ms**。

**准确率结果**

| 数据集 | 基线 | 基线准确率 | 配置 | 正确 / 总数 | 准确率 | 变化（百分点） |
| --- | --- | --- | --- | --- | --- | --- |
| GSM8K | FP8 Indexer | 96.82% | MegaMoE | 1,277/1,319 | 96.82% | +0.00 |

## 5. 用 MegaMHC 融合超连接运算

DeepSeek-V4.1-Flash 在一个 transformer 块中携带多条残差流。流形约束超连接（manifold-constrained hyper-connections，mHC）把它们混合成注意力或前馈子层的输入，再把子层输出与残差流合并。在子层之间的边界处，上一级的输出混合作为下一级的输入混合。

SM90 内核在该边界处计算更新后的残差流、下一组混合系数以及经 RMS 归一化的输入。我们的 SGLang 构建在通信恢复各 rank 拥有的行之后调用它。

![MegaMHC 在子层边界融合后混合与前混合](/images/blog/deepseek-v41-flash-h200-1p1d/megamhc.svg)

***图 6.** 一个融合边界把注意力之后的残差更新与前馈输入的准备合在一起。*

**单卡 H200 算子基准测试。** DeepGEMM 使用合成激活以及第 0 层前馈的 mHC 和 RMSNorm 权重测量了一个 mHC 边界。隐藏维度为 5,120，残差流 4 条，Sinkhorn 迭代 20 次。每个条目为四个进程各自中位数的中位数。[DeepGEMM #172](https://github.com/sgl-project/DeepGEMM/pull/172)

| 每 rank token 数 | SGLang 边界 (µs) | MegaMHC 边界 (µs) | 加速比 |
| --- | --- | --- | --- |
| 32 | 17.298 | 12.079 | 1.432× |
| 4,096 | 207.206 | 148.262 | 1.398× |

**服务器设置。** 这些命令需要[锁定的 SGLang 与 DeepGEMM 构建](#软件版本与-pull-request)。原版 SGLang 不支持这些实验开关。[第 5 节](https://github.com/JIANGBOFENG/sglang/blob/f715fa169a8f4bae45a3a406ef978ce0dc4b6a2d/python/sglang/srt/environ.py#L2338-L2339)和[第 6 节](https://github.com/JIANGBOFENG/sglang/blob/632ee70201435752cd83f5a81eea2e7db3fd13e6/python/sglang/srt/environ.py#L2338-L2339)的版本使用彼此独立的开关。在 Prefill 上设置 `SGLANG_OPT_DSV41_MEGA_MHC_SM90_PREFILL=1`，在 Decode 上设置 `SGLANG_OPT_DSV41_MEGA_MHC_SM90_DECODE=1`。第 5 节还需在两个 worker 上设置 `SGLANG_OPT_DEEPGEMM_MEGA_GATE=0`。

[SGLang PR #55218](https://github.com/sgl-project/sglang/pull/55218) 后来把两个 MegaMHC 开关合并为一个。在该 PR 上，只需在两个 worker 上设置 `SGLANG_OPT_DSV41_MEGA_MHC_SM90=1`。这个单一开关默认关闭，覆盖 SM90 上的 CP Prefill、Decode 和 DSpark 验证。[上游评审](https://github.com/sgl-project/sglang/pull/55218#issuecomment-7650563020)还提议在受支持的 GPU 上自动启用 MegaMHC。

**基线。** 第 4 节在两个 worker 上启用了 MegaMoE。本步加入 SM90 MegaMHC 移植，并保持 MegaGate 关闭。[DeepGEMM 内核 PR #172](https://github.com/sgl-project/DeepGEMM/pull/172)

**性能结果**

| 目标命中率 | 并发 | 之前 TTFT (ms) | TTFT (ms) | 之前 TPOT (ms/token) | TPOT (ms/token) | 之前 E2E (ms) | E2E (ms) | E2E 降幅 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.50 | 4 | 1085.45 | 1069.31 | 2.980 | 2.870 | 2610.59 | 2537.04 | +2.82% |
| 0.50 | 8 | 1828.37 | 1789.03 | 2.840 | 2.820 | 3281.08 | 3230.08 | +1.55% |
| 0.70 | 8 | 992.88 | 976.72 | 3.210 | 3.060 | 2634.35 | 2539.49 | +3.60% |
| 0.70 | 16 | 2307.49 | 2314.85 | 3.230 | 3.110 | 3957.93 | 3903.25 | +1.38% |
| 0.93 | 8 | 474.70 | 466.49 | 3.410 | 3.263 | 2217.03 | 2134.11 | +3.74% |
| 0.93 | 16 | 597.96 | 591.82 | 3.768 | 3.565 | 2523.34 | 2413.51 | +4.35% |
| 0.93 | 24 | 755.42 | 735.77 | 4.104 | 3.969 | 2852.64 | 2763.94 | +3.11% |
| 0.93 | 32 | 905.23 | 858.06 | 4.294 | 4.157 | 3099.52 | 2982.46 | +3.78% |

在 0.93 的八卡 H200 推理服务运行中，TPOT 和 E2E 都在 **12 组配对的全部 12 组**中下降。E2E 相对 MegaMoE 改善 **3.11–4.35%**。

**准确率结果**

| 数据集 | 基线 | 基线准确率 | 配置 | 正确 / 总数 | 准确率 | 变化（百分点） |
| --- | --- | --- | --- | --- | --- | --- |
| GSM8K | MegaMoE | 96.82% | MegaMHC | 1,273/1,319 | 96.51% | -0.30 |

启用 MegaMHC 后，模型少答对了 4 道 GSM8K 题（1,319 道中 1,273 对 1,277），下降 **0.30 个百分点**。每个配置只评估了一次，因此无法判断这一差异是否会跨运行持续存在。

## 6. 用 MegaGate 加速专家路由

一个路由矩阵乘法为每个 token 产生专家分数，top-k 选择随后产生分发所需的专家 ID 和路由权重。在符合条件的 SM90 形状上，[DeepGEMM PR #201](https://github.com/sgl-project/DeepGEMM/pull/201) 中的 MegaGate 内核把路由输出直接写入 MegaMoE 缓冲区。融合的预分发路径把 FP8 激活及其缩放因子写入同一缓冲区，省去了第二次量化。MegaGate 还把持久化执行路径扩展到草稿模型使用的较小的对齐投影，并允许符合条件的草稿扩展调用走同一条路由路径。

![MegaGate 为分发准备路由元数据和量化输入](/images/blog/deepseek-v41-flash-h200-1p1d/megagate.svg)

***图 7.** 在受支持的形状上，gate 可以同时填充路由元数据和供分发使用的量化输入。*

**服务器设置。** 保持 MegaMoE 后端，并在两个 worker 上启用 MegaMHC。Prefill 全程设置 `SGLANG_OPT_DEEPGEMM_MEGA_GATE=0`。在 Decode 上，分别为 6A（该变量设 `0`）和 6B（设 `1`）启动独立的部署。按 A→B、B→A、A→B 的顺序在三组配对间交替。

**基线。** 两种配置使用相同的更新版 DSpark 草稿实现，并在两个 worker 上启用 MegaMHC。**6A** 在所有位置禁用 MegaGate；**6B** 仅在 Decode 上启用。我们以 6A 为对照组，因为第 5 节使用的是不同的草稿实现。[DeepGEMM #205](https://github.com/sgl-project/DeepGEMM/pull/205)

**性能结果**

| 目标命中率 | 并发 | 之前 TTFT (ms) | TTFT (ms) | 之前 TPOT (ms/token) | TPOT (ms/token) | 之前 E2E (ms) | E2E (ms) | E2E 降幅 | 更快的配对数 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.50 | 4 | 1058.15 | 1093.19 | 2.885 | 2.778 | 2532.54 | 2512.59 | +0.79% | 2/3 |
| 0.50 | 8 | 1836.19 | 1870.84 | 2.786 | 2.700 | 3259.66 | 3250.77 | +0.27% | 3/3 |
| 0.70 | 8 | 982.98 | 974.29 | 3.031 | 3.026 | 2531.89 | 2520.52 | +0.45% | 2/3 |
| 0.70 | 16 | 2358.88 | 2389.12 | 3.097 | 3.035 | 3941.65 | 3940.12 | +0.04% | 1/3 |
| 0.93 | 8 | 519.90 | 469.24 | 3.272 | 3.200 | 2191.64 | 2104.33 | +3.98% | 2/3 |
| 0.93 | 16 | 600.62 | 597.07 | 3.563 | 3.466 | 2421.43 | 2368.35 | +2.19% | 3/3 |
| 0.93 | 24 | 730.24 | 723.72 | 3.973 | 3.877 | 2760.52 | 2705.05 | +2.01% | 3/3 |
| 0.93 | 32 | 871.73 | 894.99 | 4.143 | 4.072 | 2988.80 | 2976.02 | +0.43% | 2/3 |

仅 Decode 侧的 MegaGate 在全部八个用例中都相对 6A 降低了均值 E2E。单次运行在 **24 组配对中的 18 组**更快。在 0.93、并发 16 和 24 下，每组配对都有改善。并发 8 下平均增益更大，但只有两组配对改善。

**准确率结果**

| 数据集 | 基线 | 基线准确率 | 配置 | 正确 / 总数 | 准确率 | 变化（百分点） |
| --- | --- | --- | --- | --- | --- | --- |
| GSM8K | 6A · Gate 关 | 96.74% | 6B · 仅 Decode | 1,278/1,319 | 96.89% | +0.15 |

## 7. 用 HiCache Linker 重叠 Prefill 与 KV 传输

**我们在原始实验 checkout 上测量了全部三种配置。[公开移植版](https://github.com/JIANGBOFENG/sglang/pull/1)只通过了孤立的 CPU 检查。我们尚未在该移植版上运行完整的 SGLang 测试套件，也没有重放这个双机 GPU 负载。**

在这项实验中，我们在两台主机上分别运行配备四张 H200 的 Prefill 和 Decode。此时 Decode 可以从两个来源接收 KV 块：一个专用的 1 TiB RDMA 内存池保存可复用的前缀，其余 token 由 Prefill 提供。池流量与 Prefill 到 Decode 的直连传输使用不同的网络接口。

### 7.1 在握手完成前启动 Prefill

Prefill 可以在 Decode 报告其目标地址和已缓存前缀长度之前就开始计算。如果计算先完成，Prefill 会准备好传输元数据，并暂缓发送直到这些信息到达。随后发送方跳过 Decode 已有的前缀，把其余 KV 块排入队列，而无需等待调度器的下一次轮询。[SGLang PR #58039](https://github.com/sgl-project/sglang/pull/58039) 为 Mooncake 和 NIXL 实现了这种延迟发送。

### 7.2 在 Prefill 发送后缀的同时恢复前缀

Decode 先检查本地基数树缓存。对于本地缺失的可复用块，它预留设备槽位，并让 Linker 从 Mooncake 异步取回这些块。[SGLang PR #47919](https://github.com/sgl-project/sglang/pull/47919) 添加了这条恢复路径。

在一次恢复中，每个组件都需要 key、目标指针和字节数。Linker 向一个 I/O worker 提交一个 GET，并在读取进行中准备下一个组件。它在提交下一个之前检查当前读取。[SGLang PR #57007](https://github.com/sgl-project/sglang/pull/57007) 把这一准备过程流水线化。

在基本 Linker 路径中，Prefill 要等 Decode 确认它恢复了多长的前缀，才发送其余 KV 块。为了这次回放，我们修改了握手，使 Decode 在分配槽位后立即公布目标地址。这样 Mooncake 池可以通过一个网络接口写入缓存前缀，同时 Prefill 通过另一个接口发送后缀和滑窗状态。Decode 等两个传输都完成后才读取数据。我们把这段协同逻辑移植到了我们的 SGLang fork 的 [JIANGBOFENG/sglang #1](https://github.com/JIANGBOFENG/sglang/pull/1) 中。

![基本路径先完成前缀恢复再进行直连传输。在回放中，Mooncake 池与 Prefill 并行写入 Decode。](/images/blog/deepseek-v41-flash-h200-1p1d/decode-prefetch.svg)

***图 8.** Linker 把 GET 的准备与上一次读取重叠。提前公布目标地址还让 Decode 可以并行接收前缀和后缀。*

**服务器设置。** 在两个 worker 上，设置 [`--disaggregation-decode-allocation-policy early`](https://github.com/JIANGBOFENG/sglang/blob/6ce1161550536d6cd3d21bbf2ff8d11ea0eeefd0/python/sglang/srt/arg_groups/fields/disagg.py#L59-L64)（默认值）并启用 `--enable-unified-cache-external-linker`。提前分配在 SGLang `main` 上可用。提前公布地址和拆分传输则需要 [fork 改动](https://github.com/JIANGBOFENG/sglang/pull/1)。

让两个 worker 指向同一个 Mooncake 存储，并在 `--unified-cache-external-linker-config` 中设置 `"load_mode":"prefetch"` 和 `"prefetch_async_lookup":true`。在 Prefill 上加 `--optimistic-prefill-attempts 1`。在 Decode 上启用 `--disaggregation-decode-enable-radix-cache`，并在 Linker 配置中设置 `"decode_prefetch":true`。fork 中包含这一选项，它也已在 [SGLang #47919](https://github.com/sgl-project/sglang/pull/47919) 中提出。GET 流水线不需要单独的开关。

### 7.3 双机 AgentX 回放

**负载。** 我们使用 AgentX 在并发 96 下回放 [SemiAnalysis 公开的全上下文 trace](https://github.com/SemiAnalysisAI/agentx-harness/blob/master/docs/tutorials/weka-trace.md#loading-from-huggingface-no-download-required)（WEKA Full）。WEKA 指的是 trace 格式。我们在相同的两台 H200 主机上测量延迟，三种配置使用完全相同的请求和发送时间。每种配置在回放的第 10–60 分钟各贡献 **12,000 个请求**。

**回放配置。** 回放基线使用原始的双机设置。「仅引擎」加入了推理引擎优化，但保留 Prefill 与 Decode 之间原有的交接方式。「引擎 + PD 协同」保持同一优化后的引擎，在握手完成前启动 Prefill，并让 Decode 并行接收前缀和后缀。

两张表都是把协同运行与「仅引擎」相比。降幅包含 7.1 和 7.2 两节改动的合并效果。

| 指标 | 回放基线 | 仅引擎 | 引擎 + PD 协同 | TTFT 降幅 |
| --- | --- | --- | --- | --- |
| 均值 TTFT (ms) | 2,260.16 | 788.78 | 750.96 | +4.80% |
| P50 TTFT (ms) | 1,226.09 | 336.02 | 304.56 | +9.36% |
| P90 TTFT (ms) | 4,104 | 1,407 | 1,345 | +4.36% |
| P95 TTFT (ms) | 8,583 | 2,297 | 2,224 | +3.20% |

| 指标 | 回放基线 | 仅引擎 | 引擎 + PD 协同 | TPOT 降幅 |
| --- | --- | --- | --- | --- |
| 均值 TPOT (ms/token) | 13.04 | 11.00 | 10.95 | +0.43% |
| P50 TPOT (ms/token) | 13.07 | 10.92 | 10.90 | +0.18% |
| P95 TPOT (ms/token) | 17.53 | 14.84 | 14.60 | +1.57% |

回放报告中的百分比与此处展示的取整延迟是分开计算的。

中位 TTFT 的相对改进最大，从 **336.02 降至 304.56 ms（9.36%）**。均值 TTFT 下降 **37.82 ms（4.80%）**，P95 TTFT 下降 **73 ms（3.20%）**。均值 TPOT 下降 **0.43%**，从 11.00 降至 10.95 ms/token。

## 8. 为 MXFP4 模型启用专家并行负载均衡

本节使用已合并的 [SGLang PR #50710](https://github.com/sgl-project/sglang/pull/50710) 中独立的 Prefill 基准测试。我们把这部分结果与单机 1P1D 测量以及双机 AgentX 回放分开报告。

当路由把 token 集中到某个 rank 时，其他 rank 可能提前完成并等待它。专家并行负载均衡（EPLB）可以随路由需求变化把一个专家迁移到另一个 rank。在 Humming 后端下，专家权重可能携带 E8M0 缩放张量，而 NCCL 的点对点接口缺少对这种 dtype 的映射，跨 rank 迁移因此可能失败。已合并的修复改为发送和接收每个缩放张量的字节视图。该视图与原张量共享存储，保留每一个已编码的缩放值。一项双 rank 回归测试验证了本地重排、跨 rank 传输和多次迁移下的字节一致性。

![EPLB 在 rank 之间以字节形式传输 E8M0 缩放因子](/images/blog/deepseek-v41-flash-h200-1p1d/eplb.svg)

***图 9.** 传输改变的是 NCCL 查看缩放缓冲区的方式。目标 rank 上的专家读到的仍是原始 E8M0 值。*

**服务器设置。** 该 PR 的 Humming 示例在 Prefill 上启用均衡：`--enable-eplb --eplb-algorithm auto --eplb-rebalance-num-iterations 10`，并用 `--expert-distribution-recorder-mode stat --expert-distribution-recorder-buffer-size 10` 收集路由统计。字节视图修复在迁移期间自动生效。

**基线。** 每一行比较同一个 Prefill 部署在禁用与启用 EPLB 时的表现。E2E 降幅根据该 PR 中的取整延迟计算。计时衡量的是启用负载均衡的效果；字节一致性回归检验缩放因子在迁移后完好。

**性能结果**

| Prefill 用例 | 目标命中率 | 并发 | 之前 TTFT (ms) | TTFT (ms) | 之前 TPOT (ms/token) | TPOT (ms/token) | 之前 E2E (ms) | E2E (ms) | E2E 降幅 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EP4/TP4 (a2a=none) | 0.70 | 8 | 2085 | 2018 | 2.27 | 2.26 | 3243 | 3171 | +2.22% |
| EP4/TP4 (a2a=none) | 0.70 | 16 | 5300 | 5180 | 2.30 | 2.25 | 6474 | 6330 | +2.22% |
| EP4/TP4 (a2a=none) | 0.93 | 8 | 855 | 867 | 2.92 | 2.92 | 2348 | 2361 | -0.55% |
| EP4/TP4 (a2a=none) | 0.93 | 16 | 1125 | 1125 | 3.48 | 3.52 | 2898 | 2926 | -0.97% |
| EP4/TP4 (a2a=none) | 0.93 | 24 | 1312 | 1297 | 3.63 | 3.61 | 3169 | 3140 | +0.92% |
| EP4/TP4 (a2a=none) | 0.93 | 32 | 1517 | 1492 | 3.90 | 3.89 | 3508 | 3480 | +0.80% |
| EP4/TP4 (a2a=deepep) | 0.70 | 8 | 2299 | 2085 | 2.20 | 2.26 | 3424 | 3237 | +5.46% |
| EP4/TP4 (a2a=deepep) | 0.70 | 16 | 5706 | 5322 | 2.14 | 2.24 | 6798 | 6467 | +4.87% |
| EP4/TP4 (a2a=deepep) | 0.93 | 8 | 854 | 856 | 2.91 | 2.92 | 2343 | 2346 | -0.13% |
| EP4/TP4 (a2a=deepep) | 0.93 | 16 | 1124 | 1089 | 3.52 | 3.56 | 2925 | 2907 | +0.62% |
| EP4/TP4 (a2a=deepep) | 0.93 | 24 | 1353 | 1306 | 3.61 | 3.62 | 3199 | 3158 | +1.28% |
| EP4/TP4 (a2a=deepep) | 0.93 | 32 | 1609 | 1507 | 3.89 | 3.93 | 3595 | 3513 | +2.28% |

启用 EPLB 在 **12 组配置中的 9 组**降低了 E2E，包括 0.70 目标命中率下的全部四例。TTFT 降幅最大的是 DeepEP、并发 8、目标命中率 0.70 时的 **9.3%**。同一并发、目标命中率 0.93 下，`a2a=none` 时 TTFT 上升 12 ms，`a2a=deepep` 时上升 2 ms。见 [#50710 中 Speed Tests and Profiling 下的计时表](https://github.com/sgl-project/sglang/pull/50710#issue-6415442155)。

**准确率结果**

| 数据集 | 样本数 | 输出上限 (token) | 准确率 | 错误率 | 截断率 |
| --- | --- | --- | --- | --- | --- |
| GSM8K | 1,319 | 2,048 | 96.82% | 0.00% | 0.00% |

[SGLang #50710 中的 GSM8K 结果](https://github.com/sgl-project/sglang/pull/50710#issue-6415442155)使用 2,048 token 输出上限，而第 1–6 节为 4,096 token。发布的结果未说明是否启用了 EPLB。

## 性能总结

### 端到端推理服务性能

在一台八卡 H200 主机上，最终配置在 0.93 的四个缓存受控负载上相对第 1 节将均值 E2E 降低 **21.05–24.12%**。在并发 32、共享前缀 61,440 token 下，均值 E2E 从 **3,882.58 降至 2,976.02 ms（23.35%）**。0.50 和 0.70 下的四组历史对比显示降幅为 **20.40–30.90%**。这些阶段的缓存状态并不一致，因为路由器冲刷在第 3–5 节把预热数据留在了 worker 上。

![并发 32、共享前缀 61,440 token 下的平均延迟。最终配置在首 token 之前节省 497.73 ms，生成期间节省 408.83 ms。](/images/blog/deepseek-v41-flash-h200-1p1d/latency-breakdown.svg)

***图 10.** 每根柱把均值 E2E 拆分为首 token 时间和生成其余 token 所花的时间（E2E 减 TTFT）。最终配置每请求节省 **906.56 ms**，其中首 token 之前节省 **497.73 ms**、之后节省 **408.83 ms**。* 最后一根柱同时包含 DSpark 更新和 MegaGate。下表把这两步分开。

| 配置 | TTFT (ms) | TPOT (ms/token) | E2E (ms) | GSM8K | 相对 §1 的 E2E 降幅 |
| --- | --- | --- | --- | --- | --- |
| §1 基线 | 1,392.72 | 4.873 | 3,882.58 | 96.82% | 0.00% |
| §2 + 尾部图 | 904.55 | 5.146 | 3,534.18 | 96.97% | 8.97% |
| §3 + FP8 Indexer | 896.26 | 5.028 | 3,465.39 | 96.82% | 10.75% |
| §4 + MegaMoE | 905.23 | 4.294 | 3,099.52 | 96.82% | 20.17% |
| §5 + MegaMHC | 858.06 | 4.157 | 2,982.46 | 96.51% | 23.18% |
| §6A 更新 DSpark，gate 关 | 871.73 | 4.143 | 2,988.80 | 96.74% | 23.02% |
| **§6B + MegaGate** | **894.99** | **4.072** | **2,976.02** | **96.89%** | **23.35%** |

**按配置划分的均值 E2E（ms）与总体降幅**

要衡量 MegaGate 的效果，请比较 **6A 与 6B**。两者都使用更新后的 DSpark 草稿。在 0.93、并发 32 下，在 Decode 上启用 MegaGate 使均值 E2E 降低 **0.43%**。在并发 8 下，均值 E2E 从第 5 节的 2,134.11 ms 升至 6A 的 2,191.64 ms，再降至 6B 的 2,104.33 ms。

在 0.50 并发 8 和 0.70 并发 16 下，6B 快于 6A 但慢于第 5 节。最后一列把 6B 与第 1 节直接对比，其中包含从第 5 节到 6A 的变化，而逐项优化的百分比没有计入这一变化。

| 目标命中率 | 并发 | 1 基线 | 2 尾部图 | 3 Indexer | 4 MegaMoE | 5 MegaMHC | 6A Gate 关 | 6B Gate 开 | E2E 降幅（1 → 6B） |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.50 | 4 | 3156.70 | 2836.90 | 2803.87 | 2610.59 | 2537.04 | 2532.54 | 2512.59 | 20.40% |
| 0.50 | 8 | 4704.57 | 3690.45 | 3634.31 | 3281.08 | 3230.08 | 3259.66 | 3250.77 | 30.90% |
| 0.70 | 8 | 3201.38 | 2891.80 | 2843.57 | 2634.35 | 2539.49 | 2531.89 | 2520.52 | 21.27% |
| 0.70 | 16 | 5642.88 | 4459.50 | 4392.95 | 3957.93 | 3903.25 | 3941.65 | 3940.12 | 30.18% |
| 0.93 | 8 | 2665.46 | 2389.46 | 2412.35 | 2217.03 | 2134.11 | 2191.64 | 2104.33 | 21.05% |
| 0.93 | 16 | 3118.77 | 2834.79 | 2794.64 | 2523.34 | 2413.51 | 2421.43 | 2368.35 | 24.06% |
| 0.93 | 24 | 3564.93 | 3258.19 | 3208.13 | 2852.64 | 2763.94 | 2760.52 | 2705.05 | 24.12% |
| 0.93 | 32 | 3882.58 | 3534.18 | 3465.39 | 3099.52 | 2982.46 | 2988.80 | 2976.02 | 23.35% |

**§7 · 双机 AgentX 回放，并发 96**

在原始实验 checkout 上，我们用并发 96 的 AgentX 回放在双机部署上评估了 PD 协同。在引擎优化已启用的前提下，把 Prefill 计算与 KV 传输重叠，进一步把均值 TTFT 降低 **4.80%**、中位 TTFT 降低 **9.36%**。

| 配置 | 均值 TTFT (ms) | P50 TTFT (ms) | 均值 TPOT (ms/token) |
| --- | --- | --- | --- |
| 基线 | 2,260.16 | 1,226.09 | 13.04 |
| 引擎优化 | 788.78 | 336.02 | 11.00 |
| + PD 协同 | **750.96** | **304.56** | **10.95** |

该回放使用不同的部署拓扑和请求调度，因此我们单独报告其结果。

### GSM8K 准确率

第 1–6 节使用 64 线程和 4,096 token 输出上限。每个分数来自一次评估。

| 节 | 配置 | 正确 / 总数 | 准确率 |
| --- | --- | --- | --- |
| 1 | 基线 | 1,277/1,319 | 96.82% |
| 2 | 尾部图 | 1,279/1,319 | 96.97% |
| 3 | FP8 Indexer | 1,277/1,319 | 96.82% |
| 4 | MegaMoE | 1,277/1,319 | 96.82% |
| 5 | MegaMHC | 1,273/1,319 | 96.51% |
| 6A | MegaGate 关 | 1,276/1,319 | 96.74% |
| 6B | Decode 启用 MegaGate | 1,278/1,319 | 96.89% |

两种 MegaGate 配置共同答对 1,271 道题。5 道仅在 gate 关闭时答对，7 道仅在开启时答对。两次运行都没有错误或截断。两道题的差异使任何可复现的准确率影响方向仍不确定。

## 附录

### 测量方法

对第 1–6 节，使用 SGLang 的 `generated-shared-prefix` 负载：一个分组、十个预热请求，种子为 `42 + shared_prefix_length + concurrency`。每个版本按其所在小节的 worker 设置启动。对于受控重跑，在预热前后直接冲刷两个 worker。每次运行核验四个成功响应，并在每个并发度下比较新计算的 token 数。

对每一组配对对比，E2E 降幅等于 `100 × (1 − 实验组均值 / 对照组均值)`。负降幅表示请求耗时更长。

### 运行顺序与缓存校验

- **第 2–5 节，目标 0.93。** 我们单独运行第 2 节，并按 3→4→5、4→5→3、5→3→4 的顺序在不同轮次中轮换其余三种配置。四者使用同一台主机、1017 checkpoint、服务器种子 42 和相同的 worker 容量，并启用请求计时。第 2–4 节使用同一份归档 DeepGEMM 构建。第 3–5 节的 36 次运行覆盖 18,432 个被测请求和 144 次成功的缓存冲刷。在一次 Decode 传输失败后，我们重复了一次完整部署，并只采用替换后的运行。
- **第 3–5 节，目标 0.50 和 0.70。** 较早的路由器冲刷未能清空 worker，预热缓存因此保留在位。三个阶段在每个用例下处理的新 token 数量一致。我们把这些历史对比与 0.93 重跑分开保留。
- **第 6 节。** 48 次运行在同一构建上跨两种设置覆盖 21,504 个被测请求和 192 次成功冲刷。请求计时处于禁用状态。

在 0.93 负载的每个并发度下，我们各检查了第 2–5、6A 和 6B 节的三次运行。全部 18 次运行具有相同的输入长度序列和相同的新计算 token 数。

| 并发 | 检查的运行数 | 每次运行输入 token 数 | 每次运行新计算的 Prefill token 数 | 实际命中率 |
| --- | --- | --- | --- | --- |
| 8 | 18 | 34,333,885 | 2,297,533 | 93.308% |
| 16 | 18 | 34,282,857 | 2,246,505 | 93.447% |
| 24 | 18 | 34,310,486 | 2,274,134 | 93.372% |
| 32 | 18 | 34,335,040 | 2,298,688 | 93.305% |

### 软件版本与 Pull Request

对第 1–6 节，请使用我们[复现分支](https://github.com/JIANGBOFENG/sglang/tree/codex/dsv41-flash-h200-1p1d-repro)中链接的「公开 checkout」哈希。每个公开版本与其对应实验版本拥有相同的源代码树。第 7 节的链接指向公开移植版合入我们 fork 的合并提交；第 8 节指向上游 EPLB 合并。

| 节 | 公开 checkout | 参考 | 上游状态（2026 年 12 月 18 日） |
| --- | --- | --- | --- |
| 1 · 基线 | [`fba287ba36`](https://github.com/JIANGBOFENG/sglang/commit/fba287ba3613bb3d0d997b1c655bcaddd6f1e2d6) | [第一篇](https://www.lmsys.org/blog/2026-11-05-deepseek-v41-h200-pd-optimization/) | 基础版本 |
| 2 · 尾部图 | [`1266091adb`](https://github.com/JIANGBOFENG/sglang/commit/1266091adbcd7ac0e042f44ce19d577f4c33a9e4) | [SGLang #51749](https://github.com/sgl-project/sglang/pull/51749) | SGLang 未合并 |
| 3 · FP8 Indexer | [`4a2515a1bf`](https://github.com/JIANGBOFENG/sglang/commit/4a2515a1bfa8e4bb54f77dfb16a3fdbabf174aae) | [SGLang #50719](https://github.com/sgl-project/sglang/pull/50719) · [#49066](https://github.com/sgl-project/sglang/pull/49066) · [#49068](https://github.com/sgl-project/sglang/pull/49068) [#55269](https://github.com/sgl-project/sglang/pull/55269) · [#58718](https://github.com/sgl-project/sglang/pull/58718) · [#58719](https://github.com/sgl-project/sglang/pull/58719) | Prefill 与 BF16 key 复用已合并；三个 FP8 Decode PR 均未合并 |
| 4 · MegaMoE | [`11a5dc8b5c`](https://github.com/JIANGBOFENG/sglang/commit/11a5dc8b5cb3ca5d7bdab354fbfbe8463f511957) | [SGLang #54934](https://github.com/sgl-project/sglang/pull/54934) · [deepseek-ai/DeepGEMM #473](https://github.com/deepseek-ai/DeepGEMM/pull/473) · [sgl-project/DeepGEMM #176](https://github.com/sgl-project/DeepGEMM/pull/176) | SGLang 与 #473 未合并，#176 已合并 |
| 5 · MegaMHC | [`f715fa169a`](https://github.com/JIANGBOFENG/sglang/commit/f715fa169a8f4bae45a3a406ef978ce0dc4b6a2d) | [SGLang #55218](https://github.com/sgl-project/sglang/pull/55218) · [DeepGEMM #172](https://github.com/sgl-project/DeepGEMM/pull/172) · [#205](https://github.com/sgl-project/DeepGEMM/pull/205) | SGLang 未合并，#172 已合并，#205 未合并 |
| 6 · MegaGate | [`632ee70201`](https://github.com/JIANGBOFENG/sglang/commit/632ee70201435752cd83f5a81eea2e7db3fd13e6) | [DeepGEMM #201](https://github.com/sgl-project/DeepGEMM/pull/201) · [#205](https://github.com/sgl-project/DeepGEMM/pull/205) | 两个 DeepGEMM PR 均未合并 |
| 7 · HiCache Linker | [`6ce1161550`](https://github.com/JIANGBOFENG/sglang/commit/6ce1161550536d6cd3d21bbf2ff8d11ea0eeefd0) | [SGLang #58039](https://github.com/sgl-project/sglang/pull/58039) · [SGLang #47919](https://github.com/sgl-project/sglang/pull/47919) · [SGLang #57007](https://github.com/sgl-project/sglang/pull/57007) · [Fork #1](https://github.com/JIANGBOFENG/sglang/pull/1) | 三个 SGLang PR 未合并，移植仅合入我们的 fork |
| 8 · EPLB | [`3e0c3c36b2`](https://github.com/sgl-project/sglang/commit/3e0c3c36b25ebf21b78732738908614002767967) | [SGLang #50710](https://github.com/sgl-project/sglang/pull/50710) | 已合入上游 |

第 5 节中独立的 [MegaMHC 算子基准测试](https://github.com/sgl-project/DeepGEMM/pull/172)使用一个内部 SGLang checkout 作为基线，内核使用 [DeepGEMM `f0b23797`](https://github.com/sgl-project/DeepGEMM/commit/f0b237979daae09c82541ba58873c872d9495d43)。

**DeepGEMM 构建。** 我们从 [`cc0f53ee5e7dd8219a26cb018ef4ecd7708ba681`](https://github.com/sgl-project/DeepGEMM/commit/cc0f53ee5e7dd8219a26cb018ef4ecd7708ba681) 出发，其中包含 SM90 MegaMoE（[#176](https://github.com/sgl-project/DeepGEMM/pull/176)）。我们 cherry-pick 了 [SM90 MegaMHC 与 MegaGate 改动](https://github.com/SYChen123/DeepGEMM/compare/6cff459f91d2561f442517f5c092f1a2be0e10d6...6fea0144b9cb9ef308f313962b0d7dc3252dc829)，并把 mHC 的宿主端分发适配到该基础之上。[DeepGEMM #205](https://github.com/sgl-project/DeepGEMM/pull/205) 在 [`codex/dsv41-h200-sm90-repro` 分支](https://github.com/JIANGBOFENG/DeepGEMM/tree/codex/dsv41-h200-sm90-repro)上提供这两种构建。

第 5 节请 checkout [`1d310dcb9f`](https://github.com/JIANGBOFENG/DeepGEMM/commit/1d310dcb9f993b0427cac630949191b6330f5a41) 并保持 MegaGate 禁用。第 6 节的两个分支都用 [`857cb9921b`](https://github.com/JIANGBOFENG/DeepGEMM/commit/857cb9921b9a0f6ebad0f4567713399e1323bc32)，它为较小的对齐 MegaGate 投影加入了持久化执行。在选定版本处，从仓库根目录运行 `bash build_sgl_deep_gemm.sh` 并安装 `dist/` 中的 wheel。

## 复现

以下命令覆盖第 1–6 节。在一台八卡 H200 主机上使用 1017 checkpoint。[环境搭建指南](https://github.com/JIANGBOFENG/sglang/blob/codex/dsv41-flash-h200-1p1d-repro/REPRODUCE.md#install-the-section-6-environment)以第 6 节为例。安装 SGLang 之前，请先 checkout 你要复现的小节对应的[公开版本](#软件版本与-pull-request)。

第 2–4 节使用同一份归档 DeepGEMM wheel。第 5 节在 `1d310dcb9f` 处构建 DeepGEMM；6A 和 6B 都使用 `857cb9921b`。按照 [DeepGEMM #205 中的构建说明](https://github.com/sgl-project/DeepGEMM/pull/205)操作，并在两个 worker 上安装同一份 wheel。

在每个终端中，把 `MODEL` 设为 checkpoint 目录，并通过环境变量提供相同的 `SGLANG_ADMIN_API_KEY`。这些命令为 Gloo 和 NCCL 使用 `bond0`。每次运行把 `RUN_DIR` 设为一个全新的、已存在的输出目录，`GSM8K_PATH` 设为 1,319 题的测试集。

### Prefill 与 Decode 启动命令

选择一对命令。在分开的终端中运行 Prefill 和 Decode，然后在第三个终端启动路由器。每次部署使用干净的 shell，避免上一次运行的 flag 残留。

第 1 节 · 基线 Prefill 启动命令

```
GLOO_SOCKET_IFNAME=bond0 NCCL_SOCKET_IFNAME=bond0 CUDA_VISIBLE_DEVICES=0,1,2,3 \
MC_TE_METRIC=1 MC_TE_METRIC_INTERVAL_SECONDS=1 MC_SLICE_SIZE=262144 \
MC_INTRA_NVLINK=true MC_INTRANODE_NVLINK=true \
SGLANG_MOONCAKE_CUSTOM_MEM_POOL=INTRA_NODE_NVLINK SGLANG_DISAGGREGATION_ALL_CP_RANKS_TRANSFER=1 \
SGLANG_HUMMING_INPUT_QUANT_CONFIG='{"dtype":"float8e4m3"}' \
SGLANG_JIT_DEEPGEMM_FAST_WARMUP=1 SGLANG_UVICORN_WORKER_HEALTHCHECK_TIMEOUT=120 \
sglang serve --model-path "$MODEL" --trust-remote-code --language-model-only \
  --tp 4 --ep 4 --disaggregation-mode prefill --disaggregation-transfer-backend mooncake \
  --moe-runner-backend humming --moe-a2a-backend none \
  --speculative-algorithm DSPARK --swa-full-tokens-ratio 0.05 --watchdog-timeout 1200 \
  --detokenizer-worker-num 8 --tokenizer-worker-num 8 --engram-config '{"placement":"cpu"}' \
  --enable-prefill-cp --cp-strategy interleave --enable-decoder-swa-bounded-replay \
  --chunked-prefill-size 16384 --max-prefill-tokens 16384 \
  --cuda-graph-backend-prefill disabled \
  --max-running-requests 256 --mem-fraction-static 0.85 --disaggregation-bootstrap-port 8761 \
  --host 127.0.0.1 --dist-init-addr 127.0.0.1:5557 --port 30011
```

第 1 节 · 基线 Decode 启动命令

```
GLOO_SOCKET_IFNAME=bond0 NCCL_SOCKET_IFNAME=bond0 CUDA_VISIBLE_DEVICES=4,5,6,7 \
MC_TE_METRIC=1 MC_TE_METRIC_INTERVAL_SECONDS=1 MC_SLICE_SIZE=262144 \
MC_INTRA_NVLINK=true MC_INTRANODE_NVLINK=true \
SGLANG_MOONCAKE_CUSTOM_MEM_POOL=INTRA_NODE_NVLINK SGLANG_DISAGGREGATION_ALL_CP_RANKS_TRANSFER=1 \
SGLANG_HUMMING_INPUT_QUANT_CONFIG='{"dtype":"float8e4m3"}' \
SGLANG_JIT_DEEPGEMM_FAST_WARMUP=1 SGLANG_UVICORN_WORKER_HEALTHCHECK_TIMEOUT=120 \
sglang serve --model-path "$MODEL" --trust-remote-code --language-model-only \
  --tp 4 --ep 4 --disaggregation-mode decode --disaggregation-transfer-backend mooncake \
  --moe-runner-backend humming --moe-a2a-backend none \
  --speculative-algorithm DSPARK --swa-full-tokens-ratio 0.05 --watchdog-timeout 1200 \
  --detokenizer-worker-num 8 --tokenizer-worker-num 8 --engram-config '{"placement":"cpu"}' \
  --attn-dp-size 4 --enable-dp-lm-head --cuda-graph-max-bs-decode 256 \
  --max-running-requests 384 --mem-fraction-static 0.8 \
  --host 127.0.0.1 --dist-init-addr 127.0.0.1:5757 --port 30012
```

对第 2–5 节，从基线命令出发，按顺序应用各节的改动。从第 2 节起，在两个 worker 上设置 `--random-seed 42 --speculative-num-draft-tokens 6`，并把 `--max-total-tokens` 在 Prefill 上设为 `13147136`、在 Decode 上设为 `9927680`。第 2 节重跑以及第 3–5 节的 0.93 重跑中，为两个 worker 加上 `--enable-metrics --enable-request-time-stats-logging`。

第 6 节的对比请使用「软件版本与 Pull Request」中列出的构建。下面的命令在锁定版本上运行 6B，使用实验的 FP8 Indexer 开关以及 Prefill 和 Decode 分开的 MegaMHC 开关。[SGLang #55218](https://github.com/sgl-project/sglang/pull/55218) 的统一开关对这些版本无效。要运行 6A，只需把 Decode 命令中的 `SGLANG_OPT_DEEPGEMM_MEGA_GATE=1` 改为 `0`。在部署之间重启两个 worker 和路由器。

第 6 节 · 6A 与 6B 共用的 Prefill 启动命令

```
GLOO_SOCKET_IFNAME=bond0 NCCL_SOCKET_IFNAME=bond0 CUDA_VISIBLE_DEVICES=0,1,2,3 \
MC_TE_METRIC=1 MC_TE_METRIC_INTERVAL_SECONDS=1 MC_SLICE_SIZE=262144 \
MC_INTRA_NVLINK=true MC_INTRANODE_NVLINK=true \
SGLANG_MOONCAKE_CUSTOM_MEM_POOL=INTRA_NODE_NVLINK SGLANG_DISAGGREGATION_ALL_CP_RANKS_TRANSFER=1 \
SGLANG_HUMMING_INPUT_QUANT_CONFIG='{"dtype":"float8e4m3"}' \
SGLANG_JIT_DEEPGEMM_FAST_WARMUP=1 SGLANG_UVICORN_WORKER_HEALTHCHECK_TIMEOUT=120 \
SGLANG_OPT_DSV41_SM90_DEEPGEMM_PREFILL=1 \
SGLANG_OPT_DSV41_MEGA_MHC_SM90_PREFILL=1 SGLANG_OPT_DEEPGEMM_MEGA_GATE=0 \
sglang serve --model-path "$MODEL" --trust-remote-code --language-model-only \
  --tp 4 --ep 4 --disaggregation-mode prefill --disaggregation-transfer-backend mooncake \
  --moe-runner-backend deep_gemm --moe-a2a-backend megamoe \
  --speculative-algorithm DSPARK --swa-full-tokens-ratio 0.05 --watchdog-timeout 1200 \
  --detokenizer-worker-num 8 --tokenizer-worker-num 8 --engram-config '{"placement":"cpu"}' \
  --random-seed 42 --max-total-tokens 13147136 --speculative-num-draft-tokens 6 \
  --enable-prefill-cp --cp-strategy interleave --enable-decoder-swa-bounded-replay \
  --chunked-prefill-size 16384 --max-prefill-tokens 16384 \
  --cuda-graph-backend-prefill breakable --enable-decoder-tail-cuda-graph \
  --cuda-graph-max-bs-prefill 16384 --cuda-graph-prefill-max-context 1024000 \
  --max-running-requests 256 --mem-fraction-static 0.85 --disaggregation-bootstrap-port 8761 \
  --host 127.0.0.1 --dist-init-addr 127.0.0.1:5557 --port 30011
```

第 6B 节 · 启用 MegaGate 的 Decode 启动命令

```
GLOO_SOCKET_IFNAME=bond0 NCCL_SOCKET_IFNAME=bond0 CUDA_VISIBLE_DEVICES=4,5,6,7 \
MC_TE_METRIC=1 MC_TE_METRIC_INTERVAL_SECONDS=1 MC_SLICE_SIZE=262144 \
MC_INTRA_NVLINK=true MC_INTRANODE_NVLINK=true \
SGLANG_MOONCAKE_CUSTOM_MEM_POOL=INTRA_NODE_NVLINK SGLANG_DISAGGREGATION_ALL_CP_RANKS_TRANSFER=1 \
SGLANG_HUMMING_INPUT_QUANT_CONFIG='{"dtype":"float8e4m3"}' \
SGLANG_JIT_DEEPGEMM_FAST_WARMUP=1 SGLANG_UVICORN_WORKER_HEALTHCHECK_TIMEOUT=120 \
SGLANG_OPT_DSV41_SM90_FP8_INDEX_DECODE=1 SGLANG_OPT_DSV41_VERIFY_INDEXER_BF16_K_REUSE=1 \
SGLANG_OPT_DSV41_MEGA_MHC_SM90_DECODE=1 SGLANG_OPT_DEEPGEMM_MEGA_GATE=1 \
sglang serve --model-path "$MODEL" --trust-remote-code --language-model-only \
  --tp 4 --ep 4 --disaggregation-mode decode --disaggregation-transfer-backend mooncake \
  --moe-runner-backend deep_gemm --moe-a2a-backend megamoe \
  --speculative-algorithm DSPARK --swa-full-tokens-ratio 0.05 --watchdog-timeout 1200 \
  --detokenizer-worker-num 8 --tokenizer-worker-num 8 --engram-config '{"placement":"cpu"}' \
  --random-seed 42 --max-total-tokens 9927680 --speculative-num-draft-tokens 6 \
  --attn-dp-size 4 --enable-dp-lm-head --cuda-graph-max-bs-decode 256 \
  --max-running-requests 384 --mem-fraction-static 0.8 \
  --host 127.0.0.1 --dist-init-addr 127.0.0.1:5757 --port 30012
```

### Router 启动命令

共用的路由器启动命令

```
python -m sglang_router.launch_router --pd-disaggregation \
  --prefill-policy round_robin --decode-policy round_robin \
  --prefill http://127.0.0.1:30011 8761 --decode http://127.0.0.1:30012 \
  --host 127.0.0.1 --port 8009 --disable-circuit-breaker
```

### 性能基准测试

我们使用 SGLang 的 `generated-shared-prefix` 负载，配合一个[基准测试入口](https://github.com/JIANGBOFENG/sglang/blob/abe03ca40c227d0c972d819b9fd82be562113e86/benchmark/dsv41_h200_1p1d/benchmark_runner.py)，它在预热前后直接冲刷两个 worker。复现较早版本时，请从复现分支单独获取该脚本。

下面的示例使用 61,440 token 共享前缀、4,096 token 请求后缀、512 token 目标输出长度和并发 24。基准测试种子为 `42 + 61440 + 24 = 61506`。

推理服务基准测试 · 61,440 共享 token，并发 24

```
python benchmark/dsv41_h200_1p1d/benchmark_runner.py \
  --backend sglang --host 127.0.0.1 --port 8009 --model "$MODEL" \
  --dataset-name generated-shared-prefix --gsp-num-groups 1 \
  --num-prompts 512 --gsp-prompts-per-group 512 \
  --gsp-system-prompt-len 61440 --gsp-question-len 4096 --gsp-output-len 512 \
  --max-concurrency 24 --seed 61506 --warmup-requests 10 --flush-cache \
  --output-details --output-file "$RUN_DIR/metrics.jsonl" --disable-tqdm
```

核验 `VERIFIED_INITIAL_FLUSH` 和 `VERIFIED_WORKER_FLUSH` 对 Prefill 和 Decode worker 都报告 HTTP 200。每次受控运行应产生四次成功的缓存冲刷。

其他负载请按「背景」一节中的负载表调整前缀长度、后缀长度、并发度和请求数。把 `--num-prompts` 和 `--gsp-prompts-per-group` 都设为请求数，并使用 `42 + shared_prefix_length + concurrency` 作为种子。

### 准确率评估

GSM8K 准确率命令 · 第 1–6 节

```
sgl-eval run gsm8k --base-url http://127.0.0.1:8009/v1 \
  --num-threads 64 --max-tokens 4096 --from-dataset "$GSM8K_PATH" \
  --out-dir "$RUN_DIR/gsm8k"
```

### 第 7 节 · 双机回放

在[我们的 SGLang fork](https://github.com/JIANGBOFENG/sglang) 中 checkout [`6ce1161550`](https://github.com/JIANGBOFENG/sglang/commit/6ce1161550536d6cd3d21bbf2ff8d11ea0eeefd0)。在分开的主机上各运行一个四卡 Prefill worker 和一个四卡 Decode worker。在每台主机上，把一个 RDMA 接口专用于 1 TiB Mooncake 存储，并把其余 GPU 本地接口传给 `--disaggregation-ib-device`。支持的拓扑与启动设置见[复现指南第 7 节](https://github.com/JIANGBOFENG/sglang/blob/6ce1161550536d6cd3d21bbf2ff8d11ea0eeefd0/REPRODUCE.md#7-hicache-linker-with-split-pd-transfers)。

要在公开移植版中比较传输策略，请保持 Prefill、基数树缓存和 Linker 设置不变。在 Decode 上，把 `decode_pool_share` 设为 `0` 表示直接传输，设为 `50` 表示最多查询一半符合条件的缺失 FULL 页（向下取整），设为 `100` 表示全部查询。这些百分比针对页数。第 7.3 节的三种配置比较的是引擎与 PD 优化，并不对应这三个取值。

要得到可比较的运行，请选择一个公开的全上下文 WEKA 数据集，用 AgentX 在并发 96 下回放。各配置之间保持请求和发送时间不变。在第 10–60 分钟收集 TTFT 和 TPOT，并把协同运行与「仅引擎」运行相比较。

要完全匹配我们 12,000 个请求的窗口，需要相同的数据集版本、请求选择和发送调度。[公开移植版](https://github.com/JIANGBOFENG/sglang/pull/1)提供了实现和 CPU 检查。

## 致谢

特别感谢 [BBuf](https://github.com/BBuf) 和 [pachi-33](https://github.com/pachi-33) 对这项工作的支持。同时感谢 [SGLang](https://github.com/sgl-project/sglang) 社区提供的分离式推理服务框架、[DeepGEMM](https://github.com/deepseek-ai/DeepGEMM) 贡献者在 Hopper 内核上的工作，以及 [Mooncake](https://github.com/kvcache-ai/Mooncake) 团队的 KV 传输引擎。

联系人：[Bofeng Jiang](https://github.com/JIANGBOFENG) — [1506692951@qq.com](mailto:1506692951@qq.com)。
