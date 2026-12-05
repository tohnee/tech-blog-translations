---
title: "FastKandinsky 6 QAD"
title_en: "FastKandinsky 6 QAD"
date: 2026-11-24
source: https://haoailab.com/blogs/fastkandinsky-6-qad/
crawled: 2026-11-27
translated: 2026-11-27
---

# FastKandinsky 6 QAD

> 原文：[FastKandinsky 6 QAD](https://haoailab.com/blogs/fastkandinsky-6-qad/) · Hao AI Lab @ UCSD

快 30 倍，轻 39%。

2026 年 11 月 24 日 · 2 分钟 · Kirill Kozlov、Lev Novitskiy、Aryan Kumar、Will Lin、Hao Zhang

[![FastVideo on GitHub](https://img.shields.io/github/stars/hao-ai-lab/FastVideo?style=social)](https://github.com/hao-ai-lab/FastVideo)
[![Model on Hugging Face](https://img.shields.io/badge/%F0%9F%A4%97%20huggingface-model-green.svg?style=social)](https://huggingface.co/kandinskylab/FastKandinsky-6.0-Pro-NVPF4-QAD)

提示词：Cheburashka 从一箱橙子上探出头来，说出 FastVideo 的台词。

一段五秒的电影感横幅预告片，在一个微缩动画工作室里拍摄，呈现出手工定格动画的质感。Cheburashka 是一只棕色的小玩偶，有着巨大的圆耳朵、温暖的棕黄面孔和闪闪发亮、充满好奇的眼睛，从装满橙子的木箱边缘探出头来。一盏琥珀色台灯照出它毛发的纹理和橙子皮上的凹痕，一圈青绿色的轮廓光勾勒出它的耳朵。镜头以一个连续的长镜头缓缓推近至视线高度，身后昏暗的工作间柔和地虚化。

0:00–0:01：Cheburashka 从木箱上方抬起头，一颗橙子在桌面上轻轻滚过。0:01–0:04.6：它直视镜头，俏皮而自信地说：<S>Kandinsky by FastVideo is now hyper-fast. Cameras ready? Let's roll!<E> 它的嘴始终可见，并与台词同步开合。它下巴下方举着一块小小的青绿色空白场记板。0:04.6–0:05：在说“roll”一词时，它咧嘴一笑，啪的一声合上场记板。最后定格在它的面部特写。

<AUDCAP>以安静的工作间环境音开场，伴着一颗橙子在木头上滚动的轻柔低鸣。Cheburashka 用活泼、吐字清晰的英语说话，嗓音温暖、略高。台词声音靠前且居中，在 “hyper-fast” 与 “cameras ready” 之后各有一个俏皮的短暂停顿。对话过程中人声要保持在环境音之上，没有音乐或其他背景人声。结尾处木场记板的一声脆响与最后一个动作紧密同步。<ENDAUDCAP>

## NVFP4 视频与音频样本[#](#nvfp4-视频与音频样本)

## Base / Distill / NVFP4 QAD 对比[#](#base--distill--nvfp4-qad-对比)

## 推理速度[#](#推理速度)

NVFP4 端到端 vs. Pro Base BF16

NVFP4 端到端 vs. Distill BF16

NVFP4 DiT 前向 vs. Distill BF16

| 模型 | 端到端 (s) | DiT / 前向 (s) | 峰值显存占用 (GiB) |
| --- | --- | --- | --- |

## FastVideo 各组件耗时[#](#fastvideo-各组件耗时)

| 组件 | 耗时 (s) |
| --- | --- |

## 团队[#](#团队)

**贡献者：** [Kirill Kozlov](https://github.com/KozlovKY)    
**贡献者：** [Lev Novitskiy](https://github.com/leffff)     
**贡献者：** [Aryan Kumar](https://github.com/aryan5v)     
**技术负责人：** [Will Lin](https://github.com/SolitaryThinker)     
**顾问：** [Hao Zhang](https://github.com/zhisbug)
