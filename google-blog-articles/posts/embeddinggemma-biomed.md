---
title: "Introducing EmbeddingGemma for Biomedicine"
source: https://blog.google/innovation-and-ai/technology/health/embeddinggemma-biomed/
site: google-blog
date: 2026-12-17
authors: Pranav Palleti
crawled: 2026-12-22
---

Today, we're releasing EmbeddingGemma for Biomedicine, an open, lightweight multimodal embedding model specialized for health AI developers. It brings the compact, on-device multimodal architecture of [EmbeddingGemma 2](https://blog.google/innovation-and-ai/technology/developers-tools/embeddinggemma-2/) to biomedicine, mapping medical images, clinical text, and single-cell gene expression profiles into a shared embedding space to help developers build private, local search, classification, clustering, and agentic applications across their data. Paired with open models like [MedGemma 2](https://blog.google/innovation-and-ai/technology/health/medgemma-2/), it also enables on-premises retrieval-augmented generation (RAG) and agentic RAG workflows, grounding downstream reasoning in local multimodal data without sensitive records leaving an organization's environment.

## Connecting different kinds of medical data

Healthcare generates vast amounts of multimodal data. It ranges from whole-organ imaging like chest X-rays and mammograms down to microscopic pathology slides and single-cell gene expression profiles, along with corresponding clinical notes, laboratory data, and imaging reports.

General-purpose embedding models are trained mostly on web text and everyday photos, so they often don't capture important aspects of medical imaging or clinical notes, including medical terminology and clinical abbreviations. At the same time, strict privacy requirements mean sensitive patient data often needs to stay inside a hospital firewall or on a local device, creating a need for private, on-premises alternatives alongside cloud-hosted models.

EmbeddingGemma for Biomedicine was trained on a wide variety of modalities to support downstream tasks including search, retrieval, classification, clustering, and RAG.

## A lightweight model to adapt for every clinical environment

We designed EmbeddingGemma for Biomedicine so developers can connect across these private data stores, with the model running on local workstations, hospital servers, or completely offline, as well as in the cloud. Built on the Gemma 4 architecture, it maps medical images, clinical text, and single-cell profiles into a shared embedding space, so developers can keep patient data inside their own infrastructure while running search and retrieval.

- **Modular by design:** Load only the encoders your workload needs: 270 million parameters for text only, or 440 million for text and images, all projecting into the same 768-dimensional space. Both come packaged in a 740-million-parameter unified checkpoint that retains EmbeddingGemma 2's 300-million-parameter audio encoder for tooling compatibility.
- **Long context window:** An 8,192-token context window is large enough to embed a complete radiology report, a multi-resource FHIR patient summary, a full clinical guideline section, or a four-view screening mammogram in a single pass, preserving native aspect ratios across variable resolutions.
- **Built for local and private deployments:** With roughly 550 MB of model weight memory for text only and 880 MB for text and images, and compressed on-device versions starting under 200 MB [via LiteRT-LM](https://ai.google.dev/edge/litert-lm), the model is compact enough to embed, index, and search inside a hospital network, workstation, or smartphone without sending patient data to external servers.

## Capturing useful clinical and biomedical information

Across radiology, dermatology, ophthalmology, histopathology, clinical notes, and transcriptomics, EmbeddingGemma for Biomedicine outperforms baselines on 32 of 33 primary biomedical benchmarks in the model card, surpassing MedSigLIP (nearly twice its active image-and-text size) on 26 of 27 imaging and clinical text tasks, and leading across all six single-cell linear-probe benchmarks over specialized single-cell models like scFoundation and Geneformer.

Using [Matryoshka Representation Learning](https://huggingface.co/blog/matryoshka), developers can also truncate embeddings from 768 down to 512 or 256 dimensions, cutting vector index storage by up to 3x with minimal quality loss.

Find full evaluation metrics and protocols in the [EmbeddingGemma for Biomedicine model card](https://developers.google.com/health-ai-developer-foundations/embeddinggemma-biomed/model-card).

![EmbeddingGemma for biomedicine evaluation metrics and protocols.](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/EmbeddingGemma_BioMed_Blog-Table.width-1200.format-webp.webp)

## Unlocking information retrieval across the world

A retrieval model is only as valuable as the clinical workflows it supports. When paired with MedGemma 2, EmbeddingGemma for Biomedicine acts as a verifiable retrieval layer. Every retrieved chart entry, guideline, or prior study stays traceable to its source document.

Across all 10 clinical and multimodal RAG benchmarks in the model card, retrieving with EmbeddingGemma for Biomedicine improved MedGemma 2 26B A4B over no retrieval. On our synthetic longitudinal health-record question-answering benchmark, MedGemma 2 reached 95.0% accuracy using only the top five records retrieved by EmbeddingGemma for Biomedicine, approaching the 97.4% upper bound achieved when providing all relevant records directly. It also boosted performance across medical imaging tasks, including ophthalmology and dermatology.

Ecosystem developers, like [Crane AI Labs](https://health.trawlsearch.com/) in Uganda, are building with EmbeddingGemma for Biomedicine to power offline, on-device retrieval, helping frontline health workers search national clinical guidelines, referral notes, and clinical imagery without an internet connection.

## See it in action

Illustrative chest X-ray classification demo built with EmbeddingGemma for Biomedicine, matching images to text prompts with real-time threshold tuning.

To see how local search, retrieval, and classification work in practice, you can explore four interactive demos:

- [**CXR Classification**](https://huggingface.co/spaces/google/embeddinggemma-biomed-cxr-classification)**:** Explore an illustrative demo that matches chest X-rays to clinical text prompts or trains a lightweight classifier in the browser on EmbeddingGemma for Biomedicine embeddings.
- [**Similar Case Search**](https://huggingface.co/spaces/google/embeddinggemma-biomed-similar-case-search)**:** Search across chest X-ray, four-view mammography, and multi-photo dermatology archives using image or clinical text embeddings. Surface and compare visually and clinically similar cases side by side.
- [**Clinical Guideline Search**](https://huggingface.co/spaces/google/embeddinggemma-biomed-clinical-guideline-search)**:** Explore semantic passage retrieval across hundreds of open-access clinical practice guidelines using preset clinical questions, with matched passages highlighted inside each guideline's full text.
- [**Digital Pathology**](https://huggingface.co/spaces/google/embeddinggemma-biomed-path-demo)**:** Explore outlier tissue detection and train a lightweight patch classifier in the browser on a whole-slide histopathology image using EmbeddingGemma for Biomedicine embeddings.

*Note:* Demonstrations are for illustrative purposes only and do not represent finished or approved products.

## Ready to build?

- **Download the model:** Available today on [Hugging Face](https://huggingface.co/google/embeddinggemma-biomed), [the Gemini platform](https://console.cloud.google.com/agent-platform/publishers/google/model-garden/embeddinggemma-biomed), and [Kaggle](https://www.kaggle.com/models/google/embeddinggemma-biomed) under the [HAI-DEF Terms of Use](https://developers.google.com/health-ai-developer-foundations/terms), with on-device models available via [LiteRT Community on Hugging Face](https://huggingface.co/litert-community/embeddinggemma-biomed-740m-litert-lm/).
- **Use your favorite development tools:** Supported out of the box across Hugging Face Transformers, Sentence Transformers, [LiteRT-LM](https://ai.google.dev/edge/litert-lm), vLLM, SGLang, MLX, [llama.cpp](https://huggingface.co/ggml-org/embeddinggemma-biomed-GGUF), and [Ollama](https://ollama.com/library/embeddinggemma-biomed).
- **Read the docs and quickstarts:** Visit the [HAI-DEF developer site](https://developers.google.com/health-ai-developer-foundations/embeddinggemma-biomed) for the model card, documentation, code samples, and [quickstart and fine-tuning notebooks](https://github.com/Google-Health/embeddinggemma-biomed/tree/main/notebooks).
- **Try it offline on your phone:** Explore the illustrative Biosafety Docs RAG demo pairing EmbeddingGemma for Biomedicine with MedGemma 2 E4B in Google AI Edge Gallery on [Android](https://play.google.com/store/apps/details?id=com.google.ai.edge.gallery) and [iOS](https://apps.apple.com/us/app/google-ai-edge-gallery/id6749645337).
