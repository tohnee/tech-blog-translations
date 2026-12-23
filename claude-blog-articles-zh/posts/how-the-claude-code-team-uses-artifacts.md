---
title: "Claude Code 团队如何使用 Artifacts"
title_en: "How the Claude Code team uses Artifacts"
date: 2026-12-16
source: https://claude.com/resources/articles/how-the-claude-code-team-uses-artifacts
crawled: 2026-12-22
translated: 2026-12-23
---

# Claude Code 团队如何使用 Artifacts

> 原文：[How the Claude Code team uses Artifacts](https://claude.com/resources/articles/how-the-claude-code-team-uses-artifacts) · Claude 博客

10 月，Claude Code 团队创建并分享了一个「Project Tracker」artifact，里面放着团队的总目标、里程碑、负责人和规则。同一天，我们又让 Claude 做了另一个 artifact——一份帮助我们准备项目第一阶段的会议简报。那次会后我们再没打开过那份简报，但追踪器我们一直在更新和引用。它是一个活的真相源。

![项目追踪 artifact 的截图](https://assets.claude.com/e2fcc9186bdc2f2b2212997db50350b89891e7d3.png)

一个展示团队目标、里程碑、负责人和规则的 Project Tracker artifact。

在 Claude 为我们构建一个 artifact 之前，我们会先问：它能保持多久的相关性。一个团队依赖的活 artifact 需要负责人和维护，这部分我们常常通过例行任务（routine，即 Claude 按计划运行的任务）交给 Claude。一个下周就没人打开的短效 artifact，则不需要这种待遇。

![会议简报 artifact 的截图](https://assets.claude.com/4fa8c10794e03b1cc40a102c50116d676accedd5.png)

一份用于准备项目第一阶段的会议简报 artifact。

本文介绍我们团队制作的两类 artifact、各自的例子、例行任务和实时数据如何让活 artifact 保持最新，以及在丢弃短效 artifact 之前应该从中留下什么。

## 先问一个 artifact 能保持多久的相关性

[artifact](https://claude.com/features/artifacts)是 Claude 为你制作的任何东西。它可以是一份文档、一个仪表盘、一个原型，或一个小型交互工具。虽然你可以创建的 artifact 五花八门，但我们发现它们通常落进两类：

1. **短效 artifact（Ephemeral artifacts）**在短时期内有用，不做维护，随时间推移被弃置。
2. **长效 artifact（Living artifacts）**在长时期内持续提供价值，被频繁维护或连接实时数据，并被经常引用或查看。

要快速判断一个 artifact 属于哪类，只需问一句：「这个 artifact 能保持多久的相关性？」

两类 artifact 我们都做很多，有时一个 artifact 会从一类漂移到另一类。下表列出它们的差异：

短效与长效 artifact 对比

|  | 短效 | 长效 |
| --- | --- | --- |
| 职责 | 支撑某个时刻，如一次会议或评审 | 支撑持续的工作，如一个项目或产品发布 |
| 谁打开它 | 你和少数几个人，只限那个时点 | 有人持续回来看，哪怕那个人只是你自己 |
| 数据 | 一份快照 | 通过 Claude Data 实时，或由例行任务刷新，并显示上次刷新时间 |
| 维护 | 无 | 一位指定的负责人，或一条例行任务 |
| 何时结束 | 有人据此采取行动之后 | artifact 所支撑的那项倡议结束 |
| 例子 | 会议简报或页面、发布时间线、评审简报、示意图 | 项目或计划追踪器、常设仪表盘、参考页 |

## 短效 artifact 服务于短期目的

我们为单一的、通常短命的目的创建短效 artifact，比如检验一个假设，或给评审者做简报。以下是几个例子：

### 检验一个假设

团队里一位工程师想看产品发布过程中时间都花在了哪里。Claude 构建了一个时间线 artifact 帮他可视化。有些条比其他长得多，工程师由此提出假设，但让 Claude 检验之后发现假设并不成立。

这个 artifact 在 Claude 检验假设时刷新过一次，仅此而已。

![时间线 artifact 的截图](https://assets.claude.com/16488e0498f9fab2ca3e1ad00c307e39734886ce.png)

一个展示产品发布期间时间如何分配的时间线 artifact。

### 一个临时收纳处

10 月，我们把 Claude Code 社区的一些成员请到了办公室。我们想直接听用户讲他们是怎么用 Claude Code 的、产品还能在哪些方面改进。来宾给出反馈时，我们让 Claude 把反馈加进同一个 artifact。到晚上，所有反馈都按类别归拢在一处，我们可以识别共同主题并开始行动。

![活动反馈 artifact 的截图](https://assets.claude.com/1de8a379ee0c74915e9c8e2837d17fe96867002a.png)

一个收集社区活动反馈的 artifact。

我们对 Claude Meetings（beta）里的白板也是这么用的。和 Claude 一起加入通话时，我们会让它开一块白板，把正在进行的讨论可视化、追踪大家的想法。白板常常成为另一个工作会的原始输入，处理完就丢弃。

![可视化会议讨论的 artifact 截图](https://assets.claude.com/f21c90d1f3eeefb1a55d530766ff18c6e48ad515.png)

一块 Claude Meetings（beta）白板，可视化通话中的讨论。

### 评审简报

有时我们会让 Claude 构建一个 artifact，解释提交评审的一批改动。它从第一性原理出发介绍这些改动，面向的评审者常常几乎没有上下文。这批改动合并后，artifact 即被丢弃。

![评审简报 artifact 的截图](https://assets.claude.com/c62292ee8033878b1645ee41ef7d6e30e471820d.png)

一份可视化一批改动的评审简报。

### Midputs：介于输入与输出之间

我们的用户研究（UXR）团队把 Claude 在输入和输出之间产出的半成品称为「midput」。

在软件开发中，输入常常是一个想法或假设，midput 是一个原型 artifact，而输出（假设原型站得住脚的话）是一份正式的 CR。

![原型 artifact 的截图](https://assets.claude.com/7b5425dc4435ba6050e5108bf582102db2a034c0.png)

一个帮助团队检验想法的原型 midput。

在动手构建一个充满开放设计选择的东西之前，团队里一位工程师让 Claude 把每个设计决策放进同一个 artifact。每项都带描述、示意图、示例，以及 Claude 附有支撑论据的建议。

第二天早上，那位工程师提交了自己的选择，在其中两项上推翻了 Claude，Claude 随即在仓库里开始构建。midput 完成了使命，而工程师足够喜欢这个格式，让 Claude 把它存成了 skill，以后可以重跑。

![设计决策 artifact 的截图](https://assets.claude.com/7db1f577a6345349ad038086c92e769f23858891.png)

一个每项选择都带 Claude 建议的设计决策 artifact，后来被保存为 skill。

## 长效 artifact 给人们反复回来的理由

有些 artifact 在其支撑的工作存续期间一直有用。下面每个例子都靠例行任务或来自连接器的实时数据保持最新。

### 一份持续更新的文档

团队讨论一个项目或计划进展到哪儿时，都会指向它的追踪器。他们在每周回顾里按编号引用行动项，并链接回它。Claude Tag 里的例行任务让它保持更新，我们还记录每次变更，于是有了事情如何随时间变化的历史。

### 一个常设仪表盘

发布产品时，我们的数据科学团队会用 Claude Data 创建一个仪表盘 artifact。仪表盘通过连接器拉取实时数据，我们可以追踪 KPI 和趋势线。这个仪表盘 artifact 成为团队对产品认知的参考，我们会不断回来看。想追踪别的指标时，就让 Claude 加上。

![常设仪表盘 artifact 的截图](https://assets.claude.com/55ab6a2765a9e474685bcdbf444ab83bc56f6436.png)

一个通过连接器拉取实时数据的常设仪表盘 artifact。

### 一个个人评审队列

我们一位评审大量关键变更的工程师维护着一个 artifact，列出等待他评审的每一项变更。这个 artifact 展示每项变更的前后状态，包括 UX 流程的小视频。Claude 用定时任务（前身为 routines，研究预览版）让它保持最新。

![个人评审 artifact 的截图](https://assets.claude.com/c672828e7f12748d0e91474c9fb1db135c35bfad.png)

一个展示每项变更前后状态的个人评审队列。

### 让长效 artifact 保持最新

- **一个链接。**[每次发布的更新](https://code.claude.com/docs/en/artifacts)都会成为同一 URL 下的新版本，而且一个新的会话可以更新已存在的 artifact。
- **实时数据。**artifact 可以在每次有人访问时[调用连接器](https://code.claude.com/docs/en/artifacts#pull-live-data-with-mcp-connectors)。默认情况下，这些调用使用每位访问者自己的连接器，而不是发布者的。
- **存储数据。**artifact 可以[在多次访问之间保存信息](https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them)，既可以对每位访问者个人化，也可以在队友之间共享。存储默认上限为 100MB。如果需要更多空间，我们建议使用单独的后端，并通过连接器暴露它。
- **定时任务（前身为 routine）。**你可以把[定时任务](https://code.claude.com/docs/en/routines)指向一个已发布的 artifact 来保持更新。在[云端](https://code.claude.com/docs/en/claude-code-on-the-web)运行这条例行任务，这样合上负责人的笔记本它也能继续跑。

以上大部分能力在 Claude Code 和 Claude 网页/桌面应用中都可用（付费计划）。

## 丢弃短效 artifact 之前，保存提示词或布局

在上面列出的几个例子里，artifact 寿命有限，但我们保留了其中一部分供将来复用。

让 Claude 把每个设计决策放进同一个 artifact 的那位工程师（见「Midputs」）把格式存成了 skill，可以重跑。一位用户研究员构建过一个探索开放式问卷答案的 artifact。它起初是一份快照，但主题列表和过滤器值得保留，所以第二天就搬进了团队的长期研究工具。

![问卷探索 artifact 的截图](https://assets.claude.com/38486f8517bb2bebcf4c164c28c07a7aeed274e5.png)

一个按主题探索开放式问卷答案的 artifact。

放手一个短效 artifact 之前，看看它的提示词或布局是否值得留下。

## 开始使用

要做一个 artifact，向 Claude 提出并描述你想看到什么。拿到第一版之后，你可以用自然语言继续提修改要求。

如果从没做过，从这里开始：

```
Make an artifact that shows [what you want to see].
```

长效 artifact 也需要维护。有两种设置方式：

- **连接器**让 artifact 在每次有人打开时引入[实时数据](https://code.claude.com/docs/en/artifacts#pull-live-data-with-mcp-connectors)。
- **定时任务**让 Claude 按固定节奏[更新 artifact](https://code.claude.com/docs/en/routines)。

请求一个长效 artifact 长这样：

```
Make an artifact my team can use daily. Pull live data from [connector], and show when the data was last refreshed.
```

如果你的团队也在做 artifact，告诉我们你留下了哪些、扔掉了哪些，以及我们还能做些什么，让 artifact 对你和你的团队更好用。

*感谢 Erik Olesund、Jane Leibrock、Celeste Ridlen、JB Lau、Euan Lau 和 Lily Zhao 允许我描述他们的工作，感谢 Aleksandra Todorova、Addy Osmani 和 Lydia Hallie 的评审。*

*本文所有图片仅为示意，不包含真实数据或信息。*
