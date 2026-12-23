---
title: "vLLM-Omni 中的 MixFusion：面向扩散模型服务的混合分辨率批处理"
title_en: "MixFusion in vLLM-Omni: Mixed-Resolution Batching for Diffusion Serving"
date: 2026-12-07
source: https://vllm.ai/blog/2026-12-07-mixfusion
crawled: 2026-12-10
translated: 2026-12-22
---

# vLLM-Omni 中的 MixFusion：面向扩散模型服务的混合分辨率批处理

> 原文：[MixFusion in vLLM-Omni: Mixed-Resolution Batching for Diffusion Serving](https://vllm.ai/blog/2026-12-07-mixfusion) · vLLM 博客

*作者：[Yunyang Deng](https://github.com/Bounty-hunter)、[Desen Sun](https://github.com/desenSunUBW)、[Yongxing Ren](https://github.com/renyongxing)、[Fuyin Wang](https://github.com/Acerak01-fy)*

![普通批处理按图像网格把 A、B 和 C 分开；MixFusion 把它们的块合并为一个执行组。](https://vllm.ai/blog-assets/figures/mixfusion/batching-problem.svg)

*图 1. 这三个本可兼容的请求，在一个去噪前向中要么形成三个普通的分辨率组，要么形成一个 MixFusion 组。此分组示意图中的颜色追踪原始样本。*

## TL;DR

MixFusion 让分辨率不同但相互兼容的扩散请求共享一个去噪步：即生成过程中对其图像的一次更新。批处理机制在各模型间共享；Qwen-Image 是当前的模型集成。**MixFusion 默认关闭。** 为撰写本文，我们在单块 H200 上运行了新实验：

- **请求更早加入去噪 batch。** 在每种模式同样 **12 个请求**的插桩回放中，平均 batch 大小从 **1.22 升至 3.23**，调度器接纳等待的中位数从 **14.33 s 降至 0.63 s**（batch 上限与并发均为四）。
- **混合四图去噪步快了 13.7%：793.1 → 684.4 ms。** 在另一组未插桩的 HTTP 回放中——**两轮，每轮每种模式 32 个请求**，batch 上限与并发相同——吞吐提升 **5.9–6.6%**。1536² 请求的中位耗时从约 **40.6 s 升至 49.5 s**；每种模式每轮只有三个这样的请求。
- 使用相同的提示词和起始噪声时，部分最终图像会随批处理布局变化。**普通批处理同样存在这种敏感性**，MixFusion 路径上还有额外差异。[视觉质量评估仍是开放问题](#quality)。

最有前景的工作负载，是被普通批处理拆成小组的混合分辨率流量。请从回放服务真实的分辨率组合开始，尤其是在大图延迟重要时。对单一分辨率的流量，普通批处理仍是有用的基线：我们的同质对照组没有获得加速。

详细的[实现与测量说明](#model-declaration)在服务配置之后。

## 为什么混合分辨率会拆散 batch

图像生成服务可能同时收到一张方形封面、一张横版插画和一张竖版海报。这些请求共享模型权重，但不同的图像网格会把它们拆成很小的执行组。MixFusion 把图像 token 序列切分成等长的块（chunk）来共享逐 token 计算，再在注意力边界处恢复每个样本完整的文本-图像序列。

实现是 [vLLM-Omni PR #6711](https://github.com/vllm-project/vllm-omni/pull/6711)，在 [`f56cd71`](https://github.com/vllm-project/vllm-omni/tree/f56cd7103dfbded4c39e1ffb5404b484fed376fa) 上测量，并已以 [`24e8572`](https://github.com/vllm-project/vllm-omni/commit/24e85728aa75083ad31009cf25544ea6462c0aec) 合入。PPoPP 2026 论文 [MixFusion: A Patch-Level Parallel Serving System for Mixed-Resolution Diffusion Models](https://doi.org/10.1145/3774934.3786420) 研究了包含 SLO 感知调度、缓存管理和延迟预测的更广系统。本文聚焦 vLLM-Omni 中基于块的步批处理及其自身的测量。

在全部测量中，**dense** 指按兼容图像网格进行的普通、未打包的批处理。它是 MixFusion 关闭时的基线。

<a id="worked-example"></a>

扩散模型反复执行去噪步。每步包含一次或多次 transformer 前向传播，因此 batch 构成的影响会在整个生成过程中反复出现。

vLLM-Omni 的步执行在步边界更新运行中的 batch。普通步批处理使用包含 `height`、`width` 和 `resolution` 的兼容性键。因此，即使模型权重相同，不同尺寸也会形成不同的兼容组。

考虑三个各自生成一张图像的请求。这里**图像 token** 是模型潜空间网格中一个图块的特征向量。VAE 缩放因子为 8、潜空间图块大小为 2 时，每条空间轴上每 16 个像素对应一个图像 token：

| 样本 | 输出 H×W | 图像 token 网格 | 图像 token 数 |
| --- | --- | --- | --- |
| A | 1024×1024 | 64×64 | 4096 |
| B | 1024×768 | 64×48 | 3072 |
| C | 768×1024 | 48×64 | 3072 |

A 和 B 序列长度不同。B 和 C 长度相等，但一个网格是高瘦的，另一个是宽扁的。它们的旋转位置嵌入（**RoPE**）编码了这些空间位置，因此 token 数相等并不意味着输入可以互换。

扩散 transformer（**DiT**）包含两类工作。线性投影或逐 token 归一化独立地变换每个 token；注意力则让 token 之间交换信息。MixFusion 在各分辨率之间共享第一类工作，并为第二类保留每张图像的完整序列。填充也能使长度相等，但会增加工作量，还需要掩码把填充位置排除在注意力之外。

## 三张图像如何共享一个去噪步

<a id="six-step-example"></a>

> [!NOTE]
>
> **示例：三张图像，六个步骤**
>
> 1. **把像素转换为 token 网格，再计数。** A：`1024×1024 → 64×64 → 4096`；B：`1024×768 → 64×48 → 3072`；C：`768×1024 → 48×64 → 3072`。
> 2. **选择一个公共块长度。** 最大公约数（GCD）为 `gcd(4096, 3072, 3072) = 1024`。
> 3. **切分成等长的行。** A 贡献四行，B 三行，C 三行。每行有 1,024 个 token。
> 4. **共享逐 token 计算。** 把十行堆叠成 `[10, 1024, D]`，其中 `D` 是该层的特征维度。每行保留其样本的位置和条件。
> 5. **为联合注意力恢复每个样本。** 联合注意力让文本和图像 token 交换信息。A 的文本和 A 的全部四个块组成一个序列；B 和 C 各自组成自己的序列。之后把图像输出放回块布局。**这种布局转换在 transformer 内部的每个注意力边界反复发生。**
> 6. **恢复输出。** transformer 结束后，把每个样本的各块拼接起来，并把输出返回给原始请求。

![MixFusion 共享规则的块布局，同时保留每张图像的完整注意力。](https://vllm.ai/blog-assets/figures/mixfusion/overview.svg)

*图 2. 关注图像 A（蓝色）：它的四个块与 B 和 C 共享逐 token 计算，然后与 A 的文本重新汇合做完整注意力。B 或 C 的任何 token 都不会进入 A 的注意力。输出回到块布局，这种转换在 transformer 块内反复发生。*

### 把逐 token 工作排成等长的行

[示例](#six-step-example)的第 2–4 步在不填充的情况下产生十行。选择最大公约数（GCD）得到能整除每个图像序列的最大长度，因此这个 batch 的行数最少。投影和逐 token 归一化可以消费这些行，因为每个 token 都被独立变换。剩下的任务是把原始位置和样本条件保持在 token 身上。

框架保留从块到样本的映射：A 拥有四行，B 三行，C 三行。这是三条 token 序列的十个片段；图像没有被缩放，也不是作为独立裁剪生成的。当一个请求生成多张图像时，每张图像是一个独立样本，其输出返回给对应请求。

**一张图像的全部块都参与该图像的完整注意力。** 块边界决定逐 token 工作如何排布；样本边界决定哪些 token 可以相互关注。

位置和条件在这个重排过程中跟随每个样本。RoPE 来自原始网格，因此 B 和 C 保持各自不同的空间位置。如果 A 的逐样本条件是 `sA`，它的四行都收到 `sA`：

```text
chunks        conditions
A0 A1 A2 A3 : sA sA sA sA
B0 B1 B2    : sB sB sB
C0 C1 C2    : sC sC sC
```

transformer 之后，块到样本的映射恢复每个请求的输出。

### 为注意力恢复完整样本

注意力引入了逐 token 操作所没有的依赖：一个 token 必须读取同一样本中的其他 token。Qwen-Image 的联合注意力连接文本和图像 token，因此 A 的各块必须重新组成一个完整的逻辑序列：

```text
[A's valid text tokens | A0 | A1 | A2 | A3]
```

B 和 C 各有自己的序列。A0 中的一个 token 可以关注 A3 和 A 的文本，但绝不关注 B 或 C。这样，尽管此前的操作使用了块，模型仍保持全图注意力。

一次变长（**varlen**）注意力调用可以一起处理多个这样的序列。举个具体例子，给每张图像 128 个文本 token：A 的联合序列有 4,224 个 token，B 和 C 各有 3,200 个。它们的累积边界是 `cu_seqlens = [0, 4224, 7424, 10624]`。这些区间告诉后端哪些 token 属于同一序列；把序列放进同一个缓冲区并不会让它们跨边界相互关注。这里的文本长度仅为示意；下文的填充对比使用同一假设。

MixFusion 根据注意力后端的能力选择路由。下文的**定长注意力**指非 varlen 路由：

| 后端能力 | 执行布局 | 样本隔离 |
| --- | --- | --- |
| 多序列变长注意力 | 把联合序列打包进一个平面缓冲区并发起一次 varlen 注意力调用 | `cu_seqlens` 等序列边界分隔样本 |
| 带掩码的定长注意力 | 按图像长度分组，并在组内填充文本 | 独立的 batch 行分隔样本；掩码排除填充 |
| 其他定长路由，包括本实现中的量化 KV 路由 | 按文本加图像的精确合并长度分组 | 独立的 batch 行分隔样本；长度相等避免了填充 |

注意力输出被映射回图像块和文本流。定长路由可能在注意力内部创建多个组，而其他经过适配的图像流操作则继续共享块布局。每种分辨率不需要自己完整跑一遍 transformer。

这些路由在分组、文本填充和 gather/scatter 工作之间做权衡。它们保持相同的样本边界，但 batch 形状和内核可能改变浮点归约顺序；我们稍后会检验数值影响。

### 为什么选块，而不是填充或平面流？

注意力边界展示了如何保留完整样本。在注意力调用之间，图像流操作仍需要一个规则的布局：当序列长度不同时，`stack([A, B, C])` 无法产生矩形的 `[batch, sequence, channels]` 张量。切块提供等长的行，而不丢弃或填充图像 token。十行仍代表三张图像。

各种替代方案的区别在于需要适配多少模型部分，包括**调制（modulation）**：用样本的条件参数调整 token 的特征。

| 表示方式 | 正确性来源 | 主要工程权衡 |
| --- | --- | --- |
| 按空间网格分开 batch | 保留模型原始的逐图像位置和条件 | 小分辨率组可能让设备利用率不足 |
| 把图像填充到最长序列 | 保留每个原始网格，在注意力中掩蔽填充，丢弃填充输出 | 规则的 batch 接口，但带来额外的逐 token 工作和可能额外的注意力工作 |
| 把所有真实 token 连接成平面流 | 在模型中携带样本边界、位置和逐样本调制 | 无填充，但需要为受影响的模型操作提供平面/分段等价实现 |
| 堆叠等长的图像块 | 把每行映射到其样本；为注意力重建完整序列 | 复用基于行的图像操作，代价是布局转换和块接纳约束 |

平面打包同样有效。在 `[sum(n_i), D]` 和 `[sum(n_i)/g, g, D]` 上的投影对相同的真实 token 施加相同的权重，因此仅靠重排并不能减少计算量。相同的 FLOP 并不意味着相同的运行时间：分组和布局会改变内核选择、硬件效率和提交开销。MixFusion 自身在变长（varlen）注意力边界就使用平面缓冲区。在其他地方使用块，是为了与周围的模型操作兼容。

共享的分块适配器面向双流 DiT：联合注意力之外是逐 token 操作，并带有逐行调制。Qwen-Image 符合这种布局：它在联合注意力之前把文本和图像 token 保持在两条独立的流中，其图像层接受 `[rows, tokens, features]` 张量，每行一组条件参数。把 A 的参数在其四个块行上重复，这些层就能按原样继续工作。在下文的归一化中，`c` 是一个块，`t` 是块内的一个 token，`i` 是拥有该块的样本；`scale` 和 `shift` 是该样本的条件参数：

```text
y[c, t, :] = LayerNorm(x[c, t, :]) * (1 + scale[i, :]) + shift[i, :]
```

框架以样本粒度计算调制，并把结果扩展到块行。这保留了模型的 `[B, S, D]` 接口及其广播行为。平面实现可以改用分段内核或逐 token 收集条件；它不必物化完整的逐 token 条件张量。块设计偏向复用现有模块和内核，只在需要样本信息的边界做显式适配。

这样，A0 和 A1 可以共享一次投影而互不干扰，而注意力又必须把 A0 与 A3 连接起来。图 2 展示了同时保留这两种行为的布局变化。

### 这能省掉多少填充？

对于 `B` 张长度为 `n_i` 的图像，填充到最长序列要处理 `B * max(n_i)` 个 token 位置，而精确切块和平面打包只处理 `sum(n_i)`。下表是**解析运算计数**，不是延迟测量。注意力列假设每张图像有 128 个有效文本 token，并统计逻辑上的 query–key 对；分块内核不必精确执行这么多次运算。

| 图像（除注明外各一张） | 真实图像 token | 最长序列填充后的图像 token | 额外图像 token 位置 | 完整联合注意力对数：未填充 → 填充 |
| --- | --- | --- | --- | --- |
| 1024², 1024×768, 768×1024 | 10,240 | 12,288 | 20.0% | 38,322,176 → 53,526,528 |
| 512², 768², 1024², 1536² | 16,640 | 36,864 | 121.5% | 112,394,240 → 349,241,344 |
| 四张 1024² 图像 | 16,384 | 16,384 | 0% | 71,368,704 → 71,368,704 |

三图示例若采用填充会多处理 20% 的图像 token 位置；等尺寸图像没有这种填充开销。注意力计数为 `sum((n_i + 128)^2)` 和 `B * (max(n_i) + 128)^2`。普通的按分辨率分桶批处理已经避免了图像填充，因此 MixFusion 相对该基线的机会在于跨组共享执行。

128 token 的文本长度是解析假设。我们模型实验中的真实提示词有 18–24 个有效正提示词 token 和 12 个负提示词 token；图像 token 在其联合序列中的占比甚至更高。

## 哪些请求可以共享一步？

到目前为止，三图布局是固定的。在服务中，B 可能在另一个请求到达时完成。块的所有权会变化，公约数也可能变化。**接纳（admission）**决定新请求能否加入当前的去噪 batch。由于其 token 长度会改变已在运行的每张图像的布局，检查要把运行中的 batch 与候选请求放在一起进行。

设请求 `i` 包含 `b_i` 张图像，每张有 `n_i` 个图像 token：

```text
chunk_size  = gcd(n_1, n_2, ..., n_k)
chunk_count = sum(b_i * n_i / chunk_size)

chunk_size  >= largest min_chunk_tokens in the batch
chunk_count <= smallest max_chunks in the batch
```

三样本示例使用 10 个长度 1024 的块，满足默认约束：每块至少 256 个 token、至多 128 个块。现在加入一张 1328×1328 像素的图像。其 83×83 的 token 网格包含 6889 个 token。GCD 变为 1，四个样本需要 17129 个块，同时违反两条约束。

同一张图像单独占一个长度 6889 的块。它可能通过单独检查，却仍与运行中的 batch 不兼容。这说明了为什么只独立检查候选请求是不够的。

GCD 是无填充的最大块长度，不是硬件自动调优出的 tile 大小。对三图示例，选 256 而不是 1024 会产生 40 行而不是 10 行，图像 token 仍是 10,240 个，注意力范围也相同。更小的行会增加条件复制和布局元数据；其内核性能仍取决于后端。反过来，平面实现没有公约数要求，因此可以接纳一些被这个块策略拒绝的组合。这是一个真实的灵活性权衡。

这些阈值控制碎片化和块行数。内存与全注意力开销还取决于实际序列长度：一个块可以包含 1024 个 token，也可以是 6889 个。容量规划因此既需要块约束，也需要工作负载的 token 大小。

上述调度器还保留 FIFO 顺序。当队首等待请求无法加入运行中的 batch 时，该轮调度会停止扫描等待队列。排在它后面的兼容请求也可能跟着等待。分辨率分布因此同时影响张量布局和排队行为。

调度器还有一个有条件的步阶段检查：一个处于第 0 步的请求不能加入已过第 0 步的运行中请求，除非**两个请求都**允许混合步阶段。后续步骤不必有相同的步索引。关键是 `allow_mixed_step_phases` 默认为 `True`，而本文评估的 Qwen-Image 流水线没有覆盖它。因此该规则通常不会迫使新的 Qwen-Image 请求等到运行中 batch 清空。禁用混合阶段的流水线则面临额外的接纳约束，可能与 FIFO 阻塞叠加。

## 共享运行时与模型特定边界

这些接纳规则需要与 worker 实际执行的张量一致。共享框架把这种一致性从调度一直带到布局构建和输出恢复。模型适配负责标出其位置、条件或注意力需要变换的边界。Qwen-Image 是第一个集成，使用这个公共运行时完成批处理机制。

### 从接纳到执行

主机侧调度器决定运行哪些请求；worker 准备并执行它们的模型输入。启动时，引擎收集模型能力，包括 VAE 缩放因子、图块大小和默认尺寸。主机随后可以在分配表示正在去噪图像的潜张量之前估算 token 形状。

只有通过单独块检查的合格请求才会获得放宽的分辨率键。其他兼容性设置（包括 guidance 和 LoRA）仍参与批处理。是否启用真无分类器引导（CFG）也会区分 batch：真 CFG 把正提示词与负/无条件提示词的预测结合起来引导生成。打包请求与普通 dense 请求保持各自独立的 batch 身份。

worker 接收分离的潜张量，并对照接纳信息检查实际的图像数、token 数、dtype、设备和模型输入。随后在既有的去噪步内启用打包执行。

在接纳之前，不支持的请求可以保留其普通 dense 身份。调度器派发打包 batch 之后，任何不一致都是执行错误：静默重新分组会使调度器的决策与实际执行脱节。多 rank 校验会协调失败，使一个 rank 不会在另一个 rank 进入集合通信时才抛出异常。

### 共享运行时与模型适配

共享运行时负责打包的机制。[`MixFusionDriver`](https://github.com/vllm-project/vllm-omni/blob/f56cd7103dfbded4c39e1ffb5404b484fed376fa/vllm_omni/diffusion/mixfusion/driver.py) 校验被调度的 batch，并围绕既有的去噪步界定打包执行的范围。框架的 [`ChunkedJointAdapter`](https://github.com/vllm-project/vllm-omni/blob/f56cd7103dfbded4c39e1ffb5404b484fed376fa/vllm_omni/diffusion/mixfusion/chunked.py) 构建或复用布局并恢复输出；共享钩子应用所声明的边界变换。Qwen-Image 复用了这个适配器。

模型告诉共享运行时三件事：如何准备每张图像及其位置、逐样本条件必须在哪里扩展到块行、以及在哪里为注意力和输出恢复完整样本。Qwen-Image 在 `_mixfusion_plan` 中声明这些边界，把分离的请求潜张量传入步批处理，并把其联合注意力接到共享路径。[声明及其两个条件钩子](#model-declaration)附在文末，供适配其他模型的读者参考。

Qwen-Image 通过注意力元数据传递其执行计划和具名文本流；共享注意力层负责后端路由。

布局元数据可以跨步复用；模型计算每次仍然执行。我们的顺序 CFG 依次运行两个分支，每个前向内部都有打包。CFG 并行则把这些分支分布到多块设备上。

### 两个生命周期不同的计划

这两个名字指不同的信息。**`_mixfusion_plan` 描述模型：**哪些操作需要布局变换。**`PackedExecutionPlan` 描述这个 batch：**哪些块属于 A、B 和 C，它们的序列从哪里开始，以及如何收集和恢复它们的 token。它既不含权重也不含预测。

如果 B 完成并离开，模型声明保持不变。batch 计划从 A/B/C 的十行变为 A/C 的七行，并带有新的索引。这就是图 3 所示的区别。

![模型适配声明边界，当前已集成 Qwen-Image；共享 MixFusion 运行时处理接纳、执行、布局计划和打包注意力路由。](https://vllm.ai/blog-assets/figures/mixfusion/design.svg)

*图 3. 把上方框读作模型的集成说明，把下方流程读作一次打包执行。沿调度器 → 驱动器 → 适配器，再到图像计算/注意力循环。绿框是当前 batch 布局。既有流水线仍负责去噪、CFG 和逐请求的调度器更新。*

对同属这一布局家族的另一个模型，适配意味着暴露相应的准备与条件边界、声明它们的变换，并把其流水线和注意力接到共享路径。它可以复用框架打包器。自定义的 [`MixFusionAdapter`](https://github.com/vllm-project/vllm-omni/blob/f56cd7103dfbded4c39e1ffb5404b484fed376fa/vllm_omni/diffusion/mixfusion/adapter.py) 是声明无法表达的布局的扩展点。每个适配在启用其能力之前，仍需验证位置编码、条件、注意力隔离和输出恢复。后端相关的注意力决策仍留在共享注意力层中。

计划复用取决于有序的形状和文本长度，并为两个 CFG 分支各设条目。驱动器在退出时（包括出错时）清理步所持有的输入；保留布局元数据不能连带保留已完成请求的张量。[更替测量](#plan-reuse)展示了何时会发生重建。

<a id="results"></a>

## 实验显示了什么

该设计跨分辨率组共享图像流执行，并在注意力边界增加布局转换。实验测量这两者节省与开销之间的平衡，先看单个去噪步，再看完整的 HTTP 请求和生成的图像。以下评估为本文在 H200 上运行。[PR #6711 中较早的 A100 结果](#earlier-a100)使用不同设置，单独记录。

### 在单块 H200 上的执行

我们在 **NVIDIA H200** 上运行了单卡实验，这一点已由主机运维方确认。复现说明保留了原始运行时诊断。

混合分辨率工作负载使去噪步**快了 13.7%**，而同分辨率对照组没有加速。两种模式都使用 Qwen-Image、源码 `f56cd71`、eager BF16、FlashAttention、单卡和四图上限。顺序真 CFG 每步运行正负两个分支。确切的[环境与计时方法](#h200-method)记录在下文。

混合场景下，普通批处理执行四个分辨率组；MixFusion 把它们合并。下表测量一个去噪步（含两次 CFG 前向），每种模式六个样本。提示词编码、VAE 解码、HTTP 和排队不在计时之内。这些阶段会回到后续的服务测量中。

| 四图工作负载 | 去噪步中位数，dense → MixFusion | 耗时变化 | 峰值已分配显存，dense → MixFusion |
| --- | --- | --- | --- |
| 512², 1024×768, 768×1024, 1024² | 793.1 → 684.4 ms | −13.7% | 52.83 → 53.38 GiB |
| 四张 768² 图像 | 543.3 → 547.3 ms | +0.7% | 53.22 → 53.22 GiB |

峰值已分配内存包括常驻权重和活跃张量。每次计时重复相同输入。这些结果适用于 eager 执行；[编译尝试](#compiler-notes)触发了重编译限制，且该流水线没有安装去噪 CUDA Graph runner。

在此版本，同质 batch 仍会走打包路由。四张 768² 图像变成四行 2304 token 并使用 varlen 注意力。它们没有得到分辨率组的合并，却仍要为布局转换付费，并走不同的注意力和 QK/RoPE 路径。这使得同质 dense 快速路径值得探索，无论对开销还是数值行为。

![混合与同质请求的实测去噪步耗时，以及块长度消融的原始测量。](https://vllm.ai/blog-assets/figures/mixfusion/fresh-execution.svg)

*图 4. 左图看混合分辨率的收益和同分辨率的开销对照。右图问的是另一个问题：块长度本身会改变速度吗？左：真实提示词、四张图像和顺序 CFG。右：单独的预训练 DiT 实验，固定合成输入、单次前向，不含 CFG 或 VAE。点为单次测量；两轴均从零开始。[块长度消融的方法与表格](#chunk-ablation)在可选说明中。*

#### 加速从哪里来？

要解释步时收益，需要区分更高效的矩阵运算和 GPU 操作之间更少的等待。合并分辨率组对两者都可能有帮助。原始 profile 统计的是插桩的**模块调用**，而不是单个 CUDA 内核启动（下文的补充注意力运行是单独采集的）：

| 混合工作负载范围 | 调用次数，dense → MixFusion | 含内嵌的 CPU 时间 | 累计设备时间 |
| --- | --- | --- | --- |
| 图像 QKV 投影 | 480 → 120 | 39.4 → 8.4 ms | 102.6 → 102.2 ms |
| 图像 MLP | 480 → 120 | 78.0 → 45.0 ms | 275.0 → 278.3 ms |

调用数直接来自 60 个块 × 两个 CFG 分支 × 四个 dense 组或一个打包组。尽管模块调用减少到四分之一，QKV 和 MLP 的累计设备时间并没有明显下降。含内嵌的 CPU 区间包含嵌套调用和等待，因此仅凭它们的下降无法分摊约 109 ms 的步时收益。调用数的变化使提交路径值得与矩阵效率一起审视。

一次单独的[补充运行](https://github.com/Bounty-hunter/vllm-project.github.io/blob/916e314079642816d45f9c963f2026df94149723/assets/figures/mixfusion/reproduce/review-controls.json)在两侧测量了相同的外层 `Attention.forward` 边界。混合网格的设备时间从 **85.6 ms 增至 144.2 ms**（含打包收集与恢复）。更宽的联合注意力模块（含投影和 QK/RoPE 工作）从 **266.0 ms 增至 301.3 ms**。同质注意力边界也变贵了：**73.9 → 99.3 ms**。

profile 指向一个权衡：主机侧调用更少，打包注意力内部的工作更多。这些测量区间相互嵌套，时间不能相加。补充的无插桩中位数为：混合网格 796.2 → 692.3 ms，同质网格 546.0 → 553.7 ms，与原始运行的方向一致。为了把算子效率与主机等待分开，我们接下来测量了隔离算子和全步 GPU 时间线。

#### 直接检验这两种机制

在 12 月 8 日的后续实验中，我们使用真实的 block-0 QKV 和图像 MLP 权重，在相同 token 数和 FLOP 下比较四个独立组与一次合并调用。**隔离算子的 CUDA Graph 重放**消除了 Python 提交间隙。在该工作负载的 11,264 个图像 token 下，合并算子的耗时 **QKV 短 3.2%、MLP 短 3.6%**；在 704 token 下，降幅分别为 **22.1% 和 40.5%**。更大的矩阵运算是有帮助的，尤其是在小尺寸下。这些热身算子的测量不包含周围模型，也不能证明硬件已饱和。[方法与有效 TFLOPS](#mechanism-method)见下文。

我们还用 Nsight Systems 采集了三对全步 trace。另一个不加载 Nsight 的进程在十二对上测得 **790.8 → 688.0 ms**，**13.0%** 的耗时降幅与原始结果一致。trace 本身显示：

| Nsight 诊断，每种模式三步 | 普通 | MixFusion |
| --- | --- | --- |
| 每步实际 CUDA 内核数 | 17,116 | 6,976–6,982 |
| CUDA 活动并集，中位数 | 659.4 ms | 674.3 ms |
| 无被追踪 CUDA 活动的时间，中位数 | 213.0 ms | 17.8 ms |
| 被追踪的墙上时间，中位数 | 873.2 ms | 692.1 ms |

重叠的内核、拷贝和 memset 在活动并集中只计一次。把 GPU 事件与其 CUDA 提交 API 匹配，可发现主机在进入下一个 GPU 操作的 API 之前的内部间隙中位数为 **155.6 → 4.5 ms**。该区间包含提交前的主机工作，其组成部分在此未细分。trace 显示内核更少、提交等待更少，尽管 GPU 活动略多。结合算子测试，它们同时支持依赖规模的算子收益和提交间隙的减少。

**追踪会改变计时**，对普通批处理尤其如此：其中位数从 790.8 升到 873.2 ms。第一次普通采集更慢，达 999.9 ms；三次都保留在图 5 中。因此我们不用这些诊断列相减来解释先前的 109 ms 收益。各列中位数也不必相加。[成对样本、活动事件与分析](https://github.com/Bounty-hunter/vllm-project.github.io/tree/41f66e4388bdf8a0adc573d08b3bdc63d88ea14a/experiments/2026-12-08-mechanism)使这一区分可复现。

![全部三对采集的 Nsight 活动与间隙，以及各 token 数下隔离 QKV 和 MLP 的耗时降幅。](https://vllm.ai/blog-assets/figures/mixfusion/mechanism.svg)

*图 5. 上：每个同步步内的 CUDA 活动及其补集；柱子汇总时长，不代表事件顺序。下：隔离算子 graph 重放时间中位数的降幅，两种模式 FLOP 相同。这一 graph 诊断并不意味着全流水线 CUDA Graph 支持。*

### 在单块 H200 上服务

更快的共享前向只是请求延迟的一部分。请求加入的时间不同，剩余步骤可能与更大的图像同行。因此我们通过真实 HTTP 服务回放混合分辨率请求，两种模式都把 batch 上限和客户端并发保持在**四**，使用相同的检查点和运行时。每种模式每轮在 512²、768²、1024² 和 1536² 上处理 32 个请求；我们运行两轮并调换了模式顺序。[工作负载与计时边界](#http-method)记录在下文。

[无插桩回放](https://github.com/Bounty-hunter/vllm-project.github.io/blob/916e314079642816d45f9c963f2026df94149723/assets/figures/mixfusion/reproduce/serving-unprofiled-results.json)完成了 **128/128 个被测请求**，每个请求返回一张图像。数值为 **dense → MixFusion**。E2E 是从 HTTP 派发到响应解析完成的时间；P50 是中位数，P99 描述这 32 个响应样本中较慢的一端。百分位数使用线性插值。

| 无插桩 HTTP 回放 | 吞吐，requests/s | E2E P50，秒 | E2E P99，秒 |
| --- | --- | --- | --- |
| 第 1 轮 | 0.1519 → 0.1620 | 22.90 → 21.30 | 51.78 → 49.77 |
| 第 2 轮 | 0.1532 → 0.1622 | 22.74 → 21.26 | 51.65 → 49.73 |

在这两次回放中，吞吐提升了 5.9–6.6%。按分辨率的中位数揭示了权衡：512² 请求从 29.9–30.3 s 变为 20.5–20.6 s，而 1536² 请求从 40.5–40.7 s 变为 49.5–49.6 s。图 6 保留了每种分辨率的全部两轮。每侧只有三个 1536² 请求，因此无论其尾部还是总体 P99 都不能作为 SLO 依据。这是有限的闭环回放；当四个并发槽位之一空出时，其队列派发一个新请求。

![无插桩 HTTP 按分辨率的中位延迟，以及另一次插桩调度器 trace 中的 batch 大小频率。](https://vllm.ai/blog-assets/figures/mixfusion/fresh-serving.svg)

*图 6. 左：无插桩 HTTP 测量，每个分辨率和每轮一个点。右：下文所述独立十二请求 trace 的 batch 大小。两个面板来自不同实验；执行计数未按时间加权。*

#### 调度器真的组成了混合 batch 吗？

为了看清调度器实际做了什么，我们在同一 H200 设置上运行了另一次插桩回放：**每种模式 12 个请求**，512²、768²、1024² 和 1536² 各三个。batch 上限和并发保持为四。十二是总工作负载，不是 batch 大小。两种模式都完成了全部十二张图像和全部 **300 个请求的去噪步**。

观察器记录每个被调度的步和计划缓存查找；引擎 ID 与 HTTP 响应匹配，以排除初始化和预热。这里的**接纳等待**是一个请求等待加入去噪 batch 的时间。它是请求延迟的一部分，不是完整的 HTTP 时间，也不是编排器的 `queue_wait_ms`。

| 十二请求 trace 中的观察值 | Dense | MixFusion |
| --- | --- | --- |
| batch 执行次数 | 245 | 93 |
| 每次执行的平均请求数（未按时间加权） | 1.22 | 3.23 |
| 包含不同分辨率的执行 | 0 | 77 |
| 调度器接纳等待，中位数 / 最大值 | 14.33 / 53.08 s | 0.63 / 1.30 s |
| 新请求加入较早的在途请求 | 0/12 | 11/12 |

每次 batch 执行把其成员请求推进一步。表中的平均值因此是 `300 / 245 ≈ 1.22` 和 `300 / 93 ≈ 3.23`：同样的总工作量被分进更少的执行里。吞吐不必按同比例增长，因为这些执行的成本不同。

dense trace 在 211 个调度轮次上有等待请求；打包 trace 在接纳之后没有等待请求。新请求加入了已在途的工作，这正是 Qwen-Image 默认混合阶段设置所允许的。更早接纳也可能意味着与更大的图像共享一步；上面 HTTP 回放测得的端到端延迟正反映了这一点。

打包 trace 命中 **186 次 CFG 计划查找中的 142 次（76.3%）**，44 次重建。[缓存计时实验](#plan-reuse)测量这些布局变化的成本。[原始 trace 与汇总](https://github.com/Bounty-hunter/vllm-project.github.io/blob/916e314079642816d45f9c963f2026df94149723/assets/figures/mixfusion/reproduce/serving-summary.json)记录了 batch 成员和逐请求等待。

<a id="shared-step-time"></a>

更早的接纳也改变了哪些请求共享剩余的去噪步。在一次[单独的阶段插桩 HTTP 回放](#stage-notes)中，每请求去噪时间的中位数从 **6.16–6.18 s 升至 19.80–19.87 s**。每个请求都被计入它加入的每个共享步的完整时长，因此把这些时间相加会重复计算共享步时间。这次运行独立于十二请求 trace 和无插桩 HTTP 回放；其中位数不能与它们合并来分解延迟变化。它揭示了调度权衡：一个请求可以更早进入，然后在共享步中停留更久。按分辨率的 HTTP 结果说明了为什么选择批处理策略时，接纳等待和完成延迟都重要。

[较早的 A100 测量](#earlier-a100)展示了另一规模上的相关权衡。在 batch 上限为八时，吞吐大约提升 **TP=2 下 8.9%**、**TP=4 下 19.3–20.0%**，中位延迟更低，但 **P99 在全部四组对比中均上升**。硬件、并行度、工作负载以及带兼容 shim 的旧运行时都与 H200 设置不同。这些数据集支持在吞吐之外同时审视延迟分布，而不是把它们的百分比当作硬件结论来比较。H200 的按分辨率细分识别出了大图回归；A100 的总体百分位数无法识别是哪些分辨率造成了尾部上升。

<a id="quality"></a>

### 正确性、数值一致性与视觉质量

同样的布局变化也影响 batch 形状、注意力路由和内存步长。我们首先检查打包是否保留样本边界和条件，然后跟随真实模型在完整生成轨迹上的数值行为。

#### 布局检查

在快照 `f56cd71`，聚焦的上游 CPU 套件以 **286 项通过**完成，覆盖原语、钩子、接纳、调度器集成、Qwen-Image 和注意力路由。[命令与实验脚本](https://github.com/Bounty-hunter/vllm-project.github.io/blob/916e314079642816d45f9c963f2026df94149723/README.md)记录了环境和范围。

我们还用独立参考实现测试了生产打包与接纳函数。这些检查使用 CPU float64 张量和 SDPA 参考后端，不使用预训练权重：

| 问题 | 实验 | 观察结果 |
| --- | --- | --- |
| 条件扩展是否保留每个样本的逐 token 计算？ | 比较分块的条件 LayerNorm 与逐样本单独求值 | 最大绝对误差 0 |
| 打包是否保留完整样本注意力？ | 20 个随机种子，图像/文本长度不等；比较分段与掩码路由和独立的逐样本注意力 | 最大绝对误差 6.66×10⁻¹⁶ |
| 另一张图像能影响样本 A 吗？ | 只扰动 B/C 的图像值并比较 A 的输出 | 最大变化 0 |
| 朴素拼接或独立的块内注意力会等价吗？ | 故意去掉样本隔离，或把注意力限制在各块内 | 两个阴性对照在全部 20 个种子上都不一致 |
| GCD 接纳等价于寻找有效的精确因子吗？ | 对 12,288 个小规模用例穷举因子搜索 | 全部一致 |
| 布局复用依赖张量取值吗？ | 固定形状下替换取值；再改变文本长度或移除样本 | 取值变化复用计划；结构变化重建计划 |

在这些参考测试中，条件留在预期样本上，注意力保持在样本边界内。全模型的图像输出仍需自己的检查。[原始布局结果](https://github.com/Bounty-hunter/vllm-project.github.io/blob/916e314079642816d45f9c963f2026df94149723/assets/figures/mixfusion/reproduce/layout-results.json)包含输入和解析计数。接下来我们检验真实模型在完整生成轨迹上使用 BF16 内核的行为。

#### PSNR 在这里衡量什么

我们从相同的编码提示词和噪声出发，对相同请求状态的独立克隆运行 20 个去噪步。PSNR 在解码后的 [0,1] 区间 float32 RGB 上、PNG 量化之前计算，用于衡量逐像素一致性。

更高的 PSNR 表示像素值更接近；它不排序提示词符合度或图像质量。例如，两次渲染同一个店面可能产生不同的字样或纹理，但场景仍然可辨。这种差异是否可接受需要任务级评估。我们保留 **25 dB 作为历史数值参考**，用于与早期 PR 检查对比，而不是经过验证的视觉质量阈值。归档保留了每个观察值及其原始 `meets_prior_25db_gate` 标志。

| 初始四图布局 | 最终图像 PSNR，样本 0–3 | ≥25 dB 的样本数（参考） |
| --- | --- | --- |
| 混合网格，MixFusion 对 dense | 39.57, 32.01, 37.18, 29.43 dB | 4/4 |
| 四张 768² 图像，MixFusion 对 dense | 23.54, 34.13, 23.92, 30.19 dB | 2/4 |

即使图像尺寸相同，切换到打包路径也可能改变最终输出。因此扩展检查同时覆盖混合与同质布局。

![历史数值参考之上与之下示例的 dense 与 MixFusion 输出，差异已放大。](https://vllm.ai/blog-assets/figures/mixfusion/quality-pairs.webp)

*图 7. 每种布局的样本 0，使用相同提示词和初始噪声。差异放大四倍以便观察。*

#### 区分可重复性、batch 敏感性与视觉质量

[dense batch 大小与重复对照](https://github.com/Bounty-hunter/vllm-project.github.io/blob/916e314079642816d45f9c963f2026df94149723/assets/figures/mixfusion/reproduce/review-controls.json)把可重复性与 batch 敏感性分开。在同一个已加载进程内重复任一配置，每一步都产生相同的预测、潜变量和 RGB。把普通 batch-4 切换为单请求会改变输出，即使没有 MixFusion 也一样。下面的扩展对比在相同输入上检验这两种批处理变化。

随后我们固定[八个提示词、两组种子和两种布局](https://github.com/Bounty-hunter/vllm-project.github.io/blob/916e314079642816d45f9c963f2026df94149723/assets/figures/mixfusion/reproduce/extended-protocol.md)，每种模式追加运行 **32 张图像**。每个分支从相同编码输入的独立状态/调度器克隆出发。SSIM 补充了局部图像相似度测量，使用 float RGB 和 11×11 高斯窗口。

| 追加对比 | ≥25 dB 的样本数（参考） | PSNR，最小 / 中位 | SSIM，最小 / 中位 |
| --- | --- | --- | --- |
| 混合网格：MixFusion 对 dense | 14/16 | 22.15 / 30.11 dB | 0.820 / 0.958 |
| 四张 768²：MixFusion 对 dense batch-4 | 13/16 | 17.28 / 31.09 dB | 0.747 / 0.973 |
| 四张 768²：dense 单请求对 batch-4 | 15/16 | 16.63 / 30.50 dB | 0.684 / 0.969 |

dense 对照在一个店面/种子用例上达到 16.63 dB，该用例在同质 MixFusion 对比中也低于参考线。另有两种 MixFusion 用例低于参考线，而它们的 dense 对照保持在线上。两种批处理变化都值得研究；dense 的敏感性并不能解释掉 MixFusion 的额外差异。全部[成对观察](https://github.com/Bounty-hunter/vllm-project.github.io/blob/916e314079642816d45f9c963f2026df94149723/assets/figures/mixfusion/reproduce/quality-results.json)均已保留。

![相对 25 dB 的追加图像 PSNR 分布，以及自然与同输入回放下的首步块误差。](https://vllm.ai/blog-assets/figures/mixfusion/extended-validation.svg)

*图 8. 左：单个样本与历史数值参考。右：相对 dense 的首步图像流误差；四张图像与两个 CFG 分支的中位数和范围。向每个块提供 dense 输入，把局部差异与误差传播隔离开来。*

#### 数值差异从哪里进入

对全部 60 个块的插桩发现，首块的输入、调制、归一化和图像/文本 QKV 投影完全相同；最早的差异出现在联合注意力内部。向每个打包块提供对应的 dense 输入能大幅减少后续误差，说明局部差异沿自然轨迹传播。

我们还发现，相同的注意力值在内存布局不同时可能产生略有差异的投影输出。[注意力与投影重放](#numerical-notes)隔离了这些影响，把调查范围缩小到注意力算术和投影布局。

**视觉质量评估仍是开放问题。** 下一步是在代表性流量上对提示词符合度、伪影和成对偏好做盲评，并配合数值回归套件。我们尚未进行该评估，也未对照它验证任何感知指标。这里的四十对图像是诊断证据；[早期快照与阈值](https://github.com/Bounty-hunter/vllm-project.github.io/blob/916e314079642816d45f9c963f2026df94149723/README.md)仍保留在归档中。

<a id="trying-mixfusion"></a>

## 在服务中试用 MixFusion

要为某个服务评估 MixFusion，请固定 batch 上限、并发和流量组合。既比较总吞吐，也按分辨率比较延迟，再对照服务的质量要求评估成对输出。H200 结果说明按分辨率细分值得做：小图更快完成，而大图变慢了。

### 配置

[vLLM-Omni v0.34.0](https://github.com/vllm-project/vllm-omni/releases/tag/v0.34.0) 包含 MixFusion 合并；按照该版本的安装说明即可尝试下面的命令。我们的实验使用较早的实现快照 `f56cd71`，其 vLLM 依赖为 **0.33.0**。[复现说明](https://github.com/Bounty-hunter/vllm-project.github.io/blob/916e314079642816d45f9c963f2026df94149723/README.md)记录了确切环境。

```bash
vllm serve Qwen/Qwen-Image --omni --port 8091 \
  --enable-mixfusion \
  --max-num-seqs 8 \
  --mixfusion-min-chunk-tokens 256 \
  --mixfusion-max-chunks 128
```

`--enable-mixfusion` 会同时启用步执行，因此这里不需要 `--step-execution`。最小块长度 256 和最大块数 128 是默认值。这个示例允许八条并发序列；块阈值控制布局接纳，而内存容量仍需针对目标工作负载核对。

一个有用的首选测试，是示例中用到的 1024×1024、1024×768 和 768×1024 组合，其余设置保持兼容。该命令允许八条序列；请使用四条以对齐我们 H200 对比中的 batch 上限。

### 支持的组合

在 `f56cd71`，Qwen-Image 集成以及公共的[请求接纳](https://github.com/vllm-project/vllm-omni/blob/f56cd7103dfbded4c39e1ffb5404b484fed376fa/vllm_omni/diffusion/mixfusion/request.py)与[运行时检查](https://github.com/vllm-project/vllm-omni/blob/f56cd7103dfbded4c39e1ffb5404b484fed376fa/vllm_omni/diffusion/mixfusion/setup.py)支持以下配置：

| 方面 | 范围 |
| --- | --- |
| 当前模型适配与输入 | Qwen-Image 文生图，包括负提示词和多图；参考图、编辑和用户提供潜变量的请求保持 dense 执行 |
| 执行模式 | 步执行；请求级开关不会在请求执行模式下启用混合分辨率批处理 |
| 并行 | 序列并行或 CFG 并行大于一时打包不可用；顺序真 CFG 不同于 CFG 并行 |
| 运行时配置 | `zero_cond_t`（模型独立的零时间步条件路径）、流水线 `attention_kwargs` 或打包路径上的不兼容钩子会使打包不可用 |
| 配置冲突 | 服务级 MixFusion 与 `diffusion_kv_mode=paged_scheduler` 冲突，并对不支持的流水线拒绝启用 |
| batch 兼容性 | 其他兼容性字段与步阶段调度规则仍然生效 |

下一步实现工作是稳定注意力和投影布局间的数值行为、让编译可靠，并添加同质 dense 快速路径。共享运行时已经就位；扩展模型支持现在意味着适配并验证每个模型的边界。

## 实现与测量说明

[测量数据包](https://vllm.ai/blog-assets/figures/mixfusion/measurement-data.zip)与本文一起保存了原始 JSON 结果、后续算子测量与时间线事件、实验协议以及 SHA-256 清单。下面的详细链接会打开固定作者归档中的单个文件；可下载副本不依赖该 fork 持续可用。复现脚本和历史快照保留在链接的归档中。

<a id="model-declaration"></a>

### Qwen-Image 的模型声明

这是共享运行时使用的声明。根条目设置资格要求；其余条目标明输入、位置和条件边界。

```python
_mixfusion_plan = {
    "": MixFusionRoot(
        request=MixFusionImageRequest(default_true_cfg_scale=4.0),
        disabled_if=("zero_cond_t",),
        required_inputs=("img_shapes", "txt_seq_lens"),
        unsupported_inputs=("image_latents",),
    ),
    "image_rope_prepare": MixFusionChunkOutputs(
        per_request_args=("hidden_states", "img_shapes"),
        outputs=(
            ChunkedOutput(seq_dim=1),
            ChunkedOutput(seq_dim=0),
            PerRequestOutput(),
        ),
    ),
    "transformer_blocks.*.img_mod": MixFusionExpandRows(),
    "norm_out": MixFusionExpandArg(arg_name="conditioning_embedding"),
}
```

两个具体边界说明了这种复用的含义。每个 Qwen-Image 块的 `img_mod` 产生以样本为条件的调制参数；声明 `MixFusionExpandRows()` 会按块所有权重复这些输出行，因此现有的 scale/shift 广播仍然有效。在输出端，`norm_out` 接收一个 `conditioning_embedding`；`MixFusionExpandArg` 把该参数扩展到与块行匹配。平面路径在这两个边界都需要等价的样本到 token 分段映射。这份声明让这些适配显式化，而无需重写模块。

<a id="h200-method"></a>

### H200 环境与步计时

实验使用源码 `f56cd71`、PyTorch 2.14.0+cu130、vLLM 0.33.0、Diffusers 0.40.0、cuDNN 9.24、eager BF16、FlashAttention、TP=1 和顺序真 CFG=4。两种模式使用相同的 Qwen-Image 权重；全部 27 个模型组件文件都与修订 `75e0b4be04f60ec59a75f475837eced720f823b6` 一致。[原始结果与检查点哈希](https://github.com/Bounty-hunter/vllm-project.github.io/blob/916e314079642816d45f9c963f2026df94149723/README.md)另行提供。

两种模式都允许四张图像。dense 对照按原始高宽把兼容请求分组：混合场景四组，同质场景一组。每种模式两次预热前向之后，我们交替执行顺序采集六个样本。计时包括步 batch 构建、驱动器校验和两次 CFG 前向，测量前后做设备同步。不包括提示词编码、调度器更新、VAE 解码、HTTP 和排队。这是执行实验，不是服务吞吐结果。

<a id="http-method"></a>

### HTTP 工作负载与计时

我们把实验扩展到 `f56cd71` 的真实 HTTP 路径，使用相同的检查点和运行时，TP=1，两种模式 batch 上限和客户端并发均为四。每侧回放 32 个请求：512²/20 步五个、768²/20 步十个、1024²/25 步十四个、1536²/35 步三个。请求顺序以种子 42 打乱；图像种子为 6711+i。每侧之前重启服务器，排除四个两步预热，第二轮调换模式顺序。E2E 从 HTTP 派发开始计，不含单独记录的客户端信号量等待。吞吐为完成请求数除以整个回放窗口。

<a id="stage-notes"></a>

### 共享去噪时间如何计数

一次单独的[插桩回放](https://github.com/Bounty-hunter/vllm-project.github.io/blob/916e314079642816d45f9c963f2026df94149723/assets/figures/mixfusion/reproduce/serving-results.json)完成了 128 个请求，两轮吞吐分别为 0.1533 → 0.1623 和 0.1509 → 0.1623 requests/s。其 profiler 会在模块周围同步，因此上面的无插桩运行才是主要的服务对比。

[每请求去噪结果](#shared-step-time)已与上面的调度器 trace 一起讨论。VAE 解码中位数保持在 71–72 ms 左右；峰值**预留**内存为 64.11 → 64.34 GiB，与执行表中的已分配内存不同。

响应中的 `queue_wait_ms` 衡量编排器从入队到处理的时间，这里中位数低于 0.4 ms。十二请求 trace 直接测量扩散调度器的接纳。

<a id="chunk-ablation"></a>

### 最大的精确块总是更快吗？

我们固定预训练 DiT 权重、合成潜变量、文本张量和完整样本注意力，然后对图像长度 4096、3072 和 3072 强制使用三个精确因子。这是内部适配器消融，不是公开的块大小配置。我们排除了更改布局后的第一次调用，并轮换测量顺序。

| 块长度 | 块行数 | 单次前向中位数，六个样本 | 相对 GCD 布局的最大输出差异 |
| --- | --- | --- | --- |
| 256 | 40 | 327.46 ms | 0 |
| 512 | 20 | 326.28 ms | 0 |
| 1024（GCD） | 10 | 327.43 ms | 0 |

三种布局的输出完全相同。计时区间重叠，中位数差异不到 0.4%，分不出高下。GCD 在无填充的前提下最小化行数；要选最快的内核形状需要单独搜索。我们没有对优化的平面实现做基准测试。

<a id="mechanism-method"></a>

### 算子与时间线后续

独立算子测试使用预训练 block-0 权重和固定的合成 BF16 输入。其四个组在原始规模下分别含 `[1024, 3072, 3072, 4096]` 个 token；扫描将这些长度一起缩放。连续输入视图在计时之外准备。每个隔离 graph 把算子重复四次；表格把其 CUDA 事件区间除以四，并报告二十个交替对的中位数。这些区间仍包含内核之间的设备调度。eager 墙钟/事件计时与输出检查见数据包。

| 算子 | 图像 token 总数 | 隔离 graph 区间，独立 → 合并 | 有效 GEMM TFLOPS，独立 → 合并 |
| --- | --- | --- | --- |
| QKV | 704 | 0.089 → 0.069 ms | 449.9 → 577.7 |
| MLP | 704 | 0.269 → 0.160 ms | 394.8 → 663.1 |
| QKV | 2,816 | 0.237 → 0.209 ms | 672.9 → 762.1 |
| MLP | 2,816 | 0.730 → 0.668 ms | 582.7 → 636.9 |
| QKV | 11,264 | 0.977 → 0.946 ms | 652.9 → 674.4 |
| MLP | 11,264 | 2.758 → 2.659 ms | 616.6 → 639.6 |
| QKV | 22,528 | 1.961 → 1.895 ms | 650.4 → 673.1 |
| MLP | 22,528 | 5.547 → 5.375 ms | 613.3 → 632.8 |

小 token 数下更大的收益说明，相同的 FLOP 无法预测相同的运行时间。有效 GEMM FLOP 为 `2 * total_tokens * sum(matrix_weight_elements)`；MLP 区间还包含 GELU 和偏置，其 FLOP 未计入该分子。热身 block-0 重放不同于遍历全部 60 层，因此这些数值不是全步收益的分解。分组与合并输出在这些测试输入上完全一致。

全步后续复用原始提示词、种子、输入哈希、BF16、eager 执行、TP=1 和顺序 CFG。每种模式预热三次，然后在十二个无插桩对上反转顺序。第二个进程用 Nsight Systems 2026.1.3 采集三对，禁用 CUDA/NVTX 追踪和 CPU 采样。发布的仅活动 SQLite 保留了重算并集、间隙和内核数所需的全部时间戳；第一次采集未被丢弃。两个进程间的源码、模型和输入元数据一致。未采集 Nsight Compute 计数器，因此这些测试不能推出任何 Tensor Core 或带宽利用率的结论。

<a id="compiler-notes"></a>

### 编译与 graph 覆盖

区域编译生成了内核，但触发了 Dynamo 的八次重编译上限，涉及一个 `img_mod.forward` 钩子包装的 guard。一个全新的仅打包进程也记录到 graph 断裂并触达上限。因此[编译记录](https://github.com/Bounty-hunter/vllm-project.github.io/blob/916e314079642816d45f9c963f2026df94149723/assets/figures/mixfusion/reproduce/compile-mixfusion-results.json)不能确立全编译性能。在此版本，即使 dense 接纳也会挂载钩子。`diffusion_use_graph=True` 也让该 Qwen-Image 流水线停留在 eager 模式，没有去噪 graph runner。所有报告的加速都适用于 eager 执行。

<a id="plan-reuse"></a>

### batch 更替下的计划复用

`pack_inputs` 中表观的 **92.9 ms** 包含 GPU 等待，**计划构建为零次**。在调用前同步把等待移到外面；缓存命中的主机时间变为 **0.09–0.21 ms**。这改变的是归因，不是计算量。

[更替实验](https://github.com/Bounty-hunter/vllm-project.github.io/blob/916e314079642816d45f9c963f2026df94149723/assets/figures/mixfusion/reproduce/turnover-results.json)证实，在固定形状和文本长度下替换取值会复用计划。改变正提示词长度会重建该 CFG 分支；移除或恢复请求会重建两个分支。每个分支只保留其最后一个布局。在前序 GPU 工作已同步的情况下，主机时间中位数为**命中 0.13 ms、未命中 0.95 ms**。这些测量刻画复用行为；它们不是额外的服务加速。

<a id="earlier-a100"></a>

### 较早的 A100 结果

[PR #6711 报告的](https://github.com/vllm-project/vllm-omni/pull/6711)张量并行测量在两种模式都保留 `--step-execution --max-num-seqs 8` 的情况下比较 MixFusion 开关。关闭的一侧仍可对兼容的同分辨率请求做批处理。该 PR 还包含一组 batch 上限不同（一比八）的 H200 对比；此处未收录。

这些较早的运行使用两块或四块 A100-SXM4-80GB GPU，batch 上限和并发为八，每种模式每轮 64 个请求。它们使用较旧的代码快照和本地服务兼容 shim，因此是与 H200 运行分开的数据集。[环境、shim 与工作负载](#a100-method)记录在下文。

以下数值为 **MixFusion 关闭 → 开启**。吞吐为成功请求数除以客户端测量窗口。E2E 延迟从 HTTP 派发到响应解析，不含客户端信号量等待；百分位数使用 NumPy 线性插值。

| 配置 | 吞吐，requests/s | E2E P50，秒 | E2E P99，秒 |
| --- | --- | --- | --- |
| TP=2，第 1 轮 | 0.1014 → 0.1104 | 76.20 → 62.86 | 123.55 → 128.79 |
| TP=2，第 2 轮 | 0.1014 → 0.1104 | 76.12 → 62.92 | 123.60 → 129.94 |
| TP=4，第 1 轮 | 0.1437 → 0.1724 | 53.51 → 39.96 | 81.90 → 82.45 |
| TP=4，第 2 轮 | 0.1444 → 0.1723 | 53.13 → 40.52 | 81.95 → 83.39 |

![PR 报告的 A100 吞吐与 P99 延迟：MixFusion 关闭与开启，TP=2 和 TP=4，各两轮。](https://vllm.ai/blog-assets/figures/mixfusion/a100-toggle.svg)

*图 9. PR #6711 在测试快照 `4739d95` 的报告结果，两种模式 batch 上限均为八，使用相同的评估 shim。这些是该表报告的测量，不是为本文新运行的。*

吞吐大约提升 TP=2 下 8.9%、TP=4 下 19.3–20.0%，中位延迟更低，但 **P99 在全部四组对比中均上升**。总体数据无法区分更长的共享步、长请求占用槽位和 FIFO 阻塞的影响。工作负载包含六个 35 步的 1536² 请求，因此按分辨率的 trace 尤其有用。两轮回放了相同的工作负载。

<a id="a100-method"></a>

### 较早的 A100 设置

**环境与范围。** 张量并行运行在 NVIDIA A100-SXM4-80GB GPU 上使用 Qwen-Image，BF16、FlashAttention、顺序真 CFG 4.0，两种模式均为 eager 执行。TP=2 用两块 GPU，TP=4 用四块。被测代码树为 [`4739d95`](https://github.com/vllm-project/vllm-omni/tree/4739d95ed9938361e4cb4bc6081d04bbf601fe70)，早于最终 PR 头。环境使用 vLLM 0.29.0，配合一个本地服务 shim 桥接该树的 0.33 API 导入。由于容器共享内存限制为 64 MB，同一 shim 还把扩散 MessageQueue 配置为 1 MiB × 2 块，并将其共享内存等待限制为 2 秒。这些是该评估环境的测量，不是未经修改的发布配置。

**工作负载与方法。** 每侧回放 64 个请求：512²/20 步十个、768²/20 步二十个、1024²/25 步二十八个、1536²/35 步六个。官方服务基准使用 HTTP `/v1/chat/completions`，客户端并发八、不限请求速率、负提示词、扩散种子 1234、工作负载种子 42。并发八的八个两步预热请求被排除。MixFusion 使用最小块长度 256 和最大块数 128。每侧之前重启服务器；第二轮反转执行顺序。所有侧都以 64/64 请求完成，无失败。

<a id="numerical-notes"></a>

### 注意力与投影诊断

在[同 QKV 重放](https://github.com/Bounty-hunter/vllm-project.github.io/blob/916e314079642816d45f9c963f2026df94149723/assets/figures/mixfusion/reproduce/attention-results.json)中，匹配 QK/RoPE 路径使有效 Q/K/V 张量完全相同。定长与 varlen FlashAttention 随后在正 CFG 分支上精确一致，但在负分支上相差约 0.10% 的相对 RMSE。两者与 FP32 数学 SDPA 的差异约为 0.20–0.23%；仅凭这一点不能断定某个 BF16 内核有缺陷。

[投影重放](https://github.com/Bounty-hunter/vllm-project.github.io/blob/916e314079642816d45f9c963f2026df94149723/assets/figures/mixfusion/reproduce/projection-results.json)揭示了第二个因素。相同的正分支注意力值以不同步长进入图像投影：含文本 token 空隙的 dense 切片为 `[7151616, 3072, 1]`，恢复后的打包图像为连续的 `[7077888, 3072, 1]`。投影输出相差 0.278–0.281% 的相对 RMSE；把两个输入都变为连续可消除这一局部差异。这是诊断，不是经过验证的全轨迹修正。

## 相关工作

[MixFusion: A Patch-Level Parallel Serving System for Mixed-Resolution Diffusion Models](https://doi.org/10.1145/3774934.3786420)（Desen Sun、Zepeng Zhao 和 Yuke Wang，PPoPP 2026）研究了带缓存管理、SLO 感知调度和在线延迟预测的图块级服务。本文评估的 vLLM-Omni 实现覆盖块布局与步批处理部分，采用 FIFO 接纳和显式块约束。

核心实现记录在 [PR #6711](https://github.com/vllm-project/vllm-omni/pull/6711)。在其最终头节点，主要入口是[整 batch 块检查](https://github.com/vllm-project/vllm-omni/blob/f56cd7103dfbded4c39e1ffb5404b484fed376fa/vllm_omni/diffusion/mixfusion/scheduling.py)、[打包注意力路由](https://github.com/vllm-project/vllm-omni/blob/f56cd7103dfbded4c39e1ffb5404b484fed376fa/vllm_omni/diffusion/mixfusion/packed_attention.py)和 [Qwen-Image 模型声明](https://github.com/vllm-project/vllm-omni/blob/f56cd7103dfbded4c39e1ffb5404b484fed376fa/vllm_omni/diffusion/models/qwen_image/qwen_image_transformer.py)。
