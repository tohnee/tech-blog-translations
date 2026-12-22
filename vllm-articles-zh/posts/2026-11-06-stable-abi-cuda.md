---
title: "将 vLLM 迁移到 LibTorch Stable ABI"
title_en: "Migrating vLLM to the LibTorch Stable ABI"
date: 2026-11-06
source: https://vllm.ai/blog/2026-11-06-stable-abi-cuda
crawled: 2026-12-22
translated: 2026-12-22
---

# 将 vLLM 迁移到 LibTorch Stable ABI

> 原文：[Migrating vLLM to the LibTorch Stable ABI](https://vllm.ai/blog/2026-11-06-stable-abi-cuda) · vLLM 博客

作者：vLLM 团队、Red Hat PyTorch 团队与 Meta PyTorch 团队

### 引言

vLLM 高度依赖 PyTorch，其 C++ 后端会频繁调用 LibTorch。因此，即使 API 保持不变，LibTorch 二进制接口的变更也可能要求 vLLM 重新构建并重新链接。能不能在更新 LibTorch 的同时不重建 vLLM？这正是 LibTorch Stable ABI 的用武之地。有了 LibTorch Stable ABI，更新 LibTorch 无需为了继续使用它而重建或更新 vLLM，我们只需换掉 torch 的 wheel，再把它直接导入我们的 vLLM 包即可。自 v0.33.0 起，vLLM 发布的 CUDA wheel 均为 LibTorch ABI Stable。

![不稳定导入](https://vllm.ai/blog-assets/figures/2026-11-06-stable-abi-cuda/unstable_import-v4.png)

不稳定导入

![稳定导入](https://vllm.ai/blog-assets/figures/2026-11-06-stable-abi-cuda/stable_import-v4.png)

稳定导入

**左：**非稳定 ABI——新版 torch 要求 vLLM 重建。**右：**稳定 ABI——vLLM 可以直接导入新版 torch。

*注意：vLLM 与 PyTorch 之间的兼容性仍取决于其他因素，包括 Python API、GPU 相关要求（如最低支持的 CUDA 版本）以及第三方依赖。LibTorch Stable ABI 解决的是二进制兼容性，并不能消除这些其他约束。*

### 什么是 LibTorch Stable ABI？

应用二进制接口（ABI）定义了编译后的代码如何与一个库交互：函数如何被调用、数据如何布局、符号如何命名。即使一个 API 在源代码里看起来完全相同，ABI 变更也可能迫使扩展重新构建。稳定 ABI 会在相互兼容的版本之间保留一组受支持的二进制接口，因此使用这些接口的扩展无需重建即可继续工作。

PyTorch 的 LibTorch Stable ABI 分为三层：一个暴露精选 LibTorch API 的稳定 C 垫片（shim）、让垫片更易使用的 C++ 包装，以及不链接 `libtorch.so` 的 `torch::headeronly` headeronly 工具。

![LibTorch Stable](https://vllm.ai/blog-assets/figures/2026-11-06-stable-abi-cuda/libtorch_stable.png)

LibTorch Stable

### Stable ABI 为什么重要

在 Stable ABI 出现之前，每个新版 PyTorch 发布都可能要求重建 vLLM，从而拖慢对新版本及其特性的支持。有了 Stable ABI，同一个 vLLM wheel 可以在相互兼容的多个 PyTorch 版本上工作，让用户更早完成升级，也减少了发行版打包者的重建工作。对开发者来说，这意味着你可以先更新并重建 PyTorch，再在 vLLM 中测试这些改动，而无需重建 vLLM。

![非稳定 ABI 示意图](https://vllm.ai/blog-assets/figures/2026-11-06-stable-abi-cuda/unstable_vllm-v4.jpg)

非稳定 ABI 示意图

![稳定 ABI 示意图](https://vllm.ai/blog-assets/figures/2026-11-06-stable-abi-cuda/stable_vllm-v4.jpg)

稳定 ABI 示意图

***左：**LibTorch 一变，vLLM 就得跟着变。**右：**vLLM 可以独立于 LibTorch 变化。*

### 权衡

LibTorch Stable ABI 只覆盖 LibTorch 全部能力的一个有限子集。许多常用算子已经可以通过 C 垫片和更高层的 C++ 便捷包装使用，但并非全部。例如，在迁移期间 `is_pinned()` 就没有对应的稳定接口。所幸还有一个通用目的的 `torch_call_dispatcher` C 垫片，让我们能以 ABI 稳定的方式经 dispatcher（算子调度器）调用 ATen 算子！它让我们既保持行为不变，又实现了 ABI 稳定。这次迁移也帮助 PyTorch 了解了哪些 API 最常被使用，在 2.14 版本中他们为 `is_pinned()` 增加了稳定的 C++ 方法。

**迁移前：直接调用 LibTorch 方法**

```
if (cpu_tensor.is_pinned())
```

**迁移后：ABI 稳定的 dispatcher 调用**

```
std::array<StableIValue, 2> is_pinned_stack{
    torch::stable::detail::from(cpu_tensor),
    torch::stable::detail::from(std::nullopt)};
TORCH_ERROR_CODE_CHECK(torch_call_dispatcher(
    "aten::is_pinned", "", is_pinned_stack.data(), TORCH_ABI_VERSION));
if (torch::stable::detail::to<bool>(is_pinned_stack[0]))
```

第二个权衡是少量额外的 host 侧开销。稳定的 C 垫片带来了类型转换开销，对一些依赖 `torch_call_dispatcher` 的包装来说，还有算子查找和装箱（boxing）的开销。这些开销通常可以忽略，并且在 CUDA Graphs 预热之后就会消失，但在 eager 模式下反复启动非常快的内核时，它可能会有影响。迁移过程中我们没有观察到明显的运行时回退。

### 将 vLLM 迁移到 Stable ABI

我们把迁移到 Stable ABI 的工作拆成了若干步骤：

1. **评估现状**

首先，我们评估了以当时可用的稳定 API，vLLM 能否完成迁移。我们盘点了它的 PyTorch API 调用，找出了缺口，并规划了填补缺口所需的稳定 API。这项工作概述于最初的 [RFC](https://github.com/vllm-project/vllm/issues/26946)，内容是将 vLLM 的 CUDA 构建改为使用 LibTorch Stable ABI。

2. **把 AutogradFunctions 和 meta 函数迁移到 Python**

截至目前，LibTorch Stable ABI 还不支持稳定的 SymInt，因此 meta 函数需要改用 Python 而非 C++ 编写。幸运的是，vLLM 的大部分 meta 函数本来就在 Python 里，把少数几个不在其中的迁过去相当简单，也让项目更加一致。类似地，Stable ABI 不暴露 PyTorch 的 autograd 机制，所以 AutogradFunctions 也需要用 Python 编写。对 vLLM 这样的推理引擎来说影响不大，但如果实现了反向传播函数，它就必须放在 Python 里。

3. **搭建必要的脚手架**

vLLM 是个很大的项目，仅 CUDA 构建就有超过 175 个 .cpp/.cu 源文件外加 120 多个头文件，一次性迁移全部会难以操作也难以评审。于是我们创建了一个独立的稳定库（见第一个迁移 [PR #31509](https://github.com/vllm-project/vllm/pull/31509/changes#diff-1e7de1ae2d059d21e1dd75d5812d5a34b0222cef273b7c3a2af62eb747f9d20a) 中 CMakeLists.txt 的改动），然后分批地把内核迁入这个库。`TORCH_TARGET_VERSION` 构建标志会在新库包含任何非稳定的 LibTorch 头文件时让构建失败，从而帮助保持新库的 LibTorch ABI 稳定。

![vLLM 从非稳定库向稳定库迁移](https://vllm.ai/blog-assets/figures/2026-11-06-stable-abi-cuda/unstable_to_stable_library.png)

vLLM 从非稳定库向稳定库迁移

*随着稳定库不断长大，非稳定库逐渐缩小直至消失。*

4. **确保算子经 dispatcher 注册**

截至目前，注册 LibTorch Stable 算子需要通过 `STABLE_TORCH_LIBRARY`。如果你已经在通过 `TORCH_LIBRARY` 注册算子（vLLM 正是这么做的），这会非常熟悉。新的稳定注册最大的不同在于，实现需要用 `TORCH_BOX` 包装。它会生成一个适配器，把 C++ 数据类型装箱、拆箱为能够跨越 PyTorch Stable ABI 的通用 StableIValue 类型。

如果你的内核是通过其他机制（例如 pybind11）注册的，我们建议先把注册方式转换为 `TORCH_LIBRARY`，再通过 `STABLE_TORCH_LIBRARY` 注册（下文**一路上的挑战**一节有更多介绍）。

5. **把每个源文件迁移到稳定 API**

第 1–4 步就位之后，我们就可以把每个源文件迁移到稳定 API。我们引入的任何 PyTorch 头文件都应来自 C++ 稳定包装、headeronly 工具或 C 垫片本身：

- `torch/csrc/stable`
- `torch/headeronly`
- `torch/csrc/stable/c/shim.h`（或 `torch/csrc/inductor/aoti_torch/c/shim.h`）

源文件的改动大多是机械性的。例如：

- `torch::Tensor` → `torch::stable::Tensor`
- `at::kInt` → `torch::headeronly::ScalarType::Int`
- `t.view({...})` → `torch::stable::view(t, {...})`

为了帮助迁移源文件，我们为 AI 智能体创建了技能（skills），把现有 API 映射到对应的稳定 API，并标记常见错误，比如与迁移无关的改动。这些技能也支持前面的第 1–4 步。它们在我们的工作中很有用，但我们尚未开发出评估其有效性的评测（见 [abi-stable-skills](https://github.com/janeyx99/abi-stable-skills)）。

6. **验证！**

vLLM 被多个行业的数百万用户使用，我们不想让迁移打断他们的任何流程。因此这份清单里最重要的一步就是**验证**迁移没有带来任何显著变化。这意味着运行相应的单元测试和性能测试，并逐行人工评审每个迁移 diff，确保没有混入预期之外的改动。

除了验证正确性，我们还需要验证新库确实做到了 LibTorch ABI Stable。为此我们使用 [torch-abi-audit](https://pypi.org/project/torch-abi-audit/)（感谢 Ralf Gommers！）。这个工具检查 .so 文件并区分稳定与非稳定的 PyTorch 符号。如果没有非稳定符号，这个库就是 LibTorch ABI Stable 的。它还会报告提供全部所需稳定符号的最低 LibTorch 版本（例如 `min-torch=2.11.0`）。我们用它跟踪迁移进度并检查回退，现在它在 vLLM CI 中用于确保 wheel 保持 LibTorch ABI Stable。

```
torch-abi-audit vllm
Package: vllm
  Root: /workspaces/vllm_container/vllm/vllm
  Torch ABI:   UNSTABLE
  Min torch:   2.11.0
  CPython ABI: mixed
  Extensions:  10
  Bundled libs: 0
  -- extensions --
    [STABLE  ] [abi3-ok               ] _C_stable_libtorch.abi3.so  (stable_shim=88, unstable=0)  min-torch=2.11.0
    [UNSTABLE] [abi3-ok               ] _flashmla_C.abi3.so  (stable_shim=0, unstable=70)
    [UNSTABLE] [abi3-ok               ] _flashmla_extension_C.abi3.so  (stable_shim=0, unstable=68)
    [STABLE  ] [abi3-ok               ] _moe_C_stable_libtorch.abi3.so  (stable_shim=72, unstable=0)  min-torch=2.11.0
    [UNSTABLE] [abi3-ok               ] _qutlass_C.abi3.so  (stable_shim=0, unstable=59)
    [NO-TORCH] [abi3-ok               ] cumem_allocator.abi3.so
    [NO-TORCH] [abi3-ok               ] spinloop.abi3.so
    [UNSTABLE] [uses-private-api      ] third_party/deep_gemm/_C.cpython-312-x86_64-linux-gnu.so  (stable_shim=0, unstable=59)
    [UNSTABLE] [abi3-ok               ] vllm_flash_attn/_vllm_fa2_C.abi3.so  (stable_shim=0, unstable=85)
    [UNSTABLE] [abi3-ok               ] vllm_flash_attn/_vllm_fa3_C.abi3.so  (stable_shim=0, unstable=81)

```

依赖迁移之前的 torch-abi-audit 输出

### vLLM 的构建依赖

只迁移 vLLM 源码并不足以让整个 vLLM wheel 达到 ABI 稳定。要让 wheel 完全稳定，它的编译依赖也必须是 LibTorch ABI Stable 的。vLLM 目前有七个同样依赖 LibTorch 的依赖项，分别是：

| 依赖 | 在 vLLM fork 上已迁移 | 上游已迁移 |
| --- | --- | --- |
| FlashMLA | ✅ | ✅ |
| DeepGEMM | ✅ | 🚧 进行中 |
| FlashAttention-2 | ✅ | 🚧 已有使其稳定的 PR |
| FlashAttention-3 | ✅ | ✅ |
| DeepSelect | ✅ | 🚧 进行中 |
| FlashKDA | ✅ | ❌ |
| QuTLASS | N/A | ✅ |

在树内（in-tree）的 vLLM 代码迁移完成之后，这些依赖项也逐一迁移到了 LibTorch Stable ABI，整个 vLLM CUDA wheel 由此成为 LibTorch ABI Stable。

```
torch-abi-audit vllm
Package: vllm
  Root: /workspaces/vllm_container/vllm/vllm
  Torch ABI:   STABLE
  Min torch:   2.13.0
  CPython ABI: abi3
  Extensions:  13
  Bundled libs: 0
  -- extensions --
    [STABLE  ] [abi3-ok               ] _C_stable_libtorch.abi3.so  (stable_shim=88, unstable=0)  min-torch=2.11.0
    [STABLE  ] [abi3-ok               ] _deepselect_C.abi3.so  (stable_shim=40, unstable=0)  min-torch=2.10.0
    [STABLE  ] [abi3-ok               ] _flashkda_C.abi3.so  (stable_shim=43, unstable=0)  min-torch=2.11.0
    [STABLE  ] [abi3-ok               ] _flashmla_C.abi3.so  (stable_shim=66, unstable=0)  min-torch=2.11.0
    [STABLE  ] [abi3-ok               ] _flashmla_extension_C.abi3.so  (stable_shim=63, unstable=0)  min-torch=2.11.0
    [STABLE  ] [abi3-ok               ] _moe_C_stable_libtorch.abi3.so  (stable_shim=72, unstable=0)  min-torch=2.11.0
    [STABLE  ] [abi3-ok               ] _qutlass_C.abi3.so  (stable_shim=63, unstable=0)  min-torch=2.13.0
    [NO-TORCH] [abi3-ok               ] cumem_allocator.abi3.so
    [NO-TORCH] [abi3-ok               ] fs_io_C.abi3.so
    [NO-TORCH] [abi3-ok               ] spinloop.abi3.so
    [STABLE  ] [abi3-ok               ] third_party/deep_gemm/_C_extension.abi3.so  (stable_shim=85, unstable=0)  min-torch=2.11.0
    [STABLE  ] [abi3-ok               ] vllm_flash_attn/_vllm_fa2_C.abi3.so  (stable_shim=69, unstable=0)  min-torch=2.10.0
    [STABLE  ] [abi3-ok               ] vllm_flash_attn/_vllm_fa3_C.abi3.so  (stable_shim=63, unstable=0)  min-torch=2.10.0

```

依赖迁移之后的 torch-abi-audit 输出

#### 时间线

**2025 年 10 月 15 日**
开启 RFC，开始讨论向 Stable ABI 迁移。[RFC](https://github.com/vllm-project/vllm/issues/26946)

**2025 年 11 月 13 日**
把 C++ meta 函数改写为 Python。[PR #28595](https://github.com/vllm-project/vllm/pull/28595)

**2025 年 12 月 29 日**
第一个迁移 PR 开启：[PR #31509](https://github.com/vllm-project/vllm/pull/31509)

**2026 年 3 月 19 日**
第一个迁移 PR 关闭。

**2026 年 5 月**
创建 [abi-stable-skills](https://github.com/janeyx99/abi-stable-skills)

**2026 年 6 月**
又有 12 个以上的 PR 合并，vLLM 的树内代码实现 LibTorch ABI Stable。

**2026 年 7 月 27–29 日**
首批将 DeepGEMM 从 pybind11 迁往 Stable ABI 的 PR 开启。

**2026 年 7–9 月**
FlashMLA、QuTLASS、FlashAttention 2、FlashKDA、FlashAttention 3 和 DeepSelect 迁移到 Stable ABI。

**2026 年 10 月 15 日**
DeepGEMM 迁移完成；vLLM CUDA wheel 成为 LibTorch ABI Stable。

### 一路上的挑战

最大的挑战在于跟上一个庞大且快速演进的项目。我们的迁移补丁还在进行中时，上游文件常常发生变化，不得不先更新补丁才能合并。vLLM 的外部依赖也意味着要跨项目协调，并为迁移争取支持。

#### DeepGEMM：一个迁移案例

DeepGEMM 集中了这几类挑战。我们的迁移还在进行时，DeepGEMM 从版本 1 升到了版本 2，并加入了 DeepJIT——另一个依赖 LibTorch、同样需要迁移的项目。随后 vLLM 又从上游 `deepseek-ai/DeepGEMM` 仓库切换到自己的 `vllm-project/DeepGEMM` fork，我们只能在新 fork 上重做迁移。

上游的这些变化只是挑战的一部分。由于 DeepGEMM 通过 pybind11 注册算子，我们还需要先把它的注册迁到 `TORCH_LIBRARY`，才能采用 Stable ABI。例如，`fp8_fp4_paged_mqa_logits` 原来的绑定是：

```
m.def("fp8_fp4_paged_mqa_logits", &fp8_fp4_paged_mqa_logits,
      py::arg("q"), ...,
      py::arg("max_context_len"), ...);
```

其中 `q` 是 `std::tuple<Tensor, std::optional<Tensor>>&`，`max_context_len` 是 `const int&`。为了让这些参数与 `TORCH_LIBRARY` 兼容，我们添加了一个包装函数，分别接收元组的各个元素，并在 C++ 签名中使用 `int64_t`：

```
static torch::Tensor fp8_fp4_paged_mqa_logits(
    const torch::Tensor& q, const c10::optional<torch::Tensor>& q_sf, ...
    const int64_t& max_context_len, ...) {
  return attention::fp8_fp4_paged_mqa_logits(
      std::make_tuple(q, q_sf), ...,
      static_cast<int>(max_context_len), ...);
}
```

现在可以这样用 `TORCH_LIBRARY` 注册：

```
TORCH_LIBRARY_FRAGMENT(deep_gemm, m) {
    m.def("fp8_fp4_paged_mqa_logits(Tensor q, Tensor? q_sf, ..., int max_context_len, ...) -> Tensor");
}

TORCH_LIBRARY_IMPL(deep_gemm, CUDA, m) {
    m.impl("fp8_fp4_paged_mqa_logits", TORCH_FN(fp8_fp4_paged_mqa_logits));
}
```

Python 侧接口在调用注册的算子之前先把元组解开：

```
def fp8_fp4_paged_mqa_logits(q, ..., max_context_len, ...):
    q_fp, q_sf = q[0], q[1]
    return _torch_ops.fp8_fp4_paged_mqa_logits(
        q_fp, q_sf, ..., max_context_len, ...)
```

这样一来，注册可以使用 `TORCH_LIBRARY`，同时不改变面向用户的 API。

DeepGEMM 迁移到 TORCH\_LIBRARY 之后，Stable ABI 迁移就沿用了与其他迁移类似的过程。我们替换了它的非稳定 API 并更新了算子注册：

```
STABLE_TORCH_LIBRARY_FRAGMENT(deep_gemm, m) {
    m.def("fp8_fp4_paged_mqa_logits(Tensor q, Tensor? q_sf, ..., int max_context_len, ...) -> Tensor");
}

STABLE_TORCH_LIBRARY_IMPL(deep_gemm, CUDA, m) {
    m.impl("fp8_fp4_paged_mqa_logits", TORCH_BOX(fp8_fp4_paged_mqa_logits));
}
```

DeepGEMM 是 vLLM 最后一个完成迁移的构建依赖，完成这项工作后，整个 vLLM wheel 都成为了 LibTorch ABI Stable！

### 在更新版本 PyTorch 上的示例运行

```
# stable_abi_demo.py
import os

os.environ.setdefault("VLLM_USE_FLASHINFER_SAMPLER", "0")

import torch
import vllm
from vllm import LLM, SamplingParams

print(f"PyTorch runtime: {torch.__version__}")
print(f"vLLM: {vllm.__version__}")

llm = LLM(
    model="HuggingFaceTB/SmolLM2-135M-Instruct",
    max_model_len=128,
    gpu_memory_utilization=0.1,
    enforce_eager=True,
)
outputs = llm.generate(
    ["The capital of France is"],
    SamplingParams(temperature=0, max_tokens=8),
)
print(outputs[0].outputs[0].text)
```

构建 vLLM 并用 PyTorch 2.14.1 运行这个示例：

```
> python stable_abi_demo.py

PyTorch runtime: 2.14.1+cu132
vLLM: 0.1.dev24716+gcb95d994f.d20261105
Paris. Paris is a city known for
```

把 PyTorch wheel 更新到 `torch==2.15.0`：

```
uv pip install torch==2.15.0 \
  --index-url https://download.pytorch.org/whl/cu132
```

不重建 vLLM，重新运行示例：

```
> python stable_abi_demo.py

PyTorch runtime: 2.15.0+cu132
vLLM: 0.1.dev24716+gcb95d994f.d20261105
Paris. Paris is a city known for
```

*注意：为清晰起见，上述输出中省略了 vLLM 例行的初始化日志、进度条以及无关的弃用警告。*

### 未来工作

现在 vLLM 的 CUDA 构建已经使用 LibTorch Stable ABI，我们的下一步是让 vLLM 的所有构建都达到 ABI 稳定，包括 CPU 和 ROCm 构建。这些迁移比 CUDA 迁移小，但对 vLLM 生态同样重要。ROCm 构建与 CUDA 构建共享许多源文件：hipify 会把 `.cu` 文件转换为 `.hip` 文件，所以这些文件已经在使用 LibTorch Stable ABI，只剩少数 ROCm 专属文件有待迁移。

我们还在扩展稳定 API 的覆盖面，让 vLLM 及其依赖不再需要包装。随着 API 覆盖面的增长，我们也会更新 PyTorch 的上游测试，确保这些 API 保持 LibTorch ABI Stable。

### 致谢主要贡献者

- **vLLM 社区：**[Shengqi Chen](https://github.com/Harry-Chen)（总协调）、[Jiangyun Zhu](https://github.com/ZJY0516)（DeepSelect fork 迁移）、[Thien Tran](https://github.com/gau-nernst)（FlashKDA fork 迁移）、[Roberto L. Castro](https://github.com/LopezCastroRoberto)（上游 QuTLASS 迁移）、[Kaichao You](https://github.com/youkaichao)（路线图），以及评审我们 PR 并提出建议的所有维护者。
- **PyTorch 社区：**[Jane Xu](https://github.com/janeyx99)（项目负责人，fork 与上游两边的 FlashMLA 迁移，[abi-stable-skills](https://github.com/janeyx99/abi-stable-skills) 项目）、[Chris Leonard](https://github.com/cleonard530)（主要迁移工作）、[Mikayla Gawarecki](https://github.com/mikaylagawarecki)（树内源码的早期迁移工作）、[Ralf Gommers](https://github.com/rgommers)（[torch-abi-audit](https://pypi.org/project/torch-abi-audit/) 项目）。
- **DeepSeek：**[Chenggang Zhao](https://github.com/LyricZhao)、[Yichen Yan](https://github.com/oraluben)、[Shengyu Liu](https://github.com/interestingLSY)。
