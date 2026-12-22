---
title: "用一个 uv 标志缩短 vLLM 启动时间"
title_en: "Reducing vLLM startup time with one uv flag"
date: 2026-09-22
source: https://vllm.ai/blog/2026-09-22-python-bytecode-startup
crawled: 2026-12-22
translated: 2026-12-22
---

# 用一个 uv 标志缩短 vLLM 启动时间

> 原文：[Reducing vLLM startup time with one uv flag](https://vllm.ai/blog/2026-09-22-python-bytecode-startup) · vLLM 博客

作者：Nils Matteson

[#performance](https://vllm.ai/blog/tags/performance)[#deployment](https://vllm.ai/blog/tags/deployment)

全新的 vLLM 容器在服务任何请求之前，可能要花数秒编译 Python 源码。把这些字节码直接打进镜像，**在我的 H100 服务器基准测试中每次启动节省了约 18 秒**，只需一个 uv 构建设置：

```
ENV UV_COMPILE_BYTECODE=1
```

在安装运行时包之前设置该标志，uv 就会在构建期间编译它们的 Python 源码。这避免了各模型共享的导入过程中重复编译。Qwen3-8B 和 Qwen3-32B 就是两个例子：配对启动时间的中位节省分别为 17.6 和 17.8 秒。

对官方镜像用户，[PR #55422](https://github.com/vllm-project/vllm/pull/55422) 已经包含在这个 [CUDA nightly](https://hub.docker.com/r/vllm/vllm-openai/tags?name=nightly-8cbd5d03006c33185f402249ff2b448efd594986) 中：

```
vllm/vllm-openai:nightly-8cbd5d03006c33185f402249ff2b448efd594986
```

该改动将从 **v0.32.0** 起在官方发布镜像中受到支持。这些镜像的用户无需自行设置构建标志。

## H100 上的启动节省

我测量了从进程启动到第一个正确响应的时间，镜像和模型文件已在本地。每个模型四组相邻配对，比较 nightly 镜像自带的包字节码与移除这些缓存后的表现。八组配对全部改善。**镜像拉取和模型下载不计入。**

![每个模型全部四组「进程启动到第一个正确响应」的配对观测，比较无包字节码与原始自带缓存的差异。](https://vllm.ai/blog-assets/figures/2026-09-22-python-bytecode-startup/bytecode-server.png)

每个模型全部四组「进程启动到第一个正确响应」的配对观测，比较无包字节码与原始自带缓存的差异。

*每个模型四组配对、每种顺序各两组，在同一台 Xeon Platinum 8480+ / H100 SXM 80GB 服务器上。软件文件驻留内存；应用/编译器缓存从零开始。连线连接配对的启动。*

解释器、已安装软件和路径保持不变；只有包 `.pyc` 的可用性改变了。两种条件下正常的缓存写入都保持启用。[方法](https://github.com/matteso1/vllm-project.github.io/blob/b1f2f36fb78dde29b85056b92dd78f995a7c340b/assets/figures/2026-09-22-python-bytecode-startup/METHODS.md#server-follow-up-october-9-2026)、[JSON](https://github.com/matteso1/vllm-project.github.io/blob/b1f2f36fb78dde29b85056b92dd78f995a7c340b/assets/figures/2026-09-22-python-bytecode-startup/server-measurements.json) 和[全部 16 次观测](https://github.com/matteso1/vllm-project.github.io/blob/b1f2f36fb78dde29b85056b92dd78f995a7c340b/assets/figures/2026-09-22-python-bytecode-startup/server-observations.csv)记录了配置和输出检查。这些是单一部署上的配对中位数，不是全机队的估计。

两个模型尺寸的绝对节省相近，而 8B 的百分比降幅更大：17.6% 对 13.9%。这与避免了两个模型共享的 Python 导入工作相一致。节省的时间取决于运行时和主机。

## 其他启动测量

在我的 i9-13900HX / RTX 4090 Laptop 上，另一项配对镜像研究覆盖 Qwen3-0.6B、Qwen3-1.7B 和 SmolLM2-1.7B，每个模型六组平衡配对。全部 18 组配对都倾向于预编译，配对中位节省为 12.8–13.5 秒。[图表](https://github.com/matteso1/vllm-project.github.io/blob/b1f2f36fb78dde29b85056b92dd78f995a7c340b/assets/figures/2026-09-22-python-bytecode-startup/bytecode-multimodel.png)展示了每一组配对，[方法](https://github.com/matteso1/vllm-project.github.io/blob/b1f2f36fb78dde29b85056b92dd78f995a7c340b/assets/figures/2026-09-22-python-bytecode-startup/METHODS.md#three-model-launch-only-follow-up-october-9-2026)链接了数据。硬件、运行时和时钟都与 H100 研究不同，因此我把结果分开呈现。

更早的一项 Qwen3-0.6B 测试还包括从本地回环 registry 拉取配对镜像并解包到空的 Docker store。三组配对的中位节省为 15.4 秒。预编译镜像压缩后增加 153 MB，即 1.8%，这在首次缓慢拉取时可能有影响。[镜像交付测量](https://github.com/matteso1/vllm-project.github.io/blob/b1f2f36fb78dde29b85056b92dd78f995a7c340b/assets/figures/2026-09-22-python-bytecode-startup/METHODS.md#image-delivery)保留了那个独立的计时边界和镜像大小权衡。

## 为什么全新的容器会重新编译 Python

CPython 在执行前把源码编译成代码对象。有效的 `.pyc` 文件保存这些编译后的代码，Python 下次可以直接加载。模块初始化仍然会运行。这些是 Python 导入；`torch.compile` 和 GPU kernel 有各自独立的编译与缓存路径。

pip 默认在安装期间编译字节码；[uv 跳过这一步](https://docs.astral.sh/uv/pip/compatibility/#bytecode-compilation)。Python 可以在容器运行时写入缺失的缓存，但这些文件存在于它的可写层。下一个全新容器从镜像启动，同样等着它的是同样的编译工作。[uv 的 Docker 指南](https://docs.astral.sh/uv/guides/integration/docker/#compiling-bytecode)建议为生产镜像启用编译。

在前面那项配对镜像研究中，我用同一个 vLLM 开发提交构建了两个镜像，一个带该设置一个不带，使用 vLLM 面向测试 GPU 架构的 CUDA Dockerfile。两者的 Python 解释器、已安装包版本、源文件和原生库完全一致。

为了确认 Python 用到了缓存，我在一个全新进程中运行 `import vllm.entrypoints.cli.serve`。这会加载 `vllm serve` 背后的 Python 代码和依赖，而不加载模型或服务请求。我称之为**服务 CLI 导入（serving-CLI import）**：

| 配对的 Docker 镜像 | 默认构建 | 预编译构建 |
| --- | --- | --- |
| 已安装的包源文件数 | 26,734 | 26,734 |
| 带有效字节码的源文件数 | 407 | 26,734 |
| 服务 CLI 导入期间的源码编译次数 | 5,257 | 0 |

用 `-X pycache_prefix` 指向一个空目录来运行预编译镜像，源码编译又回来了。包和源码没有变；加载器找不到自带的字节码了。

## 编译器时间解释了大部分导入节省

在 Docker 之外的一个独立 vLLM 安装中，有效字节码把插桩的服务 CLI 导入从 **12.20 秒降到 5.01 秒**，节省 7.19 秒。没有缓存时，Python 在 5,118 次源码编译器调用中花了 6.99 秒；有缓存时，此类调用为零。编译占了该导入差距的大部分。这一每条件单次运行的诊断并不能划分完整的服务器启动节省。

另一项重复研究在 Docker 之外一个已发布的 vLLM 0.28.0 安装上测量了不带编译器插桩的导入。每个导入根都有改善：

![torch、transformers、vLLM 和服务 CLI 的全新进程导入测量。每个根独立测量，分别带与不带字节码。](https://vllm.ai/blog-assets/figures/2026-09-22-python-bytecode-startup/import-times.png)

torch、transformers、vLLM 和服务 CLI 的全新进程导入测量。每个根独立测量，分别带与不带字节码。

*每条件三个全新进程，被测 Python 和原生库文件驻留内存，无编译器插桩。这些是与上面诊断相互独立的观测。点是观测值；短横线是中位数。每个导入包含其依赖，因此各行不可相加。*

在这个 vLLM 版本中，`import vllm` 已经会加载 Dynamo、Inductor 和 SymPy；单纯的 `import torch` 不会加载它们。大部分源码属于依赖，但 vLLM 的导入路径决定了何时加载。

在一项单独的纯编译器测试中，我使用了 traced 的服务 CLI 语料：5,118 个文件、78.6 MB 源码。这个安装与上面的 Docker 构建不同，后者编译了 5,257 个文件。我在计时前把语料读入内存，直接测 Python 编译器：

```
# Read and verify the sources before starting the clock.
for filename, source_bytes in preloaded_sources:
    compile(source_bytes, filename, "exec", dont_inherit=True, optimize=0)
```

编译并丢弃这些代码对象在三次全新进程遍历中的中位耗时为 6.30 秒，当前线程 CPU 时间也是 6.30 秒。计时循环内没有文件读取、模块执行或字节码写入。这是独立的编译器中位数；上面的 6.99 秒是在真实导入中带每次调用计时钩子测得的。

## 即使源文件已在内存中，节省依然存在

当同样的 8.85 GB 已安装 Python 与共享库文件在两种条件下都已驻留内存时，预编译字节码每次服务器启动仍节省 9–12 秒。把这些文件保持在 OS 页缓存中并没有消除节省。

更快的第二次启动并不能确立原因：第一次可能已经预热了文件系统页并写入了 `.pyc` 文件。在同一解释器中重复导入还会复用 `sys.modules`。

在这项测试中，我直接从 Linux Python 安装启动 `vllm serve`，在 Docker 之外。我在每次全新启动前验证驻留，然后测量启动到第一个正确 HTTP 响应的时间。不涉及镜像拉取。一个条件以预编译的包 `.pyc` 文件开始；另一个条件中测试的包安装里一个也没有。

启动到第一个正确响应的时间，无预编译包缓存时为 54.7–60.6 秒，有缓存时为 44.6–48.4 秒。三组配对节省分别为 10.13、9.35 和 12.23 秒。全部六次启动都返回了正确响应。

正常的字节码写入和父/子缓存复用保持启用，因此这里测量的不只是编译器本身。它还使用了与配对镜像实验不同的 vLLM 构建、Python 构建、CPU 限制和计时边界。结果不可相加。这些是单主机观测；CPU 频率和热状态未固定。

## 在镜像中使用

对你自己的镜像，在安装运行时包的 uv 命令之前设置 `UV_COMPILE_BYTECODE=1`，然后重新构建。

主要的陷阱是已有的基础镜像。后续的 uv 命令是否也会编译从 `FROM` 继承的包，取决于命令和 uv 版本。检查最终镜像，并用运行时 Python 的 [compileall](https://docs.python.org/3.12/library/compileall.html) 准备缺失的缓存。在阶段之间复制包时，源码和字节码都要保留。添加 `-O` 或更改运行时缓存路径会改变 Python 查找哪些文件。[方法补充](https://github.com/matteso1/vllm-project.github.io/blob/b1f2f36fb78dde29b85056b92dd78f995a7c340b/assets/figures/2026-09-22-python-bytecode-startup/METHODS.md#final-image-diagnostic)包含缓存覆盖率命令和兼容性注意事项。

在前面那项配对镜像测试中，多出的 153 MB 在缓慢的镜像拉取时可能有影响。已缓存这些层的节点在启动另一个容器时可以避免那次传输。构建时间开销未单独测量。在前面那项独立安装中，缓存的服务 CLI 导入仍需约五秒；模块初始化仍是有待研究的工作。

[方法与测量](https://github.com/matteso1/vllm-project.github.io/blob/b1f2f36fb78dde29b85056b92dd78f995a7c340b/assets/figures/2026-09-22-python-bytecode-startup/METHODS.md)给出了确切的环境、运行顺序、控制和局限，附有 [JSON](https://github.com/matteso1/vllm-project.github.io/blob/b1f2f36fb78dde29b85056b92dd78f995a7c340b/assets/figures/2026-09-22-python-bytecode-startup/supplementary-measurements.json) 和 [CSV](https://github.com/matteso1/vllm-project.github.io/blob/b1f2f36fb78dde29b85056b92dd78f995a7c340b/assets/figures/2026-09-22-python-bytecode-startup/measurements.csv) 数据。感谢 Simon Mo 督促我控制页缓存并单独给编译器计时。
