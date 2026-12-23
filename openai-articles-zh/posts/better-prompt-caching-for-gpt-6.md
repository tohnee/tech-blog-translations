---
title: "为 GPT‑6 提供更好的提示词缓存"
title_en: "Better prompt caching for GPT‑6"
date: 2026-09-22
source: https://openai.com/index/better-prompt-caching-for-gpt-6/
crawled: 2026-12-22
translated: 2026-12-23
---

# 为 GPT‑6 提供更好的提示词缓存

> 原文：[Better prompt caching for GPT‑6](https://openai.com/index/better-prompt-caching-for-gpt-6/) · OpenAI 博客

GPT‑6 让持久运行的智能体能够在复杂任务上连续工作数小时，从重构代码库到产出经过充分调研的文档和演示文稿。这些智能体背后的应用会发出一系列相互衔接的 API 请求，往往把早先轮次的相同指令、工具定义和上下文一路携带下去。OpenAI 会对这类共享上下文做缓存，以便跨请求复用计算，从而缩短响应时间，并让缓存的输入 token 最多可享受 90% 的折扣。

在 GPT‑6 系列模型中，我们上线了一套改进的提示词缓存系统，默认就能带来更高的缓存命中率。现在，只要符合条件的共享前缀在 30 分钟窗口内被复用，我们就会给予缓存折扣。我们还推出了新工具，帮助开发者监控缓存表现、诊断缓存未命中，并选择提示词中有多大一部分参与缓存。

—— Mario Rodriguez，首席产品官

## 监控缓存并诊断缓存未命中

新的[提示词缓存仪表盘](https://platform.openai.com/usage?usage_section=prompt-caching)（Prompt Caching Dashboard）会显示你的应用输入有多少比例由缓存提供服务。你可以随时间追踪命中率，并用输入构成图表比较已缓存与未缓存的 token。这些视图能帮你发现缓存命中的下滑，并评估应用变更对缓存表现的影响。

![提示词缓存仪表盘，展示缓存命中率、随时间变化的缓存表现，以及输入 token 构成。](https://images.ctfassets.net/kftzwdyauwt9/29DVnNtIz2bkMRa1wWULXs/062723af9185edeb09c27071e68b589d/image__17_.png?w=3840&q=90&fm=webp)

当你看到意外的缓存未命中时，可以使用[提示词缓存诊断工具](https://developers.openai.com/api/docs/guides/prompt-caching/diagnostics)弄清楚发生了什么。把当前请求与最近的一次响应做对比，找出模型、工具、设置或输入中阻止复用的变化。受影响 token 的估计数量可以帮助你评估影响规模，并决定如何优化集成以最大化缓存命中率。

```
{
  "prompt_cache_diagnostics": {
    "type": "cache_miss",
    "reason": "tools_changed",
    "comparison_reusable_tokens": 5629,
    "cache_missed_tokens": 5629
  }
}

```

## 为你的应用优化缓存

**选择缓存什么。** 显式的缓存断点让你可以选择复用哪些提示词前缀。更新的[提示词缓存指南](https://developers.openai.com/api/docs/guides/prompt-caching)讲解了如何使用断点、已缓存前缀在多长时间内保持可用，以及工具和输入的变化会如何影响复用。

**在不破坏缓存的前提下调整推理力度。** 在 GPT‑6 模型上，你现在可以[在响应之间更改推理力度](https://developers.openai.com/api/docs/guides/reasoning?api-mode=responses#change-reasoning-mid-conversation)（reasoning effort）而不破坏缓存。遇到更难的任务时调高强度，遇到例行跟进时调低强度：只需追加一条 `configuration_update`，同时保持请求级别的推理力度不变。这样既能按任务需要调整推理量，又能保留可复用的上下文。

**在工具和指令变化时保持缓存。** 当智能体的工具使用需求发生变化时，保持工具定义、schema 和顺序稳定，早先的上下文就仍然可以复用。用 `allowed_tools` 只让相关工具可被调用，或在不需要工具时把 tool_choice 设为 none，而不是删掉定义。可以用新的开发者消息（developer message）在上下文末尾追加新指令，以覆盖较早的指令。参见我们关于[管理工具变更的指南](https://developers.openai.com/api/docs/guides/prompt-caching#manage-tools-with-append-only-updates)。

**预热缓存以降低延迟。**[预热](https://developers.openai.com/api/docs/guides/prompt-caching#prewarm-the-cache)（prewarming）会提前准备好已知上下文，让模型在请求到来时能更快开始响应。例如，应用可以在启动期间、用户提出第一个问题之前，预热共享指令、工具定义或参考资料。这把处理工作移出了用户的等待时间。

这些可选控制项建立在引擎默认表现之上，帮助你按自身工作负载定制缓存策略。

—— Arian Hanifi，首席技术官

—— Bin Fan，Agent 团队负责人

—— Eugene Mikhantyev，AI 工程师

- Strawberry Browser
- Manus
- Wordsmith

## 开始使用

- 在[提示词缓存仪表盘](https://platform.openai.com/usage?usage_section=prompt-caching)中监控缓存命中率。
- 用[诊断工具](https://developers.openai.com/api/docs/guides/prompt-caching/diagnostics)调查意外的缓存未命中。
- 按照[提示词缓存指南](https://developers.openai.com/api/docs/guides/prompt-caching)改进你的配置，或者[使用 Codex](https://developers.openai.com/api/docs/guides/prompt-caching#how-to-optimize-prompt-caching) 审查代码、应用改进并度量效果。
