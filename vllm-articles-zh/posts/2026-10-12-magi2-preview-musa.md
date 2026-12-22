---
title: "vLLM-Omni 上的 MAGI-2 Preview：用 torchada 把 114B 音视频 MoE DiT 带到摩尔线程 MUSA"
title_en: "MAGI-2 Preview on vLLM-Omni: Bringing a 114B Audio-Video MoE DiT to Moore Threads MUSA with torchada"
date: 2026-10-12
source: https://vllm.ai/blog/2026-10-12-magi2-preview-musa
crawled: 2026-12-22
translated: 2026-12-22
---

# vLLM-Omni 上的 MAGI-2 Preview：用 torchada 把 114B 音视频 MoE DiT 带到摩尔线程 MUSA

> 原文：[MAGI-2 Preview on vLLM-Omni: Bringing a 114B Audio-Video MoE DiT to Moore Threads MUSA with torchada](https://vllm.ai/blog/2026-10-12-magi2-preview-musa) · vLLM 博客

作者：摩尔线程（Moore Threads）团队与 vLLM-Omni 团队

[#performance](https://vllm.ai/blog/tags/performance)[#hardware](https://vllm.ai/blog/tags/hardware)[#multimodal](https://vllm.ai/blog/tags/multimodal)[#vllm-omni](https://vllm.ai/blog/tags/vllm-omni)[#moe](https://vllm.ai/blog/tags/moe)

> torchada 先让 MAGI-2 Preview 在摩尔线程 MUSA 上跑起来；随后沿执行路径逐项优化。第一个可
> 运行的版本每个去噪步需要 15.6 s；应用下文全部 PR 后，最新测量为 565 ms，而单是 #8855
> 在其配对 A/B 中就贡献 14.5%。

[MAGI-2 Preview](https://sand.ai/blog/magi-2-preview) 是 Sand AI 的音视频生成模型：总参数量约 114B，每 token 激活约 6B，一次生成从文本（T2VA）或图像（I2VA）产出一个 10 秒、带同步立体声音频的视频。它的骨干是一个把文本、视频和音频 token 打包进同一序列的单流 DiT；它的 MoE 按“头”（head）路由，残差使用 mHC 超连接（hyper-connection）。这一组合使它的推理开销画像不同于常见的视频 DiT。

[vLLM-Omni](https://github.com/vllm-project/vllm-omni) 已原生支持 MAGI-2 Preview。在摩尔线程 MTT S5000 上，这一实现只需少量按平台调整即可运行：[torchada](https://github.com/MooreThreads/torchada) 把 CUDA 风格的 PyTorch 调用映射到 MUSA，模型中用 CUDA 编写的 Triton kernel 也原样运行。随后我们沿执行路径优化，并把每一项改动作为独立 PR 提交。

在 8× MTT S5000 上，应用静态编译和本文全部 PR 后，272p、100 步的 MAGI-2 Preview 每步运行时间为 **565 ms**（5.3 节）。单一数字说明不了什么，所以这些结果是成对给出的：同会话 A/B 测得对照组 **691 ms**、最后一项改动后 **590–591 ms**，相差 14.5% 且逐位一致（5.2 节）；5.1 节报告该 PR 轮次代码树上静态 665–670 ms、动态 678–684 ms。这些小节使用不同的代码树和会话，彼此不做比较。除 #8510 的 mHC 收缩改变了求和顺序外，静态编译的输出逐位一致。2.1 节定义“每步”。

## 1. 为什么 MAGI-2 Preview 是一个不同的推理问题

MAGI-2 Preview 只有一个 DiT 骨干，文本、视频和音频共享同一个自注意力序列。图 1 展示了该阶段，以及其下方 Sand AI 为 1080p 输出添加的 refiner：

```
text prompt (+ first-frame image) -> Qwen3.5-27B text encoder / Wan2.2 VAE encoder
                                  -> single-stream DiT × 100 steps (two CFG branches)
                                  -> TurboVAE (video) + Stable Audio Open (audio) -> 540p output

1080p tier (in review as #8915, not measured here):
  Preview video latent -> upsample + renoise -> 6.7B dense refiner × 5 steps -> TurboVAE -> 1920×1088
  audio: decoded once in the Preview stage, reused unchanged
```

![](https://vllm.ai/blog-assets/figures/2026-10-12-magi2-preview-musa/magi2-pipeline-en.svg)

*图 1：MAGI-2 推理管线。Preview 阶段（上带）是本文测量的唯一阶段：在其 40 层中，两端的 4 层是带每模态权重的稠密层，中间 36 层是多头 MoE，由 mHC 混合残差流。Sand AI 的 1080p 档（下带）在解码前取 Preview latent，对其上采样并重新加噪，以块窗口注意力运行单独 checkpoint 的 6.7B 稠密 refiner 共 5 个引导步，然后解码；音频只解码一次并复用。refiner 在 vLLM-Omni 中为 [#8915](https://github.com/vllm-project/vllm-omni/pull/8915)。来源：[Sand AI 博客](https://sand.ai/blog/magi-2-preview)、[模型卡](https://huggingface.co/sand-ai/MAGI-2-preview)以及 `vllm_omni/diffusion/models/magi2/`。*

- **一个序列，三种模态**：视频 latent、音频 latent 和文本特征按“视频 → 音频 → 文本”的顺序打包进一个变长序列，没有交叉注意力。两端的 4 层（第 0、1、38、39 层）对每种模态各有一套独立权重。
- **没有 adaLN**：时间步以 64 维正弦编码直接写入每个 token 的前 64 个通道，因此视频和音频可以各有自己的时间步。
- **多头 MoE**（第 2–37 层）：每个 3072 维 token 被拆成十二个 256 维的“头”，每个头在自己的 256 个专家中选 top-6。每个专家是一个 256→1280→256 的 SwiGLU7，另有 1 个共享专家和 3 个按模态的共享专家。路由专家占全部参数的 95%。
- **mHC 超连接**：残差有 4 条流，总宽 12288。每个分支先用一个 FP32 [12288×24] 投影计算混合系数。其中的 4×4 残差混合矩阵经 20 次 Sinkhorn 迭代归一化为双随机矩阵（[mHC 论文](https://arxiv.org/html/2512.24880)）。
- **注意力**：24 头全多头注意力，head\_dim 128，双向；每个头有一个可学习的 FP32 attention sink，输出乘以一个 sigmoid 门。
- **采样**：100 步，DiT 未做蒸馏。每步跑两个 CFG 分支，完整 10 秒一次性去噪，而不是 MAGI-1 那种自回归分块。

| 项目 | 取值 |
| --- | --- |
| 参数量 | 总计 114B，每 token 激活约 6B |
| 骨干 | 40 层，hidden 3072，24 头 × 128 |
| MoE | 第 2–37 层；12 头 × 256 专家，每头 top-6 |
| 残差 | mHC，4 条流，20 次 Sinkhorn 迭代 |
| 输出 | 10 s，125 帧，12.5 fps，44.1 kHz 立体声；vLLM-Omni 支持 272p（448×256）和 540p（896×512） |
| 采样 | 100 步，CFG 视频 5.0 / 音频 7.0 |
| 272p 序列长度 | 每个 CFG 分支约 14,600–15,000 token，两者合计 29,616 |

在下表的开源视频模型中，只有 MAGI-2 Preview 同时结合了按 token 的 MoE 路由、mHC 超连接，以及同一自注意力序列中的音频和文本：

| 模型 | 参数量（总 / 激活） | 骨干 | 文本编码器 | MoE | 音频 | 自回归 |
| --- | --- | --- | --- | --- | --- | --- |
| [MAGI-2 Preview](https://sand.ai/blog/magi-2-preview) | 114B / 约 6B | 单流自注意力 DiT；文本、视频、音频在同一序列 | Qwen3.5-27B | 有，按 token 按头路由 | 联合生成 | 否 |
| [MAGI-1](https://arxiv.org/html/2505.13211) | 24B / 24B | 块因果自注意力 + 交叉注意力 | T5 | 无 | 无 | 有，按 1 秒分块 |
| [Wan 2.1](https://github.com/Wan-Video/Wan2.1) | 14B / 14B | 交叉注意力 DiT | umT5 | 无 | 无 | 否 |
| [Wan 2.2 A14B](https://github.com/Wan-Video/Wan2.2) | 27B / 14B | 两个完整 DiT，按噪声阶段切换 | umT5-xxl | 按时间步切换整个模型；无路由 | 无 | 否 |
| [HunyuanVideo 1.5](https://github.com/Tencent-Hunyuan/HunyuanVideo-1.5) | 8.3B / 8.3B | 双流 DiT，稀疏注意力 | Qwen2.5-VL + Glyph-ByT5 | 无 | 无 | 否 |
| [CogVideoX](https://arxiv.org/html/2408.06072v3) | 2B 或 5B，稠密 | 文本和视频拼接为一个序列，按模态 adaLN | T5 | 无 | 无 | 否 |
| [LTX-2](https://arxiv.org/html/2601.03233v1) | 19B / 19B | 双流音视频，每个块内双向交叉注意力 | Gemma 3 12B | 无 | 联合生成 | 否 |
| [Ovi](https://arxiv.org/html/2510.01284v1) | 11B / 11B | 孪生视频与音频 DiT，彼此交叉注意力 | T5 | 无 | 联合生成 | 否 |
| [Open-Sora 2.0](https://arxiv.org/html/2503.09642) | 11B / 11B | MMDiT（双流 + 单流块） | T5-XXL + CLIP-L | 无 | 无 | 否 |

对推理来说，这些差异归结为四个具体问题：

1. **按头分片的 MoE**：路由发生在 256 维子向量上，所以专家 GEMM 小而多（K=256、N=2560 与 K=1280、N=256），专家并行只能沿“头”维度分片。
2. **mHC 是大量小型 FP32 运算**：残差流承载的字节数是普通残差的 4 倍，每个分支还要跑 20 次 Sinkhorn 迭代，所以 mHC 受内存流量和 kernel 启动次数限制。
3. **文本也走完整模型**：文本 token 每一步都经过注意力和 MoE。两个 CFG 分支打包在一起，所以注意力必须支持 sink 和变长切分。
4. **100 个未蒸馏步**：几乎全部端到端时间都花在 DiT 上，所以每步时间是主要杠杆。

## 2. 测量约定与证据边界

本文分开报告三类证据：

| 证据轨道 | 用途 |
| --- | --- |
| 第一轮（9 月，bring-up） | 从首次运行到首个可用版本的优化轨迹 |
| 第二轮（10 月，上游 PR） | 正式结果：第 5 节的结果和 7.1 节表格中的单项收益用同一方法测量并逐位核对；各小节只与自身内部比较 |
| 生成样本 | 展示画面与声音；不用于计时 |

两轮使用不同的代码树，所以本文没有任何单项改动的收益跨过这条边界。唯一横跨两者的数字是第 4 节的标题数字 15.6 s 到 566 ms：它衡量的是整体工作，而不是两个代码状态的对比，图中标出了基线重置的位置。

### 2.1 冻结的对照条件

| 对照项 | 设置 |
| --- | --- |
| 硬件 | 本文所有数字均来自 8× MTT S5000。各小节的代码树和会话不同，因此绝对数字只在一节内部比较；9 月的轨迹、10 月上旬的单项改动消融和 profile 用于展示趋势、定位瓶颈 |
| 软件栈 | vLLM 0.28 + vllm-musa；torch / torch\_musa 2.11.0.post2（MUSA SDK 5.2.0）；MATE / flash\_attn\_3 0.2.7；Triton 3.2.0；torchada（含 [#120](https://github.com/MooreThreads/torchada/pull/120)） |
| vLLM-Omni | 10 月 4 日的上游 `main`（`c1e84ce94`）加 #8496–#8498、#8506、#8510、#8511 和 #8593–#8595，取 10 月 7–8 日的 PR 内容；5.3 节使用 10 月 19 日内容并加 #8592、#8855 和 #8915 refiner 分支。不含 #8627。这些树跑在 vLLM 0.28 基础上并带一层仅供测试的兼容层；附录 A.2 的镜像是更晚的树，不需要该层 |
| 负载 | T2VA，272p（448×256），125 帧，10 秒，100 步，seed 42，固定提示词 “A golden retriever running through a sunlit meadow, cinematic camera movement” |
| 并行 | 以 SP8×CFG1+EP4 为主配置；SP4×CFG2 与 SP4×CFG2+EP4 作为对照 |
| 复现 | 附录 A.2 以容器镜像（含 digest）钉住软件栈；它是比这些表格更晚的树 |
| 编译 | 区域性 `torch.compile`；静态编译与动态编译分开测量。在 MUSA 上，动态编译只有在带 #8594 的树上才是正确的（4.6 节） |
| 计时 | 每个去噪步（`sampler.diffuse`）：8 个 rank 的最大值，丢弃第 0、1 步，其余 98 步取均值。边界为已关闭的 [#7274](https://github.com/vllm-project/vllm-omni/pull/7274)；这里使用的插桩是附录 A.3 的仅测量补丁 |
| 正确性 | 比较解码后视频帧数组和音频数组的 sha256；每次运行使用全新的 Inductor 缓存（见附录 A.5） |

本文的并行配置记法：SP 是 Ulysses 序列并行；CFG 是 CFG 并行，把两个 CFG 分支放到不同 GPU 上（配置名中的 CFG1 与 CFG2 表示两个分支如何摆放，而不是 5.0 和 7.0 的引导尺度）；EP 是 MAGI-2 的按头分片专家并行（见 4.5 节）。

比较只在同一行内进行：同一棵树、同一并行配置、同一编译模式，每项优化前后的版本交替运行。每个性能数字都配有正确性检查——静态编译下前后输出哈希一致。例外是 #8510 的第一个 commit，它改变了求和顺序，改用 FP64 CPU 参考实现来检查（4.3 节）。

## 3. 用 torchada 在 MUSA 上运行以 CUDA 为先的模型

MUSA 是摩尔线程的 GPU 编程环境，接口设计与 CUDA 对齐。PyTorch 侧，torch\_musa 提供 `musa` 设备。在其上，torchada 把 CUDA 风格调用映射到 MUSA，使为 CUDA 写的代码照常运行。图 2 展示 MUSA 上的 MAGI-2 软件栈。

![](https://vllm.ai/blog-assets/figures/2026-10-12-magi2-preview-musa/musa-software-stack-en.svg)

*图 2：MUSA 上的 MAGI-2 软件栈。torchada 在导入时生效，把 CUDA 风格调用（`torch.cuda`、`"cuda"` 设备、NCCL/MCCL、CUDA Graph/MUSAGraph、Triton 扩展）映射到 torch\_musa 及其下方的库。来源：[torchada](https://github.com/MooreThreads/torchada)、[torch\_musa](https://github.com/MooreThreads/torch_musa)、[MATE](https://github.com/MooreThreads/mate)、[vllm-musa](https://github.com/MooreThreads/vllm-musa)、[#8498](https://github.com/vllm-project/vllm-omni/pull/8498)。*

### 3.1 直接复用的部分

导入 torchada 后，vLLM-Omni 中 MAGI-2 的大部分代码在 MUSA 上原样运行：

- **Eager PyTorch 代码**：CUDA 风格的张量、设备和流操作直接可用。
- **`torch.compile` / Inductor**：MUSA 平台支持 Inductor，区域性 `torch.compile` 相比 eager 把每步时间削减约 16%。
- **以 CUDA 编写的 Triton kernel**：上游融合 BF16 MoE（#7206）、SwiGLU7（#7252）和 mHC（#7261）kernel 在 MUSA Triton 3.2 上原样运行。按平台选择的有两处：启动配置（MUSA 上 `BLOCK_SIZE_K=64`、`num_warps=16`、`num_stages=1`；CUDA 上 32 / 4 / 3），以及 MoE 路径，因为 MUSA 始终走不需要原子操作的融合 BF16 路径（3.3 节）。
- **分布式**：Ulysses all-to-all 和按头分片的专家并行都通过 ProcessGroupMCCL 运行，它比直接加载 `libmccl` 的 PyNccl 路径更快（780.7 对 823.7 ms/步）。

### 3.2 torchada 如何映射 CUDA 风格 API

```
import torchada  # import before other torch-ecosystem imports
import torch

torch.cuda.is_available()          # False: left unpatched so platform detection stays truthful
torch.version.musa                 # 50200; platform checks use this
x = torch.randn(4, device="cuda")  # the tensor lands on musa:0
x.is_cuda                          # True: intentional, so CUDA-style code paths run as usual
```

- `torch.cuda` 指向 `torch.musa`，amp、stream、graph、memory、profiler 等子模块随之映射。
- `"cuda"` / `"cuda:N"` 设备字符串、`torch.device("cuda")`、`.cuda()` 和 `.to("cuda")` 都落到 MUSA。
- NCCL 进程组映射到 MCCL，CUDA Graph 映射到 MUSAGraph，profiler 的 CUDA activity 映射到 MUSA。
- Triton 的 `tl.extra.cuda` 映射到 `tl.extra.musa`；`CUDAExtension` 源码在构建时自动移植到 MUSA。
- `torch.cuda.is_available()` 和 `torch.version.cuda` 有意保持不变；平台检查使用 `torch.version.musa` 或框架的平台接口。

### 3.3 适配说明

在兼容层之上仍有少数事项需要处理。MUSA 特有的选择要么在 torchada 中一次性解决，要么放在平台检查后面；CUDA 路径不变。路由计数（#8496）和动态形状钉扎（#8627）是面向所有平台的通用代码；它们不改变输出，其 CUDA 开销未测量：

| 领域 | MAGI-2 在 MUSA 上的处理方式 | 实现位置 | PR |
| --- | --- | --- | --- |
| 仅 CUDA 的 kernel | torchada 让 MUSA 张量的 `is_cuda` 为 True，因此 CUDA 风格代码照常运行。只存在于 CUDA 构建中的 kernel（如 vLLM 自带的 FlashAttention）由平台检查门控，`q.is_cuda and current_omni_platform.is_cuda()`；[#7175](https://github.com/vllm-project/vllm-omni/pull/7175) 使用同一检查 | 平台检查 | [#8498](https://github.com/vllm-project/vllm-omni/pull/8498) |
| 加速器检查 | 管线入口接受类 CUDA 平台：`is_cuda() or is_musa()` | 平台检查 | [#8498](https://github.com/vllm-project/vllm-omni/pull/8498) |
| 注意力 | 使用 MATE 提供的 FlashAttention-3 接口（`flash_attn_3` varlen），并以 FP32 LSE 修正的方式加入可学习的 attention sink。少于 32 个 token 的打包 batch 使用 Torch 参考实现。BF16 正确性测试使用 MATE FMHA 自身的容差（rtol 0.01，atol 0.015） | 模型代码 | [#8498](https://github.com/vllm-project/vllm-omni/pull/8498) |
| `torch.isfinite` | ATen 用布尔 `mul` 构造 `isfinite`，这在 torch\_musa 2.11 上会排空设备队列。torchada 对 MUSA 浮点张量改算等价的 `abs() < inf`，结果完全相同，SGLang 等其他基于 torchada 的框架也因此受益 | torchada | [torchada #120](https://github.com/MooreThreads/torchada/pull/120) |
| 路由计数 | 使用 int32：计数不会超过路由数，因此结果逐位一致；int32 在 MUSA 上是更快的路径 | 通用代码 | [#8496](https://github.com/vllm-project/vllm-omni/pull/8496) |
| GEMM 操作数布局 | torch\_musa 的 `bmm` 直接读取 batch 连续的操作数，而会先重排 batch 交错的操作数。因此前面的 mHC norm 直接按“流优先”布局写出，每步省下 80 次拷贝 | 模型代码（MUSA 分支） | [#8510](https://github.com/vllm-project/vllm-omni/pull/8510) |
| 动态形状 | 在 Inductor 动态形状下，尺寸以 int64 传给 Triton；用 `torch._check` 钉住非 token 维度可恢复 32 位索引运算。我们没有测量其在 CUDA 上的效果 | 通用代码 | [#8627](https://github.com/vllm-project/vllm-omni/pull/8627)、[#8595](https://github.com/vllm-project/vllm-omni/pull/8595) |
| MUSA Triton 3.2 | Triton-MUSA 3.2 尚未提供 BF16 `tl.atomic_add`，因此 MUSA 始终选择不需要原子操作的融合 BF16 MoE 路径。Inductor 把运行时浮点参数以 FP64 传给用户 kernel，因此 Sinkhorn kernel 的 epsilon 改为 `tl.constexpr` 并以 FP32 计算 | kernel 配置 | [#7206](https://github.com/vllm-project/vllm-omni/pull/7206)、[#8594](https://github.com/vllm-project/vllm-omni/pull/8594) |
| 浮点精度 | 设备代码保持在 FP32/BF16；FP64 只出现在 CPU 测试参考中。受测 MUSA 平台报告无设备 FP64——`MusaPlatform.supports_float64()` 返回 `False`（[platform.py#L126-L128](https://github.com/vllm-project/vllm-omni/blob/main/vllm_omni/platforms/musa/platform.py#L126-L128)）——这限制的是受测的 PyTorch 路径，而非硬件 | 模型代码 | — |
| 图捕获 | MUSAGraph 能正确捕获 MAGI-2 的区域图，输出一致；对这个模型，不做 graph 回放的区域编译目前更快 | 运行时配置 | — |

另外，在审阅第三方 PR [#7545](https://github.com/vllm-project/vllm-omni/pull/7545)（融合 mHC post\_residual，仍在审阅中）时，我们建议在 MUSA 上把 PTX 内联汇编 `add.rn.f32` 替换为 `tldevice.fma_rn(a, 1.0, b)`。两者结果完全相同，CUDA 上生成的 PTX 不变。

torchada 途中也有改进：FX `eager` / `aot_eager` 后端的设备构造（[#124](https://github.com/MooreThreads/torchada/pull/124)）和 torch 2.6 及以上的 `cpp_extension` 路径接口（[#121](https://github.com/MooreThreads/torchada/pull/121)）均已合并。

这符合 vLLM 的平台设计：仅 CUDA 的 kernel 以平台对象门控，而不是以张量的设备类型门控。

### 3.4 首次运行

vLLM-Omni 于 9 月上旬合并了原生 MAGI-2 支持（[#5918](https://github.com/vllm-project/vllm-omni/pull/5918)）。导入 torchada 后，上游代码在 vLLM 0.28 + vllm-musa 上只需少量按平台调整即可运行：设备字符串和加速器检查改为平台检查，两条仅 CUDA 的快速路径（vLLM 自带的 FlashAttention 扩展和需要 BF16 原子操作的 Triton MoE）在 MATE 和 MUSA Triton 接入之前先用 PyTorch 参考实现。最初的数据来自 4 步诊断运行：

| 并行配置 | 注意力 | 每步（4 步稳态） |
| --- | --- | --- |
| SP4×CFG2 | MATE FA3 | 15.6 s |
| SP8×CFG1 | Torch | 17.9 s |
| TP4×SP2 | Torch | 23.5 s |
| TP4×SP2 | MATE FA3 | 17.7 s |

SP8 的 profile 显示大部分时间不是计算。设备 kernel 合计 27.7 s，其中一个 MCCL 广播 kernel 占 16.3 s，大部分是在等其他 rank。BF16 张量核 GEMM 约 1.0 s；路由排序、`bincount` 和标量同步合计约 6.8 s。每专家的 Python 循环对每个专家做一次主机同步。于是顺序是：先移除主机同步，再用真正的 GPU kernel 替换 MoE 和注意力。

最初几次运行产出的几乎全是黑帧。这不是 kernel bug：在只有 1 或 4 个去噪步时，VAE 输出的均值约为 −1.1，落在被裁剪的区间内。检查视觉语义需要跑完全部 100 步。

## 4. 沿执行路径的优化

![](https://vllm.ai/blog-assets/figures/2026-10-12-magi2-preview-musa/step-time-journey-en.svg)

*图 3：从首个可运行版本到本文所测软件栈的每步时间（对数刻度）：15.6 s 到 565 ms，共 27.6 倍。第一个点是 4 步诊断运行的稳态，其余是 100 步运行；除最后一个点是完整软件栈外，每个点只应用一项改动。序列在改动被重新应用到干净树上的位置重置过一次基线，所以只有最后的点描述所测软件栈。所有点：8× MTT S5000；最后一点是 10 月 19 日的完整 PR 栈（5.3 节）。5.2 节的 591 ms 来自另一个会话，未画入图中。*

每步时间从首个可运行版本的 15.6 s 降到本文所测软件栈的 565 ms，整体 27.6 倍。这条路径分两轮走：第一轮在 SP4×CFG2 下达到 770 ms，随后以上游 PR 的形式重新实现，其在干净树上的基线是 4.0 s。图中标出了这次基线重置，只有它最后的点描述第 5 节测量的软件栈。下面每个条目都相对各自的基线测量，因此时间并不是从一个条目递降到下一个条目。

### 4.1 移除主机同步

- **每专家 `.item()`**：用一次 `.tolist()` 取代，SP8 下每步时间从 12.2 s 降到 8.8 s。路由对齐后来完全搬到设备上，采用固定容量分配、不回读主机，在 SP8×CFG1+EP4 下又省约 99 ms。
- **序列切分元数据**：每层原本用 `all_gather` 交换各 rank 的 token 计数再读回。改由调用方向下传递后，每步 `all_gather` 调用从 39 次减到 3 次，省约 61 ms。
- **`torch.isfinite`**：在 torch\_musa 2.11 上，注意力中的有限性检查要等设备队列排空，每次约 38.6 ms，每步 41 次。torchada 改为对 MUSA 浮点张量计算等价的 `abs() < inf`（[#120](https://github.com/MooreThreads/torchada/pull/120)），结果完全相同。该轮每步时间从 2,894 ms 降到 1,137 ms。

### 4.2 MoE：从 Python 循环到一个融合 kernel

1. **MATE grouped GEMM**：用 MATE 的 ragged grouped BF16 GEMM 取代每专家循环，单次投影从 21.9 ms 降到 0.69 ms，每步时间从 14.4 s 降到 2.39 s。
2. **融合 W13 + SwiGLU7 Triton kernel**：一个 kernel 同时完成路由 gate/up GEMM 和 SwiGLU7 激活，分块参数针对 MUSA 调优，每步时间首次降到 1 s 以下（1,464 → 954 ms，基线来自一次 20 步运行）。这个 kernel 后来成为 #7206 和 #7252。
3. **预排布权重**：加载时就把 W13 存成 kernel 需要的交错布局，免去每次调用的转置拷贝。每步时间从 841 ms 降到 778 ms（−7.5%），输出不变。在 main 上对应 [#8497](https://github.com/vllm-project/vllm-omni/pull/8497)：它只保留一份 W13，也避免了加载时额外存一份权重。
4. **int32 计数**（[#8496](https://github.com/vllm-project/vllm-omni/pull/8496)）：路由直方图的 `scatter_add_` 从 int64 改为 int32。在 MUSA 上 int32 是更快的路径（隔离测试 0.071 ms 对 0.883 ms；int64 在模型中每次约 39 ms）。其余不变时，每步时间从 1,952 ms 降到 756 ms，输出逐位一致。该改动适用于所有平台；其在 CUDA 上的效果未测量。
5. **K 维分块**（[#8506](https://github.com/vllm-project/vllm-omni/pull/8506)）：MUSA 上两个 MoE GEMM 的 `BLOCK_SIZE_K` 从 32 改为 64，CUDA 不变。每步时间从 754.5 ms 降到 733.9 ms，输出逐位一致。
6. **路由构造**（[#8592](https://github.com/vllm-project/vllm-omni/pull/8592)）：用排序加 `searchsorted` 确定性地构建路由，共享专家的 SwiGLU7 按投影分开计算，合计约 −12 ms。

### 4.3 mHC：把小型 GEMM 改写为逐元素收缩

每条 mHC 分支都有一组小型 FP32 运算：[12288×24] 投影、4×4 流混合和 20 次 Sinkhorn 迭代。在 MUSA 上，逐元素收缩比小 K 的 `bmm` 更适合它们，流优先布局还省去一次操作数拷贝。

- 9 月我们先集成了融合 mHC 混合与 Sinkhorn kernel。每步时间从 2,040 ms 降到 1,795 ms（−12%）。
- [#8510](https://github.com/vllm-project/vllm-omni/pull/8510) 的第一个 commit 在 MUSA 上把小 K `bmm` 替换为 FP32 逐元素或按流收缩，用于流混合和投影。每步时间从 984.7 ms 降到 733.6 ms（−25.5%）。求和顺序改变，输出不再逐位一致；正确性由针对 FP64 CPU 参考的数值测试覆盖。
- #8510 的第二个 commit 让 mHC norm 直接按“流优先”布局写出。每步省 80 次拷贝，约 −24 ms，输出逐位一致。
- [#8594](https://github.com/vllm-project/vllm-omni/pull/8594) 把 20 次 Sinkhorn 迭代写成一个 Triton kernel，并通过 `triton_op` + `wrap_triton` 接入编译路径：−6.6 ms。

### 4.4 注意力

- 9 月，注意力从分块的 Torch 实现迁到 MATE FA3。同一代码树上，SP4×CFG2 下 100 步端到端时间从 2,271 s 降到 1,889 s（−16.8%）。
- [#8498](https://github.com/vllm-project/vllm-omni/pull/8498) 调用 FA3 varlen 获取 LSE，再以 FP32 的 LSE 修正加入可学习的 attention sink。
- [#8593](https://github.com/vllm-project/vllm-omni/pull/8593) 缓存每请求的 RoPE、模态分组和 sink-LSE 元数据，合计约 −6 ms。
- 注意力 kernel 本身已接近峰值：profile 中 FA3 达到该 8-GPU 配置 500 TF/s BF16 峰值的 82–87%。

### 4.5 按头分片的专家并行

MAGI-2 的 MoE 按头路由，因此专家并行也按头分片：EP4 下每块 GPU 拥有 3 个头的全部专家。Sand AI 的博客写道：“跨设备通信不随每个头的 Top-k 增长。”EP8 需要把 12 个头填充到 16 个，这会让 2 块 GPU 没有真正的头。

- [#8511](https://github.com/vllm-project/vllm-omni/pull/8511) 让 EP 度与 SP 度解耦。SP8×CFG1 下，EP=SP=8 每步 864.6 ms，EP4 为 717.5 ms，在整 SP 组内交换头 EP token 又省 12.9 ms。最新树上对度数做了实测而非假设：显式开关关闭时 697.8 ms（头分片仍跟随 SP 组），EP4 时 565.0 ms，EP8 时 633.4 ms，输出全部逐字节一致（5.3 节）。
- [#8595](https://github.com/vllm-project/vllm-omni/pull/8595) 去掉 Ulysses 收发前后的缓冲区拷贝：−10.6 ms。
- 同样 8 块 GPU 上，SP8×CFG1+EP4 快于 SP4×CFG2。四路 Ulysses 只用 GPU 间 7 条链路中的 3 条（约 15 ms）。两个 CFG 分支 token 数不同（15,015 与 14,601），放在不同 GPU 上会让彼此互相等待（约 10 ms）。

### 4.6 编译

- 上游的区域编译（[#7174](https://github.com/vllm-project/vllm-omni/pull/7174)）编译重复的 Transformer 块；在 MUSA 上启用它需要少量适配。10 月上旬的代码树上，区域编译相比 eager 把每步时间削减约 16%。
- vLLM-Omni 默认 `dynamic=True`，所有维度都是符号化的，注意力输出门 kernel 对每个元素做 64 位索引运算。用 `torch._check` 钉住非 token 维度（[#8627](https://github.com/vllm-project/vllm-omni/pull/8627)）后，该 kernel 从 1,429 µs（外加一次 212 µs 拷贝）降到 55 µs 并消除拷贝。#8595 改变了这一布局，因此带它的树使用该 PR 自己的修复（2,628 → 39 µs）。端到端动态编译的差值未报告：基线早于 #8594，其动态输出无效。
- **MUSA 上的动态编译需要 [#8594](https://github.com/vllm-project/vllm-omni/pull/8594) 才正确。**MUSA Triton 工具链（Triton 3.2.0，mcc 5.2.0）会错误编译动态形状 `_moe_output` 区域的一个融合逐点 kernel：第一个 token 之后每个 token 都是错的，视频解码成噪声。静态形状区域编译正确，而 #8594 把最后一次 Sinkhorn 除法移出该 kernel，使动态输出与静态逐位一致。本文的静态结果不依赖它；[#8915](https://github.com/vllm-project/vllm-omni/pull/8915) 让 MUSA transformer 区域默认以静态形状编译。

## 5. 实测结果

### 5.1 PR 树，端到端

这些结果在 2.1 节条件下测量（ms/步；多次运行分别列出）：

| 并行配置 | 最后一轮优化前（静态） | 静态编译 | 动态编译（默认） |
| --- | --- | --- | --- |
| SP8×CFG1+EP4 | 714.1 / 714.9 | 665.7 / 669.9 | 678.3 / 678.9 / 683.7 |
| SP4×CFG2+EP4 | 732.6 | 690.8 | 未测量 |
| SP4×CFG2 | 783.1 | 729.9 | 未测量 |

“最后一轮优化前”指不含 #8592–#8595、不含 #8510 第二个 commit 和 #8511 第四个 commit 的树。其动态编译列使用 #8595 的等价修复并适配该布局（4.6 节）。这棵树上最快的配置是 SP8×CFG1+EP4，静态约 668 ms、动态约 680 ms。这一列有意义仅因为该树带 #8594；更早的树没有动态数字，因为其动态输出无效（4.6 节）。

- 这些数字需要四个尚未合并的 PR（#8511、#8593–#8595）。只含已合并 PR 的 main 尚未在 MUSA 上完整测量。
- 对读者今天会运行的树（main 加 [#8595](https://github.com/vllm-project/vllm-omni/pull/8595)），静态编译测得每步 **670.2 ms**，输出一致。上面的 665.7 / 669.9 运行早于该修复，保留供比较。
- 10 月 19 日，应用本文全部 PR 后，同一负载测得每步 565 ms（5.3 节）。那是不同会话中测量的不同树，因此不声称相对上面各行有任何差值。
- 只在同一行、同一编译模式内比较。不同并行配置的通信量和负载均衡不同。

### 5.2 拆分 W13 累加器（#8855）

![](https://vllm.ai/blog-assets/figures/2026-10-12-magi2-preview-musa/step-profile-en.svg)

*图 4：SP8×CFG1+EP4 的每步时间分解，来自稍早的代码树（总计约 778 ms/步）。#8510（已合并）移除 bmm 输入拷贝，#8594（审阅中）把每次调用启动的 42 个 Sinkhorn kernel 融合为一个。#8855（5.2 节）拆分 W13 累加器，使该 kernel 减少约 40%。来源：作者的 torch profiler 测量。*

W13 这个融合 gate/up GEMM 是一步中最大的 MoE GEMM——在图 4 中约占三分之一。在 MUSA 启动配置（BM 128、BN 128、BK 64、16 warps、1 stage）下，原 kernel 把交错的 gate 行和 up 行累加进一个 FP32 共享内存 tile，SwiGLU7 尾部从该 tile 读取，这限制了能同时驻留在一个 MP 上的程序数量。[#8855](https://github.com/vllm-project/vllm-omni/pull/8855) 改为把 gate 和 up 保存在两个半宽的累加 tile 中，尾部在寄存器上运行且无溢出；路由、掩码和填充块处理不变。仅该 kernel 在全部 13 次捕获调用中快 38.8–40.3%，从 50.2 提到 82.9 TF/s；对每步约 260 ms 的 kernel 砍 40% 约合 100 ms——与端到端实测的 99.5 ms 同一量级。

在 8× MTT S5000、SP8×CFG1+EP4、272p、100 步、静态编译、同会话内对照与候选交替运行的端到端结果：

| 树 | 静态编译（ms/步） | 输出哈希（音频 / 视频，sha256，前 10 个十六进制字符） |
| --- | --- | --- |
| main + #8511 + 插桩（对照） | 690.8 / 691.1 | `32f1b4fca4` / `44b9747e9e` |
| 对照 + #8855 | **591.3 / 590.4** | 一致 |

双方各运行两次，四次运行共享同一输出哈希，因此 14.5% 的降幅是逐位一致的。这个 A/B 是单会话，其绝对数字只在这些行内比较：这里的对照是 690.8 ms，而 5.1 节在不同树上测得 665.7 ms，两者不能互相换算。该树早于 #8592–#8595，后者的收益是在更早树上增量测量的；它们是否在此叠加没有重新成对测量，不过 5.3 节测量了包含全部这些改动的树。

[Video]()

**基准提示词** · T2VA · 272p · SP8×CFG1+EP4 · [打开 MP4](https://vllm.ai/blog-assets/figures/2026-10-12-magi2-preview-musa/t2va-retriever.mp4)

该片段以基准提示词和种子在 6 节描述的样本设置下生成，用于展示画面与声音。它不是计时运行的输出。

### 5.3 最新树：EP 度值多少

10 月 19 日，整套 PR——#8511、#8592–#8595、#8855、[#8915](https://github.com/vllm-project/vllm-omni/pull/8915) 的 refiner 分支以及每步插桩——在 2.1 节条件下、一棵从未执行过的树上测量。refiner 分支在树中，但 272p 不执行它。按 2.1 节的定义，272p、100 步、静态编译的每步时间为：

| 并行配置 | 每步时间均值（ms） | 相对 EP4 | 输出 |
| --- | --- | --- | --- |
| SP8×CFG1，专家并行开关关闭 | 697.8 | +23.5% | 参考 |
| **SP8×CFG1+EP4** | **565.0** | — | 一致 |
| SP8×CFG1+EP8 | 633.4 | +12.1% | 一致 |

`--enable-expert-parallel` 关闭时，MoE 头分片并不关闭：`get_magi2_ep_group()` 在 TP 大于 1 时回退到 TP 组、等于 1 时回退到 Ulysses 组，因此在 SP8 下这一臂仍把头库分成八份。它是头并行与 Ulysses 重叠的旧布局，不是不分片的对照。三臂只在 `--enable-expert-parallel` 和 `--expert-parallel-size` 上不同；运行横幅记录解析后的配置（`ulysses_degree`、`cfg_parallel_size`、`enable_expert_parallel`、`expert_parallel_size`）。

EP4 配置的三次运行——第一次在从未运行过的树上、紧接其后的重复、以及本对比中的一次——分别给出 565.0、566.3 和 565.0 ms，运行间波动 1.3 ms（0.2%）。三种并行配置产生相同的音频（`3188e16c3487fc50…`，sha256）和相同的图像（`61e6da48517e0d0f…`），因此它们之间的差异不是数值上的取舍。

这轮扫描在最新树上为 4.5 节的 EP4 对 EP8 比较补上了开关关闭的对照，并把两个效应分开。在同样的八分片下，显式头 EP 路径快于旧的 SP 耦合布局：633.4 对 697.8 ms。而同在这条路径上，分片更少更好：EP4 比 EP8 快 68.4 ms。在这轮扫描之前，EP4 只是所有最好数字碰巧使用的配置——864.6 对 717.5 ms 那一对是八分片对四分片，所以两种分片数都是已知的，而开关关闭臂和固定 SP 度下的 EP8 都没测过。EP8 在这个规模上不是更快的配置；#8915 采用它是为了内存，不是为了速度。

两点提醒。无 EP 和 EP8 配置各测了一次，EP4 测了三次，所以只有 EP4 有运行间波动证据。而且这不是与 5.1 节的配对 A/B：它是更晚会话中测量的更晚的树，不声称 565 ms 与 670 ms 之间有任何差值。期间的改动就是第 4 节的各 PR，每一项都带有自己的配对测量。

## 6. 生成样本与质量边界

下方所有视频均以基准设置在 8× MTT S5000 上生成：10 秒、125 帧、12.5 fps、100 步、seed 42、默认 CFG（视频 5.0 / 音频 7.0）和默认负向提示词。模型把音频与画面一起生成，没有后期配音。每个提示词只生成一次，不做挑选。有一个设置与第 5 节的计时树不同：样本使用带 #8594 的树上的动态编译，因此输出有效（4.6 节），且在单独会话中生成。它们仅作为视觉和音频样本。

vLLM-Omni 实现的是 MAGI-2 的 Preview 阶段；Sand AI 用于 1080p 输出的 refiner 正以 [#8915](https://github.com/vllm-project/vllm-omni/pull/8915) 审阅中，因此这些帧不能与 Sand AI 网站上的 1080p 样本直接比较。

### 6.1 Sand AI 官方提示词

提示词来自 Sand AI 仓库中的 [`assets/demo_samples.json`](https://github.com/SandAI-org/MAGI-2-preview/blob/f68a0f9bbccbea56e0177a9bd912abc3b18ffe61/assets/demo_samples.json)：两个长提示词各以 T2VA 和 I2VA 运行一次，外加一个带对话的 T2VA 提示词。与 Sand AI 的入口脚本一致，每个提示词文件在去除首尾空白后原样传给模型。每个提示词约 9,000–11,000 字符，分节描述画面、镜头和声音设计。

| 样本 | 提示词文件 | 内容 | 声音设计 |
| --- | --- | --- | --- |
| 咖啡店 | [sample\_enhanced\_t2v.json](https://github.com/SandAI-org/MAGI-2-preview/blob/f68a0f9bbccbea56e0177a9bd912abc3b18ffe61/assets/sample_enhanced_t2v.json) | 雨天街角的咖啡店；咖啡师把杯子放上托盘，在镜头推近时对顾客说了一句话 | 一句英文台词 “Careful, it's still very hot.”，加环境声 |
| 动画 | [sample\_000.txt](https://github.com/SandAI-org/MAGI-2-preview/blob/f68a0f9bbccbea56e0177a9bd912abc3b18ffe61/assets/sample_000.txt) | 日式动画风格；女孩从雾气弥漫的森林跑向俯瞰大海的空地 | 仅环境声，无对话无音乐 |
| 泥塑动画 | [sample\_001.txt](https://github.com/SandAI-org/MAGI-2-preview/blob/f68a0f9bbccbea56e0177a9bd912abc3b18ffe61/assets/sample_001.txt) | 小泥人在房间里寻找丢失的红球，最后在脚边找到 | 尤克里里和木琴配乐加拟音，无对话 |

T2VA 使用 SP8×CFG1+EP4。I2VA 使用 SP4×CFG2：这些样本使用的离线图生视频脚本在那棵树上无法单独设置 EP 度，因此 MoE 头以 EP=SP=4 分片，每块 GPU 同样拥有 3 个头。

| 样本 | T2VA · 272p · SP8×CFG1+EP4 | I2VA · 272p · SP4×CFG2 |
| --- | --- | --- |
| 咖啡店 | [Video]() | *该提示词不带静帧* |
| 动画 | [Video]() | [Video]() |
| 泥塑动画 | [Video]() | [Video]() |

*每个片段 10 秒。I2VA 运行以同一提示词附带的静帧为条件（动画用 `sample_000.jpeg`，泥塑动画用 `sample_001.jpeg`）；咖啡店提示词不带静帧，因此没有 I2VA 运行。T2VA 运行只用提示词。*

### 6.2 540p

[Video]()

**动画 · 540p（896×512）** · T2VA · SP8×CFG1+EP4 · [打开 MP4](https://vllm.ai/blog-assets/figures/2026-10-12-magi2-preview-musa/t2va-sample000-540p.mp4)

SP8×CFG1+EP4 的内存足以运行 540p。在生成这些样本的会话中，动态编译下每步约 3.9 s（同一提示词在 272p 约 0.9 s）。540p 未在第 5 节的计时树上做基准；此后一次 100 步静态运行测得每步约 3.6 s，因此两个数字仅供参考：它们在代码树和编译模式上都不同，彼此不可比较。

### 6.3 质量检查

| 样本 | 帧数 | 时长 | 分辨率 / fps | 音频 |
| --- | --- | --- | --- | --- |
| 272p 样本（6 个片段：5.2 节的基准片段和 6.1 节的五个） | 125 | 10.0 s | 448×256 / 12.5 | AAC 44.1 kHz 立体声 |
| 540p 样本 | 125 | 10.0 s | 896×512 / 12.5 | AAC 44.1 kHz 立体声 |

| 质量检查 | 状态 |
| --- | --- |
| 媒体结构 | 帧数、时长、分辨率和 H.264 + AAC 均符合预期；视频和音频信号非零 |
| 提示词契合 | 人工审阅：全部 7 个视频的内容与提示词相符，I2VA 首帧与参考图像相符 |
| 对话 | 人工试听：咖啡店样本中的英文台词清晰可闻 |
| 与 Sand AI 1080p 样本比较 | 不可比较：这些片段只是 Preview 阶段；refiner 正以 #8915 审阅 |
| 多种子质量评估 | 尚未进行 |

## 7. 上游状态与兼容性边界

### 7.1 上游合并状态

| PR | 内容 | 状态 | 实测效果（每步，除非该行另有说明） | 备注 |
| --- | --- | --- | --- | --- |
| [#7206](https://github.com/vllm-project/vllm-omni/pull/7206) | 融合 BF16 MoE（Triton） | 已合并 | — | 带 SwiGLU7 尾部的 W13 GEMM |
| [#7243](https://github.com/vllm-project/vllm-omni/pull/7243) | 可配置的 Dynamo 重编译上限 | 已合并 | — | 区域编译所需 |
| [#7252](https://github.com/vllm-project/vllm-omni/pull/7252) | 融合 SwiGLU7 | 已合并 | — | — |
| [#7261](https://github.com/vllm-project/vllm-omni/pull/7261) | 融合 mHC post | 已合并 | — | — |
| [#8496](https://github.com/vllm-project/vllm-omni/pull/8496) | int32 路由计数 | 已合并 | 1,952 → 756 | 相对 int64 版本 |
| [#8497](https://github.com/vllm-project/vllm-omni/pull/8497) | 融合 MoE 只保留一份 W13 | 已合并 | — | 避免加载时内存耗尽 |
| [#8498](https://github.com/vllm-project/vllm-omni/pull/8498) | MUSA 支持：FA3 varlen + sink 修正、平台检查 | 已合并 | — | 平台支持 |
| [#8506](https://github.com/vllm-project/vllm-omni/pull/8506) | MUSA 上 MoE GEMM 的 `BLOCK_SIZE_K=64` | 已合并 | 754.5 → 733.9 | CUDA 配置不变；单 W13 kernel −5.8% |
| [#8510](https://github.com/vllm-project/vllm-omni/pull/8510) | mHC FP32 收缩；norm 写流优先输出 | 已合并 | 984.7 → 733.6；−24 | 第一个 commit；第二个 commit |
| [#8511](https://github.com/vllm-project/vllm-omni/pull/8511) | 按头分片 EP，EP 度与 SP 无关 | 开放中 | 864.6 → 717.5 | EP=SP=8 对 EP4；最新树上 SP8 下 697.8（开关关）→ 565.0（EP4）→ 633.4（EP8）（5.3 节） |
| [#8592](https://github.com/vllm-project/vllm-omni/pull/8592) | 逐位精确的路由构建，token 优先路由 | 已合并 | −12 | 10 月 19 日合并 |
| [#8593](https://github.com/vllm-project/vllm-omni/pull/8593) | RoPE、模态分组和 sink-LSE 元数据缓存 | 开放中 | −6 | — |
| [#8594](https://github.com/vllm-project/vllm-omni/pull/8594) | 单 kernel Sinkhorn | 开放中 | −6.6 | — |
| [#8595](https://github.com/vllm-project/vllm-omni/pull/8595) | 移除 Ulysses 缓冲区拷贝 | 开放中 | −10.6 | 静态编译 |
| [#8627](https://github.com/vllm-project/vllm-omni/pull/8627) | 动态编译下钉住注意力头布局 | 已合并 | 1,429 → 55 µs（门 kernel） | 动态编译；10 月 17 日合并，晚于这些测量 |
| [#8855](https://github.com/vllm-project/vllm-omni/pull/8855) | 拆分 MUSA 上 W13 GEMM 的 gate/up 累加器 | 开放中 | 690.8 → 590.4（静态） | −14.5%，逐位一致；单独会话（5.2 节） |
| [#8915](https://github.com/vllm-project/vllm-omni/pull/8915) | 1080p refiner：块窗口注意力、驻留、MUSA 静态形状 | 草稿 | — | 增加 1080p 档 |
| [#7274](https://github.com/vllm-project/vllm-omni/pull/7274) | 每步计时边界 | 已关闭 | — | 已被取代：边界现在来自仅供测量的插桩（附录 A.3） |

状态截至 2026 年 10 月 28 日。torchada 侧，[#120](https://github.com/MooreThreads/torchada/pull/120)、[#121](https://github.com/MooreThreads/torchada/pull/121)、[#124](https://github.com/MooreThreads/torchada/pull/124) 和 [#125](https://github.com/MooreThreads/torchada/pull/125) 已合并。vLLM-Omni 中的 MUSA 进度在 [RFC #2347](https://github.com/vllm-project/vllm-omni/issues/2347) 中跟踪，涵盖平台集成、来自 MATE 的 FA3、已适配模型、CI 计划和 MAGI-2 的各 PR。

### 7.2 兼容性边界

| 组合 | 本文中的状态 |
| --- | --- |
| MUSA + SP8×CFG1+EP4，272p | 已做基准（5.1–5.3 节） |
| MUSA + SP4×CFG2 / SP4×CFG2+EP4，272p | 已做基准（5.1 节） |
| 540p | 已生成样本；仅在计时会话之外做过基准（6.2 节） |
| I2VA | 已生成样本（SP4×CFG2）；尚未做基准 |
| 只含已合并 PR 的 main | 尚未在 MUSA 上测量；需要更新的 vLLM 镜像 |
| MUSAGraph | 捕获正确，输出一致；不带 graph 回放的区域编译目前更快，因此本文不使用 graph 回放 |
| 逐层卸载（DLO）、量化、Cache-DiT | 尚未在 MUSA 上验证 |
| 1080p refiner | 草稿 [#8915](https://github.com/vllm-project/vllm-omni/pull/8915)（refiner 阶段、块窗口注意力、驻留）；仍在 [RFC #5949](https://github.com/vllm-project/vllm-omni/issues/5949) 中跟踪 |

## 8. 结论与后续工作

借助 torchada，MUSA 上的 MAGI-2 Preview 复用了 vLLM-Omni 的既有实现。CUDA 风格的 PyTorch 代码、Inductor 编译路径和分布式通信被直接复用。Triton kernel 只在按平台的启动配置和路径选择上不同，平台特有的处理集中在少数几处。在此基础上，沿执行路径的优化把 9 月 bring-up 从每步 15.6 s 带到 770 ms；应用本文全部 PR 后，最新测量为每步 565 ms（5.3 节），最后一轮在 10 月树上相对自身对照取得 14.5% 的步级降低且逐位一致（5.2 节）。第 4 节的 27.6 倍描述的是整体工作，不是两个代码状态的对比。这些改动以 PR 形式进入上游；部分已合并，其余在审阅中。

下面前三项来自图 4；动态编译在隔离测试中测过，其余是平台和特性覆盖工作：

- **MoE W13 GEMM**：融合的 SwiGLU7 尾部占用了大量共享内存，限制了每个 MP（MUSA 的多处理器，对应 CUDA 的 SM）上同时驻留的块数。#8855 做的就是这件事：gate 和 up 在独立 tile 中累加，尾部在寄存器上运行，kernel 快 38.8–40.3%（5.2 节）。剩下的是 GEMM 本身，在约 83 TF/s 处仍受延迟限制。从 profile 出发核算过三个逐位精确的选项但未在此采用：128 宽 K tile（2–3 ms/步）、排序中间结果（0–7 ms/步）、以及通过 MATE 定制 grouped kernel（0–140 ms/步，工作量远超前者）。
- **通信与计算重叠**：EP4 下每步 60–90 ms 的集合通信尚未与计算重叠。
- **步间空闲**：FlowUniPC 在步之间的主机计算约 19 ms，前向内部的启动间隙约 14 ms。
- **动态编译**：其他 kernel 仍在做 int64 尺寸运算；隔离测试中，把尺寸以 int32 传回可恢复约 85% 的开销。
- **MUSA 上的 graph 回放**：MUSAGraph 已能正确捕获 MAGI-2 的区域图。9 月时，开启 graph 回放每步 3,601 ms（不开为 972 ms）；graph 回放调优留作后续工作。
- **CI 与覆盖**：自托管的 8× MTT S5000 runner 和 MUSA CI 管线是 RFC #2347 计划的一部分。540p 基准测量和只含已合并 PR 的 main 测量也是后续工作。
- **1080p refiner**：Sand AI 默认的 1080p 输出有两个阶段。Preview DiT 先生成 540p，再由单独的 6.7B 稠密 refiner（30 层、块窗口局部注意力、5 步）把视频提升到 1920×1088、25 fps，并复用 Preview 阶段的音频。vLLM-Omni 目前实现 Preview 阶段，refiner 阶段正以 [#8915](https://github.com/vllm-project/vllm-omni/pull/8915) 审阅。在 MUSA 上，refiner 需要块窗口局部注意力的实现，以及同时容纳 Preview 和 refiner 权重的内存方案。本文优化的是 Preview DiT；测量 540p Preview 阶段是走向 1080p 的第一步。

几条同样适用于下一个模型的经验：

1. **先找主机同步，再看 kernel。**每专家 `.item()`、每层 `all_gather` 加读回、有限性检查都容易修复。`.item()` 和有限性检查的修复属于最大的收益之列。
2. **针对分片后的局部形状优化。**EP4 下每块 GPU 只持有 3 个头的专家，GEMM 的 K 只有 256。分块和融合的选择必须在该形状下实测。
3. **在每个性能数字旁边放上正确性检查，并确认检查确实生效。**
4. **仅 CUDA 的 kernel 以平台对象门控，而不是以张量的设备类型门控。**torchada 有意映射张量语义，让 CUDA 代码照常运行。
5. **能放进兼容层的修复就放进兼容层。**`isfinite` 的修复放在 torchada 里，其他基于 torchada 的框架也因此受益。

## 致谢

我们感谢 Sand AI 开源 [MAGI-2 Preview](https://huggingface.co/sand-ai/MAGI-2-preview) 并在其仓库中提供官方示例提示词。

MAGI-2 的 MUSA 支持与优化、本文的 vLLM-Omni 各 PR 以及 torchada 修复由 [@yeahdongcn](https://github.com/yeahdongcn)（R0CKSTAR）完成。

我们感谢 [@hsliuustc0106](https://github.com/hsliuustc0106) 在 vLLM-Omni 中实现原生 MAGI-2 Preview 支持并审阅、合并本文的 MAGI-2 各 PR。感谢 [@cr-gao](https://github.com/cr-gao) 实现区域编译，[@IDEA-V](https://github.com/IDEA-V) 在 [#7175](https://github.com/vllm-project/vllm-omni/pull/7175) 中融合 MAGI-2 的多头 MoE 路由构造，[@Dong1017](https://github.com/Dong1017) 在 H200 上独立验证 MAGI-2 kernel 和 MUSA 相关 PR（#7261 还在 Ascend 上验证过）。同时感谢 [@RuixiangMa](https://github.com/RuixiangMa)、[@SamitHuang](https://github.com/SamitHuang)、[@wtomin](https://github.com/wtomin)、[@lishunyang12](https://github.com/lishunyang12)、[@alex-jw-brooks](https://github.com/alex-jw-brooks) 和 [@daii-0818](https://github.com/daii-0818) 的审阅与讨论；感谢 [@gcanlin](https://github.com/gcanlin) 和 [@lishunyang12](https://github.com/lishunyang12) 在 MUSA RFC [#2347](https://github.com/vllm-project/vllm-omni/issues/2347) 中的支持。

我们感谢摩尔线程 MATE、torch\_musa 和 torchada 团队分别提供 FlashAttention-3 与 grouped GEMM、PyTorch 后端以及 torchada CUDA 兼容层。

## 附录 A. 复现

### A.1 计时边界

| 边界 | 范围 |
| --- | --- |
| 每步 | 采样器循环的一个去噪步，8 个 rank 的最大值，丢弃第 0、1 步后取平均 |
| 插桩 | 仅供测量的补丁（A.3 节）；不属于任何 PR |
| 生成样本 | 只记录墙上时间和近似每步时间；不用作性能结果 |
| Profile | 独立的诊断运行；不能替代无插桩的每步时间 |

### A.2 容器镜像

软件栈以单个镜像交付，读者无需自行组装源码树：

| 项目 | 取值 |
| --- | --- |
| 镜像 | `registry.mthreads.com/mcconline/inference/vllm/vllm-omni:magi-2-preview` |
| Digest | `sha256:2785b4626d1da1e0765a4cb515b9afc5349a22c6417e14c81091add0c1a9b902` |
| 源码 | `79877f3ce`，即上游 `main` 在 `0f7a408c3` 处加 #8511、#8593、#8594、#8855、#8595 和 #8915 |
| 运行时 | vLLM 0.32.0，torch 与 torchvision `2.11.0.post2+musa5.2.0`，Triton 3.2.0 |
| 工具 | `/opt/magi2/magi2_e2e_gate.py`、`/opt/magi2/instrument-steps.py`、`/opt/magi2/KNOWN-LIMITATIONS.md` |

镜像钉住的树比表格更晚：5.1–5.3 节测量它们引用的树，镜像是同一方法最后一次运行所在的树。其中的数字不与那些表格比较。权重不在镜像中，这个基础镜像不需要任何 vLLM 兼容层。

```
docker pull registry.mthreads.com/mcconline/inference/vllm/vllm-omni:magi-2-preview
docker run -d --name magi2 -v /ipfs:/ipfs -v "$PWD/magi2-out":/work \
  --entrypoint sleep registry.mthreads.com/mcconline/inference/vllm/vllm-omni:magi-2-preview infinity
```

与任何 MUSA 容器一样，`MUSA_VISIBLE_DEVICES` 选择容器内的卡。

### A.3 计时运行

gate 是入口，直接接受并行和形状标志，包括 `--compile-static`。容器内两步——先插桩，再运行：

```
docker exec magi2 bash -lc '
  cd /opt/vllm-omni-src
  python /opt/magi2/instrument-steps.py
  VLLM_WORKER_MULTIPROC_METHOD=spawn PYTHONUNBUFFERED=1 \
  python /opt/magi2/magi2_e2e_gate.py \
    --ulysses-degree 8 --cfg-parallel-size 1 \
    --enable-expert-parallel --expert-parallel-size 4 \
    --resolution 272p --height 256 --width 448 \
    --seconds 10 --fps 12.5 --num-frames 125 --num-inference-steps 100 \
    --no-pin-cpu-memory --metrics-dir /work/steps --save-outputs /work/outputs'
```

gate 按 2.1 节定义的指标聚合——每步取最慢 rank、丢弃第 0、1 步、其余取平均——在 `--metrics-dir` 下为每个 rank 和每步写一条 JSONL 记录，并在 `--save-outputs` 下写一个带各数组 sha256 的 `manifest.json`。在 8× MTT S5000 上，该负载测得每步 **566.8 ms**，一次重复测得 **565.7 ms**。

说明：

- **插桩以未应用状态交付。**更早的每步计时来自 `Magi2PreviewSampler.denoise_step`，采样器重构移除了该方法，因此该软件栈的每步序列来自一个由 `instrument-steps.py` 在容器内应用到 `sampler_magi2.py` 的补丁。没有它，gate 只报告阶段总和和 `no step records`。它就地编辑已安装的源码，是幂等的，且在计时区域之外同步。
- **编译。**[#8915](https://github.com/vllm-project/vllm-omni/pull/8915) 让 MUSA transformer 区域在 `diffusion_compile_dynamic` 为真时也以静态形状编译（4.6 节），因此 `--compile-static` 只是显式声明这一点，在 MUSA 上不改变任何行为。
- **专家并行。**在 8× 80 GB 上 `--expert-parallel-size` 至少为 4：取 2 时加载内存耗尽（最满的卡上申请 960 MiB 而仅剩 723 MiB）。`MAGI2_EP_SIZE` 在该软件栈中无效；该环境变量不创建任何组。关闭开关不会关闭头分片——TP=1 时 MoE 头轴回退到 Ulysses 组（5.3 节）。
- **这里必须用 `--no-pin-cpu-memory`。**默认设置下，锁页内存 stager 会在约 60 GiB 权重已经驻留后抛出一个表面上的 MUSA OOM。
- **哈希是更强的检查。**5.3 节的并行配置产生相同的音频和图像数组，因此能复现哈希的运行就复现了计算，而不仅是计时。

### A.4 其他分辨率与样本

```
# 540p (896×512)
docker exec magi2 bash -lc 'cd /opt/vllm-omni-src && python /opt/magi2/magi2_e2e_gate.py \
  --ulysses-degree 8 --cfg-parallel-size 1 --enable-expert-parallel --expert-parallel-size 4 \
  --resolution 540p --height 512 --width 896 \
  --seconds 10 --fps 12.5 --num-frames 125 --num-inference-steps 100 \
  --no-pin-cpu-memory --save-outputs /work/540p'

# 1080p, with the refiner
docker exec magi2 bash -lc 'cd /opt/vllm-omni-src && python /opt/magi2/magi2_e2e_gate.py \
  --ulysses-degree 8 --cfg-parallel-size 1 --enable-expert-parallel --expert-parallel-size 4 \
  --resolution 1080p --height 1088 --width 1920 \
  --seconds 10 --fps 25 --num-frames 249 --refiner-num-inference-steps 5 \
  --vae-patch-parallel-size 8 --no-pin-cpu-memory --save-outputs /work/1080p'
```

1080p 下 `--vae-patch-parallel-size 8` 不是可选项：默认为 1 时运行在解码期间无 traceback 地死掉（`Stage-0 inline diffusion engine is dead`），该单卡失败的原因尚未查明。分辨率检查只在 `1920x1088` 这个精确组合下接受 `1080p`。样本提示词和图像走同一个 gate：T2VA 用 `--prompt` 或 `--prompt-file`，I2VA 用 `--image` 加 `--prompt`。提示词和图像文件必须在容器内可见。

### A.5 逐位一致检查

一些 Inductor 选择（规约配置、GEMM 填充）在编译时通过基准测试决定，因此同一份代码配全新的编译缓存可能产生不同的输出哈希。`TORCHINDUCTOR_DETERMINISTIC=1` 在这里无效：MAGI-2 管线在构造期间调用 `torch.use_deterministic_algorithms(False)`，在首次编译前就把它关掉了。本文的测量使用这些设置：

```
export TORCHINDUCTOR_FORCE_FILTER_REDUCTION_CONFIGS=1  # keep only one config per reduction
export TORCHINDUCTOR_CACHE_DIR=$(mktemp -d)            # use a fresh cache for every run
export TORCHINDUCTOR_DETERMINISTIC=1                   # set, but has no effect, as explained above
```

在这些设置下，GEMM 是否填充（pad\_mm）仍由基准测试决定。在这些设置下，相同哈希证明相同输出；不同哈希并不能证明数值变了，需要进一步检查。只保留一个规约配置本身没有可测的性能代价（697.8 ms，对照为 700–703 ms）。

## 参考文献

- [vLLM-Omni](https://github.com/vllm-project/vllm-omni)
- [MAGI-2 Preview 博客](https://sand.ai/blog/magi-2-preview)、[模型卡](https://huggingface.co/sand-ai/MAGI-2-preview)、[SandAI-org/MAGI-2-preview](https://github.com/SandAI-org/MAGI-2-preview)
- [mHC 论文（arXiv 2512.24880）](https://arxiv.org/html/2512.24880)
- [vLLM-Omni 原生 MAGI-2 支持 #5918](https://github.com/vllm-project/vllm-omni/pull/5918)、[区域编译 #7174](https://github.com/vllm-project/vllm-omni/pull/7174)、[融合多头 MoE 路由构造 #7175](https://github.com/vllm-project/vllm-omni/pull/7175)
- [原生 MAGI-2 Preview 架构 RFC #5949](https://github.com/vllm-project/vllm-omni/issues/5949)
- [MUSA 支持路线图 RFC #2347](https://github.com/vllm-project/vllm-omni/issues/2347)
- [torchada](https://github.com/MooreThreads/torchada)
- [torch\_musa](https://github.com/MooreThreads/torch_musa)
- [MATE（MUSA AI Tensor Engine）](https://github.com/MooreThreads/mate)
- [vllm-musa](https://github.com/MooreThreads/vllm-musa)
