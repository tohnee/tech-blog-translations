---
title: "Perplexity 如何用 Realtime API 为数百万人带来语音搜索"
title_en: "How Perplexity Brought Voice Search to Millions Using the Realtime API"
date: 2026-03-25
source: https://developers.openai.com/blog/realtime-perplexity-computer/
crawled: 2026-12-22
translated: 2026-12-22
---

# Perplexity 如何用 Realtime API 为数百万人带来语音搜索

> 原文：[How Perplexity Brought Voice Search to Millions Using the Realtime API](https://developers.openai.com/blog/realtime-perplexity-computer/) · OpenAI 开发者博客

在 Perplexity，我们非常在意打造用起来令人惊艳的产品。对于我们的智能体浏览器 [Perplexity Comet](https://www.perplexity.ai/comet)，以及我们强大、通用的数字员工 [Perplexity Computer](https://www.perplexity.ai/products/computer)，很关键的一环就是让它们完全可以通过语音使用。只需说出你想要什么、把任务交出去、然后看着它完成，这种感觉有一种独特的满足感。我们看好语音作为一种界面，因为它让实际的交互离魔法更近了一点。

我们在生产环境中使用 [Realtime-1.5](https://developers.openai.com/api/docs/guides/realtime)，把这种魔法带给了 Perplexity 每月管理的数百万次语音会话。看着语音使用量通过 Computer 界面的增长，既令人兴奋又很有教育意义。我们将分享几个到目前为止让我们意外的发现。我们也鼓励你试试 [Realtime-1.5](https://developers.openai.com/api/docs/models/gpt-realtime-1.5)，并与我们分享你的心得。

## 1. 想清楚你的上下文管理策略

长内容——尤其是信息密集的多小时播客——是我们上下文管理最明确的试金石之一。我们想让播客转录稿可以通过语音使用：用户可以随时切入，问两个半小时处某个时刻讲了什么，并得到连贯的回答。

你没法把整份转录稿塞进上下文。我们的第一版做法是分大块发送。我们很快发现，大的更新会以「全有或全无」的方式失败。如果你试图把一个 10,000 token 的更新塞进只剩 5,000 token 空间的窗口，模型会丢掉之前全部的历史。这让大块更新风险高得多，因为一次超限的更新可能整块抹掉上下文，而不是让系统更优雅地遗忘。

于是我们换了思路。不再发送大更新，而是把所有内容拆成小得多的 2,000 token 块，增量喂入。这开销更大，但行为稳定得多。截断真的发生时，它只会修剪一点历史，而不是清空一切。

我们还学到一个细微之处：并非所有上下文都该以同样的方式进入模型。使用 `conversation.item.create` 更新上下文时，`item.type: "message"` 有三种角色：`system`、`user` 和 `assistant`。这些角色告诉模型它看到的是哪类消息。`system` 用于指令和行为塑造，`user` 用于终端用户输入，`assistant` 用于模型生成的输出。

当我们搞错时，交互就开始显得不对劲。如果太多上下文以 `user` 身份进入，模型表现得好像用户在逐段朗读每一块文本——包括网页片段和评论——而不是基于这些材料简单地提一个问题。如果太多内容以 `system` 身份进入，则恰恰相反：模型分不清哪些是它本身「知道」的、哪些是作为上下文提供的、哪些是用户此刻真正在问的。

浏览流程就是一个很好的例子。当某人滚动页面时，我们持续把屏幕上的内容更新给模型。如果这些全被框定为用户输入，模型就开始表现得像用户把每一段都念了出来。这不是正确的心智模型。我们希望系统感觉像是在后台感知着页面，然后在用户提问时自然作答。说到底，这更多关乎把会话语义搞对，而不是上下文的原始体量。

## 2. 跨产品端统一音频标准

Perplexity 有多个产品端，例如 Ask、Comet 和 Computer。每一个都构建在不同的客户端技术栈上。Swift、TypeScript、Rust 和 C++ 产生的原生音频缓冲区各不相同。当我们放任每个客户端各自向 Realtime API 发送原始或原生音频格式时，性能上出现了不一致。

我们最终用 Rust 构建了一个 SDK，把这些平台差异抽象掉，确保每个客户端发给 API 的是同一份音频契约。具体来说，这意味着在波形到达服务器之前先做处理：重采样到 48 kHz 单声道，匹配 Opus 编解码器偏好和 WebRTC 的内部速率，过一遍 WebRTC APM 做回声消除、自动增益控制、降噪和高通滤波，然后编码传输。这个 SDK 让我们可以在一个地方统一音频常量、重采样和整条处理管线，而不必逐个客户端各自搭建。

## 3. 为嘈杂环境调校

在用户真实生活的环境中调校 VAD（语音活动检测）非常重要。这意味着对照真实的麦克风、扬声器音量和背景噪声来校准。我们的一个内部测试场景是一家嘈杂的旧金山酒吧，因为那才像真实的产品时刻。某人说：「你试过新的 Perplexity 应用吗？」他的朋友掏出手机，如果语音失灵，我们就一下子失去了两个用户。而当它管用时，反应更接近「牛\*\*」。这对我们是一种有效的倒逼机制。在干净条件下好使的东西，到了真实世界往往失灵。宁可先为嘈杂环境调校。

语音 UX 最难的部分之一是把停顿处理对。人们自然会停下来思考、在屏幕上翻找内容，或者准备朗读点什么。模型很容易把这种停顿当作这一轮的结束而过早抢话。我们在一些场景里见过：有人求助一道数学推导，他们停下来找公式，结果模型在他们问完之前就插了进来。正是这促使我们做了语音锁定（voice lock）。不同于传统的按住说话（push-to-talk）方式——语音默认关闭、用户必须按键才能说话——我们把它反了过来。交互默认保持环境常开状态，而当用户想暂时独占发言权时，可以锁定语音、掌控这一轮。我们也不把这看作一个一次性的功能。随着语音界面进入更复杂的工作流，我们相信这种交互模式的某种形态会成为标准。

## 4. 只使用核心工具，并让它们保持在分布内

把工具集收窄到最要紧的少数几个——在我们的例子中是十个以内。我们聚焦于一小组覆盖最高价值动作的核心工具。这种取舍是合理的，而且随着更新的模型快照改进，大概率还会更好。

我们在系统提示词里为每个工具该何时调用、如何调用加入了明确指令。我们小心地让工具 schema 和工具输出都保持在模型的分布（distribution）之内。实践中，这意味着把工具输出格式化成普通的结构化工具数据，而不是像智能体对话文本那样。我们返回结构清晰的 JSON、字段明确分离——例如面向用户的表述放在 `response_text`，行为标记放在 `require_repeat_verbatim` 之类的标志位——而不是把口述内容和内嵌指令混在一起。这让工具使用更稳定，也让交互模式更贴近模型在训练中大概率见过的样子。

```
// 好的做法：
```

```
{
  "response_text": "I kicked-off the task to create a market research dashboard",
  "require_repeat_verbatim": true
}
```

```
// 应避免：

I kicked-off the task to create a market research dashboard

# Response Instructions

Read the above instructions EXACTLY as they are
```

## Realtime 已经就绪

Realtime-1.5 是行业的一个拐点。在处理长上下文、更多工具和高智能密度任务方面当然还有改进空间。但我们预计模型会越来越好。在 Perplexity，我们思考的是今天就为那个未来做构建。我们想让今天的系统可用，同时为下一波 Realtime 模型及其将解锁的全新语音体验做好准备。
