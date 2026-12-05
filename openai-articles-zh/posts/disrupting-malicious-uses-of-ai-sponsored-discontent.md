---
title: "「赞助的不满」行动：影响力活动"
title_en: "Operation \"Sponsored Discontent\": Influence activity"
date: 2025-02-01
source: https://openai.com/index/disrupting-malicious-uses-of-ai-sponsored-discontent/
crawled: 2026-11-21
translated: 2026-12-04
---

# 「赞助的不满」行动：影响力活动

> 原文：[Operation “Sponsored Discontent”: Influence activity](https://openai.com/index/disrupting-malicious-uses-of-ai-sponsored-discontent/) · OpenAI 博客

OpenAI 封禁了一批疑似源自中国的账号，它们利用 AI 生成英文社交帖子和西班牙语文章。

*本案例研究最初发表于 OpenAI 的 [2025 年 2 月⁠（在新窗口打开）](https://cdn.openai.com/threat-intelligence-reports/disrupting-malicious-uses-of-our-models-february-2025-update.pdf)报告。*

## 行为主体

我们封禁了一批 ChatGPT 账号，它们利用我们的模型生成英文短评和西班牙语长篇新闻报道。该活动的时间线与中国大陆的工作时间一致。这些西班牙语文章由拉丁美洲的新闻网站发布。几乎所有网站都把文章归于某一个人；在某些情况下，它们在文章的署名行中把此人关联到一家中国公司——吉林省优森文化传播有限公司（优森文化有限公司）。

## 行为方式

这些账号用中文向 ChatGPT 发提示，且大多活跃于中国大陆的工作时间。部分活动与代号「[垃圾伪装（Spamouflage）⁠](https://openai.com/index/disrupting-deceptive-uses-of-AI-by-covert-influence-operations/)」的隐蔽影响力行动一致——我们在去年 5 月报告过该行动：它生成批评蔡霞（异见人士、中共中央党校前教授）的英文短评和图片。这些内容随后由冒充美国或印度用户的 X 账号发布。

![「赞助的不满」账号生成的推文。](https://images.ctfassets.net/kftzwdyauwt9/qG19mMa1rWSNpeaMRZs0U/6d9a908dadd18324356a595cf6effab6/february-2025-influence-activity-sponsored-discontent-p14-fig1.png?w=3840&q=90&fm=webp)

*这些账号使用我们的模型生成、并由四个不同 X 账号发布的推文。*

如果只有这类活动，我们可能会得出结论认为它很可能与「垃圾伪装」有关。然而，除了这些短评，账号还生成了批评美国的长篇西班牙语文章。这类活动在 2024 年秘鲁 APEC 论坛前夕尤为活跃。行为主体通过要求我们的模型翻译并扩写公开的中文文章来生成这些文章。

这些文章随后由拉丁美洲的新闻网站发布，尤以秘鲁为多，也有墨西哥和厄瓜多尔。新闻网站常常在账号用 ChatGPT 生成内容的同一天发布文章。几乎所有出版物都把文章归于同一个人。有些把此人标注为我们认为是某家中国公司的法定代表人。

这是我们首次观察到疑似中国来源的影响力行为主体成功在拉丁美洲主流媒体上发表文章。部分发表可能源于财务安排：我们通过开源研究识别出的一篇文章被标注为「赞助内容」。此外，行为主体还使用 ChatGPT 翻译一家拉美新闻机构的西班牙语收据引用，这与付费发表一致。

![「赞助的不满」活动生成的赞助文章。](https://images.ctfassets.net/kftzwdyauwt9/2r9l30GBNVxWxCv87uoVTe/bcc571fe8118deb0c66338470fdf6816/february-2025-influence-activity-sponsored-discontent-p15-fig2.png?w=3840&q=90&fm=webp)

*该行为主体生成、由网站 wapa[.]pe 发布的文章截图。注意「patrocinado」（赞助内容）的提法。*

鉴于其明显使用赞助内容，以及该行动对美国政治与政策的负面立场，我们将其命名为「赞助的不满」（Sponsored Discontent）。

## 生成内容

该行为主体生成两类主要内容：中英文的批评蔡霞短评，以及西班牙语长篇文章。

生成批评蔡霞的内容时，操作者通常要求 ChatGPT 回应对蔡霞发布的推文或视频，或媒体对她的提及。一些评论质疑她在台湾、互联网、中国文学与历史等领域的专业性；另一些则指控她签证违规。

西班牙语长篇文章聚焦美国的社会与政治分裂，通常基于时事与突发新闻。话题包括不平等、政治暴力、歧视与性别歧视，以及犯罪报道和对美国外交政策的批评。吸毒、无家可归等社会危机也是突出主题。操作者常把这些危机或问题描绘为美国领导力失败或社会失败的迹象。该活动大体上是两党并批，同时批评美国两大政党。

## 影响

我们没有看到证据表明针对蔡霞的社交媒体内容获得了显著的真实互动。发布这些内容的社交媒体账号通常粉丝很少、互动极少。

然而，这是我们首次观察到中国来源的影响力行动成功在拉美媒体上植入批评美国的长篇文章。尽管这至少部分可能通过付费发表实现，但据我们所知，它标志出一条此前未被报告的努力路径——它与更典型的社交媒体活动并行，可能触达了明显更广的受众，尽管我们无法独立确认互动情况。

使用 [Breakout Scale⁠（在新窗口打开）](https://www.brookings.edu/articles/the-breakout-scale-measuring-the-impact-of-influence-operations/)（以 1 最低、6 最高评估影响力行动的影响）来评估，我们会将此事评为第 4 类（突破至主流媒体），因为拉美新闻网站的读者面很广。

## 与本活动相关的已发表文章标题

我们确认这些文章与该行为主体使用我们模型生成的内容相匹配。

* 《美国如何从援助乌克兰战争中获益的丑陋真相》（La Republica，秘鲁）
* 《美国无家可归者问题的悲惨现实》（Wapa，秘鲁）
* 《美国制裁一名巴勒斯坦活动人士的疯狂逻辑》（El Popular，秘鲁）
* 《男性气质的荒诞剧本》（Libero，秘鲁）
* 《无处不在的阴影》（El Popular，秘鲁）
* 《高层对民主的蔑视》（El Popular，秘鲁）
* 《选举演讲缺乏透明度与舆论操纵》（Libero，秘鲁）
* 《罢工与酒店工人的斗争》（La Republica，秘鲁）
* 《美国制裁的无力与自我设限》（El Universal，墨西哥）
* 《芬太尼枷锁下的无声呐喊》（La Republica，秘鲁）
* 《飓风「海伦妮」：美国政客的虚假声明与阴谋论》（Wapa，秘鲁）
* 《关税迷雾：特朗普的短视政策与美国经济的未来》（La Republica，秘鲁）
* 《美国社会食品安全问题及其对学校的影响》（Extra，厄瓜多尔）
* 《美国的悲剧：当真相被掩盖》（Expreso，厄瓜多尔）
* 《美国儿童安全危机》（La Republica，秘鲁）
* 《布鲁克林的暴力阴影》（El Plural，西班牙）
* 《凶手的奢华：纳税人买单的手术》（El Universal，墨西哥）
* 《支持以色列与漠视人道危机》（La Republica，秘鲁）
* 《美国选举中的破坏性竞争》（Wapa，秘鲁）

## 作者

OpenAI
