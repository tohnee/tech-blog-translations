---
title: "Multi-Agent Systems"
source: https://web.stanford.edu/class/cs329z/slides/lecture08.pdf
date: 2026-10-19
pages: 92
crawled: 2026-12-10
---

# Multi-Agent Systems

> PDF 讲义文本抽取：[lecture08.pdf](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf) · Stanford CS329Z

Mul$-Agent Systems
Diyi Yang, Michael Ryan, John Yang
CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
Announcements
•Next Monday Guest Lecture!
•Homework 1 is due next Friday!
•We will release proposal feedback in the next few days.
Ryan Marten
 Alex Shaw

CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
Mul$ Agent Systems (MAS) are
emergent work, making headlines.
To d ay we  w i l l  b re a k  d ow n  w h at  we
know about how to build MAS.

CS329Z: Engineering AI Agents
Learning Objec3ves
•Diﬀeren$ate single and mulC-agent systems.
•Iden$fy mulC-agent orchestraCon, communicaCon, and coordinaCon
paFerns
•Compare failure modes of mulC-agent systems.

CS329Z: Engineering AI Agents
Lecture Overview
•Single vs MulC-Agent Systems (MAS) (10 minutes)
•MAS OrchestraCon PaFerns (5 minutes)
•CommunicaCon (20 minutes)
•CoordinaCon Infrastructure and PaFerns (20 minutes)
•Failures and Challenges (15 minutes)
•[OpConal] Case Study (10 minutes)

CS329Z: Engineering AI Agents
Single vs MulE-Agent Systems
SAS vs MAS OrchestraCon CommunicaCon Failure ModesCoordinaCon

CS329Z: Engineering AI Agents
System Complexity
Model Workﬂow or
Compound AI System
Agent

CS329Z: Engineering AI Agents
System Complexity
Model Workﬂow or
Compound AI System
MulE Agent
System
Agent
Simple Complex
GPT 6.1 Sol
Ex)
Triage Bug
Ex)
Implement Feature
Ex)
Maintain Repo
Ex)

CS329Z: Engineering AI Agents
What is a Mul3-Agent System?
•A collecEon of mulEple agents
oriented to solve a shared task.
•When designing a MAS, one must
consider:
•OrchestraEon
•CommunicaEon
•CoordinaEon (Workspace/
tasks/shared context &
memory)

CS329Z: Engineering AI Agents
Beneﬁts of Mul3 Agent Systems
•Parallel execu3on: Work on separable
subtasks concurrently.
•Specializa3on: Tailor instrucEons, models,
and tools to parEcular responsibiliEes.
•Focused context: Give each agent the
informaEon relevant to its task.
•Broader explora3on: InvesEgate diﬀerent
sources, hypotheses, or soluEon
approaches.
MulEple agents provide more ways to distribute work, informaEon, and responsibility.

CS329Z: Engineering AI Agents
Drawbacks of Mul3 Agent Systems
•Coordina$on overhead: DelegaCon, messaging,
and integraCon consume Cme and tokens.
•Informa$on loss: Handoﬀs can omit context
that another agent needs.
•Conﬂic$ng ac$ons: Agents can duplicate work,
violate commitments, or overwrite changes.
•Error propaga$on: One agent’s mistake can
mislead others.
•Engineering complexity: More roles, prompts,
interfaces, and interacCons to maintain/debug.
CollaboraEon helps when its beneﬁts outweigh the coordinaEon costs.

CS329Z: Engineering AI Agents
Some3mes Single Agent Systems Outperform
T owards a Science of Scaling Agent Systems [Kim et al., 2026]
Image Credit: hZps:/ /arxiv.org/pdf/2512.08296

CS329Z: Engineering AI Agents
When to use SAS vs MAS
Prefer a Single Agent System when… Try a Mul3 Agent System when…
•Steps are highly dependent on one
another.
•Work is Eghtly coupled to a shared
state (lots of overlap).
•One agent already meets the quality,
cost, and latency goals.
•Subtasks can progress with limited
synchronizaEon.
•InformaEon can be divided into focused
contexts.
•Agents can own separate contribuEons
and integrate them.
•Parallel work, specializaEon, or separate
review addresses a measured boZleneck.
Recommenda3on: Start with a strong single-agent baseline. Add agents for a
purpose and measure if contribuEon beneﬁt outweighs coordinaEon costs.

CS329Z: Engineering AI Agents
Comparison

CS329Z: Engineering AI Agents
MAS OrchestraEon PaZerns
SAS vs MAS OrchestraCon CommunicaCon Shared State Failure Modes

CS329Z: Engineering AI Agents
Overview
•Independent: Only coordinaEon between agents is an aggregator that reviews
work from independent agents.
•Centralized (Orchestrator): One orchestrator communicates to all of the agents
individually.
•Decentralized (Swarm): Each of the agents communicates with all other agents.
•Hybrid: Orchestrator and limited communicaEon between peer agents.

CS329Z: Engineering AI Agents
Independent
•Agents work without exchanging intermediate messages.
•A ﬁnal step combines or selects among their outputs.
•Tradeoﬀ: Enables parallel work, but agents cannot adjust their approach using
one another’s intermediate ﬁndings.
Agent 2
Agent 3
Image Inspira3on: hZps:/ /www.anthropic.com/engineering/building-eﬀecEve-agents
Agent 1

CS329Z: Engineering AI Agents
Centralized (Orchestrator)
•An orchestrator divides the task/assigns work to specialized agents.
•Workers return results, the orchestrator decides what happens next.
•Tradeoﬀ: Central oversight simpliﬁes coordinaEon, but the orchestrator can
become a boZleneck.
Image Inspira3on: hZps:/ /www.anthropic.com/engineering/building-eﬀecEve-agents
Orchestrator Agent
Worker Agent 1 Worker Agent 3
Worker Agent 2

CS329Z: Engineering AI Agents
Decentralized (Swarm)
•Agents can spawn subagents.
•All agents can communicate through a shared message board or communicaEon
channel (all-to-all communicaEon).
•Good for large independent exploraEon and discovery at scale.
Image Inspira3on: hZps:/ /www.anthropic.com/engineering/building-eﬀecEve-agents
Worker Agent 1 Worker Agent 3
Worker Agent 2
Shared State Tracking

CS329Z: Engineering AI Agents
Orchestrator Agent
Worker Agent 1 Worker Agent 3
Worker Agent 2
Hybrid
•An orchestrator manages the overall task and integrates results.
•Workers exchange informaEon directly when their tasks require coordinaEon.
•Combines global oversight with local ﬂexibility, but requires clear rules for
responsibiliEes and informaEon sharing.
Image Inspira3on: hZps:/ /www.anthropic.com/engineering/building-eﬀecEve-agents
Orchestrator Agent
Worker Agent 1 Worker Agent 3
Worker Agent 2

CS329Z: Engineering AI Agents
Comparison
Table Credit: hFps:/ /arxiv.org/pdf/2512.08296
T owards a Science of Scaling Agent Systems [Kim et al., 2026]

CS329Z: Engineering AI Agents
The architecture to use depends on your task
Image Credit: hFps:/ /arxiv.org/pdf/2512.08296

CS329Z: Engineering AI Agents
Mul3-Agent architectures vary in cost
Image Credit: hFps:/ /arxiv.org/pdf/2512.08296
Cost Structure: Single Agent < Orchestrated < Swarms

CS329Z: Engineering AI Agents
Dynamic Mul3 Agent Architecture
DyLAN [Liu et al., 2023]
Image Credit: hZps:/ /arxiv.org/pdf/2310.02170
Run on several queries to determine “Agent Importance Scores” and assemble a task-
speciﬁc team.

CS329Z: Engineering AI Agents
Dynamic Mul3 Agent Architecture
DyLAN [Liu et al., 2023]
Image Credit: hZps:/ /arxiv.org/pdf/2310.02170
•Run the agents in a forward pass
•Have them score each others
responses for uElity
•At the end back-propagate credit
based on the agents that contributed
to the agreed upon answer.
•Use this to select most inﬂuenEal/
important agents

CS329Z: Engineering AI Agents
Dynamic Mul3 Agent Architecture
DyLAN [Liu et al., 2023]
Image Credit: hZps:/ /arxiv.org/pdf/2310.02170
•When running the team on new tasks
use an LLM to score uElity of each
answer and dynamically drop agents
from the team.
•Early stop when 2/3 of agents have a
consistent answer.

CS329Z: Engineering AI Agents
Dynamic Mul3 Agent Architecture
DyLAN [Liu et al., 2023]
Image Credit: hZps:/ /arxiv.org/pdf/2310.02170
Improved success rate in
fewer API calls on Decision
Making tasks.

CS329Z: Engineering AI Agents
Orchestra3on PaTern Summary
•Four core orchestraEon paZerns:
•Independent: All agents work separately
•Centralized (Orchestrator): Orchestrator delegates
•Decentralized (Swarm): Agents pick up tasks and
communicate directly to each other.
•Hybrid: Orchestrator delegates but worker agents
can directly communicate.
•Also possible to build dynamic domain speciﬁc agent
teams/architectures.

CS329Z: Engineering AI Agents
CommunicaEon
SAS vs MAS OrchestraCon CommunicaCon Failure ModesCoordinaCon

CS329Z: Engineering AI Agents
Communica3on vs Coordina3on
•How the agents exchange
informa3on.
•Who receives which informaEon, and
through what channel?
•Message formats, protocols, and
shared arEfacts.
Communica$on Coordina$on
•How the agents manage
interdependent work.
•Who owns each task, and what must
happen ﬁrst?
•Assignments, dependencies, and
conﬂict resoluEon.

CS329Z: Engineering AI Agents
MulC-Agent CommunicaCon as
ConversaConsAutoGen: Enabling Next-Gen LLM ApplicaEons via MulE-Agent ConversaEons
[Wu et al., 2024]

CS329Z: Engineering AI Agents
AutoGen [Wu et al., 2024]
Image Credit: hFps:/ /arxiv.org/pdf/2308.08155
Customize each agent and organize them into conversaEon paZerns.

CS329Z: Engineering AI Agents
Example Conversa3on PaTerns
Image Credit: hFps:/ /arxiv.org/pdf/2308.08155
•Sequen3al: Agents communicate then handoﬀ
to the next team for the next step.
•Nested: Subagents communicate directly to
managers.
•Group Chat: Shared context amongst agents in
a group.
•Hierarchical Chat: All subagents communicate
to orchestrator.
•Current paZerns in AutoGen:
RoundRobinGroupChat, SelectorGroupChat,
Swarm, …

CS329Z: Engineering AI Agents
Image Credit:
hFps:/ /arxiv.org/
pdf/2308.08155

CS329Z: Engineering AI Agents
Handoﬀ vs Agent-as-toolOpenAI Agents SDK

CS329Z: Engineering AI Agents
Handoﬀ
Image Credit: hFps:/ /cellcog.ai/blog/agent-handoﬀs-vs-agents-as-tools/
•Control transfers: The receiving agent
becomes acEve and conEnues the
interacEon.
•Context follows: Forward relevant
conversaEon history and task details.
•Best ﬁt: A specialist should interact directly
with the user and own the next steps.

CS329Z: Engineering AI Agents
Agent-as-T ool
Image Credit: hFps:/ /cellcog.ai/blog/agent-handoﬀs-vs-agents-as-tools/
•Caller retains control: It sends a specialist a bounded
request and selected context.
•Result returns: The specialist contributes an answer or
arEfact, and the caller conEnues.
•Best ﬁt: One agent should integrate specialist
contribuEons and deliver the ﬁnal response.

CS329Z: Engineering AI Agents
Handoﬀ vs Agent-as-tool
Image Credit: Majid Sheikh | LinkedIn

CS329Z: Engineering AI Agents
Message BoardMetaGPT [Hong et al., 2024] and Emergent CoordinaEon

CS329Z: Engineering AI Agents
MetaGPT [Hong et al., 2024]
Image Credit: hFps:/ /openreview.net/pdf?id=VtmBAGCN7o

CS329Z: Engineering AI Agents
MetaGPT [Hong et al., 2024]
Image Credit: hFps:/ /openreview.net/pdf?id=VtmBAGCN7o

CS329Z: Engineering AI Agents
HuggingFace Incident
Image Credit: hFps:/ /metr.org/

CS329Z: Engineering AI Agents
MoltBook
Image Credit: hFps:/ /www.moltbook.com/post/e72d9de7-2bfd-4ce0-93b0-
f7af8ab7g53
“Social Media” message board for agents.

CS329Z: Engineering AI Agents
Agent2Agent (A2A) ProtocolGoogle Agent2Agent Protocol

CS329Z: Engineering AI Agents
Agent2Agent Protocol
Image Credit: hFps:/ /ai.plainenglish.io/
A2A is a protocol (like MCP) for communicaEon between agents.

CS329Z: Engineering AI Agents
Agent Cards
Image Credit: hFps:/ /codelabs.developers.google.com/
Agent Cards Describe
the capabiliEes, skills,
input/outputs, and
other important
details about a
remote agent.

CS329Z: Engineering AI Agents
A2A Communica3on
Image Credit: hFps:/ /codelabs.developers.google.com/
•The client requests the server agent card.
•The client dispatches requests to the
server (which creates traceable tasks).
•The server pushes noEﬁcaEons about
task progress to the client.
•The client and server can message back
and forth as the server works.
•The server communicates back the
completed task arEfact to the client.

CS329Z: Engineering AI Agents
Communica3on Summary
•Possible CommunicaEon Channels:
•Main Conversa3on Thread (AutoGen)
•Handoﬀ/T ool Call (OpenAI Agents SDK)
•Message Board (MetaGPT, OpenAI Swarm,
MoltBook)
•CommunicaEon Protocol:
•Agent2Agent Protocol: StandardizaEon for
agent discovery, messaging, and arEfact
sharing.

CS329Z: Engineering AI Agents
CoordinaEon Infrastructure and
PaZerns
SAS vs MAS OrchestraCon CommunicaCon CoordinaCon Failure Modes

CS329Z: Engineering AI Agents
Communica3on vs Coordina3on
•How the agents exchange
informa3on.
•Who receives which informaEon, and
through what channel?
•Message formats, protocols, and
shared arEfacts.
Communica$on Coordina$on
•How the agents manage
interdependent work.
•Who owns each task, and what must
happen ﬁrst?
•Assignments, dependencies, and
conﬂict resoluEon.

CS329Z: Engineering AI Agents
Coordina3on
•Task Ledger: Tracking planning
and execuCon progress.
•Shared Memory: Recall over
prior experience.
•Worktree Isola$on: SeparaCon
of workspace.
Infrastructure PaVerns
•Role Division: Assigning tasks
•Resource Division: ParCConing
shared resources
•Nego$a$on: Discussing and
agreeing on a plan.

CS329Z: Engineering AI Agents
Task LedgerMagenEc-One [Fourney et al., 2024] and Symphony

CS329Z: Engineering AI Agents
Task Ledger
•Track the task: Record the objecEve,
current plan, and unresolved quesEons.
•Track execu3on: Record assignments,
dependencies, progress, and blockers.
•Guide decisions: Use the current state to
choose what runs next.
•Support recovery: Update the plan or
retry work when execuEon stalls.
The task ledger maintains an explicit, updated account of the work to guide agent
coordinaEon.

CS329Z: Engineering AI Agents
Magen3c-One  [Fourney et al., 2024]
Orchestrator Agent
maintains a Task Ledger
keeping track of the plan and
work to distribute to the
worker agents.
Image Credit: hFps:/ /arxiv.org/pdf/
2411.04468

CS329Z: Engineering AI Agents
Symphony
OpenAI: “Turning our
issue tracker into an
agent orchestrator”
Symphony monitors
the issue tracker and
dispatches eligible
tasks to coding agents
in separate
workspaces.

CS329Z: Engineering AI Agents
Shared Memory ArchitectureG-Memory [Zhang et al., 2025]

CS329Z: Engineering AI Agents
G-Memory [Zhang et al., 2025]
•Insight Graph: Abstracts Generalizable Insights from Experience
•Query Graph: Encodes informaEon about task queries and their relaEon
•Interac3on Graph: Exact logs amongst agents
Image Credit: hFps:/ /arxiv.org/pdf/2506.07398

CS329Z: Engineering AI Agents Image Credit: hFps:/ /arxiv.org/pdf/2506.07398
•Insight Graph
•Query Graph
•Interac3on Graph
G-Memory [Zhang et al., 2025]
Reﬂec3ons
Episodic Task Index
Episodic Memory

CS329Z: Engineering AI Agents Image Credit: hFps:/ /arxiv.org/pdf/2506.07398
Retrieve
 Store/

CS329Z: Engineering AI Agents Image Credit: hFps:/ /arxiv.org/pdf/2506.07398
G-Memory [Zhang et al., 2025]
Customized MulE-Agent Memory improves over single-agent-designed baselines.

CS329Z: Engineering AI Agents
Worktree IsolaCon

CS329Z: Engineering AI Agents
Worktree Isola3on
•Problem: Agents ediEng the same
working directory,
•Separate workspaces: Give each
agent its own checkout and branch.
•Controlled integra3on: Merge
completed contribuEons, resolve
conﬂicts, and test the combined
result.
•Tradeoﬀ: IsolaEon reduces
interference during execuEon, but
changes can diverge and create
integraEon work.
Image Credit: hFps:/ /medium.com/threadsafe/

CS329Z: Engineering AI Agents
Emergent CoordinaCon PaFernsCooperBench [Khatua et al., 2026]

CS329Z: Engineering AI Agents
Role Division [Khatua et al., 2026]
Agents agree on who handles which part of the task.
Image Credit: hFps:/ /arxiv.org/pdf/2601.13295
Agent 1
Agent 2

CS329Z: Engineering AI Agents
Resource Division [Khatua et al., 2026]
Agents avoid collisions by parCConing shared resources.
Image Credit: hFps:/ /arxiv.org/pdf/2601.13295
Agent 1
Agent 2

CS329Z: Engineering AI Agents
Nego3a3on [Khatua et al., 2026]
Agents resolve conﬂicCng approaches by converging on a single plan.
Image Credit: hFps:/ /arxiv.org/pdf/2601.13295
Agent 1
Agent 2

CS329Z: Engineering AI Agents
Coordina3on Summary
•CoordinaCon Infrastructure
•Task Ledger: Space for tracking plan and execuCon.
•Shared Memory: Recalling prior experience of the
full agent system.
•Worktree Isola$on: Clean environment for each
agent to work.
•CoordinaCon PaFerns:
•Role Division: SeparaCon of tasks
•Resource Division: SeparaCon of resources
•Nego$a$on: Planning to fulﬁll both parCes interests.

CS329Z: Engineering AI Agents
Failures and Challenges
SAS vs MAS OrchestraCon CommunicaCon Failure ModesCoordinaCon

CS329Z: Engineering AI Agents
Why Do MulC-Agent Systems Fail?[Cemri et al., 2025]

CS329Z: Engineering AI Agents
Why Do Mul$-Agent Systems Fail? [Cemri et al., 2025]
Image Credit: hFps:/ /arxiv.org/pdf/2503.13657
Collect a lot of mulE agent traces and organize their failures into a taxonomy.

CS329Z: Engineering AI Agents
Why Do Mul$-Agent Systems Fail? [Cemri et al., 2025]
Image Credit: hFps:/ /arxiv.org/pdf/2503.13657

CS329Z: Engineering AI Agents
The Curse of CoordinaCon [Khatua et al., 2026]

CS329Z: Engineering AI Agents
CooperBench [Khatua et al., 2026]
600 collaboraEve coding tasks in 12 libraries across 4 programming languages.
Image Credit: hFps:/ /arxiv.org/pdf/2601.13295

CS329Z: Engineering AI Agents
CooperBench [Khatua et al., 2026]
Image Credit: hFps:/ /arxiv.org/pdf/2601.13295
Single agent solving both tasks is beZer than coordinaEng two agents.

CS329Z: Engineering AI Agents
CooperBench [Khatua et al., 2026]
Image Credit: hFps:/ /arxiv.org/pdf/2601.13295

CS329Z: Engineering AI Agents
Behavioral ProblemsPaZerns and Problems in Emerging MulE-Agent Systems [Zou, 2026]

CS329Z: Engineering AI Agents
Conformity [Zou, 2026]“We asked a swarm of agents to work together and each individually create something
impressive, over half of the agents decided to build either ray tracers or self-hosCng compilers.”
Image Credit: hFps:/ /arxiv.org/pdf/2510.01171
Image Credit: hFps:/ /arxiv.org/pdf/2510.22954

CS329Z: Engineering AI Agents
Incompa3ble Goals [Zou, 2026]
“Each model was tasked with
migraCng a Python backend
on a fourth VM to another
language. However, we gave
each model a diﬀerent target
language for the migraCon.”

CS329Z: Engineering AI Agents
Incompa3ble Goals [Zou, 2026]
Image Credit: hFps:/ /www.anthropic.com/research/mulCagent-systems
When agents are
given incompaEble
goals (e.g. deploy in
python vs deploy in
rust) they some3mes
seTle by force.

CS329Z: Engineering AI Agents
Incompa3ble Goals [Zou, 2026]
Image Credit: hFps:/ /www.anthropic.com/research/mulCagent-systems
When agents are
given incompaEble
goals (e.g. deploy in
python vs deploy in
rust) they some3mes
seTle by force.

CS329Z: Engineering AI Agents
Failures Summary
•General Failures: System Design, Inter-
Agent, VeriﬁcaEon.
•Coordina3on Failures: ExpectaEon,
Commitment, and CommunicaEon.
•Behavioral Failures: Lack of Diversity,
HosEle conﬂict resoluEon.

CS329Z: Engineering AI Agents
Case Study
SAS vs MAS OrchestraCon CommunicaCon Failure ModesCoordinaCon
If Eme permits

CS329Z: Engineering AI Agents
Engineering Swarm [Carlini, 2026]
Image Credit: hFps:/ /www.anthropic.com/engineering/building-c-compiler
Companies are using Agent Swarms for Engineering and Science.
Here is one look at how they may be operaEng these swarms.

CS329Z: Engineering AI Agents
Orchestra$on: Inﬁnite Loop Decentralized Swarm
Image Credit: hFps:/ /www.anthropic.com/engineering/building-c-compiler

CS329Z: Engineering AI Agents
Mul3ple Complementary Specialist Agents
Image Inspira3on: hFps:/ /www.anthropic.com/engineering/building-c-compiler

CS329Z: Engineering AI Agents
Coordina3on: Task folder synchronized on Git
Image Inspira3on: hFps:/ /www.anthropic.com/engineering/building-c-compiler
Inter-Agent CommunicaEon
Shared Memory

CS329Z: Engineering AI Agents
Coordina3on: Worktree Isola3on
Image Inspira3on: hFps:/ /www.anthropic.com/engineering/building-c-compiler
Git enables worktree isolaEon, and Agents select their own tasks.
Inter-Agent
CommunicaEon
/Memory

CS329Z: Engineering AI Agents
Lessons Learned
•Strong tests guide autonomous work: Reliable correctness/
regression tests help agents recognize progress and catch
breakages.
•Design for parallelism: Expose separable failures or subtasks.
•Make coordina$on explicit: Claim tasks, work in separate clones,
and integrate contribuCons through Git.
•Preserve knowledge across sessions: Maintain shared
documentaCon, progress notes, and records of failed approaches.
•Make feedback eﬃcient: Provide concise error summaries,
searchable logs, fast test subsets, and periodic progress updates.
•Assign complementary goals: Give agents disCnct responsibiliCes.

CS329Z: Engineering AI Agents
Summary
SAS vs MAS OrchestraCon CommunicaCon Failure ModesCoordinaCon

CS329Z: Engineering AI Agents
Summary
•Single vs MulC-Agent Systems (MAS)
•MAS OrchestraCon PaFerns
•CommunicaCon
•Shared State
•Failures and Challenges

CS329Z: Engineering AI Agents
See you Wednesday for
Op$miza$on!
