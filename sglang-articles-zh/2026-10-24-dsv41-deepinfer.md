---
title: "不止于 DeepInfer：SGLang 交付了什么"
title_en: "More Than DeepInfer: What SGLang Delivers"
author: "The SGLang Team"
date: "October 24, 2026"
source: https://lmsys.org/blog/2026-10-24-dsv41-deepinfer/
translated: 2026-12-05
previewImg: /images/blog/dsv41_deepinfer/cover.jpg
type: blog
---

# 不止于 DeepInfer：SGLang 交付了什么

> 原文：[More Than DeepInfer: What SGLang Delivers](https://lmsys.org/blog/2026-10-24-dsv41-deepinfer/) · LMSYS Blog · The SGLang Team

SGLang 团队 2026 年 10 月 24 日

本页目录

- [集成了什么](#what-is-integrated)
- [结果](#results)
- [速度来自哪里](#where-the-speed-comes-from)
- [SGLang 额外提供的能力](#what-sglang-adds)
- [致谢](#acknowledgments)
- [附录：基准测试设置](#appendix-benchmark-setup)
- [预填充](#prefill)
- [解码](#decode)

**TL;DR**

- **在 DeepInfer 自己的基准上持平或领先。** 在 4x GB300 与 4x B300 上预填充吞吐最高达 1.04 倍，在 64x GB300 上解码步时长最多缩短 7.4%，其余测点差距在 1% 以内。
- **DeepInfer 的优化已进入 SGLang。** DeepSeek 的算子（包括 Mega 系列）、DSpark 投机解码、SWA 有界重放以及两种 Engram 放置方式均已在 SGLang 主干中运行。
- **完整的推理服务系统。** SGLang 是一个 API server，并具备 KV 缓存系统、预填充/解码分离以及跨副本负载均衡——这些都列在 DeepInfer README 中、未包含在其发布之内。

DeepSeek 开源了 DeepInfer——其自家服务背后的推理引擎，以及它所运行的算子。它为 DeepSeek-V4.1-Flash 的运行速度树立了标杆，因此我们用 DeepInfer 自己的基准，在相同硬件上测量了 SGLang 与它的对比。

## 集成了什么

SGLang 从支持 V4.1 的第一天起就运行着 SWA 有界重放与主机内存 Engram 表。此后又陆续加入了 DeepSeek 的 Mega 算子、跨 GPU 拆分 Engram 表的直接对端读取，以及更多执行优化。

**DeepSeek 的算子。** SGLang 集成了 FlashMLA、DeepGEMM、DeepEP、DeepSelect 与 TileLang 算子，以及 Mega 系列：MegaAttention、MegaMoE、MegaGate 与 Mega-mHC。MegaMoE 把 token dispatch、专家 GEMM 与 combine 融合进一个 kernel。MegaAttention 是 B300 与 GB300 上的默认注意力路径，覆盖单机以及预填充、解码两类服务器。

![算子集成](/images/blog/dsv41_deepinfer/kernel-integration.svg)

**图 1：** 集成进 SGLang 的算子。

**并行策略。** SGLang 对预填充与解码都使用 DP 注意力加专家并行（DEP）。下面的基准在预填充使用 DEP4，解码在 64 个 GB300 GPU 上使用 DEP64。SGLang 还支持 EPLB，用于在 wide-EP 部署中平衡专家负载，详见我们的 [MoE 负载均衡博客](https://www.lmsys.org/blog/2026-06-26-waterfill-lplb)。

**DSpark 投机解码。** SGLang 运行 checkpoint 自带的 [DSpark](https://www.lmsys.org/blog/2026-07-06-dspark-sglang/) 草稿模型，提出一个 token 块，由目标模型一并验证，从而减少生成一段响应所需的目标模型前向次数。

**SWA 有界重放。** 解码器重放只在最后 128 个 prompt token 上运行靠后的解码层，而较早的源层仍处理完整 prompt。命中前缀缓存时，编码器重放会从最后 128 个已缓存 token 重建缺失的滑窗 KV。

![SWA 有界重放](/images/blog/dsv41_deepinfer/swa-bounded-replay.svg)

**图 2：** SWA 有界重放：解码器重放与编码器重放。

**Engram 放置。** DeepInfer 允许把 Engram 表放在主机内存或设备内存中，SGLang 两种方式都支持。设置 `SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE=1` 时，每个节点在主机内存中保存一份表的副本，把最多的 HBM 留给 KV 缓存。设置 `SGLANG_OPT_DSV41_ENGRAM_PEER_SHARDS=1` 时，表被拆分到各 GPU 上，每个 GPU 通过 NVLink 直接从对端读取所需的行，查找前后不需要 all-gather 或 reduce-scatter。

![Engram 放置](/images/blog/dsv41_deepinfer/engram-placement.svg)

**图 3：** Engram 表放在主机内存中，或拆分跨 GPU 并直接对端读取。

**零开销调度。** 自 v0.4（2024 年 12 月）起，SGLang 的调度器会在 GPU 执行第 N 步的同时在 CPU 上准备第 N+1 步，把调度与 GPU 执行重叠起来。DeepInfer 的文档将这一设计归功于 SGLang。

![零开销调度](/images/blog/dsv41_deepinfer/zero-overhead-scheduling.svg)

**图 4：** 零开销调度：CPU 在 GPU 运行当前步的同时准备下一步。

**DeepSeek 的 chat 格式。** prompt 的渲染与输出的解析使用 DeepSeek 官方的 `deepseek-recipe` 包（[#45315](https://github.com/sgl-project/sglang/pull/45315)、[#45907](https://github.com/sgl-project/sglang/pull/45907)、[#46219](https://github.com/sgl-project/sglang/pull/46219)），因此 SGLang API 中的推理（reasoning）与工具调用遵循 DeepSeek 的格式。语法约束解码支持 JSON schema、正则表达式与 EBNF。

## 结果

![GB300 与 B300 上的预填充、64x GB300 上的解码](/images/blog/dsv41_deepinfer/results.svg)

**图 5：** 4x GB300 与 4x B300 上的预填充，64x GB300（EP64）上的解码。

**实测**（实线）展示了我们对 SGLang 与 DeepInfer 的基准运行结果。**已发布**（虚线）展示了 DeepInfer 最初公布的[预填充](https://github.com/deepseek-ai/DeepInfer/blob/774ce244b87cc0eb8d4b94ab9f5de2ab22049f01/doc/images/prefill_pareto.png)与[解码](https://github.com/deepseek-ai/DeepInfer/blob/774ce244b87cc0eb8d4b94ab9f5de2ab22049f01/doc/images/decode_pareto.png)结果，数值读取自这些图。正文中的预填充对比使用实测的 DeepInfer 曲线，取每个点上其测试过的最快配置。

设置见[附录](#appendix-benchmark-setup)。简版如下：

- **预填充，4x GB300。** SGLang 的预填充吞吐最高达 1.04 倍：在每 GPU 每步 4K、32K 与 64K 新 token 时领先，在 8K 与 16K 时持平。
- **预填充，4x B300。** 预填充吞吐最高达 1.04 倍：在 4K、8K 与 32K 时领先，在 16K 与 64K 时持平。
- **解码，64x GB300（EP64）。** 在每 GPU 16 到 256 个请求时，SGLang 的步时长短 1.1% 到 7.4%，在 8 时持平。

### 速度来自哪里

Mega-mHC 直接为 MegaMoE 供数，注意力为输出投影产出 MXFP8 结果，预填充压缩器与请求窗口 KV 拷贝使用融合算子。这些改动减少了中间显存流量与 kernel 启动次数。

可分段（breakable）CUDA 图覆盖每 GPU 最多 8K token 的预填充步，包括长上下文与数据并行注意力。解码器重放使用按有界后缀定尺寸的独立图，因此当大规模预填充步的其余部分以 eager 方式运行时，这些层仍能从 CUDA 图重放。

## SGLang 额外提供的能力

DeepInfer 的 README 列出了完整推理服务所需、但其发布未包含的三个组件。SGLang 全部提供。

![SGLang 推理服务栈](/images/blog/dsv41_deepinfer/serving-stack.svg)

**图 6：** Linker 将本地 L1 GPU 缓存直接连接到共享 L3 存储。

**KV 缓存系统。** SGLang 的统一基数树缓存（unified radix cache）跨请求、跨对话轮次复用 KV，对像这样的混合模型同样适用。上图所示的配置使用 Linker 把本地 L1 GPU 缓存直接连接到共享 L3 存储，例如 3FS 或 Mooncake。HiCache 还支持主机内存 L2 层，供需要的部署使用。

**预填充/解码分离。** SGLang 将预填充与解码运行在不同的服务器上，KV 传输后端可任选：Mooncake、NIXL 或 MORI。

**跨副本负载均衡。** SGLang 的模型网关（model gateway）把请求分发到各副本，并支持基于已缓存前缀的路由。

在此之上，SGLang 还是一个 API server，带推理（reasoning）与工具调用解析，支持 NVIDIA GB300、B300、B200、H200 以及 AMD MI355X。

## 致谢

感谢 DeepSeek 开源 DeepInfer、FlashMLA、DeepGEMM 与 DeepEP，并以如此详尽的文档记录其推理系统。

## 附录：基准测试设置

两个引擎在相同硬件上运行 DeepInfer 自己的基准。SGLang 预填充使用 [`7d996300b9`](https://github.com/sgl-project/sglang/commit/7d996300b98e3f74a7e79adefbac4d95de0da508)，解码使用 [`3b95120f00`](https://github.com/sgl-project/sglang/commit/3b95120f000cbd787a2832ca22dde4b4801f7260)，DeepInfer 使用 [`774ce24`](https://github.com/deepseek-ai/DeepInfer/commit/774ce244b87cc0eb8d4b94ab9f5de2ab22049f01)。两个引擎的启动命令与基准客户端见[这个 gist](https://gist.github.com/sglang-bot/f03d7d0dd268b0386177eb2ef09f8b3b)。要真正部署该模型，请遵循 [cookbook 页面](https://docs.sglang.ai/cookbook/autoregressive/DeepSeek/DeepSeek-V4_1)；下面列出的设置（例如均衡专家路由）仅为对比而存在。

### 预填充

- **负载与机器。** 我们使用 DeepInfer 的预填充基准：每个请求有 128K token 上下文和 4K 新 token，每个 GPU 每步预填充 B 个新 token，从 4K 到 64K。两个引擎运行在同样的 4 GPU 节点上，使用相同权重、DP4/EP4、均衡专家路由、关闭 EPLB，以及 32 个冗余专家。对于 DeepInfer，我们在每个点上取其两种 Engram 放置方式（主机内存或 GPU 内存）中最快的一种，各自使用其默认设置和 64K 设置。SGLang 将 Engram 表拆分跨 GPU，把冗余专家均匀铺开，并启用了几个尚未默认开启的优化。
- **差异。** DeepInfer 测量 GPU 0 上约 9 个 batch 的预填充耗时。我们的 SGLang 结果取所有 GPU 上、在 20% 与 90% 请求完成这两个时点之间每个完整 batch 的平均值。DeepInfer 在每个 GPU 上的请求间重复同一个 prompt，而 SGLang 每个请求使用不同的新 token。

### 解码

- **负载与机器。** 我们在 64 个 GB300 GPU（16 个节点，DP64/EP64）上对齐 DeepInfer 的解码基准负载：128K token 上下文、共享的已缓存前缀、每 GPU 固定请求数、每步 3 个草稿 token 并采用静态验证（每个请求都验证完整的草稿块）、均衡专家路由，以及 384 个路由专家加 64 个冗余专家。图表按每步接受 3.25 个 token 把步时间换算为 token 数。
- **差异。** SGLang 把 Engram 表放在设备上，DeepInfer 放在主机内存中；DeepInfer 的草稿模型带 64 个冗余专家，而 SGLang 的草稿模型没有。
