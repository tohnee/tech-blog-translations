---
title: "真在线策略 RL：用 SGLang 与 Miles 实现位级精确的推演与训练"
title_en: "True On-Policy RL: Bit-Exact Rollout and Training with SGLang and Miles"
author: "Yiming Li (RadixArk Miles Team)"
date: "November 23, 2026"
source: https://lmsys.org/blog/2026-11-23-miles-true-on-policy/
translated: 2026-12-05
previewImg: /images/blog/miles-true-on-policy/preview.jpg
type: blog
---

# 真在线策略 RL：用 SGLang 与 Miles 实现位级精确的推演与训练

> 原文：[True On-Policy RL: Bit-Exact Rollout and Training with SGLang and Miles](https://lmsys.org/blog/2026-11-23-miles-true-on-policy/) · LMSYS Blog · Yiming Li (RadixArk Miles Team)

## 引言

大语言模型（LLM）上的强化学习（RL）用推理引擎（推演）采样回答，再用独立的 trainer 更新权重。PPO、GRPO 等在线策略方法假设样本恰好来自被更新的策略：trainer 应给每个采样 token 与推演相同的概率。实践中，两侧在[不同批形状](https://www.lmsys.org/blog/2025-09-22-sglang-deterministic/)上运行不同 kernel，有时精度还不同；在混合专家（MoE）模型中，一处微小的数值差异就可能把 token 路由到不同专家。于是 trainer 用与生成它的策略略有差异的概率给每个 token 打分，训练在无人选择的情况下变成了离策略。离策略更新除非加入校正，否则是有偏的。真在线策略（TOP）RL 消除了这道缺口：在 SGLang 与 Miles 中，trainer 逐位复现推演的 log 概率。

![TOP：SGLang 推演与 Miles 训练共享数值规则，产生位级相等的 log 概率；在 DeepSeek-V4-Flash 上，100 个 RL 步中 TOP 的训练与推演 log 概率差为 0](/blogs/true-on-policy/top-overview.png?dpl=dpl_9gBbzZNxTGqYMd4y43bT5EvmZn5V)

本文说明这意味着什么、代价是什么，覆盖 DeepSeek-V4-Flash 与 V4.1、GLM-5.2/5.3 与 5.3-Flash、Qwen3、3.5/3.6/3.8 与 3.8-Flash-Next。我们与常见替代方案（我们称之为 standard，即常规的推演与训练 kernel）对比。另一种校正方式由 [R3](https://arxiv.org/abs/2510.11370)（trainer 重放推演的 MoE 路由）与 [TIS](https://fengyao.notion.site/off-policy-rl)（截断重要性采样）分别承担。六点结论：

- **跨模型精确。** 上述每个模型上，trainer 的 log 概率在每个 token 上都等于推演的 log 概率。
- **完整 RL 运行。** 我们在 DeepSeek-V4-Flash、V4.1 与 GLM-5.2 上同步地并列训练 TOP 与 standard + R3 + TIS，并在 Qwen3.6 上以多轮 text-to-SQL 异步训练。TOP 在每个新 token 上的训练/推演 log 概率差为零；两条臂的奖励与评估曲线见下文。
- **无 kernel 失配的陈旧性。** 异步 RL 中，重要性权重覆盖两处差距：权重滞后（trainer 给旧权重采样的 token 打分）与等权重下的 kernel 失配。TOP 消除后者、保留前者。在我们的 Qwen3.6 运行中，standard kernel 的 kernel 失配为每 token 0.006–0.0095，而 TOP 为零。重要性权重不设上限时，带路由重放的 TOP 保持平滑，而 standard + R3 与不带重放的 TOP 都在运行中途损失精度。
- **一套设计覆盖多个模型家族。** 每个模型都是其模块到共享算子的绑定，带固定数值契约，因此新增模型可复用匹配算子，只实现新增部分。trainer 侧通过 Miles 与 Megatron 集成。
- **以实用速度换精确性。** 在 64 张 H200 上，整步 token 吞吐在 DeepSeek-V4-Flash 上是 standard 的 0.90 倍，在 GLM-5.2 上是 0.93 倍。推演 token 速率分别为 0.79 倍与 0.88 倍。下文各节按 kernel、内存与并行拆解成本。
- **智能体可以新增并维护模型。** 一个智能体在不到 8 小时内端到端加入了 DeepSeek-V4.1 支持。它遵循一份成文技能，运行中我们更新了两次。

**代码：** SGLang 与 Miles 的改动、模型支持技能与门禁测试，以及实验的启动配方，将以 SGLang 与 Miles 仓库分支的形式发布。

## 跨模型精确

下面每个家族都通过全深度位级前向对齐检查。「精确」指 trainer 的 FP32 log 概率字节与推演在每个 token 上相等。对使用投机解码的每个家族，这一条在开启投机解码时依然成立。TOP 已在 Hopper 与 Blackwell GPU 上测试。

| 模型 | 精度 |
| --- | --- |
| DeepSeek-V4-Flash | FP8 |
| DeepSeek-V4.1-Flash | FP8 |
| GLM-5.2 / 5.3 | FP8 |
| GLM-5.3-Flash | BF16 |
| Qwen3 dense | BF16 |
| Qwen3.5 family | BF16 |
| Qwen3.8-Flash-Next | BF16 |

此处 FP8 为块缩放、2 的幂缩放因子。DeepSeek-V4.1 使用 FP8 dense 权重，并在 Hopper 上于加载时把 MXFP4 专家转为 FP8；它由一个智能体加入。TOP 还在 Qwen3.5 家族（含 3.6 与 3.8）、Qwen3.8-Flash-Next 与 DeepSeek-V4.1 上接收图像输入。

**并行策略。** 两侧都使用度数为 1 的张量并行（TP）。trainer 组合流水线（PP）、上下文（CP）与专家并行（EP）；推演使用注意力数据并行（DP）加 EP。

## 训练运行

上表检验 trainer 与推演是否逐 token 一致；本节跟踪这一一致性走完整个 RL 运行。我们在四个模型上并列训练 TOP 与 standard + R3 + TIS：DeepSeek-V4-Flash（DS4）、GLM-5.2 与 DeepSeek-V4.1（DS4.1）同步，然后 Qwen3.6-35B-A3B 异步。DS4.1 见下文智能体部分。在一对实验内，两条臂使用相同数据、批量与学习率；各图下方的设置列出差异所在。同步运行中 TOP 不使用 R3 与 TIS，且每一步的训练/推演 log 概率差都是 0.0。异步运行中，TOP 臂是 TOP + R3：陈旧权重会改变专家路由，因此 trainer 重放推演的路由，且重要性权重不设上限。

![DeepSeek-V4-Flash，100 步：训练奖励、AIME-2024 @14k（%）与训练对推演 log 概率差，TOP 对 standard + R3 + TIS](/blogs/true-on-policy/ds4-flash-100-steps.png?dpl=dpl_9gBbzZNxTGqYMd4y43bT5EvmZn5V)

两条臂的设置：DeepSeek-V4-Flash-Base、Miles 的装箱提示，128 提示 × 8 样本，T = 1.0，lr 1e-6，每步一次更新，无动态采样，spec 1,1,2；14k 响应上限配 DAPO 软超长惩罚（系数 0.5，9,904 token 起算）。TOP 训练使用 BF16 主权重，按推演规则重量化为 FP8，并使用一次性主权重偏移（见下文）；standard 训练使用 BF16 主权重与 Transformer Engine FP8 kernel。AIME-2024 分数为 avg@8（30 题 × 8 样本），此处及下文同；@2k、@4k 或 @14k 指评估的响应上限。

![GLM-5.2，100 步：训练奖励、AIME-2024 @4k（%）与训练对推演 log 概率差，TOP 对 standard + R3 + TIS](/blogs/true-on-policy/glm-5-2-100-steps.png?dpl=dpl_9gBbzZNxTGqYMd4y43bT5EvmZn5V)

两条臂的设置：32 提示 × 32 样本配动态采样，4k 响应上限，lr 1e-6，spec 5,1,6。

在异步 Qwen3.6 运行中，新 token 与推演逐位一致。其 log 概率差面板包含陈旧 token，因此 TOP + R3 在那里不为零：那是纯粹的权重滞后。下文陈旧性一节拆解各部分。

![Qwen3.6-35B-A3B，异步 text-to-SQL，60 步：训练奖励、BIRD-Platinum 与 Arcwise-Plat pass@1（%），以及所有受训 token 上训练对推演的 log 概率差，TOP + R3 对 standard + R3 + TIS](/blogs/true-on-policy/qwen3-6-async-60-steps.png?dpl=dpl_9gBbzZNxTGqYMd4y43bT5EvmZn5V)

两条臂的设置：Miles 的 text-to-SQL 示例（最多 5 轮 SQL 工具，episode 最多约 16.5k token），前缀缓存开启；64 提示 × 16 样本，lr 1e-6 配 10 步预热，每步一次更新并跳过旧策略通过，standard 的 IS 权重截断在 2（仅上界）、TOP + R3 不截断；4 个 trainer 节点与 4 个 rollout 节点；每 5 步在 BIRD-Platinum 验证集（398 题）与 Arcwise-Plat（498 题）上做贪心 pass@1 评估。standard 的平均滞后约 1.8–3.9 个版本，TOP + R3 为 2.1–4.9。

## 陈旧性：区分权重滞后与 kernel 失配

大规模 RL 运行越来越多地走向异步，主要为摆脱推演长尾：trainer 不再等少数长回答几乎独自解码完，而是对已就绪的内容开始处理，于是它给旧权重采样的 token 打分。自然的问题是：既然 token 本就陈旧，精确性还重要吗？trainer 与推演之间的差距有两部分：权重滞后（由陈旧性上界控制）与等权重下的 kernel 失配（无人选择）。用 standard kernel 时两者混在同一个数字里；TOP 把第二部分归零，剩下的只有滞后。异步 Qwen3.6 运行让我们能分别测量。

**kernel 部分。** 等权重下（滞后 0），standard 臂的 trainer 与推演每 token 相差 0.006–0.0095，约为 TOP + TIS 运行中滞后项（每 token 0.020–0.058）的十分之一到一半，且两者在 94–98% 的 token 上不一致。TOP 的 kernel 部分在每次检查中都为零。

![Qwen3.6 异步，三条臂（TOP + TIS、TOP + R3、standard + R3 + TIS）：采样权重下训练对推演 log 概率差的 kernel 部分、全部 token 的总和，以及 Arcwise-Plat pass@1](/blogs/true-on-policy/async-kernel-part.png?dpl=dpl_9gBbzZNxTGqYMd4y43bT5EvmZn5V)

设置：上文 Qwen3.6 配方。TOP + TIS 为不带路由重放的 TOP，权重与 standard 一样截断在 2。

**滞后部分。** 陈旧 token 让重要性权重带上重尾，不设上界时少数 token 可能承担一次更新的绝大部分。把权重截断在 2（仅上界）能让 TOP + TIS 与 standard + R3 + TIS 都保持平滑，如上文 Arcwise-Plat 面板所示。不设上限时，TOP 与 standard + R3 都会出现数千量级的权重并在运行中途损失精度，而 TOP + R3 保持平滑。路由变化是 TOP 尾部的主要来源；这也解释了为何 TOP + TIS 的 log 概率差总和大于 standard，而在重放路由后降到 standard 以下。施加多少校正仍是训练配方的选择；TOP 改变的是被校正的量恰好就是滞后。

![重要性权重不设上限：每步最大权重与 TOP、TOP + R3、standard + R3 的 Arcwise-Plat](/blogs/true-on-policy/async-no-cap.png?dpl=dpl_9gBbzZNxTGqYMd4y43bT5EvmZn5V)

设置：上文 Qwen3.6 配方，不设上限。TOP + R3：trainer 重放推演的专家路由。

## 设计

本节说明 trainer 如何精确复现推演。它建立在 SGLang 的[确定性推理](https://www.lmsys.org/blog/2025-09-22-sglang-deterministic/)之上——后者使推演引擎批不变——并把它扩展到 trainer。TOP 围绕 **ops** 组织：线性投影、注意力、MoE 路由或循环更新等计算。每个 op 有一条数值契约，规定它在推演引擎与 trainer 中如何计算。

契约控制 token 结果在推演与训练之间可能变化的三种方式：

- **批形状。** 固定的 kernel tile 与固定归约顺序，使 token 的结果与批中还有哪些请求无关。
- **服务调度。** 每个 token 的行按与 trainer 的 prefill 相同的顺序计算。这在 prefill 与 decode 中都成立，无论提示如何分块、前缀缓存是否命中、被撤销的请求如何恢复。
- **放置。** 专家结果按固定顺序合并，与专家并行规模无关；token 的行在哪个数据并行 rank 上计算都相同。

TOP 还把每个采样 token 键到请求的种子与位置，因此不仅其 log 概率、连 token 本身也不依赖推演是如何被服务的。

**Miles 提供模型绑定。** Megatron 从一棵 `ModuleSpec` 树构建其层。Miles 通过该接口替换 TOP 模块，或子类化某个 Megatron 模块以替换单个算子。适配器在前向中调用推演算子，并为训练提供反向实现。它们保留 Megatron 的参数接口，因此其优化器、检查点与流水线调度继续管理模型。

Miles 还在没有模块可替换处安装运行时包装器，包括一个保持激活重算批不变的包装器。Megatron 侧的补充是通用 kernel 钩子与流水线形状支持；模型相关的 trainer 绑定留在 Miles 中。

算子在模型家族间共享：一个绑定把模型的各模块映射到某个 op 契约，因此新增模型可复用匹配算子，只实现新增部分。

## 精确性的代价

精确性在时间、内存与并行执行上都有代价。FP8 检查点带来一个数值陷阱：小更新可能在权重被舍回 FP8 时消失。

**时间。** TOP 固定 kernel tile 与归约顺序，以跨批形状保住每个 token 的算术。图按每次解码迭代新增时间（毫秒）排序，并显示哪些成本随并发增长大致保持固定。trainer 遵循相同算术，包括重算期间。最大的单项成本是 GLM-5.2 的解码注意力：TOP 解码时使用与 prefill 相同的稀疏注意力 kernel，每次迭代增加 2.2–2.8 毫秒。在 Qwen3.6 上，TOP 的 MoE 矩阵乘增加 1.3–1.7 毫秒。

![TOP 增加解码时间的位置：按算子类别给出 TOP 减 standard 的每次解码迭代时间，覆盖 DS4-Flash、GLM-5.2 与 Qwen3.6 在 1、32、128 请求下的对比，各组旁列出 standard 臂自身的分类耗时](/blogs/true-on-policy/decode-time-by-op.png?dpl=dpl_9gBbzZNxTGqYMd4y43bT5EvmZn5V)

十次匹配解码迭代的均值，8k 提示，不开投机。每条臂在其最繁忙的活跃 GPU 上测量，各用自己的 kernel，均为 TP1 的 EP 注意力 DP。通信含等待。灰色列列出 standard 臂在 1 / 32 / 128 请求下各分类自身的耗时。

**时间：循环层（GDN、KDA）。** TOP 让解码遵循与 prefill 和训练相同的分块算术，随并发增长增加工作量：在 Qwen3.6 上，1 请求时每次解码迭代 0.5 毫秒，128 请求时 2.0 毫秒。GLM-5.3-Flash 的 KDA 层用同样设计。对推演受限负载，调度重放提供另一条路径：保留标准推演 kernel，记录 prefill/decode 调度并在 trainer 中重放。这以更慢的训练换取避免额外的推演算术；我们计划以插件形式发布。

**内存。** TOP 保留已处理权重缓存与模型相关的运行时状态以复现推演算术。其反向适配器还为参考计算与专家行变换引入临时缓冲。这些分配构成内存开销；其影响取决于模型与负载。

**并行。** 当保住算术限制了并行执行时，TOP 会增加成本。TOP 尚不支持张量并行，因此每张 GPU 计算完整投影。这可能损害单请求延迟，尽管 DP 可跨请求回收吞吐。对 EP，保住规范专家槽位顺序与固定顺序输出合并引入重排、缓冲与合并工作。解码期间专家传输依然存在，还可能包含等待对等 GPU。在 Qwen 的 GDN 层上开启上下文并行时，后面的序列分片要等前面分片的循环状态，增加传输与同步。

**数值：FP8 权重可能落后于主权重更新。** trainer 保留高精度主权重，并把它们舍入为 FP8 用于前向。从 FP8 检查点加载的主权重位于其舍入单元的中心，因此当训练在检查点的网格上舍入时，小更新会累积却不改变任何 FP8 权重。任何在检查点网格上舍入的设置都会这样停滞；TOP 总是如此，因为它必须像推演那样舍入。因此 TOP 在初始化权重时对每个主权重做一次偏移——在各自单元内施加确定性偏移——让小更新更早跨越边界。

![FP8 权重更新的累积与提出的主权重偏移](/blogs/true-on-policy/fp8-master-offset.gif?dpl=dpl_9gBbzZNxTGqYMd4y43bT5EvmZn5V)

累积指 FP8 权重沿净主权重更新方向移动的距离占该更新的比例。张量取自 DS4 第 10 层，每个模拟更新有 60% 概率沿固定方向。

### 推演速度

我们在 H200 GPU 上比较 TOP 与 standard。解码用 8,192 token 提示，扫描请求并发，开关投机解码。两条臂运行相同的引擎布局，TP1 的 EP 注意力 DP，即批量 MoE 推演的常见布局。开启投机时，每条臂在整个扫描中保持一种部署（布局与投机设置）——RL 运行必须如此——且该部署要在不封顶、不驱逐请求的前提下服务所有负载。张量并行可降低 standard 臂低并发下的延迟；TOP 尚不支持（见上文并行）。我们也扫描了 standard 臂的张量并行布局：在 DS4-Flash 与 GLM-5.2 上没有一种能服务所有负载，在 Qwen3.6 上 TP2 可以，且单请求时比共享布局快 1.3 倍。standard 的 Qwen3.6 把循环状态池按 128 请求配置，因为默认池在投机下限制并发。类似 1, 1, 2 的投机设置给出投机步数、top-k 与草稿 token 数。解码速度由生成 257 个 token（而非 1 个）所需的额外批墙钟时间测得。图中报告每请求 tokens/s，由不同种子重复运行的中位时间算出（TOP 采样是确定性的，完全相同的重复只会重走一条轨迹）。Prefill 吞吐是批提示 token 数除以返回每请求一个 token 的墙钟时间，整批一次发出、前缀缓存为空、不开投机。提示长度从 1k 扫到 16k token，一次单请求，一次约 128k 提示 token 的整批（128 × 1k 到 8 × 16k）；每点是六批的中位。单请求跑在一个注意力 DP rank 上，其吞吐远低于整批。整批下，TOP 在 DS4-Flash 上达到 standard prefill 吞吐的 0.88–0.90，在 GLM-5.2 与 Qwen3.6 上约为三分之二，各长度皆然；在 8,192 token 提示下，该比值在 8 到 128 并发请求间同样成立。在 4 张 B200 上，DS4-Flash 不开投机解码时速度为 standard 的 0.80–0.89 倍，与 H200 一致。

![DS4-Flash、GLM-5.2 与 Qwen3.6 的推演解码速度（每请求 tokens/s），TOP 对 standard，开关投机两种情况](/blogs/true-on-policy/decode-speed.png?dpl=dpl_9gBbzZNxTGqYMd4y43bT5EvmZn5V)

![DS4-Flash、GLM-5.2 与 Qwen3.6 的推演 prefill 吞吐（每秒提示 token 对输入长度，每请求 1k 到 16k token），不开投机：每批单请求（上）与约 128k 提示 token 的整批（下），TOP 对 standard](/blogs/true-on-policy/prefill-throughput.png?dpl=dpl_9gBbzZNxTGqYMd4y43bT5EvmZn5V)

### 一个完整训练步

上文各节逐项测量 TOP 的成本。一个训练步把它们加起来：推演，然后训练，然后权重同步。同步 RL 中，训练要等最后的回答完成，因此低并发推演长尾可能把整体差距拉得比高并发解码基准所显示的更大。

我们从同一检查点与提示、学习率为 0，比较经过时间与按 token 归一化的吞吐，每条臂 64 张 H200，各用自己选定的微批预算。排除预热步，报告第 1–5 步均值。吞吐按这些步的总 token 除以总时间：推演用生成 token，训练与整步用受训 token（含提示）。训练使用 actor 的训练计时器；整步时间含推演、训练、权重同步与生命周期等待。每条臂是一次运行。

**不做 token 归一化。** 平均经过秒数以 TOP / standard 给出，括号内为 TOP / standard 时间比；越低越快。

| 阶段 | GLM-5.2 | DS4-Flash |
| --- | --- | --- |
| 整步 | 357.9 秒 / 333.0 秒（1.075×） | 414.4 秒 / 402.3 秒（1.030×） |
| 推演 | 94.7 秒 / 83.3 秒（1.137×） | 229.7 秒 / 198.1 秒（1.159×） |
| 训练 | 160.7 秒 / 147.1 秒（1.093×） | 107.0 秒 / 132.6 秒（0.807×） |

**按 token 归一化的吞吐。** 每个比值为 TOP tokens/s 除以 standard tokens/s；越高越快。

| TOP / standard token 速率 | GLM-5.2 | DS4-Flash |
| --- | --- | --- |
| 整步 | 0.93× | 0.90× |
| 推演 | 0.88× | 0.79× |
| 训练 | 0.91× | 1.14× |

两表在两条臂处理的 token 数不同的位置有差异。GLM 上 token 数相差不到 0.3%。DS4 上 TOP 生成少 7.8% 的 token、受训少 7.7%，因此其每 token 差距大于原始时间差距。Trainer 布局：GLM 两条臂都用 TP1/PP8/EP8/CP1；DS4 上 TOP 用 TP1/PP8/EP8/CP1，standard 用 TP4/PP4/EP8/CP1。

## 智能体可以新增并维护模型

我们让一个智能体遵循我们的模型支持技能，加入了 DeepSeek-V4.1 支持；该技能随代码发布，社区可用它把自己的模型加入 Miles。

有了 per-op 契约，新增模型成为定义固定的任务，智能体可以端到端完成。

**交给智能体的任务：**

- **对齐。** Trainer 的 log 概率在跨一次权重同步、至少两次推演的范围内与推演逐位相等。每个模块的反向与其声明的 FP32 参考在推演权重下匹配，在实测下限内。
- **方法。** 该技能带着智能体从模型配置出发，走完上文设计一节的步骤，直到通过前向与反向门禁。
- **性能。** 与标准设置的对照（TOP / standard 的推演与训练 token 速率、kernel 计时、投机接受长度）可暴露回退路径。上文成本一节的 per-op 测量给智能体一个参照，而非目标。

**演示：DeepSeek-V4.1。** 一个智能体（Claude Opus 5.5 高推理档，单会话单 8×H200 节点）从发布检查点（FP8 dense 层；MXFP4 专家因 Hopper 无 FP4 而在加载时转 FP8）加入 DS4.1，并让其 DSpark 投机解码器进入链路。运行时它所依据的独立模型支持技能中不含任何 DS4.1 专属内容。它在全新会话、全新代码克隆上运行，指令是不读我们的笔记、不上网查任何东西。在 7 小时 51 分钟内（除两次技能更新外端口无人工输入），它构建了每个 op 与家族绑定，精确匹配推演的 log 概率，并在完整检查点上验证了 DSpark。

在智能体实现并测试各 op 时，它遇到技能未检查的两个问题：一个在量化前向的梯度上，一个在投机解码接受长度与标准设置的对比上。对每个问题我们都给技能补上缺失的检查，智能体从更新后的版本继续，一小时内完成。这两项检查现已成为技能的一部分，因此它移植的每个模型也会跑它们。

随后我们以相同配方，把智能体构建的 DS4.1 与 standard + R3 + TIS 并列训练 100 步。

![DeepSeek-V4.1-Flash（智能体构建），100 步：训练奖励、AIME-2024 @2k（%）与训练对推演 log 概率差，TOP 对 standard + R3 + TIS](/blogs/true-on-policy/ds4-1-agent-built-100-steps.png?dpl=dpl_9gBbzZNxTGqYMd4y43bT5EvmZn5V)

两条臂的设置：trainer 与引擎同置，FP8 KV 缓存；32 提示 × 32 样本，lr 1e-6，DSpark (1,1,6)；训练响应上限 2,048 token，与 AIME 评估同上限。standard 臂使用自有 FP8 trainer（微批 1，全量重算）与推演 kernel、R3 + TIS、FP32 量级权重同步，以及 DSpark 的拒绝采样接受；TOP 仅在草稿 token 与精确采样一致时才接受。

**维护。** 每个模型绑定固定的 op 集合，因此 SGLang 或 Miles 升级只触及上游代码变动的 op，位级训练/推演检查会在第一步就标记任何前向破坏。把 TOP 移植到 Miles v0.2.0 发布版就是这样一次升级：一个智能体在约五小时内解决了 Miles 与 SGLang 的合并冲突，并把 TOP 移植到 Miles 的类型化配置，大部分时间是门禁运行，结果通过了端到端门禁。我们还有一个内部维护技能正是从这类失败出发编写的；它需要更多测试才会开源。DS4.1 的运行让我们乐观：智能体可以承担支持与维护该特性的大部分工程工作。

**CI。** 每个家族的端到端门禁都已注册到夜间 GPU CI，因此破坏精确性的改动或依赖升级能尽早被发现。

## 致谢

我们感谢 Miles 团队其余成员、SGLang 团队与两个社区，以及 [slime](https://github.com/THUDM/slime)、[Together AI](https://kiddyboots216.github.io/mismatch/) 与 [vLLM/verl](https://vllm.ai/blog/2026-10-14-train-inference-consistency) 团队，他们此前关于训练-推理一致性的工作启发了我们。

## 引用

请按如下方式引用本文：

Yiming Li (RadixArk Miles Team), "True On-Policy RL: Bit-Exact Rollout and Training with SGLang and Miles", RadixArk: Miles Blogs, November 23, 2026.

或使用 BibTeX 引用：

```
@article{li2026trueonpolicy,
  author  = {Yiming Li (RadixArk Miles Team)},
  title   = {True On-Policy RL: Bit-Exact Rollout and Training with SGLang and Miles},
  journal = {RadixArk: Miles Blogs},
  year    = {2026},
  note    = {https://miles.radixark.com/blogs/true-on-policy-rl-bit-exact-rollout-and-training-with-sglang-and-miles}
}
```
