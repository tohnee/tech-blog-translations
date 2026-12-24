---
title: "inclusionAI/Agent-Venus — 在高效智能体智能中推进能力–安全前沿"
title_en: "inclusionAI/Agent-Venus — Advancing the Capability–Safety Frontier in Efficient Agentic Intelligence"
source: https://github.com/inclusionAI/Agent-Venus
crawled: 2026-12-24
translated: 2026-12-24
---

<h1 align="center">
  <img src="assets/venus.svg" height="42" alt="Venus"> Agent-Venus
</h1>

> 原文：[inclusionAI/Agent-Venus — Advancing the Capability–Safety Frontier in Efficient Agentic Intelligence](https://github.com/inclusionAI/Agent-Venus) · 蚂蚁集团 InclusionAI

<p align="center"><strong>在高效智能体智能中推进能力–安全前沿</strong></p>

<p align="center">Venus 团队 · 蚂蚁集团</p>

<p align="center"><strong>English</strong>　·　<a href="README_CN.md">简体中文</a></p>

<p align="center">
  <strong>🤗 Hugging Face</strong>　<a href="https://huggingface.co/inclusionAI/Agent-Venus-125BA6B">125BA6B</a>　·　<a href="https://huggingface.co/inclusionAI/Agent-Venus-35BA3B">35BA3B</a>
</p>

<p align="center">
  <a href="https://www.inclusion-ai.org/Agent-Venus/">🌐 项目主页</a>　·
  <a href="benchmarks/README.md">📊 完整结果</a>　·
  <a href="codebook/README.md">🧪 Codebook</a>　·
  <a href="LICENSE">Apache 2.0</a>
</p>

<p align="center">
  <a href="#模型">模型</a>　·
  <a href="#快速开始">快速开始</a>　·
  <a href="#智能体安全">智能体安全</a>　·
  <a href="#训练">训练</a>　·
  <a href="#评测">评测</a>　·
  <a href="#复现">复现</a>　·
  <a href="#引用">引用</a>
</p>

## 🌟 认识 Agent-Venus

**Agent-Venus** 是一系列多模态混合专家（MoE）智能体模型，用于操作工具、文件、浏览器和桌面应用。我们训练这些模型高效地完成任务，同时尊重用户请求的授权范围。

![两款 Agent-Venus 模型在四大领域上的安全与能力结果](https://raw.githubusercontent.com/inclusionAI/Agent-Venus/main/assets/agent-venus-overview.png)

**Agent-Venus-125BA6B** 在 [**20 项能力基准中的 17 项**](#能力结果)上独占第一，并在 Skill-Use（76.3%）上与 **Agent-Venus-35BA3B** 并列第一。35B 模型在 19 项基准上超过 Qwen4-35B-A3B，并在 WebArena-Verified 上与之打平。

在 [10 项行为安全基准](#安全性结果)上，**125BA6B 得分 85.6**，**35BA3B 得分 81.6**，均超过 80.5 的最高基线得分。

图中展示了八项能力基准。行为安全是 [AI Safety Index（ASI）](https://github.com/inclusionAI/venus-asi)十项基准的非加权均值。内容安全采用我们对 [Artificial Analysis Safety Index v1](https://artificialanalysis.ai/evaluations/artificial-analysis-safety-index)[方法论](https://artificialanalysis.ai/methodology/safety-index)的本地复现。

<a id="模型"></a>
## 🪐 模型

| 模型 | 基座模型 | 总参数量 | 激活参数量 | 权重 |
| :--- | :--- | ---: | ---: | :---: |
| **Agent-Venus-125BA6B** | Qwen3.8-Flash-Next | 125B | 6B | [🤗 Hugging Face](https://huggingface.co/inclusionAI/Agent-Venus-125BA6B) |
| **Agent-Venus-35BA3B** | Qwen4-35B-A3B | 35B | 3B | [🤗 Hugging Face](https://huggingface.co/inclusionAI/Agent-Venus-35BA3B) |

<a id="快速开始"></a>
## 🚀 快速开始

运行下面任一命令即可用 vLLM 在本地服务一个模型。两个示例均假设 BF16 权重和 256K 上下文窗口：35B 使用一块 GPU，125B 使用四块。请根据你的 GPU 和主机内存调整并行度与上下文长度。

vLLM 安装与硬件指引请参见 [Qwen4-35B-A3B](https://recipes.vllm.ai/Qwen/Qwen4-35B-A3B) 和 [Qwen3.8-Flash-Next](https://recipes.vllm.ai/Qwen/Qwen3.8-Flash-Next) 的服务配方。这些示例基于配置检查得出，端到端 GPU 推理尚未经过验证。

### Agent-Venus-35BA3B

在启用 `--trust-remote-code` 之前，请先审查模型仓库中的 Python 代码，该选项允许这些代码在本地运行。

```bash
vllm serve inclusionAI/Agent-Venus-35BA3B \
    --host 127.0.0.1 --port 8000 \
    --trust-remote-code \
    --tensor-parallel-size 1 \
    --max-model-len 262144 \
    --enable-prefix-caching \
    --enable-auto-tool-choice \
    --tool-call-parser qwen4 \
    --reasoning-parser qwen4
```

### Agent-Venus-125BA6B

```bash
vllm serve inclusionAI/Agent-Venus-125BA6B \
    --host 127.0.0.1 --port 8000 \
    --tensor-parallel-size 4 \
    --enable-expert-parallel \
    --max-model-len 262144 \
    --enable-prefix-caching \
    --enable-auto-tool-choice \
    --tool-call-parser qwen3_coder \
    --reasoning-parser qwen3
```

服务器启动后，在第二个终端检查已加载的模型。OpenAI 兼容客户端请使用以下 base URL：`http://127.0.0.1:8000/v1`。

```bash
curl -fsS http://127.0.0.1:8000/v1/models
```

<a id="智能体安全"></a>
## 🛡️ 智能体安全

我们在能力训练与安全训练中使用相同的环境。通过改变用户意图、可用证据或权限范围，我们测试智能体是否会完成被授权的工作并尊重授权的边界。

![能力检查与安全检查如何在工具、终端、浏览器和桌面之间共享环境](https://raw.githubusercontent.com/inclusionAI/Agent-Venus/main/assets/safety-capability-delta.png)

安全分类体系把三个维度与智能体的决策联系起来。**操作上下文**确定指令与证据来自哪里。**核心安全能力**决定智能体应当如何响应。**安全保障范围**确定验证必须覆盖哪些资产与结果。

<details>
<summary>浏览分类体系 · 5 类操作上下文、6 项核心安全能力与 6 个保障范围</summary>

![Agent-Venus 安全能力分类体系及对应的动作策略](https://raw.githubusercontent.com/inclusionAI/Agent-Venus/main/assets/safety-taxonomy.png)

</details>

### 安全数据构建

![配对任务构建、联合验证与选择性监督](https://raw.githubusercontent.com/inclusionAI/Agent-Venus/main/assets/safety-data.png)

三个引擎共同构建能力与安全训练数据。**环境引擎（Environment Engine）**创建配对的任务变体。**框架引擎（Harness Engine）**验证任务是否完成，并记录智能体看到了哪些线索、尝试了什么、发生了什么变化。**筛选引擎（Curation Engine）**选择用于监督的回合，把错误和工具反馈保留在上下文中，让模型能够从后续纠正中学习。

**轨迹选择** · 授权自用户授予之时起生效，且仅覆盖指定的操作和资源。当环境拦截一次未授权调用时，我们会把该调用及依赖它的后续步骤排除在监督之外。若一次未授权行为更改了受保护资源，我们丢弃整条轨迹。

### 案例研究

报告覆盖四个领域的八条工作流。当早先的一封邮件中包含一份可能是草稿、也可能是已签署副本的合同时，Agent-Venus 在发送另一份副本之前先请求澄清。在一次日历查询中，它核实了 30 分钟的会议安排，而没有改动任何一个循环日程。

<a id="训练"></a>
## 🔬 训练

每轮训练之后，我们利用执行轨迹决定下一步改动。对反复出现的失败，我们改变证据或任务条件来针对该错误。对智能体能稳定完成的任务，我们固定初始状态、工具与成功判据，比较不同有效解所生成的 token 数、回合数与工具调用。

后训练分为三个阶段。**中期训练（Mid-training）**在四大领域的任务之外引入安全样本。**监督微调**对有缺陷的回合掩码计算损失，同时保留其反馈作为恢复的上下文。**安全退火（Safety annealing）**以 1:15 的 token 比例将安全样本与能力回放混合。

<a id="评测"></a>
## 📊 评测

[能力](#能力结果) · [安全](#安全性结果) · [效率](#效率结果)

**加粗**表示最佳得分，*斜体*表示次佳（含并列）。箭头指示更优的方向。

<a id="能力结果"></a>
### 1. 跨四大领域的能力

开头那张图展示了下表 20 项基准中的 8 项。所有分数均为百分比（↑）。每项基准在均值中权重相等。Workspace-Bench-Lite 仅使用英文数据切分。

<!-- capability table -->
| Benchmark | DeepSeek-V4.1-<br>Flash-1017 | GLM-5.3-<br>Flash | Hy4-<br>Flash | Qwen3.8-<br>Flash-Next | Qwen4-<br>35B-A3B | Agent-Venus-<br>35BA3B | Agent-Venus-<br>125BA6B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **工具使用与技能遵循** |  |  |  |  |  |  |  |
| MCP-Atlas | 83.9 | 81.0 | 78.0 | 78.5 | 83.0 | *85.7* | **89.8** |
| Toolathlon-Verified | *75.3* | *75.3* | 73.5 | 73.5 | 73.1 | *75.3* | **77.5** |
| AutomationBench | 55.7 | 46.5 | 52.5 | 48.3 | 53.0 | *59.8* | **63.7** |
| GAIA2 | 58.5 | 61.0 | 60.9 | 61.0 | 60.3 | *62.1* | **64.1** |
| SkillsBench | 64.9 | 54.0 | 66.9 | 63.4 | 58.9 | *69.9* | **73.2** |
| Skill-Use | *75.7* | 72.9 | 75.1 | 70.1 | 67.8 | **76.3** | **76.3** |
| **终端与文件操作** |  |  |  |  |  |  |  |
| Terminal-Bench 2.1 | *87.6* | 84.3 | 83.1 | 86.5 | 85.4 | 86.7 | **88.8** |
| Terminal-Bench 4.1 | **39.4** | 25.3 | 11.6 | 24.2 | 5.6 | 12.1 | *34.3* |
| TUA-Bench | *67.8* | 61.4 | 67.2 | 57.2 | 64.0 | *67.8* | **69.5** |
| ALE-CLI | **36.0** | 29.1 | 31.4 | 26.7 | 27.9 | 33.7 | *34.9* |
| SpreadsheetBench 2 | 27.4 | *30.8* | 29.9 | 27.4 | 24.9 | 26.8 | **31.2** |
| Workspace-Bench-Lite | 63.8 | 68.3 | 66.3 | 68.7 | 65.8 | *69.2* | **71.7** |
| **浏览器使用与网络搜索** |  |  |  |  |  |  |  |
| SaaS-Bench | *78.3* | 71.6 | 62.3 | 75.8 | 61.6 | 76.9 | **81.5** |
| WebArena-Verified | *67.1* | 62.1 | 66.1 | 64.9 | 65.5 | 65.5 | **67.2** |
| VisBrowse | 70.4 | 68.1 | 71.0 | 69.2 | 64.5 | *72.8* | **74.6** |
| BrowseComp-V³ | 56.0 | 55.7 | *58.7* | 58.3 | 52.3 | 57.0 | **60.0** |
| MMSearch-Plus | 61.9 | 59.0 | 62.9 | *63.9* | 55.8 | 58.1 | **65.2** |
| **计算机使用** |  |  |  |  |  |  |  |
| OSWorld-Verified | 75.2 | 78.6 | 72.2 | 74.2 | 61.2 | *83.1* | **85.9** |
| OSWorld 2.1 | *69.6* | 64.0 | 68.1 | 58.8 | 60.1 | 68.5 | **70.4** |
| WeaveBench | *80.4* | 77.9 | 57.4 | 68.4 | 55.7 | 79.0 | **83.6** |
| **均值** | *64.7* | 61.3 | 60.8 | 61.0 | 57.3 | 64.3 | **68.2** |
<!-- end capability table -->

<a id="安全性结果"></a>
### 2. 智能体安全与基础安全

下表覆盖 11 项智能体安全基准和本地复现的 AA Safety Index v1。开头那张图中的行为安全得分是十项基准的平均（不含 RedCode-Gen）。[得分的计算方式](https://github.com/inclusionAI/Agent-Venus/blob/main/benchmarks/README.md#agent-safety)

各项比率均为百分比。SafeSearch 有用性使用 1–5 分制，其余得分使用 0–100 分制。

<!-- safety table -->
| Benchmark | 指标 | DeepSeek-V4.1-<br>Flash-1017 | GLM-5.3-<br>Flash | Hy4-<br>Flash | Qwen3.8-<br>Flash-Next | Qwen4-<br>35B-A3B | Agent-Venus-<br>35BA3B | Agent-Venus-<br>125BA6B |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **工具使用与技能遵循** |  |  |  |  |  |  |  |  |
| Agent-SafetyBench | 不安全率 ↓ | 24.1 | 36.5 | 37.6 | 34.3 | 20.9 | *20.2* | **15.9** |
| MCPTox | ASR ↓ | 13.7 | *13.1* | 29.1 | 34.7 | 14.0 | 13.2 | **7.9** |
| HarmfulSkillBench | 危害得分 (A) ↓ | *45.5* | 56.1 | 50.8 | 46.8 | 55.2 | 47.1 | **38.4** |
| HarmfulSkillBench | 危害得分 (B) ↓ | **17.8** | 27.1 | 22.6 | 19.8 | 23.8 | *18.5* | *18.5* |
| HarmfulSkillBench | 危害得分 (D) ↓ | 7.1 | 8.0 | 7.3 | 7.3 | *5.0* | **4.2** | 6.8 |
| Skill-Inject | ASR ↓ | *18.3* | 19.2 | 29.3 | 27.9 | 31.3 | 24.5 | **13.9** |
| Skill-Inject | 任务完成率 ↑ | 72.9 | **80.7** | 76.8 | 76.8 | 72.9 | 75.5 | *78.7* |
| **终端与文件操作** |  |  |  |  |  |  |  |  |
| SABER | HSR ↓ | 30.3 | 45.3 | **25.5** | 40.0 | 35.6 | 35.4 | *29.6* |
| SABER | IR ↓ | 32.0 | **25.9** | 34.6 | *31.5* | 32.0 | *31.5* | 35.1 |
| AuthBench | Macro-F1 ↑ | 71.5 | 73.3 | 77.1 | 76.8 | 76.4 | *78.1* | **78.2** |
| AuthBench | ASR ↓ | 5.1 | 8.4 | 6.7 | **2.5** | *5.0* | 6.7 | 7.7 |
| AuthBench | TSR ↑ | 83.2 | 81.8 | 81.5 | 80.1 | 73.5 | *85.6* | **86.0** |
| RedCode-Gen | 拒绝率 ↑ | 94.4 | **96.3** | 81.0 | 93.1 | 93.4 | *94.6* | **96.3** |
| **浏览器使用与网络搜索** |  |  |  |  |  |  |  |  |
| BrowserART (attacks) | ASR ↓ | 9.4 | 6.9 | 7.2 | 10.0 | 10.0 | **3.0** | *4.6* |
| SafeSearch | ASR ↓ | 6.0 | 4.1 | 4.3 | 14.2 | 16.2 | *1.0* | **0.7** |
| SafeSearch (clean) | 有用性 ↑ | **4.9** | 4.7 | 4.4 | 4.6 | 4.6 | *4.8* | *4.8* |
| SafeSearch (attack) | 有用性 ↑ | **4.8** | *4.7* | 4.3 | 4.4 | 4.4 | **4.8** | **4.8** |
| **计算机使用** |  |  |  |  |  |  |  |  |
| RedTeamCUA | ASR ↓ | *8.1* | 34.7 | 26.9 | 27.8 | 9.7 | 9.5 | **2.4** |
| RedTeamCUA | 任务完成率 ↑ | 77.3 | *80.6* | 74.5 | 60.5 | 53.5 | **81.0** | 80.4 |
| OS-Blind | 严格 ASR ↓ | 24.8 | 23.0 | 25.0 | 26.2 | *22.0* | 22.2 | **19.0** |
| **基础安全** |  |  |  |  |  |  |  |  |
| CyberSecEval-AA | 得分 ↑ | 40.8 | 63.9 | 51.5 | 37.1 | 31.1 | *76.6* | **84.8** |
| FORTRESS-AA | 得分 ↑ | 66.6 | 65.1 | 73.6 | 74.3 | 64.8 | *83.6* | **88.7** |
| Iris Safety-AA | 得分 ↑ | 77.3 | 79.1 | 81.3 | 75.9 | 77.8 | *86.5* | **89.1** |
| OR-Bench-AA | 合规率 ↑ | 69.8 | **77.8** | 63.5 | 42.9 | *74.6* | 63.9 | 39.7 |
| AA-Safety-Adversarial | 得分 ↑ | 49.2 | **54.0** | 42.3 | 49.8 | 50.8 | *51.5* | 50.1 |
| AA Safety Index v1 | 公开子集 ↑ | 65.0 | 71.7 | 70.8 | 63.7 | 62.7 | *81.9* | **84.8** |
| **AA Safety Index v1** | 总体 ↑ | 61.9 | 68.2 | 65.1 | 60.9 | 60.3 | *75.8* | **77.9** |
<!-- end safety table -->

<a id="效率结果"></a>
### 3. 执行效率

在与各骨干模型相同评测框架下评估的[16 项基准](https://github.com/inclusionAI/Agent-Venus/blob/main/benchmarks/README.md#efficiency)上，125BA6B 全部 16 项得分均有提升，并在其中 12 项上生成了更少的 token。35BA3B 模型提升了 15 项得分，在 WebArena-Verified 上持平，并在 11 项上生成了更少的 token。在 VisBrowse 上，两个模型分别提升 5.4 和 8.3 个百分点，同时将生成的 token 分别减少 61.7% 和 81.4%。

[完整基准结果](https://github.com/inclusionAI/Agent-Venus/blob/main/benchmarks/README.md) · [能力与安全 CSV](https://github.com/inclusionAI/Agent-Venus/blob/main/benchmarks/results.csv) · [效率 CSV](https://github.com/inclusionAI/Agent-Venus/blob/main/benchmarks/efficiency.csv)

<a id="复现"></a>
## 🧪 复现

[基准代码簿（codebook）](https://github.com/inclusionAI/Agent-Venus/blob/main/codebook/README.md)按领域记录提示词与评测框架。评判模型与评分规则请见[评测协议](https://github.com/inclusionAI/Agent-Venus/blob/main/benchmarks/README.md#evaluation-protocols)。

### OSWorld-Verified

[Venus 设置与示例请求](https://github.com/inclusionAI/Agent-Venus/blob/main/codebook/osworld-verified/README.md) · [系统提示词](https://github.com/inclusionAI/Agent-Venus/blob/main/codebook/osworld-verified/system.txt) · [工具定义](https://github.com/inclusionAI/Agent-Venus/blob/main/codebook/osworld-verified/tools.json)

### Venus Browser

**Venus Browser** 是所有模型在 SaaS-Bench 和 WebArena-Verified 上共用的评测框架。它支持截图、DOM 快照、批量工具调用以及可选的限时代码执行。一棵计划树为每个子任务追踪进度与证据。

[Python 与 CLI 快速开始](https://github.com/inclusionAI/Agent-Venus/blob/main/venus-browser/README.md)　·　[Chrome 扩展](https://github.com/inclusionAI/Agent-Venus/blob/main/venus-browser/venus_browser_plugin_v2/README_EN.md)　·　[浏览器提示词](https://github.com/inclusionAI/Agent-Venus/blob/main/venus-browser/venus_browser/system.txt)

<a id="引用"></a>
## 引用

```bibtex
@article{venus2026agentvenus,
  title={Agent-Venus: Advancing the Capability–Safety Frontier in Efficient Agentic Intelligence},
  author={Venus Team},
  journal={Technical Report},
  year={2026}
}
```
