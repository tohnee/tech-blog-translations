---
title: "H3-Image 的 Day-0 支持：用 Vera Rubin 实现 0.87 秒生成 4K"
title_en: "H3-Image Day-0 Support: 4K in 0.87s with Vera Rubin"
date: 2026-11-12
source: https://vllm.ai/blog/2026-11-12-minimax-h3-image-rubin
crawled: 2026-12-22
translated: 2026-12-22
---

# H3-Image 的 Day-0 支持：用 Vera Rubin 实现 0.87 秒生成 4K

> 原文：[H3-Image Day-0 Support: 4K in 0.87s with Vera Rubin](https://vllm.ai/blog/2026-11-12-minimax-h3-image-rubin) · vLLM 博客

作者：vLLM-Omni 团队

[#vllm-omni](https://vllm.ai/blog/tags/vllm-omni)[#image-generation](https://vllm.ai/blog/tags/image-generation)[#hardware](https://vllm.ai/blog/tags/hardware)[#performance](https://vllm.ai/blog/tags/performance)

![vLLM-Omni 与 MiniMax H3-Image。](https://vllm.ai/blog-assets/figures/minimax-h3-image-rubin/social-preview-compact.png)

vLLM-Omni 与 MiniMax H3-Image。

我们用 vLLM-Omni 把 [MiniMax H3-Image](https://huggingface.co/MiniMaxAI/MiniMax-H3-Image)
带到了 **NVIDIA Vera Rubin** 上。在四块 GPU 上，原生 4096×4096 生成在我们的短提示词服务基准中达到
**0.87 秒中位数**。另一套吞吐配置达到 **6,115 张图像/小时**，折算为
**146,755 张图像/天**。

按每张图像 **0.06879 美元**计——采用
[MiniMax 官方 Standard 4K API 定价示例](https://platform.minimax.io/docs/pricing/overview)
中上线折扣前的价格作为假设售价——峰值吞吐在满可计费利用率下折算为
**每 GPU 每小时 105.16 美元毛收入**，按 75% 利用率则为
**每 GPU 每小时 78.87 美元**。这些估算未计运营成本；
日产能是实测速率的外推。

H3-Image 是一个用于文生图与图像编辑的开放权重模型。一个检查点
在六个采样步内同时胜任两种任务，无需放大器（upscaler）即可原生生成高分辨率图像，
并支持最多 16 张参考图。

我们把 H3-Image 带到**消费级与数据中心 GPU**上，横跨 **NVIDIA、AMD、
Intel 与摩尔线程（MUSA）**，以及**华为昇腾 NPU**。

- **单 GPU 与多 GPU 服务。**在单块 RTX GPU 上运行，或把生成分布到
  多块数据中心 GPU 上，并针对不同显存容量提供配置。
- **在 10 类 NVIDIA 硬件上实测。**对比文生图与编辑在不同输出分辨率
  与参考图数量下的延迟。

## 画质

油画笔触、多视角相机草图、日文海报字与米粒上的细小文字，能揭示较小图像会损失什么。一个游戏
环境则增加了风化的石头与反射的光。每一组都使用一张 H3-Image 生成的
**4K** 图像，保持宽高比缩放到 **1K** 和 **2K**，
因此构图保持不变。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/minimax-h3-image-resolution-detail.html?v=6f003ee7fa2d)

## 性能

两种 API 模式很直接：**文生图（Text-to-Image）**接收一个提示词；
**图像编辑（Image Edit）**接收一个提示词与一张或多张参考图。我们的主要对比
使用 **2K（2048×2048）**与 **4K（4096×4096）**输出，每个请求返回
一张图像。提示词与参考文件在各机器间保持固定。请求参数见 MiniMax 的
[API 指南](https://platform.minimax.io/docs/guides/image-generation)。

在下方选择**文生图**或**图像编辑**。编辑时选择
**1、2、4、8 或 16 张参考图**；输出尺寸反映实测过的情形。

对 **4K 文生图**，四块 GB300 GPU 平均 **1.48 秒**。**带一张参考图的
4K 图像编辑**平均 **1.77 秒**。单块 RTX 5090 用 CPU 逐层卸载完成同样的请求
分别需要 **52.29 秒**和 **61.45 秒**。每个计时都包含完整的 PNG 响应。

对 **2K 文生图**，**单块 H200** 以 BF16 和常驻权重平均
**1.49 秒**。

对本文使用的详细咖啡产品提示词，Rubin 在 4K 下平均 **1.09 秒**。
**0.87 秒**的标题数字来自 **Rubin Bringup** 中另一个独立的短提示词
服务基准，不是这条请求。两者都用四块 GPU、SP4 与
MXFP8；请求语料、HTTP 客户端与汇总统计各不相同。

每个结果都标明 GPU 数量。**测试设置（Test setup）**列出确切的 GPU 型号、
每块 GPU 的 CUDA 可见显存、互连、功率上限与服务配置。
GPU 数量、精度与内存放置各不相同，因此这些数字对比的是部署好的
系统，而不是隔离的 GPU 架构。1K 检查
返回 1024×1024 图像；由于本地模型的默认最小画布，
它们在 2048×2048 上生成后缩放而来，因此不能代表
原生 1K 扩散计算量。部分 1K 与 2K 运行还使用了不同的分配器
设置，见测试设置。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/minimax-h3-image-workload-hardware.html?v=ef8a768c0639)

[基准数据](https://vllm.ai/assets/figures/minimax-h3-image-rubin/api-workload-results.csv)。
柱形为预热后三种子均值，附最小–最大区间。配置、
计时范围与 10 分钟请求上限都记录在**测试设置**中。

## 推理优化

H3-Image 由一个 **Qwen3-VL 编码器**、一个 **33.1B 稠密 DiT** 与一个图像
VAE 组成。原生 4096×4096 输出在 VAE 解码之前、六个去噪步中贡献
**16,384 个目标图像 token**。参考图再增加编码工作与
条件 token。这给了我们三个实际目标：DiT 计算、
解码开销与模型内存。模型架构见
[模型架构](https://huggingface.co/MiniMaxAI/MiniMax-H3-Image#model-architecture)。

### 更快的 DiT

在 Blackwell 与 Rubin 上，**MXFP8 GEMM** 加速符合条件的 DiT 线性层，同时
降低其权重占用。**Ulysses SP4** 把序列工作分摊到
四块 GPU；DiT TP1 保持权重复制。**AdaLN 缓存**在输入与权重匹配时
复用精确的条件投影。六个去噪步仍然全部
执行。编码器与 VAE 保持其配置精度；Hopper
与 Ampere 使用 BF16。

### 更快的解码

VAE 解码相互独立的图像块。我们把这些块分发到各块 GPU，
再在每块 GPU 上组合 **CUDA Graph 重放与多条 CUDA 流**：
重放减少重复的启动开销，多条流让图像块重叠。

在四块 GB300 GPU 上的一个单独 BF16 对照说明了这为什么重要。VAE 解码
从 **2.635 s 降到 0.213 s**，端到端延迟从约
**4.0 s 降到 1.6 s**，即**快 2.5×**。两条路径都已把图像块分布到
四块 GPU；这是图与流相结合的收益。
[对照测量](https://vllm.ai/assets/figures/minimax-h3-image-rubin/vae-decoding-control.json)。

### 装进更小的 GPU

**逐层 CPU 卸载（layerwise CPU offload）**用权重传输时间换 GPU 显存。RTX 5090
与 RTX 5080 卸载 DiT 与文本编码器，并以 eager 方式解码 VAE。
RTX 6000D 与 RTX PRO 6000 让 DiT 常驻，卸载编码器并使用
VAE CUDA Graph。这实现了单 GPU 部署，同时也解释了与常驻
数据中心配置之间延迟差距的一部分。

## Rubin Bringup

我们的起点是 vLLM-Omni 的 H3-Image 实现和
[vLLM 的 Rubin 支持](https://vllm.ai/blog/2026-10-09-vera-rubin-preview)，
使用 CUDA 13.4 运行时。H3-Image 在这个基础上增加了一个稠密扩散负载：
一张原生 4096×4096 图像在六个去噪步中贡献 16,384 个目标图像 token，
随后是 VAE 解码。我们测试了这条路径如何把 Rubin 的能力转化为
交互级延迟与服务吞吐。

我们为这些运行做了两处改动：

- **MXFP8 集成。**我们把 Omni 的扩散线性层接到 vLLM 的在线
  MXFP8 加载与内核选择上。在 Rubin 上，符合条件的 DiT 线性层使用
  **FlashInfer CuTe-DSL MXFP8 GEMM**；注意力使用 **`TRTLLM_ATTN`**。这些是
  现成的库内核。文本编码器与 VAE 保留原生精度。
- **可靠的 4K 输出。**反复的 4K 请求暴露了输出传输路径中的一个停顿。我们把
  最终的图像布局转换移到 CPU，在传输解码后的 uint8 张量之后进行。回归检查确认
  重复请求都能完成、解码像素保持不变。

随后我们对比了 SP4、SP2×DP2 与 SP1×DP4，使用现有的 VAE CUDA Graph 与
AdaLN 缓存路径。四块 GPU 用 SP4 达到 **0.87 秒响应**，或用四个副本达到
**6,115 张图像/小时**。以下扫描固定原生 4K
文生图、无参考图、六步与 MXFP8 DiT 线性层，每个并发点使用一套独立的
160 条提示词–种子语料：20 条短提示词，
每条 122–160 个字符，配八个种子。上面的跨硬件咖啡产品
请求使用 1,292 字符的提示词并报告三种子均值。

### 延迟

SP4、并发 1 时，中位延迟 **0.866 秒**（p95 **0.944
秒**）：**比 GB200 快 2.21×**、**比 GB300 快 1.64×**。三种
延迟配置都用四块 GPU、SP4 与 MXFP8。

### 吞吐量

四个单 GPU 副本（**SP1×DP4**）在并发 8 下达到 **6,115 张图像/小时**，
**中位延迟 4.411 秒**。SP4 在并发 2 下达到 **4,407 张图像/小时**，
**中位数 1.421 秒**。副本增加 **38.7% 吞吐**；
亚秒与峰值吞吐是两个独立的运行点。

在 SP4 跨平台固定的情况下，Rubin 的峰值吞吐为 **GB200 的 2.20×**、
**GB300 的 1.60×**。每个绘图点包含 160 个预热请求；
各副本独立服务图像，不合并进一个 DiT 批。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/minimax-h3-image-performance-benchmarks.html?embed=1&v=35f1312873e6)

### 经济账

**6,115 张图像/小时**折算为每套四 GPU Rubin 系统
**每天 146,755 张 4K 图像**。我们采用**每张 0.06879 美元**，即
[MiniMax 官方 API 定价示例](https://platform.minimax.io/docs/pricing/overview)
中**无参考图 Standard 4K 文生图、上线折扣前**的价格。
按该假设售价，满可计费利用率下预计毛收入为**每 GPU 每小时 105.16 美元**，
按 75% 则为**每 GPU 每小时 78.87 美元**。

[交互式图表](https://vllm.ai/blog-assets/interactive\_pages/minimax-h3-image-serving-economics.html?v=eb6ce7318059)

收入 = 图像/小时 × 每图像价格 × 可计费利用率 ÷ 4 块 GPU。
实际托管 API 的计费随文本 token 用量变化。收入数字未计
运营成本；日产能外推自实测速率，而非
24 小时负载测试。

## 其他硬件

通过下列实现与配方，H3-Image 也支持 **AMD Instinct、Intel Arc Pro、华为昇腾与
摩尔线程**硬件。这些
社区验证使用各自的工作负载与配置；上面匹配的性能数字仅覆盖我们的 NVIDIA 运行。

**AMD Instinct。**[AMD 配方](https://github.com/vllm-project/vllm-omni/blob/main/recipes/MiniMaxAI/MiniMax-H3-Image-AMD.md)
包含 **MI325X 与 MI350X** 上从单 GPU 到八 GPU 的文生图与编辑测量，
使用 BF16 和 `FLASH_ATTN`。它覆盖 Ulysses 序列
并行与张量并行。ROCm 使用单个 VAE 图副本，以避免并发图重放
观察到的挂起。

**Intel Arc Pro B70。**[XPU 配方](https://github.com/vllm-project/vllm-omni/blob/main/recipes/MiniMaxAI/MiniMax-H3-Image-XPU.md)
记录了实测的单、双与四卡部署。它推荐的四卡布局使用
**DiT TP4 加文本编码器逐层卸载**以装入 32 GB 显存的卡。更小的布局
也卸载 DiT 权重；VAE 解码在 XPU 上以 eager 方式运行。

**华为昇腾。**[NPU 配方](https://github.com/vllm-project/vllm-omni/blob/main/recipes/MiniMaxAI/MiniMax-H3-Image-NPU.md)
覆盖 **Atlas 800I A2、Atlas 800T A3 与 Atlas 350（A5）**。实测的 A2 与 A5
配置使用一、二或四个 NPU，BF16 与 eager 执行。四 NPU
配置在 A2 上使用 **DiT TP4**，在 A5 上使用 **Ulysses SP4 加文本编码器 TP4**；
更小的配置使用逐层卸载。

**摩尔线程 MTT S5000。**H3-Image 经
[MUSA 实现](https://github.com/vllm-project/vllm-omni/pull/10139)获得支持，
它启用了 VAE 图解码并附带一个
[模型专属配方](https://github.com/vllm-project/vllm-omni/blob/5b757b77c05db3562239b19707f059d282de7a62/recipes/MiniMaxAI/MiniMax-H3-Image-MUSA.md)，
在 80 GB S5000 卡上实测 **TP2 与 TP4** 布局。图测试
检查了与 eager 解码的按位一致。

## OpenDirector

[OpenDirector](https://github.com/ThinkFlowLab/OpenDirector) 是一个面向创作者的
智能体驱动平台，由 vLLM-Omni committer 发起，让 vLLM-Omni 更容易
用于创作流。

它的 H3-Image Day-0 集成目前使用 **MiniMax 的托管图像 API**。
创作者可以通过画布或智能体生成与编辑图像，再把
输出用作下一次编辑的参考。我们计划扩展对
**由 vLLM-Omni 驱动的本地部署 H3-Image 工作流**的支持。

## 致谢

我们感谢 MiniMax 发布 H3-Image 及其模型权重；感谢 NVIDIA 团队和
vLLM 社区在 Vera Rubin 支持上的工作；感谢 vLLM-Omni 与
FlashInfer 的贡献者提供本文使用的服务与内核基础设施。

我们也感谢 OpenDirector 的贡献者在创作流中
完成 H3-Image 集成的工作。

