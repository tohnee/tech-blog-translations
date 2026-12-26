---
title: "The Software Atelier"
speaker: "Armin Ronacher"
org: "Earendil"
event: "AI Engineer Code Summit 2026"
date: 2026-11-12
video: https://www.youtube.com/watch?v=y9JtCCZP2MQ
duration: "19:25"
channel: "AI Engineer"
crawled: 2026-12-24
---

# The Software Atelier

> 演讲者：Armin Ronacher（Earendil） · AI Engineer Code Summit 2026 · 2026-11-12 · [演讲页](https://ai.engineer/code/2026/talks/armin-ronacher) · [视频](https://www.youtube.com/watch?v=y9JtCCZP2MQ)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:00]** Hello, my name is Armin Ronohar and I want to share with you a little bit the lessons that we have learned from building software with agents.

**[00:09]** And in particular, I want to make a strong case for not so much building the factory as building the artiller or workshop. and I want to show some data with this from our own usage but in particular I want to explain what I mean by building the atelier or the workshop prior to building the software factory and I think everybody here is being used has been using agents for quite a while and you have probably noticed that it is we're sort of an exponential curve in what we can do with them but the

**[00:41]** comparison that I want to give here is that you can be an amazing artist and and use the greatest and latest technology from CNC machines to 3D printers, which is very good power tools. And it can increase the ambition of what it can do with your art. And I think we can also look at software a little bit in that sense. So less about building much more software and just building way more ambitious and high quality software. So I'm going to show you a little bit

**[01:07]** of what I mean by that. And you might know that Arendelle is working on the PyCoding Agent. So we have obviously a little bit of a horse in the race here of how we're looking at this. But I think what is probably quite interesting is that the PyCoding agent has not really changed in a year on the core harness. It still has the same tools today as it did in December last year. And I think this is interesting because it has become much more powerful purely as a fact of the models getting better.

**[01:37]** So I'm much more capable today of what I can do with Py without any changes landing in the core functionality of what the harness is doing. And I think this is an interesting thing to reflect on because it means that we are all simultaneously getting better even without landing any significant changes in how we're doing this.

**[01:55]** And you might have remembered throughout the last year and a half maybe that there were a lot of ideas of how you can prompt the machines better or how you can do some interesting tricks with the harness.

**[02:06]** Very few of them are still necessary. For me, a good example here is that I was in love with Pi Auto Research, which was a plugin that basically allowed an agent to drive towards a goal, like improving performance. But if you use a present-day state-of-the-art model, you actually discover that the entire plugin is no longer necessary. So there's a lot that is just happening in the models that is dramatically improving how we're doing. So these machines are getting better.

**[02:29]** And I just want to show this from a couple of graphs from basically my Pi sessions where I filtered them out to have nothing but the default set. And the total amount of corrections, and I used Jeff to analyze this, the total amount of corrections that I had to do got down and down and down with every single model that got better and better. So I'm pushing back a lot less against the agent with the latest model than I did in December last year. It's the same thing with how often I'm aborting it.

**[03:00]** And I think this to me was the most interesting way in which I sort of analyzed my sessions, which is the average, so this is the P 90th percentile, but the 90th percentile of how long an agent was running in response to a task that I gave it with Opus 4.6 in December last year was about two and a half minutes. And now with the latest models, they are on the 90th percentile running for 14 minutes or more. And that does actually change something about how you want to work with a harness, but really, again, nothing in Pi has

**[03:28]** changed and still I'm seeing this sort of different behavior of how I'm using this. And this probably you have noticed in one form or another if you're still using an agent and we're going to see what it's doing you'll probably notice that the present-day agents are much more likely to use bash than any of the other tools that are being provided but again nothing has changed in how we configure the harness it's just that there's a lot more emergent behavior

**[03:53]** coming from the models. What's missing here is Astra and Sol they actually look very similar to Opus for my testing, I just didn't have enough data in my test set to show this nicely. You will notice that there's a little purple thing here. I want to talk about this in the end, which is sort of code mode is sort of slowly creeping up. But the core of this is even if you have a piece of infrastructure nowadays that is sort of there and is doing a good job, it's still changing as a result of the models. What has not changed

**[04:26]** in the last year, at least this is the case for me, and I think this is the case for a lot of people, is that we're still humans. We're still limited by our fundamental capabilities. And as we are being more ambitious and we're doing more with these machines, I don't want to say we're the bottleneck, but we are the thing that paces what they can do. And in particular, human attention is, for me at least, the limiting factor, and I'm noticing this largely in how coding agents are deployed in teams,

**[04:54]** that this is a stable amount of attention that we have to work with.

**[05:03]** And starting new projects is getting incredibly easy with these agents. And I think particularly when a new model comes out, we are all super excited of trying the latest and greatest thing you can do from 3D games to new ways in which we automate things. But maintaining them has not really gotten easier. But we are also increasingly taxing a lot of external systems that actually in many ways are not supposed to be part of this revolution. I think we all know that GitHub has a lot more commits being pushed up there, a lot more repositories,

**[05:31]** but I know quite a few people who have well established old websites on the internet that found a new life for agents and they are totally not ready for the new volume that's coming from from us kind of directly hitting them. So I just want to caution a little bit here in saying that when we are pushing things we're also accidentally simultaneously all of us pushing things which we're not really ready for what agents are doing. And this to me I think is an interesting graph

**[06:00]** because the number of prompts that I'm actively pushing over the year is sort of flat. I know that in some months it's a little bit higher, in some months it's a little bit lower, but they're alternating between 120, 190 something like this prompts that I'm pushing per day. But you can see that the time that the agent was active for my use went from like less than my working day to many times my working day. And this November is not even over, right? So you

**[06:31]** can see that this is taking an exponential curve up. And this here is the number of projects, this is Git repositories that I've created over the last year. And this is like obviously cumulatively going up. So I have 141 different projects that I started. But the number of project I'm committing on a regular cadence to, which means I'm committing for more than five days to and I'm returning to them also, is pretty much flat with between 10, 15, something

**[06:56]** like this. And I have done this sort of informal survey with a bunch of my friends as well, and this seems to be a common trend that actually maintaining something regularly is tricky. And I had this discussion with a friend of mine in relation to this graph, and he said, like, well, actually, I have an open source project that is now fully automated. So there's an issue tracker coming in. There's an agent that's set up to auto-review, commit, and send it back.

**[07:22]** And that is maybe a way to scale up, so you take the human out of the whole thing. But actually, he also turned it off because eventually he didn't care about the project as much anymore, and he wanted his token specs to use them for other things. So our attention to an open source project matters even if maybe we have automated it entirely. So if we stop using something where we have a tendency to no longer actually actively take care of it. So if we're pushing towards, and I would make this argument,

**[07:51]** first figuring out how to make a really good workshop to build really high quality software, there's a question of what matters. And I think for me the three most important things to matter is on the one hand to really know when to push back against what an agent is doing, telling it that this is the wrong way of doing it. And I think that this is a crucial skill because an agent is really rewarded in just completing a goal.

**[08:17]** And it is very easy to look at if it has succeeded in this goal or not. And we can sort of see it in the same way as the RL environment maybe is rewarding the model during training. But that doesn't mean that what is being actually delivered is something that we are intrinsically happy with over a longer period of time. And this becomes tricky the more and more commits we're doing, the larger and larger the software is going. It's very easy to basically create the Simpson car of all the features in a software,

**[08:45]** but actually having something that intrinsically fits together where the internal complexity of the system does not explode still requires us to work with it as it's working. And I like to call this true skill versus agent skill. there is clearly a difference between someone who is an experienced software engineer working with an agent and someone who is not an experienced software engineer. And I think for me, the truest form of this is that my son is now sending me pull requests on a project that we're doing together.

**[09:20]** And there's a very clear quality difference in what his contributions are. Because he is not a software engineer. We're using the same system to prompt it, right? And I have noticed this myself in situations, but I've heard this also particularly from a lot of others. It is actually a very frustrating experience if you're in a situation that really matters and other people in the room are basically just going to the agent to answer a question and no longer have a really good understanding of either what the system is doing

**[09:51]** or that the fundamental problem that they're working on, they actually comprehend. So, there is a lot of value in still understanding what you are doing. That also means that you kind of have to moderate the speed in which you are doing things to still work within your understanding. And one of the ways in which I started doing this as my commits started going through the roof basically, was I looked into how are my trajectories of sessions going. And can I hook myself into a part before the end of it to find a consistent way for me

**[10:25]** to evaluate what's going on? And so for instance, I started basically prompting the agent that before it's going towards the verification, which is typically around 70% of it, to start producing a really nice, short executive summaries and a nice typeset HTML page that can really understand what it's doing as it's finishing. particularly with newer models, it's no longer quite as horrible to read the text that comes out of it. But this is one way in which I found to balance out that I'm basically no longer reading the

**[10:55]** code in a lot of cases. And this I think is something that increasingly is more important to me is to also show up with a little bit of a guidance towards not writing all the software over and over.

**[11:13]** I'm a huge believer in using fewer dependencies and writing more code yourself. So I really like the Archantic Revolution for that element of it. But in German, we have this word called Wildwuchs, which basically means uncontrolled growth. And uncontrolled growth in software that is supposed to work together can have a lot of really negative consequences. You might have seen a blog post that was going around recently about a TAR archive that has been crafted in a way

**[11:42]** that different TAR implementations read it in different ways. And I think this is a bit of a problem now. For us to work together, we really want to have standards. We want to have common specifications. We want to have common file formats. And we now can basically make an agent and implement any format we want. But there are going to be these differences. And what really makes it hard for us to agree on standards and what makes us work together on something

**[12:11]** often is not a technical challenge as much as it is a problem of how do people agree on what is supposed to be in this file format and how is it supposed to be implemented and how is it supposed to be interpreted because there can be multiple interpretations of it. And I really think that these open protocols and file formats are a really important aspect. You can imagine there is a future where we all have our own little Photoshop clones, but we'll no longer be able to send file formats to each other

**[12:35]** because we have diverged too much. And this really comes down to this part that collaboration between humans is as hard as it has ever been. And this is slowing us in a way down, right? And I think it's important to sometimes resist this temptation of just having the agent solve the problem and just taking a step back and figuring out if this is maybe one of those problems where we should be working together with other people. It is for me coming from an open source background

**[13:04]** fascinating to see how little actual human collaboration is happening in open source projects now and how many more projects end up with gazillions of forks because it's just easier to have a fork happen than to try to upstream changes. So I wanna make a very strong argument for building software that strives towards excellence. And I understand that this is hard. We have, I think, seen a pretty big explosion recently of verified software. It's also very clear that this is in itself hard.

**[13:36]** The technology stack is not right there yet where this works. But I think it is one of those areas where it's really worth pushing towards and seeing if this is maybe something that can help us over time creating more stable software. I really am very happy with seeing so many people wanting to build fundamentally faster and more memory efficient software. I think it's a great development. For years I was very frustrated with how little my RAM usage actually goes to things that I think are worthwhile and

**[14:06]** now there's a significant trend of people trying to rebuild things in a native language rather than for instance just building an electron wrapper. So all of those things are really cool developments but they are in many ways still building up on technology we have created before times. I really like Rust, I like that there is now a trend towards building memory-safe software. I think you've probably all been exposed to what happens with good models finding security issues.

**[14:35]** So there's a strong argument towards that. And it now has also led to people that would never have picked that language before to actually give it a try because it delivers some value that now can, in quote, come for free. On the last part, I want to talk a little bit about maybe there is something where Harness can do something. And this is less so much for me to say, hey, here's a path that we're on, is to give you some idea of maybe where some of the challenges are as we're pushing this task to

**[15:03]** be much more long running. The first one is, if you have a task that only takes two minutes to run, you're kind of willing to babysit it and if it breaks and it ends early or it doesn't run to completion or you have to restart the agent to just restart it manually and tell it to continue. Right so it's like we have we have largely been working in environment for quite a while but that was acceptable. If you now have automated agents running on thousands of issues overnight you want to have an

**[15:34]** agent actually be able to restore itself. And so we're pretty big believers on this concept of durable agents, also durable agents that create durable workflows where they orchestrate themselves in a way where you can start it, stop it, you can suspend it, you can bring it back. And this not just because we have this longer-running tasks but also because there's a lot of inefficiency in what we're doing and we are all compute constrained, we are all constrained in

**[16:00]** terms of the cost of inference and being able to be a little bit more intelligent about how we're doing this I think is really interesting and I wish more people would be pushing towards that. For instance, if you pay raw token costs, you get a pretty significant discount on flex scheduling. But that means that maybe for minutes, no token is coming, right? And so then you want to suspend your agent, you want to suspend also your sandbox and actually not waste the other resources that are also expensive. So this is one part where I do

**[16:26]** think beyond the quality of the models, because the models are getting so good now, we might want to rethink a little bit of how we are using these resources intelligently. And the second thing is you probably know that when Pi came out there was a pretty big

**[16:47]** motivation to say like bash is everything that you have to run and this is still largely what we believe. But now we also see that there is an emergence of desire to orchestrate sub-agents, a desire

**[17:01]** to use models which are not LLMs, like decision models or classifier models like Jeff. And in those cases, you need to start composing workflows. And this, I think, originally came from the folks from Cloudflare, say, like, instead of having thousands of tools being put into the code, into the context, what if we just give the agent, in addition to Bash, JavaScript, in addition to bash, JavaScript to run and have all the tool calls that the agent would natively do happen via JavaScript.

**[17:34]** Then he can orchestrate them better. And this has gone from a curiosity, I think, in many ways, to something that is fundamentally shockingly useful. And this means that now the harness in many cases, and this is definitely the case already in Codex, you can do it in Py and many other harnesses at this point, you can have the harness orchestrate very large invocations of tool calls without having to go through pretty inefficient context. And this does require a little bit of a rethinking

**[17:59]** of how you're doing things. And it also allows you to use classifier models. And I think this is the other big part that really changed how I was looking at how far I can push certain technology. Because you're not being penalized for not having an active KVCache, but they're also very cheap and very fast. And they allow you now to take certain problems that previously were just too expensive or too slow to do, to have a decision model do this. And the way I think you should be thinking on this

**[18:30]** is that when you have code mode, what the harness can do is it can create a little workflow that can have decision points along the way where if you, for instance, have to crunch through 3,000 incoming customer support requests and you have to make decisions along the way if this is being sent towards having an agent work on it, towards requiring more feedback from a customer, you can have the agent create basically an on-demand workflow and then for every single

**[18:55]** if condition that it's doing, it's just going through Jeff. And then you can crunch through thousands of issues for very little time in no time in your coding agent, but previously that would have taken you hours. So with this, I just want to leave this idea. Now that we can build everything, maybe we should not, but we should really, I think, push towards much more enjoyable and in many ways much more ambitious software than we have been doing before. Thank you.
