---
title: "The harness has to finish the job"
speaker: "Joey Wang"
org: "Harvey"
event: "AI Engineer Code Summit 2026"
date: 2026-11-11
video: https://www.youtube.com/watch?v=ZZ19zhYnDKY
duration: "12:56"
channel: "AI Engineer"
crawled: 2026-12-24
---

# The harness has to finish the job

> 演讲者：Joey Wang（Harvey） · AI Engineer Code Summit 2026 · 2026-11-11 · [演讲页](https://ai.engineer/code/2026/talks/online-harvey-agent-platform) · [视频](https://www.youtube.com/watch?v=ZZ19zhYnDKY)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:00]** >> Let me start with one number from last month. On average, more than one agent has started on our platform every single minute, day and night. And honestly, the agents were the easy part. Hi, I'm Joey. I bu the cloud agent platform we built inside Harvey. After 10,000 PRs, the biggest lesson I can share is this. The thing that broke was an agent. It was everything around them. So what does one submit add up to? 10,000 PRs that an agent wrote. And it isn't just Tax team playing with a toy.

**[00:43]** Last month about 460 different people at Harvey use it. And over the summer it stopped being only about code. People started asking a data question in Slack and getting answers back. My favorite recently someone on our marketing team drop a prototype and a talk track into Slack and ask for a story book for a product video. Once the harness exists, people bring the work that you never plan for. So a promise up front. This is not a talk about models, Evos or leaderboard.

**[01:21]** This is talk about hardness, odd things around the model, checking out the ripple, holding the key, opening the PR, getting the merged. When we first wrote about Spectre back in April, we put it like this. At some point, a harness become the product. Now, whenever I tell people this, I get the same question. Why on earth would you build this when clock or cursor already exist? My answer, we don't compete with it. We run them. And here's how I see it as my own view. Agents on your laptop are

**[02:01]** powerful, but they don't scale. You can realistically run five to 10 of them. Pass that you need a cloud. And cloud needs our secrets, our real stack, our alerts and tickets, one set of rules and enough capacity that nobody gets starved. Those single two owns that for us. So we build layer and that layer exactly what broke. So I want to tell three stories today. How we stop competing on writing code. How we let any agent drive and were broke once they did. The first story start with the

**[02:40]** question we keep hearing. More of our engineers were using cursor and they ask how do I get our secret there? How do I test against our real stack? We could have rebuilt all that inside cursor and then again for next two and the one after that. Instead answer became one sentence just ask cursor to use spectre and that's really the whole idea. People will always have a favorite agent and the favorite keeps changing. So pick yours clock codeex cursor dot slack are

**[03:18]** your own hands. Start on your laptop push the session to the cloud. Put it back. That's how spectra sits underneath all of that. Because once the code was written the real work starts picture appears day alert fires in Slack at 2 in the morning. An agent picks up nobody typing. It writes a fix, spins up real copy of our stack and post the proof on the PR. When C fails, the follow-up loop reads the failure and pushes another fix while everyone still sleep. By morning the PR

**[03:58]** sits in one review queue under the same rule as other PR whichever agents wrote it. The owner gets a notch and only once they are working day starts and once approved a agent can automerge it. If you only build one of those stages that I described build a follow-up loop. We switched it on for everyone in early October and that months. Four out of five agent PRs merge into our backend PR had been through it. That's the difference between agent that write code and an agent that finished

**[04:38]** the job. And then there's the knowledge. Every team has that one person who knows exactly how to test the tricky service which flag you never touch. And that knowledge leaves in their head. of their laptop. So we gave it a hope projects. People write down what matters. Adrian write down what they learn. Team pings the skills you trust and there's a record of who rent what. Any agent working in the project read the same page. My personal view whichever agent you pick the audit trail and the tracks

**[05:16]** should be the same. The second story is about rule. Back in May, if you want a spectctor to do something, you open a browser tab or tacking Slack. The whole mouse, exactly one task came out from terminal. So, we made a rule. If a person can click it, an agent can call it start a task, turn on the follow-up loop, arm, automerge, publish a page, all from CLI, which means your laptop agent can call it A agent inside the sandbox can also call it. Even CI can call it too. And

**[05:56]** then people ran with it. By October, the command line was starting about 6500 ts a month. The web app didn't shrink. Everyone else just grew around it. Task started from the terminal were merging and task started in browser. And the new kind of user showed up. people who start hundreds of tasks a month and never open the app at all. And this is where it gets fun. In October, I had a big task. So I bought code session and asked to be the coordinator. It split the tickets into 10 different

**[06:36]** milestones. Get one for me and the rest to spectre with hundreds of tasks. Each has its own sandbox to validate end to end. Then at the end of the October, our it give everyone tragic dots. Mind now watch Spectre for me. It list the question Spectre is waiting on. Draft my answers and once I say yes, send them back. I actually DM to my friend like that. I just use cursor clock code or whatever to spam spectre. Now well that's the dream, but it's also the problem. A quick detour. When we look at

**[07:16]** where our task time actually went, the slowest step wasn't model syncing. It was get just checking out every ripple we own took over a minute on average. The fix keep a copy of every ripple on every machine and let each test borrow it. The third story is the one where it broke in mid August. A release goes out with a bug. That bug triggers alert that fires once per workspace. So one bug become hundreds of alerts all landing in one single sack channel. Someone has set

**[07:55]** up workflow that tag our agent on every alert and every tag started task. On normal day those task started about 50 task. That day in about 4 hours they started around 900 900 agents all chasing the same bug until that wasn't room left for a single note. The fix was almost boring. A repeat alert now joins the investigation that's already open. Two months later it happened again and this time it wasn't a bot. On October, the engineer did exactly what we've been

**[08:34]** asking everyone to do. Hand work to Spectre. About 950 test from the command line in about 3 hours. Nothing in our platform can work. The cluster filled up and everyone else work set in line behind one laptop. That's not a user problem. That's our problem. Four days later, we had a real fix. A fail launch queue. Now starting a task gives you a place in line. And the dispatcher started when there's room. People sitting at a keyboard goes first. Everyone gets a fair share and can

**[09:15]** borrow more than the cluster is quite. And whenever you start a task, you can see our placing line. When we hit it with a 300 task bursting low test, the task lit went from almost two second to 70 milliseconds. So did it work? When it's the busiest day of every week back in August, two certain task and about one in hand didn't finish. Then in November 4th, more than twice that and much better in the finish line, but we still have some room to grow. I will be modest, we change several

**[09:55]** things at once, so I cannot tell you which fix mattered the most, but the birds kept getting bigger and the platform kept up. And just when that was on the crunch, the model neck moves. At the end of October, our dev platform team raised an alarm. PRS across the company had jumped at around 60% in a single month. A merge that used to take 15 to 30 minutes was taking over an hour now. And merge Q kept having to be switched off. So now a PR rebase onto main rerun CI and merge if it's green.

**[10:36]** If main breaks, everyone CI breaks with it. Alterately, we haven't cracked this one yet. But before I go, there's one more thing. While we were busy fixing all it, something else was quite growing. Most of what I've been showing you start with a person asking the fastest growing source of the work on Spectre doesn't. These are automations agent that wake up on schedule on an event and just do the work tri alert review the PR write the post. Last month about 110 people had

**[11:18]** automation running and we learned to give them a guardrail on day one. If one fails five times in a row, it switch itself off and it can carry a budget or expiry date because when no one's watching, an agent can start thousands of tasks, too. So, here's what I'm chasing next, and I don't have an answer yet, honestly. What if every Slack channel had its own agent that never locks off? One that follows competition and start work on its own. What if every pure proof it

**[11:53]** works before a human even look at it? Today only one merge in 20 carries that kind of proof. And how do you merge when agents never stop opening PRs? Ask me again six months. I will tell you what broke. If you're building something like this when you work, here's three things I do again. Oh, what happens after code is written. Make Eric action something an agent can call and cap what an agent, human or alert can start before they find out what they can do with it.

**[12:32]** And one last thought, that's my own view. Engineers can write code with whichever agent they like. The work that's lost is the harness that runs it, checks it, and get it merged. Thank you so much for watching. Come find me on linking if you are building similar things.
