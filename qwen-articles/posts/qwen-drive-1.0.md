---
title: "Qwen-Drive-1.0: An Initial Step towards a Vision-Language Foundation Model for Autonomous Driving"
date: 2026-09-03
source: https://qwen.ai/blog?id=qwen-drive-1.0
crawled: 2026-12-22
author: QwenTeam
tags: ["Open-Source"]
---

# Qwen-Drive-1.0: An Initial Step towards a Vision-Language Foundation Model for Autonomous Driving

![Qwen-Drive-1.0 banner](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen-Drive/blog_banner.png)

[Paper](https://arxiv.org/abs/2609.00111)
[GitHub](https://github.com/QwenLM/Qwen-Drive-1.0)
[Hugging Face](https://huggingface.co/Qwen/Qwen-Drive-1.0-4B)
[Model Scope](https://modelscope.cn/models/Qwen/Qwen-Drive-1.0-4B)

## Introduction

We introduce Qwen-Drive-1.0, **the first vision-language foundation model for autonomous driving that unifies 3D perception and visual question answering at the pretraining stage and further extends to motion planning**, **while keeping the pretrained VLM architecture entirely untouched**. Built on the natively multimodal Qwen3.5-4B, it attaches two external modules. A BEV perception head serves as an explicit, inspectable 3D probe, jointly performing 3D object detection, semantic occupancy prediction, and BEV map segmentation, and a Planning Expert generates future ego trajectories through flow matching. Through staged training, we substantially boost the autonomous driving capability of a general-purpose VLM and validate it on 3D perception, driving visual question answering, and motion planning tasks, forming a unified driving vision-language model that offers a new-generation VLM base for driving-scenario adaptation.

## Highlights

- **Qwen-Drive-1.0 is the first vision-language foundation model for autonomous driving** that unifies 3D perception and visual question answering at the pretraining stage and further extends to motion planning, **while keeping the pretrained VLM architecture entirely untouched**.
- **An external BEV perception head serves as an explicit, inspectable 3D probe**, jointly learning 3D detection, semantic occupancy prediction, and BEV map segmentation, equipping the same pretrained VLM with clear perception outputs while preserving highly competitive vision-language performance.
- A staged training and data recipe unifies cross-dataset labels, rewrites responses, filters samples for consistency, and combines driving data with general-purpose vision-language supervision, supporting domain adaptation while mitigating catastrophic forgetting.
- **A Planning Expert tailored to pretrained VLM representations generates future ego trajectories** with flow matching. Unified trajectory annotations enable joint training across multiple public driving datasets and yield highly competitive results across open-loop, pseudo-closed-loop, and closed-loop evaluations.

## Model Architecture

![Unified architecture of Qwen-Drive-1.0 for 3D perception, visual question answering, and motion planning](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen-Drive/qwendrive_overview.png)

Qwen-Drive-1.0 builds on the natively multimodal Qwen3.5-4B. A shared vision encoder and VLM process single-view and multi-view driving images, temporal image sequences, and general images. Without changing the pretrained architecture, two external modules read from this shared pathway. The BEV perception head builds a BEV representation from multi-view single-frame inputs and jointly performs 3D object detection, semantic occupancy prediction, and BEV map segmentation. It acts as an explicit, inspectable 3D probe, and its losses provide an additional gradient path into the shared visual pathway during joint training. The Planning Expert is a diffusion transformer tailored to VLM representations. It generates 5-second ego trajectories through flow matching, with an optional textual planning reason as condition. Perception, question answering, and planning thus reside in one pretrained VLM.

## Performance

![Benchmark results of Qwen-Drive-1.0 on driving VQA, general VQA, 3D perception, and motion planning](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen-Drive/intro.png)

### Driving Scene Understanding without Losing General Capability

Qwen-Drive-1.0-SFT reaches a driving QA average of 69.43, leading both general-purpose VLMs and driving or embodied specialists, and demonstrating its strong driving scene understanding capability.

<table><thead><tr><th></th><th>InternVL3.5-8B-Inst.</th><th>LLaVA-OV2-8B</th><th>Qwen3.5-4B</th><th>Cosmos-Reason2-8B</th><th>Cosmos3-nano</th><th>MiMo-Embodied-7B</th><th>Alpamayo-1.5-10B</th><th>Qwen-Drive-1.0-SFT</th></tr></thead><tbody><tr><td colspan="9">Driving VQA</td></tr><tr><td>LingoQA</td><td>46.40</td><td>41.20</td><td>70.40</td><td>59.60</td><td>65.00</td><td><u>72.00</u></td><td>64.00</td><td><b>77.80</b></td></tr><tr><td>Ego3D RMSE ↓</td><td>23.01</td><td>24.97</td><td>13.17</td><td>12.62</td><td>22.41</td><td><u>9.85</u></td><td>25.31</td><td><b>7.78</b></td></tr><tr><td>VLAD</td><td>54.47</td><td>58.71</td><td><u>65.38</u></td><td>56.37</td><td>57.73</td><td>50.33</td><td>9.13</td><td><b>66.52</b></td></tr><tr><td>SURDS</td><td>32.80</td><td>38.60</td><td><u>52.95</u></td><td>19.54</td><td>39.72</td><td>43.06</td><td>3.10</td><td><b>66.13</b></td></tr><tr><td>WaymoQA Safety</td><td>54.47</td><td>49.65</td><td>62.46</td><td>57.68</td><td>56.93</td><td><u>66.54</u></td><td>42.61</td><td><b>70.70</b></td></tr><tr><td>WaymoQA All</td><td>58.09</td><td>55.23</td><td>67.10</td><td>57.93</td><td>58.36</td><td><u>69.56</u></td><td>44.37</td><td><b>74.47</b></td></tr><tr><td>CoC All</td><td>--</td><td>0.57</td><td>2.58</td><td>1.72</td><td><u>4.01</u></td><td>--</td><td>3.44</td><td><b>41.26</b></td></tr><tr><td>IH</td><td>47.50</td><td>54.00</td><td>59.00</td><td>56.00</td><td>2.00</td><td><u>61.00</u></td><td>3.00</td><td><b>71.00</b></td></tr><tr><td colspan="9">Knowledge, Reasoning, and Recognition</td></tr><tr><td>MMBench</td><td>80.03</td><td>82.66</td><td><b>87.07</b></td><td>82.82</td><td>79.57</td><td>--</td><td>7.51</td><td><u>85.53</u></td></tr><tr><td>MMStar</td><td>64.13</td><td>64.93</td><td><u>75.33</u></td><td>65.27</td><td>66.67</td><td>22.40</td><td>26.13</td><td><b>75.87</b></td></tr><tr><td>MMMU</td><td>62.00</td><td>54.67</td><td><b>73.44</b></td><td>59.11</td><td>60.89</td><td>--</td><td>27.44</td><td><u>72.67</u></td></tr><tr><td>MMMU-Pro Std</td><td>46.42</td><td>36.30</td><td><b>64.86</b></td><td>36.07</td><td>46.36</td><td>27.40</td><td>15.61</td><td><u>62.72</u></td></tr><tr><td>MMMU-Pro Vis</td><td>42.25</td><td>25.95</td><td><b>61.27</b></td><td>43.53</td><td>40.75</td><td>28.09</td><td>13.47</td><td><u>59.71</u></td></tr><tr><td>CharXiv</td><td>41.70</td><td>40.10</td><td><b>65.10</b></td><td>42.50</td><td>42.10</td><td>57.50</td><td>1.50</td><td><u>64.40</u></td></tr><tr><td>OCRBench</td><td>83.20</td><td>79.30</td><td><u>86.90</u></td><td><b>87.00</b></td><td>85.20</td><td>78.80</td><td>3.20</td><td>86.40</td></tr><tr><td>RealWorldQA</td><td>66.93</td><td>71.76</td><td><u>76.34</u></td><td>67.45</td><td>69.67</td><td>28.50</td><td>46.93</td><td><b>78.95</b></td></tr><tr><td>SimpleVQA</td><td>40.77</td><td>36.68</td><td><b>47.84</b></td><td>45.25</td><td>44.99</td><td>--</td><td>--</td><td><u>46.12</u></td></tr><tr><td>CountQA</td><td>20.94</td><td>22.58</td><td><b>35.86</b></td><td>22.32</td><td>23.63</td><td>22.64</td><td>4.71</td><td><u>31.74</u></td></tr><tr><td colspan="9">Spatial Understanding and Grounding</td></tr><tr><td>EmbSpatial</td><td>74.20</td><td><u>78.43</u></td><td>75.99</td><td>77.61</td><td>77.88</td><td>45.05</td><td>20.58</td><td><b>78.85</b></td></tr><tr><td>ERQA</td><td>42.00</td><td>42.25</td><td><u>46.25</u></td><td>43.25</td><td>41.25</td><td>39.75</td><td>27.50</td><td><b>48.50</b></td></tr><tr><td>RefSpatial</td><td>--</td><td>--</td><td><b>54.51</b></td><td><u>51.81</u></td><td>--</td><td>2.17</td><td>--</td><td>50.78</td></tr><tr><td>Omni3D</td><td>--</td><td>--</td><td><b>47.40</b></td><td>32.85</td><td>32.26</td><td>--</td><td>--</td><td><u>45.79</u></td></tr><tr><td>ODinW13</td><td>--</td><td>--</td><td><u>40.78</u></td><td>40.19</td><td>35.87</td><td>--</td><td>--</td><td><b>45.87</b></td></tr></tbody></table>

\* All benchmarks use the same high-certainty decoding settings (greedy=false, top-p=0.001, top-k=1, temperature=0.01, repetition\_penalty=1.0, presence\_penalty=0.0) to more directly reflect model capability.<br>
\* LingoQA is scored with Qwen-Plus as the judge instead of the official LingoJudge, which we found to score leniently and inconsistently across scenarios. Under the official LingoJudge protocol, Qwen-Drive-1.0-SFT obtains a LingoScore of 79.4.<br>
\* The same judge scores every method on each benchmark.<br>
\* -- marks an invalid or unparsable response.

### Motion Planning on Open-Loop and Closed-Loop

Qwen-Drive-1.0 demonstrates outstanding performance in motion planning, both in open-loop and closed-loop settings. The training is entirely based on publicly available data, comprising a total of 2.83 million samples. Due to differences in annotation styles across various datasets, we unified the trajectory format to achieve stable 5-second trajectory predictions at 10 Hz.

<table><thead><tr><th></th><th>AutoVLA</th><th>SpanVLA</th><th>MindVLA-U1</th><th>Alpamayo-1.5</th><th>SimWAM<sub>IL</sub></th><th>Qwen-Drive-1.0-SFT</th><th>Qwen-Drive-1.0-RL</th></tr></thead><tbody><tr><td colspan="8">Open-loop</td></tr><tr><td>WOD-E2E (RFS val/test ↑)</td><td>--/7.56</td><td>--</td><td><u>8.20/7.87</u></td><td>--</td><td>--</td><td>7.95/7.78</td><td><b>8.45/7.91</b></td></tr><tr><td>WOD-E2E (ADE 5s val/test ↓)</td><td>--/2.96</td><td>--</td><td><u>2.28/2.66</u></td><td>--</td><td>--</td><td>2.31/<b>2.65</b></td><td><b>1.27</b>/2.67</td></tr><tr><td>PAI-AV (Avg. ADE 3s ↓)</td><td>--</td><td>--</td><td>--</td><td><b>0.35</b></td><td>0.41</td><td><u>0.37</u></td><td>0.42</td></tr><tr><td>PAI-AV (Avg. ADE 5s ↓)</td><td>--</td><td>--</td><td>--</td><td><b>1.05</b></td><td>--</td><td><u>1.07</u></td><td>1.11</td></tr><tr><td colspan="8">Pseudo-closed-loop</td></tr><tr><td>NAVSIM (PDMS ↑)</td><td>89.6</td><td><u>90.3</u></td><td>--</td><td>--</td><td><u>90.3</u></td><td>88.2</td><td><b>90.7</b></td></tr><tr><td>NAVSIM best-of-6 (PDMS ↑)</td><td>--</td><td>--</td><td>--</td><td>--</td><td>--</td><td><u>89.3</u></td><td><b>91.4</b></td></tr><tr><td colspan="8">Closed-loop</td></tr><tr><td>AlpaSim (at-fault score ↑)</td><td>--</td><td>--</td><td>--</td><td><b>0.45</b></td><td>0.30</td><td>0.27</td><td><u>0.37</u></td></tr></tbody></table>

\* AutoVLA and SimWAM train a separate model on each dataset.<br>
\* The SFT column reports Qwen-Drive-1.0-SFT conditioned on planning reasoning.<br>
\* IL denotes imitation learning.<br>
\* -- indicates that the method does not report a result on the corresponding benchmark.

## What’s Next

We consider Qwen-Drive-1.0 an initial step towards a vision-language foundation model for autonomous driving. Specifically, we introduce a BEV perception head as an explicit, inspectable 3D probe and a Planning Expert that generates future ego trajectories through flow matching. Through staged training, we substantially boost the autonomous driving capability of a general-purpose VLM and validate this route on 3D perception, driving visual question answering, and motion planning, forming a unified driving vision-language model that offers a new-generation VLM base for driving-scenario adaptation. Still, the consistency between textual reasoning and the generated trajectory remains to be strengthened, which we leave as a focus of future work.

## Citation

```bibtex
@misc{zhou2026qwendrive10initialstepvisionlanguage,
      title={Qwen-Drive-1.0: An Initial Step towards a Vision-Language Foundation Model for Autonomous Driving},
      author={Xin Zhou and Zongchuang Zhao and Zhibo Yang and Mingsheng Li and Humen Zhong and Shuai Bai and Du Chu and Ruizhe Chen and Zhaohai Li and Jun Tang and Qiuyue Wang and Mingkun Yang and Jiazhao Zhang and Dayiheng Liu and Dingkang Liang and Xiang Bai},
      year={2026},
      eprint={2609.00111},
      archivePrefix={arXiv},
      primaryClass={cs.CV},
      url={https://arxiv.org/abs/2609.00111},
}
```
