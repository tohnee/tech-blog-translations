---
title: "Agent Memory Architectures"
source: https://web.stanford.edu/class/cs329z/slides/lecture07.pdf
date: 2026-10-14
pages: 103
crawled: 2026-12-10
---

# Agent Memory Architectures

> PDF 讲义文本抽取：[lecture07.pdf](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf) · Stanford CS329Z

Agent Memory Architectures
Diyi Yang, Michael Ryan, John Yang
CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
Announcements
•Laude Ins+tute provided everyone with $200 more Amazon credits
through partnership with AWS!
•Details on obtaining this will be sent out soon.
•HW1 due on October 30th (2 weeks and 2 days!)

CS329Z: Engineering AI Agents
…
Image Credit: https://andonlabs.com/blog/ai-bosses-2

CS329Z: Engineering AI Agents Image Credit: https://x.com/summeryue0/status/2025774069124399363
“Check this inbox too and suggest what you would
archive or delete, don’t acDon unDl I tell you to.”

CS329Z: Engineering AI Agents
Memory is essenDal for long-
running, mulD-session agents.
To d ay we  w i l l  i nt ro d u ce  types of
agent memory and a few concrete
agent memory architectures.

CS329Z: Engineering AI Agents
Learning Objec3ves
•Recognize the importance of memory in mul+-session/user-facing
agent systems.
•Diﬀeren<ate architectures for agent memory based on their design
paMerns.
•Iden<fy ongoing challenges with agent memory.

CS329Z: Engineering AI Agents
Lecture Overview
•Mo+va+ng Agent Memory (5 minutes)
•Review: Types of Agent Memory (10 minutes)
•Agent Memory Architectures (35 minutes)
•Evalua+ng Agent Memory (15 minutes)
•Challenges and Open Problems (10 minutes)

CS329Z: Engineering AI Agents
MoDvaDng Agent Memory
Mo+va+on Memory Types Architectures Evalua+on Challenges

CS329Z: Engineering AI Agents
Problems without memory
•Loss of procedure: Every +me you
need to teach the agent the task again.
•Loss of knowledge: Important facts,
rules, and preferences can be lost
between sessions.
•Loss of progress: As sessions grow
longer the agent can forget what it did,
earlier goals, earlier instruc+ons, etc.

CS329Z: Engineering AI Agents
Beneﬁts of Agent Memory
•Personaliza<on: Agents can learn your
personal preferences.
•Learning from Experience: Agents can
learn skills in one session and apply
them later.
•Statefulness: You can con+nue where
you leX oﬀ in new conversa+ons (e.g.
“Open up the proposal we were
working on again”)

CS329Z: Engineering AI Agents
Personaliza3on: Example [Jiang et al., 2025]
Image Credit: https://arxiv.org/pdf/2504.14225v2#page=2

CS329Z: Engineering AI Agents
Learning from experience: Example [Wang et al., 2024]
Image Credit: https://arxiv.org/pdf/2409.07429

CS329Z: Engineering AI Agents
Statefulness: Example [Du et al., 2025]
Image Credit: https://arxiv.org/pdf/2505.20231v2#page=1

CS329Z: Engineering AI Agents
Types of Agent Memory
Mo+va+on Memory Types Architectures Evalua+on Challenges

CS329Z: Engineering AI Agents
Cogni+ve Architectures for
Language Agents (CoALA)
[Sumers et al., 2024]

CS329Z: Engineering AI Agents
CoALA [Sumers et al., 2024]
Image Credit: https://arxiv.org/pdf/2309.02427

CS329Z: Engineering AI Agents
Working Memory
Image Credit: https://www.anthropic.com/engineering/building-eﬀective-agents
•Typically the Context Window.
•What the agent currently sees
and is reasoning over
•Includes observa+ons, goals, user
input, and internal reasoning.

CS329Z: Engineering AI Agents
Episodic Memory
Image Credit: https://arxiv.org/pdf/2304.03442
•Sequences of the agents past
behaviors (trajectories)
•In chatbots this is a store of all the
prior conversa+ons.
•Typically the raw logs of what
occurred.

CS329Z: Engineering AI Agents
Seman3c Memory
Image Credit: https://openai.com/index/memory-and-
new-controls-for-chatgpt/
•Stores facts about the world.
•Details about the user,
preferences, general knowledge,
etc. all fall under seman+c
memory.
•This is what people typically think
of for chatbot memory.

CS329Z: Engineering AI Agents Image Credit: https://platform.claude.com/cookbook/skills-
notebooks-01-skills-introduction
Procedural Memory
•The set of rules that can be
applied to the working memory to
determine the agents behavior.
•Essen+ally the skills of the agent.
•The knowledge of HOW to
complete tasks.

CS329Z: Engineering AI Agents
Parametric vs Context Memory
Parametric Context
•Built into the model weights
•Seman<c: Pre-trained knowledge
•Procedural: Instruc+on following
•Episodic: Not Applicable
•Can be ﬁne-tuned to add more
knowledge or skills.
•Added to the model context
•Seman<c: Retrieved Facts
•Procedural: Retrieved Skills
•Episodic: Retrieved conversa+ons
•Managed by the context manager
to pull the appropriate memories.

CS329Z: Engineering AI Agents
Recap
Table Credit: CS329Z Lecture 1

CS329Z: Engineering AI Agents
Agent Memory Architectures
Mo+va+on Memory Types Architectures Evalua+on Challenges

CS329Z: Engineering AI Agents
Key Ques3ons: What, When, and How?
•What will get stored to/retrieved from memory?
•When will we trigger the memory storage/retrieval?
•How will we store memories/retrieve from memory?
•Facts (speciﬁc and general), Procedures, Conversa+on Progression, …
•Agent tools (on-demand), background workers, event-driven, …
•Filesystem, databases (retrieval), knowledge graphs, …

CS329Z: Engineering AI Agents
How: Three Systems for Memory
•Underlying memory we need some way to get/store informa+on to
your disk.
•Three most common approaches are: Filesystem, Database, and
Knowledge Graphs.

CS329Z: Engineering AI Agents
Memory Systems: Filesystem
Image Credit: https://www.langchain.com/blog/
how-we-built-agent-builders-memory-system
•Every memory is a ﬁle.
•Can let the agent
manage it’s memories.
•Adds hierarchy by
default.
•Grep, ls, and other
bash commands are
the memory tools.

CS329Z: Engineering AI Agents
Memory System: Database
•Can build a vector database and
retrieve memories from it.
•Also common to use an SQLite
database if you want to search over
metadata.
•For exact term lookup you can use
BM25.
•Recall our RAG lecture!

CS329Z: Engineering AI Agents
Memory System: Knowledge Graph [Rasmussen et al.,  2025]
Image Credit: https://blog.dailydoseofds.com/p/
hands-on-build-an-ai-agent-with-human
Image Credit: https://www.getzep.com/
Zep

CS329Z: Engineering AI Agents
PaQern Overview
•Learning Procedures from Experience: Recall past successful
trajectories.
•Tiered Memory Hierarchy: Organize long-term and short-term
memory.
•Reﬂec<ve Memory Consolida<on: Reﬂect on the memories before
storing them.
•Memory Maintenance: Clean up and remove/update old memories.

CS329Z: Engineering AI Agents
PaMern 1: Learning Procedures
from Experience

CS329Z: Engineering AI Agents
Voyager [Wang et al., 2023]
Image Credit: https://arxiv.org/pdf/2305.16291

CS329Z: Engineering AI Agents
Voyager Skill Library
Image Credit: https://arxiv.org/pdf/2305.16291

CS329Z: Engineering AI Agents
Voyager Skill Library
Image Credit: https://arxiv.org/pdf/2305.16291
The Skill Library enables Voyager to craO diamond tools in 102 prompt iteraDons
Without the skill library this was never achieved.

CS329Z: Engineering AI Agents
Voyager Skill Library
Image Credit: https://arxiv.org/pdf/2305.16291

CS329Z: Engineering AI Agents
Agent Workﬂow Memory (AWM) [Wang et al., 2024]
Image Credit: https://arxiv.org/pdf/2409.07429

CS329Z: Engineering AI Agents
AWM Inducing the “Workﬂows”
Image Credit: https://arxiv.org/pdf/2409.07429

CS329Z: Engineering AI Agents
AWM “Workﬂows”
Image Credit: https://arxiv.org/pdf/2409.07429
These are included in the system prompt as context when solving the task.

CS329Z: Engineering AI Agents
AWM Results
Image Credit: https://arxiv.org/pdf/2409.07429

CS329Z: Engineering AI Agents
Skill Files
Image Credit: https://platform.claude.com/cookbook/skills-
notebooks-01-skills-introduction

CS329Z: Engineering AI Agents
Skill Files
Image Credit: https://platform.claude.com/docs/en/agents-
and-tools/agent-skills/overview

CS329Z: Engineering AI Agents
Limita3on
•These procedural memory stores are
not robust to dynamic environments.
[Cao et al., 2026]
•Skill ﬁles are the common solu+on for
generalist user-facing agents (can
also be updated).
???

CS329Z: Engineering AI Agents
PaMern 2: Tiered Memory
Hierarchy

CS329Z: Engineering AI Agents
MemGPT [Packer et al., 2024]
Image Credit: https://arxiv.org/pdf/2310.08560
Key Insight: Give the LLM tools to manage its own memory

CS329Z: Engineering AI Agents
MemGPT [Packer et al., 2024]
Image Credit: https://arxiv.org/pdf/2310.08560
Key Insight: Give the LLM tools to manage its own memory
Vector Database String/Date Lookup
Messages are FIFO

CS329Z: Engineering AI Agents
Memory Func3ons: Write/Replace
Image Credit: https://arxiv.org/pdf/2310.08560
Working Context Write Working Context Replace
Similar tools for archival memory, but not for recall memory.

CS329Z: Engineering AI Agents
Memory Func3ons: Search
Image Credit: https://arxiv.org/pdf/2310.08560
Recall Storage Archival Storage
No need to search working memory since it is in context.

CS329Z: Engineering AI Agents
MemGPT Results
Slide Credit: CS224N

CS329Z: Engineering AI Agents Image Credit: https://arxiv.org/pdf/2506.06326
MemoryOS [Kang et al., 2025]

CS329Z: Engineering AI Agents Image Credit: https://arxiv.org/pdf/2506.06326
MemoryOS [Kang et al., 2025]
Short T erm
Memory
Medium T erm
Memory
Long T erm
Persona Memory

CS329Z: Engineering AI Agents
PaMern 3: Reﬂec+ve Memory
Consolida+on

CS329Z: Engineering AI Agents
Refresher: Reﬂexion [Shinn et al., 2023]
Image Credit: https://arxiv.org/pdf/2303.11366

CS329Z: Engineering AI Agents
Refresher: Importance of Reﬂec3ng
Image Credit: https://arxiv.org/pdf/2303.11366

CS329Z: Engineering AI Agents
Genera3ve Agents [Park et al., 2023]
Image Credit: https://arxiv.org/pdf/2304.03442

CS329Z: Engineering AI Agents
Genera3ve Agents [Park et al., 2023]
Image Credit: https://arxiv.org/pdf/2304.03442

CS329Z: Engineering AI Agents
Genera3ve Agents [Park et al., 2023]
Image Credit: https://arxiv.org/pdf/2304.03442

CS329Z: Engineering AI Agents
Genera3ve Agents [Park et al., 2023]
Image Credit: https://arxiv.org/pdf/2304.03442

CS329Z: Engineering AI Agents
PaMern 4: Memory Maintenance

CS329Z: Engineering AI Agents
Sleep Time Compute [Lin et al., 2025]
Image Credit: https://arxiv.org/pdf/2504.13171

CS329Z: Engineering AI Agents
Sleep Time Compute [Lin et al., 2025]
Image Credit: https://www.letta.com/blog/sleep-time-compute/

CS329Z: Engineering AI Agents
Sleep Time Compute [Lin et al., 2025]
Image Credit: https://arxiv.org/pdf/2504.13171

CS329Z: Engineering AI Agents
A-Mem: Agen<c Memory for LLM Agents [Xu et al., 2025]
Image Credit: https://arxiv.org/pdf/2502.12110
Key Idea: Build an Agent just for Memory Management

CS329Z: Engineering AI Agents
A-Mem: Agen<c Memory for LLM Agents [Xu et al., 2025]
Image Credit: https://arxiv.org/pdf/2502.12110

CS329Z: Engineering AI Agents
Mem0 [Chhikara et al., 2025]
Image Credit: https://arxiv.org/pdf/2504.19413

CS329Z: Engineering AI Agents
Mem0 [Chhikara et al., 2025]
Image Credit: https://arxiv.org/pdf/2504.19413
A background memory workﬂow detects conﬂicts and automaDcally updates memories.
Four memory acDons to resolve: ADD, UPDATE, DELETE, and NOOP

CS329Z: Engineering AI Agents
Recap

CS329Z: Engineering AI Agents
Recap

CS329Z: Engineering AI Agents
EvaluaDng Agent Memory
Mo+va+on Memory Types Architectures Evalua+on Challenges

CS329Z: Engineering AI Agents
Desiderata
•Realis<c: Both the memory source (haystack) and the
queries should reﬂect real scenarios.
•Long-Context: No need to benchmark memory on
short conversa+ons.
•Challenging: If the benchmark is too easy it won’t
dis+nguish failures of systems.
•Veriﬁable: We should know when the system
succeeds or fails at the task.

CS329Z: Engineering AI Agents
Overview
•LoCoMo: Mul+-task benchmark over many long simulated
conversa+ons with agents role-playing as users.
•PersonaMem: Personal preference based mul+ple choice over many
simulated user conversa+ons with evolving preferences.
•LongMemEval-v2: Web agent trajectory detail recall with diverse
human-wriMen queries.
•MemoryArena: Mul+-task veriﬁable comple+on benchmark with
progressively building subtasks.

CS329Z: Engineering AI Agents
LoCoMo [Maharana et al., 2024]
EvaluaDng Very Long-T erm ConversaDonal Memory of LLM Agents

CS329Z: Engineering AI Agents
LoCoMo [Maharana et al., 2024]
Image Credit: https://aclanthology.org/2024.acl-long.747.pdf

CS329Z: Engineering AI Agents
Construc3ng LoCoMo
Image Credit: https://aclanthology.org/2024.acl-long.747.pdf
Uses the “GeneraDve
Agents” Architecture.

CS329Z: Engineering AI Agents
LoCoMo RAG Results
Image Credit: https://aclanthology.org/2024.acl-long.747.pdf
Even when models get the right memories they can’t always use them.

CS329Z: Engineering AI Agents
LoCoMo Proper3es
•Realis<c: Simulated Conversa+ons between users is not exactly what
we care about agents retrieving from.
•Long-Context: 16.6k tokens per conversa+on
•Challenging: Mul+-task, adversarial
•Veriﬁable: Ques+on Answering has ground truth
🟨
🟨
✅
✅
People have mulDple conversaDons and their preferences change over Dme
We can simulate conversaDons with assistant agent instead of between users
➡

CS329Z: Engineering AI Agents
PersonaMem [Jiang et al., 2025]

CS329Z: Engineering AI Agents
PersonaMem [Jiang et al., 2025]
Image Credit: https://arxiv.org/pdf/2504.14225

CS329Z: Engineering AI Agents
PersonaMem [Jiang et al., 2025]
Image Credit: https://arxiv.org/pdf/2504.14225

CS329Z: Engineering AI Agents
PersonaMem [Jiang et al., 2025]

CS329Z: Engineering AI Agents
PersonaMem [Jiang et al., 2025]
Image Credit: https://arxiv.org/pdf/2504.14225
Memory/RAG are essenDal, and Mem0 helps with preference evoluDon/recent preferences

CS329Z: Engineering AI Agents
PersonaMem Proper3es
•Realis<c: Simulated Conversa+ons between user and agents is beMer
but mul+ple choice ques+ons are not a realis+c representa+on of
how agents will need to use the informa+on.
•Long-Context: Up to almost 1M tokens in a conversa+on
•Challenging: Mul+ple choice with distractors
•Veriﬁable: Mul+ple choice has ground truth
🟨
🟨
✅
✅
What if we could have memory over agent trajectories
rather than just conversaDons?
 ➡

CS329Z: Engineering AI Agents
LongMemEval-v2 [Wu et al., 2026]

CS329Z: Engineering AI Agents
LongMemEval-v2 [Wu et al., 2026]
Image Credit: https://arxiv.org/pdf/2605.12493

CS329Z: Engineering AI Agents
LongMemEval-v2 [Wu et al., 2026]
Image Credit: https://arxiv.org/pdf/2605.12493

CS329Z: Engineering AI Agents
LongMemEval-v2 Construc3on
Image Credit: https://arxiv.org/pdf/2605.12493
•Obtain rollouts on four WebArena
environments with Codex (GPT-5.2 and
GPT-5-mini).
•Manually curate ques+ons spanning 5
categories.
•Ensure only a few trajectories could
answer the ques+on.
•Generate a haystack (100-500 trajectories
that don’t answer the ques+on)

CS329Z: Engineering AI Agents
LongMemEval-v2 Results
Image Credit: https://arxiv.org/pdf/2605.12493
Filesystem based memory with GPT-5.4-miniRetrieval based memory with Qwen3.5 9B
Filesystem memory outperforms retrieval here, although beder model advantage

CS329Z: Engineering AI Agents
LongMemEval-v2 Proper3es
•Realis<c: Agent trajectories is even more realis+c for agents, but s+ll
asking mul+ple choice ques+ons about old observa+ons
•Long-Context: Hundreds of millions of tokens in trajectories
•Challenging: Only few trajectories in a huge haystack has the answer
•Veriﬁable: Mul+ple choice has ground truth
🟨
✅
✅
Can we test agents on solving realisDc/diverse problems
rather than mulDple choice?
 ➡
✅

CS329Z: Engineering AI Agents
MemoryArena [He et al., 2026]

CS329Z: Engineering AI Agents
MemoryArena [He et al., 2026]
Image Credit: https://arxiv.org/pdf/2602.16313

CS329Z: Engineering AI Agents
MemoryArena [He et al., 2026]
Image Credit: https://arxiv.org/pdf/2602.16313

CS329Z: Engineering AI Agents
MemoryArena [He et al., 2026]
Image Credit: https://arxiv.org/pdf/2602.16313

CS329Z: Engineering AI Agents
MemoryArena [He et al., 2026]
Image Credit: https://arxiv.org/pdf/2602.16313
Memory controllers
were *weakest*
method here.
Lots of headroom!
Since this is a real and
complex task, failure
cannot enDrely be
adributed to memory.

CS329Z: Engineering AI Agents
MemoryArena Proper3es
•Realis<c: Four dis+nct, realis+c evalua+on environments.
•Long-Context: Hundreds of thousands of tokens in trajectories.
•Challenging: Solving real tasks with many building constraints.
•Veriﬁable: The constraints on the solu+ons are veriﬁable.
✅
✅
✅
✅

CS329Z: Engineering AI Agents
Recap

CS329Z: Engineering AI Agents
RecapGood agent memory evals should be realis<c, long-context, challenging and veriﬁable.
Image Credit: https://arxiv.org/pdf/2605.12493
These are all popular and preMy good examples!

CS329Z: Engineering AI Agents
Challenges and Open Problems
Mo+va+on Memory Types Architectures Evalua+on Challenges

CS329Z: Engineering AI Agents
Challenges and Open Problems
•Choosing what to remember and to forget: Future relevance is
unknown when the memory is created.
•Trust, Privacy, and User Control: Memory is an aMack vector for
agents.  Also user memories have important privacy implica+ons.
•Using Memory Correctly: Many instances of over-personaliza+on due
to misused memories.

CS329Z: Engineering AI Agents
Choosing what to remember and what to forget
•Future relevance is unknown
when a memory is created.
•Keeping everything increases
retrieval, context, and
maintenance costs.
•Forgeqng can remove useful
evidence or unresolved
commitments.
[Ma et al., 2026]
Memory or joke???  Which aspect to remember?

CS329Z: Engineering AI Agents
Trust, Privacy, and User Control [Chen et al., 2024]
Possible to trigger
model to act on
poisoned procedural
memories to take
dangerous behaviors.
Image Credit: https://arxiv.org/pdf/2407.12784

CS329Z: Engineering AI Agents
Trust, Privacy, and User Control [Shao et al., 2025]
Agents interact with the
world without fully
understanding what you
wish to keep private.
Doing so with memory
can expose personal
details.
Image Credit: https://arxiv.org/pdf/2409.00138

CS329Z: Engineering AI Agents
Using Memory Correctly [Hu et al., 2026]
•LLMs are some+mes over-eager
to use what is in their context.
•This can be resolved with either
beMer retrieval or beMer
training LLMs to ignore
unimportant context, but
neither is fully solved.
•Some users like personaliza+on
more than others.
Image Credit: https://arxiv.org/pdf/2601.13722v2#page=33

CS329Z: Engineering AI Agents
Summary
Mo+va+on Memory Types Architectures Evalua+on Challenges

CS329Z: Engineering AI Agents
Summary
•Mo+va+ng Agent Memory
•Types of Agent Memory
•Agent Memory Architectures
•Evalua+ng Agent Memory
•Challenges and Open Problems

CS329Z: Engineering AI Agents
See you Monday for Mul<-Agent
Systems!
