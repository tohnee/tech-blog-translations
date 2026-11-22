---
title: "SIGCOMM 2026 丹佛会议日程与 110 篇录用论文导读"
title_en: ""
date: 2026-07-04
source: https://locsic.com/zh/thinking/sigcomm2026-panorama/
zh_source: official
crawled: 2026-11-21
---

# SIGCOMM 2026 丹佛会议日程与 110 篇录用论文导读

> 原文：[SIGCOMM 2026 丹佛会议日程与 110 篇录用论文导读](https://locsic.com/zh/thinking/sigcomm2026-panorama/) · Locsic 观点（官方中文版）

## 1. 大会轮廓

第 40 届 ACM SIGCOMM（官网首页原文 "40th edition of the conference series"，已存档 source-homepage-raw.txt），2026 年 8 月 17-21 日，美国丹佛科罗拉多会议中心。

先把结构性的数字摆出来。本届官网 accepted list 共 110 篇主会论文（公众号报道的 109 篇与官网计数差 1，以官网为准）。按详细议程的 24 个 session（18 个 research + 6 个 experience）归类：

* **AI 负载相关**（LLM Inference & Serving、Collective Communication、In-Network Aggregation for ML、AI Datacenter Networks、Scheduling for ML Training、Scale-Up Fabrics、Optical & Photonic Fabrics 等session，含 Artic；虽排在 Learning-Based session 但主问题属 AI 负载流量）30 篇，占 27%（逐 session 清点，见文末口径说明）
* **AI4Net 相关**（Learning-Based & Data-Driven、Diagnosis & Root-Cause、部分 WAN Configuration）**10 篇**
* **经典方向**（验证、测量、无线/蜂窝/卫星、安全、拥塞控制等）70 篇（30+10+70=110 ✓）——但其中相当一部分的问题定义已被 AI 负载重新提问

![SIGCOMM 2026 110 篇论文的议题地图：24 个 session 按三分类着色，AI 负载相关 30 篇占主会四分之一以上且分布不均衡](/media/articles/sigcomm2026-panorama/zh-p0-fig1-session-map-v2.png)

SIGCOMM 2026 110 篇论文的议题地图：24 个 session 按三分类着色，AI 负载相关 30 篇占主会四分之一以上且分布不均衡

会议数据（引自"高性能算力网络"公众号对官网及 business meeting 材料的整理，方向可信、精确数字保留态度）：投稿 513 篇（同比 +11.3%）、录用 109-110 篇（录用率若按 109/513 计为 21.2%）、注册 577 人；中国作者占投稿作者 55.7%（1682 人），录用端公众号计数中国大陆机构贡献 59 篇（对官网总数 110 为 53.6%；两个分母口径不同，不直接相除），清华 17、阿里 12、北大 11 为投稿量前三（公众号口径）。

workshop 结构是比主会更强的信号：9 个 workshop 里 **3 个直接关于 AI 互联**：MemNetAI（内存语义网络）、MOSAIC（内存-系统-互连协同设计）、NAIC（AI 计算网络），加上 HotOptics（光技术）。"内存语义网络"作为一个 workshop 主题存在，说明这个方向已经从不成型的想法走到了建制化阶段——这是五年维度的信号。

奖项（口径分级：前两项经官网 program/overview 页核对存档；终身成就奖得主与主旨报告经官网 keynote/overview 页核对；时间检验奖与网络系统奖两类得主暂无官网页面，属公众号报道口径）：

* **Best Paper**: λλ: A Programming Language for Silicon Photonics（Cornell）
* **Best Student Paper**: Presto: A Match-Action TCP Stack for the Terabit Era（UW + MPI-SWS）
* 终身成就奖 + 主旨报告：Walter Willinger（互联网流量测量建模开创者，Northwestern University 与 University of Oregon），题目 "All Models Are Wrong — Some Are Useful, Some Are Harmful"
* 时间检验奖：SIGCOMM 2014《A Buffer-Based Approach to Rate Adaptation》与 2015《A Control-Theoretic Approach for Dynamic Adaptive Video Streaming over HTTP》两篇自适应流媒体论文
* 网络系统奖：Google Jupiter 数据中心网络

两个最佳论文一个"光"一个"电"、一个造语言一个重构协议栈。合起来的潜台词是：**下一轮网络性能跃迁卡在抽象层，不在带宽**。本系列第四篇会专门展开这个判断。

## 2. 五条主线：本届的坐标系

从 110 篇里，我们读出五条主线。每条主线对应本系列的一篇深读：

**主线一：KV cache 成为网络公民。** PD 分离架构普及后，KV cache 从 GPU 内部状态变成跨网络的显式负载。带宽越紧、上下文越长，KV 传输越是主导——长上下文负载实测中通信可占总时延的 82%-90%。三个 session 的六篇论文覆盖策略/编码/架构/网络计算/流量语义五层，从压缩策略运行时化一路讲到把注意力聚合搬进交换机。这是"状态搬运"成为网络流量新纲目的开端。（篇1，同日发布）

**主线二：集合通信从库变成运行时。** 静态算法时代的三个推力：MoE（混合专家模型）的专家并行（EP）使通信模式爆炸、超节点+DCN 双平面异构、多租户公平性。约 15 篇论文（OptCCL 最优综合、Theseus 热插拔调度、UBEP 华为超节点 EP 库重造、EPIC 以太网网内聚合原语、MonkeyTree/LEVELLER 公平性……）共同指向：collectives 正在从"编译期选算法"演进为"运行时系统"。（篇2）

**主线三：Scale-Up 域成为主战场。** 机架内互联（NVL72 级）、超节点、chiplet、晶上网络正在复刻 scale-out 网络 2015-2020 的研究史：测量先行（FabricPerf 用 GPU kernel profiling 反推无 NIC 网络行为、PingPoint 测 chiplet 间网络）→ 拓扑设计（华为 Balanced Sparse Tree）→ 数据面（Elastic QP）→ 调度（TurboBus PCIe 池化、Harvest 光交换调度）。测量类论文同时密集出现说明领域年轻：工具都还没定型。现在是 scale-up 的"2016 年"。（篇3）

**主线四：光子进入软件栈。** 光交换的器件故事（CPO 共封装光学/OCS 光电路交换的商用化）讲完，软件栈故事刚开始：λλ 用线性类型系统编码光子物理约束（光不可复制→每个值用且仅用一次），把不可实现的电路在编译期拒绝，相当于给光子域造 P4；Opus 做 rail 优化的光子 ML fabric；Harvest 做自适应光交换调度。三层（语言/拓扑/调度）同时有论文，说明光抽象层的"P4 时刻"在酝酿。（篇4）

**主线五：Terabit 端侧协议栈。** 单端口迈向 1.6Tbps，内核逐包处理在每秒亿包量级成为瓶颈。Presto 把 match-action 范式从交换机数据面下放到传输层（第一个证明 RMT（可重构 match-action 交换芯片架构）能跑完整 TCP 状态机）；Flow.ZIP 头压缩、PacketExpress 大 MTU（最大传输单元）、Capybara 微秒级 TCP 迁移、SMC-R 阿里生产教训。四条路线：可编程化/绕过内核/压缩/换语义。（篇5）

五条主线不是并列的"热点"，而是一个结构：主线一和二在解决 **AI 负载的搬运问题**（状态与算子），主线三和四在解决 **搬运的物理载体**（域内互联与光），主线五在解决**端点消化能力**（协议栈）。合起来是一张"AI 时代网络堆栈"的完整切片。

![五条主线与六篇系列文章的导航图，附各方向研究阶段时间轴（已成熟/进行中/将要来）](/media/articles/sigcomm2026-panorama/zh-p0-fig2-series-map-v2.png)

五条主线与六篇系列文章的导航图，附各方向研究阶段时间轴（已成熟/进行中/将要来）

## 3. 结构性判断

**判断一：中国力量是结构性的，且以"生产系统经验"为主体形态。**

数字之上更值得注意的是形态。中国企业的论文里，阿里一系（公众号计 12 篇）近半是生产系统经验论文：Nimitz→NetPila 容器网络十年演进、SMC-R 透明 TCP 替换的云上教训、AliYANG 配置管理、Anytest 硬件传输异常根因定位、Verifying Non-Deterministic Convergence 全球生产 WAN。清华×腾讯的 Pegasus（裸金属 AI 云网络）、DistDPU（分解式 DPU）、字节 Gryphon（超 Petabit 多租户网关）同样如此。算力规模本身成了研究问题的来源。这不是追赶叙事，是"大规模部署产生大规模问题"的正常科学循环。

但注意 first author 几乎全挂高校：阿里系论文一作来自南大/吉大/中山大学，腾讯系来自清华/复旦/中科院。产学联合培养管道（南大-阿里、清华-腾讯、北大-字节）已经完全成熟。这对判断"中国企业研究能力"的口径很重要：企业出系统与数据、高校出方法与人力，分工稳定。

**判断二：NVIDIA 与 AMD 零论文，网络研究的话语权在向超大规模用户迁移。**

110 篇里没有一篇以 NVIDIA 或 AMD 为挂靠机构的论文（对官网 accepted 清单作者列表逐一检索验证）。芯片厂在网络顶会长期低调（NVIDIA 历来少投学术会议），但本届零挂靠仍是一个信号：当 Meta 讲 100K+ GPU 互联栈、Google 讲下一代骨干网 GGN 和拥塞信号 CSIG（Cardwell/Vahdat 团队）、微软把 Azure 的 SDN 策略评估卸载到 SmartNIC（Rules Offload Engine），**"用网络的"正在取代"卖网络的"成为网络研究的提问者**。这与我们在 Tomahawk 6 分析中的判断一致：网络话语权向超大规模用户集中。英伟达的 NVLink/NVSwitch 通过 Meta 的论文出现（Connecting 100K+ GPUs 作为部署环境），而不是自己的论文。生态主导者不需要发论文，但这恰恰说明学术议程的提问权已经易主。

**判断三：AI4Net 的落地形态收敛为四种主要形态（另有 EMA 等学习型系统适配工作），全部在运维域。**

学习类论文没有出现在数据面/控制面的核心路径上，而是集中在：根因分析（AIDA：LLM 推理做多厂商设备故障的 RCA）、配置管理（AliYANG：模型驱动+LLM 辅助）、仿真（Nüwa：生成式 AI 网络仿真控制面）、可复现性（RepLLM：自动复现网络研究）。这与 Willinger 主旨报告的警告形成微妙呼应：他点名一个 F1≈1.0 的 VPN 流量分类 CNN 实际是在学数据集伪影（shortcut learning），"理解训练数据的生成过程比堆模型复杂度更重要"。本届 learning-based 专设 session（RS18）不过五篇，AI4Net 全部相关论文约 10 篇。AI4Net 的现实落点比宣传语保守得多：**先在离线分析和运维域证明自己，再谈进数据面**。

**判断四：经典方向全部存活，但问题定义被 AI 负载重写。**

网络验证 session（RS2，5 篇，议程自数）里，验证对象从 BGP 转向 in-network computing 程序和防火墙弹性规格；拥塞控制 session 里，CSIG（Google）重新设计数据中心传输的拥塞信号机制、Odin 处理 all-to-all 流量下的 CC；RDMA session 里 PSN-PATH 研究多路径 RDMA 遇上有损网络。经典工具箱还在，但每一件工具的新主人都是 AI 负载。这不是"AI 挤占经典"，而是经典方向的自然演化，就像 2015 年前后 SDN 重写了转发的提问方式。

**判断五：内存语义网络正在建制化，这是未来五年最可能长成独立领域的信号。**

MemNetAI + MOSAIC 两个 workshop 的存在、主会 Scale-Up session 的四篇、KVServe/DualPath 对存储-计算网边界的重新划分，指向同一个方向：**当内存（KV cache、参数、激活）成为网络的第一公民，网络栈的每一层都要为内存语义重新设计**：传输协议要懂页粒度、调度要懂亲和性、硬件要懂 load/store 语义而非 packet 语义。CXL 之外的另一条内存解耦路线（网络原生）正在学术界建制化。工业界的对应物是 UALink/UB/UE 生态之争——篇3 会展开这个对照。

## 4. 对 2026-2028 网络研究议程的推演

把五条主线放到时间轴上：

* **已成熟（本届集中出成果）**：PD 分离的 KV 传输优化、集合通信算法选择。这些方向论文密集但边际创新递减，2027 年投稿量会见顶。
* **进行中（2026-2027 是窗口期）**：scale-up 域的测量与数据面、KV 压缩的运行时化、通信库的弹性化（Connex/UCCL 谱系）、MLLM 流量的 RTC 适配。
* **将要来（2027-2028 议题）**：光子软件栈的语言层（λλ 是开场）、晶上网络的传输层、内存语义网络的协议族、agentic 负载的规模化（百轮以上 agent 的网络画像）。

一个反向预测：**纯"用 AI 优化网络"（AI4Net）的论文比例会在下两届下降**，因为容易入手的方向（运维 RCA、配置）已被覆盖，而数据面的可解释性/正确性问题没有解决，Willinger 的警告会被反复引用。相反，**Net4AI 会从"给 AI 做网络"扩展为"给内存语义做网络"**——这是更大的池子。

对中国团队的含义：生产系统经验论文的窗口仍然开着（阿里 12 篇证明这条路可走通），但下一个五年的议程竞争在 scale-up 域和光子软件栈。华为（Balanced Sparse Tree、UBEP，清华×腾讯的 Pegasus、复旦+中国电信的 Scale-up PIFO 同域）已有布局。

---

**声明：** 本文方向三分类（30/10/70）基于官网详细议程逐 session 清点（自数卡工作档案）；Best Paper/Best Student Paper、终身成就奖与主旨报告经官网页面核对并存档；时间检验奖与网络系统奖两类暂无官网页面，为公众号报道口径（已分级标注）；投稿数、接收率、作者占比等大会统计来自公众号对官方材料的整理，方向可信、精确值存疑。不构成投资建议。文中数据截至 2026 年 8 月 22 日。

*本篇为 SIGCOMM 2026 深读系列第一篇（与第二篇《KV Cache 成为网络公民》同日发布）。系列预告：篇2 集合通信运行时化、篇3 Scale-Up 主战场、篇4 光子软件栈、篇5 Terabit 协议栈。*

---

**口径说明（议题自数）**：本文方向三分类（30/10/70）基于官网详细议程逐 session 清点（含一审后补入的 RS7 Wireless, Backscatter & Sensing 4 篇），边界论文按主问题归类（如 TurboBus 虽排在 Session 1 但计入 scale-up 线）；Special Session 计 2 篇论文 + 1 场 Rising Star 报告。明细见本系列工作档案的议程自数卡。
