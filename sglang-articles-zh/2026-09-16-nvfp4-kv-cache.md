---
title: "用 NVFP4 KV 缓存加速长上下文与智能体化推理"
title_en: "Accelerating Long-Context and Agentic Inference with NVFP4 KV Cache"
author: "SGLang, Qwen, and NVIDIA teams"
date: "September 16, 2026"
source: https://lmsys.org/blog/2026-09-16-nvfp4-kv-cache/
translated: 2026-12-05
previewImg: /images/blog/nvfp4-kv-cache/kv-cache-layout.svg
type: blog
---

# 用 NVFP4 KV 缓存加速长上下文与智能体化推理

> 原文：[Accelerating Long-Context and Agentic Inference with NVFP4 KV Cache](https://lmsys.org/blog/2026-09-16-nvfp4-kv-cache/) · LMSYS Blog · SGLang, Qwen, and NVIDIA teams

KV 缓存是现代 LLM 推理系统的基本构件。智能体会话中多轮对话的上下文以 *keys* 与 *values*（KV）形式缓存在 GPU 内存里，使模型在后续解码步骤中能复用它们。生成每个新 token 时，新的 query token 会关注 KV 缓存中相关的历史 KV token。随着上下文窗口变大，存储与读取 KV 缓存对 GPU 内存容量与带宽的压力不断上升。

缓解这一压力有两条互补路径：扩大缓存可用的存储，或减少每 token 存储的数据量。

GPU 内存为活跃 KV 数据提供快速访问，但容量有限。服务众多用户或长时间会话的系统无法无限期驻留每个会话的缓存。[分层 KV 缓存（HiCache）](https://docs.sglang.io/docs/advanced_features/hicache)把缓存层级扩展到主机内存与分布式存储，让系统能在 GPU 之外保留更多上下文。

[KV 缓存量化](https://docs.sglang.io/docs/advanced_features/quantized_kv_cache)处理问题的另一半。把 K/V 值以 FP8 而非 BF16 存储，大致减半数据占用并减少解码时读取的字节数。当 KV 读取是带宽瓶颈时，这能提升性能。代价是数值精度：更低位宽的表示引入量化误差，而误差必须足够小以保住有用的模型行为。FP8 KV 缓存已广泛使用；转向 4 位尤其困难，因为量化误差更大。

NVIDIA 随 Blackwell 架构引入 [NVFP4](https://developer.nvidia.com/blog/introducing-nvfp4-for-efficient-and-accurate-low-precision-inference/) 数据格式（图 1）。NVFP4 把 4 位 E2M1 值与两级缩放结合：每 16 个值一块配一个 FP8 scale，再加一个 FP32 张量级 scale。相比单一全局 scale，这让该格式对动态范围有更细的局部控制，有助于限制量化误差。Blackwell 也为处理该格式提供硬件支持。其计算效率与灵活性使它适合 KV 缓存量化。

![图 1. NVFP4 的两级缩放：按块与按张量的量化策略](/images/blog/nvfp4-kv-cache/nvfp4-scaling.gif)

***图 1.** NVFP4 的按块与按张量两级缩放量化策略*

下文先讲我们在 SGLang 中的 NVFP4 KV 缓存实现，再考察它在各类负载上的准确性与性能。

## SGLang 中的 NVFP4 KV 实现

该实现把 SGLang 的分页 KV 缓存系统接到三条注意力路径：初始 prefill、分块 prefill 或 extend、以及 decode（图 2）。SGLang 负责管理缓存及其辅助缓冲。每条注意力路径的数据流不同：

![图 2. SGLang 中的 NVFP4 KV 缓存实现](/images/blog/nvfp4-kv-cache/kv-cache-layout.svg)

***图 2.** SGLang 中的 NVFP4 KV 缓存实现*

**路径 1：初始 prefill**

初始 prefill 在没有缓存前缀的情况下处理一个提示。经过 QKV 投影与位置编码后，注意力直接作用于当前提示的 BF16 Q 与 FP8 K/V 张量。同一份当前 K/V 也会从 FP8 量化为 NVFP4 并写入持久缓存，供后续 extend 与 decode 步骤使用。

在这条路径中，量化后的 NVFP4 KV 数据被写入 KV 缓存，但注意力在量化前直接消费 FP8 KV。该阶段不从 KV 缓存读取任何数据。

**路径 2：分块 prefill / Extend**

*分块 prefill* 每次只处理提示的一部分。*extend* 操作类似地把新 token 加到已有上下文上。两种情况下注意力都需要两个 K/V 来源：缓存前缀与当前块。

对缓存前缀，SGLang 收集相关 NVFP4 条目、反量化并填充一个 FP8 工作区。一对 K/V 工作区缓冲在各层间共享，避免每层都分配完整 FP8 工作区。

当前块走另一条路径：其 KV 数据在 QKV 投影后拷入 FP8 工作区。注意力随后作用于 FP8 工作区中的 KV，与初始 prefill 类似。当前块的 KV 也被量化并存入 NVFP4 缓存供未来步骤使用。

**路径 3：Decode**

在 decode 阶段，注意力 kernel 直接从 NVFP4 KV 缓存读取 NVFP4 KV，在 kernel 内即时反量化为 FP8，然后用反量化后的值参与后续计算。因此 decode 步不需要单独的反量化操作。

与 prefill 不同，decode 时 query 序列长度很短，而 KV 序列长度往往大得多。此时注意力性能完全受内存读取限制。在 kernel 内做反量化避免了独立反量化操作中读写整个 KV 缓存的额外内存往返，显著提升性能。

## NVFP4 KV 解码注意力 Kernel 实现

当前在 SM120 上的实现消费 BF16 query 与 NVFP4 KV，并以 BF16 执行矩阵乘法。

如图 3，kernel 把打包的 K/V tile 及其 E4M3 块 scale 载入共享内存，然后在寄存器中解包并缩放数值。它用 `cvt.rn.bf16x2.e2m1x2` 把成对的 E2M1 值转换为 BF16，E4M3 块 scale 也转为 BF16。打包乘法指令把缩放因子应用到成对数值上，随后注意力矩阵乘法作用于反量化后的 K/V。全局 K/V scale 通过注意力 BMM 的缩放参数提供。

![图 3. NVFP4 KV 注意力解码 kernel 设计](/images/blog/nvfp4-kv-cache/decode-kernel.svg)

***图 3.** NVFP4 KV 注意力解码 kernel 设计*

每 16 个 NVFP4 值的块占用 8 字节打包数据加 1 字节块 scale 元数据。相比 FP8 数据的 16 字节，即：

$$\frac{8 + 1}{16} = 0.5625$$

换言之，对相同数量的 K/V 值，打包数据与块 scale 只需 FP8 存储量的约 56%。该计算未计入少量全局 scale 元数据与其他池或工作区开销。它说明了减少 GPU 内存读取流量、提升解码效率的机会。

## 实验与结果

### 准确性

我们在 Qwen3.5-397B-A17B 与 Qwen3.8-27B 上用多种准确率基准评估 FP8 与 NVFP4 KV 缓存：GSM8K、GPQA-Diamond、AIME 2025 与 SWE-bench（仅在 Qwen3.8-27B 上）。两种 KV 缓存配置使用相同的 FP8 模型权重。在 SGLang 中用 `--kv-cache-dtype nvfp4` 选择 NVFP4 KV 存储。详细复现步骤见附录。

GSM8K 评估一次，预留 8 个样例作 few-shot 提示后有 1,311 道计分题。因任务方差更高，GPQA-Diamond 与 AIME 各评估两次，下图报告两轮汇总准确率。

对 Qwen3.5-397B-A17B，实测差异极小（图 4）。NVFP4 在 GSM8K 上少答对一道，差异约 0.08 个百分点，而 GPQA-Diamond 与 AIME 2025 的汇总答对数完全相同。

![图 4. Qwen3.5-397B-A17B 上的准确率基准](/images/blog/nvfp4-kv-cache/qwen35-397b-accuracy.svg)

***图 4.** Qwen3.5-397B-A17B 上的准确率基准*

Qwen3.8-27B 呈现随任务而异的准确率差异（图 5）。NVFP4 在 GSM8K 上比 FP8 低 0.31 个百分点、在 GPQA-Diamond 上低 1.01 个百分点，而在 thinking/xhigh 模式的 AIME 2025 上与 FP8 持平于 98.33%。在 SWE-bench Verified 上，NVFP4 解出 500 个任务中的 381 个（76.20%），FP8 为 389 个（77.80%）——差异 1.60 个百分点。

![图 5. Qwen3.8-27B 上的准确率基准](/images/blog/nvfp4-kv-cache/qwen38-27b-accuracy.svg)

***图 5.** Qwen3.8-27B 上的准确率基准*

在这些测量中较大的模型更不敏感，但两个模型与一小组任务并不足以确立模型规模与量化容忍度之间的普遍关系。结果对 NVFP4 KV 缓存是鼓舞性的，部署时按任务验证仍然重要。

## 性能

我们在单张 NVIDIA RTX PRO 6000 Blackwell Server Edition GPU 上基准测试 Qwen3.8-27B。负载使用 32,768、163,840 与 1,048,576 token 三种固定输入长度，每请求恰好 1,024 输出 token。两种配置使用相同 FP8 权重。这些固定长度测试关闭了 radix 缓存。复现步骤见附录。

100 万 token 负载是使用显式上下文长度覆盖的性能专用实验；模型原生上下文上限是 262,144 token。在 1M 处，NVFP4 运行使用 0.75 的静态内存占比以给临时 prefill 工作区留出空间，而 FP8 用 0.90。较短上下文长度下两者都用 0.90。

我们用两个比较点来区分「匹配并发下的性能」与「支持更多并发请求带来的收益」。

### 解码性能

**匹配并发下的解码：等并发**

等并发测试在 FP8 与 NVFP4 KV 之间保持达成的解码并发不变。如图 6，在 32K、160K 与 1M 下，调度器在两种配置中都分别达到 44、10 与 1 个常驻解码请求。

![图 6. Qwen3.8-27B 上的等并发解码性能](/images/blog/nvfp4-kv-cache/decode-iso-concurrency.svg)

***图 6.** Qwen3.8-27B 上的等并发解码性能*

NVFP4 KV 在这些负载上把峰值批量解码吞吐提升约 26%–30%。在匹配峰值批量大小下，该结果与 KV 读取流量减少带来更快解码相符。

**容量驱动负载下的解码：等容量**

等容量测试提高投入并发，以压出 NVFP4 配置能多容纳的额外请求。这里「等容量」指同一 GPU 上的容量驱动比较，两种 KV 格式可用的 KV token 槽位数不同。

如图 7，32K 下达成并发从 FP8 KV 的 44 个请求升到 NVFP4 KV 的 70 个；160K 下从 10 升到 15；1M 下从 1 升到 2。峰值批量解码吞吐分别提升 37.37%、57.75% 与 78.46%。

![图 7. Qwen3.8-27B 上的等容量解码性能](/images/blog/nvfp4-kv-cache/decode-iso-capacity.svg)

***图 7.** Qwen3.8-27B 上的等容量解码性能*

这些收益结合了紧凑的 KV 读取与运行更大批次的能力。更高并发可改善注意力之外的利用率，包括模型其他处的矩阵乘法。图 8 的帕累托曲线进一步展示 NVFP4 KV 的优势：在相近并发下，NVFP4 KV 的输出吞吐与交互性都更高；此外 NVFP4 KV 还有在高并发下服务的能力，进一步提升输出吞吐。

![图 8. Qwen3.8-27B 上 32K/1K ISL/OSL 的帕累托曲线](/images/blog/nvfp4-kv-cache/decode-throughput.svg)

***图 8.** Qwen3.8-27B 上 32K/1K ISL/OSL 的帕累托曲线*

### Prefill 性能

与解码注意力（KV 缓存读取是主要瓶颈）不同，prefill 阶段是算力受限的。由于我们的配方只把 KV 数据类型改为 NVFP4，而计算数据类型不变，prefill 注意力本身不表现出性能提升。如图 9，在匹配并发下，NVFP4 的平均首 token 时间（TTFT）在这些运行中仅增加 0.20%–0.40%。这点轻微变慢主要来自 KV 缓存的量化或反量化开销。

![图 9. Qwen3.8-27B 上以 TTFT 度量的 prefill 性能](/images/blog/nvfp4-kv-cache/prefill-ttft.svg)

***图 9.** Qwen3.8-27B 上以 TTFT 度量的 prefill 性能*

在容量驱动负载下，平均 TTFT 反而下降 0.74%–10.72%。TTFT 包含准入、prefill 与排队，因此这一改善不应只归因于更快的 prefill 计算。更大的常驻缓存让更多请求得以推进，而不必等待其他请求释放 KV 槽位。例如在 1M 点，NVFP4 能容纳两个完整请求，而 FP8 只能容纳一个。

上面的解码吞吐收益也不应被解读为等价的端到端加速。在提示很长时，即使解码快了很多，prefill 仍可能主导总墙钟时间。

### 智能体化负载

智能体化负载比固定输入、固定输出的基准更复杂。它们在多轮之间交替 extend 与 decode，往往携带包含工具输出与中间推理的长历史。KV 缓存的价值取决于下一轮到来时那部分历史还有多少可用。

如果所需前缀已从所有可用缓存层中驱逐，服务器必须重算。对含数十万 token 的上下文，这会显著增加首 token 延迟，并消耗本可用于服务新工作的资源。

NVFP4 提供了在 GPU 上保留更多工作集的机会。打包数据的计算给出了相对 FP8 约 1.78× 的理想容量比（未计入工作区与其他内存开销）。实际可用容量取决于负载与配置。在内存压力会导致驱逐时，保留更多常驻前缀可减少重复 prefill 工作。

这一收益取决于负载的复用模式与服务配置。分层缓存与 KV 量化也可互为补充：一个扩展缓存层级，另一个缩小其内容占用。

我们在以下配置下测试了 AgentX 基准：单节点 8 张 NVIDIA RTX 6000D GPU，测试 Qwen3.5-397B-A17B，TP8 并行。对 NVFP4 与 FP8 KV 各扫描并发 1 到 16。基准窗口时长 1,200 秒。

结果（图 10）显示，低并发（C <= 8）时 NVFP4 KV 与 FP8 KV 性能相当。当并发超过 12，FP8 KV 的吞吐与交互性急剧下滑，而 NVFP4 KV 的吞吐持续上升。输入 token 缓存率分析（图 11）提供了证据：高并发下 FP8 KV 的缓存命中率远低于 NVFP4 KV。

![图 10. Qwen3.5-397B-A17B 上的 AgentX 性能](/images/blog/nvfp4-kv-cache/agentx-throughput.svg)

***图 10.** Qwen3.5-397B-A17B 上的 AgentX 性能*

![图 11. Qwen3.5-397B-A17B 上的 AgentX 输入 token 缓存率分析](/images/blog/nvfp4-kv-cache/agentx-cache-hit-rate.svg)

***图 11.** Qwen3.5-397B-A17B 上的 AgentX 输入 token 缓存率分析*

## 限制与进行中的事项

SGLang 中当前的 NVFP4 KV 支持是实验性的，我们正持续改进迭代。以下是我们当前支持情况与进展中事项的总结：

- **GPU 架构支持**：目前支持 SM12x 与 SM100/SM103，更多架构支持在路上。路线图见[此处](https://github.com/sgl-project/sglang/issues/29913)。
- **模型支持**：支持 GQA 模型与稀疏 MLA 模型。我们也在适配更多模型类型，如稀疏 GQA。
- **准确率改进**：我们的实验未使用 NVFP4 的按张量 FP32 全局 scale（为简单起见用 1.0）。恰当校准可减少数值上溢/下溢，并可能进一步缩小 NVFP4 与 FP8 KV 之间的准确率差距。此外我们也在试验 NVFP4 KV 之外更多 4 位配方，可能改善某些模型的准确率。

## 结论

本文分享了 NVFP4 KV 缓存的动机与实现，随后在多种模型与基准上比较了 NVFP4 KV 缓存与常用 FP8 KV 缓存的准确性与性能。

结果显示，因内存占用更小、服务并发更高，NVFP4 KV 缓存可能加速长上下文的解码。对智能体化负载而言，更小的 KV 缓存体积带来保留更多可复用上下文、提升 KV 缓存命中率的机会，为整体系统吞吐带来显著改善。

## 致谢

本博客由 SGLang、Qwen 与 NVIDIA 团队紧密协作完成。贡献者如下：

SGLang——设计讨论与代码评审：Baizhou Zhang、Brayden Zhong、Mick Qian

Qwen——FP4 KV 缓存配方设计：Yizhong Cao、Yuxin Zhou、Yi Zhang、Chengruidong Zhang、Yuyan Luo、Jianwei Zhang

NVIDIA——FP4 KV 缓存配方设计、kernel 与优化：Tian Zheng、Sam Li、Perkz Zheng、Cheng Hang、Zane Sun、Triston Cao、Mengdi Wang、Zihua Wu、Meng Wang、Enwei Zhu、Ajit Mistry、Po-Han Huang、Jack Chen、Gary Ji、Chandler Zhou、Julien Demouth

附录：复现步骤

这些示例使用 8 × RTX PRO 6000 Blackwell Server Edition（各 96 GB）上的 Qwen/Qwen3.5-397B-A17B-FP8，TP8。模型权重保持 FP8；仅 KV 缓存 dtype 在 fp8_e4m3 与 nvfp4 之间变化。

### 设置

使用支持 SM120 的 CUDA 环境。在基准提交 `c8b56b1f44d5c5370f47470ee490da3b04375e1c` 处安装带评估依赖的 SGLang：

```
pip install --upgrade "sglang[test] @ git+https://github.com/sgl-project/sglang.git@c8b56b1f44d5c5370f47470ee490da3b04375e1c#subdirectory=python"
```

启动服务：

```
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 python -m sglang.launch_server \
  --model-path Qwen/Qwen3.5-397B-A17B-FP8 \
  --trust-remote-code --tp-size 8 --kv-cache-dtype nvfp4 \
  --prefill-attention-backend flashinfer \
  --decode-attention-backend trtllm_mha \
  --disable-radix-cache --context-length 262144 \
  --mem-fraction-static 0.8 --reasoning-parser qwen3 \
  --random-seed 20260826 --watchdog-timeout 3600 \
  --host 127.0.0.1 --port 8005
```

等待服务就绪后，在另一个终端运行以下命令。模型权重与评估数据集自动下载。

### 准确率：GSM8K、GPQA-Diamond、AIME 2025

```
python -m sglang.test.run_eval --base-url http://127.0.0.1:8005 \
  --eval-name gsm8k --num-examples 1319 --num-shots 8 \
  --num-threads 1319 --max-tokens 10240 --repeat 1 \
  --temperature 0.6 --top-p 0.95 --top-k 20

python -m sglang.test.run_eval --base-url http://127.0.0.1:8005 \
  --eval-name gpqa --num-examples 198 --num-threads 512 \
  --max-tokens 81920 --repeat 2 \
  --temperature 0.6 --top-p 0.95 --top-k 20

python -m sglang.test.run_eval --base-url http://127.0.0.1:8005 \
  --eval-name aime25 --num-examples 30 --num-threads 512 \
  --max-tokens 81920 --repeat 2 \
  --temperature 0.6 --top-p 0.95 --top-k 20
```

GSM8K 用 8 道测试题作示例，剩 1,311 道计分题。GPQA 评估 198 题两次；AIME 评估全部 30 道 AIME 2025 I/II 题两次。

### 吞吐：32K 输入 / 1K 输出

使用同一服务。此示例在并发 32 下发送 128 个请求，每请求恰好 32,768 输入 token 与 1,024 输出 token。客户端使用合成 token ID，默认忽略 EOS。

```
# Warm up before measurement.
python -m sglang.benchmark.serving \
  --backend sglang --base-url http://127.0.0.1:8005 \
  --model Qwen/Qwen3.5-397B-A17B-FP8 \
  --dataset-name random-ids --tokenize-prompt \
  --random-input-len 32768 --random-output-len 16 --random-range-ratio 1 \
  --num-prompts 1 --max-concurrency 1 --request-rate inf \
  --temperature 0 --seed 20260826 --flush-cache

python -m sglang.benchmark.serving \
  --backend sglang --base-url http://127.0.0.1:8005 \
  --model Qwen/Qwen3.5-397B-A17B-FP8 \
  --dataset-name random-ids --tokenize-prompt \
  --random-input-len 32768 --random-output-len 1024 --random-range-ratio 1 \
  --num-prompts 128 --max-concurrency 32 --request-rate inf \
  --temperature 0 --seed 20260826 --flush-cache \
  --output-details --output-file nvfp4-32k-1k.jsonl
```

FP8 基线则以 `--kv-cache-dtype fp8_e4m3` 重启服务。并发 32 是示例比较点，并非峰值吞吐声明。

### AgentX

**1. 准备环境**

在分开的两个环境中按以下修订版本安装 SGLang 与 SemiAnalysis AgentX 测试工具：

SGLang: c8b56b1f44d5c5370f47470ee490da3b04375e1c

[AgentX harness](https://github.com/SemiAnalysisAI/agentx-harness): 56a0cf70f4c0359454ee4bd15a17770b541a3e3e

下载模型并确保能访问 harness 数据集 semianalysis_cc_traces_weka_062126_256k。

**2. 启动 SGLang**

在 SGLang 环境中运行。先用 fp8_e4m3；其扫描完成后停掉服务，改用 nvfp4 重跑。

```
export MODEL_PATH=/path/to/Qwen3.5-397B-A17B-FP8
export KV_DTYPE=fp8_e4m3  # Repeat with nvfp4.
export CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7

python -m sglang.launch_server \
  --model-path "$MODEL_PATH" \
  --served-model-name Qwen/Qwen3.5-397B-A17B-FP8 \
  --trust-remote-code --tp-size 8 \
  --kv-cache-dtype "$KV_DTYPE" \
  --prefill-attention-backend flashinfer \
  --decode-attention-backend trtllm_mha \
  --context-length 262144 --mem-fraction-static 0.8 \
  --reasoning-parser qwen3 --random-seed 20260827 \
  --watchdog-timeout 3600 \
  --enable-metrics --enable-cache-report \
  --host 127.0.0.1 --port 8005
```

等待就绪并核对 /server_info：TP8、请求的 KV dtype、分层缓存禁用、radix 缓存启用。

**3. 运行扫描**

在 AgentX 环境中另开终端，把 MODEL_PATH 与 KV_DTYPE 设为与运行中的服务一致。每次扫描使用新的结果目录。

```
export MODEL_PATH=/path/to/Qwen3.5-397B-A17B-FP8
export KV_DTYPE=fp8_e4m3  # Match the running server.
export AIPERF_DATASET_CONFIGURATION_TIMEOUT=1800
export AIPERF_SERVICE_PROFILE_CONFIGURE_TIMEOUT=1800
export AIPERF_HTTP_KEEPALIVE_TIMEOUT=4
export AIPERF_HTTP_TCP_USER_TIMEOUT=1000000

set -euo pipefail
for C in 1 4 8 12 13 14 16; do
  OUT="results/${KV_DTYPE}/c${C}"
  mkdir -p "$OUT"

  # Require a successful cold reset before each point.
  RESET=$(curl -fsS -X POST http://127.0.0.1:8005/flush_cache)
  [[ "${RESET,,}" == *"cache flushed"* ]] || { echo "$RESET"; exit 1; }
  curl -fsS http://127.0.0.1:8005/metrics > "$OUT/metrics_before.prom"

  aiperf profile \
    --scenario inferencex-agentx-mvp \
    --url http://127.0.0.1:8005 \
    --model Qwen/Qwen3.5-397B-A17B-FP8 \
    --tokenizer "$MODEL_PATH" --endpoint-type chat \
    --public-dataset semianalysis_cc_traces_weka_062126_256k \
    --concurrency "$C" --benchmark-duration 1200 --streaming \
    --system-idle-gap-cap-seconds 10.0 \
    --trajectory-start-min-ratio 0.0 --trajectory-start-max-ratio 1.0 \
    --cache-bust first_turn_prefix --use-server-token-count \
    --extra-inputs ignore_eos:true --random-seed 20260707 \
    --burst-phase-starts --ui simple --artifact-dir "$OUT/profile"

  curl -fsS http://127.0.0.1:8005/metrics > "$OUT/metrics_after.prom"
  # Clean up remaining server work only after profiling and export finish.
  curl -fsS -X POST http://127.0.0.1:8005/abort_request \
    -H 'Content-Type: application/json' -d '{"abort_all":true}'
done
```
