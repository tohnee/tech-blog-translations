---
title: "vLLM 为 MiniMax-M3.1-Flash 提供 Day-0 支持"
title_en: "vLLM Delivers Day-0 Support for MiniMax-M3.1-Flash"
date: 2026-10-23
source: https://vllm.ai/blog/2026-10-23-minimax-m31-flash
crawled: 2026-12-22
translated: 2026-12-22
---

# vLLM 为 MiniMax-M3.1-Flash 提供 Day-0 支持

> 原文：[vLLM Delivers Day-0 Support for MiniMax-M3.1-Flash](https://vllm.ai/blog/2026-10-23-minimax-m31-flash) · vLLM 博客

作者：Inferact 和 vLLM 团队

[#minimax](https://vllm.ai/blog/tags/minimax)[#day-0-support](https://vllm.ai/blog/tags/day-0-support)[#performance](https://vllm.ai/blog/tags/performance)[#kernels](https://vllm.ai/blog/tags/kernels)[#hardware](https://vllm.ai/blog/tags/hardware)

![](https://vllm.ai/blog-assets/figures/2026-10-23-minimax-m31-flash/hero.png)

MiniMax-M3.1-Flash 是 MiniMax-M3 家族的最新模型，在推理、编程、智能体和视觉任务上全面改进。它同时为推理效率而构建：原生 NVFP4 KV 缓存、NVFP4 量化的 MoE 权重，以及用于投机解码的 DSpark 草稿模型。

vLLM 在 Day 0 即支持 MiniMax-M3.1-Flash，覆盖 NVIDIA Blackwell GPU、带专用 Rubin 内核的 NVIDIA Rubin GPU 以及 AMD MI350 系列 GPU，并在智能体负载上表现出强劲性能。

## TL;DR

- **MiniMax 稀疏注意力（MSA）**的索引器路径和注意力路径都使用 **NVFP4 KV 缓存**，外加 **NVFP4 MoE 权重**和 **DSpark** 起草器（drafter）。
- **Blackwell MSA 内核**使用 CUDA 13.4 新引入的 `QMUL4` 指令，在内核内部把 NVFP4 反量化为 FP8：索引器 QK 解码最快快 **1.7×**，稀疏注意力解码快 **1.3×**。
- **NVFP4 MegaMoE** 带融合的 MXFP8 共享专家和提前释放 TMEM：预填充**内核延迟降低 20%**，**预填充吞吐量提升 7%**。
- **索引器解码上下文并行（DCP）**：在 4× GB300、512K 上下文下，每个稀疏层的索引器最快快 **3.3×**。
- **QKV GEMM + norm + RoPE + KV 插入融合**：512+ token 的预填充快 **1.1–1.6×**，TP4 下 P50 TTFT 降低约 **19%**。
- **DSpark 起草器使用 FlashInfer PrimiTS 后端**：比 FlashAttention 4 快 **1.3–2×**，总前向时间降低 **5%**。
- **Rubin（SM107）MSA 内核**同样集成进 vLLM，具备最先进的性能。
- **AMD MI350 系列**：原生 NVFP4 的 MSA 内核、索引器解码上下文并行、双 batch 重叠和 mono 内核带来全面的 **2–3×** 性能提升。
- **智能体服务**：在 NVIDIA GB300 上，延迟敏感端达到每用户 **418.9 tok/s**；在 NVIDIA Rubin 上，每用户最高 **724.9 tok/s**、每 GPU 总计 **191.5K tok/s**；在 AMD MI355X 上，SemiAnalysis AgentX 基准下每美元 TCO 总 token 数最高 **133.3M**。
- **Day-0 RL 支持**：在 NVFP4 检查点上用 veRL、FSDP2 和 LoRA 做端到端 RL。

## 快速开始

两家厂商都有预构建镜像：

- NVIDIA：`vllm/vllm-openai:minimax-m31-flash`
- AMD：`vllm/vllm-openai-rocm:minimax-m31-flash`

注意：模型要等代码评审并合入上游后才会进入 nightly PyPI wheel，通常需要约一周时间。完整配方见 [vLLM Recipes](https://recipes.vllm.ai/MiniMaxAI/MiniMax-M3.1-Flash)，检查点位于 [MiniMaxAI/MiniMax-M3.1-Flash](https://huggingface.co/MiniMaxAI/MiniMax-M3.1-Flash)。

### NVIDIA 上的 TP4

为获得最佳性能，我们推荐 CUDA 13.4 工具链。

```
vllm serve MiniMaxAI/MiniMax-M3.1-Flash \
  -tp 4 \
  --reasoning-parser minimax_m3 \
  --block-size 128 \
  --kv-cache-dtype nvfp4 \
  --attention-config '{"indexer_kv_dtype": "nvfp4"}' \
  --speculative-config '{"method":"dspark","num_speculative_tokens":7,"attention_backend":"FLASHINFER_TS","kv_cache_dtype":"fp8","draft_sample_method":"probabilistic"}' \
  --disable-hybrid-kv-cache-manager
```

### AMD 上的 TP4

```
vllm serve MiniMaxAI/MiniMax-M3.1-Flash \
  -tp 4 \
  --reasoning-parser minimax_m3 \
  --block-size 128 \
  --kv-cache-dtype nvfp4 \
  --attention-config '{"indexer_kv_dtype": "nvfp4", "indexer_decode_cp": true}' \
  --quantization-config.moe mxfp8 \
  --speculative-config '{"method":"dspark","num_speculative_tokens":3,"attention_backend":"TRITON_ATTN","kv_cache_dtype":"fp8","draft_sample_method":"probabilistic"}' \
  --disable-hybrid-kv-cache-manager
```

## MSA 入门

MiniMax-M3 模型家族用一种块稀疏注意力的变体（[arXiv 2606.13392](https://arxiv.org/abs/2606.13392v1)）取代全注意力，以提升推理效率。KV 缓存被切分为 128 token 的块。一个轻量索引器用每个 GQA 组一个索引 query、对单一共享的索引键头为上下文中的每个键打分，再把这些分数最大池化为每块一个分数。主注意力随后精确运行，但只在 top-16 块上，且最近的块总是保留。这样无论上下文多长，每个 query 最多只关注 2,048 个键。

收益在解码时最大，因为解码受内存带宽限制。每步仍要扫描整个上下文的索引键，但这只有每 token 每层 128 字节，是稠密注意力要读的 1,024 字节 K/V 的八分之一（FP8、4 个 KV 头 × 128 维）。随后只为选中的 2,048 个 token 读取完整 K/V。在长上下文解码下，每步 HBM 流量降到稠密注意力读取量的约 12.5%。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/minimax-m31-msa.html)

*图 1：MiniMax 稀疏注意力。每个 GQA 组的索引器选出自己的 top KV 块，该组内的每个 query 头只在这些块上做精确注意力。可逐步查看。*

### MiniMax-M3.1 架构的新变化

MiniMax-M3.1 相比上一代大幅提升了推理效率：它原生地以量化感知训练面向 NVFP4 KV 缓存，其路由 MoE 权重以 NVFP4 存储。NVFP4 专家把检查点从 451.5 GB（MiniMax-M3-MXFP8）缩小到 250.1 GB，小了 44.6%。NVFP4 KV 缓存每 token 需要 34,560 字节，而 FP8 是 61,440 字节，每 token 节省 43.75%。合在一起，在四块 NVIDIA B300 GPU、DEP4 部署、256K token 序列下，M3.1 能容纳 76 个并发序列，而使用 FP8 KV 缓存的 M3 只能容纳 28 个，同样硬件上约为 2.7×，直接提升了服务吞吐量。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/minimax-m31-gpu-memory.html)

*图 2：MiniMax-M3.1 经量化感知训练，索引器和稀疏注意力都使用 NVFP4 KV 缓存。改变 KV 缓存 dtype、并行方式、GPU 或上下文长度，即可看到能容纳多少序列。*

## 性能优化

vLLM 在多个硬件平台上都为 MiniMax-M3.1 提供了强劲性能。在 NVIDIA GPU 上，我们提供了针对 NVFP4 KV 缓存优化的内核。我们的 MSA 仓库（[vllm-project/MSA](https://github.com/vllm-project/MSA)）包含面向不同负载和操作的内核，包括 MSA 索引器预填充与解码、稀疏注意力预填充与解码，以及一个 MSA 专用 top-k 内核。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/minimax-m31-layer-kernels.html)

*图 3：Blackwell 上一个 MiniMax-M3.1 稀疏解码层在解码（M ≤ 32）时的逐内核视图。编号徽标标记本文中的各项优化；点击即可高亮其内核。*

### 针对 NVIDIA Blackwell 优化的 MSA 内核

KV 缓存以 NVFP4 存储，而 query 保持 FP8，因此无法用原生 NVFP4 Tensor Core 指令做矩阵乘。取而代之，内核把 NVFP4 KV 缓存反量化为 FP8 并运行 FP8 MMA。为了压低反量化成本，我们使用了 CUDA 13.4 新引入的 Blackwell 专用 PTX 指令 `mul.e4m3x4.e2m1x4.e4m3x4`（SASS `QMUL4`）。它用一条指令把四个 NVFP4 值乘以各自的缩放因子并产出四个 FP8 值。这比之前经 FP16 往返的路径少用很多 CUDA core 指令。结果是索引器 QK 解码内核最高加速 1.7×，稀疏注意力解码内核加速 1.3×。

### NVFP4 MegaMoE

MegaMoE 是现代专家并行（EP）部署的关键构件。我们把 DeepGEMM 的 MegaMoE 扩展到 NVFP4 精度并融合 MXFP8 共享专家，已在我们的 fork（[vllm-project/DeepGEMM](https://github.com/vllm-project/DeepGEMM)）中开源。为 MegaMoE 添加 NVFP4 支持不只是换个 dtype。相比之前的 FP8×FP4 路径，NVFP4 把每元素字节数减半、Tensor Core 吞吐量翻倍。内核的其余部分也必须随之改变，否则流水线会失衡。

其中一项改动是在 FC1 epilogue 中提前释放 TMEM 级。此前 TMEM 级要等 epilogue 结束才释放。这个等待没有必要，因为 epilogue 完全在寄存器中运行。累加器一载入寄存器、任何算术发生之前，就可以释放 TMEM。这把预填充的总内核延迟削减 20%——预填充正是 NVFP4 更快计算最能发挥作用的地方。它还让整体预填充吞吐量提升 7%。

### NVFP4 索引器 DCP（解码上下文并行）

在低延迟服务中，每块 GPU 用自己的索引头为完整上下文打分。四块 GPU 加起来，意味着每个索引器层要把完整索引缓存读四遍。索引器 DCP 转而按上下文切分工作。每块 GPU 在四分之一的页上为全部四个头打分，然后把自己的局部 top-16 经 NVLink 发给拥有该头的 GPU，由后者把候选项合并成最终的 top-16。选择仍然精确，在 4× NVIDIA GB300 GPU、512K 上下文下，索引器每个稀疏层最快提速 3.3×。

### QKV GEMM + norm + RoPE + KV 插入融合

MiniMax-M3.1 的 QKV 和索引器投影过去要把完整 QKV 张量写入 HBM，再由第二个内核读回来做 norm、RoPE 和 KV 缓存插入。我们把整条链融合为单个 GEMM 内核，其 epilogue 逐头处理 FP32 累加器：对 query 和索引 query 施加 norm 和 RoPE，把 K、V 和索引键量化为 NVFP4 并直接写入各自的缓存。QKV 张量完全不经过 HBM。在 GB300 上，512 token 以上的预填充 batch 快 1.1–1.6×，TP4 下 P50 首 token 时间（TTFT）降低约 19%。

### 面向 DSpark 起草器的 FlashInfer PrimiTS

MiniMax-M3.1 使用 DSpark 作为投机解码起草器，它运行带 4096-token 滑动窗口的非因果 GQA。此前 vLLM 用 FlashAttention 4 运行起草器，而它并未针对解码形状优化。我们切换到 FlashInfer 的 PrimiTS 后端。PrimiTS 比 FlashAttention 4 快 1.3–2×，整体前向时间削减 5%。

### NVIDIA GB300 上的智能体负载基准

vLLM 在智能体服务负载上表现出强劲性能。我们在 NVIDIA GB300 上用 SemiAnalysis AgentX 基准（详见我们的[上一篇文章](https://vllm.ai/blog/2026-09-08-vllm-agentx)）测试了 Day-0 镜像。在前沿的延迟敏感端，MiniMax-M3.1-Flash 保持每用户 418.9 tokens/s。沿前沿再往前，它让每个用户保持在 200 tokens/s 以上，同时每 GPU 服务 38.6K total tokens/s。在吞吐量端，它达到每 GPU 153.8K tokens/s，约为最具交互性点的 24×，而每个用户仍能看到约 127 tokens/s。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/minimax-m31-agentx-gb300.html)

*图 4：MiniMax-M3.1-Flash 在 NVIDIA GB300 上的 AgentX 帕累托前沿，使用 7 个投机 token 和 3.16–3.26 token 的合成接受长度（含首 token）。悬停某个点可查看其指标。*

### 针对 NVIDIA Rubin 优化的 MSA

我们也在 NVIDIA Rubin GPU 上优化了这个模型。为缓解 NVFP4 到 FP8 的转换开销，我们把 NVFP4 直接转换为 FP16，并为索引器以 FP16 运行分数 MMA。这把反量化指令减少约三分之一，而且分数变为精确值，不再为运行 FP8 MMA 而引入 E4M3 的二次舍入。

当 query 数 ≤4 时，单头索引器解码内核更进一步：用 SM107 的打包指令 `fma.rn.f32x2.f16x2` 对每个 MMA 结果只施加一次块缩放，而不是对每个 K 值施加一次。这还让每个 SM 运行三个 CTA 成为可能，从而隐藏更多延迟。Rubin 更大的共享内存（328 KB，Blackwell 为 228 KB）和更多的 Tensor Memory 列（576，Blackwell 为 512）使这一切成为可能。

最后，由于 Rubin 的 SM 比 Blackwell 多，工作规划器按 SM 数确定 tile 尺寸，使工作均匀分布到 Rubin 全部 212 个 SM 上。

预填充稀疏注意力还受益于局部域（locality domain）优化。我们通过 CUDA 虚拟内存 API 分配部分缓冲区，使 2 MB 页在两个域之间交替，组合内核把每个 tile 交给其 SM 位于持有该 tile 数据的域中的 CTA。在 Rubin 上，预填充与解码注意力内核使用每条指令 K=64 的稠密 FP8 MMA，MMA 指令数减半，并以两倍于 Blackwell 的 FP8 速率运行。

### NVIDIA Rubin 上的智能体负载基准

在 NVIDIA Rubin 上，MiniMax-M3.1-Flash 在同一基准上把前沿推得更远。在延迟敏感端，它保持每用户 724.9 tokens/s。沿前沿再往前，它让每个用户保持在 200 tokens/s 以上，同时每 GPU 服务 157.3K total tokens/s。在吞吐量端，它达到每 GPU 191.5K tokens/s，而每个用户仍能看到约 134 tokens/s，在相同每用户速率下约为 GB300 的 1.5×。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/minimax-m31-agentx-rubin.html)

*图 5：MiniMax-M3.1-Flash 在 NVIDIA Rubin 上的 AgentX 帕累托前沿。悬停某个点可查看其配置与指标。*

## AMD GPU 支持

在 AMD GPU 上，我们带来了 NVFP4 KV 缓存支持，AMD 部署也能用这种低精度格式削减 KV 缓存内存。解码方面，我们新增索引器 DCP 加速长上下文解码，以及加速低延迟推理的 mono 内核。预填充方面，序列并行与双 batch 重叠削减引擎内部通信，新的 KV 缓存布局让每个 KV 块一次传输即可搬到解码节点。MSA 与 mono 内核用 [FlyDSL](https://github.com/rocm/flydsl)（AMD 面向 GPU 内核的 Python DSL）构建，并得到了 FlyDSL 团队的帮助。

### NVFP4 MSA 内核

MiniMax-M3.1 的主注意力和索引器都以 NVFP4 KV 缓存做量化感知训练（QAT），但 CDNA4 没有反量化 NVFP4 的原生指令。为了让 MSA 内核保持快速，我们把反量化变成一次查表。E4M3 缩放因子只有 256 种可能，E2M1 幅度只有 8 种，因此我们把每个缩放后的值（已舍入到 FP8）预先算好，放进 LDS 中一张 2 KB 的表。再用一次 `v_perm_b32` 字节重排加一次处理符号位的 XOR，即可把四个 FP4 值转换为 FP8。内核还会对最多 64 个共享同一前缀的请求只反量化一次共享前缀页。这些合在一起，使稀疏解码注意力比把选中块转换为 FP8 再运行 FP8 注意力内核快最高 2.5×。

### NVFP4 索引器 DCP

我们在 AMD 上使用与 NVIDIA 相同的索引器解码上下文并行，而它在 CDNA4 上还带来一项额外收益。没有 DCP 时，TP4 下每块 GPU 用自己的索引头为完整上下文打分，索引缓存要被读四遍，还让矩阵核心利用不足。一个 DSpark-3 解码步每请求只有 4 个 query 行，只能填满 16×16×128 FP8 MFMA 的 16 列中的 4 列。有了 DCP，每块 GPU 在四分之一上下文上为全部四个头打分，于是 4 头 × 4 行填满全部 16 列。单个内核交换索引 query、为自己的块打分，并经 Infinity Fabric 把每个头的分数直接写入拥有该头的 GPU 的内存。一次设备侧握手让这一切在 HIP graph 内正常工作。拥有者随后像以前一样选出 top-16，而且由于分数与单 GPU 版本逐位一致，选择是精确的。在 4× MI355X 上，对 45 个 30K–210K token 的请求，索引器每个稀疏层最快快 2.8×。

### SP + DBO 预填充与一次读取 KV 传输

在 TP4 下，MI355X 上的长提示词预填充受通信制约——既包括节点内 GPU 之间，也包括预填充与解码节点之间。引擎内部，双 batch 重叠（dual-batch overlap，DBO）把张量并行集合通信藏到另一个微 batch 的计算之后。序列并行（sequence parallelism，SP）则削减流量本身。每块 GPU 保留四分之一的 token，注意力输出以 MXFP8 做 all-to-all 交换，使每块 GPU 对自己的 token 运行完整 `o_proj`，MoE 输出再做 reduce-scatter。这把每 GPU 每 token 每层的流量从约 36 KB 降到 20 KB，而且 norm、量化和路由器只在四分之一的 token 上运行。

更快的预填充引擎只有在 KV 缓存也能快速到达解码节点时才有意义。vLLM 逐层的 KV 缓存布局把每个 KV 块拆到 125 个小页上，每页都需要一次独立的 NIXL RDMA 读取。我们改用块外层（block-outer）布局，把每个块存成一行连续的 1.82 MB，NIXL 一次读取即可搬完。合在一起，引擎与 KV 传输的改动使 4× MI355X 上 16K+ token 的预填充 batch 快 1.8–2.1×。

### 低延迟 mono 内核

在低并发下，AMD GPU 上的解码受启动开销制约：内核启动开销比数学计算本身花的时间还多。Mono 解码把每个稀疏 MoE 解码层作为一次 FlyDSL 内核启动来运行，解决了这个问题。这一次启动覆盖从 QKV 投影、稀疏注意力到张量并行 all-reduce 和 MXFP4 MoE 的一切，取代了约 1,170 次内核启动。在 TP4 的 MI350X 上，这让解码步最快快 2.3×，并使低并发下 8K 入/1K 出的吞吐量翻倍。在一条智能体编程轨迹上，它把交互性提升 50–65%。

### AMD MI355X 上的智能体负载基准

我们的 AMD 实现同样带来强劲的性价比。在 InferenceX AgentX 基准上，MiniMax-M3.1-Flash 在前沿的延迟敏感端保持每用户 331.0 tokens/s。沿前沿再往前，它让每个用户保持在 170 tokens/s 以上，同时每美元 TCO 交付 34.6M total tokens。在成本高效端，它达到每美元 133.3M tokens，接近最具交互性点的 10×，而每个用户仍能看到约 79 tokens/s。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/minimax-m31-agentx-mi355x.html)

*图 6：MiniMax-M3.1-Flash 在 AMD MI355X 上的 AgentX 帕累托前沿，以每美元 TCO 的总 token 数计。c1 和 c4 使用 3.2 token 的合成接受长度加 7 个投机 token；其余点使用 2.45 token 加 3 个投机 token。悬停某个点可查看其指标。*

## Day-0 RL 支持

我们从 MiniMax-M3.1 的 NVFP4 检查点出发在其上运行 RL，只训练 rank-32 的 LoRA 适配器。veRL 训练器以与引擎服务相同的方式量化基础模型——路由专家用 NVFP4、其余投影用 MXFP8——并且每步之后只把适配器同步到引擎。引擎侧，专家 LoRA 运行在 FlashInfer 的 TRTLLM NVFP4 MoE 内核内部，因此基础专家仍然运行在常规服务内核上。

训练之前，我们从三个方面确认训练器与引擎一致：引擎收到的正是训练器发送的权重，两者把每个 token 路由到相同的专家（路由重放，routing replay），且两者对相同 token 给出接近的 logprob。

残余差距用 token 级重要性采样（token-level importance sampling，TIS）修正，重要性比率上限为 2。由于每个 batch 只做一次优化器步，训练器直接把 rollout logprob 当作旧 logprob，省去重新计算它们的额外前向。

在 16 块 GB300 GPU 上用 DAPO-Math-17K 训练，200 步 GRPO 把 AIME-2024 准确率从 36.3% 提升到 67.5%。同一次运行中，训练奖励从 −0.06 升至 0.67，train/rollout KL 保持低位，从 0.040 降至 0.024。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/minimax-m31-rl-training.html)

*图 7：用 veRL 在 DAPO-Math-17K 上对 MiniMax-M3.1-Flash 做 Day-0 RL（16× GB300，200 步 GRPO）：AIME-2024 准确率、训练奖励和 train/rollout KL。可用标签页切换。*

## 致谢

我们衷心感谢 MiniMax 团队开源 MiniMax-M3.1-Flash。我们也感谢 Inferact、NVIDIA 和 AMD（mono 内核由 Hongxia Yang 完成，另有 Felix Marty、Andy Luo、Felix Li、Hattie Wu、Gilbert Lei 和 Peng Sun）为 vLLM 交付该模型的 Day-0 支持，并感谢 FlyDSL 团队对 AMD 内核的帮助以及 vLLM 社区。
