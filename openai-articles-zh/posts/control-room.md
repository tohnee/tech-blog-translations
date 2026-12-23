---
title: "Control Room"
title_en: "Control Room"
date: 2026-10-29
source: https://openai.com/index/control-room/
crawled: 2026-12-22
translated: 2026-12-23
---

# Control Room

> 原文：[Control Room](https://openai.com/index/control-room/) · OpenAI 博客

随着我们的模型越来越强大，相关的安全和安保风险也随之增大，我们能否检测到潜在问题、并在需要时迅速叫停模型，变得愈发关键。为此，我们构建了 Control Room。

Control Room 是一个中央系统，用于跟踪我们研究基础设施中的各类模型工作负载，并在出现安全或安保问题时快速将其停止。它连接每一个研究推理工作负载，包括用于模型训练和评估的智能体采样、数据处理等。它与我们的[失准监测系统](https://openai.com/index/how-we-detect-frontier-model-misalignment/)协同工作，并在决定介入停止或暂停某项任务后的 35 秒内切断模型输出。它的设计保证：即使其他系统失效也能继续工作；而如果 Control Room 自身宕机，模型输出也会被停止。

Control Room 已部署在我们需求最迫切的整个研究基础设施上。我们对外提供模型服务的技术栈本身已经更加集中化，具备成熟的运营能力，可以在需要时快速下线模型部署。

## 工作原理

Control Room 通过整合几个系统来工作：*工作负载*（workload）、*推理引擎*（inference engine）和集中式的 *Control Room 服务*。

- *工作负载*是指正在运行的任务，例如强化学习实验、评估、大批量采样或数据处理作业。我们要求每一个执行智能体推理的研究工作负载都必须关联一个经过审批的[安全案例](https://openai.com/index/towards-safety-cases-for-frontier-ai-training/)（safety case）。
- *推理引擎*（简称*引擎*）就是模型本身。你可以把引擎理解为模型的大脑，直接运行在 GPU 上。一个工作负载通常使用一个或多个模型，这些模型可能运行在一个或多个不同的推理引擎上；同一个推理引擎也可能被多个不同的工作负载使用。
- *Control Room 服务*跟踪各项任务，并控制它们是否被允许继续生成模型输出。引擎在响应请求之前会先向 Control Room 服务确认。如果某项任务已被停止，服务会拒绝该请求，阻止其产生更多输出。

Control Room 按以下方式集成：

- 启动新任务时，工作负载代码向 Control Room 申请一个新的 job_id。
- 每当工作负载需要从模型采样 token 时，它会向运行该模型的推理引擎发起请求并传入 job_id。引擎则向 Control Room 请求执行该请求的许可，同样把 job_id 一并传给 Control Room。
- Control Room 检查该任务是否已被终止；若是，则拒绝这次推理请求。引擎以拒绝响应工作负载的推理请求，从而停止该任务产生更多模型输出。

Control Room 的工作原理

## 示例：响应监测告警

我们所有的前沿强化学习任务都配有监测器。*监测器*（monitor）是另一个模型，负责检查被训练模型的一举一动，并在发现问题时发出告警。例如，我们最近那次[与 DNS 相关的事故](https://alignment.openai.com/misalignment-reports/an-agent-used-dns-to-reach-an-external-chatbot/)就是由监测器发现的。

Control Room 与我们的监测系统按以下方式集成：

- 如果监测系统检测到潜在问题，将视细节和严重程度，决定是否停止该任务。
- 此时，监测系统向 Control Room 发送停止该任务的消息并传入 job_id。Control Room 将该任务记录为已终止。
- 此后，只要持有该 job_id 的任务向*任何*引擎上运行的*任何*模型发起采样更多 token 的推理请求，该请求都会被拒绝，从而停止进一步的模型输出。

## 速度与可靠性

从 Control Room 收到停止某项任务的指令，到该任务彻底无法继续推进，之间的最长时间是 35 秒。这 35 秒的延迟来自推理授权的缓存层，用于支撑所需的流量规模。我们正努力把这个数字压到零，以便即时终止任务。

工作负载——包括实验、评估作业等——通常由研究人员或研究团队拥有和运营。因此，工作负载代码经常变动，并不是承载关键安全保护的理想位置。有鉴于此，我们的实现被设计为对有缺陷或损坏的工作负载代码保持韧性。

我们的做法是把终止机制实现在推理层。工作负载代码高度多样且分散；相比之下，整个 OpenAI 研究体系在用的推理代码路径只有极少数，其部署也集中和统一得多。这意味着推理层可以充当瓶颈，让我们获得强保证：研究环境中运行的所有模型推理，在每一次推理请求上都要经过 Control Room 的授权检查。此外，我们还会持续运行智能体和程序化扫描，检查是否有人无意或恶意地启动了未实现或禁用 Control Room 的违规引擎实现。

最后，我们的系统采用「失效即关闭」（fail closed）的设计：引擎中的 Control Room 集成经过配置，一旦 Control Room 服务因系统错误或任何其他原因（包括被恶意行为者篡改）而宕机或被禁用，所有推理请求都会被拒绝，直到 Control Room 恢复正常运行。失效即关闭目前已推广到所有前沿模型研究工作负载，并将在未来几天内完成对其余研究工作负载的覆盖。

---

Control Room 只是我们安全训练和部署前沿模型整体方法中的一部分。未来几个月，我们将继续强化和扩展这一系统，同时加大对失准行为和安全漏洞监测的投入。如果你想帮助构建安全开发和部署 AGI 的系统，[我们正在](https://openai.com/careers/research-engineer-research-scientist-ai-systems-engineer-rsi-san-francisco/)[招人](https://openai.com/careers/researcher-agent-safety-oversight-and-system-mitigations-san-francisco/)！
