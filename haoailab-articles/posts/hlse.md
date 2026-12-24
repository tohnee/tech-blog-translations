---
title: "HLSE: Humanity's Last Serving Engine"
date: 2026-12-21
source: https://haoailab.com/blogs/hlse/
crawled: 2026-12-24
---

# HLSE: Humanity's Last Serving Engine

> 原文：[HLSE: Humanity's Last Serving Engine](https://haoailab.com/blogs/hlse/) · Hao AI Lab @ UCSD

# HLSE: Humanity's Last Serving Engine

December 21, 2026 · 26 min Hao AI Lab

Table of Contents

- [Introduction](#introduction)
- [Overview of HLSE](#overview-of-hlse)
- [P1. Separate Mutable Logic from Long-Lived State with Explicit Ownership](#p1-separate-mutable-logic-from-long-lived-state-with-explicit-ownership)
- [P2: Protect Shared State with a Formally Verified Core](#p2-protect-shared-state-with-a-formally-verified-core)
- [P3: Test New Code First, and Isolate It If It Breaks](#p3-test-new-code-first-and-isolate-it-if-it-breaks)
  - [Putting it together: Evolve HLSE at Production Time](#putting-it-together-evolve-hlse-at-production-time)
- [HLSE Evaluation](#hlse-evaluation)
  - [1. Static workload](#1-static-workload)
    - [[TBD Figure Slot] DeepSeek-V4.1-Flash AgentX Pareto Frontier vs. Latest SGLang & vLLM](#)
  - [2. Live Tuning](#2-live-tuning)
  - [3. Self-Optimization Loop in Production: A Model Optimizing Its Own Live Engine](#3-self-optimization-loop-in-production-a-model-optimizing-its-own-live-engine)
- [The Dawn of Inference RSI](#the-dawn-of-inference-rsi)
- [References](#references)
- [Acknowledgements](#acknowledgements)
- [Citation](#citation)

![GitHub: HLSE](https://img.shields.io/badge/GitHub-HLSE-181717?style=for-the-badge&logo=github&logoColor=white)

![X: @haoailab](https://img.shields.io/badge/Follow-@haoailab-000000?style=for-the-badge&logo=x&logoColor=white)

**TL;DR.** We built **Humanity’s Last Serving Engine (HLSE)**, an LLM inference engine that is agent-native to recursively improve itself in production time. HLSE assumes any part of the codebase can be changed on the fly, and allows agents to continuously rewrite and hot-swap components without cold restarts or service interruptions under live production traffic.

Using HLSE, we show that an agent swarm can outperform vLLM and SGLang across four frontier open models by 1.11 ~ 1.43x. Under shifting live traffic across a few different request distributions, agents cut RL rollout makespan by 53.6% and code-completion tail latency by >5x.

More interestingly, as we put a DeepSeek-V4.1-Flash agent to rewrite itself on the HLSE engine that serves its tokens, HLSE gets 1.39 ~ 1.79x faster through 28 hot-updates within ~1.5 hours, without dropping requests or restarting the server.

We believe HLSE is a good first step for self-improving inference stacks.

[交互式图表：cover.html](https://haoailab.com/blogs/hlse/anim/cover-story/cover.html?v=3)

***Cover.** DeepSeek-V4.1-Flash rewriting its own live HLSE serving engine over 90 minutes on 4× NVIDIA GB200. The agent achieves **1.39×–1.79×** accepted decode throughput speedup across `BS=1` to `BS=4+`.*

---

## Introduction[#](#introduction)

Agents have become the primary authors to evolve LLM serving engines. Today, they have shown expert ability to optimize GPU kernels and system code beyond humans[1][1] Agent-Assisted SGLang Development: An Initial ExplorationSGLang Team · LMSYS Blog · July 2026[Open source ↗](https://www.lmsys.org/blog/2026-07-02-agent-assisted-sglang-development)[2][2] Serving Reflection Beam on vLLM from Day 0Inferact, Reflection, and NVIDIA · vLLM Blog · October 2026[Open source ↗](https://vllm.ai/blog/2026-10-16-reflection-beam)[3][3] Hyper Optimizing Kimi K3 in vLLM: Moving Fast and ResponsiblyBenjamin Chislett · vLLM Blog · October 2026[Open source ↗](https://vllm.ai/blog/2026-10-16-kimi-k3-megakernel). As a result, supporting a continuous agent-driven optimization loop is becoming a first-class requirement of serving engine architecture. During this loop, agents continuously edit the codebase with promising changes, evaluate and profile it against specific workloads, and commit or roll back the change based on the evaluation. Making this loop practical, especially in production, requires the serving engine to run every iteration efficiently and correctly.

But are today’s serving engines ready for an agent-native optimization loop? In practice, two structural problems get in the way:

- **Slow iteration:** Every code edit triggers a multi-minute cold restart, bottlenecking fast trial-and-error experimentation.
- **Tradeoff between flexibility and reliability in production:** Live tuning is either restricted to narrow preset knobs or unreliable to apply to a running engine.

We will explain both problems next.

First, **every code change requires a system restart, and the overhead is a huge bottleneck to experimentation.**

Figure 1 shows a concrete example where an agent edits a GPU kernel and validates it end to end by checking that a fixed request matches the baseline logits. Running that *real test* takes only 5 seconds. Yet every such change forces a multi-minute engine restart (~5 min) before the agent can even see the result.

A standalone unit test generally cannot replace this end-to-end check. Even if an isolated kernel passes unit tests, subtle bugs in tensor layouts, quantization scales, or interactions with real model weights often appear only in an end-to-end run. In general, end-to-end validation inside the full engine is the only reliable way to verify that a change preserves outputs.

Some existing mechanisms such as weight cache IPC ([vLLM](https://docs.vllm.ai/en/latest/training/weight_updates/engines/ipc/), [SGLang](https://www.lmsys.org/blog/2026-08-21-sglang-fast-recovery/)) or [NVIDIA Dynamo GMS](https://developer.nvidia.com/blog/nvidia-dynamo-snapshot-fast-startup-for-inference-workloads-on-kubernetes/#optimization_#3_gpu_memory_service) address the weight loading overhead (25%), but the other overheads still remain unignorable. Turning off certain features using eager mode (autotuning 26%, CUDA graph capture 16%) can accelerate restart time, but sacrifices performance.

Using NVIDIA Snapshot and a shadow engine can restart an engine within seconds, but generally requires the code to be frozen. As most short experiments can finish in just a few seconds, restarting the engine takes significantly longer and bottlenecks the frequency of experimentation.

[交互式图表：overhead-callouts.html](https://haoailab.com/blogs/hlse/anim/overhead-callouts/overhead-callouts.html?case=nemotron-warm&v=6)

***Figure 1.** Overhead analysis of an experimentation timeline on Nemotron Super 120B (nvfp4) with 4× GB200.*

Second, **code change at production time is either too narrow in scope or too risky to apply to a running system.**

An obvious way to support performance tuning in production time is to build such logic directly into the inference engine. For example, if a system wants to dynamically choose the correct P/D ratio by observing traffic changes (e.g. Together’s TKCC and Evolving Infra), developers can first implement a narrow tuning logic into the engine, and let an agent or operator adjust preset knobs while observing the live traffic.

However, extending this approach to the full stack by exposing every complex policy (e.g. replacing a GPU kernel, scheduling policy, or KV cache memory layout) through hand-built hooks is expensive to build and maintain (even with the help of a coding agent). In addition, pre-built interfaces can only cover optimizations engineers anticipated in advance. This restricts what the agent can improve during runtime.

Another possibility is to support unrestricted code modification within a running engine and just let agents change it during runtime. It is technically possible in vLLM to use Python’s dynamic execution (such as Python’s built-in `exec` or monkey-patching) to dynamically load native code within a live worker without pre-built hooks. This way, suppose an agent observes the traffic and figures out a better implementation of a GPU kernel, it can hot-swap the code and apply the optimization immediately.

However, doing this naively without proper safeguards can easily crash production servers or, even worse, introduce silent bugs that degrade production traffic without notice. For example, a faulty kernel patch that triggers an illegal GPU memory access can crash a worker, or a buggy kernel can read the wrong KV cache entries, making the engine keep streaming corrupted outputs without raising an error. Rolling back such a bad change is also hard. The agent will need to identify the affected entries (which might already be hard to identify) and recompute or restore these entries. This kind of rollback can take more time and resources than restarting the system. Existing systems such as RSInfer[8][8] RSInfer: Re-architecting LLM Serving Engines for Fast, Safe, and Accountable Self-ImprovementTianyuan Wu et al. · arXiv:2612.05815 · 2026[Open source ↗](https://arxiv.org/abs/2612.05815) do not target this online case, because serving live traffic adds active client connections, in-flight requests, and worker crashes that cannot simply wait for an idle engine or a restart.

[交互式图表：index.html](https://haoailab.com/blogs/hlse/draft/knobs-or-patching/index.html)

***Figure 2.** Reliability vs. flexibility in production: preset tuning knobs (left) only reach components with prebuilt hooks, whereas unrestricted live patching (right) lets a faulty kernel corrupt live KV-cache entries that keep poisoning decode output even after code rollback.*

In short, existing systems cannot combine fast, full-stack edits with uninterrupted live serving. What we need is a serving engine that applies code changes in seconds, catches or isolates bad edits before they affect live outputs, and rolls back cleanly without dropping active requests.

This motivates us to design HLSE.

[交互式图表：quadrant.html](https://haoailab.com/blogs/hlse/anim/quadrant/quadrant.html?v=3)

***Figure 3.** What agents can change (preset knobs vs. full stack) and where they test it (separate test environment vs. live production traffic). Hover or click any system to inspect details.*

## Overview of HLSE[#](#overview-of-hlse)

We realized that all of these limitations come from the same root cause: defining a clear boundary between state and code is hard, so today’s engines leave that boundary implicit.1Note 1For vLLM and SGLang, keeping everything inside one worker process and one CUDA context is convenient for development, because engineers can ship new models and features without tracking state ownership or cross-component dependencies. The tradeoff is that there are no explicit rules for who owns each piece of state or when it can change, so replacing code either forces a restart or risks corrupting what stays behind.

To make this boundary explicit, HLSE splits the serving engine into three layers:

- **Persistent state (data plane):** long-lived state that must survive code updates, including model weights, committed KV caches, and active client connections and request records.
- **Verified core:** a small set of safety-critical control logic that enforces serving invariants, including request lifecycle transitions, KV-cache ownership, batch admission, and distributed commit coordination.
- **Swappable plugins (control plane):** mutable serving logic that agents freely rewrite, including schedulers, request handlers, model runners, and GPU kernels.

HLSE builds and protects this boundary in three steps:

- **Separate mutable logic from long-lived state with explicit ownership.** This makes hot-swapping fast and crash rollback clean, without contaminating the persistent state.
- **Protect shared state with a small formally verified core.** Because swappable code can still introduce logic bugs, the core enforces critical invariants that plugins cannot violate.
- **Shadow-validate new code and swap it safely under live traffic.** Because formal verification cannot cover every GPU kernel or live cutover timing, HLSE tests candidates in isolation first and rolls them out gradually at safe boundaries so production serving keeps flowing.

Below, we expand these three steps to show how our architecture evolves.

## P1. Separate Mutable Logic from Long-Lived State with Explicit Ownership[#](#p1-separate-mutable-logic-from-long-lived-state-with-explicit-ownership)

First, HLSE separates the control plane from the data plane such that mutable code does not own persistent states. Persistent states such as model weights, KV caches, and active requests can survive code crashing and be quickly reused by renewed logic components.2Note 2In fact, HLSE borrows the concept of **[“microkernel architecture”](https://en.wikipedia.org/wiki/Microkernel) from the OS community.** The principle is to separate things by their lifecycle and criticality to the system.

**Control plane.** The control plane contains logics such as schedulers, request handlers, and model runners. Each logic is in a separate **plugin**, a replaceable component that can be hot-swapped when an agent proposes a change.

When an agent changes the scheduler code, HLSE installs the updated plugin at the next scheduling step. The new policy takes effect while active requests retain their progress and model weights stay in GPU memory. Usually, the policy takes effect within a second.3Note 3If it affects multiple ranks, we apply an algorithm similar to [two-phase commit (2PC)](https://en.wikipedia.org/wiki/Two-phase_commit_protocol) to ensure consistency between different ranks.

**Data plane.** The data plane holds the persistent states that must outlive an engine worker. In the data plane, a **leader daemon** keeps metadata in CPU memory, such as client connections and active request tokens. If an engine crashes, the daemon uses the persistent request records to resume the request on a replacement engine and continue streaming tokens over the same client connection. On each GPU node, a **storage server** retains model weights and KV caches outside any worker GPU context, so workers can be hot-swapped or restarted without reloading GPU memory.

How the Storage Server stays outside any CUDA context (CUDA VMM & Transfer Server)

**CUDA context isolation.** In standard CUDA applications, device allocations belong to the CUDA context of the process that created them. If a buggy candidate kernel triggers a sticky CUDA error (such as an illegal memory access or a device-side assert), that context is permanently poisoned; restarting the process or shutting down a worker during an upgrade destroys every weight and KV-cache buffer inside it.

CUDA provides **CUDA Virtual Memory Management (VMM)**, which turns GPU memory into file descriptors that can be exported and mapped by other processes without being bound to the CUDA context that created them. In HLSE, the storage server retains those VMM handles without initializing a CUDA context. When a control-plane worker fails, its replacement requests the file descriptors from the storage server and reattaches them directly.

**Decoupling transfers from storage.** Retaining VMM handles without a CUDA context keeps the storage server resilient, yet a cluster still needs active CUDA contexts to allocate new device slabs, register host buffers, and execute cross-GPU or cross-node copies (over copy engines, NVLink, NIXL, or Mooncake). Hosting that copy context directly inside the storage server would re-couple it to driver stalls, transfer bugs, or RDMA transport crashes — any fatal copy fault would terminate the node daemon and drop retained handles and open client connections. HLSE instead delegates all device allocations and data transfers to a disposable **transfer server** child process that runs strictly on copy engines and NICs. If a transfer fails, only the child process restarts while the storage server and all physical allocations remain intact.

[交互式图表：index.html](https://haoailab.com/blogs/hlse/draft/two-planes/index.html?v=2)

***Figure 4.** Architectural separation in HLSE (P1). Persistent state lives in the data plane (the leader daemon holding open sockets and request state, and the storage server retaining physical GPU memory handles), while control-plane plugins swap via two-phase commit in under a second without touching weights, KV slabs, or live client streams.*

**Memory ownership and permission.** To ensure a faulty worker never overwrites committed state in place, HLSE adopts Rust’s **ownership model** to track each state and enforce strict access permissions across the stack. On the control plane, each engine owns a private workspace such that ephemeral GPU memory (CUDA Graphs, activations, and kernel scratch) shares the same lifetime as the worker. On the data plane, weights and committed KV caches stay read-only and are managed by the Storage Server.

Hardware-enforced read-only weights, dual-arena KV cache, and guard pages

*Model weights.* HLSE treats model weights as static, read-only memory. When a worker maps shared weights into its address space via CUDA VMM, it sets their page permissions to read-only using `cuMemSetAccess (CU_MEM_ACCESS_FLAGS_PROT_READ)`. Because the GPU MMU enforces protection directly (the GPU equivalent of POSIX `mprotect(..., PROT_READ)`), any buggy kernel that attempts to modify weights immediately triggers a hardware fault (`CUDA_ERROR_ILLEGAL_ADDRESS`) inside its own CUDA context, leaving the underlying HBM untouched for every other process.

*KV cache.* KV cache grows and shrinks on every decode iteration, yet a faulty kernel must never corrupt previously computed KV blocks. Flipping page permissions with `cuMemSetAccess` on the hot path is too slow and invalidates captured CUDA graphs.

HLSE solves both constraints by partitioning the KV cache into an *immutable arena* and a *mutable arena* inside a single GPU virtual address space. New KV entries are written into the private mutable arena, which holds only the uncommitted tail below the next block boundary. Once an active block fills up (or hits a checkpoint boundary for recurrent/SSM layers), HLSE promotes it via **copy-on-publish**: a small, trusted copy kernel copies the completed block into the immutable arena and updates the block table so subsequent steps read it from the immutable arena. Between the two arenas sits an unmapped *guard page* so any kernel that accidentally reads or writes past either boundary hits a hardware fault (`CUDA_ERROR_ILLEGAL_ADDRESS`) instead of silently corrupting outputs.

This separation makes rollback fast and exact. If a newly promoted kernel crashes or degrades outputs mid-generation, every block in the immutable arena is guaranteed clean by hardware: HLSE discards the worker's mutable arena and repoints the block table back to the immutable blocks.

[交互式图表：index.html](https://haoailab.com/blogs/hlse/draft/guard-page/index.html)

***Figure 5.** Hardware read-only dual-arena protection (P1). Active steps write exclusively into private `kv_rw` before stream-ordered publication into hardware `PROT_READ` `kv_ro`. Stray TMA accesses hit the unmapped `GuardPage` (`TRAP #700`) instead of silently reading neighbor KV, and illegal writes to shared prefix blocks bounce off `PROT_READ`.*

With explicit memory ownership and lifetime, rollback becomes clean without tracking down which KV entries were corrupted. Suppose a newly promoted GPU kernel crashes mid-generation. HLSE can simply kill that worker process, drop its uncommitted workspace, and hand the unfinished request to a healthy worker (or a standby worker).4Note 4The daemon keeps a write-ahead log (WAL) so request metadata and information are easy to recover.

Separating state from code makes hot-swapping fast and crash recovery clean, but it does not stop a buggy plugin from violating core serving invariants.

## P2: Protect Shared State with a Formally Verified Core[#](#p2-protect-shared-state-with-a-formally-verified-core)

Because HLSE allows agents to modify code across the serving stack, it must prevent arbitrary plugin changes from breaking critical invariants and leaving system state unsound.

HLSE therefore introduces a formally verified **core** that consolidates safety-critical logic in both control-plane and data-plane, and enforces these invariants by construction. The core handles request lifecycle transitions, KV-cache ownership, batch admission, and distributed commit coordination.5Note 5Its implementation is verified using Verus for local state invariants and TLA+ (checked with TLAPS) for distributed coordination protocols. Note that agents can still modify the core — just like plugins, core updates are applied through hot-swapping. Changing the core, however, adds higher overhead because it requires re-running full formal verification before the updated core takes effect.

For example, a scheduler plugin can propose which requests run next, but it cannot directly dispatch or commit the batch. Instead, the core inspects the proposed batch, checking that the requests fit within the token budget and that every request with unfinished work stays on its current worker group. If these checks pass, the core authorizes the batch to run, and commits the generated tokens only after all required ranks finish and the corresponding request state transition is recorded.

## P3: Test New Code First, and Isolate It If It Breaks[#](#p3-test-new-code-first-and-isolate-it-if-it-breaks)

Formal verification cannot cover all logic in the serving stack. Some components depend on semantic and numerical correctness, such as optimized attention and matmul kernels. This limitation is especially important for GPU device code, because device code runs natively on the accelerator and cannot be contained inside a software sandbox (such as WebAssembly). A faulty kernel can therefore corrupt GPU memory, crash the device runtime, or silently produce wrong outputs.

**Shadow Validator.** HLSE introduces a **shadow validator**, a process that checks candidate changes under isolation before promoting into production. The shadow validator runs each candidate in an isolated process with dedicated writable memory, monitors it for runtime faults (such as illegal memory accesses or hangs), and compares its outputs against the production reference.

For example, a faulty GPU kernel can read the wrong KV-cache entry and still finish without raising an error. When such a kernel enters the shadow validator, HLSE replays mirrored live traffic through it and compares its outputs with the production reference. If the candidate completes multiple iterations without error and its outputs match within numerical tolerance, it passes quarantine and is promoted to serve live traffic.

[交互式图表：index.html](https://haoailab.com/blogs/hlse/draft/shadow-validator/index.html)

***Figure 6.** Shadow Validator isolation boundary (P3). Mirrored live traffic evaluates a new kernel candidate against read-only VMM weights and KV with private writable scratch memory. (a) Because the output logit of the new version diverges too much, it is refused by the shadow validator; (b) the other kernel stays within the error limit with better performance, and therefore is promoted.*

Through formal verification and shadow validation, HLSE combines provable guarantees for critical control logic with empirical checks that stop faulty kernels from bringing down the system.

**Safe-boundary cutover and gradual rollout.** Even after formal verification and shadow validation, a promoted change can still misbehave under unseen live traffic, and swapping abruptly mid-flight can disrupt production serving.

The clean state/code boundaries let HLSE apply each change at a safe boundary or roll it out gradually without hurting service quality. Instead of switching all traffic at once, HLSE sends a small slice of requests to the new version while the old version keeps serving the rest, and shifts cluster-wide policies (such as P/D ratios) gradually so active requests keep flowing. If latency climbs or errors appear, HLSE falls back to the old version right away. In addition, HLSE keeps a standby worker ready so a crashed engine can be replaced in place without incurring cold initialization overhead.

[交互式图表：index.html](https://haoailab.com/blogs/hlse/draft/failure-recovery/index.html)

***Figure 7.** Unit of rollback and nested failure boundaries on an HLSE node (Rings 1–5). Click or hover any ring to inspect its blast radius and recovery path; Ring 4 demonstrates Worker A crashing while Standby Worker B attaches zero-copy to untouched `kv_ro` prefixes and replays only the short uncommitted tail from host-RAM `Wal` on the same client connections.*

### Putting it together: Evolve HLSE at Production Time[#](#putting-it-together-evolve-hlse-at-production-time)

Together, these three steps let HLSE apply live updates across control logic, GPU kernels, and cluster topology without restarting the server or dropping active requests:

***Table 1.** How HLSE’s three pillars combine to keep production serving flowing across live control, kernel, and topology updates.*

[交互式图表：index.html](https://haoailab.com/blogs/hlse/draft/expert-reshard/index.html)

***Figure 8.** Demonstration of live parallelism resharding and EPLB on DeepSeek-V4.1-Flash across 4 GPUs.*

## HLSE Evaluation[#](#hlse-evaluation)

We evaluate HLSE across static workloads and live traffic to show that agents have the flexibility to do code changes and make the inference engine better.

### 1. Static workload[#](#1-static-workload)

**Setup.** We spawned an agent swarm to optimize four open models from scratch (Qwen3.6-35B-A3B, DeepSeek-V4.1-Flash, Qwen3.8-Flash-Next, Amazon Ergo), and iterate on their serving performance directly against a single live HLSE server.

**Result.** HLSE wins by 1.11× to 1.43× across all measured concurrency points across all four models, forming the throughput-interactivity Pareto frontier. Most of the gain comes from (1) cutting GPU kernel launch and layout overhead, (2) overlapping kernels with PDL and removing collective barriers, (3) matching kernel dispatch to real traffic, and (4) stacking low-level memory and instruction cleanups.

[交互式图表：pareto.html](https://haoailab.com/blogs/hlse/anim/pareto/pareto.html?v=2)

***Figure 9.** GB200 decode Pareto frontiers across four frontier open models (per-user tok/s vs. per-GPU tok/s from c1 through c64, 1,800 MHz locked SM clocks, 128K cached prefix + 4K suffix → 8K greedy decode). HLSE outperforms vLLM 0.34.0 and SGLang at all 20/20 measured concurrency points. We benchmarked HLSE against vLLM/SGLang on NVIDIA GB200 GPUs with SM clocks locked at 1,800 MHz under a fixed protocol: 128K-token prompts (124K cached prefix plus 4K unique suffix), 8K greedy output tokens, fixed accept length (DeepInfer-aligned 1 bonus + 3 proposals × 0.75 = 3.25; for Amazon Ergo, 3.0), and concurrencies {1, 8, 16, 32, 64}.*

| Model & Configuration | Baseline | c1 tok/s/user | Mid Concurrency tok/s/GPU | c64 tok/s/GPU | Speedup c1–c64 |
|---|---|---|---|---|---|
| Qwen3.6-35B-A3B BF16 · TP4 · 3 MTP drafts · τ=3.25 | vLLM 0.34.0 | 1,190.9 (1.43×) vs. 832.4 | 3,078.4 (1.13×) c32 vs. 2,714.4 | 4,134.1 (1.17×) vs. 3,531.9 | 1.13×–1.43× |
| DeepSeek-V4.1-Flash TP4 · 3 DSpark drafts · τ=3.25 | vLLM 0.34.0 | 819.2 (1.34×) vs. 612.2 | 2,452.1 (1.15×) c32 vs. 2,130.8 | 3,506.8 (1.11×) vs. 3,161.5 | 1.11×–1.40× |
| Qwen3.8-Flash-Next NVFP4 · TP8 (2 trays) · 3 MTP drafts · τ=3.25 | vLLM 0.34.0 | 627.7 (1.38×) vs. 456.3 | 1,320.1 (1.25×) c32 vs. 1,059.5 | 1,914.8 (1.12×) vs. 1,715.8 | 1.11×–1.38× |
| Amazon Ergo MXFP4 · TEP8 (2 trays) · 7 DSpark drafts · τ=3.0 | SGLang | 329.6 (1.27×) vs. 259.0 | 363.2 (1.18×) c16 vs. 306.7 | 765.8 (1.14×) vs. 669.1 | 1.14×–1.27× |

Table 2.

### 2. Live Tuning[#](#2-live-tuning)

We test live tuning in two settings: first, whether HLSE can reshape a live cluster’s topology and P/D ratio without disrupting active traffic; second, whether an agent can autonomously adapt the engine when production workloads shift.

**Live cluster resharding and P/D configuration switching.** Because weights and committed KV caches stay resident in the Storage Server, HLSE can change parallelism layouts and replica roles on the fly without draining or restarting workers. We serve Qwen3.6-35B-A3B (BF16) across 8× GB200 hosts at 64 concurrent decode requests, and ran 24 consecutive live updates over ~20 minutes. These live updates include hot-swapping kernels, reshaping parallelism across different settings, and flipping P/D ratios (e.g. 1P3D → 2P2D → 3P1D).

All live updates completed without client errors or faulty token output. As shown in Figure 10, the decode throughput also transitioned smoothly without sudden spikes or bumps. P/D role flips finished in under a second with minimal impact on output token throughput — in the worst-case scenario, the pause across the full 24-update sequence was ~800 ms (757.5 ms measured), with P99 measured at 29.5 ms.

[交互式图表：live-tuning.html](https://haoailab.com/blogs/hlse/anim/live-tuning/live-tuning.html?view=updates&v=2)

***Figure 10.** Live updates on 8× NVIDIA GB200 serving Qwen3.6-35B-A3B (BF16) at 64 concurrent decode requests over 22.5 minutes, spanning kernel hot-swaps, parallelism resharding (TP8, TEP8, 2×TP4, 4×TP2, DP8), and P/D ratio flips (1P3D, 2P2D, 3P1D). All 24 live update transitions finish with 0 client errors and a 757.5 ms worst-case pause.*

**Autonomous live tuning under shifting workloads.** Next, we let an agent tune `Qwen3.6-35B-A3B` (BF16) live on a 4× 4-GB200 cluster as traffic shifts across three workloads that no single static configuration serves well:

- **W1:** Synchronous RL rollouts
- **W2:** Multimodal desktop GUI agents
- **W3:** Interactive IDE code completion with heavy background RAG

To mimic production traffic, we shift workloads at fixed intervals. These workloads are chosen such that no single static configuration can optimally serve all of them.

**Results.** Across all three workloads, the agent cut RL rollout wave makespan by 53.6% (W1), boosted GUI-agent throughput by 15.0% with 38% faster P95 TTFT (W2), and raised interactive IDE foreground SLA with >5× lower tail latency (W3). Across 777k serving requests, it shipped 13 accepted live updates (plus safe rollbacks), without failed requests or output stalls (Table 3).

- *W1 (RL Rollouts):* HLSE achieves over 2× faster RL rollout waves. The agent observed a straggler tail stalling synchronous waves, turned on multi-token prediction (trying deeper drafting and cleanly rolling back), and packed dense small-batch decode graphs to cut wave makespan by more than half.
- *W2 (GUI Agents):* HLSE achieves a 15% throughput increase and 38% faster P95 TTFT. Catching screenshot prefills stalling active decode, the agent rolled back a dead-end copy-budget tweak and wrote a custom paced-admission scheduler from scratch, tuning its burst cadence live until throughput and first-token latency both jumped.
- *W3 (IDE + Background RAG):* HLSE achieves 24× higher foreground SLA and >5× lower tail latency. Seeing interactive IDE completions crushed by heavy background RAG, the agent hot-plugged its own SLA and stall probes, wrote a priority scheduler with background preemption, tightened prefill caps, and dropped unneeded background checkpoints. That pulled P95 TTFT cleanly under target and slashed interactive tail latency more than 5× without dropping a single request.

***Table 3.** Autonomous live-tuning results on 16 NVIDIA GB200 GPUs serving Qwen3.6-35B-A3B (BF16) with HLSE. Each metric is measured over a 60-second steady-state window (W1: complete waves). Live updates count accepted non-rollback updates; failed requests cover the full run, and 1 s intervals with no output cover the tuning stage.*

[交互式图表：index.html](https://haoailab.com/blogs/hlse/anim/workloads/index.html?v=2)

***Figure 11.** Autonomous live tuning of one running HLSE engine across three workloads on 16× GB200 (777,056 requests, 0 failed).*

### 3. Self-Optimization Loop in Production: A Model Optimizing Its Own Live Engine[#](#3-self-optimization-loop-in-production-a-model-optimizing-its-own-live-engine)

To demonstrate our ability to perform live optimization, we show a use case where **a model optimizes the serving engine that runs its own token generation.** Every kernel speedup it discovers is hot-swapped into HLSE immediately, accelerating its own next token generation without restarting the server or relying on an external model.

**Setup.** We deploy HLSE serving DeepSeek-V4.1-Flash (TP4, thinking mode, 1M context, native K=5 DSpark speculative drafting enabled) on 4× NVIDIA GB200 GPUs. We point a multi-agent coding swarm at that server as its sole live token API. Over a 90-minute live window, the swarm continuously profiles, rewrites, and hot-updates its own CUDA kernels and execution graph.

**Result.** Over the 90-minute optimization window, the swarm raises decode throughput by 1.39×–1.79× across different concurrency bands.

The agent swarm proposed 46 code changes and landed 28 live hot-updates into the engine, roughly one every 3.2 minutes. During this process, HLSE hot-reload accepted every validated change and prevented the server from restarting. No requests were dropped. HLSE’s Shadow Validator intercepted and blocked 18 faulty candidates before cutover, catching numerical logit drift (up to 0.685 nats max), sandboxed GPU faults, and invalid graph captures without exposing live traffic or corrupting committed KV cache.

**Trace Analysis.** Inspecting the 28 promoted updates shows three stages of Blackwell SM100 systems engineering:

- **Removing wave tails, MoE fallbacks, and launch serialization.** The model noticed that multi-request batches were slipping off the fast fused path into six separate kernels, leaving GPU cores sitting idle between launches. It raised the batch cutoff, balanced work evenly across the GPU, and overlapped back-to-back kernels. High-batch throughput jumped 24.6%, and single-request speed jumped 29.5%.
- **Replacing spilling Triton attention and removing AllReduce staging.** Profiling then showed the Triton draft-attention kernel was running out of fast registers and spilling to slow memory. The model wrote a native Blackwell CUDA kernel from scratch with zero spills, giving the biggest single jump (+26.9% at BS=4+). It also cut redundant memory copies when GPUs sync results.
- **Pre-swizzling FP8 scales and scaling to 330K context.** Finally, it removed extra data-reformatting passes and added a lightweight index over long prompts so attention reads 8× less memory past 300K tokens. That held speed at 1.79× (BS=4+) and 1.39× (BS=1) even as contexts grew long.

[交互式图表：index.html](https://haoailab.com/blogs/hlse/anim/cover-climb/index.html?v=8&dev=0&static=1)

***Figure 12a.** DeepSeek-V4.1-Flash optimizing its own live HLSE serving engine over 90 minutes on 4× NVIDIA GB200 (`TP4`, `1M` context, native `K=5` DSpark). Each step is one of 28 accepted live updates with zero restarts; crosses mark the 18 faulty candidates refused before cutover. Total decode throughput at `BS=4+` climbs from 1,037 to 1,855 tok/s (1.79×), while `BS=1`–`3` rise 1.39×–1.53×. Hover or click any step to inspect its change.*

[交互式图表：index.html](https://haoailab.com/blogs/hlse/anim/gpu-gains/index.html?v=1)

***Figure 12b.** Six hardware optimizations authored by DeepSeek-V4.1-Flash during the 90-minute live loop, shown before and after on the same clock.*

## The Dawn of Inference RSI[#](#the-dawn-of-inference-rsi)

Following the bitter lesson[9][9] The Bitter LessonRich Sutton · Essay · March 2019[Open source ↗](https://www.cs.utexas.edu/~eunsol/courses/data/bitter_lesson.pdf), we expect much of today’s human-implemented logic and structure to be superseded by stronger agents. The future of inference optimization will be shaped by inference engine architectures that let agents freely rewrite, correctly verify, and deploy any part of the stack under live traffic, without risking persistent state or service continuity.

We think HLSE is our step toward that architecture. We hope HLSE can influence the future design of LLM serving engines such as vLLM and SGLang, and we are working with those communities to explore how HLSE can fit into mainstream production stacks.

## References[#](#references)

[1] SGLang Team. *Agent-Assisted SGLang Development: An Initial Exploration.* LMSYS Blog, July 2026. [https://www.lmsys.org/blog/2026-07-02-agent-assisted-sglang-development](https://www.lmsys.org/blog/2026-07-02-agent-assisted-sglang-development)

[2] Inferact, Reflection, and NVIDIA. *Serving Reflection Beam on vLLM from Day 0.* vLLM Blog, October 2026. [https://vllm.ai/blog/2026-10-16-reflection-beam](https://vllm.ai/blog/2026-10-16-reflection-beam)

[3] Benjamin Chislett. *Hyper Optimizing Kimi K3 in vLLM: Moving Fast and Responsibly.* vLLM Blog, October 2026. [https://vllm.ai/blog/2026-10-16-kimi-k3-megakernel](https://vllm.ai/blog/2026-10-16-kimi-k3-megakernel)

[4] Zhen Xu, Jingyu Liu, Zongze Li, Tahseen Rabbani, and Ce Zhang. *SEIS: Self-Evolving Inference Systems.* arXiv:2610.04646, 2026. [https://arxiv.org/abs/2610.04646](https://arxiv.org/abs/2610.04646)

[5] Jesse Cai, Huimin Zeng, Yuxuan Lu, Dakuo Wang, and Kai-Wei Chang. *InferenceForge: Agents Optimizing Agentic Serving.* Agent Economics, November 2026. [https://agenteconomics.org/posts/inference-forge](https://agenteconomics.org/posts/inference-forge)

[6] Youhe Jiang et al. *Autopoiesis: A Self-Evolving System Paradigm for LLM Serving Under Runtime Dynamics.* arXiv:2604.07144, 2026. [https://arxiv.org/abs/2604.07144](https://arxiv.org/abs/2604.07144)

[7] Luping Wang et al. *Herschel: Continuous Optimization of Production LLM Inference through On-Demand Profiling.* arXiv:2609.40247, 2026. [https://arxiv.org/abs/2609.40247](https://arxiv.org/abs/2609.40247)

[8] Tianyuan Wu et al. *RSInfer: Re-architecting LLM Serving Engines for Fast, Safe, and Accountable Self-Improvement.* arXiv:2612.05815, 2026. [https://arxiv.org/abs/2612.05815](https://arxiv.org/abs/2612.05815)

[9] Rich Sutton. *The Bitter Lesson.* [https://www.cs.utexas.edu/~eunsol/courses/data/bitter_lesson.pdf](https://www.cs.utexas.edu/~eunsol/courses/data/bitter_lesson.pdf)

## Acknowledgements[#](#acknowledgements)

We are extremely grateful to the [vLLM project](https://vllm.ai/), [NVIDIA](https://www.nvidia.com/en-us/) and [MBZUAI](https://mbzuai.ac.ae/) for their continued sponsorship and support.

## Citation[#](#citation)

```
@misc{hlse2026blog,
  title        = {{HLSE}: Humanity's Last Serving Engine},
  author       = {{Hao AI Lab}},
  year         = {2026},
  month        = dec,
  howpublished = {Hao AI Lab Blog},
  url          = {https://haoailab.com/blogs/hlse/}
}

@software{hlse2026code,
  title        = {{HLSE}: Humanity's Last Serving Engine},
  author       = {{Hao AI Lab}},
  year         = {2026},
  month        = dec,
  url          = {https://github.com/hao-ai-lab/hlse}
}
```
