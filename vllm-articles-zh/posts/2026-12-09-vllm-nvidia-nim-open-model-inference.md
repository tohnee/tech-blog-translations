---
title: "vLLM 与 NVIDIA NIM 如何加速开放模型推理"
title_en: "How vLLM and NVIDIA NIM Accelerate Open Model Inference"
date: 2026-12-09
source: https://vllm.ai/blog/2026-12-09-vllm-nvidia-nim-open-model-inference
crawled: 2026-12-10
translated: 2026-12-10
---

# vLLM 与 NVIDIA NIM 如何加速开放模型推理

> 原文：[How vLLM and NVIDIA NIM Accelerate Open Model Inference](https://vllm.ai/blog/2026-12-09-vllm-nvidia-nim-open-model-inference) · vLLM 博客

作者：NVIDIA NIM 团队和 vLLM 团队

众多开放语言模型和视觉语言模型都可通过 NVIDIA NIM 部署，其推理由 vLLM 提供支持。其中包括 NVIDIA Nemotron 3.5 Super VL、MiniMax-M3、Qwen3.8-Flash-Next 和 Kimi K3。NVIDIA NIM 将 vLLM 和针对特定模型及 GPU 验证过的配置方案打包。当存在兼容的优化方案时，开发者可以直接从调优后的服务配置开始部署。

![vLLM 与 NVIDIA NIM 加速开放模型推理，涵盖从 vLLM Recipes 到经过验证的 NIM 配置方案，再到企业部署的流程](https://vllm.ai/blog-assets/figures/2026-12-09-vllm-nim/hero_vllm_nim.png)

## 社区配置指南与联合工程工作

每当开放模型权重发布，各团队接下来都需要解决一个难题：如何用自己的硬件高效地运行这个模型，并针对自己的工作负载提供服务？过去，通常得先阅读模型卡，试着选一组引擎参数，跑基准测试，再反复调整，直到指标可以接受。

社区通过 [vLLM Recipes](https://recipes.vllm.ai/) 按模型维护结构化的服务指南，为指定模型和目标硬件提供确切配置，覆盖 NVIDIA H100、H200、B200、B300 及 Grace Blackwell 系统。每份指南都记录了实际影响部署的配置，包括量化格式、并行策略、上下文长度、是否适用投机解码，以及是否需要分离预填充和解码。开发者选好模型和目标硬件，就能复制可运行的 `vllm serve` 命令。指南也以机器可读的 JSON 发布，工具和智能体可以直接使用。[serve_with_recipe.sh](https://github.com/vllm-project/vllm/blob/main/tools/recipes/README.md) 会在运行时获取当前指南，并一步启动引擎。

这些配置带来的性能提升，很大一部分源于 vLLM 和 NVIDIA 工程团队的联合工作。为使 vLLM 支持 NVIDIA Blackwell，双方工程师共同完成了[一百多个拉取请求](https://vllm.ai/blog/2025-10-09-blackwell-inferencemax)，涵盖用于 FP8 注意力和 NVFP4 GEMM 的 FlashInfer 内核、MoE 后端、FP8 KV 缓存、异步调度以及分离式服务。因此，在 B200 上采用 NVFP4 的配置已由两支团队联合开发的内核支撑，并经过测试。

## 将 vLLM 配置指南打包为 NVIDIA NIM 配置方案

性能优化版 NVIDIA NIM 微服务以 vLLM 和社区配置指南为基础，把验证过的服务配置设为默认值。自动化优化流程从 vLLM 引擎默认配置、现有 NIM 配置方案以及已发布的指南出发，逐一调优模型与 GPU 的组合。结果被打包为经过验证的 NIM 配置方案，开发者开箱即可使用。

![流程图展示引擎默认配置、现有 NIM 配置方案和 vLLM 配置指南如何作为优化搜索的输入，产出经过验证的 NIM 配置方案与调优后的部署配置。所得发现会贡献回上游。](https://vllm.ai/blog-assets/figures/2026-12-09-vllm-nim/vllm_nim_recipe_pipeline_nvidia.png)

启动时，基于 vLLM 的 NIM 采用[硬件感知的配置方案选择机制](https://docs.nvidia.com/nim/large-language-models/latest/deployment/model-profiles-and-selection.html)，按检测到的硬件选择方案，并以相应设置启动 vLLM。有兼容的优化方案时，NIM 可以自动选用。NVIDIA 按模型、GPU、精度和张量并行方式发布[经过验证的配置](https://docs.nvidia.com/nim/large-language-models/latest/reference/support-matrix.html)。

## 扩展与企业部署选项

交互助手和批量生成服务使用同一模型时，可能需要不同的 vLLM 设置。分离式部署还需分别放置和扩展预填充与解码工作节点。NVIDIA Dynamo 将这一方法扩展到 Kubernetes，团队可以根据自己的模型、引擎和硬件，使用[经过调优的部署清单](https://docs.nvidia.com/dynamo/kubernetes-deployment/deploy-models/model-deployment-guide)作为起点。Dynamo 可以跨节点编排 vLLM 工作进程。如果现有配置指南都不适用，它还可以在可用的集群硬件上对模型做性能分析，帮助生成部署配置。

需要为自有模型权重提供服务的团队可以使用[不绑定模型的 vLLM NIM 容器](https://catalog.ngc.nvidia.com/orgs/nim/nvidia/collections/certified-nim-model-free/-)，部署容器内 vLLM 版本支持的模型架构。容器提供兼容 OpenAI 的 API 和 vLLM 原生指标，开发者还可根据工作负载调整 [vLLM 设置](https://docs.nvidia.com/nim/large-language-models/latest/reference/advanced-configuration.html)。

在生产环境中，NVIDIA 将 vLLM 打包进经过验证的 NIM 版本，并提供[漏洞扫描与修复](https://docs.nvidia.com/nim/large-language-models/latest/about-nim-llm/enterprise-grade.html)。[生产分支镜像](https://docs.nvidia.com/nim/large-language-models/latest/about-nim-llm/nim-offerings.html)为受监管环境提供固定的软件基线，并且每月发布安全修复。使用经过认证的 NIM 生产分支需要有效的 [NVIDIA AI Enterprise 订阅](https://docs.nvidia.com/ai-enterprise/planning-resource/licensing-guide/latest/licensing.html)，其中包含企业支持。

## 回馈 vLLM 上游

这项工作也会反馈到上游。跨不同受支持 NVIDIA GPU 验证 NIM 配置方案，有助于团队发现 vLLM 的问题，并确定哪些服务设置在实践中效果良好。将引擎修复贡献给 vLLM，并通过 vLLM Recipes 分享验证过的配置，可以让社区在下一个开放模型发布时拥有更好的起点。

## 开始使用

- **直接用 vLLM 提供服务。** 浏览 [vLLM Recipes](https://recipes.vllm.ai/)，查找针对模型和硬件调优的服务命令，也可以用[配置启动脚本](https://github.com/vllm-project/vllm/blob/main/tools/recipes/README.md)获取配置并运行。
- **用 NVIDIA NIM 部署。** 查看 [NIM 支持矩阵](https://docs.nvidia.com/nim/large-language-models/latest/reference/support-matrix.html)中的已验证配置，或用[不绑定模型的 vLLM NIM 容器](https://catalog.ngc.nvidia.com/orgs/nim/nvidia/collections/certified-nim-model-free/-)部署自有权重。
