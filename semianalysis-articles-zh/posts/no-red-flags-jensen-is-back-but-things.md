---
title: "没有危险信号：Jensen 回来了，但情况已经变了"
title_en: "No Red Flags: Jensen Is Back, But Things Have Changed"
subtitle: "黄仁勋先生，来见见华盛顿！GPU 走私证据确凿、BIS IFR 的影响、更多立法在路上（RASA、MATCH）、中国的反制与未来预判"
date: 2026-12-04
source: https://newsletter.semianalysis.com/p/no-red-flags-jensen-is-back-but-things
crawled: 2026-12-05
authors: ["Jordan Nanos", "Dylan Patel", "Simi Sherman", "Chaim Eisenberg", "Sagar Kumathe", "Jeremie Eliahou Ontiveros", "Doug", "Nigel Chiang"]
tags: []
audience: only_paid
paywalled: true
translated: 2026-12-05
---

# 没有危险信号：Jensen 回来了，但情况已经变了

> 原文：[No Red Flags: Jensen Is Back, But Things Have Changed](https://newsletter.semianalysis.com/p/no-red-flags-jensen-is-back-but-things) · SemiAnalysis

> ⚠️ 付费订阅文章：以下为公开可见的预览部分翻译，正文在付费墙处截断，并非全文。

**黄仁勋先生，来见见华盛顿！GPU 走私证据确凿、BIS IFR 的影响、更多立法在路上（RASA、MATCH）、中国的反制与未来预判**

每一场技术革命中，总会有一个政府猛然惊醒、开始关注的时刻。对于 AI，我们现在已经到了这个时刻。硅谷与华盛顿特区将走得更近，是时候看看两者会相安无事还是正面冲突了。围绕 AI 主权的争论正在升温，而 Jensen 的国会听证会，不过是大型科技公司被传唤到国会公开羞辱的悠久传统中的最新一幕（「[Senator, I'm Singaporean](https://www.youtube.com/watch?v=J1uzxZ8-D2s)」。「[Congressman, iPhone is made by a different company](https://www.youtube.com/watch?v=wmuROTmazco)」，等等）。这只是第一次轮到一家半导体公司。

Jensen 虽然回到了主席位置上，**但现状不会回来了**。政策决定已经做出，美国已经开始升级。情报战已经打响。很明显，国会对中国的芯片走私与芯片获取抱有切实的担忧，而供应链和资本市场正在给一切与中国相关的事情踩刹车。

在我们[此前关于 Jensen「辞职」的文章](https://newsletter.semianalysis.com/p/nvidia-and-the-world-without-jensen)中，我们指出：**我们的数据显示，超过 1.5GW 受管制的 NVIDIA 芯片，最终仍然流入了中国。**

本文将更详细地梳理其中部分数据，以及自 Jensen 被免职以来美国已经出台的政策变化——更多政策还在路上。我们将从芯片、晶圆厂、AI 模型三个层面，讨论这些政策对中美竞争格局的影响。我们也会描述中国的初步反制；在付费墙之后，我们将对未来的走向做出一些预测。

# GPU 走私证据确凿

正如我们[多年来](https://newsletter.semianalysis.com/p/2025-ai-diffusion-export-controls-microsoft-regulatory-capture-oracle-tears)[一直强调](https://newsletter.semianalysis.com/p/fab-whack-a-mole-chinese-companies)[这一点](https://newsletter.semianalysis.com/p/huawei-ascend-production-ramp)，并持续向 [Accelerator Model 订阅者](https://semianalysis.com/accelerator-hbm-model/)重申的那样：供应链的数字对不上。自 SemiAnalysis 开始追踪全球半导体供应链以来，我们始终看到：从供应链上游国家流出的 GPU 出货量，明显多于下游（中国以外）所报告的数据中心与已安装 GPU 资产。我们在内部称之为 **GPUs Without Borders（无国界 GPU）**。我们有很多非公开信息来源，但下面只展示无可辩驳的公开数据。

不需要小红书（RedNote）上什么特别的 GB200 走私者视频，证据就在最显眼的地方：贸易统计。台湾报告的出口与中国报告的进口之间存在巨大差异，因为中国是透过中间国来记账的。中国申报的自台湾进口的服务器价值，是台湾申报出货量的 75 倍。

![](https://substack-post-media.s3.amazonaws.com/public/images/ed472844-524d-4b0c-a9f0-f482f57b8b7b_2048x1170.png)
*来源：SemiAnalysis Accelerator Model*

先对齐一下认知：进出口数据之间总是存在错配，这是常态，美国和台湾之间的数据就能看到这种错配。那么这次为什么差异如此之大？中国按原产国记账，即货物在哪里制造；台湾按货物运往的目的国记账。因此，一颗在台湾制造、先运到马来西亚、再转运至中国的芯片，中国会将其记为台湾产芯片。

当然，这个差额并不全是 AI 芯片：该 HS 编码同时涵盖不在出口管制清单上的通用服务器。OEM 和 ODM 确实也为中国生产通用芯片，但真正的差额来自那些明显是 AI 芯片的高 ASP 产品。我们认为其中相当比例是 AI 芯片，依据就是 ASP：用印度尼西亚和马来西亚的申报价值除以数量，隐含 ASP 为 35 万–45 万美元——而这还是混入了 CPU 芯片的平均数。单价 40 万美元的芯片，只有一种。

![](https://substack-post-media.s3.amazonaws.com/public/images/840013d9-1f47-48f4-83bd-64035d48e1a5_945x627.png)
*来源：SemiAnalysis ChipBook*

更有甚者，可以看到 ASP 暴涨的时间点：2026 年。它甚至高于美国——美国很可能才是服务器芯片的「平均」ASP。这意味着，经马来西亚自台湾流入中国的芯片中，AI 芯片的占比高于发往美国的芯片。

![](https://substack-post-media.s3.amazonaws.com/public/images/8f031579-764f-4154-bc9b-69227f53fd25_1302x678.png)
*来源：SemiAnalysis ChipBook*

显然，NVIDIA 清楚这些出货的风险有多大。据 Chosun Biz 报道，NVIDIA 已告知其制造合作伙伴，停止向四个东南亚国家发运 AI 服务器。据报道，Dell 和 SuperMicro 已告知当地客户，无法交付已下单的服务器。据报道，签了中国租户的 数据中心运营商正试图转卖其 NVIDIA 芯片，银行也已暂停相关项目的贷款。这笔金额在 2026 年至少约为 110 亿美元。而这还只是公开贸易统计中能看到的部分。

![](https://substack-post-media.s3.amazonaws.com/public/images/25c18baf-8bd7-4379-9744-05daa157d569_2100x1200.png)
*来源：SemiAnalysis ChipBook*

其中许多是直接进口到中国的，隐含 ASP 表明它们是 AI 芯片。这还不包括卖给马来西亚实体、再远程出租的芯片，以及其他显而易见的漏洞。还有许多芯片是从美国再出口的——我们认为这实际上是最大的来源。更多细节，我们向 [Accelerator Model 订阅者](https://semianalysis.com/accelerator-hbm-model/)提供。

一个例子：中国公司在美国建数据中心、再从境外访问，并不违法。

当然，要改变这一点，取决于政府。

# 解读 BIS IFR

11 月 19 日，BIS 发布了一项[临时最终规则（Interim Final Rule，IFR）](https://www.federalregister.gov/documents/2026/11/19/2026-23529/addressing-remote-access-to-advanced-semiconductors)，堵上了华盛顿所称的「远程访问漏洞」。

IFR 做了四件事：

1. **将「出口」重新定义为包括远程访问，全球适用，针对任何向中国销售约 200 台及以上 GB300 的对象。** 企业有 90 天（即 2027 年 2 月 17 日前）的时间要么取得许可，要么切断现有访问（即不设祖父条款）。推荐系统有一项可向 BIS 申报的豁免。值得注意的是，美国境内的数据中心不受影响。
2. **将五个国家（印度尼西亚、马来西亚、新加坡、泰国和巴西）列入受限清单，芯片出口须申请许可**（目前已有 45 个国家，包括中国、俄罗斯、伊朗、朝鲜、沙特阿拉伯、越南、阿联酋和澳门）。没有宽限期，但 11 月 19 日已在途、并于 2026 年 12 月 21 日前完成的出货可以完成（不得入库存放）。发往美国总部或美国母公司（或收货方、最终用户）的货物，只要发货方按月提交报告即可豁免。该豁免不覆盖第一条所述的远程访问限制。
3. **堵住了总部或母公司在 中国或其他受限国家（含新增五国）的设计公司，借道新加坡或马来西亚在 TSMC 或三星流片的变通做法。** 此前，代工厂（TSMC、三星）和封装企业（OSAT）只需声明封装后芯片晶体管数低于 300 亿，即可免许可出货 16nm 或 14nm 逻辑芯片。如今，代工厂和 OSAT 向任何地点出货芯片都需要许可，除非设计方在 BIS 的批准名单上（目前包括 NVIDIA、AMD、Intel、Apple、Broadcom、Qualcomm、Marvell、MediaTek、Alphabet、Amazon、Meta、Microsoft、Tesla、Cerebras 等 33 家公司）。
4. **正式撤销了拜登时代的 AI 扩散规则**——我们当时[曾做过详细报道](https://newsletter.semianalysis.com/p/2025-ai-diffusion-export-controls-microsoft-regulatory-capture-oracle-tears)——该规则从未真正执行。

![](https://substack-post-media.s3.amazonaws.com/public/images/06ac5c89-0bbb-4d75-ab1b-5fafba317b89_2048x1614.png)
*来源：BIS IFR*

今天早些时候在国会作证时，Jensen 表示，这些变化将让美国「立即把世界 40%、50%、60% 的市场拱手让给中国」。

![](https://substack-post-media.s3.amazonaws.com/public/images/fb4e98fe-7c8f-4e67-8096-f3dc03c49058_2048x1243.png)
*来源：BIS IFR*

用数字拆解新世界秩序的方式有很多，但只有当 Jensen 指的是国土面积或人口时，才能得到 40% 以上的数字。即便把中国全部国产加速器产能都算上，运往中国的 FLOPs 也不到全球的 10%。

![](https://substack-post-media.s3.amazonaws.com/public/images/2bf48d3f-a01e-4c91-afd9-db9bceec323f_1600x900.png)
*来源：SemiAnalysis Accelerator Model、SemiAnalysis Datacenter Model、IMF WEO、World Bank*

根据我们业界领先的 [AI Cloud & TCO Model](https://semianalysis.com/ai-cloud-tco-model/)（追踪全球 400+ 家 neocloud 和 900+ 家 neolab，涵盖所有 GPU 租赁价格与可用性），这一新规已导致我们追踪中的超过 125.8 亿美元 AI 云业务被推迟或取消。

![](https://substack-post-media.s3.amazonaws.com/public/images/7f4d13c0-d799-4962-b361-27f5b9e8c4ff_2048x1229.png)
*来源：SemiAnalysis AI Cloud & TCO Model 对重大交易的追踪*

那么……中国的实验室和超大规模云厂商现在该怎么办？

除了窃取 API key 来绕过蒸馏限制（我们[本周早些时候的 Cybersecurity Monday 曾详细报道](https://newsletter.semianalysis.com/p/cybersecurity-monday-the-covid-moment)），简单的办法是从「境内+境外加速器混合训练/推理」转向「纯境内训练、境外推理」的模式。

对 DeepSeek、Zai/GLM、Moonshot/Kimi、Minimax、字节跳动和腾讯这类公司来说，过去的惯例是用 NVIDIA GPU（境内部署或境外租用）训练，然后在国产加速器上跑推理，例如华为昇腾 NPU 或 NVIDIA 的中国特供 SKU。

很多人不知道的是，当使用第一方 API 时——比如 [Z.ai](http://z.ai) 或 Minimax 的全包编程套餐——这些第一方 API 会把流量路由给知名的美国服务商来做推理。这类协议采用大致相同的授权结构：推理服务商向模型公司支付 20-30% 的授权/特许费，以获得托管模型权重、并承接基础请求流量的权利。

此外，美国市场对推荐系统的豁免有利于 BATB（百度、阿里巴巴、腾讯、字节跳动）这些超大规模厂商，它们的产品服务全球用户，包括许多美国人和居美外国人。它们正在美国积极建设数据中心产能。

正如我们在[《中国 AI 热潮：建设不会止步于国境》](https://newsletter.semianalysis.com/i/215007982/the-buildout-doesnt-stop-at-the-border-overseas-capacity-reaching-4gw-by-2029)一文中所报道的，根据我们业界领先的 [Datacenter Model](https://semianalysis.com/datacenter-industry-model/)，中国超大规模厂商的海外数据中心直接租赁规模将从 2026 到 2029 年翻一倍，接近约 4GW 的租赁容量。

下图是我们的数据，展示这一市场仅在美国就有多大：到 2026 年底，仅美国一地的规模就将超过 1GW，资本开支达数百亿美元。

![](https://substack-post-media.s3.amazonaws.com/public/images/feb362c7-a5f2-47cc-aaa2-81fdcf77c8f3_1916x1022.png)

随着推荐系统使用量爬坡，中国超大规模厂商在美国的建设将显著增长。我们用旗舰产品 [Datacenter Industry Model](https://semianalysis.com/datacenter-industry-model/) 追踪这一切：逐许可、逐租约、逐地块、逐楼宇，从 2021 年的历史数据到 2030 年及以后的预测。

现在退一步看。正如我们[此前关于 Jensen「辞职」的文章](https://newsletter.semianalysis.com/p/nvidia-and-the-world-without-jensen)中所述，中国实验室能够远程访问 GPU、且不在中国境内访问，这一现状有明显的好处：

- 利润流向美国公司。
- 美国可以监控中国实验室在做什么。
- 美国若愿意，几乎可以通过政治手段或强制手段，立即切断它们对 GPU 的访问。
- NVIDIA、AMD、Broadcom、Google、Amazon、Microsoft、Meta、Supermicro、Dell 等美国公司，在供应链上都依赖中国公司。
- NVIDIA 和 AMD 等美国公司雇用中国工程师（明确地说，是住在中国境内的工程师）为其 GPU 系统开发硬件和底层软件。没有这些工程师，我们确信这些 GPU 的用户体验会比现在明显更差。
- 美国公司——尤其是整个创业生态——受益于中国公司、学生和独立研究者今天用这些 GPU 发表的开源研究。
- 中国使用国产加速器的动力（哪怕只是略微）降低。
- 来自中国的创新通过开放式创新流向全球：宽专家并行、开源 kernel 库（MSA、DeepEP、DeepGEMM 等）。

正如我们在[《开源模型正在追赶吗？》](https://newsletter.semianalysis.com/p/are-open-models-catching-up)中讨论的，这形成了一种格局：中国模型长期落后美国前沿 6-12 个月。看看 Anthropic 的公开表态便知：

![](https://substack-post-media.s3.amazonaws.com/public/images/e56b4a68-7ed2-40c0-b32d-6a5b7c41fcf2_1600x900.png)

换句话说，**现状是行得通的**。

正如 Jensen 昨天上午所说：「美国技术栈成为世界构建其产业的基础，这对美国有利。反之则是脱钩。」

随后，参议员 Kramer 把 NVIDIA GPU 的使用与中国的稀土筹码直接相提并论——我们稍后会讨论这一点。Jensen：「美国依赖中国或其他国家的稀土，这恰恰对它们有利、对我们不利。反过来同样成立，先生。世界把经济建立在美国技术之上，这对美国有利。」

我们总体上同意 Jensen 的看法，但 AI 作为一项技术，其影响有些不同。无论我们愿不愿意，脱钩都在发生。所以合乎逻辑的下一个问题是：接下来还有什么？中国将如何应对？

简言之，我们预计还会有两项重大政策变化：一是把 BIS IFR 写入法律（即 RASA），二是扩大对晶圆厂设备的全球出口管制（即 MATCH）。

# 政策变化一：出口管制写入法律（NDAA 中的 RASA）

从 10 月底到本届国会结束的这段时间，一直是、也将继续是特朗普第二任期芯片与 AI 监管最关键的窗口期。让我们带你过一遍简要时间线：

- 10 月 29 日：NYT 报道美国情报界对 Megaspeed 一名高管的担忧
- 11 月 3 日：中期选举，民主党拿下参众两院
- 11 月 12 日：Jensen Huang 辞职
- 11 月 16 日：BIS 发布远程访问规则
- 11 月 17 日：NVIDIA 发布财报；中国商务部誓言反制
- 11 月 18–19 日：特朗普与习近平在深圳 APEC 会晤
- 11 月 19 日：规则发布即生效
- 11 月 23 日：NVIDIA 董事会恢复黄仁勋职务
- 11 月 24 日：中国将镓/锗/锑限制暂停期延长 61 天
- 12 月 1–3 日：Jensen 出席众议院各委员会和参议院银行委员会听证
- 12 月 4–8 日：NDAA 妥协案
- 12 月 11 日：政府拨款到期
- 1 月 27 日：中国对镓、锗、锑限制的暂停期届满

BIS IFR 的出台过程，在某些方面比条文本身更有意思。新闻稿称，新规是「由财政部和国家安全委员会撰写并指示」——直接点名最近热衷上电视的 Scott Bessent 和无孔不入的 Marco Rubio。商务部出的规则，你猜怎么着，通常是由商务部自己写的，国务院、国防部和能源部偶尔参与。这次不是这样，绝非偶然。政府里的鹰派有意亮出利爪；如果 Lutnick 最终沦为猎物，那也是猛禽们愿意付出的代价。

规则的发布时机尤为重要。有人认为这是 APEC 峰会前交给总统及其随行人员的谈判筹码；但我们认为，仔细推敲时机可以看出：选择发布日期的人，是想在特朗普有机会在深圳就此谈判之前，让规则成为既定事实。他们得逞了。

规则发布次日，中国商务部愤怒回应：「如果美方执意如此，中方将采取反制措施，坚定维护自身主权、安全和发展利益。」不过，北京目前选择了克制。原定于 11 月 27 日到期的镓、锗、锑限制暂停措施获得延长，但只延长了 61 天，而上次是 384 天。新到期日为 1 月 27 日，即新一届国会就任三周后——这给了中国一根更短的缰绳，以便按需收紧。

那么，这项「临时最终」规则（犹如「大虾米」一般的矛盾修辞）究竟如何变成法律？在 BIS 的 IFR 之前，众议院已于 1 月 12 日以 369 票对 22 票通过了《远程访问安全法案》（RASA）。但它此后一直压在参议院银行委员会，在新国会宣誓就职前不会提交全院表决。

这就是 NDAA 的用武之地：这部每年必须通过、关乎国防政策的法案，为国会领袖提供了一个把 RASA 带过终点线的载体，无需为该法案单独安排全院表决时间。众议院议员已在传阅修订后的条文，准备纳入最终方案。纳入并非板上钉钉，但考虑到今天早晨参议院银行委员会听证会上两党一致的论调，可能性很大。

RASA 将在《出口管制改革法》中把远程访问明确界定为出口，为商务部今后监管此类访问提供法律基础。虽然这不等同于把 BIS 规则的每一条都冻结进法律，但达到了类似的目的：国会锁定授权，政府再决定如何使用。

无论如何，RASA 及相关政策旨在限制中国获取已经生产出来的 GPU，但这只是短期手段：阻止中国远程访问 NVIDIA GPU，切断其实验室训练模型和服务客户的能力。

但中国仍然能生产芯片。就在两天前，DeepSeek 更新了 DeepInfer，并公布了部分在 NVIDIA Blackwell（SM100）和华为昇腾 950DT 上的推理数据。假设 60% 利用率，并将 DeepSeek 的真实流量与 AgentX 对比，其 SM100 异构分离式推理配置在单芯片收入口径上极具竞争力：

![](https://substack-post-media.s3.amazonaws.com/public/images/42ef7337-26c6-4e15-823a-3fe2449b1417_2048x1126.png)
*来源：SemiAnalysis*

长期手段，则是限制中国本土的芯片生产。

# 政策变化二：对晶圆厂设备的出口管制（MATCH）

今年 4 月，我们曾为 [WFE Model](https://semianalysis.com/wafer-fab-model/) 订阅者[详细解读过 MATCH 法案](https://semianalysis.com/institutional/china-duv-ban-match-act-escalates-u-s-export-controls/)。与 RASA 类似，它也卡住了，只是卡在流程更早的阶段。众议院外交事务委员会于 4 月 22 日以 36 比 8 通过了它，但始终未提交全院表决。夏天曾有人尝试将其纳入参议院的 NDAA 流程，但也搁浅了。

以下我们逐字转载当时的部分分析：

—

MATCH 法案提议在**全范围内禁售所有 DUV 光刻设备、TSV 刻蚀/沉积设备和 Co 沉积设备**。

它还规定，**被列入实体清单的芯片制造商不得进口任何含美国成分的产品**。包括但不限于：化学品、备件、设备和服务。

一旦颁布，禁令可能需要 **1-2 年**才能生效。

应预期中国会作出强烈反应：

- WFE 自主化进程进一步加速
- 惩罚性措施（可能与最近的稀土限制类似）
- 时机选在特朗普—习近平峰会前一个月，是有意为之。我们预计 MATCH 法案**将被摆上谈判桌**。

该法案的主要变化如下：

- 从 BIS 规则上升为美国法律，行政手段此后无法再修改法律
- 禁售所有 DUV 设备，不论性能（目前 1.5-2.4nm DCO 仍可出售）
- 禁售所有 TSV 刻蚀和沉积设备（目前全部允许）
- 禁售所有 Co 沉积设备（目前对部分客户允许）
- 禁止实体清单客户进口任何含美国成分的产品（目前实体清单公司可进口「非先进 IC」设备）
- 向盟友国家（荷兰、日本）施压，要求其禁止为实体清单客户维护和升级含美国成分的现有设备
- 假定所有中国客户可以互相替代，不再设 KYC 指引

该法案还点名了禁止接收设备或服务的具体实体。值得注意的是，名单中包含几家目前不在美国实体清单上的名字：

- 晶圆厂：SMIC、YMTC、**CXMT**、**Hua Hong**、Huawei
- WFE 厂商：**AMEC**、NAURA、Piotech、ACM Research、SMEE、Kingsemi、Hwatsing、E-Town Semiconductor、PNC Process Systems、Skyverse

而且法案的措辞意味着，凡曾由这些实体拥有或控制的任何设施都在覆盖范围内，且不设节点门槛。

法案**要求在颁布后 150 天内实现盟友对齐**：盟友要么实施同等管制，要么由美国单方面对从非对齐国家出口的所有受限设备主张管辖权，阻止其流入中国。

这明确改变了过去日本、荷兰被专门豁免美国 WFE 出口管制的做法。

另请注意，在华现有外资晶圆厂（如三星西安、SK 海力士无锡、Solidigm 大连和 TSMC 南京）豁免全国性管制。但这不意味着不受限的准入：华盛顿已[撤销其「经验证最终用户」（VEU）资格](https://www.federalregister.gov/documents/2025/09/02/2025-16735/revocation-of-validated-end-user-authorizations-in-the-peoples-republic-of-china)，2025 年 12 月 31 日生效。这意味着这些晶圆厂须每年向美国政府续期许可，才能继续在华运营。这些许可仅覆盖现有运营，不包括扩产或制程升级——后者需单独审批。

对 DRAM 而言尤其如此：由于 EUV 无法运往中国，SK 海力士的无锡厂今后实际上被锁死。无锡是中国唯一的外资 DRAM 厂，占 SK 海力士 DRAM 晶圆的近 30%。为了把无锡从 1z 迁到 1a DRAM，SK 海力士一直把 EUV 层放在韩国完成，再把晶圆运到中国完成其余工序。这个变通办法对 1a 可行，因为 1a 只需少量 EUV 步骤；但转向 1b 或 1c 会增加 EUV 层数，跨境转运晶圆的成本将高到无法规模化。

—

当然，4 月至今情况有变。最近的修订软化了维修服务相关措辞，取消了强制拒绝维修与保养许可的规定，并在存在重叠之处允许更多来自盟友国家的豁免。

我们还要指出：总体而言，中国的逻辑芯片能力仍然落后，尽管其进步斜率优于西方。换句话说，如果你打算在荷兰、日本这样的盟友身上花费地缘政治资本，我们建议关注子组件、3D 集成设备，以及 ASML 现有的升级与翻新业务——后者实际上被用来把设备升级到超出出口管制规格的水平。

此外，有了现代 LLM，破解/窃取/复制这些设备配套软件容易得多，对实体硬件的管控可以说正变得一天比一天重要。

话虽如此，美国对荷兰和日本的压力依旧：这些国家实际上必须与华盛顿对齐，否则将面临美国的怒火。MATCH 的最新草案显然删除了宽限期，而宽限期原本会给盟友更多合规时间。

在本文讨论的所有潜在政策变化（RASA、MATCH）以及我们未详细讨论的其他法案（GAIN AI、Chip Security Act、AI OVERWATCH 等）中，MATCH 是我们跟踪最紧的一项。中国企业想要远程访问美国 GPU，而中国政府对企业的一贯指引是：应当加入国产加速器生态，并为其发展做贡献。

因此，我们预计，MATCH 一旦通过，将是引发中国政府最强烈反应的那一项立法。

# 中国已在反制

美国升级政策立场的必然结果，是中国对等地升级。事实上，中国已经这么做了。我们把中国的反制分为三个方面：

1. 知识产权
2. 实物商品（原材料、稀土矿产、芯片）
3. AI 研究

## 1）全球 NAND 供应商已经依赖中国 IP

正如我们[ 8 月向 Memory Model 订阅者分享的那样](https://semianalysis.com/institutional/ymtc-ipo-nands-structural-share-gainer-comes-to-market/)，世界越来越依赖中国 IP 来生产先进制程 NAND。具体来说，YMTC 最近上了新闻，因为中国政府（具体是商务部）很可能将阻止其与 SK Hynix 和三星的授权协议。SK Hynix 计划在 2027 年上半年量产 V10 NAND，目标 128TB 硬盘（此前为 64TB），这依赖于 YMTC 开发的名为「Xtacking」的 3D 堆叠技术。三星也计划使用这项专利。

中国现在正着手将这些存储设计技术纳入国家管控。10 月 16 日发布的第 48 号公告，拟将存储设计 IP 增列入中国的出口限制清单。对韩国 NAND 厂商而言，V10 之后的路线图将需要两国政府的监管批准：其中国晶圆厂的设备进口取决于美国的年度许可，而混合键合节点的 IP 则依赖中国的技术出口许可。

这些设备许可已成为地缘政治筹码：SK 海力士甚至试图以[在美国建厂](https://www.reuters.com/world/china/sk-hynixs-new-york-chip-plans-hit-snag-over-us-restrictions-china-sources-say-2026-11-03/)为杠杆，换取升级其在华工厂的空间。具体来说，SK 正尝试把美国建厂投资与获得[美国设备许可](https://www.reuters.com/world/asia-pacific/sk-hynix-conditions-new-us-factory-more-us-chip-equipment-exports-china-sources-2026-10-15/)挂钩，以填满空置的洁净室空间，并把大连厂升级到 240 层以上。其卖点是：大连更高的产出将为纽约的工厂买单——考虑到 SK 已[推迟 Solidigm 的 IPO](https://news.skhynix.com/en/fact-12/)。然而，随着相关立法不断酝酿，美国商务部尚未松口。

中国晶圆厂占韩国 NAND 晶圆产能的 40-45%、全球 NAND 晶圆产能的 15-20%，这还不包括 SK 海力士的无锡 DRAM 产能。确切数字、V10 起的节点组合以及分厂产能，详见[我们的 Memory Model](https://semianalysis.com/memory-model/)。

![](https://substack-post-media.s3.amazonaws.com/public/images/5ae68b95-a21d-414c-be0e-0db23d49da77_2000x1125.png)

除 NAND 外，商务部和国家发改委（NDRC）还讨论过一些选项：让阿里巴巴、字节跳动和 Z.ai 限制海外访问其最先进的模型（无论闭源还是开源），和/或转向最高人民法院某期刊提出的分级方案，限制公众对模型的访问。这实际上是中国政府对中国 IP 实施的出口管制，与 YMTC 专利的情况如出一辙。

## 2）全球服务器供应商依赖中国零部件

大多数人不了解 OEM 和 ODM 服务器供应链的全部面貌。在美国，人们常把 Dell、SuperMicro 这些名牌 OEM 挂在嘴边，也[有人进一步深挖](https://newsletter.semianalysis.com/p/tariff-armageddon-gpu-loopholes)，了解 Foxconn、Quanta、Wiwynn、Inventec、Wistron 这些台湾 ODM 是做什么的。

但搭建一个 GPU 集群时，这块蛋糕从 L0 到 L12 有很多层：

![](https://substack-post-media.s3.amazonaws.com/public/images/24999e3c-215e-4245-9567-c647b21d9cbe_1600x680.png)

来源：[SemiAnalysis OEM & ODM Model](https://semianalysis.com/accelerator-hbm-model/)（我们 [Accelerator & HBM Industry Model](https://semianalysis.com/accelerator-hbm-model/) 的一部分）

请允许我们逐一说明，从 L0 到 L12，服务器在哪些方面依赖中国零部件。

- L0：原材料与精炼。中国控制着全球大部分的精炼镓、锗、锑，烧结钕铁硼稀土磁体，钨矿开采，以及电池级石墨加工。

- L1–L5 材料与零部件：中国拥有全球一半以上的裸 PCB 产能和覆铜板产能（L1–L2）；GB300 背板所用的 Amphenol NVLink 铜缆和连接器（L3–L4）在中国制造，再由 FII（富士康）在墨西哥组装。
- L6–L10 基板与服务器节点：虽然基板 SMT（L6）和节点组装（L7–L10）由台湾 ODM 和西方 OEM 完成，但节点内部的机箱、散热和供电硬件仍严重依赖中国。中国在 800V 直流供电上领先；台湾电源与散热厂商仍需从中国采购 UPS 锂离子电芯、风扇和电机；中国冷板和 CDU（如英维克（Envicool）、麦格米特（Megmeet））正在扩大市场份额。
- L12 集群与互连：光模块方面，中国厂商控制了一半以上的市场（中际旭创（InnoLight）、新易盛（Eoptolink）、光迅科技（Accelink）、索尔思光电（Source Photonics）），包括 800G。正如我们[ 2025 年 4 月所报道](https://newsletter.semianalysis.com/i/174558506/optical-modules)，即使在泰国组装的光模块，通常仍使用中国制造的 PCBA。

反制已经在 L0 发生，有两条路径：两用稀有金属和稀土。时间线如下：

- 2024 年 12 月：北京禁止对美出口镓、锗、锑等稀有金属（[商务部 2024 年第 46 号公告](https://www.mofcom.gov.cn/zwgk/zcfb/art/2024/art_3d5e990b43424e60828030f58a547b60.html)）。如上所示，这些金属在 L0 大量使用。
- 2025 年 4 月：在特朗普第一轮关税之后，中国对七种中重稀土实施出口许可管理（钐、钆等，见[商务部 2025 年第 18 号公告](https://english.mofcom.gov.cn/Policies/AnnouncementsOrders/art/2025/art_0dd87cbee7b045bf93fabe6ab2faceee.html)）。
- 2025 年 10 月：更广泛的稀土一揽子措施（[商务部 2025 年第 57 号公告](https://www.mofcom.gov.cn/zwgk/zcfb/art/2025/art_59ec4f6bec0b459aa4a30c4bbd0a41c1.html)，涵盖钬、镱等，外加稀土加工设备与技术、锂离子电池、石墨负极，以及 0.1% 境外成分规则）。
- 随后，在 2025 年 11 月特朗普—习近平釜山峰会之后，北京暂停了 2024 年 12 月的对美金属禁令 384 天（[商务部 2025 年第 72 号公告](https://www.mofcom.gov.cn/zfxxgk/gkml/art/2025/art_43489ca6f2094b70954c25249702b4cc.html)），并暂停了 2025 年 10 月的稀土一揽子措施（[商务部 2025 年第 70 号公告](https://www.mofcom.gov.cn/zcfb/zc/art/2025/art_dfb2fa8cb9d848d78eb63c666c8c605e.html)），但保留了底层许可制度和 2025 年 4 月的稀土管制。

但现在，11 月 9 日，北京发布[商务部 2026 年第 58 号公告](https://www.mofcom.gov.cn/zwgk/zcfb/art/2026/art_91466027f465467985942a639a9485f4.html)，将 2025 年 10 月稀土一揽子措施的暂停期仅延长至 2027 年 1 月 10 日。

接着，在 BIS IFR 之后，又发布[商务部 2026 年第 59 号公告](https://www.mofcom.gov.cn/zwgk/zcfb/art/2026/art_69b3633579184af38198463be8116ebf.html)，将对美镓、锗、锑禁令的暂停期仅延长 61 天至 2027 年 1 月 27 日，同时保留一般性出口许可制度和对美国军事最终用户的禁令。

从根本上说，全球服务器供应链靠合作运转。NDAA 最终成什么样，可能会让这一切严重改变。

## 3）开源生态依赖中国 AI 研究者

除了中国 AI 模型（大多数读者知道它们正引领开放前沿）之外，世界用来构建 AI 的大量基础设施也依赖中国。来自中国的创新通过网络传输、分离式部署方案、kernel 库等方面的开放式创新流向全球。

在我们自己的 [InferenceX](https://inferencex.semianalysis.com/) 基准测试中，最快的西方硬件配置直接运行在中国的开源软件之上。

- DeepSeek 的 [DeepGEMM](https://inferencex.semianalysis.com/glossary/deepgemm) MegaMoE kernel 让 NVIDIA B300 在 SGLang 上的吞吐[在一周内提升了 3 倍](https://inferencex.semianalysis.com/blog/deepseekv4-16t-day-0-to-day-43-performance)；W4A4 MegaMoE 则带来了 GB300 SGLang MTP 最大的单次性能跃升。
- 采用[宽专家并行（WideEP）](https://inferencex.semianalysis.com/blog/inferencex-v2-nvidia-blackwell-vs-amd-vs-hopper)和 [DeepEP](https://inferencex.semianalysis.com/glossary) 的分离式服务，是 InferenceX 上机柜级 NVL72 性能的主要来源：在 [DeepSeek V4 Pro](https://inferencex.semianalysis.com/blog/deepseekv4-16t-day-0-to-day-43-performance) 上将 GB200 NVL72 推至单节点 B200 的 5 倍，在 DeepSeek R1 上将 GB300 NVL72 推至 H100 的 100 倍。
- AMD 驻华工程团队从零构建了用于 RDMA 和 MoE dispatch/combine 的 [MoRI](https://inferencex.semianalysis.com/blog/inferencex-v2-nvidia-blackwell-vs-amd-vs-hopper)，在 InferenceX v2 上、20-45 tok/s/用户区间将 MI355X 吞吐提升逾 20%，并在 [AgentX](https://inferencex.semianalysis.com/blog/agentx-inferencexv3-does-cuda-moat) 上实现了分离式 Kimi K3 服务。
- 用 TileLang、FlashMLA、AITER 和 Triton kernel 替换 PyTorch 回退实现，在不到一个月内把 MI355X 在 DeepSeek V4 Pro 上的吞吐[提升了超过 100 倍](https://inferencex.semianalysis.com/blog/deepseekv4-16t-day-0-to-day-43-performance)。
- Moonshot AI 的 [Mooncake](https://inferencex.semianalysis.com/infx/agentx/optimizations/mooncake) 支撑了 vLLM 和 SGLang 中跨 CUDA 与 AMD ROCm 的分离式 KV 缓存传输；AMD 还上游贡献了面向 MI300X 和 MI355X 的 HIP dmabuf GPU 直通 RDMA 支持和 ROCm wheel 包。

中国实验室还在 [AgentX](https://inferencex.semianalysis.com/blog/agentx-inferencexv3-does-cuda-moat) 基准测试覆盖的长上下文注意力架构上领跑，包括 MiniMax 的 [MiniMax Sparse Attention（MSA）](https://inferencex.semianalysis.com/model/minimax-m3)，以及 Moonshot AI 面向 1M token 上下文窗口的 [Kimi Delta Attention（KDA）和 FlashKDA](https://inferencex.semianalysis.com/blog/kimi-k3-the-manos-the-mythos-the)。

同一套开源 kernel 栈已经在向国产芯片移植：DeepSeek 在中国国庆假期前发布了 [TileLang、DeepGEMM、DeepEP、TileKernels 和 FlashMLA](https://inferencex.semianalysis.com/blog/huawei-deepseek) 的昇腾支持。

换句话说，切断中国研究者对美国 GPU 的访问，会拖慢让美国芯片变快的软件。

在付费墙之后，我们将讨论这一切的影响，并对未来做出预测。

# 未来预测
