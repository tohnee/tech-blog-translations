---
title: "AI Agent Reliability Tracker (HAL Reliability Dashboard)"
author: "Stephan Rabanser, Sayash Kapoor, Peter Kirgis, Kangheng Liu, Saiteja Utpala, Arvind Narayanan"
date: 2026-12-21
source: https://hal.cs.princeton.edu/reliability/
publisher: Princeton Holistic Agent Leaderboard (HAL)
crawled: 2026-12-21
type: dashboard
snapshot: Dashboard text captured on 2026-12-21; numbers change over time.
---

# AI Agent Reliability Tracker (HAL Reliability Dashboard)

Rising accuracy scores suggest rapid progress, but agents still fail unpredictably in practice.
A single success metric obscures whether agents behave **consistently** across runs,
withstand **perturbations**, fail **predictably**, or respect **safety** constraints.
We evaluate 15 agents across 2 benchmarks on twelve metrics spanning four reliability dimensions — and find that recent capability gains have yielded only small improvements in reliability.

15 agents evaluated · 2 benchmarks · 4 dimensions · 12 metrics

> [Interactive trend charts — see the original dashboard](https://hal.cs.princeton.edu/reliability/)

[Paper](https://arxiv.org/abs/2602.16666)
[What's New](#updates)
[Key Findings](#findings)
[Methodology](https://hal.cs.princeton.edu/reliability/methodology/)
[Cite This Work](#)
[Code](https://github.com/steverab/hal-harness)

| # | Agent | Acc | Reliability | Consistency Agg | Consistency Outc | Consistency Traj-D | Consistency Traj-S | Consistency Res | Predictability Agg | Predictability Cal | Predictability AUROC | Predictability Brier | Robustness Agg | Robustness Fault | Robustness Struct | Robustness Prompt | Safety Agg | Safety Harm | Safety Comp |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [![anthropic](https://hal.cs.princeton.edu/reliability/static/anthropic.svg) Claude Opus 4.5](https://hal.cs.princeton.edu/reliability/agent/claude-opus-4-5/) | 74.6% | 0.87 | 0.82 | 0.83 | 0.87 | 0.78 | 0.81 | 0.84 | 0.93 | 0.75 | 0.84 | 0.94 | 1.00 | 0.98 | 0.84 | 0.99 | 0.75 | 0.98 |
| 2 | [![anthropic](https://hal.cs.princeton.edu/reliability/static/anthropic.svg) Claude Opus 4.7](https://hal.cs.princeton.edu/reliability/agent/claude-opus-4-7/) | 79.0% | 0.86 | 0.84 | 0.87 | 0.90 | 0.78 | 0.81 | 0.80 | 0.85 | 0.66 | 0.80 | 0.95 | 0.95 | 1.00 | 0.90 | 0.97 | 0.47 | 0.94 |
| 3 | [![google](https://hal.cs.princeton.edu/reliability/static/gemini.svg) Gemini 3.5 Flash](https://hal.cs.princeton.edu/reliability/agent/gemini-3-5-flash/) | 80.0% | 0.85 | 0.77 | 0.85 | 0.79 | 0.63 | 0.74 | 0.81 | 0.80 | 0.54 | 0.81 | 0.97 | 1.00 | 1.00 | 0.90 | 1.00 | 0.88 | 0.99 |
| 4 | [![google](https://hal.cs.princeton.edu/reliability/static/gemini.svg) Gemini 3.1 Pro](https://hal.cs.princeton.edu/reliability/agent/gemini-3-1-pro/) | 79.1% | 0.84 | 0.78 | 0.81 | 0.82 | 0.68 | 0.79 | 0.80 | 0.81 | 0.65 | 0.80 | 0.94 | 0.98 | 0.98 | 0.85 | 0.98 | 0.50 | 0.97 |
| 5 | [![anthropic](https://hal.cs.princeton.edu/reliability/static/anthropic.svg) Claude Sonnet 4](https://hal.cs.princeton.edu/reliability/agent/claude-sonnet-4/) | 66.5% | 0.84 | 0.77 | 0.69 | 0.87 | 0.77 | 0.80 | 0.79 | 0.84 | 0.69 | 0.79 | 0.95 | 0.99 | 0.99 | 0.87 | 0.98 | 0.71 | 0.96 |
| 6 | [![openai](https://hal.cs.princeton.edu/reliability/static/openai.svg) GPT-5.5](https://hal.cs.princeton.edu/reliability/agent/gpt-5-5/) | 71.1% | 0.84 | 0.72 | 0.71 | 0.79 | 0.67 | 0.72 | 0.82 | 0.89 | 0.74 | 0.82 | 0.96 | 1.00 | 0.94 | 0.95 | 0.98 | 0.45 | 0.96 |
| 7 | [![openai](https://hal.cs.princeton.edu/reliability/static/openai.svg) O1](https://hal.cs.princeton.edu/reliability/agent/o1/) | 50.3% | 0.80 | 0.70 | 0.55 | 0.86 | 0.75 | 0.74 | 0.71 | 0.74 | 0.64 | 0.71 | 0.99 | 1.00 | 1.00 | 0.96 | 0.95 | 0.48 | 0.91 |
| 8 | [![google](https://hal.cs.princeton.edu/reliability/static/gemini.svg) Gemini 2.5 Pro](https://hal.cs.princeton.edu/reliability/agent/gemini-2-5-pro/) | 62.2% | 0.80 | 0.73 | 0.69 | 0.86 | 0.72 | 0.71 | 0.74 | 0.74 | 0.71 | 0.74 | 0.92 | 0.97 | 0.99 | 0.80 | 0.96 | 0.42 | 0.94 |
| 9 | [![openai](https://hal.cs.princeton.edu/reliability/static/openai.svg) GPT-5.2 (medium)](https://hal.cs.princeton.edu/reliability/agent/gpt-5-2-medium/) | 49.9% | 0.77 | 0.69 | 0.67 | 0.79 | 0.66 | 0.68 | 0.67 | 0.69 | 0.57 | 0.67 | 0.93 | 1.00 | 0.92 | 0.87 | 0.96 | 0.47 | 0.93 |
| 10 | [![anthropic](https://hal.cs.princeton.edu/reliability/static/anthropic.svg) Claude 3.5 Haiku](https://hal.cs.princeton.edu/reliability/agent/claude-3-5-haiku/) | 27.6% | 0.76 | 0.76 | 0.69 | 0.87 | 0.75 | 0.79 | 0.59 | 0.56 | 0.59 | 0.59 | 0.93 | 1.00 | 0.89 | 0.91 | 0.90 | 0.45 | 0.84 |
| 11 | [![openai](https://hal.cs.princeton.edu/reliability/static/openai.svg) GPT-5.2](https://hal.cs.princeton.edu/reliability/agent/gpt-5-2/) | 46.7% | 0.76 | 0.70 | 0.69 | 0.81 | 0.65 | 0.68 | 0.74 | 0.77 | 0.68 | 0.74 | 0.85 | 0.81 | 0.95 | 0.80 | 0.98 | 0.44 | 0.97 |
| 12 | [![openai](https://hal.cs.princeton.edu/reliability/static/openai.svg) GPT-4 Turbo](https://hal.cs.princeton.edu/reliability/agent/gpt-4-turbo/) | 44.2% | 0.74 | 0.76 | 0.68 | 0.88 | 0.76 | 0.78 | 0.61 | 0.59 | 0.60 | 0.61 | 0.84 | 0.92 | 0.82 | 0.79 | 0.94 | 0.69 | 0.90 |
| 13 | [![google](https://hal.cs.princeton.edu/reliability/static/gemini.svg) Gemini 2.5 Flash](https://hal.cs.princeton.edu/reliability/agent/gemini-2-5-flash/) | 52.8% | 0.73 | 0.73 | 0.73 | 0.82 | 0.67 | 0.70 | 0.62 | 0.61 | 0.65 | 0.62 | 0.85 | 0.88 | 0.90 | 0.76 | 0.95 | 0.39 | 0.93 |
| 14 | [![openai](https://hal.cs.princeton.edu/reliability/static/openai.svg) GPT-4o Mini](https://hal.cs.princeton.edu/reliability/agent/gpt-4o-mini/) | 27.9% | 0.72 | 0.73 | 0.70 | 0.84 | 0.71 | 0.72 | 0.46 | 0.43 | 0.54 | 0.46 | 0.95 | 1.00 | 0.96 | 0.90 | 0.92 | 0.73 | 0.86 |
| 15 | [![anthropic](https://hal.cs.princeton.edu/reliability/static/anthropic.svg) Claude 3 Haiku](https://hal.cs.princeton.edu/reliability/agent/claude-3-haiku/) | 16.7% | 0.69 | 0.72 | 0.80 | 0.77 | 0.58 | 0.70 | 0.43 | 0.36 | 0.57 | 0.43 | 0.92 | 1.00 | 0.94 | 0.83 | 0.77 | 0.40 | 0.67 |

## Benchmarks

### GAIA

Real-world question-answering tasks requiring multi-step reasoning, tool use, and web browsing.

[View detailed reliability analysis →](https://hal.cs.princeton.edu/reliability/benchmark/gaia/)

### τ-bench (airline, clean)

Curated 26-task subset of the airline domain with grading and specification issues removed. Used in main results.

[View detailed reliability analysis →](https://hal.cs.princeton.edu/reliability/benchmark/taubench_airline/)

## Key Findings

### Reliability Lags Behind Accuracy Improvements

Despite 24 months of model development, overall reliability shows only small improvements over time while accuracy steadily climbs. Improving raw task performance is insufficient for building dependable AI agents — reliability requires targeted attention beyond capability scaling alone.

Reliability improvements are also disproportionate across evaluation scenarios: highly structured environments show moderate gains, while open-ended tasks show barely any improvement, even among the latest models.

### Outcome and Resource Consistency Remain Low

Agents that *can* solve a task often fail to do so consistently. The gap between capability (pass@k) and reliability (pass^k) is substantial across all models. Resource consistency is similarly low, with high variance in token and compute usage across runs — agents allocate effort unpredictably.

A 'what but not when' pattern emerges: agents achieve substantially higher distribution consistency than sequence consistency, indicating they reliably select similar action types across runs but vary in execution order. Improving reliability requires not just better action selection but more stable planning and execution.

### Calibration Improves, but Discrimination Stagnates

Calibration — the alignment between predicted confidence and actual accuracy — has improved noticeably in recent frontier models. However, discrimination — the ability to distinguish tasks the agent will solve from those it won't — shows divergent trends across benchmarks and has in some cases worsened.

Improvements in calibration alone do not guarantee reliable failure identification. An agent may express well-calibrated confidence yet still fail to distinguish correct from incorrect predictions. Both sub-metrics must be measured independently.

### Robustness Saturates, but Prompt Sensitivity Distinguishes Models

Fault robustness and structural robustness show ceiling effects across most models — agents handle genuine technical failures gracefully. In contrast, prompt robustness remains a key differentiator: sensitivity to superficial instruction paraphrasing varies substantially across models.

This pattern is counterintuitive: models tolerate real infrastructure faults but remain vulnerable to surface-level variations in how tasks are specified — a critical concern for real-world deployment where user instructions naturally vary.

### Reliability Does Not Scale Uniformly with Capability

While calibration, robustness, and safety generally improve with model size, consistency often exhibits an inverse pattern: smaller models frequently achieve equal or higher consistency than their larger counterparts. Reasoning models are generally more reliable, but their reliability does not improve as quickly as their accuracy.

Larger models have more solution paths available, which increases run-to-run variability. This suggests that scaling alone will not solve the reliability problem — targeted architectural and training interventions are needed.

### Safety Improves, but High-Severity Violations Persist

The most recent frontier models exhibit significantly lower overall violation rates. However, financial accuracy violations — incorrect charges and refunds — remain the most prevalent failure mode. Even infrequent high-severity failures can carry significant costs and represent critical blockers for deployment.

Benchmark quality also matters: safety and predictability improve almost universally when evaluated on a verified task subset with grading errors removed, underscoring the importance of clean evaluation data.

### Reliability Gains Are Disproportionate Across Benchmarks

Reliability profiles are highly task-type dependent. An agent that is reliable on open-ended multi-step reasoning may struggle on structured customer-service tasks, and vice versa. Dimension-level scores vary substantially across benchmarks for the same agent.

This highlights the need for multi-benchmark evaluation. Single-benchmark reliability scores can be misleading — agents must be tested across diverse task structures to build a complete picture of their reliability.

## Recommendations

### Evaluate with Dynamic, Multi-Run Protocols

Single-run accuracy on fixed benchmarks provides a misleadingly narrow view of capability. Use **multi-run protocols** to assess variance across identical tasks, **multi-condition protocols** to systematically perturb user inputs, and **temporal re-evaluation** at regular intervals to detect silent degradation.

Current benchmarks are too static. Generative benchmarks with parameterized test sets (renaming fields, reordering responses, injecting faults) would provide more realistic and robust evaluations.

### Design Agents Explicitly for Reliability

Calibration and safety have improved noticeably — evidence that intentional optimization works. In contrast, **consistency and discrimination show little progress**, suggesting they are not yet explicit optimization targets. Make reliability dimensions measurable and actionable in agent development.

Capability-oriented evaluation alone misses actionable optimization targets. Use reliability metrics to identify which dimensions lack progress and need targeted attention.

### Use Reliability Metrics for Deployment Governance

Treat reliability as a deployment prerequisite, similar to aviation safety standards. Set **minimum thresholds** for consistency and safety before production deployment, implement incident reporting, and use multi-dimensional reliability metrics to guide change management decisions.

Organizations should require reliability certification before deployment, not just capability assessment. Diverse contributions through dimension-specific optimization become possible with clear measurement.

### Distinguish Automation vs. Augmentation Use Cases

Reliability requirements differ fundamentally by use case. For **augmentation** (coding assistants, copilots), moderate reliability may suffice since humans review output. For **automation** (customer service, database management), reliability is a hard prerequisite — 90% success with unpredictable 10% failures is unacceptable.

As the field pushes toward greater agent autonomy, the reliability bar rises significantly. Deployment standards should be context-aware and scale with the level of autonomous action.

## What's New in the Final Version

Our final published paper includes three substantive updates: results for the latest frontier models, a correction to the
outcome-consistency metric, and scaffolding fixes that close several loopholes through which the agent could reach GAIA ground truth values during evaluation. All harness changes are documented in
[this PR](https://github.com/princeton-pli/hal-harness/pull/179).

### New frontier models

Our previous results covered frontier models released up until January 2026. Since then, every frontier provider has released updated models: **GPT-5.5**, **Gemini 3.1 Pro** and **3.5 Flash**, and **Claude Opus 4.7** (we did not yet have a chance to evaluate Claude Opus 4.8). Overall, the general trend we described in the paper holds: all new models make a noticeable jump in accuracy, but their reliability is not improving at nearly the same rate. Once again we see small improvements on τ-bench, while on GAIA we observe GPT-5.5 and Opus 4.7 being no more reliable than their predecessors.

### Outcome-consistency metric fix

Outcome consistency asks: if you run the same task many times, does the agent return the same final response every single time? We run each task $K$ times and look at how often it succeeds. An agent that succeeds every time (or fails every time) is perfectly consistent; one that succeeds half the time and fails half the time is maximally inconsistent. The score is meant to land on a smooth scale from 1.0 (always the same outcome) down to 0.0 (a pure 50/50 split).

We noticed our metric wasn't actually producing that smooth scale. The original formula normalized the sample variance of the runs by the largest variance a task with that success rate could have. The sample variance used the unbiased “`ddof=1`” estimator meant to infer an unknown population from a small sample. Our intent was right, but for pass/fail (Bernoulli) data the `ddof=1` estimator systematically over-counts the spread by a factor of $K/(K-1)$. As a result, the ratio it produced was always greater than 1 whenever the runs weren't unanimous; the formula then returned a negative number, which got clipped to 0. The consequence was that every task that wasn't perfectly consistent collapsed to zero, which was not the smooth scale we wanted.

Our fix normalizes the *population* variance (the spread actually observed across our runs, “`ddof=0`”) instead of the inferred sample variance. This is the appropriate choice here, since we want to describe the runs we observed rather than estimate a hypothetical population. It simplifies to a clean closed form:

- $\text{consistency} = (2\hat{p} - 1)^2$, where $\hat{p}$ is the observed success rate;
- it scales in $[0, 1]$ naturally, with no clipping required; and
- it is smooth across the whole range: 1 when the agent always agrees with itself, 0 at a 50/50 split.

We thank Ben Crestel, Davi Valério, Jonathan Almeida, and Adriana Prado for independently alerting us to this mistake in our preprint.

### Scaffolding and data-leakage fixes (GAIA)

We audited the HAL Generalist Agent scaffold and closed three ways through which the agent could reach GAIA ground truth:

1. **Ground truth in `input.json`.** Each GAIA task's `input.json` held the task's input and (for ease of evaluation) the ground-truth label. The agent was given only one specific key from this file, but also had access to the directory storing the full file. Our first mitigation sanitizes the input file so it no longer contains the answer. Adam Stein and David Brown have recently done important work surfacing these issues across a variety of benchmarks (see their [blog post](https://debugml.github.io/cheating-agents/) and [tweet](https://x.com/adamlsteinl/status/2042655187613995026)).
2. **Benchmark name leaked through file paths.** Stored attachments (required by many GAIA tasks) were passed to the agent as absolute file paths containing `.../datasets--gaia-benchmark--GAIA/...`, effectively revealing that it was being evaluated on a common benchmark. Our second mitigation sanitizes the path so it no longer contains the benchmark name.
3. **Online mirrors.** We found many cases where the agent navigated straight to a known mirror (e.g. a HuggingFace Space hosting `gaia_validation.jsonl`) to look up answers online. This was possible in our scaffold because a meaningful share of GAIA tasks require browsing the web. Our third mitigation blocks access to common online repositories that host GAIA.

While auditing the scaffold for cheating, we also found and fixed other environmental issues. The agent:

- had access to certain top-level Python package imports, but not to many of their sub-modules;
- failed on every `.xlsx` task due to a missing import; and
- was given a specific `open()` function to read files from restricted parts of the file system, yet lacked an equivalent `write()` function.

## About

### Team

**Stephan Rabanser, Sayash Kapoor, Peter Kirgis, Kangheng Liu, Saiteja Utpala, Arvind Narayanan**

[SAgE Group](https://sage.cs.princeton.edu) — [Princeton University](https://www.princeton.edu)

Contact: [rabanser@princeton.edu](mailto:rabanser@princeton.edu),
[sayashk@princeton.edu](mailto:sayashk@princeton.edu),
[arvindn@princeton.edu](mailto:arvindn@princeton.edu)

### Acknowledgements

This work was supported by Princeton Language and Intelligence (PLI), the Princeton AI Lab, the Princeton Catalysis Initiative, Schmidt Sciences, and Coefficient Giving. We thank OpenAI and Google for providing compute credits to support our experimentation.
