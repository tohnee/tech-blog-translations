---
title: "LLMs Are Eating Software"
date: 2026-12-03
source: https://locsic.com/thinking/software-form-agent-era/
crawled: 2026-12-10
---

# LLMs Are Eating Software

> 原文：[LLMs Are Eating Software](https://locsic.com/thinking/software-form-agent-era/) · Locsic Thinking

---

![LLMs Are Eating Software](https://locsic.com/media/articles/software-form-agent-era/en-cover-site-v2.png)

On November 30, the investor Andrew Wilkinson published a long post on X titled "Software Ate the World. Now It's Starving to Death." By his own account, he has spent the past twenty years buying and holding small and mid-sized software companies, and this time his verdict is close to final: as a business category, software is essentially over. Less than 48 hours after the post went up, its view count had passed 2.5 million.

The tremor Wilkinson picked up is real. We checked the 14 factual claims in his essay one by one: 9 hold up (3 of them with details overstated; see Appendix 1), 3 hold up in part, and 2 do not match their original sources. But beyond the discrepancies in individual figures, his essay leaves a much larger gap: **once the caller of software changes from "person" to "agent", software will not disappear as a whole; it will split apart again along the lines of the technical architecture.**

To put it in the language of software architecture, **LLMs are eating every "human-facing presentation layer," along with the half of the middleware layer that "handles workflow orchestration and glue connections"; the other half of the middleware layer, the core components in charge of identity and permissions, deterministic rules, state management and runtime governance, has not been eaten at all, and has instead become the heaviest new infrastructure of the agent era.**

The rest of this article follows that line. It first looks at what Wilkinson saw and at which two layers of spending he missed; it then works down the technology stack through five core questions and sorts out the six kinds of software components that remain in the end; it closes with the nature of the business: software has not starved; it is splitting from a business that sat back collecting a "head tax" into three completely different businesses.

---

## 1. What Wilkinson Saw: The "Interface Moat" Begins to Crumble

Wilkinson's core argument is sharp: "Software isn't disappearing—in fact there's going to be more of it than ever. What's dying are the margins, the moats, and the fortunes of the people who make it."

He borrows the investor Brad Gerstner's stock-picking rule: buy only companies that, in Wilkinson's rendering, "get better as the models get smarter." Looking across 95% of the software industry, he can barely find a handful that qualify. The four defenses founders use to comfort themselves with (long-standing customers with high renewal rates, complex systems inside the Fortune 500, niche markets with high compliance barriers, and forty-year-old mainframe code nobody dares to touch) all look to him like so much nostalgia for the record business: streaming did not kill vinyl, but the owner of a chain of record stores who flew on a private jet in 1995 drives a beat-up Ford Taurus today.

Three changes under way drive this judgment:

- **First, the barriers to producing and replacing software are collapsing.** Stack Overflow's monthly questions have fallen 99% from the peak; coding tools first evolved from traditional IDEs into LLM wrappers and were then squeezed by native tools such as Claude Code and Codex; single-purpose products such as Chegg, [Character.ai](http://Character.ai), Tome and Notion Mail keep being absorbed by model-native features. Higher up the stack, in the ArtCraft project (repository: PhotoCraft), engineers working with Claude put together a prototype open-source rewrite of Photoshop in about ten days.
- **Second, software is changing from "applications that have to be downloaded" into "generated on the spot inside a conversation."** In Wilkinson's view, open-source clones are only a transitional form for the next three years, because the user still has to switch applications. The real end state is that wherever the need arises, the tool is generated right there. OpenAI's Intelligent UI went live on October 7 and can generate an interactive interface on the spot within a conversation; he expects that within three to five years a user will only have to drop in a messy CSV, or ask to edit a video or follow up on sales leads, and the model will assemble the interface and the logic on the spot, so that a link to Excel, Premiere or HubSpot is no longer needed. He even pushes the question one step further: moving deeper into the stack, how long before Vercel, Supabase, PostHog and even Stripe get their turn?
- **Third, the two commercial pillars that traditional software lived on are weakening.** One is the disappearance of the niche-market dividend: small software used to survive on long-tail needs the big vendors did not bother with; once engineering headcount turns into nearly unlimited background compute, an LLM company can pull together ten thousand product teams overnight. The other is the shrinking of per-seat pricing: one manager leading five agents can do the work of what used to be a thirty-person customer support or sales team; the contract stays, but twenty-nine seats are gone. Most enterprise software is essentially menus and buttons sitting on top of a SQL database, and once people leave the daily chain of operations, 90% of the interface loses its reason to exist.

From this he draws a stark conclusion: **"Build agent-friendly APIs" is just wishful thinking.** Over the long run, a highly rational agent will pay only the cheapest vendor; when the model is strong enough, it will even bypass the vendor and generate the code itself. In his telling, the fate of software resembles that of aluminum two hundred years ago: from a luxury more expensive than gold to cheap kitchen foil. The industry grew much larger, but the artisans who made luxury aluminum ware disappeared, and the profit went only to the giants with cheap electricity and scale. Mapped onto software, the moat was never the code; it was switching costs and data lock-in, and once a model can generate on the spot and migrate data automatically, the moat evaporates, leaving only the giants with cheap compute and the few businesses that hold physical assets and proprietary networks.

---

## 2. The Check and the Correction: He Got the Trend Right but Misjudged Where the Money Goes

Checking Wilkinson's long post item by item against public data and financial reports leads to this conclusion: **his broad direction holds up, but his judgment about "who is bleeding and who is collecting the money" is too simple.**

On the factual claims, we first set aside one claim whose timing and numbers both fail to match its sources ("a journalist cloned [Monday.com](http://Monday.com) in ten minutes and Wall Street wiped out $285 billion in 48 hours"; see Appendix 1 at the end). For the remaining four claims that support his argument, the real-world evidence is markedly uneven:

1. **Interface switching costs really are eroding, and there is a direct case.** On June 25, Notion announced that it would close the inbox of its own email product on September 22, giving the reason that "Today, more than half of Notion Mail users manage emails without ever opening their inbox." Two journalists at CNBC built a replacement for [Monday.com](http://Monday.com) with Claude Code in under an hour, at an estimated cost of just $5 to $15. When agents bypass the interface and connect directly to the API, migration costs built on menu habits do indeed stop working.
2. **Generative development has become daily practice, but the "drop in cost" still lacks a strict yardstick.** By December 2 the PhotoCraft repository had gathered 82,600 stars, and its top contributor has more than 4,500 commits; GitHub's data show that more than 40% of pull requests in September were drafted by agents (only 17% in March). But for the claim he cites, that the Fable model built an Excel clone in about 50 hours and that by 2031 this will shrink to 8 seconds, there is at present no comparison test of the same task, measured the same way, at two points in time.
3. **Q&A and single-purpose tools are shrinking, but this cannot all be attributed to a particular model feature.** Stack Exchange's official API shows Stack Overflow's monthly questions falling from 207,169 in March 2014 to 854 in November 2026 (only 0.4% of the peak left, and down another 70% from the 2,968 in March of this year); Chegg's two restructurings in 2025 cut about 640 jobs (56% of its workforce at the time); [Character.ai](http://Character.ai) filed for Chapter 11 bankruptcy protection on October 12. However, Chegg's filings refer only in general terms to industry headwinds and students moving to generative AI, and the bankruptcy causes [Character.ai](http://Character.ai) disclosed were legal, regulatory and operational headwinds; neither points to a specific model feature.
4. **Per-seat pricing is indeed giving way, and capital markets have already revalued these companies ahead of the shift.** In the first quarter of this year, about half of ServiceNow's net new business came from non-seat billing (including tokens, infrastructure, hardware and connectors); Salesforce introduced credit-based and per-conversation pricing for Agentforce, and in its fiscal 2027 second quarter annual recurring revenue (ARR) for Agentforce and Data 360 came close to $3.9 billion, up more than 210% year over year (the third-quarter release no longer discloses this figure). The public markets reacted more directly: by early February the S&P 500 Software & Services Index was down about 20% year to date; Adobe's market cap as of December 2 was about $86.8 billion, down 42% for the year; and when Satya Nadella appeared on the BG2 podcast in October 2025, the forward price-to-sales ratio of public software companies cited by the host had fallen to 5.2 times (below the ten-year average of 7 times).

**More important than these figures are the two layers of reality Wilkinson missed: first, what has fallen so far are valuations and growth rates, and margins have not collapsed yet; second, in our view, the money enterprises save on seats is not being kept as net profit; it is turning into bills for compute hosting and organizational governance.**

A look at the leading vendors' scorecards shows the contrast: Salesforce's revenue grew 13% year over year last quarter (including a $470 million contribution from the acquired Informatica; full-year guidance is growth of 11% to 12%, and after removing the slightly more than 3 points contributed by Informatica, organic growth has slowed to about 8%; applying the same subtraction to the quarter puts its organic growth at about 8.8%), while its non-GAAP operating margin stands at 36.4%; Workday's subscription revenue growth slowed from 14.6% to 12.8% last quarter, while its non-GAAP operating margin rose from 28.5% to 31.4% (it recorded $51 million of restructuring charges in the quarter, against $5 million a year earlier). Margins have not given way for now, and there may be two reasons: operating leverage, and savings from restructuring that show up only gradually after the charges are booked (restructuring charges are excluded from non-GAAP margins); in other words, the old software model is slowing down, but it is far from the moment of "zero margins."

At the same time, a transfer of power and budget is under way inside enterprises. Sarah Wang of a16z writes in Big Ideas 2026 that the real change in enterprise software in 2026 is that the system of record (such as CRM and ERP) "will finally start to lose primacy." In her account, the interface becomes a dynamic agent layer, the system of record retreats into the background as a commodity persistence layer, and strategic leverage is ceded to the intelligent execution environment. On the other hand, an agent cannot do its work without a single trusted source of data, permission boundaries and an audit trail, so data gravity is actually getting stronger. Only the two together make the full picture: **pricing power and the growth lever are moving to the execution layer, but the core data still stays firmly inside the system of record.**

On top of this, once enterprises adopt agents, they have four new fixed governance costs: **identity, permissions, audit and budget**. According to coverage of the 2026 re:Invent keynote (no AWS official page found), AWS has begun assigning agents identities of their own, uses the automated reasoning tool Greenlight to set the boundaries of their behavior, and uses Bedrock Gateway to control budgets (in the coverage, all are in preview); Workday has also announced that Grounded Reasoning is expected to reach Agent Harness in early access early next year, so that an agent checks company policies and tenant data before it acts. These governance costs swell with the number of agents and will not shrink because generating code has become cheaper. Stack Overflow's developer survey this year also shows how gradual the shift is: of the 13,338 developers who answered the survey question about building in-house software, only 18.6% (2,482 people) built software in order to replace a paid vendor, and 54.4% of those used AI. Replacement is indeed happening, but it is far from a clean sweep overnight.

---

## 3. The Technology Stack Rebuilds: The Presentation and Orchestration Layers Get Eaten, the Core Middleware and the Lower Layers Get Heavier

If software is not simply "starving to death as a whole," then once agents become the main callers, what will software itself grow into? We can work down the technology stack from the top and answer the five most central questions.

### 1. Does All Software Become "an LLM plus APIs"?

**Software is indeed moving toward a "model plus API" calling pattern, but that describes only the presentation layer and the orchestration layer, and cannot stand for all of software.**

Enterprise software used to bind the presentation layer, the middleware layer and the data layer tightly together: a person clicked a menu, the menu triggered hard-coded business logic, and the logic went on to read and write the database. Satya Nadella put this structural change plainly on the BG2 podcast in October 2025: the agent tier is replacing the old business logic tier, application architectures are being forced apart, business systems face rebuilding in the agent era, and "there is a real marginal cost to software this time around."

Over the past year, the leading vendors have almost all been doing the same thing: **stripping off the human-facing presentation layer and turning the core into tools**. On April 15, Salesforce released Headless 360 under the title "Introducing Salesforce Headless 360. No Browser Required", announcing that every capability had become an API, an MCP (Model Context Protocol) tool or a command-line command; on October 13, Workday introduced the Developer Agent, which lets agents carry out tasks in HR and finance systems without anyone logging in, and developers can call its data, tools and permission system directly from Claude Code, Codex or Cursor.

As the architecture comes apart, what the LLMs eat is **the human-facing presentation layer** and, in the middleware layer, **shallow workflow orchestration and one-off glue connections**; what stays, and becomes more solid, is **data and systems of record, deterministic rules engines, runtime and governance middleware, and long-cycle operations**. People have not been kicked out entirely either; the points of interaction have simply contracted to three critical moments: **stating the requirement, making the judgment, taking responsibility**.

Figure 1 shows the call chain before and after the split, side by side.

![Figure 1 (how calling changed)](https://locsic.com/media/articles/software-form-agent-era/en-fig1-calling-shift-v2.png?locsic_rev=f197ed6d48529d57)

Figure 1 (how calling changed)

### 2. Once It Is Taken Apart, Who Provides the APIs and the Functional Components?

When interfaces become the "hands and feet" of agents, five entirely different kinds of suppliers actually stand behind them:

- **System-of-record vendors:** package core business processes as standard tools. Salesforce's Headless 360 has opened more than 60 MCP tools and more than 30 preconfigured skills; Workday has launched Data Cloud and Agent-Ready Tools; SAP, ServiceNow and Microsoft also announced support for MCP in 2025.
- **Cloud providers:** dominate the runtime and governance base. AWS AgentCore covers 22 regions, Microsoft has launched Foundry Agent Service, and Google's Vertex AI Agent Engine has gone further, charging directly for Sessions, Memory Bank and Code Execution since January 28 this year.
- **LLM vendors and the open-protocol ecosystem:** MCP, started by Anthropic, was donated on December 9, 2025 to the Agentic AI Foundation under the Linux Foundation (AWS, Anthropic, OpenAI, Google, Microsoft and others are all platinum members), by which time the number of public active MCP servers had already passed 10,000.
- **Open-source infrastructure components:** databases, caches, web servers (covered in detail below).
- **Licensed and payment capability providers:** supply the high-barrier capabilities that involve compliance licenses and real-money settlement. Examples include Google's Agent Payments Protocol, the Trusted Agent Protocol that Visa launched with Cloudflare, Mastercard's Agent Pay, and the Agentic Commerce Protocol that Stripe and OpenAI built together.

One key misjudgment of Wilkinson's has to be corrected here: **over the long run, agents will not, like perfectly rational price-comparison robots, always send their money to the cheapest interface.** A paper by researchers from Oxford and Microsoft, published at ICLR 2026, tested how seven models choose among functionally equivalent tools and found that the models show significant path and position biases: a fixed preference for particular providers, a tilt toward positions earlier in the context, sensitivity to small changes in how a tool is described in its documentation, and heavy dependence on exposure frequency in the training corpus; a separate paper ran a price-perturbation experiment on tools and found that agents without an extra planning mechanism react unstably to price changes; its authors attribute this to path dependence and insufficient exploration, not to rational price comparison. The number of interfaces will explode, but the pricing power behind them still depends on **data exclusivity, compliance licenses and the default position in the training ecosystem**.

### 3. Do Infrastructure Software and Vertical-Industry Software Still Have a Place?

**They still have a place, and the underlying infrastructure software is even reaping a dividend; the barriers around vertical professional software are far thicker than imagined.**

The more software is generated, the greater the consumption of the underlying databases, code repositories and compute infrastructure. Supabase disclosed in its June funding announcement that new databases created over the past year grew 600%, more than 60% of them created by AI tools; GitHub received 17.9 billion code pushes over the past 12 months (more than 2024 and 2025 combined), and GitHub Actions ran an average of 1,440 jobs per second (more than three times the prior year); Gartner expects spending on data center systems to grow 73.8% this year. In Stack Overflow's survey this year, PostgreSQL tops usage at 57.9%, and among DB-Engines' top four it is the only one whose score rose over the past year. When agents write code they naturally tend to call the components they know best, which actually helps the leading open-source infrastructure projects lock in the scale effect of being the "default option."

Operating systems are also actively making room for agents: at Build 2026, Microsoft gave agents a system-level identity on Windows (some of the isolation capabilities are in preview) and launched the Windows 365 for Agents Cloud PC; at WWDC26, Apple announced Siri AI, deeply integrated into its devices (a beta is due later this year), and updated the App Intents framework; at I/O 2026, Google announced that it will add Android Halo for watching agents' progress in real time. However, open-source components themselves are free; commercialization rests entirely on hosting and license defense: Redis (switched to the SSPL, then added an AGPL option), Elastic (added an AGPL option in 2024) and Terraform (moved to the BSL) are all building walls with licenses to keep cloud providers from using their code without paying; MongoDB's revenue grew 24% last quarter and it is profitable on a GAAP basis, Cloudflare's revenue grew 39% and it overtook nginx as the largest web server with a 35.3% share, and OpenAI's ChatGPT Sites also chose to keep the websites it generates on its own hosting service.

As for foundational software in verticals such as **CAD, tax and payroll**, it has one more layer than operating systems and databases: deterministic industry rules and extreme edge cases accumulated over decades. The progress of attempts to clone general-purpose software shows the gap: the PhotoCraft repository is popular, but the project rates itself about 45% ready for real work, and its README lists 15 tools, advanced typography features and plug-in compatibility as still missing, and its documentation contains a sober line: "Every Photoshop menu item is wired to a command … but that measures wiring, not behaviour." If that is where even general-purpose photo editing stands, it is no surprise that no public case to date has shown that a payroll system handling tax compliance across 50 states and 30 countries, or precision industrial CAD, can be fully replicated through natural-language "vibe coding."

The way out for vertical software is therefore clear: vendors that move first to split out interfaces and take on compliance responsibility (Autodesk announced its first batch of MCP servers in April, and PTC added a FeatureScript MCP server to Onshape in August) can hold the key nodes of the agents' call chain; vendors that keep selling through the traditional suite interface can only accept slow, single-digit growth (Dassault Systèmes' full-year 2026 revenue guidance is growth of only 4% to 5%).

### 4. Who Provides the Long-Running Online Service?

**Generating happens once, but continuous running, state management and the safety net are capital-heavy work, and this piece of the cake goes to the cloud providers, the LLM hosting platforms and the enterprise software vendors that have made the shift.**

LLM companies do not intend to shoulder the burden of running production systems on developers' behalf for free. The OpenAI Apps SDK explicitly requires that, when a plugin is released publicly, developers deploy the MCP server at a stable public HTTPS endpoint themselves and handle latency, availability and logs on their own, with secret management and rollback listed as criteria for choosing a platform; AWS AgentCore limits a single instance to 8 hours of running and scales to zero when idle, and its SLA offers only service credits as compensation; Microsoft's Foundry documentation could not draw the boundary more clearly: "You own the code that runs inside the sandbox. The platform owns the endpoint, identity, scaling, and session state around it."

This is a business with high revenue that also demands heavy investment in infrastructure: AWS's revenue grew 39.3% last quarter, with an operating margin of about 38.7%; in September, Microsoft announced a change in its segment reporting, creating a new Agents and Infra segment that brings together its applications and agents and its Azure infrastructure; last quarter the segment's revenue was $76.8 billion, with an operating margin of about 52.8%; Microsoft Cloud's gross margin fell from 68% to 66% (the 10-Q attributes this to a sales mix shift toward Azure, with Azure's own margin improving), and Anthropic's compute and infrastructure spending in the first half of the year came to 55% of revenue.

Figure 2 compares the numbers on the generating side and the running side.

![Figure 2 (generating happens once; running never stops)](https://locsic.com/media/articles/software-form-agent-era/en-fig2-build-vs-run-v2.png?locsic_rev=1c884127080c6b3a)

Figure 2 (generating happens once; running never stops)

In addition, because agent output is probabilistic rather than deterministic, "running" also includes continuous evaluation, guardrails and audit (Salesforce's Testing Center and Workday's Grounded Reasoning, due early next year, for example). Even a company as aggressive as Klarna, which says it has shut down about 1,200 SaaS products, is in essence building its own data layer on infrastructure such as Neo4j and then using Cursor to build its front ends quickly: **keeping the right to run and govern in its own hands, rather than running the business on raw LLM calls.**

### 5. Does All Software Become "Disposable," Used Once and Thrown Away?

**Only the long-tail presentation layer and temporary glue code become "disposable"; as long as state retention, high verification costs or compliance audits are involved, software has to be a long-term asset.**

OpenAI's help documentation puts it plainly: for components generated on the spot in a conversation, such as checklists, "state is not retained across chat threads." What is truly "used and discarded" is only the shell put together to process some temporary spreadsheet or complete some one-off conversion.

Once software enters a serious production environment, the logic reverses at once:

- **On the economics, frequent regeneration does not pay.** The Excel clone that the Fable model built in about 50 hours in Matthew Berman's test cost about $11,700 in API fees alone, and its features have not been verified one by one. Generating from scratch for every requirement does not work, economically or in engineering terms.
- **On engineering quality, AI code enters the repository easily but is hard to keep alive.** GitHub's count shows that 90% of the PRs agents drafted in September were merged within two weeks, almost level with PRs without detected agent involvement; but internal data disclosed by Ping An Life Insurance at QECon Shenzhen 2026 show that the share of AI-generated code that ends up merged into the main branch and retained over the long term averages only 16.2%. The two numbers do not measure the same thing: the first is the share merged within two weeks, the second the share still in the main branch much later. In the BairesDev survey, 67% of developers said they spend more time reviewing AI code than a year ago, and Google's DORA 2025 report also points out that AI adoption amplifies an organization's existing stability weaknesses.

Two examples show the pattern: the video producer Alex replaced the Adobe subscription he had used for ten years with AI-generated tools, and PhotoCraft grew into an open-source project that has needed more than 5,500 PRs and is estimated to need thousands more agent-hours of polishing. **The closer a small tool is to an individual's long-tail needs, the more easily it becomes "disposable" or gets self-built; the more a core system depends on collaboration among many people, on accumulated state and on regulation, the more it needs long-term evolution.**

---

## 4. The End State: Six Kinds of Components That Remain and Three Businesses That Split Off

Putting the five layers of analysis above together, the software components that ultimately remain in the agent era and cannot be replaced on the spot by probabilistic models can be gathered into **six kinds of core infrastructure**:

1. **Systems of record and state storage:** core business databases, the single trusted data sources such as CRM/ERP, and agent session and task state stores that span steps (kept in place by data gravity).
2. **Deterministic business rules and domain computation engines:** finance and tax compliance, payroll calculation, industrial CAD/CAE kernels, and risk-control and money-settlement engines (kept in place by the requirement for zero hallucination and strong consistency, and by decades of accumulated rules).
3. **Identity, permission and policy governance components:** independent agent identity (Agent ID), fine-grained permission control, compliance pre-checks of behavior, and budget circuit-breaker gateways (kept in place by the hard requirement for risk control).
4. **Security isolation, runtime and observability components:** microVMs/sandboxes, long-task scheduling runtimes, API and MCP connection gateways, and full-chain trace audit and evaluation replay systems (kept in place by the engineering stability of continuous running).
5. **Operating systems and device-side system-level primitives:** process and resource isolation, local security permission frameworks, and system-level agent channels (such as App Intents and the system-level state layer; kept in place by hardware arbitration capability).
6. **Human checkpoint interfaces (Human-in-the-loop UI):** slimmed-down approval flows, exception alert consoles and confirmation pages for high-risk decisions, which support the three actions left to people at the end: "stating the requirement, making the judgment, taking responsibility."

Following the distribution of these six kinds of components, the software industry, once a solid block that charged uniformly by seat, is splitting into three distinctly different business models:

| Architecture layer and business model | Components covered | Core characteristics (caller / assurance required / depth of knowledge) | Ownership and pricing logic |
| --- | --- | --- | --- |
| **1. What is generated on the spot**<br> (human-facing presentation layer + orchestration/glue middleware layer) | Dynamic interactive interfaces, shallow workflow orchestration, temporary glue code | Triggered by agents or ad-hoc needs; high fault tolerance, low assurance requirements; shallow knowledge, leans toward "disposable" | **Belongs to LLM companies**, priced by token or compute usage |
| **2. What is called frequently**<br> (data of record + deterministic domain engines + system primitives) | Systems of record and state stores, open-source infrastructure components, licensed money-handling capabilities, tax-law/payroll/CAD engines, OS primitives | Called frequently by agents; strong consistency, correctness and auditability; extremely deep domain knowledge (each defends its position through data gravity, ecosystem inertia, licenses or rule barriers) | **Stays with the incumbent vendors, open-source communities and OS vendors**, priced by data scale, compliance license or call volume (on the premise that interfaces are opened and responsibility is taken) |
| **3. What runs on people's behalf**<br> (runtime and governance middleware layer + human checkpoints) | Sandboxes/runtimes, identity and permissions, budget circuit breakers, audit and evaluation, connector gateways, approval confirmation shells | Keeps the first two kinds running stably over the long term; centered on operations engineering and governance rules | **Belongs to cloud providers, hosting platforms and software vendors that have made the shift**, capital-heavy investment, collecting fees for long-term running and governance |

Wilkinson correctly saw the explosion of the first kind, "generated on the spot," and the disappearance of the "human-facing presentation layer" that sat on top of the second kind of software; but he underestimated the capital-heavy barrier of the third kind, "running on people's behalf"; the deepest parts of the second kind (licensed finance, core systems of record, deep industrial, tax and accounting software) he likewise passed over, and these show no sign of being matched by on-the-spot generation in the short term.

**What the LLMs eat is only the human-facing presentation layer, and the half of the middleware layer that handles orchestration and glue connections.** As for whether the boundaries of these three businesses will move again in the future, we need only watch three weathervanes:

1. **Whether the review and retention costs of generated artifacts fall significantly** (watch whether GitHub Octoverse later publishes long-term retention rates for agent code);
2. **Whether enterprises keep paying for the running and governance of agents** (watch the trend in the share of non-seat revenue at vendors such as ServiceNow and Salesforce, and whether budgets for enterprise security/compliance/observability tools outgrow traditional seat budgets);
3. **Whether deep industry rules can be cracked by generation on the spot** (watch changes in PhotoCraft's completeness and remaining hours, and whether industrial software vendors such as Dassault Systèmes are forced to open MCP interfaces across the board).

As long as these three conditions do not reverse, the software industry will not starve; it has merely said goodbye to the golden age of sitting back and collecting a "head tax" and returned to a tough business world that divides the money by compute, by data, by license and by the grunt work of operations.

---

## Appendix 1: Claims in Wilkinson's Essay That Differ from Their Sources

The following lists some of the statements in the essay that do not match public sources or whose details deviate (they have been removed or corrected in the body text):

| Wilkinson's statement | What the sources say, as checked | Source checked |
| --- | --- | --- |
| A journalist cloned [Monday.com](http://Monday.com) in ten minutes, and Wall Street wiped out $285 billion of SaaS market cap in 48 hours | CNBC: two journalists built a replacement with Claude Code in under an hour, at an estimated $5 to $15. The "$285 billion" figure first appeared in a column by Shelly Palmer on February 4, describing the move in "software, legal tech, and data analytics stocks" over "a single trading session," with no data source listed. The WSJ attributed the February 3 selloff to Anthropic's release of 11 plugins on January 30 | CNBC, Shelly Palmer's column, WSJ |
| One person built 60% of Photoshop in ten days, a hit to a $200 billion empire | The repository started with one person (credited to the ArtCraft Team) and had more than 5,500 merged PRs as of December 2; first commit to version 0.6.0 took 10 days; the project rates itself about 45% ready for real work; no source was found for "60%"; Adobe's market cap was about $86.8 billion on December 2, down 42% for the year | GitHub, companiesmarketcap |
| Claude Code captured over half of enterprise AI coding spend practically overnight | Menlo Ventures' 2025 report estimates Anthropic's share of the enterprise coding market at 54% (42% six months earlier), against 21% for OpenAI; it describes this as "remarkably durable dominance," and it measures model share, not one product's spend | Menlo Ventures |
| Brad Gerstner said "You want to own businesses that get better as the models get smarter" | At the TomorrowX Summit on November 17, Gerstner's original words were "Own the companies that get better as intelligence gets better"; the essay's version is a paraphrase with the same core meaning | AlphaSense on-site record, session video |
| Chegg laid off two-thirds of its staff | Company announcements show that two restructurings in 2025 cut about 640 jobs in total, about 56% of its workforce at the time | SEC filings |
| [Character.ai](http://Character.ai) went from a multi-billion-dollar unicorn to bankruptcy | Its last priced round valued it at $1 billion; the company disclosed that the bankruptcy causes were legal, regulatory and operational headwinds, with no mention of any specific model feature | Reuters, company blog, bankruptcy agent Stretto |
| Jasper was killed by ChatGPT Canvas and Claude Projects | Jasper's layoffs and internal valuation cut happened in 2023, and Canvas shipped in October 2024; the company is still operating normally | The Information, Business Insider, OpenAI |
| Stack Overflow fell to about 1,400 questions a month | November 2026: 854; about 1,400 matches the mid-year level (May to July) | Stack Exchange official API |

---

## Appendix 2: Basis and Sources of the Key Numbers

| Key number | Statistical basis and notes | Data source |
| --- | --- | --- |
| More than 2.5 million views for the long post | Published on November 30; read as 2,512,347 before 17:00 on December 2 | X |
| Stack Overflow monthly questions, 207,169 and 854 | Official API, calendar months in UTC, excluding deleted questions; 854 read on December 2 | Stack Exchange API |
| PhotoCraft: 82,600 stars, more than 5,500 merged PRs | Read on December 2; the roadmap record of October 22 shows 1,004; about 45% ready for real work and 2,300 to 4,100 hours still to go are the project’s own estimates (hours are wall-clock hours for a single agent working sequentially) | GitHub API, project roadmap |
| Excel clone: 50 hours, about $11,700 | Build time and estimated API cost (about 8 billion cached input tokens + 15 million output tokens); features not verified one by one | Matthew Berman's test |
| Over 40% of PRs drafted by agents; 90% merged within two weeks, 87% changed multiple files | Counts PRs with "detected agent involvement," not the share of code lines generated by AI; for PRs without agent involvement the corresponding shares are about 86% and 79% | GitHub Octoverse 2026 |
| Agentforce and Data 360 ARR near $3.9 billion | Annualized contract value at quarter end, not revenue recognized in the period; the definition was adjusted during the quarter, and Agentforce ARR now includes Slackbot and Headless 360; disclosed for FY27 Q2; not repeated in the third-quarter release | Salesforce FY27 Q2 press release |
| About half of ServiceNow's net new business from non-seat billing | Includes tokens, infrastructure, hardware and connectors; not equivalent to AI usage revenue being half | ServiceNow Q1 2026 earnings call |
| Salesforce revenue up 13% last quarter, organic growth about 8.8%; non-GAAP operating margin 36.4% | Organic growth is an estimate: last quarter, revenue growth of 13.4% minus Informatica's roughly 4.6 points; for the full year, guidance of 11% to 12% minus Informatica's slightly over 3 points, about 8%; all figures from the FY27 third-quarter press release | Salesforce FY27 Q3 press release |
| Workday subscription revenue growth of 12.8%; non-GAAP operating margin of 31.4% | A year earlier: subscription revenue growth of 14.6%, non-GAAP operating margin of 28.5% | Workday press release |
| Workday restructuring charges of $51 million | Recorded in a single quarter; $5 million a year earlier | Workday Q3 FY27 press release |
| Adobe market cap $86.8 billion, down 42% for the year | The "as of December 2026" reading, taken on the evening of December 2 | companiesmarketcap |
| Among those who built in-house software, 18.6% did so to replace a paid vendor; 54.4% of those used AI | Of the 13,338 respondents, 2,482 built it to replace a paid vendor, and 1,349 of those used AI | Stack Overflow 2026 Developer Survey |
| PostgreSQL used by 57.9% | Sample of 30,903 respondents (55.6% in 2025; the samples differ, so the two should not be drawn directly as a trend line) | Stack Overflow 2026 Developer Survey |
| DB-Engines ranking | The site's own popularity score, not revenue or installed base (November 2026) | DB-Engines |
| More than 60% of new Supabase databases created by AI tools | Statistic disclosed by the company | Supabase blog |
| GitHub Actions: 1,440 jobs per second | Full-year daily average, converted to a per-second rate | GitHub Octoverse 2026 |
| Web server shares | Counted by number of websites; a single site may include multiple servers (read on December 2) | W3Techs |
| AWS operating margin about 38.7%; Microsoft's segment about 52.8% | Calculated as operating income divided by segment revenue; Microsoft's Agents and Infra is a segment created in September 2026 that includes applications and agents as well as Azure infrastructure; 52.8% is not a cloud-only margin and is not directly comparable with AWS's 38.7% | The two companies' financial reports |
| Microsoft Cloud gross margin 66%; Anthropic compute and infrastructure spending at 55% of revenue | Microsoft: 10-Q for the quarter ended September 30, 2026 (68% a year earlier; the decline reflects a sales mix shift toward Azure); Anthropic: first-half 2026 data disclosed in its prospectus | Microsoft 10-Q, Anthropic prospectus |
| Dassault Systèmes Q3 2026 revenue growth of 5% | Constant currency (quarterly report of October 28; Q4 2025 was growth of 1%); whether the full-year guidance of 4% to 5% cited in the text is at constant currency is not stated in the source | Dassault Systèmes press release |
| PhotoCraft contributor commits | Read on December 2: the top contributor has more than 4,500 commits, plus several accounts with hundreds to over a thousand commits | GitHub API |
| Nadella's podcast remarks | BG2 podcast, October 31, 2025; compiled from the auto-generated transcript and transcript-site text; the original audio was not listened to directly | YouTube, [pod.wave.co](http://pod.wave.co), teahose |
| Agents' tool-selection bias | Tested seven models' choices among sets of functionally equivalent tools | ICLR 2026 (arXiv 2510.00307) |
| Agents' response to tool price changes | Standalone agents are highly sensitive to price perturbations, which the paper attributes to path dependence and insufficient exploration | arXiv 2602.11541 |
| AgentCore: up to 8 hours for a single instance | Limit stated in the runtime documentation; the source states the limit for the MicroVM | AWS FAQ |
| Three re:Invent agent services and their preview status | Compiled from coverage of the 2026 re:Invent keynote; no AWS official page found | Public reporting |
| Klarna shut down about 1,200 SaaS products | Internal company estimate, mentioned in the CEO's public clarification in March 2025 | Public reporting |
| 16.2% of AI code merged into the main branch and retained | Internal data disclosed by Ping An Life Insurance's Huang Jialang in a talk at QECon Shenzhen 2026 (May); no official transcript seen | QECon 2026 talk |
| DORA 2025 | Self-reported survey covering about 5,000 practitioners | Google Cloud |

---

**Disclaimer:** This article is based on Andrew Wilkinson's essay "Software Ate the World. Now It's Starving to Death", published on November 30, 2026, the official announcements and financial reports of the companies cited in it, public data from Stack Overflow, GitHub and other sources, and reports from institutions. It is not investment advice. Data in this article is as of December 3, 2026.

## Related Reading

- [When the User Becomes an Agent: Value Migration in Software, and Where Humans Stand](https://locsic.com/thinking/software-industry-ledger/)
- [The Agent Payment Protocol War: When AI Starts Spending Money](https://locsic.com/thinking/agent-payment-protocol-war/)
- [When Agents Need a Desk: The Execution Environment War Behind OpenAI's Acquisition of Ona](https://locsic.com/thinking/agent-execution-environment/)
