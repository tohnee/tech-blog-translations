---
title: "Gemini Decision 2：前沿决策模型"
title_en: "Gemini Decision 2: A frontier decision model"
source: https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-decision-2/
site: gemini
date: 2026-12-15
crawled: 2026-12-22
translated: 2026-12-22
---

# Gemini Decision 2：前沿决策模型

> 原文：[Gemini Decision 2: A frontier decision model](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-decision-2/) · Google

今天，我们发布 Gemini Decision 2——我们最新的决策模型。它在 Artificial Analysis Decision Index 上处于前沿水平，改进了原生多模态与长上下文准确率，运行速度也快于 Gemini Decision 1。今天即可通过 [Google AI Studio](https://aistudio.google.com/prompts/new_chat?model=gemini-decision-2) 中的 [Gemini Decisions API](https://aistudio.google.com/docs/decisions-api) 使用，并在 [Gemini for business](https://docs.cloud.google.com/gemini/platform/models/capabilities/decisions) 中进入公开预览，价格保持不变：每 100 万输入 token 0.10 美元，输出 token 免费。

与逐字生成文本的生成式模型不同，决策模型接收你的输入（文本、图像、音频、视频或 PDF）以及一组固定的问题，一步直接返回每个选项的概率分数。你可以针对一份共享输入，在毫秒级时间内提出数百个是非题、多选题或评分量表（rubric）打分题。自上个月推出 Gemini Decisions API 以来，Google 内部各团队和外部开发者已通过该 API 完成了超过 300 亿次决策评分。

## 更快、更准确

Gemini Decision 2 以 79 分并列 Artificial Analysis Decision Index 榜首，并将端到端 API 延迟降至 120–170 毫秒。在我们的评估中，它在多步推理、256K 长上下文评估、评分量表打分、多语言理解和原生多模态任务上的提升最为显著。

![展示 Gemini Decisions 2 Decisions API 的基准测试表格](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-decision-2__table__light_.width-1200.format-webp.webp)

## 实际应用中的改进

以下五个领域在实际应用中提升最为显著：

1. **长上下文文档与转写文本评估：** 更强的推理能力让你可以在单个请求中，对合同、PDF 以及最长 256K token 的多轮智能体历史记录执行数十项合规与评分量表检查。
2. **图像与视频判断：** 更强的视觉 grounding 与视频理解，让智能体能在点击前核验屏幕状态，并直接对视频帧打分。
3. **复杂、知识密集型任务：** 在 AA-Omniscience-Decision、MMLU-Pro 等基准上的更高分数，可用于快速批改技术内容、路由复杂查询。
4. **智能体路由与工具选择：** 更好的工具使用判断力，让智能体能决定何时调用工具、把查询路由给更快的 Gemini 模型，或升级到更深的推理。
5. **上下文内排序与检索：** 更高的排序准确率，让搜索和 RAG 管线能在单个请求中对候选文档或商品进行重排。

下面展示了如何在一次 API 调用中，对一段视频同时进行是非题（noul）、多选题（choice）和评分量表打分（score）：

```py
from google import genai


client = genai.Client(http_options={"api_version": "v1beta"})


result = client.decisions.create(
    model="gemini-decision-2",
    input=[
        {
            "type": "video",
            "uri": "https://storage.googleapis.com/generativeai-downloads/videos/ForBiggerBlazes.mp4",
            "mime_type": "video/mp4",
            "resolution": "low",
        },
    ],
    questions={
        "has_fire": {
            "type": "noul",
            "instructions": "Does the video show fire or flames?",
        },
        "format": {
            "type": "choice",
            "instructions": "Classify the video format.",
            "criteria": {
                "advertisement": "Product ad or commercial.",
                "tutorial": "How-to guide or walkthrough.",
                "news": "News report or interview.",
            },
        },
        "action_intensity": {
            "type": "score",
            "instructions": "Rate the visual action intensity of the clip.",
            "criteria": [
                "Calm scene with minimal motion.",
                "Moderate movement or cuts.",
                "Fast-paced action with dramatic effects.",
            ],
        },
    },
)


print("has_fire:", round(result.answers["has_fire"].noul, 2))
print("format:", result.answers["format"].choice)
intensity = result.answers["action_intensity"]
print(f"intensity={intensity.score:.2f} confidence={intensity.confidence:.2f}")
```

来看看 Gemini Decision 2 的实际表现：

Gemini Decision 2 在 1 秒内扫描 100 份 PDF 协议，标记出 97 份已签署和 3 份未签署的合同，并深入每份被标记的文件、高亮出缺失的供应商签名。

Call Router 借助 Gemini Decision 2 在单次前向传播中，将来电客服音频按 Billing、IT、Shipping、Sales 分类并路由转接，无需单独的语音转文字步骤。

Gemini Decision 2 并行评估 10 项是非检查（在视频中寻找红色汽车），9.7 秒内完成 2,330 次决策评分，数出 10/10 辆通过的红色汽车。

Gemini Decision 2 评估四个多模态场景，并行运行是非题、四选项多选题和评分量表检查，以触发下游工具调用。

## Google 内部团队如何用 Gemini Decision 2 进行构建

Google 内部各团队正在采用 Gemini Decision 2，在大规模生产系统中替换自定义分类器和更慢的生成式检查：

- **YouTube 推荐的内容质量：** YouTube 使用 Decisions API 为其推荐系统大规模评估内容质量信号。校准过的概率为 YouTube 提供了比生成式调用更快、更准确的质量信号。
- **在 Shopping 中挑选更好的商品报价：** Google Shopping 检索团队使用 Decisions API，优先选择可靠且价格有竞争力的报价，而不是运费更高或总价更高的商品。它把一条包含 10 多项质量偏好的长指令变成一个决策：这个报价对买家来说划算吗？

## 早期用户如何使用 Gemini Decision 2

在 [Google AI Studio](https://aistudio.google.com/prompts/new_chat?model=gemini-decision-2)（通过 Gemini API）和 [Gemini for business](https://docs.cloud.google.com/gemini/platform/models/capabilities/decisions) 的早期访问计划中，各团队已经在生产工作流中使用 Gemini Decision 2：

- **翻查冗长混杂的文档：** 团队跨聊天记录、邮件、手机照片和多页 PDF，一次性并行执行策略与分诊检查。更可靠的置信度分数可以自动筛除明显不匹配的条目，减少人工复核工作量。
- **审听通话录音：** 运营团队直接根据录音对客户通话打分，一步获得质量检查、合规标记和通话路由，无需先运行一套单独的语音转文字系统。
- **视觉检查与严重度分级：** 工程团队检查图像和视频，为问题严重度分级并减少误报。

## 今天就开始构建

Gemini Decision 2 的价格为每 100 万输入 token 0.10 美元、输出 token 免费，[Google AI Studio](https://aistudio.google.com/prompts/new_chat?model=gemini-decision-2) 提供免费额度用于原型验证。无论你评估多少个问题，共享输入每次请求只计费一次，没有输出 token 费用，也没有浮动不定的思考 token 账单。

- **初次接触 Gemini Decision：** 在 [Google AI Studio](https://aistudio.google.com/api-keys) 获取 API 密钥，在 [Decisions API Playground](https://aistudio.google.com/apps/bundled/gemini-decisions-api-playground?fullscreenApplet=true) 测试提示词，并阅读 [Decisions API 文档](https://aistudio.google.com/docs/decisions-api)中的 Python、JavaScript 和 REST 指南。
- **已有的 Gemini Decision 用户：** 将你的模型代码更新为 gemini-decision-2，并遵循[迁移指南](https://aistudio.google.com/docs/decisions-api#calibration-migration)。
- **企业团队**：通过 Google Cloud 上的 Gemini Decisions API，在 [Gemini for business](https://docs.cloud.google.com/gemini/platform/models/capabilities/decisions) 公开预览中试用 Gemini Decision 2。
- **使用第三方框架的开发者**：Gemini Decision 2 兼容 [OpenRouter](https://openrouter.ai/google/gemini-decision-2)、[LangChain](https://docs.langchain.com/oss/python/integrations/providers/google)、[Vercel](https://ai-sdk.dev/providers/ai-sdk-providers/google)、[LiteLLM](https://docs.litellm.ai/docs/providers/gemini)、[Pydantic AI](https://pydantic.dev/docs/ai/models/google/)、[Pipecat](https://docs.pipecat.ai/api-reference/server/classifiers/google)、[LiveKit](https://docs.livekit.io/agents/integrations/google/)和 [OpenCode](https://opencode.ai/)，并同时支持 google-genai SDK。
