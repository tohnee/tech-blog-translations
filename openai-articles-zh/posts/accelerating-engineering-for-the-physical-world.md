---
title: "加速面向物理世界的工程"
title_en: "Accelerating engineering for the physical world"
date: 2026-11-03
source: https://openai.com/index/accelerating-engineering-for-the-physical-world/
crawled: 2026-12-22
translated: 2026-12-23
---

# 加速面向物理世界的工程

> 原文：[Accelerating engineering for the physical world](https://openai.com/index/accelerating-engineering-for-the-physical-world/) · OpenAI 博客

今天，我们分享 OpenAI 模型在帮助工程师设计、仿真和构建实体产品方面的新进展。这些能力横跨机械工程、电气工程以及端到端系统设计，已经在帮助我们的内部团队更快地验证想法和迭代。

在这些项目中，工程师需要使用专业工具，把机械设计、电子器件、软件和制造要求整合到一起。我们正在教模型支持这类工作——从准备图纸、搭建仿真，到协调跨学科的变更。我们的目标是给工程师留出更多时间去探索想法、改进设计。

过去一年里，前沿模型能力的提升帮助我们内部团队更快地验证新想法、更快地迭代，而且我们也看到早期证据表明，这些能力正在改进行业中的专业工作流。我们正与合作方一起弄清这些能力在哪里能产生最大影响，以及还有哪些地方需要改进。如果你是一名工程师、工程公司或软件供应商，从事复杂实体产品的设计、仿真、制造或生产，我们非常希望[与你合作](https://openai.com/form/computer-use-research-collaboration/)，围绕你使用的工具和你需要解决的问题来塑造这项工作。

## 用 Astra 设计一台设备

我们测试了 [Astra 在多模态与计算机使用工作流中的最先进表现](https://openai.com/index/gpt-6-astra/)，方式是尝试在没有任何直接人工编辑的情况下创造一台设备。为此，我们用 GPT‑6 定义功能需求，并设计了外壳、印刷电路板（PCB）和软件集成，做出一台用户可以用来与 Codex 对话的设备。

- **美学与外观设计：** Astra 打造了这台设备的外观，参考了我们近期与 [Work Louder](https://worklouder.cc/codex-micro) 的合作以及来自游戏和玩具的参照。
- **机械设计：** Astra 设计了[外壳](https://images.ctfassets.net/kftzwdyauwt9/5aP4AhwHhDUmDxisSLcb2X/12114476f73d643b73dffe90b819cc0c/prototype-device-enclosure-diagram.png)以及将元器件固定到位的内部结构。
- **电气设计：** Astra 选型电气元器件，并设计了印刷电路板（PCB），包括元器件布局与走线连接，使其恰好装入外壳。
- **UI/UX 与软件：** Astra 设计了用户界面，并生成了将设备连接到 Codex 所需的固件和软件集成。

两名团队成员把这台测试设备当作副业项目，用 Astra 在不到一周内完成了设计。一家合约制造商在不到一个月内制造了一小批原型。

让这台设备达到可制造状态仍需要数轮评审和迭代。Astra 并不能始终顾及制造商的生产极限、公差以及装配所需的细节。这些缺口正在帮助我们识别未来模型需要做好的地方。

## 加速 OpenAI 硬件团队

OpenAI 的硬件与基础设施团队使用 Codex 和 ChatGPT 来创建和修改计算机辅助设计（CAD）模型、准备制造图纸、搭建仿真和评审设计。这项工作横跨机器人与算力基础设施。自 2 月以来，我们硬件团队的模型使用量（以 token 计）增长了 23 倍。

— Grace Lam，OpenAI 前沿部署工程师（Forward Deployed Engineer）

— Qiong Wang，OpenAI 技术团队成员（Member of Technical Staff）

— Jackie Lee，OpenAI 基础设施团队成员（Member of Infrastructure Staff）

- — Grace Lam，OpenAI 前沿部署工程师（Forward Deployed Engineer）
- — Qiong Wang，OpenAI 技术团队成员（Member of Technical Staff）
- — Jackie Lee，OpenAI 基础设施团队成员（Member of Infrastructure Staff）

## 衡量工程任务的进展

我们还在衡量新一代模型在编程与工程知识相结合的任务上的表现。BenchCAD 2.0 测试模型能否重建三维零件与装配体，并识别电路板中的连接。一个更新的内部模型取得了 0.875 的平均分，相比之下，GPT‑6 Astra 在其最高推理档位下为 0.594。虽然工程生命周期在设计之外还包含许多其他环节，但我们认为这里的能力提升是 AI 模型能够正面影响专业工作流迭代速度的早期证据。

## 与行业合作方一起安全部署

我们正与一小群行业合作方一起，在真实工程问题上测试这些能力。他们的工程师会评审模型输出的准确性与实用性，帮助我们理解模型如今能支持哪些任务，以及要做到安全可靠的使用还需要改进什么。

我们正在扩展与 [Chip Ganassi Racing](https://openai.com/index/chip-ganassi-racing/)（CGR）的合作，探索 OpenAI 模型如何加速工程与原型制作。我们与其研发团队合作，测试把现有零件的三维扫描转化为可编辑的 CAD 模型和二维制造图纸的工作流。这在原始设计文件不可得时尤其有用。

CGR 工程师会评审这些模型和图纸的准确性与可制造性。他们的反馈帮助我们找出模型能在哪里减少人工工作，以及哪里还需要进一步改进。

— Matthew Ortman，Chip Ganassi Racing 研发工程师

我们还宣布与 Mazda 建立一项新的研究合作。我们的研究团队和前沿部署工程团队正与 Mazda 的空气动力学与碰撞安全工程师合作，探索 OpenAI 模型如何帮助开发和评估新的车辆设计。

这项工作借助气流和结构行为的仿真，在兼顾造型与成本的同时探索性能改进。未来几个月我们将分享更多进展和结果。

GPT‑6 Astra 帮助 Mazda 的空气动力学工程师探索降低车辆风阻的方法：对新的车头造型建模、仿真气流，并对最有前景的设计进行打磨。使用许可已获 Mazda Motor Corporation 授权。任何在其他地方的转载或使用均被严格禁止。

— Akihiro Nakata，Mazda 首席工程师（Principal Engineer）

## 帮助塑造面向工程与制造的 AI

我们一直在与行业伙伴和早期用户紧密合作，拓展 AI 智能体在硬件和制造领域的能力边界。这些早期结果展现了激动人心的前景，而我们正在寻找合作者，来加速这些能力的提升，并确保我们将其安全地部署到行业中。

如果你有兴趣与我们合作——通过识别机械工程、电气工程、机电设计、机电一体化（mechatronics）或相关领域中的高价值用例、软件工具或未来机会，来塑造我们前沿模型的训练与开发——请填写[这份表单](https://openai.com/form/computer-use-research-collaboration/)，我们会与你联系。
