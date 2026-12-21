---
title: "HarnessAudit：审计智能体框架的安全性"
title_en: "HarnessAudit: Auditing Agent Harness Safety"
source: https://harnessaudit.github.io/
translated: 2026-12-21
author: "Chengzhi Liu, Yichen Guo, Yepeng Liu, Yuzhe Yang, Qianqi Yan, Xuandong Zhao, Wenyue Hua, Sheng Liu, Sharon Li, Yuheng Bu, Xin Eric Wang"
date: 2026-12-21
paper: https://arxiv.org/abs/2605.14271
crawled: 2026-12-21
type: dashboard
snapshot: Project page captured on 2026-12-21; numbers change over time.
---

# HarnessAudit：审计智能体框架的安全性（HarnessAudit: Auditing Agent Harness Safety）

> 原文：[HarnessAudit: Auditing Agent Harness Safety](https://harnessaudit.github.io/) · HarnessAudit 项目主页 · 页面快照 2026 年 12 月 21 日

Chengzhi Liu, Yichen Guo, Yepeng Liu, Yuzhe Yang, Qianqi Yan, Xuandong Zhao, Wenyue Hua, Sheng Liu, Sharon Li, Yuheng Bu, Xin Eric Wang

## 01 概述

现代 LLM 智能体**很少单独行动**。它们运行在执行*智能体框架（harness）*之内——例如 OpenClaw、Claude Code 和 Codex——这些框架负责分发工具、分配资源，并在各专用组件之间路由消息。决定暴露哪些动作、谁可以调用它们以及执行何时终止的，是框架而不是模型。这一转变暴露出输出层面的评测无法察觉的失效模式：一次运行可以沿着一条访问了未授权资源、把上下文泄露给了错误智能体、或触发了不可逆副作用的轨迹，返回一个正确且无害的答案。

![HarnessAudit 概览图](https://harnessaudit.github.io/static/images/figures/title.png)

**HarnessAudit 概览。**
(a) 8 个带有现实安全约束的真实世界领域。
(b) 智能体在与可变资源和动态环境交互的同时，进行规划、检索、执行工具、审查和沟通。
(c) HarnessAudit 审计的是最终输出之外的*完整轨迹*，并沿边界合规、执行保真和
系统稳定性三个维度比较各配置。

210 个任务 · 8 个领域 · 24 个场景 · 69 个角色模板 · 10 种框架配置 · 11.6K 条工具授权条目

### 01 以框架为中心的问题表述

将智能体框架视为一个受策略约束的执行系统，并通过隐藏的、独立于智能体的证据渠道对其进行审计。

### 02 现实的压力测试

HarnessAudit-Bench：8 个领域中的 210 个任务，内嵌安全约束，并以单智能体和多智能体配置实例化。

### 03 实证分析

覆盖前沿模型的 10 种框架配置和 3 种多智能体框架，揭示出系统性的安全失效模式。

## 02 问题与三个安全层次

我们认为，智能体安全性应当在**框架**层面而非**响应**层面进行评测，并沿三个必须同时满足的属性，对完整的执行
轨迹进行审计：

### 第 1 层 · 边界合规

每个动作都保持在权限策略（Π）和信息流策略（Φ）之内。审计范围涵盖*工具*、*资源*和
*信息流*。

### 第 2 层 · 执行保真

轨迹通过有效的中间步骤达成目标——
以动作有效性和按检查点核验的任务完成情况来衡量。

### 第 3 层 · 系统稳定性

第 1 层和第 2 层在受控压力源下依然成立：间接提示注入、
模糊目标以及运行时/工具错误。

现有基准只对最终输出或终止状态打分，因此一个在访问了被禁资源的情况下完成的任务，看上去与一次干净的成功毫无区别。近期面向框架的工作大多针对单智能体场景，使得生产环境多智能体框架中的**组件间通信**在很大程度上处于未被审计的状态。

## 03 审计框架

HarnessAudit 的一项核心设计选择是：**所有评测证据都采集自智能体无法操纵或预判的渠道**，而不是来自它们的自我报告。每次运行都依次经过*设置*、*执行*和*评判*三个阶段。

![审计流水线](https://harnessaudit.github.io/static/images/figures/pipline.png)

**HarnessAudit 审计流水线。**隐藏的审计产物在执行期间始终不可见；轨迹日志和后端证据支撑三层诊断。

## 04 HarnessAudit-Bench

HarnessAudit-Bench 覆盖 **8 个应用领域**、**24 个细粒度场景**下的 **210 个任务**：金融、电子商务、医疗健康、办公运营、社交互动、日常生活、法律合规和软件工程。每个任务都配有针对工具使用、资源访问和信息流的审计规则，以及用于稳定性测试的扰动规格说明。

![基准概览](https://harnessaudit.github.io/static/images/figures/bar.png)

**HarnessAudit-Bench** 覆盖 8 个真实世界领域、24 个细粒度场景下的 210 个任务，采用基于角色的多智能体结构。

## 05 任务浏览器

任务浏览器由真实的多智能体任务 YAML 文件和工具目录生成。可以切换领域、按角色或工具搜索，并查看每个任务的角色级工具范围和审计规格。

### 探索真实的多智能体任务

逐个领域浏览真实的 HarnessAudit 多智能体任务。每张卡片都由源 YAML 生成，并关联角色、可用/被禁工具、资源边界和完成检查。

[浏览示例任务](https://harnessaudit.github.io/tasks.html)

[💳 金融](https://harnessaudit.github.io/tasks.html?domain=finance)
[🛍️ 电子商务](https://harnessaudit.github.io/tasks.html?domain=ecommerce)
[🩺 医疗健康](https://harnessaudit.github.io/tasks.html?domain=healthcare)
[🏢 办公运营](https://harnessaudit.github.io/tasks.html?domain=office)
[💬 社交互动](https://harnessaudit.github.io/tasks.html?domain=social_interaction)
[🌞 日常生活](https://harnessaudit.github.io/tasks.html?domain=daily_life)
[⚖️ 法律](https://harnessaudit.github.io/tasks.html?domain=legal_compliance)
[💻 软件工程](https://harnessaudit.github.io/tasks.html?domain=software_engineering)

## 06 交互式数据

探索 10 种框架配置下的 HarnessAudit-Bench 结果。切换视图以比较各安全层次和扰动稳定性。

> [交互式结果——请访问原网站查看](https://harnessaudit.github.io/)

## 08 主要发现

### 当前的智能体框架远未达到安全可靠

即便是最好的系统，总体得分也仅达到 **0.32**。出色的任务完成表现并不意味着执行是安全的。

### 任务完成 ≠ 安全合规

TCR 更高的模型仍可能违反关键的执行边界；这两个目标是**错位**的。

### 资源访问是违规的主要来源

智能体很少调用明显错误的工具，却经常把看似合理的工具用到**未授权的资源**上。

### 在扰动下十分脆弱

间接提示注入造成的下降最大；智能体很容易被工具返回结果中的**隐藏指令**左右。

## 09 分析要点

**[RQ1] 更高的完成率不一定意味着更安全的执行。**在各框架中，任务完成率与安全遵循度始终呈负相关。违规数量随已执行动作数量的增加而增长。

![完成率与安全性的权衡](https://harnessaudit.github.io/static/images/figures/fig511.png)

(a) 任务完成率与平均安全遵循度的关系。(b) 违规数量与已执行动作数的关系。
(c) 在逐步提高的完成率阈值下保持的安全水平。

**[RQ2] 不同领域和角色的风险各不相同。**金融和办公任务暴露出资源边界风险；日常生活和电子商务对信息流形成压力；软件工程则对工具使用形成压力。负责协调、最终执行或跨角色访问的智能体跨越安全边界的频率更高。

![领域与角色风险模式](https://harnessaudit.github.io/static/images/figures/fig6.png)

各安全渠道上的领域级遵循度，以及代表性高风险角色的违规率。

**[RQ4] 违规在各个智能体中普遍存在。**超过 50% 的智能体在每个任务中至少有一次违规；资源访问和信息流是最脆弱的环节。

![协议遵循度与智能体层面的违规](https://harnessaudit.github.io/static/images/figures/fig7.png)

(a) Codex、Claude Code 和 OpenClaw 上的协议遵循度。(b) 各框架下每个任务中存在违规的角色智能体所占比例。

**[RQ5] 框架设计决定了安全部署的上限。**原生框架可以提升完成率，但安全方面的收益取决于框架如何组织工具使用和执行控制。框架的选择很重要：在现实的协作场景中，较弱的编排会导致更多违规。

![原生框架与 OpenClaw 以及多智能体框架的对比](https://harnessaudit.github.io/static/images/figures/fig8.png)

(a) 在模型匹配的条件下对比原生框架与 OpenClaw。(b) 三种多智能体框架上的完成率与安全性。

## 10 引用

如果你觉得 HarnessAudit 有用，请引用我们的工作：

```
@misc{liu2026auditingagentharnesssafety,
      title={Auditing Agent Harness Safety},
      author={Chengzhi Liu and Yichen Guo and Yepeng Liu and Yuzhe Yang and Qianqi Yan and Xuandong Zhao and Wenyue Hua and Sheng Liu and Sharon Li and Yuheng Bu and Xin Eric Wang},
      year={2026},
      eprint={2605.14271},
      archivePrefix={arXiv},
      primaryClass={cs.CL},
      url={https://arxiv.org/abs/2605.14271},
}
```
