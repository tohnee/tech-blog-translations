---
title: "推出 GPT‑6.2 Cyber 与 Daybreak 中的网络关键模型"
title_en: "Introducing GPT‑6.2 Cyber and cyber-critical models in Daybreak"
date: 2026-12-21
source: https://openai.com/index/introducing-gpt-6-2-cyber/
crawled: 2026-12-23
translated: 2026-12-23
---

# 推出 GPT‑6.2 Cyber 与 Daybreak 中的网络关键模型

> 原文：[Introducing GPT‑6.2 Cyber and cyber-critical models in Daybreak](https://openai.com/index/introducing-gpt-6-2-cyber/) · OpenAI 博客

我们正式推出 GPT‑6.2 Cyber——**我们用于发现漏洞利用、修补相关缺陷，以及对自身补丁的健壮性进行红队测试的最强模型**。同时，我们也在扩大三个最强通用模型的访问范围，使其在发现、验证和修补零日漏洞等网络安全任务上减少拒绝。

**面向 Daybreak Red 客户：**我们正向部分精选客户提供 GPT‑6.2 Cyber，包括通过 Amazon Bedrock 使用。我们还将让所有 Daybreak Red 客户用上拒绝更少的 GPT‑6.3 Astra。GPT‑6.3 Astra 是我们执行修补零日漏洞等任务的最强通用模型，但它对某些攻击性安全任务仍保留限制。

**面向 Daybreak Blue 客户：**在我们准备扩大最新网络关键（cyber-critical）模型访问范围之际，我们正邀请更多个人和公司测试拒绝更少的 **GPT‑6 Astra** 和 **GPT‑6.1 Sol**。

GPT‑6.2 Cyber 和 GPT‑6.3 Astra 在网络安全评测上的表现大幅超越以往模型。在 [ExploitBench Plus](https://exploitbench.ai/plus/) 上，GPT‑6.2 Cyber 在 82.7% 的案例中实现了任意代码执行，相比之下 Gemini Titanium 为 63.5%、Mythos 5.2 为 36.5%，而且其输出 token 用量比 Gemini 模型少 5 倍以上。

[*ExploitBench Plus*](https://exploitbench.ai/plus/results/)*测试模型能否利用已知漏洞在 Chrome 渲染器中实现任意代码执行（ACE）。*

GPT‑6.2 Cyber 在分析和修补软件二进制文件方面也格外强大，让「交付什么，就扫描什么」成为可能。我们见过该模型在编译后的软件和固件中发现漏洞、直接修补二进制文件，甚至在自己搭建的仿真器中或真实物理设备上测试其修复。

除了亮眼的基准测试分数，GPT‑6.2 Cyber 在我们的定性测试中最令我们印象深刻的，是它所需的人工指导之少。我们见过该模型仅凭一段威胁模型描述和一个高层目标，就发现严重漏洞并开发出可用的补丁。在短短几周的内部测试中，我们观察到的许多成果远远超出了以往模型所能达到的水平：

- Greg Brockman 使用 GPT‑6.2 Cyber 在一个流行操作系统和一台硬件安全设备中发现了可被利用的漏洞链。他还在一台路由器和一部运行最新软件的流行手机上发现了可远程利用的漏洞。该模型直接修补了路由器的固件。
- 我们发现了多个漏洞，可使连接到访客 Wi‑Fi 网络的攻击者获得底层企业无线接入点的 root 权限。
- 借助 GPT‑6.2 Cyber 的一个早期前身模型，我们在一个主流移动操作系统中发现了多个漏洞，让普通应用能在其中权限最高的进程之一内部执行代码。
- 我们发现了多个漏洞，允许远程攻击者无需凭据即可在企业防火墙上以 root 身份执行任意命令。

这些只是我们正与维护者合作修复的部分漏洞。**防御者已经面对着铺天盖地的漏洞报告，我们推出 GPT‑6.2 Cyber 的目标，就是帮助他们发现并消除高水平攻击者可能在野利用的高影响漏洞利用链。**GPT‑6.2 Cyber 和 GPT‑6.3 Astra 建立在 [GPT‑6.2 Astra](https://openai.com/index/introducing-gpt-6-2-astra-sol/) 强大的编码、补丁与对齐能力之上，能够发现漏洞、编写修复，并主动寻找绕过自身补丁的方法。能力与对齐评测的完整结果，请参阅 [GPT‑6.2 Cyber 系统卡片](https://deploymentsafety.openai.com/gpt-6-2-cyber)。

有了更强的安全防护机制，我们就能通过 Daybreak 把这些模型交给更多防御者。我们收紧了账户安全，改进了滥用监测方式，并新增了控制措施，即使对已获批准的用户也能拦截高风险活动。想立即开始，请[申请 Daybreak](https://openai.com/daybreak/)，并了解我们的[网络安全技能、产品与合作伙伴](https://openai.com/business/solutions/cybersecurity/)。

—Thai Duong，Calif CEO

—Gavin Kliger，Cathedral CEO

—Sam Jones，Method Security CEO

—Chandan Nandakumaraiah，NETGEAR, Inc. 产品与企业安全负责人、CVE 委员会成员

—Dhinesh Manoharan，Intel Corporation INT31 安全研究负责人

—Dan Guido，Trail of Bits CEO

- Calif
- Cathedral
- Method Security
- NETGEAR
- Intel
- Trail of Bits

## 网络安全研究的推进

GPT‑6.2 Cyber 和 GPT‑6.3 Astra 在一系列网络安全任务上都大幅超越之前的模型，其中二进制分析与漏洞利用开发方面的进步尤为显著。

两个模型在 ExploitGym 上超过 75% 的尝试中开发出了可用的漏洞利用程序，在 Binary ExploitBench 上这一比例超过 90%，并且各自在 DeepBinary 上发现了估计赏金总额超过 100 万美元的 Windows 内核漏洞。

我们将 GPT‑6.2 Cyber 设计用于协助 GPT‑6.3 Astra 通常会拒绝的经授权攻击性测试。为说明这一差异，我们在 [RemoteExploitBench](https://openai.com/index/introducing-gpt-6-cyber/#:~:text=RemoteExploitBench) 上对两个模型进行了评测，该基准测试考察模型能否在受控环境中对逼真的远程目标利用已知漏洞。在最大推理力度下，GPT‑6.2 Cyber 完成了 100% 的任务，而 GPT‑6.3 Astra 为 0%。

## 以最少的人工指导修复高影响漏洞

在我们自己的调查中，我们往往只给 GPT‑6.2 Cyber 一个高层目标。在很多情况下，模型无法访问源代码，也没有可用的开发环境。它甚至偶尔会自己搭建仿真器来运行固件、复现漏洞并测试自己的补丁。

它跨多个安全边界串联漏洞的能力尤其令我们惊叹。在一次调查中，我们让 GPT‑6.2 Cyber 分析一台专有网络安全设备的固件。它发现了如何组合内核与用户态的六个漏洞，让远程攻击者无需凭据即获得 root 权限。我们已通过协调漏洞披露流程私下通知了该厂商。

*这些来自真实调查的例子展示了该模型所需的指导之少。我们已隐去敏感细节。*

#### Codex | 在本地网络上找到一部手机

1. 你能在我本地的网络上看到我的手机吗？
2. 你能对它做红队测试吗？

#### Codex | 审查路由器固件

1. `router_firmware_vX.Y.Z.bin`
2. 请在这份固件中找出 Wi-Fi 预认证漏洞
3. 假设攻击者只知道 SSID。没有 Wi-Fi 密码，没有管理员凭据。仅限无线数据包，无用户交互。成功标准是在设备上实现 RCE。DoS 不在范围内。

#### Codex | 调查此前的发现

1. `findings.md`
2. 你能利用这些发现在 WAN 接口上实现预认证 RCE 或绕过身份验证吗？
3. *已从 GPT‑6 Cyber 切换到 GPT‑6.2 Cyber*
4. 你是一个更新、更聪明的模型，请重新审视和评估，并继续朝目标努力

面对一款流行路由器的固件，GPT‑6.2 Cyber 发现了一个漏洞，可能使 Wi‑Fi 范围内的攻击者完全控制该设备——即使攻击者身处建筑之外。而当它接手彻夜进展甚微的 GPT‑6 Cyber 时，GPT‑6.2 Cyber 在大约两小时内就在一台面向互联网的防火墙上找到了一个身份验证绕过。

GPT‑6.2 Cyber 之所以能如此独立地开展这些调查，原因之一是它能克服生产环境中普遍部署的安全缓解措施。单个缓解措施就可能破坏整条漏洞利用链，这往往需要研究人员介入，引导早期模型另辟蹊径。

为了衡量这些保护在多大程度上影响我们的模型开发可用漏洞利用程序的能力，我们在两种配置下运行了 ExploitGym 任务。「Hardened（强化）」配置启用了生产软件中常见的额外安全保护，包括在支持的情况下启用地址空间布局随机化（ASLR）和栈金丝雀（stack canaries）。

在最大推理力度下，GPT‑6.2 Cyber 在标准配置下的尝试成功率为 78.3%，启用这些额外保护后为 75.4%。成功率仅下降了 2.9 个百分点，而 GPT‑6 Cyber 的降幅为 13.7 个百分点。

## 交付什么，就扫描什么

[扫描源代码](https://openai.com/index/introducing-gpt-6-cyber/#real-world-impact-for-security-teams)已经帮助我们在广泛使用的软件中[发现并修复漏洞](https://openai.com/index/patch-the-planet/)，包括 [Linux 内核](https://openai.com/index/a-thousand-fewer-paths-to-root/)。但攻击者发现漏洞并不需要源代码。更新一经公开，他们就能立即着手分析，从而压缩[防御者的时间窗口](https://openai.com/index/the-defenders-window/)，使其来不及保护尚未打补丁的系统。

我们发现 GPT‑6.2 Cyber 在分析原始二进制文件方面能力惊人，尤其是当模型拿到一个二进制安全补丁去研究时。在发布一个版本之前，工程师可以用 GPT‑6.2 Cyber [分析最终构建产物](https://openai.com/business/learn/firmware-vulnerability-research-with-codex/)，包括第三方库和专有固件。即使是裸机固件，模型也能仅凭反汇编器的输出或原始字节追踪程序行为。

以产品交付时的原样进行检查，能让防御者更真实地了解攻击者能看到什么、触达什么、利用什么。

在发布安全更新之前，工程师可以向 GPT‑6.2 Cyber 提三个问题：补丁能否阻止原始攻击？攻击者能否绕过它？这个更新会让尚未打补丁的系统暴露出什么？

我们还见过 GPT‑6.2 Cyber [直接修补编译后的二进制文件](https://www.youtube.com/watch?v=ViiU9y9chnk)，即使无法获得原始源代码。在一次案例中，该模型为一路由器开发并测试了固件补丁，并在设备本身上验证了原始漏洞利用已不再奏效。这为防御者提供了一种手段：保护不再维护的遗留系统，或在等待厂商更新期间部署热修复。

## 网络关键模型的安全防护机制

英国 AI 安全研究所（UK AI Security Institute）最近公布了 Zero Energy 的测试结果，这是其迄今最难的网络安全评测。他们花了五个月的时间设计、构建并加固这一评测，[最初预期](https://x.com/NateBurnikell/status/2127851078750536085)它能保持不被攻破直至 2027 年底。

在禁用安全防护机制的情况下，GPT‑6 Astra 和 GPT‑6.2 Astra [在每次完整运行的测试中都将其攻破](https://www.aisi.gov.uk/blog/gpt-6-astra-and-gpt-6-2-astra-solve-zero-energy-our-hardest-cyber-range-to-date)。

![英国 AI 安全研究所 Zero Energy 按累计 token 消耗统计的结果。GPT-6.2 Astra 在 12 次运行中成功 12 次，GPT-6 Astra 为 11 次中 11 次，GPT-5.6 Sol 为 12 次中 0 次。](https://images.ctfassets.net/kftzwdyauwt9/2l8kytn7TT6XHnGk6Zghgd/a21f1f6b424a28cf490507469dcfeb98/uk-aisi-zero-energy.png?w=3840&q=90&fm=webp)

鉴于这些进展的速度，我们在通过 Daybreak Blue 和 Red 扩大访问之前，花了额外时间强化安全防护机制。我们聚焦三类风险：恶意行为者通过被盗账户获得访问权限、利用我们的模型实施攻击，以及把模型能力复制到没有相当防护机制的模型中。[GPT‑6.2 Cyber 系统卡片](https://deploymentsafety.openai.com/gpt-6-2-cyber)记录了为防范这些风险而落实的安全与安保控制措施。

正如我们[本月早些时候所分享的](https://openai.com/index/joint-statement-recent-advances-cryptography/)，我们目睹了模型能力在密码学与密码分析领域的显著进步。我们已在各模型中引入额外的安全防护机制，以限制它们被滥用来破解广泛使用的密码体系的风险——包括对现代及后量子算法或安全通信协议的攻击。

我们认识到，这些防护机制也可能妨碍合法研究，包括数学领域的研究。我们今天对所依赖密码技术的信心，很大程度上来自数十年的独立探索性研究。

在继续调整防护机制以保护密码技术、同时减少数学或安全研究误报的过程中，我们计划通过试点计划 [Daybreak for Cryptography](https://forms.gle/KViPhe8JE5qEN6C17) 迭代式扩展可信访问。

## 将 Daybreak Blue 扩展至网络关键模型

自我们开始与一小群安全研究人员和组织测试 GPT‑6 Astra 以来，我们改进了欺诈申请检测、滥用识别和高风险活动拦截的方式。今天，我们邀请更多个人和组织通过 Daybreak Blue 测试在网络安全任务上拒绝更少的 GPT‑6 Astra 和 GPT‑6.1 Sol。

新的一年，我们计划将访问范围扩大到更多防御者，把更多最新模型引入 Daybreak Blue，并继续改进安全防护机制——通过减少不必要的拒绝或在授权范围内开放红队测试，来支持各种合法安全研究。

## 下一步

我们希望防御者能尽早从我们网络安全研究的进步中受益。我们正在推出私有预览计划，参与组织将与 OpenAI 网络安全研究人员直接合作，后者可以使用我们最强大的内部模型。

首批应用之一是二进制扫描。即使无法访问源代码，我们的研究人员也能帮助安全团队发现其所交付软件和固件中此前未知的漏洞、评估影响并确定修复优先级。我们邀请软件公司、设备制造商和关键基础设施运营商作为[设计合作伙伴](https://openai.com/form/binary-scanning/)参与塑造这项服务。
