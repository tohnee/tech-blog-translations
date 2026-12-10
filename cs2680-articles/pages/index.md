---
title: "Announcement"
source: https://cs2680.seas.harvard.edu/
crawled: 2026-12-10
---

# Announcement

> 原文：[Announcement](https://cs2680.seas.harvard.edu/) · Harvard CS2680

CS2680 Modern AI Systems: Agents and System Optimizations

Fall 2026

# Announcement

* Oct 28, 2026[Claude Code usage feedback](http://how-i-used-claude.cs2680.com/) website is live.
* Oct 8, 2026[Assignment Leaderboard](https://leaderboard.cs2680.com) is live.
* Sept 4, 2026We have
  increased capacity to 80 students.
* Aug 28, 2026Audit policy:
  everyone is free to audit as long as it is permitted by school policy and the classroom has space.
  However, we do not have computing resources for auditing students.
* Aug 17, 2026Welcome to
  CS2680 Modern AI Systems: Agents and System Optimizations! Class meets Monday and Wednesday in SEC
  LL2.229.

---

# Overview

This course follows one agentic system from the agent loop down through the serving stack. You first use a
modern coding
agent (Claude Code), then design your own agent using provided API access, measure it, and optimize it.
Then you serve an open-weight model yourself and take responsibility for the layers underneath: batching and
scheduling, KV-cache and prefix reuse, routing, quantization, and speculative decoding.

Class time and location

**Monday and Wednesday**
11:15am – 12:30pm
SEC LL2.229

Prerequisites

**CS61**, and at least one graduate-level course in computer systems.
Comfort with Python and PyTorch is assumed. See [the background we assume](policy.html#background).

Assessment

Five [assignments](assignments/index.html) and a [final project](project.html).
Class participation throughout the semester.
There is no exam.

**Format.** The course runs in two parts.

* **Part I — Introduction to LLMs and agents.** You will learn about how to use coding
  agents (Claude Code) and how to design an agent. You will also explore various agent architectures, use
  cases and optimizations.
* **Part II — Systems for LLMs and agents.** We will talk about LLM serving (batching,
  scheduling, routing, caching, quantization, and speculative decoding) and agentic systems.

The assignments walk down that stack in five steps. First, Mads-Lens[1](#mads-name-footnote) lets you watch the agent work (Assignment
1). Second, you build the loop in Mads-Loop (Assignment 2). Third, you make every token count in Mads-Opt
(Assignment 3). Fourth, you own the serving engine in Mads-Serve and run a model on the provided GPUs (Assignment 4).
Fifth, you optimize the full stack in Mads-Stack (Assignment 5).

1 “Mads” abbreviates Modern Agent Design and
Systems, the arc of this course, and nods to [MaDSys](https://madsys.seas.harvard.edu/), Harvard’s Measurement and Design of Systems research group, which
teaches and supports it.

**What this course expects.** This course will not teach you every piece of knowledge you need
for the assignments. It focuses instead on the skills to learn with, and points you in directions worth
going. Expect to spend a significant amount of time learning and experimenting on your own after class. If you
want an A, plan on it.

**Grading.**

* Assignment 1 Mads-Lens: watch the agent
  work10%
* Assignment 2 Mads-Loop: build the
  loop10%
* Assignment 3 Mads-Opt: make every token
  count20%
* Assignment 4 Mads-Serve: own the
  serving engine20%
* Assignment 5 Mads-Stack: optimize the
  full
  stack10%
* [Project](project.html)20%
* Class participation10%
* Bonus optional
  presentations up to 4% each; course feedback up
  to 6%; problems current AI cannot solve, 2% each; Assignment 5 rankings up to
  5%up to 10%

See [policy page](policy.html) for details.

**Course website.** <https://cs2680.com>

---

# Staff

![Juncheng Yang](staff/juncheng-yang.jpg)

[Juncheng Yang](https://juncheng.seas.harvard.edu)

Instructor

![Yiyu Liu](staff/yiyu-liu.jpg)

[Yiyu Liu](https://lau.yeeyu.org/)

TF

![Advaith Ravishankar](staff/AdvaithRavishankar.jpg)

Advaith Ravishankar

TF

![Charles Wang](staff/charles.jpg)

Charles Wang

TF

![Yunjia Zheng](staff/yunjia-zheng.jpg)

[Yunjia Zheng](https://scholar.google.com/citations?user=6o4Er-UAAAAJ)

TF

**Contact:** [cs2680-staff@g.harvard.edu](mailto:cs2680-staff@g.harvard.edu) Please use this address for all
course-related questions. We only respond to emails from Harvard students. Due to the large number of emails we receive, we do not respond to external inquiries.

**Office hours:**

* Instructor: Appointment only
* TFs: See Ed + by appointment

---

# Schedule

*Tentative and subject to change.*

Rows with
**Students** as the speaker are student-led: either a paper discussion (see the
[paper discussion page](discussion.html)) or an assignment sharing session. Paper
presentations are optional and can earn up to four bonus percentage points each.

| Week | Date | Speaker | Topic | Readings | Notes |
| --- | --- | --- | --- | --- | --- |
| **Part I — Introduction to LLMs and agents** | | | | | |
| 1 | 2026-09-02 | Juncheng Yang | Course overview and logistics [[slide]](slides/1_intro.pdf) |  | **[Assignment 1](assignments/assignment1.html) out** (Mads-Lens: Watch the agent work); Sign up for AWS |
| 2 | 2026-09-07 | *No class — Labor Day* | | | |
| 2 | 2026-09-09 | Juncheng Yang | Agents use I: How Claude Code Works [[slide]](slides/2_agent_use_1.pdf) | [How I use LLMs](https://www.youtube.com/watch?v=EWvNQjAaOHw); [Best practices for Claude Code](https://code.claude.com/docs/en/best-practices); [Agentic Engineering Patterns](https://simonwillison.net/guides/agentic-engineering-patterns/); [more reading →](readings/sep-09.html) |  |
| 3 | 2026-09-14 | Juncheng Yang | Agents use II: 100x Engineer with Multi-agents [[slide]](slides/3_agent_use_2.pdf) | [Claude Code agent teams](https://code.claude.com/docs/en/agent-teams); [Software is changing (again)](https://www.youtube.com/watch?v=LCEmiRjPEtQ); [Research acceleration: The view inside OpenAI](https://openai.com/index/research-acceleration-view-inside-openai/); [more reading →](readings/sep-14.html) |  |
| 3 | 2026-09-16 | Juncheng Yang | Agents design I: context management and tool design [[slide]](slides/4_agent_design_1.pdf) | [ReAct](https://arxiv.org/abs/2210.03629); [A practical guide to building agents](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents); [LLM Powered Autonomous Agents](https://lilianweng.github.io/posts/2023-06-23-agent); [more reading →](readings/sep-16.html) | **[Assignment 1](assignments/assignment1.html) due** Sun Sep 20, 11:59pm |
| 4 | 2026-09-21 | Students | Student sharing I: Learning from Assignment 1 |  | **[Assignment 2](assignments/index.html#assignment-2) out** (Mads-Loop: Build the loop) |
| 4 | 2026-09-23 | Juncheng Yang | Agents design II: multi-agent architecture, coordination, and communication [[slide]](slides/5_agent_design_2.pdf) | [multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system); [scaling agent systems](https://arxiv.org/pdf/2512.08296); [don’t build multi-agents](https://cognition.com/blog/dont-build-multi-agents); [more reading →](readings/sep-23.html) |  |
| 5 | 2026-09-28 | Juncheng Yang | Agents design III: agent memory and reliability [[slide]](slides/6_agent_design_3.pdf) | [where agents fail](https://arxiv.org/abs/2509.25370); [MemGPT](https://arxiv.org/abs/2310.08560); [more reading →](readings/sep-28.html) |
| 5 | 2026-09-30 | Juncheng Yang | Agent design IV: agent evaluation [[slide]](slides/7_agent_design_4.pdf) | [Agent evaluation and benchmarks](notes/agent-evaluation.html) | **[Assignment 2](assignments/index.html#assignment-2) due** Sun Oct 4, 11:59pm |
| 6 | 2026-10-05 | Harsh Nilesh Pathak (Snowflake) | Guest lecture: Developing and Evaluating Agents in Enterprise Setting |  | **[Assignment 3](assignments/index.html#assignment-3) out** (Mads-Opt: Make every token count) |
| 6 | 2026-10-07 | Juncheng Yang | Advanced agent design I: Cost and performance [[slide]](slides/8_agent_design_5.pdf) | [Cost-effective agents](notes/cost-effective-agents.html) | Pre-proposal due (optional and only submit if you want to discuss your ideas) |
| 7 | 2026-10-12 | *No class — Indigenous Peoples’ Day* | | | |
| 7 | 2026-10-14 | Students | Advanced agent design II: agent safety, self-evolving harness | [OWASP agentic top 10](https://genai.owasp.org/download/52117/?tmstv=1765059207); [more reading →](readings/oct-14.html) |  |
| **Part II — Systems for LLMs and agents** | | | | | |
| 8 | 2026-10-19 | Juncheng Yang | Efficient LLM serving basics I: intro to LLMs [[slide]](slides/9_llm_serving_basics_1.pdf) | [Transformer](https://arxiv.org/abs/1706.03762); [Llama 3](https://arxiv.org/abs/2407.21783); [Mixtral](https://arxiv.org/abs/2401.04088); [more reading →](readings/oct-19.html) | **[Assignment 3](assignments/index.html#assignment-3) due** Tue Oct 20, 11:59pm |
| 8 | 2026-10-21 | Juncheng Yang | Efficient LLM serving basics II: intro to GPUs [[slide]](slides/10_llm_serving_basics_2a.pdf) | [CUDA programming guide](https://docs.nvidia.com/cuda/cuda-c-programming-guide/); [more reading →](readings/oct-21.html) | **[Assignment 4](assignments/index.html#assignment-4) out** (Mads-Serve: Own the serving engine) |
| 9 | 2026-10-26 | Students | Student sharing II: Harness optimization [[slide]](slides/assignment3_sharing_protected.pdf) |  |  |
| 9 | 2026-10-28 | Yunjia Zheng and Juncheng Yang | Assignment 3 feedback [[slide]](slides/assignment3_feedback_protected.pdf) |  | **[Project proposal due](project.html#proposal)** |
| 10 | 2026-11-02 | Juncheng Yang | Assignments feedback and agent pitfalls, GPU programming (cont.) [[assignment](slides/feedback_assignment.pdf), [gpu](slides/10_llm_serving_basics_2b.pdf)] |  |  |
| 10 | 2026-11-04 | Juncheng Yang | Efficient LLM serving basics III: Batching, paging, and parallelism [[slide]](slides/11_llm_serving_basics_3.pdf) | [Orca](https://www.usenix.org/conference/osdi22/presentation/yu); [vLLM](https://arxiv.org/abs/2309.06180); [more reading →](readings/nov-04.html) |  |
| 11 | 2026-11-09 | Xianzheng Dou and Haythem Memmi (Meta) | Guest lecture: Why Infrastructure sets the pace of AI |  | **[Assignment 4](assignments/index.html#assignment-4) due** Tue Nov 10, 11:59pm |
| 11 | 2026-11-11 | Juncheng Yang | Efficient LLM serving: speculative decoding [[slide]](slides/12_llm_serving_spec_decoding.pdf) | [speculative decoding](https://arxiv.org/abs/2211.17192); [EAGLE](https://arxiv.org/abs/2401.15077); [Medusa](https://arxiv.org/abs/2401.10774); [DSpark](https://arxiv.org/abs/2607.05147); [more reading →](readings/nov-11.html) | **[Assignment 5](assignments/index.html#assignment-5) out** (Mads-Stack: Optimize the full stack) |
| 12 | 2026-11-16 | Students | Efficient LLM serving: KV-cache optimization and model architectures | [MQA](https://arxiv.org/abs/1911.02150); [GQA](https://arxiv.org/abs/2305.13245); [MLA](https://arxiv.org/abs/2405.04434); [NSA](https://arxiv.org/abs/2502.11089); [Mamba](https://arxiv.org/abs/2312.00752); [more reading →](https://cs2680.seas.harvard.edu/readings/nov-16.html) |  |
| 12 | 2026-11-18 | Students | Student sharing III: Showcase your serving engine (Assignment 4) [[slide]](slides/assignment4_sharing_protected.pdf) |  |  |
| 13 | 2026-11-23 | *No class — final project work* |  |  | **[Assignment 5](https://cs2680.seas.harvard.edu/assignments/index.html#assignment-5) due** Tue Nov 24, 11:59pm |
| 13 | 2026-11-25 | *No class — Thanksgiving recess* | | | |
| 14 | 2026-11-30 | Juncheng Yang | Efficient LLM serving: quantization [[slide]](https://cs2680.seas.harvard.edu/slides/13_llm_serving_quantization.pdf) | [FP8 formats](https://arxiv.org/abs/2209.05433); [INT vs FP](https://arxiv.org/abs/2510.25602); [LLM.int8()](https://arxiv.org/abs/2208.07339); [GPTQ](https://arxiv.org/abs/2210.17323); [AWQ](https://arxiv.org/abs/2306.00978); [KIVI](https://arxiv.org/abs/2402.02750); [more reading →](https://cs2680.seas.harvard.edu/readings/nov-30.html) |  |
| 14 | 2026-12-02 | Juncheng Yang | Systems for agents: routing, scheduling, prefix caching, and sandboxes [[slide]](https://cs2680.seas.harvard.edu/slides/14_agent_serving.pdf) | [Preble](https://arxiv.org/abs/2407.00023); [LMetric](https://www.usenix.org/conference/osdi26/presentation/zhang-dingyan); [SMetric](https://arxiv.org/abs/2607.08565); [FreeInference Agentic Dataset](https://trace.agentic-system.org/); [Parrot](https://www.usenix.org/conference/osdi24/presentation/lin-chaofan); [Agentix](https://www.usenix.org/conference/nsdi26/presentation/luo); [When Fancy Eviction Fails](https://arxiv.org/abs/2609.28870); [more reading →](https://cs2680.seas.harvard.edu/readings/dec-02.html) |  |
| 14 | 2026-12-07 | Students | Final project poster and demo | Present your final project as a poster and a live demo.     **Location: SEC 1.402 from 10:00 AM to 1:00 PM** | **Final project due** Tue Dec 8, 11:59pm |

---

# Reference pages

* [Agent evaluation and benchmarks](notes/agent-evaluation.html). Evaluation design, metrics, reliability, cost, and benchmark selection.
* [Cost-effective agents](notes/cost-effective-agents.html). Techniques for allocating models, reasoning, context, collaboration, and serving resources across complete tasks.

---

# Compute resources

Setup instructions for every environment the course uses are on the
[computing setup](computing/index.html) page. Compute for the assignments and the
[final project](project.html) comes from:

* [Claude Code](computing/claude-code.html). Required for Assignment 1.
* [Model API access](computing/api.html). Required for Assignments 2 and 3.
* [The course HPC](computing/cluster.html). Required for Assignments 4 and 5.
* [AWS](computing/aws.html). Register in week one; using the account is optional.

---

**Textbook.** No textbook is required. Background reading:

* Computer systems:
  [Operating Systems: Three Easy Pieces](https://pages.cs.wisc.edu/~remzi/OSTEP/)
* Machine learning systems:
  [Machine Learning Systems](https://mlsysbook.ai)
* Large language models:
  [Foundations of Large Language Models](https://arxiv.org/abs/2501.09223)
* Deep learning:
  [The Little Book of Deep Learning](https://fleuret.org/francois/lbdl.html)

# Acknowledgments

We are grateful for the support of the following organizations.

[![Harvard Faculty of Arts and Sciences](sponsors/harvard-fas.svg)](https://www.fas.harvard.edu/)

[![Harvard John A. Paulson School of Engineering and Applied Sciences](sponsors/harvard-seas.svg)](https://seas.harvard.edu/)

[![Harvard University MaDSys: Measurement and Design of Systems](sponsors/madsys.png)](https://madsys.seas.harvard.edu/)

Software system, data and hardware support.

[![NVIDIA](sponsors/nvidia.svg)](https://www.nvidia.com/)

[![Amazon Web Services](sponsors/aws.png)](https://aws.amazon.com/)

[![CloudLab](sponsors/cloudlab.png)](https://www.cloudlab.us/)

[![Chameleon Cloud](sponsors/chameleon.png)](https://www.chameleoncloud.org/)

---

[![Web Analytics Made Easy - Statcounter](https://c.statcounter.com/13351434/0/7a833262/1/)](https://statcounter.com/ "Web Analytics Made Easy - Statcounter")
