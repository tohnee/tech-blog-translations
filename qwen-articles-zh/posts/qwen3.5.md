---
title: "Qwen3.5：迈向原生多模态智能体"
title_en: "Qwen3.5: Towards Native Multimodal Agents"
date: 2026-02-16
source: https://qwen.ai/blog?id=qwen3.5
crawled: 2026-12-22
zh_source: official（官方中文版，非翻译）
---

# Qwen3.5：迈向原生多模态智能体

> 原文：[Qwen3.5: Towards Native Multimodal Agents](https://qwen.ai/blog?id=qwen3.5) · Qwen 通义千问

![Qwen3 Main Image](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/3.5banner.png)

[QWEN CHAT](https://chat.qwen.ai)
[GitHub](https://github.com/QwenLM/Qwen3.5)
[Hugging Face](https://huggingface.co/Qwen/Qwen3.5-397B-A17B)
[ModelScope](https://modelscope.cn/models/Qwen/Qwen3.5-397B-A17B)
[DISCORD](https://discord.gg/yPEP2vHTu4)

我们很高兴正式发布 **Qwen3.5**，并推出Qwen3.5系列的第一款模型 **Qwen3.5-397B-A17B** 的开放权重版本。作为原生视觉-语言模型，Qwen3.5-397B-A17B 在推理、编程、智能体能力与多模态理解等全方位基准评估中表现优异，助力开发者与企业显著提升生产力。该模型采用创新的混合架构，将线性注意力（Gated Delta Networks）与稀疏混合专家（MoE）相结合，实现出色的推理效率：总参数量达 3970 亿，每次前向传播仅激活 170 亿参数，在保持能力的同时优化速度与成本。我们还将语言与方言支持从 119 种扩展至 201 种，为全球用户提供更广泛的可用性与更完善的支持。

- **Qwen3.5-Plus** 为该模型的 API 版本，通过[阿里云百炼](https://bailian.console.aliyun.com/)提供服务：
  - 1M token 上下文窗口
  - 官方工具及自适应调用

![](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.5/Figures/qwen3.5_397b_a17b_score.png)

## 模型表现

下面我们在多种评估任务与模态下，对 Qwen3.5 与前沿模型进行全面对比评估。

### 自然语言

<table><thead><tr><th></th><th>GPT5.2</th><th>Claude 4.5 Opus</th><th>Gemini-3 Pro</th><th>Qwen3-Max-Thinking</th><th>K2.5-1T-A32B</th><th>Qwen3.5-397B-A17B</th></tr></thead><tbody><tr><td colspan="7">Knowledge</td></tr><tr><td>MMLU-Pro</td><td>87.4</td><td>89.5</td><td>89.8</td><td>85.7</td><td>87.1</td><td>87.8</td></tr><tr><td>MMLU-Redux</td><td>95.0</td><td>95.6</td><td>95.9</td><td>92.8</td><td>94.5</td><td>94.9</td></tr><tr><td>SuperGPQA</td><td>67.9</td><td>70.6</td><td>74.0</td><td>67.3</td><td>69.2</td><td>70.4</td></tr><tr><td>C-Eval</td><td>90.5</td><td>92.2</td><td>93.4</td><td>93.7</td><td>94.0</td><td>93.0</td></tr><tr><td colspan="7">Instruction Following</td></tr><tr><td>IFEval</td><td>94.8</td><td>90.9</td><td>93.5</td><td>93.4</td><td>93.9</td><td>92.6</td></tr><tr><td>IFBench</td><td>75.4</td><td>58.0</td><td>70.4</td><td>70.9</td><td>70.2</td><td>76.5</td></tr><tr><td>MultiChallenge</td><td>57.9</td><td>54.2</td><td>64.2</td><td>63.3</td><td>62.7</td><td>67.6</td></tr><tr><td colspan="7">Long Context</td></tr><tr><td>AA-LCR</td><td>72.7</td><td>74.0</td><td>70.7</td><td>68.7</td><td>70.0</td><td>68.7</td></tr><tr><td>LongBench v2</td><td>54.5</td><td>64.4</td><td>68.2</td><td>60.6</td><td>61.0</td><td>63.2</td></tr><tr><td colspan="7">STEM</td></tr><tr><td>GPQA</td><td>92.4</td><td>87.0</td><td>91.9</td><td>87.4</td><td>87.6</td><td>88.4</td></tr><tr><td>HLE</td><td>35.5</td><td>30.8</td><td>37.5</td><td>30.2</td><td>30.1</td><td>28.7</td></tr><tr><td>HLE-Verified</td><td>43.3</td><td>38.8</td><td>48</td><td>37.6</td><td>--</td><td>37.6</td></tr><tr><td colspan="7">Reasoning</td></tr><tr><td>LiveCodeBench v6</td><td>87.7</td><td>84.8</td><td>90.7</td><td>85.9</td><td>85.0</td><td>83.6</td></tr><tr><td>HMMT Feb 25</td><td>99.4</td><td>92.9</td><td>97.3</td><td>98.0</td><td>95.4</td><td>94.8</td></tr><tr><td>HMMT Nov 25</td><td>100</td><td>93.3</td><td>93.3</td><td>94.7</td><td>91.1</td><td>92.7</td></tr><tr><td>IMOAnswerBench</td><td>86.3</td><td>84.0</td><td>83.3</td><td>83.9</td><td>81.8</td><td>80.9</td></tr><tr><td>AIME26</td><td>96.7</td><td>93.3</td><td>90.6</td><td>93.3</td><td>93.3</td><td>91.3</td></tr><tr><td colspan="7">General Agent</td></tr><tr><td>BFCL-V4</td><td>63.1</td><td>77.5</td><td>72.5</td><td>67.7</td><td>68.3</td><td>72.9</td></tr><tr><td>TAU2-Bench</td><td>87.1</td><td>91.6</td><td>85.4</td><td>84.6</td><td>77.0</td><td>86.7</td></tr><tr><td>VITA-Bench</td><td>38.2</td><td>56.3</td><td>51.6</td><td>40.9</td><td>41.9</td><td>49.7</td></tr><tr><td>DeepPlanning</td><td>44.6</td><td>33.9</td><td>23.3</td><td>28.7</td><td>14.5</td><td>34.3</td></tr><tr><td>Tool Decathlon</td><td>43.8</td><td>43.5</td><td>36.4</td><td>18.8</td><td>27.8</td><td>38.3</td></tr><tr><td>MCP-Mark</td><td>57.5</td><td>42.3</td><td>53.9</td><td>33.5</td><td>29.5</td><td>46.1</td></tr><tr><td colspan="7">Search Agent</td></tr><tr><td>HLE w/ tool</td><td>45.5</td><td>43.4</td><td>45.8</td><td>49.8</td><td>50.2</td><td>48.3</td></tr><tr><td>BrowseComp</td><td>65.8</td><td>67.8</td><td>59.2</td><td>53.9</td><td>--/74.9</td><td>69.0/78.6</td></tr><tr><td>BrowseComp-zh</td><td>76.1</td><td>62.4</td><td>66.8</td><td>60.9</td><td>--</td><td>70.3</td></tr><tr><td>WideSearch</td><td>76.8</td><td>76.4</td><td>68.0</td><td>57.9</td><td>72.7</td><td>74.0</td></tr><tr><td>Seal-0</td><td>45.0</td><td>47.7</td><td>45.5</td><td>46.9</td><td>57.4</td><td>46.9</td></tr><tr><td colspan="7">Multilingualism</td></tr><tr><td>MMMLU</td><td>89.5</td><td>90.1</td><td>90.6</td><td>84.4</td><td>86.0</td><td>88.5</td></tr><tr><td>MMLU-ProX</td><td>83.7</td><td>85.7</td><td>87.7</td><td>78.5</td><td>82.3</td><td>84.7</td></tr><tr><td>NOVA-63</td><td>54.6</td><td>56.7</td><td>56.7</td><td>54.2</td><td>56.0</td><td>59.1</td></tr><tr><td>INCLUDE</td><td>87.5</td><td>86.2</td><td>90.5</td><td>82.3</td><td>83.3</td><td>85.6</td></tr><tr><td>Global PIQA</td><td>90.9</td><td>91.6</td><td>93.2</td><td>86.0</td><td>89.3</td><td>89.8</td></tr><tr><td>PolyMATH</td><td>62.5</td><td>79.0</td><td>81.6</td><td>64.7</td><td>43.1</td><td>73.3</td></tr><tr><td>WMT24++</td><td>78.8</td><td>79.7</td><td>80.7</td><td>77.6</td><td>77.6</td><td>78.9</td></tr><tr><td>MAXIFE</td><td>88.4</td><td>79.2</td><td>87.5</td><td>84.0</td><td>72.8</td><td>88.2</td></tr><tr><td colspan="7">Coding Agent</td></tr><tr><td>SWE-bench Verified</td><td>80.0</td><td>80.9</td><td>76.2</td><td>75.3</td><td>76.8</td><td>76.4</td></tr><tr><td>SWE-bench Multilingual</td><td>72.0</td><td>77.5</td><td>65.0</td><td>66.7</td><td>73.0</td><td>69.3</td></tr><tr><td>SecCodeBench</td><td>68.7</td><td>68.6</td><td>62.4</td><td>57.5</td><td>61.3</td><td>68.3</td></tr><tr><td>Terminal Bench 2</td><td>54.0</td><td>59.3</td><td>54.2</td><td>22.5</td><td>50.8</td><td>52.5</td></tr></tbody></table>

\* HLE-Verified: a verified and revised version of Humanity’s Last Exam (HLE), accompanied by a transparent, component-wise verification protocol and a fine-grained error taxonomy. We open-source the dataset at <https://huggingface.co/datasets/skylenage/HLE-Verified>.<br>
\* TAU2-Bench: we follow the official setup except for the airline domain, where all models are evaluated by applying the fixes proposed in the Claude Opus 4.5 system card.<br>
\* MCP-Mark: GitHub MCP server uses v0.30.3 from api.githubcopilot.com; Playwright tool responses are truncated at 32k tokens.<br>
\* Search Agent: most Search Agents built on our model adopt a simple context-folding strategy(256k): once the cumulative Tool Response length reaches a preset threshold, earlier Tool Responses are pruned from the history to keep the context within limits.<br>
\* BrowseComp: we tested two strategies, simple context-folding achieved a score of 69.0, while using the same discard-all strategy as DeepSeek-V3.2 and Kimi K2.5 achieved 78.6.<br>
\* WideSearch: we use a 256k context window without any context management.<br>
\* MMLU-ProX: we report the averaged accuracy on 29 languages.<br>
\* WMT24++: a harder subset of WMT24 after difficulty labeling and rebalancing; we report the averaged scores on 55 languages using XCOMET-XXL.<br>
\* MAXIFE: we report the accuracy on English + multilingual original prompts (totally 23 settings).<br>
\* Empty cells (--) indicate scores not yet available or not applicable.

### 视觉语言

<table><thead><tr><th></th><th>GPT5.2</th><th>Claude 4.5 Opus</th><th>Gemini-3 Pro</th><th>Qwen3-VL-235B-A22B</th><th>K2.5-1T-A32B</th><th>Qwen3.5-397B-A17B</th></tr></thead><tbody><tr><td colspan="7">STEM and Puzzle</td></tr><tr><td>MMMU</td><td>86.7</td><td>80.7</td><td>87.2</td><td>80.6</td><td>84.3</td><td>85.0</td></tr><tr><td>MMMU-Pro</td><td>79.5</td><td>70.6</td><td>81.0</td><td>69.3</td><td>78.5</td><td>79.0</td></tr><tr><td>MathVision</td><td>83.0</td><td>74.3</td><td>86.6</td><td>74.6</td><td>84.2</td><td>88.6</td></tr><tr><td>Mathvista(mini)</td><td>83.1</td><td>80.0</td><td>87.9</td><td>85.8</td><td>90.1</td><td>90.3</td></tr><tr><td>We-Math</td><td>79.0</td><td>70.0</td><td>86.9</td><td>74.8</td><td>84.7</td><td>87.9</td></tr><tr><td>DynaMath</td><td>86.8</td><td>79.7</td><td>85.1</td><td>82.8</td><td>84.4</td><td>86.3</td></tr><tr><td>ZEROBench</td><td>9</td><td>3</td><td>10</td><td>4</td><td>9</td><td>12</td></tr><tr><td>ZEROBench_sub</td><td>33.2</td><td>28.4</td><td>39.0</td><td>28.4</td><td>33.5</td><td>41.0</td></tr><tr><td>BabyVision</td><td>34.4</td><td>14.2</td><td>49.7</td><td>22.2</td><td>36.5</td><td>52.3/43.3</td></tr><tr><td colspan="7">General VQA</td></tr><tr><td>RealWorldQA</td><td>83.3</td><td>77.0</td><td>83.3</td><td>81.3</td><td>81.0</td><td>83.9</td></tr><tr><td>MMStar</td><td>77.1</td><td>73.2</td><td>83.1</td><td>78.7</td><td>80.5</td><td>83.8</td></tr><tr><td>HallusionBench</td><td>65.2</td><td>64.1</td><td>68.6</td><td>66.7</td><td>69.8</td><td>71.4</td></tr><tr><td>MMBench<sub><small>EN-DEV-v1.1</small></sub></td><td>88.2</td><td>89.2</td><td>93.7</td><td>89.7</td><td>94.2</td><td>93.7</td></tr><tr><td>SimpleVQA</td><td>55.8</td><td>65.7</td><td>73.2</td><td>61.3</td><td>71.2</td><td>67.1</td></tr><tr><td colspan="7">Text Recognition and Document Understanding</td></tr><tr><td>OmniDocBench1.5</td><td>85.7</td><td>87.7</td><td>88.5</td><td>84.5</td><td>88.8</td><td>90.8</td></tr><tr><td>CharXiv(RQ)</td><td>82.1</td><td>68.5</td><td>81.4</td><td>66.1</td><td>77.5</td><td>80.8</td></tr><tr><td>MMLongBench-Doc</td><td>--</td><td>61.9</td><td>60.5</td><td>56.2</td><td>58.5</td><td>61.5</td></tr><tr><td>CC-OCR</td><td>70.3</td><td>76.9</td><td>79.0</td><td>81.5</td><td>79.7</td><td>82.0</td></tr><tr><td>AI2D_TEST</td><td>92.2</td><td>87.7</td><td>94.1</td><td>89.2</td><td>90.8</td><td>93.9</td></tr><tr><td>OCRBench</td><td>80.7</td><td>85.8</td><td>90.4</td><td>87.5</td><td>92.3</td><td>93.1</td></tr><tr><td colspan="7">Spatial Intelligence</td></tr><tr><td>ERQA</td><td>59.8</td><td>46.8</td><td>70.5</td><td>52.5</td><td>--</td><td>67.5</td></tr><tr><td>CountBench</td><td>91.9</td><td>90.6</td><td>97.3</td><td>93.7</td><td>94.1</td><td>97.2</td></tr><tr><td>RefCOCO(avg)</td><td>--</td><td>--</td><td>84.1</td><td>91.1</td><td>87.8</td><td>92.3</td></tr><tr><td>ODInW13</td><td>--</td><td>--</td><td>46.3</td><td>43.2</td><td>--</td><td>47.0</td></tr><tr><td>EmbSpatialBench</td><td>81.3</td><td>75.7</td><td>61.2</td><td>84.3</td><td>77.4</td><td>84.5</td></tr><tr><td>RefSpatialBench</td><td>--</td><td>--</td><td>65.5</td><td>69.9</td><td>--</td><td>73.6</td></tr><tr><td>LingoQA</td><td>68.8</td><td>78.8</td><td>72.8</td><td>66.8</td><td>68.2</td><td>81.6</td></tr><tr><td>V*</td><td>75.9</td><td>67.0</td><td>88.0</td><td>85.9</td><td>77.0</td><td>95.8/91.1</td></tr><tr><td>Hypersim</td><td>--</td><td>--</td><td>--</td><td>11.0</td><td>--</td><td>12.5</td></tr><tr><td>SUNRGBD</td><td>--</td><td>--</td><td>--</td><td>34.9</td><td>--</td><td>38.3</td></tr><tr><td>Nuscene</td><td>--</td><td>--</td><td>--</td><td>13.9</td><td>--</td><td>16.0</td></tr><tr><td colspan="7">Video Understanding</td></tr><tr><td>VideoMME<sub><small>(w sub.)</small></sub></td><td>86</td><td>77.6</td><td>88.4</td><td>83.8</td><td>87.4</td><td>87.5</td></tr><tr><td>VideoMME<sub><small>(w/o sub.)</small></sub></td><td>85.8</td><td>81.4</td><td>87.7</td><td>79.0</td><td>83.2</td><td>83.7</td></tr><tr><td>VideoMMMU</td><td>85.9</td><td>84.4</td><td>87.6</td><td>80.0</td><td>86.6</td><td>84.7</td></tr><tr><td>MLVU (M-Avg)</td><td>85.6</td><td>81.7</td><td>83.0</td><td>83.8</td><td>85.0</td><td>86.7</td></tr><tr><td>MVBench</td><td>78.1</td><td>67.2</td><td>74.1</td><td>75.2</td><td>73.5</td><td>77.6</td></tr><tr><td>LVBench</td><td>73.7</td><td>57.3</td><td>76.2</td><td>63.6</td><td>75.9</td><td>75.5</td></tr><tr><td>MMVU</td><td>80.8</td><td>77.3</td><td>77.5</td><td>71.1</td><td>80.4</td><td>75.4</td></tr><tr><td colspan="7">Visual Agent</td></tr><tr><td>ScreenSpot Pro</td><td>--</td><td>45.7</td><td>72.7</td><td>62.0</td><td>--</td><td>65.6</td></tr><tr><td>OSWorld-Verified</td><td>38.2</td><td>66.3</td><td>--</td><td>38.1</td><td>63.3</td><td>62.2</td></tr><tr><td>AndroidWorld</td><td>--</td><td>--</td><td>--</td><td>63.7</td><td>--</td><td>66.8</td></tr><tr><td colspan="7">Medical VQA</td></tr><tr><td>SLAKE</td><td>76.9</td><td>76.4</td><td>81.3</td><td>72.5</td><td>81.6</td><td>79.9</td></tr><tr><td>PMC-VQA</td><td>58.9</td><td>59.9</td><td>62.3</td><td>56.1</td><td>63.3</td><td>64.2</td></tr><tr><td>MedXpertQA-MM</td><td>73.3</td><td>63.6</td><td>76.0</td><td>47.6</td><td>65.3</td><td>70.0</td></tr></tbody></table>

\* MathVision：our model’s score is evaluated using a fixed prompt, e.g., “Please reason step by step, and put your final answer within \boxed{}.” For other models, we report the higher score between runs with and without the \boxed{} formatting.<br>
\* BabyVision: our model’s score is reported with CI (Code Interpreter) enabled; without CI, the result is 43.3.<br>
\* V\*: our model’s score is reported with CI (Code Interpreter) enabled; without CI, the result is 91.1.<br>
\* Empty cells (--) indicate scores not yet available or not applicable.<br>
\* Upon review, we found inconsistencies in the evaluation setup of the historical version Qwen3-VL-235B-A22B on SLAKE and PMC-VQA. The corresponding comparative scores were corrected on March 15, 2026.

相对于 Qwen3 系列模型，Qwen3.5 的 Post-training 性能提升主要来自于我们对各类 RL 任务和环境的全面扩展。我们更加强调 RL 环境的难度与可泛化性，而非针对特定指标或狭隘类别的 query 进行优化。下图展示了在通用 Agent 能力上，模型效果随 RL Environment scaling 带来的增益。整体性能由各模型在以下基准上的平均排名计算得出：BFCL-V4、VITA-Bench、DeepPlanning、Tool-Decathlon 和 MCP-Mark。更多任务的 scaling 效果将在我们即将发布的技术报告中详述。

![](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.5/Figures/qwen3.5_397b_a17b_scaling.png)

## 预训练

Qwen3.5 在能力、效率与通用性三个维度上推进预训练：

**能力（Power）**：在更大规模的视觉-文本语料上训练，并加强中英文、多语言、STEM 与推理数据，采用更严格的过滤，实现跨代持平：Qwen3.5-397B-A17B 与参数量超过 1T 的 Qwen3-Max-Base 表现相当。

**效率（Efficiency）**：基于 Qwen3-Next 架构——更高稀疏度的 MoE、Gated DeltaNet + Gated Attention 混合注意力、稳定性优化与多 token 预测。在 32k/256k 上下文长度下，Qwen3.5-397B-A17B 的解码吞吐量分别是 Qwen3-Max 的 8.6 倍/19.0 倍，且性能相当。Qwen3.5-397B-A17B 的解码吞吐量分别是 Qwen3-235B-A22B 的 3.5 倍/7.2 倍。

**通用性（Versatility）**：通过早期文本-视觉融合与扩展的视觉/STEM/视频数据实现原生多模态，在相近规模下优于 Qwen3-VL。多语言覆盖从 119 增至 201 种语言/方言；25 万词表（vs. 15 万）在多数语言上带来约 10–60% 的编码/解码效率提升。

![](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.5/Figures/qwen3.5_397b_a17b_inference.png)

以下是基座模型的性能表现。

<table><thead><tr><th></th><th>Qwen3-235B-A22B</th><th>GLM-4.5-355B-A32B</th><th>DeepSeeK-V3.2-671B-A37B</th><th>K2-1T-A32B</th><th>Qwen3.5-397B-A17B</th></tr></thead><tbody><tr><td colspan="6">General Knowledge &amp; Multilingual</td></tr><tr><td>MMLU</td><td>87.33</td><td>86.56</td><td>88.11</td><td>87.38</td><td>88.61</td></tr><tr><td>MMLU-Pro</td><td>67.73</td><td>65.00</td><td>62.82</td><td>67.64</td><td>76.01</td></tr><tr><td>MMLU-Redux</td><td>87.44</td><td>86.86</td><td>87.29</td><td>86.65</td><td>89.09</td></tr><tr><td>SuperGPQA</td><td>42.84</td><td>44.56</td><td>43.46</td><td>44.86</td><td>57.96</td></tr><tr><td>C-Eval</td><td>91.82</td><td>85.50</td><td>90.48</td><td>91.82</td><td>91.82</td></tr><tr><td>MMMLU</td><td>81.27</td><td>82.26</td><td>83.20</td><td>82.26</td><td>85.82</td></tr><tr><td>Include</td><td>75.26</td><td>73.41</td><td>76.52</td><td>72.05</td><td>79.27</td></tr><tr><td>Nova</td><td>66.52</td><td>60.96</td><td>60.40</td><td>61.44</td><td>67.55</td></tr><tr><td colspan="6">Reasoning &amp; STEM</td></tr><tr><td>BBH</td><td>87.95</td><td>87.68</td><td>86.03</td><td>89.11</td><td>90.98</td></tr><tr><td>KoRBench</td><td>50.80</td><td>52.80</td><td>54.00</td><td>53.84</td><td>54.08</td></tr><tr><td>GPQA</td><td>47.47</td><td>44.63</td><td>44.16</td><td>46.78</td><td>54.64</td></tr><tr><td>MATH</td><td>71.84</td><td>61.84</td><td>64.40</td><td>71.50</td><td>74.14</td></tr><tr><td>GSM8K</td><td>91.17</td><td>89.31</td><td>89.12</td><td>92.12</td><td>93.71</td></tr><tr><td colspan="6">Coding</td></tr><tr><td>Evalplus</td><td>77.60</td><td>69.49</td><td>62.68</td><td>71.77</td><td>79.32</td></tr><tr><td>MultiPLE</td><td>65.94</td><td>62.51</td><td>61.88</td><td>70.64</td><td>79.39</td></tr><tr><td>SWE-agentless</td><td>31.77</td><td>29.23</td><td>34.67</td><td>28.54</td><td>43.26</td></tr><tr><td>CRUX-I</td><td>64.25</td><td>67.63</td><td>63.25</td><td>70.50</td><td>71.13</td></tr><tr><td>CRUX-O</td><td>78.88</td><td>77.13</td><td>73.88</td><td>77.13</td><td>82.38</td></tr></tbody></table>

## 基础设施

Qwen3.5 通过异构基础设施实现高效的原生多模态训练：在视觉与语言组件上解耦并行策略，避免统一方案带来的低效。利用稀疏激活实现跨模块计算重叠，在混合文本-图像-视频数据上相比纯文本基线达到近 100% 的训练吞吐。在此基础上，原生 FP8 流水线对激活、MoE 路由与 GEMM 运算采用低精度，并通过运行时监控在敏感层保持 BF16，实现约 50% 的激活显存降低与超过 10% 的加速，并稳定扩展至数万亿 token。

为了持续释放强化学习的潜力，我们构建了可扩展的异步强化学习框架，支持 Qwen3.5 全尺寸模型，并全面覆盖文本、多模态及多轮交互场景。通过训推分离架构的解耦式设计，该框架显著提升了硬件利用率，实现了动态负载均衡和细粒度的故障恢复。配合 FP8 训推、Rollout 路由回放、投机采样以及多轮 Rollout 锁定等技术，我们进一步优化了系统吞吐，提高了训推一致性。通过系统与算法协同设计，该框架在严格控制样本陈旧性的基础上有效缓解了数据长尾问题，提高了训练曲线的稳定性和性能上限。此外，框架面向原生智能体工作流设计，能够实现稳定、无缝的多轮环境交互，消除了框架层的调度中断。这种解耦设计使得系统能够扩展百万级规模的 Agent 脚手架与环境，从而显著增强模型的泛化能力。上述优化最终取得了 3×–5× 的端到端加速，展现了卓越的稳定性、高效率与可扩展性。

![](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.5/Figures/qwen3.5_397b_a17b_infra.jpg)

## 开始使用 Qwen3.5

### 与 Qwen3.5 交互

欢迎在 [Qwen Chat](https://chat.qwen.ai) 上使用 Qwen3.5。我们提供自动（auto）、思考（thinking）与快速（fast）三种模式供用户选择。「自动」模式下用户可使用自适应思考，并调用搜索、代码解释器等工具；「思考」模式下模型会对难题进行深度思考；「快速」模式下模型将直接回答问题，不消耗思考 token。

### 阿里云百炼

用户可通过阿里云百炼调用我们的旗舰模型 Qwen3.5-Plus 进行体验。若要开启推理、联网搜索与 Code Interpreter 等高级能力，只需传入以下参数：

- `enable_thinking`：开启推理模式（链式思考）
- `enable_search`：开启联网搜索与 Code Interpreter<br>
  <br>
  示例代码如下：

```python
"""
Environment variables (per official docs):
  DASHSCOPE_API_KEY: Your API Key from https://bailian.console.aliyun.com
  DASHSCOPE_BASE_URL: (optional) Base URL for compatible-mode API.
  DASHSCOPE_MODEL: (optional) Model name; override for different models.
  DASHSCOPE_BASE_URL:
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

messages = [{"role": "user", "content": "Introduce Qwen3.5."}]

model = os.environ.get(
    "DASHSCOPE_MODEL",
    "qwen3.5-plus",
)
completion = client.chat.completions.create(
    model=model,
    messages=messages,
    extra_body={
        "enable_thinking": True,
        "enable_search": False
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

你可以将百炼 API 与 Qwen Code、Claude Code、Cline、OpenClaw、OpenCode 等第三方编程工具无缝集成，获得流畅的「vibe coding」体验。

## 总结及未来工作

Qwen3.5 凭借高效的混合架构与原生多模态推理，为通用数字智能体奠定了坚实基础。下一阶段的重点将从模型规模转向系统整合：构建具备跨会话持久记忆的智能体、面向真实世界交互的具身接口、自我改进机制，目标是能够长期自主运行、逻辑一致的系统，将当前以任务为边界的助手升级为可持续、可信任的伙伴。

## Demo

如今，具备 agent 能力的 Qwen3.5 能够结合多模态做到边思考、边搜索、边调用工具。

Think, search, and create

Qwen3.5

[视频](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/auto.mov)

### 代码及智能体

#### 网页开发

Qwen3.5 可以协助进行网页开发，尤其在构建网页和设计用户界面等前端任务方面表现出色。它能够将简单的指令转化为可运行的代码，让网站创建变得更加轻松高效。

Car Game

Qwen3.5

[视频](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/3.5_coding_videos/web_dev_1.mp4)

#### OpenClaw

Qwen3.5 可与 OpenClaw 集成，驱动编程任务。通过将 OpenClaw 作为第三方智能体环境集成，Qwen3.5 能够进行网页搜索、信息收集和结构化报告生成——它结合自身的推理与工具调用能力，以及 OpenClaw 的接口，为用户带来流畅的编码和研究体验。

Search and Report

Qwen3.5

[视频](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/3.5_coding_videos/OpenClaw.mp4)

[PDF](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/3.5_coding_videos/ai_report.pdf)

#### Qwen Code

以 Qwen3.5 为底层模型，[Qwen Code](https://github.com/QwenLM/qwen-code) 支持“vibe coding”体验，可将自然语言指令转化为代码、实时迭代开发项目，并支持如生成视频等富有创意的任务。Qwen Code 与 Qwen3.5 协同，为日常编程和探索性编程带来流畅高效的体验。

Vibe Coding

Qwen3.5

[视频](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/3.5_coding_videos/qwencode_1.mp4)

### 视觉智能体

#### GUI 智能体

Qwen3.5 可作为视觉智能体，自主操作手机与电脑完成日常任务。在移动端，它已适配更多主流应用，支持自然语言指令驱动操作；在 PC 端，能处理跨应用的数据整理、多步骤流程自动化等复杂任务，有效减少重复性人工干预，提升工作效率。

Excel

User

Fill the missing rows and columns which show the total value

Qwen3.5

[视频](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen3.5/demo/agent/ubuntu/vlc.mov)

#### 视觉编程

Qwen3.5 能将手绘界面草图转化为结构清晰的前端代码，对简单游戏视频进行逻辑还原，或将长视频内容自动提炼为结构化网页或可视化图表，降低创意到实现的门槛。

Video Game to Code

User

复刻这个小游戏的 HTML 代码[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.5/demo/video2code_game/demo_game.mp4)

Qwen3.5

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.5/demo/video2code_game/demo_game_res.mp4)

#### 空间智能

借助对图像像素级位置信息的建模，Qwen3.5 在物体计数、相对位置判断、空间关系描述等任务中表现更准确。它能有效缓解因视角变化或遮挡导致的误判，在自动驾驶场景理解、机器人导航等具身智能应用中展现出良好的空间感知潜力。

Intelligent Driving

User

What you are seeing are frames from a video sequence. Your answer should focus on the final dynamic outcome, rather than analyzing the results of each individual frame.
Why didn’t you stop at this intersection?

![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.5/demo/Intelligent_Driving/ad/ad_1.jpg)

![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.5/demo/Intelligent_Driving/ad/ad_2.jpg)

![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.5/demo/Intelligent_Driving/ad/ad_3.jpg)

![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.5/demo/Intelligent_Driving/ad/ad_4.jpg)

![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.5/demo/Intelligent_Driving/ad/ad_5.jpg)

Qwen3.5

<think>

The user wants to know why the vehicle didn’t stop at the intersection based on the provided video frames.

1. **Analyze the sequence of events:**

   - **Frames 1-3:** The vehicle is approaching an intersection. The traffic lights ahead are visible. In Frame 1 and 2, the lights are green. In Frame 3, the lights are still green.
   - **Frame 4:** The vehicle is closer to the stop line (marked with a bicycle symbol). The traffic lights have turned amber (yellow). The vehicle is already very close to the intersection.
   - **Frame 5:** The vehicle has crossed the stop line and is entering the intersection. The traffic lights are amber. The vehicle is proceeding through.
2. **Determine the traffic rule:** In the UK (driving on the left, red double-decker bus), an amber light means “Stop at the stop line.” However, there is a crucial exception: “You may go on only if the AMBER appears after you have crossed the stop line or are so close to it that to pull up might cause an accident.”
3. **Apply the rule to the visual evidence:**

   - In Frame 3, the light is green, and the car is approaching.
   - In Frame 4, the light turns amber. At this exact moment, the car is extremely close to the white stop line (the box with the bicycle symbol).
   - Stopping abruptly from that distance and speed would likely be dangerous or cause a rear-end collision (hard braking). The car is already committed to the intersection.
   - Therefore, the driver continued through because they were too close to stop safely when the light changed from green to amber.
4. **Formulate the answer:**

   - Start by identifying the state of the traffic lights. They were green as the car approached.
   - Note the change. As the car got very close to the intersection (specifically the advanced stop line for cyclists), the lights turned amber.
   - Explain the reasoning. Because the vehicle was already so close to the stop line when the light changed, stopping safely would have been difficult or dangerous. It’s the standard “point of no return” scenario. The driver proceeded through the amber light legally and safely because they were too close to stop.
5. **Refine the answer:** Ensure it directly answers “Why didn’t you stop?”

   - “I didn’t stop because the traffic lights turned amber just as I was approaching the stop line.”
   - “I was too close to the intersection to stop safely.”
   - “The lights were green initially, allowing me to approach.”

   Let’s combine these points. The primary reason is proximity to the stop line when the signal changed.

   - *Self-Correction/Check:* Did I miss anything?
     - Frame 1: Green light.
     - Frame 2: Green light.
     - Frame 3: Green light.
     - Frame 4: Amber light. The car is right at the bicycle box.
     - Frame 5: Amber light. The car is past the box.

   Conclusion stands: The light changed to amber when the vehicle was too close to stop safely.

</think>

I did not stop because the traffic lights turned amber just as I was approaching the stop line.

Looking at the sequence:

1. In the earlier frames, the traffic lights are clearly green, so I continued driving towards the intersection.
2. By the fourth frame, as I reached the advanced stop line (the box with the bicycle symbol), the lights changed to amber.
3. At that specific moment, I was too close to the intersection to stop safely without slamming on the brakes, so I proceeded through the junction while the light was amber.

Thinking with grounding

User

Is the telephone booth on the left or right side of the yellow van?
![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.5/demo/cotground/vstar_180.png)

Qwen3.5

<think>

The user wants to know the relative position of the telephone booth compared to the yellow van.

1. **Locate the yellow van:** I need to scan the street in the lower middle part of the image. I see a line of parked cars and moving vehicles. There is a distinct yellow van [403, 776, 423, 804] parked on the right side of the road (from the viewer’s perspective, it’s driving away or parked facing away, but actually, looking closely, it’s facing towards the camera, wait no, let’s re-evaluate). Let’s look at the traffic flow. The cars on the left are facing towards the camera (headlights visible? hard to tell, but they are parked). The cars on the right seem to be parked or moving. Wait, let’s look at the yellow vehicle. It’s a yellow van [403, 776, 423, 804].
2. **Locate the telephone booth:** I need to find a red telephone booth. Scanning near the yellow van. Just to the right of the yellow van, further down the sidewalk/street area, there is a red object. Let’s zoom in mentally. Ah, there is a red telephone booth [449, 796, 461, 831] standing on the sidewalk.
3. **Determine relative position:**
   - The yellow van is at roughly x=403 to x=423.
   - The telephone booth is at roughly x=449 to x=461.
   - Since the x-coordinate of the telephone booth is greater than the x-coordinate of the yellow van, the telephone booth is to the *right* of the yellow van from the viewer’s perspective.

Let me double-check.

- Yellow van: [403, 776, 423, 804]
- Telephone booth: [449, 796, 461, 831]
- The booth is clearly to the right of the van in the image frame.

Wait, is that definitely a telephone booth? Yes, it’s a classic red British phone box.
Is that definitely a yellow van? Yes, it looks like a small yellow delivery van or similar vehicle.

So, the telephone booth is on the right side of the yellow van.

</think>

The telephone booth is on the right side of the yellow van.

Qwen3.5

![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.5/demo/cotground/vstar_180_res.png)

#### 带图推理

突破传统抠图工具的局限，Qwen3.5原生支持代码级图像处理：可自动裁剪局部区域放大细节，或通过标注、增强等操作强化关键特征，实现更精细的视觉推理与分析。

Blackwhite Maze

User

画一画，找出红球到绿球的最短路线

(En: Draw it out and find the shortest path from the red ball to the green ball.)
![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.5/demo/Thinking_with_image/complicated_maze.jpg)

Qwen3.5

<think>

为了找到从红球到绿球的最短路线，我首先需要将图像转换为一个网格表示，识别出起点（红球）、终点（绿球）以及墙壁和路径。然后，我将使用广度优先搜索（BFS）算法来找到最短路径。

首先，我将读取图像，将其转换为灰度并二值化，以区分墙壁和路径。然后，我将检测红球和绿球的位置。

</think>

```python
import cv2
import numpy as np
import matplotlib.pyplot as plt
import collections

# Load the image
image = np.array(image_clue[0])

# The maze seems to be a grid. Let's try to determine the grid size.
# The image has a thick black border.
# Let's convert to HSV to detect red and green colors for start and end points.
hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)

# Define range of red colors
lower_red = np.array([0, 70, 50])
upper_red = np.array([10, 255, 255])
# Threshold the HSV image to get red components
mask1 = cv2.inRange(hsv, lower_red, upper_red)
# Sometimes red wraps around 180, so check upper end too
lower_red2 = np.array([160, 70, 50])
upper_red2 = np.array([180, 255, 255])
mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
mask_red = cv2.bitwise_or(mask1, mask2)

# Define range of green colors
lower_green = np.array([40, 70, 50])
upper_green = np.array([80, 255, 255])
mask_green = cv2.inRange(hsv, lower_green, upper_green)

# Find coordinates of red and green pixels
red_pixels = np.column_stack(np.where(mask_red > 0))
green_pixels = np.column_stack(np.where(mask_green > 0))

print(f"Red pixels count: {len(red_pixels)}")
print(f"Green pixels count: {len(green_pixels)}")

# Let's estimate grid size.
# The image looks like a square maze. Let's assume a standard size like 15x15 or similar.
h, w = image.shape[:2]
print(f"Image dimensions: {w}x{h}")

# Let's try to detect the grid lines or infer from the structure.
# The walls are black, paths are white.
gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
# Threshold to separate black walls from white paths
_, binary = cv2.threshold(gray, 128, 255, cv2.THRESH_BINARY)

# Let's try to infer grid size by looking at runs of pixels.
# Or simply assume a size based on visual inspection.
# Let's count transitions or look at the structure.
# Let's try to resize the image to various grid sizes and see which one makes sense.
# Common sizes are 10x10, 15x15, 20x20, etc.
# Let's try to detect the bounding box of the maze content first.
coords = cv2.findNonZero(255 - binary) # Find black pixels (walls)
x, y, w_maze, h_maze = cv2.boundingRect(coords)
print(f"Maze bounding box: x={x}, y={y}, w={w_maze}, h={h_maze}")

# It seems the maze fills most of the image.
# Let's try to determine grid size by checking common divisors or visual estimation.
# Let's assume the maze is roughly square.
# Let's try to print out potential grid sizes.
# If I look at the image, it seems to be around 17x17 or similar.
# Let's try to detect lines.

# Let's try a simpler approach: assume the maze is a grid of N x N cells.
# Let's try to find N such that the cell size is consistent.
# Let's try N from 10 to 30.
# The bounding box is likely the whole image or close to it.
# Let's assume the black border is part of the maze walls.

# Let's try to infer grid size by looking at the image dimensions.
# 512x512 is common, or similar. Let's check w, h again.
# Let's try to divide w and h by integers to see if we get a reasonable cell size.
# Let's guess the grid size is roughly 17x17 based on visual complexity.
# Let's try to detect the grid by looking at the binary image.

# Let's try to simply assume a grid size and see if it reconstructs well.
# Let's try to count the number of black/white transitions in the middle row/col.

# Let's try to detect the grid size by checking the run lengths in the binary image.
def estimate_grid_size(binary_img):
    # Scan middle row and column
    mid_row = binary_img[h//2, :]
    mid_col = binary_img[:, w//2]
  <br>
    # This might be noisy. Let's try to just guess based on image size.
    # Let's print image size first.
    return

print(f"Image shape: {image.shape}")

# Let's try to visualize the masks to confirm start and end points.
plt.figure(figsize=(15, 5))

plt.subplot(1, 3, 1)
plt.imshow(image)
plt.title(f"Original Image ({w}x{h})")
plt.axis('off')

plt.subplot(1, 3, 2)
plt.imshow(mask_red, cmap='gray')
plt.title(f"Red Mask (Start): {len(red_pixels)} pixels")
plt.axis('off')

plt.subplot(1, 3, 3)
plt.imshow(mask_green, cmap='gray')
plt.title(f"Green Mask (End): {len(green_pixels)} pixels")
plt.axis('off')

plt.tight_layout()
plt.show()

# Calculate centroids for start and end
if len(red_pixels) > 0:
    start_y, start_x = np.mean(red_pixels, axis=0).astype(int)
    print(f"Start point (pixel): ({start_x}, {start_y})")
else:
    start_x, start_y = -1, -1

if len(green_pixels) > 0:
    end_y, end_x = np.mean(green_pixels, axis=0).astype(int)
    print(f"End point (pixel): ({end_x}, {end_y})")
else:
    end_x, end_y = -1, -1
```

User

Red pixels count: 279
Green pixels count: 238
Image dimensions: 612x606
Maze bounding box: x=15, y=15, w=587, h=586
Image shape: (606, 612, 3)
![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.5/demo/Thinking_with_image/0e5fa726-72e2-4b96-9709-6aa7270a9983.png)
Start point (pixel): (61, 60)
End point (pixel): (555, 554)

Qwen3.5

<think>

图像已成功加载并处理。我检测到了红球和绿球的位置，以及迷宫的边界框。

- 图像尺寸：612x606
- 迷宫边界框：x=15, y=15, w=587, h=586
- 红球中心（像素坐标）：(61, 60)
- 绿球中心（像素坐标）：(555, 554)

接下来，我需要确定迷宫的网格大小。从边界框的宽度和高度（587x586）来看，这似乎是一个正方形区域。通常迷宫是由相同大小的单元格组成的。让我尝试推断网格的尺寸。
假设迷宫是一个 N x N 的网格。
587 和 586 非常接近。如果这是一个 17x17 的网格（包括墙壁），每个单元格大约是 34-35 像素。
让我尝试通过检查图像中的线条或简单的除法来确定网格大小。
587 / 17 = 34.52…
586 / 17 = 34.47…
这看起来不太像整数。
让我们尝试其他常见的尺寸，比如 15x15, 19x19, 21x21 等。
或者，我可以尝试根据红球和绿球的位置以及边界框来推断。
红球在左上角，绿球在右下角。
让我尝试将边界框内的图像分割成网格，并尝试几种可能的网格尺寸，看看哪种能产生清晰的黑白模式。
考虑到边界框是 587x586，这可能意味着最外圈是墙壁。
让我们尝试检测边缘或简单的阈值来估算单元格大小。
或者，我可以假设网格大小是使得 587 和 586 能被整除的数。
587 是质数吗？587 / 1 = 587.
586 = 2 \* 293.
这有点奇怪。也许边界框检测有轻微偏差，或者迷宫本身不是完美的正方形网格，或者最外层的黑边厚度不同。
让我重新检查边界框。也许我应该直接对整个图像进行网格化，或者尝试找到一个更规则的子区域。
让我们尝试打印出边界框内图像的一些统计信息，或者尝试假设一个网格大小并可视化它。
常见的迷宫尺寸如 10x10, 15x15, 20x20 等。
如果单元格大小是 34 像素，17 \* 34 = 578。
如果单元格大小是 35 像素，17 \* 35 = 595。
如果单元格大小是 30 像素，19 \* 30 = 570，20 \* 30 = 600。
让我们尝试自动检测网格大小。我可以计算水平和垂直方向上的投影，或者寻找重复的模式。
另一种方法是，假设迷宫由黑色墙壁和白色路径组成。
让我尝试将边界框内的图像调整大小到不同的网格尺寸，看看哪个看起来最清晰。
但首先，让我确认边界框是否准确。
从显示的裁剪图来看，边界框似乎包含了整个迷宫区域。
让我们尝试假设网格大小为 17x17 或 19x19 或类似，并查看平均颜色。
或者，我可以简单地尝试将图像划分为 N x N 个单元格，其中 N 使得单元格大小接近整数。
587 和 586 非常接近 588 (which is 17*34.58… no, 17*34=578, 17*35=595).
也许网格是 15x15? 587/15 = 39.13.
也许是 20x20? 587/20 = 29.35.
也许是 21x21? 587/21 = 27.95. 接近 28. 21*28 = 588.
如果是 21x21 的网格，每个单元格 28 像素，总宽 588。边界框宽 587，非常接近。
如果是 21x21 的网格，每个单元格 28 像素，总高 588。边界框高 586，也非常接近。
这很有希望。让我尝试用 21x21 的网格来解析迷宫。
单元格大小约为 28 像素。
起始点 (61, 60) 相对于边界框 (15, 15) 是 (46, 45)。
46/28 = 1.64, 45/28 = 1.60. 这看起来像是在 (1,1) 或 (2,2) 附近。
等等，红球是在左上角的白色路径里。通常迷宫的入口/出口在边缘。
看原图，红球在左上角的一个白色格子里，周围有黑边。
让我们尝试用代码来确认网格大小和解析迷宫。
我将尝试几种可能的网格尺寸（例如 17x17, 19x19, 21x21），并检查哪种尺寸产生的二值化网格最一致（即每个单元格要么是纯黑，要么是纯白，或者有明显的中心点颜色）。

修正思路：

1. 提取边界框内的图像。
2. 尝试将图像划分为 N x N 网格。
3. 对于每个网格单元，计算平均颜色。
4. 根据颜色判断是墙壁还是路径。
5. 确定起点和终点的网格坐标。
6. 使用 BFS 寻找最短路径。
7. 绘制路径。

我将首先尝试推断网格大小。
边界框宽 587，高 586。
可能的网格尺寸 N 和单元格大小 S：
N=17, S=34.5
N=19, S=30.9
N=21, S=27.95 -> 28
N=29, S=20.2
N=31, S=18.9
让我尝试 N=21, S=28。总尺寸 588x588。边界框 587x586。误差很小，可能是裁剪或抗锯齿造成的。
让我尝试 N=17, S=34.5 (不太可能)。
让我尝试 N=15, S=39.1.
让我尝试 N=29, S=20.
让我尝试 N=30, S=19.5.

我将编写代码来尝试 N=21 (S=28) 和 N=17 (S=34) 等，并可视化网格以确认。
同时，我也需要处理起点和终点。红球和绿球可能占据整个单元格或部分单元格。
从掩膜图看，红球和绿球是明显的圆点。
我将使用之前检测到的红球和绿球中心坐标来定位它们在网格中的位置。
相对坐标：
Start: (61-15, 60-15) = (46, 45)
End: (555-15, 554-15) = (540, 539)

如果 S=28:
Start cell: (46/28, 45/28) = (1.64, 1.60) -> 可能是 (1,1) 或 (2,2) 索引？
End cell: (540/28, 539/28) = (19.28, 19.25) -> 可能是 (19,19) 或 (20,20)？
如果网格是 21x21，索引 0-20。
(1,1) 和 (19,19) 看起来是合理的内部位置，或者靠近边缘。
看原图，红球在左上角第二个格子（如果第一个是黑边）？或者就是角落的格子。
通常迷宫最外圈是墙壁。
如果最外圈是墙壁，那么路径从 (1,1) 开始。
让我们尝试用代码来验证。

</think>

```python
import cv2
import numpy as np
import matplotlib.pyplot as plt
import collections

# Load the image
image = np.array(image_clue[0])

# The maze seems to be a grid. Let's try to determine the grid size.
# The image has a thick black border.
# Let's convert to HSV to detect red and green colors for start and end points.
hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)

# Define range of red colors
lower_red = np.array([0, 70, 50])
upper_red = np.array([10, 255, 255])
# Threshold the HSV image to get red components
mask1 = cv2.inRange(hsv, lower_red, upper_red)
# Sometimes red wraps around 180, so check upper end too
lower_red2 = np.array([160, 70, 50])
upper_red2 = np.array([180, 255, 255])
mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
mask_red = cv2.bitwise_or(mask1, mask2)

# Define range of green colors
lower_green = np.array([40, 70, 50])
upper_green = np.array([80, 255, 255])
mask_green = cv2.inRange(hsv, lower_green, upper_green)

# Find coordinates of red and green pixels
red_pixels = np.column_stack(np.where(mask_red > 0))
green_pixels = np.column_stack(np.where(mask_green > 0))

print(f"Red pixels count: {len(red_pixels)}")
print(f"Green pixels count: {len(green_pixels)}")

# Let's estimate grid size.
# The image looks like a square maze. Let's assume a standard size like 15x15 or similar.
h, w = image.shape[:2]
print(f"Image dimensions: {w}x{h}")

# Let's try to detect the grid lines or infer from the structure.
# The walls are black, paths are white.
gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
# Threshold to separate black walls from white paths
_, binary = cv2.threshold(gray, 128, 255, cv2.THRESH_BINARY)

# Let's try to infer grid size by looking at runs of pixels.
# Or simply assume a size based on visual inspection.
# Let's count transitions or look at the structure.
# Let's try to resize the image to various grid sizes and see which one makes sense.
# Common sizes are 10x10, 15x15, 20x20, etc.
# Let's try to detect the bounding box of the maze content first.
coords = cv2.findNonZero(255 - binary) # Find black pixels (walls)
x, y, w_maze, h_maze = cv2.boundingRect(coords)
print(f"Maze bounding box: x={x}, y={y}, w={w_maze}, h={h_maze}")

# It seems the maze fills most of the image.
# Let's try to determine grid size by checking common divisors or visual estimation.
# Let's assume the maze is roughly square.
# Let's try to print out potential grid sizes.
# If I look at the image, it seems to be around 17x17 or similar.
# Let's try to detect lines.

# Let's try a simpler approach: assume the maze is a grid of N x N cells.
# Let's try to find N such that the cell size is consistent.
# Let's try N from 10 to 30.
# The bounding box is likely the whole image or close to it.
# Let's assume the black border is part of the maze walls.

# Let's try to infer grid size by looking at the image dimensions.
# 512x512 is common, or similar. Let's check w, h again.
# Let's try to divide w and h by integers to see if we get a reasonable cell size.
# Let's guess the grid size is roughly 17x17 based on visual complexity.
# Let's try to detect the grid by looking at the binary image.

# Let's try to simply assume a grid size and see if it reconstructs well.
# Let's try to count the number of black/white transitions in the middle row/col.

# Let's try to detect the grid size by checking the run lengths in the binary image.
def estimate_grid_size(binary_img):
    # Scan middle row and column
    mid_row = binary_img[h//2, :]
    mid_col = binary_img[:, w//2]
  <br>
    # This might be noisy. Let's try to just guess based on image size.
    # Let's print image size first.
    return

print(f"Image shape: {image.shape}")

# Let's try to visualize the masks to confirm start and end points.
plt.figure(figsize=(15, 5))

plt.subplot(1, 3, 1)
plt.imshow(image)
plt.title(f"Original Image ({w}x{h})")
plt.axis('off')

plt.subplot(1, 3, 2)
plt.imshow(mask_red, cmap='gray')
plt.title(f"Red Mask (Start): {len(red_pixels)} pixels")
plt.axis('off')

plt.subplot(1, 3, 3)
plt.imshow(mask_green, cmap='gray')
plt.title(f"Green Mask (End): {len(green_pixels)} pixels")
plt.axis('off')

plt.tight_layout()
plt.show()

# Calculate centroids for start and end
if len(red_pixels) > 0:
    start_y, start_x = np.mean(red_pixels, axis=0).astype(int)
    print(f"Start point (pixel): ({start_x}, {start_y})")
else:
    start_x, start_y = -1, -1

if len(green_pixels) > 0:
    end_y, end_x = np.mean(green_pixels, axis=0).astype(int)
    print(f"End point (pixel): ({end_x}, {end_y})")
else:
    end_x, end_y = -1, -1
```

User

Grid size: 21x21, Cell size: 28
Cluster centers: [[ 47.1935085 ]
[200.60667539]]
Start pixel (relative): (46, 45) -> Grid: (1, 1)
End pixel (relative): (540, 539) -> Grid: (19, 19)
Maze grid shape: (21, 21)
Start cell value: 1, End cell value: 1
Path found: [(1, 1), (1, 2), (1, 3), (2, 3), (3, 3), (4, 3), (5, 3), (6, 3), (7, 3), (8, 3), (8, 4), (8, 5), (8, 6), (8, 7), (8, 8), (7, 8), (6, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (1, 9), (1, 10), (1, 11), (1, 12), (2, 12), (3, 12), (3, 13), (3, 14), (4, 14), (5, 14), (6, 14), (6, 13), (6, 12), (6, 11), (6, 10), (7, 10), (8, 10), (8, 11), (8, 12), (9, 12), (10, 12), (10, 11), (10, 10), (10, 9), (10, 8), (10, 7), (10, 6), (11, 6), (12, 6), (12, 5), (12, 4), (12, 3), (11, 3), (10, 3), (10, 2), (10, 1), (11, 1), (12, 1), (13, 1), (14, 1), (15, 1), (16, 1), (17, 1), (17, 2), (17, 3), (18, 3), (19, 3), (19, 4), (19, 5), (19, 6), (19, 7), (19, 8), (18, 8), (17, 8), (17, 9), (16, 9), (16, 10), (15, 10), (14, 10), (13, 10), (12, 10), (12, 11), (12, 12), (13, 12), (14, 12), (15, 12), (16, 12), (17, 12), (17, 13), (17, 14), (18, 14), (19, 14), (19, 15), (19, 16), (19, 17), (19, 18), (19, 19)]
![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.5/demo/Thinking_with_image/a2529aad-b91c-4992-bfe5-0903d2b4ef33.png)
Start point (pixel): (61, 60)
End point (pixel): (555, 554)

Qwen3.5

<think>

代码成功解析了迷宫并找到了路径。

- 网格大小：21x21
- 单元格大小：28
- 起点网格坐标：(1, 1)
- 终点网格坐标：(19, 19)
- 路径长度：99 步
- 右侧图像显示了找到的路径（红色），从绿色起点到蓝色终点。

路径看起来是连贯的，并且遵循白色路径。
我现在需要生成最终的图像，将路径绘制在原始图像上，或者像右侧那样显示解决方案。
用户要求“画一画，找出红球到绿球的最短路线”。
我将创建一个图像，在原始迷宫上叠加红色的路径线。
为了更美观，我可以将路径坐标转换回像素坐标并绘制线条或填充单元格。
由于我已经有了网格化的表示，我可以直接在调整大小后的图像上绘制，或者映射回原始坐标。
考虑到原始图像有边界框，我将把路径映射回原始图像的坐标系。

映射逻辑：
网格坐标 (r, c) 对应于边界框内的像素区域。
边界框左上角：(15, 15)
单元格大小：28
网格单元 (r, c) 的中心像素坐标（相对于边界框）：(c*28 + 14, r*28 + 14)
加上边界框偏移：(15 + c*28 + 14, 15 + r*28 + 14) = (c*28 + 29, r*28 + 29)
或者简单地绘制填充矩形。

让我在原始图像上绘制路径。
我将使用 OpenCV 在原始图像副本上绘制红色线条或矩形。
为了清晰，我将绘制连接路径中每个单元格中心的线条，线宽设为单元格大小的一半或更小。
或者，我可以简单地填充路径经过的单元格。
让我们尝试绘制连接中心的线条，颜色为红色，线宽为 10 像素左右。

首先，我需要重新加载原始图像（或者使用之前加载的），然后应用路径绘制。
由于我无法直接访问之前的变量，我需要在新的代码块中重新定义必要的变量或重新运行部分代码。
不过，我可以简单地使用之前计算出的路径坐标和参数。
路径坐标：`path` 变量。
边界框：(15, 15)
单元格大小：28

我将编写代码来：

1. 加载原始图像。
2. 定义路径坐标列表。
3. 将路径坐标转换为像素坐标。
4. 在图像上绘制路径。
5. 显示结果。

</think>

```python
import cv2
import numpy as np
import matplotlib.pyplot as plt

# Load the original image
image_path = image_clue[0]
image = np.array(image_path)

# Parameters from previous step
bbox_x, bbox_y = 15, 15
cell_size = 28
# Path coordinates from previous execution
path_coords = [
    (1, 1), (1, 2), (1, 3), (2, 3), (3, 3), (4, 3), (5, 3), (6, 3), (7, 3), (8, 3),
    (8, 4), (8, 5), (8, 6), (8, 7), (8, 8), (7, 8), (6, 8), (5, 8), (4, 8), (3, 8),
    (2, 8), (1, 8), (1, 9), (1, 10), (1, 11), (1, 12), (2, 12), (3, 12), (3, 13),
    (3, 14), (4, 14), (5, 14), (6, 14), (6, 13), (6, 12), (6, 11), (6, 10), (7, 10),
    (8, 10), (8, 11), (8, 12), (9, 12), (10, 12), (10, 11), (10, 10), (10, 9), (10, 8),
    (10, 7), (10, 6), (11, 6), (12, 6), (12, 5), (12, 4), (12, 3), (11, 3), (10, 3),
    (10, 2), (10, 1), (11, 1), (12, 1), (13, 1), (14, 1), (15, 1), (16, 1), (17, 1),
    (17, 2), (17, 3), (18, 3), (19, 3), (19, 4), (19, 5), (19, 6), (19, 7), (19, 8),
    (18, 8), (17, 8), (17, 9), (16, 9), (16, 10), (15, 10), (14, 10), (13, 10), (12, 10),
    (12, 11), (12, 12), (13, 12), (14, 12), (15, 12), (16, 12), (17, 12), (17, 13),
    (17, 14), (18, 14), (19, 14), (19, 15), (19, 16), (19, 17), (19, 18), (19, 19)
]

# Create a copy of the image to draw on
image_copy = image.copy()

# Function to get pixel center from grid coordinate
def get_pixel_center(r, c):
    x = bbox_x + c * cell_size + cell_size // 2
    y = bbox_y + r * cell_size + cell_size // 2
    return (x, y)

# Draw the path
# We can draw lines between centers or fill rectangles. Filling rectangles might look blocky but accurate.
# Drawing lines with a thick width is usually smoother.
points = [get_pixel_center(r, c) for r, c in path_coords]
points_np = np.array(points, dtype=np.int32).reshape((-1, 1, 2))

# Draw lines
# Color: Red (255, 0, 0)
# Thickness: 10
cv2.polylines(image_copy, [points_np], isClosed=False, color=(255, 0, 0), thickness=12)

# Also mark start and end points clearly
# Start: Green (0, 255, 0) - wait, original start is red, end is green.
# Let's keep original colors or use distinct ones. The user asked to find the route from red to green.
# I'll draw the path in a distinct color, maybe blue or keep red but thicker.
# Let's use a bright magenta or just red with high thickness.
# Let's re-draw with a slightly different color to stand out, e.g., (0, 255, 255) Cyan or (255, 0, 255) Magenta.
# But red is fine if it's thick enough. Let's use (255, 50, 50) to be slightly different from the start dot.
# Actually, let's just use the red color (255, 0, 0) as requested "red ball to green ball".
# Let's re-draw with thickness 14 to cover the path well.
cv2.polylines(image_copy, [points_np], isClosed=False, color=(255, 0, 0), thickness=14)

# Highlight start and end
start_pt = get_pixel_center(1, 1)
end_pt = get_pixel_center(19, 19)
cv2.circle(image_copy, start_pt, 8, (255, 0, 0), -1) # Red start
cv2.circle(image_copy, end_pt, 8, (0, 128, 0), -1) # Green end

plt.figure(figsize=(15, 15))
plt.imshow(image_copy)
plt.axis('off')
plt.tight_layout()
plt.show()
```

User

![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.5/demo/Thinking_with_image/10c97490-e7b0-441b-b0cf-4d7a4e95812c.png)

Qwen3.5

<think>

代码成功执行，并在原始图像上绘制了从红球到绿球的最短路径（红色线条）。
路径看起来正确地沿着白色通道行进，避开了黑色墙壁。
起点和终点也正确对应。
现在我可以向用户展示结果并简要说明。

</think>

这是从红球到绿球的最短路线图：

![Solved Maze](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.5/demo/Thinking_with_image/10c97490-e7b0-441b-b0cf-4d7a4e95812c.png)

**解题步骤：**

1. **图像识别**：首先识别出迷宫的边界、墙壁（黑色区域）和路径（白色区域），并定位红球（起点）和绿球（终点）的位置。
2. **网格化**：将迷宫划分为 21x21 的网格，每个单元格大小为 28x28 像素。
3. **路径搜索**：使用广度优先搜索（BFS）算法在网格中寻找从起点到终点的最短路径。
4. **绘制结果**：将找到的路径坐标映射回原始图像像素坐标，并绘制红色线条。

红色线条即为最短路线，共经过 99 个步骤。

#### 视觉推理

相比 Qwen3-VL，Qwen3.5 在学科解题及其他视觉推理任务上表现更稳健。通过将图像内容与上下文理解相结合，它能进行多步逻辑推理，为教育、科研等领域的多模态 Agent 应用提供更可靠的基础。

Puzzle

User

找出不同的那一个
![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.5/demo/STEM/stem-case6.jpeg)

Qwen3.5

<think>

用户想要找出图片中“不同的那一个”。

1. **观察整体结构**：这是一个5x5的网格，总共有25个看起来非常相似的图案。
2. **分析图案细节**：每个图案都由以下部分组成：

   - 最外层是一个正方形框（青色）。
   - 中间有一个菱形（青色）。
   - 菱形内部有一组同心圆（紫色/蓝色渐变）。
   - 最中心有一个小白点。
3. **寻找差异**：我需要逐个扫描这些方块，寻找细微的差别。

   - **第一行**：
     - 第1个：正常。
     - 第2个：正常。
     - 第3个：正常。
     - 第4个：仔细看中间的菱形。它的角度似乎有点歪？或者里面的圆有点歪？不，看那个菱形，它的顶点没有对齐正方形的边中点。它是旋转了一点点。让我们再仔细看看。
     - 第5个：正常。
   - **第二行**：全部看起来都很正。
   - **第三行**：全部看起来都很正。
   - **第四行**：全部看起来都很正。
   - **第五行**：全部看起来都很正。
4. **确认差异点**：让我们把焦点放在第一行第四个（Row 1, Column 4）。

   - 对比它和旁边的（Row 1, Column 3 和 Row 1, Column 5）。
   - 在正常的方块中，内部的菱形顶点正好接触外部正方形边框的中点。
   - 在Row 1, Column 4中，内部的菱形明显是倾斜的/旋转的。它的顶点没有对准边框的中点，而是偏向了右边/顺时针旋转了一点。里面的同心圆也跟着稍微有点歪，或者只是菱形歪了。仔细看，其实是整个内部结构（菱形+圆）相对于外框发生了旋转，或者仅仅是菱形旋转了。
   - 再仔细看，其实是**菱形**旋转了。外框是正的。里面的同心圆看起来还是正的（圆心在中心），但是包围圆的那个菱形是歪的。
   - 等等，让我再仔细看一眼。
   - 看Row 1, Col 4。那个蓝色的菱形框。它的四个角没有顶在外部大方框的边中点上。它是顺时针旋转了一点角度。
   - 看其他所有格子，菱形都是正正的，角顶着边的中点。
5. **结论**：不同的那个位于第一行，第四列。
6. **构建回答**：

   - 指出位置：第一行，从左数第四个。
   - 解释原因：那个格子里面的菱形（或者说是内部的整体图案）发生了旋转/倾斜，不像其他格子那样是正对着的。

   *自我修正/再次确认*：
   让我再看一遍图，确保没有看漏。

   - R1C1: 正
   - R1C2: 正
   - R1C3: 正
   - R1C4: **歪的**。菱形顺时针旋转了。
   - R1C5: 正
   - R2: 全部正
   - R3: 全部正
   - R4: 全部正
   - R5: 全部正

   确实是R1C4。

   回答策略：直接告诉用户位置，并最好用红圈或者文字描述清楚。既然我不能画图，就用文字描述位置。

   位置描述：第一行，第四个。
   特征描述：中间的菱形是歪的（旋转了），而其他的都是正的。

</think>

不同的那一个位于**第一行，从左数第四个**。

**原因：**
在这个格子里，中间的蓝色菱形（以及内部的圆环）发生了轻微的**顺时针旋转/倾斜**，它的角没有像其他格子那样正对着外框边的中点。其他所有的图案都是端正对齐的。

## 多语言

Qwen3.5 语言能力全面升级，支持超200种语言和方言，在 Qwen3 语种支持的基础上，重点低资源语言进行了扩充，以更广阔的语言图谱，赋能全球 AI 平权。

| 语系 | 语种&方言 |
| --- | --- |
| 印欧语系 | 英语、法语、葡萄牙语、德语、罗马尼亚语、瑞典语、丹麦语、保加利亚语、俄语、捷克语、希腊语、乌克兰语、西班牙语、荷兰语、斯洛伐克语、克罗地亚语、波兰语、立陶宛语、挪威语（博克马尔语）、挪威尼诺斯克语、波斯语、斯洛文尼亚语、古吉拉特语、拉脱维亚语、意大利语、奥克语、尼泊尔语、马拉地语、白俄罗斯语、塞尔维亚语、卢森堡语、威尼斯语、阿萨姆语、威尔士语、西里西亚语、阿斯图里亚语、恰蒂斯加尔语、阿瓦德语、迈蒂利语、博杰普尔语、信德语、爱尔兰语、法罗语、印地语、旁遮普语、孟加拉语、奥里雅语、塔吉克语、东意第绪语、伦巴第语、利古里亚语、西西里语、弗留利语、撒丁岛语、加利西亚语、加泰罗尼亚语、冰岛语、托斯克语、阿尔巴尼亚语、林堡语、罗马尼亚语、达里语、南非荷兰语、马其顿语僧伽罗语、乌尔都语、马加希语、波斯尼亚语、亚美尼亚语、**拉特加利亚语、苏格兰盖尔语、中库尔德语、北库尔德语、南普什图语、梵语、敦达里语、马尔瓦里语、阿希拉尼语、巴盖利语、巴格里语、本德利语、布拉吉语、库马翁语、克什米尔语** |
| 汉藏语系 | 中文（简体中文、繁体中文、粤语）、缅甸语、**藏语、梅泰语** |
| 亚非语系 | 阿拉伯语（标准语、内志语、黎凡特语、埃及语、摩洛哥语、美索不达米亚语、塔伊兹-阿德尼语、突尼斯语、**海湾语、阿尔及利亚语、苏丹语、利比亚语**）、希伯来语、马耳他语、**阿姆哈拉语、提格里尼亚语、卡比尔语、索马里语、西中奥罗莫语、豪萨语** |
| 南岛语系 | 印度尼西亚语、马来语、他加禄语、宿务语、爪哇语、巽他语、米南加保语、巴厘岛语、班加语、邦阿西楠语、伊洛科语、瓦雷语（菲律宾）、**高原马达加斯加语、马达加斯加语、布吉语、毛利语、萨摩亚语、夏威夷语、斐济语** |
| 德拉威语 | 泰米尔语、泰卢固语、卡纳达语、马拉雅拉姆语 |
| 突厥语系 | 土耳其语、北阿塞拜疆语、北乌兹别克语、哈萨克语、巴什基尔语、鞑靼语、**克里米亚鞑靼语、吉尔吉斯语、土库曼语、维吾尔语** |
| 壮侗语系 | 泰语、老挝语、**掸语** |
| 乌拉尔语系 | 芬兰语、爱沙尼亚语、匈牙利语、**草原马里语** |
| 南亚语系 | 越南语、高棉语 |
| **尼日尔-刚果语系** | **约鲁巴语、埃维语、卢旺达语、林加拉语、北索托语、尼扬贾语、绍纳语、南索托语、茨瓦纳语、科萨语、祖鲁语、卢干达语、斯瓦蒂语、聪加语、通布卡语、文达语、乔奎语、卢巴-卡赛语、隆迪语、姆本杜语、基库尤语、刚果语、尼日利亚富拉语、沃洛夫语、丰语、卡比耶语、莫西语、阿坎语、特维语、班巴拉语、伊博语** |
| 其他 | 日语、韩语、格鲁吉亚语、巴斯克语、海地语、帕皮阿门托语、卡布维尔迪亚努语、托克皮辛语、斯瓦希里语、**中部艾马拉语、图卢语、那加语、尼日利亚皮钦语、毛里求斯克里奥尔语、桑戈语、阿亚库乔克丘亚语、喀尔喀蒙古语、西南丁卡语、努埃尔语、瓜拉尼语** |

## Citation

如果 Qwen3.5 对你有所帮助，欢迎引用以下文章：

```bibtex
@misc{qwen35blog,
    title = {Qwen3.5: Towards Native Multimodal Agents},
    url = {https://qwen.ai/blog?id=qwen3.5},
    author = {Qwen Team},
    month = {February},
    year = {2026}
}
```
