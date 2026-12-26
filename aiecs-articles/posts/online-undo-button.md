---
title: "An Agent's Change Is Not Safe Until Its Recovery Has Been Tested"
speaker: "Tanmay Sah 等 2 人"
org: ""
event: "AI Engineer Code Summit 2026"
date: 2026-11-11
video: https://www.youtube.com/watch?v=ZZ19zhYnDKY
duration: "16:37"
channel: "AI Engineer"
crawled: 2026-12-24
---

# An Agent's Change Is Not Safe Until Its Recovery Has Been Tested

> 演讲者：Tanmay Sah 等 2 人 · AI Engineer Code Summit 2026 · 2026-11-11 · [演讲页](https://ai.engineer/code/2026/talks/online-undo-button) · [视频](https://www.youtube.com/watch?v=ZZ19zhYnDKY)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:03]** Today joining me is Dolly and we will be presenting the missing undo button for coding agents. So imagine a coding agent working on a repository issue. It applies patch run the tests and everything passes. It even creates a release tag but then a downstream integration fails. Now here is the question. Can the agent actually get everything back to the state it was in before? So git can tell us what changed in the repository. But what about changes outside git such as external API calls

**[00:52]** or runtime configurations or notifications. And simply retrying an operation does not necessarily undo what already happened. So we wanted to understand not just whether agents can complete task but whether they can recover when something goes wrong.

**[01:20]** This brings us to our first research work undo bench. We wanted to investigate whether an agent's ability to complete a task also translates into its ability to recover from failure. We evaluated agents across 2,880 paired trials comparing normal execution with execution under an injected failure. So under normal conditions, the agent achieved an 84% success rate. But when we introduced failures only 47% of the normally successful trials recovered successfully. Notice that

**[02:04]** these two percentage though have different denominators. But yeah so even when an agent uh can complete a task successfully recovery remains a significant challenge. Now let's look at a specific failure scenario. Imagine a coding agent sending a request to an external system to create a ticket. The request has been sent and the agent is waiting for a response. Next, the server receives the request and successfully creates ticket number 781. But the acknowledgement gets lost on its

**[02:50]** way to the agent. From the agent's perspective, the request has timed out, but the agent does not know that the ticket has already been created. A timeout tells us that the response didn't arrive, not that the operation failed. So the agent tries the request without checking whether the oper whether the first operation committed and now we have two tickets even though the agent intended to create only one. So in undo bench knives produced duplicate effects in 54% of

**[03:34]** these kind of trials. That's why we need to distinguish a failed response from a failed operations. Now the failure phase also changes the answer. What do I mean is that recovery also depends on when the failure happens. Before the mutation retrying is generally safe because nothing has changed but during the mutation the system had may be partially modified. So we need to inspect its state and after the mutation the operation may have committed even if the acknowledgement

**[04:21]** was lost. As we just saw, retrying could create duplicates. So, we need different recovery strategies depending on the failure phase. Now, why can't we just use get reward? So, Git can restore repository changes, but coding agents also modify their runtime state including tool registries, middleware and configurations. They can also trigger external effects such as deployment or database rights. So, get rever does not reverse all these changes. The recovery mechanism has to

**[05:14]** match the type of effect the agent created. And this becomes particularly important when coding agents start modifying their own execution environment or what we call the agent hardness. This includes prompts, tools, middleware, event listeners, resources, and routing configurations. Such changes may improve the agent's performance, but they can also make recovery more difficult. In other words, an agent can become more capable while becoming less recoverable.

**[06:03]** Uh that's why uh that's why undo needs more than an inverse command. Uh now like undoing a change is not always as simple as reversing a command. Suppose an agent changes a timeout from 30 to 60. To undo that change, it needs to know that the original value was 30. That's why EVO undo captures a pre-state witness before applying the mutation and that witness provides the information to restore the original state and later verify that uh verify that recovery actually worked.

**[06:49]** Now question comes how often uh do improved hardnesses fail? So in Evo Undo, we evaluated 600 self- evvolution tasks. Out of those 478 produced capability improvements, but 197 of those improvements had recovery defects. That is around 42% of the capability positive cases. So here key takeaway is that a mutation can improve an agent's capability and still leave the system unable to recover reliably. Now now we can say that why please fix the undo did not work. So naturally we

**[07:42]** wanted to use prompting and wanted to tell agent that hey could you simply repair all these recovery failures. So we tested four verifier guided repair strategies but under the original recovery language none recovered the 197 naturally occurring failures. The problem was not necessarily the agent's reasoning. In some cases, the agent lacked precise information about the original state. In uh in others, the recovery language could not express the operation needed to reverse

**[08:24]** the change. So, we investigated these two limitations separately. So, two bottlenecks. First is state grounding and another one is recovery expressivity. The when we provided like precise information about what had changed and where then recovery improved from 0 to 38 out of 48 cases. And the second is recovery expressivity. So when we introduced richer undo operation recovery improved significantly from zero to 142 out of 143 cases. So these results come from the two different

**[09:10]** experimental tubros but together they show why recovery needs both accurate state information and ability to perform the required end to operation.

**[09:29]** Now question comes to our mind that can better undo mechanism rescue failed mutations. So what happens like when we give the agent better recovery capabilities. So with the original recovery language none of the 197 recovery defective mutations could be restored. But after extending the recovery language, we successfully recovered 180 out of 197 cases. That is around 92%. As a result, the number of admissible improvement increased from 281 to 461 out of 600 task. That is a 30 percentage

**[10:13]** point improvement. And that brings us to the next question. How do we build these recovery checks into the agent's evolution process? I will now hand it over to Dolly to walk through the EVO undo algorithm. All right, thanks San. Uh so let's get into the working on how Evo and actually works. So first we will start with the agent pro. Uh first the agent will start the agent pro processes the mutation on which state it is currently in along with the effect contract and the recovery plan. And

**[10:55]** before applying the mutation we captured the state witness representing the original state and even before that the then a testing in the testing environment agent will apply the mutation and execute the recovery plant uh an independent verifier will also verify the original if uh verify to check if the original state has been restored or not. If the mutation improves uh the capability based on the userdefined criteria and passes the recovery um check the agents

**[11:31]** admit the changes otherwise well uh the agent attempt to repair or the verifier itself rejects the mutation altogether. This way the recoveryability becomes a part of the admission decision rather than something that we strategize or even plan once we are uh deployed the deployed the AI agent. Okay. So with next we will walk through as as Tan have already explained in given an example let let me walk through how the ex uh how that example of a timer changing from 30 to 60 would look like in action.

**[12:12]** So let's take let's start with the original state the simple example that uh simple example of um our agent having the time value of 30 before changing anything the evoando would first read the original value and then it will save the it will capture the original value as a state witness. We know exact we so we know exactly what need to be restored when when and when if we have to restore it we would know what what need to be restored or which state would be the

**[12:45]** true state to return back to. Now the agent so next come the mutation. Now the agent changes the timeout from 30 to 60 as we want it to do. And if recovery is required uh if recovery is required the undo uses the saved witness to restore the timeout to 60. Now independently the verifier finally an independent verifier would also confirm that the uh recovered value matches the original value. So the recovery isn't considered successful simply because an undo command was run

**[13:19]** but also the verifier would verify the resulting state to make sure that we are in fact doing the uh recovery those in the state we want it to be. Well now comes the bigger question. So so we have this capability of recovery in our arsenal. Should we be using it for uniformly and applying the recovery mechanism to all the failures? Well, of course not. Um, not every failures can be recovered the same way. If nothing has changed, then the then simply if if nothing has changed in the in the

**[13:55]** system, we would simply want it to um recover uh we we would simply want it to safely retry. we would want the agent to simply retry if uh and try to achieve the state that we want to be. However, if we have the original state uh once we have the original state, we can restore it. If the external action has already been committed and we need uh it's then when we would need a compensation mechanism, compensation action to comp compensating action to reverse its effect. And if we cannot

**[14:31]** recover the recovery uh and we cannot if if and if we cannot the cannot verify that recovery is safe or the verifier have rejected the recovery then the agent should stop and escalate. The right response definitely depends on what actually happened and what we what can be safely reversed or not. That brings me to the almost the last slide which is about bringing everything together on our two paper undo bench and ebo undo. The so the key takeaways here are first

**[15:09]** the undo bench shows the successful task execution. Uh the undo bench shows that the successful task execution doesn't guarantee doesn't always guarantee the successful recovery of it. Uh secondly, the EVO undo algorithm provides a structured process. Capture the original state, apply the mutation, recover independently, verify and restoration. So the EVO undo algorithm does work in the in the fash in the way we intended it to. And third, we should admit self-evolution changes only when the

**[15:43]** when both the capability and the recoverability requirements are met. So ultimately as we give agent more autonomy, we should also give them more uh reliable ways to recover from their actions. All right. So and finally I hope you remember the agent from the beginning. It was looking for an undo button. Well, now it has one. We have started building this capability through our research project Evo undo. And you can explore the work through the in in the GitHub

**[16:15]** repository. can scan the QR code on the screen to get to the page. Our goal is to make the recovery a fundamental capability of AI agent so that we not only have the the agent does not even execute the action but also recover when something goes wrong as well. Thank you so much.
