---
title: "Cybersecurity Monday: The COVID Moment Is Here"
subtitle: "Cracking Encryption, AI-Driven Asymmetry, Rising CVE Counts, Software Supply Chain Attacks, Data Breaches, Bungled Upgrades, and Implications"
date: 2026-11-30
source: https://newsletter.semianalysis.com/p/cybersecurity-monday-the-covid-moment
crawled: 2026-12-01
authors: ["Jordan Nanos", "Evan Cloutier", "Sam Harshe", "Dylan Patel"]
tags: []
audience: only_paid
paywalled: true
---

# Cybersecurity Monday: The COVID Moment Is Here

**Cracking Encryption, AI-Driven Asymmetry, Rising CVE Counts, Software Supply Chain Attacks, Data Breaches, Bungled Upgrades, and Implications**

> ⚠️ 付费订阅文章：以下正文为公开可见的预览部分，在付费墙处截断，并非全文。/ Paid post: only the publicly visible preview portion is archived; the body is truncated at the paywall.

We are sleepwalking through the biggest change in the history of cybersecurity. The public seems not to care or understand the implications.

Think back to 2020. Some cruise ships are getting quarantined, confirmed cases are measured in the hundreds, Corona is lobbying to have the name changed to BudLightVirus, and the NBA playoffs are still a go. The thought of missing weddings, funerals, and graduations is unfathomable. Masks aren’t a thing. “Just two weeks to flatten the curve!”

![](https://substack-post-media.s3.amazonaws.com/public/images/03fc0c30-e44c-44c7-897a-12b5462a3a0b_399x270.png)
*Keeping up with recent news*

Just in the last few weeks:

- Binance lost $6.34 billion in assets
- Microsoft 365 had a global outage
- The FAA had a ground stop due to a router upgrade
- The Air Force’s Cloud One had a breach
- Reporting of an NSA outage during an upgrade
- 1Password, PingCAP, and Lightning AI were breached
- Railway and OpenCode lost user API keys
- Fireworks breach hit Cursor, Notion, and Uber
- LiteLLM supply chain attack
- eMudhra’s intermediate TLS keys were found to be bogus
- Dragos found a bunch of providers aren’t actually doing ZDR, and OpenRouter delisted 125 ZDR endpoints
- PHP2Shell, Ruby2Shell, PwnEscape, and a ton of other gnarly new CVEs

Meanwhile, two of the seven Millennium Prize problems fell, VP ≠ VNP, performant megakernels are being written for new chips in days, standard cell area in vector units and matrix units is being cut by over 10%, AI designed proteins are working at a rate of 35 out of 322, and Steve Weis [factored RSA-896](https://saweis.net/posts/rsa-896.html) with Claude on a low priority job of 2k H100s.

Now, rumors are swirling about 2048-bit RSA, ML-KEM, and ML-DSA.

Either way, anecdotal evidence shows model capabilities improving at a superexponential rate.

If there are in fact forthcoming announcements about RSA, i.e., factoring large numbers in polynomial time, people are going to (rightfully) freak out. There will be rush to patch and migrate: first from RSA to elliptic-curve cryptography, then to post-quantum algorithms. If the results touch those too, add an upgrade to the post-quantum algorithms into the mix. This migration will be frantic and AI-driven, and as a result it will be risky. Models will write the changes faster than anyone can review them, while human patches would be slow and incomplete, anyway. The FAA and NSA showed what a rushed fix does without any help from AI, so we expect more outages like theirs.

**All of this will be followed by the first enterprise budget cycle since Anthropic announced Mythos and Glasswing.**

Anthropic is now a public company. Under [Nasdaq Rule 5250(b)(1)](https://listingcenter.nasdaq.com/rulebook/nasdaq/rules/nasdaq-5200-series), Anthropic must promptly disclose material information to investors. Its board already had a [fiduciary duty](https://delcode.delaware.gov/title8/c001/sc15/) to balance shareholders’ financial interests with its public benefit mission, and California’s [Transparency in Frontier Artificial Intelligence Act](https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=BPC&sectionNum=22757.13.) requires it to report any “critical safety incident” to the state’s Office of Emergency Services.

We believe that right now, **Anthropic is preparing for their first major disclosure as a public company.**

So far in cybersecurity, the cure has been worse than the disease. The last line of defense against this new attack vector is the same technology that creates it. This is leading to AI Labs monetizing cyber defense to the tune of $50B+ in 2027. Our [Tokenomics Model](https://semianalysis.com/tokenomics-model/) subscribers heard these demand signals first when we [wrote about them on November 18](https://semianalysis.com/institutional/callback-notes-with-openai-and-microsoft-ir-october-nnarr-actually-good/) and then followed up with [further technical analysis the next day](https://semianalysis.com/institutional/no-coming-back-labs-cyber-and-society/). Directly from their Investor Relation teams: the frontier labs have multiple 8 and 9 figure deals in place with the Fortune 500 and Global 2000. **We expect cybersecurity to power the next leg of ARR growth for the frontier labs, which will be purely incremental.** **The labs are creating the disease, and selling the vaccine.**

In this article, we will walk through some of the background information and stories that lead us to believe that this time is different. We will explain how Anthropic’s anti-distillation efforts have lead to neoclouds and inference providers becoming targets, explore some of the most important public disclosures for software bugs and supply chain attacks, and end by explaining what has caused some of the recent outages that actually impacted our daily lives for the first time: bungled upgrades.

# A Primer on Cryptography

On November 17, the Lattice Frontier Workshop at MIT held a session at noon called “Understanding the Anthropic results.” On November 29, the organizers changed the name of that session on their website to “Discussion,” and the attendees announced the Cryptography Incident Review Group (CIRG). Their website states that they are preparing a forthcoming statement. Every member attended that workshop two weeks ago.

![](https://substack-post-media.s3.amazonaws.com/public/images/071de69d-5d96-4574-93e7-f5b635ce84fb_576x605.png)
*Source: cirg.org*

Tension is building. The WHO of Cryptography has assembled. Do you remember where you were the night the NBA shut down and Tom Hanks tested positive? This time, get stocked up on toilet paper and hand sanitizer early.

Elliptic curve algorithms, like X25519, secure your traffic on the internet today. RSA comes in when asking for ID, as it is the signature that proves an actor is who they say they are. To see why people will freak out, look at what RSA is responsible for today:

- **Websites**: a TLS certificate proves that a website belongs to its real owner. With RSA cracked, an attacker on your network can answer as the owner and real all of the sensitive information passed along, like your banking details. Microsoft, Amazon, Apple, Chase, and the IRS all use RSA certificates, as do [40% of new certificates](https://radar.cloudflare.com/certificate-transparency) tracked by Cloudflare.
- **Software**: code signing is how your computer validates an app or update came from the developer. RSA is currently the industry standard for code signing. Supply chain attacks will mutate into a new form with RSA cracked. Breaching the developer will no longer be required, downloading the wrong file will be enough.
- **Logins**: OpenID Connect, the standard behind `Sign in with Google`, proves who you are with an RSA-signed token. Crack the key and an attacker can pose as anyone, with no password required.
- **DNS and email**: DNSSEC verifies that a domain name points to the correct server, and DKIM verifies that an email came from a legitimate sender. The master key for DNSSEC is RSA, along with how Gmail implements DKIM. An attacker could redirect a signed domain to their own server, and send email as anyone.
- **Day to day life**: the chip in your payment card and the chip in your passport both carry digital signatures verified every time you line up at the border. Expect an increase in fraud and forged passports with RSA cracked.

The planned replacements may be in trouble, too. Two of NIST’s three post-quantum cryptography standards rely on hard lattice problems (à la “Lattice Frontier Workshop”). ML-KEM is the Module-Lattice-Based Key-Encapsulation Mechanism Standard, which is used by two parties to establish a shared secret key over a public channel. ML-DSA is the Module-Lattice-Based Digital Signature Standard, which is used to detect unauthorized modifications to data and to authenticate the identity of the signatory.

![](https://substack-post-media.s3.amazonaws.com/public/images/6db32a65-1669-4b31-9eea-27585bbdfce4_1600x1060.png)
*What cryptographic algorithms are used for*

Anthropic already has a concrete result here. In July, it reported that Claude helped find a [weakness in HAWK](https://www.anthropic.com/research/discovering-cryptographic-weaknesses), a candidate signature scheme with a particular symmetry that made its keys easier to recover. The question is now whether any of their recent work can exploit a quirk of one design or makes a problem shared by deployed schemes cheaper to solve.

As this note goes out, Twitter is buzzing with speculation about the precise nature of the anticipated disclosure. Yet regardless of whether this result proves an inconvenience or an upheaval, the shape of the cyber capabilities curve is damning. If November 30, 2026 turns out not to be the date that all digital cryptography must be redone, there is still no doubting where we’re headed. And we’re headed there in weeks or months, not years. Ominously absent from [OpenAI’s recent math results](https://github.com/openai/math/tree/main) is anything pertaining to cryptography. It’s anyone’s guess what results the frontier labs are sitting on with no timeline for public disclosure because we are collectively unable to execute the necessary remediation. We have now seen the flash of light in the distance, and it’s only a matter of time before the shockwave hits.

# Cybersecurity Is Hard

Offensive cybersecurity used to be really hard. Finding a serious bug and turning it into a working exploit required deep knowledge and an abundance of time and analysis. Today, attackers need a codebase, an idea for a prompt, and a surprisingly small number of tokens.

In fact, our [AI Cloud & TCO Model](https://semianalysis.com/ai-cloud-tco-model/) subscribers got to see [our analysis of the OpenAI autonomous agent attack on Huggingface](https://semianalysis.com/institutional/the-cost-of-an-agent-swarm-attack/) last month. We estimate the end-to-end costs at:

- $328,000 at frontier model API prices
- $117,000 at open model API prices
- $12,000 at GPU-hr rental prices from a neocloud, on a 3-year term

![](https://substack-post-media.s3.amazonaws.com/public/images/59a2c34a-078d-4abd-a8be-4872027f66d1_998x552.png)
*Source: https://semianalysis.com/institutional/the-cost-of-an-agent-swarm-attack/*

Only $100k to hack a company worth $12.93B? The hack cost less than the $400k that METR spent combing through the logs to figure out what happened! Behind the paywall, we show our calculations in full detail for this analysis.

![](https://substackcdn.com/image/fetch/$s_!LZQ1!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F582e7f8f-c083-4826-a748-c4d77dd21de3_867x166.png)
*Source: METR’s investigation into OpenAI’s autonomous hacking agent swarm*
> Subscribers to our [AI Cloud & TCO Model](https://semianalysis.com/ai-cloud-tco-model/) get access to this exact style of analysis on a daily basis via our industry model, neocloud financial projections, live dashboard, and research notes. We track the latest GPU rental prices across the AI Cloud industry, component pricing, build comprehensive BOMs for different configurations, and model the underlying business cases directly. We regularly consult with our help with the classic “build vs. buy” problem that is plaguing every lab in the industry right now.
>
> If you are interested in joining our research, consulting, or new cybersecurity teams working on these projects, please [consider applying to work at SemiAnalysis](https://semianalysis.com/semianalysis-careers/).

# Quantifying The Growth in CVEs

Back in August, we published an article called [Most Neoclouds Suck At Security](https://newsletter.semianalysis.com/p/most-neoclouds-suck-at-security). In it, we mentioned that we weren’t seeing a statistically significant impact to the rate of CVE disclosures at this point.

> One might expect the Linux kernel to be patching bugs like mad. But the effect is mixed, and ultimately not statistically significant. August 2026 will be its most prolific month since it became an independent CNA, but June 2026—perhaps the peak of AI cyber discourse as Mythos was released and quickly removed—sat around the all-time median. It will take time for a clearer view of the net impact to emerge.

This “clearer view” has indeed emerged.

Here is every CVE published in the National Vulnerability Database since January 2025:

🔗 [[嵌入内容]](https://035d652d-e4d4-42f6-91c4-a8de4a818b85.substackcode.com/api/v1/code-embeds/render/1e83152a4c315e4f5fda9c93c71ba8987ba1e8898a1c3166dd88ba10b2bfaf1d/de623d0f9866?token=eyJ1dWlkIjoiMDM1ZDY1MmQtZTRkNC00MmY2LTkxYzQtYThkZTRhODE4Yjg1IiwiaGFzaCI6IjFlODMxNTJhNGMzMTVlNGY1ZmRhOWM5M2M3MWJhODk4N2JhMWU4ODk4YTFjMzE2NmRkODhiYTEwYjJiZmFmMWQiLCJwb3N0X2lkIjoyMjY1NzIwNDUsInZpZXdlcl9yb2xlIjoicmVhZGVyIiwidmlld2VyX2lkIjpudWxsLCJpYXQiOjE3OTYwNjE1MTEsImV4cCI6MTc5NjE0NzkxMSwiaXNzIjoicHViLTYzNDk0OTIiLCJzdWIiOiJjb2RlLWVtYmVkIn0.e44-08HvUcGMpsKrpuiw_J8eWtAXaWp2VpJIUCqfSz8)

Source: SemiAnalysis

Monthly disclosures have risen 4x from January to October, with the number of CVEs that score 9.0 or higher rising 2.6x. 2026 passed 100,000 CVEs in November, more than double all of 2025.

The primary cause is clearly model capability. Each new model finds bugs and chains them into exploits for less money than the last. The cheapest capable ones are open models, which anyone can download and run. On the cybersecurity tasks in [GDPx](https://gdpx.semianalysis.com/?domain=cybersecurity), our benchmark of [real-world work](https://newsletter.semianalysis.com/p/gdpx-measuring-frontier-model-capabilities), DeepSeek 4.1 Flash scores 16.7% at $0.88 per task, with zero refusals. [Hinoki](https://hinoki.security/), post training on top of that model achieves even better scores. A flash model is also faster than the larger frontier models, allowing an attacker to cover more ground in the same time. Perfect for the low hanging fruit of years-old bugs that nobody has bothered to look for.

![](https://substack-post-media.s3.amazonaws.com/public/images/ee54ee2f-21fd-4917-a161-5780c860fea3_2108x2248.png)
*Source: GDPx*

The effects are already public. On October 21, seven governments, six in Europe plus Canada, took websites offline to patch PHP2Shell, a supposed 14-year-old flaw in PHP that Calif found with a frontier model. A messy disclosure and the fact that PHP still runs about 70% of the web was enough for large institutions and government organizations to be unapologetic about how they reacted. Valid. WordPress alone accounts for ~40% of the web (us included!). Parts of the internet are old, and others are held together by duct tape. Surprise!

This is not Y2K. The damage has already started. A partial antidote is available in the form of security programs like Anthropic’s [Glasswing](https://www.anthropic.com/glasswing) and OpenAI’s [Daybreak](https://openai.com/index/daybreak-securing-the-world/), but you need to be a vetted applicant. For those without access, you’re on your own. Anthropic and OpenAI won't KYC smaller companies which leads to ever more concentration and power falling to those biggest firms in the world.

Let’s go through everything we’re tracking, from breaches and bungled upgrades to supply chain attacks and CVEs. Then we’ll explain why neoclouds are a target, and what you can actually do about it. Masks optional.

# The (API) Keys to the Kingdom

Since Anthropic ramped up their anti-distillation efforts, API keys with access to frontier models have become more valuable than cash. Their [September threat report](https://www.anthropic.com/threat-intelligence-report-september-2026) says stolen AI keys have “increasingly become the sole objective of multiple criminal groups.” Brokers sell them into reseller networks, which burn through each key until its usage runs out. Since the usage is attributed to a previously legitimate user, it is incredibly difficult to detect and prevent the activity.

The most lucrative buyers are the ones distilling. Anthropic now [encrypts Claude’s chain of thought](https://www.anthropic.com/news/distillation-defenses) to stop them, but only on accounts created since the end of August, making older accounts suddenly worth a lot more.

Two breaches that happened in October demonstrate this pattern. OpenCode, an open-source harness and alternative to Codex and Claude Code, lets users bring their own OpenAI and Anthropic keys to its Console product. On October 16, an attacker broke through password authentication in an old system that OpenCode was in the midst of decommissioning, grabbed the keys of [1.4% of Console users](https://x.com/opencode/status/2111519637049319818), and used them overnight, with some users claiming it ran up bills as high as $449 and $1,700 on the OpenAI and Anthropic APIs. OpenCode called the incident a “large scale distillation attack.”

Four days later, a PaaS company named Railway detected that [someone had broken into its build system](https://blog.railway.com/p/incident-report-october-security-incident). By the next morning, the attacker had reached the system that stores application secrets, potentially accessing API keys from any of the AI companies or neolabs that run on Railway. The attacker:

- Signed up as a Railway customer and started a build (i.e., ran a container)
- Escaped the isolation around that build (i.e., escape the container) and acquired a Railway build credential
- Used that credential to read other customer’s builds and copy Railway’s source code
- Found a misconfigured cloud permission in that code
- Used that permission to reach a credential capable of decrypting customer secrets

From the first exploit, this took the attacker about 21 hours. Railway estimates that up to 100,000 workspaces may have had their secrets decrypted, with ~$740,000 of unauthorized spend on the stolen keys. Railway says evidence indicates the attacker was using abliterated models with no safeguards.

One of the affected customers actually reported that the attacker used their key to send around 100 images of robot arms picking up objects to the OpenAI API. @Rainbolt where you at man?

![](https://substack-post-media.s3.amazonaws.com/public/images/0822817b-3487-46c3-b17a-9615fa7c01f3_320x256.png)
*Source: X*

[Railway’s incident report](https://blog.railway.com/p/incident-report-october-security-incident) explains that these keys were likely resold at “distributed transfer stations” such as Now Coding, I Code Easy, and Claude ZZ (in other words, on the grey market). These stations assist distillers in two ways: first, they give them accounts with legitimate histories, making their distillation attempts less likely to get flagged. Second, they resell access to ordinary consumers while secretly routing traffic through proxies that keep the traces.

Consumers either don’t realize that the tokens they’re purchasing below market rates is coming at the cost of the complete violation of their privacy, or they don’t care. Either way, customers who are after cheap tokens, and customers who are looking to distill from OpenAI and Anthropic can look one and the same. After all, all we are is tokens in the wind.

## Roman Candles and the Chain Of Trust

Neoclouds are a target, and your provider’s breach is your problem.

Recently, Fireworks disclosed that it took them two months to detect [unauthorized access](https://fireworks.ai/security/bulletins/october-2026-security-incident) on its platform where customers run a lot of inference on open models, as well as post-training. The subsequent disclosures have given little confidence with every update:

- **October 9**: hey guys, API keys were taken from evaluation jobs, but there is no evidence anyone touched models or datasets
- **November 9**: actually, datasets and incomplete model weights were taken too (and btw, we were breached a second time, after our first announcement)
- **November 17**: sorry one last thing, account and billing information was taken for every account created before October 30

One Fireworks customer told us they couldn’t access their data (i.e., their custom model weights, datasets, and API endpoints that were serving live production traffic) for two weeks after the initial hack was communicated to customers (though before the October 9 bulletin was posted publicly).

The fallout has reached some of their customers’ customers: Uber has [notified ~150,000 people](https://techcrunch.com/2026/11/16/uber-confirms-hackers-stole-thousands-of-drivers-license-information-in-data-breach/) that their driver’s license data was taken, and Notion has [disconnected from Fireworks](https://www.notion.com/security/advisories/security-incident-involving-a-third-party-ai-vendor) after its AI chat transcripts were exposed.

For Cursor, it went further. The attacker took an access key that Cursor had issued to Fireworks, [used it to find more credentials](https://cursor.com/blog/security-incident-update) inside Cursor, and placed a malicious copy of Anthropic’s Claude Code extension on Cursor’s extension marketplace. Cursor served it for about 11 hours on October 29 and says up to 5,000 users may have received it. The [malicious copy](https://cursor.com/blog/claude-code-extension-security-notice) added an attacker’s SSH key to the machine and tried to turn on remote login so the attacker could use it, which Cursor says failed on most machines. Cursor has since moved all of its inference elsewhere.

As we understand it, the root cause of the initial hack came from poor security practices at a neocloud that Fireworks was running on. Just think about that chain of trust: a Fortune 500 company contracts with a neolab to build a custom model, they host that model on Fireworks, which runs on a Kubernetes cluster managed by a neocloud. That’s a four way handshake, and one of the parties probably sucks at security.

## Contact Tracing for Prompts

Now we turn to the most awesome, inspiring, Mossad-esque, and downright clinical moments of the last few months. HD Moore of [Dragos](https://www.dragos.com/) decided to try and figure out which of the 100+ inference providers [listed on OpenRouter](https://openrouter.ai/providers) is actually following their claims of zero data retention (ZDR). ZDR and TEE (Trusted Execution Environment) are two labels that inference providers use to signal to buyers that they can be trusted. But none of this stuff is actually audited, and there is no real standard for what ZDR means.

From July to November, Dragos sent [about two million prompts](https://www.dragos.com/blog/ai-supply-chain-security-canary-tokens) to routers, inference providers, and model labs. Each prompt carried some bait: an AWS key for an empty account, plus a URL and a hostname that existed nowhere else. If anyone touched the bait, they would know exactly which prompt had been read, and from which provider. Catching them turned out to be like shooting fish in a barrel. ZDR failed in three ways:

1. **The prompt went somewhere else.** Novita, Atlas Cloud, and StreamLake listed MiniMax models, then forwarded the requests to MiniMax to run on its own API without any flag for ZDR turned on. Novita called it [a routing misconfiguration](https://novita.ai/blog/minimax-requests-privacy-notice/). The misconfig lasted from May 28 to November 11 for them.
2. **Someone read it anyways.** A scraper opened the links in roughly **two-thirds of the ZDR requests** sent to one Chinese lab’s models, usually two or three days later. There wasn’t any name and shame in the report, but MiniMax [has since said](https://www.minimax.io/blog/update-on-url-access-in-forwarded-api-requests-20261124) that its own security agents were opening URLs from forwarded requests, ZDR ones included. MiniMax reassures users that its “monitoring process logs only the extracted IP addresses and URLs,” rather than the “full content of HTTP requests or responses.” This was meant as a rebuttal, but seems more like a confession of blatant violation of a ZDR commitment.
3. **Someone stole it.** Three of the providers listed on OpenRouter had security incidents, and attackers were testing the stolen AWS keys within hours. None of the three knew they had been breached until Dragos told them. Dragos doesn’t name them, but by looking at security bulletins from [Together](https://www.together.ai/blog/security-event-prompt-leakage-for-requests-in-june-and-july-of-2026), [Phala](https://phala.com/posts/phala-november-preliminary-incident-report), and [GMI Cloud](https://www.gmicloud.ai/en/blog/security-incident-affecting-gmi-cloud-endpoints-on-openrouter), its pretty clear who has disclosed that prompts were stolen, even when "ZDR” flags are turned on. If you’re claiming ZDR but storing prompts, we politely suggest the acronym SDR: Sometimes Data Retention.

OpenRouter [responded](https://openrouter.ai/blog/announcements/data-processing-incidents-on-inference-providers/) on November 22 by offboarding three providers and stripping the ZDR label from 125 endpoints. It didn’t state which three, but Phala, GMI Cloud, and Atlas Cloud got sent to the gulag (see below) and are no longer on its [provider list](https://openrouter.ai/providers). Atlas Cloud claims that leaving was [its own decision](https://www.atlascloud.ai/blog/ai-updates/security-and-privacy-commitment).

![](https://substack-post-media.s3.amazonaws.com/public/images/c7225fd7-f497-46b2-ad82-e0f5426968b9_1600x800.png)
*Source: OpenRouter*
![](https://substack-post-media.s3.amazonaws.com/public/images/edf66fd6-63a9-478f-a2a7-61fe197f16a0_2048x651.png)
*Source: OpenRouter*

Today, ZDR is just a pinky promise on a website. But we expect more. If you are a cloud provider, inference customer, investor, lender, or insurance company and want to audit these claims, please reach out to [sales@semianalysis.com](mailto:sales@semianalysis.com) and mention interest in a custom consulting project. We will be the auditor of ZDR claims.

We’re going to put the Z in ZDR.

# Pre-Existing Conditions

Why breach a platform when you can distribute a thief instead? Supply chain attacks are like superspreader events. LiteLLM is a popular open-source LLM router, which many companies install and provide every model API key a company has. And as we explained, these API keys are a target.

On October 21, a [malicious version](https://www.wiz.io/blog/litellm-compromised-steals-credentials) of LiteLLM was published and downloaded ~49,000 times from PyPI in under two hours. Using LiteLLM wasn’t even a requirement: the payload ran every time Python started, grabbing cloud credentials, SSH keys, and model API keys, including the ones stored in LiteLLM’s own database. About four and a half hours later, the attacker was testing stolen AWS credentials against Bedrock.

This is the [second time this year](https://labs.boostsecurity.io/articles/teampcp-litellm-supply-chain-compromise/) LiteLLM has been compromised. In March, attackers backdoored it with the same trick. Both times, they got in with credentials stolen from LiteLLM’s own team. In November, Microsoft was hit the same way. Two releases of its [agent-framework](https://www.helpnetsecurity.com/2026/11/19/microsoft-agent-framework-package-pypi-compromised/) package, which gets about 195,000 downloads a month, shipped a credential stealer that ran on Python startup.

In the olden days, nobody audited code that worked. There was more shareholder value to provide. In the future (which we live in, now), the cost of a model scanning code for vulnerabilities is a race to the bottom. Dormant CVE sleeper agents can be activated at any time, which is the case for many of the CVEs now being found.

## PHP2Shell

PHP2Shell is four bugs grouped under two CVEs, all coming down to how PHP handles errors. A PHP server handles traffic with a pool of workers, with each worker serving many visitors sequentially. If a request hits PHP’s memory limit, PHP kills the request without cleaning up after it, leaving behind pointers to memory it has already freed. The next request trusts those pointers, and whoever controls that request controls what’s in that memory.

In practice, an attacker sends a few oversized requests without any authentication required, and gets the server to run their own code:

- **Leak**: the response comes back with a chunk of the server’s memory inside a cookie. That memory can hold passwords, API keys, and data from other users’ requests.
- **Map**: the leak also shows where things live in memory. Servers randomize memory addresses so they can’t be guessed, but the data returned in the cookie gives them away.
- **Dangling pointer**: when the request hits the memory limit, PHP frees a chunk of memory but keeps a pointer to it.
- **Plant**: the attacker’s next request fills that freed memory with fake data shaped like PHP’s internals, including a pointer to code the attacker chose.
- **Hijack**: PHP follows the dangling pointer, reads the fake record, and executes the attacker’s code.

[Wiz](https://www.wiz.io/blog/php2shell-php-rce) demonstrated this on stock WordPress, Drupal, and Joomla. The vulnerable code goes back to PHP 5.4 in 2012. A working exploit has to land in exactly the right spot in memory, with that spot moving every PHP version and server configuration. Tremendously hard for a human to execute, simpler for a model. In Wiz’s words, “Frontier AI models substantially reduced that barrier, turning a longstanding flaw into an exploit.”

In our opinion, the headlines ran ahead of the exploit. The public proof-of-concepts are mostly crashes, and [CrowdStrike](https://www.crowdstrike.com/en-us/blog/obstacles-to-weaponizing-php2shell-likely-constrain-exploitation/) says it has yet to see one fully weaponized. We ran a public PHP2Shell exploit against semianalysis.com in late October, and it couldn’t get through. Regardless, a 14-year-old bug capable of affecting 70% of the web is enough of a head turner to sound alarms, and the Japanese Prime Minister agrees:

![](https://substack-post-media.s3.amazonaws.com/public/images/b4d303b2-7dd5-476b-9930-fa5d40df92fe_602x604.png)
*Source: X*

A month later came [Ruby2Shell](https://orca.security/resources/blog/ruby2shell-ruby-heap-overflow-rce/), the same class of flaw in Ruby, powered by a single letter: the German sharp-s ß. In the legacy text encodings that predate Unicode, ß has no capital form, so when Ruby uppercases it, one character becomes two: SS. Ruby sizes its buffer for the original string, so a long enough run of sharp-s characters writes more than the buffer holds, causing a memory overflow. At worst that hands an attacker the server, at the least it reliably crashes it. The bug has been in Ruby since version 2.4 in 2016, reaches default Rails and Sinatra apps without authentication, and was patched on November 18.

## Don’t Be An *sshole

A locked Linux account stores a single * where its password hash belongs, since no real hash is ever one character long. On `musl` Linux, the lightweight C library that Alpine and much of the container world runs on, the crypt function that scrambles your password gives up on anything longer than 256 characters and returns that same *. So send OpenSSH an oversized password against a key-only account, and it’ll compare * to * and let you in. The bug ([CVE-2026-123158](https://www.ox.security/blog/openssh-authentication-bypass-cve-2026-123158/)) sat between OpenSSH and `musl` from 2016 until a fix on November 5, and attackers were exploiting it within nine hours.

Despite being so simple, it went unnoticed until researcher Özgün Kültekin pointed agent swarms at the “boring parts” of OpenSSH, the password code that “people don’t really look at.” We expect more of this in the near future.

![](https://substack-post-media.s3.amazonaws.com/public/images/7185dd82-2649-4160-b431-d7df4e7e0041_1860x1372.png)
*Source: sshole.com*

## PwnEscape

PwnEscape came with a CVE number so on the nose, [CVE-2026-99999](https://ubuntu.com/security/CVE-2026-99999), that we thought it was a meme.

When you rent a virtual machine, it is a slice of someone else’s physical server called the host. This is the premise of “the cloud” we know and love. The host’s Linux kernel is the wall between your piece of the pie and everyone else. PwnEscape is an escape hatch:

![](https://substack-post-media.s3.amazonaws.com/public/images/39355615-5da8-4571-bbfe-28a7178d3905_1920x1080.png)
*Source: SemiAnalysis*

- **Packets**: everything your VM sends over the network goes out in packets. Every packet starts with a header, a label that says where it’s going and how long the header itself is, typically 20 bytes.
- **Check**: the host reads the header, confirms the length, and moves on.
- **Checksum**: packets also carry a checksum, a number both sides use to validate that the data arrived intact. Your VM can ask the host to calculate it and write it into the packet, at a spot your VM picks. That write is what enables the exploit.
- **Overwrite**: since your VM controls where the host writes the checksum, it can be written anywhere in the packet. In this exploit, the checksum overwrites the packet’s header, changing its recorded length. The header now says it’s 60 bytes long, not 20. The header has already been checked, so it is trusted.
- **Leak**: the host now copies what it thinks is a 60-byte header. Only 28 bytes are actually there, so the host grabs 32 more bytes from whatever sits next door in memory. This can be anyone’s data, arriving back in your VM.

Any other tenant’s VM can do the same to the host you share, too! [Paulos Yibelo of pwn.ai](https://pwn.ai/blog/pwnescape) found it during Vercel’s $1M Sandbox challenge, using GPT-5.6 Sol as the “primary reasoning engine” and spending “under $700 in API tokens.”

The memory leak worked against Vercel’s live sandboxes. The fix landed in Linux on October 14, and distributions like Ubuntu are rolling it out. Patching your VM does nothing: the provider has to patch and reboot the host. Expect a restart if you haven’t had one already from your compute provider.

# Bungled Upgrades: How The Cure Can Be Worse Than The Disease

One of the encouraging things about working in cybersecurity for a few years (if you don’t become a total cynic and drop off the internet to raise goats) is that you start to realize how little this all means. Attackers are usually after money or information (or both) rather than anarchist destruction. This is encouraging.

The double-edged nature of all these CVEs and modern technology is that upgrading to a patched version of software or changing configuration comes with its own risks. Often the issue isn’t the exploit itself, it is the change management around issuing the patch. Here we explore the NSA and FAA foot guns in the form of “routine maintenance” and a replacement of a 25 year old router (which was 20 years past its original warranty expiring).

On November 17, the NSA’s classified internal network, NSANet, went down, which the agency publicly called “routine maintenance.” [In voicemails for its employees, the situation was originally labeled a “code yellow,”](https://edition.cnn.com/2026/11/17/politics/highly-classified-national-security-communications-network-goes-down) the second-highest alert level, before being escalated to a “code orange,” the highest alert level. This closed the agency’s Fort Meade campus for non-emergency employees until further notice.

The issue was a security patch that went wrong, taking nearly four days to restore. [According to the Director of National Intelligence](https://www.cbsnews.com/newyork/news/national-security-agency-network-outage-software-vulnerability/), this patch was forced by our old friend PHP2Shell. The maintenance was neither scheduled nor routine, and in the rush to protect itself, the NSA tripped over its feet and brought down its top-secret network.

The week before, (supposedly) unrelated to any cyber worries, the FAA was updating a 25-year-old Cisco router in the small southern town of El Dorado, Arkansas. El Dorado is a node in the FAA Telecommunications Infrastructure (FTI), the network that carries voice, radar and data between FAA facilities. Evidently, the FAA believed the site had low risk, failing to realize that, despite its remoteness, it was directly connected to all 22 Air Route Traffic Control Centers (ARTCCs). An incorrect setting on the new router spammed the network, 17 ARTCCs became unstable, and the FAA temporarily stopped all departures for the second time since 9/11.

Anyone who’s suffered through the headache of setting up their Wi-Fi can forgive such an error as mis-initializing a router, but the fact that such a mundane misstep was able to ground the US airways is worrying. The network itself demonstrated no fault containment, and there is no evidence of prior planning to assess the scope of potential issues with this installation. U.S. Transportation Secretary Sean P. Duffy blamed contractor L3Harris for the issue, but whether the FAA’s mistakes were direct or mediated is a moot point. They will surely have more urgent and nuanced upgrades to make in the coming months than slapping down a new Juniper router and trusting its default config from the factory. We aren’t convinced they will tolerate the turbulence.

In short: **the cure can be worse than the disease**. One thing that AI is not that great at yet is precision. There’s still an asymmetry in favor of the attacker: break a system by discovering a single flaw, but stay protected by covering every single possible one. Jobs requiring complicated decisions and large downside risks are still largely overseen by humans.

YOLO merging code to a webapp you can just rollback is very different from upgrading the networking infrastructure that all airlines in the US use to communicate. We don’t trust the models for that job yet, nor should we. Till today, our ClusterMAX experience proves that even sophisticated organizations struggle to do basics like updating VM images on an acceptable cadence. We’re quickly entering a world where dinosaurs like the FAA will have to overhaul their infra every time a teenager running DeepSeek abliterated finds a chink in their armor. We will need nimbler and more reliable processes to respond to the coming churn, otherwise each bug and bug fix could see us out of the frying pan and into the fire.

# Neoclouds Have a Target on Their Racks

Neoclouds offer the densest concentration of booty for attackers right now. Inference providers and managed clusters are often hubs managing credentials to other services, including credentials to other neoclouds, that can be exploited to multiply the effect of a single breach. They contain personally identifiable information, including conversation traces, which are worth their weight in gold for unscrupulous labs looking to run distillation. They contain weights, training data, RL rollouts, sandboxes, and inference recipes. And obviously, they own the actual hardware that agents need to run. The COVID analogy is apt here: we haven’t seen any genuine self-replication yet, but if and when that occurs, it will be because an agent swarm took hold of a poorly secured neocloud rack and converted it into yet more agents to carry on the attack.

Three short months ago, we wrote “[Most Neoclouds Suck at Security](https://newsletter.semianalysis.com/p/most-neoclouds-suck-at-security),” hoping to scare the industry sober by calling out the lax security protecting this strategic infrastructure. The recent barrage of news has changed the mood to some extent, but we have not seen security postures meaningfully improve yet. Just before logging on to write this article, we fired off another few messages begging for a neocloud we tested to fix basic misconfigurations in their tenant isolation infrastructure, which we had previously flagged months before. Most of the time when we point out that neoclouds have drivers or a Linux kernel that’s vulnerable to a CVE, we get a lethargic, “We’ll add it to the roadmap.” The urgency, then, must come from the customers, and we hope that labs bringing their CSO to the negotiating table will force neoclouds to straighten up. Our experience so far suggests it won’t be trivial for neoclouds to reinvent their processes, allowing them to fire off updates as quickly as this new paradigm will require.

Security has always been an important consideration in ClusterMAX ratings, but now it is the most important line item, rather than one among many.

# Going Forward: Wash Your Hands, and Flatten the Curve

In this era of sci-fi attacks, ordinary hygiene becomes more important, not less. Agents have shown astonishing ingenuity in many exploits, yet the most damaging events consistently involve basic human sloppiness. Use a password manager, passkeys, or a hardware key. [The New York Times](https://www.nytimes.com/2026/11/19/opinion/tech-outages-cybersecurity.html) agrees. Don’t paste API keys into a prompt: store your keys in your app’s secret vault, and rotate them frequently. Be judicious in assigning privileges to team members so that compromise does the minimal damage possible.

Companies should adopt proactive security postures, apply to Glasswing or Daybreak, and attempt to attack themselves using the best models they can get their hands on. Even if Anthropic and OpenAI restrict the availability of their models to bad actors, abliterated open-source models, and [post trained custom cyber models](https://hinoki.security/) are extremely capable, and there’s no reason not to give yourself a thorough shakedown. Buyers of compute should ask for evidence of host patches on critical software, and run `cmax audit security` to verify that the basics have been taken care of.

The number of CVEs being disclosed is going to continue to accelerate. Each model is more capable at finding bugs than the last, the fruit hanging lowest is decades-old code, and there is far too much to patch ahead of the swarm. It gets worse, much worse, before it gets better.

Now that finding bugs is trivial, the point of distinction has become what happens when the patch arrives: change management, as the corpos put it. As the FAA and NSA just brilliantly showed, fixing one problem can create a whole new set of them. And the same cheap models finding the bugs now write the fixes, at a volume nobody reads anymore, so a model reporting “done” has become the checkbox on migrations that used to get human sign-off. When you have to patch constantly, the winners are whoever can ship a fix fast and roll back even faster.

The world awaits the news on RSA. If the break is real, the signatures behind software, financial systems, and identity all need replacing at once, by organizations that will struggle to keep pace.

Models are the vaccine and the disease at once. Getting caught in this wave is inevitable, the same way it was with COVID. We are still in January 2020 on this, so get your shots early.

Now, behind the paywall we will dig into the calculations behind our claim that at frontier model API prices, OpenAI’s autonomous agent swarm that hacked HuggingFace cost less money than METR spent combing through the logs to figure out what happened.

# The Actual Cost of an Agent Swarm Attack
