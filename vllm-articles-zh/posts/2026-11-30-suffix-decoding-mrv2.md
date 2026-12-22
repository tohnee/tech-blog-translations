---
title: "GPU 上的后缀解码：vLLM Model Runner V2 中免起草模型的投机"
title_en: "Suffix Decoding on the GPU: Draft-Model-Free Speculation in vLLM's Model Runner V2"
date: 2026-11-30
source: https://vllm.ai/blog/2026-11-30-suffix-decoding-mrv2
crawled: 2026-12-22
translated: 2026-12-22
---

# GPU 上的后缀解码：vLLM Model Runner V2 中免起草模型的投机

> 原文：[Suffix Decoding on the GPU: Draft-Model-Free Speculation in vLLM's Model Runner V2](https://vllm.ai/blog/2026-11-30-suffix-decoding-mrv2) · vLLM 博客

作者：Nishant Revur

[#speculative-decoding](https://vllm.ai/blog/tags/speculative-decoding)[#performance](https://vllm.ai/blog/tags/performance)

vLLM v0.34.0 带来了后缀解码（suffix decoding）的新实现：一个完全运行在 Model Runner V2（MRV2）之内 GPU 上的投机器（speculator），与异步调度协同工作，且不再依赖 Arctic Inference 包。配合自适应验证，它在我们测过的每个并发度上都胜过旧实现：在同一注意力后端上，64 并发以内的离线吞吐快 1.05–1.22×，128–256 并发快 1.19–1.33×。在高负载下它仍比不开投机更快，而旧实现此时已落到了不开投机之后。

本文解释它的工作原理、我们做出的取舍、它的性能表现，以及如何使用。

## 一段话讲完后缀解码

投机解码会提前提出若干 token，让目标模型在一次前向中验证它们。大多数投机器需要一个起草模型（draft model），而 [SuffixDecoding](https://arxiv.org/abs/2411.04975) 不需要：它会寻找模型刚产出的文本此前出现过的最长位置——既在请求自身的提示词与输出里，也在更早请求的响应里——并提出其后继内容，按每个后续 token 在各处匹配中出现的频率选出延续。这种做法很便宜，而且在输出重复的场景非常有效：智能体循环、代码编辑、RL rollout、结构化 JSON、模板化报告。该技术由 SuffixDecoding 作者和 Snowflake 的 [Arctic Inference](https://github.com/snowflakedb/ArcticInference) 引入，后者的 CPU 后缀树一直驱动着 vLLM 的 `method="suffix"`，直到现在。

## 为什么要新实现

vLLM 先前的后缀解码每一步都为每个请求调用 CPU 上的 Arctic Inference 后缀树。这要求每步把最新采样的 token 取到主机，因此它只能在 V1 模型运行器上、关掉异步调度运行。MRV2 让 CPU 调度与 GPU 执行重叠，在解码循环里从不等待 GPU，因此主机侧的起草器不再合适。v0.34.0 移除 V1 后，后缀解码需要一个 GPU 原生的设计。

目标是：

- 提议路径上**不与主机同步**，异步调度得以继续工作。
- 开销不会随 batch 大小或语料大小以任何要紧的方式**增长**。
- 无需额外集合通信，每个张量并行 rank 上**状态完全一致**。
- 接受率与 CPU 后缀树**持平**。

## 架构

每个解码步，投机器为每个请求从两个来源各产出一组恰好 `num_speculative_tokens`（k）个起草 token，并保留更好的那个。

**1. 请求自身的历史。**一个 Triton 内核找出请求 token 中先前在其提示词或输出里出现过的最长后缀（最多 `suffix_decoding_max_tree_depth`（24）个 token，优先取最新出现），并起草其后继。它使用与 vLLM `ngram_gpu` 投机器相同的分块布局：每个位置块计算自己的最佳匹配，结果打包成每块一个整数再归约。

**2. 已完成响应的语料。**请求结束时，其响应（外加提示词的最后三个 token，以便响应开头的 token 也能被起草）被追加到一个 GPU token 环形缓冲区（`suffix_decoding_corpus_tokens`，默认 1M token）。最旧的响应最先被覆盖。每个位置都被索引在两张哈希表中，分别以其前 2 个和前 4 个 token 为键。每个桶有 8 个槽位，对应最近的 8 个文档（槽位 = 文档号 mod 8），每个槽位通过对 `(document << 32 | position)` 做 `atomic_max` 保留最新出现位置。

**3. 查找、验证、回溯扩展。**对一个请求，投机器对其最后 2 个和最后 4 个 token 做哈希，最多得到 16 个候选位置。索引只是入口。每个候选都与请求的历史反向比对，得到真实匹配长度，因此哈希冲突和已被覆盖文档的条目会直接出局，而不会产出错误的起草。

**4. 频率投票。**与 SuffixDecoding 一样，对候选中每个不同的匹配长度 L，匹配至少 L 个 token 的候选逐 token 对延续内容投票。每一步取出现频率最高的下一个 token（平票时取最新候选），一条链的得分是其各 token 得票份额之和。得分最高的链获胜，完全平分时取更长匹配者（得分按整数分数比较）。随后语料起草与自身历史起草竞争，匹配更长者胜。

```
Request history:  ... "report" "the" "camera" "at" "the" "north" "gate"
                                          └──── last 4 ────┘
                                                       └─ last 2 ┘

1) LOOK UP          hash(last 4), hash(last 2) -> buckets, 8 slots each
2) EXTEND BACKWARDS each candidate against the request (up to 24 tokens):
   request:   report the camera at the north gate
   corpus:    log:   the camera at the north gate     -> match length 6
   stale or colliding candidate -> length 0, dropped
3) VOTE + DRAFT     candidates matching >= L tokens vote on the next k tokens
4) COMPARE          with the longest match in the request's own history;
                    the longer match wins, empty slots get the last token

```

**5. 定宽起草。**起草总是 k 个 token。没有匹配的槽位用最后采样的 token 填充，因此形状对 CUDA graph 和异步调度保持静态。不过验证填充槽位要花算力，这就轮到自适应验证出场。

**6. 自适应验证。**开启 `enable_adaptive_verification` 后，投机器为每个起草槽位报告一个置信度。它根据目标模型实际接受的情况在线学习，按起草来源（自身历史或语料）、匹配长度分桶和位置区分，使用带拉普拉斯平滑的整数计数器，每 1,024 步减半。vLLM 的自适应验证再按 batch 决定，在当前 batch 大小的验证成本下，多少个槽位值得验证。低并发时几乎全部验证；负载高时裁掉长尾。

**7. 摄入。**已完成的请求在其槽位释放前运行的钩子中被摄入（被抢占的请求跳过）。每个（文档，块）对应一个 GPU 程序，写入 token 和索引条目。每个程序重放这一批的放置方式以找到自己的偏移，并跳过同批中更晚文档将覆盖的位置。因此每个位置恰好由一个程序写入，即使一批超过环形缓冲区大小，结果也精确且与顺序无关。默认语料大小下，一批 256 个完成的 4,096-token 响应耗时 0.57 ms。语料还会在 MRV2 启动内核预热后重置，预热请求不会留在其中。

**8. 无需集合通信的张量并行。**每个 rank 按排序后的 id 顺序摄入完成的请求，索引插入是与顺序无关的 `atomic_max` 操作，自适应验证统计是整数计数器。因此每个 TP rank 无需通信就持有一致的语料并产出一致的起草。

这一切都驻留在设备上。提议一份起草只是几次 Triton 内核启动，不读取主机：1–256 个请求的 batch 耗时 11–34 µs GPU 时间，语料 1M 和 4M token 时相同。按引擎今天的运行方式（起草器未用 CUDA graph），4K 上下文下约每步 90 µs（主要是启动开销），128K 上下文、32 个请求下为 240 µs。

## 设计取舍

**用哈希索引而非后缀树或后缀数组。**精确结构能找到所有匹配，但在 GPU 上需要重建、纪元或 CPU 协调，而暴力扫描的成本与 batch × 语料成正比。哈希索引的每请求成本固定，且无需重建。为度量它的损失，我们以 1M token 语料和 k=8、每波 64 个请求，回放了 21,299 个贪心 Qwen2.5-1.5B 请求（5.1M 输出 token；聊天、指令、GSM8K、Spec-Bench、代码编辑、改写和模板化 JSON）：

| 起草器 | 每步平均 token 数 |
| --- | --- |
| 仅自身历史 | 1.651 |
| **本实现** | **1.937** |
| 精确语料搜索 + 相同投票（上界） | 1.956 |
| Arctic Inference，k=8 | 1.923 |
| Arctic Inference，k=24 | 1.948 |

与精确搜索相比，索引损失约 1% 的接受率，且接受率与 Arctic 持平。在全部 1,280 个抽样起草上，内核与该回放一致。

**只索引已完成的响应。**Arctic 还会索引仍在生成中的响应，这在许多并发请求产出几乎相同输出时（例如对一批图像做模板化报告）有帮助。在 GPU 上索引生成中的响应是可能的后续工作。

**定宽起草。**总是提出 k 个 token 使起草器简单且对 graph 友好，也让自适应验证在高负载下不可或缺：没有它，从约 32 并发起，验证所有槽位就会损失吞吐（见下）。

**自适应验证需要有能力的注意力后端。**它要在 CUDA graph 中重放变长解码 batch。Hopper 上 FlashAttention 3 支持这一点；更早的 GPU 上 vLLM 的 FlashAttention 2 后端不支持，请使用 `TRITON_ATTN`。

**内存。**默认配置下语料加索引占 36 MB（4 MB 环形缓冲加 32 MB 索引）。后缀解码还在 GPU 上保留每个请求的 token 历史（`max_num_seqs × max_model_len × 4` 字节，如 256 × 32K 为 32 MiB）。

**一份共享语料。**与 Arctic 的全局树一样，语料保存所有请求的响应，不区分 `cache_salt` 或 LoRA 适配器。起草永远不会改变输出分布，但被接受多少会体现在解码速度上。在请求之间不应相互影响的场合，设置 `suffix_decoding_corpus_tokens: 0`。

**设定种子的采样不可复现。**起草依赖更早的请求，而开启自适应验证后，被验证的槽位数又取决于 batch，因此固定 `seed` 的请求在不同运行中可能产生不同样本。要可复现的种子采样，请设 `suffix_decoding_corpus_tokens: 0` 并关闭自适应验证。

## 性能

我们对比了发布的 wheel：vLLM v0.34.0 对 v0.33.0——最后一个 `method="suffix"` 使用 Arctic Inference 的版本（V1 运行器，异步调度关闭）。

- **硬件与模型：**NVIDIA L4 GPU，每次运行一块；Qwen2.5-7B-Instruct 和 Qwen2.5-1.5B-Instruct，bf16。
- **解码：**贪心，最多 256 个输出 token，提示词来自聊天、指令、数学、代码编辑和模板化 JSON 请求的固定混合。
- **配置：**各实现取默认值（Arctic k=24，v0.34.0 k=8）。我们另外跑了 Arctic k=8 并报告较好结果。自适应验证的运行使用 `TRITON_ATTN`。
- **比值**均相对同一版本、同一注意力后端下不开投机。每个点是一次运行。

![相对不开投机的吞吐，v0.34.0 后缀解码 vs v0.33.0 Arctic Inference](https://vllm.ai/blog-assets/figures/2026-11-suffix-decoding/throughput-speedup.png)

相对不开投机的吞吐，v0.34.0 后缀解码 vs v0.33.0 Arctic Inference

离线吞吐（`LLM.generate`，并发 = `max_num_seqs`），输出 token/s：

| Qwen2.5-7B | 1 | 8 | 32 | 64 |
| --- | --- | --- | --- | --- |
| v0.33.0 无投机 | 17.6 | 120.2 | 399.1 | 684.0 |
| v0.33.0 Arctic（k=24、k=8 取优） | 23.8 | 154.9 | 485.9 | 719.4 |
| v0.34.0 suffix，默认 | **25.2** | 154.3 | 326.1 | 390.8 |
| v0.34.0 suffix + 自适应验证 | 24.6 | **175.6** | **510.8** | **806.8** |

| Qwen2.5-1.5B | 1 | 8 | 32 | 64 | 128 | 256 |
| --- | --- | --- | --- | --- | --- | --- |
| v0.33.0 无投机 | 74.3 | 512.3 | 1,619 | 2,666 | 3,707 | 4,181 |
| v0.33.0 Arctic（k=24、k=8 取优） | 106.5 | 704.6 | 1,933 | 2,689 | 3,336 | 3,502 |
| v0.34.0 suffix，默认 | **127.2** | 794.0 | 1,585 | 1,793 | 2,131 | 2,100 |
| v0.34.0 suffix + 自适应验证 | 120.9 | **819.3** | **2,217** | **3,288** | **4,271** | **5,104** |

- **对比旧实现：**7B 在 1–64 并发分别快 1.06×、1.13×、1.05× 和 1.12×；1.5B 在 1–64 并发快 1.15–1.22×。
- **128–256 并发的后端效应（1.5B）：**仅 `TRITON_ATTN` 就比 FlashAttention 2 快 1.09–1.19×。在同一 Triton 后端上，Arctic 最好成绩为 3,604 和 3,844 tok/s，因此新实现分别快 1.19× 和 1.33×。
- **高负载下对比不开投机：**256 并发时新实现仍快 1.04×；Arctic 跌至 0.84×（Triton 上 0.77×）。
- **不开启自适应验证时**，每步验证全部 8 个槽位只在单请求时最优，从约 32 并发起就明显低于不开投机。

在线服务（`vllm serve` + `vllm bench serve`，Qwen2.5-7B，预热后），吞吐相对不开投机：

| 并发 | 1 | 8 | 32 | 64 |
| --- | --- | --- | --- | --- |
| v0.33.0 Arctic | 1.32× | 1.37× | 1.24× | 1.09× |
| v0.34.0 suffix，默认 | 1.49× | 1.37× | 0.84× | 0.65× |
| v0.34.0 suffix + 自适应验证 | 1.45× | 1.44× | 1.35× | 1.22× |

换算成绝对值，分别是 Arctic 吞吐的 1.10×、1.06×、1.07× 和 1.13×。单请求的每输出 token 时间从 56 ms 降到 44 ms。一个代价：单请求的首 token 时间中位数为 126 ms，不开投机为 73 ms，约一个解码步——MRV2 的其他投机解码方法同样如此。

各负载下吞吐相对不开投机（除注明外并发 32）：

| 负载 | v0.33.0 Arctic | v0.34.0 默认 | v0.34.0 + 自适应验证 |
| --- | --- | --- | --- |
| VLM：Qwen2.5-VL-3B，360 帧摄像头画面，模板化 JSON 报告与说明文字 | 1.65× | 1.36× | 1.64× |
| RL rollout：Qwen2.5-1.5B，GSM8K，n=8，temperature 1 | 1.16× | 0.92× | **1.47×** |
| 多轮对话：Qwen2.5-7B，UltraChat 历史 | 1.07× | 0.77× | **1.14×** |
| RAG 与摘要：Qwen2.5-7B，Spec-Bench | 1.13× | 0.83× | **1.16×** |
| 长上下文解码：Qwen2.5-7B，24K token 提示词，并发 3 | 1.06× | **1.15×** | 1.04× |

RL rollout 收益最大：同一提示词的八个样本正是语料能捕获的那种重复。在模板化 VLM 负载上两种实现打平（绝对值 1.02×），原因可能是 Arctic 也索引生成中的响应。

精度没有变化。GSM8K（Qwen2.5-7B，全部 1,319 题，5-shot，贪心）上每种配置都得分 82.6–83.2%。投机解码用目标模型验证起草，因此输出服从目标模型的分布。

## 如何使用

后缀解码不需要起草模型，也不需要额外的包：

```
from vllm import LLM, SamplingParams

llm = LLM(
    model="Qwen/Qwen3-8B",
    speculative_config={"method": "suffix"},  # num_speculative_tokens defaults to 8
)
outputs = llm.generate(["..."], SamplingParams(temperature=0, max_tokens=512))
```

如果服务要承载多于寥寥几个并发请求，请开启自适应验证。Hopper 之前的 GPU 上，请选择 Triton 注意力后端：

```
vllm serve Qwen/Qwen3-8B \
  --speculative-config '{"method": "suffix", "enable_adaptive_verification": true}' \
  --attention-backend TRITON_ATTN
```

选项：

| 键 | 默认值 | 作用 |
| --- | --- | --- |
| `num_speculative_tokens` | `8` | 起草长度。除非自适应验证裁剪，否则每个槽位都会被验证，因此保持适中。 |
| `enable_adaptive_verification` | `false` | 只验证物有所值的起草槽位；约 8–32 并发以上建议开启。 |
| `suffix_decoding_max_tree_depth` | `24` | 最大匹配长度（语料匹配至少为 2）。 |
| `suffix_decoding_corpus_tokens` | `1048576` | 跨请求语料的容量。`0` 表示只从每个请求自身的历史起草。 |

输出重复时后缀解码帮助最大：智能体循环、代码编辑、RL rollout、结构化或模板化输出，以及重复或相似的提示词。高并发的开放式对话，请使用自适应验证或换用其他投机器。

实现位于 [#60339](https://github.com/vllm-project/vllm/pull/60339)，用户指南见[后缀解码文档](https://docs.vllm.ai/en/latest/features/speculative_decoding/suffix/)。
