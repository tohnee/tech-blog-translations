---
title: "「万物商店」如今开卖 Annapurna 芯片"
title_en: "The Everything Store Now Sells Annapurna Silicon"
subtitle: "AWS Re:Invent 2026 盘点：亚马逊携 Trainium3SR、Trainium4、Graviton5、Ergo 进军低延迟竞技场"
date: 2026-12-04
source: https://newsletter.semianalysis.com/p/the-everything-store-now-sells-annapurna
crawled: 2026-12-05
authors: ["Myron Xie", "Afzal Ahmad", "Wega Chu", "Julien Martin-Prin", "Kimbo Chen", "Clara Ee", "Dylan Patel"]
tags: []
audience: only_paid
paywalled: true
translated: 2026-12-05
---

# 「万物商店」如今开卖 Annapurna 芯片

> 原文：[The Everything Store Now Sells Annapurna Silicon](https://newsletter.semianalysis.com/p/the-everything-store-now-sells-annapurna) · SemiAnalysis

> ⚠️ 付费订阅文章：以下为公开可见的预览部分翻译，正文在付费墙处截断，并非全文。

**AWS Re:Invent 2026 盘点：亚马逊携 Trainium3SR、Trainium4、Graviton5、Ergo 进军低延迟竞技场**

亚马逊在其自研硬件与芯片组合上持续积累起令人瞩目的势头。我们在 Trainium2 深度解析中首次指出这一点，当时我们称亚马逊「正走在一条最终在芯片、系统以及软件编译器/框架层面提供有竞争力的定制芯片的道路上」。

一年后，亚马逊已在这条轨迹上稳步推进，我们当时把 Trainium3 称为「亚马逊 Basics 版 TPU」。

如今，紧随今年 Re:Invent 之后，亚马逊终于证明了自己。Trainium3 已登陆 InferenceX，并展现出相对 GB300 更优的每美元性能。与此同时，我们的微基准测试结果验证了 Annapurna 在 Trainium 微架构背后的设计哲学：一颗从零开始为 ML 负载打造的芯片。

这一进展正值亚马逊与其背后芯片团队 Annapurna 的关键时点。亚马逊正推动以商用芯片（merchant）方式对外销售自研芯片，而不再局限于通过 AWS 出租。这一点最早在亚马逊 2026 年 Q3 财报电话会上得到确认，CEO Andy Jassy 表示 Trainium3 明年将对外销售。[这一切源于亚马逊 2025 年 12 月的重组：Annapurna 这一亚马逊内部芯片团队被划入由 Peter DeSantis 领导的独立组织。](https://www.aboutamazon.com/news/company-news/andy-jassy-peter-desantis-amazon-leadership-update) 该组织直接向亚马逊 CEO Andy Jassy 汇报，而非 AWS CEO Matt Garman。这意味着 Annapurna 被视为 AWS 之外、拥有独立损益（P&L）的独立组织。我们认为，亚马逊有充分理由以商用芯片模式销售这些芯片——不仅是 Trainium，还包括 Graviton CPU。亚马逊在商用芯片市场上的竞争对手正收取高额加价，这为亚马逊提供了巨大机会。正如 Jeff Bezos 的名言：「你的利润就是我的机会。」

本文将梳理 Re:Invent 2026 的重点硬件发布，更重要的是分享亚马逊尚未披露的细节，包括 SRAM 芯片赛场的最新入局者 Trn3SR、更多 Trainium4 信息以及系统与网络架构。最后我们带来 Graviton5 的最新进展；在付费墙之后，我们还将分析为什么 Graviton5 拥有巨大的外部客户机会。

## Amazon Ergo

首先，从亚马逊加入开放前沿模型竞赛说起。在 Re:Invent 上，Amazon Frontier Model Research（FMR）发布了其开放权重模型 Amazon Ergo。Amazon Ergo 是一个 1.1 万亿参数的混合专家（MoE）模型。要点如下：

- 模型规模：总参数 1.1T，激活 55B
- MoE 配置：256 个路由专家中激活 top-8 + 1 个共享专家
- 注意力配置：GQA；滑动窗口注意力与全局注意力之比 = 3:1

Amazon Ergo 的模型架构非常保守。它没有采用 DeepSeek R1（2025 年 1 月）以来的任何架构创新，例如大规模激活研究（attention sink、门控注意力）、残差连接研究（hyper-connections、注意力残差）等等。尽管如此，我们仍赞赏 Amazon FMR 不盲目追逐花哨架构、专注于把数据管线做对的克制。

该架构中有两处设计尤为突出：FFN 专家与门控残差流。自 LLaMA 以来，SwiGLU 一直是开放模型事实上的 FFN 设计，并沿用至今。然而 Ergo 采用了 ReLU^2——这一设计由 [Keller Jordan 的 NanoGPT speedrun](https://x.com/kellerjordan0/status/1845865702579921318) 和 Nemotron 系列模型推广开来。ReLU^2 主要带来系统性能层面的收益。计算上，ReLU^2 为 `max(0, x)**2`，其简洁性允许算子融合（kernel fusion）与激活稀疏化优化。与 SwiGLU 相比，ReLU^2 还省去了一次额外的门控投影计算及相应权重。尽管有诸多好处，截至本文写作时，尚无开放前沿模型采用 ReLU^2。

与大多数保守的模型架构设计一样，Ergo 大量使用归一化以稳定训练并降低量化难度。除注意力中的逐头 QK 归一化外，Ergo 还在 Sandwich Norm 之上使用了一个保方差残差门。该门通过应用 [Bienaymé 恒等式](https://en.wikipedia.org/wiki/Bienaymé%27s_identity) 来保持输出残差流 `new_h` 的统计特性；由于输入 `x` 与输入残差流 `h` 均满足该恒等式的条件，`new_h 的方差` 得以保持。

![](https://substack-post-media.s3.amazonaws.com/public/images/68d5e5d4-a177-44ed-91ad-ff7480b4b83e_1920x1260.png)
*来源：vLLM*

## Trainium3SR

Trainium 家族迎来新成员，它也是今年 Re:Invent 最大的惊喜之一。但这对我们和 [Accelerator Model](https://semianalysis.com/accelerator-hbm-model/) 订阅者而言并不意外——我们早在 10 月初就向订阅者预告了这套新系统。

Trainium3SR 是一颗基于 SRAM 的低延迟解码芯片。至此，亚马逊与 Cerebras、Nvidia Groq 一同进入快速推理竞技场。

![](https://substack-post-media.s3.amazonaws.com/public/images/0e7d0eb7-9b12-4e9a-8e80-fb4563b983fe_1527x814.png)
*来源：Amazon、SemiAnalysis*

每个 Trn3SR 封装塞入了高达 4GB 的 SRAM，创下除晶圆级 Cerebras 之外的最大 SRAM 纪录。这几乎是 Nvidia Groq LP30 的十倍——后者每芯片仅有 500MB。单芯片容量提升，意味着在给定模型上装载并运行推理所需的流水线级数减少，从而降低延迟。Annapurna 通过在一个 MCM 封装内集成 4 颗光罩极限尺寸的台积电（TSMC）N5 裸片实现了这一点，而 LP30 只是单颗单片式光罩极限裸片。此外，相比计算单元，裸片面积大幅向 SRAM 单元倾斜，每芯片仅有约 1PF 的 FP4 算力。这是一笔划算的交换，因为低延迟解码极少受算力限制。采用 N5 制程、不用 CoWoS 和 HBM，使 Annapurna 得以绕开部分关键供应链瓶颈，能够快速上量。但在系统层面，它仍受制于传统 DDR5 服务器 DRAM——这是该系统的重要组件。

![](https://substack-post-media.s3.amazonaws.com/public/images/3fde754f-77a3-4ef5-b7df-412e4e51c172_1570x679.png)
*来源：Amazon*

凭借每芯片约 400TB/s 的 SRAM 带宽，亚马逊能拿出非常快的成绩并不令人意外！亚马逊展示的数据显示，Trn3SR 可以 2,200 tokens/s/user 的速度服务 1.1T 参数的 Ergo 1.0，相比仅用 Trn3 服务有 5 倍提速。当然，在不知道上下文长度、单轮还是多轮等信息的情况下，这些数字意义有限。对于能代表现代智能体（agentic）任务的负载，Trn3SR 实际可达的速度大概会低不少。

作为对比，Cerebras 在 1T 级模型上的实测成绩是：Kimi K2.6 跑出 981 tokens/s/user。那是一次单轮请求，序列长度很短，输入:输出 token 仅为 10,000:500，与智能体负载也相差甚远。

![](https://substack-post-media.s3.amazonaws.com/public/images/cec50cab-ae74-4c6d-a8f5-eadb79b95703_2048x878.png)
*来源：Artificial Analysis*

对 Cerebras 有利的一点是，上述成绩是在 CS-3 上取得的。新的 CS-4 每晶圆带宽翻倍，理应带来大幅提速。但 Cerebras 服务 Kimi K2.6 动用了约 20 片晶圆——这又回到了那个老问题：这些 token 非常昂贵！

### Trainium3SR 解码

在介绍整套 Trainium3SR 系统之前，有必要先说明 Trn3SR 在推理中的定位。Trainium3SR 是专用解码芯片，预填充（prefill）由基于 HBM 的 Trainium 服务器完成。Trainium3SR 设计上与 Trainium3 搭配，但也兼容 Trainium2 及未来各代 Trainium。

每台预填充服务器将其生成的 KV 缓存（KVCache）按层分片，通过 EFA 推送到 Trn3SR 计算 sled 内的 DDR5 DRAM 池中。

Trn3SR 芯片在空闲时将其拉入 SRAM。模型本身以流水线方式分布在各 Trn3SR 芯片上，每组芯片持有连续的一段层，token 逐级在 sled 之间流动；对大模型而言，还要跨机柜流动。

Trn3SR 有两种运行模式。UltraSpeed 模式下，它运行全部解码。UltraEfficient 模式下，它运行注意力-FFN 解耦（AFD），类似于 Nvidia 将 Groq LPX 与 Rubin 搭配的方式。更多内容参见我们对 Groq LPX 的深度解析。MoE 层在 Trn3SR 上运行，携带长上下文 KV 缓存的全局注意力层则运行在基于 HBM 的 Trainium3 上。与 LPX 不同，Trn3SR 还保留了窗口注意力层——它们只需要很小且有上限的 KV 缓存，因此大约只有四分之一的层需要回到 Trainium3。

### Trainium3SR 系统

Trainium3SR 复用了现有 Trainium3 PDS 风冷机柜的许多部件。新东西是 Trn3SR 计算 sled，其余全部沿用，包括 NeuronLink 交换托盘、背板、管理节点和供电。复用现有机柜加快了上市时间：大多数部件已完成验证并量产，系统 bring-up 时间被降到最低。这正是典型的 Annapurna 风格——追求上市与部署速度。

一个 Trn3SR 机柜最多可容纳 16 个 2U Trn3SR 计算 sled、4 个 1U NeuronLink 交换托盘，以及 2 个头节点托盘（各含一台双路 Intel Xeon CPU 主机）。

![](https://substack-post-media.s3.amazonaws.com/public/images/92b9d311-010c-4042-8522-fa5cc3aafb44_1270x1513.png)
*来源：Amazon、SemiAnalysis*

既然 Trn3SR sled 是这套系统的新增部分，我们就来仔细看看。

![](https://substack-post-media.s3.amazonaws.com/public/images/ad9f6ab6-f2b5-428d-89b6-09bc867ab716_1201x1315.png)
*来源：SemiAnalysis*

每个 sled 装有 8 个 Trn3SR 封装，合计 32GB SRAM，已接近每片 WSE-3 晶圆的 44GB SRAM。sled 内还有 1 个 1.6T Nitro v7 NIC、4 组由 CXL 控制的 DDR5 DRAM canister，以及 2 级 PCIe Gen6 交换机。背板附近布有重定时器（retimer），用于重定时离背板较远那排 Trn3SR 芯片的信号。交换托盘一侧没有重定时器（与 Trainium3 一致），Nitro 和 CXL 链路上也没有。下面逐一介绍这些部件的用途。

![](https://substack-post-media.s3.amazonaws.com/public/images/4b3569e1-1d47-435a-9b0c-2ea6ecbec209_1441x1633.png)
*来源：SemiAnalysis*

先说芯片。每个 Trn3SR 有多条 PCIe6/NeuronLink v3 数据通路。托盘内的芯片彼此相连，构成 mesh 网络；另有通道经背板连接 NeuronLink 交换机，把机柜内跨 sled 的芯片连起来；最后还有一条通到第一级 4 个 Astera Labs Scorpio 48L PCIe 交换机的路径，把加速器与托盘内其他部件连成一个「slice」。一个「slice」由 2 个 Trn3SR 芯片、1 个 PCIe 交换机、1 组 DRAM canister 和 400G 的 Nitro v7 NIC 带宽组成，每个 sled 有 4 个 slice。

因此，每个 PCIe 交换机的通道预算可以这样分配：x16 给 2 个 Trn3SR 芯片（即各 x8），x8 给 EFA NIC（使每个 slice 达到 400G 带宽），x16 给一组 DDR5 canister，最后 x8 作为上行链路接第二级 PCIe 交换机。我们认为，位于 EFA NIC 正上方的第二级 PCIe 交换机，接收来自 2 个第一级 PCIe 交换机的 2 路 x8，然后通过管理模块连接到 CPU 头节点。

### EFA

接下来是 Nitro EFA NIC 的角色。EFA 在 Trainium3SR 中承担两项关键任务：

1. **预填充到解码：** Trn3（或 Trn2，因为 EFA 向后兼容）预填充服务器先生成用户的 KV 缓存，并通过 EFA 网络传输到 Trn3SR。预填充服务器负责把 KV 缓存按层分片，使每层的 KV 缓存被送往持有该层的 sled。Trn3SR 一侧的 EFA NIC 随后把这份 KV 缓存直接送入 DRAM 池暂存。
2. **解码之间：** EFA 用于在跨多个机柜流水线化的模型中传递激活值。一个满配机柜有 128 个 Trainium3SR 芯片、共 512GB SRAM，刚好略低于装下 1T 参数模型权重所需的容量（FP4 下约需 530GB）。既然 1T 模型就需要 2 个机柜，那么数万亿参数级的模型即使不算 KV 缓存也要横跨多个机柜。跨机柜连接走 EFA 而非 NeuronLink，是因为 Trainium 现有跨机柜 NeuronLink 连接所用的 AEC 传输距离不足以经交换机到达其他多个机柜。要实现跨机柜连接必须依靠 NPO，待其成熟后将在未来引入。

Annapurna 认为，就上述任务而言，每个 slice 的 400G EFA 属于超额配置；之所以选 1.6T Nitro-v7 而非更便宜的上一代 NIC，是为了把延迟压到最低——亚马逊宣称单跳经一台交换机的延迟仅 3.6 微秒。未来几周我们将发布一篇关于 EFA 的 newsletter 深度解析，供想深入了解 EFA 网络的读者参考。

### DRAM 池

每个 sled 上的商用 DDR5 DRAM 池是这套系统的关键使能部件。每个 sled 带 4 组 DRAM canister，每组配 1 个 Astera Leo CXL 内存控制器，其 x16 链路拆成两个 x8，每一半各驱动一条 DDR5 通道。其容量比 sled 的 SRAM 大两个数量级，意味着每个 sled 有数 TB DDR5、每个 slice 有数百 GB。视所用 DRAM 模组的具体型号，每个 sled 容量可在 2-4TB 之间。

这个池子做三件事：

1. **它把预填充时序与解码时序解耦。** 如果预填充把 KV 缓存直接写进 SRAM，解码芯片就得为即将到来的请求预留 SRAM 空间，然后干等网络传输完成。即便在最好的 EFA 网络上也存在抖动和尾延迟，而这段时间里，SRAM 这个系统中最昂贵的资源只能闲置。改为预填充写入 DRAM 后，由于 DRAM 足够大也足够便宜，谁也不用协调谁在发什么、空间够不够。SRAM 芯片只有在完成上一个微批次的解码、腾出空档后才把 KV 缓存拉进来。对于多轮智能体负载，KV 缓存留在本地池中，不必每一轮都在预填充阶段重算。
2. **它把 KV 传输从「拉」变成「推」。** 在标准解耦架构中，由解码节点从预填充节点拉取 KV 缓存。Trainium3SR 服务的预填充 worker 数量庞大，若用拉取模式，解码侧要为成百上千个来源做全部编排。Trn3SR 服务器的资源有限，根本无力承担这种编排。亚马逊把它反了过来：预填充 worker 知道模型的层布局、知道哪些 sled 持有哪些层，于是把 KV 缓存按层分片，经 EFA 把每一片直接推进正确的 sled 池中。每次 KV 写入之后紧跟一个信号量（semaphore）落到 Trainium3SR 芯片上。芯片看到信号量且有空位时，就从池中把 KV 缓存拉进来，请求随即进入流水线。[正因如此，NIXL 大约在六个月前加入了对从预填充到解码的 KV push 支持](https://github.com/vllm-project/vllm/pull/35264)。
3. **它以毫秒级粒度换入换出用户。** 凭借深流水线和大量微批次，一个解码副本服务的用户远多于 SRAM 一次能容纳的数量。当一个用户完成生成（一轮结束或一次工具调用结束），其 KV 缓存被逐出回池，另一个用户的上下文被载入 SRAM。这种切换耗时在毫秒量级或更短。从本地 DRAM 做切换，避免了把 KV 缓存经网络来回传输——那会意味着更低带宽、更高功耗和更大抖动。解码引擎在处理当前微批次的同时还会预取下一个用户的 KV 缓存，于是只要 DRAM 池能在每个用户的驻留时间内重新填满一个 sled 的 SRAM KV 空间，载入开销就被计算掩盖（从而让 Trn3SR 保持高利用率）。这很适合长推理和编码输出；但对于短轮次的智能体循环，芯片更可能因等待 DRAM 或让空闲用户占着 SRAM 而陷入停顿。

这与竞品系统处理 KV 缓存的方式都不同，而且看起来是解决「如何把不断膨胀的上下文塞进本质上受内存约束的架构」这一问题的最合理方案。

Groq LPX 把 KV 缓存放在 GPU 一侧。在 Nvidia 的 AFD 设计中，有状态的注意力运行在 Rubin GPU 上、KV 缓存放在 HBM 里，无状态的 FFN 与专家层则跑在 LPU 上。系统中每个托盘的 FPGA 后面最多带 256GB DDR5，用于存放投机解码的草稿模型，或者在全部解码都跑在 LPX 上时存放 KV 缓存；但 LPU 要经 FPGA 桥接才能访问它，而不是在自己的 fabric 上直接挂载。

Cerebras 把解码留在晶圆上，依赖极高的 SRAM 带宽和跨晶圆流水线。其工作集不使用任何外部 DRAM，因此 KV 缓存也必须装进晶圆内。

### Trn3SR 的解码流水线

与 Cerebras 部署大模型的方式类似，Trainium3SR 把模型以流水线形式映射到芯片上。但不同之处在于，流水线中的每一层都通过张量并行分片到多个芯片上。Cerebras 由于片外带宽有限，无法用张量并行把单层有效分片到多片晶圆上。

每个 sled（或 sled 内的一组芯片）持有一段连续的层以及这些层的 KV 缓存。token 从第一级进入，依次流经每一级，最终在末端产出输出 token。流水线也可以跨机柜——这对万亿参数级大模型是必需的。跨机柜流水线中，激活值经 EFA 传给下一个机柜，延迟确实会比机柜内级间略高。

![](https://substack-post-media.s3.amazonaws.com/public/images/fa0d390f-3292-4301-82d4-15696dcfc66a_2048x1133.png)
*来源：Amazon*
![](https://substack-post-media.s3.amazonaws.com/public/images/ffd4ee08-9508-4c3c-8b8a-684d62f57586_2048x1111.png)
*来源：Amazon*

在亚马逊的示例映射中，每个流水线级由 4 个芯片组成、芯片间跑张量并行，每个 sled 有 2 个流水线级。第 0 级放 embedding，第 1 到 8 级各放 2 个 transformer 层，第 9 级放 LM head。流水线从机柜 0 进入机柜 1，再折返。对每一级，张量并行宽度按「装下该级各层权重 + 所有在途用户的 KV 缓存」来定，亚马逊在满足交互性目标的前提下，选择能容纳最大 batch 的最小 TP 宽度。微批次越小，每级延迟越低。

机柜内级间跳转经 PCIe、走 NeuronLink 交换托盘，耗时不到 1µs。跨机柜跳转走 EFA，视中间交换级数在 3.6 到 10µs 之间。跨机柜跳转在模型所跨的每个机柜边界各发生一次，只有在相隔更远的机柜之间才偶尔出现。这一代没有跨机柜 NeuronLink，待 NPO 成熟后，未来几代会引入。

亚马逊以张量并行和流水线并行为主要策略，而非专家并行。由于内存带宽极高，SRAM 芯片在低 batch 下就触及 roofline，一个给定 batch 只会激活部分专家。此外，专家并行的主要价值在于提高算术强度、让单位内存带宽产出更多 token——这对更受限带宽的 HBM 芯片很重要，对内存带宽充裕的 SRAM 芯片则不然。专家并行还会在专家之间增加路由流量，带来的延迟代价比流水线更高。

既然模型在 Trn3SR 上以固定流水线部署，那为什么还要 NeuronLink 交换机？直接在托盘之间做点对点直连，既能降低 BOM 成本，又能省掉一跳交换机的延迟，岂不更好？原因有二。第一是冗余：若某芯片或 sled 故障，交换机可以绕开故障节点路由，直连则做不到。第二，当某一层需要分片到多个 sled 上时，交换拓扑是更优解——交换机能让任意两芯片之间以更少跳数实现高带宽通信。

## Trainium3SR 对比 Groq 3 LPX 与 Cerebras

![](https://substack-post-media.s3.amazonaws.com/public/images/1872beca-957c-47fa-af57-631760fcbe62_1706x1380.png)

*来源：Amazon、Nvidia、Cerebras、SemiAnalysis*

Trainium3SR 进入的是一个已有两个规模化 SRAM 解码竞品的市场：Nvidia 的 Groq 3 LPX——基于 Nvidia 通过 200 亿美元 Groq 授权交易获得的 LP30 芯片；以及 Cerebras 的晶圆级 CS-3 与 CS-4 系统。我们长期以来一直质疑 Cerebras 架构背后的经济学，而现在，身为（或曾是）Cerebras 客户的亚马逊似乎也在质疑。

今年 3 月，亚马逊与 Cerebras 宣布达成多年合作，在 AWS 数据中心部署 CS-3 系统用于 Bedrock：Trainium 负责预填充，晶圆负责解码，两者经 EFA 相连。Trainium3SR 为亚马逊提供了一个更经济、且没有 Cerebras 晶圆级架构诸多问题的自研方案。Trainium3SR 的发布被同日宣布的 Nvidia-Cerebras 合作抢去了风头——正如我们向机构客户解释的那样，后者基本上是个「nothingburger」（雷声大雨点小）。但颇具讽刺意味的是，对 Cerebras 影响更大的其实是 Trainium3SR 的发布，因为它意味着亚马逊在快速解码上不再需要 Cerebras。

就 Trainium3SR 与 Nvidia Groq 的对比而言，有几个突出点。第一，无论单芯片还是整机柜，SRAM 容量都比 LPX 大得多。未来几代 LPU 能否通过封装技术大幅提升单芯片 SRAM 来补上这一差距，我们拭目以待。第二，亚马逊的 DRAM 池能有效承接 KV 缓存，而 Nvidia 干脆避免在 LPX 上解码注意力层。因此，Nvidia 的设计选择迫使客户去实现 AFD，而 AFD 本身会带来一些问题。想回顾 Nvidia Groq LPX 系统的读者，可参阅我们在 GTC 2026 的入门解析。

最后是 TCO（总拥有成本）。与亚马逊芯片组合的其他产品一样，我们预计亚马逊已通过对供应商强硬压价，把 Trainium3SR 的 BOM 成本压到了极限。AWS 内部只需承担 BOM 成本，而 Nvidia 客户的 LPX 系统要支付 70%+ 的毛利率溢价，这是可观的成本优势。亚马逊有充足空间以合理利润率定价、同时低于 Groq 的售价。我们将在即将推出的 [AI Hardware and Components Model](https://semianalysis.com/ai-hardware-and-components-model/) 中给出 Trn3SR 机柜的完整 BOM 分析。请联系我们的销售团队 [sales@semianalysis.com](mailto:sales@semianalysis.com) 登记意向、了解发布详情。

## Trainium4

接下来是 Trainium4。这次公布的 Trainium4 实际细节很少：更新了芯片标称规格，并预告芯片纵向扩展域（scale up world size）最大可达 1,152。信息有限是因为 Trainium4 还处于早期，芯片甚至尚未流片。去年此时的 Re:Invent 2025 上，Trainium3 已经流片、首批晶圆已在台积电（TSMC）投片。这次连图片或效果图都没有，但我们已向 [SemiAnalysis Accelerator Model](https://semianalysis.com/accelerator-hbm-model/) 订阅者分享了 Trainium4 的封装设计与 floorplan。想了解更多 Trainium4 信息，请联系 [sales@semianalysis.com](mailto:sales@semianalysis.com)。

![](https://substack-post-media.s3.amazonaws.com/public/images/44a8c10d-970f-4d6a-be99-f231309545b0_2048x989.png)
*来源：Amazon*

规格方面，Trn4 峰值 FP4 算力现在比 Trainium3 高 10 倍——去年 Re:Invent 首次预告 Trn4 时这一数字还是 6 倍。这一年来的提升有相当一部分来自 AI：Annapurna 团队用 Opus 找到了能效提升 30% 的方案，改善了 PPA。正如我们最早在 OpenAI 的 Jalapeño 上看到的，AI 辅助芯片设计已经真正到来，并且正在扩散。

![](https://substack-post-media.s3.amazonaws.com/public/images/a14bfa92-a122-4cc1-853c-c739be5c1c70_1527x798.png)
*来源：Amazon、SemiAnalysis*

其他规格保持不变：内存带宽 5 倍、内存容量 2 倍、NeuronLink 带宽 2 倍（通过升级到基于 PCIe 7 的 PHY 实现）。这意味着 Trn4 初期将配 8 组 HBM4 12 层堆叠。但要恰好实现 5 倍内存带宽需要 12Gbps 的引脚速率，我们认为 HBM4 达不到——三星（Samsung）HBM4 的上限约为 11Gbps，所以实际更接近 4.6 倍内存带宽。不过我们也了解到，亚马逊正为 Trn4 时间表订购 HBM4E 8 层堆叠，因此可能存在两个版本。这将推高带宽，甚至可能把内存带宽提升幅度拉到 5 倍以上。但代价是容量略降至 256GB 而非 288GB，因为堆叠层数减少带来的容量损失超过了 HBM4E 裸片密度提升的抵消作用。关于 HBM 堆叠层数降低的趋势，你可以在此处阅读更多内容。

虽然亚马逊在 Re:Invent 上没有展示任何系统层面的内容，但我们在这里分享一些细节。我们的 [AI Hardware and Components Model](https://semianalysis.com/ai-hardware-and-components-model/) 即将上线，订阅者将第一时间收到各大平台 AI 服务器架构的更新。发送邮件至 [sales@semianalysis.com](mailto:sales@semianalysis.com) 登记意向、了解更多！

系统将有两个主要设计版本。第一个版本是纯铜互联的 NL72x2 Teton Big Max；随后是 Teton Big Max Plus——一个 16 计算机柜的系统，将在 NPO（近封装光学）就绪后推出。

## Teton 4 Big Max：铜互联版本

![](https://substack-post-media.s3.amazonaws.com/public/images/91d80e83-3b3d-4418-9cad-9157c258d72a_2048x1890.png)
*来源：SemiAnalysis*

Trainium4 机柜的首个版本称为 Teton Big Max。该机柜由 18 个计算托盘和 10 个交换托盘组成，顶部 9 个计算托盘、底部 9 个（9-10-9 布局）。这使每机柜 Trainium4 封装总数达到 72 个，与 Teton 3 Max（液冷 Trainium3 UltraServer）持平。与 Teton 3 一样，跨机柜 AEC（现为 PCIe 7）用于在同一纵向扩展域内连接两个机柜单元，组成 144 的纵向扩展规模。

![](https://substack-post-media.s3.amazonaws.com/public/images/80cfa00f-f8ae-41b0-8199-112c8bd434b1_2048x1752.png)
*来源：SemiAnalysis*

计算托盘最大的变化在 PCB 与 flyover 线缆架构，其他特性有所升级但架构大体相似。每个 JBOG 托盘有 4 个 Trainium4 封装，每个 Trainium4（代号 Maverick）各占一块 Maverick PCB 板。我们预计 AWS 将采用 Molex 的 Si-Fly 连接器（经 Samtec 授权），用 flyover 线缆做跨机柜铜连接。每块 Maverick 板上每个 Trainium4 配一个 Si-Fly 连接器。Si-Fly 连接器后续将用于 NPO 模块，而在第一个版本中很可能用于跨机柜 AEC 连接。

那么，AWS 过去最早采用并倡导无缆化（cableless）设计，如今为什么又回到 flyover 线缆设计？因为在 UBB 上跑 128G PCIe 7 信号会非常吃力，何况信号还要跨机柜。

由于采用 Si-Fly 的 flyover 线缆方案以及计算托盘设计仍未定型，AWS 可能尚未完全抛弃 PCB UBB，而是采用 flyover 线缆与 UBB 并存的混合方案。UBB 将是使用 EM-896k2 的 HDI 板——这是一种采用 LDK2 玻璃的 M9 级 CCL。我们已在 [TPCA 要点纪要](https://semianalysis.com/institutional/tpca-2026-conference-note/) 中向机构订阅者详细讨论了 Trainium4 的 PCB 规格。

![](https://substack-post-media.s3.amazonaws.com/public/images/3c7c5ca5-5061-47dd-9405-498d632faf8a_1860x1857.png)
*来源：SemiAnalysis*

鉴于部分连接与 Trainium3 一样走 PCIe 6，Trainium4、Graviton5 与 k2v7 Nitro 卡之间的链路可以走 PCB。同时，每个 Trainium4 配一个 Si-Fly 连接器，很可能专用于跨机柜铜连接。因此这是一种混合架构：大多数链路走 UBB PCB，跨机柜铜连接走 Si-Fly flyover 线缆。

计算托盘的另一大看点是 PCIe 物料：重定时器、交换机和 gearbox。Trainium4 从 PCIe 6 升级到 PCIe 7，需要重定时器保证信号跨背板的完整性；flyover 线缆之前很可能也会加重定时器。PCIe 交换机用于本地纵向扩展链路和 k2v7 链路，拓扑与 Trainium3 类似。gearbox 用于把 PCIe 7 信号转换为 PCIe 6 信号，供 Graviton 和 k2v7 使用。这些 PCIe 物料来自 Astera Labs——后者刚刚发布了最新的 PCIe 7 Aries 7 产品组合。

在供应链端，AWS 正用 Trainium3 封装验证 Trainium4 设计。Mariana-XL 在一块 PCB 板上放两个 Trainium3（Mariana）封装。这块带 2 个 Trainium3 封装的 Mariana-XL 板，模拟的是带 1 个 Trainium4 封装的 Maverick 板。

## Teton 4 Big Max「Plus」：光互联版本

Trainium4 系统的第二个版本称为 Teton 4 Big Max「Plus」，将在首个版本之后半年推出。这是一个全光互联版本，通过 Si-Fly 连接器使用 NPO 模块。该版本中，每个计算托盘有 2 个 Trainium4，每个机柜 36 个计算托盘，合计每机柜 72 个 Trainium4。纵向扩展交换机放在独立机柜中，经光链路连接。整个系统共 16 个计算机柜，组成最大 NL1152 的纵向扩展系统。我们将在下文纵向扩展部分介绍其网络拓扑。此外还有一个隐藏的受益标的——光连接器厂商，我们将在 [AI Networking](https://semianalysis.com/ai-networking-model/) 和 [AI Hardware and Components Model](https://semianalysis.com/ai-hardware-and-components-model/) 中披露。

## Trainium4 纵向扩展网络

Trainium3SR 在数据包跨机柜时使用 EFA；有了 Trainium4，亚马逊可以把这一跳留在 NeuronLink 上。我们预计 Trainium4 机柜有两个变体：铜互联版和 NPO 版。铜版把纵向扩展域限制在两个 72 芯片机柜，NPO 版则可扩展到 1,152 个活跃芯片。Trainium4 NPO 的互联协议应主要采用 PCIe 7，但亚马逊也宣布了 NVLink Fusion 选项，两者都应运行在 PCIe gen7 PHY 之上。

### Teton Big Max：铜互联 Trainium4

在 Teton Big Max 上，每个芯片有 160 条纵向扩展通道：64 条连接托盘内其他芯片，80 条连接背板，16 条连接相邻机柜上的对应芯片。不计协议开销，这让每个 Trainium4 芯片在机柜对之间每个方向获得约 2 Tbps 带宽。

在背板上，每个 Trainium4 芯片以每交换机 8 条通道连接全部 10 个交换机，合计 80 条物理通道，其中 16 条留作冗余。使用 320 通道的 PCIe gen7 交换机时，一台交换机能接 36 个芯片各 8 条通道、耗用 288 条通道。要覆盖机柜内全部 72 个芯片，每机柜需要 2 个平面、各 10 台交换机。要把平面数降到每机柜 1 个，亚马逊需要 576 通道的 PCIe gen7 交换机——预计将在周期中段推出。

![](https://substack-post-media.s3.amazonaws.com/public/images/e3c1ed69-eeed-4c3b-ac10-7a2e5f49acec_2048x1007.png)
*来源：Amazon、SemiAnalysis AI Networking Model*
![](https://substack-post-media.s3.amazonaws.com/public/images/6dcffb43-7c43-4a9a-bb85-e290b1ee2436_2048x1007.png)
*来源：Amazon、SemiAnalysis AI Networking Model*

### NPO 版 Trainium4

AEC 的传输距离把纵向扩展域限制在 2 个机柜，而光互联把 NeuronLink 延伸到了 16 个计算机柜。Trainium4 的光互联版本称为 Teton Big Max Plus，它改变了通道的走向：每个计算托盘有 2 个 Trainium4 芯片，彼此之间用 32 条电通道相连；其余 128 条活跃通道送往封装旁 4 个 32 通道光引擎。

按每通道 128G 计，每个芯片跨机柜每方向约有 16 Tbps 带宽，是铜版的 8 倍。光纤侧超额配置，每芯片 144 条通道，其中 16 条为冗余备份。按每芯片到本平面每台交换机各 1 条通道计算，每个平面有 144 台交换机。

在 NL288 规模下，1 个平面的 320 通道 PCIe gen7 交换机就足够。但从 NL576 起，纵向扩展域需要 2 个 320 通道交换机平面，或者 1 个 576 通道 PCIe gen7 交换机平面。在 320 通道交换机的配置下，托盘上每个芯片接入不同平面，这意味着数据包必须经托盘上另一个芯片中转，才能到达接在另一平面上的芯片。而在 576 通道配置下，所有芯片接入同一平面，任意一对芯片都能经一台交换机通信。

在 NL1152 规模下，1,152 个活跃芯片均分到 2 个 576 通道 PCIe gen7 交换机平面，每平面 576 个芯片——这正是更高端口数（radix）的价值所在。若把 1,152 个芯片分到 4 个 320 通道交换机平面，在这套托盘设计下会形成两对互不连通的平面对。

![](https://substack-post-media.s3.amazonaws.com/public/images/fcaccc52-9bad-4d3b-ad19-fda6991cbf5c_2048x939.png)
*来源：Amazon、SemiAnalysis AI Networking Model*
![](https://substack-post-media.s3.amazonaws.com/public/images/4ec09147-15a8-49b1-b107-ae5e02e3e8aa_2048x939.png)
*来源：Amazon、SemiAnalysis AI Networking Model；图中为 1,152 个活跃芯片*

## Graviton5 扩张

![](https://substack-post-media.s3.amazonaws.com/public/images/23653a82-fe2a-40e1-9767-594749da2910_2048x1152.png)
*来源：Amazon*

在 AI 芯片之外，亚马逊还把 Graviton5 EC2 产品组合扩展到 13 个实例家族：在 2026 年早些时候推出的 M9g(d)、C9g(d)、R9g(d)、T9g 家族基础上，新增了存储优化型（I9g 与 I9ge，配最高 45 TB 与 120 TB 第三代 Nitro SSD）、网络优化型（C9gn）以及大内存型（X9g、X9gd 与高频 X9gdz）实例。

今年早些时候我们已介绍过 Graviton5：192 个 Arm Neoverse V3 核心、固定 3.3 GHz，192 MiB 共享 L3 缓存分布在 10×14 CMN-S3 mesh 上，64 条 PCIe 6.0 通道，12 通道 DDR5-8800。Graviton5 由 4 个计算 die 组成，每个 48 核，每封装合计接近 2 个光罩面积的台积电（TSMC）N3 先进制程硅片。

X9gdz 是 AWS 为拿下商用电子设计自动化（EDA）负载推出的产品。芯片设计流程——如 RTL 仿真、布局布线（P&R）、静态时序分析（STA）和物理验证——要遍历庞大而不规则的网表与版图图结构，这些图结构很难放进缓存，多线程扩展性也差，单任务超过 8-32 核后往往收益递减。这类负载需要高单线程性能、高内存带宽、每活跃核心足量的 L3 缓存，以及数 TB 内存来把全芯片数据库留在内存中，还需要快速的本地 NVMe 暂存盘。Synopsys、Cadence 和西门子（Siemens）按核心或作业槽位收取许可费，慢核心会进一步受罚。相比之下，标准 Neoverse V3 核心为面积与能效而设计，而非追求最高频率——在 C9g、M9g、R9g、X9g 上最高只有 3.3 GHz。

![](https://substack-post-media.s3.amazonaws.com/public/images/a7a469e6-0707-4b40-9c1c-1ded476496d0_2048x1152.png)
*来源：Amazon*

在 X9gdz 实例上，Graviton5 通过禁用每插槽一半核心，把频率推到 3.75 GHz，比基准高 14%。核心数减半使每核心内存带宽翻倍、每核心 L3 缓存很可能也翻倍；每核心内存容量与 X9g(d) 相同，为 16 GiB/核，总计 1536 GiB，而 X9gd 为 3072 GiB。

![](https://substack-post-media.s3.amazonaws.com/public/images/4b73b9ee-4cd2-4ca7-8b98-680ecb11f834_2048x1152.png)
*来源：Amazon*

亚马逊报告的成绩是：相对由 AMD EPYC Turin-HF（全核 5 GHz）驱动的可比 X8aedz 实例，逻辑仿真快 29%、STA 快 17%、P&R 快 5%、signoff 快 2% 以上，同时声称成本和功耗更低。这一相对 x86 的领先酝酿已久：Annapurna 多年来一直用 Graviton 设计并流片 Trainium、Graviton 和 Nitro 芯片，推动 Synopsys、Cadence 和西门子为其 EDA 工具做 Arm 优化。

然而，这一对比用的是 AMD 2024 年发布的 Zen 5 Turin 硅片。X9gdz 进入预览时，正值 Zen 6 Venice 登场，其对标的只是上一代 x86 基准。Venice-HF 每插槽 96 核、最高 5.3 GHz，配 384 MiB L3 缓存和 16 通道 DDR5-8000 或 MRDIMM-12800。叠加 Zen 6 的 IPC 提升、更高的内存带宽与缓存，基于 Venice 的继任者很可能全面夺回 EDA 领先地位，并在更多负载上大幅拉开差距。

![](https://substack-post-media.s3.amazonaws.com/public/images/2a54fa5e-0cab-40f0-ba26-680ad1055fcc_2048x1152.png)
*来源：Amazon*

C9gn 是唯一搭配亚马逊新款 1.6 Tbps Nitro v7 卡与第五代弹性结构适配器（EFA）的独立 Graviton5 家族，其他 Graviton5 实例仍用 Nitro v6。这张 1.6 Tbps 网卡由两个 192 核 Graviton5 插槽共享，各配 16 条 PCIe 6.0 通道。与 C8gn 不同——后者把 600 Gbps 客户流量分摊到两个 96 核 Graviton4 插槽——C9gn 中每个 Graviton5 插槽分得 800 Gbps 带宽，其中客户可用 600 Gbps，其余 200 Gbps 预留给存储与系统流量。亚马逊宣称，对虚拟防火墙、代理等网络设备，C9gn 相对 C8gn 的数据包处理性能最高提升 50%、互联网网关带宽达 2 倍；大规格实例还开放 EFA5，用于低延迟缓存层与 AI 数据编排。

接下来在付费墙之后，我们将分析为什么我们认为 Graviton 对外部商用客户是有吸引力的产品，以及亚马逊 RNG 网络的优势。

## Graviton 的商用芯片机会
