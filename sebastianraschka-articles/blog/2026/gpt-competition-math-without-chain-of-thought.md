---
title: "Anthropic Model 7 and Astra Without CoT"
date: 2026-12-11
source: https://sebastianraschka.com/blog/2026/gpt-competition-math-without-chain-of-thought.html
crawled: 2026-12-22
---

# Anthropic Model 7 and Astra Without CoT

I’ve been seeing images and hype around Anthropic’s model 7’s that shows a relatively big leap in performance without Chain of Thought (CoT) due to a recurrent looped transformer architecture. Looks impressive, and what we can conclude is that looped transformer designs definitely help.

[![Figure 1. Anthropic models without chain of thought. Model 7 reaches at least 2.9 on the synthetic reasoning index, above the trend for earlier frontier models.](https://sebastianraschka.com/images/blog/2026/gpt-competition-math-without-chain-of-thought/fig-1-anthropic-no-cot.webp)](https://sebastianraschka.com/images/blog/2026/gpt-competition-math-without-chain-of-thought/fig-1-anthropic-no-cot.png)

**Figure 1.** Model 7 scored at least 2.9 on Anthropic’s no-CoT synthetic reasoning index. Anthropic sets Claude Opus 4.6 at 0 and Claude Mythos 5.2 at 1 on this scale. [Anthropic’s December 2026 Alignment Risk Update, Figure 5.1.2.A, p. 20](https://assets.claude.com/3199356bf2d4d9dcf89f3d15d1eea9c3e40e2d40.pdf#page=20)

However, in my view, this is not a new breakthrough here. We saw the same thing for Astra many months ago (also a looped architecture).

[![Figure 2. GPT models without chain of thought. On 1,306 competition math problems, GPT-6 Astra solves 69.8% and GPT-5.6 Sol solves 36.3%.](https://sebastianraschka.com/images/blog/2026/gpt-competition-math-without-chain-of-thought/fig-2-gpt-no-cot.webp)](https://sebastianraschka.com/images/blog/2026/gpt-competition-math-without-chain-of-thought/fig-2-gpt-no-cot.png)

**Figure 2.** GPT-6 Astra and GPT-5.6 Sol scored 61.2 and 60.9 on the Artificial Analysis Intelligence Index v4.1.1. On the same 1,306 competition math problems, Astra solved 69.8% without CoT and Sol solved 36.3%. [Artificial Analysis leaderboard](https://artificialanalysis.ai/leaderboards/models), [UK AI Security Institute math results, Table 5](https://arxiv.org/html/2612.03862v1#A3.T5)

Also, it doesn’t mean that CoT is dead. This plot shows the performance of models without CoT. A looped transformer that uses CoT reasoning, in addition to the increased computation (reasoning) in latent space, can be even better.

[![Figure 3. GPT-6 Astra on OTIS Mock AIME. A hollow circle shows 38.1% without CoT on 42 questions. A solid circle shows 100% with CoT on all 45 original questions in a separate evaluation.](https://sebastianraschka.com/images/blog/2026/gpt-competition-math-without-chain-of-thought/fig-3-astra-with-and-without-cot.webp)](https://sebastianraschka.com/images/blog/2026/gpt-competition-math-without-chain-of-thought/fig-3-astra-with-and-without-cot.png)

**Figure 3.** Both Astra markers use its Artificial Analysis index score of 61.2. Without CoT, Astra solved 16 of 42 OTIS Mock AIME problems (38.1%). In a separate evaluation with CoT at max effort, it solved all 45 problems on the original exams, including those 42. [Artificial Analysis leaderboard](https://artificialanalysis.ai/leaderboards/models), [UK AI Security Institute no-CoT results](https://arxiv.org/html/2612.03862v1#A3.T5), [Epoch AI mock AIME results](https://epoch.ai/benchmarks/otis-mock-aime-2024-2025)

---

[Substack Note](https://substack.com/@rasbt/note/c-410023542)
