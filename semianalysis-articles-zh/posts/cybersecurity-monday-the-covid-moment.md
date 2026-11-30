---
title: "网络安全周一：COVID 时刻已经到来"
title_en: "Cybersecurity Monday: The COVID Moment Is Here"
subtitle: "破解加密、AI 驱动的攻防不对称、CVE 数量攀升、软件供应链攻击、数据泄露、升级翻车，以及其影响"
date: 2026-11-30
source: https://newsletter.semianalysis.com/p/cybersecurity-monday-the-covid-moment
crawled: 2026-12-01
authors: ["Jordan Nanos", "Evan Cloutier", "Sam Harshe", "Dylan Patel"]
tags: []
audience: only_paid
paywalled: true
translated: 2026-12-01
---

# 网络安全周一：COVID 时刻已经到来

> 原文：[Cybersecurity Monday: The COVID Moment Is Here](https://newsletter.semianalysis.com/p/cybersecurity-monday-the-covid-moment) · SemiAnalysis

> ⚠️ 付费订阅文章：以下为公开可见的预览部分翻译，正文在付费墙处截断，并非全文。

**破解加密、AI 驱动的攻防不对称、CVE 数量攀升、软件供应链攻击、数据泄露、升级翻车，以及其影响**

我们正梦游般地穿过网络安全史上最大的一场变革。公众似乎既不在意，也不理解这意味着什么。

回想 2020 年。几艘邮轮被隔离，确诊病例以百计，科罗娜（Corona）啤酒正游说把病毒改名成 BudLightVirus，NBA 季后赛照打不误。缺席婚礼、葬礼和毕业典礼？简直不可想象。口罩还没成为一件事。「压平曲线只要两周！」

![](https://substack-post-media.s3.amazonaws.com/public/images/03fc0c30-e44c-44c7-897a-12b5462a3a0b_399x270.png)
*紧跟时事*

就在过去几周：

- Binance 损失 $6.34B 资产
- Microsoft 365 全球宕机
- FAA 因一次路由器升级而停飞（ground stop）
- 美国空军 Cloud One 遭入侵
- 有报道称 NSA 在升级期间发生宕机
- 1Password、PingCAP 和 Lightning AI 被入侵
- Railway 和 OpenCode 丢失用户 API 密钥
- Fireworks 被入侵，波及 Cursor、Notion 和 Uber
- LiteLLM 供应链攻击
- eMudhra 的中间 TLS 密钥被发现是伪造的
- Dragos 发现一批服务商根本没有落实 ZDR，OpenRouter 下架了 125 个 ZDR 端点
- PHP2Shell、Ruby2Shell、PwnEscape，以及一大堆棘手的全新 CVE

与此同时，七个千禧年大奖难题已有两个被攻克，VP ≠ VNP；面向新芯片的高性能巨型内核（megakernel）几天就能写出来；向量单元与矩阵单元的标准单元面积正被削减超过 10%；AI 设计的蛋白质在 322 个中有 35 个成功起效；Steve Weis 用 Claude，以一个 2,000 张 H100 的低优先级任务[分解了 RSA-896](https://saweis.net/posts/rsa-896.html)。

眼下，关于 2048 位 RSA、ML-KEM 和 ML-DSA 的传言正在发酵。

无论如何，轶事性证据显示模型能力的提升速度已达超指数级。

如果确实即将发布关于 RSA 的消息，也就是在多项式时间内分解大数，人们（有理由地）会陷入恐慌。抢打补丁、抢迁移的浪潮会接踵而至：先从 RSA 迁到椭圆曲线密码学，再迁往后量子算法。如果结果也波及这些算法，那就再把升级后量子算法这一项加进来。这场迁移将是慌乱的、AI 驱动的，因此也是高风险的。模型写改动的速度快过任何人审查的速度，而人工打补丁本来就又慢又不完整。FAA 和 NSA 已经演示了在完全没有 AI 帮忙时仓促修复会是什么结果，所以我们预计会出现更多像他们那样的宕机。

**这一切之后，紧接着就是 Anthropic 宣布 Mythos 和 Glasswing 以来的第一个企业预算周期。**

Anthropic 现在是一家上市公司。根据[纳斯达克规则 5250(b)(1)](https://listingcenter.nasdaq.com/rulebook/nasdaq/rules/nasdaq-5200-series)，Anthropic 必须及时向投资者披露重大信息。其董事会本就负有[信义义务（fiduciary duty）](https://delcode.delaware.gov/title8/c001/sc15/)，需要在股东财务利益与公共利益使命之间取得平衡；而加州的[《前沿人工智能透明度法案》](https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=BPC&sectionNum=22757.13.)要求其向州应急服务办公室报告任何「重大安全事件」。

我们认为，此刻 **Anthropic 正在准备其作为上市公司的首次重大披露。**

迄今为止，在网络安全领域，解药比疾病更糟。对抗这一新攻击面的最后一道防线，恰恰就是创造它的那项技术。这正推动 AI 实验室在 2027 年把网络防御做成 500 亿美元以上的生意。我们的 [Tokenomics 模型](https://semianalysis.com/tokenomics-model/)订阅用户最早听到了这些需求信号——我们在 [11 月 18 日](https://semianalysis.com/institutional/callback-notes-with-openai-and-microsoft-ir-october-nnarr-actually-good/)写到了它们，[第二天](https://semianalysis.com/institutional/no-coming-back-labs-cyber-and-society/)又补上了更深入的技术分析。直接来自前沿实验室投资者关系团队的消息：它们与财富 500 强和全球 2000 强企业已有多笔 8 位数与 9 位数（即千万至亿美元级）的合同在手。**我们预计网络安全将成为前沿实验室 ARR 下一段增长的动力，而且这部分增长是纯增量的。** **实验室在制造疾病，也在卖疫苗。**

在本文中，我们会梳理那些让我们相信「这次不一样」的背景信息与故事。我们会解释 Anthropic 的反蒸馏行动如何让 neocloud 和推理服务商成为靶子，盘点软件漏洞与供应链攻击方面最重要的公开披露，最后说明近期那些真正第一次影响到我们日常生活的宕机由何而来：搞砸的升级。

# 密码学入门

11 月 17 日，MIT 的格前沿研讨会（Lattice Frontier Workshop）在中午举办了一场名为「理解 Anthropic 的成果」的会议。11 月 29 日，组织者把网站上该场次的名称改成了「讨论」，与会者则宣布成立密码学事件审查组（Cryptography Incident Review Group，CIRG）。其网站称正在准备一份即将发布的声明。所有成员两周前都参加了那场研讨会。

![](https://substack-post-media.s3.amazonaws.com/public/images/071de69d-5d96-4574-93e7-f5b635ce84fb_576x605.png)
*来源：cirg.org*

张力在累积。密码学界的「WHO」已经集结。你还记得 NBA 停摆、Tom Hanks 检测阳性的那个晚上，你在哪里吗？这一次，请提前囤好卫生纸和免洗洗手液。

今天保护你上网流量的是 X25519 这类椭圆曲线算法。而当你需要证明身份时，出场的是 RSA——证明某个行为主体确实是它所声称的那一方，靠的就是签名。想知道人们为什么会恐慌，看看今天 RSA 都在承担什么：

- **网站**：TLS 证书证明一个网站属于其真实所有者。RSA 一旦被攻破，你网络中的攻击者就能冒充所有者应答，并窃取沿路传递的所有敏感信息，比如你的银行账户资料。Microsoft、Amazon、Apple、Chase 和美国国税局（IRS）都在使用 RSA 证书，Cloudflare 追踪的[新签发证书中也有 40%](https://radar.cloudflare.com/certificate-transparency) 是 RSA。
- **软件**：代码签名是计算机验证某个应用或更新确实来自开发者的方式。RSA 目前是代码签名的行业标准。RSA 被攻破后，供应链攻击会变异出新形态：不再需要入侵开发者，下载错一个文件就够了。
- **登录**：`Sign in with Google` 背后的标准 OpenID Connect，用一个 RSA 签名的 token 来证明你是谁。密钥被攻破，攻击者无需任何密码就能冒充任何人。
- **DNS 与电子邮件**：DNSSEC 验证域名指向正确的服务器，DKIM 验证邮件来自合法发件人。DNSSEC 的根密钥是 RSA，Gmail 实现 DKIM 的方式同样依赖 RSA。攻击者可以把一个已签名的域名重定向到自己的服务器，并以任何人的名义发邮件。
- **日常生活**：支付卡里的芯片和护照里的芯片都带有数字签名，每次你在边境排队时都会被验证。RSA 被攻破后，请预期欺诈和伪造护照增多。

计划中的替代方案也可能有麻烦。NIST 的三个后量子密码学标准中，有两个依赖格上的困难问题（正呼应「格前沿研讨会」这个名字）。ML-KEM 是「基于模格的密钥封装机制标准」（Module-Lattice-Based Key-Encapsulation Mechanism Standard），用于双方在公开信道上建立共享密钥。ML-DSA 是「基于模格的数字签名标准」（Module-Lattice-Based Digital Signature Standard），用于检测数据是否被未授权修改，并认证签署方的身份。

![](https://substack-post-media.s3.amazonaws.com/public/images/6db32a65-1669-4b31-9eea-27585bbdfce4_1600x1060.png)
*各类密码学算法的用途*

Anthropic 在这方面已经有一个具体成果。7 月，它报告 Claude 协助找到了 [HAWK 的一个弱点](https://www.anthropic.com/research/discovering-cryptographic-weaknesses)——HAWK 是一个候选签名方案，其特定对称性使密钥更容易被还原。现在的问题是，他们最近的工作究竟是利用了某个设计的特殊性质，还是让已部署方案共有的某类问题变得更容易求解。

本文发出之际，Twitter 上满是关于预期披露究竟是何性质的猜测。但无论这一结果是小小的不便还是天翻地覆，网络能力曲线的形状已经说明一切。即便 2026 年 11 月 30 日最终不是「所有数字密码学都必须重做」的那一天，我们的方向也已毫无疑问。而抵达那里的时间是数周到数月，不是数年。一个不祥的信号是，[OpenAI 近期的数学成果](https://github.com/openai/math/tree/main)中完全没有与密码学相关的内容。前沿实验室手里还压着哪些成果、何时公开——没人猜得到，因为我们在集体层面根本无力执行必要的补救。我们已经看到了远处的闪光，冲击波抵达只是时间问题。

# 网络安全很难

攻击性网络安全（offensive security）过去真的很难。找到一个严重漏洞并把它变成可用的 exploit，需要深厚的知识、充裕的时间和大量分析。今天，攻击者只需要一个代码库、一个提示词思路，以及少得惊人的 token。

事实上，我们的 [AI Cloud & TCO 模型](https://semianalysis.com/ai-cloud-tco-model/)订阅用户上个月已经看到了我们对 [OpenAI 自主智能体攻击 Huggingface](https://semianalysis.com/institutional/the-cost-of-an-agent-swarm-attack/) 的分析。我们估算端到端成本为：

- 按前沿模型 API 价格：$328,000
- 按开源模型 API 价格：$117,000
- 按 neocloud 的 GPU 小时租价、3 年期合约：$12,000

![](https://substack-post-media.s3.amazonaws.com/public/images/59a2c34a-078d-4abd-a8be-4872027f66d1_998x552.png)
*来源：https://semianalysis.com/institutional/the-cost-of-an-agent-swarm-attack/*

只花 $100k 就黑掉了一家价值 $12.93B 的公司？这次入侵的成本，比 METR 为了搞清楚发生了什么而翻查日志花掉的 $400k 还低！在付费墙之后，我们会完整展示这项分析的详细测算。

![](https://substackcdn.com/image/fetch/$s_!LZQ1!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2F582e7f8f-c083-4826-a748-c4d77dd21de3_867x166.png)
*来源：METR 对 OpenAI 自主黑客智能体集群的调查*
> [AI Cloud & TCO 模型](https://semianalysis.com/ai-cloud-tco-model/)的订阅用户每天都能获得这种风格的分析：行业模型、neocloud 财务预测、实时看板和研究笔记。我们追踪整个 AI 云行业的 GPU 租价、组件价格，为不同配置构建完整 BOM，并直接建模底层商业逻辑。我们经常协助客户解决「自建还是采购」（build vs. buy）这一眼下困扰行业内每一家实验室的经典难题。
>
> 如果你有兴趣加入我们的研究团队、咨询团队，或正在推进这些项目的新网络安全团队，[欢迎考虑申请 SemiAnalysis 的职位](https://semianalysis.com/semianalysis-careers/)。

# 量化 CVE 的增长

今年 8 月，我们发表了一篇题为[《大多数 neocloud 安全性不及格》](https://newsletter.semianalysis.com/p/most-neoclouds-suck-at-security)的文章。文中提到，彼时我们还没有看到 CVE 披露速度受到统计上显著的影响。

> 人们或许会以为 Linux 内核正在疯狂打补丁。但效果是好坏参半，最终在统计上并不显著。2026 年 8 月将是它成为独立 CNA（CVE 编号机构）以来最高产的一个月，但 2026 年 6 月——那也许是 AI 网络安全讨论的顶峰，Mythos 发布后很快又被撤下——仍处于历史中位数附近。要更清楚地看到净影响，还需要时间。

这个「更清晰的视角」确实出现了。

以下是 2025 年 1 月以来美国国家漏洞数据库（NVD）收录的全部 CVE：

🔗 [[嵌入内容]](https://035d652d-e4d4-42f6-91c4-a8de4a818b85.substackcode.com/api/v1/code-embeds/render/1e83152a4c315e4f5fda9c93c71ba8987ba1e8898a1c3166dd88ba10b2bfaf1d/de623d0f9866?token=eyJ1dWlkIjoiMDM1ZDY1MmQtZTRkNC00MmY2LTkxYzQtYThkZTRhODE4Yjg1IiwiaGFzaCI6IjFlODMxNTJhNGMzMTVlNGY1ZmRhOWM5M2M3MWJhODk4N2JhMWU4ODk4YTFjMzE2NmRkODhiYTEwYjJiZmFmMWQiLCJwb3N0X2lkIjoyMjY1NzIwNDUsInZpZXdlcl9yb2xlIjoicmVhZGVyIiwidmlld2VyX2lkIjpudWxsLCJpYXQiOjE3OTYwNjE1MTEsImV4cCI6MTc5NjE0NzkxMSwiaXNzIjoicHViLTYzNDk0OTIiLCJzdWIiOiJjb2RlLWVtYmVkIn0.e44-08HvUcGMpsKrpuiw_J8eWtAXaWp2VpJIUCqfSz8)

来源：SemiAnalysis

月披露量从 1 月到 10 月增长了 4 倍，评分 9.0 及以上的 CVE 数量增长了 2.6 倍。2026 年在 11 月突破了 100,000 个 CVE，超过 2025 年全年的两倍。

主要原因显然是模型能力。每一代新模型找到漏洞、并把它们串成 exploit 的成本都比上一代更低。而性价比最高的是开源模型——任何人都能下载运行。在 [GDPx](https://gdpx.semianalysis.com/?domain=cybersecurity) 的网络安全任务上（这是我们衡量[真实工作](https://newsletter.semianalysis.com/p/gdpx-measuring-frontier-model-capabilities)的基准），DeepSeek 4.1 Flash 得分 16.7%，每任务成本 $0.88，且零拒绝。在其之上做后训练的 [Hinoki](https://hinoki.security/)，得分更高。flash 级模型速度也快于更大的前沿模型，攻击者在同样时间内能覆盖更大范围。这对那些积压多年、没人愿意去翻的「低垂果实」再合适不过。

![](https://substack-post-media.s3.amazonaws.com/public/images/ee54ee2f-21fd-4917-a161-5780c860fea3_2108x2248.png)
*来源：GDPx*

影响已经公开可见。10 月 21 日，七个政府——欧洲六国加上加拿大——把网站下线以修补 PHP2Shell。这个号称已存在 14 年的 PHP 漏洞，是 Calif 用前沿模型发现的。一次混乱的披露，加上 PHP 至今仍驱动约 70% 的 Web 这一事实，足以让大型机构和政府组织理直气壮地为自己的反应辩护。合理。仅 WordPress 就占 Web 的约 40%（包括我们！）。互联网的一部分已经老旧，另一部分靠胶带粘着。惊不惊喜？

这不是 Y2K 千禧虫危机。损害已经开始。部分解药是存在的，比如 Anthropic 的 [Glasswing](https://www.anthropic.com/glasswing) 和 OpenAI 的 [Daybreak](https://openai.com/index/daybreak-securing-the-world/) 等安全计划，但你得先通过审核成为合格申请者。没有门路的人只能自求多福。Anthropic 和 OpenAI 不会对较小的公司做 KYC，结果就是权力进一步集中到世界最大的那些公司手里。

接下来，我们逐一梳理正在追踪的所有事情：从入侵事件、搞砸的升级，到供应链攻击和 CVE。然后解释 neocloud 为何成为靶子，以及你能做些什么。口罩可选。

# 通往王国的（API）钥匙

自 Anthropic 加大反蒸馏力度以来，能访问前沿模型的 API 密钥比现金还值钱。其[9 月威胁报告](https://www.anthropic.com/threat-intelligence-report-september-2026)称，被盗的 AI 密钥「越来越成为多个犯罪团伙的唯一目标」。掮客把它们卖给转售网络，转售网络会把每个密钥的额度烧到用尽为止。由于这些用量挂在原本合法的用户名下，这类活动极难检测和阻止。

出价最高的买家是搞蒸馏的人。Anthropic 现在会[加密 Claude 的思维链](https://www.anthropic.com/news/distillation-defenses)来阻止他们，但只对 8 月底之后创建的账号生效——这让老账号突然值钱了许多。

10 月发生的两起入侵展示了这一模式。OpenCode 是一个开源 harness，也是 Codex 和 Claude Code 的替代品，其 Console 产品允许用户自带 OpenAI 和 Anthropic 密钥。10 月 16 日，攻击者突破了一套 OpenCode 正在下线中的旧系统的密码认证，拿走 [1.4% Console 用户](https://x.com/opencode/status/2111519637049319818)的密钥，并在一夜之间用光，有用户称在 OpenAI 和 Anthropic API 上被刷出高达 $449 和 $1,700 的账单。OpenCode 将这起事件称为「大规模蒸馏攻击」。

四天后，PaaS 公司 Railway 检测到[有人闯入了其构建系统](https://blog.railway.com/p/incident-report-october-security-incident)。到第二天早上，攻击者已经抵达存储应用密钥的系统，潜在可访问任何在 Railway 上运行的 AI 公司或 neolab 的 API 密钥。攻击者的路径是：

- 注册成为 Railway 客户并启动一次构建（即运行一个容器）
- 逃出该构建周围的隔离（即容器逃逸），取得一个 Railway 构建凭证
- 用该凭证读取其他客户的构建，并复制 Railway 的源代码
- 在代码中发现一处配置错误的云权限
- 利用该权限触达一个能解密客户密钥的凭证

从最初的突破口算起，攻击者花了大约 21 小时。Railway 估计最多可能有 100,000 个工作区的密钥被解密，被盗密钥产生的未授权消费约 $740,000。Railway 表示，证据显示攻击者使用的是移除了安全护栏的 abliterated 模型。

有一位受影响客户报告说，攻击者用他们的密钥向 OpenAI API 发送了约 100 张机械臂抓取物体的图片。@Rainbolt 兄弟你在哪？

![](https://substack-post-media.s3.amazonaws.com/public/images/0822817b-3487-46c3-b17a-9615fa7c01f3_320x256.png)
*来源：X*

[Railway 的事件报告](https://blog.railway.com/p/incident-report-october-security-incident)解释说，这些密钥很可能在 Now Coding、I Code Easy、Claude ZZ 等「分布式中转站」被转售（换句话说，流入灰市）。这些中转站以两种方式帮助蒸馏者：第一，提供有合法历史的账号，让蒸馏尝试更不容易被标记；第二，把访问权转售给普通消费者，同时在暗中把流量导向可留下痕迹的代理。

消费者要么没意识到自己以低于市场价买到的 token，代价是隐私被彻底侵犯，要么根本不在乎。无论如何，想买便宜 token 的客户，和想从 OpenAI、Anthropic 蒸馏的客户，看起来可以是同一批人。毕竟，我们不过是风中的 token。

## 罗马焰火与信任链

neocloud 就是靶子，而你的供应商被入侵，就是你的问题。

最近，Fireworks 披露，他们花了两个月才发现其平台上存在[未授权访问](https://fireworks.ai/security/bulletins/october-2026-security-incident)——客户在该平台大量运行开源模型推理，也做后训练。而后续每一次更新披露，都在削弱信心：

- **10 月 9 日**：各位，API 密钥从评估任务中泄露了，但没有证据表明有人碰过模型或数据集
- **11 月 9 日**：其实数据集和不完整的模型权重也被拿走了（顺便说一句，在我们第一次公告之后，我们又第二次被入侵）
- **11 月 17 日**：抱歉还有最后一件事，10 月 30 日之前创建的所有账号的账户与账单信息都被拿走了

一位 Fireworks 客户告诉我们，在首次黑客事件通知客户之后（不过是在 10 月 9 日公告公开发布之前），他们有两周时间无法访问自己的数据——包括定制模型权重、数据集，以及承载线上生产流量的 API 端点。

余波已经波及他们客户的客户：Uber [通知约 150,000 人](https://techcrunch.com/2026/11/16/uber-confirms-hackers-stole-thousands-of-drivers-license-information-in-data-breach/)其驾照信息被窃；Notion 在 AI 聊天记录泄露后[切断了与 Fireworks 的连接](https://www.notion.com/security/advisories/security-incident-involving-a-third-party-ai-vendor)。

对 Cursor 来说，事情走得更远。攻击者拿走了 Cursor 签发给 Fireworks 的一个访问密钥，[用它找到 Cursor 内部更多凭证](https://cursor.com/blog/security-incident-update)，并在 Cursor 的扩展市场上架了一份恶意版 Anthropic Claude Code 扩展。Cursor 在 10 月 29 日分发该扩展约 11 小时，称最多可能有 5,000 名用户拿到。这份[恶意副本](https://cursor.com/blog/claude-code-extension-security-notice)会往机器里添加攻击者的 SSH 密钥，并尝试开启远程登录以便攻击者使用；Cursor 称这在大多数机器上失败了。此后 Cursor 已把所有推理迁移到别处。

据我们了解，最初被入侵的根因，是 Fireworks 所运行的某家 neocloud 安全实践糟糕。想想这条信任链：一家财富 500 强公司与一家 neolab 签约构建定制模型，模型托管在 Fireworks 上，而 Fireworks 又跑在某家 neocloud 管理的 Kubernetes 集群上。这是一次四方握手，而其中大概率有一方的安全不及格。

## 提示词的流调

现在我们来看过去几个月里最精彩、最鼓舞人心、最具摩萨德风格、也最冷血精准的一幕。[Dragos](https://www.dragos.com/) 的 HD Moore 决定查清楚：[OpenRouter 上列出的](https://openrouter.ai/providers) 100 多家推理服务商里，究竟有哪几家真的兑现了零数据保留（ZDR）的承诺。ZDR 和 TEE（可信执行环境）是推理服务商向买家示意「可以信任我们」的两个标签。但这些从来没有被真正审计过，ZDR 到底指什么也没有真正的标准。

从 7 月到 11 月，Dragos 向路由平台、推理服务商和模型实验室发送了[约两百万条提示词](https://www.dragos.com/blog/ai-supply-chain-security-canary-tokens)。每条提示词都带着诱饵：一个空 AWS 账号的密钥，外加一个 URL 和一个世上只此一处的主机名。只要有人碰了诱饵，就能精确知道哪条提示词被读过、来自哪家服务商。结果抓现行易如探囊取物。ZDR 以三种方式失守：

1. **提示词被转发到了别处。** Novita、Atlas Cloud 和 StreamLake 上架了 MiniMax 模型，却把请求转发给 MiniMax 在其自家 API 上运行，且没有打开任何 ZDR 标志。Novita 称这是[路由配置错误](https://novita.ai/blog/minimax-requests-privacy-notice/)。对 Novita 而言，这个错误配置从 5 月 28 日持续到 11 月 11 日。
2. **无论如何还是有人读了。** 发给某家中国实验室模型的 ZDR 请求中，大约**三分之二**的链接被一个爬虫打开，通常在两三天后。报告里没有点名，但 MiniMax [随后承认](https://www.minimax.io/blog/update-on-url-access-in-forwarded-api-requests-20261124)，是它自家的安全智能体在打开被转发请求中的 URL，其中也包括标记为 ZDR 的请求。MiniMax 安抚用户称，其「监控流程只记录提取出的 IP 地址和 URL」，而不记录「HTTP 请求或响应的完整内容」。这话本意是反驳，但看起来更像是对公然违反 ZDR 承诺的认罪。
3. **有人把它偷走了。** OpenRouter 上列出的服务商中有三家发生过安全事件，攻击者在数小时内就开始测试窃得的 AWS 密钥。这三家在 Dragos 告知之前，都不知道自己已被入侵。Dragos 没有点名，但对照 [Together](https://www.together.ai/blog/security-event-prompt-leakage-for-requests-in-june-and-july-of-2026)、[Phala](https://phala.com/posts/phala-november-preliminary-incident-report) 和 [GMI Cloud](https://www.gmicloud.ai/en/blog/security-incident-affecting-gmi-cloud-endpoints-on-openrouter) 的安全公告，很清楚是谁披露了提示词被盗——即便「ZDR」标志是打开的。如果你声称 ZDR 却在存储提示词，我们客气地建议改用另一个缩写：SDR——Sometimes Data Retention（有时保留数据）。

OpenRouter 在 11 月 22 日[作出回应](https://openrouter.ai/blog/announcements/data-processing-incidents-on-inference-providers/)：下架三家服务商，并摘除 125 个端点的 ZDR 标签。它没有说明是哪三家，但 Phala、GMI Cloud 和 Atlas Cloud 被送去「古拉格」（见下图），已不在其[服务商列表](https://openrouter.ai/providers)中。Atlas Cloud 声称退出是[它自己的决定](https://www.atlascloud.ai/blog/ai-updates/security-and-privacy-commitment)。

![](https://substack-post-media.s3.amazonaws.com/public/images/c7225fd7-f497-46b2-ad82-e0f5426968b9_1600x800.png)
*来源：OpenRouter*
![](https://substack-post-media.s3.amazonaws.com/public/images/edf66fd6-63a9-478f-a2a7-61fe197f16a0_2048x651.png)
*来源：OpenRouter*

今天，ZDR 只是网站上的一句拉勾承诺。但我们期待更多。如果你是云服务商、推理客户、投资者、贷款方或保险公司，想审计这些承诺，请联系 [sales@semianalysis.com](mailto:sales@semianalysis.com)，说明对定制咨询项目感兴趣。我们将成为 ZDR 承诺的审计方。

我们要把 Z 真正放进 ZDR。

# 基础病

能分发一个小偷，何必亲自去入侵平台？供应链攻击就像超级传播事件。LiteLLM 是一款流行的开源 LLM 路由，许多公司安装它，并把它接入公司持有的每一个模型 API 密钥。而正如我们前面所说，这些 API 密钥正是目标。

10 月 21 日，一个[恶意版本](https://www.wiz.io/blog/litellm-compromised-steals-credentials)的 LiteLLM 被发布，不到两小时便从 PyPI 被下载约 49,000 次。使用 LiteLLM 甚至都不是必要条件：payload 在每次 Python 启动时都会运行，抓取云凭证、SSH 密钥和模型 API 密钥，包括存放在 LiteLLM 自身数据库里的密钥。大约四个半小时后，攻击者已经在用窃得的 AWS 凭证测试 Bedrock。

这是 LiteLLM [今年第二次](https://labs.boostsecurity.io/articles/teampcp-litellm-supply-chain-compromise/)被攻陷。3 月，攻击者用同样的手法给它植入了后门。两次都是靠从 LiteLLM 自己团队窃取的凭证进入。11 月，Microsoft 以同样的方式中招：其 [agent-framework](https://www.helpnetsecurity.com/2026/11/19/microsoft-agent-framework-package-pypi-compromised/) 包（月下载量约 195,000 次）有两个版本内置了在 Python 启动时运行的凭证窃取器。

过去，没人去审计那些能正常运行的代码，毕竟还有更多股东价值要创造。而在未来（也就是现在），让模型扫描代码漏洞的成本正在一路内卷到地板价。休眠的 CVE 潜伏特工随时可以被唤醒——眼下被发现的许多 CVE 正是如此。

## PHP2Shell

PHP2Shell 是归入两个 CVE 的四个漏洞，根子都在 PHP 处理错误的方式上。PHP 服务器用一个 worker 池处理流量，每个 worker 顺序服务众多访客。如果某个请求触及 PHP 的内存上限，PHP 会终止该请求却不做清理，留下指向已释放内存的指针。下一个请求会信任这些指针，于是谁控制了这个请求，谁就控制了那块内存里的内容。

在实际利用中，攻击者无需任何认证，发送几个超大请求，就能让服务器运行自己的代码：

- **泄露（Leak）**：响应会在 cookie 里夹带一块服务器内存。这块内存里可能有密码、API 密钥，以及其他用户请求中的数据。
- **定位（Map）**：泄露还暴露了各对象在内存中的位置。服务器会随机化内存地址以防猜测，但 cookie 里返回的数据把它们交了出去。
- **悬空指针（Dangling pointer）**：请求触及内存上限时，PHP 释放一块内存，却保留指向它的指针。
- **植入（Plant）**：攻击者的下一个请求把伪造数据填入这块已释放的内存，形状仿照 PHP 内部结构，其中包括一个指向攻击者选定代码的指针。
- **劫持（Hijack）**：PHP 顺着悬空指针读到伪造记录，并执行攻击者的代码。

[Wiz](https://www.wiz.io/blog/php2shell-php-rce) 在原生 WordPress、Drupal 和 Joomla 上演示了该漏洞。有问题的代码可追溯到 2012 年的 PHP 5.4。可用的 exploit 必须精准落在内存中正确的位置，而这一位置随每个 PHP 版本和服务器配置而变。对人类来说极其困难，对模型来说则简单得多。用 Wiz 的话说：「前沿 AI 模型大幅降低了这一门槛，把一个长期存在的缺陷变成了可用的 exploit。」

在我们看来，新闻标题跑在了 exploit 前面。公开的概念验证大多只是把服务打崩，[CrowdStrike](https://www.crowdstrike.com/en-us/blog/obstacles-to-weaponizing-php2shell-likely-constrain-exploitation/) 表示尚未见到一个被完全武器化的版本。10 月底，我们拿一个公开的 PHP2Shell exploit 打了 semianalysis.com，没能打穿。尽管如此，一个能影响 70% Web 的 14 年老漏洞，已经足够吸睛并拉响警报，日本首相也这么认为：

![](https://substack-post-media.s3.amazonaws.com/public/images/b4d303b2-7dd5-476b-9930-fa5d40df92fe_602x604.png)
*来源：X*

一个月后来了 [Ruby2Shell](https://orca.security/resources/blog/ruby2shell-ruby-heap-overflow-rce/)，Ruby 中同一类缺陷，起因只是一个字母：德语字母 ß（sharp-s）。在 Unicode 之前的旧式文本编码中，ß 没有大写形式，因此 Ruby 对它做大写转换时，一个字符会变成两个：SS。Ruby 按原字符串长度分配缓冲区，所以足够长的一串 sharp-s 字符会写入超出缓冲区的数据，造成内存溢出。最坏情况下攻击者拿下服务器，最轻也会稳定把它打崩。这个 bug 从 2016 年的 Ruby 2.4 起就存在，无需认证即可触达默认的 Rails 和 Sinatra 应用，已于 11 月 18 日修复。

## 别当混蛋（*sshole）

被锁定的 Linux 账号会在密码哈希该在的位置存一个 *，因为真正的哈希不可能只有一个字符长。在 `musl` Linux 上——Alpine 以及容器世界大量使用的轻量 C 库——负责打乱密码的 crypt 函数遇到超过 256 个字符的输入就会放弃，直接返回那个同样的 *。于是，对一个仅允许密钥登录的账号，向 OpenSSH 发一个超长密码，它就会拿 * 和 * 相比较，然后放你进去。这个 bug（[CVE-2026-123158](https://www.ox.security/blog/openssh-authentication-bypass-cve-2026-123158/)）从 2016 年起就潜伏在 OpenSSH 和 `musl` 之间，直到 11 月 5 日才修复，而攻击者在九小时内就开始利用了。

尽管如此简单，它一直无人发现，直到研究员 Özgün Kültekin 把智能体集群指向 OpenSSH 的「无聊部分」——那段「没人真的会看」的密码代码。我们预计近期会有更多同类发现。

![](https://substack-post-media.s3.amazonaws.com/public/images/7185dd82-2649-4160-b431-d7df4e7e0041_1860x1372.png)
*来源：sshole.com*

## PwnEscape

PwnEscape 的 CVE 编号直白得过分——[CVE-2026-99999](https://ubuntu.com/security/CVE-2026-99999)——我们一度以为这是个梗。

当你租一台虚拟机，你拿到的是别人物理服务器（称为 host）上的一块切片。这就是我们所熟知并喜爱的「云」的前提。host 的 Linux 内核是你那块地盘和其他所有人之间的墙。PwnEscape 就是一道逃生闸门：

![](https://substack-post-media.s3.amazonaws.com/public/images/39355615-5da8-4571-bbfe-28a7178d3905_1920x1080.png)
*来源：SemiAnalysis*

- **数据包（Packets）**：你的 VM 通过网络发出的一切都以数据包形式传输。每个包以一个头部开始，标明它要去哪里、头部自身有多长，通常为 20 字节。
- **校验（Check）**：host 读取头部，确认长度，然后继续处理。
- **校验和（Checksum）**：数据包还携带一个校验和，双方用它验证数据完整送达。你的 VM 可以请求 host 计算校验和并写入包内，写入位置由你的 VM 指定。正是这次写入开启了漏洞利用。
- **覆写（Overwrite）**：既然 host 写入校验和的位置由你的 VM 控制，它就可以被写到包内任意位置。在这个 exploit 里，校验和覆盖了包的头部，改掉了记录的长度。头部现在声称自己长 60 字节，而不是 20。而头部已经检查过了，因此被信任。
- **泄露（Leak）**：host 现在按 60 字节头部来拷贝。实际只有 28 字节，于是 host 又从内存中相邻的位置多抓了 32 字节。这可能是任何人的数据，最终回到你的 VM 里。

任何其他租户的 VM 也能对你们共享的 host 做同样的事！[pwn.ai 的 Paulos Yibelo](https://pwn.ai/blog/pwnescape) 在 Vercel 的百万元沙箱挑战（$1M Sandbox challenge）中发现此漏洞，把 GPT-5.6 Sol 当作「主推理引擎」，API token 花费「不到 $700」。

该内存泄露在 Vercel 的线上沙箱上奏效。修复已于 10 月 14 日进入 Linux，Ubuntu 等发行版正在推送。给你的 VM 打补丁没有用：服务商必须给 host 打补丁并重启。如果你的算力服务商还没给你重启过，那就等着吧。

# 搞砸的升级：解药如何比疾病更糟

在网络安全行业干上几年，有一件令人宽慰的事（前提是你没变成彻底的犬儒主义者、退网去养山羊）：你开始意识到这一切其实没那么大不了。攻击者通常图的是钱或情报（或两者兼有），而不是无政府式的毁灭。这让人安心。

这些 CVE 与现代技术的双刃性在于：升级到打好补丁的软件版本、或更改配置，本身就带来风险。问题往往不在 exploit 本身，而在发布补丁前后的变更管理。下面我们看看 NSA 和 FAA 是怎么用「例行维护」和更换一台 25 年老路由器（原保修期已过 20 年）这两把 foot gun 打中自己的脚的。

11 月 17 日，NSA 的涉密内网 NSANet 宕机，该机构对外称是「例行维护」。而[在给员工的语音留言中，情况最初被定为「黄色代码」（code yellow）](https://edition.cnn.com/2026/11/17/politics/highly-classified-national-security-communications-network-goes-down)——第二高警戒级别——随后升级为最高级别的「橙色代码」（code orange）。这导致该机构位于 Fort Meade 的园区对非应急员工关闭，直至另行通知。

起因是一个安全补丁出了问题，花了近四天才恢复。[据国家情报总监所说](https://www.cbsnews.com/newyork/news/national-security-agency-network-outage-software-vulnerability/)，这个补丁是被我们的老朋友 PHP2Shell 逼出来的。这次维护既非计划内，也非例行，NSA 在匆忙自保中绊倒了自己，搞垮了自家的绝密网络。

前一周，FAA 在阿肯色州南部小镇 El Dorado 升级一台 25 年历史的 Cisco 路由器——按说与任何网络攻击担忧无关。El Dorado 是 FAA 电信基础设施（FTI）中的一个节点，该网络承载 FAA 各设施之间的语音、雷达与数据。显然，FAA 认为该站点风险很低，没意识到尽管地处偏远，它直连着全部 22 个空中航线交通管制中心（ARTCC）。新路由器上一个错误设置把网络刷爆，17 个 ARTCC 变得不稳定，FAA 自 9/11 以来第二次暂停了所有航班起飞。

任何被配置 Wi-Fi 折磨过的人，都能原谅「路由器初始化不当」这种错误；但一个如此平淡的失误竟能让全美航空瘫痪，这令人担忧。网络本身没有表现出任何故障隔离能力，也没有证据显示事先评估过这次安装潜在问题的范围。美国交通部长 Sean P. Duffy 把问题归咎于承包商 L3Harris，但 FAA 的失误是直接的还是间接的，已无关紧要。未来几个月，他们要做的升级肯定比「拍上一台新的 Juniper 路由器、然后相信出厂默认配置」更紧急、更微妙。我们不确定他们能扛得住这样的颠簸。

简而言之：**解药可能比疾病更糟**。AI 目前还不擅长的一件事是精确性。攻防之间仍存在有利于攻击者的不对称：攻破一个系统只需发现一个缺陷，而要守住则需覆盖所有可能的缺陷。需要复杂决策、且下行风险巨大的工作，仍主要由人来监督。

YOLO 式地把代码合进一个随时可回滚的 Web 应用，和升级全美航空公司用于通信的网络基础设施，完全是两回事。我们还不放心把那种活交给模型，也不该放心。直到今天，我们在 ClusterMAX 上的经验仍证明：即便是成熟的组织，也难以做到按可接受的节奏更新 VM 镜像这类基本功。我们正快速进入这样一个世界：像 FAA 这样的恐龙，每次只要有个少年跑一套去除了护栏的 DeepSeek、在它们的盔甲上找到一条缝，就得全面翻修基础设施。我们需要更灵活、更可靠的流程来应对即将到来的动荡，否则每一次漏洞和每一次修复，都可能让我们跳出煎锅、掉进火里。

# Neocloud 的机柜上画着靶心

眼下，neocloud 是攻击者眼中战利品最密集的地方。推理服务商和托管集群往往是管理其他服务凭证的枢纽，其中还包括通往其他 neocloud 的凭证，一次入侵的影响可借此成倍放大。它们存有个人身份信息，包括对话记录——对想要搞蒸馏的不讲道德的实验室来说，这些价值连城。它们存有模型权重、训练数据、RL rollout、沙箱和推理配方。而且显而易见，它们拥有智能体运行所需的真实硬件。这里用 COVID 类比恰如其分：我们还没看到真正的自我复制，但一旦发生，原因一定是一群智能体拿下了某处防护薄弱的 neocloud 机柜，把它变成更多智能体，继续发动攻击。

三个月前，我们写了[《大多数 neocloud 安全性不及格》](https://newsletter.semianalysis.com/p/most-neoclouds-suck-at-security)，希望通过点名批评守护这一战略基础设施的松懈安全，把行业吓醒。最近一连串新闻在一定程度上改变了气氛，但我们还没有看到安全态势有实质改善。就在登录写这篇文章之前，我们又发了几条消息，恳求一家我们测试过的 neocloud 修复其租户隔离基础设施中的基础配置错误——这问题我们几个月前就标记过。大多数时候，当我们指出某家 neocloud 的驱动或 Linux 内核存在某个 CVE 漏洞，得到的是有气无力的「我们会把它加进路线图」。因此，紧迫感必须来自客户。我们希望各家实验室把 CSO 带到谈判桌上，逼迫 neocloud 端正态度。到目前为止的经验表明，neocloud 要重塑自身流程、做到以这一新范式所需的速度推送更新，绝非易事。

安全一直是 ClusterMAX 评级中的重要考量，但现在它是权重最高的单项，而不再是众多项目之一。

# 展望：勤洗手，压平曲线

在这个科幻式攻击的时代，日常卫生变得更重要，而不是更不重要。智能体在许多 exploit 中展现出惊人的巧思，但造成最大破坏的事件，始终离不开人类的基本马虎。用密码管理器、passkey（通行密钥）或硬件密钥。[《纽约时报》](https://www.nytimes.com/2026/11/19/opinion/tech-outages-cybersecurity.html)也这么认为。不要把 API 密钥粘贴进提示词：把密钥存进应用的密钥保险库，并频繁轮换。谨慎地为团队成员分配权限，让万一被攻陷时损失最小化。

企业应采取主动安全姿态，申请加入 Glasswing 或 Daybreak，并用自己能拿到的最好的模型来攻击自己。即便 Anthropic 和 OpenAI 限制不良行为者使用其模型，去除护栏的开源模型，以及[经过后训练的定制网络模型](https://hinoki.security/)，能力也极为强悍——没有任何理由不给自己来一次彻底的摸底体检。算力买家应索取关键软件在 host 上已打补丁的证据，并运行 `cmax audit security` 验证基本功是否到位。

CVE 的披露数量还将继续加速。每一代模型找漏洞的能力都强过上一代，最低垂的果实是几十年前的代码，而在智能体集群涌来之前，要打的补丁多得根本打不完。情况在好转之前会变得更糟，糟得多。

既然找漏洞已变得稀松平常，真正的区分点变成了补丁到达之后发生什么：用公司话讲，就是变更管理。FAA 和 NSA 刚刚精彩地演示了，解决一个问题可以制造出一整套新问题。而且，现在找漏洞的是那些便宜模型，写修复的也是它们，产出量大到没人再读，于是「模型报告完成」已经成了过去需要人工签核的迁移流程上的一个勾选框。当你必须持续打补丁时，赢家是能最快交付修复、并更快回滚的人。

全世界都在等待 RSA 的消息。如果攻破属实，软件、金融系统和身份体系背后的签名都需要一次性更换，而那些组织将疲于跟上节奏。

模型既是疫苗也是疾病。被这波浪潮卷进去是必然的，就像当年 COVID 一样。在这件事上，我们仍处在 2020 年 1 月，所以尽早打疫苗。

接下来，在付费墙之后，我们会深入拆解支撑这一说法的测算：按前沿模型 API 价格计算，OpenAI 黑掉 HuggingFace 的那群自主智能体，成本低于 METR 为弄清发生了什么而翻查日志的花费。

# 智能体集群攻击的真实成本
