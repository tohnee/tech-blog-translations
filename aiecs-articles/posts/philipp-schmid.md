---
title: "I deleted 90% of my harness (And It Got Better)"
speaker: "Philipp Schmid"
org: "Google DeepMind"
event: "AI Engineer Code Summit 2026"
date: 2026-11-11
video: https://www.youtube.com/watch?v=ZZ19zhYnDKY
duration: "15:29"
channel: "AI Engineer"
crawled: 2026-12-24
---

# I deleted 90% of my harness (And It Got Better)

> 演讲者：Philipp Schmid（Google DeepMind） · AI Engineer Code Summit 2026 · 2026-11-11 · [演讲页](https://ai.engineer/code/2026/talks/philipp-schmid) · [视频](https://www.youtube.com/watch?v=ZZ19zhYnDKY)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:00]** and harness and the less code we need. And if we look at um what we have been doing at Google deepmind for the last 6 months. So at May we had Google IO IO and today it's uh November 11 and we have been shipping relentlessly. Basically just earlier today we announced our first decision model with Gemini decision one. Yesterday we made Gemini 4 carbon available and then if we just look at the last six months we basically ship now models every few weeks. Um as already said Gemini Carbon

**[00:29]** is now available for you. So if you are a Google AI ultra subscriber, you can use it in anti-gravity, you can use it in the Gemini app, you can use it in AI studio. Uh carbon is number one on the cursor bench uh eval and also number one on the perlexity benchmark and internally at Google. We have been using it already a lot and much more exciting is that I'm happy to share that we launched the Gemini decisions API roughly one hour ago with our new Gemini decision one model. So it's a similar

**[00:58]** model to Chef. You can provide all of the existing Gemini inputs, meaning it's multimodal. So you can provide text, audio, images, video, and also PDFs natively, and then provide up to 1,000 questions in a single request. The average end to-end latency, including all of the network overhead, is between 150 to 250 milliseconds, and it costs 10 cents per 1 million token. So how do models get good at work? And that's a rough overview on how post- training works. So we have a task. We have our

**[01:31]** model. The model has a certain set of tools and then we have some kind of compute environment. And at the end we have some verifier. And the model tries to basically solve that task to use different tools. And then based on the score from the verifier, we update the model. But no one is telling the model which tools to use. And basically it only receives that reward feedback. So if we look at two examples on how a model can do a certain tasks with tools, we have the path A where we have

**[01:59]** dedicated tools for file system control. So you all have probably used uh coding agents and you have seen a read uh file call or an edit file call. So that's one way of doing it and the other way of doing it would be just using a single inline bash script for all of the changes. So on the left side we roughly need around 10 turns to make the same changes to a coding um repository compared to the two ch uh turns on the right side just using bash and it also reflects in the amount of tokens we

**[02:29]** need. So the left path takes around 10x more tokens than the life uh the right path and it's doing the exact same thing uh at the end for the model to achieve that task. So in my experiment every roughly 6 months I try to build a new coding agent harness from scratch and I always ask myself okay how much of the harness do I really need to achieve the same tasks and what is overhead to the model and we no longer need. So if we look at the coding agent harness which

**[02:59]** um from 2025 we had a roughly around 10 to 15 to 20 tools. We had dedicated tools for um file editing. We had dedicated tools for planning, for to-do lists and also we had a lot of dedicated rules in our system prompt which told the model what to do and what not to do and that worked of course but since then we made a lot of changes. So in my experiments uh first one was done roughly now two years ago uh in February where we did not really had agents right we had workflows we basically had

**[03:32]** predefined steps rock applications back then were very popular we had a planner we had search we reflected on whatever was found and then we generated an answer then we started to see our first agents we had many many different tools for all sorts of fine cular actions um and then came the coding agents where we had those roughly 10 to 20 tools And now in my last experiment I tried to see okay what's going to happen if I provide only one tool to my agent and

**[03:59]** the outcome is was pretty exciting to me. So this one tool agent works the same way as every other agent except that it only has one tool which is bash and the model can use that tool for any sorts of task and the bash tool is very simple. So it runs in a se a se separate clean subshell and it supports the command argument. I also added a description so that it's nice and easier to display to the user what the model is actually doing and then like some async

**[04:26]** parameters. So basically when the model runs a bash command uh the parameter tells the model okay if it is uh the command longer running than this um milliseconds it's being um that the tool call resolves and the model receives uh a local file handle where it can look up later okay if the process is still running that's very interesting if you do like all sorts of like uh web development for example and the single batch tool actually works for all of the things we are using Asian so we can have

**[04:54]** longunning work where we can start on the foreground and then automatically move it to the background. The model receives some file handle and since it has bash available, if we store it to a file system, it can read the logs which are being streamed. If the agent itself is a CLI, it can call itself using bash. So there's practically no need to create sub aent tools for it because it can invoke itself. And then of course we don't need dedicated planning or memory

**[05:22]** tools because we have our file system available. We can provide some context to the model. So the model can keep track of its own work with the file system and using the bash tools. In addition of course to our tools we have system prompts and similar to tools uh system prompts evolved over time. Um every dot here is roughly around 100 tokens and you can see that coding agents mid2025 had a lot of context we needed to send in every request. Of course, this also

**[05:52]** improved and similar story here is like, okay, what do I really need to provide to my agent to make it successful and work and what of all of the system information and details we had in the past are now basically part of the model. So, how much of the harness helps and how much is in the way and to find that out I was running a lot of different evaluations of a lot of different agent harnesses with a lot of different tools. And one example I like to show here which was done with Gemini

**[06:21]** 4 carbon from an eval task from deep sv is like okay what happens if I provide my existing coding agent tools with read write search crap and my bash only tool and I think you can pretty clearly see that the top line is taking a lot of more tokens a lot of more turns and a lot of more times to achieve the same task and what stood out really well is that Okay, reading is done in parallel in the beginning, but as soon as we start going into making code changes, we

**[06:53]** see that same behavior that the model is making turn by turn a single edit, which of course consumes a lot of time and a lot of tokens. So how does this look at a protoscope? So I have my own eval set of around 350 tasks for coding knowledge work uh and terminal commands all run with Gemini 4 argan here and four different agent harnesses. One is the bash only harness and then okay with bash we still have that issue on how can I read images right if I'm I cannot cut

**[07:29]** screenshot.png it would return a binary and it will fill my context and the model cannot see the image. I added uh a view media tool which basically returns the image in a way the model can see. Then we have uh two different agent harnesses with structure tools uh for file system operations. And if we just look at the score column, all of them look roughly identical, right? So if we would just evaluate our model in ancient harness looking at the score, it would

**[08:01]** basically not really matter which one of those we would pick. Of course, there's a slight variance in the scores, but I only ran uh each task one time. So, might be just some noise or maybe something else. So, you would probably need to run a few more samples per per harness, but the score looks roughly the same. So, how would we now know which harness should I choose? If we just look all at all of the evol being shown, it's always mostly about score. But if we

**[08:29]** look at the token column or even more at a dollar per task, there's a picture which is changing. So the token per task is getting lower. Interestingly, if we just use bash and then also the cash hit rate increases. So if we just compare like the bash media as the the baseline, the tasks are almost 2x cheaper compared to more complex more tools agent harnesses. And we would not see it if we just look at the score. And to show you a few examples, I prepared some demos.

**[09:03]** So here I'm um using the PI harness, which makes it super simple to basically define what tools you want to use. I have the the same prompt for 3.5 flash, which we released roughly 6 months ago, uh for all tools. So like whatever pi ships out of the box. Then we have it for uh bash only and then we have it for carbon and uh sorry for carbon with the default tools and then with with um bash only. This runs now since we only have roughly around 20 minutes. I recorded

**[09:37]** all of that and clicked that very nice accelerate button here. And what we can see on the right side is that the same paradigma basically applies. when models get better, they roughly need less tools. So with 3.5 flash, we see with the default tools uh compared to bash only, we had the same amount of model calls. So we had the same amount of tool calls and we had roughly the same amount of tokens. And if we look at the traces, we can see for bash only, we have some

**[10:06]** cut commands to read different files. We have some inline scripts to make uh changes and then like some git changes. If we look at the default tools, we can see roughly the same. We had uh read file commands. We used the edit tool and then had some git commands to make those changes. If we now look at carbon with the default tools, it already used way less uh tool calls and model calls. So it it's basically doing work in parallel but also trying to reduce it. So we had

**[10:35]** for example the still same for write read calls and also the edit calls. But what starts to get interesting if we are going to look into bash and in bash we had even less tool calls and model calls and the interesting part here is that the model writes a single Python script to make all of that changes in one go and no longer needs to call multiple tools. So if we go further what does it means in terms for for carbon here and how bash pays off is that uh the better

**[11:07]** the model gets or the more reasoning and like capability it gets bash helps the model to be able to chain more commands in the single call for carbon it was roughly 2.2 to 3.7 uh commands per bash call and for flash it was only 1.3 to 1.8 eight. So we are seeing up to 3x less tokens uh by carbon to achieve the same task compared to having the same tools we need to use. So two more examples to look at it as well is like we have on the left side carbon with the

**[11:44]** default tools. So we see our coding agent tools with write with edit and we see okay it does some parallel work in turn two some parallel work in turn three and four and then we have all of the changes and on the right side where it just has the bash tool it uses Python to write an inline script to make all of that changes at the same time with much less token and the same counts for if we compare Gemini 3.5 flesh to Gemini 4 carbon flesh with bash only is not

**[12:15]** chaining those commands. So here it it's not really it doesn't matter if I'm having a a retool a write tool edit tool and a bash tool or if I have just a bash tool because 3.5 flesh used to use bash for single turn command so it had a single turn for reading it had a single turn for writing but if we look at carbon which in here in this example is the exact same task it needs less weight turns so the reading is not needed to read all of the different files and uh

**[12:44]** completely it just uses rip trap and like some intelligent searching to find where we need to make changes and then it writes a single Python inline bash command to make all of those edits in one go saving us a lot of tokens. So what does it bring us? Models will keep eating the harness and I'm pretty sure that 2027 will also be a lot more about how many tokens do we need to solve a task. Even for the few uh improvements we made between Argan and Carbon is the

**[13:13]** the better model needs less tokens per task which of course is very exciting for all of us because then we can use it more and also it matters a lot what the harness provides and we will might not see it if we just look at the accuracy. It's also very important that we start measuring the token efficiency because harnesses can look the same on accuracy because our models are now very good. So if your harness is more complex to use the model will work around it will find

**[13:40]** solutions around it but needs more turns and more tokens to achieve the same results and then also what comes afterwards. So I will try to do the same experiment 6 months from now and currently the trend we see slowly um rising at least on like social media and like the industry is that we might go back to some code mode tool that we instead of writing a bash commands that we write TypeScript or Python directly that MCP will come back. I'm a big fan of MCP and like they are making great

**[14:14]** changes to make it more uh easy easily usable especially uh interesting for all of that code mode work is uh MCP servers now return allow you to return structured output so the model can write better scripts to take more actions in the single turn and it's also allows us to do some better proxy around the security because bash calls are very hard to understand but if I have some abstractive layer in typescript I can uh watch all of the commands being um executed and make sure those are secure

**[14:46]** and for you build to delete your code before the model does. give your model uh to a computer, not a toolbox. And when a new model ships, I definitely recommend you um trying to think a little bit outside of the box, be more ambitious, try to really see, okay, what if I remove my complete harness and just give it one tool and then also please scan the QR code. You will get free credits. Uh we will send them out after the AI engineering event to try out Carbon and also to try out the new

**[15:17]** Gemini decisions API. So if you have some time today, I really can recommend checking out the new decisions model carbon and thank you for your time.
