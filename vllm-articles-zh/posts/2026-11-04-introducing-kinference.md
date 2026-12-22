---
title: "Kinference 发布：面向 vLLM 与 Kubernetes 的开源推理控制平面"
title_en: "Introducing Kinference: An Open Source Inference Control Plane for vLLM and Kubernetes"
date: 2026-11-04
source: https://vllm.ai/blog/2026-11-04-introducing-kinference
crawled: 2026-12-22
translated: 2026-12-22
---

# Kinference 发布：面向 vLLM 与 Kubernetes 的开源推理控制平面

> 原文：[Introducing Kinference: An Open Source Inference Control Plane for vLLM and Kubernetes](https://vllm.ai/blog/2026-11-04-introducing-kinference) · vLLM 博客

作者：Kinference 团队

[#kinference](https://vllm.ai/blog/tags/kinference)[#inference-control-plane](https://vllm.ai/blog/tags/inference-control-plane)[#inference](https://vllm.ai/blog/tags/inference)[#scalable-platforms](https://vllm.ai/blog/tags/scalable-platforms)

我们很高兴宣布 [Kinference [kay-inference]](https://kinference.ai/)：一个用于配合 vLLM 构建可扩展推理平台的新开源项目。

![Kinference，由 Buoyant 出品](https://vllm.ai/blog-assets/figures/2026-11-04-introducing-kinference/by-buoyant-black.svg)

Kinference，由 Buoyant 出品

我们在 [Buoyant](https://buoyant.io/) 创建了 Kinference，起因是看到客户在自己的环境中运行开放权重模型时的种种挣扎。我们把 Kinference 设计为你所需构建平台的控制平面层。它使用 vLLM 做底层推理，并提供在实践中构建推理平台所需的一整套特性，包括 token 速率限制、租户用量与成本追踪、智能负载均衡和推理策略。

![Kinference 架构](https://vllm.ai/blog-assets/figures/2026-11-04-introducing-kinference/image2.webp)

Kinference 架构

Kinference 可以与你现有的技术栈搭配使用。使用 Kinference 只需把推理客户端指向它的 HTTP 端点，并向那里发送 OpenAI 或 Anthropic 兼容的推理流量。

Kinference 面向异构且不断演进的客户端集合，服务运行在异构且不断演进的 GPU 池上的、异构且不断演进的模型集合。

## **推理负载均衡与性能**

除了策略和路由层之外，Kinference 还提供面向推理的负载均衡，它考虑 GPU 队列长度、历史性能以及 GPU 上 KV 缓存内容等信号。尤其是这种 KV 缓存感知，让 Kinference 能把请求发给对那个具体请求工作量最小的 vLLM worker。

对 GPU 的 KV 缓存内容建模，可以为分布式推理带来显著的性能收益。例如，在我们公开的 [Kinference 基准](https://buoyant.io/blog/distributed-inference-benchmarks-kinference-vs-plain-kubernetes)中，我们展示了与标准 Kubernetes 负载均衡（下图中标注为 “service”）相比，**Kinference（标注为 “kinference”）在一种工作负载类型上把请求的中位首 token 时间（TTFT）削减 95%、中位端到端延迟削减 45%**。

![轻负载下的首 token 时间](https://vllm.ai/blog-assets/figures/2026-11-04-introducing-kinference/image3.webp)

轻负载下的首 token 时间

通过把缓存感知纳入策略，平台所有者可以创建这样的策略：把简单请求发给更便宜的模型——但仅当这比一开始就把它们发给昂贵模型的工作量更小时。

在上面的*空载延迟*（unloaded latency）基准中，我们试图单独测量 Kinference KV 缓存感知负载均衡的效果。在下面的*容量*（capacity）基准中，我们测量了每个端点在延迟 SLO 内每分钟能服务的请求数。

![按并发统计的 goodput](https://vllm.ai/blog-assets/figures/2026-11-04-introducing-kinference/image4.webp)

按并发统计的 goodput

在容量基准中，Kinference 在共享前缀负载上提供了 **7.4× 的 goodput**（延迟 SLO 内的有效吞吐），在多轮负载上约为 **3.5×**。它在共享前缀负载上于并发 32（测量到的最高值）达到我们选定的 SLO，在多轮负载上于并发 8 达到，而 kube-proxy 方案在任何并发水平都无法达到该 SLO。

关于基准设置、过程和发现的更多细节见[这里](https://buoyant.io/blog/distributed-inference-benchmarks-kinference-vs-plain-kubernetes)。

## **策略驱动的方法**

Kinference 的核心是*推理策略*（inference policies）的概念。

推理策略让平台所有者能够在用量、性能和优先级之间权衡取舍。我们观察到客户在应对这样的问题：

- 如何让用户不仅请求特定的模型检查点（“请给我 27B 参数、FP8 量化的 Qwen 3.8”），还能请求更宽泛的模型类别，比如“任意 Qwen 3.8 模型”或“任何适合编程的模型”？
- 如何把“简单”的推理请求重定向到更便宜的模型，即使用户请求的是昂贵模型？而且如何做到这一点，而不把整个提示词历史发到一块冷 GPU、招致巨大的延迟损失？

我们没有构建一堆一次性的功能，而是在 Kinference 中构建了一个能把它们全部——以及许多其他需求——表达出来的策略层。

例如，你可以为 Kinference 定义这样一个 YAML 策略：按复杂度对提示词做语义分类，并把更简单的提示词路由到更便宜的模型——除非考虑缓存用量后，发给昂贵模型反而更快。

```
apiVersion: kinference.buoyant.io/v1alpha1
kind: InferencePolicy
metadata:
  name: smart-semantic-routing
  namespace: inference
spec:
  rules:
  - name: low-complexity-consider-qwen
    matches:
    - model: glm-5.3
      tag: complexity-low
    route:
      consider:
      - models: { names: [ qwen-3.6-27b, glm-5.3 ] }
      select: [ { minimize: PredictedTTFT } ]
```

另一个例子：当队列深度或缓存压力表明 GPU 已饱和时，用 Kinference 把超额请求突发到云厂商端点（如 OpenAI、Anthropic、Databricks 等）。

```
apiVersion: kinference.buoyant.io/v1alpha1
kind: InferencePolicy
metadata:
  name: burst-policy
  namespace: inference
spec:
  rules:
  - name: burst-to-cloud
    route:
      exclude:
      - name: drop-overloaded-workers
        drop:
          backend:       { type: Local }
          queuedPrompts: { greaterThan: 2 }

      select:
      - { type: Local,
          minimize: PredictedTTFT }
      - { type: Provider,
          order: [bedrock, databricks] }
```

最后一个例子：一个按提示词是否包含个人身份信息（PII）做语义分类的策略，并在 GPU 池饱和时把请求突发到第三方提供商。

```
apiVersion: kinference.buoyant.io/v1alpha1
kind: InferencePolicy
metadata:
  name: pii-stays-local
  namespace: inference
spec:
  rules:
  - name: serve
    route:
      exclude:
      - name: pii-never-leaves-cluster
        if:   { tag: pii-detected }
        drop: { backend: { type: Provider } }
      select:
      - { type: Provider,
          order: [ databricks ] }
      - { type: Local,
          minimize: PredictedTTFT }
      onEmpty: Reject   # fail closed
```

借助推理策略，平台所有者可以基于租户、所请求的模型、底层 GPU 池的状态、提示词的语义分类以及许多其他因素，为推理请求的路由（或拒绝）创建显式规则。这些策略可以经人工或智能体评审；可以提交到 git；可以做 lint 和审查；也可以独立应用或回滚。

我们认为这个策略引擎对提供真正的推理平台至关重要。更多内容见 [Kinference 策略文档](http://kinference.ai/docs/)。

## **推理指标与 SLO**

最后，还有一套全面的推理相关指标，供平台所有者监控、告警并围绕其构建 SLO。Kinference 汇报系统上发生的一切，不仅包括自身的健康状态，还有：

- token 的输入/输出速率，以及输入和输出 token 大小的直方图
- TTFT、ITL 和 E2E 延迟直方图
- 未缓存与已缓存的提示词 token，用于成本估算
- 模型用量、GPU 饱和度等

![Kinference 按租户的指标仪表盘](https://vllm.ai/blog-assets/figures/2026-11-04-introducing-kinference/image5.webp)

Kinference 按租户的指标仪表盘

几乎所有指标也都可按租户查看，因此你可以跟踪租户用量、为特定租户围绕性能构建专门的 SLO，以及做其他一切确保你构建的平台达到其要求的事。

## **立即试用**

上手很简单：

### 01 安装 Gateway API CRD

**注意：**本指南把 Kinference 安装到 `default` 命名空间。要安装到其他命名空间，请覆盖下面 helm 命令中的命名空间。

第一步是安装 [Gateway API](https://gateway-api.sigs.k8s.io/docs/introduction/) CRD，它提供处理流量的标准机制。

```
GWAPI_VERSION=1.5.1
kubectl apply --server-side --force-conflicts -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v$GWAPI_VERSION/standard-install.yaml
```

### 02 安装 Kinference 网关

Kinference 有两个基本组件：流量网关和推理处理器。两者独立发布，各自的 CRD 作为单独的 chart 提供，并在组件本身之前安装。

安装网关 CRD 和组件：

```
helm upgrade -i gateway-crds \
  oci://ghcr.io/buoyantio/charts/gateway-crds \
  --devel

helm upgrade -i gateway \
  oci://ghcr.io/buoyantio/charts/gateway \
  --devel --wait
```

### 03 安装 Kinference

现在，安装 Kinference 和 Kinference CRD：

```
helm upgrade -i kinference-crds \
  oci://cr.kinference.ai/kinference-ai/charts/kinference-crds \
  --devel

helm upgrade -i kinference \
  oci://cr.kinference.ai/kinference-ai/charts/kinference \
  --set extension.enabled=true \
  --devel --wait
```

### 04 确认运行正常

```
kubectl get pods
```

确认这些进程正在运行：

```
NAME                           READY   STATUS    RESTARTS   AGE
gateway-cp-566cddc46d-jsqlq    1/1     Running   0          8s
kinference-7bb854cfc5-pp4t7    1/1     Running   0          8s

```

这些步骤会随时间演进，请始终参考 <http://kinference.ai/docs/> 上的最新文档。

Kinference 以 Apache v2 许可完全开源，现已在 [GitHub](https://github.com/Kinference-AI/kinference) 上线。非常欢迎来自其他部署的反馈、issue 和基准报告。
