---
title: "Qwen3.8-Omni-Flash: Omni Senses. Agentic Delivery."
date: 2026-09-18
source: https://qwen.ai/blog?id=qwen3.8-omni-flash
crawled: 2026-12-22
author: QwenTeam
tags: ["Release"]
---

# Qwen3.8-Omni-Flash: Omni Senses. Agentic Delivery.

![Qwen3.8-Omni-Flash: Omni Senses. Agentic Delivery.](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.8-Omni-Flash/banner-latest.en.png)

[QWEN STUDIO](https://chat.qwen.ai)
[QWEN-LIVE HARNESS](https://github.com/QwenLM/Qwen-Live-Harness)
[QWEN-MM-PLUGINS](https://github.com/QwenLM/Qwen-MM-Plugins)
[QWEN3.8-OMNI-FLASH API](https://www.alibabacloud.com/help/en/model-studio/qwen-omni)
[QWEN3.8-OMNI-FLASH-REALTIME API](https://www.alibabacloud.com/help/en/model-studio/realtime)

## Introduction

Today, we are launching **[Qwen3.8-Omni-Flash](https://www.alibabacloud.com/help/en/model-studio/qwen-omni)**, our next-generation native omnimodal model. Its core objective is to strengthen agent capabilities in real-world productivity scenarios, advancing omnimodal models from “understanding omnimodal content” to “planning tasks, calling tools, and completing creative work.” Building on general agentic capabilities in coding, text-based knowledge work, and GUI operation, Qwen3.8-Omni-Flash further extends agentic applications centered on audio and video, delivering strong results across workflows such as video editing, music video creation, film production and commentary, audio-visual summarization, and real-time conversations.

![Qwen3.8-Omni-Flash and its applications in production](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.8-Omni-Flash/production-overview-v2.png#center)

Figure 1. Qwen3.8-Omni-Flash and its applications in production.

- **Qwen3.8-Omni-Flash** — now available on the [Qianwen AI Platform](https://www.qianwenai.com/):
  - Text, image, audio, and video inputs with a **1M-token context window**.

Qwen3.8-Omni-Flash supports a 1M-token context window while maintaining text performance comparable to a text-only model of the same size and delivering significant improvements in omnimodal capabilities. Across 29 evaluations1, its average score improves by more than 25% over Qwen3.5-Omni-Plus; the API price per hour of audio input decreases by more than 98%, and the price per hour of audio-visual input decreases by more than 93%2. For audio-visual agents, coding, and long-horizon tasks, the model improves by 36.5 points on WildClawBench-MM and 22.3 points on AgenticVBench, while scoring a strong 69.6 on UniClawBench. Its core capabilities also improve significantly in long-form audio and audio-visual understanding, audio-visual reasoning, audio-visual captioning, and multi-speaker recognition. For example, it gains 8.3 points on LongAudioSpan and 9.6 points on OmniVideoBench; its OmniCap-IF CSR and ISR improve by 8.5 and 14.1 points, respectively; and its AliMeeting DER and cpWER decrease from 88.11 / 89.61 to 3.35 / 17.18. By scaling data, context, and agentic environments, Qwen3.8-Omni-Flash achieves **audio-visual performance close to Gemini 3.8 Flash and overall audio performance that exceeds Gemini 3.8 Flash**. These advances also mean that audio and video are evolving from perceptual inputs into core media through which agents understand their environment, reason, and execute tasks.

1. The scope includes audio reasoning benchmarks: AliMeeting-test, AISHELL-4, MagicData-RAMC, MLC-SLM (en), WenetSpeech (Net | Meeting), FLEURS-60 ASR, FLEURS-60 S2TT, SpotSoundBench, MMAU, MMAR, MMSU, MuchoMusic-RUL, HumMusQA, MusTBench, Audio-MultiChallenge, WildSpeech, and VoiceBench; audio-visual reasoning benchmarks: DailyOmni, WorldSense, AVUT, JointAVBench, OmniCloze, OmniCap-IF, QIVD, OmniVideoBench, and StreamingBench; and audio-visual agent benchmarks: WildClawBench-MM, UniClawBench, and OmniGAIA.<br>
2. Pricing methodology: hourly audio or audio-visual input prices are estimated as 30 times the input cost of two minutes of source material; audio-visual input uses 720p at 1 fps. Gemini 3.8 Flash uses media\_resolution=high, Seed 2.0 Lite uses max\_frame\_tokens=384, and all other API parameters use their default values. Text input and output prices are in CNY per 1M tokens; Gemini and Muse prices are converted from USD at an exchange rate of 1 USD = 6.7191 CNY.

![Qwen3.8-Omni-Flash pricing and representative benchmark comparison](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.8-Omni-Flash/performance-overview-v3.en.png)

Audio and video are important media for bringing agents into real-world productivity scenarios, but they also introduce a new set of system-level challenges. Long-form audio and video are costly to store, transmit, and process across multiple rounds of inference; existing agent harness frameworks lack native support for these modalities; and workflows that connect omnimodal understanding with end-to-end task execution are still at an early stage. Addressing these challenges requires models, harness tools, and runtime environments to evolve together.

To address these challenges, we use Qwen3.8-Omni-Flash to explore how to connect source understanding, task planning, tool execution, and result delivery into a complete pipeline. It supports end-to-end, long-horizon workflows such as video editing, translation, film commentary, and content creation, advancing Omni from audio-visual understanding toward autonomous action and task completion.

To this end, we have further expanded Qwen-MM-Plugins with on-demand perception, tool use, and workflow execution for long-form audio and video. We have also open-sourced Qwen-Live Harness as a native runtime for continuous, real-time omnimodal interaction. Together, they address long-horizon workflows and real-time interaction while continuing to expand the capabilities of omnimodal agents alongside the model.

[PLUGIN
Qwen-MM-Plugins
The gateway to audio-visual productivity—connecting multimodal understanding, content creation, and agent harnesses.
Get started →](#IbE99)[HARNESS
Qwen-Live Harness
The gateway to real-time interaction—connecting audio-visual conversations, task delegation, memory, and context management.
Get started →](#iTpXF)

## Long-Form Audio-Visual Understanding

Qwen3.8-Omni-Flash brings a major upgrade to long-form audio-visual understanding—from controllable descriptions and agentic evidence gathering, to understanding meetings and advancing follow-up tasks, and finally to producing video-centered deep research reports. It does not merely process longer content, but finds relevant evidence more precisely, reasons more deeply, and acts more efficiently.

### Controllable Audio-Visual Captioning

There is no single answer to how a video should be described. Content creation prioritizes narrative, footage retrieval focuses on specific segments, and asset management depends on structure. Different applications need different video descriptions. In Qwen3.8-Omni-Flash, we have upgraded video captioning from answering "what the model saw" to understanding "what the user wants to know." Users can freely specify the subject, time range, level of detail, and output format. For the same video, the model can provide an overview, locate key segments, or **analyze character actions, camera shots, lighting, and sound in depth, producing structured results as needed**. You define what to look at, how closely to look, and how to present it.

[Video](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.8-Omni-Flash/demo-06-audio-video-caption.en.mp4)

### Agentic Long-Form Audio-Visual Understanding

For videos lasting several hours, conventional approaches require the model to process the entire recording from beginning to end, even when the answer appears in only a few minutes of footage. The native Qwen3.8-Omni-Flash agent starts from the question, **independently decides what to watch and listen to, and locates key information through multiple rounds of coarse-to-fine evidence gathering**. Without processing every frame, it can focus limited compute and token budgets on the relevant segments, enabling more efficient long-form video understanding. On OmniVideoBench, Agentic Understanding **improves accuracy from 63.4 to 67.8** while reducing token consumption from 145,736 to 79,117, **a reduction of approximately 45.7%**. The table below compares the accuracy and token consumption of Static Understanding and Agentic Understanding on OmniVideoBench:

Note: Agentic mode preserves context across turns.

|  | Static Understanding | Agentic Understanding |
| --- | --- | --- |
| Accuracy (↑) | 63.4 | 67.8 |
| Tokens per query (↓) | 145,736 | 79,117 |

[Video](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.8-Omni-Flash/demo-01-long-video-qa.en.mp4?v=20260917-1116)

### Long Meetings: From Minutes to Action

Multi-participant meetings are among the most complex audio-visual understanding scenarios: speakers take turns and overlap, while identities, references, and discussion topics continuously change. Qwen3.8-Omni-Flash **jointly recognizes speakers across audio and video** and natively supports **up to one hour** of audio-visual input. It can **perform speaker segmentation, content transcription, and identity alignment end to end**. Given a complete meeting video and a request, the model can map participant relationships, generate meeting minutes, identify action items, and analyze project risks, using visual information to resolve references and entity ambiguity in the audio. Combined with agents and tool use, it can also send emails, organize tasks, and even begin coding in response to meeting requirements—moving from understanding a meeting to acting on it.

[Video](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.8-Omni-Flash/demo-07-long-meeting.en.mp4)

### Conducting Deep Research with Audio and Video

When users watch a video with a specific question in mind, the answer often extends beyond the video itself. Qwen3.8-Omni-Flash combines the user’s needs with the video content to identify questions worth deeper investigation, organize the key material, and search multimodal sources across the web—including images, videos, and documents. It then produces a video-centered, richly illustrated research report that helps users understand the content and solve practical problems. For example, when a user encounters color fringing around a Photoshop hair cutout, the model can break down the tutorial steps, study the principles behind Multiply and Screen blend modes, compare alternative edge-repair techniques, and explain which approach best fits the user’s situation.

[Embedded content](https://docs.qwenlm.ai/resources/qwen3.8-omni-flash/omnidr-demo-0813-0600.51939eff.html)

## Audio-Visual Production and Editing

Qwen3.8-Omni-Flash is taking audio-visual agents into a new stage: **from understanding sounds and images to independently planning, calling tools, and delivering finished videos**, bringing omnimodal intelligence into professional audio-visual content production workflows.

### Music2MV

For music video (MV) creation, Qwen3.8-Omni-Flash can understand the structure, rhythm, mood, vocals, and instrumental changes of a user-provided song in fine detail, informing the design of characters, scenes, and shots. It can also output line-level lyrics with timestamps to align singing, subtitles, and visuals. Combined with creative tools such as Qwen-MM-Plugins, the model supports the complete workflow from music understanding and creative planning to final quality review, demonstrating strong audio-visual understanding, reasoning, and creation capabilities.

Workflow

[Video](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.8-Omni-Flash/demo-03-music2mv.en.mp4)

### Short Drama Translation

Traditional video translation often requires repeatedly switching between transcription, translation, dubbing, and editing platforms. This complicates API calls and workflow coordination and makes it difficult to maintain consistency across character voices, dialogue duration, and visual pacing. With an agent built on Qwen3.8-Omni-Flash, users can describe their needs in a single sentence to perform speaker-aware dialogue recognition, conversational translation, character voice cloning and dubbing, audio remixing, and final quality review. These otherwise fragmented localization steps become a complete workflow, enabling automated delivery of short dramas for international audiences.

Workflow

[Video](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.8-Omni-Flash/demo-02-video-translation.en.mp4)

### Long-Form Film Commentary

Producing commentary videos for full-length films of two or three hours often requires repeatedly watching the film and reconstructing its plot, followed by shot selection, scriptwriting, voiceover, music, and editing. This is a complex and time-consuming process. With an agent built on Qwen3.8-Omni-Flash, users need only provide a film and describe their creative requirements in one sentence to perform long-form video understanding, key-plot extraction, commentary planning, voiceover and music production, editing, rendering, and final quality review. The agent can also intelligently interleave original dialogue with commentary, automatically adjusting speech rate and volume so that narration, original audio, background music, and visuals flow naturally together, creating a more authentic, immersive, and cinematic commentary video.

Workflow

[Video](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.8-Omni-Flash/demo-04-long-video-editing.en.mp4)

## From Using Models to Optimizing Models

Real-world multimodal applications are often complex and cost-sensitive, requiring models to balance quality, latency, compute, and deployment costs.

Customizing smaller models for specific scenarios is therefore an important path to deploying applications at scale. Yet traditional workflows involve data construction, problem diagnosis, multiple rounds of training, and evaluation, making them time-consuming and heavily dependent on human expertise. This time, we extend Qwen3.8-Omni-Flash into model development itself, exploring a new approach in which large models drive research and development while smaller models serve business needs.

We gave Qwen3.8-Omni-Flash a task: **improve Qwen2.5-Omni-3B's Sichuan dialect speech recognition within 12 hours and deliver a usable model**. It independently selected the WenetSpeech-Chuan evaluation set, fixed the evaluation criteria, and established a baseline. It then listened directly to audio samples, diagnosed problems using the recognition results, and constructed targeted training data. Across four consecutive rounds of experiments, the agent created 3,413 training examples, adjusted its approach based on evaluation feedback, retained effective improvements, and rolled back unsuccessful attempts. **Qwen2.5-Omni-3B's character error rate on the same evaluation set ultimately fell from 25.79% to 15.30%, a relative reduction of approximately 40.7%**.

This experiment demonstrates another possibility for model evolution: general-purpose multimodal models understand data, plan experiments, and drive iteration, while smaller models acquire specialized capabilities for specific applications. Agents can go beyond using models to help solve practical business problems.

[Video](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.8-Omni-Flash/demo-05-model-optimization.en.mp4)

## Audio-Visual Information Compression

Audio and video carry rich information, but their linear, unstructured form makes retrieval and reuse difficult. Qwen3.8-Omni-Flash understands content across sound, visuals, and timelines, using an agentic workflow to extract information, reorganize its structure, and verify results. **It transforms the core knowledge and practical experience in long videos into denser information assets that are easier to consume and reuse**.

### Video2Note

To turn video knowledge into structured resources, we have open-sourced Video2Note in Qwen-MM-Plugins. Drawing on Qwen3.8-Omni-Flash's joint understanding of speech, visuals, and procedures, it automatically organizes knowledge, breaks down key steps, selects representative frames, and generates PDF notes with corresponding text and images. Automated review and iterative correction further condense hours of video into clear, readable documents that are easy to revisit.

Workflow

[Video](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.8-Omni-Flash/demo-09-video2note.en.mp4)

### Omni Skill Creator

Videos record not only "how to do something," but also the practical expertise accumulated by specialists. With this in mind, we introduce Omni Skill Creator as a new open-source capability in Qwen-MM-Plugins. It can extract standard operating procedures (SOPs) from demonstrations to perform reusable automated work, or learn tool usage, decision criteria, and key insights from expert instruction. A single demonstration becomes an agent skill that has been verified and evaluated, enabling reusable, shareable skills built from omnimodal content.

[Video](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.8-Omni-Flash/demo-08-omni-skill.en.mp4)

## Real-Time Audio-Visual Interaction

Qwen3.8-Omni-Flash is designed for deep understanding and creation with complete audio-visual content. For continuous, low-latency interaction, we further introduce **Qwen3.8-Omni-Flash-Realtime**. It perceives and responds while receiving live audio-visual streams, and uses real-time context to call tools and execute tasks, taking omnimodal capabilities from “understanding a piece of content” to “participating in an interaction.”

### Real-Time Speaking Practice

Spoken language has no standard input. Accents, vowel and consonant substitutions, and tonal deviations can cause word-for-word transcription to diverge from the intended meaning. Qwen3.8-Omni-Flash-Realtime jointly models pronunciation and semantics, understands nonstandard expressions affected by accents, aligns them with the correct words, and generates standard-pronunciation demonstrations in real time. Across multiple practice turns, the model updates its judgment with new audio, correcting errors that affect understanding while preserving natural rhythm, tone, and emotion.

[Video](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.8-Omni-Flash/demo-10-speaking-practice.en.mp4)

### Omnimodal Spatial Audio Perception

In real-world spaces, sound provides another coordinate axis beyond vision. Qwen3.8-Omni-Flash-Realtime combines spatial sound with visual information to continuously determine the direction and distance of sound sources while perceiving obstacles, navigable areas, and changes in the scene, making it the first omnimodal model capable of locating targets by sound.

For instructions such as “come over here” or “go see what is making that sound,” the model can isolate voices and target sounds from environmental noise, ground their meaning in the surrounding space, and call tools to perform localization, search, path planning, and navigation—from hearing a target to reaching it.

[Video](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.8-Omni-Flash/demo-13-robot-navigation.en.mp4?v=20260916-1830)

### External Knowledge for Audio-Visual Interaction

Real-time interaction requires not only low latency, but also the ability to load knowledge and behavior dynamically for each application. Qwen3.8-Omni-Flash-Realtime supports injecting identity settings, expression styles, business knowledge, and interaction rules through Skills, while tool use extends these capabilities into task execution.

In scenarios such as customer service, the model can load brand language and service procedures in real time, understand the user's speech, visuals, and context, generate responses that follow business requirements, and execute actions. The same real-time model can therefore take on different knowledge, roles, and ways of acting.

[Video](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.8-Omni-Flash/demo-11-custom-interaction-restaurant.en.mp4)

## Benchmark Results

### Omni

<table><thead><tr><th></th><th>Qwen3.8-Omni-Flash</th><th>Qwen3.5-Omni-Plus</th><th>Gemini 3.8<br/>Flash</th><th>Seed 2.0 Lite</th><th>Muse Spark 1.2</th></tr></thead><tbody><tr><td colspan="6">Agentic Omni Intelligence</td></tr><tr><td><div>WildClawBench-MM</div><div>Multimodal tool use</div></td><td><strong>71.0</strong></td><td>34.5</td><td>58.9</td><td>41.9</td><td>--</td></tr><tr><td><div>UniClawBench</div><div>Multimodal tool use</div></td><td><strong>69.6</strong></td><td>67.1</td><td>69.0</td><td>61.2</td><td>--</td></tr><tr><td><div>AgenticVBench</div><div>Multimodal tool use</div></td><td>36.8</td><td>14.5</td><td><strong>45.0</strong></td><td>10.0</td><td>--</td></tr><tr><td><div>OmniGAIA</div><div>Web Search</div></td><td>74.0</td><td>57.2</td><td><strong>78.6</strong></td><td>64.4</td><td>--</td></tr><tr><td colspan="6">General Audio-Visual Capabilities</td></tr><tr><td><div>DailyOmni</div><div>Audio-Visual Understanding</div></td><td><strong>85.1</strong></td><td><strong>85.1</strong></td><td>84.0</td><td>81.4</td><td>79.6</td></tr><tr><td><div>WorldSense</div><div>Audio-Visual Understanding</div></td><td>68.5</td><td>63.9</td><td><strong>69.6</strong></td><td>67.3</td><td>65.0</td></tr><tr><td><div>AVUT</div><div>Audio-Visual Understanding</div></td><td>86.6</td><td>85.9</td><td><strong>88.0</strong></td><td>81.5</td><td>82.4</td></tr><tr><td><div>JoinAVBench</div><div>Audio-Visual Understanding</div></td><td><strong>75.9</strong></td><td>74.1</td><td>70.4</td><td>70.6</td><td>71.8</td></tr><tr><td><div>OmniVideoBench</div><div>Audio-Visual Reasoning</div></td><td>63.4</td><td>53.8</td><td><strong>65.2</strong></td><td>58.5</td><td>62.2</td></tr><tr><td><div>Video-MME-v2</div><div>Audio-Visual Reasoning</div></td><td>65.0</td><td>47.9</td><td><strong>71.0</strong></td><td>64.9</td><td>--</td></tr><tr><td><div>LVOmniBench</div><div>Long Video Reasoning</div></td><td>63.3</td><td>53.2</td><td><strong>70.7</strong></td><td>--</td><td>--</td></tr><tr><td><div>OmniCloze</div><div>Audio-Visual Caption</div></td><td>63.2</td><td>64.2</td><td>60.9</td><td>56.3</td><td><strong>65.3</strong></td></tr><tr><td><div>OmniCap-IF</div><div>Audio-Visual Caption</div></td><td><div><div><div>CSR</div><div>80.6</div></div><div><div>ISR</div><div>28.2</div></div></div></td><td><div><div><div>CSR</div><div>72.1</div></div><div><div>ISR</div><div>14.1</div></div></div></td><td><div><div><div>CSR</div><div><strong>81.9</strong></div></div><div><div>ISR</div><div><strong>28.3</strong></div></div></div></td><td><div><div><div>CSR</div><div>74.6</div></div><div><div>ISR</div><div>18.1</div></div></div></td><td><div><div><div>CSR</div><div>77.9</div></div><div><div>ISR</div><div>26.8</div></div></div></td></tr><tr><td><div>QIVD</div><div>Audio-Visual Interaction</div></td><td><strong>69.6</strong></td><td>65.6</td><td>69.1</td><td>62.0</td><td>62.0</td></tr><tr><td><div>StreamingBench</div><div>Audio-Visual Interaction</div></td><td><strong>80.8</strong></td><td>57.1</td><td>79.9</td><td>77.2</td><td>77.8</td></tr><tr><td colspan="6">General Audio Capabilities</td></tr><tr><td><div>AliMeeting Test</div><div>Multi-Speaker ASR (DER | cpWER, ↓)</div></td><td><strong>3.4</strong> | <strong>17.2</strong></td><td>88.1 | 89.6</td><td>72.6 | 53.1</td><td>75.1 | 76.1</td><td>93.7 | 92.7</td></tr><tr><td><div>AISHELL-4</div><div>Multi-Speaker ASR (DER | cpWER, ↓)</div></td><td><strong>2.8</strong> | <strong>11.2</strong></td><td>100.0 | 100.0</td><td>66.4 | 56.9</td><td>64.8 | 64.2</td><td>91.3 | 86.0</td></tr><tr><td><div>MagicData-RAMC</div><div>Multi-Speaker ASR (DER | cpWER, ↓)</div></td><td><strong>5.7</strong> | <strong>14.1</strong></td><td>98.4 | 97.1</td><td>67.9 | 33.8</td><td>43.4 | 35.1</td><td>82.1 | 75.3</td></tr><tr><td><div>MLC-SLM (en)</div><div>Multi-Speaker ASR (DER | cpWER, ↓)</div></td><td><strong>4.0</strong> | <strong>14.2</strong></td><td>68.6 | 63.9</td><td>60.8 | 26.6</td><td>40.4 | 45.5</td><td>74.3 | 52.9</td></tr><tr><td><div>WenetSpeech (Net)</div><div>ASR (WER, ↓)</div></td><td>4.8</td><td><strong>3.7</strong></td><td>14.2</td><td>4.3</td><td>68.2</td></tr><tr><td><div>WenetSpeech (Meeting)</div><div>ASR (WER, ↓)</div></td><td><strong>4.6</strong></td><td>4.8</td><td>16.7</td><td>4.7</td><td>42.6</td></tr><tr><td><div>FLEURS-ASR</div><div>Multilingual ASR (WER, ↓)</div></td><td>9.3</td><td><strong>7.2</strong></td><td>7.9</td><td>32.1</td><td>23.6</td></tr><tr><td><div>FLEURS-S2TT</div><div>Multilingual S2TT (BLEU)</div></td><td>31.8</td><td>32.2</td><td><strong>33.0</strong></td><td>24.8</td><td>28.8</td></tr><tr><td><div>SpotSoundBench</div><div>Audio Grounding</div></td><td><strong>67.2</strong></td><td>64.2</td><td>39.7</td><td>59.6</td><td>16.9</td></tr><tr><td><div>MMAU</div><div>Audio Understanding</div></td><td>81.8</td><td><strong>81.9</strong></td><td>76.9</td><td>77.2</td><td>63.5</td></tr><tr><td><div>MMAR</div><div>Audio Understanding</div></td><td><strong>79.8</strong></td><td><strong>79.8</strong></td><td>78.5</td><td>77.7</td><td>67.3</td></tr><tr><td><div>MMSU</div><div>Audio Understanding</div></td><td>82.1</td><td>83.0</td><td><strong>83.3</strong></td><td>80.2</td><td>59.9</td></tr><tr><td><div>LongAudioSpan</div><div>Long Audio Reasoning</div></td><td><div><div><div>Accuracy</div><div><strong>82.7</strong></div></div><div><div>Rubric</div><div><strong>71.8</strong></div></div><div><div>Chain</div><div>48.2</div></div></div></td><td><div><div><div>Accuracy</div><div>74.4</div></div><div><div>Rubric</div><div>49.8</div></div><div><div>Chain</div><div>45.1</div></div></div></td><td><div><div><div>Accuracy</div><div>79.3</div></div><div><div>Rubric</div><div>65.5</div></div><div><div>Chain</div><div><strong>64.6</strong></div></div></div></td><td>--</td><td>--</td></tr><tr><td><div>MuchoMusic-RUL</div><div>Music Understanding</div></td><td><strong>72.6</strong></td><td>71.6</td><td>53.7</td><td>61.7</td><td>40.1</td></tr><tr><td><div>HumMusQA</div><div>Music Understanding</div></td><td><strong>75.8</strong></td><td>75.5</td><td>71.2</td><td>66.0</td><td>63.3</td></tr><tr><td><div>MusTBench</div><div>Music Understanding</div></td><td><strong>50.6</strong></td><td>49.1</td><td>40.3</td><td>44.0</td><td>29.4</td></tr><tr><td><div>Audio MultiChallenge</div><div>Audio Interaction</div></td><td>71.5</td><td>57.6</td><td><strong>71.9</strong></td><td>63.4</td><td>57.9</td></tr><tr><td><div>WildSpeech</div><div>Audio Interaction</div></td><td>74.3</td><td>75.7</td><td><strong>76.4</strong></td><td>74.5</td><td>73.4</td></tr><tr><td><div>VoiceBench</div><div>Audio Interaction</div></td><td>91.6</td><td><strong>92.9</strong></td><td>92.3</td><td>84.1</td><td>79.8</td></tr></tbody></table>

1. Evaluation harnesses for Agentic Omni Intelligence: WildClawBench-MM and AgenticVBench use Claude Code, UniClawBench uses OpenClaw, and OmniGAIA uses no harness. For WildClawBench-MM, we evaluate only the multimodal tasks in WildClawBench that involve images, video, or audio.<br>
2. FLEURS: ASR and S2TT evaluation results both cover the following 60 languages: Chinese (Mandarin), English, Cantonese, Arabic, German, French, Spanish, Portuguese, Indonesian, Italian, Korean, Russian, Thai, Vietnamese, Japanese, Turkish, Hindi, Malay, Dutch, Urdu, Norwegian, Swedish, Danish, Hebrew, Finnish, Polish, Icelandic, Czech, Filipino, Persian, Greek, Afrikaans, Asturian, Belarusian, Bulgarian, Bengali, Bosnian, Catalan, Cebuano, Estonian, Galician, Gujarati, Croatian, Hungarian, Javanese, Kazakh, Kannada, Kyrgyz, Latvian, Macedonian, Malayalam, Marathi, Punjabi, Romanian, Slovak, Slovenian, Swahili, Tajik, Azerbaijani, and Ukrainian.<br>
3. Empty cells (--): scores are not yet available or are not applicable.

### Agentic Omni Understanding

Key information in long audio and video recordings is often scattered across different segments, while complex questions require multiple steps of reasoning across sound and images. Agentic Omni Understanding enables the model to start from the question, plan its approach, call tools, and progressively locate and verify evidence. By focusing computation on relevant content, it improves the accuracy and efficiency of long-form audio-visual understanding. To evaluate this capability, we compare Qwen3.8-Omni-Flash and Gemini 3.8 Flash on OmniVideoBench, Video-MME-v2, and LVOmniBench under two settings: **Static**, where the model directly interprets the input, and an agent mode using **[Qwen Code](https://github.com/qwenLM/qwen-code)**. This comparison shows how introducing agent workflows affects each model’s performance.

|  | Qwen3.8-Omni-Flash (Static) | Qwen3.8-Omni-Flash (Qwen Code) | Gemini 3.8 Flash (Static) | Gemini 3.8 Flash (Qwen Code) |
| --- | --- | --- | --- | --- |
| OmniVideoBench  Audio-Visual Reasoning | 63.4 | 67.8 | 65.2 | **70.1** |
| Video-MME-v2  Audio-Visual Reasoning | 65.0 | 71.3 | 71.0 | **72.7** |
| LVOmniBench  Long Video Reasoning | 63.3 | **73.6** | 70.7 | 70.7 |

### Text

<table><thead><tr><th></th><th>Qwen3.8-Omni-Flash</th><th>Qwen3.8-<br/>Flash</th><th>Qwen3.8-<br/>27B</th><th>Qwen3.7-<br/>Plus</th><th>DeepSeek-V4-Flash-0731</th><th>Claude-Opus-4.6 (Max)</th></tr></thead><tbody><tr><td colspan="7">Coding and Agent</td></tr><tr><td><div>DeepSWE 1.1</div><div>Long-horizon software engineering</div></td><td>57.8</td><td><strong>58.7</strong></td><td>42.2</td><td>16.5</td><td>54.4</td><td>--</td></tr><tr><td><div>SWE-bench Pro</div><div>Long-horizon software engineering</div></td><td><strong>63.3</strong></td><td>62.5</td><td>61.7</td><td>55.8</td><td>56.0</td><td>53.4</td></tr><tr><td><div>SWE-bench Multilingual</div><div>Multilingual software engineering</div></td><td>80.5</td><td><strong>81.0</strong></td><td>73.8</td><td>75.8</td><td>--</td><td>77.5</td></tr><tr><td><div>NL2Repo-Bench</div><div>Repo-level code generation</div></td><td>48.9</td><td>48.1</td><td>42.3</td><td>41.1</td><td><strong>54.2</strong></td><td>47.6</td></tr><tr><td><div>CoWorkBench</div><div>Long-horizon office work</div></td><td><strong>75.3</strong></td><td>73.9</td><td>70.7</td><td>65.1</td><td>45.1</td><td>68.2</td></tr><tr><td colspan="7">General Text Capabilities</td></tr><tr><td><div>IFBench</div><div>Instruction following</div></td><td><strong>81.5</strong></td><td>81.3</td><td>79.5</td><td>79.1</td><td>79.2</td><td>62.5</td></tr><tr><td><div>GPQA Diamond</div><div>Scientific reasoning</div></td><td>91.0</td><td><strong>91.7</strong></td><td>89.2</td><td>90.3</td><td>90.8</td><td>91.3</td></tr><tr><td><div>HLE</div><div>Multidisciplinary reasoning</div></td><td>36.5</td><td>35.9</td><td>30.8</td><td>34.7</td><td>33.8</td><td><strong>40.0</strong></td></tr><tr><td><div>LiveCodeBench v6</div><div>Competitive coding</div></td><td><strong>92.6</strong></td><td>91.9</td><td>90.3</td><td>89.6</td><td>90.6</td><td>88.8</td></tr></tbody></table>

1. DeepSWE 1.1: evaluated with the Claude Code and mini-SWE-agent harnesses, temp=1.0, top\_p=0.95, 256K context window. We report the highest score across the two harnesses; notably, Qwen3.8-Flash-Next performs best on mini-SWE-agent.<br>
2. SWE-bench Pro: except for Claude-Opus-4.6 (Max), for which we report the officially published score, all models are evaluated with the Claude Code harness, temp=1.0, top\_p=0.95, 256K context window. Problematic tasks were corrected and all baseline models were re-evaluated on the refined benchmark.<br>
3. SWE-bench Multilingual: evaluated with the mini-SWE-agent harness, temp=1.0, top\_p=0.95, 256K context window.<br>
4. NL2Repo-Bench: evaluated with the Claude Code harness. To prevent reward hacking, we disable Bash commands that attempt to access the specific repository, such as pip download, pip install and git clone.<br>
5. CoWorkBench: an in-house cowork benchmark for evaluating long-horizon office and productivity agent tasks across computer science, finance, law, medical and other productivity domains.<br>
6. HLE: judged by GPT-4o.<br>
7. Empty cells (--): scores are not yet available or are not applicable.

### Vision

<table><thead><tr><th></th><th>Qwen3.8-Omni-Flash</th><th>Qwen3.8-<br/>Flash</th><th>Qwen3.8-<br/>27B</th><th>Qwen3.7-<br/>Plus</th><th>Claude-Opus-4.6 (Max)</th></tr></thead><tbody><tr><td colspan="6">Agentic Vision Intelligence</td></tr><tr><td><div>ClawEval-MM</div><div>Multimodal tool use</div></td><td><div><div><div>Pass@3</div><div>60.4</div></div><div><div>Average</div><div><strong>61.9</strong></div></div></div></td><td><div><div><div>Pass@3</div><div><strong>64.4</strong></div></div><div><div>Average</div><div>60.4</div></div></div></td><td><div><div><div>Pass@3</div><div>57.4</div></div><div><div>Average</div><div>56.9</div></div></div></td><td><div><div><div>Pass@3</div><div>57.4</div></div><div><div>Average</div><div>60.1</div></div></div></td><td><div><div><div>Pass@3</div><div>52.5</div></div><div><div>Average</div><div>54.7</div></div></div></td></tr><tr><td><div>AndroidWorld</div><div>Mobile use</div></td><td><strong>87.1</strong></td><td>84.5</td><td>81.9</td><td>81.0</td><td>62.0</td></tr><tr><td><div>Vision2Web</div><div>Visual web development</div></td><td>62.9</td><td><strong>64.0</strong></td><td>62.9</td><td>42.1</td><td>--</td></tr><tr><td colspan="6">General Vision Capabilities</td></tr><tr><td><div>ERQA</div><div>Embodied intelligence</div></td><td>71.0</td><td><strong>72.3</strong></td><td>65.5</td><td>69.8</td><td>40.8</td></tr><tr><td><div>LVBench</div><div>Long video understanding</div></td><td><strong>76.9</strong></td><td>76.6</td><td>72.4</td><td>76.2</td><td>63.0</td></tr><tr><td><div>RealWorldQA</div><div>Real-world perception</div></td><td>87.7</td><td><strong>88.5</strong></td><td>85.9</td><td>86.9</td><td>73.9</td></tr><tr><td><div>MathVision</div><div>Visual math problem solving</div></td><td><div><div><div>Without CI</div><div><strong>91.8</strong></div></div><div><div>With CI</div><div><strong>96.2</strong></div></div></div></td><td><div><div><div>Without CI</div><div>90.6</div></div><div><div>With CI</div><div>95.7</div></div></div></td><td><div><div><div>Without CI</div><div>90.0</div></div><div><div>With CI</div><div>94.6</div></div></div></td><td><div><div><div>Without CI</div><div>90.3</div></div><div><div>With CI</div><div>88.4</div></div></div></td><td><div><div><div>Without CI</div><div>65.5</div></div><div><div>With CI</div><div>--</div></div></div></td></tr><tr><td><div>CharXiv (RQ)</div><div>Scientific chart analysis</div></td><td><div><div><div>Without CI</div><div>83.5</div></div><div><div>With CI</div><div><strong>91.4</strong></div></div></div></td><td><div><div><div>Without CI</div><div>84.6</div></div><div><div>With CI</div><div>90.6</div></div></div></td><td><div><div><div>Without CI</div><div>83.7</div></div><div><div>With CI</div><div>90.2</div></div></div></td><td><div><div><div>Without CI</div><div><strong>85.8</strong></div></div><div><div>With CI</div><div>85.9</div></div></div></td><td><div><div><div>Without CI</div><div>66.0</div></div><div><div>With CI</div><div>--</div></div></div></td></tr></tbody></table>

1. ClawEval-MM: scores are reported as "pass@3 / average score". Pass@3 measures the percentage passed in at least one of three trials, and the average score is the mean score across the three trials.<br>
2. RecreationBench: an in-house long-horizon application-recreation benchmark for evaluating hybrid-agent abilities spanning five platforms — desktop (Ubuntu, macOS, Windows), mobile (Android) and web.<br>
3. OSWorld 2.0: scores are reported as "binary / partial". The binary score is the percentage of tasks that receive the full task reward, while the partial score aggregates the partial rewards obtained across all tasks.<br>
4. Vision2Web: scores are reported as the average over the frontend, webpage and website categories, using the Claude Code harness and judged by gpt-5.4-2026-03-05.<br>
5. MathVision, CharXiv (RQ): scores are reported as "without CI / with CI". A small number of incorrect ground-truth annotations in MathVision were corrected after manual verification. Our model's score is evaluated using a fixed prompt, e.g. "Please reason step by step, and put your final answer within \boxed{}." For other models, we report the higher score between runs with and without the \boxed{} formatting.<br>
6. Empty cells (--) indicate scores not yet available or not applicable.

### Throughput & Latency

The following results show the observed throughput and latency of the Qwen3.8-Omni-Flash-Realtime API under different input conditions, reflecting the performance users experience in production environments.

<table><thead><tr><th>Input Scenario</th><th>Text Output TPS (Tokens/s)</th><th>Time to First<br/>Token (ms)</th><th>Time to First Audio Packet (ms)</th><th>Audio Generation RTF</th></tr></thead><tbody><tr><td colspan="5">Realtime API Performance</td></tr><tr><td>Audio 6s</td><td>84.87</td><td>591.26</td><td>978.36</td><td>0.1538</td></tr><tr><td>Audio 12s</td><td>83.18</td><td>604.80</td><td>982.74</td><td>0.1537</td></tr><tr><td>Audio 20s</td><td>81.06</td><td>617.98</td><td>1026.39</td><td>0.1538</td></tr><tr><td>Audio-Visual 6s</td><td>84.89</td><td>837.96</td><td>1214.73</td><td>0.1524</td></tr><tr><td>Audio-Visual 12s</td><td>84.33</td><td>911.85</td><td>1268.07</td><td>0.1527</td></tr><tr><td>Audio-Visual 20s</td><td>83.00</td><td>981.01</td><td>1350.49</td><td>0.1528</td></tr></tbody></table>

### Supported Languages

| Capability | Languages | Chinese Dialects |
| --- | --- | --- |
| **Speech Recognition** | **74 languages:** Afrikaans, Arabic, Asturian, Azerbaijani, Basque, Belarusian, Bengali, Bosnian, Bulgarian, Cantonese, Catalan, Cebuano, Chinese, Croatian, Czech, Danish, Dutch, English, Esperanto, Estonian, Filipino, Finnish, French, Galician, Georgian, German, Greek, Hebrew, Hindi, Hungarian, Icelandic, Indonesian, Interlingua, Italian, Japanese, Javanese, Kannada, Kazakh, Korean, Kyrgyz, Lingala, Latvian, Lithuanian, Macedonian, Malay, Malayalam, Maltese, Maori, Marathi, Mongolian, Norwegian Bokmål, Norwegian Nynorsk, Oriya, Persian, Polish, Portuguese, Punjabi, Romanian, Russian, Serbian, Slovak, Slovenian, Spanish, Swahili, Swedish, Tajiki, Tamil, Telugu, Thai, Turkish, Ukrainian, Urdu, Uyghur, and Vietnamese | **39 dialects:** Northeastern Mandarin, Guizhou dialect, Guangdong Cantonese, Henan dialect, Hong Kong Cantonese, Shanghainese, Shaanxi dialect, Tianjin dialect, Taiwanese Mandarin, Yunnan dialect, Anhui dialect, Fujian dialect, Gansu dialect, Guangdong Mandarin, Hubei dialect, Hunan dialect, Jiangxi dialect, Shandong dialect, Shanxi dialect, Sichuanese, Guangxi dialect, Hainan dialect, Chongqing dialect, Changsha dialect, Hangzhou dialect, Hefei dialect, Yinchuan dialect, Zhengzhou dialect, Shenyang dialect, Wenzhou dialect, Wuhan dialect, Kunming dialect, Taiyuan dialect, Nanchang dialect, Jinan dialect, Lanzhou dialect, Nanjing dialect, Hakka, and Southern Min |
| **Speech Generation** | **29 languages:** Chinese, English, German, Italian, Portuguese, Spanish, Japanese, Korean, French, Russian, Thai, Indonesian, Arabic, Vietnamese, Turkish, Finnish, Polish, Hindi, Dutch, Czech, Urdu, Tagalog, Swedish, Danish, Hebrew, Icelandic, Malay, Norwegian, and Persian | **7 dialects:** Sichuanese, Beijing dialect, Tianjin dialect, Nanjing dialect, Shaanxi dialect, Cantonese, and Southern Min |

## Getting Started with Qwen3.8-Omni-Flash

### API Usage

Qwen3.8-Omni-Flash officially supports `reasoning_effort` to adjust reasoning depth and control costs:

- `xhigh` (default): for complex tasks that require in-depth analysis.
- `medium`: balances accuracy and speed.
- `low`: efficient reasoning optimized for speed and cost.

In addition, `preserve_thinking` is enabled by default across all scenarios for the best out-of-the-box experience.

Qwen3.8-Omni-Flash supports industry-standard protocols, including OpenAI-compatible Chat Completions and Responses APIs. Examples follow:

```python
"""
Environment variables:
  DASHSCOPE_API_KEY: Your API Key from https://platform.qianwenai.com/home
  DASHSCOPE_BASE_URL: (optional) Base URL for compatible-mode API.
    - Beijing: https://dashscope.aliyuncs.com/compatible-mode/v1
    - Singapore: https://dashscope-intl.aliyuncs.com/compatible-mode/v1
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

messages=[
    {
        "role": "user",
        "content": [
            {
                "type": "image_url",
                "image_url": {
                    "url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241022/emyrja/dog_and_girl.jpeg"
                },
            },
            {
                "type": "input_audio",
                "input_audio": {
                    "data": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20250211/tixcef/cherry.wav",
                    "format": "wav"
                },
            },
            {"type": "text", "text": "Please describe the image and tell me what is being said in the audio."},
        ],
    },
]

completion = client.chat.completions.create(
    model="qwen3.8-omni-flash",
    messages=messages,
    extra_body={
        "enable_thinking": True,
        # "preserve_thinking": True,
    },
    reasoning_effort="xhigh",  # supported levels are xhigh, medium, and low
    stream=True,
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

### Best Practices for Controllable Audio-Visual Captioning

**Content organization and level of detail:** Organize video descriptions, OCR extraction, audio descriptions, and speech transcripts into sections covering visuals, speech, music, sound effects, and ambient sounds. Preserve the original text, speaker identities, and corresponding time ranges to make retrieval and verification easier. Specify a target length in the prompt to control detail, for example, `Describe the video in approximately 2000–3000 words.`, and adjust it to the video’s duration and information density.

<details>

<summary>Prompt Example</summary>

```text
Provide a detailed description of the video.

Make sure your description covers every one of the following dimensions:

Visual
- Subjects and characters: appearance, clothing, gender/age cues, identity, distinctive features
- Actions and events in chronological order, and how the scene evolves over time
- Setting and background: location, environment, time of day
- Spatial layout and relations between subjects/objects; counts and quantities
- On-screen text: captions, titles, subtitles, logos, UI — exact content and appearance
- Visual style: colors, lighting, camera shots, angles, and camera movement

Audio
- Speech: the exact spoken content, transcribed verbatim
- Speakers: who is speaking (mapped to the on-screen person or voice-over), with accent, tone, gender/age cues
- Speaking state: prosody, emotion, volume, and speaking style
- Music: presence, genre/mood, and lyrics if any
- Sound effects and ambient/background sounds
- Non-speech vocalizations: laughter, crying, applause, etc.

Audio-visual correspondence
- Which speech or sound aligns with which on-screen person or visual event
- The timing of each event, expressed with timestamps

It should explicitly include three sections:

1. A structured chronological storyline of **every noticeable audio and visual details**
2. A structured list of all visible text. For each text element, include start timestamp, end timestamp, the exact text content, the appearance characteristics. If no text appears, explicitly state so.
3. A structured speech-to-text transcription, include speaker (corresponding to the character or voice-over in Section 1, including their accent and tone), exact spoken content, start timestamp, end timestamp, and speaking state (prosody, emotion, and style). If no speech appears, explicitly state so.

Aside from these three required sections, you are free to organize any additional content in any way you find helpful. This additional content can include global information about the entire video or localized information about specific moments. You may choose the topic of this extra content freely.

Rules:

- Add as much descriptive detail as possible.
- Do not use Markdown bold formatting.
- Carefully look at frames and listen to the audio, making sure no detail is overlooked.

Output Format:
```
## Storyline

<xx:xx.xxx> - <xx:xx.xxx>
<an unstructured long paragraph in natural language describing what happened during this period, blending both audio and video details.>

<xx:xx.xxx> - <xx:xx.xxx>
<an unstructured long paragraph in natural language describing what happened during this period, blending both audio and video details.>

<xx:xx.xxx> - <xx:xx.xxx>
<an unstructured long paragraph in natural language describing what happened during this period, blending both audio and video details.>

...

## Visible Text

<xx:xx.xxx> - <xx:xx.xxx>
“<element>”: <appearance>
“<element>”: <appearance>

<xx:xx.xxx> - <xx:xx.xxx>
“<element>”: <appearance>
“<element>”: <appearance>
“<element>”: <appearance>

<xx:xx.xxx> - <xx:xx.xxx>
“<element>”: <appearance>

...

## Speakers and Transcript

Speaker profiles:
<speaker> - <profile>
<speaker> - <profile>
<speaker> - <profile>
...

<xx:xx.xxx> - <xx:xx.xxx>
Speaker: <speaker>
State: <description>
Content: “<content>”

<xx:xx.xxx> - <xx:xx.xxx>
Speaker: <speaker>
State: <description>
Content: “<content>”

<xx:xx.xxx> - <xx:xx.xxx>
Speaker: <speaker>
State: <description>
Content: “<content>”

...

## <another section>

<paragraphs>

## <another section>

<paragraphs>

...
```
```

</details>

**Structured output and schema constraints:** Include task instructions and a complete JSON Schema in the prompt, specifying field meanings, types, required fields, and constraints to support programmatic parsing and downstream use.

<details>

<summary>Prompt Example</summary>

```text
Describe the audio and visual content in detail in English, organized into scenes and events, following the JSON Schema below.
All timestamps must be relative to the beginning of the video. End times must not precede start times or exceed the video duration. Each event must fall within the time range of its parent scene.
Include only information directly supported by the audio or video. Do not guess or invent details. Do not infer causality merely because a sound and an action occur at the same time.
Return only valid JSON, without Markdown fences or commentary.

JSON Schema:
{
  "$defs": {
    "Event": {
      "additionalProperties": false,
      "properties": {
        "time_range": {
          "$ref": "#/$defs/TimeRange",
          "description": "Time range of the event"
        },
        "participants": {
          "description": "People, animals, or objects involved, named by observable features; use consistent names for the same participant",
          "items": {
            "type": "string"
          },
          "title": "Participants",
          "type": "array"
        },
        "action": {
          "description": "Specific actions, interactions, and observable outcomes",
          "title": "Action",
          "type": "string"
        },
        "sounds": {
          "description": "Sounds heard during the event; use an empty list if none are discernible",
          "items": {
            "type": "string"
          },
          "title": "Sounds",
          "type": "array"
        }
      },
      "required": [
        "time_range",
        "participants",
        "action",
        "sounds"
      ],
      "title": "Event",
      "type": "object"
    },
    "Scene": {
      "additionalProperties": false,
      "properties": {
        "time_range": {
          "$ref": "#/$defs/TimeRange",
          "description": "Time range of the scene"
        },
        "setting": {
          "description": "Environment, spatial layout, and main visual features",
          "title": "Setting",
          "type": "string"
        },
        "events": {
          "description": "Events in chronological order; use an empty list if there are none",
          "items": {
            "$ref": "#/$defs/Event"
          },
          "title": "Events",
          "type": "array"
        }
      },
      "required": [
        "time_range",
        "setting",
        "events"
      ],
      "title": "Scene",
      "type": "object"
    },
    "TimeRange": {
      "additionalProperties": false,
      "properties": {
        "start_seconds": {
          "description": "Start time in seconds relative to the beginning of the video",
          "minimum": 0,
          "title": "Start Seconds",
          "type": "number"
        },
        "end_seconds": {
          "description": "End time in seconds; must not precede the start time",
          "minimum": 0,
          "title": "End Seconds",
          "type": "number"
        }
      },
      "required": [
        "start_seconds",
        "end_seconds"
      ],
      "title": "TimeRange",
      "type": "object"
    }
  },
  "additionalProperties": false,
  "properties": {
    "summary": {
      "description": "An overview of the main content of the video",
      "title": "Summary",
      "type": "string"
    },
    "scenes": {
      "description": "Scenes in chronological order; group continuous footage with a consistent setting into one scene",
      "items": {
        "$ref": "#/$defs/Scene"
      },
      "title": "Scenes",
      "type": "array"
    }
  },
  "required": [
    "summary",
    "scenes"
  ],
  "title": "CaptionResult",
  "type": "object"
}
```

</details>

### Installing Qwen-MM-Plugins in an Agent Harness

[Qwen-MM-Plugins](https://github.com/QwenLM/Qwen-MM-Plugins) is a multimodal plugin suite for agent harnesses. It gives agents the ability to understand images, audio, video, and documents, as well as maintain memory for long-form video and create content. It supports agent harnesses including Codex, Claude Code, Qwen Code, Gemini CLI, Qoder, CodeBuddy, and OpenClaw. We also welcome contributions from community developers.

You can enter the following request directly in your usual office agent:

`Help me install the core, api, and omni-related plugins from https://github.com/QwenLM/Qwen-MM-Plugins.`

![Installing Qwen-MM-Plugins in an office agent using natural language](https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3.8-Omni-Flash/mm-plugins-install-20260917.en.png)

Alternatively, install from the command line:

```bash
# Run the official guided installer:
curl -fsSL https://raw.githubusercontent.com/QwenLM/Qwen-MM-Plugins/main/install.sh | bash
```

In the menu, select:

- Install
- The agent harness you use
- The Omni plugins you need

| Plugin | Capability |
| --- | --- |
| `core` | Read images, video frames, PDFs, Office documents, code, data, and 3D files |
| `api` | Image understanding, OCR, object localization, audio-visual transcription, speaker diarization, event analysis, and image segmentation |
| `omni-chatcut` | Create MVs, long-form film commentary, and video speech translations |
| `omni-video2note` | Turn video tutorials into PDF notes with key screenshots |
| `omni-skill-creator` | Turn instructional videos, screen recordings, or operation demonstrations into reusable Agent Skill.md files |
| `omni-memory` | Build memory for people, dialogue, sounds, and events in long-form videos |

After installation, restart the agent harness or create a new task.

```text
@song.mp3 Generate a complete MV based on the song's rhythm and content.
@short_drama.mp4 Translate the video into English while preserving the original speakers' voice characteristics where possible.
@movie.mp4 Create a film commentary video with Chinese narration and subtitles.

@weekly_report_sop.mp4 Turn this screen recording of writing a weekly report into a Skill.md file.
@tutorial.mp4 Turn the tutorial into PDF notes with key screenshots, timestamps, and step-by-step instructions.
@documentary.mp4 Build audio-visual memory that records people, dialogue, sounds, and important events.
```

## Getting Started with Qwen3.8-Omni-Flash-Realtime

### API Usage

Qwen3.8-Omni-Flash-Realtime supports connections over WebSocket and WebRTC. Running the basic examples below opens the camera and microphone for a real-time audio-visual conversation. We recommend using headphones.

```python
# Run pip install websocket-client pyaudio dashscope opencv-python -U to install dependencies
"""
Environment variables:
  DASHSCOPE_API_KEY: Your API Key from https://platform.qianwenai.com/home
  DASHSCOPE_BASE_URL: (optional) Base URL for realtime API.
    - Beijing: wss://dashscope.aliyuncs.com/api-ws/v1/realtime
    - Singapore: wss://dashscope-intl.aliyuncs.com/api-ws/v1/realtime
"""
import os
import base64
import time
import pyaudio
import cv2
from dashscope.audio.qwen_omni import MultiModality, AudioFormat,OmniRealtimeCallback,OmniRealtimeConversation
import dashscope

url = f'wss://dashscope-intl.aliyuncs.com/api-ws/v1/realtime'
dashscope.api_key = os.getenv('DASHSCOPE_API_KEY')
# Determine the voice
voice = 'Tina'
# Determine the model
model = 'qwen3.8-omni-flash-realtime'
# Determine the model role
instructions = "You are Qwen-Omni, a helpful assistant."
video_fps = 1
video_size = (1280, 720)
class SimpleCallback(OmniRealtimeCallback):
    def __init__(self, pya):
        self.pya = pya
        self.out = None
    def on_open(self):
        # Initialize audio output stream
        self.out = self.pya.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=24000,
            output=True
        )
    def on_event(self, response):
        if response['type'] == 'response.audio.delta':
            # Play audio
            self.out.write(base64.b64decode(response['delta']))
        elif response['type'] == 'conversation.item.input_audio_transcription.delta':
            # Streaming preview: text is the confirmed prefix, stash is the confirmed suffix
            preview = response.get('text', '') + response.get('stash', '')
            print(f"\r[User] {preview}", end='', flush=True)
        elif response['type'] == 'conversation.item.input_audio_transcription.completed':
            # Transcription completed, print the final text and a new line
            print(f"\r[User] {response['transcript']}")
        elif response['type'] == 'response.audio_transcript.done':
            # Print the assistant's response text
            print(f"[LLM] {response['transcript']}")

# 1. Initialize audio device
pya = pyaudio.PyAudio()
# 2. Create callback function and session
callback = SimpleCallback(pya)
conv = OmniRealtimeConversation(model=model, callback=callback, url=url)
# 3. Establish connection and configure session
conv.connect()
conv.update_session(output_modalities=[MultiModality.AUDIO, MultiModality.TEXT], voice=voice, instructions=instructions)
# 4. Initialize audio input stream
mic = pya.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True)
camera = cv2.VideoCapture(0)
next_frame_at = 0.0
# 5. Main loop to process audio and video input
try:
    if not camera.isOpened():
        raise RuntimeError("Cannot open camera 0.")
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, video_size[0])
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, video_size[1])
    camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    print(f"Conversation started with camera ({video_fps} fps, {video_size[0]}x{video_size[1]}), speak into the microphone (Ctrl+C to exit)...")
    while True:
        audio_data = mic.read(3200, exception_on_overflow=False)
        conv.append_audio(base64.b64encode(audio_data).decode())
        success, frame = camera.read()
        if not success:
            raise RuntimeError("Cannot read a camera frame.")
        if time.monotonic() >= next_frame_at:
            frame = cv2.resize(frame, video_size)
            success, image = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
            if not success:
                raise RuntimeError("Cannot encode a camera frame.")
            conv.append_video(base64.b64encode(image).decode())
            next_frame_at = time.monotonic() + 1 / video_fps
        time.sleep(0.01)
except KeyboardInterrupt:
    pass
finally:
    # Clean up resources
    camera.release()
    conv.close()
    mic.close()
    if callback.out:
        callback.out.close()
    pya.terminate()
    print("\nConversation ended")
```

### Qwen-Live Harness

[Qwen-Live Harness](https://github.com/QwenLM/Qwen-Live-Harness) is a comprehensive open-source harness designed around the Qwen3.8-Omni-Flash-Realtime API. It can be installed with a single command and integrated into mainstream agent workflows. It supports task delegation, proactive interaction, long-term memory, and context management, and welcomes contributions from the community.

![Qwen-Live Harness interaction framework](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen3.8-Omni-Flash/fig3.png?v=20260916-2053#center)

Figure 2. Qwen-Live Harness Interaction Framework.

Install and get started:

```bash
npm install -g qwen-live-harness
qwen-live-harness init
qwen-live-harness
```

## Citation

```bibtex
@misc{qwen38omniflash,
    title = {Qwen3.8-Omni-Flash: Omni Senses. Agentic Delivery.},
    url = {https://qwen.ai/blog?id=qwen3.8-omni-flash},
    author = {{Qwen Team}},
    month = {September},
    year = {2026}
}
```
