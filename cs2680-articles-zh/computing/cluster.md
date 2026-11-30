---
title: "课程集群"
title_en: "The course cluster"
source: https://cs2680.seas.harvard.edu/computing/cluster.html
crawled: 2026-12-01
translated: 2026-12-01
---

# 课程集群

Harvard FAS ATG 为本课程运行一个 [Slurm](https://slurm.schedmd.com/) 集群，作业 4 和作业 5 使用的 GPU 节点就在其中。在 Canvas 上选课的学生已有账户。有两种进入方式：

- **[Open OnDemand 门户](https://ood.huit.harvard.edu)**，随处可用。其 *Clusters* 菜单会在浏览器标签页中打开登录节点上的终端，文件浏览器可移动单个文件。ATG 的 [OnDemand 文档](https://harvard-atg.github.io/huit-ondemand-user-docs)介绍了该门户。
- **SSH**，仅限从哈佛网络或[哈佛大学 VPN](https://www.huit.harvard.edu/vpn) 连接，因为登录主机的地址仅对哈佛内网可见。SSH 还承载 `rsync`、VS Code 和端口隧道。

如果门户不让你进入，请给课程工作人员发邮件。**作业 4：** 完成[首次设置](#first-time)，按[部署模型](#serving)所述在 [GPU 节点](#gpu)上启动会话，并通过[隧道](#tunnel)访问服务器；如果你的智能体跑在 [CloudLab 或 AWS](#cloudlab-aws) 上，则通过你的笔记本访问。

---

# 集群如何工作

集群上的终端首先落在**登录节点**，整个课程共享它。你实际计算的硬件是**计算节点**，由 Slurm 决定谁使用。你向 Slurm 申请一个**作业**（例如 4 核、16 GB、2 小时）；硬件空闲时，它会在计算节点上启动作业，作业在时间用尽或你退出时结束。`hostname` 告诉你当前提示符属于哪台机器。

你的主目录是**共享的**：登录节点和每个计算节点看到相同的文件，因此你安装一次的东西（如 `claude`）在每个作业里都在。

**不要在登录节点上运行智能体或模型。** 那里的每个进程在消耗 15 分钟 CPU 时间后被杀死，并显示 `CPU time limit exceeded`。登录节点用于编辑文件、安装工具、搬运数据和启动作业。

---

# 首次设置

1. **在登录节点打开终端：** 在 OnDemand 门户中，*Clusters* 菜单下的 shell。运行 `whoami` 并记下你的集群用户名。
2. **注册 SSH 密钥**，以便从笔记本终端（macOS 的 Terminal、Windows 的 PowerShell）连接。在笔记本上，如果没有密钥就创建一个，并打印其公钥部分：

   ssh-keygen -t ed25519 -f ~/.ssh/id\_ed25519 # 文件已存在则跳过；口令可选
   cat ~/.ssh/id\_ed25519.pub

   复制它打印的那一行。（不带 `.pub` 的文件是你的私钥，永不离开你的笔记本。）在 OnDemand 终端中，把该行加入 `~/.ssh/authorized_keys`，用你自己的行替换示例：

   mkdir -p ~/.ssh && chmod 700 ~/.ssh
   echo 'ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAA... you@laptop' >> ~/.ssh/authorized\_keys
   chmod 600 ~/.ssh/authorized\_keys

   在浏览器终端中，用 `Ctrl+Shift+V` 粘贴（Mac 上 `Cmd+V`），并保持密钥在一行内。
3. **添加 SSH 配置。** 在笔记本上，把以下内容加入 `~/.ssh/config`（Windows 为 `C:\Users\you\.ssh\config`），替换为你的用户名：

   Host cs2680
   Hostname academ-acade-iL73aitWT6xF-c83014867702e61e.elb.us-east-1.amazonaws.com
   User YOUR\_USERNAME
   IdentityFile ~/.ssh/id\_ed25519
   IdentitiesOnly yes
   ServerAliveInterval 30

   然后，从哈佛网络或 VPN 运行 `ssh cs2680`。首次连接时对主机密钥问题回答 `yes`。登录节点上出现提示符说明密钥生效；否则见[故障排查](#troubleshooting)。
4. **安装 Claude Code**，如果你要在集群上运行它：

   curl -fsSL https://claude.ai/install.sh | bash
   echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc && source ~/.bashrc
   claude # 登录，然后 /exit

   通过 SSH 或在浏览器终端中，登录会给你一个验证码粘贴回去；[Claude Code 页面](claude-code.html#login)有完整流程。当你要[归档会话文件](claude-code.html#export)时，把集群上的 `~/.claude/projects/` 一并包含。

---

# 交互式作业

在登录节点的终端中：

srun -p general -c 4 --mem=16G -t 2:00:00 --pty bash

提示符回来后，你就在计算节点上：在那里工作（例如运行 `claude`），完成后 `exit`。Slurm 在节点空闲 10 分钟后将其下电，因此作业可能等待约 4 分钟等节点启动；期间 `squeue -u $USER` 显示其状态为 `CF`。如果连接断开，作业随之结束；重新启动一个，`claude --continue` 会接着之前的对话。要在离开时保持任务运行，请使用[能挺过断线的会话](#tmux)。

| 标志 | 含义 |
| --- | --- |
| `-p general` | 分区，即节点池：`general` 用于 CPU 工作，或使用 [GPU 分区](#gpu)。 |
| `-c 4` | CPU 核数。对智能体来说 4 核足够；在 GPU 节点上申请 8 核。 |
| `--mem=16G` | Slurm 为作业预留的内存。此处 Slurm 并不强制，因此请保持在其之下：超出后节点耗尽内存时，可能杀死你的或邻居的进程。 |
| `-t 2:00:00` | 时间限制，`HH:MM:SS`，或用 `D-HH:MM:SS` 表示一天以上。到达后作业结束。始终要设置。 |
| `--gres=gpu:<type>:1` | 一块 GPU，在 GPU 分区上。每个分区的类型见[下表](#gpu)。 |
| `--pty bash` | 在作业中获得一个 shell。 |

---

# GPU（作业 4、作业 5 及期末项目）

学生可以使用以下分区。每个 GPU 节点有一块 GPU。

| 分区 | GPU | 节点 | 最长作业 | 申请命令 |
| --- | --- | --- | --- | --- |
| `gpu-g7-reserved` | RTX PRO 4500 Blackwell，32 GB | 8 核，约 30 GB | 14 天 | `srun -p gpu-g7-reserved --gres=gpu:rtxpro4500:1 -c 8 --mem=28G -t 4:00:00 --pty bash` |
| `general` | 无 | 48 核，约 90 GB | 3 天 | `srun -p general -c 4 --mem=16G -t 2:00:00 --pty bash` |

申请命令列中申请的是几个小时。作业最多可申请该分区的最长时限，例如在 `gpu-g7-reserved` 上使用 `-t 14-00:00:00`（14 天）。

[作业 4](../assignments/index.html#assignment-4) 使用 RTX PRO 4500。集群上的其他 GPU 分区用于课程工作前需助教批准。

在 GPU 作业中，`echo $CUDA_VISIBLE_DEVICES` 应打印设备编号。如果什么都没打印，说明作业没有 GPU：你漏了 `--gres`。（`nvidia-smi` 无论如何都会列出显卡，因此它不能告诉你这一点。）

## 在 GPU 节点上部署模型服务

模型服务器启动需要几分钟，并一直运行到你停止它，因此请把它放在[能挺过断线的会话](#tmux)中后台运行，输出写入日志文件。从登录节点：

sbatch -p gpu-g7-reserved --gres=gpu:rtxpro4500:1 -c 8 --mem=28G -t 4:00:00 -J work -o /dev/null --wrap 'screen -dmS work; while screen -ls work | grep -q "\.work"; do sleep 30; done'
squeue -u $USER --name=work # 等待状态 R，记下 JOBID 和 NODELIST
srun --jobid=<JOBID> --overlap --pty screen -r work

然后，在 GPU 节点上的 screen 会话中，带 API 密钥启动服务器（作业会给出具体命令），例如：

(umask 077; [ -f ~/serve.key ] || openssl rand -hex 16 > ~/serve.key) # 为服务器生成一次密码
python -m sglang.launch\_server ... --host 0.0.0.0 --port 30000 --api-key $(cat ~/serve.key) > server.log 2>&1 &
tail -f server.log # Ctrl-c 停止查看；服务器继续运行

- **始终设置 API 密钥。** `--host 0.0.0.0` 让集群上所有人都能访问你的服务器，密钥把他们挡在你的 GPU 之外。
- **把模型权重放在主目录之外。** 使用作业提供的副本，或将权重放在 `/scratch/$USER`（`export HF_HOME=/scratch/$USER/hf`），加载前再复制到节点本地磁盘（`/local_scratch/$USER`），这比从 `/scratch` 加载快得多。
- **使用作业提供的环境。** 否则，在主目录的 virtualenv 中安装引擎，每个节点都能看到它。

## 从另一台机器访问服务器

计算节点无法从集群外直接访问，因此你通过登录节点用 **SSH 隧道**转发本地端口。在需要访问服务器的机器上（必须位于哈佛网络或 VPN，并已配置 [`cs2680`](#ssh-config)；CloudLab 或 AWS 机器见[下文](#cloudlab-aws)），用 `squeue` 得到的节点名运行以下命令并保持终端打开：

ssh -N -L 30000:<node-name>:30000 cs2680

在第二个终端中，`curl -s -H "Authorization: Bearer $(ssh cs2680 cat serve.key)" localhost:30000/v1/models` 应列出模型。作业结束时隧道失效，因此每个作业都要重新开一个。

## 从 CloudLab 或 AWS 访问集群

登录节点只响应哈佛网络和[哈佛大学 VPN](https://www.huit.harvard.edu/vpn)，所以 CloudLab 或 AWS 机器无法自行运行 `ssh cs2680` 或打开上述隧道。如果你的智能体跑在这类机器上（作业 4 中可能如此），它可以通过两种方式之一访问你的服务器：

1. **该机器加入 VPN。** 在其上安装 HUIT VPN 页面指定的客户端（Cisco AnyConnect），并按 HUIT 的说明连接。然后在上面创建 SSH 密钥，按[密钥步骤](#ssh-key)注册，并添加 [`cs2680` 配置](#ssh-config)。此后本页和作业页上的命令按原样即可使用。然而，如果 VPN 客户端把该机器的所有流量都送经哈佛，你到该机器自己的 SSH 连接可能在 VPN 连接后中断；第二种方式避免了这一点。
2. **由 VPN 上的机器保持隧道**，通常是你的笔记本。笔记本经登录节点把端口转发到 GPU 节点（如上），再由笔记本发起的第二条 SSH 连接把该端口带到 CloudLab 或 AWS 机器。那台机器上无需安装任何东西，但每次模型调用都要经过笔记本，因此整个运行期间笔记本必须保持唤醒并连接 VPN。

第二种方式分三步。第一步，在 CloudLab 或 AWS 机器上，让其 SSH 服务器把转发的端口绑定到 Docker 网桥地址。默认情况下它把客户端转发的每个端口绑定到 `127.0.0.1`，容器无法访问：

echo 'GatewayPorts clientspecified' | sudo tee /etc/ssh/sshd\_config.d/cs2680-tunnel.conf
sudo systemctl reload ssh || sudo systemctl reload sshd
sudo sshd -T | grep -i gatewayports # 应输出：gatewayports clientspecified
docker network inspect bridge -f '{{(index .IPAM.Config 0).Gateway}}' # 网桥地址，通常为 172.17.0.1；下文用你的地址替换

`clientspecified` 只把转发端口绑定到客户端指定的地址。（`yes` 会绑定到所有地址，这会把服务器端口暴露到公网。）

第二步，在笔记本上，用 `squeue` 的节点名和 SSH 配置中 CloudLab 或 AWS 机器的名称替换 `agentbox`，每行各开一个终端并保持打开：

ssh -N -o ExitOnForwardFailure=yes -L 30000:<node-name>:30000 cs2680
ssh -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -R 172.17.0.1:30000:127.0.0.1:30000 agentbox

第一行即上面的隧道。第二行让机器 Docker 网桥地址上的 30000 端口指向笔记本的 30000 端口，从而指向你的服务器。服务器的作业结束时，重新打开第一条到下一个作业节点的隧道；第二条可以保持。

第三步，在 CloudLab 或 AWS 机器上，你的服务器现在位于 `http://172.17.0.1:30000`，即作业 4 页面让运行框架指向的地址，因此跳过该页自己的 `ssh -L` 行。那台机器也无法用 `ssh cs2680` 读取你的服务器密钥，所以从笔记本把密钥复制过去（`scp -3` 通过笔记本在两台远程机器之间复制），并用该文件代替作业页中的 `ssh cs2680 cat a4/serve.key`：

scp -3 cs2680:a4/serve.key agentbox:a4-serve.key # 在笔记本上
export CS2680\_API\_KEY=$(cat ~/a4-serve.key) # 在 CloudLab 或 AWS 机器上
curl -s -H "Authorization: Bearer $CS2680\_API\_KEY" 172.17.0.1:30000/v1/models # 应列出模型

两台机器之间的其他所有复制也同理。初始代码的 `README.md` 会把提交中的 `engine/` 文件复制到集群上的 `~/a4/engine`，并在打包提交前复制回来；这些复制也要在笔记本上运行，把 `<repo>` 替换为 CloudLab 或 AWS 机器上课程仓库的路径：

scp -3 agentbox:<repo>/assignment4/starter\_code/engine/engine.json agentbox:<repo>/assignment4/starter\_code/engine/launch.sh cs2680:a4/engine/ # 到集群
scp -3 -r 'cs2680:a4/engine/\*' agentbox:<repo>/assignment4/starter\_code/engine/ # 回仓库

---

# 断线时保持会话存活

`srun --pty` 打开的 shell 在连接断开时随作业结束。要保持工作运行，启动一个持有 `screen` 会话的作业并附着上去。（计算节点有 `screen` 但没有 `tmux`。）从登录节点：

sbatch -p general -c 4 --mem=16G -t 4:00:00 -J work -o /dev/null --wrap 'screen -dmS work; while screen -ls work | grep -q "\.work"; do sleep 30; done'
squeue -u $USER --name=work # 等待状态 R，记下 JOBID
srun --jobid=<JOBID> --overlap --pty screen -r work

GPU 场景下，第一行使用 [GPU 表](#gpu)中的分区和 `--gres`。在会话中：

- `Ctrl-a d` 分离。你启动的一切继续运行，上面的第三行可从任意登录 shell 重新附着。
- `Ctrl-a c` 在会话中打开另一个窗口，例如查看日志；`Ctrl-a n` 在窗口间切换。
- 在最后一个窗口 `exit` 结束会话，作业随之结束。无论运行什么，作业也会在时间限制到达时结束。

---

# 可选：直接 SSH 到计算节点

要从笔记本直接落入 CPU 作业，例如在那里而非登录节点上运行 VS Code Remote-SSH，请在 `~/.ssh/config` 的 `cs2680` 条目下方加入：

Host cs2680-cpu
Hostname academ-acade-iL73aitWT6xF-c83014867702e61e.elb.us-east-1.amazonaws.com
User YOUR\_USERNAME
IdentityFile ~/.ssh/id\_ed25519
IdentitiesOnly yes
HostKeyAlias cs2680-cpu
ProxyCommand ssh -q cs2680 exec /shared/courseSharedFolders/176914outer/176914/cpu-tunnel.sh cpu

此后 `ssh cs2680-cpu` 会在 `general` 上启动一个作业（4 核、16 GB、4 小时）并连上去。对 VS Code，在其设置中设 `"remote.SSH.connectTimeout": 600`，因为节点启动可能需要几分钟。每次连接都是一个新作业，所以请用 `squeue -u $USER` 检查，并用 `scancel` 取消不再使用的作业。

---

# 无人值守运行

对不需要盯着的工作，写一个批处理脚本，例如 `run.sh`：

#!/bin/bash
#SBATCH -p general
#SBATCH -c 4
#SBATCH --mem=16G
#SBATCH -t 2:00:00
#SBATCH -J analysis
#SBATCH -o logs/%x-%j.out
source ~/venv/bin/activate
python3 analyze.py --in /scratch/$USER/data --out /scratch/$USER/results

然后在同一目录中 `mkdir -p logs` 并 `sbatch run.sh`。`sbatch` 打印作业 ID 后返回；输出写入 `logs/analysis-<jobid>.out`。Slurm 不会创建 `logs/`，日志无法打开的作业会立即失败。任何需要 Docker 的东西（如作业 3 和作业 4 的运行框架）都无法在集群上运行。

---

# 文件与存储

| 位置 | 放什么 |
| --- | --- |
| `~`（你的主目录） | 代码、配置与安装的工具。每个节点可见。 |
| `/scratch/$USER` | 大文件：模型权重、数据集、结果。你的私有空间，每个节点可见。 |
| `~/176914` | 课程文件夹，含课程提供的内容。只读。 |
| 计算节点上的 `/local_scratch/$USER` | 运行中作业的快速空间，位于节点自身 NVMe 磁盘（约 400 GB）。2026 年 10 月 29 日集群调整后启动的节点才有。仅当 `ls -ld /local_scratch/$USER` 显示你为所有者时使用。然后运行 `chmod 700 /local_scratch/$USER`，只让你自己可读。如果文件夹缺失或属于他人，改用 `/var/tmp` 并告知课程工作人员。其中的文件不会在作业结束时删除。它们保留到节点关机，占用同一节点上其他人作业也在使用的磁盘空间，因此请在结束作业前删除。 |
| 计算节点上的 `/tmp` 与 `/var/tmp` | 运行中作业的临时空间，位于节点的小根盘（约 66 GB 可用），由该节点上所有作业共享。节点有 `/local_scratch/$USER` 时，大文件放那里。其中的文件不会在作业结束时删除。它们保留到节点关机，占用下一位使用者的磁盘空间，因此请在结束作业前删除。 |

用 git 搬运代码。从笔记本用 `rsync` 搬运其他文件（先创建目标目录），Windows 无 `rsync` 则用 `scp`：

ssh cs2680 mkdir -p /scratch/YOUR\_USERNAME/data
rsync -av ./data/ cs2680:/scratch/YOUR\_USERNAME/data/ # 上传
rsync -av cs2680:/scratch/YOUR\_USERNAME/results/ ./results/ # 下载

---

# 共享集群

全班共享这些节点，课程为每个 GPU 小时付费，且没有每名学生配额。我们可能取消占用远超其份额的作业，尤其是在截止日期前。

- 按需申请，并用 `-t` 给每个作业设定时间限制。
- 停止工作时结束作业（`exit` 或 `scancel <jobid>`）。空闲作业仍占用节点。先删除你在 `/local_scratch/$USER` 和 `/var/tmp` 中的文件。作业 4 请运行 `bash $A4/bin/cleanup.sh`。
- 登录节点留给轻量工作。

---

# 命令参考

| 命令 | 作用 |
| --- | --- |
| `squeue -u $USER` | 你的作业：id、状态（`PD` 等待、`CF` 节点启动中、`R` 运行中）、已用时间、节点及等待原因。 |
| `sinfo -p <partition>` | 分区的节点：`idle` 空闲、`idle~` 已下电、`alloc` 或 `mix` 使用中、`#` 启动中、`down` 或 `drain` 不可用。 |
| `scancel <jobid>` | 结束一个作业。 |
| `sacct -j <jobid> --format=JobID,State,Elapsed,ExitCode` | 已完成作业的情况；`TIMEOUT` 表示到达时间限制。 |
| `hostname` | 你在登录节点还是计算节点。 |

---

# 故障排查

| 症状 | 原因与修复 |
| --- | --- |
| `ssh cs2680` 挂起或超时。 | 你不在哈佛网络。连接哈佛大学 VPN，或使用 OnDemand 门户。从 CloudLab 或 AWS 机器连接见[从 CloudLab 或 AWS 访问集群](#cloudlab-aws)。 |
| `Permission denied (publickey)`，或 SSH 要求输入密码。 | 集群没有你的公钥，或公钥被拆成了多行。在 OnDemand 终端中对比 `cat ~/.ssh/authorized_keys` 与笔记本的 `~/.ssh/id_ed25519.pub`，重做[密钥步骤](#ssh-key)，包括两条 `chmod`。 |
| 作业等待数分钟，或永不开始。 | 几分钟（状态 `CF`）是节点在启动。更久时 `squeue -u $USER` 会给出原因：通常是你申请了超过节点拥有的资源。对照[分区表](#gpu)检查你的标志。 |
| `Invalid partition` 或 `not permitted to use this partition`。 | 拼写错误，或学生不能使用的分区。使用[分区表](#gpu)中的分区。 |
| `CPU time limit exceeded`，或程序在登录节点被杀。 | 登录节点的 15 分钟 CPU 限制。请放到作业中运行。 |
| 作业中的程序无消息被杀。 | `sacct -j <jobid>`：`TIMEOUT` 是时间限制。否则节点很可能内存耗尽；申请更多 `--mem` 并减少使用。 |
| `claude: command not found`。 | `~/.bashrc` 缺少[首次设置](#first-time)中的 `export PATH` 行。 |
| VS Code Remote-SSH 反复断开。 | 它运行在登录节点并撞上 CPU 限制。改连 [`cs2680-cpu`](#compute-ssh)。 |
| `ssh cs2680-cpu` 挂起。 | 确认 `ssh cs2680` 可用，然后运行 `ssh cs2680 /shared/courseSharedFolders/176914outer/176914/cpu-tunnel.sh cpu` 查看 `ProxyCommand` 隐藏的错误。节点启动时几分钟属正常。 |
| 下载模型时磁盘满。 | 主目录满了，通常是 `~/.cache/huggingface`。把权重放到 `/scratch/$USER`。 |
| 其他问题。 | 带着命令、作业 id 和错误信息到答疑时间或课程论坛。 |

---
