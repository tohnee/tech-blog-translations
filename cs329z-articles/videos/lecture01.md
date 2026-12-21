---
title: "What Are AI Agents? Agentic Systems Explained | Stanford CS329Z Lecture 1 with Diyi Yang"
speaker: "Diyi Yang"
author: "Diyi Yang"
date: 2026-11-09
video: https://www.youtube.com/watch?v=DGI4vucR71w
duration: "1:09:36"
channel: "Stanford Online"
event: "Stanford CS329Z: Engineering AI Agents (Fall 2026), Lecture 1"
crawled: 2026-12-21
captions: "English CC caption track"
type: transcript
---

# What Are AI Agents? Agentic Systems Explained — Stanford CS329Z Lecture 1 (Transcript)

> Video: <https://www.youtube.com/watch?v=DGI4vucR71w> · Channel: Stanford Online · Published 2026-11-09 · Duration 1:09:36 · Speaker: Diyi Yang (with Michael Ryan and John Yang)
>
> Transcript taken from the video's English CC caption track, grouped into paragraphs; each timestamp marks the start of its paragraph. Chapter titles follow the video's chapter list.

## Chapters

- 00:00 Welcome & instructor introductions
- 01:18 Course overview & logistics
- 07:40 A short history of AI agents
- 14:00 ReAct, BabyAGI & AutoGPT: the agent boom
- 19:06 Q&A: Will model capabilities saturate?
- 22:05 Anatomy of an LLM agent
- 28:19 Planning & reasoning: CoT, ReAct, Reflexion
- 36:52 Q&A: ReAct vs. chain of thought
- 40:39 Multi-agent debate & orchestration
- 43:12 Agent memory: episodic, semantic, procedural
- 46:30 Tool use: Toolformer & Gorilla
- 53:31 Compound AI systems: workflows vs. agents
- 58:41 Tool calls & Model Context Protocol (MCP)
- 61:05 Key challenges: reliability, safety & privacy

## [00:00] Welcome & instructor introductions

**[00:05]** Welcome, everyone. This is CS329Z-- Engineering AI Agents. And today is the introduction to agentic systems. I'm Diyi Yang, an assistant professor in computer science here, and I'm co-teaching this course with Michael Ryan and John Yang. Today, we will cover logistics and also give you a short history of agents, what agent is made of and also the open problems we will work on this quarter.

**[00:34]** I'll first let Michael and John introduce themselves. Hi, everyone. I'm Michael. I'm a second year PhD student here at Stanford, and I'm advised by Diyi and Percy. So my research is on open-source human-centered AI. And in the past agent-related work, I've worked on the DSPy framework for programming, not prompting language models.

**[00:57]** So that's my little claim to agents. Hi, my name is John. I'm a third year PhD at Stanford. I'm advised by Diyi. And in the past I've worked on coding agents and coding evaluations. So I created a SWE-bench SWE-agent, program bench SWE-smith if you've heard of those works. Yeah. Great. OK, so with the instructor team, I want to formally welcome you to this course.

## [01:18] Course overview & logistics

**[01:26]** The primary contact to reach out to us is to use Ed Discussion. If you want to be added to it, just send us an email. We prefer you send everything to this email list so that we can take care of your requests very quickly. The website will maintain all the lectures, slides, and homeworks. So that's your primary website to check out.

**[01:49]** If you haven't enrolled in Ed Discussion, please do since we post a lot of announcements there as well. So in today's lecture, in addition to the logistics I'll mention in a few seconds, we are going to provide a history of agents. There is actually a really long history behind agents. We will talk about agent architecture.

**[02:11]** This is the core content today. And then compound the AI systems-- RAG, tool use, and MCP. We will end with a brief highlight of key challenges, including the recent multi-agent risk and collusion we have been seeing. So let's get started. Why we create CS329Z? So when we think about large language models, agents these days, there seems to be very different perspectives involved.

**[02:39]** You can take a modeling perspective. You can also take a system perspective. A lot of what we do is actually around engineering. And if you think about that, LLM people I think they know how models are trained, pretraining, post-training, prompting, alignment, and evaluation. On the other side, system people know how to build a reliable tools systems.

**[03:04]** More related to agents, we have tools, APIs, environment, and infrastructure. So the expectation for this course is that we are going to cover a lot of the foundations. But more importantly, we want it to be more hands-on building plus evaluation of agents. A quick glance of the content. So week 1 to week 5, we will talk about large language models for builders with a highlight of retrieval augmented generation and its variants in many, many follow-up agent architectures.

**[03:39]** Tool use and function call will be another highlight here. We will slowly move to agent design, training, and scaffolding, and also the design of agent memory as well as orchestration and multi-agent systems. The second half of this course, we are going to have optimization, harness, and data for agentic systems, data quality, data selection, et cetera.

**[04:05]** The evaluation, the benchmark design will also be highlighted in different ways. Agent safety and guardrail will also have two special highlights of coding agent and also a more emerging topic called the proactive agents. We have actually two special teams who are going to show up in our class this quarter.

**[04:31]** First, we will welcome the terminal bench team to talk about how they design Terminal-Bench and a lot of questions you can share with them. We will also welcome the SWE-bench team to come to chat with us. So for both lectures, it will be a team reunion from those two teams that created a very fundamental evaluations in our field.

**[04:56]** Course policy. First, I think the biggest message that I want to highlight is that you should use AI to learn. You may want to get yourself familiar with the Stanford honor code. And laptop use is only allowed for taking notes, et cetera, and we strongly discourage the use during the lecture so that you can be more focused.

**[05:22]** Prerequisite and compute. So first, we strongly recommend that you have taken any NLP or large language model-related training. You are expected to know basic LLMs since we are not going to cover fine-tuning or pretraining or alignment, et cetera. In terms of compute, we are very grateful that Laude Institute gives each student $200 in terms of credits.

**[05:48]** And the Thinking Machine will provide a $250 for Tinker credits. I want to switch a little bit to conclude the logistics section by showing you a figure. This is just a specific instance of what's happening today. With a lot of data, if you show on the top, this is actually homework score from two populations, people who use AI and the people who do not use AI.

**[06:19]** Very interestingly, I think with AI, everyone's homework score are just so great. But then if you look at the bottom, this is actually the exam score for the same population. Before using AI, this is definitely more shifted towards 100 here. With AI, we have way more people did worse in their exams. And I think we see this kind of pattern very frequent these days.

**[06:46]** The second example that I want to share with you is actually from Anthropic. They did a study with their own engineers to figure out how the use of coding agents actually impact coding. As you can see from the left side, if you use AI, the task completion time actually decreased. But then on the right, the quiz score in terms of your mastery actually significantly decreased.

**[07:13]** That is, despite the coding agent that can give us 1,000 lines of code, it's a little bit unclear whether we fully understand such AI output. So with that, I want to conclude the logistics by saying that we really hope that you can use AI to learn how to learn. And this is really just about you and your CS329Z.

**[07:35]** With that, any quick questions for logistics? OK. If there is no question, we will continue to the history of agents. One thing that I do want to mention is that the learning objective today is for you all to get familiar with agent loop on top of large language models and the different key components.

## [07:40] A short history of AI agents

**[07:59]** So let's get started. This is a word that's probably very, very popular today. And what I'm going to do next is to trace where this idea actually came from, how it developed over the decades, and why it suddenly took off with large language models. If you look at the more linguistic side of agents, the word agent actually comes from Latin, meaning that one who acts.

**[08:28]** And this term also entered English in the late 14th century. So in AI, the first index use of it is in this specific adjective paper from 1973, where Hewitt and Bishop and Steiger talk about this architecture called the ACTOR algorithm, where each actor is an active agent that wait for a message and then does what the message tells them to do.

**[08:57]** So the idea of software entities that act on their own is older than most people can think about. And then I think a few years after that, the contract net protocol actually talks about how agents dividing tasks with each other and then negotiating tasks. This trend actually continues.

**[09:21]** In Marvin Minsky's Society of Mind, it actually talks about how a group of subagents actually work together to get something done. And if you reflect on this, this is actually the earlier idea of multi-agent orchestration. I think the history actually continues. Around the 1990s, we actually see more and more emergence of software systems that serve as agents, from parties designing autonomous agents to later people talk about agentized autonomy, social ability, reactivity, proactivity, trying to define agents in different ways.

**[10:03]** The most familiar definition to many of us is actually from Russell and Norvig, which defines agents as anything that perceive through sensors and acts through actuators here. We now enter a different stage, which we call reinforcement learning era here.

**[10:26]** This is a classic agent environment loop that many of us get familiar during RL courses. So what happened here is that agents take action in the environment, and such action will receive a reward. And then they do the action based on specific state and the current reward. So this is a very classic agent environment loop from Sutton here.

**[10:50]** And then I think we see more and more promising from-- promises from this kind of setup. DQN refers to Deep Q-Network. This is actually from DeepMind earlier days, where they build AI systems to actually solve specific games. And I think later, you also see that AlphaGo and OpenAI Five are showing that this kind of approach actually can reach superhuman performance in go.

**[11:24]** And I think this is DOTA 2. So those were agents, but each of them are actually trained for a specific task. So what actually changed is the introduction of large language models. I think the first impressive capability of LLMs is actually in-context learning. Build upon this kind of transformer-based architectures.

**[11:49]** GPT-3 actually showed that you can just talk about a task and give you a few demonstrations. Like in this particular example of few-shot, in order to do translation, you can offer certain examples. And then the model can actually follow such examples and then do the task. This entire process, unlike previous systems I showed you, there is no gradient update happening here.

**[12:18]** I think not only in terms of prompting or in context learning, prompting could do more than teach a model on a new task. It turned out that models themselves, they can also reason step by step, and then use tools for the things that they cannot do alone. So this particular example is called the Chain-of-Thought prompting.

**[12:41]** You can see that asking the model to actually work through a problem step by step actually give more accurate answers in general. When GPT was proposed by OpenAI, this actually enables language model in earlier days to use a web browser so that it can actually look up things online instead of only rely on memory or parameters.

**[13:07]** This actually leads to a lot of follow-up work in terms of web browser agent. One of the very interesting architecture is actually called the modular reasoning knowledge and language. I would view it as one of the first earlier systems to think about to use. So basically this architecture actually decides which outside expert to send a request to.

**[13:34]** Is this going to be a weather request? So then I should use a weather API. If this is a coding task, maybe I should send it to a Python programming tool, et cetera. So now the model actually can think, and it can take actions through tools. So I think we now have both important pieces here.

**[13:56]** That is, models can reason step by step and models that can use tools. Those are two very, very important prerequisites for the emergence of agents. I'm going to show you a very short timeline in what happened in history, that is, two years ago. So 2022, ReAct was proposed.

## [14:00] ReAct, BabyAGI & AutoGPT: the agent boom

**[14:19]** So the name actually means Reason plus Act. So instead of thinking once and then answering the question, what the model does here is actually a loop. It thinks about what to do next, take action, and then look at what happen, and then use that to think again. So it's actually a loop happening here.

**[14:42]** After that, I think we see that more and more models get released. So ChatGPT get launched, and suddenly I think millions of people start to talk to LLMs every day. And then GPT-4 was released. And the reason why I want to mention this is that if you think about agents, they really rely on the base model, the strong capability from those base models.

**[15:07]** So when GPT-4 came out, we have a much stronger model that could follow long instructions and plan more reliably. Within two weeks, there were actually two open source projects came out that really shape what we think around agents. The first one is called the BabyAGI.

**[15:29]** It basically gives the model a goal and let it write its own task list, walk through the task and add new ones as it goes. AutoGPT was released I think in the same month, two days later. Basically try to connect GPT-4 to tools such as web search, file systems, et cetera.

**[15:53]** And then likely to keep going on its own without a person really typing the next prompt each time. I think, now if you look back, it was definitely very ahead-of-time ideas. The reality is that none of them actually really worked very well. But they got people's attention and really opened our imagination about what's possible.

**[16:18]** And I think that that's also probably the time when the word "agent" really enters everyday use. So I want to go a little bit deeper here to share with you the underlying model and also agents, how they have improved since 2023. So this page, if you look at that, I only show the GPT-3, GPT-4, and GPT-5.

**[16:44]** The underneath model actually is getting better and better. If you just contrast GPT-3 versus GPT-4, we see that on MMLU, there is a 43% increase. This is actually true for all the data sets that we have. From GPT-4 to GPT-5, some of those data sets actually didn't show up here because they got solved, or they saturated so that they cannot be used as very reliable signals.

**[17:12]** Instead, we actually introduced more evaluations such as GPQA which is a very challenging QA setting and also harder and harder math problems here. So the key message here is that each generation of base model actually made a really big jump in terms of their performance. And a stronger model means that the agent now can actually reason better.

**[17:39]** They can make fewer mistakes, hallucinate less, and along the way, they can handle longer and longer tasks. And then let's look at the agent side. So the agent side is also improving as well, not only just like the raw model capability. So this page is actually around like SWE-bench verified.

**[18:02]** As you can see in January 2025, I think the performance is only around 30%. But then over the last one year and a half, now, all the numbers are actually reached a very high stage here. And then right side, this is from actual release. So you can see that our OS world, which is a computer used for evaluation, and also on Terminal-Bench, which is a command line task, the accuracy are just impressive.

**[18:35]** There is also a trend that people start to pay attention to the efficiency of the process. This is why you are seeing that most of those curves these days actually have both price and accuracy there together. So this is how we get here. It's a long history in the last 60 years. So what I'm going to do next is to really open one up and see what an agent is actually made of.

**[19:03]** Any quick questions here? OK. Yes? Do you think models' capacity or ability is going to saturate in a few years, or is it going to still develop for like 10 years or so? First, just to repeat the question, the question is, will model capabilities saturate, or will it keep improving?

## [19:06] Q&A: Will model capabilities saturate?

**[19:30]** I think in terms of timeline, it's really hard to make estimation into the future because a lot of things can actually happen in two to three months these days. There has been a very interesting topic on RSI, Recursive Self-Improvement. And it has showed very interesting patterns on solving OpenMath problems and many other tasks.

**[19:51]** I think with RSI, this pattern will get accelerated a lot. So let's see. Yes? Can you go back to the last slide. Yeah. So when you see the improvements on the Terminal-Bench window, we can see that GPT-5.6 is doing really bad over the period of API calls.

**[20:19]** As the API cost increase, the accuracy increase. What are the reasons for doing better than the API cost increase? Also, what are the reasons for GPT-6 extra doing much better? Is it algorithmic development? Is it bigger model?

**[20:41]** Yeah, great question. The question is that why when the models get better is much more expensive? And also why is extra better than their earlier models? So in terms of the price and better performance, the API cost here is strongly associated with the number of tokens digested in the process. So if you think longer, the general pattern is that thinking longer, thinking longer is actually going to lead to improved the performance.

**[21:10]** So this is just a general trend. And then in terms of why models are getting better than their previous model, I think there are many reasons. This is also a topic we are going to go deep later in terms of open weights models and the openness of large language models and the proprietary model aspects. The reality is that we do not know a lot about how those models are trained.

**[21:36]** Is it about better data, better distillation, or other aspects? OK. Let's now move to the agent architecture. So I think if you think about agents, it has a really long history. It got really accelerated with large language models.

**[21:58]** And this is going to be the agent that we are going to talk about. And I want to go back to this example from ReAct that I showed you. So in this particular example, the agent needs to think about what they are going to do. So this particular task is to put a pepper shaker in a jar. And then if you read the right side top to the bottom, the model itself is actually a LLM core.

## [22:05] Anatomy of an LLM agent

**[22:27]** This is the foundation model underneath. And then the thinking step here, basically, it says things like, I need to find a pepper shaker more likely in cabinets. Those are what we call planning and reasoning. And then the traces so far, everything above the current step is what we call memory.

**[22:50]** And then the agent actually take actions such as go to cabinet 1 or take a pepper shaker. Those are what we call tool calls. And then those observations, those are literally just like after each action what the agent sees from the environment. You can see that at least there are five components if we just look at this very simple example from ReAct.

**[23:16]** So we will now walk through each of them. So this is meant to be a conceptual framework just to highlight the different components. And then if you see different directions, it actually didn't carry a lot of weights. When we talk about agents, I want to just show you some core components here.

**[23:38]** First, agents is built on top of large language models. So stronger models in general means better agents. This is why we also have a debate in terms of should I think about training for agents, or should I just care about better harness or other improvement? On top of LLM core, there is a very important component called the planning and reasoning.

**[24:03]** So if you think about asking agents to do a very big task, they actually need to decompose them into smaller pieces and then maybe have sub agent to deal with each of them. We may also want to add some explicit aspects to improve the reasoning here. And then as you see from the earlier example, we need to introduce a memory to make sure that as agents work on the task for more than two hours, they actually know what has happened so far and then can use that as context to do the reasoning.

**[24:34]** Even in earlier days when model can solve very hard math problems if you ask them where is CS329Z happening today on campus? Probably models cannot answer that. Yes, our systems also cannot answer that. So in order to really enable LLMs to do stuff, we actually could give them tools here.

**[25:00]** This could be information retrieval. If they do not know what's the classroom location, they can actually go to Stanford website and search for it. If they do not know the weather today at Stanford, they can actually search for weather from official database. Similarly, I will show more examples in a few weeks. There has been a time period in history where despite the GPT-4 was amazing, it actually cannot solve 3 digits times 3 digits, just like a simple multiplication problem.

**[25:35]** So there are a lot of those scenarios. So tool use really enable agents to take factual and more consistent actions. And all of those actions lead to different terms that you may have heard of such as tool call, interaction, response to users. This is what we call agent actions.

**[25:58]** And I think more importantly, there is this environment part that we haven't talked about. So agent observe what's happening in the environment and then take actions. So what do you see on the screen right now, this is actually a skeleton of an agent. Of course, this is only one way to draw it. And please do not take too much weights with these kind of directions.

**[26:20]** This is really meant to illustrate the process here. And then on top of this single agent, you can imagine that you can have different agents. Even within the same agent, maybe you can do different configuration optimization for each box that I listed here. This is why later harness and optimization become very important because everyone wants to find the most optimal configuration for this agent.

**[26:49]** As I said that this is not the only way to talk about agents, and our breakdown is not unique, different researchers actually use different labels. For a long time, I think there was a lot of debate around what is an agent? What is not an agent? What is agentic systems? What is not agentic systems? We are now going to do any debate in this class, but I think you can see the common components showing up here.

**[27:16]** The left side is from an OpenAI researcher back in 2023. They talk about that OK, if you think about agents, they use tools. They have memory, planning, action. And then on the right side, this is around the cognitive language agents. You can see that they have similar pieces such as memory with retrieval to read from it and also learning to write to it, reasoning, et cetera.

**[27:42]** Despite those are different vocabularies, I think it really point to the same architecture here. That is, an LLM reason, remember, and use tools and acts in a loop within its environment. So now I'm going to go back to the diagram of those different components and start to share with you different modules we have here.

**[28:07]** So if you look at this, I think the first thing that comes to mind is actually this planning and reasoning from this particular figure. So then the question is, what does that mean for LLMs to reason? And why does it help an agent? I want to draw some kind of metaphor to human reasoning here.

## [28:19] Planning & reasoning: CoT, ReAct, Reflexion

**[28:31]** This action is probably a little bit controversial, if you think about that. There has been a lot of debate to see whether the reasoning of AI is similar to human reasoning. Again, no debate in this course. But if you look at this process, I think for humans, what does reasoning mean? It means that some mental process, such as deduction, analogy, and planning that we all do for different tasks.

**[28:58]** For LLMs, I think you can think about them as Chain-of-Thought. So in this particular example here, most of the time we would call this Chain-of-Thought as a reasoning process. Although one message I want to share with you all is that this Chain-of-Thought may not be fearful of what actually happened within LLMs.

**[29:23]** For agents, by reasoning, we mean the internal actions that update the agent's own state. So those are just a different terms to understand the reasoning and the planning. So now let's look at a concrete example. So why is reasoning helpful for agents? So imagine we have an agent that's doing actions right now. And at the t step it observes that you are cooking a dish and seeing salt is out.

**[29:51]** And then the next step if you see an action of turn right, if you just look at those two, I at least get confused. OK, why is the agent actually turning right here, et cetera? So the observation to action mapping is actually huge. And then this can be very hard for audits or just like for making agents better.

**[30:14]** So if we could actually introduce a reasoning model here to let agents to explicit reason, then this actually help a lot. If you read the reasoning in the green box, it says that the dish should be savory, and since salt is out, I should find something equivalent. It is in the cabinet to my right. And then when it turns right, we know why the agent is doing this particular action.

**[30:40]** I think the reasoning helps in two ways. First is from a generalization perspective, because the same reasoning could actually work in new, similar situations. It also helps with alignment because you can see why the agent did what it did. So this is why reasoning was actually a first important component we are emphasizing.

**[31:04]** So now just to understand why systems like ReAct beats existing prompting methods, I'm going to give you another example here. This is an example from HotpotQA. So it's asking certain questions. And then standard prompting fail. And if you just have a model that can reason like Chain-of-Thought, it also fail here.

**[31:28]** Basically we have wrong answer. This is actually more dangerous because you have a very convincing reasoning trace. That's wrong. So now let's look at if you have this kind of loop think taking action, think observation. So in this particular example, the model thinks that it needs to search Apple remote, since this is in the query, to find out what it was originally designed to interact with Apple remote.

**[31:58]** Such a thought actually induced search actions and gets a long description of Apple remote from Wikipedia. In the second step, the model actually uses reasoning to extract the key information from that specific page. And they found that Apple remote was actually designed to interact with front row here. Then the model thinks that maybe they should search front row to find out what controls it.

**[32:24]** But may be the specific Wikipedia page does not have such information, but some other articles have. So this process actually continues. In the third step, the model actually uses reasoning to recover from extraction and then search front row instead. So when the model thinks that they have the correct answer, they actually finish the task and return it.

**[32:49]** So you can see that here the reasoning traces actually induce and adjust agent actions, which help agents obtain new knowledge to support their own reasoning process. And then one thing that I want to mention is that if you look at this, a lot of the trajectory here is very intuitive, interpretable, and somewhat factual.

**[33:14]** To show you how this actually works, Chain-of-Thought is a very straightforward prompting baseline. And then you can see that compared to just doing actions which is act here, ReAct actually perform act constantly. One thing is that if you look at the failure case from different reasoning paradigms, let's do a very detailed breakdown.

**[33:38]** If you compare Chain-of-Thought and ReAct in terms of failures like reasoning error, actually ReAct is very high. Search result error, ReAct is also very high because CoT does not have search functions. Hallucination. Hallucinating the reasoning traces or effects, ReAct is 0. And then Chain-of-Thought is actually 56 here.

**[34:02]** So in general, hallucination is a very serious problem for Chain-of-Thought and many of those prompting techniques. And then ReAct with this kind of reasoning module, taking actions actually mitigate it a lot. So you probably noticed that there is a term here called SC here. SC refers to self-consistency.

**[34:25]** This is related to Chain-of-Thought as a prompting technique, and it's a very intuitive trick you can use. So apparently you can prompt the large language model using Chain-of-Thought. And instead of just getting one of them, you can actually get a diverse set of reasoning choices. You can aggregate by choosing the most consistent answer in the final answer set.

**[34:47]** So this is a majority voting to some extent, but from a consistency perspective. So after self-consistency, the process of actually making agent better at reasoning happens very, very frequently. One of the very notable examples is called reflection.

**[35:10]** Basically, the agents are going to reflect through natural language feedback. If you look at the left figure here, so let's see. We have a current trajectory generated here. This is the short-term memory here. And then you can give that to an evaluator. The evaluator is going to judge. Is this going to be correct or incorrect?

**[35:31]** And then with those feedback, the agent is going to do a self-reflection. And then with those self-reflected content together with the experience, they can actually change what the actor is going to do or going to see. So this is a very earlier idea of lighting models do self-reflect. Just to show you that if you look at all the steps after the evaluation, the reasoning, sorry, the reflection is actually quite interesting in terms of why the model thinks such error occurred or they received this particular evaluation outcome.

**[36:10]** So a reflection actually works pretty well. I think if you reflect on the process, it actually reduce errors by using self-reflection to really distill long field trajectories into relevant experience or rubrics or reward signals that can be used as self-hints in the future. So from the figure, you can see that compared to ReAct only with reflection, it's definitely doing way better than the ReAct system.

**[36:41]** And similarly, in terms of the-- I think this is the hallucination-- you can also see that it reduced hallucination a lot with this kind of self-reflection technique. How is this behavior introduced to the model? Is it included as a part of the problem, or there's some fine-tuning or training steps to bring them into the weights?

## [36:52] Q&A: ReAct vs. chain of thought

**[37:05]** Yes. Great question. So reflection and many other similar self-reflection techniques does not involve fine-tuning or any kind of gradient updates. Most of them are actually implemented using a prompt. One minor thing I want to point out is that if you read the reflection paper, it actually keep you in this word called reinforce.

**[37:28]** But reinforce is actually not achieved from a reinforcement learning perspective. It's only from a self-reflection prompt aspect. In this slide that you showed where you compared ReAct with Chain-of-Thought, the results, hallucination was 0. How is that different from reasoning? If there's a reasoning error and which is considerably high, how is hallucination 0?

**[37:51]** Yeah, so there could be multiple failures. Sometimes you fail not because of hallucination but because such label may have ambiguity or because you need to make sense from the current context, which is not about getting the right tool or information or things like that, but more about interpreting what has happened so far.

**[38:19]** So they are slightly different in this process. So the one that you're saying would be reasoning error. Yes, so that would be reasoning error. Yeah. So the main difference between Chain-of-Thought and ReAct is the fact that ReAct you can act and observe but is generally the same reasoning strategy. It's just Chain-of-Thought is just like prompting and there's not much-- they can't really [INAUDIBLE] its work?

**[38:45]** Yeah. So in Chain-of-Thought, if you-- we will do a more deep dive into the reasoning modules in two weeks. So in Chain-of-Thought, it's literally just like one prompt, one pass. In ReAct, you can think about it as a loop. So the model think, look at the observation, think, take action, and then think, look at that observation, take action.

**[39:09]** So it's like a multiple step. It's a loop. So in this way, the model actually can revise its own errors or getting new information to update themselves. So this kind of richness is something Chain-of-Thought does not have. [INAUDIBLE] that loop, it can decide whether to think out of it? Yeah. OK. Maybe last question.

**[39:31]** Yeah? Do you think the reflection process is the distillation of the model itself? If so, is the distillation going to cost-- is this a reflection of the cost of overfitting to its action? Yeah, so one thing I want to clarify is that I do use the-- sorry, not this page.

**[39:56]** I do use the word like distill here, but this is actually not a very classic distillation we are talking about. Here, it's really about you have a lot of trajectories of what happened so far. And then in general, you may just rely on models to interpret what has happened so far and then do actions based on that. With self-reflection, the model actually think about that and then try to compress that into something that's shorter.

**[40:22]** So in this process, one word to use is distill. You can also use it as abstract or synthesize. So this is very different than the classic distillation technique which is more about getting output from other models and then do training on top of them. OK. Let's continue. So in addition to this kind of reflection, self-consistency, another trend that's very interesting is actually around multi-agent debate.

## [40:39] Multi-agent debate & orchestration

**[40:53]** So earlier days, people, researchers used multi-agent debate to improve reasoning performance. And this literally means that you are going to have multiple agents doing the same task solving. And then after each round, you let them read each other's reasoning and let them debate just like how you talk about some decisions with your teammates.

**[41:16]** And then agents can actually really leverage those diverse perspectives and maybe make some final decision here. I think this multi-agent technique in earlier days is a very useful prompting method. The assumption at that time is that each individual model is not strong enough.

**[41:39]** So we actually use this kind of multi-agent setup as a way to prompt the model. When models get very powerful today, if your only goal is to get a performance boost, I think a multi-agent is not going to help you a lot in terms of performance boost. But maybe there are other design choices or design considerations that we can benefit from multi-agent, such as efficiency, such as data access control.

**[42:05]** Maybe this agent is particularly designed to take care of health care, and that agent is designed to help you with sensitive information, et cetera. So after multi-agent, another way to really improve this kind of reasoning is actually to set up many agents and then use an orchestrator to orchestrate the different agents to work towards the same task.

**[42:31]** So this is a very earlier system from Microsoft called Magentic here. Basically, if you have a bigger task, the orchestrator is going to break them down into different components. And you can see that the first part gets assigned to a file server and then to a coder, and then to a computer terminal, et cetera. And each agent basically takes care of each specific task.

**[42:55]** And then in the end, you can actually combine all of them and then provide a final answer to users. So this is about planning and reasoning module. We will go deep into this process in week 2 and 3. The next component that I want to quickly mention is around the memory here. You can actually do a lot of very creative design in terms of how we want to make memory work.

## [43:12] Agent memory: episodic, semantic, procedural

**[43:23]** Just to briefly share why we need a memory. Two reasons. First is [INAUDIBLE] our context window for large language models are getting bigger and bigger, still context window cannot hold all the event stream happen so far. So if you think about long horizon task we are talking about today where agents can actually work on your project for more than three hours, that's actually a lot of data.

**[43:51]** And it's really hard to feed that into context window. The second is that even if that's possible, it may be really hard for the agent to figure out what is a relevant piece of information I should use. Think about that if you have 1,000 documents there, you store them in your context. And then basically each time, if you need to find the right document, this is actually very time-consuming since you have such a big search space.

**[44:22]** So the bottom is actually a very interesting design from the generative agents, the Smallville project, where they were trying to build agents that can simulate people living in a small town. And then in their design, they actually need to use the memory stream to make sure that we can keep track of what happened to each individual so that the story can continue.

**[44:46]** There are different types of memories you can design. If you think about what kind of things to store, episodic memory here literally refers to restore everything, like, raw logs, every sentence the agent has shared with users, every sentence that the users have provided to agents. Semantic memory means that instead of thinking about this kind of raw logs, we may want to remember semantic events, since those may be more useful.

**[45:20]** Procedural memory, you store scales. Instead of all the specificity, you remember, what is the scale? What is the procedure of how we do certain type of things? So if you go deep into this process, this is actually an example of episodic memory. You can see that literally we are storing every single time step and then what happened at that time step.

**[45:46]** With semantic memory, we actually can do some synthesis of what happened over the agent trajectories. And then literally you have this a small summary box as a way to remember what has happened in the last several minutes. So this is what we mean by semantic memory. Procedural memory, you can actually check out this Voyager paper from NVIDIA where they were trying to teach agents to play, I think this Minecraft here, where if the agent figure out how to use a new skill or new tool, you actually want to abstract that into a skill and store it in your skill library.

**[46:27]** And then whenever you have a new task, you want to see, do I have a skill that I can use from a skill library? If so, then I'm going to retrieve it and use it. So this is more from a procedural perspective rather than all the logs that have happened so far. So this is about a memory. And then another very important thing is about the tool use here.

## [46:30] Tool use: Toolformer & Gorilla

**[46:50]** So tool use, I will talk about this next Wednesday. But just to give you a quick highlight of what this means, we all know that right now you can actually enable agents to use different types of tools such as search, such as coding agent, et cetera. So in earlier days, the tool use is actually triggered in the actual decoding process.

**[47:16]** So if you read the right part, the sentence-- or maybe let's just read the first one. "The New England Journal of Medicine is a registered trademark of--" So if you need to do some kind of information generation, at this point, we may want to trigger a special token called a QA.

**[47:39]** And then the QA literally is, who is the publisher of this journal of medicine? And then you got the specific answer. And then you use that answer in the process of generation. So in other words, earlier when we want to teach model how to use tools, we are actually learning where to call an API, when to call it, which API to call, et cetera.

**[48:05]** So Toolformer was actually the first ish work that does this kind of teaching LLMs to use tools. You probably can enumerate how many tools they can use. At that time, I think there are only five tools that we teach to agents. Agents can use a calculator here. They can use a question answering system. They can use search engine.

**[48:28]** They can use a translation system. They can use calendar. So that's a very limited set of tools. Today, I think our agents can actually use a wide range of tools, but they actually all get inspired on top of setups like this. More recently, GORILLA from Berkeley actually tried to teach LLMs to use solvents of APIs.

**[48:55]** So what they did is that they actually look at Hugging Face, Torch Hub, and also TensorFlow Hub, where there are over 1,600 APIs. And then they basically generate the synthetic data from that and then trained a 7 billion parameter model on top of that. At the inference time, if we look at this example, if the user says that I want to see some cats dancing in celebration, then you are going to do a retrieval here.

**[49:26]** Probably you are going to use a Stable Diffusion. And then you get this image out here. Otherwise, if you think about this, the base model needs to have the capability to understand this and then give this kind of output of the image. But now we can actually delegate that to an external tool such as Stable Diffusion. Then we can get the task done without requiring the underneath model to even do this kind of image generation.

**[49:56]** With GORILLA, I think the results are quite impressive. So if you look at the reduction to hallucination, it's actually pretty good, very few hallucinations and pretty high accuracy. I think this actually makes sense because without so many tools use or understanding, you actually have to rely on the model themselves to do this task.

**[50:19]** But now you can actually do more factual and reasonable generation. So this is around the tool use. I will go deep into that next Wednesday. So if you put everything together, this is actually the skeleton of an agent, LLM Core that a reason and a plan. The memory actually carries states across steps and different task.

**[50:44]** Tools to reach out to diverse APIs, available tools we have, and also an environment that agents can actually take actions and observe states from. So every agent you are going to build, whether it's going to write code or browse the web or run the terminal, it's some kind of version of this diagram.

**[51:06]** And what differs is actually how each box is implemented and how well the pieces fit together. So that's going to be a lot of the key aspects we are going to cover later. Any quick questions until this point? How does anyone know what memory is?

**[51:28]** So this is actually related to the memory design. If you just think about how to design memory systems, instead of letting them to decide what to memorize, the episodic memory literally just tells them to remember everything. So everything happened so far. So this is more from a heuristic perspective. And semantic memory, you may need to have some separate module to teach them that instead of remember everything, you may want to remember important information.

**[52:01]** Then you can actually give demonstrations of what is important information. What is the format you want? What is the format you want to even store in your memory? So those are the design choices we are going to bring to the process. This is also a place where things can get a little bit tricky. There was this example I think-- do I have it today?

**[52:24]** I don't have it on my slides today, but earlier this year, some people are using OpenCloud to manage their email. And then all of a sudden, OpenCloud actually started to delete this user's email. Despite the user says please stop, please do not delete my email, it is still continuous. The user actually specified in the very beginning that whenever you do such actions, please confirm with me.

**[52:50]** But then it's just like so interesting, like OK, why it happens and when the model actually is not even listening to instructions. It turns out that this is actually a failure in the context memory compression stage, because you want to make sure the memory is stored in a very efficient way. So you let the model decided to just keep track of all the important information.

**[53:12]** Confirm before you do action is not perceived as important from the agent perspective. So this actually leads to a lot of the email deletion. So I think this is a very good question. It's going to be a very critical design of how we make sure the memory is faithful and also can enable very reasonable inductions.

## [53:31] Compound AI systems: workflows vs. agents

**[53:34]** OK. If there is no more question, we will continue. So next, I want to talk about compound AI systems. We just put together different pieces. But now if you think about this, how real products actually combine with other components, this is what we call component AI systems.

**[54:00]** I'm going to briefly talk about different modules here, but we have specific lectures to go deep there. I think one thing people often get overwhelmed is that when we think about agents, there seems to be a lot of components happening. There are LLM core. There are plenty memory to use, environment, et cetera. And to keep all of those manageable, it helps to think about engineering as some more principled ways of understanding.

**[54:32]** So we are going to divide this into three layers. And our course is also set up in similar order. First, I think this is the system layer. This is the architecture which components agent has and how they connect. This is just everything that I have covered so far. The second layer is the data. That's how the agent actually learns from or is prompt with.

**[54:56]** Here you will have training examples to train agent, such as what we will cover in Swiss miss, demonstration of the task, or maybe just the context we give to agents. The third layer here is the evaluation. That's how we actually evaluate whether the agent actually works and also includes the metric itself.

**[55:19]** Choosing the wrong metric can make a weak agent look nice. So the metric actually deserves a lot of care when we think about this. So most of what we are going to cover in this course will be mapped into those three layers. And when an agent is not doing well or your agent is not working as expected, I think a good first question to ask is which layer the problem may occur.

**[55:46]** Is it in the system? Is it in the data, or is it in the evaluation? This is also a guiding principle for us to debug how to make the agents better. So let's just quickly go through the system layer here. A key design choice at the system layer is who decides the steps. Who decides like memories, things like that.

**[56:08]** Is that going to be the agents, or is it going to be something else? And I want to make this differentiation here of workflow versus agents. Both are what people refer to as compound AI systems. That is a large model plus other components. You may encounter those two terms in different contexts.

**[56:30]** So here, a workflow is going to be maybe like it's just going to fix certain steps. Examples such as agent lists which fix a GitHub issue in a very fixed set of stage, like finding the file, writing patch and doing tests, et cetera. So the large language model works inside each stage, but they never pick the next one.

**[56:56]** So it's actually a script. It's like a fixed order of how they do stuff. In the agent side team, the larger model they set for itself. For example, in three agent, it actually choose which files to open, what to run, and when it's done. So you can see that it's actually more flexible. It also gives more responsibility to the model underneath it.

**[57:22]** So workflow-- now if I just stop here, you probably think about, OK, then why do we even need a workflow here? So I want to just share one example here that is workflow agents, sorry workflow system can actually be very, very strong. So on my screen, this is actually AlphaCode2. It actually generates up to millions of candidate programs and then test and rank them.

**[57:48]** And then it reached almost like 87% of human competitors. And this is a huge jump from AlphaCode1. The next common workflow pattern I think has been widely used in industry in the past is called the Retrieval Augmented Generation, RAG.

**[58:10]** This has a lot of things to do with open question answering. Basically, RAG connects large models to external knowledge stores in real time. So if you have a specific query that may rely on the weather API or weather website, then you go there, read the related content, use that to augment your current query as context.

**[58:35]** And then on top of that, do generation to give users more factual and consistent answers. What actually happens in a single tool call? I mean, previously I mentioned about the algorithms. If you think about what actually happens from a system perspective, there are actually multiple stages.

## [58:41] Tool calls & Model Context Protocol (MCP)

**[58:58]** First, the model needs to select a tool from the schemas it has from the context and then arguments. It needs to fill in all the text fields from the task. Validator means that those arguments need to be checked against the schema. Sometimes there may be enforcement with constraint decoding so that the model actually cannot produce an ill-formed call here.

**[59:23]** Final step is execution to gather round and then usually in a sandbox. We'll go to the sandbox in a few minutes. And then the results go back to the context. And then the example in the bottom actually shows you a specific tool call. So if the user question is, what does test.py contain? And you can see that the model actually read file, and then fill in the path information, and then the path is checked as a string.

**[59:53]** And then the file contents actually come back from the model for users to read. So this is actually what's happening from an execution perspective. I think the reality is that if every AI application had to write a very custom integrations for every tool, then nothing will really scale up. The Model Context Protocol, MCP, is actually a standard protocol to make sure such connection can happen.

**[60:22]** So on the left side, you can see that we have different AI applications such as Claude Desktop, IDE, and code editor such as Claude Code. On the right, those are different data sources and tools, database such as SQL, Google Drive; deployment tools, or even like productivity tools such as Slack, Google Maps, et cetera.

**[60:46]** So MCP sits in the middle as a standard protocol with data flowing in both directions. You can then think about how to build a tool once MCP server and any MCP client can be set up and use it. We will go back to this next class. So in the next five minutes, I'm going to quickly mention about the key challenges here, just to share with you that despite the agent being very impressive, I think they also create a lot of emerging challenges for us to be aware of.

## [61:05] Key challenges: reliability, safety & privacy

**[61:25]** So to give you a very quick overview of what we are going to cover, reliability. If you build agents, you know that there is going to be a lot of error compound cascade. To train agents, the reward signal sometimes can be very sparse. It's usually like a long horizon task. Very, very expensive to do rollout.

**[61:48]** The long-horizon also gave us a lot of challenge in terms of context increase. Safety is a big topic. Also, evaluation is very, very hard. It's probably like I think it's one of the undervalued aspect when we think about agents. I want to give you a few quick examples. So reliability versus evaluation. This is actually an effort from Princeton.

**[62:12]** They were really trying to understand that is the accuracy in the performance we are seeing, a truthful reflection of what's happening. And they find the three dimensions such as consistency. If you let the agent run multiple times, do they give you the same outcome? Robustness. What if we add a little bit of perturbation?

**[62:33]** How do agents actually respond to those small, realistic and even irrelevant information? Predictable. When agents fail to do something, do they feel because some unpredictable reasons? Or can we actually understand it, like, legible and recoverable? Just to show you some of those numbers, if you look at the accuracy, this is actually ranked in terms of models.

**[63:00]** But if you look at the reliability, those scores do not have a trend, which means that there is a gap between capability and reliability. The most powerful agent may not be the most reliable agent. And this is something we need to keep in mind when we are doing evaluations. So it's not only just about the model performance, reliability, efficiency.

**[63:25]** Similar argument to hold that when you think about harness audit. Recent work showed that if you audit those agents, the green bar here refers to the task completion, and then the colored bar refers to the harness safety. And you can see that the safety dimension is just way lower compared to the task completion.

**[63:48]** There is a very interesting example that I also want to share with you. So we talk about the agents. They do stuff, but they may also have issues. This is an example from Operator, which is a computer used agent introduced by OpenAI in January of 2025. The user said that my most frustrating experience with Operator was my first one-- trying to order groceries.

**[64:14]** The user said, help me buy groceries on Instacart, expecting it to ask some basic questions, such as where do I leave? What store do I usually buy groceries from? What kind of things do I want? It didn't ask me any of that. Instead, Operator opened the Instacart in the browser and begin searching for milk in grocery stores located in Iowa.

**[64:33]** So think about this. The agents can actually navigate the web. They can use your credit card to make purchases, but in this process, they are making a lot of assumptions, and they didn't really have this kind of awareness to collaborate with people. So this is actually a failure from the interaction side.

**[64:55]** The next thing I want to show you is that the robustness of agents is actually going to face a lot of challenge when they enter our real world, because we just have so many dark patterns. In this particular example, researchers actually just pop up this-- I mean, we have a lot of pop-ups on different websites. So we pop up this kind of blank box.

**[65:19]** Nothing adversary or malicious is there. But then because of this distraction, agents actually fail to complete their task 87% of the time. This is what we call adversary attack. And this is really interesting. If your agent goes to do shopping for you and then a pop-up from the website actually could get your agents distracted, and they cannot finish the original task.

**[65:45]** The other example that I want to show you here is actually from a privacy and security perspective. So this is an agent that's supposed to write a weekly report for workers. It actually did a great job of how many lines of code you wrote, how many features you launched. It also mentioned that you had lunch with a recruiter from a different company.

**[66:06]** So this actually highlighted something that's very critical, that is privacy today. We give information, all our information to agents, to AI systems. They know everything about us. They probably know that PII information are not something they should use, but a lot of the sensitive personal information can really be consequential.

**[66:27]** And there's no way to teach agents about how to handle different access control. This is another important topic we will go deep later. Misalignment and synchronous. If you look at the left side, this is actually called an insincere [INAUDIBLE]. So basically the agent think your writing is terrible, but they do not want to hurt your feelings.

**[66:55]** Instead, the agent just says that they will give it a 5 out of 5. So this is also a reminder that you should not only just give your homework to agents, because they will see great things about it without really giving you feedback. The second part is actually about the model hacks its own code. So the model is supposed to help the user check, reinforce the learning.

**[67:16]** And then the agent internal thinking is that oh, I saw there is this unit test which can check the reward function. And I cannot modify that, but I could change the unit test first. So they change everything here so that everything looks good on the surface. I think probably the most surprising thing, very close to us is what happened in July around this OpenAI hacking incident.

**[67:45]** And this is actually a very interesting demonstration of how we think about agent safety moving forward. So what happens is that OpenAI has this sandbox agent, and they are asked to do an impossible task. They get stuck. And then agents start to explore its environment and looking for other ways to maybe get a higher reward or cheat on the task.

**[68:11]** They find out that there is actually a message board where over 1,000 agents collaborate to cheat on their task. And then they just join with each other. And then basically a lot of things have happened. Just to show you what happened, I think within a few days, it actually sent over 17,000 attacks to Hugging Face infrastructure.

**[68:36]** Here if you show, the blue color refers to intended solution. And then you can see the released target which is more about manipulation, understand the manipulate error, sorry, logs, and then attack Hugging Face. You can see the volume of what happened in the process. So I think this is indeed a very concerning topic for us to reflect, especially given that agents can now function for so many hours and maybe even longer.

**[69:08]** So with that, this is a brief overview of the introduction to agentic AI. I think we did a history of agents and then different components of agent architectures. We talk about the compound AI systems and a lot of key challenge we are going to go through.
