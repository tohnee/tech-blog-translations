---
title: "Qwen-Drive-1.0：迈向自动驾驶视觉-语言基础模型的初步探索"
title_en: "Qwen-Drive-1.0: An Initial Step towards a Vision-Language Foundation Model for Autonomous Driving"
date: 2026-09-03
source: https://qwen.ai/blog?id=qwen-drive-1.0
crawled: 2026-12-22
zh_source: official（官方中文版，非翻译）
---

# Qwen-Drive-1.0：迈向自动驾驶视觉-语言基础模型的初步探索

> 原文：[Qwen-Drive-1.0: An Initial Step towards a Vision-Language Foundation Model for Autonomous Driving](https://qwen.ai/blog?id=qwen-drive-1.0) · Qwen 通义千问

![Qwen-Drive-1.0 横幅](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen-Drive/blog_banner.png)

[Paper](https://arxiv.org/abs/2609.00111)
[GitHub](https://github.com/QwenLM/Qwen-Drive-1.0)
[Hugging Face](https://huggingface.co/Qwen/Qwen-Drive-1.0-4B)
[Model Scope](https://modelscope.cn/models/Qwen/Qwen-Drive-1.0-4B)

## 摘要

我们提出 **Qwen-Drive-1.0**。这是**首个在预训练阶段统一 3D 感知与视觉问答，并进一步扩展到运动规划的自动驾驶视觉-语言基础模型**，**并且全程保持预训练 VLM 架构无改动**。模型以原生多模态的 Qwen3.5-4B 为基座，增加两个外部模块。BEV 感知头作为显式、可检视的 3D 探针，联合完成 3D 目标检测、语义 Occupancy 预测与 BEV 地图分割。规划专家基于流匹配生成未来自车轨迹。通过分阶段训练，我们显著提升了通用 VLM 的自动驾驶能力，并在 3D 感知、驾驶视觉问答与运动规划任务上验证了其可行性，形成了一个统一的自动驾驶视觉-语言模型，为驾驶场景适配提供了新一代 VLM 基座。

## 核心亮点

- **统一多任务架构。** Qwen-Drive-1.0 是首个在预训练阶段统一 3D 感知与视觉问答，并进一步扩展到运动规划的自动驾驶视觉-语言基础模型，并且全程保持预训练 VLM 架构无改动。
- **外部 BEV 感知头。** 作为显式、可检视的 3D 探针，联合学习 3D 检测、语义 Occupancy 预测与 BEV 地图分割，使同一预训练 VLM 具备明确的感知输出，同时保持极具竞争力的视觉-语言性能。
- **分阶段训练与数据配方。** 统一跨数据集标签，重新对驾驶相关的 VQA 数据集打标并按语义一致性过滤样本，将驾驶数据与通用视觉-语言监督相结合，在完成领域适配的同时缓解灾难性遗忘。
- **基于流匹配的规划专家。** 面向预训练 VLM 表征设计，生成未来自车轨迹。统一的轨迹标注支持跨多个公开驾驶数据集联合训练，在开环、伪闭环与闭环评测中均取得极具竞争力的结果。

## 模型架构

![Qwen-Drive-1.0 统一 3D 感知、视觉问答与运动规划的架构](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen-Drive/qwendrive_overview.png)

Qwen-Drive-1.0 以原生多模态的 Qwen3.5-4B 为基座，共享的视觉编码器与 VLM 处理单视角与多视角驾驶图像、时序图像序列以及通用图像等各类输入，并在不修改预训练架构的前提下增加两个外部模块，从这条共享通路读取特征。BEV 感知头从多视角单帧输入构建 BEV 表征，联合完成 3D 目标检测、语义 Occupancy 预测与 BEV 地图分割，作为显式、可检视的 3D 探针，其损失也在联合训练中为共享视觉通路提供额外的梯度路径。规划专家是面向 VLM 表征的扩散 Transformer，基于流匹配生成覆盖未来 5 秒的自车轨迹，文本形式的规划推理可作为可选条件。感知、问答与规划三项能力由此统一在同一个预训练 VLM 之内。

## 性能表现

![Qwen-Drive-1.0 在驾驶 VQA、通用视觉问答、3D 感知与运动规划基准上的表现](https://qianwen-res.oss-accelerate-overseas.aliyuncs.com/Qwen-Drive/intro.png)

### 驾驶场景理解与通用能力兼得

Qwen-Drive-1.0 保持了Qwen3.5-4B模型在通用感知、识别和推理方面的能力，同时在驾驶场景VQA和3D空间感知方面显著优于同类型模型。

<table><thead><tr><th></th><th>InternVL3.5-8B-Inst.</th><th>LLaVA-OV2-8B</th><th>Qwen3.5-4B</th><th>Cosmos-Reason2-8B</th><th>Cosmos3-nano</th><th>MiMo-Embodied-7B</th><th>Alpamayo-1.5-10B</th><th>Qwen-Drive-1.0-SFT</th></tr></thead><tbody><tr><td colspan="9">驾驶 VQA</td></tr><tr><td>LingoQA</td><td>46.40</td><td>41.20</td><td>70.40</td><td>59.60</td><td>65.00</td><td><u>72.00</u></td><td>64.00</td><td><b>77.80</b></td></tr><tr><td>Ego3D RMSE ↓</td><td>23.01</td><td>24.97</td><td>13.17</td><td>12.62</td><td>22.41</td><td><u>9.85</u></td><td>25.31</td><td><b>7.78</b></td></tr><tr><td>VLAD</td><td>54.47</td><td>58.71</td><td><u>65.38</u></td><td>56.37</td><td>57.73</td><td>50.33</td><td>9.13</td><td><b>66.52</b></td></tr><tr><td>SURDS</td><td>32.80</td><td>38.60</td><td><u>52.95</u></td><td>19.54</td><td>39.72</td><td>43.06</td><td>3.10</td><td><b>66.13</b></td></tr><tr><td>WaymoQA Safety</td><td>54.47</td><td>49.65</td><td>62.46</td><td>57.68</td><td>56.93</td><td><u>66.54</u></td><td>42.61</td><td><b>70.70</b></td></tr><tr><td>WaymoQA All</td><td>58.09</td><td>55.23</td><td>67.10</td><td>57.93</td><td>58.36</td><td><u>69.56</u></td><td>44.37</td><td><b>74.47</b></td></tr><tr><td>CoC All</td><td>--</td><td>0.57</td><td>2.58</td><td>1.72</td><td><u>4.01</u></td><td>--</td><td>3.44</td><td><b>41.26</b></td></tr><tr><td>IH</td><td>47.50</td><td>54.00</td><td>59.00</td><td>56.00</td><td>2.00</td><td><u>61.00</u></td><td>3.00</td><td><b>71.00</b></td></tr><tr><td colspan="9">知识、推理与识别</td></tr><tr><td>MMBench</td><td>80.03</td><td>82.66</td><td><b>87.07</b></td><td>82.82</td><td>79.57</td><td>--</td><td>7.51</td><td><u>85.53</u></td></tr><tr><td>MMStar</td><td>64.13</td><td>64.93</td><td><u>75.33</u></td><td>65.27</td><td>66.67</td><td>22.40</td><td>26.13</td><td><b>75.87</b></td></tr><tr><td>MMMU</td><td>62.00</td><td>54.67</td><td><b>73.44</b></td><td>59.11</td><td>60.89</td><td>--</td><td>27.44</td><td><u>72.67</u></td></tr><tr><td>MMMU-Pro Std</td><td>46.42</td><td>36.30</td><td><b>64.86</b></td><td>36.07</td><td>46.36</td><td>27.40</td><td>15.61</td><td><u>62.72</u></td></tr><tr><td>MMMU-Pro Vis</td><td>42.25</td><td>25.95</td><td><b>61.27</b></td><td>43.53</td><td>40.75</td><td>28.09</td><td>13.47</td><td><u>59.71</u></td></tr><tr><td>CharXiv</td><td>41.70</td><td>40.10</td><td><b>65.10</b></td><td>42.50</td><td>42.10</td><td>57.50</td><td>1.50</td><td><u>64.40</u></td></tr><tr><td>OCRBench</td><td>83.20</td><td>79.30</td><td><u>86.90</u></td><td><b>87.00</b></td><td>85.20</td><td>78.80</td><td>3.20</td><td>86.40</td></tr><tr><td>RealWorldQA</td><td>66.93</td><td>71.76</td><td><u>76.34</u></td><td>67.45</td><td>69.67</td><td>28.50</td><td>46.93</td><td><b>78.95</b></td></tr><tr><td>SimpleVQA</td><td>40.77</td><td>36.68</td><td><b>47.84</b></td><td>45.25</td><td>44.99</td><td>--</td><td>--</td><td><u>46.12</u></td></tr><tr><td>CountQA</td><td>20.94</td><td>22.58</td><td><b>35.86</b></td><td>22.32</td><td>23.63</td><td>22.64</td><td>4.71</td><td><u>31.74</u></td></tr><tr><td colspan="9">空间理解与定位</td></tr><tr><td>EmbSpatial</td><td>74.20</td><td><u>78.43</u></td><td>75.99</td><td>77.61</td><td>77.88</td><td>45.05</td><td>20.58</td><td><b>78.85</b></td></tr><tr><td>ERQA</td><td>42.00</td><td>42.25</td><td><u>46.25</u></td><td>43.25</td><td>41.25</td><td>39.75</td><td>27.50</td><td><b>48.50</b></td></tr><tr><td>RefSpatial</td><td>--</td><td>--</td><td><b>54.51</b></td><td><u>51.81</u></td><td>--</td><td>2.17</td><td>--</td><td>50.78</td></tr><tr><td>Omni3D</td><td>--</td><td>--</td><td><b>47.40</b></td><td>32.85</td><td>32.26</td><td>--</td><td>--</td><td><u>45.79</u></td></tr><tr><td>ODinW13</td><td>--</td><td>--</td><td><u>40.78</u></td><td>40.19</td><td>35.87</td><td>--</td><td>--</td><td><b>45.87</b></td></tr></tbody></table>

\* 所有基准均使用同一组高确定性解码参数（greedy=false、top-p=0.001、top-k=1、temperature=0.01、repetition\_penalty=1.0、presence\_penalty=0.0），以更直接地反映模型能力。<br>
\* LingoQA 由 Qwen-Plus 担任评审模型打分，而非官方 LingoJudge（我们发现其打分偏宽松且跨场景不稳定）。在官方 LingoJudge 协议下，Qwen-Drive-1.0-SFT 的 LingoScore 为 79.4。<br>
\* 每个基准上所有方法均由同一评审模型打分。<br>
\* -- 表示无效或无法解析的回答。

### 开环和闭环的运动规划

Qwen-Drive-1.0 在运动规划方面，不论开环还是闭环都有出色的表现。所用训练完全基于公开数据，共 283 万条样本。由于不同数据集的标注风格等存在差异，我们统一了轨迹格式，以实现稳定的 5 秒、10Hz 轨迹预测。

<table><thead><tr><th></th><th>AutoVLA</th><th>SpanVLA</th><th>MindVLA-U1</th><th>Alpamayo-1.5</th><th>SimWAM<sub>IL</sub></th><th>Qwen-Drive-1.0-SFT</th><th>Qwen-Drive-1.0-RL</th></tr></thead><tbody><tr><td colspan="8">开环（Open-loop）</td></tr><tr><td>WOD-E2E (RFS val/test ↑)</td><td>--/7.56</td><td>--</td><td><u>8.20/7.87</u></td><td>--</td><td>--</td><td>7.95/7.78</td><td><b>8.45/7.91</b></td></tr><tr><td>WOD-E2E (ADE 5s val/test ↓)</td><td>--/2.96</td><td>--</td><td><u>2.28/2.66</u></td><td>--</td><td>--</td><td>2.31/<b>2.65</b></td><td><b>1.27</b>/2.67</td></tr><tr><td>PAI-AV (Avg. ADE 3s ↓)</td><td>--</td><td>--</td><td>--</td><td><b>0.35</b></td><td>0.41</td><td><u>0.37</u></td><td>0.42</td></tr><tr><td>PAI-AV (Avg. ADE 5s ↓)</td><td>--</td><td>--</td><td>--</td><td><b>1.05</b></td><td>--</td><td><u>1.07</u></td><td>1.11</td></tr><tr><td colspan="8">伪闭环（Pseudo-closed-loop）</td></tr><tr><td>NAVSIM (PDMS ↑)</td><td>89.6</td><td><u>90.3</u></td><td>--</td><td>--</td><td><u>90.3</u></td><td>88.2</td><td><b>90.7</b></td></tr><tr><td>NAVSIM best-of-6 (PDMS ↑)</td><td>--</td><td>--</td><td>--</td><td>--</td><td>--</td><td><u>89.3</u></td><td><b>91.4</b></td></tr><tr><td colspan="8">闭环（Closed-loop）</td></tr><tr><td>AlpaSim (at-fault score ↑)</td><td>--</td><td>--</td><td>--</td><td><b>0.45</b></td><td>0.30</td><td>0.27</td><td><u>0.37</u></td></tr></tbody></table>

\* AutoVLA 与 SimWAM 在每个数据集上分别训练独立模型。<br>
\* SFT 列为带规划推理条件的 Qwen-Drive-1.0-SFT。<br>
\* IL 即 imitation learning（模仿学习）。<br>
\* -- 表示相应方法未在该基准上报告结果。

## 展望

我们将 Qwen-Drive-1.0 视为迈向自动驾驶视觉-语言基础模型的初步探索。具体而言，我们引入 BEV 感知头作为显式、可检视的 3D 探针，由规划专家基于流匹配生成未来自车轨迹，并通过分阶段训练显著提升了通用 VLM 的自动驾驶能力，在 3D 感知、驾驶视觉问答与运动规划任务上验证了这一路线的可行性，形成了一个统一的自动驾驶视觉-语言模型，为驾驶场景适配提供了新一代 VLM 基座。但我们也注意到，文本推理与生成轨迹之间的一致性仍有待加强，这将是后续工作的重点方向。

## 引用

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
