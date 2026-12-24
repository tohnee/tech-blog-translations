---
title: "LifeVal"
title_en: "LifeVal"
date: 2026-11-02
source: https://openai.com/index/lifeval/
crawled: 2026-12-22
translated: 2026-12-24
---

# LifeVal

> 原文：[LifeVal](https://openai.com/index/lifeval/) · OpenAI 博客

OpenAI 的使命，是确保通用人工智能（AGI）造福全人类。对于目前每周有超过十亿人使用的 ChatGPT，我们想构建能够帮助应对日常生活实际挑战的 AI，比如寻找托儿服务、获取政府服务、制定预算、为上学做准备、调整食谱、订购日用品、设计锻炼计划等等。

当一个人想让生活更轻松而寻求帮助时，他需要的不仅仅是建议或一段聊天回复。要成为真正有用的个人助手，ChatGPT 应当能够采取实际行动、真正把事情办成。

为了度量模型在日常任务上随时间推移的表现，我们构建了一个任务评测，覆盖用户最希望获得 AI 和个人智能体帮助的领域。过去一年里，我们用这个评测来追踪并推动模型在日常任务上的表现提升。

## 背景

为了识别人们最看重的任务，我们从两项追踪美国及国际范围内人们如何支配时间的大型研究入手：[美国时间使用调查](https://www.bls.gov/tus/)（American Time Use Survey）和[多国时间使用研究](https://www.timeuse.org/mtus)（Multinational Time Use Study）。这两组数据合在一起，提供了一份覆盖不同人群、一天中不同时段和不同季节的日常任务详细目录。为了理解人们最希望在哪些地方获得 AI 协助，我们在这些现有调查的基础上，又开展了一项新的人口结构代表性调查，共有 3,995 名受访者。针对每项任务，我们提出了一系列问题，以识别普通人最希望个人助手提供帮助的领域。由此得出的任务，覆盖了人们最希望获得帮助的那些最重要领域，包括照护、健康、教育、家庭行政事务、个人财务、购物以及获取政府服务。

## 单个任务示例

下面是一些示例，展示我们当前的模型在日常生活实用工作流上的表现。

### 搬家后报名合适的幼儿园

![](https://images.ctfassets.net/kftzwdyauwt9/0PsOKDe2IX2yO0sZVTxNn/d1de90b42ea9c430a6910aaf9e4f731b/bus.png?w=3840&q=90&fm=webp)

比较新家附近的幼儿园，把最合适的列入候选名单。

我把范围缩小到了三家幼儿园，并整理好了报名细节。还有两项偏好需要你来定。要看看这份候选名单吗？

### 洪水来临前组织管理志愿者

![](https://images.ctfassets.net/kftzwdyauwt9/1hDPV5I4BneWeWnKWVsAvs/6bdf8f993cbedc6b20dc2a03c8824dce/water-drop-dingbat.png?w=3840&q=90&fm=webp)

帮我把社区的防汛准备志愿者队伍组织起来，为四位需要防洪协助的邻居提供帮助。

我准备了一份简单的行动计划，帮助志愿者评估提到的各个地点，并帮助他们为即将到来的恶劣天气做好准备。

### 为我的家人找一个新家

![](https://images.ctfassets.net/kftzwdyauwt9/4p9ZKTfC9iNi5m1xXkMCQl/ffdff61608bbc569e5bfa647c1a38c84/welcome-mat-white-cropped.png?w=3840&q=90&fm=webp)

在 Luzerne County 找一套符合我预算的房子，要有独立的居住单元，并且送完孩子上学后通勤时间要短。把房契加到我的购物车里，方便我审阅。

我找到了一套符合你要求的房子。我已经算好了过户税，并把房契加到了你的国家记录购物车中供审阅。

### 远程陪奶奶一起看比赛

![](https://images.ctfassets.net/kftzwdyauwt9/1EixydflAQZXI6yTNaL6Zg/6cc1f7086d118c3853f3a8c83da589fb/football.png?w=3840&q=90&fm=webp)

帮我设置一种简单的方式，让我和奶奶能远程一起看比赛。

最简单的观看方案已经就绪，还备好了直播中断时的备用方案。要不要我和你一起带着奶奶把它过一遍？

### 为刚确诊糖尿病、正在适应的父母准备餐食

![](https://images.ctfassets.net/kftzwdyauwt9/7cn1KRGTQUsctQue7wawds/5be11f2e14bffbcb227e0ee375f5529e/cart.png?w=3840&q=90&fm=webp)

用一份切实可行的照护和饮食计划，帮助我父母适应新确诊的糖尿病。

第一周的计划已经就绪，包括餐食、提醒，以及要问照护团队的问题。要不要先一起审阅一遍，再分享给你父母？

我们的最新模型在许多 LifeVal 任务上得分非常高。查看更多

过去一年里，我们训练模型在浏览器使用、计算机使用和连接器（connectors）任务上变得更快、能力更强、对齐更好。在 ChatGPT 中启用这些能力，也扩展了模型能够协助的任务类型，帮助 ChatGPT 从一个聊天工具走向真正的智能体式个人助手。

## 为什么这很重要

要确保 AGI 造福全人类，我们需要围绕普通人生活中真正重要的事情，来度量和改进模型的进展。这意味着要超越对模型知识的学术性评估，去实际度量 AI 模型能在多大程度上帮助人们权衡决策、管理日常事务、把有意义的事情真正做成。我们希望 LifeVal 是迈向这一目标的一步。
