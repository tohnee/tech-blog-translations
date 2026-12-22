---
title: "vLLM 中的 Kimi K3 性能优化：迈向 2.8× 吞吐量之路"
title_en: "Kimi K3 Performance Optimizations in vLLM: The Road to 2.8× Throughput"
date: 2026-09-13
source: https://vllm.ai/blog/2026-09-13-kimi-k3-performance-optimization
crawled: 2026-12-22
translated: 2026-12-22
---

# vLLM 中的 Kimi K3 性能优化：迈向 2.8× 吞吐量之路

> 原文：[Kimi K3 Performance Optimizations in vLLM: The Road to 2.8× Throughput](https://vllm.ai/blog/2026-09-13-kimi-k3-performance-optimization) · vLLM 博客

作者：Wentao Ye（Red Hat）、Canlin Guo（Huawei）、Yongye Zhu（Inferact）、Jiangyun Zhu（Inferact）、Ziming Huang（Inferact）、Wei Zhao（NVIDIA）、Michael Goin（Red Hat）和 Jie Li（Inferact）

[#models](https://vllm.ai/blog/tags/models)[#performance](https://vllm.ai/blog/tags/performance)[#kernels](https://vllm.ai/blog/tags/kernels)[#speculative-decoding](https://vllm.ai/blog/tags/speculative-decoding)

Day-0 支持让 Kimi K3 在 vLLM 中跑了起来，而高效的服务还需要对整个技术栈再做一轮打磨。KDA 循环状态、LatentMoE、MXFP4 专家 kernel、投机解码（speculative decoding）以及 TP/PP 各自暴露出不同的瓶颈；调度器的限制和小张量拷贝的影响，可能不亚于一次大型 GEMM。

本文先给出端到端结果，然后深入分析四项有代表性的改动：自适应投机 token 预算、KDA 内部前缀检查点、零拷贝混合 KDA batch，以及延迟化的 MXFP4 收尾（finalization）。此外还会介绍 ReplaySSM、预填充-解码分离（PD 分离）与缓存卸载、解码上下文并行。更完整的优化工作在 [Kimi K3 Performance Optimization #50587](https://github.com/vllm-project/vllm/issues/50587) 中持续追踪。

## 性能

测量采用 8K/1K 负载，TP8，八个 token 的 DSpark 投机，并发分别为 1、4 和 16。对比从 v0.27.1 到提交 `82a85dc1`（0913），在 B300 节点（CUDA 13.3）上测试。

![Kimi K3 在 vLLM v0.27.1 到 main 之间的服务性能：并发 1、4、16 下延迟降低 56%–60%、吞吐量提升 2.2–2.8×、TTFT 降低 72%–85%](https://vllm.ai/blog-assets/figures/2026-09-13-kimi-k3-performance-optimization/serving-performance.svg)

Kimi K3 在 vLLM v0.27.1 到 main 之间的服务性能：并发 1、4、16 下延迟降低 56%–60%、吞吐量提升 2.2–2.8×、TTFT 降低 72%–85%

启动服务器：

```
vllm serve moonshotai/Kimi-K3 \
  --trust-remote-code \
  --tensor-parallel-size 8 \
  --load-format fastsafetensors \
  --gpu-memory-utilization 0.9 \
  --reasoning-parser kimi_k3 \
  --enable-auto-tool-choice \
  --tool-call-parser kimi_k3 \
  --host 0.0.0.0 \
  --port 30000 \
  --max-model-len auto \
  --no-enable-prefix-caching \
  --speculative-config '{"model":"RedHatAI/Kimi-K3-speculator.dspark","method":"dspark","num_speculative_tokens":8,"draft_sample_method":"probabilistic","rejection_sample_method":"standard"}'
```

注意：两次运行都禁用了前缀缓存（prefix caching），因为 v0.27.1 存在一个后来才修复的 Kimi K3 前缀缓存问题。

运行基准测试：

```
guidellm run \
  --backend '{"kind":"openai_http","target":"http://127.0.0.1:30000","model":"moonshotai/Kimi-K3","request_format":"/v1/chat/completions","timeout":100000,"extras":{"body":{"reasoning_effort":"max","temperature":1.0,"top_p":0.95}}}' \
  --tokenizer '{"kind":"huggingface_auto","model":"moonshotai/Kimi-K3","load_kwargs":{"trust_remote_code":true}}' \
  --data 'kind=synthetic_text,prompt_tokens=8000,output_tokens=1000' \
  --profile 'kind=concurrent,warmup=0.1,cooldown=0.1' \
  --override profile.streams '1,4,16' \
  --constraint 'kind=max_duration,seconds=150' \
  --constraint 'kind=max_errors,count=10' \
  --seed 'kind=static,value=42' \
  --metrics 'kind=generative,sample_size=20' \
  --output 'kind=json,path=guidellm-results/output_vllm_kimik3_8k1k.json'
```

| 并发 | 0.27.1 平均延迟 (s) | 0913 main 平均延迟 (s) | 0.27.1 吞吐量 (tok/s) | 0913 main 吞吐量 (tok/s) | 0.27.1 平均 TTFT (ms) | 0913 main 平均 TTFT (ms) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 12.37 | **5.30 (−57.2%)** | 83.3 | **183.3 (+120.0%)** | 2262.9 | **376.3 (−83.4%)** |
| 4 | 23.67 | **10.50 (−55.6%)** | 166.7 | **416.7 (+150.0%)** | 2314.9 | **640.5 (−72.3%)** |
| 16 | 55.90 | **22.17 (−60.3%)** | 258.3 | **725.0 (+180.6%)** | 7601.1 | **1121.0 (−85.3%)** |

## 端到端优化示例

### 自适应调度预算

请求数较少时，`max_num_batched_tokens` 的大部分都用不上。[PR #51725](https://github.com/vllm-project/vllm/pull/51725)：自适应的调度 token 预算。[PR #51726](https://github.com/vllm-project/vllm/pull/51726)：高显存 GPU 档位的默认上限从 8,192 提高到 16,384。在所报告的 8K/1K 负载上：TTFT 降低 55%–65%，吞吐量最高提升 41.5%。

不妨考虑 `max_num_seqs=1024`、`max_num_batched_tokens=8192`、`K=8` 的情形：

| 实际请求数 | 旧逻辑调度的 token 数 | 现在 |
| --- | --- | --- |
| 1 | 1024 (8192 - 1024 \* (8-1)) | 8185 (8192 - 7) |
| 32 | 1024 | 7968 |
| 128 | 1024 | 7296 |
| 1024 | 1024 | 1024 |

这个 PR 通过自适应策略，在请求数较少时大幅放大调度的 token 数，这样一个请求就不会被拆成多次前向调用。

### KDA 内部前缀检查点

Mamba 风格的前缀缓存会在最后一个可缓存块边界切分预填充，有时会为一个很短的后缀多出一整次模型前向。[PR #52789](https://github.com/vllm-project/vllm/pull/52789)：在一次预填充内部导出检查点，TTFT 降低 9%–25%。[PR #53614](https://github.com/vllm-project/vllm/pull/53614)：部分前缀命中与投机解码，包括 EAGLE 重放边界的对齐。

对 8K 输入：

![在引入 KDA 内部检查点之前，一次 8K 预填充需要两次模型前向、每个 KDA 层两次 FlashKDA 调用；改动之后，一次 FlashKDA 调用即可处理全部 8,000 个 token，并在同一递推过程中在第 7,680 个 token 处导出检查点状态](https://vllm.ai/blog-assets/figures/2026-09-13-kimi-k3-performance-optimization/internal-kda-checkpoints.svg)

在引入 KDA 内部检查点之前，一次 8K 预填充需要两次模型前向、每个 KDA 层两次 FlashKDA 调用；改动之后，一次 FlashKDA 调用即可处理全部 8,000 个 token，并在同一递推过程中在第 7,680 个 token 处导出检查点状态

这个 PR 帮我们避免了第二次穿过 attention、MoE、路由和 TP 集合通信的完整模型前向。

### 零拷贝混合 KDA batch

混合投机与非投机的 batch 原本每层要执行六次 `index_select` 和两次 `index_copy_` 操作。[PR #56159](https://github.com/vllm-project/vllm/pull/56159)：连续零拷贝切片与直接写出输出。并发 4 和 16 下吞吐量提升 5.2%–7.7%；batch 大小为 1 时持平。

![在零拷贝混合 batch 路径之前，每个 KDA 层用六次 index_select 调用收集非投机与投机输入，并用两次 index_copy 调用散射结果；改动之后，连续视图同时供给两条 KDA 路径，并直接写入最终输出的各个切片](https://vllm.ai/blog-assets/figures/2026-09-13-kimi-k3-performance-optimization/zero-copy-mixed-kda.svg)

在零拷贝混合 batch 路径之前，每个 KDA 层用六次 index\_select 调用收集非投机与投机输入，并用两次 index\_copy 调用散射结果；改动之后，连续视图同时供给两条 KDA 路径，并直接写入最终输出的各个切片

### 延迟化的 MXFP4 收尾

[PR #53152](https://github.com/vllm-project/vllm/pull/53152)：把 MXFP4 top-k 收尾移入 latent-tail kernel 内部；去掉了一次 launch 和一次中间张量的写/读。端到端延迟大约降低 5%。[PR #53327](https://github.com/vllm-project/vllm/pull/53327)：初始化顺序修复，使延迟化路径在权重加载之前启用。

![融合进 latent tail 前后的 MXFP4 top-k 收尾](https://vllm.ai/blog-assets/figures/2026-09-13-kimi-k3-performance-optimization/deferred-mxfp4-finalization.svg)

融合进 latent tail 前后的 MXFP4 top-k 收尾

这减少了一次 kernel launch，并避免了对收尾后的中间张量先写后读。

## ReplaySSM：重建 KDA 状态而不是存储它

投机解码会在每个草稿位置写入一份 KDA 循环状态，以便回滚被拒绝的 token。对 T 个草稿位置来说，这意味着每步多出 T 次状态写入。[ReplaySSM](https://dao-lab.ai/blog/2026/replayssm/) 则改为缓存近期的 SSM 输入，并在提交时重建被接受的状态。回滚只是移动一个缓冲区指针。

[PR #51855](https://github.com/vllm-project/vllm/pull/51855)：Model Runner V2 上面向 Kimi K3 的 ReplaySSM。一个 Triton kernel 在 `align` 模式下同时提交被接受的状态和下一个前缀缓存边界。在相同的 46.48 GiB 缓存预算下，TP8 下有效容量提升 10.97%，且没有精度损失。

## 预填充-解码分离与混合状态卸载

PD 分离和缓存卸载必须同时传输 MLA KV 和 KDA 状态。MLA KV 在各 TP rank 间是复制的；KDA 状态按头和维度分片。Mamba `align` 块表还可能稀疏且可变。纯 attention 传输的假设在这里并不成立。

[PR #51358](https://github.com/vllm-project/vllm/pull/51358)：Mooncake 存储调度器选出的边界状态，并将它们钉住，直到每个 rank 上的异步写入完成。[PR #50344](https://github.com/vllm-project/vllm/pull/50344)：只有能恢复 KDA 状态的 connector，才能服务各组不同的前缀命中。

## 解码上下文并行

TP 会在每个 rank 上复制 MLA latent KV，因此增加 TP rank 数并不能增加 KV 缓存容量。[解码上下文并行](https://vllm.ai/blog/2026-08-07-decode-context-parallelism)（DCP）沿序列维度对其分片，对长共享前缀的[智能体负载](https://vllm.ai/blog/2026-09-08-vllm-agentx)很有用。

[PR #50484](https://github.com/vllm-project/vllm/pull/50484)：Kimi K3 融合 MLA 路径的 DCP。对称内存 A2A 负责输出/LSE 归约；NVLS 组播收集 query；multimem 收集分块上下文 KV。Query 分片直接写入消费者的最终缓冲区。在 4×GB200 上，query 交换延迟降低 10.4%–29.9%。

![](https://vllm.ai/blog-assets/figures/2026-09-08-vllm-agentx/k3-dcp-symmem.gif)

在一个 120k token 的负载（114k 共享前缀、6k 后缀、400 输出 token）上，KV 缓存容量从 1.93M 提升到 19.75M token。TPOT p50 在并发 1 下从 13.8 ms 降至 10.5 ms，在并发 2 下从 16.2 ms 降至 11.8 ms。GSM8K：DCP8 为 96.97%，TP8 为 96.21%；请求错误为零。

## 示例之外

更大范围的优化工作覆盖内存布局、序列与流水线并行、KDA 预填充与循环状态、MLA、MoE 以及 GEMM。它对大型投影和共享专家做了分片，减少了集合通信与数据搬运，并收紧了小 batch 的 GPU 路径。完整的 PR 列表在 [issue #50587](https://github.com/vllm-project/vllm/issues/50587) 中追踪。

部分社区 PR 拓宽了这项工作：[Robert Shaw](https://github.com/robertgshaw2-redhat) 和 [Summer Yang](https://github.com/GirasoleY) 贡献了 [DeepEPv2 with DeepGEMM MXFP4](https://github.com/vllm-project/vllm/pull/50478) 以及上文描述的 [DCP 支持](#解码上下文并行)，[Thien Tran](https://github.com/gau-nernst) 开发了[序列并行 GEMM 路径](https://github.com/vllm-project/vllm/pull/52079)。[Nick Hill](https://github.com/njhill) 和 [Xiaolong Xu](https://github.com/BabyDrangoner) 在 [PR #51540](https://github.com/vllm-project/vllm/pull/51540) 和 [PR #52458](https://github.com/vllm-project/vllm/pull/52458) 中收紧了 KDA 预填充。完整贡献者名单见下文。

## 致谢

感谢 [Benjamin Chislett](https://github.com/benchislett)、[Bolin Sun](https://github.com/BolinSNLHM)、[Dao Le](https://github.com/Dao007forever)、[Duncan Moss](https://github.com/djmmoss)、[Harris Nover](https://github.com/hnover-nv)、[Julian Huang](https://github.com/huangzhilin-hzl)、[Ming](https://github.com/mingg26)、[Nick Hill](https://github.com/njhill)、[Rebecca Lee](https://github.com/rebklee)、[Robert Shaw](https://github.com/robertgshaw2-redhat)、[Summer Yang](https://github.com/GirasoleY)、[Thien Tran](https://github.com/gau-nernst)、[Tyler Michael Smith](https://github.com/tlrmchlsmth)、[Xiaolong Xu](https://github.com/BabyDrangoner) 和 [Yifan Qiao](https://github.com/ivanium) 贡献的 Kimi K3 PR。感谢各位审阅者、CI 维护者、基准测试负责人和硬件团队。我们还要感谢 [Novita AI](https://novita.ai/) 团队为本文所述部分优化工作赞助了算力。
