---
title: "Qwen-RobotManip: Alignment Unlocks Scale for Robotic Manipulation Foundation Models"
date: 2026-06-16
source: https://qwen.ai/blog?id=qwen-robotmanip
crawled: 2026-12-22
author: QwenTeam
tags: ["Release"]
---

# Qwen-RobotManip: Alignment Unlocks Scale for Robotic Manipulation Foundation Models

[GitHub](https://github.com/QwenLM/Qwen-RobotManip)
[Paper](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/papers/Qwen_RobotManip.pdf)

![Qwen-RobotNav banner](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/banner/banner-manip.png)

**Qwen-Omni × Qwen-RobotManip** — Qwen-Omni observes the scene, randomly proposes manipulation tasks via speech, and judges execution in real time. Each video shows Qwen-RobotManip completing tasks on the fly with **no pre-defined task list**, demonstrating open-ended instruction following and generalization.

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_omni_vla_demo_1.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_omni_vla_demo_2.mp4)

Qwen-RobotManip is validated across various real-robot platforms and tasks, demonstrating strong generalization to **novel scenes, unseen language instructions, and cross-embodiment transfer**.

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_pr1.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_pr2.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_pr3.mp4)

<details>

<summary>View Real-World Evaluation Gallery</summary>

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_fold_clothes_1.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_fold_clothes_3.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_fold_clothes_4.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_fold_clothes_5.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_make_hamburger.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_make_hamburger.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_pour_plums_in_bottle_close_cap_shake_bottle_1.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_pour_plums_in_bottle_close_cap_shake_bottle_2.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_arrange_flowers_1.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_arrange_flowers_2.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_remove_flowers_from_vase.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_remove_red_flower_from_vase.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_put_socks_left_basket_clothes_right_basket_1.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_put_socks_right_basket_clothes_left_basket_1.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_fold_the_towel_2.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_pick_yogurt_onto_rubiks_cube.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_pick_the_tissue_trash_into_the_blue_bag.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_pick_the_blue_bag_into_the_left_basket.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_pick_the_knife_into_the_green_bowl.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_pick_the_knife_into_the_left_purple_bowl.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_pick_the_spoon_into_the_purple_bowl_1.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_pick_the_spoon_into_the_purple_bowl_2.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_pick_the_straw_into_the_cup.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_pick_the_little_usb_flash_disk_into_the_pink_bowl.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_pick_up_the_pink_bowl_then_place_the_melon_into_th.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_stack_a_pink_bowl_onto_another_pink_bowl.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_stack_the_green_bowl_onto_the_pink_bowl.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_stack_the_purple_bowl_onto_the_green_bowl.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_clean_up_the_table_1.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_clean_up_the_table_2.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_insert_the_purple_disc_into_the_purple_slot_2.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_pick_the_banana_into_the_bowl.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_open_the_drawer_pick_up_the_carrot_block_place_it.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_open_the_drawer_pick_up_the_yellow_block_place_it.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_pick_the_carrot_into_the_pink_bowl.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_pick_the_purple_block_into_the_green_bowl.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_pick_the_black_pen_into_the_pen_cup.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_pick_the_blue_pen_into_the_pen_cup.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_pick_the_red_pen_into_the_pen_cup.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_cobotmagic_stack_the_blue_block_on_top_of_the_red_block_and_t.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_arx_fold_the_towel_into_a_small_square_1.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_arx_put_all_the_fruits_into_the_basket_1.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_arx_put_the_building_blocks_into_the_right_drawer.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_arx_unscrew_the_cap.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_arx_crossemb_put_all_the_fruits_into_the_pink_plate_1.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_arx_crossemb_put_all_the_paper_balls_into_the_bucket_1.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_arx_crossemb_stack_the_brown_blocks_1.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_arx_crossemb_stack_the_pink_plates_1.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_arrange_flowers.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_arrange_fruits_in_basket.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_arrange_paper_cups.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_clean_dining_table.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_fold_dishcloth.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_hang_toothbrush_cup.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_make_vegetarian_sandwich.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_move_objects_into_box.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_place_shoes_on_rack.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_plug_in_network_cable.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_pour_fries_into_plate.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_put_pen_into_pencil_case.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_scan_QR_code.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_set_the_plates.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_sort_electronic_products.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_stack_bowls.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_stack_color_blocks.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_sweep_the_rubbish.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_turn_on_faucet.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/real_robochallenge_turn_on_light_switch.mp4)

</details>

![Qwen-RobotManip Main Image](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotmanip/images/teaser_v3.png)

Foundation models in language and multimodality have achieved remarkable generalization because heterogeneous data sources can be aligned under a unified formulation, and abundant low-cost internet data allows diverse training signals to reinforce one another at scale. But can this scaling recipe be applied to robotic manipulation?

This is challenging. Unlike text or images, manipulation data is heterogeneous by nature, expensive to collect, and narrow in diversity. Aligning representations across different robot embodiments, sensors, and task domains while simultaneously scaling the data has remained an open problem.

**Qwen-RobotManip** is a generalizable Vision-Language-Action (VLA) foundation model built upon Qwen-VL. It introduces a unified alignment framework across the representation, motion, and behavioral dimensions of manipulation, making large-scale multi-source training coherent rather than conflicting. Using **only open-source** robotic manipulation datasets and human demonstration videos without any proprietary data collection, Qwen-RobotManip constructs a **~38,100 hours** pretraining corpus and already exhibits emergent generalization capabilities.

> Without unified cross-embodiment alignment, scaling data produces conflicts; without data diversity, alignment alone cannot generalize. Alignment and scale are tightly coupled prerequisites for robotic foundation models.

---

## Key Highlights

Alignment

Representation · Motion · Behavior<br>
Three-Dimensional Alignment

Open-Source Data Only

>38K Hours of Manipulation Data<br>
Across 15 Embodiments

Dominant

OOD Generalization<br>
Across All Benchmarks

#1

RoboChallenge Table30 v1 Generalist Track<br>
Sweeping Top 2, 20% Ahead of 3rd Place

- **Unified Cross-Embodiment Alignment Framework** — a unified 80-dimensional state-action representation accommodates diverse embodiments, camera-frame end-effector delta poses make visually similar motions numerically proximate, and in-context policy adaptation reads execution history as an implicit embodiment identifier — together enabling consistent signal extraction across embodiments
- **Human-to-Robot Synthesis at Scale** — a pipeline converting 1,933h of egocentric human video into 24,808h of robot demonstrations across 15 embodiments via action retargeting, hand removal and inpainting, simulated rendering, and depth-guided compositing, coupled with a multi-stage curation pipeline ensuring data quality
- **OOD Generalization:** LIBERO-Plus 91.4% (+7.0 over π0.5), RoboTwin-C2R Hard 69.4% (+21.5 over π0.5), RoboCasa365 Composite-Unseen 14.9% (3× next best), EBench 45.6% (+18.5 over next best); RoboTwin-IF 72.0% (+22.4 over π0.5) confirming genuine language-conditioned control; 3× next best on RoboTwin-XE showing zero-shot cross-embodiment transfer
- **Strong Real-World Performance:** #1 on RoboChallenge Table30 v1 generalist track with 45% SR, sweeping top 2 and leading 3rd place by 20%; validated on real-robot platforms with 2× prior SOTA on in-domain and OOD tasks, few-shot adaptation, and cross-embodiment skill transfer

---

## Scaling Manipulation Data

### Human-to-Robot Data Synthesis

![Human-to-Robot Data Synthesis Pipeline](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotmanip/images/h2r_pipeline.png)

Robot manipulation data is scarce and expensive to collect. We introduce a Human-to-Robot synthesis pipeline that converts egocentric human manipulation videos into robot demonstrations across **15 robot embodiments** via human-to-robot retargeting, hand removal and inpainting, and depth-guided robot compositing.

### Data Sources

The resulting pretraining corpus totals over **38,100 hours** from three complementary sources:

- **Robot data (~11,420h):** Open-source robotic datasets covering single-arm, dual-arm, and mobile manipulation.
- **Egocentric human data (~1,933h):** Human manipulation videos collected from open-world environments, providing rich object-interaction and scene priors.
- **Human-to-Robot synthesized data (~24,808h):** Generated from the egocentric data above across 15 robot platforms, serving as the primary scaling engine.

### Data Curation

![Multi-Stage Data Curation Pipeline](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotmanip/images/data_preprocess.png)

We design a multi-stage curation pipeline to ensure VLA training data quality and annotation correctness. Five state-action filtering stages remove noisy actions, fix temporal misalignment, and verify kinematic consistency. Three cross-modal checks then validate that language instructions match the video content, that visual observations agree with recorded robot states, and that video frames are free of corruption.

---

## Qwen-RobotManip Model Design

![Qwen-RobotManip Architecture Overview](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotmanip/images/method_v2.png)

Qwen-RobotManip couples a Qwen3.5-4B vision-language backbone with a flow-matching Diffusion Transformer (DiT) action head. Three design choices enable coherent cross-embodiment training:

- **Canonical State-Action Representation.** All robot states and actions are mapped to a unified 80-dimensional vector covering single-arm, dual-arm, dexterous hand, and mobile base configurations. A per-dimension binary mask ensures gradients flow only through populated slots, ensuring different embodiments share the same representation without conflict.
- **Camera-Frame Delta Pose.** End-effector actions are expressed as deltas in the camera coordinate frame rather than the robot base frame, making visually similar actions numerically proximate across embodiments. Camera extrinsics are injected via Camera Positional Encoding (CaPE) in the cross-attention layers, while intrinsics are encoded into visual tokens for field-of-view awareness. The DiT is further conditioned on end-effector type embeddings for embodiment-aware action denoising.
- **In-Context Policy Adaptation.** The model conditions action prediction on a structured embodiment prompt (specifying robot platform, execution speed, and FPS) together with a historical observation-action chunk, enabling on-the-fly adaptation to different embodiments and behavior patterns. A stochastic context sampling strategy during training prevents action-copy shortcuts and forces genuine policy learning.

<br>

**Training.** Pre-training uses dual-stream co-training with a VLA stream (robot manipulation data) and a VLM stream (vision-language understanding data) at a 9:1 ratio. Post-training adopts generalist SFT on all demonstration data collected for each benchmark. We propose co-training with VL data and VLA data during post-training, which further improves OOD instruction following and generalization.

---

## Evaluation

![Evaluation Settings Overview](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotmanip/images/eval_setting_overall.png)

Qwen-RobotManip is evaluated across 500+ simulation tasks and 80+ real-world tasks spanning various robot embodiments.

### Why OOD Evaluation Matters

![Standard Benchmarks Cannot Distinguish Pretrained from Scratch Models](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotmanip/images/iid_diagnostic.png)

A critical finding in our experiments: **standard benchmarks systematically fail to capture the quality of pretraining**.
On in-distribution benchmarks like LIBERO and RoboTwin, models trained from scratch without any large-scale robot pretraining achieve performance comparable to previous SOTA pretrained models. Strong IID scores do not indicate genuine generalization; they can be achieved through pattern matching alone.

The separation only becomes visible under out-of-distribution evaluation: novel scenes and task variations, following unseen instructions, and cross-embodiment transfer. This is why Qwen-RobotManip adopts OOD benchmarks as the north star for evaluating robotic foundation models.

### In-Distribution Results

On standard benchmarks, Qwen-RobotManip matches or exceeds previous SOTA.

| Model | LIBERO | RT-Easy | RT-Hard |
| --- | --- | --- | --- |
| $\pi_{0}$ | 94.4 | 65.9 | 58.4 |
| $\pi_{0.5}$ | 97.6 | 82.7 | 76.8 |
| StarVLA | 98.0 | 85.7 | 87.3 |
| Abot-M0 | 98.6 | 86.1 | 85.1 |
| Being-H0.7 | **99.2** | 90.2 | 89.6 |
| Qwen-RobotManip-scratch | 98.2 | 88.7 | 88.4 |
| **Qwen-RobotManip** | 99.1 | 93.4 | 92.5 |
| **Qwen-RobotManip-Context** | **99.2** | **93.7** | **94.0** |

### Out-of-Distribution Generalization

![OOD Generalization Summary](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotmanip/images/ood_summary.png)

Qwen-RobotManip substantially outperforms all previous models across three OOD generalization axes: task and scene variations, instruction following, and cross-embodiment transfer.

<details>

<summary>Detailed Analysis per Benchmark</summary>

**LIBERO-Plus** — OOD robustness evaluation under 7 perturbation dimensions (camera, robot, language, lighting, background, noise, layout):

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_liberoplus_libero_10.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_liberoplus_libero_goal.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_liberoplus_libero_object.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_liberoplus_libero_spatial.mp4)

| Model | Camera | Robot | Language | Light | Background | Noise | Layout | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $\pi_{0}$ | 13.8 | 6.0 | 58.8 | 85.0 | 81.4 | 79.0 | 68.9 | 53.6 |
| $\pi_{0.5}$ | 78.4 | 73.6 | 80.8 | 96.2 | 94.1 | 89.0 | 84.5 | 84.4 |
| StarVLA | 52.5 | 49.8 | **88.5** | 95.7 | 95.7 | 73.0 | 76.9 | 74.1 |
| Abot-M0 | 60.4 | 67.9 | 86.4 | 96.2 | 91.6 | 86.4 | 82.6 | 80.5 |
| Being-H0.7 | 82.0 | 59.0 | 82.8 | 97.8 | 90.0 | 93.5 | **88.5** | 84.8 |
| **Qwen-RobotManip** | 87.2 | 75.5 | 85.6 | 96.6 | 97.7 | 97.7 | 87.3 | 89.0 |
| **Qwen-RobotManip-Context** | **89.9** | **83.9** | 86.5 | **98.6** | **99.9** | **97.9** | 87.5 | **91.4** |

Qwen-RobotManip achieves **89.0%** and Qwen-RobotManip-Context achieves **91.4%** overall. The per-dimension breakdown shows that Camera and Robot perturbations benefit most from large-scale robot data pretraining, while Language and Light robustness is already provided by the VLM backbone.

**RoboTwin-Clean2Rand** — Models are fine-tuned on the Clean dataset and tested under progressive environmental randomizations:

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_robotwin_hard_stack_blocks_three.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_robotwin_hard_press_stapler.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_robotwin_hard_place_burger_fries.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_robotwin_hard_shake_bottle.mp4)

| Model | Easy | Background | Light | Clutter | Height | Hard |
| --- | --- | --- | --- | --- | --- | --- |
| StarVLA | 58.1 | 27.1 | 50.9 | 24.2 | 48.4 | 10.6 |
| GR00T-N1.7 | 43.6 | 40.4 | 41.9 | 27.1 | 39.0 | 20.7 |
| $\pi_{0.5}$ | 73.1 | 67.0 | 69.2 | 57.9 | 67.6 | 47.9 |
| **Qwen-RobotManip** | 73.2 | 74.6 | 68.4 | 61.3 | 71.0 | 62.6 |
| **Qwen-RobotManip-Context** | **84.7** | **82.4** | **84.2** | **75.4** | **79.5** | **69.4** |

Qwen-RobotManip achieves the highest Hard success rate (**62.6%**), retaining ~86% of its Easy performance compared to 66% for $\pi_{0.5}$ and under 30% for models without pretraining. Qwen-RobotManip-Context further achieves **69.4%** on Hard, demonstrating the effectiveness of in-context policy adaptation.

**RoboCasa365** — Evaluation across atomic and long-horizon manipulation in diverse kitchen environments:

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_robocasa_1.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_robocasa_2.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_robocasa_3.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_robocasa_4.mp4)

| Model | Atomic | Composite-Seen | Composite-Unseen | Total |
| --- | --- | --- | --- | --- |
| $\pi_{0}$ | 36.3 | 5.2 | 0.7 | 15.0 |
| $\pi_{0.5}$ | 39.6 | 7.1 | 1.2 | 16.9 |
| GR00T-N1.5 | 50.7 | 14.8 | 2.7 | 23.9 |
| RLDX-1 | 63.0 | **27.5** | 5.4 | 33.2 |
| **Qwen-RobotManip** | **68.6** | 20.1 | **14.9** | **35.9** |
| **Qwen-RobotManip-Context** | 63.9 | 22.6 | 11.2 | 33.8 |

On Composite-Unseen, which requires completing long-horizon tasks in OOD scenes, Qwen-RobotManip achieves **14.9%**, nearly 3× the next-best model (5.4%).

**EBench** — Mobile manipulation across tabletop, pick-and-place, and long-horizon tasks:

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_ebench_simplepnp_apple_to_fruit_bowl.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_ebench_simplepnp_teacup_to_saucer_teapot_to_tray.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_ebench_longhorizon_make_sandwich.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_ebench_longhorizon_microwave.mp4)

<table><thead><tr><th rowspan="2">Model</th><th colspan="2">TableTop</th><th colspan="2">SimplePnP</th><th colspan="2">LongHorizon</th><th colspan="2">Overall</th></tr><tr><th>SR</th><th>Score</th><th>SR</th><th>Score</th><th>SR</th><th>Score</th><th>SR</th><th>Score</th></tr></thead><tbody><tr><td>π₀</td><td>15.7</td><td>30</td><td>35.0</td><td>39</td><td>17.0</td><td>41</td><td>23.6</td><td>37</td></tr><tr><td>π₀.₅</td><td>12.9</td><td>32</td><td>45.0</td><td>50</td><td>18.1</td><td>39</td><td>27.1</td><td>41</td></tr><tr><td>X-VLA</td><td>8.6</td><td>24</td><td>50.0</td><td>54</td><td>6.2</td><td>25</td><td>23.7</td><td>36</td></tr><tr><td>InternVLA-A1</td><td>4.3</td><td>11</td><td>43.0</td><td>47</td><td>17.9</td><td>46</td><td>23.9</td><td>36</td></tr><tr><td>Qwen-RobotManip</td><td>50.0</td><td>70</td><td>56.5</td><td>60</td><td>29.9</td><td>55</td><td>45.6</td><td>60</td></tr><tr><td>Qwen-RobotManip-Context</td><td>49.3</td><td>56</td><td>55.0</td><td>66</td><td>26.6</td><td>55</td><td>43.6</td><td>59</td></tr></tbody></table>

Qwen-RobotManip achieves **45.6%** overall SR and a composite score of **60**, outperforming $\pi_{0.5}$ (27.1% / 41) and all other baselines by a large margin across every split.

**RoboTwin-IF** — Instruction following with held-out unseen instruction templates:

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_robotwin_if_instructed_tabletop.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_robotwin_if_instructed_stapler.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_robotwin_if_instructed_mic_drawer.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_robotwin_if_pick_diverse_object.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_robotwin_if_place_relative.mp4)

| Model | Pick-Diverse | Place-Rel. | Ope.-Mic-Dr. | Ope.-Stapler | Ope.-Table | Average |
| --- | --- | --- | --- | --- | --- | --- |
| StarVLA | 11 | 13 | 0 | 49 | 74 | 29.4 |
| GR00T-N1.7 | 20 | 17 | 0 | 14 | 32 | 16.6 |
| $\pi_{0.5}$ | 44 | 20 | 15 | **92** | 66 | 49.6 |
| **Qwen-RobotManip** | **79** | 57 | **42** | 90 | **93** | **72.2** |
| **Qwen-RobotManip-Context** | 77 | **71** | 33 | 89 | 90 | 72.0 |

Qwen-RobotManip achieves **72.2%** average, a +22.6 point lead over $\pi_{0.5}$. The largest gains appear on tasks where the instruction must be parsed to select the correct action among multiple plausible alternatives, confirming genuine language-conditioned control.

**Zero-Shot Cross-Embodiment** — Trained on AgileX ALOHA data only, evaluated on unseen robot embodiments on our RoboTwin-XE benchmark:

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_crossemb_arx.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_crossemb_ur.mp4)

[Video](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/selected/sim_crossemb_franka.mp4)

| Model | ARX | UR5 | Franka | Total |
| --- | --- | --- | --- | --- |
| $\pi_{0.5}$ (joint) | 24.6 | 2.2 | 0.9 | 9.2 |
| $\pi_{0.5}$ (eef) | 11.5 | 10.0 | 1.1 | 7.5 |
| Qwen-RobotManip (joint) | 37.6 | 4.1 | 1.8 | 14.5 |
| **Qwen-RobotManip (eef)** | **42.9** | **22.8** | **5.9** | **23.9** |

Camera-frame EEF representation dramatically improves zero-shot transfer by abstracting away morphological differences. Qwen-RobotManip (eef) reaches **23.9%** overall, 3.2× $\pi_{0.5}$ (eef) at 7.5%.

</details>

### Data Scaling: Alignment Enables Scale

![Downstream performance on RoboTwin-C2R after fine-tuning models pre-trained with varied data percentages and action representations](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotmanip/images/scaling_downstream.png)

An important finding: only models with unified cross-embodiment representations exhibit clean log-linear data scaling behavior. Without the alignment framework (UnifiedSpace + UnifiedEEF), adding more data produces erratic or flat scaling curves. This confirms that **alignment is the prerequisite for scale**, not the other way around.

---

## Real-World Experiments

### Generalization to Novel Scenes and Instructions

![Real-World CobotMagic ALOHA Evaluation](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotmanip/images/real-world-cobotmagic-setup.png)

**In-domain evaluation** across 7 tasks spanning basic pick-and-place, deformable object handling, and precision assembly:

| Task | $\pi_{0.5}$ | StarVLA | **Ours** |
| --- | --- | --- | --- |
| table-cleanup | 4/5 | 0/5 | **5/5** |
| three-bowl-stacking | 5/5 | 4/5 | **5/5** |
| melon-in-bowl | 2/5 | 0/5 | **5/5** |
| towel-folding | 4/5 | 3/5 | 4/5 |
| block-in-drawer | 0/5 | 0/5 | **5/5** |
| yellow-disc-insertion | 0/5 | 0/5 | **2/5** |
| three-block-stacking | 0/5 | 0/5 | **5/5** |
| **Average** | **42.9%** | **20.0%** | **88.6%** |

**Out-of-domain evaluation** with distribution shifts in visual scenes, objects, and instructions:

| Task | OOD Factors | $\pi_{0.5}$ | StarVLA | **Ours** |
| --- | --- | --- | --- | --- |
| target-object-in-basket | cluttered bg, unseen objects | 8/10 | 0/10 | **10/10** |
| left-right-bowl-stacking | cluttered bg, left-right reference | 1/10 | 0/10 | **10/10** |
| tool-on-towel | unseen small objects, distractors | 0/10 | 0/10 | **6/10** |
| banana-on-towel | dynamic lighting (disco light) | 6/10 | 0/10 | **9/10** |
| **Average** |  | **37.5%** | **0.0%** | **87.5%** |

Qwen-RobotManip achieves **88.6%** in-domain and **87.5%** OOD success, substantially outperforming $\pi_{0.5}$ (42.9% / 37.5%) and StarVLA (20.0% / 0.0%).

### Data-Efficient Skill Transfer Across Embodiments

![ARX ALOHA Evaluation Setup](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotmanip/images/arx_evaluation_setup.png)

**Few-shot adaptation.** All methods are jointly finetuned on only 130 teleoperated demonstrations across 5 tasks. Qwen-RobotManip outperforms both baselines on 4 of 5 tasks:

| Task | Sub-step | StarVLA | $\pi_{0.5}$ | **Ours** |
| --- | --- | --- | --- | --- |
| Put Fruits | Place 1 / 2 / 3 | 3/1/0 | 9/5/2 | **9/5/3** |
|  | *Avg. success* | *13.3%* | *53.3%* | ***56.7%*** |
| Put Blocks | Open / Place1 / Place2 / Close | 1/1/0/0 | 4/2/2/2 | **5/4/3/3** |
|  | *Avg. success* | *5.0%* | *25.0%* | ***37.5%*** |
| Fold Towel | Fold 1 / Fold 2 | 0/0 | 3/1 | **3/3** |
|  | *Avg. success* | *0.0%* | *20.0%* | ***30.0%*** |
| Insert Screw | Handover / Insert | 0/0 | 2/0 | 2/0 |
|  | *Avg. success* | *0.0%* | *10.0%* | *10.0%* |
| Unscrew Cap | Grasp / Unscrew / Place | 4/0/0 | 9/2/1 | **9/4/3** |
|  | *Avg. success* | *13.3%* | *40.0%* | ***53.3%*** |

**Cross-embodiment skill transfer.** A single policy jointly finetuned on 6K CobotMagic and 130 ARX demonstrations is evaluated on 4 novel tasks on ARX, for which ARX has zero training demonstrations:

| Model | Stack Plates | Stack Blocks | Fruits in Plate | Trash in Bucket | Avg. |
| --- | --- | --- | --- | --- | --- |
| w/o UnifiedSpace | 0/10 | 0/10 | 3/10 | 0/10 | 7.5% |
| w/o UnifiedEEF | 0/10 | 0/10 | 5/10 | 0/10 | 12.5% |
| **Qwen-RobotManip** | **3/10** | **5/10** | **7/10** | **7/10** | **55.0%** |

The full unified framework achieves **55.0%**, over 4× the best ablation variant, demonstrating that the unified representation enables skill-level transfer across kinematically different embodiments.

### Complex Multi-Step Tasks and Emergent Recovery

In the RoboChallenge Table30 v1 Generalist Track, which spans 30 tasks across 4 robot platforms, Qwen-RobotManip ranks **1st** with **45% success rate** and **59.83 process score**, outperforming the runner-up by 20%. On 8 bimanual coordination tasks, it achieves **40%** success versus $\pi_{0.5}$’s 21.2%.

![Challenging Long-Horizon Tasks from RoboChallenge](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotmanip/images/challenge_rc.png)![Average success rate on bimanual coordination tasks (left, 8 tasks) and pick-and-place tasks (right, 12 tasks)](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotmanip/images/bimanual_pickplace_bar.png)

**Bimanual coordination.** Among the 30 benchmark tasks, 8 require tight bimanual coordination on the ALOHA platform, where the two arms must jointly stabilize, transport, and manipulate objects. Qwen-RobotManip achieves **40%** average success rate, far exceeding $\pi_{0.5}$ (21.2%), DM0 (16.2%), GR00T-MULTI (7.5%), and $\pi_0$ (7.5%). Notably, Qwen-RobotManip is the *only* model to succeed on “pour fries into plate” (30% vs. 0% for all baselines), a task demanding sequential bimanual steps — stabilizing the fries box with the left arm, opening it with the right arm, picking it up, and pouring the contents onto the plate. We attribute this strong bimanual performance to two factors: (1) our pretraining corpus contains a substantial proportion of bimanual demonstration data, enabling the model to learn coordinated dual-arm control primitives; and (2) the Human-to-Robot synthesis pipeline further expands the effective bimanual pretraining data by synthesizing bimanual robot demonstrations from egocentric human videos.

![Bimanual Coordination: Pour Fries into Plate](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotmanip/images/case_study-bimanual.png)

**Robust pick-and-place across embodiments.** We identify 12 tasks across all four platforms that center on pick-and-place primitives, ranging from single-object grasping to multi-step sequential manipulation involving 4–5 objects. Qwen-RobotManip achieves **63.3%** average success rate on these tasks, surpassing the next-best baseline DM0 (48.3%) by 15.0 percentage points. We attribute this capability to two factors: (1) the large-scale cross-embodiment pretraining data encodes abundant pick-and-place patterns, and (2) the unified action space enables knowledge sharing of fundamental spatial skills across different robot morphologies.

![Emergent Retry Behavior: Sort Electronic Products](https://qianwen-res.oss-accelerate.aliyuncs.com/qwenrobot/robotmanip/images/case_study-retry.png)

**Reactive error recovery.** When objects slip during grasping, the model autonomously retries until successful. This behavior emerges from pretraining at scale, not from explicit programming.

---

## Towards Scalable Robotic Foundation Models

Qwen-RobotManip demonstrates that the scaling recipe behind language and multimodal foundation models can be extended to robotic manipulation, but only when alignment and scale work in tandem. The unified cross-embodiment representation is what makes large-scale multi-source training productive rather than conflicting, and the Human-to-Robot synthesis pipeline provides the data diversity that alignment alone cannot supply.

Embodied intelligence is still at an early stage. Contact-rich, long-horizon real-world tasks, failure recovery, continual learning, and complex human-robot-environment interactions remain challenging. Yet Qwen-RobotManip points to a clear path forward:

**Alignment unlocks scale, and scale unlocks generalization.**

[← Back to Qwen-Robot Suite](https://qwen.ai/blog?id=qwen-robotsuite)

---

## Citation

```bibtex
@article{qwenrobotmanip,
  title={Qwen-RobotManip Technical Report: Alignment Unlocks Scale for Robotic Manipulation Foundation Models},
  author={Qwen Team},
  year={2026}
}
```
