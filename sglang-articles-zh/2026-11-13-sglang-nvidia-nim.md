---
title: "SGLang 与 NVIDIA NIM：共同推进企业级推理"
title_en: "SGLang and NVIDIA NIM: Advancing Enterprise Inference Together"
author: "NVIDIA NIM Team and SGLang Team"
date: "November 13, 2026"
previewImg: /images/blog/sglang-nvidia-nim/nim-on-sglang.png
source: https://lmsys.org/blog/2026-11-13-sglang-nvidia-nim/
translated: 2026-12-05
type: blog
---

# SGLang 与 NVIDIA NIM：共同推进企业级推理

> 原文：[SGLang and NVIDIA NIM: Advancing Enterprise Inference Together](https://lmsys.org/blog/2026-11-13-sglang-nvidia-nim/) · LMSYS Blog · NVIDIA NIM Team and SGLang Team

NVIDIA NIM Team and SGLang Team 2026 年 11 月 13 日

SGLang 现已为 [NVIDIA NIM 认证（NIM Certified）](https://docs.nvidia.com/nim/large-language-models/latest/about-nim-llm/nim-offerings.html#nim-certified)微服务提供支持。这款开源推理引擎集高性能、广泛的模型支持以及持续推动推理发展的开发者社区于一身，并已在大规模生产部署中得到验证。

随着 [NVIDIA NIM 认证](https://docs.nvidia.com/nim/large-language-models/latest/about-nim-llm/nim-offerings.html#nim-certified)微服务现在基于 SGLang 构建，NVIDIA 让企业更容易采用 SGLang 的服务创新——包括经过验证的容器、针对受支持模型与 GPU 的优化配置，以及通过 NVIDIA AI Enterprise 提供的企业级支持。 *参考：[SGLang 文档](https://docs.sglang.io/)、[认证 NIM 目录](https://catalog.ngc.nvidia.com/orgs/nim/nvidia/collections/certified-nim/-)*

![基于 SGLang 的 NVIDIA NIM：NIM 在 SGLang 推理引擎之上提供经过验证的容器、精选部署配置、安全维护与企业级支持](/images/blog/sglang-nvidia-nim/nim-on-sglang.png)

这一合作将互补的工程实力汇聚到一个共同目标上：帮助开发者从他们的 AI 基础设施中获得更多价值。SGLang 不断推进推理引擎，并让开发者对模型运行方式拥有广泛的控制权。NVIDIA NIM 团队在此基础上进行构建，将这些能力转化为企业团队可以自信地配置、运维和维护的部署方案。

SGLang 的广泛性是一个重要的起点。它对多种模型与硬件平台的支持，为开发者在其应用演进过程中提供了灵活性。NIM 在此基础上围绕一组精选的热门模型以及客户部署所用的 NVIDIA 硬件开展了聚焦的验证工作。在整个 NIM 计划中，验证覆盖超过 30 种 NVIDIA 硬件 SKU 与超过 37 个热门模型，帮助用户找到可靠的部署路径。

这种验证将兼容性与实际部署决策联系起来。开发者需要知道哪些配置已针对其模型完成测试、需要哪些硬件，以及可以预期怎样的性能。NIM 记录了经过验证的配置与优化后的 profile，为团队提供了具体的部署起点。 *参考：[NIM 支持矩阵](https://docs.nvidia.com/nim/large-language-models/latest/reference/support-matrix.html)*

性能是合作的另一个核心部分。SGLang 通过 Unified Radix Cache 与 Breakable CUDA Graph 等能力提供了高性能基础。NIM 在此基础上针对用户工作负载对选定的模型与配置进行调优。其目标是提升用户实际部署配置的吞吐量，以每 GPU 每秒 token 数（tokens per second per GPU）衡量。 *参考：[SGLang 文档](https://docs.sglang.io/)、[NIM 性能验证](https://docs.nvidia.com/nim/large-language-models/latest/about-nim-llm/enterprise-grade.html)*

要实现这一目标，需要对工作负载给予充分关注。交互式助手与批量生成服务对延迟的要求不同，处理长文档的应用与生成较长回复的应用对系统的需求也不同。NIM 面向特定工作负载的调优与打包好的 profile，有助于将引擎能力转化为实用的部署选择。对于受支持的特定模型产品，用户可以从精选设置与硬件感知的 profile 选择开始。 *参考：[NIM 模型 profile](https://docs.nvidia.com/nim/large-language-models/latest/deployment/model-profiles-and-selection.html)*

![SGLang Cookbook 配方如何变成经过验证的 NIM profile：引擎默认值、现有 NIM profile 与 SGLang Cookbook 输入到一个优化搜索流程，产出经过验证的 NIM profile 与容器，并将发现回馈上游](/images/blog/sglang-nvidia-nim/cookbook-to-nim-profiles.png)

同样的方法也适用于开发者体验。SGLang 的灵活性让工程师有空间去探索模型行为、服务特性与运行时配置。NIM 开发者利用这种灵活性，打造出在受支持配置上以随附设置即可运行的体验。具有特殊需求的团队仍可访问引擎设置。用户获得了一个更简单的起点，并可以随着需求变得更加复杂而进行定制。 *参考：[NIM 配置文档](https://docs.nvidia.com/nim/large-language-models/latest/reference/advanced-configuration.html)*

SGLang 还为生产级推理服务带来了成熟的基础。NIM 在此基础上增加了企业级安全维护，包括漏洞扫描与修复，以及经过验证的发布版本和通过 NVIDIA AI Enterprise 提供的支持。这种持续的维护有助于企业团队在整个部署生命周期内管理软件。企业级支持为可选项，需有效的 [NVIDIA AI Enterprise 订阅](https://docs.nvidia.com/ai-enterprise/planning-resource/licensing-guide/latest/licensing.html)。 *参考：[NIM 企业级能力](https://docs.nvidia.com/nim/large-language-models/latest/about-nim-llm/enterprise-grade.html)、[NIM 支持产品](https://docs.nvidia.com/nim/large-language-models/latest/about-nim-llm/nim-offerings.html)*

展望未来，更紧密的合作可以强化两个项目。企业级验证可以发现在更广泛的硬件与工作负载上的问题。性能调查可以识别共同优化的机会。用户体验可以指导配置、可观测性与部署工作流的改进。将这些发现与改进回馈上游，将使其价值惠及更广泛的 SGLang 社区。

认证 NIM 为这种持续合作奠定了基础：扩展经过验证的模型覆盖范围，让新的 SGLang 能力更容易被采用，并将企业部署中的经验带回开源开发。
