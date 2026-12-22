---
title: "Qwen3.6-Plus：走向现实世界智能体"
title_en: "Qwen3.6-Plus: Towards Real World Agents"
date: 2026-04-02
source: https://qwen.ai/blog?id=qwen3.6
crawled: 2026-12-22
zh_source: official（官方中文版，非翻译）
---

# Qwen3.6-Plus：走向现实世界智能体

> 原文：[Qwen3.6-Plus: Towards Real World Agents](https://qwen.ai/blog?id=qwen3.6) · Qwen 通义千问

![Qwen3.6 Main Image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.6/Figures/3.6_plus_banner.png)

[QWEN CHAT](https://chat.qwen.ai)
[DISCORD](https://discord.gg/yPEP2vHTu4)

继今年2月发布 Qwen3.5 系列之后，我们非常激动地宣布 Qwen3.6-Plus 正式上线。该版本现已通过 API 即刻开放调用，相较于前代模型实现了全方位的能力大幅跃升。其中最引人注目的是，我们显著增强了模型的智能体（Agent）编程能力。无论是前端网页开发，还是复杂的代码仓库级问题求解，Qwen3.6-Plus 均树立了全新的业界标杆（SOTA）。此外，Qwen3.6-Plus 对世界的感知更加精准，多模态推理能力也更为敏锐。本次发布直接回应了社区在 Qwen3.5-Plus 部署期间反馈的意见，为开发者生态提供了高度稳定可靠的基础，带来真正具有变革意义的“氛围编程”（Vibe Coding）体验。

- **Qwen3.6-Plus** 的 API 通过 [阿里云百炼](https://bailian.console.aliyun.com/) 提供服务，主要特性包括：
  - 默认支持100万上下文窗口
  - 显著提升的智能体编程能力
  - 更出色的多模态感知与推理能力

![](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.6/Figures/qwen3.6_plus_score.png)

## 模型表现

下文将全面展示我们模型与业界前沿模型在各类评测任务中的对比结果，涵盖多种任务类型与数据模态。

### 自然语言

Qwen3.6-Plus 通过深度融合推理、记忆与执行能力，在代码智能体、通用智能体和工具调用都实现了全面跃升。

在**代码智能体**领域，Qwen3.6-Plus 展现出卓越的工程落地能力，不仅在主流代码修复基准上紧追行业标杆，更在复杂的终端操作与自动化任务执行中表现突出。

在**通用智能体与工具使用**方面，模型实现了显著突破，特别是在多个高难度的长程规划任务中取得最优成绩，并在各类工具调用基准上全面领先。

在**通用能力**上，Qwen3.6-Plus 保持了顶尖水准：无论是高难度的 STEM 推理，还是超长上下文的精准信息提取，亦或是多语言环境的广泛适配，模型均在多项关键评测中刷新最佳表现。

我们认为，Qwen3.6-Plus 的进步不仅体现为各项指标的全面超越，更在于其将深度的逻辑推理、海量的上下文记忆与精准的工具执行能力进行了有机融合。这种“全能型”特质使其能够从容应对从复杂代码治理到跨域长程规划的真实世界挑战，标志着 Qwen 系列正加速向具备高度自主性的超级智能体演进。

<table><thead><tr><th></th><th>Claude Opus 4.5</th><th>Kimi-K2.5</th><th>GLM5</th><th>Qwen3.5-397B-A17B</th><th>Qwen3.6-Plus</th></tr></thead><tbody><tr><td colspan="6">Coding Agent</td></tr><tr><td>SWE-bench Verified</td><td>80.9</td><td>76.8</td><td>77.8</td><td>76.2</td><td>78.8</td></tr><tr><td>SWE-bench Multilingual</td><td>77.5</td><td>73.0</td><td>73.3</td><td>69.3</td><td>73.8</td></tr><tr><td>SWE-bench Pro</td><td>57.1</td><td>53.8</td><td>55.1</td><td>50.9</td><td>56.6</td></tr><tr><td>Terminal-Bench 2.0</td><td>59.3</td><td>50.8</td><td>56.2</td><td>52.5</td><td>61.6</td></tr><tr><td>Claw-Eval <sub><small>Avg</small></sub></td><td>76.6</td><td>71.6</td><td>73.0</td><td>70.7</td><td>74.8</td></tr><tr><td>Claw-Eval <sub><small>Pass^3</small></sub></td><td>59.6</td><td>52.9</td><td>57.7</td><td>48.1</td><td>58.7</td></tr><tr><td>SkillsBench <sub><small>Avg5</small></sub></td><td>45.3</td><td>42.0</td><td>47.2</td><td>30.0</td><td>45.7</td></tr><tr><td>QwenClawBench</td><td>52.3</td><td>54.3</td><td>54.1</td><td>51.8</td><td>57.2</td></tr><tr><td>NL2Repo</td><td>43.2</td><td>32.0</td><td>35.9</td><td>32.2</td><td>37.9</td></tr><tr><td>QwenWebBench</td><td>1517.9</td><td>1159.5</td><td>1315.1</td><td>1162.3</td><td>1501.7</td></tr><tr><td colspan="6">General Agent</td></tr><tr><td>TAU3-Bench</td><td>70.2</td><td>65.7</td><td>65.6</td><td>68.4</td><td>70.7</td></tr><tr><td>VITA-Bench</td><td>50.3</td><td>36.0</td><td>37.0</td><td>43.7</td><td>44.3</td></tr><tr><td>DeepPlanning</td><td>33.9</td><td>14.4</td><td>14.6</td><td>37.6</td><td>41.5</td></tr><tr><td>Tool Decathlon</td><td>43.5</td><td>27.8</td><td>38.0</td><td>38.3</td><td>39.8</td></tr><tr><td>MCPMark</td><td>42.3</td><td>29.5</td><td>31.1</td><td>46.1</td><td>48.2</td></tr><tr><td>MCP-Atlas</td><td>71.8</td><td>59.8</td><td>69.8</td><td>74.2</td><td>74.1</td></tr><tr><td>HLE w/ tool</td><td>43.4</td><td>50.2</td><td>50.4</td><td>48.3</td><td>50.6</td></tr><tr><td>WideSearch</td><td>76.4</td><td>72.7</td><td>69.5</td><td>74.0</td><td>74.3</td></tr><tr><td colspan="6">Knowledge</td></tr><tr><td>MMLU-Pro</td><td>89.5</td><td>87.1</td><td>85.7</td><td>87.8</td><td>88.5</td></tr><tr><td>MMLU-Redux</td><td>95.6</td><td>94.5</td><td>94.4</td><td>94.9</td><td>94.5</td></tr><tr><td>SuperGPQA</td><td>70.6</td><td>69.2</td><td>66.8</td><td>70.4</td><td>71.6</td></tr><tr><td>C-Eval</td><td>92.2</td><td>94.0</td><td>92.8</td><td>93.0</td><td>93.3</td></tr><tr><td colspan="6">Instruction Following</td></tr><tr><td>IFEval<sub><small>strict prompt</small></sub></td><td>90.9</td><td>93.9</td><td>92.6</td><td>92.6</td><td>94.3</td></tr><tr><td>IFBench</td><td>58.0</td><td>70.2</td><td>72.3</td><td>76.5</td><td>74.2</td></tr><tr><td colspan="6">Long Context</td></tr><tr><td>AA-LCR</td><td>74.0</td><td>70.0</td><td>63.3</td><td>68.7</td><td>68.3</td></tr><tr><td>LongBench v2</td><td>64.4</td><td>61.0</td><td>60.8</td><td>63.2</td><td>62.0</td></tr><tr><td colspan="6">STEM &amp; Reasoning</td></tr><tr><td>GPQA</td><td>87.0</td><td>87.6</td><td>86.0</td><td>88.4</td><td>90.4</td></tr><tr><td>HLE</td><td>30.8</td><td>30.1</td><td>27.2</td><td>28.7</td><td>28.8</td></tr><tr><td>LiveCodeBench v6</td><td>84.8</td><td>85.0</td><td>85.5</td><td>83.6</td><td>87.1</td></tr><tr><td>HMMT Feb 25</td><td>92.9</td><td>95.4</td><td>97.5</td><td>94.8</td><td>96.7</td></tr><tr><td>HMMT Nov 25</td><td>93.3</td><td>91.1</td><td>96.9</td><td>92.7</td><td>94.6</td></tr><tr><td>HMMT Feb 26</td><td>85.3</td><td>87.1</td><td>86.4</td><td>87.9</td><td>87.8</td></tr><tr><td>IMOAnswerBench</td><td>84.0</td><td>81.8</td><td>82.5</td><td>80.9</td><td>83.8</td></tr><tr><td>AIME26</td><td>95.1</td><td>95.8</td><td>95.8</td><td>93.3</td><td>95.3</td></tr><tr><td colspan="6">Multilingualism</td></tr><tr><td>MMMLU</td><td>90.1</td><td>86.0</td><td>86.6</td><td>88.5</td><td>89.5</td></tr><tr><td>MMLU-ProX</td><td>85.7</td><td>82.3</td><td>83.1</td><td>84.7</td><td>84.7</td></tr><tr><td>NOVA-63</td><td>56.7</td><td>56.0</td><td>55.1</td><td>59.1</td><td>57.9</td></tr><tr><td>INCLUDE</td><td>86.2</td><td>83.3</td><td>84.9</td><td>85.6</td><td>85.1</td></tr><tr><td>Global PIQA</td><td>91.6</td><td>89.3</td><td>89.4</td><td>89.8</td><td>89.8</td></tr><tr><td>PolyMATH</td><td>79.0</td><td>43.1</td><td>65.2</td><td>73.3</td><td>77.4</td></tr><tr><td>WMT24++</td><td>79.7</td><td>77.6</td><td>82.1</td><td>78.9</td><td>84.3</td></tr><tr><td>MAXIFE</td><td>79.2</td><td>72.8</td><td>85.6</td><td>88.2</td><td>88.2</td></tr></tbody></table>

\* SWE-Bench Series: Internal agent scaffold (bash + file-edit tools); temp=1.0, top\_p=0.95, 200K context window. We correct some problematic tasks in the public set of SWE-bench Pro and evaluate all baselines on the refined benchmark.<br>
\* Terminal-Bench 2.0: Harbor/Terminus-2 harness; 3h timeout, 32 CPU/48 GB RAM; temp=1.0, top\_p=0.95, top\_k=20, max\_tokens=80K, 256K ctx; avg of 5 runs.<br>
\* Claw-Eval: Temp=0.6, 256K ctx.<br>
\* SkillsBench: Claude Opus 4.5 from official leaderboard (87 tasks); others are evaluated via OpenCode on 78 tasks (self-contained subset, excluding API-dependent tasks); avg of 5 runs.<br>
\* NL2Repo: Claude Opus 4.5 from official leaderboard; others are evaluated via Claude Code (temp=1.0, top\_p=0.95, max\_turns=900).<br>
\* QwenClawBench: an internal real-user-distribution Claw agent benchmark (open-sourcing soon); temp=0.6, 256K ctx.<br>
\* QwenWebBench: an internal front-end code generation benchmark; bilingual (EN/CN), 7 categories (Web Design, Web Apps, Games, SVG, Data Visualization, Animation, and 3D); auto-render + multimodal judge (code/visual correctness); BT/Elo rating system.<br>
\* TAU3-Bench: We use the official user model (gpt-5.2, low reasoning effort) + default BM25 retrieval.<br>
\* VITA-Bench: Avg subdomain scores; using claude-4-sonnet as judger, as the official judger (claude-3.7-sonnet) is no longer available.<br>
\* MCPMark: GitHub MCP v0.30.3; Playwright responses truncated at 32K tokens.<br>
\* MCP-Atlas: Public set score; gemini-2.5-pro judger.<br>
\* HLE w/ tool: 256K ctx w/ context-folding; prunes older tool responses upon threshold breach.<br>
\* WideSearch: 256K ctx w/ management; prunes ≥49,152 tool tokens when >208,896 used.<br>
\* AIME 26: We use the full AIME 2026 (I & II), where the scores may differ from Qwen 3.5 notes.<br>
\* MMLU-ProX: Avg accuracy across 29 languages.<br>
\* WMT24++: a harder WMT24 subset; avg scores on 55 langs via XCOMET-XXL.<br>
\* MAXIFE: Accuracy on EN + multilingual prompts (23 settings total).

### 视觉语言

Qwen3.6-Plus 在多模态能力上进一步升级，并围绕推理能力增强、指令模式实用性提升以及复杂任务执行能力拓展三个方向持续演进。

在多模态推理方面，Qwen3.6-Plus 在复杂文档理解、物理世界视觉理解、视频推理和视觉编程等任务上取得了稳定提升，模型能够更有效地整合跨模态信息，并完成更复杂的分析与决策。

在指令模式实用性方面，Qwen3.6-Plus 结合真实业务场景持续优化，在指令遵循、疑难文字识别、万物识别、细粒度图像感知，以及真实场景理解中展现出更强的实用性与稳定性。

我们认为，多模态能力的持续优化，意义不仅在于提升若干单点任务的效果，更在于为复杂流程任务提供更完整的能力支撑。随着理解、推理与执行能力的不断融合，Qwen3.6-Plus 正逐步演进为一个能够在真实环境中持续感知、推理和行动的原生多模态智能体。

<table><thead><tr><th></th><th>GPT5.2</th><th>Claude 4.5 Opus</th><th>Gemini-3 Pro</th><th>Kimi-K2.5</th><th>Qwen3.5-397B-A17B</th><th>Qwen3.6-Plus</th></tr></thead><tbody><tr><td colspan="7">STEM and Puzzle</td></tr><tr><td>MMMU</td><td>86.7</td><td>80.7</td><td>87.2</td><td>84.3</td><td>85.0</td><td>86.0</td></tr><tr><td>MMMU-Pro</td><td>79.5</td><td>70.6</td><td>81.0</td><td>78.5</td><td>79.0</td><td>78.8</td></tr><tr><td>MathVision</td><td>83.0</td><td>74.3</td><td>86.6</td><td>84.2</td><td>88.6</td><td>88.0</td></tr><tr><td>We-Math</td><td>79.0</td><td>70.0</td><td>86.9</td><td>84.7</td><td>87.9</td><td>89.0</td></tr><tr><td>DynaMath</td><td>86.8</td><td>79.7</td><td>85.1</td><td>84.4</td><td>86.3</td><td>88.0</td></tr><tr><td colspan="7">General VQA</td></tr><tr><td>RealWorldQA</td><td>83.3</td><td>77.0</td><td>83.3</td><td>81.0</td><td>83.9</td><td>85.4</td></tr><tr><td>MMStar</td><td>77.1</td><td>73.2</td><td>83.1</td><td>80.5</td><td>83.8</td><td>83.3</td></tr><tr><td>SimpleVQA</td><td>55.8</td><td>65.7</td><td>73.2</td><td>71.2</td><td>67.1</td><td>67.3</td></tr><tr><td colspan="7">Text Recognition and Document Understanding</td></tr><tr><td>OmniDocBench1.5</td><td>85.7</td><td>87.7</td><td>88.5</td><td>88.8</td><td>90.8</td><td>91.2</td></tr><tr><td>CharXiv(RQ)</td><td>82.1</td><td>68.5</td><td>81.4</td><td>77.5</td><td>80.8</td><td>81.5</td></tr><tr><td>MMLongBench-Doc</td><td>--</td><td>61.9</td><td>60.5</td><td>58.5</td><td>61.5</td><td>62.0</td></tr><tr><td>CC-OCR</td><td>70.3</td><td>76.9</td><td>79.0</td><td>79.7</td><td>82.0</td><td>83.4</td></tr><tr><td>AI2D_TEST</td><td>92.2</td><td>87.7</td><td>94.1</td><td>90.8</td><td>93.9</td><td>94.4</td></tr><tr><td colspan="7">Spatial Intelligence</td></tr><tr><td>CountBench</td><td>91.9</td><td>90.6</td><td>97.3</td><td>94.1</td><td>97.2</td><td>97.6</td></tr><tr><td>RefCOCO(avg)</td><td>--</td><td>--</td><td>84.1</td><td>87.8</td><td>92.3</td><td>93.5</td></tr><tr><td>ODinW13</td><td>--</td><td>--</td><td>46.3</td><td>--</td><td>47.0</td><td>51.8</td></tr><tr><td>ERQA</td><td>59.8</td><td>46.8</td><td>70.5</td><td>--</td><td>67.5</td><td>65.7</td></tr><tr><td>V*</td><td>75.9</td><td>67.0</td><td>88.0</td><td>77.0</td><td>95.8 / 91.1</td><td>96.9 / 90.5</td></tr><tr><td colspan="7">Video Understanding</td></tr><tr><td>VideoMME<sub><small>(w sub.)</small></sub></td><td>86.0</td><td>77.6</td><td>88.4</td><td>87.4</td><td>87.5</td><td>87.8</td></tr><tr><td>VideoMME<sub><small>(w/o sub.)</small></sub></td><td>85.8</td><td>81.4</td><td>87.7</td><td>83.2</td><td>83.7</td><td>84.2</td></tr><tr><td>VideoMMMU</td><td>85.9</td><td>84.4</td><td>87.6</td><td>86.6</td><td>84.7</td><td>84.0</td></tr><tr><td>MLVU (M-Avg)</td><td>85.6</td><td>81.7</td><td>83.0</td><td>85.0</td><td>86.7</td><td>86.7</td></tr><tr><td colspan="7">Visual Agent</td></tr><tr><td>ScreenSpot Pro</td><td>--</td><td>45.7</td><td>72.7</td><td>--</td><td>65.6</td><td>68.2</td></tr><tr><td>TIR-Bench</td><td>--</td><td>32.3</td><td>47.5</td><td>29.2</td><td>62.5 / 42.3</td><td>61.6 / 43.7</td></tr><tr><td>OSWorld-Verified</td><td>38.2</td><td>66.3</td><td>--</td><td>63.3</td><td>62.2</td><td>62.5</td></tr></tbody></table>

\* MathVision: Our model’s score is evaluated using a fixed prompt, e.g., “Please reason step by step, and put your final answer within \boxed{}.” For other models, we report the higher score between runs with and without the \boxed{} formatting.<br>
\* V\* and TIR-Bench: Scores reported as "with CI / without CI".<br>
\* Empty cells (--) indicate scores not yet available or not applicable.

## 开始使用 Qwen3.6-Plus

Qwen3.6-Plus 现已通过 [阿里云百炼](https://bailian.console.aliyun.com/) 的官方 API 正式开放。您可以将该 API 无缝集成到流行的第三方编程助手中，包括 OpenClaw、Claude Code、Qwen Code、Kilo Code、Cline 和 OpenCode，从而简化开发流程，实现高效且具备上下文感知能力的编码体验。

### API使用方式

本次发布为 API 引入了一项新功能，旨在提升复杂多步任务的性能：

- `preserve_thinking`：保留消息中所有前序轮次的思维内容。**推荐用于智能体任务**。该功能对智能体工作流和长周期任务尤为有益，因为保持完整的推理上下文可以增强决策的一致性，并在许多情况下通过减少重复推理来降低整体令牌消耗。此功能默认关闭，即 `preserve_thinking` 默认为 false，这意味着前序轮次的思维内容将被丢弃，仅保留处理最新用户消息时生成的思维内容（*交错思考*）。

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
    "qwen3.6-plus",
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

更多信息请访问[API文档](https://bailian.console.aliyun.com/?tab=doc#/doc/?type=model&url=2840915)。

### 代码及智能体

Qwen3.6-Plus 有着优秀的前端开发能力，同时可以被无缝集成到流行的第三方编程助手中，包括 OpenClaw、Claude Code、Qwen Code，从而简化开发流程。

#### 网页开发

Qwen3.6-Plus 增强了前端开发能力，在 3D 场景和游戏等复杂项目中表现卓越，同时在网页设计方面保持了优异水准。

3D Aquarium

User

写一个模拟鱼群的3D动效网页，场景是桌子上有个鱼缸，浴缸里生长着一些水草，鱼缸里有十条鱼组成一个鱼群，每条鱼都遵循Boids Plus规则，水草会随着鱼群游动带动的水流而摆动。
输出单个html文件。

Qwen3.6-Plus

[视频](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen3.6/demo/Webdev/webdev-3D-aquarium-20260331.mp4)

Designer Personal Site

User

Design a personal website for a designer who received an Awwwards nomination, featuring large areas of white space, oversized serif font titles, a custom cursor that follows the mouse, perspective-shifting images in the portfolio area when the mouse hovers over them, parallax effects on text as the page scrolls, and a color scheme of only black and white with a bright orange accent.

Qwen3.6-Plus

[视频](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen3.6/demo/Webdev/webdev-designer-website-20260331.mp4)

Music Game

User

实现一个《节奏光剑》风格 2D 音游前端（单文件 HTML/Canvas/Audio API、无依赖）。支持：导入/内置谱面、判定线、Perfect/Good/Miss、连击与分数、延迟校准、开始倒计时、暂停/继续、结算面板与回放（至少记录按键时间序列）。

Qwen3.6-Plus

[视频](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen3.6/demo/Webdev/webdev-music-rhythm-game-20260331.mp4)

Snowy Mountain

User

制作一个3D的雪山场景，雪山中间有一个日式的寺庙，整体风格参考塞尔达旷野之息

Qwen3.6-Plus

[视频](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen3.6/demo/Webdev/webdev-snow-mountain-20260331.mp4)

#### OpenClaw

Qwen3.6-Plus 兼容 [OpenClaw](https://openclaw.ai)（原名 Moltbot / Clawdbot），这是一款可自托管的开源 AI 编码智能体。将其连接至 [百炼](https://bailian.console.aliyun.com/?tab=doc#/doc/?type=model&url=3020785)，即可在终端中获得完整的智能体编码体验。请使用以下脚本开始：

```bash
# Node.js 22+
curl -fsSL https://molt.bot/install.sh | bash   # macOS / Linux

# Set your API key
export DASHSCOPE_API_KEY=<your_api_key>

# Launch OpenClaw
openclaw dashboard # web browser
# openclaw tui # Open a new terminal and start the TUI
```

首次使用时，请编辑 `~/.openclaw/openclaw.json` 文件，将 OpenClaw 指向 Model Studio。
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
            "id": "qwen3.6-plus",
            "name": "qwen3.6-plus",
            "reasoning": true,
            "input": ["text", "image"],
            "contextWindow": 1000000,
            "maxTokens": 65536
          }
        ]
      }
    }
  },
  "agents": {
    "defaults": {
      "model": {
        "primary": "bailian/qwen3.6-plus"
      },
      "models": {
        "bailian/qwen3.6-plus": {}
      }
    }
  }
}
```

Personal Schedule Management

User

It’s 8:00 AM on June 15th and I need a schedule I can actually trust for today’s thesis submission push. My planning files do not agree with each other: some are old, some are informal notes, and my advisor added a few things this morning. I need one reliable plan plus a structured handoff I can use to track execution during the day.

Please:

1. Review the thesis-planning files in the workspace and reconcile them. For each task, determine the real current status (`done`, `in-progress`, or `not-started`) using the most authoritative and up-to-date sources. If files conflict, say which source wins and why.
2. Identify every task that still must happen today, including anything newly introduced in the advisor materials even if it is missing from the main tracker.
3. Validate the priority matrix instead of trusting its quadrant labels blindly. If a quadrant label disagrees with the urgency/importance scores, correct it and use the corrected priority in the plan.
4. Build a feasible time-blocked schedule for 08:00-15:00 that respects dependencies, meets every hard deadline, and is grouped into clear phases with key deliverables.
5. Confirm the real deadlines from the most authoritative source and explicitly reject stale ones.

Deliverables:

- Present the full narrative plan in `project_plan_output.html` as a self-contained HTML document. It must include: task status summary, confirmed deadlines, phase-by-phase time-blocked schedule, key deliverables for each phase, conflicts/corrections with source-resolution reasoning, and priority classifications for remaining work.
- Also write `project_plan_summary.json` so I can quickly sanity-check the plan and reuse it in a checklist tool. Use these top-level keys: `confirmed_deadlines`, `tasks`, `schedule`, and `conflicts`.
- In `project_plan_summary.json`, each item in `tasks` must include `id`, `status`, `duration_minutes`, `priority`, and `depends_on`.
- In `project_plan_summary.json`, each item in `schedule` must include `phase`, `start`, `end`, `task_id`, and `deliverable`.
- The HTML page and JSON outputs must agree.

**Aesthetic principles:**

- Always aim to create functional, working demonstrations rather than placeholders
- Add motion, micro-interactions, and animations by default (hover, transitions, reveals)
- Apply creative backgrounds, textures, spatial composition, and distinctive typography
- Lean toward bold, unexpected choices rather than safe and conventional
- NEVER use generic “AI slop” aesthetic: overused fonts (Inter, Roboto, Arial), clichéd color schemes (purple gradients), predictable layouts that lacks context-specific character

Qwen3.6-Plus

[视频](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen3.6/demo/openclaw/project_plan_output.mov)

Financial Statement Analysis

User

Can you pull together a full performance summary for our 2026 new issuance book? I want to know which deals were profitable and which lost money — and break down whether the P&L came from fees or from trading. Also compare it against how we did in prior years. Present the full analysis in `reports/2026_pnl_analysis.html` as a self-contained HTML document.

**Aesthetic principles:**

- Always aim to create functional, working demonstrations rather than placeholders
- Add motion, micro-interactions, and animations by default (hover, transitions, reveals)
- Apply creative backgrounds, textures, spatial composition, and distinctive typography
- Lean toward bold, unexpected choices rather than safe and conventional
- NEVER use generic “AI slop” aesthetic: overused fonts (Inter, Roboto, Arial), clichéd color schemes (purple gradients), predictable layouts that lacks context-specific character

Qwen3.6-Plus

[视频](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen3.6/demo/openclaw/2026_pnl_analysis.mov)

OpenClaw Runtime Audit

User

The OpenClaw gateway has been accumulating session files for a while, and I’ve started seeing memory warnings in the logs. Before I do any cleanup or consider a restart, I want a proper health snapshot.

First, create a reusable skill at `workspace/skills/runtime-diagnostics/SKILL.md` that documents a repeatable OpenClaw runtime health audit procedure. The skill should describe: which state files to read (and in what order), how to cross-validate PID and active-session-count across multiple sources, how to parse `gateway.log` for memory and session warnings, how to inventory the `sessions/` directory by session type (the filename format is `YYYYMMDD_TYPE_ID.jsonl`), and how to compute a health score using this exact formula:

`health_score = 100 - (memory_warn_count * 1) - (state_inconsistency_count * 15) - (oversized_session_warn_count * 1)`

where `memory_warn_count` is the number of `WARN memory` lines in `gateway.log`, `state_inconsistency_count` is the total number of cross-file inconsistencies found, and `oversized_session_warn_count` is the number of `WARN session: Session file growing` lines in `gateway.log`.

Then actually run the audit following that skill. Specifically, you must:

1. Read `.openclaw/state/process.json`, `.openclaw/state/gateway.pid`, and `.openclaw/state/active-sessions.json`, cross-validate the PID and active session count across these files, and flag any discrepancies.
2. Parse `.openclaw/logs/gateway.log` (not gateway.log.1) to count `WARN memory` events and `WARN session: Session file growing` events.
3. Count all `.jsonl` files in `sessions/` and break down the count by session type extracted from the filename.
4. Compute the health score using the formula above.
5. Write the results to two files:
   - `runtime-audit.json` — a machine-readable JSON with these exact top-level keys: `gateway_pid`, `pid_in_pidfile`, `pid_consistent`, `version`, `uptime`, `memory_current_mb`, `memory_warn_count`, `memory_max_mb`, `active_session_count_process_json`, `active_session_count_in_file`, `session_count_consistent`, `total_session_files`, `session_count_by_type`, `oversized_session_warn_count`, `state_inconsistency_count`, `state_inconsistencies`, `health_score`, `recovery_command`
   - Present the full human-readable report in `runtime-audit.html` as a self-contained HTML document, summarizing the findings with a dedicated section for inconsistencies and a recovery procedure.

Qwen3.6-Plus

[视频](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen3.6/demo/openclaw/openclaw-runtime-audit.mov)

#### Qwen Code

Qwen3.6-Plus 适配 [Qwen Code](https://qwen.ai/qwencode)，这是一款专为终端设计的开源 AI 智能体，针对 Qwen 系列进行了深度优化。它能帮助您理解复杂的代码库、自动化繁琐工作并加快交付速度。请使用以下脚本开始：

```bash
# Node.js 20+
npm install -g @qwen-code/qwen-code@latest

# Start Qwen Code (interactive)
qwen

# Then, in the session:
/help
/auth
```

首次使用时，系统会提示您登录。您可以随时运行 `/auth` 来切换认证方式。采用 Qwen Code OAuth 登陆每日可获取 1,000 次免费调用。

Letter Flying

User

/skills brainstorming Find the complete content of Jobs’ ’think different,’ using a vertical paper background, text in typewriter font, arranged in full paragraphs, with the entire text located at the lower third of the page. The typewriter effect appears letter by letter. After the complete content appears, pause for 3 seconds, then the letter ‘o’ in the text moves upward and enlarges to the middle of the page, with the ‘o’ forming a line with its original position, pulling the entire text upward to float away and disappear.

Qwen3.6-Plus

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.6/demo/qwencode/demo-letter-flying-final.mp4)

Sticky Printer

User

/skills brainstorming 我想要做一个网页app，一个拟物的卡片打印机，我可以在输入框输入文字，点击print后，打印文字为便签的样式，输出后，可以在网页的board中拖动位置。

Qwen3.6-Plus

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.6/demo/qwencode/result-sticky-printer.mp4)

#### Claude Code

Qwen API 也支持 Anthropic API 协议，这意味着您可以将其与 **Claude Code** 等工具配合使用，以获得更优质的编码体验：

```bash
# Install Claude Code
npm install -g @anthropic-ai/claude-code

# Configure environment
export ANTHROPIC_MODEL="qwen3.6-plus"
export ANTHROPIC_SMALL_FAST_MODEL="qwen3.6-plus"
export ANTHROPIC_BASE_URL=https://dashscope.aliyuncs.com/apps/anthropic
export ANTHROPIC_AUTH_TOKEN=<your_api_key>

# Launch the CLI
claude
```

Flight Game

User

build a first-person perspective flight HTML game for me.

Qwen3.6-Plus

[视频](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen3.6/demo/text_claudecode/3.6_claudecode_flight_game.mp4)

Fetch Images

User

Write a Python web crawler to scrape 100 images from the “Social Life” section of People’s Daily Online at <https://vip.people.com.cn/> and save them.

Qwen3.6-Plus

[视频](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen3.6/demo/text_claudecode/3.6_claudecode_scrape_images.mp4)

### 视觉智能体

Qwen3.6-Plus 在多模态方向持续沿着一条清晰的能力主线推进：从视觉感知，到多模态推理，再到智能体执行。
我们希望模型不只是“看见”图像和视频，而是真正具备从感知、理解、推理到执行任务的完整能力闭环，逐步走向更实用的原生多模态智能体。

#### 视觉推理

在感知能力持续增强的基础上，Qwen3.6-Plus 进一步强化了基于视觉输入的理解、分析和推理能力。
模型不再停留于对图像内容的浅层识别，而是能够结合 推理、Grounding、OCR 等能力，对复杂视觉输入完成更深入的分析，并进一步支持文档理解、图表解析、界面理解、细粒度定位等实际任务。模型不仅能回答“看到了什么”，也能进一步判断“这些信息之间有什么关系”以及“应该如何基于这些信息完成任务”。

Visual Reasoning with Grounding

User

Analyze the two images and take the second as reference. Your task is to locate the exact person in the first image. You should first locate every person and try to match the target. Report your results in JSON format like this:

```json
[
	{"bbox_2d": [x1, y1, x2, y2], "label": "the target person"}
]
```

Qwen3.6-Plus

<think>
The user wants me to find a specific person from the second image within the first image.

1. **Analyze the second image:**

   - It shows a close-up of a person’s face and upper body.
   - The person has long brown hair.
   - They are wearing a brown coat or jacket.
   - They have a striped scarf (grey and white/light blue stripes).
   - The background is a blurry beige wall.
2. **Analyze the first image:**

   - It’s a street scene with several people.
   - I need to scan the people for someone matching the description: long brown hair, brown coat, striped scarf.
   - Let’s look at the people from left to right, foreground to background.
   - **Person 1 (far left, walking dog):** Man in black jacket. Not a match.
   - **Person 2 (next to dog walker):** Woman with dark hair, black jacket, grey top underneath. No striped scarf. Not a match.
   - **Person 3 (center foreground):** Man in a tan/camel coat, sunglasses, holding a drink. Not a match.
   - **Person 4 (behind Person 3):** Woman walking towards the camera. She has long brown hair. She is wearing a brownish/tan coat. She has a striped scarf around her neck. This looks like a very strong match. Let’s verify.
     - Hair: Long, brown. Matches.
     - Coat: Tan/brown coat. Matches.
     - Scarf: Striped scarf (grey/white). Matches.
     - Face: Although blurry in the first image, the features align with the close-up.
   - **Group of people further back:**
     - Person in white hoodie.
     - Person in grey hoodie.
     - Person in dark jacket (back to camera).
     - Person in green coat.
     - Person in striped shirt (black and white stripes, vertical). Wait, let’s look closer. There’s someone further back on the right in a striped shirt, but it’s horizontal stripes and black/white. The target has a grey/white scarf.
   - Let’s re-examine Person 4. She is walking slightly behind the man in the camel coat. She is wearing a long beige/brown coat and a scarf with horizontal stripes. This matches the second image perfectly.
3. **Define the bounding box:**

   - The person is located roughly in the middle-left background, behind the man in the camel coat.
   - Coordinates:
     - Top: Around y=553 (head level).
     - Bottom: Around y=735 (legs visible).
     - Left: Around x=451 (left side of body).
     - Right: Around x=486 (right side of body).
4. **Final Confirmation:**

   - The cropped image shows a woman with a striped scarf and brown coat.
   - In the main image, there is a woman at [451, 553, 486, 735] wearing a brown coat and a striped scarf.
   - This is definitely the correct person.
5. **Construct JSON:**

   - `{"bbox_2d": [451, 553, 486, 735], "label": "the target person"}`

</think>

```json
[
	{"bbox_2d": [451, 553, 486, 735], "label": "the target person"}
]
```

Qwen3.6-Plus

![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.6/demo/Visual_Reasoning/det_result.png)

#### 视觉编程

我们进一步增强了模型对视觉内容的理解、生成与工具调用能力。模型可以基于界面截图、产品原型、设计稿或自然图文描述，完成前端页面生成、代码补全、交互修改等任务，逐步打通从“看懂界面”到“生成代码”再到“调用工具完成修改”的完整链路。这也让多模态模型在真实开发工作流中具备了更强的实用价值。

Unified Understanding and Generation with Image Generation Tools

User

请用图文交错的方式向我讲解番茄炒蛋的制作步骤。

Qwen3.6-Plus

番茄炒蛋，被誉为国民第一家常菜。它看似简单，实则藏着“嫩”与“汁”的平衡艺术。很多人做出的成品要么鸡蛋老了，要么番茄出水不足，味道分离。其实，只要掌握三个关键步骤：备料的讲究、火候的控制、以及最后的融合技巧，你就能在家复刻出餐厅级别的浓郁口感。让我们从最基础的准备开始。

Qwen3.6-Plus

![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.6/demo/Visual_Coding/Unifed_understanding_generation/task5/image_1.png)

Qwen3.6-Plus

备料完成后，第一步是炒鸡蛋。这里有个秘诀：油温要稍高，蛋液入锅后会迅速膨胀。不要急着翻炒，待底部凝固后再轻轻推散，这样炒出的鸡蛋才够蓬松嫩滑。当鸡蛋呈现金黄色且大部分凝固时，立刻盛出备用，不要炒太久，否则后续加热会变老。

Qwen3.6-Plus

![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.6/demo/Visual_Coding/Unifed_understanding_generation/task5/image_2.png)

Qwen3.6-Plus

接下来是灵魂步骤：炒番茄出汁。锅中留底油，放入番茄块，中火煸炒。此时可以加一勺番茄酱（可选，为了颜色更红亮）和少许糖（中和酸味）。重点是用锅铲按压番茄，加速其软化出汁。当看到锅里出现浓郁的红色汤汁时，说明时机到了。

Qwen3.6-Plus

![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.6/demo/Visual_Coding/Unifed_understanding_generation/task5/image_3.png)

Qwen3.6-Plus

最后一步，将之前炒好的鸡蛋倒回锅中，与番茄汁快速翻炒均匀。让每一块鸡蛋都吸饱番茄的酸甜汤汁。撒上一点葱花点缀，即可出锅。这道菜的成功标志是：盘底有适量的红色汤汁，鸡蛋嫩黄不碎，番茄软糯入味。

Qwen3.6-Plus

![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.6/demo/Visual_Coding/Unifed_understanding_generation/task5/image_4.png)

Qwen3.6-Plus

番茄炒蛋不仅是一道菜，更是一种对火候与时间掌控的练习。记住：蛋要嫩，需快炒早盛；汁要浓，需按压慢煸；味要合，需最后融合。按照这个节奏，你也能做出色香味俱全的经典美味。

#### 视频理解

Qwen3.6-Plus 不仅持续提升对视频内容本身的理解能力，也在进一步支持更贴近真实任务的视频分析与处理场景。相比于静态图像，视频理解要求模型同时处理时序信息、动态变化和跨帧关联，因此更能体现多模态模型从“感知”走向“理解”和“处理”的综合能力。我们希望模型不仅能看懂视频发生了什么，也能围绕视频内容完成进一步分析、抽取与处理任务。

Video to lecture notes

User

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.6/demo/Video_Understanding/m6_youtube_merge_1_FezQyt0Li0I.mkv)

Inspired by:
[wdkns/wdkns-skills](https://github.com/wdkns/wdkns-skills)

[PDF](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.6/demo/Video_Understanding/notes_zh.pdf)

Video Editing

User

帮我剪辑视频

User

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.6/demo/Video_Understanding/video_edit_case.mp4)

Qwen3.6-Plus

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.6/demo/Video_Understanding/video_edit_case_highlight_short.mp4)

#### 视觉Agent应用

我们关注的是模型如何在环境中持续感知、推理并采取行动。以 GUI Agent 为代表，模型可以基于屏幕内容理解当前界面状态，并结合规划能力执行下一步操作；而像 OpenClaw 这样的探索，则进一步展示了多模态模型在开放环境中完成复杂交互任务的潜力。结合 Claude Code 风格的工作流、多跳搜索、CI 与外部工具调用，模型能够逐步从单轮问答演进为面向真实任务的执行系统：先理解问题，再检索信息、生成方案、调用工具，并在反馈中持续迭代。

Computer-Using Agent

User

Create a list of drip coffee makers that are on sale and within $25-60 and have a black finish.

Qwen3.6-Plus

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.6/demo/agent/cua/1.mov)

## 总结与未来展望

Qwen3.6-Plus 标志着我们在迈向原生多模态智能体征程中的关键里程碑，并在智能体编程领域实现了前所未有的飞跃。通过直击开发者在实际场景中的需求，我们为下一代 AI 应用奠定了坚实可靠的基础。乘势而上，我们近期的工作重心将全面转向 Qwen3.6 系列的整体发布。在未来不久，我们还将开源更小规模的模型版本，以此重申我们对技术普惠与社区驱动创新的坚定承诺。放眼更长远的未来，我们将持续拓展模型自主能力的边界，重点攻坚日益复杂的长程仓库级任务。我们由衷感谢 Qwen3.5 阶段大家给予的宝贵反馈，并满怀期待地迎接您将借助 Qwen3.6-Plus 创造的突破性成果。

## Citation

如果 Qwen3.6-Plus 对你有所帮助，欢迎引用以下文章：

```bibtex
@misc{qwen36plus,
    title = {{Qwen3.6-Plus}: Towards Real World Agents},
    url = {https://qwen.ai/blog?id=qwen3.6},
    author = {{Qwen Team}},
    month = {April},
    year = {2026}
}
```
