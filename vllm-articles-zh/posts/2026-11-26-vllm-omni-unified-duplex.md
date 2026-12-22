---
title: "用 vLLM-Omni 实现全双工对话"
title_en: "Full-Duplex Conversations with vLLM-Omni"
date: 2026-11-26
source: https://vllm.ai/blog/2026-11-26-vllm-omni-unified-duplex
crawled: 2026-12-22
translated: 2026-12-22
---

# 用 vLLM-Omni 实现全双工对话

> 原文：[Full-Duplex Conversations with vLLM-Omni](https://vllm.ai/blog/2026-11-26-vllm-omni-unified-duplex) · vLLM 博客

作者：natureofnature、Sy0307、amy-why-3459、chickeyton、linyueqian、psv666 和 NumberWan

[#vllm-omni](https://vllm.ai/blog/tags/vllm-omni)[#multimodal](https://vllm.ai/blog/tags/multimodal)[#realtime](https://vllm.ai/blog/tags/realtime)

设想你让语音助手解释摄像头里的画面。视野里同时有一架飞机和一只鸟。你问："上面那个是什么？"助手开始描述飞机。听到一半，你说："我是说左边那只鸟，是鹰吗？"

在半双工语音交互中，你和助手轮流说话。全双工连接则让你的纠正能在关于飞机的回答还在播放时就到达服务器。在 vLLM-Omni 中，Qwen3-Omni 这类轮次式（turn-based）模型会在下一次回答中用上这条纠正；MiniCPM-o 4.5 这类原生双工模型可以在回答中途处理它，转而讲那只鸟，或停下来听你说。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/vllm-omni-duplex/interaction.html)

*图 1：Chat Completions 在第二个请求中收到纠正。两条双工时间线展示 Qwen3-Omni 和 MiniCPM 如何在回答中途处理同一条纠正。[打开对比](https://vllm.ai/blog-assets/interactive_pages/vllm-omni-duplex/interaction.html)。*

## TL;DR

- 用 MiniCPM-o 4.5，你可以在助手回答的同时继续说话、继续转动摄像头。由模型决定是继续说还是听。
- 原生双工模型把新输入纳入正在进行的计算。轮次式模型则基于已提交的输入和历史构建每个回答。在 Qwen3-Omni 快速上手里，Server VAD 检测到你再次说话时，Web 客户端会停止播放。
- 用同一个 Web 客户端，通过 [MiniCPM-o 4.5 和 Qwen3-Omni 快速上手](#试用-minicpm-o-45-和-qwen3-omni)体验两种执行模式。

**本文包含：**[交互模式](#从流式回复到持续交互) · [架构](#会话运行时架构) · [打断](#当用户在回答期间说话) · [模型路径](#各模型的执行方式与保留状态) · [流水线性能](#optimizing-the-live-audio-path) · [快速上手](#试用-minicpm-o-45-和-qwen3-omni) · [接下来](#接下来)

## 从流式回复到持续交互

使用 **Chat Completions** 时，每个 `POST /v1/chat/completions` 请求都固定了该次回答的输入。设置 `stream: true` 可以让你边生成边听到回答。要告诉模型你指的是哪个物体，客户端可以在第一个回答还在播放时发送第二个请求。该请求携带新的画面帧、你的纠正，以及模型所需的更早消息。

**双工会话**在一条 WebSocket 上保持双向打开。音频从服务器传回的同时，客户端持续发送摄像头帧和麦克风音频。

**轮次式执行。**Server VAD 检测到你的声音时，Qwen3-Omni Web 客户端停止播放关于飞机的回答。你停顿后，服务器提交你的轮次，并带着你的纠正和对话历史发起一次新的推理请求。客户端全程留在同一个会话中。

**原生双工。**MiniCPM-o 4.5 在还在生成语音的同时处理新的摄像头帧和你的声音。Haru、Nemotron VoiceChat 和 PersonaPlex 也能在生成自己声音的同时处理输入音频。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/vllm-omni-duplex/interfaces.html)

*图 2：接口、交互模式和模型执行是相互独立的层。选择一个分支可高亮其模型档案。[打开交互式图表](https://vllm.ai/blog-assets/interactive_pages/vllm-omni-duplex/interfaces.html)。*

客户端通过 `/v1/realtime?duplex=1` 或其别名 `/v1/duplex` 经 WebSocket 连接。双工协议基于 OpenAI Realtime 的事件名构建，增加了视频输入、会话恢复和播放上报。每个模型在 [`session.capabilities`](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/docs/serving/realtime_duplex_api.md) 中声明自己可用的操作。

## 会话运行时架构

API 服务器把到来的摄像头帧和麦克风音频转发给会话运行时，由后者将它们与模型输出一起排序。

MiniCPM、AURA 和 Qwen3-Omni 把生成过程划分为多个服务阶段。**Thinker** 解读输入并生成回答内容；**Talker** 生成语音 token，**Code2Wav** 把它们解码为 PCM 音频采样。AURA v2 在 Thinker 之前运行 Qwen3-ASR。Haru 则把主干、音频头和编解码器合并在一个服务阶段。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/vllm-omni-duplex/architecture.html)

*图 3：跟随输入与输出路径，或选择一个组件查看其功能。[打开交互式图表](https://vllm.ai/blog-assets/interactive_pages/vllm-omni-duplex/architecture.html)。*

| 组件 | 职责 |
| --- | --- |
| **API 服务器** | 读取并校验 WebSocket 消息，把它们翻译成命令，渲染外发事件，并管理连接附着与重放信息。 |
| **EngineClient** | 向应用暴露会话句柄，协调打开/关闭/恢复操作，提交命令，并把每个会话的事件投递给其消费者。 |
| **[双工编排器](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/docs/design/fullduplex.md#architecture)** | 准入会话、排序会话工作、协调回答与播放状态，并通过阶段机制提交模型工作。 |
| **模型插件** | 准备模型输入、声明能力，并解读模型输出，例如 MiniCPM 的 `LISTEN` / `SPEAK` 决策。 |
| **模型阶段** | 编码输入、运行生成、在支持处保留模型计算状态，并产出文本、编解码 token 或 PCM 音频。 |

API 与编排器共享一个前端进程，编排器运行在自己的线程和事件循环上。阶段引擎和 GPU worker 运行在独立进程中。[副本放置](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/docs/configuration/stage_configs.md#duplex-replica-placement)可以把一个会话分配到其他主机上的阶段。使用 `replica_policy: least_sessions` 时，管理器在会话打开时预留一个副本组，该分配持续整个会话生命周期。副本失效则需要新会话。

每个会话还有一个有界输出缓冲。如果慢客户端超出它，回答会失败、会话会关闭；客户端随后打开新会话。

## 当用户在回答期间说话

你在助手说话时插话，它的部分回答可能已经排在浏览器队列里。即使模型沉默或服务器取消生成，是否让你听到那段音频仍由客户端决定。

| 机制 | 改变什么 | 示例 |
| --- | --- | --- |
| **模型驱动的语音** | 模型对持续输入做出反应，并决定随后的说话或沉默。 | MiniCPM 选择 `LISTEN` 或 `SPEAK`。Haru 以 133 ms 一帧地生成语音或静音。 |
| **本地停止播放** | 客户端停止播放排队音频。推理可以继续，除非另行取消。 | 在 vLLM-Omni Web 客户端的 `aura-ptt` 档案中，按下说话键即停止本地播放。 |
| **服务器取消** | 运行时取消仍在进行的生成。 | Qwen3-Omni 下，用户开始说话时 Server VAD 取消当前活跃的回答。 |

在 MiniCPM Web 客户端中，[`response.listen` 更新倾听状态而不清空播放队列](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/examples/online_serving/realtime_web/app/static/app.js#L746-L750)，因此先前缓冲的音频可以继续播放。要停掉那段音频，需要客户端单独执行播放停止操作。

**Server VAD**（服务端 VAD）使用 [Silero](https://github.com/snakers4/silero-vad) 检测语音。会话缓存音频，静音持续达到配置的时长后即提交该轮。说话人停下来思考，可能在句中就触发这个阈值。

**[语义 VAD](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/examples/online_serving/realtime_web/README.md#semantic-vad-silero--smart-turn)**（Semantic VAD）在这些停顿处使用 [Smart Turn v3.2](https://github.com/pipecat-ai/smart-turn)。分类器对当前轮次最近八秒内的音频打分。若预测说话人已说完，会话提交该轮；否则继续缓冲，直到更晚的完成预测或静音超时。

在双工运行时中，Server VAD 和语义 VAD 都要求 `interrupt_response=true`。`create_response` 控制检测器触发的提交是否同时发起回答。语义 VAD 适用于轮次式会话；原生自动应答会话会拒绝 `semantic_vad`。

会话恢复因模型而异。MiniCPM-o 4.5、AURA、Qwen3-Omni、JoyAI 和 Nemotron VoiceChat 可以在原会话存活、事件仍可供重放时重新挂接客户端；Haru 和 PersonaPlex 断连后需要新会话。引擎或前端重启时，客户端都要开新会话。[会话能力](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/docs/serving/realtime_duplex_api.md)描述了这些模型各自的限制。

### 共享的工具调用生命周期

支持工具的适配器把调用发给客户端，客户端执行后返回 `function_call_output`。工具运行期间输入可以继续。运行时把结果匹配到调用，并拒绝重复或迟到的结果。应用可以用 [`DuplexToolRunner`](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/vllm_omni/clients/tool_calls.py) 分发已注册的函数。

客户端可以用 `function_call.cancel` 取消未完成的调用。Qwen 会在稍后的提示词中以工具消息的形式收到取消和超时通知。[工具调用协议](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/docs/serving/realtime_duplex_api.md#tool-calls-results-deadlines-and-cancellation)规定了各模型的投递与重试规则。

## 各模型的执行方式与保留状态

MiniCPM-o 4.5、Haru、Nemotron VoiceChat、PersonaPlex、AURA v2 和 Qwen3-Omni 对各自的编码器、语言模型和音频生成做了不同编排。图 4 展示了每个服务阶段中的模块，以及带入下一次输入的状态。

[交互式图示](https://vllm.ai/blog-assets/interactive\_pages/vllm-omni-duplex/models.html)

*图 4：切换模型并逐步查看其编码器、自回归模块、波形解码器和保留状态。括号把神经模块按服务阶段分组。[打开交互式图表](https://vllm.ai/blog-assets/interactive_pages/vllm-omni-duplex/models.html)。*

### MiniCPM-o 4.5：由模型决定何时说话

MiniCPM 在音频和视频到来时自行做出 `LISTEN` / `SPEAK` 决策。其 Thinker 以一秒的输入节奏（`chunk_period_ms=1000`）把输入编码与语言模型计算结合在一起。单独的 `LISTEN` 让会话保持倾听；`SPEAK` 把文本和模型特征交给 Talker 生成语音。

MiniCPM 跨输入块复用语言模型和音频编码器状态。长对话中，Thinker 的语言模型使用滑动窗口（默认 `basic`）。窗口填满后，它可以整块释放较旧的 KV 条目，并就地更新保留 key 的旋转位置编码。这样下一个块就能复用保留的上下文，而不必重新 prefill。[三阶段流水线](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/vllm_omni/model_executor/models/minicpmo_4_5/pipeline.py) · [会话窗口设置](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/docs/serving/realtime_duplex_api.md?plain=1#L648-L659) · [KV 窗口实现](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/vllm_omni/model_executor/models/minicpmo_4_5/duplex/window_kv.py#L8-L28)

### Haru：单一阶段内的音频生成

Haru 在语言模型循环内部生成音频。Haru-4B 使用稠密 Qwen3.5 主干，Haru-122B-A10B 使用混合专家主干。两者都在[一个服务阶段](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/vllm_omni/model_executor/models/haru/pipeline.py)中运行主干、MeanFlow 音频头和 VibeVoice 编解码器，每个生成的音频潜表示馈入下一帧。

Haru 以 3,200 采样（约 133 ms）为一帧处理 24 kHz 音频，帧到来时保留同一个引擎请求。服务器会把更小的包缓冲成帧。[Haru-4B 服务配方](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/recipes/higurashi-ai/Haru-4B-H200.md)规定了包大小与节奏。

对 [Haru-122B-A10B-Preview](https://huggingface.co/higurashi-ai/Haru-122B-A10B-Preview) 的支持[在 v0.34.0 之后合并](https://github.com/vllm-project/vllm-omni/pull/11685)。其主干把每个 token 路由到 256 个专家中的 8 个。[NVFP4 档案](https://github.com/vllm-project/vllm-omni/blob/f2fd25ed47e3fff321b753a221d4f2cf4ba28965/vllm_omni/deploy/haru_122b_nvfp4.yaml)在单块 96 GB Blackwell GPU 上运行 [NVFP4 检查点](https://huggingface.co/higurashi-ai/Haru-122B-A10B-Preview-NVFP4)；[BF16 档案](https://github.com/vllm-project/vllm-omni/blob/f2fd25ed47e3fff321b753a221d4f2cf4ba28965/vllm_omni/deploy/haru_122b.yaml)用张量并行把模型拆到四块 GPU。

### Nemotron VoiceChat 与 PersonaPlex

Nemotron VoiceChat 每次处理一帧 80 ms 麦克风音频。其 Thinker 跨帧携带状态，Talker 和编解码器生成可播放的音频。v0.34.0 中其实验性双工档案支持工具调用。

PersonaPlex 接收一段语音提示和对其角色的文字描述。它以 80 ms 为步倾听和说话，用 Mimi 编解码器编码输入音频并解码自己的语音。它在 Model Runner V2 上的双工支持在 v0.34.0 之后到来。

### AURA v2 与 Qwen3-Omni：每个回答都从历史出发

AURA v2 和 Qwen3-Omni 基于当前已提交的输入和保留的对话历史构建每个回答。

AURA v2 支持[在 v0.34.0 之后合并](https://github.com/vllm-project/vllm-omni/pull/10552)，沿用 AURA v1 的[四阶段流水线](https://github.com/vllm-project/vllm-omni/blob/4a11d2ad952be4e8fded10ae2449cb17b2bd524d/docs/design/aura_v2_duplex.md)。Qwen3.5 Thinker 读取摄像头帧和会话历史，用户说话时还读取 ASR 转写。它的第一个 token 选择 `<|silent|>` 以安静结束该轮，或 `<|respond|>` 以生成回答。口语回答时，Qwen3-TTS Talker 把完成的文本转换为编解码 token，Code2Wav 再解码为 24 kHz 音频。[AURA v2 H200 服务配方](https://github.com/vllm-project/vllm-omni/blob/4a11d2ad952be4e8fded10ae2449cb17b2bd524d/recipes/AURA/AURA_v2-H200.md)

[Qwen3-Omni](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/vllm_omni/model_executor/models/qwen3_omni/duplex/plugin.py)把音频编码器特征和视觉特征直接送入其 Thinker。默认的 `full_history` 策略保留原始消息和媒体。超出部署上下文或媒体上限的请求会返回 `input_capacity_exceeded`；适配器不会悄悄丢弃较早的轮次。

### JoyAI：对模型所见之物的记忆

JoyAI 使用轮次式执行，并把视觉记忆带入后续观察。对其视觉语言模型的后台请求会总结较早的帧块，并把它们整合进更长期的记忆。对话文本也可以在空闲时总结。每个请求在 [JoyAI 记忆策略](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/docs/serving/realtime_duplex_api.md#joyai-visual-and-conversation-memory)设定的上限内，组合当前观察、近期对话和可用记忆。

JoyAI 接受文本和视频，其启用音频的流水线含有一个 ASR 阶段。[双工档案](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/vllm_omni/deploy/joyai_vl_interaction_duplex.yaml)在视觉语言模型、语音 token 生成和波形解码之间流式传递输出。其 `delegate` 函数让应用可以在模型之外处理一个问题，并随之后的观察返回结果。

### 上下文选择与后台摘要

除 `full_history` 和 `recent` 之外，Qwen 还提供[两种实验性历史策略](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/docs/design/fullduplex.md#experimental-qwen-history-policy)。`bounded_recent` 在上下文和媒体预算内选取完整的近期轮次；`incremental` 把未压缩轮次与摘要结合，将较早的文本和音频折叠进有界文本记忆、图像折叠进视觉记忆。两种实验策略都拒绝工具调用。

JoyAI 和 Qwen 的 `incremental` 策略使用 `SessionMemoryRuntime` 运行和取消后台摘要请求并释放其资源。摘要保留指向来源消息的链接，因此编辑或删除会使受影响的摘要失效。

### 原生双工与轮次式双工实战

{: #camera-demos}

**MiniCPM-o 4.5 · 原生双工**

[Video]()

MiniCPM 说话的同时保持倾听和观看。用户把充电盒收起来，稍后在同一会话中问起它。MiniCPM 想起了盒子上的小猪。

**AURA v2 · 按住说话**

[Video]()

用户绕着自动售货机，按住说话键问："这是什么？"然后绕到地上的标识前问："那这个呢？"AURA v2 大声读出了地滑警告。

## 优化 MiniCPM：从实时输入到语音

{: #optimizing-the-live-audio-path}

为了独立于真实对话中的停顿来测量 MiniCPM-o 4.5 的语音流水线，我们经 Chat Completions 运行[英文 Seed-TTS 负载](https://github.com/vllm-project/vllm-omni/blob/dee0da70d548420436ffea43ab53b65ee142b3e5/tests/dfx/perf/tests/test_minicpmo_4_5.json#L27-L50)。每个请求预先给出文本和参考录音，并经过与双工会话相同的 Thinker、Talker 和 Code2Wav 阶段。对 chat 请求，v0.34 CUDA Thinker 可以用 n-gram 投机起草[最多七个文本 token](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/vllm_omni/deploy/minicpmo_4_5.yaml#L201-L208)。包含原生双工请求的 batch 会在调度器计数 token 之前[丢弃其起草](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/docs/design/minicpm_o45_mrv2_performance.md#thinker-speculative-decoding)。

在单块 H100 上，图 5 所示期间内，平均音频实时率（RTF）**在单请求下从 0.341 降至 0.065**，**在八并发下从 1.540 降至 0.150**。RTF 以从请求提交到最后一个音频包的时间除以生成语音的时长。八个并发 Seed-TTS 请求下，平均首音频时间在系列开始时为 4.14 秒，结束时为 324 ms。自 11 月 12 日起，客户端只对携带音频的包计时。在同一条流上，开头排除空包会抬高测得的首音频时间，末尾排除则可能降低测得的 RTF。[客户端计时代码](https://github.com/vllm-project/vllm-omni/blob/e7c72b87a761ab7786bfb3a4f4af1531d604bf8e/vllm_omni/benchmarks/patch/patch.py#L2253-L2257)

![单块 H100 上 9 月 1 日至 11 月 20 日的平均 Seed-TTS 音频 RTF，共用对数刻度。八请求曲线从 1.540 降到 0.150，期间包括 10 月 6–7 日 Code2Wav TF32 和融合 DiT 成为默认、跨音色批处理和五步求解器。单请求曲线从 0.341 降到 0.065，最陡的下降出现在 11 月 6 日，当天 Talker 每步最多用八帧。](https://vllm.ai/blog-assets/figures/2026-10-12-vllm-omni-unified-duplex/minicpm-seed-tts-h100.png)

单块 H100 上 9 月 1 日至 11 月 20 日的平均 Seed-TTS 音频 RTF，共用对数刻度。八请求曲线从 1.540 降到 0.150，期间包括 10 月 6–7 日 Code2Wav TF32 和融合 DiT 成为默认、跨音色批处理和五步求解器。单请求曲线从 0.341 降到 0.065，最陡的下降出现在 11 月 6 日，当天 Talker 每步最多用八帧。

*图 5：9 月 1 日至 11 月 20 日的 nightly H100 Seed-TTS 测量，并发 1 用 32 个提示词、并发 8 用 128 个。折线桥接 9 月 16–17 和 11 月 18–19 的空缺。标签标出各项优化进入受测构建的时间。10 月 6 日的 H100 构建在 Code2Wav 中默认使用 TF32；10 月 7 日起构建还默认启用融合 DiT。竖向参考线在跨音色批处理和多帧 Talker 两个里程碑处对比两种并发水平。*

在跨音色批处理里程碑处，八请求 RTF 比上一次测量低 21%，单请求 RTF 保持在 0.15 附近。在早期多帧 Talker 里程碑处，两条曲线走向相反：单请求 RTF 从 0.144 降到 0.090，八请求 RTF 却从 0.237 升到 0.248。H100 配置包含一个[每步最多生成八帧的 CUDA Talker](https://github.com/vllm-project/vllm-omni/pull/9733)。图 7 在另一项使用 Model Runner V2 的 L20X 实验中单独隔离了八帧步的效果。

图 6 展示分页 KV 缓存和 CUDA Graph 重放如何加速 Thinker 的流式音频编码器。图 7–10 沿语音输出路径考察图 5 八个里程碑中的四个，从多帧 Talker 解码到波形生成。这些实验横跨 H100、H800 和 L20X GPU，每项对比内硬件与负载固定。

### Thinker 读取到来的语音与视频

v0.34 H200 双工档案在音频到达 GPU 之前启用了增量特征提取。每个麦克风块到来时，CPU 复用重叠帧的功率谱，只为新音频和窗口边缘的帧计算频谱。[H200 双工档案](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/vllm_omni/deploy/minicpmo_4_5_duplex_h200.yaml#L22-L27)

在 GPU 上，音频编码器把每个会话的注意力历史保存在分页 KV 缓存中，并对多个会话到来的块做批处理。在单块 H100 上，分页 KV 存储加 CUDA Graph 重放把八个块的编码时间从 **11.88 ms 降到 3.69 ms**。标准 SigLIP 视觉编码器也能为形状匹配的图像重放 graph。H200 双工档案启用了打包视觉路径；对该路径的单独测试中，graph 重放把一张 1,024 token 图像的编码时间从 **8.34 ms 降到 2.52 ms**。

![单块 H100、每流 201 帧历史下，编码八个音频块在 eager 执行下需 11.88 ms，分页 KV 存储加 CUDA Graph 下需 3.69 ms。十六个块时分别为 17.13 和 5.35 ms。](https://vllm.ai/blog-assets/figures/2026-10-12-vllm-omni-unified-duplex/minicpm-thinker-ab.png)

单块 H100、每流 201 帧历史下，编码八个音频块在 eager 执行下需 11.88 ms，分页 KV 存储加 CUDA Graph 下需 3.69 ms。十六个块时分别为 17.13 和 5.35 ms。

*图 6：单块 H100 上的 Thinker 音频编码器耗时。每流贡献一个新块，带 201 帧音频历史。[音频与视觉编码器基准](https://github.com/vllm-project/vllm-omni/pull/8430)*

编码之后，Thinker 可以选择继续倾听或开始回答。其原生双工采样器在 GPU 上选 token，CPU 随后更新各会话的 token 历史。在单块 H100 上，Stage 0 全部改动加八个并发会话下，从音频提交到客户端首个音频包的中位时间从 **245.8 ms 降到 121.2 ms**。[客户端首音频基准](https://github.com/vllm-project/vllm-omni/pull/8430)

### Talker 每步生成多个帧

Talker 可以连续生成多个编解码帧，再把控制权交还调度器。在**每调度步最多八帧对一帧**的配对测试中，收益最大的是单请求：平均 RTF 从 **0.1125 降到 0.0792**。四并发时下降 12.8%。8、16 和 32 请求时，单帧配置反而更快，其最大优势是 16 并发时的 6.0%。

![Talker 每步八帧编解码帧时，相对单帧解码的平均 RTF 变化在 1、4、8、16、32 并发下分别为 −29.6%、−12.8%、+1.5%、+6.0% 和 +2.5%。](https://vllm.ai/blog-assets/figures/2026-10-12-vllm-omni-unified-duplex/minicpm-talker-ab.png)

Talker 每步八帧编解码帧时，相对单帧解码的平均 RTF 变化在 1、4、8、16、32 并发下分别为 −29.6%、−12.8%、+1.5%、+6.0% 和 +2.5%。

*图 7：相对单帧解码的平均音频 RTF 变化。低于零表示每步八帧占优。两次运行都在同一块 L20X 上使用 Model Runner V2 和 CUDA MPS，采用相同的轮次式服务档案（`d5ac14675`）。[配对 Talker 基准](https://github.com/vllm-project/vllm-omni/pull/10288)*

### Code2Wav 分块解码语音

对 Talker 给出的每块语音 token，Code2Wav 生成一张 Mel 频谱。其模型以条件流匹配（CFM）训练，预测当前估计应如何变化。推理时，一个 Euler 求解器一步步施加这些更新。早期的解码器优化[把 Mel 长度相近的块分组](https://github.com/vllm-project/vllm-omni/pull/7416)，使求解器可以跨块重放同一张 CUDA Graph。

最初的求解器为每个 Euler 步启动一次 CUDA Graph。[整求解器 CUDA Graph](https://github.com/vllm-project/vllm-omni/pull/8007)把当前块或批次的全部十步放进一次重放。随后 HiFT 把 Mel 频谱转换成音频。当解码 batch 只含单条流时，解码器可以对续接块和末块使用[预捕获的 batch-1 HiFT graph](https://github.com/vllm-project/vllm-omni/pull/8515)。

在单块 H100 上，关闭全部优化时，Code2Wav 解码八个 78-token 续接块的批次耗时 **183 ms**。槽位池把注意力状态保存在预分配的 GPU 内存中，仅启用它时解码时间基本不变。融合求解器扩散变压器（DiT）中的运算减少了内核启动，把时间降到 **169 ms**；该融合[已成为 CUDA 上的默认](https://github.com/vllm-project/vllm-omni/pull/8557)。融合、槽位池加预捕获 CUDA Graph 的组合配置耗时 **157 ms**。再为稠密投影和分块注意力开启 Code2Wav 的[默认 TensorFloat-32（TF32）模式](https://github.com/vllm-project/vllm-omni/blob/79562e97ad8e08a3f9d9480ed99cc9abee69b98a/vllm_omni/model_executor/models/minicpmo_4_5/minicpmo_4_5_code2wav.py#L53-L73)后，同一批次耗时 **73 ms**，比基线**少约 60% 的 GPU 时间**。

![对单块 H100 上八个续接块的批次，仅 DiT 融合就把 GPU 解码时间从基线削减 7.5%。全部优化组合削减 13.9%，加 TF32 削减 60.3%。](https://vllm.ai/blog-assets/figures/2026-10-12-vllm-omni-unified-duplex/minicpm-decoder-ab.png)

对单块 H100 上八个续接块的批次，仅 DiT 融合就把 GPU 解码时间从基线削减 7.5%。全部优化组合削减 13.9%，加 TF32 削减 60.3%。

*图 8：解码一批续接块的 GPU 时间中位数，三次预热后测五次重复。每个 batch 大小下，零是关闭全部优化的基线。−60% 意味着 GPU 用基线 40% 的时间完成该批。[解码器基准](https://github.com/vllm-project/vllm-omni/pull/8443)*

#### 不同音色请求的批处理

CUDA 解码器过去按参考音色给续接块分组。其整求解器 CUDA Graph 现在可以在一个批次中接受不同音色参考和不同注意力历史长度的块。每个请求保留自己的音色条件和历史。单请求下 H800 上的平均 RTF 几乎不变（0.128 到 0.127）；**八并发**时则**从 0.569 降到 0.422**，尽管首音频时间中位数从 1.03 秒升到 1.08 秒。

![单块 H800 上，跨音色批处理几乎不改变单请求 RTF。八并发时平均 RTF 从 0.569 降到 0.422。](https://vllm.ai/blog-assets/figures/2026-10-12-vllm-omni-unified-duplex/minicpm-voice-batching-ab.png)

单块 H800 上，跨音色批处理几乎不改变单请求 RTF。八并发时平均 RTF 从 0.569 降到 0.422。

*图 9：单块 H800 上的平均音频 RTF，每个点为五次流式运行的平均。RTF 的分母即生成音频时长，在并发 8 下上升 4.7%，在并发 4 下下降 6.3%、16 下下降 6.5%。[配对基准](https://github.com/vllm-project/vllm-omni/pull/9159)*

#### 每块五步求解器

默认档案把每块的 Euler 步数从十步减到五步。在单块 L20X 上八个并发 Seed-TTS 请求下，平均音频 RTF **从 0.2746 降到 0.2008**。在另一项对 1,088 条语音的质量检查中，十步的词错误率为 **2.32%**，五步为 **2.22%**；该检查中两种设置平均每请求都生成 4.48 秒音频。

![在测试过的每个并发下，五步求解器的平均音频 RTF 都低于十步。八并发时两个结果分别为 0.2008 和 0.2746。](https://vllm.ai/blog-assets/figures/2026-10-12-vllm-omni-unified-duplex/minicpm-solver-ab.png)

在测试过的每个并发下，五步求解器的平均音频 RTF 都低于十步。八并发时两个结果分别为 0.2008 和 0.2746。

*图 10：同一块 L20X 上的十步与五步求解器，每个并发水平用 32 到 512 个英文 Seed-TTS 提示词。[求解器扫描与语音质量结果](https://github.com/vllm-project/vllm-omni/pull/9872)*

### 在单块 GPU 上运行三个阶段

v0.34 CUDA 档案允许**每 Talker 步最多 16 帧**。混合 prefill 与解码的批次仍为每步一帧。两个 Code2Wav 副本共享 GPU 并以 FP16 运行流匹配。运行时还会对参考音频的准备做批处理。

轮次式英文 Seed-TTS 基准只在完整服务档案中测试了 16 帧 Talker 设置。两次运行都用一块 L20X 和 25 帧 Code2Wav 块。32 并发下，平均 RTF 从 **0.655 降到 0.323**，p95 首音频时间从 **2,253 ms 降到 790 ms**。[服务档案与基准](https://github.com/vllm-project/vllm-omni/pull/10331)

## 试用 MiniCPM-o 4.5 和 Qwen3-Omni

按[安装指南](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/docs/getting_started/installation/README.md)从 [v0.34.0 检出](https://github.com/vllm-project/vllm-omni/tree/06a28821a7f72bdb436c3df656b10f67fded0846)安装 vLLM-Omni，然后在该检出目录下运行下面的命令。一次只运行一个后端。

两个快速上手都使用[实时 Web 客户端](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/examples/online_serving/realtime_web/README.md)。浏览器麦克风和摄像头访问要求 localhost 或 HTTPS。

### MiniCPM-o 4.5：原生音视频交互

该档案在单块 80 GB NVIDIA H100 上运行全部三个阶段。在 CUDA 上，它启用 [NVIDIA MPS](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/docs/configuration/stage_configs.md#experimental-mps-deployment)，让来自不同阶段的内核可以在 GPU 上并发运行。MPS 守护进程不可用时服务器仍能启动。

`step-audio2` 和 `stepaudio2-minicpmo` 都会安装 `stepaudio2` Python 模块。对 v0.34.0，请在服务环境中只安装下面钉定的包。

```
pip install step-audio2==1.0.0
```

启动后端：

```
vllm serve openbmb/MiniCPM-o-4_5 --omni --trust-remote-code \
  --deploy-config vllm_omni/deploy/minicpmo_4_5.yaml \
  --port 8099
```

后端就绪后，在另一个终端启动 Web 客户端：

```
curl --fail http://127.0.0.1:8099/health
python -m examples.online_serving.realtime_web --profile minicpm-native \
  --backend ws://127.0.0.1:8099 --port 7862
```

打开 `http://localhost:7862`，开始会话并启用 **Camera**。先问一个物体。MiniCPM 回答时，指向第二个物体并说明你指的是哪个。留意它的描述是否切换，或是否停下来等你继续。服务指南列出了[其他 GPU 布局](https://github.com/vllm-project/vllm-omni/blob/21f420241e39a9497daef941172bc989a2d6d035/examples/online_serving/minicpmo/README.md?plain=1#L38-L43)并说明如何[选择参考音色](https://github.com/vllm-project/vllm-omni/blob/21f420241e39a9497daef941172bc989a2d6d035/examples/online_serving/minicpmo/README.md#shared-realtime-ui-implementation)。

### Qwen3-Omni：用 Server VAD 自动分轮

使用两块 80 GB GPU（如 H100）。Thinker 运行在 GPU 0，Talker 和 Code2Wav 共享 GPU 1。这两个阶段建议启用 MPS，本档案中默认关闭。没有 MPS 服务器时，后端可能在启动时告警并继续运行。

在后端主机上安装 ONNX Runtime，并下载 v0.34.0 按 SHA-256 校验的 Silero v6.2 文件。

```
python -m pip install onnxruntime
hf download istupakov/silero-vad-onnx silero_vad.onnx \
  --revision 8b14476858ef240c50b3884bb38cc67290c1cc70 \
  --local-dir ./silero
```

把下面的覆盖配置保存为 `qwen3_vad.yaml`，两个文件都使用绝对路径。v0.34.0 会拒绝[上游安装指南](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/examples/online_serving/realtime_web/README.md?plain=1#L138-L153)中的 V1 档案，请以 `qwen3_omni_duplex_mrv2.yaml` 为基础。

```
base_config: /path/to/vllm-omni/vllm_omni/deploy/qwen3_omni_duplex_mrv2.yaml
duplex_session:
  server_vad_model_path: /path/to/silero/silero_vad.onnx
  model_custom_options:
    history_policy: recent
```

`recent` 裁剪较早轮次而不做摘要。默认的 `full_history` 在第五个语音轮次上可能超出该档案的四路音频输入上限。

启动后端：

```
vllm serve Qwen/Qwen3-Omni-30B-A3B-Instruct --omni \
  --deploy-config qwen3_vad.yaml --port 8091
```

就绪后，用 Qwen 档案启动同一个 Web 客户端：

```
curl --fail http://127.0.0.1:8091/health
python -m examples.online_serving.realtime_web --profile qwen3-turn \
  --backend ws://127.0.0.1:8091 --vad --port 7863
```

打开 `http://localhost:7863`。需要视频就启用 **Camera**。先提问，停下来等回答，然后在还能听到回答时再次说话。浏览器在 `input_audio_buffer.speech_started` 时清空排队音频，服务器取消仍在进行的生成。你停顿后，Qwen 用你的纠正开始新的回答。在该档案下，播放了一半的助手回答不会为下一个提示词贡献转写文本。[被打断回答的历史](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/docs/serving/realtime_duplex_api.md#optional-history-calibration-for-interrupted-qwen3-omni-replies)

## 接下来

我们正在把上下文压缩扩展到原生双工模型、在压缩期间保留工具结果，并改进被打断后的对话历史。我们也在把投机解码扩展到各双工模型，并改进 GPU 与主机内存之间的前缀缓存复用。长上下文测试将检验模型在压缩后是否仍能回忆起较早轮次的细节。多说话人测试将测量说话人轮流、更多会话并发时的应答时序。计划中的 AURA Web 客户端 VAD 选项会在停顿后提交每个语音轮次，让说话键变为可选。

## 致谢

感谢 StormMelody、Gaohan123 和 hsliuustc0106 在首个双工运行时和 MiniCPM-o 演示上的工作。NickCao 泛化了轮次式 Realtime 处理器，LHXuuu 加入了 Server VAD。ZhengWG 为实时视频增加了增量 prefill，QianCyrus 实现了跨副本的会话放置。NolenLiang 为每个会话的输出缓冲设了上限，并处理了未完成工具调用的超时与取消。

tc-mb 把 MiniCPM-o 4.5 带到 vLLM-Omni，forty-thousand-wasps 把 Qwen3-Omni 接入双工 Realtime API。yuekaizhang 移植了 Nemotron VoiceChat 的离线推理并随后优化了其实时音频路径。sphinxkkkbc 把 PersonaPlex Talker 移植到 Model Runner V2。JoyAI 方面，wuli666 启用了流式语音输出，kunkunblueberry 增加了工具委托。

同样感谢 R2-Y 为 MiniCPM-o 4.5 增加精度与性能测试。BeatSeat 优化了其滑动 KV 窗口、输入编码器和音频解码器。y-null 把多帧 Talker 解码带到 CUDA。

## 参考文献

- [全双工服务路线图（RFC #6494）](https://github.com/vllm-project/vllm-omni/issues/6494)
- [统一全双工框架提案（RFC #7181）](https://github.com/vllm-project/vllm-omni/issues/7181)
- [双工会话运行时设计](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/docs/design/fullduplex.md)
- [Realtime 与 Duplex API 指南](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/docs/serving/realtime_duplex_api.md)
- [MiniCPM-o 4.5 执行与性能设计](https://github.com/vllm-project/vllm-omni/blob/06a28821a7f72bdb436c3df656b10f67fded0846/docs/design/minicpm_o45_mrv2_performance.md)
