---
title: "Microsoft AI 的 RL 基础设施"
title_en: "RL infrastructure at Microsoft AI"
source: https://microsoft.ai/news/rl-infrastructure-at-microsoft-ai/
site: microsoft
date: 2026-11-23
crawled: 2026-11-27
translated: 2026-11-27
---

# Microsoft AI 的 RL 基础设施

> 原文：[RL infrastructure at Microsoft AI](https://microsoft.ai/news/rl-infrastructure-at-microsoft-ai/) · Microsoft AI

[下载 PDF](/pdf/RL-Infrastructure-at-Microsoft-AI.pdf)

长时、稳定且数值精确的强化学习（RL）是 Microsoft AI（MAI）迈向人本超级智能（Humanist Superintelligence）道路上的关键一环。我们的目标是让能力从基座模型出发、经由 RL 本身一路攀升，这意味着要在数千张 GPU 上进行跨越数周乃至数月、包含数千乃至上万训练步的训练运行，而不是在后训练末尾安排一个短暂的 RL 阶段。在如此长的运行中，微小的数值偏差与系统低效会不断累积，因此我们构建了 Rocket——MAI 自研的 RL 框架——以便在日益扩大的规模上对模型进行后训练。我们最近在[《Frontier Pre-training at Microsoft AI》](https://microsoft.ai/news/frontier-pre-training-at-microsoft-ai/)中分享了全新三万亿参数基座模型 MAI-Base-2 的进展。MAI-Base-2 目前正使用 Rocket 进行后训练，从基座模型出发、经由 RL 攀升能力，不依赖任何第三方模型的蒸馏。这项工作与 MAI Code 2 系列模型相互独立。

### 对 MAI-Base-2 进行后训练

[MAI-Thinking-1 技术报告](https://microsoft.ai/pdf/mai-thinking-1.pdf)首次介绍了 Rocket——正是这个 RL 框架把我们上一个预训练好的模型 MAI-Base-1 后训练成了推理模型 MAI-Thinking-1。自那以后，我们对 Rocket 进行了改进，使其能够应对 MAI-Base-2 所要求的更大规模。RL 基础设施需要在不断扩大的规模上应对诸多挑战：

1. **陈旧性（staleness）。**Agentic rollout 可能持续数小时，而 learner 在此期间不断更新 policy。由于 GRPO 会把同一问题的各个 rollout 相互比较来打分，一个缓慢或失败的 rollout 会拖住整个组，使训练进一步偏离在策略分布（off-policy）。
2. **数值一致性。**要让更大的模型和更长的上下文塞进 sampler，就需要更低精度的存储；sampler 与 learner 之间在精度、算子（kernel）与并行方式上的差异会拖慢学习并使训练失稳。
3. **容错与弹性。**横跨数千张 GPU、持续数周或数月的运行必然会遭遇硬件故障，而最佳的运行时配置与数据配比也在不断变化。每次故障或重新配置都重启整个任务会浪费 GPU 时间，因此系统必须能在运行持续进行的同时恢复并重新配置各个组件。

### 为 MAI 的训练配方而构建的 RL 基础设施

合适的 RL 基础设施取决于它所服务的训练配方，而一个容易被忽视的因素是蒸馏。从更强教师模型蒸馏而来的模型在开始 RL 时就已接近能力上限，RL 由此变成一个相对短暂的精修阶段。在这种模式下，基础设施的优先级有所不同：运行失败直接重启即可，sampler 与 learner 之间的小偏差也没有多少时间可以累积。

Rocket 则是为更严苛的情形而构建的：从基座能力出发，完全经由 RL 本身完成攀升，没有蒸馏带来的先发优势。不依赖其他实验室的模型也能抵达前沿，这是 MAI 自主自足的核心。在这种模式下，上述基础设施挑战就成为主要设计约束，而非边缘情形：硬件故障是必然事件，微小的数值偏差会在数千次更新中不断累积，最优的数据配比与 GPU 分配也会随 policy 的提升而漂移。

[verl](https://github.com/verl-project/verl)、[slime](https://github.com/THUDM/slime) 等开源框架为 RL 后训练提供了坚实的基础，包括分布式执行、可定制的 agent 工作流与异步采样。然而，我们从基座模型出发的长途攀升，把这些能力推到了它们通常适用范围之外。我们构建 Rocket，是为了把 RL 基础设施紧密地围绕自身 RL 工作负载与 MAI 模型的独特需求来设计。

MAI 开发并运营着 RL 所需的三个紧密耦合的系统：learner 与训练框架、Rocket，以及一个基于 MAI 维护的 SGLang fork 构建的推理引擎。三者尽在掌控，使我们能够协同设计它们之间的接口，而不是孤立地优化每个组件。

这并不意味着每一层都从零写起。Rocket 借助 Kubernetes 或 Slurm 为任务分配节点，Rocket 的组件则以 actor 的形式运行在 Ray 上。我们采用 SGLang 作为推理基础，并对其做了大幅改造，以适配 MAI 的模型和长时间运行的 agentic RL 工作负载。拥有这些集成确实带来维护成本，但也让我们能够演进完整的 RL 循环，而不是孤立地优化其中某个组件。未来的博客文章会详细介绍我们对 SGLang 做了哪些适配。

## Rocket 总览

图 1 展示了 Rocket 的异步训练循环。一个 *problem*（问题）定义一个任务；一个 *rollout* 则是对该问题的一次求解尝试。我们的长时间 RL 训练基于组相对策略优化（GRPO），它通过比较同一问题各 rollout 之间的 reward 来计算 advantage。控制器（controller，1）从课程（curriculum）中选出一个问题，发给问题 worker（problem worker，2），后者把一组 rollout 请求分派给 rollout worker 池（3）。每个问题 worker 与 rollout worker 都会并发处理大量请求。

每个 rollout worker 都会跟踪它所管理的进行中 rollout 的状态。对于 agentic 任务，agent 循环会向 sampler（4）请求模型响应，并经由工具调度器（tool dispatcher）把工具调用路由到任务环境（5）。agent 可以在沙箱执行环境（sandbox execution environment，SEE）中执行动作、查询搜索服务，或调用 MCP 服务器暴露的工具。工具结果成为下一次模型调用的上下文，循环持续进行，直到 agent 完成任务或达到配置的上限。

随后，逐 rollout 的评分器（grader）对轨迹（trajectory）进行评估，必要时也会评估环境状态。rollout worker（3）存储轨迹数据，并把分数与所存 rollout 的引用返回给问题 worker（2）。问题 worker 收齐一个问题的一组 rollout，对全部 rollout 统一运行配置的组评分器（group grader），然后为 GRPO 组内所有 rollout 计算 advantage。

问题 worker 把这些结果返回给控制器（1），后者筛选合格数据，并把 *训练段*（training segments）打包进 learner 批次。每个训练段是一个包含一次或多次模型回合（model turns）的训练样本。批次携带训练段引用与 advantage；learner（6）从 rollout 存储中取回相应的 token ID 与采样 log 概率。

learner 更新 policy，控制器则周期性地发起权重传输以刷新 sampler。恢复检查点同时保存 learner 与控制器的状态。运行时管理负责监控各 worker 的健康状况，并协调恢复与资源分配。

## 控制 staleness

我们最大规模的 RL 运行把几分钟内完成的问题（如指令遵循 Instruction Following）与持续数小时的长视野 agentic 任务（如软件工程任务）混合在一起（图 2）。Rocket 从设计上就是一个异步 RL 框架，因此 learner 会在 rollout 运行的同时持续更新。我们把 *policy staleness*（policy 陈旧度）定义为：生成某个 token 所用的 policy 版本，与 learner 在该 token 上训练时的版本之间的差距。

当 staleness 导致 sampler policy 与 learner policy 不一致时，训练便成为 off-policy，两个 policy 之间在 token 概率与激活值上的差异会加大训练失稳的风险。图 3 显示，sampler 与 learner 之间 log 概率的平均绝对差随 staleness 增大而增大。当 staleness 为零时，sampler 与 learner 中的 token 概率没有任何差别（详见下文「数值对等」一节）。

图 4 追踪了一个 GRPO 组中的三个 rollout，从分派到被训练步消费的全过程。在本例中，sampler 每四步接收一次最新的 learner 权重。当训练步之间的时间间隔大致恒定时，一个 token 的 staleness 约为

Sampler lag + Time when token is trained on − Time when token was generatedTime between training steps

第一项 sampler lag（sampler 滞后）衡量 token 生成时 sampler 的 policy 版本落后 learner 多少。第二项刻画生成与训练之间累积的 staleness：token 所在的 rollout 完成所需的时间、已完成的 rollout 等待 GRPO 组内其余成员的时间，以及整个组等待 learner 的时间。下面各项控制手段依次针对这三者。

**保持 sampler 及时更新。**图 4 中，sampler 每四个训练步接收一次最新 learner 权重，因此 sampler lag 为 0–3 步。我们通过频繁更新 sampler 权重来压缩这一项。分布式 learner 必须把更新后的权重送达每一个 sampler 副本，若逐一副本单独发送，learner 侧的通信成本将随推理集群规模增长。为此 Rocket 分两阶段向 sampler 传输权重：先由选定的 sampler 引擎从 learner 拉取打包好的参数块，再分发到各 sampler 副本上对应的 rank。在当前配置与训练运行中，权重传输耗时 15 秒，从而可以频繁更新 sampler 权重，限制生成时的 policy 滞后。

**优先处理已有 rollout，而非新的 rollout。**rollout 生成第一个 token 之前的漫长等待不会计入 staleness。然而 token 一旦生成，就会随着 rollout 继续执行额外的推理调用、工具调用与重新排队而不断变旧。图 4 中最慢的 rollout 在完成前先后从六个连续的权重版本采样。在早期实验中，多轮 rollout 有时会在两次推理请求之间因等待推理容量而暂停数小时。为缓解这一点，我们优先完成已有的 rollout，而不是启动新的 rollout。每个请求按其所属 rollout 的启动时间继承一个优先级，因此较早的 rollout 会先被服务。我们还会自动增减在途 rollout 的数量以匹配可用的推理容量，使队列在正常情况下保持较短。即便有这种自动伸缩，新 rollout 在发出第一个请求前仍可能等待很久。图 4 中每个 rollout 在第一个推理请求开始前都等待了 24 分钟。rollout 级别的超时设置必须把这个等待考虑在内，且 rollout 在生成开始前可能一直占用 VM 等资源。

**丢弃失败的 rollout。**在一个 GRPO 组内，已完成 rollout 的 token 会在等待组内其余成员完成、以便训练得以进行的过程中逐渐变旧。图 4 中，最快的 rollout 等了 7.6 小时才等到最慢的那个完成。重试失败的 rollout 会在重试完成时间与一次成功的 rollout 完成时间之间拉开巨大差距。因此我们直接丢弃失败的 rollout，而不让它们拖住整组的训练数据。这能降低 staleness，但丢弃失败 rollout 也会给 GRPO 组 advantage 的基线引入噪声或偏差，因为失败的 rollout 可能带有一些从未进入 learner 的共性特征。

**让任务保持推理瓶颈状态。**已完成的 rollout 若在进入 learner 之前在内部队列中长时间等待，会继续累积 staleness。我们给 learner 超配 GPU，让 RL 任务以推理容量而非训练容量为瓶颈。图 4 中，完成的组在控制器队列中只停留了 12 秒就被用于训练。代价是 learner 的 GPU 会有部分闲置。

该公式的分母带来一个反直觉的后果：在批大小不变的情况下增加推理服务器，反而可能增大 staleness。推理服务器更多时，为一个训练步收集足够 rollout 所需的时间更短。由于我们的任务通常受推理瓶颈制约，这会缩短训练步之间的间隔。在一个 rollout 完成所需的时间里，可以完成更多个训练步——即使 rollout 的实际耗时没有变化。

## 数值精度

对 MAI-Thinking-1，我们通过在 sampler 全程保留 BF16 权重与 KV 缓存来优先保证数值保真度。MAI-Base-2 的模型大得多，我们有选择地对 MoE 权重与 KV 缓存使用 MXFP8，在保持训练稳定性的同时加速 rollout。图 5 概括了 sampler 与 learner 中的精度选择。

MoE 专家权重占模型参数的 95% 以上。用 MXFP8 而非 BF16 存储这些权重，几乎能把 sampler 的权重内存占用减半，从而支持更小的专家并行（EP）度，每个 sampler 副本所需 GPU 更少。在我们的实验中，直接用 MXFP8 执行专家矩阵乘法，产生的 sampler–learner log 概率偏差，比把 MXFP8 权重反量化到 BF16 再与 BF16 激活值相乘更大。因此我们将 MoE 权重以 MXFP8 存储，但反量化为 BF16 后再进行计算。这样既保留了大部分速度收益，又让 sampler 更贴近 learner。为了提高训练稳定性，我们在 learner 中复现 sampler 的权重量化方式：先把 MoE 权重量化为 MXFP8，再立即反量化为 BF16 进行计算。

我们对 sampler 的全局注意力 KV 缓存应用同样的存储精度与计算精度分离。在注意力 kernel 内部，量化后的 KV 条目会反量化为 BF16 再做计算。learner 则施加相应的 KV 伪量化（fake quantization），以复现 sampler 的量化效果。更小的 KV 缓存占用支持更长的序列与更高的 rollout 并发，同时减少了内存压力下卸载 KV 条目或撤回请求的需要。

MAI-Base-2 以 5:1 的比例混合局部注意力与全局注意力层。我们的消融实验表明，同时对局部与全局注意力的 KV 缓存做量化，引入的 sampler–learner log 概率偏差显著大于仅量化全局注意力 KV 缓存。因此我们为局部注意力保留 BF16 KV 缓存，并且出于数值上的谨慎，最后三个全局注意力层也保留 BF16。其余全局注意力层使用 MXFP8 存储。由此得到的 KV 缓存配置，可比 BF16 KV 缓存配置容纳约多 67% 的全局上下文 token，同时保持大致相同的局部注意力缓存容量。

## 数值对等

让 sampler 与 learner 的存储精度和计算精度一致，只是数值一致性的一个部分。kernel、并行方式、运算顺序与中间舍入的差异，即使在使用完全相同的检查点与输入时，也会产生不同的 token 概率。这类由实现引入的偏差还会在训练过程中演化。在一组输入完全相同的受控对比中，我们观察到训练后期 RL 检查点处的 sampler–learner log 概率偏差大于初始化时。这表明优化过程可能会放大甚至利用 learner 与 sampler 之间的数值差异。[Thinking Machines](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/) 与 [DeepSeek](https://arxiv.org/abs/2606.19348) 的相关工作同样强调过训练与推理实现之间的一致性。

对于相同的检查点与输入，我们在 sampler 与 learner 的计算之间实现了逐位一致（bitwise parity），且没有明显的性能损失。图 6 对比了两个 RL 运行：模型较小，7B 活跃参数、180B 总参数（在我们的 scaling ladder 上是 L42），两者从同一检查点初始化，启动时间相隔约一个月。基线运行（黄色）早于数值一致性改进，而逐位一致的运行（蓝色）包含了这些改进。在相近的训练步数下，逐位一致的运行取得了更高的评测分数。

要在不牺牲性能的前提下实现一致性，需要同时照顾 sampler decode、sampler prefill 与 learner 前向传播各自不同的计算需求。三者各自受益于不同的并行策略与 kernel 实现，却又必须保持完全相同的数值行为。下面我们重点介绍为此做出的几项改动。

* **注意力输出投影。**张量并行（TP）下的行并行（row-parallel）投影需要对跨 GPU 的部分输出求和，这是数值偏差的一个已知来源（参见 [Thinking Machines Lab](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/) 与 [NeMo RL](https://github.com/NVIDIA-NeMo/RL/blob/main/docs/guides/automodel-tp-accuracy.md)）。为了性能，sampler 中的注意力仍保留 TP，但我们复制注意力输出投影的权重，从而消除投影之后跨 GPU 的归约。在应用投影之前，我们先对注意力头的输出做 all-gather，使每个 token 的完整投影都能在单张 GPU 上计算。learner 则不使用 TP，因此其求和顺序可以与 sampler 完全一致。
* **MoE 专家组合。**我们使用专家并行（EP）分布专家，单个专家内部不使用 TP。把被选中专家的输出合并时，仍需以归一化的路由权重做加权和。我们通过 all-to-all 通信把各专家的输出送回每个 token 的源设备，然后在本地以 FP32 计算加权和。让 sampler 与 learner 之间保持相同的累加精度与归约顺序，即可消除专家组合引入的偏差。
* **注意力 kernel。**FlashAttention 的浮点结果取决于分块（tiling）、KV 划分与 kernel 算术（参见 [Is Flash Attention Stable?](https://arxiv.org/abs/2405.02803)）。我们使用共享的 FA4 实现，并在 learner 前向、sampler prefill 与 sampler decode 之间对齐其执行方式。对于滑动窗口注意力，我们让 sampler 的 K 块边界与 learner 的分块对齐，并对有效窗口之外的位置做掩码。这样可以防止紧凑的 KV 缓存布局改变 online softmax 与注意力-值归约中的 token 分组。我们联合调优每个 split 的 KV token 数量，以在训练配置下最大化总吞吐，然后在 sampler decode、sampler prefill 与 learner 前向中使用这一固定值和一致的 split 边界，以保持一致的归约结构。

## 长时任务、容错与弹性

上述 staleness 与数值控制手段支撑了稳定的学习。要在数周或数月的时间里持续保持这一进展，还需要能够从故障中恢复，并适应不断变化的资源需求。Rocket 的任务管理层监督 learner、控制器与推理 worker，协调恢复、资源分配与运行时配置。把监督机制从 RL 循环中分离出来，使 Rocket 能够在不重启整个任务的情况下恢复或调整单个组件。表 1 估算了一部分 RL 训练中，通过定向恢复与弹性运行时重配置所节省的训练时间与 GPU 时。

### 容错

Rocket 以恢复进展所需的最小范围进行恢复，保留健康组件与有效的在途工作。健康检查跟踪存活状态与训练进度，把停滞的进程视为不健康。

**Learner 恢复。**learner 失败时，控制器、rollout worker 与推理集群仍在继续运行（图 1）。learner 失败后，Rocket 暂停接收新问题并终止 learner 各 rank，而不是等待每个 rank 的 NCCL 超时。随后它重建 learner、恢复最新检查点，并重新连接到现有的控制器。课程状态与有效的待处理工作会被保留，已排队与在途的 rollout 可以在存活的服务上继续。在我们的运行中，仅恢复 learner 约需五分钟。我们在此期间保持推理继续运行，宁可承担潜在的 staleness 代价，也不让整个集群闲置。表 1 显示，learner 恢复在最近一次运行中贡献了超过 7% 的 GPU 时节省。

**推理恢复。**失败的推理副本可以在不重启健康副本或 learner 的情况下替换。如果反复的损失使存活推理 worker 的比例降到配置阈值以下，Rocket 会在集群调度器层面重启任务以恢复容量。

**逐级升级的恢复。**当组件本地的修复不够用时，Rocket 可以在现有 Ray 任务内重建，即表 1 中的「任务内恢复」（In-Job Recovery）。如果任务内恢复无法恢复进展或足够的健康容量，Rocket 可以在集群层面重新排队该工作负载。任务内恢复避免了集群调度与容器启动开销，节省了 0.42% 的训练算力。

**控制面隔离。**Ray head 与 Rocket 的 CPU actor 运行在纯 CPU 节点上，在我们部署中它们比 GPU 节点更稳定。这降低了 GPU 侧故障连带打垮任务监督或其他控制服务的概率。

### 弹性

支撑容错的组件边界，同样让我们无需完全重启就能调整任务。rollout 长度、模型能力与数据配比的变化，会在运行过程中改变 learner 与推理之间的平衡。Rocket 支持 *计算资源弹性*（compute resource elasticity）来调整组件规模，以及 *运行时弹性*（runtime elasticity）来改变训练行为。

#### 计算资源弹性

Rocket 独立伸缩 learner、推理 worker 与控制器服务，在瓶颈处增加容量，在别处释放多余容量。新的配置到来时，推理 worker 可以立即调整规模。对 learner，我们会等到下一次检查点保存之后再调整规模，以限制算力浪费。

组件的摆放必须尊重互连拓扑。在机柜级 Blackwell 集群上，空闲 GPU 数量足够并不必然意味着能在拓扑约束下组成可用的 worker 组。图 7 展示了两层调度：集群调度器把节点分配给任务，Rocket 则把拓扑兼容的组分配给各组件，并在任务内部复用已释放的节点。随着组件目标变化，Rocket 跟踪活跃分配与空闲容量；当合适容量不足时，其调度 actor 会申请额外资源。

我们保留一个足以替换一个 learner 分片（slice）的备用节点组。某个分片失败时，Rocket 使用备用组顶上，同时由自动扩容补齐备用组。这是用预留容量换取更快的恢复速度，在集群还有合适容量时可以支持反复的节点替换。

#### 运行时弹性

Rocket 暴露了带类型校验的运行时设置，涵盖推理容量与并发、工作准入、policy staleness 上限、批次打包与问题配比权重。图 7 显示 learner、推理 worker 与控制器会动态读取 Rocket 任务的运行时配置。各组件在定义好的边界处应用更新，例如一个训练步之后或一次采样操作之前。如表 1 所示，运行时弹性带来了 9.88% 的训练算力提升。

## 我们的前进方向

Rocket 并不是一个抽象系统——它正在实际驱动我们的聚合推理基准上的模型进展，图 8 展示了其中一部分。图中呈现的正是 Rocket 被设计来维持的长程 log-linear 攀升。这个聚合推理基准把数十个公开与内部评测整合为一个数字。MAI 的模型最近在该聚合基准上超过了 Claude Opus 4.8，并有望在几周内超过 GPT-5.6 Sol。

模型进展的稳定性与其当前所处位置同样重要。在整个运行过程中，攀升持续进行，既没有陷入平台期，也没有失稳，这让进一步的进展成为 RL 数据与算力的可预期函数。这让我们有信心：继续同时扩大这两者，就能持续把我们的模型推向前沿。基础设施只是这场攀升的要素之一，我们期待很快分享更多细节与模型结果。

我们在持续改进 Rocket，以支持更好的 RL、更长的 rollout、更复杂的 agentic 交互、更大规模的部署以及其他方向。随着我们向超级智能迈进，为 MAI 下一代更大的模型做好准备的工作尤其令我们兴奋。如果你想投身这些问题，[欢迎加入我们](https://microsoft.ai/careers/)。

## 引用

引用本文请注明：

The Microsoft AI Team, “RL infrastructure at Microsoft AI,” Microsoft AI, Nov 2026.

或使用 BibTeX 引用：

```
@misc{mai_rl_infrastructure,
  title={RL infrastructure at Microsoft AI},
  author={{The Microsoft AI Team}},
  howpublished={Microsoft AI},
  year={2026},
  urldate={2026-11-23},
  url={https://microsoft.ai/news/rl-infrastructure-at-microsoft-ai}
}
```
