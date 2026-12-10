---
title: "MiniMax M4: A 2.74-Trillion-Parameter Model on Ascend 950DT"
date: 2026-12-05
source: https://locsic.com/thinking/minimax-m4-compute-constrained-inference/
crawled: 2026-12-10
---

# MiniMax M4: A 2.74-Trillion-Parameter Model on Ascend 950DT

> 原文：[MiniMax M4: A 2.74-Trillion-Parameter Model on Ascend 950DT](https://locsic.com/thinking/minimax-m4-compute-constrained-inference/) · Locsic Thinking

---

![MiniMax M4: A 2.74-Trillion-Parameter Model on Ascend 950DT](https://locsic.com/media/articles/minimax-m4-compute-constrained-inference/en-cover-site-b.png)

*This article draws on the M4 model and technical report that MiniMax released on December 3, 2026, and on the launch page that followed (dated December 4 on MiniMax's own site), and on third-party evaluations published in the two days that followed. Data are as of December 5, 2026. Numbers marked "estimated here" are derived from published parameters, with the assumptions stated alongside.*

A coding agent that works for a few hours builds up a long conversation history. Each time it generates a token, the model has to consult that entire history. The history is kept in HBM (high-bandwidth memory) as the KV cache. The longer it gets, the more HBM each request occupies, and the fewer requests a single chip can serve at once. MiniMax's M4, released on December 3, takes a different approach: it moves the full history from HBM to SSD and keeps only the index and the recently used parts in HBM.

M4 has 2.74 trillion parameters, 66 billion active parameters per token, and a 1M-token context window, and it accepts images and video as input. MiniMax calls M4 the strongest model it has built and places it among the leading Chinese and open-source models on most tasks, including coding, domain knowledge, chip design, and finance.

This article first explains how M4 moves the history to SSD and what that saves and costs. It then examines the claim on the launch page that M4 on Ascend 950DT delivers three times the throughput of Kimi K3.1 on NVIDIA's GB300. It closes with the price, the gap between the public version and the version evaluated in the report, and the pending release of the weights.

## 1. Weights Take the HBM First, and Little Is Left for the Conversation History

M4 is a mixture-of-experts (MoE) model. In such a model the total parameter count is large and each token uses only a part of it, but all of the weights have to stay in HBM. Calculating from the architecture parameters in the technical report, about 2.71 trillion of M4's 2.74 trillion parameters are routed-expert weights (estimated here). Stored in the report's FP4 format (4-bit floating point), they take about 1.35 TB. This figure leaves out the scale factor that FP4 attaches to each block of values, so it is a lower bound. One Huawei Ascend 950DT chip has 144 GB of HBM. By this estimate, the expert weights alone fill at least 10 chips.

The weights take HBM first, and the KV cache gets what is left. Every request in an agent workload keeps accumulating history, so its KV cache keeps growing and the number of requests that fit declines. The technical report names this as the problem to solve in its introduction, and notes that it affects two things: how much concurrency an online service can hold, and how many rollouts (the model's sample-generating runs) reinforcement learning can run at once during model development.

MiniMax says on its launch page that during R&D compute often went underused, that one primary reason was HBM capacity, and that the effect grows with context length. HBM is also relatively scarce in China. Reinforcement-learning rollouts are themselves inference runs, so they face the same constraint.

M4 follows three design principles:

- **Run the model efficiently on different chip families**, so that more of the available compute can be used.
- **Co-design the model and the system**, to raise the utilization of heterogeneous chips as much as possible.
- **Treat inference efficiency as equal to training efficiency**, because reinforcement learning and evaluation take 30% to 40% of total R&D compute.

The technical report states that reinforcement learning used compute equal to 21% of pre-training. M4 runs on domestic Chinese chip platforms including Huawei's Ascend 950DT and T-Head's Zhenwu M890 supernode. MiniMax also says that across pre-training, reinforcement learning, and inference, it hit the power wall on multiple chip platforms.

## 2. Each Token Attends to 2,048 Tokens, and the Full History Sits on SSD

M4 reduces HBM use in two ways. One is a new sparse attention mechanism, MSA2 (MiniMax Sparse Attention 2), used in all 68 attention layers. The other is a KV cache system built to go with it, MFlashKV.

**Attention is computed exactly for only 2,048 selected tokens.** In standard attention, every token is compared with the entire history before it. MSA2 cuts the context into blocks of 16 tokens. An index branch (the lightweight branch that selects blocks) scores these blocks and picks the 128 most relevant. The main branch then computes exact softmax attention over only the selected tokens. 128 blocks are 2,048 tokens, and that number does not grow with the context. In a 1M-token context, each token actually consults 0.2% of the history (2,048 divided by 1,000,000). The first block of the sequence and the blocks near the current token are always included. The previous generation, MSA, also had a 2,048-token cap, but its blocks were 128 tokens and it selected 16 of them. MSA2 makes the selection 8 times finer, in order to pick out relevant content scattered across the context more precisely.

**The KV cache per token is down to one quarter of the previous generation.** MSA2 uses multi-query attention (MQA): 128 query heads share one key-value head, whose dimension is 256. So each token caches one 256-dimensional vector per layer, shared by its key and value. The KV cache per token in MSA was four times that. At 8 bits per value, one token comes to about 17 KB across 68 layers, and a 1M-token history to about 17 GB (estimated here).

**The index keys are compressed too.** The index branch has 16 index query heads and one index key head, with 128 dimensions per key. Every 4 adjacent index keys are merged into 1, which cuts both the index computation and the key cache to one quarter. The main branch reads uncompressed keys and values. Because the 128 query heads share one set of selected blocks, each token needs the selection done only once.

**The full history sits on SSD, and HBM keeps only the index and the blocks in use.** In its SSD-backed configuration, MFlashKV places each session's full history on local or remote SSDs. HBM keeps three kinds of data: the compressed index, the first and nearby blocks that are always selected, and recently used history blocks. Two designs reduce the waiting caused by SSD reads.

- **The block size matches the SSD page.** With 16 tokens at 256 bytes each, one KV block is exactly 4 KiB, the size of an SSD page, so reading a block causes no read amplification.
- **The blocks layer n will need are selected at layer n − 2.** Between that decision and the attention computation at layer n there is time for two MoE computations and one attention computation. Read requests are issued by the chip itself, with no per-request CPU processing. The model keeps computing after they are issued, and before the attention runs the system checks that the blocks have arrived in HBM.

The technical report says that a late read only makes computation wait and does not change which blocks the model selects. Blocks selected during prefill are placed in the cache for the decode that follows. The launch page also says that prefill and decode throughput are 4.48 and 8 times those of the previous generation. According to the technical report, these are the throughput of the attention kernels alone in FP8, excluding the index branch and block selection, and they do not represent the speed of the whole model.

The design saves the HBM that grows with the context. It comes with three costs.

- **Content that is not selected is invisible to the model.** The technical report gives no quality comparison between sparse and full attention, and no long-context retrieval evaluation. No data yet show whether the model can still retrieve information accurately once the context extends to several hundred thousand tokens.
- **The full evaluation of MFlashKV is not in the report.** The report states that the cache-management policies and the evaluation of the whole system are in a companion paper. As of December 5 this article had not found that paper.
- **The index stays resident in HBM, and its read volume grows with context length.** The arithmetic is in Section 3. The November 2026 third-party paper XM-Sparse also reports index keys staying resident in HBM and taking up a large share of it: after KV cache offloading, HBM still has to hold the buffer of recently used blocks and the resident index-key cache, so decode throughput remains bounded by HBM capacity.

Figure 1 shows MSA2 and MFlashKV together.

![In each layer MSA2 selects blocks first and then runs attention; MFlashKV keeps the full history on SSD, and HBM holds only the index and the blocks in use](https://locsic.com/media/articles/minimax-m4-compute-constrained-inference/en-fig1-msa2-mflashkv.png?locsic_rev=567f23a60b42204d)

In each layer MSA2 selects blocks first and then runs attention; MFlashKV keeps the full history on SSD, and HBM holds only the index and the blocks in use

*[Schematic drawn from the MiniMax technical report](https://github.com/MiniMax-AI/MiniMax-M4)*

## 3. The "3× Throughput" Compares Two Systems, and the Serving Configuration Is Not Public

The launch page says that when each user's output speed is 100 tokens per second, M4 deployed on Ascend 950DT delivers 3 times the throughput of Kimi K3.1 deployed on NVIDIA's GB300, while the 950DT has only 50% of GB300's HBM capacity and 13% of its compute. The technical report has a corresponding figure, Figure 1, on its first page: at 100 tokens per second per user, M4's decode throughput is 1,589 tokens per second per chip.

The figure has three curves on the GB300 side, and they carry no printed values, so the numbers below are read off the curves. Kimi K3.1 has 2.8 trillion parameters, close to M4's 2.74 trillion; at 100 tokens per second per user it delivers about 520 tokens per second per chip. DeepSeek V4 Pro (1.6 trillion parameters) delivers about 1,600 at that speed, and at 125 tokens per second per user it is roughly 1,000, about the same as M4. GLM-5.3 (0.75 trillion parameters) starts only at about 105 tokens per second per user, at about 590 to 1,190 tokens per second per chip. The figure's caption describes M4 as matching its GB300 peers; the "3×" on the launch page comes from its comparison with the peer closest in parameter count, Kimi K3.1. The NVIDIA-platform data come from SemiAnalysis InferenceX. The 50% on the launch page refers to HBM capacity, 144 GB on the 950DT against 288 GB on the GB300; the 13% refers to FP4 compute, 2 PFLOPS against 15 PFLOPS. HBM bandwidth is 4 TB/s against 8 TB/s.

**First, the two sides are two different systems, not two chips.** The models differ: this article takes the chart's Kimi K3.1 to be Kimi K3.1 Pro based on its parameter count. Kimi K3.1 Pro activates 104 billion parameters per token and M4 activates 66 billion. That is about 58% more parameters to read and compute per token. The two numbers were also measured by different parties: MiniMax measured the M4 number itself, while the Kimi number comes from a third party. The number shows what MiniMax's model, inference engine, and chip achieve together. It does not measure the efficiency of the 950DT against the GB300, and it cannot all be credited to MSA2.

**Second, the report does not disclose the serving configuration behind Figure 1.** The launch page gives the per-user output speed and the chips, and the report's deployment section describes several deployment layouts. But for the configuration behind that figure, the report does not state how many chips a serving instance (the set of chips that together hold one copy of the model) had, how long the context was during the test, how many requests were processed concurrently, whether SSD offloading was on, or what the cache hit rate was.

**Third, assuming HBM bandwidth is the only limit, the figure is consistent with that limit, but only on a very large instance.**

At 100 tokens per second per user, the model must produce one token per user every 10 ms, so each decode step has to finish within 10 ms. At 1,589 tokens per second per chip, one chip serves about 16 users at once.

Each MoE layer of M4 has 384 routed experts, and each token uses 4 of them; the expert weights total about 1.35 TB. With N chips in the instance, one decode step handles about 16N tokens, several hundred to over a thousand when N is in the tens. Each of these tokens selects 4 experts, so most or all of the 384 experts get used, and nearly all expert weights are read at every step. Assuming the N chips share all the expert weights, each chip reads about 1,350 GB ÷ N per step, which at 4 TB/s takes 1,350 ÷ 4 ÷ N ≈ 338/N ms. This assumes experts are selected with equal probability and counts only the time to read weights. 338/N must not exceed 10, so N is at least 34.

- **An instance with 16 chips** takes 20 ms to read the expert weights. That exceeds the 10 ms limit, and each user gets less than 100 tokens per second.
- **An instance with 32 chips** takes 10.5 ms to read the expert weights, slightly over the limit, also leaving no time for computation and chip-to-chip communication.
- **An instance with 64 chips** takes about 5 ms to read the expert weights, leaving time to spare.

The report contains one point this estimate can be checked against. Section 3.3.3, on deploying attention and FFN separately, gives the FFN group width as EP16, meaning that 16 chips share the expert weights; by the arithmetic above, reading the weights would take at least about 20 ms with 16 chips. By this arithmetic, the configuration behind Figure 1 cannot be EP16; the report does not explain the difference.

By this article's estimate, the throughput figure corresponds to an instance of several dozen chips, and instances with fewer chips cannot reach it. At this instance size compute is not the bottleneck: at 100 steps per second, the routed experts' computation is about 4.5% of the 950DT's peak FP4 compute, and the attention projections and shared experts, computed in FP8, are about 12% of its peak FP8 compute (estimated here, both at 100% efficiency). What constrains the figure is the 10 ms per-step limit and HBM bandwidth. M4's design saves HBM capacity; the HBM bandwidth consumed at each step by reading expert weights and the index does not shrink.

SSD read speed is another limit. Each token selects 128 blocks per layer at 4 KiB each, about 36 MB over 68 layers. If all of those blocks came from SSD, and the blocks selected in two adjacent steps never overlapped, each chip would have to read about 57 GB per second (estimated here). Enterprise SSDs are rated for sequential reads at 14 to 15 GB/s, for example 14 GB/s for Micron's 9550 and 14.5 GB/s for Solidigm's PS1010, and 57 GB is about four times that. Under the no-overlap assumption, and counting one SSD per chip, most of the selected blocks must already be in HBM (estimated here). For one request, the blocks selected in adjacent steps usually overlap: with 80% overlap the read volume falls to about 11 GB per second, within one SSD's read speed. The report does not give the overlap.

Context length changes the result too. At each decode step, the index branch reads through that request's index, and the index length is proportional to the context. The worst case is every request at a 1M-token context. Section 2.4.2 of the technical report says the index queries and keys both use block-scaled FP4 quantization. On that basis each request's index comes to about 1.1 GB, and spread across all chips each chip reads about 17 GB per step, about 4.3 ms (estimated here); at 8 bits per value, a conservative upper bound, it is about 35 GB and 8.6 ms. Section 3.3.1 also says that on domestic supernodes the index branch is separated from the main model and placed on a separate group of chips. The report does not give that group's share; the index reads are concentrated on those chips, and the read time has to be divided by the share those chips make up.

The throughput figure was thus more likely measured at shorter contexts. Whether it holds at long contexts, and what the figure is on instances with fewer chips, depend on third-party replication. There is one set of public data with disclosed conditions: on November 28, DeepSeek published decode throughput for V4.1-Flash on the Ascend 950DT and on NVIDIA's SM100 in its DeepInfer repository, stating that decode used 64 chips on each, with a context of 131,072 tokens and with speculative decoding. Read off the charts, the Ascend 950DT curve is at about 8,800 tokens per second per chip at 100 tokens per second per user; the SM100 curve is drawn only from about 108 tokens per second per user, where it is about 27,600. The first is about one third of the second. This is DeepSeek's own measurement, on a different model from MiniMax's and with speculative decoding, so it cannot check MiniMax's figure; it shows how much per-chip throughput changes when the same model moves from one chip to another. As of December 5 this article had not found a third-party replication of MiniMax's figure, nor the follow-up in which SemiAnalysis, in its June 9, 2026 article, said it planned to compare Ascend against the H200 and B200 under the same conditions.

![Left: per-chip decoding throughput at 100 tokens per second per user. Right: time to read expert weights in one decode step, by the number of chips in the instance](https://locsic.com/media/articles/minimax-m4-compute-constrained-inference/en-fig2-throughput-instance-size.png?locsic_rev=9692340c1bca5149)

Left: per-chip decoding throughput at 100 tokens per second per user. Right: time to read expert weights in one decode step, by the number of chips in the instance

*[Left: the M4 bar is the figure labeled in the MiniMax technical report; the two GB300 bars are read off its Figure 1; data from SemiAnalysis InferenceX](https://github.com/MiniMax-AI/MiniMax-M4) · [Right: estimated here](https://www.huawei.com/en/news/2025/9/hc-xu-keynote-speech)*

## 4. The Input Unit Price Is Low; the Cost per Task Is Not Always Low

M4's overseas API pricing is $0.80 per million input tokens, $3.10 per million output tokens, and $0.05 per million cached-input tokens; the domestic prices are RMB 5, 20, and 0.3. Table 1 compares the quotes of several peer models on OpenRouter on December 5, rounded to two decimal places. "—" means there is no quote of that kind.

| Model | The vendor's own quote (input / output, US$ per million tokens) | Lowest third-party quote (input / output, US$ per million tokens) | Number of provider endpoints |
| --- | --- | --- | --- |
| MiniMax M4 | 0.80 / 3.10 | — | 1 |
| Tencent Hy4 | 0.42 / 1.25 | 0.83 / 2.50 | 3 |
| Amazon Ergo | 1.00 / 3.00 | 0.85 / 2.65 | 11 |
| [Z.ai](http://Z.ai) GLM-5.4 | 1.40 / 4.40 | 1.20 / 4.00 | 7 |
| Kimi K3.1 Pro | 2.00 / 10.00 | 0.24 / 8.15 | 33 |
| DeepSeek V4.1 Flash | — | 0.05 / 0.20 | 32 |

By the vendors' own quotes, M4's input price is lower than Ergo's, GLM-5.4's, and Kimi K3.1 Pro's, but higher than Tencent's Hy4; its output price is higher than Hy4's and Ergo's and lower than GLM-5.4's and Kimi K3.1 Pro's. Against Hy4's vendor quote, M4's input price is about 1.9 times Hy4's and its output price about 2.5 times. DeepSeek V4.1 Flash has no official endpoint on OpenRouter, only third-party quotes, lower than M4 on both input and output. The other difference is the number of provider endpoints. The models in the table with third-party quotes have anywhere from three to more than thirty provider endpoints on OpenRouter (one company can run several), and Kimi K3.1 Pro goes as low as $0.24 / $8.15 per million tokens. The lowest third-party quotes are not all at the same quantization: Kimi K3.1 Pro's $0.24 / $8.15 comes from an FP4 endpoint, and of Hy4's $0.83 / $2.50, the DeepInfra endpoint is labeled FP8. MiniMax is M4's only provider; no third party resells it at a lower price.

The unit price is only one factor. The cost of a task also depends on how many tokens the model generates for it. Several third-party evaluations disagree with one another.

The third-party evaluator Arena announced on December 3 that on the Agent Arena Index, which is scored from real user sessions, M4 scored 1,194 points and ranked 17th of 77 models. Arena classifies M4 as an open model (its weights are not yet released), and it ranks first in that group. Hy4 scored 1,167 points and Kimi K3.1 Pro 1,146. Arena also gives the median cost per task: $0.35 for M4, 15% lower than Hy4's $0.41 and 73% lower than Kimi's $1.28. Later the same day, however, in a post about Amazon Ergo, Arena listed M4's cost per task as $0.47, without explaining the difference. At $0.47, M4 is 15% more expensive than Hy4. Ergo's cost per task is $0.28. The rank ranges Arena gives are wide: on the Agent Index M4's rank range is 10th to 26th. On the Coding Index, M4 scores 1,233 with an error range of plus or minus 75 points, within a range of 3rd to 30th. It outputs 141.5K tokens per task against a median across all models of 134.5K, and among the sub-scores it ranks 4th on task completion and 56th on Bash reliability.

Plotly (the company best known for its plotting library, which maintains its own model benchmark) compared five models on December 3 with its 43-question data-analytics benchmark. M4 passed 41 questions at a cost of $3.52 for one run, with 96% of its input tokens served from cache. Hy4 passed 42 at only $2.11. OpenAI's GPT-6.1 Sol passed all of them at $2.61. Plotly's board includes 63 models in all; M4's score ties for 10th, and its cost is the 34th lowest. Plotly also says it ran each model once, and that in repeat runs of other models scores moved by up to three points. By that margin, a gap of one or two questions does not show that the models differ.

Data from the third-party model evaluator Artificial Analysis show high token use. On its Intelligence Index, M4 scores 47, above the median of 43 for models in a similar price tier. Over the whole evaluation M4 generated 143 million output tokens, twice the median for its price tier, at an average of $1.74 per task.

One possible cause of the high token use is M4's defaults: its reasoning is always on and cannot be turned off, and the reasoning effort has five user-selectable levels, the default being the highest, max. Section 6.5.2 of the technical report gives results from low to max: on three benchmarks, the highest level uses about 1.5×, 1.9×, and 5.7× as many output tokens as the lowest. Of the third-party evaluations, Plotly states that it kept the provider's default level; Arena and Artificial Analysis do not state which level they used. The cost Plotly obtained is the one at the default level; at a lower level it drops, at the price of a lower score: moving from the highest level to the lowest cuts output tokens by a third to four fifths and lowers scores by 7 to 18 points. Which level Arena's and Artificial Analysis's numbers correspond to is not known.

OpenRouter's page shows a 97.1% cache hit rate for input tokens, billed at $0.05 per million tokens, so input has a low unit price. Whether a task's cost falls on input or output depends on the token counts. In tasks where output tokens are a large share, the cost falls mostly on output, and Hy4 and Ergo, with lower output prices, are cheaper. Plotly's run was the opposite: M4 used 29.8 million tokens in all, of which about 395,000 were output, and split by unit price about two thirds of the money went to input (estimated here).

Against the previous generation, M4 uses far fewer tokens. MiniMax M3.1 Flash also passed 41 questions in Plotly's benchmark, at a cost of $4.09 and a median of 185 seconds per question. M4 used 29.8 million tokens over the whole run; M3.1 Flash used 182.7 million, six times as many. M4's median was 50 seconds per question. The limitations section of the technical report also notes that M4 still has room to improve in how well it matches reasoning effort and token consumption to the difficulty of the task.

M4 has two cost advantages: a low input unit price, and far fewer tokens used than the previous generation. Its disadvantage is that, at the default settings, it generates more tokens than models in the same price tier. In Plotly's single-run data-analytics benchmark, its cost for the whole run is higher than Hy4's and GPT-6.1 Sol's.

![Left: questions passed against the cost of one run in Plotly's data-analytics benchmark. Right: score against median cost per task on Arena's Agent Arena Index](https://locsic.com/media/articles/minimax-m4-compute-constrained-inference/en-fig3-cost-score.png?locsic_rev=6833b2e5dc0b544d)

Left: questions passed against the cost of one run in Plotly's data-analytics benchmark. Right: score against median cost per task on Arena's Agent Arena Index

*[Data from Plotly and Arena, December 3](https://plotly.com/blog/minimax-m4-plotly-data-analytics-bench)*

## 5. The Public Version Has Reduced Cybersecurity Capabilities, and the Weights Are Not Yet Released

MiniMax says on its launch page that during development it observed M4 with three cybersecurity-related capabilities: breaking multiple modern cryptographic schemes that had no published attacks; uncovering a large number of previously unknown high-severity vulnerabilities in production-grade open-source code; and chaining multiple vulnerabilities to escape the sandbox, obtain host privileges, and launch attacks against company infrastructure. Because of these risks, some cybersecurity capabilities are reduced in the publicly released general-purpose version. A dedicated Cyber edition will be offered separately to security research institutions that meet compliance requirements.

The corresponding evaluation results in the technical report therefore do not apply to the public version. The evaluations in the report's two sections on automated cryptanalysis and real-world repository auditing used an internal cybersecurity checkpoint (a model version saved during training), as the report states in a footnote. MiniMax has not said which version it will release; this article infers that it will also be the reduced general-purpose version.

The weights themselves have not been released yet. The launch page says the weights will be released after internal and third-party safety evaluations are complete, which MiniMax hopes to finish in the next few weeks. The GitHub repository's front page says only that the weights will be released soon. MiniMax has not announced the license; Arena's leaderboard page lists its license as the MiniMax Community License. Amazon Ergo, released the same week, handles this differently: the weights are already downloadable, and the license sets a threshold: a Model as a Service business with revenue above $20 million in any consecutive 12 months must sign a separate written agreement with Amazon before it offers the model. According to a third-party account of the licenses, a Model as a Service business is one that gives third parties access to the model for inference or fine-tuning through an API or hosted endpoint, and the Kimi K3.1 Pro license has a threshold of the same amount. The public version of M4 has some cybersecurity capabilities reduced first, and the weights are to be released after the safety evaluations; the conditions in its license are not yet known.

Until the weights are released, open weights are only a promise, and the only way to use M4 is MiniMax's API. Besides the model itself, users also have to judge how far they trust MiniMax's service. OpenRouter previously reported that URLs in some requests were accessed after the requests had been processed.

MiniMax published a statement on the matter on November 24: some of those requests were forwarded directly from OpenRouter and some through other providers such as Novita, Streamlake, and Atlas Cloud, and all of them ended up at MiniMax's API; the URLs were accessed by MiniMax's own security programs. The sequence, according to the statement, was that the internal security monitoring system extracted URLs from the forwarded requests and recorded them in security logs; automated security programs then accessed some of them. Those included URLs from requests marked zero data retention, a label meaning the provider promises not to store request data. MiniMax says it has disabled the mechanism and deleted the records, and found no evidence that prompt content or model responses were disclosed to third parties.

As of December 5, MiniMax remained flagged "Provisional" as a provider on OpenRouter, meaning OpenRouter has not finished reviewing its security practices.

Two things now need to be assessed separately. Whether the API can be used depends on trust in MiniMax's service itself. Whether the weights are worth waiting for depends on the license terms and on how the reduced version performs on real tasks.

## 6. How the Key Numbers Were Measured

Table 2 lists how the key numbers in this article were measured and where they come from. The vendors' own figures, the estimates made here, and third-party measurements are labeled separately.

| Number | How it was measured | Source |
| --- | --- | --- |
| KV cache per token down to 1/4 of the previous generation | Against the previous MSA; all 68 layers | MiniMax launch page and technical report |
| Prefill and decode throughput at 4.48 and 8 times the previous generation | Attention kernels alone in FP8, against the previous MSA kernels; excludes the index branch and block selection | Technical report Section 3.1, vendor-measured |
| 1,589 tokens per second per chip | 100 tokens per second per user; Ascend 950DT; chip count, context length, and cache hit rate not stated | Figure 1 of the technical report, vendor-measured |
| Throughput on 950DT is 3 times that on GB300 | The 3× is M4 against the chart's Kimi K3.1 (taken here to be Kimi K3.1 Pro based on parameter count); M4 is on par with DeepSeek V4 Pro on GB300 (about 1,600 against 1,589, read off the figure); 100 tokens per second per user | Launch page; Figure 1(b) of the technical report; SemiAnalysis InferenceX |
| 950DT capacity and compute are 50% and 13% of GB300's | 144 GB against 288 GB of HBM, 4 TB/s against 8 TB/s; 2 PFLOPS against 15 PFLOPS of FP4 | Figure 1 of the technical report |
| An instance needs at least 34 chips | Estimated here from HBM bandwidth: about 16 users per chip, N chips sharing all expert weights, experts stored in FP4, each expert selected with equal probability, only weight-read time counted | This article |
| DeepSeek V4.1-Flash: about 8,800 tokens per second per chip on the 950DT, about 27,600 on the SM100 | 950DT at 100 tokens per second per user, SM100 at its leftmost point of about 108; 64 chips for decode on each; context of 131,072 tokens; speculative decoding; read off the charts | DeepSeek DeepInfer repository, November 28, 2026 |
| $0.35 per task | Arena Agent Index, median cost; $0.47 in a post later the same day | Arena posts, December 3 |
| Plotly: 41 questions, $3.52 | One run; default reasoning effort max; 96% of input tokens served from cache | Plotly benchmark, December 3 |
| 143 million output tokens | Over the whole Artificial Analysis Intelligence Index evaluation; price-tier median 71.1 million | Artificial Analysis |
| Reinforcement learning and evaluation take 30% to 40% of R&D compute | As stated on the launch page; the report gives reinforcement learning as 21% of pre-training compute | MiniMax launch page and technical report |

## Closing: Three Judgments

**M4 treats HBM capacity as the main design constraint, and what it saves is the KV cache that grows with the context.** The KV cache per token is down to one quarter of the previous generation, the full history can sit on SSD, and HBM goes mostly to weights, the index, and the blocks in use. The HBM bandwidth consumed at each step by reading expert weights and the index does not shrink. There is one more cost: content the index branch does not select is invisible to the model, and no quality data on that has been published. The design is worth adopting if the quality loss of sparse attention on long-context tasks is acceptable. Two things to watch next: third-party long-context retrieval evaluations once the weights are released, and the hit rates and latencies in the MFlashKV companion paper.

**An estimate based on HBM bandwidth shows that the "3× throughput on Ascend" figure is reachable, but only with an instance of at least 34 chips (estimated here), and the report does not disclose the serving configuration behind Figure 1.** The estimate assumes a 10 ms limit per step and counts only the time to read expert weights. At a 1M-token context, stored as the report specifies in FP4 and spread across all chips, reading the index alone takes about 40% of the 10 ms per step; where the index branch sits on a separate group of chips, this time is divided by those chips' share. This article therefore infers that the 1,589 figure was measured at shorter contexts; no data currently show whether it holds at long contexts. The 3× shows what MiniMax's model, inference engine, and the Ascend 950DT achieve together, not the efficiency of the Ascend chip itself. What to watch next is whether a third party publishes a re-test that states context length and instance size.

**M4 is cheap mainly in its input unit price, which by the vendors' own quotes is lower than most peers'.** Against the previous generation, it uses far fewer tokens. The cost of a task depends on how many tokens it generates and on how input and output split. Reasoning is always on and cannot be turned off, and the default effort is the highest level; both Arena and Artificial Analysis show its token use above the median, and in Plotly's single-run benchmark its cost for the whole run is higher than Hy4's. The effort has five user-selectable levels; lowering it saves tokens, and the score drops with it. What to watch next is whether MiniMax changes the default level or allows reasoning to be turned off, whether third-party evaluations re-test at lower levels, and what the license says when the weights are released.
