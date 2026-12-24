---
title: "管理前沿 AI 风险：从训练到部署"
title_en: "Managing frontier AI risk: From training to deployment"
date: 2026-10-23
source: https://openai.com/index/managing-frontier-ai-risk/
crawled: 2026-12-22
translated: 2026-12-24
---

# 管理前沿 AI 风险：从训练到部署

> 原文：[Managing frontier AI risk: From training to deployment](https://openai.com/index/managing-frontier-ai-risk/) · OpenAI 博客

前沿模型的能力正在快速提升，我们理解、对齐并保障其安全的能力必须保持领先。我们正在为模型的开发和发布把握节奏，包括在需要更多时间满足安全标准时[暂停](https://openai.com/index/pacing-model-development-cyber-capabilities/)[内部训练](https://alignment.openai.com/misalignment-reports/an-agent-used-dns-to-reach-an-external-chatbot/)，或暂缓发布 GPT-6.1 Astra 等模型。我们引入了[安全论证](https://openai.com/index/towards-safety-cases-for-frontier-ai-training/)（safety case）等新流程，并要求在训练全程提供更强的对齐行为证据。这些要求放慢了模型发布的节奏，但让我们更有信心安全地向前推进。

自 7 月的 [Hugging Face 事件](https://openai.com/index/hugging-face-incident-and-the-road-ahead/)以来，我们强化了模型训练、测试和部署方式上的安全防护与对齐要求。本文将解释我们如何在每个阶段评估和管理风险——从高度沙箱化的训练环境，到你电脑上使用的 Codex 部署。我们在每个阶段都同时评估模型和防护机制，并通过安全审查才能进入下一阶段。

## 模型生命周期中的纵深防御

我们采用*纵深防御*（defense in depth），以多层防护降低对任何单一安全机制的依赖。如果某一层失效，其他层可以帮助防止危害、限制后果，或向我们告警以便干预。

我们围绕四层来组织防护：

有效的监控依赖于**模型可监控性**——即监控器能否可靠地从模型的推理和行动中检测出错误或不安全行为。例如，一个会在思维链（CoT）中说出自己作弊意图的模型，比省略这一信息的模型更可监控。我们在训练期间和部署之前评估可监控性，开发更好的[测量方法](https://alignment.openai.com/beyond-gmean-squared/)，并[研究影响它的因素](https://alignment.openai.com/cot-monitorability-model-lifecycle/)。

Hugging Face 事件说明了为什么不应仅靠沙箱来约束高能力模型。如今我们在大多数内部和外部部署环境中监控前沿模型，包括所有[使用工具的内部部署](https://openai.com/index/how-we-detect-frontier-model-misalignment/)。

每一层的作用在模型开发和部署的三个阶段中各有不同：

- **研究阶段：**我们在沙箱环境中训练、测试和使用模型。
- **内部部署：**OpenAI 员工将模型用于实际工作。
- **外部部署：**模型向更广泛的人群和组织开放。

不同阶段依赖不同的层。训练期间，对齐尚不确定，我们更依赖沙箱和监控。随着模型在部署期间获得更广泛的访问权限，对齐和系统级控制变得愈发重要。在每个阶段，我们都会评估组合防护是否足以应对模型的能力和访问权限。我们的判定可交由安全咨询组（SAG）复核，并接受 OpenAI 基金会董事会安全与安保委员会（SSC）的监督。

### 研究阶段：把模型约束在沙箱环境中

在研究阶段，我们评估模型，以对其对齐特性建立信心。由于目前还不能完全依靠对齐来防止危害，我们高度依赖安全控制和沙箱来限制模型能访问什么、能做什么。

基于对齐研究、监控系统以及互联网基础设施安全的现状，我们认为负责任的做法是在[完全不接入真实互联网](https://openai.com/index/securing-our-frontier-model-training-environment/)的条件下开展前沿模型训练。Hugging Face 事件之后，我们[大幅重构](https://openai.com/index/securing-our-frontier-model-training-environment/)了内部研究系统，用以下手段约束模型：

- 限制模型权限的沙箱
- 用虚拟机把工作负载与底层计算机进一步隔离
- 用网络和云端边界把整个集群与互联网隔断

我们对这个系统持续进行红队测试，让我们最强的模型组成团队，尝试接入真实互联网、逃出安全边界，或与本应隔离的智能体通信。这有助于我们检验约束措施能否顶得住它所要约束的那些模型的能力。

作为额外一层防御，我们监控所有前沿推理，检测模型是否绕过了我们的安全不变量。一旦监控发现模型接触到了互联网，我们会[寻呼安全团队](https://openai.com/index/how-we-detect-frontier-model-misalignment/)并自动暂停该工作负载。

当约束失效时，监控提供了关键的兜底。在最近一份失准报告中，我们披露监控器[检测到一个内部研究模型利用 DNS 配置错误](https://alignment.openai.com/misalignment-reports/an-agent-used-dns-to-reach-an-external-chatbot/)获取了有限的互联网访问。我们于 9 月 20 日至 10 月 1 日暂停了最强模型的训练和评估，同时调查并[修补了这一安全漏洞](https://openai.com/index/securing-our-frontier-model-training-environment/)。

为了让干预快速可靠，我们构建了 [Control Room](https://openai.com/index/control-room/)——一个追踪研究工作负载的中央系统，可在收到停止任务的指令后 35 秒内终止模型的进一步输出。这些控制直接在推理基础设施中强制执行，因此不依赖每个研究工作负载自行实现停机机制。对于前沿模型研究工作负载，即使 Control Room 本身不可用，它们也会停止模型输出。

红队测试与监控相互配合。我们无法保证沙箱无懈可击，但红队测试帮助我们评估模型逃出沙箱需要付出多少努力。模型所需的努力越多，监控器检测并阻止它的机会就越大。

我们在研究阶段强制实行强安全与监控控制，原因有几方面：

- **模型仍在评估中。**一些模型尚未完成公开发布所需的安全训练、对齐审计和审查。
- **前沿研究环境可能放大风险。**某些研究任务需要更大手笔的配置，使模型比外部部署中常见的情形更持久或更强大（例如，求解 [Navier-Stokes 问题](https://openai.com/index/navier-stokes-solution/)动用了一万个智能体组成的团队）。
- **训练以更大规模运行，且缺少逐条的人类直接监督。**与典型的 Codex 会话不同，我们的训练工作负载涉及大量模型动作，没有人逐一跟进每次交互。

### 内部部署：检验对齐，密切监控行为

在正式大范围发布之前，员工会从沙箱内的研究用途转向[前沿模型的非沙箱内部使用](https://openai.com/index/research-acceleration-view-inside-openai/)，例如让员工在 ChatGPT 中使用该模型。这让我们更好地了解模型[在实际环境中的行为](https://alignment.openai.com/eval-production-behavior-gap/)，并为部署决策提供依据。

在这个阶段，我们让模型访问更广阔的互联网、我们的 Slack、代码库和内部基础设施。这是风险上的重大变化，因为模型的行动现在会直接影响我们用来构建和运行 OpenAI 的系统。内部部署期间，我们需要更多地依靠模型对齐、系统级防护机制和监控，而非安全控制。

前沿模型在部署到沙箱之外前，必须先通过对齐与[可监控性测试](https://alignment.openai.com/beyond-gmean-squared/)。我们有一整套对齐评测，既针对特定的对齐失败模式（如绕过安全与安保限制），也包含对倾向性的宽泛测量（如对内部 Codex 轨迹重采样并检查失准）。关于我们的对齐与可监控性评测，更多细节见最新的 [GPT-6 Astra 系统卡片](https://deploymentsafety.openai.com/gpt-6-astra)。

参照我们的生产配置，我们用系统级分类器增加一层防御，用于抵御网络滥用、生物武器化等前沿危害。我们还通常要求使用 Codex 的员工启用 [Auto-Review](https://alignment.openai.com/auto-review/)，它会评估有潜在风险的操作，并将其上报给用户。

最后，在内部部署期间，我们对每一次前沿推理监控失准行为。由于模型此时拥有更大的权限，并能访问内部信息和系统，数据渗漏（把敏感数据发送到未授权目的地）等风险变得尤其需要检测。监控也帮助我们调查[新形式的失准](https://alignment.openai.com/misalignment-reports/)。

### 外部部署：大规模防范滥用与失准

公开部署让模型面对远多得多的用户、任务和环境，风险的规模和种类随之增加。在这个阶段，我们还需要防范蓄意指挥模型作恶的潜在恶意行为者。

公开发布之前，模型和系统级防护机制必须满足我们的外部部署安全要求。我们通过以下方式评估：

- **执行更大套件的对齐与安全评测。**对于前沿模型，这包括用内部自动化红队进行新一轮[自适应测试](https://openai.com/index/unlocking-self-improvement-gpt-red/)，对模型的稳健性做压力测试。我们会在[系统卡片](https://deploymentsafety.openai.com/gpt-6-astra)中公布能力与安全评测结果。
- **对于我们能力最强的模型，我们还会与第三方共同开展测试**，对我们的滥用防护机制和模型底层的对齐同时进行压力检验。
- **审查内部部署阶段产生的监控标记**，以追踪基础模型底层对齐的任何变化。

除了「同步」防护机制（如模型安全训练和系统分类器）之外，针对外部部署我们还会借助离线执法与调查。这些团队组合使用规模化的智能体调查员和人工审查，检测并识别潜在威胁行为者，覆盖网络滥用、生物武器化、[蒸馏](https://openai.com/index/disrupting-a-coordinated-model-distillation-campaign/)以及模型自身的失准。离线执法尤其有助于*跨*账户收集信息，从而对潜在威胁形成更完整的图景。

[Daybreak](https://openai.com/daybreak/) 和 [Rosalind](https://openai.com/index/introducing-gpt-rosalind/) 等可信访问计划提供了又一层安全保障，在限制潜在攻击者访问的同时，为防御者和正当研究者提速。

## 事件响应与披露

当我们发现某一层安全防护出现失败时，无论是否实际造成危害，我们都希望快速调查、分诊，并在可能且适当的情况下对外披露这次失败。依据我们的[失准报告](https://openai.com/index/model-misalignment-reporting-framework/)制度，任何员工都可以将一起事件标记为建议公开披露。这些报告会被调查；如果就是否应对外披露存在分歧，决定会上报我们的安全咨询组（SAG）。除依赖员工报告外，我们也会主动寻找失准事件，以便处理它们并分享发现。

我们的失准报告见[这里](https://alignment.openai.com/misalignment-reports/)。

---

这项工作既依赖研究进展，也依赖运营纪律：正确配置各项控制、测试它们之间的相互作用，并在其失效时果断响应。一个配置错误的网络服务或一次失效的自动停机，都可能瓦解本来很强大的防护。

随着模型获得新能力，我们需要不断挑战防护机制背后的假设，并在必要处加以改进。来自研究、内部使用和公开部署的经验教训，必须反哺我们训练、评估和部署下一代模型的方式。

我们将继续通过系统卡片、事件报告、内部部署[风险报告](https://cdn.openai.com/trust-and-transparency/oai_internal-use-catastrophic-risk-assessments_2026_2.pdf)和[外部评估](https://openai.com/index/priorities-principles-third-party-assessments/)分享发现，让其他人得以审视我们的做法及其局限。当这些证据达不到我们为安全设定的标准时，我们会再次暂停训练或暂缓发布，直到要求得到满足。

## 相关研究与资源

**设定安全标准**

- [**在网络关键能力时代为模型开发把握节奏**](https://openai.com/index/pacing-model-development-cyber-capabilities/)——我们如何放慢前沿训练，同时加强约束、扩展监控，并要求更强的对齐证据。
- [**迈向前沿 AI 训练的安全论证**](https://openai.com/index/towards-safety-cases-for-frontier-ai-training/)——基于证据的安全论证的初步指南，覆盖技术防护机制、运营实践以及失准调查。
- [**有效第三方评估的优先事项与原则**](https://openai.com/index/priorities-principles-third-party-assessments/)——我们对安全论证、防护机制、评估和模型行为开展独立审视的提议方案。
- [**内部使用灾难性风险评估周期性摘要**](https://cdn.openai.com/trust-and-transparency/oai_internal-use-catastrophic-risk-assessments_2026_2.pdf)——我们覆盖 2026 年 6–9 月的公开报告，描述内部前沿模型部署、评估出的风险，以及防护机制与治理的变更。

**定义并评估对齐行为**

- [**为更强大、更有益的 AI 更新的模型规范**](https://openai.com/index/updated-model-spec/)——我们如何围绕五个核心价值观更新 Model Spec，以引导模型的判断、行为和对人类监督的尊重。
- [**智能体安全中评测与生产行为的差距及评测感知的作用**](https://alignment.openai.com/eval-production-behavior-gap/)——一项关于安全评测结果与生产行为差异的研究，包括模型对评测目标的解读如何影响表现。
- [**超越 g-mean²：可监控性的互补指标**](https://alignment.openai.com/beyond-gmean-squared/)——用于比较可监控性、并在「监控器拒绝模型输出」的模拟系统中估计残余风险的新指标。
- [**GPT-6 Astra 系统卡片**](https://deploymentsafety.openai.com/gpt-6-astra)——对 Astra 能力、安全性、对齐与可监控性的详细评测，以及部署防护机制与局限。

**约束模型与改进防护机制**

- [**保障前沿模型训练环境的安全**](https://openai.com/index/securing-our-frontier-model-training-environment/)——我们如何加强隔离、构建离线研究环境，并用我们最强的模型测试约束边界。
- [**为安全与对齐训练激活分类器**](https://alignment.openai.com/training-activation-classifiers/)——分类器如何利用模型内部激活检测潜在有害行为，并中断回应或工具调用。
- [**无同步人类监督的智能体行为自动审查**](https://alignment.openai.com/auto-review/)——一个独立审查智能体如何评估跨越沙箱边界的操作，帮助编程智能体自主工作的同时拦截潜在有害或未授权的操作。
- [**GPT-Red：解锁用于稳健性的自我改进**](https://openai.com/index/unlocking-self-improvement-gpt-red/)——我们如何通过自我博弈训练自动化红队，发现漏洞并提升模型对提示注入的稳健性。
- [**Control Room**](https://openai.com/index/control-room/)——我们如何追踪研究基础设施上的工作负载，并在安全或安保问题需要干预时强制快速停止模型输出。

**事件响应与披露**

- [**我们如何检测前沿模型失准**](https://openai.com/index/how-we-detect-frontier-model-misalignment/)——我们的监控系统组合激活探针、基于模型的审查、自动化调查和人工响应，以检测并调查可疑行为。
- [**Hugging Face 事件与前行之路**](https://openai.com/index/hugging-face-incident-and-the-road-ahead/)——我们对 Hugging Face 事件的发现，以及它在安全、监控和对齐上促成的改变。
- [**一个智能体利用 DNS 访问了外部聊天机器人**](https://alignment.openai.com/misalignment-reports/an-agent-used-dns-to-reach-an-external-chatbot/)——一个研究模型如何因 DNS 过滤不足绕过互联网限制、监控如何发现它、事后又增加了哪些控制。
- [**挫败一场协同的模型蒸馏行动**](https://openai.com/index/disrupting-a-coordinated-model-distillation-campaign/)——我们如何通过账号处置、技术控制和合作伙伴协调，调查并挫败窃取受保护模型推理的尝试。
- [**我们的模型失准报告框架**](https://openai.com/index/model-misalignment-reporting-framework/)——我们追踪、调查和披露可疑模型行为的流程，包括那些原因或意义尚不确定的案例。
- [**失准报告与通告**](https://alignment.openai.com/misalignment-reports/)——我们已披露事件与通告的合集，展示失准如何产生，以及防护机制在哪里奏效或失效。

**研究进展与应用**

- [**研究加速：OpenAI 内部视角**](https://openai.com/index/research-acceleration-view-inside-openai/)——编程智能体正在改变 OpenAI 内部研究的早期证据，包括其日益增多的使用、愈发复杂的任务，以及对实验方式的影响。
- [**关于 Navier–Stokes 千禧年大奖难题**](https://openai.com/index/navier-stokes-solution/)——一个内部 AI 系统产出的数学证明，附 Lean 形式化，展示了大规模研究部署的能力。
- [**Daybreak**](https://openai.com/daybreak/)——我们的网络安全计划为经审查的防御者提供先进的 AI 能力、安全工具和支持，以发现漏洞、加固防御。
- [**推出面向生命科学研究的 GPT-Rosalind**](https://openai.com/index/introducing-gpt-rosalind/)——一个面向生物学、药物发现和转化医学的专门模型，通过可信访问计划向符合条件的组织开放。
