---
title: "How Gemini 4 is helping scientists accelerate their research"
source: https://blog.google/innovation-and-ai/models-and-research/google-deepmind/gemini-4-accelerating-science/
site: deepmind
date: 2026-12-15
authors: Google DeepMind Science team
crawled: 2026-12-22
---

Scientific progress has long depended on tools researchers have at hand. Our goal is simple: empower scientists through Gemini models in Google Antigravity, our AI agent platform, to tackle the world’s most important scientific challenges and benefit humanity.

The first researchers to leverage agentic workflows came from computational fields, where coding agents write analysis scripts and run simulations. Today, researchers across domains like biology, chemistry, and materials science are also partnering with agents to accelerate discoveries.

We’re sharing new case studies of scientists using Gemini models in [Antigravity](https://antigravity.google/use-cases/science/) spanning quantum computing, open-source simulation software, and protein structure prediction, engineering, and design, plus how researchers around the world — including more than 10,000 in our free-of-charge access pilot — are putting these tools to use.

Scientific trust depends on verifiable evidence, and agentic AI does not change that. We’ve worked alongside domain experts and open-source maintainers, and grounded results in formal proofs, merged upstream code, benchmarks, and crucially, validation at the wet-lab bench.

## Answering a decades-old question in quantum physics

Conventional hard drives protect data passively: Trillions of neighboring atoms lock together magnetically so files stay intact for years without power. Quantum bits (qubits) are far more fragile, which is why today's quantum computers are designed around active error correction.

Since the 1990s, physicists have proved that passive quantum memory is mathematically possible in four dimensions, but not in the three-dimensional space in which we live. Earlier this year, researchers designed a 3D model that resists thermal noise — the random jostling of heat — below a critical temperature. But to be physically real, a passive memory must also survive small imperfections. Working with Gemini in Antigravity, Stanford physicist and visiting Google DeepMind researcher Professor Patrick Hayden established that an explicit family of 3D local quantum models that withstand both, and formally verified the proof in Lean 4. This result, shared as a [preprint](https://arxiv.org/pdf/2611.21749) ahead of peer review, showed for the first time that [passive 3D quantum memory](https://github.com/pmhayden/passive-quantum-memory) is mathematically possible.

## Improving AlphaFold predictions for protein structure

[AlphaFold](https://deepmind.google/science/alphafold/) transformed 3D protein structure prediction, yet many cases remain difficult to predict accurately. The hardest cases are often rare or fast-evolving proteins with few known evolutionary relatives, or large assemblies built from many proteins joined together.

[CASP17](https://predictioncenter.org/casp17/index.cgi) is the 2026 edition of the protein structure prediction competition. Before results and ground-truth structures were released at the end of November, we ran an autonomous swarm of Gemini agents on challenging CASP17 targets. AlphaFold models require evolutionarily related sequences as an input, and Gemini took a custom approach to generate these for each target. For example, it mined unannotated datasets for distant evolutionary relatives, filtered out unrelated sequences, and used evolutionary reasoning to pair co-evolving sequences from neighboring genes in the same genome.

Across 15 CASP17 targets with newly released experimental structures, Gemini lifted average 3D accuracy (TM-score) when using AlphaFold 3 from 0.66 to 0.84, doubling the number of targets with near-experimental predictions (TM-score ≥ 0.90) from 5 to 10. Separately, on a 17-subunit ring that baseline AlphaFold 3 left distorted and open, Gemini orchestrated AlphaFold 3 to fold a high-confidence 4-subunit segment and used its geometry to assemble a closed, clash-free ring that has much higher prediction confidence.

This agentic workflow is suitable for specific, challenging cases, and we are sharing more details so that researchers can reproduce and expand on it.

[Read the full report](https://antigravity.google/blog/gemini-extends-protein-structure-prediction/).

H2423 — Epidemic C. difficile R20291 Surface Coat

## Engineering enzymes — from industrial reactions to Rubisco

Enzymes are proteins that act as molecular catalysts, enabling the chemical processes essential for life. They are also widely used in industrial settings, for example in the manufacture of medicines and food production. Designing or improving enzymes remains one of biology's toughest tests. The most abundant enzyme on Earth is Rubisco, the enzyme in plants that turns carbon dioxide in the air into nearly all biomass on Earth. Because Rubisco evolved in an ancient atmosphere with almost no oxygen, it struggles in today's oxygen-rich air, working slowly and confusing oxygen and carbon dioxide, which limits the amount of food that crops can produce.

We worked with Gemini models in Antigravity to design and experimentally test more than 800 enzymes across three increasingly complex reactions. We tried a diverse range of approaches: asking Gemini to suggest localized edits for existing enzymes using biochemical reasoning, having it use protein sequence-based tools for larger-scale changes, or providing generative protein design models to make entirely new proteins.

- **Testing on a standard esterase reaction:** Starting with an existing enzyme, Gemini generated 30 designs with targeted edits; all stayed active, and the best increased in speed by 1.6x. Taking bigger leaps, Gemini generated working enzymes more than 90 mutations away from any natural relative, both on its own and paired with protein language models (pLMs). Finally, given previous data, Gemini learned better filtering metrics to produce the fastest known fully de novo (built-from-scratch) serine esterase.
- **Breaking down the toxic plastic additive** [**DEHP**](https://en.wikipedia.org/wiki/Bis(2-ethylhexyl)_phthalate)**:** Across engineered variants of DEHP degrading enzymes with multiple mutations, Gemini kept 92% active (increasing soluble protein yield by up to 2.6x, with potential contributions from codon optimization). When provided with confusing data, Gemini identified refinements to wet-lab protocols and cut measurement noise six-fold.
- **First steps on bacterial Rubisco:** We designed modified versions of the Rubisco from the bacterium *R. rubrum* — these are less efficient than those found in plants, but are simpler to work with in the lab. Overall, roughly a third of ~300 designs converted carbon dioxide faster than the natural enzyme (up to 1.37x faster), while initial measurements suggest specificity is maintained. These are early steps on a bacterial Rubisco rather than the much more complex plant versions — a crop-yield breakthrough will require significant further research across multiple fields.

[Read the full report](https://antigravity.google/blog/exploring-enzyme-sequence-structure-space-with-gemini/).

Navigating enzyme sequence–structure space with Gemini. A, Three enzyme design approaches: climbing nearby peaks via local edits (green), leaping across sequence space with a protein language model (orange), generating de novo folds (blue). B, Partnering with Gemini across all three approaches. C, We worked on three target enzymes of increasing size and complexity: a model esterase (25 kDa), a toxic-pollutant-degrading DEHP esterase (34 kDa), and bacterial Rubisco (103 kDa). Colored dots indicate approaches used for each target.

![Diagram labeled A, B, and C illustrating protein design using Gemini 4 across different levels of complexity. Panel A displays a 3D landscape of sequence-structure space versus desired property. Panel B compares three methods—local edits (localised sequence changes), protein language models (global sequence changes), and de novo folds (de novo sequence)—showing their structural representations. Panel C lists three examples of increasing complexity: Model esterase, DEHP esterase, and Bacterial Rubisco.](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-4-accelerating-science-bl.width-1200.format-webp.webp)

## Speeding up open-source scientific simulations

Working alongside maintainers, we used Gemini models in Antigravity to speed up 9 of the 10 most-cited open-source simulation engines. This software is the quiet, shared foundation of modern computational science, used for everything from testing new drugs and materials to modeling weather, climate, and water systems. Cited in over 37,000 papers a year, simulators like these use an estimated tens of billions of supercomputer CPU core-hours annually. Yet most of them are maintained over decades by small teams of scientists on top of their own research, leaving little time to tune them for speed.

To make our contributions easy for those teams to adopt, we packaged every speedup as a compact patch built to pass full regression suites and merge upstream. So far, 63 pull requests have been merged across eight package families ([CP2K](https://github.com/cp2k/cp2k), [xTB](https://github.com/grimme-lab/xtb)/[tblite](https://github.com/tblite/tblite), [APBS](https://github.com/Electrostatics/apbs)/[PDB2PQR](https://github.com/Electrostatics/pdb2pqr), [AutoDock Vina](https://github.com/forlilab/AutoDock-Vina), [LAMMPS](https://github.com/lammps/lammps), [GROMACS](https://gitlab.com/gromacs/gromacs), [SWAT+](https://github.com/swat-model/swatplus), and [CESM®](https://github.com/ESCOMP/CESM)), with more (including patches for [WRF®](https://github.com/wrf-model/WRF/)) in review. Across representative workflows, runs take up to 54% less time on average, and individual cases take up to 96% less time. If all this work is merged and adopted, we estimate it would add the equivalent of a mid-sized national supercomputer running full-time — billions of CPU core-hours of extra research capacity every year.

Faster tools do not just save compute; they expand what questions a lab can ask. With standard xTB workflows taking 44% less time on average, turning a two-week conformer search into roughly a week, labs can search larger chemical libraries, step up to higher-accuracy methods, or generate bigger datasets for training ML models.

We've also provided scientific open-source maintainers with access to Gemini in Antigravity so they can tackle larger engineering projects directly — from parallelizing global watershed simulations in [SWAT+](https://github.com/swat-model/swatplus) to doubling the speed of energy-grid calculations in [RASPA3](https://github.com/iRASPA/RASPA3).

[Read the full report](https://antigravity.google/blog/accelerating-simulation-engines-with-gemini/).

![A horizontal bar chart titled "Time saved across open-source simulation software" shows the average and maximum percentage of time saved across nine software packages.](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-4-accelerating-science-bl.width-1200.format-webp_hksBbW7.webp)

## How scientists are using Gemini in Antigravity today

In October, alongside the launch of Gemini 4, we opened a pilot offering complimentary access to the latest Gemini models at the highest usage tier in Antigravity. Demand has reached around 50,000 applications, and we have now onboarded over 10,000 academic and nonprofit researchers across more than 100 countries and regions and more than 1,800 institutions, from early-career scientists to principal investigators across theory, computation, clinical studies, and the wet lab.

Researchers are already putting Gemini in Antigravity to work:

We’re exploring ways to expand availability. To join the waitlist for free-of-charge access, [apply here](https://forms.gle/WvmBbPvRbpKG1BPn9).

## Looking ahead: science in the agentic age

We are energized by what researchers are already doing with Gemini models and Antigravity. These results, and the growing number of scientists bringing AI agents into their labs, signal a new era of discovery.

How we build these tools matters as much as what they can do, so we have three priorities. First, empowering scientists. Our mission is to equip researchers with better instruments, removing routine friction and raising the ceiling on how much science each researcher can do, so they can pursue more — and more ambitious — questions. Second, designing for trust. Tools built for science must hold up to scientific skepticism — showing their work, producing reviewable code and verifiable proofs, and grounding claims in evidence. Third, building responsibly with the community. No single institution can or should own the next era of scientific progress. Bringing Gemini models in Antigravity to more researchers goes hand in hand with strong safeguards, clear provenance, and responsible data stewardship.

This is an exciting moment for science, but also a time of transition that raises key questions about how research is done, verified, and shared. Many of us building these models and tools are scientists ourselves, and we know getting this right takes humility, rigor, and close collaboration. We are committed to navigating this shift thoughtfully with the global research community, toward discoveries that deepen our understanding of the world and improve people's lives.

Explore scientific workflows in [Google Antigravity](https://antigravity.google/use-cases/science).
