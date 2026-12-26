---
title: "Brownfield factories keep the promises you already made"
speaker: "Justin McCarthy"
org: "Diffusion"
event: "AI Engineer Code Summit 2026"
date: 2026-11-12
video: https://www.youtube.com/watch?v=y9JtCCZP2MQ
duration: "17:33"
channel: "AI Engineer"
crawled: 2026-12-24
---

# Brownfield factories keep the promises you already made

> 演讲者：Justin McCarthy（Diffusion） · AI Engineer Code Summit 2026 · 2026-11-12 · [演讲页](https://ai.engineer/code/2026/talks/justin-mccarthy) · [视频](https://www.youtube.com/watch?v=y9JtCCZP2MQ)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:00]** All right, my name is Justin McCarthy. I'm the founder and CEO at Diffusion, and we are diffusing the capabilities of the model into the global economy. It's a big place out there. There's $100 trillion of it. There's 8 billion of us, so there's a lot to do. And that's what we're doing. And one way we're doing it is by building software factories. This talk actually, you know, I guess it's got the factory thing in the name. It's not going to be super technical.

**[00:27]** There's a QR code at the end that is going to have some technical stuff for you. So I would encourage you to pick up or have your agents pick things up. I'm sending a lot of dual channel messages these days where I say the human stuff up here and then I attach something for the agent down there. So that's kind of this presentation. I'm going to say human things to you and then your agents are going to pick up the agent channel stuff at the end. okay so so this started for me in July of last year we were on the Claude four series of models

**[00:56]** and you know I had the privilege of being able to dive very very deep and really ask what happens when you begin looping these things so that was the story of the beginning of the software factory that I built together with the team and I'll say that you know even on the four series of models even as we were awaiting GPT-5 and the initial codex harness, even then we could see glimmers that this thing was going to work, but at tremendous token expense and only in the presence of a real Rube Goldberg contraption.

**[01:30]** So only when the loops were very duct taped together and very sort of handcrafted would you be able to see these glimmers of some kind of an output that would stabilize the input, that would lead to the kinds of reliability that we would ultimately want. So I'll just say that feeling, if you judge from the number of software factory talks that have been present here at the conference, that feeling I think is what we know now as software factories, and it's sort of accepted in the zeitgeist that at least some part of this

**[02:02]** just kind of happens now, and it requires substantially less of our creativity and input to achieve. So that's, of course, the time for me to say, please stop building software factories. Right. So so I and I'm, you know, obviously, you know, a little bit tongue in cheek here, but but also serious.

**[02:22]** I think you really should stop subjecting your ideas and your ambitions and your goals to a factory process, you know, because most of the time we don't know what we want, or at least a lot of the time we're creating something new.

**[02:38]** we don't yet know what we want. And if we're trying to industrialize something where we don't know what we want, we're certainly, we're not going to get the right thing or we're going to take too long or we're going to spend too much. We're going to have all, it's going to be sad in multiple ways. Okay. So what I would say is let's begin to use some discernment about whether we're discovering product market fit, we're breaking new ground, we're conquering new territory,

**[03:03]** or whether we are doing something that, you know, already has a precedent and is already working, okay? And that discernment about sort of what way, what mode we're working in, you know, I find it really helpful because the great thing about a brownfield factory is it's something that we're already being paid for. It's something where customers are saying with their dollars and their utilization, like, yeah, this works for me. I like it. I want more of this, okay?

**[03:30]** It's the existing things that keeping lights on, paying the bills, keeping customers happy. And you don't need to discover anything about it because everything you need to know to loop the stability of that system is just built into the runtime.

**[03:45]** So everything that's happening, all the ways your customers are using it, everything they're saying about it, maybe even the support tickets, those are reinforcing the integrity and the vitality and the utility of whatever you've got in that brownfield. Okay, and then of course we're gonna talk about this but Another exciting thing as we heard from many of our other speakers You know Jared just talked all about rewriting bun and cloud code You can rewrite a lot of that brownfield of course

**[04:14]** Okay, so this becomes all of that technical debt all those sort of boat anchors that are slowing us down historically All that, you know impossibly long backlog We can see those drying up now and we don't have to spend much energy asking what the customer wants because the customer is arriving every day and they're saying what I'm using is what I want. Okay so we know what to build, we build the existing thing and a couple

**[04:50]** of notes about just ways of thinking about working with your brownfield and cleaning it up and making it self-sustaining. At Diffusion, we use the word promise to represent some guarantee, some aspect, some priority, and some dimension within the product that we value. Feature is a promise. The cost and price of a thing is a promise. The security of a thing is promise and it's rare that you want to revert and regress on your promises. Okay so if you can start talking about the ways that we have expectations that

**[05:28]** are against an existing product, you can begin to encode those in loops. And a loop, just like any of the factory schemes we've been discussing, whether represented in a YAML file or some Python or graph, a loop has the characteristic of somehow taking an input and an output and then somehow feeding it back.

**[05:50]** Okay, as many of you know, this is the sort of idealized block diagram of an amplifier. And if you cut that feedback leg, you're just going to amplify noise. Okay, and I think we all have this feeling now that we've been working with software factories and working with loops.

**[06:05]** There has to be some way of feeding back that fidelity into the input of the system. But if you do it and you tune it right,

**[06:14]** it can work, right? So this is what we should strive for, especially in a brownfield. We're getting all the signal we need to cure, stabilize, and improve those loops. The next attribute of a brownfield factory is, you know, it really should be continuous. If you look at the history and the before times of when commits would arrive, there's some seasonality to those commits. There would be a daily and hourly seasonality, there'd be a weekly cycle, and you would see those commits come in at intervals.

**[06:49]** It can happen continuously now. When your loops are being maintained by your agents in a factory, I don't know, like it might look like a straight line. Just a solid list of activity that's happening 24-7 because there's always something to worry about. Is it a little bit slow? Is a a little bit, whatever, all those worries apply around the clock. And if you're building your brownfield factory the right way, it should be compatible with continuous intelligence,

**[07:18]** continuous application of this question, and it should just run. So you've got an existing code estate, you've got an existing set of promises, just make it continuous, make it loop, and make it keep those promises. So another way to summarize that is, my brownfield factory on an existing set of promises. It should just be continuous. It should be background and should be keeping those promises for me. Okay? So I'm a strong advocate of building a system like this.

**[07:50]** And it's going to give you the freedom and the creativity to begin asking what you should be doing in the green field. You know, probably not with the same level of looping rigor, probably with more true product market fit and discovery sort of energy. Okay? All right. One other really fascinating property, this is certainly something that I've experienced over the last year. I mentioned earlier, you know, a year ago it would work, but there was a lot of componentry.

**[08:18]** Getting it to work was still very much engineering. As we heard from some others, from Zach and from Potato, these systems are getting a little bit easier, and a lot of credit goes to the model itself, as well as the harnesses. But one thing you can expect from your factory is that it is going to simplify over time.

**[08:40]** Okay? This is something that we've seen in our skills. The skills are getting shorter, of course. The harnesses are getting more general, of course. And a lot of this, again, is credit to the models themselves. I'll note that there's a famous AI company that also makes these widgets. And this is kind of a famous progression. So the Raptor 1 engine from that AI company was really fiddly, but it worked. Okay, it looked like this. There were a lot of tubes, but it definitely propelled

**[09:11]** the rocket. Okay, in that same package, right, that same approximate external dimension, the second version had higher performance and fewer moving parts. Okay, the Delta between this one and this one was a tremendous application of intelligence, okay, like literal rocket scientists and engineers, focusing on how can we make this thing simpler, okay. You know, that's hard. It's hard to get those people, and it's hard to concentrate them on a difficult problem. We have tremendous allies in this simplification,

**[09:41]** of course, because we have Astra and Fable and Carbon, right, and so they are trying to take our factory from version one to two to three, so that by the time, you know, we come back, we come back and start our jobs on Monday or whatever, maybe we have a much simpler factory than when we started, right? Or we wait one more model version and our factory has fewer moving parts yet twice the performance, okay? So this is a really interesting feature of this moment

**[10:09]** that hasn't existed before. So if you can just barely get the thing to work, you can expect a smoother, laminar flow, higher performance soon, okay? without much of your creative contribution in between. Okay, so let's make a brownfield factory. A great instruction to give that factory is the same but faster. I've been in very few meetings where someone debated, you know, increasing the performance of a system, right? As long as you are at some sort of a Pareto equilibrium

**[10:49]** where you're not trading faster for cheaper or trading safer for faster, okay, then this is just good, okay? So it should be faster, it should be cheaper, it should be safer. Note that sometimes we include better in this mix, and better may be difficult to achieve in a brownfield factory. Better may involve more of your intent, better may involve more of your judgment and taste. So maybe that's where you go into discovery and use different techniques.

**[11:17]** but gosh, faster, cheaper, safer, especially on the other side of the vulnpocalypse. Sorry, other side, still at the beginning of the vulnpocalypse. Like we definitely need these things to just autonomously get safer, right? Okay, so you should have that. Okay, so I think everyone should have the brownfield factory. You should have it for your existing commitments. You should have it. It should become better, faster, and cheaper over time. I find that this takes like a week.

**[11:41]** So if you haven't spent that week yet, just do it. Just like whenever you get home, like go, go, spend a week. say you're on vacation next week and just stand up your brownfield factory on all your existing commitments. If you don't have a way to do that or you feel like you need help, you can always reach out to me and we're standing by to help. So brownfield factories, you should do them, but also too easy. Okay. Like, come on, too easy. Okay. You need to elevate your ambition as well. Okay.

**[12:11]** So in my remaining couple minutes here, we're going to talk about how to elevate our ambition. Okay, so one of the things that I think we are all struggling with at this moment is, gosh, there's a lot of code coming out. Even worse, it's working. That's a lot of stuff. It's maybe too much stuff. We maybe have a glut of stuff. And it could be the case that our customers didn't want all this software. They actually weren't asking for software. They were asking for more gross margin.

**[12:42]** They were asking for more customers. They were asking for more brand differentiation. Okay? And just shipping them more windows to click on and buttons to click on, that's not doing it for them anymore. Okay? And this is where all of us are beginning to see the emergence of our new job. Okay? We can communicate with the models quite well. That's why you're here. Right? There are other people in your firms who are not as fluent in communicating with these things.

**[13:12]** Okay? So that means, like, we have a new job now. we have to figure out how to build a demand factory because our brownfield factory can't build the moat, right? All it can do is keep our existing promises running well. That's great because it allows us to focus on sort of outside the building and look toward the market and look toward the future. But gosh, we need to start working on the demand factory, okay? I don't know what a demand factory is, but it probably looks something like this. It probably looks like

**[13:47]** the thing that we need so that when we boost performance in the back end here in the software factory, we don't end up spilling software all over the floor. And we rate match the demand systems to our production systems, okay? But there's a lot of discovery that needs to go into the demand factory. This is a new idea, okay? But I think you are absolutely the ones who can begin pushing your organizations to ask these questions. Don't wait for sales and marketing to come to you on this question.

**[14:16]** You can see that within the envelope of your brand, there's something more you can ship, but you're going to need to explain that to the world, and you're going to need to explain it using new words and new inventory and new product lines and so forth. I think your demand factory helps you ask better questions of your market because the agents can help prioritize what to ask next. I think it can help with better listening because the agents can synthesize the answers

**[14:43]** you get back from those questions and can help you re-rank, and they can help you re-rank overnight, and they can compare it to everything else you've heard. And therefore, I think they can schedule better experiments. How do we get the price elasticity of demand on this particular offering? You have a finite amount of experimental bandwidth. How do you allocate it? The models are going to help you with that. I think this could lead to lower latency responses

**[15:03]** where we are saying yes, faster, okay and customers begin uncensoring themselves and they start asking for more that would be great I think like weirdly you know even though our competitors have the same models there's some version of some new equilibrium where we're all doing game theory optimal competition and yet still if we start first there'll be some edge okay so get started now and then figure out what is the maximum extent of what I can possibly promise to the market. And that's my brand envelope. And let's fill it up. And just quick digression on brand envelope. Let's say we're Spindrift. We're selling some awesome sparkling water with a little fruit juice. I propose, hey, you know what, let's throw some caffeine in there. Like, maybe that gets by the committee. Like, maybe we ship that. And then the next week I come in and I say, like, and motor oil. Okay?

**[15:53]** You know, that's going to get shut down. But energy drink, that's a good expansion of our brand envelope. For every one of your companies, you have the same thing. Maybe you can't sell motor oil, but maybe you can sell an energy drink. So figure out what your energy drink is and start selling it now. Okay? So let's build your demand factory. It's going to have a high volume of high-quality signal coming in from customers, coming in from the market, coming in from any place where you can measure demand.

**[16:19]** Okay? And it's going to have a high volume of flow. But in order for that flow to not overwhelm change management, desire, it can't blow out the needs of your customer. So therefore, you need to have more customers. You in fact need to have more of everything, but you need to have more wallet within those customers. To get more share of wallet within those customers, you're going to have to sell more SKUs. In addition to more SKUs, you're going to have to organize them into coherent product lines.

**[16:48]** You're going to have more product lines. Okay. And once you've maxed out all of that, you're going to need to just acquire your competitor. Okay. And if you get started now, you're going to be the one doing the acquiring. Okay. So, uh, so this is it. This is Brownfield factories. I think you can build your Brownfield factory. I think you can absolutely build your demand factory beginning now. Uh, I also obviously think you can reboot your product management and reboot, and you

**[17:17]** you could wake up your executive team. And we are standing by at Diffusion, so we do have some technical resources attached there on some brownfield techniques that I really like. And yeah, I look forward to connecting with many of you. Okay, take care, thanks.
