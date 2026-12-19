# KVCache.AI 公众号文章

[返回总目录](../README.md) · 核对日期 2026-12-19 · 日期按北京时间记录。

标题链接指向公众号发布页，导读为本地整理。图文海报按主题简述，文中性能与商业数据沿用发布方口径，未独立复测。

覆盖下列公开合集，合集外文章可能遗漏。

## Mooncake

[微信合集](https://mp.weixin.qq.com/mp/appmsgalbum?action=getalbum&__biz=MzY5MjM0MTcxMg==&album_id=4557697977343033351)

- 2026-11-12 [ATOM 携手 Mooncake：为 Agent 负载打造共享 KV 池](<https://mp.weixin.qq.com/s?__biz=MzY5MjM0MTcxMg==&mid=2247483926&idx=1&sn=218cfce1243e7cd3b5987593f786ac05&chksm=f42a1ca9c35d95bf7511fbc5b82335c7ed9dfcfa80b5709fbc98bfef10e42782a705d2dbfa3a>) <!-- 2247483926:1 --> · ATOM 分离预填充和解码后，用 Mooncake Store 汇集两端主机内存，为长会话保留可复用的 KV 数据。
- 2026-11-04 [Mooncake v0.3.14 版本发布](<https://mp.weixin.qq.com/s/4XROEhqiaCGlw6rcfs0gEQ>) <!-- 2247483913:1 --> · 介绍节点内 POSIX 共享内存传输、流水线与 RDMA 通知机制，以及可选的自适应拥塞控制。
- 2026-09-14 [Mooncake 如何支撑趋境科技日均万亿的 Token 生产](<https://mp.weixin.qq.com/s?__biz=MzY5MjM0MTcxMg==&mid=2247483872&idx=1&sn=d911b15f771a39499f4142ad24179afd&chksm=f42a1f5fc35d96492c3aeef9480b5a877f6015d4dd869e2df5cdf014525580fc11082daff8dd>) <!-- 2247483872:1 --> · 趋境科技分享大规模推理中的缓存、调度和引擎改造，文中的业务规模来自该团队的生产统计。
- 2026-08-28 [Mooncake v0.3.13 版本发布](<https://mp.weixin.qq.com/s?__biz=MzY5MjM0MTcxMg==&mid=2247483861&idx=1&sn=77890477e9a87499fd34c74e7c304129&chksm=f42a1f6ac35d967c0a205011468ea2c8a7c1ed530dac8b2f8523c9e190a3c9fb73c28a8f6dd9>) <!-- 2247483861:1 --> · 介绍多租户动态配额、对象读写链路的可选 CRC-64 校验和 NVMe KV SSD 卸载支持。
- 2026-08-25 [SemiAnalysis 发布 AgentX InferenceXv3 研报，Mooncake 成为关键基础设施](<https://mp.weixin.qq.com/s?__biz=MzY5MjM0MTcxMg==&mid=2247483850&idx=1&sn=ea78a00eae04f276ac7046ead8cbc08e&chksm=f42a1f75c35d9663c689fea69c57c8a7596472d8180bee55c57cfb106a45f5fef1c102d44dca>) <!-- 2247483850:1 --> · 解读 AgentX 如何用多轮编程会话测试长前缀复用、突发子任务和 KV 卸载，说明 Mooncake 在测试中的角色。
- 2026-08-24 [Mooncake TENT 新增 UCL-MPComm 传输后端](<https://mp.weixin.qq.com/s?__biz=MzY5MjM0MTcxMg==&mid=2247483830&idx=1&sn=0f9bbe3971073f9a52e9ca40ad23543d&chksm=f42a1f09c35d961fed2b1c6ca105c96fb600c8cf1356d71feea9d6ac17039cd540fc3c38eec0>) <!-- 2247483830:1 --> · 说明 TENT 如何接入腾讯的 RDMA 传输后端，处理多网卡、NUMA 以及主存与显存混合传输。
- 2026-08-23 [CCF 开源创新大赛 Mooncake 赛题获奖结果与团队分享](<https://mp.weixin.qq.com/s?__biz=MzY5MjM0MTcxMg==&mid=2247483829&idx=1&sn=74eefb06a3c5811c598fc3913b1a49fb&chksm=f42a1f0ac35d961cf136f47494f2d0bdbdb5f78a478e16db7160d2e6a839b5f9b06a72786f20>) <!-- 2247483829:1 --> · 梳理 CCF 赛题的获奖方案，覆盖存储内部优化、KV 缓存调度和性能验证。
- 2026-08-21 [Mooncake for Miles：从碎片化 Rollout 数据到高效批量传输](<https://mp.weixin.qq.com/s?__biz=MzY5MjM0MTcxMg==&mid=2247483807&idx=1&sn=656ea315e587d8eef520f9e7ad72d217&chksm=f42a1f20c35d96367ae7672b00fee537d4f4f546be581a0f2353a69fad8398951acb9d596c9f>) <!-- 2247483807:1 --> · 介绍 Miles 如何批量传输生成阶段产生的异构训练样本，并与原有 Ray 路径分开比较读写开销。
- 2026-08-14 [Mooncake Store 支持多租户能力](<https://mp.weixin.qq.com/s?__biz=MzY5MjM0MTcxMg==&mid=2247483783&idx=1&sn=2bb1670c8ed93f72a339c44ff4d8d914&chksm=f42a1f38c35d962e775cda315f2e967138dc57efe9444ec4db7282fa3b188947b9d70ea7cfa8>) <!-- 2247483783:1 --> · 以租户标识和对象键共同定位数据，把同名键隔离、存储配额和容量管理放进 Store。
- 2026-08-11 [Mooncake 摩尔线程 MUSA 和亚马逊云科技 EFA 预编译包发布至 PyPI](<https://mp.weixin.qq.com/s?__biz=MzY5MjM0MTcxMg==&mid=2247483779&idx=1&sn=0890b3a55ddb8ec4aa3f4f9b039d8b4f&chksm=f42a1f3cc35d962acb8cecda642c6930c4f2ff3cc9523a68eabe774cf0f249fb031b11e05c9c>) <!-- 2247483779:1 --> · 从 v0.3.12 起，MUSA 和 EFA 环境有了随版本发布的预编译包，文章列出两种环境的安装方式。
- 2026-07-31 [当 Prefix Cache 遇见 KDA：Mooncake 如何 Day-0 支持 Kimi K3](<https://mp.weixin.qq.com/s?__biz=MzY5MjM0MTcxMg==&mid=2247483763&idx=1&sn=be1827ebfe6ac075191f910137587607&chksm=f42a1fccc35d96da917b5849be20c23a5f0dd59d19ccfb6da1bbf8e961ac50f9ce6be2dd7d09>) <!-- 2247483763:1 --> · 分析 Kimi K3 混用 KDA 和 MLA 时，线性注意力的状态如何影响前缀缓存复用。
- 2026-07-24 [Mooncake v0.3.12 版本发布](<https://mp.weixin.qq.com/s?__biz=MzY5MjM0MTcxMg==&mid=2247483739&idx=1&sn=3782dca7b3eedba9fe8ee281e3f5582d&chksm=f42a1fe4c35d96f2da562338f657e06bb71a38c23c55147a2b688138ab221bd2ed5097b683c8>) <!-- 2247483739:1 --> · 介绍分布式 SSD 缓存池如何跨节点查找和复用 KV 块，并列出传输调度与服务质量控制的变化。
- 2026-07-16 [Mooncake SSD Offloading：突破内存限制，扩展 KV Cache 容量](<https://mp.weixin.qq.com/s?__biz=MzY5MjM0MTcxMg==&mid=2247483732&idx=1&sn=068e4a7991b67acb24b0509663df399d&chksm=f42a1febc35d96fd0d06afb4026e99c05ddbfcb79b96549867cadff09937ddc5db1aa2b9459b>) <!-- 2247483732:1 --> · 以编程智能体反复调用工具为例，分析何时值得把前缀缓存从内存卸载到 SSD，以减少重复预填充。
- 2026-06-30 [llm-d 正式集成 Mooncake](<https://mp.weixin.qq.com/s?__biz=MzY5MjM0MTcxMg==&mid=2247483715&idx=1&sn=0ee13b9f88dc2585d5049e73d3a29302&chksm=f42a1ffcc35d96eab6e186c476c0489a0ae3593a7dc006a852833c0134178bb898c76d04bf20>) <!-- 2247483715:1 --> · 拆解 llm-d v0.8.0 的集成路径，说明调度器选定解码节点后，Mooncake 如何传递 KV 数据。
- 2026-06-25 [Mooncake 正式发布到 Docker Hub](<https://mp.weixin.qq.com/s?__biz=MzY5MjM0MTcxMg==&mid=2247483710&idx=1&sn=a98a95c520e0db7d5eb148ebf17da138&chksm=f42a1f81c35d96975065ee9eaed306ebdf2198600dae45e35f2634c046ccf9d6ee34f3619578>) <!-- 2247483710:1 --> · 说明如何从 Docker Hub 拉取 Mooncake 镜像，在容器中部署服务。
- 2026-06-12 [Mooncake NPU 预编译包发布至 PyPI](<https://mp.weixin.qq.com/s?__biz=MzY5MjM0MTcxMg==&mid=2247483676&idx=1&sn=32edc8b48835b7d4b0c6d0970ede9ef0&chksm=f42a1fa3c35d96b524a2c0c116b223db2d01985bb3c206a5553b765cb8624212bc56528a7178>) <!-- 2247483676:1 --> · 介绍昇腾用户如何通过 PyPI 安装预编译的传输引擎，以及部署前要核对的运行环境。
