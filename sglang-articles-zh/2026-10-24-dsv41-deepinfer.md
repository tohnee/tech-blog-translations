---
title: "不止 DeepInfer：SGLang 交付了什么"
title_en: "More Than DeepInfer: What SGLang Delivers"
author: "The SGLang Team"
date: "October 24, 2026"
source: https://lmsys.org/blog/2026-10-24-dsv41-deepinfer/
translated: 2026-12-05
previewImg: /images/blog/dsv41_deepinfer/cover.jpg
type: blog
---

# 不止 DeepInfer：SGLang 交付了什么

**TL;DR**

- **在 DeepInfer 自己的基准上持平或领先。** 4x GB300 与 4x B300 上 prefill 吞吐最高 1.04 倍，64x GB300 上解码步长最多缩短 7.4%，其余点位差距在 1% 以内。
- **DeepInfer 的优化已进入 SGLang。** DeepSeek 的 kernel（含 Mega 系列）、DSpark 投机解码、SWA 有界重放与两种 Engram 放置方式均在 SGLang 主线运行。
- **完整的服务系统。** SGLang 是 API 服务器，并具备 DeepInfer README 列为「发布未包含」的 KV 缓存系统、prefill/decode 分离与副本间负载均衡。

DeepSeek 开源了 DeepInfer——其自有服务背后的推理引擎，以及它运行的 kernel。它为 DeepSeek-V4.1-Flash 的运行速度树立了标杆，因此我们用 DeepInfer 自己的基准、在相同硬件上测量了 SGLang。

## 集成了什么

SGLang 从支持 V4.1 的第一天起就运行 SWA 有界重放与主机内存 Engram 表。此后又加入了 DeepSeek 的 Mega kernel、跨 GPU 拆分 Engram 表的直接对等读取，以及更多执行优化。

**DeepSeek 的 kernel。** SGLang 集成了 FlashMLA、DeepGEMM、DeepEP、DeepSelect 与 TileLang kernel，以及 Mega 系列：MegaAttention、MegaMoE、MegaGate 与 Mega-mHC。MegaMoE 把 token 分发、专家 GEMM 与合并融合为一个 kernel。MegaAttention 是 B300 与 GB300 上的默认注意力路径，覆盖单机以及 prefill 与 decode 服务器。

![kernel 集成](/images/blog/dsv41_deepinfer/kernel-integration.svg)

**图 1：** SGLang 中集成的 kernel。

**并行策略。** SGLang 在 prefill 与 decode 都使用 DP 注意力加专家并行（DEP）。下文基准 prefill 用 DEP4、decode 用 64 张 GB300 上的 DEP64。SGLang 还支持 EPLB，在宽 EP 部署中均衡专家负载，见我们的 [MoE 负载均衡博客](https://www.lmsys.org/blog/2026-06-26-waterfill-lplb)。

**DSpark 投机解码。** SGLang 运行检查点的 [DSpark](https://www.lmsys.org/blog/2026-07-06-dspark-sglang/) 草稿模型，提出一块 token 由目标模型一起验证，减少生成回答所需的目标模型前向次数。

**SWA 有界重放。** 解码器重放只在最后 128 个提示 token 上运行靠后的解码层，更早的源层仍处理完整提示。前缀缓存命中时，编码器重放从最后 128 个缓存 token 重建缺失的滑动窗口 KV。

![SWA 有界重放](/images/blog/dsv41_deepinfer/swa-bounded-replay.svg)

**图 2：** SWA 有界重放：解码器重放与编码器重放。

**Engram 放置。** DeepInfer 允许把 Engram 表放在主机内存或设备内存，SGLang 两者都支持。`SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE=1` 时，每个节点在主机内存持有一份表，为 KV 缓存留出最多 HBM。`SGLANG_OPT_DSV41_ENGRAM_PEER_SHARDS=1` 时，表跨 GPU 拆分，每个 GPU 通过 NVLink 直接从对等方读取所需行，查找前后无需 all-gather 或 reduce-scatter。

![Engram 放置](/images/blog/dsv41_deepinfer/engram-placement.svg)

**图 3：** Engram 表放在主机内存，或跨 GPU 拆分并直接对等读取。

**零开销调度。** 自 v0.4（2024 年 12 月）起，SGLang 的调度器在 GPU 运行第 N 步时在 CPU 上准备第 N+1 步，把调度与 GPU 执行重叠。DeepInfer 的文档将这一设计归功于 SGLang。

![零开销调度](/images/blog/dsv41_deepinfer/zero-overhead-scheduling.svg)

**图 4：** 零开销调度：GPU 运行当前步时 CPU 准备下一步。

**DeepSeek 的聊天格式。** 提示渲染与输出解析使用 DeepSeek 自己的 `deepseek-recipe` 包（[#45315](https://github.com/sgl-project/sglang/pull/45315)、[#45907](https://github.com/sgl-project/sglang/pull/45907)、[#46219](https://github.com/sgl-project/sglang/pull/46219)），因此 SGLang API 中的推理与工具调用遵循 DeepSeek 格式。语法约束解码支持 JSON schema、正则与 EBNF。

## 结果

![GB300 与 B300 上的 prefill，64x GB300 上的 decode](/images/blog/dsv41_deepinfer/results.svg)

**图 5：** 4x GB300 与 4x B300 上的 prefill，64x GB300（EP64）上的 decode。

**实测**（实线）为我们对 SGLang 与 DeepInfer 的基准运行。**已发布**（虚线）为 DeepInfer 最初发布的 [prefill](https://github.com/deepseek-ai/DeepInfer/blob/774ce244b87cc0eb8d4b94ab9f5de2ab22049f01/doc/images/prefill_pareto.png) 与 [decode](https://github.com/deepseek-ai/DeepInfer/blob/774ce244b87cc0eb8d4b94ab9f5de2ab22049f01/doc/images/decode_pareto.png) 结果，数值读自这些图。正文中的 prefill 对比使用实测 DeepInfer 曲线，取每点最快的已测配置。

设置见[附录](#appendix-benchmark-setup)。简版：

- **Prefill，4x GB300。** SGLang 达到 prefill 吞吐的最高 1.04 倍：每 GPU 每步 4K、32K、64K 新 token 时领先，8K 与 16K 持平。
- **Prefill，4x B300。** 最高 1.04 倍：4K、8K、32K 领先，16K 与 64K 持平。
- **Decode，64x GB300（EP64）。** 每 GPU 16 到 256 请求区间，SGLang 步长缩短 1.1% 到 7.4%，8 请求时持平。

### 速度从何而来

Mega-mHC 直接喂给 MegaMoE，注意力为输出投影产出 MXFP8，prefill 压缩器与请求窗口 KV 拷贝使用融合 kernel。这些改动减少了中间内存流量与 kernel 启动次数。

可断点 CUDA 图覆盖每 GPU 最多 8K token 的 prefill 步，包括长上下文与数据并行注意力。解码器重放使用按有界后缀尺寸的独立图，因此当大 prefill 步的其余部分以 eager 运行时，这些层仍从 CUDA 图重放。

## SGLang 额外提供什么

DeepInfer 的 README 列出三个完整推理服务所需但其发布未包含的组件。SGLang 三者齐备。

![SGLang 服务栈](/images/blog/dsv41_deepinfer/serving-stack.svg)

**图 6：** Linker 把本地 L1 GPU 缓存直接连到共享 L3 存储。

**KV 缓存系统。** SGLang 的统一 radix 缓存跨请求与会话轮次复用 KV，对这类混合模型同样适用。上图所示配置用 Linker 把 L1 GPU 缓存直接连到共享 L3 存储（如 3FS 或 Mooncake）。HiCache 也支持主机内存 L2 层，供需要的部署使用。

**Prefill/Decode 分离。** SGLang 在独立服务器上运行 prefill 与 decode，KV 传输后端任选：Mooncake、NIXL 或 MORI。

**副本间负载均衡。** SGLang 的模型网关把请求分发到各副本，并支持基于缓存前缀的路由。

在此之上，SGLang 是 API 服务器，带推理与工具调用解析，支持 NVIDIA GB300、B300、B200、H200 与 AMD MI355X。

## 致谢

感谢 DeepSeek 开源 DeepInfer、FlashMLA、DeepGEMM 与 DeepEP，并如此详细地记录其推理系统。

## 附录：基准设置

两个引擎在相同硬件上运行 DeepInfer 自己的基准。SGLang prefill 在 [`7d996300b9`](https://github.com/sgl-project/sglang/commit/7d996300b98e3f74a7e79adefbac4d95de0da508)、decode 在 [`3b95120f00`](https://github.com/sgl-project/sglang/commit/3b95120f000cbd787a2832ca22dde4b4801f7260)，DeepInfer 在 [`774ce24`](https://github.com/deepseek-ai/DeepInfer/commit/774ce244b87cc0eb8d4b94ab9f5de2ab22049f01)。双方的启动命令与基准客户端见[此 gist](https://gist.github.com/sglang-bot/f03d7d0dd268b0386177eb2ef09f8b3b)。要真正服务该模型，请按 [cookbook 页面](https://docs.sglang.ai/cookbook/autoregressive/DeepSeek/DeepSeek-V4_1)操作；下述设置（如均衡专家路由）仅为对比而存在。

### Prefill

- **负载与机器。** 我们用 DeepInfer 的 prefill 基准：每个请求 128K token 上下文加 4K 新 token，每 GPU 每步 prefill B 个新 token，从 4K 到 64K。两个引擎在同一 4 GPU 节点上运行相同权重，DP4/EP4，均衡专家路由，EPLB 关闭，32 个冗余专家。DeepInfer 取每点两种 Engram 放置（主机或 GPU 内存）中最快者，各用其默认值与 64K 设置。SGLang 把 Engram 表跨 GPU 拆分，均匀散布冗余专家，并启用若干尚未默认开启的优化。
- **差异。** DeepInfer 测量 GPU 0 上约 9 个批次的 prefill 耗时。我们的 SGLang 结果取每 GPU 上 20% 与 90% 请求完成点之间所有完整批次的平均。DeepInfer 在每 GPU 的请求间重复同一提示，SGLang 则每请求用不同新 token。

### Decode

- **负载与机器。** 我们在 64 张 GB300（16 节点，DP64/EP64）上复现 DeepInfer 的 decode 基准负载：128K token 上下文带共享缓存前缀，每 GPU 固定请求数，每步 3 个草稿 token 静态验证（每个请求验证完整草稿块），均衡专家路由，384 个路由专家加 64 个冗余专家。图表按每步接受 3.25 个 token 把步长换算为 token 数。
- **差异。** SGLang 把 Engram 表放在设备上，DeepInfer 放在主机内存；DeepInfer 的草稿模型带 64 个冗余专家，SGLang 的草稿没有。
