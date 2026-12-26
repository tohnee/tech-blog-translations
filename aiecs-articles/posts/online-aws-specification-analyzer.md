---
title: "Specs have bugs too"
speaker: "Rajath Kotyal"
org: "Amazon Web Services"
event: "AI Engineer Code Summit 2026"
date: 2026-11-11
video: https://www.youtube.com/watch?v=ZZ19zhYnDKY
duration: "7:49"
channel: "AI Engineer"
crawled: 2026-12-24
---

# Specs have bugs too

> 演讲者：Rajath Kotyal（Amazon Web Services） · AI Engineer Code Summit 2026 · 2026-11-11 · [演讲页](https://ai.engineer/code/2026/talks/online-aws-specification-analyzer) · [视频](https://www.youtube.com/watch?v=ZZ19zhYnDKY)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:02]** I'm part of the automated reasoning group at AWS and today I'm going to talk about a project I worked on recently called KO specification analyzer and u we use certain techniques which involves formal methods and automated reasoning to prove specification that goes to your coding agent before it writes code.

**[00:30]** So let's take a certain bug right this is a specification uh snippet and there are two rules for example and uh the rule two says when an order is submitted and this is for a a general e-commerce website let's say when an order is submitted and the inventory is unavailable we place the order as a back order which makes sense when you read it individually and there's also another rule in the same specification file uh which you hand to the coding agent which says u no order

**[01:04]** shall be placed as a back order and this is a rule we've set so individually read these two lines make sense right but in when an LLM reads this reads both the rules together both cannot hold true at the same time so we need to make sure the we resolve this ambiguity that the LLM is observing and uh the scope and the reason we uh put an effort into this project is based on public research and recent research we've observed there's a 20 to 40% drop with unclear prompts on the

**[01:46]** accuracy the LLM uh generates on the code accuracy right and 60 to 90% % of valid code is still wrong after it writes it and also in that case we observe two times the more more regressions when we uh deploy that code so where do bugs like these hide right we want to detect these bugs before they reach the code base and the way only way to do that it's similar to how we write design docs similar to how we draw diagrams and flowcharts to make sure the flow is set before we write any code. We

**[02:22]** want to verify that without a human or anyone reading these files as the first reviewer. In one sentence, let's say the ambiguity and wording wrong level of detail, but across sentences, we can observe conflicts and gaps in the specification or rules, right? Sentences need reveals that need search and between them and ambiguity searches. So we have a three-step process to do this where the LLM will first refine it. It will try to clean up the wording on its own and um if it succeeds then well

**[03:01]** and good but if it cannot we then formalize the um English language into SMT formulas. So SMT lib is a certain set of type of function which we pass to a SAT solver a satisfiability checker where it's going to give out a boolean saying this expression that you've given me is valid true or false invalid and then once the solver gets back to us if that expression is valid then we don't do anything. But if it detects any ambiguity between two sentences or within a sentence where there's two

**[03:37]** meanings to a sentence, then we detect that and tell the LLM to recheck that sentence and it's going to reiterate on that. For example, the rules we saw, we've seen when order is submitted and inventory is unavailable, we shall place the order as a back order. And in SMT format, it kind of looks like this. This is like a mass formula, right? Once we go deeper, we once we detect this, we also do a three-step process again where we sample the translations again and again. We ask

**[04:19]** the LLM to translate it seven times or 10 times and to understand whether this LLM is behaving this way uh based on its inherent capabilities or is something affecting it to behave this way and then based on logical equivalence of these seven or 10 um different set of interpretations by the LLM we cluster them on logical equivalence which sets which uh um entries came under which uh assumptions that the LLM made for itself and then we accept or ask the user to clear out the

**[04:56]** ambiguity or abstain from implementing that in the codebase. This is an example of asking the human um what you want to do with that spec rule that was um perhaps contradicting. remove the record is very a very vague statement. The LLM cannot can interpret anything it wants but we shouldn't allow that to happen and we either give two options we keep it as is the record is deleted or we retain it and but hide it from the users which one does the user. Um a conflict is when the examples we

**[05:41]** example we saw rule one it's conflicting with rule three and a gap is where no rule covers an idle order in this example where the LLM detected an actual sorry process or pipeline detected there's no um entry for this rule where you are missing something all in Well, it cannot do a lot of things. End of the day, we want to make sure there is no oracle uh for for specification correctness other than the user. User needs to make sure to check every part of the snippet part of the

**[06:23]** rule book before sending it to the LLM. And um we as a tool only can help them and the user is more important here because of implicit domain knowledge. The LLM doesn't know a lot of domain knowledge and there's no guarantee I mean LLM only uh user can give that guarantee right and there's thin evidence right now for formalization and how it can be used in agents we are emerging in this technology what do we take back from this um talk check the spec always before you pass it

**[07:02]** down to the agent uh cluster the translation We what we do is we cluster the translation by logical equivalent to determine the different LLM interpretations and where it's genuinely going wrong. The LLM translates the solver checks and the human decide. We give give the human uh options and if there's no answer to that we use LLM judges or abstain from implementing that piece. Here are the references and um this work has been majorly contributed by my team um Anda Jin, Stefan, Nia and Delmos. You

**[07:42]** can check out their blog in the website link provided and um del deeper into this. Thank you.
