---
title: "GLM-5.3 优化（第二部分）：16 块 H200 上的 PCP、DCP 与 Hybrid HiSparse"
title_en: "GLM-5.3 Optimizations, Part 2: PCP, DCP, and Hybrid HiSparse on 16 H200s"
date: 2026-10-23
source: https://vllm.ai/blog/2026-10-23-glm53-part2-pcp-dcp-hisparse
crawled: 2026-12-22
translated: 2026-12-22
---

# GLM-5.3 优化（第二部分）：16 块 H200 上的 PCP、DCP 与 Hybrid HiSparse

> 原文：[GLM-5.3 Optimizations, Part 2: PCP, DCP, and Hybrid HiSparse on 16 H200s](https://vllm.ai/blog/2026-10-23-glm53-part2-pcp-dcp-hisparse) · vLLM 博客

作者：vLLM 团队

[#glm](https://vllm.ai/blog/tags/glm)[#parallelism](https://vllm.ai/blog/tags/parallelism)[#kv-cache](https://vllm.ai/blog/tags/kv-cache)[#disaggregation](https://vllm.ai/blog/tags/disaggregation)[#performance](https://vllm.ai/blog/tags/performance)

**TL;DR：**长的智能体上下文把 GLM-5.3 在 H200 上推向两个极限：KV 缓存内存和预填充速度。我们在 16 块 H200 上同时解决这两者，分为一个预填充节点和一个解码节点：

- **预填充上下文并行（Prefill Context Parallelism，PCP）**按 token 而不是按头把每个提示词切分到各 GPU，这比张量并行远更适合 GLM-5.3 的稀疏注意力。
- **解码上下文并行（Decode Context Parallelism，DCP）**把预填充引擎的 KV 缓存按 token 分片，使 1M 上下文能装进预填充节点。
- **Hybrid HiSparse** 让解码把 KV 保留在主机内存中，使 1M token 的请求装得下。
- 在 AgentX 上，PCP8 × DCP8 预填充加 Hybrid HiSparse 解码在相同吞吐量下给出 1.7–3.2× 于数据并行部署的每用户速度，而且它是我们测试过的唯一能服务 1M token 上下文的配置。

## 在内存受限的部署中服务长上下文

智能体负载的上下文很长，且每一轮都在增长，给 GPU 内存和预填充都带来压力。在 H200 上，GLM-5.3 的权重占掉了每块 GPU 内存的大头，留给这些长上下文 KV 缓存的空间所剩无几。而每一轮预填充都要加入更多工具输出和文件内容，负载之下预填充引擎可能成为整个部署的瓶颈。

[第一部分](https://vllm.ai/blog/2026-09-08-glm53-part1-hybrid-sparse-offloading)展示了 Hybrid HiSparse 如何让长上下文装进单个 8× H200 节点上的聚合部署。预填充/解码分离需要的不止于此。在预填充节点上，我们用 PCP 通过并行处理提示词的各 token 来加速长提示词。然而在 MLA 下，这会让每个 PCP rank 都持有一份完整的 KV 缓存副本，因此我们把它与 DCP 结合以消除这份复制。在解码节点上，Hybrid HiSparse 允许长上下文下更高的并发。vLLM 新的模块化核心（[Model Runner V2](https://vllm.ai/blog/2026-03-24-mrv2)）让这一切的组合容易得多。

### 为什么不用 TP 或 DP？

在 8× H200 节点上运行 GLM-5.3 预填充的两种标准方式是 DP8 和 TP8：

- **DP8** 把每个提示词分给单块 GPU，其注意力无法利用其余七块。这限制了长提示词的首 token 时间（TTFT），而且提示词的 KV 缓存必须装进那块 GPU 的内存。
- **TP8** 把注意力头划分到各 GPU。由于 MLA 的潜在 KV 被全部 64 个头共享，每块 GPU 都要存储完整缓存并读取它，却只服务 8 个头。而为每个更早的 token 打分、从中选出稀疏 MLA 所关注的 2,048 个 token 的索引器则完全没有被切分，其平方级成本在每块 GPU 上重复。

两种方案都无法既把一个长提示词的注意力工作分摊到八块 GPU，又不把它的完整 KV 留在每个服务它的 GPU 上。接下来两节各解决一半：PCP 把提示词的 query 切分到各 GPU，DCP 切分它的 KV。

## PCP：切分 token，而不是切分头

在我们的 8× H200 预填充引擎中，PCP 按 token 把每个提示词切分到八块 GPU 上：每块 GPU 用全部 64 个头计算提示词八分之一的 query。朴素的切分会不均衡。在因果注意力下，一个 token 要关注它之前的所有 token，因此持有提示词末尾的 GPU 会比持有开头的 GPU 做多得多的工作。PCP 转而把提示词切成 16 个块并两两配对：GPU $r$ 取前端的第 $r$ 块和后端的第 $15-r$ 块，使每块 GPU 拿到相同的便宜与昂贵 token 组合（图 3 中这表现为八块 GPU 上的 V 形模式）。这正是 [Context Parallelism for Scalable Million-Token Inference](https://arxiv.org/abs/2411.01783) 中的负载均衡分片。最后，每块 GPU 的新 KV 会被 all-gather，使每个 query 仍能关注完整上下文。

![图 1. TP8 与 PCP8 下 8 块 GPU 上的一次预填充，按持有各片段的 GPU 着色。柱形表示稀疏 MLA 的算术强度；直线标出 H200 在 BF16 下变为计算受限的位置。](https://vllm.ai/blog-assets/figures/2026-10-23-glm53-part2-pcp-dcp-hisparse/tp-vs-pcp-prefill.svg)

图 1. TP8 与 PCP8 下 8 块 GPU 上的一次预填充，按持有各片段的 GPU 着色。柱形表示稀疏 MLA 的算术强度；直线标出 H200 在 BF16 下变为计算受限的位置。

图 1 对比了两种切分。PCP 同时解决了两个问题。每块 GPU 只索引自己的 token，索引器不再在每块 GPU 上重复，每块 GPU 只做八分之一。而从内存读出的每个 KV 行现在服务全部 64 个头而不是 8 个，把稀疏 MLA 的算术强度从每搬运字节约 26 FLOPs 提升到约 191 FLOPs，[1](#user-content-fn-intensity) 接近 H200 在 BF16 下变为计算受限的位置。[2](#user-content-fn-ridge)

索引器不再重复，对长预填充最为关键。索引器的成本随提示词长度平方增长，而稀疏 MLA 只线性增长，因为每个 query 只关注固定的 2,048 个 token。按 FLOPs 计数一次从零开始的预填充，在 TP8 下提示词达到约 32K token 时索引器就会超过稀疏 MLA；而在没有 GPU 重复它的 PCP8 下，交叉点外移到约 256K。

这些合在一起，让 PCP 非常适合预填充长提示词。但 PCP 仍有两项代价。每块 GPU 都要持有全部注意力权重，而 MoE 专家仍以 EP8 切分在八块 GPU 上。而且由于每一层都要 all-gather 新 KV，每块 GPU 最终仍要存储完整的 KV 缓存。限制上下文长度的是这份被复制的缓存而非算力，这正是 DCP 要解决的问题。

## DCP：把 KV 缓存也切分

一个 1M token 的 GLM-5.3 请求需要 53.4 GiB 的 FP8 KV，[3](#user-content-fn-kvsize) 而每块 GPU 只装得下约 15 GiB。[解码上下文并行](https://vllm.ai/blog/2026-08-07-decode-context-parallelism)（DCP）通过切分缓存本身解决了这个问题：token 以轮转（round-robin）方式分配到八块 GPU 上，每块 GPU 存储每第八个 token，于是同一个请求每块 GPU 只需要 6.7 GiB（=53.4/8）。图 2 将其与 DP8 和 TP8 做了对比。

![图 2. TP 复制 MLA 的潜在 KV，八块 GPU 买不来空间。DCP 把它除以八。](https://vllm.ai/blog-assets/figures/2026-10-23-glm53-part2-pcp-dcp-hisparse/pcp-dcp-kv-sharding.svg)

图 2. TP 复制 MLA 的潜在 KV，八块 GPU 买不来空间。DCP 把它除以八。

> **注意：PCP 切分的是 query；DCP 切分的是 KV。**这两个名字是历史遗留。DCP 最初为解码而构建，解码时每个请求只有一个 query token，因此 KV 缓存是唯一值得切分的东西。PCP 最初为预填充而构建，预填充的许多 query token 本身就是工作量。我们的设置在预填充引擎中同时运行两者。

这样的切分带来一个结果：每块 GPU 的 query 所需的大部分 KV 现在位于其他 GPU 上。在解码中，DCP 把 query 发送到 KV 所在地：每块 GPU 在自己的分片上做注意力，再用各自的 log-sum-exp 合并部分结果。而在这个预填充引擎中做法相反：每一层，每块 GPU 把各分片 all-gather 成一份临时的完整上下文副本，为自己的 query 做注意力，然后释放副本。只有持久化的缓存被除以八。

图 3 把这一切串了起来。逐步查看 PCP8 × DCP8 的一层，可以看到每块 GPU 存储哪些 KV、计算哪些 query，以及哪些数据跨越互连。可切换到 DP8、TP8 或 PCP8 进行对比。注意两种布局并不对齐：GPU $g$ 存储每第八个 token，但计算的是第 $g$ 块和第 $15-g$ 块的 query，这正是每层都需要 all-gather 的原因。

这次 all-gather 并不免费：每一层它都要重发整个已缓存的上下文，因此其成本随上下文长度增长。图 4 把它单独剥离出来：在相同缓存上下文下，于一个 PCP8 节点上分别以带与不带 DCP8 运行同样的 2K-token 预填充块。DCP8 在上下文不超过 64K token 时每步增加约 6%，到 248K 时升至 15%。这是 KV 池扩大 8× 的代价。这一开销可以通过让每层的 all-gather 与上一层的计算重叠来降低，我们目前正在做这项优化。

![图 4. 一个 8× H200 PCP8 引擎上，2K-token 块的 DCP8 每步开销。色带覆盖 1K、4K 和 8K 块。](https://vllm.ai/blog-assets/figures/2026-10-23-glm53-part2-pcp-dcp-hisparse/dcp-overhead.svg)

图 4. 一个 8× H200 PCP8 引擎上，2K-token 块的 DCP8 每步开销。色带覆盖 1K、4K 和 8K 块。

超过大约 250K token 后，单独的 PCP8 就装不下 KV 缓存了；此时 DCP 不再是开销，而是让长提示词成为可能的手段。PCP8 × DCP8 合在一起，同时给了预填充引擎速度和空间。

## 部署方案

我们以预填充/解码（P/D）分离部署的方式在两个 8× H200 节点上服务它。两个引擎都使用 FP8 KV 缓存和带三个草稿 token 的 MTP 投机解码（MTP3）：

- **预填充：**一个 PCP8 × DCP8 × EP8 引擎，配 512 GiB 的 CPU KV 卸载，使后续各轮可以复用自己的前缀。
- **解码：**八个 DP rank，带 EP8 和[第一部分](https://vllm.ai/blog/2026-09-08-glm53-part1-hybrid-sparse-offloading)的 Hybrid HiSparse（每 rank 48 GiB 主机池 + 16 GiB 卸载），使解码并发受主机内存而非 HBM 限制。

一个感知前缀的 [llm-d](https://github.com/llm-d/llm-d) 路由器把每个请求送到预填充引擎，NIXL 连接器把它的 KV 缓存搬到某个解码 rank，该解码 rank 再把 token 流式返回。

我们把 PCP8 × DCP8 预填充与 DP8 预填充（八个 DP rank，各带 EP8 和 64 GiB CPU KV 卸载，总计同样是 512 GiB）对比，并在解码节点上把 Hybrid HiSparse 与普通 CPU KV 卸载对比，两种方式的主机内存相同（HiSparse 为 8 × 48 GiB 池 + 8 × 16 GiB 卸载）。每个配置都使用同样的 16 块 GPU、主机内存和 vLLM 构建。

## 结果

我们运行了 SemiAnalysis [AgentX](https://vllm.ai/blog/2026-09-08-vllm-agentx) 基准：带前缀复用重放的 Claude Code 轨迹、每个并发一个全新服务器、每次运行一小时，并使用合成接受长度固定为 2.99 的 MTP3，使每个配置获得相同的投机加速。吞吐量为每 GPU 的逻辑 tok/s（含缓存）：输入加输出 token（计入前缀缓存的输入），除以全部 16 块 GPU。交互性是 AgentX 的每用户 P90 E2E 归一化输出 tokens/s，即图 5 的横轴。

![图 5. 每个并发一个点，各自在全新部署上运行，取两个上下文上限：c8–c64 为 142K，c8–c32 为 1M。标签给出 PCP8 × DCP8 预填充加 HiSparse 解码的并发；其他配置从右到左运行相同并发。空心点位于其自身配置的帕累托前沿之外。](https://vllm.ai/blog-assets/figures/2026-10-23-glm53-part2-pcp-dcp-hisparse/agentx-pareto.svg)

图 5. 每个并发一个点，各自在全新部署上运行，取两个上下文上限：c8–c64 为 142K，c8–c32 为 1M。标签给出 PCP8 × DCP8 预填充加 HiSparse 解码的并发；其他配置从右到左运行相同并发。空心点位于其自身配置的帕累托前沿之外。

到 c32 为止，部署主要受预填充制约，因此预填充器的影响更大。两种设置都用 HiSparse 解码时，PCP8 × DCP8 预填充在相同吞吐量下给出 1.7–3.2× 于 DP8 的交互性，并把中位 TTFT 从 1.5–5.2 s 降到 0.8–0.9 s。解码器在这个负载下影响不大：在 c8 和 c16，两个 PCP8 × DCP8 配置彼此差距只有几个百分点，c8 时纯卸载解码还略微领先。

从 c32 起，部署变得更受解码制约，HiSparse 解码开始拉开差距。在 c64 它几乎把吞吐量翻倍，达到 8,340 逻辑 tok/s/GPU、每用户 29.6 tok/s，而其他所有配置都跌到每用户 1–2 tok/s。

在 1M 上下文下，部署两者都需要。一个 DP8 预填充 rank 装不下一个 1M token 的请求，纯卸载的解码 rank 同样装不下。

## 让这一切可组合

vLLM 中许多有挑战的工作，正是让这类特性可以组合。每个特性都改变 KV 缓存的布局、调度或搬运方式，而每种组合都必须保持正确且快速。

对 P/D 而言，KV 必须在两个引擎之间改变布局。预填充引擎把每个请求的 KV 按 token 切分到八块 GPU 上；每个解码 rank 需要完整 KV（包括 MTP 层的），并按自己的分页布局存放。NIXL 连接器在两个节点之间完成这次重组，而来自 CPU 卸载的前缀复用也必须在其旁继续工作。

这里的每个配置都运行在 [Model Runner V2](https://vllm.ai/blog/2026-03-24-mrv2) 上。它把模型特定的状态移出公共执行路径，并让投机解码无需 CPU–GPU 同步。Hybrid HiSparse 就构建在它之上。

## 动手试试

所有内容都可在 vLLM v0.32.0 或更高版本上运行（`vllm/vllm-openai:v0.32.0` 镜像）。上述结果在 vLLM main 的 `9e38b4111a` 上测量。[复现 gist](https://gist.github.com/LucasWilkinson/b39792adeea1cc2b1505fb6b7a2a2654) 固定了 `2537629eb2`。预填充引擎的关键标志：

```
--prefill-context-parallel-size 8 \
--decode-context-parallel-size 8 \
--dcp-comm-backend ag_rs \
--enable-expert-parallel \
--attention-config '{"sparse_mla_force_mqa":true}'
```

若不设置 `sparse_mla_force_mqa`，提示词落在 2,048-token top-k 之内的预填充 batch 会走稠密 MHA 路径。该标志让它们也留在稀疏 MLA（MQA）内核上，使每个 KV 行都服务全部头。

## 致谢

这项工作由 Roberto L. Castro（Red Hat）、Simon Veitner（Red Hat）、Matthew Bonanni（Red Hat）、Lucas Wilkinson（Red Hat）和 Nicolò Lucchesi（Mistral）完成。我们感谢 Maroon Ayoub（Red Hat）和 Robert Shaw（Red Hat）对部署的压力测试、错误报告与 bug 修复，也感谢 Wentao Ye（Red Hat）做出的其他 GLM-5.3 性能优化（见 [#57406](https://github.com/vllm-project/vllm/issues/57406)）。

## 注

## 脚注

1. 每个 query，稀疏 MLA 读取 2,048 个选中的 KV 行，每行 660 字节（其中 656 字节为 FlashMLA `fp8_ds_mla` 格式的 FP8 KV，外加 4 字节索引），约 1.35 MB。每个头为其 BF16 query 和输出增加 2,176 字节，并对每行做 2,176 FLOPs（QK 在 576 维上，PV 在 512 维上）。因此 8 个头在 1.37 MB 上做 35.7 MFLOPs，约每字节 26 FLOPs；64 个头在 1.49 MB 上做 285 MFLOPs，约 191。[↩](#user-content-fnref-intensity)
2. 对 H200 SXM：989 稠密 BF16 TFLOP/s（数据手册的 1,979 假设 2:4 稀疏）$\div$ 4.8 TB/s $\approx$ 206 FLOPs 每字节（[NVIDIA H200 数据手册](https://resources.nvidia.com/en-us-hopper-architecture/hpc-datasheet-sc23)）。[↩](#user-content-fnref-ridge)
3. 每 token：78 层 × 656 B 的 MLA KV、21 个索引器层 × 132 B 的索引键（128 个 FP8 值加 4 字节缩放因子），以及 MTP 层的 788 B，总计 54,728 B。对 $2^{20}$ = 1,048,576 个 token，即 54,728 MiB $\approx$ 53.4 GiB。[↩](#user-content-fnref-kvsize)
