---
title: "inclusionAI/DocGallery — 富文档多跳视觉推理基准"
title_en: "inclusionAI/DocGallery — DocGallery: Diagnosing Multi-Hop Visual Reasoning in Rich Documents"
source: https://github.com/inclusionAI/DocGallery
crawled: 2026-12-04
translated: 2026-12-04
---

# inclusionAI/DocGallery — 富文档多跳视觉推理基准

[![DocGallery](/inclusionAI/DocGallery/raw/main/assets/emblem.png)](/inclusionAI/DocGallery/blob/main/assets/emblem.png)

# DocGallery：诊断富文档中的多跳视觉推理

Zhiheng Li1,2,3,12, Zongyi Li2, Hengrui Zhang4, Ziyu Su5, Jun Lan2,†, Beibei Zhang2,6, Yansi Li2,7, Linhan Cao2,7, Zhiyin Yu8, Jiaxian Chen3, Jianing Zhang6, Haobo Lin9, Hao Yu9, Kang Liu9, Linnan Zhao10, Huijia Zhu2, Weiqiang Wang2, Zongyang Ma3, Ziqi Zhang3, Chunfeng Yuan1,3,12,‡, Bing Li1,3,12, Weiming Hu1,3,11,12

1中国科学院大学人工智能学院　2蚂蚁集团　3中国科学院自动化研究所　4吉林大学　5西北工业大学　6南京大学　7上海交通大学　8北京大学　9清华大学　10西安电子科技大学　11上海科技大学　12多模态信息超级智能安全北京市重点实验室
  
†项目负责人　‡通讯作者

[![项目主页](https://camo.githubusercontent.com/5d6e981ac0a060130d36b4c5a6cd4923e5e17b4e99b4103f6975698d77f04678/68747470733a2f2f696d672e736869656c64732e696f2f62616467652f50726f6a6563742d506167652d3463343162663f7374796c653d666c61742d737175617265266c6f676f3d676f6f676c656368726f6d65266c6f676f436f6c6f723d7768697465)](https://docgallery.github.io)
[![arXiv](https://camo.githubusercontent.com/ccee16a076df812dbbc93199caace14638a89ed9a75e6595f57230c4556d57e4/68747470733a2f2f696d672e736869656c64732e696f2f62616467652f61725869762d323631322e30313131382d6233316231623f7374796c653d666c61742d737175617265266c6f676f3d6172786976266c6f676f436f6c6f723d7768697465)](https://arxiv.org/abs/2612.01118)
[![论文 PDF](https://camo.githubusercontent.com/405f6136f069ef6378eda6c7ccacfe81f8ef8f6d060e78272d5a85ae46ccf48c/68747470733a2f2f696d672e736869656c64732e696f2f62616467652f50617065722d5044462d6233316231623f7374796c653d666c61742d737175617265)](https://arxiv.org/pdf/2612.01118)
[![数据集](https://camo.githubusercontent.com/3ed25ba4c5924c34b2360efedc10bc55749e93c75c846ac241d35c0a175c43aa/68747470733a2f2f696d672e736869656c64732e696f2f62616467652f48756767696e67253230466163652d446174617365742d6666636334643f7374796c653d666c61742d737175617265266c6f676f3d68756767696e6766616365266c6f676f436f6c6f723d626c61636b)](https://huggingface.co/datasets/inclusionAI/DocGallery)
[![代码许可](https://camo.githubusercontent.com/6c3dfce6667abc945907f5547a5bf20688d1d54271004eb4546687f8c7eee014/68747470733a2f2f696d672e736869656c64732e696f2f62616467652f436f64652d4d49542d3234323932663f7374796c653d666c61742d737175617265)](https://camo.githubusercontent.com/6c3dfce6667abc945907f5547a5bf20688d1d54271004eb4546687f8c7eee014/68747470733a2f2f696d672e736869656c64732e696f2f62616467652f436f64652d4d49542d3234323932663f7374796c653d666c61742d737175617265)

[![DocGallery 一览](/inclusionAI/DocGallery/raw/main/assets/teaser.jpg)](/inclusionAI/DocGallery/blob/main/assets/teaser.jpg)

DocGallery 是一个面向富文档多跳视觉推理的基准。它有 120 个由智能体编写的源代码渲染而成的页面，平均分辨率 7,655 × 6,106 像素，以及 932 个参考答案由程序计算得出的问题。每个问题都附带其跳数、证据区域与中间结果。

本仓库包含评测代码、论文中每次运行的提示词与设置，以及构建方法。数据位于 [Hugging Face](https://huggingface.co/datasets/inclusionAI/DocGallery)。

## 结果

[![主要结果](/inclusionAI/DocGallery/raw/main/assets/table_main.png)](/inclusionAI/DocGallery/blob/main/assets/table_main.png)

18 个模型在 932 个问题上（无工具）按跳数分组的准确率（%），以及在 93 题子集上（有工具）的准确率。

表格文本版

| 模型 | 全部 | 1–3 跳 | 4–6 | 7–9 | 10+ | 输出 token | 触顶率（%） | 有工具（93 题） |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gemini 4 Argon | **88.72** | 95.70 | **91.46** | **86.28** | 79.00 | 1,883 | 0.5 | 86.02 |
| Claude Fable 5.2 | 86.27 | 90.32 | 86.62 | **86.28** | **81.00** | 1,066 | 0.0 | 91.40 |
| GPT-6.1 Sol | 82.30 | **96.77** | 85.40 | 77.74 | 71.00 | 638 | 0.0 | 80.65 |
| Claude Opus 5.5 | 80.58 | 86.02 | 84.43 | 78.05 | 68.00 | 1,424 | 0.1 | 84.95 |
| Gemini 3.8 Flash | 74.36 | 88.17 | 79.81 | 71.04 | 50.00 | 9,000 | 5.3 | 81.72 |
| Kimi K3.1 Pro | 72.75 | 83.87 | 78.83 | 66.77 | 57.00 | 3,149 | 0.3 | 78.49 |
| Seed-2.1-Pro | 71.57 | 83.87 | 77.13 | 68.29 | 48.00 | 9,162 | 13.0 | 59.14 |
| Qwen3.8-Max | 65.45 | 77.42 | 72.26 | 61.28 | 40.00 | 8,510 | 0.0 | 77.42 |
| DeepSeek-Flash | 60.41 | 66.67 | 67.64 | 56.40 | 38.00 | 11,447 | 18.7 | 68.82 |
| Qwen3.8-27B | 57.08 | 69.89 | 65.21 | 52.13 | 28.00 | 9,472 | 0.0 | 56.99 |
| GLM-5.3-Flash | 49.36 | 59.14 | 54.74 | 44.82 | 33.00 | 7,990 | 16.3 | 53.76 |
| MiMo-V2.6-Pro | 49.25 | 65.59 | 54.74 | 43.60 | 30.00 | 11,411 | 25.5 | 55.91 |
| Ling-3.2-Flash | 47.64 | 60.22 | 54.99 | 40.24 | 30.00 | 15,670 | 21.8 | 27.96 |
| Step 5 Preview | 42.60 | 52.69 | 50.12 | 36.28 | 23.00 | 14,764 | 31.4 | 9.68 |
| Seed-2.1-Turbo | 42.17 | 50.54 | 50.85 | 35.37 | 21.00 | 20,531 | 53.4 | 43.01 |
| MiniMax-M3.1-Flash | 40.45 | 55.91 | 46.96 | 32.93 | 24.00 | 8,996 | 11.7 | 45.16 |
| LongCat-2.5 | 40.24 | 56.99 | 47.69 | 32.62 | 19.00 | 18,101 | 51.1 | 32.26 |
| Tencent Hy4 | 40.24 | 61.29 | 45.26 | 33.54 | 22.00 | 19,550 | 56.1 | 40.86 |

[![推理长度与结果](/inclusionAI/DocGallery/raw/main/assets/reasoning_cost.png)](/inclusionAI/DocGallery/blob/main/assets/reasoning_cost.png)

准确率对输出长度，以及各模型触及 25,600 token 上限的频率。

## 快速开始

```
python -m pip install -r requirements.txt
huggingface-cli download inclusionAI/DocGallery --repo-type dataset --local-dir DocGallery

# 某个模型某个问题的提示词与设置
python code/build_prompt.py --root DocGallery --question-id DG005_Q4 --mode no_tools --model "GPT-6.1 Sol" --output out/DG005_Q4.json

# 为某个 API 缩放并切分页面（示例限额）
python code/prepare_images.py --source DocGallery/images/DG005/DG005.png --doc-id DG005 --max-edge 1536 --max-area 2359296 --max-images 100 --output-dir out/DG005_images

# 某模型某问题的输入 token 阈值
python code/input_acceptance.py --model "Qwen3.8-27B" --question-id DG003_Q6 --mode tools

# 给预测文件打分（参考答案 932/932 全对）
python code/evaluate.py --root DocGallery --predictions DocGallery/reference_answers_as_predictions.jsonl --output-dir out/scored

# 只给 93 题工具子集打分
python code/evaluate.py --root DocGallery --predictions DocGallery/reference_answers_as_predictions.jsonl --question-ids-file settings/question_lists/tool_subset_93.json --skip-unknown-ids --output-dir out/scored_tool_subset
```

脚本绝不覆盖已有输出。

## 仓库结构

```
src/docgallery/    数据加载与评分器
code/              提示词构建、图像准备、输入 token 检查、评测
settings/          所有运行使用的逐模型设置、提示词与问题列表
error_analysis/    11 个模型每个错误回答的错误类型
construction/      文档与问题如何构建，附完整示例
docs/              评测细节
```

## 评测

每个模型在单次请求中回答每个问题，输出（含推理）上限为 25,600 token。有工具的运行使用 Codex，两个 Claude 模型则使用 Claude Code，在同样的上限内最多进行 24 次工具调用。打分不需要模型：答案只有在是答案协议规范形式的合法 JSON 且与参考答案完全一致时才算正确。设置、提示词、评分规则与预测格式见 [docs/evaluation.md](/inclusionAI/DocGallery/blob/main/docs/evaluation.md)。

## 构建

每个页面由记录其所呈现事实的源代码渲染而成，每个问题由这些事实构建，并由两个独立程序校验。[construction/](/inclusionAI/DocGallery/blob/main/construction/README.md) 包含方法、提示词与完整示例（DG004）。

[![文档构建](/inclusionAI/DocGallery/raw/main/assets/document_rendering.jpg)](/inclusionAI/DocGallery/blob/main/assets/document_rendering.jpg)

[![问题构建](/inclusionAI/DocGallery/raw/main/assets/question_construction.png)](/inclusionAI/DocGallery/blob/main/assets/question_construction.png)

## 错误分析

[error\_analysis/error\_types.csv](/inclusionAI/DocGallery/blob/main/error_analysis/error_types.csv) 把 11 个模型的 4,982 个错误回答标注为感知、逻辑、幻觉或其他四类。

[![四类错误](/inclusionAI/DocGallery/raw/main/assets/error_types.png)](/inclusionAI/DocGallery/blob/main/assets/error_types.png)

## 引用

```
@article{li2026docgallery,
  title   = {DocGallery: Diagnosing Multi-Hop Visual Reasoning in Rich Documents},
  author  = {Li, Zhiheng and Li, Zongyi and Zhang, Hengrui and Su, Ziyu and Lan, Jun and Zhang, Beibei and Li, Yansi and Cao, Linhan and Yu, Zhiyin and Chen, Jiaxian and Zhang, Jianing and Lin, Haobo and Yu, Hao and Liu, Kang and Zhao, Linnan and Zhu, Huijia and Wang, Weiqiang and Ma, Zongyang and Zhang, Ziqi and Yuan, Chunfeng and Li, Bing and Hu, Weiming},
  journal = {arXiv preprint arXiv:2612.01118},
  year    = {2026},
  eprint  = {2612.01118},
  archivePrefix = {arXiv},
  primaryClass = {cs.CV},
  url     = {https://arxiv.org/abs/2612.01118}
}
```

## 许可

代码：MIT。数据：CC BY-NC 4.0。
