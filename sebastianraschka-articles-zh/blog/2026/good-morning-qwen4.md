---
title: "早安，Qwen4！不平凡的一周！"
title_en: "Good morning, Qwen4! What a week!"
source: https://sebastianraschka.com/blog/2026/good-morning-qwen4.html
crawled: 2026-12-05
translated: 2026-12-05
---

# 早安，Qwen4！不平凡的一周！

和 Qwen3.6-35B-A3B 一样，Qwen4 在 40 层中的 30 层使用 Gated DeltaNet。其余 10 层，Qwen4 从全量门控注意力改为 Qwen 稀疏注意力（QSA）。

当然，Qwen3.8-Flash-Next 之前用过这个架构设计，但 Qwen4 现在把这个更实验性的设计带进了一个紧凑的 35B 模型（从 Flash-Next 的 125B 降了下来）。

顺带一提，35B 有点误导性：它带一张 20B 的 n-gram 表，核心加嵌入大约有 55B。

[![Qwen4 在 Progress Index 上得分 300.7。架构图旁的 DGX Spark 图表显示 Qwen4 输出 54.5 tokens/s，Qwen3.8-27B 为 11.4。](https://sebastianraschka.com/images/blog/2026/good-morning-qwen4/qwen4-architecture-and-benchmarks.webp)](https://sebastianraschka.com/images/blog/2026/good-morning-qwen4/qwen4-architecture-and-benchmarks.webp)

DGX Spark 图表显示 4,096 token 输入、256 token 输出下的解码速度与峰值内存（相对空闲基线）。点击图片可放大。

我刚在自己的 DGX Spark 上用 llama.cpp 跑了 Qwen4 和老牌的 Qwen3.8-27B 做对比（8K 上下文、4-bit `Q4_K_M` 权重）。

- Qwen4 生成速度约 55 tokens/s，Qwen3.8-27B 为 11.5。也就是快了 4.8 倍。
- 提示处理快了 2.5 倍。
- 峰值内存 Qwen4 为 32.5 GiB，Qwen3.8-27B 为 20.2 GiB。

我还用同样的 4-bit 设置在 DGX Spark 上对比了 Qwen3.6-35B-A3B（无 n-gram 表）与 Qwen4-35B-A3B。Qwen4 多用了约 12 GiB 内存，而且这个差距在发送提示之前就已存在。

| 模型 | 加载后空闲 | 推理峰值 |
| --- | --- | --- |
| Qwen4-35B-A3B | 32.0 GiB | 32.5 GiB |
| Qwen3.6-35B-A3B | 20.4 GiB | 20.8 GiB |

两个模型各自独立运行。数值为 Spark 空闲基线以上的统一内存占用。[原始截图](https://sebastianraschka.com/images/blog/2026/good-morning-qwen4/dgx-spark-memory-qwen4-vs-qwen36.png)

多出的 12 GiB 大多来自 Qwen4 的 20B 参数 n-gram 表。我在 llama.cpp 里试了 `--lazy-mode on`，把表留在 Spark 的 SSD 上按需加载行。这省下了 10.9 GiB 峰值内存。生成速度在 512 token 提示下慢 5%，在 4,096 token 提示下慢 3.5%。

| 指标 | Lazy off | Lazy on | 变化 |
| --- | --- | --- | --- |
| 统一内存（GiB） | | | |
| --- | --- | --- | --- |
| 加载后空闲 | 32.0 | 21.2 | −10.8 |
| 推理峰值 | 32.7 | 21.8 | −10.9 |
| 512 token 输入（tokens/s） | | | |
| --- | --- | --- | --- |
| 提示处理 | 1,867 | 1,814 | −2.9% |
| 生成 | 57.5 | 54.7 | −5.0% |
| 4,096 token 输入（tokens/s） | | | |
| --- | --- | --- | --- |
| 提示处理 | 2,432 | 2,413 | −0.8% |
| 生成 | 56.8 | 54.8 | −3.5% |

我在单台 DGX Spark 上以 `Q4_K_M` 测试 Qwen4-35B-A3B。速度为每种设置与提示长度六次热运行的中位数，每次生成 256 token。32.7 GiB 峰值来自一次单独的 Python 提示。[lazy 模式原始截图](https://sebastianraschka.com/images/blog/2026/good-morning-qwen4/dgx-spark-qwen4-lazy-mode.png)

Qwen4-35B-A3B 发布才一天，但它可能已是我 DGX Spark 本地模型的下一个日常主力。

一如既往，更多信息与高分辨率图片见我的 [LLM 架构图库](https://sebastianraschka.com/llm-architecture-gallery/)。

最初发布于 [Substack Notes](https://substack.com/profile/27393275-sebastian-raschka-phd/note/c-404069493)。
