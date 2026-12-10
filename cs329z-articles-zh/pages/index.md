---
title: "Stanford CS329Z：AI 智能体工程（课程主页）"
title_en: "CS 329Z: Engineering AI Agents"
source: https://cs329z.stanford.edu/
crawled: 2026-12-10
translated: 2026-12-10
---

# CS 329Z：AI 智能体工程（Engineering AI Agents）

> 原文：[CS 329Z: Engineering AI Agents](https://cs329z.stanford.edu/) · Stanford CS329Z

[![斯坦福 NLP 组标志](static/images/Stanford-NLP-stack.jpg)](https://nlp.stanford.edu/)
[![斯坦福大学标志](static/images/stanfordlogo.jpg)](https://www.stanford.edu/)

# CS 329Z：AI 智能体工程（Engineering AI Agents）

### 斯坦福大学 / 2026 年秋季学期

## 课程团队

[![Diyi Yang 头像](static/images/diyiy.jpg)

Diyi Yang，主讲](https://cs.stanford.edu/~diyiy/)

[![Michael Ryan 头像](static/images/mryan.jpg)

Michael Ryan，主讲](https://michryan.com/)

[![John Yang 头像](static/images/jyang.jpg)

John Yang，主讲](https://john-b-yang.github.io/)

[![Owen Queen 头像](static/images/oqueen.jpg)

Owen Queen，助教（TA）](https://owencqueen.github.io/)

[![Anusheh Chaudry 头像](static/images/achaudry.jpg)

Anusheh Chaudry，助教（TA）](https://www.linkedin.com/in/anushehchaudry/)

[![Shreyas Sharma 头像](static/images/ssharma.jpg)

Shreyas Sharma，助教（TA）](https://www.linkedin.com/in/shreyas-n-sharma/)

[![Houjun Liu 头像](static/images/hliu.jpg)

Houjun Liu，助教（TA）](https://nlp.stanford.edu/~houjun/)

## 欢迎！

从单一整体（monolithic）的语言模型转向**复合 AI 系统（compound AI systems）**——即由 LLM、检索器、工具与优化器等多个相互作用的组件构成的系统——代表着面向用户构建 AI 应用方式的根本性变化。本课程教学生如何工程化构建智能体系统（agentic systems）：覆盖从简单的 LLM 管线，到复合 AI 系统，再到自主智能体的完整谱系。学生将学会选择值得投入的问题类型、拆解问题、挑选合适的组件、收集并整理数据、构建评估，并权衡在实践中构建这类系统时出现的设计取舍。

学生首先从零构建核心组件——RAG（检索增强生成）、工具使用（tool use）与智能体循环（agent loop）——随后学习 DSPy 等框架如何抽象这些模式。通过两次完全应用型的作业与一个贯穿整个学期的项目，学生将在构建、优化与评估智能体系统方面获得动手实践经验。

关于课程作业、答疑时间（office hours）与课程后勤的更多信息，请参见[课程后勤（Logistics）](logistics.html)页面。你也可以在 [Google 日历](https://calendar.google.com/calendar/u/0/embed?src=59a6e4ad6abfe74cf389924dd1a5f8a9c7358ee32c2c7db1fd49d6ce4d252de1@group.calendar.google.com&ctz=America/Los_Angeles)上查看课程日期。

## 课程日程表

注意：日程为暂定安排，可能调整。上课时间为每周一、周三下午 1:30–2:50，地点为 Skilling Auditorium。讲义材料一经发布即会在此附上链接。

| 周次 | 日期 | 讲授内容 | 课程材料 |
| --- | --- | --- | --- |
| 1 | 9 月 23 日（周三） | **基础与全景（Foundations & Landscape）** 导论——什么是智能体系统？课程后勤安排、智能体的简要历史，以及智能体的解剖结构：LLM 核心、推理、记忆、工具与环境。复合 AI 系统，工作流 vs. 智能体，以及可靠性、训练、安全与评估方面的关键挑战。 [讲义](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf) [视频](https://youtu.be/DGI4vucR71w) | **阅读材料**： * [Zaharia et al. "The Shift from Models to Compound AI Systems." BAIR Blog (2024).](https://bair.berkeley.edu/blog/2024/02/18/compound-ai-systems/) * [Weng. "LLM Powered Autonomous Agents." Lil'Log (2023).](https://lilianweng.github.io/posts/2023-06-23-agent/) * [Kapoor et al. "AI Agents That Matter." TMLR (2025).](https://arxiv.org/abs/2407.01502) |
| 2 | 9 月 28 日（周一） | **面向构建者的 LLM（LLMs for Builders）** 面向智能体构建者的语言模型内部机制：解码策略、Transformer 注意力（包括线性与混合注意力）与上下文长度、从预训练到后训练的管线、推理与测试时扩展、结构化 I/O 与受限解码，以及上下文工程。 [讲义](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf) [视频](https://youtu.be/Vr1NzH8bT44) | **阅读材料**： * [Vaswani et al. "Attention Is All You Need." NeurIPS (2017).](https://arxiv.org/abs/1706.03762) * [Katharopoulos et al. "Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention." ICML (2020).](https://arxiv.org/abs/2006.16236) * [Rajasekaran et al. "Effective Context Engineering for AI Agents." Anthropic (2025).](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) |
| 2 | 9 月 30 日（周三） | **基础构件（Building Blocks）** 检索增强生成（RAG）——检索为何有帮助，随后端到端讲解 RAG 管线：索引（分块、上下文检索、RAPTOR、HNSW）、从 BM25 与 DPR 到混合搜索的检索器、重排序与 ColBERT、智能体式 RAG（Self-RAG、Search-R1），以及常见失效模式。另附课程项目概览。 [讲义](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf) [视频](https://youtu.be/psLc-46GqY0) | **阅读材料**： * [Lewis et al. "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks." NeurIPS (2020).](https://arxiv.org/abs/2005.11401) * [Karpukhin et al. "Dense Passage Retrieval for Open-Domain Question Answering." EMNLP (2020).](https://arxiv.org/abs/2004.04906) * [Khattab & Zaharia. "ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT." SIGIR (2020).](https://arxiv.org/abs/2004.12832) |
| 3 | 10 月 5 日（周一） | **工具使用与函数调用（Tool Use & Function Calling）** LLM 为什么需要工具、又如何学会使用工具：Toolformer；用 Gorilla 与 ToolLLM 扩展到数千个 API；从 REST 到函数调用再到 MCP 的标准接口；用 BFCL、ToolBench 与 τ-bench 评估工具使用；以及常见失效模式。 [讲义](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf) [视频](https://youtu.be/s0S38lz6O7M) | **阅读材料**： * [Schick et al. "Toolformer: Language Models Can Teach Themselves to Use Tools." NeurIPS (2023).](https://arxiv.org/abs/2302.04761) * [Patil et al. "Gorilla: Large Language Model Connected with Massive APIs." NeurIPS (2024).](https://arxiv.org/abs/2305.15334) * [Model Context Protocol Specification, revision 2025-06-18. modelcontextprotocol.io (2025).](https://modelcontextprotocol.io/specification/2025-06-18) |
| 3 | 10 月 7 日（周三） | **框架与智能体设计（Frameworks & Agent Design）** 框架与编排（Frameworks & Orchestration）：智能体工程的数据、系统与评估三大支柱，并现场演示 DSPy（签名、模块、优化器）与 LangGraph（状态、节点、边）。开源智能体 harness 一览（mini-SWE-agent、OpenHands、Pi）、基于 Temporal 的持久化编排、可观测性工具，以及最佳实践。 [讲义](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf) [视频](https://youtu.be/q0Q-Hy8TTps) [代码](https://github.com/cs329z/lecture5-frameworks) | **阅读材料**： * [Khattab et al. "DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines." ICLR (2024).](https://arxiv.org/abs/2310.03714) * [LangChain. "LangGraph Overview." LangChain Docs.](https://docs.langchain.com/oss/python/langgraph/overview) * [Arena.ai. "HarnessTax: How Much Does the Harness Matter for Coding Agents?" Arena Blog (2026).](https://arena.ai/blog/coding-agents-harness-tax) |
| 4 | 10 月 12 日（周一） | **智能体设计模式与脚手架（Agent Design Patterns & Scaffolds）** 工作流 vs. 智能体，以及各自的设计模式：五种可组合的工作流模式、推理与行动模式（ReAct、Reflexion、CodeAct、ReWOO），以及上下文管理模式（事件日志、压缩 compaction、观测掩蔽 observation masking、上下文隔离）。以 Pi harness 为案例研究。 [讲义](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf) [视频](https://youtu.be/JC_pLC5EX_w) | **阅读材料**： * [Yao et al. "ReAct: Synergizing Reasoning and Acting in Language Models." ICLR (2023).](https://arxiv.org/abs/2210.03629) * [Schluntz & Zhang. "Building Effective AI Agents." Anthropic (2024).](https://www.anthropic.com/engineering/building-effective-agents) * [LangChain. "Context Engineering." LangChain Blog (2025).](https://www.langchain.com/blog/context-engineering-for-agents) 延伸阅读 * [Shinn et al. "Reflexion: Language Agents with Verbal Reinforcement Learning." NeurIPS (2023).](https://arxiv.org/abs/2303.11366) * [Wang et al. "Executable Code Actions Elicit Better LLM Agents." ICML (2024).](https://arxiv.org/abs/2402.01030) |
| 4 | 10 月 14 日（周三） | **记忆与多智能体系统（Memory & Multi-Agent Systems）** 智能体记忆架构：智能体为何需要记忆，以及四种记忆类型（工作记忆、情景记忆、语义记忆、程序性记忆）。四种架构模式：技能库、MemGPT 式的分层结构、反思式整合与记忆维护。记忆基准测试，以及遗忘、隐私与过度个性化方面的开放问题。 [讲义](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf) [视频](https://youtu.be/qh5tP6PBZ6U) | **阅读材料**： * [Sumers et al. "Cognitive Architectures for Language Agents." TMLR (2024).](https://arxiv.org/abs/2309.02427) * [Packer et al. "MemGPT: Towards LLMs as Operating Systems." arXiv (2023).](https://arxiv.org/abs/2310.08560) * [Park et al. "Generative Agents: Interactive Simulacra of Human Behavior." UIST (2023).](https://arxiv.org/abs/2304.03442) |
| 5 | 10 月 19 日（周一） | **多智能体系统（Multi-Agent Systems）** 何时使用单智能体 vs. 多智能体系统，以及如何构建：编排模式（编排器 orchestrator、集群 swarm、混合 hybrid）、通过 handoffs、消息板与 A2A 协议进行通信，以及协调基础设施（任务台账、共享内存、worktree 隔离）。多智能体系统为何会失败。 [讲义](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf) [视频](https://youtu.be/TlX_ft_PQIM) | **阅读材料**： * [Wu et al. "AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation." COLM (2024).](https://arxiv.org/abs/2308.08155) * [Cemri et al. "Why Do Multi-Agent LLM Systems Fail?" NeurIPS Datasets & Benchmarks (2025).](https://arxiv.org/abs/2503.13657) * [Kim et al. "Towards a Science of Scaling Agent Systems." arXiv (2025).](https://arxiv.org/abs/2512.08296) |
| 5 | 10 月 21 日（周三） | **优化（Optimization）** 优化：何时值得投入以及如何做——上下文优化（bootstrapped few-shot、MIPROv2、OPRO、TextGrad、GEPA）、权重优化（对智能体 rollout 做 SFT、用 PPO 与 GRPO 做强化学习、on-policy 蒸馏）、把智能体本身作为优化器（Darwin Gödel Machine、autoresearch），以及何时应优化提示词 vs. 权重。 [讲义](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf) [视频](https://youtu.be/e_m99aR7_3Q) | **阅读材料**： * [Agrawal et al. "GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning." ICLR (2026).](https://arxiv.org/abs/2507.19457) * [Opsahl-Ong et al. "Optimizing Instructions and Demonstrations for Multi-Stage Language Model Programs." EMNLP (2024).](https://arxiv.org/abs/2406.11695) * [Shao et al. "DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models." arXiv (2024).](https://arxiv.org/abs/2402.03300) |
| 6 | 10 月 26 日（周一） | **📺 客座讲座：Terminal-Bench** [Ryan Marten](https://ryanmarten.com)、[Alex Shaw](https://www.alexgshaw.com) Terminal-Bench 的两位共同创建者、来自 Laude Institute 的 Ryan Marten 与 Alex Shaw，介绍如何在终端环境中对 AI 智能体完成真实任务的能力进行基准测试。 [讲义](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf) [视频](https://youtu.be/7GW-9ug2nvw) | **阅读材料**： * [Terminal-Bench 项目主页（排行榜、任务与 harness）。](https://www.tbench.ai/) * [Merrill et al. "Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces." ICLR (2026).](https://arxiv.org/abs/2601.11868) |
| 6 | 10 月 28 日（周三） | **面向智能体系统的数据（Data for Agentic Systems）** 智能体需要什么数据？轨迹（traces）、示范（demonstrations）与反馈；用于优化的数据 vs. 用于评估的数据；数据飞轮；合成数据生成；以及从人与智能体的交互中收集数据。 [讲义](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf) [视频](https://youtu.be/HbgZFwWj4vY) | **阅读材料**： * [Shankar. "Data Flywheels for LLM Applications." (2024).](https://www.sh-reya.com/blog/ai-engineering-flywheel/) 延伸阅读 * [Tan et al. "Large Language Models for Data Annotation and Synthesis: A Survey." EMNLP (2024).](https://aclanthology.org/2024.emnlp-main.54/) |
| 7 | 11 月 2 日（周一） | **数据选择与质量（Data Selection & Quality）** 寻找信息量最大的数据、过滤与选择策略、小而精准（tiny-but-targeted）的基准、标注实践、质量评估，以及从智能体轨迹构建数据集。 [讲义](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf) [视频](https://youtu.be/y2cwbmOy12U) | **阅读材料**： * [Yang et al. "SWE-smith: Scaling Data for Software Engineering Agents." NeurIPS D&B (2025).](https://arxiv.org/abs/2504.21798) * [Shankar et al. "Who Validates the Validators? Aligning LLM-Assisted Evaluation with Human Preferences." UIST (2024).](https://arxiv.org/abs/2404.12272) 延伸阅读 * [Zhou et al. "LIMA: Less Is More for Alignment." NeurIPS (2023).](https://arxiv.org/abs/2305.11206) |
| 7 | 11 月 4 日（周三） | **面向智能体系统的评估（Evaluation for Agentic Systems）** 评估基础与基准设计（Evaluation Fundamentals & Benchmark Design）：评估为什么难、四元组框架（请求、环境、停止准则、评分器）、各组件的设计、优秀基准应具备的性质、贴近真实的脚手架，以及可靠性维度。 [讲义](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf) [视频](https://youtu.be/_iVIugwpiUI) | **阅读材料**： * [Zhu et al. "Establishing Best Practices for Building Rigorous Agentic Benchmarks." (2025).](https://arxiv.org/abs/2507.02825) 延伸阅读 * [Press. "How to Build Good Language Modeling Benchmarks." (2024).](https://ofir.io/How-to-Build-Good-Language-Modeling-Benchmarks/) * [Polo et al. "tinyBenchmarks: Evaluating LLMs with Fewer Examples." ICML (2024).](https://arxiv.org/abs/2402.14992) |
| 8 | 11 月 9 日（周一） | **📺 与吴恩达（Andrew Ng）的炉边对话** [Andrew Ng](https://www.andrewng.org) 由 Diyi Yang 主持、与吴恩达的炉边对话。吴恩达教授是 DeepLearning.AI 的创始人、Coursera 的联合创始人、Google Brain 的创始负责人，以及斯坦福大学计算机科学兼职教授。 [视频](https://youtu.be/aDHf1r6ZZRA) |  |
| 8 | 11 月 11 日（周三） | **LLM-as-Judge 与评估基础设施（LLM-as-Judge & Evaluation Infrastructure）** 三种评分器类型、评审提示词的设计、已知偏差、成对评估 vs. 逐点评估（pairwise vs. pointwise）、非确定性指标（pass@k vs. pass^k）、harness 设计，以及 Anthropic 的八步路线图。 [讲义](https://web.stanford.edu/class/cs329z/slides/lecture15.pdf) [视频](https://youtu.be/J61-q-mk9y0) | **阅读材料**： * [Grace et al. "Demystifying Evals for AI Agents." Anthropic (2026).](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) * [Zheng et al. "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena." NeurIPS (2023).](https://arxiv.org/abs/2306.05685) * [Ryan et al. "AutoMetrics: Approximate Human Judgements with Automatically Generated Evaluators." ICLR (2026).](https://arxiv.org/abs/2512.17267) 延伸阅读 * [Zhu et al. "AutoLibra: Agent Metric Induction from Open-Ended Human Feedback." ICLR (2026).](https://openreview.net/forum?id=4BjGVZ7Bxn) |
| 9 | 11 月 16 日（周一） | **📺 客座讲座：SWE-bench** [Carlos Jimenez](https://www.carlosejimenez.com)、[Alexander Wettig](https://codecreator.github.io) SWE-bench 的创建者、来自 Anthropic 的 Carlos Jimenez 与 Alexander Wettig，谈编程能力评估乃至更广范围的评估的演进与未来。 [视频](https://youtu.be/heiGKFgvJvk) | **阅读材料**： * [Jimenez et al. "SWE-bench: Can Language Models Resolve Real-World GitHub Issues?" ICLR (2024).](https://arxiv.org/abs/2310.06770) |
| 9 | 11 月 18 日（周三） | **安全（Safety）** 智能体安全与护栏（Agent Safety & Guardrails）：工具访问带来的隐私风险、提示词注入（包括间接注入）、红队测试（red-teaming）、沙箱与权限模型、输出护栏、责任考量、负责任部署，以及人在回路（human-in-the-loop）模式。 [讲义](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf) [视频](https://youtu.be/svGRZtwuUs4) | **阅读材料**： * [Shao et al. "PrivacyLens: Evaluating Privacy Norm Awareness of LMs in Action." NeurIPS D&B (2024).](https://arxiv.org/abs/2409.00138) * [Zhang & Yang. "Searching for Privacy Risks in LLM Agents via Simulation." arXiv (2025).](https://arxiv.org/abs/2508.10880) * [Li. "Agentic LLMs as Powerful Deanonymizers." arXiv (2026).](https://arxiv.org/abs/2601.05918) 延伸阅读 * [Wen et al. "Contextualized Privacy Defense for LLM Agents." arXiv (2026).](https://arxiv.org/abs/2603.02983) * [OpenAI. "Understanding Prompt Injections: A Frontier Security Challenge." (2025).](https://openai.com/index/prompt-injections/) * [Anthropic. "Anthropic's Responsible Scaling Policy." (2023).](https://www.anthropic.com/news/anthropics-responsible-scaling-policy) |
| 10 | 11 月 23 日（周一） | 停课——感恩节假期 |  |
| 10 | 11 月 25 日（周三） | 停课——感恩节假期 |  |
| 11 | 11 月 30 日（周一） | **编程智能体与主动式智能体（Coding Agents & Proactive Agents）** 编程与软件智能体（Coding & Software Agents）：编程智能体如何端到端地工作——SWE-agent、Claude Code 与 OpenHands 的架构、作为设计决策的脚手架、SWE-bench 与四元组框架在实践中的运用，以及智能体参与软件开发的未来。 [讲义](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf) [视频](https://youtu.be/kx6314HoVPI) | **阅读材料**： * [Yang et al. "SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering." NeurIPS (2024).](https://arxiv.org/abs/2405.15793) * [Wang et al. "OpenHands: An Open Platform for AI Software Developers." ICLR (2025).](https://arxiv.org/abs/2407.16741) 延伸阅读 * [Anthropic. "Claude Code: Best Practices for Agentic Coding." (2025).](https://www.anthropic.com/engineering/claude-code-best-practices) * [Young. "Effective Harnesses for Long-Running Agents." Anthropic (2025).](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) |
| 11 | 12 月 2 日（周三） | **主动式智能体（Proactive Agents）** 从被动响应到主动出击的个人智能体：通用用户模型（General User Models，GUM）、下一步动作预测（Next Action Prediction）、开源主动式个人智能体、隐私与信任方面的影响，以及智能体何时应主动发起 vs. 等待（混合主动，mixed initiative）。 [讲义](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf) [视频](https://youtu.be/qGPH0rxoBwE) | **阅读材料**： * [Shaikh et al. "Creating General User Models from Computer Use." UIST (2025).](https://arxiv.org/abs/2505.10831) 延伸阅读 * [Shaikh et al. "Learning Next Action Predictors from Human-Computer Interaction." arXiv (2026).](https://arxiv.org/abs/2603.05923) * [Steinberger. "OpenClaw: Open-source proactive AI agent." (2025).](https://github.com/openclaw/openclaw) |
| — | 12 月 9 日（周三） | **开放问题与期末展示（Open Problems & Final Demos）** 期末项目展示日（Final Project Demo Day）：在期末考试周期间进行，下午 3:30–6:30。地点待定。 |  |

## 截止日期

所有时间均为太平洋时间。截止日期可能调整；如有变更将在课上宣布并更新于此。

| 周次 | 事项 | 日期 | 时间 |
| --- | --- | --- | --- |
| 3 | [作业 1（HW1）发布](https://github.com/cs329z/assignment1-harness) | 10 月 5 日（周一） | — |
| 3 | 项目提案截止 | 10 月 9 日（周五） | 23:59 |
| 6 | 作业 1（HW1）截止 | 10 月 30 日（周五） | 23:59 |
| 6 | [作业 2（HW2）发布](https://github.com/cs329z/assignment2-harness) | 11 月 1 日（周日） | — |
| 7 | 期中演示视频（Midpoint Demo）截止 | 11 月 6 日（周五） | 23:59 |
| 7 | 中期报告（Midway Report）截止 | 11 月 6 日（周五） | 23:59 |
| 8 | [Paper Video 截止（10–15 分钟）](https://web.stanford.edu/class/cs329z/assignments/paper_video.pdf) | 11 月 13 日（周五） | 23:59 |
| 10 | 作业 2（HW2）任务提交截止（感恩节假期期间） | 11 月 23 日（周一） | 23:59 |
| 11 | Paper Video 同行互评截止（2 个视频） | 11 月 30 日（周一） | 23:59 |
| 11 | 作业 2（HW2）同行互评截止（3 个任务） | 12 月 5 日（周六） | 23:59 |
| 考试周 | 期末系统演示（Demo Day） | 12 月 9 日（周三） | 下午 3:30–6:30 |
| 考试周 | 期末报告截止 | 12 月 11 日（周五） | 23:59 |

## 赞助方

我们衷心感谢各赞助方对 CS 329Z 的慷慨支持。

[![Google](static/images/google-logo.svg)](https://about.google/)
[![Laude Institute](static/images/laude.jpeg)](https://www.laude.org/)
[![Thinking Machines Lab](static/images/thinking-machines-logo.png)](https://thinkingmachines.ai/)
