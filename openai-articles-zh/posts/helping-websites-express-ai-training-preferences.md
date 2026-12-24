---
title: "让网站更便捷地表达 AI 训练偏好"
title_en: "Making it easier for websites to express AI training preferences"
date: 2026-10-30
source: https://openai.com/index/helping-websites-express-ai-training-preferences/
crawled: 2026-12-22
translated: 2026-12-24
---

# 让网站更便捷地表达 AI 训练偏好

> 原文：[Making it easier for websites to express AI training preferences](https://openai.com/index/helping-websites-express-ai-training-preferences/) · OpenAI 博客

今天，我们宣布 OpenAI 将支持 robots.txt 中的一项通用[信号](https://datatracker.ietf.org/doc/draft-kelley-aipref-training-preference-signal/)——robots.txt 是让网站就其内容是否用于基础生成式 AI 训练表达偏好的文件。这项自愿性举措，让出版商和网站运营者只需一次设置，就能向多家参与的服务商传达同一偏好。

在此之前，网站运营者需要逐一识别各个爬虫，并为每一家服务商分别维护规则。跨多家服务商共用同一信号，减轻了运营者的这部分工作。

我们计划在未来几个月内落地对该信号的支持，届时会再发布一篇更新，介绍实现细节。这一新信号不会取代我们已通过 robots.txt 提供的各项控制。我们现有的[爬虫控制机制](https://developers.openai.com/api/docs/bots)为网页出版商提供了对其页面的灵活掌控，这些控制将继续适用并得到尊重。

这项工作建立在互联网工程任务组（IETF）AI Preferences 工作组[持续进行的工作](https://datatracker.ietf.org/doc/draft-ietf-aipref-vocab/)之上。今天，我们与工作组的其他参与者一同宣布这项共享信号，并相信这将进一步巩固我们在 IETF 标准讨论中的持续参与。随着这些讨论和行业环境围绕适当控制与公平原则不断演变，OpenAI 将继续相应调整自身的做法。

我们相信，这是迈向开放网络的一次务实之举——在这样的网络中，人们可以发布和发现信息，网站所有者也能用更清晰、更简单的方式传达自己对内容使用方式的选择。我们鼓励其他 AI 服务商也支持这一信号。
