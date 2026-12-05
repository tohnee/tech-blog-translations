---
title: "CellGemma：预测细胞反应，助力加速癌症研究"
title_en: "CellGemma: Predicting cell responses to help accelerate cancer research"
source: https://blog.google/innovation-and-ai/models-and-research/google-deepmind/cellgemma/
site: deepmind
date: 2026-12-01
crawled: 2026-12-04
translated: 2026-12-04
---

# CellGemma：预测细胞反应，助力加速癌症研究

今天，我们推出 [CellGemma](https://storage.googleapis.com/deepmind-media/gemma/cellgemma-report.pdf)——Google DeepMind 的下一代开放基础模型，用于预测细胞对候选疗法的反应。通过建模人体细胞对药物的反应，CellGemma 帮助研究者在虚拟环境中筛选数千种药物与基因靶点，并优先选择最有前景的治疗策略。

我们与学术伙伴合作，已在实验室中检验了 CellGemma 的预测。这项工作发现了能让此前耐药的肿瘤细胞对人类 CAR T 免疫疗法变得敏感的候选药物。

## 挑战：预测细胞如何适应

一种药物在细胞内很少只做一件事。击中单一靶点可能触发跨越许多相连通路的连锁反应，而反应还取决于背景，例如特定的细胞类型。

由于这种复杂性，人们往往没有可靠的方法来决定该试哪些药物、该优先哪些基因靶点。研究者常常依赖直觉，直接在实验台上测试作用于自己熟悉基因的药物。这种物理试错过程缓慢且昂贵，意味着可能的治疗策略中只有极小一部分被测试过。

## 我们的方法：一个轻量模型适配所有实验室环境

CellGemma 的设计就是为了改变这种概率。它基于 [Gemma 4 E4B](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/) 架构构建，不需要昂贵的云计算集群来承担重负载。相反，CellGemma 的小体量意味着世界各地的生物科学家都能在一台现代工作站 GPU 上直接运行大规模虚拟筛选——快速、私密且负担得起。

CellGemma 在超过 5.64 亿个细胞状态上训练，可预测细胞对四大类生物干预的反应：

- 化学药物（小分子药物）
- 免疫信号蛋白（细胞因子）
- CRISPR 基因扰动
- 真实世界治疗（来自患者肿瘤数据集）

它甚至能同时对多种基因变化的组合建模，预测它们如何相互作用，帮助研究者探索多个基因如何协同、以及癌症如何找到备用通路在治疗中存活。

CellGemma 如何跨背景与治疗预测细胞反应。

从一个细胞的基线状态（无论来自患者肿瘤、免疫细胞还是实验室细胞系）以及给定的药物、免疫信号或基因变化出发，CellGemma 预测该特定细胞相对于典型平均反应有何不同。这分离出了由治疗驱动的真实基因活性变化。

## 内部机制：CellGemma 如何捕捉生物信号

CellGemma 的体积只有我们[去年那个 27B 模型](https://blog.google/innovation-and-ai/products/google-gemma-ai-cancer-therapy-discovery/)的六分之一，却比简单统计平均多捕捉了近 50% 的真实生物信号——这是现有模型一直难以超越的门槛。为此，我们在模型处理细胞与治疗的方式上做了三个关键设计选择：

1. **内建的全基因词表：** 标准语言模型会把不熟悉的基因名拆成更小的片段（token）。我们为 CellGemma 提供了近 20,000 个专用 token，使每个人类基因都作为一个完整单位处理。这保留了基因的身份并压缩了数据，让 CellGemma 能在记忆中持有丰富得多的生物序列，并把任意细胞表示为一句「细胞句子」——其活跃基因的有序序列。
2. **内建的生物背景：** 为预测对全新药物的反应，CellGemma 为每个「细胞句子」配上深层生物背景：对化学药物读取分子结构，对基因与细胞因子靶点读取局部蛋白质网络。
3. **聚焦真正的治疗特异性变化：** 标准模型浪费容量去预测成千上万个未变化的背景基因，或在不同药物间看起来相同的通用细胞应激反应。相反，CellGemma 只生成一份紧凑的清单，列出相对于预期平均反应上调或下调的基因，捕捉特定细胞如何抵抗治疗或激活备用生存通路。这使 CellGemma 成为我们研究中唯一在全部 [32 项基准评测](https://gemma.ai/models/cellgemma/model-card/#benchmark-results)（衡量模型预测基因活性变化的准确度）上都胜过群体平均的模型。

## 从预测到实验室：CellGemma 实现了什么

预测只有在真实细胞中有效才有价值。我们与学术伙伴一起，给 CellGemma 出了一道肿瘤学难题，并在实验室检验其预测：能否让抗原低表达或阴性的肿瘤细胞，对靶向同一抗原的 CAR T 细胞变得敏感？

CAR T 细胞疗法——一种通过改造免疫细胞来识别并攻击表面展示特定靶点（抗原）的癌细胞的免疫疗法——已改变血液癌症的治疗，但在其他恶性肿瘤中面临重大挑战。其中一个挑战是：如果癌细胞表面表达的抗原不够，就可能对治疗无反应。近来，人们越来越关注通过让 [CAR T](http://cell.com/cell/fulltext/S0092-8674(26)00651-3) 细胞靶向一种名为 GPNMB 的抗原来治疗多种癌症。我们用 CellGemma 在近 20,000 个人类基因的全基因组筛选和 15,000 种药物的化学筛选上运行了超过一百万次虚拟模拟，以寻找提高肿瘤细胞 GPNMB 表达的办法。

通过结合基因与化学筛选，CellGemma 优先列出了预测能提升 GPNMB 表达的候选药物。在这些预测的指导下，研究者在 GPNMB 低表达或检测不到的甲状腺癌细胞系中测试了这些药物。若干被优先选中的药物成功提高了肿瘤细胞表面的 GPNMB 蛋白表达。值得注意的是，在与人 GPNMB CAR T 细胞共培养前用这些药物预处理肿瘤细胞，能清除肿瘤细胞，而单用 CAR T 细胞则不能。这一实验室概念验证展示了 CellGemma 如何帮助支持疾病建模研究并发现新的治疗通路。

让耐药癌细胞对 CAR T 疗法敏感。48 小时活细胞荧光显微成像：甲状腺癌细胞（绿色）与人 GPNMB CAR T 细胞共培养。（左）未经药物预处理，单靠 CAR T 细胞无法清除肿瘤细胞。（右）用 CellGemma 优先选中的小分子药物预处理肿瘤细胞，提升表面 GPNMB 水平，使 CAR T 细胞得以清除癌细胞。

## 开始使用 CellGemma

我们以开放的 Apache 2.0 许可证发布 CellGemma，希望把这些工具直接交到科学界手中。无论你是学术研究者还是制药公司的计算生物学家，都可以在本地运行虚拟筛选，帮助发现应对治疗耐药的候选组合、在新细胞背景中探索已知化合物，并为实验台优先选择最有前景的靶点——在肿瘤学及更广领域：

- **阅读完整科学预印本：**《[Predicting Transcriptional Responses to Diverse Perturbations with CellGemma](https://storage.googleapis.com/deepmind-media/gemma/cellgemma-report.pdf)》
- **试用 CellGemma：** 见 [Hugging Face](https://huggingface.co/spaces/google/cellgemma)、[Google Colab](https://gemma.ai/models/cellgemma/inference/) 和 [Google AI Studio](https://aistudio.google.com/apps/bundled/cellgemma-studio)。
- **下载模型：** 在 [Hugging Face](https://huggingface.co/google/cellgemma-e4b) 获取 CellGemma 模型权重。
- **表达合作意向：** 我们正寻求与少量研究团队合作——你可以通过[此表单](https://forms.gle/6LCpRxyXA31hSYmy5)分享提议的用例。
