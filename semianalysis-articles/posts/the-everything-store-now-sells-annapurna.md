---
title: "The Everything Store Now Sells Annapurna Silicon"
subtitle: "AWS Re:Invent 2026 Wrap, Amazon Enters the Low Latency Arena with Trainium3SR, Trainium4, Graviton5, Ergo"
date: 2026-12-04
source: https://newsletter.semianalysis.com/p/the-everything-store-now-sells-annapurna
crawled: 2026-12-05
authors: ["Myron Xie", "Afzal Ahmad", "Wega Chu", "Julien Martin-Prin", "Kimbo Chen", "Clara Ee", "Dylan Patel"]
tags: []
audience: only_paid
paywalled: true
---

# The Everything Store Now Sells Annapurna Silicon

**AWS Re:Invent 2026 Wrap, Amazon Enters the Low Latency Arena with Trainium3SR, Trainium4, Graviton5, Ergo**

> ⚠️ 付费订阅文章：以下正文为公开可见的预览部分，在付费墙处截断，并非全文。/ Paid post: only the publicly visible preview portion is archived; the body is truncated at the paywall.

Amazon continues to build impressive momentum in its internal hardware and silicon portfolio. We first noted this in our Trainium2 deep dive, where we said that Amazon is “on a path to eventually providing a competitive custom silicon in training and inference on the chip, system, and the software compiler/frameworks level”.

A year later, Amazon was well on its way along this trajectory, with us calling Trainium3 the Amazon Basics TPU.

Now on the heels of this year’s Re:Invent, Amazon has finally proven itself. Trainium3 is now on InferenceX and is demonstrating superior performance per dollar versus GB300. Meanwhile, the results of our micro-benchmarking validate Annapurna’s design philosophy behind the Trainium microarchitecture: a chip built from the ground up for ML workloads.

This comes at an important time for Amazon and the Annapurna group that is behind all the silicon. Amazon is pushing to sell its silicon externally on a merchant basis, not limiting it to renting the chips out via AWS. This was first confirmed in Amazon’s Q3 2026 earnings call where CEO Andy Jassy said sales of Trainium3 externally will happen next year. [This all stems from Amazon’s reorg in December 2025 where Annapurna, Amazon’s internal silicon group, was placed under a separate organization led by Peter DeSantis.](https://www.aboutamazon.com/news/company-news/andy-jassy-peter-desantis-amazon-leadership-update) This organization reports directly to Amazon CEO Andy Jassy, rather than AWS CEO Matt Garman. This means Annapurna is treated as a separate organization with a distinct P&L outside of AWS. We think Amazon can make a strong case for selling these chips on a merchant basis, not only Trainium but also Graviton CPUs. Amazon’s merchant silicon competitors are charging huge markups, providing Amazon a huge opportunity. As Jeff Bezos famously said, “your margin is my opportunity.”

In this article we will go through the key hardware announcements at Re:Invent 2026 and more importantly share details that Amazon has not yet disclosed. This includes the newest entrant into the SRAM chip arena: Trn3SR, more on Trainium4 and the system and network architecture. Finally we share the latest on Graviton5, and behind the paywall we share our analysis on why Graviton5 has a big external customer opportunity.

## Amazon Ergo

First, let’s start with Amazon throwing its hat in the ring for the open frontier model race. At Re:Invent, Amazon Frontier Model Research (FMR) released their open-weights model, Amazon Ergo. Amazon Ergo is a 1.1-trillion parameter Mixture-of-Experts (MoE) model. Quick facts below:

- Model size: 1.1T total, 55B active
- MoE configuration: top-8 activated out of 256 routed experts + 1 shared expert
- Attention configuration: GQA; sliding-window attention to global attention = 3:1

Amazon Ergo’s model architecture is very conservative. It employs no architecture innovations since DeepSeek R1 (January 2025), such as massive activations research (attention sink, gated attention), residual connections research (hyper-connections, attention residuals), and many more. That said, we applaud Amazon FMR’s restraint from trying fancy architectures and its focus on getting data pipelines correct.

Two designs stood out from the architecture: the FFN experts and the gated residual stream. SwiGLU is the de-facto FFN design for open models since LLaMA and remains until today. However, Ergo employs ReLU^2, a design popularized by [Keller Jordan’s NanoGPT speedruns](https://x.com/kellerjordan0/status/1845865702579921318) and Nemotron models. ReLU^2 mostly offers system performance benefits. Computationally, ReLU^2 is `max(0, x)**2`, and its simplicity allows kernel fusion and activation sparsity optimizations. Compared to SwiGLU, ReLU^2 also saves an additional gated projection computation and weights. Despite the benefits, no open frontier model uses ReLU^2 as of writing.

Like most conservative model architecture designs, Ergo applies normalization liberally to stabilize training and make quantization easier. In addition to per-head QK normalization in attention, Ergo uses a variance-preserving residual gate on top of Sandwich Norm. The gate aims to preserve the statistical properties of the output residual stream `new_h` through applying [Bienaymé’s identity](https://en.wikipedia.org/wiki/Bienaymé%27s_identity), and since both input `x` and input residual stream `h` satisfy the requirements of the identity, `new_h’s variance` is preserved.

![](https://substack-post-media.s3.amazonaws.com/public/images/68d5e5d4-a177-44ed-91ad-ff7480b4b83e_1920x1260.png)
*Source: vLLM*

## Trainium3SR

A new addition to the Trainium family has arrived and was one of the biggest surprises of this year’s Re:Invent. However, this wasn’t a surprise to us or our [Accelerator Model](https://semianalysis.com/accelerator-hbm-model/) subscribers as we previewed this new system to subscribers in early October.

Trainium3SR is an SRAM-based low latency decode chip. Amazon now joins Cerebras and Nvidia Groq in the fast inference arena.

![](https://substack-post-media.s3.amazonaws.com/public/images/0e7d0eb7-9b12-4e9a-8e80-fb4563b983fe_1527x814.png)
*Source: Amazon, SemiAnalysis*

Each Trn3SR package packs a whopping 4GB of SRAM, which sets the record for most SRAM except for wafer scale Cerebras. This is almost an order of magnitude more than the Nvidia Groq LP30 which only has 500MB per chip. Increasing capacity per chip reduces the number of pipeline stages required to fit and run inference on a given model, thereby lowering latency. Annapurna achieves this by packing in 4 reticle-sized TSMC N5 dies in an MCM package, whereas the LP30 is only a single monolithic reticle-sized die. In addition, much more die area is dedicated to SRAM cells versus compute, with each chip only having around 1PF of FP4 compute. This is a good tradeoff as low latency decode is very rarely compute limited. Using N5 with no CoWoS and HBM allows Annapurna to sidestep some of the key supply chain bottlenecks and be able to ramp volume quickly for the chip. However, it is still bottlenecked at the system level by conventional DDR5 server DRAM, which is an important component.

![](https://substack-post-media.s3.amazonaws.com/public/images/3fde754f-77a3-4ef5-b7df-412e4e51c172_1570x679.png)
*Source: Amazon*

With around 400TB/s of SRAM bandwidth per chip, unsurprisingly Amazon can show results that are very fast! Amazon showed that Trn3SR can serve 1.1T Ergo 1.0 at 2,200 tokens/s/user, 5x the speedup if just served on Trn3 alone. Of course these numbers don’t mean much without knowing the context length and things like if it’s single turn or multi-turn. The speed Trn3SR could achieve for a workload that is representative of a modern agentic task would probably be a fair bit lower.

This compares to what has been measured for Cerebras for a 1T class model: hitting 981 tokens/s/user for Kimi K2.6. This was a single turn request with a very small sequence length of only 10,000:500 input:output tokens, which is also very far from an agentic workload.

![](https://substack-post-media.s3.amazonaws.com/public/images/cec50cab-ae74-4c6d-a8f5-eadb79b95703_2048x878.png)
*Source: Artificial Analysis*

In Cerebras’s favor, this was with CS-3. The new CS-4 offers double the bandwidth per wafer, which should result in a dramatic speedup. However, Cerebras also required around 20 wafers to serve Kimi K2.6, which goes back to the point that these tokens are very expensive!

### Trainium3SR Decode

Before we go over the entire Trainium3SR system, it is important to contextualize how Trn3SR is used for inference. The Trainium3SR is a dedicated decode chip, with prefill completed on an HBM-based Trainium server. The Trainium3SR is intended to be paired with Trainium3, but is compatible with Trainium2 and future generations of Trainium.

Each prefill server shards the KVCache it generates by layer and pushes it over EFA into a DDR5 DRAM pool in the Trn3SR compute sleds.

The Trn3SR chips pull it into SRAM when they are free. The model itself is pipelined across Trn3SR chips, with each group of chips holding a contiguous set of layers, so tokens flow stage to stage across sleds and, for large models, across racks.

Trn3SR runs in two modes. In UltraSpeed mode it runs the entire decode. In UltraEfficient mode it runs attention-FFN disaggregation (AFD), similar to how Nvidia pairs Groq LPX with Rubin. See our deep-dive on the Groq LPX for more. The MoE layers run on Trn3SR and the global-attention layers, with their long-context KVCache, run on HBM-based Trainium3. Unlike LPX, Trn3SR also keeps the windowed-attention layers, which need only a small, bounded KVCache, so only about one in four layers goes back to Trainium3.

### Trainium3SR System

Trainium3SR reuses many of the elements of the existing Trainium3 PDS air-cooled rack. What’s new is the Trn3SR compute sled while everything else is reused, including the NeuronLink switch trays, the backplane, and the management nodes and power delivery. Reusing the existing rack accelerates time to market: with most of the parts already qualified and in production, it minimizes system bring-up time. This is classic Annapurna in terms of aiming for speed to market and deployment.

One Trn3SR rack can hold up to 16 2U Trn3SR compute sleds, with 4 1U NeuronLink switch trays, as well as 2 head node trays that contain a dual socket Intel Xeon CPU host.

![](https://substack-post-media.s3.amazonaws.com/public/images/92b9d311-010c-4042-8522-fa5cc3aafb44_1270x1513.png)
*Source: Amazon, SemiAnalysis*

As the Trn3SR sled is what’s new about the system, let’s examine it closely.

![](https://substack-post-media.s3.amazonaws.com/public/images/ad9f6ab6-f2b5-428d-89b6-09bc867ab716_1201x1315.png)
*Source: SemiAnalysis*

Each sled holds 8 Trn3SR packages, totalling 32GB of SRAM per sled. This approaches the 44GB of SRAM per WSE-3 wafer. There is one 1.6T Nitro v7 NIC, 4 canisters of CXL controlled DDR5 DRAM and 2 tiers of PCIe Gen6 switches. There are retimers near the backplane, and these are used to retime the signal from the row of Trn3SR chips that is further away from the backplane. There are no retimers on the switch tray side, which is unchanged from Trainium3, and none on the Nitro or CXL links. We will go through what each of these components is used for.

![](https://substack-post-media.s3.amazonaws.com/public/images/4b3569e1-1d47-435a-9b0c-2ea6ecbec209_1441x1633.png)
*Source: SemiAnalysis*

Starting off with the chips, each Trn3SR has multiple PCIe6/NeuronLink v3 datapaths. The chips within the tray connect with each other to form a mesh network. Then there are lanes that go through the backplane to connect the NeuronLink switches, which connect the chips across sleds within the rack. Finally, there is a path to the first tier of 4 Astera Labs Scorpio 48L PCIe switches, which connect the accelerators with the other elements of the tray to form a single “slice.” One “slice” consists of 2 Trn3SR chips, one PCIe switch, one DRAM canister, and 400G of the Nitro v7 NIC, with 4 slices being present in each sled.

Therefore, the lane budget of each PCIe switch can be allocated as: x16 to 2 Trn3SR chips (or x8 to each), x8 to the EFA NIC which gets to 400G bandwidth per slice, and x16 to one DDR5 canister, and finally, x8 as an uplink to the second tier PCIe switch. We believe that the second tier of PCIe switches, which sit just above the EFA NIC, takes in 2x8 from 2 of the first tier PCIe switches, and then connects to the CPU head nodes via the management module.

### EFA

Next is the role the Nitro EFA NICs play. EFA has 2 key jobs in a Trainium3SR:

1. **Prefill to decode:** The Trn3 (or Trn2 as EFA is backwards compatible) prefill server first generates the users’ KVCache, and transfers it to the Trn3SR through the EFA fabric. The prefill server is responsible for sharding the KVCache so that the relevant KVCache per layer is sent to the sled that holds the layer. The EFA NIC on the Trn3SR side then sends this KVCache directly to the DRAM pool where it can be staged.
2. **Between decode:** EFA is used to send activations through a model that is pipelined across multiple racks. As a full rack holds 128 Trainium3SR chips which is 512GB of SRAM, this is just below the capacity needed to fit the weights of a 1T parameter model, which would need roughly 530GB at FP4. As even a 1T model needs 2 racks, a multi-trillion-parameter-class model would span several racks even before KVCache is counted. The cross-rack connections are over EFA rather than NeuronLink as the AECs Trainium uses for existing cross-rack NeuronLink connections do not have the reach to access multiple other racks via switches. NPO is necessary to enable cross-rack connections which will come in the future once ready.

Annapurna believes that this 400G of EFA per slice is over-provisioned for the above tasks, but the 1.6T Nitro-v7 was chosen over a cheaper older generation NIC to minimize latency, which Amazon claims is only 3.6 microseconds with one switch hop. We will be publishing a newsletter deep dive on EFA in the coming weeks for those who want to learn more about the EFA fabric.

### The DRAM pool

The pool of commodity DDR5 DRAM on each sled is a key enabler of the system. Each sled carries four DRAM canisters, each with one Astera Leo CXL memory controller with an x16 link split as two x8 halves with each half feeding its own DDR5 channel. The capacity is two orders of magnitude larger than the sled's SRAM, implying a few terabytes of DDR5 per sled, or several hundred gigabytes per slice. Depending on the exact DRAM modules used, capacity per sled could be between 2-4TB.

The pool does three things:

1. **It decouples prefill timing from decode timing.** If prefill writes KVCaches straight into SRAM, the decode chip would have to reserve SRAM space for the incoming request and then wait for the network transfer to finish. Even on the best EFA network there is jitter and tail latency, and during this time, the SRAM, the most expensive resource in the system, would sit idle. Instead, prefill writes into DRAM, which is large and cheap enough that nobody has to coordinate who is sending what or whether there is space. The SRAM chip only pulls the KVCache once it has completed decode on the previous microbatch and is free to work on it. For multi-turn agentic workloads, the KVCache stays in the local pool instead of being recomputed at the prefill stage every turn.
2. **It turns KV transfer into a push instead of a pull.** In a standard disaggregated setup, the decode node pulls the KVCache from the prefill node. Trainium3SR serves so many prefill workers that pulling would make the decode side do all the orchestration for hundreds or thousands of sources. This would be too demanding on the Trn3SR server as it has limited resources to perform this orchestration. Amazon flips it so that the prefill worker, which knows the model's layer layout and which sleds hold which layers, shards the KVCache by layer and pushes each slice over EFA directly into the right sled's pool. A semaphore follows immediately after each KV write and lands in the Trainium3SR chip. When the chip sees the semaphore and has a free slot, it pulls the KVCache from the pool and the request enters the pipeline. [Support for KV push from prefill to decode was added to NIXL around six months ago for this reason](https://github.com/vllm-project/vllm/pull/35264).
3. **It swaps users in and out at millisecond scale.** With a deep pipeline and many microbatches, the decode replica serves far more users than fit in SRAM at once. When a user finishes generating, at the end of a turn or a tool call, the KVCache is evicted back to the pool and another user's context is loaded into the SRAM. This swap takes on the order of a millisecond or less. Doing it from local DRAM avoids sending KVCaches back over the network, which would be lower bandwidth, higher power consumption, and higher jitter. The decode engine also prefetches the next user's KVCache while it processes the current microbatch, so the load is hidden behind computation (therefore keeping the Trn3SR’s utilization high) so long as the DRAM pool can refill a sled's SRAM KV space within the time each user stays resident. This suits long reasoning and coding outputs, but for short-turn agentic loops the chips are more likely to stall by waiting on the DRAM or holding idle users in SRAM.

This is different from how competing systems approach KVCache, and seems to be the most reasonable solution to the problem of how to fit ever-growing context sizes into an inherently memory constrained architecture.

Groq LPX keeps KVCache on the GPU side. In Nvidia's AFD design, attention, which is stateful, runs on Rubin GPUs with the KVCache in HBM, while the stateless FFN and expert layers run on LPUs. In the system there is up to 256GB of DDR5 behind each tray's FPGA. This is used to hold draft models for speculative decoding, or KVCache if the whole decode runs on LPX, but the LPUs reach it through the FPGA bridge rather than having it on their own fabric.

Cerebras keeps decode on the wafer and relies on very high SRAM bandwidth and pipelining across wafers. There is no external DRAM used for the working set, so KVCache needs to also fit on the wafer.

### Trn3SR’s Decode Pipeline

Similar to how Cerebras deploys large models, Trainium3SR maps a model onto chips as a pipeline. However, each layer in the pipeline is sharded across various chips with tensor parallelism. Cerebras cannot effectively shard a single layer across multiple wafers with tensor parallelism due to its limited off-wafer bandwidth.

Each sled, or group of chips within a sled, holds a contiguous set of layers and the KVCache for those layers. Tokens enter the first stage, flow through every stage in order, and output tokens come out at the end. The pipeline can be multi-rack too, which is necessary for large trillion parameter models. For multi-rack pipelines, the activations are passed over to the next rack via EFA, which does result in slightly more latency than the intra-rack stages.

![](https://substack-post-media.s3.amazonaws.com/public/images/fa0d390f-3292-4301-82d4-15696dcfc66a_2048x1133.png)
*Source: Amazon*
![](https://substack-post-media.s3.amazonaws.com/public/images/ffd4ee08-9508-4c3c-8b8a-684d62f57586_2048x1111.png)
*Source: Amazon*

In Amazon’s example mapping, each pipeline stage is four chips running tensor parallelism across the chips, with two pipeline stages per sled. Stage 0 holds the embeddings, stages 1 through 8 hold two transformer layers each, and stage 9 holds the LM head. The pipeline runs from rack 0 into rack 1 and back. For each stage, the tensor parallel width is sized to hold the weights for its layers plus the KVCache for every in-flight user, and Amazon picks the smallest TP width that fits the maximum batch size while meeting the interactivity target. Smaller microbatches mean lower latency per stage.

Stage-to-stage hops inside a rack run over PCIe through the NeuronLink switch trays at under 1µs. Hops between racks go over EFA at 3.6 to 10µs depending on the number of switch tiers in between. A hop to the next rack happens once per rack the model spans, and only occasionally between racks that are further apart. There is no cross-rack NeuronLink in this generation, though this will come in future generations once NPO is readily available.

Amazon uses tensor and pipeline parallelism as the primary strategies, not expert parallelism. As SRAM chips hit the roofline at low batch sizes due to very high memory bandwidth, a given batch would only activate some of the experts. In addition, the main draw of expert parallelism is it increases the arithmetic intensity and allows more tokens generated per unit of memory bandwidth. This is important in HBM-based chips that are more bandwidth limited, but not for SRAM-based chips that have abundant memory bandwidth. Expert parallelism also adds router traffic between experts, which costs more latency than the pipeline.

If models are deployed on Trn3SR as a fixed pipeline, why bother with the NeuronLink switches? Why not just have direct point to point links between the trays to reduce BoM cost and avoid the latency of a switch hop? There are 2 reasons for this. First is redundancy: if a chip or sled fails, switches can route around the failed node but direct links can’t. Second, a switched topology is a better solution when a layer needs to be sharded across more than one sled, as switches facilitate high bandwidth communications between any two chips with fewer hops.

## Trainium3SR vs Groq 3 LPX and Cerebras

![](https://substack-post-media.s3.amazonaws.com/public/images/1872beca-957c-47fa-af57-631760fcbe62_1706x1380.png)

*Source: Amazon, Nvidia, Cerebras, SemiAnalysis*

Trainium3SR arrives into a market with two other key SRAM-based decode competitors at scale: Nvidia's Groq 3 LPX, built on the LP30 chip Nvidia obtained through its $20B Groq licensing deal, and Cerebras' wafer-scale CS-3 and CS-4 systems. We have long questioned the economics behind Cerebras’s architecture, and now Amazon, who is or was a Cerebras customer, appears to question it too.

In March, Amazon and Cerebras announced a multiyear partnership to deploy CS-3 systems in AWS datacenters for Bedrock, with Trainium handling prefill, the wafer handling decode, and the two linked over EFA. Trainium3SR provides Amazon an in-house solution that is more economical, without carrying many of the issues of Cerebras’s wafer scale architecture. The Trainium3SR announcement was overshadowed by the Nvidia Cerebras partnership announcement on the same day, which is mostly a nothingburger as we explained to our institutional clients. However, ironically the Trainium3SR announcement was the more impactful one for Cerebras, as it signals that Amazon no longer needs Cerebras for fast decode.

In terms of how Trainium3SR compares with Nvidia Groq, there are a few standout things. First is the dramatically larger amount of SRAM per chip and rack compared to the LPX. We will see how future generations of the LPU can address this by pushing packaging technology to achieve a dramatic increase in SRAM per chip. Second, Amazon’s DRAM pool can handle KVCache effectively, whereas Nvidia avoids attention layers being decoded on the LPX. Nvidia’s design choices therefore push customers to implement AFD, which carries some issues. For a refresher on the Nvidia Groq LPX system, see our primer from GTC 2026.

Last is TCO. Like the rest of Amazon’s silicon portfolio, we expect Amazon to have driven down the Trainium3SR BOM cost as low as it can go by pushing a hard bargain with suppliers. AWS internally only pays BOM cost compared to an Nvidia customer that has to pay a 70%+ gross margin for the LPX system which is a considerable cost advantage. There is a lot of room for Amazon to price the system at a reasonable margin that undercuts Groq pricing. We will have a full BOM analysis of the Trn3SR rack in our upcoming [AI Hardware and Components Model](https://semianalysis.com/ai-hardware-and-components-model/). Please contact our sales team at [sales@semianalysis.com](mailto:sales@semianalysis.com) to register your interest and find out more about the launch.

## Trainium4

Now let’s go to Trainium4. The actual Trainium4 details announced were sparse. There was an update to headline chip specs and a tease of the chip being up to 1,152 scale up world size. The limited information is due to it being still early for Trainium4, with the chip not even taped out. This time last year at Re:Invent 2025, Trainium3 was taped out with initial wafers being processed at TSMC. There aren’t even pictures or visuals, but we have shared the package design and Trainium4 floorplan to [SemiAnalysis Accelerator Model](https://semianalysis.com/accelerator-hbm-model/) subscribers. Contact [sales@semianalysis.com](mailto:sales@semianalysis.com) if you want to learn more about Trainium4.

![](https://substack-post-media.s3.amazonaws.com/public/images/44a8c10d-970f-4d6a-be99-f231309545b0_2048x989.png)
*Source: Amazon*

In terms of the specs, Trn4 peak FP4 compute is now 10x higher than Trainium3, which is an upgrade from the initial preview of a 6x improvement when Trn4 was first previewed at last year’s Re:Invent. A significant part of this improvement over the year came from AI: The Annapurna team used Opus to find 30% better energy efficiency, improving PPA. AI supporting chip design is well and truly here as we first saw with OpenAI’s Jalapeño, and it is spreading.

![](https://substack-post-media.s3.amazonaws.com/public/images/a14bfa92-a122-4cc1-853c-c739be5c1c70_1527x798.png)
*Source: Amazon, SemiAnalysis*

Other specs remain the same with 5x memory bandwidth, 2x memory capacity and 2x the NeuronLink bandwidth through upgrading to a PCIe 7 based PHY. This means Trn4 will initially have 8 stacks of HBM4 12-hi. However, to get to 5x memory bandwidth exactly implies 12Gbps pin speeds, which we don’t believe HBM4 can reach. The maximum is around 11Gbps for Samsung’s HBM4, so in reality it is closer to 4.6x memory bandwidth. However, we also understand that Amazon is ordering HBM4E 8-hi for the Trn4 timeline so it’s possible there could be 2 versions. This would boost bandwidth and could even bring the memory bandwidth improvement to more than 5x. However, this brings down capacity slightly to 256GB instead of 288GB, as the stack height decrease is more than offsetting the HBM4E die density increase. You can read more about the trend of decreasing HBM stack heights here.

While Amazon isn’t showing any of the system at Re:Invent, we will share some of the details here. We are launching our [AI Hardware and Components Model](https://semianalysis.com/ai-hardware-and-components-model/) very soon. Model subscribers will be the first to receive updates on AI server architecture across the major platforms. Email [sales@semianalysis.com](mailto:sales@semianalysis.com) to register your interest and learn more!

There will be 2 main system designs. The first version is the NL72x2 Teton Big Max which is purely copper-based. This comes before Teton Big Max Plus, a 16 compute rack system that comes when NPO (Near Packaged Optics) is ready.

## Teton 4 Big Max: Copper Version

![](https://substack-post-media.s3.amazonaws.com/public/images/91d80e83-3b3d-4418-9cad-9157c258d72a_2048x1890.png)
*Source: SemiAnalysis*

The first roll out of the Trainium4 rack is known as the Teton Big Max. The Teton Big Max rack consists of 18 compute trays and 10 switch trays, with 9 compute trays at the top and 9 at the bottom (9-10-9). This brings the total Trainium4 packages per rack to 72, matching the Teton 3 Max (the liquid-cooled Trainium3 UltraServer). As with Teton 3, cross-rack AECs, now PCIe 7, are used to connect two rack units under a scale up domain forming a scale up size of 144.

![](https://substack-post-media.s3.amazonaws.com/public/images/80cfa00f-f8ae-41b0-8199-112c8bd434b1_2048x1752.png)
*Source: SemiAnalysis*

For the compute tray, the biggest change concerns the PCB and flyover cable architecture, while the other features are upgraded yet maintain similar architecture. With 4 Trainium4 packages per JBOG tray, each Trainium4 (Maverick) sits on one Maverick PCB board. We expect AWS to use the Si-Fly connector from Molex, licensed from Samtec, with flyover cables for the cross rack copper connections. There will be one Si-Fly connector per Trainium4 on each Maverick board. The Si-Fly connector will later be used for the NPO modules, whereas it is likely for the cross rack AEC connection in the first version.

So, why does AWS go back to the flyover cable design when they have been the first to adopt and advocate for the cableless design in the past? Running 128G PCIe 7 signals through the UBB will be challenging, especially when your signal is going cross rack.

With the flyover cable with Si-Fly and the design of the compute tray still in flux, AWS may not have gotten completely rid of PCB UBB yet. It may adopt a hybrid solution where flyover cable and UBB both exist. The UBB will be an HDI board with EM-896k2, which is an M9 grade CCL using LDK2 glass. We have talked more about the PCB spec of Trainium4 to institutional subscribers in our [TPCA takeaways note](https://semianalysis.com/institutional/tpca-2026-conference-note/).

![](https://substack-post-media.s3.amazonaws.com/public/images/3c7c5ca5-5061-47dd-9405-498d632faf8a_1860x1857.png)
*Source: SemiAnalysis*

Given some of the connections are over PCIe 6 just like Trainium3, the links between Trainium4, Graviton5, and the k2v7 Nitro card can be driven over PCB. Also, with one Si-Fly connector per Trainium4, this is likely dedicated for the cross rack copper connection. Therefore, we have a hybrid architecture where most links are over UBB PCB and the cross rack copper connection is via Si-Fly flyover cables.

Another big feature of the compute tray is the PCIe contents: retimers, switch, and gearbox. As Trainium4 upgrades to PCIe 7 from PCIe 6, retimers are needed to ensure signal integrity across the backplane. Retimers are also likely added before the flyover cables. PCIe switches are used for local scale up links and k2v7 links similar to Trainium3 topology. The gearboxes are used to convert PCIe 7 signals to PCIe 6 signals for Graviton and k2v7. The PCIe content is from Astera Labs, who just announced the latest PCIe 7 Aries 7 portfolio.

In the supply chain, AWS is using the Trainium3 package to validate the Trainium4 design. Mariana-XL places two Trainium3 (Mariana) packages on one PCB board. Mariana-XL board with 2 Trainium3 packages simulates the Maverick board with 1 Trainium4 package.

## Teton 4 Big Max “Plus”: Optical Version

The second version of the Trainium4 system is known as the Teton 4 Big Max “Plus”, which will roll out half a year after the first version. This will be an all optical version using NPO modules via Si-Fly connectors. For this version, each compute tray will have two Trainium4, and there will be 36 compute trays in a rack, making up to 72 Trainium4 per rack. The scale up switch will be in its own independent rack connected over optical links. The system will have 16 compute racks in total making up to a scale up system of NL1152. We will go over the scale up network topology in the scale up section below. There is also a hidden optical connector beneficiary we will disclose in our [AI Networking](https://semianalysis.com/ai-networking-model/) and [AI Hardware and Components Model](https://semianalysis.com/ai-hardware-and-components-model/).

## Trainium4 Scale-Up Networking

Trainium3SR uses EFA when a packet crosses the rack boundary. With Trainium4, Amazon can keep that hop on NeuronLink. We expect two variants of Trainium4 rack, one on copper and one on NPO. While the copper version limits the scale-up domain to two 72-chip racks, the NPO variant scales to 1,152 active chips. Trainium4 NPO should use mostly PCIe 7 as the interconnect protocol, but Amazon also announced an NVLink Fusion option, and both should be running over a PCIe gen7 PHY.

### Teton Big Max: Trainium4 on copper

For Teton Big Max, each chip has 160 scale-up lanes, with 64 lanes to connect to the other chips on the tray, 80 connecting to the backplane and 16 to connect to the matching chip on the adjacent rack. This gives each Trainium4 chip about 2 Tbps in each direction across the rack pair before the protocol overhead.

On the backplane, each Trainium4 chip connects to the ten switches with 8 lanes per switch, summing up to 80 physical lanes, of which 16 are reserved for redundancy. With a 320-lane PCIe gen7 switch, one switch can take 8 lanes from the 36 chips, consuming 288 lanes per switch. Covering all 72 chips in the rack takes 2 planes of 10 switches each per rack. To bring this down to 1 switch plane per rack, Amazon needs to use a 576-lane PCIe gen7 switch which should come mid-cycle.

![](https://substack-post-media.s3.amazonaws.com/public/images/e3c1ed69-eeed-4c3b-ac10-7a2e5f49acec_2048x1007.png)
*Source: Amazon, SemiAnalysis AI Networking Model*
![](https://substack-post-media.s3.amazonaws.com/public/images/6dcffb43-7c43-4a9a-bb85-e290b1ee2436_2048x1007.png)
*Source: Amazon, SemiAnalysis AI Networking Model*

### Trainium4 on NPO

While AEC reach limits the scale-up domain to 2 racks, optics extends NeuronLink to 16 compute racks. The optical version of Trainium4, called Teton Big Max Plus, changes where the lanes go. Each compute tray should have two Trainium4 chips connected to each other with 32 electrical lanes. The remaining 128 active lanes are sent to four 32-lane optical engines sitting next to the package.

At 128G per lane, that gives each chip roughly 16 Tbps bandwidth in each direction across racks, or 8 times the cross-rack bandwidth of the copper version. The fiber is overprovisioned with 144 lanes per chip, 16 of those being spares for redundancy. With one lane from each chip to each switch in its plane, this gives us 144 switches per plane.

At NL288, one plane of 320-lane PCIe gen7 switches is sufficient. However, starting with NL576, the scale-up domain needs either 2 planes of 320-lane switches or one plane of 576-lane PCIe gen7 switches. With the 320-lane switches configuration, each chip on the tray connects to a different plane, which means that the packet must go through the other chip on the tray to reach a chip connected to the other plane. With the 576-lane configuration, all chips are connected to the same plane and any pair can communicate through one switch.

At NL1152, the 1,152 active chips are split evenly across two planes of 576-lane PCIe gen7 switches with 576 chips per plane, and this is where the higher radix earns its place. Splitting the 1,152 chips across four planes of 320-lane switches leaves two disconnected pairs of planes in this tray design.

![](https://substack-post-media.s3.amazonaws.com/public/images/fcaccc52-9bad-4d3b-ad19-fda6991cbf5c_2048x939.png)
*Source: Amazon, SemiAnalysis AI Networking Model*
![](https://substack-post-media.s3.amazonaws.com/public/images/4ec09147-15a8-49b1-b107-ae5e02e3e8aa_2048x939.png)
*Source: Amazon, SemiAnalysis AI Networking Model; diagram shows 1,152 active chips*

## Graviton5 Expansion

![](https://substack-post-media.s3.amazonaws.com/public/images/23653a82-fe2a-40e1-9767-594749da2910_2048x1152.png)
*Source: Amazon*

Alongside its AI silicon, Amazon expanded the Graviton5 EC2 portfolio to 13 instance families, adding storage-optimized (I9g and I9ge, with up to 45 TB and 120 TB of third-generation Nitro SSDs), network-optimized (C9gn), and high-memory (X9g, X9gd, and high-frequency X9gdz) instances to the existing M9g(d), C9g(d), R9g(d), and T9g families, which launched earlier in 2026.

Earlier this year, we covered Graviton5, with its 192 Arm Neoverse V3 cores at a fixed 3.3 GHz, 192 MiB of shared L3 cache across a 10×14 CMN-S3 mesh, 64 lanes of PCIe 6.0, and 12 channels of DDR5-8800. Graviton5 consists of 4 compute dies, each with 48 cores, totaling almost 2 reticles of leading-edge TSMC N3 silicon per package.

X9gdz is AWS’s pitch to capture commercial electronic design automation (EDA) workloads. Chip design flows, such as RTL simulation, place-and-route (P&R), static timing analysis (STA), and physical verification, traverse massive irregular netlist and layout graphs that fit poorly in caches, and scale poorly across many threads, often hitting diminishing returns past 8-32 cores per job. These workloads need high single-thread performance, high memory bandwidth, and L3 cache per active core as well as terabytes of RAM to keep full-chip databases in memory and fast local NVMe scratch storage. Synopsys, Cadence, and Siemens price licenses per core or job slot, penalizing slow cores even further. Standard Neoverse V3 cores, in contrast, are built for area and power efficiency rather than the highest frequencies, topping out at only 3.3 GHz across C9g, M9g, R9g, and X9g.

![](https://substack-post-media.s3.amazonaws.com/public/images/a7a469e6-0707-4b40-9c1c-1ded476496d0_2048x1152.png)
*Source: Amazon*

On X9gdz instances, Graviton5 reaches 3.75 GHz, 14% higher than the baseline, by disabling half the cores per socket. Halving the core count doubles memory bandwidth per core and likely L3 cache per core, while memory capacity per core remains the same as X9g(d) at 16 GiB/core at 1536 GiB total versus X9gd’s 3072 GiB.

![](https://substack-post-media.s3.amazonaws.com/public/images/4b73b9ee-4cd2-4ca7-8b98-680ecb11f834_2048x1152.png)
*Source: Amazon*

Amazon reports 29% faster logic simulation, 17% faster STA, 5% faster P&R, and >2% faster signoff against the comparable X8aedz instance powered by AMD EPYC Turin-HF at 5 GHz across all cores; all the while claiming to lower cost and power. Attaining this lead over x86 has been a long time in the making. Annapurna has spent years using Graviton for designing and taping out Trainium, Graviton, and Nitro chips pushing Synopsys, Cadence, and Siemens to optimize their EDA tools for Arm.

However, this comparison uses AMD’s Zen 5 Turin silicon, launched in 2024. X9gdz is entering preview against a last-generation x86 baseline right as Zen 6 Venice arrives. Venice-HF offers up to 5.3 GHz across 96 cores per socket with 384 MiB of L3 cache and 16 channels of DDR5-8000 or MRDIMM-12800. Combined with Zen 6’s IPC gains, higher memory bandwidth and cache, a Venice-based successor will likely reclaim the EDA lead across the board, and pull well ahead in many more workloads.

![](https://substack-post-media.s3.amazonaws.com/public/images/2a54fa5e-0cab-40f0-ba26-680ad1055fcc_2048x1152.png)
*Source: Amazon*

C9gn is the only standalone Graviton5 family paired with Amazon’s new 1.6 Tbps Nitro v7 card and fifth-generation Elastic Fabric Adapter (EFA). Every other Graviton5 instance remains on Nitro v6. Amazon shares the 1.6 Tbps card across two 192-core Graviton5 sockets with 16 PCIe 6.0 lanes each. Unlike C8gn, where 600 Gbps of customer traffic was allocated across two 96-core Graviton4 sockets, each Graviton5 socket in C9gn receives 800 Gbps of bandwidth, of which the customer can use 600 Gbps, and the remaining 200 Gbps is reserved for storage and system traffic. Amazon claims up to 50% higher packet-processing performance and 2× internet-gateway bandwidth over C8gn for network appliances such as virtual firewalls and proxies, while the larger instances also expose EFA5 for low-latency caching layers and AI data orchestration.

Now, behind the paywall we will go through why we think Graviton is an attractive product to external merchant customers, as well as the benefits of Amazon’s RNG network.

## The Graviton Merchant Silicon Opportunity
