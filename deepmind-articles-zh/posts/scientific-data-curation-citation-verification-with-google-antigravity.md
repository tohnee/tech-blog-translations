---
title: "用 Google Antigravity 实现准确的科学数据整编与引文核验"
title_en: "Accurate scientific data curation and citation verification with Google Antigravity"
source: https://deepmind.google/blog/scientific-data-curation-citation-verification-with-google-antigravity/
site: deepmind
date: 2026-12-01
crawled: 2026-12-21
translated: 2026-12-21
---

# 用 Google Antigravity 实现准确的科学数据整编与引文核验

> 原文：[Accurate scientific data curation and citation verification with Google Antigravity](https://deepmind.google/blog/scientific-data-curation-citation-verification-with-google-antigravity/) · Google DeepMind

为了帮助研究者少花时间翻查文档、多花时间推进科学发现，我们在 [Antigravity](https://antigravity.google/use-cases/science)——我们的智能体科学工作台——中推出了新的**科学文献**（Scientific Literature）定制组件。

科学文献是人类知识与发现的累积记录。在设计湿实验室测定、训练新的机器学习模型或检验临床假设之前，研究者都会求助于文献，用现有的同行评审证据来检验新想法。

然而随着每年发表的论文数以百万计，处理文献已成为一项耗时的工作，可能成为科学发现过程中的主要瓶颈。关键的测量数据可能埋在正文、图表和补充表格里。对照原始来源核验每一条参考文献和每一个论断十分枯燥。即使只是获取完整论文以提取测量数据、核验论断，在大规模进行时也可能缓慢而脆弱。

我们的两个新文献定制组件现已随科学文献插件提供——这是一套用于处理论文和预印本的技能与可视化工具。新定制组件围绕严格的来源出处和可追溯性构建，旨在通过加强人与智能体的协作来支持科学家：

- **数据整编器（Dataset Curator）：**从 PDF、图表和补充材料中提取并整合定量与定性数据。它把数周的手工表格整编压缩为数小时，同时把提取出的数据点直接关联到其在论文中的来源，便于追溯出处。
- **引文检查器（Citation Checker）：**通过对照权威数据库核验参考文献条目，并检查被引工作的文本是否在逻辑上支持每一处文内论断，来审计科学论文。它帮助作者、审稿人和读者发现可能属于幻觉的参考文献和无据可依的归属。

为了支持上述两者以及 Antigravity 上其他基于文献的工作流程，我们还在通过 Paper Finder 技能提升智能体从各开放存储库中获取开放获取 PDF、XML、图表和补充材料的能力。这一程序化的级联检索能够稳定、高效地取回科学家所需的上下文，同时遵守速率限制。

#### 宝贵的数据散落困于正文、图表和补充材料之中

训练和评估机器学习模型、开展荟萃分析以及更新生物数据库，都需要来自数百项研究的结构化数据。然而，从病毒中和滴度到作物营养剖面，关键测量数据散落在正文、图表、PDF 表格和多工作表的 Excel 补充材料中，且往往使用不一致的单位和术语。人工整编需要数百个专家小时，而开箱即用的大语言模型和临时脚本会在开放式提示下默默做出有关数据模式的假设，只读完摘要就停下，不去获取补充文件（如 .xlsx 或 .cif 压缩包）或次级工作表，并且在 PDF 表格跨页时丢行。

借助 Antigravity 中最新的模型和定制组件，用 Gemini 进行数据整编比以往任何时候都更准确、更可扩展、更值得信赖。

#### 工作流程：带出处核验的并行提取

为了说明这在实践中如何运作，设想研究者正在利用已发表的实地研究，分析各类人工林中的碳汇模式。

![一个界面文本框，显示关于在林学文献中查找地上部分碳含量的搜索提示，带有“Carbon”筛选标签和麦克风图标。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/lybUNq6fKRwskTfb/Antigravity__prompt_figure_01__light.svg)![一个深色界面提示框，内容为：“从林学文献中查找单树种人工林地上部分碳含量的已发表实地测量数据。”其下方是一个“Carbon”下拉标签和麦克风图标。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/9YDUXhv9zYb5aG_8/Antigravity__prompt_figure_01__dark.svg)

**（智能体所做的事情）：**首先，科学家与智能体共同设计并完善目标 JSON 模式，就需提取的确切测量项、单位、实验条件和本体映射达成一致。编排器获取全文和补充材料，可以是网上的开放获取资源，也可以由用户上传。随后，并行的子智能体被分派到各批论文上。每个子智能体既提取规范化后的数值，也提取其逐字原文、页码以及表格/图或电子表格单元格坐标，以供出处核验。

#### 在整编数据集查看器中自动核验

整编数据集查看器（Curated Dataset Viewer）把这种协作集中到一个交互式工作区：随着数据行陆续流入，科学家可以检查整编中的数据集，追踪整编的实时阶段，并查看所用论文的更多细节——然后通过对话加以完善，或导出为 CSV 或 Excel（.xlsx）。

在验证提取数据的质量时，出处核验是智能体与科学家协作的核心。内置的核验机制以确定性的方式检查每个整编条目是否与其被指定的来源文本或图表相符。用户在查看器中点击任意单元格，即可直接跳转到其在源论文中被高亮的边界框，从而精确确认并理解数据周围的上下文。

![一个 AI 智能体界面正从研究 PDF 中把林学数据提取到结构化数据表中，旁边高亮显示的源文档展示了出处核验。](https://lh3.googleusercontent.com/wYzM5bncpu889G1LPuXv9syJWst6EgUUVzRzBnsn0KZh-nc6xY4o3MvOsAC9xacoVWpjHLCxyORCElVXjbDVbVi0uq8uZmdgM9PuWUydxCspphvSsA=w1440)

在整编数据集查看器中点击任意已提取的单元格，会打开源论文中的确切页面，并用边界框圈出相应数据。

#### 性能指标

为了在不借助大语言模型自动评分器的情况下严格评估智能体系统重现专家整编数据集的能力，我们在来自自然科学、物理学和社会科学的 **12 个人工整编基准（1,036 篇论文）**上，对各种模型和智能体框架（harness）做了基准测试。每个基准都以程序化方式，在定量和类别的真实值字段上计算精确率、召回率和 F1——例如酶动力学常数、晶体尺寸、系外行星质量和经济弹性。

![AGY_literature_figure-02_light](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/xiHZNBzXHFCH7Q7m/AGY_literature_figure-02_light.svg)![比较各 AI 模型准确率（F1，配备技能后）的柱状图。Gemini 4 Carbon 和 Claude Fable 5.2 以 0.65 领先，而 Gemini 3.5 Flash 最低，为 0.12。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/zlfjC9Za5o4mMBZf/AGY_literature_figure-02_dark.svg)

在横跨自然科学、物理学和社会科学的 12 个专家整编科学基准（1,036 篇论文）上的多论文批量整编准确率（平均 F1）（详见[白皮书](https://www.google.com/url?q=https://storage.googleapis.com/deepmind-media/papers/google_deepmind_science_accurate_scientific_dataset_curation_with_gemini.pdf&sa=D&source=docs&ust=1796048670018896&usg=AOvVaw1ZGZQmmoK8ej3XDS5AVoYr)）。

![题为“批量成本”的阶梯图，比较 Gemini、GPT 和 Claude 等各 AI 模型的准确率（F1，配备技能后）与每篇论文的 API 成本（美元，对数刻度）。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/ZwHI-10usOCxBr82/AGY_literature_figure-03_light.svg)![题为“批量成本”的阶梯折线图，比较 Gemini、GPT-6.2 Astra 和 Claude Fable 5.2 等 AI 模型的准确率（F1 分数）与每篇论文的 API 成本（对数刻度）。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/fKGo_8rEBHDnvyRr/AGY_literature_figure-03_dark.svg)

在 Google Antigravity 上，Gemini 4 Carbon 以平均每篇论文约 1.05 美元的成本取得了很高的总体准确率（F1 0.65），而 Neon 以其中一小部分的成本取得了几乎同样好的表现（F1 0.63，每篇论文约 0.38 美元）。API 成本采用截至 2026 年 12 月 1 日的标准公开标价（含提示缓存和思考 token，不含 Google Antigravity、Claude Code 或 OpenAI Codex 的框架费用——详见[白皮书](https://www.google.com/url?q=https://storage.googleapis.com/deepmind-media/papers/google_deepmind_science_accurate_scientific_dataset_curation_with_gemini.pdf&sa=D&source=docs&ust=1796048670018896&usg=AOvVaw1ZGZQmmoK8ej3XDS5AVoYr)）。

我们看到，在最新的 **Gemini 4 模型**上，多论文整编准确率有了大幅提升。**Carbon 的准确率最高（F1 0.65，每篇论文约 1.05 美元），而 Neon 则以经济的成本提供了出色的表现（F1 0.63，每篇论文约 0.38 美元）**。这两个模型都能更透彻地解析全文和补充材料，同时过滤非目标记录，并解决了早期模型经常遗漏 .cif 或 .xlsx 文件的问题。

从定性角度看，我们在真实的科学工作流程中也看到了很好的结果。

第 1 张，共 5 张

> “2021 年，我们发布了 RefPlantNLR，一个收录 481 个经过实验验证的植物免疫受体的数据库，当时用手工整理花了整整一年。借助数据整编器，我在不到一周的时间里新增了 410 个受体，而且是见缝插针地在出差和会议之间完成的：其中 254 个来自五年来的新论文，156 个来自专利申请。这是一次 85% 的扩充，使总数达到 891 个，并把覆盖范围扩展到此前未曾收录的植物目。它为我们理解和改造植物免疫提供了一个丰富得多的资源。”
>
> — **Sophien Kamoun**，教授，塞恩斯伯里实验室（The Sainsbury Laboratory）

> “我们一直在用数据整编器扩充现有的 FoodSeq 参考数据库（3,688 条记录 / 3,618 个物种），补充同行评审文献和机构来源中有据可查的人类食用食物。很快它就能毫无问题地扫描上千篇论文——从 **354** 个来源中提取了 **18,574** 条记录，新增 **7,663** 个物种，使我们合并后的数据库达到 **22,262** 条经核验的记录，覆盖 **11,281** 个不同的生物物种。我很喜欢整编数据集查看器这个工具！它让核验数据库条目、检查每个条目的出处变得非常容易。”
>
> — **Sarah Brown** 博士，博士后助理，杜克大学 Edible Atlas 项目

> “我只需描述我想要什么，比如哪篇论文、哪张图和哪些字段，就能拿回一个结构化的数据集。对于班巴拉花生这样的作物——它的数据散落在各篇论文和旧项目报告里——这正是我们所需要的那种帮助。”
>
> — **Sean Mayes**，教授，诺丁汉大学

> “我们目前正在构建 SharkipediaBenchmark，这是一个自动化的双读者科学文献提取基准，评估前沿模型从约 250 篇同行评审 PDF 中提取结构化鲨鱼和鳐鱼生活史参数（年龄、生长、成熟和繁殖）的能力。在我们对 26 篇开发论文的试点评估中（打算一旦提取流程稳定可靠，最终纳入全部 1 万篇论文的语料），Gemini 4 Argon 在主要性状记录上取得了 0.944 的召回率。”
>
> — **Nick Dulvy**，教授，西蒙弗雷泽大学

> “整编稳健、开放的传染病数据集是理解生物学过程的基石，也为设计治疗干预手段打开了可能。Antigravity 确实大大加速了这项工作。”
>
> — **Bernardo Gutierrez**，博士后助理，牛津大学

关于我们完整的方法论、基准测试套件和比较基因组学案例研究，请阅读我们的[白皮书](https://storage.googleapis.com/deepmind-media/papers/google_deepmind_science_accurate_scientific_dataset_curation_with_gemini.pdf)。

#### 发现引文错误与无据论断

科学的可信度依赖于准确的引文。然而，随着发表量的增长和生成式 AI 进入写作流程，作者、同行评审人和读者面临两类日益加剧的风险：参考文献幻觉（不存在或不匹配的文献）和无据的论断归属（引用了一篇真实存在的论文，但它并不在逻辑上支持所陈述的论断）。人工交叉核对几十条参考文献，并在被引 PDF 中搜寻支持性段落，可能要花上好几个小时。

借助 Antigravity 中的引文检查器技能，我们可以把这几个小时的审查可靠地压缩为几分钟。

#### 工作流程：针对存在性与蕴含关系的两级审计

假设一位作者或审稿人想在投稿或发表阶段，审计一份包含 60 条参考文献和 100 多处文内论断的论文手稿。

![一个输入框，显示文本“Check claims and references in paper_submission.pdf”，旁边是“Carbon”下拉菜单。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/tytvYtW5rluRdBPk/Antigravity__prompt_figure_03__light.svg)![一个深色主题的界面提示框，显示文本“Check claims and references in paper_submission.pdf”，带有“Carbon”下拉菜单和麦克风图标。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/VKus1uGk2ntI7RE-/Antigravity__prompt_figure_03__dark.svg)

智能体使用底层的引文检查器技能提取每一条参考文献条目和每一处文内论断，并进行两级审计：

1. **参考文献存在性检查：**将每条参考文献与 CrossRef、OpenAlex 和常规网络搜索中最相近的匹配结果进行比对，标记出可能需要修正的不一致之处。
2. **论断蕴含检查：**获取匹配到的参考文献的开放获取全文，检验被引论文是否支持归于其名下的论断。

#### 在引文检查查看器中交互式审计

引文检查查看器（Citation Check Viewer）让用户在一个交互式查看器中可视化参考文献存在性检查和论断归属检查的结果，并以原始 PDF 的上下文为基础。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![ 你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

引文检查查看器在手稿 PDF 上高亮显示论断和参考文献，并呈现逐字证据来支持其分类。

**参考文献存在性：**这项检查的目的是提醒用户注意有问题的参考文献（*严重不一致*），或在期刊、版本等属性上存在细微出入的文献（*轻微不一致*）。用户可以按类别筛选参考文献，并调查发现的任何不一致。如果用户发现自己的原稿中确实存在出入，可以直接采用格式正确的参考文献。

**论断蕴含：**引文检查查看器显示论断及其对应的参考文献，并同时展示被引参考文献全文中支持该论断的上下文。对于智能体未能找到确凿支持证据的“不确定”论断，系统会提示用户进一步审查。参考文献全文可以在网上有开放获取版本时检索获得，也可以由用户直接上传。

**人与智能体的协作**是有效利用这项审计的关键。验证一个微妙的论断是否真正得到某条参考文献的支持，往往是一项模糊的任务，需要领域判断。一项已发表的工作常常存在许多不同的版本，每个版本都有细微差别。我们的目标不是取代人类判断，而是帮助研究者与智能体协同工作，自行完成这些检查。

#### 性能指标

为了评估参考文献存在性检查，我们抽取了 17 篇论文（8 篇被 [GPTZero](https://gptzero.me/news/iclr-2026) 标记为有问题的论文，以及 9 篇已发表的 ICLR 2026 对照论文），共包含 969 条参考文献（74 条有问题 + 895 条有效）。使用 Gemini 4 Argon 时，我们的引文检查器取得了 **90.2%（± 0.7%）的精确率**和 **70.1%（± 1.8%）的召回率**。

论断蕴含检查被拆分为两个基本部分：

- 有归属论断的识别：把逐字的论断提炼为带上下文、可核验的有归属论断。Gemini 4 Carbon 在这项任务上的表现是精确率 74.1%、召回率 90.8%，以及在引用论文中的有据率为 89.1%。
- 有归属论断的核验：判定每一处陈述的有归属论断是否与匹配到的来源材料相关，或在逻辑上得到其支持。Gemini 4 Carbon 在这项任务上的表现是精确率 95.1%、召回率 76.2%，准确率 86.0%，相对于评分者间一致性已达到饱和。

我们已经看到研究者从我们的引文检查器技能中获得了价值。

第 1 张，共 4 张

> “我以作者、论文答辩委员和课程讲师的身份测试了引文检查器——它既抓出了无据的论断，也抓出了人工容易漏掉的细微参考文献错误。在我自己的手稿草稿上，通过检查全文 PDF，它从 14 条参考文献中精确定位出 2 条论断依据较弱的文献。在审计一篇我批改过的、含 49 条参考文献的硕士论文时，它标出了一篇未发表的投稿和四处我在评分时没有发现的不一致。它甚至毫不费力地扩展到核验 33 个学生项目的引文。”
>
> — **Cumhur Erkut**，技术科学博士，副教授，奥尔堡大学哥本哈根校区

> “在协助核验参考文献方面，Antigravity 的引文检查器比那些不透明的、基于终端的智能体前进了一大步。它让我能够系统地发现不一致之处，以及那种被引论文中只有一篇真正支持某个论断的习惯性并列引用。我尤其喜欢引文查看器，它可以让我在检查 PDF 中的论断时，直接对照被引来源中的相关段落。”
>
> — **Melih Barsbey**，博士后研究助理，帝国理工学院

> “这是一个非常好用的工具，帮助我更清晰地描述自己的工作，把我的贡献与以往工作区分开来，并找出含糊之处或无意的疏漏，比如遗漏了相关文献。总的来说，它帮助我提高了工作的清晰度和质量，我当然会继续使用它。”
>
> — **Çağatay Yıldız**，博士后研究员，图宾根大学

> “我的癌症博士研究工作涉及评估 WHO ICTRP 和 ClinicalTrials.gov 上的 39 项临床试验，以支持东非小细胞肺癌的前瞻性计算机辅助（in silico）新抗原发现。引文检查器在几分钟内就帮我分析并准确核验了我论文中的 69 条参考文献和 129 个科学论断，而这项工作如果靠人工要花上好几天。我毫不怀疑，这会让我把更多时间投入到真正的科学研究中，从而取得更高质量的成果。”
>
> — **Eva Akurut**，博士研究生，马克雷雷大学非洲生物信息学与数据密集型科学卓越中心

各个组成部分的更多细节和评估见随附的[白皮书](https://storage.googleapis.com/deepmind-media/papers/google_deepmind_science_checking_scientific_citations_with_antigravity.pdf)。

## 高效、负责任的文献检索

通过各式各样的标识符（DOI、PMID、PMCID、arXiv ID、标题）检索开放获取的全文、图表和补充材料，需要负责任地限制速率，以尊重网络基础设施，并避免无引导的 AI 浏览造成 token 浪费。

新的 Paper Finder 技能采用基于脚本的流水线，只在必要时才调用智能体，从而把 token 用量降到最低。在初次设置时，Paper Finder 会配置可选的“礼貌池”（polite-pool）凭据（例如 OpenAlex API 密钥或 Unpaywall/NCBI 邮箱），以管理速率限制和身份识别。如果所请求的出版物只存在于付费墙或登录界面之后，智能体会被指示通知用户，而不是尝试访问这些内容。它可供 Antigravity 中的通用智能体使用，同时也集成为数据整编和引文检查的工作流程。

## 推进可信、以文献为依据的科学

**数据整编器**和**引文检查器**为 [Google Antigravity](https://antigravity.google/use-cases/science) 带来了严谨的文献工作流程——把自动化的提取、审计和检索与交互式查看器结合起来，让科学家始终与原始证据保持联系。

本次发布只是一个开始：我们将继续致力于扩展基于文献的工作流程，扩大对开放科学语料库的负责任访问，并深化科学家与智能体之间的交互式协作。

数据整编器、引文检查器和 Paper Finder 技能今天起已在 Google Antigravity 上提供。下载 Antigravity 应用，并从定制组件市场的科学专区安装科学文献插件，即可开始使用这些技能。

作为 Antigravity 的企业用户，你也可以通过选择“使用企业账号”（Use Business Account）并用你的 Google Cloud 凭据登录应用，来开始使用数据整编器和引文检查器。

如果你想探索 Antigravity 中其他与文献相关的工作流程，可以了解一下 **Teamwork** 中的**文档评审**（Document Review），它最初在[《Teamwork：当 AI 成为研究伙伴》](https://antigravity.google/blog/teamwork-when-ai-becomes-a-research-partner)中发布。文档评审构建在 Antigravity 的多智能体编排框架之上，它把上传的 PDF 或 LaTeX 手稿拆分为逻辑章节，分派并行智能体从多个角度评审每一节，在综合生成一份按优先级排序的评审报告之前，直接对照源页面抽查所报告的问题。文档评审是 [Google Deep Review](https://research.google/blog/analyzing-technical-documents-with-deep-review/) 在 Antigravity 中的实现——后者是 Google 用于技术文档核验的更广泛的智能体 AI 系统，已在各顶级计算机科学和机器学习会议上为 16,000 多篇手稿提供过反馈。

[探索 Google Antigravity 中的科学应用](https://antigravity.google/use-cases/science)

## 致谢

我们感谢数据整编器、引文检查器、Impact Accelerator 和 Google Antigravity for Science 各团队的成员与贡献者：Kathryn Tunyasuvunakool、Karl Kremling、Silu Tang、Elias Hariz、Elisa Wong、Mouad Naciri、Ashley Mosuro、Victoria Johnston、Becky Evangelakos、Nigel Leung、Abi Ramanan、Sailesh Pati、Charlie Taylor、Taylor Applebaum、Josh Abramson、Doug Fritz、Filip Radlinski、Sam Blackwell、James King、Jack Mason、Agata Laydon、Roz Onions、Anna Trostanetski、Richard Green、Artem Sobolev、Ottavia Bertolli、Joshua Pan、Massimiliano Ciaramita、Zoi Tsangalidou、Sukhdeep Singh、Ngân Vũ、Uchechi Okereke、Rebecca Bland、Alex Wilkins、Chris Kwaku-Abdullahi、Rajesh Jayaram、Santiago Balseiro、Vincent Cohen-Addad、Drew Tyler、Yunhan Xu、Sebastian Nowozin 和 Pushmeet Kohli，以及我们在大流行科学研究所（Pandemic Sciences Institute）、塞恩斯伯里实验室、Crops For the Future（以及诺丁汉大学的 Sean Mayes）和杜克大学的研究合作者。

---

## 参考文献

*整编数据集查看器示例中显示的论文：“[*Thinning Effects on Biomass and Carbon Stock for Young Taiwania Plantations*](https://doi.org/10.1038/s41598-018-21510-x)”，Jiunn-Cheng Lin、Chih-Ming Chiu、Yu-Jen Lin 和 Wan-Yu Liu，Scientific Reports 8, 3070 (2018)（[*PMC5814411*](https://pmc.ncbi.nlm.nih.gov/articles/PMC5814411/)），© 作者 2018，采用 [*CC BY 4.0*](https://creativecommons.org/licenses/by/4.0/) 许可。*

*引文检查查看器示例中显示的论文：“[*Google DeepMind Science Skills for Antigravity: Towards efficient and reliable scientific workflows.*](https://storage.googleapis.com/deepmind-media/papers/google_deepmind_science_skills_for_antigravity_towards_efficient_and_reliable_scientific_workflows.pdf)” Taylor Applebaum 等，Google DeepMind，2026 年 5 月。*
