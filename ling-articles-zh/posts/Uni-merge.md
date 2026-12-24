---
title: "inclusionAI/Uni-merge — 面向 LLM 与 MLLM 的统一免训练模型合并工具包及开放权重检查点"
title_en: "inclusionAI/Uni-merge — Unified Training-Free Model Merging Toolkit & Open-Weight Checkpoints for LLMs and MLLMs"
source: https://github.com/inclusionAI/Uni-merge
crawled: 2026-12-24
translated: 2026-12-24
---

<div align="center">

<a href="https://www.inclusion-ai.org/Uni-merge/">
  <img src="docs/assets/unimerge-banner.png" alt="Uni-merge：融合最优开源 LLM 与 MLLM，零重训练。" width="100%">
</a>

<br>

<h1>Uni-merge</h1>

<p>
  <strong>面向 LLM 与 MLLM 的统一免训练模型合并工具包及开放权重检查点</strong>
</p>

<p>
  <strong>🌐 English</strong> &nbsp;|&nbsp; <a href="README_ZH.md">简体中文</a>
</p>

<p>
  <a href="https://www.inclusion-ai.org/Uni-merge/"><img src="https://img.shields.io/badge/Project%20Page-Live%20Hub-0d9488?style=flat-square&logo=googlechrome&logoColor=white" alt="Project Page"></a>
  <a href="#方法"><img src="https://img.shields.io/badge/Merge%20Toolkit-17%20Baselines-4f46e5?style=flat-square&logo=pytorch&logoColor=white" alt="Merge Toolkit · 17 Baselines"></a>
  <a href="#研究与基准"><img src="https://img.shields.io/badge/Papers-Uni--merge%20Research-b91c1c?style=flat-square&logo=arxiv&logoColor=white" alt="Papers · Uni-merge Research"></a>
  <a href="https://huggingface.co/inclusionAI/MergeBench-VL"><img src="https://img.shields.io/badge/Benchmark-MergeBench--VL-0f766e?style=flat-square&logo=huggingface&logoColor=white" alt="Benchmark · MergeBench-VL"></a>
  <a href="https://huggingface.co/collections/inclusionAI/uni-merge"><img src="https://img.shields.io/badge/HuggingFace-6%20Checkpoints-fbbf24?style=flat-square&logo=huggingface&logoColor=111827" alt="HuggingFace Collection"></a>
  <a href="#智能体自动合并"><img src="https://img.shields.io/badge/Agent-Auto--Merge%20Skill-0ea5e9?style=flat-square" alt="Agent · Auto-Merge Skill"></a>
</p>

<p>
  <a href="#新闻"><strong>🔥 新闻</strong></a> ·
  <a href="#合并工具包"><strong>🧰 合并工具包</strong></a> ·
  <a href="#模型"><strong>📦 模型</strong></a> ·
  <a href="#研究与基准"><strong>📚 研究与基准</strong></a> ·
  <a href="#快速开始"><strong>⚡ 快速开始</strong></a>
</p>

</div>

> 原文：[inclusionAI/Uni-merge — Unified Training-Free Model Merging Toolkit & Open-Weight Checkpoints for LLMs and MLLMs](https://github.com/inclusionAI/Uni-merge) · 蚂蚁集团 InclusionAI

---

**Uni-merge** 是一个开源的免训练模型合并工具包，能把通用与垂直领域的 **LLM 和 MLLM** 专家模型统一成一个可部署的模型——**零重训练、零推理开销**。

<a id="新闻"></a>
## 🔥 新闻与发布

> 跟踪我们最新的**开放权重模型**、**自研合并算法**、**合并基准**与**工具包发布**——与[项目主页](https://www.inclusion-ai.org/Uni-merge/#releases)同步。

### `2026-12`
- **📦 模型** — 发布了 **[Domain-Mix 16-in-1](#domain-mix-16in1)**（`2B/4B/9B`，9B 上 **99.33%** 吸收率与 **101%–111%** 保留率）和 **[General-10in1](#general-10in1)**（`2B/4B/9B`，9B 上 **102.71%** 吸收率与 **69.73%** 的 16K 推理成绩）。（[🤗 HF 合集](https://huggingface.co/collections/inclusionAI/uni-merge)）
- **🔬 方法** — 开源了自研的 **[CalibFlow](#方法)**（通用锚点 `λ_gen` + 平滑两遍 IRLS）、**[CADS-Flow](#方法)**（轻量级仅专家双子空间谱流）与 **[ModuleFit](#方法)**（分层模块激活拟合，支撑 Domain-Mix 2B）。（CalibFlow 与 ModuleFit 的[论文](#研究与基准) · arXiv 即将发布）
- **🧰 工具包与智能体** — 发布了 **Uni-merge 工具包**（**17 个基线方法**）与 **[Auto-Merge 智能体](#智能体自动合并)**（[`SKILL.md`](https://github.com/inclusionAI/Uni-merge/blob/main/skills/unimerge-auto-merge/SKILL.md) + 9 领域免答案校准数据构建器）。
- **🧪 基准** — 发布了 **[MergeBench-VL](https://huggingface.co/inclusionAI/MergeBench-VL)**（Apache-2.0）：面向 MLLM 合并研究的标准化 6 专家套件（`Grounding / Chart / VQA / OCR / GUI / Embodied`，18 项领域 + 7 项通用评测）——**`Qwen3.5-9B`** 现已可用，**`Gemma-4-12B-IT`** 即将发布。

<a id="能力"></a>
<a id="合并工具包"></a>
<a id="方法"></a>
## 🧰 合并工具包

- **17 种合并方法** — 通过一个 CLI 运行 PMB、SMB、EMPP 三类后端下的 CalibFlow、CADS-Flow、ModuleFit 及其他方法。
- **LLM 与 MLLM 合并** — 合并文本与多模态专家，同时避免纯文本更新进入视觉层。
- **Auto-Merge 智能体** — 发现专家、审计许可证、准备免答案校准数据（CADS-Flow 与 CalibFlow 每专家 16–256 条样本），并规划合并。

### 支持的合并方法（17 个基线）

校准预算按专家计，可通过 `--samples-per-expert` 配置（专家数量无上限，`K ≥ 2`）。短横线表示免数据方法。CalibFlow 可选的通用校准预算与逐专家预算相互独立。

| 后端 | 方法（`--baseline`） | 别名 | 每专家样本数 | 说明 |
| :--- | :--- | :--- | ---: | :--- |
| PMB | `mean` | — | — | 等权参数平均。 |
| PMB | `ta` | `task-arithmetic` | — | 在相对 Base 的专家更新上做 Task Arithmetic。 |
| PMB | `ta-svc` | `svc` | — | Task Arithmetic 后接奇异值校准。 |
| PMB | `mean-svc` | — | — | 权重平均后接奇异值校准。 |
| PMB | `ta-csp` | `csp` | — | 带冲突子空间投影的 Task Arithmetic。 |
| PMB | `mean-csp` | — | — | 带冲突子空间投影的权重平均。 |
| PMB | `optmerge` | — | — | 对专家更新做 Compact-SVD 矩阵优化。 |
| PMB | `poe-ebm` | `poe` | — | 基于能量的专家乘积（product-of-experts）合并。 |
| PMB | `wudi` | — | — | 免数据，以矩阵级优化降低任务间干扰。 |
| SMB | `regmean` | — | 256 | 激活 Gram 回归，闭式求解。 |
| SMB | `esm` | — | 32 | 基于激活位移的本质子空间合并（Essential Subspace Merging）。 |
| SMB | `regmean-plusplus` | `regmean++` | 256 | 使用已合并前缀的逐块序贯回归。 |
| SMB | **`modulefit`** | `module-fit` | 256 | 分层线性层、注意力、FFN 与整块拟合，FP64 线性求解。[论文](#研究与基准) |
| SMB | **`cads-flow`** | `cads`, `cads-step1` | 16–256（默认 256） | 一次求解的冲突感知双子空间谱流。[论文](#研究与基准) |
| SMB | **`cads-flow-irls`** | `cads-irls` | 16–256（默认 256） | 带函数残差加权的两遍谱流。 |
| SMB | **`calibflow`** | `cads-flow-v2` | 16–256（默认 256） | 通用锚点正则（λ_gen）与冻结 Base 载体的两遍 smooth-tanh IRLS。[论文](#研究与基准) |
| EMPP | `expert-merging-plus` | `empp`, `em++`, `expert-merging++` | 10 | 两阶段教师–学生隐状态与输出对齐。 |

CalibFlow 在 CADS-Flow-IRLS 之上加入了一个通用域 Gram 正则项，其相对 Base 的目标更新为零。先做一次试验性谱求解来估计专家的函数残差，随后由鲁棒、有界的 smooth-tanh 权重决定第二次求解。冻结的激活载体使得在不同求解器设置的多次运行之间可以复用已验证的 Gram 统计量。`lambda_gen` 默认为 0，取正值时需要一个独立的通用域校准源。

<details><summary><strong>🗂️ 仓库结构</strong></summary>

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

<details><summary><strong>🎛️ 参数范围自定义与输出产物</strong></summary>

**参数范围自定义**

`configs/with-vision/` 与 `configs/without-vision/` 下的 34 个预设文件为每种方法独立指定张量处理方式。复制一份预设即可自定义，然后把它的绝对路径（或按方法组织的 JSON 文件目录）传给 `--parameter-scope`。

例如，一个纯语言版 CalibFlow 范围可以这样声明。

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

include 与 exclude 表达式筛选参与合并的张量。`solver_ndim` 指定矩阵形式的求解器输入。`expert_mean_keys` 为指定表选择等权平均。`non_solver_policy` 定义其余被选张量的处理方式，`excluded_policy` 保持被排除的 Base 参数不变。其他方法专属设置包括 `modulefit_blocks`、`modulefit_stages` 和 `compact_svd`。

无需加载模型权重即可检查张量清单：

```bash
python core/parameter_scope.py \
  --base /abs/path/to/Base-Model \
  --baseline calibflow \
  --parameter-scope without-vision \
  --output /abs/path/to/scope-manifest.json
```

**输出产物**

一次成功的合并会产出一个与 Hugging Face 兼容的检查点目录，其中包含 `safetensors` 权重、适用时的分片索引，以及 Base 模型、分词器与处理器的配置文件。该检查点可在兼容的运行时中直接用于下游推理与评测。

启动器会把审计与执行记录保存在 `<output-parent>/records/merge-<baseline>-*/` 下，配置了 `MERGE_RECORDS_ROOT` 时则保存在该目录下。记录包括请求、解析后的配置、日志、适用时的校准数据选择、交付回执与完成标记。带分块求解器的 SMB 方法还会导出 `merge_manifest.json`，其中包含逐张量操作、校准角色参与情况、数值诊断与文件校验和。CalibFlow 会记录通用锚点与重加权诊断，以及 Gram 缓存命中/未命中计数。

</details>

<a id="模型"></a>
## 📦 已发布检查点

> [!TIP]
> **该选哪个系列？** 若要最广的通用 + 垂直覆盖（10 个通用 + 6 个医疗/电商/具身/多语言专家），选 **[Domain-Mix 16-in-1](#domain-mix-16in1)**；若要巅峰通用推理（9B 上 `69.73%` 的 16K 平均分）与通用保留率（4B 上 `113.73%`），选 **[General-10in1](#general-10in1)**。

<a id="domain-mix-16in1"></a>
### 🚀 UniMerge Domain-Mix 16-in-1 系列（旗舰 · 通用 + 垂直）

| 模型 | 基座 | 方法 | Common-8 保留率 | LLM 通用 | LLM 垂直 | MLLM 通用 | MLLM 垂直 | 总体吸收率 | 16K 推理三基准均值 |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [UniMerge 9B DomainMix-16in1](https://huggingface.co/inclusionAI/Uni-Merge-Qwen3.5-9B-DomainMix-16in1) | Qwen3.5-9B | CalibFlow (λ_gen=1.0, 2-Pass) | 101.15% | 99.73% | 100.19% | 98.76% | 98.92% | 99.33% | 59.63% |
| [UniMerge 4B DomainMix-16in1](https://huggingface.co/inclusionAI/Uni-Merge-Qwen3.5-4B-DomainMix-16in1) | Qwen3.5-4B | CADS-Flow | 110.62% | 94.11% | 106.71% | 94.77% | 105.66% | 98.35% | 54.30% |
| [UniMerge 2B DomainMix-16in1](https://huggingface.co/inclusionAI/Uni-Merge-Qwen3.5-2B-DomainMix-16in1) | Qwen3.5-2B | ModuleFit | 105.48% | 91.52% | 90.37% | 78.18% | 98.90% | 91.47% | 30.91% |

<a id="general-10in1"></a>
### ✨ UniMerge General-10in1 系列（推荐 · 通用）

| 模型 | 基座 | Common-8 保留率 | LLM 吸收率 | MLLM 吸收率 | 总体吸收率 | 16K 推理三基准均值 |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| [UniMerge 9B](https://huggingface.co/inclusionAI/Uni-Merge-Qwen3.5-9B-General-10in1) | Qwen3.5-9B | 101.62% | 108.81% | 98.64% | 102.71% | 69.73% |
| [UniMerge 4B](https://huggingface.co/inclusionAI/Uni-Merge-Qwen3.5-4B-General-10in1) | Qwen3.5-4B | 113.73% | 94.92% | 96.03% | 95.47% | 57.06% |
| [UniMerge 2B](https://huggingface.co/inclusionAI/Uni-Merge-Qwen3.5-2B-General-10in1) | Qwen3.5-2B | 104.91% | 94.76% | 90.64% | 93.39% | 40.04% |

> 完整基准明细、专家清单、指标定义与上游许可条款（`9B`/`2B` 为 `Apache-2.0`；`4B` 沿用上游 Modified OpenRAIL-M 限制）详见各 [HuggingFace 模型卡](https://huggingface.co/collections/inclusionAI/uni-merge)与我们的[项目主页](https://www.inclusion-ai.org/Uni-merge/#evaluation)。

<a id="研究与基准"></a>
## 📚 研究与合并基准

### 📄 研究论文

<!-- TODO: CalibFlow arXiv pending (submit/8569908): https://arxiv.org/submit/8569908/view -->
<!-- TODO: ModuleFit arXiv link pending -->

| 论文 / 方法 | 核心贡献 | 工具包旗标（`--baseline`） | 论文 | 状态 |
| :--- | :--- | :--- | :--- | :--- |
| **CalibFlow**（含 CADS-Flow） | 面向 LLM 与 MLLM 统一合并的通用锚点谱流（`λ_gen`）与冻结 Base 载体的两遍 smooth-tanh IRLS | `calibflow`, `cads-flow` | *arXiv（即将发布）* | 预印本待发布 |
| **ModuleFit** | 对线性层、注意力、FFN 与整块做分层激活拟合，FP64 求解 | `modulefit` | *论文（即将发布）* | 撰写中 |

*我们团队后续所有自研模型合并论文都将列在此处，并原生集成进 Uni-merge。*

<a id="mergebench-vl"></a>
### 🧪 MergeBench-VL：面向 MLLM 合并研究的标准化专家套件

对每个骨干模型，MergeBench-VL 提供从同一基座微调出的六个专家检查点，每个对应一个多模态领域。在 **18 项领域基准与 7 项通用基准**上的可复现基线，让研究者能用同一组专家比较各合并方法，并衡量每种方法对通用能力的保持程度。

| 基础骨干 | 6 领域专家 | 18 基准均值（`Base → Expert`） | 状态与链接 |
| :--- | :--- | ---: | :--- |
| **Qwen3.5-9B** | Grounding · Chart · VQA · OCR · GUI · Embodied | `68.89 → 80.85`（`+11.96`） | **现已可用** · [6 个专家 ↗](https://huggingface.co/inclusionAI/MergeBench-VL/tree/main/experts/Qwen3.5-9B) · [逐基准 CSV ↗](https://huggingface.co/inclusionAI/MergeBench-VL/blob/main/results/README.md) |
| **Gemma-4-12B-IT** | Grounding · Chart · VQA · OCR · GUI · Embodied | `55.10 → 68.70`（`+13.60`） | **即将发布** |

将 [HF Hub：inclusionAI/MergeBench-VL](https://huggingface.co/inclusionAI/MergeBench-VL)（Apache-2.0）的六个专家直接配合 [Uni-merge 的 17 个基线](#方法)使用，即可进行公平、可复现的比较。

<a id="快速开始"></a>
## ⚡ 快速开始

<a id="安装"></a>
### 1. 环境与安装

#### 支持的环境矩阵

| 组件 | 要求 / 推荐 | 说明 |
| :--- | :--- | :--- |
| **操作系统与 Python** | Linux（Ubuntu 20.04/22.04+），**Python 3.10–3.12**（推荐 3.12） | 标准 CUDA Linux 环境 |
| **PyTorch 与 CUDA** | **PyTorch `>= 2.4`** 搭配 **CUDA 12.1 / 12.4** | 先安装与 CUDA 匹配的 `torch`；安装 requirements 时保留宿主 `torch` |
| **核心运行时** | **`transformers==5.5.4`**（`requirements.txt`） | 原生 SMB 运行时所需（由 `check_dependencies.py` 校验） |
| **可选加速与服务** | `flash-linear-attention`（`fla`）、`vllm>=0.18.0` | `fla` 加速线性注意力层（`ModuleFit` 推荐）；`vllm` 用于合并后服务。`scripts/prepare_calib.py` 只需 Python 标准库 + `Pillow`（无需 `datasets` 包）。 |

#### 逐步安装与自检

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

`check_dependencies.py` 会校验全部 34 个 baseline/scope 计划、Python 语法与运行时导入（`--strict-runtime` 强制 `transformers==5.5.4` 及运行时模型类可用；仅 CPU 机器上可省略该参数，只运行结构性检查）。可用 `--report /abs/path/report.json` 自定义报告路径，用 `run_tests.py --require-full` 做完整运行时验证。

<details><summary><strong>💻 硬件、显存与故障排除</strong></summary>

| 方法家族 | 典型 GPU 需求（`2B / 4B / 9B`） | 磁盘与暂存说明 |
| :--- | :--- | :--- |
| **`WUDI` / `OptMerge`**（免数据） | 1 × 24 GB GPU 即可覆盖 `2B / 4B / 9B` | 为 `K` 个专家 + Base + 合并导出预留约 `(K + 2) × model_size` |
| **`CADS-Flow` / `CalibFlow`**（推荐） | `2B / 4B` 用 1 × 24 GB；`9B` 用 1 × 40–80 GB 或多 GPU（`--gpus 0,1,2,3`）（10–16 个专家数分钟） | 同上；若在多 `λ` 扫描中使用 `--cads-gram-cache`，请指向本地高速暂存（如 `/tmp`），事后删除 |
| **`ModuleFit`**（分层拟合） | 激活与求解内存更高；`9B` 推荐多卡 80 GB 级 | 安装 `flash-linear-attention` 可加快前向 |

> **快速排障**：
> - 若原生模型类导入失败，请确认 `python -c "import transformers; print(transformers.__version__)"` 输出 **`5.5.4`**。
> - 对新的专家池务必先追加 `--dry-run`，在把模型权重加载到 GPU 之前校验检查点兼容性、视觉策略与校准数量。

</details>

<a id="智能体自动合并"></a>
### 2. Auto-Merge 智能体（还没有校准数据？）

> 🧩 **可移植智能体技能**：[`skills/unimerge-auto-merge/SKILL.md`](https://github.com/inclusionAI/Uni-merge/blob/main/skills/unimerge-auto-merge/SKILL.md) &nbsp;·&nbsp; 📊 **校准数据指南**：[`docs/CALIBRATION_DATA.md`](https://github.com/inclusionAI/Uni-merge/blob/main/docs/CALIBRATION_DATA.md)

- **目标**：自动化多专家合并中最繁琐的部分——发现同基座的兼容专家、审计上游许可证、获取严格免答案的校准数据，以及组装可运行的合并命令。
- **产出**：把目标 Base 与专家方向交给任意编码智能体（Antigravity / Claude Code / Codex / OpenClaw），它会输出一份经验证的**许可证审计**、通过校验的**仅 `train` 切分校准 JSONL**（用于 `CalibFlow`、`CADS-Flow`、`ModuleFit`、`RegMean++` 等），以及一份预检通过、可直接执行的 `--dry-run` 合并计划。

**1. 自动构建或校验免答案校准数据。**可从 9 个内置领域 + `general_anchor` 构建，自行提供 JSONL（`--dataset ROLE=/abs/path.jsonl`），或让智能体通过我们的[六角度协议](https://github.com/inclusionAI/Uni-merge/blob/main/docs/CALIBRATION_DATA.md#6-angle-expert-data-sourcing-protocol)获取量身定制的仅 `train` 切分数据集：

```bash
python scripts/prepare_calib.py --domains all --samples 256 --out ./calib_data
python scripts/prepare_calib.py --validate ./calib_data/*.jsonl --min-samples 256 --strict-answer-free
```

**2. 发现专家并审计上游许可证。**运行前请先查看建议的方法、角色、许可证状态与下载步骤：

```bash
python scripts/auto_merge.py discover --base Qwen3.5-9B --license-allow apache-2.0,mit --limit 5
python scripts/auto_merge.py plan --base Qwen/Qwen3.5-9B \
  --expert ocr=OpenTensorLab/Qwen3.5-9B-Signature --expert code=Tesslate/OmniCoder-9B \
  --calib-dir ./calib_data --gpus 0,1,2,3 --output ./outputs/merged/model --write-plan plan.md
```

下载后可用本地路径重新规划（`--prepare-calib` 自动补齐缺失数据包，`--run-dry-run` 以零 GPU 负载预检，只有 `--execute` 才执行真正的合并）。

**3. 即拷即用的智能体提示词。**把 [`skills/unimerge-auto-merge/SKILL.md`](https://github.com/inclusionAI/Uni-merge/blob/main/skills/unimerge-auto-merge/SKILL.md) 连同填好的方括号字段交给你的智能体：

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

### 3. 直接 CLI 示例（示例 1–4）

提供一个共享 Base 检查点、至少两个互不相同的专家检查点目录（`K ≥ 2`，无上限），以及一个使用绝对路径的新输出目录。追加 `--dry-run` 可在加载模型权重前校验输入与范围计划。

#### 命令行选项

| 选项 | 用途 |
| :--- | :--- |
| `--baseline` | 必填。上表 17 个基线中的方法名或别名。 |
| `--base` | 必填。共享 Base 检查点的路径。 |
| `--expert NAME=PATH` | 至少给出两次（`K ≥ 2`）。为一个专家检查点关联唯一角色。 |
| `--dataset NAME=PATH`, `--data` | 样本依赖型方法的逐专家校准 JSONL。 |
| `--samples-per-expert N` | 覆盖默认的逐专家校准预算（`16–256`，CADS/CalibFlow 默认 `256`）。 |
| `--parameter-scope` | **视觉模块是否参与合并**：`with-vision`（默认，视觉 + 语言一起合并）、`without-vision`（锁定 Base 视觉塔不动；仅语言）或自定义范围路径。 |
| `--visual-policy` | **由谁更新视觉模块**（*仅在 `with-vision` 下生效*）：`exclude_text_only`（默认——把纯文本 LLM 专家排除在视觉合并之外，使其绝不劣化视觉塔）、`include_all`（所有专家参与视觉合并）或 `freeze_base`（保留 Base 视觉）。 |
| `--lambda-gen FLOAT` | CalibFlow 通用锚点强度（默认 `0`；配合 `--general-data` 时推荐 `1.0`）。 |
| `--general-data PATH` | CalibFlow 通用域校准 JSONL。`--lambda-gen > 0` 时必填。 |
| `--general-samples N` | CalibFlow 通用域校准预算（默认 `256`）。 |
| `--gpus` | 必填。逗号分隔的物理 GPU 编号，如 `0,1,2,3`。 |
| `--output` | 必填。合并后检查点的新绝对路径目录。 |
| `--dry-run` | 只打印通过校验的输入与范围计划，不加载模型权重。 |

> **一句话区分 scope 与视觉策略**：`--parameter-scope` 决定**是否触碰视觉层**（`with-vision` vs `without-vision`）；`--visual-policy` 决定在合并 LLM + MLLM 混合专家池时**哪些专家可以更新视觉层**（`exclude_text_only` 防止纯文本专家污染视觉权重）。运行 `python scripts/merge.py --help` 可查看高级求解器旗标。

<a id="示例-1-cads-flow"></a>
#### 示例 1. CADS-Flow（推荐 · 轻量级仅专家合并）

- **模型**：1 个共享 Base + 任意 K ≥ 2 个兼容专家（LLM / MLLM；下方演示 10 专家循环）。
- **数据**：免答案的专家 JSONL，每专家 16–256 条样本（默认 256；`General-10in1` 用 192）。
- **数据来源**：自带 JSONL；请 [Auto-Merge 智能体](#智能体自动合并)（[SKILL.md](https://github.com/inclusionAI/Uni-merge/blob/main/skills/unimerge-auto-merge/SKILL.md)）获取并校验；或运行 `python scripts/prepare_calib.py --domains ocr,gui,code,reasoning --samples 256 --out ./calib`。
- **范围**：全参数合并（视觉 + 语言，`with-vision`；通过 `exclude_text_only` 使视觉层仅使用多模态专家）。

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

<a id="示例-2-calibflow"></a>
#### 示例 2. CalibFlow（推荐旗舰 · 专家 + 通用锚点）

- **模型**：1 个共享 Base + 任意 K ≥ 2 个兼容专家（LLM / MLLM）。
- **数据**：① 免答案专家 JSONL（每专家 16–256，默认 256）+ ② 通用锚点 `--general-data`（16–256，默认 256，文本 + 多模态混合）。
- **数据来源**：自带 JSONL；请 [Auto-Merge 智能体](#智能体自动合并)（[SKILL.md](https://github.com/inclusionAI/Uni-merge/blob/main/skills/unimerge-auto-merge/SKILL.md)）获取并校验；或运行 `python scripts/prepare_calib.py --domains ocr,reasoning,general_anchor --samples 256 --out ./calib`。
- **范围**：全参数合并（视觉 + 语言，`with-vision`；通过 `exclude_text_only` 使视觉层仅使用多模态专家）。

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

> 默认使用冻结 Base 激活载体 + 两遍 `smooth_tanh` IRLS。对同一专家池做多 `λ` 扫描时，传入 `--cads-gram-cache /tmp/gram_cache` 以复用已验证的 Gram 矩阵。

<a id="示例-3-modulefit"></a>
#### 示例 3. ModuleFit（自研 · 分层激活拟合）

- **模型**：1 个共享 Base + 任意 K ≥ 2 个兼容专家（LLM / MLLM）。
- **数据**：免答案的专家 JSONL，每专家 256 条样本。
- **数据来源**：自带 JSONL；请 [Auto-Merge 智能体](#智能体自动合并)（[SKILL.md](https://github.com/inclusionAI/Uni-merge/blob/main/skills/unimerge-auto-merge/SKILL.md)）获取并校验；或运行 `python scripts/prepare_calib.py --domains ocr,reasoning --samples 256 --out ./calib`。
- **范围**：全参数合并（视觉 + 语言，`with-vision`；通过 `exclude_text_only` 使视觉层仅使用多模态专家）。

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

> 自研的分层激活拟合方法（支撑我们的 Domain-Mix 16-in-1 2B 检查点；相比闭式谱流显存与耗时更高——快速多专家合并建议优先选 **CADS-Flow** 或 **CalibFlow**）。

<a id="示例-4-wudi"></a>
#### 示例 4. WUDI（免数据 · 全参数视觉 + 语言）

- **模型**：1 个共享 Base + 任意 K ≥ 2 个兼容专家（LLM / MLLM）。
- **数据**：无 · 免数据（无需任何校准文件）。
- **数据来源**：无需数据（可选调用 [Auto-Merge 智能体](#智能体自动合并)（[SKILL.md](https://github.com/inclusionAI/Uni-merge/blob/main/skills/unimerge-auto-merge/SKILL.md)）发现同基座专家并审计许可证）。
- **范围**：全参数合并（视觉 + 语言，`with-vision`；纯文本专家池可改用 `without-vision` 锁定 Base 视觉）。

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

> 合并全部视觉 + 语言参数（与我们已发布基准使用的 `with-vision` 范围相同）。对纯语言专家（保持 Base 视觉不动），改用 `--parameter-scope without-vision`；换成 `--baseline optmerge` 即为 OptMerge（同样免数据）。

<details><summary><strong>📄 校准 JSONL 数据格式</strong></summary>

每个校准文件是一个 UTF-8 编码的 JSONL 文件，每行一个 JSON 对象。支持的形式包括纯文本问题、带本地绝对图片路径的多模态问题，以及聊天记录。

```jsonl
{"question": "Explain how binary search works.", "images": []}
{"question": "<image>\nWhat does this chart show?", "images": ["/abs/path/to/chart.png"]}
{"messages": [{"role": "system", "content": "You are a helpful assistant."}, {"role": "user", "content": "<image>\nRead the text in this image."}], "images": ["/abs/path/to/document.png"]}
```

问题类记录也接受 `query` 字段。若存在，图片占位符必须与图片列表一致。解析器使用可选的系统指令、第一条用户提示与图片。助手回合以及 `answer`、`response` 等参考字段会被忽略。请为每个专家提供至少要求数量的可用样本；对带通用源的 CalibFlow，还需提供要求数量的通用样本。校准使用默认种子 42 的确定性无放回采样。

</details>

<a id="引用"></a>
## 📝 引用

如果你使用了 Uni-merge 或 MergeBench-VL 专家套件，请引用下方对应资源。针对具体方法的研究，论文发布后还请引用相应[论文](#研究与基准)。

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

一旦 **CalibFlow** 与 **ModuleFit** 的论文上线 arXiv，我们会立即补充官方 BibTeX 条目。

<!-- TODO: Add official CalibFlow BibTeX upon publication (submit/8569908). -->
<!-- TODO: Add official ModuleFit BibTeX upon publication. -->

## 🙏 致谢

Uni-merge 建立在模型合并研究文献以及开源的 PyTorch、Hugging Face Transformers、Safetensors 和 Qwen 生态之上。我们感谢此处集成的各合并方法的作者。各方法的原始出处与实现来源记录在后端的 `UPSTREAM.json` 文件中。

## 📄 许可证

Uni-merge 工具包以 [Apache License 2.0](https://github.com/inclusionAI/Uni-merge/blob/main/LICENSE) 发布。附带的法律声明见 [LEGAL.md](https://github.com/inclusionAI/Uni-merge/blob/main/LEGAL.md)。
