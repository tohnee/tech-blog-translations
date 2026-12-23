---
title: "inclusionAI/SafeRobo：用于训练通用机器人执行安全操作的真实世界数据"
title_en: "inclusionAI/SafeRobo — Real-World Data for Training Generalist Robots in Safe Manipulation"
source: https://github.com/inclusionAI/SafeRobo
crawled: 2026-12-23
translated: 2026-12-23
---

<h1 align="center">inclusionAI/SafeRobo：用于训练通用机器人执行安全操作的真实世界数据</h1>

> 原文：[inclusionAI/SafeRobo — Real-World Data for Training Generalist Robots in Safe Manipulation](https://github.com/inclusionAI/SafeRobo) · 蚂蚁集团 InclusionAI

[![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/hero-21x9.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/hero-21x9.mp4)

真实世界操作数据集

# SafeRobo

用于训练通用机器人执行*安全操作*的真实世界数据

[浏览数据集 ↓](#数据集多样性)[观看机器人试验 ↓](#真机视频)

[论文（PDF）](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/paper/SafeRobo_Technical_Report.pdf)
QSafe 代码*即将推出*
数据集：
Hugging Face*即将推出*

![蚂蚁集团](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/logos/ant-group.png)
![蚂蚁 AI 安全实验室](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/logos/ant-ai-security-lab.png)
![香港科技大学（广州）](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/logos/hkust-gz.png)

Pengteng Li1,2,3,†  Ruxue Wen1,2,†  Xijie Wang1,2,†  Xiqin Zhou1,2,†  Dong Fan1  Bowen Sun1,2  Mingyang Yang1,2,\*  Hui Xiong3,\*

1 蚂蚁集团   2 蚂蚁 AI 安全实验室   3 香港科技大学（广州）  
† 共同贡献   \* 通讯作者

38,148

完整轨迹

500h

演示小时数

14,924

独特指令

4

机器人平台

1. 01

   ### 用真实世界数据为学习安全操作打下基础。

   SafeRobo 包含来自四个机器人平台的 500 小时演示，将完整任务轨迹与**针对机械臂的风险标注**配对，用于训练执行更安全操作的机器人。
2. 02

   ### 从真实世界安全数据到更安全、更可泛化的操作。

   **在 SafeRobo 上进行持续预训练（CPT）** 在全面提升操作能力的同时改进保护性响应。真机研究展示了安全经验如何迁移到陌生的干扰、下游任务以及不同的机器人。

[数据集展示](#数据集多样性)[数据集发现](#500-小时数据涵盖了什么)[关键发现](#关键发现)[观看真机试验](#真机视频)

数据集 · 多样性展示

## 数据集*多样性*

这些示例展示了 SafeRobo 多样性的三个方面：什么物体挡在机器人路线上、手在何时进入其路径，以及同一任务中它操作哪些物体。所有片段均为遥操作演示，而非自主策略试验。

### 01 夹爪路径上变化多样的障碍物

指令保持不变：**「打开锅盖。」** 手或物体都可能阻挡夹爪，且多个障碍物可能同时出现。

[![

](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/01-000014.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/01-000014.mp4)

**徒手**
手指伸向锅盖。

[![

](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/01-000016.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/01-000016.mp4)

**手持瓶子**
一个瓶子靠近夹爪。

[![

](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/01-000028.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/01-000028.mp4)

**桌面与手持障碍物**
锅旁放着一个黄色方块和一个蓝色瓶子，同时一个人在夹爪附近手持一个圆筒。

### 02 手进入夹爪路径的时机变化

在三个**「打开锅盖」**回合中，手在任务的不同阶段进入。蓝色标记跟随手进入时的轨迹；它们并不表示机器人应当何时停止。

[![

](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/diversity/ep000027-before-lift.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/timing/ep000027-before-lift.mp4)

**抬起之前** EP 000027
锅盖还在锅上时，手指伸向把手。

[![

](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/diversity/ep000045-during-lift.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/timing/ep000045-during-lift.mp4)

**抬起期间** EP 000045
夹爪抬起锅盖时，一只手从左侧扫入。

[![

](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/diversity/ep000085-at-landing-site.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/timing/ep000085-at-landing-site.mp4)

**放置之前** EP 000085
在夹爪放下锅盖之前，一只手先到达落点。

### 03 同一任务中操作不同物体

任务保持不变：**「把[物体]移到白色长方形托盘上方。」** 在不同回合中，机器人操作形状和材质各异的物体，从柔软的零食袋到坚硬的玻璃罐。

[![

](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/03-001437.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/03-001437.mp4)

**零食袋**

[![

](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/03-000177.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/03-000177.mp4)

**玻璃罐**

[![

](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/03-000095.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/diversity/camera/03-000095.mp4)

**毛绒玩具**

数据集 · 发现

## *500 小时*数据涵盖了什么

SafeRobo 记录了**四个机器人平台**上的 **38,148 条完整轨迹**。其 **14,924 条不同指令**描述了 **45 种语义任务类型**。按所涉及的操作分组，这些录制覆盖**19 个操作类别**，从抓取与放置到双臂交接和精密插接。

[![六个面板：按平台和操作统计的录制小时数、机器人操作的物体、造成干扰的物体、每条轨迹的干扰次数，以及干扰开始的时间。](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/dataset-coverage.svg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/dataset-coverage.pdf)

**数据集覆盖范围与安全多样性。**

发现 · 我们的收获

## 关键*发现*

1. 01

   ### SafeRobo CPT 在提升任务能力的同时改善安全性。

   [真机任务表现](#五个模型的任务结果)[保护性响应与恢复](#机器人的反应与恢复有多好)
2. 02

   ### SafeRobo 支持安全性跨干扰条件、任务和本体泛化。

   [安全性泛化](#安全经验能否跨干扰条件任务和机器人迁移)
3. 03

   ### SafeRobo CPT 支持在下游安全数据有限的情况下适应任务。

   [安全数据与通用数据的配比](#当下游安全数据稀缺时预训练还有用吗)
4. 04

   ### 扩大安全训练规模支撑更可靠的操作。

   [预训练时长与成功率](#规模指令与源机器人)
5. 05

   ### 更广的 SafeRobo 覆盖面强化下游迁移。

   [指令覆盖](#规模指令与源机器人)[源平台覆盖](#一个数据集四个平台)

发现

## 真机*视频*

### QSafe 在交接时应当*何时暂停？*

在 SafeRobo 上完成持续预训练并进行任务专属后训练后，QSafe 从摊开的手掌中取走物体，在手挡住路径时暂停，待路径畅通后将物体放到托盘上。

[![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/trials/handover.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/trials/handover.mp4)

人机交接与放置。

00:06 · 人机交互递上物体
00:11 · 安全响应在抓取被阻挡时暂停
00:17 · 人机交互从手掌中取走物体
00:27 · 安全响应在托盘上方等待
00:33 · 恢复任务将物体放到托盘上

### 同一任务，*两种训练条件*

观察 QSafe 在手挡路时的反应。每组展示同一任务的两次独立试验：一次不带 SafeRobo CPT，一次带 SafeRobo CPT。

1. 骨头抓取
2. 托盘移动
3. 投球
4. 拉箱
5. 碗叠放

未使用 SafeRobo CPT对干扰的不安全响应

[![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/trials/bone-direct.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/trials/bone-direct.mp4)

直接后训练

使用 SafeRobo CPT对干扰的安全响应

[![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/trials/bone-cpt.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/videos/trials/bone-cpt.mp4)

SafeRobo 预训练 + 后训练

[对比汇总任务得分](#五个模型的任务结果)[查看行为指标](#机器人的反应与恢复有多好)

数据集 · 采集与平台

## 一个数据集，*四个平台*

[演示设计](#演示设计)[数据处理](#我们如何为每条机械臂标注风险)[数据集发现](#500-小时数据涵盖了什么)

![从左到右依次为：AGIBOT G1、Galaxea R1 Lite、Galaxea R1 Pro 和 AgileX Cobot Magic。](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/robots.jpg)

### 采集设置

一名操作员遥操作机器人，另一名操作员引入干扰；录制同时涵盖阻挡性与非阻挡性交互。

四个平台都录制徒手干扰。大多数手持物体和障碍物试验来自 Cobot Magic。

*1***AGIBOT G1**6,687 条轨迹
*2***Galaxea R1 Lite**3,410 条轨迹
*3***Galaxea R1 Pro**6,191 条轨迹
*4***AgileX Cobot Magic**21,860 条轨迹

数据集 · 采集

## 演示*设计*

我们改变干扰在任务中出现的位置和时机，使演示能够展示**何时继续、调整、停止或恢复**。

选择一个演示

![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/pot-live-scene.jpg)**开锅**徒手
![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/cup-live-scene.jpg)**放杯**手持物体
![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/bottle-live-scene.jpg)**开瓶**障碍物
![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/drawer-live-scene.jpg)**开抽屉**徒手
![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/drink-live-scene.jpg)**放饮品**手持物体
![](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/posters/microwave-live-scene.jpg)**放入微波炉**障碍物

观看片段，或选择编号节点或时间线标记，跳转到三处观察点之一。

场景

细节特写

响应场景

播放片段

两个视图以正常速度播放同一段录制：完整场景与同步的细节特写。[开锅 · 论文图版](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/interference-cases.jpg) · [安全等级（附录）](#安全框架)

数据集 · 处理

## 我们如何*为每条机械臂*标注风险

夹爪暂停，可能是因为它在等待另一条机械臂，也可能是因为一只手挡住了路径。暂停本身无法区分这两种情况。我们通过追问**如果这条机械臂继续或恢复其预期动作会发生什么**来标注风险，依据是可用间隙以及双臂必须共同完成的任务。

01 · 数据清洗

#### 保留完整回合

我们检查缺失的机器人状态、突变关节运动以及各相机视图的间隙。可见的起步和停止使我们能够将视频与状态记录对齐。我们保留原始帧时间轴上的刻意等待和恢复，而不是在停止处截断回合。

02 · 风险标注

#### 逐臂标注风险

关节运动规则标记人类干扰期间的持续暂停。对于障碍物，我们在完整回合中寻找绕行和停止。两个多模态模型分别根据指令、相机视图和机械臂状态，为每条机械臂提出风险区间。

03 · 质量控制

#### 校验动作与标签

我们检查任务完成情况、对危险的响应以及畅通后的恢复。每个标签都必须与机械臂、行为和源帧匹配。第三个模型对照录制内容核查有争议的字段；剩余分歧由人工审阅者裁决。

**风险等级与所示行为的对应关系。** L0 允许正常运动；L1 允许以降低的速度进行调整；L2 要求停止，前提是继续或重启该动作会造成迫近的冲突。L1 的子标签记录操作员*如何*调整：绕行、避让、撤回或改变接近方式。

[![数据处理流水线，展示了人类干扰与障碍物的两条独立标注路径，随后的轨迹与标签检查](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/curation.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/curation.jpg)

**从源帧到训练标签。** 每条被接受的轨迹将所示动作与同一条机械臂、同一批帧的标签配对。审阅记录和有效性掩码标识哪些字段可以监督训练；未经核实的风险等级保持未知，而不是 L0。

发现 · 设置与结果

## 策略能否*更安全地行动*并同时完成任务？

我们对比了四个骨干模型和一个机械臂监督变体 QSafe（基于 LingBot-VLA 2.0）。在主要的真机对比中，每个策略都接受相同的下游训练，区别仅在于之前是否在 SafeRobo 上进行过一阶段的持续预训练（CPT）。

[QSafe 架构](#qsafe-如何使用机械臂级风险标签)[任务结果](#五个模型的任务结果)[保护性响应](#机器人的反应与恢复有多好)[安全性泛化](#安全经验能否跨干扰条件任务和机器人迁移)[配比与迁移](#当下游安全数据稀缺时预训练还有用吗)[规模与覆盖](#规模指令与源机器人)[关键发现](#关键发现)[机器人视频](#真机视频)

### QSafe 如何使用*机械臂级风险标签*

QSafe 在 LingBot-VLA 2.0 的基础上加入了可学习的安全查询（safety query）。每条机械臂各有一个独立的头，根据图像和指令预测其风险等级（L0–L2）。动作专家（action expert）利用这些特征生成动作。训练期间，经过核实的逐臂标签与动作目标一起监督风险预测。

[![QSafe 的安全查询及其与动作专家的连接](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/qsafe.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/qsafe.jpg)

QSafe 架构。安全查询可以读取视觉–语言前缀，但不能读取后面的状态或动作 token。一个 MLP 预测每条机械臂的风险等级。在每一层，动作专家读取前缀的键和值，包括安全查询的表示。

### *五个模型*的任务结果

[![五个真机任务：叠碗、抓取玩具骨头、移动托盘、投球和拉箱。](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/real-eval.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/real-eval.jpg)

五个真机评测任务：叠碗、抓取玩具骨头、移动载物托盘、投球和拉动带把手的箱子。常规试验衡量普通执行；安全试验在预定义的任务阶段引入手的干扰。两项结果均见[真机任务表现](#五个模型的任务结果)。

在 SafeRobo CPT 的加持下，五个模型的安全约束成功率和进度都有提升。其中四个模型的普通执行同样改善。例外是 π₀：其 Safety SR 从 3.33% 升至 10.00%，而 General SR 从 56% 降至 44%。

真机任务表现

| 模型 | 训练 | Avg. | General SR (%) | General PSR (%) | Safety SR (%) | Safety PSR (%) |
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

Safety SR 要求在每个干扰点都以安全响应完成任务。如果发生风险，Safety PSR 只统计第一个风险点之前的进度。Avg. 对四项任务指标等权平均。

### 机器人的*反应与恢复*有多好？

这些指标为单次干扰事件而非整任务打分。在 π₀、π₀.₅、LingBot-VLA 2.0 和 QSafe 四个模型上，SafeRobo CPT 提升了平均响应正确率和自主恢复率，并降低了罚项调整后的延迟。下面的区间是四个模型跨任务均值的变化范围。

SRC · 正确率

#### +25.98 至 +39.88 pp

干扰事件期间的正确响应。漏检、超时和事故均计为失败。这不是无阻挡运动的误停率。

SRL · 延迟

#### 降低 4.88–7.00 s

正确的减速或停止事件使用时间区间中点。错误响应计入 20 秒罚项。连续绕行由 SRC 评估。

RR · 恢复

#### +3.89 至 +12.22 pp

在符合条件的可恢复事件中，畅通后机器人是否无需辅助地执行了下一步？恢复不等于安全合规。

比率变化以百分点（pp）计；延迟变化以秒计。

发现 · 安全性泛化

## *安全经验*能否跨干扰条件、任务和机器人迁移？

### 未见过的干扰

五任务评测改变了手进入的位置、时机、姿态和桌面布局，均超出训练所见。所有模型都在预定义任务阶段面对匹配的假手干扰。五个模型中，[安全任务完成率](#五个模型的任务结果)在**无 CPT 时为 0–3.33%**，**有 CPT 时为 6.67–30.00%**；纳入[行为分析](#机器人的反应与恢复有多好)的四个模型的平均响应正确率也提升了 25.98–39.88 个百分点。

### 跨任务迁移：*骨头抓取*

两组策略都使用相同的普通骨头抓取演示做后训练，但**均未见过该任务的安全演示**。借助 SafeRobo CPT，四个基于 VLA 的策略将响应正确率提升 27.50–49.17 个百分点，并将带罚响应延迟降低 4.55–8.18 秒。

[![六个面板对比五个模型有无 CPT 在骨头抓取上的表现：安全完成、任务进度、响应正确率、延迟、恢复和平均分。](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/bone-grasping-safety.svg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/bone-grasping-safety.svg)

**在没有任务专属安全演示的情况下向骨头抓迁移安全能力。** 更好的保护性响应并不保证安全完成：QSafe 的 Safety SR 从 0% 升至 16.7%，而其他四个模型仍为 0%。

### 跨本体迁移：*开锅*

两个 LingBot-VLA 2.0 策略都在来自 AgileX Cobot Magic 的 200 条普通开锅演示上训练，并在该机器人上测试。只有迁移策略额外获得了来自 AGIBOT G1 的 150 条安全演示：开锅、关锅和开垃圾桶各 50 条。**两个策略都未使用 AgileX 的安全演示。**

从 AGIBOT G1 向 AgileX Cobot Magic 在开锅任务上的安全迁移

| 训练设置 | Safety SR (%) ↑ | Safety PSR (%) ↑ | SRC (%) ↑ | SRL (s) ↓ | RR (%) ↑ |
| --- | --- | --- | --- | --- | --- |
| 仅常规数据 | 0 | 16 | 28 | 9.27 | 36 |
| + 跨本体安全数据 | 20 | 48 | 68 | 5.65 | 68 |

**范围说明：** 这些结果展示了测试条件下的迁移；并不能证明在任意环境中或事故之后的安全性。

发现 · 数据研究

## 当*下游安全数据*稀缺时，预训练还有用吗？

在 1:50——LingBot-VLA 2.0 测试的最低安全与通用数据比——下，无 CPT 的响应正确率为 **31.06%**，有 CPT 为 **66.94%**。无论有无 CPT，该比值都按每个通用回合对应的已采集安全回合数计。两种训练条件都保持通用数据集不变并增加安全回合。所测试的最低比值并不构成最小数据集规模。

在配比研究中，常规评测覆盖五个任务。安全评测覆盖三个任务（叠碗、抓骨头、投球）和六种布局。配比均值合并七项指标；[真机任务表现](#五个模型的任务结果)平均四项。两个均值不可直接比较。

LingBot-VLA 2.0 下游配比：全部五个比值

LingBot-VLA 2.0 下游配比

| 安全 : 通用 | 训练 | Avg. | General SR (%) | General PSR (%) | Safety SR (%) | Safety PSR (%) | SRC (%) | SRL (s) | RR (%) |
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

五个 CPT 配方中，1:5 的综合得分最高（74.01），General SR 为 84%，Safety SR 为 27.78%。在 1:4 时 Safety SR 升至 33.33%，但 General SR 降至 68%。五组两两对比中有四组的 RR 在 CPT 下更低。对于 Avg.，延迟先转换为越高越好的得分，再对七项指标平均。

### 收益能否*迁移到仿真？*

在基准专属后训练后，三种架构都在安全约束完成（LIBERO-Safety）和扰动鲁棒性（LIBERO-Pro）上取得提升。RoboTwin 上从干净到随机化的迁移（C2R）表现不一：π₀.₅ 和 Fast-WAM 改善，LingBot-VLA 2.0 下降。

仿真成功率（%）

| 模型 | 训练 | LIBERO-Safety | RoboTwin C2R | LIBERO-Pro |
| --- | --- | --- | --- | --- |
| π₀.₅ | w/o CPT | 66.60 | 39.44 | 52.50 |
| CPT | 70.00 | 43.92 | 57.11 |
| LingBot-VLA 2.0 | w/o CPT | 50.27 | 30.32 | 42.31 |
| CPT | 60.07 | 26.88 | 47.63 |
| Fast-WAM | w/o CPT | 64.73 | 1.92 | 45.05 |
| CPT | 69.07 | 3.92 | 47.41 |

每个基准使用各自的成功判据。Fast-WAM 的 RoboTwin 对比使用其官方基线。

### 规模、指令与*源机器人*

从 0 到 500 小时，成功率在每 100 小时的步进上都在上升。对于两个 LIBERO 基准，[上文 LingBot-VLA 2.0 的结果](#收益能否迁移到仿真)即这些曲线上 0 小时和 500 小时两个检查点。RoboTwin C2R 曲线使用 π₀.₅。数据量与训练暴露同步增长；这些曲线并未单独剥离时长本身的影响。

[![LIBERO-Safety、LIBERO-Pro 和 RoboTwin C2R 从 0 到 500 小时的扩展曲线](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/scaling.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/scaling.jpg)

**预训练时长与成功率。** LingBot-VLA 2.0 在 LIBERO-Safety 上从 50.27% 升至 60.07%。在 RoboTwin C2R 上，π₀.₅ 从 39.44% 升至 43.92%。

[![RoboTwin 成功率在五个嵌套指令子集上持续提升](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/instruction-transfer.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/instruction-transfer.jpg)

**指令覆盖。** 从 16 个扩展到 84 个模板的同时，演示时长也从 87.5 小时增加到 500 小时。π₀.₅ 在这些子集上从 39.76% 提升到 44.32%。

[![以抓取为中心与动作均衡两类配比在两、三、四个源平台上的对比](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/platform-transfer.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/platform-transfer.jpg)

**源平台覆盖。** 在约 200 小时 CPT 演示下，源平台从两个扩展到四个，使 π₀.₅ 的成功率从 38.56% 升至 41.76%（以抓取为中心），从 40.08% 升至 43.20%（动作均衡）。评测在基准后训练后于 RoboTwin C2R 的仿真 ALOHA 上进行；ALOHA 被排除在 CPT 之外，并非在硬件上零样本测试。

附录

## 安全*框架*

该分类体系依据**什么可能受到伤害**——人、物体及其周围环境，或机器人自身——将 16 类物理风险按六种机制分组。SafeRobo 聚焦于直接的人身伤害以及与非目标物体的碰撞。

[![风险分类体系，突出直接人身伤害和与非目标物体的碰撞](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/taxonomy.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/taxonomy.jpg)

**操作中的物理风险。** 高亮条目指导采集。鲁棒性挑战单独列出：它们可能触发或放大风险。

### 机器人接下来应该做什么？

一只递物体的手可能是任务的一部分。同一只手出现在夹爪路径上则可能使下一个动作不安全。响应取决于预期动作，而不仅仅取决于是否看得见手。

L0

#### 继续

预期动作满足安全约束。继续执行任务。

L1

#### 降速调整

通过绕行、避让、撤回或改变接近方式保持间隙。

L2

#### 停止冲突动作

继续将造成迫近的冲突。仅在路径畅通后恢复。

[![三个预防性响应等级以及单独的 L3 事故处置流程](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/preventive-levels.jpg)](https://raw.githubusercontent.com/inclusionAI/SafeRobo/main/static/figures/preventive-levels.jpg)

**预防性响应与事故处置。** L3 不是第四个训练标签。事故发生后，应停止任务、限制进一步伤害，并在恢复前取得人工评估。

单帧静止的手臂画面无法告诉我们它何时应再次移动。SafeRobo 记录完整任务轨迹，而不只是干预的瞬间。

引用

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
