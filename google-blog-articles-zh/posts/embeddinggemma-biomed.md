---
title: "推出 EmbeddingGemma for Biomedicine"
title_en: "Introducing EmbeddingGemma for Biomedicine"
source: https://blog.google/innovation-and-ai/technology/health/embeddinggemma-biomed/
site: google-blog
date: 2026-12-17
authors: Pranav Palleti
crawled: 2026-12-22
translated: 2026-12-22
---

# 推出 EmbeddingGemma for Biomedicine

> 原文：[Introducing EmbeddingGemma for Biomedicine](https://blog.google/innovation-and-ai/technology/health/embeddinggemma-biomed/) · Google

今天，我们发布 EmbeddingGemma for Biomedicine——一个专为健康 AI 开发者打造的开放、轻量级多模态嵌入模型。它把 [EmbeddingGemma 2](https://blog.google/innovation-and-ai/technology/developers-tools/embeddinggemma-2/) 紧凑的端侧多模态架构带入生物医学领域，将医学影像、临床文本和单细胞基因表达谱映射到一个共享嵌入（向量）空间，帮助开发者基于自己的数据构建私有的本地搜索、分类、聚类和智能体应用。与 [MedGemma 2](https://blog.google/innovation-and-ai/technology/health/medgemma-2/) 等开放模型配合使用，它还能支持本地部署的检索增强生成（RAG）和智能体 RAG 工作流，让下游推理立足于本地多模态数据，而敏感记录不会离开机构的环境。

## 连接不同类型的医疗数据

医疗行业会产生海量的多模态数据：大到胸部 X 光、乳腺 X 光这类全器官影像，小到显微镜下的病理切片和单细胞基因表达谱，还有相应的临床笔记、检验数据和影像报告。

通用嵌入模型的训练数据以网络文本和日常照片为主，往往无法捕捉医学影像或临床笔记中的重要细节，包括医学术语和临床缩写。与此同时，严格的隐私要求意味着敏感的患者数据常常必须留在医院防火墙之内或本地设备上，这就催生了与云端托管模型并存的私有本地化方案的需求。

EmbeddingGemma for Biomedicine 在多种模态上训练而成，可支持搜索、检索、分类、聚类和 RAG 等下游任务。

## 适配各种临床环境的轻量级模型

我们在设计 EmbeddingGemma for Biomedicine 时，让开发者能够跨这些私有数据存储进行连接：模型可以运行在本地工作站、医院服务器乃至完全离线的环境中，也可以在云端运行。它基于 Gemma 4 架构构建，将医学影像、临床文本和单细胞谱映射到共享嵌入空间，开发者因此可以在自己的基础设施内保存患者数据，同时执行搜索和检索。

- **模块化设计：** 只加载工作负载所需的编码器：仅文本为 2.7 亿参数，文本加图像为 4.4 亿参数，全部投影到同一个 768 维空间。两者都打包在一个 7.4 亿参数的统一检查点中，并保留了 EmbeddingGemma 2 的 3 亿参数音频编码器，以保证工具链兼容。
- **长上下文窗口：** 8192 个 token 的上下文窗口足以一次性嵌入一份完整的放射科报告、一份多资源 FHIR 患者摘要、一整节临床指南，或一次四视角筛查乳腺 X 光检查，并在不同分辨率下保持原始宽高比。
- **为本地和私有部署而生：** 纯文本版模型权重内存约 550 MB，文本加图像版约 880 MB，而通过 [LiteRT-LM](https://ai.google.dev/edge/litert-lm) 压缩后的端侧版本最小不到 200 MB——模型足够紧凑，可以在医院网络、工作站或智能手机内部完成嵌入、索引和搜索，无需将患者数据发送到外部服务器。

## 捕捉有用的临床与生物医学信息

在放射学、皮肤科、眼科、组织病理学、临床笔记和转录组学等方向上，EmbeddingGemma for Biomedicine 在模型卡所列 33 个主要生物医学基准中的 32 个上优于基线，在 27 个影像与临床文本任务中的 26 个上超过 MedSigLIP（其有效的图文规模接近本模型的两倍），并在全部 6 个单细胞线性探针基准上领先 scFoundation 和 Geneformer 等专用单细胞模型。

借助 [Matryoshka Representation Learning](https://huggingface.co/blog/matryoshka)（套娃表示学习），开发者还可以把嵌入从 768 维截断到 512 或 256 维，在质量损失极小的前提下，最多可将向量索引存储缩减至原来的三分之一。

完整评估指标和协议请见 [EmbeddingGemma for Biomedicine 模型卡](https://developers.google.com/health-ai-developer-foundations/embeddinggemma-biomed/model-card)。

![EmbeddingGemma for Biomedicine 评估指标与协议。](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/EmbeddingGemma_BioMed_Blog-Table.width-1200.format-webp.webp)

## 让信息检索惠及全球

检索模型的价值取决于它所支撑的临床工作流。与 MedGemma 2 配对时，EmbeddingGemma for Biomedicine 充当一个可验证的检索层：每一条被检索到的病历条目、指南或既往研究，都可以追溯至其源文档。

在模型卡全部 10 个临床与多模态 RAG 基准上，使用 EmbeddingGemma for Biomedicine 检索都让 MedGemma 2 26B A4B 的表现优于不做检索的情形。在我们合成的纵向健康记录问答基准上，MedGemma 2 仅使用 EmbeddingGemma for Biomedicine 检索出的前五条记录就达到了 95.0% 的准确率，接近直接提供全部相关记录时 97.4% 的上限。它还提升了包括眼科和皮肤科在内的医学影像任务的表现。

生态中的开发者，比如乌干达的 [Crane AI Labs](https://health.trawlsearch.com/)，正在基于 EmbeddingGemma for Biomedicine 构建离线端侧检索能力，帮助一线医务工作者在没有网络连接的情况下检索国家临床指南、转诊记录和临床影像。

## 实际效果演示

使用 EmbeddingGemma for Biomedicine 构建的演示性胸部 X 光分类示例：将图像与文本提示相匹配，并支持实时阈值调整。

想了解本地搜索、检索和分类在实践中如何运作，可以体验四个交互式演示：

- [**CXR 分类**](https://huggingface.co/spaces/google/embeddinggemma-biomed-cxr-classification)**：**体验一个演示性示例：将胸部 X 光与临床文本提示匹配，或在浏览器中基于 EmbeddingGemma for Biomedicine 嵌入训练一个轻量级分类器。
- [**相似病例检索**](https://huggingface.co/spaces/google/embeddinggemma-biomed-similar-case-search)**：**使用图像或临床文本嵌入，在胸部 X 光、四视角乳腺 X 光和多图皮肤科档案中检索，并排呈现和比较视觉与临床上相似的病例。
- [**临床指南检索**](https://huggingface.co/spaces/google/embeddinggemma-biomed-clinical-guideline-search)**：**使用预设的临床问题，在数百份开放获取的临床实践指南中进行语义段落检索，命中的段落会在每份指南全文中高亮显示。
- [**数字病理**](https://huggingface.co/spaces/google/embeddinggemma-biomed-path-demo)**：**在全切片组织病理图像上探索离群组织检测，并在浏览器中基于 EmbeddingGemma for Biomedicine 嵌入训练一个轻量级图像块分类器。

*注：*演示仅作说明用途，不代表成品或已获批准的产品。

## 准备好开始构建了吗？

- **下载模型：** 今天即可在 [Hugging Face](https://huggingface.co/google/embeddinggemma-biomed)、[Gemini 平台](https://console.cloud.google.com/agent-platform/publishers/google/model-garden/embeddinggemma-biomed)和 [Kaggle](https://www.kaggle.com/models/google/embeddinggemma-biomed) 下载，遵循 [HAI-DEF 使用条款](https://developers.google.com/health-ai-developer-foundations/terms)；端侧模型可通过 [Hugging Face 上的 LiteRT Community](https://huggingface.co/litert-community/embeddinggemma-biomed-740m-litert-lm/) 获取。
- **使用你喜欢的开发工具：** 开箱即用地支持 Hugging Face Transformers、Sentence Transformers、[LiteRT-LM](https://ai.google.dev/edge/litert-lm)、vLLM、SGLang、MLX、[llama.cpp](https://huggingface.co/ggml-org/embeddinggemma-biomed-GGUF) 和 [Ollama](https://ollama.com/library/embeddinggemma-biomed)。
- **阅读文档和快速上手：** 访问 [HAI-DEF 开发者网站](https://developers.google.com/health-ai-developer-foundations/embeddinggemma-biomed)获取模型卡、文档、代码示例以及[快速上手与微调 notebook](https://github.com/Google-Health/embeddinggemma-biomed/tree/main/notebooks)。
- **在手机上离线体验：** 在 Google AI Edge Gallery 中探索演示性的 Biosafety Docs RAG 示例（EmbeddingGemma for Biomedicine 与 MedGemma 2 E4B 配对），支持 [Android](https://play.google.com/store/apps/details?id=com.google.ai.edge.gallery) 和 [iOS](https://apps.apple.com/us/app/google-ai-edge-gallery/id6749645337)。
