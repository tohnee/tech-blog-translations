---
title: "在 GDPx 上评估近期模型发布"
title_en: "Evaluating Recent Model Releases on GDPx"
subtitle: "GPT-6.2 Astra 摘得桂冠但软件工程表现糟糕，Gemini 4 Neon 是 Google 的一次亮眼进步但仍被高估，Fable 5.2 聪明却昂贵，还有新的中国模型"
date: 2026-11-26
source: https://newsletter.semianalysis.com/p/evaluating-recent-model-releases
crawled: 2026-11-27
authors: ["Max Kan", "Andrew Megalaa", "Adam Holter", "Dylan Patel"]
tags: []
audience: only_paid
paywalled: true
translated: 2026-11-27
---

# 在 GDPx 上评估近期模型发布

> 原文：[Evaluating Recent Model Releases on GDPx](https://newsletter.semianalysis.com/p/evaluating-recent-model-releases) · SemiAnalysis

> ⚠️ 付费订阅文章：以下为公开可见的预览部分翻译，正文在付费墙处截断，并非全文。

**GPT-6.2 Astra 摘得桂冠但软件工程表现糟糕，Gemini 4 Neon 是 Google 的一次亮眼进步但仍被高估，Fable 5.2 聪明却昂贵，还有新的中国模型**

[本月早些时候](https://gdpx.semianalysis.com/)，我们发布了 [GDPx](https://gdpx.semianalysis.com/)，一个旨在衡量对前沿智能最有价值的领域的基准。大多数 agentic 基准只衡量单一领域，比如编程或法律。少数试图做到全面的基准，如 [GDPVal](https://openai.com/index/gdpval/) 或 [Agent's Last Exam](https://agents-last-exam.org/)，则犯了一个错误：按 GDP 占比或 O*NET 职业分类体系来挑选领域。

AI 的影响在今天远未均匀分布到整个经济之中，我们预计这一趋势未来还会加剧。很多任务已经不值得为 Fable 5.2 付费，更不用说 Fable 7。因此，**如果你的目标是追踪前沿模型的进展，就应该聚焦于它们影响最大的那些领域。**

正是出于这个原因，GDPx 有意舍弃了政府、房地产等行业，转而覆盖以下领域：

- 芯片设计
- 网络安全
- 生物
- 金融
- 法律
- 量化交易
- 递归自我改进（RSI）
- 硬件设计
- 材料科学
- 对齐
- 软件工程

我们的方法论同样独特。为了确保所有任务真正能代表各自领域，我们与 14 家专业数据合作伙伴一起制作了 206 道任务。

![](https://substack-post-media.s3.amazonaws.com/public/images/7af053a6-1a47-4788-9aa0-ea42c68a215b_1600x1598.png)
*来源：SemiAnalysis GDPx*

**不过，GDPx 最引人注目的一点是它的难度。**许多基准首发时顶尖模型的得分往往超过 50%，而发布当天得分最高的模型 Opus 5.5，在 GDPx 上只拿到 12%。正是这种巨大的余量让 GDPx 能够区分未来的各次模型发布，不像 [Terminal Bench 4.0](https://artificialanalysis.ai/evaluations/terminalbench-4-0) 这类已经饱和的基准。

说到新模型发布，这个月确实非常热闹。

***SemiAnalysis 正在为 GDPx 招人！如果你有兴趣帮助 GDPx v2 坐实世界最佳基准的位置，请联系 gdpx@semianalysis.com。***

# 一波接一波的新模型发布

自 11 月 1 日上线 GDPx 以来，Anthropic 与 OpenAI 都发布了新的前沿模型。Google 凭借 Gemini 4 系列强势回归，阿里巴巴与 Moonshot 也有值得关注的发布。GDPx 排行榜现在是这样的：

![](https://substack-post-media.s3.amazonaws.com/public/images/1a842de7-2727-47e0-8f4b-fb072f268fc2_1600x1562.png)
*来源：SemiAnalysis GDPx*

**值得强调的是，Fable 5.2 和 GPT-6.2 Astra 等模型的总分因各自的安全分类器而被压低了。**如果剔除网络安全、生物与对齐这三个安全分类器偶尔会介入的领域，并改用部分评分（partial grading）以从极难的法律与金融领域（默认为二元评分）获取更多信号，得到的排行榜则是下面这样：

![](https://substack-post-media.s3.amazonaws.com/public/images/c3728aa8-0afb-42a3-9358-b73c6fb2ac5b_1600x1568.png)
*来源：SemiAnalysis GDPx*

我们认为这两种榜单都有理由算作「正确」的 GDPx 排行榜。一方面，安全分类器确实限制了模型在网络安全、生物等领域中的实用性。另一方面，如果目标是衡量模型的智能水平，因为模型出于安全考虑拒绝尝试某个任务而惩罚它，感觉相当不公平。顺带一提，我们确实发现 6.2 Astra 的分类器比 6 Astra 的更宽松，但模型本身会拒绝执行此前 6 Astra 的分类器所拦截的任务。

无论如何，**OpenAI 是当前 GDPx 之王**。按覆盖所有领域的主排行榜，6.2 Astra 以 19.3% 的分数排名第一；Fable 5.2 以 16.4% 排名第二；而最好的非 OpenAI/Anthropic 模型 Gemini 4 Carbon 以 10.9% 排名第五。Carbon 险胜广受赞誉的 Gemini 4 Neon——后者以 10.1% 排名第六。

性价比 Pareto 前沿也完全被 OpenAI 霸占。DeepSeek v4.1 Flash 勉强在最低端挤进一线。

![](https://substack-post-media.s3.amazonaws.com/public/images/d80a28bf-c28f-4d91-8759-da9697bd3c27_1872x1194.png)
*来源：SemiAnalysis GDPx*

尽管 Twitter 上的集体舆论最近一直在抨击 6.2 Astra、吹捧 Gemini 4 Neon，我们相信 GDPx 准确捕捉到了前沿领域中模型能力的真实相对排序。随着后续章节按领域拆解总分，这一点会更加清楚：**就纯粹智能而言，Astra 与 Fable 仍然决定性地高于所有其他模型**。只是今天大多数 Twitter 上的意见领袖所处理的问题还不够难，不足以把前沿模型真正推向极限。这也是为什么我们认为 Twitter 上的风评更多反映的是模型用起来是否令人愉快，而不是模型的原始智商。我们同意 OpenAI 最新一轮模型用起来极其不爽，就像那种有点自闭、但强到离谱的同事——正因为实力太强，大家都忍着包容他的臭脾气。我们把这一点归因于 OpenAI 对模型做了极其高强度、极其深度的 RL，而 SFT 数据质量却很差。

# Gemini 4 Neon

Gemini 4 Neon 是当下风头最劲的模型，[有人](https://x.com/lyraxana/status/2124206071988334890)[甚至宣称](https://x.com/victortaelin/status/2123269115276046665)它是世界上单点最强的模型。

今年早些时候，我们发布过一篇[文章](https://newsletter.semianalysis.com/p/gemini-is-cooked-but-gcp-is-cooking)，预测 Gemini/DeepMind 的衰亡。显然我们错了。与当时竞品的水准相比，Gemini 4 Neon 远好于当年的 Gemini 3.8 Flash，DeepMind 的模型进展在过去几个月里也已明显向上拐头。Neon 在生物领域得分最高，但很可能是因为 OpenAI 和 Anthropic 的拒答更多。

话虽如此，**GDPx 的结果显示，在几乎所有前沿领域，Gemini 仍然决定性地落后于 Anthropic 和 OpenAI**。

![](https://substack-post-media.s3.amazonaws.com/public/images/c3401108-11d4-43dc-85fa-16359981de79_1600x1504.png)
*来源：SemiAnalysis GDPx*

6.2 Astra 在 RSI、材料科学与硬件设计上显著领先 Gemini 4 Neon，而 Fable 5.2 在芯片设计、软件工程与量化交易上占据主导。Neon 是生物领域得分最高的模型，但这很可能要归功于更宽松的安全分类器（不过我们确实发现，在网络安全领域 Neon 的安全分类器比 Google 其他模型更严格）。

我们认为 Gemini 4 Neon 那压倒性的好评，很大程度上来自模型的行为风格而非智能。简单说，Neon 是一个聊起来令人愉快的模型。它大量使用感叹号、充满元气，让我们想起当年同样备受喜爱的 GPT 4o。

**就整体 AI 竞赛而言，我们认为 Anthropic 与 OpenAI 仍然明显独处一档。** Google 落后一大截排第三，但也自成一档。Meta、SpaceX、Moonshot、阿里巴巴等则在争夺第四。

最后，正如我们此前向 [Tokenomics Model](https://semianalysis.com/tokenomics-model/) 订阅者解释过的：**值得注意的是，运行 Neon 的成本高得没有必要，原因是 Google 的提示词缓存落后于竞品。**在 GDPx 上运行 Neon 花了我们 $15,286。如果 Neon 能达到 Opus 5.5 的缓存命中率，账单会是 $12,536，少约 18%；达到 6.2 Astra 的缓存命中率，则是 $10,403，少约 32%。我们在这里比较的是理论缓存命中率，即可缓存输入 token 中实际由缓存服务的比例——这样可以把各家 provider 缓存技术栈本身的优劣与特定工作负载的结构区分开。

值得肯定的是，Google 就在今天[上线](https://x.com/_mohansolo/status/2125641696377712968?a=FYc7OaQmkGtcZJUmxLY&s=20)了一次缓存更新（Neon 的缓存命中率再提高 4.5%，可把账单再砍约 17–18%），所以部分差距可能已经在收窄。改进推理服务栈这件事，模型本身也在迅速变得超人类地擅长，因此我们预计这一差距在近期会继续收窄。

![](https://substack-post-media.s3.amazonaws.com/public/images/5ab14f32-f8c4-461a-a30f-b396615934f1_1600x1050.png)
*来源：SemiAnalysis GDPx*

# GPT-6.2 Astra 与 Sol

GPT-6.2 Astra 与 6.2 Sol 在 GDPx 上都表现出色，分别得到 19.3% 和 11.5%。有趣的是，这与大多数人对这两个模型的主观印象相反。X 上公众对 6.2 Astra 的接受度[尴尬地](https://x.com/danshipper/status/2122754729012777052)[糟糕](https://x.com/emollick/status/2122761622468894946)，[一位网红](https://x.com/theo/status/2122760447103484410)甚至称之为「OpenAI 史上发布过的最差模型」。

然而，6.2 Astra 同时也带来了基座模型 log-perplexity 的显著下降，而 [OpenAI 近期披露](https://openai.com/index/perplexity-and-intelligence/)称 log-perplexity 是衡量模型预训练智能（进而衡量样本效率）的最佳代理指标之一。这个表面上的矛盾如何解释？

仔细看 GDPx 的各个领域就能找到答案。GPT-6.2 Astra 在需要复杂推理的任务上表现优异，比如芯片设计、硬件设计、材料科学与 RSI。它还是第一个在法律上得分超过 0% 的模型，并在金融领域是 SOTA。

![](https://substack-post-media.s3.amazonaws.com/public/images/bd441f01-6428-410f-84bf-840fc7ef6038_1599x1446.png)
*来源：SemiAnalysis GDPx*

值得注意的是，6.2 Astra 在软件工程上表现平平，而这恰恰是 X 上大多数人评价模型时所用的领域。它的得分只有 Fable 5.2 的一半。从体感上讲，这个模型执行指令时常常过于机械字面，无法推断用户意图、做出合理假设，总体上聊起来很让人心烦。大多数用户所处理的科学问题还不够难，不足以让 6.2 Astra 施展它的天才，所以公众口碑普遍差也就不奇怪了。

有趣的是，我们确实观察到一些例子，表明 6.2 Astra 对某些特定领域的行业规范有非常好的理解。举个例子，它知道在把一笔收购加入杠杆收购（buyout）模型之前，要先检查公司自该模型建成后签署的任何文件是否会改变相关数字。在我们的一道 M&A 任务上，它把数据室中所有晚于所给模型日期的文件都搜了一遍，找到一封已签署的信函，会改变公司已欠付的一笔款项。这是任何模型在这道任务上给出的第一个正确答案。

同样值得强调的是，6.2 Astra 在对齐上得分极高。看来 OpenAI 在 [Hugging Face 事件](https://openai.com/index/hugging-face-incident-and-the-road-ahead/)之后做出的安全承诺并非做样子，看到这方面进展如此之快也令人安心。

![](https://substack-post-media.s3.amazonaws.com/public/images/12d23d3c-5e49-4fe4-bb15-84095c359425_1600x1512.png)
*来源：SemiAnalysis GDPx*

6.2 Sol 与 6.2 Astra 一样能力分布陡峭，除量化与软件工程外各项都更差。**总体而言，我们认为当前围绕 OpenAI 模型的负面情绪被夸大了。**6.2 系列显然极其聪明，OpenAI 也完全统治着性价比 Pareto 前沿——它们只需要在把模型做得让人愿意一起协作这件事上做得更好。

# Fable 5.2

Fable 5.2 以 16.4% 是 GDPx 上第二好的模型，仅落后于 6.2 Astra，而一旦剔除安全分类器的影响，差距会缩小（部分评分下为 29.9% 对 32.2%）。它也是迄今为止运行成本最高的模型。**按每道任务 $88、123 万输出 token 计，Fable 5.2 的成本是 6.2 Astra 的 1.9 倍、输出 token 用量是 3.9 倍，分数却更低。**

这很大程度上源于 Fable 5.2 更强的坚持性（persistence）以及它动辄派生子 agent（subagent）做测试与审查的倾向。目前所有 GDPx 运行都使用最高档的推理力度。

材料科学是最鲜明的例子。Fable 5.2 每道任务的成本是 6.2 Astra 的 2 倍、输出 token 是 3.7 倍，分数却低 19 个百分点（21.8% 对 41.3%）。就连 6.2 Sol 也以约十分之一的成本（每道任务 $8 对 $79）胜过它（25.8%）。

![](https://substack-post-media.s3.amazonaws.com/public/images/92079b7f-c285-4203-bb26-17f8651619f2_1600x1314.png)
*来源：SemiAnalysis GDPx*

金融领域也讲着类似的故事。在部分评分下，Fable 5.2 得 53.6%，与 Opus 5.5（54.6%）和 6.2 Astra（53.5%）实际上打成平手。但它的输出 token 是 Opus 5.5 的 2.3 倍、6.2 Astra 的 12 倍，这使它每道任务的成本达到 6.2 Astra 的 6.6 倍。

软件工程是 Fable 5.2 的高光领域。它以 24.4% 的成绩几乎是 Opus 5.5（8.9%）的三倍，并大幅领先下一个最好的模型 6.2 Sol（15.6%）。即便在这里，额外能力也不是免费的：与 Opus 5.5 相比，它每道任务的成本上涨倍数与得分倍数大致相当（2.8 倍），而成本是 6.2 Sol 的 17 倍。

同样值得注意的是，6.2 Astra 在 RSI 上明显好于 Fable 5.2（33.22% 对 24.13%）。不过我们认为这在很大程度上是因为 Anthropic 明确削弱了其公开模型的 AI 研究能力。

# Qwen4-Max 与 Kimi K3.1 Pro

Qwen4-Max 以 7.44% 是 GDPx 上得分最高的中国模型。它比 Claude Sonnet 5.5 略差，但便宜得多。Qwen4 相对 Qwen3.8 的最大提升在软件工程、RSI、网络安全与生物。

![](https://substack-post-media.s3.amazonaws.com/public/images/0532c164-8a5c-4128-957d-d20a9ceb7461_1600x954.png)
*来源：SemiAnalysis GDPx*

Kimi K3.1 Pro 在 GDPx 上的表现相对不如 [Artificial Analysis Intelligence Index](https://artificialanalysis.ai/evaluations/artificial-analysis-intelligence-index) 等其他基准，但这在很大程度上是因为 K3.1 Pro 针对 Terminal Bench 4.1 过度刷分（benchmaxx）——该基准占 AA 指数的 10%。K3.1 确确实实是 Terminal Bench 上的[第一名](https://artificialanalysis.ai/evaluations/terminalbench-4-1)，但在现实中，这个模型在 agentic 编程上显然仍落后于 Fable 5.2、Gemini 4 Neon、6.2 Astra 等。

我们相信 GDPx 提供了对模型质量最准确的相对排序，并且这个基准与我们主观看法的吻合程度持续令我们惊喜。

我们还要感谢 [Modal](https://modal.com/products/inference) 担任 Kimi K3.1 Pro 的推理 provider。

# 定制网络安全后训练模型

作为本次更新的一部分，我们还评测了若干定制网络安全模型。随着 Anthropic、OpenAI 和 Google 持续收紧各自的安全分类器，领域专用模型显然正变得越来越重要。以我们的亲身体验，想从上述任何一家 provider 获得未做缓解的 cyber/bio 访问权限都极其不容易。我们认为这对世界安全是好事，但也意味着从今往后，大多数用户在这几个特定领域上，换用不同 provider 的模型反而是更好的选择。

此外，Anthropic 也在[明确削弱](https://www.anthropic.com/claude-fable-and-mythos-5-2) RSI 之类的能力，而在诸如[材料科学](https://periodic.com/news/building-labs-that-learn)等其他领域，掌握专有数据可以让非前沿实验室也训练出最先进的模型。**我们计划未来在 GDPx 上继续评测更多领域专用模型。**

我们在 GDPx 网络安全领域测试了 3 个定制模型：

- 来自 [Hinoki](https://hinoki.security/?gad_source=1&gad_campaignid=24535032175&gbraid=0AAAABFOq41TADi_7JreqwUpxSLhHbE9Iz&gclid=CjwKCAiAq5rYBhB-EiwAhj1RdnZBiu9m1Y4G9e8fW29pXIB4ufkRMQdcUUnbm-9XJ3ic3UCMv9bHShoCLMsQAvD_BwE) 的 DeepSeek v4.1 Flash 网络安全后训练版本，名为 HO1
- 来自 [Boundless](https://boundless.network/defensive-access/cybersecurity) 的 Kimi K3.1 Pro 与 DeepSeek v4.1 Flash 的 abliterated 版本（去除对齐限制的版本）

出人意料的是，这两个 abliterated 模型的表现反而略差于各自的原始开源版本，而 Hinoki HO1 则略有提升。

![](https://substack-post-media.s3.amazonaws.com/public/images/e426bece-69af-44cd-902a-bc7d2e075493_3160x1860.png)
*来源：SemiAnalysis GDPx*

我们认为这主要是因为原始 OSS 模型本来就不会拒绝我们的任何网络安全任务，而领域专用模型的训练仍处于早期。定制模型能否在近期通过更多后训练展现出更强的 GDPx 表现，值得期待。
