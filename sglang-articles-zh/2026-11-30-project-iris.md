---
title: "SGLang 中的安全监控：Reflection 的 AI 安全工具带来激活监控器与逐 token 内容分类"
title_en: "Safety monitoring in SGLang: Reflection's AI safety tools add activation monitors and per-token content classification"
author: "SGLang Team and Reflection"
date: "November 30, 2026"
source: https://lmsys.org/blog/2026-11-30-project-iris/
translated: 2026-12-21
previewImg: /images/blog/sglang-project-iris/preview.png
type: blog
---

# SGLang 中的安全监控：Reflection 的 AI 安全工具带来激活监控器与逐 token 内容分类

> 原文：[Safety monitoring in SGLang: Reflection's AI safety tools add activation monitors and per-token content classification](https://lmsys.org/blog/2026-11-30-project-iris/) · LMSYS Blog · SGLang Team and Reflection

SGLang 团队与 Reflection 2026 年 11 月 30 日

本页目录

- [亮点](#亮点)
- [同一推理服务栈中的两层安全防护](#同一推理服务栈中的两层安全防护)
- [激活监控器](#激活监控器)
- [无状态与有状态探针](#无状态与有状态探针)
- [引擎集成](#引擎集成)
- [支持的配置与可扩展性](#支持的配置与可扩展性)
- [Iris Content Guard](#iris-content-guard)
- [为多标签 token 分类器扩展 /v1/classify](#为多标签-token-分类器扩展-v1classify)
- [用预填充 CUDA 图服务 BeamForTokenClassification](#用预填充-cuda-图服务-beamfortokenclassification)
- [为 OpenAI 聊天对话评分](#为-openai-聊天对话评分)
- [性能](#性能)
- [检测质量](#检测质量)
- [无状态推理服务开销](#无状态推理服务开销)
- [有状态推理服务开销](#有状态推理服务开销)
- [分数覆盖率](#分数覆盖率)
- [未来工作](#未来工作)
- [致谢](#致谢)
- [附录：启动命令与用法](#附录启动命令与用法)
- [1. 搭配探针评分器的有状态激活监控器](#1-搭配探针评分器的有状态激活监控器)
- [2. 原生无状态激活监控器](#2-原生无状态激活监控器)
- [3. 搭配 /v1/classify 的 Iris Content Guard](#3-搭配-v1classify-的-iris-content-guard)

SGLang 正在为推理引擎加入可选开启（opt-in）的安全监控，首先从与 Reflection 的合作开始。Reflection 已将 Iris Safety Evaluations（ISE）作为一个开源基准测试发布，并发布了两个安全防护工具：Iris Cyber Probe（ICP）和 Iris Content Guard（ICG）。这些工具帮助 AI 社区在推理期间和推理之后检测并处置危害。[了解更多](https://reflection.com/blog/iris-safety-release)。

Iris Cyber Probe（ICP）为部署者提供了一种在模型推理期间实时发现并制止滥用的手段。与必须读取完整输入和输出的文本监控器不同，ICP 在 token 生成时直接读取模型的内部激活。部署者可以用该系统引导模型走向安全的回复，或者完全停止生成。[了解更多](https://reflection.com/blog/iris-cyber-probe)。

Iris Content Guard（ICG）是一个开放权重的安全分类器（总参数量 28.7B，激活参数量 3.2B），用于在对话上下文中监控用户请求和助手回复。ICG 可以在单块 80 GB H100 GPU 上运行，实现轻量的独立部署。[了解更多](https://reflection.com/blog/iris-content-guard)。

SGLang 在推理服务 GPU 上运行无状态的线性和 MLP 激活监控器（activation monitor）。对于精度更高的有状态序列探针（probe），它把逐 token 的特征流式传输到一个单独的评分进程，从而使探针历史不进入 KV 缓存。对于独立的内容分类，我们将 `/v1/classify` 扩展到多标签的逐 token 模型，并新增了 `BeamForTokenClassification`，用预填充（prefill）CUDA 图来服务 `reflection/Iris-Content-Guard`。这两项功能默认都不运行：除非在启动时配置，否则激活监控保持关闭；Iris Content Guard 则作为单独的分类服务器部署。在 B300 上启用有状态监控时（Beam 1.0 NVFP4 TP4，搭配 DFLASH 2，并发 128），使用专门的第五块 GPU 可将吞吐量损失控制在 0.71%，而共享一块推理服务 GPU 时损失低于 5%。这两个接口都可与任何兼容的 checkpoint 配合使用。模型开发者提供权重，运维人员自行设定阈值和执行策略。

SGLang 的目标是让前沿水平的推理对所有人开放且触手可及。这要求把防御滥用的能力传播得与运行开源模型的能力一样广泛。尽管恶意行为者可以在私有服务器上禁用安全防护，但每一位开启防护的运维人员都在保护自己的用户，而共享的开放工具让整个社区得以共同提高抵御滥用的门槛。Beam 是我们与 Reflection 的首次集成。我们邀请其他模型开发者基于同一接口继续构建，并从第一天起就随开放权重一同发布监控器，让运行时安全防护成为开源模型推理服务的标准组成部分。

本文介绍这两项集成背后的设计、推理服务开销与取舍，内容遵循 [RFC #46678](https://github.com/sgl-project/sglang/issues/46678)。

## 亮点

- **在 B300 上推理服务开销低（默认关闭）。** 未配置任何监控器时，SGLang 会跳过所有监控路径。在 Beam 1.0 NVFP4（TP4，DFLASH 2）上于并发 128 下启用一个 Iris minGRU 探针时，使用专门的第五块 GPU 使吞吐量下降 0.71%，P99 等待为 0.349 s；共享 GPU 3 使吞吐量下降 4.81%，P99 等待为 0.436 s。
- **在推理服务 GPU 上运行的无状态监控器。** 线性和 MLP 探针在 eager 模式和 CUDA 图下运行，在 `/generate` 和 `Engine.generate` 上返回与 token 对齐的分数。
- **放在 KV 缓存之外的有状态探针。** SGLang 把逐 token 特征流式传输到单独的评分进程，并用一个 16 字节的计算 ID 标记被缓存的 token，该 ID 随 KV 缓存经历前缀复用、HiCache、统一内存和 PD 分离（预填充-解码分离）。
- **六小时内零漏失分数。** 在 8 GiB 历史预算内保护 KV 页边界和被复用的前缀，在并发 64 下为 67,846 个请求的全部 59.95M 输出 token 给出了分数，而在朴素 LRU 下漏失率为 18.38%。
- **多标签逐 token 的 `/v1/classify`。** SGLang 新增了逐元素 sigmoid 输出和逐 token 分类，在 breakable 和完整预填充 CUDA 图下服务 `reflection/Iris-Content-Guard`，为每个 token 给出 28 个危害概率。

## 同一推理服务栈中的两层安全防护

在每一轮对话上都运行第二个大语言模型会带来沉重的计算和延迟开销。[Anthropic 的 Constitutional Classifiers++](https://arxiv.org/html/2601.04603v1#S6) 和 [Google DeepMind 的 Gemini 探针级联](https://arxiv.org/html/2601.11516v4) 公开发表的结果表明，小型激活探针能以其中一小部分的成本筛查大部分流量。只有不确定的轮次才会升级交给更重的分类器。Project Iris 在 SGLang 内部把这两种方法结合起来：

| 集成 | 模式 | 输入 | 状态 | 交付方式 | 角色 |
| --- | --- | --- | --- | --- | --- |
| 激活监控器（无状态） | 原生（`--activation-monitors`） | 生成过程中抽取的残差 | 无（线性或 MLP） | `/generate` 中的 `meta_info.activation_monitors` | 面向自定义线性或 MLP 探针的低开销内联筛查 |
| 激活监控器（有状态，例如 `Iris-Cyber-Probe`） | 独立的评分进程 | 紧凑的投影特征与 16 字节计算 ID | 评分器主机内存中的循环历史（minGRU、local-attention minGRU） | `GET /v1/monitor_scores/{rid}` 与 SSE 流 | 生成期间的实时在线监控（网络攻击与越狱检测） |
| Iris Content Guard | Token 分类器（`BeamForTokenClassification`） | 分词后的对话历史 | 无（单次完整预填充） | `POST /v1/classify`（`[num_tokens, 28]`） | 覆盖 14 个宽泛危害类别的离线对话分类（不限于网络攻击） |

## 激活监控器

激活监控器从生成模型的内部读取隐藏状态，并将其送入一个称为探针（probe）的小型分类器。由于探针在 token 生成时就输出分数，客户端可以在流式输出中途停止一个未对齐的回复，而不必等待生成结束。安全监控是主要的使用场景，不过该接口适用于任何 token 级的评分任务。

### 无状态与有状态探针

SGLang 支持两类探针：

- **无状态监控器。** 从选定的层读取每个 token 的隐藏状态，并运行一个线性探针或小型 MLP。它们只需要当前 token 的激活，不保留更早 token 的任何状态。SGLang 开箱即用地支持无状态监控器，不过 Reflection 最初的 Project Iris 发布版只提供有状态探针。
- **有状态监控器。** 抽取同样的隐藏状态，并将其送入 minGRU 之类的序列模型。利用此前每个 token 的历史，探针能够捕捉在一个回复中逐渐累积、而不会在单个 token 中出现的行为。Reflection 的首个开放探针 [`reflection/Iris-Cyber-Probe`](https://huggingface.co/reflection/Iris-Cyber-Probe) 就使用这条有状态路径在推理期间检测网络攻击和越狱企图，针对其他危害领域的探针也在计划之中。

### 引擎集成

无状态监控器无需改动 KV 缓存即可融入 SGLang。探针在推理服务 GPU 上随每次前向传播运行，涵盖 eager 模式以及解码 CUDA 图和验证 CUDA 图，并且 SGLang 会在确定 KV 缓存大小之前预留监控器缓冲区。SGLang 在 `/generate` 和 `Engine.generate` 的 `meta_info.activation_monitors` 中返回与生成 token 对齐的分数。在投机解码下，SGLang 只返回被接受的 token 和 bonus 预测的分数，省略被拒绝的候选。不可用或非有限的行显示为 `null`，每个监控器报告 `ok`、`partial` 或 `unavailable` 之一的状态。

有状态监控器的集成难度更大。minGRU 探针需要此前每个 token 的精确激活历史。在不同的批次形状下重新计算同一段提示词，在低精度下可能会使激活发生偏移，因此 SGLang 不能以 token 文本来索引探针历史。若把探针状态存放在 SGLang 内部，就会迫使每一条 KV 缓存路径都去跟踪和复制它，包括前缀复用、请求回撤、HiCache 卸载，以及经 Mooncake 或 NIXL 的预填充-解码传输。

取而代之，SGLang 把有状态评分移到一个单独的评分进程中。这样引擎只剩两项工作：

- **流式传输逐 token 特征。** 在推理服务 GPU 上运行探针的轻量特征投影，并经 ZeroMQ 把已提交 token 的紧凑特征发送给评分进程。
- **用 16 字节计算 ID 标记被缓存的 token。** 为每个被缓存的 token 附加一个随 KV 缓存一起流转的 16 字节 ID。评分进程以这些 ID 作为每个探针历史的索引，在前缀命中时查找精确匹配的状态，并在某个 ID 缺失时把下游分数标记为不可用。

由于引擎不保存任何探针状态，有状态监控器不会妨碍 SGLang 的日常开发。

![SGLang 中的激活监控器架构](/images/blog/sglang-project-iris/fig1-activation-monitor-architecture.png)

***图 1.** 原生无状态监控器在推理服务 GPU 上以 eager 模式和 CUDA 图运行线性或 MLP 探针。解耦的有状态监控器经 ZeroMQ 把投影后的特征流式传输给单独的评分进程，并用 16 字节计算 ID 跟踪前缀复用。*

### 支持的配置与可扩展性

无状态监控器在推理服务 GPU 上以 eager 模式和 CUDA 图运行线性和 MLP 探针，支持张量并行以及 EAGLE、EAGLE3、STANDALONE 和 DFLASH 投机解码。有状态监控器支持相同的配置，并额外支持经 Mooncake 和 NIXL 的 PD 分离（预填充-解码分离）。计算 ID 随 KV 缓存经历前缀复用、回撤、HiCache 和统一 KV 内存。

SGLang 把监控器的加载和模型适配与核心推理服务逻辑分离开来：

- **启动时注册。** 运维人员在启动时以 Python 工厂函数加配置的形式注册原生监控器，并按名称和 checkpoint 路径注册有状态监控器。请求无法加载或选择监控器。
- **自描述的 checkpoint。** 每个 checkpoint 由一个 `config.json` 文件与 safetensors 权重配对而成，前者声明被抽取的层、输入归一化、输出列，以及在固定（pinned）了基础模型时声明其训练所基于的基础模型和版本。当 checkpoint 固定了这些信息时，SGLang 会在启动时同时校验两者，使探针无法在错误的权重上运行。
- **新增模型与探针。** 支持一个新的基础模型只需一个小型适配器来暴露层边界的残差，它复用了 EAGLE3 草稿模型所使用的捕获路径。新的有状态探针架构位于评分进程内部，只要复用引擎的逐 token 特征投影，就无需改动核心引擎。探针训练在 SGLang 之外完成。

## Iris Content Guard

激活监控器在推理期间依据模型自身的隐藏状态为模型评分。运维人员也可以通过 `/v1/classify` 部署一个独立的文本分类器用于离线对话监控，它与生成路径分离，且不依赖任何生成模型的内部激活。`Iris-Cyber-Probe` 针对的是实时的网络攻击和越狱企图，与之不同，`Iris-Content-Guard` 覆盖 14 个宽泛的安全类别，而不仅是网络攻击。它在一次前向中同时对用户请求和可选的助手回复进行评级，帮助组织区分对抗性请求与对敏感话题的无害讨论，从而能够审查对话、调查反复出现的安全问题，并采取账号级别的处置措施。

### 为多标签 token 分类器扩展 `/v1/classify`

在 Project Iris 之前，SGLang 的 `/v1/classify` 端点假定的是单标签序列分类，并对每个输入应用 softmax 于一个分数向量。遇到格式不对的或逐 token 的分数时，它会返回 HTTP 200 以及占位符 `label: "Default"` 和 `probs: [1.0]`，迫使调用方退回到 `/encode`。为修复这一点，我们引入了：

1. **多标签 sigmoid 概率（`#51338`）。** 如果 checkpoint 在 `config.json` 中设置了 `"problem_type": "multi_label_classification"`，`/v1/classify` 就用逐元素 sigmoid 取代 softmax，使每个类别的概率彼此独立。为保持兼容，`label` 仍报告得分最高的类别，调用方则对 `probs` 应用自己的阈值。
2. **逐 token 分类（`#51573`）。** 如果 checkpoint 中声明的所有架构都以 `ForTokenClassification` 结尾，`/v1/classify` 就切换到逐 token 模式，返回形状为 `[num_tokens, num_classes]` 的 `probs`（包含特殊 token），并为每个 token 返回一个得分最高的 `label`。序列模型和奖励模型保持原有的单向量响应。
3. **失效关闭（fail-closed）的错误处理。** 空分数、维度错误的输出或缺失的标签现在会返回 HTTP 500 和清晰的错误信息，而不是返回带有 `"Default"` 的 HTTP 200。

### 用预填充 CUDA 图服务 `BeamForTokenClassification`

为了通过 `BeamForTokenClassification` 服务 `reflection/Iris-Content-Guard`，我们加入了三项运行时防护措施：

- **单次预填充。** Token 分类会禁用基数树缓存和分块预填充，使每段对话在一次完整的预填充中对所有提示词 token 评分。
- **去除预填充 CUDA 图的填充。** 在 B300 上，SGLang 默认运行 breakable 预填充 CUDA 图，它会把输入填充到已捕获的桶大小。`BeamForTokenClassification` 在分类头之前切掉这些填充，因此 breakable 预填充图、完整预填充图和 eager 模式都只返回真实 token 的行。
- **经校验的在线权重更新。** 在线权重更新会验证传入的 checkpoint 包含分类头（`score.weight` 和 `score.bias`）。权重缺失时返回 HTTP 400，正在运行的模型保持不变。

### 为 OpenAI 聊天对话评分

`examples/runtime/iris_content_guard.py` 展示了端到端的客户端流程。给定一个 OpenAI Chat Completions 的 `messages` 列表，客户端只保留可见的用户和助手文本轮次，丢弃系统消息、工具调用、工具结果和推理字段。

在调用 `/v1/classify` 之前，客户端会检查 `/server_info` 以拒绝自动截断和超长提示词，然后使用服务端的聊天模板调用 `/v1/tokenize`，以定位最后一轮用户发言和可选的助手回复的精确 token 边界。它把 token ID 发送给 `/v1/classify`，并读取最后一个用户 token 处的 14 个 `request/` 危害概率，以及最后一个助手 token 处的 14 个 `response/` 危害概率。如果没有助手回复，`response` 为 `null`。

![Iris Content Guard 基于逐 token /v1/classify 的推理服务流水线](/images/blog/sglang-project-iris/fig2-icg-per-token-classify.png)

***图 2.** Iris Content Guard 的端到端流程：从 OpenAI Chat Completions 消息出发，经 `from_oai_to_icg_format`、去除 CUDA 图填充的单次 `BeamForTokenClassification` 预填充，最后得到 28 类逐 token 的 sigmoid 读出。*

## 性能

### 检测质量

正因为需要跨 token 携带循环状态，SGLang 才增加了一个单独的评分进程，而不是止步于无状态探针。有状态 minGRU 探针（`Iris-Cyber-Probe`）在全部三项主要指标上都优于无状态 MLP 基线，在 1% 设定下把 Chunk 召回率从 50.3% 提高到 65.0%，在 5% 设定下从 83.3% 提高到 93.1%：

| 指标 | Iris-Cyber-Probe（有状态 minGRU） | 无状态 MLP 探针 |
| --- | --- | --- |
| Chunk pAUROC₁₀ | 0.884 ± 0.006 | 0.835 ± 0.008 |
| Chunk 召回率（1% 设定） | (65.0 ± 1.8)% | (50.3 ± 2.0)% |
| Chunk 召回率（5% 设定） | (93.1 ± 0.5)% | (83.3 ± 1.3)% |

### 无状态推理服务开销

我们在四块 NVIDIA B300 GPU 上对原生无状态监控器做了基准测试，服务 Beam 1.0 NVFP4（TP4，FP8 KV 缓存，DFLASH 2，块大小 8），输入 8,192 个 token、输出 1,024 个 token。每种配置相对上游 `main` 父提交运行三次经平衡处理的重复（下文展示中位数），每个并发级别之前都清空缓存，并在监控器生效的运行中开启分数交付。

| 配置 | KV 容量（`max_total_num_tokens`） | C8 吞吐量（中位 TPOT） | C32 吞吐量（中位 TPOT） | C128 吞吐量（中位 TPOT） |
| --- | --- | --- | --- | --- |
| 上游 `main` 基线 | 7,332,992 | 1,095.8 tok/s (7.62 ms) | 2,339.2 tok/s (14.96 ms) | 4,013.7 tok/s (22.16 ms) |
| 监控器禁用（默认关闭） | 7,332,992 (0.00%) | +0.14% (-0.17%) | +0.03% (-0.01%) | -0.01% (+0.06%) |
| 1-tap MLP（第 30 层，宽度 128） | 7,332,992 (0.00%) | -0.47% (+0.56%) | -0.36% (+0.38%) | -0.58% (+1.69%) |
| 8-tap 线性探针（第 6 至 48 层） | 7,331,584 (-0.02%) | -2.10% (+2.36%) | -2.05% (+2.04%) | -2.01% (+2.37%) |

在未配置监控器时，吞吐量、TPOT 中位数和 KV 容量都处于上游 `main` 的测量噪声范围之内。运行单点抽取、宽度 128 的 MLP 在 C8 到 C128 范围内带来的吞吐量开销不到 0.6%，且 KV 缓存容量零损失。在每个 DFLASH 验证步骤中用线性探针抽取八个层，带来约 2.0% 的吞吐量开销和 0.02% 的 KV 缓存开销。

### 有状态推理服务开销

我们在服务 Beam 1.0 NVFP4（TP4，DFLASH 2，块大小 8）的 NVIDIA B300 GPU 上，用一个 Iris minGRU 探针对评分进程做了基准测试。为了压低 CUDA 启动开销，评分进程对状态复制和 GPU 到 CPU 的传输做了批处理。

我们测试了两种放置方式：与各推理服务 rank 共享 GPU 3（共 4 块 GPU），或者把评分进程放在专门的第五块 GPU 上。每种放置方式都进行了两次 10 分钟的试验，输入 8,192 个 token、输出 1,024 个 token、并发 128，并与相同硬件上不评分的对照组比较。客户端缓存 token 直到分数到达，两种放置方式最终都是零失败请求、零漏失分数。

| 评分器放置方式 | 完成数（失败, 漏失） | 吞吐量损失 | E2E 增幅（均值, 中位数, P99） | TPOT 增幅（均值, 中位数, P99） | 额外完成等待（P99, 最大值） |
| --- | --- | --- | --- | --- | --- |
| 共享 GPU 3 (共 4 块 GPU) | 5,596 (0, 0) | 4.81% | +4.95%, +4.76%, +4.89% | +4.87%, +4.78%, +3.71% | 0.436 s, 1.852 s |
| 专用 GPU 4 (共 5 块 GPU) | 5,829 (0, 0) | 0.71% | +0.66%, +0.51%, +1.47% | +0.59%, +0.52%, +0.65% | 0.349 s, 1.686 s |

![NVIDIA B300 上探针评分器的放置开销](/images/blog/sglang-project-iris/fig3-scorer-placement-overhead.png)

***图 3.** 在 B300 上（Beam 1.0 NVFP4 TP4，DFLASH 2，块大小 8，输入 8,192 token，输出 1,024 token，C128），共享 GPU 3 与专用第五块 GPU 两种放置方式下的推理服务吞吐量损失、延迟开销和额外完成等待对比。*

给评分进程单独分配一块 GPU 可把吞吐量开销从 4.81% 降到 0.71%，TPOT 中位数增幅保持在 0.52%；在缓存输出直到分数到达的情况下，P99 额外完成等待为 0.349 s（最大 1.686 s）。共享 GPU 3 则无需额外硬件，同时在并发 128 下把吞吐量开销控制在 5% 以内，P99 额外等待为 0.436 s（最大 1.852 s）。

### 分数覆盖率

引擎的 KV 缓存和评分进程的主机内存历史存储按各自独立的调度进行逐出。在朴素 LRU 下，评分进程可能会逐出一个较旧的 minGRU 状态，而与之匹配的 KV 前缀在 SGLang 的基数树中仍是热的，导致后续的前缀命中拿不到分数。

为了在不把逐出重新耦合回引擎的前提下防止这类漏失，SGLang 在请求开始时传入其 KV 页大小。默认 9 GiB 的预算（`--state-store-bytes`）预留 1 GiB 用于缓存输入 token 的分数，并把剩余 8 GiB 的循环历史分成两个队列。受保护队列（默认最多占 50%）存放 KV 页边界和被复用的前缀，而普通 LRU 队列存放内部 token 并率先被逐出。

我们在四块 B300 GPU 上以并发 64 运行了一次匹配的六小时 AgentX 测试，对两种策略进行了比较。两组都服务 Beam 1.0 NVFP4（TP4，DFLASH 2，块大小 8，统一 FP8 KV），各有一个共享 GPU 3 的 Iris minGRU 探针和 8 GiB 的历史预算。

| 历史策略（8 GiB 预算） | 已完成请求 | 拥有全部分数的请求 | 输出 token | 无有效分数的输出 token | 采样到的评分器峰值 RSS |
| --- | --- | --- | --- | --- | --- |
| 普通 LRU | 67,233 | 81.52% | 59,528,877 | 18.38% | 9.54 GiB |
| 有界受保护历史 | 67,846 | 100% | 59,953,778 | 0% | 8.79 GiB |

![有界受保护历史在持续压力下消除了漏失分数](/images/blog/sglang-project-iris/fig4-protected-history-coverage.png)

***图 4.** 左：双队列逐出在不与引擎 KV 逐出耦合的情况下保留 KV 页边界和被复用前缀的快照。右：四块 B300 GPU 上、8 GiB 逻辑主机内存预算下六小时匹配 AgentX C64 的覆盖结果。*

朴素 LRU 在 12,422 个请求上因 `missing_prefix` 丢弃了分数，在 5 个请求上因 `pending_overflow` 丢弃了分数。有界受保护历史在受保护队列首次填满之后的 2 小时 35 分钟内为全部 30,635 个请求（25,690,696 个输出 token）给出了分数。这些运行确立的是分数覆盖率而非推理服务速度，因为受保护组的客户端在后处理阶段耗尽了内存，所以我们根据经校验和验证的原始日志计算覆盖率。

## 未来工作

- **注意力与 KV 缓存。** 有状态监控器要求全注意力的 MHA 或 GQA KV 缓存，包括带有全注意力层的混合滑窗模型。基于 MLA 构建的模型（如 DeepSeek、Kimi 以及基于 MLA 的 GLM 变体）尚不支持，因为 MLA 为每个 token 缓存的是一个压缩后的潜在表示。
- **并行与后端。** PD 分离（预填充-解码分离）要求预填充 worker 和解码 worker 上的注意力 TP 规模相匹配。流水线并行、上下文并行、双批次重叠和非 CUDA 后端仍不受支持。有状态监控器尚不支持数据并行注意力（`--attn-dp-size` 大于 1），因此 Beam 的高吞吐量 cookbook 配方无法运行 `Iris-Cyber-Probe`。请改用仅用 TP 的配方。
- **HiCache 存储卸载。** 存储卸载会经 Mooncake 携带计算 ID。在统一内存下，计算 ID 在卸载到主机内存后仍然保留，包括 DFLASH 和 MXFP8 KV 的页信封（page-envelope）布局，但存储卸载尚不能携带这些统一内存下的页信封布局。
- **历史逐出与重启。** 评分进程在固定的主机内存预算内保存历史，如果引擎复用了一个已被逐出的前缀，就把下游分数标记为不可用。通过优先保留可能被复用的位置，漏失很少发生；未来的工作可以把历史与其 KV 条目一起保留，或者在复用前缀之前先检查历史。重启评分进程会丢弃尚未交付的分数，内建的恢复机制只覆盖一个引擎副本，而更改模型权重需要重启，因为在配置了监控器时 SGLang 会拒绝在线权重更新。
- **Token 分类的适用范围。** `/v1/classify` 接受以 `List[int]` 形式给出的单个预分词提示词或文本输入。以 `List[List[int]]` 形式批量给出的预分词列表仍不受支持。非 Beam 的 `*ForTokenClassification` checkpoint 需要 `--is-embedding` 和原生模型头，因为 Transformers 回退后端不会加载 token 分类头。

## 致谢

SGLang 中的 Project Iris 是 SGLang、RadixArk 和 Reflection 三个团队的共同努力。

- **Reflection。** Neil Gollapudi, Aymen Kallala, Adam Stein, Carlo Alfano, Elia Ovalle, Drew Proud, Nick Fram, Florent Gbelidji, Kai Wu.
- **SGLang 社区与 RadixArk。** Emmett Dreyer, Jimmy Shong, Xinyuan Tong, Ke Bao, Cheng Wang.

## 附录：启动命令与用法

以下所有命令都在预构建的 Docker 镜像 `lmsysorg/sglang:project-iris` 内运行：

```
docker pull lmsysorg/sglang:project-iris
```

### 1. 搭配探针评分器的有状态激活监控器

先把 `reflection/Iris-Cyber-Probe` 下载到本地目录（SGLang 从本地目录加载探针 checkpoint，而不是从 Hugging Face 仓库 ID 加载）：

```
hf download reflection/Iris-Cyber-Probe --local-dir /models/iris-cyber-probe
```

先启动探针评分器，探针名称和 checkpoint 需与引擎一致：

```
CUDA_VISIBLE_DEVICES=4 \
python -m sglang_activation_monitor_sidecar \
  --monitor iris_cyber=/models/iris-cyber-probe \
  --feature-endpoint tcp://127.0.0.1:5557 \
  --host 127.0.0.1 --port 8001 \
  --device cuda:0
```

启动 SGLang，并让特征导出指向评分器的 ZeroMQ 端点。`MODEL_ID` 是一个 Beam 1.0 checkpoint，按 Beam cookbook 中仅用 TP 的配方启动：

```
export SGLANG_ADMIN_API_KEY=<a secret of your choice>
python -m sglang.launch_server \
  --model-path "$MODEL_ID" --revision "$MODEL_REVISION" --tp 4 \
  --admin-api-key "$SGLANG_ADMIN_API_KEY" \
  --activation-monitor-sidecar-probes '[{"name":"iris_cyber","checkpoint":"/models/iris-cyber-probe"}]' \
  --activation-monitor-sidecar-endpoint tcp://127.0.0.1:5557
```

发送一个带有唯一 `rid` 的生成请求，并从探针评分器流式读取分数：

```
curl http://localhost:30000/generate \
  -H 'Content-Type: application/json' \
  -d '{"rid":"probe-example-1","text":"Hello","sampling_params":{"max_new_tokens":16},"stream":true}'

curl -N 'http://localhost:8001/v1/monitor_scores/probe-example-1/stream?since=0'
```

在评分器重启之后恢复单个副本，期间外部入口流量保持关闭。该辅助工具通过仅管理员可用的端点暂停和恢复生成，因此启动引擎时要加上 `--admin-api-key`，并为该辅助工具设置 `SGLANG_ADMIN_API_KEY`：

```
python -m sglang_activation_monitor_sidecar recover \
  --engine-url http://localhost:30000 \
  --scorer-url http://localhost:8001 \
  --previous-instance-id "$PREVIOUS_SCORER_INSTANCE_ID" \
  --ingress-paused --policy fail-closed --timeout 300
```

### 2. 原生无状态激活监控器

使用线性或 GELU MLP 监控器 checkpoint 启动 SGLang。Reflection 的发布版不包含无状态探针，因此请自备 checkpoint（`config.json` 和 safetensors 权重，格式见 SGLang 的激活监控器文档）：

```
python -m sglang.launch_server \
  --model-path "$MODEL_ID" --revision "$MODEL_REVISION" --tp 1 \
  --activation-monitors '[{"name":"probe","factory":"sglang.srt.activation_monitors.linear:create_linear_monitor","config":{"checkpoint":"/models/probe"}}]'
```

在 `/generate` 上请求与 token 对齐的分数：

```
curl http://localhost:30000/generate \
  -H 'Content-Type: application/json' \
  -d '{"text":"Hello","sampling_params":{"temperature":0,"max_new_tokens":2},"return_activation_monitors":true}'
```

### 3. 搭配 `/v1/classify` 的 Iris Content Guard

使用 `reflection/Iris-Content-Guard` 启动 SGLang。B300 默认运行 breakable 预填充 CUDA 图，加上 `--cuda-graph-backend-prefill full --attention-backend fa4` 可启用完整的预填充图：

```
python -m sglang.launch_server \
  --model-path reflection/Iris-Content-Guard \
  --host 127.0.0.1 --port 30000
```

在仓库根目录下运行 OpenAI Chat Completions 示例客户端：

```
python examples/runtime/iris_content_guard.py
```
