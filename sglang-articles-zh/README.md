# SGLang 技术博客中文翻译

收录 LMSYS 博客的 SGLang 及其生态（slime / Miles / SGLang-Diffusion / SGLang-Jax）技术文章。

[历史进度记录](_PROGRESS.md)。

语料来源说明：LMSYS 博客是 SGLang 官方文档站（docs.sglang.ai）同步博客内容的权威来源；新官方博客 blog.sglang.io 上线前的全部技术博文均发布于 lmsys.org。

<!-- BEGIN GENERATED INDEX -->

> 原文归档 **133** 份 · 中文 **125** 份 · 待译 **8** 份 · [翻译规范](../TRANSLATION_GUIDE_SGLANG.md) · [原文目录](../sglang-articles)

## 归档目录

| 日期 | 标题 | 归档入口 | 状态 |
|---|---|---|---|
| 2026-12-16 | Efficient GLM-5.3-Flash-MXFP4 Serving on H200: Turning Memory Savings into Throughput | [原文归档](../sglang-articles/2026-12-16-glm53-mxfp4-h200.md) | 待译 |
| 2026-12-11 | Generative Retrieval in SGLang: Production-Scale Constrained Beam Search | [原文归档](../sglang-articles/2026-12-11-sglang-generative-retrieval.md) | 待译 |
| 2026-12-08 | Qwen3.8-Flash-Next on AMD Instinct™ MI355X: Fast Serving and Optimization with SGLang | [原文归档](../sglang-articles/2026-12-08-qwen38-flash-next-mi355x.md) | 待译 |
| 2026-12-04 | SGLang v1.0 正式发布 | [中文](2026-12-04-sglang-v1.md) · [原文归档](../sglang-articles/2026-12-04-sglang-v1.md) · [出处](<https://lmsys.org/blog/2026-12-04-sglang-v1/>) | 译文 |
| 2026-12-02 | Paged Experts：在 SGLang 中服务超出 GPU 显存容量的 MoE 模型 | [中文](2026-12-02-paged-experts.md) · [原文归档](../sglang-articles/2026-12-02-paged-experts.md) · [出处](<https://lmsys.org/blog/2026-12-02-paged-experts/>) | 译文 |
| 2026-12-01 | SGLang 与 Miles 为 Amazon Ergo 提供 Day-0 支持 | [中文](2026-12-01-amazon-ergo.md) · [原文归档](../sglang-articles/2026-12-01-amazon-ergo.md) · [出处](<https://lmsys.org/blog/2026-12-01-amazon-ergo/>) | 译文 |
| 2026-11-30 | SGLang 中的安全监控：Reflection 的 AI 安全工具带来激活监控器与逐 token 内容分类 | [中文](2026-11-30-project-iris.md) · [原文归档](../sglang-articles/2026-11-30-project-iris.md) · [出处](<https://lmsys.org/blog/2026-11-30-project-iris/>) | 译文 |
| 2026-11-27 | SGLang 把 Intel Xeon CPU 与 Intel GPU 作为一等平台：执行路径与低精度推理 | [中文](2026-11-27-sglang-intel.md) · [原文归档](../sglang-articles/2026-11-27-sglang-intel.md) · [出处](<https://lmsys.org/blog/2026-11-27-sglang-intel/>) | 译文 |
| 2026-11-23 | 逼近解码极限：ERNIE 5.5 Flash 在 SGLang 上达到 1074 tokens/s | [中文](2026-11-23-ernie55-flash-low-latency.md) · [原文归档](../sglang-articles/2026-11-23-ernie55-flash-low-latency.md) · [出处](<https://lmsys.org/blog/2026-11-23-ernie55-flash-low-latency/>) | 译文 |
| 2026-11-23 | 真在线策略 RL：用 SGLang 与 Miles 实现位级精确的推演与训练 | [中文](2026-11-23-miles-true-on-policy.md) · [原文归档](../sglang-articles/2026-11-23-miles-true-on-policy.md) · [出处](<https://lmsys.org/blog/2026-11-23-miles-true-on-policy/>) | 译文 |
| 2026-11-19 | 在 H20-3e 上优化 DeepSeek-V4.1-Flash 的 PD 与共置推理服务 | [中文](2026-11-19-deepseek-v41-h20.md) · [原文归档](../sglang-articles/2026-11-19-deepseek-v41-h20.md) · [出处](<https://lmsys.org/blog/2026-11-19-deepseek-v41-h20/>) | 译文 |
| 2026-11-18 | SGLang 中的 Humming：面向高效 MoE 推理服务的灵活低比特算子 | [中文](2026-11-18-humming-sglang.md) · [原文归档](../sglang-articles/2026-11-18-humming-sglang.md) · [出处](<https://lmsys.org/blog/2026-11-18-humming-sglang/>) | 译文 |
| 2026-11-17 | SGLang Summit 2026 回顾：共建开放 AI 基础设施 | [中文](2026-11-17-sglang-summit-recap.md) · [原文归档](../sglang-articles/2026-11-17-sglang-summit-recap.md) · [出处](<https://lmsys.org/blog/2026-11-17-sglang-summit-recap/>) | 译文 |
| 2026-11-13 | RadixArk Miles 在 NVIDIA Vera CPU 上跑智能体化 RL 训练：更快的沙箱，更快的训练 | [中文](2026-11-13-miles-vera-sandboxes.md) · [原文归档](../sglang-articles/2026-11-13-miles-vera-sandboxes.md) · [出处](<https://lmsys.org/blog/2026-11-13-miles-vera-sandboxes/>) | 译文 |
| 2026-11-13 | SGLang 与 NVIDIA NIM：共同推进企业级推理 | [中文](2026-11-13-sglang-nvidia-nim.md) · [原文归档](../sglang-articles/2026-11-13-sglang-nvidia-nim.md) · [出处](<https://lmsys.org/blog/2026-11-13-sglang-nvidia-nim/>) | 译文 |
| 2026-11-12 | LMSYS Org 携手 NVIDIA、AMD、Intel、Google、Meta、Thinking Machines Lab、Cloudflare、Modal 与 RadixArk 发起 SGLang 联盟，推动开源 AI 推理发展 | [中文](2026-11-12-sglang-consortium.md) · [原文归档](../sglang-articles/2026-11-12-sglang-consortium.md) · [出处](<https://lmsys.org/blog/2026-11-12-sglang-consortium/>) | 译文 |
| 2026-11-11 | Muse Spark Open Ultrafast：突破每秒 1,000 token | [中文](2026-11-05-muse-spark-open-ultrafast.md) · [原文归档](../sglang-articles/2026-11-05-muse-spark-open-ultrafast.md) · [出处](<https://lmsys.org/blog/2026-11-05-muse-spark-open-ultrafast/>) | 译文 |
| 2026-11-11 | SGLang 中的统一内存：覆盖每个 token 全生命周期的单一竞技场 | [中文](2026-11-11-unified-memory.md) · [原文归档](../sglang-articles/2026-11-11-unified-memory.md) · [出处](<https://lmsys.org/blog/2026-11-11-unified-memory/>) | 译文 |
| 2026-11-10 | Optimizing DeepSeek-V4.1 on H200 with SGLang PD Disaggregation | [原文归档](../sglang-articles/2026-11-05-deepseek-v41-h200-pd-optimization.md) | 待译 |
| 2026-11-05 | XM-Sparse：用 Netpreme X-Mem™ 推进稀疏注意力的吞吐前沿 | [中文](2026-11-04-xm-sparse.md) · [原文归档](../sglang-articles/2026-11-04-xm-sparse.md) · [出处](<https://lmsys.org/blog/2026-11-04-xm-sparse/>) | 译文 |
| 2026-11-02 | HiCache：跨多种并行策略与分布式推理服务 | [中文](2026-11-02-hicache-distributed-serving.md) · [原文归档](../sglang-articles/2026-11-02-hicache-distributed-serving.md) · [出处](<https://lmsys.org/blog/2026-11-02-hicache-distributed-serving/>) | 译文 |
| 2026-11-01 | 在 H200 上加速 GLM‑5.3‑Flash：高吞吐分离式服务 | [中文](2026-11-01-glm53-h200-pd.md) · [原文归档](../sglang-articles/2026-11-01-glm53-h200-pd.md) · [出处](<https://lmsys.org/blog/2026-11-01-glm53-h200-pd/>) | 译文 |
| 2026-10-29 | 在 MI355X 上用 Miles 训练 SWE 智能体：驯服长尾轨迹与复杂沙箱协同 | [中文](2026-10-22-miles-mi355x-agentic-rl.md) · [原文归档](../sglang-articles/2026-10-22-miles-mi355x-agentic-rl.md) · [出处](<https://lmsys.org/blog/2026-10-22-miles-mi355x-agentic-rl/>) | 译文 |
| 2026-10-26 | SGLang 安全更新：改进请求隔离 | [中文](2026-10-26-cf-security.md) · [原文归档](../sglang-articles/2026-10-26-cf-security.md) · [出处](<https://lmsys.org/blog/2026-10-26-cf-security/>) | 译文 |
| 2026-10-25 | miniTE Technical Report: Stable and Efficient Reinforcement Learning with Native NVFP4 | [原文归档](../sglang-articles/2026-10-25-minite.md) | 待译 |
| 2026-10-24 | 不止于 DeepInfer：SGLang 交付了什么 | [中文](2026-10-24-dsv41-deepinfer.md) · [原文归档](../sglang-articles/2026-10-24-dsv41-deepinfer.md) · [出处](<https://lmsys.org/blog/2026-10-24-dsv41-deepinfer/>) | 译文 |
| 2026-10-22 | SGLang AWS Trainium 插件 Beta 版正式发布 | [中文](2026-10-22-sglang-trainium-beta.md) · [原文归档](../sglang-articles/2026-10-22-sglang-trainium-beta.md) · [出处](<https://lmsys.org/blog/2026-10-22-sglang-trainium-beta/>) | 译文 |
| 2026-10-21 | SGLang 中的弹性专家并行扩展：用 NIXL 扩容在线 MoE 部署 | [中文](2026-10-21-elastic-ep-scaling-nixl.md) · [原文归档](../sglang-articles/2026-10-21-elastic-ep-scaling-nixl.md) · [出处](<https://lmsys.org/blog/2026-10-21-elastic-ep-scaling-nixl/>) | 译文 |
| 2026-10-20 | SGLang-TorchTPU：TPU 上的 PyTorch 原生生产级推理服务 | [中文](2026-10-20-sglang-torchtpu.md) · [原文归档](../sglang-articles/2026-10-20-sglang-torchtpu.md) · [出处](<https://lmsys.org/blog/2026-10-20-sglang-torchtpu/>) | 译文 |
| 2026-10-18 | SGLang 低延迟模式：内核与运行时 | [中文](2026-10-18-sglang-low-latency-mode.md) · [原文归档](../sglang-articles/2026-10-18-sglang-low-latency-mode.md) · [出处](<https://lmsys.org/blog/2026-10-18-sglang-low-latency-mode/>) | 译文 |
| 2026-10-16 | SGLang 支撑 Beam 的生产部署 | [中文](2026-10-16-beam.md) · [原文归档](../sglang-articles/2026-10-16-beam.md) · [出处](<https://lmsys.org/blog/2026-10-16-beam/>) | 译文 |
| 2026-10-15 | SGLang and Miles Add Day-0 Support for Muse Spark Open | [原文归档](../sglang-articles/2026-10-15-meta-muse-spark-open.md) | 待译 |
| 2026-10-15 | SGLang 为 NVIDIA Nemotron 3.5 Super VL 提供 Day-0 支持 | [中文](2026-10-15-nvidia-nemotron-3-5-super-vl.md) · [原文归档](../sglang-articles/2026-10-15-nvidia-nemotron-3-5-super-vl.md) · [出处](<https://lmsys.org/blog/2026-10-15-nvidia-nemotron-3-5-super-vl/>) | 译文 |
| 2026-10-09 | NVIDIA Vera Rubin 上的 SGLang 与 Miles | [中文](2026-10-09-vera-rubin.md) · [原文归档](../sglang-articles/2026-10-09-vera-rubin.md) · [出处](<https://lmsys.org/blog/2026-10-09-vera-rubin/>) | 译文 |
| 2026-09-25 | Scaling JEV-like Decision Models with SGLang | [原文归档](../sglang-articles/2026-09-25-sglang-decision-models.md) | 待译 |
| 2026-09-16 | 用 NVFP4 KV 缓存加速长上下文与智能体化推理 | [中文](2026-09-16-nvfp4-kv-cache.md) · [原文归档](../sglang-articles/2026-09-16-nvfp4-kv-cache.md) · [出处](<https://lmsys.org/blog/2026-09-16-nvfp4-kv-cache/>) | 译文 |
| 2026-09-10 | SGLang 与 Miles 为 DeepSeek-V4.1 提供 Day-0 支持 | [中文](2026-09-10-deepseek-v41.md) · [原文归档](../sglang-articles/2026-09-10-deepseek-v41.md) · [出处](<https://lmsys.org/blog/2026-09-10-deepseek-v41/>) | 译文 |
| 2026-08-29 | Running DeepSeek-V4-Flash and Kimi-K3 on Consumer Hardware with SSD Expert Pack | [原文归档](../sglang-articles/2026-08-29-sglang-ssd-expert-pack.md) | 待译 |
| 2026-08-28 | Infer-forge:围绕 SGLang 的执行框架、循环与图工程 | [中文](2026-08-28-infer-forge-loop-engineering.md) · [原文归档](../sglang-articles/2026-08-28-infer-forge-loop-engineering.md) · [出处](<https://lmsys.org/blog/2026-08-28-infer-forge-loop-engineering/>) | 译文 |
| 2026-08-27 | 8×H200 上的 MiniMax-H3：无损加速 1.95×，SSIM 0.76–0.91 下最高 6.24× | [中文](2026-08-27-minimax-h3-h200.md) · [原文归档](../sglang-articles/2026-08-27-minimax-h3-h200.md) · [出处](<https://lmsys.org/blog/2026-08-27-minimax-h3-h200/>) | 译文 |
| 2026-08-26 | Qwen3.8-Flash-Next：SGLang 的 Day-0 支持 | [中文](2026-08-26-qwen-flash-next.md) · [原文归档](../sglang-articles/2026-08-26-qwen-flash-next.md) · [出处](<https://lmsys.org/blog/2026-08-26-qwen-flash-next/>) | 译文 |
| 2026-08-21 | 追逐批量大小 1 的下限：Ling-3.0-flash 在 Blackwell 上的投机解码 | [中文](2026-08-21-ling3-flash-spec-decode-blackwell.md) · [原文归档](../sglang-articles/2026-08-21-ling3-flash-spec-decode-blackwell.md) · [出处](<https://lmsys.org/blog/2026-08-21-ling3-flash-spec-decode-blackwell/>) | 译文 |
| 2026-08-21 | 快速引擎恢复：基于权重缓存守护进程的 SGLang 亚秒级引擎重启 | [中文](2026-08-21-sglang-fast-recovery.md) · [原文归档](../sglang-articles/2026-08-21-sglang-fast-recovery.md) · [出处](<https://lmsys.org/blog/2026-08-21-sglang-fast-recovery/>) | 译文 |
| 2026-08-20 | Mooncake 赋能 Miles：从碎片化 rollout 数据到高效批量 I/O | [中文](2026-08-20-miles-mooncake-rollout-data-transfer.md) · [原文归档](../sglang-articles/2026-08-20-miles-mooncake-rollout-data-transfer.md) · [出处](<https://lmsys.org/blog/2026-08-20-miles-mooncake-rollout-data-transfer/>) | 译文 |
| 2026-08-19 | 将 DeepSeek-V4-Pro 推理服务推向极限 | [中文](2026-08-19-deepseek-v4-pro-engine-optimization-h20.md) · [原文归档](../sglang-articles/2026-08-19-deepseek-v4-pro-engine-optimization-h20.md) · [出处](<https://lmsys.org/blog/2026-08-19-deepseek-v4-pro-engine-optimization-h20/>) | 译文 |
| 2026-08-18 | Miles v0.1：生产级后训练 | [中文](2026-08-18-miles-v0-1.md) · [原文归档](../sglang-articles/2026-08-18-miles-v0-1.md) · [出处](<https://lmsys.org/blog/2026-08-18-miles-v0-1/>) | 译文 |
| 2026-08-17 | SGLang 中的高级 CUDA 图技术 | [中文](2026-08-17-advanced-cuda-graph.md) · [原文归档](../sglang-articles/2026-08-17-advanced-cuda-graph.md) · [出处](<https://lmsys.org/blog/2026-08-17-advanced-cuda-graph/>) | 译文 |
| 2026-08-12 | SGLang 与 Miles 为 Qwen3.8 提供 Day-0 支持 | [中文](2026-08-12-qwen3-8-day0-support.md) · [原文归档](../sglang-articles/2026-08-12-qwen3-8-day0-support.md) · [出处](<https://lmsys.org/blog/2026-08-12-qwen3-8-day0-support/>) | 译文 |
| 2026-08-11 | SGLang 为 NVIDIA Nemotron 3.5 Lightning 提供 Day-0 支持 | [中文](2026-08-11-nemotron-3-5-lightning.md) · [原文归档](../sglang-articles/2026-08-11-nemotron-3-5-lightning.md) · [出处](<https://lmsys.org/blog/2026-08-11-nemotron-3-5-lightning/>) | 译文 |
| 2026-08-11 | 统一基数树缓存：用一棵树支撑混合模型的前缀缓存 | [中文](2026-08-11-unified-radix-cache.md) · [原文归档](../sglang-articles/2026-08-11-unified-radix-cache.md) · [出处](<https://lmsys.org/blog/2026-08-11-unified-radix-cache/>) | 译文 |
| 2026-08-10 | SGLang 为 Muse Glimmer 提供 Day-0 支持：一款面向本地智能体工作流的多模态模型 | [中文](2026-08-10-meta-muse-glimmer.md) · [原文归档](../sglang-articles/2026-08-10-meta-muse-glimmer.md) · [出处](<https://lmsys.org/blog/2026-08-10-meta-muse-glimmer/>) | 译文 |
| 2026-08-07 | HPC-Ops × SGLang：来自腾讯混元的高性能注意力、Router GEMM 与 MoE 算子 | [中文](2026-08-07-hpc-ops-sglang.md) · [原文归档](../sglang-articles/2026-08-07-hpc-ops-sglang.md) · [出处](<https://lmsys.org/blog/2026-08-07-hpc-ops-sglang/>) | 译文 |
| 2026-08-05 | SGL-Diffusion 中 AR+DiT 的全栈性能优化 | [中文](2026-08-05-glmImage-optimization.md) · [原文归档](../sglang-articles/2026-08-05-glmImage-optimization.md) · [出处](<https://lmsys.org/blog/2026-08-05-glmImage-optimization/>) | 译文 |
| 2026-08-04 | SpecForge v0.3.0：统一分离式与共置投机解码技术栈，并发布全新开放 SpecBundle 草稿模型 | [中文](2026-08-04-specforge-v0-3.md) · [原文归档](../sglang-articles/2026-08-04-specforge-v0-3.md) · [出处](<https://lmsys.org/blog/2026-08-04-specforge-v0-3/>) | 译文 |
| 2026-07-30 | RadixArk 携手 Google，将完整的 SGLang 特性带到 TPU | [中文](2026-07-30-sglang-google-tpu.md) · [原文归档](../sglang-articles/2026-07-30-sglang-google-tpu.md) · [出处](<https://lmsys.org/blog/2026-07-30-sglang-google-tpu/>) | 译文 |
| 2026-07-29 | 迈向 Blackwell 原生的 8-bit 与 4-bit RL：Miles 中的端到端 MXFP8 与 NVFP4 强化学习 | [中文](2026-07-29-mxfp8-nvfp4-rl.md) · [原文归档](../sglang-articles/2026-07-29-mxfp8-nvfp4-rl.md) · [出处](<https://lmsys.org/blog/2026-07-29-mxfp8-nvfp4-rl/>) | 译文 |
| 2026-07-28 | SGLang 迈向更整洁的量化栈 | [中文](2026-07-31-cleaner-quantization-stack.md) · [原文归档](../sglang-articles/2026-07-31-cleaner-quantization-stack.md) · [出处](<https://lmsys.org/blog/2026-07-31-cleaner-quantization-stack/>) | 译文 |
| 2026-07-27 | SGLang 与 Miles 为 Kimi K3 提供 Day-0 支持 | [中文](2026-07-27-kimi-k3-day0-support.md) · [原文归档](../sglang-articles/2026-07-27-kimi-k3-day0-support.md) · [出处](<https://lmsys.org/blog/2026-07-27-kimi-k3-day0-support/>) | 译文 |
| 2026-07-18 | Miles 新增 OPD（在线策略蒸馏）支持 | [中文](2026-07-18-opd-support-in-miles.md) · [原文归档](../sglang-articles/2026-07-18-opd-support-in-miles.md) · [出处](<https://lmsys.org/blog/2026-07-18-opd-support-in-miles/>) | 译文 |
| 2026-07-15 | SGLang 与 Miles 为前沿多模态模型 Inkling 提供 Day-0 支持 | [中文](2026-07-15-inkling-day0-support.md) · [原文归档](../sglang-articles/2026-07-15-inkling-day0-support.md) · [出处](<https://lmsys.org/blog/2026-07-15-inkling-day0-support/>) | 译文 |
| 2026-07-14 | SGLang 服务 GLM5.2 NVFP4 agentic 负载：两周内达到 500 TPS | [中文](2026-07-13-glm52-optimization.md) · [原文归档](../sglang-articles/2026-07-13-glm52-optimization.md) · [出处](<https://lmsys.org/blog/2026-07-13-glm52-optimization/>) | 译文 |
| 2026-07-10 | 借助 Miles 在 AMD Instinct MI355X GPU 上实现 DeepSeek-V4 Flash RL 训练 | [中文](2026-07-10-rocm-miles-dsv4.md) · [原文归档](../sglang-articles/2026-07-10-rocm-miles-dsv4.md) · [出处](<https://lmsys.org/blog/2026-07-10-rocm-miles-dsv4/>) | 译文 |
| 2026-07-08 | Netpreme X-Mem™ MPU 加速 SGLang HiCache | [中文](2026-06-27-netpreme-xmem.md) · [原文归档](../sglang-articles/2026-06-27-netpreme-xmem.md) · [出处](<https://lmsys.org/blog/2026-06-27-netpreme-xmem/>) | 译文 |
| 2026-07-06 | SGLang 中的 DSpark：置信度驱动的可变长度验证投机解码 | [中文](2026-07-06-dspark-sglang.md) · [原文归档](../sglang-articles/2026-07-06-dspark-sglang.md) · [出处](<https://lmsys.org/blog/2026-07-06-dspark-sglang/>) | 译文 |
| 2026-07-02 | Agent 辅助的 SGLang 开发：一次初步探索 | [中文](2026-07-02-agent-assisted-sglang-development.md) · [原文归档](../sglang-articles/2026-07-02-agent-assisted-sglang-development.md) · [出处](<https://lmsys.org/blog/2026-07-02-agent-assisted-sglang-development/>) | 译文 |
| 2026-06-26 | 在 SGLang 中使用 Waterfill 与 LPLB 改进 DeepEP MoE 负载均衡 | [中文](2026-06-26-waterfill-lplb.md) · [原文归档](../sglang-articles/2026-06-26-waterfill-lplb.md) · [出处](<https://lmsys.org/blog/2026-06-26-waterfill-lplb/>) | 译文 |
| 2026-06-17 | 用 SGLang-JAX 在 TPU 上优化 Ling-2.6-1T：以单个 Pallas kernel 将 MoE 数据搬运隐藏在计算之后 | [中文](2026-06-17-ling-2-6-tpu.md) · [原文归档](../sglang-articles/2026-06-17-ling-2-6-tpu.md) · [出处](<https://lmsys.org/blog/2026-06-17-ling-2-6-tpu/>) | 译文 |
| 2026-06-17 | SGLang-Omni 上的 MOSS-TTS Local Transformer v1.5：原生流式 48 kHz 语音推理服务 | [中文](2026-06-17-moss-tts-local-v15.md) · [原文归档](../sglang-articles/2026-06-17-moss-tts-local-v15.md) · [出处](<https://lmsys.org/blog/2026-06-17-moss-tts-local-v15/>) | 译文 |
| 2026-06-15 | 下一代投机解码：DFlash 与 Spec V2 | [中文](2026-06-15-next-generation-speculative-decoding-dflash-v2.md) · [原文归档](../sglang-articles/2026-06-15-next-generation-speculative-decoding-dflash-v2.md) · [出处](<https://lmsys.org/blog/2026-06-15-next-generation-speculative-decoding-dflash-v2/>) | 译文 |
| 2026-06-05 | 不让一个 token 掉队：解密 Miles 中的 Token-In-Token-Out（TITO） | [中文](2026-05-13-no-token-left-behind.md) · [原文归档](../sglang-articles/2026-05-13-no-token-left-behind.md) · [出处](<https://lmsys.org/blog/2026-05-13-no-token-left-behind/>) | 译文 |
| 2026-06-04 | SGLang-Omni 上的 Higgs Audio v3 TTS：为语音智能体提供实时、可控的语音生成 | [中文](2026-06-04-higgs-audio-v3-tts.md) · [原文归档](../sglang-articles/2026-06-04-higgs-audio-v3-tts.md) · [出处](<https://lmsys.org/blog/2026-06-04-higgs-audio-v3-tts/>) | 译文 |
| 2026-06-04 | SGLang 与 Miles 为 NVIDIA Nemotron 3 Ultra 提供 Day-0 支持，面向长时运行自主智能体 | [中文](2026-06-04-nvidia-run-nemotron-3-ultra.md) · [原文归档](../sglang-articles/2026-06-04-nvidia-run-nemotron-3-ultra.md) · [出处](<https://lmsys.org/blog/2026-06-04-nvidia-run-nemotron-3-ultra/>) | 译文 |
| 2026-05-29 | CPU+GPU 异构 EPD 分离提升 VLM 推理服务性能 | [中文](2026-06-01-hetero-epd.md) · [原文归档](../sglang-articles/2026-06-01-hetero-epd.md) · [出处](<https://lmsys.org/blog/2026-06-01-hetero-epd/>) | 译文 |
| 2026-05-28 | 在 TCO 上取胜：AMD Instinct™ MI355X 如何通过 SGLang 与 MoRI 实现具备成本竞争力的分布式推理 | [中文](2026-05-28-mori.md) · [原文归档](../sglang-articles/2026-05-28-mori.md) · [出处](<https://lmsys.org/blog/2026-05-28-mori/>) | 译文 |
| 2026-04-29 | 数秒内更新 1T 参数——大规模分布式 RL 中的 P2P 权重传输 | [中文](2026-04-29-p2p-update.md) · [原文归档](../sglang-articles/2026-04-29-p2p-update.md) · [出处](<https://lmsys.org/blog/2026-04-29-p2p-update/>) | 译文 |
| 2026-04-25 | DeepSeek-V4 Day-0 支持：借助 SGLang 与 Miles，从高速推理到可验证 RL | [中文](2026-04-25-deepseek-v4.md) · [原文归档](../sglang-articles/2026-04-25-deepseek-v4.md) · [出处](<https://lmsys.org/blog/2026-04-25-deepseek-v4/>) | 译文 |
| 2026-04-10 | HiSparse：用分层内存为稀疏注意力全面提速 | [中文](2026-04-10-sglang-hisparse.md) · [原文归档](../sglang-articles/2026-04-10-sglang-hisparse.md) · [出处](<https://lmsys.org/blog/2026-04-10-sglang-hisparse/>) | 译文 |
| 2026-03-31 | SGLang 在 NVIDIA GTC 2026 上的精彩回顾 | [中文](2026-03-25-gtc2026.md) · [原文归档](../sglang-articles/2026-03-25-gtc2026.md) · [出处](<https://lmsys.org/blog/2026-03-25-gtc2026/>) | 译文 |
| 2026-03-25 | SGLang 中的弹性专家并行：为 DeepSeek MoE 部署实现部分故障容忍 | [中文](2026-03-25-eep-partial-failure-tolerance.md) · [原文归档](../sglang-articles/2026-03-25-eep-partial-failure-tolerance.md) · [出处](<https://lmsys.org/blog/2026-03-25-eep-partial-failure-tolerance/>) | 译文 |
| 2026-03-17 | Miles 的 ROCm 支持：在 AMD Instinct™ GPU 上进行大规模 RL 后训练 | [中文](2026-03-17-rocm-miles-rl-amd.md) · [原文归档](../sglang-articles/2026-03-17-rocm-miles-rl-amd.md) · [出处](<https://lmsys.org/blog/2026-03-17-rocm-miles-rl-amd/>) | 译文 |
| 2026-03-11 | SGLang 为 NVIDIA Nemotron 3 Super 提供 Day-0 支持，助力构建高效多智能体系统 | [中文](2026-03-11-run-nvidia-nemotron-3-super.md) · [原文归档](../sglang-articles/2026-03-11-run-nvidia-nemotron-3-super.md) · [出处](<https://lmsys.org/blog/2026-03-11-run-nvidia-nemotron-3-super/>) | 译文 |
| 2026-02-20 | SGLang 在 NVIDIA GB300 NVL72 上解锁 25 倍推理性能 | [中文](2026-02-20-gb300-inferencex.md) · [原文归档](../sglang-articles/2026-02-20-gb300-inferencex.md) · [出处](<https://lmsys.org/blog/2026-02-20-gb300-inferencex/>) | 译文 |
| 2026-02-19 | 在 GB300 NVL72 上部署 DeepSeek：长上下文推理的重大收益 | [中文](2026-02-19-gb300-longctx.md) · [原文归档](../sglang-articles/2026-02-19-gb300-longctx.md) · [出处](<https://lmsys.org/blog/2026-02-19-gb300-longctx/>) | 译文 |
| 2026-02-16 | SGLang-Diffusion：面向生产级视频生成的高级优化 | [中文](2026-02-16-sglang-diffusion-advanced-optimizations.md) · [原文归档](../sglang-articles/2026-02-16-sglang-diffusion-advanced-optimizations.md) · [出处](<https://lmsys.org/blog/2026-02-16-sglang-diffusion-advanced-optimizations/>) | 译文 |
| 2026-02-11 | 释放算力：Qwen3 与 Qwen3-VL 在 AMD MI300X 系列上的极致延迟优化 | [中文](2026-02-11-Qwen-latency.md) · [原文归档](../sglang-articles/2026-02-11-Qwen-latency.md) · [出处](<https://lmsys.org/blog/2026-02-11-Qwen-latency/>) | 译文 |
| 2026-01-26 | 把 1TB 模型的 rollout 塞进单张 H200：INT4 QAT RL 端到端实践 | [中文](2026-01-26-int4-qat.md) · [原文归档](../sglang-articles/2026-01-26-int4-qat.md) · [出处](<https://lmsys.org/blog/2026-01-26-int4-qat/>) | 译文 |
| 2026-01-21 | 面向生产优化 GLM4-MoE：借助 SGLang 将 TTFT 缩短 65% | [中文](2026-01-21-novita-glm4.md) · [原文归档](../sglang-articles/2026-01-21-novita-glm4.md) · [出处](<https://lmsys.org/blog/2026-01-21-novita-glm4/>) | 译文 |
| 2026-01-16 | SGLang-Diffusion：两个月进展回顾 | [中文](2026-01-16-sglang-diffusion.md) · [原文归档](../sglang-articles/2026-01-16-sglang-diffusion.md) · [出处](<https://lmsys.org/blog/2026-01-16-sglang-diffusion/>) | 译文 |
| 2026-01-15 | SGLang 的流水线并行：扩展至百万 token 上下文及更长 | [中文](2026-01-15-chunked-pipeline.md) · [原文归档](../sglang-articles/2026-01-15-chunked-pipeline.md) · [出处](<https://lmsys.org/blog/2026-01-15-chunked-pipeline/>) | 译文 |
| 2026-01-12 | EPD 分离：SGLang 中为视觉语言模型实现编码器弹性伸缩 | [中文](2026-01-12-epd.md) · [原文归档](../sglang-articles/2026-01-12-epd.md) · [出处](<https://lmsys.org/blog/2026-01-12-epd/>) | 译文 |
| 2025-12-23 | SpecBundle 与 SpecForge v0.2：生产级投机解码模型与框架 | [中文](2025-12-23-spec-bundle-phase-1.md) · [原文归档](../sglang-articles/2025-12-23-spec-bundle-phase-1.md) · [出处](<https://lmsys.org/blog/2025-12-23-spec-bundle-phase-1/>) | 译文 |
| 2025-12-19 | 为扩散 LLM 强力赋能：LLaDA 2.0 的 Day-0 支持 | [中文](2025-12-19-diffusion-llm.md) · [原文归档](../sglang-articles/2025-12-19-diffusion-llm.md) · [出处](<https://lmsys.org/blog/2025-12-19-diffusion-llm/>) | 译文 |
| 2025-12-17 | Mini-SGLang：小而精的高效推理引擎 | [中文](2025-12-17-minisgl.md) · [原文归档](../sglang-articles/2025-12-17-minisgl.md) · [出处](<https://lmsys.org/blog/2025-12-17-minisgl/>) | 译文 |
| 2025-12-16 | SGLang Day-0 支持 MiMo-V2-Flash 模型 | [中文](2025-12-16-mimo-v2-flash.md) · [原文归档](../sglang-articles/2025-12-16-mimo-v2-flash.md) · [出处](<https://lmsys.org/blog/2025-12-16-mimo-v2-flash/>) | 译文 |
| 2025-12-15 | SGLang 为高效开放的 Nemotron 3 Nano 混合 MoE 模型提供 Day-0 支持 | [中文](2025-12-15-run-nvidia-nemotron-3-nano.md) · [原文归档](../sglang-articles/2025-12-15-run-nvidia-nemotron-3-nano.md) · [出处](<https://lmsys.org/blog/2025-12-15-run-nvidia-nemotron-3-nano/>) | 译文 |
| 2025-12-10 | 让 Tensor 飞起来——用 R-Fork 加速大模型权重加载 | [中文](2025-12-10-rfork.md) · [原文归档](../sglang-articles/2025-12-10-rfork.md) · [出处](<https://lmsys.org/blog/2025-12-10-rfork/>) | 译文 |
| 2025-12-02 | 提升 SGLang 推理性能：原生集成 NVIDIA Model Optimizer，实现无缝量化与部署 | [中文](2025-12-02-modelopt-quantization.md) · [原文归档](../sglang-articles/2025-12-02-modelopt-quantization.md) · [出处](<https://lmsys.org/blog/2025-12-02-modelopt-quantization/>) | 译文 |
| 2025-12-01 | 从研究到生产：在 Vertex 上用 EAGLE-3 加速开源大语言模型 | [中文](2025-12-01-eagle3-vertex.md) · [原文归档](../sglang-articles/2025-12-01-eagle3-vertex.md) · [出处](<https://lmsys.org/blog/2025-12-01-eagle3-vertex/>) | 译文 |
| 2025-11-25 | 统一 FP8：超越混合精度，让 MoE 强化学习更稳定、更快速 | [中文](2025-11-25-fp8-rl.md) · [原文归档](../sglang-articles/2025-11-25-fp8-rl.md) · [出处](<https://lmsys.org/blog/2025-11-25-fp8-rl/>) | 译文 |
| 2025-11-19 | Miles 正式发布：点燃大规模 MoE 训练的强化学习框架 | [中文](2025-11-19-miles.md) · [原文归档](../sglang-articles/2025-11-19-miles.md) · [出处](<https://lmsys.org/blog/2025-11-19-miles/>) | 译文 |
| 2025-11-14 | 🚀 AutoRound 携手 SGLang：用 AutoRound 实现量化模型推理 | [中文](2025-11-13-AutoRound.md) · [原文归档](../sglang-articles/2025-11-13-AutoRound.md) · [出处](<https://lmsys.org/blog/2025-11-13-AutoRound/>) | 译文 |
| 2025-11-07 | SGLang Diffusion：加速视频与图像生成 | [中文](2025-11-07-sglang-diffusion.md) · [原文归档](../sglang-articles/2025-11-07-sglang-diffusion.md) · [出处](<https://lmsys.org/blog/2025-11-07-sglang-diffusion/>) | 译文 |
| 2025-11-04 | 「没有免费的午餐」：用 MiniMax M2 解构高效注意力 | [中文](2025-11-04-miminmax-m2.md) · [原文归档](../sglang-articles/2025-11-04-miminmax-m2.md) · [出处](<https://lmsys.org/blog/2025-11-04-miminmax-m2/>) | 译文 |
| 2025-11-03 | 在 NVIDIA DGX Spark 上优化 GPT-OSS：充分释放你的 Spark 性能 | [中文](2025-11-03-gpt-oss-on-nvidia-dgx-spark.md) · [原文归档](../sglang-articles/2025-11-03-gpt-oss-on-nvidia-dgx-spark.md) · [出处](<https://lmsys.org/blog/2025-11-03-gpt-oss-on-nvidia-dgx-spark/>) | 译文 |
| 2025-10-29 | SGLang-Jax：原生 TPU 推理的开源解决方案 | [中文](2025-10-29-sglang-jax.md) · [原文归档](../sglang-articles/2025-10-29-sglang-jax.md) · [出处](<https://lmsys.org/blog/2025-10-29-sglang-jax/>) | 译文 |
| 2025-10-22 | 使用 KTransformers CPU 算子加速 SGLang 混合推理 | [中文](2025-10-22-KTransformers.md) · [原文归档](../sglang-articles/2025-10-22-KTransformers.md) · [出处](<https://lmsys.org/blog/2025-10-22-KTransformers/>) | 译文 |
| 2025-10-14 | SGLang 与 NVIDIA 携手加速 SemiAnalysis InferenceMAX 与 GB200 | [中文](2025-10-14-sa-inference-max.md) · [原文归档](../sglang-articles/2025-10-14-sa-inference-max.md) · [出处](<https://lmsys.org/blog/2025-10-14-sa-inference-max/>) | 译文 |
| 2025-10-13 | NVIDIA DGX Spark 深度评测：本地 AI 推理的新标准 | [中文](2025-10-13-nvidia-dgx-spark.md) · [原文归档](../sglang-articles/2025-10-13-nvidia-dgx-spark.md) · [出处](<https://lmsys.org/blog/2025-10-13-nvidia-dgx-spark/>) | 译文 |
| 2025-09-29 | SGLang Day-0 支持搭载稀疏注意力的 DeepSeek-V3.2 | [中文](2025-09-29-deepseek-V32.md) · [原文归档](../sglang-articles/2025-09-29-deepseek-V32.md) · [出处](<https://lmsys.org/blog/2025-09-29-deepseek-V32/>) | 译文 |
| 2025-09-28 | PD 复用：借助 GreenContext 实现高 goodput 的大模型推理服务 | [中文](2025-09-28-pdmux.md) · [原文归档](../sglang-articles/2025-09-28-pdmux.md) · [出处](<https://lmsys.org/blog/2025-09-28-pdmux/>) | 译文 |
| 2025-09-26 | 携手 SGLang：在 H20-96G 上服务 DeepSeek-R1 的最佳实践 | [中文](2025-09-26-sglang-ant-group.md) · [原文归档](../sglang-articles/2025-09-26-sglang-ant-group.md) · [出处](<https://lmsys.org/blog/2025-09-26-sglang-ant-group/>) | 译文 |
| 2025-09-25 | 在 GB200 NVL72 上以 PD 分离与大规模专家并行部署 DeepSeek（第二篇）：预填充吞吐 3.8 倍、解码吞吐 4.8 倍 | [中文](2025-09-25-gb200-part-2.md) · [原文归档](../sglang-articles/2025-09-25-gb200-part-2.md) · [出处](<https://lmsys.org/blog/2025-09-25-gb200-part-2/>) | 译文 |
| 2025-09-21 | 在 AMD GPU 上优化 FP4 混合精度推理 | [中文](2025-09-21-petit-amdgpu.md) · [原文归档](../sglang-articles/2025-09-21-petit-amdgpu.md) · [出处](<https://lmsys.org/blog/2025-09-21-petit-amdgpu/>) | 译文 |
| 2025-09-10 | SGLang HiCache：搭配你喜爱的存储后端，实现高速分层 KV 缓存 | [中文](2025-09-10-sglang-hicache.md) · [原文归档](../sglang-articles/2025-09-10-sglang-hicache.md) · [出处](<https://lmsys.org/blog/2025-09-10-sglang-hicache/>) | 译文 |
| 2025-09-01 | LongCat-Flash：使用 SGLang 部署美团的 Agentic 模型 | [中文](2025-09-01-sglang-longcat-flash.md) · [原文归档](../sglang-articles/2025-09-01-sglang-longcat-flash.md) · [出处](<https://lmsys.org/blog/2025-09-01-sglang-longcat-flash/>) | 译文 |
| 2025-08-28 | 微调并部署 gpt-oss MXFP4：ModelOpt + SGLang | [中文](2025-08-28-gpt-oss-qat.md) · [原文归档](../sglang-articles/2025-08-28-gpt-oss-qat.md) · [出处](<https://lmsys.org/blog/2025-08-28-gpt-oss-qat/>) | 译文 |
| 2025-08-27 | SGLang 支持 gpt-oss：从 Day-0 支持到性能全面增强 | [中文](2025-08-27-gpt-oss.md) · [原文归档](../sglang-articles/2025-08-27-gpt-oss.md) · [出处](<https://lmsys.org/blog/2025-08-27-gpt-oss/>) | 译文 |
| 2025-07-31 | GLM-4.5 携手 SGLang：推理、编程与智能体能力 | [中文](2025-07-31-glm4-5.md) · [原文归档](../sglang-articles/2025-07-31-glm4-5.md) · [出处](<https://lmsys.org/blog/2025-07-31-glm4-5/>) | 译文 |
| 2025-07-25 | SpecForge：加速 SGLang 的投机解码训练 | [中文](2025-07-25-spec-forge.md) · [原文归档](../sglang-articles/2025-07-25-spec-forge.md) · [出处](<https://lmsys.org/blog/2025-07-25-spec-forge/>) | 译文 |
| 2025-07-20 | 在 128 块 H200 GPU 上以 PD 分离与大规模专家并行部署 Kimi K2 | [中文](2025-07-20-k2-large-scale-ep.md) · [原文归档](../sglang-articles/2025-07-20-k2-large-scale-ep.md) · [出处](<https://lmsys.org/blog/2025-07-20-k2-large-scale-ep/>) | 译文 |
| 2025-07-17 | 使用多 token 预测（MTP）加速 SGLang | [中文](2025-07-17-mtp.md) · [原文归档](../sglang-articles/2025-07-17-mtp.md) · [出处](<https://lmsys.org/blog/2025-07-17-mtp/>) | 译文 |
| 2025-07-16 | 如何在 SGLang 中支持新的视觉语言模型（VLM）：以 NVILA 为例 | [中文](2025-07-16-nvila.md) · [原文归档](../sglang-articles/2025-07-16-nvila.md) · [出处](<https://lmsys.org/blog/2025-07-16-nvila/>) | 译文 |
| 2025-07-14 | 使用 Intel® Xeon® 6 CPU 在 SGLang 上高性价比部署 DeepSeek R1 | [中文](2025-07-14-intel-xeon-optimization.md) · [原文归档](../sglang-articles/2025-07-14-intel-xeon-optimization.md) · [出处](<https://lmsys.org/blog/2025-07-14-intel-xeon-optimization/>) | 译文 |
| 2025-07-09 | slime：面向 RL 扩展的 SGLang 原生后训练框架 | [中文](2025-07-09-slime.md) · [原文归档](../sglang-articles/2025-07-09-slime.md) · [出处](<https://lmsys.org/blog/2025-07-09-slime/>) | 译文 |
| 2025-07-08 | OME：以模型驱动架构革新大模型基础设施 | [中文](2025-07-08-ome.md) · [原文归档](../sglang-articles/2025-07-08-ome.md) · [出处](<https://lmsys.org/blog/2025-07-08-ome/>) | 译文 |
| 2025-06-16 | 在 GB200 NVL72 上以 PD 分离与大规模专家并行部署 DeepSeek（第一篇）：解码吞吐提升 2.7 倍 | [中文](2025-06-16-gb200-part-1.md) · [原文归档](../sglang-articles/2025-06-16-gb200-part-1.md) · [出处](<https://lmsys.org/blog/2025-06-16-gb200-part-1/>) | 译文 |
| 2025-05-05 | 在 96 块 H100 GPU 上以 PD 分离与大规模专家并行部署 DeepSeek | [中文](2025-05-05-large-scale-ep.md) · [原文归档](../sglang-articles/2025-05-05-large-scale-ep.md) · [出处](<https://lmsys.org/blog/2025-05-05-large-scale-ep/>) | 译文 |
| 2024-12-04 | SGLang v0.4：零开销批调度器、缓存感知负载均衡器与更快的结构化输出 | [中文](2024-12-04-sglang-v0-4.md) · [原文归档](../sglang-articles/2024-12-04-sglang-v0-4.md) · [出处](<https://lmsys.org/blog/2024-12-04-sglang-v0-4/>) | 译文 |
| 2024-09-04 | SGLang v0.3 发布：DeepSeek MLA 最高提速 7 倍、torch.compile 最高提速 1.5 倍、LLaVA-OneVision 多图/视频支持 | [中文](2024-09-04-sglang-v0-3.md) · [原文归档](../sglang-articles/2024-09-04-sglang-v0-3.md) · [出处](<https://lmsys.org/blog/2024-09-04-sglang-v0-3/>) | 译文 |
| 2024-07-25 | 用 SGLang Runtime 实现更快的开源 Llama3 推理服务（对比 TensorRT-LLM、vLLM） | [中文](2024-07-25-sglang-llama3.md) · [原文归档](../sglang-articles/2024-07-25-sglang-llama3.md) · [出处](<https://lmsys.org/blog/2024-07-25-sglang-llama3/>) | 译文 |
| 2024-02-05 | 利用压缩有限状态机为本地 LLM 实现快速 JSON 解码 | [中文](2024-02-05-compressed-fsm.md) · [原文归档](../sglang-articles/2024-02-05-compressed-fsm.md) · [出处](<https://lmsys.org/blog/2024-02-05-compressed-fsm/>) | 译文 |
| 2024-01-17 | RadixAttention 与 SGLang：快速且富有表达力的 LLM 推理 | [中文](2024-01-17-sglang.md) · [原文归档](../sglang-articles/2024-01-17-sglang.md) · [出处](<https://lmsys.org/blog/2024-01-17-sglang/>) | 译文 |
| September 22, 2025 (Updated on September 24) | 迈向 SGLang 确定性推理与可复现 RL 训练 | [中文](2025-09-22-sglang-deterministic.md) · [原文归档](../sglang-articles/2025-09-22-sglang-deterministic.md) · [出处](<https://lmsys.org/blog/2025-09-22-sglang-deterministic/>) | 译文 |

<!-- END GENERATED INDEX -->
