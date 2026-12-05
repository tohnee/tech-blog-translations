---
title: "SGLang 为 NVIDIA Nemotron 3.5 Super VL 提供 Day-0 支持"
title_en: "SGLang Adds Day-0 Support for NVIDIA Nemotron 3.5 Super VL"
author: "NVIDIA Nemotron Team"
date: "October 15, 2026"
previewImg: /images/blog/nemotron-3-5-super-vl/image1.png
source: https://lmsys.org/blog/2026-10-15-nvidia-nemotron-3-5-super-vl/
translated: 2026-12-05
type: blog
---

# SGLang 为 NVIDIA Nemotron 3.5 Super VL 提供 Day-0 支持

> 原文：[SGLang Adds Day‑0 Support for NVIDIA Nemotron 3.5 Super VL](https://lmsys.org/blog/2026-10-15-nvidia-nemotron-3-5-super-vl/) · LMSYS Blog · NVIDIA Nemotron Team

NVIDIA Nemotron 团队 2026 年 10 月 15 日

本页目录

- [TL;DR](#tldr)
- [使用 SGLang 安装与快速上手](#installation-and-quick-start-with-sglang)
- [通过多 token 预测优化推理](#optimized-inference-with-multi-token-prediction)
- [使用 MTP 运行 Nemotron 3.5 Super VL](#run-nemotron-35-super-vl-with-mtp)
- [为专业化、持续在线的智能体工作流而生](#built-for-specialized-always-on-agent-workflows)
- [示例用例](#example-use-cases)
- [面向多模态智能体任务的精度与效率](#accuracy-and-efficiency-for-multimodal-agent-tasks)
- [开始使用](#get-started)
- [致谢](#acknowledgements)

持续在线的 AI 智能体（agent）不能只是生成文本。它们需要理解视觉信息、在长时任务中推理，并在文档、应用与视频之间可靠地使用工具。

NVIDIA Nemotron 3.5 Super VL 是一款开放的多模态模型，专为文本、图像、文档与视频输入设计，并输出文本以支持智能体推理与工具使用。其专家混合（MoE）架构拥有 1200 亿总参数，每个 token 激活 120 亿参数。

Nemotron 3.5 Super VL 为可定制以及在专业化企业工作流中部署而设计。在 Nemotron 3 系列模型中，它作为高精度多模态执行模型，与 Nemotron 3.5 Lightning 和 Nemotron 3 Ultra 形成互补。

在生产级推理服务方面，SGLang 为连续批处理、前缀复用、投机解码以及 OpenAI 兼容 API 提供了一条高性能路径。

本文介绍使用 SGLang 部署该模型的快速上手指南。

## TL;DR

- **架构：** 1200 亿参数的专家混合模型，每个 token 激活 120 亿参数。
- **模态：** 支持文本、图像、文档与视频输入；文本输出。
- **核心优化：** C-RADIOv4 视觉编码器、Mamba-Transformer 混合架构、多 token 预测（MTP）以及 NVFP4 量化。
- **智能体角色：** 为能够感知、推理与行动的智能体提供高精度、多模态的理解与执行能力。
- **定制：** 通过 NVIDIA NeMo 进行后训练，以适应特定领域与专业化工作流。
- **推理服务：** 基于 SGLang 的部署，提供 OpenAI 兼容 API、前缀缓存、连续批处理与投机解码。
- **部署目标：** DGX Spark、1x GB10、B200、B300、RTX PRO 6000、H200 以及 2x H100
- **边缘设备性能：** 可在单个 DGX Spark 与 RTX 6000 PRO 上本地运行，在后者上达到 243.9 tok/s
- 从 Hugging Face 下载模型权重：[BF16](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-BF16) 与 [NVFP4](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4)
- 使用入门 [cookbook](https://docs.sglang.io/cookbook/autoregressive/NVIDIA/Nemotron3.5-Super) 通过 SGLang 运行 Nemotron 3.5 Super VL。

## 使用 SGLang 安装与快速上手

SGLang 为高吞吐多模态推理提供服务层，支持连续批处理、前缀缓存、投机解码以及 OpenAI 兼容 API。

```
docker pull lmsysorg/sglang:v0.5.21

docker run --rm -it \
  --gpus all \
  --network host --ipc host \
  -v ~/.cache/huggingface:/root/.cache/huggingface \
  --entrypoint /bin/bash \
  lmsysorg/sglang:v0.5.21
```

在容器内启动模型服务器：

```
sglang serve \
  --model-path nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4 \
  --trust-remote-code \
  --reasoning-parser nemotron_3 \
  --speculative-algorithm EAGLE \
  --speculative-num-steps 5 \
  --speculative-eagle-topk 1 \
  --speculative-num-draft-tokens 6 \
  --port 8000
```

## 通过多 token 预测优化推理

Nemotron 3.5 Super VL 内置了多 token 预测头。MTP 可以在解码过程中提出多个未来 token 并对其进行验证，从而加速长时间运行的智能体工作负载，同时保持模型的输出质量目标。

SGLang 可以在启动时暴露投机解码控制项。借助 MTP，SGLang 在单个 RTX 6000 PRO 上可达到 243.9 tok/s。

### 使用 MTP 运行 Nemotron 3.5 Super VL

```
sglang serve \
  --model-path nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4 \
  --trust-remote-code \
  --speculative-algorithm EAGLE \
  --speculative-num-steps 5 \
  --speculative-eagle-topk 1
```

## 为专业化、持续在线的智能体工作流而生

Nemotron 3.5 Super VL 将智能体执行与视觉理解相结合。它可以对屏幕截图、文档、应用界面与视频进行推理，并生成智能体可用于规划行动、调用工具以及推进工作流的文本。

组织可以使用 NVIDIA NeMo 针对特定领域的术语、任务、策略与工具使用模式来适配该模型。其目标是得到一个可控的模型，既能专业化定制，又不放弃一致的部署路径。

### 示例用例

- **客户服务：** 理解屏幕截图、表单、收据与账户文档，同时引导或执行下一步操作。
- **文档智能：** 在视觉丰富的报告、演示文稿、表格与扫描材料之间进行抽取、比较与推理。
- **企业生产力：** 理解应用界面，支持跨业务软件的多步工作流。
- **视频理解：** 分析长视频，并将视觉事件与智能体的推理过程联系起来。
- **网络调研：** 在迭代式调研任务中结合页面理解、视觉解释与工具使用。

## 面向多模态智能体任务的精度与效率

该模型的稀疏 1200 亿参数架构每个 token 激活 120 亿参数，在模型容量与服务效率之间取得平衡。Mamba-Transformer 混合设计、MTP、LatentMoE 与 NVFP4 量化旨在提升长上下文、多模态智能体工作负载的吞吐量与内存效率。

如图 1 所示，在单个 GPU 上，该模型在智能体任务上的吞吐量相比其规模类别中的其他[开放模型](https://www.nvidia.com/en-us/glossary/open-models/)最高可快 5 倍。

![在 100,000 输入 token 下，开放权重模型的 Artificial Analysis 智能指数与输出速度对比，突出显示 Nemotron 3.5 Super VL 以及 5 倍速度对比](/images/blog/nemotron-3-5-super-vl/image1.png)

***图 1.** Nemotron 3.5 Super VL 在 Baseten 端点上的 Artificial Analysis 智能指数智能体任务中提供超过 600 TPS。*

如图 2 所示，与规模相近的其他领先开放模型相比，Nemotron 3.5 Super VL 完成任务的速度快 4 倍。

![在 4x B200 GPU 上以 NVFP4 精度、每用户每秒 50 token 运行 10,000 个任务的 SWE-bench Pro 准确率与完成小时数对比。Nemotron 3.5 Super VL 的完成时间最短](/images/blog/nemotron-3-5-super-vl/image2.png)

***图 2.** Nemotron 3.5 Super VL 利用更高的吞吐量与 token 效率，实现快 4 倍的任务完成速度。*

## 开始使用

- 从 Hugging Face 下载模型权重：[BF16](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-BF16) 与 [NVFP4](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4)
- 使用入门 [cookbook](https://docs.sglang.io/cookbook/autoregressive/NVIDIA/Nemotron3.5-Super) 通过 SGLang 运行 Nemotron 3.5 Super VL。

## 致谢

Nirmal Kumar Juluru、Anusha Pant 与 Faradawn Yang。
