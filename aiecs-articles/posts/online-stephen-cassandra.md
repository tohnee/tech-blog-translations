---
title: "Give the PR writer an evidence packet, not another context dump"
speaker: "Stephen Chin 等 2 人"
org: "Neo4j"
event: "AI Engineer Code Summit 2026"
date: 2026-11-12
video: https://www.youtube.com/watch?v=y9JtCCZP2MQ
duration: "22:56"
channel: "AI Engineer"
crawled: 2026-12-24
---

# Give the PR writer an evidence packet, not another context dump

> 演讲者：Stephen Chin（Neo4j） 等 2 人 · AI Engineer Code Summit 2026 · 2026-11-12 · [演讲页](https://ai.engineer/code/2026/talks/online-stephen-cassandra) · [视频](https://www.youtube.com/watch?v=y9JtCCZP2MQ)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:00]** Hello and welcome to our AIA Engineer San Francisco talk. My name is Stephen Chin. I'm joined by Cassandra Chen, who's the creator of Tracetune framework. Hi, I'm Cassandra Chen. I built Tracetune because I wanted to improve PRs. I see a lot of developers doing great things. The speed of innovation is as fast as it has ever been with AI technologies, but a lot of pull requests are getting rejected. And it's not because the code is bad, it's because because the PRs often contain incorrect information

**[00:34]** or are written poorly. So hopefully with Tracetune, we can improve that. It also has the option to add a fun comic to help explain your pull requests in a funny way. What we're gonna do today is we're gonna go through a little bit about kind of the common issues of PRs, how to improve the quality, how to improve token efficiency on this, and hopefully help everyone to be a better AI engineer for your organization, like our main character, Alex, who all he wants in life is to get an AI engineer hoodie.

**[01:13]** That's a really neat hoodie. I have a lot of AI engineer t-shirts, but I don't have the hoodie yet. Get Swix to make this AI engineer hoodie, everyone. And this is enough motivation that hopefully he's going to do an amazing talk at the conference about his use case study on what he's doing in his company to improve the quality of PRs.

**[01:40]** Here is a picture of the token factory where Alex works. So Alex works together with a bunch of agents. He has, of course, finance looking over his shoulder Because we all spend too much tokens And they want to make sure we're keeping up with costs His buddy there, Pip, he's walking with Carries all the evidence And looks into the archives And what's actually happening And then Mira does all the reviews So she's keeping track of things It looks like Pip left his station empty

**[02:18]** Part of the factory Until he sees what Alex produced for a PR. Oh, no. That's a very long ledger. A lot to review. So it's hard. And Mira's going through everything for the fine-tuned comb. She actually is red. Found some issues with the PR. And this is a real PR that I think is actually one of your Tracetune PRs where it needs to have exact preview links for the URLs, command attribution, make sure the earlier work is qualified as well, and explain all of this in detail in the PR record to be accepted by Mira's very critical review.

**[03:07]** This was interesting because as I was building Tracetune, I was actually, like, as I was building it, I was using Tracetune to test it.

**[03:16]** So I would have Tracetune build the PRs. And as I improved the PRs, it would, like, get better. You got amazing comics along the way, too, just to have fun while you were building stuff. Yeah. Effective. So you can see that the repeated PRs, which Alex is doing to try to get good quality results, are not working out. Well, it's working out for his token billionaire card. Do you know anything about the token billionaire program? Yeah, so actually I am a token billionaire.

**[03:52]** I spent lots and lots of tokens to build Tracetune. That's kind of unfortunate. Was that all my money? Don't sweat the details. Okay. So I think there's a lot of good uses for tokens and for spending more AI work. Maybe doing repeated PRs is not where you want to spend your token.

**[04:18]** And definitely the finance department is not happy with this. So he wants a result, and he wants to make sure that the PRs are accurate, are working, and they don't have to keep getting repeated again and again by reviewing the logs and reconstructing the evidence repeatedly.

**[04:35]** And it's interesting because normally when you're just coding on your agent, you're in your session and you ask it to write a PR.

**[04:45]** it just reads your session log to try to figure out what it should have done using its inflated

**[04:54]** context window. It actually often like as it's churning it compresses its context window so it gets more and more inaccurate as it goes along. So instead what we're doing here is with Tracetune we're having it read through different sessions on your computer to try to really figure out what you built and what happened. Yeah, and I think like that concept of looking through the audit trails, looking through like what the agents have actually done is a lot of what you were doing with the Showtale project you were doing for education.

**[05:31]** Yeah, I actually started this project with this Showtale project because there was this like academic research study I was supporting, but basically the issue they hit is students were creating programs, but there was no way to trace back the actual work and effort they did. Because with AI coding, what you submit is the final work, the program, but most of the work is the prompting and everything that came before, and that doesn't get submitted with the program.

**[06:03]** And I use the technology and theory behind that to be like, well, I can also improve pull requests with all this data collection.

**[06:14]** Cool. And I think that improvement in pull requests is something that benefits everybody because now you can find the evidence, like logging the change directory or the CWD before the CD runs, explaining why maybe other test data is leaking into other repos.

**[06:31]** and explaining what's happening behind the scenes on the PR rather than what most AI PRs read like, which is a line-by-line explanation of the diffs since that's what they build the PRs off of. But incorrect facts can still pollute the information, can cause a problem with conflicting PRs, and then still give you back inaccurate results. so maybe we have a solution for this what do you what do you think you have a solution cassandra yeah everyone should use trace tune because of the comics so because the comics not because

**[07:13]** it gives you better prs right well i started with the comics and i kind of went backwards and like oh i need to actually make the prs better well hopefully better prs better comics and

**[07:28]** and maybe better token savings by the end of this. Maybe. It should be. So TraceDude is an open source project. It lets you improve the quality of your PRs by pulling in agent context, by pulling in information about the code, and then having an independent writer, independent reviewer, build better quality PRs, plus optionally giving you an amazing comic, which, what do you think the best feature is here, Cassandra? I think it's obviously the comics. This is one of the earlier comics from when I was using Trace Tune to build it.

**[08:10]** That's good. And then you made sure that there's new characters every episode, none of this repeating characters. Yeah, that's what this PR was about. Okay, and then this is a description of the original trace student flow. So it finds all the traces for a particular branch. It researches them, reviews the description, adds more context, and kind of goes in a loop until it gets all of the evidence it needs to make a quality PR. And subjectively but also through PRBench, which is a testing framework,

**[08:46]** gives you better quality, better research, lower rate of inaccuracies in the PRs. I think at this point, the PRs were already better than if you don't use Tracedoon. But I found that it still makes some mistakes occasionally. You can see at the end that it tries to revise with more context. I think that's where the mistakes come in. Okay, well, Alex thinks it's good enough. He's going to try to solve the token crisis. the factory with Trace2 and see if this will solve all of his problems.

**[09:18]** Polish checked. Alex looks very, very happy. But Mira doesn't look that happy. It looks like we still hit a mistake here, like I was saying earlier. So the original PR claim was no later passing run is recorded. And the problem here is in the actual Trace, it shows it running a button test at the same time as the bun x tsc and you can't run those two at the same time they have to be run sequentially for the test to pass yeah exactly so he claims test passing

**[09:58]** and all the checks were run and actually that's not what the code did so poor Alex another failed PR very angry badger with all the token cost kind of makes me feel like Monday morning with the Neo4j finance department looking at my token spend each week. But they're very forgiving, especially when it's an important project like this.

**[10:26]** So maybe Alex can save some costs by using cheaper writers. This is the number one thing finance has me to do. They're like, hey, no more opus, sonnet, haiku, do something cheaper, please. Does this work? I feel like the quality is a bit lower when you do it like that just reducing the cost doesn't quite help yeah so we were trying to get better quality and we ended up getting worse quality by just using cheaper writers and obviously Alex is in a bind here right

**[10:57]** he's spent too much on revisions he doesn't have a solution for reducing token costs he's not getting the results he wants out of his PRs but maybe there's something Pip can help us with. Pip has a friend. I wonder who this friend could be. Oh. Well, I think you know from my previous talks that this friend is definitely going to be a graph. You're the graph guy. We're doing another graph again. Yeah, there's always a new graph. But this is not the same old graph.

**[11:32]** This is not the Neo4j database. This is our new friend, Archie, who is a embedded database written in Rust called Relate that actually is being launched this week at the Nodes Conference and also this talk at A Engineer in San Francisco. And it's an open source database which allows us to get a lot of the benefits of more accuracy, multi-hop queries, more explainable traces, without having the heavyweight approach. So it's kind of an agent-focused graph database

**[12:12]** specifically for these sort of embedded use cases. Okay, so let's see how Archie can help us out. So before we were relying a lot on agents and loops of agents to resolve the problem, but graph databases can store relationships, can find different things which are clustered, build a brief which connects all this information together, and then give the agents, even a cheaper agent, better information and more context to give a good drafting decision

**[12:44]** And the good thing about Archie is he has zero LLM costs. It's all local compute costs and storage, and it's a fully in-memory database and REST, so it's highly optimized. So we get this providence about all these submitted changes and this evidence graph basically for free compared to all the LLM and token costs, which we were doing before. And this means our buddy Alex doesn't need to research. He doesn't need to go through and find all the facts again and go through the sources.

**[13:15]** because relate is going to do all that hard work for him and build an evidence packet that he can use for trace tune. It all sounds really great. Maybe we do need more graphs. I'm surprised to hear that from you after all the graph talks you've had to put up with. Okay, but we can do this and make it even better with a neighborhood brief. So basically taking all of the why, the code, the checks, putting attributions and relationships between those and then returning back a connected set of information as a packet.

**[13:48]** by doing this, then when the agent is drafting up the PR, it has all the connected facts with their sources together in a single source. And that makes the writer draft more accurate with fewer passes. And it also makes the reviewer's job much easier. So we don't need an expensive reviewer. We can save by using a few haiku reviewers instead of a sonnet reviewer or a Luna in the case of Codex to come up with the findings, check those against the draft, redo the writing, and then we retain the higher quality writer, a sonnet or tarot class writer to make sure we have a high quality brief that will pass human approval.

**[14:33]** When we were building this, it felt very counterintuitive to have the writer be higher quality than the reviewers. Actually, it's common that people always want to have the planner, the reviewer, the checker to be the highest quality model. But if you're doing high quality writing, a lower model, no matter how many iterations and how much feedback you give it, can't do it. It just turns things into a checklist and makes it very mechanical. So to give writing which feels human-like, you do need a higher quality model.

**[15:04]** And it's actually the reviewing and the cross-checking step, which is more mechanical. So it's a little counterintuitive, but that works out quite well. It's also a little counterintuitive that our badger has a thumbs up coming out of his chest, but let's ignore the high-quality AI artwork.

**[15:25]** Okay, so we've checked all the claims against the evidence. We've looked for missing findings with our cheaper reviewer. Did the focus work? And then found the things which were connected information to give a better draft and review for Mira. And here's the output. So it has the Y. So log CWD, and that describes the shell before the TD runs. What's the exception? So the CD targets in repo, or the command mentions a root. what passed. It has type check plus 71 tests, checked on submitted content, not before.

**[16:04]** And then it starts in correlate.ts inspecting the leading CD exception. And Mira looks pretty happy with these results, right? Yeah, this might be the first scene where she's genuinely happy. I think she was kind of happy with the AI engineer sweatshirt before she realized that Alex actually was a was a goof okay so here are some of the actual data and results from the side-by-side analysis using PR bench which is a pull request benchmark which uses audit traces plus code and

**[16:41]** LM judges to review the quality of the work of course reviewed by human as well for accuracy and you can see that on both Claude and Codex you get a significant quality improvements on a scale one to 100 the judges by and large almost unilaterally liked the trace tune plus relate quality better um on a one to 100 scale it was like 74 to 76 82 to 86 so plus two plus four point these tests contributed to my token billionaire card because we were running lots and lots of

**[17:16]** tests we created this side project called pr bench just for testing and we would have different agents test over different pull requests and compare the results. Initially, I had it running sequentially. It'll do one test and finish it, then do the next. But then we decided to run them all in parallel. It's a very quick way to reach high spend. Yeah, that's kind of funny. At the current testing rate with the number of use cases and tests on the benchmark, we can fully saturate

**[17:50]** my high-end gaming computer with as many threads as Linux can handle simultaneously. And of course, the token spend is slightly higher than what we'd like. But it's all for the good of improving the quality of pull requests for the world. So you all get the benefit of all these test runs and having the highest quality improvements. And you save on tokens. So we've spent the tokens for you in advance because Tracetune with the graph solution takes about half as many tokens as it did previously, which is an amazing result from the graph because now you're pre-computing.

**[18:30]** You're getting all this evidence graph constructed in advance. The writing's cheaper. The reviewing's cheaper with a higher quality result. I wasn't sure about the whole graph thing initially, but after seeing the cost tank almost in half, like it's not even a question to making this program work.

**[18:53]** and this is something we did for the TraceTune project but you can do this for pretty much any project where you have data, you have relationships you have evidence, you have things which you're trying to compare because agents are not that good at doing the data analysis at doing all of the evaluation and the curation so if you give them a help at the front end by creating a custom graph layer with an in-memory database like Relate suddenly your costs go down, your quality goes up, and

**[19:24]** you too can be a token billionaire like our friend Alex. Well, I guess now he's using it as a bookmark. I think that's a good use for it. It's a really high-quality bookmark. It's heavier than a credit card. It is a nice prize for spending all those tokens on PR bench. so finance is happy lower drafting costs that they can reasonably fund Alex is happy he has his new bookmark he now has a great case study with the connections doing neighborhood retrievable facts

**[20:01]** so that it's a better brief focusing the reviews so the reviewers get the same compact brief Mira gets exactly the evidence she needs and then here's Alex on stage at AI engineer. Somewhere in the world, better PRs, lower drafting costs with a graph plus open source. Trace to build, which also gives you amazing comics. Okay. So, big round of applause for our friend Alex, who's now earned the AI engineer hoodie. I think that's definitely a wardrobe upgrade for him. Yeah, I don't think the pocket protector look was that great for him. So

**[20:47]** good for him. I think we'll see Swix on stage with one of these hoodies soon. He can't not do it now that we shamed into doing it at his own conference. The token O'Billion program is amazing. A big kudos to the team for coming up with ways to incentivize and reward people who are in the leading edge of AI usage and learning how to make it really effective for the rest of us. And now you too can have better PRs impress your coworkers by having well-researched, effectively written, and lower-cost PRs.

**[21:23]** With a comic. With a comic. So for more information, go to tracetune.com. Learn about Trace2 and give it a try. It works with Quad. It works with Codex. It works with all your favorite AI tools. and if you want to do these same sort of amazing results on your own project, try out Relate, our new Rust-based embedded open source graph database, which brings context to your agents and helps you build more efficient applications that just work better or cheaper and give you better results.

**[21:54]** So thank you all for joining our AI Engineer San Francisco talk and if you're watching this talk this week at San Francisco, what should you do this weekend with your kids on Saturday, Cassandra? We are running an AI Engineer Kids Day. So anyone who's available, just sign your kids up. We're teaching kids workshops. Kids will be learning how to do AI programming to make their own games. And I think we're also doing a, no, it's just the gaming one. No, we'll do the robots too.

**[22:28]** Okay. Yeah, we'll also be doing robots. So kids will get to control these little soda can robots using AI. Yeah. So a lot of fun. Physical AI, gaming AI, all in one place. sign up at AI Engineer Kids Day and bring your kids, bring your nieces, bring your nephews and let's train the next generation of AI engineers. All right, thanks so much and enjoy the rest of the conference.
