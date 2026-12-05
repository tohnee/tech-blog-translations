---
title: "No Red Flags: Jensen Is Back, But Things Have Changed"
subtitle: "Mr. Huang, Meet Washington! GPU Smuggling Undeniable, Implications of the BIS IFR, More Legislation On The Way (RASA, MATCH), China’s Response, and Future Predictions"
date: 2026-12-04
source: https://newsletter.semianalysis.com/p/no-red-flags-jensen-is-back-but-things
crawled: 2026-12-05
authors: ["Jordan Nanos", "Dylan Patel", "Simi Sherman", "Chaim Eisenberg", "Sagar Kumathe", "Jeremie Eliahou Ontiveros", "Doug", "Nigel Chiang"]
tags: []
audience: only_paid
paywalled: true
---

# No Red Flags: Jensen Is Back, But Things Have Changed

**Mr. Huang, Meet Washington! GPU Smuggling Undeniable, Implications of the BIS IFR, More Legislation On The Way (RASA, MATCH), China’s Response, and Future Predictions**

> ⚠️ 付费订阅文章：以下正文为公开可见的预览部分，在付费墙处截断，并非全文。/ Paid post: only the publicly visible preview portion is archived; the body is truncated at the paywall.

During every technological revolution there is a point where the government wakes up and starts to pay attention. For AI, we have now reached that point. Silicon Valley and Washington DC are going to become closer, and it’s time to see if the two are going to get along or clash. The sovereignty debate over AI is increasing, and Jensen’s congressional hearing is one in a long lineage of large tech companies called in front of Congress for a public shaming (“[Senator, I’m Singaporean](https://www.youtube.com/watch?v=J1uzxZ8-D2s)”. “[Congressman, iPhone is made by a different company](https://www.youtube.com/watch?v=wmuROTmazco)”, etc.). This is just the first time it’s been a semiconductor company.

And now while Jensen is back in the chair, **the status quo is not coming back**. Policy decisions have been made and the US has begun escalating. The Intelligence War has begun. It’s clear that Congress has real concerns about Chinese chip smuggling and access, while the supply chain and capital markets are putting the brakes on anything related to China.

In our [previous article on Jensen’s “resignation”](https://newsletter.semianalysis.com/p/nvidia-and-the-world-without-jensen), we stated that **our data shows more than 1.5GW of Nvidia chips, which are restricted, still ultimately ended up in China**.

In this article we will walk through some of that data in more detail, as well as the policy changes that the US has enacted since Jensen was ousted, with more on the way. We will discuss how these policies impact the US vs China competitive landscape on three levels: chips, fabs, and AI models. We will also destatuscribe the initial response from China, and behind the paywall, we will make some predictions about what comes next.

# GPU Smuggling Is Undeniable

As we have [maintained](https://newsletter.semianalysis.com/p/2025-ai-diffusion-export-controls-microsoft-regulatory-capture-oracle-tears) for [years](https://newsletter.semianalysis.com/p/fab-whack-a-mole-chinese-companies) at [this point](https://newsletter.semianalysis.com/p/huawei-ascend-production-ramp), and continue to reiterate to our [Accelerator Model subscribers](https://semianalysis.com/accelerator-hbm-model/), the supply chain numbers don’t add up. For as long as SemiAnalysis has been tracking the global semiconductor supply chain, we have consistently seen significantly more shipments of GPUs coming out of the upstream countries in the supply chain than there are datacenters and installed GPU assets being reported downstream (ex-China). Internally, we call this **GPUs Without Borders.** We have many private sources, but below we will just show the infallible publicly available ones.

It doesn’t take a special red note video of GB200 smugglers, but is found in the most obvious place of all: trade statistics. There is a huge discrepancy between what Taiwan reports as exports and what China reports as imports, and that’s because China looks through intermediary countries. China reports 75x more server value from Taiwan than Taiwan says it ships.

![](https://substack-post-media.s3.amazonaws.com/public/images/ed472844-524d-4b0c-a9f0-f482f57b8b7b_2048x1170.png)
*Source: SemiAnalysis Accelerator Model*

We need to level set this: there are always mismatches in import and export data. That is the norm, and you can see the mismatch in US and Taiwan as an example. So why exactly is there such a discrepancy this time? China records the country of origin, i.e. where the goods were made, and Taiwan records the country it ships goods to. So in the case of a chip made in Taiwan then shipped to Malaysia then moved to China, China would record this as a Taiwanese chip.

Now, the gap is not all AI chips, as this HS code covers general purpose servers which are not on the export list. OEMs and ODMs do manufacture general purpose chips for China, but the real gap is higher ASP chips that are clearly AI chips. The reason why we think a meaningful amount of these chips are AI chips is ASP: Indonesian and Malaysian value divided by units imply a 350k-450k ASP, which is an average number blending in CPU chips as well. There is only one type of chip that costs 400k a unit.

![](https://substack-post-media.s3.amazonaws.com/public/images/840013d9-1f47-48f4-83bd-64035d48e1a5_945x627.png)
*Source: SemiAnalysis ChipBook*

And what’s more, you can see when the ASP rocketed, 2026. It’s even higher than the US, which is likely the “average” asp for server chips. This means more chips from Malaysia to China from Taiwan are AI chips than the chips sent to the United States.

![](https://substack-post-media.s3.amazonaws.com/public/images/8f031579-764f-4154-bc9b-69227f53fd25_1302x678.png)
*Source: SemiAnalysis ChipBook*

Clearly, Nvidia knows how risky these shipments are. Chosun Biz reported that Nvidia told its manufacturing partners to halt AI server shipments to the four Southeast Asian countries. Dell and SuperMicro have reportedly told customers there that they cannot ship servers already on order. Datacenter operators that signed Chinese tenants are reportedly trying to sell their Nvidia chips, and banks have put loans for related projects on hold. This dollar amount is at least ~11 billion dollars of value in 2026. This is just what you can find in public trade statistics.

![](https://substack-post-media.s3.amazonaws.com/public/images/25c18baf-8bd7-4379-9744-05daa157d569_2100x1200.png)
*Source: SemiAnalysis ChipBook*

Many of these are direct imports into China, with implied ASP that indicates they are AI chips. This does not include chips sold to Malaysian entities that are rented remotely, and other obvious loopholes. Many chips are reexported from the US as well. We believe it's the largest source in fact. We have many more details of this available to [Accelerator Model subscribers](https://semianalysis.com/accelerator-hbm-model/).

One example is that it is not illegal for Chinese companies to build datacenters in the United States and access them abroad.

Changing this, of course, depends on the government.

# Explaining the BIS IFR

On November 19, the BIS issued an [Interim Final Rule](https://www.federalregister.gov/documents/2026/11/19/2026-23529/addressing-remote-access-to-advanced-semiconductors) (IFR) that closed what had become known as the “remote access loophole” in Washington.

The IFR does four things:

1. **Redefines “export” as including remote access, worldwide, for anyone selling ~200 GB300s or more to China**. Companies have 90 days (i.e. until Feb 17, 2027) to either obtain a license or cut off existing access (i.e. no grandfathering). There is a carve out for recommender systems that can be filed with BIS. Notably, datacenters in the US are OK.
2. **Adds five countries (Indonesia, Malaysia, Singapore, Thailand, and Brazil) to the restricted list, requiring export licenses for chips** (currently 45 countries including China, Russia, Iran, North Korea, Saudi Arabia, Vietnam, UAE and Macau). There is no grace period, but shipments already en route on November 19 and completed by December 21, 2026 can be completed (no warehousing). Shipments to US HQ or US parent companies (or consignees, or end users) are exempt if the shipper files monthly reports. This exemption does not override the remote access restrictions described in the first bullet.
3. **Closes the workaround for designers with HQ or parent in China or other restricted countries (including the five just added) from using Singapore or Malaysia to tape out at TSMC or Samsung**. Previously, foundries (TSMC, Samsung) and packaging companies (OSATs) could ship 16nm or 14nm logic chips without a license by attesting the packaged chip had under 30B transistors. Foundries and OSATs now need a license to ship chips anywhere unless the designer is on BIS’s approved list (which currently includes 33 companies such as Nvidia, AMD, Intel, Apple, Broadcom, Qualcomm, Marvell, MediaTek, Alphabet, Amazon, Meta, Microsoft, Tesla, Cerebras, etc.).
4. **Formally rescinded the Biden-era AI Diffusion Rule** that we [covered in great detail at the time](https://newsletter.semianalysis.com/p/2025-ai-diffusion-export-controls-microsoft-regulatory-capture-oracle-tears), and which was never enforced.

![](https://substack-post-media.s3.amazonaws.com/public/images/06ac5c89-0bbb-4d75-ab1b-5fafba317b89_2048x1614.png)
*Source: BIS IFR*

In front of Congress earlier this morning, Jensen stated that these changes will cause the US to “immediately concede 40, 50, 60 percent of the world to China”.

![](https://substack-post-media.s3.amazonaws.com/public/images/fb4e98fe-7c8f-4e67-8096-f3dc03c49058_2048x1243.png)
*Source: BIS IFR*

There are many ways to break down how the new world order looks by the numbers, but the only way we can get to 40% or more is if Jensen was referring to land area or population. Less than 10% of the world’s FLOPs are being shipped to China, even when considering all of their domestic accelerator production.

![](https://substack-post-media.s3.amazonaws.com/public/images/2bf48d3f-a01e-4c91-afd9-db9bceec323f_1600x900.png)
*Source: SemiAnlaysis Accelerator Model , SemiAnalysis Datacenter Model , IMF WEO, World Bank*

As per our industry leading [AI Cloud & TCO Model](https://semianalysis.com/ai-cloud-tco-model/), which tracks over 400+ neoclouds and 900+ neolabs globally, including all GPU rental pricing and availability, this new guidance has already resulted in over $12.58B worth of AI cloud business that we are tracking being delayed or cancelled.

![](https://substack-post-media.s3.amazonaws.com/public/images/7f4d13c0-d799-4962-b361-27f5b9e8c4ff_2048x1229.png)
*Source: SemiAnlaysis AI Cloud & TCO Model tracking of major deals*

So… what do Chinese labs and hyperscalers do now?

Aside from stealing API keys to get around distillation ([which we covered in detail earlier this week on Cybersecurity Monday](https://newsletter.semianalysis.com/p/cybersecurity-monday-the-covid-moment)), the simple approach is to shift from a mixed training/inference split between domestic and overseas accelerators to pure onshore training, overseas inference approach.

For the likes of DeepSeek, Zai/GLM, Moonshot/Kimi, Minimax, Bytedance and Tencent, the historical norm has been to train on NVIDIA GPUs (hosted domestically or rented abroad), and then run inference on domestic accelerators such as Huawei Ascend NPUs or NVIDIA’s China SKUs.

What many people don’t know is that when using first party APIs, i.e. the [Z.ai](http://z.ai) or Minimax all-in coding plan, these first party APIs will route traffic to well known American providers for inference. This agreement uses roughly the same licensing structure where the inference providers pay a 20-30% licensing/royalty fee back to the model company for the right to host the weights and receive a base load of request traffic.

In addition, the carveout for recommender systems in the US helps the BATB hyperscalers, whose products serve the entire global population, including many Americans and foreigners living in the US. They are actively building datacenter capacity in the US.

As we covered in our article on the [Chinese AI Boom: The Buildout Doesn’t Stop At The Border](https://newsletter.semianalysis.com/i/215007982/the-buildout-doesnt-stop-at-the-border-overseas-capacity-reaching-4gw-by-2029), overseas direct datacenter leasing by Chinese hyperscalers is set to double from 2026 to 2029 and approach ~4GW of leased capacity as per our industry leading [Datacenter Model](https://semianalysis.com/datacenter-industry-model/).

Below is our data showing how big this market is in the US specifically, reaching over a Gigawatt and 10’s of billions of CAPEX in the US alone by the end of 2026.

![](https://substack-post-media.s3.amazonaws.com/public/images/feb362c7-a5f2-47cc-aaa2-81fdcf77c8f3_1916x1022.png)

This Chinese hyperscaler buildout in the US is poised to grow significantly as recommender systems ramp up in usage. We track all of this with our flagship [Datacenter Industry Model](https://semianalysis.com/datacenter-industry-model/). Permit-by-permit, lease-by-lease, site-by-site, building-by-building, from 2021 historicals to 2030 forecasts and beyond

Taking a step back now. As we described in our [previous article on Jensen’s “resignation”](https://newsletter.semianalysis.com/p/nvidia-and-the-world-without-jensen), there were clear benefits of the current regime where Chinese labs are able to access GPUs remotely, and NOT in China:

- Profits flow to American companies.
- The US can monitor what Chinese labs are doing.
- The US can cut off their access to the GPUs through politics or by force almost instantly, if they choose.
- American companies such as NVIDIA, AMD, Broadcom, Google, Amazon, Microsoft, Meta, Supermicro, and Dell all depend on Chinese companies in their supply chain.
- American companies such as NVIDIA and AMD employ Chinese engineers (who live in China, to be clear) to develop hardware and low-level software for their GPU systems. Without these engineers, we are certain that the user experience for these GPUs would be materially worse than it is today.
- American companies, especially the entire startup ecosystem benefit from the open source research that Chinese companies, students and independent researchers publish using these GPUs today.
- China is (even slightly) less motivated to use their domestic accelerators.
- Innovations from China flow globally through open innovations of wide expert parallelism, OSS kernel libraries: MSA, DeepEP, DeepGEMM, etc.

As we discussed in [Are Open Models Catching Up?](https://newsletter.semianalysis.com/p/are-open-models-catching-up), this led to a regime where Chinese models have been perennially 6-12 months behind the American frontier. Just look at Anthropic’s public statements:

![](https://substack-post-media.s3.amazonaws.com/public/images/e56b4a68-7ed2-40c0-b32d-6a5b7c41fcf2_1600x900.png)

In other words, **the status quo was working**.

And as Jensen said yesterday morning, “It is beneficial to the United States for the American technology stack to be the foundation by which the world builds its industry. The opposite of that would be decoupling”.

Later, Senator Kramer compared the use of Nvidia GPUs directly to China’s rare-earth leverage, which we will discuss later. Jenesn: “The fact that the United States relies on rare earths from China or other countries is precisely advantageous for them and disadvantageous for us. The opposite is equally true, sir. It is advantageous for the United States that the world builds their economy upon American technology.”

We agree with Jensen generally, but AI is a bit different in terms of its impact as a technology. The decoupling is happening whether we like it or not. So the logical next question is: what else is coming, and how will China respond?

In short, we expect two more major policy changes. The first to codify the BIS IFR in law (i.e. RASA), and the second to expand global export controls on wafer fab equipment (i.e. MATCH).

# Policy Change #1: Export Controls Codified In Law (e.g. RASA in the NDAA)

The stretch from the end of October to the end of this Congress has been, and will continue to be, the most pivotal window for chip and AI regulation in Trump’s second term. Let us walk you through a brief timeline:

- Oct 29: NYT reports US intelligence concerns about a Megaspeed executive
- Nov 3: Midterms; Democrats win the Senate and the House
- Nov 12: Jensen Huang resigns
- Nov 16: BIS releases the remote access rule
- Nov 17: Nvidia reports earnings; China’s commerce ministry vows countermeasures
- Nov 18–19: Trump and Xi meet at APEC in Shenzhen
- Nov 19: Rule takes effect on publication
- Nov 23: Nvidia board reinstates Huang
- Nov 24: China extends its gallium/germanium/antimony pause by 61 days
- Dec 1–3: Jensen before House committees and Senate Banking
- Dec 4–8: NDAA compromise
- Dec 11: Government funding expires
- Jan 27: China’s pause on gallium, germanium and antimony restrictions expires

How the BIS IFR was made is in some ways more interesting than its actual text. The press release stated that the new rule was “written by and at the direction of the Department of Treasury and the National Security Council,” a direct call-out to the recently TV-minded Scott Bessent and the ever-present Marco Rubio. Rules from the Commerce Department are, you guessed it, normally written by the Commerce Department, with occasional input from State, Defense, and Energy. This didn’t happen by accident. The hawks in the administration are intent on showing their talons, and if Lutnick ends up as prey, that’s a price the birds of prey are willing to pay.

The timing of the rule is especially important. While some view it as a bargaining chip handed to the president and his entourage before the APEC summit, we believe a closer reading of the timing is that whoever chose the release date wanted the rule done and dusted before Trump had the chance to negotiate it in Shenzhen. It worked.

The day after the rule was released, the PRC’s Commerce Ministry issued an angry response: “If the US persists, China will take countermeasures to firmly safeguard its sovereignty, security and development interests.” For now, however, Beijing has chosen restraint. The pause on gallium, germanium and antimony restrictions, which was meant to lapse on Nov. 27, was extended, but by only 61 days, versus 384 days last time. It now expires on January 27, three weeks after the new Congress is seated, giving the People’s Republic a shorter leash to tighten as needed.

So how does this “interim final” (jumbo shrimp) rule actually become law? Prior to the IFR from the BIS, the House had already passed the Remote Access Security Act (RASA) 369–22 on January 12. But it has sat with Senate Banking since, and won’t make it to the floor before the new congress is sworn in.

That is where the NDAA comes in: the annual, must-pass defence policy bill gives congressional leaders a vehicle to carry RASA across the finish line without needing to find floor time for a separate vote on the bill. House lawmakers are already circulating revised language for inclusion in the final package. Inclusion is not guaranteed, but seems likely given the bi-partisan rhetoric at Jensen’s hearing in front of the Senate banking committee this morning.

RASA would explicitly define remote access as an export in the Export Control Reform Act, giving Commerce a statutory foundation for regulating access going forward. While not quite the same as freezing every line in the BIS rule into law, it achieves the similar purpose. Congress locks in the authority, the administration then decides how to use it.

Anyway, while RASA and related policy seeks to restrict China’s access to GPUs that have already been produced, this is only a short-term play. Stop China from accessing NVIDIA GPUs remotely, cutting off their labs from being able to train models and serve their customers.

But China can still produce chips. Just two days ago, DeepSeek updated DeepInfer and published some of their inference statistics for NVIDIA Blackwell (SM100) and Huawei Ascend 950DT. Assuming 60% utilization and comparing DeepSeek’s real traffic to AgentX, their SM100 heterogeneous disaggregated inference setup is highly competitive, on a revenue per chip basis:

![](https://substack-post-media.s3.amazonaws.com/public/images/42ef7337-26c6-4e15-823a-3fe2449b1417_2048x1126.png)
*Source: SemiAnalysis*

The long-term play is to restrict Chinese domestic chip production.

# Policy Change #2: Export Controls on Wafer Fab Equipment (MATCH)

Back in April, we [covered the MATCH Act in great detail](https://semianalysis.com/institutional/china-duv-ban-match-act-escalates-u-s-export-controls/) for our [WFE Model](https://semianalysis.com/wafer-fab-model/) subscribers. Similar to RASA, it has been stuck, but at an earlier stage in the process. The House Foreign Affairs Committee approved it 36–8 on April 22, but it never received a vote on the floor. There was an attempt to include it in the Senate’s NDAA process over the summer, but that also stalled.

Here we publish some of our original analysis word for word:

—

The MATCH Act proposes a **China-wide ban on all DUV lithography, TSV etch/deposition, and Co deposition tools**.

It also states that **entity-listed chipmakers cannot import** ***anything*** **with U.S. content**. Including, but not limited to: chemicals, spares, tools, and service.

Once enacted, it will likely take **1-2 years** for the ban to become effective.

A strong response should be expected from China:

- Further acceleration in WFE self-sufficiency efforts
- Punitive measures (possibly similar to the recent rare-earths restrictions)
- The timing, 1 month out from the Trump-Xi summit, was intentional. We expect the MATCH Act **will be on the negotiating table**.

The major changes from this bill are as follows:

- Moves from BIS rules to US Law, which removes the ability for executive action to amend the law later
- Bans all DUV tools, regardless of capability (right now, 1.5-2.4nm DCO can still be sold)
- Bans all TSV etch and deposition tools (right now, they are all allowed)
- Bans all co deposition tools (right now, they are allowed for certain customers)
- Bans entity listed customers from importing any product with US content (right now, entity listed companies can import “non-advanced IC” equipment)
- Adds pressure for allied countries (Netherlands, Japan) to prohibit service and upgrades of existing equipment with US content for entity-list customers
- Assumes that all chinese customers are fungible, no more KYC guidelines

The Act also names specific entities to be banned from receiving equipment or servicing. Notably, the list includes a few names that are not currently on the U.S. entity list:

- Fabs: SMIC, YMTC, **CXMT**, **Hua Hong**, Huawei
- WFE vendors: **AMEC**, NAURA, Piotech, ACM Research, SMEE, Kingsemi, Hwatsing, E-Town Semiconductor, PNC Process Systems, Skyverse

And the language in the bill means that any facility ever owned or controlled by these entities is covered, with no node threshold.

The bill **requires allied alignment within 150 days of enactment**: allies either implement equivalent controls OR the U.S. unilaterally establishes jurisdiction over all covered equipment exported from non-aligned countries, blocking it from reaching China.

This is explicitly a change from the old approach where Japan and the Netherlands were specifically exempt from U.S. export controls on WFE.

Also of note, existing foreign-owned fabs in China (eg. Samsung Xi’an, SK hynix Wuxi, Solidigm Dalian, and TSMC Nanjing) are exempt from country-wide controls. This does not mean unrestricted access, as Washington [revoked Validated End-User](https://www.federalregister.gov/documents/2025/09/02/2025-16735/revocation-of-validated-end-user-authorizations-in-the-peoples-republic-of-china) (VEU) status effective December 31, 2025, which means the fabs need to renew annual licenses with the US government to continue operating in China. Those licenses cover existing operations only, not capacity expansion or node upgrades which require separate approvals.

For DRAM in particular, SK hynix’s Wuxi fab is effectively capped going forward because EUV cannot ship to China. Wuxi is the only foreign-owned DRAM fab in China and accounts for nearly 30% of SK hynix’s DRAM wafers. To migrate Wuxi from 1z to 1a DRAM, SK hynix has been running the EUV layers in South Korea and shipping wafers to China to complete the rest of the process. That workaround holds for 1a, which requires only a small number of EUV steps, but moving to 1b or 1c adds EUV layers that make cross-border wafer transfers too costly to scale going forward.

—

Of course, things have changed since April. Recent revisions soften the language on servicing, remove mandatory rejection of repair and maintenance licenses, and allow more exemptions from allied countries where there is overlap.

We would also argue that in general, China’s logic capabilities are still behind, despite the fact their slope of improvement is better than the West. In other words, if you’re going to spend geopolitical capital with allies like the Netherlands and Japan, we recommend looking at subcomponents, 3D integration tools, and the existing ASML upgrades and refurb business that is effectively used to upgrade machines beyond the export control specification.

Also, the control of the physical hardware is arguably getting more important every day now that hacking/stealing/copying the software that goes with these tools is much easier with modern LLMs.

With all this said, the US pressure on the Netherlands and Japan remains: these countries effectively have to align with Washington or face the American wrath. The latest draft of MATCH apparently removes the grace period that would have given allies more time to comply.

Of all the potential policy changes discussed here (RASA, MATCH) and others that we haven’t discussed in detail (GAIN AI, Chip Security Act, AI OVERWATCH, etc.), MATCH is the one we’re following most closely. While Chinese companies want remote access to American GPUs, the Chinese government has been consistent in their direction to the companies that they should be getting onboard with the domestic accelerator ecosystem and contributing to its development.

As a result, we expect that passing MATCH would be the specific piece of legislation that provokes the strongest response from the Chinese government.

# China Is Already Responding

The obvious implication of the US escalating their policy position is that China will escalate in return. In fact, they already have. We view the Chinese response in three ways:

1. Intellectual Property
2. Physical Goods (Raw Materials, Rare Earth Minerals, Chips)
3. AI Research

## 1) Global NAND Suppliers Already Depend On Chinese IP

As we [shared with our Memory Model subscribers back in August](https://semianalysis.com/institutional/ymtc-ipo-nands-structural-share-gainer-comes-to-market/), the world increasingly depends on Chinese IP to produce leading edge NAND. Specifically, YMTC’s is in the news because it seems likely that the Chinese government (specifically MOFCOM) will block their licensing agreements with SK Hynix and Samsung. SK Hynix plans to start mass production of its V10 NAND in 1H27, targeting a 128TB drive (up from 64TB previously), which depends on a 3D stacking technology developed by YMTC called “Xtacking”. Samsung is also planning to use this patent.

China is now moving to bring these memory design technologies under state control. Announcement No. 48, issued on October 16, drafts the addition of memory design IP to China’s export-restricted list. For Korean NAND makers, post-V10 roadmaps will require regulatory sign-off from both governments. Tool imports for their Chinese fabs depend on annual US licenses, while IP for hybrid-bonded nodes relies on Chinese technology export permits.

These tool licenses have become a geopolitical bargaining chip, with SK hynix even trying to leverage [building a US fab](https://www.reuters.com/world/china/sk-hynixs-new-york-chip-plans-hit-snag-over-us-restrictions-china-sources-say-2026-11-03/) in order to upgrade its plants in China. Specifically, SK is trying to tie a US fab investment to enable [US tool licenses](https://www.reuters.com/world/asia-pacific/sk-hynix-conditions-new-us-factory-more-us-chip-equipment-exports-china-sources-2026-10-15/) to fill empty cleanroom space and upgrade its Dalian fab toward 240+ layers. The pitch is that higher output from Dalian would pay for the New York fabs, taking into account that SK has [delayed Solidigm’s IPO](https://news.skhynix.com/en/fact-12/). The US Commerce Department is yet to budge, however, as legislation continues to be drawn up.

Chinese fabs account for 40-45% of Korean NAND wafer capacity and 15-20% of global NAND wafer capacity, on top of SK hynix’s Wuxi DRAM footprint. Exact figures, node mix from V10 onward, and fab-level capacity are available in [our Memory Model.](https://semianalysis.com/memory-model/)

![](https://substack-post-media.s3.amazonaws.com/public/images/5ae68b95-a21d-414c-be0e-0db23d49da77_2000x1125.png)

Beyond NAND, MOFCOM and the National Development and Reform Commission (NDRC) have also discussed options to have Alibaba, ByteDance, and Z.ai limit overseas access to their most advanced models (closed or open), and/or switch to a tiered scheme that was floated in a Supreme People’s Court journal which would restrict model access from the public. This is effectively an export control on Chinese IP by the Chinese government, similar to the situation with YMTC’s patents.

## 2) Global Server Suppliers Depend on Chinese Components

Most people don’t understand the full extent of the OEM and ODM server supply chain. Name brand OEMs like Dell and SuperMicro get thrown around in the US, and some people [dig in further](https://newsletter.semianalysis.com/p/tariff-armageddon-gpu-loopholes) to understand what Taiwanese ODMs like Foxconn, Quanta, Wiwynn, Inventec, and Wistron are all about.

But there are many layers to this cake from L0 to L12 when building a GPU cluster:

![](https://substack-post-media.s3.amazonaws.com/public/images/24999e3c-215e-4245-9567-c647b21d9cbe_1600x680.png)

Source: [SemiAnalysis OEM & ODM Model](https://semianalysis.com/accelerator-hbm-model/) (part of our [Accelerator & HBM Industry Model](https://semianalysis.com/accelerator-hbm-model/))

Allow us to spell out a few ways in which servers depend on Chinese components from L0 through to L12.

- L0: Raw Materials & Refining. China controls most of the world’s refined gallium, germanium, and antimony, sintered NdFeB rare-earth magnets, mined tungsten, and battery-grade graphite processing.

- L1–L5 Materials & Parts: China has more than half of the world’s bare PCB production and copper clad laminate capacity (L1–L2), and Amphenol’s NVLink copper cables and connectors (L3–L4) used in the GB300 backplane are made in China before FII assembles it in Mexico.
- L6–L10 Baseboard & Server Node: While Taiwanese ODMs and Western OEMs handle baseboard SMT (L6) and node assembly (L7–L10), the chassis, cooling, and power hardware inside the node still depends heavily on China. China is ahead on 800V DC power, Taiwanese power and thermal suppliers still draw on China for UPS lithium-ion cells, fans, and motors, and Chinese cold plates and CDUs (such as Envicool and Megmeet) are gaining market share.
- L12 Cluster & Interconnect: On optics, Chinese vendors control more than half of the market (InnoLight, Eoptolink, Accelink, Source Photonics), including 800G. As we [covered in April 2025](https://newsletter.semianalysis.com/i/174558506/optical-modules), even modules assembled in Thailand still typically use China-made PCBAs.

Retaliation is already happening at L0, in two ways: dual-use minor metals and rare-earths. Here is the timeline:

- December 2024: Beijing banned US-bound exports of the minor metals gallium, germanium, and antimony ([MOFCOM Announcement No. 46 of 2024](https://www.mofcom.gov.cn/zwgk/zcfb/art/2024/art_3d5e990b43424e60828030f58a547b60.html)). These are heavily used in L0 as shown above.
- April 2025: after the first round of Trump tariffs, China added export licensing on seven medium and heavy rare-earths (samarium, gadolinium, etc. as per [MOFCOM Announcement No. 18 of 2025](https://english.mofcom.gov.cn/Policies/AnnouncementsOrders/art/2025/art_0dd87cbee7b045bf93fabe6ab2faceee.html)).
- October 2025: broader rare-earth package ([MOFCOM Announcement No. 57 of 2025](https://www.mofcom.gov.cn/zwgk/zcfb/art/2025/art_59ec4f6bec0b459aa4a30c4bbd0a41c1.html), covering holmium, ytterbium, etc. plus rare-earth processing equipment and technology, lithium-ion batteries, graphite anodes, and a 0.1% foreign-content rule).
- Then, after the November 2025 Busan Summit between Trump and Xi, Beijing paused both the December 2024 US metals ban for 384 days ([MOFCOM Announcement No. 72 of 2025](https://www.mofcom.gov.cn/zfxxgk/gkml/art/2025/art_43489ca6f2094b70954c25249702b4cc.html)) and the October 2025 rare-earth package ([MOFCOM Announcement No. 70 of 2025](https://www.mofcom.gov.cn/zcfb/zc/art/2025/art_dfb2fa8cb9d848d78eb63c666c8c605e.html)), while keeping underlying licensing and the April 2025 rare-earth controls in place.

But now, on November 9, Beijing issued [MOFCOM Announcement No. 58 of 2026](https://www.mofcom.gov.cn/zwgk/zcfb/art/2026/art_91466027f465467985942a639a9485f4.html), extending the pause on its October 2025 rare-earth package only to January 10, 2027.

Then, after the BIS IFR, it issued [MOFCOM Announcement No. 59 of 2026](https://www.mofcom.gov.cn/zwgk/zcfb/art/2026/art_69b3633579184af38198463be8116ebf.html), extending the pause on its US gallium, germanium, and antimony ban by just 61 days to January 27, 2027, leaving general export licensing and the US military end-user ban intact.

Fundamentally, the global server supply chain works through cooperation. Depending on what the NDAA looks like, that could seriously change.

## 3) The Open Source Ecosystem Depends on Chinese AI Researchers

Beyond the Chinese AI models, which most readers understand are leading the open frontier, much of the infrastructure that the world builds their AI with depends on China. Innovations from China flow globally through open innovations on network transport, disaggregation recipes, kernel libraries, and more.

In our own [InferenceX](https://inferencex.semianalysis.com/) benchmarks, the fastest Western hardware configurations run directly on Chinese open source software.

- DeepSeek’s [DeepGEMM](https://inferencex.semianalysis.com/glossary/deepgemm) MegaMoE kernels gave NVIDIA B300 a [3x throughput jump on SGLang in under a week](https://inferencex.semianalysis.com/blog/deepseekv4-16t-day-0-to-day-43-performance), and W4A4 MegaMoE drove the largest single performance jump for GB300 SGLang MTP
- Disaggregated serving with [wide expert parallelism (WideEP)](https://inferencex.semianalysis.com/blog/inferencex-v2-nvidia-blackwell-vs-amd-vs-hopper) and [DeepEP](https://inferencex.semianalysis.com/glossary) is the main lever behind rack-scale NVL72 performance on InferenceX, pushing GB200 NVL72 up to 5x over single-node B200 on [DeepSeek V4 Pro](https://inferencex.semianalysis.com/blog/deepseekv4-16t-day-0-to-day-43-performance) and GB300 NVL72 up to 100x over H100 on DeepSeek R1
- AMD’s China-based engineering team built [MoRI](https://inferencex.semianalysis.com/blog/inferencex-v2-nvidia-blackwell-vs-amd-vs-hopper) from scratch for RDMA and MoE dispatch/combine, lifting MI355X throughput by more than 20% at 20-45 tok/s/user on InferenceX v2 and enabling disaggregated Kimi K3 serving on [AgentX](https://inferencex.semianalysis.com/blog/agentx-inferencexv3-does-cuda-moat)
- Replacing PyTorch fallbacks with TileLang, FlashMLA, AITER, and Triton kernels drove a [>100x MI355X throughput gain on DeepSeek V4 Pro](https://inferencex.semianalysis.com/blog/deepseekv4-16t-day-0-to-day-43-performance) in under a month
- Moonshot AI’s [Mooncake](https://inferencex.semianalysis.com/infx/agentx/optimizations/mooncake) underpins disaggregated KV-cache transfer in vLLM and SGLang across both CUDA and AMD ROCm, where AMD upstreamed HIP dmabuf GPU-direct RDMA support and ROCm wheels for MI300X and MI355X

Chinese labs are also setting the pace on long-context attention architectures benchmarked in [AgentX](https://inferencex.semianalysis.com/blog/agentx-inferencexv3-does-cuda-moat), including MiniMax’s [MiniMax Sparse Attention (MSA)](https://inferencex.semianalysis.com/model/minimax-m3) and Moonshot AI’s [Kimi Delta Attention (KDA) and FlashKDA](https://inferencex.semianalysis.com/blog/kimi-k3-the-manos-the-mythos-the) for 1M-token context windows.

That same open-source kernel stack is already being ported to domestic Chinese silicon: DeepSeek released Ascend support for [TileLang, DeepGEMM, DeepEP, TileKernels, and FlashMLA](https://inferencex.semianalysis.com/blog/huawei-deepseek) ahead of China’s National Day holidays.

In other words, cutting off Chinese researchers from accessing American GPUs slows down the software that makes American silicon fast.

Behind the paywall we will discuss the implications of all of this and make predictions for the future.

# Predictions Going Forward
