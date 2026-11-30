---
title: "你将使用的计算资源"
title_en: "Computing resources you will use"
source: https://cs2680.seas.harvard.edu/computing.html
crawled: 2026-12-01
translated: 2026-12-01
---

# 你将使用的计算资源

作业 1 将使用 Claude Code（也可能贯穿整个课程）。
作业 2 和作业 3 需要访问 LLM 推理 API。作业 4 和作业 5 需要访问 GPU。
AWS 提供额外的计算资源，每位学生都要在第一周注册账户。

**在第一周申请所需资源**：[Claude Code](claude-code.html)、[HPC GPU](cluster.html) 和 [AWS](aws.html) 账户。

  

[必需 · 作业 1

Claude Code

从这里开始。Harvard FAS 提供 Claude Code 许可证，请提交申请以获取访问权限。](claude-code.html)
[必需 · 作业 2 和作业 3

模型 API 访问

访问 OpenAI、Anthropic 和 Google 模型，由 Harvard FAS ATG 提供，并通过 MaDSys hybridInference 代理路由。我们为每位选课学生创建账户，并在 Canvas 上公布凭据，因此无需注册。请节约使用，费用会迅速累积。](api.html)
[必需 · 作业 4 和作业 5

Harvard ATG 课程 HPC

当作业在笔记本上跑太久时，使用交互式 Slurm 作业；作业 4 和作业 5 使用课程 GPU 分区。](cluster.html)
[第一周注册 · 可选使用

AWS

每位学生都必须注册，表格在第一周后关闭。账户的使用是可选的：如需一个部署，可在 EC2 实例上运行小型服务，无需 GPU。保护好端点，启动前设置账单警报，用完后停止实例。](aws.html)

---

# 按作业划分

| 工作 | 使用 | 原因 |
| --- | --- | --- |
| [作业 1](../to_release.html) | Claude Code + [AWS](aws.html) | 用课程智能体账户构建 Web UI，若需可访问则部署到 EC2。无需 GPU。 |
| [作业 2](../to_release.html) 和 [作业 3](../to_release.html) | 笔记本/HPC + [Harvard OpenAI/Gemini/Anthropic API](api.html) | 模型运行在商业 API 之后。任何机器都够用；实验需要跑数小时时使用 AWS 或 [HPC 作业](cluster.html#interactive)。 |
| [作业 4](../assignments/assignment4.html) | HPC GPU（RTX PRO 4500 Blackwell） | 自己部署模型服务，使用 [`gpu-g7-reserved` 分区](cluster.html#gpu)中的一块 RTX PRO 4500。 |
| [作业 5](../assignments/assignment5.html) | HPC GPU（RTX PRO 4500 Blackwell） | 同作业 4，且可以更换模型。 |
| [期末项目](../project.html) | 笔记本 + [模型 API](api.html)，或 [HPC](cluster.html)；必要时 [CloudLab](cloudlab.html) | 托管模型用 API，需要自己服务或训练模型时用 HPC。只有当研究问题依赖裸金属控制或隔离时才用 CloudLab。 |

如果项目需要上述环境都不提供的硬件，请在范围仍可调整时询问讲师。计算资源有时可以安排；临时容量无法承诺。

---

# 提示

- **让机密信息远离智能体会话。** 对话记录不只包含你的提示词，还可能包含智能体读取的文件及其命令打印的输出。每次都要按[归档前扫描清单](claude-code.html#privacy)执行。
- **说明你的环境与实验设置。** 报告 GPU、驱动、服务引擎及版本、模型和工作负载。缺少这些上下文的延迟或吞吐数据无法复现或比较。
- **释放空闲资源。** 退出 Slurm 作业、停止 EC2 实例、终止 CloudLab 实验。共享硬件和付费实例绝不应意外闲置。
- **尽早报障。** 第一周的账户问题可以解决。截止日当天的同一个问题仍然是账户问题，不是延期方案。

---

# 相关

- [作业](../assignments/index.html)。这些环境所服务的五份作业说明。
- [期末项目计算资源](../project.html#resources)。在模型 API、HPC、AWS、FASRC 和 CloudLab 之间为项目做选择。
- [AI 使用政策](../policy.html#ai-policy)。智能体要求、披露义务以及会话文件提交规则。
