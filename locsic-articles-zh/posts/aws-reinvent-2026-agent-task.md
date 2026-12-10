---
title: "AWS re:Invent 2026：当云开始核算一个 Agent 任务"
title_en: "AWS re:Invent 2026: When the Cloud Starts Counting the Cost of an Agent Task"
date: 2026-12-04
source: https://locsic.com/zh/thinking/aws-reinvent-2026-agent-task/
zh_source: official
crawled: 2026-12-10
---

# AWS re:Invent 2026：当云开始核算一个 Agent 任务

> 原文：[AWS re:Invent 2026：当云开始核算一个 Agent 任务](https://locsic.com/zh/thinking/aws-reinvent-2026-agent-task/) · Locsic 观点（官方中文版）

---

![当云开始核算一个 Agent 任务](https://locsic.com/media/articles/aws-reinvent-2026-agent-task/cover-site.png)

*本文以拉斯维加斯当地截至 2026 年 12 月 2 日的发布为基础，补入 12 月 3 日的技术创新主题演讲（Technical Innovations Keynote）。*

让一个售后 Agent 处理退款。它先查订单和付款状态，再核对当时有效的售后条款；遇到例外，可能要换更强的模型重新判断；最后，它得确认自己有权退款，还得知道款项是不是真的退了。模型生成 token 的速度，只决定其中一部分体验。订单接口慢、规则用错版本，或者支付系统已经退了款、回执却丢了，都会让这个任务失败。

带着这笔退款再看 re:Invent，发布会就好理解了。这批发布里没有出现按退款成功次数计费的云服务定价。AWS 做的是把过去散落在模型 API、数据平台和业务代码里的成本与约束，逐步纳入同一套可观测、可管理的基础设施。

## 一、AWS 给推理准备了两条路：把生成做快，把容量做足

**Trainium3SR（下文简称 3SR）最值得关注的地方，是把推理的两个阶段交给不同的芯片。** Trainium3 负责 Prefill，读入提示词并建立 KV 缓存；带片上 SRAM 的专用芯片负责 Decode，逐个生成 token。软件层早已能把两阶段调度到不同卡池；AWS 这次进一步改变了硬件分工。在并发低、追求单个请求生成速度的场景，Decode 容易受内存读取限制，片上 SRAM 可以提高这一段的读取速度。代价是片上容量有限，Prefill 与 Decode 两侧的模型切分、KV 交接和排队都要重新设计。省下的生成时间，不能再耗在等待另一个卡池上，否则提速会被抵消。

![图 1｜Prefill 经 EFA（AWS 的高性能网络适配器）交给 3SR；交接延迟和生成速度分开测。](https://locsic.com/media/articles/aws-reinvent-2026-agent-task/fig1-trainium3sr-two-chips.png?locsic_rev=8298b2317494dfa5)

图 1｜Prefill 经 EFA（AWS 的高性能网络适配器）交给 3SR；交接延迟和生成速度分开测。

*[原理示意，据 Amazon 发布绘制](https://www.aboutamazon.com/news/aws/aws-trainium3sr-ai-inference-chip) · [EFA 交接出处](https://www.investing.com/news/transcripts/aws-at-reinvent-2026-betting-on-faster-ai-infrastructure-93CH-5065213)*

Amazon 用自己的新模型 Ergo 演示：Trainium3 单独运行时超过 **400 输出 tok/s**，配合 3SR 最高 **2,200 输出 tok/s**。这是特定模型的展示，3SR 仍是**有限预览**。最先受益的可能是连续生成大量代码或长思考链的任务。如果生成原本只占一个任务总时长的五分之一，即使那一段加速五倍，整个任务的速度也只提高到约 **1.19 倍**，还没扣两阶段交接的开销。AWS 另外更新了 **Trainium4** 路线图：相对 Trainium3，官方目标约为 **10 倍 FP4 算力、5 倍内存带宽、2 倍内存容量**，预计 2027 年下半年可用。这一代能给训练和通用推理扩大多少有效产能，还需要端到端实测。[Trainium3SR 与 Trainium4 发布](https://www.aboutamazon.com/news/aws/aws-trainium3sr-ai-inference-chip) · [CEO 演讲 30:52](https://www.youtube.com/watch?v=Q4zmoZfJdEs&t=1852s)

![图 2｜Amazon 发布的 Trainium3SR 产品图片。图中外观用于产品识别，不代表内部互联拓扑。](https://locsic.com/media/articles/aws-reinvent-2026-agent-task/fig2-trainium3sr-product.jpg?locsic_rev=b185ef14155a8141)

图 2｜Amazon 发布的 Trainium3SR 产品图片。图中外观用于产品识别，不代表内部互联拓扑。

*[官方图片：Amazon](https://www.aboutamazon.com/news/aws/aws-trainium3sr-ai-inference-chip)*

**12 月 3 日，AWS 补充了 Trainium4 的互联目标。** AWS Trainium 首席架构师 Ron Diamant 表示，单个 Scale-up 域计划连接 **1,000 颗以上芯片**，NeuronLink 带宽目标为 Trainium3 的 **2 倍**。上一代已上线的 Trn3 UltraServer 单域上限是 144 颗。更大的域有望让大型 MoE 的专家通信更多留在同一互联域内，但实际收益取决于跨柜拓扑、All-to-All 尾时延（最慢那部分请求的延迟），以及链路故障后能保住多少有效训练吞吐。千芯片规模仍是路线图，尚无公开实测。 [Diamant 署名文章](https://www.amazon.science/blog/aws-trainium4-delivers-the-full-value-of-4-bit-ai-with-almost-nothing-wasted) · [技术演讲逐字稿](https://www.investing.com/news/transcripts/aws-at-reinvent-2026-betting-on-faster-ai-infrastructure-93CH-5065213) · [AWS Trn3 规格](https://aws.amazon.com/ec2/instance-types/trn3/)

与此同时，AWS 把 NVIDIA Rubin 做成了两种可预订的产品：俄勒冈的 **8 卡 P7-Rubin**，以及弗吉尼亚北部的 **72 卡 P7-VeraRubin UltraServer**。两者均已正式可用，目前通过 Capacity Blocks 提供，在 AWS AI Factories 中也可用。AWS 称 8 卡实例面向推理模型（长思考链）和多模态模型的推理，模型规模最多约 1 万亿参数，以及基于强化学习的后训练；72 卡单 NVLink 域的价值，则要看大型 MoE 和训练任务能否把原来跨节点的密集通信留在柜内。再跨柜时，考验的是 EFA 网络（AWS 的高性能网络适配器）、并行策略和故障后的恢复效率。AWS 还预览了 **Graviton5 C9gn + Nitro v7**，最高标称 600 Gbps，面向网络代理、缓存和数据编排。对于工具调用密集的 Agent，CPU 和网络同样可能拖住整轮任务。[Rubin P7 发布](https://aws.amazon.com/about-aws/whats-new/2026/12/amazon-ec2-p7-verarubin-rubin-available/) · [C9gn 预览](https://aws.amazon.com/about-aws/whats-new/2026/12/ec2-c9gn-instances-preview/)

![图 3｜NVIDIA 官方的 Vera Rubin 机柜级平台展示；不代表 AWS P7 的实际机房或配置。](https://locsic.com/media/articles/aws-reinvent-2026-agent-task/fig3-vera-rubin-nvl72.jpg?locsic_rev=e14b3e791c1dcec6)

图 3｜NVIDIA 官方的 Vera Rubin 机柜级平台展示；不代表 AWS P7 的实际机房或配置。

*[官方图片：NVIDIA](https://www.nvidia.com/en-us/data-center/vera-rubin-nvl72/)*

这批产品也给 Token 工厂（大规模推理服务商）提供了一个现成的定价检验。同在俄勒冈，8 卡 Rubin 和 8 卡 B300 的预订标价分别是 **206.67 和 129.168 美元/实例小时**。其他成本相同，要打平实例成本，Rubin 必须在**整个付费窗口**（Capacity Blocks 的租用时段）内，按相同质量和时延档位，完成约 **1.60 倍**于 B300 的任务量。算这个比值时，要把预热和闲置的时间，以及高峰过后的尾时延算进去。在严格交互档和宽松批处理档，答案完全可能不同。判断新一代硬件是否值得买，应当看一张**按时延分档的容量表**，而不是一条峰值吞吐纪录。[AWS Capacity Blocks 价目表](https://aws.amazon.com/ec2/capacityblocks/pricing/)

![图 4｜8 卡实例、72 卡单 NVLink 域与跨柜扩展分开看。1.60× 按俄勒冈 Capacity Blocks 标价计算。](https://locsic.com/media/articles/aws-reinvent-2026-agent-task/fig4-rubin-p7-sizing.png?locsic_rev=6e23ad76e78f3f14)

图 4｜8 卡实例、72 卡单 NVLink 域与跨柜扩展分开看。1.60× 按俄勒冈 Capacity Blocks 标价计算。

*[分析图，据 AWS 实例公告绘制](https://aws.amazon.com/about-aws/whats-new/2026/12/amazon-ec2-p7-verarubin-rubin-available/)*

## 二、模型越多，越需要有人决定该用哪一个

**Ergo 让 AWS 有了自己主打性价比的模型。** 它已可从 Bedrock 调用，权重也按 Amazon 自有许可证开放。按标准全球跨区推理档计价，输入、输出价格分别是 **1 和 3 美元／百万 token**。Amazon 自行运行并公布的评测中，DeepSWE 上，Ergo 的 pass@1 是 **74.2%**，Kimi K3.1 Pro 为 **77.9%**；到 Terminal-Bench Science 0.1，Ergo 为 **21.3%**，GPT-6 Astra 是 **67.9%**。这份评测结果同时说明了它适合什么：常规软件工程任务值得引入 Ergo 做成本对照，难而长的任务还得看更强模型能多完成多少任务。开放权重提供了自托管的选择；3SR 演示的速度只对应 3SR 部署，Bedrock 的报价只对应托管服务，两个数字不能合起来看。[Ergo 发布与评测](https://www.aboutamazon.com/amazon-ergo) · [Ergo 官方价目表](https://aws.amazon.com/products/ergo/pricing/)

**Bedrock Gateway 和 Smart Routing** 把这个选择变成了平台能力。前者把身份、模型权限、周期支出上限和备用模型放到统一入口；后者在同一模型家族内按请求选模型，可以先用影子流量观察。两者仍处在**受限预览**。Smart Routing 的早期结果是：在质量相当的前提下，节约 **40%–50%** 的推理成本，基线是始终使用该家族中最强的模型。已经人工把任务分给不同模型的客户，实际节约幅度需要重测。与此同时，AgentCore 的成本估算功能开始预览，按会话、调用链和子步骤列出推理、计算、记忆、网关和工具的成本。企业终于有机会看到一笔退款为什么贵，而不只是月底得知它一共用了多少 token。[网关和路由预览](https://aws.amazon.com/about-aws/whats-new/2026/12/amazon-bedrock-gateway-smart-routing-gated-preview/) · [AgentCore 成本可观测性](https://aws.amazon.com/about-aws/whats-new/2026/12/agentcore-agent-fleet-cost-visibility/)

![图 5｜模型网关、Smart Routing 与成本归因分别处理不同问题。](https://locsic.com/media/articles/aws-reinvent-2026-agent-task/fig5-bedrock-layers.png?locsic_rev=57414e291d720ba9)

图 5｜模型网关、Smart Routing 与成本归因分别处理不同问题。

*[职责示意，据 AWS 发布绘制](https://aws.amazon.com/about-aws/whats-new/2026/12/amazon-bedrock-gateway-smart-routing-gated-preview/)*

推理调度和运营入口之间也有一条清楚的分界：**推理调度**负责把请求放到合适的副本，决定是否复用 KV、是否排队；**运营入口**（如前面说的 Bedrock Gateway）负责谁有权用哪个模型、能花多少、失败换模型后怎么记账。llm-d 这类开源推理调度系统处理的是前者，后者仍需运营这套系统的一方自己负责。一个客户任务重试三次，运营方可能承担三次上游成本，却只交付了一次结果。账本要分别记任务和尝试，否则“便宜的模型”很容易变成昂贵的服务。[llm-d](https://github.com/llm-d/llm-d)

## 三、Agent 能否上线，往往取决于它读了什么、最后做了什么

回到那笔退款。Agent 需要先找到适用的条款，再从订单系统核实事实。已正式可用的 **AWS Context** 从不同来源构建业务语义图，通过 MCP 提供检索和查询。它的意义是让多个 Agent 可以共享对客户、订单和条款关系的理解。它也有一个具体的工程取舍：两个不同权限的文档描述同一实体时，先写入的来源决定节点权限，后来的文档对该节点的更新会被拒绝。后来那份文档里关于该实体的内容不会进入图，文档其余部分照常接入。这也意味着图上没查到的信息，可能仍存在于有权访问的源系统里。企业试点要测文件修订、删除和撤权后，图、源数据及最终回答是否一致。[AWS Context 发布](https://aws.amazon.com/about-aws/whats-new/2026/12/aws-context-is-now-generally-available/) · [多文档权限规则](https://docs.aws.amazon.com/context/latest/userguide/source-acls-unstructured-multiple-documents.html)

![图 6｜AWS Context 把数据接入、权限同步、图谱构建与 Agent 查询分层。](https://locsic.com/media/articles/aws-reinvent-2026-agent-task/fig6-aws-context.png?locsic_rev=905b72d684d48c42)

图 6｜AWS Context 把数据接入、权限同步、图谱构建与 Agent 查询分层。

*[原理示意，据 AWS 官方架构图绘制](https://docs.aws.amazon.com/context/latest/userguide/how-it-works-architecture-flow.html)*

**Athena powered by DuckDB** 解决的是查询历史数据时的等待。它把 DuckDB 带入托管的分布式查询服务，支持 Arrow 流式结果和 Iceberg v3；处在预览的 **Aurora PostgreSQL → S3 Tables** 则把事务数据在分钟级复制为 Iceberg 表。两者配合，适合让 Agent 多轮探索历史记录并做归因。AWS 给出的 Athena 最高 **2 倍速度、成本最多低 50%**，是在大数据集上相对 Athena v3 的结果；这一预览版的实际表现要看查询组合。对于退款是否已经完成这种即时状态，仍应回到事务源核实。[Athena/DuckDB 预览](https://aws.amazon.com/about-aws/whats-new/2026/12/amazon-athena-now-powered-by-duckdb/) · [Aurora 与 S3 Tables 集成预览](https://aws.amazon.com/about-aws/whats-new/2026/12/aurora-postgresql-s3-tables-preview/)

最后一步才轮到 **AWS Greenlight**。这项预览服务从成文制度起草规则，也从 Agent 的运行记录里归纳规则，由人审定；审定后的规则部署到 AgentCore Gateway 或 Strands Box，在 Agent 之外、每个动作执行前做确定性检查。提示词里的“超过限额不要退款”是一条给模型的指示；工具真正执行前检查金额和审批状态，则是一项系统控制。验收时可以故意在任务运行中撤销审批，再让该任务继续执行；也可以模拟退款已经成功、回执却丢失。前一种情况下应该拒绝执行，后一种情况下不能重复退款。规则通过验证，不等于业务系统的幂等、对账和回执问题得到解决。[AWS Greenlight 预览](https://aws.amazon.com/about-aws/whats-new/2026/12/aws-greenlight-preview/)

![图 7｜工具执行前检查权限，执行后用交易回执确认结果。最右侧是业务系统责任。](https://locsic.com/media/articles/aws-reinvent-2026-agent-task/fig7-greenlight-check.png?locsic_rev=fda751463fde19d4)

图 7｜工具执行前检查权限，执行后用交易回执确认结果。最右侧是业务系统责任。

*[原理示意，据 AWS 发布绘制](https://aws.amazon.com/about-aws/whats-new/2026/12/aws-greenlight-preview/)*

## 四、展望：云能把账算清，才有机会卖更高一层的服务

AWS 一边推出 Ergo 和自己的芯片，一边继续扩大与 OpenAI、Anthropic 的合作：两家的托管 Agent 方案进入 Bedrock 预览，双方也宣布通过 **AWS AI Factories** 把模型推理延伸到客户自己的数据中心。对 AWS 来说，企业最后选哪家模型，并不妨碍它经营统一的身份、数据接入和交付体系。对客户来说，本地推理只解决模型在哪里运行的问题；日志、密钥、运维权限和故障后的流量去向，也要逐项写进交付边界。合作公告本身不能回答某个站点何时能交付、最低承诺多少容量。[OpenAI 与 AWS 合作](https://openai.com/index/openai-aws-reinvent-2026/) · [Anthropic 与 AWS 合作](https://www.aboutamazon.com/news/aws/aws-anthropic-claude-on-premises-managed-agents)

未来一年，有三个信号能检验这套路线：**3SR** 能否给出多模型、不同并发档的价格和 P99；**网关**能否在降级、重试时同时守住质量和预算；**企业数据与执行控制**能否在权限改变、工具超时和运行时重启后，仍留下可复核的证据。前一个决定推理专用芯片能覆盖多大的市场，后两个决定企业敢把多少工作交给 Agent。

对独立的算力和系统厂商来说，没必要复制 AWS 的全栈。可以先把自己负责的部分交付得更清楚：**某档时延能接多少负载，某份合同如何计量、容量在什么情况下收回，一次失败如何追溯并对账。** 以那笔退款为例，财务部门关心的是退对一笔款花了多少，客服关心的是客户等了多久，风控关心的是谁批准、最终有没有重复执行。能把这三件事同时说清楚，才有资格把 Agent 从演示带进生产。
