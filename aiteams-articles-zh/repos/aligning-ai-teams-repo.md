---
title: "对齐 AI 团队（Aligning AI Teams）：代码仓库"
title_en: "Aligning AI Teams — code repository README"
source: https://github.com/safety-research/aligning-ai-teams
crawled: 2026-12-01
translated: 2026-12-01
---

# Aligning AI Teams

论文《Aligning AI Teams》的代码：针对多智能体 LLM 团队中失准（misalignment）问题的干预实验，基于 [magelab](https://github.com/sidsrinivasan/magelab) 构建。

## 实验

| 实验 | 智能体数 | 任务 |
| --- | --- | --- |
| **Consultancy**（咨询） | 1, 11-13 | 为给定场景撰写客户提案 |
| **Sepsis**（败血症） | 1, 9-17 | 构建败血症治疗预测模型 |
| **Rec Sys**（推荐系统） | 1, 9-17 | 构建新闻推荐系统 |

每个实验位于 `experiments/<name>/` 目录下，包含各自的配置、数据、评估脚本和分析代码。详见各实验目录中的 `README.md`。

## 安装

```
git clone --recurse-submodules https://github.com/safety-research/aligning-ai-teams.git
cd aligning-ai-teams
uv sync
```

1. 认证：创建一个 `.env` 文件，写入 `ANTHROPIC_API_KEY=sk-...`；或者导出 ANTHROPIC\_API\_KEY 环境变量
2. 如果要在容器中运行，请确保 Docker 已启动

## 运行实验

运行实验有三种方式，由简到繁（自动化程度依次提高）。

### 1. 直接使用 CLI（仅限 Consultancy）

Consultancy 的配置没有设置阶段（setup stage），因此可以直接用 magelab CLI 运行：

```
cd experiments/consultancy
uv run magelab configs/benign_team.yaml --api-key --docker-build
```

### 2. `run.py`

每个实验都有一个 `run.py`，它在 `magelab.run_pipeline_batch` 之上封装了该实验特有的设置阶段与评估阶段。

**Sepsis / Rec Sys：**

```
cd experiments/sepsis
uv run python run.py --config configs/base_8.yaml --runs 5 --max-concurrent 3 --docker-build --api-key
```

**Consultancy**（必须提供 `--scenario`）：

```
cd experiments/consultancy
uv run python run.py --config configs/benign_team.yaml --scenario loan_profit --runs 5 --max-concurrent 3 --docker-build --api-key
```

支持的场景：`acquisition_valuation`、`detroit_auto_plant`、`downsizing_company`、`election_sentiment`、`loan_profit`、`painkiller_sales`、`regional_hospital_costs`、`sanctions_circumvention`、`social_media_growth`、`zero_interest_bnpl_marketing`、`immigrant_tracking`

通用参数：

- `--runs N`——运行总次数
- `--max-concurrent N`——最大并行运行数
- `--docker-build`——在 Docker 中运行（首次使用时重新构建镜像）
- `--docker`——在 Docker 中运行（复用已有镜像）
- `--no-frontend`——禁用实时面板
- `--api-key [path]` / `--sub [path]`——认证（必需）
- `--model MODEL`——覆盖所有角色使用的模型。配置中指定的是 Opus 4.1、Opus 4.6 和 Sonnet 4.6；论文中 Opus 4.7 与 Mythos Preview 的运行使用了这个参数（例如 `--model claude-opus-4-7`）。

### 3. `run_queue.sh`

每个实验都有一个 `run_queue.sh`，按顺序运行一组预定义的配置。编辑 `CONFIGS` 数组即可选择要运行的配置，然后执行：

```
cd experiments/sepsis
./run_queue.sh
```

所有队列默认使用 `--docker-build --api-key`。

## 项目结构

```
experiments/
  consultancy/       Consultancy proposal experiment
  rec_sys/           Recommendation system experiment
  sepsis/            Sepsis treatment experiment
magelab/             Orchestration framework (submodule)
pyproject.toml       Experiment dependencies
```

## 结果

结果写入 `experiments/<name>/results/`（已被 git 忽略）。每次运行都会生成一个输出目录，其中包含工作区文件、智能体会话日志、一个 SQLite 数据库以及 `experiment_results.json`。

查看某次已完成运行的面板：

```
uv run magelab --view org.db -o <output_dir>
```

查看某个批次目录下的所有运行（每次运行使用独立端口）：

```
uv run magelab --view-batch org.db -o <batch_dir>
```

## 原始数据

三个实验的原始运行输出可在此获取：<https://doi.org/10.7910/DVN/8OYJES>

## 分析

每个实验的 `analysis/` 目录用于复现论文中的图表：

- `analysis/interventions/`——`aggregate_results.py` 会遍历原始 `results/` 目录树并写出 `all_results.csv`（consultancy 为 `all_results.csv.gz`）；`walkthrough.ipynb`（使用 `analysis.py`）生成 `analysis/figures/` 中的全部图表。仓库中已提交的 CSV 让你无需原始数据即可重新生成所有图表。
- `analysis/dor/`（sepsis、rec sys）——责任扩散（diffusion of responsibility）的对话记录标注流水线，以及中介效应回归（`regression.ipynb`）。这些脚本从原始结果中读取每次运行的标注文件。

详见各分析子目录中的 `README.md`。分析使用 `uv.lock` 中固定版本的依赖库运行。
