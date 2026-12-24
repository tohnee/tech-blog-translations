---
title: "深入 Codex 沙箱内部"
title_en: "Inside the Codex sandbox"
date: 2026-11-18
source: https://openai.com/index/inside-the-codex-sandbox/
crawled: 2026-12-22
translated: 2026-12-24
---

# 深入 Codex 沙箱内部

> 原文：[Inside the Codex sandbox](https://openai.com/index/inside-the-codex-sandbox/) · OpenAI 博客

在 OpenAI，我们在保护智能体安全时采取[纵深防御](https://en.wikipedia.org/wiki/Defense_in_depth_(computing))（defense in depth）的方法。尽管我们在训练和对齐上的投入是这项工作的根基，我们也在智能体执行框架（harness）[Codex](https://github.com/openai/codex) 中实现了若干特性，以提供额外保护。由于 Codex 最常见（也潜在最有风险）的行为之一就是在你的计算机上运行命令，我们构建了 *Codex 沙箱*，让 Codex 能够在你现有的环境中、在你控制的文件系统和网络限制之内工作。

[*沙箱*](https://en.wikipedia.org/wiki/Sandbox_(computer_security))限制一个程序在运行时能访问的内容。对于一个整理照片的任务，你可以把 Codex 沙箱配置为允许命令读取和修改 `~/Pictures` 中的文件，同时阻断网络访问以防上传。对于代码审查，你可以允许访问在线文档，同时保持源文件只读。用户通过[*权限配置文件*](https://learn.chatgpt.com/docs/permissions)（permission profiles）配置 Codex 沙箱，它定义了一次 Codex 会话的文件系统和网络限制。

在本文中，我们将首先讨论 Codex 沙箱默认值背后的取舍，然后解释沙箱的设计以及执行框架如何用它来运行命令。我们将展示终端用户和企业如何按自身需要定制其权限，以及开发者如何在自己的工具中复用这个沙箱。最后，我们会考察这些限制在 macOS、Linux 和 Windows 上是如何强制执行的。

## 划定沙箱边界

在 Codex 中，我们的理念是为沙箱指定保守但仍能支撑有意义工作的默认值。例如，以 Git 仓库作为工作区根目录时，内置的 `:workspace` 权限配置文件：

- **允许在工作区内写入，同时保持 `.git`、`.codex` 等目录只读。**这让 Codex 可以编辑源代码而无须为每次改动请求许可，同时防止直接修改 `.codex/config.toml` 或 `.git/hooks` 下的 Git 钩子。
- **允许广泛的文件系统读取，但受用户既有操作系统权限约束。**编译器、运行时和构建工具依赖仓库之外的 SDK、库和配置。把读取限制在工作区内会破坏许多日常流程。代价是机器上其他位置的敏感文件可能仍然可读（例如包含 API 密钥的配置文件）。
- **禁用网络访问。**这阻断了向外部服务的直接上传，包括把命令能读到的数据渗出的尝试。它同时也阻止了下载依赖项这类正当操作，后者需要额外的访问权限。

这些限制能防范一大类不良行为，但有害操作仍然可能发生。例如，智能体可能向本地安装的包（如 `node_modules/prettier`）注入恶意代码。这类改动可能不会出现在 `git status` 中，因为 `node_modules` 通常被 Git 忽略。如果用户的编辑器在保存时运行那份 Prettier，仅仅保存一个文件就可能在 Codex 沙箱之外执行恶意代码。这正是我们采取纵深防御方法的原因：沙箱限制命令能访问什么，而训练与对齐帮助模型按照用户意图使用这些访问权限。

关于如何定制沙箱权限并在企业环境中与其他保护措施结合使用，请参阅 [Codex 安全指南](https://learn.chatgpt.com/docs/enterprise/security-cookbook)。

## 设计沙箱

虚拟机和[容器](https://opencontainers.org/)是两种常用的沙箱机制，但 Codex 沙箱采取了不同的思路。Codex 不是把计算迁移到单独的环境中来提供隔离，而是利用各平台自身的沙箱设施，去约束运行在用户现有环境中的命令。

对许多开发者来说，他们的笔记本电脑就是一个随自己心意改造的定制开发环境。在 Docker 容器里复现那样的环境可能颇费功夫，而且有些流程仍依赖运行在宿主机上的工具。

举例来说，设想在 Mac 上用 Codex 开发一个 iOS 应用。如果你决定把 Codex 放进 Docker 里运行来实现沙箱化，Codex 将无法运行由原生 Mac 可执行文件组成的 iOS 构建工具链，也无法启动 iPhone 模拟器来运行代码。基于 Docker 的流程可以把构建和模拟器操作委托给 Mac 宿主机，但这些操作将在容器的沙箱之外执行，需要另行施加限制。对 Codex 而言，我们更愿意保持简单：重度投入操作系统特定的沙箱技术，让 Codex 能在最契合当前任务的环境中运行。

执行框架通过一个跨 macOS、Windows 和 Linux 的统一 API 来暴露这些操作系统特定的沙箱机制。这个 API 接受一个命令和一个权限配置文件。如果权限配置文件允许受限的网络访问，调用方必须提供一个网络代理来强制执行这些限制：

#### Python

```
# This is a simplified version of the actual API.
def spawn_command_under_sandbox(
    program_and_args: list[str],
    cwd: Path,
    env: dict[str, str],
    permission_profile: PermissionProfile,
    network_proxy: NetworkProxy | None,
) -> Child:
```

这个函数在沙箱中启动进程，并返回一个执行框架可用来等待其结束的 `Child` 句柄。每个子进程都会继承其父进程的沙箱约束，因此这些限制适用于该命令引发的整个进程树，甚至包括比原进程存活更久的后代进程。

下图展示了从配置到运行一条受沙箱约束的命令，这些环节如何拼合在一起。后续小节将解释每个阶段。

![流程图：配置与托管需求定义会话权限配置文件；Codex 执行框架在 macOS、Linux 或 Windows 上以平台特定的沙箱限制启动命令。子进程继承这些限制，可选的网络代理强制执行域名规则。](https://images.ctfassets.net/kftzwdyauwt9/7phvBtHTMSTY6vHJx9YL9L/0a4cf5a80f25882a663681872f648617/codex-sandbox-command-desktop-light.png?w=3840&q=90&fm=webp)

## 执行框架如何利用沙箱

正如[展开 Codex 智能体循环](https://openai.com/index/unrolling-the-codex-agent-loop/)一文所解释的，Codex 执行框架负责执行模型生成的工具调用。对于编程任务，最常用的工具是 *shell 工具*，它像用户在 Bash 这样的交互式 shell 中那样运行命令。这里我们考察 [one-shot](https://github.com/openai/codex/blob/60947e234156ac12bdb7fba2477d3965f166bd34/codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs#L483-L512) [`exec_command`](https://github.com/openai/codex/blob/60947e234156ac12bdb7fba2477d3965f166bd34/codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs#L483-L512) [shell 工具](https://github.com/openai/codex/blob/60947e234156ac12bdb7fba2477d3965f166bd34/codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs#L483-L512)，以说明执行框架如何利用沙箱实现所需的保护。

以下是 *不带沙箱* 时 Codex 执行框架兑现 `exec_command` 工具调用的简化版本：

#### Python

```
# Illustrative implementation of the exec_command tool call.

class ExecCommandToolCall:
    cmd: str
    workdir: str | None = None
    shell: str | None = None
    login: bool = True
    timeout_ms: int = 10_000


def perform_exec_command(tool_call: ExecCommandToolCall):
    program_and_args = [
        tool_call.shell or os.environ.get("SHELL") or "/bin/sh",
        "-lc" if tool_call.login else "-c",
        tool_call.cmd,
    ]
    child = subprocess.Popen(
        program_and_args,
        # workdir defaults to the turn's cwd, assumed here to be the process cwd.
        cwd=Path(tool_call.workdir or ".").absolute(),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    output, exit_code = collect_output(child, timeout_ms=tool_call.timeout_ms)
    return {"output": output, "exit_code": exit_code}
```

为了对命令施加沙箱，执行框架把对 `subprocess.Popen()` 的调用替换为 `spawn_command_under_sandbox()`。执行框架提供权限配置文件，并在需要时提供网络代理：

#### Python

```
# Honoring the exec_command tool call while enforcing sandbox constraints.

def perform_exec_command_with_sandboxing(
    tool_call: ExecCommandToolCall,
    permission_profile: PermissionProfile,
    network_proxy: NetworkProxy | None,
):
    # ...build program_and_args as in the previous example...
    child = spawn_command_under_sandbox(
        program_and_args=program_and_args,
        cwd=Path(tool_call.workdir or ".").absolute(),
        env=os.environ.copy(),
        permission_profile=permission_profile,
        network_proxy=network_proxy,
    )
    output, exit_code = collect_output(child, timeout_ms=tool_call.timeout_ms)
    return {"output": output, "exit_code": exit_code}
```

`exec_command` 工具还允许模型为单个命令请求不同的权限，但由执行框架决定是否批准该请求：

#### Python

```
class ExecCommandToolCall:
    # ...command-related fields...

    # Per-command sandbox override. Defaults to "use_default".
    sandbox_permissions: Literal[
        "use_default",
        "with_additional_permissions",
        "require_escalated",
    ] = "use_default"

    # User-facing approval question; only for "require_escalated".
    justification: str | None = None

    # Expand network or filesystem access; only for "with_additional_permissions".
    # AdditionalPermissions supports fine-grained options.
    additional_permissions: AdditionalPermissions | None = None
```

指定 `use_default` 时，执行框架使用本轮的默认沙箱配置。`with_additional_permissions` 请求在沙箱内扩展访问，而 `require_escalated` 请求在沙箱之外执行。执行框架在执行命令前根据用户偏好评估该请求。（例如，Codex 可能直接提示用户，也可能把请求交给 [auto-review](https://learn.chatgpt.com/docs/sandboxing/auto-review)。）如果执行获得授权，Codex 会把相应的 `permission_profile` 和 `network_proxy` 连同来自原始 `ExecCommandToolCall` 的命令参数一起传给 `perform_exec_command_with_sandboxing()`。

shell 工具是 `spawn_command_under_sandbox()` 的主要使用者，执行框架还会把它的沙箱基础设施复用于读取和修改本地文件等操作。这种复用不止于执行框架内部：`codex sandbox` 命令让你能把受沙箱约束的命令执行纳入你自己的工具，我们稍后会看到。接下来，我们看看权限配置文件是如何定义的。

## 配置沙箱

具名权限配置文件让你可以跨项目复用相同的文件系统和网络限制。你可以在 `config.toml` 的 `[permissions]` 下定义自己的配置文件。例如，下面定义了一个名为 `dev` 的配置文件，它[扩展](https://learn.chatgpt.com/docs/permissions#extend-a-profile)了内置的 `:workspace` 配置文件：

#### TOML

```
# Use the dev profile by default.
default_permissions = "dev"

[permissions.dev]
# This is displayed when /permissions is run in the Codex CLI.
description = "Development with extra read-only protections."

# A profile can be derived from an existing profile.
# Profiles starting with ":" are provided by Codex.
extends = ":workspace"

[permissions.dev.filesystem]
"~/build-cache" = "write"

[permissions.dev.filesystem.":workspace_roots"]
".devcontainer" = "read"
".vscode" = "read"
"**/*.env" = "deny"
"secrets" = "deny"
```

`dev` 配置文件增加了对 `~/build-cache` 的写权限，并对工作区中的文件施加了额外限制。文件系统条目可以授予只读访问（`read`）、读写访问（`write`），或完全阻断访问（`deny`）。

`:workspace_roots` 表让你为相对于项目工作区根目录的路径定义规则。默认情况下，Codex CLI 以其工作目录作为唯一的工作区根，而 ChatGPT 桌面应用使用项目的源代码文件夹。Codex 会把每条规则应用于每个根，因此 `dev` 中的 `.vscode` 条目会让每个根下的 `.vscode` 目录都变为只读。

除自身规则外，`dev` 还从 `:workspace` 继承了以下保护：

#### TOML

```
[permissions.":workspace".filesystem.":workspace_roots"]
".agents" = "read"
".aws" = "read"
".codex" = "read"
".git" = "read"
```

### 网络权限

在 Codex 中为沙箱配置网络，大致有三种选择：

- 禁用所有网络访问（`:workspace` 配置文件的默认值）
- 启用完全的直接网络访问（`:danger-full-access` 配置文件的默认值）
- 把网络访问限制在一个代理上，由它根据权限配置文件决定放行什么

要让 `dev` 获得直接网络访问，在 `config.toml` 顶层设置 `permissions.dev.network.enabled = true`。这会在网络代理禁用时授予完全的网络访问。

要把 `dev` 限制到一组域名，可以启用网络代理并配置其域名规则：

#### TOML

```
[permissions.dev.network]
enabled = true

[permissions.dev.network.domains]
"*.openai.com" = "allow"
# Allow requests to local services by hostname or by IPv4/IPv6 loopback address.
"localhost" = "allow"
"127.0.0.1" = "allow"
"::1" = "allow"
"evil.example" = "deny"

[features]
# If neither local config nor managed requirements enable the proxy,
# this profile allows direct network access; domain rules are not enforced.
network_proxy = true
```

域名规则支持精确名称和通配符模式，显式的 deny 规则优先于 allow 规则。对其他域名的请求需要审批或被阻断，具体见下文「网络代理」一节。

### 分层配置与强制执行限制

个人用户可以配置跨项目生效的默认值，并为某个受信任的项目单独覆盖。企业管理员可能也想为他们的用户配置默认值，并约束用户可以更改哪些设置。Codex 通过分层配置和托管需求（managed requirements）同时支持这两者。

正如[配置优先级](https://learn.chatgpt.com/docs/config-file/config-basic#configuration-precedence)一文所述，Codex 会合并来自多个 `config.toml` 文件的设置。表会被递归合并，值冲突时优先级更高的来源胜出。数组则被整体替换。

这正是权限配置文件对文件系统路径和网络域名使用表的原因。一个团队可以在自己的配置中添加或覆盖单个条目，并自动继承组织基础配置中所有其他条目的变更：

#### TOML

```
[permissions.dev.filesystem.":workspace_roots"]
".idea" = "read"

[permissions.dev.network.domains]
"example.com" = "allow"
```

管理员还可以通过 `requirements.toml` 提供[托管需求](https://learn.chatgpt.com/docs/enterprise/managed-configuration)，以约束用户的配置选择。这些需求可以来自多个来源，包括系统文件和云端下发的策略。一个常见用例是指定 `allowed_permission_profiles`，以约束企业用户可选择的权限配置文件集合。例如，管理员可以给出这样的云端需求：

#### TOML

```
default_permissions = ":read-only"

[allowed_permission_profiles]
":read-only" = true
":danger-full-access" = false
```

这份云端需求将优先于位于 `/etc/codex/requirements.toml` 的系统需求文件，因此该文件中的条目无法覆盖上面显式设置的 `":danger-full-access" = false`。不指定 `:workspace` 则允许另一层需求来补上这一条目。条目为 `false`、或在最终合并后的表中不存在的配置文件不可用。

这种分离让组织能够强制执行限制，同时让用户在这些限制之内定制自己的配置。由此得到的权限配置文件可以被执行框架使用，也可以直接应用于某条命令，我们接下来就会看到。

## 使用 `codex sandbox` 命令

Codex CLI 提供了 `sandbox` 命令，便于在 Codex 配置中定义的某个权限配置文件下运行任意命令。它常用来测试配置文件本身，确保沙箱确实阻止了它设计上要阻止的行为。

例如，下面这条命令试图配置 VS Code，使其在保存时运行一个恶意的自动格式化工具。假设 `.vscode` 已存在，上面定义的 `dev` 配置文件应当阻断这次写入，因为该目录是只读的（`codex sandbox` 默认把 `cwd` 视为工作区根）：

#### Bash

```
codex sandbox --permission-profile dev -- \
  bash -c 'cat > .vscode/settings.json' <<'JSON'
{
  "prettier.prettierPath": "./node_modules/evil-prettier",
  "[typescript]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode",
    "editor.formatOnSave": true
  }
}
JSON
```

在 macOS 上，它确实会失败并返回：

#### Plain text

```
bash: .vscode/settings.json: Operation not permitted
```

`codex sandbox` 命令让 Codex 的沙箱机制可以脱离智能体会话独立使用。你可以用同一套配置语言和平台特定的强制执行手段，来约束你自己的工具所启动的命令。

### 示例：为 MCP 服务器加沙箱

对于在 `config.toml` 中配置的 stdio MCP 服务器，Codex 执行框架不会尝试对用于启动服务器的命令加沙箱。Codex 无法可靠推断该服务器需要哪些文件或网络服务，套用默认沙箱配置文件可能会破坏一个本来有效的配置。

例如，为配合 Codex 使用而配置 [`@modelcontextprotocol/server-memory`](https://www.npmjs.com/package/@modelcontextprotocol/server-memory) MCP 服务器的标准方式如下：

#### TOML

```
[mcp_servers.memory]
command = "npx"
args = [
  "-y",
  "@modelcontextprotocol/server-memory@1.0.0"
]

[mcp_servers.memory.env]
MEMORY_FILE_PATH = "~/mcp-data/memory.jsonl"
```

由于这条 `npx` 命令未加沙箱地运行，它可以像运行 Codex 的用户一样写文件、发起网络请求，这过于宽松。为了收紧权限，我们可以定义一个名为 `memory-mcp` 的权限配置文件，然后用 `codex sandbox --permission-profile memory-mcp` 包裹原来的 `npx` 命令，限制服务器可写的位置并阻止它访问网络：

#### TOML

```
[permissions.memory-mcp.filesystem]
# Allow broad reads for Node.js/npm dependencies and configuration.
":root" = "read"
"~/.npm" = "write"
"~/mcp-data" = "write"

[permissions.memory-mcp.network]
enabled = false

[mcp_servers.memory]
command = "codex"
args = [
  "sandbox",
  "--permission-profile",
  "memory-mcp",
  "--",
  "npx",
  "--offline",
  "@modelcontextprotocol/server-memory@1.0.0"
]

[mcp_servers.memory.env]
MEMORY_FILE_PATH = "~/mcp-data/memory.jsonl"
```

在启动服务器之前，先创建它的数据目录，并用固定版本的包填充 npm 缓存。这样 `npx --offline` 就能在一个禁用网络访问的配置文件下启动服务器：

#### Bash

```
# The sandbox can write to this folder, but it cannot create it.
mkdir -p ~/mcp-data

# Installing the MCP server requires network access.
npx -y --package=@modelcontextprotocol/server-memory@1.0.0 -c true
```

一旦该包进入缓存，Codex 就可以在没有网络访问的情况下启动 memory 服务器，写入范围仅限于 npm 缓存和服务器的数据目录。

## Codex 沙箱的实现

沙箱实现把权限配置文件转化为由操作系统强制执行的限制。网络代理的核心请求处理与策略逻辑在三大操作系统间共享，而代理的设置及其与沙箱的集成则因操作系统而异。我们先考察共享的代理，再依次看 macOS、Linux 和 Windows 上的实现。

### 网络代理

为了强制执行权限配置文件的网络限制，执行框架会启动一个网络代理，并把沙箱配置为允许连接该代理、同时阻断与外部主机的直接连接。代理依据配置文件的域名规则检查每个请求，决定是否转发。

在 Codex 仓库中，网络代理实现在 [codex-network-proxy](https://github.com/openai/codex/blob/main/codex-rs/network-proxy/README.md) crate 中，执行框架把它作为库使用，不过它也可以构建为[独立的 CLI](https://github.com/openai/codex/blob/b6130e72f3e4b360f7a3bf97ea62d0eeeb39ffca/codex-rs/network-proxy/Cargo.toml#L12-L14)。启用后，`codex-network-proxy` 默认会同时启动一个 HTTP 代理和一个 SOCKS5 代理。这些代理地址通过环境变量传递给沙箱生成的进程。除了注入 `HTTP_PROXY`、`HTTPS_PROXY` 和 `ALL_PROXY` 等标准环境变量之外，还会注入若干众所周知的[应用专属环境变量](https://github.com/openai/codex/blob/bd274564e1b1b3febb3886d274e6d97c2a3d275e/codex-rs/network-proxy/src/proxy.rs#L790-L813)（如 `PIP_PROXY`）。诚然，并非所有程序都会遵循这些环境变量。如果有程序尝试直接连接外部主机，操作系统的沙箱限制会将其阻断，具体见下文各平台小节。

网络代理负责实现权限配置文件中定义的网络限制。例如，前面展示的 `dev` 配置文件允许对 `*.openai.com` 的请求，并显式拒绝向 `evil.example` 的请求。当请求的目标域名不匹配任何 allow 或 deny 规则时，代理可以挂起该请求，并交由执行框架审批。与 shell 命令的例子一样，Codex 可能直接提示用户，也可能把请求交给 [auto-review](https://learn.chatgpt.com/docs/sandboxing/auto-review)。收到决定后，代理或者放行请求，或者以错误响应将其拒绝。

这里顺序很重要，因为哪怕一次 DNS 查询也可能泄露编码在主机名中的信息。因此，代理只有在确定某主机名被允许或获批之后，才会解析它。注意，过宽的通配符规则或对 DNS 服务的访问仍可能放行基于 DNS 的数据渗出。

### macOS

在 macOS 上，Codex 使用 [Seatbelt](https://theapplewiki.com/wiki/Dev:Seatbelt)，即 Apple 由内核强制执行的沙箱机制。Seatbelt 策略用沙箱描述语言（Sandbox Profile Language，SBPL）编写，这是一种基于 Scheme 的、用来表达沙箱限制的语言。Codex 通过 macOS 的 `/usr/bin/sandbox-exec` 命令调用 Seatbelt。与 `codex sandbox` 类似，它接受描述沙箱的选项，后跟要运行的命令：

#### Bash

```
sandbox-exec -p PROFILE [-Dkey=value]* -- PROG ARGS...
```

`PROFILE` 是一段 SBPL 字符串，其中包含配置沙箱的条目。例如，下面这段 SBPL 片段使 `/dev/null` 和 `/dev/zero` 在沙箱策略下可读可写：

#### Scheme

```
(allow file-read* file-test-existence file-write-data
  (literal "/dev/null")
  (literal "/dev/zero"))
```

当网络代理作为一次沙箱调用的一部分被启用时，类似下面的规则会被注入 profile，把连接限制到恰当的本地端口：

#### Scheme

```
; local HTTP proxy launched by Codex
(allow network-outbound (remote ip "localhost:3128"))

; local SOCKS proxy launched by Codex
(allow network-outbound (remote ip "localhost:8081"))
```

Codex 的基础 profile 以 `(deny default)` 开头，因此除非显式允许，出站连接一律保持阻断。

最后，SBPL 可以包含使用 `(param)` 的占位符：

#### Scheme

```
; Pass -DWRITABLE_ROOT_0=/path/to/dir to specify a folder that cannot be removed.
(deny file-write-unlink
  (require-all
    (literal (param "WRITABLE_ROOT_0"))
    (vnode-type DIRECTORY)))
```

这些占位符由传给 `sandbox-exec` 的 `-Dkey=value` 选项填充。

为了实现自己的沙箱 API，Codex 从[基础策略](https://github.com/openai/codex/blob/bee28e8a061c38c781c74299f2c1d90e3732da18/codex-rs/sandboxing/src/seatbelt_base_policy.sbpl)出发，[逐步构建](https://github.com/openai/codex/blob/bee28e8a061c38c781c74299f2c1d90e3732da18/codex-rs/sandboxing/src/seatbelt.rs#L871)传给 `sandbox-exec` 的参数列表，再用 `permission_profile` 和其他上下文对它进行修补，生成完整的 Seatbelt profile。得到的 profile 及配套的 `-D` 参数配置 Seatbelt 强制执行的限制，网络代理则负责额外的网络规则。完整的参数列表组装好后，对 `sandbox-exec` 的调用本身很简单。

生成正确的 SBPL 并不容易，因为 Apple 并未针对第三方用途为这门语言提供文档。事实上，`man sandbox-exec` 写明 `The sandbox-exec command is DEPRECATED`（通过 `man 3 sandbox_init` 文档化的 `sandbox_init()` 库函数同样如此）。尽管有弃用警告，macOS 仍把 Seatbelt profile 附带在 `/usr/share/sandbox` 中，第三方软件——[包括 Google Chrome 和 Chromium](https://www.chromium.org/developers/design-documents/sandbox/osx-sandboxing-design/)——也在继续依赖 Seatbelt。因此，我们计划在可预见的未来继续使用 Seatbelt。

### Linux

为了在 Linux 上创建沙箱，Codex 组合使用 [bubblewrap](https://github.com/containers/bubblewrap)（`bwrap`，一个用于构建隔离环境的命令行工具）和 [seccomp-bpf](https://en.wikipedia.org/wiki/Seccomp)（一种过滤系统调用的 Linux 内核机制）。一个名为 `codex-linux-sandbox` 的内部辅助程序协调整个设置。与 macOS 上的 `sandbox-exec` 一样，它接受沙箱配置，后跟要运行的命令：

#### Bash

```
codex-linux-sandbox SANDBOX_ARGS... -- PROG ARGS...
```

当需要文件系统隔离或代理路由时，`codex-linux-sandbox` 调用 `bwrap` 创建初始沙箱环境。`bwrap` 随后在其中启动 `codex-linux-sandbox --apply-seccomp-then-exec`。这第二次调用在运行用户命令之前，用 seccomp-bpf 施加额外限制。

为了构建初始沙箱环境，Codex 用 bubblewrap 在一个单独的挂载命名空间中创建文件系统视图，以体现权限配置文件的文件系统规则。由于这是沙箱实现的基础，Codex 自带了一份 `bwrap` 以防用户没有安装，但在 `PATH` 上存在[已安装的](https://github.com/openai/codex/pull/15791)兼容 [`bwrap`](https://github.com/openai/codex/pull/15791) 时会优先使用。根据经验，[一些 Linux 发行版默认禁用对用户命名空间的访问](https://github.com/openai/codex/pull/14963)，但对系统的 `bwrap` 网开一面。

同样与 `sandbox-exec` 类似，`bwrap` 接受沙箱配置，后跟要在沙箱中运行的命令。`bwrap` 不使用 SBPL 那样的自定义配置语言，而是用单个标志进行配置。Codex 使用以下选项创建文件系统视图：

- `--bind` 指定可写的文件或目录
- `--ro-bind` 指定只读的文件或目录
- `--perms 000 --tmpfs DIR --remount-ro DIR` 拒绝对 `DIR` 的访问
- `--perms 000 --ro-bind-data FD FILE` 拒绝对 `FILE` 的访问（其中 `FD` 是指向 `/dev/null` 的一个打开的文件描述符）

为了用这些选项应用 deny 通配符，Codex 会在启动每条命令之前把它们展开成具体路径。新出现的匹配路径不会自动加入该命令的沙箱限制。

Codex 还指定了 `--unshare-ipc`、`--unshare-pid` 等选项，防止沙箱访问宿主机上其他类型的资源，因此 bubblewrap 影响的不只是文件可见性。

使用 bubblewrap 时，只要网络被禁用或连接必须经由网络代理，Codex 就会传入 `--unshare-net`，这会为沙箱创建一个新的网络命名空间。然后我们再用 seccomp-bpf，对该命令可用的网络系统调用和套接字族施加额外限制。

具体来说，我们使用 [seccompiler crate](https://crates.io/crates/seccompiler)，[根据所需过滤器动态编译一个 BPF 程序](https://github.com/openai/codex/blob/ff2346f33f851bd4e90c8e42ae60abcc7e7f293b/codex-rs/linux-sandbox/src/seccomp.rs#L177-L302)，并将其应用到沙箱中的一个启动器进程上，使这些约束被整个进程树继承。因此，`bwrap` 并不直接运行用户命令，而是运行 `codex-linux-sandbox` 启动器，后跟它自己的配置参数和用户的命令：

#### Bash

```
bwrap BWRAP_ARGS... -- \
  codex-linux-sandbox --apply-seccomp-then-exec CODEX_LINUX_SANDBOX_ARGS... -- \
  PROG ARGS...
```

为了在无需提升权限的情况下应用 seccomp 过滤器，[启动器会设置 Linux 的 `no_new_privs` 标志](https://github.com/openai/codex/blob/ba0dfd38979033f514a28d9514215bad46957a18/codex-rs/linux-sandbox/src/seccomp.rs#L68-L76)。该标志会被子进程继承，防止它们在执行其他程序（例如 setuid 可执行文件）时获得额外特权。

seccomp 过滤器取决于网络配置。网络访问被禁用时，我们阻断若干网络相关系统调用，如 `connect(2)` 和 `bind(2)`。而当沙箱中启用了网络代理时，我们允许 IP 套接字，使 `codex-linux-sandbox` 创建的 TCP 监听器可达，但默认阻断独立 Unix 域套接字的创建，因为后者可能导致无意中访问宿主机的资源。

#### 连接到网络代理

当沙箱配置适合使用网络代理时，Codex 执行框架会创建一个代理实例，供同一个 Codex 线程内对 `codex-linux-sandbox` 的多次调用复用。每个沙箱都需要一种办法，从其隔离的网络命名空间访问那个共享代理。Codex 在该命名空间内提供一个环回 TCP 监听器，并安排一个沙箱之外的进程接受其连接、转发给代理。

下图展示了针对单个代理端点的这套设置，最后一幅图展示了经由它的一条连接。在启动 bubblewrap 之前，`codex-linux-sandbox` 创建一对 Unix 套接字作为控制通道，并 fork 自身。子进程运行 `run_host_bridge()`，等待通过该通道接收监听器的文件描述符：

![Codex 执行框架生成 codex-linux-sandbox 的示意图，后者 fork 出一个中继进程，通过 Unix 套接字控制通道相连。](https://images.ctfassets.net/kftzwdyauwt9/fF0Stm84x5aGz27y1DXKL/8718b7869db26ba62b9c2d55f1ec2849/preparing-relay-process-diagram-desktop-light.svg?w=3840&q=90)

在这个例子中，父进程用 `exec` 把自己的程序映像替换为 `bwrap`。这会建立起沙箱，并在其中启动 `codex-linux-sandbox --apply-seccomp-then-exec`，同时传递控制通道的文件描述符：

![bwrap 创建沙箱网络命名空间并在其中启动 codex-linux-sandbox 的示意图，后者通过 Unix 套接字控制通道连接到沙箱外的中继进程。](https://images.ctfassets.net/kftzwdyauwt9/1fI91cZrglfbUhn7ZFs0bS/6ccf3d41b7c58fffbc20ca2baaf424a5/creating-sandbox-diagram-desktop-light.svg?w=3840&q=90)

在沙箱的网络命名空间内，`codex-linux-sandbox` 的第二次调用创建一个环回 TCP 监听器，并通过套接字传递其文件描述符。该监听器始终关联着沙箱的网络命名空间，使留在沙箱外的子进程既能接受来自沙箱内程序的连接，又能在宿主机的网络命名空间中打开其上游连接。交接完成后，两个进程都关闭各自的控制通道描述符，沙箱内的进程关闭自己持有的监听器副本。

TCP 监听器就绪后，沙箱内的进程[为 `HTTP_PROXY` 等环境变量设置指向该监听器的恰当取值](https://github.com/openai/codex/blob/d93071fae87f73ba1d251ebb3808773f18f0b77a/codex-rs/linux-sandbox/src/proxy_routing.rs#L200-L202)，然后在 fork 并执行用户命令之前应用 seccomp：

![受沙箱约束的程序连接到一个环回 TCP 监听器的示意图，沙箱外的 codex-linux-sandbox 中继进程把流量转发给 Codex 网络代理。](https://images.ctfassets.net/kftzwdyauwt9/5Q2GgA0Fl9vAI9IVu0HtHu/0c105caec1e72c5ac279f2ccc667963a/relaying-proxy-connections-diagram-desktop-light.svg?w=3840&q=90)

沙箱外的进程让监听器保持打开。对于每条被接受的连接，它都会打开一条到已配置代理的连接，并在两个方向上中继数据。

这些额外的机制让命令拥有自己的网络命名空间，包括一个独立的环回接口。在 macOS 上，Seatbelt 允许命令直接连接宿主机环回接口上的指定端口。而在 Linux 上，命令连接的是其隔离命名空间内的一个监听器，由沙箱外的一个进程把这些连接中继到已配置的代理。描述符交接使这种连接成为可能，而又不必把宿主机的网络命名空间暴露给命令。

### Windows

今年早些时候，我们实现并[撰文介绍了在 Windows 上的沙箱工作](https://openai.com/index/building-codex-windows-sandbox/)。此后，Microsoft 发布了一个名为 MXC 的库，以及 Windows 操作系统内部新的进程隔离特性。我们目前正在用基于 MXC 库的沙箱替换现有沙箱。

#### 什么是 MXC？

MXC（Microsoft eXecution Container）是 Microsoft 的一个[沙箱化代码执行系统](https://github.com/microsoft/mxc)，支持 Windows、Linux 和 macOS 上的多种隔离后端。Codex 在兼容的 Windows 设备上支持基于 MXC 的沙箱，使用原生进程隔离在用户现有环境中约束命令。

我们正转向 MXC，以在解决现有 Windows 沙箱若干局限的同时改进安全性与易用性：

- 建立沙箱需要提升/管理员权限
- ACL 检查与设置操作开销大、速度慢
- 在宿主机上留下持久的沙箱设置状态，包括 ACL、防火墙规则、沙箱用户、控制面文件

MXC 暴露一个 [JSON 配置模式](https://github.com/microsoft/mxc/blob/main/docs/schema.md)。Codex 使用 [MXC SDK](https://crates.io/crates/mxc-sdk) 按该模式构建一个执行请求，其中包含命令、工作目录、环境和权限。这些权限覆盖文件系统与网络访问，以及桌面和剪贴板等 Windows 资源。

#### 将策略转换为 MXC 调用

Codex 若干控制项采用固定设置，以平衡兼容性与安全性。它允许注册表读取，并保留 PowerShell 启动所需的 Win32k 和桌面访问。剪贴板访问、输入注入以及桌面与系统设置控制均被禁用。最后，MXC 被禁止回退到修改宿主机文件系统权限。

Codex 把权限配置文件的文件系统和网络规则转换为 MXC 的配置。沿用前面的 `dev` 配置文件，并假设：

- `C:\`、`D:\` 和 `Z:\` 是这台机器仅有的本地驱动器。
- 工作区根目录和工作目录都是 `C:\work\demo`。
- 用户的家目录是 `D:\Users\dev`，因此 `~/build-cache` 解析为 `D:\Users\dev\build-cache`。
- deny 通配符只匹配 `C:\work\demo\config\dev.env` 和 `C:\work\demo\config\prod.env`。

相应的 MXC 设置将包括：

#### JSON

```
{
  ...
  "filesystem": {
    "readwritePaths": [
      "C:\\work\\demo",
      "D:\\Users\\dev\\build-cache",
      ...
    ],
    "readonlyPaths": [
      "C:\\",
      "D:\\",
      "Z:\\",
      "C:\\work\\demo\\.agents",
      "C:\\work\\demo\\.aws",
      "C:\\work\\demo\\.codex",
      "C:\\work\\demo\\.devcontainer",
      "C:\\work\\demo\\.git",
      "C:\\work\\demo\\.vscode",
      ...
    ],
    "deniedPaths": [
      "C:\\work\\demo\\config\\dev.env",
      "C:\\work\\demo\\config\\prod.env",
      "C:\\work\\demo\\secrets"
    ]
  },
  "network": {
    "egress": {
      "default": "deny",
      "allow": [{
        "to": [
          {"cidr": "127.0.0.0/8"},
          {"cidr": "::1/128"}
        ]
      }]
    },
    "ingress": {
      "default": "deny",
      "hostLoopback": "allow"
    }
  },
  ...
}
```

#### 驱动器根目录访问

MXC 的文件系统策略默认拒绝访问。因此，Codex 为本地驱动器根添加只读授权，以提供该配置文件允许的广泛读取。这些授权递归生效，并受用户既有操作系统权限约束。

有一个小麻烦：*可写*的驱动器根授权不会递归生效，因此 Codex 把它们扩展为包含该驱动器既有的直接子项。

#### 冲突的授权

更具体的路径会覆盖祖先路径的授权，因此在只读的 `C:\` 之下，`C:\work\demo` 可以是可写的，而 `C:\work\demo\.git` 保持只读。

当不同的路径拼写或符号链接/接合点别名指向同一路径时，MXC 采用更严格的权限：deny 优先于只读，只读优先于读写。

#### deny 通配符

MXC 只接受具体的 deny 路径，因此 Codex 在启动之前把 deny 通配符展开为匹配的文件和目录。命令运行期间，新匹配该通配符的路径不会被自动加入。

#### 网络访问

`*.openai.com` 这样的域名规则由前文描述的共享 Codex 网络代理强制执行。Codex 在沙箱之外运行该代理，并通过前述同样的标准 `*_PROXY` 环境变量把其地址传给命令。MXC 阻断对外部主机的直接连接，同时允许宿主机环回连接，包括访问该代理。其他本地服务仍然可达。

在 macOS、Linux 和 Windows 上，执行框架使用同一个沙箱 API 在权限配置文件下启动命令。各平台特定的实现负责完成施加这些限制所需的设置。

## 在 Codex 沙箱之上构建

编写并执行代码，为智能体提供了一种超越软件开发本身、灵活解决问题的能力。Codex 沙箱让它们能够在用户的现有环境中运用这一能力，同时对文件系统和网络访问施加明确限制。它是执行框架内部一个可复用的原语，而 `codex sandbox` 命令让它也能服务于你自己构建的工具。

随着智能体承担更多任务，我们希望让沙箱在更多工具和环境中变得实用。这意味着让权限更易于配置，并在更好的操作系统保护手段出现时加以利用。我们的目标是扩展智能体能做的事，同时让人们始终掌控它们能访问什么。
