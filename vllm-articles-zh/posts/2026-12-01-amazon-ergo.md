---
title: "vLLM 对 Amazon Ergo 的 Day 0 支持"
title_en: "Day 0 support for Amazon Ergo on vLLM"
date: 2026-12-01
source: https://vllm.ai/blog/2026-12-01-amazon-ergo
crawled: 2026-12-22
translated: 2026-12-22
---

# vLLM 对 Amazon Ergo 的 Day 0 支持

> 原文：[Day 0 support for Amazon Ergo on vLLM](https://vllm.ai/blog/2026-12-01-amazon-ergo) · vLLM 博客

作者：Inferact 和 Amazon Frontier Model Research

[#model-support](https://vllm.ai/blog/tags/model-support)[#day-0-support](https://vllm.ai/blog/tags/day-0-support)[#performance](https://vllm.ai/blog/tags/performance)[#speculative-decoding](https://vllm.ai/blog/tags/speculative-decoding)[#reinforcement-learning](https://vllm.ai/blog/tags/reinforcement-learning)

![vLLM 对 Amazon Ergo 的 Day 0 支持](https://vllm.ai/blog-assets/figures/2026-12-01-amazon-ergo/hero.png)

vLLM 对 Amazon Ergo 的 Day 0 支持

我们与 Amazon Frontier Model Research（FMR）合作，在 day 0 将 **Amazon Ergo** 带到 vLLM。Amazon Ergo 是一个 1.1T 参数的稀疏混合专家（MoE）模型，每 token 激活 55B 参数，上下文窗口 1M token，为长程推理和智能体编程而生。它结合了非门控 ReLU² 专家与逐专家 RMSNorm、3:1 的滑动窗口与全局 NoPE 注意力、262K 词表，以及原生 5 层 DSpark 投机器（speculator）。

## 亮点

- **架构：**总参数 1.1T（激活 55B），64 层（1 层稠密 + 63 层 MoE，256 个非门控 ReLU² 专家，top-8 + 1 个共享专家），3:1 SWA-512 / 全局 NoPE 注意力，262K 词表，1M token 上下文窗口。
- **量化：**随 MXFP4 预量化版（`Amazon-FMR/Ergo`）和 MXFP8 版（`Amazon-FMR/Ergo-mxfp8`）一同发布，另有 BF16 版（`Amazon-FMR/Ergo-bf16`，加载时可在线量化为 MXFP8）。
- **硬件与并行：**在 NVIDIA GB300、GB200、B300 和单节点 8× H200 上验证了 day-0 配方，依托定制的 DeepGEMM MegaMoE 与 Marlin 内核。
- **长上下文 KV 缓存：**仅对全局层和起草层做选择性 FP8 KV 缓存，在精度与 BF16 持平的同时将 GPU KV 容量近乎翻倍，并配合 `--draft-kv-pool` 隔离滑动窗口的 DSpark 起草缓存。
- **投机解码与 RL：**原生 5 层 DSpark 起草模型（`Amazon-FMR/Ergo-dspark`）。在 8× B300 上，默认 DSpark 使单用户解码速度接近三倍，并在 SPEED-Bench 256 并发下带来 1.66× 的总吞吐；开启自适应验证可提升到 1.89×。同时支持基于 SkyRL 的 Day-0 LoRA RL。

## 用法

day 0 即提供预构建的多架构（`x86_64` 和 `arm64`）镜像：

- **NVIDIA：**`vllm/vllm-openai:amazon-fmr-ergo`

Rust 前端（`VLLM_USE_RUST_FRONTEND=1`）在所有配方中默认启用。在 `vllm/vllm-openai:amazon-fmr-ergo` 容器内运行下面的单节点 8× B300（TP8、EP8）最小命令；多机架 GB300/GB200、H200 和完整调优标志见 [Amazon Ergo 配方](https://recipes.vllm.ai/Amazon-FMR/Ergo)：

```
export VLLM_USE_RUST_FRONTEND=1

vllm serve Amazon-FMR/Ergo \
    --tensor-parallel-size 8 \
    --enable-expert-parallel \
    --moe-backend deep_gemm_mega_moe \
    --attention-backend FLASHINFER \
    --attention-config '{"disable_flashinfer_q_quantization":true,"use_trtllm_attention":true,"flashinfer_balanced_decode":true,"flash_attn_balanced_decode":true}' \
    --kv-cache-dtype fp8 \
    --kv-cache-dtype-skip-layers sliding_window \
    --draft-kv-pool \
    --enable-batch-sharded-sampling \
    --reasoning-parser ergo \
    --tool-call-parser ergo --enable-auto-tool-choice \
    --speculative-config '{"method":"dspark","model":"Amazon-FMR/Ergo-dspark","num_speculative_tokens":8,"attention_backend":"FLASH_ATTN","draft_sample_method":"probabilistic","rejection_sample_method":"block"}'
```

发送一个 chat completion 请求（在 `vllm-router` 后运行多个 DP rank 时，传入 `X-Session-ID` 把每个多轮会话固定到一个 DP rank，以便复用前缀缓存）：

```
curl http://localhost:8000/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "Amazon-FMR/Ergo",
    "messages": [{"role": "user", "content": "Refactor this module."}]
  }'
```

### 支持的硬件配置

| 硬件 | 默认规模 | 并行方式 | 亮点 |
| --- | --- | --- | --- |
| **GB300** | 2 个 tray（8 GPU）；可选 4 个 tray | DP2×TP4，EP8（4 tray：DP4×TP4，EP16） | DeepGEMM MegaMoE · 选择性 FP8 KV + `--draft-kv-pool` |
| **GB200** | 2 个 tray（MXFP4）；4 个 tray（MXFP8/BF16） | DP2×TP4，EP8（4 tray：DP4×TP4，EP16） | DeepGEMM MegaMoE · 选择性 FP8 KV |
| **B300** | 1 节点（8 GPU） | TP8，EP8 | DeepGEMM MegaMoE · 选择性 FP8 KV + 均衡解码 |
| **H200** | 1 节点（8 GPU，MXFP4） | DP2×TP4，EP8 | Marlin W4A16 + 融合 Triton MXFP8 激活仿真 |

## 实现细节

### 模型架构

![图 1：Amazon Ergo 解码器层，带三明治 RMSNorm 和保方差门控 FP32 残差](https://vllm.ai/blog-assets/figures/2026-12-01-amazon-ergo/figure-1-decoder-layer.png)

图 1：Amazon Ergo 解码器层，带三明治 RMSNorm 和保方差门控 FP32 残差

Amazon Ergo 是一个 64 层稀疏 MoE 解码器（*d\_model = 8192*，*vocab = 262,144*），总参数 1,105.6B（约 55B 激活）。第 0 层是稠密 ReLU² MLP；第 1–63 层是 MoE 层，各含 256 个路由专家（top-8）和 1 个共享专家：

| 组件 | 参数量 | 运行精度 |
| --- | --- | --- |
| 路由专家（63 × 256） | 1,082.5 B | MXFP4 / MXFP8（1×32 UE8M0） |
| 注意力（64 层，GQA 64Q / 8KV） | 9.7 B | BF16 |
| 共享专家（63） | 8.5 B | BF16 |
| 嵌入与 LM head（未绑定） | 4.3 B | FP32 |
| 稠密 MLP（第 0 层）与归一化 | 0.67 B | BF16 / FP32 |
| **总计** | **1,105.6 B** |  |

**三明治归一化与门控 FP32 残差。**每个注意力和 FFN 块都在 FP32 中做前置与后置 RMSNorm，并通过可学习的逐通道门 *s* 更新 FP32 残差流：`h <- sigmoid(s) * post_norm(x) + sqrt(1 - sigmoid(s)^2) * h`，使残差方差在全部 64 层保持稳定。

![图 2：Amazon Ergo 注意力块，带逐头 Q/K RMSNorm 和 3:1 滑动窗口与全局 NoPE 循环](https://vllm.ai/blog-assets/figures/2026-12-01-amazon-ergo/figure-2-attention-block.png)

图 2：Amazon Ergo 注意力块，带逐头 Q/K RMSNorm 和 3:1 滑动窗口与全局 NoPE 循环

**3:1 混合 SWA-512 / 全局 NoPE 注意力。**每四层中有三层使用 512 token 滑动窗口注意力和 FP32 RoPE；每逢第四层（共 16 层）在不使用位置编码的情况下关注完整的 1M 上下文，所有层均有逐头 Q/K RMSNorm。由于只有 16 层存储远程 KV，1M 上下文的 KV 存储比全全局结构小 4×。

![图 3：Amazon Ergo 非门控 ReLU² 混合专家块，带逐专家输出 RMSNorm 和单次启动的 DeepGEMM MegaMoE](https://vllm.ai/blog-assets/figures/2026-12-01-amazon-ergo/figure-3-moe-block.png)

图 3：Amazon Ergo 非门控 ReLU² 混合专家块，带逐专家输出 RMSNorm 和单次启动的 DeepGEMM MegaMoE

**带逐专家 RMSNorm 的非门控 ReLU² MoE。**路由专家和共享专家都使用双矩阵 `relu(x W_up)^2 W_down` FFN，配 sigmoid 路由和重归一化的 top-8 权重。每个激活专家的输出在加权和*之前*用逐专家可学习尺度做 RMS 归一化，因此 GEMM2 无法把路由权重提前折叠进取。

**预量化的 MXFP4 / MXFP8 权重。**近 98% 的权重位于路由专家，预量化为 MXFP4（626 GB）和 MXFP8（1.17 TB）发布，另有 BF16（2.22 TB，加载时可量化为 MXFP8）；注意力和共享专家保持 BF16，262K 嵌入/LM head 保持 FP32。

### 优化

#### Blackwell（GB300、GB200、B300）

- **单次启动的 DeepGEMM MegaMoE：**标准 SwiGLU MoE 内核无法表达 Ergo 的非门控 ReLU² 专家和逐专家输出 RMSNorm。在 Blackwell 上，每个 MoE 层以单次 DeepGEMM MegaMoE 启动运行，融合了对称内存 EP dispatch/combine、MXFP4 或 MXFP8 路由专家、逐专家 RMSNorm 收尾和 BF16 共享专家，同时让残差流在各 TP rank 间按 token 分片，消除 MoE 的 TP all-reduce。
- **Prefill GEMM 与集合通信融合：**在注意力边界处，大的 prefill 步把按 token 分片的 all-gather 融合进 `wqkv`，并把 `wo` 与 NVSwitch reduce-scatter 融合（GEMM-RS），在不损伤解码的前提下降低长提示词 prefill 延迟。
- **选择性 FP8 KV 缓存与专属起草 KV 池：**只把 16 个全局目标层和 5 个 DSpark 起草层量化为 FP8，其余 48 个滑动窗口层和 query 保持 BF16，在精度与 BF16 持平的同时把 GPU KV 容量扩大 1.91×。加上 `--draft-kv-pool` 后，滑动窗口 DSpark 层进入自己的块池，不必为对齐 16 层目标组而填充。
- **均衡解码、批分片采样与 Rust 前端：**均衡解码（`flashinfer_balanced_decode`，B300 上为 FA4 均衡解码）防止单个 1M 上下文请求在混合长度 batch 中拖住同组 rank。面对 262K FP32 词表和 K=8 验证，`--enable-batch-sharded-sampling` 经 all-to-all 把 logits 分片到各 TP rank，`vllm-rs` 则负责分词以及 Ergo 的推理与工具调用解析器。

#### Hopper（H200）

使用预量化 MXFP4 检查点（`Amazon-FMR/Ergo`）时，单个 8× H200 节点即可开箱服务 Ergo：Marlin W4A16 搭配一个融合的 Triton MXFP8 激活量化-反量化内核，以匹配参考实现的激活数值。两个 8× H200 节点的 MXFP8 也已验证。在 `vllm-router --policy sticky_least_loaded` 后提供服务，可把多轮轨迹固定到一个 DP rank，在 DeepSWE 等智能体负载上获得约 98% 的前缀缓存命中率。

### DSpark

Amazon Ergo 附带一个单独发布的 5 层滑动窗口 DSpark 起草模型（`Amazon-FMR/Ergo-dspark`，SWA-32768，带训练过的置信头），每趟用概率化起草和无损块拒绝采样提出 8 个 token，`--draft-kv-pool` 为其隔离滑动窗口 KV 缓存。

![图 4：8 × NVIDIA B300（TP8、EP8、MXFP4）上总输出吞吐对单用户解码速度，比较 DSpark 固定 K=8、DSpark K=8 + 自适应与不开投机，从 c1 到 c256](https://vllm.ai/blog-assets/figures/2026-12-01-amazon-ergo/figure-4-dspark-pareto.png)

图 4：8 × NVIDIA B300（TP8、EP8、MXFP4）上总输出吞吐对单用户解码速度，比较 DSpark 固定 K=8、DSpark K=8 + 自适应与不开投机，从 c1 到 c256

*图 4：8 × NVIDIA B300（TP8、EP8、MXFP4）上总输出吞吐对单用户解码速度，从 c1 到 c256 每个并发度一点（[打开交互式图表](https://vllm.ai/blog-assets/interactive_pages/amazon-ergo-dspark-throughput.html)）。*

在 8× B300（MXFP4，K=8）的 SPEED-Bench 定性测试中，DSpark 扩展了整条吞吐–延迟 Pareto 前沿：

- **单用户（`c=1`）：**固定 K=8 把解码速度从 101.4 提升到 300.9 tok/s/user（2.97×），K=8 + 自适应达到 301.9 tok/s/user（2.98×）。
- **高并发（`c=256`）：**固定 K=8 把总吞吐从 7,600 提升到 12,590 tok/s（1.66×），单用户 69.6 tok/s/user。当 batch 变为算力受限后，自适应验证裁掉低置信度的尾部起草 token，把总吞吐推到 14,368 tok/s（相对不开投机 1.89×），单用户 81.7 tok/s/user（相对不开投机 2.01×）——相对固定 K=8 单用户 +17.3%、总量 +14.1%。

默认的 day-0 配方保持固定 K=8，让 `flashinfer_balanced_decode` 在混合长度 1M 上下文的智能体服务中保持生效；算力受限的高并发负载可以开启自适应验证。

这样启用 DSpark（加 `"enable_adaptive_verification":true` 可开启自适应验证）：

```
--speculative-config '{"method":"dspark","model":"Amazon-FMR/Ergo-dspark","num_speculative_tokens":8,"attention_backend":"FLASH_ATTN","draft_sample_method":"probabilistic","rejection_sample_method":"block"}' \
    --draft-kv-pool
```

## vLLM 中的强化学习

vLLM 还支持 Amazon Ergo 的 Day-0 LoRA RL：作为 rollout 引擎与 [SkyRL](https://github.com/NovaSky-AI/SkyRL) 和 Megatron-Bridge 配对，跨 16 个同置（colocated）GB200 tray（64 GPU）。rollout 侧，四个 DP4×TP4 vLLM 引擎在 Rust 前端上服务 MXFP8 专家，开启 DSpark 投机解码（`K=7`）并叠加 LoRA 适配器。训练侧，Megatron-Bridge 用匹配的 Triton 内核更新适配器，重放 rollout 的 MoE 路由（R3），施加 token 级截断重要性采样（TIS），并在每步后经 NCCL 把更新的 LoRA 权重同步回 vLLM。

作为端到端验证，我们在 DAPO-Math-17K 上训练了 50 步；AIME-2024 准确率（`mean@8`，每条回复最多 4K token）从第 0 步的 30.4% 升至第 50 步的 37.5%（+7.08 个百分点，第 40 步达到峰值 38.8%），同时在线训练-推理对数概率 MAE 在整个运行期间稳定在 0.027 上下。实现细节与启动脚本见 [SkyRL PR #2841](https://github.com/skyrl-project/SkyRL/pull/2841)（在提交 `d62611d` 验证；需要把带 `megatron.bridge.models.ergo` 的 Megatron-Bridge 构建加入 `PYTHONPATH`）。

![图 5：SkyRL 上的 Amazon Ergo Day-0 LoRA RL（AIME-2024 准确率与在线训练-推理 logprob MAE）](https://vllm.ai/blog-assets/figures/2026-12-01-amazon-ergo/figure-5-skyrl-rl.png)

图 5：SkyRL 上的 Amazon Ergo Day-0 LoRA RL（AIME-2024 准确率与在线训练-推理 logprob MAE）

## 致谢

感谢 Amazon Frontier Model Research（FMR）团队和 vLLM 社区在 day-0 Amazon Ergo 支持上的协作。

贡献者：

- **Inferact：**David Cheung、Ao Shen
- **Amazon：**Hao Liu、Younggyo Seo、Justin Chiu
