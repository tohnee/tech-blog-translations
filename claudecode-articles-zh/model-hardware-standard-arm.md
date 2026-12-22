---
title: "与 Arm 共同推进模型硬件标准"
title_en: "Advancing the Model Hardware Standard with Arm"
source: https://www.anthropic.com/news/model-hardware-standard-arm
published: 2026-12-16
crawled: 2026-12-22
translated: 2026-12-22
---

# 与 Arm 共同推进模型硬件标准

> 原文：[Advancing the Model Hardware Standard with Arm](https://www.anthropic.com/news/model-hardware-standard-arm) · Anthropic

Announcements

# 与 Arm 共同推进模型硬件标准

![拼贴画：一张螺母与螺栓的技术图纸、一个橙色 C 形夹钳、扳手的两端、一根蓝色以太网线，以及一块电路板的 X 光片。](https://assets.claude.com/138818d5275374a761717300d1a8613660cf2947.jpg?w=2560&q=70&fm=webp&fit=max)

2026 年 12 月 16 日

过去一年里，Anthropic 与 HHMI Janelia 研究园区（HHMI Janelia Research Campus）一直在与计算平台公司 Arm 合作，将[模型硬件标准](https://www.anthropic.com/news/model-hardware-standard-research-preview)（Model Hardware Standard，MHS）推广到从传感器到机器人的更广泛设备。MHS 是一套允许 AI 智能体安全操作物理设备的规范。作为 MHS 的主要共同开发者，Arm 还帮助构建了该标准的网络功能，并正在与其硬件及云合作伙伴一起推进 MHS 的采用。

## 让 AI 智能体能够使用物理设备

MHS 目前处于研究预览阶段，它让智能体能够通过单一接口控制不同设备，并为每台设备设定安全限制。生命科学、先进制造、机器人、航空航天等领域的公司都在使用它，让 AI 智能体连接并操作其设备。

Arm 帮助 MHS 从单一设备走向大规模设备编队，使获得授权的智能体能够在网络中发现并操作多台设备。例如在工厂车间里，一个智能体可以协调来自不同制造商的机器人和摄像头。Arm 的工作还延伸到了内存和功耗受限的设备。例如，MHS 可以运行在温度传感器内部的芯片上，使智能体能够直接读取数据，而无需一台单独的计算机来转发。

## 扩展智能体可操作的设备类型

过去几个月里，Anthropic 与 Arm 一直在与硬件厂商和云提供商合作，将 MHS 集成到他们的产品中。以下是几个例子：

- **芯片：** 英飞凌（Infineon）正在使其芯片兼容 MHS，恩智浦半导体（NXP Semiconductors）则在探索如何将该标准内建到它提供给设备制造商的 AI 软件中。
- **机器人：** 优傲机器人（Universal Robots）是一家生产工厂用协作机械臂的厂商，它已使用 MHS 让 AI 智能体为其机器人编程，并保留每台机器人自身的安全限制。该公司正在努力让 MHS 进入其客户运行机器人的软件之中。
- **云计算：** AWS 正在为其开源 AI 智能体构建工具包 Strands Agents 增加 MHS 支持，使企业能够将其智能体连接到机器人和工厂机器。Oracle 则在探索 MHS 如何让运行在其云平台上的智能体协调数据中心和自动化实验室中的机器人。

想了解智能体能借助 MHS 做什么，请阅读我们的[案例研究](https://www.anthropic.com/physical-ai)，其中研究人员分享了他们在药物发现、神经科学和量子计算等领域与 Claude 合作项目的经历。你还可以在 [Arm 的公告](https://newsroom.arm.com/news/arm-anthropic-model-hardware-standard)中了解将 MHS 引入其产品的公司。

## 展望未来

在研究预览期间，我们将与合作伙伴一起测试并完善 MHS。我们正与 Arm 和 HHMI Janelia 一起，准备将该标准开源，让任何硬件构建者都能将其设备连接到 AI 智能体。我们很快会有更多消息分享。
