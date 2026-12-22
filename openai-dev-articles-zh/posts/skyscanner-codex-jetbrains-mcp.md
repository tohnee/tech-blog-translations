---
title: "Skyscanner：用 JetBrains MCP 强化 Codex"
title_en: "Supercharging Codex with JetBrains MCP at Skyscanner"
date: 2026-01-11
source: https://developers.openai.com/blog/skyscanner-codex-jetbrains-mcp/
crawled: 2026-12-22
translated: 2026-12-22
---

# Skyscanner：用 JetBrains MCP 强化 Codex

> 原文：[Supercharging Codex with JetBrains MCP at Skyscanner](https://developers.openai.com/blog/skyscanner-codex-jetbrains-mcp/) · OpenAI 开发者博客

*了解 Skyscanner 如何将 OpenAI 的 Codex CLI 接入 JetBrains IDE，为这位 AI 助手装上与人类开发者相同的调试和测试工具。*

在 Skyscanner，我们一直在寻找既加快开发、又不牺牲质量的方法。过去几个月，我一直在日常工作流中尝试把 OpenAI 的 Codex 当作结对程序员来用。

转折点在哪里？我把 Codex CLI 接入了 JetBrains 的 IDE——通过他们的 Model Context Protocol（MCP）服务器：本质上就是让 AI 看见并使用 IDE 的能力。这次集成堪称一次质变。在这篇文章里，我会分享给 Codex 开放 JetBrains 工具之后，它的解题能力如何提升、我们的开发如何提速。

## 给 Codex 一个 IDE 的上下文

通过 [JetBrains MCP 服务器](https://www.jetbrains.com/help/idea/mcp-server.html)使用 Codex，意味着 AI 现在可以接入我开发环境中的丰富上下文——那些它通常「看不见」的东西。

有了 JetBrains MCP，Codex 可以向 IDE 索要额外的上下文，例如：

- [*Find file problems*](https://www.jetbrains.com/help/idea/mcp-server.html#get_file_problems)：用 IntelliJ 检查（inspection）分析文件中的错误和警告，并返回具体问题（含错误信息和位置）。
- [*Execute run configurations*](https://www.jetbrains.com/help/idea/mcp-server.html#execute_run_configuration)：运行预定义的运行配置（如单元测试、linter 或格式化工具），并获取退出码和输出。

事实证明这极其强大——借助人类开发者编写、编译、测试代码时所依赖的同款反馈回路，Codex 可以利用 IDE 的上下文更有效地检查和验证自己的输出，缩短迭代时间。

### 更快发现错误：一个真实案例

我在为我们使用 Databricks Java SDK 的代码编写错误处理的单元测试时，让 Codex 帮我 stub 一个异常场景。它自信满满地写出了一行 Java 代码，大致是这样：

```
var stubError = new NotFound("dummy error");
```

乍一看没什么问题——我们就是要模拟一个 `NotFound` 错误。但没过一会儿，IntelliJ 就给那一行画上了大大的红色下划线。

问题在于：Databricks SDK 里的 `NotFound` 异常类并没有一个只接收单个字符串参数的构造函数（可以在 Databricks SDK 源码里看到：[NotFound.java](https://github.com/databricks/databricks-sdk-java/blob/4074f4e0ed2dc09f2feffddf14d7abdf20412119/databricks-sdk-java/src/main/java/com/databricks/sdk/core/error/platform/NotFound.java)）。换句话说，Codex 建议的代码根本编译不过。

默认情况下，Codex 并不知道这个错误，可能要等到运行测试时才意识到不对劲。但由于接入了 JetBrains MCP，Codex 立刻注意到了这个错误。[在幕后](https://github.com/Jack-Waller/.codex/blob/91acb8cf907bb91133cdf4d5e4e13253f6045873/AGENTS.md?plain=1#L100-L108)，Codex 调用了 IDE 的 `get_file_problems` 工具来检查文件，编译问题（没有匹配的构造函数）随即被返回。

如果没有 MCP，流程多半会是：

1. 生成代码
2. 研究怎么运行单元测试
3. 运行单元测试（可能需要向用户申请提升命令权限）
4. 阅读并解析失败信息
5. 尝试修复错误

有了 JetBrains MCP，这个循环收紧了很多：

1. 生成代码
2. 向 JetBrains 询问文件问题
3. 修复 IntelliJ 报告的那个具体错误

这节省了时间和上下文，而且体验非常像和一位工程师结对——对方马上就说：「哦，那个类没有那样的构造函数——它实际需要的是别的东西，我马上改一下。」

### 预定义的测试与格式化

我很享受的另一个好处，是让 Codex 直接从 IDE 驱动我们现有的构建和测试工具。在我们的大多数项目里，我早已在 IDE 中定义好了本地运行配置，比如运行测试、格式化和 lint。有了 JetBrains MCP，Codex 可以按需发现并运行这些配置。

实际效果是，Codex 不必再花时间和上下文去琢磨如何运行这些功能，从而更专注于原始问题。这一改动之后，我观察到 Codex 在运行测试、格式化或 lint 时不再卡壳。

因此，我在[自定义智能体指令](https://github.com/Jack-Waller/.codex/blob/91acb8cf907bb91133cdf4d5e4e13253f6045873/AGENTS.md?plain=1#L93-L108)中要求 Codex 在每次改动后都运行测试、lint 和格式化。

```
## Code edit instructions

After you've finished editing

- Use the jetbrains mcp (if available) to find any problems
- Run format command if available
- Run lint command if available
```

我注意到 Codex 现在常常能自己解决问题，不需要我介入。作为开发者，这感觉是一场大胜：

- 我不必在 Codex 每次改动后手动运行测试、lint 和格式化。
- 我不必把错误信息复制粘贴回聊天窗口。
- Codex 能快速、精确地获知自己的改动是否真的有效，减少了反馈循环的次数。

这让我有更多时间专注手头的任务：交付高质量、能正常运行的软件。

## 这对我们的构建方式意味着什么

把 Codex 与 JetBrains MCP 集成，让这位 AI 助手在我们的开发过程中明显更能干、更可靠。我们看到的一些实际收益包括：

- **更快的反馈回路**：Codex 能从 IDE 即时获得编译错误和测试失败的反馈。
- **更少的来回提示**：Codex 不必总是等我去运行什么再把错误信息贴回来——它可以直接查询 IDE。
- **更高质量的建议**：因为 Codex 能看到 IDE 所见，它的修复更可能第一次就编译通过、测试通过。
- **与既有工作流更契合**：Codex 接入我们现有的工具链，而不是另起炉灶。

总体而言，这让 Codex 从一个独立工具变成了我们开发生态中集成度更高的一环。

## 总结

对我们 Skyscanner 来说，关键洞见很简单：上下文就是一切。Codex 本身已经很强大，但具备 IDE 感知能力的 Codex 有效得多。这些上下文给了 Codex 更深的洞察，让它更快产出准确的修复，也进一步提高了我对其输出的信任。

希望我们的故事能激励更多人尝试这类集成。这真的更像是在和一位能看见我们所见的 AI 结对程序员协作，而不只是在使用一个工具。
