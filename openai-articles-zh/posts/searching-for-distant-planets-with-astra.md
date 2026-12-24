---
title: "用 Astra 搜索遥远的行星"
title_en: "Searching for distant planets with Astra"
date: 2026-11-24
source: https://openai.com/index/searching-for-distant-planets-with-astra/
crawled: 2026-12-22
translated: 2026-12-24
---

# 用 Astra 搜索遥远的行星

> 原文：[Searching for distant planets with Astra](https://openai.com/index/searching-for-distant-planets-with-astra/) · OpenAI 博客

自 [1992 年首批此类行星被宣布](https://www.nature.com/articles/355145a0)以来，天文学家已确认了[超过 6,400 颗太阳系外行星](https://exoplanetarchive.ipac.caltech.edu/)。一个遍布世界各地的业余天文爱好者群体，长久以来都是这场搜寻的一部分。有人在公开的望远镜数据中细细翻找恒星亮度的微小、重复性下降——那可能是一颗环绕恒星运行的行星发出的信号。也有人用自己的望远镜守候下一次亮度下降，并与研究者分享所见。

*数据来自 NASA 系外行星档案馆（NASA Exoplanet Archive）的[行星系统综合参数表](https://exoplanetarchive.ipac.caltech.edu/cgi-bin/TblView/nph-tblView?app=ExoTbls&config=PSCompPars)。2026 年数据为年初至 2026 年 11 月 24 日的统计。

天文学家在这场搜寻中使用 AI 已有多年。2017 年，研究人员用天文学家已经检查过的、来自 NASA [开普勒太空望远镜](https://science.nasa.gov/mission/kepler/)的 15,000 个信号训练了一个神经网络。从这些样本中，模型学会了识别星光中哪些模式最可能来自行星。当研究人员用它检查更弱的信号时，其中一个把他们引向了[环绕名为 Kepler-90 的恒星运行的第八颗行星](https://www.nasa.gov/news-release/artificial-intelligence-nasa-data-used-to-discover-eighth-planet-circling-distant-star/)。

如今，Astra 这样的工具正在帮助业余天文爱好者设计和运行自己的搜索，所用数据往往已经产出过较明显的系外行星信号。Kevin Bond 是 OpenAI 的一名工程师，因热爱拍摄夜空而走进天文学。他用 Codex 搜索了开普勒望远镜约 10 万颗恒星的观测数据——这项行星搜索任务从 2009 年运行到 2018 年。电子邮件基础设施初创公司 Primitive 的创始人 Ethan Byrd 一直热爱天文学。他与 Bond 各自独立工作，在选定 Astra 之前尝试过多个 AI 模型，最终用它帮助自己分析约 1,900 万颗恒星的望远镜数据。

![日落时分，一个人蹲在屋顶上三脚架相机旁。](https://images.ctfassets.net/kftzwdyauwt9/3lbz9p43Y9HBfty25S0RCQ/521c489c1fe8bcf462b0a4e07d5701ba/exoplanets-rooftop-at-sunset.jpg?w=3840&q=90&fm=webp)

两次搜索都识别出了潜在的系外行星。Bond 和 Byrd 如今已求助于天文学家，对其结果进行独立评估。Bond 联系了 SETI 研究所（SETI Institute）的一位天文学家，后者运行了一次独立搜索，在开普勒数据中找到了其中两个相同的信号。Byrd 把他最有力的候选之一发送给了 NASA 凌星系外行星巡天卫星（Transiting Exoplanet Survey Satellite，TESS）任务的研究人员。该候选正排队等待进一步分析，另有两个候选也在待提交之列。

## 在星光中寻找亮度下降

寻找系外行星最常见的方法之一，是观测它环绕的那颗恒星。从地球上我们的视角看，当一颗行星从它的恒星前面经过时，会遮挡一小部分星光。天文学家把这种经过称为凌星（transit）。在展示恒星亮度随时间变化的图——光变曲线（light curve）上，凌星表现为一次下降。如果这个下降以固定间隔反复出现，天文学家就知道该在什么时候再次守候它。

在数千颗恒星中搜寻这种模式，某种程度上是一个编程问题。天文学家已发表过多种方法，用于从多年的测量数据中挑出微弱而重复出现的下降。Bond 用 Codex 比较这些方法、把它们组合进一个搜索程序，并测试代码改动是否改善了搜索效果。一个 AI 智能体扫描光变曲线、寻找有希望的信号；另一个对第一个智能体标记出的候选做更细致的核查。

![一位摄影师在三脚架相机旁的笔记本电脑前工作，屏幕和他身后的城市灯光照亮了他。](https://images.ctfassets.net/kftzwdyauwt9/6710Vp9hZFgzFm8CHOCLrt/20f95c70c1d86c050770e61c0fc02f3d/exoplanets-working-at-laptop-square.jpg?w=3840&q=90&fm=webp)

![黑暗中一双手放在笔记本电脑键盘上，屏幕上可见一片星场。](https://images.ctfassets.net/kftzwdyauwt9/3He6T0iGapx53CIbUOaOxC/55df549454b5e85d7162d9c6f9b2bfbd/exoplanets-laptop-in-the-field.jpg?w=3840&q=90&fm=webp)

Bond 用开普勒太空望远镜的公开数据运行了这个程序。搜索标记出 200 多个信号，其中 10 个来自此前已确认的行星。找到这些已知行星，让 Bond 确信这个程序能够挑出他要找的那类信号。

有两颗恒星脱颖而出。第一颗 KIC 5689121 是天琴座（Lyra）中一颗相对较冷的恒星，大小约为太阳的一半。Codex 搜索发现它的亮度每 13.8 天下降一次。如果这是行星所致，它遮挡的光量表明其直径可能约为地球的 2.4 倍。另一位业余天文爱好者 Kuber Mehta 也使用 ChatGPT Work 和 Codex，在公开的开普勒数据中独立发现了同样的 13.8 天信号。

这四条曲线展示了按 13.77 天周期对齐的同一批开普勒观测数据。

第二颗恒星 KIC 6691030 位于北天，光芒暗淡。Bond 的 Codex 搜索发现它的亮度每 4.8 天下降一次，与一颗小于海王星的行星相符。这正是 SETI 研究所那位天文学家独立发现的两个信号。要确认它们的成因，可能需要数月甚至数年。

> 「Kevin 的工作展示了装备了 AI 的公民科学家如何帮助天文学家探索开普勒补充星表（Kepler Bonus Catalog）——一份囊括开普勒原始目标之外海量恒星的星表。他的流水线在传统搜索可能遗漏的数据中挖掘出了有希望的候选。我们的初步核查令人鼓舞，后续观测会告诉我们更多。」

Byrd 用 Astra 设计了两次搜索。一次是宽泛地寻找系外行星候选，另一次则聚焦恒星的宜居带（habitable zone）。宜居带指与恒星距离的一个范围，处于其中的行星若有合适的大气，表面就可能存在液态水。

随后 Byrd 让 Astra 综述已发表的方法、构建搜索软件，并对有希望的信号做初步核查。他的搜索利用了 NASA 于 2018 年发射的 TESS 的观测数据，以及其他公开望远镜档案。

![来自 NASA TESS 马赛克的繁星铺满 2018–2020 年巡天覆盖的天空。南北两侧观测之间横亘着一道宽阔空隙。一个圈出的开普勒视场连接到一个标注 KIC 5689121 的插图。](https://images.ctfassets.net/kftzwdyauwt9/1Vvl8uwapXZthgt742dVFs/627a21d7b0a87c8aaae3250ffb45b97f/kepler-tess-orange-marker-dark.png?w=3840&q=90&fm=webp)

开普勒望远镜凝视同一片视场长达四年。TESS 在其最初 26 个扇区中完成了对南北两个半球的巡天，时间是 2018 到 2020 年。这里的星空图来自 [NASA 截至 2025 年 9 月的 TESS 马赛克](https://svs.gsfc.nasa.gov/14985/)，并裁剪至最初巡天的覆盖范围。较宽的空隙显示了 TESS 在六个观测扇区期间指向更北的位置。插图在原始[开普勒视场](https://archive.stsci.edu/missions-and-data/kepler/field)中标注了 [KIC 5689121](https://archive.stsci.edu/kepler/kic10/search.php?action=Search&kic_kepler_id=5689121)。另见 [NASA 主任务最终覆盖范围图](https://heasarc.gsfc.nasa.gov/docs/tess/what-is-tess.html)及其[更早的视场动画](https://svs.gsfc.nasa.gov/12885/)。

对数据的第一轮筛查发现了 49 个候选。Byrd 把他最强的候选之一发给了 TESS 任务的研究人员，目前正在等待进一步分析。他的搜索仍在运行。

## 确认一颗行星需要什么？

当天文学家看到一颗恒星变暗时，必须考虑还有什么其他解释。两颗恒星相互从对方前面经过，也会产生类似的下降。甚至望远镜上的一次温度变化，也足以影响仪器、使恒星看上去变暗。

天文学家可以用统计学证明，系外行星是一系列亮度下降最可能的解释。他们还可以收集更多观测，有时换用另一种方法。例如，环绕恒星运行的行星的引力会拖拽恒星，使其朝向和远离我们轻微移动。这种运动称为视向速度（radial velocity），表现为恒星光的颜色的微小偏移。天文学家随后会在同行评审期刊上发表发现，供他人检验证据。

对 Bond 和 Byrd 来说，每个候选都是一个可以检验的问题。如果真有一颗行星每 13.8 天从天琴座那颗恒星前面经过，天文学家就可以守候下一次凌星。进一步观测有助于确认亮度下降是否如期重复，更多核查则有助于确认其成因。

![银河斜贯繁星点点的夜空，下方是一道山脊剪影。](https://images.ctfassets.net/kftzwdyauwt9/2SSdNPM9DjCXsOEbYcsh8B/55dabb5bdee994566b1abc42f343519f/kevin-bond-milky-way-over-ridgeline.jpg?w=3840&q=90&fm=webp)

摄影：Kevin Bond

![一轮古铜色、边缘泛白的月亮悬挂在点缀着暗淡星星的近乎全黑的天空中。](https://images.ctfassets.net/kftzwdyauwt9/3J85rc2RVvJoYQqv3OKoGo/743ec2f901fb39d6a9ddbf2eb2836374/kevin-bond-copper-moon-square.jpg?w=3840&q=90&fm=webp)

## 参与这场搜寻

没有望远镜你也可以出一份力。NASA 的 [Exoplanet Watch](https://science.nasa.gov/citizen-science/exoplanet-watch/how-to-contribute/) 让你可以请求数据、学习自己绘制光变曲线。它更广泛的[系外行星公民科学项目](https://science.nasa.gov/exoplanets/citizen-science/)提供了其他参与方式。

如果你能用到望远镜，Exoplanet Watch 会一步步教你如何采集凌星系外行星的数据并参与观测活动。[AAVSO 的系外行星观测项目](https://aavso.org/exoplanet-photometry/)可以教你测量星光下降，并与研究该行星的研究者分享你的观测。而 [Unistellar Network Investigating TESS Exoplanets](https://science.unistellar.com/exoplanets/unite/) 则协调世界各地拥有某类望远镜的志愿者观测同一颗恒星，帮助天文学家捕捉可能持续超过一个夜晚的凌星。

天文学有着悠久的传统：世界各地的人们追随自己的好奇心，并分享发现。Bond 和 Byrd 正是这一传统的一部分。他们的搜索仍在进行，而他们已把对夜空的热爱变成了其他天文学家可以跟进的线索。我们希望更多人拥有这样的机会——无论在天文学还是整个科学领域。

如果你想持续关注新发现、实用指引，以及用 AI 推进科学的研究者的观点，欢迎[关注 OpenAI 科学博客](https://openai.com/news/science/)。

---

*更新：本文已补充又一次独立搜索的信息，该搜索在恒星 KIC 5689121 周围发现了一个潜在的系外行星信号。*
