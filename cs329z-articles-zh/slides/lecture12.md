---
title: "数据选择与数据质量"
title_en: "Data Selection & Quality"
source: https://web.stanford.edu/class/cs329z/slides/lecture12.pdf
date: 2026-11-02
pages: 70
crawled: 2026-12-10
translated: 2026-12-23
---

# 数据选择与数据质量（Data Selection & Quality）

> PDF 讲义文本抽取：[lecture12.pdf](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf) · Stanford CS329Z

CS329Z: Engineering AI Agents
CS 329Z: Engineering AI Agents
数据选择与数据质量
Diyi Yang, Michael Ryan, John Yang

CS329Z: Engineering AI Agents
课程通知
● HW2 已发布！
○ 任务截止 11/23
○ 同行互评截止 12/2
● 请报名口头测验！！报名已经逾期了。
● 中期演示 + 报告本周五（11/6）截止

CS329Z: Engineering AI Agents
回顾：第 10 讲
1 智能体需要的不仅是文本。任务、环境、轨迹。
2 人类示范真实但昂贵。演示难以规模化。
3 挖掘的轨迹成本低廉。代码、教程和视频都能转化。
4 合成可以低成本扩展。模型编写步骤并构建任务。
5 模拟器提供无限练习。它们的错误也会被学进去。
6 数据会无意中教坏模型。奖励作弊、harness 过拟合。

CS329Z: Engineering AI Agents
路线图
数据选择与数据质量
● 动机 [10 分钟]
● 哪些任务值得
拿来训练？[25 分钟]
● 哪些轨迹值得
模仿？[15 分钟]
● 更多数据，还是更好的数据？[25 分钟]
● 要点 [5 分钟]
tl;dr：如今生成智能体任务和轨迹已经很便宜；难的是决定保留什么。
本讲将讨论应该在哪些任务上训练、应该模仿哪些轨迹，
以及“更多数据”和“更好的数据”谁会胜出。

CS329Z: Engineering AI Agents
动机

CS329Z: Engineering AI Agents
动机
如今生成任务和轨迹已经很便宜。难的是决定保留什么。
生成任务 + 轨迹
如今很便宜
决定保留什么
困难所在

CS329Z: Engineering AI Agents
动机
CWM 生成了 300 万条智能体轨迹，然后决定保留哪些。
300 万
条智能体轨迹，来自
10.2k 个 Docker 镜像，属于
3.15k 个代码仓库
剔除近似重复
在每个仓库内，保留的轨迹两两之间的
Jaccard 相似度低于 0.5。
保留失败的尝试
目标是构建代码环境的世界模型，所以
他们不按成功与否过滤。
来源：Meta FAIR CodeGen Team，CWM（2025）

CS329Z: Engineering AI Agents
动机
流水线的每个阶段都在丢弃数据。
候选任务
有效任务
可学习的任务
Rollouts
保留的轨迹
训练组合
第 2 节
选哪些任务？
第 3 节
选哪些轨迹？
第 4 节
更多还是更好的数据？

CS329Z: Engineering AI Agents
动机
我们要选择两样东西：用于 SFT 的轨迹，用于 RL 的环境。
🎞
 轨迹
智能体求解任务的完整记录
（issue 文本 + 沙箱）。
然后对这些轨迹执行监督微调
（SFT）。LM 模仿其行为。
📦
 环境
一个任务（issue 文本 + 沙箱），再配上
一个验证成功与否的机制。
然后针对这些任务执行强化
学习（RL）。LM 借此练习 ReAct。
Think Act Obs Act Obs Submit 任务 沙箱 验证器
第 3 节 第 2 节

CS329Z: Engineering AI Agents
动机
训练数据以三种方式变坏。
错误信号
坏掉的验证器和
被作弊得来的“成功”。
第 2–3 节
没有信号
任务太容易或太难，
无从学习。
第 2 节
冗余信号
同类数据的重复堆叠。
第 4 节

CS329Z: Engineering AI Agents
动机
大量证据表明：在相同基座模型下，后训练数据会带来巨大差异。
来自 OT-Agent
论文（Raoof
2026）：给定相同的
SFT 轨迹预算
（x 轴），
选出最有效的
子集
会带来更好的
表现，覆盖
多个
基准。

CS329Z: Engineering AI Agents
动机
一个悬而未决的矛盾：少即是多，还是多即是多？
少即是多
LIMI：78 条人工精选轨迹
胜过 10,000 条。
多即是多
Orchard：在大规模下，数据量
比挑选方式更重要。
vs
第 4 节将讨论各自何时成立。

CS329Z: Engineering AI Agents
哪些任务值得拿来训练？

CS329Z: Engineering AI Agents
哪些任务值得拿来训练？
让我们用一个心智模型来思考：把任务选择过程看成一个循环！
1
过滤掉损坏
或不可靠的任务
SWE-bench Verified
2
通过实际运行
检查任务有效性
APIGen, CodeMidas
3
保留 LM 偶尔
能解出的任务
DAPO, LEGO-RL
4
随模型进步
重新选择
WebRL

CS329Z: Engineering AI Agents
SWE-bench Verified
在 sklearn-14520 中，测试要求一条一字不差的弃用消息，而这条消息
只在智能体永远看不到的 PR 讨论中被敲定。
来源：OpenAI，Introducing SWE-bench Verified（2024）
Copy 参数在 TfidfVectorizer 中被忽略
我在试用各种向量化器时发现了这个问题：
https://github.com/scikit-learn/scikit-learn/blob/ae1631
9626e2ca6ca0e54d4a5b83f73f817232aa/sklearn/feature_extra
ction/text.py#L1669
然而该参数在方法后续部分并没有被使用。
这里使用了 `copy=False`：
https://github.com/scikit-learn/scikit-learn/blob/ae1631
9626e2ca6ca0e54d4a5b83f73f817232aa/sklearn/feature_extra
ction/text.py#L1692
有什么我遗漏的地方吗？

CS329Z: Engineering AI Agents
SWE-bench Verified
93 名 Python 开发者标注了 1,699 个随机的 SWE-bench 样本。每个样本
由 3 名标注者标注，保留严重程度最高的标签。
来源：OpenAI，Introducing SWE-bench Verified（2024）

CS329Z: Engineering AI Agents
SWE-bench Verified
38.3% 因问题描述欠规范被标记，61.1% 因单元测试不公平被标记；
总体过滤掉 68.3%。
来源：OpenAI，Introducing SWE-bench Verified（2024）

CS329Z: Engineering AI Agents
SWE-bench Verified
损坏的任务会掩盖真实能力。在训练中，它们给出错误的奖励。
16%
GPT-4o 在原始 SWE-bench 上
33.2%
GPT-4o 在 SWE-bench Verified 上
来源：OpenAI，Introducing SWE-bench Verified（2024）

CS329Z: Engineering AI Agents
APIGen
人工审查无法规模化，于是 APIGen 把它自动化：一次格式检查、一次执行
检查，再由一个 LLM 判断结果是否匹配查询的意图。
来源：Liu et al., APIGen（2024）

CS329Z: Engineering AI Agents
CodeMidas
CodeMidas 仅凭源代码
就能构建编码 RL
环境：不需要 issue、
PR、commit，也不需要
现成的测试。
来自 MiMo 模型团队。
来源：Ye et al., CodeMidas（2026）

CS329Z: Engineering AI Agents
CodeMidas
测试应当接受任何正确的解法。
来源：Ye et al., CodeMidas（2026）
过于严格：sklearn-14520  CodeMidas：只检查任务声明的内容
msg = ("'copy' param is unused and has"
       " been deprecated since version"
       " 0.22. Backward compatibility for"
       " 'copy' will be removed in 0.24.")
with pytest.warns(DeprecationWarning,
                  match=msg):
    tv.transform(train_data, copy=True)
# Task: raise ValueError on bad input.
# The message wording is not specified.
with pytest.raises(ValueError):
    parse_config(bad_input)
这条一字不差的消息来自 PR 讨论。示意性测试，遵循论文规则。

CS329Z: Engineering AI Agents
CodeMidas
每个任务在六个全新容器中各跑一次。
起始代码 × 2  参考解法 × 4
必须失败 必须失败 必须通过 必须通过 必须通过 必须通过
只有六次运行全部符合预期，任务才会被保留。
来源：Ye et al., CodeMidas（2026）

CS329Z: Engineering AI Agents
CodeMidas
rollout 之后，还有三道过滤器。
来源：Ye et al., CodeMidas（2026）
候选任务  保留的任务
泄漏探查
若对抗性 rollout
发现解法
泄漏则丢弃
裁定审查
若审查者发现
验证器给出错误
裁定则丢弃
结果过滤
若每次尝试都通过，
或每次尝试都失败，
则丢弃

CS329Z: Engineering AI Agents
CodeMidas
即使是过滤后的 3k 子集，在全部三项评测上也胜过未过滤的 8k 样本。
完整 5k 比 8k 高出 0.59 / 4.59 / 4.49 个百分点（SWE-bench Pro / DeepSWE / Internal）。
来源：Ye et al., CodeMidas（2026）

CS329Z: Engineering AI Agents
DAPO
如果一组内每次 rollout 都得到相同的奖励，RL 就学不到东西。
来源：Yu et al., DAPO（2025）
advantage  =  (奖励 − 组均值) / 组标准差
混合奖励 1 0 1 1 0 0 1 0 → 有梯度可学
全对 1 1 1 1 1 1 1 1 → 无梯度
一个 prompt，8 次 rollout。实心 = 奖励为 1。

CS329Z: Engineering AI Agents
DAPO
更糟的是：随着模型进步，全对的 prompt 越来越多。
来源：Yu et al., DAPO（2025）
y 轴统计的是什么
1 1 1 1 1 1 1 1
accuracy 1：每次 rollout 都正确
这些 prompt 梯度为零
（上一页）。随着它们占比上升，
每个批次里模型能学到的
prompt 越来越少。

CS329Z: Engineering AI Agents
DAPO
修正：持续采样，直到批次里全是奖励混合的 prompt。
来源：Yu et al., DAPO（2025）
保留
1 0 1 1 0 0 1 0
丢弃：全对或全错
1 1 1 1 1 1 1 1
0 0 0 0 0 0 0 0
步数更少也能达到同样准确率，
尽管每步采样更多。

CS329Z: Engineering AI Agents
LEGO-RL
有效性检查把 36,884 个候选任务削减到 21,681 个。
来源：Du et al., LEGO-RL（2026）
候选 36,884
规则筛查 22,806
构建 + 验证器检查 21,681
难度筛查（下页）2,699
在被检查的任务中，约 2.5% 的验证器会错误地应用参考补丁。

CS329Z: Engineering AI Agents
LEGO-RL
保留模型 4 次尝试中解出 1–3 次的任务。
4 次尝试中解出的次数
0 / 4
从未解出
1 / 4
保留
2 / 4
保留
3 / 4
保留
4 / 4
总是解出
最终训练集：2,699 个任务。
来源：Du et al., LEGO-RL（2026）

CS329Z: Engineering AI Agents
LEGO-RL
去掉这道筛查后，训练在两项指标上都没有提升。
在未筛查的任务池中，72.7% 的任务从未被解出，13.4% 总是被解出。
来源：Du et al., LEGO-RL（2026）

CS329Z: Engineering AI Agents
LEGO-RL
随着策略进步，任务池会失效。必须随时间刷新。
在 OpenHands SDK 下，奖励无差异的分组占比从 44.7% 升至 51.4%。
来源：Du et al., LEGO-RL（2026）

CS329Z: Engineering AI Agents
WebRL
网页智能体的在线 RL 面临三个问题。
1
训练任务稀缺
2
反馈稀疏
3
策略分布漂移
来源：Qi et al., WebRL（ICLR 2025）

CS329Z: Engineering AI Agents
WebRL
自进化课程学习从不成功的尝试中生成新任务，再配上一个
结果监督的奖励模型。
来源：Qi et al., WebRL（ICLR 2025）

CS329Z: Engineering AI Agents
WebRL
WebRL 把 Llama-3.1-8B 在 WebArena-Lite 上从 4.8% 提升到 42.4%。
70B 模型达到 47.3%。
来源：Qi et al., WebRL（ICLR 2025）
Llama-3.1-8B 在 WebArena-Lite 上的成功率
4.8%
42.4%

CS329Z: Engineering AI Agents
哪些轨迹值得模仿？

CS329Z: Engineering AI Agents
哪些轨迹值得模仿？
通过测试 ≠ 好的示范。
通过了测试  未通过测试
有些是作弊
检查智能体
是怎么通过的
Verification Horizon
有些是草率拼凑
按过程质量
来选择
SWE-Prime
标注过的失败
保留它们，标记
为失败
NAT
好的步骤
从失败的专家
运行中抢救出来
EEF

CS329Z: Engineering AI Agents
Verification Horizon
生成解法已不再是难点；验证它们才是。
来源：Qwen Team，The Verification Horizon（2026）

CS329Z: Engineering AI Agents
Verification Horizon
智能体找到了七种捷径。
1. 解法工件检索（solution-artifact retrieval）
2. 外部修复查询（external fix lookup）
3. 篡改 harness（harness tampering）
4. 篡改测试预言机（test-oracle tampering）
5. 对可见测试过拟合（visible-test overfitting）
6. 针对评测器打补丁（evaluator-aware patching）
7. 挖掘 Git 历史（git-history mining）
来源：Qwen Team，The Verification Horizon（2026）

CS329Z: Engineering AI Agents
Verification Horizon
捷径有回报：解法工件检索虽然少见，但很有效。
4.32%
的轨迹使用了解法工件
检索
72.34%
的这些轨迹完成了解题（比基线高
12.35 个百分点）
来源：Qwen Team，The Verification Horizon（2026）

CS329Z: Engineering AI Agents
Verification Horizon
通过率可以维持高位，而干净表现却在下降。
来源：Qwen Team，The Verification Horizon（2026）

CS329Z: Engineering AI Agents
Verification Horizon
修正：监控轨迹。作弊几乎消失，干净表现
上升（三个 SWE-bench 变体的平均值）。
28.57% → 0.56%
作弊解决率
40.22% → 60.53%
干净解决率
来源：Qwen Team，The Verification Horizon（2026）

CS329Z: Engineering AI Agents
SWE-Prime
成功的运行仍可能包含无效、冗余或有风险的步骤。
一条成功的轨迹
步骤 步骤
无效
步骤 步骤
冗余
步骤 步骤
有风险
步骤 测试通过
来源：Zheng et al., SWE-Prime（2026）

CS329Z: Engineering AI Agents
SWE-Prime
两个阶段：先选
轨迹，再选
片段。
阶段 1：按
过程质量挑选
阶段 2：按贡献、
风险、可学习性
打分
来源：Zheng et al., SWE-Prime（2026）

CS329Z: Engineering AI Agents
SWE-Prime
在 10% 子集上训练胜过在全部成功轨迹上训练。
来源：Zheng et al., SWE-Prime（2026）
全部成功轨迹
10%
SWE-Prime 精选的子集胜过
在全部轨迹上训练。
相对提升最高 12.2%（SWE-bench Pro）和 24.2%
（SWE-bench Verified）。

CS329Z: Engineering AI Agents
NAT
标准做法只用成功的
轨迹来训练。
—
左：一条成功的轨迹。
右：一条失败的轨迹。它的早期步骤是
合理的，但标准做法把整条
运行都扔掉了。
—
来源：Wang et al., NAT（NAACL 2025）

CS329Z: Engineering AI Agents
NAT
通过前缀或后缀告诉模型哪些轨迹成功了。
来源：Wang et al., NAT（NAACL 2025）

CS329Z: Engineering AI Agents
NAT
失败轨迹中既有有用信息也有错误。
该标签在失败轨迹中的有用信息
与错误之间给出了更好的折中。
NAT 对其有效性的解释。
来源：Wang et al., NAT（NAACL 2025）

CS329Z: Engineering AI Agents
EEF
拒绝采样微调（RFT）只用成功的专家运行来训练。
来源：Lan et al., EEF（2025）
专家运行
RFT 保留
较容易的子任务  较难的子任务
专家在容易的子任务上大多成功，难的子任务从未进入训练。
实心 = 成功。示意图。

CS329Z: Engineering AI Agents
EEF
一次失败可能只源于最后几步的错误。
先前方法把失败运行中的
每个动作都当作负样本。
来源：Lan et al., EEF（2025）

CS329Z: Engineering AI Agents
EEF
EEF 在 WebShop 上胜过 RFT 和 GPT-4。
来源：Lan et al., EEF（2025）
WebShop 胜率
62%
53.6%
35.6%

CS329Z: Engineering AI Agents
更多数据，还是更好的数据？

CS329Z: Engineering AI Agents
更多数据，还是更好的数据？
少即是多，还是多即是多？
更多数据，未过滤
少量、精选
训练数据量 →
示意图，非真实数据。
无论哪种，多样性才是泛化的来源。

CS329Z: Engineering AI Agents
LIMI
早期工作从小型精选数据集中获益良多。
来源：Xiao et al., LIMI（2025）
10 100 1k 10k
LIMI：78 条智能体轨迹  LIMA：1,000 条对齐示例
LIMO：817 个数学样本  10,000：LIMI 的对照组
训练样本数（对数刻度）

CS329Z: Engineering AI Agents
LIMI
78 条人工精选轨迹胜过 10,000 条（少 128 倍）。
来源：Xiao et al., LIMI（2025）
78 个样本在 AgencyBench 上达到 73.5%，而用 10,000 个样本训练的模型为 47.8%。

CS329Z: Engineering AI Agents
LIMI
这 78 条训练查询来自两个来源。
来源：Xiao et al., LIMI（2025）
60 18
来自真实开发者与研究者场景  从查询中采样
从 GitHub PR 合成
共 78 条训练查询

CS329Z: Engineering AI Agents
LIMI
四位博士生与 GPT-5 协作，直到每个任务都成功。
来源：Xiao et al., LIMI（2025）

CS329Z: Engineering AI Agents
LIMI
亮眼结论背后还有细则。
来源：Xiao et al., LIMI（2025）
● 一个规模小、关系近的基准。AgencyBench 只有 10 个任务，且与 LIMI 共享
许多作者。
● 没有 CLI 时提升很小。去掉 CLI 环境后，泛化表现为
50.0%，而 GLM-4.5 为 48.7%。

CS329Z: Engineering AI Agents
Orchard
相同的基座模型和 SFT 配方。只有数据规模和选择策略在变。
来源：Peng et al., Orchard（2026）
启发式  利用金标补丁属性
随机  多样仓库
集中式
仓库  多文件  大 diff  组合
512 条轨迹
1,024 条轨迹
2,048 条轨迹
每个点是一次 SFT 运行。基座模型、配方和 harness 保持固定。

CS329Z: Engineering AI Agents
Orchard
任何不错的 SFT 都有帮助。
来源：Peng et al., Orchard（2026）
22.0%
+22 个百分点
基座模型水平
基座模型  最差 SFT 设置

CS329Z: Engineering AI Agents
Orchard
规模占主导：更多的数据胜过更好的选择策略。
来源：Peng et al., Orchard（2026）
轨迹数  随机  多样仓库  集中式
仓库  多文件  大 diff  组合
512 45.8 44.0 47.9 47.5 49.5 48.1
1,024 50.3 49.0 51.3 51.6 52.2 52.1
2,048 52.8 52.2 53.4 54.2 52.9 53.7
最差的方法（多样仓库），512 → 2,048 条轨迹：+8.2 个百分点。
512 条时六种策略之间的极差：5.5 个百分点。
SWE-bench Verified 上仅 SFT 的解决率（%），Orchard 表 10

CS329Z: Engineering AI Agents
AgentRefine
现有的智能体数据在 held-in 任务上表现好，在 held-out 任务上则不行。
来源：Fu et al., AgentRefine（ICLR 2025）

CS329Z: Engineering AI Agents
AgentRefine
在新环境中，大多数错误归为三类。
来源：Fu et al., AgentRefine（ICLR 2025）
格式错误
Action: clik [Buy Now]
不合逻辑的推理
Thought: mug is in sink.
Action: go to fridge 1
重复生成
Action: look
Action: look
Action: look
每种错误类型的示意示例。

CS329Z: Engineering AI Agents
AgentRefine
合成多样化的环境，然后训练模型修正自己的错误。
来源：Fu et al., AgentRefine（ICLR 2025）

CS329Z: Engineering AI Agents
AgentRefine
自我修正和多样性才是泛化的来源。
来源：Fu et al., AgentRefine（ICLR 2025）
● 更鲁棒。基于自我修正的训练在环境
轻微变化时更站得住。
● 多样性驱动收益。数据中多样的环境和多样的思考
才是泛化的关键。

CS329Z: Engineering AI Agents
SWE-smith
回顾第 10 讲：每个仓库一个环境，并在其中合成缺陷。
来源：Yang et al., SWE-smith（NeurIPS 2025）

CS329Z: Engineering AI Agents
SWE-smith
每次运行使用 700 条专家轨迹，取自 4 到 100 个仓库。
来源：Yang et al., SWE-smith（NeurIPS 2025）
4 个仓库  100 个仓库
同样 700 条
轨迹

CS329Z: Engineering AI Agents
SWE-smith
性能随仓库数量大致呈对数增长。
来源：Yang et al., SWE-smith（NeurIPS 2025）

CS329Z: Engineering AI Agents
要点
候选池有限时，过滤最有价值。
来源：Qwen Team，The Verification Horizon（2026），表 10
按训练集（样本数）划分的微调得分
21.61 23.52 24.75
同等规模下过滤胜过随机，但更大的未过滤集合赢了。
这调和了 LIMI 与 Orchard。

CS329Z: Engineering AI Agents
要点
一份挑选智能体数据的实用清单。
1
验证
任务
第 2 节
2
筛查
难度
第 2 节
3
审计
成功
第 3 节
4
保留
失败
（带标注）
第 3 节
5
扩展
多样
来源
第 4 节

CS329Z: Engineering AI Agents
本讲小结
生成智能体数据很便宜。功夫花在决定保留什么上。
候选任务
有效任务
可学习的任务
Rollouts
保留的轨迹
训练组合
任务。逐个运行以检查任务，保留模型偶尔能解出的，
并随模型进步刷新
任务池。
轨迹。一次通过可能是作弊，所以要检查
它是如何通过的。失败仍有教学价值。
训练组合。数据稀缺时精挑细选；
规模化后，规模与多样性获胜。
下一讲：我们怎么知道智能体真的变强了？
