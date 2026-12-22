---
title: "Qwen3.7-Plus：多模态智能体"
title_en: "Qwen3.7-Plus: Multimodal Agent Intelligence"
date: 2026-06-01
source: https://qwen.ai/blog?id=qwen3.7-plus
crawled: 2026-12-22
zh_source: official（官方中文版，非翻译）
---

# Qwen3.7-Plus：多模态智能体

> 原文：[Qwen3.7-Plus: Multimodal Agent Intelligence](https://qwen.ai/blog?id=qwen3.7-plus) · Qwen 通义千问

![Qwen3.7 Main Image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.7/Figures/qwen3.7-plus-banner.png)[DISCORD](https://discord.gg/yPEP2vHTu4)

今天，我们正式发布 **Qwen3.7-Plus**——将视觉与语言统一为一体化智能体基座的多模态模型。在 Qwen3.7 强大文本能力的基础上，Qwen3.7-Plus 全面升级了视觉-语言能力，同时保持了在编码、工具使用和生产力工作流方面的完整智能体能力。

Qwen3.7-Plus 的核心特色在于其作为**多模态交互混合智能体**的能力。它能够感知真实世界场景、读取屏幕并操作 GUI、基于视觉参考生成代码、端到端导航移动应用，以及基于网络知识回答视觉问题——在单一智能体循环中无缝融合 GUI 与 CLI 交互。作为全能型编码智能体与生产力助手，它以全模态输入处理从前端原型到复杂软件工程、再到多步工作流自动化的全方位任务。它具备跨框架泛化能力，无论通过 Claude Code、OpenClaw、Qwen Code 还是其他框架部署，均能保持稳定表现。

- **Qwen3.7-Plus** — 现已通过
  [阿里云百炼](https://bailian.console.aliyun.com/) 提供服务：
  - **Multimodal Agent：**统一处理图像、视频、屏幕、网页和文本输入，并在 GUI / CLI / 工具环境中完成任务
  - **Visual Agent：**结合视觉理解、代码解释器和搜索增强，解决视觉谜题、真实世界问答和复杂推理任务
  - **Visual Coding：**从图像或视频生成 SVG、网页和交互式前端，实现视觉参考到代码的端到端转化
  - **GUI Agent：**理解移动端和桌面端界面，进行控件定位、任务规划和多步操作
  - **Real-world Perception & Reasoning：**覆盖真实场景、文档图表、OCR、视频和驾驶场景理解
- 您可以通过 [阿里云百炼](https://bailian.console.aliyun.com/) API 调用。

## 模型表现

![](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.7/Figures/Qwen3.7-Plus-Score.png)

### 纯文本测试集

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

Qwen3.7-Plus 在纯文本能力上表现出色，整体接近 Max 级别模型。在**编码 Agent** 方面，它在 Terminal Bench 2.0、SWE-bench 系列和 SciCode 上表现强劲，能够有效处理真实软件工程和科学编程任务。在**通用 Agent** 方面，它在 MCP-Mark、Deep-Planning 和 Kernel Bench L3 上展现了稳健的工具使用与规划能力，在复杂多步规划和 GPU kernel 优化方面尤为突出。其**推理**能力在 GPQA Diamond、HMMT 和 IMOAnswerBench 上表现优异，在高难度 STEM 基准测试中位于 Plus 级别模型前列。在**指令遵循与多语言任务**方面，它在 IFBench、WMT24++ 和 PolyMATH 上保持了稳定的高质量表现，覆盖了广泛的语言和领域。

### 多模态测试集

<table><thead><tr><th></th><th>GPT-5.4 (xhigh)</th><th>Opus-4.6 Max</th><th>Gemini-3.1 Pro</th><th>Qwen3.6-Plus</th><th>Qwen3.7-Plus</th></tr></thead><tbody><tr><td colspan="6">Multimodal Reasoning</td></tr><tr><td>MMMU-Pro</td><td>81.2</td><td>73.9</td><td>81.8</td><td>78.8</td><td>79.0</td></tr><tr><td>MathVision</td><td>91.0</td><td>65.5</td><td>87.4</td><td>88.0</td><td>90.3</td></tr><tr><td>BabyVision</td><td>53.1</td><td>12.6</td><td>55.9</td><td>37.4</td><td>70.4 / 64.7</td></tr><tr><td>CharXiv(RQ)</td><td>84.5</td><td>66.0</td><td>84.4</td><td>81.5</td><td>85.9 / 84.4</td></tr><tr><td>HiPhO</td><td>65.0</td><td>40.8</td><td>85.4</td><td>80.4</td><td>84.1</td></tr><tr><td>ERQA</td><td>67.8</td><td>40.8</td><td>68.0</td><td>65.7</td><td>69.8</td></tr><tr><td>VisFactor</td><td>40.8</td><td>24.4</td><td>39.8</td><td>36.0</td><td>42.8</td></tr><tr><td>MedXpertQA-MM</td><td>77.3</td><td>64.4</td><td>80.7</td><td>68.7</td><td>71.0</td></tr><tr><td colspan="6">Visual Agent &amp; Coding</td></tr><tr><td>ScreenSpot Pro</td><td>67.4</td><td>49.5</td><td>68.1</td><td>68.2</td><td>79.0</td></tr><tr><td>OSWorld-Verified</td><td>75.0</td><td>72.7</td><td>--</td><td>62.5</td><td>73.3</td></tr><tr><td>AndroidWorld</td><td>--</td><td>62.0</td><td>70.7</td><td>67.2</td><td>81.0</td></tr><tr><td>QwenVision2Code</td><td>1884.0</td><td>1518.0</td><td>1632.0</td><td>1522.0</td><td>1772.0</td></tr><tr><td>ClawEval-MM</td><td>54.4</td><td>54.7</td><td>45.7</td><td>49.1</td><td>55.7</td></tr><tr><td colspan="6">Multimodal Search &amp; Knowledge QA</td></tr><tr><td>SimpleVQA</td><td>69.4</td><td>79.6</td><td>76.9</td><td>69.4</td><td>81.7</td></tr><tr><td>WorldVQA</td><td>45.9</td><td>65.4</td><td>56.1</td><td>33.6</td><td>61.1</td></tr><tr><td>MMSearchPlus</td><td>19.7</td><td>38.9</td><td>42.0</td><td>19.6</td><td>41.4</td></tr><tr><td>BC-VL</td><td>48.1</td><td>51.5</td><td>49.9</td><td>26.1</td><td>51.1</td></tr><tr><td>MMBC</td><td>18.8</td><td>46.3</td><td>28.2</td><td>18.3</td><td>46.3</td></tr><tr><td colspan="6">General Visual Understanding</td></tr><tr><td>RealWorldQA</td><td>83.8</td><td>73.9</td><td>83.5</td><td>85.4</td><td>86.9</td></tr><tr><td>CountQA</td><td>58.4</td><td>32.5</td><td>72.8</td><td>71.7</td><td>77.0</td></tr><tr><td>OmniDocBench1.5</td><td>85.5</td><td>86.6</td><td>90.0</td><td>91.2</td><td>91.4</td></tr><tr><td>OCR-Bench-V2(EN)</td><td>59.1</td><td>54.3</td><td>64.6</td><td>67.0</td><td>70.7</td></tr><tr><td>OCR-Bench-V2(ZH)</td><td>57.7</td><td>54.9</td><td>58.2</td><td>63.6</td><td>67.1</td></tr><tr><td>ODinW13</td><td>--</td><td>--</td><td>--</td><td>51.8</td><td>51.1</td></tr><tr><td colspan="6">Autonomous Driving</td></tr><tr><td>LingoQA</td><td>78.2</td><td>77.6</td><td>66.8</td><td>76.0</td><td>83.4</td></tr><tr><td>Ego3D-Bench↓</td><td>6.9</td><td>8.1</td><td>10.4</td><td>6.1</td><td>5.9</td></tr><tr><td>SURDS</td><td>64.6</td><td>58.3</td><td>64.0</td><td>73.2</td><td>77.2</td></tr><tr><td>VLADBench</td><td>77.1</td><td>48.0</td><td>73.1</td><td>75.6</td><td>77.2</td></tr><tr><td colspan="6">Video Understanding</td></tr><tr><td>VideoMME (w/ sub.)</td><td>89.5</td><td>86.1</td><td>88.4</td><td>87.8</td><td>88.0</td></tr><tr><td>VideoMMMU</td><td>82.4</td><td>85.2</td><td>85.3</td><td>84.0</td><td>85.4</td></tr><tr><td>MLVU (M-Avg)</td><td>86.1</td><td>81.7</td><td>84.7</td><td>86.7</td><td>87.4</td></tr><tr><td>TVBench</td><td>82.5</td><td>69.8</td><td>73.0</td><td>76.0</td><td>78.2</td></tr><tr><td>LVBench</td><td>77.4</td><td>63.0</td><td>75.1</td><td>74.8</td><td>76.2</td></tr></tbody></table>

\* Multimodal Search & Knowledge QA: All models evaluated with search augmentation enabled.<br>
\* BabyVision and CharXiv(RQ): Scores are reported as "with CI / without CI".<br>
\* VideoMME (w/ sub.): Scores are reported with subtitles.<br>
\* BC-VL and MMBC: Scores are reported with the recommended presence penalty 1.5 in BC tasks.<br>
\* ScreenSpot Pro and OSWorld-Verified: Scores are reported with "enable\_thinking=False".<br>
\* Empty cells (--) indicate the scores are not yet available.

Qwen3.7-Plus 的多模态能力提升，不仅是单点视觉理解能力的优化，而是围绕多模态智能体所需的关键能力系统性增强：**看懂复杂视觉输入、基于视觉进行推理、调用工具解决问题，并最终在代码或 GUI 环境中执行任务**。

在 **Multimodal Reasoning** 方面，Qwen3.7-Plus 在 BabyVision、MathVision、HiPhO、ERQA 和 VisFactor 等高难度视觉推理基准上取得强表现，体现出对图像细节、空间关系、物理常识和多步逻辑的综合理解能力。尤其在 BabyVision 上，相比 Qwen3.6-Plus 有显著提升，说明模型在更接近人类早期视觉认知和空间推理的任务上具备更强泛化能力。

在 **Visual Agent & Coding** 方向，Qwen3.7-Plus 在 ScreenSpot Pro、OSWorld-Verified 和 AndroidWorld 上显著提升，说明模型不仅能够识别屏幕内容，还能够定位关键 UI 元素、理解任务意图，并完成多步交互操作。在 QwenVision2Code 上，模型也展现了强视觉到代码生成能力，能够将图像、视频和设计参考转化为可执行代码。这类能力是多模态智能体从“看懂界面”走向“操作界面”和“构建界面”的基础。

在 **Multimodal Search & Knowledge QA** 方面，Qwen3.7-Plus 在 SimpleVQA、WorldVQA、MMSearchPlus、BC-VL 和 MMBC 上均有明显增强。模型可以将视觉输入与外部知识检索结合起来，回答单纯依赖图像内容无法完成的问题。这使它更适合真实世界任务：用户不只是问“图里有什么”，而是希望模型结合图像、常识和最新知识给出可靠答案。

在 **General Visual Understanding** 方面，Qwen3.7-Plus 覆盖真实世界场景、文档解析、图表阅读、OCR、计数和空间定位等基础能力，在 RealWorldQA、CountQA、OmniDocBench、CharXiv、OCR-Bench-V2 等任务上保持强表现。这些能力决定了模型能否稳定处理真实业务输入，包括截图、票据、表格、报告、海报、商品图和复杂 UI 页面。

此外，Qwen3.7-Plus 进一步增强了 **视频理解和驾驶场景理解**。在 VideoMMMU、MLVU、TVBench、LVBench 等视频任务上，它能够处理短视频和长视频中的事件、动作、时序和语义关系；在 LingoQA、Ego3D-Bench、SURDS 和 VLADBench 等驾驶相关评测中，也展现出对动态场景、交通参与者和空间关系的强理解能力。这为真实世界多模态智能体、自动驾驶理解和 embodied 场景打下了基础。

## 开始使用 Qwen3.7-Plus

Qwen3.7-Plus 现已通过 [阿里云百炼](https://bailian.console.aliyun.com/) 提供服务。

### API 使用方式

作为多模态模型，Qwen3.7-Plus 同时接受文本和图像/视频输入。它还支持 `preserve_thinking` 功能：在消息中保留所有前序轮次的思维内容，**推荐用于智能体任务**。

#### 阿里云百炼

阿里云百炼支持行业标准协议，包括兼容 OpenAI 规范的聊天补全（chat completions）和响应（responses）API。

```python
"""
Environment variables:
  DASHSCOPE_API_KEY: Your API Key from https://bailian.console.aliyun.com/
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
        "https://dashscope.aliyuncs.com/compatible-mode/v1",
    ),
)

messages = [{"role": "user", "content": "用Python写一个合并两个有序链表的函数。"}]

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

更多信息请访问 [API 文档](https://bailian.console.aliyun.com/?tab=doc#/doc/?type=model&url=2840915)。

### 多模态交互混合智能体

Qwen3.7-Plus 具备面向真实任务闭环执行的多模态混合智能体能力。它不仅能够理解视觉界面、感知屏幕内容、执行 GUI 操作与 CLI 调用，还能结合环境反馈进行代码生成、应用操作、测试验证与迭代优化，将“看、想、写、做、验”整合进统一的智能体工作流中，支撑复杂软件任务从理解到交付的端到端自动完成。

基于 Qwen3.7-Plus 构建的 Hybrid-Agent 智能体系统，将大模型的代码生成能力与 GUI 自动化执行深度融合，实现了从需求分析到版本迭代的 APP 全链路开发。Agent持续稳定运行 11+ 小时，全程自动完成了一款英语单词学习 APP 的完整研发闭环。累计生成代码超过 10,000+ 行，触发 Agent 调用超过 1,000+ 次，覆盖软件开发全生命周期的核心环节：需求文档生成、代码自动编写、自动化安装部署、测试用例创建 、GUI 自动化测试、多场景并行化测试、产品说明自动更新、自动版本迭代演进。

[视频](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.7/Figures/hybrid_agent.mp4)

针对专业桌面应用场景，Hybrid-Agent 智能体系统深度融合大模型的 GUI 感知能力与代码生成能力，实现了桌面端专业应用的一键自主复刻。Agent 全程自主完成了 macOS 原生 Stocks（股市）应用的高保真复刻，涵盖从需求理解到交付验证的完整闭环：自主交互原生应用并理解 UI 布局与功能细节，基于交互记录自动生成 SwiftUI 源码，接入 LongBridge 真实行情 API 获取实时市场数据，自动编译构建并启动复刻应用，最终自主执行 10 项功能验证测试——包括实时行情加载、股票选择与切换、多周期视图切换、搜索过滤、详细数据面板展示等——全部通过。最终交付的应用完整复现了原生 Stocks 的暗色主题、分栏布局、实时行情数据与完整交互体验。

[视频](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.7/Figures/hybrid_agent_stocks.mp4)

### 视觉Agent

Qwen3.7-Plus 可以作为强大的视觉 Agent，将视觉理解与工具使用相结合来解决复杂的视觉任务。通过代码解释器集成，它可以分析图像来找不同、补图块、解华容道、走迷宫、拼拼图——全程通过自主生成和执行代码完成。结合搜索增强，它能够基于网络知识对真实世界的视觉问题进行多模态推理和回答，支持单图、多图和视频输入。下面我们通过几组样例展示 Qwen3.7-Plus 的多模态智能体能力。

#### 多模态推理

在多模态推理中，我们引入了代码执行进一步提升模型的推理能力，会先理解图像中的结构和约束，再将视觉问题转化为可计算的问题表示，随后自主编写并执行代码进行求解、搜索或验证。例如，在找不同、补图块、华容道、迷宫和拼图等任务中，模型不仅需要识别图像内容，还需要进行空间建模、路径搜索、状态推演和结果校验。这类任务体现了 Qwen3.7-Plus 从“视觉感知”到“程序化求解”的能力。

Find the differences

Qwen3.7

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.7/demo/qwen37_cisearch/ci_finddiff_zh.mp4)

#### 搜索增强视觉问答

在搜索增强视觉问答中，Qwen3.7-Plus 可以将图像、视频或多图输入与网络搜索结合起来，回答真实世界知识问题。模型会先从视觉输入中提取关键实体、场景、文字和上下文线索，再通过搜索获取外部知识，并综合视觉证据和检索结果给出答案。这使模型能够处理大量开放世界问题，例如识别地点、理解事件背景、分析商品或物体信息，以及回答依赖最新知识的视觉问题。

Realworld VQA

Qwen3.7

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.7/demo/qwen37_cisearch/worldvqa_search.mp4)

### 视觉编程

Qwen3.7-Plus 展现了强大的视觉到代码生成能力。它可以将图像、视频、UI 截图和设计参考转化为可执行代码，覆盖从 SVG 复现到完整网页生成的多种场景。

#### 图像/视频转 SVG

在图像/视频转 SVG 任务中，模型需要理解视觉内容中的几何结构、颜色、布局、层级关系和动态变化，并将这些视觉元素用代码形式精确表达。这不仅要求模型“看懂图像”，也要求模型具备结构化表达和代码生成能力。对于图标、插画、动效、图形设计和信息可视化等场景，这类能力可以显著降低从视觉参考到可编辑代码资产的成本。

vision to svg

User

![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.7/demo/svg/raw_1.png)
Please generate svg code according to the image.

Qwen3.7

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.7/demo/svg/case1.mov)

#### 视觉驱动的网页设计

在视觉驱动的网页设计中，Qwen3.7-Plus 可以基于视觉参考、视频素材或设计意图生成完整交互式网页，同时模型可以借助生成工具完成网页设计的素材生产。模型不仅要复现页面风格，还需要组织布局、编写前端代码、处理交互逻辑，并将多模态素材整合进最终页面。这展示了 Qwen3.7-Plus 作为视觉编程助手的潜力：从“给一张参考图”到“生成一个可运行的网页原型”。

Web Design with Video-Generation

Qwen3.7

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.7/demo/webcoding_with_videogen/fashion_magazine_real4k.mov)

### 浏览器智能助手

我们基于 Qwen3.7-Plus 构建了浏览器智能助手，并通过 Qwen for Chrome 浏览器插件完成任务演示与录制。Qwen for Chrome 是一款嵌入 Chrome 浏览器的智能助手，用户可以在浏览器侧边栏中直接与 Qwen 对话，并在授权后切换至 Agent 模式。在该模式下，Qwen 能够感知当前网页内容、理解用户任务、规划操作步骤，并以 Browser Agent 的形式在真实浏览器环境中执行点击、输入、跳转、配置和验证等操作。

在此基础上，Qwen3.7 浏览器 Agent 将大模型的页面理解、任务规划与 GUI 自动化执行能力深度融合。面对非科班用户“采购一台最便宜 ECS 服务器”的需求，Agent 能够直接进入云控制台，完成实例规格比价、低成本选型、镜像与存储配置、安全组设置、订单确认等完整操作，并在价格变化、库存限制或购买受阻时主动反思和调整策略。随后，Agent 继续承接实例扩容与运维升级任务，自动完成停机、配置调整、磁盘扩容、服务恢复与结果验证，覆盖云服务器从采购到升级的真实使用链路。原本需要用户理解复杂控制台逻辑、反复切换页面并手动排查问题的流程，如今可以被 Agent 转化为连续、高效、可交付的浏览器自动化任务。

[视频](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.7/Figures/browser_agent_zh.mp4)

### 真实世界推理

Qwen3.7-Plus 在真实世界感知与多模态推理方面表现出色。真实场景往往比标准图像问答更复杂：画面中可能存在遮挡、杂乱背景、小目标、多对象关系、跨图对比和隐含物理常识。模型需要先稳定识别视觉细节，再结合空间关系、常识和逻辑推理给出可靠答案。

realworld counting

Qwen3.7

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.7/demo/counting_showcase.mp4)

### 代码及智能体

Qwen3.7-Plus 可以无缝集成到主流智能体框架和编程助手中：

#### Claude Code

Qwen API 支持 Anthropic API 协议，可直接与 **Claude Code** 配合使用：

```bash
npm install -g @anthropic-ai/claude-code

export ANTHROPIC_MODEL="qwen3.7-plus"
export ANTHROPIC_SMALL_FAST_MODEL="qwen3.7-plus"
export ANTHROPIC_BASE_URL=https://dashscope.aliyuncs.com/apps/anthropic
export ANTHROPIC_AUTH_TOKEN=<your_api_key>

claude
```

#### OpenClaw

通过 [百炼](https://www.alibabacloud.com/help/en/model-studio/openclaw) 连接 [OpenClaw](https://openclaw.ai)：

```bash
curl -fsSL https://molt.bot/install.sh | bash
export DASHSCOPE_API_KEY=<your_api_key>
openclaw dashboard
```

编辑 `~/.openclaw/openclaw.json` 进行配置：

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
        "primary": "bailian/qwen3.7-plus"
      }
    }
  }
}
```

#### Qwen Code

[Qwen Code](https://qwen.ai/qwencode) 针对 Qwen 系列进行了深度优化：

```bash
npm install -g @qwen-code/qwen-code@latest
qwen
```

## 总结

Qwen3.7-Plus 是我们目前最强的多模态智能体模型，将视觉理解与语言推理统一为一体化的智能体基座。它作为多模态交互混合智能体运行——感知真实世界场景、操作图形界面、基于视觉参考编写代码，并在 GUI 与 CLI 环境中端到端完成任务。作为全能型编码智能体与生产力助手，它处理从前端原型到复杂软件工程、从文档格式化到多步工作流自动化的全方位任务。它具备跨框架泛化能力，无论通过 Claude Code、OpenClaw、Qwen Code 还是其他框架部署，均能保持稳定表现。我们期待社区的反馈，也期待看到大家基于 Qwen3.7-Plus 构建的应用。

## 引用

```bibtex
@misc{qwen37plus,
    title = {{Qwen3.7-Plus}: Multimodal Agent Intelligence},
    url = {https://qwen.ai/blog?id=qwen3.7-plus},
    author = {{Qwen Team}},
    month = {May},
    year = {2026}
}
```
