---
title: "Your agent hates your CLI"
speaker: "Ayush Bhardwaj"
org: ""
event: "AI Engineer Code Summit 2026"
date: 2026-11-12
video: https://www.youtube.com/watch?v=y9JtCCZP2MQ
duration: "12:18"
channel: "AI Engineer"
crawled: 2026-12-24
---

# Your agent hates your CLI

> 演讲者：Ayush Bhardwaj · AI Engineer Code Summit 2026 · 2026-11-12 · [演讲页](https://ai.engineer/code/2026/talks/online-ayush-cli) · [视频](https://www.youtube.com/watch?v=y9JtCCZP2MQ)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:00]** Hi, I am Ayush. I built a CLI that lets your agent reuse context from your past session across tools. While improving it, I realized why my agent secretly hated my CLI and what you can do about yours.

**[00:15]** CloudCode wanted one setting from a docs page, so it downloaded the whole page, grabbed it, and kept the result at 40 lines. Codex wanted to know how many dependencies were vulnerable. It asked the whole JSON report and kept the last 40 lines where this report puts the totals. Cursor ran a test suite, found one failure, and kept the last 80 lines. All three cuts kept the information shown here, each one encoded in an assumption about where the answer sits in the output.

**[00:46]** That can hide friction from the people who build these tools. One pipe tells you very little, the same pipe written again and again can point to something your tool is missing. These are real calls from my own transcripts and the cloud code one was the agent reviewing this talk and it still couldn't help itself. Agents can work around friction without filing a bug report. They write a little program around your program. In June, Sanity, the content platform, wrote up their MCP server. More than 20,000 agents, about 3 million tool

**[01:20]** calls since launch, and not a single bug report. So they shipped a GIF feedback tool. Once the agent had somewhere to complain, they started expressing what's wrong. But you You don't need a feedback tool to start. Feedback is already sitting somewhere in your transcripts. I extracted about 20,000 agent calls from my same transcripts. 14 CLIs appear in that sample, git, github-cli, cargo, curl, npm-docker, and others. A quarter fed output into filters such as head, grab, tail, python, sort, or wc.

**[01:53]** For read-heavy commands, it's more than half. Git show and cargo test 62% each. Some harnesses pipe far less, codex for example, lets the agent set an output limit on each call.

**[02:07]** And pipes don't only cut noise. In bash, without pipe fail, a pipeline returns the exit code of its last command. So let's say you pipe cargo test into head. It can report success even when the test failed. Here's one example on the screen, a compile error and a green dot. The status was wrong, but the agent could still read the error. A pipe can also cut the error itself, which is worse. In a cloud code issue on GitHub, a user reported it a script through a reference error and

**[02:41]** exited with an error code. Tails showed three harmless lines and Cloud reported success. The error never reached the model. So my advice would be to fail loudly. when a tool fails, make the very last lines a short summary and a part to the full log. I learned all this while tinkering with the CLI I built. It's a small tool that lets coding agents search their own past sessions across cloud code, codex cursor. It shifts with a skill so the agent can decide when and how to call it.

**[03:14]** Agents are the users that I'm studying. My October audit recorded about 1,000 calls and that's my small case study. The method works on anything your agent calls. Just look at what they do right after the call. 80% 4 out of 5 times an agent opened an old session with my tool. The output went straight into Crap, Sad, Head, Tail or Python. I call that the pipe text. A pipe keeps junk out of context, and that's fine. The text is that the agent writing that same cutdown command by hand every single time.

**[03:50]** It's small each time, and it mostly works, but each one is another guess about where the answer is. The fair objection comes from a hacker news thread about designing CLS for agent that I was reading. The command says to leave it to the agents to choose how much output to read. agent can pipe through grab or head perfectly well. Well, they can and for one-off they should. I'm not against that but across those everyday CLIs I found 83% of pipes fell into the pattern

**[04:21]** seen at least 10 times the same CLI subcommand and pipe tools. The arguments past could differ but the agent keep asking for the same things. I understand the output they're cutting is probably big. I opened one long session with my tool two ways. The whole thing, 1.2 million characters and that's why the agent spy. Just the part around the search match was about 3,000 characters. Harness is do-cap output but a size gap does not identify the relevant messages.

**[04:53]** Selection flags on the other hand let the agent tell your tool which part it wants. So based on my experience and improvements I made to my own tool, I'll give you three examples. Read the left column as the bug reports. So starting with the first one, filtering with RG and said means let me pick the part I want. So my read command view can now written just the part around a match, only the matching messages or the last few with a size gap. Second example would be Python over JSON.

**[05:26]** So Python over JSON means give me fewer fields. So search got a compact mode one line per hit about six times smaller than JSON with the same results.

**[05:37]** Inspect command in chat history summarizes a session. About a third of inspect calls came from agent looping over several sessions by hand as you can see with the for loop. That means let me ask several about several at once and now it's one call. As you can see, my roadmap was in the commands around my command and I had to learn from that.

**[06:01]** InfraCost, the CloudCost tool, wrote up the same discovery in May. Their agents were writing JQ and Python pipelines over JSON dumps, so they moved the filtering into the CLI and added a compact format and a skill to teach it.

**[06:13]** Plain Cloud with none of that got 0 of 6 hard questions right in the testing and with it, 6 of 6 and cost across the benchmark also fell 41%. On Hacker News, the person who wrote that post said that reading those agent logs felt like watching usability tests and I couldn't agree more. This part might sound trivial and obvious. Once it's in the CLI, teach your agent it's there with the skill file or the help flag. But agents take their teaching literally. I made some changes that turned my deep flag

**[06:46]** into a no-op. I left the skill telling the agents to use it to see what they do, would they find out or not. 95 searches out of 95 still passed it. After that, two sessions loaded a rewritten skill and that no longer told them to use it. None of the searches passed deep flag and both tried new flags on their first read. So your skill.md, your help text, your error messages are the interface. That also means stale dogs are bugs because your agent will keep following them. Once the new flags reach agents, nearly every search used

**[07:23]** compact output and nearly every reduced the new flags. Piped read fell from 82% to about a quarter.

**[07:36]** You can get real levels and test cases for your tool easily. If you use it every day, they are already in your transcripts. The commands agent really ran are the test cases and what agent did immediately next is a rough answer key. Replay those commands through your old build and your new one. If you change the ranking, check that result the agent went on to use still comes out on the top or not. If you change an output format, check that nothing went missing.

**[08:02]** If you change the default, see which commands now behave differently. And when an agent read a call with different arguments, you have probably found a failing case. The answer key is only a rough guess at what the agent wanted. Keep a few cases back and use those to score your fix. So after analyzing 20,000 invocation, if I were to start all over again, this is what I would build first. 55% of the measured pipelines used only head, tail, or set downstream.

**[08:33]** That points to demand for smaller slices. So ship ranges and limits before anything fancy. A flag only helps if agents reach for it. GitHub CLI's list command have a limit flag. An agent used it 81% of the time. The counter example would be cargo. For cargo test, quiet mode, prints a character per test instead of a line and still reports failures. Agent passed it on about one cargo run in 10 and piped instead. So teach the flag in your help test and your skill.

**[09:06]** And make big outputs print less by default and say how to get more. For example, end with something like showing 20 of 300, add offset flag 20 for the next wage. One way to ship several of these at once is an agent mode. Your CLI notices an agent is calling it and prints differently. Agents like Claudecodes set an environment variable in their cells so your tool can spot them. DuckDB shipped one. At a terminal you get a nicely drawn table but an agent gets a plain one that says how many rows were left out and how to get them.

**[09:41]** A huge query stops early and says so and errors come back as JSON because agents read them better. It's the same list as we have been just through and it cut the output model read by 59%. However, the tokens saved were nearly 0.5% of all the tokens the model read. So cost and runtime didn't improve. If you remember, InfraCost agents started getting answers right. DougDBs were already there. So measure turns and write answers, not just tokens. might be thinking, I'll ask my agent to do all of this.

**[10:18]** They are not that good at this yet. At least not one-shotting it. The design is where it goes wrong. Ask an agent to build a tool for agent. It probably pictures a person and then bolts the agent on. It copies most common patterns it has seen, and most of those are poor. A study of official MCP servers found most just rep an existing API. Another checked tool descriptions from real MCP servers and flagged issues in 97% of them. Docs have the same gap. researchers at each year Zurich tested context files written by agents. They didn't help tasks

**[10:54]** succeed, cost more to run, and did worse than files written by people. Agents are already good at other half of this talk. Give one transcript and a test it can run, and it can find what's wrong and improve the tool, sometimes past what people wrote by hand. And Tropic reported that on its own internal tools as well. So you decide what the tool should be and let the agent check against what really happened. You've seen the evidence for each of these so I

**[11:22]** won't read them. Take a moment to absorb these or screenshot.

**[11:32]** To find your own list, backup your transcript first because Cloud Code can delete inactive once after 30 days. Then search for them for a tool's name followed by a pipe and other similar patterns. If you ship an MCP server, look for agent calling your tool again, straight away with different arguments. If you remember one thing from this talk, if you are building a tool for your agent, your agent transcripts are the product analytics you probably aren't reading.

**[12:05]** The workaround is the bug report, so go read your transcripts. And if you need any help doing that, check out Chat History on Cargo or GitHub. It can do this for you as well. Thank you.
