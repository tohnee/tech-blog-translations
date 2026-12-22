---
title: "Qwen3.6-35B-A3B：智能体编程利器，现已开源"
title_en: "Qwen3.6-35B-A3B: Agentic Coding Power, Now Open to All"
date: 2026-04-15
source: https://qwen.ai/blog?id=qwen3.6-35b-a3b
crawled: 2026-12-22
zh_source: official（官方中文版，非翻译）
---

# Qwen3.6-35B-A3B：智能体编程利器，现已开源

> 原文：[Qwen3.6-35B-A3B: Agentic Coding Power, Now Open to All](https://qwen.ai/blog?id=qwen3.6-35b-a3b) · Qwen 通义千问

![Qwen3.6-35B-A3B Main Image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.6/Figures/3.6_35b_a3b_banner.png)

[QWEN STUDIO](https://chat.qwen.ai)
[HUGGING FACE](https://huggingface.co/Qwen/Qwen3.6-35B-A3B)
[MODELSCOPE](https://modelscope.cn/models/Qwen/Qwen3.6-35B-A3B)
[DISCORD](https://discord.gg/yPEP2vHTu4)

继 [Qwen3.6-Plus](https://qwen.ai/blog?id=qwen3.6) 发布之后，我们非常高兴地宣布开源 **Qwen3.6-35B-A3B** —— 一个稀疏但能力出色的混合专家（MoE）模型，总参数量为350亿，激活参数仅30亿。尽管高效轻量，Qwen3.6-35B-A3B 在智能体编程方面表现卓越，大幅超越前代模型 Qwen3.5-35B-A3B，并可与 Qwen3.5-27B 和 Gemma4-31B 等稠密模型一较高下。该模型依然支持多模态思考与非思考模式，是当前最具通用性的开源模型之一。现在，Qwen3.6-35B-A3B 已在 Qwen Studio 上线，可通过 API 调用，并以开源权重的形式向社区发布。

- **Qwen3.6-35B-A3B** 是一个完全开源的 MoE 模型（总参数 35B / 激活参数 3B），主要特性包括：
  - 卓越的智能体编程能力，可与大得多的模型相媲美
  - 强大的多模态感知与推理能力
- 您可以在 [Qwen Studio](https://chat.qwen.ai) 进行交互对话，
  通过 [阿里云百炼](https://bailian.console.aliyun.com/) 以 `Qwen3.6-Flash` 的名称调用 API，
  或从 [Hugging Face](https://huggingface.co/Qwen/Qwen3.6-35B-A3B) 和 [ModelScope](https://modelscope.cn/models/Qwen/Qwen3.6-35B-A3B) 下载模型权重。

![](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.6/Figures/qwen3.6_35b_a3b_score.png)

## 模型表现

下文将全面展示 Qwen3.6-35B-A3B 与同规模模型在各类任务和模态上的评测对比结果。

### 自然语言

仅凭30亿激活参数，Qwen3.6-35B-A3B 在多项关键编程基准上超越了270亿参数的稠密模型 Qwen3.5-27B，并在智能体编程和推理任务上大幅超越其直接前代 Qwen3.5-35B-A3B。

<table><thead><tr><th></th><th>Qwen3.5-27B</th><th>Gemma4-31B</th><th>Qwen3.5-35BA3B</th><th>Gemma4-26BA4B</th><th>Qwen3.6-35BA3B</th></tr></thead><tbody><tr><td colspan="6">Coding Agent</td></tr><tr><td>SWE-bench Verified</td><td>75.0</td><td>52.0</td><td>70.0</td><td>17.4</td><td>73.4</td></tr><tr><td>SWE-bench Multilingual</td><td>69.3</td><td>51.7</td><td>60.3</td><td>17.3</td><td>67.2</td></tr><tr><td>SWE-bench Pro</td><td>51.2</td><td>35.7</td><td>44.6</td><td>13.8</td><td>49.5</td></tr><tr><td>Terminal-Bench 2.0</td><td>41.6</td><td>42.9</td><td>40.5</td><td>34.2</td><td>51.5</td></tr><tr><td>Claw-Eval <sub><small>Avg</small></sub></td><td>64.3</td><td>48.5</td><td>65.4</td><td>58.8</td><td>68.7</td></tr><tr><td>Claw-Eval <sub><small>Pass^3</small></sub></td><td>46.2</td><td>25.0</td><td>51.0</td><td>28.0</td><td>50.0</td></tr><tr><td>SkillsBench <sub><small>Avg5</small></sub></td><td>27.2</td><td>23.6</td><td>4.4</td><td>12.3</td><td>28.7</td></tr><tr><td>QwenClawBench</td><td>52.2</td><td>41.7</td><td>47.7</td><td>38.7</td><td>52.6</td></tr><tr><td>NL2Repo</td><td>27.3</td><td>15.5</td><td>20.5</td><td>11.6</td><td>29.4</td></tr><tr><td>QwenWebBench</td><td>1068</td><td>1197</td><td>978</td><td>1178</td><td>1397</td></tr><tr><td colspan="6">General Agent</td></tr><tr><td>TAU3-Bench</td><td>68.4</td><td>67.5</td><td>68.9</td><td>59.0</td><td>67.2</td></tr><tr><td>VITA-Bench</td><td>41.8</td><td>43.0</td><td>29.1</td><td>36.9</td><td>35.6</td></tr><tr><td>DeepPlanning</td><td>22.6</td><td>24.0</td><td>22.8</td><td>16.2</td><td>25.9</td></tr><tr><td>Tool Decathlon</td><td>31.5</td><td>21.2</td><td>28.7</td><td>12.0</td><td>26.9</td></tr><tr><td>MCPMark</td><td>36.3</td><td>18.1</td><td>27.0</td><td>14.2</td><td>37.0</td></tr><tr><td>MCP-Atlas</td><td>68.4</td><td>57.2</td><td>62.4</td><td>50.0</td><td>62.8</td></tr><tr><td>WideSearch</td><td>66.4</td><td>35.2</td><td>59.1</td><td>38.3</td><td>60.1</td></tr><tr><td colspan="6">Knowledge</td></tr><tr><td>MMLU-Pro</td><td>86.1</td><td>85.2</td><td>85.3</td><td>82.6</td><td>85.2</td></tr><tr><td>MMLU-Redux</td><td>93.2</td><td>93.7</td><td>93.3</td><td>92.7</td><td>93.3</td></tr><tr><td>SuperGPQA</td><td>65.6</td><td>65.7</td><td>63.4</td><td>61.4</td><td>64.7</td></tr><tr><td>C-Eval</td><td>90.5</td><td>82.6</td><td>90.2</td><td>82.5</td><td>90.0</td></tr><tr><td colspan="6">STEM &amp; Reasoning</td></tr><tr><td>GPQA</td><td>85.5</td><td>84.3</td><td>84.2</td><td>82.3</td><td>86.0</td></tr><tr><td>HLE</td><td>24.3</td><td>19.5</td><td>22.4</td><td>8.7</td><td>21.4</td></tr><tr><td>LiveCodeBench v6</td><td>80.7</td><td>80.0</td><td>74.6</td><td>77.1</td><td>80.4</td></tr><tr><td>HMMT Feb 25</td><td>92.0</td><td>88.7</td><td>89.0</td><td>91.7</td><td>90.7</td></tr><tr><td>HMMT Nov 25</td><td>89.8</td><td>87.5</td><td>89.2</td><td>87.5</td><td>89.1</td></tr><tr><td>HMMT Feb 26</td><td>84.3</td><td>77.2</td><td>78.7</td><td>79.0</td><td>83.6</td></tr><tr><td>IMOAnswerBench</td><td>79.9</td><td>74.5</td><td>76.8</td><td>74.3</td><td>78.9</td></tr><tr><td>AIME26</td><td>92.6</td><td>89.2</td><td>91.0</td><td>88.3</td><td>92.7</td></tr></tbody></table>

\* SWE-Bench Series: Internal agent scaffold (bash + file-edit tools); temp=1.0, top\_p=0.95, 200K context window. We correct some problematic tasks in the public set of SWE-bench Pro and evaluate all baselines on the refined benchmark.<br>
\* Terminal-Bench 2.0: Harbor/Terminus-2 harness; 3h timeout, 32 CPU/48 GB RAM; temp=1.0, top\_p=0.95, top\_k=20, max\_tokens=80K, 256K ctx; avg of 5 runs.<br>
\* SkillsBench: Evaluated via OpenCode on 78 tasks (self-contained subset, excluding API-dependent tasks); avg of 5 runs.<br>
\* NL2Repo: Others are evaluated via Claude Code (temp=1.0, top\_p=0.95, max\_turns=900).<br>
\* QwenClawBench: An internal real-user-distribution Claw agent benchmark (open-sourcing soon); temp=0.6, 256K ctx.<br>
\* QwenWebBench: An internal front-end code generation benchmark; bilingual (EN/CN), 7 categories (Web Design, Web Apps, Games, SVG, Data Visualization, Animation, and 3D); auto-render + multimodal judge (code/visual correctness); BT/Elo rating system.<br>
\* TAU3-Bench: We use the official user model (gpt-5.2, low reasoning effort) + default BM25 retrieval.<br>
\* VITA-Bench: Avg subdomain scores; using claude-4-sonnet as judger, as the official judger (claude-3.7-sonnet) is no longer available.<br>
\* MCPMark: GitHub MCP v0.30.3; Playwright responses truncated at 32K tokens.<br>
\* MCP-Atlas: Public set score; gemini-2.5-pro judger.<br>
\* AIME 26: We use the full AIME 2026 (I & II), where the scores may differ from Qwen 3.5 notes.

### 视觉语言

Qwen3.6 原生支持多模态，Qwen3.6-35B-A3B 以仅约 30 亿激活参数，展现出远超其体量的感知与多模态推理能力。在大多数视觉语言基准上，它的表现已与 Claude Sonnet 4.5 持平，甚至在部分任务上实现超越。其在空间智能上的优势尤为突出：RefCOCO 92.0、ODInW13 50.8。

<table><thead><tr><th></th><th>Qwen3.5-27B</th><th>Claude-Sonnet-4.5</th><th>Gemma4-31B</th><th>Gemma4-26BA4B</th><th>Qwen3.5-35B-A3B</th><th>Qwen3.6-35B-A3B</th></tr></thead><tbody><tr><td colspan="7">STEM and Puzzle</td></tr><tr><td>MMMU</td><td>82.3</td><td>79.6</td><td>80.4</td><td>78.4</td><td>81.4</td><td>81.7</td></tr><tr><td>MMMU-Pro</td><td>75.0</td><td>68.4</td><td>76.9*</td><td>73.8*</td><td>75.1</td><td>75.3</td></tr><tr><td>Mathvista(mini)</td><td>87.8</td><td>79.8</td><td>79.3</td><td>79.4</td><td>86.2</td><td>86.4</td></tr><tr><td>ZEROBench_sub</td><td>36.2</td><td>26.3</td><td>26.0</td><td>26.3</td><td>34.1</td><td>34.4</td></tr><tr><td colspan="7">General VQA</td></tr><tr><td>RealWorldQA</td><td>83.7</td><td>70.3</td><td>72.3</td><td>72.2</td><td>84.1</td><td>85.3</td></tr><tr><td>MMBench<sub><small>EN-DEV-v1.1</small></sub></td><td>92.6</td><td>88.3</td><td>90.9</td><td>89.0</td><td>91.5</td><td>92.8</td></tr><tr><td>SimpleVQA</td><td>56.0</td><td>57.6</td><td>52.9</td><td>52.2</td><td>58.3</td><td>58.9</td></tr><tr><td>HallusionBench</td><td>70.0</td><td>59.9</td><td>67.4</td><td>66.1</td><td>67.9</td><td>69.8</td></tr><tr><td colspan="7">Text Recognition and Document Understanding</td></tr><tr><td>OmniDocBench1.5</td><td>88.9</td><td>85.8</td><td>80.1</td><td>74.4</td><td>89.3</td><td>89.9</td></tr><tr><td>CharXiv(RQ)</td><td>79.5</td><td>67.2</td><td>67.9</td><td>69.0</td><td>77.5</td><td>78.0</td></tr><tr><td>CC-OCR</td><td>81.0</td><td>68.1</td><td>75.7</td><td>74.5</td><td>80.7</td><td>81.9</td></tr><tr><td>AI2D_TEST</td><td>92.9</td><td>87.0</td><td>89.0</td><td>88.3</td><td>92.6</td><td>92.7</td></tr><tr><td colspan="7">Spatial Intelligence</td></tr><tr><td>RefCOCO(avg)</td><td>90.9</td><td>--</td><td>--</td><td>--</td><td>89.2</td><td>92.0</td></tr><tr><td>ODInW13</td><td>41.1</td><td>--</td><td>--</td><td>--</td><td>42.6</td><td>50.8</td></tr><tr><td>EmbSpatialBench</td><td>84.5</td><td>71.8</td><td>--</td><td>--</td><td>83.1</td><td>84.3</td></tr><tr><td>RefSpatialBench</td><td>67.7</td><td>--</td><td>--</td><td>--</td><td>63.5</td><td>64.3</td></tr><tr><td colspan="7">Video Understanding</td></tr><tr><td>VideoMME<sub><small>(w sub.)</small></sub></td><td>87.0</td><td>81.1</td><td>--</td><td>--</td><td>86.6</td><td>86.6</td></tr><tr><td>VideoMME<sub><small>(w/o sub.)</small></sub></td><td>82.8</td><td>75.3</td><td>--</td><td>--</td><td>82.5</td><td>82.5</td></tr><tr><td>VideoMMMU</td><td>82.3</td><td>77.6</td><td>81.6</td><td>76.0</td><td>80.4</td><td>83.7</td></tr><tr><td>MLVU</td><td>85.9</td><td>72.8</td><td>--</td><td>--</td><td>85.6</td><td>86.2</td></tr><tr><td>MVBench</td><td>74.6</td><td>--</td><td>--</td><td>--</td><td>74.8</td><td>74.6</td></tr><tr><td>LVBench</td><td>73.6</td><td>--</td><td>--</td><td>--</td><td>71.4</td><td>71.4</td></tr></tbody></table>

\* Empty cells (--) indicate scores not available or not applicable.

## 开始使用 Qwen3.6-35B-A3B

Qwen3.6-35B-A3B 的开源权重已在 [Hugging Face](https://huggingface.co/Qwen/Qwen3.6-35B-A3B) 和 [ModelScope](https://modelscope.cn/models/Qwen/Qwen3.6-35B-A3B) 上提供，支持本地部署；也可通过 [阿里云百炼](https://bailian.console.aliyun.com/) API 以 `qwen3.6-flash` 的名称调用。此外，您还可以在 [Qwen Studio](https://chat.qwen.ai) 上即时体验。

该模型可以无缝集成到流行的第三方编程助手中，包括 OpenClaw、Claude Code 和 Qwen Code，从而简化开发流程，实现高效且具备上下文感知能力的编码体验。

### API 使用方式

本次发布支持 `preserve_thinking` 功能：在消息中保留所有前序轮次的思维内容，**推荐用于智能体任务**。

#### 阿里云百炼

阿里云百炼支持行业标准协议，包括兼容 OpenAI 规范的聊天补全（chat completions）和响应（responses）API，以及兼容 Anthropic 的 API 接口。

以下是聊天补全 API 的代码示例：

```python
"""
Environment variables (per official docs):
  DASHSCOPE_API_KEY: Your API Key from https://bailian.console.aliyun.com/
  DASHSCOPE_BASE_URL: (optional) Base URL for compatible-mode API.
    - Beijing: https://dashscope.aliyuncs.com/compatible-mode/v1
    - Singapore: https://dashscope-intl.aliyuncs.com/compatible-mode/v1
    - US (Virginia): https://dashscope-us.aliyuncs.com/compatible-mode/v1
  DASHSCOPE_MODEL: (optional) Model name; override for different models.
"""
from openai import OpenAI
import os

api_key = os.environ.get("DASHSCOPE_API_KEY")
if not api_key:
    raise ValueError(
        "DASHSCOPE_API_KEY is required. "
        "Set it via: export DASHSCOPE_API_KEY='your-api-key'"
    )

client = OpenAI(
    api_key=api_key,
    base_url=os.environ.get(
        "DASHSCOPE_BASE_URL",
        "https://dashscope.aliyuncs.com/compatible-mode/v1",
    ),
)

messages = [{"role": "user", "content": "Introduce vibe coding."}]

model = os.environ.get(
    "DASHSCOPE_MODEL",
    "qwen3.6-flash",
)
completion = client.chat.completions.create(
    model=model,
    messages=messages,
    extra_body={
        "enable_thinking": True,
        # "preserve_thinking": True,
    },
    stream=True
)

reasoning_content = ""  # Full reasoning trace
answer_content = ""  # Full response
is_answering = False  # Whether we have entered the answer phase
print("\n" + "=" * 20 + "Reasoning" + "=" * 20 + "\n")

for chunk in completion:
    if not chunk.choices:
        print("\nUsage:")
        print(chunk.usage)
        continue

    delta = chunk.choices[0].delta

    # Collect reasoning content only
    if hasattr(delta, "reasoning_content") and delta.reasoning_content is not None:
        if not is_answering:
            print(delta.reasoning_content, end="", flush=True)
        reasoning_content += delta.reasoning_content

    # Received content, start answer phase
    if hasattr(delta, "content") and delta.content:
        if not is_answering:
            print("\n" + "=" * 20 + "Answer" + "=" * 20 + "\n")
            is_answering = True
        print(delta.content, end="", flush=True)
        answer_content += delta.content
```

更多信息请访问 [API 文档](https://bailian.console.aliyun.com/?tab=doc#/doc/?type=model&url=2840915)。

### 代码及智能体

Qwen3.6-35B-A3B 具备出色的智能体编程能力，可以无缝集成到流行的第三方编程助手中，包括 OpenClaw、Claude Code 和 Qwen Code。

#### OpenClaw

Qwen3.6-35B-A3B 兼容 [OpenClaw](https://openclaw.ai)（原名 Moltbot / Clawdbot），这是一款可自托管的开源 AI 编码智能体。将其连接至 [百炼](https://bailian.console.aliyun.com/?tab=doc#/doc/?type=model&url=3020785)，即可在终端中获得完整的智能体编码体验。请使用以下脚本开始：

```bash
# Node.js 22+
curl -fsSL https://molt.bot/install.sh | bash   # macOS / Linux

# Set your API key
export DASHSCOPE_API_KEY=<your_api_key>

# Launch OpenClaw
openclaw dashboard # web browser
# openclaw tui # Open a new terminal and start the TUI
```

首次使用时，请编辑 `~/.openclaw/openclaw.json` 文件，将 OpenClaw 指向百炼。
找到或创建以下字段并合并它们——**切勿覆盖整个文件**，以保留您现有的设置：

```json
{
  "models": {
    "mode": "merge",
    "providers": {
      "bailian": {
        "baseUrl": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "apiKey": "DASHSCOPE_API_KEY",
        "api": "openai-completions",
        "models": [
          {
            "id": "qwen3.6-flash",
            "name": "qwen3.6-flash",
            "reasoning": true,
            "input": ["text", "image"],
            "contextWindow": 131072,
            "maxTokens": 16384
          }
        ]
      }
    }
  },
  "agents": {
    "defaults": {
      "model": {
        "primary": "bailian/qwen3.6-flash"
      },
      "models": {
        "bailian/qwen3.6-flash": {}
      }
    }
  }
}
```

#### Qwen Code

Qwen3.6-35B-A3B 适配 [Qwen Code](https://qwen.ai/qwencode)，这是一款专为终端设计的开源 AI 智能体，针对 Qwen 系列进行了深度优化。请使用以下脚本开始：

```bash
# Node.js 20+
npm install -g @qwen-code/qwen-code@latest

# Start Qwen Code (interactive)
qwen

# Then, in the session:
/help
/auth
```

首次使用时，系统会提示您登录。您可以随时运行 `/auth` 来切换认证方式。

#### Claude Code

Qwen API 也支持 Anthropic API 协议，这意味着您可以将其与 **Claude Code** 等工具配合使用，以获得更优质的编码体验：

```bash
# Install Claude Code
npm install -g @anthropic-ai/claude-code

# Configure environment
export ANTHROPIC_MODEL="qwen3.6-flash"
export ANTHROPIC_SMALL_FAST_MODEL="qwen3.6-flash"
export ANTHROPIC_BASE_URL=https://dashscope.aliyuncs.com/apps/anthropic
export ANTHROPIC_AUTH_TOKEN=<your_api_key>

# Launch the CLI
claude
```

## 总结

Qwen3.6-35B-A3B 表明，稀疏 MoE 模型可以实现卓越的智能体编程和推理能力。仅凭30亿激活参数，它便能够交付与数倍于其激活规模的稠密模型相当的性能，同时在多模态基准上同样表现出色。作为完全开源的模型权重，它为该规模下的模型能力树立了新的标杆。

展望未来，我们将继续扩展 Qwen3.6 开源家族，并不断拓展高效开源模型所能实现的边界。我们由衷感谢社区的宝贵反馈，并期待看到大家利用 Qwen3.6-35B-A3B 创造出的精彩成果。Qwen3.6 开源家族正在持续壮大，敬请关注我们的后续发布！

## 引用

如果 Qwen3.6-35B-A3B 对你有所帮助，欢迎引用以下文章：

```bibtex
@misc{qwen36_35b_a3b,
    title = {{Qwen3.6-35B-A3B}: Agentic Coding Power, Now Open to All},
    url = {https://qwen.ai/blog?id=qwen3.6-35b-a3b},
    author = {{Qwen Team}},
    month = {April},
    year = {2026}
}
```
