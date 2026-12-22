---
title: "Qwen-RobotWorld: Boundless Worlds for Embodied Agents"
date: 2026-06-16
source: https://qwen.ai/blog?id=qwen-robotworld
crawled: 2026-12-22
author: QwenTeam
tags: ["Release"]
---

# Qwen-RobotWorld: Boundless Worlds for Embodied Agents

[Paper](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/papers/Qwen_RobotWorld.pdf)![Qwen-RobotNav banner](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/suite/singleworld.png)![Qwen-RobotWorld](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/hero_figure.png)

Embodied intelligence requires agents to perceive, reason about, and act within physical environments. World models offer a scalable path forward — but current approaches face a fundamental tension. *General video generation models* learn rich visual priors but **lack the ability to model embodied physics**. *Domain-specific embodied models* are tailored to individual scenarios and **cannot generalize across embodiments**.

**Qwen-RobotWorld bridges this gap by treating natural language as a universal action interface.** A single instruction like *"pick up the red cup and place it on the shelf"* implicitly encodes the complete action sequence, goal state, and physical constraints — **no robot-specific control interface needed**. This allows manipulation, autonomous driving, and indoor navigation to be trained jointly, with each domain's physical knowledge reinforcing the others.

> **Language unifies the action space**: world knowledge and embodied knowledge reinforce each other within a single model, enabling **cross-scenario, cross-task physical generalization**.

---

## Key Highlights

Top-TierAcross 4 Benchmarks

20+Robot Embodiments Unified

8.6MCross-Scenario Training Pairs

1300+Manipulation Skills

- **Language-Driven Unified Action Interface** — natural language standardizes **20+ robot embodiments** and **500+ action categories** into one interface, enabling joint cross-scenario training
- **Dual-Stream Diffusion World Model** — MMDiT with **Qwen2.5-VL** as action encoder, combining deep language understanding with internalized physical world knowledge
- **Cross-Scenario Physical Generalization** — manipulation, driving, navigation, and human-to-robot transfer jointly trained under **8.6M video-text pairs**
- **Multi-View Geometrically Consistent Generation** — synchronized **2–4 camera streams** with 3D-consistent object identity and motion trajectories

---

## Model Architecture

### Dual-Stream Diffusion World Model

![Qwen-RobotWorld Architecture](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/figure_model_structure.png)

Qwen-RobotWorld adopts a dual-stream Multimodal Diffusion Transformer (MMDiT):

- **Understanding stream** processes semantic features from a frozen Qwen2.5-VL encoder, representing the language action $a_t$.
- **Generation stream** processes visual latents from a video-compatible VAE, representing the visual state $s_t$.

The two streams interact via joint attention at every layer, enabling bidirectional cross-modal fusion throughout the denoising process.

Using an MLLM as the action encoder — rather than lightweight encoders like T5 or CLIP — provides two key advantages: (1) deep language understanding accurately parses complex, compositional instructions into precise condition signals; (2) internalized world knowledge (e.g., that robot arms are rigid bodies with fixed joint constraints) implicitly constrains physically plausible transitions, preventing common failure modes like object deformation across frames.

### Scene2Robot: Human-to-Robot Transfer

**Scene2Robot** enables cross-embodiment video editing: human demonstrations are retargeted to **14 robot morphologies** via a multi-segment conditioning mechanism, where joint attention allows the generation to simultaneously attend to scene appearance and robot motion trajectory. This capability both serves as a data scaling engine during training and enables human-to-robot transfer at inference time.

![Scene2Robot Architecture](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/figure_scene2robot_architecture.png)

### Multi-View Geometrically Consistent Generation

Single-camera observation inevitably occludes critical contact and spatial details. Qwen-RobotWorld generates 2–4 synchronized camera streams — main view, wrist-mounted views, and third-person views — with geometrically consistent object identity and motion across all viewpoints. During training, synchronized frames from multiple cameras are spatially concatenated into a single input; the model generates all views simultaneously, with **asymmetric 3D RoPE** providing spatial encoding and attention layers naturally establishing cross-view correspondence — without any architectural modification. This cross-view consistency further acts as a geometric regularizer, teaching the model object shape, depth, and spatial layout.

---

## Data: Embodied World Knowledge

### EWK Dataset

![Embodied World Knowledge Dataset](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/figure_dataset_visual.png)

The Embodied World Knowledge (EWK) dataset is organized along four complementary axes, each targeting a distinct source of physical variation:

- **Multi-Embodiment** — human hands, 7 robot arm configurations, ego vehicles, mobile agents, spanning 20+ distinct robot models
- **Multi-Task** — atomic manipulation skills, long-horizon compositions, locomotion, dynamic/deformable interactions across 500+ action categories
- **Multi-Scenario** — real-world first, sim-augmented: kitchens, workshops, outdoor settings, plus photorealistic simulation for downstream VLA evaluation
- **Multi-View** — main, wrist, and synchronized multi-view streams (~1.6M of 6M embodied samples include 2–4 view concatenations)

<details>

<summary>View Detailed Dataset Inventory</summary>

<table><thead><tr><th>Dataset</th><th>Embodiment</th><th>Views</th><th>Contribution</th></tr></thead><tbody><tr><td colspan="4">Manipulation (~5.9M samples)</td></tr><tr><td>EgoHOD, EPIC-Kitchens, Egocentric-10k</td><td>Human hands</td><td>Egocentric</td><td>Dexterity &amp; coordination prior</td></tr><tr><td>Bridge V2, RH20T, Droid</td><td>Single-arm grippers</td><td>3rd-person + wrist</td><td>Interaction primitives</td></tr><tr><td>Robomind, RoboCoin</td><td>Single/dual-arm, humanoids</td><td>Ego + 3rd-person</td><td>Cross-embodiment generalization</td></tr><tr><td>Agibot-World, Galaxea</td><td>Single-arm (gripper + dexterous)</td><td>Synced ego + wrist + 3rd</td><td>Temporal &amp; multi-view consistency</td></tr><tr><td>Qwen-Aloha (internal)</td><td>Dual-arm grippers</td><td>Head + dual wrist</td><td>Multi-view grasping prior</td></tr><tr><td>ActionNet, OpenLoong</td><td>Dexterous hands</td><td>Wrist + 3rd-person</td><td>Fine-grained dexterity</td></tr><tr><td colspan="4">Autonomous Driving (~200K samples)</td></tr><tr><td>Waymo, NVIDIA PhysicalAI-AD, Bench2Drive, Sekai</td><td>Ego vehicle</td><td>Surround-view</td><td>Large-scale ego-motion &amp; multi-agent dynamics</td></tr><tr><td colspan="4">Indoor Navigation (6K+ episodes)</td></tr><tr><td>VLNVerse</td><td>Mobile agent</td><td>Egocentric</td><td>Room-scale spatial reasoning</td></tr><tr><td colspan="4">Human-to-Robot Transfer</td></tr><tr><td>Scene2Robot (synthesized)</td><td>14 robot morphologies</td><td>Multi-view</td><td>Cross-embodiment video editing</td></tr></tbody></table>

</details>

### Action-Language Mapping

The central challenge in building a universal world model is representational heterogeneity: manipulation uses joint angles, driving uses steering commands, navigation uses heading vectors — each requiring a separate model. Our **action-language mapping framework** resolves this by projecting all action signals onto a shared natural language space, so that videos from a Franka gripper, an autonomous vehicle, and a navigation agent all become instances of the same language-conditioned video generation task.

A **hierarchical five-layer annotation pipeline** ensures caption quality and precision:

1

**Task Goal**High-level intent — what should change between states

2

**Action Detail**Spatio-temporal trajectories with explicit viewpoint declaration

3

**Physical Feedback**Observable consequences on the environment

4

**Comprehensive Caption**Full description for precise prediction

5

**Concise Caption**Essential elements for brief task-level commands

During training, comprehensive and concise descriptions are sampled with equal probability, so the model handles both detailed trajectory specifications and brief task-level commands.

---

## Training

Training follows a **general-to-expert progressive curriculum**:

<table><thead><tr><th>Stage</th><th>Phase</th><th>Data Mix</th><th>Objective</th></tr></thead><tbody><tr><td rowspan="2"><strong>Pretraining</strong></td><td>T2I / T2V / TI2V joint</td><td>General data</td><td>Build foundational visual priors</td></tr><tr><td>Human interaction</td><td>Ego4D, EPIC-Kitchen, etc.</td><td>Grasping &amp; tool-use priors</td></tr><tr><td rowspan="4"><strong>SFT</strong></td><td>Phase 1: Single-view manipulation</td><td rowspan="4">Embodied + general<br/>joint training</td><td>Core manipulation physics</td></tr><tr><td>Phase 2: Multi-view expansion</td><td>Broaden viewpoint coverage</td></tr><tr><td>Phase 3: Multi-view concatenation</td><td>Cross-view geometric consistency</td></tr><tr><td>Phase 4: Complex cross-domain</td><td>Long-horizon &amp; cross-scenario</td></tr></tbody></table>

Pretraining on general data and human interaction videos (Ego4D, EPIC-Kitchen) builds broad visual priors — the T2I task specifically anchors object geometry that transfers to video generation through the shared backbone. SFT then progressively deepens embodied expertise across four phases while keeping general data in every batch, ensuring both capabilities advance together rather than trade off.

---

## Demos

### Fine-Grained Language Grounding

Given identical initial frames, the model produces qualitatively distinct videos when a single keyword differs. It also handles complex, multi-step instructions requiring long-horizon reasoning.

Contrastive Instruction Following:

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/pair_object.mp4)

L: Pick up the red strawberry<br>
R: Pick up the yellow potato

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/pair_destination.mp4)

L: Place pen on the wooden tray<br>
R: Place pen on the white paper

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/pair_action.mp4)

L: Hand glue to the person<br>
R: Place glue into the penholder

Complex Multi-Step Instructions:

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/complex_peppers.mp4)

Sequentially pick up the red and yellow bell peppers, place them on the table from left to right

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/complex_blocks.mp4)

Grab the yellow-and-blue stacked block, position it above the green-and-blue stacked block

### Cross-Domain Generalization

(A) Cross-Embodiment:

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/body_single_arm.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/dual_arm2.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/body_humanoid.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/body_hand.mp4)

(B) Cross-Task × Cross-Environment:

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/task_supermarket.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/task_kitchen.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/task_cloth.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/task_hri.mp4)

(C) Multi-View Consistency:

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/mv_grasp.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/mv_handover.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/mv_shake.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/mv_bimanual.mp4)

(D) Zero-Shot Robustness:

Ours

LVP

Cosmos2.5-14B

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/zs_ours_01.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/zs_lvp_01.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/zs_cosmos_01.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/zs_ours_04.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/zs_lvp_04.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/zs_cosmos_04.mp4)

### Human-to-Robot Transfer

The Scene2Robot mechanism preserves task intent from a human demonstration (left) while adapting motion to embodiment-specific kinematic constraints (right).

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/h2r_arxl5_pair.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/h2r_piper_pair.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/h2r_panda_pair.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/h2r_jaco_pair.mp4)

### Beyond Manipulation: Driving and Navigation

The learned world model generalizes beyond robot manipulation to broader mobility scenarios.

**Autonomous Driving.** Generated driving episodes from Bench2Drive, NVIDIA PhysicalAI-AD, Sekai, and Waymo demonstrate coherent scene dynamics and vehicle behaviors.

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/drive_bench2drive.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/drive_nvidia.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/drive_sekai.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/drive_waymo.mp4)

**Indoor Navigation.** Egocentric navigation episodes from VLNVerse show the model’s ability to simulate first-person movement through complex indoor environments.

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/nav_1.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/nav_2.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/nav_3.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/nav_4.mp4)

> From tabletop manipulation to autonomous driving and indoor navigation — Qwen-RobotWorld demonstrates that a unified world model can generalize beyond a single morphology or scenario family.

---

## Performance

We evaluate against general video generation models (Sora2, Veo3, Wan2.6, Kling, LTX-2) and embodied world models (Cosmos, LVP, GigaWorld, Vidar, Wow) across four benchmarks.

![Benchmark Radar Overview](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotworld/radar_figure.png)

EWMBench

4.60

Embodied motion fidelity

DreamGen

4.952

Instruction following & physics alignment

WorldModelBench

8.99

Physical reasoning & instruction following

PBench

0.804

Physical behavior evaluation

<details>

<summary>EWMBench</summary>

<table><thead><tr><th>Type</th><th>Model</th><th>SceneC</th><th>HSD</th><th>Dyn</th><th>nDTW</th><th>Diversity</th><th>BLEU</th><th>CLIP</th><th>Logics</th><th>Overall</th></tr></thead><tbody><tr><td rowspan="5">General</td><td>Veo3</td><td>0.842</td><td>0.213</td><td>0.193</td><td>0.161</td><td>0.022</td><td>0.214</td><td>0.897</td><td>0.947</td><td>3.49</td></tr><tr><td>Wan2.6</td><td>0.671</td><td>0.203</td><td>0.090</td><td>0.172</td><td>0.050</td><td>0.162</td><td>0.874</td><td>1.000</td><td>3.22</td></tr><tr><td>Kling</td><td>0.821</td><td>0.327</td><td>0.182</td><td>0.342</td><td>0.017</td><td>0.259</td><td>0.901</td><td>1.000</td><td>3.85</td></tr><tr><td>LTX-2</td><td>0.785</td><td>0.208</td><td>0.128</td><td>0.244</td><td>0.012</td><td>0.143</td><td>0.887</td><td>0.500</td><td>2.91</td></tr><tr><td>Sora2</td><td>0.853</td><td>0.281</td><td>0.349</td><td>0.275</td><td>0.031</td><td>0.247</td><td>0.910</td><td>0.947</td><td>3.89</td></tr><tr><td rowspan="5">Embodied</td><td>Cosmos</td><td>0.796</td><td>0.250</td><td>0.205</td><td>0.253</td><td>0.080</td><td>0.123</td><td>0.846</td><td>0.733</td><td>3.29</td></tr><tr><td>GigaWorld</td><td>0.871</td><td>0.305</td><td>0.085</td><td>0.278</td><td>0.028</td><td>0.205</td><td>0.887</td><td>0.900</td><td>3.56</td></tr><tr><td>LVP</td><td>0.880</td><td>0.425</td><td>0.043</td><td>0.623</td><td>0.009</td><td>0.218</td><td>0.900</td><td>0.952</td><td>4.05</td></tr><tr><td>Vidar</td><td>0.734</td><td>0.188</td><td>0.152</td><td>0.177</td><td>0.065</td><td>0.161</td><td>0.882</td><td>0.941</td><td>3.30</td></tr><tr><td>Wow</td><td>0.887</td><td>0.249</td><td>0.053</td><td>0.257</td><td>0.027</td><td>0.193</td><td>0.900</td><td>0.952</td><td>3.52</td></tr><tr><td></td><td><strong>Ours</strong></td><td><strong>0.914</strong></td><td><strong>0.566</strong></td><td><strong>0.343</strong></td><td><strong>0.671</strong></td><td>0.011</td><td>0.208</td><td>0.883</td><td><strong>1.000</strong></td><td><strong>4.60</strong></td></tr></tbody></table>

Strong motion fidelity (HSD **0.566**), high scene consistency (**0.914**), and perfect logic constraint satisfaction.

</details>

<details>

<summary>DreamGen Bench</summary>

| Model | GR1-Env PA | GR1-Env IF | GR1-Object PA | GR1-Object IF | GR1-Behavior PA | GR1-Behavior IF | Total |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cosmos-sft | 0.709 | 0.655 | 0.775 | 0.720 | 0.649 | 0.621 | 4.129 |
| LVP | 0.810 | 0.772 | 0.745 | 0.829 | 0.713 | 0.889 | 4.758 |
| Vidar | 0.445 | 0.647 | 0.478 | 0.726 | 0.394 | 0.651 | 3.341 |
| GigaWorld | 0.621 | 0.933 | 0.500 | 0.852 | 0.426 | 0.884 | 4.216 |
| Wow | 0.793 | 0.826 | 0.755 | 0.849 | 0.809 | 0.696 | 4.728 |
| **Ours** | **0.828** | 0.793 | **0.840** | **0.878** | 0.781 | 0.832 | **4.952** |

Strong object-level compositional generalization (GR1-Object IF: **0.878**), with consistent physics alignment across all subsets.

</details>

<details>

<summary>WorldModelBench</summary>

<table><thead><tr><th>Type</th><th>Model</th><th>Instr. (0-3)</th><th>Frame</th><th>Temp</th><th>Newton</th><th>Mass</th><th>Fluid</th><th>Penetr.</th><th>Grav.</th><th>Phys.</th><th>Total</th></tr></thead><tbody><tr><td rowspan="5">General</td><td>Veo3</td><td>2.52</td><td>0.98</td><td>0.95</td><td>1.00</td><td>0.89</td><td>0.99</td><td>0.91</td><td>1.00</td><td>4.80</td><td>9.25</td></tr><tr><td>Wan2.6</td><td>2.50</td><td>0.99</td><td>0.95</td><td>1.00</td><td>0.89</td><td>0.99</td><td>0.94</td><td>1.00</td><td>4.83</td><td>9.27</td></tr><tr><td>Sora2</td><td>2.21</td><td>0.96</td><td>0.93</td><td>1.00</td><td>0.91</td><td>0.99</td><td>0.95</td><td>1.00</td><td>4.84</td><td>8.93</td></tr><tr><td>Kling</td><td>1.59</td><td>0.97</td><td>1.00</td><td>1.00</td><td>1.00</td><td>1.00</td><td>1.00</td><td>1.00</td><td>5.00</td><td>8.55</td></tr><tr><td>LTX-2</td><td>1.97</td><td>0.69</td><td>0.62</td><td>0.99</td><td>0.60</td><td>1.00</td><td>0.73</td><td>1.00</td><td>4.32</td><td>7.61</td></tr><tr><td rowspan="5">Embodied</td><td>Cosmos</td><td>2.14</td><td>1.00</td><td>0.94</td><td>1.00</td><td>0.92</td><td>1.00</td><td>0.94</td><td>1.00</td><td>4.86</td><td>8.94</td></tr><tr><td>LVP</td><td>2.01</td><td>0.89</td><td>0.91</td><td>1.00</td><td>0.93</td><td>0.99</td><td>0.95</td><td>1.00</td><td>4.87</td><td>8.67</td></tr><tr><td>GigaWorld</td><td>2.13</td><td>0.59</td><td>0.46</td><td>1.00</td><td>0.48</td><td>0.99</td><td>0.69</td><td>0.98</td><td>4.13</td><td>7.31</td></tr><tr><td>Vidar</td><td>1.62</td><td>0.54</td><td>0.45</td><td>1.00</td><td>0.56</td><td>1.00</td><td>0.85</td><td>1.00</td><td>4.40</td><td>7.01</td></tr><tr><td>Wow</td><td>2.05</td><td>0.76</td><td>0.65</td><td>1.00</td><td>0.65</td><td>0.99</td><td>0.81</td><td>1.00</td><td>4.45</td><td>7.91</td></tr><tr><td></td><td><strong>Ours</strong></td><td><strong>2.33</strong></td><td>0.87</td><td>0.85</td><td><strong>1.00</strong></td><td><strong>1.00</strong></td><td><strong>1.00</strong></td><td>0.94</td><td><strong>1.00</strong></td><td><strong>4.94</strong></td><td><strong>8.99</strong></td></tr></tbody></table>

**Perfect physics adherence (1.00)** across Newton's laws, mass conservation, fluid dynamics, and gravity, with strong instruction following (2.33/3.0).

</details>

<details>

<summary>PBench</summary>

<table><thead><tr><th>Type</th><th>Model</th><th>I2V-Bg</th><th>I2V-S</th><th>Aes</th><th>Img</th><th>Bg-Con</th><th>Mot</th><th>Sub-Con</th><th>O-Con</th><th>Quality</th><th>Domain</th><th>Overall</th></tr></thead><tbody><tr><td rowspan="5">General</td><td>Veo3</td><td>0.975</td><td>0.980</td><td>0.526</td><td>0.698</td><td>0.938</td><td>0.994</td><td>0.927</td><td>0.128</td><td>0.771</td><td>0.882</td><td><strong>0.827</strong></td></tr><tr><td>Wan2.6</td><td>0.856</td><td>0.843</td><td>0.514</td><td>0.719</td><td>0.906</td><td>0.978</td><td>0.843</td><td>0.136</td><td>0.724</td><td>0.832</td><td>0.778</td></tr><tr><td>Sora2</td><td>0.981</td><td>0.973</td><td>0.487</td><td>0.672</td><td>0.961</td><td>0.994</td><td>0.954</td><td>0.129</td><td>0.769</td><td>0.841</td><td>0.805</td></tr><tr><td>Kling</td><td>0.982</td><td>0.979</td><td>0.521</td><td>0.699</td><td>0.920</td><td>0.990</td><td>0.927</td><td>0.124</td><td>0.768</td><td>0.874</td><td>0.821</td></tr><tr><td>LTX-2</td><td>0.948</td><td>0.955</td><td>0.506</td><td>0.622</td><td>0.932</td><td>0.986</td><td>0.904</td><td>0.118</td><td>0.746</td><td>0.845</td><td>0.796</td></tr><tr><td rowspan="5">Embodied</td><td>LVP</td><td>0.979</td><td>0.981</td><td>0.515</td><td>0.679</td><td>0.954</td><td>0.991</td><td>0.962</td><td>0.116</td><td>0.772</td><td>0.812</td><td>0.792</td></tr><tr><td>GigaWorld</td><td>0.957</td><td>0.944</td><td>0.495</td><td>0.641</td><td>0.925</td><td>0.984</td><td>0.892</td><td>0.128</td><td>0.746</td><td>0.841</td><td>0.794</td></tr><tr><td>Wow</td><td>0.967</td><td>0.957</td><td>0.517</td><td>0.689</td><td>0.941</td><td>0.980</td><td>0.929</td><td>0.111</td><td>0.761</td><td>0.786</td><td>0.774</td></tr><tr><td>Vidar</td><td>0.935</td><td>0.922</td><td>0.501</td><td>0.573</td><td>0.912</td><td>0.982</td><td>0.863</td><td>0.120</td><td>0.726</td><td>0.810</td><td>0.768</td></tr><tr><td>Cosmos</td><td>0.974</td><td>0.973</td><td>0.470</td><td>0.663</td><td>0.940</td><td>0.989</td><td>0.931</td><td>0.160</td><td>0.763</td><td>0.840</td><td>0.802</td></tr><tr><td></td><td><strong>Ours</strong></td><td>0.956</td><td>0.943</td><td>0.455</td><td>0.649</td><td><strong>0.956</strong></td><td><strong>0.990</strong></td><td>0.933</td><td>0.124</td><td>0.751</td><td><strong>0.857</strong></td><td><strong>0.804</strong></td></tr></tbody></table>

Strong domain understanding (**0.857**) and motion smoothness (**0.990**), reflecting consistent temporal coherence across physical scenarios.

</details>

[← Back to Qwen-Robot Suite](https://qwen.ai/blog?id=qwen-robotsuite)

---

## Citation

If you find our work helpful, feel free to give us a cite.

```bibtex
@article{qwenrobot-world,
  title={Qwen-RobotWorld Technical Report: Unifying Embodied World Modeling through Language-Conditioned Video Generation},
  author={Qwen Team},
  year={2026}
}
```
