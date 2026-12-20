---
title: "1.6T Ethernet Standard Approved: Where the Supply Chain Stands, From Chips to End Customers"
date: 2026-12-13
source: https://locsic.com/thinking/802-3dj-1-6t-ethernet/
author: Phoenix Lee
license: CC BY-NC-ND 4.0
crawled: 2026-12-20
---

# 1.6T Ethernet Standard Approved: Where the Supply Chain Stands, From Chips to End Customers

> 原文：https://locsic.com/thinking/802-3dj-1-6t-ethernet/ · Phoenix Lee / Locsic.com · [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/)

---
![1.6T Ethernet Standard Approved: Where the Supply Chain Stands, From Chips to End Customers](https://locsic.com/media/articles/802-3dj-1-6t-ethernet/en-cover-site.png)

On December 9, 2026, the Standards Board of the IEEE Standards Association approved IEEE Std 802.3dj-2026. The standard raises Ethernet's per-lane speed from 100G to 200G and fills in the MAC (media access control) parameters for 1.6T. The previous generation, 800G, was standardized in 802.3df, approved in February 2024.

For the supply chain, the approval confirms what has already happened. Broadcom's 102.4T switch chip Tomahawk 6 began shipping in June 2025, and by June 2026 HPE's 64-port 1.6T switch had started shipping. On the optical side, InnoLight's 1.6T optical modules are already shipping and revenue is accelerating, Lumentum is shipping 1.6T in volume and Coherent has delivered it; these three companies' statements all come through the media. On Broadcom's December 9 earnings call, CEO Hock Tan said Tomahawk 6 is the only switch chip in its class shipping in volume and already deployed in large data centers.

Approval of the standard does not mean the whole supply chain falls into place at the same time. Four things move at different speeds: approval of the standard, shipment of 102.4T switches, delivery of 1.6T ports, and large-scale deployment by customers. The article covers what the standard settled, where demand comes from, and how far each company has progressed across five layers: chips, optical modules and cabling, systems, cloud providers, and other customers. The sources are company announcements, earnings-call transcripts, official blogs and media reports, with information as of December 13, 2026. For Broadcom's press releases and the earnings calls of Coherent, Credo and Semtech, what we read were Chinese translations, notes or media reports. Where a point rests only on second-hand reporting, the text says so.

## 1 What 802.3dj settled

The approval came during the IEEE Standards Board meeting in Dublin from December 7 to 9. John D'Ambrosia, chair of the 802.3dj Task Force, confirmed the result to the working group in a message. Converge Digest reported it on December 10; most of the standard's details in this section come from that report. The last vote before that was the third Standards Association recirculation ballot, in October, with 97% in favor and no new objections.

802.3dj is Amendment 13 to IEEE 802.3-2022. It was split off from the 800G project in November 2022 to move faster on the 200G-per-lane physical layer. The article lists five areas of the standard, with the optical interfaces limited to the 1.6T and 800G tiers:

- **MAC parameters for 1.6T.** The highest MAC rate before this was 800G.
- **200G-per-lane electrical interfaces.** These are used for chip-to-optical-module and chip-to-chip links, from 200GAUI-1 to 1.6TAUI-8, plus a 16-lane option, 1.6TAUI-16 (about 100G per lane).
- **Backplane and copper.** The chip-to-chip insertion loss of an 8-lane backplane link is no more than 40 dB at 53.125 GHz; twinax copper cable with 8 pairs per direction reaches at least 1 meter.
- **Optical interfaces.** The 1.6T tier defines two parallel single-mode fiber interfaces: 1.6TBASE-DR8 at 500 meters and 1.6TBASE-DR8-2 at 2 km, with 8 fiber pairs per duplex link, 8 fibers in each direction.
- **Optical interfaces added for 800G.** The 800G tier adds 200G-per-lane specifications, including 800GBASE-DR4 at 500 meters and 800GBASE-DR4-2 at 2 km, on parallel single-mode fiber with 4 pairs per duplex link, 4 fibers in each direction. The 800G tier also defines two options that use only one fiber per direction. One is wavelength division multiplexing, carrying 4 wavelengths in parallel, at 500 meters, 2 km and 10 km. The other is a single-wavelength 800G coherent interface (which modulates data on both the amplitude and the phase of the light) at 10 km, 20 km and 40 km.

Signaling uses PAM4 modulation at 106.25 GBd and 113.4375 GBd (GBd is the symbol-rate unit, 1 billion symbols per second). Extended-reach 200G-per-lane links use concatenated forward error correction: an outer RS(544,514) code and an inner Hamming(128,120) code. The figures for backplane, copper and the 800G optical interfaces are taken from the March 2024 project objectives, not from the final text of the standard.

Follow-up standards work is already scheduled. P802.3dv, at 400G per lane, was approved as a project in September 2026. The OIF (Optical Internetworking Forum) published CEI 6.0 on November 23; it is an implementation agreement for 224G electrical interfaces. An IEEE call for interest on 3.2T Ethernet is slated for January 2027, according to Converge Digest.

![What 802.3dj covers: the 1.6T MAC, 200G-per-lane electrical interfaces, backplane and copper, and the two 1.6T optical interfaces; the optical interfaces added for 800G appear only in passing on the figure's optical card (Figure 1; sources: IEEE P802.3dj objectives; Converge Digest)](https://locsic.com/media/articles/802-3dj-1-6t-ethernet/en-fig1-scope.png?locsic_rev=6b2ce1b862a0fd78)

What 802.3dj covers: the 1.6T MAC, 200G-per-lane electrical interfaces, backplane and copper, and the two 1.6T optical interfaces; the optical interfaces added for 800G appear only in passing on the figure's optical card (Figure 1; sources: IEEE P802.3dj objectives; Converge Digest)

## 2 Where demand comes from

Demand comes from east-west traffic between servers in AI training and inference clusters. In a blog post on July 21, 2026, NVIDIA explained that Ethernet was originally designed for north-south traffic in enterprise applications, while large-scale training and inference require thousands of accelerators to exchange data continuously. Collective communication, operations such as AllReduce that involve many nodes, generates high volumes of east-west traffic, often sent by many systems at the same time. NVIDIA says its Spectrum-X Ethernet delivers network efficiency of up to 95% in deployments of more than 100,000 GPUs and performance of up to 1.6 times that of general-purpose Ethernet. This is the company's own comparison, and it does not name the comparison product.

Cluster size determines switch capacity. On the December 9 call, Hock Tan said five US frontier model companies account for more than 80% of AI workloads. He said they bring out a new generation of custom accelerators every year and need more clusters as well as better chips. In an October blog post, Meta said its liquid-cooled network rack, IcePack, is designed for gigawatt-scale AI clusters. In the press release for its 102.4T switch chip T100, Marvell wrote that GPU racks are approaching 120 kW.

Market data points in the same direction. Dell'Oro's quarterly report, published in November, gives two numbers. One is that sales of AI back-end Ethernet switches more than doubled in the third quarter of 2026. The other is that shipments of 1.6T Ethernet switch ports passed 1 million in the first quarter of volume shipment, 2026 Q3. That is a count of ports shipped, not of ports with optical modules plugged in or of links that have been accepted. The same report also said Ethernet has begun to be deployed at scale in scale-up networks and is spreading faster than InfiniBand in scale-out networks. [c-fol.net](http://c-fol.net) quotes Dell'Oro analyst Sameh Boujelbene: past rate transitions usually took several quarters or even years to reach a million ports, and 1.6T crossed that threshold in its first quarter of volume shipment. In AI back-end Ethernet switch sales, Celestica and NVIDIA tied for first, Arista was third, and Cisco fourth. The growth came from four leading cloud providers, followed by AI model companies. Of the Dell'Oro figures above, the two headline numbers come from Dell'Oro's release; the rest come from [c-fol.net](http://c-fol.net)'s translation and SDxCentral's report of November 26, 2026.

## 3 The 102.4T chip shipped 18 months before the standard

For the 102.4T generation, products did not wait for the standard either: chips shipped in June 2025, the standard was approved in December 2026, and the gap is 18 months.

The chip layer came first: the previous-generation 51.2T chip, Marvell's Teralynx 10, was already in volume production in July 2024. According to [c-fol.net](http://c-fol.net)'s translation, on June 3, 2025, Broadcom announced that Tomahawk 6 had begun shipping; it is a single 102.4T chip supporting 100G and 200G SerDes (serializer/deserializer, the circuits on the chip that handle high-speed transmit and receive). On October 8, 2025, Broadcom announced Tomahawk 6-Davisson, a CPO (co-packaged optics, with optical engines packaged together with the switch chip) variant, also 102.4T (as reported by StorageReview). Cisco announced the 102.4T Silicon One G300 on February 10, 2026. Marvell announced the 102.4T Teralynx T100 on June 1, 2026. On July 21, 2026, NVIDIA announced that its Spectrum-6 switch system had entered what NVIDIA calls gigascale AI factories. The same blog post describes the scale as hundreds of thousands of connected GPUs.

The system layer's shipping confirmation came last, at most a year after the chips. In a technical article dated June 17, 2026, HPE wrote that its Juniper networking business (HPE Juniper Networking) had begun shipping the QFX5250-64OE-L, a 64-port 1.6T switch; the switch was announced on December 3, 2025. It delivers 102.4T from a single Tomahawk 6, is fully liquid-cooled and is 2OU (an OCP rack height unit) tall. Arista announced the 7060XE7 series on June 9, 2026, a year after Tomahawk 6 began shipping, with availability planned for 2026 Q4 and 2027 Q1. Cisco's first G300 systems were already shipping, according to a Converge Digest report dated October 12, 2026.

The first optical module deliveries came ahead of the systems: according to Sina Tech in August 2025, Coherent had delivered 1.6T and recognized revenue in the quarter ended June 30, 2025. Volume shipments were concentrated in 2026, around the time systems began shipping: Lumentum began volume shipments of 1.6T in FY2026 Q4; in its results for 2026 Q3, InnoLight said 1.6T revenue accelerated further; Eoptolink says 1.6T has entered large-scale ramp-up; Accelink says it has delivered 1.6T in volume. The InnoLight and Eoptolink statements are [China.com](http://China.com)'s finance-channel reports based on company announcements and investor exchanges (for Eoptolink's ramp-up remark, the report does not say which announcement it came from); the Accelink statement is from a Changjiang Daily report reposted on the Wuhan Municipal Data Bureau website; Lumentum's comes from media reports.

![Shipment dates for chips, systems and optical modules, and the standard's approval, February 2024 to December 2026 (Figure 2; sources: company announcements, earnings-call transcripts, official blogs and press reports; dates are by the month of the event or the report)](https://locsic.com/media/articles/802-3dj-1-6t-ethernet/en-fig2-timeline.png?locsic_rev=e84b9219cc9d585c)

Shipment dates for chips, systems and optical modules, and the standard's approval, February 2024 to December 2026 (Figure 2; sources: company announcements, earnings-call transcripts, official blogs and press reports; dates are by the month of the event or the report)

The industry also lined up an interoperability demonstration before the standard was approved. On September 9, the Ethernet Alliance announced that it would hold a live multi-vendor interoperability demonstration at ECOC 2026, the European Conference on Optical Communication, on September 21–23, covering 400G, 800G and 1.6T, with plans including 1.6T links built with 224G SerDes and link training; we did not find reporting from after the show. The companies named as participants are Amphenol, Cisco, HPE, Huawei, Hyper Photonix, Keysight, MultiLane, Synopsys, TE Connectivity, Teledyne LeCroy, VeEX and Wilder Technologies. In the Ethernet Alliance's outlook of December 2, John D'Ambrosia is quoted as saying, "In 2027, we will see the mass deployment of 802.3dj technologies." Converge Digest reads this as pointing to pre-standard 200G-per-lane switches, optical modules and test equipment already shipping into hyperscale AI networks.

The standard matters in two ways. First, in Converge Digest's analysis, approval removes a concern for hyperscale customers: until now they had to qualify 102.4T switches, 224G SerDes chips and 1.6T optical modules with no approved standard to work from. Second, for products whose shipments are not yet confirmed, the standard is a fixed target; the Arista 7060XE7 and the three systems from the switch maker Micas fall into this group.

## 4 The difficulties of 200G per lane

Doubling the speed per lane concentrates the difficulty in three places: the reach of electrical signals, power consumption, and the supply of upstream components.

The first difficulty is that the reach of electrical signals is shrinking. The symbol rate rose from 53.125 GBd for 100G lanes to more than 106.25 GBd, and the reach of passive copper cable became shorter. Vendors use active cables to extend reach. On December 8, 2026, Marvell announced an AEC (active electrical cable, with retimer chips at both ends). The cable reaches 9 meters at 800G and 6 meters at 1.6T on 25AWG wire, and 12 meters at 800G and 9 meters at 1.6T with the link-extension feature enabled. The product is sampling, with full availability planned for 2027 Q1. According to [c-fol.net](http://c-fol.net)'s report of its earnings call, when Semtech reported earnings on November 23, 2026, it said the first hyperscale cloud customer had deployed 1.6T active copper cables based on Semtech's linear-equalizer design. These are ACCs: active copper cables that use linear equalization at both ends rather than retimers.

The second difficulty is power consumption. In the T100 press release, Marvell gave two figures. Switching and networking devices account for 15% to 25% of the total power of an AI rack. T100's typical power is below 1000 watts, up to 25% lower than competing products, which Marvell did not name. By the industry's common account, the DSP (digital signal processor) in an optical module is one of the main sources of power consumption; in a design article published in October 2026, Tencent listed the DSP's added cost and power as a trade-off of moving to 224G. There are three ways to reduce optical-module power consumption, all related to the DSP:

- **LPO (linear pluggable optics)** removes the DSP from the module and has the SerDes on the switch chip drive the module directly. Arista says the 7060XE7, with LPO support, can reduce interconnect power by about 60%. This is the company's claim, and it gives no baseline for the comparison.
- **NPO (near-package optics)** places the optical engine on the board next to the switch chip, which shortens the electrical link; the optical engine is maintained at the module level, but module and fiber pigtail come as one unit, so replacement is less convenient than with a pluggable module. In an NPO switch design article dated October 15, 2026, Tencent said that removing the DSP cuts system power by about 1000 watts. Huawei says its NPO system, the XH9300-EN series announced on December 9, 2026, reduces interconnect power by 40% and forwarding latency by 26%.
- **CPO** has no pluggable module and therefore no DSP in a module. This gives the shortest electrical link. NVIDIA says its Spectrum-X Photonics has power efficiency of up to 5 times that of conventional pluggable optical modules, with the laser count cut to one quarter.

The third difficulty is the supply of upstream components: the bottlenecks are 200G-per-lane EMLs (electro-absorption modulated lasers, a key light source for 1.6T modules) and indium phosphide capacity. In FY2026 Q4, Lumentum said that 200G-per-lane EMLs already accounted for more than 25% of EML revenue. This comes from third-party notes on the call that Odaily relayed. The company is expanding two indium phosphide wafer fabs in Japan and has signed a three-year substrate supply agreement with AXT.

According to 10jqka's Chinese call notes, on its November 4, 2026 call Coherent said indium phosphide had been one of the constraints over the past year to year and a half. Internal indium phosphide capacity has now doubled year over year, a quarter ahead of plan. The company reiterated that capacity will more than double again from that level by the end of 2027; substrates and other key inputs are locked in. On the same call, Coherent also disclosed a long-term agreement with a leading AI company, worth about $20 billion over five years and anchored on 400 mW continuous-wave (CW) lasers while covering higher-level complete solutions, with revenue ramping from 2028. CW lasers are also built on indium phosphide wafers (the notes relayed by Odaily discuss them alongside Coherent's 6-inch indium phosphide wafers), so the agreement is another source of demand for that capacity. Consolidation is also under way upstream: on November 1, 2026, Marvell signed an agreement to acquire Lumentum in an all-stock transaction, with closing targeted before the end of 2027.

Analysts are more cautious than D'Ambrosia's outlook. Tom Hollingsworth of the analyst firm Futurum argued in an August 2026 article that going from 800G to 1.6T is not a simple doubling of bandwidth, and that switches need to be closer to the GPUs. Gartner's October 2026 AI hardware outlook expects large-scale adoption of 1.6T to take one to three years even in AI data centers and supercomputers. Both come second-hand from a Hardware Busters report (December 12, 2026); we did not read either original article.

## 5 Layer by layer: who has progressed how far

The tables below go layer by layer: one table for each of the first four layers, and a list for other customers. The Status column keeps the vendor's or the report's wording wherever possible, and every cell has a source and a date. Fiscal quarters are given as each company reports them, not by calendar year. Where no public information was found, the table says so.

### Chips

The chip layer is furthest along. Among 102.4T switch chips, Broadcom's Tomahawk 6 is shipping in volume, the first Cisco G300 systems are shipping, and NVIDIA's Spectrum-6 has its first customers. Marvell's T100 is sampling, and Marvell says the ramp may not start until around the end of 2027, with 2028 more significant; Broadcom's CPO chip, Tomahawk 6-Davisson, had begun shipping and was being sampled to early customers as of October 2025, and for its shipping status since then we found only second-hand reports.

| Vendor | Product | Status | Source and date |
| --- | --- | --- | --- |
| Broadcom | Tomahawk 6, 102.4T | Volume shipment | Shipment announced 2025-06-03 ([c-fol.net](http://c-fol.net) translation); per the 2026-12-09 earnings call, deployed in large data centers |
| Broadcom | Tomahawk 6-Davisson, 102.4T CPO | Shipping begun; sampling to early customers | 2025-10-08 press release (relayed); a second-hand report says the Tomahawk 6 family went into volume production in March 2026 with the CPO variant a small share; Micas's 1RU (one rack unit) system planned for volume production in 2027 Q1 |
| Broadcom | Tomahawk 7, 200T | Roadmap | 2026-12-09 earnings call: launch at the end of 2027 |
| Broadcom | Taurus BCM83640, 400G-per-lane optical DSP | Sampling | 2026-03-11, ServeTheHome report |
| Cisco | Silicon One G300, 102.4T | First systems shipping; silicon available for sampling | Announced 2026-02-10; Converge Digest, 2026-10-12, says first systems are shipping and silicon is available for sampling |
| Cisco | Silicon One G302, 51.2T, 32 1.6T ports | Planned to ship before the end of 2026 | Converge Digest, 2026-10-12 |
| Marvell | Teralynx 10, 51.2T | Volume production | 2024-07-25 press release |
| Marvell | Teralynx T100, 102.4T | Sampling | Announced 2026-06-01; says sampling begins this quarter; 2026-12-01 call: ramp may start only around the end of 2027, and 2028 will be more significant |
| Marvell | Ara, 3nm 1.6T optical DSP | Shipping in high volume | 2026-03-12 press release |
| NVIDIA | Spectrum-6, 102.4T | First customers named | 2026-07-21 blog; CoreWeave, Microsoft, Nebius, Oracle, SpaceXAI and Tesla are on the first-customer list |
| NVIDIA | Spectrum-X Photonics (CPO) | In production, per NVIDIA | 2026-05-31 press release |
| NVIDIA | Quantum-X Photonics Q3450-LD (CPO, InfiniBand) | Lambda has deployed this 144×800G system | 2026-11-16 NVIDIA blog |
| Credo | 200G-per-lane optical DSP | First revenue already recognized in 1H FY2027 | 2026-12-01 earnings call, Zhitong Caijing's Chinese write-up |
| Semtech | GN1834D TIA (transimpedance amplifier, used in 1.6T) | Company says it is gaining share | 2026-11-23 earnings call, [c-fol.net](http://c-fol.net) write-up |
| Centec | Next-generation high-end switch chip, capacity not disclosed (51.2T was mentioned in the investor's question) | In development, no timetable given | 2026-12-09 investor Q&A |

Notes on three of the statuses:

- **Davisson: "shipping" and "sampling".** Going by the verbatim excerpts kept on file, the first sentence of Broadcom's press release says shipping has begun, and the paragraph on availability says the device is being sampled to early-access customers and partners (the press release itself is blocked on Broadcom's site and was not read). This article records the status as "shipping begun; sampling to early customers"; systems using this chip are planned for volume production in 2027 Q1 (see the systems table).
- **T100: "available" and "sampling".** Marvell's press release headline says "available", but the body says "sampling begins this quarter", so this article records it as sampling; on its December 1 call the company said customer feedback is strong and the ramp may start only around the end of 2027, and 2028 will be more significant.
- **Centec.** Asked in a December 9 investor Q&A whether its 51.2T high-end switch chip had been taped out, Centec said only that development and market introduction are on schedule, and gave no timetable.

Broadcom, Marvell, Coherent and Credo do not break out revenue from 1.6T-related products in their results, so the revenue figures below show the size of AI demand as a whole, not revenue from 1.6T. Broadcom's AI semiconductor revenue was $22.3 billion in FY2026 Q4, up 245% year over year, of which custom accelerators (XPUs) were about $16.7 billion, three quarters of the total. Marvell's revenue was $3.155 billion in FY2027 Q3, up 52% year over year, with the data center business up 75%. Coherent's revenue was $2.37 billion in FY2027 Q1, up about 50% year over year, with data center and communications accounting for 82%. Credo's revenue was $540 million in FY2027 Q2, up 101.5% year over year; it shipped about 1 million active cables in the quarter, and its largest customer accounted for about 50% of revenue. Coherent's and Credo's figures come from Chinese notes and write-ups from 10jqka and Zhitong Caijing.

### Optical modules and cabling

At this layer most of the major vendors in China and elsewhere are already shipping; the differences are in customers and upstream components.

| Vendor | Status | Source and date |
| --- | --- | --- |
| InnoLight | 1.6T shipping, revenue accelerating | 36Kr, 2026-12-10 (shipment); 2026 Q3 results ([China.com](http://China.com) finance channel, 2026-11-25) |
| Eoptolink | 1.6T in large-scale ramp-up | [China.com](http://China.com) finance channel, 2026-11-25 (which does not say which announcement the remark came from) |
| Accelink | 1.6T delivered in volume | 2026-11-02 Changjiang Daily, reposted on the Wuhan Municipal Data Bureau website |
| HGTECH | 1.6T linear solution under test at a leading overseas AI company | [ifeng.com](http://ifeng.com) research-note digest relaying a Guohai Securities note, 2026-10-30 |
| Coherent | 1.6T delivered, ramping with multiple customers | Sina Tech, 2025-08 (delivery in the quarter ended 2025-06-30); 2026-11-04 call, 10jqka's Chinese notes |
| Lumentum | 1.6T in volume shipment, on schedule | FY2026 Q4 call, third-party notes relayed by Odaily |
| Credo | ZeroFlap optical module qualified at four customers; first revenue from 1.6T active optical cables targeted in FY2028 | 2026-12-01 earnings call, Zhitong Caijing's Chinese write-up |

According to [China.com](http://China.com)'s finance channel on November 25, InnoLight's revenue for the first three quarters of 2026 was RMB 69.547 billion, up 178.13% year over year, and Eoptolink's was RMB 31.850 billion, up 92.97%. Neither company has disclosed the amount or share of 1.6T revenue. On December 10, 36Kr reported LightCounting's 2025 ranking: InnoLight and Eoptolink are the world's first- and second-ranked optical transceiver suppliers, Accelink is fourth, and Chinese companies hold seven of the top ten places.

Upstream components are concentrated among a few suppliers. According to the same 36Kr article, the high-end optical communications DSP market is dominated by Broadcom and Marvell, and Chinese vendors still lag in high-speed DSP performance and customer design-ins. Chinese vendors are catching up in silicon photonics and light sources: InnoLight's self-developed silicon photonics chips are in volume use, and Eoptolink's self-developed photonic integrated circuits have entered small-volume production. Yuanjie Semiconductor's CW lasers are shipping in volume, and Shijia Photonics' 100 mW CW DFB laser chips are shipping in volume. According to Zhitong Caijing's Chinese write-up, on its call Credo described another route: using silicon photonics to cut the laser count. Its silicon photonics design lets an eight-channel DR8 module use only two lasers, 75% fewer than an EML design.

For the 102.4T generation, public information shows only one CPO deployment at scale, at Lambda; NVIDIA calls it the world's first large-scale CPO deployment. In a blog post on November 16, 2026, NVIDIA wrote that Lambda uses NVIDIA's CPO switches to connect more than 10,000 GB300 GPUs; in testing, network latency dropped about 4% at rack scale and up to about 10% at pod scale (a pod is a deployment unit of several racks), with throughput the same as pluggable optical modules. Among systems using Broadcom's CPO chip, Micas has given a volume-production date of 2027 Q1. Two vendors have published NPO designs: Tencent has released a design article for an NPO switch, and Huawei has announced NPO systems; neither has disclosed deployment scale.

### Systems

At the system layer the differences are in port configuration and shipping status. The same 102.4T chip can be built as 128 800G ports or as 64 1.6T ports. The first can use the 800G optical modules already shipping in volume. Systems of both configurations have been announced; HPE explicitly says its 64×1.6T system has begun shipping, and Cisco's two sources, read together, describe the same situation.

| Vendor | Product | Status | Source and date |
| --- | --- | --- | --- |
| HPE Juniper Networking | QFX5250-64OE-L, 64×1.6T, liquid-cooled | Shipping begun (announced 2025-12-03) | 2026-06-17 technical article says shipping has begun |
| Cisco | N9364F-SG3 (G300), 64 ports of 800G/1.6T | Report says first G300 systems are shipping | 2026-02-10 press release; Converge Digest, 2026-10-12, says first systems are shipping |
| Arista | 7060XE7 series, 64×1.6T and 128×800G | Two air-cooled 64×1.6T systems planned for 2026 Q4 availability; one liquid-cooled 64×1.6T and one 128×800G in 2027 Q1 | 2026-06-09 press release |
| Micas | Three Tomahawk 6 systems | 128×800G and 64×1.6T planned for volume production in 2026 Q4; CPO system in 2027 Q1 | OCP 2026, StorageReview report |
| NVIDIA | Spectrum-6 series (SN6810, 128×800G) | First-customer list published | 2026-07-21 NVIDIA blog (first-customer list); SDxCentral report (which gives the SN6810 as 128×800G) |
| Edgecore | AIS1600-64O, 64×1.6T | Announced | Converge Digest, 2026-12-07 |
| Huawei | CloudEngine XH9330-128EO, 128×800GE; XH9300-EN NPO series | 128×800G system announced; no system with 1.6T ports found in public sources | 2026-12-09 news |
| H3C | S9828-128EP, 128×800G | Announced | 2025-08-22 news |
| Tencent | 102.4T NPO switch, 128×800G optical interfaces | Design article published; deployment scale not disclosed | 2026-10-15 |

HPE and Cisco are in the same position: 64 ports, up to 1.6T per port, first systems shipping, and neither company's sources say which modules are actually plugged in (HPE's article also says the ports can be configured down to 800G and below). The table covers branded vendors only; for ODMs such as Celestica, Accton, Quanta and Wistron we found no first-hand information, even though the Dell'Oro ranking cited in Section 2 puts Celestica tied with NVIDIA for first. One lead we could not verify: a Hardware Busters article says Dell is shipping switches for 1.6 Tb/s fabrics, and we found no first-hand source for it. For Arista's air-cooled 64×1.6T systems, we did not find confirmation that they have shipped.

Among Chinese vendors, the 102.4T systems announced by Huawei and H3C both have 128 800G ports. In the NPO switch design article published on October 15, 2026, Tencent's switch is also 128×800G, and the article says the platform can be upgraded in place to 204.8T. The 102.4T systems from ZTE and Ruijie Networks are mentioned only in investor-forum posts, with no official source, so they are left out of the table.

For network operating systems, the publicly disclosed configurations are these: all three Micas systems run SONiC (an open-source network operating system); Volcano Engine's switch operating system is also based on SONiC; HPE's QFX5250 runs Junos OS Evolved; and Meta's IceCube runs the in-house FBOSS. We did not find a first-hand record of the SONiC community version's support status for 102.4T platforms such as Tomahawk 6.

### Cloud providers

| Customer | Situation | Source and date |
| --- | --- | --- |
| Meta | IceCube switch 102.4T, 128×800G. Two versions, using Broadcom Tomahawk6C and NVIDIA Spectrum-6 respectively, both running FBOSS | 2026-10-12 engineering blog |
| AWS | Self-developed 102.4T switch with 1.6T per port not yet deployed at scale | ServeTheHome, 2026-10-14 |
| Microsoft | Among the first adopters of Spectrum-6; working with Arista on 1.6T Ethernet interfaces; Cisco's 51.2T P200 already in production | 2026-07-21, 2026-06-09, 2026-10-12 |
| Oracle, CoreWeave, Nebius | Among the first adopters of Spectrum-6, per NVIDIA | 2026-07-21 |
| Lambda | Uses CPO switches to connect more than 10,000 GB300 GPUs; NVIDIA says it is the world's first large-scale CPO deployment | 2026-11-16 |
| Alibaba Cloud | Cisco's 51.2T P200 used in its self-developed routers, running SONiC | Converge Digest, 2026-10-12 |
| Volcano Engine | 102.4T self-developed switch in service | 2026-02 |
| Google, xAI, OpenAI, Tencent, Baidu, Huawei Cloud | No public statements on 1.6T Ethernet found | No public information found |

Meta has announced its 102.4T switch, IceCube. On its back-end network, FPF (Flattened Planar Fabric), each GPU connects to 8 switches over 8 100G links, and the switch front panels are 800G.

ServeTheHome's October 14 article says that when it visited the AWS networking lab a few weeks earlier, AWS was deploying 12.8T switches at scale, with 400G per port; 51.2T switches were being deployed in large numbers, with 800G per port. The 102.4T system reaches 1.6T on each OSFP port with 224G PAM4 SerDes, and AWS said it will roll it out over the coming quarters and years.

In February 2026, Volcano Engine announced that its self-developed 102.4T switch was in service, supporting GPU clusters of the 100,000-GPU class; public sources likewise list 128×800G ports.

### Other customers

- **Telecom operators.** In June 2026, China Mobile published the list of winning-bidder candidates for a centralized procurement of RoCE (a protocol that carries remote memory access over Ethernet) switches. The program is titled "2026 to 2027 RoCE Switch Centralized Procurement", runs for one year and covers an estimated 1790 units. The packages cover three specifications, from 12.8T to 51.2T, including 760 units of the 51.2T high-end product. Five companies are on the list: Huawei, ZTE, H3C, Ruijie Networks and Cloudnine Information Technologies (CNIT). The report's wording is "12.8T, 400G up to 51.2T, three specifications". This is the first time a telecom operator has centrally procured RoCE switches at the group level. According to a Tonghuashun analysis dated November 13, 2026, China Mobile's 1.6Tb/s trial sent a single-wavelength 1.6Tb/s signal over backbone fiber; this is separate from 1.6T Ethernet.
- **Interoperability testing.** Huawei is on the participant list the Ethernet Alliance published in September for its ECOC 2026 interoperability demonstration.
- **Research networks, supercomputing centers, finance, overseas operators.** We did not find public information on these customers trialing 1.6T Ethernet. "No public information found" does not mean the product or the statement does not exist.

![By the public information found for this article, five layers: furthest along near the chips, furthest behind near the end customers (Figure 3; source: tables in Section 5)](https://locsic.com/media/articles/802-3dj-1-6t-ethernet/en-fig3-readiness.png?locsic_rev=090a7fa6cf75aef8)

By the public information found for this article, five layers: furthest along near the chips, furthest behind near the end customers (Figure 3; source: tables in Section 5)

## How the key figures are measured, and where they come from

| Figure | How it is measured | Source |
| --- | --- | --- |
| AI back-end Ethernet switch sales more than doubled | 2026 Q3; the measure is sales, not units shipped; the text we read does not say what the comparison is against | Dell'Oro quarterly report release (also reported by [c-fol.net](http://c-fol.net) and SDxCentral) |
| More than 1 million 1.6T ports | 2026 Q3, which Dell'Oro calls the first quarter of volume shipment; this is a count of ports shipped, not ports with modules plugged in or links accepted; the text we read does not say how a port is counted (a port actually running 1.6T, or capacity converted), and at 64 ports per system the total is roughly 15,600 systems | Dell'Oro quarterly report release (also reported by [c-fol.net](http://c-fol.net) and SDxCentral) |
| Network efficiency up to 95%, performance up to 1.6× | NVIDIA's comparison of Spectrum-X with general-purpose Ethernet; both are upper bounds; the comparison product is not named | NVIDIA blog (company claim) |
| Interconnect power down about 60% | Arista's figure for interconnect power on the 7060XE7 with LPO; no baseline given | Arista press release (company claim) |
| Power efficiency up to 5×, lasers cut to one quarter | NVIDIA's comparison of Spectrum-X Photonics with conventional pluggable optical modules; test conditions not given | NVIDIA press release (company claim) |
| System power down about 1000 watts | Comparison given in Tencent's 102.4T NPO switch design article, against a conventional pluggable switch; no specific model named | Tencent design article (company claim) |
| More than 10,000 GPUs | Number of GB300 GPUs Lambda connects with CPO switches; latency down about 4% (rack scale), up to about 10% at pod scale, same throughput | NVIDIA blog, reporting Lambda's tests |
| T100 typical power below 1000 watts | Typical power given by Marvell; says up to 25% lower than competing products, which it does not name | Marvell press release (company claim) |
| Network takes 15% to 25% of rack power | Marvell's estimate of the share for an AI rack | Marvell press release |
| 200G-per-lane EML more than 25% of EML revenue | Lumentum FY2026 Q4; share within EML revenue | Third-party earnings-call notes, relayed by Odaily |
| Approximately $20 billion long-term agreement | Coherent's five-year agreement with a leading AI company; revenue starts in 2028 | Coherent 2026-11-04 call, Chinese-language summary |
| Large-scale adoption takes one to three years | Gartner's October 2026 expectation for AI data centers and supercomputing | Second-hand from Hardware Busters; original not read |

## Conclusion

The findings come down to four judgments.

- **The standard confirms what has already happened.** The chip, system and optical-module layers were already shipping before the standard was approved (the optical-module shipments come through media reports), and the standard gives buyers a common interoperability baseline. This holds for products that are already shipping; for products whose shipments are not yet confirmed, such as the Arista 7060XE7 and Micas's CPO system, the standard is the target they will follow.
- **1.6T ports on the front panel have only just begun to be delivered.** In public information, systems in service or deployed are all 128×800G or below: Volcano Engine's system in service is 128×800G and AWS's live network tops out at 800G; the system Meta has announced is also 128×800G. Among announced systems, 64×1.6T and 128×800G coexist, and the systems announced by Chinese vendors are all 128×800G. Among the branded vendors we checked, HPE explicitly says 64×1.6T shipping has begun; Cisco's two sources, read together, describe the same situation: the N9364F-SG3 has 64 ports of 800G/1.6T, and a report says the first G300 systems are shipping. For both, the sources do not say which modules are actually plugged in; Arista's and Micas's 64×1.6T systems are planned for 2026 Q4 to 2027 Q1; AWS's 1.6T-per-port system is not yet deployed at scale. Dell'Oro's "1 million 1.6T ports" counts ports shipped by switch vendors, and what we found is what branded vendors say publicly about their shipping status. The two differ in at least one respect: Dell'Oro's ranking includes ODMs such as Celestica (tied with NVIDIA for first), for which we found no first-hand information. We found no public information on how far shipped ports have progressed toward having modules plugged in and links accepted.
- **Demand is concentrated in a few customers.** Growth is driven by four leading cloud providers and AI model companies. Volcano Engine has its 102.4T switch in service, with 800G ports, and the highest specification in the operator procurement is 51.2T.
- **Upstream components have been a constraint for the past year or more.** 200G-per-lane EMLs and CW lasers are supplied by a few companies such as Lumentum and Coherent, and indium phosphide substrate supply is concentrated in a few upstream vendors; this article found only one example, AXT. On its call, Coherent said indium phosphide had been one of the constraints over the past year to year and a half; a third-party recap summed up Lumentum's component (laser) and systems (1.6T modules and OCS) businesses as constrained by supply, not demand. The picture is changing: Coherent reached its indium phosphide capacity target a quarter ahead of its original plan and has locked in substrates and other inputs; if EML and indium phosphide capacity keeps arriving ahead of vendors' plans, the constraint from upstream supply will ease. Marvell's planned acquisition of Lumentum is one example of upstream consolidation.

Four things to watch: whether Arista's air-cooled 7060XE7 ships on schedule in 2026 Q4; whether Micas's CPO system reaches volume production in 2027 Q1; when AWS's 102.4T switch enters large-scale deployment; and whether Dell'Oro's next quarterly report explains how 1.6T ports are counted. The first two check progress on the system side; the last two check the pace on the customer side and the counting method.
