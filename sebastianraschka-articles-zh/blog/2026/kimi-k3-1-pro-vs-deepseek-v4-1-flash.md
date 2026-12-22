---
title: "Kimi K3.1 Pro 与 DeepSeek V4.1 Flash"
title_en: "Kimi K3.1 Pro vs. DeepSeek V4.1 Flash"
date: 2026-12-16
source: https://sebastianraschka.com/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash.html
crawled: 2026-12-22
translated: 2026-12-22
---

# Kimi K3.1 Pro 与 DeepSeek V4.1 Flash

> 原文：[Kimi K3.1 Pro vs. DeepSeek V4.1 Flash](https://sebastianraschka.com/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash.html) · Sebastian Raschka

第三方数据出炉了。Kimi K3.1 Pro 仍然领跑 Artificial Analysis（AA）Intelligence Index 上的开放权重模型，而 DeepSeek V4.1 Flash 1214 的单任务成本要便宜不少。截至 12 月 16 日，最好的开放权重模型落后专有前沿模型 106 天。

这 106 天是怎么算出来的？由于 Intelligence Index 里的基准会随版本更替，我用的是 AA 的 [Progress Index v1](https://artificialanalysis.ai/evaluations/artificial-analysis-progress-index) 来跨时间比较模型。

Claude Fable 5.1 是第一个追平或超过 Kimi 的 Progress Index 得分 337 的公开可用专有 LLM。它在 9 月 1 日发布，比 Kimi 的权重 11 月 4 日上线早了 64 天。当我 12 月 3 日[绘制多个开放权重模型的差距](https://sebastianraschka.com/blog/2026/how-far-behind-are-open-weight-models.html)时，Kimi 是 93 天。十三天过去了，Kimi 仍然领跑开放权重模型，于是就有了 93 + 13 = 106 天。

那么，在 AA 的主指数上，DeepSeek V4.1 Flash 1214 与 Kimi K3.1 Pro 相比如何？在下面的图 1 中，我按模型发布日期画出了最新的 Intelligence Index 得分。

[![DeepSeek V4.1 Flash 1214 与 Kimi K3.1 Pro 的 Intelligence Index 得分和架构图。DeepSeek 得分 40.6，单任务成本 0.86 美元；Kimi 得分 46.6，单任务成本 3.68 美元。](https://sebastianraschka.com/images/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash/intelligence-and-efficiency.webp)](https://sebastianraschka.com/images/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash/intelligence-and-efficiency.webp)

图 1. 这张图我用的是 AA 的 Intelligence Index v5.0.2。如果你好奇为什么 Kimi K3.1 Pro 出现在 10 月：它先[通过 API 提供](https://www.kimi.com/en/blog/kimi-k3-1-pro)，权重是 11 月 4 日才放出来的。

我觉得 DeepSeek 从 [32.4（1017 版）](https://artificialanalysis.ai/models/deepseek-v4-1-flash-1017)跳到 [40.6（1214 版）](https://artificialanalysis.ai/models/deepseek-v4-1-flash)相当了不起，毕竟架构没变。不过仍然落后于[得分 46.6 的 Kimi K3.1 Pro](https://artificialanalysis.ai/models/kimi-k3-1-pro)。

我特别感兴趣的一点是：DeepSeek 每个任务生成的输出 token 数几乎是 Kimi 的 3 倍（208k 对 72k），而 API 成本还不到 Kimi 的四分之一（0.86 美元对 3.68 美元）。

顺便一提，正如你在[我的架构图](https://sebastianraschka.com/llm-architecture-gallery/?compare=deepseek-v4-1-flash-1214,kimi-k3-1-pro#architecture-diff-tool)（见上图底部）中所见，DeepSeek 回到了编码器-解码器结构（9 月的 V4.1 Flash 初版即是如此），而 Kimi 走的路线则更经典一些。[DeepSeek 表示](https://api-docs.deepseek.com/updates/)，V4.1 Flash 同时在 NVIDIA GPU 和华为昇腾 Ascend 950DT 芯片上训练。其开源的 [DeepInfer](https://github.com/deepseek-ai/DeepInfer) 推理引擎也能同时跑在这两者上。所以我很好奇：昇腾硬件对这一架构选择的影响有多大。

**更新（12 月 17 日）**

在我[分享上图](https://x.com/rasbt/status/2133220068377157641)之后，好几个人指出 DeepSeek 的 Intelligence Index 得分 40.64（AA 四舍五入为 41）可能偏低。问题出在哪、背景是什么？

Intelligence Index 的 9 个基准中有两个是 [Terminal-Bench 4.1](https://www.tbench.ai/?version=4.1) 和 [Terminal-Bench-Science](https://www.terminal-bench-science.ai/)。在这两项上，AA 使用 [mini-swe-agent](https://artificialanalysis.ai/methodology/intelligence-benchmarking)，一个极简的执行框架（harness），它运行 LLM 生成的 shell 命令，再把输出喂回给 LLM。

我个人很喜欢在各基准间使用同一个极简 harness 的做法。这样我们就是在同一个环境里测试所有 LLM。也就不那么用担心某个团队为自己的 harness 针对特定基准做了优化（甚至过拟合于它）。

但另一方面，我们中有多少人日常写代码用的是 mini-swe-agent？大概一个都没有。我猜大多数人用的都是模型的原生 harness。比如，你可能在 Kimi Code CLI 里跑 Kimi K3.1 Pro，或者在 DeepSeek Harness 里跑 DeepSeek V4.1 Flash 1214。所以，如果我要在两个编程智能体之间做选择，我还想看看每个 LLM 在自己的 harness（或者至少在 Pi、OpenCode 这类流行 harness）里表现如何。

那么，harness 到底能带来多大差别？假设 LLM 编辑一个文件、跑单元测试、读报错信息、再编辑文件，如此往复。在 AA 的设置里，每一次测试运行的输出都会成为 LLM 输入的一部分。于是，如果同一个（可能非常长的）Python traceback 连续出现 5 次，上下文窗口里就有 5 份拷贝。

减少输入 token 数的一个办法，是把较早的消息替换成「LLM 迄今为止尝试过什么」的摘要，如图 2 所示。这也叫*上下文压缩*（context compaction），AA 在它的 mini-swe-agent 运行中没有使用这一手段。

[![不压缩时，LLM 会看到 5 份 Python traceback。harness 把前 4 份总结掉，只完整保留最后一份，从而在同样大小的上下文窗口里腾出继续跑测试的空间。](https://sebastianraschka.com/images/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash/harness-compaction.webp)](https://sebastianraschka.com/images/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash/harness-compaction.webp)

图 2. 两种情况下上下文窗口大小相同。这里，harness 把前 4 次测试运行做了摘要，完整保留第 5 次运行的 traceback。这样 LLM 仍然能看到是哪一行代码抛出了 KeyError。（图中方框未按比例绘制。）

还记得我上面提到的每任务 208k 输出 token 吗？在 Terminal-Bench-Science 上，DeepSeek 平均每个任务生成约 650k 输出 token。任务描述和所有这些 shell 命令的输出也要占用上下文窗口的空间。事实上，[AA 报告](https://x.com/ArtificialAnlys/status/2132946751778955542)称，DeepSeek 在 Terminal-Bench-Science 上约 41% 的尝试撞上了 100 万 token 的上限，并被计为失败。

AA 测得 Terminal-Bench-Science 上的成功率约为 30%。而 [DeepSeek 报告为 46.5%](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214#introduction)，用的是会[压缩上下文](https://code.claude.com/docs/en/how-claude-code-works)的 Claude Code。

仅解决 Terminal-Bench-Science 上的上下文窗口问题，就能把 DeepSeek 从 41 分带到 52 分吗？这个数字是在[讨论中](https://x.com/rasbt/status/2133316214940213509)出现的。

这个嘛，就算我把每一次因上下文耗尽而失败的尝试都算作 DeepSeek 成功，我也凑不到 52。那样它的 Terminal-Bench-Science 得分会升到约 71%（30% + 41%）。

Terminal-Bench-Science 只占 Intelligence Index 的 15%，所以多出来的 41 个百分点换算成 0.15 × 41 = 6.15 个指数点。其余 8 项得分保持不变，我算出 40.64 + 6.15 ≈ 46.8，略微超过 Kimi（46.55）。

当然，在图 2 里我们只是为第 6 次测试运行腾出了空间。完全可能再撞到同一个 KeyError。我很好奇：如果在同一个 harness 里重跑这些任务，一次开压缩、一次不开，DeepSeek 到底能解出多少。

在那之前，对已发表的结果我们能做两件事。

**1. 如果把 DeepSeek 自己报告的基准成绩换进来会怎样？**

在下面这张图里，我把 AA 给 DeepSeek 的两项 Terminal-Bench 得分换成了 DeepSeek 用 Claude Code 跑出来并报告的成绩。其余 7 项得分和 [AA 的基准权重](https://artificialanalysis.ai/methodology/intelligence-benchmarking)保持不变。

- 图 3 中第一个空心圆，我只换入了 DeepSeek 的 Terminal-Bench-Science 得分（46.5% 对 AA 的 30.48%）。这带来额外的 0.15 × (46.5 − 30.48) ≈ 2.40 分。
- 第二个空心圆，我又换入了 DeepSeek 的 Terminal-Bench 4.1 得分。这一项的差距大约只有一半（61.1% 对 53.03%），权重也更小（10% 对 15%）。所以只多加了 0.10 × (61.1 − 53.03) ≈ 0.81 分。

[![DeepSeek 的 Intelligence Index 得分从 40.64 升至换入其 Terminal-Bench-Science 成绩后的估计值 43.05，两项都换入后为 43.85。Kimi 保持 46.55。](https://sebastianraschka.com/images/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash/intelligence-index-swap.webp)](https://sebastianraschka.com/images/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash/intelligence-index-swap.webp)

图 3. 空心圆是我用 [DeepSeek 的 Claude Code 成绩](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214#introduction)做的估计。计算用的是 12 月 16 日[未取整的 AA 得分](https://artificialanalysis.ai/models/deepseek-v4-1-flash)，Kimi 的得分保持不变。

于是我得到 40.64 + 2.40 + 0.81 = 43.85（约 44）。这把 Kimi 的领先优势从 5.91 分缩小到 2.70 分。由于 AA 和 DeepSeek 用的 harness 不同，我们不能把这 3.21 分的涨幅全部归因于上下文压缩。

但如果 DeepSeek 在其余 7 个基准上也有一些尝试耗尽了上下文呢？我找不到各项基准上这种情况发生频率的明细。所以，我不会把图 3 里的 43.85 解读为上限。

7 个基准里有一个 FrontierCode-AA 2.0，我们至少可以比较两种 harness。DeepSeek 在 [AA 的 Stirrup harness](https://artificialanalysis.ai/methodology/intelligence-benchmarking) 中得 [28.40%](https://artificialanalysis.ai/models/deepseek-v4-1-flash)，在自己的 harness 中得 [29.49%](https://artificialanalysis.ai/agents/coding-agents)。既然 FrontierCode-AA 2.0 也占指数的 15%，把这个得分也换进来会再加 0.15 × (29.49 − 28.40) ≈ 0.16 分。

**2. 如果用每个 LLM 的原生编程智能体会怎样？**

幸运的是，AA 还单独发布了一个[编程智能体指数（Coding Agent Index）](https://artificialanalysis.ai/agents/coding-agents/comparisons/deepseek-harness-vs-kimi-code-cli)。在这里，AA 在 DeepSeek Harness（DSH）中评测 DeepSeek V4.1 Flash 1214，在 Kimi Code CLI 中评测 Kimi K3.1 Pro。DSH 会压缩上下文，而且[DeepSeek 的运行没有一次撞上 100 万 token 上限](https://x.com/ArtificialAnlys/status/2133008110524805444)。

那么，如果改画 Coding Agent Index，图 1 会变成什么样？如图 4 所示，DeepSeek 从 10 月的 36.83 升到 12 月的 48.99。这让它领先 Kimi K3.1 Pro（48.64）0.35 分。

[![按模型发布日期排列的 2026 年 9 月至 12 月 Coding Agent Index 得分。Claude Fable 5.2 得 58.47，GPT-6.3 Astra 得 55.29。DeepSeek V4.1 Flash 从 36.83 升至 48.99，恰好压过 48.64 的 Kimi K3.1 Pro。](https://sebastianraschka.com/images/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash/coding-agent-timeline.webp)](https://sebastianraschka.com/images/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash/coding-agent-timeline.webp)

图 4. AA 为图 1 中 21 个发布版本里的 15 个报告了使用各自原生 harness 的 [Coding Agent Index v2.1 得分](https://artificialanalysis.ai/agents/coding-agents)。我对每个版本取推理努力程度设置最高的得分。阶梯线展示每个模型家族截至该时点的最好成绩。

AA 把两个得分都四舍五入为 49。我觉得有意思的是，两个编程智能体达到这一分数的路径截然不同，如图 5 所示。

[![两个编程智能体都得 49 分。DeepSeek 在 SWE-Atlas-QnA-AA（63% 对 57%）和 FrontierCode-AA 2.0（29% 对 22%）上领先 Kimi。Kimi 在 Terminal-Bench 4.1（67% 对 54%）上领先。](https://sebastianraschka.com/images/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash/coding-agent-index.webp)](https://sebastianraschka.com/images/blog/2026/kimi-k3-1-pro-vs-deepseek-v4-1-flash/coding-agent-index.webp)

图 5. AA 的 [Coding Agent Index v2.1](https://artificialanalysis.ai/methodology/coding-agents-benchmarking) 对三个基准等权重。按取整后的得分，DeepSeek 在前两项上分别领先 6 和 7 个百分点。Kimi 在 Terminal-Bench 4.1 上把 13 个百分点全部追了回来。

这里有一个重要细节：Coding Agent Index 包含 Terminal-Bench 4.1——DeepSeek 在 mini-swe-agent 里得 53%、在 DSH 里得 54% 的那一项——却不含 Terminal-Bench-Science，恰恰是 DeepSeek 频繁耗尽上下文的那个基准。

那每任务的 API 成本呢？在 Coding Agent Index 上，AA 估计 DeepSeek 为 0.43 美元，Kimi 为 2.94 美元。

[Substack 笔记](https://substack.com/@rasbt/note/c-414299546)
·
[关于上下文压缩的后续](https://substack.com/@rasbt/note/c-415339498)
