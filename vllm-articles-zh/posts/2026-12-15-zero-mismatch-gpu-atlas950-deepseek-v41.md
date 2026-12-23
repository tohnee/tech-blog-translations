---
title: "在 NVIDIA GPU 与 Atlas 950 之间实现 DeepSeek-V4.1-Flash 的零失配"
title_en: "Zero Mismatch Across NVIDIA GPUs and Atlas 950 on DeepSeek-V4.1-Flash"
date: 2026-12-15
source: https://vllm.ai/blog/2026-12-15-zero-mismatch-gpu-atlas950-deepseek-v41
crawled: 2026-12-22
translated: 2026-12-23
---

# 在 NVIDIA GPU 与 Atlas 950 之间实现 DeepSeek-V4.1-Flash 的零失配

> 原文：[Zero Mismatch Across NVIDIA GPUs and Atlas 950 on DeepSeek-V4.1-Flash](https://vllm.ai/blog/2026-12-15-zero-mismatch-gpu-atlas950-deepseek-v41) · vLLM 博客

作者：Rong Liu（华为）、XiaoXin Wang（华为）、YongQiang Ma（华为）、Ao Shen（vLLM 团队）

[#reinforcement-learning](https://vllm.ai/blog/tags/reinforcement-learning)[#deepseek](https://vllm.ai/blog/tags/deepseek)[#hardware](https://vllm.ai/blog/tags/hardware)

![](https://vllm.ai/blog-assets/figures/2026-12-15-zero-mismatch-gpu-atlas950-deepseek-v41/hero.png)

在 [Zero Mismatch, Simple Async RL](https://vllm.ai/blog/2026-11-06-zero-mismatch-async-rl) 一文中，REINFORCE Zero 的作者们指出，强化学习（RL）中 rollout 与学习器（learner）之间的差距可以拆成两种截然不同的现象：**权重滞后（weight lag）**（平滑、在普通重要性采样下表现良好）和**内核失配（kernel mismatch）**（即使权重完全一致也会出现尖刺状的数值漂移）。消除内核失配——让 rollout 与学习器的训练前向之间达到精确的比特级一致——在单厂商的 NVIDIA GPU 和 AMD MI355X 技术栈上解锁了简单、稳定的 RL。

当 RL rollout 和 RL 训练运行在**同一个 RL 循环内的不同芯片厂商**之上时，会发生什么？

在这篇文章中，我们把比特级一致的训练-推理对齐扩展到跨硬件厂商，基于 **`DeepSeek-V4.1-Flash-1017`**：自回归 rollout 运行在 **`4× NVIDIA GPUs` 上的 `vLLM 0.31.0`**，全 40 层 GRPO LoRA 训练则在一个独立的纯 PyTorch 训练器上（`torch 2.10.0+cpu` + `torch_npu 2.10.0.post7`），运行在 **`8× Atlas 950` NPU** 上。

> **重要：**我们所度量的内容（零失配保证的范围）。
> 我们在 **NVIDIA GPU `vLLM 0.31.0` rollout 引擎**与 **Atlas 950 独立纯 PyTorch GRPO 训练器的 40 层前向**之间，直接建立被采样 token 原始模型对数概率的**严格比特级 FP32 一致**。在每个 RL 步的 `optimizer.step()` 之前，每个被采样的 token 都满足 `train_new_lp == rollout_lp`（精确 IEEE-754 FP32 比特一致，`train_vs_rollout_bit_diffs = 0`，更新前原始策略比率精确 `ratio == 1.0`，`clip_frac = 0.0`）。反向梯度通过原生 BF16 雅可比矩阵的显式单 NPU 顺序逆序重算覆盖**全部 40 个 transformer 层（`layers 0..39`、160 个 LoRA 对）**（`head → Layer 39 → … → Layer 0`）。

**TL;DR**

- **跨 NVIDIA GPU 与 Atlas 950 的打包 FP4/FP8 规范算子。**保持 `DeepSeek-V4.1-Flash-1017` 的 FP4-E2M1 路由专家、FP8-E4M3FN 稠密权重、`UE8M0` scale 和 POSIX `mmap` Engram 表处于打包状态，`4× NVIDIA GPUs` 与 `8× Atlas 950` NPU 之间全部 **20 / 20** 个规范算子的 SHA-256 摘要（Gate 1）、全部 **40 / 40** 层隐藏状态的 16 位十六进制 SHA-256 前缀，以及按完整 SHA-256 摘要比对的全词表 FP32 logits 和对数概率（Gate 2）全部一致，两个集群上**预填充对解码的失配均为 0**。
- **跨实时权重更新的独立纯 PyTorch 全 40 层 GRPO 对齐（Gate 3，`B = 16`，`max_new_tokens = 2,048`）。**在两个同步 GSM8K GRPO 步（**3,466 个已验证的响应 token**，观测长度 44–166 token）中，Atlas 950 独立纯 PyTorch 训练器的 40 层前向与 GPU `vLLM` rollout 在 **3,466 / 3,466 个 token 上完全一致，失配的 FP32 对数概率为 0**（`logp_max_abs_diff = 0.0`、`rollout_probs_diff_max = 0.0`、`train_pre_update_ratio_max_abs_err = 0.0`、Schulman `ppo_kl = 0.0`），其中包括第 1 步中同步更新后的全 40 层 LoRA 权重（`160` 对、`9.90 MB`，`943da167… → 694b2b3d… → f0dea2df…`）之后的 **1,926 个 token**，两步中均有 **40 / 40** 层收到非零梯度。
- **单遍前向与内存高效的全 40 层反向。**直接在纯 PyTorch 训练器内执行 40 层规范前向，单遍即可算出训练对数概率；主机 CPU 激活检查点与逐层逆序重算使全部 40 层的 LoRA 训练装进单个 8× Atlas 950 节点。
- **代码与证据。**全部规范打包 FP4/FP8 算子、树外（out-of-tree）`vLLM` GPU rollout 插件、独立纯 PyTorch Atlas 950 全 40 层 GRPO 训练器、CPU 单元测试以及经过审计的一致性清单见 [vllm-project/zero-mismatch-rl#15](https://github.com/vllm-project/zero-mismatch-rl/pull/15)（`ce82da94`）。

---

## 1. 为什么异构芯片会破坏零失配 RL

异构训练后部署——用 NVIDIA GPU 做自回归 rollout、用 Atlas 950 NPU 做 RL 训练——即使在零权重滞后的同步 RL 中也会引入跨 ISA 数值漂移。

在单一厂商内部，达到 `logp diff = 0` 就已经要求消除批大小差异、预填充与解码的内核分岔，以及非确定性的并行归约。在 CUDA / PTX / NVIDIA Tensor Core（BF16/FP8/INT8）与 CANN / BiSheng / 达芬奇 Cube 和 Vector 核之间跨越，又会额外引入五种分歧机制：

1. **矩阵乘累加顺序与内部舍入。**NVIDIA Tensor Core 与达芬奇 Cube 单元对 `K` 归约的分块方式不同，也不共享中间浮点累加器顺序。
2. **厂商超越函数与倒数实现。**`exp`、`log`、`rsqrt`、`sqrt`、`div` 和 `sigmoid` 的硬件或库实现在 CUDA 与 CANN 之间不是比特一致的；每层的细小差异会在深度量化 MoE 和 20 步 Sinkhorn 栈中放大。
3. **隐式 FMA 收缩。**编译器生成的融合乘加与分别舍入的先乘后加，在不同工具链之间可能逐位分歧。
4. **预填充/解码与不规则批处理分岔。**注意力、稀疏索引和 MoE dispatch 内核通常会在序列长度或批大小变化时改变归约顺序。
5. **硬件相关的量化权重重打包。**服务技术栈会把 FP8 和 FP4 权重重排为厂商特定布局，并应用依赖后端的在线激活量化。

`DeepSeek-V4.1-Flash-1017` 在异构层类型上同时触发全部五种机制：40 个骨干层（`hidden_size = 5,120`）、每层 384 个 FP4-E2M1 路由专家（`top-6`、`sqrtsoftplus` 门控、`swiglu_limit = 10.0`）、带 `UE8M0` scale 的 FP8-E4M3FN 稠密注意力与共享专家、超连接（Hyper-Connections，`hc_mult = 4`，20 次 Sinkhorn 迭代）、三档 KV 压缩机制（Layer 0–1 仅窗口的 `compress_ratio = 0`、Layer 2–19 的 `compress_ratio = 2`、Layer 20–39 的 `compress_ratio = 1`）、两级稀疏注意力索引（`index_topk = 512`、`candidate_source_layer_id = 20`、八个 `index_source_layer_ids`），以及位于 Layer 1 和 Layer 14 的 HBM 外 Engram N-gram 嵌入表。

---

## 2. 共享数值契约与异构 RL 循环

为了消除 NVIDIA GPU rollout（`vLLM 0.31.0`）与 Atlas 950 **独立纯 PyTorch 40 层 GRPO 训练前向**之间的跨厂商失配，双方执行完全相同的规范算子契约，同时把全 40 层反向传播的内存控制在 8× Atlas 950 NPU 的范围内。

![跨厂商 DeepSeek-V4.1-Flash RL 循环](https://vllm.ai/blog-assets/figures/2026-12-15-zero-mismatch-gpu-atlas950-deepseek-v41/architecture.svg)

跨厂商 DeepSeek-V4.1-Flash RL 循环

*图 1：异构 DeepSeek-V4.1-Flash RL 循环。NVIDIA GPU 运行 `vLLM 0.31.0` rollout（`rollout_lp`），Atlas 950 运行独立纯 PyTorch（`torch` + `torch_npu`）全 40 层 GRPO LoRA 训练器（`train_new_lp`）。比特级 FP32 一致（`0 / 3,466` 失配）在每次 `optimizer.step()` 之前直接在 `train_new_lp` 与 `rollout_lp` 之间断言，保证更新前原始策略比率精确 `ratio == 1.0`，随后对全部 40 层执行显式单 NPU 逆序反向（`L39 → L0`）。*

四个构件定义了这个契约：

1. **经精确 INT8 × INT8 → INT32 实现的三片 Ozaki-I GEMM。**浮点矩阵引擎在厂商之间不一致，而精确整数矩阵乘（`INT8 × INT8 → INT32`，在 INT32 累加器范围内）是可结合的，在 NVIDIA `torch._int_mm` 与 Atlas 950 `torch_npu.npu_quant_matmul(..., output_dtype=torch.int32)` 之间比特一致。每个操作数对齐到行或列特定的最大指数，切成三个带符号 7 位幅值片（`[-127, 127]`，表示 21 个对齐后的幅值位）。选定的三角 INT8 部分积在 INT32 中累加，并在两台设备上以固定的 FP32 加法顺序重建。
   - *数值警告：*这提供的是一个可跨架构复现的契约，而不是对理想 FP32 点积的精确复现。三片表示的动态范围有限——行内指数跨度大时会截断低位——固定顺序的 FP32 重建仍会引入舍入。按行缩放消除了一个主要的批依赖来源，我们在目标算子和端到端执行路径上另行验证了批不变性。
2. **显式排序的非线性原语与固定归约树。**非线性原语（`rcp`、`rsqrt`、`sqrt`、`exp2`、`exp`、`log`、`sigmoid`、`silu`、`softplus`、`rmsnorm_xarch`、`log_softmax_xarch` 和 20 步超连接 Sinkhorn）以显式排序的 IEEE-754 算术与位运算实现，避免依赖厂商特定的超越函数库。固定的两两归约树（`tree_sum`、`tree_max`）与 `+0.0` 零规范化消除了跨架构和批形状的归约顺序差异。
3. **单遍规范 40 层前向 + 显式单 NPU 逆序反向。**在 Atlas 950 上，`DSV41Full40LayerGRPOTrainer` 直接运行在 PyTorch + `torch_npu` 之上：
   - *规范 40 层前向（`torch.no_grad()`，`micro_batch = 8`）：*把全部 40 层（`layers 0..39`，160 对）的实时 FP32 LoRA 参数经 CPU BF16 转换（与导出的 safetensors 逐位一致）同步进每个 `XArchLayer`，然后从嵌入一路执行精确的 ragged batching（不规则批处理）打包 FP4/FP8 规范前向：Layer 0 → Layer 39 → 最终 RMSNorm → 预打包的 Ozaki-I `lm_head` → `log_softmax_xarch`。每层的输入激活 `(h_in, pre_mix_in)` 与去重后的源层稀疏上下文 `(compress_kv, topk_idxs_raw)` 被卸载到主机 CPU RAM（约 2 GB/微批次，保存的激活不占用持久的 NPU HBM 分配）。
   - *显式逆序单 NPU 反向（`head → Layer 39 → … → Layer 0`）：*在算出 GRPO 裁剪代理梯度 `dLoss/d(train_new_lp)` 并在 `npu:7` 上完成分块（`128`-token）的解析 softmax + `lm_head` 反向后，训练器从 Layer `39` 依次走到 Layer `0`。进入每层之前，它执行 `torch.npu.set_device(layer.device)`，并一次一条轨迹地重算该层的可微原生 BF16 雅可比——覆盖仅窗口注意力（`compress_ratio = 0`）、压缩稀疏注意力（`compress_ratio = 2` 与 `1`）、可微 Engram 门控（`Layers 1` 和 `14`），以及紧凑的 `_FrozenFP4Linear` / `_FrozenFP8Linear` 权重引用。每次 `torch.autograd.grad` 调用都在拥有该层的那个 NPU 上本地执行，使设备侧激活内存在整个 8× Atlas 950 流水线中始终被限制为一次一层、一条轨迹。
   - *逐设备 FP32 `AdamW`：*在算完全部 40 层的全局梯度范数并按 `0.5` 裁剪后，每个 NPU 对自己拥有的 5 层运行各自的 `torch.optim.AdamW(..., foreach=False)`（与零跨 NPU 优化器操作的全局 AdamW 在数学上等价），随后导出全部 160 个 LoRA 对（`9.90 MB` BF16 safetensors）供 GPU rollout 集群热重载。
4. **统一的一致性指标。**我们比较原始模型对数概率（随机采样 `temperature = 0.7`、`top_p = 0.95`），报告不相等 FP32 比特模式的精确计数（`bit_diffs`）、`logp_max_abs_diff`、`rollout_probs_diff_max`、非负 Schulman `ppo_kl`（`mean(exp(Δ) - Δ - 1)`）、更新前比率最大误差（`max |exp(train_new_lp - rollout_lp) - 1.0|`）、更新前裁剪比例，以及全部 40 层的逐层梯度覆盖。

---

## 3. 原生量化（打包 FP4/FP8）执行与集成

### 实验设置

| 组件 | 配置 |
| --- | --- |
| **模型与检查点** | `DeepSeek-V4.1-Flash-1017`，原生量化打包格式（FP4 路由专家 + FP8 稠密 + `UE8M0` scale + `mmap` Engram）；两个集群的采样基础权重指纹一致，为 `8a5fbdd58c580455…` |
| **Rollout 集群** | `4× NVIDIA GPUs`（CUDA），`vLLM 0.31.0`，`keep_raw_for_training=False` |
| **训练集群** | `8× Atlas 950` NPU（每 NPU `96 GB HBM`），**独立纯 PyTorch**（`torch 2.10.0+cpu` + `torch_npu 2.10.0.post7`），`keep_raw_for_training=True` |
| **LoRA 配置（全 40 层）** | **全部 40 个 transformer 层（`layers 0..39`）**，每层 4 个目标（`wq_a`、`wkv`、`wo_b`、`gate`），`rank = 4`、`alpha = 16`、`scale = 4.0`，**`160` 个 LoRA 对 = `4,935,680` 个可训练 FP32 参数**，`train_micro_batch = 8`，显式单 NPU 逆序反向（`Layer 39 → Layer 0`），逐设备 FP32 `AdamW`，导出 adapter `9,900,176 bytes`（`9.90 MB`） |
| **数据集与批配置** | GSM8K `train.jsonl`，**`B = 16`**（`4 个提示词 × 4 个补全`），`max_new_tokens = 2,048` 上限（`max_model_len = 4,096`），随机采样（`temperature = 0.7`、`top_p = 0.95`），比较原始模型对数概率 |
| **传输** | 跨独立集群网络的、基于原子文件的 SHA-256 中继 |

### 3.1 保持 FP4 与 FP8 权重打包

把 40 层、每层 384 个 FP4 路由专家全部解压成 BF16，内存会远远超出 4-GPU rollout 节点。因此 rollout 和训练前向都直接在**打包的 `uint8` FP4/FP8 权重和 `uint8` `UE8M0` scale** 上执行：

- **保留有效数字的解码。**对有限的 FP4-E2M1（1 位尾数）和 FP8-E4M3FN（3 位尾数）值，乘以 2 的幂的 `UE8M0` scale（`2^(e - 127)`）只移动指数、保留有效数字。只要缩放后的值处于可精确表示的 BF16 范围内（排除上溢、下溢或异常编码），反量化不会引入额外舍入。该性质严格限于解码已存储的量化权重；它不能消除模型量化误差或后续 Ozaki-I GEMM 的近似误差。
- **HBM 外的 `mmap` Engram 表。**Layer 1 和 14 的 FP8+UE8M0 Engram 表通过 POSIX `mmap` 直接从检查点分片映射，而不是加载进设备 HBM。确定性的 CPU `int64` N-gram 哈希（`NgramHashState`）在 x86\_64 与 aarch64 上逐位一致地只收集每批活跃的 token 行，然后传输到加速器。在 Layer 1 和 14 的反向中，仅 token 的 `engram.wkv` 投影在 `torch.no_grad()` 下运行，而带符号平方根门控残差对隐藏状态 `h` 干净地求导。
- **仅训练侧的紧凑原始 FP8 保留。**GPU rollout 上（`keep_raw_for_training=False`），稠密 FP8 权重只保留预打包的 Ozaki-I `int8` 片。Atlas 950 训练上（`keep_raw_for_training=True`），训练器额外保留紧凑的 `uint8` FP8 权重与 `UE8M0` scale（每 NPU 5 层合计约 2.0 GB）以及 `ffn.gate.weight`，让 `_FrozenFP8Linear` 能按需重算 BF16 反向矩阵乘，而不必物化完整的 BF16 模型副本。

### 3.2 无侵入 rollout 插件与保一致性的优化

在 NVIDIA GPU 集群上，`vLLM 0.31.0` 通过 `ModelRegistry.register_model("DeepseekV41ForCausalLM", ...)` 无侵入地加载 `XArchDeepseekV41ForCausalLM`，并把对数概率计算路由到规范的 `log_softmax_xarch`（补丁 `Sampler.compute_logprobs`），对 `vllm/` 核心源文件零修改。在 Atlas 950 上，`dsv41_950_pytorch_trainer_daemon.py` 以独立纯 PyTorch 运行（`torch`、`torch_npu`、`transformers.AutoTokenizer` 和 `safetensors`）。

四项优化在让批量 rollout 和全 40 层规范前向训练可行的同时，在我们的校验门上保持了 `0` 跨厂商失配：

1. **预打包的稠密与 `lm_head` Ozaki-I 权重。**稠密投影（`wq_a`、`wq_b`、`wkv`、`wo_a`、`wo_b`、共享专家、gate、compressor、indexer、`engram.wkv`）和 `129,280 × 5,120` 的 `lm_head` 在模型加载时一次性 Ozaki 打包为 `int8` 片。
2. **NVIDIA GPU 上的零 FMA CUDA Triton Ozaki-I 与融合 `FP4-to-Ozaki` 内核。**内联 PTX `add.rn.f32` / `mul.rn.f32` 禁用 FMA 收缩，使 Triton 与 PyTorch/NPU 的舍入逐位一致；`_fp4_to_ozaki3_bcat_t_kernel` 把打包 FP4+UE8M0 解码直接融合进连续的 Ozaki-I 片，不物化中间 BF16 权重矩阵。
3. **跨 rollout 与训练前向的 ragged batching。**一个调度器步中的活跃请求（NVIDIA GPU 上 `B = 16` 解码；Atlas 950 纯 PyTorch 训练中 `micro_batch = 8` 预填充）被打包成单条 `[1, T, ...]` token 流，供稠密层、超连接、Engram、MoE 和 `lm_head` 通行使用，同时隔离每个请求的 KV、compressor、indexer 与 Engram 哈希状态。
4. **向量化稀疏注意力（`sparse_attn_xarch`）。**用按四个查询位置一组（`chunk_t = 4`）的批量 Ozaki-I `Q @ K^T` GEMM 取代逐 token 的 Python 循环，跨组复用预打包的 KV 权重，并对有效窗口与压缩索引做确定性的无平局左打包。由于对 `+0.0` 规范化的值做两两 `tree_sum` 在我们的固定树布局下对尾部 `+0.0` padding 不敏感，分块向量化的 `tree_sum(probs * V)` 在我们测试的配置中保持了预填充与解码之间的一致性。

---

## 4. 渐进式校验门与 40 层纯 PyTorch GRPO 结果

我们分三个门渐进验证跨厂商比特一致（全部 12 个本地运行产物在 `manifest.json` 中经过 SHA-256 审计）：

- **Gate 1（20 / 20 打包 FP4/FP8 算子）：**全部 20 个规范算子的 SHA-256 摘要（`dequant_fp8`、`act_quant_fp8`、`linear_fp8`、`dequant_fp4`、`linear_fp4`、`fp4_act_e8m0`、`fp4_act_e4m3`、`rmsnorm_1e20`、`softplus`、`sqrtsoftplus`、`silu`、`sigmoid`、`log_softmax`、`hc_mixes`、`hc_pre`、`hc_post`、`hc_comb`、`rope_fwd`、`rope_inv`、`sparse_attn`）在 NVIDIA GPU 与 Atlas 950 之间一致，最终测试位置上稀疏注意力的预填充对解码差异为 `0`。
- **Gate 2（完整 40 层一致性）：**全部 40 层隐藏状态的 16 位十六进制 SHA-256 前缀在 `4× NVIDIA GPUs` 与 `8× Atlas 950` NPU 之间一致；全词表 FP32 logits（`91e657d1…`）与对数概率（`08465fa2…`）按完整 SHA-256 摘要一致，两个集群上预填充对解码失配均为 `0`。
  - *原生保真度警告：*在一次 8-token 贪心 GSM8K 冒烟测试（`' Natalia sold 48/2 ='`）中，规范前向复现了全部 `8 / 8` 个原生 GPU `vLLM` token ID，但底层对数概率不同（例如 token 6：规范 `−0.380581` 对原生 `vLLM` `−0.081684`，`|Δ| = 0.298897`）。该冒烟测试只确立贪心 token 一致，不代表原生对数概率保真。
- **Gate 3（端到端两步纯 PyTorch 全 40 层 GRPO，`B = 16`、`max_new_tokens = 2,048`、`max_model_len = 4,096`）：**在 GSM8K 上完成两个完整同步 GRPO 步（每步 `4 个提示词 × 4 个补全 = 16` 条随机轨迹），`4× NVIDIA GPUs`（`vLLM 0.31.0`，`B = 16` ragged 解码）与 `8× Atlas 950` NPU（独立纯 PyTorch `torch 2.10.0+cpu + torch_npu 2.10.0.post7`，`micro_batch = 8` 预填充，全 40 层 LoRA）之间执行。全部 32 个补全都以结束原因 `stop` 自然终止，低于 2,048-token 上限（响应 44–166 token；总均值约 108.3 响应 token）。

### 表 1：Gate 3 训练-推理比特一致（`Atlas 950 纯 PyTorch 训练器前向 == NVIDIA GPU vLLM rollout`）

| RL 步 | Token 数 | 长度（最小 / 均值 / 最大） | 训练前向 vs rollout 失配 | 更新前比率误差 |
| --- | --- | --- | --- | --- |
| **Step 0**（LoRA 贡献 = 0） | 1,540 | 44 / 96.2 / 166 | **0** | **0.0** |
| **Step 1**（40 层 LoRA 同步后） | 1,926 | 60 / 120.4 / 166 | **0** | **0.0** |
| **合计**（32 个响应） | **3,466** | 44 / 108.3 / 166 | **0 / 3,466** | **0.0** |

*批配置：每步 `B = 16`（`4 个提示词 × 4 个补全`），配置的 `max_new_tokens = 2,048` 上限。两步中 `logp_max_abs_diff = 0.0`、`rollout_probs_diff_max = 0.0`、Schulman `ppo_kl = 0.0`、`train_pre_update_clip_frac = 0.0`。*

### 表 2：Gate 3 实时全 40 层 LoRA 更新与权重同步

| RL 步 | 活跃权重指纹（前 → 后） | 活跃 LoRA 层数 | Atlas 950 梯度范数 | Atlas 950 LoRA B 的 L2 | 训练批准确率 / 奖励\* |
| --- | --- | --- | --- | --- | --- |
| **Step 0** | `943da167… → 694b2b3d…` | **40 / 40** | 0.032057 | 0.159532 | 75.00% / 0.8125 |
| **Step 1** | `694b2b3d… → f0dea2df…`† | **40 / 40** | 0.038114 | 0.246715 | 100.00% / 1.1000 |

*\*Step 0 与 Step 1 采样的 GSM8K 训练提示词不同；这些训练批准确率确认的是轨迹有效，而非统计显著的学习增益。†Step 1 在把 `9.90 MB`（`160` 对）LoRA adapter 中继回 GPU `vLLM` 之后，基于 Step 0 产出的更新后 40 层策略 `694b2b3d…` 进行 rollout 和训练；Step 1 之后的状态 `f0dea2df…` 在本次两步运行中没有后续 rollout。全部 40 层（包括仅窗口的 `layer_00`、Engram 的 `layer_01` 与 `layer_14`、候选源的 `layer_20` 和 `layer_39`）在两步中都记录到非零梯度范数并更新了 `lora_B` 权重（详见附录 B）。*

---

## 5. 开放限制与下一步

本原型专注于证明严格的跨厂商比特级对数概率对齐，而非最大化端到端训练吞吐。面向生产部署仍有四个关键限制：

1. **直通式原生 BF16 反向雅可比。**我们的训练器达到了精确 `0` 失配的规范前向值（`train_new_lp == rollout_lp`、`ratio == 1.0`），但反向重算的是原生 BF16 雅可比，而非对 Ozaki-I 整数切片求导。评估长时程 RL 的梯度保真度与完全可微规范反向算子的对比仍是开放工作。
2. **Ozaki-I 与 FP4 反量化的 NPU 内核融合。**GPU rollout 集群执行零 FMA 的 CUDA Triton 内核来完成 Ozaki-I 重建与融合的 `FP4-to-Ozaki` 权重切片，而 Atlas 950 目前以 eager PyTorch 执行 FP4 反量化和 Ozaki 切片。把这些内核移植到 NPU Triton 或融合 CANN 内核是首要性能优化目标。
3. **独立纯 PyTorch LoRA 训练器 vs 全参数分布式 RL 框架（`verl` + `MindSpeed` / `Megatron-LM`）。**本实验在全部 40 层上训练 rank-4 LoRA adapter（`4,935,680` 个可训练参数），同时保持打包 FP4/FP8 基础权重不变。把同一规范算子库集成进全参数分布式训练器（由 `verl` 编排的 `MindSpeed` / `Megatron-LM`）并支持逐步量化权重导出仍是开放工作。
4. **同步两步步长与跨集群中继。**由于 GPU 与 Atlas 950 集群位于不同网络，轨迹和 `9.90 MB` 40 层 LoRA 检查点通过基于原子文件的 SHA-256 中继传输；同址部署的异构集群可以评估直连 RDMA 或集合通信桥接。更长的多步运行和异步 lag-`N` RL 流水线（如 REINFORCE Zero）尚待评估。

---

## 附录

### A. 指标定义

- **`bit_diffs`（失配的 FP32 对数概率）：**被采样 token 的原始模型对数概率值中，Atlas 950 纯 PyTorch 训练器前向与 GPU `vLLM` rollout 之间 IEEE-754 `uint32` 比特模式不同的计数（不是不同比特位的计数）。
- **`ppo_kl`：**用非负 Schulman 式估计量 `mean(exp(Δ) - Δ - 1)` 计算，其中 `Δ = logp_train - logp_rollout`。
- **`train_pre_update_ratio_max_abs_err` 与 `train_pre_update_clip_frac`：**所有被采样 token 上 `|exp(logp_train - logp_rollout) - 1.0|` 的最大值，以及 `optimizer.step()` 之前立刻超出 `clip_eps = 0.2` 的 token 比例。二者在 Step 0 和 Step 1 上都精确为 `0.0`。
- **原始模型对数概率 vs 采样分布：**比率与一致性指标使用原始模型对数概率，即温度缩放和 top-p 过滤之前。它们度量 GRPO 目标所用的模型分数的数值对齐，而非与变换后的随机采样分布相等。

### B. 40 层深度梯度覆盖（Gate 3）

记录 `DeepSeek-V4.1-Flash-1017` 中每种不同架构层类型在裁剪前的 LoRA L2 梯度范数代表值（两步中 `40 / 40` 层均非零）：

| 层 | 架构角色 | Step 0 梯度范数 | Step 1 梯度范数 |
| --- | --- | --- | --- |
| `layer_00` | 仅窗口注意力（`compress_ratio = 0`） | 0.001726 | 0.001782 |
| `layer_01` | 仅窗口 + Engram N-gram 表 | 0.002355 | 0.002112 |
| `layer_14` | 2:1 压缩 KV + 索引源 + Engram | 0.006749 | 0.008987 |
| `layer_20` | 1:1 压缩 KV + 候选块源 | 0.008092 | 0.009034 |
| `layer_39` | RMSNorm + head 之前的最后一个 transformer 块 | 0.004920 | 0.006043 |

---

### 参考文献

- [Zero Mismatch, Simple Async RL: REINFORCE Zero, DeepSeek-V4.1 and Kimi K3.1（vLLM 博客，2026 年 11 月）](https://vllm.ai/blog/2026-11-06-zero-mismatch-async-rl)
- [vllm-project/zero-mismatch-rl](https://github.com/vllm-project/zero-mismatch-rl)
- [vllm-project/vllm](https://github.com/vllm-project/vllm)
