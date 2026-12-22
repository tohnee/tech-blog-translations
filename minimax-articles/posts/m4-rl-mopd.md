---
title: "Behind MiniMax M4’s RL and MOPD: Simple but Effective Algorithms at 3T Scale"
date: 2026-12-16
source: https://www.minimax.io/blog/m4-rl-mopd
crawled: 2026-12-22
---

# Behind MiniMax M4’s RL and MOPD: Simple but Effective Algorithms at 3T Scale

2026-12-16

MiniMax M4, RL, MOPD

In our [previous post on Forge](https://www.minimax.io/blog/forge-v2), we covered the systems side of M4’s post-training: rollout scheduling, co-located training and inference, and fault tolerance across tens of thousands of chips. Here, we turn back to algorithms and training dynamics to share how M4’s post-training pipeline works in practice.

This post has two parts. The first covers the recipe itself: how domain-specialized expert training and Multi-Teacher On-Policy Distillation (MOPD) work together as a two-stage pipeline, and how our core RL and distillation objectives are designed. The second shares the optimization and numerical pitfalls that surfaced when we scaled FP4 on-policy training to nearly 3T parameters, together with our analysis of them.

## Algorithmic Recipe

### Why Train Domain Experts First, Then Consolidate via Multi-Stage MOPD

M4’s post-training runs in two stages: domain-specialized expert training followed by MOPD. Starting from a shared SFT checkpoint, we train specialized experts in parallel across capability tracks (primarily via RL, with some tracks using RFT) and then consolidate them into a single student model through MOPD. The 28 experts listed in our technical report (spanning Coding, Terminal, Computer Use, Design, Science, Finance, and other verticals) are only the final cohort merged into the release model. Over the full development cycle, many more experts went through iterative training, replacement, and staged merges.

Why not throw every task into one monolithic RL run? Avoiding cross-domain interference across tasks with wildly different horizons, sandboxes, and reward scales is part of the answer, but the bigger practical reason is **decoupling iteration speed across tracks so improvements can be merged in rolling stages**.

Across agent verticals, data curation, environment stability, and verifier quality rarely mature at the same pace. If every track shares a single RL job, one broken sandbox or reward exploit stalls the entire run, and newly ready domains cannot easily join mid-stream. Splitting into independent experts lets each track iterate and debug on its own schedule while MOPD folds gains in stage by stage: stronger specialists swap in for older versions, newly validated tracks join the next round, and the consolidated student becomes a stronger starting point for future iterations.

In compute terms, the **vast majority of post-training compute** goes into independent expert exploration, while downstream MOPD consolidation is comparatively light. We return to why MOPD runs so efficiently, in both token utilization and long-tail rollout control, in the MOPD section below.

### Domain-Specialized Expert RL

#### CISPO

For single-domain expert RL, we build on our in-house **CISPO** (Clipped IS-weight Policy Optimization) algorithm, maximizing:

$$\begin{aligned} \mathcal{J}_{\mathrm{CISPO}}(\theta) = \mathbb{E}_{x,\;\{y_i\}_{i=1}^{G}\sim\pi_{\mathrm{roll}}}\Bigg[ &\frac{1}{\sum_{i=1}^{G}|y_i|}\sum_{i=1}^{G}\sum_{t=1}^{|y_i|}\operatorname{sg}\!\Big[\min\big(r_{i,t}(\theta),\,c\big)\Big] \cdot A_{i,t}\,\log\pi_\theta(y_{i,t}\mid x,y_{i,<t}) \Bigg] \end{aligned}$$

Each term in the objective plays a direct role:

- $\{y_i\}_{i=1}^G$ is a group of $G$ trajectories sampled from the rollout policy $\pi_{\mathrm{roll}}$ for prompt $x$, and $A_{i,t}$ is the token-level advantage estimate.
- $r_{i,t}(\theta)=\pi_\theta(y_{i,t}\mid x,y_{i,<t})/\pi_{\mathrm{roll}}(y_{i,t}\mid x,y_{i,<t})$ is the token-level importance-sampling (IS) ratio, whose clipped weight is capped by a one-sided ceiling $c$.
- $\operatorname{sg}[\cdot]$ denotes stop-gradient: the clipped importance weight rescales the policy gradient without differentiating through the ratio itself.
- Normalizing by the total group token count $\textstyle\sum_{i=1}^{G}|y_i|$ weights every valid token equally across trajectories of different lengths within the group.

Validated thoroughly across prior MiniMax model generations, CISPO continues to support stable long-horizon training at M4’s ~3T scale under our semi-asynchronous training framework.

#### Joint Reasoning-Length and Turn Penalties

At deployment, users need a clean knob to trade inference cost against capability, so we train jointly across five **Reasoning Effort** levels: low, medium, high, xhigh, and max. Our first attempt penalized only the total reasoning tokens $\ell$ in a trajectory, with a penalty weight that decayed at higher effort levels. Looking at the resulting rollouts exposed an obvious shortcut: penalizing reasoning length alone mostly shortened thinking inside each turn while leaving the number of interaction turns $n$ almost unchanged, as the model cut its reasoning short and leaned on extra tool calls and trial-and-error edits to push tasks forward.

That fragmented style saved very few output tokens overall and felt noticeably slower in practice. In real agent workflows, every extra turn pays for command execution, environment latency, and another pass over a growing context, so piling up blind trial-and-error turns directly inflates end-to-end wall-clock time. What users actually want is a model that **thinks things through within each turn and then takes only the actions and edits it needs**. Just as important, our coding and agent tracks train and evaluate across multiple agent harnesses, including MCode, Codex CLI, OpenCode, and mini-SWE-agent, and fragmented turn habits generalize poorly across external harnesses.

We therefore penalize reasoning tokens $\ell$ and interaction turns $n$ together, measured against lower-quantile baselines $q_\ell, q_n$ within each prompt–effort subgroup $(x, b)$:

$$r_{\mathrm{eff}} = -\min\!\left(C_{\max},\; k(b)\left(\frac{[\ell - q_\ell]_+}{L_{\mathrm{norm}}} + \gamma\,\frac{[n - q_n]_+}{N_{\mathrm{norm}}}\right)\right)$$

Here $[z]_+ = \max(z, 0)$, $k(b)$ decays as the requested effort level increases, $L_{\mathrm{norm}}$ and $N_{\mathrm{norm}}$ are reference scales, $\gamma$ controls the relative weight on turns, and $C_{\max}$ caps the maximum deduction. Two details matter in practice:

- **Subgroup lower-quantile baseline.** Agent trajectory lengths are heavy-tailed, so subtracting a lower-quantile baseline delays saturation at $C_{\max}$ and preserves meaningful penalty differences among trajectories in the upper tail.
- **Bounded penalty cap** $C_{\max}$**.** Keeping $C_{\max}$ strictly below the raw reward margin between positive and negative outcomes (for binary rewards, $C_{\max} < 1$) guarantees that every successful trajectory still outranks every failed trajectory, encouraging more decisive execution within the same outcome tier.

When we branched from a shared checkpoint to compare the length-only penalty against the joint penalty, the shift was immediate: adding the turn penalty pushed training reward higher, cut total interaction turns sharply, and increased the tokens spent per remaining turn, meaning more complete reasoning and editing per interaction, while still finishing with ~20% fewer total response tokens than the length-only baseline. The same gain held up at evaluation: on DeepSWE v1.1 under both mini-SWE-agent and OpenCode, the joint penalty achieved higher pass rates with shorter outputs at every effort level.

![Training dynamics comparing length-only vs. joint length-and-turn penalties and Pareto frontiers on DeepSWE v1.1](https://file.cdn.minimax.io/public/m4-rl-mopd/01-reasoning-effort-joint-penalty-1797401802001.png?x-oss-process=image/format,webp)

Training dynamics comparing length-only vs. joint length-and-turn penalties (a–d), and length–pass-rate Pareto frontiers across five effort levels on DeepSWE v1.1 under mini-SWE-agent and OpenCode (e–f).

### MOPD Consolidation and Horizon Expansion

#### OPD Objective and Sampled-Token Supervision

Before getting into multi-expert merging, it helps to look at what On-Policy Distillation (OPD) optimizes and why it fits directly into the RL framework above.

In traditional offline distillation, the student runs SFT on static trajectories generated by the teacher, so during training it is always conditioned on teacher prefixes. At deployment, however, the student must continue from its own generated prefixes. Once an early step deviates, subsequent generation lands on contexts never covered during training, and errors compound over turns (exposure bias). OPD instead has the student roll out trajectories on its own in the environment while the expert only scores along the prefixes the student actually visits, keeping the training state distribution aligned with deployment.

At every context $(x, y_{<t})$ the student visits, we want its next-token distribution $\pi_\theta(\cdot\mid x,y_{<t})$ to match the corresponding frozen domain expert $\pi_E(\cdot\mid x,y_{<t})$ by minimizing token-level reverse KL:

$$\begin{aligned} &D_{\mathrm{KL}}\!\big(\pi_\theta(\cdot\mid x,y_{<t}) \parallel \pi_E(\cdot\mid x,y_{<t})\big) = \sum_{y=1}^{V} \pi_\theta(y\mid x,y_{<t})\,\log\frac{\pi_\theta(y\mid x,y_{<t})}{\pi_E(y\mid x,y_{<t})} \end{aligned}$$

For a fixed prefix $(x,y_{<t})$, taking the negative gradient of the current-step reverse KL with respect to $\theta$ and applying $\textstyle\sum_y \nabla_\theta\pi_\theta(y\mid x,y_{<t}) = \nabla_\theta 1 = 0$ rewrites the update as an expectation over tokens sampled from the student itself:

$$\begin{aligned} -\nabla_\theta D_{\mathrm{KL}}\!\big(&\pi_\theta(\cdot\mid x,y_{<t}) \parallel \pi_E(\cdot\mid x,y_{<t})\big) \\ = \mathbb{E}_{y_t\sim\pi_\theta}\!\Big[ &\big(\log\pi_E(y_t\mid x,y_{<t}) - \log\pi_\theta(y_t\mid x,y_{<t})\big) \cdot \nabla_\theta\log\pi_\theta(y_t\mid x,y_{<t}) \Big] \end{aligned}$$

This takes the exact form of a policy gradient, which is why the expert–student log-probability gap on sampled tokens works directly as a token-level distillation signal.

In production training, trajectories and student log-probabilities come from the slightly lagged rollout policy $\pi_{\mathrm{roll}}$ rather than the current learner $\pi_\theta$. Algorithmically and in code, **we reuse the exact CISPO update from single-domain RL and swap out only the advantage** $A_{i,t}$: the student rolls out trajectories under $\pi_{\mathrm{roll}}$, each trajectory routes to its domain’s frozen expert for a single batched prefill, and we plug the clipped sampled-token gap straight into CISPO (clipping both the gap and the importance-sampling ratio to keep asynchronous updates well-behaved):

$$A_{i,t} = \operatorname{clip}\!\Big(\log\pi_E(y_{i,t}\mid x,y_{i,<t}) - \log\pi_{\mathrm{roll}}(y_{i,t}\mid x,y_{i,<t}),\;-c_A^-,\,c_A^+\Big)$$

Why supervise only the single sampled token instead of pulling full-vocabulary distributions for exact analytic KL? First, at ~3T parameters with a ~200K vocabulary and dozens of experts scoring concurrently online, materializing and shipping full-vocabulary logits across nodes adds substantial systems overhead. Second, experiments showed it was unnecessary: backed by a large global batch size, a tightly aligned training-inference stack, and a robust base model, sampled-token log-probability gaps reliably match, and in several domains slightly outperform, the single-domain experts.

We also tested common OPD variants, including top-k token supervision, batch-level advantage centering or normalization, and asymmetric weights on positive versus negative gaps. At large multi-domain scale, none delivered meaningful extra gains, so production keeps the simplest uncentered, unnormalized form above. We do retain two-sided clipping to tame tail variance: when sampling lands on a rare token where either the student or the expert assigns minuscule probability, raw log-probabilities can diverge sharply, and clipping keeps isolated tail tokens from dominating a step.

Compared with outcome-reward RL, MOPD also brings three practical throughput advantages:

- **No online reward evaluation.** Multi-turn agent RL typically runs container test suites, final-state verifiers, or judge models after rollout completion, consuming both wall-clock time and sandbox capacity. MOPD derives supervision entirely from a single frozen-expert prefill, eliminating online task evaluation altogether.
- **Near-zero group-filtering waste.** GRPO-style methods discard entire groups when all rollouts pass or all fail (zero\_std), yielding an average decoded-to-trained token ratio around $1.25\times$ across our RL tracks. MOPD has no such filtering loss: barring environment errors, every trajectory enters training, converting **over 97%** of student-generated tokens into valid gradient updates.
- **Early-stage horizon truncation and timeout tail reclamation.** Outcome-reward RL struggles to abort slow trajectories mid-flight because incomplete runs lack terminal rewards. In MOPD, every token carries an expert log-probability, so any completed prefix is already a valid training example. Truncating generation length during early training stages and enforcing rollout timeouts to cut off the slowest 1% of trajectories beyond **P99**, while recycling their completed prefixes into training, sharply reduces idle time spent waiting on stragglers.

#### Staged Horizon Expansion

In long-context agent MOPD, **Staged Horizon Expansion** is a key practical recipe. When distilling long-horizon experts trained via RL at 192K or 512K context windows, the most direct approach is to run full-length distillation from step zero. In practice, starting at full length makes each step slow, yields sluggish early benchmark gains, and leaves training vulnerable to long-tail noise that can take many steps to recover from.

Inspecting per-token logs across truncation lengths also reveals a misleading summary metric. Averaged across the full trajectory, the raw unclipped log-probability gap ($\log\pi_E - \log\pi_{\mathrm{roll}}$) looks closer to zero in a full-length run than in a short-window run, not because full-length training learns the prefix any better, but because expert–student divergence is unevenly distributed across context positions.

In the 128K multi-expert consolidation run below, bucketing tokens by context position shows that the gap sits primarily in the early prefix and flattens out as interaction history accumulates, where student and expert predictions are already much closer. The 0–128K global mean (-0.080) appears closer to zero than the 0–32K mean (-0.125) simply because it averages in a long tail of small-gap tokens, and the short-window run’s gap over 0–32K is also comparable to -0.125. Once aligned by context position, full-length and short-window training match almost identically across the shared prefix.

![Mean expert-student log-probability gap across context positions in a 128K multi-expert consolidation run](https://file.cdn.minimax.io/public/m4-rl-mopd/02-context-pos-logprob-gap-1797401802002.png?x-oss-process=image/format,webp)

Mean expert–student log-probability gap across context positions in a 128K multi-expert consolidation run, comparing the 0–32K prefix mean (-0.125) against the 0–128K full-trajectory mean (-0.080).

Moreover, opening the full context window too early introduces pronounced **context drift**. Because MOPD rolls out trajectories from the student while frozen experts only score along student-visited contexts, small early deviations in actions and tool outputs compound over dozens of turns, pushing late-trajectory contexts out of distribution (OOD) relative to states the expert would visit on its own. On these OOD tails, expert prefill log-probability gaps carry systematic *context bias*, and because token-level loss aggregation gives greater weight to trajectories that hit the length cap, those noisy tails dilute the clean alignment signal from earlier prefixes.

From the perspective of the supervision signal itself, OPD provides dense token-level supervision so a truncated prefix already contains sufficient and informative alignment signals, unlike outcome-reward RL, which must finish 100K+ token trajectories just to observe a single terminal reward. We therefore start long-context distillation on a shorter truncated window (for example, 32K or 64K, while retaining completed prefixes from longer rollouts) and expand the horizon as needed once the short-window distribution aligns.

![Schematic comparison of full-length distillation from scratch vs. staged horizon expansion](https://file.cdn.minimax.io/public/m4-rl-mopd/03-context-drift-schematic-1797401802003.png?x-oss-process=image/format,webp)

Schematic comparison of (a) full-length distillation from scratch, where early student deviations compound into OOD tail drift, versus (b) staged horizon expansion, which aligns the prefix first before extending to full context.

By the time the short-window stage converges, most experts’ core capabilities have already transferred, and later horizon expansion mainly helps domains that depend on end-of-trajectory verification and wrap-up steps. And because the student’s prefix already matches the expert, longer rollouts stay on-distribution and pick up those tail behaviors in relatively few steps.

The compute savings are large. Across DeepSWE v1.1, ProgramBench, and AutomationBench, the prefix stage alone closes **over 80%** of the score gap to the expert in just **10%–15%** of full-length GPU-hours, and staged expansion matches or slightly beats the domain experts within **40%** of the full-length budget. Full-length training from scratch, by contrast, still falls short of the expert level on DeepSWE v1.1 and ProgramBench after spending **more than 2.5×** the compute of staged expansion.

![Training compute vs. benchmark score comparing Staged Horizon Expansion against full-length training](https://file.cdn.minimax.io/public/m4-rl-mopd/04-mopd-horizon-expansion-1797401802004.png?x-oss-process=image/format,webp)

Training compute vs. benchmark score comparing Staged Horizon Expansion against full-length training from scratch across three benchmarks (vertical dotted lines mark horizon expansions).

## Training Phenomena and Mechanistic Analysis

The recipe above is not complicated in itself, but getting it to run stably at nearly 3T parameters, in FP4, and in long-horizon agent environments meant working through quite a few pitfalls. Often, a seemingly anomalous signal on a training curve came not from the algorithm or the data, but from statistical conventions, numerical precision, or optimizer settings. Below we walk through a few of the phenomena we found most worth sharing.

### A Gap Curve That Only Looks Worse

Monitoring MOPD curves revealed a counterintuitive pattern. On several tasks, over the first ~30 steps, the global mean unclipped log-probability gap ($\log\pi_E - \log\pi_{\mathrm{roll}}$) moved *away* from zero, dropping from $-0.46$ to below $-0.50$, as if the student were diverging from the expert. Splitting assistant outputs by structural tags into reasoning (inside thinking blocks), tool\_call, and plain-text content (typically under 5% of tokens) showed the exact opposite: relative to step 0, every individual region was converging smoothly toward zero.

![Per-region vs. global log-probability gap dynamics over the first 28 MOPD steps](https://file.cdn.minimax.io/public/m4-rl-mopd/05-simpson-region-gap-1797401802005.png?x-oss-process=image/format,webp)

Per-region vs. global log-probability gap dynamics over the first 28 MOPD steps: (a) change in unclipped log-probability gap relative to step 0, and (b) token share of each region within the truncated training window.

The dip in the global mean is a textbook **Simpson’s paradox** caused by a shifting token mix. Because tool\_call tokens are tightly constrained by schemas and command syntax, they start with a gap only about one-third that of open-ended reasoning and align quickly. As the student picks up the expert’s deeper reasoning habits early in training, per-turn thinking grows longer, increasing the share of larger-gap reasoning tokens inside the fixed truncation window, crowding out smaller-gap tool\_call tokens, and pulling the weighted average down even as every region improves.

This also shows that, in multi-turn agent OPD, schema-constrained tool calls align easily, while what truly separates the student from the expert and supplies most of the learning signal is the open-ended reasoning and planning inside thinking blocks.

### Training-Inference Operator Discrepancies on Sampled Tokens

Both the distillation signal $A_{i,t}$ and the importance-sampling ratio rely on the same assumption: each token $y$ is sampled from the rollout engine’s distribution, and its log-probability is later recomputed by a second operator stack during frozen-expert prefill or trainer forward passes.

To isolate what tiny numerical differences between two operator stacks do on their own, consider comparing a model against *identical weights*. Fix any context prefix, let $p_{\mathrm{roll}}(y)$ be the normalized distribution used to sample tokens (incorporating sampling temperature, with both sides logging normalized log-probabilities under the same convention), and let $p_{\mathrm{recomp}}(y)$ be the normalized distribution from prefill or trainer recomputation. When the two stacks differ slightly in GEMM reduction order, router weight multiplication placement, or sparse-attention block-selection precision, it is tempting to assume rounding errors have random sign and cancel out on average.

Not on sampled tokens. Whenever we measure the gap between recomputed and rollout log-probabilities **on tokens drawn from** $p_{\mathrm{roll}}$, its expectation is always non-positive. Applying $\log u \le u - 1$ (with equality iff $u = 1$) to $u = p_{\mathrm{recomp}}(y)/p_{\mathrm{roll}}(y)$ and using $\textstyle\sum_y p(y) = 1$ gives:

$$\begin{aligned} \mathbb{E}_{y\sim p_{\mathrm{roll}}}\!\big[\log p_{\mathrm{recomp}}(y) - \log p_{\mathrm{roll}}(y)\big] &= \sum_{y=1}^{V} p_{\mathrm{roll}}(y)\,\log\frac{p_{\mathrm{recomp}}(y)}{p_{\mathrm{roll}}(y)} \\[4pt] &\le \sum_{y=1}^{V} p_{\mathrm{roll}}(y)\!\left(\frac{p_{\mathrm{recomp}}(y)}{p_{\mathrm{roll}}(y)} - 1\right) \\[4pt] &= \sum_{y=1}^{V} p_{\mathrm{recomp}}(y) - \sum_{y=1}^{V} p_{\mathrm{roll}}(y) = 0 \end{aligned}$$

The left-hand side is simply $-D_{\mathrm{KL}}(p_{\mathrm{roll}}\parallel p_{\mathrm{recomp}})$. A second-order perturbation view gives the same result directly: write $\log p_{\mathrm{recomp}}(y) = \log p_{\mathrm{roll}}(y) + \delta(y)$; since $\textstyle\sum_y p_{\mathrm{roll}}(y)e^{\delta(y)} = 1$, expanding $\textstyle e^{\delta} \approx 1 + \delta + \frac{1}{2}\delta^2$ yields:

$$\mathbb{E}_{y\sim p_{\mathrm{roll}}}\!\big[\delta(y)\big] \approx -\frac{1}{2}\,\mathbb{E}_{y\sim p_{\mathrm{roll}}}\!\big[\delta(y)^2\big] \le 0$$

So under identical-weight self-comparison, whenever the two operator stacks do not produce bitwise-identical distributions ($p_{\mathrm{recomp}} \neq p_{\mathrm{roll}}$), even bidirectional per-token perturbations yield a strictly negative expected gap once evaluated on tokens sampled from $p_{\mathrm{roll}}$, creating a one-way negative bias that larger batch sizes cannot average away.

Identical-weight experiments show that this negative gap is only around $-0.01$ on well-constrained multi-turn tasks, but on contexts tens of thousands of tokens long or distributions heavily sharpened by long-horizon RL, tiny quantization rounding differences that flip intermediate top-k expert routing or sparse-attention block selection can amplify that negative gap severalfold. In live MOPD, where expert and student weights differ, the operator error no longer has a guaranteed sign, yet these numerical discrepancies still enter both the expert–student log-probability gap and trainer importance-sampling ratios. That is why batch invariance and train–inference operator alignment must be established before entering ultra-low-precision training: **stable MOPD relies on a dependable underlying infrastructure stack**.

### RL Training in FP4 Precision

#### End-to-End QAT Configuration

To match production serving precision and maximize hardware throughput, M4 enables **Quantization-Aware Training (QAT)** starting from the 1M-context mid-training stage and keeps the same quantization scheme through SFT, Expert RL, MOPD, and online serving. Across M4’s 2.74T total parameters (66B active per token, with 1 shared expert and 384 routed experts per MoE layer), routed-expert linear layers, accounting for over **98%** of all parameters, use **FP4**.

Attention projections, the initial dense MLP layers, shared-expert linears, and Q/K/V in the MiniMax Sparse Attention 2 (MSA2) main branch all use **FP8**. Queries and keys in the MSA2 Indexer are quantized to **FP4** and dequantized back to BF16 for block-selection scoring, while linear backward passes run BF16 GEMMs on dequantized forward tensors to stay consistent with the quantized forward pass.

#### Tiny Updates Swallowed by the Quantization Grid

When we first moved RL training to FP4, several domains showed the same early-training lag: over the first ~20 steps, benchmark gains trailed high-precision baselines while entropy and perplexity barely budged. Diffing checkpoints layer by layer (filtering out $\pm 0$ sign flips and boundary-bit jitter caused by small shifts in each expert matrix’s shared global\_scale) pointed straight to FP4’s coarse quantization grid.

Aside from the sign bit, FP4 (E2M1) has 8 non-negative discrete levels (0 plus 7 positive magnitudes), with a typical grid spacing around $10^{-3}$ on our model weights. On-policy RL and MOPD use much smaller learning rates than SFT, so a single optimizer step updates FP32 master weights by only about $10^{-5}$.

If training cold-starts from already quantized low-precision weights, every parameter begins directly on a discrete grid point with zero quantization residual. Even though FP32 master weights accumulate updates normally at each step, under fixed scales most routed-expert weights do not accumulate enough displacement over the first few dozen steps to cross the adjacent rounding boundary. At every rollout weight sync, those small updates round right back to their original grid values, leaving mainly the BF16 lm\_head and FP32 routers to propagate early updates until routed experts finally cross rounding boundaries in bulk.

This mechanism is also worth keeping in mind when evaluations or rewards plateau partway through low-precision RL: a stall does not necessarily point to the algorithm, data, or reward design, as small per-step updates can leave many weights accumulating displacement before crossing quantization boundaries. From this perspective, providing sufficient step and compute budgets for **RL scaling** is especially important in low-precision training. To mitigate the cold-start rounding dead zone, domains enable two improvements based on empirical gains:

- **Initialize from high-precision SFT master weights.** Retaining the quantization residuals left between adjacent representable grid points at the end of SFT avoids starting every parameter with zero residual on a discrete grid point.
- **Use stochastic rounding during weight sync.** Syncing master weights to rollout-side FP4 probabilistically, in proportion to each weight’s distance between adjacent grid points, lets sub-grid updates propagate without bias in expectation and restores early convergence speed.

### AdamW ε and Unsampled-Token Residual Drift

#### From Sparse Token Forgetting to On-Policy Residual Amplification

In M4’s optimizer setup, **Muon** updates 2D weight matrices in the language backbone, while **AdamW** updates the remaining parameters, including embeddings, RMSNorm layers, and the output lm\_head (shaped $V \times H$, vocabulary size by hidden dimension).

We first ran into lm\_head’s unusual fragility during post-training in an earlier [investigation into sparse token forgetting](https://www.minimax.io/blog/sparse-token-forgetting): users noticed that an older checkpoint could answer detailed trivia about the singer Ma Jiaqi (马嘉祺), such as his group and debut date, yet stubbornly failed to output his given name “Jiaqi” (嘉祺), a single merged rare token in our vocabulary, while occasionally leaking stray foreign-script fragments into Japanese dialogue.

Comparing weights before and after SFT showed that input embeddings (embed\_tokens) had barely moved, since an input row only gets a gradient when its token actually appears in the prompt. The damage was entirely in the output lm\_head: because softmax normalizes over the full vocabulary at every generation step, rare tokens learned during pretraining (infrequent names, web boilerplate, and multilingual tail tokens that almost never appear in post-training data) still took small perturbations on every SFT step, drifting far enough to crowd out nearby rare tokens and blur cross-lingual boundaries.

In on-policy RL and MOPD, direct supervision at each generated position hits only the single sampled token, while all remaining vocabulary rows receive softmax normalization residuals. Paired with AdamW’s adaptive denominator, this mechanism noticeably amplifies drift on rare tokens. Let $h_t$ denote the hidden state at position $t$, $y_t$ the sampled token, and $A_t$ the advantage. Omitting importance weights and normalization factors, the gradient of the token-position policy loss $-A_t\log\pi_\theta(y_t\mid x,y_{<t})$ with respect to row $w_k$ of lm\_head splits into two cases:

$$g_{t,k} = \begin{cases} -A_t\big(1 - \pi_\theta(y_t\mid x,y_{<t})\big)h_t, & k = y_t \\[6pt] +A_t\,\pi_\theta(k\mid x,y_{<t})\,h_t, & k \neq y_t \end{cases}$$

Across a ~200K vocabulary, at each position only the sampled token ($k = y_t$) receives the direct first-row signal. Low-frequency **rare tokens** ($\pi_\theta(k\mid x,y_{<t}) \ll 1$) rarely receive the direct term in finite batches, yet repeatedly receive the second-row softmax residual scaled by $\pi_\theta(k\mid x,y_{<t})$ across generated positions. Aggregated across positions and steps, because $A_t$ correlates with $h_t$ (whether through context-dependent advantages in OPD or asymmetric $h_t$ distributions across positive and negative rollouts in outcome-reward RL), these residuals do not cancel out completely and can accumulate persistently along certain coordinate directions.

Under plain SGD, the factor $\pi_\theta(k\mid x,y_{<t})$ on rare tokens is tiny, so those residuals would barely move the weights. What turns weak persistent residuals into substantial parameter drift is AdamW’s coordinate-wise update rule (omitting decoupled weight decay):

$$\Delta w_k = -\eta\,\frac{\hat{m}_k}{\sqrt{\hat{v}_k} + \varepsilon}$$

On rarely sampled vocabulary rows, the running first moment $\hat{m}_k$ and RMS second moment $\sqrt{\hat{v}_k}$ are both minuscule: across lm\_head, over 90% of coordinates have $\sqrt{\hat{v}_k} < 3\times 10^{-7}$, and on rare-token rows the median drops to roughly $10^{-12}$.

Under a pretraining-style $\varepsilon = 10^{-15} \ll \sqrt{\hat{v}_k}$, $\varepsilon$ provides virtually no damping and update magnitudes become insensitive to overall gradient scale: coordinates with alternating signs still take tiny steps, but wherever residuals accumulate in a consistent direction, $\hat{m}_k / \sqrt{\hat{v}_k}$ normalizes minuscule gradient magnitudes directly upward. Consequently, raw gradients separated by many orders of magnitude (for example, $10^{-12}$ aligned residuals versus $10^{-3}$ gradients on frequent tokens) can produce adaptive updates of comparable scale. Over hundreds of steps, context-irrelevant rare tokens accumulate substantial parameter drift and have their logits elevated, triggering multilingual gibberish and repetition loops once sampled by chance.

#### 5,000-Row Rollback and Raising ε

An early MOPD run on an **internal 400B model** with $\varepsilon = 10^{-15}$ produced a checkpoint with frequent repetition loops and OOD regressions. Leaving the entire backbone untouched (every attention layer, MoE expert, embedding, and RMSNorm parameter unchanged), we reset only the **5,000 rows** of lm\_head with the largest L2 displacement from initialization (2.5% of the ~200K vocabulary, and **under 0.01% of total parameters**) back to their initial values. Reverting those 5,000 rare-token rows alone reduced repetition-loop rates on general office and tool-use evaluations from **33.0%** to **1.2%** and largely restored OOD benchmark performance. Applying the same 5,000-row reset to RL checkpoints that developed loops under small $\varepsilon$ likewise eliminated nearly all looping.

Returning to the update rule itself, when $\sqrt{\hat{v}_k} \ll \varepsilon$, AdamW naturally reduces to $-\eta\hat{m}_k/\varepsilon$, so weak residuals take tiny steps proportional to their true gradient magnitude while active parameters retain normal adaptive updates. Raising $\varepsilon$ into the range above unsampled residual noise and below informative task gradients ($10^{-7}$ to $10^{-6}$ in M4 production) uses AdamW’s denominator damping to suppress unsampled-row drift in lm\_head while curbing weak-residual updates across embeddings and RMSNorm layers. In a controlled code-RL replay changing only adam\_eps (from $10^{-15}$ to $10^{-6}$–$10^{-5}$), parameter drift driven by weak signals on AdamW parameters fell by **over 98%**, cross-domain repetition loops dropped to zero, and several OOD benchmarks showed clear positive transfer.

This dynamic may also explain a pattern we noticed in production logs (shared here as an empirical observation rather than a controlled causal test): keeping negative penalties on looping rollouts often lets occasional loops that emerge during RL die out within a few dozen steps, whereas masking or dropping looping trajectories outright can leave loops coming back at evaluation time. Through the lens of the piecewise gradient above, indirect softmax residuals quietly push rare-token rows upward across normal rollouts, and only when a drifted token actually erupts into a loop does it trigger the strong direct $k = y_t$ term. A negative advantage on that rollout drives the offending row sharply back down, whereas filtering bad trajectories out strips away that corrective push.

Still, negative group-relative advantages can only push back individual tokens after they surface. Penalizing loops is a useful guardrail, while the real fix is setting $\varepsilon$ properly in the optimizer, backed by clean pretraining and SFT data so the base model starts on solid footing.

### Muon Momentum and Early Overshoot in MOPD

Turning from AdamW on 1D parameters and vocabulary rows to **Muon** on 2D backbone matrices, Muon normalizes each Nesterov-adjusted 2D momentum matrix and drives its nonzero singular values toward 1 via Newton–Schulz iterations. Because the overall matrix update norm per step stays roughly fixed regardless of raw gradient scale, isolated low-frequency coordinates are never amplified to full step size, and update quality depends primarily on the directional signal-to-noise ratio across the momentum matrix.

In offline pretraining and SFT, Muon’s default momentum $\beta = 0.95$ works reliably. Carried directly into multi-domain MOPD, however, $\beta = 0.95$ is prone to early overshoot over the first 20–30 steps: the mean log-probability gap drops sharply at startup, recovers slowly, and plateaus near $-0.060$. Decomposing the stochastic gradient received by a backbone matrix at step $s$ into three terms clarifies the two underlying causes:

$$g_s = \mu_s^{\mathrm{signal}} + \mu_s^{\mathrm{bias}} + \xi_s$$

where $\mu_s^{\mathrm{signal}}$ is the shifting learning signal as the student updates, $\mu_s^{\mathrm{bias}}$ captures weak persistent operator or systems bias, and $\xi_s$ is zero-mean sampling noise:

- **Bias amplification and temporal autocorrelation in weak-signal directions.** Many backbone matrices carry little domain-specific signal during post-training. High momentum ($0.95$) suppresses sampling noise $\xi_s$ so aggressively that weak systematic bias $\mu_s^{\mathrm{bias}}$ stands out under fixed-norm orthogonalization, while stronger temporal correlation between consecutive updates reduces step-to-step cancellation and increases cumulative random-walk displacement.
- **Semi-asynchronous staleness compounded by weak on-policy restoring signals.** Combined with a few steps of semi-asynchronous weight lag, excessive momentum inertia easily overshoots during rapid early policy shifts. Unlike offline SFT on fixed data, which provides a direct restoring gradient, OPD trajectories are sampled by the student itself: once update overshoot pushes the student into low-quality generation states, frozen experts only score those newly visited states and lack a corrective signal to pull the policy back toward a healthy distribution.

Dropping Muon momentum to $\beta = 0.80$ weakens step-to-step correlation, largely eliminates early overshoot, and lifts the steady-state mean log-probability gap to $-0.048$. Across the 64 MoE router layers, where post-training gradients are dominated by noise, 100-step cumulative displacement also drops to $0.464\times$ its $\beta = 0.95$ level.

Pushing $\beta$ down further to $0.50$ produces a steady-state plateau nearly indistinguishable from $0.80$, because Muon applies **Nesterov lookahead** before orthogonalization. Given standard momentum $m_s = \beta m_{s-1} + (1-\beta)g_s$, the matrix $u_s$ fed into Newton–Schulz is:

$$u_s = (1-\beta)g_s + \beta m_s = (1-\beta^2)g_s + \beta^2 m_{s-1}$$

The current gradient $g_s$ therefore receives linear weight $1-\beta^2$ rather than $1-\beta$. At $\beta = 0.80$, the current step already carries $36\%$ of the linear weight, and under uncorrelated, equal-variance step noise at steady state, it contributes **74%** of the variance of pre-orthogonalization $u_s$. Effective historical memory is already short, consistent with the nearly identical steady-state plateaus observed for $\beta = 0.50$ and $0.80$ in our runs.

![Mean expert-student log-probability gap convergence during MOPD under different Muon momentum coefficients](https://file.cdn.minimax.io/public/m4-rl-mopd/06-mopd-muon-momentum-1797401802006.png?x-oss-process=image/format,webp)

Mean expert–student log-probability gap convergence during MOPD under different Muon momentum coefficients (β = 0.95, 0.80, 0.50).

## Closing Thoughts

Viewed alongside our previous post on the Forge systems architecture, our clearest takeaway from M4’s post-training cycle is how heavily **large-scale RL and OPD research depends on a reliable underlying infrastructure stack**. Without strict train–inference operator alignment, high-throughput asynchronous scheduling, and fault-tolerant execution, it is difficult even to separate real algorithmic effects from systems artifacts, and what looks like a flawed objective or noisy data often traces back to numerical bias or long-tail rollout noise underneath.

Once that foundation is trustworthy, **the algorithms that hold up best at scale are remarkably simple**. From CISPO in single-domain RL to uncentered, unnormalized sampled-token OPD, the core equations running in M4 production fit in a few lines. We tried plenty of more elaborate modifications along the way, yet inside a ~3T-parameter, FP4, hundred-thousand-token self-sampling loop, clever add-ons rarely produced durable gains and often introduced new distribution shifts or hyperparameter coupling. **Clean supervision signals and a stable training recipe are what ultimately set the ceiling of large-scale on-policy training.**

Looking ahead from M4, several open problems merit deeper exploration: resolving competing behavioral preferences when consolidating dozens of domain experts so the student achieves compositional generalization beyond any single specialist, moving past explicit effort tiers so the model allocates thinking and interaction budgets adaptively by task difficulty, and continuing to push the boundary of agent RL scaling across longer-horizon real-world environments, with no sign of capability saturation in our current training cycle.

If this kind of tightly coupled algorithms-and-systems work excites you, and you want to push the frontier of large-scale agent RL, on-policy distillation, and low-precision training, we would love to have you join us.
