---
title: "10 years of showing our work in health and AI"
source: https://blog.google/innovation-and-ai/technology/health/10-years-health-ai-research/
site: google-blog
date: 2026-12-11
authors: Dr. Michael Howell
crawled: 2026-12-22
---

When Google published a [*JAMA* paper on using deep learning to detect diabetic retinopathy](https://jamanetwork.com/journals/jama/fullarticle/2588763) — a leading cause of preventable blindness — 10 years ago, clinicians paid attention.

Instead of promising to disrupt healthcare from the outside, the team put its methods, dataset details, and limitations directly in front of medical peer reviewers. And 10 years, [more than half a million views, and 10,000 citations later](https://research.google/blog/a-decade-of-ai-eye-screenings-built-on-local-partnerships/), the choice to collect rigorous evidence and share our methodology and limitations still defines how we think about AI in health.

Earning trust in medicine requires being just as clear about where AI falls short as where it helps. That’s why, in health, we test things and share our findings. For the past 10 years, teams across Google and external clinical partners have shown our work — carefully, openly, and through peer review and openly accessible preprints (now [spanning more than 300 scientific publications](https://health.google/publications)).

## Moving from single-task tools to general-purpose medical AI

Looking back across a decade of published work, you can see a clear shift — from what was described in [*JAMA*](https://jamanetwork.com/journals/jama/article-abstract/2813874) as task-specific deep learning (doing one thing very well) to generalist research models capable of handling many tasks without retraining.

Three major research arcs stand out in our work over the decade across journals including *JAMA*, *Science*, *Nature*, and *The Lancet*:

- **Clinical perception, screening, and prediction:** After our 2016 milestone, the field exploded, both with our teams and across the industry. Our researchers had many key discoveries, partnering with clinicians to evaluate deep learning across [3D retinal scans with Moorfields Eye Hospital](https://doi.org/10.1038/s41591-018-0107-6), [low-dose CT lung cancer screening](https://doi.org/10.1038/s41591-019-0447-x), [dermatology](https://doi.org/10.1038/s41591-020-0842-3), and [breast cancer screening](https://doi.org/10.1038/s41586-019-1799-6) — work that has also been studied in [U.K. NHS screening arbitration workflows](https://doi.org/10.1038/s43018-026-01128-z). Alongside [predictive modeling on electronic health records](https://doi.org/10.1038/s41746-018-0029-1) and [acute kidney injury](https://doi.org/10.1038/s41586-019-1390-1), researchers also [uncovered biological signals](https://doi.org/10.1038/s41551-018-0195-0) clinicians couldn’t typically see on their own, helping spark the field of “oculomics” by estimating cardiovascular risk factors directly from retinal photographs.
- **Shortening the time between scientific breakthroughs:** In genomics and structural biology, foundational tools like [DeepVariant](https://doi.org/10.1038/nbt.4235), the [draft human pangenome reference](https://doi.org/10.1038/s41586-023-05896-x), and [AlphaMissense](https://doi.org/10.1126/science.adg7492) have sharpened how scientists interpret genetic variation. Meanwhile, our [AlphaFold](https://deepmind.google/science/alphafold/) work — spanning [AlphaFold 2](https://doi.org/10.1038/s41586-021-03819-2) (cited roughly 57,000 times and recognized with the 2024 Nobel Prize in Chemistry), the open [AlphaFold Database](https://doi.org/10.1093/nar/gkab1061), and [AlphaFold 3](https://doi.org/10.1038/s41586-024-07487-w) — has sped up how researchers map proteins and biomolecular interactions.
- **Generalist and multimodal clinical AI:** More recently, research expanded from single-purpose algorithms to broad clinical reasoning and collaboration, from [Med-PaLM](https://doi.org/10.1038/s41586-023-06291-2) and [Med-PaLM 2](https://doi.org/10.1038/s41591-024-03423-7) to studying radiologist-AI collaboration on chest X-ray reports ([Flamingo-CXR](https://www.nature.com/articles/s41591-024-03302-1)) and experimental [clinical dialogue research](https://www.nature.com/articles/s41586-025-08866-7) with AMIE.

## Keeping our research transparent through peer review

In medicine, the essential question is simple: Does it work?

We don’t view peer-reviewed publication just as an academic exercise. At its core, peer review is a commitment to transparency: letting the broader scientific and clinical community examine our datasets, evaluation methods, and failure modes. It makes our work better.

An algorithm scoring well on a retrospective benchmark is very different from improving care for a real patient — a translational gap our own colleagues laid out plainly in [*BMC Medicine*](https://doi.org/10.1186/s12916-019-1426-2) back in 2019. Algorithms don’t exist in a vacuum, and that’s why studying how they interact with clinicians and others matters so much. That could mean measuring how well clinicians and models catch clinically significant chest X-ray errors together, or testing how AI can support radiologists in breast cancer screening workflows. We have also published evidence from foundational research behind our everyday wearable and consumer general-wellness features within the Google Health App: the [Personal Health Coach](https://www.nature.com/articles/s41586-026-11161-8), [personal health records](https://arxiv.org/abs/2605.18937), [symptom understanding](https://arxiv.org/abs/2605.04012), and [visit preparation](https://arxiv.org/abs/2610.41437v1), and our [Health Guardian features](https://blog.google/products-and-platforms/products/google-health/pixel-watch-health-guardian/)
[1](#footnote-1)
: [blood pressure trends](https://www.nature.com/articles/s41586-026-11336-3), and [insulin resistance trends](https://www.nature.com/articles/s41586-026-10179-2).

All of us who’ve tried to take better care of our own health deserve tools grounded in real evidence, not guesswork.

## Building safe ways to test what comes next

If the past decade taught us how much rigor matters, the next decade is going to test that discipline even more.

Capabilities are advancing quickly. [Med-PaLM](https://doi.org/10.1038/s41586-023-06291-2) defined the frontier by being the first model to do a convincingly good job on medical-licensing-exam-style questions — a landmark accomplishment. But just 13 months later, that had become routine. And [AMIE defined a new research frontier](https://research.google/blog/from-diagnosis-to-treatment-advancing-amie-for-longitudinal-disease-management/?_gl=1*1e4ffgd*_ga*MTY2ODM3NTA3OC4xNzgwOTM2Njg5*_ga_163LFDWS1G*czE3OTY5MjE0ODIkbzk5JGcwJHQxNzk2OTIxNDgyJGo2MCRsMCRoMA..) by matching or surpassing primary care physicians on multiple evaluation axes in text-based multi-turn, open-ended disease management conversations with standardized patient actors, like those used in medical trainee education in Objective Structured Clinical Examinations (OSCEs). With agentic systems and new human-AI teams emerging, we only expect the pace of progress to increase.

That brings us to the defining research challenge ahead. Building an evidence base is genuinely hard. So is designing safe testing harnesses as capabilities rapidly change. That's made harder by the reality that even after decades of effort, our ability to measure clinician quality is still [far from perfect](https://www.nejm.org/doi/10.1056/NEJMp1802595).

Solving this requires a stepwise, honest approach. We have to draw clear lines between static benchmarks, simulated testing harnesses (such as blinded OSCEs with standardized patient actors), and live clinical care — and then move carefully from controlled simulations toward prospective, real-world clinical evaluations. For us, that includes collaborating with clinical partners on a [nationwide randomized study](https://research.google/blog/collaborating-on-a-nationwide-randomized-study-of-ai-in-real-world-virtual-care/) evaluating AI in real-world virtual care.

## Putting patients and clinicians first

It’s easy to lose sight of why all this methodological rigor matters. [Roughly 15.6 million](https://pubmed.ncbi.nlm.nih.gov/30195398/) people die every year from conditions that public health and medicine already know how to prevent, treat, or cure — and in the United States, wait times have led [55% of Americans](https://westhealth.gallup.com/explore/questions) to delay or avoid getting care altogether, and more than [87 million Americans](https://news.gallup.com/poll/716420/healthcare-costs-force-one-three-americans-skip-needed-care.aspx) have skipped care for themselves or a family member simply because they couldn't afford it.

Technology is never the hero of the story. Patients, families, and clinicians are. Our north star is simple: helping billions of people live healthier lives. We’re grateful to have been part of building the field’s body of evidence over the past 10 years, and we’re excited about what comes next.

For more, explore our [full library of published health research](https://health.google/publications).
