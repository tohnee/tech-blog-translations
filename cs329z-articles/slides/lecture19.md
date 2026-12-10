---
title: "Proactive Agents"
source: https://web.stanford.edu/class/cs329z/slides/lecture19.pdf
date: 2026-12-02
pages: 59
crawled: 2026-12-10
---

# Proactive Agents

> PDF 讲义文本抽取：[lecture19.pdf](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf) · Stanford CS329Z

CS 329Z:Engineering AI Agents
Proactive Agents
Diyi Yang

Announcements
Final Presentation
• 3:30-6:30pm, Dec 9th
• <=7 mins presentation & 3 mins QA
“Leaving the Lab” by Braden Hancock
• Today 2:35-2:50pm
2

Overview
• Why proactive agents now (10 min)
• Perceive: the always-on loop (5 min)
• Model: learning the user (15 min)
• Predict: the next action (10 min)
• Act: when to help, and how to judge it (20 min)
• Privacy and open questions (5 min)
3
Learning objective: Explain how a proactive agent uses context to decide when
to help, and evaluate that decision.

Personal & Proactive Agent
4
OpenClaw (open source), Jan 2026
Computer (Perplexity), Feb 2026
Gemini Spark (Google), May 2026
Siri AI (Apple), Jun 2026
Grok Bot (xAI), Aug 2026
Muse (Meta), Sep 2026
dots (OpenAI), Sep 2026
Claude Duet (Anthropic), Oct 2026

Why Proactive Agents Now
• Models are getting better at understanding user intent
• Long-horizon tasks become possible
• Running a model in the background gets cheaper
• Agents can reach email, calendar, and files through tools & MCPs
• Memory carries context across sessions
5

Reactive vs. Proactive Agent
Reactive Agent:
Wait for an explicit instruction
The user must specify everything
Limited model of you
Proactive Agent:
Anticipate what you need; act before you ask
Fill in unstated goals, contexts, preferences
Evolving model of you

Comparison btw Reactive vs. Proactive Agents
(Lu et al., 2024)

Benefits of Proactive Agents
Higher productivity  (chen et al., 2025)
Lower prompting burden
Asynchronous work  chatgpt pulse (Openai, 2025)

1970s: User Models
Good Regulator theorem
(Conant & Ashby, 1970): any
system that regulates another
must contain a model of it.
(Finin's GUMS, 1979)

1980s: GOMS and KLM
KLM & GOMS (Card, Moran & Newell, 1983): model how an expert reaches a goal

1990s: Interface Agents
Interface agents (Maes & Kozierok, 1993): Learn from past user actions and use
confidence to decide when to suggest or act.

1990s: Mixed-Initiative Systems (Horvitz, 1999)
12
A  agent acts
G  user has the goal
p = p(G | E)  the goal is real, given evidence E

1990s: Mixed-Initiative Systems (Horvitz, 1999)
1
Value-added automation
2
Uncertainty about user goals
3
User’s attention and timing
4
Costs, benefits, uncertainty →
ideal action
5
Dialog to resolve key
uncertainties
6
Direct invocation and
termination
7
Minimize cost of poor guesses
8
Scope precision to uncertainty
9
Refine results together
10
Socially appropriate behavior
11
Memory of recent interactions
12
Learn by observing

Overview
• Why proactive agents now (10 min)
• Perceive: the always-on loop (5 min)
• Model: learning the user (15 min)
• Predict: the next action (10 min)
• Act: when to help, and how to judge it (20 min)
• Privacy and open questions (5 min)
14

Proactive Agents
Perceive
Observe the user: interactions, everyday computer use
Model
Infer latent structure: preferences, knowledge, goals, habits
Predict
Anticipate what the user will do and need next
Act
Decide whether, when and how to help

Key Components of Proactive Agents
Environment Perceive & observe continuously, e.g., screen, apps, calendar
Memory User model across sessions, such as preferences, goals, habits
Planning & Reasoning Predicts the next suggestion and drafts the help
LLM Core
Tools Retrieval, coding, or computer use in the user's apps
Agent actions Act and often self-initiated: suggestions, notifications, daily briefs
Trigger Events or a schedule wake the agent
Interrupt gate Whether and when to speak up/chime in
Feedback Accepted and rejected suggestions update memory

OpenClaw: Mac Mini and Cloud API
Your phone Mac mini at home Cloud model API
Chat app
Telegram, WhatsApp,
iMessage
OpenClaw Gateway
Always on: reads files,
controls apps
Runs the model
Paid per use
message
reply
Chat
 request
Token
 stream

OpenClaw: Agents and Templates
18
Instructions
What the job is and
where it stops
Skills
Steps to follow
each time
Plugins, MCP
Tools and services,
shared across agents
Automations
Runs w/o  being
asked (e.g.,
scheduled)
https://huggingface.co/blog/chansung/openclaw-on-demand
 https://huggingface.co/blog/chansung/openclaw-on-demand

Always-On Agent (Anthropic 2026)
19
The loop: event inbox, timers, memory, permissions, outbox
https://claude.com/resources/articles/building-always-on-agents

How these Components Fit Together
20
Always on: each run is brief, but the cycle never stops

Overview
• Why proactive agents now (10 min)
• Perceive: the always-on loop (5 min)
• Model: learning the user (15 min)
• Predict: the next action (10 min)
• Act: when to help, and how to judge it (20 min)
• Privacy and open questions (5 min)
21

Always-On Agents: Three Designs
22
OpenClaw Anthropic General User Model
Wakes on Messages &
scheduled automations Events and timers What the user does on
screen
Remembers in Markdown files Memory files Propositions about the
user, with confidence
Acts through Skills, MCP servers Tools, within permissions Suggestions

@diyi, where is your
talk slides?
Procrastinated on
slides for the talk
I drafted a message to your student
Omar: if you send it, he will finish
talk slides for you
SAIL
seminar
Slides credit to Omar Shaikh

Each Step in GUM Parameterized by LLMs
Bank statement:
-$23,456
Observe and Audit
Transcribe screenshots in detail
Privacy assessment via contextual integrity

Retrieve
Fetch similar propositions
Propose
Propose new propositions

Revise
Skip, merge, or update propositions

Procrastinated on
slides for the talk
Likes making funny
slide decks
Working with Bichael
Mernstein on GUMs
Excited about
speaking at AACL
Likes making funny
slide decks
Working with Bichael
Mernstein on GUMs
Excited about
attending AACL 2025
@diyi, where is
your talk slides?

GUMBO: Proactive and Private Assistant on top of GUM
I drafted a message to your student
Omar: if you send it , he will finish talk
slides for you
Searching across all students
GUM GUMBO
0.6
0.8
1.0
Procrastinated on
slides for the talk
Shaikh, Omar, Shardul Sapkota, Shan Rizvi, Eric Horvitz, Joon Sung Park, Diyi Yang, and Michael S. Bernstein.  "Creating General User Models from Computer
Use." In Proceedings of the 38th Annual ACM Symposium on User Interface Software and Technology. 2025. Best Paper Honorable Mention

GUMBO: When to Suggest
𝐸 𝑈𝑖𝑛𝑡𝑒𝑟𝑟𝑢𝑝𝑡 =𝑷 𝝉 ⋅𝑩+ 1−𝑷 𝝉 ⋅(−𝑪𝑭𝑷)
𝐸 𝑈¬ 𝑖𝑛𝑡𝑒𝑟𝑟𝑢𝑝𝑡 =𝑷 𝝉 ⋅(−𝑪𝑭𝑵)+ 1−𝑷 𝝉 ⋅0
𝐸 𝑈𝑖𝑛𝑡𝑒𝑟𝑟𝑢𝑝𝑡 >𝐸 𝑈¬ 𝑖𝑛𝑡𝑒𝑟𝑟𝑢𝑝𝑡Trigger Condition:
Confidence that the
suggestion is useful
Benefit of completing
a useful suggestion
Cost of false positive
(unhelpful suggestion)
Cost of false negative
(missed helpful suggestion)

Evaluating GUMBO

Overview
• Why proactive agents now (10 min)
• Perceive: the always-on loop (5 min)
• Model: learning the user (15 min)
• Predict: the next action (10 min)
• Act: when to help, and how to judge it (20 min)
• Privacy and open questions (5 min)
30

Next Action Prediction (NAP)
32
NAP operates over event sequences ℇ={𝑒1,𝑒2,…𝑒𝑇}
and predicts future events given recent context
Omar Shaikh, Valentin Teutschbein, Kanishk Gandhi, Yikun Chi, Nick Haber, Thomas Robinson, Nilam Ram, Byron Reeves, Sherry Yang, Michael S. Bernstein, and
Diyi Yang. 2026. “Learning Next Action Predictors from Human-Computer Interaction.” Conference on Language Modeling (COLM 2026).

Formulate Next Action Prediction (NAP)
33
Context; recent event historyNext actions: predicted events VLM policy
Future context window size Past context window size
 ℇ𝑡+1:𝑡+ℎ ~ 𝑝𝜃
𝜋 ⋅|ℇ𝑡−𝑘:𝑡

NAPsack: Labeling Interaction Data at Scale
34
1800h of screen use, 1.9M screenshots, 360K annotated actions

35
LongNAP: Long-context Next Action Prediction

36
𝓏retrieve ~ 𝑝𝜃 ⋅|ℇ𝑡−𝑘:𝑡
𝐷=ℛ(𝓏retrieve)
𝓏predict ~ 𝑝𝜃 ⋅|ℇ𝑡−𝑘:𝑡,𝓏retrieve,𝐷
ℇ𝑡+1:𝑡+ℎ ~ 𝜋𝜃 ⋅|ℇ𝑡−𝑘:𝑡,𝐷,𝓏predict
You get reward by just “watching and waiting”

Some users are more predictable than others
37
LongNAP outperforms baselines by 39.4%

38
LongNAP is likely to
retrieve over a
substantial part of
its past context to
predict what a user
will do next
The user’s actions suggest a habitual and possibly patterned behavior of
completing surveys and managing their Yahoo Mail inbox. This could
involve clicking ”Next” on a survey to ”Continue,” possibly indicating
the completion of a set of survey questions...
The user systematically goes through an interactive map, view detailed
photos of houses on the listing details page …

Overview
• Why proactive agents now (10 min)
• Perceive: the always-on loop (5 min)
• Model: learning the user (15 min)
• Predict: the next action (10 min)
• Act: when to help, and how to judge it (20 min)
• Privacy and open questions (5 min)
39

Evaluating Proactivity
40
Timing
When to chime
When to stay quiet
Boundaries
What not to suggest
Contextual integrity
Relevance
What to suggest
Context appropriateness
Outcome
Tasks completion
User preference

Scoring Proactive Agent (Lu et al., 2024)
𝑃𝑡 =𝑓𝜃 𝐸𝑡,𝐴𝑡
𝑃𝑡 denotes the prediction about possible task at
time t, and can be nothing if no task is needed
𝑅𝑡 =𝑔(𝑃𝑡,𝐴𝑡)
𝑅𝑡 indicates acceptance or rejection, conditioned
on whether the user needs assistance
max
𝜃
𝔼[𝑅𝑡]
Maximize the
expected
acceptance rate:

Synthetic Data to Train Proactive Agent
Reward model:
• Humans accept or reject predicted tasks
• Model learns that judgment: 91.8% F1
• Then scores any agent automatically

Performance on the Constructed ProactiveBench

Scoring both Timing vs. Content (Tang et al., 2026)
Timing: When to Assist
• Screen-record user activities and determines the optimal moment to intervene
𝐵𝑡 =𝑓𝑤ℎ𝑒𝑛 𝑈,𝑂1:𝑡 ∈{0,1}
• Eval: accuracy, precision, recall
Relevance: How to Assist
• Generate contextual appropriate content
𝐶𝑡 =𝑓ℎ𝑜𝑤 𝑈,𝑂1:𝑡 ∈𝒱
• Eval: intention accuracy, semantic similarity
44

45
Results on When / How to Assist

Case Study:  Build Proactive Agent Coco
https://github.com/collaborative-agents/coco

Dual-Agent Architecture for Proactive Agent
Always-on observer agent learning to trigger proactive support at
the right timing; execution agent triggered on demand
Yijia Shao, Song Bian, Junxian Guo, Jindong Jiang, Zhen Dong, Huizi Mao, Diyi Yang, and Song Han.
"Deep Personalization: Continuous Context Observation for Local Proactive Agents."

1: User reactions
• Thumb up/down,
engage/dismiss
• Modification in the actual
user prompt
• User ask Coco directly
User Needs Help (𝑁𝑡 =1)
User Does Not Need Help (𝑁𝑡 =0)
Agent Prompts
(𝑃𝑡 ≠∅)
Agent Does Not Prompt
(𝑃𝑡 =∅)
Correct
Detection
𝑁𝑡 =1,𝑃𝑡 ≠∅
False
Detection
𝑁𝑡 =0,𝑃𝑡 ≠∅
Missed
Needed
𝑁𝑡 =1,𝑃𝑡 =∅
None
Response
𝑁𝑡 =0,𝑃𝑡 =∅
Two Learning Signals for Observer Agent

Two Learning Signals for Observer Agent
2: Analyze
workflows
Evidence of needing
assistance based on
heuristics, such as
repeatedly performing
the same operation,
becoming stuck etc

Deep Personalization Improves Proactive Support
Timing Appropriateness
1-week user study
N = 10
Macro-averaged
F1 proxy
2.59×
0.199
Before
0.515
After

Overview
• Why proactive agents now (10 min)
• Perceive: the always-on loop (5 min)
• Model: learning the user (15 min)
• Predict: the next action (10 min)
• Act: when to help, and how to judge it (20 min)
• Privacy and open questions (5 min)
51

Privacy vs. Proactive Agent
52
“If I didn’t know and trust you, I would never install this thing”

Privacy vs. Proactive Agent: Issues
Contextual privacy
Information flows that fit their context
Always-on observation
Screen, messages, calendar, location
Bystander data
Other people's messages and emails
Sensitive inference
Health, finances, etc..
Unprompted disclosure
Wrong action, wrong audience/recipient
Prompt injection
53
https://x.com/LukeEure/status/2125793496699388180

Privacy vs. Proactive Agent: Mitigations
Contextual privacy
Always-on observation
Bystander data
Sensitive inference
Unprompted disclosure
Prompt injection
54
Contextual integrity check
Minimal/on-device/local capture
Third-party redaction
Opt-in sensitive topics
Confirm before sharing
Untrusted-content isolation

On-device/Local Compute for Proactive Agent
55
Qwen3.5-35B-A3B-FP8 on DGX Spark: TTFT 2.8s, latency 7.5s
Meets Coco's real-time interaction requirement ✓
Coco Deployment Naive Deployment
Yijia Shao, Song Bian, Junxian Guo, Jindong Jiang, Zhen Dong, Huizi Mao, Diyi Yang, and Song Han.
"Deep Personalization: Continuous Context Observation for Local Proactive Agents."

Deeper into the Agentic System Stack
One local GPU can both run the observer and keep training it on your feedback
https://nvlabs.github.io/deep-personalization/

Summary
✅Why proactive agents now
✅Perceive: the always-on loop: events, timers and screen observation
✅Model: a user model (GUM) turns observations into propositions
✅Predict: next actions are learnable, and more so for habitual users
✅Act: when to help, and how to judge it: timing is the hard part
✅Privacy: more context means better help and more exposure
57

Open Questions for Proactive Agent
When is the right time for proactively
interrupting?
How do we know the help was useful?
What should the agent keep, forget, or never use?
How does it act safely?
Are always-on agents affordable, and for whom?
Whose agent is it? A platform's agent may carry
certain incentives (e.g., engagement, purchases)
Bystanders effect: the people in a user’s chats,
calendar and screen are observed too.
58

Congrats on finishing CS329Z : )
