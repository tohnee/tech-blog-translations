---
title: "Optimization"
source: https://web.stanford.edu/class/cs329z/slides/lecture09.pdf
date: 2026-10-21
pages: 125
crawled: 2026-12-10
---

# Optimization

> PDF 讲义文本抽取：[lecture09.pdf](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf) · Stanford CS329Z

Op#miza#on
Diyi Yang, Michael Ryan, John Yang
CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
•Guest Lecture next Monday!
•Homework 2 releases next Monday.
•Homework 1 due next Friday, Midway report is the following week.
Announcements

CS329Z: Engineering AI Agents
Quick Poll: Which Prompt is best for PaLM 2-L-IT
A
B
C
[Math Problem]  Let’s think step by step.
[Math Problem]  Take a deep breath and work on
this problem step-by-step.
[Math Problem]  Let’s combine our numerical
command and clear thinking to quickly and
accurately decipher the answer.
71.8%
74.5%
80.2%

CS329Z: Engineering AI Agents
Op#miza#on enables us to specify
intent through data and evals and
improve our system.
To d ay we  w i l l  b re a k  d ow n
common op#miza#on algorithms
and when to use them.

CS329Z: Engineering AI Agents
Learning Objec#ves
•Iden#fy when to use opYmizaYon for AI systems.
•Describe various common context/weight opYmizaYon algorithms.
•Diﬀeren#ate Ymes to use each opYmizaYon strategy.

CS329Z: Engineering AI Agents
Lecture Overview
•CondiYons for OpYmizaYon (5 minutes)
•Context OpYmizaYon (25 minutes)
•Weight OpYmizaYon (25 minutes)
•OpYmizaYon with Agents (10 minutes)
•Which Strategy to Use (10 minutes)

CS329Z: Engineering AI Agents
CondiYons for OpYmizaYon
CondiYons Context/Prompt Weights Which to Use?Agents

CS329Z: Engineering AI Agents
Three Pillars of AI Systems
Data
•Training Data
•Rollouts
•Demonstrations
•Human Feedback
•…
System or
Model
•Language Model
•Compound AI
System /
Workﬂow
•Agentic System
•…
Evaluation +
Metric
•Pass Rate
•Exact Match
•LLM Judge
•Cost/Latency
•…
T o opYmize an AI System you need all three!

CS329Z: Engineering AI Agents
Is (Context) Op#miza#on Necessary?
•Do we really need to ﬁddle with prompts anymore?
•Aren’t models going to just get beger with scale?
•OpYmizaYon is useful for LAST MILE adaptaYon.
•Once we know your exact sehng we can adapt to it.
•Models oﬀer a great general soluYon, we can opYmize for the speciﬁcs.
Image Credit: https://msukhareva.substack.com/p/the-last-mile-problem

CS329Z: Engineering AI Agents
When to Op#mize
•You have data and evals that suit your
parYcular domain.
•Examples and feedback can communicate
requirements that are diﬃcult to express
completely in a prompt/system
•SomeYmes proper evals convey intent beger
and you can tune the system to your evals.
•The system has many complex components
that are diﬃcult to tune manually.

CS329Z: Engineering AI Agents
Beneﬁts of Op#miza#on
•Greater reliability: Reduce recurring errors and
improve consistency across tasks.
•Domain adapta#on: Improve performance on
specialized tasks, workﬂows, and requirements.
•Lower cost and latency: Maintain quality with smaller
models, shorter prompts, or fewer tool calls.
•Learning from experience: Turn successful trajectories
and failure feedback into lasYng improvements.
•Adaptability: Adjust behavior as models, tools, and
task requirements change.

CS329Z: Engineering AI Agents
Context OpYmizaYon
CondiYons Context/Prompt Weights Which to Use?Agents

CS329Z: Engineering AI Agents
Fewshot OpYmizaYon

CS329Z: Engineering AI Agents
Fewshot Promp#ng
Image Credit: https://arxiv.org/pdf/2005.14165

CS329Z: Engineering AI Agents
Fantas#cally Ordered Prompts and Where to Find Them [Lu et al., 2022]
Image Credit: https://arxiv.org/pdf/2005.14165
Try a bunch of prompt orderings on the trainset and measure how this changes labels on
the probing set.  InteresYngly we throw ignore the ground truth labels on the probing set.

CS329Z: Engineering AI Agents
Fantas#cally Ordered Prompts and Where to Find Them [Lu et al., 2022]
the ending is universally panned
features mulYple endings
nice movie
quite hard to sit through
0
0
1
1
High Global Entropy
the ending is universally panned
features mulYple endings
nice movie
quite hard to sit through
0
0
0
0
Low Global Entropy

CS329Z: Engineering AI Agents
Fantas#cally Ordered Prompts and Where to Find Them [Lu et al., 2022]
High Local Entropy Low Local Entropy
01
the ending is universally panned the ending is universally panned
01
Average over probe set
logprobs logprobs

CS329Z: Engineering AI Agents
Fantas#cally Ordered Prompts and Where to Find Them [Lu et al., 2022]
Image Credit: https://arxiv.org/pdf/2005.14165
Using the probing set and measuring entropy approaches the oracle ordering accuracy
(trying every ordering to ﬁnd the best on the devset)

CS329Z: Engineering AI Agents
Bootstrap Reasoning
Image Credit: https://arxiv.org/pdf/2201.11903
We know Chain of Thought Reasoning is important… but labeled examples
for few shot ooen do not come with reasoning.

CS329Z: Engineering AI Agents
Bootstrap Reasoning: STaR [Zelikman et al., 2022]
Image Credit: https://arxiv.org/pdf/2203.14465
We can rejecYon sample our way to mining reasoning traces

CS329Z: Engineering AI Agents
Bootstrap Reasoning: DSPy [Khaaab et al., 2023]
We don’t even need to ﬁne-tune; just rejecYon sample successful reasoning.
Input
 ModelReasoning
Output
Metric
Input
 ModelReasoning
Output
Metric
Keep
Discard
Then try out
combina#ons on
the devset to
ﬁnd best
performing
fewshot
examples.

CS329Z: Engineering AI Agents
Bootstrap Reasoning: DSPy [Khaaab et al., 2023]
Image Credit: https://aclanthology.org/2024.emnlp-main.525.pdf
Table Credit: https://arxiv.org/pdf/2310.03714
Bootstrapping Reasoning/Outputs and then
randomly searching on the trainset can be beaer
than providing human reasoning or gold labels.

CS329Z: Engineering AI Agents
ReﬂecYve OpYmizaYon

CS329Z: Engineering AI Agents
Large Language Models as Op#mizers [Yang et al., 2024]
Image Credit: https://arxiv.org/pdf/2309.03409
Allow the LLM to see past
instruc#ons and how performant
they were, then ask the LLM to
write a new instruc#on.

CS329Z: Engineering AI Agents
Large Language Models as Op#mizers [Yang et al., 2024]
Image Credit: https://arxiv.org/pdf/2309.03409
IdenYﬁes interesYng strategies like “Take a deep breath…”

CS329Z: Engineering AI Agents
MIPROv2 [Opsahl-Ong et al., 2024]
Image Credit: https://aclanthology.org/2024.emnlp-main.525.pdf
1.Bootstrap DemonstraYons (Reasoning/Output if the program is Co T)
2.Propose InstrucYons based on ReﬂecYon
3.Search the CombinaYons of InstrucYons and DemonstraYons
Let’s walk through an example!

> Bootstrap Fewshot Genera#on
We run training examples several Ymes to collect successful
traces of your program to use as few shot demonstraYons.

> Bootstrap Fewshot Genera#on
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
LM Program

> Bootstrap Fewshot Genera#on
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
LM ProgramTraining
Input

> Bootstrap Fewshot Genera#on
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
LM ProgramTraining
Input Metric

> Bootstrap Fewshot Genera#on
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
LM ProgramTraining
Input Metric

> Bootstrap Fewshot Genera#on
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
LM ProgramTraining
Input
Species Prediction Rationale and Output
If the output scores poorly on the metric we discard the trace
Metric

> Bootstrap Fewshot Genera#on
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
LM ProgramTraining
Input
Species Prediction Rationale and Output
If the output scores highly on the metric we keep the trace
Metric

> Bootstrap Fewshot Genera#on
petal_length: "1.4",
petal_width: "0.2",
sepal_length: "4.6",
sepal_width: "3.2",
rationale: “Let’s think step by step in order to predict
the iris species. We know that the petal length is 1.4 cm,
which is relatively short compared to the other species.
The petal width is 0.2 cm, which is also relatively narrow.
The sepal length is 4.6 cm, which is relatively long, and
the sepal width is 3.2 cm, which is relatively wide. Based
on these characteristics, we can conclude that the iris
species is likely to be setosa.",
answer: "setosa"
. . .

> Grounded Instruc#on Proposal with MIPROv2
We collect several details about your task to inform the
prompt proposal LM.

> Grounded Instruc#on Proposal with MIPROv2
1. Program-Aware Grounding

> Grounded Instruc#on Proposal with MIPROv2
1. Program-Aware Grounding
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )

> Grounded Instruc#on Proposal with MIPROv2
1. Program-Aware Grounding
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
The task the program is designed to solve is classifying iris flowers into
one of three species (setosa, versicolour, or virginica) based on the given
dimensions of their petals and sepals. The program uses a language model to
predict the species by reasoning through the provided dimensions.

> Grounded Instruc#on Proposal with MIPROv2
2. Data-Aware Grounding
Sepal Length Sepal Width (cm)Pedal Length (cm)Pedal Width (cm) Species
5.1 3.5 1.4 0.2 Iris-setosa
6.3 2.3 4.4 1.3 Iris-versicolor
5.4 3.7 1.5 0.2 Iris-setosa
6.9 3.1 5.1 2.3 Iris-virginica
...

> Grounded Instruc#on Proposal with MIPROv2
2. Data-Aware Grounding
Sepal Length Sepal Width (cm)Pedal Length (cm)Pedal Width (cm) Species
5.1 3.5 1.4 0.2 Iris-setosa
6.3 2.3 4.4 1.3 Iris-versicolor
...
The dataset appears to have three classes: setosa, versicolor, and
virginica. Each of the classes has a distinct distribution on the
petal_length and petal_width variables. However, the sepal_length and
sepal_width variables appear to have less clear cut trends. Additionally,
the species variable does not provide much additional information since it
is a duplicate of the answer variable. ---
Is this correct? Can I improve this? Please let me know if so.

> Grounded Instruc#on Proposal with MIPROv2
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
classify_iris(5.1, 3.5, 1.4, 0.2)
3. Successful Bootstrapped Program Traces
“versicolor”
classify_iris(5.1, 1.8, 5.9, 3.0) “verginica”

> Grounded Instruc#on Proposal with MIPROv2
3. Successful Bootstrapped Program Traces
classify_iris(5.1, 1.8, 5.9, 3.0) “verginica”

> Grounded Instruc#on Proposal with MIPROv2
3. Successful Bootstrapped Program Traces
classify_iris(5.1, 1.8, 5.9, 3.0) “verginica”
petal_length: 5.1
petal_width: 1.8
sepal_length: 5.9
sepal_width: 3.0
rationale: Let’s think step by step to produce the answer. We know that the
petal length of 5.1 is relatively long compared to the setosa species,
which typically has a petal length of around 4.8. The petal width of 1.8 is
also slightly wider than the setosa species, which typically has a petal
width of around 1.5. The sepal length and width are both relatively long
compared to the setosa species. Therefore, based on these characteristics,
we can conclude that the iris is likely to be either a versicolor or
virginica. However, the sepal length of 5.9 and the sepal width of 3.0 are
slightly more characteristic of the virginica species. Therefore, we can
answer: virginia

> Grounded Instruc#on Proposal with MIPROv2
4. PrompYng Tips
“Don’t be afraid to be creaYve”
“The instrucYon should include a high stakes
scenario in which the LM must solve the task!”
“Provide the LM with a persona that is relevant to
the task (ie. \"You are a …\")”
“Keep the instrucYon clear and concise.”
We only show one of these at a Yme.

> Grounded Instruc#on Proposal with MIPROv2
</> Program Summary
Tips
Successful Traces
Data Summary
InstrucYons

> Grounded Instruc#on Proposal with MIPROv2
InstrucYons

> Grounded Instruc#on Proposal with MIPROv2
InstrucYons
Using the provided petal length, petal width, sepal length, and sepal
width measurements in cm, predict the iris species accurately to save a
critically endangered species from extinction.
Given the petal length, petal width, sepal length, and sepal width in
centimeters, predict the species of the iris flower (setosa, versicolour,
or virginica). Provide a step-by-step reasoning for your prediction based
on the given measurements.
Given the critical situation in which a rare species of iris is on the
brink of extinction, predict the iris species based on the dimensions of
the petals and sepals in order to save it from extinction.
...

> Op#mizing the Combina#on of Instruc#ons and Demonstra#ons in
MIPROv2
Given our set of instrucYons and demonstraYons from the ﬁrst two
steps we iteraYvely sample combinaYons to update our belief that a
given instrucYon or demonstraYon is good using a bayesian surrogate
model.

> Op#mizing the Combina#on of Instruc#ons and Demonstra#ons in
MIPROv2
Instruction 1 Demo Set 1
Instruction 2 Demo Set 2
Instruction 3 Demo Set 3
... ...
Instruction N Demo Set N
Beliefs
Sample parameters for our program based on beliefs

> Op#mizing the Combina#on of Instruc#ons and Demonstra#ons in
MIPROv2
Instruction 1 Demo Set 1
Instruction 2 Demo Set 2
Instruction 3 Demo Set 3
... ...
Instruction N Demo Set N
Beliefs
Sample parameters for our program based on beliefs

> Op#mizing the Combina#on of Instruc#ons and Demonstra#ons in
MIPROv2
Instruction 1
Demo Set 2

> Op#mizing the Combina#on of Instruc#ons and Demonstra#ons in
MIPROv2
Instruction 1 Demo Set 2
def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
Slot parameters into the program

def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
> Op#mizing the Combina#on of Instruc#ons and Demonstra#ons in
MIPROv2
Instruction 1 Demo Set 2
)
Slot parameters into the program

> Op#mizing the Combina#on of Instruc#ons and Demonstra#ons in
MIPROv2
Sample minibatch from training data
*Every few iteraYons we also do a full evaluaYon

def classify_iris(ptl_len, ptl_wid, sep_len, sep_wid):
return (
 )
LM ProgramTraining
Input Metric
Run the minibatch on the updated program
> Op#mizing the Combina#on of Instruc#ons and Demonstra#ons in
MIPROv2

Update beliefs based on mini batch results
Instruction 1 Demo Set 1
Instruction 2 Demo Set 2
Instruction 3 Demo Set 3
... ...
Instruction N Demo Set N
Beliefs
> Op#mizing the Combina#on of Instruc#ons and Demonstra#ons in
MIPROv2

Update beliefs based on mini batch results
Instruction 1 Demo Set 1
Instruction 2 Demo Set 2
Instruction 3 Demo Set 3
... ...
Instruction N Demo Set N
Beliefs
> Op#mizing the Combina#on of Instruc#ons and Demonstra#ons in
MIPROv2

Repeat num_batches Ymes, doing a full evaluaYon every
few iteraYons
Instruction 1 Demo Set 1
Instruction 2 Demo Set 2
Instruction 3 Demo Set 3
... ...
Instruction N Demo Set N
Beliefs
> Op#mizing the Combina#on of Instruc#ons and Demonstra#ons in
MIPROv2

Repeat num_batches Ymes, doing a full evaluaYon every
few iteraYons
Instruction 1 Demo Set 1
Instruction 2 Demo Set 2
Instruction 3 Demo Set 3
... ...
Instruction N Demo Set N
Beliefs
> Op#mizing the Combina#on of Instruc#ons and Demonstra#ons in
MIPROv2

Repeat num_batches Ymes, doing a full evaluaYon every
few iteraYons
Instruction 1 Demo Set 1
Instruction 2 Demo Set 2
Instruction 3 Demo Set 3
... ...
Instruction N Demo Set N
Beliefs
> Op#mizing the Combina#on of Instruc#ons and Demonstra#ons in
MIPROv2

Repeat num_batches Ymes, doing a full evaluaYon every
few iteraYons
Instruction 1 Demo Set 1
Instruction 2 Demo Set 2
Instruction 3 Demo Set 3
... ...
Instruction N Demo Set N
Beliefs
> Op#mizing the Combina#on of Instruc#ons and Demonstra#ons in
MIPROv2

Repeat num_batches Ymes, doing a full evaluaYon every
few iteraYons
Instruction 1 Demo Set 1
Instruction 2
Demo Set 3
... ...
Instruction N Demo Set N
Beliefs
Instruction 3
Demo Set 2
> Op#mizing the Combina#on of Instruc#ons and Demonstra#ons in
MIPROv2

Example OpYmized Module
“Given the petal and sepal dimensions in cm, predict the iris species.”
Given the critical situation in which a rare species of iris is on the brink
of extinction, predict the iris species based on the dimensions of the
petals and sepals in order to save it from extinction.
—
petal_length: "1.5",petal_width: "0.1",sepal_length: "5.2",sepal_width:
"4.1",
rationale: "predict the iris species. We know that the petal length is 1.5
cm, which is relatively short compared to the other species. The petal width
is 0.1 cm, which is also relatively narrow. The sepal length is 5.2 cm,
which is relatively long, and the sepal width is 4.1 cm, which is also
relatively wide. Based on these characteristics, we can conclude that the
iris species is likely to be setosa.",
answer: “setosa"
—
> Op#mizing the Combina#on of Instruc#ons and Demonstra#ons in
MIPROv2

CS329Z: Engineering AI Agents
Feedback Gradients (TextGrad) [Yuksekgonul et al., 2024]
Have an LLM reﬂect on what can be improved about an output and propagate that
feedback back through the prompts in the system.
Image Credit: https://arxiv.org/pdf/2406.07496

CS329Z: Engineering AI Agents
Gene#c Pareto Prompt Evolu#on (GEPA) [Agrawal et al., 2026]
Image Credit: https://arxiv.org/pdf/2507.19457

CS329Z: Engineering AI Agents
GEPA Example: PAPILLON [Siyan et al., 2025]
Image Credit: https://arxiv.org/pdf/2410.17127
Baseline Prompts from GEPA Paper (not the
baseline prompts from the PAPILLON paper)
Given a private user query, create a privacy-preserving request for
a powerful external LLM.
The LLM may assist without learning private informaYon about the
user.
1
Respond to a user query.
For inspiraYon, we found a potenYally related request to a powerful
external LLM and its response.
3

CS329Z: Engineering AI Agents
GEPA Example
Image Credit: https://arxiv.org/pdf/2507.19457

CS329Z: Engineering AI Agents
GEPA Results
Image Credit: https://arxiv.org/pdf/2507.19457
ReﬂecYve prompt evoluYon with GEPA outperforms baselines across tasks.

CS329Z: Engineering AI Agents
Context Op#miza#on Summary
•Fewshot Op#miza#on:
•Takeaway: Bootstrapping reasoning/output
and searching for useful few shot examples
is a strong pagern for prompt opYmizaYon.
•Reﬂec#ve Op#miza#on:
•Takeaway: Running the task and reﬂecYng on what to change, then
including that into the prompt is a strong pagern.  Evolving the prompt
based on improvements to the Pareto fronYer also helps.

CS329Z: Engineering AI Agents
Weight OpYmizaYon
CondiYons Context/Prompt Weights Which to Use?Agents

CS329Z: Engineering AI Agents
Supervised Finetuning

CS329Z: Engineering AI Agents
Cross Entropy Loss
For every token in
the vocabulary
1 when this is the
token in the data
0 when this is not the
token in the data
log probability of that
token
Recall:

CS329Z: Engineering AI Agents
Recall:
Instruction Finetuning
Image Credit: https://arxiv.org/pdf/2210.11416

CS329Z: Engineering AI Agents
SFT For Agents
•Rollout teacher on agenYc tasks.
•Post-train student models on teacher
completed tasks.
•Focus on diversity of tasks and environments.
•Student learns task execuYon.

CS329Z: Engineering AI Agents
Have a teacher
model perform the
task and then train
on the outputs.
Also possible to
verify the output of
the model
somehow and train
using rejecYon
sampling.

CS329Z: Engineering AI Agents
OpenThoughts-Agent [Raoof et al., 2026]
Image Credit: https://arxiv.org/pdf/2606.24855
Stay tuned for the Agent Data lectures!

CS329Z: Engineering AI Agents
OpenThoughts-Agent [Raoof et al., 2026]
Image Credit: https://arxiv.org/pdf/2606.24855
Finetuning on rollouts from a strong teacher helps!

CS329Z: Engineering AI Agents
FireAct [Chen et al., 2023]
Image Credit: https://arxiv.org/pdf/2310.05915
Finetune LLama2 on GPT-4 rollouts with various agent reasoning design paaerns
At inference #me allow the model to select how to reason.

CS329Z: Engineering AI Agents
FireAct [Chen et al., 2023]
Image Credit: https://arxiv.org/pdf/2310.05915
Finetuning LLama2-13B on GPT-4 rollouts makes it
a beaer agent than prompted GPT-3.5

CS329Z: Engineering AI Agents
Reinforcement Learning

CS329Z: Engineering AI Agents
RL For Agents
•Rollout student on agenYc tasks.
•Reward the student for successfully
compleYng the task.
•Focus on varying environments and task
complexity.
•Veriﬁability is key.

CS329Z: Engineering AI Agents
External reward
veriﬁes if the task
was completed
successfully.
Run several Ymes
within a group and
several groups to a
batch.

CS329Z: Engineering AI Agents
 Image Credit: https://arxiv.org/pdf/2402.03300

CS329Z: Engineering AI Agents
 Image Credit: https://arxiv.org/pdf/2402.03300
Generate an Output
KL per T okenOne reward for
enYre output
Value per T oken
Per token reward
Per token value
Generalized
Advantage EsYmate:
How useful is this
token compared to
other possible
tokens?

CS329Z: Engineering AI Agents
 Image Credit: https://arxiv.org/pdf/2402.03300
1. Four Models to keep in memory!

CS329Z: Engineering AI Agents
 Image Credit: https://arxiv.org/pdf/2402.03300
1. Four Models to keep in memory!1. Four Models to keep in memory!
2. Two Models to train every step!

CS329Z: Engineering AI Agents
 Image Credit: https://arxiv.org/pdf/2402.03300
1. Four Models to keep in memory!1. Four Models to keep in memory!
2. Two Models to train every step!2. Two Models to train every step!
3. Several (expensive) per token steps!

CS329Z: Engineering AI Agents Image Credit: https://arxiv.org/pdf/2402.03300
Generate a Group of
Outputs
Per Output Rewards
T oken Level KL
Group
Advantage

CS329Z: Engineering AI Agents Image Credit: https://arxiv.org/pdf/2402.03300
1. Three Models to keep in memory!  Also “Reward Model”
doesn’t have to be a model.

CS329Z: Engineering AI Agents Image Credit: https://arxiv.org/pdf/2402.03300
1. Three Models to keep in memory!  Also “Reward Model”
doesn’t have to be a model.
2. One Model to train every step!

CS329Z: Engineering AI Agents Image Credit: https://arxiv.org/pdf/2402.03300
1. Three Models to keep in memory!  Also “Reward Model”
doesn’t have to be a model.
2. One Model to train every step!
3. Only KL is per token, everything else is sequence level!
T oken Level KL

CS329Z: Engineering AI Agents Image Credit: https://arxiv.org/pdf/2402.03300
Advantage Calcula#on
Compute the z-score for each output reward!

CS329Z: Engineering AI Agents Image Credit: https://arxiv.org/pdf/2402.03300
ExpectaYon over a prompt pulled from our dataset, and a
group of sampled outputs for that prompt.
Avg over
group Avg over
tokens in
response
How important is this
token based on our
new policy compared
to our old
Advantage
Don’t deviate too far
from reference
Don’t over update on
any one token.

CS329Z: Engineering AI Agents
Real World Example
Image Credit: https://arxiv.org/pdf/2501.12948

CS329Z: Engineering AI Agents
GRPO vs PPO for DeepSeekR1
Image Credit: https://arxiv.org/pdf/2501.12948

CS329Z: Engineering AI Agents
On-Policy DisYllaYon

CS329Z: Engineering AI Agents
 Image Credit: https://thinkingmachines.ai/blog/on-policy-distillation/
It’s handy to get chess coaching on a game you actually
played rather than a game you just observed.

CS329Z: Engineering AI Agents Image Credit: https://thinkingmachines.ai/blog/on-policy-distillation/
SFT vs RL vs On Policy Dis#lla#on
RL
SFT
On Policy
DisYllaYon

CS329Z: Engineering AI Agents Image Credit: https://thinkingmachines.ai/blog/on-policy-distillation/
SFT vs RL vs On Policy Dis#lla#on

CS329Z: Engineering AI Agents Image Credit: https://thinkingmachines.ai/blog/on-policy-distillation/
On Policy Dis#lla#on Loss
Student logprobs
minus teacher
logprobs for each
token
Expectation over
response sampled
from policy

CS329Z: Engineering AI Agents Image Credit: https://thinkingmachines.ai/blog/on-policy-distillation/
On Policy Dis#lla#on Example

CS329Z: Engineering AI Agents Image Credit: https://thinkingmachines.ai/blog/on-policy-distillation/
Real Model Example

CS329Z: Engineering AI Agents Image Credit: https://thinkingmachines.ai/blog/on-policy-distillation/
On Policy Dis#lla#on Results
On-policy disYllaYon was more eﬃcient and produced beger models than RL.

CS329Z: Engineering AI Agents
Weight Op#miza#on Summary

CS329Z: Engineering AI Agents
OpYmizaYon with Agents
CondiYons Context/Prompt Weights Which to Use?Agents

CS329Z: Engineering AI Agents
Self Improvement

CS329Z: Engineering AI Agents
Darwin Gödel Machine [Zhang et al., 2026]
Image Credit: https://arxiv.org/pdf/2505.22954
Select parents to self-modify proporYonally to performance and
inversely proporYonal  to the number of children.

CS329Z: Engineering AI Agents
Darwin Gödel Machine [Zhang et al., 2026]
Image Credit: https://arxiv.org/pdf/2505.22954

CS329Z: Engineering AI Agents
Darwin Gödel Machine [Zhang et al., 2026]
Image Credit: https://arxiv.org/pdf/2505.22954
Both the self-improvement (parent modiﬁes itself rather than meta-agent) AND the
exploraYon (returning to prior parents instead of always building on latest) were criYcal.

CS329Z: Engineering AI Agents
Meta-Harness
Image Credit: https://arxiv.org/pdf/2603.28052
Allow a meta agent to see ALL prior experience and decide what to edit next.

CS329Z: Engineering AI Agents
Meta-Harness
Image Credit: https://arxiv.org/pdf/2603.28052
Over Yme the meta-agent can use the context to build beger and beger harnesses
for agents to solve domain-targeted problems.

CS329Z: Engineering AI Agents
Auto Research (OpYmize Anything)

CS329Z: Engineering AI Agents
Auto-Research
Image Credit: https://www.cerebras.ai/blog/how-to-stop-
your-autoresearch-loop-from-cheating
Give agent access to repository.  Let it brainstorm, write a change.  Run
experiments to see if the change was posiYve.  If metrics improve, build upon
it, otherwise reset.  Log the ﬁndings.

CS329Z: Engineering AI Agents
Auto-Research Prompt
Image Credit: https://github.com/karpathy/autoresearch
…

CS329Z: Engineering AI Agents
Auto-Research
Image Credit: https://github.com/karpathy/autoresearch

CS329Z: Engineering AI Agents
Op#miza#on with Agents Summary
•Agents are relaYvely capable opYmizers.
•Set them up in an environment where they
can log results, ideate, and execute, and
they are pregy good at opYmizing anything
that runs on sooware.
•The metric/evals becomes the most criYcal
part to control.

CS329Z: Engineering AI Agents
Which Strategy to Use
CondiYons Context/Prompt Weights Which to Use?Agents

CS329Z: Engineering AI Agents
BeaerT ogether [Soylu et al., 2024]
Image Credit: https://aclanthology.org/2024.emnlp-main.597.pdf
Some#mes it is best to op#mize the prompts, then the weights, then the prompts again.

CS329Z: Engineering AI Agents
GEPA [Agrawal et al., 2026]
Image Credit: https://arxiv.org/pdf/2507.19457
Prompt op#miza#on is much more sample-eﬃcient than RL.

CS329Z: Engineering AI Agents
OpenThoughts-Agent [Raoof et al., 2026]
Image Credit: https://arxiv.org/pdf/2606.24855
Weight op#miza#on is more data hungry, but can eﬀec#vely grow with thousands and
thousands of examples.

CS329Z: Engineering AI Agents
Reasons to use context op#miza#on
•Op#miza#on for API Access models.  Some
strong models do not provide ﬁne-tuning
access.
•Need to rerun op#miza#on frequently and
quickly. Context opYmizaYon runs faster
and on simpler infrastructure than weight.
•Environment interac#ons are expensive.
Context opYmizaYon is more sample
eﬃcient.

CS329Z: Engineering AI Agents
Reasons to use weight op#miza#on
•Context Op#miza#on fails. Especially for small
models someYmes instrucYon following skills are
minimal.
•You have a capable teacher and want a cheaper
model.  DisYlling directly into a student model is
ooen eﬀecYve.
•The context is gepng too long.  Context
opYmizaYon adds more complexity to the prompt.
SomeYmes it is useful to use weight opYmizaYon
to avoid context-bloat from prompt opYmizaYon.

CS329Z: Engineering AI Agents
Summary
SAS vs MAS OrchestraYon CommunicaYon Failure ModesCoordinaYon

CS329Z: Engineering AI Agents
Summary
•CondiYons for OpYmizaYon
•Context OpYmizaYon
•Weight OpYmizaYon
•OpYmizaYon with Agents
•Which Strategy to Use

CS329Z: Engineering AI Agents
Guest Lecture next Monday!
