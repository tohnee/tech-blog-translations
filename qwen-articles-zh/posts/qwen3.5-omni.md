---
title: "Qwen3.5-Omni：新一代大规模原生全模态大模型"
title_en: "Qwen3.5-Omni: Scaling Up, Toward Native Omni-Modal AGI"
date: 2026-03-30
source: https://qwen.ai/blog?id=qwen3.5-omni
crawled: 2026-12-22
zh_source: official（官方中文版，非翻译）
---

# Qwen3.5-Omni：新一代大规模原生全模态大模型

> 原文：[Qwen3.5-Omni: Scaling Up, Toward Native Omni-Modal AGI](https://qwen.ai/blog?id=qwen3.5-omni) · Qwen 通义千问

![Qwen3 Main Image](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen3.5-Omni/qwen3.5-omni-banner.png)

[QWEN CHAT](https://chat.qwen.ai)
[Hugging Face Offline Demo](https://huggingface.co/spaces/Qwen/Qwen3.5-Omni-Offline-Demo)
[Hugging Face Realtime Demo](https://huggingface.co/spaces/Qwen/Qwen3.5-Omni-Online-Demo)
[ModelScope Offline Demo](https://modelscope.cn/studios/Qwen/Qwen3.5-Omni-Offline-Demo)
[ModelScope Realtime Demo](https://modelscope.cn/studios/Qwen/Qwen3.5-Omni-Online-Demo)

**Qwen3.5-Omni** 是 Qwen 最新一代全模态大模型，支持文本、图片、音频、音视频理解。结构上，Qwen3.5-Omni 的 Thinker 与 Talker 均采用 Hybrid-Attention MoE 架构。Qwen3.5-Omni 系列包含 Plus、Flash、Light 三种尺寸的 Instruct 版本，支持 256k 长上下文，模型支持超过 10 小时的音频输入及超过 400 秒的 720P（1 FPS）音视频输入。模型在海量文本、视觉以及超过 1 亿小时的音视频数据上进行原生多模态预训练，该模型展现出卓越的全模态感知与生成能力。相比 Qwen3-Omni，Qwen3.5-Omni 多语言能力大大增强，能够支持 113 种语种和方言的语音识别和 36 种语种和方言的语音生成。目前可通过 [Offline API](https://help.aliyun.com/zh/model-studio/qwen-omni) 和 [Realtime API](https://help.aliyun.com/zh/model-studio/realtime) 进行体验。

***离线（Offline）***

**Qwen3.5-Omni-Plus 在音频/音视频的理解、推理和交互任务上共取得了 215 项子任务/Benchmark 的 SOTA 成绩，涵盖 3 个音视频 Benchmark、5 个音频 Benchmark、8 个 ASR Benchmark、156 个面向语种的 S2TT 任务和 43 个面向语种的 ASR 任务**。其中，**通用音频理解/推理/识别/翻译/对话全面超越 Gemini-3.1 Pro，音视频理解能力总体达到 Gemini-3.1 Pro 水平，同时视觉/文本能力达到同尺寸 Qwen3.5 模型效果**。Qwen3.5-Omni-Plus 的一个强大的 feature 是音视频 caption 能力，可以生成可控的、详细的、结构化的音视频 caption，并生成剧本级细粒度描述，包括自动切片、时间戳打标和人物与音频关系的详细介绍。除此以外，通过原生多模态 Scaling，我们观察到了全模态模型涌现出了可以根据音视频指令直接进行 coding 的能力，我们称之为 Audio-Visual Vibe Coding，以上功能可以在 [Offline API](https://help.aliyun.com/zh/model-studio/qwen-omni) 上进行体验。我们强烈地建议用户阅读 [Demo Section](#demo)。

***实时（Realtime）***

除了强大的基座能力，更进一步地，我们着重加强了 Qwen3.5-Omni 的交互能力。第一，我们支持了**语义打断**，基于 Omni 开发了自动识别 turn-taking 意图的能力，避免附和和无意义背景音打断，该能力在 API 中已原生支持；第二，我们**原生支持了 WebSearch** 和复杂 Function Call 的调用能力，模型可以自主判断是否需要拉起 WebSearch 来回应用户的即时问题；第三，我们**支持了端到端的语音控制**和对话，让模型可以像人一样遵循指令，对声音的大小、语速、情绪等进行自由控制；第四，Qwen3.5-Omni **支持音色克隆**，用户上传音色来定制 AI Assistant 音色，以上功能可以在 [Realtime API](https://help.aliyun.com/zh/model-studio/realtime) 上进行体验。用户也可以自行更改 system prompt，来改变口语化、身份等信息，从而改变模型的行为；第五，针对流式语音交互中由于文本与语音 Token 编码效率差异导致的语音不稳定性，如漏读、误读或数字发音模糊等问题，我们提出了 ARIA（自适应速率交错对齐，Adaptive Rate Interleave Alignment）技术，动态对齐文本与语音单元，在保证实时性的前提下，显著提升了语音合成的自然度与鲁棒性。我们强烈地建议用户阅读 [Demo Section](#demo) 体验模型的最新效果。

## 模型效果

Audio-Visual

![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.5-Omni/table/va.png)

下面我们在多种评估任务与模态下，对 Qwen3.5-Omni 与前沿模型进行全面对比评估。

## 音视频

<table><thead><tr><th></th><th>Gemini-3.1 Pro</th><th>Qwen3.5-Omni-Flash</th><th>Qwen3.5-Omni-Plus</th></tr></thead><tbody><tr><td colspan="4">Text Query QA</td></tr><tr><td>DailyOmni</td><td>82.7</td><td>81.8</td><td>84.6</td></tr><tr><td>WorldSense</td><td>65.5</td><td>57.9</td><td>62.8</td></tr><tr><td>AVUT</td><td>85.6</td><td>81.4</td><td>85.0</td></tr><tr><td>AV-SpeakerBench</td><td>75.1</td><td>65.2</td><td>71.3</td></tr><tr><td>VideoMME (with audio)</td><td>89.0</td><td>79.3</td><td>83.7</td></tr><tr><td colspan="4">Audio Query QA</td></tr><tr><td>QualcommInteractive</td><td>66.2</td><td>66.3</td><td>68.5</td></tr><tr><td colspan="4">Caption</td></tr><tr><td>Omni-Cloze</td><td>57.2</td><td>63.0</td><td>64.8</td></tr><tr><td colspan="4">Agent (tool use)</td></tr><tr><td>OmniGAIA</td><td>68.9</td><td>33.9</td><td>57.2</td></tr></tbody></table>

\* VideoMME (with audio): We evaluate our model with use\_audio\_in\_video=True.<br>
\* OmniGAIA：We evaluate our model without a thinking prompt and without <answer> formatting. All results are evaluated using deepseek-v3.2-thinking.<br>

## 音频

<table><thead><tr><th></th><th>Gemini-3.1-Pro</th><th>Qwen3.5-Omni-Flash</th><th>Qwen3.5-Omni-Plus</th></tr></thead><tbody><tr><td colspan="4">Audio Understanding</td></tr><tr><td>MMAU</td><td>81.1</td><td>80.4</td><td>82.2</td></tr><tr><td>MMAR</td><td>83.7</td><td>74.0</td><td>80.0</td></tr><tr><td>MMSU</td><td>81.3</td><td>72.2</td><td>82.8</td></tr><tr><td>RUL-MuchoMusic</td><td>59.6</td><td>60.5</td><td>72.4</td></tr><tr><td>SongFormBench-HarmonixSet<sub>(acc|hr.5f|hr3f)</sub></td><td>75.6 | 46.8 | 77.9</td><td>80.6 | 67.8 | 83.4</td><td>81.1 | 72.9 | 85.3</td></tr><tr><td>SongFormBench-CN<sub>(acc|hr.5f|hr3f)</sub></td><td>78.1 | 43.2 | 71.9</td><td>86.7 | 66.4 | 84.6</td><td>87.1 | 65.7 | 84.2</td></tr><tr><td colspan="4">Dialogue</td></tr><tr><td>VoiceBench</td><td>88.9</td><td>87.8</td><td>93.1</td></tr><tr><td>URO-Bench-Pro<sub>(U|R|O)</sub></td><td>69.1 | 84.0 | 99.2</td><td>64.1 | 83.8 | 98.7</td><td>66.3 | 86.3 | 99.8</td></tr><tr><td>SpeechRole</td><td>124.2</td><td>119.8</td><td>123.5</td></tr><tr><td>WildSpeech-Bench</td><td>76.3</td><td>72.2</td><td>75.4</td></tr><tr><td colspan="4">S2TT</td></tr><tr><td>Fleurs<sub>xx⇄zh (top59)</sub></td><td>29.5</td><td>26.9</td><td>30.2</td></tr><tr><td>Fleurs<sub>xx⇄en (top59)</sub></td><td>34.6</td><td>32.0</td><td>35.4</td></tr><tr><td>Fleurs<sub>xx⇄zh/en (top59)</sub></td><td>32.1</td><td>29.4</td><td>32.8</td></tr><tr><td colspan="4">ASR</td></tr><tr><td>Fleurs<sub>(top60)</sub></td><td>7.32</td><td>10.75</td><td>6.55</td></tr><tr><td>CV15<sub>(zh|yue|zh-tw)</sub></td><td>8.59 | 13.40 | 6.78</td><td>4.25 | 3.45 | 2.68</td><td>3.46 | 1.95 | 2.27</td></tr><tr><td>CV15<sub>(en)</sub></td><td>8.73</td><td>5.90</td><td>4.83</td></tr><tr><td>Librispeech<sub>(clean|other)</sub></td><td>3.36 | 4.41</td><td>1.30 | 2.43</td><td>1.11 | 2.23</td></tr><tr><td>Wenetspeech<sub>(net|meeting)</sub></td><td>11.53 | 14.21</td><td>4.41 | 5.51</td><td>4.30 | 5.84</td></tr><tr><td>Kespeech</td><td>23.67</td><td>4.47</td><td>3.46</td></tr><tr><td>MIR-1K<sub>(vocal-only)</sub></td><td>8.76</td><td>4.94</td><td>4.56</td></tr><tr><td>Opencpop</td><td>6.83</td><td>1.11</td><td>1.49</td></tr></tbody></table>

\* SongFormBench: We use a unified prompt defining an SRT-like output timestamp format and a closed vocabulary for evaluation. The vocabulary follows the 'SongForm-HX-8Class' specified in the official codebase.<br>
\* URO-Bench-Pro: We use the pro track of URO-Bench and denote the three evaluation dimensions as follows: U for Understanding, R for Reasoning, and O for Oral Conversation. We use GenStyle-en, GenStyle-zh, Multilingual tasks for oral dimension.<br>
\* ASR performance is evaluated using WER/CER, where lower values indicate better performance.<br>
\* Fleurs: The top59 languages are English, Chinese, Cantonese, Korean, Japanese, Vietnamese, Thai, Malay, German, Russian, Italian, French, Spanish, Portuguese, Dutch, Indonesian, Turkish, Arabic, Polish, Hindi, Urdu, Filipino, Persian, Czech, Greek, Swedish, Hebrew, Danish, Finnish, Norwegian, Icelandic, Bengali, Punjabi, Javanese, Marathi, Swahili, Ukrainian, Gujarati, Kannada, Azerbaijani, Malayalam, Cebuano, Romanian, Hungarian, Bulgarian, Belarusian, Catalan, Tamil, Croatian, Bosnian, Slovak, Galician, Kyrgyz, Macedonian, Slovenian, Latvian, Estonian, and Asturian; compared with the top60 list, Afrikaans is excluded because the Fleurs S2TT test set does not cover this language.<br>
\* MIR-1K: Transcription is converted into Simplified Chinese.<br>

## 视觉

<table><thead><tr><th></th><th>Qwen3.5-Plus-NoThinking</th><th>Qwen3.5-Omni-Flash</th><th>Qwen3.5-Omni-Plus</th></tr></thead><tbody><tr><td colspan="4">STEM and Puzzle</td></tr><tr><td>MMMU</td><td>81.0</td><td>76.9</td><td>80.1</td></tr><tr><td>MMMU-Pro</td><td>73.8</td><td>68.2</td><td>73.9</td></tr><tr><td>MathVision</td><td>73.6</td><td>65.4</td><td>73.0</td></tr><tr><td>Mathvista (mini)</td><td>86.9</td><td>82.9</td><td>86.1</td></tr><tr><td>DynaMath</td><td>84.2</td><td>79.3</td><td>83.8</td></tr><tr><td>ZEROBench</td><td>6</td><td>1</td><td>5</td></tr><tr><td>ZEROBench_sub</td><td>31.1</td><td>26.0</td><td>34.4</td></tr><tr><td colspan="4">General VQA</td></tr><tr><td>RealWorldQA</td><td>79.1</td><td>77.5</td><td>84.1</td></tr><tr><td>MMStar</td><td>80.3</td><td>75.7</td><td>79.4</td></tr><tr><td>MMBench<sub>EN-DEV-v1.1</sub></td><td>93.8</td><td>88.8</td><td>92.8</td></tr><tr><td>SimpleVQA</td><td>66.1</td><td>54.4</td><td>65.3</td></tr><tr><td colspan="4">Text Recognition and Document Understanding</td></tr><tr><td>CharXiv (RQ)</td><td>74.2</td><td>64.4</td><td>72.5</td></tr><tr><td>CC-OCR</td><td>83.0</td><td>80.8</td><td>83.4</td></tr><tr><td>AI2D_TEST</td><td>92.1</td><td>89.0</td><td>91.2</td></tr><tr><td>MMLongBench-Doc</td><td>59.7</td><td>53.6</td><td>57.5</td></tr><tr><td>OCRBench</td><td>91.4</td><td>89.1</td><td>91.3</td></tr><tr><td colspan="4">Spatial Intelligence</td></tr><tr><td>ERQA</td><td>53.8</td><td>50.0</td><td>54.8</td></tr><tr><td>CountBench</td><td>95.1</td><td>88.2</td><td>95.1</td></tr><tr><td>RefCOCO(avg)</td><td>95.2</td><td>92.6</td><td>95.0</td></tr><tr><td>ODInW13</td><td>50.3</td><td>46.8</td><td>49.5</td></tr><tr><td>EmbSpatialBench</td><td>83.4</td><td>82.7</td><td>85.4</td></tr><tr><td colspan="4">Video Understanding</td></tr><tr><td>VideoMME<sub>(w/o sub.)</sub></td><td>81.0</td><td>77.0</td><td>81.9</td></tr><tr><td>MLVU<sub>(M-Avg)</sub></td><td>85.1</td><td>81.9</td><td>86.8</td></tr><tr><td>MVBench</td><td>76.7</td><td>70.8</td><td>79.0</td></tr><tr><td>LVBench</td><td>68.6</td><td>65.7</td><td>71.2</td></tr><tr><td>MMVU</td><td>67.1</td><td>62.7</td><td>67.5</td></tr><tr><td>MME-VideoOCR</td><td>74.2</td><td>70.5</td><td>77.0</td></tr><tr><td colspan="4">Medical VQA</td></tr><tr><td>SLAKE</td><td>82.8</td><td>73.1</td><td>84.7</td></tr><tr><td>PMC-VQA</td><td>62.4</td><td>58.7</td><td>62.7</td></tr><tr><td>MedXpertQA-MM</td><td>55.3</td><td>44.8</td><td>54.7</td></tr></tbody></table>

## 文本

<table><thead><tr><th></th><th>Qwen3.5-Plus-NoThinking</th><th>Qwen3.5-Omni-Flash</th><th>Qwen3.5-Omni-Plus</th></tr></thead><tbody><tr><td colspan="4">Knowledge</td></tr><tr><td>MMLU-Pro</td><td>86.8</td><td>79.9</td><td>85.9</td></tr><tr><td>MMLU-Redux</td><td>94.3</td><td>90.0</td><td>94.2</td></tr><tr><td>SuperGPQA</td><td>67.4</td><td>54.9</td><td>66.4</td></tr><tr><td>C-Eval</td><td>92.3</td><td>86.0</td><td>92.0</td></tr><tr><td colspan="4">Instruction Following</td></tr><tr><td>IFEval</td><td>89.7</td><td>85.2</td><td>89.7</td></tr><tr><td>IFBench</td><td>51.1</td><td>38.4</td><td>52.6</td></tr><tr><td colspan="4">Long Context</td></tr><tr><td>AA-LCR</td><td>62.0</td><td>46.0</td><td>57.0</td></tr><tr><td>LongBench v2</td><td>60.2</td><td>46.4</td><td>59.6</td></tr><tr><td colspan="4">STEM</td></tr><tr><td>GPQA</td><td>85.9</td><td>76.4</td><td>83.9</td></tr><tr><td colspan="4">Reasoning</td></tr><tr><td>LiveCodeBench v6</td><td>67.1</td><td>56.6</td><td>65.6</td></tr><tr><td>HMMT Nov 25</td><td>86.2</td><td>59.0</td><td>84.4</td></tr><tr><td>IMOAnswerBench</td><td>68.3</td><td>51.5</td><td>65.5</td></tr><tr><td colspan="4">General Agent</td></tr><tr><td>BFCL-V4</td><td>66.1</td><td>55.3</td><td>63.3</td></tr><tr><td>TAU2Bench</td><td>82.7</td><td>78.0</td><td>81.0</td></tr></tbody></table>

\* Qwen3.5-Plus-NoThinking: we use Qwen3.5-Plus-NoThinking as the primary baseline, since all models here are evaluated in the same no-thinking setting.<br>
\* TAU2-Bench: we follow the official setup except for the airline domain, where all models are evaluated by applying the fixes proposed in the Claude Opus 4.5 system card.

## 语音生成

<table><thead><tr><th></th><th>ElevenLabs</th><th>Gemini-2.5 Pro</th><th>GPT-Audio</th><th>Minimax</th><th>Qwen3.5-Omni-Plus</th></tr></thead><tbody><tr><td colspan="6">Custom Voice Stability</td></tr><tr><td>Seed-zh</td><td>13.08</td><td>2.42</td><td>1.11</td><td>1.19</td><td>1.07</td></tr><tr><td>Seed-en</td><td>1.17</td><td>1.18</td><td>1.16</td><td>1.35</td><td>1.35</td></tr><tr><td>Seed-hard</td><td>27.70</td><td>11.57</td><td>8.19</td><td>8.62</td><td>6.24</td></tr><tr><td>Public-Multilingual-avg (20 lang)</td><td>12.62</td><td>2.72</td><td>2.65</td><td>2.16</td><td>2.06</td></tr><tr><td>Inhouse-Multilingual-avg (9 lang)</td><td>20.63</td><td>6.61</td><td>6.72</td><td>11.71</td><td>5.82</td></tr></tbody></table>

\* Stability is measured by Word Error Rate (WER, ↓).<br>
\* "Public-Multilingual-avg" refers to the average performance on the public TTS-Multilingual-Test-Set, covering 20 languages.<br>
\* "Inhouse-Multilingual-avg" refers to the average performance on an internal multilingual test set built upon Fleurs, covering 9 languages.<br>
\* The performance is tested with the following APIs: ElevenLabs-Multilingual-V2 (9YHcvj6GT2YYXdXww), Gemini-2.5 Pro-Preview-TTS (Achernar), GPT-Audio-2025-08-28 (Alloy) and Minimax-Speech-2.8-HD (English\_expressive\_narrator) in March 2026.<br>

<table><thead><tr><th></th><th>ElevenLabs</th><th>Minimax</th><th>Ground-Truth</th><th>Qwen3.5-Omni-Plus</th></tr></thead><tbody><tr><td colspan="6">Voice Clone Stability</td></tr><tr><td>Public-Multilingual-avg (20 lang)</td><td>10.29</td><td>2.52</td><td>-</td><td>1.87</td></tr><tr><td>Inhouse-Multilingual-avg (9 lang)</td><td>-</td><td>-</td><td>9.68</td><td>7.04</td></tr><tr><td colspan="6">Voice Clone Similarity</td></tr><tr><td>Public-Multilingual-avg (20 lang)</td><td>0.65</td><td>0.76</td><td>-</td><td>0.79</td></tr><tr><td>Inhouse-Multilingual-avg (9 lang)</td><td>-</td><td>-</td><td>-</td><td>0.80</td></tr></tbody></table>

\* Stability is measured by Word Error Rate (WER, ↓) and similarity is measured by Cosine Similarity (SIM, ↑).<br>
\* "Public-Multilingual-avg" refers to the average performance on the public TTS-Multilingual-Test-Set, covering 20 languages.<br>
\* "Inhouse-Multilingual-avg" refers to the average performance on an internal multilingual test set built upon Fleurs, covering 9 languages.<br>
\* Empty cells (-) indicate scores not yet available or not applicable.<br>

## 模型架构

**Qwen3.5-Omni** 延续采用 Thinker-Talker 架构，Thinker 通过 Vision Encoder 和 AuT 接受视觉和音频信号输入，音视频信号通过 interleave 交织并搭配 TMRoPE 编码位置信息。Thinker 负责处理全模态信号并输出文本，Talker 负责接收来自 Thinker 的多模态输入以及文本输出，进行 contextual 语音生成，语音表征通过 Qwen3-Omni 提出的 RVQ 编码来替代繁重的 DiT 运算。由于 chunk-wise 的流式输入设计和流式 Talker 设计，整个模型可以进行 realtime interaction。不同于上一代 Qwen3-Omni 的双轨 Talker 输入，Talker 在输入的组织方式上采用了 ARIA（自适应速率交错对齐，Adaptive Rate Interleave Alignment）来动态对齐文本与语音单元，然后进行交错排布，以避免由于文本与语音 Token 编码效率差异导致的语音不稳定性，如漏读、误读或数字发音模糊等问题。

![Qwen3 Main Image](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen3.5-Omni/model.jpg)

## Qwen3.5-Omni vs Qwen3-Omni

<table><thead><tr><th></th><th>Qwen3-Omni</th><th>Qwen3.5-Omni</th></tr></thead><tbody><tr><td>主干框架</td><td>MoE</td><td>Hybrid-MoE</td></tr><tr><td>支持序列</td><td>32k</td><td>256k<br/>音频：10个小时<br/>音视频 (FPS=1)：400秒</td></tr><tr><td>Caption能力</td><td>音频</td><td>音视频</td></tr><tr><td>智能语义打断</td><td>无</td><td>支持</td></tr><tr><td>WebSearch/Tool</td><td>无</td><td>原生API支持</td></tr><tr><td>语音控制</td><td>无</td><td>支持</td></tr><tr><td>音色克隆</td><td>无</td><td>支持</td></tr><tr><td>Talker</td><td>双轨自回归</td><td>Interleave</td></tr><tr><td>Text-Audio Tokenizer Rate</td><td>Fixed (1:1)</td><td>ARIA (Adaptive Rate Interleaved Alignment)</td></tr><tr><td>语音识别</td><td rowspan="2"><ul><li>11种多语言：中文、英语、德语、法语、意大利语、泰语、韩语、日语、俄语、西班牙语、葡萄牙语</li><li>8种方言：四川话、上海话、粤语、闽南语、陕西话、南京话、天津话、北京话</li></ul></td><td><ul><li>74种多语言：南非语、阿拉伯语、阿斯图里亚斯语、阿塞拜疆语、巴斯克语、白俄罗斯语、孟加拉语、波斯尼亚语、保加利亚语、粤语、加泰罗尼亚语、宿务语、中文、克罗地亚语、捷克语、丹麦语、荷兰语、英语、世界语、爱沙尼亚语、菲律宾语、芬兰语、法语、加利西亚语、格鲁吉亚语、德语、希腊语、希伯来语、印地语、匈牙利语、冰岛语、印尼语、国际语、意大利语、日语、爪哇语、卡纳达语、哈萨克语、韩语、柯尔克孜语、林加拉语、拉脱维亚语、立陶宛语、马其顿语、马来语、马拉雅拉姆语、马耳他语、毛利语、马拉地语、蒙古语、挪威语（博克马尔）、新挪威语、奥里亚语、波斯语、波兰语、葡萄牙语、旁遮普语、罗马尼亚语、俄语、塞尔维亚语、斯洛伐克语、斯洛文尼亚语、西班牙语、斯瓦希里语、瑞典语、塔吉克语、泰米尔语、泰卢固语、泰语、土耳其语、乌克兰语、乌尔都语、维吾尔语、越南语</li><li>39种方言：东北话、贵州话、广东粤语、河南话、香港粤语、上海话、陕西话、天津话、台湾话、云南话、安徽话、福建话、甘肃话、广东普通话、湖北话、湖南话、江西话、山东话、山西话、四川话、广西话、海南话、重庆话、长沙话、杭州话、合肥话、银川话、郑州话、沈阳话、温州话、武汉话、昆明话、太原话、南昌话、济南话、兰州话、南京话、客家话、闽南语</li></ul></td></tr><tr><td>语音合成</td><td><ul><li>29种多语言：中文、英语、德语、意大利语、葡萄牙语、西班牙语、日语、韩语、法语、俄语、泰语、印度尼西亚语、阿拉伯语、越南语、土耳其语、芬兰语、波兰语、印地语、荷兰语、捷克语、乌尔都语、他加禄语、瑞典语、丹麦语、希伯来语、冰岛语、马来语、挪威语、波斯语</li><li>7种方言：四川话、北京话、天津话、南京话、陕西话、粤语、闽南语</li></ul></td></tr></tbody></table>

## Demo

### 通用音视频理解

输入音视频（Audio-Visual Input），Qwen3.5-Omni-Plus 能够遵循指令生成细粒度、结构化、带时间戳的准确 Caption，以供用户进行音视频分析、分镜、审核等场景。

#### 纪录片: 复杂场景 + 饮食 + 音效分析-Video Studio

## 剧情大纲 (Storyline)

**00:00.000 – 00:05.000**<br>
一轮低垂的太阳悬在高楼林立的城市天际线之后，整体色调偏黯淡的棕褐与橙黄，雾霾将建筑边缘都柔化成模糊的剪影。一位使用标准普通话、语调平静的男性旁白开场说道：“中国人吃早饭的习惯始于两千多年前的汉代……”与此同时，轻柔飘渺的合成器铺底与若有若无的古筝拨弦共同建立起一种沉静、回望历史的气氛。镜头随后从天际线平缓滑向热闹的步行街，街边旗幡轻轻摆动，早餐摊前蒸汽升腾。

**00:05.000 – 00:14.000**<br>
近景特写对准层层叠起的金属蒸笼，洁白蒸汽不断涌出。一块黄色招牌上用红字写着“麻辣牛肉系列 / 清炖牛牛牛 / 牛蹄筋 燕窝肉 / 豆豉脆脆骨”。镜头切到一只手将深色、辛香的汤汁舀入面碗，再撒上葱花。几张矮桌旁围满食客，一位穿灰色衬衫的白发老人吃得很香，筷子与瓷碗碰撞发出清脆声响。旁白说明，一日三餐的制度既维系了日常生活，也支持了劳动与生产。

**00:14.000 – 00:20.000**<br>
微距镜头停留在油亮发红的大闸蟹外壳上，随后转向带壳扇贝：蒜蓉和红绿辣椒铺在贝肉之上，在黑色铁板上滋滋作响。低音弦乐微微抬升，强化了食物丰盛饱满的视觉感受。

**00:20.000 – 00:35.000**<br>
一位穿粉色上衣的女子把一份砂锅菜舀给身旁穿黄色衣服的小男孩；俯拍镜头中，一家人围桌共享红烧肉和青菜。极近距离特写捕捉到筷子夹起一块泛着亮光的食物，以及一滴琥珀色汁液在慢动作中坠落。旁白感叹，同样的一日三餐，在中国却演变出不同的生活节奏，也塑造出不同的人生感受。

**00:35.000 – 00:41.000**<br>
场景切换到黎明时分的宽阔江面。一艘白色游船划开一道V字形水痕，钢桁架桥和远方城市轮廓在雾气中若隐若现。白色公交车、蓝色出租车从桥上驶过。旁白指出，现代都市人对早餐的首要要求，就是简单快捷。

**00:41.000 – 01:10.000**<br>
天津街头小吃的制作过程展开。一位穿黄色袖套围裙的师傅在巨大的圆形铁板上摊开绿豆面糊，打上一颗鸡蛋，撒上芝麻，刷上深色酱料，再夹入一片金黄酥脆的炸馃篦儿。滋啦作响的面糊、刮板摩擦铁板的声音，以及短促爆裂的油点声占据了主要声场。随后，一位穿灰色外套的女士和一位穿蓝色Polo衫的年轻男子分别咬下做好的煎饼果子，脸上带着满足的笑意。旁白赞美它“外柔内脆，咸香兼备”，而且只需两分钟便能享用。

**01:10.000 – 01:25.000**<br>
浓雾笼罩着一条宽阔的褐色江面，几艘货船缓缓漂行，一只白色缆车从江面上方滑过。镜头进入一条被雨水打湿的街道，发光的红色招牌“秦云老太婆摊摊面”格外醒目。店内，一位穿蓝白格子衬衫的中年男子——秦云——用洪亮的川渝口音高声报号：“三十二号、四十号、四十七号，二两麻辣小面。”旁白介绍，他已经苦心经营十八年，专注打磨重庆小面的味道。

**01:25.000 – 01:45.000**<br>
顾客们挤坐在蓝色塑料凳上。一位穿黄色围裙的女摊主把面条放入漏勺，下到滚水里汆烫，再转入盛满红油的面碗。一个食客点单：“老板，来碗小面，撒点海椒，多点花椒，加个蛋哦”，立刻得到一句爽快的“要得要得”。吸溜面条声、碗筷碰撞声与热闹的人声构成鲜活的早餐现场。旁白解释，一碗香气扑鼻的小面下肚，重庆人才算真正醒来。

**01:45.000 – 02:05.000**<br>
细节镜头展示碱水如何被揉进面团，面筋网络逐渐形成，面条也因此获得弹性。蒸汽一度扑上镜头，厨师又往汤中加入青菜。旁白以平稳语气解释“碱水”的作用，说明它如何改变面条的口感与质地。

**02:05.000 – 02:14.000**<br>
航拍镜头掠过横跨长江的巨大钢桥，随后扫过雾中的城市景观。镜头最终停在一条安静的江南水巷，白墙黛瓦沿河而立。一只手挑出一块蓝色木质菜单牌，上面写着“昆山卤鸭 15.00”。

**02:14.000 – 02:35.000**<br>
来到苏州，细白面条从翻滚的大锅中捞起，放入一只蓝边面碗，碗中盛着清亮汤头和葱花，再铺上焖肉和青菜。不同年龄的食客安静地享用这碗清鲜淡雅的面。旁白赞美苏州面的精髓在于汤色清而不腻，并特别提到夏季时令的大肉面。

**02:35.000 – 02:50.000**<br>
一艘编号为“537”的货船驶过悬索桥下方。紧接着，镜头切到立于青山上的武汉地标黄鹤楼。繁忙的厨房中，厨师们将金黄色圆饼投入热油，又在大铁板上摊开蛋液和肉馅，做成酥脆的三鲜豆皮，并切成整齐方块。

**02:50.000 – 03:15.000**<br>
重点转向热干面：煮好的碱面与芝麻酱、葱花和红油快速翻拌。厨师手腕发力，动作有力而流畅，让每一根面条都均匀裹上酱汁。一位年长男子、一位年轻男子和一个小孩都吃得津津有味，脸上露出满足神情。旁白强调，要把芝麻酱调到恰到好处，并让它完美附着在面上，需要足够的耐心和腕力。

**03:15.000 – 03:35.000**<br>
镜头回到重庆，秦云与一位老年女性坐在蓝色桌边，一边吃面一边交谈。一位戴眼镜、穿棕色外套的年轻女学徒在一旁观察，随后为食客端上热气腾腾的面碗。旁白指出，除了经营自己的面摊，秦云还是一位师傅，已经带出了两百多名学生。

**03:35.000 – 03:55.000**<br>
近景特写展示八角、花椒和冰糖被称量后倒入翻滚着的红油大锅。女学徒评价道：“这碗面呢，麻辣味憨憨不够。”这句话引出秦云认真的回应：做面必须用心，也必须真正理解佐料。音乐此时温暖地抬升并趋于收束，蒸汽不断上升，影片在对手艺与匠心的强调中结束。

---

## 画面文本 (Visible Text)

**00:04.000 – 00:06.000**<br>
“麻辣牛肉系列”<br>
（黄色竖向招牌上的红色文字，位于画面左上方）

“清炖牛牛牛”<br>
（同一招牌第二行红色文字）

“牛蹄筋 燕窝肉”<br>
（同一招牌第三行红色文字）

“豆豉脆脆骨”<br>
（同一招牌底部红色文字）

**00:09.000 – 00:10.000**<br>
“锅巴菜 面茶 鲜豆浆”<br>
（黄色长横幅上的红色文字，位于食肆柜台上方）

**01:14.000 – 01:16.000**<br>
“秦云老太婆摊摊面”<br>
（红色发光招牌上的白色文字，位于面摊入口上方）

**02:13.000 – 02:14.000**<br>
“香糟鱼块面 16.00”<br>
（蓝色木质菜单牌上的白色文字与数字，竖排）

“红油焖肉面 9.00”<br>
（相邻蓝色菜单牌上的白色文字与数字）

“昆山卤鸭 15.00”<br>
（被手触碰的蓝色菜单牌上的白色文字与数字）

“枫镇大肉面 15.00”<br>
（相邻蓝色菜单牌上的白色文字与数字）

**02:35.000 – 02:36.000**<br>
“537”<br>
（驶过货船白色船身上的黑色大号数字）

---

## 人声与对白脚本 (Speakers and Transcript)

**人物简介：**<br>
旁白男声 – 成年男性，标准普通话，语调平静，纪录片式旁白风格，中低音稳定。<br>
秦云 – 中年男性，川渝口音，声音鲜活，略带沙哑，带有摊主式的穿透力。<br>
女学徒 – 年轻女性，四川口音，发音清楚，语气认真，音高偏中高。<br>
男顾客 – 成年男性顾客，四川口音，语气自然随意，态度友好。

**00:00.588 – 00:13.228**<br>
说话人：旁白男声<br>
状态：平静，信息性，语速从容<br>
内容：“中国人吃早饭的习惯始于两千多年前的汉代，此后华夏大部分地区都实行早、午、晚三餐制，利于生活，也利于生产。”

**00:15.468 – 00:27.148**<br>
说话人：旁白男声<br>
状态：思考性，讲解式<br>
内容：“尽管一日三餐几乎成为人类共同的饮食制度，同样的饭食在中国却变换出不同的生活节奏，塑造出各异的人生感受。”

**00:36.940 – 00:39.820**<br>
说话人：旁白男声<br>
状态：陈述事实<br>
内容：“现代城市人早餐的首要需求就是简单快捷。”

**00:41.020 – 00:43.500**<br>
说话人：旁白男声<br>
状态：轻松，肯定<br>
内容：“天津人最懂得这一点。”

**00:45.100 – 00:52.460**<br>
说话人：旁白男声<br>
状态：描述性，温和<br>
内容：“绿豆面展开一个美妙的圆形，薄匀不破，鸡蛋保证营养。”

**00:58.476 – 01:02.396**<br>
说话人：旁白男声<br>
状态：略带兴奋，赞赏<br>
内容：“果篦儿，馄饨皮油炸而成，金黄酥脆。”

**01:04.476 – 01:10.956**<br>
说话人：旁白男声<br>
状态：轻快<br>
内容：“煎饼果子外柔内脆，咸香兼备，享受它只需要两分钟。”

**01:14.316 – 01:16.876**<br>
说话人：旁白男声<br>
状态：强调<br>
内容：“中国早餐，味道至关重要。”

**01:18.556 – 01:22.156**<br>
说话人：旁白男声<br>
状态：赞赏<br>
内容：“苦心经营十八年，秦云深知其中奥秘。”

**01:22.156 – 01:26.076**<br>
说话人：秦云<br>
状态：高声，报号，节奏利落<br>
内容：“三十二号、四十号、四十七号，二两麻辣小面。”

**01:27.676 – 01:34.876**<br>
说话人：秦云<br>
状态：聊天式，带几分自豪<br>
内容：“重庆人天天吃小面，越吃越想吃，好多时候早上啊好像不吃小面呢，都觉得好像我们今儿一天呢都不舒服。”

**01:35.516 – 01:39.276**<br>
说话人：男顾客<br>
状态：随意点单<br>
内容：“老板，来碗小面，撒点海椒，多点花椒，加个蛋哦。”

**01:39.436 – 01:39.996**<br>
说话人：秦云<br>
状态：爽快回应<br>
内容：“要得要得。”

**01:40.876 – 01:45.196**<br>
说话人：旁白男声<br>
状态：生动，总结性<br>
内容：“一碗香气扑鼻的小面下肚，重庆人才真正醒来。”

**01:47.948 – 02:01.548**<br>
说话人：旁白男声<br>
状态：讲解性，带说明意味<br>
内容：“碱是和面的关键，它能使面中的谷胶蛋白结成致密的网络，锁紧淀粉颗粒，面汤不致浑浊，还能让面条在嘴里产生令人愉悦的弹性。”

**02:07.372 – 02:11.212**<br>
说话人：旁白男声<br>
状态：信息性<br>
内容：“长江流域各大码头都有碱水面的地盘。”

**02:13.452 – 02:24.012**<br>
说话人：旁白男声<br>
状态：描述性<br>
内容：“苏州面，味道来自于汤，清而不腻。细面是苏式面的精髓，装碗不脱水，不泼汤。”

**02:26.380 – 02:33.900**<br>
说话人：旁白男声<br>
状态：欣赏，生动描述<br>
内容：“夏季的大肉面，浇头是一块白嫩肥美的焖肉，白糟粒粒，面汤鲜滑。”

**02:37.996 – 02:46.476**<br>
说话人：旁白男声<br>
状态：说明性<br>
内容：“武汉人把吃早饭叫过早，口味偏好咸鲜，面窝、三鲜豆皮都是广受推崇的早点。”

**02:50.988 – 03:04.348**<br>
说话人：旁白男声<br>
状态：讲解性，较为细致<br>
内容：“而碱面做的热干面才最代表这个城市的气质，水煮、拌麻油、晾干，芝麻酱必须调制的稠而不泄，这样才能均匀全面地附着在面上。”

**03:06.892 – 03:11.692**<br>
说话人：旁白男声<br>
状态：认真，强调技艺<br>
内容：“要达到这个效果，需要付出足够的腕力和持久的耐心。”

**03:18.988 – 03:24.908**<br>
说话人：旁白男声<br>
状态：尊重，信息性<br>
内容：“除了当老板，重庆的秦云还收徒弟，他的学生已经超过两百人。”

**03:38.252 – 03:39.852**<br>
说话人：女学徒<br>
状态：温和地提出评价<br>
内容：“这碗面呢，麻辣味憨憨不够。”

**03:41.692 – 03:54.412**<br>
说话人：秦云<br>
状态：认真，带有师傅式指导口吻<br>
内容：“做面呢，更多的用心去做，你如果不用心去做，都是那个佐料摆在上面，随意的拿着瓢瓢或者说那个打，肯定不得行，包括你对佐料的了解度啊，肯定不够。”

---

## 视听风格补充说明

1. **背景音乐：**<br>
   全片使用持续而克制的音乐铺陈，以合成器氛围音、轻柔古筝式拨弦和间歇性的弦乐起伏为主。食物制作蒙太奇时音量略微抬升，进入对白与摊主交流时则主动退居背景。
2. **突出环境音：**

   - 蒸笼与蒸汽喷出的嘶嘶声（00:05–00:08）
   - 铁板上面糊摊开、鸡蛋打入时的滋啦声（00:41–00:55）
   - 馃篦儿与面窝下油锅时的沸腾炸响（00:55–01:03；02:37–02:45）
   - 沸水翻滚、漏勺与锅边碰撞的金属声（01:27–01:45；02:15–02:20）
   - 用餐段落中持续可闻的吸面声与瓷碗轻碰声（尤其在01:30–01:45与03:05–03:15）
3. **环境氛围：**<br>
   城市场景与食肆内部始终铺着一层自然的市井底噪：行人低语、摊贩招呼、餐馆喧闹与街道回响。这些声音保持鲜活但不过分压过旁白，使影片具备真实、热闹而不杂乱的纪录片气质。

---

## 主题概述

本片是一部篇幅精炼的美食纪录短片，以“中国早餐”为主题，赞美各地极具代表性的地方早饭文化。影片通过细腻的微距食物摄影和跨地域的城市切换，对比了天津煎饼果子的迅捷便利、重庆小面的辛辣灵魂、苏州苏式面的清雅讲究，以及武汉热干面与三鲜豆皮的厚重咸鲜。叙事主线强调，早餐不仅是果腹的一餐，更折射出地方生活方式、历史传统与城市性格。秦云这一人物则承担了“手艺传承者”的角色，将地方味道从师傅传给徒弟。结尾反复强调的“用心去做”，进一步把食物上升为一种文化表达：它关乎耐心、关乎经验，也关乎一个地方最具体而真实的身份认同。
