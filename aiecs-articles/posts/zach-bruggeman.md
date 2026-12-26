---
title: "How to build an agent that builds the culture"
speaker: "Zach Bruggeman"
org: "Ramp"
event: "AI Engineer Code Summit 2026"
date: 2026-11-11
video: https://www.youtube.com/watch?v=ZZ19zhYnDKY
duration: "15:11"
channel: "AI Engineer"
crawled: 2026-12-24
---

# How to build an agent that builds the culture

> 演讲者：Zach Bruggeman（Ramp） · AI Engineer Code Summit 2026 · 2026-11-11 · [演讲页](https://ai.engineer/code/2026/talks/zach-bruggeman) · [视频](https://www.youtube.com/watch?v=ZZ19zhYnDKY)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:01]** second here. Any 49ers fans? >> Okay. You know, that's a better reaction I've gotten to other events this year when I've asked, you know, about their local sports team because I've gotten a lot of just like muted signs. I have to hit the, you know, well, wrong audience for that type of joke. But glad at least it can hit this time. Continue

**[00:36]** help.

**[00:53]** current slide. That works. >> Perfect. >> All right. Good. Well, thanks so much for waiting everyone. My name is Zach and I'm an engineer at RAMP. I'm just really excited to tell you all a bit about how Ramp has evolved its engineering culture this year through the help of our robotic friend Inspect. As a quick introduction, Inspect is Ramp's collaborative coding agent. About a year ago, we decided to take a bet on building our own coding agent with every session running and being fully

**[01:31]** multiplayer. Inspect can work alongside you and your team, whether that be an Inspect itself, Slack, Linear, or any of our of our integrations. And now it goes far beyond just writing the code with the built-in design primitives, review agents, and verification flows that let any builder go from prompt to shipping all inside inspect. Inspect is also connected with all of our integrations companywide. So everyone's automatically connected the to the data and tools that

**[01:57]** matter most, whether that be telemetry, databases, or any of the other tooling available. Through this, we now see around 75% of all of RAMP's code uh being being written and shipped by inspect. When we started sharing Inspect publicly at the start of the year, the technology itself was the more novel part. Spinning up sandboxes in under 5 seconds, wiring up all that internal context, having agents work together in a multiplayer setting. People had a lot of questions

**[02:25]** about the plumbing. But now with much broader adoption of these concepts and Inspect itself now being a product on the market, the technology isn't nearly the barrier that it once was. Instead, I want to talk about the other angle, the lessons we've learned around building a culture around Inspect and what you can take away to inspire the people and teams that you work with. Uh I'm not going to talk as much about those technical aspects of Inspect today, but if you are curious about

**[02:50]** that, you can read our blog posts or take a look at pragmatic engineers deep dive that they did with us a few months ago. You can also follow my boy Dylan Garcia on Twitter. He's on his social media grind, but he's also been posting a ton of really great inspect insights uh since we've launched it. So, shout out Dylan. Please give him a follow. One thing about working at RAMP is that it really makes you start thinking about everything through the lens of saving

**[03:15]** time and money. And although I think it is important to understand the systems that you work with and understand how your tooling works, if you're a multiund or multi-,000 person organization and everyone has to go through say 15 minutes of setup, once you start multiplying that across an organization, this is days lost for what is very w. Then if you consider how fast the frontier moves here on best practices and new ways to set up an agent, you realize this setup cost isn't just one

**[03:45]** time. Not to mention these advancements won't always spread equally. So now you have an indeterminate amount of time and effort spent on this maintenance without an equal spread of knowledge leading to a disparate outcomes across an organization. While you can perceive this as an advantage on individual level, when you're trying to win, you need everyone on your agame. So this was our first lesson. Build tools that kill information silos. When we found patterns that worked well or

**[04:13]** tools that benefited everyone, we could push it to our entire organization immediately. If you want to spend time tweaking your own setup, that's fine. But inspect is always available as a very solid baseline. And what we found is that we've never needed to mandate usage of inspect because it existing as this baseline reduced the need for people to reach for their own setups all the time. Part of what I think makes this powerful as well is that the reality of this

**[04:39]** industry is that it's unlikely that you as an individual always know the absolute best way to work with agents across everything. Even if keeping up with this is your full-time job, we all miss things, hold biases, and have blind spots. So, part of the design of Inspect is that there's just one single Inspect for the whole company. When people figure out better ways to use it or have ideas for what would make it better for the work they do, we're able to bring it

**[05:06]** to the entire company. The best part of this is that for most changes, this is invisible to everyone else. You just keep using Inspect as you normally would and benefit from the improvements that everyone's making over time. And what we found is that we really don't have to run these formal sitdown here's how you use AI effectively training sessions for Inspect. With every inspect session being public within the company by default, it's actually easier to work in public than

**[05:33]** in private. As such, you default to working in public. And you can learn how to use it by watching how your teammates use it in the channels that you're already in. And your teammates can learn from you. You can literally ask inspect to go through their recent sessions and tell you about how they work, how they structure prompts, or how they break down gnarly problems. I I think this has not just been helpful for the builders at ramp, but also for the inspect team itself. We frequently

**[06:01]** see the way that people use inspect in ways that we didn't originally imagine. This then informs what we should build towards, whether that should be more native primitives for common patterns or where tools and data are missing. All in all, it creates this self-sustaining loop where we're able to build towards what makes Inspect the most successful by seeing what people are already achieving with Inspect. This feeds into the second lesson that we've learned. It's all about building

**[06:28]** trust. I think it's fair to say that adopting agentic driven coding has been a massive trust building exercise for every engineer this year. It's helped that the models have become more competent at writing high-quality code. But there's a large part of this that's just learning to trust what an agent builds. So much of building trust in tools comes from learning from other people. After all, that's why most of us are here, right? You wanted to listen to people

**[06:54]** you respect, or at least I hope you respect, uh, teach you about the things that they learned. But if we limit our corpus of knowledge to just those who find the perverse enjoyment in public speaking, we're still not getting the full picture. This democratization of knowledge sharing is just fascinating to me as a concept. Instead of grouping around a select few leaders, can we build systems that inherently share the knowledge of everyone? This is what Inspect has uh built towards.

**[07:23]** Every time someone ships something with Inspect, people can see it right there on the work you've done. The session itself is an easy to share. It's a living artifact of how that change came to be. When a poll request goes up, anyone reviewing it doesn't just see the 400line diff dropped over the wall and hope for the best. They can see the exact conversation that you had, all the tools that Inspect used, before and after screenshots, or even a video recording of the verification agent

**[07:51]** clicking through the app in the browser to prove its work holds up. It makes it effortless to show not just what changed, but why you can trust it. It also just makes it easier to bring people you don't work with all the time into the fold. A fun moment on this one. It was back in February. One of our engineers, Andrew, reported a bug in Inspect. So, naturally, I reached for Inspect and asked to investigate. What's funny here is that although Inspect had access to data dog for a while, we'd

**[08:21]** only just finished instrumenting inspect itself. I mean, inspect was primarily built by front-end e- product engineers. So, tracing is a little bit of a foreign concept for us. But in any case, it was a great time for us to put it to the test for inspect. And inspect says the instrumentation was causing the error. Yes, the very instrumentation that was letting us debug this error was actually causing this error. So, Dylan and I were not exactly convinced by the

**[08:47]** robot here. And Andrew is just like, whatever, I'll use cloud code. And and while we don't have a mandate to use inspect, I mean, personally, these were not the words I wanted to hear. So, nobody here is really trusting anybody. Dylan and I don't trust the robots explanation. Andrew doesn't trust us to build something that works. And inspect, well, I I I don't know if Inspect trusts anyone, but that's okay. That's okay. But because this is happening together in public, we keep

**[09:19]** proddding at it. Dylan asks inspect to look through the code of the telemetry library using and see if this was just something that was happening before without visibility because surely by now coding has been solved and there can't be bugs that we introduced and this time it comes back with something a bit more specific. The hotel library calls fetch but it never reads or cancels the response body. This was just a cloudflare platform limitation at the time albeit happening in a library

**[09:44]** specifically made for cloudflare workers but that happens. This library was written pre-agi after all. At this point, we ask inspect to make a patch. It updates the exporter to explicitly cancel the response body. We grumbled in the thread a bit while it's deploying. But we see after it deployed, there haven't been any errors since. So great, inspect fixed the bug, which at this point it's nothing special in itself. But there was a much more important story playing out in this thread.

**[10:13]** Before inspect, a report like this might have been acknowledged. a ticket filed and then one of us would have gone away to debug it. Andrew might have received a message later saying it was fixed, but the interesting work would have been done in private. Now though, it's easier to do all of this in public. And as such, Andrew naturally starts becoming engaged, wanting to chime in with his thoughts and experiences. And then in that same thread, this leads to ideas coming up about how Inspect could

**[10:40]** power other work. And none of this required any proddding or pressure to work together. instead it was just like oh these guys are doing something cool and we could work on it together. So in the span of an hour we go from a skeptical user with a broken user experience to an engaged colleague wanting to build together and a more stable inspect. So once you have a tool that gives everyone the best setup on day one with no information silos and you've built a system of trust that brings innovation

**[11:11]** together, what happens next? This is the last lesson I want to share. I think the only thing left is to think bigger together. Something that's pained me this year uh is how much reverence has been built for the lone wolf operator. It's great that we can all do more individually with the help of AI, but this can't be the endgame in my opinion. If we don't build outwards, collaborate with other people, and continue to share the progress and learnings we make, I think this is all

**[11:40]** going to collapse in on itself. We'll only consider ourselves as our target audience and we won't grow through the consideration of others perspectives and experiences. This is not to say I'm all doom and gloom about this. The fact we're all here hopefully is a testament to the value of connection. More importantly though, I think we can shape our tools to enable these connections to flourish even stronger than before. That story I told about Andrew has played out so many times within ramp.

**[12:07]** It's probably the most inspiring thing about Inspect to me, honestly. Sure, it's a coding agent, but remarkably, it's become part of the culture. Everyone at RAMP knows its face. We dress it up on holidays. We throw in Easter eggs over time. And we evolve it as RMP itself has evolved. Not all iterations have been perfect, as any RAMP engineer could tell you. But I do think every iteration has been together. Going back to earlier this year, Inspect didn't have nearly the amount of

**[12:36]** functionality it has today. A great example is its code review agent. Before this, we were using various off-the-shelf code review products, frequently rotating between them to find a good fit. At some point though, a couple engineers, Daniel and Franel, realized that we could probably build it ourselves as Inspect already had automation triggers that fired from a variety of sources, including when a pull request was opened. With just what we built already, they got to work

**[13:03]** building another beloved agent at RAMP, review buddy. And what was so cool about this is that much like Inspec's own origins as a side project, these engineers were working on this. They didn't need to ask for permission to build it. They just challenged themselves to build something better, used inspect to move faster, and quickly built an agent that was better for all of ramp. This really did force us working on Inspect to think about Inspect differently. At that point in time, we

**[13:31]** were pretty okay with Inspect quote unquote just being a coding agent. But once we saw what others were pushing it to do, it got us thinking about how Inspect could become full circle. If this push didn't happen naturally, I think it would have taken the Inspect team a lot longer to get there. This is what I mean about thinking bigger together. Especially with the continued improvements in model performance, now is the time to push yourself and the people around you to

**[14:00]** think bigger. I encourage all of you to take some time in this coming week to ask everyone that you work with, what have we been waiting to do that we haven't done yet. And once you found those things, try to build them together. There's really not an excuse to not just try anymore. You have access to the same models as everyone else. But you have to start somewhere. And I believe that there is so much potential in unlocking wins, not just for yourself, but for the people around you.

**[14:29]** Inspect itself was born this way. not only as something that I wanted to build and Jason wanted to build, but out of a want to build something for a team that I truly love and truly respect that would just make their jobs a little more enjoyable. Now, if you'd like to use a coding agent that has embodied all these lessons that we've learned, I'm happy to say that Inspect is now available outside of RAMP. If you go to inspect.com/ieie, we'll prioritize you and your team on

**[14:55]** the wait list. We're actually moving through this weight list pretty quickly, so expect to hear from us soon. But otherwise, I hope you've enjoyed hearing about our robotic friend, Inspect. If these topics interest you, feel free to reach out here or an X. But otherwise, thanks so much for listening.
