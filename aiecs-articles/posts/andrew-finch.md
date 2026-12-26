---
title: "Building a Safe Software Factory"
speaker: "Andrew Finch"
org: "Sonar"
event: "AI Engineer Code Summit 2026"
date: 2026-11-11
video: https://www.youtube.com/watch?v=ZZ19zhYnDKY
duration: "14:24"
channel: "AI Engineer"
crawled: 2026-12-24
---

# Building a Safe Software Factory

> 演讲者：Andrew Finch（Sonar） · AI Engineer Code Summit 2026 · 2026-11-11 · [演讲页](https://ai.engineer/code/2026/talks/andrew-finch) · [视频](https://www.youtube.com/watch?v=ZZ19zhYnDKY)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:00]** Okay. All right. Can y'all hear me? >> All right. My name is Andrew and I think we're starting now. I don't know if there's a timer anywhere. Uh my name is Andrew and I'm excited to talk to you today about the safe software factory. Uh but first a little bit about me. Uh I am a staff software engineer at Sonar. I work on guitar which is Sonar's AI code review products. Uh and previously I was at uh Uber working on the driver trip experience and navigation. Uh and then after that I was at a health

**[00:41]** tech startup called forward for a little while uh building a sort of an AI enabled primary health care system. Okay. So the software factory this is like the hottest buzzword in our industry right now. Everyone's talking about software factories. Everyone's trying to build a software factory. And the question is, well, oh well, so first of all, um, most of you probably know what this is already. Um, but if you don't, I'll just give a really quick overview. Uh, this

**[01:25]** is sort of the the main software development life cycle loop uh, as it existed before the AI era. So we have uh inputs basically product specs, feature requests, tickets, things like that. Um we take those into the planning step if they're especially if they're complicated. Uh and then we then we build then we write the code uh and then we um uh put up a PR and that PR gets uh reviewed and it goes through CI and then it eventually merges uh and then we deploy that to production

**[02:05]** and then users interact with our software and they give us feedback or they find bugs um or we might also get some monitoring and alerts as well. And then those go back in as more inputs and the the cycle continues and and so um in the in the era of agentic coding and AI automation has followed every bottleneck. So the bottleneck used to be the the coding part the building um now with coding agents that's been automated. Um, and now the bottleneck has sort of shifted

**[02:43]** over to the that review step and we're starting to introduce uh AI code review systems for that. Um, and then and we're seeing uh AI systems and automation happen really at every step of this now. Uh so we're starting to see AI systems for monitoring deployments, controlling rollouts, triaging uh triaging, you know, tickets and incidents, planning. And so this this here is the sort of software factory that we're that we're creating. And and so the question that we all have

**[03:25]** now is how do we make this factory safe, right? Uh in other words, how can we introduce enough layers of verification into this so that we can trust that the software coming out of it is it works as expected. It's free of bugs, free of security vulnerabilities. Um, our CEO Tar said recently, "Code is abundant, confidence is not." So, what I'm going to talk about today is just how we at Sonar have been thinking about uh how to introduce uh confidence uh at at all sort of all different

**[04:06]** points within this software factory. And uh we're approaching this this challenge with a defense and depth approach that comes from adding more loops. You might not be surprised to hear and I'm going to talk about four of them today in particular. So there's the loop one which is the PR checks loop. Uh loop two uh which is the post deploy verifications loop. loop three uh which is the maintenance loop and loop four which is the knowledge loop and this is kind of a kind of a

**[04:48]** special loop. Uh so first I'm going to talk about loop one the PR checks loop. So this is the loop that we probably all have in some form. Uh you put up a PR, it goes through some CI checks, it gets a code review. Nowadays it's probably getting an AI code review as well. Um, but we're starting to see a lot more automation being introduced here as well. So, we're starting to see agents pushing fixes to respond to the code review comments. Um, and this loop kind

**[05:19]** of goes around and round until the PR turns green. And there's actually a lot more that we can be doing here. um because catching a problem at this point is still cheaper than after it merges into the codebase. Uh so we have a real opportunity here to widen this review past the sort of normal tests and code review that most of us do. So of course we have AI code review. We can also do static analysis here. Many of us do that. Uh we could do what's called functional

**[05:59]** validation. So this is where we can look at uh what the ticket asks for and see if the PR actually addresses those things. Um we can look at rules that the team may set for coding conventions uh see if best practices things like that see if the PR is adhering to those. We can look at knowledge. So this can be knowledge accumulated from company documentation, from things that have been learned on past code reviews or past outages. Uh we could do cross repo checks. So we

**[06:39]** could actually look at other repositories and see if anything in in this PR uh will break or cause something to break in another repository. Uh we could do cross PR analysis. So, we can look at all the other open PRs as well and see if there's anything uh in this PR that conflicts with one of those. We could do security review, check for vulnerabilities, secrets, dependencies. We could do endto-end testing. So, for example, if this is a web app, we could open up in a browser and and click

**[07:16]** around and see if it works as expected. Um and finally we can do risk assessment. So we could sort of uh look at this and compute uh the blast radius and sort of categorize this into like low, medium or high risk. And that can actually help us determine if this is a PR that a human even needs to look at at all. And so all of these things can flow into this the sort of decision this merge gate this decision of whether this PR is mergeable. And of course uh every time a

**[07:51]** fix is pushed all of these run again at least in some degree. And and with all of this it's important to gate the that merge decision not just on the fact that a test ran or that it passed but on the evidence. So that would be things like the actual code review findings, the results of the quality gates, uh any vulnerabilities, um the risk level. So all of that can be uh basically fed into this merge gate and checked against criteria that the team can set for what is a mergeable PR.

**[08:29]** And when you record that evidence uh to the PR, it just makes this uh the merge gate much stronger. And so what we're seeing now uh with teams who do this well uh is that they can actually delegate more and more trusts uh to this type of automation on the PR review. Uh so we're seeing teams begin to turn on not just automatic merge blocking but uh even auto approve in some cases for low-risk changes and and even automerge for certain types of PRs that are that are lowrisk and

**[09:05]** approved and this can just free up a lot of review bandwidth for human reviewers to review the the more high-risisk changes. Okay. So now um I'm going to talk about loop two which is our post deploy verification loop. Uh so this is I would say very much in its early stages right now. People are experimenting with all kinds of things here. Um but the idea is that once your code is deployed uh you can have you you can build AI systems to check uh to read like production logs,

**[09:42]** traces, metrics and see if your code is actually behaving as you expect it to in production. And then from there you can actually um uh we're starting to see things like agentic rollout where agents can decide whether to widen a roll out or roll back turn a feature flag off and you can also do uh AI outage monitoring. So you can uh monitor alerts and uh use AI systems to help you uh root cause and fix outages. Okay. Uh so moving on to loop three. Uh so this is what I call the maintenance

**[10:24]** loop. Uh this is kind of a a parallel loop that runs alongside your main software development uh life cycle loop. And this is where we continuously scan the codebase on some schedule. And we check for a lot of the same things that we check for on the PR. We we could do code review, static analysis, security checks, etc. And then we can if we find an issue, we can open up a remediation PR to address that. And this lets us catch things that we couldn't catch in

**[10:55]** the PR. So for example, you could imagine um maybe a new rule was introduced after code merged or a new vulnerability was published after code merged. um or even something like slow drift where you you slowly get duplication or complexity building up that you can't really see on a single PR. Uh you can catch these kinds of things here with these uh with the continuous codebase scans. Okay. Okay. And so finally we move over to the knowledge loop and and this is

**[11:32]** becoming we're seeing this become a very important uh loop for a lot of companies. Um every company has a lot of knowledge documentation product specs um business decisions um and the agents do a better job if they have that knowledge. Right? So [clears throat] this loop basically collects all that knowledge from different sources as well as things that were learned on prior code reviews and from prior outages. It's curated and then it can be uh fed into all of the

**[12:10]** other loops, all of these other agents um so they can uh do a better job. And and for example, this is really powerful with your coding agents because if they have some of this knowledge, they can probably do a better job the first time, fewer issues. Um, and then you'll you'll wind up with basically fewer review laps at the uh review stage. Okay. So, what does this mean for our role as human software engineers in this factory? Uh, you might be asking, okay, so if if we nail all of this, can we

**[12:53]** just uh turn the lights out and run a dark factory? Uh, and I would say probably not. Not right now. Uh, I like to say the factory runs dim, not dark. It's still very important for us to [cough] intervene in places where our expertise is is really important. Uh so that would be things like auditing risky code. Um verifying that evidence, verifying things are actually working as expected. Handling exceptions like rollbacks and incidents. Uh reviewing architecture.

**[13:35]** Agents are not very good at this yet, I would argue. um and supplying the why or or helping to build that knowledge that that powers all these agents and all these loops, supplying the product intent, the trade-offs, the business decisions, things like that. And of course, we engineer the factory ourselves, right? We're we've sort of moved into this era where we're we're building the software factory as a whole. So with that, I hope that gave you sort of a framework for how to think about um

**[14:14]** not just how to build your software factory uh but how to build a safe software factory. So thank you. That's all for me. [applause]
