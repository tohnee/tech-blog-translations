---
title: "Choose the project you can verify"
speaker: "Jarred Sumner"
org: "Anthropic"
event: "AI Engineer Code Summit 2026"
date: 2026-11-12
video: https://www.youtube.com/watch?v=y9JtCCZP2MQ
duration: "22:08"
channel: "AI Engineer"
crawled: 2026-12-24
---

# Choose the project you can verify

> 演讲者：Jarred Sumner（Anthropic） · AI Engineer Code Summit 2026 · 2026-11-12 · [演讲页](https://ai.engineer/code/2026/talks/jarred-sumner) · [视频](https://www.youtube.com/watch?v=y9JtCCZP2MQ)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:02]** My name is Jared. I'm the creator of Bun, and I work at Anthropic. Bun is the JavaScript runtime that powers cloud code.

**[00:14]** And recently I merged a several million line of code PR to add an ahead-of-time compiler to Bun,

**[00:23]** which is basically the idea is instead of paying the cost of a JIT at runtime, you can compile all the code ahead of time. And it's like a really big project. Over the summer, I rewrote Bun & Rust. And this is a project on a larger scale. This ahead-of-time compiler is like a larger project than that. And I think one of the challenges right now with large projects is like, how do you actually confidently ship millions of lines of code written by agents? So that's what I'm going to talk about.

**[01:11]** This was like the opening prompt after some discussion. It was like, basically, we need to make Cloud Code use a lot less memory and faster. And we can modify either WebKit or Bun. Bun uses JavaScript core, which is WebKit, under the hood. And it's been a little bit over a month. this is this compiler has gone through five rewrites you can see the like the first couple ones were like pretty short and then I like almost shipped the blue one and then I was like

**[01:54]** this is building way too long like it's taking way too long to compile the code so rewrote it again and this next one is shipping next week. This is kind of the way I think about a project like this is like you're really constrained by how you test that the code works. So that's like even more important than what you're specifically, like the approach you go with for how to build it is entirely driven by how do you verify that it actually is going to like work

**[02:27]** and not be buggy and that you can trust it. And so just a little more background on like, like why this particular project, why the ahead of time compiler, and it's because for a typical JavaScript based application, roughly half of like the CPU time is just spent compiling code on demand. And so a lot of the general like thing you've seen in a lot of applications where people are rewriting their code bases in a language like Rust, or sometimes go. It's like when coming from JavaScript,

**[03:04]** it's because it's really the combination of the JIT and that it's a single-threaded application. So that's sort of the difference between a JIT and is that you compile before, whereas with a JIT you compile as you go along. This is particularly important for something like Cloud Code when using the Cloud Code like iOS app, where the CPU time is a lot if you have to have every session of Cloud

**[03:39]** Code also compiling. So we talked a lot about, should we rewrite Cloud Code in Rust? because the Bun team, us, rewrote Bun and Rust. So we're pretty good at rewrites. And we decided not to. And the reason why is because in Bun's case, it's actually pretty easy to do. Bun is an easy product to do a Rust rewrite because the tests were written in a language that's independent of the one it runs in. So because all the tests were written in TypeScript, we could run the tests on both the Zig version

**[04:24]** and the Rust version, whereas for Cloud Code, we, like Cloud Code's tests are written in TypeScript. So we would have to port Cloud Code's test suite. And as soon as you're like rewriting the tests, then you can't really trust the tests anymore. So that seemed like it'd be too risky. So instead, what if we just make JavaScript faster so we don't have to rewrite it in Rust?

**[04:56]** This was another prompt a little bit later. And the result is that it actually did have JavaScript's memory, like the memory usage.

**[05:11]** It uses about 4x less memory. it starts about two times faster and we're dogfooding this internally and it'll be external soon some more benchmarks and then I'll also go into more detail about how we actually did this so like it's possible that an interesting thing is like like TypeScript 7 rewrote their code by hand from JavaScript slash TypeScript to Go, and the single-threaded version, when compiled via Bun compile, is now faster than the single-threaded TypeScript Go port.

**[06:03]** And we will add threads also to the ahead-of-time compiled version of Bun, but we haven't done that yet. so there is a PR. And so a little bit about the actual ahead of time compiler. TypeScript is not, types don't necessarily need to be correct, so it treats types as predictions instead of trusting them. And this kind of problem works really well for models because they're just really good at writing compilers. So this is sort of like more about like how, how like should we,

**[06:50]** like how we were thinking about this decision. And a big thing here is like, there's just so many tests you can run when you're, when it's like in ahead of time, like for something like this, because we don't need to write any tests pretty much ourselves. Like we actually do write a lot of tests, but we can largely trust that the, tests that predate the project work. And this was the same thing with the Bunn Rust rewrite, where we had Bunn's existing test suite we could run. And now with the compiler, we have Bunn's existing

**[07:22]** test suite plus WebKids tests plus test262 plus CloudCodes tests. And then we also made it so that

**[07:31]** That way, BUN itself, BUN's own test runner could be run in the AOT mode. And we have one breaking change, or really it's two breaking changes with the at-of-time compiler, and that's pretty much why these particular tests are failing. But the two breaking changes are actually mostly security things to prevent prototype pollution tax, but they also end up benefiting for performance. So what makes this particular kind of problem pretty good for agents is you can run all

**[08:14]** three versions of an application, one with a JIT, one with ahead of time compiled, and one also without the types. And as long as the three of them behave the same, then you know that it works, at least for that specific application. but then you can take that kind of problem and fuzz it a lot. And just have clogged like churn out code generators to like fuzz different patterns. And you can catch a lot of bugs that way. This is a very large project. This is the biggest I think I've worked on

**[08:52]** in terms of like code volume. most of this is tests and also because we rewrote it five times when you're like doing this kind of project how I think about it is like you have like batches of like okay we need to write a lot of code at once and then after that initial batch then it's okay let's have let's like fix everything make sure it compiles make sure it passes a bunch of tests and make sure it like really truly works and the actual logistics of that are like when you're in the big batch kind of project stage then you don't want to run builds

**[09:36]** you want to run one build because otherwise you're going to spend all your time compiling and like waiting for build errors and it's going to like not be a good use of anyone's time and then separately for like longer running like once you have once you've written all the code you want to have it like have lots of individual agents.

**[10:02]** This is like a little bit of the timeline of this project. the first one was not very good like cloud code was a gigabyte which is terrible and like this used as much as possible from JavaScript core's existing code so it was like basically the ceiling was what is like only as good as like what it could be from that So then a little bit after this, we added a TypeScript type checker into Bunn itself. These were prompts. And so we added BunCheck and then we're like, hey, Claude, please use BunCheck. And then after that, startup time got two times faster in Claude code and started using about 3x less memory.

**[11:10]** But the code is slop. And like, this is not good, it should never, basically this meant that any object that accessed a property called archive, it would then assume that the bun.archive API was potentially used. And I looked at this and I was like, we cannot ship this, this is not good. So then,

**[11:42]** This is like, yeah, and this is another thing too, is like, it just like, like when you're doing like a large planning, like when you're starting to like have it do a bunch of design docs and stuff, it just loves writing markdown docs and it doesn't make sense. Cause who's gonna like 1500 markdown files is just not reasonable.

**[12:12]** So for this it was like, this was like I think the third compiler version, maybe the fourth, no this is the third. It, to like, just to kind of batch get it all out, 140 agents at the same time, write all the code all at the same time, then get Cloud Code to run.

**[12:38]** And then this is the fourth one. And this one, the code was not slop, pretty good, with basically the same performance as before. However, the compilation time was way too slow. because people coming from a JavaScript background don't expect any compilation time. So 50 seconds for... Cloud Code is a pretty large code base, but this meant that other projects would take single-digit seconds, and people don't want to wait that long. So we're going to rewrite it again

**[13:24]** because in older versions of this compiler it was taking like 10 to 20 seconds. And then Cloud does this thing where like it'll try to like size up everything to judge whether or not it's worth working on but it's really easy to convince yourself that like your measurements are good when they're not good. and part of it was also like, why is this 900,000 lines of code? This should be a lot smaller. So then we did it one more time and the code was good and the build time was under 20 seconds.

**[14:20]** It's possible that we end up with a sixth time sometime later, but the fifth one is like very shippable, and I've worked on this for enough time that it's like time to ship it. A lot of this was like, just like, hey, Claude, try this idea, and then see what happens, and then it would like size up the idea. and I think this is like still kind of not right. Like I think a lot of this are like things that we should try again and not let it, like kind of what I said earlier about like sizing up

**[14:56]** the impact of a change is like it's really easy to size it up incorrectly and then talk yourself out of it. So I think this probably needs to be revisited more. My old approach, particularly with the Bunn-Russ rewrite, was very much leaning on cloud code workflows to do things. And pretty much now, with the most recent models, I mostly just rely on sub-agents that are very long-lived, except for that initial part where you're writing all the code all at once.

**[15:35]** With the sub-agents, it works pretty well because they keep all the context of the relevant code in their head, or like in the context window. And that's like less wasteful. And like they can just keep going. Here's a little more about like how the different parts of the compiler works. Generally it's like there's, if we can confidently prove that the value is, like the types are the same, that they're monomorphic, then it can become a field access. Otherwise, it has to check every single time.

**[16:20]** And it has like some inline caching, but not like a lot. As with a project of this size, you really do need to, it's kind of hard to follow sometimes, like what everything's happening. So I lean a lot on like just having an hourly update. and where it would post a scorecard comparing a bunch of metrics that we were prioritizing. Usually though, when it was posting in Slack, it would show like a previous and this version. So that way it was easy to see if numbers went up or down,

**[16:56]** but it's like not helpful in a slide because the previous one is just the JIT.

**[17:07]** The important thing is like, none of these tests, for the most part, are things that are made up. They're things that predated the project, so that way we know that the agent couldn't have messed with it. Fusili is like a JavaScript engine fuzzer that V8 uses. And we were already using that in Bunn, but we also extended it to test for TypeScript types as well.

**[17:43]** and it's also important to check that the tests actually catch things because it's really easy to fool yourself that it's finding bugs when it's not finding bugs some more numbers on the ahead of time compiler it generally for most projects outperforms the JIT

**[18:06]** not always. You can see in the uglify.js case and that's basically if it has to use the interpreter a lot, so if there's a lot of eval or new function then it's not faster but most applications don't do that and it's like it's as close as possible as you can get to a one-liner to make an application run faster. this is not 100% true because as you can see a GlifyJS and there are other cases as well but it is often true so like yeah the other thing is object prototype this is like

**[18:48]** a rare edge case but basically there's a lot of security vulnerabilities in JavaScript applications called like prototype pollution and this usually works by assigning properties onto object.prototype and the compiler bans that. So like for a large project like this, what do you actually do all day? These are like the top messages that I sent saying continue a lot. Also like my laptop kept dying. And then like, but like more concretely, what you actually do is like a bunch of leading questions like why are we doing

**[19:33]** this can we do this also I end up saying like can you do this faster or like what's taking so long because it kind of like talks itself into making up rules

**[19:51]** and also it tends to not be it tends to like underestimate what it can do so I often end up saying things like this to Claude to get it to try harder.

**[20:11]** And the result is that Jetstream 3 which is one of the main benchmarks that JavaScript engines use the bun outperforms both JavaScript cores JIT and Node.js in like V8s JIT in most of them.

**[20:36]** And the whole time it's been using Cloud Code to build the Bun compile, to build Bun compile itself and then using the build of Claude Code that was compiled with Bun Compile.

**[20:53]** So sort of how I think about this is like the testability thing is super important when you're working on a large project with Claude and to make sure that the tests actually test things.

**[21:07]** and if you're not actively remeasuring then it's going to get worse because if there's so much stuff going on it's really easy to lose track and it's easier for large projects like this that haven't shipped yet to rewrite than it is to refactor and if you don't act ambitiously then the models will start having 0.1% improvements instead of 10% improvements. So you kind of have to constantly nudge it to like, hey, you can do really cool things if you try harder.

**[21:50]** You can try this now if you want by running bun upgrade dash dash canary if you have bun installed, and then just bun compile.

**[22:04]** Thanks, everyone.
