---
title: "在 Dagster Labs 使用 Codex 制作教育内容"
title_en: "Using Codex for education at Dagster Labs"
date: 2025-10-27
source: https://developers.openai.com/blog/codex-for-documentation-dagster/
crawled: 2026-12-22
translated: 2026-12-22
---

# 在 Dagster Labs 使用 Codex 制作教育内容

> 原文：[Using Codex for education at Dagster Labs](https://developers.openai.com/blog/codex-for-documentation-dagster/) · OpenAI 开发者博客

在 [Dagster Labs](https://dagster.io)，我们为数据工程师、机器学习工程师和分析师制作大量技术教育内容，帮助他们更好地使用 Dagster——一个开源的工作流编排框架。由于用户的技术背景各异，我们发现必须以合适的技术深度来匹配每一类读者。

在这篇文章中，我将分享我们如何使用 OpenAI 的 Codex 来加速文档编写、在不同内容媒介之间做转换，甚至衡量文档的完备程度。

## CONTRIBUTING.md 文件的力量

为了让社区成员和内部工程师更方便地贡献文档，我们全面重写了 [CONTRIBUTING.md](https://github.com/dagster-io/dagster/blob/3c2d36054f4014ca8316e533975a538d6eff62c4/docs/CONTRIBUTING.md) 文件。令我们意外的是，我们顺带大幅提升了 Codex 的效用。事实证明，在代码库中清晰阐明文档的层级结构、组织方式和编写最佳实践，会带来实实在在的价值——无论对人还是对 AI 都是如此。

```
# Contributing documentation

## Content

### Links

#### Use full paths instead of relative links

Docusaurus doesn't always render relative links correctly, which can result in users seeing intermittent 404s when accessing those links. Use full paths instead of relative links, like this:

```
For more information, see "[Defining assets](https://developers.openai.com/guides/build/assets/defining-assets)".
```

instead of this:

```
For more information, see "[Defining assets](defining-assets)".
```

#### Use non-trailing slash links to Dagster docs

e.g. use `/guides/build/assets/defining-assets` instead of `/guides/build/assets/defining-assets/`.

**Context:** Links to Dagster docs with trailing slashes automatically redirect to non-trailing slash links. While that's helpful for docs links we don't control, too many redirects on our own pages can confuse search engines and cause SEO issues.

### API documentation

...
```

Codex 的表现好坏，取决于你为它搭的脚手架。一份结构良好的 CONTRIBUTING.md 既是给人看的文档，也是给 AI 的地图。

## 用 Codex 理解代码

除了写文档，Codex 还可以充当随叫随到的代码讲解员。对开发者布道师和技术写作者来说，这一点弥足珍贵。在开源项目或工程师众多的项目中，要跟上所有正在开发的功能及其工作原理往往很难，对规模较小的布道师和写作团队来说尤其如此。我们发现，Codex 提供的一些最有价值的帮助，是解释 pull request，或者让它指向代码库的某一部分并要求它讲解。

我们摸索到的一个技巧，是在 Codex 里借助 `gh` 命令来解释 pull request：让它审查 PR 的描述和 diff，总结这个功能为什么要这样实现，并解释应如何把它暴露给最终用户。

## monorepo 的力量

这也许是个有争议的观点，但我是 monorepo 的坚定拥护者。当上下文是关键时，把所有内容放在同一个仓库里触手可及，会大大降低获取所需内容的难度。对 Codex 而言，这就意味着完整的上下文：代码、文档和示例全都集中在一处。

虽然有人担心 Codex 这类工具在大型仓库上会遇到扩展瓶颈，但我发现事实并非如此。通过在 Codex 中使用文件引用（`@`），你可以先指定一个初始的子目录或文件，再让它进一步探索。而且，把框架代码和文档放在同一个仓库里有实实在在的好处。这种配置让我们可以提示 Codex 阅读框架代码并起草初始的文档骨架，然后由我们来精修。

下面这个例子里，我们提示 Codex 审查一个已有的 pull request，并在文档中补充一节，说明这些环境变量在配置部署时究竟有什么用处。

```
>_ You are using OpenAI Codex in ~/src/dagster

 To get started, describe a task or try one of these commands:

 /init - create an AGENTS.md file with instructions for Codex
 /status - show current session configuration and token usage
 /approvals - choose what Codex can do without approval
 /model - choose what model and reasoning effort to use

▌ Review the changes made in pull request 32557 using `gh pr diff <number>`, review the environment
▌ variables that were introduced and already exist for configuring the gRPC server, then update
▌ docs/docs/deployment/oss/oss-instance-configuration.md  page to outline the configuration options.

> I’ll fetch the diff for PR 32557 and scan for added/updated gRPC-related
  environment variables, then cross-check with existing env var usage in the
  repo.

• Ran gh pr diff 32557 | sed -n '1,200p'

• Ran gh pr diff 32557 | sed -n '200,400p'

• Explored
  └ Search DAGSTER_GRPC_[A-Z_]+ in dagster
    Read api.py, code_server.py, oss-instance-configuration.md
    Search DAGSTER_CODE_SERVER_[A-Z_]+
    Read constants.py
    Search DAGSTER_(REPOSITORY|SCHEDULE|SENSOR)_GRPC_TIMEOUT_SECONDS|
           DAGSTER_GRPC_SHUTDOWN_GRACE_PERIOD in dagster
    Read proxy_server_manager.py

> Next, I’ll expand the gRPC servers section of the instance configuration docs
  to include API gRPC server variables and communication timeouts/limits, keeping
  style consisten

  ...
```

你可以在 [dagster-io/dagster # 32558](https://github.com/dagster-io/dagster/pull/32558) 找到这次会话产出的 pull request。

## 在内容媒介之间转换

不同的读者偏好不同的学习形式，但底层的思想往往是一致的。因此，我们产出多种媒介形态的内容：博客文章、教程、在线课程、YouTube 视频等等。这些材料的核心内容常常相同，只是依据目标读者的不同而以不同方式呈现。

Codex 在这些媒介之间的转换上表现得格外出色。比如，把一篇教程改写成 YouTube 视频的文字稿；或者把一篇偏底层的教程稍作抽象，改写成一篇博客文章。在下面的截图中，你可以看到一个提示词示例：把我们的一个示例项目变成一份视频文字稿。这种方式在保持各渠道信息一致的同时，节省了数小时的重写时间。

```
>_ You are using OpenAI Codex in ~/src/dagster

▌Review the example project: examples/docs_projects/project_dagster_modal_pipes
▌and produce a video transcript to teach users the core Dagster and Modal concept
▌covered. Break the transcript into sections, and include code snippets to be
▌showcased in the video. The prose of the script should be fun but professional.
▌Save this to MODAL_VIDEO_TRANSCRIPT.md.

> I’m going to scan the example project to understand its structure and code
  before drafting the video transcript.

• Ran
  └ bash -lc 'ls -la' bash -lc 'ls -la examples/docs_projects/
        project_dagster_modal_pipes' bash -lc "rg --files examples/docs_projects/
        project_dagster_modal_pipes | sed -n '1,120p'"

• Explored
  └ List project_dagster_modal_pipes
    Search rg --files examples/docs_projects/project_dagster_modal_pipes
    Read README.md, definitions.py, __init__.py, resources.py, constants.py,
         feeds.py, pipeline_factory.py, summarize.py, config.py, transcribe.py,
         hello_dagster.py, verify_cloud_mount.py

• Added MODAL_VIDEO_TRANSCRIPT.md (+335 -0)
```

完整的视频文字稿请看[这里](https://gist.github.com/cmpadden/a371c1300bdc42601a77b3eefb938483)！

## 评估文档覆盖率

我们使用 Codex 的一个更具实验性的方式，是把它当作人类理解力的代理指标。

以文档作为事实来源和 Codex 的基础上下文，我们就可以让它生成代码。例如，人们常用 Dagster 来运行和观测他们的 dbt 数据模型，并与其他数据处理代码配合使用。

通过提示 Codex 参考文档并为这个项目生成代码，我们随后可以在生成的代码上运行测试套件，检查它是否按预期工作。如果一切符合预期，我们就可以认为文档对所需内容的覆盖是充分的。如果 Codex 能纯粹依据我们的文档生成可运行的代码，这就是一个强烈的信号，说明人类同样可以做到——这成了文档完备度的一个间接度量。

## 总结

总而言之，Dagster 团队发现 Codex 在创建、审查和转换教育内容方面帮助巨大。它让我们突破了原有的产能上限，帮助我们在框架演进过程中确保文档覆盖充分，而更重要的是，它让我们能够更轻松地支持我们的社区。

Codex 凸显了上下文和结构有多么重要。对我们来说，这意味着持续打磨文档架构，让人和 AI 都能轻松导航。这个由 AI 驱动的反馈回路，既改善了我们的内容创作方式，也改善了用户生成框架代码的方式。随着 AI 工具的演进，文档、代码与自动化之间的界限会日渐模糊。那些把文档当作结构化数据来对待的团队，将占据巨大的优势。
