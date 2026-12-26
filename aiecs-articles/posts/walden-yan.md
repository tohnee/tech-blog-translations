---
title: "A New Age of Software Engineering"
speaker: "Walden Yan"
org: "Cognition"
event: "AI Engineer Code Summit 2026"
date: 2026-11-12
video: https://www.youtube.com/watch?v=y9JtCCZP2MQ
duration: "13:37"
channel: "AI Engineer"
crawled: 2026-12-24
---

# A New Age of Software Engineering

> 演讲者：Walden Yan（Cognition） · AI Engineer Code Summit 2026 · 2026-11-12 · [演讲页](https://ai.engineer/code/2026/talks/walden-yan) · [视频](https://www.youtube.com/watch?v=y9JtCCZP2MQ)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:06]** Walden. I'm one of the co-founders and chief product officer at Cognition. We build an AI product called Devon. I want to spend most of my time here today, though, kind of abstracting a bit away from that and focusing on what are we doing internally as an engineering team to move way faster. And so the backdrop I would put for all this is this is what our merged PR throughput looks like at Cognition. The start of this is around 12 months ago. So you're looking at about a snapshot of a year.

**[00:36]** And over this last year, this blue chart here, this 40x, is a 40x in the number of merged PRs we are producing on our engineering team. Now, you might also notice there's a small black line along the bottom there. It's easy to miss. But that 2.7x, that is our engineering headcount growth in the same period. So we have been hiring engineers, but each of our engineers is now more than 10x more productive than they were before. And I would dare to say that these PRs are just as high quality, if not higher quality, than they were a year ago.

**[01:08]** So really the crux of what I want to talk about today is what did we do to unlock this 40x engineering throughput?

**[01:18]** And there's a lot of things we did from both the code base to the way we structure engineering teams that I think are very practical steps you can take if you want to reproduce the same results. Many of you are probably familiar with the software factory. How many of you guys have heard of software factory? Let's see a raise of hands. Cool. So I'll start with the basics and then I'll work my way up to the more advanced stuff. The basic idea of a software factory is, yeah, by default everything should be self-driving.

**[01:45]** we have PRs that go from initial bug report to final merge and monitoring and maintenance without a single human involved. Oftentimes human judgment is needed though, and that's where we have escalations. But by default, our entire software development process is just run by Devon from end to end. One of the things this means is that the role of the software engineer has to change quite a bit. Around March of this year, we had this conversation with the engineering

**[02:12]** team. And we said, look, if you are right now just picking off tickets off a linear board and then sending that to an agent and implementing it, you're not going to really be set up for success in the age of AI, because anything that is described and can be implemented will be able to send to Devin. So really, everyone has to change the way that they're developing. And the way we've enforced this is we've taken our larger teams and we've broken them up into

**[02:36]** smaller pods. And the smaller pods not only are given swarms of agents to do work for them, they are given more vertical responsibility. So instead, you might have only two or three engineers on a team at a time, but they're responsible for everything beyond the engineering as well. They're responsible for listening to customer bug reports. They're responsible for doing QA testing. They're responsible for doing the PMing and product management. And basically, every engineer manages

**[03:02]** their entire own linear board of things to do, they send that to an agent to implement for them. So it's really a fundamental change in the way that our engineers do work. This has been one of the things that we've implemented over the last year and we've been helping a lot of large organizations implement for themselves as well

**[03:20]** Another thing I'd really like to highlight is we work from slack everywhere so this is an example of what a customer bug report might look like they send me a video on slack and We just forward bug reports straight into our internal channel and we tagged Devin and say hey, please fix this Devon immediately comes up, shows up at PR, but then also sends back a video with the fix and proof. And this makes our lives so much easier because I literally don't have to leave Slack for

**[03:49]** most of my work. We've abstracted away all the development to be based on evidence, videos, and I can just send the proof that the fix is ready right back to the customer without having to open an IDE or even GitHub most of the time. So this is kind of the end goal you want to reach which is a point where you can do your entire development lifecycle Without opening up an IDE or without opening up a single coding agent But to get to this point there's a lot of infrastructure

**[04:20]** We had to change underneath and so this is the hard part that really every engineering team has to do if they want to get to that point It's not just you purchase a coding agent You got to go change the way you build so before when we test our applications we'd be testing them against cloud deployments. We'd have a staging environment, connect to a staging database, connect to live servers, and then we'd have our engineers manually go click through and verify

**[04:40]** that the flows work end to end. We did a big migration to move every service to be able to run locally with Docker Compose. We've made it so every third party service, we have mocked versions to be able to run locally. And these can all run inside a single virtual machine that every Devon has access to. And every coding agent in our company now does not need to touch any live services at all to test their changes. In fact, these VMs, we rebuild them every hour at the company.

**[05:10]** Every hour, we pull the latest version of the code. We rebuild the entire code base from scratch to be able to run very quickly and easily from scratch. And if these builds ever fail because your code base is rapidly changing, we also have Devon be the first response there. And they're always immediately fixing these VM snapshots. So every time we spin up an agent from Slack, it goes to a fresh machine on a fresh version of the code base with the latest updates.

**[05:34]** And by the way, these agents, you need to teach them how to test your code base as well. But the benefit of using cloud coding agents is that they can self-maintain their training loops. So that last section there on testing, Devin will write its own skills for how to test our code base. The code base will change over time, so the way you test it will change, but Devin can keep on updating these skills so that it tests it over and over again. So the end result of this is literally people do not need to open their laptops anymore to test any code changes

**[06:03]** In fact several engineers at cognition have already moved to using iPads for the development process By the way iPads are also more secure, you know a lot you see a lot of these hacks recently a lot of it is because of DevOps and and people leaking keys who knows what's on your developer machine You might have secrets all over the place when everything is in the cloud within these controlled VMs direction a much more secure spot I've showed some basic versions of things you can test.

**[06:28]** We've also tested advanced multiplayer setups which is really cool. We've often times when we were developing Devon's ability to join voice in Zoom calls, we actually had Devon, when it tests, create multiple accounts, have them join the same Zoom call, all from within their one VM, and send voice memos back and forth to make sure that the functionality is working. So you can do quite advanced setups if you really push the limits of your code base. And actually, on top of all this,

**[06:55]** you obviously want recursive self-improvement. I think people think about this from the model sense quite a lot. But actually, if you think about it, every single line of code that's being written, every single PR that's being generated, every decision, if you have a cloud agent setup, that's all tracked across your entire code base. So there's no reason why you shouldn't also be able to run agents on top of that, do the data analysis, and figure out where are we wasting time,

**[07:19]** Where are we wasting tokens? What things can be turned into scripts? What tests can we be adding to improve this process? And so we have a channel where Devon every day posts ideas about, hey, if we change our node setup, we can shave a minute off of our CI. If we change this lint script, we can catch 20% more of these bugs before they ever hit AI code review. And this has actually been a huge unlock where you can just set up these systems, and the agents will go and optimize your software factory for you.

**[07:49]** This has been really exciting. One of the things that I don't hear people talking about a lot, but I think is really where things are going next, is moving from the world where you're giving tasks to your agents to giving jobs to your agents. And this is a bit of a paradigm shift. You really have to start treating these things like coworkers. So what does giving a job to an agent look like? Imagine I care about back-end performance. Really, this is what the development flow of the future should look like.

**[08:17]** You should send to your agent, hey, I want to improve P99 latency of my application. Instead of you telling it what to do to do that, it should say, okay, P99 latency. Let me add the telemetry to figure out where our P99 latency is today. Let me set up alerts so I can figure out where we need to be in the future. Let me go break down every single task we need to do to be able to move this latency. Let me create data dog alerts. Let me create weekly reports in Slack.

**[08:43]** and let me send you updates on your phone every day on here's where P99 latency is and here's how much it's improved. This is fundamentally the type of systems that we encourage all of our engineers to be building at Cognition. We don't even we don't even want you to be prompting your agents most of the time. We want you to just be giving your agent goals that they can work toward over long durations of time. And anything in your company that you think isn't measurable, find a way to measure it.

**[09:08]** You know, do you care about your application performance? go measure, you know, the latency of clicks on your application. If your application has a lot of weird layout shifts, go measure the bounding boxes and try to figure out how you can minimize layout shifts across your application. There's obviously P99 latency, but there's also things like, you know, onboarding retention. How much of what you guys do as engineers is things you can boil down to a single number or metric, and I encourage you that if you

**[09:32]** can do that, you should just set up an agent to go optimize that number 24-7. So a great example of this is inference latency. At Cognition, we're lucky to be the first receivers of NVIDIA's new class of Verorubin GPUs. Kernels were not built for these GPUs when we received them. So we had to, from scratch, figure out how do we build our own inference stack on top of this new hardware that's coming out. And agents have allowed us to do this in a way that is much more efficient than before.

**[10:02]** So we just tell it, hey, we care about the throughput, our TPM. these GPUs go figure out how to push that to its limits and over the course of what is about I guess here like a week

**[10:15]** The agent was able to go we allocated it a permanent set of GPUs to work on It was able to go find different strategies test them the strategies that it found worked best It was sent to a human engineer for final approval But basically there's eight or nine different things that were roughly discovered via just giving these agents these high-level goals, and we were able to push the throughput on these new and very Rubin GPUs from what was worse than the new GB300s

**[10:44]** to what is now significantly better than the previous class of GB300 GPUs. And again, this is all done by just giving an end goal to your agents. Another example that I like to share with folks, we are a fairly small engineering team, It means we do not have, oftentimes, the bandwidth to fully staff things that we might want to do, like an Android application. But the other day, one of our engineers on our team, Sam Yoke, he had this brilliant idea. He said, okay, look, we have a team of people working on building a great iOS application.

**[11:20]** Can't we just use that as a blueprint for our Android application and tell Devin, hey, go maintain parity from our iOS application to our Android application end-to-end? And that is exactly what he did. But it wasn't just, hey, one dev in session to go do all this. He said, set up permanent hooks against our code base to monitor the iOS application. You know, go listen to the Slack channels for user feedback about our applications. And then go recursively improve our application.

**[11:50]** Go do live QA testing of every detail and making sure it all works. Syncing these things live has been really cool. And I think the final results here are actually quite sick.

**[12:08]** So we really just gave our agent this one high-level prompt, which is, hey, go manage the entire Android application. And over the course of 44 days, we have a working application, which we'll be putting out soon. But as a time lapse, most days, there's not a single human message going to this agent working on it. And on those days, you know, it's merging upward of like 40, 50 PRs a day. All this is being live QA tested against the iOS application, pixel for pixel, testing

**[12:39]** what are, you know, escalating only the most important decisions to a human at the end of the day. And most of the time, our engineers don't even need to open Devon, they're just from Slack, look at the recordings that it sends back to them. So in the end, the human is barely doing anything in this loop. This is how many messages a human actually had to send to our agent in this entire process. Yeah. And it's not a slop application. This is actually something that we will be going live with very soon.

**[13:19]** So cool. That's actually all I had. I think the end message from all of this is if you set up the loops for your agents correctly, you can do some pretty incredible stuff. So I think really most teams are limited by the amount of ambition they have. So it's time to be ambitious. Thank you.
