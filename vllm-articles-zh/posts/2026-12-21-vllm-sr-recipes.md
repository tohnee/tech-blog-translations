---
title: "recipes.vllm-sr.ai 发布：任意模型、任意硬件，为你的智能体提供开箱即用的路由"
title_en: "Introducing recipes.vllm-sr.ai: Ready-to-Run Routing for Your Agents, on Any Model and Any Hardware"
date: 2026-12-21
source: https://vllm.ai/blog/2026-12-21-vllm-sr-recipes
crawled: 2026-12-21
translated: 2026-12-21
---

# recipes.vllm-sr.ai 发布：任意模型、任意硬件，为你的智能体提供开箱即用的路由

> 原文：[Introducing recipes.vllm-sr.ai: Ready-to-Run Routing for Your Agents, on Any Model and Any Hardware](https://vllm.ai/blog/2026-12-21-vllm-sr-recipes) · vLLM 博客

作者：Xunzhuo Liu 和 vLLM Semantic Router 团队

[#ecosystem](https://vllm.ai/blog/tags/ecosystem)[#semantic-router](https://vllm.ai/blog/tags/semantic-router)[#agentic-routing](https://vllm.ai/blog/tags/agentic-routing)

今天我们发布 **[recipes.vllm-sr.ai](https://recipes.vllm-sr.ai)**：任意模型、任意硬件，为你的智能体提供开箱即用的路由。选一个你的智能体所处的场景，比如软件工程、研究或私人助理，一条命令就能启动 [vLLM Semantic Router](https://github.com/vllm-project/semantic-router)，并加载为该场景定制的路由配方。引入任意厂商的模型，接入 Claude Code、Codex 或另外五个智能体框架（harness），你的智能体发出的每一轮请求都会抵达合适的模型。

> **智能体的每一轮，都在合适的模型上。**

```
curl -fsSL https://vllm-sr.ai/install.sh | bash -s -- --channel dev
vllm-sr serve --recipe software-engineering
```

[recipes.vllm.ai](https://recipes.vllm.ai) 展示了如何用 vLLM 在你的硬件上部署模型。recipes.vllm-sr.ai 对路由做的是同样的事：智能体会话的每一轮应该去往哪个模型、它应该思考多深，以及你的智能体如何接入。

![recipes.vllm-sr.ai 首页：智能体的每一轮，都在合适的模型上。Router 模式把智能体的各轮请求经 Router 送往某一档模型；Engine 模式则向任意应用或网关提供一个决策模型](https://vllm.ai/blog-assets/figures/2026-12-21-vllm-sr-recipes/hero.png)

recipes.vllm-sr.ai 首页：智能体的每一轮，都在合适的模型上。Router 模式把智能体的各轮请求经 Router 送往某一档模型；Engine 模式则向任意应用或网关提供一个决策模型

*图 1：Router 模式为智能体的各轮请求做路由。Engine 模式单独提供一个决策模型。*

## 新特性

- **每个场景一个配方。** 九个路由配方，从软件工程到私人助理，每个配方都把智能体的会话分配到五档模型上，从 Free 到 Max。
- **一条命令启动 Router。** `vllm-sr serve --recipe` 会启动 Router、它的决策模型和 Dashboard，无需任何凭据。
- **任意模型，任意硬件。** 从 Open Weights（开放权重）、Closed Models（闭源模型）或 Hybrid AI（混合 AI）起步，再换成你喜欢的任何模型。选好硬件——从 CPU 到 AMD Instinct 和 NVIDIA GPU——页面会列出所有适配的决策模型。
- **七个智能体框架，一份契约。** Claude Code、Codex、OpenCode、OpenClaw、Antigravity、DeepSeek Harness 和 Pi 均为“已支持”（Supported），每个都只需一条命令即可接入。
- **Engine 模式。** 单独部署 18 个开放决策模型之一，用于任意应用或网关的护栏、内容审核、意图识别或答案评分。

## 每个场景一个配方

智能体的一次会话并不是一个提示词。它会做规划、在工具循环里干活、提出快速的小问题、听到“这不对”再重试，而智能体框架自己也会追加调用，比如会话标题和上下文压缩（compaction）。路由配方把这一切都纳入路由，针对一个场景。

以**软件工程**为例。规划和评审交给强力模型，实现交给通用模型，快速的小问题交给快速或免费档。失败的回答会上移一档，先提高努力程度；获得认可则保持当前档位；工具循环沿用其指令的模型。标题和压缩交给便宜的模型，且从不改变会话的档位。

配方的模型分为五档：Free（免费）、Fast（快速）、General（通用）、Strong（强力）和 Max（最强）。由一种推荐风格来填充，你可以保留或替换其中任何一项：

- **Open Weights**（默认）：在你自己的 GPU 上用 vLLM 部署的开放模型，从小的 Gemma 到 Kimi K3。
- **Closed Models**：通过各家自有 API 调用的 Anthropic、OpenAI 和 Google 模型。
- **Hybrid AI**：日常任务用本地模型，难题交给云端的 Claude 和 GPT。

对个人 AI 和本地部署（on-prem）团队来说，**私人助理**把日常和私密的工作留在本地档位，只有困难或失败的任务才会升到强力档。私密指令，或紧跟私密指令之后的指令，永远不会离开低档位。

![recipes.vllm-sr.ai 首页上的精选配方、五大类共九个路由配方，以及它们支持的七个智能体框架](https://vllm.ai/blog-assets/figures/2026-12-21-vllm-sr-recipes/recipes.png)

recipes.vllm-sr.ai 首页上的精选配方、五大类共九个路由配方，以及它们支持的七个智能体框架

*图 2：五大类共九个路由配方，适用于你的团队已在使用的智能体框架。*

## 每个配方页面都可直接运行

每个配方都有自己的页面，页面会展示这个配方的实际工作方式。**“它如何路由”**（How it routes）沿着配方的示例提示词，从智能体的各轮请求出发，经过它的决策，到达它们初始所在的档位与模型。把鼠标悬停在某个决策上，可以看到它的规则、档位和模型。

![软件工程路由图，其中高亮了 plan-hard 决策：它的规则、档位（Strong，高努力程度）和模型](https://vllm.ai/blog-assets/figures/2026-12-21-vllm-sr-recipes/routing-diagram.png)

软件工程路由图，其中高亮了 plan-hard 决策：它的规则、档位（Strong，高努力程度）和模型

*图 3：软件工程配方如何路由。把鼠标悬停在决策上可查看其规则、档位和模型。*

**“选择你的配置”**（Choose your setup）需要你选定风格、硬件、决策模型和智能体框架。决策模型列表包含所有适配你硬件的模型，CPU 上默认是 vela3.1-fast，GPU 上默认是 d3-flash。然后**“运行它”**（Run it）会根据你的选择生成命令，支持 Docker 或 Kubernetes，配方的 `config.yaml` 也只需一次点击即可获取。

![配方页面的“选择你的配置”：Open Weights、Closed Models 和 Hybrid AI 三种风格，从 CPU 到 AMD Instinct 和 NVIDIA GPU 的硬件，以及适配的决策模型，并标出了 CPU 和 GPU 上的默认项](https://vllm.ai/blog-assets/figures/2026-12-21-vllm-sr-recipes/setup.png)

配方页面的“选择你的配置”：Open Weights、Closed Models 和 Hybrid AI 三种风格，从 CPU 到 AMD Instinct 和 NVIDIA GPU 的硬件，以及适配的决策模型，并标出了 CPU 和 GPU 上的默认项

*图 4：先选风格和硬件，再选任意适配的决策模型。*

![配方页面的“运行它”步骤：安装 vllm-sr，然后用 vllm-sr serve --recipe 启动配方](https://vllm.ai/blog-assets/figures/2026-12-21-vllm-sr-recipes/run-it.png)

配方页面的“运行它”步骤：安装 vllm-sr，然后用 vllm-sr serve --recipe 启动配方

*图 5：页面会根据你的选择生成命令。*

## 从一条命令到完成路由的智能体

用配方的 id 启动它：

```
vllm-sr serve --recipe software-engineering
```

或者粘贴配方页面上的链接，`--recipe` 就会按你在页面上做出的所有选择启动配方。Router 会连同配方及其决策模型一起启动，Dashboard 则打开该配方的设置页：

1. **概览：**配方、它的决策模型，以及各档位和该风格推荐的厂商。
2. **连接：**每个模型来源只需添加一次：厂商的 API、OpenAI 兼容的网关，或者你自己机器上的 vLLM 和 Ollama。密钥留在你的实例里。
3. **模型：**每个档位一开始都是该风格的推荐项。你可以保留它们或另作选择，每个模型都会收到一次真实的测试调用。
4. **试路由：**查看某个提示词会得到怎样的决策和档位，不调用任何模型。
5. 等每个决策都配有能正常应答的模型后**激活**，然后**接入你的智能体**。

![Dashboard 中软件工程配方的设置页：它的决策模型、推荐的厂商，以及从最便宜到最强的各档位，并附 Open Weights、Closed Models 和 Hybrid AI 三种风格](https://vllm.ai/blog-assets/figures/2026-12-21-vllm-sr-recipes/dashboard.png)

Dashboard 中软件工程配方的设置页：它的决策模型、推荐的厂商，以及从最便宜到最强的各档位，并附 Open Weights、Closed Models 和 Hybrid AI 三种风格

*图 6：Dashboard 打开的是该配方的设置页。*

然后把你的智能体指向 Router：

```
vllm-sr connect claude-code --check
```

`--check` 会让 Claude Code 本身经由 Router 端到端地跑一遍。同一个配方可以部署到 Kubernetes，`connect` 还能启动一次性会话或撤销所有更改；[文档](https://vllm-sr.ai/docs/installation/agent-harness#start-from-a-recipe)介绍了每个选项。

## 七个框架，一份契约

一个配方只需一份配置，就能服务所有智能体框架。支持一个框架意味着满足一份包含十二项检查的契约：它能用一条命令接入并自检，Router 认识它的会话、子智能体和维护性调用，它的 API 能到达任意后端，并且每个配方都能与它配合通过。每项检查都写明自己的证据：一个测试、一节文档以及测试过的版本。

七个框架全部**已支持**：Claude Code、Codex、OpenCode、OpenClaw、Antigravity、DeepSeek Harness 和 Pi。每个路由配方在每种风格下，都能通过 connect 与每个框架的配置检查：189 项全部通过（189/189）。

![智能体框架支持页：Claude Code、Codex CLI、OpenCode、DeepSeek Harness、OpenClaw、Antigravity 和 Pi，全部为“已支持”，且适用的每一项检查都已完成](https://vllm.ai/blog-assets/figures/2026-12-21-vllm-sr-recipes/harnesses.png)

智能体框架支持页：Claude Code、Codex CLI、OpenCode、DeepSeek Harness、OpenClaw、Antigravity 和 Pi，全部为“已支持”，且适用的每一项检查都已完成

*图 7：七个框架，全部基于同一份十二项检查的契约获得“已支持”。*

## Engine 模式：面向任意应用的决策模型

并非每个应用都需要路由器。Engine 模式单独提供一个决策模型，采用固定在特定版本的开放权重，且无需任何凭据：

```
vllm-sr serve vllm-sr/vela3.1-fast -e --platform cpu
```

之后，任意应用或网关都可以通过 System One API 向它请求标签、是/否回答、分数和文本片段（span）。五个现成的判断集以 curl、Python 和 TypeScript 三种形式给出了请求示例：

- **智能体轮次解读：**一次调用即可得出智能体的指令想要什么。
- **护栏：**越狱检查、安全检查和个人数据片段识别。
- **图像与视频审核：**一张图片或一段视频是否可以安全展示，以及它展示了什么。
- **请求意图：**一个请求要求的是哪类工作，以及它需要多少推理。
- **答案评分：**一个回答对其请求的满足程度，分为四级。

中心页（hub）上线时收录了 vLLM Semantic Router 的 18 个开放决策模型，即 Decision 3.x 和 Vela 3.x 两个系列，按提供方归类，并为其他提供方的模型加入预留了位置。你可以按系列、规模、模型可读取的输入类型和硬件来筛选，也可以直接搜索。

![Engine 模式中心页：按提供方浏览决策模型，或从五个判断集之一入手](https://vllm.ai/blog-assets/figures/2026-12-21-vllm-sr-recipes/engine-hub.png)

Engine 模式中心页：按提供方浏览决策模型，或从五个判断集之一入手

*图 8：按提供方浏览决策模型，或从某个判断集入手。*

每个模型页面都会标明该模型在 CPU、AMD Instinct 和 NVIDIA 上的运行情况：**已验证**（Verified）、**尚未验证**（Not yet verified）或**不支持**（Not supported，并附原因）。选好硬件，页面就会生成对应的命令。

![决策模型页面的硬件选择器：每款 CPU 和 GPU 都标有“已验证”“尚未验证”或“不支持”（附原因）](https://vllm.ai/blog-assets/figures/2026-12-21-vllm-sr-recipes/hardware.png)

决策模型页面的硬件选择器：每款 CPU 和 GPU 都标有“已验证”“尚未验证”或“不支持”（附原因）

*图 9：每个决策模型都会标明它可以在哪里运行。*

## 开放且可扩展

recipes.vllm-sr.ai 上的一切都是 vllm-project/semantic-router 仓库 [`recipes/`](https://github.com/vllm-project/semantic-router/tree/main/recipes) 目录下的数据：路由配方、推荐风格、按提供方归类的决策模型、判断集和智能体框架，每一类都有对应的 schema。站点、CLI 和 Dashboard 读取的是同一批文件，CI 会逐一检查。要添加你自己的内容，只需提交一个 pull request：

- **路由配方：**复制一个最接近的配方，写出它的决策，把每个决策绑定到一个档位，并为每个决策添加一个探针，这样 CI 就能检查该配方是否按设计路由。
- **决策模型：**把运行时能够部署的模型归到它的提供方名下，它就会加入中心页。
- **智能体框架：**按照文档中的六个步骤，声明它的十二项检查及其证据。

## 开始使用

```
# 安装 vllm-sr（任选其一）
curl -fsSL https://vllm-sr.ai/install.sh | bash -s -- --channel dev
pip install --upgrade --pre vllm-sr

# 启动一个配方，然后接入你的智能体
vllm-sr serve --recipe software-engineering
vllm-sr connect claude-code --check
```

然后在 [recipes.vllm-sr.ai](https://recipes.vllm-sr.ai) 上选择你的场景，并阅读：

- [接入智能体框架](https://vllm-sr.ai/docs/installation/agent-harness)，涵盖每个框架及其设置。
- [智能体框架支持](https://vllm-sr.ai/docs/installation/agent-harness-support)，介绍这十二项检查以及如何添加新框架。
- [System One](https://vllm-sr.ai/docs/system-one/overview)，介绍决策模型及其能回答的问题。

## 加入我们

配方在开放环境中才能最好地成长：一个属于你所在领域的配方、一个来自你实验室的决策模型、一个你的团队每天都在用的框架。[加入一个工作组](https://vllm-sr.ai/blog/join-vllm-sr-workgroups)，或者与我们联系：

- GitHub：[vllm-project/semantic-router](https://github.com/vllm-project/semantic-router)
- 文档：[vllm-sr.ai/docs](https://vllm-sr.ai/docs/intro)
- 社区：[vLLM Slack](https://vllm-dev.slack.com/archives/C09CTGF8KCN) 的 **#semantic-router** 频道

一篇更深入地介绍智能体原生路由（agent-native routing）——也就是这些配方背后的设计——的文章即将发布。
