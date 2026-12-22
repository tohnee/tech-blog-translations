---
title: "Qwen-RobotWorld：无界世界，赋能具身智能体"
title_en: "Qwen-RobotWorld: Boundless Worlds for Embodied Agents"
date: 2026-06-16
source: https://qwen.ai/blog?id=qwen-robotworld
crawled: 2026-12-22
zh_source: official（官方中文版，非翻译）
---

# Qwen-RobotWorld：无界世界，赋能具身智能体

> 原文：[Qwen-RobotWorld: Boundless Worlds for Embodied Agents](https://qwen.ai/blog?id=qwen-robotworld) · Qwen 通义千问

[论文](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/papers/Qwen_RobotWorld.pdf)![Qwen-RobotNav banner](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/suite/singleworld.png)![Qwen-RobotWorld](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/hero_figure.png)

具身智能要求智能体能够在真实物理环境中感知、推理并采取行动，世界模型为此提供了一条可规模化的学习路径。然而，现有方法面临一个核心困境：*通用视频生成模型*拥有丰富的视觉先验，但**对具身物理规律的建模能力不足**。*领域专用的具身模型*则局限于特定场景，**难以跨构型泛化**。

**Qwen-RobotWorld 以自然语言为统一动作接口，弥合了这一鸿沟。**一句简单的指令——如*"拿起红色杯子放到架子上"*——本身就包含了完整的动作序列、目标状态与物理约束，**无需任何机器人专属的控制接口**。由此，操作、自动驾驶与室内导航得以在同一模型中联合训练，让不同领域的物理知识彼此增益。

> **语言统一动作空间**：通用世界知识与具身领域知识在同一个模型内相互强化，带来**跨场景、跨任务的物理泛化能力**。

---

## 核心亮点

Top-Tier4 项基准综合表现

20+统一的机器人构型

8.6M跨场景训练数据对

1300+操作技能覆盖

- **语言驱动的统一动作接口** — 自然语言将 **20+ 种机器人构型**和 **500+ 种动作类别**标准化为统一接口，实现跨场景联合训练
- **双流扩散世界模型** — MMDiT 搭配 **Qwen2.5-VL** 作为动作编码器，融合深度语言理解与内化的物理世界知识
- **跨场景物理泛化** — 操作、驾驶、导航与人-机器人迁移在 **8.6M 视频-文本对**上联合训练
- **多视角几何一致性生成** — 同步 **2-4 路相机流**，保持 3D 一致的物体标识与运动轨迹

---

## 模型架构

### 双流扩散世界模型

![Qwen-RobotWorld 架构](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/figure_model_structure.png)

Qwen-RobotWorld 采用双流多模态扩散 Transformer（MMDiT）架构：

- **理解流**接收冻结 Qwen2.5-VL 编码器输出的语义特征，对应语言动作 $a_t$。
- **生成流**接收视频 VAE 编码的视觉隐变量，对应视觉状态 $s_t$。

两条流在每一层通过联合注意力（Joint Attention）交互，在整个去噪过程中持续进行双向跨模态融合。

相比 T5、CLIP 等轻量编码器，选用 MLLM 作为动作编码器有两个关键优势：其一，深层语言理解能力可将复杂的组合式指令精确解析为细粒度条件信号；其二，模型内化的世界知识（例如"机械臂是具有固定连杆长度和关节约束的刚体"）能隐式约束物理可行的状态转移空间，有效避免跨帧物体变形等常见问题。

### Scene2Robot：人-机器人迁移

**Scene2Robot** 实现了跨构型的视频编辑能力：借助多段条件机制，将人类演示迁移到 **14 种机器人构型**上；联合注意力使生成过程能同时参考场景外观与机器人运动轨迹。这一能力在训练阶段充当数据扩增引擎，在推理阶段则直接支持人到机器人的迁移生成。

![Scene2Robot 架构](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/figure_scene2robot_architecture.png)

### 多视角几何一致性生成

单一相机视角不可避免地会遮挡关键的接触细节和空间信息。Qwen-RobotWorld 能够同时生成 2–4 路相机流——主视角、腕部视角与第三人称视角——并在所有视角间保持几何一致的物体标识和运动轨迹。训练时，多相机同步帧被空间拼接为一个整体输入，模型一次性生成全部视角；**非对称 3D RoPE** 负责空间编码，注意力层自然建立起跨视角对应关系，整个过程无需任何架构改动。这种跨视角一致性还起到了几何正则化的作用，帮助模型学习物体形状、深度关系与空间布局。

---

## 数据：具身世界知识

### EWK 数据集

![具身世界知识数据集](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/figure_dataset_visual.png)

具身世界知识（EWK）数据集围绕四个互补维度构建，分别覆盖不同来源的物理变化：

- **多构型** — 人手、7 种机器人臂构型、自车、移动智能体，涵盖 20+ 种不同机器人模型
- **多任务** — 原子操作技能、长时序组合、运动、动态/形变交互，覆盖 500+ 种动作类别
- **多场景** — 真实环境优先，仿真增强：厨房、工作间、户外环境，加上用于下游 VLA 评估的高真实感仿真
- **多视角** — 主视角、腕部视角和同步多视角流（约 160 万条数据包含 2-4 视角拼接）

<details>

<summary>查看详细数据集清单</summary>

<table><thead><tr><th>数据集</th><th>构型</th><th>视角</th><th>贡献</th></tr></thead><tbody><tr><td colspan="4">操作（约 590 万条）</td></tr><tr><td>EgoHOD, EPIC-Kitchens, Egocentric-10k</td><td>人手</td><td>第一人称</td><td>灵巧性与协调先验</td></tr><tr><td>Bridge V2, RH20T, Droid</td><td>单臂夹爪</td><td>第三人称 + 腕部</td><td>交互原语</td></tr><tr><td>Robomind, RoboCoin</td><td>单/双臂、人形</td><td>第一人称 + 第三人称</td><td>跨构型泛化</td></tr><tr><td>Agibot-World, Galaxea</td><td>单臂（夹爪 + 灵巧手）</td><td>同步第一人称 + 腕部 + 第三人称</td><td>时序与多视角一致性</td></tr><tr><td>Qwen-Aloha（内部）</td><td>双臂夹爪</td><td>头部 + 双腕</td><td>多视角抓取先验</td></tr><tr><td>ActionNet, OpenLoong</td><td>灵巧手</td><td>腕部 + 第三人称</td><td>精细灵巧性</td></tr><tr><td colspan="4">自动驾驶（约 20 万条）</td></tr><tr><td>Waymo, NVIDIA PhysicalAI-AD, Bench2Drive, Sekai</td><td>自车</td><td>环视</td><td>大尺度自运动与多智能体动态</td></tr><tr><td colspan="4">室内导航（6000+ 片段）</td></tr><tr><td>VLNVerse</td><td>移动智能体</td><td>第一人称</td><td>房间尺度空间推理</td></tr><tr><td colspan="4">人-机器人迁移</td></tr><tr><td>Scene2Robot（合成）</td><td>14 种机器人构型</td><td>多视角</td><td>跨构型视频编辑</td></tr></tbody></table>

</details>

### 动作-语言映射

构建通用世界模型的核心难题是动作表征的异质性：操作任务用关节角度，驾驶用转向指令，导航用航向向量——彼此格式不兼容，传统做法只能各建各的模型。我们提出的**动作-语言映射框架**将所有动作信号统一映射到自然语言空间，从而让 Franka 夹爪、自动驾驶车辆、导航智能体的视频都归结为同一个语言条件视频生成任务。

为保证标注质量与精度，我们设计了**五层分级标注流水线**：

1

**任务目标**高层意图——状态之间应发生什么变化

2

**动作细节**带有明确视角声明的时空轨迹

3

**物理反馈**对环境的可观测影响

4

**完整描述**用于精确预测的完整描述

5

**简洁描述**用于简短任务级指令的核心要素

训练时，两种描述以等概率随机采样，让模型既能理解详尽的轨迹描述，也能响应简短的任务级指令。

---

## 训练

训练采用\*\*“通用→专家"的渐进式策略\*\*：

<table><thead><tr><th>阶段</th><th>步骤</th><th>数据配比</th><th>目标</th></tr></thead><tbody><tr><td rowspan="2"><strong>预训练</strong></td><td>T2I / T2V / TI2V 联合训练</td><td>通用数据</td><td>建立基础视觉先验</td></tr><tr><td>人类交互</td><td>Ego4D, EPIC-Kitchen 等</td><td>抓取与工具使用先验</td></tr><tr><td rowspan="4"><strong>SFT</strong></td><td>阶段 1：单视角操作</td><td rowspan="4">具身 + 通用<br/>联合训练</td><td>核心操作物理</td></tr><tr><td>阶段 2：多视角扩展</td><td>拓宽视角覆盖</td></tr><tr><td>阶段 3：多视角拼接</td><td>跨视角几何一致性</td></tr><tr><td>阶段 4：复杂跨域任务</td><td>长时序与跨场景</td></tr></tbody></table>

预训练阶段利用通用数据和人类交互视频（Ego4D、EPIC-Kitchen）建立广泛的视觉先验。其中 T2I 任务为物体几何形态提供了稳固的锚点，其知识通过共享骨干自然迁移至视频生成。进入 SFT 阶段后，模型沿四个阶段逐步深化具身能力，同时每个 batch 都保留通用数据参与训练，确保通用能力与具身专长同步提升、互不折损。

---

## 演示

### 细粒度语言理解

在相同初始帧条件下，仅改变指令中的一个关键词，模型即可生成完全不同的视频结果。同时，模型也能执行需要长时序推理的复杂多步指令。

对比指令跟随：

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/pair_object.mp4)

左：拿起红色草莓<br>
右：拿起黄色土豆

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/pair_destination.mp4)

左：将笔放到木质托盘上<br>
右：将笔放到白纸上

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/pair_action.mp4)

左：递胶水给对方<br>
右：将胶水放入笔筒

复杂多步指令：

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/complex_peppers.mp4)

依次拿起红色和黄色甜椒，从左到右放到桌上

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/complex_blocks.mp4)

抓起黄蓝堆叠块，将其放到绿蓝堆叠块的上方

### 跨域泛化

(A) 跨构型：

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/body_single_arm.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/dual_arm2.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/body_humanoid.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/body_hand.mp4)

(B) 跨任务 × 跨环境：

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/task_supermarket.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/task_kitchen.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/task_cloth.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/task_hri.mp4)

(C) 多视角一致性：

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/mv_grasp.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/mv_handover.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/mv_shake.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/mv_bimanual.mp4)

(D) 零样本鲁棒性：

Ours

LVP

Cosmos2.5-14B

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/zs_ours_01.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/zs_lvp_01.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/zs_cosmos_01.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/zs_ours_04.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/zs_lvp_04.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/zs_cosmos_04.mp4)

### 人-机器人迁移

Scene2Robot 机制在保留人类演示（左）原始任务意图的同时，将运动轨迹适配到不同构型各自的运动方式（右）。

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/h2r_arxl5_pair.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/h2r_piper_pair.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/h2r_panda_pair.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/h2r_jaco_pair.mp4)

### 超越操作：驾驶与导航

世界模型的泛化能力不止于桌面操作，还延伸到更广阔的场景。

**自动驾驶。** 基于 Bench2Drive、NVIDIA PhysicalAI-AD、Sekai 和 Waymo 数据生成的驾驶片段，展现了连贯的场景动态与合理的车辆行为。

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/drive_bench2drive.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/drive_nvidia.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/drive_sekai.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/drive_waymo.mp4)

**室内导航。** 基于 VLNVerse 的第一人称导航片段，展示了模型在复杂室内环境中生成连贯行走视频的能力。

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/nav_1.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/nav_2.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/nav_3.mp4)

[视频](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/nav_4.mp4)

> 从桌面操作到自动驾驶，再到室内导航——Qwen-RobotWorld 证明了统一的世界模型能够突破单一构型、单一场景的局限。

---

## 性能评估

我们与通用视频生成模型（Sora2、Veo3、Wan2.6、Kling、LTX-2）及具身世界模型（Cosmos、LVP、GigaWorld、Vidar、Wow）在四个基准上进行了全面对比。

![基准雷达图概览](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/radar_figure.png)

EWMBench

4.60

具身运动保真度

DreamGen

4.952

指令跟随与物理对齐

WorldModelBench

8.99

物理推理与指令跟随

PBench

0.804

物理行为评估

<details>

<summary>EWMBench</summary>

<table><thead><tr><th>类型</th><th>模型</th><th>SceneC</th><th>HSD</th><th>Dyn</th><th>nDTW</th><th>Diversity</th><th>BLEU</th><th>CLIP</th><th>Logics</th><th>总分</th></tr></thead><tbody><tr><td rowspan="5">通用</td><td>Veo3</td><td>0.842</td><td>0.213</td><td>0.193</td><td>0.161</td><td>0.022</td><td>0.214</td><td>0.897</td><td>0.947</td><td>3.49</td></tr><tr><td>Wan2.6</td><td>0.671</td><td>0.203</td><td>0.090</td><td>0.172</td><td>0.050</td><td>0.162</td><td>0.874</td><td>1.000</td><td>3.22</td></tr><tr><td>Kling</td><td>0.821</td><td>0.327</td><td>0.182</td><td>0.342</td><td>0.017</td><td>0.259</td><td>0.901</td><td>1.000</td><td>3.85</td></tr><tr><td>LTX-2</td><td>0.785</td><td>0.208</td><td>0.128</td><td>0.244</td><td>0.012</td><td>0.143</td><td>0.887</td><td>0.500</td><td>2.91</td></tr><tr><td>Sora2</td><td>0.853</td><td>0.281</td><td>0.349</td><td>0.275</td><td>0.031</td><td>0.247</td><td>0.910</td><td>0.947</td><td>3.89</td></tr><tr><td rowspan="5">具身</td><td>Cosmos</td><td>0.796</td><td>0.250</td><td>0.205</td><td>0.253</td><td>0.080</td><td>0.123</td><td>0.846</td><td>0.733</td><td>3.29</td></tr><tr><td>GigaWorld</td><td>0.871</td><td>0.305</td><td>0.085</td><td>0.278</td><td>0.028</td><td>0.205</td><td>0.887</td><td>0.900</td><td>3.56</td></tr><tr><td>LVP</td><td>0.880</td><td>0.425</td><td>0.043</td><td>0.623</td><td>0.009</td><td>0.218</td><td>0.900</td><td>0.952</td><td>4.05</td></tr><tr><td>Vidar</td><td>0.734</td><td>0.188</td><td>0.152</td><td>0.177</td><td>0.065</td><td>0.161</td><td>0.882</td><td>0.941</td><td>3.30</td></tr><tr><td>Wow</td><td>0.887</td><td>0.249</td><td>0.053</td><td>0.257</td><td>0.027</td><td>0.193</td><td>0.900</td><td>0.952</td><td>3.52</td></tr><tr><td></td><td><strong>Ours</strong></td><td><strong>0.914</strong></td><td><strong>0.566</strong></td><td><strong>0.343</strong></td><td><strong>0.671</strong></td><td>0.011</td><td>0.208</td><td>0.883</td><td><strong>1.000</strong></td><td><strong>4.60</strong></td></tr></tbody></table>

运动保真度表现突出（HSD **0.566**），场景一致性高（**0.914**），逻辑约束满足率满分。

</details>

<details>

<summary>DreamGen Bench</summary>

| 模型 | GR1-Env PA | GR1-Env IF | GR1-Object PA | GR1-Object IF | GR1-Behavior PA | GR1-Behavior IF | 总分 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cosmos-sft | 0.709 | 0.655 | 0.775 | 0.720 | 0.649 | 0.621 | 4.129 |
| LVP | 0.810 | 0.772 | 0.745 | 0.829 | 0.713 | 0.889 | 4.758 |
| Vidar | 0.445 | 0.647 | 0.478 | 0.726 | 0.394 | 0.651 | 3.341 |
| GigaWorld | 0.621 | 0.933 | 0.500 | 0.852 | 0.426 | 0.884 | 4.216 |
| Wow | 0.793 | 0.826 | 0.755 | 0.849 | 0.809 | 0.696 | 4.728 |
| **Ours** | **0.828** | 0.793 | **0.840** | **0.878** | 0.781 | 0.832 | **4.952** |

物体级组合泛化能力突出（GR1-Object IF: **0.878**），物理对齐在所有子集上表现一致。

</details>

<details>

<summary>WorldModelBench</summary>

<table><thead><tr><th>类型</th><th>模型</th><th>指令 (0-3)</th><th>帧质量</th><th>时序</th><th>牛顿定律</th><th>质量守恒</th><th>流体</th><th>穿透</th><th>重力</th><th>物理</th><th>总分</th></tr></thead><tbody><tr><td rowspan="5">通用</td><td>Veo3</td><td>2.52</td><td>0.98</td><td>0.95</td><td>1.00</td><td>0.89</td><td>0.99</td><td>0.91</td><td>1.00</td><td>4.80</td><td>9.25</td></tr><tr><td>Wan2.6</td><td>2.50</td><td>0.99</td><td>0.95</td><td>1.00</td><td>0.89</td><td>0.99</td><td>0.94</td><td>1.00</td><td>4.83</td><td>9.27</td></tr><tr><td>Sora2</td><td>2.21</td><td>0.96</td><td>0.93</td><td>1.00</td><td>0.91</td><td>0.99</td><td>0.95</td><td>1.00</td><td>4.84</td><td>8.93</td></tr><tr><td>Kling</td><td>1.59</td><td>0.97</td><td>1.00</td><td>1.00</td><td>1.00</td><td>1.00</td><td>1.00</td><td>1.00</td><td>5.00</td><td>8.55</td></tr><tr><td>LTX-2</td><td>1.97</td><td>0.69</td><td>0.62</td><td>0.99</td><td>0.60</td><td>1.00</td><td>0.73</td><td>1.00</td><td>4.32</td><td>7.61</td></tr><tr><td rowspan="5">具身</td><td>Cosmos</td><td>2.14</td><td>1.00</td><td>0.94</td><td>1.00</td><td>0.92</td><td>1.00</td><td>0.94</td><td>1.00</td><td>4.86</td><td>8.94</td></tr><tr><td>LVP</td><td>2.01</td><td>0.89</td><td>0.91</td><td>1.00</td><td>0.93</td><td>0.99</td><td>0.95</td><td>1.00</td><td>4.87</td><td>8.67</td></tr><tr><td>GigaWorld</td><td>2.13</td><td>0.59</td><td>0.46</td><td>1.00</td><td>0.48</td><td>0.99</td><td>0.69</td><td>0.98</td><td>4.13</td><td>7.31</td></tr><tr><td>Vidar</td><td>1.62</td><td>0.54</td><td>0.45</td><td>1.00</td><td>0.56</td><td>1.00</td><td>0.85</td><td>1.00</td><td>4.40</td><td>7.01</td></tr><tr><td>Wow</td><td>2.05</td><td>0.76</td><td>0.65</td><td>1.00</td><td>0.65</td><td>0.99</td><td>0.81</td><td>1.00</td><td>4.45</td><td>7.91</td></tr><tr><td></td><td><strong>Ours</strong></td><td><strong>2.33</strong></td><td>0.87</td><td>0.85</td><td><strong>1.00</strong></td><td><strong>1.00</strong></td><td><strong>1.00</strong></td><td>0.94</td><td><strong>1.00</strong></td><td><strong>4.94</strong></td><td><strong>8.99</strong></td></tr></tbody></table>

在牛顿定律、质量守恒、流体动力学和重力方面实现**完美物理遵从（1.00）**，同时取得较强的指令跟随能力（2.33/3.0）。

</details>

<details>

<summary>PBench</summary>

<table><thead><tr><th>类型</th><th>模型</th><th>I2V-Bg</th><th>I2V-S</th><th>Aes</th><th>Img</th><th>Bg-Con</th><th>Mot</th><th>Sub-Con</th><th>O-Con</th><th>质量</th><th>领域</th><th>总分</th></tr></thead><tbody><tr><td rowspan="5">通用</td><td>Veo3</td><td>0.975</td><td>0.980</td><td>0.526</td><td>0.698</td><td>0.938</td><td>0.994</td><td>0.927</td><td>0.128</td><td>0.771</td><td>0.882</td><td><strong>0.827</strong></td></tr><tr><td>Wan2.6</td><td>0.856</td><td>0.843</td><td>0.514</td><td>0.719</td><td>0.906</td><td>0.978</td><td>0.843</td><td>0.136</td><td>0.724</td><td>0.832</td><td>0.778</td></tr><tr><td>Sora2</td><td>0.981</td><td>0.973</td><td>0.487</td><td>0.672</td><td>0.961</td><td>0.994</td><td>0.954</td><td>0.129</td><td>0.769</td><td>0.841</td><td>0.805</td></tr><tr><td>Kling</td><td>0.982</td><td>0.979</td><td>0.521</td><td>0.699</td><td>0.920</td><td>0.990</td><td>0.927</td><td>0.124</td><td>0.768</td><td>0.874</td><td>0.821</td></tr><tr><td>LTX-2</td><td>0.948</td><td>0.955</td><td>0.506</td><td>0.622</td><td>0.932</td><td>0.986</td><td>0.904</td><td>0.118</td><td>0.746</td><td>0.845</td><td>0.796</td></tr><tr><td rowspan="5">具身</td><td>LVP</td><td>0.979</td><td>0.981</td><td>0.515</td><td>0.679</td><td>0.954</td><td>0.991</td><td>0.962</td><td>0.116</td><td>0.772</td><td>0.812</td><td>0.792</td></tr><tr><td>GigaWorld</td><td>0.957</td><td>0.944</td><td>0.495</td><td>0.641</td><td>0.925</td><td>0.984</td><td>0.892</td><td>0.128</td><td>0.746</td><td>0.841</td><td>0.794</td></tr><tr><td>Wow</td><td>0.967</td><td>0.957</td><td>0.517</td><td>0.689</td><td>0.941</td><td>0.980</td><td>0.929</td><td>0.111</td><td>0.761</td><td>0.786</td><td>0.774</td></tr><tr><td>Vidar</td><td>0.935</td><td>0.922</td><td>0.501</td><td>0.573</td><td>0.912</td><td>0.982</td><td>0.863</td><td>0.120</td><td>0.726</td><td>0.810</td><td>0.768</td></tr><tr><td>Cosmos</td><td>0.974</td><td>0.973</td><td>0.470</td><td>0.663</td><td>0.940</td><td>0.989</td><td>0.931</td><td>0.160</td><td>0.763</td><td>0.840</td><td>0.802</td></tr><tr><td></td><td><strong>Ours</strong></td><td>0.956</td><td>0.943</td><td>0.455</td><td>0.649</td><td><strong>0.956</strong></td><td><strong>0.990</strong></td><td>0.933</td><td>0.124</td><td>0.751</td><td><strong>0.857</strong></td><td><strong>0.804</strong></td></tr></tbody></table>

领域理解能力突出（**0.857**），运动平滑度优异（**0.990**），体现了一致的时序连贯性。

</details>

[← 返回 Qwen-Robot Suite](https://qwen.ai/blog?id=qwen-robotsuite)

---

## 引用

如果我们的工作对您有帮助，欢迎引用。

```bibtex
@article{qwenrobot-world,
  title={Qwen-RobotWorld Technical Report: Unifying Embodied World Modeling through Language-Conditioned Video Generation},
  author={Qwen Team},
  year={2026}
}
```
