---
title: "inclusionAI/GroovaScore — GroovaScore：面向人类创作与 AI 生成声乐及器乐音乐的美学评测基准"
title_en: "inclusionAI/GroovaScore — GroovaScore: A Benchmark for Music Aesthetic Evaluation of Human-Created and AI-Generated Vocal and Instrumental Music"
source: https://github.com/inclusionAI/GroovaScore/blob/main/README.md
crawled: 2026-12-22
translated: 2026-12-22
---

# inclusionAI/GroovaScore — GroovaScore：面向人类创作与 AI 生成声乐及器乐音乐的美学评测基准

<div align="left">
  <a href="https://github.com/inclusionAI/GroovaScore">
    <img src="https://img.shields.io/badge/GitHub-Code-181717?logo=github&logoColor=white" alt="GitHub code">
  </a>
  <a href="https://huggingface.co/inclusionAI/GroovaScore">
    <img src="https://img.shields.io/badge/%F0%9F%A4%97%20HF-Model-FFD21E" alt="GroovaScore on Hugging Face">
  </a>
  <a href="https://arxiv.org/pdf/2612.11348">
    <img src="https://img.shields.io/badge/arXiv-2612.11348-b31b1b?logo=arxiv&amp;logoColor=white" alt="arXiv: 2612.11348">
  </a>
</div>

## 📊 概览

**GroovaScore** 是一个用于音乐美学评估的大规模基准与评测工具包，同时覆盖人类创作和 AI 生成的声乐与器乐音乐。

我们提出了一个六维评测框架，包括**歌词、旋律、编曲、演唱、混音和整体**。与以往以声学为中心的方法不同，GroovaScore 明确将歌词质量作为声乐音乐的一个独立美学维度。

已发布的基于音频的评测器支持声乐音乐的五个维度和器乐音乐的四个维度。

> **💡 说明**
>
> 歌词质量单独评测。在我们的实验中，我们使用 **Qwen3.8-Max** 的思考模式，仅根据歌词来评估歌词质量。完整的提示词模板见[我们论文的附录 C](https://arxiv.org/pdf/2612.11348v2#page=19)。

### 🎧 音乐美学评测框架

- 📝 **歌词** — 从叙事连贯性、诗意韵律、情感表达和可唱性等方面评估歌词质量。

- 🎶 **旋律** — 从音高轮廓、节奏流动、结构推进和记忆度等方面评估旋律线。

- 🎼 **编曲** — 评估器乐配器、织体层次、段落过渡，以及伴奏对主旋律或主唱的支撑程度。

- 🎤 **演唱** — 从音高与节奏准确度、气息控制、咬字清晰度、人声自然度和音色表现力等方面评估人声演绎。

- 🎛️ **混音** — 评估后期制作的音频质量，重点关注人声与器乐的平衡、动态控制、频谱清晰度和整体声音的干净程度。

- ⭐ **整体** — 评估超越各个单项的整体聆听体验，评判跨元素的和谐度、风格一致性和总体情感冲击力。

### 📏 音乐美学评分标准

每个适用的维度都独立评分，范围为 **1.0 到 5.0**，以 **0.5 分为增量**。评分反映的是在曲目风格语境下对各维度所感知到的音乐质量。

| 分数 | 评级 | 总体描述 |
| :---: | :---: | --- |
| **5.0** | 卓越（Exceptional） | 所有关键标准上都表现出色，几乎没有任何可察觉的缺陷。 |
| **4.0** | 优秀（Very Good） | 始终保持高质量，仅有细微瑕疵。 |
| **3.0** | 尚可（Fair） | 质量可以接受，但存在明显的局限或不一致。 |
| **2.0** | 较差（Poor） | 在多个关键标准上存在明显弱点。 |
| **1.0** | 很差（Very Poor） | 在大多数关键标准上存在严重且普遍的缺陷。 |

- **中间分数**（1.5、2.5、3.5 和 4.5）表示相邻评级之间的质量水平。
- **歌词**和**演唱**在不适用时标记为 **N/A**。
- **整体**根据音乐连贯性、风格一致性和情感冲击力独立评估，不对各维度分数取平均。
- 0.5 分的评分间隔适用于单次标注。汇总后的分数可能具有更细的数值精度。

> **💡 说明**
>
> 评分标准为解读美学分数提供了一般性参考。每个维度都依据上文「音乐美学评测框架」中列出的具体标准进行评估。

### 🎯 实验结果
#### 1. 曲目级音乐美学评测基线
![曲目级音乐美学评测结果](./assets/track-level.png)
#### 2. 系统级排序与人类专家的一致性
![系统级排序与人类专家的一致性](./assets/system-level.png)

## 📦 安装

克隆本仓库并安装所需的依赖。

```bash
git clone https://github.com/inclusionAI/GroovaScore.git
cd GroovaScore
python -m pip install -r requirements.txt
```

## 📥 模型检查点

从 [Hugging Face](https://huggingface.co/inclusionAI/GroovaScore/tree/main) 下载预训练的 GroovaScore 检查点，并放置在 `ckpt/` 目录下。评测器还会加载 [OpenMuQ/MuQ-large-msd-iter](https://huggingface.co/OpenMuQ/MuQ-large-msd-iter) 用于音频特征提取。除非模型权重已被缓存，否则首次运行需要联网。

```text
GroovaScore/
├── ckpt/
│   ├── human_vocal.safetensors
│   ├── human_instrument.safetensors
│   ├── ai_vocal.safetensors
│   └── ai_instrument.safetensors
├── eval.py
├── model.py
└── requirements.txt
```

如需使用自定义的检查点目录，请指定 `--ckpt_dir /path/to/ckpt_dir`。

## 🚀 快速开始

GroovaScore 支持评测人类创作和 AI 生成的音乐，涵盖声乐与器乐两个类别。

### 🎵 单曲评测

```bash
# Human-created vocal music
python eval.py -i /path/to/audio.mp3 -o ./results/human_vocal -s human -f vocal

# AI-generated instrumental music
python eval.py -i /path/to/audio.mp3 -o ./results/ai_instrument -s ai -f instrument
```

### 📂 批量评测

```bash
# AI-generated vocal music
python eval.py -i /path/to/audio_directory -o ./results/ai_vocal -s ai -f vocal

# Human-created instrumental music
python eval.py -i /path/to/audio_directory -o ./results/human_instrument -s human -f instrument
```

### ⚙️ 参数

| 参数 | 说明 | 可选值 |
| --- | --- | --- |
| `-i`, `--input_path` | 输入的音频文件、目录或包含音频路径的文本文件 | 文件或目录路径 |
| `-o`, `--output_dir` | 用于保存评测结果的目录 | 目录路径 |
| `-s`, `--source` | 音乐来源 | `human`、`ai` |
| `-f`, `--form` | 音乐形式 | `vocal`、`instrument` |
| `--ckpt_dir` | 包含预训练检查点的目录 | 默认值：`ckpt` |

**支持的音频格式：** WAV、MP3 和 FLAC。

> ⚠️ **注意：** GroovaScore 会根据 `--source` 和 `--form` 自动选择对应的检查点。请确保这两个参数与输入音乐相匹配。进行批量评测时，所有曲目必须具有相同的来源和形式。

---

## 📋 OOD 测试提示词

我们提供了用于生成 GroovaScore 分布外（OOD）测试集中 **704 首曲目**的 **80 条提示词**。在[我们的论文](https://arxiv.org/abs/2612.11348)中，我们使用这些曲目来比较自动评测器与人类专家如何对音乐生成系统进行排序。

| 提示词文件 | 提示词数 | 流派数 | 系统数 | 生成曲目数 |
| --- | ---: | ---: | ---: | ---: |
| [声乐](./prompts/ood_vocal_lyric_style_prompt32.jsonl) | 32 | 8 | 13 | 416 |
| [器乐](./prompts/ood_ins_lyrics_style_prompt48.jsonl) | 48 | 12 | 6 | 288 |

每个 JSONL 文件每行包含一条提示词。每条提示词都有一个唯一的 `id` 和一个描述音乐风格、情绪和配器的 `style_prompt`。声乐提示词还包含带有段落标签（如 `[verse]` 和 `[chorus]`）的 `lyrics`。声乐集合包含 16 条中文歌词提示词和 16 条英文歌词提示词。

**声乐示例**

```json
{
  "id": "Q0005",
  "lyrics": "[intro]\n[verse]\n放学后的夕阳 照进小店\n我背着书包 站在货架前\n...",
  "style_prompt": "A wistful, introspective Chinese pop ballad at 78 BPM evoking urban solitude. ..."
}
```

**器乐示例**

```json
{
  "id": "IL001",
  "style_prompt": "Chicago blues instrumental with a late-night club feel is slow and smoky, perfect for an almost-empty bar at last call. ..."
}
```

> **用法** — 使用这些提示词通过你选择的系统生成音乐，然后将生成的音频文件传给 `eval.py`。

## 🙏 致谢

我们诚挚感谢以下项目背后的团队，感谢他们为音乐生成与评测研究做出的宝贵贡献。

- **[SongBench](https://github.com/Tencent/SongBench)**
- **[SongEval](https://github.com/ASLP-lab/SongEval)**
- **[MuQ](https://github.com/tencent-ailab/MuQ)**

## 📑 许可证

GroovaScore 基于 **GroovaScore Academic Research License**（GroovaScore 学术研究许可证）发布，仅供非商业性学术研究使用。

**主要许可条款：**
- 对非商业性学术研究免费。
- 禁止商业使用和生产部署。
- 再分发须保留版权声明和许可条款。
- 本材料不提供任何担保。

**第三方组件：**

所有第三方组件仍受其各自原始许可证的约束。

完整的许可条款和第三方声明请参阅 [LICENSE.txt](./LICENSE.txt)。

## 📚 引用

如果你使用了本工具包，请引用以下内容：

```
@misc{wu2026groovascore,
  title={GroovaScore: A Benchmark for Music Aesthetic Evaluation of Human-Created and AI-Generated Vocal and Instrumental Music},
  author={Xinda Wu and Haoyu Wang and Fangqing Teng and Zhiyu Cui and Chenyang Yang and Yiyuan Peng and Lifang Wang and Guobin Ma and Guochen Yu and Yuan Zhou and Jinjie Gu and Huan Wang and Pengcheng Zhu},
  year={2026},
  eprint={2612.11348},
  archivePrefix={arXiv},
  primaryClass={cs.SD},
  doi={10.48550/arXiv.2612.11348},
  url={https://arxiv.org/abs/2612.11348}
}
```
