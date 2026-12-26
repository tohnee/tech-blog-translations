---
title: "Judgement is the last job"
speaker: "Ishaan Dey"
org: "Google DeepMind"
event: "AI Engineer Code Summit 2026"
date: 2026-11-12
video: https://www.youtube.com/watch?v=y9JtCCZP2MQ
duration: "13:28"
channel: "AI Engineer"
crawled: 2026-12-24
---

# Judgement is the last job

> 演讲者：Ishaan Dey（Google DeepMind） · AI Engineer Code Summit 2026 · 2026-11-12 · [演讲页](https://ai.engineer/code/2026/talks/ishaan-dey) · [视频](https://www.youtube.com/watch?v=y9JtCCZP2MQ)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:00]** Hey, everyone. I'm Ishan, and I work on anti-gravity at Google DeepMind. Today I'm going to talk about the future of building products, what judgment looks like, and some lessons that we've learned from shipping antigravity at Google. So, antigravity is a tool to get work done with agents, and we're trying to make the best interface for developers and knowledge workers to do high-intelligence tasks. The software engineering we used to know has completely changed.

**[00:33]** We can do things now that we wouldn't have even dreamed of a year ago. A sentence can turn into an operating system, and my voice can create a AAA game. So what's left for us? The tools we use have changed. We used to use the code editor. It's been around for decades. But now, every year, if not more often than that, there's a new paradigm for how to do our work. It redefines what our work even looks like. And on the side of building products, That's changed as well.

**[01:08]** We used to spend a lot of time up front, figuring out the right thing to make, because building was expensive. It took a lot of time, effort, and resources, so we ideated more and invested more in that phase. This is completely flipped, where now you should still understand the problem you're trying to solve and how to go about it, but if you want to make something, it can exist just like that. You can try it, feel it, get feedback, and understand the nuances that you might not have

**[01:39]** realized about it before, and use that to inform how to move forward. This is exciting, but it's also a little bit deceptive. It's easier than ever to just turn our brains off and blindly accept what's made for us. So if anything can be made by anyone, then it's more important than ever to know what what the right thing to even make is. Everyone knows their own definition for what taste or judgment looks like. And I think that's OK. That's good. Because we all work in different ways, and we're all working towards different things.

**[02:15]** But by the end of this talk, I'm hoping that I can help you form a little bit of a clearer idea on what judgment in building products looks like to you. I've gone from the scale of working at startups to now at Google DeepMind, where the scale is, it feels pretty incredible. We're making frontier models, and on the product side, we're able to use this internal frontier to build the interfaces that will use the next steps everyone will see in intelligence.

**[02:42]** We're very close to the research, and we can experiment and iterate really fast and ship to over 100,000 people inside Google. These people at Google are using antigravity internally in really ambitious and unique ways. And this creates a really cool feedback loop where we can continue building and do awesome things. I want to walk you through three big lessons that we've learned from this cycle. So I think we've all seen this first pattern of the tools we use scaling up with intelligence.

**[03:15]** We used to build products in a pretty relatively straightforward way. We had to identify a problem, understand it deeply, and make something that people want with a clear target. Now that target is moving. The ceiling is going up for what's even possible to make. And with that, the possible value that you can create in the products that you build is changing as well. So I'm always coming back to a few thoughts whenever I'm working of what we can achieve now

**[03:44]** and what's just past the edge of what we can achieve. And we've seen this look like two main ways building at DeepMind. As our models got better earlier in the year, they got better at communicating with and orchestrating each other, we created systems for teamwork to do more ambitious work. We stepped up in intelligence to let users do more. At the time, it was awesome. You could create operating systems and really cool things we've never seen before, but it

**[04:12]** was also pretty prescriptive because the models needed it at the time. More recently, this has looked like our version of agent swarms. You can actually try this now in anti-gravity. But this has been creating a ton of value inside Google for us. People can be more ambitious, there's more agents working together, and we're able to relax the constraints to achieve more. You can bet that with the next models coming out, we'll see even more cool patterns and

**[04:37]** things we didn't expect. But I think we all already kind of knew this. We've been seeing this for the past few years. All the tools we're using are just adding more and more new, cool ways to scale up with intelligence. But the second way I've seen evolving with intelligence look is a little bit trickier, because being ambitious does not always mean adding more. Let's go back in time a little bit and walk together through a decision in the product. The way we used to use AI tools looked very much

**[05:09]** like a structured turn-based format, like this. I would ask for some small scoped change, for example, editing a few files. The model would do it, and then we'd move on to the next thing, step by step. It made sense at the time to be able to cue instructions so the next things I wanted could be delivered to the model one at a time. They might not have been smart enough to get everything at once, but it made sense to give it limited context progressively it could get the work done bit by bit.

**[05:37]** Fast forward to now. There's a lot more going on. Long running agents, asynchronous tasks, external triggers, and everything else we're doing. Things are looking more complicated, and the agents are also smarter. So maybe the decision we made in the past might no longer be correct. Maybe a better pattern looks like treating the agent more as an entity that can make better decisions, and giving it user intent immediately, just like this. Maybe it'll choose to orchestrate to a bunch of worker agents,

**[06:07]** or do the task after we're done the current task at hand. It's smarter, so it can decide for itself. The decision we made in the past can easily become obsolete as intelligence grows, and you need to challenge your prior assumptions.

**[06:23]** If we separate the timeline of what we can achieve into three clear parts, if you build too far in the past, it'll be obsolete. If you build too far for the future, it could be visionary but impractical. It's important for us to ideate quickly and work towards building in the right time window create the most value. Challenge your past assumptions and rebuild your foundations to create good systems that scale with intelligence. With these foundations, we've seen another really awesome pattern evolve or come out

**[06:55]** at Google where we see the value in creating a platform for ambition. So, something like this might sound familiar. I used to use design tools in a very manual way. I'd create frames, build user interfaces manually, and create things by hand. And the tool, if we look at how it changed from before to now, it looks pretty similar, but the way I use it has completely flipped. Maybe now agents are creating hundreds of visualizations for me to go over very broadly before I go deeper into something.

**[07:30]** building software now doesn't always look like giving the user value in a very clear and deterministic way users can create their own leverage and make room for their own ambition let me walk you through how this has looked for us in our product there's a lot of room for extensibility people can build specialized tools that work for them and this can often end up leading back into the product. I'll show you some examples. Personal software can come up where I can make a dashboard

**[07:59]** where agents will scan across feedback channels and bug fixes to show me all this information in a way that just I like. Maybe it'll look like software for my team, where designers can create the tool that works just for them, where they can collaborate visually on demos. This can also branch out even more. The science team at Google is doing some awesome things with their science plugins. We're creating this platform for ambition for a wide range of users to create their own value

**[08:27]** and create their own leverage. And this can actually feed back into the product you're making at its core. The agent swarm example I mentioned earlier actually started as a plugin through our extensibility system. It's created a ton of value internally for us at Google. And by giving the users surface area to explore and create value for themselves, we were able to learn from it and iterate in the product to make the core better. Let your users be ambitious

**[08:56]** and watch it feedback into your product to create more value for everyone. The last principle I want to go over kind of applies to all of this. There's a lot of great talks at this conference about software factories. You know, it's really exciting. We can give our agents ways to build more, verify more reliably, and ship faster. It's exciting. But if all the parts of what software engineering used to look like get abstracted away, then how do we define what the remaining value in our human judgment is?

**[09:32]** I'll argue that human judgment is more important than ever. If I ask an agent to, say, make this slide better, maybe it'll add some visualizations and a bunch of dashboards and cool colors and everything. Maybe it'll rewrite the whole slideshow in Rust. So it'll solve every problem, but does every problem need to be solved? Take, for instance, what the agent manager looked like around a year ago when Antigravity first launched. If we want to make it better to an agent, that might look like adding a lot more detail.

**[10:06]** Ship everything. Add more detail into every single step the agent is taking and give the user knobs for everything. It might be better in some ways. But it's easy to blindly accept the first thing that we're given. What does better even mean to us? If we're trying to make a better agent-manager interface, maybe that looks a little bit different. Maybe we need to ship fast, but understand at each step of the iteration process what better actually means to us and what the next direction is.

**[10:38]** Let's start here. Better might mean simplifying the interface, only showing the user exactly what the latest thing the agent is doing semantically. So they're not shown a wall of text and tool calls. That might not actually matter. Maybe it looks like simplifying the whole interface to give the user less cognitive load so that they can multitask easier and be able to achieve more in a different way. So this kind of brings us closer to what antigravity looks like today.

**[11:14]** All these steps along the process have brought us closer to what good means. And we're making a lot of improvements fast, so I'm excited for you all to see it. Now's the time to try many things. Be ambitious. It's more exciting than ever, and it'll actually get more exciting as the models get better. Try many directions, but take a moment to think. Use your human judgment. Just because you're finished creating something first, which can be done in an instant, it doesn't

**[11:46]** actually mean you're done. Think about what you're actually trying to achieve and how the thing you're making feels. Iterate quickly, identify many directions you can go in and try them, but arrive at the right thing and go deep into that. So make time to think, make room to think, and use your human judgment. To summarize, some of the lessons we've learned involve scaling up with intelligence, which doesn't always mean adding more. It could mean rebuilding your foundations.

**[12:20]** Take these foundations and enable your users to be ambitious in new ways you might not have expected before. And at the end of all this, when we're shipping faster and faster, make room to think and protect the human side of software engineering. At Google, this has led to some awesome things by creating a platform for ambition. Improvements to YouTube, better video decoders, and memory optimizations. As for DeepMind and anti-gravity, it's a more exciting time than ever, with new models coming

**[12:48]** out. And on the product side, we're also moving quicker than ever. These are just some of the future launches we've announced in the last two weeks.

**[13:02]** And we're continuing to use the principles we've covered today to work on the future of interfaces for higher intelligence. I'm excited for you all to see it, and I'll leave you with this. This new age of software engineering is actually worth celebrating. Agents might be doing more and more, but it's also more important than ever to solve real problems and use good product thinking. Protect your judgment and build things that people want. Thank you.
