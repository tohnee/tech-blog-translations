---
title: "Beyond Generation: Fast, Structured AI Decisions with Jev at Glean"
speaker: "Chinmay Goyal"
org: "Glean"
event: "AI Engineer Code Summit 2026"
date: 2026-11-11
video: https://www.youtube.com/watch?v=ZZ19zhYnDKY
duration: "15:35"
channel: "AI Engineer"
crawled: 2026-12-24
---

# Beyond Generation: Fast, Structured AI Decisions with Jev at Glean

> 演讲者：Chinmay Goyal（Glean） · AI Engineer Code Summit 2026 · 2026-11-11 · [演讲页](https://ai.engineer/code/2026/talks/chinmay-goyal) · [视频](https://www.youtube.com/watch?v=ZZ19zhYnDKY)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:00]** Hi everyone. Uh my name is Chennme and I am a software engineer at clean. I work on the product engineering side of Glean assistant. Today I'm going to give a talk on how lean uses Jeff. The title of the talk is beyond generation fast and structured AI decisions with jean. If you look at it, most AI product steps are bounded decisions and not generation problems. So to give a couple of examples, user query intent classification, a ranker picking a suggestion out of n

**[00:37]** options, checking whether a citation is valid or not, routing to the correct model or expert, so on so forth. Till now we have been paying the full L&M cost and latency to get an answer to all these bounded problems. Jeff at Glean fills the gap between general LLMs and fine-tuned classifiers. Classification itself isn't a new problem like people have been trying to solve it uh since forever. We can have multiple ways to solve it. Some of the things that we have tried out include

**[01:12]** using a general purpose LLM, using an open model, something like LIA, fine-tuning that open model or using Jeff. Now all these approaches and all these uh different ways have their pros and cons. With a general purpose LLM we incur a lot of cost and latency while with something like Jev we get no generated text output. Another advantage that we've been seeing with Jev is that as the taxonomy of the decision space changes, we don't have to fine-tune these models again and again.

**[01:45]** We can just change our prompt a bit and boom, it works out of the box. Now I'll walk you through how we have integrated gen or these classification uh pro how we have used Javit glean to solve these classification problem statements. I'll go into some of these problems in great detail. Before we go into these uh individual problems, I wanted to touch upon how we evaluate these changes. Like we have a huge customer base having millions of users. So we don't want any of the

**[02:20]** change that we make to regress our product. We have a multi-phase approach, a rollout approach to any change that we are making. Uh this includes having a golden eval set for almost every possible thing like any place where we have generative AI, any place where we have any form of intelligence involved, we have a golden eval set for that space. We soak all of these changes for a significant amount of time for our internal use case. like we have around 1500 people at Glean right now. We soak

**[02:49]** all of these changes within our Glean instance for like couple of weeks. We get active feedback. We have a very active feedback loop from our internal users. We work upon that and then we go for an AB testing uh with our customers. The first problem that we tried out with a decision pro uh decision model was query classification. Query classification is when we want to know the nature of user queries. This helps us realize what kind of query what kind of uh jobs are people using clean

**[03:23]** for what kind of say for example if people are using more for sales like queries we focus more on that. If people are using more for engineering type use cases we focus more on that. We tried out three different approaches over here and this is uh data from our test bed. Uh we used an open source layer model. Then we tried out Jev and then we fine-tuned the liar model on our own compute resources. Jev is the best no training option in our opinion. It nearly doubles the

**[03:53]** output quality of a base layer model and is 90 is able to perform at 90% quality in comparison to a fine-tuned model fine-tuned layer. With Jeff, we don't have to go through the very tedious process of data collection, data cleaning, incurring the cost for compute, like training the model, fine-tuning the model again and again as the taxonomy changes. And at the same time, we don't have to worry about hosting the model or uh incuring the inference cost. The next problem we went to is expert

**[04:28]** routing. This is a pretty problem common problem statement in the industry right now like hey when the user query comes in what expert do we route it to like how do we ensure that the user uh user the response to the user is of the best possible quality glean receives the way we have been solving this is glean receives the user query and then decides what's the best expert to answer the query till now we have been using a general purpose LLM to route to the correct expert we set up a test bed uh

**[04:54]** for Jeff we set up a test bed with n experts and Our experiments found a significantly high precision when using jev and that to at an almost 8x reduction in latency. We had to change our implementation or our infrastructure significantly to integrate je into this specific stage of our product. But the reduction in latency justifies that inherent complexity in the system. We at glean have been trying to build systems in the most in the simplest possible manners.

**[05:25]** This is one of the rare pieces where we believe complexity is worth it. Next, I'll walk you through the ranker problem statement that I talked about. When we receive a user query, we also want to generate the best follow-up suggestions for the user. Like this helps us in getting discoverability for our product. This helps us in ensuring that the user has the best possible experience. We also want to recommend or say preempt what the next user query might be. Again a pretty pro common

**[05:55]** problem statement that the entire industry has been trying to solve for. Internally we call this system Q like Q as in the literal Q. The way this works we have like 10 or 15 different sources or 10 or 15 different ways uh 10 or 15 different sources that are generating suggestions independently of each other. Once those suggest these suggestions are generated by natural language LLMs and it's like a proper natural language query. Once these suggestions are in we

**[06:26]** have a ranking step. So the ranker takes in all these suggestions takes in the you uh the first user query takes in the output uh that glean gave and then all these suggestions in that context. The ranker is then asked to decide like hey you have these suggestions what do you think is the best one. A pretty interesting bottleneck that we had over here is we want the response to be snappy. I cannot we cannot have a state where we give the textual response to the user and then wait 5 seconds for

**[06:54]** generating the follow-up suggestion. We have to be snappy. That's why we have time limits on these suggestions. So right now this step had a time limit of 1 1.5 to 2 seconds. Jeff no doubt gave us a better quality than better quality and far better latency than what we had with a general purpose LLM. But two things stood out over there. First, we were able to give a suggestion within our time bounds in 99.2% cases. With the general purpose LM, this was almost 90%. So this ensures that we

**[07:29]** have user engagement and far more user queries. Now the second thing is at the glean whenever we use these LLMs we have guardrails. Guardrails in the sense that hey LLM might not be good at generating a response or LLM might be making some specific kind of mistakes. So we have checks and balances for all those possible mistakes that we see. We keep a log of like we keep a log of all these checks that are incurred at any point of time. With a general purpose LLM, we

**[08:00]** were able to generate a valid suggestion in almost 90% of the use uh 90% of the cases. We still had some places where LLM was either generating a langu generating a response in a different language uh the output did not uh meet certain other criterias that we had uh that we had written programmatically. With Jev, we found zero cases to be there when the output was invalid. Now a natural question is like hey but you would have used a different prompt. Yes the prompt was

**[08:29]** somewhat different but we tried to mimic the prompt in the two cases to the largest extent possible so that we don't have a divergence. Like again we at glean want to keep the system as simple as possible. Another benefit we see with using a decision model is how we can control the thresholds because in this ranker problem statement we are getting specific probabilities of each output. We are not restricted to a binary yes or no response. We get like hey these were

**[08:57]** the five options and these are the probabilities of these five options. With this we are able to fine-tune the thresholds based on the deployment. We have put in self-arning systems which based on the user based on the customer deployment and the uh nature of usage that the specific customer has fine-tunes the thresholds by itself. This ensures that the experience in each and every customer out there is the best possible based on how they use glean not a general purpose solution that fits

**[09:29]** all. Okay, this is an interesting one. Now moving on from how we have been making the lives or the experience of our end users better, we also tried using Jev and some of the some some other parts of our uh development pipeline. One of them was how we use LLM as judges like all of us have been using LLM as judges for quite some time now. There's an input, there's an output and we use an LLM to judge how the quality of the output is. Now naturally whenever we use LLM as a judge

**[10:06]** we repeat the experiment multiple times because to account for the variability in the response. At Glean we used Jeff for a very specific part of our evaluation pipeline. Glean responses or like any other AI product out there has like citations. This is how people trust that Glean Glean's answer was correct and it it is grounded in the correct document. Now these site we hold these citations to a very high bar and we have a specific part in our evaluation pipeline where we

**[10:37]** check whether the cited document really supports the claim made in the answer or not. This again seems to be a pretty simple yes or no question like hey whether the claim is uh supported or not. With Jev no doubt we had a far better latency and cost like visible in the slide uh over here. The interesting thing we noticed over here is how consistent and reproducible Jeff results were in comparison to something like say Luna in the 28 or 30 use cases that we had like only one run had like a

**[11:11]** difference in response. Apart from that everything was consistent but this ensure this this ensures two things for us as engineers or us as developers at glean. We are not only improving the quality of our product or we are not only improving glean in a linear fashion anymore. Any improvement of this extent in the development pipeline leads to an exponential increase in how we can improve the product. So if I'm if I as a developer I'm able to ship things like

**[11:40]** 5x faster like this is a significant reduction in latency. like if I run this experiment across thousands and thousands of entries, this is a lot of time and again I don't have to run the same uh input output pair multiple times because the result from J are quite consistent. So if I'm able to increase my own productivity by like 5x or 6x I can ship 6x times the features to our customers and this happens across like 500 engineers or 300 engineers at clean. So the impact of a a good decision model

**[12:12]** is no longer linear. it is exponential on how we can improve the product. Okay. Now, moving on from product and uh LLM as judges, there's a pretty important this this is a pretty important part of how we use our customer data. Like security is something that all our customers expect from us. So, for example, we have checks and balances on all the inputs and outputs coming from a tool. all the inputs and outputs uh from an LLM. Till now we at glean have like a multi-phase approach. There is like

**[12:51]** there are two phases to this. The first one is like recall heavy phase and the second one is the final heavy loaded L&M. All these calls are made in parallel to like the actual tool input output calls. Till now we used to host a virtue classifier using T4 GPUs across all our customers. So glean is a single tenant solution like we don't use or share resources across customers. Every customer gets gets its own deployment gets its own instance and gets all the resources. So assuming we have thousand

**[13:23]** customers out there we had to maintain like virtue classifiers across all these thousand customers which becomes a pretty difficult problem statement in itself which takes up a lot of time from glean engineers. So looking at the results over here the overall recall of the first phase where we used to have a virtual classifier we replace that with jev went from 31.5% to 90.2%. At the same time we are seeing a significant reduction in cost. Now this cost is only the resource cost mentioned

**[13:52]** over here but we are also saving cost on the engineer and resources over here. We don't have to invest like two or three engineers who are full-time maintaining those virtual classifiers or those T4 GPUs across customers. The the improvement or the savings that we have are far more than 50%. This slide concludes all the results I have talked about till now. Jev at Glean has been able to influence the product experience of the users has been able to uh impact how we as developers have been

**[14:25]** working at Glean and most importantly it also has a very good positive impact on the security that we provide to our customers. A simple rule that we have been using is can the out in conclusion a simple rule that we have been using at glean is can the output be listed in advance if no then it's a free form gener generative text problem statement go back to something that can generate free form text if yes then use jev are labels stable and volume high if this is the

**[14:53]** case where the labels are stable which is rarely the case anymore uh you can also fine-tune a model but if the labels change which in my opinion is quite frequent these is then again use something like jev. Obviously if you need dynamic text we can like feel free to try out more hybrid approaches like jev along with uh free form text lms. This ends my presentation. So thank you everyone for listening. Uh I have added uh a blog like a link to the blog post where we have posted the exact same

**[15:28]** results in great detail. Uh, feel free to catch me on the outside if you have more questions. Thank you.
