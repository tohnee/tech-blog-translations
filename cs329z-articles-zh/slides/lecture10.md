---
title: "特邀讲座：Terminal-Bench"
title_en: "Guest Lecture: Terminal-Bench"
source: https://web.stanford.edu/class/cs329z/slides/lecture10.pdf
date: 2026-10-26
pages: 64
crawled: 2026-12-10
translated: 2026-12-23
---

# 特邀讲座：Terminal-Bench（Guest Lecture: Terminal-Bench）

> PDF 讲义文本抽取：[lecture10.pdf](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf) · Stanford CS329Z

评测智能体
TERMINAL-BENCH 与 HARBOR
ALEX SHAW 与 RYAN MARTEN　2026 年 10 月 26 日
CS 329Z

软件工程的兴起

1940 年代：直接为 CPU
编写数值指令

48 83 C0 05

1950 年代初：写汇编

add rax, 5

1950 年代那些随心所欲的程序员中，
许多人开始把自己视为
一个祭司阶层的成员，
守护着对凡人而言过于
复杂的技艺与奥秘。
（John Backus）

1950 年代末：写高级代码

x += 5

计算机编程是一门精确科学：
一个程序的全部性质，
以及它在任何给定环境中执行的
全部后果，原则上都可以
通过纯粹的演绎推理
从程序文本本身得出。
（C.A.R. (Tony) Hoare，《An Axiomatic Basis for
Computer Programming》，1969）

演绎式技术创造
规则 + 输入 → 输出
● 人类编写规则（代码）
● 程序将它们应用到新输入上

“FORTRAN 应当几乎消除编码
与调试。”
（IBM FORTRAN Preliminary Report，1954）

机器学习的兴起

归纳式技术创造
输入 + 输出 → 规则
● 人类提供示例（数据 + 标签）
● 训练推断出规则（即模型）

软件 → 机器学习 → LLM → 智能体

我最热切的梦想，是有朝一日造出
一台真正会思考、学习、
与人类交流并以相当复杂的方式
操控自身环境的机器。
（Claude Shannon）

所有数字技术的开发
都在走向归纳式

1. 模型（从数据中学习）
2. 智能体（通过评测来开发）
3. 软件（由智能体生成）

规则与输出：何为事实之源

规约 → 评测

规约者 = 软件工程师

评测者 = ？

智能体的训练和测试数据
长什么样？

示例：Terminal-Bench

1
洞察
aws ec2 run-instances \
 --image-id ami-0abcdef1234567890 \
 --instance-type t2.micro \
 --key-name my-key \
 --security-groups ssh-access \
 --associate-public-ip-address
vs
bash 是统领一切的那一件工具

64
模型卡片

171
贡献者

GitHub 参与者
1k+

5k+
Discord 社区成员

7M+
基准运行次数

Terminal-Bench 首次提交（2025 年 1 月）
Claude Code 发布（2025 年 2 月）

INSTRUCTION.MD
I'd like you to output a STEP file in /app/out.step which contains
the object described by the 2d schematic in /app/schematic.png.
ENVIRONMENT/DOCKERFILE
FROM python:3.12-slim
COPY schematic.png /app/schematic.png
TEST/TEST_OUTPUTS.PY
assert valid_step_file()
assert watertight()
assert correct_volume()
assert correct_surface_area()
assert correct_principal_inertia()
assert correct_convex_hull_volume()
assert correct_convex_hull_area()
assert correct_topology()
assert correct_mean_curvature()

~一个基准
我们来做评测
经验教训
TBENCH harbor
赋能数百万个基准
你来做评测
工具

harbor
评测驱动开发的工具
[过去] 传统软件　[现在] 智能体世界
harborframework.com
代码是事实之源　评测是事实之源
随机　确定性
经验　演绎
软件靠手工打造　软件靠学习获得
理解并改进智能体

https://www.anthropic.com/research/demystifying-evals-for-ai-agents

定义
任务（TASK）// 单个测试，有明确的输入和成功标准
尝试（TRIAL）// 对一个任务的一次尝试
基准（BENCHMARK）[评测套件] // 衡量特定能力的任务集合
验证器（VERIFIER）[评分器] // 为智能体表现打分的逻辑
轨迹（TRAJECTORY）[TRACE] [TRANSCRIPT] // 一次尝试的完整记录
评测 HARNESS // 端到端运行评测的基础设施
智能体 HARNESS //让模型能够作为智能体行事的系统
https://www.anthropic.com/research/demystifying-evals-for-ai-agents

与智能体无关
易于定义
可移植
表达力强
任务
my-task/
├── instruction.md
├── task.toml
├── environment/
│   ├── Dockerfile
├── solution/
│   ├── solve.sh
│   └── ...
└── tests/
    ├── test.sh
    └── ...
独立

编写任务
[你想衡量什么？你衡量得对吗？]
让指令与验证器对齐
防范奖励作弊（reward hacking）
真实、公平且有趣

指令
[取决于你的目标，你可能想在不同条件下测量]
完全明确
尽可能简洁
尽可能自然

原始
反馈后

环境
[智能体活动的地方，尽可能接近地模拟“生产”分布]
额外输入（文档、代码、状态）
真实软件 / 服务 > Mock（多容器）
尽可能开放世界（接入互联网有利有弊）
酌情把网络依赖固化进任务，以减少 flakiness

原始　反馈后

验证器
[基于环境状态的结果分类器]
混淆矩阵：FP/NP/TP/TN
与指令中的需求一一对应
程序化检查
智能体/LLM 裁判

https://www.anthropic.com/research/demystifying-evals-for-ai-agents

奖励作弊
锁死的智能体环境
验证器环境隔离
智能体代码执行隔离
 验证器 ENV
产物　测试
智能体 ENV
产物

解决方案
调试你的验证器和环境
尽量贴合智能体真实会采取的动作（不要硬编码）

https://www.anthropic.com/research/demystifying-evals-for-ai-agents

评测基础设施
可靠（容错）
可复现
快（并行化相互独立的尝试）
可移植（本地与云端沙箱）

Rollout 基础设施
测试 / 训练 / 生产

https://www.anthropic.com/research/demystifying-evals-for-ai-agents

任务会以隐蔽的方式出错
避免反模式
任务 QA
任务
静态
检查
智能体
裁判
oracle
智能体
前沿
智能体
作弊
智能体
智能体裁判审查
轨迹
静态 + 智能体式检查

持续基准
CI/CD
v1.1.0 tbench.ai
!
基准
运行　新任务
问题
使用量 → Bug 报告
flakiness
假阴性
新模型 = 新行为
基础设施噪声/兼容性
奖励作弊
任务也是软件
软件就有 Bug

重评　重跑　复用
(x+1,y,z) (x,y,z+1)(x,y+1,z)
智能体　环境　验证器　元数据
- 更新文档
- 修复 oracle 的 flakiness
- 锁定会变动的依赖
- 修正提示词中的笔误
- 修复过于严格的验证器
- 消除奖励作弊漏洞
- 重新调校裁判
- 降低验证器的 flakiness
- 调整验证器资源
- 报告额外指标
- 更改奖励
- 新任务
- 修复说明不足的提示词
- 修复过度指定的提示词
- 修改数据与工具
- 调整智能体资源
版本化

每一行都有完整凭据
每次尝试的轨迹、日志、产物、奖励
结果

https://www.anthropic.com/research/demystifying-evals-for-ai-agents

评测智能体
TERMINAL-BENCH 与 HARBOR
ALEX SHAW 与 RYAN MARTEN　2026 年 10 月 26 日
提问环节
