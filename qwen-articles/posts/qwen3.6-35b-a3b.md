---
title: "Qwen3.6-35B-A3B: Agentic Coding Power, Now Open to All"
date: 2026-04-15
source: https://qwen.ai/blog?id=qwen3.6-35b-a3b
crawled: 2026-12-22
author: QwenTeam
tags: ["Open-Source"]
---

# Qwen3.6-35B-A3B: Agentic Coding Power, Now Open to All

![Qwen3.6-35B-A3B Main Image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.6/Figures/3.6_35b_a3b_banner.png)

[QWEN STUDIO](https://chat.qwen.ai)
[HUGGING FACE](https://huggingface.co/Qwen/Qwen3.6-35B-A3B)
[MODELSCOPE](https://modelscope.cn/models/Qwen/Qwen3.6-35B-A3B)
[DISCORD](https://discord.gg/yPEP2vHTu4)

Following the launch of [Qwen3.6-Plus](https://qwen.ai/blog?id=qwen3.6), we are excited to open-source **Qwen3.6-35B-A3B** — a sparse yet remarkably capable mixture-of-experts (MoE) model with 35 billion total parameters and only 3 billion active parameters. Despite its efficiency, Qwen3.6-35B-A3B delivers outstanding agentic coding performance, surpassing its predecessor Qwen3.5-35B-A3B by a wide margin and rivaling much larger dense models such as Qwen3.5-27B and Gemma4-31B. Still supporting both multimodal thinking and non-thinking modes, Qwen3.6-35B-A3B works as one of the most versatile open-source models available today. Now, Qwen3.6-35B-A3B is live on Qwen Studio, available through our API, and released as open weights for the community.

- **Qwen3.6-35B-A3B** is a fully open-source MoE model (35B total / 3B active), featuring:
  - exceptional agentic coding capability competitive with much larger models
  - strong multimodal perception and reasoning ability
- You can chat interactively on [Qwen Studio](https://chat.qwen.ai),
  call via API as `Qwen3.6-Flash` on [Alibaba Cloud Model Studio API](https://modelstudio.alibabacloud.com/),
  or download weights from [Hugging Face](https://huggingface.co/Qwen/Qwen3.6-35B-A3B) and [ModelScope](https://modelscope.cn/models/Qwen/Qwen3.6-35B-A3B).

![](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.6/Figures/qwen3.6_35b_a3b_score.png)

## Performance

Below we present comprehensive evaluations of Qwen3.6-35B-A3B against peer-scale models across a wide range of tasks and modalities.

### Language

With only 3B active parameters, Qwen3.6-35B-A3B outperforms the dense 27B-parameter Qwen3.5-27B on several key coding benchmarks and dramatically surpasses its direct predecessor Qwen3.5-35B-A3B, especially on agentic coding and reasoning tasks.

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

### Vision Language

Qwen3.6 is natively multimodal, and Qwen3.6-35B-A3B showcases perception and multimodal reasoning capabilities that far exceed what its size would suggest, with only around 3 billion activated parameters. Across most vision-language benchmarks, its performance matches Claude Sonnet 4.5, and even surpasses it on several tasks. Its strengths are particularly evident in spatial intelligence, where it achieves 92.0 on RefCOCO and 50.8 on ODInW13.

<table><thead><tr><th></th><th>Qwen3.5-27B</th><th>Claude-Sonnet-4.5</th><th>Gemma4-31B</th><th>Gemma4-26BA4B</th><th>Qwen3.5-35B-A3B</th><th>Qwen3.6-35B-A3B</th></tr></thead><tbody><tr><td colspan="7">STEM and Puzzle</td></tr><tr><td>MMMU</td><td>82.3</td><td>79.6</td><td>80.4</td><td>78.4</td><td>81.4</td><td>81.7</td></tr><tr><td>MMMU-Pro</td><td>75.0</td><td>68.4</td><td>76.9*</td><td>73.8*</td><td>75.1</td><td>75.3</td></tr><tr><td>Mathvista(mini)</td><td>87.8</td><td>79.8</td><td>79.3</td><td>79.4</td><td>86.2</td><td>86.4</td></tr><tr><td>ZEROBench_sub</td><td>36.2</td><td>26.3</td><td>26.0</td><td>26.3</td><td>34.1</td><td>34.4</td></tr><tr><td colspan="7">General VQA</td></tr><tr><td>RealWorldQA</td><td>83.7</td><td>70.3</td><td>72.3</td><td>72.2</td><td>84.1</td><td>85.3</td></tr><tr><td>MMBench<sub><small>EN-DEV-v1.1</small></sub></td><td>92.6</td><td>88.3</td><td>90.9</td><td>89.0</td><td>91.5</td><td>92.8</td></tr><tr><td>SimpleVQA</td><td>56.0</td><td>57.6</td><td>52.9</td><td>52.2</td><td>58.3</td><td>58.9</td></tr><tr><td>HallusionBench</td><td>70.0</td><td>59.9</td><td>67.4</td><td>66.1</td><td>67.9</td><td>69.8</td></tr><tr><td colspan="7">Text Recognition and Document Understanding</td></tr><tr><td>OmniDocBench1.5</td><td>88.9</td><td>85.8</td><td>80.1</td><td>74.4</td><td>89.3</td><td>89.9</td></tr><tr><td>CharXiv(RQ)</td><td>79.5</td><td>67.2</td><td>67.9</td><td>69.0</td><td>77.5</td><td>78.0</td></tr><tr><td>CC-OCR</td><td>81.0</td><td>68.1</td><td>75.7</td><td>74.5</td><td>80.7</td><td>81.9</td></tr><tr><td>AI2D_TEST</td><td>92.9</td><td>87.0</td><td>89.0</td><td>88.3</td><td>92.6</td><td>92.7</td></tr><tr><td colspan="7">Spatial Intelligence</td></tr><tr><td>RefCOCO(avg)</td><td>90.9</td><td>--</td><td>--</td><td>--</td><td>89.2</td><td>92.0</td></tr><tr><td>ODInW13</td><td>41.1</td><td>--</td><td>--</td><td>--</td><td>42.6</td><td>50.8</td></tr><tr><td>EmbSpatialBench</td><td>84.5</td><td>71.8</td><td>--</td><td>--</td><td>83.1</td><td>84.3</td></tr><tr><td>RefSpatialBench</td><td>67.7</td><td>--</td><td>--</td><td>--</td><td>63.5</td><td>64.3</td></tr><tr><td colspan="7">Video Understanding</td></tr><tr><td>VideoMME<sub><small>(w sub.)</small></sub></td><td>87.0</td><td>81.1</td><td>--</td><td>--</td><td>86.6</td><td>86.6</td></tr><tr><td>VideoMME<sub><small>(w/o sub.)</small></sub></td><td>82.8</td><td>75.3</td><td>--</td><td>--</td><td>82.5</td><td>82.5</td></tr><tr><td>VideoMMMU</td><td>82.3</td><td>77.6</td><td>81.6</td><td>76.0</td><td>80.4</td><td>83.7</td></tr><tr><td>MLVU</td><td>85.9</td><td>72.8</td><td>--</td><td>--</td><td>85.6</td><td>86.2</td></tr><tr><td>MVBench</td><td>74.6</td><td>--</td><td>--</td><td>--</td><td>74.8</td><td>74.6</td></tr><tr><td>LVBench</td><td>73.6</td><td>--</td><td>--</td><td>--</td><td>71.4</td><td>71.4</td></tr></tbody></table>

\* Empty cells (--) indicate scores not available or not applicable.

## Build with Qwen3.6-35B-A3B

Qwen3.6-35B-A3B is available as open weights on [Hugging Face](https://huggingface.co/Qwen/Qwen3.6-35B-A3B) and [ModelScope](https://modelscope.cn/models/Qwen/Qwen3.6-35B-A3B) for self-hosting, and through the [Alibaba Cloud Model Studio](https://modelstudio.alibabacloud.com/) API as `qwen3.6-flash`. You can also try it instantly on [Qwen Studio](https://chat.qwen.ai).

The model can be seamlessly integrated with popular third-party coding assistants, including OpenClaw, Claude Code, and Qwen Code, to streamline development workflows and enable efficient, context-aware coding experiences.

### API Usage

This release supports the `preserve_thinking` feature: preserving thinking content from all preceding turns in messages, which is **recommended for agentic tasks**.

#### Alibaba Cloud Model Studio

Alibaba Cloud Model Studio supports industry-standard protocols, including chat completions and responses APIs compatible with OpenAI’s specification, as well as an API interface compatible with Anthropic.

Example code for chat completions API is provided below:

```python
"""
Environment variables (per official docs):
  DASHSCOPE_API_KEY: Your API Key from https://modelstudio.console.alibabacloud.com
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
        "https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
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

For more information, please visit the [API doc](https://modelstudio.console.alibabacloud.com/?tab=doc#/doc/?type=model&url=2840915).

### Coding & Agents

Qwen3.6-35B-A3B features excellent agentic coding capabilities and can be seamlessly integrated into popular third-party coding assistants, including OpenClaw, Claude Code, and Qwen Code.

#### OpenClaw

Qwen3.6-35B-A3B is compatible with [OpenClaw](https://openclaw.ai) (formerly Moltbot / Clawdbot), a self-hosted open-source AI coding agent.
Connect it to [Model Studio](https://www.alibabacloud.com/help/en/model-studio/openclaw) to get a full agentic coding experience in the terminal.
Get started with the following script:

```bash
# Node.js 22+
curl -fsSL https://molt.bot/install.sh | bash   # macOS / Linux

# Set your API key
export DASHSCOPE_API_KEY=<your_api_key>

# Launch OpenClaw
openclaw dashboard # web browser
# openclaw tui # Open a new terminal and start the TUI
```

On first use, edit `~/.openclaw/openclaw.json` to point OpenClaw at Model Studio.
Find or create the following fields and merge them — **do not overwrite the entire file**
to preserve your existing settings:

```json
{
  "models": {
    "mode": "merge",
    "providers": {
      "modelstudio": {
        "baseUrl": "https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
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
        "primary": "modelstudio/qwen3.6-flash"
      },
      "models": {
        "modelstudio/qwen3.6-flash": {}
      }
    }
  }
}
```

#### Qwen Code

Qwen3.6-35B-A3B is compatible with [Qwen Code](https://qwen.ai/qwencode), an open-source AI agent designed for the terminal and deeply optimized for the Qwen Series. Get started with the following script:

```bash
# Node.js 20+
npm install -g @qwen-code/qwen-code@latest

# Start Qwen Code (interactive)
qwen

# Then, in the session:
/help
/auth
```

On first use, you’ll be prompted to sign in. You can run `/auth` anytime to switch authentication methods.

#### Claude Code

Qwen APIs also support the Anthropic API protocol, meaning you can use it with tools like **Claude Code** for elevated coding experience:

```bash
# Install Claude Code
npm install -g @anthropic-ai/claude-code

# Configure environment
export ANTHROPIC_MODEL="qwen3.6-flash"
export ANTHROPIC_SMALL_FAST_MODEL="qwen3.6-flash"
export ANTHROPIC_BASE_URL=https://dashscope-intl.aliyuncs.com/apps/anthropic
export ANTHROPIC_AUTH_TOKEN=<your_api_key>

# Launch the CLI
claude
```

## Summary

Qwen3.6-35B-A3B demonstrates that sparse MoE models can achieve remarkable agentic coding and reasoning capability. With only 3B active parameters, it delivers performance that rivals dense models several times its active size, while also excelling across multimodal benchmarks. As a fully open-source checkpoint, it sets a new standard for what’s possible at its scale.

Looking ahead, we will continue to expand the Qwen3.6 open-source family and push the boundaries of what efficient, open models can accomplish. We are grateful for the community’s feedback and look forward to seeing what you build with Qwen3.6-35B-A3B. Also, Qwen3.6 open-source family keeps expanding, stay tuned for our future releases!

## Citation

Feel free to cite the following article if you find Qwen3.6-35B-A3B helpful:

```bibtex
@misc{qwen36_35b_a3b,
    title = {{Qwen3.6-35B-A3B}: Agentic Coding Power, Now Open to All},
    url = {https://qwen.ai/blog?id=qwen3.6-35b-a3b},
    author = {{Qwen Team}},
    month = {April},
    year = {2026}
}
```
