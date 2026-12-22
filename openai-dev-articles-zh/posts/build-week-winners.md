---
title: "OpenAI Build Week 获奖者揭晓"
title_en: "Meet the winners of OpenAI Build Week"
date: 2026-08-25
source: https://developers.openai.com/blog/build-week-winners/
crawled: 2026-12-22
translated: 2026-12-22
---

# OpenAI Build Week 获奖者揭晓

> 原文：[Meet the winners of OpenAI Build Week](https://developers.openai.com/blog/build-week-winners/) · OpenAI 开发者博客

[OpenAI Build Week](https://openai.com/build-week/) 以一个简单的挑战开场：用 Codex 和 GPT‑5.6 做出点真实的东西。感谢所有接受这一挑战的人，是你们把这一周变成了一场属于 builder 精神的热烈庆典。

来自 186 个国家的近 47,000 名 builder 参与其中，使之成为我们迄今规模最大的黑客松。八天时间里，他们提交了超过 8,000 个项目，并参加了 7 场线上和 60 场线下社区活动，互相学习、测试新工具、发布作品。

Build Week 也让人窥见了构建的未来走向。一位没有编程背景的兽医构建了一个分诊工具，如今正在她人手不足的诊所里试点。开罗的一位心脏病专科医生在医院轮班之余，构建了一个心脏骤停应对研究原型。其他获奖者基于亲身经历，为言语无障碍和越南语发音构建工具；还有开发者挑战了 MCP 安全、空间音频设计和古代机械的交互式复原。

这些项目共同表明，builder 社区正在扩张：开发者可以承担更宏大的系统，而其他领域的专家也能把自己掌握的知识变成可运行的软件。

今天，我们公布四个类别的八位获奖者：Apps for Your Life（生活应用）、Work & Productivity（工作与生产力）、Developer Tools（开发者工具）和 Education（教育）。

评委从技术实现、设计与用户体验、潜在影响和创意质量四个方面评估了每个项目。

八位获奖者将分享 100,000 美元现金奖励。第一名团队还将获得 OpenAI DevDay 门票、与 Codex 团队交流的机会，以及一年的 ChatGPT Pro。

每个类别只选两个获奖者实在太难。欢迎逛逛[完整作品画廊](https://openai.devpost.com/project-gallery)，看看 builder 们在 OpenAI Build Week 期间做出的东西。

## 生活应用

### 第一名：Second Voice

**构建者：**Ravitez Dondeti

Ravitez Dondeti 小时候，他的一位亲人患有言语障碍。他记得自己曾试图用手势与她交流，也在她去世后意识到，有多少话没来得及问、没来得及说。

这段经历成了 Second Voice 的起点。这个工具是他在 Build Week 期间独自一人构建的，服务对象是构音障碍（dysarthria）或运动能力受限的人群——他们在实时对话中可能需要帮助才能让别人听懂自己。

Second Voice 把一个人残缺的语音、常用短语库和即时上下文结合起来，推荐数量有限的可能句子。用户先选择或编辑句子，再由应用朗读出来，始终由用户掌控要说什么。

Ravitez 起初以为重构句子会是最难的问题。结果，最小的交互选择才最关键：显示多少个选项、它们以多快的速度出现，以及确认操作对一个运动能力受限的人有多费力。

> 「最小的 UX 决策分量最重。对于一个运动能力受限、想在对话中途插上一句话的人来说，这些选择本身就是产品。一个技术上能跑的应用，如果在实践中没法用，就还远远不够。」——Ravitez Dondeti

在[这里](https://devpost.com/software/second-voice-uk1peq)了解该项目并观看演示。

### 第二名：AirBridge for Windows

**构建者：**Adam Tarantino

AirBridge 源于一个顽固的日常问题。Adam 家里到处都是支持 AirPlay 的音箱，却没有从 Windows PC 直接使用它们的简便方法。他在 2024 年尝试用更早的 OpenAI 模型做这件事，但一直没能把它变成可用的产品。

Build Week 期间，他又试了一次。

AirBridge 捕获 Windows 的实时音频，直接流式传输到 HomePod、Apple TV 和 Mac，无需虚拟音频线缆或临时文件。它不止于基本播放，还支持多音箱、按房间校准延迟，以及一个通过让画面而非声音延后来修正视频唇同步的浏览器扩展。

一个由 GPT-5.6 驱动的助手可以通过语音控制系统，而本地策略层决定哪些操作被允许，并对照真实硬件验证结果。

> 「我做软件工程师已经十多年了，但这其实是我第一次参加黑客松。无论你的水平如何，无论你的想法是大是小，参加黑客松都值得。不参与，就不可能赢。」——Adam Tarantino

在[这里](https://devpost.com/software/airbridge-for-windows)了解该项目并观看演示，也可以[亲手试试](https://github.com/atarantino/AirBridge)。

### 生活应用类决选名单

- [Bander](https://devpost.com/software/bander) 让家人在 AI 助手触碰他们的账户之前，先预览它将执行的操作。
- [O2 by Agent9](https://devpost.com/software/o2-by-agent9) 汇集空气质量读数、山火活动、警报和预报。
- [SayAhead](https://devpost.com/software/call-assist-n3945a) 帮助聋人和听障人士阅读、引导并控制电话通话。

## 工作与生产力

### 第一名：veTriage

**构建者：**Erin Downes VMD

今年，Paoli Vetcare 的兽医从三位变成了一位。焦虑的宠物主人仍在打来电话，但医院能评估每个病例的临床医生却更少了。

Erin Downes 是一位 61 岁的兽医兼诊所老板，没有编程背景。她把几十年的临床和运营判断变成了 veTriage。这款应用帮助前台收集正确的病史、识别紧急警示信号，并把病例分流去接受恰当的审查，而无需非临床人员做医疗决策。它的核心洞见是：排满的日程并不会让病人变得不紧急——临床需求与医院容量必须分开处理。

veTriage 已在 Erin 的团队中试点，它展示了最贴近困难流程的人如今也能帮助构建自己需要的系统。Codex 帮助把 Erin 的临床专长转化为业务上可运行的工作流，而 GPT-5.6 则帮助人们高效处理接诊对话，而不越俎代庖做医疗决定。

> 「61 岁的我想鼓励其他拥有深厚领域专长的人：成为 builder 永远不晚。我没有编程背景，但我发现领域专长可以成为构建解决方案的起点。」——Erin Downes

在[这里](https://devpost.com/software/veterinary-four-color-triage-app)了解该项目并观看演示，或查看[原型](https://vetriage.netlify.app/)。

### 第二名：Pulse

**构建者：**Mohamed Mostafa Mohamed Labib Abu Taleb

开罗的心脏病专科医生 Mohamed Mostafa Mohamed Labib Abu Taleb 在医院轮班之余构建了 Pulse。它是面向医学中最严苛环境之一的研究原型：心脏骤停应对。

在一次复苏过程中，团队负责人可能要同时追踪心律、电击、给药时机、CPR 循环和胸外按压的中断，而周围的人不断喊出最新情况。Pulse 在心脏骤停期间聆听整个房间，维护临床状态（包括语码转换的埃及阿拉伯语），并维护一份「已经发生了什么、接下来可能轮到什么」的共享视图。Pulse 利用 AI 在高压环境中支持临床医生，而不是接管他们的决策。GPT-5.6 帮助解读杂乱的语音，确定性的、可审计的代码则跟踪复苏流程，并在证据不明确时请团队确认。

> 「Pulse 在开罗构建，写于医院轮班之间，没有团队，没有实验室，也没有资金。人们默认严肃的医疗工具必须来自某个大学课题组或资金充裕的初创公司。这就是反驳这一假设的一份小小证据。」

在[这里](https://devpost.com/software/pulse-ewjaf9)了解该项目并观看演示。

### 工作与生产力类决选名单

- [LabSpace AI](https://devpost.com/software/labspace-ai) 为实验室及其中所有物品创建可搜索的空间地图。
- [OpenCounsel](https://devpost.com/software/opencounsel) 把受损的法律文书变成来源可查、可直接提交的文件包。
- [Tomok – Construction Intelligence](https://devpost.com/software/tomok) 串联进度表、规格书和报告，让基建团队能追溯工期延误的源头。

## 开发者工具

### 第一名：Echo Canvas

**构建者：**Kevin Yang

空间音频往往要等场景在游戏引擎里搭建完才能测试。这让设计师和开发者很难在流程早期探索一个空间应该听起来是什么样。

Kevin Yang 构建的 Echo Canvas 相当于声学版的视觉线框图。在浏览器里，协作者可以勾勒一个空间、摆放声源和听者、打开一扇门洞、更换一面墙的材质，然后立刻听到结果。

GPT-5.6 可以帮助撰写和解释场景，但它在受限的 schema 内运作。几何与声学计算由确定性系统处理，音频则在浏览器本地渲染。

这样的结果让一个原本不可见的设计问题变得可听、可检查，技术和非技术协作者都更容易一起探索。

> 「更多的声射线并不会自动带来更好的产品。我们还学到，AI 作为受约束的撰写与解释层最可靠，而不是几何计算或实时 DSP 的替代品。」

[了解](https://devpost.com/software/echo-canvas-ujzksi)该项目，或在[这里](https://echo-canva.vercel.app/)试用演示。

### 第二名：Sentinel

**构建者：**Malik Bashaar Javaid

MCP 服务器会赋予智能体访问文件、API、数据库和 shell 命令的能力。在构建智能体系统的过程中，Malik Bashaar Javaid 不断发现被当作快速上手模板分享的 MCP 服务器带有未净化的 shell 调用、内嵌的凭据和脆弱的授权边界。

他构建 Sentinel，就是为了在 MCP 服务器上线之前找出这些问题。它组合了确定性的静态分析、在真实源码上下文中受严格约束的 GPT-5.6 发现项审查，以及在 Docker 隔离中探测服务器真实行为的探针。模型可以佐证或质疑某个发现，但不能发明可执行的探针、引用不存在的代码，或在不可用时悄悄抹去疑点。Sentinel 把发现项映射到 OWASP Agentic Top 10，并可以接入 GitHub 代码扫描，把人们熟悉的构建期安全实践带入智能体生态中快速增长的这一部分。

> 「约束一个模型比提示一个模型更难。我的大部分工作不是提示词工程，而是构建 schema 校验、防止引用不存在代码的规则，以及 [GPT-5.6] 可以参数化但绝不能自己编写的探针模板。」

Sentinel 是 Bashaar 的第一次黑客松。他刚拿到计算机科学学位。

在[这里](https://devpost.com/software/sentinel-way5bd)了解该项目并观看演示，或[亲手试试](https://github.com/BashaarJavaid/MCP-Sentinel)。

### 开发者工具类决选名单

- [Emberframe Studio](https://devpost.com/software/emberflame-workshop) 给开发者提供一块与 AI 智能体协作构建的空间画布。
- [GenUI](https://devpost.com/software/genui-28s4hy) 把模型撰写的 JSON 转换为经过校验的原生 SwiftUI。
- [Vibe Signal](https://devpost.com/software/vibe-signal) 让人们从 iPhone 或 Apple Watch 上监控并引导 Codex。

## 教育

### 第一名：Mechanica

**构建者：**Weiying Zhu、Yukun Li 和 Shan Wei

Mechanica 的想法始于一次博物馆之行。「说出口有点好笑也有点难为情，但我撞到博物馆展柜玻璃上的次数已经数不清了，因为我太专注于玻璃后面的展品了。」Shan Wei 分享道。

团队想要的不只是隔着玻璃看一台机器——他们想操作它、拆开它、理解它的工作原理。或者如 Yukun Li 所说：「一种更近地看见和感受一种文化的方式。」

Mechanica 把零散的历史记载变成四台中国古代机械的可运转交互复原，从天文钟楼到比现代计算早几个世纪问世的可编程织机。参观者可以操作这些机械装置、把它们拆开，并把每一个尺寸追溯到某部典籍、某件实测文物或某处明确标注的学术推断。

有些古代机械只留下寥寥数行文字，很难想象它们当年如何运转。在历史学家存在分歧的地方，Mechanica 会并列呈现互相竞争的复原方案，而不是假装存在唯一的标准答案。

三位构建者都有几十年的软件经验，但在 3D 建模、动画、物理模拟或黑客松方面几乎没有经验。Codex 帮助团队跨入 3D 建模、物理和动画这些陌生领域，GPT-5.6 则驱动一位 AI 讲解员——它要么引用博物馆的证据作答，要么在证据不存在时拒绝回答。

> 「真正的极限只有我的想象力。我写了 25 年软件，但 3D 和动画完全不在我的领域里，而这道壁垒现在就这么消失了。人们可以构建远超自身专业的东西。」——Weiying Zhu

在[这里](https://devpost.com/software/xiaoqiang)了解该项目并观看演示，或[访问数字博物馆](https://mechanica-museum.vercel.app/)。

### 第二名：Dấu

**构建者：**Robert Huynh

Robert Huynh 在 Build Week 之前参加过一次黑客松——但半天之后就离开了，因为他担心自己「不够技术」，格格不入。而在 Build Week 期间，他只身出现在河内，构建了 Dấu：一个针对越南语学习最难关卡之一的可视化教练——声调。

Robert 在一个说越南语的家庭长大，深知那种常见的挫败感：说了一个词，听到所有人哄笑，却不知道自己的声调到底改变了什么意思。

在越南语里，同一个音节可以因音高和声音质地的不同而有六种含义。Dấu 让这些差异变得可见。学习者录下一个词，看到自己的音高曲线与经过验证的母语者参照并排显示，了解自己的发音可能表达了哪个含义，并收到一条具体的发音纠正建议。

Robert 最重要的技术决策之一，是决定 AI 不该做什么。声调评估由确定性的信号处理完成，GPT‑5.6 负责辅导学习者。当证据不明确时，Dấu 会请学习者再试一次，而不是自信满满地给出错误答案。

> 「我一度怀疑自己是否足够『技术』、配不配待在黑客松里，如今我独立构建的东西成了决选入围者。AI 正在让远多于以往的人成为 builder，你不需要等到觉得自己足够技术的那一天才动手。」——Robert Huynh

在[这里](https://devpost.com/software/d-u-see-your-vietnamese-tones)了解该项目并观看演示，或[亲手试试](https://dau.huynhrobert.com/)。

### 教育类决选名单

- [Canopy](https://devpost.com/software/canopy-m01bog) 要求学习者把 AI 教给他们的东西在编程沙盒里动手实践。
- [Encore!](https://devpost.com/software/encore-every-mistake-gets-an-encore) 把孩子试卷上的错误变成个性化的绘本课程。
- [ResearchOS](https://devpost.com/software/researchos-ze8so5) 让每一条研究论断都可追溯到其来源。

## 谢谢大家！

感谢所有 builder、活动参与者和 Codex 大使，是你们让这场全球性的构建庆典成为现实。想持续了解 OpenAI 面向开发者的动态，请关注我们的[开发者页面](https://developers.openai.com/)；想保持线下连接，欢迎[参加你附近的社区活动](https://developers.openai.com/community/meetups)。
