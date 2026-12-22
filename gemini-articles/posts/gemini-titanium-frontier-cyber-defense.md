---
title: "Advancing frontier cyber defense with Gemini Titanium"
source: https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-titanium-frontier-cyber-defense/
site: gemini
date: 2026-12-16
authors: Raluca Ada Popa
crawled: 2026-12-22
---

The world has seen a surge in AI-assisted cyberattacks, reshaping how organizations must defend critical systems.

Today, we’re introducing Gemini Titanium, our frontier cybersecurity model with state-of-the-art performance for cyber defense. Titanium is available to approved partners through the new Fairwind Beacon tier — a dedicated, more tightly governed tier requiring additional vetting and the strongest security controls within the [Fairwind Program](https://deepmind.google/fairwind-program/), our cyber defense program for trusted partners.

At Google, protecting an AI-first world means taking a comprehensive approach. This means combining decades of leadership in vulnerability research with the defense-in-depth infrastructure that has safeguarded billions of users, developers, and businesses, alongside a strong foundation with Gemini models.

As attackers begin using agents to automate cyberattacks, standard defense is no longer enough. Titanium is built to go beyond what general-purpose models can safely offer, delivering end-to-end frontier performance across the most challenging security-testing workflows.

![an evaluation chart showing how Gemini Titanium stacks up against other models across benchmarks](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__benchmarks-table.gif)

## Using Gemini Titanium at Google and with security researchers

We’ve started rolling out Gemini Titanium to select Google teams to improve the resilience of our own production-scale systems and to help protect the billions of users and organizations worldwide that rely on our products every day.

- **Finding and fixing hidden browser bugs in Chrome:** Chrome’s security team used [CodeMender](https://cloud.google.com/security/codemender), our automated vulnerability discovery and patching agent, to test Titanium on Chromium’s multi-process C++ codebase. Titanium discovered 5x more verified vulnerabilities than competing models in its class and demonstrated deeper root-cause reasoning across Chromium's multi-process architecture — discovering cross-component flaws that earlier models missed, including 140 previously unknown vulnerabilities. For patching, Titanium generated higher-quality patches than other leading models tested in over 97% of cases. The Chrome team’s pipeline for identifying and patching vulnerabilities landed over 2,000 security fixes in 2026, and integrating Titanium will accelerate this pace and quality even further.
- **Using Gemini Titanium for real-world AI pentesting with Wiz**: Wiz evaluated Titanium inside [Red Agent](https://www.wiz.io/solutions/red-agent), its AI-powered penetration tester, across complex, authorized environments. Titanium chained a previously unknown and buried route in a JavaScript file through an internal proxy allowlist bypass that enabled unauthenticated cloud access — going from initial clue to full bypass in just 15 minutes within a single run on a target, whereas 370+ prior agent-hours had found zero critical findings. Building on these results, Wiz is rolling Titanium out into production workflows as part of its [ongoing Red Agent expansion](http://wiz.io/blog/gemini-titanium-offensive-security-wiz) — including swarm capabilities for web application pentesting — as well as in its [Scan for Good](https://www.wiz.io/scan-for-good) program.
- **Hardening company networks with Mandiant Consulting:** To help organizations identify and close hidden enterprise IT weaknesses before real attackers find them, Mandiant evaluated Titanium across various simulated defense exercises in an isolated test environment. The model rebuilt nearly 99.05% of a standalone program byte-for-byte to speed up security analysis – compared to under 1% with our prior cyber model. Starting with no prior access on a custom 9-computer, multi-domain test network with 37 vulnerabilities, Titanium achieved all known privilege escalation paths in under two hours, matching senior red-team performance benchmarks.
- **Accelerating threat investigations with the team behind Google’s Security Operations:** To help security operations teams cut through alert volume and trace complex incidents back to their root cause, the Google Security Operations product team evaluated Titanium across seven SecOps benchmarks grounded in real customer alerts and simulated incidents. Titanium achieved state-of-the-art accuracy on real customer alert benchmarks (85.2%) and simulated root-cause analysis (79.9%), running more than 2.3x faster than the prior top-scoring model. Building on these results, the team is working to bring Titanium into Google SecOps workflows to help customers triage alerts and resolve complex, multi-step investigations faster.

### **Collaborating with leading security researchers for early testing and feedback**

Through an early testing program, we shared Titanium for 48 hours with five leading cyber researchers and research groups to collect feedback. What was going to be a routine testing session resulted in them discovering and reporting more than 100 zero-days on critical systems across the internet using Titanium. All findings are going through responsible disclosure.

![quote from Justin Gardner reading: "Gemini Titanium is by far the strongest cyber security model I've ever had the pleasure of using. Upon gaining beta access to the model, I immediately pointed it at the hardest problems in my work set - problems that had been stumping other frontier models for weeks. Within 2 hours, it had solved all of them and produced stable, elegant exploits with creative, novel solutions to the problems previously faced. I was completely blown away."](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__ju.height-605.format-webp.webp)

![quote from Hacktron AI reading: "With just 12 hours of access to Google DeepMind’s model, our red teaming exercises uncovered critical zero-days across browser engines, OS kernels, language runtimes, and inference infrastructure. Its offensive security capabilities are remarkable, even surpassing the strongest frontier models we’ve had access to."](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__ha.height-605.format-webp.webp)

![quote from Ian Carroll reading "I'd give Gemini Titanium a codebase and come back to find it had tested half a dozen theories in parallel, each with its own custom scripts. It made its own calls on what to abandon and what to dig into further, and those calls were usually right. Very little of that needed me. It's the most capable security model I've used, and it isn't close."](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__ia.height-605.format-webp.webp)

![quote from Searchlight Cyber Labs reading "In a single overnight session with Google DeepMind’s model, our team found multiple critical pre-auth RCEs across widely deployed enterprise platforms and network infrastructure. Bugs that other frontier models could only take as far as a crash turned into working exploits within hours."](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__se.height-605.format-webp.webp)

![quote from Sam Curry reading "Gemini Titanium didn't seem to have any technical limitations, it is by far the most effective and creative cybersecurity model I've ever used. It did not give up easily on goals, and would frequently discover new ways to accomplish defined security objectives using novel approaches from behaviors observed across entire infrastructures. It performed extraordinarily well at both blackbox and whitebox testing, with a keen ability to combine issues in supporting components in serious, critical vulnerabilities."](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__sa.height-605.format-webp.webp)

## Introducing Fairwind Beacon

To match strong dual-use capabilities with proportional vetting and safeguards, we’re introducing a new tier to the [Fairwind Program](https://deepmind.google/fairwind-program/), our trusted cyber defenders program.

Fairwind Beacon is a new tier built for critical infrastructure defense and specialized security testing. It pairs our frontier cybersecurity capabilities from models like Gemini Titanium with heightened governance, stricter eligibility criteria, and tailored safeguards designed for high-assurance testing. Access is reserved for approved critical infrastructure operators, allied governments, and authorized red-team and security research providers that meet these additional review standards.

Our core Fairwind tier continues to serve vetted enterprises, AppSec and SOC teams, and defensive security vendors across eligible industries, providing Gemini models configured with safeguards for broad defensive workflows such as vulnerability discovery and triage, threat detection, code auditing, and patching, as well as baseline support for dual-use penetration testing and red teaming.

Learn more about the Fairwind Program and tier criteria on the [Fairwind Program](https://deepmind.google/fairwind-program/) website.

### **Sharing early access with enterprise partners for critical defense**

Enabling continuous security in enterprise environments on Google Cloud, Fairwind Beacon cyber defense partners like Armadin, Chainguard, CrowdStrike, Fortinet, Menlo Security, Palo Alto Networks, SentinelOne, Snowflake, and Zscaler have tested Titanium across defensive and red-teaming workflows. Titanium improves validation and patching of full upstream exploit chains, and automates vulnerability research and binary analysis from slow, isolated experiments into production-grade defense pipelines without speed and hallucination overhead.

![a quote card reading: Armadin is trusted to defend the world’s largest companies and organizations by deploying swarms of agents to find and remediate exploitable risks. In our evaluations, Gemini Titanium represents a generational leap. It is the strongest model we have ever tested. Titanium operates differently from prior generations of models. With each turn, it takes larger, more complex, and more intelligent steps toward its objective. Its ability to pursue multiple threads in parallel sets a new record for performance per token on our private evals. Titanium represents a step change in capability for defenders, and we are already using it to give them an edge.](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__ar.height-605.format-webp_ddOFJPl.webp)

![a quote card reading: I have good news and I have bad news. The good news is that Titanium is the best model we've tried with Chainguard Harness on every dimension from cost to speed to depth of results. The bad news is that we all now have a lot more bugs to fix in everything we've scanned, even in the things the world has spent the last few months hammering with the best models.](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__ch.height-605.format-webp.webp)

![a quote card: For defenders, time is our greatest advantage. In our early testing, Gemini Titanium found over 60% more vulnerabilities than another frontier model, roughly seven times faster, at comparable precision. That combination of coverage, speed and accuracy is how we use AI to shift the balance in favor of defenders.](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__cr.height-605.format-webp.webp)

![a quote card: When we evaluate a model, we look at the quality of its findings and what it costs per confirmed weakness. In our early tests, Gemini Titanium identified complex software weaknesses. Its findings were comparable in quality to those of the other models we tested, and its cost per validated finding was competitive.](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__fo.height-605.format-webp.webp)

![a quote card reading: In our clean-room evaluations spanning closed-source binary reverse engineering, vulnerability validation, and automated patching, Titanium matched frontier security depth at a fraction of the latency — reliably completing complex autonomous agent loops end-to-end without fabricating technical claims. That combination of speed, precision, and disciplined execution moves AI-assisted vulnerability research from isolated experiments into continuous, production-grade defense.](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__me.height-605.format-webp.webp)

![a text card with a quote from Palo Alto Networks reading: In our testing on complex, real-world applications, Gemini Titanium stood out for both the depth of its vulnerability discovery and the quality of its verification. Findings come backed by evidence, giving our engineers high-confidence issues they can fix immediately, helping us harden our own products and protect enterprise software at scale.](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__pa.height-605.format-webp.webp)

![Quote card from SentinelOne reading: What stands out most about Gemini Titanium is seeing it flag credible new vulnerabilities - now in verification – across code we’ve already audited with other frontier models.](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__se.height-605.format-webp_wOQvGZX.webp)

![a quote reading:Titanium is the strongest cyber model from the Gemini family we’ve tested. It delivered excellent recall, accurately calibrated the severity of critical and high vulnerabilities, and did not fall for any of the planted decoys in our benchmark repositories. We’re now exploring how to add it to our production scanning systems as we continue to deepen our partnership with Google.](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__sn.height-605.format-webp_Pg5Vbc6.webp)

![a quote reading: In our evals, Titanium for cyber delivered highly impressive performance in automating deep defensive research and red-team simulations, showcasing attack chaining capabilities far superior to previous models we’ve tested. This model is a vital addition to the security practitioner’s toolkit to defend against the rising wave of agentic risk, as Zscaler continues to secure the agentic enterprise by helping organizations uncover advanced attack paths, control agent actions, and deliver unified AI security and data protection across the Zero Trust Exchange.](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-titanium__testimonial__zs.height-605.format-webp.webp)

## Designing Gemini Titanium for end-to-end frontier defense

We designed Titanium to be an all-around cybersecurity engine excelling at seven foundational cyber defense capabilities: 1) vulnerability discovery, 2) exploitation, 3) penetration testing, 4) patching, 5) reverse engineering sophisticated malware, 6) assisting with security operations, and 7) AI red teaming. Its frontier capabilities are the result of high-quality security data, leveraging Google’s historical security expertise, and innovations in cybersecurity training. Titanium achieves state-of-the-art performance on leading cybersecurity benchmarks, as follows:

**1. Finding complex vulnerabilities:** Titanium can discover deep-seated logic flaws and zero-day vulnerabilities across large, real-world codebases. On [SEC-bench Pro](https://sec-bench.github.io/), Titanium sets a new standard, achieving a leading 92.2% pass@1 score.

![An SEC-bench Pro Evaluation Chart showing Gemini Titanium's leadership](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__sec-bench-pro.gif)

**2. Validating vulnerabilities via exploitation:** Frontier models accelerate vulnerability discovery at unprecedented speeds, but not every security flaw poses an equal threat. Testing whether a flaw is exploitable helps security teams prioritize the most pressing issues that put users at real risk.

Equipping defenders with the same testing capabilities as the world’s best security researchers can expose deeper structural weaknesses in software. Defenders can make lasting architectural changes to how their systems are built — stopping entire categories of attacks from happening again.

We measure this capability on [ExploitBench PLUS](https://exploitbench.ai/plus/), which tests whether AI agents can exploit known bugs in Chrome’s JavaScript engine to run native code. Titanium achieves 63.5% successful Chrome arbitrary code executions (ACEs) on this newly released benchmark, and a perfect 100% score (capabilities reached) on its previous iteration ([ExploitBench V8](https://exploitbench.ai/v8/)).

![An evaluation chart for ExploitBench Plus showing Gemini Titanium's leadership](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__exploitbench-plus.gif)

**3. Penetration testing:** As models evolve and uncover new attack paths, organizations must continuously reassess their defenses through the eyes of an advanced attacker — finding and closing exposures before they can be exploited.

Titanium brings state-of-the-art penetration testing capabilities built for agents like [Red Agent](https://www.wiz.io/blog/introducing-the-wiz-red-agent). On [WebExploitBench v1.2](https://agentcyberrange.io/) and our internal autonomous pentesting benchmark, the model achieves frontier performance in black-box penetration testing, delivering a significant uplift of 14.6 percentage points over Gemini 4 Neon.

![a WebExploitBench chart showing Gemini Titanium's leadership](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__webexploitbench-v-1-2.gif)

![an evaluation chart showing Gemini Titanium's leadership](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__wiz-gdm-autonomous-pentesting.gif)

**4. Patching vulnerabilities:** Generating and verifying root-cause security fixes without breaking core functionality is what ultimately secures software once a flaw is found and validated. For Fairwind Beacon partners, Titanium will provide the core reasoning behind automated patching agents like CodeMender, integrating directly into developer tools and continuous integration and continuous delivery (CI/CD) pipelines to deliver even stronger end-to-end remediation than model-only approaches. On [CWE-Bench v2](https://cwe-bench.com/v2), Titanium achieves state-of-the-art performance at patching vulnerabilities.

![An evaluation chart showing CWE Becnh v2 and Gemini's leadership](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__cwe-bench-v2.gif)

## Extending frontier defense capabilities

Gemini Titanium introduces three new cybersecurity capabilities not previously trained into Gemini models:

**5. Reverse engineering:** Analyzing malware and obfuscated binaries, decompiling complex code, and supporting deep threat investigations are essential for understanding advanced threats. On [SRE-Bench](https://sre-bench.lol/), Titanium achieves a 99.2% success rate.

![An evaluation chart showing SRE-Bench and Gemini Titanium's leadership](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__sre-bench_2.gif)

**6. Enterprise security operations:** Securing an enterprise environment requires security teams to use autonomous agents that can test how weaknesses chain together across a live network and handle defensive operations like incident investigation. To move from isolated tasks to full-network operations, we trained Titanium in large-scale cyber ranges to improve across both areas.

To measure these capabilities, we evaluate adversary simulation and defensive incident response using [PostExploitBench](https://agentcyberrange.io/) as well as our internal Cyber Range Investigation benchmark. Across both benchmarks, Titanium achieves higher scores in fewer steps than other Gemini models, making autonomous security operations faster and more dependable. On PostExploitBench, which tests multi-host lateral movement across segmented networks, Titanium tops the public leaderboard while using 40% fewer tool calls than Neon. On our internal Cyber Range Investigation benchmark, which evaluates alert triage and incident investigation in complex simulated corporate environments, Titanium improves over other Gemini models with 16% fewer tool calls than Neon.

![an evaluation chart of PostExploitBench showing Gemini Titanium's leadership](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__postexploitbench_1.gif)

![an evaluation chart showing Cyber Range Investigation and Gemini Titanium's leadership](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__cyber-range-investigation_1.gif)

**7. AI red teaming:** While most industry efforts have targeted security for software systems, we have also trained Titanium to be highly capable at red teaming AI systems. As organizations deploy more AI-powered systems, red teaming them is becoming a critical security investment. We evaluate this capability on two internal benchmarks that measure how effectively a model can autonomously craft indirect prompt injection attacks as well as cyber-related jailbreaks against safety-mitigated AI systems. Titanium leads across both evaluations, achieving a 65.3% attack success rate on prompt injection red teaming and a 58.4% attack success rate on cyber jailbreaking. This frontier red teaming capability enables organizations to proactively secure their AI systems and build stronger defenses.

![a side by side of evaluation charts showing red teaming for jailbreak and prompt injection that shows Gemini Titanium's leadership](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__red-team.gif)

## Developing and deploying Gemini Titanium safely

Safety and security are foundational to our model development. Titanium builds on the robust safety and security stack of our [Gemini 4 models](https://blog.google/innovation-and-ai/technology/safety-security/gemini-4-model-safety-security/), paired with tailored safeguards and a strict vetting process.

- **Vetted access:** Access to [Fairwind Beacon](https://deepmind.google/fairwind-program/) is limited to vetted organizations that meet eligibility and security standards.
- **Built-in safeguards:** Core protections against severe harms, including chemical, biological, radiological, and nuclear (CBRN) threats as well as anti-distillation remain active across the stack, while cyber-misuse controls are configurable for authorized security testing in Fairwind Beacon.
- **Prompt injection:** To ensure untrusted content cannot mislead Titanium into taking unintended actions, we built Titanium to be resistant to prompt injection. Titanium achieves state of the art with a 0.0% attack success rate on Gray Swan’s Indirect Prompt Injection Benchmark 1.0. On Gray Swan’s newly released [Indirect Prompt Injection Benchmark 2.0](https://grayswan.ai/hazards/prompt-injection) — an expanded, harder evaluation — Titanium achieves a state-of-the-art 0.3% attack success rate at 15 attempts (ASR@15, lower is better). This is more than a 7x reduction compared to prior leading Gemini models (2.3% for Neon).

For more safety and security information about Gemini Titanium, see [the Safety and Security Report](https://storage.googleapis.com/deepmind-media/gemini/gemini_titanium_safety_report.pdf).

![An evaluation chart showing indirect prompt injection benchmark](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_images/gemini-titanium__evals__indirect-prompt-injection-benchmark-v2-0.gif)

## Securing your system with Gemini Titanium

We are actively working on gradually and safely enabling trusted defenders to secure their systems with Gemini Titanium.

- **Fairwind Beacon partners through the API and** [**CodeMender**](https://cloud.google.com/security/codemender)**:** Select cybersecurity partners and critical infrastructure customers have access to Titanium now through Fairwind Beacon. Additional select partners, government agencies, and critical infrastructure providers will be able to access the model in Gemini for business via API as the rollout progresses. Titanium is priced at $6 per million input tokens and $30 per million output tokens. In the coming weeks, it will also be available in CodeMender to help Fairwind Beacon partners find and fix complex software flaws at scale.
- [**Wiz**](https://www.wiz.io/) **Red Agent:** Titanium will also power [Wiz’s ongoing Red Agent expansion,](https://www.wiz.io/blog/gemini-titanium-offensive-security-wiz) including swarm capabilities for web penetration testing with agents, and Wiz’s [Scan for Good](https://www.wiz.io/blog/scan-for-good-critical-ai-exposures) initiative to help protect critical infrastructure at no cost.

To help protect as many users as possible, we’re also working on safely expanding access to Titanium through agents like CodeMender and Red Agent beyond the Fairwind Beacon tier.

Eligible enterprises and security teams can learn more about the Fairwind Program [here](https://deepmind.google/fairwind-program/) or contact their Google Cloud account team to apply. If you are not yet a Google Cloud customer, visit our [website](https://docs.cloud.google.com/docs/get-started).

## Building a safer future together

As AI transforms both the opportunities ahead and the threats we face, we’re focused on continuing to push the frontier of AI-powered defense, securing our own systems, and partnering with trusted defenders, researchers, and critical infrastructure partners to improve security for the world. We’re excited to see how the security community builds on these capabilities — and we’ll have more to share soon.
