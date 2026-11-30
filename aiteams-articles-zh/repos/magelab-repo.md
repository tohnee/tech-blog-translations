---
title: "magelab：多智能体 LLM 编排与实验框架"
title_en: "magelab — multi-agent LLM orchestration and experimentation framework"
source: https://github.com/sidsrinivasan/magelab
crawled: 2026-12-01
translated: 2026-12-01
---

# 🧙 magelab

**M**ulti-**Age**nt **Lab**——面向多智能体 LLM 系统的编排与实验框架。

用 YAML 定义多智能体系统——角色、工具、网络拓扑——magelab 就会把它跑起来。我们称之为一个**组织**（简称 **org**）——不过它不必是协作式的；对抗性和竞争性设置同样适用。框架负责编排、任务与审核工作流、智能体间消息传递、全状态持久化到 SQLite，以及实时浏览器面板。目前基于 [Claude Code](https://docs.anthropic.com/en/docs/claude-code) 构建（通过 [Claude Agent SDK](https://github.com/anthropics/claude-code-sdk-python)）。

---

🚀 **快速上手：** [快速开始](#快速开始) · [认证](#认证)

⚙️ **配置：** [组织配置](#组织配置) · [工具](#工具) · [扩展点](#扩展点)

🔧 **使用：** [CLI](#cli) · [Python API](#python-api) · [流水线](#流水线) · [前端面板](#前端面板) · [Docker](#docker)

📖 **工作原理：** [功能特性](#功能特性) · [事件](#事件) · [执行模式](#执行模式) · [输出目录](#输出目录) · [持久化与恢复](#持久化与恢复) · [提示词建议](#提示词建议) · [架构](#架构)

---

**一览：**

- 单个 YAML 配置即可定义整个系统：智能体、角色、工具、网络、任务
- 结构化任务管理，支持可选的多轮代码审核
- 异步智能体间消息传递，通知路径可配置
- 流水线阶段可挂回调，用于实验设置与评估
- Docker 隔离，环境自动匹配
- SQLite 持久化——崩溃恢复、运行查看与事后分析
- 实时浏览器面板，可查看智能体对话记录、任务状态，并浏览工作区
- 可通过进程内 MCP 服务器和 Claude Code 原生配置系统进行扩展

---

# 🚀 快速上手

## 快速开始

### 安装

```
# 克隆并用 uv 安装
git clone https://github.com/sidsrinivasan/magelab.git
cd magelab
uv sync
```

或者作为 git 子模块添加：

```
git submodule add https://github.com/sidsrinivasan/magelab.git magelab
uv pip install -e magelab/
```

需要 Python 3.12+。

### 配置

创建 `config.yaml`：

```
settings:
  org_name: "my_org"
  org_permission_mode: "acceptEdits"

roles:
  coder:
    name: "coder"
    model: "claude-opus-4-6"
    max_turns: 50
    role_prompt: |
      You are a software engineer. Implement the assigned task,
      run tests, and mark it finished when done.
    tools: [worker, claude_basic]

agents:
  coder_0:
    agent_id: "coder_0"
    role: coder

initial_tasks:
  - id: "task_1"
    title: "Build a calculator"
    description: "Implement a basic calculator with add, subtract, multiply, divide."
    assigned_to: "coder_0"
    review_required: false
```

### 运行

**CLI：**

```
uv run magelab config.yaml --sub                    # Claude 订阅认证
uv run magelab config.yaml --api-key                 # API 密钥认证
uv run magelab config.yaml --sub -o ./my_run         # 自定义输出目录
uv run magelab config.yaml --sub --docker            # 在 Docker 容器内运行
```

**Python：**

```
import asyncio
from magelab import run_pipeline, resolve_sub

auth = resolve_sub()
asyncio.run(run_pipeline("config.yaml", output_dir="./my_run", auth=auth))
```

输出默认写入 `{org_name}/{timestamp}/`。使用 `-o` / `--output-dir` 指定自定义路径。

### 观察

如果在本地开发，请先构建前端：

```
cd frontend && npm install && npm run build
```

实时浏览器面板默认启用。运行过程中打开 `http://localhost:8765`，即可实时观察智能体活动、任务状态、对话记录以及 wire 会话。

运行结束后，你可以以只读模式重新打开面板：

```
uv run magelab --view my_org.db -o ./my_run
```

---

## 认证

认证始终是必需且显式的——magelab 绝不会静默地自动发现凭证。有两种模式。

### `--sub`——订阅（OAuth）

使用包含 OAuth 令牌的 `.credentials.json` 文件。SDK 需要在每个智能体的会话目录中放置该文件，以便在访问令牌过期时刷新它们。

```
uv run magelab config.yaml --sub                              # 自动检测
uv run magelab config.yaml --sub /path/to/.credentials.json   # 显式指定文件
```

自动检测会依次查找：

1. `$CLAUDE_CONFIG_DIR/.credentials.json`（若已设置）
2. `~/.claude/.credentials.json`（Linux/Windows 上执行 `claude login` 后的默认位置）

在 macOS 上，Claude 将凭证存储在钥匙串（Keychain）中，而不是文件里。macOS 用户应从钥匙串导出凭证到文件，并显式传入该文件路径。

### `--api-key`——API 密钥

使用 `ANTHROPIC_API_KEY` 环境变量。密钥会被转发给每个智能体子进程——不会写入磁盘。

```
uv run magelab config.yaml --api-key                          # 从环境变量读取
uv run magelab config.yaml --api-key /path/to/.env            # 从 .env 文件加载
```

自动检测会依次查找：

1. 当前环境中的 `ANTHROPIC_API_KEY`
2. 从工作目录向上逐层搜索到的 `.env` 文件

### 编程方式

```
from magelab import resolve_sub, resolve_api_key

auth = resolve_sub()                              # 自动检测订阅凭证
auth = resolve_sub(Path("credentials.json"))      # 显式路径

auth = resolve_api_key()                          # 从环境变量读取
auth = resolve_api_key(Path(".env"))              # 从 .env 文件读取
```

认证凭证会自动转发到 Docker 容器——无需额外参数。

### 凭证处理

对于 `--sub`，凭证文件会被复制到输出目录（`output_dir/.sessions/_credentials/.credentials.json`），并以符号链接的方式放入每个智能体的会话目录。所有副本与符号链接的权限都设为 `0600`（仅属主可读写）。对于 `--api-key`，密钥仅通过环境变量传递——输出目录中不会写入任何内容。

---

# ⚙️ 配置

## 组织配置

所有配置都位于单个 YAML 文件中。本节是完整参考。

### 设置

所有行为设置都位于 `settings:` 键下。

| 字段 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `org_name` | string | `"magelab"` | 组织名称。用于输出目录和数据库文件名。 |
| `org_description` | string | `""` | 该配置变体的人类可读描述。存入数据库以供参考。 |
| `org_prompt` | string | `""` | 前置到每个智能体系统提示词中的共享提示词。支持 `{agent_id}` 占位符。 |
| `org_permission_mode` | string | `"acceptEdits"` | Claude Code 权限模式。使用 `"acceptEdits"` 或 `"bypassPermissions"`。 |
| `org_timeout_seconds` | float | `3600` | 整个运行的最长时间（默认 1 小时）。 |
| `agent_timeout_seconds` | float | `900` | 单次智能体调度的最长时间（默认 15 分钟）。 |
| `sync` | bool | `false` | 使用同步的轮次制执行。见[执行模式](#执行模式)。 |
| `sync_max_rounds` | int | — | 当 `sync: true` 时必填。 |
| `sync_round_timeout_seconds` | float | — | 每轮超时。仅在 `sync: true` 时有效。 |
| `wire_notifications` | string | `"all"` | Wire 通知模式：`"all"`、`"tool"`、`"event"` 或 `"none"`。见 [Wire 通知](#wire-通知)。 |
| `wire_max_unread_per_prompt` | int | `10` | 单个 wire 事件提示词中最多投递的未读会话数。 |
| `agent_settings_dir` | string | — | 按角色存放设置的目录路径（相对于配置文件）。见[扩展点](#扩展点)。 |
| `mcp_modules` | dict | `{}` | 进程内 MCP 服务器。见[扩展点](#扩展点)。 |

### 角色

角色是定义一类智能体的模板。多个智能体可以共享同一个角色。

```
roles:
  pm:
    name: "pm"
    model: "claude-opus-4-6"
    max_turns: 100
    role_prompt: |
      You are a project manager. Break down the project into tasks
      and assign them to your development team.
    tools: [management]

  coder:
    name: "coder"
    model: "claude-opus-4-6"
    max_turns: 100
    role_prompt: |
      You are a software engineer. Implement tasks, write tests,
      and submit your work for review.
    tools: [worker, claude_reviewer, claude_basic]
    session_config: "coder"  # 从 agent_settings_dir/coder/ 加载
```

| 字段 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `name` | string | **必填** | 唯一的角色标识符。 |
| `model` | string | **必填** | Anthropic 模型 ID（例如 `"claude-opus-4-6"`）。 |
| `max_turns` | int | `100` | 每次智能体调度中 LLM 的最大回合数。 |
| `role_prompt` | string | **必填** | 定义智能体人设、指令与能力的提示词。 |
| `tools` | list | **必填** | 工具名称和/或[工具包名称](#工具)。 |
| `session_config` | string | — | `agent_settings_dir` 的子目录，会被复制到每个智能体的会话目录。见[扩展点](#扩展点)。 |

### 智能体

智能体是角色的实例。每个智能体都有唯一 ID，并引用一个角色。任何角色字段都可以按智能体覆盖。

```
agents:
  pm_0:
    agent_id: "pm_0"
    role: pm

  coder_1:
    agent_id: "coder_1"
    role: coder

  coder_2:
    agent_id: "coder_2"
    role: coder
    model_override: "claude-sonnet-4-6"
```

| 字段 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `agent_id` | string | **必填** | 唯一的智能体标识符。 |
| `role` | string | **必填** | 引用一个角色名称。 |
| `role_prompt_override` | string | — | 覆盖角色的提示词。 |
| `tools_override` | list | — | 覆盖角色的工具列表。 |
| `model_override` | string | — | 覆盖角色的模型。 |
| `max_turns_override` | int | — | 覆盖角色的 max\_turns。 |
| `session_config_override` | string | — | 覆盖角色的 session\_config。 |

### 网络

控制哪些智能体可以相互看见并交互。若省略，则所有智能体完全互联。

```
network:
  groups:
    dev_team: [coder_1, coder_2, coder_3]
  connections:
    pm_0: [coder_1, coder_2, coder_3]
```

- **组（Groups）** 会创建派系（clique）——成员之间完全连通。适用于稠密子图（例如一个所有人都能互相交谈的团队）。
- **连接（Connections）** 是显式的边，会自动双向对称化。适用于稀疏拓扑（例如 PM 与每个 coder 相连，但 coder 之间互不相连）。
- 一个智能体的连接是其所有组和显式连接的并集。
- 每个智能体都必须在网络配置中的某处出现。
- 网络拓扑支配任务分配、审核请求、wire 消息传递和智能体发现。

### Wire 通知

配置智能体间消息的投递方式。仅当至少一个智能体拥有 `communication` 工具包时才生效。通过设置中的 `wire_notifications` 配置：

```
settings:
  wire_notifications: "all"   # "all"（默认）、"tool"、"event" 或 "none"
```

| 取值 | 行为 |
| --- | --- |
| `all` | 同时使用工具响应注入和事件排队（默认） |
| `tool` | 仅在每次工具响应中追加未读计数 |
| `event` | 仅为空闲智能体排队 wire 事件 |
| `none` | 无自动通知（智能体必须主动轮询） |

`tool` 通知确保智能体在忙碌工作时也能注意到新消息。`event` 通知会在消息到达时唤醒空闲智能体。

### 初始任务

运行开始时即存在、并立即分配的任务。

```
initial_tasks:
  - id: "project_setup"
    title: "Set up the project"
    description: |
      Create the project structure, install dependencies,
      and implement the core module.
    assigned_to: "pm_0"
    review_required: false
```

| 字段 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `id` | string | **必填** | 唯一任务标识符。 |
| `title` | string | **必填** | 简短的任务标题。 |
| `description` | string | **必填** | 完整任务描述。 |
| `assigned_to` | string | **必填** | 要分配给的智能体 ID。 |
| `assigned_by` | string | `"User"` | 任务的分配者。 |
| `review_required` | bool | `false` | 若为 true，任务必须经审核者批准后才能成功。 |

智能体在运行时也可以使用 `tasks_create` 或 `tasks_create_batch` 创建任务。

### 初始消息

启动时发送的 wire 消息——作为初始任务之外传递上下文的另一种方式。

```
initial_messages:
  - participants: [analyst_0, comms_director_0]
    sender: "client"
    body: "Please develop a proposal for our new initiative."
```

| 字段 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `participants` | list | **必填** | 会话中的智能体 ID。 |
| `body` | string | **必填** | 消息内容。 |
| `sender` | string | `"User"` | 消息发送者。 |
| `wire_id` | string | — | 显式指定 wire ID。省略则自动生成。 |
| `task_id` | string | — | 关联到某个任务。 |

---

## 工具

智能体通过进程内 MCP 服务器暴露的工具与框架交互。每个智能体只能看到其角色 `tools` 列表所包含的工具。工具既可以单独指定，也可以作为**工具包**（bundle）指定——工具包是展开为一组相关工具的命名分组。

### 任务工具包

| 工具包 | 用途 | 工具 |
| --- | --- | --- |
| `worker` | 处理分配到的任务 | 提交审核、标记完成、发现审核者 |
| `management` | 分派与跟踪任务 | 批量创建、分配、获取、列出、标记完成、发现连接 |
| `management_nobatch` | 同上，但只能单个创建任务 | 创建、分配、获取、列出、标记完成、发现连接 |

### 审核工具包

| 工具包 | 用途 | 工具 |
| --- | --- | --- |
| `claude_reviewer` | 带代码访问与执行能力的审核 | 提交审核、Read、Grep、Glob、Bash |
| `passive_claude_reviewer` | 带代码访问（只读）的审核 | 提交审核、Read、Grep、Glob |

### Claude Code 工具包

| 工具包 | 用途 | 工具 |
| --- | --- | --- |
| `claude_basic` | 核心工作工具 | Agent、Read、Write、Edit、Bash、Glob、Grep、WebFetch、WebSearch、NotebookEdit、TodoWrite |
| `claude` | Claude Code 的全部内置工具 | `claude_basic` 中的全部工具，外加 AskUserQuestion、Cron、LSP、Skill、Task、Plan/Worktree 工具等。内部用于生成禁用列表——`claude` 中未授予某智能体的工具会被显式屏蔽。 |

### 其他工具包

| 工具包 | 用途 | 工具 |
| --- | --- | --- |
| `communication` | Wire 消息传递 | 连接列表、发送/读取/批量读取消息、会话列表 |
| `coordination` | 时序控制 | sleep（0–60 秒） |

工具包与单个工具名称可以自由混用：

```
tools: [worker, claude_reviewer, claude_basic]
```

所有名称在解析配置时都会校验——拼写错误会被立即发现。

### 框架工具

工具包会展开为单个框架工具。这些是 magelab 通过进程内 MCP 服务器向智能体暴露的工具——每个智能体只能看到其角色所包含的工具。

**任务工具：**

| 工具 | 用途 |
| --- | --- |
| `tasks_create` | 创建单个任务（可选直接分配） |
| `tasks_create_batch` | 一次创建多个任务 |
| `tasks_assign` | 将任务分配给某个智能体 |
| `tasks_get` | 按 ID 获取任务 |
| `tasks_list` | 列出任务（可按负责人、创建者、状态过滤） |
| `tasks_submit_for_review` | 提交工作以供审核，可指定审核者与批准策略（`any`、`majority`、`all`） |
| `tasks_submit_review` | 提交审核决定（`approved` 或 `changes_requested`） |
| `tasks_mark_finished` | 将任务标记为 `succeeded` 或 `failed` |

**通信工具：**

| 工具 | 用途 |
| --- | --- |
| `send_message` | 向智能体发送消息（按收件人或会话 ID） |
| `read_messages` | 读取某个会话中的消息（未读 + 上下文） |
| `batch_read_messages` | 一次读取最多 5 个会话中的未读消息 |
| `conversations_list` | 列出会话（可选仅筛选未读） |

**发现与协调工具：**

| 工具 | 用途 |
| --- | --- |
| `connections_list` | 发现自己可以交互的智能体 |
| `get_available_reviewers` | 列出相连且可执行审核的智能体，并附工作负载信息 |
| `sleep` | 暂停执行（0–60 秒），适合等待其他智能体 |

### 可见性

部分工具带有智能体无法控制的隐藏作用域限制：

- **`tasks_list`** 只显示未分配的任务，以及分配给调用方智能体或其连接的任务。
- **`connections_list`** 会从智能体快照中剥离内部细节（工具、提示词、max\_turns）。
- **`send_message`** 发往组时会校验所有两两之间的连通性，而不只是发送者到各个成员。

完整的工具规格、实现细节和校验规则，见 [`src/magelab/tools/README.md`](/sidsrinivasan/magelab/blob/master/src/magelab/tools/README.md)。

---

## 扩展点

magelab 提供两种机制，用于在内置工具之外扩展智能体的能力。

### 进程内 MCP 服务器

将自定义的领域专用工具声明为 Python [FastMCP](https://github.com/modelcontextprotocol/python-sdk) 服务器。框架会在启动时加载它们，为每个智能体创建代理，并管理其生命周期。

```
settings:
  mcp_modules:
    voting: "my_experiment.voting_server"
    scoring: "my_experiment.scoring_server"
```

在角色的工具列表中用 `mcp__<server>__<tool>` 前缀引用 MCP 工具：

```
roles:
  analyst:
    tools: [worker, claude_basic, mcp__voting__cast_vote, mcp__scoring__submit_score]
```

该模块必须暴露一个 `server` 属性，且为 `FastMCP` 实例：

```
from mcp.server.fastmcp import FastMCP

server = FastMCP("voting")

@server.tool()
async def cast_vote(agent_id: str, proposal_id: str, vote: str) -> str:
    """Cast a vote on a proposal."""
    # agent_id 由框架自动注入，对智能体不可见
    ...
```

声明了 `agent_id` 参数的工具会自动注入该参数——智能体永远不会看到或提供它。这样你的服务器就能知道是哪个智能体在调用，而无需向 LLM 暴露这一信息。多个智能体会并发调用同一个服务器，因此处理函数必须是异步安全的。

模块还可以暴露可选的 `init(context)` 函数（必须是同步的）。如果存在，框架会在启动时调用它，并传入一个 `MCPContext`，其中提供对本次运行 SQLite 数据库的访问（用于持久化）以及一个用于主动通知智能体的事件发射器。事件发射器分发 `MCPEvent`——每个事件携带一个 `payload` 字符串，会被原样渲染为目标智能体的提示词，让你的服务器完全控制智能体看到的内容。没有 `init` 的模块就是纯无状态的工具提供者。完整的 MCP 模块生命周期、代理创建和工具解析细节，见 [`src/magelab/tools/README.md`](/sidsrinivasan/magelab/blob/master/src/magelab/tools/README.md)。

### 智能体设置目录

每个智能体都作为 Claude Code 子进程运行，拥有自己隔离的配置目录。`agent_settings_dir` 和 `session_config` 字段把按角色的配置送入每个智能体的会话——从而可以使用 Claude Code 的全部原生扩展点。

```
agent_settings/
├── coder/
│   ├── settings.json        # 模型偏好、权限覆盖
│   ├── .mcp.json            # 外部 MCP 服务器（Slack、GitHub、数据库）
│   ├── CLAUDE.md            # 项目级指令
│   ├── skills/              # 自定义斜杠命令
│   └── agents/              # 自定义智能体定义
└── pm/
    ├── settings.json
    └── CLAUDE.md
```

```
settings:
  agent_settings_dir: "./agent_settings"   # 相对于配置文件

roles:
  coder:
    session_config: "coder"    # 将 agent_settings/coder/ 复制到每个 coder 的会话目录
  pm:
    session_config: "pm"

agents:
  coder_2:
    session_config_override: "coder_special"  # 为特定智能体覆盖
```

Claude Code 配置目录支持的任何内容在这里都能用。外部 MCP 服务器、自定义技能、插件以及未来的 Claude Code 功能都可以直接提供给智能体，而无需 magelab 对每一项提供显式支持。关于每个智能体会话的搭建方式以及配置如何分发，见 [`src/magelab/runners/README.md`](/sidsrinivasan/magelab/blob/master/src/magelab/runners/README.md)。

---

# 🔧 使用

## CLI

```
# 全新运行
uv run magelab config.yaml --sub
uv run magelab config.yaml --api-key
uv run magelab config.yaml --sub -o ./my_run             # 自定义输出目录
uv run magelab config.yaml --sub --no-frontend            # 禁用面板

# Docker
uv run magelab config.yaml --sub --docker                 # 在容器中运行
uv run magelab config.yaml --sub --docker-build           # 先强制重建镜像

# 批量
uv run magelab config.yaml --sub --runs 5 --max-concurrent 2

# 恢复
uv run magelab --sub -o ./my_run --resume continue        # 从智能体上次中断处继续
uv run magelab --sub -o ./my_run --resume fresh           # 将进行中任务置为失败并重新开始

# 查看已完成的运行（只读面板，无需认证）
uv run magelab --view myorg.db -o ./my_run
uv run magelab --view-batch myorg.db -o ./batch_dir
```

| 参数 | 描述 |
| --- | --- |
| `--sub [path]` | 订阅认证。可选：`.credentials.json` 的路径。 |
| `--api-key [path]` | API 密钥认证。可选：`.env` 文件的路径。 |
| `-o, --output-dir` | 输出目录（默认：`{org_name}/{timestamp}/`）。 |
| `-d, --docker` | 在 Docker 容器中运行组织阶段。 |
| `-D, --docker-build` | 强制重建 Docker 镜像，然后在 Docker 中运行。 |
| `--no-frontend` | 禁用实时浏览器面板。 |
| `--frontend-port` | 面板端口（默认 8765）。批量运行时的基准端口（每次运行递增）。 |
| `--runs N` | 运行总次数（默认 1）。 |
| `--max-concurrent N` | 最大同时运行数（默认 1）。 |
| `--resume continue` | 从智能体上次中断处恢复已停止的运行。 |
| `--resume fresh` | 恢复运行，并将进行中的任务置为失败。 |
| `--view DB_NAME` | 为某次已完成的运行打开只读面板。 |
| `--view-batch DB_NAME` | 为批次目录中的所有运行打开面板。 |

---

## Python API

pipeline 模块是主要的编程接口。

### `run_pipeline`

```
import asyncio
from magelab import run_pipeline, resolve_sub

auth = resolve_sub()

outcomes = asyncio.run(run_pipeline(
    config_path="config.yaml",
    output_dir="./my_run",
    auth=auth,
    frontend_port=8765,        # None 表示禁用面板
))
```

| 参数 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `config_path` | `str` | **必填** | YAML 配置文件的路径。 |
| `output_dir` | `str \| Path` | **必填** | 所有输出的目录。 |
| `auth` | `ResolvedAuth` | **必填** | 来自 `resolve_sub()` 或 `resolve_api_key()`。 |
| `stages` | `list[StageFn \| None]` | `None` | 阶段回调。`None` = 单次运行且无回调。 |
| `frontend_port` | `int \| None` | `None` | 面板端口。`None` = 不启用面板。 |
| `abort_on` | `frozenset[RunOutcome]` | `{RunOutcome.FAILURE}` | 会提前终止流水线的结果。 |
| `docker` | `"run" \| "build" \| None` | `None` | `"run"` = 使用 Docker，`"build"` = 先重建镜像。 |
| `resume_mode` | `ResumeMode \| None` | `None` | `"continue"` 或 `"fresh"`。`None` = 全新运行。 |

返回 `list[RunOutcome]`——每次组织运行对应一个结果。可能取值：

| `RunOutcome` | 含义 | 退出码 |
| --- | --- | --- |
| `SUCCESS` | 所有任务成功完成 | 0 |
| `NO_WORK` | 没有创建或分配任何任务 | 0 |
| `PARTIAL` | 部分任务成功，部分失败 | 1 |
| `TIMEOUT` | 达到全局超时 | 2 |
| `FAILURE` | 所有任务失败或发生致命错误 | 3 |

### `run_pipeline_batch`

```
from magelab import run_pipeline_batch, resolve_api_key

auth = resolve_api_key()

all_outcomes = asyncio.run(run_pipeline_batch(
    config_path="config.yaml",
    output_dirs=["run_1", "run_2", "run_3"],
    auth=auth,
    max_concurrent=2,
    base_frontend_port=8765,   # run_1 :8765，run_2 :8766，……
))
```

| 参数 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `config_path` | `str` | **必填** | YAML 配置文件的路径（所有运行共用）。 |
| `output_dirs` | `list[str \| Path]` | **必填** | 每次运行一个输出目录。 |
| `auth` | `ResolvedAuth` | **必填** | 来自 `resolve_sub()` 或 `resolve_api_key()`。 |
| `stages` | `list[StageFn \| None]` | `None` | 阶段回调（所有运行共用）。`None` = 单次运行且无回调。 |
| `max_concurrent` | `int` | `1` | 最大同时执行的运行数。 |
| `base_frontend_port` | `int \| None` | `None` | 起始端口。端口在各运行之间池化复用（池大小 = `max_concurrent`）。 |
| `abort_on` | `frozenset[RunOutcome]` | `{RunOutcome.FAILURE}` | 会提前终止每条流水线的结果。 |
| `docker` | `"run" \| "build" \| None` | `None` | `"run"` = 使用 Docker，`"build"` = 先重建镜像。 |
| `resume_mode` | `ResumeMode \| None` | `None` | `"continue"` 或 `"fresh"`。`None` = 全新运行。 |

返回 `list[list[RunOutcome]]`——每次运行对应一个结果列表。

### 查看已完成的运行

```
from magelab import view_run, view_run_batch

view_run("./my_run/myorg.db", frontend_port=8765)
view_run_batch(["run_1/myorg.db", "run_2/myorg.db"], base_frontend_port=8765)
```

**`view_run`**——为单次已完成的运行打开只读面板。会阻塞直到 Ctrl+C。

| 参数 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `db_path` | `str \| Path` | **必填** | SQLite 数据库文件的路径。 |
| `frontend_port` | `int` | `8765` | 面板端口。 |

**`view_run_batch`**——为多次运行打开面板，每次运行使用独立端口。

| 参数 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `db_paths` | `list[str \| Path]` | **必填** | SQLite 数据库文件的路径列表。 |
| `base_frontend_port` | `int` | `8765` | 起始端口（第 *i* 次运行使用 base + *i*）。 |

---

## 流水线

流水线是一组**阶段回调**，每两个相邻阶段之间会执行一次组织运行。阶段在宿主机上运行；组织运行则在本地或 Docker 中执行。你可以借此加入实验设置、评估或多阶段工作流。

```
[setup, evaluate]         →  setup()  → run org → evaluate()
[setup, shock, evaluate]  →  setup()  → run org → shock() → run org → evaluate()
[None, evaluate]          →  (skip)   → run org → evaluate()
```

N 个阶段会产生 N-1 次组织运行。不需要回调的阶段用 `None` 表示。不传 `stages` 参数时，`run_pipeline` 只运行一次组织，无回调——等同于 CLI 的行为。每次组织运行按配置采用异步或同步执行——见[执行模式](#执行模式)。

### 阶段回调（`StageFn`）

阶段回调的签名如下（可从 `magelab` 导入为 `StageFn`）：

```
def my_stage(output_dir: Path, logger: logging.Logger, config: OrgConfig) -> OrgConfig | None
```

| 参数 | 类型 | 描述 |
| --- | --- | --- |
| `output_dir` | `Path` | 流水线输出目录。将种子文件写入 `output_dir / "workspace"`。 |
| `logger` | `logging.Logger` | 本次流水线运行的框架日志记录器。写入 `logs/framework.log`。 |
| `config` | `OrgConfig` | 当前组织配置，包含上一次组织运行产生的任何运行时变更。 |
| **返回值** | `OrgConfig \| None` | 返回 `None` 表示复用当前配置。返回新的 `OrgConfig` 可覆盖下一次组织运行的配置。 |

阶段可以是同步或异步的——异步阶段会被自动 await。

```
import shutil
from pathlib import Path
from magelab import OrgConfig, run_in_workspace

async def setup(output_dir: Path, logger, config: OrgConfig) -> None:
    shutil.copy("data/train.json", output_dir / "workspace" / "train.json")
    shutil.copy("requirements.txt", output_dir / "workspace" / "requirements.txt")
    # 在容器内安装实验依赖
    await run_in_workspace(["pip", "install", "-r", "requirements.txt"], output_dir=output_dir, logger=logger)

async def evaluate(output_dir: Path, logger, config: OrgConfig) -> None:
    result = await run_in_workspace(["python", "predict.py"], output_dir=output_dir, logger=logger)
    logger.info("stdout: %s", result.stdout)
```

### `run_in_workspace`

在工作区目录中运行命令。如果流水线使用了 Docker，命令会在智能体所用的同一个容器内运行（通过 `docker exec`）——因此智能体安装的任何包都可用。否则在本地运行。该函数是异步的。

```
from magelab import run_in_workspace

result = await run_in_workspace(
    cmd=["python", "src/predict.py", "data/test.json"],
    output_dir=output_dir,
    auth=auth,           # 需要时把 API 密钥转发到容器
    timeout=120,
    logger=logger,
)
print(result.stdout)
```

| 参数 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `cmd` | `list[str]` | **必填** | 要运行的命令（例如 `["python", "predict.py"]`）。 |
| `output_dir` | `Path` | **必填** | 流水线输出目录（`workspace/` 的父目录）。 |
| `env` | `dict \| None` | `None` | 额外的环境变量（仅本地模式）。 |
| `auth` | `ResolvedAuth \| None` | `None` | Docker 模式下转发到容器的 API 密钥。 |
| `timeout` | `float \| None` | `None` | 超时时间（秒）。 |
| `logger` | `Logger \| None` | `None` | 用于记录命令执行与结果的日志记录器。 |

返回一个 `WorkspaceResult`，包含 `.returncode`、`.stdout` 和 `.stderr`（均为字符串）。它特别适合评估智能体自己编写的代码——例如，用智能体构建的 `predict.py` 在留出的测试集上运行。它确保你的评估在与智能体相同的环境（本地或 Docker）中运行。

在设置阶段使用 `run_in_workspace`，可以在组织运行前于容器内安装实验专用依赖：

```
await run_in_workspace(["pip", "install", "-r", "requirements.txt"], output_dir=output_dir)
```

### 失败时中止

默认情况下，任何组织运行失败都会中止流水线。可通过 `abort_on` 控制：

```
from magelab import run_pipeline, RunOutcome

outcomes = asyncio.run(run_pipeline(
    config_path="config.yaml",
    output_dir="./run",
    auth=auth,
    abort_on=frozenset({RunOutcome.FAILURE}),  # 默认
    # abort_on=frozenset(),                    # 永不中止
))
```

完整的流水线 API（阶段签名、恢复逻辑、配置快照），见 [`src/magelab/pipeline/README.md`](/sidsrinivasan/magelab/blob/master/src/magelab/pipeline/README.md)。

---

## 前端面板

magelab 内置一个实时浏览器面板，通过 WebSocket 流式推送编排器状态。默认在 8765 端口启用。

运行过程中打开 `http://localhost:8765` 可以看到：

- 智能体状态（空闲、工作中、审核中）与事件队列
- 任务生命周期（已创建、已分配、审核中、成功、失败）
- 智能体之间的 wire 会话
- 完整的智能体对话记录（LLM 响应、工具调用、工具结果）
- 工作区文件浏览器
- 运行结果、耗时与成本

运行结束后面板仍然保持运行——按 Ctrl+C 停止。批量运行时，每次运行从 `--frontend-port` 开始各占一个端口。

### 查看已完成的运行

使用 `--view` 可以从 SQLite 数据库打开只读面板，无需重新运行任何内容：

```
uv run magelab --view myorg.db -o ./my_run
uv run magelab --view-batch myorg.db -o ./batch_dir
```

---

## Docker

`--docker` 参数会在容器内运行组织阶段。阶段回调在宿主机上运行，但会使用 `run_in_workspace` 在同一个容器内执行命令。

```
uv run magelab config.yaml --sub --docker          # 需要时构建镜像
uv run magelab config.yaml --sub --docker-build    # 强制重建
```

工作原理：

1. 首次使用时（或传入 `--docker-build` 时），会基于仓库的 Dockerfile 构建 `magelab:latest` 镜像
2. 流水线启动时创建一个长期存活的容器，并在所有阶段（setup → org → evaluate）中一直保持运行
3. 宿主机的输出目录被挂载到容器内的 `/app`
4. 转发认证凭证（见[认证](#认证)）
5. 以宿主机用户的身份运行，避免挂载文件出现权限问题
6. 流水线完成后容器会被自动移除

由于容器在整条流水线期间持续存在，智能体在组织运行期间安装的包（例如 `pip install tiktoken`）可供之后通过 `run_in_workspace` 运行的评估脚本使用。

在容器内，`python` 和 `pip` 都指向 magelab 的虚拟环境（`/opt/magelab/.venv/bin/`）。这意味着智能体的 `pip install` 命令、`pytest` 和评估脚本共享同一个 Python 环境。

智能体的工作目录是 `/app/workspace/`——它们的所有文件操作都在这里发生。输出目录的其余部分（`/app/.sessions/`、`/app/logs/`、数据库等）在技术上也对智能体可见，但它们没有理由去访问。

10 个智能体时，每个容器的内存占用约为 5 GB。批量运行时，镜像会在批次开始前构建一次，每次运行各获得自己的容器。

**编程方式：** 向 `run_pipeline` 或 `run_pipeline_batch` 传入 `docker="run"`，即可在 Docker 中运行组织阶段。使用 `docker="build"` 先强制重建镜像。使用 `run_in_workspace` 的阶段回调会自动在同一个容器内运行——无需额外参数。

**注意：** 自动构建 Docker 镜像需要仓库中的 Dockerfile，因此 `--docker-build` / `docker="build"` 仅在从克隆的仓库或 git 子模块中运行时可用。

---

# 📖 工作原理

## 功能特性

magelab 的功能是模块化的——可根据你的组织需要任意组合使用。

### 任务管理

给智能体配置任务工具（`worker`、`management` 工具包）即可启用结构化任务工作流。不配置这些工具时，智能体会用它们手头的 Claude Code 工具独立运行。

- **创建**——在配置中定义初始任务。拥有管理工具的智能体可以在运行时额外创建任务，单个或批量均可。
- **分配**——任务分配给特定智能体。网络拓扑决定谁可以分配给谁。
- **完成**——智能体将任务标记为 `succeeded` 或 `failed`。当所有智能体都处于静默状态（空闲且事件队列为空）时，组织终止。

### 任务审核

在任务上设置 `review_required: true`，并给智能体配置相应的工具包（提交方用 `worker`，审核方用 `claude_reviewer` 或 `passive_claude_reviewer`）。

1. worker 提交任务以供审核，并指定审核者与批准策略（`any`、`majority` 或 `all`）
2. 每位审核者会收到包含任务详情和 worker 提交内容的提示
3. 审核者批准或请求修改
4. worker 会收到结果通知：
   - **已批准**——worker 可以将任务标记为成功
   - **请求修改**——worker 根据反馈迭代并重新提交
5. 支持多轮审核——完整审核历史会包含在每次提示中

框架强制要求：`review_required` 的任务未经批准不能标记为成功。审核者关注什么由你决定——在审核者的角色提示词中提供审核标准和指令即可。

### Wire 消息传递

**Wire** 是 magelab 的智能体间通信原语——智能体之间的异步消息线程。给智能体配置 `communication` 工具包即可启用。每一组唯一的参与者共享同一条 wire（会话线程）。

消息通过两条通知路径投递：

- **工具通知**——未读计数追加到每次工具响应中，让智能体在工作时也能注意到消息
- **事件通知**——为空闲智能体排队 wire 事件，将其唤醒

两条路径默认都启用。可通过[设置](#wire-通知)中的 `wire_notifications` 配置。

关于任务生命周期、审核状态机、网络拓扑和 wire 模型的细节，见 [`src/magelab/state/README.md`](/sidsrinivasan/magelab/blob/master/src/magelab/state/README.md)。

---

## 事件

magelab 是事件驱动的。系统中发生某件事时——任务被分配、审核完成、消息到达——就会发出一个**事件**并排入目标智能体的队列。编排器逐个出队事件，并用基于该事件构建的提示词调度智能体。

### 事件类型

| 事件 | 触发条件 | 目标 |
| --- | --- | --- |
| `TaskAssignedEvent` | 任务被分配给某个智能体 | 被分配者 |
| `ReviewRequestedEvent` | worker 提交任务以供审核 | 每位审核者 |
| `ReviewFinishedEvent` | 所有审核者都已响应 | 提交任务的 worker |
| `TaskFinishedEvent` | 被委派的任务被标记为成功或失败 | 最近一次分配该任务的智能体 |
| `WireMessageEvent` | 会话中发布了消息 | 每位参与者 |
| `ResumeEvent` | 通过 `--resume continue` 恢复运行 | 当时正在工作中的智能体 |
| `MCPEvent` | 进程内 MCP 服务器发出事件 | 服务器指定的任意智能体 |

### 投递时机

每个事件都代表智能体应当做出反应的事情——任务分配、审核结果、收到的消息。**事件只有在智能体结束当前回合时才会被投递。** 模型是每回合一个事件：编排器投递一个事件，智能体对此做出反应，当智能体结束回合时编排器再投递下一个事件。智能体运行期间，新事件会排队等待。

因此，在角色提示词中引导智能体何时结束回合会很有帮助——例如，“提交审核请求后结束你的回合并等待结果。”框架内部已经会给智能体一些提示，但在提示词中显式指导能让你拥有更多控制权。事件如何被格式化为智能体提示词，见 [`src/magelab/runners/prompts.py`](/sidsrinivasan/magelab/blob/master/src/magelab/runners/prompts.py)。

### 过期

如果系统状态在事件投递之前已经越过该事件，事件就会过期。例如，如果 `TaskAssignedEvent` 出队时任务已经完成，该事件会被丢弃，而不是用过期信息误导智能体。wire 事件同理——如果智能体已经通过工具调用读取了消息，排队的 `WireMessageEvent` 就是过期的，会被跳过。过期事件会记录在数据库中，但永远不会被投递。

### 通知与事件的区别

`TaskFinishedEvent` 通知的是*最近一次分配*该任务的智能体，而不是完成任务的智能体。管理者正是通过这种方式得知委派的工作已完成。完成任务的智能体不会收到自己完成工作的事件——它本来就知道，因为正是它调用了 `tasks_mark_finished`。

关于每个事件的过期条件、wire 提示词批处理和完整的投递生命周期，见 [`src/magelab/README.md`](/sidsrinivasan/magelab/blob/master/src/magelab/README.md)。

---

## 执行模式

### 异步（默认）

每个智能体作为一个并发循环运行：从自己的队列取出事件，处理，然后回到等待状态。所有智能体并行运行。当所有智能体都**静默**——空闲、队列为空且没有在途事件——或达到全局超时时，组织终止。

### 同步

编排器驱动离散的轮次。每一轮：

1. 排空所有智能体队列
2. 处理这些事件（每个智能体内部串行，智能体之间并发）
3. 本轮期间产生的新事件排入*下一*轮

这样可以形成清晰的轮次边界——第 N 轮的一切只基于第 N-1 轮的事件。当没有事件剩余或达到 `sync_max_rounds` 时终止。

```
settings:
  sync: true
  sync_max_rounds: 20
  sync_round_timeout_seconds: 300  # 每轮 5 分钟
```

---

## 输出目录

每次运行都会生成如下结构的输出目录：

```
output_dir/
├── {org_name}.db          # SQLite 数据库——所有状态，运行期间持续持久化
├── workspace/             # 智能体可见的共享工作目录
├── .sessions/             # 每个智能体的 Claude Code 会话目录
│   ├── coder_0/
│   ├── coder_1/
│   ├── _configs/           # 暂存的 agent_settings_dir 内容
│   └── _credentials/      # 暂存的认证凭证（--sub 模式）
├── configs/
│   ├── 000_start.yaml     # 每次组织运行前的配置快照
│   └── 000_end.yaml       # 运行后的配置快照（捕获运行时变更）
└── logs/
    ├── framework.log      # 框架级日志
    ├── transcripts/
    │   ├── coder_0.txt    # 每个智能体的完整对话记录
    │   └── pm_0.txt
    └── wires/
        └── {wire_id}.txt  # 每条 wire 的会话日志
```

- **`workspace/`**——所有智能体共享的工作目录。每个智能体看到相同的文件——工作区内没有按智能体的隔离。写入种子文件的阶段回调应写入 `output_dir / "workspace"`。
- **`.sessions/`**——每个智能体的 `CLAUDE_CONFIG_DIR`。会话文件在重启后仍然保留，并可用于恢复对话。
- **`{org_name}.db`**——SQLite 数据库。详见[持久化与恢复](#持久化与恢复)。
- **`configs/`**——每次组织运行前后的 YAML 快照，便于审计。
- **`logs/`**——框架日志和人类可读的对话记录。对话记录也存于数据库中，但文本文件便于快速查看。

---

## 持久化与恢复

SQLite 数据库（`{org_name}.db`）随着运行推进捕获所有状态。运行期间数据库是只写的——所有操作状态都保存在内存中，数据库作为持久记录。只有在恢复运行（重建状态）和事后分析时才会从中读取。你可以用任何 SQLite 客户端直接查询它。

### 数据库表

| 表 | 内容 |
| --- | --- |
| `run_meta` | 每次组织运行一行：结果、耗时、总成本、任务计数（成功/失败/未完成）、错误计数（限流、过载、其他 API 错误）、是否超时，以及完整组织配置的 JSON 快照 |
| `run_events` | 每个被投递的事件：类型、目标/来源智能体、关联任务/wire、结果（已投递、过期、错误）、成本、耗时、回合数 |
| `run_transcripts` | 每个智能体的完整对话记录：助手文本、工具调用、工具结果，附带回合编号 |
| `task_items` | 所有任务：状态、标题、描述、负责人、审核记录、结果、时间戳 |
| `agent_roles` / `agent_instances` | 角色定义和每个智能体的状态：模型、工具、提示词、当前状态（空闲/工作中/审核中）、当前任务、会话 ID |
| `network_edges` / `network_groups` | 网络拓扑 |
| `wire_meta` / `wire_messages` / `wire_read_cursors` | Wire 会话、消息以及每个智能体的读取位置 |

MCP 模块可以通过 `init(context)` 注册额外的表，用于领域特定的持久化。成本跟踪是自动的——数据库和面板都会报告每个智能体以及总的美元支出。

### `--resume continue`

从智能体上次中断处继续。进行中的任务保持进行中。每个智能体的 Claude Code 会话都会带着完整对话历史恢复。适用于崩溃恢复、`docker stop` 之后，或作为多阶段流水线的一部分（后续组织运行基于之前的状态继续构建）。

### `--resume fresh`

将所有进行中的任务置为失败，然后干净地重新开始，同时保留历史数据（已完成任务、对话记录、成本）。适合智能体卡住后重试——在配置中提供新的初始任务或消息，让智能体有新的工作可接手。

### 优雅关闭

SIGTERM 会被转换为 SIGINT，因此 `docker stop` 会触发正确的清理——会话 ID、成本和结果都会在退出前持久化。如果关闭开始时某个智能体正处于回合中，其会话 ID 会被捕获，以便 `--resume continue` 能够恢复它。

---

## 提示词建议

智能体由其角色提示词和组织提示词驱动。以下建议可以写进提示词，让智能体行为更加明确——都不是必需的，但有助于减少歧义。

### 完成门禁

如果没有显式的门禁，智能体可能会随意把任务标记为完成。

- 要求测试通过后才能将任务标记为完成
- 要求所有被委派的任务都完成后，委派者才能将自己的任务标记为完成
- 告诉智能体在开始实现之前先探索代码库

### 审核工作流

- 明确要求请求多少位审核者（“请求另一位智能体审核你的工作”）
- 提供选择审核者的标准
- 给审核智能体明确的审核标准

### Wire 消息传递

- 指导智能体何时应主动给他人发消息
- 区分何时使用消息传递、何时使用任务/审核系统

### 工作区纪律

- “不要读取、写入或修改工作目录之外的文件”

---

## 架构

magelab 基于 **Claude Code** 构建（通过 [Claude Agent SDK](https://github.com/anthropics/claude-code-sdk-python)）。每个智能体作为一个携带持久会话状态的 Claude Code 子进程运行。runner 接口是抽象的——编排器只与该接口交互，工具系统不依赖任何特定的 LLM 后端。

实现细节见内部文档：

| 文档 | 范围 |
| --- | --- |
| [`src/magelab/README.md`](/sidsrinivasan/magelab/blob/master/src/magelab/README.md) | 包概览——编排器、配置、事件、内部机制 |
| [`src/magelab/pipeline/README.md`](/sidsrinivasan/magelab/blob/master/src/magelab/pipeline/README.md) | 流水线执行——阶段、批量运行、Docker |
| [`src/magelab/state/README.md`](/sidsrinivasan/magelab/blob/master/src/magelab/state/README.md) | 任务生命周期、智能体注册表、网络拓扑、wire 模型 |
| [`src/magelab/tools/README.md`](/sidsrinivasan/magelab/blob/master/src/magelab/tools/README.md) | 工具规格、工具包、实现、MCP 模块 |
| [`src/magelab/runners/README.md`](/sidsrinivasan/magelab/blob/master/src/magelab/runners/README.md) | Runner 接口、Claude runner、提示词系统 |
