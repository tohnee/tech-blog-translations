---
title: "inclusionAI/GroovaScore"
source: https://github.com/inclusionAI/GroovaScore/blob/main/README.md
crawled: 2026-12-22
---

# GroovaScore: A Benchmark for Music Aesthetic Evaluation of Human-Created and AI-Generated Vocal and Instrumental Music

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



## 📊 Overview

**GroovaScore** is a large-scale benchmark and evaluation toolkit for music aesthetic assessment, covering both human-created and AI-generated vocal and instrumental music.

We introduce a six-dimensional evaluation framework comprising **Lyrics, Melody, Arrangement, Singing, Mixing, and Overall**. Unlike prior acoustic-centric approaches, GroovaScore explicitly incorporates lyric quality as an independent aesthetic dimension for vocal music.

The released audio-based evaluator supports five dimensions for vocal music and four for instrumental music.

> **💡 Note**
>
> Lyric quality is evaluated separately. In our experiments, we employed **Qwen3.8-Max** in thinking mode to assess lyric quality using the lyrics alone. The complete prompt template is provided in [Appendix C of our paper](https://arxiv.org/pdf/2612.11348v2#page=19).

### 🎧 Music Aesthetic Evaluation Framework

- 📝 **Lyrics** — Evaluates lyrical quality in terms of narrative coherence, poetic rhyme, emotional expressiveness, and singability.

- 🎶 **Melody** — Evaluates the melodic line in terms of pitch contour, rhythmic flow, structural progression, and memorability.

- 🎼 **Arrangement** — Evaluates instrumental orchestration, texture layering, section transitions, and how well the accompaniment supports the main melody or lead vocal.

- 🎤 **Singing** — Evaluates vocal delivery across pitch and rhythm accuracy, breath control, articulation clarity, vocal naturalness, and timbral expressiveness.

- 🎛️ **Mixing** — Evaluates post-production audio quality, focusing on vocal-instrumental balance, dynamic control, spectral clarity, and overall sonic cleanliness.

- ⭐ **Overall** — Evaluates the holistic listening experience beyond individual aspects, judging cross-element harmony, stylistic consistency, and overall emotional impact.


### 📏 Music Aesthetic Rating Scale

Each applicable dimension is independently rated from **1.0 to 5.0** in **0.5-point increments**. Ratings reflect the perceived musical quality of each dimension within the stylistic context of the track.

| Score | Rating | General Description |
| :---: | :---: | --- |
| **5.0** | Exceptional | Outstanding quality across all key criteria, with virtually no noticeable flaws. |
| **4.0** | Very Good | Consistently high quality with only minor imperfections. |
| **3.0** | Fair | Acceptable quality with noticeable limitations or inconsistencies. |
| **2.0** | Poor | Significant weaknesses across several key criteria. |
| **1.0** | Very Poor | Severe and pervasive flaws across most key criteria. |

- **Intermediate scores** (1.5, 2.5, 3.5, and 4.5) represent quality levels between adjacent ratings.
- **Lyrics** and **Singing** are marked as **N/A** when inapplicable.
- **Overall** is independently assessed based on musical coherence, stylistic consistency, and emotional impact, without averaging the individual dimension scores.
- The 0.5-point scoring interval applies to individual annotations. Aggregated scores may have finer numerical precision.
> **💡 Note**
>
> The rating scale provides a general reference for interpreting aesthetic scores. Each dimension is assessed according to its specific criteria outlined in the Music Aesthetic Evaluation Framework above.
>


### 🎯 Experimental Results
#### 1. Track-level Music Aesthetic Evaluation Baselines
![Track-Level Music Aesthetic Evaluation Results](./assets/track-level.png)
#### 2. System-level Ranking Alignment with Human Experts
![System-Level Ranking Alignment with Human Experts](./assets/system-level.png)





## 📦 Installation

Clone the repository and install the required dependencies.

```bash
git clone https://github.com/inclusionAI/GroovaScore.git
cd GroovaScore
python -m pip install -r requirements.txt
```



## 📥 Model Checkpoints

Download the pretrained GroovaScore checkpoints from
[Hugging Face](https://huggingface.co/inclusionAI/GroovaScore/tree/main)
and place them in the `ckpt/` directory.
The evaluator also loads [OpenMuQ/MuQ-large-msd-iter](https://huggingface.co/OpenMuQ/MuQ-large-msd-iter) for audio feature extraction. An internet connection is required for the first run unless the model weights are already cached.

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
To use a custom checkpoint directory, specify `--ckpt_dir /path/to/ckpt_dir`.



## 🚀 Quick Start

GroovaScore supports the evaluation of both human-created and AI-generated music across vocal and instrumental categories.

### 🎵 Single-Track Evaluation

```bash
# Human-created vocal music
python eval.py -i /path/to/audio.mp3 -o ./results/human_vocal -s human -f vocal

# AI-generated instrumental music
python eval.py -i /path/to/audio.mp3 -o ./results/ai_instrument -s ai -f instrument
```

### 📂 Batch Evaluation

```bash
# AI-generated vocal music
python eval.py -i /path/to/audio_directory -o ./results/ai_vocal -s ai -f vocal

# Human-created instrumental music
python eval.py -i /path/to/audio_directory -o ./results/human_instrument -s human -f instrument
```

### ⚙️ Arguments

| Argument | Description | Available Values |
| --- | --- | --- |
| `-i`, `--input_path` | Input audio file, directory, or text file containing audio paths | File or directory path |
| `-o`, `--output_dir` | Directory for saving evaluation results | Directory path |
| `-s`, `--source` | Music source | `human`, `ai` |
| `-f`, `--form` | Music form | `vocal`, `instrument` |
| `--ckpt_dir` | Directory containing pretrained checkpoints | Default: `ckpt` |

**Supported audio formats:** WAV, MP3, and FLAC.

> ⚠️ **Note:** GroovaScore automatically selects the corresponding checkpoint based on `--source` and `--form`. Ensure that both arguments match the input music. For batch evaluation, all tracks must share the same source and form.


---

## 📋 OOD Test Prompts

We provide the **80 prompts** used to generate the **704 tracks** in GroovaScore's out-of-distribution (OOD) test set. In [our paper](https://arxiv.org/abs/2612.11348), we use these tracks to compare how automatic evaluators and human experts rank music generation systems.

| Prompt file | Prompts | Genres | Systems | Generated tracks |
| --- | ---: | ---: | ---: | ---: |
| [Vocal](./prompts/ood_vocal_lyric_style_prompt32.jsonl) | 32 | 8 | 13 | 416 |
| [Instrumental](./prompts/ood_ins_lyrics_style_prompt48.jsonl) | 48 | 12 | 6 | 288 |

Each JSONL file contains one prompt per line. Every prompt has a unique `id` and a `style_prompt` describing the musical style, mood, and instrumentation. Vocal prompts also include `lyrics` with section tags such as `[verse]` and `[chorus]`. The vocal set contains 16 prompts with Chinese lyrics and 16 with English lyrics.

**Vocal example**

```json
{
  "id": "Q0005",
  "lyrics": "[intro]\n[verse]\n放学后的夕阳 照进小店\n我背着书包 站在货架前\n...",
  "style_prompt": "A wistful, introspective Chinese pop ballad at 78 BPM evoking urban solitude. ..."
}
```

**Instrumental example**

```json
{
  "id": "IL001",
  "style_prompt": "Chicago blues instrumental with a late-night club feel is slow and smoky, perfect for an almost-empty bar at last call. ..."
}
```

> **Usage** — Use the prompts to generate music with your chosen system, then pass the resulting audio files to `eval.py`.


## 🙏 Acknowledgments

We sincerely thank the teams behind the following projects for their valuable contributions to music generation and evaluation research.

- **[SongBench](https://github.com/Tencent/SongBench)**
- **[SongEval](https://github.com/ASLP-lab/SongEval)**
- **[MuQ](https://github.com/tencent-ailab/MuQ)**


## 📑 License

GroovaScore is released under the **GroovaScore Academic Research License** and is available exclusively for non-commercial academic research purposes.

**Key License Terms:**
- Free for non-commercial academic research.
- Commercial use and production deployment are prohibited.
- Redistribution requires preservation of the copyright notice and license terms.
- The materials are provided without warranty.

**Third-Party Components:**

All third-party components remain subject to their respective original licenses.

Please refer to [LICENSE.txt](./LICENSE.txt) for the full license terms and third-party notices.


## 📚 Citation
If you use this toolkit, please cite the following:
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