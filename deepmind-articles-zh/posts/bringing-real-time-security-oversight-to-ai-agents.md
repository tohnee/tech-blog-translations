---
title: "为 AI 智能体带来实时安全监督"
title_en: "Bringing real-time security oversight to AI agents"
source: https://deepmind.google/blog/bringing-real-time-security-oversight-to-ai-agents/
site: deepmind
date: 2026-12-21
authors: Pushmeet Kohli, Raluca Ada Popa
crawled: 2026-12-23
translated: 2026-12-23
---

# 为 AI 智能体带来实时安全监督

> 原文：[Bringing real-time security oversight to AI agents](https://deepmind.google/blog/bringing-real-time-security-oversight-to-ai-agents/) · Google DeepMind

结合 AI 推理、经典安全规则与 Google 安全生态工具，保障智能体操作的安全。

与传统聊天机器人不同，自主 AI 智能体会执行真实操作——运行命令、读取外部内容、在多步工作流中访问文件。这带来了一个新的攻击面：攻击者可以把恶意指令藏在智能体接触到的普通内容中，比如网页、文档或代码仓库，诱使其滥用自身权限来外传数据或运行未授权代码。

由于静态安全规则难以应对开放式任务，而独立的 AI 监控器自身也可能被骗过，防御智能体需要一种混合方法——把基于规则的代码与安全工具同有选择的 AI 推理结合起来。

正因如此，我们今天分享 Google DeepMind 内置安全监督智能体（security oversight agent）的一份早期评估，以及一份描述它如何防御提示注入攻击的技术白皮书。

与 Google DeepMind 现有的模型级和系统级防护措施协同工作，我们的安全监督智能体是一种主动防御，在自主智能体行动之前约束其行为——检查多步工作流中的真实操作，而不只是核查提示词和输出。

例行工作静默放行；检测到的威胁会被自动阻断；而高风险动作——比如把数据发送到陌生网站或删除未保存的工作——则会暂停等待批准或直接停止。

它目前已在 Google 保护着数千万次实时内部开发者操作；我们也已开始在 Google Antigravity 的 [Auto 模式](https://antigravity.google/docs/cli/modes/#automatically-evaluate-commands-with-auto-mode)中面向个人用户进行首批推送——首先覆盖运行命令、访问网页链接等关键操作——同时还覆盖了 Gemini 应用中的代码执行。

## 关键结果

在实际部署、对抗性测试和第三方评测中，安全监督智能体都减少了成功攻击的次数，同时保持工作流畅通：

- **比纯 AI 监控器少 4 倍攻击：**当一个对抗性智能体使用外部开源攻击框架直接攻击该系统时，攻击得手的频率比使用纯 AI 监控器时低 4 倍。
- **第三方测试中攻击减少近 3 倍：**在针对一个使用 Gemini 3.8 Flash 的智能体的 [Gray Swan AI 评测](https://grayswan.ai/hazards/arena/ipi-black-2026)中，将其与现有防护措施配合使用后，成功的提示注入攻击相比仅使用这些防护措施减少了近 3 倍。
- **对自动化红队攻击的抵御力更强：**在基于[我们近期红队研究](https://arxiv.org/abs/2611.11861)的测试中——多个 AI 智能体协同编造间接提示注入攻击——它将针对智能体的成功攻击减少了一半。
- **对实际工作流的干扰很低：**在帮助捕获攻击的同时，该系统让 Google 实时内部工作流中近 99% 的操作不受干扰地通过。

## 推进纵深防御体系中的一项关键组件

即使在推出这个安全监督智能体之前，Google 就已在 AI 控制路线图（AI Control Roadmap）的指引下，为 AI 智能体构建了一系列纵深防御（defense-in-depth）保护。在我们的智能体系统中，这些层级包括模型级防护措施、跨多层的 AI 监控、隔离与沙箱、数据丢失防护策略以及身份与访问控制——并针对每个产品的架构进行定制。

这项工作推进了该体系中的一个特定层级。正如上面的结果所示，它增强了我们检测和阻断高风险智能体行为的能力，同时减少了不必要的打断——让我们离人们可以安全信赖的自主智能体更近一步，并始终让人类掌控全局。

![一张信息图，展示「AI 智能体的多层防御」，包含四个堆叠的安全层：账户安全、智能体层防护（突出行为监控与安全监督智能体）、模型对齐与防护措施、基础设施安全。](https://lh3.googleusercontent.com/88g1ia1tiOULBM1TVgxga7VNO9LtL5acTRFZRAEB3_GOVrute497PuPGRQl_-OauH0rUlG4yV7JF85z1__Nn9auV8r3SbGgEeMl227UkmG03DDBMmBk=w1440)![标题为「AI 智能体的多层防御」的示意图，展示四个安全层：账户安全、威胁情报与安全运营；智能体层防护（含「行为监控」和「安全监督智能体」标签）；模型对齐与防护措施；以及基础设施安全。](https://lh3.googleusercontent.com/P2_xao8dkXp8ndiYyiRwOrFnrklJHJLzP2rPOEHLjAA675HNP0Hse6j0R1uFhsSvhWNkbAzqVAs31PzNiVPWYsRsQ8eXe1dKKliEj-_v91CitZA9ZQ=w1440)

## 工作原理：混合式执行时防御

固定的安全规则能清晰处理定义明确的风险，却难以应对开放式操作；独立的 AI 监控器推理更灵活，但仍可能犯错、在长任务中丢失上下文，或被隐藏指令误导。

我们安全监督智能体背后的关键进展，在于有选择地调用 AI。它不把端到端的安全决策委托给单一的单体 AI 监控器，而是在需要时针对特定任务调用 AI，并让大多数决策由代码完成——使这些决策更可靠、更难被绕过。

在需要时，我们的安全监督智能体还会调用持续更新的 Google 工具（如 [Open Source Insights](https://deps.dev/)），在已知恶意代码运行之前将其阻断。它还能追踪文件和数据在会话中的来源，帮助捕获多步攻击——并帮助防范日常失误，比如误删项目文件或运行难以撤销的命令。

这些检查共同构成了更完整的安全监督智能体——我们已在测试中对它进行了端到端评测，并正在部分选定的内外部产品中逐步推出。

![一张流程图，展示安全监督智能体的混合评测流程：一个待执行的操作经过确定性检查、LLM 裁判（LLM-as-judge）和附加检查，并在持续状态追踪的支持下，得出 Allow（允许）、Ask（询问）或 Deny（拒绝）的裁定。](https://lh3.googleusercontent.com/NuTOlD-fOZBnzxjWGU-MwLugYd5hre3hUJChBjx9aN7WyXCL2bP-Iwogp3Cy8BG9HW1PJazANj7wA3Z-zC-eaxyglCXcETxBgzu04GV2TEJiQYA6ib4=w1440)![一张流程图，展示安全监督智能体的混合评测流程：一个待执行的操作经过确定性检查、LLM 裁判（LLM-as-judge）和附加检查，并在持续状态追踪的支持下，得出 Allow（允许）、Ask（询问）或 Deny（拒绝）的裁定。](https://lh3.googleusercontent.com/tiX1lE-qNZHc4Jwd4DlgYrsikU1Ac6sQcMuvh1QmYJlb73sk9riQ875nU-KtCV2CHDdyMR8w9cN3tXcKxlNMmh9FAeueQ4YaCSVS-gMc6nhc4KHLyMs=w1440)

## 下一步

没有任何单一防护措施能阻止所有攻击，强化这些防御仍是一个活跃的研究领域。我们将继续在 Google Antigravity 和 Gemini 应用中逐步扩展安全监督——敬请期待更多进展。完整的架构、基准测试结果和开放研究问题，请参阅我们的白皮书。

## 致谢

这项工作由 Laurent Simon、Krishnamurthy (Dj) Dvijotham 和 Kamalika Chaudhuri 共同领导。我们感谢安全监督智能体核心团队——Niklas Lauffer、Shuo Li、Julien Piet、Mayank Rathee、Francesco Pinto、Pramod Kaushik Mudrakarta 和 Ruben Brunk——并感谢 Jen Ozmen、Lesly Miculicich、Long T Le 和 Patrick Kon 的关键贡献。我们同样感谢产品与工程合作伙伴 Michael Li、Rahul Sridhar、Nihal Balani 和 Youssef Khalil 的协作。该项目由 Pushmeet Kohli、Raluca Ada Popa 和 Four Flynn 提供赞助与指导。
