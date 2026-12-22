---
title: "vLLM 对 ERNIE 5.5 Flash Preview 的 Day-0 支持：插件化部署与端到端推理加速"
title_en: "vLLM Day-0 Support for ERNIE 5.5 Flash Preview: Plugin Deployment and E2E Inference Acceleration"
date: 2026-11-24
source: https://vllm.ai/blog/2026-11-24-ernie-5-5-flash-preview
crawled: 2026-12-22
translated: 2026-12-22
---

# vLLM 对 ERNIE 5.5 Flash Preview 的 Day-0 支持：插件化部署与端到端推理加速

> 原文：[vLLM Day-0 Support for ERNIE 5.5 Flash Preview: Plugin Deployment and E2E Inference Acceleration](https://vllm.ai/blog/2026-11-24-ernie-5-5-flash-preview) · vLLM 博客

作者：百度 ERNIE 团队和 vLLM 团队

[#model-support](https://vllm.ai/blog/tags/model-support)[#moe](https://vllm.ai/blog/tags/moe)[#performance](https://vllm.ai/blog/tags/performance)[#quantization](https://vllm.ai/blog/tags/quantization)[#speculative-decoding](https://vllm.ai/blog/tags/speculative-decoding)

![](https://vllm.ai/blog-assets/figures/2026-11-24-ernie-5-5-flash-preview/hero.png)

百度 ERNIE 团队与 vLLM 合作，为 vLLM 带来了 ERNIE 5.5 Flash Preview 的 day-0 支持。ERNIE 5.5 Flash Preview 是一个稀疏混合专家（MoE）模型，总参数 280B、每 token 激活 14B。它支持 1M token 上下文，先思考后作答，并通过工具调用完成长程智能体任务。发布当天，vLLM 即可通过 [vLLM-ERNIE](https://github.com/baidu/vLLM-ERNIE) 插件支持该模型——这是一个独立的包，安装到与官方 `vllm==0.32.0` wheel 相同的环境中即可。

## 亮点

- **模型架构：**43 层，总参数 280B、每 token 激活 14B。37 层使用高度压缩注意力（HCA），6 层使用带 DSA 稀疏注意力的 MLA。模型还引入了低秩注意力门、虚拟头注意力（VHA）、多路由器潜在 MoE（Multi-Router Latent MoE）、mHC 残差流和 MultiMax 输出头。
- **稀疏索引器加速：**FlashIndexer，随权重一同发布的即插即用索引器加速方案，通过动态头路由和阈值预过滤削减索引开销，在 1M 上下文下提速 40%。
- **量化：**默认检查点将路由专家存为 MXFP4（W4A8），其余为 FP8。也提供 FP8 和 BF16 检查点。KV 缓存为 FP8，DSA 索引器缓存可用 MXFP4。
- **投机解码：**随权重附带一个 3 层 MoE 结构的 DSpark 起草模型，每步最多提出 7 个 token，在真实编程与智能体负载上平均接受长度超过 4.0。
- **推理加速：**专家并行下的数据并行注意力、TP2/4/8 的注意力张量并行、基于 Mooncake 的 PD 分离部署，以及 KV 缓存向 CPU 的卸载。
- **vLLM 插件：**从 PyPI 安装 `vllm==0.32.0`，再把 vLLM-ERNIE 插件装进同一环境。无需维护 fork，不用等模型专用 Docker 镜像或 nightly wheel。

## 用法

把已发布的 vLLM wheel 和插件安装到同一环境。vLLM 会通过 `vllm.general_plugins` 入口点自动发现插件，无需导入或配置任何东西。

```
uv venv --python 3.12
source .venv/bin/activate
uv pip install vllm==0.32.0
uv pip install git+https://github.com/baidu/vLLM-ERNIE.git
```

以下命令在单节点 4 GPU 上服务默认 FP4 权重，DSpark 投机解码每步起草 7 个 token：

```
vllm serve baidu/ERNIE-5.5-Flash-Preview \
    --trust-remote-code \
    --data-parallel-size 4 \
    --enable-expert-parallel \
    --kv-cache-dtype fp8 \
    --max-model-len 131072 \
    --reasoning-parser ernie5 \
    --tool-call-parser ernie5 \
    --enable-auto-tool-choice \
    --attention-config '{"indexer_kv_dtype": "mxfp4"}' \
    --speculative-config '{"method": "dspark", "num_speculative_tokens": 7, "draft_sample_method": "probabilistic"}'
```

向 Chat Completions 端点发送请求：

```
curl http://localhost:8000/v1/chat/completions -H 'Content-Type: application/json' -d '{
    "model": "baidu/ERNIE-5.5-Flash-Preview",
    "messages": [{"role": "user", "content": "What is 15% of 240?"}],
    "max_tokens": 4096
}'
```

要为某个请求关闭思考，传入 `"chat_template_kwargs": {"enable_thinking": false}`。1M 上下文、注意力 TP 和 PD 分离部署的启动命令见 [vLLM-ERNIE README](https://github.com/baidu/vLLM-ERNIE) 和 [vLLM 配方](https://docs.vllm.ai/projects/recipes/)。

## 模型架构概览

ERNIE 5.5 Flash 从一开始就把推理成本作为首要设计目标，综合权衡激活计算量、KV 缓存大小和长上下文开销。从注意力结构、残差连接到 MoE 层和输出头，每个组件都围绕这一目标重新设计。设计与训练细节见 [ERNIE 5.5 Flash Preview 博客](https://ernie.baidu.com/release/ernie-5-5-flash-preview/)。

| 项目 | 详情 |
| --- | --- |
| **参数** | 总量 280B，每 token 激活 14B |
| **层数** | 43 层：第 0 层为稠密 FFN，第 1–42 层为 MoE |
| **注意力** | 37 个 HCA 层（head dim 512）+ 6 个 MLA-DSA 层（head dim 256）；64 个 query 头，1 个 KV 头 |
| **隐藏维度** | 4096，由 4 条 mHC 残差流承载 |
| **MoE** | 512 个路由专家（top-10）+ 1 个共享专家；专家在 2048 维潜在空间中计算 |
| **词表** | 201,216 |
| **上下文长度** | 1M（1,048,576）token，由 Base 模型的 128K 在后训练阶段扩展而来 |
| **量化精度** | 路由专家为 MXFP4（W4A8，量化感知训练），其余权重为 FP8；FP8 KV 缓存；FP4 DSA 索引器 |
| **起草模型** | DSpark，3 层，2–7 token 起草块，随权重附带 |

## 面向 ERNIE 5.5 Flash 架构的内核融合

ERNIE 5.5 Flash 在注意力和 MoE 中引入了若干新结构：低秩跨头后混合（VHA post-mix）、多路由器潜在 MoE、MultiMax 输出头和 sigmoid 输出门控。若按数学定义逐算子实现，这些结构会产生大量中间张量，并在内存流量和内核启动上付出代价。我们为每个结构围绕其计算与访存特征设计了专用融合内核，并把所有可预计算的项在加载权重时折叠进去。**这些融合内核比朴素实现快 1.55× 到 6.53×。**

- **VHA 跨头混合：预折叠加融合 FP8 量化。**VHA 沿头维度对注意力输出做低秩混合。直接计算需要两次低秩矩阵乘法和一次残差加法。由于混合参数在推理时固定，我们在加载权重时把它们折叠成单个混合矩阵，推理只需一次小型 matmul。我们还把下游输出投影所需的 FP8 量化移入同一内核：混合结果直接在寄存器中量化，避免了 BF16 中间量在内存中的一趟往返。**每内核提速 1.56× 到 1.73×。**
- **多路由器潜在 MoE：合并路由器 GEMM 与融合路由链。**所有路由器的权重在加载时拼接，因此一次 GEMM 即可产生全部路由器的 logits。得分求和、带偏置的 top-10 选择、权重归一化和逐专家缩放随后在同一个内核中完成，选中的专家与未融合实现完全一致。**每内核提速 3.54× 到 6.10×。**
- **MultiMax 输出头：分段激活的单趟融合。**MultiMax 对约 200K 个 logits 施加 4 段分段变换。逐项实现要反复读写整行 logits，因此受内存带宽限制。我们把所有分段合并为单趟处理，每个元素只读写一次，输出与逐项实现逐位一致。**每内核提速 4.33× 到 6.53×。**
- **门控注意力：合并门投影与融合 sigmoid 门控。**query 上投影与输出门接收同一个低秩潜在向量作为输入，因此我们把它们的权重拼接后用一次 GEMM 同时计算。sigmoid 激活与门控乘法融合为一个内核，结果与逐算子实现逐位一致。**prefill 中每内核提速 1.55× 到 1.75×。**
- **其他融合。**我们还融合了归一化、RoPE 与 KV 缓存写入；稀疏索引器中的 RoPE、Hadamard 变换与低比特量化；mHC 残差连接；MegaMoE 专家计算；以及 DSpark 起草采样。Programmatic Dependent Launch（PDL）缩短了内核启动之间的空隙。

这些融合合起来覆盖了 ERNIE 5.5 Flash 的完整前向过程，从注意力和 MoE 路由到输出头。它们削减了内核启动次数和中间张量经 GPU 内存的往返，同时保持数值对齐，支撑了模型的高推理性能。

## 即插即用的稀疏索引器路由

百度 ERNIE 推理团队开发了 FlashIndexer，一个基于动态头路由的轻量索引器加速方案。FlashIndexer 在索引器中插入一个小的头路由器。对每个 query token，路由器只看该 token 的隐藏状态，选出少数稀疏索引器头执行 token 级稀疏选择，大幅削减稀疏索引所需的计算。由于路由只依赖当前 token，其开销不随上下文长度增长。原有 DSA 接口和下游稀疏注意力计算保持不变。

FlashIndexer 需要在少量数据上做一次短暂微调。训练冻结主干和 DSA 索引器，只更新轻量路由器。原始 DSA 选出的 token 集合作为教师强制（teacher-forced）蒸馏目标，路由式索引器由此学会复现全头选择。路由器很小、训练稳定：约 1B token 即可适配，部署时只需加载路由器权重。

![](https://vllm.ai/blog-assets/figures/2026-11-24-ernie-5-5-flash-preview/flashindexer.png)

FlashIndexer 还加入了阈值预过滤，提前跳过低分候选 token，缩小 top-k 候选集。ERNIE 5.5 Flash 的 DSA 使用高达 2048 的 token 级 top-k，这进一步削减了 top-k 选择的成本。在 1M 上下文下，**我们实测提速 1.4×**，显著缓解了长上下文 prefill 的索引瓶颈。FlashIndexer 无需改动下游稀疏注意力内核，可作为可插拔模块快速集成。

## FP4 量化感知训练

为了让 W4A8 推理在变快的同时无损，ERNIE 5.5 Flash 在后训练阶段加入了 W4A8 量化感知训练（QAT）。训练中使用的伪量化在量化粒度、缩放因子和舍入规则上与推理完全一致，从而消除训练与推理数值不匹配本会造成的精度差距。QAT 对训练吞吐几乎没有影响，得到的模型无需额外转换或校准即可直接部署为 W4A8 推理。此外，KV 缓存以 FP8 存储以缩小体积，DSA 中的索引器计算以 FP4 运行以提速。

## 多阶段 DSpark 投机解码训练

ERNIE 5.5 Flash 在预训练阶段使用单步 ECHO MTP。后训练中，该模块可以进一步训练为带动态采样的多步 MTP，在多步上外推表现良好。自回归与并行投机解码各有优势，取决于任务熵的高低和服务并发的大小，因此我们还在后训练中加入了 DSpark 投机解码训练。

我们构建了一条**横跨 mid-training、后训练和在线策略蒸馏的多阶段 DSpark 训练流水线**。主模型完成 mid-training 后，起草模型在一个高性能起草训练框架上用 DSpark + D-Pace 配方离线训练，比常规联合训练快 3 倍以上。后训练期间，MTP 与 DSpark 兼容地共同训练，DSpark 权重持续更新以跟踪主模型不断变化的策略，从而抑制两个模型之间分布漂移造成的接受率下降。后训练之后，我们以 E2E-TV 目标做在线策略蒸馏（OPD），在真实数据分布上继续优化 DSpark，使其更好地适配真实推理请求。最终在真实编程与复杂智能体负载上平均接受长度超过 4.0，让在线推理更高效。

## 用 vLLM 插件高效支持新模型

ERNIE 5.5 Flash Preview 通过一个独立的 Python 插件包运行在 vLLM 中，vLLM 经其 `vllm.general_plugins` 入口点加载它。插件主要包含 ERNIE 模型代码和一组内核优化。注意力内核、KV 缓存管理器、投机解码、并行和服务器基本都来自 vLLM 本身。

![](https://vllm.ai/blog-assets/figures/2026-11-24-ernie-5-5-flash-preview/vllm-ernie-plugin.png)

### 如何集成插件

vLLM-ERNIE 只声明一个入口点：

```
[project.entry-points."vllm.general_plugins"]
ernie = "vllm_ernie:register"
```

启动时，vLLM 会在每个进程（包括 API 服务器、引擎核心和每个 worker）中调用 `register()`。该函数把 ERNIE 架构以模块路径而非导入类的形式注册进 `ModelRegistry`：

```
ARCHITECTURES = {
    "Ernie5_5_MoeForCausalLM": "Ernie5_5ForCausalLM",
    "Ernie5_5MoeMTPModel": "Ernie5_5MTP",
    "Ernie5_5_MoeDSparkDraftModel": "Ernie5_5DSparkForCausalLM",
    # ...
}

def register() -> None:
    from vllm import ModelRegistry

    for arch, cls_name in ARCHITECTURES.items():
        if arch not in ModelRegistry.get_supported_archs():
            ModelRegistry.register_model(arch, f"{_MODEL_MODULE}:{cls_name}")
    apply_patches()
```

只有当模型的 `config.json` 指明这些架构之一时，插件才导入模型代码，因此同一环境服务其他模型时，安装它不会带来开销。`register()` 还注册 `ernie5_5_moe` 配置类、tokenizer 模式、chat 渲染器以及推理和工具调用解析器。要禁用插件，设置 `VLLM_PLUGINS=""`。

### 插件给用户带来什么

- **官方 wheel 直接可用。**ERNIE 5.5 Flash Preview 直接运行在 PyPI 的 `vllm==0.32.0` 上。无需拉取模型专用镜像，也不用等代码合并和 nightly 构建落地。
- **修复与功能按模型节奏发布。**自 Base 版发布以来，插件已加入 128 × 128 分块 FP8 权重、注意力张量并行、MXFP4 路由专家、内置 DSpark 起草模型和 Python chat 渲染器，这些都无需等待 vLLM 发版。
- **既有 vLLM 功能开箱即用。**前缀缓存、chunked prefill、完整与分段 CUDA graph、投机解码、PD 连接器、KV 卸载和 OpenAI 兼容服务器都无需任何 ERNIE 专用代码即可工作。
- **上游改进随版本升级到来。**只要插件跟进下一个 vLLM 版本，vLLM 核心中的新内核、调度器和连接器即可为 ERNIE 5.5 所用。
- **其他模型不受影响。**插件只对共享的 vLLM 代码挂了少量钩子，且这些钩子只对 ERNIE 架构生效。

## 致谢

感谢百度 ERNIE 团队提供模型，也感谢 vLLM 社区：本文使用的压缩注意力、稀疏注意力、融合 MoE 和 DSpark 投机解码组件中，有许多复用了社区已有的实现。
