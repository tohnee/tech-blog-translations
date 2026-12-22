---
title: "Partnering with scientists and clinicians to advance cancer research"
source: https://blog.google/innovation-and-ai/technology/health/ai-cancer-research-partnerships/
site: google-blog
date: 2026-12-09
authors: Michael Howell
crawled: 2026-12-22
---

More than 20 million people receive a cancer diagnosis every year, across hundreds of different conditions. I worked clinically for most of my career in major cancer centers, getting to see truly stunning advances go from being ideas in a lab to everyday practice. And, like nearly everyone, my own family has had its fights with cancer — some successful, and some (like my mother, who died from gastric cancer in 2019), not. What is clear from whatever side of the stethoscope you’re on is that treating cancer is a holistic journey that requires attention to biology, science, and individual needs. Scientific and technological advances have driven substantial changes in how we treat cancer patients today, though the need for continued progress remains.

Over the past decade, Google has worked alongside the global biomedical community to conduct research resulting in dozens of peer-reviewed studies spanning breast, colorectal, lung, prostate, skin, and gastrointestinal cancers as well as studies enabling biology research relevant for understanding and tackling cancer. We’ve also seen more than 13 million downloads across health-related model repositories.

During Cancer Screen Week, we’re expanding our efforts with a [new Google DeepMind postdoctoral fellowship with Cancer Research UK](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/cancer-research-uk-fellowship), hosted at the Cancer Research UK Scotland Institute, to bring critical research information together, transforming it into clear, actionable insights, helping researchers spot hidden patterns, test new hypotheses, and accelerate earlier detection and more targeted treatments.

Across labs, imaging centers, and clinics, these partnerships and AI tools are helping researchers and clinicians tackle three questions that have challenged oncology for decades: How do we get a more complete view of cancer’s hidden mutations? How can we detect warning signs as early as possible? And when a tumor becomes resistant to treatment, what will work next?

## How do we get a more complete view of cancer’s hidden mutations?

![DNA strand](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/Google_DNA-Strand.width-1200.format-webp.webp)

Understanding biology starts with reading DNA accurately. Building on Google’s decade-long work in genomics, researchers are tackling some of oncology’s hardest blind spots. As tumors develop, grow, and adapt, they may acquire tumor-specific (somatic) mutations, some of which may hide inside hard-to-read areas of the genome, where standard tools have historically missed them. Models like Google Research’s [DeepSomatic](https://research.google/blog/using-ai-to-identify-genetic-variants-in-tumors-with-deepsomatic/) identify cancer-related mutations in a tumor’s genetic sequence to help pinpoint what’s driving the cancer. Closing these sequencing blind spots is especially urgent for aggressive, hard-to-treat cancers.

Pancreatic cancer is a prime example of a challenging disease, where [global mortality](https://pmc.ncbi.nlm.nih.gov/articles/PMC13343830/) (491,000 deaths annually) nearly matches incidence (531,000 cases annually). With the National Institute of Standards and Technology and the Genome in a Bottle Consortium, Google researchers applied [DeepSomatic](https://research.google/blog/using-ai-to-identify-genetic-variants-in-tumors-with-deepsomatic/) to help build the first [near-complete pancreatic cancer genome benchmark (HG008)](https://www.biorxiv.org/content/10.64898/2026.05.01.722316v3). This open benchmark resolves more than 8,000 previously inaccessible somatic mutations, including complex variations in repetitive regions and sequences missing entirely from standard reference genomes. HG008 demonstrates the ability to reveal a more complete picture of somatic alterations, in turn enabling researchers to investigate novel therapeutic targets and uncover the full spectrum of mutations that drive aggressive cancers.

## How can we detect warning signs as early as possible?

![Mammogram screening](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/Mammogram_Screening_3.width-1200.format-webp.webp)

Uncovering what’s happening inside tumor DNA is only part of the picture — another challenge is spotting those clues early enough to act, before disease progresses. Catching cancer early depends on making established screening programs more effective and sustainable. In a study published this year in [*Nature Cancer*](https://www.nature.com/articles/s43018-026-01127-0) with Imperial College London and the National Health Service (NHS), Google Research teams evaluated our experimental research AI system for mammography. The system [identified 25% of interval cancers](https://blog.google/innovation-and-ai/technology/health/google-ai-breast-cancer-detection/) previously missed by conventional methods with non-inferior specificity, while a [second study](https://www.nature.com/articles/s43018-026-01128-z) of 50,000 women found AI-assisted workflows could cut radiologist screening workloads by an estimated 40% by serving as an effective second reader.

## When a tumor becomes resistant to treatment, what will work next?

![A scientist in his office](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/Google_Scientist_Office_jRrXLxb.width-1200.format-webp.webp)

Cancers can be evasive as they can recur or become resistant despite today’s best treatments. Understanding the evolution of cancer is critically important in creating more effective treatment and diagnostic strategies. AI tools now are helping scientists and clinicians untangle some of these underlying biological complexities.

Researchers at Denmark’s Biotech Research and Innovation Centre and IRB Barcelona paired their [DiffInvex framework](https://github.com/AISKhalil/diffinvex) with Google DeepMind’s open [AlphaMissense](https://deepmind.google/blog/a-catalogue-of-genetic-mutations-to-help-pinpoint-the-cause-of-diseases/) catalog to analyze genetic changes across thousands of tumor genomes. DiffInvex estimates a background mutation rate along with regions enriched for mutations, helping researchers [identify candidate drivers of drug resistance](https://www.nature.com/articles/s41467-025-59397-8). The researchers used AlphaMissense to investigate their findings, focusing on genes with pathogenic mutations after chemotherapy.

In another approach to treatment resistance, we worked with academic partners using [CellGemma](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/cellgemma/) to virtually screen and prioritize candidate drugs predicted to boost a target surface protein on resistant tumor cells. In laboratory testing, pretreating tumor cells with these drugs sensitized them so CAR T cell therapy directed at the target surface protein could more effectively eliminate them.

While both studies represent early-stage research, they show how AI can help bench scientists prioritize which wet-lab experiments to run and uncover new treatment pathways to investigate.

## Moving cancer research forward, step by step

Looking across academic and national labs, healthcare startups, and research institutes globally, we can see that tackling cancer’s hardest questions rarely comes down to a single leap. It comes from turning complex biology into clearer signals, catching subtle warning signs sooner, and eventually giving researchers and clinicians better ways to tailor care. As more teams test, adapt, and build on this foundation, those incremental gains can add up to faster discovery to ultimately help improve health outcomes globally.

To explore this work further, you can see our scientific publications in health and AI over the past decade at [health.google/publications](https://health.google/publications). You can also read more about our broader health and science work at [ai.google/societal-impact](https://ai.google/societal-impact), and access open developer models like [MedGemma 2](https://blog.google/innovation-and-ai/technology/health/medgemma-2/) as part of the [Health AI Developer Foundations](https://developers.google.com/health-ai-developer-foundations). Together across the global biomedical ecosystem, Googlers in DeepMind, Research, Cloud, and Health are committed to advancing rigorous, reproducible research and building open tools that help scientists accelerate progress in cancer research.
