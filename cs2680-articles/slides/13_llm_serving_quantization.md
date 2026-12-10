---
title: "Efficient LLM serving: quantization"
source: https://cs2680.seas.harvard.edu/slides/13_llm_serving_quantization.pdf
date: 2026-11-30
pages: 64
crawled: 2026-12-10
---

# Efficient LLM serving: quantization

> PDF 讲义文本抽取：[13_llm_serving_quantization.pdf](https://cs2680.seas.harvard.edu/slides/13_llm_serving_quantization.pdf) · Harvard CS2680

Modern AI Systems: Agents
and System Optimizations
Juncheng Yang
Model Quantization for LLM Serving

2Harvard MaDSys   ·   course.agentic-system.org
Logistics
Poster sessions this Wednesday and next Monday
Leave enough time for printing and pickup
Bonus
how-I-used-claude-code.cs2680.com feedback
past due: send us an email, reduced bonus, 0.1-0.5 point

3Harvard MaDSys   ·   course.agentic-system.org
Will I be able to get an A? / Will I pass?
Not including A5 (and associated bonus) and project

4Harvard MaDSys   ·   course.agentic-system.org
Plan for today
Number format
Model quantization
post-training quantization
quantization-aware training and low-precision training
KV-cache quantization
Quantization in the real-world deployment
GGUF and llama.cpp

5Harvard MaDSys   ·   course.agentic-system.org
Why quantize?

6Harvard MaDSys   ·   course.agentic-system.org
4-bit weights fit a 70B model on one GPU
Weight memory, Llama-3-70B
FP32 32
BF16 / FP16 16
FP8 / INT8 8
FP6 6
FP4 4
INT3 3
INT2 2
bits/weight 48 GB 140 GB GB
280
140
70
52.5
35.0
26.3
17.5

7Harvard MaDSys   ·   course.agentic-system.org
Fewer bits per weight speed up decoding
Decode ceiling at batch 1, Llama-3-70B on 4.8 TB/s of HBM, tokens/s
BF16 ~34 tok/s
FP8 ~69 tok/s
INT4 ~137 tok/s
Decode is memory-bound: at small batch the GPU waits on HBM, not on math

8Harvard MaDSys   ·   course.agentic-system.org
Lower precision unlocks more compute
H200 peak dense TFLOPS B200 peak dense TFLOPS
67
989
1,979
FP32
BF16
FP8
FP4
75
2,250
4,500
9,000
FP32
BF16
FP8
FP4not supported

9Harvard MaDSys   ·   course.agentic-system.org
Number Formats

10Harvard MaDSys   ·   course.agentic-system.org
b bits give 2b even steps
Format Bits Signed range Unsigned rangePrimary use
INT64 64 Ѯ͘ϟ͑×͐͏υόϙϣϙ͘ϟ͑×͐͏υό ͏ϙϣϙ͐ϟ͗×͐͏υύindices, offsets
INT32 32 Ѯ͑ϟ͐×͐͏ύϙϣϙ͑ϟ͐×͐͏ύ ͏ϙϣϙ͓ϟ͒×͐͏ύINT8 matmul accumulator
INT16 16 Ѯ͒͑Ϡ͖͕͗ϙϣϙ͒͑Ϡ͖͕͖ ͏ϙϣϙ͕͔Ϡ͔͔͒INT8 × INT8 products
INT8 8 Ѯ͐͑͗ϙϣϙ͖͐͑ ͏ϙϣϙ͔͔͑weights + activations
INT4 4 Ѯ͗ϙϣϙ͖ ͏ϙϣϙ͔͐weights only
Two's complement, INT8
Ѯ͑7
1
26
1
25
1
24
1
23
1
22
0
21
1
20
1
ĺŕϙæĖťϙèÍŘŘĖôŜϙſôĖČēťϙѮ͑æѮ͐
ѱϙѮ͐͑͗ϙѭϙ͕͓ϙѭϙ͒͑ϙѭϙ͕͐ϙѭϙ͗ϙѭϙ͑ϙѭϙ͐ ѱϙѮ͔

11Harvard MaDSys   ·   course.agentic-system.org
Floats split bits into exponent and mantissa
Sign
1 bit
Sign
ѭϙĺŘϙѮ
Exponent
E bits
Range
sets the power of 2
Mantissa
M bits
Precision
fraction bits after an implied leading 1
value = ϼѮ͐ϽS  ×  2–ϙѮϙæĖÍŜ  ×  1.M
Example: FP8 E4M3, bias 7
01001010 = +1.25 × 2͘ϙѮϙ͖ = 5.0

12Harvard MaDSys   ·   course.agentic-system.org
Formats split bits between range and precision
Format BitsS / E / M Bit layout Max magnitudePrimary use
FP32 321 / 8 / 23 ~3.4×͐͏χόreference, accumulation
FP16 161 / 5 / 10 65,504fine precision, narrow range
BF16 161 / 8 / 7 ~3.4×͐͏χόdefault 16-bit
FP8 E4M3 81 / 4 / 3 ±448weights, activations
FP8 E5M2 81 / 5 / 2 ±57,344gradients (range)
HiF8 81 / tapered ±32,768Huawei Ascend: train + infer
Deep learning needs range more than precision

13Harvard MaDSys   ·   course.agentic-system.org
HiF8: range and precision shift per value
Exponent Sign / Dot / Exponent / Mantissa Example value
20 0 0 0 0 1 1 0 0 1.5 × 20 = 1.5
2±1 0 0 0 1 0 1 0 0 1.5 × 21 = 3
2±͑ϣ͒ 1 0 1 0 0 1 0 0 Ѯ͐ϟ͔ϙ× 22 ѱϙѮ͕
2±͓ϣ͖ 0 1 0 1 0 0 1 0 1.5 × 2Ѯ͓ Ѹϙ͏ϟ͏͓͘
2±͗ϣ͔͐ 0 1 1 0 0 0 0 1 1.5 × 28 = 384
2Ѯ͑͑ϣѮ͕͐ 0 0 0 0 0 0 1 1 ←ϙѱϙ͒ϙҌϙ͑͒Ѯ͑͒ = 2Ѯ͑͏
How to decode: dot sets exponent width D; exponent is sign + magnitude, leading 1 implied
Ascend HiFloat8 Format for Deep Learning
0ĺťϙҌϙ0
͏͏͏͐ϙҌϙ0
͏͏͐ϙҌϙ1
͏͐ϙҌϙ2
͐͏ϙҌϙ3
͐͐ϙҌϙ4
͏͏͏͏ϙҌϙsub
Reading the dot: it is a prefix code, so read bits after the sign until one matches

14Harvard MaDSys   ·   course.agentic-system.org
Decoding one HiF8 byte
0
Sign
1 0
Dot
1 0 0
Exponent
1 0
Mantissa
Why hide the 1?
Normal values always start 1.xxx, and
each exponent range starts with
binary 1, so neither 1 is stored.
0 Sign 0 ҌϙŕĺŜĖťĖŽô
10 Dot 10 Ҍϙ:ϙѱϙ͒ϡϙťēŘôôϙôƄŕĺĲôĲťϙæĖťŜϠϙ͔ϙѮϙ͒ϙѱϙ͑ϙıÍĲťĖŜŜÍϙæĖťŜ
100 Exponent 100 ҌϙŜĖČĲϙ͐ϙѱϙĲôČÍťĖŽôϢϙēĖîîôĲϙ͐ϙѭϙ͏͏ϙѱϙ͐͏͏2 ѱϙ͓ϠϙŜĺϙaϙѱϙѮ͓
10 Mantissa 10 ҌϙēĖîîôĲϙ͐ϙѭϙϟ͐͏ϙѱϙ͐ϟ͐͏2 = 1.5
Value: +1.5 × 2Ѯ͓ = 0.09375
Ascend HiFloat8 Format for Deep Learning

15Harvard MaDSys   ·   course.agentic-system.org
Block scales confine outliers
FP4 has 15 values: 0, ±0.5, ±1, ±1.5, ±2, ±3, ±4, ±6
–ÍèēϙèôīīϙŜēĺſŜϙˏϙϨϙŗϡϙˏϙѸϙıÍƄϙиƄиϙϯϙ͕ϠϙÍĲîϙŗϙĖŜϙťēôϙ’͓ϙŽÍīŪôϙĲôÍŘôŜťϙƄϙϯϙˏ
4īĺèħϙ͐ϙϨϙˏϙѱϙ͏ϟ͔͐͑ 4īĺèħϙ͑ϙϨϙˏϙѱϙ͓
Original x 0.3 Ѯ͏ϟ͕ 0.7 0.4 1.2 Ѯ͓͑ 0.5 2.0
®ēĺīôϙťôĲŜĺŘϙϨϙˏϙѱϙ͓͑ϙϯϙ͕ϙѱϙ͓
One scale per tensor
5 values round to 0 0 0 0 0 2 Ѯ͓͑ 0 2
One scale per block
1 value rounds to 0 0.25 Ѯ͏ϟ͔ 0.750.375 2 Ѯ͓͑ 0 2
Block scales: an outlier only coarsens its own block, so zeros drop from 5 to 1
Microscaling Data Formats for Deep Learning

16Harvard MaDSys   ·   course.agentic-system.org
MX and NVFP4 share one scale per block
Format BitsS / E / MBit layoutMax magnitudePrimary use
MXFP8 8.251 / 4 / 3 ±448 × scaleOCP MX: FP8 elements
MXFP4 4.251 / 2 / 1 ±6 × scaleOCP MX: 32-element E8M0 scale
NVFP4 4.51 / 2 / 1 ±6 × scaleBlackwell: 16-element E4M3 scale
MXFP4/8E8M0
32 elements share one 8-bit scale: 4 + 8/32 = 4.25 bits (MXFP8: 8.25)
NVFP4 E4M3
16 FP4 elements share one 8-bit scale: 4 + 8/16 = 4.5 bits

17Harvard MaDSys   ·   course.agentic-system.org
Formats differ in how they space values
Integers
ĲĖċĺŘıϙČŘĖîϙƄϙѸϙˏϨϼŗϙѮϙƏϽϡϙ
cheap integer math, but
ÍèèŪŘÍèƅϙîôŕôĲîŜϙĺĲϙˏ
Floating point
FP8 and HiF8 trade
mantissa for exponent
Block scales
MXFP4 shares one scale
per 32 values, NVFP4 per
16; DeepSeek-V3 uses
128-wide tiles
Same gap everywhere Gap grows with magnitude One scale per block
ˏ
Ѯ͓ˏ 0 ͓ˏ 0 1 2 4
ŜèÍīôϙˏ1
qqqq
ŜèÍīôϙˏ2
qqqq

18Harvard MaDSys   ·   course.agentic-system.org
Notations
W4A16 4-bit weights, 16-bit activations
W4A8KV4 8-bit activations and a 4-bit KV
cache
g128 one scale per group of 128
weights
bpw bits per weight, including scale
overhead
Question: how many bpw does W4A16 g128 with an FP16 scale per group cost?
Activations
×
Weights
=
weights fixed; activations new per token
KV cache
K V
past +1 row
per token
Answer: 4 + 16/128 = 4.125 bpw

19Harvard MaDSys   ·   course.agentic-system.org
Measuring Quantization Quality

20Harvard MaDSys   ·   course.agentic-system.org
Local errors are cheap first checks
Weights Layer outputs Token probabilities Task results
Metric What it measures Use it to
Weight error
৑ ʬ z৑ɿF
How far rounding and clipping
moved the weights
Sanity-check; ignores
which weights matter
Layer reconstruction error
৑ ʬ z৑ɿF
sēÍĲČôϙĖĲϙĺĲôϙīÍƅôŘЍŜϙĺŪťŕŪťϙĺĲϙ
the same activations X
Diagnose sensitive layers;
GPTQ minimizes it
GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers

21Harvard MaDSys   ·   course.agentic-system.org
Detect with perplexity, decide with tasks
Weights Layer outputs Token probabilities Task results
Metric What it measures Use it to
Perplexity
ſʬ  ſt))
Probability given to the actual
next tokens
Detect changes fast; report
ˏϙŽŜϙťēôϙĺŘĖČĖĲÍī
KL divergence
DKL(pref ৑ quant)
Change in the whole next-token
distribution
Detect drift from the
original; 0 = identical
Task success
passed / attempted
Share of real tasks solved, same
harness and budget Decide whether to deploy
llama.cpp perplexity README

22Harvard MaDSys   ·   course.agentic-system.org
Model Quantization

24Harvard MaDSys   ·   course.agentic-system.org
Weights, activations and KV cache differ
One transformer layer, one decode step
x WQKV Attention WO Wup · Wdown y
K, V
KV cache Grey: stays in BF16/FP32 (softmax, norms,
accumulators)
Weights
Fixed after training
Quantized once, offline
Why: shrink the model
Activations
New every token
Quantized at runtime
Why: low-bit GEMMs need
both inputs in low bit
KV cache
Grows with context
Read every decode step
Why: fit more tokens

25Harvard MaDSys   ·   course.agentic-system.org
Each target relieves a different bottleneck
Weight-only
®͓−͕͐ϙҌϙѹ®͑
Bottleneck
Memory-bound
decode
Papers
GPTQ, AWQ, QuIP#
Weights +
activations
®͗−͗ϙҌϙ®͓−͓Ϡϙ’͗
Bottleneck
Compute-bound
prefill
Papers
SmoothQuant,
LLM.int8(), QServe
KV cache
Keys and values
Bottleneck
Long-context
memory
Papers
KIVI, KVQuant
Training state
Optimizer, gradients
Bottleneck
Training memory
Papers
QLoRA, DeepSeek-
V3, Nemotron 3 Super

26Harvard MaDSys   ·   course.agentic-system.org
Three types of post-training quantization (PTQ)
Cost rises left to right
OmniQuant paper; SpinQuant paper
Data-free
W
round
Q(W)
min ۅ®ϙѮϙϼ®Ͻۅ
GPU time: secondsϳminutes
RTN, NF4, HQQ, HIGGS
Calibration-based
W × X WX
Q(W) × X Q(W)X
min ۅ®³ϙѮϙϼ®Ͻ³ۅ
GPU time: minutes
GPTQ, AWQ
Learning-based
W, X Block Loss
gradient steps
min block output error
GPU time: hours
OmniQuant, SpinQuant

27Harvard MaDSys   ·   course.agentic-system.org
Data-free PTQ needs only the weights
Weights W Pick grid and scales Q(W)
No calibration X
minimize ۅ®ϙѮϙϼ®Ͻۅ
Round to nearest
Baseline: uniform grid
Better grid: NF4
Bell-shaped weights
Robust fit: HQQ
Outliers stretch grids
Rotate first: HIGGS
Heavy tails fit no grid
Four ways to pick the grid

28Harvard MaDSys   ·   course.agentic-system.org
Round-to-nearest breaks on outliers
TWO UNIFORM GRIDS
Symmetric (absmax)
ˏϙѱϙıÍƄиſиϙϯϙϼ͑æѮ͐ Ѯϙ͐Ͻ
ŗϙѱϙŘĺŪĲîϼſϙϯϙˏϽϠϙϙƁϙѱϙˏϨŗ
Asymmetric (min-max)
ˏϙѱϙϼıÍƄϙѮϙıĖĲϽϙϯϙϼ͑b Ѯϙ͐Ͻ
ƏϙѱϙŘĺŪĲîϼѮıĖĲϙϯϙˏϽϠϙϙŗϙѱϙŘĺŪĲîϼſϙϯϙˏϽϙѭϙƏ
ONE OUTLIER STRETCHES THE GRID
No outlier: max|w| = 0.4
ˏϙѱϙ͏ϟ͏͔͖ϡϙ͔͐ϙīôŽôīŜϙŜŕŘôÍîϙÍèŘĺŜŜϙťēôϙſôĖČēťŜ
Same group plus one weight at 2.4
ˏϙѱϙ͏ϟ͓͒ϡϙŜôŽôĲϙſôĖČēťŜϙŜēÍŘôϙ͒ϙīôŽôīŜ
Fixes: smaller groups, clipping, or a better grid
Illustrative example; LLM.int8(): 8-bit Matrix Multiplication for Transformers at Scale
w  a weight
b  bits (here 4)
ˏ  step size
q  stored integer
z  zero-point
Ɓ  rebuilt weight

29Harvard MaDSys   ·   course.agentic-system.org
NF4 puts levels where weights cluster
NF4 = 4-BIT NORMALFLOAT: SAME 16 CODES, NEW PLACEMENT
Weights / absmax
Uniform INT4: equal spacing
FP4: dense near 0, sparse at the ends
NF4: equal probability mass
_ôŽôīŜϙÍŘôϙbϼ͏Ϡϙ͐ϽϙŗŪÍĲťĖīôŜϡϙ͖ϙæôīĺſϙ͏ϠϙÍĲϙôƄÍèťϙ͏Ϡϙ͗ϙÍæĺŽôϠϙŘôŜèÍīôîϙťĺϙЀѮ͐Ϡϙ͐Ё
QLoRA: Efficient Finetuning of Quantized LLMs

30Harvard MaDSys   ·   course.agentic-system.org
NF4 stores each weight as a 4-bit index
EXAMPLE: 4 OF THE 64 WEIGHTS IN ONE BLOCK
Weights
w
0.31
Ѯ͏ϟ͏͖
0.60
Ѯ͏ϟ͓͑
Normalize
w ÷ ˕
0.517
Ѯ͏ϟ͖͐͐
1.000
Ѯ͏ϟ͖͏͏
Nearest
NF4 level
0.5626
Ѯ͏ϟ͏͐͐͘
1.0000
Ѯ͏ϟ͕͕͑͘
Store
index q
13
6
15
1
Rebuild
˕ · level
0.338
Ѯ͏ϟ͏͔͔
0.600
Ѯ͏ϟ͓͐͗
˕ = max |w| over the block = 0.60
Pack two indices per byte
͐͒Ϡϙ͕ϙҌϙ1101 0110
͔͐Ϡϙ͐ϙҌϙ1111 0001
Double-quantize the scale
˕ Ҍϙ’͗ϠϙŕīŪŜϙĺĲôϙ’͒͑ϙŕôŘϙ͔͕͑ϙæīĺèħŜ
èÍīôϙèĺŜťϡϙ͏ϟ͔ϙҌϙѹ͏ϟ͐͒ϙæĖťϯſôĖČēť
QLoRA: Efficient Finetuning of Quantized LLMs

31Harvard MaDSys   ·   course.agentic-system.org
HQQ makes quantization robust to outliers
Half-Quadratic Quantization of Large Machine Learning Models
Asymmetric quantizer
scale ˕, zero-point z ܳ௭ǡ௱ܹൌŘĺŪĲîܹ
߂൅ݖൌܹ௤ǡ ܳ௭ǡ௱
ିଵܹ௤ൌ߂ܹ௤െݖ
iæĤôèťĖŽôϡϙŜŕÍŘŜôϙлp error
л2 reconstruction error is dominated by
outliers
HQQ minimizes a sparsity-ŕŘĺıĺťĖĲČϙлp
norm (0 < p Ѷϙ͐ϽϙîĖŘôèťīƅϙĺĲϙťēôϙſôĖČēťŜ
௭ǡ௱
߶ܹെܳ௭ǡ௱
ିଵܳ௭ǡ௱ܹ
Fix ˕, fit only z
˕ comes from the group min/max
Fitting z alone keeps the solver fast
Half-quadratic splitting (HQS)
лp (p < 1): non-convex, non-differentiable
HQS solves it without gradient descent
ADVANCED ϴ skim, or read more on your own
HQQ+ for 1ϳ2 bits Adds trainable low-rank (LoRA) adapters to the HQQ backbone
Adapters recover accuracy lost at extreme bit-widths

32Harvard MaDSys   ·   course.agentic-system.org
HIGGS rotates weights before rounding
OFFLINE: FOR EACH GROUP OF WEIGHTS
1  Heavy-tailed 2  Rotate 3  Snap to grid
Outliers force one coarse grid
on the group
Signs + Hadamard R: mixes
ťēôϙČŘĺŪŕϙťĺϙѸϙbϼ͏Ϡϙ̜φϽ
MSE-optimal codebook for
N(0, 1), in 1ϳ4 dims
At inference: Y = W x = (W R)(RT x). Store Q(W R); apply the fast Hadamard to x on the fly
Pushing the Limits of Large Language Model Quantization via the Linearity Theorem; QuIP#
ADVANCED ϴ skim, or read more on your own

33Harvard MaDSys   ·   course.agentic-system.org
Rotation smooths out outliersx activation vector ek one-hot at k
n its length R Hadamard matrix
M spike size ۅ·ۅ2 vector norm
FOR ONE ACTIVATION VECTOR
1  Outlier channel 2  Multiply by R
y1 = x1 + x2 + x3 + x4
y2 = x1 Ѯϙx2 + x3 Ѯϙx4
y3 = x1 + x2 Ѯϙx3 Ѯϙx4
y4 = x1 Ѯϙx2 Ѯϙx3 + x4
3  Spread out
One spike of size M stretches
the INT4/FP4 range
Every output adds all inputs
with ± signs, then ÷҃n
Incoherence: the spike lands
as ±Mϯ҃n in every entry
x = M · ek   (one-hot spike) Rij = ±͐ϯ҃n   (here ½) ۅRࢬxۅ2 = ۅxۅ2 = M
Output unchanged: R is orthogonal (RRT = I), so the layer can
quantize the rotated WR and RTX instead ܹܺൌ்ܴܹܴܺ
QuaRot: Outlier-Free 4-Bit Inference in Rotated LLMs

35Harvard MaDSys   ·   course.agentic-system.org
From weight-space to output-space quantization
DATA-FREE: RTN, NF4, HQQ
min ۅ®ϙѮϙ°ۅ2
Compare weights to weights
Every weight error counts equally
Needs only W: no data, minutes
add X
CALIBRATION-BASED: GPTQ, AWQ
min ۅWX Ѯϙ°XۅF2
Compare layer outputs on sample inputs X
Error counts only where X is active
Needs sample data and forward passes
0.12 = 0.01
w1
0.12 = 0.01
w2
Both rounded by 0.1: same cost
(0.1·10)2 = 1
w1  (x1 = 10)
(0.1·1)2 = 0.01
w2  (x2 = 1)
Large input x1: same rounding costs 100× more

36Harvard MaDSys   ·   course.agentic-system.org
Input scale sets each weight's cost
FOR ONE OUTPUT ROW  ·  X = N SAMPLE INPUTS
1  One output row 2  Rounding error 3  Square it
y = wTX ˏy ѱϙˏwTX E ѱϙˏwTXXTˏw
ѱϙΫϙˏwTH ˏw
Row w of W makes one output;
rows never mix
Rounding moves the row:
ˏw = Ɓ Ѯϙw
One H = 2XXT
scores the importance of W
aϙѱϙΫϙˏſT LϙˏſϠϙϙϙLϙѱϙ͑³³T
H weights each error by how strongly X drives that input
Weight-space error is the special case H = I: it ignores the data

37Harvard MaDSys   ·   course.agentic-system.org
GPTQ cancels rounding error as it goes
Idea: quantize one weight at a time and push its error onto the rest
Quantize one row w, left to right
Step 1 Ɓ1 ſж2 ſж3 ſж4 ſж5 ſж6
Step 2 Ɓ1 Ɓ2 ſж3 ſж4 ſж5 ſж6
Step 3 Ɓ1 Ɓ2 Ɓ3 ſж4 ſж5 ſж6
Quantized Rounding now Absorbs error
Two inputs that move together
x1 Ѹϙx2; grid {0, 0.5, 1}
w1 w2 error
Original 0.7 0.2 ϳ
RTN 0.5 0 Ѯ͏ϟ͓
GPTQ 0.5 0.5 +0.1
GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers

38Harvard MaDSys   ·   course.agentic-system.org
The Hessian sets where error goes
Diagonal  ܪ௝௝ൌʹσ௡ݔ௝௡ଶ:  how strongly input ݆ drives the output
Off-diagonal  ܪ௤௝ൌʹσ௡ݔ௤௡ݔ௝௡:  how much inputs ݍ and ݆ move together
1  Round weight q
݁௤ൌݓ௤െෝݓ௤
error left by rounding
2  Fix one other weight
ߜ௝ൌ݁௤൉ܪ௤௝
ܪ௝௝
cancels it through input j
3  Fix all remaining
ߜൌെ ݁௤
ܪିଵ௤௤
ܪǣǡ௤ିଵ
same rule, solved jointly
Back to the example:  ݔଵൎݔଶ֜ܪଵଶȀܪଶଶൎͳ֜ߜଶൌ݁ଵൌͲǤʹ
Uncorrelated inputs:  ܪ௤௝ൌͲ֜ߜ௝ൌͲ, so GPTQ reduces to RTN
GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers
ADVANCED ϴ skim, or read more on your own

39Harvard MaDSys   ·   course.agentic-system.org
Salient weights follow large activations
WHICH 1% OF CHANNELS TO KEEP IN FP16?
OPT-6.7B perplexity at INT3 (group 128) on Wikitext-͑ϠϙīĺſôŘϙĖŜϙæôťťôŘϟϙЊѭ͐҇ϙ’͕͐Ћϙ
keeps 1% of input channels unquantized; the rest are INT3.
11.4
22.4
24.2
23.5
10.9
+1% FP16, by activation
+1% FP16, by weight
+1% FP16, random
INT3 RTN
FP16
1  Few weights matter
Protecting the top 0.1ϳ1% of salient
weights avoids most of the damage
3  Protect them by scaling
Scale salient channels up before
quantizing; no mixed precision
2  Find them by activation
For y = Wx: error ן ϼſϙѮϙϼſϽϽϙϨϙƄ
Even a small w is amplified if its input
channel xi has large outliers, so rank
channels by |x|
AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration

40Harvard MaDSys   ·   course.agentic-system.org
AWQ scales salient channels instead of keeping FP16
· =
W · diag(s)
salient column × s
diag(s)·¹ · X
matching row ÷ s
rows: in-channels
cols: tokens
Y
unchanged Error on a salient weight
æôċĺŘôϡϙˏϙϨϙôŘŘϙϨϙƄ
ÍċťôŘϡϙϙˏжϙϨϙôŘŘϙϨϙƄϙϯϙŜ
1 w·s still rounds within half a
ŜťôŕϡϙôŘŘĺŘϙˏжϙϨϙôŘŘ
2 That error meets x / s, not x
3 One channel barely moves
ťēôϙČŘĺŪŕϙıÍƄϠϙŜĺϙˏжϙѸϙˏ
rows: out-channels
cols: in-channels
rows: out-channels
cols: tokens
Still uniform INT4: 1/s folds into the previous op, so no mixed-precision kernels
s = per-channel scales (s > 1 on salient channels, 1 elsewhere); diag(s) = matrix with s on its diagonal, 0 elsewhere.
ˏϙѱϙČŘĺŪŕϙŗŪÍĲťĖƏÍťĖĺĲϙŜťôŕϠϙôŘŘϙѱϙŘĺŪĲîĖĲČϙôŘŘĺŘϙĖĲϙЀ͏Ϡϙ͏ϟ͔Ёϟ
AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration

41Harvard MaDSys   ·   course.agentic-system.org
A®ϙŜôÍŘèēôŜϙĺĲôϙôƄŕĺĲôĲťϙ̊ϙŕôŘϙīÍƅôŘ
FOR EACH LAYER, ON A SMALL CALIBRATION SET
1  Measure sX
Average |x| of each input
channel
e.g. 3 channels:
sX = (8, 1, 0.5)
2  Try s = sX̊
̊ϙѱϙ͏ s = (1, 1, 1)
̊ϙѱϙ͏ϟ͔ s = (2.8, 1, 0.7)
̊ϙѱϙ͐ s = (8, 1, 0.5)
LĖČēôŘϙ̊ϙæĺĺŜťŜϙèēÍĲĲôīϙ͐ϙıĺŜť
͒ϙϙXôôŕϙťēôϙæôŜťϙ̊
Quantize, run the calibration
X, measure output error:
ۅQ(WS)·SѮ͐³ϙѮϙ®³ۅ2
S = diag(s)
Large |x|: ťēÍťϙèēÍĲĲôīЍŜϙſôĖČēťŜϙ
matter more
̊ϙѱϙ͏ϡϙno scaling (plain RTN)
̊ϙѱϙ͐ϡϙscale ן |x|
ѹ͑͏ϙŽÍīŪôŜϙĺċϙ̊ϙĖĲϙЀ͏Ϡϙ͐ЁϢϙthe
lowest error wins
Why a 1-D search: no gradients or Hessian updates, so it is fast and does not overfit the calibration set
Zero runtime cost: 1/s folds into the previous LayerNorm or linear layer
AWQ paper; llm-awq code
OPTIONAL ϴ extra reading, not required

44Harvard MaDSys   ·   course.agentic-system.org
From weight to weight + activation
Weight-only (W4A16): activation in BF16
W in INT4 x in BF16
Dequantize W to BF16
BF16 × BF16 matmul
y in BF16
Saves memory and bandwidth, but the
matmul still runs at BF16 speed
Helps: small-batch decode (memory-bound)
Weights + activations (W8A8)
W in INT8 x in BF16
Quantize x to INT8
INT8 × INT8 matmul, INT32 accumulate
Rescale by sw · sx ҌϙƅϙĖĲϙ4F͕͐
Matmul runs on INT8 tensor cores at 2× BF16
throughput
Helps: prefill, large batches (compute-bound)

45Harvard MaDSys   ·   course.agentic-system.org
Naïve 8-bit quantization does not work
Activations Xࢬtokens × hidden dims
dim 3
t1 0.8Ѯ͐ϟ͑ 40 0.3Ѯ͏ϟ͔1.1
t2Ѯ͏ϟ͓0.9 Ѯ͒͗ 1.0 0.2Ѯ͏ϟ͖
t3 1.3 0.1 35 Ѯ͏ϟ͘0.6 0.4
t4Ѯ͏ϟ͕Ѯ͐ϟ͏Ѯ͒͘ 0.5 1.2Ѯ͏ϟ͒
Token t1 ҌϙŘĺŪĲîϼ͖͐͑ϙϨϙx / scale)
Scale from the normal values: 1.2
85Ѯ͖͐͑ ϳ 32 Ѯ͔͒116
Per-tensor scale: max|X| = 40, set by dim 3
3 Ѯ͓ 127 1 Ѯ͑ 3
bĺŘıÍīϙŽÍīŪôŜϙŜēŘĖĲħϙťĺϙèĺîôŜϙѮ͓ϙϣϙ͒
Appear at scale
Above 6.7B parameters, in
every layer, up to 20× larger
Stuck to a few dims
About 6 hidden dims model-
wide, in about 75% of tokens
So split them out
Keep outlier dims in 16-bit,
quantize the rest to INT8:
LLM.int8()
LLM.int8(): 8-bit Matrix Multiplication for Transformers at Scale

46Harvard MaDSys   ·   course.agentic-system.org
LLM.int8() routes outlier channels to FP16
Outlier set: O = { j : maxt |Xjtиϙѵϙ͕ϙϿϠϙċĺŪĲîϙċĺŘϙôŽôŘƅϙĖĲŕŪť
×
W: o × h X: h × s
16-bit path
W:,O XO,: in FP16
Ѷϙ͖ϙèēÍĲĲôīŜϠϙѹ͏ϟ͐҇ϙĺċϙŽÍīŪôŜ
8-bit path
W:,rest Xrest,: in INT8
Over 99.9% of values
+ OutF16
Cost: O changes with every input, so the split runs at inference time. LLM.int8() saves memory; it does
not speed up the matmul.
LLM.int8(): 8-bit Matrix Multiplication for Transformers at Scale

50Harvard MaDSys   ·   course.agentic-system.org
SmoothQuant moves difficulty into weights
Idea: X is hard to quantize and W is easy, so move part of the scale from X into W
Before: quantization difficulty
X Hard
W Easy
Outlier channels make X hard
After: quantization difficulty
X Moderate
W Moderate
Both fit INT8 well
move scale
per channel
Same output: W · X = (W × s) · (X ÷ s), since s cancels
Free at runtime: ÷ s folds into the preceding LayerNorm and × s into W offline
SmoothQuant: Accurate and Efficient Post-Training Quantization for Large Language Models

51Harvard MaDSys   ·   course.agentic-system.org
Per-channel scales balance X and W
Rescale   ෠ܺൌݏିଵܺǡ ෡ܹൌܹݏ
Output   ෡ܹ෠ܺൌܹݏݏିଵܺൌܹܺ ݏ௝ൌ ௧ܺ௝௧
ఈ
௞ܹ௞௝
ଵିఈǡߙൌͲǤͷ
1.3 1.2
40
1.0 0.9 1.1
Spike 40: normal values get few codes
0.1 0.1 0.1 0.1 0.1 0.1
Flat: easy to quantize
ൊݏ௝
ݏଷൌʹͲ 0.360.35
2.00
0.320.300.33
Spike 2.0: about 6× the rest, not 35×
ൈݏ௝
ݏଷൌʹͲ 0.360.35
2.00
0.320.300.33
Same 6× bump: W still quantizes well
SmoothQuant: Accurate and Efficient Post-Training Quantization for Large Language Models

52Harvard MaDSys   ·   course.agentic-system.org
Rotation spreads an outlier across channels
Rotate, then quantize: QuaRot and SpinQuant multiply ܹ and ܺ by a Hadamard or other
orthogonal matrix ܴ
Token x: one spike Normalized R Rotated R୶x: spread out
× =
8
1 1 1
Max is 8× the rest
5.5
3.5 3.5 3.5
Max is 1.6× the rest
½ ×
+1 +1 +1 +1
+1 Ѯ͐ +1 Ѯ͐
+1 +1 Ѯ͐ Ѯ͐
+1 Ѯ͐ Ѯ͐ +1
Only adds and subtracts
Output unchanged: ܴܴୃൌܫso ܹܺൌܴܹܴୃܺ
Cost: ܴୃܺ is computed at runtime; ܴܹ is rotated once offline
QuaRot: Outlier-Free 4-Bit Inference in Rotated LLMs

53Harvard MaDSys   ·   course.agentic-system.org
Hadamard rotations cost only n log n
Built recursively: each step doubles the size
and only flips signs ܴଶ௡ൌͳ
ʹ
ܴ௡ ܴ௡
ܴ௡ െܴ௡
General rotation R
r r r r
r r r r
r r r r
r r r r
Every output mixes every
input
n² multiply-adds
Fast WalshϳHadamard transform
stage 1   stage 2
Pairs add and subtract,
ťēôĲϙŜèÍīôϙæƅϙ͐ϯ҃Ĳ
ĲϙīĺČμϙĲϙÍîîĖťĖĺĲŜ
Example, ݊ൌͶͲͻ͸:  ݊ଶൎͳ͸Ǥͺg multiply-adds vs ݊ଶ݊ൎͶͻa additions
So the online rotation of ܺ adds little to each layer
QuaRot: Outlier-Free 4-Bit Inference in Rotated LLMs
ADVANCED ϴ skim, or read more on your own

54Harvard MaDSys   ·   course.agentic-system.org
Quantization spans a compute and data spectrum
Less compute and data More compute and data
Data-free
PTQ
Calibrated
PTQ
Optimized
PTQ QAT and fine-tuning Low-precision pretraining
Primary goal
Fast compression of a trained model Recover accuracy at 4-bit
and below
Faster, cheaper
pretraining, less memory
What is quantized
Weights, optionally activations, after
training
Rounded to 4-bit, then
computed in BF16
Real low-bit GEMMs,
gradients included
Training speed
No training; short calibration pass Equal to or slower than
BF16
Faster than BF16 on
supported GPUs

57Harvard MaDSys   ·   course.agentic-system.org
KV-cache Quantization

58Harvard MaDSys   ·   course.agentic-system.org
The KV cache dominates long-context memory
Why it matters: the KV cache grows with batch × context and dominates long-context memory
40 GiB
20 GiB
10 GiB
5 GiB
BF16 FP8 INT4 INT2
KV bytes = 2 (K and V) × layers × KV heads × head dim × tokens × bytes per value
KV cache per sequence, Llama-3-70B, 128k tokens
320 KiB per token
2 × 80 layers × 8 KV heads × 128
dims × 2 B in BF16
KV outgrows the weights
8 sequences at 32k cache 80 GiB,
more than the 65 GiB of FP8
weights

59Harvard MaDSys   ·   course.agentic-system.org
FP8 and rotation simplify KV quantization
FP8 halves BF16 with one scale; rotation spreads outliers before quantizing
FP8 (E4M3)
BF16
8-bit exponent 7-bit mantissa
FP8 max ±448
÷ scale Cast to FP8 × scale on read
scale = amax / 448, one per tensor or head
Scale into FP8 range
Only 4 exponent bits: values must be divided
down before the cast.
Rotation
× H =
K Hadamard KH
Q KT = (QR)(KR)T   since RRT = I
Rotate before quantizing
Spreads outliers across channels; rotating Q too
leaves scores unchanged.
FP8 Formats for Deep Learning
QuaRot: Outlier-Free 4-Bit Inference in Rotated LLMs

60Harvard MaDSys   ·   course.agentic-system.org
Keys and values quantize differently
Naive per-token quantization breaks the KV cache below 8 bits
Keys (K)
tokens
channels
scale per channel
outlier channels
Quantize per channel
Outlier channels persist across tokens; a scale
per channel isolates them.
Values (V)
tokens
channels
scale per token
Quantize per token
No fixed outlier channels; each new token gets
its own scale as it is generated.
KIVI: A Tuning-Free Asymmetric 2bit Quantization for KV Cache

61Harvard MaDSys   ·   course.agentic-system.org
Streaming keys need a fix
Per-channel ranges shift as each new token is appended during decode
KIVI
tokens
channels
scale per channel
quantized, 2-bit
FP16 buffer,
newest R tokens
Buffer recent tokens in FP16
Once the buffer fills, quantize it per channel as
one group.
KVQuant
Standard: RoPE smears outliers first
K Apply RoPE Quantize
KVQuant: quantize clean channels
K Quantize RoPE on read
Quantize keys before RoPE
RoPE mixes channel pairs; apply it after
dequantizing instead.
KIVI: A Tuning-Free Asymmetric 2bit Quantization for KV Cache
KVQuant: Towards 10 Million Context Length LLM Inference with KV Cache Quantization

62Harvard MaDSys   ·   course.agentic-system.org
Quantization in the Real World:
GGUF and llama.cpp quantization
One of the most adopted quantized model formats

63Harvard MaDSys   ·   course.agentic-system.org
GGUF packs a model into one file
Weights, tokenizer and config travel together in one binary for llama.cpp
File layout
Header
magic, version,
counts
Metadata
typed key-value pairs
Tensor info
name, shape, quant type,
offset
Tensor data
aligned quantized weights
Extensible metadata
Typed key-value header adds
fields without breaking older
readers
Fast load via mmap
Aligned tensor data maps
straight into memory, so
startup is near-instant
Same file everywhere
llama.cpp, Ollama and LM
Studio run it on CPU, GPU or
both
GGUF (ggml documentation)

64Harvard MaDSys   ·   course.agentic-system.org
GGUF has four quant families
Legacy
Q4_0, Q8_0
32 weights share one
FP16 scale
K-quants
Q4_K_M, Q6_K
256-weight super-
blocks; sub-block
scales quantized too
I-quants
IQ2_XXS, IQ4_NL
Non-uniform grids and
codebooks, tuned with
imatrix
Specialized
TQ1_0, MXFP4
Ѯ͐ 0 +1
Ternary or FP4 grids for
BitNet and MoE
models
Size suffix: _S, _M, _L
Sets how many sensitive tensors get more bits: attention
output, FFN down, embeddings, output head
_S _M _L
k-quants; SOTA 2-bit quants (llama.cpp pull requests)

66Harvard MaDSys   ·   course.agentic-system.org
K-quants quantize the scales too
Each 256-weight super-block keeps FP16 scales; its sub-blocks store low-bit ones
Super-block: 256 weights
ˏϠϙˏmin
ˏϠϙˏmin: FP16, one pair per super-block
s, m: 6-bit in Q4_K, one pair per sub-block
Reconstruct a weight
ſϙѱϙϼˏϙϨϙŜϽϙϨϙŗϙѮϙϼˏmin · m)
q is the stored low-bit integer
Symmetric types drop the min
͒϶αϙÍĲîϙ͕϶αϙħôôŕϙĺĲīƅϙˏϙÍĲîϙŜ
ſϙѱϙˏϙϨϙŜϙϨϙŗ
k-quants (llama.cpp pull request)

67Harvard MaDSys   ·   course.agentic-system.org
I-quants place levels where weights cluster
Below 4 bits, evenly spaced levels waste precision where few weights fall
Non-linear 4-bit
IQ4_NL, IQ4_XS
A 16-value table puts more levels near zero
Same block as Q4_0: 32 weights, FP16 scale
IQ4_XS adds super-blocks with 6-bit scales
Vector codebooks
IQ2_* , IQ3_*
8 weights pattern table
index
stored
Quantize 8 weights together (IQ3: 4)
A fixed table lists common weight patterns
Store only the index of the closest pattern
Signs are stored separately from the table
SOTA 2-bit quants (llama.cpp pull request)

68Harvard MaDSys   ·   course.agentic-system.org
An importance matrix weights the error
imatrix is a calibration pass; it works with both K-quants and I-quants
Calibration text Unquantized model
Y = W X Ij ѱϙ˝ϙƄj² Quantizer
T tokens X: din × T I: 1 × din W: dout × din
Weighted error
ıĖĲϙ˝ϙRj (wj ѮϙƁj)²
I: 1 × din
W: dout × din
Outlined: errors cost more
Zero runtime cost
The imatrix is dropped after
quantizing; the .gguf and
inference are unchanged.
Matters most below 4 bits
Critical for Q2_K, Q3_K and
IQ1ϳIQ3; little gain at Q6_K.
llama.cpp imatrix (pull request)

69Harvard MaDSys   ·   course.agentic-system.org
Trend and state-of-the-art
BF16
8-bit
4-bit
bits per weight
8-bit quantization costs almost no accuracy .
FP8 is near-lossless and the default for the KV cache.
16
8
4
Ŝλ
Ŝμ
one scale per block
Hardware now supports block-scaled FP natively .
MXFP and NVFP4 give every 16 or 32 values their own scale.
FP16
FP8
FP4
Training moved from FP16 to FP8 to FP4.
A few sensitive layers stay in BF16.

70Harvard MaDSys   ·   course.agentic-system.org
Caveats: simulated kernels and hidden bits mislead
ôÍīϙŽŜϟϙŜĖıŪīÍťôîϙϼЊċÍħôЋϽϙħôŘĲôīŜ
Simulated
Quantize, then
dequantize FP16 matmul
Accuracy only; memory and speed unchanged
Real kernel
Store low-bit
weights Low-bit kernel
Measures latency and memory
Many accuracy papers never measure latency or
memory
Bit accounting
One FP16 scale per 128-weight group adds 16 ÷
128 = 0.125 bits per weight; a zero point doubles it
to 0.25
Codebooks and outlier storage add more
Papers count this inconsistently, which matters
most at 2ϳ3 bits
4
weight+0.125
scale +0.125
zero point=4.25
bits

71Harvard MaDSys   ·   course.agentic-system.org
Caveats: halving bits does not halve step time
−ıîÍēīЍŜϙīÍſϡϙonly the GEMM share p of step time gets k× faster ܵൌ ͳ
ͳെ݌൅Τ݌݇
Illustrative step time, 60% in GEMMs
BF16 1.0×
FP8 1.4×  (ideal 2×)
FP4 1.6×  (ideal 4×)
Communication Non-GEMM ops Scaling overhead GEMMs
Communication
Collectives between GPUs
often stay in BF16 and take as
long as before
Non-GEMM ops
Attention softmax, norms and
activations stay in BF16 and
are memory-bound
Scaling overhead
Computing scales and
quantizing inputs add kernels;
finer groups add more

72Harvard MaDSys   ·   course.agentic-system.org
Summary: key ideas in quantization
Reduce rounding error
Smarter rounding
Learn or compensate
rounding
GPTQ, AutoRound
Better grid
Levels match the
distribution
NF4, QuIP#
Low-rank fix
Q+
Low-rank branch
cancels error
LoRC, LQER
Retrain
Fine-tune after
quantizing
QAT, PV-Tuning
Tame outliers
Spend bits wisely
Outliers kept in higher
precision
LLM.int8(), SpQR
Equivalent scaling
Outliers moved into
the weights
SmoothQuant, AWQ
Rotation
Outliers spread across
channels
QuaRot, SpinQuant
Prevent outliers
Training stops outliers
forming
Smooth-SwiGLU

73Harvard MaDSys   ·   course.agentic-system.org
Summary
Number format
Measuring quantization quality
Model quantization: post-training quantization
Data-free and calibration-based
Weight and activation quantization
Quantization-aware training and low-precision training
KV-cache quantization
Quantization in the real-world deployment: GGUF

74Harvard MaDSys   ·   course.agentic-system.org
Next class
Systems for agents
