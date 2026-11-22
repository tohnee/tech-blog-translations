---
title: "Astra for Law 领跑法律智能"
title_en: "Astra for Law leads in legal intelligence"
date: 2026-11-17
source: https://openai.com/index/astra-law-6-2/
crawled: 2026-11-21
category: research
translated: 2026-11-21
---

# Astra for Law 领跑法律智能

> 原文：[Astra for Law leads in legal intelligence](https://openai.com/index/astra-law-6-2/) · OpenAI 博客

我们最新的模型配置在多个基准上取得领先成绩。现在，每一位 ChatGPT Enterprise 客户都可以申请访问。

今天，我们发布更新版 Astra for Law——它在 Harvey LAB-AA 上达到当前最佳水平（state-of-the-art），并在 Vals AI 的 Legal Research Bench 上名列前茅。我们还向所有 ChatGPT Enterprise 客户开放了通过 Trusted Access Program 申请访问的通道，包括通过 API 访问。

Astra for Law 是 [GPT‑6.2 Astra](https://openai.com/index/introducing-gpt-6-2-astra-sol) 的一个模型配置——GPT‑6.2 Astra 是我们最新、最强大的前沿模型。它将 GPT‑6.2 Astra 与扩展后的法律搜索索引相结合，并配有指导模型研究问题、权衡法律权威依据、撰写答案的指令。今天的配置在 LAB-AA 测试中拿到满分成绩的频率，比第二名 GPT‑6.2 Astra 高出近 40%。

自 9 月我们把 Astra for Law 引入包括 [Cooley](https://openai.com/index/cooley-gopublic/)、[Ropes & Gray](https://openai.com/index/ropes-gray-ai-diligence/) 和 [Sullivan & Cromwell](https://openai.com/index/sullivan-cromwell/) 在内的一小批律所以来，我们的研究团队快速推进了一系列创新，改进其法律推理能力，并把法律搜索索引扩大了超过三分之一。在 [Vals AI 的 Legal Research Bench](https://www.vals.ai/benchmarks/legal_research) 上，通过全部检查的研究答案占比在不到两个月内从约 46% 升至 53.8%。

随着世界日益复杂，律师扮演着越来越重要的角色。他们塑造着我们依赖的几乎所有系统：谈判推动商业运转的协议、在法庭上为人们的权利辩护、起草我们所有人赖以生活的法律。正因如此，我们把法律列为 OpenAI 的研究重点：把最好的智能交到最好的律师手中。

## Harvey LAB-AA 第一名

> 「Astra for Law 6.2 在我们的各项基准上相较此前的 Astra 模型都是实质性进步。它撰写的简报更全面、论证更充分，在我们的成对比较评审中，近 90% 的场合被认为优于 GPT‑6 Astra 的作品。值得注意的是，这种深度上的提升并未以牺牲此前模型的准确性为代价——我们持续观察到 Astra 系列模型在 LAB 上的幻觉率处于最低一档。」

—Julio Pereyra，Harvey 法律研究负责人

Harvey 的 Legal Agent Benchmark（LAB）测试模型能否从头到尾完成一项法律任务。[LAB-AA](https://artificialanalysis.ai/evaluations/harvey-lab-aa) 是 Artificial Analysis 对该测试的版本。它用 Harvey 开发的 120 项任务、覆盖 24 个法律领域来测试模型——从起草质询提纲、审查商业租约，到为收购中的股权变动制定策略。要获得满分，答案必须满足任务的每一项要求，且不出现幻觉，即做出源文件不支持的重大论断。

Astra for Law 排名第一，在 20.8% 的任务上获得满分，领先于 GPT‑6.2 Astra 的 15.0% 和 Muse Wonder Full 的 13.1%。

![对比 LAB-AA 任务满分占比的柱状图。](https://images.ctfassets.net/kftzwdyauwt9/7elvsIiYJS1aSNbqPreAcY/55c27a90181e7ac9e5acecbda4057cd0/astra-for-law-labaa-ranking.png?w=3840&q=90&fm=webp)

Astra for Law 以 20.8% 排名第一，获得满分的频率比 Muse Wonder Full——本次评估中得分最高的非 OpenAI 模型——高出约 **59%**。

Astra for Law 还以**每项任务少 54% 的输出量**拿到这一最高分，平均每项任务约输出 64,000 个 token，而 Muse Wonder Full 为 139,000 个。对按用量付费的法律团队来说，这可能是预算之内与超支之间的一道分水岭。

![以对数刻度展示平均输出 token 与 LAB-AA 满分率关系的散点图。](https://images.ctfassets.net/kftzwdyauwt9/6Nh3rzJD9qBELDLc4elOlF/56576a8bdc979857681eb7c834bb7a83/astra-for-law-labaa-output-tokens.png?w=3840&q=90&fm=webp)

每个点代表一个模型配置。位置越高，表示获得满分的任务越多；越靠左，表示输出 token 越少——其中包括模型在推理和撰写时生成的文本。Astra for Law 平均每项任务约输出 64,000 个 token，并在 20.8% 的任务上获得满分；Muse Wonder Full 则为 139,000 个 token 和 13.1%。图中没有任何配置以更少的输出 token 达到 Astra for Law 的分数。

### 每项任务的幻觉比 Claude Opus 5.5 少 95%

幻觉在法律工作中是不可接受的。一条凭空捏造的引用可能让律师失去客户的信任、法庭上的公信力，以及多年积累的声誉。正因如此，减少幻觉一直是 Astra for Law 的优先目标。在 Artificial Analysis 最新的 LAB-AA 对比中，Astra for Law 与 GPT‑6 并列取得**最低的实质性幻觉率**：每项任务 0.03，而 Claude Opus 5.5（次低的非 OpenAI 模型）为 0.59。值得注意的是，Astra for Law 在该评测中的表现还包括：**满足全项通过标准的任务实现了零实质性幻觉**。

![按 LAB-AA 任务对比实质性与轻微幻觉的分组柱状图。](https://images.ctfassets.net/kftzwdyauwt9/7lXN8zH60iSckZoa3uUJ1g/458f711e3dd648cb213c56fdd9216956/astra-for-law-labaa-hallucinations.png?w=3840&q=90&fm=webp)

Astra for Law 平均每项任务产生 0.03 个实质性和 0.06 个轻微幻觉。Claude Opus 5.5 平均每项任务产生 0.59 个实质性和 0.51 个轻微幻觉——实质性幻觉约为前者的 20 倍，轻微幻觉约为 8.5 倍。

在同一批 120 项任务上，Artificial Analysis 还统计了可能使读者在实质问题上被误导的幻觉论断。Astra for Law 平均每项任务 0.03 处此类错误，并列对比中的最低水平，约为常规 GPT‑6.2 Astra（0.06）的一半。

在本次测试的每一款 OpenAI 配置中，幻觉都少于 Claude Opus 5.5——后者是该指标上最好的非 OpenAI 结果。Opus 5.5 平均每项任务 0.59 个实质性幻觉，约为 Astra for Law 的 20 倍。

## Vals AI Legal Research Bench 上的领先者

我们把法律列为 OpenAI 的研究重点，专门组建了一支研究团队来加速前沿法律智能的创新。衡量其进展的一个早期标尺来自 [Vals AI 的 Legal Research Bench](https://www.vals.ai/benchmarks/legal_research)，该基准由执业律师就美国联邦法和州法出题。答案必须覆盖全部必答要点并通过来源核查。9 月，Astra for Law 在约 46% 的问题上获得满分。在 Vals AI 11 月 16 日的评估中，它在 208 个问题中的 112 个上获得满分（53.8%），**在不到两个月内提升了约 8 个百分点**。在全部问题上（含部分得分），它拿到了**可用总分的 90.9%**。

![展示 Astra for Law 获得满分的法律研究问题占比从 9 月的约 46% 升至 11 月的 53.8% 的柱状图。](https://images.ctfassets.net/kftzwdyauwt9/2RURPevom7fTBKWOiMyUuS/77e388efb49ae2400998d71d411e56cc/astra-law-vals-research-progress.png?w=3840&q=90&fm=webp)

在不到两个月内，Astra for Law 获得满分的法律研究问题占比从约 46% 升至 53.8%，提升约 8 个百分点。

![对比各系统在 Vals AI Legal Research Bench 上表现的散点图，Astra for Law 以绿色标识位列高分系统之列。](https://images.ctfassets.net/kftzwdyauwt9/4vax0s3HoU2udcjEtl7l46/6dd776a1833b2f6cacac42f8fcecc485/astra-law-vals-system-comparison.png?w=3840&q=90&fm=webp)

Astra for Law（绿色）位于 Vals AI Legal Research Bench 高分系统的核心集群之中。

以模型配置的方式构建 Astra for Law，让我们能够始终站在前沿的最前端——此处即 [GPT‑6.2 Astra](https://openai.com/index/introducing-gpt-6-2-astra-sol)。在这一基础之上，我们根据执业者的反馈迭代打磨 Astra for Law 的具体设置与指令，教会它像资深律师那样推理和写作。我们还在持续打磨它的工具，例如法律搜索索引。自 9 月以来，索引规模扩大了 34%，新增超过 8,000 万个 URL，包括**英国、澳大利亚和加拿大**等国际司法辖区。今天，更新后的索引覆盖超过 3.1 亿个 URL，涵盖[已发布的美国有约束力判例法（precedential case law）的 99.9% 以上](https://wiki.free.law/c/courtlistener/help/data-coverage/case-law)。

下图展示了模型配置如何既吃到前沿创新的速度红利，又在其上叠加让它对律师真正有用的特定要求。在 Harvey 自己的 Legal Agent Benchmark 上，GPT‑6 Astra 在 **4.6%** 的任务上满足了每一项要求；GPT‑6.2 Astra **性能提升两倍**，在相同条件下完成 **14.6%**；换上法律配置后，这一数字升至 **16.2%**，比 GPT‑6.2 Astra 多完成 11% 的问题。

![Harvey Legal Agent Benchmark 各模型满足全部要求的任务占比：GPT-6 Astra 4.6%；GPT-6.2 Astra 14.6%；Astra for Law 6.2 16.2%。](https://images.ctfassets.net/kftzwdyauwt9/38EGkb4OZvdEeyQ0u6J8hb/949faf5ace6376bf617549e8395e35bc/astra-for-law-harvey-lab-all-pass.png?w=3840&q=90&fm=webp)

这张图同时展现了前沿智能的发展速度和模型配置带来的影响。满分率从 GPT‑6 Astra 到 GPT‑6.2 Astra 提升两倍以上，再经法律配置又提升 11%。该测试来自 Harvey 自己的 LAB（不同于前文讨论的 LAB-AA）。

## 律师如何使用 Astra for Law

> 「我们非常荣幸能够预览 Astra for Law 的早期版本，这些版本是带着法律领域的实际用例来构建的。无论是诉讼还是交易类事务，模型都展现出令人印象深刻的研究深度和对法律权威依据的敏感度。即使在如此早期的阶段，它们也让人感到：一个扎根于最新且全面的研究之上的法律专用 AI，已经迈出了重要一步。」

—John Savva，Sullivan & Cromwell 合伙人

Astra for Law 最有意思的可能性，正在由那些把它用于日常工作的律师塑造。在律所客户和 OpenAI 自己的法律团队中，早期用户正在围绕自己的执业领域构建参考资料，用更严苛的质疑检验自己的论证，并寻找应对立法变化的新方式。

例如，OpenAI 的早期用户正在用 Astra for Law 做以下事情：

* **让你的论证面对最强的对手。** Astra for Law 的一个常见用法是作为对练伙伴。一位竞争法领域的律师把对某部成文法的解读交给它，请它站在对立面展开论证，依据包括立法历史、法院判决以及其他语言版本的法律文本。
* **在「建议」与「要求」之间划出界线。** 一位政策律师在研究一份拟议的监督法案时，想知道独立审查员将拥有多大权力：如果审查员要求整改，开发者是否必须照做？针对这类问题，这位律师把每项义务的通俗解读与法案原文逐条并排放置，以便快速判断文本支持哪一种解读。
* **带着最难的问题开启与外部律师的首次通话。** 当业务部门考虑进入一个陌生行业时，一位产品律师用 Astra for Law 梳理哪些规则将适用于拟议的业务活动。这样，第一次通话就不必花在索取泛泛的高层建议上，而是能把真正争议的焦点摆到外部律师面前。
* **把一堆政策文件变成一个工作流。** 一位法务项目经理用 Astra for Law 把监管程序和公司政策转化为面向同事处理来件案例的工作流，让他们可以自动决定何时要求补充信息、何时结案、何时升级给律师。
* **打造你希望成文法自带的指南。** 一位竞争法领域的律师把 Astra for Law 与 ChatGPT 的建站工具结合，为团队常用的法规添加注释。同事在阅读某一条款时，可以悬停查看术语的定义、点击链接查阅解释该条款的材料，并看到团队上一次遇到该条款时给出的建议。

## 把 Astra for Law 带进你的执业实践

从今天起，每一位 ChatGPT Enterprise 客户都可以在管理控制台中通过 Trusted Access Program 申请 Astra for Law。如果你的团队已有访问权限，在 ChatGPT 中选择 `gpt-6.2-astra-law` 即可。客户也可以通过[此表单](https://openai.com/business/contact-sales-legal/)申请 API 访问权限，把 Astra for Law 集成到自己的工具中。

法律行业正处在转折点上。当技术改变企业所能成就之事、世界变得日益复杂且相互关联，律师面临着一个前所未有的机会，去塑造我们如何理解这个时代——不仅是为了他们所服务的客户，更是为了所有生活在他们参与起草的规则之下的每一个人。

我们相信，最好的律师配上最好的智能，足以回应这个时刻。我们才刚刚起步。我们迫不及待想看到你把这门专业带向何方。
