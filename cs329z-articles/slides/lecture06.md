---
title: "Agent Design Patterns & Scaffolds"
source: https://web.stanford.edu/class/cs329z/slides/lecture06.pdf
date: 2026-10-12
pages: 86
crawled: 2026-12-10
---

# Agent Design Patterns & Scaffolds

> PDF 讲义文本抽取：[lecture06.pdf](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf) · Stanford CS329Z

Agent Design Pa,erns and Scaﬀolds
Diyi Yang, Michael Ryan, John Yang
CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
Announcements
•Google credit submissions are due ASAP.  Do this today if you haven’t
yet!  Details on Ed.
•Please be careful about ICLR submission format.  We will be mostly
lenient about this proposal, but will enforce for midpoint/ﬁnal reports.
•Homework 1 is due Friday October 30th.
•Midpoint demo due November 4th, report due November 6th.

CS329Z: Engineering AI Agents
 Image Credit: h4ps:/ /refactoring.guru/design-pa4erns/singleton

CS329Z: Engineering AI Agents
Mar4n Fowler — author of “Pa=erns of Enterprise Applica4on Architecture”
“Pa4erns are half-baked—meaning you
always have to ﬁnish them yourself and
adapt them to your own environment.”

CS329Z: Engineering AI Agents
When building an agent system you
must make many design decisions.
To d ay we’ l l  i nt ro d u ce  design pa=erns.
In pracNce you will customize your
solu4ons.

CS329Z: Engineering AI Agents
Learning Objec4ves
•Deﬁne common design paTerns for workﬂows and agents.
•Compare and Contrast diﬀerent design paTerns for context
management for agents.
•Analyze the design decisions present in a producXon agent harness
(e.g. Pi)

CS329Z: Engineering AI Agents
Lecture Overview
•Review: Workﬂows vs Agents (5 minutes)
•Workﬂow Design PaTerns (15 minutes)
•Agent Design PaTerns: Reasoning/AcXng (20 minutes)
•Agent Design PaTerns: Context (20 minutes)
•Case Study: Pi (10 minutes)

CS329Z: Engineering AI Agents
Review: Workﬂows and Agents
Workﬂows vs AgentsWorkﬂow Designs Reasoning Designs Context Designs Case Study

CS329Z: Engineering AI Agents
Where does the control ﬂow lie?
Model Workﬂow or
Compound AI System
Agent
Small part of
a larger
system
Logic and
OrchestraNon
Lies in the
Program
Control ﬂow
is role of the
AI Model
GPT-6 Sol
Claude Fable 5.1
Ex)
Email Categorizer
News feed summarizer
Ex)
Customer Service
Agent
Coding Agent
Ex)

CS329Z: Engineering AI Agents
Where does the control ﬂow lie?
Image Credit: h4ps:/ /www.langchain.com/blog/how-to-
think-about-agent-frameworks
•Workﬂows are more predictable than
agents because the control ﬂow lies
in the program logic.
•Agents are more adaptable/ﬂexible
than workﬂows because the control
ﬂow lies in the LLMs decisions.

CS329Z: Engineering AI Agents
Workﬂows vs Agents (Example)

CS329Z: Engineering AI Agents
Workﬂows vs Agents
Workﬂows Agents
Control Flow Code LLM
Adapta4on Fixed (programmed) branches,
routes, and loops
Chooses next step based on
observaNons
Best Fit Tasks with a clear, repeatable
structure
Tasks requiring exploraNon and
ﬂexible decisions
Example Classify support Ncket -> retrieve
policy -> drab automaNc reply
Resolve support Ncket using tools
to invesNgate/solve the problem.
Real systems oben combine workﬂows and agents.

CS329Z: Engineering AI Agents
Workﬂow Design Pa4erns
Workﬂows vs AgentsWorkﬂow Designs Reasoning Designs Context Designs Case Study

CS329Z: Engineering AI Agents
Anthropic Workﬂow Taxonomyh4ps:/ /www.anthropic.com/engineering/building-eﬀecNve-agents

CS329Z: Engineering AI Agents
Workﬂow Design Pa=erns
•Prompt Chaining: Decomposing the problem into smaller steps.
•Rou4ng: Route the task to appropriate LLM.
•Paralleliza4on: Divide the work amongst mulNple threads.
•Orchestrator-Workers: IdenNfy subtasks and dispatch workers to complete them.
•Evaluator-Op4mizer: Generate an output, criNque or respond, and iterate on the
output.

CS329Z: Engineering AI Agents
Prompt Chaining
Image Credit: h4ps:/ /www.anthropic.com/engineering/building-eﬀecNve-agents
•Decompose a larger task into a series of smaller steps
•Trades oﬀ latency for accuracy
•Useful when a task is complicated and can beneﬁt from decomposiNon

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /www.anthropic.com/engineering/building-eﬀecNve-agents
•Classify an input and route it to the appropriate LLM (could vary on
model or prompt to handle diﬀerent cases)
•Helps when a complex task has several categories that could help to
process diﬀerently
•Can also be used to save money/Nme (weaker model for easier cases)
Rou4ng

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /www.anthropic.com/engineering/building-eﬀecNve-agents
•Sec4oning: Spligng up parallel independent work (e.g. ﬂagging a query
as safe/unsafe while simultaneously processing that query)
•Vo4ng: Inference-Nme scaling where you process the same input several
Nmes and the aggregator makes the ﬁnal conclusion
•Enables focusing each call on an individual aspect
Paralleliza4on

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /www.anthropic.com/engineering/building-eﬀecNve-agents
•One LLM dynamically breaks down tasks and delegates to worker LLMs
•Useful when it is diﬃcult to anNcipate the nature and number of
subtasks needed
•Similar to parallelizaNon but in this case the subtasks are dynamically
created.
Orchestrator-Workers

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /www.anthropic.com/engineering/building-eﬀecNve-agents
•One LLM generates the response and another provides evaluaNon and
feedback in a loop.
•Two necessary condiNons: (1) Clear arNculable feedback and (2) an LLM
is capable of providing that feedback.
•Also important that the generator can improve based on the feedback.
Evaluator-Op4mizer

CS329Z: Engineering AI Agents
ComposiNon of Workﬂow Pa4ernsReal systems are composiNons of these basic pa4erns.

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /github.com/stanford-oval/storm/tree/NAACL-2024-code-backup
Example: STORM

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2402.14207
Example: STORM

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2402.14207
Example: STORM
Approximately “Evaluator-OpNmizer”
Prompt Chaining ParallelizaNon
Orchestrator-Workers*
*This is close to parallelizaNon in this instance

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2402.14207
Example: STORM

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2409.15254
Archon: An Architecture Search Framework for
Inference-Time Techniques

CS329Z: Engineering AI Agents Table Credit: h4ps:/ /arxiv.org/pdf/2409.15254
Archon
output

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2409.15254
Archon

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2409.15254
Archon

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2409.15254
Recap
•Workﬂows are simpler to reproduce and
debug than agents
•We covered ﬁve common workﬂow pa4erns:
prompt chaining, rouNng, parallelizaNon,
orchestrator-workers, and evaluator-
opNmizer
•In pracNce real workﬂows are oben larger
composiNons of the individual components

CS329Z: Engineering AI Agents
Agent Design Pa4erns:
Reasoning/AcNng
Workﬂows vs AgentsWorkﬂow Designs Reasoning Designs Context Designs Case Study

CS329Z: Engineering AI Agents
Agents
Image Credit: h4ps:/ /www.anthropic.com/engineering/building-eﬀecNve-agents
In addiNon to the tools themselves we
need to design *how* the LLM reasons
and interacts with the environment.

CS329Z: Engineering AI Agents
ReAct (2023)Key Insight: reason before taking acNons

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2210.03629
ReAct: Reason + Act

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2210.03629
ReAct: Finetuning for Agents
InteresNngly, the original paper found that you need to ﬁne-tune for best performance.
Now ﬁne-tuning models to act as agents is common pracNce during post-training.

CS329Z: Engineering AI Agents Table Credit: h4ps:/ /arxiv.org/pdf/2210.03629
ReAct: Importance of Reasoning
•Useful to reason before taking
acNons.
•Including thoughts before acNons is
sNll very common today.

CS329Z: Engineering AI Agents
Reﬂexion (2023)Key Insight: self-reﬂecNon is useful

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2303.11366
Reﬂexion: Algorithm
Key Insight: Turn EvaluaNons/ReﬂecNons into “Memory” (context) for the actor LLM.

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2303.11366
Reﬂexion: Example Trajectories

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2303.11366
Reﬂexion
Reﬂexion improves accuracy over trials
 It’s the LLM reﬂecFon that helps, not
just the past trajectories

CS329Z: Engineering AI Agents Table Credit: h4ps:/ /arxiv.org/pdf/2310.01798
Limita4ons of Self-Reﬂec4on
•When asking an LLM to evaluate it’s
own responses it leads to decreased
performance.
•Reﬂexion gets around this by using
external environment feedback.
•This ﬁnding pre-dates reasoning
models, which show impressive
ability to self-correct during
reasoning.
•T oday self-reﬂecXon is typically built
into the LLM reasoning itself rather
than explicitly enforced.

CS329Z: Engineering AI Agents Table Credit: h4ps:/ /arxiv.org/pdf/2310.01798
CRITIC (2024)
Adding External T ools to the Veriﬁer is useful! (Make an agenNc veriﬁer)

CS329Z: Engineering AI Agents
CodeAct (2024)Key Insight: code is the right form factor for acNons

CS329Z: Engineering AI Agents
Image Credit: h4ps:/ /arxiv.org/pdf/2402.01030
JSON Ac4ons
InstrucFon:
Determine the most
cost-eﬀecXve country
to purchase the
smartphone model
“CodeAct1”.  The
countries to consider
are the USA, Japan,
Germany, and India.

CS329Z: Engineering AI Agents
Image Credit: h4ps:/ /arxiv.org/pdf/2402.01030
Code Ac4ons
InstrucFon:
Determine the most
cost-eﬀecXve country
to purchase the
smartphone model
“CodeAct 1”.  The
countries to consider
are the USA, Japan,
Germany, and India.
 Japan 904.0
“CodeAct 1”, country)

CS329Z: Engineering AI Agents
CodeAct: More Accurate and More Eﬃcient
Image Credit: h4ps:/ /arxiv.org/pdf/2402.01030
Code as AcNon has a higher success rate and accomplishes tasks in fewer turns.

CS329Z: Engineering AI Agents
Planning then execuNngKey Insight: planning enables turning agent acNon execuNon back into workﬂows

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2305.18323
ReWOO: Reasoning WithOut ObservaXon (2023)

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2305.18323
ReWOO
Planning, then execuNng enables higher accuracy with fewer tokens

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2312.04511
LLMCompiler (2024)
Diﬀerences from ReWOO:
Parallel ExecuNon and Dynamic Replanning

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2312.04511
LLMCompiler

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2312.04511
LLMCompiler

CS329Z: Engineering AI Agents
Recap

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2409.15254
Recap
•ReAct: Reasoning before acNng is useful.
•Reﬂexion: Self-reﬂecNon is incorporated into
the reasoning today.
•CodeAct: Code is a good form factor for
acNons.
•ReWOO/LLMCompiler: Compiling
workﬂows is primarily done with parallel tool
calls today.  Planning is sNll important.
•SomeNmes workﬂows are sNll used for
“sub-agent” orchestraNon.

CS329Z: Engineering AI Agents
Agent Design Pa4erns:
Context Management
Workﬂows vs AgentsWorkﬂow Designs Reasoning Designs Context Designs Case Study

CS329Z: Engineering AI Agents
Agents: Context
Image Credit: h4ps:/ /www.anthropic.com/engineering/building-eﬀecNve-agents
Context
Manager

CS329Z: Engineering AI Agents
Context Engineering
Image Credit: h4ps:/ /www.anthropic.com/engineering/
eﬀecNve-context-engineering-for-ai-agents

CS329Z: Engineering AI Agents
 Image Credit: h4ps:/ /github.com/gkamradt/needle-in-a-haystack

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /github.com/gkamradt/needle-in-a-haystack
Context Engineering: Principles
Focus the Context Preserve ConXnuity
•Keep only what you need for the
task at hand in the context
window.
•The enNre history does not need
to be in the context.
•Excessive informaNon is context-
bloat.
•Manipulate the context to
preserve requirements, goals,
constraints, progress, etc.
•PracNcally this also means
preserving the KV Cache

CS329Z: Engineering AI Agents
Context Management Pa4erns

CS329Z: Engineering AI Agents
Context Pa=erns Overview
•Persistent Event Log: Rebuild the context from the system events
•Memory Oﬄoading: Store knowledge to memory to enable pruning
•Compac4on: Summarizing prior context into a compressed descripNon
•Observa4on Masking: Hiding/truncaNng old outputs from tool calls
•Context Isola4on: Use subagents for speciﬁc tasks, only include in the
context what you actually need for the task at hand.

CS329Z: Engineering AI Agents
Persistent Event Log: OpenHands
Image Credit: h4ps:/ /arxiv.org/pdf/2407.16741v3

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /docs.openhands.dev/sdk/arch/events
•Everything gets preserved exactly as it happened even if the LLM input must
be changed.  The event log history can be immutable (append only).
•For every call to the LLM the input is reconstructed from the event log.
•An event log also enables hooks for external observers to monitor the system
state.
Persistent Event Log: OpenHands

CS329Z: Engineering AI Agents
Memory Oﬄoading: MemGPT
Storing things to memory or ﬁles frees up parts of the context to prune
Image Credit: h4ps:/ /arxiv.org/pdf/2310.08560

CS329Z: Engineering AI Agents
Compac4on
•Have the LLM summarize prior
reasoning, acNon, observaNon
instances.
•Compress the history into fewer
tokens.
•Can be helpful for the
compacNon itself to be agenNc.

CS329Z: Engineering AI Agents
Observa4on Masking
Image Credit: h4ps:/ /arxiv.org/pdf/2508.21433v3

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2508.21433v3
Observa4on Masking
•Instead of having an LLM
compact the context into a
summary you can take old
observaNons and truncate them.
•Especially useful for coding
agents where the observaNons
can be quite long.

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /arxiv.org/pdf/2508.21433v3
Observa4on Masking

CS329Z: Engineering AI Agents
Context Isola4on
Image Credit: h4ps:/ /www.langchain.com/blog/context-engineering-for-agents

CS329Z: Engineering AI Agents
Context Isola4on: Progressive Disclosure
Image Credit: h4ps:/ /www.anthropic.com/engineering/
equipping-agents-for-the-real-world-with-agent-skills
You don’t need all tools
and context in the iniNal
prompt, you can disclose
things later as needed
(e.g. skill ﬁles)

CS329Z: Engineering AI Agents
Context Management
NOTE: These strategies are all compaXble.  You can
ﬁrst oﬄoad knowledge to memory then compact the
context.  You can both use an event log to build the
context and truncate the observaXons.  Real systems
are combinaXons of many or all of these strategies.

CS329Z: Engineering AI Agents
Recap

CS329Z: Engineering AI Agents
Context Management Taxonomy
Image Credit: h4ps:/ /www.langchain.com/blog/context-engineering-for-agents

CS329Z: Engineering AI Agents
Context Management Taxonomy
Image Credit: h4ps:/ /www.langchain.com/blog/context-engineering-for-agents
This Wednesday Next Monday

CS329Z: Engineering AI Agents Image Credit: h4ps:/ /www.anthropic.com/engineering/building-eﬀecNve-agents
Recap
•Event Logs, Memory, CompacNon,
ObservaNon Masking, and Context IsolaNon
make up a few key design pa4erns for
context management.
•Real systems combine these pa4erns
together to manage the context.
•Context engineering is driven by two core
principles: keep the context focused and
preserve con4nuity.

CS329Z: Engineering AI Agents
Case Study: Pi
Workﬂows vs AgentsWorkﬂow Designs Reasoning Designs Context Designs Case Study

CS329Z: Engineering AI Agents
Pi Minimalist Agent Harness

CS329Z: Engineering AI Agents
Pi Design Philosophy
“Pi is a minimal agent harness. Adapt Pi to your workﬂows, not the other way around.”
Pi is an extremely basic harness and people build tons of extensions on top to add all
the features of other mainstream harnesses.
Things Pi is lacking:
•No Sub-Agents
•No Permission Checks
•No Plan Mode
•No agent to-do lists
•No bash in the background

CS329Z: Engineering AI Agents
Pi T ools
•Only read, bash, edit,
and write are enabled
by default.
•Minimal tool bloat.
•All other tools are
subsets of bash.
Image Credit: h4ps:/ /pi.dev/docs/latest/cli#tools

CS329Z: Engineering AI Agents
Pi Agent Loop
Pi has a ReAct style loop of reasoning before acNng on JSON tool calls.
Context is built as a tree, and you can return to a prior branch to conNnue a
diﬀerent thread of the conversaNon.

CS329Z: Engineering AI Agents
Pi Context Management
Image Credit: h4ps:/ /pi.dev/docs/latest/compacNon
1. Event Log to LLM Input Conversion
2. Progressive Disclosure through Skill Files
3. CompacXon

CS329Z: Engineering AI Agents
Pi Safety
Pi runs at the same permissions as the process, and
has no popups to ask for permission, so consider it
always on auto-mode with no protecXons.

CS329Z: Engineering AI Agents
Recap
•Pi is designed to be a minimalist harness.
•The community has built several extensions.
•The default tools are bash, read, write, and
edit.
•Pi is a ReAct style agent.
•Context is managed through event logs,
progressive disclosure, and compacNon.
•Pi has no safeguards built in.

CS329Z: Engineering AI Agents
Summary
Workﬂows vs AgentsWorkﬂow Designs Reasoning Designs Context Designs Case Study

CS329Z: Engineering AI Agents
Summary
•Review: Workﬂows vs Agents
•Workﬂow Design PaTerns
•Agent Design PaTerns: Reasoning/AcXng
•Agent Design PaTerns: Context
•Case Study: Pi

CS329Z: Engineering AI Agents
Remember to come to class Wednesday
where we will talk about Memory!
