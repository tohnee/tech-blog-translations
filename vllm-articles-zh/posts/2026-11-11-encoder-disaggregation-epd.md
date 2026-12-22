---
title: "vLLM 中的编码器分离：用 EPD 扩展多模态服务"
title_en: "Encoder Disaggregation in vLLM: Scaling Multimodal Serving with EPD"
date: 2026-11-11
source: https://vllm.ai/blog/2026-11-11-encoder-disaggregation-epd
crawled: 2026-12-22
translated: 2026-12-22
---

# vLLM 中的编码器分离：用 EPD 扩展多模态服务

> 原文：[Encoder Disaggregation in vLLM: Scaling Multimodal Serving with EPD](https://vllm.ai/blog/2026-11-11-encoder-disaggregation-epd) · vLLM 博客

作者：Inferact、InferMatrix、IBM 与 Mooncake

[#multimodal](https://vllm.ai/blog/tags/multimodal)[#disaggregation](https://vllm.ai/blog/tags/disaggregation)[#performance](https://vllm.ai/blog/tags/performance)

多模态推理在语言模型执行之前增加了一个编码阶段。图像、视频帧与音频必须先被处理成嵌入，语言模型才能使用它们。这一阶段的负载随媒体大小、模态与请求构成而变化，而且可以独立于预填充与解码的负载变化。

编码器/预填充/解码（Encoder/Prefill/Decode，EPD）分离把这些阶段拆成独立部署的 vLLM 实例。vLLM 社区的近期工作把 EPD 扩展到了模型执行、远程嵌入传输、共享缓存、多模态输入处理与请求路由。

DeepSeek 的[推理部署问答](https://github.com/deepseek-ai/DeepInfer/blob/main/doc/inference_deployment_qa.md)描述了一种带独立部署视觉编码器的 E/P/D 架构。vLLM 自[2025 年 12 月的架构文章](https://vllm.ai/blog/2025-12-15-vllm-epd)起就支持编码器分离，并持续改进这项支持。vLLM main 现在还支持 DeepSeek V4.1 Flash 的仅元数据 EPD。

本文解释这些进展背后的工程工作，聚焦五项变化：

- **仅元数据（metadata-only）请求**，让下游实例消费远程嵌入而无需重复媒体预处理。
- **专门的编码器执行**，包括独立的 Model Runner V2 路径、仅编码器的 CUDA Graph 支持以及更少的检查点加载 I/O。
- **远程嵌入传输**，通过 NIXL 与 Mooncake 集成。
- **跨编码器输出复用**，通过 Mooncake Store。
- **更低的编排开销**，在 Python EPD 代理中，以及用 vLLM Router、SMG 和 llm-d 做 EPD 编排。

[EPD tracker](https://github.com/vllm-project/vllm/issues/52409) 汇总了进行中的工作。下文描述的核心 vLLM 能力（包括 MiMo 与 XPU 支持）已包含在 vLLM v0.32.0 中。DeepSeek V4.1 Flash 的仅元数据支持可通过 main 分支的 [#62802](https://github.com/vllm-project/vllm/pull/62802) 使用。下文的 vLLM Router 与 SMG 集成使用它们各自的 main 分支。

## 为什么要分离编码器？

一个多模态请求通常经过三个阶段：

1. **编码器（E）：**预处理媒体并产出多模态嵌入。
2. **预填充（P）：**处理提示词与多模态嵌入，构建生成所需的状态。
3. **解码（D）：**用该状态生成输出 token。

EPD 支持两种部署模式：**E+PD**，一个独立的编码器加一个预填充/解码合一的实例；以及 **E/P/D**，三个阶段全部独立部署。

![编码器、预填充与解码的部署模式](https://vllm.ai/blog-assets/figures/2026-10-18-encoder-disaggregation-epd/01-epd-architecture.png)

编码器、预填充与解码的部署模式

*图 1. E+PD 把编码从语言模型执行中分离出来。E/P/D 进一步把预填充与解码分开。EC 连接器投递编码器嵌入；KV 连接器在预填充与解码之间传递状态。*

图像密集的负载可能需要更多编码器容量而不需要相应的解码容量增长。回答更长的负载可能恰好相反。把阶段分开，运维者就能独立调整各阶段的实例数量与执行设置，并把编码器计算从服务语言模型的 GPU 上移走。

## 仅元数据请求：避免重复预处理

传输嵌入只解决了交接的一半。消费方还需要足够的信息来重建多模态输入布局：占位符长度、图像网格、特征长度，以及把这些位置与传输来的嵌入关联起来的标识符。

一个直接的 EPD 实现把原始媒体发给编码器，把得到的嵌入经 EC 连接器传出去，再把原始请求转发给 P/PD。这样能正确工作，但消费方仍可能要重新获取、解码、缩放、归一化或分块（patchify）媒体来恢复输入布局，而编码器早就做过这些工作了。

**仅元数据请求用一个引用替换下游的媒体项，引用中携带编码器一侧已经产出的结构信息。**消费方从这份元数据重建占位符，并通过 EC 连接器接收真正的嵌入。

改变的只有多模态项：文本提示词与生成设置保留，嵌入仍走 EC 数据通路。

![router 转发原始媒体或仅元数据请求，EC 连接器则单独投递嵌入](https://vllm.ai/blog-assets/figures/2026-10-18-encoder-disaggregation-epd/02-control-and-data.png)

router 转发原始媒体或仅元数据请求，EC 连接器则单独投递嵌入

*图 2. router/代理把媒体派发给 E，把请求转发给 P/PD。在仅元数据路径中，E 把布局元数据返回给 router，由它替换下游的媒体项。两条路径中嵌入都经 EC 连接器单独传输。箭头表示逻辑数据流，不是执行时间线。*

例如，Qwen 家族的图像输入需要 `image_grid_thw` 之类的网格信息来构造相应的多模态布局。编码器可以把它已经算好的网格发布出去，让 P 直接使用。

| 对比项 | 原始媒体转发给 P | 仅元数据 |
| --- | --- | --- |
| 下游媒体项 | 图像 URL、base64 数据或其他原始媒体输入 | 输入标识与模型所需的结构元数据 |
| 输入布局重建 | 媒体处理，或复用缓存的预处理结果 | 从编码器发布的元数据构造占位符 |
| 嵌入来源 | EC 连接器；可用的远程嵌入可避免再一次编码器前向 | EC 连接器 |
| 主要开销或要求 | 可能重复的获取、解码与预处理 | 与传输的嵌入和输入布局一致的元数据契约 |

没有仅元数据转发时，编码器并不一定会跑两次，因为远程嵌入已经覆盖了它。重复的是媒体处理，而且转发一个 URL 还可能让消费方再次获取媒体。

### 跨图像、视频与音频的元数据

Python EPD 路径为受支持模型的图像、视频与音频提供仅元数据转发。三者使用同一套交接：消费方在通过 EC 连接器接收嵌入的同时，从编码器发布的元数据重建输入布局。所需字段取决于模型与模态：

- **图像：**`image_grid_thw` 之类的图像网格让消费方无需再次处理像素即可构造视觉占位符区间。
- **视频：**前端接受 `video_embeds` 引用及其重建视频布局所需的元数据。对 Qwen3-VL，这包括 `video_grid_thw` 和编码器发布的时间戳，它们会影响提示词的 token 布局。
- **音频：**音频 token 数与所需特征长度让消费方无需重复音频预处理即可重建占位符。

元数据序列化是另一项优化。模型声明的元数据字段现在可以表示为数字 JSON 数组，小型结构字段不再需要 PyTorch 张量序列化与 base64 转换。这也给了 router 和其他前端一个语言无关的表示。

下文的音频评测展示了这种交接的收益。音频改动覆盖相关的 Qwen2-Audio、AudioFlamingo3、Ultravox、Qwen2.5-Omni 与 Qwen3-Omni 路径上纯音频的 Chat Completions 请求；实时与音视频混合输入不在其范围内。

![音频仅元数据吞吐与延迟结果](https://vllm.ai/blog-assets/figures/2026-10-18-encoder-disaggregation-epd/03-audio-results.png)

音频仅元数据吞吐与延迟结果

*图 3. MMAU test-mini 上的音频仅元数据评测：两轮共 1,000 个样本，Qwen3-Omni-30B-A3B-Instruct，BF16，TP=1，Model Runner V2，Mooncake TCP，1E+1PD，并发 64，并启用 CUDA Graphs。*

在这项[音频评测](https://github.com/vllm-project/vllm/pull/57887)中，仅元数据转发把吞吐从 **62.21 提升到 73.13 requests/s**，平均延迟从 **980 降到 853 ms**。准确率从 75.90% 变为 75.65%；这一差异尚待调查。该对比度量的是 EPD 内部的两条音频输入路径，而不是 EPD 与共置服务的对比。

## 为编码器实例专门打造的执行路径

一个仅编码器的实例不运行语言模型、不维护语言模型 KV 缓存、不产出采样 token。它的执行生命周期应当反映这些差异。

Model Runner V2 把仅编码器执行隔离在一个专门的 `MMEncoderModelRunner` 中。它不依赖 token 采样来管理 GPU 完成，避免编码器工作仍在执行时过早复用缓冲区。

相关改动让编码器执行更加一致：

- **配置归一化：**仅作为生产者的 EC 实例自动进入仅编码器模式。
- **正确的异步执行：**仅编码器步骤跳过 token 采样，包括没有 EC 连接器的独立 `--mm-encoder-only` 实例。
- **更少的启动 I/O：**在能安全分类权重布局时，仅编码器加载跳过纯语言模型的检查点分片。在一个裁剪过的 Kimi-K3 检查点上，编码器只读取 96 个分片中的 2 个，权重加载从 683 s 降到 0.31 s。
- **编码器 CUDA Graph 捕获：**仅编码器的 V2 runner 支持选用 ViT 图捕获，复用现有的预算选择、重放与 eager 回退机制。

### GPU 视频处理

GPU 预处理与 NVDEC 硬件解码加速了 E 上的媒体处理。在一项 [30 帧 MMVU 评测](https://github.com/vllm-project/vllm/pull/53675)中，三次运行的端到端吞吐提升了约 94–115%，每次运行分别在独立的 4-GPU GB200 节点上。每次运行使用 Qwen3.5-35B-A3B、共享存储 EC 连接器的 1E+3PD 拓扑、eager 执行与并发 64。收益同时来自 GPU 预处理与硬件视频解码；随着编码器变快，PD 层成为了瓶颈。

## 远程嵌入传输与故障隔离

`ECExampleConnector` 提供了一条用于验证 EPD 的共享文件系统路径。跨节点部署需要网络传输、目的缓冲区管理，以及对在途输出归属的清晰界定。

两条远程传输路径已经落地：

| 后端 | 能力 | 文档 |
| --- | --- | --- |
| NIXL + CPU EC | 用注册的 CPU mmap 区域之间的 NIXL 传输，在实例间共享 CPU 卸载的编码器输出 | [CPU EC 指南](https://docs.vllm.ai/en/latest/features/ec_cpu_connector/) |
| Mooncake EC | 通过 Mooncake TransferEngine 投递编码器输出，支持 TCP 与 RDMA 配置路径 | [Mooncake EC 指南](https://docs.vllm.ai/en/latest/features/mooncake_ec_connector_usage/) |

### 传输形状必须与编码器输出匹配

传输缓冲区可能需要在一个条目被编码之前分配。它的大小无法从单一的语言模型 hidden-size 字段可靠推断：不同模态与模型架构可能产生不同的编码器输出宽度。

例如，被测的 Qwen3-Omni 检查点产出宽度 8192 的视觉输出（含 DeepStack 信息）与宽度 2048 的音频输出。EC 生产者现在会在初始化期间逐模态测量输出宽度，并把实际形状带过传输协议。NIXL EC 协议版本也做了相应更新，要求生产者与消费者一起升级。

### 传输失败应只让受影响的请求失败

仅元数据请求让失败处理变得尤其重要。持有原始媒体的消费方或许能回退到本地编码。只持有元数据的消费方则缺少那份输入。

消费方现在显式处理这一区别：当远程编码无法到达且本地恢复不可用时，它把受影响的请求报告为不可用，而不是走一条可能终止 EngineCore 的不安全回退路径。资源生命周期修复（包括 NIXL 建立失败后释放共享内存）进一步改善了失败处理。

## 跨编码器实例复用输出

实例局部缓存留下一个复用缺口。一张被 E0 编码过的图片，经过负载均衡、扩缩容或恢复之后，可能被路由到 E1。如果 E1 没有缓存输出，它就可能重复另一个实例已经完成的编码器前向。

Mooncake Store 实现了跨编码器输出复用。本地未命中时，编码器查询共享 Store。命中则直接给出嵌入，无需再一次前向；未命中则照常编码并异步发布输出。向所选 P 实例的投递继续通过 Mooncake P2P 进行。

![用 Mooncake Store 做跨编码器嵌入复用](https://vllm.ai/blog-assets/figures/2026-10-18-encoder-disaggregation-epd/04-cross-encoder-cache.png)

用 Mooncake Store 做跨编码器嵌入复用

*图 4. Mooncake Store 提供跨编码器的共享输出复用。ECMooncakeConnector 保留了通往所选消费方的 P2P 投递路径。*

共享复用会校验输入标识、模型标识与输出张量契约。初始支持包括图像、Model Runner V2、编码器 TP=1、不支持动态 LoRA。发布是异步的，因此并发的冷请求仍可能重复计算。配置与支持的组合见[跨编码器复用指南](https://docs.vllm.ai/en/latest/features/cross_encoder_cache/)。

一项[受控重指派实验](https://github.com/vllm-project/vllm/pull/56242)使用六块 H20 GPU、InternVL3\_5-38B-HF、2E+4PD 拓扑与同节点 Mooncake TCP。缓存填充后，图片在编码器之间重新指派以制造本地未命中。在测量的 128 个请求共 512 张图片上，共享复用把重复的图片编码从 **512 降到零**。TTFT p50 从 **1.209 秒降到 0.819 秒**，p90 从 **1.656 秒降到 0.891 秒**，TPOT 基本不变。

这是每张图片都被重指派的负载下单次运行，因此展示的是共享复用的最好情况。生产环境的节省取决于输出被复用的频率，要对照 Store 的内存与 I/O 成本。

## EPD 编排与路由

**各计算阶段的独立扩缩，需要一条跟得上的编排路径。**分发媒体、收集编码器元数据与转发请求，会随着编码变快或缓存命中消除编码而成为瓶颈。

仅元数据请求减少了下游媒体流量，JSON 元数据避免了结构字段的张量序列化。[Python EPD 代理](https://github.com/vllm-project/vllm/pull/56657)通过更快的 JSON 编解码与最终响应字节的直接转发（包括流式响应，无需解码再编码）进一步降低了 CPU 开销。

### [vLLM Router](https://github.com/vllm-project/router) 中的 EPD 编排

vLLM Router 支持 HTTP 的 [E+PD 与 E/P/D 部署](https://github.com/vllm-project/router/pull/266)、仅元数据转发、跨编码器的多图分发，以及[数据并行的 P/PD 消费方](https://github.com/vllm-project/router/pull/507)。编码器与消费方数量可以独立配置。受支持的 EC 后端包括 Mooncake、NIXL 与共享文件系统示例连接器。静态 worker 的原生 CLI 配置见 [router EPD 指南](https://github.com/vllm-project/router/blob/main/docs/epd.md)。

### [SMG](https://github.com/smg-project/smg) 中的 EPD 编排

[SMG 支持 vLLM 的 E/P/D 部署](https://github.com/smg-project/smg/pull/5230)，基于 gRPC，包括仅元数据转发、编码器侧媒体预处理，以及 Mooncake 与 NIXL EC 后端。它支持 [Python 与 Rust 两种 servicer](https://github.com/smg-project/smg/pull/5387)，并可以[把单个纯图像请求中的多张图片分发给多个 E worker](https://github.com/smg-project/smg/pull/5447)，把分配到同一编码器的图片组成批。

### [llm-d](https://llm-d.ai) 中的 EPD 编排

llm-d 在 Kubernetes 上运行 vLLM EPD，其[多模态服务指南](https://github.com/llm-d/llm-d/tree/main/guides/multimodal-serving)中有 E+PD 与 E/P/D 两种布局。每个角色作为独立的 pod 层运行，因此编码器可以独立于预填充与解码扩缩，并使用不同的硬件。llm-d Router（一种端点选择器，Endpoint Picker，EPP）挑选编码器 pod，而路由 sidecar 或 [Coordinator](https://github.com/llm-d/llm-d/tree/main/guides/coord-disaggregation) 把编码请求分发给它们以并行处理多张图片。嵌入经基于 NIXL 的 EC 连接器到达消费方，纯文本请求则跳过编码。

llm-d 团队与 vLLM 社区合作，为 EPD 提供了一条经过验证的 Kubernetes 原生部署路径。关于架构与何时分离编码，详见 [llm-d 的多模态服务博文](https://llm-d.ai/blog/serving-multimodal-at-scale-in-llm-d#when-the-encode-stage-needs-its-own-hardware)。

## DeepSeek V4.1 Flash：EPD 实战

我们在 GB200 上用 DeepSeek V4.1 Flash 与 512 道 MP-DocVQA 验证题对比了 PD 服务与 EPD，每道题包含四到六页原始文档页。请求平均 4,905 个输入 token 和 5.2 个输出 token。每个并发水平各跑三次，开启缓存与 CUDA Graphs。

PD 基线用 4 块 GPU 做 P、4 块做 D。EPD 在保持相同 P/D 配置（TP=1、DP=4、专家并行、驻留 GPU 的 Engram 表按 DP rank 分片，DEP4）的基础上增加了 4 个单 GPU 编码器实例。EPD 用 Mooncake GPU RDMA 传输嵌入；两个部署都用 NIXL 传 KV。两者都运行 main 分支 `5314c58281` 加 [DeepSeek 仅元数据扩展](https://github.com/vllm-project/vllm/pull/62802)。

![DeepSeek V4.1 Flash 每 GPU 吞吐对比 P90 首 token 时间，PD 与 EPD 比较](https://vllm.ai/blog-assets/figures/2026-10-18-encoder-disaggregation-epd/05-deepseek-v41-epd.png)

DeepSeek V4.1 Flash 每 GPU 吞吐对比 P90 首 token 时间，PD 与 EPD 比较

*图 5. 吞吐越高、P90 TTFT 越低越好。C 表示客户端并发。吞吐按输入加输出 token 计，除以经过时间与全部部署 GPU：PD 为 8 块，EPD 为 12 块（包括全部 4 块编码器 GPU）。数据点合并三轮；P90 合并每个并发水平的全部 1,536 个请求。[绘图数据](https://vllm.ai/assets/figures/2026-10-18-encoder-disaggregation-epd/05-deepseek-v41-epd.csv)。*

在并发 **64–128** 时，把编码器的 4 块 GPU 全部计入（共 **12 块 EPD GPU**），EPD 的每 GPU 输入加输出吞吐仍比 8-GPU PD 基线高 **6.6–9.5%**，P90 TTFT 低 **44–47%**。不过在并发 16 时，EPD 的每 GPU 吞吐更低；并发 32 时大致持平。收益取决于负载与资源分配，而不只取决于分离本身。

## 入门

从 E+PD 开始，先验证编码器到消费方的交接，再加入独立的解码层。[分离式编码器指南](https://docs.vllm.ai/en/latest/features/disagg_encoder/)汇总了示例部署与集成测试。

在兼容的 vLLM 检出、已安装的 Mooncake 与两块可用 GPU 下，下面的集成脚本会跑一个基线，并把输出与分离式部署对比：

```
GPU_E=0 GPU_PD=1 MOONCAKE_EC_PROTOCOL=tcp \
  bash tests/v1/ec_connector/integration/run_epd_mooncake_ec_full_pipeline.sh
```

传输依赖与消费方控制地址配置见 [Mooncake EC 指南](https://docs.vllm.ai/en/latest/features/mooncake_ec_connector_usage/)，CPU 卸载与基于 NIXL 的共享见 [CPU EC 指南](https://docs.vllm.ai/en/latest/features/ec_cpu_connector/)。E/PD 的资源划分应依据目标媒体构成、缓存行为与延迟要求来选择。

## 下一步

近期工作已把 EPD 扩展到核心执行与传输路径之外。MiMo-V2-Omni 现在声明了图像 EPD 所需的嵌入字段，XPU 支持则包括 EC 集成与一个仅编码器的生产者 runner。

后续工作包括可观测性、更多传输与缓存后端、前端集成，以及更清晰的上游错误传播。运维者需要区分花在计算嵌入、加载缓存输出与远程传输上的时间。

另一个机会是让编码器工作与预填充侧复用协同。在 E 优先的流水线中，编码可能在 P 发现自己的 KV 缓存已覆盖某次多模态出现、或本地已有可复用嵌入之前就开始。一项进行中的[设计讨论](https://github.com/vllm-project/vllm/issues/55639)探索 P 的需求如何抑制不必要的上游工作。设计必须在节省的计算与投递和额外的查找、协调与冷请求延迟之间取得平衡。

对 EPD 有疑问或想参与？加入 [vLLM Slack 的 EPD / EC-connector 频道](https://vllm-dev.slack.com/archives/C0CAPN6GGBV)，讨论用例、分享反馈并展开协作。

## 致谢

我们感谢以下贡献者的工作与反馈：

- **[Inferact](https://inferact.ai)：**[Tianyu Guo](https://github.com/gty111)、[Zifeng Mo](https://github.com/Isotr0py)、[Siyu Liu](https://github.com/liusy58)、[Roger Wang](https://github.com/ywang96)
- **[InferMatrix 团队](https://infermatrix.si)：**Ziheng Zhou、Chenzhou Jiang、Ruixin Li、Hang Wu、Chenguang Zheng、Tai Ho Chiu Hero、Hongsheng Liu
- **[IBM](https://www.ibm.com)：**[Omer Paz](https://github.com/omerpaz95)、Or Ozeri、Danny Harnik
- **[Mooncake](https://github.com/kvcache-ai/Mooncake)：**[Teng Ma](https://github.com/stmatengss)

## 相关资源

- [面向可扩展多模态模型服务的编码器分离](https://vllm.ai/blog/2025-12-15-vllm-epd)：最初的架构与动机。
- [分离式编码器文档](https://docs.vllm.ai/en/latest/features/disagg_encoder/)：部署示例与配置。
- [EPD tracker](https://github.com/vllm-project/vllm/issues/52409)：进行中的实现工作。

实现参考

- 多模态输入：[图像元数据](https://github.com/vllm-project/vllm/pull/50390)、[视频引用与时间戳](https://github.com/vllm-project/vllm/pull/54242)、[音频元数据](https://github.com/vllm-project/vllm/pull/57887)与 [JSON 元数据](https://github.com/vllm-project/vllm/pull/56090)。
- 编码器执行：[专门 runner](https://github.com/vllm-project/vllm/pull/53176)、[配置归一化](https://github.com/vllm-project/vllm/pull/53656)、[异步执行](https://github.com/vllm-project/vllm/pull/58490)、[检查点加载](https://github.com/vllm-project/vllm/pull/58086)与 [CUDA Graph 捕获及后端校验](https://github.com/vllm-project/vllm/pull/56922)。
- 远程投递：[NIXL + CPU EC](https://github.com/vllm-project/vllm/pull/47941)、[Mooncake EC](https://github.com/vllm-project/vllm/pull/41567)、[实测传输形状](https://github.com/vllm-project/vllm/pull/57904)、[请求故障隔离](https://github.com/vllm-project/vllm/pull/55290)与[共享内存清理](https://github.com/vllm-project/vllm/pull/59875)。
- 缓存与媒体处理：[跨编码器复用](https://github.com/vllm-project/vllm/pull/56242)与 [GPU 视频处理](https://github.com/vllm-project/vllm/pull/53675)。
- 编排：[Python 代理开销削减](https://github.com/vllm-project/vllm/pull/56657)、[动态注册](https://github.com/vllm-project/vllm/pull/54176)、[vLLM Router 集成](https://github.com/vllm-project/router/pull/266)、[Router 数据并行消费方](https://github.com/vllm-project/router/pull/507)、[SMG gRPC EPD](https://github.com/smg-project/smg/pull/5230)、[SMG Rust servicer 支持](https://github.com/smg-project/smg/pull/5387)与 [SMG 多编码器图片扇出](https://github.com/smg-project/smg/pull/5447)。
- 模型与设备支持：[MiMo-V2-Omni](https://github.com/vllm-project/vllm/pull/58938)、[XPU EC 集成](https://github.com/vllm-project/vllm/pull/49532)与 [XPU 仅编码器执行](https://github.com/vllm-project/vllm/pull/59320)。
