---
title: "SGLang AWS Trainium 插件 Beta 版正式发布"
title_en: "Announcing the SGLang AWS Trainium Plugin Beta"
author: "The SGLang Team"
date: "October 22, 2026"
previewImg: /images/blog/2026-10-22-sglang-trainium-beta/cover.png
source: https://lmsys.org/blog/2026-10-22-sglang-trainium-beta/
translated: 2026-12-05
type: blog
---

# SGLang AWS Trainium 插件 Beta 版正式发布

> 原文：[Announcing the SGLang AWS Trainium Plugin Beta](https://lmsys.org/blog/2026-10-22-sglang-trainium-beta/) · LMSYS Blog · The SGLang Team

SGLang 团队 2026 年 10 月 22 日

本页目录

- [从一开始就基于 TorchNeuron 构建](#built-on-torchneuron-from-the-start)
- [Beta 版包含的内容](#whats-in-the-beta)
- [早期预览：异构 RL](#early-preview-heterogeneous-rl)
- [加入 Beta](#join-the-beta)

过去一年中，我们与 [Miles](https://github.com/radixark/miles) 的 RL rollout 一起，持续扩展 SGLang 支持的硬件，并在新开放模型发布首日即提供支持。现在，我们正在与 AWS 合作，将 SGLang 带到 [AWS Trainium](https://aws.amazon.com/ai/machine-learning/trainium/)。

随着前沿 AI 走向异构硬件，AWS Trainium 代表着一个独特的机会。Trainium 由 AWS 专为 AI 打造，可在云端大规模获取，旨在为高容量工作负载提供出色的性价比。开放模型推理服务与 RL rollout 生成是其中的典型代表：两者都需要持续运行，每 token 成本直接决定了团队能够部署的容量规模。我们的目标是让 SGLang 成为在 Trainium 上运行这些工作负载的一流选择。

我们与 AWS 紧密合作，并伴随 TorchNeuron 的发布，宣布基于全新发布的 TorchNeuron 构建的 **SGLang Trainium 插件**进入 Beta 阶段。该 Beta 版支持在 Trainium 上进行推理服务与 RL rollout。

## 从一开始就基于 TorchNeuron 构建

[TorchNeuron](https://pytorch.org/blog/introducing-torchneuron-native-pytorch-backend-for-aws-trainium/) 是 AWS 为 Trainium 打造的原生 PyTorch 后端。我们在其私有预览阶段就开始基于 TorchNeuron 构建 SGLang 的 Neuron 后端，这一决定塑造了整个工作的走向。

由于 TorchNeuron 是原生 PyTorch，SGLang 的模型组件与核心抽象基本可以原样迁移到 Trainium。Trainium 上的模型通过开发者已经在 GPU 上使用的同一套接口提供服务，使团队能够以极少的改动在 GPU 与 Trainium 之间迁移工作负载。

为了获得额外的性能，[NKI（Neuron 内核接口）](https://awsdocs-neuron.readthedocs-hosted.com/en/latest/nki/library/index.html)使我们能够在 PyTorch 工作流中编写自定义 Trainium 内核。对于一个横跨众多硬件平台的开源项目，这为贡献者提供了一种熟悉的编程模型，并在性能需要时提供对底层硬件的控制能力。

## Beta 版包含的内容

该 Beta 版在 AWS Trainium2 与 Trainium3 上支持两类工作负载：LLM 推理服务与面向后训练的 RL rollout 生成。初始覆盖范围包括：

- **模型：** Qwen3（稠密）、Qwen3-MoE-30B-A3B、DeepSeek-V2-Lite、GLM-4 与 GLM-5.2/5.3，更多大型前沿模型的支持正在进行中。
- **特性：** 数据并行 / 张量并行 / 专家并行、基数树缓存、BF16 / FP8、异步调度器。
- **RL rollout：** 在 Trainium 上运行的 SGLang 作为异构 RL 流水线的 rollout 引擎，详见下文。

在 Beta 期间，我们将持续扩展模型与特性覆盖范围，并计划于年内晚些时候提供更广泛的可用性。

## 早期预览：异构 RL

除推理服务外，Trainium 还为 RL 后训练带来了一种新的配置方式。每个 RL 步骤由两个截然不同的阶段组成：rollout 生成（一种以解码为主的推理工作负载）与策略更新（一种训练工作负载）。大多数团队在相同的 GPU 集群上运行这两个阶段，但它们对硬件的要求并不相同。

SGLang Trainium 插件允许这两个阶段运行在不同的硬件上。在我们的首次端到端运行中，SGLang 在 Trainium3 上为 Qwen3-MoE-30B-A3B 生成 rollout，而 Miles（我们的 RL 后训练框架）在单个 H200 节点上使用 Megatron 训练 GRPO 策略。Miles 将 Trainium 上的 SGLang 连接为外部 rollout 引擎，整个配置完成了一次稳定的训练运行。

这种方式为团队在规划 RL 容量时提供了更大的灵活性。可以为每个阶段根据其性价比选择硬件，而 Trainium 上的 rollout 容量可以独立于 GPU 训练规模进行扩展。

这是一个早期里程碑。Trainium 上的性能工作仍在进行中，我们将在 11 月的 [SGLang Summit](https://www.sglang.io/summit) 上分享更多进展。

## 加入 Beta

初始 Beta 版仅面向一小部分团队开放，以便我们能够与每位参与者紧密合作。它非常适合以下团队：

- 正在或计划在 Trainium2 或 Trainium3 上运行 LLM 推理
- 对异构 RL 感兴趣，即 rollout 在 Trainium 上运行、训练在 GPU 上进行

如需申请访问权限，请[联系我们](https://docs.google.com/forms/d/e/1FAIpQLSf-YWVXi6vA-rLBSqsovDFbn_KJtVi1dUlsRMXkiwvcVFsjWA/viewform)。
