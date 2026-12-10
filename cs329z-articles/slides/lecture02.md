---
title: "LLMs for Builders"
source: https://web.stanford.edu/class/cs329z/slides/lecture02.pdf
date: 2026-09-28
pages: 176
crawled: 2026-12-10
---

# LLMs for Builders

> PDF 讲义文本抽取：[lecture02.pdf](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf) · Stanford CS329Z

Diyi Yang, Michael Ryan, John Yang
LLMs for Builders
CS 329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
CS329Z: Engineering AI Agents
LLM
Applications
LLM
Adaptation
LLM
Engineering
GPU Kernels
Pretraining
Architectures
Post-training
Distributed Compute
Scaling Laws
Finetuning
Chatbots
In-Context Learning
Agents
RAG
Learning from Feedback (RLHF/DPO)
LoRA
Distillation
The LLM Stack
CS336
CS224N
CS329Z
RLTokenizer
Agent Frameworks
Multi Agent
Agent Memory
Proactive Agents
Agent Evals
…Agent Design

CS329Z: Engineering AI Agents
We are going to operate at the
highest level of the LLM stack, but
it is still important to understand a
bit about how they work…
CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
Learning Objectives
•Understand and explain the core design decisions that go into training and
inferencing modern Large Language Models (LLMs).
•Synthesize how these design decisions lead to limitations that impact the
way in which applications leverage LLMs.

CS329Z: Engineering AI Agents
Lecture Overview
•What is a Language Model?
•Language Model Architecture
•Training
•Inference
•LLMs for Agents

CS329Z: Engineering AI Agents
What is a Language Model?
Language Models? Architecture Training Inference LLMs for Agents

CS329Z: Engineering AI Agents
Probability of a
sequence of tokensEqualsProduct from the
ﬁrst to last token
of the probability of the current
token given the previous tokens

CS329Z: Engineering AI Agents
class was about agents .
TheP(                     ) = 0.0377
The
TheP(                     |                  ) = 0.0001class
TheP(                     |                  ,                 ) = 0.0344classwas
…
TheP(                     |                  ,                 ,                ,                ,                )    0.0252class. was about agents
0.0377
0.0001
0.0344
…
x=
1.2e-17*in practice we typically take the sum of the log of the probabilities instead for numerical stability.

CS329Z: Engineering AI Agents
This is a Language
Model

CS329Z: Engineering AI Agents
Generative vs. Discriminative
Models

CS329Z: Engineering AI Agents
Learn to Distinguish Classes Learn Distribution of Data
-Naive Bayes
-Diﬀusion models
-Logistic Regression
-SVM
E.g. E.g.
Image Credit: Akanksha Malhotra | medium.com

CS329Z: Engineering AI Agents
Knowledge CheckAre Language Models that model the probability of a token sequence as shown below
generative or discriminative?
This isn’t meant to be a trick question, but the notation here can make it tricky.

CS329Z: Engineering AI Agents
LMs are generative, which means
we can sample from them.

CS329Z: Engineering AI Agents
Language Model Sampling

CS329Z: Engineering AI Agents
class was aboutThe
to
as
the
a
two
“
time
three
getting
how

CS329Z: Engineering AI Agents
was about
to
as
the
a
two
“
time
three
getting
how
P(               |               ,               ,               ,               ) = 0.3171 The classto was about
P(               |               ,               ,               ,               ) = 0.0491 The classas was about
P(               |               ,               ,               ,               ) = 0.036 The classthe was about
P(               |               ,               ,               ,               ) = 0.033 The classa was about
P(               |               ,               ,               ,               ) = 0.0147 The classtwo was about
P(               |               ,               ,               ,               ) = 0.0124The classhow was about
P(               |               ,               ,               ,               ) = 0.0101The classgetting was about
P(               |               ,               ,               ,               ) = 0.01 The classthree was about
P(               |               ,               ,               ,               ) = 0.0091 The classtime was about
P(               |               ,               ,               ,               ) = 0.0081 The class“ was about

CS329Z: Engineering AI Agents
was about
to 0.3171
as 0.0491
the 0.036
a 0.033
two 0.0147
how 0.0124
getting 0.0101
three 0.01
time 0.0091
“ 0.0081

CS329Z: Engineering AI Agents
was about to
be
begin
go
start
get
graduate
end
take
enter
become
0.1501
0.0855
0.0627
0.0496
0.0390
0.0342
0.0313
0.0220
0.0192
0.0180
We don’t always have to pick the most
likely next token.  There are diﬀerent
sampling (decoding) strategies.
•Greedy
•Nucleus (top p)
•Top k
•…

CS329Z: Engineering AI Agents
class was aboutThe to begin .

CS329Z: Engineering AI Agents
Temperature
Image Credit: https://towardsdatascience.com/
decoding-the-temperature-parameter-in-llms/
Divide all the
probabilities by
some temperature T
and then renormalize
to sum to 1.

CS329Z: Engineering AI Agents
Beam Search
Image Credit: https://medium.com/@chawthirisan/
beam-search-navigating-possibilities-with-controlled-
exploration-dde901e9baa7

CS329Z: Engineering AI Agents
Considerations for Sampling
•Each Sampling Strategy has diﬀerent tradeoﬀs
•Temperature and Top-p/Top-k help with diversity
•The strategy you use may depend on your task
•Math/Code are more predictable (lower temperature)
•Creative Writing may beneﬁt from higher diversity
•Your strategy also depends on your budget (beam search has higher time and
memory complexity)

CS329Z: Engineering AI Agents
Further Reading
•Decoding Strategies in Large Language Models: https://huggingface.co/
blog/mlabonne/decoding-strategies
•Tokenizers: https://huggingface.co/learn/llm-course/en/chapter2/4
•Generative Models: https://deepgenerativemodels.github.io/notes/
introduction/

CS329Z: Engineering AI Agents
Language Model Architecture
Language Models? Architecture Training Inference LLMs for Agents

CS329Z: Engineering AI Agents
A brief history of Language Model Architectures
•N-gram Models (Pre 2010s)
•First Neural Language Model (2003)
•Recurrent Neural Network Language Models (2010)
•Long Short Term Memory (Invented 1997 & popularized for LMs 2014)

CS329Z: Engineering AI Agents
Transformers
Figure Credit: DeltaNet Explained (Part III) |
Songlin Yang

CS329Z: Engineering AI Agents
Transformers: Attention Is All You Need (2017)Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Lukasz Kaiser, Illia Polosukhin
Image Credit: Attention Is All You Need
Decoder
Encoder

CS329Z: Engineering AI Agents
Decoder-only Transformer
wasclass aboutThe

CS329Z: Engineering AI Agents
Decoder-only Transformer
wasclass aboutThe
… … … …
Embedding

CS329Z: Engineering AI Agents
Decoder-only Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
… +
Positional
Embedding

CS329Z: Engineering AI Agents
Decoder-only Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
… +
…
…
…
…

CS329Z: Engineering AI Agents
If you get lost here much of the rest of the lecture will be
very confusing!
Important!  Pay Close Attention Here!

CS329Z: Engineering AI Agents
wasclass aboutThe
… … … …… + … + … +
… … … …
… +
…
…
…
…
Attention
Layer

CS329Z: Engineering AI Agents
wasclass aboutThe
… … … …… + … + … +
… … … …
… +
…
…
…
…
Layer Norm( )
Attention
Layer

CS329Z: Engineering AI Agents
Attention
Layer
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
Matrix
Multiply to
obtain Q, K, V
activations
…
…
…
…

CS329Z: Engineering AI Agents
Attention
Layer
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
+ +
X
… +
…
…
…
…

CS329Z: Engineering AI Agents
Attention
Layer
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
+ +
X
… +
Causal
Attention
Mask
…
…
…
…

CS329Z: Engineering AI Agents
Attention
Layer
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
+ +
X
… +
)÷(
…
…
…
…

CS329Z: Engineering AI Agents
Attention
Layer
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
+ +
X
… +
)÷(
Softmax( )=
…
…
…
…

CS329Z: Engineering AI Agents
Attention
Layer
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
+ +
X
… +
)÷(
Softmax( )= X
…
…
…
…

CS329Z: Engineering AI Agents
)=
Attention
Layer
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
…
…
…
X
X÷
… +
Softmax(
Matrix
Multiply to
project back
to model
dimensions
…
…
…
…

CS329Z: Engineering AI Agents
)=
Attention
Layer
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
…
…
…
X
X÷
… +
Softmax(
+
Residual
Connection
…
…
…
…

CS329Z: Engineering AI Agents
)=
Attention
Layer
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
…
…
…
X
X÷
… +
Softmax(
+
Multi-Head
Attention
Layer
…
…
…
…

CS329Z: Engineering AI Agents
)=
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
+ +
X
X÷
… +
Softmax(
Multi-Head
Attention
Layer
1. Multiple
Weight
Matrices
…
…
…
…

CS329Z: Engineering AI Agents
Multi-Head
Attention
Layer
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
+ +
X
X÷dk)=
… +
WQWQ WKWK WVWV
++ ++ ++
÷dk)=Softmax( ÷.
)=
1. Multiple
Weight
Matrices
…
…
…
…

CS329Z: Engineering AI Agents
Multi-Head
Attention
Layer
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
+ +
X
X÷dk)=
… +
WQWQ WKWK WVWV
++ ++ ++
÷dk)=Softmax( ÷.
)=
1. Multiple
Weight
Matrices
2. Concatenate
Attention
Outputs
…
…
…
…

CS329Z: Engineering AI Agents
Multi-Head
Attention
Layer
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
…
…
…
X
X÷dk)=
… +
WQWQ WKWK WVWV
++ ++ ++
÷dk)=Softmax( ÷.
+
)=
1. Multiple
Weight
Matrices
2. Concatenate
Attention
Outputs
3. Bigger
Projection Matrix
…
…
…
…

CS329Z: Engineering AI Agents
Multi-Head
Attention
Layer
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
…
…
…
X
X÷dk)=
… +
WQWQ WKWK WVWV
++ ++ ++
÷dk)=Softmax( ÷.
+
)=
…
…
…
…

CS329Z: Engineering AI Agents
Decoder-only
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
…
…
…
…
…
…
…
…

CS329Z: Engineering AI Agents
Decoder-only
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
Multi-head, Causal
Self-Attention Layer
…
…
…
…
…
…
…
…

CS329Z: Engineering AI Agents
Decoder-only
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
Multi-head, Causal
Self-Attention Layer
…
…
…
…
Layer Norm( )
…
…
…
…

CS329Z: Engineering AI Agents
Decoder-only
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
Multi-head, Causal
Self-Attention Layer
…
…
…
…
Layer Norm( )
+
…
…
…
…

CS329Z: Engineering AI Agents
Decoder-only
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
Multi-head, Causal
Self-Attention Layer
…
…
…
…
Layer Norm( )
+
Feed Forward
…
…
…
…
…
…
…
…

CS329Z: Engineering AI Agents
Decoder-only
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
Multi-head, Causal
Self-Attention Layer
…
…
…
…
Layer Norm( )
+
Feed Forward
…
…
…
…
+
…
…
…
…

CS329Z: Engineering AI Agents
…
…
…
…
Decoder-only
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
…
…
…
…

CS329Z: Engineering AI Agents
Decoder-only
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
Transformer
Block
x N
…
…
…
…
…
…
…
…

CS329Z: Engineering AI Agents
Decoder-only
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
Transformer
Block
x N
…
…
…
…
Layer Norm( )
LM Head
…
…
…
…

CS329Z: Engineering AI Agents
Decoder-only
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
Transformer
Block
x N
…
…
…
…
Layer Norm( )
LM Head
…
…
…
…
…
…
…
…

CS329Z: Engineering AI Agents
Decoder-only
Transformer
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
Transformer
Block
x N
…
…
…
…
Layer Norm( )
LM Head
…
…
…
…
Softmax( )
…
…
…
…

CS329Z: Engineering AI Agents
wasclass aboutThe
… … … …… + … + … +
… … … …
Layer Norm( )
… +
Transformer
Block
x N
…
…
…
…
Layer Norm( )
LM Head
…
…
…
…
Softmax( )
…Softmax( )…Softmax( ) …Softmax( )…Softmax( )
…
…
…
…

CS329Z: Engineering AI Agents
Attention vs Recurrence
Table Credit: Attention Is All You Need
O(1) Sequential Operations is a huge deal for parallel training on GPUs!
O(n²) Sequence length means long context becomes expensive.

CS329Z: Engineering AI Agents
Transformers were better and cheaper
Table Credit: Attention Is All You Need

CS329Z: Engineering AI Agents
Linear Attention
Figure Credit: DeltaNet Explained (Part III) |
Songlin Yang

CS329Z: Engineering AI Agents
)=
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
X
X÷
… +
Softmax(
+
…
Attention
Layer
Linear
Attention

CS329Z: Engineering AI Agents
)=
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
X
X÷
… +
Softmax(
+
…
Linear
Attention

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
X
X
… +
+
…
Linear
Attention
“Drop Softmax”

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
X
X
… +
+
…
Linear
Attention
“Drop Softmax”
Everything here is
now linear!
We can change the
associativity.
Let’s Multiply K and
V instead.

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
…
Linear
Attention

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
…
Linear
Attention
X
S1

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
…
Linear
Attention
X
S1
X

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
…
Linear
Attention
X
S1
X
…+
WO
…
+

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
…
Linear
Attention
Update
Rule X
S1
X
…+
WO
…
+

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
Linear
Attention
Update
Rule X
S1
X
…+
WO
+
Clear
Unimportant
Memory

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
Linear
Attention
Update
Rule X
S1
X
…+
WO
+
Save the state

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
Linear
Attention
Update
Rule X
X
…+
WO
+
S1
classThe
…… +
…
…

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
Linear
Attention
Update
Rule X
X
…+
WO
+
S1
classThe
…… +
…
…

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
Linear
Attention
Update
Rule X
X
…+
WO
+
S1
classThe
…… +
…
…

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
Linear
Attention
Update
Rule X
X
…+
WO
++
S1
classThe
…… +
…
…
S2
+

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
Linear
Attention
Update
Rule X
X
…+
WO
++
S1
classThe
…… +
…
…
S2
+
…

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
Linear
Attention
Update
Rule X
X
…+
WO
+
Clear
Unimportant
Memory
S2
class
…… +
…

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
Linear
Attention
Update
Rule X
X
…+
WO
++
S2
classThe
…… +
…
S3
+
…
was
…… +
…
…

CS329Z: Engineering AI Agents
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
+ +
… +
Linear
Attention
Update
Rule X
X
…+
WO
++
S3
classThe
…… +
…
S4
+
…
was
…… +
…
…
about
…… +
…

CS329Z: Engineering AI Agents
Linear Attention is way faster and has a better memory footprint
Figure Credit: Transformers are RNNs Fast
Autoregressive Transformers with Linear Attention

CS329Z: Engineering AI Agents
However… it struggles more with longer context
Figure Credit: RULER: What’s the Real Context
Size of Your Long-Context Language Models?

CS329Z: Engineering AI Agents
A Note about Context Length
Nothing the Transformer or Linear Attention enforced a strict context length…
except the way the model processes positional embeddings.
In practice we need the model to learn to use the positional embeddings so we are
limited to the context length that we trained the model with.

CS329Z: Engineering AI Agents
Bringing it together
Figure Credit: DeltaNet Explained (Part III) |
Songlin Yang

CS329Z: Engineering AI Agents
Full Softmax Attention vs Linear Attention
Full Softmax Attention Linear Attention
- O(n²) in context length - O(n) in context length
-All tokens can refer back to all
prior tokens
-Helps long context
-New tokens interact with a
compressed state representation
-Harder for long context
- KV Cache (memory) grows O(n) - State representation uses
constant memory

CS329Z: Engineering AI Agents
In practice people mix global and linear attention
Figure Credit: DeltaNet Explained (Part III) |
Songlin Yang

CS329Z: Engineering AI Agents
In practice people mix global and linear attention
Figure Credit: DeltaNet Explained (Part III) |
Songlin Yang

CS329Z: Engineering AI Agents
Kimi K3
Figure Credit:  Kimi K3: Open Frontier
Intelligence | arxiv 2607.24653
Feed Forward
Feed Forward
Multi-Head
(Latent) Attention
Linear Attention

CS329Z: Engineering AI Agents
Why does all of this matter for agents?
•Agents can deal with extremely long contexts
•Inference eﬃciency is a design consideration in building agentic systems
•Knowing the underlying model architectures can help you select the right
model for your agentic application
•Developing the harness and scaﬀolding around your particular model’s
strengths and weaknesses will make you a better agent engineer!

CS329Z: Engineering AI Agents
LLM Training
Language Models? Architecture Training Inference LLMs for Agents

CS329Z: Engineering AI Agents
Deﬁning the Loss

CS329Z: Engineering AI Agents
The class was about how
agents work, and how to
build AI systems that use
tools, retrieve information,
and carry out tasks across
multiple steps…
Training Data (Example)
Engineering

CS329Z: Engineering AI Agents
class was aboutThe
to
as
the
a
two
“
time
three
getting
how

CS329Z: Engineering AI Agents
about
to
as
the
a
two
“
time
three
getting
how
0.3171
0.0491
0.036
0.033
0.0147
0.0124
0.0101
0.01
0.0091
0.0081
The class was about
how agents work…

CS329Z: Engineering AI Agents
about
to
as
the
a
two
“
time
three
getting
how
0.3171
0.0491
0.036
0.033
0.0147
0.0124
0.0101
0.01
0.0091
0.0081
The class was about
how agents work…

CS329Z: Engineering AI Agents
about
how 0.0124
The class was about
how agents work…

CS329Z: Engineering AI Agents
about
how 0.0124
The class was about
how agents work…
Loss = - log(0.0124) =1.907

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

CS329Z: Engineering AI Agents
Pretraining

CS329Z: Engineering AI Agents
Data
HTML
Text
Extraction
 Deduplication
Lang ID
Final Training
Data
Rule-Based
Filters
Quality
Filters

CS329Z: Engineering AI Agents
Data
Image Credit: DataComp-LM: In Search of the
Next Generation of Training Sets for Language
Models. arXiv:2406.11794.

CS329Z: Engineering AI Agents
Data
Image Credit: Nemotron-CC-Math: A 133 Billion-
Token-Scale High Quality Math Pretraining
Dataset. arXiv:2508.15096

CS329Z: Engineering AI Agents
AnimeSuki Forum (
-   Suggestions (
-   -   trying something new (
tedybearsoka 2013-06-27 00:21
trying something new
anybody know of a hacking anime. ide like it to involve a person who is a legendary hacker or
something like that.the only other thing is can the anime be dubbed (well actually ide prefer it to be
dubbed) :)
SeijiSensei 2013-06-27 08:07
Watch the movie Summer Wars. It's been dubbed by Funimation.
All the kids in the extraordinary Dennou Coil are hackers of varying skills. It's only subtitled, though.
Shirow Masamune's Real Drive also has hacking, but it's presented in an very unconventional way.
Also subtitled.
Of course, there's always the .hack series based on the video game franchise. It was dubbed by
It's 7 a.m. at the Culinary Institute of America at Greystone. Chef John Diﬁlippo is in front of his
baking and pastry class, explaining the diﬀerence between a pie and a tart. “This is not a pie, it’s a
tart,” he tells the students, who are surprisingly alert and maybe even a little hyper for so early in the
morning. They lean forward in their seats. “A tart is more reﬁned than a pie, while a pie is more rustic,”
he tells them. RECIPE: Pear ...
Register to view this Article
Why Register for FREE?
Already registered? here.
Next: , Previous: DTIME, Up: Intrinsic Procedures
8.48 EOSHIFT — End-oﬀ shift function
EOSHIFT(ARRAY , SHIFT[,BOUNDARY , DIM]) performs an end-oﬀ shift on elements of ARRAY along
the dimension of DIM. If DIM is omitted it is taken to be 1. DIM is a scaler of type INTEGER in the
range of 1 /leq DIM /leq n) where n is the rank of ARRAY . If the rank of ARRAY is one, then all
elements of ARRAY are shifted by SHIFT places. If rank is greater than one, then all complete rank
one sections of ARRAY along the given dimension are shifted. Elements shifted out one end of each
rank one section are dropped. If BOUNDARY is present then the corresponding value of from
BOUNDARY is copied back in the other end. If BOUNDARY is not present then the following are
copied in depending on the type of ARRAY .
Array Type Boundary Value
Numeric 0 of the type and kind of ARRAY .
Logical .FALSE..
Character(len) len blanks.
Data
Engineering
Examples of Data from DCLM

CS329Z: Engineering AI Agents
Data
Image Credit: The Pile: An 800GB Dataset of Diverse
Text for Language Modeling. arXiv: 2101.00027

CS329Z: Engineering AI Agents
Data Mixing
Image Credit: Olmix: A Framework for Data
MixingThroughout LM Development | arxiv 2602.12237

CS329Z: Engineering AI Agents
Midtraining
Engineering

CS329Z: Engineering AI AgentsEngineering
Change your data mix to be focused more
on your target domains (math, code, etc)
Image Credit: Curating 25 Trillion Tokens for LLM
Pretraining | https://openathena.ai

CS329Z: Engineering AI AgentsEngineering Image Credit: The Finetuner's Fallacy: When to
Pretrain with Your Finetuning Data.  arxiv 2603.16177
Mixing in more of your target domain data
into “pretraining” tends to help

CS329Z: Engineering AI AgentsEngineering
 Image Credit: Midtraining Bridges Pretraining and
Posttraining Distributions.  arxiv 2510.14865

CS329Z: Engineering AI Agents
Posttraining

CS329Z: Engineering AI Agents
Instruction Finetuning
Image Credit: Scaling Instruction-Finetuned
Language Models.  arxiv 2210.11416

CS329Z: Engineering AI Agents
Learning from Human Preferences
Image Credit: Training language models to follow
instructions with human feedback.  arxiv 2203.02155

CS329Z: Engineering AI Agents
Problems with Human Feedback
Slide inspiration: CS329X
•Human annotators can be unreliable
•Everyone has diﬀerent preferences
•Leads to bad incentives for model optimization (sycophancy,
authoritativeness)
•The data itself can be sourced unethically

CS329Z: Engineering AI Agents
Reinforcement Learning with Veriﬁable
Rewards (RLVR)
•Make the reward veriﬁable
•Great for math and code!
•Need to be careful about the veriﬁer
design
Veriﬁable Rewards
-Unit Tests
-Lean Proof
-Exact Match
-System state
-…
Image Credit: DeepSeekMath: Pushing the Limits of Mathematical
Reasoning in Open Language Models | arxiv 2402.03300

CS329Z: Engineering AI Agents
Agent-Speciﬁc Training (E.g. SWE-Smith)
Image Credit: SWE-smith: Scaling Data for Software
Engineering Agents | arxiv 2504.21798

CS329Z: Engineering AI Agents
SWE-Smith
Image Credit: SWE-smith: Scaling Data for Software
Engineering Agents | arxiv 2504.21798

CS329Z: Engineering AI Agents
LLM Inference
Language Models? Architecture Training Inference LLMs for Agents

CS329Z: Engineering AI Agents
Preﬁll and Decode

CS329Z: Engineering AI Agents
GPUs
Image Credit: https://developer.nvidia.com/blog/cuda-
refresher-reviewing-the-origins-of-gpu-computing/

CS329Z: Engineering AI Agents
Rooﬂine Performance Model
Image Credit: https://docs.nersc.gov/tools/
performance/rooﬂine/

CS329Z: Engineering AI Agents
Preﬁll and Decode
Image Credit: https://huggingface.co/blog/tngtech/llm-
performance-preﬁll-decode-concurrent-requests

CS329Z: Engineering AI Agents
)=
Preﬁll
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
…
…
…
X
X÷
… +
Softmax(
+
…
…
…
…

CS329Z: Engineering AI Agents
)=
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
X
X÷
… +
Softmax(
+
…
Decode

CS329Z: Engineering AI Agents
)=
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
X
X÷
… +
Softmax(
+
Clear
Unimportant
Memory
Decode

CS329Z: Engineering AI Agents
)=
classThe
… …
+
… +
… …
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
X
X÷
… +
Softmax(
+
…
Decode

CS329Z: Engineering AI Agents
)=
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
X
X÷
… +
Softmax(
+
Clear
Unimportant
Memory
class
…… +
…
Decode

CS329Z: Engineering AI Agents
)=
wasclassThe
… … …
+
… + … +
… … …
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO…
X
X÷
… +
Softmax(
+
…
Decode

CS329Z: Engineering AI Agents
)=
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
X
X÷
… +
Softmax(
+
Clear
Unimportant
Memory
class
…… +
…
was
…… +
…
Decode

CS329Z: Engineering AI Agents
)=
wasclass aboutThe
… … … …
+
… + … + … +
… … … …
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
…
X
X÷
… +
Softmax(
+
…
Decode

CS329Z: Engineering AI Agents
)=
The
…
+
…
Layer Norm( )
WQ WK WV
Q VKT
… +
+ +
WO
X
X÷
… +
Softmax(
+
Clear
Unimportant
Memory
wasclass aboutThe
… … …… + … + … +
… … …
Decode

CS329Z: Engineering AI Agents
wasclass aboutThe
… … … …… + … + … +
… … … …
… +
KT
V KV Cache

CS329Z: Engineering AI Agents
Rooﬂine Performance Model
Image Credit: https://docs.nersc.gov/tools/
performance/rooﬂine/
PreﬁllDecode

CS329Z: Engineering AI Agents
Metrics
Image Credit: https://docs.nersc.gov/tools/
performance/rooﬂine/

CS329Z: Engineering AI Agents
Speculative Decoding
Image Inspiration: Speed Up LLM Inference with
Speculative Decoding | medium.com
aupon timeOnce
Draft
Model
Draft
Model
Draft
Model
Draft
Model
timea thereupon
aupon timeOnce
timea thereupon
Target Model

CS329Z: Engineering AI Agents
Speculative Decoding
Image Credit: Accelerating Large Language Model
Decoding with Speculative Sampling | arxiv 2302.01318
Some domains are more
predictable than others

CS329Z: Engineering AI Agents
Inference Time Scaling (Test Time Scaling)

CS329Z: Engineering AI Agents
Chain of Thought
Image Credit: Chain-of-Thought Prompting Elicits
Reasoning in Large Language Models | arxiv 2201.11903

CS329Z: Engineering AI Agents
Reasoning LLM
A jacket costs $80. The store raises
its price by 25%, then offers a 25%
discount on the new price.
What is the ﬁnal price?
After the 25% increase, the jacket
costs:
$80 × 1.25 = $100.
The 25% discount applies to that
new price:
$100 × 0.75 = $75.
Traditional LLM
Image Inspiration: https://magazine.sebastianraschka.com/p/
controlling-reasoning-eﬀort-in-llms
Query
Adding 25% and subtracting 25% appears to
produce no change, suggesting a ﬁnal price of
$80.

Wait… That cancellation would require both
percentages to use the same base amount. Here,
the discount applies to the increased price.

So the increase is 25% of $80, or $20, bringing
the price to $100.  Then the discount is 25% of
$100, or $25, bringing the price to $75.

Let me check that.  $80 + $20 − $25 = $75. Okay.

The jacket’s ﬁnal price is $75, which is $5 less
than its original price.
Reasoning LLM

CS329Z: Engineering AI Agents
Reasoning LLM
Image Credit: https://magazine.sebastianraschka.com/p/
controlling-reasoning-eﬀort-in-llms

CS329Z: Engineering AI Agents Image Credit: https://openai.com/index/introducing-
gpt-6-sol-and-luna/
Medium
Max
Low

CS329Z: Engineering AI Agents
Setting the Reasoning Level (GPT-OSS)
System Prompt
Reasoning: low
System Prompt
Reasoning: medium
System Prompt
Reasoning: high
User Prompt
Solve this math problem...

CS329Z: Engineering AI Agents
Some ways it is done:
Inkling (Thinking Machines)
Set Lambda higher for low eﬀort
Set Lambda lower for high eﬀort
Kimi K3 (Moonshot)
Reward = 1 for correct, 0 for wrong,
-1 for wrong and exceeds budget
Student
General Task
Teacher (High)
General Task
Teacher (Med)
General Task
Teacher (Low)
General Agent
Teacher (High)
General Agent
Teacher (Med)
General Agent
Teacher (Low)
Coding Agent
Teacher (High)
Coding Agent
Teacher (Med)
Coding Agent
Teacher (Low)
Multi Teacher Distillation

CS329Z: Engineering AI Agents
Scaling with Repeated Sampling
Image Credit: Large Language Monkeys: Scaling Inference
Compute with Repeated Sampling | arxiv 2407.21787

CS329Z: Engineering AI Agents
Scaling with Repeated Sampling
Image Credit: Large Language Monkeys: Scaling Inference
Compute with Repeated Sampling | arxiv 2407.21787

CS329Z: Engineering AI Agents
What if you don’t have a veriﬁer?  Self-Consistency
Image Credit: Self-Consistency Improves Chain of Thought
Reasoning in Language Models | arxiv 2203.11171

CS329Z: Engineering AI Agents
What if you don’t have a veriﬁer?  Self-Consistency
Image Credit: Self-Consistency Improves Chain of Thought
Reasoning in Language Models | arxiv 2203.11171

CS329Z: Engineering AI Agents
LLMs for Agents
Language Models? Architecture Training Inference LLMs for Agents

CS329Z: Engineering AI Agents

CS329Z: Engineering AI Agents
Structured I/O

CS329Z: Engineering AI Agents
Motivating Structured I/O
Image Credit: https://bair.berkeley.edu/blog/2024/02/18/
compound-ai-systems/
Require a shared contract of how these system components will communicate.

CS329Z: Engineering AI Agents
Constrained Decoding
Force the language model to output to a particular structure
Image Credit: SGLang: Eﬃcient Execution of Structured
Language Model Programs | arxiv 2312.07104

CS329Z: Engineering AI Agents
Constrained Decoding
Force the language model to output to a particular structure
Image Credit: SGLang: Eﬃcient Execution of Structured
Language Model Programs | arxiv 2312.07104
SGLang has Finite State Machines for decoding (among other optimizations)

CS329Z: Engineering AI Agents
DSPy Signatures
Image Credit: https://dspy.ai/current/

CS329Z: Engineering AI Agents
DSPy Signatures: Peek insideSystem Prompt
User Prompt
[[ ## message ## ]]
I'm Sarah(sarah@acme.co). Meet Thursday?
Respond with the corresponding output ﬁelds, starting with the ﬁeld `[[ ## name ## ]]`, then `[[ ## email ## ]]` (must be formatted as a valid Python Union[str,
NoneType]), then `[[ ## intent ## ]]` (must be formatted as a valid Python Literal['meeting', 'intro', 'follow-up']), and then ending with the marker for `[[ ##
completed ## ]]`.
Your input ﬁelds are:
1. `message` (str):
Your output ﬁelds are:
1. `name` (str):
2. `email` (Union[str, NoneType]):
3. `intent` (Literal['meeting', 'intro', 'follow-up']):
All interactions will be structured in the following way, with the appropriate values ﬁlled in.
[[ ## message ## ]]
{message}
[[ ## name ## ]]
{name}
[[ ## email ## ]]
{email}        # note: the value you produce must adhere to the JSON schema: {"anyOf": [{"type": "string"}, {"type": "null"}]}
[[ ## intent ## ]]
{intent}        # note: the value you produce must exactly match (no extra characters) one of: meeting; intro; follow-up
[[ ## completed ## ]]
In adhering to this structure, your objective is:
        Extract contact info.

CS329Z: Engineering AI Agents
Constrain the Model: ClassiﬁersTrain a small head on top of embeddings to map to class labels
Image Credit: https://jalammar.github.io/a-visual-guide-to-
using-bert-for-the-ﬁrst-time/

CS329Z: Engineering AI Agents
Constrain the Model: System One Models
Popular term right now, but roughly classiﬁers with adaptable options (for “decisions”)
Image Credit: https://contrastive-lm.notion.site/

CS329Z: Engineering AI Agents
Example: Tool Calling
Image Credit: Toolformer: Language Models Can
Teach Themselves to Use Tools | arxiv 2302.04761

CS329Z: Engineering AI Agents
Context Engineering

CS329Z: Engineering AI Agents Image Credit: https://www.anthropic.com/engineering/
eﬀective-context-engineering-for-ai-agents

CS329Z: Engineering AI Agents
What goes in the context of an agent?
•System Prompt
•Message History
•Memories
•Tool Call Results
•Attached Files

CS329Z: Engineering AI Agents
Why not just put everything?  Context Rot
Image Credit: OOLONG: Evaluating Long Context
Reasoning and Aggregation Capabilities | arxiv 2511.02817

CS329Z: Engineering AI Agents
Why not just put everything?  Context Rot
Image Credit: OOLONG: Evaluating Long Context
Reasoning and Aggregation Capabilities | arxiv 2511.02817

CS329Z: Engineering AI Agents
There is no one way to build the context,
this will be something you experiment with
in HW1.
Instead we will provide some practical tips
and considerations.
Image Credit: OOLONG: Evaluating Long Context
Reasoning and Aggregation Capabilities | arxiv 2511.02817

CS329Z: Engineering AI Agents
Avoid bloat
Image Credit: https://arena.ai/blog/coding-agents-harness-tax
Sometimes a few tools are all you need.  Pi has just read, write, edit, and bash.

CS329Z: Engineering AI Agents
Avoid bloat
Image Credit: https://developer.nvidia.com/blog/build-a-rag-
agent-with-nvidia-nemotron/
Use retrieval to recover the most relevant memories or ﬁles
More on this in the next lecture!

CS329Z: Engineering AI Agents
wasclass aboutThe
… … … …… + … + … +
… … … …
… +
KT
V
Add sequentially
Avoid invalidating the KV Cache

CS329Z: Engineering AI Agents
wasclassThe
… … …… + … +
… … …
… +
KT
V KV Cache
Add sequentially
Avoid invalidating the KV Cache
Actually
…
…
… +
All of these position embeddings just changed.
Invalidated

CS329Z: Engineering AI Agents
Evaluate context choices empirically
You can setup benchmarks/evals and test your changes
Image Credit: Toolformer: Language Models Can Teach
Themselves to Use Tools | arxiv 2302.04761

CS329Z: Engineering AI Agents
Compaction
•By the time you reach compaction the context has grown extremely long.
•The new decision is what to keep in the new context.
•Keep too much and you will have to compact again soon.
•Drop too much and you can lose critical context needed to complete the task.
Image Credit: https://www.threads.com/@therundownai

CS329Z: Engineering AI Agents
 Image Credit: Recursive Language Models | arxiv 2512.24601
Diﬀerent Philosophy:
Recursive LMs
(RLMs)

CS329Z: Engineering AI Agents Image Credit: https://alexzhang13.github.io/blog/2025/rlm/
Recursive LMs (RLMs)

CS329Z: Engineering AI Agents
Summary
Language Models? Architecture Training Inference LLMs for Agents

CS329Z: Engineering AI Agents
•What are Language Models?
•Language Model Architecture (Transformers, Linear Attention)
•Language Model Training (Pretraining, Midtraining, Posttraining, Agent
Training)
•Language Model Inference (Preﬁll/Decode, Inference Time Scaling)
•LLMs for Agents (Structured I/O, Context Engineering)
Summary

CS329Z: Engineering AI Agents
See you on Wednesday for RAG!
