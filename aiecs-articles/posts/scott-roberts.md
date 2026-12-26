---
title: "Autocomplete for Actions: System One from the UI to the DB"
speaker: "Scott Roberts"
org: "Workday"
event: "AI Engineer Code Summit 2026"
date: 2026-11-11
video: https://www.youtube.com/watch?v=ZZ19zhYnDKY
duration: "12:04"
channel: "AI Engineer"
crawled: 2026-12-24
---

# Autocomplete for Actions: System One from the UI to the DB

> 演讲者：Scott Roberts（Workday） · AI Engineer Code Summit 2026 · 2026-11-11 · [演讲页](https://ai.engineer/code/2026/talks/scott-roberts) · [视频](https://www.youtube.com/watch?v=ZZ19zhYnDKY)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:00]** All right. Hey everyone. I promise I'm the last uh person on the hype train for Jev. Uh I'm Scott. I'm from uh I'm from Workday and I'm going to go through how we're experimenting with Jev uh to drive uh new innovations in HR and finance tasks. Uh exciting stuff. So, uh, at Workday, we have over 11,000 different organizations that use our tools. And a lot of the problems that we deal with break down into kind of two different categories. So, one is very quick actions they have to take. I

**[00:41]** want to see my pay. I want to ask for a day off. The other ones are I have to dive into a ton of data, weed through it, try to figure out what's going on. And like many of your companies as well, we're trying to, you know, put agentic workflows around this. And so if you look at just a a very simple uh agentic loop, you know, we have a user request. We try to decide what to do. We're running tools. We're judging did we do a good job? Uh and then over and over

**[01:08]** again until we finally get a result. Uh now one of the problems here is that on each one of those we're doing LLM calls and there's two major problems with that. So one is there's too much intelligence. So if we look at the system one versus system two thinking uh we're doing a lot of slow deliberate very expensive thought processes at each one of those steps. Another problem is it's just the wrong tool for the job. So you know LLMs a lot of times are just a hammer uh looking

**[01:42]** for a nail. And you know we want to figure out like what do we actually need? Uh because clearly LLMs are not doing it. So we want something that is fast uh smart easy to use uh it's generalized and it's very very cheap. So when we look at like from a code perspective you know what are we really looking at from a from a jevlike model it's really just a conditional if this happens this should happen. Which one of these cases are the ones that I want to explore?

**[02:18]** And you know you've seen it among many of these presentations already. Uh but Jev has the primitives to allow us to do this. Uh there's the probability is it you know this or that and what's the probability? Uh what are the different categories that this uh particular thing could fall into? And then you have the uh the scoring mechanism which is basically probability and sorted. So you know this has been brought up as well. You know, my first thought when I saw, you know, the Jev models was, well,

**[02:49]** we already have classifiers. I've been doing this for a long time. How is it actually different? And as many of the speakers have talked about already, you know, with classifiers, I need to figure out, you know, what's my golden data set. I have to train it. New data comes out. I have to iterate over and over. With Jev, just out of the box, it just worked. We plugged in our question. We classified it. we didn't really have to do anything. It generalized to our

**[03:16]** question. Uh and so we started using it for a lot of the use cases that you've seen from some of the presenters already. Uh so we use it for routing. That's kind of the canonical example. Um you know figuring out did this step work you know as a judge. Uh we looked at uh you know resumes you know is this person qualified for ML work? Uh, and I want to do kind of an overly simplified example as well. Um, so no one taught Jev like what a fish is. And so this is actually

**[03:48]** a question we asked like is a fish a pet? Well, 50/50 might be a pet sometimes, might not be. Um, and so, you know, if I ran into this, then I have to figure out um, what do I do next? Maybe I can give it some more context. Oh, is a fishing a bowl a pet? You know, and after 20 milliseconds, I can ask this again. All right, that's great. Oh, is a fish on my plate a pet? Clearly not. Uh, so this is something that wasn't trained out of the box in seconds. It just

**[04:17]** worked. All right, so now on to some of the demos that we're do that um, you know, we've done at workday. So just a caveat on some of these. Um, it's not real data, so we're not using any of your you know, resumes or payroll data. Uh, these are also not in production now and may or may not be in the future. So that's something our legal asked me to say. So let's get into, you know, some of the uh the demos. All right. So starting with autocomplete. So autocomplete starts to

**[04:49]** predict what you're trying to ask. It's just predicting the question. It's not helping you get to the answer. So as you start to type more, it's going to guess like, oh, I want to figure out if this person wants to take a day off work. Great. You've guessed the question, but you really haven't, you know, helped me get to the answer. So what we want to do is move from just predicting the word or the next block of code and actually help you finish the task. And so this is best shown with a a

**[05:18]** demo that we have where we go from predicting what you want to say to predicting what you want to do. So hopefully the video play. There we go. All right. So I need to take time off of off of uh next week. And as I start to ask this, Jev is actually figuring out under the hood, okay, what what more context do I have? How can I adjust this UI based on the information that I'm that I'm getting? This is not something that we could have done with an LLM. We're getting, you know, we're we're

**[05:51]** doing this, you know, in a loop while someone's asking. Um the pay slip, you know, you shouldn't have to go in and ask an agent, hey, can you go find out how much I was paid? Uh what you can do is just in the search say what was my pay last period pops up an interface allows you to unhide it you know see what your pay was in the last period very simple gets you to the action book a meeting. So I know that I want to book a meeting and uh I'm going to want to do it for

**[06:26]** next Friday. Let me do it at 2 PM. Oh, I want to do it with my boss. Make sure that I get my, you know, my boss on this. Uh, Logan McNeel. There we go. Meeting's booked. And then a final one that we have just for this example, but there's many more. Uh, is finding a person. So, in this one, I may have some semantic knowledge like find the person who owns this part of the organization or just like who's Ashanti? I want to contact her. uh pop it up. Click on email. Good to go.

**[07:04]** All right. So, what's happening under the hood? So, because Jev is fast and cheap, uh just like a type ahead, we can start to render a UI on this on that same cadence, we can look at as the words are coming, do a prediction of intent and start to render an interface. And you know we could do this at you know about 20 bucks for a million judgments. Uh and the way that we're doing it is kind of twofold um or two parts I should say. So first Jev is picking the card of saying what's the

**[07:36]** intent. All right there's a card that's going to help you out and then the team that's responsible in that domain then can decide what are the questions to progressively fill out that card. And so there's sort of this two-step process. Uh the first step is getting people in the front door, getting the right card up, and then the second one is making sure that you fill in that card to help them accomplish the task that they're after. Now, we have an eval on here

**[08:02]** before we merge any card. We want to make sure that it doesn't collide with any other one. And at least in our initial experiments, you know, we we've done seven cards or a just chat because it should if there's no card to actually solve it, it should allow you to just continue chatting. uh we were able to get you know 96% accuracy on that. All right. So now on to the recruiter. So let's talk about the recruiter problem. All right. So this is not like a fast uh task. It's something where

**[08:31]** recruiter has a pile of hundreds of resumes and has to figure out who has the best resume to accomplish the uh or fill the wreck that they're trying to fill. Now I first want to look at like how we would have done this before. uh we would have done you know an embedding put the vectors in a vector DB then had a retrieval layer then have a reranker and then figure out based on the reranker which ones that we want to put in front of uh the recruiter. Uh one interesting call out is the Quinn

**[09:02]** reranker uh looks surprisingly similar to uh the uh the Jev process as well. Uh and so that that's kind of an interesting correlary if you've used that one before. Uh but with Jev, we basically take out all the embedding steps. I don't have to train anything up. I don't have to do embedding. I don't have to put things in a vector database. Um what I can do is just do a function on my database. So put all the resumes into a database. Uh use natural language to query it, iterate over every

**[09:38]** single one of them, and then just figure out which ones match my criteria. So uh I'll go into an uh you know an actual demo of this exact same one. So here we have a select statement and so this is against a duct db where we have a function that is going to call jev to figure out what's the probability that someone matches this criteria. We're going to get it a score and then we're going to order by that score. Now I'm going to do about 20 and as I said these

**[10:07]** are all fakes and none of your resumes are in here I promise. And then here we see uh these are very uh ML focused uh synthetic data as well. So it's not a surprise that we would have uh very high hit rates against someone who's worked in fraud, trust, safety problems. Um but let's look at let's change this question. Let's uh be a little bit more adversarial on this one. So a lot of these résumés have the word pipeline in them. So whether it's a data pipeline or

**[10:35]** an AI pipeline, uh pipe's going to come out. So let's just ask like is this person qualified to do plumbing? If you were going to just do a lexical search, it might pick up some of these. So we put it into Jev and asked, you know, of all these ML res resume résumés, let's, you know, trim the limit down to five here. Uh go ahead and run it. And we can see, you know, that um very very low probability on these. So these are ones that we would almost definitely throw out. And you can see the speed. So

**[11:07]** we went over 117 records. Uh we had 2.3 seconds of wall time and spend almost nothing on this query to just iterate over everything. Uh so Jev really kind of changed the game for us because every every place where we're thinking either either this is too expensive or it's too slow, we thought of new places to inject Jev into our pipeline. And so [snorts] just to summarize, you know, the two areas that I went through are one, where can we decide very quickly and get to the intent and get

**[11:38]** the person on their way? And then the second one is to cut down on some of the, you know, really deep work. How do we filter those out for, you know, our customers? And so I hope this that that this gave you a little bit of insight into the things that you can take back to you know your own companies and how and you know imagine the things that you can do with Jev and decision models as well. And that's my time. Thank you very much.
