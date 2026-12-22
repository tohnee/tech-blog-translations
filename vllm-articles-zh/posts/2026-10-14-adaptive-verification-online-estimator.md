---
title: "没有置信头的自适应验证"
title_en: "Adaptive Verification Without a Confidence Head"
date: 2026-10-14
source: https://vllm.ai/blog/2026-10-14-adaptive-verification-online-estimator
crawled: 2026-12-22
translated: 2026-12-22
---

# 没有置信头的自适应验证

> 原文：[Adaptive Verification Without a Confidence Head](https://vllm.ai/blog/2026-10-14-adaptive-verification-online-estimator) · vLLM 博客

作者：Giancarlo Delfin（Inferact）

[#speculative-decoding](https://vllm.ai/blog/tags/speculative-decoding)[#performance](https://vllm.ai/blog/tags/performance)

![用在线拟合的接受率估计器做自适应验证](https://vllm.ai/blog-assets/figures/2026-10-14-adaptive-verification-online-estimator/cover.png)

用在线拟合的接受率估计器做自适应验证

## TL;DR

所有基于草稿模型的投机器（speculator）类型现在都支持置信度打分。在没有置信头（confidence head）的情况下，一个**在线拟合估计器**从草稿器的 logits 中导出一个特征，用来预测目标模型接受它的概率，并将其直接用作自适应验证的置信分数。估计器的系数被持续拟合，以适应流入的数据流量。该特性合入于 PR [#52228](https://github.com/vllm-project/vllm/pull/52228)，对没有置信头的草稿模型通过 `enable_adaptive_verification` 启用。

## 背景

vLLM 的[自适应验证](https://github.com/vllm-project/vllm/pull/47808)（Adaptive Verification，AV）允许在投机解码期间只验证草稿 token 的一个子集。在接受概率较低的草稿 token 上运行目标模型前向之前，先把它们从 batch 中裁掉，从而节省算力。这项优化在服务大 batch size 时尤其有益，因为在该区间 GPU 已是算力受限。更多细节见[这篇 vLLM 博客](https://vllm.ai/blog/2026-08-14-dspark-adaptive-verification)。

AV 需要每个 token 的接受概率估计，这正是它此前只支持 DSpark 草稿器的原因。DSpark 模型通常自带置信头：草稿器每个位置隐状态上的一个小线性层，被训练成一个“目标模型会不会接受这个 token”的二分类器。

## 问题

缺少置信头的草稿模型，例如 EAGLE、MTP、DFlash 和部分 DSpark checkpoint，完全无法使用 AV。要用上它，这些草稿器需要一个逐 token 的接受估计，而添加置信头意味着重新训练草稿器——对人们已经在服务的众多现成 checkpoint 来说，这并不可行。

## 先前工作

用草稿器自身的置信度作为接受率的代理是成熟做法。[EAGLE-2](https://arxiv.org/abs/2406.16858) 表明 EAGLE 的草稿概率与接受率紧密相关，并用它来生长和重排动态草稿树。[Draft & Verify](https://arxiv.org/abs/2309.08168) 及若干后续工作在草稿器概率低于固定阈值时停止起草。[SpecDec++](https://arxiv.org/abs/2405.19715) 则训练一个专门的接受预测头，思路与 DSpark 的置信头类似。在每种做法中，草稿置信到接受率的映射要么被直接使用，要么离线学习。

AV 需要的不只是好的排序。它的预算决策会把预测的接受概率求和并与实测成本权衡，因此预测必须针对所服务的具体模型对和负载做校准——这正是下一节介绍的在线拟合估计器所提供的。

## 解决方案：在线拟合的接受估计器

我们添加了一个轻量逻辑回归，它从草稿分布导出的单个标量——草稿器最可能 token 的对数几率（log-odds）——来估计每个草稿 token 的接受概率。它有一个共享斜率和每个草稿位置各一个截距，因此一个 *K*-token 草稿器总共只需要 *K* + 1 个参数。这些参数在正常验证过程中由目标模型已经产生的接受/拒绝决策在线拟合。任何现成的草稿 checkpoint 都能免费获得 AV。

本节余下部分讲设计的两半：估计器给什么量打分，以及它的系数如何在服务期间被拟合。

### 给分布打分

给定草稿 token 的置信分数用按位置的逻辑回归估计：

$p=σ(ω\cdot logit(q_{max})+β_{i})$

其中 ω 是所有草稿位置共享的拟合斜率，βi 是按位置的拟合截距，*q* 是草稿分布。换一种对数几率形式可以看清关系：

$logit(p)=ω\cdot logit(q_{max})+β_{i}$

logit(*q*max) 是估计器的特征，即草稿最可能 token 的对数几率。直观上，它代表草稿模型对自己预测的置信程度。它经系数 ω 和 βi 线性变换，用来预测草稿被目标模型接受的对数几率。其 sigmoid 就是 *p*，即估计的接受率，被用作 AV 的置信分数。

#### 其他考虑过的特征

若干备选特征因各种原因被考虑后放弃。评估一个特征时我们最关心的四条主轴是：

1. **无损性**——该特征是否会在投机解码期间使输出分布产生偏倚。
2. **曲线下面积（AUC）**——随机选一个被接受的草稿、其分数高于随机选一个被拒绝草稿的概率。它度量应接受与应拒绝的草稿之间的**区分力**。值越高区分能力越好，0.5 相当于随机。
3. **Log-loss**——预测接受概率的平均负对数似然，它惩罚自信的错误答案、奖励校准。值越低，预测给定草稿真实接受概率的能力越好。
4. **期望校准误差（ECE）**——按预测接受概率把草稿分箱，然后度量每箱内平均预测与平均观测频率之间的误差，按箱内数量加权。它度量**校准**，值越低，为得分相近的草稿赋予与其真实频率相符概率的能力越好。

无损性是特征必须具备、不可协商的性质。否则我们就破坏了投机解码输出目标模型精确分布这一根本保证。AUC 和 ECE 对 AV 的裁剪决策都重要，但方式不同。AUC 对存活概率的**局部排序**很重要：

```
survival = confidence_probs[idx_mapping].cumprod(dim=1)
...
winners = flat.topk(draft_budget).indices
```

AUC 保证更可能被接受的草稿 token 优先于较不可能者入选。另一方面，ECE 对**全局**预算决策很重要：

```
num_tokens_to_estimated_accepted_tokens = np.concatenate(
    ([num_sampling_requests], num_sampling_requests + np.cumsum(scores))
)
costs = draft_cost_ms[...] + verify_cost_ms[...]
...
draft_budget = int(np.argmax(num_tokens_to_estimated_accepted_tokens / costs))
```

概率被求和后除以实测成本表。ECE 保证估计的接受 token 数量与现实相符。

下表是各种试验过的特征及其四类得分。它们在约 450 万条带标签草稿上测量，数据来自服务 DeepSeek-V4-Flash + DSpark（temp=1，top-p=0.95，并发 64）、关闭 AV 的过程，覆盖五个数据集：SPEED-Bench 2k 低/高熵、GSM8K、HumanEval 和 MT-Bench。最后两行是参照而非拟合特征：草稿器的 *q*max 不经拟合直接用作接受概率，以及训练出的置信头的分数。

| feature | lossless | AUC | log-loss | ECE |
| --- | --- | --- | --- | --- |
| log(*q*max) | yes | 0.8069 | 0.4813 | 0.0592 |
| log(*q*max) − log(*q*2nd) (top-2 margin) | yes | 0.8156 | 0.4437 | 0.0105 |
| *H*(*q*) (entropy) | yes | 0.8321 | 0.4577 | 0.0638 |
| −log(−log(*q*max)) | yes | 0.8336 | 0.4289 | 0.0103 |
| **logit(*q*max)（已随版发布）** | **yes** | **0.8336** | **0.4284** | **0.0100** |
| logit(*q*sampled) | no | 0.8553 | 0.4040 | 0.0152 |
| −log(−log(*q*sampled)) | no | 0.8554 | 0.4075 | 0.0193 |
| *q*max（不拟合，直接用作概率） | yes | 0.8259 | 0.4880 | 0.0736 |
| **训练的置信头（trained confidence head）** | **yes** | **0.8191** | **0.4449** | **0.0052** |

logit(*q*sampled) 和 −log(−log(*q*sampled)) 在表中 AUC 明显优于所选特征，但没有被采用，因为基于它们做裁剪会使输出分布产生偏倚。两者都读取 *q*sampled，即草稿器实际抽到的那个 token 的概率。基于该值的函数裁剪一个草稿，会让“是否在位置 *i* 验证”的决策依赖于 *x*i 本身，于是幸存的草稿不再服从 *q* 分布。标准拒绝采样以概率 min(1, *p*/*q*) 接受一个 token，前提是 *q* 就是草稿 token 的采样分布。而基于 *q*sampled 的裁剪会使输出的分布偏向草稿器置信更高的 token。[1](#user-content-fn-1)

*q*max“不拟合”那行说明了我们为什么要拟合，而不是像 EAGLE-2 构建草稿树那样直接使用草稿器自身的概率。直接使用时，草稿器的 top-token 概率对草稿的排序其实好于训练的置信头（AUC 0.8259 对 0.8191）。但它校准不佳。在带标签草稿上，它的平均预测是 0.784，而观测接受率为 0.723；其 ECE 比随版发布的 logit(*q*max) 特征差 7 倍（0.0736 对 0.0100）。草稿器的 top-token 概率只反映草稿器对自己预测的置信程度，而不反映目标模型是否会同意。这种一致性还受采样设置和负载影响。在线拟合直接从目标的接受/拒绝决策学习这一映射，得到更好的校准，而这正是预算决策所依赖的。

我们最终选择了 logit(*q*max) 特征，它在合理开销下取得了 AUC 与 ECE 的良好平衡。它也是一个自然的选择，因为它与我们试图估计的量在对数几率尺度和分辨率上一致。

#### 与训练的置信头对比

如上表所示，对 DeepSeek-V4-Flash + DSpark，估计器在 AUC 和对数似然损失上都优于置信头，但在 ECE 上落后。下表概括了差异：

|  | AUC ↑ | log-loss ↓ | ECE ↓ |
| --- | --- | --- | --- |
| 估计器 logit(*q*max) | **0.8336** | **0.4284** | 0.0100 |
| 训练的置信头 | 0.8191 | 0.4449 | **0.0052** |
| **Δ（估计器 − 置信头）** | **+0.0146** | **−0.0166** | +0.0048 |

不过，把第一个草稿从平均中剔除后，情况大为改观：

|  | AUC ↑ | log-loss ↓ | ECE ↓ |
| --- | --- | --- | --- |
| 估计器 logit(*q*max) | **0.8352** | **0.4420** | 0.0103 |
| 训练的置信头 | 0.8075 | 0.4743 | **0.0090** |
| **Δ（估计器 − 置信头）** | **+0.0278** | **−0.0323** | +0.0013 |

此时两者在校准上几乎打平。按位置的 AUC 分解有助于解释原因：

![DeepSeek-V4-Flash + DSpark 在 7 个投机 token 下，在线估计器与训练置信头的按位置 AUC，基于 447 万条带标签草稿。置信头在第一个位置领先；估计器从第二个位置起领先，两者在第五个位置之后都下降。](https://vllm.ai/blog-assets/figures/2026-10-14-adaptive-verification-online-estimator/auc-by-draft-position.png)

DeepSeek-V4-Flash + DSpark 在 7 个投机 token 下，在线估计器与训练置信头的按位置 AUC，基于 447 万条带标签草稿。置信头在第一个位置领先；估计器从第二个位置起领先，两者在第五个位置之后都下降。

置信头在第一个草稿位置是更好的预测器，但估计器从第二个位置起取得领先。差距随深度拉大，到最后一个位置估计器领先 0.08 AUC。两个预测器也都在第五个位置之后下滑。这可能是因为 DSV4-Flash 的 DSpark 声明的块大小为 5，草稿器从未在更深处训练过，所以草稿本身在那里变差。

由于存活概率是累乘，且第一个草稿位置总是承载一个请求的最高分，它较少成为预算削减的那个 token。估计器的优势恰好在裁剪发生的地方，这解释了估计器为何能在端到端性能上匹敌置信头。

### 拟合系数

系数 ω 和 βi 在请求的在线服务期间被持续重拟合。上一个解码步提出的草稿 token 在下一个解码步由目标模型验证。只有直到第一次拒绝（若有）为止的草稿 token 才可用于训练，因为目标模型已明确给它们打了标签（接受或拒绝）。

我们使用迭代重加权最小二乘（IRLS）来最小化预测对标签的对数似然损失。这一最小化在对数似然损失的二阶泰勒近似上进行。ω 和 βi 的优化步通过求解方程组得到

$HΔθ=-g$

其中 Δ**θ** 是共享斜率 ω 和按位置截距 βi 的增量，**H** 是损失函数的 Hessian，形状为 (*K* + 1) × (*K* + 1)，**g** 是损失函数的梯度，大小为 *K* + 1。

每固定 *N* 个解码步后做一次重拟合。在这段时间的每个解码步中，我们累积 Hessian 和梯度值，它们由这一轮收集的系数、特征和标签导出。这样把一轮内的内存上界控制在 *O*(*K*²)，与之相对，收集原始标签则需要 *O*(*N* × *B* × *K*)。在该轮最后一步求解方程组并更新系数。

正如可以料到的，更深的草稿比更浅的草稿更少被接受。因此较深的草稿位置在一轮内可能得不到足够标签。为缓解这对重拟合过程的影响，做了两个设计决策：

1. **共享斜率**：斜率在所有草稿位置间共享，以防止深度处数据变稀导致的噪声更新。预测对斜率误差远比截距误差敏感，因此共享让牛顿步良定。此外，实测表明共享斜率在精度上几乎不付出代价（仅 0.0002 AUC 和 0.0003 log-loss）。
2. **步长阻尼**：每个系数的更新按支持证据量以公式 *n* / (*n* + 常数) 缩放，其中 *n* 是已打标签草稿的数量。这保证标签较少的较深位置移动更保守，避免基于噪声的更新。

#### 斜率与截距的角色

拟合系数在多组模型/数据集组合上被跟踪，两类参数的行为截然不同。

**固定模型对、改变负载**：在五个负载上分别独立拟合 DSV4-Flash + DSpark，斜率几乎不动（0.51 到 0.55），与负载难度不相关（与草稿平均熵的相关系数 r = −0.08）。截距恰恰相反：第一个草稿位置的截距与草稿熵的相关系数达 r = −0.89，在较可预测的负载上约为 0.5–0.6，在最不可预测的负载上降到 0 以下。

| Dataset | Acceptance Rate | Mean Draft Entropy | Slope ω | Intercept β0 |
| --- | --- | --- | --- | --- |
| gsm8k | 0.781 | 0.562 | 0.5365 | +0.478 |
| humaneval | 0.751 | 0.669 | 0.5135 | +0.486 |
| speed-bench 2k low-entropy | 0.755 | 0.703 | 0.5087 | +0.610 |
| mt-bench | 0.714 | 0.800 | 0.5495 | +0.181 |
| speed-bench 2k high-entropy | 0.642 | 1.077 | 0.5197 | −0.089 |

**再改变模型对**：斜率在各模型对之间从 0.45 到 0.59 不等，但在每一对内部保持紧凑。截距在各对之间也不同，所以与斜率不同，它们不是单条轴的属性。

| Model | nspec | Slope ω | ω sd | Intercept β0 |
| --- | --- | --- | --- | --- |
| DeepSeek-V4-Flash + DSpark | 5 | 0.5013 | 0.0250 | +0.279 |
| MiMo-V2.5-Pro-FP4 + DFlash | 8 | 0.5197 | 0.0415 | −1.000 |
| Inkling-NVFP4 + MTP | 8 | 0.5859 | 0.0349 | −0.572 |
| Muse-Glimmer-30B + DFlash2 | 7 | 0.4450 | 0.0323 | +0.167 |

两张表放在一起读，指向一种分工。斜率度量草稿模型对自己何时正确的自知程度。这是目标/草稿对与草稿采样方法的属性，所以只改负载时它几乎不动。截距吸收其余部分：每个草稿位置的基础接受率，它随深度下降，在更不可预测的内容上降得更多。该基础接受率既依赖模型对也依赖负载，所以截距沿两条轴移动而斜率只沿一条。

## 基准测试

我们对三个此前完全无法使用 AV 的 checkpoint（MiMo-V2.5-Pro-FP4 + DFlash、Inkling-NVFP4 + MTP 和 Muse-Glimmer-30B + DFlash2）做了基准，同时以 DSV4-Flash + DSpark + 估计器、DSV4-Flash + DSpark + 置信头作为参照。下面的收益以 AV 关闭对开启、温度 1.0、top-p 0.95、并发 64，在四个数据集上测得。

![自适应验证带来的输出吞吐量收益，AV 关闭对开启，涵盖 MiMo-V2.5-Pro、Inkling-NVFP4、Muse-Glimmer-30B，以及分别使用在线估计器和置信头的 DeepSeek-V4-Flash + DSpark，四个数据集，并发 64](https://vllm.ai/blog-assets/figures/2026-10-14-adaptive-verification-online-estimator/gain-by-dataset-with-dsv4.png)

自适应验证带来的输出吞吐量收益，AV 关闭对开启，涵盖 MiMo-V2.5-Pro、Inkling-NVFP4、Muse-Glimmer-30B，以及分别使用在线估计器和置信头的 DeepSeek-V4-Flash + DSpark，四个数据集，并发 64

与固定验证相比，在线估计器在相同投机长度下于所有被测数据集上都是赢的。但这个收益本身并不能说明全部。常常可以找到更小的固定长度，在特定并发下胜过最大投机长度下的 AV。下面的帕累托曲线以 DSV4 + DSpark 在一组固定投机长度扫描和最大投机长度下的 AV 测得：

![DeepSeek-V4-Flash + DSpark 在一组固定投机长度和使用在线估计器与置信头的自适应验证下的吞吐量与交互性对比](https://vllm.ai/blog-assets/figures/2026-10-14-adaptive-verification-online-estimator/dsv4-frontier-throughput-vs-interactivity.png)

DeepSeek-V4-Flash + DSpark 在一组固定投机长度和使用在线估计器与置信头的自适应验证下的吞吐量与交互性对比

在所有测过的并发上，在线估计器与置信头的性能大致相当。但在线估计器的定位不是置信头的替代品，而是没有置信头时的即插替代。让我们看看它在一个目前没有置信头的模型对上的表现。下面是 MiMo-V2.5-Pro-FP4 + DFlash 在一组固定投机长度扫描和 AV 下的帕累托曲线：

![MiMo-V2.5-Pro-FP4 + DFlash 在一组固定投机长度和使用在线估计器的自适应验证下的吞吐量与交互性对比](https://vllm.ai/blog-assets/figures/2026-10-14-adaptive-verification-online-estimator/mimo-frontier-throughput-vs-interactivity.png)

MiMo-V2.5-Pro-FP4 + DFlash 在一组固定投机长度和使用在线估计器的自适应验证下的吞吐量与交互性对比

在 7 个并发中的 5 个上，AV 位于吞吐-交互前沿。

## 局限

- 目标模型的注意力后端必须支持变长验证。这与 DSpark AV 已有的前置要求相同。
- MTP 和 EAGLE 从 AV 获益不如 DFlash 和 DSpark。因为这些自回归投机器为可能在验证前被裁掉的草稿 token 付出相对更大的起草成本。

## vLLM 用法

AV 通过投机配置启用。对一个 (1) 没有置信头且 (2) 其所有后端都支持变长注意力的草稿模型，在线估计器会被自动选择：

```
vllm serve <target_model> \
  ...
  --speculative-config '{
    "model": "<draft_model>",
    "method": "<method>",
    "num_speculative_tokens": <num_speculative_tokens>,
    "draft_sample_method": "probabilistic",
    "enable_adaptive_verification": true
  }'
```

## 致谢

这项工作由 Giancarlo Delfin（Inferact）完成，并直接建立在 Lucas Wilkinson（Red Hat）与 Benjamin Chislett（NVIDIA）的自适应验证之上。

## 脚注

1. 可以用一个只有 [*a*, *b*] 两个 token 的简单词表例子来说明这种偏倚。假设 *p* = [0.5, 0.5]，*q* = [0.2, 0.8]，且当 *q*(*x*) < 0.5 时草稿 token 被裁出不验证。抽到 *a* 会被裁掉，目标模型从自己的分布 *p*(*x*) 采样一个 token。而抽到 *b* 会进入验证：该 token 以概率 min(1, *p*(*b*)/*q*(*b*)) = 0.625 被接受，否则被拒绝并从残差 norm(max(0, *p* − *q*)) = [1, 0] 重采样，得到 *a*。在拒绝采样下，*p*out(*a*) = *q*(*a*)·*p*(*a*) + *q*(*b*)·(1 − 0.625) = 0.4，*p*out(*b*) = *q*(*a*)·*p*(*b*) + *q*(*b*)·0.625 = 0.6。这与目标的 [0.5, 0.5] 分布不同，违反了投机解码的无损保证。[↩](#user-content-fnref-1)
