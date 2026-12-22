---
title: "vLLM 对 Mistral Large 4 的 Day-0 支持"
title_en: "Day 0 support for Mistral Large 4 on vLLM"
date: 2026-10-29
source: https://vllm.ai/blog/2026-10-29-mistral-large-4
crawled: 2026-12-22
translated: 2026-12-22
---

# vLLM 对 Mistral Large 4 的 Day-0 支持

> 原文：[Day 0 support for Mistral Large 4 on vLLM](https://vllm.ai/blog/2026-10-29-mistral-large-4) · vLLM 博客

作者：Mistral 和 vLLM 团队

[#model-support](https://vllm.ai/blog/tags/model-support)[#speculative-decoding](https://vllm.ai/blog/tags/speculative-decoding)[#disaggregated-serving](https://vllm.ai/blog/tags/disaggregated-serving)

我们很高兴宣布 vLLM 对 **Mistral Large 4** 的 Day-0 支持。Mistral Large 4
是 Mistral 新的前沿级原生混合专家（MoE）多模态模型。它把 DeepSeek 风格的稀疏注意力栈
（MLA 加 DSA top-k 索引器）与若干新架构特性相结合：跨层 KV 共享、NoPE 层、SSMax 和 LeRoPE。
它内置 DSpark 投机解码起草器（drafter）和 Pixtral 视觉编码器。

支持它远不止加一个模型文件。ML4 运行在 vLLM 的 model runner V2（MRV2）上，
使用可断点（breakable）CUDA graph。它的构件位于新的 `vllm/models/mistral/` 包中，这项工作
还产出了对解码上下文并行（DCP）、预填充上下文并行（PCP）、DSpark、基于 NIXL 的分离式服务和
HiSparse 主机内存 KV 卸载的通用改进。

## 亮点

- **架构：**72 层 MoE，128 个路由专家（top-4）加 1 个共享专家，隐藏维度 6144。
  注意力为 MLA（KV LoRA 秩 512，RoPE 维度 64），配一个每 query 选出 top 2048 键的
  DSA 稀疏索引器。总计 1 万亿参数，每 token 激活 490 亿（含嵌入和输出层为 520 亿）。
- **检查点：**FP8（分块缩放权重）和 NVFP4（NVFP4 专家、FP8 注意力/共享专家）。
  两者默认都使用 FP8 潜在 KV 缓存（`fp8_ds_mla`）。
- **多模态：**用于图像输入的 Pixtral 视觉编码器，支持每个提示词多张图像。
- **投机解码：**内置 DSpark 起草器（3 个滑动窗口 MLA 层，深度 3）每步接受约 2.9 个
  token，在 TP8 上带来约 2× 输出吞吐量。
- **长上下文：**DCP 在 TP8 上带来约 7.9× 的 KV 容量。PCP+DCP 预填充把首 token 时间
  （TTFT）最多缩短 1.6×。DSpark 在两者之下都能工作。
- **分离式服务：**基于 NIXL 的预填充/解码（P/D）分离，支持 DP/EP、TP 和 PCP×DCP 预填充
  节点，两端都带 DSpark。
- **HiSparse：**主机内存稀疏 KV 卸载，现已支持跨层 KV 共享。
- **AMD：**在 AMD Instinct MI350 系列 GPU 上随 ROCm 提供 Day-0 支持，包括 DSpark、
  图像输入和带 MXFP4 专家的专家并行。

## 用法

Mistral Large 4 支持随 `vllm/vllm-openai:mistral-large-4` Docker 镜像发布，该镜像还
包含 `mistral-common` 1.13。以下命令在该镜像内运行 `vllm serve`：

```
docker pull vllm/vllm-openai:mistral-large-4
```

**8 卡 GPU 上的 FP8：**

```
vllm serve mistralai/Mistral-Large-4-1T-A52B \
  --tensor-parallel-size 8 \
  --speculative-config '{"method": "dspark", "num_speculative_tokens": 3}' \
  --tool-call-parser mistral --enable-auto-tool-choice \
  --reasoning-parser mistral
```

**4 卡 GPU 上的 NVFP4**（Blackwell；8 卡 GPU 请用 `--tensor-parallel-size 8`）：

```
vllm serve mistralai/Mistral-Large-4-1T-A52B-NVFP4 \
  --tensor-parallel-size 4 \
  --speculative-config '{"method": "dspark", "num_speculative_tokens": 3}' \
  --tool-call-parser mistral --enable-auto-tool-choice \
  --reasoning-parser mistral
```

NVFP4 没有用质量换速度。在多模态、长上下文、智能体编程、业务自动化和网络安全的各项
评测中，它与 FP8 的差距保持在每项任务 2.1 分以内，平均差异为 −0.3 分。token 消耗也
相当：平均补全 token 数与 FP8 保持在约 4% 以内。它还更快、更轻：在 TP8 下，不带投机
解码时 NVFP4 每 token 解码比 FP8 快 1.08–1.19×（带 DSpark 时 1.18–1.22×），并能容纳
约 1.5× 的 KV 缓存。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/ml4-nvfp4-quality.html)

\*核心评测上 FP8 与 NVFP4 的分数和 token 消耗对比。误差条为 bootstrap 估计的 95% 置信区间。在所有领域——包括多模态推理（GDP.pdf、MathVision）、长上下文（Graphwalks 512k）、编程智能体（DeepSWE、SWE-bench Pro、Terminal-Bench 4）、业务自动化（AutomationBench）和网络安全（CyberGym）——NVFP4 检查点都与 FP8 行为一致。

**长上下文（DCP）。**加上 `--decode-context-parallel-size 8` 即可把潜在 KV 缓存分片到
8 个 rank。它需要默认的 FP8 KV 缓存。

**多模态。**传入 `--limit-mm-per-prompt '{"image": N}'` 即可允许每个提示词最多 N 张图像。

多节点、P/D 分离及其他已测试配置，见
[Mistral Large 4 配方](https://recipes.vllm.ai/mistralai/Mistral-Large-4-1T-A52B)。

## 实现细节

### 模型架构

| 组件 | Mistral Large 4 |
| --- | --- |
| 层数 / 隐藏维度 / 头数 | 72 / 6144 / 64 |
| 注意力 | MLA，无 query LoRA，KV LoRA 秩 512，RoPE 维度 64 |
| 稀疏注意力 | DSA 索引器，top-k 2048，32 个索引头；44 层拥有索引器，28 层复用最近的更早索引器层的 top-k |
| 位置编码 | YaRN + LeRoPE（逐频率可学习的缩放）；每 4 层有一层是 NoPE |
| query 缩放 | 每个注意力层和索引器都使用 SSMax（长度相关的 query 缩放） |
| KV 共享 | 9 层（39、43、…、71）读取第 35 层的潜在缓存（每 4 层一个） |
| MoE | 第 0 层稠密；第 1–71 层：128 个专家，top-4，1 个共享专家 |
| 输出 | logit 软上限 30 |
| 视觉 | Pixtral 编码器（30 层，隐藏维度 2048，patch 14） |

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/ml4-arch-explorer.html)

\*72 个解码层：每 4 层有一层是 NoPE，28 层复用最近的先行索引器层的 top-k，NoPE 层 39–71 读取第 35 层的潜在 KV，只有第 0 层是稠密的。\*

在 vLLM 中支持每个部分所需的工作：

**稀疏 MLA + DSA 索引器。** ML4 复用 vLLM 的稀疏 MLA 栈（使用 `fp8_ds_mla` 潜在缓存的
FlashMLA sparse，加上带 FP8 索引器缓存的稀疏索引器）。ML4 特有的差异叠加其上：复用最近的
更早索引器层 top-k 的共享索引器层、带自己 SSMax 的索引器，以及 NoPE 层上的 NoPE 索引器。
每 token，KV 缓存存储 47,136 字节：MLA 潜在 41,328 字节，索引器 5,808 字节。

**跨层 KV 共享。** 九个 NoPE 层读取第 35 层写入的潜在 KV，而不写自己的。我们为
`MLAAttention` 和 `AttentionLayerBase` 添加了 `kv_sharing_target_layer_name`。消费层跳过
缓存写入，V2 runner 会把它们解析到目标层的 KV 缓存规格。消费层不占 KV 内存：72 层中有
63 层拥有缓存。这是模型无关的，正在
[vllm#64095](https://github.com/vllm-project/vllm/pull/64095) 上游化。

**NoPE、SSMax 和 LeRoPE。** NoPE 层被表示为零 RoPE 维度的 MLA，因此它们使用相同的内核
和缓存布局。LeRoPE 被折叠进 YaRN 频率。SSMax 被融合进 MLA RoPE 内核（见下文的融合）。

**一个 Mistral 模型包。**这次移植没有往 `deepseek_v2.py` 里加标志，而是构建在
`vllm/models/mistral/` 下可复用的 Mistral 组件之上：注意力、索引器、SSMax、MLP、MoE、
融合算子和一个逐层规格（`common/layer_spec.py`）。ML4 模型本身是
`vllm/models/mistral_large4/nvidia/model.py`，DSpark 起草器位于其旁（`dspark.py`）。
逐层特性（RoPE/NoPE、索引器拥有者/共享者、KV 拥有者/消费者）来自由 `params.json` 构建
的层规格，而不是共享代码中模型特定的分支。

**Model runner V2。** ML4 只在 MRV2 上运行。V2 注意力工具会发现 KV 共享层并查找其目标
规格。DSpark 插入 V2 的 DFlash/DSpark 投机器（speculator）。

**可断点 CUDA graph 与融合。** ML4 不使用 `torch.compile` 运行。它使用可断点 CUDA graph，
对该架构自动启用（文本模型位于多模态包装器内时同样如此）。相比 eager 模式，这带来约 6×
的加速。手写的融合取代了编译器本要做的事，同时开启了进一步的优化：

- 第一轮：SSMax、MLA RoPE + SSMax、索引器 Q 路径和索引器 K 路径。这些把解码 TPOT 削减
  8–10%。
- 解码轮：FP32 路由器 GEMM、索引器 query 的一次启动 Triton LayerNorm、单个 FlashInfer
  内核完成 all-reduce + 残差 + RMSNorm，以及索引器 K 直接写入 FP8 缓存。在 TP8 FP8 下，
  c1 TPOT 从 10.22 降到 9.00 ms（−12%），c8 从 16.01 降到 15.08 ms。

### 长上下文：解码与预填充上下文并行

**DCP。** MLA 只有一个潜在 KV 头，因此在 TP 下缓存会在每个 rank 上复制。DCP 转而按
token 分片。在 TP8 下，DCP8 把 KV 容量从 2.38M 提升到 18.88M token（FP8），从 3.60M
提升到 28.76M token（NVFP4）。

![8x GB300 上的长上下文容量：TP8 对比 TP8 DCP8](https://vllm.ai/blog-assets/figures/2026-10-29-mistral-large-4/long_context_capacity.png)

8x GB300 上的长上下文容量：TP8 对比 TP8 DCP8

*在 8× GB300 上用 ML4 NVFP4、TP8 对比 TP8 DCP8 时，KV 缓存能容纳的并发 128k / 256k / 1M token 请求数：floor(KV 池 / 输入长度)——3.60M 与 28.76M token，gpu-memory-utilization 0.85。*

开箱即用时，稀疏 MLA 下的 DCP 每个解码步要付出一大笔固定成本。60k 上下文的 profile 显示
每步约 7 ms 的 DCP 专属工作：

- LSE 与索引器 top-k 候选的 NCCL all-gather（44 个索引器层）；
- reduce-scatter；
- 稳定的 top-k 合并；
- query 收集；
- 小型掩码内核与启动间隙。

我们用以下方式替换：

- **a2a combine**（用于 FlashMLA sparse，已合并为 [vllm#61285](https://github.com/vllm-project/vllm/pull/61285)）：
  用对称内存 all-to-all 的 LSE 合并取代 all-gather + reduce-scatter。ML4 默认使用它。
- **直接 top-k 交换：**每个 rank 把打包的 (score, id) 候选推入对端 rank 的对称内存收件箱，
  选择器就地读取。这取代了每个索引器层的一次 NCCL all-gather 和一趟 6 遍的基数选择。
- **top-k 压缩：**对 32+ token 的 batch，每个 rank 压缩其有效的 top-k 槽位，并用
  `topk_length` 约束内核，而不是扫描填满 `-1` 的 2048 个槽位。在 5k token 的预填充
  profile 中，注意力从 165 ms 降到 38 ms。
- 一个融合内核消除空行（即某个 query 的 top-k 槽位一个都不拥有的 rank）。

DCP 专属开销降到每步 3.2 ms。加上解码融合，在 TP8 DCP8 FP8（60k 输入 / 1k 输出）下：

|  | 之前 | 之后 |
| --- | --- | --- |
| c1 TTFT p50 | 6.89 s | 4.73 s |
| c1 TPOT p50 | 17.82 ms | 12.50 ms |
| c64 输出 tok/s | 139.1 | 204.0 (+47%) |

![集合通信移植前后的 DCP8](https://vllm.ai/blog-assets/figures/2026-10-29-mistral-large-4/dcp_before_after.png)

集合通信移植前后的 DCP8

*TP8 DCP8（60k 输入 / 1k 输出，无投机解码）下 TTFT 与 TPOT p50 随并发的变化，DCP 集合通信移植与解码融合之前（a2db3f0b9d）与之后（bbe5926511）。*

这些 DCP 优化随 Mistral Large 4 的 Day-0 支持一同发布。

**何时使用 DCP。** DCP 用每步延迟换 KV 容量。在同样的 8x GB300 NVFP4 部署与负载（无投机
解码）下，DCP8 每 token 解码比 TP8 慢约 16–28%：c1 TPOT 在 8k 输入时为 11.1 对 8.7 ms，
60k 时为 11.4 对 9.1 ms。当并发请求不超过 128 个、长度 8k–60k token 时，TP8 的 3.6M
token 池从不是瓶颈，因此 TP8 在那里吞吐量更高。一旦 KV 成为限制——极长上下文，或大量并发
的长生命周期会话——DCP8 就划算。在我们的智能体 P/D 运行（约 100k token 会话）中，
TP4 DCP4 解码节点在 32 个会话时把 TTFT 保持在 0.7 s，而普通 TP4 解码节点的 KV 耗尽、
TTFT 升到 15 s。

**PCP + DCP 预填充。**对长提示词，PCP 把一个提示词的 token 切分到各 rank。PCP+DCP 现在
可以在 ML4 上配合 CUDA graph 工作，包括 DCP > PCP 和 DSpark。两项修复让它可行：

- 在 PCP 下，MLA KV 缓存写入先跨 PCP rank 对其输入做 all-gather，而这次 gather 依赖于
  batch 的预填充/解码划分。在分段图中捕获时，这个划分在捕获时刻被冻结。现在只有 gather
  作为 eager 断点运行、写入固定大小的缓冲区，缓存写入本身留在图中。
- DCP 组的 rank 顺序与集合通信返回数据的顺序保持一致。

在 TP1×PCP4×DCP4 上开启图后，GSM8K-200 从 0.315 升至 0.975；加上 DSpark 达到 0.980。
作为 P/D 预填充节点，PCP4×DCP4 给出了我们测得的最低 TTFT（见 P/D 一节）。

### DSpark 投机解码

ML4 在检查点内置了 DSpark 起草器（`mtp_dspark.*` 张量和 `params.json` 中的 `mtp` 块）。
DSpark 是一个并行式起草器：一个小型非因果 transformer 在一次前向中提出一个块的全部草稿
位置。它以从目标层 1、18、36、54 和 71 引出的隐藏状态为条件。ML4 的起草器新增：

- **RNN 马尔可夫头：**一个门控循环状态（秩 512）跨草稿位置运行，使每个位置的 logits
  依赖于之前起草的 token；
- **位置专属的 mask 输入：**每个草稿槽位获得自己的可学习输入嵌入，而不是一个共享的
  mask token；
- **滑动窗口 MLA 草稿层：**3 个带 2048-token 窗口和 BF16 KV 缓存的 MLA 层，位于自己的
  KV 缓存组。Triton MLA 后端为它们增加了滑动窗口解码。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/ml4-dspark-steps.html)

\*一个 DSpark 步：目标层的引出喂给草稿的上下文 K/V，[anchor, mask\_1, mask\_2] 块一次通过 3 个滑动窗口 MLA 层，RNN 头依次发出 3 个草稿 token，再由目标模型验证。\*

用 `--speculative-config '{"method": "dspark", "num_speculative_tokens": 3}'` 启用。

**结果。**TP8、200 个真实提示词、贪心（temperature 0）、最多 512 个输出 token：

|  | FP8 基线 TPOT | FP8 DSpark TPOT (AL) | NVFP4 基线 TPOT | NVFP4 DSpark TPOT (AL) |
| --- | --- | --- | --- | --- |
| c1 | 8.84 ms | 3.50 ms (2.90) | 8.21 ms | 2.95 ms (2.93) |
| c8 | 15.28 ms | 7.08 ms (2.85) | 12.85 ms | 5.80 ms (2.86) |
| c32 | 29.92 ms | 11.57 ms (2.85) | 25.38 ms | 9.80 ms (2.86) |

上表使用贪心解码。带采样时接受度依然接近：temperature 1.0 / top-p 0.95 下，并发 8 时
AL 约 2.8。更高温度下，请在投机配置中设置 `"draft_sample_method": "probabilistic"`：
T=1.5 时它把 AL 从 2.04 提高到 2.36–2.53（吞吐量 +12–22%）。得益于标准拒绝采样，两种
模式都是无损的。

相同并发下，DSpark 把输出吞吐量在 FP8 上提升 1.9–2.1×，在 NVFP4 上提升 1.9–2.2×。
它不会改变模型的生成内容：每个草稿 token 都与目标模型核对，我们也做了实证检查。让基础
模型为 DSpark 的输出重新打分时，它们与模型自身贪心选择的吻合频率和基础模型自身输出一样
高。在 GSM8K（1,319 题）上，FP8 不带 DSpark 得 0.909，带 DSpark 得 0.918。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/ml4-dspark-pareto.html)

\*每 GPU 输出 tok/s 对每用户 tok/s（1000 / TPOT p50），虚线为不带 DSpark，实线为带 DSpark（深度 3）。Short：上表中的 200 提示词 TP8 运行。8k / 32k / 60k：ML4 NVFP4 共置于 8× GB300，TP8 与 TP8 DCP8，`vllm bench serve` 使用真实文本提示词和 1k 输出 token；60k 下只有 DSpark 运行存在。\*

**DSpark + DCP。**在这项工作之前，滑动窗口 MLA 草稿无法在 DCP 下运行。现在草稿的小窗口
缓存（3 层 × 约 2k token，每请求约 7 MB）在每个 DCP rank 上复制，而目标缓存保持 DCP
分片。这将既有支持（vllm#56723）扩展到了窗口化 MLA 草稿。在 TP8 DCP8、60k 上下文下，
c1 TPOT 从 11.82 降到 5.22 ms（2.26×，AL 2.85），GSM8K-200 保持 0.965。代价是 KV
容量：DCP8 下每个 64-token 草稿块持有一个块 ID，其目标页覆盖 512 token。在 64k 上下文
下，容量降至纯 DCP8 的约 0.69×。在平均上下文低于约 99k、`max_num_seqs` 为 128 时，这个
限制不会生效。

**P/D 中的 DSpark。**DCP 预填充节点可以交接给 TP 解码节点，两端都带 DSpark。NIXL 从一个
预填充 rank 拉取复制的草稿窗口，并按 DCP 切片拉取目标 KV。任何 P/D 布局下接受度都相同：
8k / 32k / 60k 输入时约 2.98 / 2.86 / 2.78。

滑动窗口 MLA 草稿层和 DCP 下的 DSpark 正在
[vllm#63795](https://github.com/vllm-project/vllm/pull/63795) 和
[vllm#63796](https://github.com/vllm-project/vllm/pull/63796) 中上游化。

### 基于 NIXL 的分离式服务

我们在 4+4 GB300 GPU（一台 NVL72 机架）上用 NIXL 对 1P1D 做了基准测试。设置：

- 两侧都带 DSpark 的 NVFP4，全程 CUDA graph，无前缀缓存；
- 使用定长提示词的 `vllm bench serve`：每种输入长度 320 个互不相同的单轮对话提示词，
  分别精确为 8,192 / 32,768 / 60,000 token。每个提示词是一段自然文本段落（WikiText-2
  与 GSM8K 题目）加一个问题，提示词之间无共享前缀，以 token ID 发送；
- 每请求 1,024 个输出 token（贪心，忽略 EOS）；
- 一次并发扫描和一次固定 QPS 扫描。

所有配置经代理在 GSM8K-200 上得分 0.965–0.980，NIXL 传输零失败，请求零失败。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/ml4-pd-pareto.html)

\*每 GPU 输出 tok/s 对每用户 tok/s，4+4 GB300 上的 1P1D。实线为并发扫描；空心/点状标记为固定 QPS 扫描。\*

在给定最低每用户速度下的最佳每 GPU（8 卡）输出 tok/s：

| P → D | 8k，≥40 tok/s/用户 | 8k，≥100 | 32k，≥40 | 32k，≥100 | 60k，≥40 / ≥100 | c1 TTFT 8k / 32k / 60k |
| --- | --- | --- | --- | --- | --- | --- |
| P DP4/EP → D DP4/EP | **718.2** | 176.7 | 202.6 | 139.2 | **108.8** | 0.49 / 1.90 / 3.65 s |
| P DP4/EP → D TP4 | 459.2 | **194.2** | **205.2** | **150.0** | 107.2 | 0.46 / 1.88 / 3.66 s |
| P PCP4×DCP4 → D TP4 | 350.6 | 192.6 | 91.5 | 91.5 | 49.8 | **0.35 / 1.37 / 2.57 s** |
| P TP4 → D TP4 | 259.2 | 185.3 | 62.8 | 62.8 | 32.3 | 0.52 / 2.07 / 4.02 s |

## AMD

Mistral Large 4 从 Day 0 起即可在 AMD Instinct MI350 系列 GPU 上随 vLLM 的 ROCm 构建
运行。稀疏 MLA 运行在 AITER 的 MLA 解码内核上，DSA 索引器运行在 AITER 的 gfx950 索引器上。

**MXFP4 专家。**在 ROCm 上，路由专家以 OCP MXFP4 运行在 AITER 的融合 MoE 上。有两种
获得方式：

- **AMD Quark MXFP4 检查点**（[Mistral-Large-4-1T-A52B-Quark-MXFP4](https://huggingface.co/amd/Mistral-Large-4-1T-A52B-Quark-MXFP4)）。Quark 只对路由专家
  重量化，采用静态权重、动态激活缩放。注意力、共享专家、稠密前馈层、路由器、输出头、视觉
  编码器和 DSpark 起草器保持原始精度。检查点从约 1,061 GB 缩小到 578 GB，因此可在四块
  MI350 系列 GPU（每块 288 GB）上服务。服务命令、评测结果和复现配方见模型卡。
- **加载时对 FP8 检查点重量化**（`VLLM_FP8_MOE_REQUANT=mxfp4`）。专家在加载时逐层转换，
  峰值内存因此低到 TP4 也够用。TP8 下每 GPU 的专家权重从约 125 降到 69 GiB，在 1–64
  并发请求下输出吞吐量比服务 FP8 专家高 22–71%。`VLLM_FP8_MOE_REQUANT_ACT` 设定 MXFP4
  专家计算所用的激活格式：`a8w4`（FP8 激活，默认）或 `a4w4`（MXFP4 激活）。

无论哪种方式，一个 8 卡 GPU 节点都能服务两个 TP4 副本，每个副本在同样四块 GPU 上留给
KV 缓存和激活的 HBM 约为 FP8 专家情形的 6×。

**功能。**ROCm 上支持 TP8 与 TP4、专家并行、经 Pixtral 编码器的图像输入，以及使用检查点
内置起草器的 DSpark 投机解码。在 TP4、FP8 KV 缓存的 MI350X 上，DSpark 在真实提示词上
每步接受 3.1 个 token，单请求时每 token 解码延迟降低 2.7×，8 请求 1.9×，32 请求 1.8×
（输出吞吐量 2.1×、1.6× 和 1.4×）。ROCm 上潜在 KV 缓存默认为 FP8（E4M3），给出 bf16
的 1.86× KV 容量；可用 `--kv-cache-dtype bfloat16` 退出。

**AITER。**`VLLM_ROCM_USE_AITER=1` 让 vLLM 的热路径运行在 AITER（AMD 的内核库）上：
融合 MoE（MXFP4 专家跑在两段式 FlyDSL 内核上）、block-FP8 与 bf16 GEMM、MLA 解码内核、
RMSNorm 和张量并行定制 all-reduce。ROCm 镜像随附该模型 MoE 与 GEMM 形状的 AITER 调优
表，AITER 在启动时与自带的合并；TP4 下它们在 1–8 并发请求时把输出吞吐量提升 9–16%。
另有两个设置可再加分：`VLLM_ROCM_USE_AITER_TRITON_SPARSE_MLA=1` 让稀疏 MLA 运行在
AITER 的 Triton 内核上，`AITER_CUSTOM_AR_MAX_SIZE=134217728` 让大型预填充步的
all-reduce（最大 128 MiB）保持在 AITER 的定制 all-reduce 上。两者合计在 TP4 下再提升
输出吞吐量 2–5%，并把首 token 时间降低 5–7%。下面两条命令把三项全部设置。

**专用解码。**对延迟敏感的服务，`--additional-config '{"decode_backend": "latency_specialized"}'`
把 1、2 或 4 请求解码步的每个 MoE 层作为一次持久 FlyDSL 内核启动运行。这次启动融合了
注意力、索引器、路由器、MXFP4 专家和两次张量并行 all-reduce。在 TP4 的 MI350X 上，与
同样 GPU 上 vLLM 的标准解码相比，它把单请求每 token 解码延迟降低 1.5×、四请求 1.1×。
它与 DSpark 可组合：单个请求的验证块运行在融合内核上，每 token 延迟比无投机标准解码低
2.9×。更大的 batch 和预填充走标准路径。它运行在默认 FP8 KV 缓存上，要求 TP4 和
`VLLM_FP8_MOE_REQUANT_ACT=a4w4`，否则拒绝启动并给出原因。该内核改编自 ROCm ATOM 的
GLM-5.2 融合解码。

**在 MI350 系列上服务。**以下两条命令都启用 AITER 并在加载时把 FP8 专家重量化为 MXFP4：

```
# TP8, one replica per node
VLLM_ROCM_USE_AITER=1 VLLM_FP8_MOE_REQUANT=mxfp4 VLLM_FP8_MOE_REQUANT_ACT=a8w4 \
VLLM_ROCM_USE_AITER_TRITON_SPARSE_MLA=1 AITER_CUSTOM_AR_MAX_SIZE=134217728 \
vllm serve mistralai/Mistral-Large-4-1T-A52B --tensor-parallel-size 8 \
  --speculative-config '{"method": "dspark", "num_speculative_tokens": 3}' \
  --tool-call-parser mistral --enable-auto-tool-choice --reasoning-parser mistral

# TP4 with the specialized decode, for few concurrent users; two replicas per node (second on GPUs 4-7)
VLLM_ROCM_USE_AITER=1 VLLM_FP8_MOE_REQUANT=mxfp4 VLLM_FP8_MOE_REQUANT_ACT=a4w4 \
VLLM_ROCM_USE_AITER_TRITON_SPARSE_MLA=1 AITER_CUSTOM_AR_MAX_SIZE=134217728 \
vllm serve mistralai/Mistral-Large-4-1T-A52B --tensor-parallel-size 4 \
  --additional-config '{"decode_backend": "latency_specialized"}' --max-num-seqs 64 \
  --speculative-config '{"method": "dspark", "num_speculative_tokens": 3}' \
  --tool-call-parser mistral --enable-auto-tool-choice --reasoning-parser mistral
```

### ROCm 实现细节

**AITER 上的稀疏 MLA。**在 ROCm 上，ML4 的稀疏 MLA 运行在 `ROCM_AITER_MLA_SPARSE`
后端上。索引器的 top-2048 位置被转换为全局缓存槽，每个 query token 成为槽流（slot
stream）中独立的一项。AITER 的 MLA 解码内核随后以持久模式读取该流，并使用预先构建的
工作切分元数据来均衡各 CU 的负载。AITER 的 MLA 内核要求头数是 16 的倍数：TP4 恰好给每块
GPU 分到 ML4 的 64 个头中的 16 个，而 TP8 的 8 个头要填充到 16。
`VLLM_ROCM_USE_AITER_TRITON_SPARSE_MLA=1` 改用 AITER 的 Triton 稀疏 MLA 内核，它不需要
头填充，也不需要 query 的单独 FP8 拷贝。bf16 缓存上的 NoPE 层没有 AITER 内核可读的
RoPE 部分，因此运行在 vLLM 的 ragged Triton 稀疏注意力内核上。

**AITER 上的 DSA 索引器。**一个融合 Triton 内核用单一缩放把每个索引键量化为 FP8 并写入
索引器缓存，每 token 每索引器层 132 字节。缓存块内的键以 16×16 tile 存储，正是 AITER
分页读取器期望的布局。一条统一的布局规则由写入者和所有读取者（插入、预填充收集和分页
logits）共享，因此它们不会不一致。预填充分数运行在 AITER 的 `fp8_mqa_logits` 上，解码
分数运行在 AITER 的分页 MQA-logits 内核上，两者都读取 FP8 键。top-2048 在形状受支持时
来自 AITER 的索引器 top-k，否则来自 vLLM 的 `top_k_per_row`。共享索引器层复用最近的更早
索引器层的 top-k，与其他平台一致。

**FP8 潜在缓存。**ROCm 没有 `fp8_ds_mla` 布局，因此当检查点要求 FP8 KV 缓存时，ROCm
改用普通的 E4M3 缓存。全部 576 个潜在维度（512 个 NoPE 和 64 个 RoPE）以单一
per-tensor 缩放的 FP8 存储，每 token 每层 576 字节，而 `fp8_ds_mla` 为 656、bf16 为
1,152。query 也量化为 FP8，因此 AITER 的内核运行 FP8 × FP8。算上 63 个拥有缓存的层加
索引器，一个 token 占 42,096 字节，bf16 为 78,384：即 AMD 一节中的 1.86× KV 容量。

**加载时的 MXFP4 专家，一次一层。**设置 `VLLM_FP8_MOE_REQUANT=mxfp4` 时，检查点加载器
不变：仍然加载带块缩放的 block-FP8 专家权重。这些参数从 meta 设备起步，逐层加载器一次
物化一层。某一层的专家一加载完，每个专家就被反量化为 bf16 再重量化为 MXFP4（E2M1 数值，
每 32 个值一个 E8M0 缩放），随后释放该层的 FP8 拷贝。峰值内存即 MXFP4 模型加一层的 FP8
专家，这正是让 1T 模型能装进四块 GPU 的关键。权重误差与把 bf16 权重直接量化为 MXFP4
大致相同。之后专家运行在 AITER 的融合 MoE 上：`a8w4` 用 FP8 激活的两段式 FlyDSL 内核，
`a4w4` 用 MXFP4 × MXFP4。

**专用解码：每层一次持久内核。**设置 `decode_backend=latency_specialized` 时，1、2 或
4 个请求的纯解码步（或单个请求的 DSpark 验证块）把 71 个 MoE 层的每一个都作为一次
FlyDSL 内核启动运行。该启动使用 256 个 CTA，全部同时驻留在 GPU 的 256 个 CU 上。其内部
运行：

- 输入 norm、带 SSMax 和 LeRoPE 的 query 与潜在 KV 投影；
- 完整的 DSA 索引器：投影、键缓存写入、打分和精确的 top-2048；
- 在潜在缓存上做稀疏 MLA，以 bf16 或 FP8 就地读取；
- 输出投影、softmax top-4 路由器，以及共享与路由 MXFP4 专家。

嵌入、稠密的第 0 层和最终 norm 仍留在 vLLM 的模块上。

两次张量并行 all-reduce 都在内核内、经四块 GPU 之间的 peer 内存完成，因此一层就是一次
启动、没有主机往返。这些内核为 1、2、4 行构建——正是 vLLM 完整的 CUDA graph 捕获尺寸
——并在这些图中重放。其他任何步都运行 vLLM 的层：预填充、混合 batch、更宽的 batch。
该内核改编自 ROCm ATOM 的 GLM-5.2 融合解码，并为 ML4 的层类型做了扩展：

- 无 query LoRA；
- query 和索引 query 上的 SSMax；
- softmax 路由；
- NoPE 层；
- 读取第 35 层潜在缓存的 KV 共享层；
- 索引共享层。

**快速失败（fail-stop）。**等待对端 GPU 的持久内核绝不能挂死服务器。每个内核内等待都在
10 秒后放弃，而放弃会在每个 rank 上置一个黏性故障字，立即结束其他 rank 的等待。每次前向
之后，在计算 logits 之前有一个设备侧断言检查该故障字。若故障字被置位，该步的剩余工作
不会运行，worker 中止、引擎停止，因此失败步的任何 token 都不会到达客户端。该检查每次
启动约花费 1 µs。

该路径还是默认拒绝（default-deny）的。如果部署使用了内核不支持的任何东西，启动会失败
并给出一条列出全部原因的错误，而且在任何集合通信运行之前，所有 TP rank 都对每项检查
达成一致。不支持的特性包括其他 TP 尺寸、专家或上下文并行、LoRA、KV 连接器、其他投机
方法，以及未以 `a4w4` 存储的专家。

## TPU

Mistral Large 4 **从 Day 0 起即可在 TPU v7x 上运行**，使用 `vllm-torchtpu`，包括对
Pixtral 视觉编码器的支持。我们验证过的配置在 16 个 TPU v7x 芯片上组合了主机内张量并行
与跨主机数据并行加专家并行。

**在 TPU v7x 上服务：**以下命令在单台主机上启动一个数据并行 worker：

```
vllm serve mistralai/Mistral-Large-4-1T-A52B \
  --tensor-parallel-size 8 --data-parallel-size 4 --data-parallel-size-local 1 \
  --data-parallel-start-rank "$TPU_WORKER_ID" \
  --data-parallel-address "$HEAD_IP" --data-parallel-rpc-port 29696 \
  --enable-expert-parallel --enable-ep-weight-filter \
  --dtype bfloat16 --kv-cache-dtype fp8_e4m3
```

TPU 实现依赖 `vllm-torchtpu` 的稀疏 MLA 与 DSA 索引器 Pallas 内核，并为 MLA 扩展了
跨层 KV 缓存共享。我们把 MLA 潜在 KV 缓存存为 FP8，并支持稠密线性投影的 FP8 权重与
激活量化。路由专家使用仅权重 FP4 量化（W4A16）。

## HiSparse：主机内存稀疏 KV 卸载

稀疏注意力每个 query 只读取 2048 个键，因此长请求的大部分 KV 无需驻留 GPU 内存。
HiSparse 把完整潜在 KV 保存在锁页主机内存中。它维护一个常驻 GPU 工作集加一个每请求热
缓冲，未命中时从主机拷贝选中的行。用 `HiSparseConnector` 启用：

```
--kv-transfer-config '{"kv_connector": "HiSparseConnector", "kv_role": "kv_both",
                       "kv_connector_extra_config": {"host_pool_gib": 440}}'
```

**已知问题。**当张量并行组位于单节点时，还需设置 `VLLM_FLASHINFER_ALLREDUCE_BACKEND=trtllm`。
默认的单节点 FlashInfer all-reduce（MNNVL）在 HiSparse 把 KV 溢出到主机后，可能以
`CUDA error: unspecified launch failure` 使引擎崩溃
（[vllm#64327](https://github.com/vllm-project/vllm/issues/64327)）。修复见
[flashinfer#7782](https://github.com/flashinfer-ai/flashinfer/pull/7782)。

对 ML4，我们让 HiSparse 支持**跨层 KV 共享**。九个消费层绑定到第 35 层的常驻视图和主机
拷贝，只保留自己的热缓冲和 LRU（各有自己的索引器）。没有任何内容被复制，也不需要环境
变量。与物化共享层相比，同样的主机池能多容纳 14.3% 的 token。我们还修复了：

- 从多模态模型的文本配置读取 `index_topk`；
- CUDA graph 捕获期间的双份主机镜像。

**容量。**在单个 GB300 节点（TP4、NVFP4）上，四个 TP rank 共享一个去重后的主机池，
因此 `host_pool_gib` 是总量。使用 440 GiB 池时，HiSparse 启动时准入 8.77M KV token，
稳态最多保持 11.25M，而仅 GPU 上为 1.97M（4.5× 到 5.7×）。GSM8K-200 不变（两者均
0.975），大海捞针在约 98k（10/10）和约 248k（5/5）token 下通过。

![HiSparse KV 容量](https://vllm.ai/blog-assets/figures/2026-10-29-mistral-large-4/hisparse_capacity.png)

HiSparse KV 容量

*单个 GB300 节点上一台 TP4 服务器的 KV token 容量（NVFP4、max\_model\_len 262k、前缀缓存关闭）：仅 GPU 为 1.97M token；使用 HiSparse 和四个 TP rank 共享的 440 GiB 主机池时，启动准入 8.77M（4.5×），稳态最高 11.25M（5.7×）。复用第 35 层 KV 的层在主机上只存储一次。*

## 基于 SkyRL 的 Day-0 RL 支持

我们还在 [SkyRL](https://github.com/NovaSky-AI/SkyRL) 中为 Mistral Large 4 启用了
Day-0 RL：vLLM 负责 rollout，训练用 FSDP2 或 Megatron，运行在 8 个 GB200 节点上。
训练器在 NVFP4 检查点之上运行 LoRA（秩 32），配合 NVFP4 量化感知训练，模拟 vLLM 服务
所用的 FP8 潜在 KV 缓存，并使用 Rollout 路由重放（Rollout Routing Replay，R3）和
token 级截断重要性采样。在 DAPO 配方上，AIME 2024 的平均准确率（avg@8）在 75 步内从约
64% 升至约 75%，训练器与 vLLM 之间的平均绝对 logprob 差在整个运行中保持在 0.02 到
0.026 之间。Megatron 后端（EP32，与四个 TP8 vLLM 引擎共置）遵循相同的准确率曲线和
相近的 logprob 差，且每步比 FSDP 快约 30%。详见 SkyRL 的
[RFC](https://github.com/NovaSky-AI/SkyRL/issues/2575)。

![用 SkyRL 对 Mistral Large 4 做 Day 0 RL](https://vllm.ai/blog-assets/figures/2026-10-29-mistral-large-4/skyrl-rl.png)

用 SkyRL 对 Mistral Large 4 做 Day 0 RL

*训练过程中的 AIME 2024 avg@8 准确率与训练器对 vLLM 的平均绝对 logprob 差：8 个 GB200 节点上 NVFP4 检查点加秩 32 LoRA，使用 FSDP2 与 Megatron（EP32）训练器。*

## 下一步

- 上游化：MLA 跨层 KV 共享、DSpark 滑动窗口 MLA 草稿、DCP 下的 DSpark，以及 HiSparse
  KV 共享支持。
- P/D 中带 DSpark 的 DCP 解码节点，以及独立的草稿块池，使 DCP 下的 DSpark 保持完整 KV
  容量。
- HiSparse 为 NIXL 导入提供 GPU 落地区，以及面向多节点 TP 的节点共享主机池。
- 面向低并发延迟的更多解码融合。

## 致谢

vLLM 中的 Mistral Large 4 支持是由 Nicolò Lucchesi 和 Mistral 推理团队主导的合作。我们
感谢评审、设计并落地了大量基础工作的 vLLM 维护者：Lucas Wilkinson、Flora Feng、
Matt Bonanni 以及 Red Hat 团队的其他成员；Jiangyun Zhu、Kevin Luu、Yasong Wang、
Ao Shen、George Novack 以及 Inferact 团队的其他成员；Cyrus Leung 以及整个 vLLM 社区。

在 AMD 方面，我们还要感谢 Hongxia Yang、Felix Marty、Andy Luo、Indira Vats 在 AMD
Instinct GPU 上的 Day-0 使能与优化，以及 Bowen Bao、Chuan Li、Peng Sun 的一般性支持。
