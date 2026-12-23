---
title: "别让一颗 NPU 拖垮你的 MoE 集群：深入 vLLM Ascend 的异步 EPLB"
title_en: "Don't Let One NPU Stall Your MoE Cluster: Inside vLLM Ascend's Async EPLB"
date: 2026-12-18
source: https://vllm.ai/blog/2026-12-18-vllm-ascend-eplb
crawled: 2026-12-22
translated: 2026-12-23
---

# 别让一颗 NPU 拖垮你的 MoE 集群：深入 vLLM Ascend 的异步 EPLB

> 原文：[Don't Let One NPU Stall Your MoE Cluster: Inside vLLM Ascend's Async EPLB](https://vllm.ai/blog/2026-12-18-vllm-ascend-eplb) · vLLM 博客

作者：Fuwei Tian

[#eplb](https://vllm.ai/blog/tags/eplb)[#moe](https://vllm.ai/blog/tags/moe)[#performance](https://vllm.ai/blog/tags/performance)[#hardware](https://vllm.ai/blog/tags/hardware)[#vllm-ascend](https://vllm.ai/blog/tags/vllm-ascend)

![启用 vLLM Ascend EPLB 前后各 NPU 上 MoE 专家负载的对比](https://vllm.ai/blog-assets/figures/vllm-ascend-eplb/fig1_eplb_overview.png)

启用 vLLM Ascend EPLB 前后各 NPU 上 MoE 专家负载的对比

在多颗 NPU 上服务 DeepSeek、Qwen3-MoE 或 GLM 等大型混合专家（MoE）模型时，团队通常会启用**专家并行（EP）**，把数百个专家切分到各设备上。

但在生产流量下，token 路由天然倾斜：少数热门专家让其宿主 NPU 饱和，而冷门专家大多闲置。由于每个 MoE 层都要跨 rank 同步，**最慢的那颗 NPU 会拖住整个集群**，同时推高首 token 时间（TTFT）和每输出 token 时间（TPOT）。

**EPLB（专家并行负载均衡，Expert Parallelism Load Balancer）**用一个简单的思路解决这一问题：**为热门专家创建额外副本并放到利用率低的 NPU 上，把负载摊开**。

要在生产中做到这一点而不伤害延迟，需要解决三个实际工程问题：规划不会来回震荡的放置方案、在不打断在线推理的前提下搬运数 MB 的专家权重，以及让路由查找和负载追踪与静态 graph 重放兼容。本文将走读 **vLLM Ascend（Model Runner V2，兼容 vLLM v0.34.0 与 `main`，支持 A2 / A3 / A5）**如何逐一解决这些问题，并附真实基准结果。

## 1. 纯异步三面架构：解耦规划、搬迁与推理

vLLM Ascend 没有重新实现一套并行负载均衡器，而是直接构建在上游 vLLM 的 EPLB 控制面（负载窗口与重排事务）之上，把昇腾特定的执行拆进三个平面——**控制面、搬迁面与数据面**——以逐层提交的方式完全异步运行：

![vLLM Ascend 的纯异步三面 EPLB 流水线](https://vllm.ai/blog-assets/figures/vllm-ascend-eplb/fig2_async_three_plane.png)

vLLM Ascend 的纯异步三面 EPLB 流水线

- **逐层异步提交，无全局停顿**：后台 worker 一次搬运一层的专家权重。只在前向步之间，主线程提交已完成的层、原地刷新其路由表，并通过延迟事件通知 worker 接收缓冲可以复用。前台推理从不为传输暂停，也绝不会读到写了一半的权重。
- **从第 0 步起就是均衡的**：配置冗余专家时，vLLM Ascend 在启动时把冗余副本轮询分布到所有 EP rank（而不是堆到最后几个 rank 上），让集群在第一次重排运行之前就拥有均衡的初始布局。

## 2. 核心设计要点

### 1. STAIR：面向突发流量的默认放置策略

与只看平均 token 数的贪心策略不同，vLLM Ascend 默认的 **STAIR（Statistically and Temporally Aware Incremental Rearrangement，统计与时间感知的增量重排，见 [RFC #17506](https://github.com/vllm-project/vllm-ascend/issues/17506)）**策略建模时间方差、共同激活和集群拓扑：

- **协方差感知的风险建模**：STAIR 把负载窗口压缩为按时间排序的桶（默认 64 个），计算加权均值、方差和**完整的专家间协方差矩阵**，并用分位数风险指标（`μ + z·σ`）为每个 rank 打分。倾向于同时飙高的两个专家会被放到不同 NPU 上，避免共振热点。
- **双滞回门与非回退检查**：只有当均衡度跌破相对阈值（默认 `0.95`）或绝对阈值（默认 `0.90`）时才触发重排，避免无谓的来回抖动。候选布局若使**均值**或 **P95** 的峰均 rank 不均衡度回退，则被拒绝。
- **拓扑预算与免 GIL 的子进程规划**：运维可以限制每 rank 与跨节点的搬迁量（例如 `cross_node_transfer_limit=0` 严格禁止跨节点移动）。保留的专家留在原有槽位，节点内搬迁优先。MoE 层在所有 EP rank 间轮询切分，并在**持久化的隔离子进程**中规划，让 CPU 规划完全离开主 Python 推理线程的 GIL。

### 2. HIXL 单边传输 + 无格式转换的原生 Fractal NZ

在昇腾 NPU 上，量化 MoE 权重通常在加载后被转换为昇腾 Cube 友好的分形布局 **`FRACTAL_NZ`**（包括参数化 C0 变体，如面向低比特量化的 `FRACTAL_NZ_C0_16`）。把权重转回 ND、经主机 CPU 内存中转、再在目标 NPU 上重转 NZ，会带来沉重延迟和 PCIe/CPU 争用。

![传统 CPU 中转 vs vLLM Ascend HIXL 单边原生 FRACTAL_NZ 传输](https://vllm.ai/blog-assets/figures/vllm-ascend-eplb/fig3_hixl_nz_vs_trad.png)

传统 CPU 中转 vs vLLM Ascend HIXL 单边原生 FRACTAL\_NZ 传输

- **HIXL 单边 `READ` 到专用接收缓冲**：默认情况下，接收方 NPU 发起单边 HIXL `READ`，直接从远端 NPU HBM 读入本地接收缓冲——**零主机 CPU 拷贝、推理期间零次写入在线权重、对发送方前台流零打断**。所有参与的专家权重和接收缓冲都以 2 MiB 对齐的合并区域注册，底层存储锁页。
- **原生 `FRACTAL_NZ` 保留与缓冲到工作区的提交**：每种量化方法通过 `get_eplb_weight_views()` 暴露其内核读取的确切张量。接收缓冲用 `torch_npu.empty_with_format` 分配，保留源专家的精确 NZ 格式与步长（避免 ACLNN 在普通 `empty_like` 下悄悄回退到 ND）。一层传输完成后，主线程在步间把这些原生 NZ 缓冲在设备上拷贝进在线权重工作区并刷新路由表——**供 Fused MoE / MegaMoE 内核直接使用，零格式转换**。
- **组内共识与 `NzCastSpec` 回退**：启动时，所有 EP rank 协商 HIXL 可用性（同时支持官方 `hixl` Python 包与内置 `ctypes` 绑定）。任何一个 rank 缺少匹配绑定时，整组干净地回退到 `torch_gloo`，并钳制未设置的 STAIR 迁移上限以避免中转风暴，同时在权重视图上携带统一的 **`NzCastSpec`** 配方，使参数化 NZ C0 变体（如 A5 上的 W4A8 MXFP4）仍能在设备上精确重建。

### 3. ACL Graph 安全与门控 + EPLB 算子融合

昇腾上的高吞吐服务高度依赖 **ACL Graph（静态图捕获与重放）**。为了把 EPLB 在热路径上的开销降到最低，数据面引入两项针对性优化：

- **固定形状的周期性路由表（不重捕 graph、不调 `.item()`）**：不做随机副本采样，每层使用固定形状的 `[1024, E]` 确定性设备表。提交时通过 `copy_(non_blocking=True)` 原地更新内容，保持张量身份和设备地址不变，因此 **ACL Graph 重放保持有效且零主机同步**。
- **融合的 Gating + EPLB 映射算子**：Softmax 与重归一化 Sigmoid 门控（分组与不分组皆可）直接与逻辑到物理的专家表查找融合，消除一次独立的映射内核启动。非融合路径使用启动 JIT 预热编译的无原子 Triton 内核。在 Atlas A3（CANN 9.2.0，1–8,192 行间 25 次 NPU Graph 重放的中位数，见 [PR #22911](https://github.com/vllm-project/vllm-ascend/pull/22911)），算子融合把延迟削减 **37.0%–80.7%**：

![Atlas A3 算子延迟对比：未融合 vs 融合的 gating 与 EPLB 映射](https://vllm.ai/blog-assets/figures/vllm-ascend-eplb/fig4_a3_fusion_benchmark.png)

Atlas A3 算子延迟对比：未融合 vs 融合的 gating 与 EPLB 映射

### 4. 宽广的量化与跨代硬件覆盖

得益于量化方法自有的权重视图与保格式传输，EPLB 支持昇腾各代的主流权重格式（块状 FP8、W4A16 等不支持的格式会在启动时快速失败，而不是悄悄出错）：

| 权重格式 | 状态 | 存储与传输行为 | 硬件 |
| --- | --- | --- | --- |
| **BF16 / FP16** | 支持 | 直接搬运未量化权重与偏置 | A2 / A3 / A5 |
| **W8A8 / W8A8 Dynamic** | 支持 | 持久化的逐专家权重（NZ 感知）与 scale（经 NPU 回归测试） | A2 / A3 / A5 |
| **W4A8** | 支持 | 持久化的逐专家权重（NZ 感知）、scale 与 scale 偏置 | A2 / A3 / A5 |
| **W4A4 / W8A8 MXFP** | 支持 | 直接搬运原生 ND 专家张量 | A5 |
| **W4A8 MXFP** | 支持 | 搬运逐专家 `FRACTAL_NZ` 权重列表（带 `NzCastSpec`）；scale 保持 ND | A5 |

> **注意：**A2 不支持冗余专家（`num_redundant_experts` 必须保持 `0`）；A3 和 A5 支持冗余专家。

### 5. 从上限 profiling 到零开销静态部署

![三步生产流程：测量上限、校准并导出、零开销静态服务](https://vllm.ai/blog-assets/figures/vllm-ascend-eplb/fig5_dynamic_to_static.png)

三步生产流程：测量上限、校准并导出、零开销静态服务

另外两项运维特性补全了生产部署：

- **面向 P/D 混部的相位过滤负载采集（`load_collection_phase`）**：专为预填充与解码流量有不同专家热点的 **P/D 混部（colocated Prefill/Decode）**部署打造。运维可以只采集 `prefill`（针对 TTFT）、`decode`（针对 TPOT）或 `all` 批次（分离式 PD 集群已按节点分离角色，无需此选项）。
- **内建可观测性（`ms_metrics`）**：开启均衡度日志后，`ms_metrics` 复用已归约的负载统计上报 `avg_tokens`、`max_tokens` 和 `balancedness`，无需额外集合通信，同时追踪每层 HIXL 迁移的专家数、传输请求数与字节量。

## 3. 端到端基准结果

在单台 **8× A5** 节点（CANN 9.3.0）上，我们以 **DP8 / TP1 / EP8 的 P/D 混部**配置（`FULL_DECODE_ONLY` ACL Graph）用 AISBench 基准测试了 **DeepSeek-V4.1-Flash（MXFP 量化 + 5-token MTP 投机解码）**（16K 输入 / 1K 输出，`ignore_eos`，固定并发 64，256/256 请求成功）。我们比较基线（关闭 EPLB）与异步 EPLB（`policy=stair`、`communicator=hixl`、`num_redundant_experts=8`、`window_size=300`、`step_interval=500`）：

![比较基线与 EPLB-HIXL 的 8x A5 端到端基准结果](https://vllm.ai/blog-assets/figures/vllm-ascend-eplb/fig6_e2e_a5_benchmark.png)

比较基线与 EPLB-HIXL 的 8x A5 端到端基准结果

- **吞吐 +7.5%**：即使在这个紧凑的单节点 EP8 集群上，总吞吐（`9,784.3 → 10,514.6 tok/s`）和输出吞吐（`562.5 → 604.5 tok/s`）都提升了 **7.5%**，256 个请求的总运行时间从 `466.0 s` 缩短到 `433.7 s`（**−6.9%**）。
- **更低的平均与尾延迟**：平均 TPOT 从 `105.6 ms` 降至 **`97.3 ms`（−7.9%）**，平均 E2EL 从 `113.4 s` 降至 `104.7 s`（**−7.7%**），TTFT P90 从 `14.15 s` 降至 `13.05 s`（**−7.8%**）——说明在线 EPLB 改善而非损害了预填充响应速度。
- **11 次在线迁移零可见停顿**：后台 worker 完成了 **11 个已提交的重排周期**（测量前另有 5 个预热周期），而 **ITL P99 从 `726.3 ms` 降至 `603.1 ms`（−17.0%）**，证实 HIXL 单边读取与异步逐层提交让前台解码保持流畅。

## 总结

vLLM Ascend 中的 EPLB 汇集了协方差感知调度（STAIR）、NPU 单边传输（HIXL）、graph 安全的融合路由内核、保格式的 `FRACTAL_NZ` 搬运，以及为昇腾硬件量身打造的动态转静态生产流程。

要在你自己的集群上试用或查阅全部配置选项，请看 [vLLM Ascend EPLB 用户指南](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/expert_parallelism_load_balancer.html)，也欢迎在 [vLLM Ascend 仓库](https://github.com/vllm-project/vllm-ascend)提 issue 或分享反馈。
