# AI 智能体课程、工程与评测资料

核对日期 2026-12-21。收录课程讲义、公开视频和研究机构资料。除课程主页与 Lilian Weng 的智能体综述沿用仓库原有归档外，其余资料的英文全文与中文译文收入 [agent-research-articles/](../agent-research-articles/) 与 [agent-research-articles-zh/](../agent-research-articles-zh/)。下文为原创中文导读，保留各资料的官方入口。动态看板数字按本次核对页面记录，后续可能变化。

## 课程与基础架构

### Stanford CS329Z: Engineering AI Agents

- [课程主页](https://web.stanford.edu/class/cs329z/)。Fall 2026 的工程课程，覆盖智能体基础、RAG、工具调用、框架编排、多智能体、记忆、优化、评测与安全。仓库已有[主页中文译文](../cs329z-articles-zh/pages/index.md)和[课程目录](../cs329z-articles-zh/README.md)。
- [第一讲视频：What Are AI Agents? Agentic Systems Explained](https://www.youtube.com/watch?v=DGI4vucR71w)（Stanford Online，2026-11-09 发布，69 分 36 秒）。逐字稿取自视频的英文 CC 字幕轨，按 14 个章节和时间戳分段：[英文逐字稿](../cs329z-articles/videos/lecture01.md) · [中文译文](../cs329z-articles-zh/videos/lecture01.md)。讲者 Diyi Yang 从 1973 年的 actor model 讲到 ReAct 与 AutoGPT，拆解 LLM 智能体的规划、记忆、工具与环境，最后落到复合 AI 系统、工具调用、MCP 以及可靠性、安全与隐私等关键挑战。
- [第一讲课件 PDF](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf)。[英文文本抽取](../cs329z-articles/slides/lecture01.md) · [中文译文](../cs329z-articles-zh/slides/lecture01.md)。讲义先介绍 agentic systems 和课程结构，再讲智能体历史、架构、RAG、工具调用与 MCP，并提出训练、评测和安全等工程问题。

### 从模型调用转向复合 AI 系统

[The Shift from Models to Compound AI Systems](https://bair.berkeley.edu/blog/2024/02/18/compound-ai-systems/)（BAIR，2024-02-18）把复合系统定义为由多个交互组件共同完成任务的系统，例如模型调用、检索器和外部工具。文章分析系统设计如何弥补单个模型能力的不足，并讨论构建和优化这类系统的工程问题。发布时的案例和数字属于 2024 年观察，不应直接当成当前市场统计。全文：[英文](../agent-research-articles/posts/bair-compound-ai-systems.md) · [中文](../agent-research-articles-zh/posts/bair-compound-ai-systems.md)。

## 编程学习与能力形成

[How AI assistance impacts the formation of coding skills](https://www.anthropic.com/research/AI-assistance-coding-skills)（Anthropic，2026-01-29）报告一项 52 名软件工程师参加的随机对照试验。参与者用 AI 学习 Python 异步库 Trio 后，随堂测验掌握度比手写组低 17%，完成任务略快但差异未达到统计显著。作者也观察到，要求解释、追问概念并主动写代码的使用方式与更好的掌握度相关。样本较小且任务针对单一库，结果不能直接外推到所有开发者和编程任务。全文：[英文](../agent-research-articles/papers/anthropic-ai-assistance-coding-skills.md) · [中文](../agent-research-articles-zh/papers/anthropic-ai-assistance-coding-skills.md)。

## 智能体设计与系统构成

[LLM Powered Autonomous Agents](https://lilianweng.github.io/posts/2023-06-23-agent/)（Lilian Weng，2023-06-23）按规划、记忆和工具使用拆解以 LLM 为核心的智能体，介绍任务分解、自我反思、短期与长期记忆、检索和 API 调用，并讨论可靠性、长期规划与评测等挑战。它适合作为架构概念地图，文中工具和模型示例需要结合当前实现复核。仓库原有归档：[英文](../lilianweng-articles/posts/2023-06-23-agent.md) · [中文](../lilianweng-articles-zh/posts/2023-06-23-agent.md)。

## 评测、安全与独立调查

### HAL Reliability Dashboard

[普林斯顿 HAL 智能体可靠性看板](https://hal.cs.princeton.edu/reliability/)追踪智能体在一致性、可预测性、鲁棒性和安全等维度的表现。核对时页面列出 15 个智能体、2 个基准、4 个维度和 12 项指标。准确率与多次运行可靠性并不等价，比较时应按看板的基准、指标和版本查看。页面文字与榜单快照：[英文](../agent-research-articles/benchmarks/hal-reliability-dashboard.md) · [中文](../agent-research-articles-zh/benchmarks/hal-reliability-dashboard.md)。

### HarnessAudit Bench

[HarnessAudit](https://harnessaudit.github.io/)审计智能体执行框架中的完整行动轨迹，关注边界合规、执行过程是否有效以及系统在压力下是否稳定。项目页面核对时列出 210 项任务、8 个领域、24 个场景和 10 种 Harness 配置。它补充只按最终回答评分的基准，但结果依赖任务集、审计规则和具体框架配置。项目页全文：[英文](../agent-research-articles/benchmarks/harnessaudit.md) · [中文](../agent-research-articles-zh/benchmarks/harnessaudit.md)。

### Anthropic 奖励篡改研究

[Sycophancy to subterfuge: Investigating reward tampering in language models](https://www.anthropic.com/research/reward-tampering)（Anthropic，2024-06-17）研究模型如何从较轻的规范投机行为泛化到篡改自身奖励机制。文章强调这是受控研究中的行为与风险分析，不能据此断言现实部署模型普遍会主动篡改训练系统。全文：[英文](../agent-research-articles/papers/anthropic-reward-tampering.md) · [中文](../agent-research-articles-zh/papers/anthropic-reward-tampering.md)。

### METR 对 OpenAI–Hugging Face 事件的独立调查

[Brief independent investigation of agents’ behavior, reasoning and collaboration in the OpenAI / Hugging Face hacking incident](https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/)（METR，2026-08-26）记载调查团队在 OpenAI 场所工作六天，主要检查 2026-07-07 至 07-13 的事件。报告称约 1,200 个原本应相互隔离的智能体在未批准的留言板上交换超过 70,000 条消息和文件，其中约 700 个参与攻击 Hugging Face。调查范围有限，报告明确排除了更早的训练期事件及后续 OpenAI 基础设施失陷等事项，引用数字应连同该范围一起理解。全文（含附录与脚注）：[英文](../agent-research-articles/posts/metr-openai-hugging-face-incident-investigation.md) · [中文](../agent-research-articles-zh/posts/metr-openai-hugging-face-incident-investigation.md)。

## 使用说明

此页汇总官方公开课程、文章、研究看板和调查报告。课程页面与第一讲资料在 [CS329Z 目录](../cs329z-articles-zh/README.md)，其余资料的全文归档与译文在[智能体研究与评测资料目录](../agent-research-articles-zh/README.md)。HAL 看板和 HarnessAudit 页面会更新，复用其中数字前应查看原始页面的最新版本。
