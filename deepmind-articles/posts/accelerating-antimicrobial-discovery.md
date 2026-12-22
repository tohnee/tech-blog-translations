---
title: "Accelerating the search for antimicrobial peptides with Google Antigravity"
source: https://deepmind.google/blog/accelerating-antimicrobial-discovery/
site: deepmind
date: 2026-10-15
authors: Pengfei Tian, Maxwell L. Bileschi, Zoi Tsangalidou, Sukhdeep Singh, Lucy J. Colwell
crawled: 2026-12-22
---

New antibiotics are urgently needed to help with rising levels of antimicrobial resistance, but searching for new therapeutics is often a slow, labor-intensive process. With Google Antigravity, our agentic development platform, this process can now be made easier.

Google Antigravity provides an agentic science workbench that empowers biologists to discover, structurally evaluate, and prioritize promising targets quickly, compressing what used to be a fragmented search over multiple databases into a single session. It also helps researchers scan through millions of previously uncharacterized proteins in the UniProt database using ProtNLM, a model that predicts biological function from amino acid sequences.

This technical walkthrough shows how biologists used Google Antigravity to uncover a novel antimicrobial peptide candidate which has predicted activity against the pathogens involved in respiratory tract infections. The lead identified here is now undergoing wet-lab validation.

## Finding new antimicrobial peptides

Rising [antimicrobial resistance](https://www.gov.uk/government/publications/health-matters-antimicrobial-resistance/health-matters-antimicrobial-resistance) is one of the most pressing global health crises of our time and could result in an estimated 10 million annual deaths globally by 2050. To prevent this, we urgently need to discover novel therapeutics. Antimicrobial peptides (AMPs), particularly bacteriocins, offer a promising alternative to traditional antibiotics because they have naturally evolved to target fundamental vulnerabilities in competing bacteria, from cell envelopes to essential intracellular machinery, making it difficult for pathogens to develop resistance.

The exponential growth of genomic and metagenomic sequencing has populated global databases with billions of natural amino acid sequences. This pool of natural data has already produced globally used bacteriocins like Nisin, alongside recent genome-mined breakthroughs such as Darobactin, Dynobactin, and Lariocidin.

Many, however, remain locked within the unannotated "dark matter" of protein databases, with their function uncharacterized because they aren’t similar to known proteins. For example, the world's leading public resource of protein sequence and functional information, [UniProt](https://www.uniprot.org/), holds millions of sequences with unknown functionality, transferred directly from genome sequencing projects.

To bridge this gap, Google developed [ProtNLM (Protein Natural Language Model)](https://www.uniprot.org/help/ProtNLM), a deep learning model trained to directly read the underlying evolutionary “grammar” of amino acid sequences. This allows the model to predict biological function directly from raw protein sequences, enriching millions of previously unnamed UniProt entries with high-confidence functional labels.

![This diagram illustrates a bioinformatics workflow where an input protein sequence undergoes functional annotation via a seq-to-seq transformer, followed by an evidencer pipeline that adds supporting evidence (such as sequence and structural similarity) to the predicted name, function, subcellular location, and GO terms.](https://lh3.googleusercontent.com/cctih6oTmgTVb0qWHy2X0TLKnI9oZLOvQJKeiOFwwW29DCQCtketIeWf0CJQSrgwMvkxF_FpgBbgEhgBqjekmTsqmndhZ2_CzTlOeV1oNGh7LCNbog=w1440)![This diagram illustrates a bioinformatics workflow where an input protein sequence undergoes functional annotation via a seq-to-seq transformer, followed by an evidencer pipeline that adds supporting evidence (such as sequence and structural similarity) to the predicted name, function, subcellular location, and GO terms.](https://lh3.googleusercontent.com/4QUcD860AfbhWj3rwdIdnFGrrxnqXW2Q1bBxX5nyH5gf318bdSq3j-l6Su1THy8_nLDgJJ4dKrtNBnAR7gmPYVXzJrM1VSanBls6CRLXm9kCgOh27ZQ=w1440)

Overview of the ProtNLM pipeline translating raw amino acid sequences into natural-language biological annotations for unreviewed UniProtKB/TrEMBL entries. The functional annotation scope of the system covers protein names, function comments, subcellular locations, and GO terms, in addition to keywords.

## Collaborative intelligence

Scientific discovery is rarely a single step process; finding viable candidate proteins requires human intuition and iteration to incorporate new empirical evidence. Working in Antigravity, the researcher and AI agent begin by setting a focused biological goal: find and computationally validate novel AMPs in *Streptococcus pseudopneumoniae*. During an interactive, multi-turn session the researcher steers the scientific strategy, deciding which questions to ask and what evidence to collect, while the agent handles the heavy lifting of cross-database orchestration, structural analysis, and literature synthesis.

Slide 1 of 6

![A screenshot of a chat interface showing a prompt for "Gemini 3.8 Flash" asking to find specific proteins in the UniProt database.](https://lh3.googleusercontent.com/I6-x5Sp8EpQG9Kgas50ZDrM7EA54uJHfQs6GOs6CQsWJo2VpNZB0toOQKY93YkTo9VcAjoYAP9HgIF15Rp8lAQFAjlMp9V4xeYTIWPYF9jx_lP_UrA=w1440-h810-n-nu)![A screenshot of a text prompt in a dark-themed Gemini 3.8 Flash interface asking to find specific Streptococcus pseudopneumoniae proteins in the UniProt database.](https://lh3.googleusercontent.com/Co43MyE3hVgdwX-PPVCxImRA65YNMVl1SmoLhqPu3XIJTvSeSxJjhT9-7ldC6V86ciEg5HnnkjTZt4OkITDHNBfxjUqRUvQh_Gkvdn6eqZLKryZ-qQ=w1440-h810-n-nu)

**Navigating a vast search space:**

The agent queries the database and filters millions of entries down to a handful of candidates worthy of attention. Here, the agent finds a bacteriocin (Uniprot ID: [A0A0U0D591](https://www.uniprot.org/uniprotkb/A0A0U0D591/entry)) with a length of 97 amino acids from the Lactococcin 972 family.

![An interface screenshot showing a text prompt box with a request to cross-reference a candidate using BLAST against the Swiss-Prot database, with "Gemini 3.8 Flash" selected in a dropdown menu below.](https://lh3.googleusercontent.com/RgOKQUwgaGjmlY4Y7c6m2oAT8JcXe4v8unGan1LIl8mmaWeyJGWcnf9_TplOCt1ciBccTTjQVH0WpIjlI9soEbwv3lIkgqNwR7tGmyflbJ9UXWXokA=w1440-h810-n-nu)![An interface screenshot showing a text prompt box with a request to cross-reference a candidate using BLAST against the Swiss-Prot database, with "Gemini 3.8 Flash" selected in a dropdown menu below.](https://lh3.googleusercontent.com/IQxHOTXw0lHIkCXjsy7R8N71tGsIqcBf_-KJbLYSPpUGyAa27SaqxzY2zbQBKXDy6ykj2neWlgiyRXVUJb_jkY1Pd4jUqZUC9uDQGd3M_wx7tzwv0g=w1440-h810-n-nu)

**Validating the novelty of a finding:**

To verify the novelty of this discovery, the researcher guides the agent to interrogate the candidate against curated knowledge in Swiss-Prot via the EMBL-EBI NCBI-BLAST service and confirm this peptide has no meaningful sequence homolog among manually reviewed proteins.

![AI interface prompt box showing a request for Gemini 3.8 Flash to analyze AlphaFold predictions, run a Foldseek search, and align protein structures.](https://lh3.googleusercontent.com/OGV6UV_55ztijNbLEkd0v3TEPl5ej3IQIDTP8Qjl_imDJXNq9x9Z7Hzqg9h7DJ_Vz6xgmCri0YFwZV7Q2rlYUgCYp3kOQqYSrqB0SH2j4IsQ5t7NCw=w1440-h810-n-nu)![AI interface prompt box showing a request for Gemini 3.8 Flash to analyze AlphaFold predictions, run a Foldseek search, and align protein structures.](https://lh3.googleusercontent.com/1gFj2bWVy4Hk_1QHd7RQyXFOA9mg_tT4Ul625KWNrDHWvo99wC5SFYtzNWh6mfSBQ9An1YL1EMbQUtW8Qxa5wLkAxzaQwZpcjNyxnO_XvyUNzgNTdQ=w1440-h810-n-nu)

**Reasoning over 3D protein structure:**

The researcher steers the analysis towards structural evidence. The agent retrieves the candidate’s 3D model from the [AlphaFold Protein Structure Database,](https://alphafold.ebi.ac.uk/) querying it against experimentally determined structures to identify remote homologs, and superimposing the models to assess similarity. Here, the structural evidence corroborates ProtNLM’s prediction by showing the candidate's fold closely matches an experimentally determined bacteriocin. The structure viewer in Antigravity allows this structural analysis to be seamlessly performed in one place.

![A screenshot of a clean user interface prompt box containing the text: "Find the genomic neighbors around this candidate gene. Do they support the prediction that this is a true antimicrobial peptide?" with a dropdown selecting "Gemini 3.8 Flash".](https://lh3.googleusercontent.com/4D_xPyNIUjQopNvBLR8EdR7ig0xvRWGU8-cTp6zLdJrB2DhJiElM6D27pwXaOceUeabVDygGPU9ND1Z1RhqU8tVGjAKGSZ-4wxNyrLrqImJLhfC4=w1440-h810-n-nu)![A screenshot of a clean user interface prompt box containing the text: "Find the genomic neighbors around this candidate gene. Do they support the prediction that this is a true antimicrobial peptide?" with a dropdown selecting "Gemini 3.8 Flash".](https://lh3.googleusercontent.com/_iDLqwz3sRQ1KtPCAjys155V24ZUyjwKnVIwMDugiJIxeugW7mc-lm5-AKyZmKZvcSr6GYS_HiMqVfhr5san-e6Vtu6ebH2K7Bf5p5Foqgx2hfrj910=w1440-h810-n-nu)

**Reading the biological context around a gene:**

The agent looks beyond the molecule itself to its genomic neighborhood, reasoning over whether the surrounding machinery supports the AMP hypothesis. Inspecting the flanking genes, it spots a revealing pattern: our previously uncharacterized candidate sits at the upstream of a tightly coupled operon, just 6 base pairs ahead of a ABC transporter permease and its potential partner ATP-binding protein, alongside another annotated bacteriocin and an XRE transcriptional regulator. This provides strong contextual evidence that it is part of a working bacteriocin system.

![An AI chat input box featuring the prompt, "Review the literature and predict which pathogens this candidate can potentially eliminate," with a dropdown menu selected to "Gemini 3.8 Flash."](https://lh3.googleusercontent.com/STTPrLj9keupwd5iP48zF8Do2jZqbtPvP7wfz4X8xONJyhWY3y6dMnFQhkWr5McYm5dXbHI7Nqc_oSkA79uSz-8TOgC4eemOu3RPaJFm6WOtAi9fdQ=w1440-h810-n-nu)![An AI chat input box featuring the prompt, "Review the literature and predict which pathogens this candidate can potentially eliminate," with a dropdown menu selected to "Gemini 3.8 Flash."](https://lh3.googleusercontent.com/04iumxYNbMR_OBn_XarizrEVBPetULVjBQqPXKwG2L4sMcLZ3TEv8VfIQ7wcmQ8X7h1VCa6PCcS-7jpAmpvkJtpUSuS_z9kXOvs-n_Hi4hZ3K-VYWg=w1440-h810-n-nu)

**Building a mechanistic hypothesis from the literature**:

By reviewing the existing literature, the agent proposes how the molecule might act and what pathogens it might act on. In this case, existing evidence suggests a mechanism of action targeting bacterial cell division, and a predicted potency spectrum spanning several drug-resistant pathogens.

![An AI chat interface showing a prompt box with the text, "Review the literature and make a wet lab experimental plan to test this candidate," with "Gemini 3.8 Flash" selected as the model.](https://lh3.googleusercontent.com/F-q2TuFfd7iORkbVOJTxCQpWBBuWTNRjNColej_M52jQLz4rxBb22ZB8MHW-XlHFLDTHfqnzPXcAUQACrv1NZznV-fMFI9n-V7nfgp0fywUpKKP2-cM=w1440-h810-n-nu)![An AI chat interface showing a prompt box with the text, "Review the literature and make a wet lab experimental plan to test this candidate," with "Gemini 3.8 Flash" selected as the model.](https://lh3.googleusercontent.com/O32RjmYtaWtzXyZgPYO6QdLRDZcj6MDwxPbEGzQiLek5vR2BIpydb1oy0RJpqNEiy32ELwBoDGHwkRZC9ECM_qpNsEYgH2KfkVw4x8B0R1OvE6dRmw=w1440-h810-n-nu)

**Generating an experimental plan:**

Finally, the agent translates its in silico findings into an actionable bench protocol, spanning protein expression, antimicrobial susceptibility testing, target engagement, and in vitro toxicity testing, bridging the gap from computational prediction to wet-lab experiment. This step is already in motion: this candidate - along with several others discovered through the same pipeline - are now in wet-lab validation, where experimental results will provide the ultimate test of the agent's analysis.

The candidate we uncover in this walkthrough represents a biologically plausible lead backed by structural and genomic evidence but it still requires wet lab validation. What makes this meaningful is how dramatically it lowers the barrier to everyday biological workflows, turning days of fragmented database triage into a single collaborative session. While this session focused on a narrow amino acid window in *Streptococcus pseudopneumoniae*, researchers can take the conversation in any direction, such as layering in new filtering criteria, exploring different sequence lengths, or targeting other priority pathogens. By broadening the search from human commensals to environmental microbes and beyond, scientists can guide the agent across UniProt to discover novel AMP candidates at scale.

## A shared 3D canvas for interactive collaboration

A protein's 3D structure can help us understand its biological function. Examining a candidate’s predicted fold in space is key. To provide this end-to-end workflow in a single workspace, we are introducing the **Biomolecular Structure Viewer**, a 3D visualization tool embedded directly into Antigravity.

The researcher and agent work together over a shared visual state. As the agent retrieves structures from AlphaFold Database or the scientist’s own predictions, it can dynamically drive the viewer. For instance, it can highlight key functional regions to visually explain its hypotheses. Crucially, this awareness flows both ways: actions like highlighting specific residues or pinning notes directly onto a binding pocket are synchronised back to the agent. A researcher can simply mark a region of interest in 3D space and ask, for example, "How might this β-strand affect Lipid II binding?", allowing the agent to immediately reason over the exact structural context the scientist is looking at.

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![ Your browser does not support the video tag.](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

The Biomolecular Structure Viewer inside Antigravity showing the AlphaFold-predicted structure of the candidate bacteriocin, giving the researcher and agent a shared 3D canvas to inspect and annotate functional regions.

## Accelerating Scientific Discovery

Historically, uncovering insights like those in the workflow demonstrated above required fragmented and specialised software: writing custom scripts to query databases, manually exporting files to 3D modelling programs, managing disconnected genomic tools and working with multiple experts to design the wet lab assays. Because wet-lab validation remains resource-intensive, narrowing the search space to only the highest-confidence leads upfront is critical. Using Google Antigravity allows researchers to navigate the vast biological search space efficiently while leveraging accurate protein function predictions from a domain-specific model.

Google Antigravity executes this end-to-end scientific reasoning in one place. This allows scientists to spend more time evaluating high-quality hypotheses, running experiments in the lab and solving research challenges.

## Acknowledgements

We would like to acknowledge the contributions of the following team members: Maria Gabriela Cardoso, Victoria Johnston, Lexi Walker, Gena Hong, James King, Richard Green, Filip Radlinski, Artem Sobolev, Michael V. LeVine, Ruijie K. Zhang, Zachary Wu, Luca Schulz, Amy Danson, Tristan Oliver Kwan, Ryan Krueger, Oleg Kovalevskiy, Doug Fritz, Yunhan Xu, Sebastian Nowozin. Special thanks to Stephanie Lo from EMBL-EBI for her valuable feedback.

[Explore scientific workflows in Google Antigravity](https://antigravity.google/use-cases/science?utm_source=deepmind.google&utm_medium=referral&utm_campaign=gdm&utm_content=)
