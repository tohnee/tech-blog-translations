---
title: "拆解 vLLM：分离式服务实用指南"
title_en: "Taking vLLM Apart: A Practical Guide to Disaggregated Serving"
date: 2026-09-29
source: https://vllm.ai/blog/2026-09-29-disaggregated-serving-guide
crawled: 2026-12-22
translated: 2026-12-22
---

# 拆解 vLLM：分离式服务实用指南

> 原文：[Taking vLLM Apart: A Practical Guide to Disaggregated Serving](https://vllm.ai/blog/2026-09-29-disaggregated-serving-guide) · vLLM 博客

作者：Martin Hickey（IBM Research）

[#disaggregation](https://vllm.ai/blog/tags/disaggregation)

单个 `vllm serve` 进程同时做三件互相妨碍的事：处理提示词（prefill，预填充）、生成 token（decode，解码），以及围绕它们的一大堆 CPU 工作。vLLM 的分离式服务（disaggregated serving）把 LLM 推理的不同阶段分开。只要 KV 缓存能在两者之间快速移动，把预填充与解码拆开就能避免长提示词拖住其他所有请求的输出。把分词和解析移到纯 CPU 前端（`/render`、`/derender`）则把这部分工作从你的 GPU 节点上拿掉，让引擎纯粹在 token ID 层面工作。本文介绍每种拆分或分离什么时候值得用、如何在 vLLM v0.31.0 及以上版本运行，以及仍待解决的关键缺口和改进。

## 一台服务器做三件互不相干的事

启动一个普通的 `vllm serve`，你会得到一个进程，处理三种毫无共性的负载。

当几十个请求正在流式输出时，一个长提示词到达，所有这些流都会卡顿，直到它被处理完。这正是并发一上来你会看到的那种尖刺。原因在于两个几乎毫无共性的阶段共享一块 GPU。预填充一次性读入整个提示词，受算力限制，决定你的首 token 时间（TTFT）。解码则相反，它一次产出一个 token，限制它的是 GPU 从显存读取模型权重的速度，决定你的 token 间延迟（ITL）。把两者放在同一块 GPU 上，每条解码流都要等一个长预填充跑完。

第三件事则更安静、更容易被忽视：聊天模板、分词、去分词、推理解析、工具调用解析。全是纯粹的 CPU 工作，却跑在一台你为加速器付租金的机器上。

分离（disaggregation）是显而易见的应对：别让一个进程把所有事都干了。如果你想先了解 vLLM 引擎层面的图景，[Inside vLLM](https://vllm.ai/blog/2025-09-05-anatomy-of-vllm) 介绍了调度器如今如何混合预填充和解码，并有一小节讲 P/D。

## 分离的维度

vLLM 提供了多个可以拆分工作的切入点，而且它们可以组合。

**预填充与解码**作为两个实例运行。它们之间传递的是 KV 缓存：每个提示词 token 对应的注意力键和值，解码在产出任何内容之前必须先拿到它。它很大。Llama-3.1-70B（BF16）每个 token 存储 320 KiB，一个 10k token 的提示词要交给解码约 3 GB。在 400 Gb/s 线速下这大约是 65 ms——还没算任何开销，而且全部落在 TTFT 上。[KV 连接器](https://docs.vllm.ai/en/latest/features/disagg_prefill/)负责搬运，通常走 RDMA。目前上游已有十多个连接器，包括 NIXL、LMCache、Mooncake、FlexKV 和 AMD 的 MoRI-IO，外加一个把它们串联起来的 `MultiConnector`。

**前端**则完全离开 GPU 机器。`/render` 把 OpenAI 请求转成 token ID，引擎做 token 进 / token 出，`/derender` 把输出的 token ID 转回一个规范的 OpenAI 响应，其中 `content`、`reasoning` 和 `tool_calls` 已拆分好。最后这一段最近才合入，补全了整个回路。

**在 P/D 之外**，还有面向多模态的[编码器分离](https://vllm.ai/blog/2025-12-15-vllm-epd)，以及在 MoE 模型中把注意力与 FFN 拆开的 [AFD 插件](https://vllm.ai/blog/2026-07-23-vllm-afd-plugin)。两者都在模型的不同位置使用同一个思路。P/D 本身如今也覆盖了[混合 SSM 模型](https://vllm.ai/blog/2026-04-21-hybrid-ssm-disagg)，包含 Mamba 状态传输。

![vLLM 同机部署服务与四层分离式管线的对比](https://vllm.ai/blog-assets/figures/2026-09-29-disaggregated-serving-guide/pipeline.svg)

vLLM 同机部署服务与四层分离式管线的对比


*图 1. 一个进程包揽一切，对比同一条管线被切成四层。*

## 它能带来什么，代价是什么

卖点不是峰值吞吐量。在没有延迟目标的情况下，把同样的 GPU 拆成预填充池和解码池未必能每秒搬运更多 token。它买到的是**有效吞吐（goodput）**：在请求仍同时满足 TTFT 和 ITL 目标的前提下，你能持续承载的请求速率。

**可以独立调优 TTFT 和 ITL。**每一层可以用不同的并行度，按它运行的阶段来配置规模。预填充可以偏重 TP，解码可以按 batch 规模配置。任何一边的调整都不会拖累另一边。

**负载攀升时尾延迟保持低位。**只运行解码 batch 的解码实例，永远不会被一个长预填充卡住它的流。分块预填充（chunked prefill）能部分做到这一点，但合适的块大小取决于流量特征，你最终还是要反复调。

这是在一台配有两块 NVIDIA L40S GPU（48 GB，PCIe，无 NVLink）的机器上测的：Qwen2.5-7B-Instruct，约 8k token 提示词，256 输出 token，每个速率 100 个泊松到达请求，前缀缓存关闭。同机部署是一个 `vllm serve --data-parallel-size 2`，因此两套设置用的是同样两块 GPU。这并不是最强的同机基线，因为 DP rank 之间会互相拖累，负载均衡后面的两个独立副本可能略好一些。P/D 则是一个预填充实例加一个解码实例，通过 NIXL 传输，位于示例代理之后。

![不同负载（0.2 到 2 req/s）下的 p99 与中位 token 间延迟。同机部署的 p99 在 0.4 req/s 时从 23 ms 跳到 169 ms，在 2 req/s 时达到 263 ms。P/D 的 p99 保持在 25 到 52 ms 之间。](https://vllm.ai/blog-assets/figures/2026-09-29-disaggregated-serving-guide/itl-tail.svg)

不同负载（0.2 到 2 req/s）下的 p99 与中位 token 间延迟。同机部署的 p99 在 0.4 req/s 时从 23 ms 跳到 169 ms，在 2 req/s 时达到 263 ms。P/D 的 p99 保持在 25 到 52 ms 之间。


*图 2. 在 1 req/s 以内，两套设置的中位 ITL 都是 21–24 ms。在 0.4 req/s 时，同机部署的 p99 跳到 169 ms，而 P/D 保持 29 ms，且从未超过 52 ms。*

在 0.4–0.6 req/s 时两者中位数相当，而同机部署的 p99 高出约六倍。这是 8k token 的预填充落在一块同时在做解码的 GPU 上，卡住了上面所有的流直到预填充完成。P/D 则让预填充完全不碰解码 GPU。

**传输快时有效吞吐上升。**AMD 的单节点 [MoRI-IO 基准](https://vllm.ai/blog/2026-04-07-moriio-kv-connector)在单台 8-GPU MI300X 节点上以 8 req/s 跑 Qwen3-235B-A22B-FP8。100 个请求中有 73 个同时满足 1 s TTFT 和 50 ms ITL 目标，而同机服务是 100 个中 30 个。同样硬件下大约是 2.4 倍的有效吞吐。在集群规模上，[llm-d 的 P/D 指南](https://github.com/llm-d/llm-d/tree/main/guides/pd-disaggregation)报告称，16 块 H200 上跑 gpt-oss-120b，相比同样 GPU 作为聚合副本运行，平均端到端延迟降低约 59%，P95 降低 67%。

**每个首 token 都要为传输买单。**这些结果都假设 KV 缓存搬运得快：节点之间走 InfiniBand 或 RoCE 上的 RDMA，单节点内走 NVLink 或 GPU 点对点。我们的测试机两者都没有。这对 L40S 无法做点对点拷贝（`nvidia-smi topo -p2p r` 报告 `NS`），每个 8k 提示词约 470 MB 的 KV 缓存（Qwen2.5-7B 为每 token 56 KiB）要约 1.3 s 才能到达解码端。在 0.2 req/s 下，P/D 的中位 TTFT 是 2.2 s，同机部署是 0.7 s，因此尽管它的 ITL 尾部保持平稳，它在所有速率上都错过了 2 s 的 TTFT 目标。仅带宽解释不了 1.3 s。即便经过主机内存中转，PCIe 4.0 也应该在几十毫秒内搬完。大头是拷贝周围的开销，包括解码只在自己的前向步骤之间轮询时才会注意到一次传输已经完成。

所以，在做任何其他基准测试之前，先检查传输。在单机上，`nvidia-smi topo -p2p r` 在你的预填充和解码 GPU 之间应显示 `OK`。然后一次一个地发几个长提示词，读解码端的 `KV Transfer metrics` 行。如果 `Avg xfer time` 是几百毫秒，先把它修好。

**CPU 层很便宜。**一旦分词和解析移出 GPU 机器，你就可以按 CPU 负载来扩缩它们，而不是买加速器时间来跑分词器。长提示词、多模态预处理、推理或工具解析，正是 render 层做实事的地方，而这些都不需要 GPU。在同一台机器上，为 Qwen2.5-7B 对一个 9k token 的聊天提示词做模板和分词约花费 15 ms CPU。一个默认设置的 render 服务器用刚过一核的算力就达到了 73 req/s 的上限。在同机部署尾部崩溃的 0.4 req/s 处，渲染占不到一核的 1%。

**代价是：**你现在要运维三到四个服务而不是一个，而 KV 传输是一种新的故障模式。对很多部署来说，同机部署仍然是正确答案。

| 你的情况 | 建议 |
| --- | --- |
| 生产负载下 ITL p99 达不到 SLO | 做分离。这是主要用例。 |
| 高并发下的长提示词 | 做分离，前提是 KV 传输够快。预填充干扰在这里最严重。 |
| 上下文不断增长的聊天或智能体循环 | 做分离，并使用双向传输（见下文）。搭配 KV 卸载（offloading）或共享 KV 缓存，如 LMCache 或 Mooncake。 |
| 模板、分词或解析出现在 GPU 节点的 CPU profile 里 | 拆出 render 层。 |
| TTFT 是紧约束 | 保持同机部署，或先测量。传输落在每个首 token 上。 |
| KV 传输慢（检查解码端的 `KV Transfer metrics`） | 修好它，或保持同机部署。它落在 TTFT 上并封顶吞吐量。也检查一下网络结构，因为配置不当的网络通常也会拖慢集合通信。 |
| 低流量、突发流量或对延迟不敏感的流量 | 保持同机部署。 |

## 运行预填充/解码

以下内容均假设 vLLM v0.31.0 或更高版本。示例使用 Qwen3-0.6B，因为它加载快。用来检查接线没问题，但它太小，体现不出 P/D 的收益，所以请用更大的模型做基准测试（见[从哪里开始](#从哪里开始)）。

三个进程：预填充器（prefiller）、解码器（decoder）、代理（proxy）。

```
# Prefiller on GPU 0
CUDA_VISIBLE_DEVICES=0 UCX_NET_DEVICES=all VLLM_NIXL_SIDE_CHANNEL_PORT=5600 \
vllm serve Qwen/Qwen3-0.6B --port 8100 \
  --kv-transfer-config '{"kv_connector":"NixlConnector","kv_role":"kv_producer"}'

# Decoder on GPU 1
CUDA_VISIBLE_DEVICES=1 UCX_NET_DEVICES=all VLLM_NIXL_SIDE_CHANNEL_PORT=5601 \
vllm serve Qwen/Qwen3-0.6B --port 8200 \
  --kv-transfer-config '{"kv_connector":"NixlConnector","kv_role":"kv_consumer"}'

# Proxy
python tests/v1/kv_connector/nixl_integration/toy_proxy_server.py --port 8192 \
  --prefiller-hosts localhost --prefiller-ports 8100 \
  --decoder-hosts localhost --decoder-ports 8200
```

代理负责把它们串起来。对每个请求，它先调用预填充，带 `max_tokens=1` 和 `kv_transfer_params: {"do_remote_decode": true}`。预填充计算 KV 缓存，持有这些块，并返回指向它们的 `kv_transfer_params`。然后代理把原始请求附上这些参数转发给解码，解码在生成之前先通过 NIXL 拉取这些块。

把客户端指向 8192，它看上去就像任何其他 OpenAI 端点。`tests/` 里的这个代理是一个示例，开发够用，生产不行。生产环境请看 llm-d 或 Dynamo。

有三个设置值得早知道。`VLLM_NIXL_SIDE_CHANNEL_PORT` 在一台主机上每个 worker 必须唯一。`kv_lease_duration`（在 `kv_connector_extra_config` 中设置，默认 30s）控制预填充器持有块、等待解码器取走的时间。在负载下，这就是你要调的那个超时。而 `kv_load_failure_policy` 决定传输失败时会发生什么：默认的 `fail` 让请求报错，`recompute` 则让解码自己重算缺失的 KV。更慢，但请求能活下来。

如果你在 P/D 上跑 `/v1/chat/completions`，有一个容易到手的好处：预填充阶段已经对提示词分好词了，解码阶段不必再做一遍。在预填充上请求 `return_token_ids`，然后通过 `kv_transfer_params` 把 ID 交给解码。这与代理做的两步调用相同，token ID 是唯一新增的部分：

```
from openai import OpenAI

MODEL = "Qwen/Qwen3-0.6B"
messages = [{"role": "user", "content": "What is 17 * 23?"}]

prefill_client = OpenAI(base_url="http://localhost:8100/v1", api_key="EMPTY")
decode_client = OpenAI(base_url="http://localhost:8200/v1", api_key="EMPTY")

prefill = prefill_client.chat.completions.create(model=MODEL, messages=messages, max_tokens=1,
    extra_body={"return_token_ids": True, "kv_transfer_params": {"do_remote_decode": True}})

# prefill's kv_transfer_params point decode at its blocks; add the token IDs on top
decode = decode_client.chat.completions.create(model=MODEL, messages=messages, stream=True,
    extra_body={"kv_transfer_params": {**prefill.kv_transfer_params,
                                       "prompt_token_ids": prefill.prompt_token_ids}})
```

跑通之后，容量规划才是难点。[Qwen3.8-2.4T PD 一文](https://vllm.ai/blog/2026-09-21-qwen38-pd-serving)从 KV 缓存容量出发，完整讲解了如何选择预填充和解码拓扑。

## 多轮：别再重算整个对话

标准 P/D 只单向移动缓存，这对聊天和智能体循环很浪费。第二轮时，解码端还持有它刚生成的回答的 KV，但预填充端从未算过它，于是预填充要重算一遍。在两个实例上都设置 `bidirectional_kv_xfer` 后，预填充改为从解码端把这些块拉回来，只计算新 token。一个代理跟踪哪些块属于哪个会话，以客户端发来的 `conversation_id` 为键。[双向 KV 传输一文](https://vllm.ai/blog/2026-10-12-bidirectional-kvxfer-multiturn-agentic-workload)深入介绍了设置、调优和基准测试。

对推理模型有一个警告。解码端的块包含它生成的思考轨迹。如果下一轮的提示词把它们丢掉——Qwen3 的聊天模板就会自行这样做——预填充的提示词就不再与解码端的块对齐，你会得到错误的输出，而不只是变慢。目前 vLLM 中没有任何机制捕获这种错配（[#43094](https://github.com/vllm-project/vllm/issues/43094)），所以开启之前先检查你的聊天模板。

## 运行无 GPU 前端

把 CPU 工作从 GPU 机器上拿掉只是一部分。一旦引擎变成 token ID 进、token ID 出，它就不再需要聊天模板和那些解析器，而调用方得以看到并使用这些 token ID。路由器可以先渲染请求，再依据真实提示词 token 的前缀缓存命中来选择副本，而不是靠文本去猜。RL 和评测管线拿到模型实际看到和产出的确切 ID，这很重要，因为解码后的文本重新分词并不总是得到同样的结果。

多模态预处理也跟着迁移。图像解码和模型的 processor 跑在 render 层，配合[编码器分离](https://vllm.ai/blog/2025-12-15-vllm-epd)，render 把处理好的张量发给编码器，只把元数据发给预填充。处理后的载荷可能比源图像大得多，所以要为它调整请求大小限制。

两个服务器：一个没有 GPU 的 render 层，和一个只讲 token 的引擎。解析器放在 render 服务器上，因为 derender 就在那里运行它们。

```
vllm launch render Qwen/Qwen3-0.6B --port 8100 \
  --reasoning-parser qwen3 --enable-auto-tool-choice --tool-call-parser hermes
vllm serve Qwen/Qwen3-0.6B --tokens-only --port 8200
```

这两种模式始终暴露它们的扩展（scale-out）端点。在普通 `vllm serve` 上它们默认关闭。如果你想在一个同时接收普通 OpenAI 流量的服务器上开 `/render`、`/derender` 或 `/inference/v1/generate`，加上 `--enable-scale-out`。

然后就是三跳——render、generate、derender：

```
import httpx

MODEL = "Qwen/Qwen3-0.6B"
RENDER = "http://localhost:8100"  # vllm launch render
ENGINE = "http://localhost:8200"  # vllm serve --tokens-only

chat_request = {
    "model": MODEL,
    "messages": [{"role": "user", "content": "What is 17 * 23?"}],
    "max_tokens": 2048,
}

with httpx.Client(timeout=60.0) as client:
    # 1. request -> token IDs (no GPU)
    generate_request = client.post(f"{RENDER}/v1/chat/completions/render", json=chat_request).json()

    # 2. token IDs -> token IDs (GPU)
    generate_response = client.post(f"{ENGINE}/inference/v1/generate", json=generate_request).json()

    # 3. token IDs -> ChatCompletionResponse (no GPU)
    response = client.post(f"{RENDER}/v1/chat/completions/derender", json={
        "model": MODEL,
        "generate_response": generate_response,
        "prompt_tokens": len(generate_request["token_ids"]),
        "chat_request": chat_request,
    }).json()

message = response["choices"][0]["message"]
print(message["reasoning"], message["content"], sep="\n---\n")
```

把 `chat_request` 传回 derender 步骤。解析器需要原始上下文（tools、`tool_choice`、`include_reasoning`）才能产出与普通 `vllm serve` 相同的 `content` / `reasoning` / `tool_calls` 拆分。在配置了解析器的模型上，漏掉它会得到一个 400，而不是静默回退、把 `<tool_call>` 标记泄漏进 `content`。

### 流式

两个端点也都接受 `stream: true`。`/render` 在它返回的请求上保留 `stream`，所以 generate 也会流式输出，而每个 generate 分块各自经过 derender。继续上面的例子：

```
import json

chat_request = {**chat_request, "stream": True}

with httpx.Client(timeout=60.0) as client:
    generate_request = client.post(f"{RENDER}/v1/chat/completions/render", json=chat_request).json()
    prompt_token_ids = generate_request["token_ids"]

    stream_state = None  # one per choice index if n > 1
    with client.stream("POST", f"{ENGINE}/inference/v1/generate", json=generate_request) as stream:
        for line in stream.iter_lines():
            if not line.startswith("data: ") or line == "data: [DONE]":
                continue
            derendered = client.post(f"{RENDER}/v1/chat/completions/derender", json={
                "stream": True,
                "model": MODEL,
                "generate_chunk": json.loads(line[len("data: "):]),
                "stream_state": stream_state,
                "prompt_tokens": len(prompt_token_ids),
                "prompt_token_ids": prompt_token_ids,
                "chat_request": chat_request,
            }).json()
            stream_state = derendered["stream_state"]
            for choice in derendered["chunk"]["choices"]:
                print(choice["delta"].get("content") or "", end="", flush=True)
```

第一次调用把 `stream_state` 发成 `null`，之后回传上一次响应给你的任何值。`chat_request` 和 `prompt_token_ids` 要随每个分块发送，因为服务器不在调用之间保存任何状态。也正因为如此，任何 render 副本都能处理任何分块。一旦涉及解析器，开销也来自这里（见[还有哪些待办](#还有哪些待办)）。

### 部署 render 层

render 层不持有任何 per-request 状态，即使在流式模式下也是如此，所以它可以像任何无状态 Web 服务一样扩展。把副本放在普通的负载均衡器后面，按 CPU 独立于 GPU 池来扩缩。

保持配置同步。Render、derender 和引擎必须在模型、分词器、聊天模板和解析器标志（`--chat-template`、`--default-chat-template-kwargs`、`--reasoning-parser`、`--tool-call-parser`、`--enable-auto-tool-choice`）上一致。不一致不会报错，你只会得到与 `vllm serve` 不同的 `content` / `reasoning` / `tool_calls` 拆分。

然后给线程池定容。模板、分词、多模态预处理和流式解析器重放都跑在 renderer 的 worker 上，由 `--renderer-num-workers` 控制，默认为 **1**。普通渲染很便宜（上面那个 9k token 的提示词约 15 ms CPU）。让带解析器的推理或工具调用模型流式输出则贵得多，所以要按你的并发解析流数量提高 worker 数或增加副本。

## 把两种拆分合到一起

图 1 同时展示了两种拆分：四层，但只有三个服务器，因为一个 `vllm launch render` 服务器同时处理 `/render` 和 `/derender`。目前上游还没有东西替你驱动这四跳，但这些部件可以组合，因为 `/inference/v1/generate` 与 `/v1/chat/completions` 一样接受 `kv_transfer_params`。

```
# Render and derender, no GPU
vllm launch render Qwen/Qwen3-0.6B --port 8000 \
  --reasoning-parser qwen3 --enable-auto-tool-choice --tool-call-parser hermes

# Prefill on GPU 0
CUDA_VISIBLE_DEVICES=0 UCX_NET_DEVICES=all VLLM_NIXL_SIDE_CHANNEL_PORT=5600 \
vllm serve Qwen/Qwen3-0.6B --tokens-only --port 8100 \
  --kv-transfer-config '{"kv_connector":"NixlConnector","kv_role":"kv_producer"}'

# Decode on GPU 1
CUDA_VISIBLE_DEVICES=1 UCX_NET_DEVICES=all VLLM_NIXL_SIDE_CHANNEL_PORT=5601 \
vllm serve Qwen/Qwen3-0.6B --tokens-only --port 8200 \
  --kv-transfer-config '{"kv_connector":"NixlConnector","kv_role":"kv_consumer"}'
```

然后你的代码扮演 render 和 derender 之间的代理角色：

```
import httpx

MODEL = "Qwen/Qwen3-0.6B"
RENDER, PREFILL, DECODE = "http://localhost:8000", "http://localhost:8100", "http://localhost:8200"

chat_request = {
    "model": MODEL,
    "messages": [{"role": "user", "content": "What is 17 * 23?"}],
    "max_tokens": 2048,
}

with httpx.Client(timeout=60.0) as client:
    # 1. Render: request -> token IDs (no GPU)
    generate_request = client.post(f"{RENDER}/v1/chat/completions/render", json=chat_request).json()

    # 2. Prefill: compute the KV cache, generate one token, hold the blocks
    prefill_response = client.post(f"{PREFILL}/inference/v1/generate", json={
        **generate_request,
        "sampling_params": {**generate_request["sampling_params"], "max_tokens": 1},
        "kv_transfer_params": {"do_remote_decode": True},
    }).json()

    # 3. Decode: pull prefill's blocks over NIXL, then generate
    generate_response = client.post(f"{DECODE}/inference/v1/generate", json={
        **generate_request,
        "kv_transfer_params": prefill_response["kv_transfer_params"],
    }).json()

    # 4. Derender: token IDs -> ChatCompletionResponse (no GPU)
    response = client.post(f"{RENDER}/v1/chat/completions/derender", json={
        "model": MODEL,
        "generate_response": generate_response,
        "prompt_tokens": len(generate_request["token_ids"]),
        "chat_request": chat_request,
    }).json()

message = response["choices"][0]["message"]
print(message["reasoning"], message["content"], sep="\n---\n")
```

第 2 步与代理用的是同一个技巧：单 token 预算加 `do_remote_decode`，让预填充计算 KV 缓存并持有这些块。第 3 步把预填充返回的、指向这些块的 `kv_transfer_params` 交给解码。示例代理只处理 `/v1/completions` 和 `/v1/chat/completions`，所以生产环境里这段编排要你自己写。这也是 llm-d 和 Dynamo 的职责，renderer 文档把它们列为预期的调用方。

## 谁在实际运行它

[llm-d](https://llm-d.ai/) 使用 vLLM 原生的远程预填充/解码和 NIXL KV 传输能力。llm-d 的路由器和 EPP 调度器选择预填充/解码端点，并编排两者之间的 KV 缓存交接。[NVIDIA Dynamo](https://github.com/ai-dynamo/dynamo) 在 Kubernetes 上以聚合或分离模式运行 vLLM，自带路由器和规划器。[KServe](https://kserve.github.io/website/) 通过构建于 llm-d 之上的 `LLMInferenceService` 暴露它。

[vLLM production stack](https://github.com/vllm-project/production-stack) 通过 Helm 提供分离式预填充，[AIBrix](https://github.com/vllm-project/aibrix) 覆盖控制面。连接器方面，Moonshot 的 [Mooncake](https://vllm.ai/blog/2026-05-06-mooncake-store)、LMCache 和 AMD 的 MoRI-IO 都已在上游。而且由于解码位于连接器之后，它甚至不必是 vLLM：[TileRT](https://vllm.ai/blog/2026-07-14-vllm-tilert-pd) 就把原版 vLLM 预填充与它自家延迟优化的解码引擎配对。

## 还有哪些待办？

带解析器的流式 derender 很贵。推理和工具解析器持有无法序列化的状态，所以每个分块都要重建一个全新的解析器并把 token 历史重放一遍。传输是每分块 O(n)，重放是每分块 O(n) 次解析调用，而 `parse_delta` 本身对 Hermes、DeepSeek-R1 这类解析器还会重扫累积文本。在长生成上这是 O(n³) 的字符工作量。一项针对数千 token 推理输出的基准测得，在匹配负载下 CPU 约为进程内处理的 9 倍，E2E p50 增加 15%。缓存层已排期（[#57571](https://github.com/vllm-project/vllm/issues/57571)）。在它落地之前，只留一个 worker 的 render 层会在并发解析流下饱和，所以要按上文所述定容。

长提示词主导传输量。解析器路径在每个分块上都完整重发 `prompt_token_ids`。一个 100k token 提示词加 1k token 输出，意味着提示词占每个请求体的约 99%。不带解析器的普通去分词没有这个问题。

一些小的正确性缺口正在解决。批量 derender 在解析出工具调用时不总是返回 `finish_reason: "tool_calls"`（修复待合入 [#47931](https://github.com/vllm-project/vllm/pull/47931)），而且它会自己生成工具调用 ID，而不是保留解析器的。Logprobs 从免分词器引擎返回的是 `"token_id:N"` 占位字符串，能用但不理想。[#57574](https://github.com/vllm-project/vllm/issues/57574) 提议返回真正的整数 token ID。

一个设计问题仍悬而未决。[#56851](https://github.com/vllm-project/vllm/issues/56851) 在问 `/inference/v1/generate` 是否应该直接返回文本或 derender 后的输出，为不需要第三跳的调用方跳过它。

总括性 RFC 有 [#42729](https://github.com/vllm-project/vllm/issues/42729)（去分词批处理）、[#47161](https://github.com/vllm-project/vllm/issues/47161)（去分词流式）、[#22817](https://github.com/vllm-project/vllm/issues/22817)（token 进、token 出）和 [#34407](https://github.com/vllm-project/vllm/issues/34407)（分离式前端）。欢迎在 RFC 上发表意见，告诉我们你的想法。

## 从哪里开始

如果你有两块 GPU，用 7B 级模型跑上面的 NIXL 示例。Qwen3-0.6B 预填充太快，几乎不打扰解码，P/D 没什么可修的。如上所述，先检查传输。然后在同一对 GPU 上，分别对 8192 上的代理和一个同机 `vllm serve --data-parallel-size 2` 跑同一个基准，比较 p99 ITL、TTFT 和有效吞吐。逐步调高 `--request-rate`，直到同机服务器的 p99 ITL 崩掉。在测试机的 8k 提示词下，那是 0.4 req/s。如果你跨速率复用 `--seed`，每个服务器都要加 `--no-enable-prefix-caching` 启动。否则后面的速率会重放服务器已缓存的提示词，而缓存命中恰好掩盖了你要测的预填充干扰。

```
vllm bench serve --model Qwen/Qwen2.5-7B-Instruct --port 8192 \
  --dataset-name random --random-input-len 8192 --random-output-len 256 --ignore-eos \
  --request-rate 0.4 --num-prompts 100 \
  --percentile-metrics ttft,tpot,itl --metric-percentiles 50,99 \
  --goodput ttft:2000 tpot:30
```

在做聊天或智能体服务？打开 `bidirectional_kv_xfer`，然后测量第五轮的 TTFT，而不是第一轮。

如果你已经在 Kubernetes 上，从 llm-d 或 Dynamo 起步，别自己造代理。如果你在通过流式 derender 跑推理或工具调用模型，先给 render 层做基准测试再定容——那是最可能让你意外的部分。

文档：[分离式预填充](https://docs.vllm.ai/en/latest/features/disagg_prefill/)、[NixlConnector](https://docs.vllm.ai/en/latest/features/nixl_connector_usage/)、[renderer](https://docs.vllm.ai/en/latest/serving/online_serving/renderer/)、[derenderer](https://docs.vllm.ai/en/latest/serving/online_serving/derenderer/)。

## 致谢

感谢 @aoshen02、Bongwoo Bak、Chauncey、Guan-Ming Chiu、Hyunkyun Moon、Konstantin Dunas、Maroon Ayoub、Nick Hill、Nicolò Lucchesi、Nithin Chalapathi、Robert Shaw、Sagi Ahrac、Seiji Eicher、@snadampal、Will Eaton、Yuqi Wang、Yuge Zhang，以及 vLLM 社区中帮助交付分离式服务的其他人。
