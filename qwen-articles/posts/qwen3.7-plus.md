---
title: "Qwen3.7-Plus: Multimodal Agent Intelligence"
date: 2026-06-01
source: https://qwen.ai/blog?id=qwen3.7-plus
crawled: 2026-12-22
author: QwenTeam
tags: ["Release"]
---

# Qwen3.7-Plus: Multimodal Agent Intelligence

![Qwen3.7 Main Image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.7/Figures/qwen3.7-plus-banner.png)[DISCORD](https://discord.gg/yPEP2vHTu4)

Today we introduce **Qwen3.7-Plus** — a multimodal agent model that unifies vision and language into a single, versatile agent foundation. Building on Qwen3.7’s strong text backbone, Qwen3.7-Plus delivers a comprehensive upgrade in vision-language capabilities while retaining full agentic strength in coding, tool use, and productivity workflows.

What sets Qwen3.7-Plus apart is its ability to operate as a **multimodal interactive hybrid agent**. It perceives real-world scenes, reads screens and operates GUIs, writes code from visual references, navigates mobile apps end-to-end, and answers visual questions grounded in web knowledge — seamlessly blending GUI and CLI interactions within a single agent loop. As a versatile coding agent and productivity assistant, it handles the full spectrum from frontend prototyping to complex software engineering and multi-step workflow automation with full-modality input. It generalizes across agent scaffolds, performing consistently whether deployed through Claude Code, OpenClaw, Qwen Code, or other frameworks.

- **Qwen3.7-Plus** — now available via
  [Alibaba Cloud Model Studio](https://modelstudio.alibabacloud.com/):
  - Multimodal interactive hybrid agent: unified GUI & CLI operation across visual and text tasks
  - Versatile coding agent & productivity assistant with full-modality input
  - Visual Agent: perception, reasoning, grounding, and search-augmented QA
  - Cross-harness generalization across diverse agent frameworks
- Call via API on [Alibaba Cloud Model Studio](https://modelstudio.alibabacloud.com/).

## Performance

![](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.7/Figures/Qwen3.7-Plus-Score.png)

### Text Benchmarks

<table><thead><tr><th></th><th>Opus-4.6 Max</th><th>K2.6 Thinking</th><th>GLM-5.1 Thinking</th><th>DeepSeek-V4-Pro Max</th><th>Qwen3.6-Plus</th><th>Qwen3.7-Plus</th></tr></thead><tbody><tr><td colspan="7">Coding Agent</td></tr><tr><td>Terminal Bench 2.0-Terminus</td><td>65.4</td><td>66.7</td><td>63.5</td><td>67.9</td><td>61.6</td><td>70.3</td></tr><tr><td>SWE-Verified</td><td>80.8</td><td>80.2</td><td>--</td><td>80.6</td><td>78.8</td><td>77.7</td></tr><tr><td>SWE-Pro</td><td>57.3</td><td>59.5</td><td>58.8</td><td>59.0</td><td>56.6</td><td>57.6</td></tr><tr><td>SWE-Multilingual</td><td>77.5</td><td>76.7</td><td>--</td><td>76.2</td><td>73.8</td><td>75.8</td></tr><tr><td>NL2repo</td><td>47.6</td><td>42.8</td><td>41.0</td><td>35.5</td><td>34.4</td><td>41.1</td></tr><tr><td>SciCode</td><td>51.9</td><td>52.2</td><td>45.1</td><td>--</td><td>41.4</td><td>51.3</td></tr><tr><td>QwenWebDev</td><td>1617</td><td>--</td><td>1564</td><td>1570</td><td>1500</td><td>1536</td></tr><tr><td>QwenSVG</td><td>1541</td><td>1325</td><td>1605</td><td>1506</td><td>1432</td><td>1588</td></tr><tr><td colspan="7">General Agent</td></tr><tr><td>Qwenclaw</td><td>65.5</td><td>54.7</td><td>58.7</td><td>59.2</td><td>57.2</td><td>61.8</td></tr><tr><td>CoWorkBench</td><td>68.2</td><td>58.2</td><td>66.0</td><td>66.3</td><td>64.5</td><td>65.1</td></tr><tr><td>ClawEval</td><td>70.4</td><td>61.5</td><td>62.7</td><td>58.4</td><td>57.1</td><td>62.7</td></tr><tr><td>Skillsbench</td><td>--</td><td>56.2</td><td>53.1</td><td>52.3</td><td>45.7</td><td>54.9</td></tr><tr><td>BFCL-V4</td><td>76.7</td><td>71.3</td><td>70.9</td><td>70.6</td><td>68.9</td><td>72.9</td></tr><tr><td>MCP-Mark</td><td>56.7</td><td>55.9</td><td>57.5</td><td>57.1</td><td>48.2</td><td>58.7</td></tr><tr><td>MCP-Atlas</td><td>75.8</td><td>66.6</td><td>71.8</td><td>73.6</td><td>74.1</td><td>73.2</td></tr><tr><td>Vitabench</td><td>--</td><td>39.1</td><td>45.1</td><td>51.9</td><td>42.8</td><td>45.6</td></tr><tr><td>Deep-Planning</td><td>58.9</td><td>42.3</td><td>34.1</td><td>44.6</td><td>40.9</td><td>62.3</td></tr><tr><td>SpreadSheetBench-v1</td><td>89.3</td><td>84.5</td><td>85.2</td><td>84.9</td><td>80.2</td><td>86.3</td></tr><tr><td>Kernel Bench L3</td><td>2.63/98%</td><td>1.41/80%</td><td>2.00/78%</td><td>1.07/54%</td><td>1.03/48%</td><td>2.06/98%</td></tr><tr><td>QwenWorldBench</td><td>56.1</td><td>50.9</td><td>50.2</td><td>52.3</td><td>47.6</td><td>62.1</td></tr><tr><td colspan="7">STEM &amp; Reasoning</td></tr><tr><td>GPQA Diamond</td><td>91.3</td><td>90.5</td><td>86.2</td><td>90.1</td><td>90.4</td><td>90.3</td></tr><tr><td>HLE</td><td>40.0</td><td>36.4</td><td>34.7</td><td>37.7</td><td>28.8</td><td>34.7</td></tr><tr><td>LiveCodeBench</td><td>88.8</td><td>89.6</td><td>--</td><td>93.5</td><td>87.1</td><td>89.6</td></tr><tr><td>HMMT 2026 Feb</td><td>96.2</td><td>92.7</td><td>89.4</td><td>95.2</td><td>87.8</td><td>92.9</td></tr><tr><td>IMOAnswerBench</td><td>75.3</td><td>86.0</td><td>83.8</td><td>89.8</td><td>83.8</td><td>86.0</td></tr><tr><td>CritPT</td><td>12.6</td><td>8.0</td><td>4.6</td><td>12.9</td><td>2.9</td><td>6.0</td></tr><tr><td>Apex</td><td>34.5</td><td>24.0</td><td>11.5</td><td>38.3</td><td>8.8</td><td>22.7</td></tr><tr><td colspan="7">General Capability</td></tr><tr><td>MMLU-Pro</td><td>89.7</td><td>87.1</td><td>86.3</td><td>87.5</td><td>88.5</td><td>88.5</td></tr><tr><td>MMLU-Redux</td><td>95.2</td><td>95.3</td><td>94.3</td><td>94.8</td><td>94.5</td><td>94.5</td></tr><tr><td>SuperGPQA</td><td>72.5</td><td>71.3</td><td>68.0</td><td>69.9</td><td>71.6</td><td>71.4</td></tr><tr><td>IFEval</td><td>91.9</td><td>94.5</td><td>94.5</td><td>91.9</td><td>94.3</td><td>94.6</td></tr><tr><td>IFBench</td><td>62.5</td><td>76.0</td><td>76.0</td><td>77.0</td><td>74.2</td><td>79.1</td></tr><tr><td>MRCR-v2 <sub><small>128k</small></sub></td><td>84.0</td><td>63.1</td><td>62.0</td><td>74.4</td><td>85.9</td><td>91.7</td></tr><tr><td colspan="7">Multilingualism</td></tr><tr><td>WMT24++</td><td>82.7</td><td>81.6</td><td>81.8</td><td>82.2</td><td>84.3</td><td>84.6</td></tr><tr><td>MAXIFE</td><td>81.3</td><td>87.7</td><td>87.7</td><td>88.9</td><td>88.2</td><td>88.8</td></tr><tr><td>MMMLU</td><td>90.6</td><td>87.5</td><td>87.2</td><td>87.9</td><td>89.5</td><td>89.0</td></tr><tr><td>MMLU-ProX</td><td>86.1</td><td>83.7</td><td>83.9</td><td>83.9</td><td>84.7</td><td>85.4</td></tr><tr><td>NOVA-63</td><td>59.1</td><td>56.7</td><td>54.6</td><td>52.8</td><td>57.9</td><td>58.8</td></tr><tr><td>INCLUDE</td><td>87.4</td><td>84.2</td><td>84.3</td><td>86.1</td><td>85.1</td><td>83.0</td></tr><tr><td>Global PIQA</td><td>91.2</td><td>89.2</td><td>89.5</td><td>90.5</td><td>89.8</td><td>90.3</td></tr><tr><td>PolyMATH</td><td>80.2</td><td>82.7</td><td>67.6</td><td>72.0</td><td>77.4</td><td>84.0</td></tr></tbody></table>

\* Terminal-Bench 2.0: Harbor/Terminus-2 harness; 5h timeout, 12 CPU/24 GB RAM; temp=1.0, top\_p=0.95, top\_k=20, max\_tokens=80K, 256K ctx; avg of 5 runs. All experiments prepend a <think> token at each turn, allowing the model to decide whether to engage extended thinking.<br>
\* SWE-Bench Series: Internal agent scaffold (bash + file-edit tools); temp=1.0, top\_p=0.95, 200K context window.<br>
\* SWE-bench Pro: Problematic tasks corrected and all baselines evaluated on the refined benchmark.<br>
\* QwenClawBench: a real-user-distribution Claw agent benchmark; open-source: <https://github.com/SKYLENAGE-AI/QwenClawBench>.<br>
\* CoWorkBench: an internal cowork benchmark; long-horizon tasks across computer science, finance, law, medical, and other productivity domains.<br>
\* SkillsBench: Evaluated via OpenCode on 78 tasks (excluding 9 external API-dependent tasks); avg of 5 runs.<br>
\* MCP-Mark: GitHub MCP v0.30.3; Playwright responses truncated at 32K tokens.<br>
\* MCP-Atlas: Public set score; gemini-2.5-pro judger.<br>
\* VITA-Bench: Avg subdomain scores; using claude-4.5-sonnet as judger, as the older official judgers are no longer available.<br>
\* Kernel Bench L3: Metrics reported: median of per-problem speedup over PyTorch eager reference / fraction of problems faster than torch.compile, across 50 problems. Each test sample runs in an isolated Docker container with one H100 80GB GPU, with internet access restricted to the CUTLASS codebase and official CUDA documentation, limited to 500 tool calls with early stopping after 100 non-improving turns. GPT-5.4 (xhigh) is applied to detect potential hacking behaviors. CUPTI is used for kernel-level timing.<br>
\* Reasoning scenarios: Recommended system prompt: "Reasoning effort is set to xhigh. Please think carefully through the task, validate key assumptions, consider plausible alternatives, and prioritize correctness, consistency, and clarity in the final answer."<br>
\* WMT24++: Harder WMT24 subset; avg scores on 55 langs via XCOMET-XXL.<br>
\* MAXIFE: Accuracy on EN + multilingual prompts (23 settings total).<br>
\* MMLU-ProX: Avg accuracy across 29 languages.<br>
\* Empty cells (--) indicate scores not yet available.

Qwen3.7-Plus delivers competitive text performance that approaches Max-tier models across the board. In **coding agents**, it performs strongly on Terminal Bench 2.0, SWE-bench series, and SciCode, handling both real-world software engineering and scientific programming tasks effectively. In **general-purpose agents**, it demonstrates robust tool-use and planning capabilities across MCP-Mark, Deep-Planning, and Kernel Bench L3, showing particular strength in complex multi-step planning and GPU kernel optimization. Its **reasoning** performance on GPQA Diamond, HMMT, and IMOAnswerBench places it among the strongest Plus-tier models on hard STEM benchmarks. In **instruction following and multilingual tasks**, it delivers consistent quality across IFBench, WMT24++, and PolyMATH, with strong coverage across diverse languages.

### Multimodal Benchmarks

<table><thead><tr><th></th><th>GPT-5.4 (xhigh)</th><th>Opus-4.6 Max</th><th>Gemini-3.1 Pro</th><th>Qwen3.6-Plus</th><th>Qwen3.7-Plus</th></tr></thead><tbody><tr><td colspan="6">Multimodal Reasoning</td></tr><tr><td>MMMU-Pro</td><td>81.2</td><td>73.9</td><td>81.8</td><td>78.8</td><td>79.0</td></tr><tr><td>MathVision</td><td>91.0</td><td>65.5</td><td>87.4</td><td>88.0</td><td>90.3</td></tr><tr><td>BabyVision</td><td>53.1</td><td>12.6</td><td>55.9</td><td>37.4</td><td>70.4 / 64.7</td></tr><tr><td>CharXiv(RQ)</td><td>84.5</td><td>66.0</td><td>84.4</td><td>81.5</td><td>85.9 / 84.4</td></tr><tr><td>HiPhO</td><td>65.0</td><td>40.8</td><td>85.4</td><td>80.4</td><td>84.1</td></tr><tr><td>ERQA</td><td>67.8</td><td>40.8</td><td>68.0</td><td>65.7</td><td>69.8</td></tr><tr><td>VisFactor</td><td>40.8</td><td>24.4</td><td>39.8</td><td>36.0</td><td>42.8</td></tr><tr><td>MedXpertQA-MM</td><td>77.3</td><td>64.4</td><td>80.7</td><td>68.7</td><td>71.0</td></tr><tr><td colspan="6">Visual Agent &amp; Coding</td></tr><tr><td>ScreenSpot Pro</td><td>67.4</td><td>49.5</td><td>68.1</td><td>68.2</td><td>79.0</td></tr><tr><td>OSWorld-Verified</td><td>75.0</td><td>72.7</td><td>--</td><td>62.5</td><td>73.3</td></tr><tr><td>AndroidWorld</td><td>--</td><td>62.0</td><td>70.7</td><td>67.2</td><td>81.0</td></tr><tr><td>QwenVision2Code</td><td>1884.0</td><td>1518.0</td><td>1632.0</td><td>1522.0</td><td>1772.0</td></tr><tr><td>ClawEval-MM</td><td>54.4</td><td>54.7</td><td>45.7</td><td>49.1</td><td>55.7</td></tr><tr><td colspan="6">Multimodal Search &amp; Knowledge QA</td></tr><tr><td>SimpleVQA</td><td>69.4</td><td>79.6</td><td>76.9</td><td>69.4</td><td>81.7</td></tr><tr><td>WorldVQA</td><td>45.9</td><td>65.4</td><td>56.1</td><td>33.6</td><td>61.1</td></tr><tr><td>MMSearchPlus</td><td>19.7</td><td>38.9</td><td>42.0</td><td>19.6</td><td>41.4</td></tr><tr><td>BC-VL</td><td>48.1</td><td>51.5</td><td>49.9</td><td>26.1</td><td>51.1</td></tr><tr><td>MMBC</td><td>18.8</td><td>46.3</td><td>28.2</td><td>18.3</td><td>46.3</td></tr><tr><td colspan="6">General Visual Understanding</td></tr><tr><td>RealWorldQA</td><td>83.8</td><td>73.9</td><td>83.5</td><td>85.4</td><td>86.9</td></tr><tr><td>CountQA</td><td>58.4</td><td>32.5</td><td>72.8</td><td>71.7</td><td>77.0</td></tr><tr><td>OmniDocBench1.5</td><td>85.5</td><td>86.6</td><td>90.0</td><td>91.2</td><td>91.4</td></tr><tr><td>OCR-Bench-V2(EN)</td><td>59.1</td><td>54.3</td><td>64.6</td><td>67.0</td><td>70.7</td></tr><tr><td>OCR-Bench-V2(ZH)</td><td>57.7</td><td>54.9</td><td>58.2</td><td>63.6</td><td>67.1</td></tr><tr><td>ODinW13</td><td>--</td><td>--</td><td>--</td><td>51.8</td><td>51.1</td></tr><tr><td colspan="6">Autonomous Driving</td></tr><tr><td>LingoQA</td><td>78.2</td><td>77.6</td><td>66.8</td><td>76.0</td><td>83.4</td></tr><tr><td>Ego3D-Bench↓</td><td>6.9</td><td>8.1</td><td>10.4</td><td>6.1</td><td>5.9</td></tr><tr><td>SURDS</td><td>64.6</td><td>58.3</td><td>64.0</td><td>73.2</td><td>77.2</td></tr><tr><td>VLADBench</td><td>77.1</td><td>48.0</td><td>73.1</td><td>75.6</td><td>77.2</td></tr><tr><td colspan="6">Video Understanding</td></tr><tr><td>VideoMME (w/ sub.)</td><td>89.5</td><td>86.1</td><td>88.4</td><td>87.8</td><td>88.0</td></tr><tr><td>VideoMMMU</td><td>82.4</td><td>85.2</td><td>85.3</td><td>84.0</td><td>85.4</td></tr><tr><td>MLVU (M-Avg)</td><td>86.1</td><td>81.7</td><td>84.7</td><td>86.7</td><td>87.4</td></tr><tr><td>TVBench</td><td>82.5</td><td>69.8</td><td>73.0</td><td>76.0</td><td>78.2</td></tr><tr><td>LVBench</td><td>77.4</td><td>63.0</td><td>75.1</td><td>74.8</td><td>76.2</td></tr></tbody></table>

\* Multimodal Search & Knowledge QA: All models evaluated with search augmentation enabled.<br>
\* BabyVision and CharXiv(RQ): Scores are reported as "with CI / without CI".<br>
\* VideoMME (w/ sub.): Scores are reported with subtitles.<br>
\* BC-VL and MMBC: Scores are reported with the recommended presence penalty 1.5 in BC tasks.<br>
\* ScreenSpot Pro and OSWorld-Verified: Scores are reported with "enable\_thinking=False".<br>
\* Empty cells (--) indicate the scores are not yet available.

Qwen3.7-Plus’s multimodal improvements are not limited to isolated gains in visual understanding. Instead, they reflect a systematic enhancement of the core capabilities required by multimodal agents: **understanding complex visual inputs, reasoning over visual information, using tools to solve problems, and ultimately executing tasks in code or GUI environments**.

In **Multimodal Reasoning**, Qwen3.7-Plus delivers strong performance on challenging visual reasoning benchmarks such as BabyVision, MathVision, HiPhO, ERQA, and VisFactor. These results demonstrate the model’s ability to integrate fine-grained visual perception, spatial relationships, physical commonsense, and multi-step logical reasoning. In particular, its significant improvement on BabyVision over Qwen3.6-Plus suggests stronger generalization on tasks that are closer to early human visual cognition and spatial reasoning.

In **Visual Agent & Coding**, Qwen3.7-Plus shows substantial gains on ScreenSpot Pro, OSWorld-Verified, and AndroidWorld. This indicates that the model can not only recognize screen content, but also localize key UI elements, understand task intent, and complete multi-step interactions. On QwenVision2Code, the model also demonstrates strong vision-to-code generation capabilities, turning images, videos, and design references into executable code. These capabilities form the foundation for multimodal agents to move from “understanding interfaces” to “operating interfaces” and even “building interfaces.”

In **Multimodal Search & Knowledge QA**, Qwen3.7-Plus achieves clear improvements on SimpleVQA, WorldVQA, MMSearchPlus, BC-VL, and MMBC. The model can combine visual inputs with external knowledge retrieval to answer questions that cannot be solved from image content alone. This makes it better suited for real-world tasks, where users do not simply ask “what is in the image,” but expect the model to combine visual evidence, commonsense, and up-to-date knowledge to provide reliable answers.

In **General Visual Understanding**, Qwen3.7-Plus maintains strong performance across real-world scenes, document parsing, chart understanding, OCR, counting, and spatial localization. It performs strongly on tasks such as RealWorldQA, CountQA, OmniDocBench, CharXiv, and OCR-Bench-V2. These capabilities are essential for robustly handling real business inputs, including screenshots, receipts, tables, reports, posters, product images, and complex UI pages.

Beyond images, Qwen3.7-Plus further strengthens **video understanding and driving-scene understanding**. On video benchmarks such as VideoMMMU, MLVU, TVBench, and LVBench, it can reason over events, actions, temporal dynamics, and semantic relationships in both short and long videos. On driving-related evaluations such as LingoQA, Ego3D-Bench, SURDS, and VLADBench, it also demonstrates strong understanding of dynamic scenes, traffic participants, and spatial relationships. These capabilities lay an important foundation for real-world multimodal agents, autonomous driving understanding, and embodied AI scenarios.

## Build with Qwen3.7-Plus

Qwen3.7-Plus is now available through [Alibaba Cloud Model Studio](https://modelstudio.alibabacloud.com/).

### API Usage

As a multimodal model, Qwen3.7-Plus accepts both text and image/video inputs. It also supports the `preserve_thinking` feature: preserving thinking content from all preceding turns in messages, which is **recommended for agentic tasks**.

#### Alibaba Cloud Model Studio

Alibaba Cloud Model Studio supports industry-standard protocols, including chat completions and responses APIs compatible with OpenAI’s specification.

```python
"""
Environment variables:
  DASHSCOPE_API_KEY: Your API Key from https://modelstudio.console.alibabacloud.com
  DASHSCOPE_BASE_URL: (optional) Base URL for compatible-mode API.
    - Beijing: https://dashscope.aliyuncs.com/compatible-mode/v1
    - Singapore: https://dashscope-intl.aliyuncs.com/compatible-mode/v1
    - US (Virginia): https://dashscope-us.aliyuncs.com/compatible-mode/v1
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

messages = [{"role": "user", "content": "Write a Python function to merge two sorted linked lists."}]

completion = client.chat.completions.create(
    model="qwen3.7-plus",
    messages=messages,
    extra_body={
        "enable_thinking": True,
        # "preserve_thinking": True,
    },
    stream=True
)

reasoning_content = ""
answer_content = ""
is_answering = False
print("\n" + "=" * 20 + "Reasoning" + "=" * 20 + "\n")

for chunk in completion:
    if not chunk.choices:
        print("\nUsage:")
        print(chunk.usage)
        continue

    delta = chunk.choices[0].delta

    if hasattr(delta, "reasoning_content") and delta.reasoning_content is not None:
        if not is_answering:
            print(delta.reasoning_content, end="", flush=True)
        reasoning_content += delta.reasoning_content

    if hasattr(delta, "content") and delta.content:
        if not is_answering:
            print("\n" + "=" * 20 + "Answer" + "=" * 20 + "\n")
            is_answering = True
        print(delta.content, end="", flush=True)
        answer_content += delta.content
```

For more information, please visit the [API doc](https://modelstudio.console.alibabacloud.com/?tab=doc#/doc/?type=model&url=2840915).

### Multimodal Interactive Hybrid Agent

Qwen3.7-Plus features multimodal hybrid-agent capabilities designed for closed-loop execution of real-world tasks. It can not only understand visual interfaces, perceive on-screen content, and perform both GUI interactions and CLI operations, but also leverage environmental feedback for code generation, application manipulation, testing, validation, and iterative optimization. By integrating the full workflow of “see, think, write, act, and verify” into a unified agent loop, it enables end-to-end automation of complex software tasks from initial understanding to final delivery.

We built the Hybrid-Agent intelligent agent system based on Qwen3.7, deeply integrating the code generation capabilities of large language models with GUI automation execution, achieving full-chain APP development from requirement analysis to version iteration. The Agent operated continuously and stably for over 11 hours, fully automating the complete R&D cycle of an English vocabulary learning APP. It generated more than 10,000+ lines of code, triggered over 1,000+ Agent calls, and covered core stages across the entire software development lifecycle: requirement document generation, automated coding, installation and deployment, test case creation, GUI-based automated testing, multi-scenario parallelized testing, automatic product documentation updates, and autonomous version evolution.

[Video](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.7/Figures/hybrid_agent.mp4)

For professional desktop application scenarios, the Hybrid-Agent system deeply integrates the model’s GUI perception and code generation capabilities to enable one-click autonomous replication of professional desktop applications. The Agent autonomously completed a high-fidelity recreation of the native macOS Stocks app, covering the full pipeline from requirement understanding to delivery validation: autonomously interacting with the native app to comprehend UI layout and feature details, generating SwiftUI source code from interaction records, integrating with the LongBridge real-world market API for live data, automatically compiling and launching the recreated app, and finally conducting 10 functional verification tests autonomously – including real-time quote loading, stock selection and switching, multi-period view toggling, search filtering, and detailed stats panel display – all passed. The delivered application faithfully reproduces the native Stocks app’s dark theme, split-view layout, real-time market data, and full interactivity.

[Video](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.7/Figures/hybrid_agent_stocks.mp4)

### Visual Agent

Qwen3.7-Plus can serve as a powerful visual agent, combining visual understanding with tool use to solve complex visual tasks. Through integration with a code interpreter, it can analyze images to spot differences, complete missing puzzle pieces, solve sliding-block puzzles, navigate mazes, and assemble jigsaw puzzles—all by autonomously generating and executing code. With search augmentation, it can also leverage web knowledge to reason over real-world visual questions and provide multimodal answers across single-image, multi-image, and video inputs.

Below, we showcase several examples that demonstrate the multimodal agent capabilities of Qwen3.7-Plus.

#### Multimodal Reasoning

For multimodal reasoning, we introduce code execution to further enhance the model’s problem-solving ability. The model first understands the structure and constraints in the visual input, then transforms the visual task into a computable representation, and finally writes and executes code to solve, search, or verify the answer.

In tasks such as spot-the-difference, missing-block completion, sliding-block puzzles, mazes, and jigsaw puzzles, the model needs to go beyond recognizing visual content. It must also perform spatial modeling, path search, state simulation, and result verification. These examples highlight Qwen3.7-Plus’s ability to move from visual perception to programmatic problem solving.

Find the differences

Qwen3.7

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.7/demo/qwen37_cisearch/ci_finddiff_zh.mp4)

#### Multimodal Search

In search-augmented visual question answering, Qwen3.7-Plus can combine image, video, or multi-image inputs with web search to answer real-world knowledge questions. The model first extracts key entities, scenes, text, and contextual clues from the visual input, then retrieves external knowledge through search, and finally synthesizes visual evidence with retrieved information to produce the answer.

This enables the model to handle a wide range of open-world questions, such as identifying locations, understanding the background of events, analyzing products or objects, and answering visual questions that depend on up-to-date knowledge.

Realworld VQA

Qwen3.7

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.7/demo/qwen37_cisearch/worldvqa_search.mp4)

### Visual Coding

Qwen3.7-Plus demonstrates strong vision-to-code generation capabilities. It can transform images, videos, UI screenshots, and design references into executable code, covering a broad range of scenarios from SVG reconstruction to full webpage generation.

#### Image/Video to SVG

In image/video-to-SVG tasks, the model needs to understand geometric structures, colors, layouts, hierarchical relationships, and dynamic changes in visual content, and then express these elements precisely in code. This requires not only visual understanding, but also structured representation and code generation.

For icons, illustrations, animations, graphic design, and information visualization, this capability can significantly reduce the cost of turning visual references into editable code assets.

vision to svg

User

![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.7/demo/svg/raw_1.png)
Please generate svg code according to the image.

Qwen3.7

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.7/demo/svg/case1.mov)

#### Vision-Driven Web Design

In vision-driven web design, Qwen3.7-Plus can generate complete interactive webpages based on visual references, video materials, or design intent. The model can also use generation tools to produce assets for webpage design.

It not only reproduces the visual style of a reference page, but also organizes layout, writes frontend code, handles interaction logic, and integrates multimodal assets into the final page. This demonstrates the potential of Qwen3.7-Plus as a visual coding assistant: moving from “given a reference image” to “generate a runnable web prototype.”

Web Design with Video-Generation

Qwen3.7

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.7/demo/webcoding_with_videogen/fashion_magazine_real4k.mov)

### Browser Agent

Built on Qwen3.7-Plus, the browser Agent is demonstrated and recorded through Qwen for Chrome, a browser extension embedded in Chrome. Users can interact with Qwen directly from the browser sidebar and, with authorization, switch it into Agent mode. In this mode, Qwen can perceive the current webpage, understand the user’s task, plan the next steps, and operate as a Browser Agent to perform clicks, typing, navigation, configuration, and verification directly in the real browser environment.

With this setup, the Qwen3.7 browser Agent integrates page understanding, task planning, and GUI automation to operate inside real web-based work environments. Given a non-technical user’s request to purchase the cheapest ECS server, the Agent can navigate the cloud console, compare instance options, select a low-cost configuration, set up images, storage, security groups, and order details, while dynamically adjusting its strategy when prices change, inventory is limited, or purchase constraints arise. In the follow-up task, the Agent further handles instance scaling and maintenance, completing shutdown, configuration updates, disk expansion, service recovery, and final verification. This scenario covers the real cloud workflow from server purchase to upgrade, turning a complex console-based process into a continuous, efficient, and deliverable browser automation task.

[Video](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.7/Figures/browser_agent_en.mp4)

### Real-world Perception & Reasoning

Qwen3.7-Plus also shows strong performance in real-world perception and multimodal reasoning. Real-world scenes are often much more complex than standard visual question answering. They may involve occlusion, cluttered backgrounds, small objects, relationships among multiple entities, cross-image comparison, and implicit physical commonsense.

To answer these questions reliably, the model must first identify visual details robustly, then combine them with spatial relationships, commonsense knowledge, and logical reasoning.

realworld counting

Qwen3.7

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.7/demo/counting_showcase.mp4)

### Coding Assistants

Qwen3.7-Plus integrates seamlessly with popular agent frameworks and coding assistants:

#### Claude Code

Qwen APIs support the Anthropic API protocol, enabling direct use with **Claude Code**:

```bash
npm install -g @anthropic-ai/claude-code

export ANTHROPIC_MODEL="qwen3.7-plus"
export ANTHROPIC_SMALL_FAST_MODEL="qwen3.7-plus"
export ANTHROPIC_BASE_URL=https://dashscope-intl.aliyuncs.com/apps/anthropic
export ANTHROPIC_AUTH_TOKEN=<your_api_key>

claude
```

#### OpenClaw

Connect to [OpenClaw](https://openclaw.ai) via [Model Studio](https://www.alibabacloud.com/help/en/model-studio/openclaw):

```bash
curl -fsSL https://molt.bot/install.sh | bash
export DASHSCOPE_API_KEY=<your_api_key>
openclaw dashboard
```

Configure `~/.openclaw/openclaw.json`:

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
            "id": "qwen3.7-plus",
            "name": "qwen3.7-plus",
            "reasoning": true,
            "input": ["text"],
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
        "primary": "modelstudio/qwen3.7-plus"
      }
    }
  }
}
```

#### Qwen Code

[Qwen Code](https://qwen.ai/qwencode) is deeply optimized for the Qwen series:

```bash
npm install -g @qwen-code/qwen-code@latest
qwen
```

## Summary

Qwen3.7-Plus is our most capable multimodal agent model, unifying vision understanding and language reasoning into a versatile agent foundation. It operates as a multimodal interactive hybrid agent — perceiving real-world scenes, operating graphical interfaces, writing code from visual references, and completing end-to-end tasks across both GUI and CLI environments. As a versatile coding agent and productivity assistant, it handles the full range of tasks from frontend prototyping to complex software engineering and multi-step workflow automation. It generalizes across agent scaffolds, performing consistently whether deployed through Claude Code, OpenClaw, Qwen Code, or other frameworks. We welcome community feedback and look forward to seeing what you build.

## Citation

```bibtex
@misc{qwen37plus,
    title = {{Qwen3.7-Plus}: Multimodal Agent Intelligence},
    url = {https://qwen.ai/blog?id=qwen3.7-plus},
    author = {{Qwen Team}},
    month = {May},
    year = {2026}
}
```
