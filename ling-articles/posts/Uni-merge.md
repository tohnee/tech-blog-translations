---
title: "inclusionAI/Uni-merge — Unified Training-Free Model Merging Toolkit & Open-Weight Checkpoints for LLMs and MLLMs"
source: https://github.com/inclusionAI/Uni-merge
crawled: 2026-12-24
---

<div align="center">

<a href="https://www.inclusion-ai.org/Uni-merge/">
  <img src="docs/assets/unimerge-banner.png" alt="Uni-merge: Fuse the Best Open LLMs & MLLMs. Zero Retraining." width="100%">
</a>

<br>

<h1>Uni-merge</h1>

<p>
  <strong>Unified Training-Free Model Merging Toolkit &amp; Open-Weight Checkpoints for LLMs and MLLMs</strong>
</p>

<p>
  <strong>🌐 English</strong> &nbsp;|&nbsp; <a href="README_ZH.md">简体中文</a>
</p>

<p>
  <a href="https://www.inclusion-ai.org/Uni-merge/"><img src="https://img.shields.io/badge/Project%20Page-Live%20Hub-0d9488?style=flat-square&logo=googlechrome&logoColor=white" alt="Project Page"></a>
  <a href="#methods"><img src="https://img.shields.io/badge/Merge%20Toolkit-17%20Baselines-4f46e5?style=flat-square&logo=pytorch&logoColor=white" alt="Merge Toolkit · 17 Baselines"></a>
  <a href="#research-benchmark"><img src="https://img.shields.io/badge/Papers-Uni--merge%20Research-b91c1c?style=flat-square&logo=arxiv&logoColor=white" alt="Papers · Uni-merge Research"></a>
  <a href="https://huggingface.co/inclusionAI/MergeBench-VL"><img src="https://img.shields.io/badge/Benchmark-MergeBench--VL-0f766e?style=flat-square&logo=huggingface&logoColor=white" alt="Benchmark · MergeBench-VL"></a>
  <a href="https://huggingface.co/collections/inclusionAI/uni-merge"><img src="https://img.shields.io/badge/HuggingFace-6%20Checkpoints-fbbf24?style=flat-square&logo=huggingface&logoColor=111827" alt="HuggingFace Collection"></a>
  <a href="#agent-auto-merge"><img src="https://img.shields.io/badge/Agent-Auto--Merge%20Skill-0ea5e9?style=flat-square" alt="Agent · Auto-Merge Skill"></a>
</p>

<p>
  <a href="#news"><strong>🔥 News</strong></a> ·
  <a href="#methods"><strong>🧰 Merge Toolkit</strong></a> ·
  <a href="#models"><strong>📦 Models</strong></a> ·
  <a href="#research-benchmark"><strong>📚 Research &amp; Benchmark</strong></a> ·
  <a href="#quick-start"><strong>⚡ Quick Start</strong></a>
</p>

</div>

---

**Uni-merge** is an open-source, training-free model merging toolkit that unifies general and vertical **LLM & MLLM** specialists into a single deployable model — **zero retraining, zero inference overhead**.

<a id="news"></a>
## 🔥 News & Releases

> Follow the latest **open-weight models**, **in-house merging algorithms**, **merging benchmarks**, and **toolkit releases** — synced with our [Project Page](https://www.inclusion-ai.org/Uni-merge/#releases).

### `2026-12`
- **📦 Models** — Released **[Domain-Mix 16-in-1](#domain-mix-16in1)** (`2B/4B/9B`, **99.33%** absorption at 9B & **101%–111%** retention) & **[General-10in1](#general-10in1)** (`2B/4B/9B`, **102.71%** absorption & **69.73%** 16K reasoning at 9B). ([🤗 HF Collection](https://huggingface.co/collections/inclusionAI/uni-merge))
- **🔬 Methods** — Open-sourced in-house **[CalibFlow](#methods)** (general anchor `λ_gen` + smooth 2-pass IRLS), **[CADS-Flow](#methods)** (lightweight specialist-only dual-subspace spectral flow), and **[ModuleFit](#methods)** (hierarchical module activation fitting, powering Domain-Mix 2B). ([Papers](#research-benchmark) for CalibFlow and ModuleFit · arXiv coming soon)
- **🧰 Toolkit & Agent** — Launched **Uni-merge Toolkit** (**17 baselines**) & **[Auto-Merge Agent](#agent-auto-merge)** ([`SKILL.md`](https://github.com/inclusionAI/Uni-merge/blob/main/skills/unimerge-auto-merge/SKILL.md) + 9-domain answer-free calibration builder).
- **🧪 Benchmark** — Released **[MergeBench-VL](https://huggingface.co/inclusionAI/MergeBench-VL)** (Apache-2.0): a standardized 6-expert suite (`Grounding / Chart / VQA / OCR / GUI / Embodied`, 18 domain + 7 general evals) for MLLM merging research — **`Qwen3.5-9B`** available now, **`Gemma-4-12B-IT`** coming soon.

<a id="capabilities"></a>
<a id="merge-toolkit"></a>
<a id="methods"></a>
## 🧰 Merge Toolkit

- **17 merging methods** — Run CalibFlow, CADS-Flow, ModuleFit, and other methods across PMB, SMB, and EMPP from one CLI.
- **LLM and MLLM merging** — Combine text and multimodal experts while keeping text-only updates out of vision layers.
- **Auto-Merge Agent** — Discover experts, audit licenses, prepare answer-free calibration data (16–256 samples per expert for CADS-Flow and CalibFlow), and plan the merge.

### Supported Merging Methods (17 Baselines)

Calibration budgets are per expert and configurable via `--samples-per-expert` (no upper limit on the number of experts, `K ≥ 2`). A dash indicates a data-free method. The optional general calibration budget for CalibFlow is independent of the per-expert budget.

| Backend | Method (`--baseline`) | Aliases | Samples / expert | Description |
| :--- | :--- | :--- | ---: | :--- |
| PMB | `mean` | — | — | Equal-weight parameter averaging. |
| PMB | `ta` | `task-arithmetic` | — | Task Arithmetic over expert updates relative to the Base. |
| PMB | `ta-svc` | `svc` | — | Task Arithmetic followed by Singular Value Calibration. |
| PMB | `mean-svc` | — | — | Weight averaging followed by Singular Value Calibration. |
| PMB | `ta-csp` | `csp` | — | Task Arithmetic with Conflict Subspace Projection. |
| PMB | `mean-csp` | — | — | Averaging with Conflict Subspace Projection. |
| PMB | `optmerge` | — | — | Compact-SVD matrix optimization of expert updates. |
| PMB | `poe-ebm` | `poe` | — | Product-of-experts energy-based merging. |
| PMB | `wudi` | — | — | Data-free task-interference reduction with matrix-level optimization. |
| SMB | `regmean` | — | 256 | Activation-Gram regression with a closed-form solve. |
| SMB | `esm` | — | 32 | Essential Subspace Merging using activation displacement. |
| SMB | `regmean-plusplus` | `regmean++` | 256 | Sequential blockwise regression using the merged prefix. |
| SMB | **`modulefit`** | `module-fit` | 256 | Hierarchical linear, attention, FFN, and block fitting with an FP64 linear solve. [Paper](#research-benchmark) |
| SMB | **`cads-flow`** | `cads`, `cads-step1` | 16–256 (default 256) | Conflict-aware dual-subspace spectral flow with one solve. [Paper](#research-benchmark) |
| SMB | **`cads-flow-irls`** | `cads-irls` | 16–256 (default 256) | Two-pass spectral flow with functional-residual reweighting. |
| SMB | **`calibflow`** | `cads-flow-v2` | 16–256 (default 256) | General-anchor regularization (λ_gen) and two-pass smooth-tanh IRLS with a frozen Base carrier. [Paper](#research-benchmark) |
| EMPP | `expert-merging-plus` | `empp`, `em++`, `expert-merging++` | 10 | Two-stage teacher–student hidden-state and output alignment. |

CalibFlow extends CADS-Flow-IRLS with a general-domain Gram regularizer whose target update is zero relative to the Base. A pilot spectral solve estimates specialist functional residuals. Robust, bounded smooth-tanh weights then determine a second solve. The frozen activation carrier makes it possible to reuse verified Gram statistics across runs with different solver settings. The default `lambda_gen` is 0, and a positive value requires an independent general-domain calibration source.

<details><summary><strong>🗂️ Repository Structure</strong></summary>

```text
Uni-merge/
|-- backends/
|   |-- pmb/                  # Parameter-space merging and WUDI
|   |-- smb/                  # Sample-dependent merging and RegMean
|   |   |-- smb/               # CADS-Flow, CalibFlow, ModuleFit, and others
|   |   |-- regmean/           # Layer-partitioned RegMean
|   |   `-- tests/
|   `-- empp/                 # Expert Merging++ and tests
|-- configs/
|   |-- launcher.json         # Default seed and calibration budgets
|   |-- with-vision/          # 17 full-modality scope presets
|   `-- without-vision/       # 17 language-only scope presets
|-- core/
|   |-- baseline.py           # Planning and backend orchestration
|   |-- parameter_scope.py    # Declarative parameter selection
|   `-- checkpoint_audit/     # Safetensors and tokenizer audits
|-- docs/
|   |-- CALIBRATION_DATA.md   # Public registry and private data guide
|   `-- index.html            # Bilingual project page and Expert Radar
|-- scripts/
|   |-- prepare_calib.py      # Build and validate answer-free packs
|   |-- auto_merge.py         # Discover, audit, plan and run
|   |-- merge.py              # Unified command-line launcher
|   |-- check_dependencies.py # Structural and runtime checks
|   `-- run_tests.py          # Unified test runner
|-- skills/unimerge-auto-merge/SKILL.md  # Portable agent workflow
|-- tests/                    # Interface, solver, and integration tests
|-- LEGAL.md
`-- LICENSE
```

</details>

<details><summary><strong>🎛️ Parameter Scope Customization &amp; Output Artifacts</strong></summary>

**Parameter scope customization**

The 34 preset files under `configs/with-vision/` and `configs/without-vision/` specify tensor treatment independently for each method. Copy a preset to customize it, then pass its absolute path or a directory of per-method JSON files to `--parameter-scope`.

For example, a language-only CalibFlow scope can be declared as follows.

```json
{
  "schema_version": 1,
  "baseline": "calibflow",
  "include_regex": [".*"],
  "exclude_regex": ["^(?:model\\.)?visual\\..*"],
  "exclude_prefixes": ["mtp."],
  "solver_ndim": 2,
  "expert_mean_keys": [
    "model.language_model.embed_tokens.weight",
    "lm_head.weight"
  ],
  "non_solver_policy": "mean_delta",
  "excluded_policy": "base",
  "solve_external_tables": true,
  "cads_visual_policy": "exclude_text_only"
}
```

The include and exclude expressions select eligible tensors. `solver_ndim` specifies matrix-valued solver inputs. `expert_mean_keys` selects equal-weight averaging for designated tables. `non_solver_policy` defines the treatment of other selected tensors, while `excluded_policy` preserves excluded Base parameters. Additional method-specific settings include `modulefit_blocks`, `modulefit_stages`, and `compact_svd`.

Inspect the tensor manifest without loading model weights:

```bash
python core/parameter_scope.py \
  --base /abs/path/to/Base-Model \
  --baseline calibflow \
  --parameter-scope without-vision \
  --output /abs/path/to/scope-manifest.json
```

**Output Artifacts**

A successful merge produces a checkpoint directory compatible with Hugging Face containing `safetensors` weights, the shard index when applicable, and Base model, tokenizer, and processor configuration files. The checkpoint is ready for downstream inference and evaluation in compatible runtimes.

The launcher retains audit and execution records under `<output-parent>/records/merge-<baseline>-*/`, or under `MERGE_RECORDS_ROOT` when configured. Records include the request, resolved configuration, logs, calibration selection where applicable, delivery receipt, and completion marker. SMB methods with blockwise solvers also export `merge_manifest.json` with per-tensor actions, calibration role participation, numerical diagnostics, and file checksums. CalibFlow records general-anchor and reweighting diagnostics and Gram cache hit/miss counts.

</details>

<a id="models"></a>
## 📦 Released Checkpoints

> [!TIP]
> **Which series should I use?** Choose **[Domain-Mix 16-in-1](#domain-mix-16in1)** for broadest General + Vertical coverage (10 general + 6 medical/e-commerce/embodied/multilingual specialists), or **[General-10in1](#general-10in1)** for peak general reasoning (`69.73%` 16K avg at 9B) and general retention (`113.73%` at 4B).

<a id="domain-mix-16in1"></a>
### 🚀 UniMerge Domain-Mix 16-in-1 Series (Flagship · General + Vertical)

| Model | Base | Method | Common-8 Retention | LLM Gen | LLM Vert | MLLM Gen | MLLM Vert | Overall Absorption | 16K Reasoning 3-Bench Avg |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [UniMerge 9B DomainMix-16in1](https://huggingface.co/inclusionAI/Uni-Merge-Qwen3.5-9B-DomainMix-16in1) | Qwen3.5-9B | CalibFlow (λ_gen=1.0, 2-Pass) | 101.15% | 99.73% | 100.19% | 98.76% | 98.92% | 99.33% | 59.63% |
| [UniMerge 4B DomainMix-16in1](https://huggingface.co/inclusionAI/Uni-Merge-Qwen3.5-4B-DomainMix-16in1) | Qwen3.5-4B | CADS-Flow | 110.62% | 94.11% | 106.71% | 94.77% | 105.66% | 98.35% | 54.30% |
| [UniMerge 2B DomainMix-16in1](https://huggingface.co/inclusionAI/Uni-Merge-Qwen3.5-2B-DomainMix-16in1) | Qwen3.5-2B | ModuleFit | 105.48% | 91.52% | 90.37% | 78.18% | 98.90% | 91.47% | 30.91% |

<a id="general-10in1"></a>
### ✨ UniMerge General-10in1 Series (Recommended · General)

| Model | Base | Common-8 Retention | LLM Absorption | MLLM Absorption | Overall Absorption | 16K Reasoning 3-Bench Avg |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| [UniMerge 9B](https://huggingface.co/inclusionAI/Uni-Merge-Qwen3.5-9B-General-10in1) | Qwen3.5-9B | 101.62% | 108.81% | 98.64% | 102.71% | 69.73% |
| [UniMerge 4B](https://huggingface.co/inclusionAI/Uni-Merge-Qwen3.5-4B-General-10in1) | Qwen3.5-4B | 113.73% | 94.92% | 96.03% | 95.47% | 57.06% |
| [UniMerge 2B](https://huggingface.co/inclusionAI/Uni-Merge-Qwen3.5-2B-General-10in1) | Qwen3.5-2B | 104.91% | 94.76% | 90.64% | 93.39% | 40.04% |

> Full benchmark breakdowns, specialist rosters, metric definitions, and upstream license terms (`Apache-2.0` for `9B`/`2B`; `4B` carries upstream Modified OpenRAIL-M restrictions) are detailed on each [HuggingFace model card](https://huggingface.co/collections/inclusionAI/uni-merge) and our [Project Page](https://www.inclusion-ai.org/Uni-merge/#evaluation).

<a id="research-benchmark"></a>
## 📚 Research & Merging Benchmark

### 📄 Research Papers

<!-- TODO: CalibFlow arXiv pending (submit/8569908): https://arxiv.org/submit/8569908/view -->
<!-- TODO: ModuleFit arXiv link pending -->

| Paper / Method | Core Contribution | Toolkit Flag (`--baseline`) | Paper | Status |
| :--- | :--- | :--- | :--- | :--- |
| **CalibFlow** *(incl. CADS-Flow)* | General-anchor spectral flow (`λ_gen`) and two-pass smooth-tanh IRLS with a frozen Base carrier for unified LLM and MLLM merging | `calibflow`, `cads-flow` | *arXiv (Coming Soon)* | Preprint Pending |
| **ModuleFit** | Hierarchical activation fitting for linear layers, attention, FFNs, and whole blocks with an FP64 solve | `modulefit` | *Paper (Coming Soon)* | In Preparation |

*All upcoming in-house model merging papers from our team will be listed here and natively integrated into Uni-merge.*

<a id="mergebench-vl"></a>
### 🧪 MergeBench-VL: Standardized Expert Suite for MLLM Merging Research

For each backbone, MergeBench-VL provides six specialist checkpoints fine-tuned from the same base model, one per multimodal domain. Reproducible baselines on **18 domain benchmarks and 7 general benchmarks** let researchers compare merging methods with the same experts and measure how well each method preserves general capabilities.

| Foundation Backbone | 6-Domain Experts | 18-Bench Avg (`Base → Expert`) | Status & Links |
| :--- | :--- | ---: | :--- |
| **Qwen3.5-9B** | Grounding · Chart · VQA · OCR · GUI · Embodied | `68.89 → 80.85` (`+11.96`) | **Available Now** · [6 Experts ↗](https://huggingface.co/inclusionAI/MergeBench-VL/tree/main/experts/Qwen3.5-9B) · [Per-Bench CSVs ↗](https://huggingface.co/inclusionAI/MergeBench-VL/blob/main/results/README.md) |
| **Gemma-4-12B-IT** | Grounding · Chart · VQA · OCR · GUI · Embodied | `55.10 → 68.70` (`+13.60`) | **Coming Soon** |

Use the six experts from [HF Hub: inclusionAI/MergeBench-VL](https://huggingface.co/inclusionAI/MergeBench-VL) (Apache-2.0) directly with [Uni-merge’s 17 baselines](#methods) for fair, reproducible comparisons.

<a id="quick-start"></a>
## ⚡ Quick Start

<a id="installation"></a>
### 1. Environment & Installation

#### Supported Environment Matrix

| Component | Requirement / Recommendation | Notes |
| :--- | :--- | :--- |
| **OS & Python** | Linux (Ubuntu 20.04/22.04+), **Python 3.10–3.12** (3.12 recommended) | Standard CUDA Linux environment |
| **PyTorch & CUDA** | **PyTorch `>= 2.4`** with **CUDA 12.1 / 12.4** | Install CUDA-matched `torch` first; preserve host `torch` when installing requirements |
| **Core Runtime** | **`transformers==5.5.4`** (`requirements.txt`) | Required by the native SMB runtime (verified by `check_dependencies.py`) |
| **Optional Acceleration & Serving** | `flash-linear-attention` (`fla`), `vllm>=0.18.0` | `fla` accelerates linear-attention layers (recommended for `ModuleFit`); `vllm` is for post-merge serving. `scripts/prepare_calib.py` needs only Python stdlib + `Pillow` (no `datasets` package required). |

#### Step-by-Step Setup & Self-Check

```bash
# 1. Create a clean Python 3.12 environment (skip if reusing an existing CUDA PyTorch env)
conda create -n unimerge python=3.12 -y
conda activate unimerge

# 2. Install CUDA-enabled PyTorch matching your GPU driver (example: CUDA 12.4)
pip install torch --index-url https://download.pytorch.org/whl/cu124

# 3. Clone Uni-merge and install toolkit dependencies (preserving host torch)
git clone https://github.com/inclusionAI/Uni-merge.git
cd Uni-merge
pip install -r requirements.txt

# (Optional) Linear-attention acceleration (recommended for ModuleFit) & vLLM serving
# pip install flash-linear-attention
# pip install "vllm>=0.18.0"

# 4. Verify package integrity, runtime readiness, and unit tests
python core/baseline.py verify-package
python scripts/check_dependencies.py --strict-runtime
python scripts/run_tests.py
```

`check_dependencies.py` validates all 34 baseline/scope plans, Python syntax, and runtime imports (`--strict-runtime` enforces `transformers==5.5.4` and runtime model-class availability; omit it on CPU-only machines to run structural checks only). Use `--report /abs/path/report.json` to choose a custom report path, and `run_tests.py --require-full` for full runtime validation.

<details><summary><strong>💻 Hardware, VRAM &amp; Troubleshooting</strong></summary>

| Method Family | Typical GPU Requirement (`2B / 4B / 9B`) | Disk & Scratch Notes |
| :--- | :--- | :--- |
| **`WUDI` / `OptMerge`** *(Data-free)* | 1 × 24 GB GPU covers `2B / 4B / 9B` | Reserve ~`(K + 2) × model_size` for `K` experts + Base + merged export |
| **`CADS-Flow` / `CalibFlow`** *(Recommended)* | 1 × 24 GB for `2B / 4B`; 1 × 40–80 GB or multi-GPU (`--gpus 0,1,2,3`) for `9B` (minutes for 10–16 experts) | Same as above; if using `--cads-gram-cache` for multi-`λ` sweeps, point it to local fast scratch (e.g., `/tmp`) and remove it afterward |
| **`ModuleFit`** *(Hierarchical fitting)* | Higher activation & solve memory; multi-GPU 80 GB class recommended for `9B` | Install `flash-linear-attention` for faster forward passes |

> **Quick troubleshooting**:
> - If native model-class import fails, verify `python -c "import transformers; print(transformers.__version__)"` prints **`5.5.4`**.
> - Always append `--dry-run` on a new expert pool to validate checkpoint compatibility, visual policies, and calibration counts before loading model weights onto GPUs.

</details>

<a id="agent-auto-merge"></a>
### 2. Auto-Merge Agent (No Calibration Data Yet?)

> 🧩 **Portable Agent Skill**: [`skills/unimerge-auto-merge/SKILL.md`](https://github.com/inclusionAI/Uni-merge/blob/main/skills/unimerge-auto-merge/SKILL.md) &nbsp;·&nbsp; 📊 **Calibration Data Guide**: [`docs/CALIBRATION_DATA.md`](https://github.com/inclusionAI/Uni-merge/blob/main/docs/CALIBRATION_DATA.md)

- **Goal**: Automate the most tedious parts of multi-expert merging — discovering compatible same-base specialists, auditing upstream licenses, sourcing strictly answer-free calibration data, and assembling runnable merge commands.
- **Outcome**: Give any coding agent (Antigravity / Claude Code / Codex / OpenClaw) your target Base and specialist focus, and it outputs a verified **license audit**, validated **`train`-only calibration JSONLs** (for `CalibFlow`, `CADS-Flow`, `ModuleFit`, `RegMean++`, etc.), and a preflighted `--dry-run` merge plan ready to execute.

**1. Auto-build or validate answer-free calibration data.** Build from the 9 built-in domains + `general_anchor`, supply your own JSONLs (`--dataset ROLE=/abs/path.jsonl`), or let the Agent source tailored `train`-only datasets via our [6-angle protocol](https://github.com/inclusionAI/Uni-merge/blob/main/docs/CALIBRATION_DATA.md#6-angle-expert-data-sourcing-protocol):

```bash
python scripts/prepare_calib.py --domains all --samples 256 --out ./calib_data
python scripts/prepare_calib.py --validate ./calib_data/*.jsonl --min-samples 256 --strict-answer-free
```

**2. Discover specialists & audit upstream licenses.** Review suggested methods, roles, license status, and download steps before running:

```bash
python scripts/auto_merge.py discover --base Qwen3.5-9B --license-allow apache-2.0,mit --limit 5
python scripts/auto_merge.py plan --base Qwen/Qwen3.5-9B \
  --expert ocr=OpenTensorLab/Qwen3.5-9B-Signature --expert code=Tesslate/OmniCoder-9B \
  --calib-dir ./calib_data --gpus 0,1,2,3 --output ./outputs/merged/model --write-plan plan.md
```

Replan with local paths after downloading (`--prepare-calib` auto-fills missing packs, `--run-dry-run` preflights with zero GPU load, and only `--execute` runs the real merge).

**3. Copy-and-run Agent prompt.** Hand [`skills/unimerge-auto-merge/SKILL.md`](https://github.com/inclusionAI/Uni-merge/blob/main/skills/unimerge-auto-merge/SKILL.md) to your agent with the bracketed fields filled in:

```markdown
Follow `skills/unimerge-auto-merge/SKILL.md` and `docs/CALIBRATION_DATA.md` in Uni-merge.
- Shared Base: `[HF repo or /abs/path/to/base]`
- Specialists & Focus:
  1. `ocr` = `[HF repo or /abs/path]` (Focus: `[high-res document & table OCR]`)
  2. `gui` = `[HF repo or /abs/path]` (Focus: `[desktop & web UI element grounding]`)
  3. `code` = `[HF repo or /abs/path]` (Focus: `[Python/C++ coding]`)
- Data Mode: `[Auto-source public train splits / Use my local ROLE=/abs/path.jsonl + auto-source rest]`
- Method & GPUs: `[calibflow (--lambda-gen 1.0) / cads-flow]`, `[16-256, default 256]` samples/expert, GPUs `[0,1,2,3]`, output `[/abs/path/to/output/model]`

Profile each specialist & audit upstream licenses, source strictly answer-free `train`-only calibration JSONLs matching each expert's focus (plus `general_anchor.jsonl` for CalibFlow), show an Expert Data Selection & Anti-Leakage Table, validate with `--strict-answer-free`, and stop after `scripts/merge.py --dry-run` for review.
```

### 3. Direct CLI Examples (Examples 1–4)

Supply a shared Base checkpoint, at least two distinct expert checkpoint directories (`K ≥ 2`, unrestricted), and a new output directory using absolute paths. Append `--dry-run` to validate inputs and scope plans before loading model weights.

#### Command-line options

| Option | Purpose |
| :--- | :--- |
| `--baseline` | Required method name or alias from the 17-baseline table above. |
| `--base` | Required path to the shared Base checkpoint. |
| `--expert NAME=PATH` | Required at least twice (`K ≥ 2`). Associates a unique role with an expert checkpoint. |
| `--dataset NAME=PATH`, `--data` | Per-expert calibration JSONL for sample-dependent methods. |
| `--samples-per-expert N` | Override the default per-expert calibration budget (`16–256`, default `256` for CADS/CalibFlow). |
| `--parameter-scope` | **Whether vision modules are merged at all**: `with-vision` (default, merges vision + language), `without-vision` (locks Base vision tower untouched; language only), or a custom scope path. |
| `--visual-policy` | **Who updates vision modules** *(only active under `with-vision`)*: `exclude_text_only` (default — excludes text-only LLM experts from vision merging so they never degrade the vision tower), `include_all` (all experts merge vision), or `freeze_base` (keep Base vision). |
| `--lambda-gen FLOAT` | CalibFlow general-anchor strength (default `0`; recommended `1.0` with `--general-data`). |
| `--general-data PATH` | CalibFlow general-domain calibration JSONL. Required when `--lambda-gen > 0`. |
| `--general-samples N` | CalibFlow general-domain calibration budget (default `256`). |
| `--gpus` | Required comma-separated physical GPU IDs, e.g. `0,1,2,3`. |
| `--output` | Required new absolute directory for the merged checkpoint. |
| `--dry-run` | Print the validated input and scope plan without loading model weights. |

> **Scope vs. visual policy in one sentence**: `--parameter-scope` decides **whether to touch vision layers** (`with-vision` vs `without-vision`); `--visual-policy` decides **which experts may update vision layers** when merging mixed LLM + MLLM pools (`exclude_text_only` prevents text-only experts from polluting vision weights). Run `python scripts/merge.py --help` for advanced solver flags.

<a id="example-1-cads-flow-10-in-1-general-merge"></a>
#### Example 1. CADS-Flow *(Recommended · Lightweight Specialist-Only Merge)*

- **Models**: 1 shared Base + any K ≥ 2 compatible specialists (LLM / MLLM; 10-expert loop shown below).
- **Data**: Answer-free specialist JSONLs, 16–256 samples/expert (default 256; 192 for `General-10in1`).
- **Data Source**: Bring your own JSONLs, ask [Auto-Merge Agent](#agent-auto-merge) ([SKILL.md](https://github.com/inclusionAI/Uni-merge/blob/main/skills/unimerge-auto-merge/SKILL.md)) to fetch and validate them, or run `python scripts/prepare_calib.py --domains ocr,gui,code,reasoning --samples 256 --out ./calib`.
- **Scope**: Full-parameter merging (vision + language, `with-vision`; vision layers use multimodal experts only via `exclude_text_only`).

```bash
# Bash: replace these role labels with your expert roles (any K >= 2).
roles=(expert01 expert02 expert03 expert04 expert05 expert06 expert07 expert08 expert09 expert10)
args=()
for role in "${roles[@]}"; do
  args+=(--expert "${role}=/abs/path/to/experts/${role}")
  args+=(--dataset "${role}=/abs/path/to/calibration/${role}.jsonl")
done

python scripts/merge.py \
  --baseline cads-flow \
  --parameter-scope with-vision \
  --visual-policy exclude_text_only \
  --base /abs/path/to/Base-Model \
  "${args[@]}" \
  --gpus 0,1,2,3,4,5,6,7 \
  --output /abs/path/to/outputs/cads-flow/model
```

<a id="example-2-calibflow-with-a-general-anchor"></a>
#### Example 2. CalibFlow *(Recommended Flagship · Specialist + General Anchor)*

- **Models**: 1 shared Base + any K ≥ 2 compatible specialists (LLM / MLLM).
- **Data**: ① Specialist answer-free JSONLs (16–256/expert, default 256) + ② General anchor `--general-data` (16–256, default 256, mixed text + multimodal).
- **Data Source**: Bring your own JSONLs, ask [Auto-Merge Agent](#agent-auto-merge) ([SKILL.md](https://github.com/inclusionAI/Uni-merge/blob/main/skills/unimerge-auto-merge/SKILL.md)) to fetch and validate them, or run `python scripts/prepare_calib.py --domains ocr,reasoning,general_anchor --samples 256 --out ./calib`.
- **Scope**: Full-parameter merging (vision + language, `with-vision`; vision layers use multimodal experts only via `exclude_text_only`).

```bash
python scripts/merge.py \
  --baseline calibflow \
  --parameter-scope with-vision \
  --visual-policy exclude_text_only \
  --base /abs/path/to/Base-Model \
  --expert ocr=/abs/path/to/expert-ocr \
  --expert math=/abs/path/to/expert-math \
  --dataset ocr=/abs/path/to/ocr-calib.jsonl \
  --dataset math=/abs/path/to/math-calib.jsonl \
  --lambda-gen 1.0 \
  --general-data /abs/path/to/general-anchor.jsonl \
  --general-samples 256 \
  --gpus 0,1,2,3 \
  --output /abs/path/to/outputs/calibflow/model
```

> Uses frozen Base activation carrier + 2-pass `smooth_tanh` IRLS by default. For multi-`λ` sweeps on the same pool, pass `--cads-gram-cache /tmp/gram_cache` to reuse verified Gram matrices.

<a id="example-3-modulefit-baseline"></a>
#### Example 3. ModuleFit *(In-House · Hierarchical Activation Fitting)*

- **Models**: 1 shared Base + any K ≥ 2 compatible specialists (LLM / MLLM).
- **Data**: Answer-free specialist JSONLs, 256 samples/expert.
- **Data Source**: Bring your own JSONLs, ask [Auto-Merge Agent](#agent-auto-merge) ([SKILL.md](https://github.com/inclusionAI/Uni-merge/blob/main/skills/unimerge-auto-merge/SKILL.md)) to fetch and validate them, or run `python scripts/prepare_calib.py --domains ocr,reasoning --samples 256 --out ./calib`.
- **Scope**: Full-parameter merging (vision + language, `with-vision`; vision layers use multimodal experts only via `exclude_text_only`).

```bash
python scripts/merge.py \
  --baseline modulefit \
  --parameter-scope with-vision \
  --visual-policy exclude_text_only \
  --base /abs/path/to/Base-Model \
  --expert ocr=/abs/path/to/expert-ocr \
  --expert math=/abs/path/to/expert-math \
  --dataset ocr=/abs/path/to/ocr-calib.jsonl \
  --dataset math=/abs/path/to/math-calib.jsonl \
  --gpus 0,1,2,3 \
  --output /abs/path/to/outputs/modulefit/model
```

> In-house hierarchical activation-fitting method (powers our Domain-Mix 16-in-1 2B checkpoint; higher VRAM & runtime than closed-form spectral flow — prefer **CADS-Flow** or **CalibFlow** first for fast multi-expert merges).

<a id="example-4-wudi-data-free"></a>
#### Example 4. WUDI *(Data-Free · Full-Parameter Vision + Language)*

- **Models**: 1 shared Base + any K ≥ 2 compatible specialists (LLM / MLLM).
- **Data**: None · Data-Free (0 calibration files required).
- **Data Source**: No data required (optionally call [Auto-Merge Agent](#agent-auto-merge) ([SKILL.md](https://github.com/inclusionAI/Uni-merge/blob/main/skills/unimerge-auto-merge/SKILL.md)) to discover same-base experts & audit licenses).
- **Scope**: Full-parameter merging (vision + language, `with-vision`; switch to `without-vision` to lock Base vision for text-only pools).

```bash
python scripts/merge.py \
  --baseline wudi \
  --parameter-scope with-vision \
  --base /abs/path/to/Base-Model \
  --expert ocr=/abs/path/to/expert-ocr \
  --expert math=/abs/path/to/expert-math \
  --gpus 0,1,2,3 \
  --output /abs/path/to/outputs/wudi/model
```

> Merges full vision + language parameters (same `with-vision` scope used in our published benchmarks). For language-only experts (keeping Base vision untouched), switch to `--parameter-scope without-vision`; swap `--baseline optmerge` for OptMerge (also data-free).

<details><summary><strong>📄 Calibration JSONL Data Format</strong></summary>

Each calibration file is a UTF-8 JSONL file with one JSON object per line. Supported forms include text questions, multimodal questions with local absolute image paths, and chat records.

```jsonl
{"question": "Explain how binary search works.", "images": []}
{"question": "<image>\nWhat does this chart show?", "images": ["/abs/path/to/chart.png"]}
{"messages": [{"role": "system", "content": "You are a helpful assistant."}, {"role": "user", "content": "<image>\nRead the text in this image."}], "images": ["/abs/path/to/document.png"]}
```

The `query` field is also accepted for question-style records. If present, image placeholders must match the image list. The parser uses the optional system instruction, the first user prompt, and images. Assistant turns and reference fields such as `answer` and `response` are ignored. Supply at least the requested number of usable examples per expert and, for CalibFlow with a general source, the requested number of general examples. Calibration uses deterministic sampling without replacement with default seed 42.

</details>

<a id="citation"></a>
## 📝 Citation

If you use Uni-merge or the MergeBench-VL expert suite, please cite the corresponding resource below. For method-specific research, please also cite the relevant [paper](#research-benchmark) once published.

```bibtex
@misc{unimerge2026,
  title = {{Uni-merge}: Unified Training-Free Model Merging Toolkit for {LLMs} and {MLLMs}},
  year  = {2026},
  url   = {https://github.com/inclusionAI/Uni-merge}
}
```

```bibtex
@misc{mergebenchvl2026,
  title = {{MergeBench-VL}: Standardized Expert Suite for {MLLM} Merging Research},
  year  = {2026},
  url   = {https://huggingface.co/inclusionAI/MergeBench-VL}
}
```

We will add official BibTeX entries for **CalibFlow** and **ModuleFit** as soon as each paper appears on arXiv.

<!-- TODO: Add official CalibFlow BibTeX upon publication (submit/8569908). -->
<!-- TODO: Add official ModuleFit BibTeX upon publication. -->

## 🙏 Acknowledgements

Uni-merge builds on the model merging literature and the open-source PyTorch, Hugging Face Transformers, Safetensors, and Qwen ecosystems. We thank the authors of the merging methods integrated here. Original method references and implementation provenance are recorded in the backend `UPSTREAM.json` files.

## 📄 License

The Uni-merge toolkit is released under the [Apache License 2.0](https://github.com/inclusionAI/Uni-merge/blob/main/LICENSE). See [LEGAL.md](https://github.com/inclusionAI/Uni-merge/blob/main/LEGAL.md) for the accompanying legal notice.
