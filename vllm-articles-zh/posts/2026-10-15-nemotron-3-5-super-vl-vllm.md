---
title: "宣布 NVIDIA Nemotron 3.5 Super VL 在 vLLM 上的 Day 0 支持"
title_en: "Announcing Day 0 Support for NVIDIA Nemotron 3.5 Super VL on vLLM"
date: 2026-10-15
source: https://vllm.ai/blog/2026-10-15-nemotron-3-5-super-vl-vllm
crawled: 2026-12-22
translated: 2026-12-22
---

# 宣布 NVIDIA Nemotron 3.5 Super VL 在 vLLM 上的 Day 0 支持

> 原文：[Announcing Day 0 Support for NVIDIA Nemotron 3.5 Super VL on vLLM](https://vllm.ai/blog/2026-10-15-nemotron-3-5-super-vl-vllm) · vLLM 博客

作者：NVIDIA Nemotron 团队

[#model-support](https://vllm.ai/blog/tags/model-support)

常驻型（always-on）智能体越来越需要解读视觉信息、对其展开推理、使用工具并执行动作。这些工作流需要一个把多模态理解与高精度执行结合起来的模型。

NVIDIA Nemotron 3.5 Super VL 是一个开放的、可定制的多模态模型，为长时间运行的智能体而打造，帮助开发者在专用工作流上把准确性与效率最大化。

它把推理、指令遵循与工具使用，同文本、图像、文档与视频理解结合到一个模型中，减少了分别部署文本与视觉模型的需要，并帮助在工作流各步之间保持任务相关的上下文。

Nemotron 3.5 Super VL 构建在总参数 1200 亿、激活参数 120 亿的混合专家（MoE）架构之上，在专用的常驻智能体任务上平衡准确性与效率。组织可以用 NVIDIA NeMo，以自己的数据、工具、策略和工作流对其进行后训练。

在一个模型体系（system of models）中，Nemotron 3.5 Super VL 被定位为默认的高精度智能体执行模型，具备原生的文档、图像与视频理解。它与负责大批量文本执行的 NVIDIA Nemotron 3.5 Lightning、以及负责最困难纯文本推理的 NVIDIA Nemotron 3 Ultra 互为补充。

Nemotron 3.5 Super VL 面向多模态常驻智能体的两个实际需求：

- **原生视觉理解与智能体执行：** 该模型把高精度推理和工具使用与文档、图像、视频理解结合在一起，在专用工作流中保持任务相关的上下文。
- **高效、可控的部署：** 混合 Mamba-Transformer 架构、多 token 预测与 NVFP4 量化旨在提升生成效率，并为更多并发长上下文会话腾出余量。

## TL;DR：关于 NVIDIA Nemotron 3.5 Super VL

- **架构：** 混合专家设计，总参数 120B，激活参数 12B
- **模态：** 输入为文本、图像、文档与视频；输出为文本
- **优化：** C-RADIOv4 视觉编码器、混合 Mamba-Transformer 架构、多 token 预测与 NVFP4 量化
- **模型角色：** 面向模型体系的高精度智能体执行，具备原生视觉理解
- **定制：** 用 NVIDIA NeMo，以组织专属的数据、工具、策略与工作流做后训练
- **部署：** 用 NVIDIA NIM 在云端与数据中心环境做优化的生产服务
- **部署目标：** 1x GB10、B200、B300、RTX PRO 6000、H200 与 2x H100
- **获取方式：**
  - 从 Hugging Face 下载模型权重：[BF16](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-BF16) 与 [NVFP4](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4)
  - 用 vLLM 运行 Nemotron 3.5 Super VL，参见入门 [cookbook](https://github.com/NVIDIA-NeMo/Nemotron/blob/main/usage-cookbook/Nemotron-3.5-Super-VL/vllm_cookbook.ipynb)

## 用 vLLM 运行高吞吐推理

Nemotron 3.5 Super VL 面向广泛的 NVIDIA 平台。vLLM 提供把该模型带入生产工作流所需的服务层，包括连续批处理、前缀缓存、投机解码以及 OpenAI 兼容的 API。

BF16 checkpoint 为部署提供了直接的基线。发布时也提供 NVFP4 版本，适合能利用低精度推理的环境。

### 安装 vLLM

```
docker pull vllm/vllm-openai:v0.31.0

docker run --rm -it --gpus all --ipc=host --network=host \
  -v ~/.cache/huggingface:/root/.cache/huggingface \
  --entrypoint /bin/bash \
  vllm/vllm-openai:v0.31.0
```

### 服务该模型

以下 NVFP4 启动配置是 1× GB200 配置的示例。使用前请在目标硬件上验证。

```
vllm serve nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4 \
  --served-model-name nemotron-3.5-super \
  --trust-remote-code \
  --max-model-len 114688 \
  --reasoning-parser nemotron_v3 \
  --speculative-config.method mtp \
  --speculative-config.num_speculative_tokens 5
```

服务器运行起来后，应用程序可以通过 OpenAI 兼容客户端发送 prompt：

```
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8000/v1", api_key="null")

response = client.chat.completions.create(
    model="nemotron-3.5-super",
    messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "Describe what happens in this video."},
                {
                    "type": "video_url",
                    "video_url": {"url": "https://example.com/clip.mp4"}
                },
            ],
        }
    ],
    temperature=1.0,
    top_p=0.95,
    max_tokens=4096,
)

print(response.choices[0].message.reasoning)  # thinking trace
print(response.choices[0].message.content)    # final answer
```

## 用投机解码加速长程智能体工作流

Nemotron 3.5 Super VL 支持多 token 预测（Multi-Token Prediction，MTP），在保持目标模型输出质量的同时加速 token 生成。

Nemotron 3.5 Super VL 内置了多 token 预测（MTP）头。解码时，这些头提议未来的 token，再由目标模型验证，从而减少较长响应所需的串行生成步数。

例如，也可以用三个投机 token 启用 MTP：

```
vllm serve nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4 \
  --served-model-name nemotron-3.5-super \
  --trust-remote-code \
  --speculative-config.method mtp \
  --speculative-config.num_speculative_tokens 3
```

## 为专用的常驻智能体工作流而生

组织可以用 NVIDIA NeMo 让 Nemotron 3.5 Super VL 适配自己的术语、数据、策略、工具与工作流。这让一个通用多模态模型成为领域专属智能体任务的专用执行引擎，同时保持对模型行为与数据处理方式的控制。

### 示例用例

- **客户服务：** 解读客户提供的文档与图像、应用策略并使用服务工具，解决多步骤请求。
- **文档智能：** 解读包括 OCR、表格、图表与页面布局在内的复杂文档，以提取信息并生成摘要或报告。
- **企业生产力：** 通过解读视觉信息、对其展开推理并使用工具，完成多步骤任务。
- **视频理解：** 从视频中提取关键信息，支持搜索、内容审查、广告、零售与事件分析。
- **网络调研：** 跨网站搜索、整合来自多个来源的信息并验证结果。

## 多模态智能体任务的准确性与效率

Nemotron 3.5 Super VL 旨在为专用多模态智能体任务提供高准确性，同时每个 token 只使用其总参数的一个子集。混合 Mamba-Transformer 架构与多 token 预测，加上 NVFP4 量化，有助于加速输出生成。

如图 1 所示，在单 GPU 上，该模型在同量级的其他[开放模型](https://www.nvidia.com/en-us/glossary/open-models/)中，智能体任务吞吐量最高可达 5 倍。

![Nemotron 3.5 Super VL 在 100,000 输入 token 下达到每秒超过 600 个输出 token，与其他开放模型对比。](https://vllm.ai/blog-assets/figures/2026-nemotron-3-5-super-vl/figure1-agentic-throughput.png)

Nemotron 3.5 Super VL 在 100,000 输入 token 下达到每秒超过 600 个输出 token，与其他开放模型对比。

图 1. Nemotron 3.5 Super VL 在 Baseten 端点上的 Artificial Analysis Intelligence Index 智能体任务中交付超过 600 TPS。

如图 2 所示，与同量级的其他领先开放模型相比，Nemotron 3.5 Super VL 完成任务快 4 倍。

![比较四块 B200 GPU 上 SWE-bench Pro 准确率与完成 10,000 个任务所需小时数的图表；Nemotron 3.5 Super VL 的完成时间最短。](https://vllm.ai/blog-assets/figures/2026-nemotron-3-5-super-vl/figure2-b200-task-completion.png)

比较四块 B200 GPU 上 SWE-bench Pro 准确率与完成 10,000 个任务所需小时数的图表；Nemotron 3.5 Super VL 的完成时间最短。

图 2. Nemotron 3.5 Super VL 利用更高的吞吐量与 token 效率，实现快 4 倍的任务完成。

作为背景，图 3 给出相关模型 Nemotron 3.5 Super 在 DGX Spark 上的对比。该图测量的不是 Nemotron 3.5 Super VL。

![Nemotron 3.5 Super（与 Super VL 不同的模型）在 local.ai 智能指数上得分 80，在 DGX Spark 上每任务 6.5 分钟。](https://vllm.ai/blog-assets/figures/2026-nemotron-3-5-super-vl/figure3-dgx-spark-pareto.png)

Nemotron 3.5 Super（与 Super VL 不同的模型）在 local.ai 智能指数上得分 80，在 DGX Spark 上每任务 6.5 分钟。

图 3. Nemotron 3.5 Super 在 DGX Spark 效率前沿上。

### 开始使用

准备好构建能看、能推理、能行动的智能体了吗？

- 从 Hugging Face 下载模型权重：[BF16](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-BF16) 与 [NVFP4](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4)
- 用 vLLM 运行 Nemotron 3.5 Super VL，参见入门 [cookbook](https://github.com/NVIDIA-NeMo/Nemotron/blob/main/usage-cookbook/Nemotron-3.5-Super-VL/vllm_cookbook.ipynb)

### 致谢

NVIDIA: Nirmal Kumar Juluru, Anusha Pant, Faradawn Yang, Pen Chung Li, Alex Steiner, Ran Zilberstein, Nave Assaf, Amir Klein
