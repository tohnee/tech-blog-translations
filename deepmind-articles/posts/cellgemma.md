---
title: "CellGemma: Predicting cell responses to help accelerate cancer research"
source: https://blog.google/innovation-and-ai/models-and-research/google-deepmind/cellgemma/
date: 2026-12-01
crawled: 2026-12-04
---

Today, we are introducing [CellGemma,](https://storage.googleapis.com/deepmind-media/gemma/cellgemma-report.pdf) Google DeepMind's next-generation open foundation model for predicting cellular responses to candidate treatments. By modeling how human cells react to medicines, CellGemma helps researchers screen thousands of drugs and gene targets virtually and prioritize the most promising treatment strategies.

In collaboration with our academic partners, we’ve already put CellGemma's predictions to the test in the lab. This work identified candidate drugs that sensitize previously resistant tumor cells to human CAR T immunotherapy.

## The challenge: Predicting how cells adapt

A drug rarely does just one thing inside a cell. Hitting a single target can set off a chain reaction across many connected pathways, and the response also depends on context, such as the specific cell type.

Because of this complexity, there is often no reliable way to choose which drugs to try or which gene targets to prioritize. Researchers frequently have to rely on intuition, testing directly at the lab bench drugs that act on a gene they already know well. This physical trial-and-error process is slow and expensive, meaning only a tiny fraction of possible treatment strategies ever gets tested.

## Our approach: A single, lightweight model for all lab environments

CellGemma was designed to change the odds. Built on the [Gemma 4 E4B](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/) architecture, it doesn't require expensive cloud computing clusters for heavy workloads. Instead, CellGemma’s small footprint means biological scientists around the world can run large-scale virtual screens quickly, privately and affordably, directly on a single modern workstation GPU.

Trained on more than 564 million cell states, CellGemma predicts how cells react across four major types of biological interventions:

- Chemical medicines (small-molecule drugs)
- Immune signaling proteins (cytokines)
- CRISPR genetic perturbations
- Real-world treatments (from patient tumor datasets)

It can even model combinations of genetic changes simultaneously to predict how they interact, helping researchers explore how multiple genes work together and how cancer finds backup pathways to survive treatment.

How CellGemma predicts cellular responses across contexts and treatments.

Starting from a cell's baseline state (whether from a patient tumor, immune cell, or lab cell line) and a given drug, immune signal, or genetic change, CellGemma predicts how that specific cell reacts differently from the typical average response. This isolates the true, treatment-driven shifts in gene activity.

## Under the hood: How CellGemma captures biological signal

At one-sixth the size of our [27B model from last year](https://blog.google/innovation-and-ai/products/google-gemma-ai-cancer-therapy-discovery/), CellGemma captures nearly 50% more true biological signal than a simple statistical average — a bar existing models have struggled to beat. To achieve this, we made three key design choices in how the model processes cells and treatments:

1. **A built-in vocabulary of whole genes:** Standard language models split unfamiliar gene names into smaller pieces called tokens. Instead, we gave CellGemma nearly 20,000 dedicated tokens so each human gene is treated as a single whole unit. This preserves each gene's identity and compresses data, allowing CellGemma to hold much richer biological sequences in its memory and represent any cell as a "cell sentence" — an ordered sequence of its active genes.
2. **Built-in biological context:** To predict reactions to brand-new drugs, CellGemma pairs each "cell sentence" with deep biological context, reading the molecular structure for chemical drugs and local protein networks for gene and cytokine targets.
3. **Focusing on true treatment-specific changes**: Standard models waste capacity predicting thousands of unchanged background genes or generic cellular stress responses that look the same across drugs. Instead, CellGemma generates a compact list of only the genes that shift upward or downward relative to the expected average response, capturing how specific cells resist treatment or activate backup survival pathways. This makes CellGemma the only model in our study to beat the population average across all [32 benchmark evaluations](https://gemma.ai/models/cellgemma/model-card/#benchmark-results) measuring how accurately a model predicts changes in gene activity.

## From prediction to the lab: What CellGemma achieved

A prediction is only valuable if it works in real cells. Together with our academic partners, we gave CellGemma an oncology challenge and tested its predictions in the lab: could we sensitize antigen-low or negative tumor cells to CAR T cells targeting the same antigen?

CAR T cell therapy — an immunotherapy that engineers immune cells to recognize and attack cancer cells displaying a specific surface target (antigen) — has transformed blood cancer treatment, but has faced significant challenges in other malignancies. One challenge is that cancer cells may not be responsive if they don’t express enough antigen on their surfaces. Recently, there has been growing interest in targeting multiple cancers by directing [CAR T](http://cell.com/cell/fulltext/S0092-8674(26)00651-3?__cf_chl_rt_tk=g_0vVylEsmHupOFSjfmbqb6wuTYvwc3iGfiwLUnB9KQ-1795029875-1.0.1.1-rT88VIpYgO32Lbi8zR.bqWUlAsibGT3m7UofwSJdGYE) cells against an antigen called GPNMB. We used CellGemma to run over a million virtual simulations across a genome-wide screen of nearly 20,000 human genes and a chemical screen of 15,000 drugs to find a way to increase expression of GPNMB on tumor cells.

By combining the genetic and chemical screens, CellGemma prioritized candidate drugs predicted to boost GPNMB expression. Guided by these predictions, researchers tested the drugs in thyroid cancer cell lines with low or undetectable GPNMB. Several of the prioritized drugs successfully increased GPNMB protein expression on the tumor cells. Notably, pretreating the tumor cells with these drugs before co-culturing them with human GPNMB CAR T cells eliminated the tumor cells, while CAR T cells alone could not. This laboratory proof-of-concept shows how CellGemma could help support disease modeling research and identify new treatment pathways.

Sensitizing resistant cancer cells to CAR T therapy. Live-cell fluorescence microscopy over 48 hours showing thyroid cancer cells (green) co-cultured with human GPNMB CAR T cells. (Left) Without drug pretreatment, CAR T cells alone cannot clear the tumor cells. (Right) Pretreating the tumor cells with a small-molecule drug prioritized by CellGemma boosts surface GPNMB levels, enabling the CAR T cells to eliminate the cancer cells.

## Getting started with CellGemma

By releasing CellGemma under an open Apache 2.0 license, we want to put these tools directly into the hands of the scientific community. Whether you are an academic researcher or a computational biologist at a pharmaceutical company, you can run virtual screens locally to help uncover candidate combinations to tackle treatment resistance, explore known compounds in new cell contexts, and prioritize the most promising targets for the lab bench, in oncology and beyond:

- **Read the full scientific preprint:** "[Predicting Transcriptional Responses to Diverse Perturbations with CellGemma](https://storage.googleapis.com/deepmind-media/gemma/cellgemma-report.pdf)"
- **Try CellGemma:** Available on [Hugging Face](https://huggingface.co/spaces/google/cellgemma), [Google Colab](https://gemma.ai/models/cellgemma/inference/), and [Google AI Studio](https://aistudio.google.com/apps/bundled/cellgemma-studio).
- **Download the model:** Get the CellGemma model weights on [Hugging Face](https://huggingface.co/google/cellgemma-e4b).
- **Express interest in collaboration:** We are looking to partner with a select number of research teams — you can share your proposed use case via [this form](https://forms.gle/6LCpRxyXA31hSYmy5).

