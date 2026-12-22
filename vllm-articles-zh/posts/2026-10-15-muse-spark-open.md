---
title: "Muse Spark Open 在 vLLM 上的 Day 0 支持"
title_en: "Day 0 support for Muse Spark Open on vLLM"
date: 2026-10-15
source: https://vllm.ai/blog/2026-10-15-muse-spark-open
crawled: 2026-12-22
translated: 2026-12-22
---

# Muse Spark Open 在 vLLM 上的 Day 0 支持

> 原文：[Day 0 support for Muse Spark Open on vLLM](https://vllm.ai/blog/2026-10-15-muse-spark-open) · vLLM 博客

作者：vLLM 团队

[#model-support](https://vllm.ai/blog/tags/model-support)[#speculative-decoding](https://vllm.ai/blog/tags/speculative-decoding)[#reinforcement-learning](https://vllm.ai/blog/tags/reinforcement-learning)

![Muse Spark Open 在 vLLM 上的 Day 0 支持](https://vllm.ai/blog-assets/figures/2026-10-15-muse-spark-open/hero-vllm-muse-spark-open.png)

Muse Spark Open 在 vLLM 上的 Day 0 支持

我们很高兴与 Meta Superintelligence Labs 合作，在发布当日（Day 0）把 Muse Spark Open 带到 vLLM。Muse Spark Open 是一个开放权重的稀疏混合专家（MoE）模型，为长程智能体编码工作流而打造。它是迄今能力最强的美国开源权重模型，也是 Muse Glimmer 30B 蒸馏所用的教师模型。

## 亮点

- 架构：总参数量 816B，每 token 激活 42B，上下文窗口 1M。
- 量化：Meta 同时发布了 BF16 与 NVFP4 两个版本。AMD 发布了 MXFP4 权重。
- 多模态：通过与 Muse Glimmer 相同的 Perception Encoder 实现原生图像与视频感知，并额外支持音频。
- 并行：在 Nvidia 和 AMD 上均支持张量并行与流水线并行；在 Nvidia 上支持 EP、TEP、DEP 与 PD 分离部署。TPU 上也有初步支持。
- 投机解码：我们训练了一个 DSpark 草稿模型（draft model），在 CUDA 和 ROCm 上均受支持，可加速模型性能，并已在 SPEED 基准上测试。

## 使用方法

两家厂商都有预构建镜像：

- Nvidia：vllm/vllm-openai:muse-spark-open
- AMD：vllm/vllm-openai-rocm:muse-spark-open

注意：在代码（[PR #61879](https://github.com/vllm-project/vllm/pull/61879)）评审合并之后（通常需要约一周），该模型才会进入 PyPI nightly wheel。

```
# Rust frontend is recommended
export VLLM_USE_RUST_FRONTEND=1

vllm serve meta-models/Muse-Spark-Open-816B-A42B-NVFP4 \
    --tensor-parallel-size 8 \
    --enable-expert-parallel \
    --max-model-len 1048576 \
    --reasoning-parser muse \
    --tool-call-parser muse \
    --enable-auto-tool-choice \
    --speculative-config '{"method":"dspark","model": "Inferact/Muse-Spark-Open-DSpark","num_speculative_tokens":7,"draft_sample_method":"probabilistic","rejection_sample_method":"block","enable_adaptive_verification":true}'
```

以纯文本方式使用该模型：

```
  curl http://localhost:8000/v1/chat/completions \
    -H 'Content-Type: application/json' \
    -d '{
      "model": "meta-models/Muse-Spark-Open-816B-A42B-NVFP4",
      "messages": [{"role": "user", "content": "Refactor this module."}],
      "reasoning_effort": "xhigh"
    }'
```

多模态感知：

```
 curl http://localhost:8000/v1/chat/completions \
   -H 'Content-Type: application/json' \
   -d '{
     "model": "meta-models/Muse-Spark-Open-816B-A42B",
     "messages": [{"role": "user", "content": [
       {"type": "image_url", "image_url": {"url": "https://example.com/screenshot.png"}},
       {"type": "video_url", "video_url": {"url": "https://example.com/demo.mp4"}},
       {"type": "audio_url", "audio_url": {"url": "https://example.com/clip.wav"}},
       {"type": "text",      "text": "What is happening here, and when?"}
     ]}]
   }'

```

## 实现细节

### 模型架构

[交互式图解](https://vllm.ai/blog-assets/interactive\_pages/muse-spark-open-decoder-layer.html)

*图 1：62 个相同解码层之一。每个 block 前后都做归一化，`x + post_norm(F(norm(x)))`。[全屏打开](https://vllm.ai/blog-assets/interactive_pages/muse-spark-open-decoder-layer.html)。*

Muse Spark Open 是一个总参数量 816B 的混合专家模型（含文本解码器），旁边还有一个 2B 视觉编码器和一个小型音频编码器。解码器有 62 层，每一层都是混合专家层。权重分布如下：

| 部分 | 大小 |
| --- | --- |
| 每层 256 个专家 | 799 B |
| 注意力 | 13.5 B |
| MoE latent 投影 | 4.2 B |
| embedding 与输出层 | 3.3 B |
| 视觉塔（独立） | 1.9 B |

模型架构与 Muse Glimmer 相似。给没用过 Muse Glimmer 的读者介绍一下：这个架构里有几处值得细看。

[交互式图解](https://vllm.ai/blog-assets/interactive\_pages/muse-spark-open-attention.html)

*图 2：注意力 block 内部。Query 和 Key 在相遇前各自归一化，每个头的输出先归一化，再由一个可学习的门控缩放。[全屏打开](https://vllm.ai/blog-assets/interactive_pages/muse-spark-open-attention.html)。*

**三明治归一化。** 多数解码器在每个 block 前只放一层归一化，得到 x + F(norm(x))；Muse Spark Open 与 Muse Glimmer 类似，在前后各放一层，像三明治的两片面包夹住中间的 block，得到 x + post\_norm(F(norm(x)))

[交互式图解](https://vllm.ai/blog-assets/interactive\_pages/muse-spark-open-moe.html)

*图 3：混合专家 block。一个共享 squeeze 把每个 token 从 8192 压到 4096 再进专家，之后一个 expand 恢复到 8192。[全屏打开](https://vllm.ai/blog-assets/interactive_pages/muse-spark-open-moe.html)。*

**Latent MoE。** 每个混合专家（MoE）层携带两个额外矩阵，被该层全部 256 个专家共享。代码称之为 pooler 和 unpooler，虽然两者都不是通常意义上的池化，而是学到的一对投影，分别用于压缩与扩张维度。pooler 是一个 8192 × 4096 的矩阵，在 token 到达专家之前把宽度减半；unpooler 随后恢复完整宽度。因此专家完全在 4096 而非 8192 上工作，这实际上把两个专家投影层所需的参数量减了一半。

[交互式图解](https://vllm.ai/blog-assets/interactive\_pages/muse-spark-open-attention-pattern.html)

*图 4：哪些层注意什么。62 层中的 46 层保留 2048-token 窗口的 KV，16 层保留全部 token，因此 1M token 时 KV 缓存约为全注意力下的四分之一。[全屏打开](https://vllm.ai/blog-assets/interactive_pages/muse-spark-open-attention-pattern.html)。*

**混合注意力。** 各层以 4 层为一个循环周期，在满注意力与滑动窗口注意力（SWA）之间交替：三层注意一个 2048-token 窗口，第四层看整个上下文。周期锚定在堆栈末尾，所以最后一层总是满注意力层。62 层合计得到 46 个窄层和 16 个宽层，窄层只保留近期的 KV。在 1M token 下，这使缓存只需略高于全注意力的 ¼。这正是 1M 上下文长度变得可负担的原因。

**视觉编码器。** Muse Spark Open 使用与 Muse Glimmer 相同的 Perception Encoder，一个 2B 参数的塔，以原生分辨率读取图像，而不是把它们缩放成正方形。视频也走同一个编码器：帧在加载时被采样为一系列视频帧，时间戳在 prompt 中被 token 化。

**音频编码器。** 音频以 24 kHz 原始波形读入，每 1920 个采样（即 80ms）经一系列变换变成一个 token。整个音频编码器只有 118M 参数。注意，视频自带的音轨不会被处理。要让模型同时拿到一个片段的画面和声音，请在同一请求中把视频和提取出的音频作为两个独立的内容部分发送。

### DSpark

为了在 vLLM 上加速 Muse Spark Open 推理，我们用 DSpark 训练了一个投机器（speculator）。DSpark 是一种投机解码算法，用块扩散（block diffusion）在单次前向中提议最多七个草稿 token。基于置信度的调度帮助在大 batch 下仍维持可观的加速——传统上投机解码在大 batch 下收益递减，结果如下所示。

[交互式图解](https://vllm.ai/blog-assets/interactive\_pages/muse-spark-open-dspark-throughput.html)

*图 5：4 × NVIDIA GB300（TP4）上总输出吞吐量对比每用户解码速度，从 c1 到 c256 每个并发级一个点。悬停一个点可查看每条曲线的数值，或[全屏打开](https://vllm.ai/blog-assets/interactive_pages/muse-spark-open-dspark-throughput.html)。*

我们的投机器还使用 Muse Spark Open 的滑动窗口注意力来保持草稿过程轻量，即便在 1M-token 上下文下也是如此。这些选择合在一起，使它非常适合覆盖宽范围 batch 与上下文长度的生产负载。

要启用它，在服务器启动时加上：

```
--speculative-config '{"method":"dspark","model": "Inferact/Muse-Spark-Open-DSpark","num_speculative_tokens":7,"draft_sample_method":"probabilistic","rejection_sample_method":"block","enable_adaptive_verification":true}'
```

### Nvidia

Nvidia 团队通过以下工作改进了 Muse Spark Open 在 FlashInfer 与 vLLM 上的推理：融合的归一化、门控与残差内核；把 MoE finalization 与张量并行通信及 RMSNorm 融合；新的低延迟 BF16 GEMM 实现与更低的编译开销；TEP pooler/unpooler 切分与融合 MNNVL 集合通信；由归一化的 FP32 输出馈送的 TF32 router GEMM；以及数据搬运、硬件支持与运行时可靠性方面的改进。

### AMD

感谢 AMD 团队，我们也在 AMD Instinct™ MI355X GPU 上支持了该模型，提供 FP8 与 MXFP4 两种量化格式，带来更好的推理性能与部署效率。注意，ROCm 目前同时支持张量并行与流水线并行。

### TPU

我们在 TorchTPU 之上为 Muse Spark Open 添加了 TPU 支持。请联系我们或 Google 获取代码访问权限。我们还为 Muse Spark Open 构建了 [megakernel](https://github.com/Inferact/tpu-megakernels)。配合 DSpark 投机解码（接受长度 = 6），它们在 4 颗 TPU v7 芯片上达到超过 650 tokens/sec，在 8 颗芯片上超过 960 tokens/sec。不使用投机解码时，仍分别能提供超过 270 和 350 tokens/sec。

## vLLM 中的强化学习

vLLM 还从 Day 0 起支持 Muse Spark Open 上的 LoRA RL，作为 rollout 引擎，配合 Verl FSDP2 训练器。vLLM 服务原始的 NVFP4 checkpoint，并在其上应用 LoRA 适配器。训练器运行在同一组权重的 BF16 反量化版本上，只更新适配器（rank 32，alpha 64），覆盖注意力、MoE latent 投影和全部路由专家。它还重放 rollout 的 MoE 路由（R3），每步之后只有适配器被同步回 vLLM。

我们在 16 块 GB300 GPU 上用 GRPO 在 DAPO-Math-17K 上训练了 150 步，每步为 32 个 prompt 各采样 8 条响应，每条响应最多 4K token。AIME-2024（mean@8）准确率从训练前的 0.56 升至运行结束时的 0.85。整个运行期间，训练器与 vLLM 的对数概率之间的 k3 KL 保持在 2×10⁻⁴ 附近。更多细节见 <https://github.com/verl-project/verl/pull/8257>。在 vLLM 生态中，Titan RL 也使用 vLLM 作为 rollout 引擎来提供 Day 0 RL 支持。

![Muse Spark Open LoRA RL 结果](https://vllm.ai/blog-assets/figures/2026-10-15-muse-spark-open/lora-rl-results.png)

Muse Spark Open LoRA RL 结果

## 致谢

我们衷心感谢 Meta Superintelligence Labs 的团队与 vLLM 社区在交付 Muse Spark Open 于 vLLM 上的 Day 0 支持过程中的紧密合作。我们也感谢 Inferact 训练 DSpark 投机器并完成 TPU 集成，同时感谢 NVIDIA 与 AMD 的关键硬件优化。

贡献者：

- Inferact: Jie Li, Zifeng Mo, Zixi Qi, Jeff Ma, Ziqi Zhao, Dakai An, Ao Shen
- Meta: Beto de Paola, Sidhartha Reddy Potu
- Nvidia: Cyrus Chang, Duncan Moss, Marek Pikulski, Seong Hee Lee
- AMD: Andy Luo, Hongxia Yang, Haichen Zhang
