---
title: "GPT‑5.6 Sol 如何帮助运行量子计算实验"
title_en: "How GPT‑5.6 Sol helps run quantum computing experiments"
date: 2026-09-08
source: https://openai.com/index/codex-quantum-computing-experiments/
crawled: 2026-12-22
translated: 2026-12-23
---

# GPT‑5.6 Sol 如何帮助运行量子计算实验

> 原文：[How GPT‑5.6 Sol helps run quantum computing experiments](https://openai.com/index/codex-quantum-computing-experiments/) · OpenAI 博客

量子计算是一项新兴技术，利用量子力学的独特性质来处理信息。有朝一日，它可以更好地模拟复杂的材料和分子。与传统处理器不同，量子处理器由量子比特（qubit）构建。准备并运行量子比特实验可能耗时数月，并需要数百到数千次前置测量——这正是 AI 有望施以援手的工作。

MIT 工程量子系统组（Engineering Quantum Systems Group，EQuS）的研究生 Beatriz Yankelevich 使用接入 Codex 的 GPT‑5.6 Sol，探索 AI 能否精简她的实验工作流。这个 MIT 团队研究超导量子比特——它们被冷却到接近绝对零度，置于名为稀释制冷机（dilution refrigerator）的专用设备中。这类量子比特运算速度快，可用微波信号精确控制，并且能用熟悉的制造工艺制备、排布在芯片上。

超导量子比特芯片一旦完成制备、封装和冷却，研究人员与它的全部交互都通过软件进行，这让 Yankelevich 的实验成为 AI 智能体的天然试验场。把 Codex 接入协调实验的实验室软件后，它可以运行测量、分析结果并决定下一步尝试什么。Yankelevich 发现，GPT‑5.6 Sol 往往能自主完成常规测量工作流，为她节省大量时间，让实验无需持续值守。这让她能把更多时间花在分析结果、设计实验以及规划研究的后续步骤上。

![封装好的量子比特芯片（左）置于打开的稀释制冷机（右）中，线缆连接到芯片。](https://images.ctfassets.net/kftzwdyauwt9/5NohKx2xMeC8fqT4juVKSy/703ae0c94710ac5cbfe5e5b8eccc40b5/Images.png?w=3840&q=90&fm=webp)

*封装好的量子比特芯片（左）置于打开的稀释制冷机（右）中。图片来源：EQuS group*

## 协调相互依赖的测量

超导量子比特常被称为人工原子，因为像原子一样，它们只能占据特定的能级。微波脉冲让量子比特在这些能级之间跃迁，并探测其量子态。研究人员设计并校准发送到芯片的脉冲序列，再对返回信号进行数字化和分析。这些测量能揭示每个量子比特的共振频率（使研究人员得以精确控制量子比特）、量子比特保持量子信息的时长，以及执行计算所需的各项设置。

校准量子比特需要一系列相互依赖的测量，每一步的结果都决定着下一步做什么。量子比特特性偶尔会漂移，意外的物理行为也会导致结果不一致。经验丰富的研究人员能识别这些变化并随之调整。这种软件控制、反复测量与自适应决策的组合，也让量子比特校准成为 AI 智能体极具吸引力的用例。

Yankelevich 在一块未校准的六量子比特芯片上测试了 GPT‑5.6 Sol 运行测量的能力，这是 EQuS 用来基准测试其制备工艺的标准芯片之一。她为 Codex 提供了针对测量的技能（skill），说明如何运行和评估每项实验。借助这些技能和芯片的设计目标，GPT‑5.6 Sol 选择测量参数、操作硬件、分析所得数据，然后要么改进测量，要么把结果保存下来供下一次测量使用。

当信号清晰时，Codex 几乎不需要研究人员干预就能完成标准测量序列。它识别出量子比特的跃迁频率，校准了用于控制和读出的脉冲，并测定了量子比特保持量子信息的时长。

![两张 q1 校准图：按频率拟合的共振凹陷和按驱动功率拟合的拉比振荡。](https://images.ctfassets.net/kftzwdyauwt9/6egQyjfrtVdKxJuZQkhOQK/17d872f79d3090eaf2abcecf5abbe28d/chart_1.png?w=3840&q=90&fm=webp)

*一组单个量子比特的校准测量，由 GPT‑5.6 Sol 自主完成。图片来源：EQuS group*

![两张 q1 校准图：按脉冲时长拟合的弛豫和相干测量。](https://images.ctfassets.net/kftzwdyauwt9/4ZjajvgK7k4tXBaChN2QVf/c0f4edc7fbb1edcbf6c6c529cceb14d4/chart_2.png?w=3840&q=90&fm=webp)

*一组单个量子比特的校准测量，由 GPT‑5.6 Sol 自主完成。图片来源：EQuS group*

![四张 q1 读出校准图：重叠、IQ 簇以及基态和激发态直方图。](https://images.ctfassets.net/kftzwdyauwt9/5aR5Xnv7oAbXbTlLkv4x0t/190b9f83b0e044446d62172872ed888c/chart_3.png?w=3840&q=90&fm=webp)

*一组单个量子比特的校准测量，由 GPT‑5.6 Sol 自主完成。图片来源：EQuS group*

当实验信号微弱或噪声较大时，GPT‑5.6 Sol 就会遇到更多困难。在这些情况下，它需要更长时间才能找到合适的测量参数，有时还需要经验丰富的研究人员给予指导。这些结果表明，当前的智能体可以处理定义清晰的实验工作流，但解读有歧义的物理结果仍是一项挑战。

EQuS 制备了许多这类标准芯片，每块芯片的特征化测绘通常要耗费研究人员数天时间。如今，该团队经常让智能体处理常规测量，把研究人员解放出来专注于其他工作。

「我可以让智能体通宵跑好几个小时的测量，或者趁我在洁净室工作时运行，」Yankelevich 说。「我可以用手机查看进度，看看它们做了什么，如果有什么需要修正、或者我想换个方向探索，也能随时引导它们。」

![两张 GPT-5.6 Sol 频率-幅度校准截图：粉色渐变背景上的拉比和拉姆齐校准结果与图表。](https://images.ctfassets.net/kftzwdyauwt9/Ea5TTufPi7JFjVFfEO87r/d2dbc15bbc050b00f6d80ea70b2908cf/codex_both.png?w=3840&q=90&fm=webp)

*一次校准运行中 GPT‑5.6 Sol 思维链（chain-of-thought）的节选。图片来源：EQuS group*

## 与研究人员并肩工作

最直接的好处是，Codex 智能体可以在无人持续监督的情况下，帮助研究人员在实验分析和测量上稳步推进。经验丰富的研究人员寻找最佳校准设置的速度可能仍快于当前的 AI 模型，但省下了过去用于盯守校准每一步的时间，研究人员就能专注于其他工作。

常规的芯片特征化遵循相对明确的工作流。对于全新实验，Yankelevich 会给 Codex 智能体分配更窄的实验目标，同时更多依靠它们编写、修改和测试控制、分析与仿真新代码的能力。把智能体直接接入实验室，让团队可以修改代码、用真实测量加以检验，并自主完成更长段落的工作。

「我搭建了一套基础设施，引导智能体完成我工作中测量、理论和芯片设计等几个部分，现在真的开始见到回报了，」Yankelevich 说。「我可以让多个智能体同时处理不同的问题，而我大部分时间都花在更高层的工作上——解读结果、设计实验、为智能体规划下一步，以及阅读和写作。」
