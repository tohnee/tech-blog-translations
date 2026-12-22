---
title: "Qwen3.5-Omni: Scaling Up, Toward Native Omni-Modal AGI"
date: 2026-03-30
source: https://qwen.ai/blog?id=qwen3.5-omni
crawled: 2026-12-22
author: QwenTeam
tags: ["Release"]
---

# Qwen3.5-Omni: Scaling Up, Toward Native Omni-Modal AGI

![Qwen3 Main Image](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen3.5-Omni/qwen3.5-omni-banner.png)

[QWEN CHAT](https://chat.qwen.ai)
[Hugging Face Offline Demo](https://huggingface.co/spaces/Qwen/Qwen3.5-Omni-Offline-Demo)
[Hugging Face Realtime Demo](https://huggingface.co/spaces/Qwen/Qwen3.5-Omni-Online-Demo)
[ModelScope Offline Demo](https://modelscope.cn/studios/Qwen/Qwen3.5-Omni-Offline-Demo)
[ModelScope Realtime Demo](https://modelscope.cn/studios/Qwen/Qwen3.5-Omni-Online-Demo)

**Qwen3.5-Omni** is Qwen’s latest generation of fully omnimodal LLM, supporting the understanding of text, images, audio, and audio-visual content. Both the Thinker and Talker in Qwen3.5-Omni adopt the Hybrid-Attention MoE. Qwen3.5-Omni series includes Instruct versions in three sizes: Plus, Flash, and Light, with support for 256k long-context input. The model can process more than 10 hours of audio input and over 400 seconds of 720P audio-visual input at 1 FPS. It is natively pretrained in an omnimodal manner on massive amounts of text, visual data, and more than 100 million hours of audio-visual data, demonstrating outstanding full-modality perception and generation capabilities. Compared with Qwen3-Omni, Qwen3.5-Omni offers significantly enhanced multilingual capabilities, supporting speech recognition in 113 languages/dialects and speech generation in 36 languages/dialects. It is currently available via the [Offline API](https://www.alibabacloud.com/help/en/model-studio/qwen-omni) and [Realtime API](https://www.alibabacloud.com/help/en/model-studio/realtime).

***Offline***

**Qwen3.5-Omni-Plus has achieved SOTA results on 215 audio and audio-visual understanding, reasoning, and interaction subtasks/benchmarks, covering 3 audio-visual benchmarks, 5 audio benchmarks, 8 ASR benchmarks, 156 language-specific S2TT tasks, and 43 language-specific ASR tasks.** In particular, **it surpasses Gemini-3.1 Pro across general audio understanding, reasoning, recognition, translation, and dialogue, while its overall audio-visual understanding reaches the level of Gemini-3.1 Pro.** **Meanwhile, its visual and text capabilities match those of Qwen3.5 models of the same size.** One of Qwen3.5-Omni-Plus’s standout features is its audio and audio-visual captioning capability, which can generate controllable, detailed, and structured captions, as well as screenplay-level fine-grained descriptions, including automatic segmentation, timestamp annotation, and detailed descriptions of characters and their relationship to audio. In addition, through native multimodal scaling, we observed the emergence of a new capability in omnimodal models: directly performing coding based on audio-visual instructions, which we call Audio-Visual Vibe Coding; all of the above features are available through the [Offline API](https://www.alibabacloud.com/help/en/model-studio/qwen-omni). We strongly encourage users to read the [Demo Section](#demo).

***Realtime***

Beyond its strong base capabilities, we further focused on enhancing the interactive abilities of Qwen3.5-Omni. First, we support **semantic interruption** by developing native turn-taking intent recognition based on Omni, which avoids interruptions caused by backchanneling and meaningless background noise; this capability is already natively supported in the API. Second, we **natively support WebSearch** and complex FunctionCall capabilities, enabling the model to autonomously decide whether to invoke WebSearch to respond to users’ real-time questions. Third, we **support end-to-end voice control** and dialogue, allowing the model to follow instructions like a human and freely control aspects such as speaking volume, speed, and emotion. Fourth, Qwen3.5-Omni **supports voice cloning**, allowing users to upload a voice to customize the AI Assistant’s voice; all of the above features are available through the [Realtime API](https://www.alibabacloud.com/help/en/model-studio/realtime). Users can also modify the system prompt to change the model’s behavior, such as its conversational style or identity. Fifth, to address speech instability in streaming voice interaction caused by differences in text and speech token encoding efficiency—such as omissions, misreadings, or unclear pronunciation of numbers—we propose **ARIA** (Adaptive Rate Interleave Alignment), a technique that dynamically aligns text and speech units. While preserving real-time performance, ARIA significantly improves the naturalness and robustness of speech synthesis. We strongly encourage users to read the [Demo Section](#demo) to experience the model’s latest capabilities.

## Performance

Audio-Visual

![image](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen3.5-Omni/table/va.png)

Below we present the comprehensive evaluation of our models against frontier models in a wide range of evaluation tasks, covering different tasks and modalities.

## Audio-Visual

<table><thead><tr><th></th><th>Gemini-3.1 Pro</th><th>Qwen3.5-Omni-Flash</th><th>Qwen3.5-Omni-Plus</th></tr></thead><tbody><tr><td colspan="4">Text Query QA</td></tr><tr><td>DailyOmni</td><td>82.7</td><td>81.8</td><td>84.6</td></tr><tr><td>WorldSense</td><td>65.5</td><td>57.9</td><td>62.8</td></tr><tr><td>AVUT</td><td>85.6</td><td>81.4</td><td>85.0</td></tr><tr><td>AV-SpeakerBench</td><td>75.1</td><td>65.2</td><td>71.3</td></tr><tr><td>VideoMME (with audio)</td><td>89.0</td><td>79.3</td><td>83.7</td></tr><tr><td colspan="4">Audio Query QA</td></tr><tr><td>QualcommInteractive</td><td>66.2</td><td>66.3</td><td>68.5</td></tr><tr><td colspan="4">Caption</td></tr><tr><td>Omni-Cloze</td><td>57.2</td><td>63.0</td><td>64.8</td></tr><tr><td colspan="4">Agent (tool use)</td></tr><tr><td>OmniGAIA</td><td>68.9</td><td>33.9</td><td>57.2</td></tr></tbody></table>

\* VideoMME (with audio): We evaluate our model with use\_audio\_in\_video=True.<br>
\* OmniGAIA：We evaluate our model without a thinking prompt and without <answer> formatting. All results are evaluated using deepseek-v3.2-thinking.<br>

## Audio

<table><thead><tr><th></th><th>Gemini-3.1-Pro</th><th>Qwen3.5-Omni-Flash</th><th>Qwen3.5-Omni-Plus</th></tr></thead><tbody><tr><td colspan="4">Audio Understanding</td></tr><tr><td>MMAU</td><td>81.1</td><td>80.4</td><td>82.2</td></tr><tr><td>MMAR</td><td>83.7</td><td>74.0</td><td>80.0</td></tr><tr><td>MMSU</td><td>81.3</td><td>72.2</td><td>82.8</td></tr><tr><td>RUL-MuchoMusic</td><td>59.6</td><td>60.5</td><td>72.4</td></tr><tr><td>SongFormBench-HarmonixSet<sub>(acc|hr.5f|hr3f)</sub></td><td>75.6 | 46.8 | 77.9</td><td>80.6 | 67.8 | 83.4</td><td>81.1 | 72.9 | 85.3</td></tr><tr><td>SongFormBench-CN<sub>(acc|hr.5f|hr3f)</sub></td><td>78.1 | 43.2 | 71.9</td><td>86.7 | 66.4 | 84.6</td><td>87.1 | 65.7 | 84.2</td></tr><tr><td colspan="4">Dialogue</td></tr><tr><td>VoiceBench</td><td>88.9</td><td>87.8</td><td>93.1</td></tr><tr><td>URO-Bench-Pro<sub>(U|R|O)</sub></td><td>69.1 | 84.0 | 99.2</td><td>64.1 | 83.8 | 98.7</td><td>66.3 | 86.3 | 99.8</td></tr><tr><td>SpeechRole</td><td>124.2</td><td>119.8</td><td>123.5</td></tr><tr><td>WildSpeech-Bench</td><td>76.3</td><td>72.2</td><td>75.4</td></tr><tr><td colspan="4">S2TT</td></tr><tr><td>Fleurs<sub>xx⇄zh (top59)</sub></td><td>29.5</td><td>26.9</td><td>30.2</td></tr><tr><td>Fleurs<sub>xx⇄en (top59)</sub></td><td>34.6</td><td>32.0</td><td>35.4</td></tr><tr><td>Fleurs<sub>xx⇄zh/en (top59)</sub></td><td>32.1</td><td>29.4</td><td>32.8</td></tr><tr><td colspan="4">ASR</td></tr><tr><td>Fleurs<sub>(top60)</sub></td><td>7.32</td><td>10.75</td><td>6.55</td></tr><tr><td>CV15<sub>(zh|yue|zh-tw)</sub></td><td>8.59 | 13.40 | 6.78</td><td>4.25 | 3.45 | 2.68</td><td>3.46 | 1.95 | 2.27</td></tr><tr><td>CV15<sub>(en)</sub></td><td>8.73</td><td>5.90</td><td>4.83</td></tr><tr><td>Librispeech<sub>(clean|other)</sub></td><td>3.36 | 4.41</td><td>1.30 | 2.43</td><td>1.11 | 2.23</td></tr><tr><td>Wenetspeech<sub>(net|meeting)</sub></td><td>11.53 | 14.21</td><td>4.41 | 5.51</td><td>4.30 | 5.84</td></tr><tr><td>Kespeech</td><td>23.67</td><td>4.47</td><td>3.46</td></tr><tr><td>MIR-1K<sub>(vocal-only)</sub></td><td>8.76</td><td>4.94</td><td>4.56</td></tr><tr><td>Opencpop</td><td>6.83</td><td>1.11</td><td>1.49</td></tr></tbody></table>

\* SongFormBench: We use a unified prompt defining an SRT-like output timestamp format and a closed vocabulary for evaluation. The vocabulary follows the 'SongForm-HX-8Class' specified in the official codebase.<br>
\* URO-Bench-Pro: We use the pro track of URO-Bench and denote the three evaluation dimensions as follows: U for Understanding, R for Reasoning, and O for Oral Conversation. We use GenStyle-en, GenStyle-zh, Multilingual tasks for oral dimension.<br>
\* ASR performance is evaluated using WER/CER, where lower values indicate better performance.<br>
\* Fleurs: The top59 languages are English, Chinese, Cantonese, Korean, Japanese, Vietnamese, Thai, Malay, German, Russian, Italian, French, Spanish, Portuguese, Dutch, Indonesian, Turkish, Arabic, Polish, Hindi, Urdu, Filipino, Persian, Czech, Greek, Swedish, Hebrew, Danish, Finnish, Norwegian, Icelandic, Bengali, Punjabi, Javanese, Marathi, Swahili, Ukrainian, Gujarati, Kannada, Azerbaijani, Malayalam, Cebuano, Kazakh, Romanian, Hungarian, Bulgarian, Belarusian, Catalan, Tamil, Croatian, Bosnian, Slovak, Galician, Kyrgyz, Macedonian, Slovenian, Latvian, Estonian, and Asturian; compared with the top60 list, Afrikaans is excluded because the Fleurs S2TT test set does not cover this language.<br>
\* MIR-1K: Transcription is converted into Simplified Chinese.<br>

## Visual

<table><thead><tr><th></th><th>Qwen3.5-Plus-NoThinking</th><th>Qwen3.5-Omni-Flash</th><th>Qwen3.5-Omni-Plus</th></tr></thead><tbody><tr><td colspan="4">STEM and Puzzle</td></tr><tr><td>MMMU</td><td>81.0</td><td>76.9</td><td>80.1</td></tr><tr><td>MMMU-Pro</td><td>73.8</td><td>68.2</td><td>73.9</td></tr><tr><td>MathVision</td><td>73.6</td><td>65.4</td><td>73.0</td></tr><tr><td>Mathvista (mini)</td><td>86.9</td><td>82.9</td><td>86.1</td></tr><tr><td>DynaMath</td><td>84.2</td><td>79.3</td><td>83.8</td></tr><tr><td>ZEROBench</td><td>6</td><td>1</td><td>5</td></tr><tr><td>ZEROBench_sub</td><td>31.1</td><td>26.0</td><td>34.4</td></tr><tr><td colspan="4">General VQA</td></tr><tr><td>RealWorldQA</td><td>79.1</td><td>77.5</td><td>84.1</td></tr><tr><td>MMStar</td><td>80.3</td><td>75.7</td><td>79.4</td></tr><tr><td>MMBench<sub>EN-DEV-v1.1</sub></td><td>93.8</td><td>88.8</td><td>92.8</td></tr><tr><td>SimpleVQA</td><td>66.1</td><td>54.4</td><td>65.3</td></tr><tr><td colspan="4">Text Recognition and Document Understanding</td></tr><tr><td>CharXiv (RQ)</td><td>74.2</td><td>64.4</td><td>72.5</td></tr><tr><td>CC-OCR</td><td>83.0</td><td>80.8</td><td>83.4</td></tr><tr><td>AI2D_TEST</td><td>92.1</td><td>89.0</td><td>91.2</td></tr><tr><td>MMLongBench-Doc</td><td>59.7</td><td>53.6</td><td>57.5</td></tr><tr><td>OCRBench</td><td>91.4</td><td>89.1</td><td>91.3</td></tr><tr><td colspan="4">Spatial Intelligence</td></tr><tr><td>ERQA</td><td>53.8</td><td>50.0</td><td>54.8</td></tr><tr><td>CountBench</td><td>95.1</td><td>88.2</td><td>95.1</td></tr><tr><td>RefCOCO(avg)</td><td>95.2</td><td>92.6</td><td>95.0</td></tr><tr><td>ODInW13</td><td>50.3</td><td>46.8</td><td>49.5</td></tr><tr><td>EmbSpatialBench</td><td>83.4</td><td>82.7</td><td>85.4</td></tr><tr><td colspan="4">Video Understanding</td></tr><tr><td>VideoMME<sub>(w/o sub.)</sub></td><td>81.0</td><td>77.0</td><td>81.9</td></tr><tr><td>MLVU<sub>(M-Avg)</sub></td><td>85.1</td><td>81.9</td><td>86.8</td></tr><tr><td>MVBench</td><td>76.7</td><td>70.8</td><td>79.0</td></tr><tr><td>LVBench</td><td>68.6</td><td>65.7</td><td>71.2</td></tr><tr><td>MMVU</td><td>67.1</td><td>62.7</td><td>67.5</td></tr><tr><td>MME-VideoOCR</td><td>74.2</td><td>70.5</td><td>77.0</td></tr><tr><td colspan="4">Medical VQA</td></tr><tr><td>SLAKE</td><td>82.8</td><td>73.1</td><td>84.7</td></tr><tr><td>PMC-VQA</td><td>62.4</td><td>58.7</td><td>62.7</td></tr><tr><td>MedXpertQA-MM</td><td>55.3</td><td>44.8</td><td>54.7</td></tr></tbody></table>

## Text

<table><thead><tr><th></th><th>Qwen3.5-Plus-NoThinking</th><th>Qwen3.5-Omni-Flash</th><th>Qwen3.5-Omni-Plus</th></tr></thead><tbody><tr><td colspan="4">Knowledge</td></tr><tr><td>MMLU-Pro</td><td>86.8</td><td>79.9</td><td>85.9</td></tr><tr><td>MMLU-Redux</td><td>94.3</td><td>90.0</td><td>94.2</td></tr><tr><td>SuperGPQA</td><td>67.4</td><td>54.9</td><td>66.4</td></tr><tr><td>C-Eval</td><td>92.3</td><td>86.0</td><td>92.0</td></tr><tr><td colspan="4">Instruction Following</td></tr><tr><td>IFEval</td><td>89.7</td><td>85.2</td><td>89.7</td></tr><tr><td>IFBench</td><td>51.1</td><td>38.4</td><td>52.6</td></tr><tr><td colspan="4">Long Context</td></tr><tr><td>AA-LCR</td><td>62.0</td><td>46.0</td><td>57.0</td></tr><tr><td>LongBench v2</td><td>60.2</td><td>46.4</td><td>59.6</td></tr><tr><td colspan="4">STEM</td></tr><tr><td>GPQA</td><td>85.9</td><td>76.4</td><td>83.9</td></tr><tr><td colspan="4">Reasoning</td></tr><tr><td>LiveCodeBench v6</td><td>67.1</td><td>56.6</td><td>65.6</td></tr><tr><td>HMMT Nov 25</td><td>86.2</td><td>59.0</td><td>84.4</td></tr><tr><td>IMOAnswerBench</td><td>68.3</td><td>51.5</td><td>65.5</td></tr><tr><td colspan="4">General Agent</td></tr><tr><td>BFCL-V4</td><td>66.1</td><td>55.3</td><td>63.3</td></tr><tr><td>TAU2Bench</td><td>82.7</td><td>78.0</td><td>81.0</td></tr></tbody></table>

\* Qwen3.5-Plus-NoThinking: we use Qwen3.5-Plus-NoThinking as the primary baseline, since all models here are evaluated in the same no-thinking setting.<br>
\* TAU2-Bench: we follow the official setup except for the airline domain, where all models are evaluated by applying the fixes proposed in the Claude Opus 4.5 system card.

## Speech-Generation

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

## Architecture

**Qwen3.5-Omni** continues to adopt the Thinker-Talker architecture. The Thinker receives visual and audio signals through the Vision Encoder and AuT, while audio-visual signals are interleaved and encoded with positional information using TMRoPE. The Thinker is responsible for processing omnimodal signals and outputting text, while the Talker receives multimodal inputs and text outputs from the Thinker to perform contextual speech generation. Speech representations are encoded with the RVQ method proposed in Qwen3-Omni, replacing the computationally heavy DiT operations. Thanks to the chunk-wise streaming input design and the streaming Talker design, the entire model supports realtime interaction. Unlike the dual-track Talker input in the previous generation Qwen3-Omni, the Talker adopts ARIA (Adaptive Rate Interleave Alignment) in its input organization to dynamically align text and speech units and then interleave them, thereby avoiding speech instability caused by differences in text and speech token encoding efficiency, such as omissions, misreadings, or unclear pronunciation of numbers.

![Qwen3 Main Image](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen3.5-Omni/model.jpg)

## Qwen3.5-Omni vs Qwen3-Omni

<table><thead><tr><th></th><th>Qwen3-Omni</th><th>Qwen3.5-Omni</th></tr></thead><tbody><tr><td>Backbone</td><td>MoE</td><td>Hybrid-MoE</td></tr><tr><td>Sequence Length</td><td>32k</td><td>256k<br/>Audio: 10 hours<br/>Audio-Visual (FPS=1): 400 seconds</td></tr><tr><td>Captioning Capability</td><td>Audio</td><td>Audio-Visual</td></tr><tr><td>Intelligent Semantic Interruption</td><td>Not Supported</td><td>Supported</td></tr><tr><td>WebSearch/Tool</td><td>Not Supported</td><td>Supported</td></tr><tr><td>Voice Control</td><td>Not Supported</td><td>Supported</td></tr><tr><td>Voice Clone</td><td>Not Supported</td><td>Supported</td></tr><tr><td>Talker</td><td>Dual-Track Autoregression</td><td>Interleave</td></tr><tr><td>Text-Audio Tokenizer Rate</td><td>Fixed (1:1)</td><td>ARIA (Adaptive Rate Interleaved Alignment)</td></tr><tr><td>Speech Recognition</td><td rowspan="2"><ul><li>11 Multilingual Languages: Chinese, English, German, French, Italian, Thai, Korean, Japanese, Russian, Spanish, and Portuguese</li><li>8 Chinese Dialects: Sichuanese, Shanghainese, Cantonese, Southern Min, Shaanxi dialect, Nanjing dialect, Tianjin dialect, and Beijing dialect</li></ul></td><td><ul><li>74 Multilingual Languages: Afrikaans, Arabic, Asturian, Azerbaijani, Basque, Belarusian, Bengali, Bosnian, Bulgarian, Cantonese, Catalan, Cebuano, Chinese, Croatian, Czech, Danish, Dutch, English, Esperanto, Estonian, Filipino, Finnish, French, Galician, Georgian, German, Greek, Hebrew, Hindi, Hungarian, Icelandic, Indonesian, Interlingua, Italian, Japanese, Javanese, Kannada, Kazakh, Korean, Kyrgyz, Lingala, Latvian, Lithuanian, Macedonian, Malay, Malayalam, Maltese, Maori, Marathi, Mongolian, Norwegian Bokmål, Norwegian Nynorsk, Oriya, Persian, Polish, Portuguese, Punjabi, Romanian, Russian, Serbian, Slovak, Slovenian, Spanish, Swahili, Swedish, Tajiki, Tamil, Telugu, Thai, Turkish, Ukrainian, Urdu, Uyghur, and Vietnamese</li><li>39 Chinese Dialects: Northeastern Mandarin, Guizhou dialect, Guangdong Cantonese, Henan dialect, Hong Kong Cantonese, Shanghainese, Shaanxi dialect, Tianjin dialect, Taiwanese Mandarin, Yunnan dialect, Anhui dialect, Fujian dialect, Gansu dialect, Guangdong Mandarin, Hubei dialect, Hunan dialect, Jiangxi dialect, Shandong dialect, Shanxi dialect, Sichuanese, Guangxi dialect, Hainan dialect, Chongqing dialect, Changsha dialect, Hangzhou dialect, Hefei dialect, Yinchuan dialect, Zhengzhou dialect, Shenyang dialect, Wenzhou dialect, Wuhan dialect, Kunming dialect, Taiyuan dialect, Nanchang dialect, Jinan dialect, Lanzhou dialect, Nanjing dialect, Hakka, and Southern Min</li></ul></td></tr><tr><td>Speech Synthesis</td><td><ul><li>29 Multilingual Languages: Chinese, English, German, Italian, Portuguese, Spanish, Japanese, Korean, French, Russian, Thai, Indonesian, Arabic, Vietnamese, Turkish, Finnish, Polish, Hindi, Dutch, Czech, Urdu, Tagalog, Swedish, Danish, Hebrew, Icelandic, Malay, Norwegian, and Persian</li><li>7 Chinese Dialects: Sichuanese, Beijing dialect, Tianjin dialect, Nanjing dialect, Shaanxi dialect, Cantonese, and Southern Min</li></ul></td></tr></tbody></table>

## Demo

### General Audio-Visual Understanding

With audio-visual input, Qwen3.5-Omni-Plus can follow instructions to generate accurate, fine-grained, structured, and timestamped captions for scenarios such as audio-video analysis, shot breakdown, and content moderation.

#### Documentary: Complex Scenes + Animals + Sound Effects Analysis - Video Studio

## Storyline

00:00.000 – 00:02.500<br>
The screen is black, then a deep, low-frequency whoosh swells as the camera drifts in from space toward Earth. The planet’s night-side hemisphere glitters with city lights while the sun crests over its limb, bathing the atmosphere in a brilliant blue halo. A faint orchestral pad begins to build beneath the whoosh.

00:02.500 – 00:36.800<br>
A rapid-fire montage of wildlife and natural scenes unfolds, each lasting roughly one second, accompanied by swelling cinematic strings, brass accents, and assorted animal sound effects that punctuate every cut:<br>
• High-altitude aerial of cloud-wreathed mountains; wind rush layered under the score.<br>
• Lush rainforest canopy shrouded in mist; distant bird calls echo.<br>
• Hummingbird hovers at orange blossoms; high-pitched wing buzz audible.<br>
• Flock of seagulls wheels across a clear sky; sharp cries pierce the music.<br>
• Underwater vortex of schooling fish; muffled aquatic whooshes.<br>
• Surfer rides a turquoise wave; splash and surf hiss.<br>
• Hammerhead shark cruises above sandy seabed; bubbling ambience.<br>
• Brown pelicans glide over muddy water; soft wing beats.<br>
• Hippopotamus surfaces, jaws agape; guttural snort.<br>
• Brown bear wades through a river; water splashes.<br>
• Bald eagle lands on a stump; talon scrape and caw.<br>
• Bison herd trots across snowy grassland; heavy hoof thuds.<br>
• Iguana flicks forked tongue; faint rustle.<br>
• Wildebeest thunder across rolling plains; pounding hooves.<br>
• Elephant calf splashes in a watering hole; trumpeting call.<br>
• Pronghorn antelope sprint through desert scrub; wind rush.<br>
• Cheetah cub pads forward; soft paw taps.<br>
• Red fox pounces into tall grass; muted thump.<br>
• Lioness yawns widely; resonant growl.<br>
• Polar bear roars amid snow; icy wind.<br>
• Tiger snarls; fierce roar reverberates.<br>
Throughout, the orchestra rises toward a triumphant climax.

00:36.800 – 00:41.000<br>
The view returns to Earth from orbit. White, all-caps text fades in over the globe: “LIFE IN THE ANIMAL KINGDOM.” The music resolves into a sustained chord, then gently subsides.

00:41.000 – 00:44.000<br>
Against the rotating Earth, the single word “Royalty” appears in white serif type at left, lingering briefly before dissolving. Ambient synth tones replace the earlier orchestral swell.

00:44.000 – 00:49.000<br>
Screen cuts to black. Large block letters spelling “LION” materialize; each glyph is filled with moving close-ups of lion fur, eyes, and muzzle. A crystalline chime rings out, followed by a deep bass note. As the letters fade, an extreme close-up of a male lion’s face fills the frame. Flies crawl near its nose while it blinks languidly. In the lower-right corner, small white text reads “Panthera leo.” Night insects chirp softly beneath a subdued musical bed.

00:49.000 – 01:04.000<br>
Narration begins in a calm, mid-range male voice with a neutral British accent: “Lions, majestic creatures known for their regal appearance and powerful presence, have long captivated our imagination.” Visuals alternate between the resting male lion on green grass—shaking its mane—and a lioness weaving through dense foliage. Gentle strings and light percussion underscore the narration; cicadas hum in the background.

01:04.000 – 01:24.000<br>
As the narrator explains lions’ adaptability to savannas, grasslands, woodlands, and semi-deserts, footage shows a lioness striding through tall grass at dusk beneath a pink-tinged sky, then a tight shot of another lioness panting lightly. Music grows more rhythmic; distant lion roars blend with the score.

01:24.000 – 01:40.000<br>
While the narrator notes lions’ distribution across sub-Saharan Africa and India’s Gir Forest, the image cuts to a CGI Earth rotating to center on Africa. Dozens of glowing red dots bloom across the continent, marking populations. Orchestral strings surge, then taper.

01:40.000 – 01:54.000<br>
Back on the ground, an extreme close-up captures a male lion’s amber eye blinking slowly. The narrator describes the species’ robust body, broad head, prominent male mane, and tawny coat. Cut to a male lion lying in dry grass, meticulously licking its forepaw; subtle licking sounds mix with soft ambient music.

01:54.000 – 02:11.000<br>
A lioness stands half-hidden in golden savanna grass, scanning the horizon where a distant herd grazes. The narrator remarks that the fur’s coloration provides effective camouflage. Wind rustles through the grass; the score remains gentle and observational.

02:11.000 – 02:32.000<br>
Golden-hour light bathes a male lion with a dark, full mane as he walks purposefully through mixed green and dry brush. The narrator explains that manes vary in color and size, signify maturity, and aid in attracting mates. Music introduces brighter melodic phrases; occasional bird calls are heard.

02:32.000 – 02:40.000<br>
On a reddish dirt track flanked by sparse vegetation, a majestic male lion strides toward camera while several small birds flutter around his paws. Warm sunset hues dominate the palette; the orchestral bed maintains a steady, dignified rhythm.

02:40.000 – 02:51.000<br>
A lioness leads a procession of at least eight playful cubs through lush grass dotted with trees. The narrator states that lions are social animals living in prides of related females and offspring. Cubs scamper, tumble, and glance curiously at the lens. Light, uplifting strings accompany the scene; faint cub mews are audible.

02:51.000 – 03:00.000<br>
Final tableau: two adult male lions recline side by side on sandy ground amid dry shrubs under a pale sky. One gazes ahead; the other rests its chin on its paws, occasionally blinking. The narrator has finished; only soft ambient music and distant insect chirps remain. The image holds, then gently fades to silence and black.

## Visible Text

00:37.000 – 00:40.000<br>
“LIFE IN THE ANIMAL KINGDOM”: white, clean sans-serif capitals; centered horizontally, slightly above mid-frame; superimposed over the orbital Earth; fades in and out smoothly.

00:41.000 – 00:43.000<br>
“Royalty”: white serif word; positioned left-center over the rotating Earth; static during its brief appearance, then fades.

00:44.000 – 00:48.000<br>
“LION”: very large bold sans-serif capitals filling most of the frame against black; each letter contains animated close-ups of lion facial features; no outline; appears via quick fade-in, holds, then dissolves.

00:52.000 – 00:56.000<br>
“Panthera leo”: small white sans-serif text; lower-right corner of an extreme close-up of a male lion’s face; fades in and out without movement.

(No additional textual elements appear outside these intervals.)

## Speakers and Transcript

Speaker profiles:<br>
Narrator – Adult male, neutral British English accent, warm baritone timbre, measured pacing, informative and documentary tone.

00:56.796 – 01:04.716<br>
Speaker: Narrator<br>
State: Calm, authoritative; medium volume over soft ambient music and insect ambience.<br>
Content: “Lions, majestic creatures known for their regal appearance and powerful presence, have long captivated our imagination.”

01:14.316 – 01:23.916<br>
Speaker: Narrator<br>
State: Steady, explanatory; slight emphasis on key terms; orchestral underscore rising gently.<br>
Content: “They are highly adaptable animals and can be found in a variety of habitats, ranging from savannas and grasslands to woodlands and semi-desert areas.”

01:31.724 – 01:38.444<br>
Speaker: Narrator<br>
State: Informative, neutral; music momentarily subdued to foreground speech.<br>
Content: “They are spread across Sub-Saharan Africa, and a small population lives in the Gir Forest of India.”

01:43.404 – 01:53.804<br>
Speaker: Narrator<br>
State: Descriptive, slightly emphatic on physical traits; strings swell behind voice.<br>
Content: “Lions are characterized by their distinctive appearance, including a robust body, a broad head with a prominent mane in males, and a sleek tawny coat.”

02:05.644 – 02:10.604<br>
Speaker: Narrator<br>
State: Matter-of-fact; softer musical bed, light wind noise underneath.<br>
Content: “The coloration of their fur serves as effective camouflage in their natural environment.”

02:18.508 – 02:24.188<br>
Speaker: Narrator<br>
State: Engaged, mildly enthusiastic; brighter musical motif begins.<br>
Content: “Male lions are easily recognized by their impressive manes, which vary in color and size.”

02:27.788 – 02:32.108<br>
Speaker: Narrator<br>
State: Continues seamlessly; slight crescendo in score.<br>
Content: “The mane is a sign of maturity and plays a role in attracting mates.”

02:42.764 – 02:50.444<br>
Speaker: Narrator<br>
State: Concluding, warm; uplifting strings accompany visuals of cubs.<br>
Content: “They are social animals and are often found in groups known as prides, typically consisting of related females and their offspring.”

(There are no other human speakers; all remaining audible elements are music, animal sounds, or environmental ambience.)

## Additional Notes on Audio Design

1. Music: Predominantly orchestral with cinematic scope—strings, brass, and percussion—modulating in intensity to match visual pacing. It begins with a dramatic swell during the montage, recedes to ambient textures under narration, and ends with a gentle, reflective cadence.
2. Sound Effects: Carefully synchronized animal calls (roars, chirps, splashes) punctuate corresponding visuals, enhancing realism without overpowering narration.
3. Mixing: Narration is consistently foregrounded; music ducks subtly whenever speech occurs, ensuring clarity. Environmental sounds are balanced to add depth yet remain secondary.

## Thematic and Cultural Context

The piece functions as a concise nature-documentary vignette introducing lions as emblematic “royalty” of the animal kingdom. By juxtaposing a global montage of diverse species with focused lion imagery and authoritative narration, it situates lions within broader ecological and cultural narratives of majesty, adaptation, and social structure. The use of orbital Earth shots and scientific nomenclature (“Panthera leo”) underscores a modern, educational intent, while the sweeping score evokes awe and reverence typical of contemporary wildlife filmmaking.
