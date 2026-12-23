---
title: "vLLM 上的 Muse Glimmer 1.5：从 DGX Spark 到数据中心"
title_en: "Muse Glimmer 1.5 on vLLM: From DGX Spark to the Datacenter"
date: 2026-12-21
source: https://vllm.ai/blog/2026-12-21-muse-glimmer-1-5
crawled: 2026-12-23
translated: 2026-12-23
---

# vLLM 上的 Muse Glimmer 1.5：从 DGX Spark 到数据中心

> 原文：[Muse Glimmer 1.5 on vLLM: From DGX Spark to the Datacenter](https://vllm.ai/blog/2026-12-21-muse-glimmer-1-5) · vLLM 博客

作者：vLLM 团队和 Inferact

[#model-support](https://vllm.ai/blog/tags/model-support)[#performance](https://vllm.ai/blog/tags/performance)[#multimodal](https://vllm.ai/blog/tags/multimodal)[#speculative-decoding](https://vllm.ai/blog/tags/speculative-decoding)

![vLLM 上的 Muse Glimmer 1.5：29.6B 参数，1M token 上下文。三个滑动窗口层加一个全局层，重复 13 次，共 52 层。](https://vllm.ai/blog-assets/figures/muse-glimmer-1-5/architecture.png)

vLLM 上的 Muse Glimmer 1.5：29.6B 参数，1M token 上下文。三个滑动窗口层加一个全局层，重复 13 次，共 52 层。

Meta 发布了 [Muse Glimmer 1.5](https://research.meta.ai/blog/muse-glimmer-1-5)，这是一个面向单 GPU 智能体工作与编程的 30B 多模态模型，vLLM 从 day 0 起提供支持。它保留了 Muse Glimmer 1.0 的高效架构，并在能力上实现重大飞跃。在 `xhigh` 推理努力下，Meta 报告其 **DeepSWE v1.1 得分 74.1**、**AutomationBench-AA 得分 65.0**、**OSWorld v2.1 得分 32.1**——据 Meta 所述，这样的表现此前只有数千亿参数的模型才能达到。Glimmer 还用更少的 token 达到这一水平：推理轨迹更短，工具调用更少。它能读取图像和视频，允许把推理努力从 `low` 设到 `xhigh`，并可容纳最多一百万 token 的上下文。Meta 以 Apache 2.0 许可发布 BF16 和两个 4 位检查点，每个都附带用于投机解码的 DFlash2 起草器。

无论你想在哪里运行 Muse Glimmer 1.5，vLLM 都能服务它：在 NVIDIA DGX Spark 或 GeForce RTX 5090 上本地运行，或在 NVIDIA 和 AMD 数据中心 GPU 上大规模运行——所有平台上都有相同的 OpenAI 兼容 API、工具调用、推理以及 DFlash2 投机解码。

## TL;DR

- **DGX Spark 和 RTX 5090 上的本地 AI。**NVFP4 检查点（17.4 GB）及其 DFlash2 起草器（1.9 GB）可以装进一张 32 GB 的 RTX 5090，并为 KV 缓存留出空间。对单个用户，vLLM 在 **RTX 5090 上解码 413.5 tokens/s**，在 **DGX Spark 上解码 64.7 tokens/s**。
- **在 NVIDIA 和 AMD 上大规模运行。**在 128 个并发请求下，单张 GPU 在 **GB300 上提供 9,919 输出 tokens/s**，GB200 上为 8,805，**AMD Instinct MI355X 上为 5,072**。
- **随负载自适应的 DFlash2。**在 GB300 上对单个用户，Glimmer 每个验证步前进 4.7 个 token（31 次运行的中位数）。随着批大小增长，vLLM 对每个请求检查更少的草稿 token，从 15 个降到 3 个。
- **AMD 上的 MXFP4。**在 MI355X 上，vLLM 在加载时把 NVFP4 检查点的前馈层转换为 MXFP4，使 AITER 以 MXFP4 运行它们。

我们提供带 Muse Glimmer 1.5 支持的 Docker 镜像：面向 NVIDIA（x86\_64 和 arm64）的 `vllm/vllm-openai:muse-glimmer-15` 和面向 AMD 的 `vllm/vllm-openai-rocm:muse-glimmer-15`。在 NVIDIA Blackwell 数据中心 GPU 上：

```
docker run --gpus all --ipc=host -p 8000:8000 \
  -v ~/.cache/huggingface:/root/.cache/huggingface \
  vllm/vllm-openai:muse-glimmer-15 meta-models/Muse-Glimmer-1.5-30B-NVFP4 \
  --max-model-len auto --max-num-seqs 128 --generation-config auto \
  --enable-auto-tool-choice --tool-call-parser muse_glimmer --reasoning-parser muse_glimmer \
  --speculative-config '{"method": "dflash", "model": "meta-models/Muse-Glimmer-1.5-30B-NVFP4-assistant", "num_speculative_tokens": 15, "num_speculative_tokens_per_batch_size": [[1, 7, 15], [8, 31, 7], [32, 128, 3]]}'
```

DGX Spark 在 CPU 和 GPU 之间共享内存，需要为 vLLM 所占份额设置上限：

```
docker run --gpus all --ipc=host -p 8000:8000 \
  -v ~/.cache/huggingface:/root/.cache/huggingface \
  vllm/vllm-openai:muse-glimmer-15 meta-models/Muse-Glimmer-1.5-30B-NVFP4 \
  --max-model-len auto --max-num-seqs 64 --gpu-memory-utilization 0.7 --generation-config auto \
  --kernel-config '{"linear_backend_per_quant": {"nvfp4_w4a16": "humming"}}' \
  --enable-auto-tool-choice --tool-call-parser muse_glimmer --reasoning-parser muse_glimmer \
  --speculative-config '{"method": "dflash", "model": "meta-models/Muse-Glimmer-1.5-30B-NVFP4-assistant", "num_speculative_tokens": 15, "num_speculative_tokens_per_batch_size": [[1, 3, 15], [4, 15, 7], [16, 31, 3], [32, 64, 2]]}'
```

在 AMD Instinct MI355X 或 MI350X 上：

```
docker run --device=/dev/kfd --device=/dev/dri --group-add video --ipc=host -p 8000:8000 \
  -v ~/.cache/huggingface:/root/.cache/huggingface \
  -e VLLM_ROCM_USE_AITER=1 \
  vllm/vllm-openai-rocm:muse-glimmer-15 meta-models/Muse-Glimmer-1.5-30B-NVFP4 \
  --max-model-len auto --max-num-seqs 128 --generation-config auto \
  --attention-backend ROCM_AITER_FA \
  --quantization-config '{"targets": {"model.layers.*.mlp.*": "mxfp4"}}' \
  --kernel-config '{"linear_backend_per_quant": {"mxfp4": "aiter"}}' \
  --enable-auto-tool-choice --tool-call-parser muse_glimmer --reasoning-parser muse_glimmer \
  --speculative-config '{"method": "dflash", "model": "meta-models/Muse-Glimmer-1.5-30B-NVFP4-assistant", "num_speculative_tokens": 15, "num_speculative_tokens_per_batch_size": [[1, 3, 15], [4, 9, 7], [10, 128, 3]]}'
```

发布镜像包含 [Glimmer 支持](https://github.com/vllm-project/vllm/pull/75696)和[解码器优化](https://github.com/vllm-project/vllm/pull/76086)。其他配置请参见 [vLLM recipe](https://recipes.vllm.ai/meta-models/Muse-Glimmer-1.5-30B)。

## 模型架构

Muse Glimmer 1.5 保留了 Muse Glimmer 1.0 的架构。

| 项目 | 详情 |
| --- | --- |
| **参数** | 29.6B，其中包含一个用于图像和视频的 1.8B ViT-G/14 编码器 |
| **层数** | 52 层：三个滑动窗口层（2,048 token）加一个全局层，重复 13 次 |
| **注意力** | 32 个查询头和 2 个 KV 头，注意力输出上带一个可学习的门控 |
| **上下文** | 1M token |
| **检查点** | BF16、NVFP4 和 INT4，各带一个 DFlash2 起草器；vLLM 服务 BF16 和 NVFP4 |

只有 13 个全局层为整个上下文保留键值，且每层只保留 2 个 KV 头，因此长上下文的代价依然很低。据 Meta 报告，NVFP4 权重加上容纳完整 1M token 上下文的 4 位 KV 缓存约需 22 GiB。

## 在 vLLM 中服务 Muse Glimmer 1.5

**DFlash2 投机解码。**一个轻量的 DFlash2 起草器读取 Glimmer 的隐藏状态，一次提出 15 个 token。Glimmer 在一次前向传播中检查全部草稿，保留正确的前缀外加自己的一个 token。对单个用户来说，每个请求检查 15 个草稿开销不大；但在 128 个请求下，这意味着每步 2,048 个位置。vLLM 的 `num_speculative_tokens_per_batch_size` 会在批变大时验证更少的草稿，使每个请求在各种负载下都能从 DFlash2 中获益最多。

![在 GB200、GB300 和 RTX 5090 上，目标模型在批大小 1 到 7 时每请求检查 15 个预测，8 到 31 时检查 7 个，32 到 128 时检查 3 个。](https://vllm.ai/blog-assets/figures/muse-glimmer-1-5/verification.png)

在 GB200、GB300 和 RTX 5090 上，目标模型在批大小 1 到 7 时每请求检查 15 个预测，8 到 31 时检查 7 个，32 到 128 时检查 3 个。

*图 1：Glimmer 在 GB200、GB300 和 RTX 5090 上每个请求验证多少个草稿。DGX Spark 和 MI355X 使用各自的调度，见上文命令。*

**更精简的解码器。**大部分工作投入了解码器本身：

- **更少、更融合的内核。**查询、键、值和门控投影合并为一次矩阵乘法运行。归一化、旋转位置编码、注意力门控与 NVFP4 量化与周围操作融合执行。
- **无需 `torch.compile` 的图。**vLLM 把每个解码步重放为一张 CUDA 或 HIP 图，无需编译模型。在 MI355X 上，worker 启动时间从 96 秒降到 39 秒。

与使用相同 DFlash2 调度的[上游 vLLM](https://github.com/vllm-project/vllm/commit/5abeebdb5b181f4c625f00d58ae0cabb58c179d0) 相比，解码器改动使单用户解码在 GB200 上快 29%、GB300 上快 22%。128 个请求下的吞吐量分别提升 14% 和 17%。

**推理、工具调用与视频。**`muse_glimmer` 解析器把 Glimmer 的推理与回答分开，并将工具调用以结构化的 `tool_calls` 返回。vLLM 按照 Glimmer 自身处理器的方式采样视频帧，因此视频无需额外标志即可工作。

## 性能

我们每次在单张 GPU 上运行同一组编程与数学提示词的混合负载，启用 DFlash2、中等推理努力和 1,024 token 输出上限。五个系统全部服务 NVFP4 检查点。

| GPU | 单用户解码 | 32 请求总量 | 64 请求总量 | 128 请求总量 |
| --- | --- | --- | --- | --- |
| GB200 | 838.9 | 4,995 | 7,291 | 8,805 |
| GB300 | 804.3 | 5,850 | 7,728 | 9,919 |
| MI355X（MXFP4 MLP） | 548.1 | 3,091 | 3,956 | 5,072 |
| DGX Spark | 64.7 | 393 | 492 | — |
| RTX 5090 | 413.5 | 1,454 | — | — |

*输出 tokens/s 的中位数。第一列测量首 token 之后的解码速度，其余列测量所有请求的总输出（包括处理提示词所花的时间）。RTX 5090 在 400 W 功耗限制下运行。*

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/muse-glimmer-1-5-throughput.html)

*图 2：单张 GPU 上总输出吞吐量与每用户解码速度的关系，每个并发一个点。选择一个 GPU 和一个并发，或[全屏打开](https://vllm.ai/blog-assets/interactive_pages/muse-glimmer-1-5-throughput.html)。*

**在桌面上。**单张 RTX 5090 可服务 16 个并发请求，每个约 120 tokens/s；一台 DGX Spark 在 64 个请求下提供 492 tokens/s。

**在数据中心。**单张 GB300 给单个用户 804 tokens/s。在 64 个并发请求下，每个用户仍有 213 tokens/s，总计 7,728 tokens/s。

**准确率。**在 198 道 GPQA Diamond 题目的五轮测试中，Glimmer 在 GB200 上得分 87.6%，GB300 上 88.0%，MI355X 上 87.1%。

## 使用方法

服务器提供 OpenAI 兼容 API。对于编程和工具使用，Meta 推荐 `high` 或 `xhigh` 推理努力：

```
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8000/v1", api_key="EMPTY")
response = client.chat.completions.create(
    model=client.models.list().data[0].id,
    messages=[{
        "role": "user",
        "content": (
            "My dashboard counts a $120 annual subscription as $120 per month. "
            "Write a Python function that returns the monthly cost in cents, "
            "with a regression test for this case."
        ),
    }],
    reasoning_effort="high",
    temperature=1.0,
    top_p=0.95,
    extra_body={"top_k": 64},
)
print(response.choices[0].message.content)
```

要为 Glimmer 配备工具，请在 `tools` 中传入它们的 schema；它会在 `message.tool_calls` 中返回函数调用。

## 致谢

感谢 Meta 团队发布 Muse Glimmer 1.5 及其 DFlash2 起草器；感谢 FlashInfer 和 AITER 团队提供这一支持所依赖的内核；也感谢 vLLM 社区，包括把 [Glimmer 支持](https://github.com/vllm-project/vllm/pull/75696)带入 vLLM 的贡献者们。
