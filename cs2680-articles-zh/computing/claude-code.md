---
title: "Claude Code"
title_en: "Claude Code"
source: https://cs2680.seas.harvard.edu/computing/claude-code.html
crawled: 2026-12-01
translated: 2026-12-01
---

# Claude Code

[作业 1](../to_release.html) 使用 **Claude Code** 完成（CLI、桌面应用或 VS Code 扩展，任选其一），提交内容包含你的会话文件。之后的每一份[作业](../assignments/index.html)也会使用它，每次提交都要包含该作业工作的会话文件。本页说明如何完成设置以及需要交什么。它是[计算环境设置](index.html)下四个环境之一，另外三个是[模型 API 访问](api.html)、[HPC](cluster.html) 和 [AWS](aws.html)。

# 获取账户

**Harvard FAS 提供此服务，请勿自行购买订阅。** Claude Code 包含在 Harvard Claude 许可证中，与 Claude 聊天和桌面应用一起提供，使用 HarvardKey 登录。FAS、GSAS 和 SEAS 的申请表在 [HUIT 的 Claude 页面](https://www.huit.harvard.edu/anthropic-claude)。

**请在第一周办理，不要等到作业 1 截止前夜。** 许可证申请是一张需要人工审批的工单，不会即时通过。

开始前有两件事值得了解。**Claude 免费计划完全不包含 Claude Code**，所以免费账户无法完成作业 1。Claude Code 需要 Pro、Max、Team、Enterprise 或 Console 账户，而 Harvard 许可证就是获得这类账户的途径。如果你个人已付费订阅 Claude，只要配额够用，可以继续使用那个账户。

# 安装

三个界面，背后是同一个工具和同一个账户。选你实际会用的那个；可以切换，也可以同时运行多个。Claude Code 需要 macOS 13+、Windows 10 1809+ 或较新的 Linux，以及 4 GB 内存。

## 终端（CLI）

参考界面，本页命令均以此为准。在 macOS、Linux 或 WSL 上：

curl -fsSL https://claude.ai/install.sh | bash

在 Windows PowerShell 上：

irm https://claude.ai/install.ps1 | iex

Homebrew（`brew install --cask claude-code`）和 npm（`npm install -g @anthropic-ai/claude-code`，需要 Node 22+）也可以；原生安装器是会自动更新的那个。然后检查：

claude --version  
claude doctor

`claude doctor` 在不启动会话的情况下打印安装与设置诊断，出问题时第一个运行它，求助时第一个粘贴它。

## 桌面应用

图形界面，无需终端。从[桌面快速开始](https://code.claude.com/docs/en/desktop-quickstart)下载 macOS、Windows 或 Linux 版本。

## VS Code 扩展

打开扩展视图（Mac 上 `Cmd+Shift+X`，其他平台 `Ctrl+Shift+X`），搜索「Claude Code」并安装。它需要 VS Code 1.94 或更高版本，也可安装在 VS Code 的分支（包括 Cursor）中。参见[扩展文档](https://code.claude.com/docs/en/vs-code)。

如果走这条路，需要知道一点：下面的导出命令是 CLI 命令。扩展可以为你打开终端会话，或者你也可以同时安装 CLI 并在那里运行。两者读取的是本机上同一份会话历史。

# 登录

在终端运行 `claude`。它会打开浏览器供你登录；使用你的 Harvard 账户。如果浏览器没有打开，按 `c` 复制登录 URL 自行粘贴。如果浏览器显示一个验证码而不是跳回终端（通过 SSH、在 WSL 和容器中很常见），把验证码粘贴回提示符。成功后终端显示 `Login successful`。

用 `/status` 查看你实际以什么身份登录，它会显示登录方式和账户。`/login` 重新走一遍流程，`/logout` 退出登录。

# 每份作业要交什么

[作业 1](../to_release.html) 需要**三样产物**：你的代码、书面报告，以及你的 Claude Code 会话文件。

我们收集这些是为了了解班级如何与智能体协作（人们在哪里卡住、哪些习惯有回报、工具哪里做得不好），以便在课程进行中提供反馈并调整课程。**它们也可能用于评分**，作为你书面报告中过程性陈述的证据。

Claude Code 本就把每次会话保存在磁盘上，所以不必逐个导出对话，而是把它保存会话的目录打包。会话按工作目录存放，目录名是项目路径中所有非字母数字字符替换为连字符，因此 `/home/you/cs2680/assignment2` 变成 `-home-you-cs2680-assignment2`。在项目目录中，下面这条命令会打印正确的路径：

echo ~/.claude/projects/$(pwd | sed 's/[^a-zA-Z0-9]/-/g')

或者直接查看现有内容，用 `ls ~/.claude/projects/` 挑出你的。然后从 `projects/` 目录内部打包，这样归档中的路径更整洁：

cd ~/.claude/projects  
tar -czf ~/cs2680/assignment2/a2-sessions.tar.gz ./-home-you-cs2680-assignment2

请用你自己的项目目录和仓库路径替换示例。在 Windows PowerShell 中，`Compress-Archive -Path $env:USERPROFILE\.claude\projects\<dir> -DestinationPath $env:USERPROFILE\cs2680\assignment2\a2-sessions.zip` 完成同样的工作。把归档提交到共享私有课程仓库中对应的 `assignmentN/` 目录，例如 `assignment2/a2-sessions.tar.gz`。

**开头那个连字符会坑你。** 绝对路径对应的项目目录以 `-` 开头，`tar`、`zip`、`grep` 和 `du` 都会把它当作命令行标志的开始，所以 `tar -czf out.tar.gz -home-you-cs2680-assignment2` 会以一条不知所云的报错失败。像上面那样在名称前加 `./`，一切正常。

每个做作业的工作位置都要包含一个目录；如果你在两个仓库里工作，那就是两个目录。目录内每次会话有一个 `.jsonl` 文件，较大的会话有一个溢出 `tool-results` 文件夹，以及一个智能体为自己保存笔记的 `memory/` 文件夹。三者全部保留。转录记录引用工具结果，而记忆笔记是归档中最有意思的材料之一。预计每份作业几十 MB，压缩后约为三分之一。

**会话历史默认在 30 天后过期。** Claude Code 在启动时删除超过 `cleanupPeriodDays` 的会话数据，而[期末项目](../project.html)持续五周以上，所以你开始那周的会话到提交那周可能已经没了。要么边做边导出，要么现在就通过把 `{ "cleanupPeriodDays": 180 }` 写入 `~/.claude/settings.json` 提高保留期。

## 让机密与隐私信息远离会话

你要把这些会话交给我们，所以请把 Claude Code 会话当作将要发布给一位读者的东西。并注意归档里实际包含什么：不只是你输入的内容，还有智能体读取的每个文件、运行的每条命令，以及这些命令打印的一切。如果 Claude 打开过你的 `.env`，该文件的内容就在转录里。这比你随手能扫一遍的对话面要大得多，所以下面的扫描很重要。

开始工作前，以及提交前：

- **没有凭据。** 不要把密码、API 密钥、令牌、SSH 密钥、HPC 凭据或连接字符串粘贴到聊天中。把它们放在环境变量或已加入 `.gitignore` 的 `.env` 文件中，让你的代码去读取——这本来就是应该做的，也是作业 2 会考察的习惯。
- **没有个人信息。** 不要有你自己的（HUID、住址、健康或财务细节），尤其不要有别人的。如果作业 1 的某个示例任务显然会涉及你的真实数据，请改用合成或脱敏记录。
- **没有不属于你的机密内容。** 实验室未发表的工作、其他课程的解答、受保密协议约束的数据集。

**归档前扫描。** 在 `~/.claude/projects` 中，针对你自己的项目目录，同样注意 `./`：

grep -rlE 'sk-[A-Za-z0-9\_-]{20,}|ghp\_[A-Za-z0-9]{36}|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]\*PRIVATE KEY' ./-home-you-cs2680-a2

它能捕获常见形态（OpenAI 和 Anthropic 风格的密钥、GitHub 令牌、AWS 访问密钥、PEM 私钥）并打印包含它们的文件。这是烟雾测试而非保证：它对数据库密码或实验室的内部主机名一无所知。没有输出只意味着明显的泄漏不存在，不意味着你可以跳过思考。`memory/` 文件夹短到可以认真通读，请读一遍。

# 相关

- [计算环境设置](index.html)。模型 API、HPC 和 AWS，以及哪份作业需要哪个。
- [HPC](cluster.html)。如何把智能体放在交互式作业里运行，而不是在会杀掉它的登录节点上。
- [作业](../assignments/index.html)。本页所适用的五份说明。
- [AI 使用政策](../policy.html#ai-policy)。披露、归属以及本提交要求。
- [Claude Code 设置文档](https://code.claude.com/docs/en/setup)和[安装故障排查](https://code.claude.com/docs/en/troubleshoot-install)。持续更新的权威版本。
- [跟踪用量与成本](https://code.claude.com/docs/en/costs)。如果你想观察自己会话的花费。
