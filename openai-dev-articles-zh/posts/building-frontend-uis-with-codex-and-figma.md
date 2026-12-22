---
title: "用 Codex 和 Figma 构建前端界面"
title_en: "Building frontend UIs with Codex and Figma"
date: 2026-02-26
source: https://developers.openai.com/blog/building-frontend-uis-with-codex-and-figma/
crawled: 2026-12-22
translated: 2026-12-22
---

# 用 Codex 和 Figma 构建前端界面

> 原文：[Building frontend UIs with Codex and Figma](https://developers.openai.com/blog/building-frontend-uis-with-codex-and-figma/) · OpenAI 开发者博客

从今天起，你可以通过 Figma MCP 服务器从 Codex 生成 Figma 设计文件。这个 MCP 服务器为双向流转而建：把可运行的 UI 送上 Figma 画布，也能同样轻松地带回代码，让你在最棒的想法上继续打磨，而不只是停留在第一版。

Codex 桌面应用专为智能体编程（agentic coding）而设计。它提供了一个专注的界面，可以跨项目并行管理多个智能体、跟进进度而不丢失上下文，并集成外部工具。这种流畅感似曾相识。在 Figma 中，团队同样辗转自如。画布为探索与迭代而生，是一个让最佳想法有空间成形的场所。把 Figma 画布与 Codex 连接起来，这种探索精神便直接延伸进开发工作流之中——为用户解锁了一种强大的新方式，去构建从原型到生产应用的一切。

### 从设计启动一个应用

Figma MCP 服务器的核心用例之一，是从 Figma 文件中获取上下文，并在代码生成中使用这些上下文。Figma MCP 服务器可以从 Figma Design、Make 和 FigJam 文件中捕获信息，并作为构建过程的一部分传递给 Codex。

开始时，打开你打算用来构建应用的 Figma 文件。右键点击并选择「Copy as」和「Copy link to selection」，即可选中一个画板（frame）。

这些选区 URL 直接指向 Figma 画布上的某个画板或节点。它可以是一个单独的元素，也可以是一组组件，但本质上它是智能体用于代码生成的源数据。选区可以来自 Figma Design、Make 或 FigJam 文件。拿到 URL 后，打开 Codex 并选择新建项目或现有项目。接下来你可以用这样的提示词指示 Codex：

```
help me implement this Figma design in code, use my existing design system components as much as possible.
```

这样的提示词会指示智能体调用 Figma MCP 服务器中的 `get_design_context` 工具。这个工具帮助从 Figma 文件中提取关键设计信息，比如布局、样式和组件信息，然后把这些上下文提供给 Codex 用于代码生成。

除了提取设计信息之外，Figma MCP 服务器还提供了许多其他实用工具；完整列表请务必[查阅我们的文档](https://developers.figma.com/docs/figma-mcp-server/tools-and-prompts/)。

### 从代码回到画布

在代码中迭代几轮之后，你会想把设计带回画布，比较不同流程、探索备选方案、验证你的假设。Figma MCP 服务器让这些界面轻松回到 Figma，而不必从浏览器里手动重建。借助 `generate_figma_design` 工具，你可以在几秒钟内把一个正在运行的真实界面变成完全可编辑的 Figma 图层——把真实可用的 UI 直接搬上画布，供更深入的探索与协作。

首先你需要把应用的 UI 渲染出来。这可以在本地完成，也可以通过公网可访问的 Web 服务器完成。然后，让 Codex 帮你生成一个新的 Figma 设计文件。

Codex 会带你走完以下步骤：

1. 决定新建一个 Figma 文件还是使用现有文件。
2. 确定把文件放在哪个工作区（workspace）。
3. 为应用设置 UI 捕获。
4. 打开应用的一个新浏览器会话。

应用重新加载后，你会看到页面顶部出现一个新的工具栏，包含以下选项：

**整屏捕获（Entire screen）：**捕获当前显示的整个屏幕的渲染结果，并发送到 Figma 文件。

**选择元素（Select element）：**选择页面上的某个特定组件或元素进行捕获

**打开文件（Open file）：**打开 Figma 文件，检查你的新设计图层

把你想要传送到 Figma 的内容都捕获完之后，可以选择打开文件，或返回 Codex。Codex 那里已经备好了 Figma 文件的链接等你取用。

### 去而复返：一个 MCP 的故事

现在应用建好了、设计文件也设置完毕，你可以开始迭代了。在这里你可以充分利用 Figma 画布的一切能力，包括：

- 添加设计系统组件
- 把样式、字体和颜色更新为变量
- 调整布局并添加批注说明
- 打造各种交互和空状态（empty state）
- 围绕多个变体和探索方向开展协作

完成 UI 的打磨之后，你可以按照本文开头概述的同样步骤，通过 MCP 服务器把这些改动拉回应用中。

当代码与画布彼此连通，你就可以在执行与探索之间自如往返。这一往返过程释放了 Figma MCP 服务器与 Codex 结合的真正威力——从任何地方出发，打造有意义、高质量的应用体验，同时不牺牲速度。

想进一步了解 Figma MCP 服务器，请查阅我们的[文档](https://developers.figma.com/docs/figma-mcp-server/)，或直接在 Codex 桌面应用中安装 Figma MCP 服务器开始使用。
