---
title: "Green Pull Requests Can Still Break the Trunk"
speaker: "Preetam Dwivedi 等 2 人"
org: "Uber"
event: "AI Engineer Code Summit 2026"
date: 2026-11-12
video: https://www.youtube.com/watch?v=hX140a5klW0
duration: "27:35"
channel: "AI Engineer"
crawled: 2026-12-24
---

# Green Pull Requests Can Still Break the Trunk

> 演讲者：Preetam Dwivedi（Uber） 等 2 人 · AI Engineer Code Summit 2026 · 2026-11-12 · [演讲页](https://ai.engineer/code/2026/talks/online-uber-merging) · [视频](https://www.youtube.com/watch?v=hX140a5klW0)

*以下为官方机器生成逐字稿（时间戳相对演讲起点），识别错误可能残留。*

**[00:04]** Hello everyone. We are here to present our talk, merging at AI scale. This is essentially Uber's journey from going to a fully green trunk to somewhat broken trunk. I'm Preetam

**[00:21]** Dwivedi. I'm a staff engineer at Uber working in developer platform. Hi, I'm Manjiri. I'm a senior engineer working alongside Preetam in the developer plan at Uber. Great. So here's the outline for the talk. We're going to go over how the merging works at Uber at the moment, and then how AI changed the landscape, and then how to respond to that, how we adapt it, and then discuss the results and talk about what are we planning next. So at Uber, we have six language-based monorepos, where more than 5,000 developers are contributing

**[01:05]** over 36,000 commits, 27,000 PRs every week. And pretty much every changes to the services libraries are being done in one of these monorepos. For the purpose of this talk, we're going to focus mostly on Go code when we talk about anything because that is the biggest one and that's where the most of the scaling challenges we face. So let's understand the problem a little bit and understand why we need a merge queue here.

**[01:38]** So given here, basically we have two users, user A and B, grading PR A and B on a base edge from

**[01:48]** the trunk and when the PRs are created and CI is run, the CI is green, builds are passing, everything is good. Now when A is merged into the trunk, we can see the builds for the merge commit are still green, builds are still passing, but when the PR B is merged into the trunk, builds are no longer green. And the reason is that B was never tested with the changes that were merged by A. So we never tested the combination of those two things before merging,

**[02:24]** and hence when B is merged, it's broken. Now imagine when we have thousands of engineers working in a monorepo and everyone is making changes, like hundreds and thousands of those every day. This is a constant problem where trunk is broken very frequently and there is a burden on fixing and there is a toll across the company to sort of figure it out and fix it.

**[02:57]** So here we're going to present a solution to that problem and that solution is Summit Queue. That is our Uber's merge queue that we deploy to solve this problem. And in this case, we can see our two examples here, PRA and PRAB. And here, essentially, what we are doing is we are predicting the futures that could be true on main. So there are three things here. A could land on its own to the main. B could land on its own to the main. And then the combination of A and B.

**[03:31]** In general, I think what we're going to do is that we want to land the change that is going to keep the trunk green as a whole. So in this case, when we land A and B together, the trunk is green. And that's how basically SummitQ works and keeps the trunk green for our monorepos. Now, how does it scale in this version of it? There are three things that SummitQ employs. The very first thing is target analysis. What it means is when two users are working across two different services, they don't really have any overlapping changes.

**[04:07]** So those two things can be built and tested independently of each other and then can be merged. So this allows us to basically get higher throughput and not serialize every change that is entering into the queue. Second is probabilistic speculation. What it means is we are using historical the build information and also the the change characteristics to predict what is the success score for a given change. And then we are using that to basically decide what our builds are

**[04:41]** likely needed in order to land that change. And so in that case we prioritize the builds that are most likely needed and are important for that change to be much to the trunk rather than like every other build that comes from the speculation. The third part is bypassing the large changes. What it means is that if we have a large change sitting in the queue, which is taking longer to build, and at the same time if we have a smaller changes entering into the queue, those can be built faster.

**[05:09]** And so those changes don't need to wait for large changes to land before they can land. So in this case, we can land the smaller changes without landing the larger changes first. And this optimization allows us to basically move fast and get a higher throughput of the queue. So this is what has worked when it was just humans landing changes, creating PRs. But then we had AI, and the changes at which the PRs were created and landed, it all changed. So to understand it better,

**[05:45]** let's look at some of the numbers. So in January 2026, we were doing roughly 90 requests every hour.

**[05:55]** And by March, we were doing 130 requests every hour. So that's roughly a 44% increase in two months. And the reason for this increase is primarily because of the AI-generated changes. Now, given the way the system was built, the rate of these changes had effect on it.

**[06:18]** So looking into those, we had 30 minutes of P95 line times when we were doing 90 requests every hour.

**[06:27]** And that went to roughly three to four hours when we were doing 130 requests every hour. So in this case, we were still keeping the trunk green at all times, but at the cost of developers essentially waiting for three to four hours to land their changes to the trunk.

**[06:46]** Now I'm going to hand over to Manjri, and she's going to talk about our response to it and how we adapted to the situation.

**[06:55]** Great. Thanks, Pritam. So, Pritam just walked us through a few optimizations that SubmitQ had that worked so far in keeping up with the demand that humans generated.

**[07:07]** But once AI came into the picture, the optimizations we had were no longer sufficient. So, our response essentially was another set of optimizations to our existing SubmitQ. And we approached the response in three different ways. The first was we introduced this concept of admission gating, which helped us to shape the traffic that we accept into the queue. Next, we introduced the concept of deferrals, which is a secondary queue that we introduced that helps with developer experience from the pain that comes with admission gating.

**[07:43]** And lastly, we implemented what we call conflict relaxation, which helps us buy back more parallelism within the queue itself.

**[07:54]** Next, we will look at each of these interventions in a little bit of depth and understand exactly what each of them are doing.

**[08:03]** So the first one, admission gating, is basically what it sounds like. There is a gate at the admission of every request into the main submit queue. we look at the request that comes in and we categorize it as one of two things. Either it's a small change or it's an expensive change. And the definition of this could be anything. One of the definitions that we use is the target analysis that Pritam talked about earlier in the slides. A small change touches fewer targets.

**[08:35]** an expensive change might be something that spans across multiple targets, the entire build graph, something like that. So a smaller change is more likely to give you higher parallelism. And we basically say admit it during peak hours and add it to the active submit queue, build and test as usual and move along. But an expensive change has the capability to basically be a bottleneck by holding resources needing to validate against everything else that's in the queue.

**[09:11]** So to protect the rest of the queue, what we do in this phase is just to reject any expensive change during peak hours.

**[09:21]** What this means is that the developer has to come back and retry their expensive change outside peak hours. So this gives us control into what enters the queue by moving the burden onto a very small subset of changes and developers.

**[09:40]** Let's look at the trade-off of admission gating. After we implemented this, we definitely observed an increase in our throughput. We were able to achieve over 20% increase. Our land rate went from 130 to about 160 during business hours. but it came at a cost. And the cost is that developers become the schedulers. Not all developers, since we do protect the smaller changes, but you can imagine if you are a developer who owns any types of libraries that span the entire code, you will be particularly

**[10:18]** targeted in this because the work that you do naturally falls into the expensive change bucket. So we managed to protect the capacity during peak hours, but had to make developers wait. Next slide. So the next thing that we do is targeted more towards bettering the developer experience of the cons that come from admission gating.

**[10:45]** What if instead of outright rejecting expensive changes, we are able to record them and replay them back into the main queue based on the status of the queue when we have, let's say, a better handle on the capacity. And that's exactly what deferrals implement. During peak hours, if an expensive request comes in, we no longer reject it, but put it into a deferred queue where it is perfected. and once the gates permit, usually upon, for example, we can say after peak hours,

**[11:20]** we put this persisted request back onto the active submit queue. So essentially, we shape the traffic in a way where we release more expensive changes when the queue is able to handle it. So what this solves is a developer submits once and then we automatically release it for them when the capacity allows. Next slide. So the trade-off here is it solves the problem for the developer. They don't have to wake up early, stay up late, try to find a particular window

**[11:54]** where the queue looks good and hit the button on their end. We will handle that for them. But the other side of this, the path that comes with this is that it doesn't really solve the waiting for the developer. You still have to wait the same amount of time for your expensive change to go into the queue. Next slide. So before we look at the next and final optimization that we did, I want to touch a little bit on the concept of what a target overlap is and how that serializes work in some way.

**[12:33]** So recall that Fritam mentioned the target analysis that we perform to determine whether two requests should be serialized or can they go in parallel. So an example that we are looking at here is a strict one connected component. What this means is that each of these requests, A through F, touch some subset of targets and there's at least one overlap of targets between each pair of views. So like A and B overlap on at least one target, B and C overlap at least one target, similarly for C, D, E, and F. And what this makes SubmitQ do is

**[13:13]** group all of these requests into a single component. And that means that all of these have to go together. And this is basically what prevents us from doing work faster.

**[13:29]** and the next optimization we do is how do we break this? Is there a way where we can break this up in a smart way? Next slide. So conflict relaxation is what helps us break these links in an informed fashion. Before is basically the status quo. Any relevant overlap between two requests makes them conflict with each other and makes them serialize one behind the other. But with relaxation, we essentially do three steps. First, we rank the overlap. So it's no longer a binary decision of,

**[14:09]** is there at least one overlap between these two requests? Think of it more as a, how strong is this overlap? Once we have that, we keep the stronger links and relax the weaker ones to buy back parallelism based on a config value that we set. Next slide. So the first step is essentially scoring these edges or these overlaps. We use a Jaccard scoring for computing this dependency overlap. We basically have overlapping targets. We check for that and any new dependency edges that are introduced.

**[14:46]** We compute a combination of these two into a continuous valued score between 0 and 1 where a higher value of score indicates a stronger overlap and a lower value of the score indicates a weaker edge with fewer targets that overlap between the requests. Next slide. Once we are armed with this knowledge, we basically make this conflict graph again, right? So taking the same example and adding some numbers to the conflicts that we have from the earlier slide.

**[15:20]** Let's say we have these six changes and the config value we set says we want at least 50% parallelism in the queue at all times. What this means is that we need at least three separate queues that are working independent of each other. And based on the overlap scores that we have computed, we are able to make this choice of dropping certain edges in order to be able to achieve that target queue size that we have. So in this case, the weakest edges are between B and C and D and E.

**[16:01]** And we drop those two, which gives us three separate connected components. And this is how we essentially go from a serial chain of six requests to a parallelized chain where two each exist in three separate queues. Next slide. So next comes a question of where exactly do we make this determination of dropping the edges, right?

**[16:29]** So there are two places where we can do this. One is at a global level. Every time we are trying to assign conflict drafts and building them, we can basically recompute this every time.

**[16:44]** And what that does is it introduces some level of instability into the graph, which is determined by any new request that enter the queue, any work that finishes and exits the queue.

**[16:58]** So essentially, we can do that. But what we chose to do instead was a more local assignment of overlaps. And the place that we choose to do this at is only at the new arrival checkpoint. So once a new request comes in, we essentially take that and compute the edges of this with everything that exists in the queue,

**[17:25]** make the decisions and that's how it stays. The next decision making will only happen when another new arrival comes in. So the concept is simple. We assign once at entry time and basically reuse this. What this helps us do is any work that we schedule based on previous conflict graphs that we have

**[17:49]** created is preserved and it helps us hang on to speculative builds that can help us move faster towards a finalization of its best. So the trade-off of this final intervention was the

**[18:06]** biggest that we saw. We saw over 50% increase in the throughput. So we went from about 160 lands per hour to almost 250, sometimes even greater during peak hours. So it worked in that it not only helped us significantly improve our throughputs while giving us extremely good

**[18:30]** P95 land times, but it came at a cost as everything does. And the trade-off that we have given away here is basically what Pritham alluded to in the very first slide talking about the integration testing. Some combinations of changes will land untested because we are dropping edges from our

**[18:53]** conflict graph. What this means is main can now be broken and this creates essentially a new obligation where we have to validate what lands after it has landed. And to talk a little bit more

**[19:10]** about how we do this, I will hand it back to Pritam. Great. Thanks Manjri for walking us through

**[19:20]** those three solutions that we employed. So taking back this example that we had initially, We had basically two changes here, A and B, and say we do a pre-merge validation independently after relaxing those conflict between those two things.

**[19:39]** And then say we landed. So now the landed state is essentially A lands first, then B, and now the combination of A plus B fails on the truck.

**[19:51]** So this is where we started at the start of this talk. And so now we have a broken trunk again. So now how are we dealing with this? So we have a system here called StowPipe. And StowPipe is our post-land validation system. It's responsible for validating any commit that lands on to the main and then making sure that it detects basically if builds are broken. And if so, then and it creates a recovery strategy for that. Now, here we have basically two things.

**[20:32]** One is every change that is being landed by SummitQ lands onto the main trunk. And then we have the second reference here, or the pointer, if you call, is the verified main. And the verified main is essentially the one that is being managed by StowPipe. So let's take an example to understand it better. So imagine we have this commit A where main and verified main both are pointing to it. This is a good known commit. This is building. This is green on the trunk.

**[21:07]** Now let's say we have another set of commits that land onto the main, say B, C, and D. Now main moves to point to the D commit. So at this point, a store pipe is going to take this range of commits, essentially B, C, and D, on top of A and validate these newly landed changes to see if this new state is still buildable and is still passing or not.

**[21:36]** In this case, we can see it fails. And so now a store pipe is not going to move the verified main pointer in this case. it will just keep it at A because that's what the good known last commit is on the trunk. Now over time more commits land under the trunk and main moves to commit G. So now between the

**[22:00]** new state that we have G and the previously good known state which is A, we have more commits in between. So we have B, C, D, E, F, and G commits in between. So now store pipe is going to take those commit range and basically validate and see if those are buildable and if builds are passing. So now say in this case builds are passing and so the store pipe will basically take the verified main pointer and point it to the newly validated good known commit G in this case.

**[22:37]** So that's what a store pipe does. It is essentially observing the newly landed commits onto the main, verifying if they can build or not. And if they pass, move the pointer. If not, then continuously look for more changes and keep validating. So now let's look at when a commit landed on main breaks the trunk. So what happens in that case? As I said earlier, StowPipe is essentially validating and then detecting that it failed. And on failure, it basically alerts.

**[23:11]** So OnCall gets paged. And as a response to this broken trunk, OnCall is responsible to prepare a fix or revert that change, get it reviewed, and then land through SummitQ.

**[23:25]** and then eventually it merges back into the trunk and then a stovepipe continuously validates the new state to see if it has been fixed or not and then accordingly move the pointer to the newly landed comment. So with all of this, I want to just recap on basically what we have achieved. So at peak times, we are able to do roughly 300 Lens per hour we are still able to maintain our P95 land time to 30 minutes. And this is essentially a 233% increase since the January numbers that we have,

**[24:08]** which were like 90 lands per hour. So with this, we are doing all this work in the open. We have SummitQ and StovePipe being developed and everything is in the open source.

**[24:26]** So if you want to explore and contribute, do scan the QR code, explore the project, and feel free to contribute to the project.

**[24:38]** What are we doing next? And as we have already done this work, we are still looking ways to make it better, optimize for throughput, handle the recovery process in a better way, and also improve on how we tag what is green or not.

**[25:00]** So as a first thing we are thinking about is on SummitQ side basically batching related changes together. So that way we run less number of builds and we can do more work with the same amount of resources. Second is today we have a single pointer, verified main, which points whether a repository head is green or not, or a given commit is green or not.

**[25:25]** We want to do better where basically we can say a given service is green, a given project is green. So even if a commit on the trunk is broken, we can essentially tell which part of the trunk is broken and not all of it.

**[25:40]** So that would allow us to basically do a better sort of rollouts of those services and changes, and we don't have to block it.

**[25:49]** And the third one is basically, as I said, the recovery process from a broken trunk is manual. So most of the investment is on automating the fixes or reverting the fixes and then landing those to Summit Q in an automated way so that our time to recovery can be reduced and we can fix the broken fronts faster.

**[26:13]** And so as a closing point, I want to call out that we chose a hybrid approach to validating the changes. One, we are still doing the pre-merge validations. We are still making sure that we

**[26:32]** test the changes where it matters and relax the changes where we can take that hit and validate validate them later after they land to the trunk. And then we are running the whole exhaustive validation with the help of a store pipe post landing to the trunk. And that allows us to basically have this balance where we are validating whatever matters before and then validating everything at the end to make sure it is still right. And our consumers can consume the good

**[27:06]** state. And with that, that would be our end of the talk. If you want to learn more about Summit Queue and inner working software, feel free to scan these QR codes. These are the previously talks that we have done on Summit Queue in depth, and they go over in detail on how it functions internally. And again, thank you. Thank you.
