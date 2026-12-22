---
title: "用 PyNvVideoCodec 和 vLLM 扩展多 GPU 视频描述"
title_en: "Scaling Multi-GPU Video Captioning with PyNvVideoCodec and vLLM"
date: 2026-09-18
source: https://vllm.ai/blog/2026-09-18-pynvvideocodec
crawled: 2026-12-22
translated: 2026-12-22
---

# 用 PyNvVideoCodec 和 vLLM 扩展多 GPU 视频描述

> 原文：[Scaling Multi-GPU Video Captioning with PyNvVideoCodec and vLLM](https://vllm.ai/blog/2026-09-18-pynvvideocodec) · vLLM 博客

作者：NVIDIA 计算机视觉团队（NVCV）

[#performance](https://vllm.ai/blog/tags/performance)[#multimodal](https://vllm.ai/blog/tags/multimodal)[#hardware](https://vllm.ai/blog/tags/hardware)

![](https://vllm.ai/blog-assets/figures/2026-09-18-pynvvideocodec/1x-8x-comparison.png)

我们很高兴地宣布支持 NVIDIA GPU 内置的硬件视频解码，让此前受 CPU 瓶颈制约的视频描述（video captioning）与标注任务，能够在数据中心级的多 GPU 节点上扩展吞吐量。

视频描述是许多行业中描述视频里正在发生什么的常见任务。它可以让自动驾驶（AV）训练系统描述并分类危险场景、生成人类可读且可检索的元数据，此外还有许多别的用途。

此前，vLLM 处理这些数据集时，只能通过基于 CPU 的 OpenCV+FFMPEG 后端解码视频。在多 GPU 节点（每 GPU 一个 vLLM 服务器）上运行此类视觉语言模型（VLM），对 CPU 在任何 VLM 推理工作开始之前解码视频帧提出了更高的要求。尤其是在视频描述场景下，输出相对较短（100-200 token），解码视频所占的时间比例要大得多，基于 CPU 的视频解码很快成为瓶颈——哪怕只有 2 或 4 个 GPU，也会把 CPU 核心打满。

通过集成 [PyNvVideoCodec](https://developer.nvidia.com/pynvvideocodec)——NVIDIA 硬件视频解码器（也称 “NVDEC”）的 Python 接口——vLLM 得以把这项视频解码工作从 CPU 上移走，消除上述瓶颈，即使扩展到 8 个 GPU 也保持出色的扩展性。

下面是该任务的输入提示词/输出示例（真实提示词更详尽、更结构化）：

**示例输入提示词**

> 分析这段前向行车记录仪视频。简要描述驾驶环境、相关道路使用者和交通控制设施，以及自车行为。只报告清晰可见的细节，避免猜测。

**示例输出**

> 自车在白天、视野良好的条件下沿一条多车道城市道路行驶。同车道与相邻车道的前方有多辆车，并可见一个信号灯控制的路口。自车保持车道，接近车流时减速，并与前车保持距离继续行驶。

## 在 vLLM 中使用 NVIDIA 硬件视频解码

### 安装前置条件

`PyNvVideoCodec` 提供的功能已经包含在标准的 CUDA vLLM 发行版中！如果你使用自定义安装的 vLLM，请确保项目包含对 `PyNvVideoCodec==2.0.4` 的 PyPi 依赖。

### 启动 vLLM 并启用 `PyNvVideoCodec` 视频解码器

```
# First launch CUDA MPS Daemon
nvidia-cuda-mps-control -d

# Launch vLLM with pynvvideocodec video backend
vllm serve Qwen/Qwen3-VL-8B-Instruct \
  --dtype bfloat16 \
  --max-model-len 32768 \
  --max-num-seqs 1024 \
  --max-num-batched-tokens 32768 \
  --api-server-count 4 \
  --renderer-num-workers 4 \
  --async-scheduling \
  --mm-ipc-gpu-memory-gb 2 \
  --media-io-kwargs \    '{"video":{"backend":"pynvvideocodec","min_frames":16,"max_frames":16,"hw_decoders":2}}' \
  --mm-processor-kwargs \
    '{"size":{"shortest_edge":65536,"longest_edge":9437184}}'
```

对于批量 VLM 推理这类多进程高并发工作，[CUDA MPS](https://docs.nvidia.com/deploy/mps/latest/quick-start.html) 对获得良好性能至关重要。在 vllm serve 之前，我们建议先确保 MPS Daemon 已经启动。

`--mm-ipc-gpu-memory-gb` 用于为视频解码预留 VRAM。你可以在不同取值下测试吞吐量，只预留不影响吞吐量的最小值。关于 `PyNvVideoCodec` 解码器后端相关参数的更多文档，请参见 [vLLM 相关文档](https://docs.vllm.ai/en/stable/features/multimodal_inputs/#gpu-video-decoding-with-pynvvideocodec-nvdec)。

扩展到多 GPU 时，我们通常建议每个 vLLM 服务器副本运行一个容器，并向每个容器暴露单个 GPU。或者，使用 `CUDA_VISIBLE_DEVICES` 向每个 vLLM 副本暴露单个 GPU。我们使用反向代理在 vLLM 副本之间分发请求。

## 视频描述任务中的多 GPU 扩展

![](https://vllm.ai/blog-assets/figures/2026-09-18-pynvvideocodec/1x-2x-4x-8x-comparison.png)

图 1：H100 GPU 上更好的多 GPU 扩展性。在 8xH100 上，基于 GPU 的视频解码相比基于 CPU 的视频解码器提供超过两倍的吞吐量。8 个 vLLM 副本，每个使用单个 GPU。

作为该方法收益的一个例子，我们来看 NVIDIA AV 组织内部使用的视频描述任务。这些系统负责为数十万小时的视频片段生成描述，包含数亿次视频描述请求。这类任务通常使用相对轻量的模型（如 `Qwen/Qwen3-VL-8B-Instruct`），输入提示词指定所需描述的类型，输出约 100-200 token。

![](https://vllm.ai/blog-assets/figures/2026-09-18-pynvvideocodec/cpu-nvdec-utilization.png)

图 2. 最多使用 8 个 GPU 的大型负载，此前在 4 个 GPU 之前就会在 CPU 利用率上遇到瓶颈。现在，借助基于硬件的视频解码支持，CPU 瓶颈已被消除。数据在基准测试稳态期间采集。

## 注意事项

值得注意的是，视频解码确实需要预留一些 VRAM：如果你的用例已经把全部 VRAM 用作 KV 缓存，就有可能看到一些影响。在实际测试中，我们还没有见过使用 PyNvVideoCodec 带来性能下降的情况。

## 致谢

感谢所有为 vLLM 带来硬件视频解码支持的贡献者。

- **NVIDIA:**
  - **NVCV 团队**: Brandon Pelfrey, Benjamin Chislett, Dhaval Suthar, Jeremy Bottleson, Ernesto Zamora Ramos, David Lesage
  - **PyNvVideoCodec 团队**: Rohit Naskulwar, Jayant Mukundam, Hareshkumar Borse
- **vLLM 团队与社区:** Roger Wang, Nick Hill, Cyrus Leung, Zifeng Mo
