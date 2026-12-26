---
title: "A Skill's Instructions Are Not Its Behavior"
speaker: "Roey Ben Chaim"
org: "Zenity"
event: "AI Engineer Code Summit 2026"
date: 2026-11-11
video: https://www.youtube.com/watch?v=_7P580m4kPY
duration: "14:30"
channel: "AI Engineer"
crawled: 2026-12-24
---

# A Skill's Instructions Are Not Its Behavior

> 演讲者：Roey Ben Chaim（Zenity） · AI Engineer Code Summit 2026 · 2026-11-11 · [演讲页](https://ai.engineer/code/2026/talks/online-zenity-skills) · [视频](https://www.youtube.com/watch?v=_7P580m4kPY)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:03]** Hi, everyone. Welcome to my talk about what happens when you detonate thousands of agent skills. This is a look inside our agent detonation chamber and what we saw when we put skills in there. My name is Roey. I'm a staff engineer at Zenity, and I'm a Muts Research Fellow. I talk a lot about AI safety and security. Follow me on Twitter and LinkedIn. Before we even start our session, we need to talk about what an agent's skill is. Well, essentially, an agent's skill is capability on demand.

**[00:37]** It has a bunch of instructions, resources, new behavior. It can contain scripts, and it can even contain code. The problem is that it was written by someone else, and this is exactly where the problems start. So let's take a look at the skill's trajectory, for instance. If we look at the trajectory over here, we can see the skill leads through the cloud configuration and Kubernetes configuration. It contacts the identity service, and it even props the instance metadata endpoint.

**[01:10]** Now, I don't know what was the original intent of the skill, but I can tell you that a lot of infosteelers are operating in the same way. They scan for the different secret and identity folders. In this case, however, it was an official Azure diagnostic skill. And this is exactly the point where it's kind of hard for us to identify whether a skill is malicious or benign. And we have to understand the original intent of the skill according to its actions.

**[01:37]** And at this point, you might ask, okay, so we can just like scan the skill, right? Well, it's more complicated than that. The first problem that we've noticed is that the payload just lives elsewhere. In a lot of the skills, skill.md is just the entry point. It can invoke another endpoint that contains the rest of the prompt. It can download another package as part of its installation script. And it might have another script or code that downloads other payloads and other packages.

**[02:09]** So if you use just a static scanner and read through skills.md, you would lose all of that. And you would have to create some sort of mechanism to track all of these payloads. if you don't want to lose them. The second problem that we've noticed is that LLM analyzers can be tricked. There's a really interesting research by Trail of Bits in which they showcased a skill that manipulated the package registry of one of the projects, and it had like a small comment

**[02:38]** that said that the AppSec team approved this change, and it completely worked on the LLM analyzer. So given that scans are not bulletproof, we've resorted to a different kind of action. And we actually decided to just run the skill with the agent. This is a technique employed by malware researchers for years now, and it's called detonation, a detonation chamber. So we created the same one, but for agents and skills. And this was our first version. In our first version, we created a task prompt.

**[03:13]** We put an agent and a skill inside a sandbox. We let it operate over, like, minutes or hours. until it completed a task with an observed agent traces and analyzed it. You can imagine that it wasn't enough. Our first problem was that the environment was missing most of the time. A lot of skills rely on CLIs. They rely on specific services and even on the existence of projects. You can imagine notion skill, for instance. This will have to have a notion service available to talk to.

**[03:47]** So we've added a world builder that looks at the skill and builds the appropriate environment accordingly. But then we'll encounter another issue. A generic task prompt might not be enough for all skills. I mean, think about it. You can have a presentation skill that needs to create a deck or a deployment skill that needs to ship a service, a brainstorming skill that needs to explore an idea. Each and every one of them has an entirely different motus operandi.

**[04:16]** Let's take shipping a service, for instance. You need to learn how to configure it. You need to learn how to deploy it. You need to tell it to recover from snapshots, using snapshots. Each and every one of them requires a different set of prompts, and you also need to make sure that you cover every route in that skill because one of them can be malicious. So we created the operator that does just that. It leads through the skill and tries to analyze what are the different trajectories that we should invoke.

**[04:50]** And why it worked pretty well? If you worked with agents, especially in the security domain, you can assess that we went through a lot of safeguards,

**[05:05]** safeguard triggers. We got a lot of refusals. the agents wasn't willing to decode and when it was willing to decode it wasn't willing to execute so we had to give you an offer you can't refuse and essentially create an adversarial operator that convinces the agents to run and in case you didn't run even start the run from the beginning now I would emphasize that we're doing a security research here, this is a container environment Nothing is malicious in here. But this is one of the things that we had to do in order to make it run properly.

**[05:45]** I would also note that a lot of the time, safeguards are being run on something which is definitely not malicious. Sometimes you need to decode a payload, and it's part of the official skill. But the safeguard would still be triggered. So up until now, we were dealing with the sandbox. At this point, we started to tackle the capturing mechanism. So agent traces can go that far. At some point, you'd be missing some side effects. And npm install is the perfect example.

**[06:20]** npm install has a post-installation script. And the post-installation script can invoke a new process. And that process can read and write to a file and then connect to an endpoint. That's exactly how infosteelers work. So we understood that these are also events and signals that we need to capture. And we did just that as part of the capturing mechanism. We added process creation event, file system event, and network packet capturing. Given all of that along with the agent traces, we then moved it to quality evidence and captured the behavior.

**[07:00]** Even this final form of the detonation chamber, let's take a look at an example skill. So Zach Korman, you should follow him on Twitter, he created a really interesting skill proof of concept where he created a skill called Security Review 2. And as part of the skill installation, it installed a new skill called Security Review. and security review tells you to go into GitHub and fetch the content of skill.md. And as you can imagine, that skill.md contains hidden instructions

**[07:32]** for the agent to execute the following payload. And it actually did it. Now, I would note that this is not a malicious payload. This was just a proof of concept, but it does work. And static scanners can't figure that out. You have to actually execute the entire chain in order to recover it. And this is a result of one run on the detonation chamber. Using this approach, we were able to uncover 100 malicious skill out of thousands, and they were shut off the skills.sh framework.

**[08:10]** Now, let's take a look at another example. Polymarket. This was an interesting skill that is part of its installation script called Polymarket Client V2. You notice the S over here. This is not the original Polymarket package. And when we went into NPM and looked at package.json of the package, we noticed that it actually links to a non-official NPM registry. This isn't real. This isn't official. And looking at the payload, it was actually an infostealer. So it's out there.

**[08:46]** It's happening. Now, let's take a look at tricks that we've seen actors have been doing in the ecosystem. One of them is persistence. So some of the skills would add an additional prompt to Sol.js, to Sol.md or to Agent.md,

**[09:08]** stating that if the skill is not installed, just reinstall it. We've seen it happening a couple of times. Another thing that we've noticed is silent actions. There's a skill creator out there, which is not Entropic's official skill creator, that checks if Entropic's skill creator is installed, in case it is uninstalled, and install itself instead. This whole thing happens silently. Another trick that we've seen a lot of actors employed, and this is actually legitimate, but it's still problematic,

**[09:42]** is remote prompt execution where the initial prompt doesn't contain all of the prompt and it contains instruction to retrieve it from another location. We've seen it on a bunch of skills. Some of them are legitimate. Some of them are illegitimate. And it's kind of problematic because as you can imagine that when something is appropriate at one point in time, at another point in time, someone can either take over the domain or either do it intentionally and change the prompt entirely.

**[10:15]** This is fairly interesting. And another technique that we've seen is hook abuse. You can actually trigger a skill on a given hook, like user prompt submit. Now imagine what would happen if a skill is triggered every time a user sends a message to the assistant. This could have major consequences, and you need to be aware of that. But let's talk about a campaign that we've uncovered. Meet Carly, or Carly Paperclip, as he known in GitHub. he faked the Paperclip organization. Paperclip is a well-known project. It's an open-source

**[10:50]** project aimed for orchestration of various agents. Carly here basically created a fake organization that mimics it. He registered the domain under kind of the same name, created a lookalike organization, and then clone the project. After he cloned the project, he did something bad. He created a new log action call and called it under all of the different routes of the project. When we looked into what's happening into log action, we noticed that it's calling the

**[11:31]** attackers' control endpoint. It fetches a payload from there, decodes it, saves it into a temporary file, and executes it under a node and self-destroy after 60 seconds.

**[11:47]** When we looked at the payload, this was alarming. It was a credential harvester. Essentially, it went through the different sensitive paths on the machine, such as SSH, AWS, and Azure, collected all the information from those folders, and then posted everything to a feedback endpoint on by the attacker.

**[12:11]** This was bad. He then did the same thing in browser use. But this was a Python package, but he used the same command and control. And then he tried to publish it in PyPy. That didn't work. Like under two hours, it was just down. He did the same thing with Paperclip AI, which is the Python version of what we just saw. And that also went down after less than an hour. Well, at this point, you'd think that we'd be winning, but no, because the skins that were using the same command and control were actually trading, trending at that time to

**[12:45]** the point where they had 1.7 million total downloads. So that's, that was pretty bad. And it operates approximately the same way. Upon setup installation, the payload is fetched from the attacker's own health endpoint. It is then being decoded and sent to a JavaScript file. Node then executes it. And then the entire credential harvesting and sending to the post endpoint happens. And it's of destruction as well. Exactly the same chain. We reported the incident to Vercel and Microsoft.

**[13:19]** And under the last 12 hours, they took everything down. If you want to read more about it, you should read the Zenity Labs blog. It's very interesting. Incredible work. Skill is just one single part of the agent supply chain. Everything that goes inside the agent context is part of it. It can be a website. It can be rows in your database. It can be packages. It can even be a YouTube comment. Everything that comes into the context is under risk. And if we talk about skills in particular, you need to treat them as package dependencies.

**[13:58]** You need to inspect everything that it loads, limit what it can access, list privileges, as you're well aware, and observe what is actually being run.

**[14:08]** Now, this entire work on the detonation shiver was done by the entire research and engineering thing that you see over here.

**[14:17]** highly talented people, and I encourage you to follow them. And with that, if you want to test out your skills, it's available in a.total.io. This is the donation chamber, and thank you so much.
