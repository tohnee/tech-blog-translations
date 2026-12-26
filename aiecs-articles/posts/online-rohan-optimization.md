---
title: "Searching for a better model-serving recipe"
speaker: "Rohan Pandey"
org: ""
event: "AI Engineer Code Summit 2026"
date: 2026-11-12
video: https://www.youtube.com/watch?v=y9JtCCZP2MQ
duration: "5:27"
channel: "AI Engineer"
crawled: 2026-12-24
---

# Searching for a better model-serving recipe

> 演讲者：Rohan Pandey · AI Engineer Code Summit 2026 · 2026-11-12 · [演讲页](https://ai.engineer/code/2026/talks/online-rohan-optimization) · [视频](https://www.youtube.com/watch?v=y9JtCCZP2MQ)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:00]** All right. Hello, everyone. So my name is Rohan, and this is a quick demo on the optimization agent that has been recently built. So a quick intro into what the purpose is and what the goal is of this agent, and then I'll get into a brief demo and results from a previous run that we just did. So what the goal is here is to build an agent that helps find the best VLM serving config for any given model. The purpose is to reduce the time it takes to manually find the best configs

**[00:36]** and the VLM serving recipe. And if we can automate this and have it run in the background and have the agent find the recipes and the optimized parameters faster, then it will save a lot of time. So that's the goal of the agent and a little bit more into how the agent actually does this. So the strategy that the agent uses is called Bayesian optimization. And Bayesian optimization is a technique that's used to find the most optimal numbers in any given situation.

**[01:07]** So in our situation, it's to find the optimal numbers in this VLN recipe. It uses mathematical steps that essentially minimizes the search space. So by minimizing the search space, it reduces a lot of the time that it takes in finding the optimized numbers in this recipe during the run.

**[01:27]** So Bayesian optimization is a strategy that is used, but Optuna is the tool that uses a strategy in the search loop.

**[01:36]** So Optuna uses Bayesian optimization. It feeds it the current recipe, the starting recipe. Vision Optimization runs on that, and over many iterations or many trials, it eventually finds the optimized recipe. And Optuna basically takes each recipe after every trial, assesses it, gets a score, uses the strategy to change the recipe, improve it, and then it reruns it within the search loop until the trials is done. So let's go a little bit into how we do this.

**[02:07]** So I'm currently in a droplet here, and this droplet, for example, has GPT OSS 120b model loaded up.

**[02:16]** So what we can do is we can look at the current recipe. So what we see here is four regimes, right, that we're testing it on. So there's chat short, there's chat long, there's rag and batch classify. They have their own set of ISL OSL tokens that we're feeding it through. All these can be changed depending on what we want to see. But essentially this is the starting config, starting recipe that you would get when you download the weights of the model. So moving on, once you have the model downloaded in your droplet and you're ready to run this agent,

**[02:55]** you paste in this command, which essentially tells you where the weights are coming from, to activate a virtual environment and have, or not have, but run the script called tuner.py.

**[03:10]** This script essentially tells you, or it has a couple of things you have to tell it. So you want to give it the name of the study. You want to tell it the starting YAML file, which we just saw above here. You want to tell it the hardware that it's running on. And you want to tell it the number of trials that you want. So in this example, we have 24. Briefly, I'll show you another example of a past run that was run that had only nine trials. So anyway, this is the command that's run.

**[03:42]** Typically these commands take a couple hours to run. I think for the GPT-O, it says it took about four or five hours. And then for the other model, it took a couple hours as well. So we can go into the HTML report that's generated after the agent finishes its work.

**[04:03]** So this one is for the GPT-OSS model that I mentioned. What we see in the HTML report is which trial number was the best trial out of the total of how many trials. So in this case, it was 50 trials. So at the end of the run, you get an optimized YAML file, which includes all the numbers that we currently look for in the BLM serving recipe.

**[04:23]** So in this case, we found, or the agent found that 256 was the optimized number, so on and so forth. And the way that it's getting the accuracy is the amount of good put tokens that's being generated. So overall, we found that from the first config, we had an improvement of 17.5% in terms of tokens generated.

**[04:43]** And this one, as I mentioned, is for GPT-OSS. We have another HTML report here, which is for the DeepSeq R1 distill model. In here we found that, or in here we had nine trials that was run, and out of the nine, the ninth one was the best. We found that token throughput doubled, and ITL was improved by almost half, aka it was reduced by almost half. So this is a quick intro and brief demo on the commands you run and what the output looks like. In general, you get an HTML report that tells you how each trial went, and then you also

**[05:19]** get a YAML file that has the optimized recipe at the end of the day. So hopefully that was helpful.
