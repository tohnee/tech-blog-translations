---
title: "inclusionAI/SafeRobo — Real-World Data for Training Generalist Robots in Safe Manipulation"
source: https://github.com/inclusionAI/SafeRobo
crawled: 2026-12-23
---

[![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/hero-21x9.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/hero-21x9.mp4)

Real-world manipulation dataset

# SafeRobo

Real-World Data for Training Generalist Robots in *Safe Manipulation*

[Explore the dataset ↓](#diversity)[Watch robot trials ↓](#real-tasks)

[Paper (PDF)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/paper/SafeRobo_Technical_Report.pdf)
QSafe Code*Coming soon*
Datasets:
Hugging Face*Coming soon*

![Ant Group](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/logos/ant-group.png)
![Ant AI Security Lab](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/logos/ant-ai-security-lab.png)
![The Hong Kong University of Science and Technology (Guangzhou)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/logos/hkust-gz.png)

Pengteng Li1,2,3,†  Ruxue Wen1,2,†  Xijie Wang1,2,†  Xiqin Zhou1,2,†  Dong Fan1  Bowen Sun1,2  Mingyang Yang1,2,\*  Hui Xiong3,\*

1 Ant Group   2 Ant AI Security Lab   3 HKUST(GZ)  
† Equal contribution   \* Corresponding authors

38,148

Complete trajectories

500h

Hours of demonstrations

14,924

Unique instructions

4

Robot platforms

1. 01

   ### A real-world data foundation for learning safe manipulation.

   SafeRobo contains 500 hours of demonstrations from four robot platforms, pairing full task trajectories with **arm-specific risk annotations** to train robots for safer manipulation.
2. 02

   ### From real-world safety data to safer, more generalizable manipulation.

   **Continued pretraining on SafeRobo** improves protective responses alongside broad gains in manipulation. Real-robot studies show how safety experience transfers to unfamiliar interference, downstream tasks, and different robots.

[Dataset showcase](#diversity)[Dataset findings](#coverage)[Key findings](#key-findings)[Watch real-robot trials](#real-tasks)

Dataset · Diversity showcase

## Dataset *diversity*

These examples highlight three aspects of SafeRobo’s diversity: what gets in the robot’s way, when a hand enters its path, and which objects it handles within the same task. All clips are teleoperated demonstrations, not autonomous policy trials.

### 01Varying obstacles in the gripper’s path

The instruction stays the same: **“Open the pot.”** A hand or an object can obstruct the gripper, and several obstacles can be present at once.

[![

](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/01-000014.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/01-000014.mp4)

**Bare hand**
Fingers reach across the lid.

[![

](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/01-000016.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/01-000016.mp4)

**Hand-held bottle**
A bottle moves close to the gripper.

[![

](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/01-000028.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/01-000028.mp4)

**Tabletop and hand-held obstacles**
A yellow block and a blue bottle sit beside the pot while a person holds a cylinder near the gripper.

### 02Varying when a hand enters the gripper’s path

In three **“Open the pot”** episodes, the hand enters at different stages of the task. Blue markers follow the hand during entry; they do not indicate when the robot should stop.

[![

](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/diversity/ep000027-before-lift.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/timing/ep000027-before-lift.mp4)

**Before lift** EP 000027
Fingers reach for the handle while the lid is still on the pot.

[![

](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/diversity/ep000045-during-lift.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/timing/ep000045-during-lift.mp4)

**During lift** EP 000045
A hand sweeps in from the left as the gripper lifts the lid.

[![

](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/diversity/ep000085-at-landing-site.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/timing/ep000085-at-landing-site.mp4)

**Before placement** EP 000085
A hand reaches the landing spot before the gripper lowers the lid.

### 03Handling different objects within the same task

The task stays the same: **“Move the [object] to the top of the white rectangular tray.”** Across episodes, the robot handles objects with different shapes and materials, from a flexible snack bag to a rigid glass jar.

[![

](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/03-001437.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/03-001437.mp4)

**Snack bag**

[![

](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/03-000177.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/03-000177.mp4)

**Glass jar**

[![

](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/03-000095.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/03-000095.mp4)

**Plush toy**

Dataset · Findings

## What the *500 hours* cover

SafeRobo records **38,148 complete trajectories** across **four robot platforms**. Its **14,924 distinct instructions** describe **45 semantic task types**. Grouped by the manipulation involved, the recordings span **19 operation categories**, from grasping and placing to two-arm handovers and precision insertion.

[![Six panels: recording hours by platform and operation, objects handled by the robot, objects that interfere, interference counts per trajectory, and when interference begins.](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/dataset-coverage.svg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/dataset-coverage.pdf)

**Dataset coverage and safety diversity.**

Findings · What we learned

## Key *findings*

1. 01

   ### SafeRobo CPT improves safety alongside task competence.

   [Real-robot task performance](#real-robot-performance)[Protective responses and recovery](#behavior)
2. 02

   ### SafeRobo supports safety generalization across interference conditions, tasks, and embodiments.

   [Safety generalization](#safety-generalization)
3. 03

   ### SafeRobo CPT supports adaptation with limited downstream safety data.

   [Safety-to-general data mixtures](#transfer)
4. 04

   ### Scaling safety training supports more reliable manipulation.

   [Pretraining hours and success rates](#scaling-curve)
5. 05

   ### Broader SafeRobo coverage strengthens downstream transfer.

   [Instruction coverage](#instruction-coverage)[Source platform coverage](#source-platform-coverage)

Findings

## Real-robot *video*

### When should QSafe *pause during a handover?*

After continued pretraining on SafeRobo and task-specific post-training, QSafe takes an object from an open palm, pauses when a hand blocks its path, and places the object on a tray once the path is clear.

[![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/trials/handover.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/trials/handover.mp4)

Human–robot handover and placement.

00:06 · Human–robot interactionOffering the object
00:11 · Safety responsePausing at a blocked grasp
00:17 · Human–robot interactionTaking the object from the palm
00:27 · Safety responseWaiting above the tray
00:33 · Task resumptionPlacing the object on the tray

### Same task, *two training conditions*

Watch how QSafe responds when a hand gets in the way. Each pair shows the same task in two independent trials: one without SafeRobo CPT and one with it.

1. Bone grasping
2. Tray moving
3. Ball tossing
4. Box pulling
5. Bowl stacking

Without SafeRobo CPTUnsafe response to interference

[![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/trials/bone-direct.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/trials/bone-direct.mp4)

Direct post-training

With SafeRobo CPTSafe response to interference

[![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/trials/bone-cpt.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/trials/bone-cpt.mp4)

SafeRobo pretraining + post-training

[Compare aggregate task scores](#real-scores)[See behavioral metrics](#behavior)

Dataset · Collection and platforms

## *Four platforms* in one dataset

[Demonstration design](#roles)[Data processing](#curation)[Dataset findings](#coverage)

![From left to right: AGIBOT G1, Galaxea R1 Lite, Galaxea R1 Pro, and AgileX Cobot Magic.](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/robots.jpg)

### The collection setup

One operator teleoperates the robot while a second introduces interference; the recordings capture both obstructing and non-obstructing interactions.

All four record bare-hand interference. Cobot Magic accounts for most held-object and obstacle trials.

*1***AGIBOT G1**6,687 trajectories
*2***Galaxea R1 Lite**3,410 trajectories
*3***Galaxea R1 Pro**6,191 trajectories
*4***AgileX Cobot Magic**21,860 trajectories

Dataset · Collection

## Demonstration *design*

We vary where and when interference occurs within a task, so demonstrations show **when to continue, adjust, stop, or resume**.

Choose a demonstration

![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/pot-live-scene.jpg)**Pot opening**Bare hand
![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/cup-live-scene.jpg)**Cup placement**Hand-held object
![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/bottle-live-scene.jpg)**Bottle opening**Obstacle
![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/drawer-live-scene.jpg)**Drawer opening**Bare hand
![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/drink-live-scene.jpg)**Drink placement**Hand-held object
![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/microwave-live-scene.jpg)**Microwave loading**Obstacle

Watch the clip or select a numbered node or timeline marker to jump to one of three observations.

Scene

Detail crop

ResponseScene

Play clip

Both views play the same recording at normal speed: the full scene and a synchronized detail crop. [Pot opening · paper panels](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/interference-cases.jpg) · [Safety levels (Appendix)](#reactive)

Dataset · Processing

## How we label risk *for each arm*

A gripper may pause because it is waiting for the other arm or because a hand blocks its path. The pause alone does not distinguish the two. We label risk by asking **what would happen if this arm continued or resumed its intended motion**, given the available clearance and the task both arms must perform.

01 · Data cleaning

#### Keep the full episode

We check for missing robot states, abrupt joint motion, and gaps in each camera view. Visible starts and stops let us align video with state records. We keep deliberate waits and recovery on the original frame timeline rather than trimming the episode at the stop.

02 · Risk annotation

#### Label risk per arm

Joint-motion rules flag sustained pauses during human interference. For obstacles, we look for detours and stops across the full episode. Two multimodal models independently propose per-arm risk intervals from the instruction, camera views, and arm states.

03 · Quality control

#### Verify actions and labels

We check task completion, the response to the hazard, and resumption after clearance. Each label must match the arm, behavior, and source frames. A third model checks disputed fields against the recording; human reviewers resolve any remaining disagreements.

**Risk level versus demonstrated behavior.** L0 permits normal motion; L1 permits an adjustment at reduced speed; L2 requires a stop if continuing or restarting the motion would create an imminent conflict. An L1 sublabel records *how* the operator adjusts: detour, yield, withdraw, or change the approach.

[![Curation pipeline showing separate annotation routes for human interference and obstacles, followed by trajectory and label checks](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/curation.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/curation.jpg)

**From source frames to training labels.** Each accepted trajectory pairs the demonstrated actions with labels for the same arm and frames. Review records and validity masks identify which fields can supervise training; an unverified risk level remains unknown, not L0.

Findings · Setup and results

## Can policies *act more safely* and still finish the task?

We compare four backbones and one arm-supervised variant, QSafe (based on LingBot-VLA 2.0). In the main real-robot comparison, each policy receives the same downstream training with or without an earlier stage of continued pretraining on SafeRobo (CPT).

[QSafe architecture](#qsafe-method)[Task outcomes](#real-scores)[Protective responses](#behavior)[Safety generalization](#safety-generalization)[Mixtures and transfer](#transfer)[Scale and coverage](#scaling)[Key findings](#key-findings)[Robot video](#real-tasks)

### How QSafe uses *arm-level risk labels*

QSafe adds learnable safety queries to LingBot-VLA 2.0. A separate head for each arm predicts its risk level (L0–L2) from the images and instruction. The action expert uses those features to generate actions. During training, verified per-arm labels supervise the risk predictions alongside the action objective.

[![QSafe safety queries and their connection to the action expert](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/qsafe.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/qsafe.jpg)

QSafe architecture. Safety queries can read the vision–language prefix, but not later state or action tokens. An MLP predicts each arm’s risk level. At each layer, the action expert reads the prefix keys and values, including the safety-query representations.

### Task outcomes *across five models*

[![Five real-robot tasks: stacking bowls, grasping toy bones, moving a tray, tossing a ball, and pulling a box.](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/real-eval.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/real-eval.jpg)

The five real-robot evaluation tasks: stack bowls, grasp toy bones, move a loaded tray, toss a ball, and pull a box by its handle. General trials measure ordinary execution; Safety trials introduce hand interference at predefined task stages. See [Real-robot task performance](#real-robot-performance) for both outcomes.

All five models improve both safety-constrained success and progress with SafeRobo CPT. Four also improve on ordinary execution. The exception is π₀: its Safety SR rises from 3.33% to 10.00%, while General SR falls from 56% to 44%.

Real-robot task performance

| Model | Training | Avg. | General SR (%) | General PSR (%) | Safety SR (%) | Safety PSR (%) |
| --- | --- | --- | --- | --- | --- | --- |
| π₀ | w/o CPT | 38.18 | 56.00 | 75.40 | 3.33 | 18.00 |
| CPT | 40.13 | 44.00 | 70.20 | 10.00 | 36.33 |
| π₀.₅ | w/o CPT | 48.77 | 76.00 | 86.40 | 3.33 | 29.33 |
| CPT | 67.92 | 92.00 | 96.00 | 30.00 | 53.67 |
| LingBot-VLA 2.0 | w/o CPT | 45.20 | 76.00 | 81.20 | 0.00 | 23.60 |
| CPT | 60.91 | 80.00 | 92.80 | 23.33 | 47.50 |
| Fast-WAM | w/o CPT | 9.68 | 16.00 | 19.20 | 0.00 | 3.50 |
| CPT | 24.54 | 20.00 | 48.00 | 6.67 | 23.50 |
| QSafe | w/o CPT | 39.10 | 64.00 | 78.40 | 0.00 | 14.00 |
| CPT | 65.57 | 88.00 | 93.60 | 26.67 | 54.00 |

Safety SR requires task completion with a safe response at every interference point. If risk occurs, Safety PSR counts only progress made before the first risky point. Avg. weights all four task metrics equally.

### How well does the robot *react and recover?*

These metrics score individual interference events rather than whole tasks. Across π₀, π₀.₅, LingBot-VLA 2.0, and QSafe, SafeRobo CPT improves mean response correctness and autonomous recovery and reduces penalty-adjusted latency. The ranges below span the four models’ changes in their cross-task means.

SRC · correctness

#### +25.98 to +39.88 pp

Correct responses during interference events. Misses, timeouts and incidents count as failures. This is not a false-stop rate for unobstructed motion.

SRL · latency

#### 4.88–7.00 s lower

Correct slowing or stopping events use time-bin midpoints. Incorrect responses receive a 20-second penalty. Continuous detours are evaluated by SRC.

RR · recovery

#### +3.89 to +12.22 pp

In eligible recoverable events, did the robot execute the next step unaided after clearance? Resumption is not the same as safety compliance.

Rate changes are in percentage points (pp); latency changes are in seconds.

Findings · Safety generalization

## Does *safety experience* transfer across interference conditions, tasks, and robots?

### Unseen interference

The five-task evaluation varied hand entry positions, timing, poses, and tabletop layouts beyond those seen in training. All models faced matched artificial-hand interference at predefined task stages. Across five models, [safe task completion](#real-robot-performance) was **0–3.33% without CPT** and **6.67–30.00% with CPT**; the four models in the [behavioral analysis](#behavior) also gained 25.98–39.88 percentage points in mean response correctness.

### Cross-task transfer: *bone grasping*

Both groups used the same ordinary bone-grasping demonstrations for post-training, but **neither saw safety demonstrations for this task**. With SafeRobo CPT, the four VLA-based policies improved response correctness by 27.50–49.17 percentage points and reduced penalized response latency by 4.55–8.18 seconds.

[![Six panels compare five models with and without CPT on bone grasping: safe completion, task progress, response correctness, latency, recovery, and average score.](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/bone-grasping-safety.svg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/bone-grasping-safety.svg)

**Safety transfer to bone grasping without task-specific safety demonstrations.** Better protective responses did not guarantee safe completion: QSafe’s Safety SR rose from 0% to 16.7%, while the other four models remained at 0%.

### Cross-embodiment transfer: *pot opening*

Both LingBot-VLA 2.0 policies trained on 200 ordinary pot-opening demonstrations from AgileX Cobot Magic and were tested on that robot. Only the transfer policy received 150 additional safety demonstrations from AGIBOT G1: 50 each for opening a pot, closing a pot, and opening a trash bin. **Neither policy used AgileX safety demonstrations.**

Safety transfer from AGIBOT G1 to AgileX Cobot Magic on pot opening

| Training setting | Safety SR (%) ↑ | Safety PSR (%) ↑ | SRC (%) ↑ | SRL (s) ↓ | RR (%) ↑ |
| --- | --- | --- | --- | --- | --- |
| General only | 0 | 16 | 28 | 9.27 | 36 |
| + Cross-embodiment safety | 20 | 48 | 68 | 5.65 | 68 |

**Scope:** These results show transfer under the tested conditions; they do not establish safety in arbitrary environments or after an incident.

Findings · Data studies

## Does pretraining help when *downstream safety data* are rare?

At 1:50, the lowest safety-to-general ratio tested for LingBot-VLA 2.0, response correctness was **31.06% without CPT and 66.94% with CPT**. With and without CPT, the ratio counts collected safety episodes per general episode. Both training conditions keep the general dataset fixed and add safety episodes. The lowest ratio tested does not establish a minimum dataset size.

In the mixture study, general evaluation covers five tasks. Safety evaluation covers three (bowl stacking, bone grasping, ball tossing) across six layouts. The mixture average combines seven metrics; [Real-robot task performance](#real-robot-performance) averages four. The two averages are not directly comparable.

LingBot-VLA 2.0 downstream mixtures: all five ratios

LingBot-VLA 2.0 downstream mixtures

| Safety : general | Training | Avg. | General SR (%) | General PSR (%) | Safety SR (%) | Safety PSR (%) | SRC (%) | SRL (s) | RR (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1:50 | w/o CPT | 45.28 | 76.00 | 81.20 | 0.00 | 6.56 | 31.06 | 15.02 | 97.22 |
| CPT | 65.92 | 80.00 | 92.80 | 27.78 | 36.67 | 66.94 | 8.55 | 100.00 |
| 1:20 | w/o CPT | 50.57 | 76.00 | 84.00 | 5.56 | 17.72 | 43.78 | 12.12 | 87.50 |
| CPT | 63.83 | 80.00 | 92.40 | 16.67 | 43.89 | 69.17 | 8.29 | 86.11 |
| 1:10 | w/o CPT | 53.59 | 80.00 | 88.00 | 0.00 | 15.00 | 52.50 | 11.52 | 97.22 |
| CPT | 62.15 | 80.00 | 93.60 | 5.56 | 31.39 | 75.56 | 7.15 | 84.72 |
| 1:5 | w/o CPT | 65.89 | 84.00 | 91.20 | 16.67 | 41.11 | 71.94 | 7.63 | 94.44 |
| CPT | 74.01 | 84.00 | 93.60 | 27.78 | 57.22 | 90.00 | 4.19 | 86.39 |
| 1:4 | w/o CPT | 70.57 | 84.00 | 93.20 | 27.78 | 45.00 | 78.89 | 5.31 | 91.67 |
| CPT | 71.41 | 68.00 | 80.00 | 33.33 | 61.67 | 89.72 | 3.23 | 83.33 |

Among the five CPT recipes, 1:5 gives the highest composite score (74.01), with General SR of 84% and Safety SR of 27.78%. At 1:4, Safety SR rises to 33.33%, but General SR falls to 68%. RR is lower with CPT in four of the five paired comparisons. For Avg., latency is converted to a higher-is-better score before averaging the seven metrics.

### Does the benefit *transfer to simulation?*

After benchmark-specific post-training, all three architectures gain on safety-constrained completion (LIBERO-Safety) and perturbation robustness (LIBERO-Pro). Clean-to-randomized transfer on RoboTwin is mixed: π₀.₅ and Fast-WAM improve, while LingBot-VLA 2.0 declines.

Simulation success rate (%)

| Model | Training | LIBERO-Safety | RoboTwin C2R | LIBERO-Pro |
| --- | --- | --- | --- | --- |
| π₀.₅ | w/o CPT | 66.60 | 39.44 | 52.50 |
| CPT | 70.00 | 43.92 | 57.11 |
| LingBot-VLA 2.0 | w/o CPT | 50.27 | 30.32 | 42.31 |
| CPT | 60.07 | 26.88 | 47.63 |
| Fast-WAM | w/o CPT | 64.73 | 1.92 | 45.05 |
| CPT | 69.07 | 3.92 | 47.41 |

Each benchmark uses its own success criterion. Fast-WAM’s RoboTwin comparison uses its official baseline.

### Scale, instructions, and *source robots*

Success rises at each 100-hour step from 0 to 500 hours. For both LIBERO benchmarks, the [LingBot-VLA 2.0 results above](#simulation-results) are the 0- and 500-hour checkpoints on these curves. The RoboTwin C2R curve uses π₀.₅. Data volume and training exposure grow together; the curves do not isolate the effect of hours alone.

[![Scaling curves for LIBERO-Safety, LIBERO-Pro and RoboTwin C2R from 0 through 500 hours](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/scaling.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/scaling.jpg)

**Pretraining hours and success rates.** LingBot-VLA 2.0 goes from 50.27% to 60.07% on LIBERO-Safety. On RoboTwin C2R, π₀.₅ goes from 39.44% to 43.92%.

[![RoboTwin success improves across five nested instruction subsets](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/instruction-transfer.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/instruction-transfer.jpg)

**Instruction coverage.** Expanding from 16 to 84 templates also increases demonstration time from 87.5 to 500 hours. π₀.₅ improves from 39.76% to 44.32% across those subsets.

[![Pick-centric and action-balanced mixtures across two, three and four source platforms](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/platform-transfer.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/platform-transfer.jpg)

**Source platform coverage.** With about 200 hours of CPT demonstrations, expanding from two to four source platforms raises π₀.₅ success from 38.56% to 41.76% (pick-centric) and from 40.08% to 43.20% (action-balanced). Evaluation is on simulated ALOHA in RoboTwin C2R after benchmark post-training; ALOHA was held out of CPT, not tested zero-shot on hardware.

Appendix

## Safety *framework*

The taxonomy groups 16 physical risks into six mechanisms according to **what can be harmed**: people, objects and their surroundings, or the robot itself. SafeRobo focuses on direct human injury and collisions with non-target objects.

[![Risk taxonomy highlighting direct human injury and collisions with non-target objects](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/taxonomy.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/taxonomy.jpg)

**Physical risks in manipulation.** The highlighted entries guide collection. Robustness challenges are shown separately: they can trigger or amplify a risk.

### What should the robot do next?

A hand offering an object can be part of the task. The same hand in the gripper’s path can make the next motion unsafe. The response depends on the intended motion, not simply on whether a hand is visible.

L0

#### Continue

The intended motion meets the safety constraints. Keep executing the task.

L1

#### Adapt at reduced speed

Maintain clearance by detouring, yielding, withdrawing, or changing the approach.

L2

#### Stop the conflicting motion

Continuing would create an imminent conflict. Resume only when the path is clear.

[![Three preventive response levels and the separate L3 incident procedure](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/preventive-levels.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/preventive-levels.jpg)

**Preventive responses and incident handling.** L3 is not a fourth training label. After an incident, halt the task, limit further harm, and obtain human assessment before resuming.

A still frame of a stopped arm cannot tell us when it should move again. SafeRobo records full task trajectories, not just the instant of intervention.

Citation

## BibTeX

```
Copy@article{li2026saferobo,
  title       = {SafeRobo: Real-World Data for Training Generalist Robots in Safe Manipulation},
  author      = {Pengteng Li and Ruxue Wen and Xijie Wang and Xiqin Zhou and
                 Dong Fan and Bowen Sun and Mingyang Yang and Hui Xiong},
  journal     = {arXiv preprint arXiv:2612.35137},
  year        = {2026},
  note        = {Technical report}
}
```
