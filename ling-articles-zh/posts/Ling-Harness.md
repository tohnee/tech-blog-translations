---
title: "Ling-Harness：面向长时程工作的终端编程智能体"
title_en: "inclusionAI/Ling-Harness — Terminal coding agent for long-horizon work"
source: https://github.com/inclusionAI/Ling-Harness
crawled: 2026-12-25
translated: 2026-12-25
---

# Ling-Harness

> 原文：[inclusionAI/Ling-Harness — Terminal coding agent for long-horizon work](https://github.com/inclusionAI/Ling-Harness) · 蚂蚁集团 InclusionAI

[English](https://github.com/inclusionAI/Ling-Harness/blob/main/README.md) | [简体中文](https://github.com/inclusionAI/Ling-Harness/blob/main/README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/inclusionAI/Ling-Harness/blob/main/LICENSE)

Ling-Harness 是一个面向长时程工作的终端编程智能体：一个交互式 CLI，替你阅读、编辑代码，运行命令并管理会话。大多数编程智能体围绕交互式聊天构建，而 Ling-Harness 围绕一跑就是数小时的任务（job）构建——大量工具调用横跨大量文件、经历多次上下文压缩——它的指导原则是：这类长跑所需要的纪律性应当放在框架（harness）的确定性逻辑里，而不是放在依赖模型自觉遵守的提示词里。

## 快速开始

从[最新发布](https://github.com/inclusionAI/ling-harness/releases/latest)下载对应平台的压缩包，解压后把二进制文件加入 `PATH`：

```bash
mkdir -p ~/apps
tar -xzf lingcode-<platform>.tar.gz -C ~/apps
export PATH="$HOME/apps/lingcode:$PATH"   # add this line to your shell profile
```

`tar.gz` 压缩包适用于 macOS 和 Linux，会解压出一个 `lingcode/` 目录。Windows 提供 `.zip` 压缩包，内容位于顶层——把它解压到独立文件夹（例如 `%USERPROFILE%\apps\lingcode`），再把该文件夹加入 `PATH`。

压缩包覆盖 macOS、Linux 和 Windows 的 x64 与 arm64 两种架构；每个包都自带运行时，因此无需安装 Node.js。没有 npm 包，也没有安装脚本，这个构建不支持自更新——升级意味着下载更新的版本。每个版本都会在压缩包旁发布一份 `SHA256SUMS` 文件，供你先校验下载。

进入你希望它处理的项目目录，启动后直接对它说话即可：

```bash
cd /path/to/project
lingcode
```

```
> find out why the login test is flaky and fix it
```

Ling-Harness 内置了读取、写入、编辑和运行命令的工具，模型会用它们来完成你的请求。`lingcode --help` 列出 CLI 参数；[CLI 参考](https://github.com/inclusionAI/Ling-Harness/blob/main/packages/coding-agent/README.md)文档说明了会话内命令及其余内容。

**认证。**要使用某个模型，可通过 `/login` 登录——支持订阅或 API 密钥 Provider——或在启动前导出该 Provider 的标准环境变量；内置 Provider 无需配置即可识别。`/logout` 清除已存储的凭据。

除交互式终端 UI 之外，Ling-Harness 还可以无头运行、作为进程集成的 RPC 服务器，以及作为嵌入你自有应用的 SDK 运行。

## 它能做什么

Ling-Harness 保留了 pi 的智能体循环，并加入了面向长时间运行的框架级机制。它们以内置插件的形式交付，默认开启、可逐个关闭（`--disable-extensions <names>`）；验证循环为可选开启。

- **从退化输出中恢复**——检测并修复退化输出，而不是照单全收：清洗输出，在重试前确定性地重建字面工具调用帧，为部分恢复分级；作为最后手段，阻止输出持续逐字重复的命令——或触发断路器终止本次运行。
- **引导式工作流与验证**——把「探索 → 复现 → 修复 → 验证」变成上下文事实与一份契约，而不是依赖模型遵循某段提示词。
- **忠实压缩**——目标不是「更短」而是「不丢任务」：任务陈述保持锚定，摘要保留逐字段落，工具输出保留首尾两端，压缩阈值与输出预算联动。
- **确定性工具语义**——把长任务容易卡住的环节变成确定性的：命令超时、工作目录持久化、退出码，外加编辑容错与未命中诊断。
- **子智能体**——主智能体可以委派并行工作、并通过会话汇报结果的子智能体。可选的验证循环会在一个独立的只读上下文中运行评审，其结论可被机械化校验。

## 文档

- **[docs/lingcode.md](https://github.com/inclusionAI/Ling-Harness/blob/main/docs/lingcode.md)**（中文）——上述机制的详解：插件机制、扩展加载／禁用语义，以及它们使用的实现钩子。
- **[docs/lingcode-logging.md](https://github.com/inclusionAI/Ling-Harness/blob/main/docs/lingcode-logging.md)**（中文）——日志参考。
- **[docs/lingcode-upstream.md](https://github.com/inclusionAI/Ling-Harness/blob/main/docs/lingcode-upstream.md)**——本 fork 的上游取点，以及它如何跟进上游。
- **[docs/lingcode-divergence.md](https://github.com/inclusionAI/Ling-Harness/blob/main/docs/lingcode-divergence.md)**——各软件包相对于那些上游取点的改动。

通用使用文档继承自上游，位于
[`packages/coding-agent/docs/`](https://github.com/inclusionAI/Ling-Harness/blob/main/packages/coding-agent/docs)——快速上手、Provider 与模型、会话、设置、扩展、SDK、RPC、主题。它描述的是 Ling-Harness 与上游共享的行为，因此两者不一致时，以上方 Ling-Harness 专属页面为准。

你也可以直接让智能体做自我介绍。

## 从源码构建

要求 **Node.js 22.19 或更新版本**（见 `package.json` 中的 `engines`）。建议把 [ripgrep](https://github.com/BurntSushi/ripgrep) 和 [fd](https://github.com/sharkdp/fd) 放进 `PATH` 以运行测试套件：测试离线运行，grep 和 find 工具无法像正常会话中那样按需抓取它们，二进制缺失时相应测试会被跳过。

```bash
npm install --ignore-scripts  # Install all dependencies without running lifecycle scripts
npm run build                 # Build all packages
npm run check                 # Lint, format, and type check
./test.sh                     # Run tests (skips LLM-dependent tests without API keys)
./lingcode-test.sh            # Run from sources (can be run from any directory)
```

构建和测试都不需要网络访问：AI 包编译所用的模型目录已提交在 `packages/ai/src/providers/data/` 下。重新生成它（`npm run generate-models`）是一个会从上游来源抓取数据的刻意步骤，其输出像任何其他变更一样经过评审。

## 权限与网络访问

Ling-Harness 不内置用于限制文件系统、进程、网络或凭据访问的权限系统。默认情况下，它以启动它的用户和进程的权限运行；如需更强的边界，请在你选定的容器或沙箱中运行它。

它自身的网络访问只涉及你配置的模型 Provider 和你主动触发的下载——缺失的辅助工具（从 GitHub 抓取）或 ling-harness 软件包（用 npm 或 git 安装）。两者都不会在你背后发生。

没有遥测端点，也没有自有的托管服务。版本检查和内置自更新在本构建中不起作用，因为没有配置发布端点。发往 Provider 的请求携带标明 `lingcode` 的标准 `User-Agent`；额外的归因头默认关闭，需显式选择开启（`enableInstallTelemetry`）。

设置 `PI_OFFLINE=1` 可禁用这些下载。它不影响发往你已配置 Provider 的请求。

## 供应链加固

我们把 npm 依赖变更当作经过评审的代码变更对待。

- 直接外部依赖被钉死到精确版本，npm 解析会拒绝最近两天内发布的版本（`min-release-age`）。
- 提交进仓库的 lockfile 是依赖的唯一事实来源。`npm run check` 会校验钉死的直接依赖、原生 TypeScript import 兼容性，以及生成的 shrinkwrap 及其生命周期脚本白名单。
- CI 会审计生产依赖树，并对受跟踪的目录树与完整历史运行密钥扫描。

## 参与贡献

欢迎在 issue 跟踪器中提交 bug 报告、问题和功能请求。贡献指南见
[CONTRIBUTING.md](https://github.com/inclusionAI/Ling-Harness/blob/main/CONTRIBUTING.md)，项目专属规则（对人和智能体同样适用）见 [AGENTS.md](https://github.com/inclusionAI/Ling-Harness/blob/main/AGENTS.md)。贡献按蚂蚁集团个人贡献者许可协议（CLA）接受，首次提拉取请求时通过项目的 CLA 助手一次性签署。

安全问题不应公开提交——参见 [SECURITY.md](https://github.com/inclusionAI/Ling-Harness/blob/main/SECURITY.md)。

## 致谢

Ling-Harness 是 **Mario Zechner** 的 [pi](https://github.com/earendil-works/pi) 的衍生作品，我们感谢他和 pi 的贡献者为此项目奠定的基础。本项目与 pi 项目无隶属、背书或维护关系；pi 依据 MIT 许可证使用，其版权与许可声明完整、未加修改地保留——参见 [LICENSE](https://github.com/inclusionAI/Ling-Harness/blob/main/LICENSE) 和 [NOTICE](https://github.com/inclusionAI/Ling-Harness/blob/main/NOTICE)。各子软件包保留上游名称，被打包进发布产物而非从 registry 解析。我们同样感谢随本产品打包的第三方开源组件的维护者——参见 [THIRD_PARTY_NOTICES.md](https://github.com/inclusionAI/Ling-Harness/blob/main/THIRD_PARTY_NOTICES.md)。

## 许可证

MIT——参见 [LICENSE](https://github.com/inclusionAI/Ling-Harness/blob/main/LICENSE)。
