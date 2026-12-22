---
title: "Gemini Decision 2: A frontier decision model"
source: https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-decision-2/
site: gemini
date: 2026-12-15
authors: Felix Yu
crawled: 2026-12-22
---

Today, we're releasing Gemini Decision 2, our latest decision model. It is frontier on the Artificial Analysis Decision Index, improves native multimodal and long-context accuracy, and runs faster than Gemini Decision 1. You can access it today through the [Gemini Decisions API](https://aistudio.google.com/docs/decisions-api) in [Google AI Studio](https://aistudio.google.com/prompts/new_chat?model=gemini-decision-2) and in public preview in [Gemini for business](https://docs.cloud.google.com/gemini/platform/models/capabilities/decisions), at the same price of $0.10 per 1M input tokens with $0 output tokens.

Unlike generative models that write out text word by word, a decision model takes your input (text, images, audio, video, or PDFs) along with fixed questions and directly returns probability scores for each option in one step. You can ask hundreds of yes/no, multiple-choice, or rubric-scoring questions against one shared input in milliseconds. Since we launched the Gemini Decisions API last month, teams across Google and external developers have scored more than 30 billion decisions through the API.

## Faster and more accurate

Gemini Decision 2 ties for the top spot on the Artificial Analysis Decision Index with a score of 79. It also lowers end-to-end API latency to 120-170 ms. Across our evaluations, it displays the largest gains on multi-step reasoning, 256K long-context evaluation, rubric scoring, multilingual understanding, and native multimodal tasks.

![a benchmark table showing Gemini Decisions 2 Decisions API](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-decision-2__table__light_.width-1200.format-webp.webp)

## What improves in practice

Five areas see the biggest practical jump:

1. **Long-context document and transcript evaluation:** Better reasoning lets you run dozens of compliance and rubric checks over contracts, PDFs, and multi-turn agent histories with up to 256K tokens in a single request.
2. **Image and video judgment:** Stronger visual grounding and video understanding allow agents to verify screen state before clicking and score video frames directly.
3. **Complex, knowledge-intensive tasks:** Higher scores on benchmarks like AA-Omniscience-Decision and MMLU-Pro enable fast grading of technical content and routing complex queries.
4. **Agentic routing and tool selection:** Better tool-use judgment lets agents decide when to call a tool, route a query to a faster Gemini model, or escalate to deeper reasoning.
5. **In-context ranking and retrieval:** Stronger ranking accuracy enables search and RAG pipelines to rerank candidate documents or products in a single request.

Here is how to evaluate a video across yes/no (noul), multiple-choice (choice), and rubric-scoring (score) questions in one API call:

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

See Gemini Decision 2 in action:

Gemini Decision 2 scans 100 PDF agreements in under 1 second to flag 97 signed and 3 unsigned contracts drilling into each flagged file and highlighting missing vendor signatures.

Call Router classifies incoming customer support audio across Billing, IT, Shipping, and Sales in a single forward pass with Gemini Decision 2 routing handoffs without a separate speech-to-text step.

Gemini Decision 2 evaluates 10 parallel yes/no checks looking for red cars in a video scoring 2,330 decisions in 9.7 seconds to count 10/10 passing red cars.

Gemini Decision 2 evaluates four multimodal scenarios running yes/no, 4-option choices and rubric checks in parallel to trigger downstream tool calls.

## How teams at Google are building with Gemini Decision 2

Teams across Google are adopting Gemini Decision 2 to replace custom classifiers and slower generative checks across large-scale production systems:

- **Content quality for YouTube recommendations:** YouTube uses the Decisions API to evaluate content quality signals at scale for its recommendation system. Calibrated probabilities give YouTube faster, more accurate quality signals than generative calls.
- **Selecting better offers in Shopping:** The Google Shopping retrieval team uses the Decisions API to prefer reliable, competitively priced offers over listings with high shipping fees or higher total prices. It turns a long instruction with more than 10 quality preferences into one decision: Is this offer good for buyers?

## How early adopters are using Gemini Decision 2

Across our Early Access Program on [Google AI Studio](https://aistudio.google.com/prompts/new_chat?model=gemini-decision-2) via Gemini API and [Gemini for business](https://docs.cloud.google.com/gemini/platform/models/capabilities/decisions), teams are already using Gemini Decision 2 on production workflows:

- **Sorting through long, mixed documents:** Teams run parallel policy and triage checks at once across chat threads, emails, smartphone photos, and multi-page PDFs. More reliable confidence scores clear obvious non-matches automatically and cut manual follow-up reviews.
- **Reviewing audio calls:** Operations teams score customer calls directly from audio recordings. They get quality checks, compliance flags, and call routing in one step, without running a separate speech-to-text system first.
- **Visual checks and severity grading:** Engineering teams inspect images and video to grade issue severity and cut false alarms.

## Start building today

Gemini Decision 2 costs $0.10 per 1M input tokens and $0 for output tokens, with a no-cost tier in [Google AI Studio](https://aistudio.google.com/prompts/new_chat?model=gemini-decision-2) for prototyping. Your shared input is billed once per request regardless of how many questions you evaluate, with no output-token charges or variable thinking-token bills.

- **New to Gemini Decision**: Grab an API key in [Google AI Studio](https://aistudio.google.com/api-keys), test your prompts in the [Decisions API Playground](https://aistudio.google.com/apps/bundled/gemini-decisions-api-playground?fullscreenApplet=true), and read the Python, JavaScript, and REST guides in the [Decisions API documentation](https://aistudio.google.com/docs/decisions-api).
- **Existing Gemini Decision users:** Update your model code to gemini-decision-2 and follow the [migration guide](https://aistudio.google.com/docs/decisions-api#calibration-migration).
- **Enterprise teams**: Try Gemini Decision 2 in public preview in [Gemini for business](https://docs.cloud.google.com/gemini/platform/models/capabilities/decisions) via the Gemini Decisions API on Google Cloud.
- **Developers using third-party frameworks**: Gemini Decision 2 works with [OpenRouter](https://openrouter.ai/google/gemini-decision-2), [LangChain](https://docs.langchain.com/oss/python/integrations/providers/google), [Vercel](https://ai-sdk.dev/providers/ai-sdk-providers/google), [LiteLLM](https://docs.litellm.ai/docs/providers/gemini), [Pydantic AI](https://pydantic.dev/docs/ai/models/google/), [Pipecat](https://docs.pipecat.ai/api-reference/server/classifiers/google), [LiveKit](https://docs.livekit.io/agents/integrations/google/), and [OpenCode](https://opencode.ai/), alongside the google-genai SDKs.
