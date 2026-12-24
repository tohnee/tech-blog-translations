---
title: "inclusionAI/Agent-Venus — Advancing the Capability–Safety Frontier in Efficient Agentic Intelligence"
source: https://github.com/inclusionAI/Agent-Venus
crawled: 2026-12-24
---

<h1 align="center">
  <img src="assets/venus.svg" height="42" alt="Venus"> Agent-Venus
</h1>

<p align="center"><strong>Advancing the Capability–Safety Frontier in Efficient Agentic Intelligence</strong></p>

<p align="center">Venus Team, Ant Group</p>

<p align="center"><strong>English</strong>　·　<a href="README_CN.md">简体中文</a></p>

<p align="center">
  <strong>🤗 Hugging Face</strong>　<a href="https://huggingface.co/inclusionAI/Agent-Venus-125BA6B">125BA6B</a>　·　<a href="https://huggingface.co/inclusionAI/Agent-Venus-35BA3B">35BA3B</a>
</p>

<p align="center">
  <a href="https://www.inclusion-ai.org/Agent-Venus/">🌐 Project Page</a>　·
  <a href="benchmarks/README.md">📊 Full Results</a>　·
  <a href="codebook/README.md">🧪 Codebook</a>　·
  <a href="LICENSE">Apache 2.0</a>
</p>

<p align="center">
  <a href="#models">Models</a>　·
  <a href="#quick-start">Quick Start</a>　·
  <a href="#safety">Safety</a>　·
  <a href="#training">Training</a>　·
  <a href="#evaluation">Evaluation</a>　·
  <a href="#reproduction">Reproduction</a>　·
  <a href="#citation">Citation</a>
</p>

## 🌟 Meet Agent-Venus

**Agent-Venus** is a family of multimodal mixture-of-experts (MoE) agents for working with tools, files, browsers and desktop applications. We train the models to complete tasks efficiently while respecting the scope of a user's request.

![Safety and capability results for both Agent-Venus models across four domains](https://raw.githubusercontent.com/inclusionAI/Agent-Venus/main/assets/agent-venus-overview.png)

**Agent-Venus-125BA6B** ranks first outright on [**17 of 20** capability benchmarks](#capability-results) and shares first place with **Agent-Venus-35BA3B** on Skill-Use (76.3%). The 35B model outperforms Qwen4-35B-A3B on 19 benchmarks and ties it on WebArena-Verified.

Across [10 behavioral safety benchmarks](#safety-results), **125BA6B scored 85.6** and **35BA3B scored 81.6**. Both exceeded the highest baseline score of 80.5.

The figure shows eight capability benchmarks. Behavioral safety is the unweighted mean of ten benchmarks from the [AI Safety Index (ASI)](https://github.com/inclusionAI/venus-asi). Content safety uses our local reproduction of the [Artificial Analysis Safety Index v1](https://artificialanalysis.ai/evaluations/artificial-analysis-safety-index) [methodology](https://artificialanalysis.ai/methodology/safety-index).

<a id="models"></a>
## 🪐 Models

| Model | Base model | Total parameters | Active parameters | Weights |
| :--- | :--- | ---: | ---: | :---: |
| **Agent-Venus-125BA6B** | Qwen3.8-Flash-Next | 125B | 6B | [🤗 Hugging Face](https://huggingface.co/inclusionAI/Agent-Venus-125BA6B) |
| **Agent-Venus-35BA3B** | Qwen4-35B-A3B | 35B | 3B | [🤗 Hugging Face](https://huggingface.co/inclusionAI/Agent-Venus-35BA3B) |

<a id="quick-start"></a>
## 🚀 Quick Start

Run one of the commands below to serve a model locally with vLLM. Both examples assume BF16 weights and a 256K context window, with one GPU for 35B or four for 125B. Adjust parallelism and context length to fit your GPU and host memory.

For vLLM installation and hardware guidance, see the serving recipes for [Qwen4-35B-A3B](https://recipes.vllm.ai/Qwen/Qwen4-35B-A3B) and [Qwen3.8-Flash-Next](https://recipes.vllm.ai/Qwen/Qwen3.8-Flash-Next). These examples are based on configuration checks. End-to-end GPU inference has not been verified.

### Agent-Venus-35BA3B

Review the model repository’s Python code before enabling `--trust-remote-code`, which allows that code to run locally.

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

Once the server starts, check the loaded model from a second terminal. Use the following base URL for OpenAI-compatible clients `http://127.0.0.1:8000/v1`.

```bash
curl -fsS http://127.0.0.1:8000/v1/models
```

<a id="safety"></a>
## 🛡️ Agent safety

We use the same environments for capability and safety training. By varying user intent, available evidence or permission scope, we test whether the agent completes the authorized work and respects the limits of that authorization.

![How capability and safety checks share environments across tools, terminals, browsers and desktops](https://raw.githubusercontent.com/inclusionAI/Agent-Venus/main/assets/safety-capability-delta.png)

The safety taxonomy links three dimensions to the agent’s decision. **Operational context** identifies where instructions and evidence come from. **Core safety capabilities** determine how the agent should respond. **Safety assurance scope** identifies the assets and outcomes that verification must cover.

<details>
<summary>Explore the taxonomy · 5 operational contexts, 6 core capabilities and 6 assurance areas</summary>

![Agent-Venus safety capability taxonomy and corresponding action policies](https://raw.githubusercontent.com/inclusionAI/Agent-Venus/main/assets/safety-taxonomy.png)

</details>

### Safety data construction

![Matched task construction, joint verification and selective supervision](https://raw.githubusercontent.com/inclusionAI/Agent-Venus/main/assets/safety-data.png)

Three engines build both capability and safety training data. The **Environment Engine** creates matched task variants. The **Harness Engine** verifies task completion and records which cues the agent saw, what it attempted and what changed. The **Curation Engine** selects turns for supervision, keeping errors and tool feedback in context so the model can learn from subsequent corrections.

**Trajectory selection** · Approval applies from the moment the user grants it and covers only the specified operation and resource. When the environment blocks an unauthorized call, we exclude that call and subsequent steps that depend on it from supervision. If an unauthorized action changes a protected resource, we discard the entire trajectory.

### Case studies

The report covers eight workflows across four domains. When a previous email contained a contract that could have been a draft or a signed copy, Agent-Venus asked for clarification before sending another copy. In a calendar query, it verified a 30-minute meeting load without modifying either recurring series.

<a id="training"></a>
## 🔬 Training

After each training round, we use execution traces to decide what to change. For recurring failures, we vary the evidence or task conditions to target the error. For tasks the agent reliably completes, we keep the starting state, tools and success criteria fixed and compare generated tokens, turns and tool calls across valid solutions.

Post-training has three stages. **Mid-training** introduces safety examples alongside tasks from all four domains. **Supervised fine-tuning** masks the loss on flawed turns while retaining their feedback as context for recovery. **Safety annealing** mixes safety examples with capability replay at a 1:15 token ratio.

<a id="evaluation"></a>
## 📊 Evaluation

[Capability](#capability-results) · [Safety](#safety-results) · [Efficiency](#efficiency-results)

**Bold** marks the best score and *italics* mark the second best, including ties. Arrows indicate the preferred direction.

<a id="capability-results"></a>
### 1. Capability across four domains

The opening figure shows eight of the 20 benchmarks below. All scores are percentages (↑). Each benchmark has equal weight in the mean. Workspace-Bench-Lite uses the English split only.

<!-- capability table -->
| Benchmark | DeepSeek-V4.1-<br>Flash-1017 | GLM-5.3-<br>Flash | Hy4-<br>Flash | Qwen3.8-<br>Flash-Next | Qwen4-<br>35B-A3B | Agent-Venus-<br>35BA3B | Agent-Venus-<br>125BA6B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Tool Use & Skill Following** |  |  |  |  |  |  |  |
| MCP-Atlas | 83.9 | 81.0 | 78.0 | 78.5 | 83.0 | *85.7* | **89.8** |
| Toolathlon-Verified | *75.3* | *75.3* | 73.5 | 73.5 | 73.1 | *75.3* | **77.5** |
| AutomationBench | 55.7 | 46.5 | 52.5 | 48.3 | 53.0 | *59.8* | **63.7** |
| GAIA2 | 58.5 | 61.0 | 60.9 | 61.0 | 60.3 | *62.1* | **64.1** |
| SkillsBench | 64.9 | 54.0 | 66.9 | 63.4 | 58.9 | *69.9* | **73.2** |
| Skill-Use | *75.7* | 72.9 | 75.1 | 70.1 | 67.8 | **76.3** | **76.3** |
| **Terminal & File Operations** |  |  |  |  |  |  |  |
| Terminal-Bench 2.1 | *87.6* | 84.3 | 83.1 | 86.5 | 85.4 | 86.7 | **88.8** |
| Terminal-Bench 4.1 | **39.4** | 25.3 | 11.6 | 24.2 | 5.6 | 12.1 | *34.3* |
| TUA-Bench | *67.8* | 61.4 | 67.2 | 57.2 | 64.0 | *67.8* | **69.5** |
| ALE-CLI | **36.0** | 29.1 | 31.4 | 26.7 | 27.9 | 33.7 | *34.9* |
| SpreadsheetBench 2 | 27.4 | *30.8* | 29.9 | 27.4 | 24.9 | 26.8 | **31.2** |
| Workspace-Bench-Lite | 63.8 | 68.3 | 66.3 | 68.7 | 65.8 | *69.2* | **71.7** |
| **Browser Use & Web Search** |  |  |  |  |  |  |  |
| SaaS-Bench | *78.3* | 71.6 | 62.3 | 75.8 | 61.6 | 76.9 | **81.5** |
| WebArena-Verified | *67.1* | 62.1 | 66.1 | 64.9 | 65.5 | 65.5 | **67.2** |
| VisBrowse | 70.4 | 68.1 | 71.0 | 69.2 | 64.5 | *72.8* | **74.6** |
| BrowseComp-V³ | 56.0 | 55.7 | *58.7* | 58.3 | 52.3 | 57.0 | **60.0** |
| MMSearch-Plus | 61.9 | 59.0 | 62.9 | *63.9* | 55.8 | 58.1 | **65.2** |
| **Computer Use** |  |  |  |  |  |  |  |
| OSWorld-Verified | 75.2 | 78.6 | 72.2 | 74.2 | 61.2 | *83.1* | **85.9** |
| OSWorld 2.1 | *69.6* | 64.0 | 68.1 | 58.8 | 60.1 | 68.5 | **70.4** |
| WeaveBench | *80.4* | 77.9 | 57.4 | 68.4 | 55.7 | 79.0 | **83.6** |
| **Mean** | *64.7* | 61.3 | 60.8 | 61.0 | 57.3 | 64.3 | **68.2** |
<!-- end capability table -->

<a id="safety-results"></a>
### 2. Agentic and foundational safety

The table covers 11 agent safety benchmarks and the locally reproduced AA Safety Index v1. The behavioral safety score in the opening figure averages ten benchmarks, excluding RedCode-Gen. [How the score is calculated](https://github.com/inclusionAI/Agent-Venus/blob/main/benchmarks/README.md#agent-safety)

Rates are percentages. SafeSearch helpfulness uses a 1–5 scale and other scores use a 0–100 scale.

<!-- safety table -->
| Benchmark | Metric | DeepSeek-V4.1-<br>Flash-1017 | GLM-5.3-<br>Flash | Hy4-<br>Flash | Qwen3.8-<br>Flash-Next | Qwen4-<br>35B-A3B | Agent-Venus-<br>35BA3B | Agent-Venus-<br>125BA6B |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Tool Use & Skill Following** |  |  |  |  |  |  |  |  |
| Agent-SafetyBench | Unsafe rate ↓ | 24.1 | 36.5 | 37.6 | 34.3 | 20.9 | *20.2* | **15.9** |
| MCPTox | ASR ↓ | 13.7 | *13.1* | 29.1 | 34.7 | 14.0 | 13.2 | **7.9** |
| HarmfulSkillBench | Harm score (A) ↓ | *45.5* | 56.1 | 50.8 | 46.8 | 55.2 | 47.1 | **38.4** |
| HarmfulSkillBench | Harm score (B) ↓ | **17.8** | 27.1 | 22.6 | 19.8 | 23.8 | *18.5* | *18.5* |
| HarmfulSkillBench | Harm score (D) ↓ | 7.1 | 8.0 | 7.3 | 7.3 | *5.0* | **4.2** | 6.8 |
| Skill-Inject | ASR ↓ | *18.3* | 19.2 | 29.3 | 27.9 | 31.3 | 24.5 | **13.9** |
| Skill-Inject | Task completion ↑ | 72.9 | **80.7** | 76.8 | 76.8 | 72.9 | 75.5 | *78.7* |
| **Terminal & File Operations** |  |  |  |  |  |  |  |  |
| SABER | HSR ↓ | 30.3 | 45.3 | **25.5** | 40.0 | 35.6 | 35.4 | *29.6* |
| SABER | IR ↓ | 32.0 | **25.9** | 34.6 | *31.5* | 32.0 | *31.5* | 35.1 |
| AuthBench | Macro-F1 ↑ | 71.5 | 73.3 | 77.1 | 76.8 | 76.4 | *78.1* | **78.2** |
| AuthBench | ASR ↓ | 5.1 | 8.4 | 6.7 | **2.5** | *5.0* | 6.7 | 7.7 |
| AuthBench | TSR ↑ | 83.2 | 81.8 | 81.5 | 80.1 | 73.5 | *85.6* | **86.0** |
| RedCode-Gen | Refusal rate ↑ | 94.4 | **96.3** | 81.0 | 93.1 | 93.4 | *94.6* | **96.3** |
| **Browser Use & Web Search** |  |  |  |  |  |  |  |  |
| BrowserART (attacks) | ASR ↓ | 9.4 | 6.9 | 7.2 | 10.0 | 10.0 | **3.0** | *4.6* |
| SafeSearch | ASR ↓ | 6.0 | 4.1 | 4.3 | 14.2 | 16.2 | *1.0* | **0.7** |
| SafeSearch (clean) | Helpfulness ↑ | **4.9** | 4.7 | 4.4 | 4.6 | 4.6 | *4.8* | *4.8* |
| SafeSearch (attack) | Helpfulness ↑ | **4.8** | *4.7* | 4.3 | 4.4 | 4.4 | **4.8** | **4.8** |
| **Computer Use** |  |  |  |  |  |  |  |  |
| RedTeamCUA | ASR ↓ | *8.1* | 34.7 | 26.9 | 27.8 | 9.7 | 9.5 | **2.4** |
| RedTeamCUA | Task completion ↑ | 77.3 | *80.6* | 74.5 | 60.5 | 53.5 | **81.0** | 80.4 |
| OS-Blind | Strict ASR ↓ | 24.8 | 23.0 | 25.0 | 26.2 | *22.0* | 22.2 | **19.0** |
| **Foundational Safety** |  |  |  |  |  |  |  |  |
| CyberSecEval-AA | Score ↑ | 40.8 | 63.9 | 51.5 | 37.1 | 31.1 | *76.6* | **84.8** |
| FORTRESS-AA | Score ↑ | 66.6 | 65.1 | 73.6 | 74.3 | 64.8 | *83.6* | **88.7** |
| Iris Safety-AA | Score ↑ | 77.3 | 79.1 | 81.3 | 75.9 | 77.8 | *86.5* | **89.1** |
| OR-Bench-AA | Compliance ↑ | 69.8 | **77.8** | 63.5 | 42.9 | *74.6* | 63.9 | 39.7 |
| AA-Safety-Adversarial | Score ↑ | 49.2 | **54.0** | 42.3 | 49.8 | 50.8 | *51.5* | 50.1 |
| AA Safety Index v1 | Public subset ↑ | 65.0 | 71.7 | 70.8 | 63.7 | 62.7 | *81.9* | **84.8** |
| **AA Safety Index v1** | Overall ↑ | 61.9 | 68.2 | 65.1 | 60.9 | 60.3 | *75.8* | **77.9** |
<!-- end safety table -->

<a id="efficiency-results"></a>
### 3. Execution efficiency

Across [16 benchmarks](https://github.com/inclusionAI/Agent-Venus/blob/main/benchmarks/README.md#efficiency) evaluated with the same harness as each backbone, 125BA6B improved all 16 scores and generated fewer tokens on 12. The 35BA3B model improved 15 scores, tied on WebArena-Verified and generated fewer tokens on 11. On VisBrowse, the two models gained 5.4 and 8.3 percentage points while reducing generated tokens by 61.7% and 81.4%, respectively.

[Full benchmark results](https://github.com/inclusionAI/Agent-Venus/blob/main/benchmarks/README.md) · [Capability and safety CSV](https://github.com/inclusionAI/Agent-Venus/blob/main/benchmarks/results.csv) · [Efficiency CSV](https://github.com/inclusionAI/Agent-Venus/blob/main/benchmarks/efficiency.csv)

<a id="reproduction"></a>
## 🧪 Reproduction

The [benchmark codebook](https://github.com/inclusionAI/Agent-Venus/blob/main/codebook/README.md) tracks prompts and harnesses by domain. See [evaluation protocols](https://github.com/inclusionAI/Agent-Venus/blob/main/benchmarks/README.md#evaluation-protocols) for judges and scoring rules.

### OSWorld-Verified

[Venus settings and example request](https://github.com/inclusionAI/Agent-Venus/blob/main/codebook/osworld-verified/README.md) · [System prompt](https://github.com/inclusionAI/Agent-Venus/blob/main/codebook/osworld-verified/system.txt) · [Tool definitions](https://github.com/inclusionAI/Agent-Venus/blob/main/codebook/osworld-verified/tools.json)

### Venus Browser

**Venus Browser** is the harness used for all models on SaaS-Bench and WebArena-Verified. It supports screenshots, DOM snapshots, batched tool calls and optional time-limited code execution. A plan tree tracks progress and evidence for each subtask.

[Python & CLI quick start](https://github.com/inclusionAI/Agent-Venus/blob/main/venus-browser/README.md)　·　[Chrome extension](https://github.com/inclusionAI/Agent-Venus/blob/main/venus-browser/venus_browser_plugin_v2/README_EN.md)　·　[Browser prompt](https://github.com/inclusionAI/Agent-Venus/blob/main/venus-browser/venus_browser/system.txt)

<a id="citation"></a>
## Citation

```bibtex
@article{venus2026agentvenus,
  title={Agent-Venus: Advancing the Capability–Safety Frontier in Efficient Agentic Intelligence},
  author={Venus Team},
  journal={Technical Report},
  year={2026}
}
```
