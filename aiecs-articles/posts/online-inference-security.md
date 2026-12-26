---
title: "Read the inference state before the agent acts"
speaker: "Speaker identity unverified"
org: "Intrinsec AI"
event: "AI Engineer Code Summit 2026"
date: 2026-11-11
video: https://www.youtube.com/watch?v=ZZ19zhYnDKY
duration: "7:10"
channel: "AI Engineer"
crawled: 2026-12-24
---

# Read the inference state before the agent acts

> 演讲者：Speaker identity unverified（Intrinsec AI） · AI Engineer Code Summit 2026 · 2026-11-11 · [演讲页](https://ai.engineer/code/2026/talks/online-inference-security) · [视频](https://www.youtube.com/watch?v=ZZ19zhYnDKY)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:00]** Hi, I'm Ari Zerus, founder of Pinter AI. Um this talk is for people who build agents and run their own inference stack or plan to and if that's you you associate typically the KB cache the bread and butter of modern inference engines usually as a throughput optimization the keys and values computed per token kept so the model doesn't compute them again today I'll like to show KV cache in a different light the way agents agent AI agent application could go wrong or keep

**[00:31]** growing right prom injection jails broken tool calls, sensitive tool calls, sensitive exposures, hidden back doors and drifts and so forth, right? So the way right now we typically guard against against these numerous ways that an AI agent application could go wrong is by guarding the edge by perhaps passing a judge model that checks the prompts, the inputs and the response outputs against your policy. All right? Or you build a classifier for each case. But here is a

**[01:01]** different light. The model turns every input into a computation before it acts before it decodes before it generates the response before that response becomes another tool call the KV cache is your engine's record of that computation that modern inference engine for free are using it and reading it and therefore in this talk I would like to suggest as as a complement to the way you're already using your own guardrails to use this data and integrated with KV cache infrastructure. I refer to this as

**[01:34]** a KB first security signals and basically three reasons that matters right. So the data is already there. You pick the gems from the pile your inference stack already was throwing away. It covers the guardrails blind spots because whatever slips past those guardrails it still becomes computation and it stays in place. So it's perfect for data privacy application for cases where you do not have the luxury to read the inputs and outputs. And the recipe is pretty straightforward right has

**[02:06]** three steps. You learn a baseline for your AI workload for your AI inference traffic how your KV page typically look like and then find the KV pages that are rare against your baseline typically your anomalies and then you can even classify and explain those. So first let's start with where on this stack this integration could happen. The interesting thing about the KB cache is that in a way existence of those had made the inference in a way stateful. Right? So for example, things like KBK

**[02:40]** cache management layers such as LM cache stores them from GPU down to a remote storage or LLMD and Nvidia dynamo route each new request towards the worker that already holds perhaps that cached KV page. So there are two integration points you you you can integrate those anomaly detection or those classifiers into either you can implement it directly inside of your inference engine vg line and so forth. The beauty of this approach is that it's real time and and

**[03:12]** the the the alert that it would perhaps generate could ride along your future tool calls or your future policies. So you can harden basically your polic algorith but just generating the computational anomalies that you observe within your inference engines and perhaps you can integrate it with as a as a way of thread discovery in a sense so you can integrate with your LM cache so it reads the stored KB pages and find things that don't belong with the rest right so now I want to show you

**[03:47]** some numbers and and just a very simple hello world use case if this is actually working and this is a valid approach and for that let me use with a use case that has no text to filter at all a voice agent. So here's a case study of a voice agent. In this case it was a gem for E4B. Our baseline was 72 ordinary clips and spoken four voices. We're looking at 16 token pages. Obviously this granular granularity could change but here we just use shorter pages so we could have

**[04:21]** more data in the baseline. And then on the test we have different voices and one clean voice and the other one has a hidden instruction within it. And as you can as is shown here not only you can detect these cases just using simple anomaly detection but also you would know which part of um which page which part of your request had this anomalous event. We even went further and we trained a model that uses the KV pages as features and we didn't try to explain

**[04:54]** it or tag it with things that are useful. In this case, although it wasn't even trained on audio is able to generate correct information about personal information, home address, location data, travel information, and destination. So now back to text agents. In this case, it was a quan 3 14 billion ser live unveil cache. The one on the left shows you an idea of how attacks and normal traffic would typically separate from each other. And then the one on the right, which is perhaps more meaningful,

**[05:26]** it was using the at bench and hogging face. It has its own baseline of benign agent traces and eight kind of agent failure from injected tools description to misinformation and so forth. We look at the top 10 alerts that anomalous anomaly detection would generate and about seven to eight times of out of 10 of these alerts are actually anomalous meaningful and useful anomalous activities. We even went further and we looked at whether there's any kind of anomalous events that stand out more

**[06:01]** than the rest. Um, two make things hard in production. First, models change. fine tunes and new releases, but also agents that each run on a different model and routers that pick a specialist model per request. That means each model writes its pages its own coordinates. So either you learn every baseline, classifier, and explainer, which is computationally prohibitive, or you have to find a way to map them all into one shared representation space. Second, real time means moving big

**[06:42]** objects. For example, a 1256 token chunk of quen 314 billion is about 40 megabytes of KV compression and streaming like hashgen could help but moving that for security analysis and acting in real times is still a slow and that's what we solve at in AI. We are looking for teams building their own inference stacks who treat security as a foundational design decision. I hope this was helpful for you. Thank you so much for listening.
