---
title: "Frameworks & Orchestration"
source: https://web.stanford.edu/class/cs329z/slides/lecture05.pdf
date: 2026-10-07
pages: 132
crawled: 2026-12-10
---

# Frameworks & Orchestration

> PDF 讲义文本抽取：[lecture05.pdf](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf) · Stanford CS329Z

Frameworks & Orchestra0on
Diyi Yang, Michael Ryan, John Yang
CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
Announcements
•Project Proposal is due Friday 10/9 at 11:59pm on Gradescope!
•Submit as a group, please do not submit the same proposal individually!
•Apply for Google Credits by this Friday!  Enrolled students should have received
an email from John.
•You should already have access to OpenRouter credits courtesy of Laude!
•Homework 1 was released, due on Friday October 30th at 11:59pm.
•Start early!  It’s a new homework and it’s preRy long!

CS329Z: Engineering AI Agents
Quick Poll
Who in this room has used
?

CS329Z: Engineering AI Agents
Abstrac0ons in Frameworks
Writing Backprop by hand
 Writing Backprop with PyTorch

CS329Z: Engineering AI Agents
Frameworks abstract away some of the
underlying system details.
In the rest of the course you must
implement/understand the system details.
The goal for today is to learn the
abstrac0ons.

CS329Z: Engineering AI Agents
Learning Objec0ves
•Iden0fy common frameworks used in agenUc system engineering.
•Relate the abstracUons introduced by these frameworks back to the
underlying system designs we have discussed in the course.
•Assess the usefulness of diﬀerent tools for agent orchestraUon and
reliability.

CS329Z: Engineering AI Agents
Lecture Overview
•What does it mean to “Engineer” Agents? (10 mins)
•Frameworks for Workﬂows and Programs (25 mins)
•Open Source Agent Harnesses (15 mins)
•OrchestraUon and T elemetry (15 mins)
•Best PracUces and Challenges (15 mins)

CS329Z: Engineering AI Agents
Want to follow along with code today?
This lecture notebook will use about $1 or less of OpenRouter credits.

CS329Z: Engineering AI Agents
What does it mean to “Engineer”
Agents?
“Engineer” Agents? Workﬂows Agent Harnesses Orchestration Best Practices

CS329Z: Engineering AI Agents
Three Pillars of AI Systems
Data
•Training Data
•Rollouts
•Demonstrations
•Human Feedback
•…
System or
Model
•Language Model
•Compound AI
System /
Workﬂow
•Agentic System
•…
Evaluation +
Metric
•Pass Rate
•Exact Match
•LLM Judge
•Cost/Latency
•…

CS329Z: Engineering AI Agents
Three Pillars of AI Systems
Data
•Training Data
•Rollouts
•Demonstrations
•Human Feedback
•…
System or
Model
•Language Model
•Compound AI
System /
Workﬂow
•Agentic System
•…
Evaluation +
Metric
•Pass Rate
•Exact Match
•LLM Judge
•Cost/Latency
•…
AI System

CS329Z: Engineering AI Agents
Three Pillars of AI Systems
Data
•Training Data
•Rollouts
•Demonstrations
•Human Feedback
•…
System or
Model
•Language Model
•Compound AI
System /
Workﬂow
•Agentic System
•…
Evaluation +
Metric
•Pass Rate
•Exact Match
•LLM Judge
•Cost/Latency
•…
AI System Engineering

CS329Z: Engineering AI Agents
This Course
IntroducUon — What Are AgenUc Systems?LLMs for Builders
Retrieval-Augmented GeneraUon (RAG) T ool Use & FuncUon Calling
Frameworks & OrchestraUon Agent Design PaRerns & Scaﬀolds
Agent Memory Architectures MulU-Agent Systems
OpUmizaUon What Data Do Agents Need?
Data SelecUon & Quality EvaluaUon Fundamentals & Benchmark Design
LLM-as-Judge & EvaluaUon InfrastructureAgent Safety & Guardrails
Coding & Sojware Agents ProacUve Agents
FronUers & Open Problems
System or
Model
Data
Evaluation +
Metric
Emerging
Topics

CS329Z: Engineering AI Agents
Framework Landscape
Model Workﬂow or
Compound AI System
Agent
Small part of
a larger
system
Logic and
Orchestration
Lies in the
Program
Control ﬂow
is role of the
AI Model
…
Spectrum of Control Flow (Agency)
OpenAI API
Anthropic API
…
 …

CS329Z: Engineering AI Agents
Framework Landscape
Model Workﬂow or
Compound AI System
Agent
Small part of
a larger
system
Logic and
Orchestration
Lies in the
Program
Control ﬂow
is role of the
AI Model
OpenAI API
Anthropic API
…
 …
 …
Reliability:
 … Observability:
 …, ,,

CS329Z: Engineering AI Agents
Framework Landscape
Model Workﬂow or
Compound AI System
Agent
Small part of
a larger
system
Logic and
Orchestration
Lies in the
Program
Control ﬂow
is role of the
AI Model
OpenAI API
Anthropic API
…
 …
 …
Reliability:
 … Observability:
 …, ,,
Part 1 Part 2
Part 3

CS329Z: Engineering AI Agents
Are these frameworks actually used?

CS329Z: Engineering AI Agents
Recap
•Engineering AI Systems requires three core components: Data, System, Evals.
•Agency spectrum for ai systems ranges from models
➡ workﬂows
➡ agents.
•There are frameworks for each level of the spectrum.
•Some frameworks are dedicated to improving the reliability and observability of
agents.

CS329Z: Engineering AI Agents
Frameworks for Workﬂows and
Programs
“Engineer” Agents? Workﬂows Agent Harnesses Orchestration Best Practices

CS329Z: Engineering AI Agents
Framework Landscape
Model Workﬂow or
Compound AI System
Agent
Small part of
a larger
system
Logic and
Orchestration
Lies in the
Program
Control ﬂow
is role of the
AI Model
OpenAI API
Anthropic API
…
 …
 …
Reliability:
 … Observability:
 …, ,,

CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
Signatures
Modules
Optimizers
Strictly deﬁne Inputs/Outputs to the Language Model.
(What)
(How)
Compose signatures and program logic into callable functions.
Improve the prompts or weights of the program to maximize metrics.

CS329Z: Engineering AI Agents
Live Programming Demo

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Signatures

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Signatures

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Signatures
Not good that these are not following same format…

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Signatures

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Signatures

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Modules

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Modules

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Modules

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Modules

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Modules

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Modules

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Op0mizers

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Op0mizers
Data
•Training Data
•Rollouts
•Demonstrations
•Human Feedback
•…
System or
Model
•Language Model
•Compound AI
System /
Workﬂow
•Agentic System
•…
Evaluation +
Metric
•Pass Rate
•Exact Match
•LLM Judge
•Cost/Latency
•…

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Op0mizers: The Data

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Op0mizers: The Data

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Op0mizers: The Metric

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Op0mizers

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Op0mizers

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Op0mizers

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Op0mizers

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Op0mizers

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Agents

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Agents

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Agents

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Agents

CS329Z: Engineering AI Agents
React
Image Credit: https://arxiv.org/pdf/2210.03629

CS329Z: Engineering AI Agents
RLM
Image Credit: https://arxiv.org/pdf/2210.03629

CS329Z: Engineering AI Agents
DSPy Summary
•Signatures deﬁne input/output contracts
•Modules compose and specify how the signature contract should be fulﬁlled
•dspy.Predict, dspy.ChainOfThought, dspy.BestOfN, …
•OpUmizers can improve the prompts/weights of a program given data and a
metric.
•DSPy has built in modules to enable agents to fulﬁll the signature.
•dspy.ReAct, dspy.RLM

CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
Outline of a LangGraph Workﬂow
The State is a shared workspace for the graph.  You
can think of it as an object that the graph will modify.

CS329Z: Engineering AI Agents
Outline of a LangGraph Workﬂow
The State is a shared workspace for the graph.  You
can think of it as an object that the graph will modify.
Start EndEvery Graph needs a Start and End Node

CS329Z: Engineering AI Agents
Outline of a LangGraph Workﬂow
The State is a shared workspace for the graph.  You
can think of it as an object that the graph will modify.
Start End
Nodes are functions that read and write to/from the shared state

CS329Z: Engineering AI Agents
Outline of a LangGraph Workﬂow
The State is a shared workspace for the graph.  You
can think of it as an object that the graph will modify.
Start End
Edges Deﬁne Control Flow
Some Edges are Conditional

CS329Z: Engineering AI Agents
Outline of a LangGraph Workﬂow
The State is a shared workspace for the graph.  You
can think of it as an object that the graph will modify.
Start End

CS329Z: Engineering AI Agents
Outline of a LangGraph Agent
The State (can be message history)
Start
Tools
LLM
End

CS329Z: Engineering AI Agents
Live Programming Demo

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Building the Graph

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Structured I/O

CS329Z: Engineering AI Agents
State
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Node
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Graph
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Graph
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Condi0onal Edges and Workﬂows
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
State
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Nodes
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Condi0onal Edge
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Graph
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Graph
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Graph
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Agents

CS329Z: Engineering AI Agents
Agents
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Agents
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
LangGraph Summary
•LangGraph operates on shared state over a Graph
•Nodes read and write to the state
•Edges deﬁne the control ﬂow between the nodes
•Some edges can be condiUonal (to enable branching workﬂows)
•LangGraph has built-in tooling to create agents `create_agent`

CS329Z: Engineering AI Agents
Recap
…
•Workﬂows compose model calls, tools, and
program logic into a larger AI system.
•Frameworks expose diﬀerent abstrac0ons:
DSPy uses signatures and modules;
LangGraph uses state, nodes, and edges.
•We design the control ﬂow and choose
where the model makes decisions.
•Improvement requires data and evalua0on.
DSPy makes this explicit through opUmizers.

CS329Z: Engineering AI Agents
Open Source Agent Harnesses
“Engineer” Agents? Workﬂows Agent Harnesses Orchestration Best Practices

CS329Z: Engineering AI Agents
Framework Landscape
Model Workﬂow or
Compound AI System
Agent
Small part of
a larger
system
Logic and
Orchestration
Lies in the
Program
Control ﬂow
is role of the
AI Model
OpenAI API
Anthropic API
…
 …
 …
Reliability:
 … Observability:
 …, ,,

CS329Z: Engineering AI Agents
What is an Agent Harness?
Image Credit: CS329Z Lecture 1
Introduction — What Are Agentic Systems?

CS329Z: Engineering AI Agents
What diﬀeren0ates Agent Harnesses?
•Building an agent involves design choices: tools, memory, context
management, and execuUon.
•Diﬀerent harnesses make diﬀerent tradeoﬀs to suit their tasks and operaUng
environments.
•A good harness balances task success, cost, latency, and user control. The right
balance depends on the use case.

CS329Z: Engineering AI Agents
Mini SWE-Agent
•Does not have any tools other than bash
•Has a completely linear history — every step of the agent just appends to the
messages and that's it.
•Executes ac0ons with subprocess.run — every acUon is completely
independent (as opposed to keeping a stateful shell session running)

CS329Z: Engineering AI Agents
Open Hands
•Stores every step as an event — one JSON ﬁle per event on disk, and the
messages sent to the model are rebuilt from them each step.
•Keeps a persistent terminal — a tmux session, so cd, environment variables and
virtualenvs carry over between commands
•Stops itself when it is stuck — a detector ends the run ajer 4 repeats of the
same acUon and result.

CS329Z: Engineering AI Agents
Pi Agent
•Has only four tools — read, write, edit, and bash, with a system prompt under
1,000 tokens.
•No permission system — it runs with whatever permissions you launched with.
•Stores history as a tree, not a list — you can go back to an earlier message and
branch from there
•Deliberately Simple — there is no plan mode and no sub-agent tool

CS329Z: Engineering AI Agents
Open Claw
•Wakes itself up every 30 minutes — a heartbeat turn runs on a schedule, and
the agent replies NO_REPLY to stay silent.
•Runs as one long-lived Gateway — a single process owns all the chat channels.
•Builds its iden0ty from Markdown ﬁles — AGENTS.md, SOUL.md,
IDENTITY.md, USER.md and MEMORY.md are injected into the system prompt
•Stores memories every night — at 3 AM a background job reads through the
day's notes and moves the parts worth keeping into MEMORY.md

CS329Z: Engineering AI Agents
The Harness can make a big diﬀerence
Image Credit: https://arena.ai/blog/coding-agents-harness-tax

CS329Z: Engineering AI Agents
Meta-Harness
Image Credit: https://arxiv.org/pdf/2603.28052

CS329Z: Engineering AI Agents
Meta-Harness
Image Credit: https://arxiv.org/pdf/2603.28052

CS329Z: Engineering AI Agents
Bringing it together
•There is no one way to build an agent.
•In this course you will be experimenUng with all of these design decisions.
•Perhaps you can build the next popular agent harness :D

CS329Z: Engineering AI Agents
OrchestraUon and T elemetry
“Engineer” Agents? Workﬂows Agent Harnesses Orchestration Best Practices

CS329Z: Engineering AI Agents
Framework Landscape
Model Workﬂow or
Compound AI System
Agent
Small part of
a larger
system
Logic and
Orchestration
Lies in the
Program
Control ﬂow
is role of the
AI Model
OpenAI API
Anthropic API
…
 …
 …
Reliability:
 … Observability:
 …, ,,

CS329Z: Engineering AI Agents
Why is orchestra0on/telemetry needed?
Image Credit: https://metr.org/time-horizons/

CS329Z: Engineering AI Agents
Why is orchestra0on/telemetry needed?
•Agents run for long periods of Ume (although previous slides was “human-
Ume”), and the infra supporUng them must be reliable.
•It is useful to have logs and observability tools for debugging.
•These are hard taught lessons from good sojware engineering pracUces that
transfer over to agents.

CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
Te m p o ra l  E xe c u0on Model
Your Code (Client)
Activities are functional units that can fail.

CS329Z: Engineering AI Agents
Te m p o ra l  E xe c u0on Model
Your Code (Client)
Activities are functional units that can fail.
Workﬂows link activities together.

CS329Z: Engineering AI Agents
Te m p o ra l  E xe c u0on Model
Your Code (Client) Server
Activities are functional units that can fail.
Workﬂows link activities together.
Activity
Workers
Workﬂow
WorkersWorkers

CS329Z: Engineering AI Agents
Te m p o ra l  E xe c u0on Model
Your Code (Client) Server
Activities are functional units that can fail.
Workﬂows link activities together.
Execution
History &
State
Storage
Activity Queue
Workﬂow Queue
Task Queue
Activity
Workers
Workﬂow
WorkersWorkers

CS329Z: Engineering AI Agents
Live Programming Demo

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Durable Workﬂows

CS329Z: Engineering AI Agents
Making a Durable Workﬂow: Ac0vi0es
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Making a Durable Workﬂow: Workﬂow
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Making a Durable Workﬂow: Worker
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Making a Durable Workﬂow: Run it
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Making a Durable Workﬂow
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Making a Durable Workﬂow
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Retries

CS329Z: Engineering AI Agents
Retrying Flaky Ac0vi0es
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Retrying Flaky Ac0vi0es
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Retrying Flaky Ac0vi0es
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Retrying Flaky Ac0vi0es
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents This is a backup slide in case we cannot do the live demo.
Server Based Orchestra0on

CS329Z: Engineering AI Agents
Server Based Timing
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Server Based Timing
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Server Based Timing
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Server Based Timing
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Server Based Timing
This is a backup slide in case we cannot do the live demo.

CS329Z: Engineering AI Agents
Addi0onal Observability Frameworks

CS329Z: Engineering AI Agents
MLFlow
Image Credit: https://notebooks.databricks.com/devrel/mlﬂow/2024-11-27-dspy.html

CS329Z: Engineering AI Agents
LangSmith
Image Credit: https://www.langchain.com/blog/announcing-langsmith

CS329Z: Engineering AI Agents
LangFuse
Image Credit: https://langfuse.com/

CS329Z: Engineering AI Agents
Recap
•Orchestra0on keeps agents reliable
•Observability enables debugging and monitoring
•Pulling best pracUces and tools from sojware engineering will carry over into
agent engineering as well.
•Setng up evals, monitoring, durable execuUon, etc. is what separates building
agents from engineering agents.

CS329Z: Engineering AI Agents
Best PracUces and Challenges
“Engineer” Agents? Workﬂows Agent Harnesses Orchestration Best Practices

CS329Z: Engineering AI Agents
Keep it Simple
Model Workﬂow or
Compound AI System
Agent
Small part of
a larger
system
Logic and
Orchestration
Lies in the
Program
Control ﬂow
is role of the
AI Model
•You might not always need to build an agent.  SomeUmes a workﬂow is right for
the task.
•When you do build an agent think carefully about what tools you should
include.
•If you have a lot of data you may even be able to opUmize a model end to end.

CS329Z: Engineering AI Agents
Make Failures Observable and Recoverable
…
•Trace model calls, tool calls, state changes,
and errors.
•Set Umeouts, retry limits, and execuUon
budgets.
•Log outputs and diagnose failures.
•Monitor the state of your system.
You can raise the error to the agent to try again.

CS329Z: Engineering AI Agents
Example: Shepherd
Image Credit: https://arxiv.org/pdf/2605.10913

CS329Z: Engineering AI Agents
Run Evalua0ons
•The best way to make design decisions is to ground
them in evals.
•EvaluaUons enable opUmizaUon
•Building a proper eval is one of the most important
steps when making an AI system.
•Choose your metrics wisely (accuracy, cost, latency,
etc.)
•T est representaUve tasks, edge cases, and failure
scenarios.

CS329Z: Engineering AI Agents
Run Evalua0ons
Your Custom
Domain Eval!
… Unless you are building a general coding agent harness or
tesUng a general agent system improvement, the standard
coding benchmarks are NOT what you should climb on.

CS329Z: Engineering AI Agents
Challenges / Limita0ons
Image Credit: https://hamel.dev/blog/posts/prompt/
•AbstracUons lij you further from the
underlying system details, so ensure you
know what is going on under the hood.
•When building a complex AI system it can be
challenging to idenUfy where the failures
come from.  Make sure to look at the traces!
•Building on top of frameworks adds
dependencies and reliance on external
libraries to be maintained.

CS329Z: Engineering AI Agents
Recap
•Engineer Agents by Building -> Running -> Evalua0ng -> Improving.  The
engineering process is a cycle!
•Start simple and jusUfy added complexity.
•Design for failure and recovery.
•Use evidence and evaluaUon to assess quality, cost, and latency.
•Fully understand how your system works.

CS329Z: Engineering AI Agents
Summary
“Engineer” Agents? Workﬂows Agent Harnesses Orchestration Best Practices

CS329Z: Engineering AI Agents
Summary
•What does it mean to “Engineer” Agents?
•Frameworks for Workﬂows and Programs (DSPy, LangGraph)
•Open Source Agent Harnesses
•OrchestraUon and T elemetry (T emporal)
•Best PracUces and Challenges
