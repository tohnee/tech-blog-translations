---
title: "MiniMax Research: Finance Last Exam — Can Frontier AI Survive an MD’s Final Sign-Off?"
date: 2026-12-05
source: https://www.minimax.io/blog/finance-last-exam
crawled: 2026-12-10
---

# MiniMax Research: Finance Last Exam — Can Frontier AI Survive an MD’s Final Sign-Off?

Project website: [financelastexam.ai](https://financelastexam.ai/)

Today we introduce **Finance Last Exam (FLE) v1.0**, a practitioner-built benchmark evaluating whether frontier AI agents can deliver senior-review-ready institutional financial work. Co-created with roughly 40 senior practitioners across global buy-side mega-funds, bulge-bracket investment banks, top-tier strategy consultancies, asset managers, and insurers, Finance Last Exam spans **5 high-leverage verticals**, **28 multi-hour-to-multi-day workflows**, **1,346 atomic binary checks** (including **89 Managing Director [MD]-level hard red-line gates**), evaluated across **8 frontier models** in **1,344 offline container trajectories**.

Frontier language models already pass professional licensing exams, retrieve single figures from filings, and populate clean spreadsheet templates. Yet on a real investment banking, private equity, asset management, strategy consulting, or actuarial desk, **nobody is paid to answer a multiple-choice question**. Real institutional assignments start with a two-sentence dispatch from a supervisor, unfold inside messy shared drives containing superseded drafts and broken legacy workbooks, and end on the desk of an MD or Investment Committee (IC) member whose signature is on the line. How close are today’s frontier agents to surviving that review?

As public financial leaderboards approach saturation, benchmark design has increasingly drifted toward a *Model-First* mindset—chasing model blind spots with contrived edge-case puzzles or arbitrary formatting constraints just to push scores down. That prompted us to ask a more fundamental question: do benchmark scores measure test-taking heuristics, or genuine institutional execution? Instead of inventing synthetic traps, we anchored Finance Last Exam on a single real-world bar: **would this deliverable survive an MD’s review?**

Our empirical results expose a stark chasm between *surface partial credit* and *desk-ready usability*. Across all 28 tasks under realistic **Brief** dispatches, traditional ungated weighted scoring (`S⁻`) gives the eight frontier models a mean of **49.8** (and **54.0–59.4** across the five proprietary flagships)—seemingly within reach of deployment. Yet the moment we enforce the **89 hard red-line gates** defined by domain practitioners, Brief scores plunge by **19.8 to 24.8 points** on every model, cutting the eight-model mean nearly in half to **27.6**—with **zero of eight models reaching 40/100** (peaking at **38.3**). Decomposing **multi-judge item-level verdicts** across all 28 units further reveals a universal **+10.5 percentage-point (pp) Mechanical-vs.-Judgment scissors gap** (**59.3%** vs. **48.8%**).

These findings point to a clear conclusion: the primary bottleneck holding back institutional financial agents is no longer filing retrieval or isolated arithmetic. It is autonomous **Financial Sense** without a step-by-step intern manual, **source-authority discipline** inside contaminated data rooms, and **zero-defect multi-artifact engineering** across linked models and memos. Today we publicly release the complete methodological blueprint of Finance Last Exam, its dual-axis attribution taxonomy, desensitized profiles of all 28 tasks, and the full v1.0 leaderboard, while maintaining the raw executable packages as a controlled private evaluation suite for reliable longitudinal benchmarking.

## Why Models That Ace Financial Exams Still Fail an MD’s Review

Most financial benchmarks are designed backward from what models already handle cleanly: a well-posed question with a single scalar answer, a pre-cleaned table, or an isolated retrieval target. Authentic front- and middle-office workflows, by contrast, run straight into **three structural walls**:

- **Long-horizon, tightly coupled multi-artifact delivery:** Senior analysts spend hours to days turning a raw data room into a dynamically linked Excel workbook, an IC memorandum, and an executive slide deck—and routinely revise the package across rounds as new disclosures or supervisor pushback arrive.
- **Inherently “polluted” data rooms:** Live deal folders hold `V1`, `V10`, and `V20` of the same schedule side by side, third-party terminal exports that disagree with audited annual-report footnotes, mixed pre-/post-IFRS 16 or LTM-vs.-fiscal-year bases, and predecessor models hiding broken formulas. As a senior investment professional at a global buyout mega-fund noted during our interviews: *“The biggest problem isn’t the arithmetic. It’s contamination. Put V1, V10 and V20 in one folder and the model won’t necessarily use the latest; mix adjusted and unadjusted research and it starts blending them.”*
- **Zero-tolerance “dealbreaker” sign-off:** Institutional reviewers tolerate defensible intervals on forward assumptions, but enforce instant rejection on fatal errors—an unbalanced balance sheet, cash used as a plug, hardcoded static floats, cross-document tie-out breaks, post-cutoff lookahead leakage, or regulatory breaches. As Jing Zhang, Lead Data Scientist & Actuary at Reinsurance Group of America (RGA), put it: *“Actuaries sign off on the numbers — an answer that merely looks plausible will not pass audit or regulatory review.”*

Viewed against these three walls, the three generations of existing financial benchmarks leave critical blind spots:

- **Generation 1 (Filing QA & Retrieval):** Suites such as FinanceBench and FinSearchComp ask questions like *"What is the FY2018 capital expenditure amount (in USD millions) for 3M?"*—testing single-point lookup and chat prose without producing working deliverables.
- **Generation 2 (Fixed-Assumption / Clean-Template Modeling):** Benchmarks such as Finance Agent, Excel Modeling Bench, and BlueFin supply explicit assumptions (*"30.0% offer premium & FY2025 basic shares"*) or clean single-workbook shells—testing an intern following an onboarding manual rather than an autonomous analyst. As the same buyout specialist observed: *“Structure it can already do — the case manager, the scenario switches, the sensitivity tables. What it can’t do yet is judgment: how to split the drivers, where the base case comes from, how to reach the target return with assumptions that hold up.”*
- **Generation 3 (Early Multi-File Agent Suites):** Recent benchmarks such as BankerToolBench, ATLAS-Finance, and DAYJOB-Finance take an important step toward multi-file deliverables, yet remain heavily concentrated in US/European investment banking—under-representing buy-side risk, strategy consulting & CDD, insurance/actuarial science, and Greater China regulatory regimes—while relying on linear rubric sums (where formatting pads fatal errors) or undifferentiated all-pass rules without separating mechanical execution from judgment.

Rather than bolting artificial difficulty onto legacy formats, we returned to first principles and built Finance Last Exam forward from how financial value is created.

## First-Principles Construction: How We Built Finance Last Exam

Instead of working backward from model failures, we began by decomposing financial services into **13 sectors, 42 sub-industries, and 90 atomic capabilities**, then prioritized the **5 verticals** where analytical work carries the highest institutional leverage: **PE & Fundamental Research (7 tasks)**, **Strategy Consulting & Commercial Due Diligence (6)**, **Asset Management & Risk (6)**, **Insurance & Actuarial (6)**, and **Investment Banking (3)**.

We partnered with roughly **40 practicing senior specialists** whose current or former affiliations span Blackstone, TPG, Bain Capital, Warburg Pincus, Goldman Sachs, Morgan Stanley, J.P. Morgan, Citi, McKinsey, Bain & Company, BCG, Equitable, Intact Insurance, and RGA *(institution names reflect current or former affiliations of participating practitioners and do not imply institutional endorsement)*. Every task began with a structured **Task–World–Rubric** interview and passed through a closed-loop four-stage pipeline: practitioner scoping and authoring → deterministic forensic intake (SHA-256 inventories, stripping hidden sheets, cell comments, author metadata, and post-cutoff timestamps, plus mapping every requirement to a unique authoritative source) → multi-model offline blind rollouts and iterative authoring-expert sign-off → **4-item** (correctness, dual-axis classification, offline solvability, declarative gradability) × **3-suite** (non-redundancy, non-conflict, gate calibration) freeze gates.

Across all **28 long-horizon scoring units** and **7 jurisdictions**, **18 tasks (64.3%) are anchored in Greater China** (15 Mainland China / A-share—including one Mainland–Hong Kong hybrid-fund attribution task—and 3 Hong Kong / HKEX, stress-testing Chinese Accounting Standards [CAS], compound excise taxes, STAR Market IPO inquiries, HK Takeovers Code Rule 2.10, and onshore mutual-fund covenants) and **10 tasks (35.7%) span global markets** (US, UK, Europe/Netherlands, Canada, and Bermuda—covering US tech take-privates, public-university DB pensions, NAIC life RBC planning, 376K-row Canadian commercial auto ratemaking, UK annuity longevity studies, and 122-insurer Bermuda ALM consolidation). Deliverables span `.xlsx`, `.pptx`, `.docx`, `.pdf`, `.sqlite`, `.csv`, `.html`, and executable scripts, including 2-to-4-round evolving workflows.

![Architecture and headline Brief dealbreaker cliff of Finance Last Exam](https://file.cdn.minimax.io/public/fle-fig1_framework-1-1796623509203.png?x-oss-process=image/format,webp)

Figure 1: (a) End-to-end evaluation and dual-axis attribution pipeline of Finance Last Exam; (b) The Brief dealbreaker cliff across all 28 units: enforcing 89 hard red-line gates cuts Brief scores by 19.8–24.8 points across all eight frontier models, leaving 0/8 at or above 40/100.

### Design 1: Offline Polluted Data Rooms with Five Endogenous Conflict Classes

Every assignment runs inside a network-isolated Linux container under a strict point-in-time cutoff. Workspaces range from a 618-row desensitized invoice ledger up to a **587-file** Hong Kong privatization archive, preserving five authentic contamination classes: superseded file versions, vendor exports that disagree with statutory filings, accounting/period/currency basis breaks, broken legacy workbooks, and peer distractors. In our **A-share consumer-staples three-statement DCF** task, for example, a 213-file shared drive mixes 24 statutory periodic filings, 92 corporate announcements, 5 terminal exports that conflict with annual-report footnotes, 5 predecessor workbooks containing broken formulas and cash-plug errors, and 61 peer filings—with every conflict uniquely resolvable from authoritative filings in the room.

### Design 2: Paired Prompts (Brief vs. Detailed) × Dual-Axis Attribution

Each workspace pairs two prompt specifications graded against the identical institutional rubric. The **Brief** prompt (primary leaderboard) mirrors a realistic supervisor dispatch—for instance, under 60 Chinese characters (54 words in English) on the consumer-staples valuation: *“Next month the investment committee will debate our position in [Target Co.]—whether to add, trim, or hold. Build a financial and valuation model and give me your recommendation. Use the September 30, 2026 market close as the valuation cutoff, and do not use any information released after that date.”* The **Detailed** prompt expands into an intern onboarding playbook (over 7,000 Chinese characters in the full original; ~1,100 words in the English showcase excerpt) explicitly spelling out six domain mechanics (4–5 year aged-inventory maturation caps, ex-factory/wholesale/retail price architecture, compound excise tax drivers, dealer prepayment contract liabilities, stripping group finance-arm interest and restricted interbank cash, and exact post-buyback share counts).

All **1,346 atomic binary checks** (pass/fail, zero partial credit; positive items weighted 1/3/5 by materiality, with pure veto gates at weight 0) are 100% classified along two orthogonal diagnostic axes:

- **Axis 1 · Five Institutional Capability Dimensions:** **Quantitative Accuracy (32.3%)** and **Professional Judgment (31.7%)** form 64.0% of unit-normalized weight, followed by **Data Grounding (19.5%)** and **Auditability & Consistency (10.2%)**. Idiosyncratic stylistic preferences lacking institutional consensus are pruned at freeze review, leaving **Delivery & Presentation at just 6.4%** so Brief dispatches are never penalized for arbitrary formatting choices.
- **Axis 2 · Verification Mode:** Every item is tagged as **Mechanical (61.3%)** (unique statutory anchor, deterministic rule, formula AST check, or exact recalculation) or **Judgment (38.7%)** (expert-calibrated defensible interval, driver decomposition, or ex-ante coherence free of prior/hindsight bias).

### Design 3: 89 Hard Red-Line Gates and Dynamic Perturbation Verification

Across 27 of the 28 units, domain authors designate 1–6 objective dealbreakers totaling **89 hard red-line gates** (all embedded directly within the 1,346 atomic rubric items), covering missing or hardcoded deliverables, broken three-statement balances or EV-to-equity bridges, data-room contamination, temporal lookahead, statutory breaches, and client brand-blinding failures. Spreadsheet and SQLite tasks additionally undergo black-box upstream driver perturbations in headless LibreOffice and Python to verify live downstream propagation. Scoring enforces **per-judge hard gating (**`per_judge`**)**: each judge independently computes the weighted raw score (`S⁻`) and checks every gate—zeroing its own trial score if any red line fails—before averaging across the three-judge jury, preventing surface polish from masking fatal defects.

### Design 4: Read-Only Sandbox × Validated Three-Family Blind Jury

Grading executes inside a read-only container with full Python, `openpyxl`, headless LibreOffice, `sqlite3`, and Office/PDF parsers under five non-overridable anti-self-report rules (claims in chat never count as evidence; both formula AST and recalculated values must hold; unmodified templates score zero; unverifiable outputs fail; judges never repair broken links). After deterministic metadata anonymization, every trial is graded independently by a **balanced three-family external jury**—**Anthropic (Claude Opus 5.5)** + **OpenAI (GPT-6.1 Sol; GPT-6.2 Astra fills the OpenAI seat on Insurance)** + **Google (Gemini-4 Carbon)**—with **zero MiniMax models in any judge seat**, eliminating self-grading bias toward our internal preview checkpoint.

![Three-family jury self-preference cancellation and per-judge gate robustness](https://file.cdn.minimax.io/public/fle-fig7_judge_bias-4-1796623447061.png?x-oss-process=image/format,webp)

Figure 2: (a) Demeaned residual offsets across n = 84 actuarial cells: each primary vendor judge exhibits +1.00 to +2.02 pp co-family self-preference, which the balanced 3-family jury cancels to within ±0.41 pp; (b) Across 10 PE & IBD units, per-judge gating matches majority-vote rankings at Spearman ρ = 0.98 while achieving higher cross-trial SNR.

Three empirical meta-evaluations confirm the reliability of this jury architecture: (1) across n = 84 multi-judge actuarial cells, the three primary vendor judges award **+1.00 to +2.02 pp** residual bonuses to their own model family, whereas the balanced three-family jury compresses net family bias to **≤ 0.41 pp** (remaining within ±0.49 pp under an alternative OpenAI judge model); (2) across the 10 PE & IBD units, `per_judge` gating matches majority-vote zeroing at **Spearman ρ = 0.98** while lifting cross-trial signal-to-noise ratio from 3.17 / 3.35 to **3.51 / 3.89**; and (3) three full practitioner gold deliverable packages in Consulting & CDD (spanning 14 hard red-line gates) score **100.0, 99.7, and 97.0** blind, with **0.00 points lost to false-positive gate triggers**.

## Headline Empirical Findings: 8 Frontier Models Across 28 Institutional Workflows

We evaluated **eight frontier models** in standardized offline containers: five proprietary international flagships (**Claude Opus 5.5**, **GPT-6.2 Astra**, **GPT-6.2 Sol**, **Gemini-4 Neon**, and **Gemini-4 Carbon**) and three open-weight / Greater China frontier models (**MiniMax M4 internal preview**, **Kimi K3.1 Pro**, and **DeepSeek-V4.1 Flash**). Every model ran at its highest standard reasoning effort with a uniform 1M-token context window, 128k max output tokens per turn, and a 6–12 hour task-specific container cap—with web access, user clarification, and subagent spawning disabled—across 3 independent trials per prompt variant (1,344 trajectories and ~4,000 in-sandbox grading sessions). GPT-6.2 ran on native Codex CLI and the remaining six models on Claude Code; upstream platform errors and provider safety-filter false positives were excluded or rerun rather than scored as zero.

| Model (v1.0) | Brief Gated (S) | Detailed Gated (S) | Overall Gated (SAll) | Brief→Det (Δ) | Brief Ungated (S⁻) | PE & Fund. (7) | Cons. & CDD (6) | AM & Risk (6) | Insur. (6) | IBD (3) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Claude Opus 5.5 | 38.3 | 62.1 | 50.2 | +23.8 | 59.4 | 41.9 | 59.5 | 42.1 | 59.3 | 48.9 |
| GPT-6.2 Astra | 36.7 | 54.2 | 45.5 | +17.5 | 57.5 | 44.0 | 47.4 | 43.5 | 52.2 | 35.5 |
| Gemini-4 Neon | 34.9 | 53.7 | 44.3 | +18.8 | 55.1 | 31.1 | 41.5 | 38.4 | 57.0 | 66.9 |
| GPT-6.2 Sol | 34.3 | 56.2 | 45.3 | +21.9 | 54.1 | 50.3 | 48.5 | 41.7 | 48.4 | 28.1 |
| Gemini-4 Carbon | 30.5 | 43.4 | 37.0 | +12.9 | 54.0 | 28.5 | 30.6 | 31.5 | 52.8 | 48.7 |
| MiniMax M4Preview | 18.4 | 39.3 | 28.9 | +20.9 | 43.2 | 18.4 | 35.0 | 25.7 | 32.7 | 39.8 |
| Kimi K3.1 Pro | 15.8 | 31.9 | 23.8 | +16.1 | 40.4 | 19.7 | 31.5 | 15.8 | 24.6 | 32.9 |
| DeepSeek-V4.1 Flash | 12.1 | 24.3 | 18.2 | +12.2 | 35.2 | 10.9 | 13.7 | 17.6 | 25.0 | 31.8 |
| 8-Model Mean | 27.6 | 45.7 | 36.6 | +18.0 | 49.8 | 30.6 | 38.5 | 32.0 | 44.0 | 41.6 |

Notes: Overall scores weight all 28 scoring units equally (`S_All = 0.5 × Brief + 0.5 × Detailed`; reported means and differences are computed prior to one-decimal rounding), and vertical columns report `S_All`. **Bold** marks best overall; underlined marks best among open-weight / PRC models. Across the 1,344 planned trajectories, transient upstream platform errors or provider safety-filter false positives (<5% overall, with valid scored trials in every model–task–prompt cell) are excluded or rerun rather than scored as zero. MiniMax M4 denotes our internal preview checkpoint.

![Per-unit gated score heatmap and Brief-to-Detailed gain trajectories across all 28 units](https://file.cdn.minimax.io/public/fle-fig2_main_results-2-1796623447061.png?x-oss-process=image/format,webp)

Figure 3: (a) Per-unit overall gated score matrix (S_All) across all 28 scoring units and eight models, illustrating sharp cross-vertical specialization and rank inversions; (b) Universal Brief-to-Detailed gated score gains.

### Finding 1: The Dealbreaker Cliff — Passing on the Surface, 0/8 Reaching 40 Under Hard Gates

On ungated Brief scores (`S⁻`), proprietary flagships reach 54.0–59.4 (8-model mean **49.8**), creating an illusion of near-readiness. Enforcing the 89 senior-review red-line gates **slashes Brief scores by 19.8 to 24.8 points on every model**, dropping the 8-model mean to **27.6** with **0/8 models reaching 40/100** (Opus 5.5 leads at **38.3**). On high-stakes live scenarios, the cliff is unforgiving: **47.9%** of Brief judge-instances in PE & IBD trigger at least one fatal gate; on intraday RMB 100M mutual-fund redemption execution, **8/8 models score 0.0 on Brief**; and on semiconductor memory cycle-peak risk sizing, **all five proprietary flagships score 0.0** (8-model mean **2.2**).

Among open-weight and Greater China models, **MiniMax M4 (preview)** ranks first across Brief (**18.4**), Detailed (**39.3**), and Overall (**28.9**) 28-unit gated scores as well as four of five verticals—turning a narrow ungated edge over Kimi K3.1 Pro (50.8 vs. 50.2) into a statistically significant **+5.0-point gated lead** (95% bootstrap CI `[+0.5, +10.2]`, and +10.7 ahead of DeepSeek-V4.1 at 18.2). Notably, MiniMax M4 surpasses Gemini-4 Carbon in Consulting & CDD (**35.0** vs. **30.6**) and outscores both GPT-6.2 variants on gated IBD (**39.8** vs. **28.1–35.5**) by avoiding domestic statutory and Rule 2.10 red-line triggers.

### Finding 2: Not Arithmetic, But Missing *Financial Sense* — A +18.0-Point Playbook Jump and +10.5 pp Scissors Gap

Supplying Detailed onboarding playbooks lifts gated scores by **+12.2 to +23.8 points** across every model (mean 27.6 → **45.7**, **+18.0**). Platform-level **trajectory telemetry** across all five verticals rules out “lazy early stopping” on Brief prompts: models expend **87%–96%** as many interaction turns and wall-clock minutes on Brief as on Detailed (108.8 turns / 51.3 min vs. 115.9 turns / 54.1 min), burning nearly identical compute while scoring 18.0 points lower.

![Five institutional capability pass rates and the Mechanical vs. Judgment scissors gap](https://file.cdn.minimax.io/public/fle-fig3_capability_attribution-3-1796443505053.png?x-oss-process=image/format,webp)

Figure 4: Item-level dual-axis attribution across all 28 units (multi-judge item-level verdicts): (a) Brief baseline pass rates and Detailed recovery across the five institutional capabilities; (b) The universal Mechanical vs. Judgment scissors gap (+10.5 pp 8-model Brief mean).

Dual-axis attribution across **all 28 units’ multi-judge item-level verdicts** pinpoints the exact bottleneck:

- **A steep capability hierarchy:** Eight-model Brief pass rates step down monotonically from **Delivery & Presentation (70.8%) → Data Grounding (60.6%) → Auditability & Consistency (60.5%) → Quantitative Accuracy (52.8%) → Professional Judgment (48.4%)**. Detailed playbooks drive large gains in Quantitative Accuracy (+16.4 pp), Data Grounding (+13.4 pp), and Professional Judgment (+12.4 pp), whereas Auditability & Consistency rises by just **+5.8 pp** (60.5% → 66.3%)—proving that live formula engineering remains execution-bound even when instructions are explicit.
- **A universal +10.5 pp Mechanical-vs.-Judgment scissors gap:** Every evaluated model scores higher on deterministic **Mechanical** checks (**59.3%** mean) than open-ended **Judgment** checks (**48.8%**) on Brief dispatches (widening to +15.5 pp on GPT-6.2 Sol, +14.8 pp on Kimi, and +14.2 pp on Astra). Even with step-by-step Detailed playbooks, a **+9.5 pp** structural gap persists (72.5% vs. 63.0%).
- **The “scope-exposure effect” on Detailed rubrics:** Detailed playbooks eliminate omission and dirty-source gates (e.g., STAR Market IPO reconciliation gate failures drop from 75.0% to 0%, lifting mean scores from 13.6 to 83.0; Insurance gate pass rates rise from 61.3% to 82.3%). Yet on five deep structural gates—such as Hong Kong buyout LBO three-statement balancing and HK Takeovers Code Rule 2.10 concert-party exclusions—Detailed prompts actually lower gate pass rates by forcing models to build complex schedules they would otherwise omit on Brief.

### Finding 3: Zero Universal Winners, the Greater China Regime Penalty, and a 10× Compute Spread

Task-clustered 95% bootstrap confidence intervals overlap across the top four international flagships (44.3–50.2), with **four distinct models leading the five verticals**: **Claude Opus 5.5** leads Consulting & CDD (**59.5**) and Insurance (**59.3**) on top-ranked Professional Judgment (59.1% Brief / 68.4% Detailed); **GPT-6.2 Sol** and **Astra** leverage a ~20 pp engineering lead in Auditability & Consistency (85.1% / 84.9% Detailed) to top PE & Fundamental Research (**50.3**) and AM & Risk (**43.5**), yet collapse to 0.0–6.4 on the Hong Kong buyout LBO due to unbalanced forecast sheets; and **Gemini-4 Neon** posts the narrowest Brief scissors gap (+5.8 pp) to lead IBD (**66.9**) and win Detailed HK Rule 2.10 outright (**72.4**, where all four rival proprietary flagships score zero).

Cross-market and compute telemetry surface two further deployment realities:

- **The Greater China institutional barrier:** The five US proprietary flagships drop an average of **−10.1 points** on the 18 Greater China tasks versus the 10 global tasks (**40.8** vs. **51.0**; Astra −16.8, Opus −15.3), whereas PRC/open-weight models hold steady (**23.0** vs. **24.8**, −1.8), compressing the proprietary-vs.-open gated gap from **26.2 points globally to 17.8 points in Greater China**—reflecting genuine institutional barriers across CAS tax/accounting rules, STAR Market disclosures, HK Takeovers Code mechanics, and onshore fund covenants.
- **A 10× compute spread and the “over-iteration trap”:** Telemetry across logged trajectories spanning all five verticals (median 41–42 min) maps a steep Pareto frontier (Figure 5). **GPT-6.2 Astra** (48.5 turns, 67.4k output tokens, 20.6 min) occupies the efficiency knee at **67.5 gated points per 100k output tokens**, whereas **Opus 5.5** spends **5.8× output tokens (389.5k)**, **~10× billed total tokens (50.75M)**, and **4.6× wall-clock time (94.1 min)** for a +4.7-point margin. Meanwhile, ultra-high-turn agents (DeepSeek-V4.1 at 212.1 turns / 63.20M tokens; MiniMax M4 at 190.4 turns / 58.22M, >99.4% cache hit) fall into an *over-iteration zone*—proving that longer tool loops cannot compensate for missing domain priors or spreadsheet engineering primitives.

![Compute-to-score Pareto frontier and container latency distribution across logged trajectories](https://file.cdn.minimax.io/public/fle-fig6_cost_efficiency-3-1796623447061.png?x-oss-process=image/format,webp)

Figure 5: Compute and latency frontier across logged trajectories spanning all five verticals: (a) Log output tokens vs. 28-unit gated score showing the Pareto knee and over-iteration zone; (b) Container wall-clock latency and mean interaction turns.

## Failure Anatomy (F1–F5), Operational Hazards, and a Dual-Track Post-Training Prescription

Auditing all 89 hard red-line gates and sandbox execution logs concentrates fatal failures into five actionable mechanisms (**F1–F5**):

![Brief-to-Detailed gains by vertical and multi-step propagation cliffs](https://file.cdn.minimax.io/public/fle-fig4_staircase_cliffs-4-1796443505053.png?x-oss-process=image/format,webp)

Figure 6: (a) Vertical-level Brief-to-Detailed gated gains (narrowest in PE due to multi-sheet engineering bottlenecks); (b) Sequential shock-propagation cliffs on multi-turn DCF updates and two-stage fund redemptions (F5).

- **F1 · Brittle Spreadsheet Engineering (32.6% proprietary gate failure vs. 74.2% open/PRC):** Pasting static floats instead of live formulas. On the HK consumer brand profile, **73.6%** of Brief and **68.1%** of Detailed judge-instances hardcode backup workbooks; on US mega-cap pre-earnings modeling, only **41.4%** maintain live driver propagation (0%–27.8% open/PRC). Auditability & Consistency marks the widest gap between proprietary (75.0%) and open/PRC (51.8%) tiers (+23.2 pp).
- **F2 · Accounting Identity & Valuation Bridge Collapse (39.3% vs. 64.2%):** Even under Detailed playbooks, **63.9%** of HK buyout LBO instances fail to balance forecast balance sheets, and **54.2%** of US cloud take-private models break the exit EV-to-equity bridge.
- **F3 · Statutory, Temporal & Blinding Breaches (44.3% vs. 55.2%):** Only **55.1%** pass NAIC RBC 12-month rolling dividend lookbacks, **54.2%** miscalculate HK Takeovers Code Rule 2.10 concert-party spouse exclusions, and multiple consumer-survey runs leak the client’s brand identity to respondents.
- **F4 · Multi-Source Authority Inversion (14.4% vs. 31.5%):** On US DB pension valuation, **14.9%** fail to deduplicate 247 participant rows and **33.8%** fail to remove 18 deceased records; on UK annuity longevity, **14.6%** blend voided Q3 or retail tables; and across corporate tasks, models routinely defer to conflicting vendor summaries or broken predecessor tabs over audited filings.
- **F5 · Multi-Turn & Sequential Propagation Cliffs (42.7% vs. 56.7%):** When a late-night supervisor email introduces three assumption updates in Turn 2 of the A-share consumer-staples DCF, 8-model Brief gated scores plunge from **34.0 to 6.8** (65/72 failing to wire `v2` dynamically while preserving `v1`); on mutual-fund redemptions, an intraday RMB 100M shock and anti-hindsight review collapses Brief scores from **37.9 to 0.0 across all 8 models** (Figure 6b).

![Gate failure rates across F1–F5 and dual-track post-training architecture](https://file.cdn.minimax.io/public/fle-fig5_failure_taxonomy-5-1796443505053.png?x-oss-process=image/format,webp)

Figure 7: (a) Mean hard-gate failure rates across F1–F5 by proprietary vs. open/PRC tiers; (b) Corresponding dual-track post-training prescription.

Long-horizon container execution also surfaced three **production engineering hazards**: Excel two-variable `TABLE()` arrays authored by Opus 5.5 collapsing to static scalars under headless LibreOffice recalculation; single-turn `>128k` output token overflows when serializing 76-item bilingual survey workbooks in one tool call; and upstream provider safety-classifier false positives blocking legitimate workforce and G&A restructuring due diligence.

Together, our attribution maps directly onto a **dual-track post-training prescription** (Figure 7b):

- **Track A · Verifiable Multi-File Sandbox RL (targeting execution-bound F1, F2, F5):** Pair multi-artifact container rollouts with four deterministic programmatic rewards—formula AST liveness checks, headless LibreOffice driver-perturbation propagation, endogenous three-statement balance and EV-bridge identities, and automated `.xlsx ↔ .pptx / .docx` cross-file numeric tie-outs.
- **Track B · Domain Mid-Training & Expert-Trajectory SFT (targeting cue-dependent F3, F4):** Internalize cross-jurisdictional statutory mechanics (CAS/IFRS, HK Takeovers Code Rule 2.10, NAIC RBC) from practitioner planning traces alongside explicit source-authority hierarchies (*Audited Statutory Filing > Executed Contract > Third-Party Terminal Export*).

## Scope Boundaries & Limitations

We interpret v1.0 results within clear methodological scope boundaries:

- **Iterative Calibration & Cross-Generation Generalization:** While discarded pilot items are audited against adversarial filtering bias and every rubric requires independent authoring-expert sign-off, v1.0 rubric disambiguation drew on anonymous diagnostic rollouts from evaluated model families; out-of-family generalization will continue to be tracked longitudinally across subsequent model generations.
- **Static File Sandboxes vs. Live Multi-App Collaboration:** v1.0 stages workplace communication via `.eml` threads and structured multi-round prompts rather than live Slack, calendar, or voice interactions with simulated colleagues.
- **Curated Workflow Depth vs. Long-Tail Sub-Sectors:** v1.0 prioritizes multi-hour depth across 28 core assignments; specialized verticals in our taxonomy—such as distressed debt workouts, volatility-surface calibration, and cross-border transfer pricing—are slated for **v2.0** expansion.
- **Offline Determinism vs. Live Web Discovery:** To guarantee container-level reproducibility across model generations, the v1.0 main track runs strictly offline, separating dynamic regulatory-scraping workflows into dedicated future tracks.

## Evaluation Governance, Contamination Defense, and Open Collaboration

A benchmark’s enduring value depends as much on resisting training contamination and rubric gaming as on domain realism. We maintain three governance commitments around Finance Last Exam:

### 1. Open Methodology, Controlled Private Executable Suite

In our technical report and project website, we **openly publish the complete methodological framework and architectural blueprint of Finance Last Exam**—including the institutional taxonomy, the Task–World–Rubric co-creation and quality-control pipeline, the paired Brief-vs.-Detailed and dual-axis attribution protocol, the F1–F5 failure taxonomy, desensitized profiles of all 28 tasks, and the full v1.0 leaderboard. To guard against web-scale pre-training leakage and targeted rubric overfitting—and to respect compliance boundaries on realistic financial materials—the **verbatim executable task packages (raw prompts, data rooms, and item-level rubrics) are maintained as a Controlled Private Evaluation Suite**, paired with periodic closed-book Lookahead Propensity (LAP) probes and private task rotation.

### 2. External-Only Judging, Version-Frozen Evaluation Packages, and Training-Corpus Auditing

To mitigate conflicts of interest between benchmark maintenance and internal model development, all deliverable grading is executed exclusively by our balanced three-family external jury (Anthropic, OpenAI, and Google) with **zero MiniMax models serving in any judge seat**, eliminating vendor self-grading bias. Final Finance Last Exam task rubrics, red-line gate definitions, grading scripts, and evaluation rollouts are version-frozen prior to leaderboard scoring (with SHA-256 inventories applied during forensic intake and release packaging) and excluded from internal reinforcement-learning and post-training datasets. Our internal pairwise RL task pool is built from independent public and synthetic environments sharing no Finance Last Exam tasks or workspaces (while widely covered public equities may independently appear in unrelated general financial research questions). Because large-scale internal financial mid-training corpora are assembled independently from broad commercial-diligence and research archives, we audit internal mid-training sources against Finance Last Exam to identify and quarantine any overlapping upstream diligence folders or entity-level derivatives prior to future training releases, and enforce systematic file-hash and entity-level decontamination prior to longitudinal evaluation of subsequent model checkpoints.

### 3. Building the Next Ceiling of Financial Intelligence with Domain Practitioners

Closing the gap between passing exams and surviving real institutional sign-off does not require trickier riddles—it requires **putting the practitioners who sign their names to numbers in charge of defining the work and the bar**.

We are actively building **Finance Last Exam v2.0** across broader verticals and deeper, more specialized institutional workflows. Explore the live leaderboard and all 28 desensitized task profiles on the [Finance Last Exam Project Website](https://financelastexam.ai/). We welcome frontier model teams to submit checkpoints for evaluation, and invite senior financial practitioners worldwide to join our co-creation network and the **MiniMax 10X** program.

Evaluation & Academic Inquiries:model@minimax.io

MiniMax 10X Practitioner Co-Creation:10x@minimax.io
