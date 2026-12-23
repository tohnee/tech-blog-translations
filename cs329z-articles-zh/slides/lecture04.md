---
title: "工具使用与函数调用"
title_en: "Tool Use & Function Calling"
source: https://web.stanford.edu/class/cs329z/slides/lecture04.pdf
date: 2026-10-05
pages: 68
crawled: 2026-12-10
translated: 2026-12-23
---

# 工具使用与函数调用（Tool Use & Function Calling）

> PDF 讲义文本抽取：[lecture04.pdf](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf) · Stanford CS329Z

CS 329Z:Engineering AI Agents
工具使用
Diyi Yang

课程通知
• 项目提案示例（见 Canvas）
• 算力额度
• 特别感谢 Google、Tinker、Laude
• 后续还会有更多
• Homework 1 今天发布
• 提案截止日期为 10 月 9 日（周五）
2

本讲概览
● 收尾 RAG（5 分钟）
● 为什么需要工具？（5 分钟）
● 什么是工具？（5 分钟）
● 学习调用工具：Toolformer（15 分钟）
● 扩展到大量工具：Gorilla（10 分钟）
● 标准接口：REST、函数调用、MCP（15 分钟）
● 评测工具使用：BFCL、ToolBench、τ-bench（15 分钟）
学习目标：理解 LLM 为什么需要工具、模型如何学会调用工具、
工具如何通过标准接口暴露，以及工具使用如何被评测
3

RAG 的问题
4
检索侧
召回率上限
缺失的证据会限制智能体
索引过时
嵌入未更新
权限泄漏
使用了无权访问的内容
读取侧
迷失在中间
位置偏差
分心干扰
相似但不相关的内容
证据冲突
来源或知识相互冲突
循环侧
误差累积
早期错误影响后续决策
没有停止规则
缺乏明确的完成条件
提示词注入
检索到的文本操纵智能体

问题：我们可以使用多少篇文档？
为什么不获取大量文档然后传给 LM？

LM 无法关注整个上下文 [Liu+ 2023]
最佳闭卷（Closed-Book）表现：GPT-3.5-Turbo，约 56%
最佳 Oracle（只喂入相关文档）表现：GPT-3.5-Turbo，约 88.5%

• 检索器性能
（黄色）缓慢上升至
90% 召回率
• RAG 性能（其他
曲线）很快趋于
饱和，在 10-20 篇
文档之后。
实践中：LM 用不了很多文档

LLM 的引用与幻觉
8
• RAG 的一项独特
优势：可以
引用来源
• 这些引用
本身是由
LLM 生成的
• 所以引用也可能
是幻觉 ..
这种情况
有多常见？

9
输出易于阅读 / 在评分者看来似乎有用（1-5 分制）
但精确率和召回率都很低 ..
• RAG 的一项独特
优势：可以
引用来源
• 这些引用
本身是由
LLM 生成的
• 所以引用也可能
是幻觉 ..
这种情况
有多常见？
LLM 的引用与幻觉（Liu et al., 2023）

LLM 的引用与幻觉
10

11

12https://github.com/gkamradt/needle-in-a-haystack

RAG 的问题
13
检索侧
召回率上限
缺失的证据会限制智能体
索引过时
嵌入未更新
权限泄漏
使用了无权访问的内容
读取侧
迷失在中间
位置偏差
分心干扰
相似但不相关的内容
证据冲突
来源或知识相互冲突
循环侧
误差累积
早期错误影响后续决策
没有停止规则
缺乏明确的完成条件
提示词注入
检索到的文本操纵智能体

本讲概览
● 收尾 RAG（5 分钟）
● 为什么需要工具？（5 分钟）
● 什么是工具？（5 分钟）
● 学习调用工具：Toolformer（15 分钟）
● 扩展到大量工具：Gorilla（10 分钟）
● 标准接口：REST、函数调用、MCP（15 分钟）
● 评测工具使用：BFCL、ToolBench、τ-bench（15 分钟）
15

LLM 解决不了这些？
16
https://x.com/yuntiandeng /status/1836114401213989366

任务复杂度上升时 LLM 表现吃力
17
零样本准确率。坐标轴表示问题规模（乘法题的位数、
谜题中的房屋数和属性数，以及 DP 任务的序列长度）(Dziri et al., 2023)

为什么需要工具？
LLM 无法计算的
1. 大规模算术
2. 多步逻辑推演
3. 精确、可验证的操作
LLM 在训练中从未见过的
1. 长尾事实
2. 训练截止日期之后的事件
3. 私有与专有数据
LLM 无法触及的
1. 非语言接口（如 API、数据库）
2. 物理世界
3. 实时状态（如时间、价格、传感器）
18
智能体能做的
→ 计算器、代码解释器
→ 符号求解器、验证器
→ 确定性执行
→ 网络搜索、检索
→ 实时 API、新闻源
→ 内部语料库上的 RAG
→ 函数调用、MCP
→ 浏览器、机器人
→ 时钟、传感器、行情数据

什么是工具？
LM 所使用的工具是一个函数
接口，指向在 LM
外部运行的计算机程序，
其中 LM 生成函数调用
和输入参数，
以便使用
该工具
19
Wang, Zhiruo, Zhoujun Cheng, Hao Zhu, Daniel Fried, and Graham Neubig. "What are tools anyway? a survey from the language model perspective."arXiv preprint arXiv:2403.15452(2024).

工具使用的场景
20

基本工具使用示例
21
17,423 × 892 等于多少？
结果是 calculate(17423 × 892)
结果是 15,541,316
调用工具
返回结果calculator

本讲概览
● 收尾 RAG（5 分钟）
● 为什么需要工具？（5 分钟）
● 什么是工具？（5 分钟）
● 学习调用工具：Toolformer（15 分钟）
● 扩展到大量工具：Gorilla（10 分钟）
● 标准接口：REST、函数调用、MCP（15 分钟）
● 评测工具使用：BFCL、ToolBench、τ-bench（15 分钟）
22

LLM 可以自学使用工具（Schick et al., 2023）
23
● Toolformer 训练 LM 去
决定调用哪些 API、何时
调用、传入什么参数，
以及如何最好地
融入其结果。
● 采用自监督学习，
每个 API 只需
少量示范。

Toolformer：候选工具
• 问答系统、计算器、搜索引擎、翻译系统、日历。
24
What other name is
Pittsburgh known by?
The Steel City
War memorial
Flodden
[…] was created in
memory
of the Battle of
Flodden.
3435*235/9
89691.67
∅
Thursday, March
10, 2019
Os Melhores
Escolas em Jersey
The Best Schools
in Jersey

Toolformer：方法
• 构建一个加入了 API 调用的新数据集
• 用这个新数据集微调 GPT-J（6B）
25

Toolformer：（1）采样 API 调用
26
对于输入 𝒙，选择满足 𝑝𝑖 > 𝜏𝑠 的位置 𝑖，然后采样 API 调用
候选 𝑐𝑖
1, 𝑐𝑖
2, … 𝑐𝑖
𝑚.
Your task is to add calls to a Question Answering API to a piece of text […]
Input: Pittsburgh is known as the Steel City.
Output:
Pittsburgh is known as [QA("What other name is Pittsburgh known
by?")] the Steel City.

Toolformer：（2）执行 API 调用
27
然后我们执行这些 API 调用，并过滤掉所有
不会降低后续 token 损失 𝐿𝑖 的调用。
What other name is Pittsburgh known by? ? The Steel city
Pittsburgh is known as [QA("What other name is Pittsburgh known by?")
→ the Steel City] the Steel City.

Toolformer：（3）过滤 API 调用
28
加权交叉熵损失
比较该损失的两种差值：
保留差值大于阈值 𝜏𝑓 的 API 调用
既有 API 调用又有执行输出
不调用 API 与调用 API 但无输出

Toolformer：（3）过滤 API 调用——示例
29

示例文本与有用性得分
30

Toolformer 在多种任务上的结果
31
18.3
25.3
7.7
4.0
11.0
33.3
31.0
37.7
27.0
11.0
24.7
39.3
14.7
1.0
4.0
事实补全
问答
数学 时序 多语言
GPT-J (6B) Toolformer (6B) GPT-3 (175B)

带与不带 Toolformer 的 GPT-2 模型
32

把工具视作“词”？  Toolken GPT [Hao et al., 2024]
33
● 把每个工具表示为一个 token（“toolken”），并为其学习一个嵌入。
● 一旦某个 toolken 被触发，LM 就会补全参数，交由工具执行。

ToolkenGPT 框架
• LLM 预测下一个 token（一个普通词或一个 toolken）
34
Toolken
被预测
模式切换
生成
暂停
上下文被移至
一个新的 prompt
工具模式
prompt
示范采用
[tool](args) 语法
参数
被填充
ICL 完成
简单部分
工具执行
返回值重新
进入推理
模式

学习 Toolken 嵌入
35
“the area is 256 square feet”
s the area is 2 5 6 square feet
s′ the area is [square] [N/A] [N/A] square feet
[square]：toolken，在第一个结果 token 处被预测
ℒ(Wτ) = Σ(s,s′)∈𝒟 Σi=1…N  − log P(t′i | t<i) · 𝟙[t′i ≠ N/A]
损失只在 toolken 位置计算
训练数据：含真实工具调用（ground truth）的数据集；合成数据
[N/A]：结果 token，在损失中被跳过

涉及不同工具数量的 ToolkenGPT
36

本讲概览
● 收尾 RAG（5 分钟）
● 为什么需要工具？（5 分钟）
● 什么是工具？（5 分钟）
● 学习调用工具：Toolformer（15 分钟）
● 扩展到大量工具：Gorilla（10 分钟）
● 标准接口：REST、函数调用、MCP（15 分钟）
● 评测工具使用：BFCL、ToolBench、τ-bench（15 分钟）
37

ToolLLM：让 LLM 能使用 16k+ 个 API
38
https://github.com/OpenBMB/ ToolBench
微调 LLaMA 得到工具 LLM ToolLLaMA，并为其配备一个神经
API 检索器，为每条指令推荐合适的 API

ToolLLM：让 LLM 能使用 16k+ 个 API
39
https://github.com/OpenBMB/ ToolBench
微调 LLaMA 得到工具 LLM ToolLLaMA，并为其配备一个神经
API 检索器，为每条指令推荐合适的 API

工具使用与幻觉中出现的问题
40

Gorilla：接入海量 API 的 LLM
(Patil et al., 2023)
41

数据：扩展到大量工具
• API：HuggingFace 的 “The Model Hub”、PyTorch Hub 和 TensorFlow Hub
• 1645 个 JSON 格式的 API 调用 {domain, framework, functionality, api_name, api_call,
api_arguments, environment_requirements, example_code, performance, description}
• 用 GPT-4 生成合成指令数据
42

检索感知训练
• 微调模型去使用或忽略检索上下文
• 在指令微调期间引入正确和不正确的检索结果
• RAT 确保模型对低质量检索具有鲁棒性
43
Gorilla
推理：
zero-shot
或检索

用 AST 子树匹配度量幻觉
44

准确率提升，幻觉减少
45

学习使用工具：小结
Toolformer ToolkenGPT ToolLLM Gorilla
工具调用即文本 一个新 token ReAct 式轨迹 文本、API 调用代码
训练的
是什么 模型（GPT-J 6B） 嵌入 模型（LLaMA 7B） 模型（LLaMA 7B）
标签 自监督 真实或
合成调用 ChatGPT 轨迹 GPT-4 self-instruct
学会何时 损失过滤 嵌入 微调 微调
学会什么 微调 上下文学习 微调 微调
规模 5 个工具 234 个工具 16k 个 API 1.6k 个 API

本讲概览
● 收尾 RAG（5 分钟）
● 为什么需要工具？（5 分钟）
● 什么是工具？（5 分钟）
● 学习调用工具：Toolformer（15 分钟）
● 扩展到大量工具：Gorilla（10 分钟）
● 标准接口：REST、函数调用、MCP（15 分钟）
● 评测工具使用：BFCL、ToolBench、τ-bench（15 分钟）
47

为什么需要标准接口？
48
改造模型去适应
工具
Toolformer、ToolkenGPT、Gorilla：
每接入一个新 API 都意味着再训练一次
改变工具的
描述方式，让任何
模型都能使用它们
REST、函数调用、MCP：运行时
提供 schema，而不是按 API 逐一微调

标准接口：三代演进
49
面向人类
REST API
o 端点 + 文档
o 每个服务单独鉴权
o LLM 必须阅读文档并
手写请求
o 没有机器可读的契约
面向模型
函数调用
o 每个工具一个 JSON schema
o 模型输出名称 + 参数
o harness 负责校验并
分发
o schema 存放在代码库中
面向生态
MCP
o 一个协议，任意客户端
o 服务器暴露工具、
资源、提示词
o 运行时发现
o 一次编写，跨宿主复用
GET /v1/weather?city=SF {"name":"get_weather",
 "arguments":{"city":"SF"}}
tools/list → tools/call

REST API：基于 HTTP 的工具
50
GET  https://api.weather.com/v1/current?city=Stanford
200  {"temp_f": 74, "conditions": "sunny"}
GET 读取   POST 创建   PUT 更新   DELETE 删除
局限：模型必须知道 URL、参数名和响应结构

函数调用：以 JSON schema 表示的工具
51
Tool Schema
{ "name": "get_weather",
  "description": "Current weather",
  "parameters": {
    "type": "object",
    "properties": {
      "city": {"type": "string"} },
    "required": ["city"] } }
Model Output
{ "tool_call": {
    "name": "get_weather",
    "arguments": {"city": "Stanford"} } }
schema 工具输入   tool_call 模型输出   结果返回给模型
局限：为一个 API 编写的工具换到下一个 API 就得重写

模型上下文协议（Model Context Protocol，MCP）

MCP 架构：MCP Host、MCP Client、MCP Server

MCP：工具发现（tools/list）
54
REQUEST
{ "jsonrpc": "2.0", "id": 2,
  "method": "tools/list",
  "params": { "_meta": { … } } }
RESPONSE
{ "id": 2, "result": { "tools": [
  { "name": "weather_current",
    "title": "Weather Information",
    "description": "Current weather for a
location",
    "inputSchema": { "type": "object",
      "properties": {
        "location": {"type": "string"},
        "units": {"enum": ["metric",
"imperial"]} },
      "required": ["location"] } },
  { "name": "calculator_arithmetic", … } ],
  "ttlMs": 300000 } }
“你有哪些工具？”
• 服务器返回一个列表
• 每个工具都有名称、
描述和 JSON
inputSchema

MCP：工具执行（tools/call）
55
REQUEST
{ "jsonrpc": "2.0", "id": 3,
  "method": "tools/call",
  "params": {
    "name": "weather_current",
    "arguments": {
      "location": "Stanford",
      "units": "imperial" },
    "_meta": { … } } }
RESPONSE
{ "id": 3, "result": {
    "content": [
      { "type": "text",
        "text": "Current weather in Stanford:
         68°F, partly cloudy, wind W 8 mph" }
    ] } }
“用这些参数运行这个工具”
• name 从列出的工具中选取
• arguments 遵循其 inputSchema
• 结果是一个 content 数组，由宿主
交还给 LLM

示例：课程 LMS API → MCP 工具
56
REST 路由 MCP 工具
GET  /assignments list_assignments
GET  /submissions get_submissions
POST /grade post_grade
from fastmcp import FastMCP
import httpx

api = httpx.AsyncClient(
    base_url="https://lms.stanford.edu/api/v1")

spec = (await api.get("/openapi.json")).json()

mcp = FastMCP.from_openapi(
    openapi_spec=spec,
    client=api,
    name="Course MCP",
)

# → list_assignments, get_submissions, post_grade
https://gofastmcp.com/integrations/openapi

示例：入站与出站鉴权
57
智能体
入站 · AGENT_TOKEN
课程 MCP 服务器
出站 · LMS_TOKEN
LMS REST API
import os, httpx
from fastmcp import FastMCP
from fastmcp.server.auth.providers.jwt import StaticTokenVerifier

# outbound: server → LMS
api = httpx.AsyncClient(
    base_url="https://lms.stanford.edu/api/v1",
    headers={"Authorization":
             f"Bearer {os.environ['LMS_TOKEN']}"})

# inbound: agent → server
who_may_call = StaticTokenVerifier(tokens={
    os.environ["AGENT_TOKEN"]: {"client_id": "ta-agent"}})

mcp = FastMCP.from_openapi(openapi_spec=spec, client=api,
                           name="Course MCP", auth=who_may_call)
mcp.run(transport="http", port=8001)
https://gofastmcp.com/servers/auth/token-verification

本讲概览
● 收尾 RAG（5 分钟）
● 为什么需要工具？（5 分钟）
● 什么是工具？（5 分钟）
● 学习调用工具：Toolformer（15 分钟）
● 扩展到大量工具：Gorilla（10 分钟）
● 标准接口：REST、函数调用、MCP（15 分钟）
● 评测工具使用：BFCL、ToolBench、τ-bench（15 分钟）
58

BFCL：Berkeley 函数调用排行榜（Patil et al., 2025）
59
https://gorilla.cs.berkeley.edu/leaderboard.html   排行榜快照，2025 年 11 月

Berkeley 函数调用排行榜
• BFCL：一个全面评测 LLM
调用函数（也称工具调用）能力的框架
• 评测方式：
• 基于抽象语法树（AST）的离线评测
• 实际执行函数的真实世界评测
• 面向多步、多轮函数调用的基于状态的评测
• 数据集：
• 来源于真实使用场景
• 为函数调用建立了不同的分类体系
• 评测语言涵盖 Python、C++、Java、SQL、…
• 同时测试相关性与不相关性（所提供的函数选项均与用户查询无关的情形）
60
https://icml.cc/virtual/2025/poster/46593

函数调用示例
61
多个函数
USER
2 + 3 等于多少？
FUNCTIONS
add(a, b)
mult(a, b)
AGENT
add(a=2, b=3)
并行函数
USER
(2+3) 和 (4+5)
分别等于多少？
FUNCTIONS
add(a, b)
AGENT
add(a=2, b=3),
add(a=4, b=5)
相关性检测
USER
2*3 等于多少？
FUNCTIONS
add(a, b)
AGENT
错误：请求的是
乘法；
但只有 add 可用。

ToolBench / ToolLLM：16k 个真实 API（Qin et al., 2023）
• 从 RapidAPI 爬取 6000+ 个真实世界的 API，并整理涉及这些 API 的
逼真的人类指令
62
https://github.com/OpenBMB/ToolBench

ToolBench / ToolLLM：16k 个真实 API（Qin et al., 2023）
63

𝜏-bench：工具-智能体-用户交互（Yao et al., 2024）
64

用 Pass^k 奖励可靠性与一致性
65
P（k 次采样试验全部成功），
已知 n 次中成功 c 次
P（k 次采样试验中至少一次成功），
已知 n 次中成功 c 次

68

𝜏-bench
的演进
69

工具使用中的失败模式
单次调用
选择：选错工具，或在本
不需要工具时调用了工具
参数：编造字段、
类型或单位错误
幻觉工具：调用了并不
存在的 API
多步链
顺序：跳过前置
调用、顺序错误
恢复：反复重试同一个
失败的调用而不是退避
对话
策略：在规则禁止
行动之处行动了
交互：自行假定而不
询问用户
非确定性：一次通过，
重试时失败（pass^k）

本讲小结
✅ 为什么需要工具：LLM 在训练中没见过、或无法触及的东西
✅ Toolformer：LM 自学该调用哪些 API、何时调用、用什么参数
✅ Gorilla：在 1.6k 个 API 上训练；用 AST 匹配度量幻觉
✅ REST / 函数调用 / MCP：从手写请求到 tools/list、tools/call
✅ BFCL / ToolBench / τ-bench：单次调用、多步链、工具-智能体-用户
✅ 失败模式：错误的工具、编造的参数、错误的顺序
71
