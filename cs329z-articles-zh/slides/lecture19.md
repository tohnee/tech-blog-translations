---
title: "主动型智能体"
title_en: "Proactive Agents"
source: https://web.stanford.edu/class/cs329z/slides/lecture19.pdf
date: 2026-12-02
pages: 59
crawled: 2026-12-10
translated: 2026-12-23
---

# 主动型智能体（Proactive Agents）

> PDF 讲义文本抽取：[lecture19.pdf](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf) · Stanford CS329Z

CS 329Z:Engineering AI Agents
主动型智能体
Diyi Yang

公告
期末展示
• 12 月 9 日下午 3:30-6:30
• 展示不超过 7 分钟，另有 3 分钟问答
“Leaving the Lab”，主讲人 Braden Hancock
• 今天下午 2:35-2:50
2

本讲概览
• 为什么是现在做主动型智能体（10 分钟）
• 感知：常开循环（5 分钟）
• 建模：学习用户（15 分钟）
• 预测：下一个动作（10 分钟）
• 行动：何时出手，以及如何评判（20 分钟）
• 隐私与开放问题（5 分钟）
3
学习目标：解释主动型智能体如何利用上下文决定何时
提供帮助，并对这个决定做出评测。

个人化与主动型智能体
4
OpenClaw（开源），2026 年 1 月
Computer（Perplexity），2026 年 2 月
Gemini Spark（Google），2026 年 5 月
Siri AI（Apple），2026 年 6 月
Grok Bot（xAI），2026 年 8 月
Muse（Meta），2026 年 9 月
dots（OpenAI），2026 年 9 月
Claude Duet（Anthropic），2026 年 10 月

为什么是现在做主动型智能体
• 模型越来越擅长理解用户意图
• 长程任务成为可能
• 在后台运行模型的成本越来越低
• 智能体可以通过工具与 MCP 触达邮件、日历和文件
• 记忆让上下文跨会话延续
5

响应式与主动型智能体
响应式智能体：
等待明确指令
用户必须把一切都说明白
对你的模型很有限
主动型智能体：
预判你的需要；在你开口之前就行动
补全没说出口的目标、背景、偏好
对你的模型不断演化

响应式与主动型智能体对比
(Lu et al., 2024)

主动型智能体的益处
更高的生产率（Chen et al., 2025）
更低的提示词负担
异步工作　chatgpt pulse（Openai, 2025）

1970 年代：用户模型
良好调节器定理
（Conant & Ashby, 1970）：任何
调节另一个系统的系统，
都必须包含它的一个模型。
（Finin 的 GUMS，1979）

1980 年代：GOMS 与 KLM
KLM 与 GOMS（Card、Moran & Newell，1983）：建模专家如何达成目标

1990 年代：界面智能体
界面智能体（Maes & Kozierok，1993）：从用户过往行为中学习，并
用置信度来决定何时建议或行动。

1990 年代：混合主动系统（Horvitz，1999）
12
A　智能体行动
G　用户持有目标
p = p(G | E)　在证据 E 下目标为真

1990 年代：混合主动系统（Horvitz，1999）
1
增值自动化
2
对用户目标的不确定性
3
用户的注意力与时机
4
成本、收益、不确定性 →
理想行动
5
用对话解决关键
不确定性
6
直接调用与
终止
7
把糟糕猜测的代价降到最低
8
精确度与不确定性相称
9
一起打磨结果
10
合乎社交规范的行为
11
近期交互的记忆
12
通过观察学习

本讲概览
• 为什么是现在做主动型智能体（10 分钟）
• 感知：常开循环（5 分钟）
• 建模：学习用户（15 分钟）
• 预测：下一个动作（10 分钟）
• 行动：何时出手，以及如何评判（20 分钟）
• 隐私与开放问题（5 分钟）
14

主动型智能体
感知
观察用户：交互、日常电脑使用
建模
推断潜在结构：偏好、知识、目标、习惯
预测
预判用户接下来会做什么、需要什么
行动
决定是否帮忙、何时帮、怎么帮

主动型智能体的关键组件
环境　持续感知与观察，如屏幕、应用、日历
记忆　跨会话的用户模型，如偏好、目标、习惯
规划与推理　预测下一个建议并起草帮助内容
LLM 核心
工具　检索、编码，或在用户应用中操作电脑
智能体行动　行动且常常自发发起：建议、通知、每日简报
触发器　事件或日程表唤醒智能体
打断闸门　是否以及何时开口/插话
反馈　被接受和被拒绝的建议更新记忆

OpenClaw：Mac Mini 与云端 API
你的手机　家里的 Mac mini　云端模型 API
聊天应用
Telegram、WhatsApp、
iMessage
OpenClaw 网关
始终在线：读取文件、
控制应用
运行模型
按用量付费
消息
回复
聊天
 请求
Token
 流

OpenClaw：智能体与模板
18
指令
这份职责是什么、
到哪里为止
Skills
每次都要遵循的
步骤
插件、MCP
工具与服务，
在智能体间共享
自动化
无需被要求
就运行（例如
定时任务）
https://huggingface.co/blog/chansung/openclaw-on-demand
 https://huggingface.co/blog/chansung/openclaw-on-demand

常开智能体（Anthropic 2026）
19
这个循环：事件收件箱、定时器、记忆、权限、发件箱
https://claude.com/resources/articles/building-always-on-agents

这些组件如何拼在一起
20
始终在线：每次运行都很短暂，但循环永不停止

本讲概览
• 为什么是现在做主动型智能体（10 分钟）
• 感知：常开循环（5 分钟）
• 建模：学习用户（15 分钟）
• 预测：下一个动作（10 分钟）
• 行动：何时出手，以及如何评判（20 分钟）
• 隐私与开放问题（5 分钟）
21

常开智能体：三种设计
22
OpenClaw　Anthropic　通用用户模型
靠消息与
定时自动化唤醒　事件与定时器　用户在屏幕上
做什么
以 Markdown 文件记忆　记忆文件　关于用户的
命题，带置信度
通过 Skills、MCP 服务器行动　权限内使用工具　建议

@diyi，你的
演讲幻灯片呢？
一直在拖延
演讲幻灯片
我给你的学生 Omar 起草了一条消息：
如果你发出去，他会帮你把
演讲幻灯片做完
SAIL
研讨会
幻灯片来源：Omar Shaikh

GUM 的每一步都由 LLM 参数化
银行账单：
-$23,456
观察与审计
详细转录屏幕截图
通过情境完整性做隐私评估

检索
取回相似命题
提议
提出新命题

修订
跳过、合并或更新命题

一直在拖延
演讲幻灯片
喜欢做有趣的
幻灯片
正在和 Bichael
Mernstein 合作做 GUM
对在 AACL
演讲感到兴奋
喜欢做有趣的
幻灯片
正在和 Bichael
Mernstein 合作做 GUM
对参加 AACL 2025
感到兴奋
@diyi，你的
演讲幻灯片呢？

GUMBO：在 GUM 之上构建的主动且保护隐私的助手
我给你的学生 Omar
起草了一条消息：如果你发出去，他会把
演讲幻灯片做完
在所有学生中搜索
GUM　GUMBO
0.6
0.8
1.0
一直在拖延
演讲幻灯片
Shaikh, Omar, Shardul Sapkota, Shan Rizvi, Eric Horvitz, Joon Sung Park, Diyi Yang, and Michael S. Bernstein.  "Creating General User Models from Computer
Use." In Proceedings of the 38th Annual ACM Symposium on User Interface Software and Technology. 2025. Best Paper Honorable Mention

GUMBO：何时给出建议
𝐸 𝑈𝑖𝑛𝑡𝑒𝑟𝑟𝑢𝑝𝑡 =𝑷 𝝉 ⋅𝑩+ 1−𝑷 𝝉 ⋅(−𝑪𝑭𝑷)
𝐸 𝑈¬ 𝑖𝑛𝑡𝑒𝑟𝑟𝑢𝑝𝑡 =𝑷 𝝉 ⋅(−𝑪𝑭𝑵)+ 1−𝑷 𝝉 ⋅0
𝐸 𝑈𝑖𝑛𝑡𝑒𝑟𝑟𝑢𝑝𝑡 >𝐸 𝑈¬ 𝑖𝑛𝑡𝑒𝑟𝑟𝑢𝑝𝑡触发条件：
建议有用的
置信度
完成一个有用
建议的收益
假正例的代价
（无用的建议）
假负例的代价
（错过的有用建议）

评测 GUMBO

本讲概览
• 为什么是现在做主动型智能体（10 分钟）
• 感知：常开循环（5 分钟）
• 建模：学习用户（15 分钟）
• 预测：下一个动作（10 分钟）
• 行动：何时出手，以及如何评判（20 分钟）
• 隐私与开放问题（5 分钟）
30

下一动作预测（NAP）
32
NAP 在事件序列 ℇ={𝑒1,𝑒2,…𝑒𝑇} 上运行，
并在给定近期上下文的情况下预测未来事件
Omar Shaikh, Valentin Teutschbein, Kanishk Gandhi, Yikun Chi, Nick Haber, Thomas Robinson, Nilam Ram, Byron Reeves, Sherry Yang, Michael S. Bernstein, and
Diyi Yang. 2026. “Learning Next Action Predictors from Human-Computer Interaction.” Conference on Language Modeling (COLM 2026).

表述下一动作预测（NAP）
33
上下文；近期事件历史　新动作：预测出的事件　VLM 策略
未来上下文窗口大小　过去上下文窗口大小
 ℇ𝑡+1:𝑡+ℎ ~ 𝑝𝜃
 𝜋 ⋅|ℇ𝑡−𝑘:𝑡

NAPsack：大规模标注交互数据
34
1800 小时屏幕使用，190 万张截图，36 万条已标注动作

35
LongNAP：长上下文下一动作预测

36
𝓏retrieve ~ 𝑝𝜃 ⋅|ℇ𝑡−𝑘:𝑡
𝐷=ℛ(𝓏retrieve)
𝓏predict ~ 𝑝𝜃 ⋅|ℇ𝑡−𝑘:𝑡,𝓏retrieve,𝐷
ℇ𝑡+1:𝑡+ℎ ~ 𝜋𝜃 ⋅|ℇ𝑡−𝑘:𝑡,𝐷,𝓏predict
仅仅靠“观看与等待”就能拿到奖励

有些用户比其他用户更好预测
37
LongNAP 比基线高 39.4%

38
LongNAP 很可能会
检索自己过去上下文中
相当大的一部分，
以此来预测
用户接下来
会做什么
该用户的行为显示出一种习惯性、可能成固定模式的
做完问卷和管理 Yahoo Mail 收件箱的行为。这可能
包括在问卷里点“Next”来“Continue”，或许说明
一组问卷题目即将答完……
该用户会系统地浏览一张交互式地图，在房源详情页
查看房屋的详细照片……

本讲概览
• 为什么是现在做主动型智能体（10 分钟）
• 感知：常开循环（5 分钟）
• 建模：学习用户（15 分钟）
• 预测：下一个动作（10 分钟）
• 行动：何时出手，以及如何评判（20 分钟）
• 隐私与开放问题（5 分钟）
39

评测主动性
40
时机
何时开口
何时保持安静
边界
不该建议什么
情境完整性
相关性
该建议什么
上下文恰当性
结果
任务完成度
用户偏好

为主动型智能体评分（Lu et al., 2024）
𝑃𝑡 =𝑓𝜃 𝐸𝑡,𝐴𝑡
𝑃𝑡 表示在时刻 t 对可能任务的预测，
如果无需任务，也可以为空
𝑅𝑡 =𝑔(𝑃𝑡,𝐴𝑡)
𝑅𝑡 表示接受或拒绝，取决于
用户是否需要帮助
max
𝜃
𝔼[𝑅𝑡]
最大化
期望
接受率：

用合成数据训练主动型智能体
奖励模型：
• 人类接受或拒绝预测出的任务
• 模型学会这种判断：91.8% F1
• 然后自动给任意智能体打分

在所构建的 ProactiveBench 上的表现

同时为时机与内容评分（Tang et al., 2026）
时机：何时协助
• 录制用户活动的屏幕画面，确定干预的最佳时刻
𝐵𝑡 =𝑓𝑤ℎ𝑒𝑛 𝑈,𝑂1:𝑡 ∈{0,1}
• 评测：准确率、精确率、召回率
相关性：如何协助
• 生成贴合上下文的内容
𝐶𝑡 =𝑓ℎ𝑜𝑤 𝑈,𝑂1:𝑡 ∈𝒱
• 评测：意图准确率、语义相似度
44

45
何时/如何协助的结果

案例研究：构建主动型智能体 Coco
https://github.com/collaborative-agents/coco

主动型智能体的双智能体架构
常开观察者智能体学习在恰当的时机触发主动支持；
执行智能体按需触发
Yijia Shao, Song Bian, Junxian Guo, Jindong Jiang, Zhen Dong, Huizi Mao, Diyi Yang, and Song Han.
"Deep Personalization: Continuous Context Observation for Local Proactive Agents."

1：用户反应
• 点赞/点踩、
参与/忽略
• 对实际用户提示词的
修改
• 用户直接问 Coco
用户需要帮助 (𝑁𝑡 =1)
用户不需要帮助 (𝑁𝑡 =0)
智能体主动出声
(𝑃𝑡 ≠∅)
智能体不出声
(𝑃𝑡 =∅)
正确
检出
𝑁𝑡 =1,𝑃𝑡 ≠∅
错误
检出
𝑁𝑡 =0,𝑃𝑡 ≠∅
错过
所需
𝑁𝑡 =1,𝑃𝑡 =∅
无
响应
𝑁𝑡 =0,𝑃𝑡 =∅
观察者智能体的两个学习信号

观察者智能体的两个学习信号
2：分析
工作流
基于启发式判断的
需要协助的证据，
例如：
反复执行
同一个操作、
卡住等

深度个性化改进了主动支持
时机恰当性
为期 1 周的用户研究
N = 10
宏平均
F1 代理指标
2.59×
0.199
之前
0.515
之后

本讲概览
• 为什么是现在做主动型智能体（10 分钟）
• 感知：常开循环（5 分钟）
• 建模：学习用户（15 分钟）
• 预测：下一个动作（10 分钟）
• 行动：何时出手，以及如何评判（20 分钟）
• 隐私与开放问题（5 分钟）
51

隐私与主动型智能体
52
“如果我不认识你、不信任你，我绝不会装这东西”

隐私与主动型智能体：问题
情境隐私
符合其情境的信息流
常开观察
屏幕、消息、日历、位置
旁观者数据
其他人的消息和邮件
敏感推断
健康、财务等……
未经提示的披露
错误的行动、错误的受众/收件人
提示注入
53
https://x.com/LukeEure/status/2125793496699388180

隐私与主动型智能体：缓解措施
情境隐私
常开观察
旁观者数据
敏感推断
未经提示的披露
提示注入
54
情境完整性检查
最小化/端上/本地采集
第三方内容脱敏
敏感主题选择加入
分享前确认
不可信内容隔离

为主动型智能体做端上/本地计算
55
DGX Spark 上的 Qwen3.5-35B-A3B-FP8：TTFT 2.8 秒，延迟 7.5 秒
满足 Coco 的实时交互要求 ✓
Coco 部署　朴素部署
Yijia Shao, Song Bian, Junxian Guo, Jindong Jiang, Zhen Dong, Huizi Mao, Diyi Yang, and Song Han.
"Deep Personalization: Continuous Context Observation for Local Proactive Agents."

深入智能体系统技术栈
一块本地 GPU 既能运行观察者，又能持续用你的反馈训练它
https://nvlabs.github.io/deep-personalization/

总结
✅为什么是现在做主动型智能体
✅感知：常开循环：事件、定时器与屏幕观察
✅建模：用户模型（GUM）把观察变成命题
✅预测：下一动作是可学习的，对习惯性用户更是如此
✅行动：何时出手、如何评判：时机是难点
✅隐私：更多上下文意味着更好的帮助，也意味着更多暴露
57

主动型智能体的开放问题
主动打断的恰当时机
是什么时候？
我们怎么知道那次帮助有用？
智能体该记住什么、忘记什么、永远不用什么？
它如何安全地行动？
常开智能体用得起吗？对谁而言？
这是谁的智能体？平台旗下的智能体可能带有
某些激励偏向（例如参与度、购买）
旁观者效应：用户聊天、日历和屏幕里的
其他人也被观察到了。
58

恭喜你们读完 CS329Z : )
