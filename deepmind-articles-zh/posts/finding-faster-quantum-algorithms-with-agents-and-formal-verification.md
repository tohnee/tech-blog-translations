---
title: "用智能体与形式化验证寻找更快的量子算法"
title_en: "Finding faster quantum algorithms with agents and formal verification"
source: https://deepmind.google/blog/finding-faster-quantum-algorithms-with-agents-and-formal-verification/
site: deepmind
date: 2026-11-23
authors: Sergey Shirobokov, Ben Jaderberg, Ryan Babbush
crawled: 2026-12-22
translated: 2026-12-22
---

# 用智能体与形式化验证寻找更快的量子算法

> 原文：[Finding faster quantum algorithms with agents and formal verification](https://deepmind.google/blog/finding-faster-quantum-algorithms-with-agents-and-formal-verification/) · Google DeepMind

如何借助智能体团队和形式化验证，改进用于聚变能源、化学和酶模拟的量子算法。

量子计算机可能很快就能解决经典超级计算机力所不及的问题。然而这里有个难点：即使使用最好的量子算法，一些重要应用所需的资源仍然超出早期量子硬件所能支持的水平。

在一篇[新论文](https://arxiv.org/abs/2611.09822)中，我们使用多个 Gemini 4 智能体团队改进了著名的量子算法，创建了高效得多的量子线路。这些优化后的线路——即指示量子计算机如何执行算法的指令——有朝一日可以帮助我们运行模拟，解决从聚变能源到药物设计等复杂科学挑战。为了帮助社区在此基础上继续构建，我们正在 GitHub 上开源[我们的 Lean 库](http://github.com/google-deepmind/formal-quantum-computation)、问题规约以及经过验证的解。

由于无法在经典计算机或当今的小型量子处理器上测试资源密集型的量子线路，我们必须从数学上证明它们可行。我们的智能体团队使用形式化定理证明器 Lean 证明了每一项结果。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

**用智能体团队改进量子算法** 对于每个问题，我们分别派出相互独立的智能体团队去寻找算法改进。这些想法先经 Lean 验证，再进入一个共享笔记本。每四个小时，各团队的智能体在一场虚拟会议上碰面，交流、辩论并比较想法。随着各团队不断产生更有效的想法，计算成本逐渐下降，直至实验结束。

我们选择聚焦于有朝一日可能影响人类某些最重大挑战的应用，例如清洁能源和药物设计，但我们的方法并不限于这些问题领域。

- 我们找到了一个量子线路，可用于计算惯性约束聚变的一项重要性质——这种聚变反应方法用激光压缩氢燃料直至点火。我们的智能体团队将所需计算成本（一个综合所需量子比特与运算数量的指标）降低了 11.8 倍，并把所需内存从 5,650 个[纠错量子比特](https://research.google/blog/making-quantum-error-correction-work)降至 4,338 个。
- 智能体还降低了模拟药物代谢分子以及某些光化学反应的成本——这些复杂反应对经典计算机而言难以模拟。对于一种常见的光敏分子，智能体团队让量子模拟的成本降低到 1/8，做法是简化算法跟踪粒子位置和电场力的方式。对于细胞色素 P450（Cytochrome P450，一种代谢大多数人类药物、对药物设计很重要的酶），它们实现了 2.5 倍的改进，并通过替换庞大的内存查表把内存需求从 481 个量子比特降至 333 个。
- 我们还改进了一种基础量子算法和一个广泛使用的算术构件。我们为 Grover 算法（一种在未排序列表中进行搜索的基础量子运算）的特定实现找到了 2.57 倍的加速，并为反正弦例程（arcsin）找到了 290 倍的加速——后者是被许多其他量子算法用来把数字加载到量子态的常见例程。

在科学模拟中运行这些算法，所需的计算资源仍可能超过首批纠错量子计算机所能提供的水平，但这些改进意义重大。

我们同样为找到这些成果的方式感到兴奋。我们用 Lean 构建了一个新的开源量子算法库，可供多个协作智能体团队使用，使他们的想法有数学正确性保证背书。我们可以通过为智能体团队指定问题来设定研究方向，并监督他们的进度。我们对量子算法的知识，加上我们组织智能体团队的方式，带来了真正的科学成果。

同样的方法也可以加速量子计算研究的其他方面，乃至更广泛的科学发现。经证明检验的 AI 搜索把过去需要多年手工设计的工作压缩到很短时间，让研究者能专注于选择问题和解读结果。

[阅读论文](https://arxiv.org/abs/2611.09822)[访问 Lean 框架](https://github.com/google-deepmind/formal-quantum-computation)

## 致谢

这项研究是 Google DeepMind 与 Google Quantum AI 的合作成果。这项工作凝聚了论文作者的贡献：Sergey Shirobokov、Ben Jaderberg、Katerina Hristova、George Tsoukalas、Johannes Bausch、Eric Wieser、Francisco J. H. Heras、Nicholas C. Rubin、Guang Hao Low、Sébastien Racanière、Nenad Tomašev、Lei M. Zhang、James D. Watson、Tanuj Khattar、Aws Albarghouthi、Stavan Jain、Harun Khan、Leopoldo Sarra、Andrew W. Senior、Michael Broughton、Hussain Masoom、Sergio Boixo、Ryan Babbush、Swarat Chaudhuri 和 Pushmeet Kohli。

我们还要感谢 Kevin Ishimwe、Ibrahim Alkhashem 和 Matthew Harrigan 在 Lean 库方面提供的反馈和讨论，感谢 Emilien Dupont 和 Sebastian Nowozin 对手稿的反馈，感谢 Brendan Tracey 就聚变应用提供的建议。最后，我们感谢 Uchechi Okereke、Ali Douraghy 和 Andy Song 提供的法律与政策支持，并感谢 Alex Wilkins、Evie Gray、Danielle Breen、Dimple Vijaykumar、Muinat Abdul、Jason Freidenfelds、Chris Kwaku-Abdullahi 和 Rob Ashley 在视觉呈现与传播这项工作方面的帮助。
