---
title: "If You Are Going to Verbally Abuse Your Agents, at Least Label the Outcome"
speaker: "Brian Douglas"
org: ""
event: "AI Engineer Code Summit 2026"
date: 2026-11-12
video: https://www.youtube.com/watch?v=y9JtCCZP2MQ
duration: "12:47"
channel: "AI Engineer"
crawled: 2026-12-24
---

# If You Are Going to Verbally Abuse Your Agents, at Least Label the Outcome

> 演讲者：Brian Douglas · AI Engineer Code Summit 2026 · 2026-11-12 · [演讲页](https://ai.engineer/code/2026/talks/online-brian-douglas) · [视频](https://www.youtube.com/watch?v=y9JtCCZP2MQ)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:01]** Thanks for coming to my talk. I'm BDougie, Brian Douglas, and I'm going to talk about if you are going to verbally abuse your agents, at least label the outcome. Now, this is a talk I'm going to quickly just run through one example, and this will be a short talk, mainly because there's actually not too much to this.

**[00:18]** But outside of that, I want to talk about some of the work I've been doing for the past six to eight months. And it actually came out with this idea early this year. Everyone definitely got AI pilled when it comes to agents. So obviously, Cloud Codes got to be one of the most popular ones out there. We've got quite a few other ones that you can leverage, like the Codex or ChatGPT. And there was a book I read years ago, well, quite a handful of years ago, from Rick Rubin about the creative act, a way of being.

**[00:46]** And this was actually around the idea that Rick Rubin produced the BC Boys and a number of other acts, but he's actually never played music. And a lot of folks have made this correlation with vibe coding, where Rick Rubin can produce the best music without actually playing the piano. We're now having, we're in a world where folks can vibe code a bunch of Rust code without never writing Rust. And that's exactly where I'm at. There was another article months ago from Addy Osmone,

**[01:15]** who's now currently at the Anthropic team, the Quadco team specifically, and was talking about the opportunity for juniors, or basically it's gone. When it comes to junior engineering, it was all about growing from junior to senior was about reps. So the more reps you got, the more engagement you got opportunity to basically just level up as an engineer. and without those reps, we're handing those reps specifically to agents, we're losing the opportunity to level up.

**[01:46]** So this comes out of something I was doing early this year, which built this open source project called Tapes. Tapes.dev is open source Apache 2. There's a lot of other similar stuff out there, but what I'm getting at is it's not about Tapes. It's about the idea of collecting your agent's session data, and that's what this does. So a lot of hotel collectors, a lot of session capture services, a lot of the harnesses are to do this for you out of the box. I just want to mention that this is what I use.

**[02:11]** You can use anything else you would like. I've also, in addition to tapes, me and my team, we've developed this thing called stereos, and this is the runtime for your agent. Again, sandboxes, not a concept that everyone needs to hear about today, but just knowing that in all the work I've been doing, I've been capturing these sessions and recording them by having a reproducible environment. And the environment themselves, they have these signals. sin. The one thing I've been doing it with these, this little setup of tapes and stereos is I've

**[02:41]** been building self-healing infrastructure. So this is a little project called Sweeper Agent and Sweeper Agent itself is a way for me to build parallel agents. I can scale up to 10 about 10 of these at this point. I've done quite a few like Daytona sandboxes as well. I've done like about 200 at the same time that will just solve a specific problem. So documentation, test writing, code cleanup stuff that you want to scale that's like very very defined work that you want to spin

**[03:07]** off to multiple agents in tandem now a lot of this has been cleaning up most of my vibe coding software that i built in the last 18 months at this point but just pointing out that like there's a lot of work we can do to basically solve these problems but it doesn't change the fact that i still don't know how to write rust code i've never written write rust code specifically myself professionally rather. Ten years ago, I did write Rust code, but it was mostly for little side projects to learn Rust.

**[03:37]** But we use Rust day-to-day at the company I work for, which is Paper Compute. And what we've been doing is, because of this technology underneath this called Tapes, we've been capturing traces. And Tapes is our trace capture service. Telemetry capture and paper, we have a console. So for the moment, I'll move away from the slides and show you the paper console. Now, paper console itself, just showing that I can capture sessions. The difference of doing this local and my own sessions

**[04:04]** is that I can have a centralized data store of not just me but also my teammate. And what's cool about this is I can also label sessions. So this is a session that... Oh, interesting. Yeah, sorry. I've got to zoom out to see the labels. But yeah, so here I can see I've got a session here which is working with some paper cloud export memory limits and we've got this label called pushback. Now, I actually went to specifically a session that had pushback in it, and it's specifically every time an engineer pushes back on the agent.

**[04:37]** Now, there's a thing that I think recently Anthropic, or I guess rumors, I don't know if this is actually grounded by any facts, but Anthropic was pushing back on if you're being rude to the agent, you could potentially lose your account or get blocked.

**[04:52]** but what I find specifically when pushed back when I'm specifically looking for any Rust code or Go code that Matt has written and whenever he pushes back it's a good signal that he has knowledge that the agent does not and this usually comes in the form of we have decided our API structure a certain way despite the fact that the Rust code compiler compiles we have made decisions on how that code should be set up and how that code should interact with different parts of the

**[05:20]** code base also pushing back on things like duplicating uh services that made the agent didn't have context around there's a lot of other like a bunch of reasons but what i'm getting at me as like quote unquote a junior rust engineer i don't have enough context to be able to push back to the agent to say hey you're doing this wrong or you're making like weird choices i usually take everything that the agent writes in rust for face value and what that ends up

**[05:44]** turning into is when i open up pr i get a lot of pushback from the engineers the human engineers at review time. This is mainly because we know I don't write rest code. There's not a lot of pushback I can provide to the code base or even at the time of review. So by the time it gets to greptile, it's a five out of five review. I just let it slide. So how do I prevent that pushback? What I've done is actually started collecting every single one of these labels and the traces.

**[06:09]** And then one thing I'll point out is that the console itself, I capture every single session. I've got all the specific details. This is actually just a command line version of that. What I've been doing is I've been capturing all these sessions and then dropping into a data set that's been labeled. So now I can just run a little command line tool called TwinReview, and then I'll grab a PR number, 381, and I'll run that. And I'll actually run through and essentially review the code as if it was Matt.

**[06:40]** Now, the way I'm doing this is I'm capturing traces. I created the data set. I've also done some post training. and this is like where, you know, choose your own adventure, but I've done some post training specifically on every time Matt pushes back within Go or Rust code and I asked for it to provide me comments as a viewer, Matt, on my GitHub PR. So this is all data. It's only specifically within the traces. So this is not taking any GitHub PR review data,

**[07:05]** which I think you potentially could also follow that pattern. But what I find is like the majority of our team have started reviewing code on the command line. So you'll have Claude review the code or the PyHarness review code, or you review this PR, but you don't do a lot of pushback or a lot of commentary on GitHub itself.

**[07:23]** So what we're seeing right now, we're shifting from code being reviewed specifically on GitHub by agents, well, previously humans and now agents, to now codes is specifically just getting reviewed in your harness without any sort of oversight or commentary or anything that sort of navigates directly to your shared code base.

**[07:44]** So with that being said, like what I've navigated is I've created this thing called a twin reviewer. And this as well is open sourced. So it is, and I did not have this open, but, oh, actually, TwinReview is not open source. I realize I never open source it because I got sensitive data. But what I've done is actually set up that same pattern using Fireworks and using Fireworks to post-train specifically. And what's cool about this is, like, I've looked for any sort of pushbacks, apologies, any sort of golden sessions,

**[08:16]** sessions that actually have been marked as you should probably pay attention to this and also regressions for any things that usually agents will just fall over. A lot of times it turns into like an agent will start reinventing Go libraries that already exist. That usually is granted to be pushed back. Ideally, you should push back on that. But again, if you don't know these libraries exist, you probably just take it for face value and then you're reinventing things like Kubernetes,

**[08:42]** which sounds like an overstatement, but we've seen it reinvent things like mock libraries for testing, etc. And very popular code base, or very popular open source projects. So that's essentially it. This is basically, if you're going to push back and you're going to have some really, really valuable insight under reviews in your code base, my recommendation is take a look at opportunities within the traces to maybe train or post-train a model or create your own harness for reviews locally.

**[09:14]** Choose your own adventure. I think you could actually do a lot of this by just building your own harness. But if you did want to use a Quinn 3-8B, which I've done specifically in this situation, you'd also approach that. A lot of the stuff is available to you, a lot of tools. What I did actually to start is I started taking the paper traces and creating skills. Skills that I can then specifically do things like check the tapes. So if you have a database, which tapes specifically is a Postgres database local on my machine.

**[09:43]** So you don't have to use the paper console. Actually, paper console is currently waitlisted. So probably best use case is going to use something like tapes or a brain trust or something similar to capture your traces. And then what's cool about this is once you have skills, you can create evals. Once you have evals, you can start post training on a Quinn model and for specific reasons, for identifying if rush code is up to speed to how you're writing code across your organization.

**[10:11]** So I did write a blog post around training a model instead of writing a skill. My recommendation is probably write a skill first. You can probably get most mileage out of a skill today. and I specifically across my team we had about almost 80,000 sessions that we could create skills from which is pretty cool. Cool thing about this is also you do specialized fine tuning or direct preference optimization. The latter is going to take a lot more compute or a larger

**[10:37]** some large hardware to do that so probably specialized fine tuning. If you know about QuickQ or that's how I'm doing this I'm quantizing it on smaller GPUs like a 5090 and if you don't know about specialized fine-tuning this is like writing notes in the margin of a book if your book is your model the notes in the margin are your weights or your adapters, rather. So the weights you generate on top of the model that's already been pre-trained. Cool. And I did this, as you saw, on a Quintin 4B model. It works pretty good.

**[11:07]** I did try to do this on some larger models so specifically for direct preference optimization it took a lot of compute the only time I could make this work is by using NVIDIA GPUs on the Brev service or actually I never got access to some of the stuff on Fireworks so I only did smaller six thousands but if you if you care to know direct preference optimization if the margin notes are your specialized fine-tuning dpo is going to be like your cliff notes uh not not

**[11:40]** possible doing a small language model or a small 4b model uh you would need like 70b plus uh which is going to take some hardware uh me specifically i didn't have any as hardware local so i had to use um the services that i mentioned fireworks and well not even fireworks brev was the only one i can get access to at the time good luck if you can get access to larger uh well you got to prepay a for this stuff. So best of luck on that one. But my suggestion is create skills.

**[12:07]** Try out tapes.dev if you're interested or leverage the tool that you have at year already. And reminder, you should probably read this book. This is a great book if you think about, you know, how we're looking forward into, how we're approaching this world when it comes to AI and vibe coding and leveraging agents to basically build your software factory. And I do recommend, please check out Adios Mani's blog post. has a series of these on the X. I think they're all great.

**[12:34]** Definitely take a look at them. He's got some clear-minded dots to check out. I'm BDougie, and I do appreciate you watching this video. I've tried to keep it brief because it was pretty straightforward. Hopefully it was. Cheers.
