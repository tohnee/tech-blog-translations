---
title: "vLLM x Novita AI：Chord——面向 Kimi K2.x 的更快 INT4 MoE，H200 上最高 1.3x，未调优 B300 上 2.15x"
title_en: "vLLM x Novita AI: Chord, Faster INT4 MoE for Kimi K2.x. Up to 1.3x on H200, 2.15x on Untuned B300"
date: 2026-09-15
source: https://vllm.ai/blog/2026-09-15-novita-chord-w4a16-moe
crawled: 2026-12-22
translated: 2026-12-22
---

# vLLM x Novita AI：Chord——面向 Kimi K2.x 的更快 INT4 MoE，H200 上最高 1.3x，未调优 B300 上 2.15x

> 原文：[vLLM x Novita AI: Chord, Faster INT4 MoE for Kimi K2.x. Up to 1.3x on H200, 2.15x on Untuned B300](https://vllm.ai/blog/2026-09-15-novita-chord-w4a16-moe) · vLLM 博客

作者：Novita AI 和 vLLM 团队

[#performance](https://vllm.ai/blog/tags/performance)[#quantization](https://vllm.ai/blog/tags/quantization)[#moe](https://vllm.ai/blog/tags/moe)[#hardware](https://vllm.ai/blog/tags/hardware)

## TL;DR

[Novita AI](https://novita.ai) 开源了 [Chord](https://github.com/novitalabs/chord)，一个高性能 W4A16 MoE CUDA 算子，面向 BF16 激活、INT4 权重和 group-32 缩放。它为 Kimi K2.x 服务形状构建，其 indexed 路径暴露了 Humming 兼容的 `humming` 导入根，在兼容的 vLLM 版本上用 `--quantization humming` 选择。分组算子与 vLLM Humming 后端的集成仍在进行中。

以每层为单位、对照公开 Humming 的对应路径测量：

- **H200 EP8 预填充提升 1.11–1.20x**，**H200 TP8 单实例服务提升 1.17–1.33x**。
- **H200 EP8 解码提升 1.16–1.24x**，down 阶段达到 1.31x。
- **B300 EP8 解码提升 1.81–2.15x**，对照的是 Humming 默认、未调优的配置策略。
- 分组的 H200 EP8 预填充与解码路径分别为 **1.00–1.31x 和 1.16–1.35x**；同样的表格在 EP16 上测得 1.18–1.34x，EP32 上 1.13–1.30x。

![公开 Humming 与 Chord 在六个所测服务场景下、逐调用延迟随 token 数变化的对比；越低越好](https://vllm.ai/blog-assets/figures/2026-09-15-novita-chord-w4a16-moe/benchmark-light.svg)

公开 Humming 与 Chord 在六个所测服务场景下、逐调用延迟随 token 数变化的对比；越低越好

![公开 Humming 与 Chord 在六个所测服务场景下、逐调用延迟随 token 数变化的对比；越低越好](https://vllm.ai/blog-assets/figures/2026-09-15-novita-chord-w4a16-moe/benchmark-dark.svg)

公开 Humming 与 Chord 在六个所测服务场景下、逐调用延迟随 token 数变化的对比；越低越好

*图 1. 与公开 Humming 在六个所测场景下的逐调用延迟对比，越低越好。每个面板请单独解读：B300 解码面板对照的是未调优的 Humming 默认值，因为公开 Humming 没有 SM100/SM103 调优表，而每个 H200 面板都是调优对调优。图表来自 [Chord 仓库](https://github.com/novitalabs/chord)；完整表格见 [docs/performance.md](https://github.com/novitalabs/chord/blob/main/docs/performance.md)。*

这些数字背后的想法是：一个 W4A16 MoE kernel 不可能对所有请求都是最优的。每个专家被路由到的 token 数在预填充和解码之间相差若干个数量级，而正是这个量——不是总 token 数——决定哪种调度获胜。Chord 根据它实际拿到的形状来选择调度。

这些是 kernel 级测量，并不承诺每个负载都有同样的端到端收益。完整表格、形状定义与计时方法见 [docs/performance.md](https://github.com/novitalabs/chord/blob/main/docs/performance.md) 和 [docs/benchmarking.md](https://github.com/novitalabs/chord/blob/main/docs/benchmarking.md)。本文的代码和 kernel 表针对的是 [`7ca91d8`](https://github.com/novitalabs/chord/commit/7ca91d84a66baea66181af99bab6aace04d39589)（2026 年 9 月 14 日）。

## 两个 kernel 家族

当前 `main` 分支包含两个独立家族：

- **`indexed`** 是源自 Humming 的路径。它消费 vLLM 的 `sorted_ids`/`expert_ids`/`num_tokens_padded` 路由，覆盖 H200 EP8 预填充、H200 TP8 单实例服务、H200 EP8 解码以及 B200/B300 EP8 解码。
- **`grouped_contiguous`**（预填充）和 **`grouped_masked`**（解码）是第二个源自 DeepGEMM 的 SM90 家族。它们消费分组路由（`m_indices` 或 `expert_layout`），并使用另一种打包权重布局。

## vLLM 集成

安装该包并选择现有的 Humming 后端：

```
pip install git+https://github.com/novitalabs/chord.git
# Do not co-install inclusionAI/humming: Chord intentionally owns that import name (for indexed path, grouped integration is WIP).

vllm serve <kimi-k2.x-int4-model> --quantization humming
# or select moe_backend="humming" in the vLLM configuration
```

该发行版同时提供 `chord` 和 `humming` 两个模块根。vLLM 的惰性 facade 会解析 `humming.{dtypes,config,layer,schema,utils.weight}`；在带有下述 WNA16 group-scale 支持的分支上，默认 indexed 路径可以直接使用这套现有集成，无需 Chord 专属的框架补丁。自带的 schema 支持 uint4、group-32、BF16 缩放以及 Kimi K2.x 使用的 compressed-tensors 打包量化 INT4 group-32 checkpoint 格式；不支持的量化方案会在加载时报错，而不是悄悄选错 kernel。

**与 vLLM Humming 后端的分组集成是 WIP。** 独立分组算子 API 如下所示。
TP8 仍使用 indexed 的 `h200_tp8` profile，因为一份 TP8 权重必须同时服务两个阶段。

其他部署细节：

- profile 选择会从框架传入的投影形状中恢复 EP8 还是 TP8；indexed profile 不需要 Chord 专属的分片参数。分组 profile 仅支持 EP，在 SM90 上支持 EP8/EP16/EP32。
- 在禁用可信路由校验时，indexed 快速路径可以直接消费 vLLM 过量分配的 `moe_align_block_size` 缓冲区，而无需把路由数量回读到主机，因此仍可被 CUDA Graph 捕获。分组路径同样使用 CUDA 路由张量，而 `valid_shape_m`/`expected_m` 是 Python 侧的启发式输入。
- 显式选择 Humming（`moe_backend="humming"` 或 `--quantization humming`）；vLLM 的自动 WNA16 优先级可能先选别的后端。保持 `VLLM_HUMMING_USE_F16_ACCUM` 和 `VLLM_BATCH_INVARIANT` 关闭，因为两个后端都没有实现这些计算选项。
- 默认集成请把 `VLLM_HUMMING_MOE_GEMM_TYPE` 保持在 indexed 行为。早于 [#48918](https://github.com/vllm-project/vllm/pull/48918) 中通用 WNA16 group-scale 支持的 vLLM 分支，可能需要把 group-32 的键加入 `_supports_quant_scheme`。

## kernel 优化

### indexed kernel

indexed 家族派生自公开 [`inclusionAI/humming`](https://github.com/inclusionAI/humming) 提交 [`4351af3`](https://github.com/inclusionAI/humming/commit/4351af3a8fcdce1a8dee50104ba49566af2427fb)。下面的工作负载区间催生了不同的 kernel profile，在权重打包之前选定：

![](https://vllm.ai/blog-assets/figures/2026-09-15-novita-chord-w4a16-moe/shape-regime.svg)

*图 2. 典型的预填充与解码负载。9–15 行/专家的标注展示的是一个解码测试用例；80 token/专家是预填充 block-M 的启发式阈值。二者都不构成运行时的预填充/解码切换：profile 与权重布局在模型加载时固定，token 数只在每个 profile 内部调节调度。*

#### H200 预填充与 TP8

- **批量 `wait<1>` WGMMA 流水线。** 一个 WGMMA 组保持在飞，同时下一次加载和反量化继续进行，在已发布的扫描中，gate/up 提升约 3–6%，down 提升 1–5%。输出逐位一致；机制在下文描述。
- **按每专家 token 数选择 block-M。** indexed MoE 的填充和寄存器压力由每专家被路由 token 数（`tok_e`）决定，而不只是总路由 M。H200 EP8 解析器对该量建模，并为 TP8 保留另一组更扁平的窗口。
- **有界的 2-CTA/SM 窗口。** 对于一个 CTA 已经延迟受限的中等尺寸 tile，一个 128 寄存器的 launch 上限提高了驻留 warp 数并隐藏 `cp.async` gather 与反量化。该策略只应用于所测的 block-M/block-N 窗口；窗口之外保留原本的占用率选择。
- **形状感知的 stream-K 门控。** 中等 K 的 down 投影在普通 M×N 网格已填满时禁用 stream-K，避免切分/归约开销。深 K 的 gate/up 和 TP8 投影特有的交叉点则保留它有帮助的部分。

`tok_e` 规则刻意简单以便解释，但专用于该 MoE 形状。在每专家被路由 token 数大致低于 80 时，解析器保留基线的 block 数搜索；高于该点时，它围绕每个专家填充后的行数和寄存器上限来设定 `block_m`。TP8 使用更扁平的窗口，因为其中间维度较窄，能填满一个 SM 的 N tile 更少：

```
# Conceptual form of the H200 EP8 indexed prefill heuristic.
tok_e = routed_m / num_experts
if tok_e < 80:
    block_m = argmin_total_blocks(sampled_routing)
else:
    block_m = fit_padded_expert_rows(tok_e, max_block_m=176)
```

WGMMA 主循环还批量管理其异步依赖。它不再等待每个指令组，而是在一次 warp-K 迭代后 commit，并让一个组保持在飞，同时下一次共享内存加载和 INT4 反量化开始：

```
# Simplified steady state; prologue and stage management omitted.
for warp_k in K_tiles:
    load_next_packed_weights_and_scales()  # shared memory -> registers
    issue_wgmma_for_iteration(warp_k)
    commit_group()
    wait_group<1>()     # one group may remain in flight
    dequantize_next_in_alternate_buffer()  # dequant + group scale
epilogue:
    wait_group<0>()
```

双缓冲的权重寄存器让下一次加载和反量化与未完成的 WGMMA 组重叠。累加器直到 epilogue 才被消费，最终的排空仍会等待所有未完成的 WGMMA 操作。

#### H200 与 Blackwell 的 indexed 解码

在每专家只有少量被路由行时，WGMMA 路径受 barrier 限制。解码 profile 交换了 MMA 操作数，让反量化后的权重占据 MMA-M 操作数，使用 `m16n8k16`，并支持 block-M 为 8 的 4 CTA/SM。半静态的 token-tile 调度在 9–15 token/专家时测得 186 µs，而全动态调度为 216 µs。把「先减后乘」的反量化融合进 nibble 提取，保持了未融合的 BF16 舍入顺序。同一个 MMA 指令家族也为 SM100/SM103 编译；更大的 Blackwell 解码形状使用更宽的非交换 MMA tile。这些 token 数不需要 tcgen05 kernel。

### SM90 分组 kernel

分组后端是另一个 kernel 家族，不是 indexed kernel 的别名。它将 DeepGEMM 的 Hopper GEMM 基础设施针对 W4A16 特化，并适配到 Chord 的 JIT 和 launcher。两种模式都使用 TMA、warp 特化的 WGMMA 和 group-32 反量化，但它们的路由和物理权重布局不同：

![](https://vllm.ai/blog-assets/figures/2026-09-15-novita-chord-w4a16-moe/row-layouts.svg)

*图 3. 填充在哪里。indexed 让激活不填充；其路由索引携带填充哨兵。contiguous 把每个专家填充到 128 行边界；masked 为每个专家预留固定的行预算。*

- **contiguous 预填充：** 行按专家拼接，填充到 128 行边界，并伴随 `m_indices`（`int32`，填充为 `-1`）。输入是 `[m, K]`；打包器使用 BLOCK_K=64 的按位置换 INT4 缓冲，并把缩放转置为 `[G, K/32, N]`（N 连续）。
- **masked 解码：** 激活有固定的每专家行预算（`[G*max_m, K]` 或 `[G, max_m, K]`），`masked_m`/`expert_layout` 携带有效计数。其打包器使用 `BLOCK_K=128`；启发式从每专家期望 token 数选择 `BLOCK_M`，按 wave 占用率门控 `BLOCK_N`，并调优缓冲 K 的级数。

> 分组算子入口（仅 Chord API）：

```
from chord_kernels import contiguous, masked
from chord_kernels.operator import pack_w4a16_grouped

# weight: unsigned INT4 codes [G, N, K]; scale: BF16 [G, N, K/32]
prefill_weight = pack_w4a16_grouped(weight, scale, mode="contiguous")
prefill_out = contiguous(a2, prefill_weight, m_indices)  # [m, N]

decode_weight = pack_w4a16_grouped(weight, scale, mode="masked")
decode_out = masked(a3, decode_weight, masked_m, expected_m)  # [G*max_m, N]
```

这里 `expected_m` 是用于 launch 选择的正 Python 整数；`masked_m` 保存权威的每专家有效计数。即使 `a3` 是三维的，masked 输出也是扁平的，消费者必须忽略超出每个专家有效计数的行。

模式记录在准备好的权重中并在分发时检查，因此不小心把预填充打包的权重喂给解码 kernel 会响亮地失败。分组分发拥有 SM90 布局搜索，不接受 indexed 的 `block_m` 或 `tuning_config` 覆盖。kernel 解析和 cubin 加载按描述符（以及 `CHORD_W4A16_*` 调优覆盖）记忆化，消除了小规模解码 launch 中测得约 30 µs 的重复主机侧搜索。

分组主循环是持久化的且 warp 特化：一个生产者 warpgroup 用 TMA 暂存激活、打包权重和缩放 tile，而消费者 warpgroup 执行 WGMMA 并写出 BF16 结果。前向路径看到的是已经置换过的 INT4 字节和 MN 主序的缩放，缓存的描述符把每个 `(mode, M, N, K, expert_count)` 形状映射到它的 cubin，不再在每次解码调用时重复布局搜索。

分组启发式有几个专属于 W4A16 负载的选择：

- **网格足够大时 contiguous 预填充使用 BM128/BK64。** BM128 把 INT4 反量化和缩放提升分摊到更多行上，而 BK64 让每个流水级足够小，可以在共享内存中留下多个级的空间。小的拼接问题会回退到 BM64，让 M tile 仍能填满 SM；BM128/BK128 会消耗过多共享内存并使流水线崩溃。
- **masked 解码的 BM 由 K 和期望路由尾部决定。** 一个 masked 组可能溢出到第二个 M tile，而那会重读整个 K 维。因此对深 K 的 gate/up，启发式覆盖约 `1.3 * expected_m` 行以避免重读。对短 K 的 down，额外一遍更便宜，所以更精简的 `ceil(1.25 * expected_m, 8)` tile 给流水级留下更多空间。
- **masked 的 BN 是 wave 感知的。** BN256 改善反量化分摊，但只有在存在足够多 N tile 让机器忙碌时才有帮助。解析器对未填满的 wave 保持 BN128（包括窄的 EP32 gate/up 场景），对短 K down 上的大 BM 也保持 BN128。深 K 的 gate/up 在足够多 tile 填满机器时仍可使用 BN256。
- **缓冲 K 深度按延迟调优而非最大化。** 解码通常以约 512 个缓冲 K 元素为目标（`512 / BLOCK_K` 级）；大的 masked tile 以约 768 为目标，受共享内存限制。把可用共享内存全部填满会让 barrier 回收更昂贵，却不会改善一个每 SM 一个 block 的解码 launch。

这些规则正是分组不复用 indexed 调优表的原因：分组后端在分发时根据实际模式和形状选择 `(BM, BN, BK, cluster, stages)`。在上文引用的 H200 EP8 范围内，预填充优势在 512 行/专家时收窄，因为两种实现都逼近同一吞吐量上限；tile 与流水线选择在小块和中块时影响最大。

## 测量

kernel 表使用 `triton.testing.do_bench`，在同一 GPU 上把每条 Chord 路径与匹配的公开 Humming 后端比较。indexed 比较使用相同的形状和路由抽样；分组比较匹配每专家行数。运行两个测试套件，可以在支持的 GPU 上把 Chord 的输出与纯 PyTorch 参考对照，并打印其计时表：

```
python tests/test_w4a16_indexed.py
python tests/test_w4a16_grouped.py
```

下面的汇总表把完整表格中 gate/up 与 down 的调用时间相加。加速比为 `Humming (gate_up + down) / Chord (gate_up + down)`；不含路由、激活和通信。

| 场景 | 形状点 | Humming gate\_up + down | Chord gate\_up + down | 层加速比 |
| --- | --- | --- | --- | --- |
| H200 EP8 indexed 预填充 | 2048 token | 701.4 µs | 587.9 µs | 1.19x |
| H200 TP8 indexed 混合 | 8192 token | 2483.4 µs | 1862.3 µs | 1.33x |
| H200 EP8 indexed 解码 | 20 tok/GPU | 413.8 µs | 333.8 µs | 1.24x |
| B300 EP8 indexed 解码 | 20 tok/GPU | 493.9 µs | 229.8 µs | 2.15x |
| H200 EP8 分组预填充 | 128 行/专家 | 1204.0 µs | 917.5 µs | 1.31x |
| H200 EP8 分组解码 | 32 token/专家 | 666.3 µs | 493.4 µs | 1.35x |

B300 的对比有意加了限定：公开 Humming 没有 SM100/SM103 调优表，其默认时间是未调优的参考。H200 的 indexed 比值是调优对调优。

两个家族都对照同一个公开 Humming 版本 [`4351af3`](https://github.com/inclusionAI/humming/commit/4351af3a8fcdce1a8dee50104ba49566af2427fb) 测量。分组行对照的是 Humming 自己的 `grouped_contiguous`/`grouped_masked` 路径而非其 indexed 路径，因为那才是这个后端取代的契约。Humming 把两者都作为经由其通用 kernel 分发的 [`GemmType`](https://github.com/inclusionAI/humming/blob/4351af3a8fcdce1a8dee50104ba49566af2427fb/humming/config/enum.py) 枚举值而非独立的 CUDA 文件公开，[`benchmarks/bench_humming.py`](https://github.com/inclusionAI/humming/blob/4351af3a8fcdce1a8dee50104ba49566af2427fb/benchmarks/bench_humming.py) 用 `--gemm_type grouped_contiguous` 或 `--gemm_type grouped_masked` 选择它们。两侧的每专家行数都按 128 行 tile 边界的倍数对齐——Humming 侧用 `--balanced`，`tests/test_w4a16_grouped.py` 中对齐的用例——因此每一行对两种实现都是相同的 GEMM 形状，没有 tile 浪费在填充上。

### 端到端服务

早前的一份[服务报告](https://github.com/vllm-project/vllm/pull/51815#issue-5120066062)在 Kimi-K2.6、8×H200、TP8 + DCP8、FP8 KV 缓存和 ShareGPT 请求上测量了 indexed TP8 路径。两个提供方使用同一条 `--quantization humming` 命令。

| 指标 | Humming | Chord | 变化 |
| --- | --- | --- | --- |
| 平均 TTFT | 2022 ms | 1849 ms | −8.6% |
| 预填充输入+输出吞吐量 | 20,716 tok/s | 22,712 tok/s | +9.6% |
| 解码输出吞吐量，batch 8 | 483 tok/s | 503 tok/s | +4.1% |
| 解码输出吞吐量，batch 64 | 1650 tok/s | 1740 tok/s | +5.5% |
| 解码输出吞吐量，batch 128 | 2514 tok/s | 2715 tok/s | +8.0% |

预填充使用一个输出 token 并禁用前缀缓存。解码在第二遍中复用相同的提示词并使用完全预热的前缀缓存。该报告还发现相对 Humming 在 OCRBench 和 GSM8K 上没有精度回退。

## 下一步

1. **完成与 vLLM Humming 后端的分组集成**，让 contiguous 和 masked 算子可以通过现有框架集成使用。
2. **发布 B200/B300 的 EP8 预填充 kernel。** 我们已有一个在内部测试中性能可观的可用实现，计划在后续版本中分享 kernel 和基准测试。

## 试用 Chord

Chord 已在 GitHub 上提供：[novitalabs/chord](https://github.com/novitalabs/chord)。文档涵盖[入门](https://github.com/novitalabs/chord/blob/main/docs/getting_started.md)、[优化](https://github.com/novitalabs/chord/blob/main/docs/optimizations.md)、[性能](https://github.com/novitalabs/chord/blob/main/docs/performance.md)、[调优内部机制](https://github.com/novitalabs/chord/blob/main/docs/tuning.md)和[基准方法](https://github.com/novitalabs/chord/blob/main/docs/benchmarking.md)。非常欢迎来自其他部署环境的反馈、issue 和基准报告。

## 致谢

Chord 的 indexed 路径构建于 [inclusionAI/Humming](https://github.com/inclusionAI/humming) 之上，SM90 分组后端则将 [DeepGEMM](https://github.com/deepseek-ai/DeepGEMM) 的 Hopper GEMM 基础设施针对 W4A16 特化。Chord 以 Apache-2.0 发布。仓库的 [source notes](https://github.com/novitalabs/chord/blob/main/chord_kernels/operator/SOURCE.md) 记录了保留的上游组件和声明。

我们感谢 Novita AI 团队构建并开源 Chord，也感谢 vLLM 维护者和更广泛的 vLLM 社区在讨论、评审以及量化与 MoE 后端基础设施方面的支持，这些使本次集成成为可能。
