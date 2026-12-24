# vLLM 公开文章中文摘要

以下为根据官方页面撰写的中文摘要。正文版权和转载许可尚未核实，保留原文入口。

| 日期 | 原文 | 中文摘要 |
|---|---|---|
| 2026-12-23 | [GLM-5.4 on vLLM: Day-0 Support for Large Looped Model](https://vllm.ai/blog/2026-12-23-glm54-day0) | 文章说明 vLLM 对 GLM-5.4 的首日支持。模型总参数 754B、激活参数约 32B，采用循环解码层和百万 token 上下文。文中报告 GB300 单会话 P90 为每用户 465 tokens/s，并称 AgentX 高并发测试达到每 GPU 65K tokens/s。以上均为作者报告的特定软硬件与工作负载结果。 |
| 2026-12-22 | [Exploiting Activation Sparsity in Amazon Ergo](https://vllm.ai/blog/2026-12-22-ergo-activation-sparsity) | 作者利用 Ergo 的平方 ReLU 产生的大量精确零值，在 MoE 下投影中跳过无需读取的权重行，并分别为 Hopper 和 Blackwell 设计内核。文章报告 B200 上 4 至 32 个并发编码会话的单用户解码速度提高 7% 至 10%。收益随同一专家接收的 token 数增加而下降，较大批次会切回稠密路径。 |
| 2026-12-21 | [Muse Glimmer 1.5 on vLLM: From DGX Spark to the Datacenter](https://vllm.ai/blog/2026-12-21-muse-glimmer-1-5) | 文章介绍 Muse Glimmer 1.5 在 vLLM 上从单卡到数据中心的部署方式，包括多模态输入、工具调用和 DFlash2 推测解码。作者称 NVFP4 权重与辅助模型可放入一张 32 GB RTX 5090，剩余空间用于 KV 缓存，并介绍了 NVIDIA 与 AMD 硬件上的适配。 |
