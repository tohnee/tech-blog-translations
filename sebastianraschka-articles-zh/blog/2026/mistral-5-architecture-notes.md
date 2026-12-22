---
title: "Mistral 5 架构笔记"
title_en: "Mistral 5 Architecture Notes"
date: 2026-12-18
source: https://sebastianraschka.com/blog/2026/mistral-5-architecture-notes.html
crawled: 2026-12-22
translated: 2026-12-22
---

# Mistral 5 架构笔记

> 原文：[Mistral 5 Architecture Notes](https://sebastianraschka.com/blog/2026/mistral-5-architecture-notes.html) · Sebastian Raschka

这一周又是好戏连台！就在 [DeepSeek-V4.1-Flash-1214](https://sebastianraschka.com/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash.html) 发布仅仅 3 天后，Mistral 在全新的 Mistral 5 系列里[发布了两款模型](https://mistral.ai/news/mistral-5/)：[Mistral 5 Flash（422B-A24B）](https://huggingface.co/mistralai/NemoChonk-Flash-422B-A24B-Preview)和更小的 [Mistral 5 Nano（95B-A7B）](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview)。

我已把这两款模型加进了我的 [LLM Architecture Gallery](https://sebastianraschka.com/llm-architecture-gallery/?compare=mistral-5-flash-preview-422b-a24b,mistral-5-nano-preview-95b-a7b#architecture-diff-tool)。先看大的那个。

[![Mistral 5 Flash 有 52 个解码器块，其中 40 层为 Gated DeltaProduct，12 层为稀疏多查询注意力。路由专家走一条捷径连接。](https://sebastianraschka.com/llm-architecture-gallery/images/architectures/mistral-5-flash-preview-422b-a24b.webp)](https://sebastianraschka.com/llm-architecture-gallery/images/architectures/mistral-5-flash-preview-422b-a24b.webp)

图 1. [Mistral 5 Flash Preview](https://sebastianraschka.com/llm-architecture-gallery/models/mistral-5-flash-preview-422b-a24b/)。422B 参数中，每个 token 约激活 24B。两张图中我都省略了视觉编码器和多 token 预测头。

顺便说一句，为什么模型卡列出 92 个子层，而我只画了 52 个解码器块？看图 1 的中间一列：36 个块带混合专家（MoE）层，4 个带稠密前馈层，还有 12 个干脆没有前馈层。把前馈层单独计数，就是 52 + 36 + 4 = 92。

[![Mistral 5 Nano 有 40 个解码器块。其中 28 个带捷径 Latent MoE 层，4 个带稠密前馈层，8 个没有前馈层。](https://sebastianraschka.com/llm-architecture-gallery/images/architectures/mistral-5-nano-preview-95b-a7b.webp)](https://sebastianraschka.com/llm-architecture-gallery/images/architectures/mistral-5-nano-preview-95b-a7b.webp)

图 2. 对 [Mistral 5 Nano Preview](https://sebastianraschka.com/llm-architecture-gallery/models/mistral-5-nano-preview-95b-a7b/) 做同样的算术，得到 40 + 28 + 4 = 72 个子层。这里，95B 参数中每个 token 约激活 7B。

总体来看，这两个架构让我强烈联想到 [Nemotron 3.5 Super VL](https://sebastianraschka.com/llm-architecture-gallery/models/nemotron-3-5-super-vl-120b-a12b/)。这也说得通，因为 Mistral 和 NVIDIA 的 Nemotron 团队是[一起预训练的这些模型](https://mistral.ai/news/mistral-5/)。不过有几处有趣的改动。

> Mistral 5——这些 NemoChonk——是与 NVIDIA 在 DSX AI Factory 平台上作为 Nemotron Coalition 的一部分打造的。具体来说，该模型由 Mistral 与 Nemotron 预训练团队联合预训练，并由 Mistral 完成后训练。
>
> Mistral，[*Mistral 5. Nano and Flash*](https://mistral.ai/news/mistral-5/)

第一，与 Nemotron 3.5 类似，Mistral 5 采用[混合架构](https://sebastianraschka.com/llm-architecture-gallery/hybrid-attention/)。比如，Nano 的 40 个解码器块中只有 8 个使用 softmax 注意力，其余 32 个使用线性注意力（下面细说）。

在 softmax 注意力层上，Nemotron 用的是[分组查询注意力（GQA）](https://sebastianraschka.com/llm-architecture-gallery/gqa/)，而 Mistral 用的是[多查询注意力（MQA）](https://arxiv.org/abs/1911.02150)。可以把 MQA 看作 GQA 的极端形式：所有查询头共享同一个键头和同一个值头。

此外，他们还从 [DeepSeek Sparse Attention（DSA）](https://sebastianraschka.com/llm-architecture-gallery/deepseek-sparse-attention/)那里借来了「稀疏」的部分。也就是说，对每个新 token，一个索引器最多选出 2,048 个 token 位置，并且这些位置在所有查询头之间共享。

[![多查询注意力共享一个键头和一个值头。稀疏注意力掩码在最后一行为全部 16 个查询头选中位置 1、4、6。](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/sparse-mqa.webp)](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/sparse-mqa.webp)

图 3. 为了让图保持小巧，我用 3 个位置代替 2,048 个。对第 6 个 token，Nano 的全部 16 个查询头都关注 token 1、4 和 6。当然，每个头可以给这 3 个 token 分配不同的注意力权重。

所以，如果我们把 100 万 token 的上下文窗口填满，每个查询头只关注约 0.2% 的 token。（不过，其余的键和值仍得留在 KV 缓存里，因为下一个 token 可能还需要它们。）

第二，你可能还记得 [Qwen3-Next](https://qwen.ai/blog?id=qwen3-next) 里的 [Gated DeltaNet](https://sebastianraschka.com/llms-from-scratch/ch04/08_deltanet/)。在 Nano 的另外 32 个块里，Mistral 用的是 Gated DeltaNet 的一个变体，叫 [Gated DeltaProduct](https://arxiv.org/abs/2502.10297)。（Nemotron 3.5 在这里用的是 Mamba-2。）

在 Gated DeltaNet 中，我们对每个 token 应用一次 delta 规则来更新一个固定大小的记忆矩阵。而在 Mistral 5 中，我们[连续更新同一个矩阵 3 次](https://github.com/mistral/Mistral5-NemoChonk-Preview/blob/16916ca8d880553d3fa46e40715654c1b6d2f2c3/vllm/models/mistral/mistral_large5/nvidia/gdp.py#L159-L203)，每次使用不同的键、值和更新强度，然后从矩阵中读取一次。如果把这 3 次更新写成一个方程，就得到 3 个状态转移矩阵的乘积（因此得名 DeltaProduct）。

[![Qwen3-Next 对每个 token 应用一次 delta 规则，并在输出门之前做 RMSNorm。Mistral 5 应用三次该规则，并在门之后做 RMSNorm。](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/gated-deltaproduct.webp)](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/gated-deltaproduct.webp)

图 4. 仔细看还有一个小差别：Qwen3-Next 在输出门之前做 RMSNorm，而 Mistral 5 在其后做。

第三，他们修改了 Nemotron 的 [Latent MoE](https://sebastianraschka.com/llm-architecture-gallery/latent-moe/)，加了一条捷径连接（因此得名 Shortcut Latent MoE）。与 Nemotron 一样，路由专家在更低维的空间中运算（Mistral 5 Flash 中是 1,536 维而不是 5,632 维）。

这里有意思的地方在于：路由器和路由专家[在注意力模块之前就拿到输入](https://github.com/mistral/Mistral5-NemoChonk-Preview/blob/16916ca8d880553d3fa46e40715654c1b6d2f2c3/vllm/models/mistral/mistral_large5/nvidia/model.py#L433-L444)（见图 5 中的橙色箭头）。于是，11 个激活专家中有 10 个可以与注意力模块并行运行，只有共享专家需要等待注意力的输出。

[![在 Nemotron 3 Super 中，两条专家分支都跟在 Mamba-2 或注意力之后。在 Mistral 5 Flash 中，一条捷径把块输入并行路由给 10 个选中的专家，与注意力同时进行。](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/shortcut-latent-moe.webp)](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/shortcut-latent-moe.webp)

图 5. [Nemotron 3 Super](https://sebastianraschka.com/llm-architecture-gallery/models/nemotron-3-super-120b-a12b/) 和 Mistral 5 的每个 MoE 层都有 512 个路由专家。Nemotron 为每个 token 选中 22 个，Mistral 选 10 个。共享专家则处理每一个 token。

**两款 Flash 模型相比如何？**

Mistral 5 模型刚发布，我还无法评价它们的实际表现。不过我们已经有了 [Artificial Analysis（AA）的第三方基准结果](https://artificialanalysis.ai/leaderboards/models)。

我把两款模型加进了[我上一篇笔记](https://sebastianraschka.com/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash.html)的图表。如图 6 所示，[Mistral 5 Flash](https://artificialanalysis.ai/models/mistral-5-0-flash) 和 [DeepSeek V4.1 Flash 1214](https://artificialanalysis.ai/models/deepseek-v4-1-flash) 在 Intelligence Index 上基本打平（40.38 对 40.64）。小得多的 [Mistral 5 Nano](https://artificialanalysis.ai/models/mistral-5-0-nano) 得分 35.64。

[![按发布日期排列的 Intelligence Index 得分。Mistral 5 Flash 得 40.38，DeepSeek V4.1 Flash 1214 得 40.64，Mistral 5 Nano 得 35.64。](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/intelligence-index.webp)](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/intelligence-index.webp)

图 6. [AA 的 Intelligence Index v5.0.2](https://artificialanalysis.ai/methodology/intelligence-benchmarking)，截至 2026 年 12 月 17 日。阶梯线把每个模型家族迄今的最佳得分连起来。图 6 和图 7 中，两款 Mistral 5 模型我都取最大推理努力程度设置。

不过这里有一个需要注意的地方，至少对 DeepSeek 是这样。正如我在[上一篇笔记的更新](https://sebastianraschka.com/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash.html)中提到的，AA 在 Terminal-Bench-Science 上运行 mini-swe-agent 时没有做上下文压缩。DeepSeek [约 41% 的尝试](https://x.com/ArtificialAnlys/status/2132946751778955542)耗尽了上下文，AA 把这些计为失败。如果开了压缩，这些任务里 DeepSeek 能解出多少？我们无从得知。

那么，如果分别在各自的编程 harness 里使用，两款 Flash 模型的对比如何？在 AA 的 Coding Agent Index 上，差距拉大到近 6 分。[DeepSeek Harness](https://artificialanalysis.ai/agents/coding-agents/deepseek-harness) 中的 DeepSeek V4.1 Flash 1214 得 48.99，[Mistral Vibe](https://artificialanalysis.ai/agents/coding-agents/mistral-vibe) 中的 Mistral 5 Flash 得 43.07。

[![在 Coding Agent Index 上，DeepSeek V4.1 Flash 1214 在 DeepSeek Harness 中得 48.99。Mistral 5 Flash 和 Nano 在 Mistral Vibe 中分别得 43.07 和 31.27。](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/coding-agent-index.webp)](https://sebastianraschka.com/images/blog/2026/mistral-5-architecture-notes/coding-agent-index.webp)

图 7. [AA 的 Coding Agent Index v2.1](https://artificialanalysis.ai/methodology/coding-agents-benchmarking)，截至 2026 年 12 月 17 日。Nano 在 Mistral Vibe 中得 31.27。由于 AA 相对图 6 还更换了基准集合，我们不能把更大的差距完全归因于 harness。

**我的 DGX Spark 上的 Mistral 5 Nano**

就硬件需求而言，Mistral 5 Nano 在我的 DGX Spark 上跑得轻轻松松。用 [llama.cpp](https://github.com/ggml-org/llama.cpp/pull/35025) 和[这个纯文本 GGUF 版本](https://huggingface.co/ox-ox/NemoChonk-Nano-95B-A7B-Preview-GGUF)（专家权重为 4-bit MXFP4，主干为 BF16），我拿到约 22 tokens/sec。

作为对比，我翻出了两周前[我的 Qwen4 实验](https://sebastianraschka.com/blog/2026/good-morning-qwen4.html)的数据。我跑的是同一个 4-bit 版本的 Qwen4-35B-A3B（`Q4_K_M`），分别把它 200 亿参数的 n-gram 表卸载到 Spark 的 SSD 和不卸载。开 `--lazy-mode on` 时，llama.cpp 按需加载表中的行；开 `--lazy-mode off` 时，整张表常驻内存。

| 模型 | Mistral 5 Nano95B‑A7B | Qwen44-bit, SSD | Qwen44-bit, RAM |
| --- | --- | --- | --- |
| AA Intelligence Index | [35.64](https://artificialanalysis.ai/models/mistral-5-0-nano) | [24.71](https://artificialanalysis.ai/models/qwen4-35b-a3b) | [24.71](https://artificialanalysis.ai/models/qwen4-35b-a3b) |
| 空闲基线之上的统一内存（GiB） | | | |
| --- | --- | --- | --- |
| 模型加载后 | 55.9 | 21.2 | 32.0 |
| 推理期间峰值 | 56.2 | 21.8 | 32.7 |
| 512-token 输入（tokens/sec） | | | |
| --- | --- | --- | --- |
| 提示处理 | 896 | 1,814 | 1,867 |
| 生成 | 22.2 | 54.7 | 57.5 |
| 4,096-token 输入（tokens/sec） | | | |
| --- | --- | --- | --- |
| 提示处理 | 1,034 | 2,413 | 2,432 |
| 生成 | 21.9 | 54.8 | 56.8 |

表 1. 第一行是 AA 给 Nano（Max）和 Qwen4（Xhigh）的 Intelligence Index 得分。Qwen4 的得分列了两次，因为两列指的是同一个模型。RAM 用量和速度是我在 DGX Spark 上测的：两款模型用不同的 llama.cpp 构建，8,192-token 上下文窗口，FP16 KV 缓存，无投机解码。每个提示生成 256 个 token。速度方面，Nano 是每个提示长度一次预热运行的结果，每个 Qwen4 设置取 6 次的中位数。

所以，即使把 n-gram 表卸载到 SSD，Qwen4 的生成速度也大约是 Nano 的 2.5 倍，峰值 RAM 还少用 34.4 GiB。

那如果把上下文长度设成 100 万 token，Nano 要用多少 RAM？我把上下文窗口设为 1,048,576 token 时测得 77.5 GiB，而 8,192 token 时是 56.2 GiB。

顺便说明，我并没有真的喂给它 100 万 token。我最长的提示是 30,720 token。用 32k 上下文窗口跑同一个提示，峰值 RAM 降到 56.8 GiB。省下的 20.7 GiB 中，约一半来自更小的 KV 缓存，另一半来自 llama.cpp 中更小的计算缓冲区。

[Substack 笔记](https://substack.com/@rasbt/note/c-415577988)
