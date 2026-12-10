---
title: "Systems for agents: routing, scheduling, prefix caching, and sandboxes"
source: https://cs2680.seas.harvard.edu/slides/14_agent_serving.pdf
date: 2026-12-02
pages: 59
crawled: 2026-12-10
---

# Systems for agents: routing, scheduling, prefix caching, and sandboxes

> PDF 讲义文本抽取：[14_agent_serving.pdf](https://cs2680.seas.harvard.edu/slides/14_agent_serving.pdf) · Harvard CS2680

Modern AI Systems: Agents
and System Optimizations
Juncheng Yang
Systems for Agents

2Harvard MaDSys   ·   course.agentic-system.org
Logistics: poster presentation
Session 1: Today after class
Session 2: Monday 10am-1pm
Besides showing and demonstrating your work, you need to
review 6 posters assigned to you
Differentiate the posters you review, we will scale your given
score to 80/100
Lunch will be provided

3Harvard MaDSys   ·   course.agentic-system.org
Plan for today
Quantization (cont.)
Systems and LLM Serving for Agents
Routing and load balancing
Scheduling and orchestration
Prefix cache
Sandbox
Semester review of what you have learned

4Harvard MaDSys   ·   course.agentic-system.org
Agents break chat-serving assumptions
LLM engines were built for independent chat requests. Agent traffic differs in four ways.
Agent traffic Chat serving assumes Agents instead
1  Long, repeated context Short prompts, mostly new Resend a growing history
2  Bursty arrivals Steady, even arrivals Bursts, then long tool pauses
3  Dependent calls Each request stands alone Wait on earlier outputs
4  Work outside the GPU All work runs in the model Tools hold state in sandboxes

5Harvard MaDSys   ·   course.agentic-system.org
Agent serving: four decisions on every turn
Every agent turn crosses four serving layers; each is one section of this class, and fairness spans all four.
One agent turn
Agent
issues an
LLM call
1
Routing
Which engine
serves this call?
2
Scheduling
Which call runs
next?
3
Prefix cache
Which KV cache
stays in GPU?
4
Sandbox
Where does the
tool run?
Tool result returns; the next turn starts again at 1

6Harvard MaDSys   ·   course.agentic-system.org
Routing: a session's cache is on one replica
Request serving
Request
Replica 1
busy
Replica 2
idle
Replica 3
half load
least loaded
Requests are interchangeable: send each one to
the least-loaded replica.
Agent serving
Session
turn 5, 40K
tokens
Replica 1
idle, no cache
Replica 2
holds context, busy
Replica 3
half load, no cache
reuse, wait
recompute
A returning session's context sits on one replica: go
there and wait, or go elsewhere and recompute it.

7Harvard MaDSys   ·   course.agentic-system.org
Scheduling: calls are steps of a program
Request serving
Queue, in arrival order
A B C D Engine
Each call stands alone: order by arrival or size.
Agent serving
Program P: long
LLM tool LLM tool LLM
Program Q: short
LLM tool waits behind P LLM
time
Calls are steps of programs that pause for tools;
one delayed step delays the whole program.

8Harvard MaDSys   ·   course.agentic-system.org
Prefix cache: context goes cold during tools
Request serving
GPU KV cache (LRU)
Prompt A · newest
Prompt B
Prompt C · oldest
Prompt A
again
hit
Reuse comes soon after use, so evicting the least
recently used entry works.
Agent serving
Agent A LLM tool, 8 s LLM
GPU KV cache (LRU)
Agent C · newest
Agent B
Agent A · oldest
evicted:
recompute
Other agents run during A's tool call, so LRU evicts
A's context just before A returns.

9Harvard MaDSys   ·   course.agentic-system.org
Sandbox: every agent holds its own machine
Request serving
Request Model Response
No machine to keep between calls
A request needs only the model; nothing outlives
the call.
Agent serving
Sandbox for agent A: files, processes, memory
memory held for the whole task
Work over time
model tool model tool model
idle while the model thinks
Each agent keeps an isolated, stateful machine for
the whole task, but it works only during tool calls.

10Harvard MaDSys   ·   course.agentic-system.org
Routing and Load Balancing
Preble · LMetric · DualMap
SMetric · PPD

11Harvard MaDSys   ·   course.agentic-system.org
Where a request runs sets its cost
A cluster runs many copies (instances) of the same model. A router picks one instance for
each request.
Requests Router
Instance 1
KV cache
Instance 2
KV cache
Instance 3
KV cache
Time to first token on an instance
Queue Prefill missed tokensSkipped
Queue grows with the instance's load
Prefill covers only tokens not already in
its KV cache
A cache hit skips prefill work, but only
on the instance that holds it
Prompts repeat: system prompts, tool schemas, documents and chat history are shared across
requests, so where a request lands decides how much it must recompute.

12Harvard MaDSys   ·   course.agentic-system.org
Cache reuse and balance conflict
Requests that share a prefix want the same instance. Even load wants them spread out. A
router must trade one goal against the other.
Route by prefix
Cache affinity
Inst. 1 Inst. 2 Inst. 3
Prefix-A request
Other requests
Every prefix-A request hits its cache, but
instance 1 becomes a hotspot and its queue
grows.
Route by load
Load balance
Inst. 1 Inst. 2 Inst. 3
Prefix-A request
Recompute A
Other requests
Queues are even, but every instance
recomputes prefix A and keeps its own copy.

13Harvard MaDSys   ·   course.agentic-system.org
Routing to improve performance
Five papers trade cache reuse against load, each in a different way.
Weigh cache against load
Trade hits for queueing per request
Preble: reuse if the cached prefix outweighs the rest
LMetric: multiply new prefill tokens by batch size
DualMap: hash each prompt to two candidates
Route by turn
Send follow-ups where history lives
SMetric: spread new sessions, keep turns together
PPD: run follow-up turns on the decode node

14Harvard MaDSys   ·   course.agentic-system.org
Preble: reuse the cache only when it pays
Following the cache piles requests onto one GPU; balancing load alone throws reuse away. Preble exploits
a cached prefix when it covers most of the prompt, and otherwise explores the cheapest GPU.
Where one prompt goes
Exploit
Explore
More cached than missed: go to the longest match.
Otherwise: lowest load + eviction + prefill cost
cached prefix new
cached missed tokens
# g* = GPU with the longest cached match
if hit(r,g*) > miss(r,g*): send to g*
else: argmin_g load+evict+prefill(r,g)
Two levels of scheduling
E2 placement: compare cached and
missed tokens using a cluster-wide
prefix tree
Rebalance: shift load, copy hot
prefixes, mix prefill- and decode-heavy
work
Per GPU: group waiting requests by hit
ratio, each with a slot quota
Preble: Efficient Distributed Prompt Scheduling for LLM Serving

15Harvard MaDSys   ·   course.agentic-system.org
LMetric: multiply cache and load
Routers combine a cache signal and a load signal with weights that must be retuned as traffic changes.
LMetric scores each instance by new prefill tokens × batch size and picks the smallest.
A 4,000-token prompt, two instances
Instance 1
Instance 2
Instance 1 holds the prefix but is crowded, so instance 2
wins; at B = 20 instance 1 scores 10,000 and the hit wins
P = 500 B = 40 20,000
P = 4,000 B = 4 16,000
route(r) = argmin_i  P_i(r) ʮ B_i
w·P1·B1 < w·P2·B2  <=>  P1·B1 < P2·B2
# any weight w cancels: nothing to tune
Score = P × B
P: new prefill tokens after cache hits,
including queued prefills
B: current batch size, the decode load
No weights: a weight on P or B
appears on both sides of a
comparison and cancels
Simple is Better: Multiplication May Be All You Need for LLM Request Scheduling

16Harvard MaDSys   ·   course.agentic-system.org
DualMap: two hashes, two candidates
One hash per prefix keeps the cache but piles hot prefixes onto one instance; random placement balances
load but loses the cache. DualMap hashes each prefix twice and picks the better of two candidates.
Two hashes give each prefix two candidates
Prefix A
Prefix B
Same prefix, same two candidates: the hash gives affinity,
choosing the lighter of two gives balance
Inst. 2: cache hit Inst. 5
Inst. 5: busy Inst. 7: cache hit
c1, c2 = h1(prefix), h2(prefix)
i = candidate with more cache hits
if TTFT(i) > SLO: i = less_loaded(c1,c2)
Guards around two choices
SLO-aware pick: take the cache hit
unless its TTFT would break the SLO
Hotspot rebalance: move waiting
requests off instances that stay
overloaded
Dual hash rings: adding or removing
an instance remaps only its neighbors
DualMap: Enabling Both Cache Affinity and Load Balancing for Distributed LLM Serving

17Harvard MaDSys   ·   course.agentic-system.org
SMetric: spread new sessions, keep turns
together
An agent session resends its own growing history each turn; over 80% of agent prompt tokens are reusable.
SMetric balances each session's first turn and sticks later turns to the instance that holds its history.
One agent session, turn by turn
Turn 1
Turn 2+
If the sticky instance would miss the SLO, migrate the
session; the history comes from the global tier
Balance: least loaded
Stick: highest local hit
if len(msgs) == 1:   # first turn
    i = argmin_i P_i ʮ B_i   # LMetric
else: i = argmax_i local_hit(r, i)
Sessions without session IDs
Turn number: first turn or follow-up,
read from the message count
Local hit: the instance that ran the last
turn holds its history
Global tier: pooled CPU memory lets
any instance fetch a history
SMetric: Rethink LLM Scheduling for Serving Agents with Balanced Session-centric Scheduling

18Harvard MaDSys   ·   course.agentic-system.org
PPD: run follow-up turns on the decode node
Prefill-decode disaggregation sends every turn back to a prefill node, which recomputes the history and
ships its KV cache again. PPD lets the decode node that holds the history run the short append-prefill.
Turn 2 of a conversation
PD
PPD
An append-prefill slows co-running decode by ~2%; a full
prefill by ~48%
prefill all KV copy decode
append decode saved
turn 1:  prefill node -> KV copy -> decode
turn 2+: path = argmin(PD, append-local)
  # weigh TTFT vs TPOT SLO, load, nodes
Decide per request
Turn 1: prefill node, then KV copy, as in
PD
Turn 2+: local append-prefill or the
classic PD path
Weights: first-token vs per-token SLO
priority, load and node setup
Not All Prefills Are Equal: PPD Disaggregation for Multi-turn LLM Serving

19Harvard MaDSys   ·   course.agentic-system.org
Summary: routing and load balancing
Paper Routes by Balances Keeps locality by
Preble Prefix tree + load cost GPU compute Exploit when hit > miss
LMetric P × batch size Prefill + decode Fewer new prefill tokens
DualMap Two prompt hashes Two-choice load Same prefix, same pair
SMetric Turn number + hit New sessions Sticky follow-up turns
PPD Per-turn decision P vs D pools Append-prefill on decode
Common thread: every router trades recomputing prefill against waiting in a queue. The papers differ
in the unit they route (request, session, turn) and the resource they balance.

20Harvard MaDSys   ·   course.agentic-system.org
Scheduling and orchestration
Agentix · ThunderAgent · Parrot
Pythia · PASTE

21Harvard MaDSys   ·   course.agentic-system.org
Agent serving: engines see calls, not programs
An agent is a program: LLM calls that depend on each other, pause for tools, fan out and join. The serving
engine receives each call as a separate, anonymous request.
What the agent runs
plan tool
LLM
LLM
LLM
join
Dependencies, a tool pause, a fan-out and a
join
What the engine sees
call call call call call call call
Engine: batch by arrival, evict by recency
No program ID, no dependencies, no warning
before a tool pause
Agentix (Luo et al., 2026); ThunderAgent (Kang et al., 2026)

22Harvard MaDSys   ·   course.agentic-system.org
Program blindness: what engines lose
Each missing piece of program context turns into wasted time or memory.
Parrot (OSDI 2024); InferCept (ICML 2024); PASTE (2026)
Program priority
Short programs queue behind long ones; the
engine cannot tell which program is nearly done
Recovered by: Agentix, ThunderAgent, Pythia
State across tool pauses
A paused agent's KV cache sits idle in GPU
memory or is recomputed on return
Recovered by: ThunderAgent; InferCept,
Continuum
Call dependencies and shared prefixes
A call that needs another's output waits for a
client round trip
Recovered by: Parrot, Pythia
Tool time on the critical path
The model waits for every tool to finish, even
when the next call is predictable
Recovered by: PASTE

23Harvard MaDSys   ·   course.agentic-system.org
Agentix: rank calls by program history
Engines rank each call on its own, so a short program queues behind the next calls of long ones. Agentix
ranks every call by how much service its program has already received.
Short program C arrives behind long programs A and B
Per call A, call 6 B, call 4 C, call 1
Per program C, call 1 A, call 6 B, call 4
Per call, A and B's new calls look as fresh as C's, so C waits
behind them
svc(p) = GPU time program p used so far
ATLAS: svc(p) = max over p's threads
run call from argmin_p svc(p); MLFQ bins
Rank by program history
Count service: GPU time each
program has used so far
Least served first: the program with
the least service runs next; parallel
programs rank by their busiest thread
Keep locality: long calls go to the
engine that holds their KV cache
Agentix: An Efficient Serving Engine for LLM Agents as General Programs

24Harvard MaDSys   ·   course.agentic-system.org
ThunderAgent: schedule programs instead of requests
Today an inference engine and a tool orchestrator each schedule per request. ThunderAgent wraps each
workflow in one program that owns its KV cache, tool environment and placement.
One agent step under memory pressure
Per request LLM tool refill LLM
Per program LLM tool LLM saved
Per request, other agents evict the paused agent's cache, so
it is refilled on return
prog = {id, ctx_len, tools, node, phase}
KV short: pause whole programs, not calls
before resume: rebuild tools async
One program abstraction
Track state: ID, context length, tool
environment, node and phase of every
program
Admit by program: pause and resume
whole programs so caches stop
thrashing
Place and prepare: keep a program
near its cache; rebuild its tools before
it resumes
ThunderAgent: A Simple, Fast and Program-Aware Agentic Inference System

25Harvard MaDSys   ·   course.agentic-system.org
Parrot: semantic variables expose structure
Apps already build prompts from named pieces. Parrot's API sends those pieces as semantic variables,
so the service sees which calls feed which and which share text.
What the service can see
Call 1
writes {summary}
Call 2
reads {summary}
Calls 3 and 4
share {system prompt}
Shared prefix
prefilled once
No client round trip for {summary}
s = call1(doc)          # {summary} out
call2(s) runs in-service when s is ready
prefix key = hash(text up to variable)
What the service learns
Dependencies: run dependent calls
back to back on the server
Shared text: hash prompts at variable
boundaries to find common prefixes
End-to-end goal: derive each call's
latency or throughput target from the
app's final output
Parrot: Efficient Serving of LLM-based Applications with Semantic Variable

26Harvard MaDSys   ·   course.agentic-system.org
Pythia: workflow position sets priority
Multi-agent workflows follow a fixed graph of roles. Pythia learns that graph and tells the engine how
much work each request still has ahead of it.
One coding workflow
Planner
3 calls left
runs 4th
Coder
2 calls left
runs 3rd
Tester
1 call left
runs 2nd
Reviewer
last call
runs 1st
Requests closest to finishing their job run first
planner -> coder -> tester -> reviewer
ſƀeʰeơe
ɏſeƀ
priority: smallest remaining(r) first
How it works
Profile: a gateway learns the workflow
graph and each role's typical output
length, off the critical path
Annotate: each request carries its
position in the graph and expected
output
Schedule: rank by estimated
remaining work; warm caches and
scale models ahead of demand
Pythia: Exploiting Workflow Predictability for Efficient Agent-Native LLM Serving

27Harvard MaDSys   ·   course.agentic-system.org
PASTE: run the next tool before it is called
Agents run a strict loop: generate, wait for the tool, generate again. PASTE predicts the next tool call from
recurring patterns and runs it while the model is still writing.
One step of a coding agent
Serial LLM tool LLM
PASTE LLM LLM saved
tool runs during generation
Unconfirmed results never reach the agent
on tool call t_k: predict t_k+1 and args
args_k+1 = f(outputs of earlier calls)
run it isolated; reuse on hit, else drop
How it works
Mine patterns: learn which tool
follows which, and where its
arguments come from
Speculate: run the predicted call,
isolated, while the LLM generates
Co-schedule: pace returning sessions
so the GPU queue does not just grow
Parallelizing T ool Execution and LLM Generation for Low-Latency Agent Serving

28Harvard MaDSys   ·   course.agentic-system.org
Summary
System Recovers Key mechanism
Agentix Priority Rank calls by program service
ThunderAgent Priority, KV state Schedule whole programs
Parrot Dependencies Semantic variables in the API
Pythia Priority Remaining work from the graph
PASTE Tool time Run predicted tools early
Common thread: move program knowledge into the serving layer, either inferred from the traffic it
sees or declared by the application.

29Harvard MaDSys   ·   course.agentic-system.org
Prefix cache
InferCept · Continuum · KVFlow
When Fancy Eviction Fails · RR-Evict · Penelope
CONCUR · BASIN

30Harvard MaDSys   ·   course.agentic-system.org
Prefix cache: each turn reuses the agent's
growing history
Each call resends the agent's whole history; cached KV means only new tokens are prefilled. Once all
histories outgrow GPU memory, some must be evicted and recomputed.
What one agent sends
Call 1 system new
Call 2 system history new
Call 3 system history new
Each call prefills only its new tokens, as long as
the history is still cached
What the engine must decide
Tool pauses: keep a paused agent's KV
Which metric: how to rank what to evict
Which part: the start, the end, or a slice of each
How many agents: how many run at once
vLLM and SGLang answer with LRU over cached
prefixes and admit every request
Liu et al., 2026; Lu et al., 2026

31Harvard MaDSys   ·   course.agentic-system.org
LRU fails agents in four ways
LRU is a good base, but when GPU memory fills, its gaps make agents recompute.
Liu et al., 2026; Pan et al., 2026; Fan et al., 2026; Chen et al., 2026; Lu et al., 2026
Recency works, with blind spots
Last use predicts reuse well, but one-hit
prompts linger and deep misses cost more
Addressed by: When Fancy Eviction Fails
It wipes out whole agents
Each turn touches a whole history, so LRU
evicts entire agents, which then start over
Addressed by: RR-Evict
It cuts the costliest tokens
It trims a history from the end, where tokens
are the most expensive to recompute
Addressed by: Penelope
It admits too many agents
Past the memory limit, each added agent
lowers throughput
Addressed by: CONCUR, BASIN

32Harvard MaDSys   ·   course.agentic-system.org
Eight prefix-cache papers from four angles
Each paper replaces one of the engine's defaults with a policy built for agents.
Tool pauses
InferCept
Keep or swap KV
Continuum
TTL on paused KV
KVFlow
Evict by next use
Which metric
When Fancy
Eviction Fails
LRU is near the best
online policy; refine it
Which part
RR-Evict
Trim every idle agent a
little, not one fully
Penelope
Evict a history's start,
keep its costly end
How many agents
CONCUR
Admit agents by
cache feedback
BASIN
Budget admissions so
a surge cannot trap
the engine

33Harvard MaDSys   ·   course.agentic-system.org
InferCept: handle KV state during tool pauses
When generation stops for a tool, the engine still holds the call's KV cache. InferCept picks, for each
pause, the option that wastes the least GPU memory.
Option while paused What it costs
Preserve
KV stays in GPU memory held while idle
Discard
KV is freed recompute on return
Swap
KV copied to CPU transfer out and back
keep: KV_mem ʮ tool_time  (idle memory)
swap: copy out + copy in; drop: re-prefill
per pause: choose the option, min waste
How it chooses
Estimate waste: for each option, from
context length and expected tool time
Pick per pause: short pauses keep KV;
long ones swap or discard it
Reuse the memory: freed GPU
memory serves more requests
InferCept: Efficient Intercept Support for Augmented LLM Inference

34Harvard MaDSys   ·   course.agentic-system.org
Continuum: pin KV with a time-to-live
Engines evict a finished call's KV cache whenever others wait, even if the agent returns seconds later.
Continuum pins the cache for a time-to-live set by the predicted tool time.
One turn with a short tool call
Evict at end LLM tool requeue LLM
Continuum LLM tool LLM saved
KV stays in GPU during the tool; if the tool outlasts the TTL, it
is freed
on tool call: t = predict_duration(tool)
pin KV for TTL if reload_cost > wait_cost
next turn resumes before new programs
How it works
Predict: learn each tool's typical
duration from past calls
Set the TTL: weigh reload cost against
the queueing delay eviction would add
Keep order: a returning turn resumes
before new programs (program-level
FCFS)
Continuum: Efficient and Robust Multi-Turn LLM Agent Scheduling with KV Cache Time-to-Live

35Harvard MaDSys   ·   course.agentic-system.org
KVFlow: evict by steps until next use
LRU evicts an agent's cached prompt just before the workflow calls that agent again. KVFlow ranks cache
entries by how many steps remain until each agent runs.
Cyclic workflow, Planner running
Planner
now
Searcher
next
Coder
in 2 steps
Reviewer
in 3 steps
LRU evicts KVFlow evicts
In a cycle, the oldest cache is needed next
steps(a) = hops until agent a runs next
node.steps = min over agents sharing it
evict max steps first; prefetch next run
How it works
Agent Step Graph: each agent gets a
steps-to-execution value from the
workflow
Node-level eviction: shared prefixes
keep the soonest value; changing
suffixes go first
Overlapped prefetch: load the next
agents' cache from CPU in the
background
KVFlow: Efficient Prefix Caching for Accelerating LLM-Based Multi-Agent Workflows

36Harvard MaDSys   ·   course.agentic-system.org
When Fancy Eviction Fails: keep LRU, patch
its blind spots
Production traces from two companies, over 20 billion tokens, replayed against 14 eviction policies.
Policies built for web and storage caches barely beat LRU on prefix caches.
Prefix-cache trait What to add to LRU
One-hit prompts
most never return demote them quickly
Uneven miss cost
depth raises cost evict cheap misses first
Skewed sessions
few hold most KV match unit to cache size
replay: 20B+ tokens, 14 eviction policies
ɏſƀeʲeɏſƀeʫeſƀ
-> recency (LRU) predicts reuse well
Why recency works
Steady pacing: active sessions return
at regular intervals, so the last use
predicts the next
Room left: the offline optimum still
beats LRU by a wide margin
Design rule: keep recency as the base
and add the three fixes on the left
When Fancy Eviction Fails: Rethinking Cache Replacement For LLM Prefix Reuse

37Harvard MaDSys   ·   course.agentic-system.org
RR-Evict: spread eviction across idle agents
LRU refreshes an agent's whole history on every call, so under pressure it evicts a few agents completely.
RR-Evict trims a small tail chunk from each idle agent in turn.
Four idle agents; the cache must free four chunks
LRU A B C D
RR-Evict A B C D
Dashed is evicted. Under LRU agent A recomputes its whole
history; under RR-Evict every agent keeps a prefix
groups = candidates grouped by agent
for g in round_robin(idle groups):
    evict tail chunk (1,024 tokens)
Round-robin tail eviction
Group by agent: order eviction
candidates by agent, not by single
cache node
Trim in turn: take a 1,024-token tail
chunk from each idle agent
Free on finish: the app reports
finished agents so their cache goes
first
RR-Evict: Fine-Grained Prefix Cache Eviction beyond LRU for Agentic LLM Serving

38Harvard MaDSys   ·   course.agentic-system.org
Penelope: evict a history's start, keep its end
Late tokens in a long history attend over everything before them, so they cost most to recompute. Penelope
evicts from the start of the private history and keeps the recent end.
One agent's history; 30% of it must go
Tail first prompt kept evicted
Penelope prompt evicted kept
Early tokens attend over a short context, so the evicted span
is cheap to rebuild
victim = LRU(histories)
return = [prefix | gap | suffix | new]
recompute(gap) with suffix KV reused
Head-first eviction
Pick by LRU: choose which history to
trim as LRU does
Trim the head: keep shared prefixes;
release blocks from the earliest private
position
Fill the gap: recompute only the
missing span and reuse the cached
suffix
Rethinking KV Cache Eviction for Agentic LLM Serving

39Harvard MaDSys   ·   course.agentic-system.org
CONCUR: admit agents by cache feedback
In batch agent runs, histories pile up until hit rates collapse while memory stays full. CONCUR admits
agents the way TCP sends packets: grow slowly, back off fast.
One batch of agents, start to finish
Admit all warm-up thrashing drain
CONCUR warm-up steady progress saved
Middle-phase thrashing: memory stays full, hits collapse,
and more agents mean less throughput
healthy = hit_rate > h and util < u
if healthy: window += 1
śeeƋʰeƲeſƲeʳeɨƀŚee
Congestion control for agents
Watch the cache: read hit rate and
memory use from the engine
Grow slowly: admit one more agent
while the cache stays healthy
Back off fast: shrink the window
sharply when hits drop; paused agents
keep their state
CONCUR: High-Throughput Agentic Batch Inference of LLM via Congestion-Based Concurrency Control

40Harvard MaDSys   ·   course.agentic-system.org
BASIN: budget admissions after a surge
After a surge, evictions slow every call, sessions linger, and service stays degraded after load drops. BASIN
admits sessions against a memory budget so the cache stays below the cliff.
Online serving, before and after a 10-minute surge
LRU, FCFS normal surge still degraded
BASIN normal surge shed normal
Hit rate drops from 0.95 to about 0.3 once active contexts
reach about twice the cache
eeeơeɏ
eʫeſƀeʳʰea
B adapts; admitted sessions keep rank
else shed s; extend cache on idle decode
Budgeted admission
Fixed priority: admitted sessions keep
their rank, finish and leave
Reserve the peak: admit only if the
predicted peak context fits
Shed and extend: turn away the
excess; cache in idle decode memory
When Cache Pressure Becomes a Trap: Metastability in Agent Serving

41Harvard MaDSys   ·   course.agentic-system.org
Eight prefix-cache papers, side by side
System Decision Key mechanism
InferCept Tool pauses Keep, drop or swap KV , whichever wastes least
Continuum Tool pauses Pin a paused agent's KV for its predicted tool time
KVFlow Tool pauses Evict the agent whose next step is furthest away
Fancy Eviction Which metric Keep LRU; demote one-hit prompts, weigh miss cost
RR-Evict Which part Take small tail chunks from idle agents in turn
Penelope Which part Evict a history's start; keep its costly end
CONCUR How many agents Raise or cut admitted agents by cache hit rate
BASIN How many agents Admit within a cache budget; shed load after surges
Common thread: treat the cache as shared by agents, not requests. Track what each agent stands to
lose, which tokens cost most to rebuild, and how many agents fit.

42Harvard MaDSys   ·   course.agentic-system.org
Sandbox and tool execution
SpecBox · Readie · TenonAgent · Ambar
YoloFS · Crab · DeltaBox · BunshinRL

43Harvard MaDSys   ·   course.agentic-system.org
Agent sandbox: a stateful machine that
mostly waits
Each agent gets an isolated environment, a container or microVM, where its tools run: shell, files, tests,
browser. It lives for the whole task and keeps its state between tool calls.
One agent task over time
Agent loop LLM LLM user LLM
Sandbox memory held for the whole task, even while the sandbox is idle
tool runs in the sandbox model generates waiting for the user
Stateful
Files, packages and services
persist across tool calls
Mostly idle
Tools run in bursts; the model
and user take most of the
time
Bursty
Builds spike memory; RL
training asks for thousands at
once
DSec (DeepSeek, 2026); Sandman (Yan et al., 2026)

44Harvard MaDSys   ·   course.agentic-system.org
Sandbox provisioning: reserve, start late, or
oversubscribe
A platform decides when each sandbox exists and how much memory it holds. Each simple policy pays
somewhere.
Reserve for the peak
Keep every sandbox warm at
its peak size
Cost: Memory sits idle most
of the task; few agents fit per
server
Start on demand
Create the sandbox when a
tool call arrives
Cost: Cold start lands on the
critical path of every step
Oversubscribe
Pack in more agents than peak
memory allows
Cost: Concurrent spikes
cause out-of-memory kills
and task retries
At fleet scale: Bursts of thousands of creates
overload the cluster; cancelled jobs leak
sandboxes
With real files: Agents run commands with the
user's file access and can delete or overwrite
data
SpecBox (Zhang et al., 2026); T enonAgent (Zhang et al., 2026); YoloFS (SOSP 2026)

45Harvard MaDSys   ·   course.agentic-system.org
Eight papers solving four problems
Each paper solves one cost of keeping sandboxes for agents, in the order a sandbox meets them.
Hide start-up
Cost: cold starts
SpecBox
Prewarm from the
model's streaming
output
Readie
Clone a learned
startup snapshot
Free idle memory
Cost: idle or OOM
TenonAgent
Release idle
sandboxes, pace
growth
Ambar
Tier or compress idle
memory
Undo side effects
Cost: lost state
YoloFS
Stage and snapshot
every file change
Crab
Checkpoint only turns
that change state
Fork and roll back
Cost: slow branching
DeltaBox
Millisecond
checkpoint and
rollback
BunshinRL
Fork a live workspace
per rollout

46Harvard MaDSys   ·   course.agentic-system.org
SpecBox: start the sandbox while the model is
still writing
On-demand sandboxes save memory but put a cold start in front of each tool call. SpecBox predicts the
next sandbox and boots it early.
One agent step
On demand LLM boot tool
SpecBox LLM tool saved
boot
Boot overlaps generation, so the tool starts at once
on token stream: if tool intent matched:
    boot(sandbox) before call is parsed
next = DepGraph(prev); warm <= budget
Two predictors
Within a step: read the streaming
tokens; once the tool intent shows,
boot its sandbox before generation
ends
Across steps: a sandbox dependency
graph mined from past traces predicts
the next sandbox, within a budget of
warm sandboxes
SpecBox: Speculative Sandbox Scheduling for Efficient LLM Agent Serving

47Harvard MaDSys   ·   course.agentic-system.org
Readie: clone a learned snapshot instead of
booting fresh
A fresh code sandbox pulls images and imports packages before any code runs. Readie keeps a small set
of pre-warmed snapshots and clones one.
Starting one code sandbox (not to scale)
Fresh pull + install start run
Readie clone run saved
In one test: ready in 17.4 s from a custom image, 0.29ϳ0.42 s
from a snapshot
S = small snapshots covering 15K scripts
s = smallest s in S that covers pkgs(x)
clone(s); install pkgs(x) - pkgs(s)
Learned snapshots
Trade-off: one fat image clones slowly;
custom snapshots miss packages
Offline: choose a few small snapshots
from 15K scripts that together cover
most code
Per call: clone the smallest snapshot
that covers the script, then add what is
missing
Readie: Low-Latency Code Sandboxes for AI Agents

48Harvard MaDSys   ·   course.agentic-system.org
TenonAgent: the agent outlives its sandbox
TenonAgent splits the logical agent (controller state, durable workspace) from the physical sandbox
(processes, caches, connections), so an idle sandbox can be released and rebuilt.
One agent's lifetime
Agent identity and workspace persist
Sandbox tool warm released rebuilt
under memory pressure
The workspace survives, so the agent resumes in place
agent = controller + durable workspace
sandbox = procs, caches, conns (ephemeral)
under pressure: release idle sandbox
Two timescales
Between actions: an orchestrator
predicts each phase's memory, admits
new phases and picks which idle
sandboxes stay warm
During a tool run: a sched_ext kernel
gate paces CPU for sandboxes whose
memory outgrows their admission
TenonAgent: Virtualizing Execution Residency for Memory-Oversubscribed LLM Agents

49Harvard MaDSys   ·   course.agentic-system.org
Ambar: park idle memory where it can return
in time
Ambar keeps every sandbox but moves an idle one's memory to a slower tier, compresses it, or both. The
agent's state tells it how long the memory can stay away.
Agent state Memory goes to
Running a tool Local DRAM
needed now
Waiting for the LLM Compressed or CXL
back within seconds
Waiting for the user SSD
only for long idle gaps
tier = slowest with restore(tier) < t_idle
start restore at t_next - restore(tier)
How it decides
Predict idle time from the agent's
state and its expected LLM wait
Know the cost: offline profiles give
each tier's reclaim and restore time
Restore early: memory starts coming
back before the next tool call
Ambar: Memory Management for Agentic AI Sandboxes at Scale

50Harvard MaDSys   ·   course.agentic-system.org
YoloFS: stage writes so agents can undo them
Coding agents run commands with the user's file access. In 290 public incident reports, users and agents
lacked information about a command's file effects and control to undo them.
Where an agent's writes go
Agent
runs shell
commands
YoloFS staging
a snapshot per
command
1 2 3
Base files
updated on
commit
The agent sees each command's effects and can roll back
write(f) -> staging layer, not the disk
snap after each cmd; diff(snap_k, snap_k+1)
commit() on user OK; travel(k) to undo
Three primitives
Staging: writes stay in a layer until the
user commits them
Snapshots and travel: the agent
inspects each command's effects and
restores an earlier state
Progressive permission: sensitive
accesses ask the user, who can adapt
rules mid-run
Don't Let AI Agents YOLO Your Files (SOSP 2026)

51Harvard MaDSys   ·   course.agentic-system.org
Crab: checkpoint only the turns that matter
Recovering an agent needs its OS state, but checkpointing every turn is too costly when many sandboxes
share a host. Crab checkpoints a turn only when its OS effects matter.
Which turns get a checkpoint
Agent
runs a turn
of tool calls
Crab inspector
reads each turn's OS
effects
T1 T2 T3
Save
only if state
changed
Over 75% of agent turns leave no state worth recovering
effects = eBPF trace of turn (fs, procs)
if effects == none: skip checkpoint
else ckpt at turn end, during LLM wait
How it works
Inspector: eBPF classifies each turn's
OS-visible effects to choose what to
checkpoint
Coordinator: aligns checkpoints with
turn boundaries, hides them in LLM
wait time, and schedules traffic across
co-located sandboxes
Crab: A Semantics-Aware Checkpoint/Restore Runtime for Agent Sandboxes (2026)

52Harvard MaDSys   ·   course.agentic-system.org
DeltaBox: checkpoint only what changed
Tree search and RL roll an agent's sandbox back many times per task, and copying its full state takes
hundreds of ms to seconds. DeltaBox copies only the changes between checkpoints.
How a search explores sandbox states
Agent
tries a
branch,
rolls back
DeltaBox layers
one thin layer per
checkpoint
1 2 3
Rollback
switch
layer, fork
process
Each checkpoint holds only what changed since the last one
node_k = (layers[0..k], template_k)

ſƀśeeeřeeƓ
rollback(j): drop layers > j; fork tmpl_j
Two OS mechanisms
DeltaFS: files live in layers; a
checkpoint freezes the writable layer
and adds a new one
DeltaCR: process state is dumped
incrementally; rollback forks a frozen
template process instead of a full
restore
DeltaBox: Millisecond-Level Sandbox Checkpoint/Rollback (2026)

53Harvard MaDSys   ·   course.agentic-system.org
BunshinRL: fork one live workspace into many
Agentic RL samples many rollouts per task, each in its own sandbox: at 4 GB each, 256 rollouts need 1 TB of
memory. BunshinRL forks a live workspace and shares what has not changed.
How rollouts share one workspace
Rollouts
several
samples of
one task
BunshinFork
copy-on-write forks
of a live container
1 2 3
Reuse
cached tool
prefixes,
speculative
calls
Forks keep one copy of shared memory until rollouts diverge
w = workspace(task); forks = fork(w, n)
pages shared until rollouts' tools diverge
repeated tool prefix: restore snapshot
Three uses of one fork
Memory sharing: rollouts of the same
task share pages until their tool calls
diverge
Reuse and speculate: restore
snapshots for repeated tool-call
prefixes; run predicted tool calls early
and roll back on a miss
BunshinRL: Whole-Workspace Forking for Agentic RL Rollouts (2026)

54Harvard MaDSys   ·   course.agentic-system.org
Eight sandbox systems, side by side
Paper Solves Key mechanism
SpecBox Cold-start latency Start the sandbox early from streamed intent
Readie Cold-start latency Restore from a learned startup snapshot
TenonAgent Out-of-memory kills Release idle sandboxes, restore on demand
Ambar Idle memory Tier or compress memory by idle time
YoloFS Unsafe file effects Stage file changes, snapshot, gate permissions
Crab Lost sandbox state Checkpoint whole sandboxes at each turn
DeltaBox Slow state rollback Checkpoint and roll back only changed state
BunshinRL Memory per rollout Fork the workspace copy-on-write per rollout
Common thread: manage the sandbox apart from the agent. Start it early or from a snapshot, shrink
or release it while idle, and make its state cheap to checkpoint, roll back and fork.

55Harvard MaDSys   ·   course.agentic-system.org
Each agent trait reshapes one layer
The four differences from slide 4 each drove a layer's redesign. Open problem: one per-agent
signal shared across layers.
Agent trait (slide 4) How serving adapts Papers
1  Long, repeated context Routing · prefix cache
Route to cached KV , evict wisely
Preble, SMetric,
Penelope
2  Bursty arrivals Prefix cache
Keep KV warm through pauses
Continuum, KVFlow,
CONCUR
3  Dependent calls Scheduling
Schedule programs, not calls Agentix, Parrot, PASTE
4  Work outside the GPU Sandbox
Prewarm, park and fork sandboxes
SpecBox, TenonAgent,
DeltaBox

56Harvard MaDSys   ·   course.agentic-system.org
Semester in review
Using agents · Designing agents
Serving LLMs · Serving agents

57Harvard MaDSys   ·   course.agentic-system.org
Two parts from agents to serving systems
From the person using an agent down to the GPU.
Layer What we covered Assignment
Using agents
Part I Claude Code, agent teams Mads-Lens
Designing agents
Part I Context, tools, memory, evaluation Mads-Loop
Mads-Opt
Serving LLMs
Part II Batching, KV cache, speculation, quantization Mads-Serve
Serving agents
Part II Routing, scheduling, caching, sandboxes Mads-Stack

59Harvard MaDSys   ·   course.agentic-system.org
The same ideas at both layers
Part I problems return in Part II, one layer down.
Idea In agents (Part I) In serving (Part II)
Memory is limited Context budget, compaction,
memory files KV cache capacity, paging, eviction
Reuse past work Prompt caching, agent memory Prefix caching, cache-aware routing
Choose what runs next Multi-agent orchestration Batching, program-aware scheduling
Hide the waiting Parallel subagents, async tools Speculative decoding, tool overlap
Measure first Traces, agent evaluation Profiles, latency and throughput

60Harvard MaDSys   ·   course.agentic-system.org
Six lessons to take with you
1
Measure first
Profile before you optimize
2
Context is scarce
Every token costs
3
Decode is slow
Save memory traffic
4
Manage the KV cache
Reuse it, evict wisely
5
Agents are programs
Schedule the whole program
6
Know the trade-off
Capability, latency or cost
