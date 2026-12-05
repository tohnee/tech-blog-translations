---
title: "SGLang 与 Miles 为 Amazon Ergo 提供 Day-0 支持"
title_en: "SGLang and Miles Add Day-0 Support for Amazon Ergo"
author: "SGLang & Miles Team, Amazon FMR, NVIDIA"
date: "December 1, 2026"
source: https://lmsys.org/blog/2026-12-01-amazon-ergo/
translated: 2026-12-05
previewImg: /images/blog/amazon-ergo/cover.png
type: blog
---

# SGLang 与 Miles 为 Amazon Ergo 提供 Day-0 支持

> 原文：[SGLang and Miles Add Day-0 Support for Amazon Ergo](https://lmsys.org/blog/2026-12-01-amazon-ergo/) · LMSYS Blog · SGLang & Miles Team, Amazon FMR, NVIDIA

我们很高兴宣布 SGLang 与 Miles 对 **Amazon Ergo** 的 Day-0 支持。Ergo 是 Amazon Frontier Model Research（FMR）的首个开源权重发布，今天在 AWS re:Invent 主题演讲上公布。它是为智能体化编码与专业工作打造的混合专家（MoE）模型。

与 Amazon FMR 和 NVIDIA 合作，SGLang 在发布当天就让 Ergo 跑在 NVIDIA Vera Rubin、GB300、B300 与 B200 上。Miles 从第一天起就支持 RL 后训练。

完整模型细节、基准结果与许可信息，见 About Amazon 上的 Amazon [Ergo 公告](https://www.aboutamazon.com/amazon-ergo)与 Hugging Face 上的 [Ergo 模型卡](https://huggingface.co/Amazon-FMR/Ergo)。

## 要点

- **模型：** 1.1T 总参数 / 55B 激活的 MoE，256 个路由专家（top-8）加一个共享专家，滑动窗口与全局注意力混合，1M 上下文、128K 最大输出。以 MXFP4、MXFP8 与 BF16 三种精度发布，SGLang 三者都能服务。
- **性能：** 在 SemiAnalysis AgentX 编码智能体轨迹上，使用 MXFP4 权重时，SGLang 在 NVIDIA Vera Rubin 上每 GPU 最高服务 76,115 tokens/s，在 GB300 上为 43,874，单流在 Vera Rubin 上达 655 tokens/s。在相同每用户 token 速率下，Vera Rubin 的每 GPU 吞吐最高是 GB300 的 **10 倍**。[查看性能曲线](#nvidia-agentx)
- **硬件：** NVIDIA Vera Rubin、GB300、B300、B200 与 2× NVIDIA DGX Station；AWS Trainium3。
- **Miles Day-0 RL：** 在 16 张 GB300 GPU 上做同置 LoRA RL，MXFP8 的 SGLang 推演配 BF16 的 Megatron trainer。
- **快速开始：** 权重在 Hugging Face 的 [MXFP4](https://huggingface.co/Amazon-FMR/Ergo)、[MXFP8](https://huggingface.co/Amazon-FMR/Ergo-mxfp8) 与 [BF16](https://huggingface.co/Amazon-FMR/Ergo-bf16)，另有 [DSpark 草稿模型](https://huggingface.co/Amazon-FMR/Ergo-dspark)；Docker 镜像 `lmsysorg/sglang:ergo`；配方见 [SGLang Cookbook](https://docs.sglang.io/cookbook/autoregressive/Amazon/Ergo)。

## Ergo 一览

Ergo 是 Amazon Frontier Model Research（FMR）推出的纯文本 MoE 模型，为智能体化编码与专业工作打造。它把稀疏专家与以滑动窗口为主的注意力栈搭配，使长上下文服务保持可负担。

| 组件 | Ergo |
| --- | --- |
| 总参数 / 激活参数 | 1.1T / 每 token 55B |
| 层数 / 隐藏维度 | 64（1 层前置 dense + 63 层 MoE）/ 8,192 |
| 注意力 | GQA，64 个 query 头，8 个 KV 头，头维度 128，逐头 QK-norm |
| 注意力模式 | 48 层局部滑动窗口（窗口 512，RoPE）+ 16 层 NoPE 全局层（每 4 层一层） |
| MoE | 256 个路由专家（top-8，非门控 ReLU²，中间维度 4,096）+ 1 个共享非门控 ReLU² 专家（中间维度 8,192） |
| 路由与残差 | Sigmoid top-k，DeepSeek 式负载均衡，路由缩放 2.83（约 2√2），逐专家输出 RMSNorm，学习到的 FP32 残差混合 |
| 上下文 / 最大输出 | 1,048,576 / 131,072 token（输出计入上下文） |

Amazon 在发布目标权重的同时给出三种精度，外加 DSpark 投机解码草稿检查点：

| 检查点 | 仓库 | 下载体积 |
| --- | --- | --- |
| MXFP4（目标） | [Amazon-FMR/Ergo](https://huggingface.co/Amazon-FMR/Ergo) | 626 GB |
| MXFP8（目标） | [Amazon-FMR/Ergo-mxfp8](https://huggingface.co/Amazon-FMR/Ergo-mxfp8) | 1.17 TB |
| BF16（目标） | [Amazon-FMR/Ergo-bf16](https://huggingface.co/Amazon-FMR/Ergo-bf16) | 2.22 TB |
| DSpark 草稿（BF16，5 层 dense，Markov rank 256，`block_size=8`） | [Amazon-FMR/Ergo-dspark](https://huggingface.co/Amazon-FMR/Ergo-dspark) | 6.48 GB |

### 混合注意力

只有全局层关注完整序列。滑动窗口层只看最近的窗口。使用 FP8 KV 缓存时，全局层每 token 存 32 KiB，因此一条 100 万 token 的序列在模型上需要约 32 GiB KV，只有全全局栈所需 128 GiB 的四分之一。滑动窗口层在任何长度下都只增加固定的约 48 MiB。

### 稀疏专家

每个 MoE 层用 sigmoid 分数与 DeepSeek 式负载均衡，把 token 路由到得分最高的路由专家，再加一个共享专家。路由输出经 RMSNorm 缩放与归一化，因此归一化、缩放与合并的顺序必须与参考实现完全一致。

## 在 SGLang 中服务 Ergo

SGLang 把其混合注意力与 MoE 服务运行时，与对 Ergo 架构、分词器和 CONTROL-token 协议的原生支持结合起来。

### 长上下文与混合 KV 缓存

Ergo 服务其完整上下文窗口与最大输出长度；参考的 16 GPU 配方使用 32K 分块 prefill，并把运行请求数上限设为 128。SGLang 为 Ergo 保留两个 KV 池：全局层用全长池，局部层用滑动窗口池，条目一旦滑出窗口就立即释放。通过统一 Radix Cache 的前缀缓存覆盖两个池，因此多轮智能体会话可复用共享的系统提示、工具定义与仓库上下文，而不必重算。在 8 张 GB300 GPU 上四次 DeepSWE 运行共 39,553 个请求中，前缀缓存命中率为 99.04% 到 99.08%。

发布即支持 HiCache：开启 L2 主机内存卸载（`--hicache-size 120` GiB 每 rank、每 4 GPU 节点 480 GiB）后，被驱逐的 KV 页溢写到页锁定 CPU 内存，并以位级一致的精度重新载入 GPU HBM（L2→L1 与 L3→L2→L1 两条路径在 BF16 与 FP8 KV 上均已验证）。在 8× GB300 的 64 会话智能体基准上（初始工作集 820 万 token），开启 HiCache L2 并扩展 L1 后，前缀缓存命中率从 **52.6% 升到 98.2%**，步延迟从 **269 秒降到 75.3 秒**。

### MoE 执行、并行与精度

默认下，token 分发与合并通过 DeepEP v2 的 direct 模式执行，分组专家 GEMM 跑在 DeepGEMM MoE runner 上。另有两个可选路径。使用 `--moe-a2a-backend megamoe` 时，一个融合的 Blackwell kernel 在 NVLink 对称内存上完成分发、非门控 ReLU² 的 MXFP4 或 MXFP8 分组 GEMM、逐专家输出 RMSNorm 与合并。在 TP2 / EP2、TP4 / EP4 或 TP8 / EP8 且无注意力 DP 的部署中，`--moe-a2a-backend none`（all-reduce EP，适合低并发、工作站与分离式解码）让每个 rank 运行自己的本地专家，在一个 kernel 内只归一化并求和自己的路由，并把共享专家与路由部分和折叠进一次 all-reduce。

参考布局是 16× GB300（`TP16 / EP16` 配注意力 `DP4`）：注意力以 4 个数据并行组、每组 4 张 GPU 运行，专家则分片到全部 16 张 GPU，支持 MXFP4、MXFP8 与全 BF16 权重。Ergo 的 26.2 万词表使 LM head 很大（约 21 亿参数），因此 SGLang 在每个注意力组内对它分片（`--enable-dp-lm-head`），避免跨组 all-gather。在 MXFP4 下，SGLang 还支持更小占地——如 8× 或单节点 4× GB300，以及通过主机承载专家权重的 2× NVIDIA DGX Station（见 [SGLang Cookbook](https://docs.sglang.io/cookbook/autoregressive/Amazon/Ergo)）。

Amazon 以三种精度发布 Ergo：MXFP4（默认检查点）、MXFP8 与 BF16。SGLang 从第一天起服务全部三种；MXFP4 已在 GB300 与 Vera Rubin 上验证。只有路由专家被量化，SGLang 也可在加载时把 BF16 检查点量化为 MXFP8。下文性能结果使用 MXFP4 权重与 FP8 KV 缓存。NVFP4 检查点（含混合 MXFP8 / NVFP4 变体）将作为快速后续推出。

### 用 DSpark 做投机解码

Ergo 支持 **DSpark** 投机解码，使用已发布的 [`Amazon-FMR/Ergo-dspark`](https://huggingface.co/Amazon-FMR/Ergo-dspark) 检查点——一个轻量 dense 草稿模型，与目标模型共享嵌入与 LM head（TP8 下未量化约 2.3 GiB/GPU），并以静态验证（`SGLANG_RAGGED_VERIFY_MODE=static`）作为 Day-0 默认。在闭环扫描以及 8× GB300 上同样的 DeepSWE 运行中（用更早的 `block_size=7` 草稿，2× DGX Station 上用 `block_size=3`），DSpark 平均**每步接受约 2.9 个 token**，在 BF16 KV 上带来 **2.04×** 的单请求吞吐提升，以及 8–128 并发请求下 **1.33×–1.98×** 的加速。在 8× GB300（`TP8 / EP8`，MXFP4 配 MegaMoE）上的合成贪心 `bs=1` 探测中，那个更早的草稿把延迟从**8.70 降到 5.19 ms/token**；而已发布的 `block_size=8` [`Amazon-FMR/Ergo-dspark`](https://huggingface.co/Amazon-FMR/Ergo-dspark) 检查点配 BF16 草稿 KV 缓存（SGLang 对 Ergo DSpark 的默认）把同一探测进一步降到 **3.78 ms/token**。这与 NVIDIA 在[图 1](#nvidia-agentx)中的 AgentX `c=1` 单流结果不同——后者在 GB300 NVL72 上用 NVIDIA 按并发调优的硬件与服务配置重放多轮 AgentX 编码智能体轨迹（`1 / p90` token 间延迟），未必是同样的 8× GB300 `TP8 / EP8` 设置或提示与接受分布。

[SGLang Cookbook](https://docs.sglang.io/cookbook/autoregressive/Amazon/Ergo) 的配方默认独立服务，并包含一键开启 Spec Decode 的选项，指向 [`Amazon-FMR/Ergo-dspark`](https://huggingface.co/Amazon-FMR/Ergo-dspark)（`--speculative-algorithm DSPARK --speculative-draft-model-path Amazon-FMR/Ergo-dspark`），SGLang 会自动从检查点配置中检测块大小。

### 为智能体而生

- **工具调用：** 自动选择 `ergo` 工具解析器。工具调用被解析进 `message.tool_calls`。设置 `SGLANG_TOOL_STRICT_LEVEL=1` 会把每次工具调用约束到声明的工具与期望的调用格式；请求把 `strict` 设为 true 时，工具的 JSON-schema 参数同样被强制。
- **结构化输出：** 通过 xgrammar 0.2.9 或更高版本的语法约束解码。
- **推理：** Ergo 始终进行推理（固定推理努力），并用专门分隔符标记其推理。自动选择的 `ergo` 推理解析器把推理返回在 `reasoning_content`、回答返回在 `content`。
- **采样：** 已发布的 `generation_config.json` 默认值与 Amazon 的评估设置一致：`temperature=1.0`、`top_p=0.99`，`max_new_tokens` 设为最大输出长度。

## 针对 NVIDIA Blackwell 优化

NVIDIA GPU 是开源权重 Ergo 的参考平台，NVIDIA 与 SGLang 团队为发布共同调优了 GB300、B300 与 B200 路径。

发布调优的大部分投入在 GB300，cookbook 配方即以此为目标。

### GB300

在 GB300 上，最大收益来自消除主机侧调度停顿、把 prefill 与 decode 保持在 CUDA 图内，以及融合 Blackwell MoE 路径：

- **默认启用 prefill CUDA 图：** DeepEP v2 的可断点图与 MegaMoE、all-reduce EP 的不可断点图，把缓存的 2K extend 跨度缩短约三分之一到一半，并把 140K needle 延迟降低 **38%**。
- **投机验证与主机开销：** 合并验证图操作消除每步 **819 次 kernel 启动**，把 DSpark 草稿的完整注意力折进 GQA query 组在批量 32、135K 上下文下提速 **3.4 倍**，缓存严格思考语法掩码把 GPU 空闲时间从 **20.2% 降到 2.4%**。
- **BF16 张量核 router GEMM：** 把 FP32 SIMT router 执行换成原生 BF16 张量核 GEMM，使 all-reduce EP 在 `bs=32`、135K 下的解码吞吐提升 **+12.3%**。
- **融合 MegaMoE kernel：** 在 NVLink 对称内存上融合分发、非门控 ReLU² 的 MXFP4/MXFP8 分组 GEMM、逐专家输出 RMSNorm 与合并，把 8× GB300 MXFP4 合成 `bs=32`、135K 带 DSpark 的解码从 **1,243 提到 2,116 tokens/s**。
- **FlashInfer `trtllm-gen` MXFP4 与 KV-split 调优：** FlashInfer 的 `trtllm-gen` MXFP4 runner 比 DeepGEMM 带来 **+16%** 的单请求交互性，每 GPU 解码注意力的 KV-split 默认值在 46 并发请求下带来 **+22%** 交互性。

各配置的参考数字与启动命令见 [SGLang Cookbook](https://docs.sglang.io/cookbook/autoregressive/Amazon/Ergo)。

### B300 与 B200

面向 all-reduce 专家并行的免 gather 路由 finalize，在 B300 上 448 token 时把每层 finalize 时间减半，服务低并发与分离式解码。在 B200 上，SGLang 每 GPU 最高服务 Ergo 29,539 tokens/s，单流达 292 tokens/s（[图 1](#nvidia-agentx)）。

## NVIDIA Vera Rubin 上的 Day-0

Ergo 在发布当天即可运行在 NVIDIA Vera Rubin 上；其吞吐与单流结果见[图 1](#nvidia-agentx)。

NVIDIA 工程师为 Rubin 调优了 MoE、注意力与解码路径。在 Rubin 上，MoE 层默认运行 FlashInfer 的 MXFP4 与 MXFP8 专家 kernel。对 MXFP4，单请求时比 DeepGEMM 的 runner 多 21% 交互性，16 并发请求时多 45%。更高并发的配方选择融合的 DeepGEMM MegaMoE kernel，一次启动完成分发、两个专家 GEMM、逐专家归一化与合并。解码注意力使用 Rubin 专用的默认值，把 KV 缓存切分到线程块。专家 kernel 也可跨 Rubin 的两个 locality 域切分。对较小的 MXFP4 解码步，可选的持久化 kernel 把专家工作分摊到各 SM，单请求增加 14% 交互性。更小的融合 kernel 覆盖带 RoPE 的 q/k 归一化与 FP8 KV 缓存写入、router logits 与采样。2K token 及以上的未缓存提示会跨 GPU 切分做 prefill，在 4K token 时把首 token 冷启动时间减少 16%、32K 时减少 12%。这些优化正在上游到 SGLang、FlashInfer 与 DeepGEMM。

- **验证环境：** 8 张 Vera Rubin GPU（TP8 / EP8），MXFP4 权重。
- **检查内容：** GSM8K，正确率 96.44%，与性能扫描分开单独运行。
- **配方：** [SGLang Cookbook](https://docs.sglang.io/cookbook/autoregressive/Amazon/Ergo)

这建立在我们此前把 SGLang 与 Miles 在 Vera Rubin 上跑通的工作之上，见 [SGLang and Miles on NVIDIA Vera Rubin](https://www.lmsys.org/blog/2026-10-09-vera-rubin)。计划在 Vera Rubin 上部署的团队从第一天起就能在其上运行 Ergo。

## 性能

### NVIDIA GPU 上的智能体化服务

在 SemiAnalysis AgentX 上，Vera Rubin NVL72 以 112 个并发请求达到 **76,115 tokens/s/GPU、73.9 tokens/s/用户**。单个请求获得 **655.3 tokens/s**，吞吐为 **3,928 tokens/s/GPU**。

Vera Rubin NVL72 以 56 个并发请求达到 **52,836 tokens/s/GPU、273 tokens/s/用户**；以 8 个并发请求达到 **8,243 tokens/s/GPU、398 tokens/s/用户**。

在相同每用户 token 速率下，Vera Rubin NVL72 的每 GPU 吞吐最高是 GB300 NVL72 的 **10 倍**。在两个系统覆盖的每用户 token 速率全区间内，吞吐比的几何均值为 **4.88×**。若改为固定每 GPU 吞吐，Vera Rubin 在共享吞吐区间上的每用户 token 速率几何均值高出 **2.21×**。

基准设置：SGLang（发布镜像 `lmsysorg/sglang:ergo`）配 MXFP4 权重、FP8 KV 缓存与 DSpark 投机解码，重放 SemiAnalysis AgentX 编码智能体轨迹。每个点为该并发下测得的最佳配置，p90 首 token 时间不超过 10 秒。吞吐统计每 GPU 处理的每个 token，含缓存的输入 token；交互性为 1 / p90 token 间延迟。复现步骤见 [SGLang Cookbook](https://docs.sglang.io/cookbook/autoregressive/Amazon/Ergo)。

*图 1. NVIDIA 测得的 AgentX 吞吐与交互性，覆盖 Vera Rubin NVL72（MXFP4）、GB300 NVL72（MXFP4）与 B200（图例中可切换），受 p90 首 token 时间 10 秒限制。*

### GB300 上的吞吐与交互性

图 1 中的**橙色虚线曲线**展示 GB300 NVL72 上 MXFP4 Ergo 的五种并发设置。在 SemiAnalysis AgentX 上，吞吐峰值在 64 个并发请求时为 **43,874 tokens/s/GPU**，每个请求获得 **80.6 tokens/s**。单请求看到的最快 token 流为 **378.0 tokens/s**，吞吐为 **2,969 tokens/s/GPU**。

测得的最短 p90 首 token 时间为 **0.374 秒（八个并发请求）**，此时每个用户获得 **221.5 tokens/s**。

## 用 Miles 做 Day-0 RL

[Miles](https://miles.radixark.com) 从第一天起就支持 Ergo 上的 RL 后训练。Megatron trainer 以 BF16 运行并实现 Ergo 的架构：滑动窗口与全局（NoPE）注意力、学习到的残差混合、逐专家输出 RMSNorm 与 ReLU² 专家。它在注意力（`wqkv`、`wo`）、共享专家（`shared_up_proj`、`shared_down_proj`）与每个路由专家（`up_proj`、`down_proj`）上训练 LoRA 适配器。同置的 SGLang 引擎生成推演，基础模型的路由专家在线量化为 MXFP8，路由专家的 LoRA 跑在 MXFP8 DeepGEMM MoE 路径上，每步结束后适配器同步到引擎。启用推演路由重放后，trainer 使用推演引擎选中的专家。Miles 解析 Ergo 的推理分隔符，因此奖励只对最终答案打分，而非推理轨迹。

### 同置 LoRA RL

我们在 **16× GB300**（四个 4 GPU 节点）上用 DAPO-Math-17k 验证 LoRA。训练与推演共享同一批 GPU：trainer 运行时引擎生成、引擎释放其 KV 缓存与 CUDA 图。

每步采样 8 个提示 × 8 个回答，响应上限 4,096 token，温度 1.0。适配器 rank 32（alpha 64），用 GRPO 训练（clip 0.2 / 0.28，无 KL 惩罚），学习率 1e-5。每步之后只把适配器同步到引擎。前 **80 个 GRPO 步**每步约 6 分钟，包含每 10 步一次的 AIME 评估。

- **奖励：** 10 步均值从 **0.45 升到 0.63**。
- **截断：** 触及响应上限的回答占比从 **54% 降到 33%**（10 步均值）。策略学会在预算内完成推理。
- **AIME 2024：** 每题单样本、相同响应上限下的 pass@1 从第 0 步的 **23.3%** 升到第 59、69 步的 **33.3%**，共 30 题。
- **训练-推演失配：** 训练-推演 KL 平稳保持在 **0.0016 到 0.0025** 之间（10 步均值起始 0.0022、结束 0.0021）。

![GRPO 第 0–79 步的推演原始奖励，10 步均值从 0.45 升到 0.63](/images/blog/amazon-ergo/ergo-routed-lora-r3-raw-reward.png)
![GRPO 第 0–79 步的训练-推演 KL，平稳在 0.0016 到 0.0025 之间](/images/blog/amazon-ergo/ergo-routed-lora-r3-train-rollout-kl.png)

*Ergo LoRA 在 DAPO-Math-17k、16× GB300、第 0–79 步上的推演奖励（左）与训练-推演 KL（右）。浅色线为原始值，深色线为指数移动平均（平滑系数 0.9）。*

配方、检查点转换与启动命令见 [Miles 文档](https://miles.radixark.com/docs/models/amazon/ergo)。

## 快速开始

Ergo 权重在 Hugging Face 的 [MXFP4](https://huggingface.co/Amazon-FMR/Ergo)、[MXFP8](https://huggingface.co/Amazon-FMR/Ergo-mxfp8) 与 [BF16](https://huggingface.co/Amazon-FMR/Ergo-bf16)，另有 [DSpark 草稿模型](https://huggingface.co/Amazon-FMR/Ergo-dspark)。带 Ergo 支持的 SGLang 镜像发布为 `lmsysorg/sglang:ergo`。

在单个 4× GB300 节点上独立服务 MXFP4 检查点（`ergo` 推理与工具调用解析器以及 `xgrammar` 后端自动启用）：

```
SGLANG_DEEPEP_V2_NUM_MAX_DISPATCH_TOKENS_PER_RANK=4096 \
sglang serve \
  --model-path Amazon-FMR/Ergo \
  --tp-size 4 \
  --ep-size 4 \
  --enable-shared-experts-attn-tp \
  --enable-fp32-lm-head \
  --mem-fraction-static 0.85 \
  --swa-full-tokens-ratio 0.03 \
  --max-running-requests 128 \
  --host 0.0.0.0 \
  --port 30000
```

多节点 GB300（`TP8` / `TP16`）、Docker（`lmsysorg/sglang:ergo`）、DSpark（`Amazon-FMR/Ergo-dspark`）、B300 / GB200 / B200 与 2× NVIDIA DGX Station 的配方见 [SGLang Cookbook](https://docs.sglang.io/cookbook/autoregressive/Amazon/Ergo)。

## 下一步

- **NVFP4：** NVFP4 与混合 MXFP8 / NVFP4 检查点。
- **Vera Rubin：** 把 NVIDIA 的 Vera Rubin 优化上游到 SGLang、FlashInfer 与 DeepGEMM。
- **低延迟：** 为 Blackwell 与 Vera Rubin 上的低并发解码做更多 megakernel 工作。
- **分离式服务：** 与 NVIDIA Dynamo 配合的 prefill-decode 分离。
- **B300：** 用新草稿模型的 AgentX 结果。
- **RL：** Miles 中的全参数与混合精度 RL 配方。

今天就在 SGLang 上试用 Ergo，并在 Slack 上分享反馈。

## 致谢

我们感谢 Amazon FMR 团队提供模型与 Day-0 协作，也感谢 NVIDIA 在 kernel、平台与 Vera Rubin 上的支持。
