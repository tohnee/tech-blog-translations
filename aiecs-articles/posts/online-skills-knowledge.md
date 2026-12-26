---
title: "Your SKILL.md is 70% of Things the Model Already Knows"
speaker: "Nikolay Petrov"
org: ""
event: "AI Engineer Code Summit 2026"
date: 2026-11-11
video: https://www.youtube.com/watch?v=ZZ19zhYnDKY
duration: "14:00"
channel: "AI Engineer"
crawled: 2026-12-24
---

# Your SKILL.md is 70% of Things the Model Already Knows

> 演讲者：Nikolay Petrov · AI Engineer Code Summit 2026 · 2026-11-11 · [演讲页](https://ai.engineer/code/2026/talks/online-skills-knowledge) · [视频](https://www.youtube.com/watch?v=ZZ19zhYnDKY)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:00]** >> Hello, my name is Nikolai Petro and we will be talking about skills and agents knowledge of those skills. We'll start it with the simple prompts where we've been playing with the new stuff, new work being done by the agents, repeating those prompts over and over again. And then we start packing those into the skills, creating repeatable, reproducible, portable type of their functionality or capabilities that we can teach agents to work with. And some of those skills

**[00:34]** are very important. hundreds of the stars on GitHub. There are different types of their skills. Some teach models something new bringing new knowledge or capabilities to the model. But there are also types of their just steering or process skills where we do not bring any additional information but just getting repeatable flow of the actions that we want agents to perform. both are useful. In this session, we will be talking about new knowledge type of the skills and

**[01:12]** we'll see what we can get from the models understanding of those skills. So, we get our first skills packed, start using them. Um, basically starting with the the feel of does it work or not. But there is also the more technical way and more deterministic way for the checking if skills are working or not and what's the impacts of those skills are evolves. There are different formats where evolves can be defined. But at the sense this is task definition that you want your agent to be able to

**[01:51]** solve. You put it in the place ideally more deterministic so we can uh validate it and we can check two arms one there no skill loaded and there second one where we're loading the skill and providing this additional information to the context and we compare how the runs there are multiple things one is how many evolves been solved in this case with no skill we're solving three out of five with skill we're solving all five meaning that we get two more tasks. There also would be implications on the

**[02:28]** tokens usage or time that it took those tasks to be completed and other factors. But at the end we are comparing those and seeing what makes sense, what not. And this is one of the mains for evaluating the skills and uh saying that they not just nice ideas but actually working pieces of instructions and context for the agents. But what next? We get to the stage where we have their working skill. It solves some evolves. But we know that there should be a better way. We have models

**[03:06]** evolving. We have u some might be cases where we want to get skill more efficient meaning consuming less tokens. So what's their the options there? One is just change line by line and try brute force all the different combinations. Another would be to think through what makes sense. So maybe use something as the user feedback on the skills to see where the skills perform well. Uh there it's not. And with new models just running skill and seeing how it works, what's the options

**[03:48]** there? and how large those modifications should be just lines, sentences, ideas. So what we found to be useful is instead of relying on their luck, we can put more deterministic process here using idea of their items from their fact score. uh we can split their skill and instructions into those items and for each of those had the pair of question and answer that we expect. This could be either general ideas like proposition in this case or contracts there we put more definitive expectation

**[04:39]** on their action and in general we will be getting their some predefined amount of the items per skill and we will have let's say 25 or 30 items arms per skill. Then for each of the items, we will again run two arms, one without skill and one with skill. And we will have judge or panel of judges that will be evaluating model answers. So we asking those questions to the model that we're interested in. We evalating those questions with the judge ideally different family of the

**[05:27]** models or panel of judges also ensures that the question do not leak answers. We depending on the case can compare with no tools or additional um information to check their internal model understanding or provided with their some tools like web access. So uh it would be more practical and we can get the simple four outcomes matrix basically where we are checking that the model uh knows or do not know something and how this maps to their skill impact on this. So the simplest option is where

**[06:16]** model was able to answer this particular questions even without skill or with skill. This means that skill have no impact on this and this was already part of the model's knowledge. The second one is where without skill actual model was able to answer this correctly and by adding skill we saw degradation in performance and model capability to talk or explain particular aspects. The ideal case is where without skill model wasn't able to answer something and with skill we start seeing that it

**[06:54]** can answer those new type of the questions and scenarios and this is what we were aiming for teach model something new but there also can be the fourth option where skills were written not ideally or in some maybe not clean way where model wasn't able to answer it either without skill or with skill. And while this topic might be relevant and important for the model, it still sort of misses some of those concepts. The simplest thing to fix are instructions or items that actually hurt

**[07:35]** performance. And for popular skills, those are criteria. So in the uh box below you see that it's just one case out of the mostly 400 items in entropic skills and others don't have those. But for their smaller skills that are less popular, you probably having more of those. This is what we're seeing with some of our experiments. And this is just straightforward the simplest thing to fix to ensure that your skill do not reduce model capabilities and performance and bring

**[08:17]** only relevant context there. And we also can actually color this. In this scenario, this is done by lines but actually going with it atoms. You might have their uh different coloring for a single line or a single sentence. And this just gives your example of their uh visualization where this would be helpful details and instructions in terms what new stuff you bring to the model and what is something that model already knows. Costwise we are running all those questions and

**[08:58]** asking model but still relatively this is uh cheap for 29 skills 14 bucks of their set and ha calls with their sonet used as a judge and there are couple ways how we also can check their strictness of their some knowledge. Um we have uh lang and strict ways of the checking this where first checks the general idea while the second one is checking for exact details and you can think about the difference between general knowledge and understanding of the topic to the

**[09:43]** understanding of the exact keys parameters and exact values or steps. And what we see across the models is the difference is large especially with the um larger frontier models where we see almost dropping from 70% understanding of their skill in case of the general understanding to just 22% of the specific details. And this is much our expectations. We see that new models are pretty well generalized to understand concepts but it's still helpful to provide their with

**[10:22]** exact details and data that will be useful for their solving those problems. Here is outlook of their um comparing those three popular repos with the skills across different models. So one of the interesting observations here is that smaller model have in general lower understanding of the skill with their larger sonet having better understanding which is why we have bigger models. But also we see that overall their models already understand a lot of their details and context of those skills. And

**[11:10]** you would expect that with the newer models and more advances in their uh better training capabilities we will have more and more uh in terms of the models understanding. But also we see that this pretty significantly differs skill to skill and it's not bad. Some skills are intended to be directional but it's also useful piece of information to see how those skills bring new knowledge uh to the different model and different families. And uh this should be run ideally in the

**[11:47]** broader set of the models. But just having their this novelty piece of information is just one of the signals. It's basically initial vector for optimization. At the end we still have to run evolves and validate that all the changes that we try make with their skill actually works. So the one of their simpler scenarios would be we can look on their skill and try to remove some or all of the already known pieces of information from the skill and run evalation. It might come up with their same

**[12:34]** scoring. Basically we will be getting their same results model still capable of solving those problems. Then great we can reduce skill size safe tokens safe context. And instead of there brute forcing and guessing what we can or should remove or add or how to fix their uh degradations, we can have a guidance. So all of those measurements experiments been done with the document which is a framework for the comparing everything related to the agents and context where it's is scale agents MD MCP tools

**[13:17]** whatever and novelty is one of their pieces of the functionality where you can get this initial vector for their skill optimization and evalation but there also uh evolves there Assessment of the context impact, routing, comparing the uh descriptions, naming, bunch of the things that related to the skills where it would be helpful to actually get there more deterministic relations to make conscious decisions in terms of what should be done with the skills. So, thank you for your time and please

**[13:57]** go ahead and write better skills.
