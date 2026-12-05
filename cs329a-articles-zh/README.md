# Stanford CS329A《Self-Improving AI Agents》课程材料中文索引

> 课程站：[cs329a.stanford.edu](https://cs329a.stanford.edu)（讲师 Aakanksha Chowdhery，2025 秋季）。
> 归档 `cs329a-articles/`：课程页面 2（`pages/`）+ 指定阅读 34 篇（`papers/`，其中 AlphaCode 2 / AlphaEvolve 为 DeepMind PDF 报告，另有 2 份原始 PDF 一并归档）。
> 译文 `cs329a-articles-zh/`：文件名与英文一一对应；翻译规范 `TRANSLATION_GUIDE_CS329A.md`。

## 课程日程（24 节，2025-09-22 至 12-12）与指定阅读

**第 1 讲 · Mon Sep 22 · Course Overview**

**第 2 讲 · Fri Sep 26 · Test-time Compute Scaling**
- [Large Language Monkeys: Scaling Inference Compute with Repeated Sampling (Brown et al. 2024)](https://arxiv.org/abs/2407.21787)
- [Archon: An Architecture Search Framework for Inference-Time Techniques (Saad-Falcon et al. 2024)](https://www.arxiv.org/abs/2409.15254)
- [Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters (Snell et al. 2024)](https://arxiv.org/abs/2408.03314)
- [How Do Large Language Monkeys Get Their Power (Laws)?](https://arxiv.org/abs/2502.17578)

**第 3 讲 · Mon Sep 29 · Robust Verification**
- [Shrinking the Generation-Verification Gap with Weak Verifiers](https://arxiv.org/abs/2506.18203)
- [Training Verifiers to Solve Math Word Problems (Cobbe et al. 2021)](https://arxiv.org/abs/2110.14168)
- [Let's Verify step by step (Lightman et al. 2023)](https://arxiv.org/abs/2305.20050)
- [Math-Shepherd: Verify and Reinforce LLMs Step-by-step without Human Annotations (Wang et al. 2023)](https://arxiv.org/abs/2312.08935)

**第 4 讲 · Fri Oct 3 · Learning from feedback with tools/code**  
*截止：Homework 1 out (due Oct 13)*
- [ReAct: Synergizing Reasoning and Acting in Language Models (Yao et al. 2022)](https://arxiv.org/abs/2210.03629)
- [RLEF: Grounding Code LLMs in Execution Feedback with Reinforcement Learning](https://arxiv.org/abs/2410.02089)
- [Constitutional AI: Harmlessness from AI Feedback](https://arxiv.org/abs/2212.08073)

**第 5 讲 · Mon Oct 6 · Multi-step Reasoning/Planning**
- [SWiRL: Synthetic Data Generation & Multi-Step RL for Reasoning & Tool Use](https://arxiv.org/abs/2504.04736)
- [Language Agent Tree Search Unifies Reasoning Acting and Planning in Language Models (Zhou et al. 2023)](https://arxiv.org/abs/2310.04406)
- [SPRINT: Enabling Interleaved Planning and Parallelized Execution in Reasoning Models](https://arxiv.org/abs/2506.05745)
- [ADaPT: As-Needed Decomposition and Planning with Language Models (Prasad et al. 2024)](https://arxiv.org/abs/2311.05772)
- [Wider or Deeper? Scaling LLM Inference-Time Compute with Adaptive Branching Tree Search](https://arxiv.org/abs/2503.04412)

**第 6 讲 · Fri Oct 10 · Train Time Scaling/Scaling RL**  
*截止：Project Proposal due*
- [STaR: Bootstrapping Reasoning With Reasoning (Zelikman et al. 2022)](https://arxiv.org/pdf/2203.14465)
- [DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models](https://arxiv.org/abs/2402.03300)
- [DAPO: An Open-Source LLM Reinforcement Learning System at Scale](https://arxiv.org/abs/2503.14476)

**第 7 讲 · Mon Oct 13 · Open-Ended Evolution of Self-Improving Agents**  
*截止：Homework 2 out on Oct 14 (due Oct 22)*
- [Automated design of agentic systems](https://arxiv.org/pdf/2505.22954)
- [The AI Scientist: Towards Fully Automated Open-Ended Scientific Discovery (Lu et al. 2024)](https://arxiv.org/abs/2408.06292)
- [AlphaEvolve: A Gemini-powered coding agent for designing advanced algorithms](https://storage.googleapis.com/deepmind-media/DeepMind.com/Blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/AlphaEvolve.pdf) → [译文](papers/alphaevolve.md)

**第 8 讲 · Fri Oct 17 · Self improvement with Search & Deep Research Agents**
- [Competition-Level Code Generation with AlphaCode](https://arxiv.org/pdf/2203.07814)
- [AlphaCode 2 Technical Report](https://storage.googleapis.com/deepmind-media/AlphaCode2/AlphaCode2_Tech_Report.pdf)
- [Search-o1: Agentic Search-Enhanced Large Reasoning Models](https://arxiv.org/pdf/2501.05366)

**第 9 讲 · Mon Oct 20 · Guest Lecture Melvin Johnson (Google DeepMind)**

**第 10 讲 · Fri Oct 24 · Mid term presentations**  
*截止：Homework 3 out (due Nov 7)*

**第 11 讲 · Mon Oct 27 · Mid term presentations**

**第 12 讲 · Fri Oct 31 · Mid term presentations**

**第 13 讲 · Mon Nov 3 · Agentic Frameworks for Software Engineering**
- [CodeMonkeys: Scaling Test-Time Compute for Software Engineering](https://arxiv.org/abs/2501.14723)
- [KernelBench: Can LLMs Write Efficient GPU Kernels?](https://arxiv.org/pdf/2502.10517)
- [Improving Parallel Program Performance with LLM Optimizers via Agent-System Interfaces](https://arxiv.org/abs/2410.15625)

**第 14 讲 · Fri Nov 7 · Augmenting Agents with Memory Guest Lecturer: Junchen Jiang (LMCache, UChicago)**
- [Cartridges: Lightweight and general-purpose long context representations via self-study](https://arxiv.org/abs/2506.06266)
- [MemGPT: Towards LLMs as Operating Systems (Packer et al, 2023)](https://arxiv.org/abs/2310.08560)
- [CacheBlend: Fast Large Language Model Serving for RAG with Cached Knowledge Fusion](http://arxiv.org/abs/2405.16444)

**第 15 讲 · Mon Nov 10 · Guest Lecture Denny Zhou, Google DeepMind**

**第 16 讲 · Fri Nov 14 · Guest Lecture Thang Luong, Google DeepMind**

**第 17 讲 · Mon Nov 17 · Agentic Evaluations & Long-Horizon Tasks**
- [Measuring AI Ability to Complete Long Tasks](https://arxiv.org/abs/2503.14499)
- [GDPVal: Evaluating AI Model Performance on Real-World Economically Valuable Tasks](https://arxiv.org/abs/2510.04374)
- [DeepScholar-Bench: A Live Benchmark and Automated Evaluation for Generative Research Synthesis](https://arxiv.org/abs/2508.20033)

**第 18 讲 · Fri Nov 21 · Guest Lecture Misha Laskin (Reflection AI)**

**第  讲 · Mon Nov 24 · Holiday**

**第  讲 · Fri Nov 28 · Holiday**

**第 19 讲 · Mon Dec 1 · Guest Lecture Danny Driess (Physical Intelligence)**

**第 20 讲 · Fri Dec 5 · Future Research Areas**

**第  讲 · Wed Dec 10 · Final Project Due**  
*截止：Final project due (EoD)*

**第  讲 · Fri Dec 12 · Final Project Poster Presentation**


原始 PDF：[AlphaCode 2](../cs329a-articles/papers/alphacode-2.pdf) · [AlphaEvolve](../cs329a-articles/papers/alphaevolve.pdf)

<!-- BEGIN GENERATED INDEX -->

> 原文归档 **36** 份 · 中文 **36** 份 · 待译 **0** 份 · [翻译规范](../TRANSLATION_GUIDE_CS329A.md) · [原文目录](../cs329a-articles)

## 归档目录

### pages

| 日期 | 标题 | 归档入口 | 状态 |
|---|---|---|---|
| — | Stanford CS329A：自我改进的 AI 智能体（课程主页） | [中文](pages/index.md) · [原文归档](../cs329a-articles/pages/index.md) · [出处](<https://cs329a.stanford.edu>) | 译文 |
| — | CS329A 过往项目 | [中文](pages/pastprojects.md) · [原文归档](../cs329a-articles/pages/pastprojects.md) · [出处](<https://cs329a.stanford.edu/pastprojects.html>) | 译文 |

### papers

| 日期 | 标题 | 归档入口 | 状态 |
|---|---|---|---|
| — | ADaPT：用语言模型按需分解与规划 | [中文](papers/adapt.md) · [原文归档](../cs329a-articles/papers/adapt.md) · [出处](<https://arxiv.org/abs/2311.05772>) | 译文 |
| — | AI 科学家：迈向完全自动化的开放式科学发现 | [中文](papers/ai-scientist.md) · [原文归档](../cs329a-articles/papers/ai-scientist.md) · [出处](<https://arxiv.org/abs/2408.06292>) | 译文 |
| — | AlphaCode 2 技术报告 | [中文](papers/alphacode-2.md) · [原文归档](../cs329a-articles/papers/alphacode-2.md) · [出处](<https://storage.googleapis.com/deepmind-media/AlphaCode2/AlphaCode2_Tech_Report.pdf>) | 译文 |
| — | AlphaCode：竞赛级代码生成 | [中文](papers/alphacode.md) · [原文归档](../cs329a-articles/papers/alphacode.md) · [出处](<https://arxiv.org/abs/2203.07814>) | 译文 |
| — | AlphaEvolve：面向科学与算法发现的编码智能体 | [中文](papers/alphaevolve.md) · [原文归档](../cs329a-articles/papers/alphaevolve.md) · [出处](<https://storage.googleapis.com/deepmind-media/DeepMind.com/Blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/AlphaEvolve.pdf>) | 译文 |
| — | Archon：一个推理时技术的架构搜索框架 | [中文](papers/archon.md) · [原文归档](../cs329a-articles/papers/archon.md) · [出处](<https://arxiv.org/abs/2409.15254>) | 译文 |
| — | CacheBlend：面向 RAG 的高效大模型服务（缓存知识融合） | [中文](papers/cacheblend.md) · [原文归档](../cs329a-articles/papers/cacheblend.md) · [出处](<https://arxiv.org/abs/2405.16444>) | 译文 |
| — | Cartridges：通过自学习实现轻量通用长上下文表示 | [中文](papers/cartridges.md) · [原文归档](../cs329a-articles/papers/cartridges.md) · [出处](<https://arxiv.org/abs/2506.06266>) | 译文 |
| — | CodeMonkeys：为软件工程扩展测试时计算 | [中文](papers/codemonkeys.md) · [原文归档](../cs329a-articles/papers/codemonkeys.md) · [出处](<https://arxiv.org/abs/2501.14723>) | 译文 |
| — | Constitutional AI：来自 AI 反馈的无害性 | [中文](papers/constitutional-ai.md) · [原文归档](../cs329a-articles/papers/constitutional-ai.md) · [出处](<https://arxiv.org/abs/2212.08073>) | 译文 |
| — | DAPO：一个开源的大规模 LLM 强化学习系统 | [中文](papers/dapo.md) · [原文归档](../cs329a-articles/papers/dapo.md) · [出处](<https://arxiv.org/abs/2503.14476>) | 译文 |
| — | Darwin Gödel Machine：自我改进智能体的开放式进化 | [中文](papers/darwin-godel-machine.md) · [原文归档](../cs329a-articles/papers/darwin-godel-machine.md) · [出处](<https://arxiv.org/abs/2505.22954>) | 译文 |
| — | DeepScholar-Bench：生成式研究综合的实时基准与自动化评估 | [中文](papers/deepscholar-bench.md) · [原文归档](../cs329a-articles/papers/deepscholar-bench.md) · [出处](<https://arxiv.org/abs/2508.20033>) | 译文 |
| — | DeepSeekMath：推动开放语言模型数学推理的极限 | [中文](papers/deepseekmath.md) · [原文归档](../cs329a-articles/papers/deepseekmath.md) · [出处](<https://arxiv.org/abs/2402.03300>) | 译文 |
| — | GDPval：评估 AI 模型在真实世界经济有价值任务上的表现 | [中文](papers/gdpval.md) · [原文归档](../cs329a-articles/papers/gdpval.md) · [出处](<https://arxiv.org/abs/2510.04374>) | 译文 |
| — | KernelBench：大语言模型能写出高效的 GPU 内核吗？ | [中文](papers/kernelbench.md) · [原文归档](../cs329a-articles/papers/kernelbench.md) · [出处](<https://arxiv.org/abs/2502.10517>) | 译文 |
| — | 大语言模型猴子：用重复采样扩展推理计算 | [中文](papers/large-language-monkeys.md) · [原文归档](../cs329a-articles/papers/large-language-monkeys.md) · [出处](<https://arxiv.org/abs/2407.21787>) | 译文 |
| — | LATS：语言智能体树搜索统一语言模型中的推理、行动与规划 | [中文](papers/lats.md) · [原文归档](../cs329a-articles/papers/lats.md) · [出处](<https://arxiv.org/abs/2310.04406>) | 译文 |
| — | 让我们逐步验证 | [中文](papers/lets-verify-step-by-step.md) · [原文归档](../cs329a-articles/papers/lets-verify-step-by-step.md) · [出处](<https://arxiv.org/abs/2305.20050>) | 译文 |
| — | 大语言模型猴子从何获得（超）能力？（缩放定律） | [中文](papers/llm-monkeys-power-laws.md) · [原文归档](../cs329a-articles/papers/llm-monkeys-power-laws.md) · [出处](<https://arxiv.org/abs/2502.17578>) | 译文 |
| — | 通过智能体-系统接口用 LLM 优化器改进并行程序性能 | [中文](papers/llm-optimizers-agent-system-interfaces.md) · [原文归档](../cs329a-articles/papers/llm-optimizers-agent-system-interfaces.md) · [出处](<https://arxiv.org/abs/2410.15625>) | 译文 |
| — | Math-Shepherd：无需人工标注即可逐步验证与强化大语言模型 | [中文](papers/math-shepherd.md) · [原文归档](../cs329a-articles/papers/math-shepherd.md) · [出处](<https://arxiv.org/abs/2312.08935>) | 译文 |
| — | 衡量 AI 完成长任务的能力 | [中文](papers/measuring-long-tasks.md) · [原文归档](../cs329a-articles/papers/measuring-long-tasks.md) · [出处](<https://arxiv.org/abs/2503.14499>) | 译文 |
| — | MemGPT：迈向作为操作系统的大语言模型 | [中文](papers/memgpt.md) · [原文归档](../cs329a-articles/papers/memgpt.md) · [出处](<https://arxiv.org/abs/2310.08560>) | 译文 |
| — | ReAct：在语言模型中协同推理与行动 | [中文](papers/react.md) · [原文归档](../cs329a-articles/papers/react.md) · [出处](<https://arxiv.org/abs/2210.03629>) | 译文 |
| — | RLEF：用强化学习将代码 LLM 锚定在执行反馈上 | [中文](papers/rlef.md) · [原文归档](../cs329a-articles/papers/rlef.md) · [出处](<https://arxiv.org/abs/2410.02089>) | 译文 |
| — | 优化扩展 LLM 测试时计算可比扩展模型参数更有效 | [中文](papers/scaling-test-time-compute-optimally.md) · [原文归档](../cs329a-articles/papers/scaling-test-time-compute-optimally.md) · [出处](<https://arxiv.org/abs/2408.03314>) | 译文 |
| — | Search-o1：智能体搜索增强的大型推理模型 | [中文](papers/search-o1.md) · [原文归档](../cs329a-articles/papers/search-o1.md) · [出处](<https://arxiv.org/abs/2501.05366>) | 译文 |
| — | SPRINT：在推理模型中实现交错规划与并行执行 | [中文](papers/sprint.md) · [原文归档](../cs329a-articles/papers/sprint.md) · [出处](<https://arxiv.org/abs/2506.05745>) | 译文 |
| — | STaR：用推理自举推理 | [中文](papers/star.md) · [原文归档](../cs329a-articles/papers/star.md) · [出处](<https://arxiv.org/abs/2203.14465>) | 译文 |
| — | SWiRL：面向推理与工具使用的合成数据生成与多步 RL | [中文](papers/swirl.md) · [原文归档](../cs329a-articles/papers/swirl.md) · [出处](<https://arxiv.org/abs/2504.04736>) | 译文 |
| — | 通过训练验证器求解数学应用题 | [中文](papers/training-verifiers-gsm8k.md) · [原文归档](../cs329a-articles/papers/training-verifiers-gsm8k.md) · [出处](<https://arxiv.org/abs/2110.14168>) | 译文 |
| — | 用弱验证器缩小生成与验证的差距 | [中文](papers/weak-verifiers-gen-verification-gap.md) · [原文归档](../cs329a-articles/papers/weak-verifiers-gen-verification-gap.md) · [出处](<https://arxiv.org/abs/2506.18203>) | 译文 |
| — | 更宽还是更深？用自适应分支树搜索扩展 LLM 推理时计算 | [中文](papers/wider-or-deeper.md) · [原文归档](../cs329a-articles/papers/wider-or-deeper.md) · [出处](<https://arxiv.org/abs/2503.04412>) | 译文 |

<!-- END GENERATED INDEX -->
