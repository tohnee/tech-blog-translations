---
title: "SGLang 安全更新：改进请求隔离"
title_en: "SGLang security update: improving request isolation"
author: "SGLang Team"
date: "October 26, 2026"
source: https://lmsys.org/blog/2026-10-26-cf-security/
translated: 2026-12-22
previewImg: /images/blog/cf-security/kv-cache-race.png
type: blog
---

# SGLang 安全更新：改进请求隔离

> 原文：[SGLang security update: improving request isolation](https://lmsys.org/blog/2026-10-26-cf-security/) · LMSYS Blog · SGLang Team

SGLang 团队 2026 年 10 月 26 日

本页目录

- [影响范围与受影响的部署](#影响范围与受影响的部署)
- [发生了什么](#发生了什么)
- [立即补救与上游修复](#立即补救与上游修复)
- [相关的 KV 缓存生命周期问题](#相关的-kv-缓存生命周期问题)
- [背景](#背景)
- [问题：一个 KVCache 槽位究竟何时才算空闲？](#问题一个-kvcache-槽位究竟何时才算空闲)
- [影响与暴露面](#影响与暴露面)
- [确定性复现](#确定性复现)
- [修复方案：延迟释放 KVCache](#修复方案延迟释放-kvcache)
- [延迟释放](#延迟释放)
- [准入修复](#准入修复)
- [Mooncake 传输批次大小调优](#mooncake-传输批次大小调优)
- [PD 校验和](#pd-校验和)
- [性能影响](#性能影响)
- [给运维人员的建议](#给运维人员的建议)
- [结论](#结论)
- [致谢](#致谢)
- [Pull Request 列表](#pull-request-列表)
- [参考](#参考)
- [附录](#附录)
- [相关问题与修复](#相关问题与修复)
- [披露时间线](#披露时间线)

2026 年 9 月 9 日，Cloudflare 向我们通报了其 GLM-5.3 在 Workers AI 上的部署中出现的跨请求 KV 缓存暴露。我们与 Cloudflare 合作，修复了其中涉及的请求拒绝路径，并加强了分离式服务中相关的缓存生命周期处理。

我们正与 Cloudflare 以及通过 Cloudflare 的 HackerOne 项目报告该问题的研究者协调，共同发布这份披露。Cloudflare 的报告涵盖其生产事故和客户影响，研究者的报告（即将发布）将描述问题的发现过程和外部验证。本文聚焦于底层机制、我们所做的改动，以及给 SGLang 运维人员的指导。

[请在此阅读 Cloudflare 的报告。](https://blog.cloudflare.com/kv-cache-exposure-remediation/)

## 影响范围与受影响的部署

据 Cloudflare 报告，该事故在 2026 年 8 月 27 日至 9 月 9 日期间影响了 Workers AI 上的 `@cf/zai-org/glm-5.3`。其调查未发现其他 Workers AI 模型受到影响。

Cloudflare 的调查发现，超出预填充 KV 缓存容量的请求可能会返回来自另一用户会话的内容。有关事故范围和客户影响的详情，请参阅 Cloudflare 的事故报告。

该问题出现在分离式预填充/解码服务中，即由不同的 worker 分别处理提示词和生成响应。单节点部署的拒绝路径则会返回错误。

## 发生了什么

Cloudflare 的部署配置的上下文长度为 1,048,576 个 token，但其预填充 KV 缓存池只能容纳 681,280 个 token。因此，一个请求可能装得进配置的上下文窗口，却超出可用于处理它的内存。

在 SGLang 的分离式预填充/解码路径中，被标记为拒绝的请求仍可能继续走完交接流程。随后解码可能读取到并未为该请求填充的缓存页。配置不匹配使得这条拒绝路径变得可达。下文描述的准入修复确保被拒绝的请求在进入分离式交接之前就返回错误。它是对部署检查的补充，后者会比较池容量与配置的上下文长度。

## 立即补救与上游修复

Cloudflare 于 9 月 9 日关闭了该模型的公开访问。它扩大了预填充池以容纳配置的上下文窗口，并部署了一个由 Cloudflare 编写的引擎补丁，让被拒绝的请求返回错误。Cloudflare 报告称，在当晚恢复模型之前，它已用研究者的复现用例以及自己的金丝雀标记测试验证了这些改动。

上游修复 [#36988](https://github.com/sgl-project/sglang/pull/36988) 在已中止请求的最终预填充结果被处理时将其清理掉。后续改动 [#38935](https://github.com/sgl-project/sglang/pull/38935) 更早地拦住在入口处被拒绝的请求，使它们不会进入分离式交接，从而避免不必要的工作和延迟。

## 相关的 KV 缓存生命周期问题

除准入修复之外，我们还与 Cloudflare 一起研究了 SGLang 在请求被中断时如何处理 KV 缓存传输。

在预填充-解码（PD）分离式服务中，一个已中止的请求仍可能有在途的 RDMA 写入。如果解码在这些写入完成之前就释放并重新分配目标槽位，迟到的写入就可能覆盖另一个请求的 KVCache，并破坏其输出。

Cloudflare 的报告也描述了我们在相关 KV 缓存生命周期问题上的联合工作。接下来的章节将解释延迟释放机制、额外的传输保护措施和完整性检查，以及我们的验证结果和给运维人员的指导。

## 背景

在 PD 分离式服务中，预填充阶段和解码阶段运行在不同的引擎上，每个请求的 KVCache 必须从预填充引擎移动到解码引擎的内存池中。出于性能考虑，这一传输是异步的。Mooncake、NIXL 或 MORI 等传输引擎把它以单边 RDMA WRITE 操作的形式发出，在预填充计算仍在进行时，就把 KVCache 分块以流式写入预先保留的目标槽位。

由于传输是异步的，一个请求可能在部分写入仍在途时就死掉了。这时预填充可以丢掉仍在其软件队列中等待的分块，但它无法阻止一个已经向目的地发起的写入，比如此刻正在传输中的那个分块。在早期的实现中，当一个请求在传输中途终止时（客户端断开连接、超时、传输故障），解码会在终止时把它的目标槽位归还给分配器，而不等待这样的写入完成。如果分配器在该写入落地之前就重新分配了这些槽位，已死请求的 KVCache 就会落到另一个请求的 KVCache 里。在典型负载下，这种损坏很少发生，不过长上下文会让它发生的可能性大得多（见下文事实 4）。每一次发生都是静默的。传输报告成功，没有任何组件抛出异常或记录错误。只要有一个槽位被污染，整段生成就会脱轨，因为注意力会读取每一个位置。

结果就是，一个让模型从 1 数到 15 的请求，返回的却是一串毫无关联、不知所云的 token。于是我们着手让这个竞态可以按需复现，并从传输引擎层一直到服务引擎层对其进行端到端的修复。

## 问题：一个 KVCache 槽位究竟何时才算空闲？

这个故障分四步发生：

1. 客户端断开连接、准入拒绝或传输故障，在传输中途中止了请求 A，而此时至少有一个已发起的写入尚未落地。
2. 解码在中止时释放 A 的 KVCache 槽位。分配器把它们标记为空闲，而远端写者仍在向它们写入。
3. 分配器把这些槽位分给受害请求 B。
4. A 已发起的写入落进了 B 的 KVCache 内部，B 基于外来的 key 和 value 进行解码，且没有任何错误。

这些步骤适用于任何以异步 DMA（无论推还是拉）在引擎之间移动 KVCache 的 PD 实现，因为每一种实现都必须决定槽位何时算作空闲。我们在 SGLang 中诊断并修复了这一整类问题。

![一个已中止请求已发起的写入，落进了已经重新分配给另一个请求的 KV 缓存槽位中。](/images/blog/cf-security/kv-cache-race.png)

***图 1：** 竞态。中止释放了 A 的槽位，而 A 已发起的写入仍在落地；B 继承了这些槽位，迟到的写入落进了它的 KVCache 内部。*

关于这个系统的四个事实，让每一步都成为可能。

**1. 分配器可以在对某个槽位的写入仍在途时就把它标记为空闲。** 在 PD 分离中，解码引擎为每个到来的请求预先保留目标 KVCache 槽位，其分配器把这些槽位跟踪为已分配或空闲。但“空闲”还有第二个隐藏条件：只有当*没有任何远端写者还能触碰到它*时，一个槽位才是可以安全复用的。这一类 bug 正源于这两个定义之间的差距。每一个都是分布式的 use-after-free（释放后使用），只不过悬空指针是一个滞留在另一台机器 NIC 队列里的写请求。修复方案让第二个条件变得明确、可观测且有界。

**2. 已发起的 RDMA 工作无法取消，推和拉都一样。** SGLang 的 KVCache 传输是基于推的 [3]。预填充把 KVCache *写入*解码的内存，因为预填充知道自己产出每个分块的时刻，可以逐块地把传输与正在进行的计算重叠。在 NIC 层及以下，不损害可用性就很难实现取消。RDMA API 没有任何调用可以取消一个已经投递到 NIC 队列对的单独工作请求。Python 无法在传输引擎的阻塞式 C++ 调用（例如 Mooncake 的 `batch_transfer_sync`）执行到一半时打断它。如果该调用超时，其工作请求仍处于已投递状态且没有任何完成记账，所以这些写入可能在之后某个未知的时刻落地。单边 RDMA WRITE 绕过了接收方的 CPU，所以解码得不到任何可以据以等待的逐次写入信号。NIC 还是按数据包放置数据的：一个在传输中途被打断的写入仍会在目的地留下一个写了一部分的前缀，所以即便是那些看起来像是取消的路径，也可能改写目的地的内存。

基于拉的设计也逃脱不了这一点。如果改成由解码发出 RDMA READ，那么在拉取途中到达的中止，会让解码*自己*已投递的读操作落到它刚刚释放的槽位里，因为已投递的 READ 和已投递的 WRITE 一样无法收回。在拉模式下，风险还会反方向出现：如果预填充在中止时释放其源页，而分配器在某个 READ 仍在途时就把它们重新分配，该读取就会把另一个请求的 KVCache 取进解码。先释放后被重新分配的槽位，会在传输的任意一端破坏传输。

![Python 调度器之下的传输栈：中止会阻止后续分块，而已发起的传输和已投递的 NIC 写入会继续进行。](/images/blog/cf-security/transfer-stack.png)

***图 2：** Python 调度器之下的传输栈。中止可以阻止后续的分块，但凡是已经交给 C++ 引擎或 NIC 的东西都无法召回，而接收方的 CPU 自始至终根本看不到这些写入。*

**3. 完整的活跃性处理始于 router，但不能止于 router。** 只有当 P/D 配对的*两*半都得知一次中止时，这次中止才是安全的。设计良好的 PD router 会把配对的两方一起取消，这样任何一方都不会为了一个永远不会到来的对端而等满 300 秒超时。在 `sgl-router` 中，[#41612](https://github.com/sgl-project/sglang/pull/41612) 在 [#39461](https://github.com/sgl-project/sglang/pull/39461) 的断连即中止机制之上构建了 PD 配对。配对双方共享一个由 router 生成的请求 id。客户端断开连接会中止解码；预填充失败会丢弃解码请求，让引擎将其中止；而预填充则通过解码在引擎侧发出的 `ABORT` 通知得知这次中止。`sgl-model-gateway` 把同样这两个事件配对（断开连接见 [#19524](https://github.com/sgl-project/sglang/pull/19524)，预填充失败见 [#29017](https://github.com/sgl-project/sglang/pull/29017)）。在这种引擎侧通知出现之前，只中止一侧的 router 必然导致竞态：解码释放了它的槽位，而从未被告知的预填充还在继续推送。即便是一个完美的 router，也只能缩小窗口。中止要经过一些调度和网络延迟才会异步到达预填充，而传输引擎已经发起的一切（执行中的 C++ 调用、已投递的工作请求）无论如何都会继续。router 决定谁死（中止编排），引擎决定内存何时安全（排空的正确性）。

**4. 竞态窗口随预填充上下文长度而增大。** SGLang 把传输切成分块，并让它们与预填充计算重叠，所以暴露窗口覆盖了预填充本身的大部分时间。一个短提示词的在途时间以毫秒计。一个 128K–1M token 的上下文（取决于模型，每个 token 的 KVCache 为几十到几百 KB）会让写入在许多分块和许多已投递的工作请求之间持续在途数秒到数分钟。中止*之后*的尾部也随之增长。长上下文意味着中止落地的那一刻有更多分块在途、有更多工作请求仍在排空，所以已发起的写入可以在分配器回收了释放的槽位之后很久还继续落地。在内存压力下，中止一个长请求会使复用后才落地的写入（write-after-reuse）成为意料之中的结果。长上下文负载也恰恰是客户端会在请求中途超时并断开连接的那类负载。因此，长上下文同时加宽了窗口、拉长了中止后的尾部、提高了中止率，所以随着部署转向长上下文服务，这一类 bug 就浮出了水面。

### 影响与暴露面

这里描述的中止传输竞态需要三个条件：

1. 启用了 PD 分离并使用某种 KVCache 传输后端（Mooncake、NIXL、MORI 或自定义的 `CommonKVManager` 后端）。没有这条跨引擎传输路径的单实例部署不受这一特定竞态的影响。
2. 一个请求在传输中途终止（客户端断开连接、router 取消、超时、传输故障、预填充失败或 hicache 恢复失败），而此时它至少有一个写入已发起但尚未落地。
3. 分配器在已发起的写入落地之前，就把释放的槽位重新分配给另一个请求；在内存压力下，这会在几毫秒内发生。

去掉其中任何一个条件，损坏都不会发生。在 PD 部署中，从 v0.4.x 系列（2025 年初，PD 分离开始随 RDMA 后端一同发布）起，直到 v0.5.21（MORI 则是 v0.5.22），默认配置都受影响。另一个具有相同特征的变体则需要解码侧的分层缓存卸载，该功能默认不开启（已由 [#24226](https://github.com/sgl-project/sglang/pull/24226) 和 [#30899](https://github.com/sgl-project/sglang/pull/30899) 修复）。

**确定性的还是概率性的？** 在生产环境中，这个竞态是概率性的，所以运维人员只能看到偶尔出现、却无法复现的损坏输出。而一旦把窗口撑开，它就可以按需复现（下一节中我们的复现框架，以及 [#32564](https://github.com/sgl-project/sglang/pull/32564) 中的社区复现用例）。客户端可以故意提高概率：发送长上下文请求并在传输中途断开连接，这会使竞态窗口和中止率都达到最大。客户端无法选择受害者或落点的槽位，而且这个流动是单向的。被中止请求的 KVCache 落*进*另一个请求的 KVCache，而不会有任何东西流回中止者。因此，现实中的影响是单向的跨请求泄漏：被中止请求上下文的片段可能出现在另一个客户端的输出中，正如我们在复现中看到的那样。中止者什么也得不到，但在多租户服务中，这既是一个数据泄漏问题，也是一个完整性问题。

**部署方能否判断暴露是否已经发生过？** 部署方没有可靠的办法来判断，因为这种损坏不会留下任何错误或日志行。可选启用的 PD 校验和（[#39500](https://github.com/sgl-project/sglang/pull/39500)）可以捕获一部分迟到的写入（见 PD 校验和）。升级之后，请使用 [#41128](https://github.com/sgl-project/sglang/pull/41128) 的指标来确认保护机制正在生效（见给运维人员的建议）。

## 确定性复现

在宣称修复之前，我们需要先复现这个竞态，因此我们构建了一个复现框架（harness），可以在一对 1P1D 上按需触发它。预填充 `send_kvcache` 内部一个由环境变量控制的延迟把一个已发起的写入保持在途，`--max-total-tokens 96` 强制立即复用槽位，插桩则记录每个请求的槽位范围以及每一次释放或保留的决定。

把窗口撑开之后，重叠每次都会出现：解码在请求 A 的写入仍在途时就释放了它的槽位 `[14..44]`，请求 B 分配了 `[1..32]`，两个范围在 `[14..32]` 上冲突。在单独一对 P/D 上，软件延迟无法让写入本身迟到落地，因为传输队列会把发往同一解码引擎的写入串行化。为了展示*错误的输出*而不只是重叠的槽位编号，我们在受害请求的提交点把被中止请求已释放的页拷贝到重叠区域上，这正是迟到写入会做的事。没有修复时，受害请求的输出是乱码。有了修复之后，解码保留住了供体的槽位，受害请求拿到了全新的槽位，输出与基线完全一致。

一旦两个预填充引擎共享同一个解码引擎，真实的迟到落地也能在真实硬件上端到端复现，因为此时没有什么能串行化它们的写入。我们在一对 2×H200（基于 RDMA 的 Mooncake）上、在禁用保留的情况下运行了它。一次单边中止释放了供体的 430 个槽位，受害请求在其中预分配了 `[1..105]`，而供体已发起的写入在解码中途落地。受害请求正确地数到了 80，然后它的输出变成了供体的提示词文本：另一个请求的 KVCache，在它自己的生成过程中被读了出来。在启用保留且时序相同的条件下，解码记录了保留（hold）、排空确认（drain-ack）和释放（release），受害请求等待释放之后产出了与基线逐字节一致的输出。完整的配方（复现框架补丁、启动脚本、驱动程序以及观察到的输出）见一个[公开 gist](https://gist.github.com/ShangmingCai/bdcfb3131b000a17810b4dca256d40cf)。

## 修复方案：延迟释放 KVCache

解码无法取消预填充已发起的写入，所以它把被中止请求的槽位保留得比这些写入可能持续落地的时间更久：

```
T_hold  >  t_abort_propagation + t_remaining_chunks + t_in_flight_call
```

只有当这个不等式在每一条中止路径上都成立时，修复才是安全的。设计的其余部分让每一条中止路径都保留槽位（左边），并对右边的每一项给出上界（详见 [#44186](https://github.com/sgl-project/sglang/issues/44186)）。等待完成也契合硬件：可靠连接 RDMA 按顺序执行工作请求，所以“所有写入已排空”在发送方只是完成队列上的一次观测。

### 延迟释放

我们分三步构建了这个机制：

- **中止时通知预填充**（[#27372](https://github.com/sgl-project/sglang/pull/27372)）。解码侧发生中止时，解码向每个预填充 rank 发送 `ABORT`，每个 rank 丢掉软件队列中仍在等待该 room 的所有分块。这把 `t_remaining_chunks` 削减到接近于零。没有这个通知的话，传输剩余的每个分块都会被发起并落地，所以该项会覆盖预填充余下的全部时间。`t_in_flight_call` 是一个单独的项，对应中止生效时已在执行中的那个调用。在 Mooncake 每个 room 串行的队列上，通知之后该调用之外不会再有什么留下；而像 NIXL 这样异步投递分块的后端，则仍可能有好几个已发起的分块尚未完成。无论哪种情况，已发起的工作都会继续写入；通知只能阻止尚未发起的部分。
- **解码侧延迟释放 KVCache**（[#35049](https://github.com/sgl-project/sglang/pull/35049)，NIXL 移植见 [#35360](https://github.com/sgl-project/sglang/pull/35360)）。发生中止时，解码*保留*该请求拥有的一切而不是释放它们：它的 KVCache 槽位、它在请求池中的那一行，以及它的元数据缓冲区条目。这让写者的活跃性变得明确。每个预填充 rank 跟踪自己在每个 room 上的未完成工作，并在出队时对分块计数，所以计数为零就证明已出队的分块中没有仍在途的。仍在队列中等待的分块则由于另一个原因是安全的：预填充会在启用 ack 之前把该 room 标记为失败，所以 worker 会在出队时把它们丢掉。只有当该计数排空到零时，rank 才回复 `ABORT_ACK`。解码只在每个被通知的 rank 都已确认（正向的排空信号）时，或者在超时触发时（有界的兜底），才进行释放。超时只是一个实用的兜底，而不是证明。其时长（[#35049](https://github.com/sgl-project/sglang/pull/35049) 中默认为 30 秒）与传输引擎的单次调用预算相匹配，该预算在中止之前就开始计时，而在健康的路径上，每个已发起的写入都会远在预算之内落地。在降级路径上超时的调用可能留下引擎仍在重试的写入，所以预填充绝不会把一次失败的调用确认为已排空（[#43719](https://github.com/sgl-project/sglang/pull/43719)），释放会等满整个超时。解码绝不会把以这种方式释放的槽位插入基数树；它会隔离失败 room 的 KVCache，并不经读取直接丢弃。
- **能力门控与默认开启**（[#37454](https://github.com/sgl-project/sglang/pull/37454)、[#41023](https://github.com/sgl-project/sglang/pull/41023)）。保留只对会发 ack 的后端有用。它最初作为可选项发布，带有按后端的门控；等到 Mooncake 和 NIXL 都支持排空 ack 之后，在 v0.5.21 中成为默认行为。

在 [#35049](https://github.com/sgl-project/sglang/pull/35049) 中，一个 room 的所有分块都进入同一个传输队列，由单个 worker 线程服务。该 worker 是这个 room 唯一的写者，`ABORT_ACK` 由它自己发出，而不是交给 bootstrap 线程。解码也会计入来自 dummy rank 的确认；这些 rank 会立即确认。一旦所有预期的确认都到达，就没有任何预填充 rank 还能向这些槽位写入。

Room ID 会在不同请求之间复用，所以解码为每次中止创建一个新的 ack 跟踪器，并忽略它未在跟踪的 room 的 ack。[#37077](https://github.com/sgl-project/sglang/pull/37077) 后来给消息本身加上了代（generation）标签。

我们在 2×H200 上测试了这一点：通过保留路径在传输中途中止 132 个请求。没有发生崩溃，并且每个被保留的槽位在其保留状态解除后都得到了归还。

![延迟释放 KV 缓存：解码保留槽位，直到所有必需的排空确认到达或配置的超时到期。](/images/blog/cf-security/deferred-release.png)

***图 3：** 修复方案。发生中止时，解码保留 A 的槽位而不是释放它们。每个预填充 rank 排空自己已发起的写入并回复 `ABORT_ACK`，槽位在最后一个 ack 到达时释放，耗时以毫秒计。超时是一个有界的兜底，它只会延长保留时间，绝不会缩短。*

解码会一直保留这些槽位，直到所有必需的排空确认到达或者释放超时到期。缺少一个确认，就会让解码一直等到超时。基于超时的释放只有在未完成的写入届时已经停止的情况下才是安全的；仅仅超时到期并不能确认它们已经排空。该机制只在中止路径上保留槽位（见性能影响）。即便是在中止路径上，除非内存池接近耗尽、且新来的请求在那些槽位归还之前无法分配，否则保留是零成本的；此时它会表现为一段短暂的准入延迟。一个正在开发中的功能会进一步降低这一成本：解码将先把 KVCache 接收到主机内存中，只在传输完成且请求即将开始解码时才把它拷贝到 VRAM。届时保留占用的是主机内存，而不是 GPU 的 KVCache 容量。

#### 失败的 Mooncake 发送

[#43719](https://github.com/sgl-project/sglang/pull/43719) 于 2026 年 10 月 12 日合并，堵住了 Mooncake 排空 ack 中的一条提前释放路径。在它之前，如果一个已提交的 Mooncake 发送返回了错误，预填充会把该 room 标记为失败，但一旦解码的 `ABORT` 到达，仍会把它确认为已排空。来自 `batch_transfer_sync` 的错误并不意味着写入已经停止：超时之后，各 slice 会继续重试；一个批次失败之后，其他任务可能仍在途。解码基于该 ack 释放了槽位，而残留的写入就可能落到另一个请求的 KVCache 里。#43719 对任何 KVCache、状态或 aux 发送失败的 room 都不发出排空 ack，所以解码会保留槽位直到其释放超时。现在每一次失败的发送都要付出这段保留的代价，直到 Mooncake 能够报告一个失败的批次是否已经排空。#43719 已在 main 上，将随 v0.5.22 发布。

### 准入修复

准入控制从 router 开始。PD router 把每个请求同时发给一个预填充 worker 和一个解码 worker，而没有预填充的 KVCache，解码就无法产出 token。过去，如果预填充拒绝或未能完成一个请求，解码那一半会一边占着一个解码槽位、一边等满 300 秒超时，所以一波预填充失败可能同时占住许多解码槽位。`sgl-model-gateway` 中的 [#29017](https://github.com/sgl-project/sglang/pull/29017) 和 `sgl-router` 中的 [#41612](https://github.com/sgl-project/sglang/pull/41612) 现在会在预填充一返回错误时就丢弃解码请求，解码引擎会在数秒内将其中止。

在引擎内部，[#38935](https://github.com/sgl-project/sglang/pull/38935)（2026 年 9 月 16 日合并）会在请求进入任一准入队列（`PrefillBootstrapQueue.add` 或 `DecodePreallocQueue.add`）时，就清理掉被 worker 在入口处拒绝的请求，此时任何交接状态都还不存在。在它之前，被拒绝的请求仍会把自己报告为存活，所以它会完成一次 bootstrap 握手、预留一个元数据缓冲区，并在一个单 token 的桩上跑一次前向计算；[#36988](https://github.com/sgl-project/sglang/pull/36988) 只是在那次前向之后才把它清理掉。如果两个 worker 都拒绝了一个请求，解码现在会立即返回 400，而不是等 300 秒后超时。这让被拒绝的请求不再进入分离式交接。

### Mooncake 传输批次大小调优

有两项设置为 Mooncake 的一次传输调用把关。第一项是 Mooncake 自身的 `MC_TRANSFER_TIMEOUT`（默认 30 秒），任何耗时超过它的 `batch_transfer_sync` 调用都会被判为失败。以这种方式失败的调用仍可能留下在途的写入（事实 2），这就是预填充在发送失败后不发出排空 ack 的原因。

第二项是 `SGLANG_MOONCAKE_MAX_TRANSFER_BATCH_INDICES`，由 [#32758](https://github.com/sgl-project/sglang/pull/32758)（2026 年 9 月 8 日合并）引入，它限制每次调用的数据量，从而也限制每次调用的时长。其默认值 0 表示 SGLang 用一次调用发送一个分块的全部 KVCache，这是高效路径。正值会把传输拆分成每次最多包含这么多索引的有序调用，于是一次挂起的调用最多只会滞留一批已投递的写入，而第一次失败的调用会在其余批次投递之前结束循环。更小的批次会牺牲吞吐量和 TTFT，所以只应把它作为针对极端上下文长度的额外保护来调低。在 #32758 的测试中，针对一个 800K token 请求的一次调用携带了 30 GB 数据。

然后由 `SGLANG_DISAGGREGATION_DEFERRED_DECODE_KV_RELEASE_TIMEOUT` 设置 `T_hold`。取值 60 到 120 秒可以给保留留出充分的余量。更大的取值几乎不会增加安全性，却会在中止风暴期间成倍增加被保留的 KVCache。如果释放都落到了超时上，被保留的容量大约等于中止率 × `T_hold` × 每个请求的页数，所以应按这个乘积来规划解码池的大小。

### PD 校验和

[#39500](https://github.com/sgl-project/sglang/pull/39500)（2026 年 9 月 16 日合并）为传输的 KVCache 增加了一项可选的完整性检查，默认关闭。预填充在 GPU 上计算 Adler-32 校验和，覆盖连续区域以及带索引的 KVCache 和状态页，并把它随最后一个分块一起发送。解码在提交传输时记录该校验和，并在请求加入运行中的批次之前用它检查收到的 KVCache，所以它能捕获在此之前落地的迟到写入；而保留机制则把更晚的写入挡在被复用的槽位之外。解码在回撤过程中会保留该校验和。不匹配会中止该请求并递增传输失败计数器；在 CI 中，不匹配则改为抛出错误。健康检查请求会跳过这项检查。

要开启它，请把 `--disaggregation-enable-kv-checksum` 同时传给预填充和解码引擎；两者的 KVCache 布局必须一致。该 flag 会增加一个可选的元数据缓冲区。它默认保持关闭，因为一旦打开，每次传输都要付出一次额外的 KVCache GPU 读取和一个额外的同步点。

我们还评估过在提交时检查传输长度，并最终放弃了：所发布的长度源自决定 Success 的同一套预填充记账，所以双方必然一致。

## 性能影响

在 2×H100 上共 21 次运行（1P1D Mooncake，1024 个请求、并发 256，每组 7 次重复）中，打补丁之前、启用该功能、禁用该功能三种情形下的吞吐量在统计上无法区分。所有差异都在 ±2% 以内，且每个 95% 置信区间都跨越零点。在默认值翻转的五周之前，在 2×H200 上另做的 16 次扫描测得默认开启该功能的代价为 −0.38%（置信区间 −2.12 到 +1.36，不显著）。

在中止路径本身上，开销取决于 ack 快路径。快路径存活时，被保留的请求在排空后几毫秒即释放；快路径失效时，每次中止都要等满整个释放超时。

## 给运维人员的建议

对于 PD 部署，我们建议：

- **升级。** v0.5.21 默认保护 Mooncake 和 NIXL 部署，覆盖所有失败类型。我们没有把这条修复线向后移植到更早的发布分支。MORI 部署以及带代标签的 ack 规范，需要使用 [#37077](https://github.com/sgl-project/sglang/pull/37077)（2026-10-03，包含在 v0.5.22 中）合并之时或之后的构建。实践中，请使用 [#41128](https://github.com/sgl-project/sglang/pull/41128)（同一天十二小时后合并）之后的构建，这样它也带有下文描述的释放指标。当预填充和解码使用不同的确认格式时，排空握手可能失败，释放会退回到配置的超时。新的解码会丢弃来自旧预填充的不带代标签的确认，旧的解码则收不到来自新预填充的确认。在这些情况下，安全释放取决于未完成的写入能否在保留期内停止。
- **运行一个会对中止进行配对的 router。** 引擎侧的保留只有在中止到达引擎之后才能保护部署。一个会取消配对两方的 router（如 `sgl-router` 的 PD 模式）是第一道防线。
- **在 v0.5.19 或 v0.5.20 上**，在预填充和解码服务器上都设置 `SGLANG_DISAGGREGATION_DEFERRED_DECODE_KV_RELEASE=1`。这会针对解码端发起的中止（最常见的一种）启用保留，不过大多数释放仍会等到超时。在 v0.5.20 上，还要设置 `SGLANG_MOONCAKE_MAX_TRANSFER_BATCH_INDICES`（[#32758](https://github.com/sgl-project/sglang/pull/32758)）和一个宽裕的 `SGLANG_DISAGGREGATION_DEFERRED_DECODE_KV_RELEASE_TIMEOUT`（60–120 秒），取值方法见 Mooncake 传输批次大小调优一节。这两者都不能代替升级，因为在 v0.5.21 之前，解码端发起的中止以外的失败类型仍不受保护。在当前构建中，默认值是正确的，这些旋钮只是增加余量。
- **在发布之后关注 `sglang:decode_deferred_kv_release_total{outcome}`。** 该指标随 v0.5.22 提供（[#41128](https://github.com/sgl-project/sglang/pull/41128)）。健康的部署几乎所有的保留都通过 `drained` 释放。超时占比很高则意味着 ack 路径需要关注，每次中止都在等满整个保留期。

## 结论

这些规则适用于任何异步移动 KVCache 的地方，无论是在引擎之间、内存层级之间还是流水线阶段之间：

1. 永远不要释放一个异步引擎可能仍会触碰的槽位。
2. 保留到收到正向的排空信号或有界的超时为止。
3. 让每一种降级都延长保留时间。
4. 每个修复的粒度都要足够小，使其回归测试恰好只证明一件事。

如果某个 PD 部署出现了这些修复无法解释的输出损坏，或者任何看起来属于这一家族的现象，请在 [sgl-project/sglang](https://github.com/sgl-project/sglang/issues) 上开一个 issue，附上拓扑（预填充/解码并行方式、传输后端、版本）、事故前后的请求模式，以及 decode\_deferred\_kv\_release 指标（如果有）。维护者会优先处理这一类报告。

## 致谢

我们感谢报告该问题的研究者发现了这一暴露、提供了可复现的报告并协调披露。我们尤其感谢 Cloudflare，其工程师分享了生产环境的背景、开发了最初的事故补丁，并与我们一起完成了上游修复和加固审计。

我们感谢以下人员在这些修复中的工作：

- SGLang 社区/RadixArk：Shangming Cai、Banruo Liu、Wenbo Jiang、Cheng Wan、Shiyang Chen 以及许多其他人
- Cloudflare：Kevin Flansburg、Kastan Day

我们还要感谢 [@AsterWang](https://github.com/AsterWang) 和 [@KastanDay](https://github.com/KastanDay)，他们早期的 PR（[#24580](https://github.com/sgl-project/sglang/pull/24580)、[#32564](https://github.com/sgl-project/sglang/pull/32564)）指出了这个竞态，并提出了在复用前保留页面的方案。

### Pull Request 列表

- Router 中止配对：[#41612](https://github.com/sgl-project/sglang/pull/41612)、[#39461](https://github.com/sgl-project/sglang/pull/39461)、[#19524](https://github.com/sgl-project/sglang/pull/19524)、[#29017](https://github.com/sgl-project/sglang/pull/29017)
- 准入修复：[#36988](https://github.com/sgl-project/sglang/pull/36988)、[#38935](https://github.com/sgl-project/sglang/pull/38935)
- 向预填充发出中止通知：[#27372](https://github.com/sgl-project/sglang/pull/27372)
- 解码侧延迟释放 KVCache：[#35049](https://github.com/sgl-project/sglang/pull/35049)、[#35360](https://github.com/sgl-project/sglang/pull/35360)
- 能力门控与默认开启：[#37454](https://github.com/sgl-project/sglang/pull/37454)、[#41023](https://github.com/sgl-project/sglang/pull/41023)
- Ack 快路径：[#40645](https://github.com/sgl-project/sglang/pull/40645)、[#41402](https://github.com/sgl-project/sglang/pull/41402)
- 对所有失败类型都保留：[#41404](https://github.com/sgl-project/sglang/pull/41404)
- 失败的 Mooncake 发送绝不确认为已排空：[#43719](https://github.com/sgl-project/sglang/pull/43719)
- FakeKVReceiver 回归修复：[#41618](https://github.com/sgl-project/sglang/pull/41618)
- 带代标签的 ack 与 MORI 支持：[#37077](https://github.com/sgl-project/sglang/pull/37077)
- 跨后端协议对齐：[#35281](https://github.com/sgl-project/sglang/pull/35281)、[#36612](https://github.com/sgl-project/sglang/pull/36612)
- Hicache 回撤竞态：[#24226](https://github.com/sgl-project/sglang/pull/24226)、[#30899](https://github.com/sgl-project/sglang/pull/30899)
- Hicache 恢复的 rank 间共识：[#43562](https://github.com/sgl-project/sglang/pull/43562)
- Mooncake 传输批次大小：[#32758](https://github.com/sgl-project/sglang/pull/32758)
- PD 校验和：[#39500](https://github.com/sgl-project/sglang/pull/39500)
- 释放指标：[#41128](https://github.com/sgl-project/sglang/pull/41128)
- 早期提案、复现用例与审计（未合并）：[#24580](https://github.com/sgl-project/sglang/pull/24580)（[@AsterWang](https://github.com/AsterWang)）、[#32564](https://github.com/sgl-project/sglang/pull/32564)（[@KastanDay](https://github.com/KastanDay)）、[#38961](https://github.com/sgl-project/sglang/pull/38961)（[@kflansburg](https://github.com/kflansburg)）

## 参考

[1] Mooncake: A KVCache-centric Disaggregated Architecture for LLM Serving.（Mooncake：一种以 KVCache 为中心的 LLM 服务分离式架构） <https://github.com/kvcache-ai/Mooncake>

[2] SGLang PD 分离文档。 <https://docs.sglang.io>

[3] Deploying DeepSeek with PD Disaggregation and Large-Scale Expert Parallelism on 96 H100 GPUs.（在 96 块 H100 GPU 上以 PD 分离与大规模专家并行部署 DeepSeek） <https://www.lmsys.org/blog/2025-05-05-large-scale-ep/>

## 附录

### 相关问题与修复

下表总结了上文讨论的问题与修复，从请求路由开始，依次经过 KV 缓存处理的各个环节。

| 层 | 问题 | 修复 |
| --- | --- | --- |
| Router | 单边中止，即解码已死而预填充仍在推送（或反过来，双方各为一个已死的对端等满 300 秒） | PD router 把配对一起取消：`sgl-router` 中的 [#41612](https://github.com/sgl-project/sglang/pull/41612)（构建于 [#39461](https://github.com/sgl-project/sglang/pull/39461) 之上）；`sgl-model-gateway` 中的 [#19524](https://github.com/sgl-project/sglang/pull/19524) 和 [#29017](https://github.com/sgl-project/sglang/pull/29017) |
| 准入 | 在入口处被拒绝的请求仍进入了 bootstrap、预留了缓冲区并跑了一次桩前向 | 在准入门口就拒绝并清理，此时任何交接状态都还不存在（[#38935](https://github.com/sgl-project/sglang/pull/38935)，构建于 [#36988](https://github.com/sgl-project/sglang/pull/36988) 之上，后者在前向之后清理已中止的请求） |
| 停止新写入 | 预填充不知道解码已中止，继续把分块排入队列 | 解码侧的中止会通知每个预填充 rank（[#27372](https://github.com/sgl-project/sglang/pull/27372)） |
| 保留直到排空 | 已发起的写入无法取消 | 延迟释放槽位，直到各 rank 排空并发出 `ABORT_ACK` 或超时（[#35049](https://github.com/sgl-project/sglang/pull/35049)、[#35360](https://github.com/sgl-project/sglang/pull/35360)） |
| 保持快路径存活 | Ack 因 `clear()` 竞态而丢失 → 每次中止都要等满整个超时 | 保留 ack 目标，直到未完成的写入排空（[#40645](https://github.com/sgl-project/sglang/pull/40645)） |
|  | 每个 room 只有一个 ack 槽位 → MLA 扇出的 rank（预填充 TP < 解码 TP）从不确认 | 把 ack 扇出到该 room 已知的每个解码端对等体（[#41402](https://github.com/sgl-project/sglang/pull/41402)） |
|  | Ack 在解码跟踪器启用之前到达 → 被丢弃 | 在发送 `ABORT` *之前*先启用跟踪器（[#41402](https://github.com/sgl-project/sglang/pull/41402)） |
| 在每条路径上保留 | 保留机制仅针对解码端发起的中止启用；传输/预填充故障在 t=0 就释放 | 对所有失败类型都延迟释放（[#41404](https://github.com/sgl-project/sglang/pull/41404)） |
| 协议规范 | 被复用的 room id 可能消耗掉一个过期的 ack；MORI 根本没有 ack | 在公共层给 `ABORT`/`ABORT_ACK` 加上代标签；MORI 选择加入保留机制（[#37077](https://github.com/sgl-project/sglang/pull/37077)） |
| 相邻管道 | hicache 回撤路径在一次进行中的设备→主机卸载拷贝之下释放了设备槽位，导致被污染的 KVCache 持久化到主机层 | 回撤等待卸载排空（[#24226](https://github.com/sgl-project/sglang/pull/24226)、[#30899](https://github.com/sgl-project/sglang/pull/30899)） |
| Rank 间共识 | 各 TP rank 在经过 MIN 归约的 KVCache 轮询之后，又依据各自 rank 本地的 hicache 恢复状态进行分支。某个 rank 的恢复失败使整个组失步（队列长度不一致、调度器崩溃），其准入统计在一个 tick 之后出现分歧 | 把恢复结果并入已经归约过的 KVCache 轮询，让每个 rank 只做出一个决定（[#43562](https://github.com/sgl-project/sglang/pull/43562)） |
| 检测 | 漏过预防措施的损坏是不可见的 | 可选启用的传输校验和（[#39500](https://github.com/sgl-project/sglang/pull/39500)）；曾评估过提交时的长度校验并放弃（见 PD 校验和） |
| 观测 | 无法判断 ack 快路径在生产中是否存活 | 保留计数、时长以及 `drained`/`timeout`/`error` 结果指标（[#41128](https://github.com/sgl-project/sglang/pull/41128)） |

中间的几行来自一次社区审计。在 2026 年 9 月 11 日发布的这次审计（[#38961](https://github.com/sgl-project/sglang/pull/38961)）中，[@kflansburg](https://github.com/kflansburg) 发现了竞态重新打开的另外两种方式。排空 ack 经常无法到达，于是释放退回到了超时。解码自身并未发起的故障从不启用保留，这从另一条路径重新打开了最初的 bug。我们在 2026 年 9 月 22 日至 28 日之间把两者都在 main 上关闭了：保留现在会在每一种失败类型上启用，排空 ack 现在能够到达解码。审计还标记了预填充自己的源页，而我们的分析表明那条路径已经是安全的，因为这些字节只能落到解码保留机制正在隔离的槽位里。[#43562](https://github.com/sgl-project/sglang/pull/43562)（2026 年 10 月 11 日合并）修复了另一项发现——rank 间分歧的 HiCache 恢复。

### 披露时间线

| 日期 | 事件 |
| --- | --- |
| 2026-09-09 | Cloudflare 向 SGLang 维护者通报生产环境中的跨请求 KVCache 暴露，并在 [#38704](https://github.com/sgl-project/sglang/pull/38704) 中分享后续的安全检查 |
| 2026-09-10 | SGLang 维护者与 Cloudflare 会面，就上游修复达成一致 |
| 2026-09-11 | 加固审计（[#38961](https://github.com/sgl-project/sglang/pull/38961)）发现 ack 快路径在生产环境的形状下经常退回到超时 |
| 2026-09-16 | 准入修复（[#38935](https://github.com/sgl-project/sglang/pull/38935)）和可选启用的 PD 校验和（[#39500](https://github.com/sgl-project/sglang/pull/39500)）合并 |
| 2026-09-22 → 09-28 | 快路径恢复（[#40645](https://github.com/sgl-project/sglang/pull/40645)、[#41402](https://github.com/sgl-project/sglang/pull/41402)）；对所有失败类型都延迟释放（[#41404](https://github.com/sgl-project/sglang/pull/41404)）；默认开启（[#41023](https://github.com/sgl-project/sglang/pull/41023)）；hicache 修复（[#30899](https://github.com/sgl-project/sglang/pull/30899)） |
| 2026-10-02 | v0.5.21 发布，默认受保护（Mooncake、NIXL） |
| 2026-10-03 | MORI 与带代标签的 ack 合并（[#37077](https://github.com/sgl-project/sglang/pull/37077)）；随 v0.5.22 提供 |
| 2026-10-11 | 解码 HiCache 恢复的 rank 间共识修复合并（[#43562](https://github.com/sgl-project/sglang/pull/43562)） |
| 2026-10-12 | 失败的 Mooncake 发送不再确认为已排空（[#43719](https://github.com/sgl-project/sglang/pull/43719)）；随 v0.5.22 提供 |
| 2026-10-22 | 失败的 NIXL 和 MORI 发送不再确认为已排空（[#45973](https://github.com/sgl-project/sglang/pull/45973)）；随 v0.5.23 提供 |
| 2026-10-26 | SGLang 与 Cloudflare 协同披露。 |
