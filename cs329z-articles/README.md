# Stanford CS329Z: Engineering AI Agents（EN 原文层）

课程站 [cs329z.stanford.edu](https://cs329z.stanford.edu/)（Fall 2026，Diyi Yang / Michael Ryan / John Yang）——compound AI systems 工程课，CS329A 姊妹课。中文层见 [cs329z-articles-zh/](../cs329z-articles-zh/)。


**状态说明**（2026-12-21）：本地已有 17 份课程讲义 PDF 及文本抽取（lecture01–19，课程页面列出的 lecture14、lecture16 的 PDF 仍未公开，返回 404）。第一讲课件与第一讲视频逐字稿均已完成中文翻译：逐字稿取自视频的英文 CC 字幕轨（69 分 36 秒，按 14 个章节和时间戳分段），存于 `videos/`。其余讲义待译。课程视频字幕需在本机 Chrome 已登录 YouTube 的状态下用 `yt-dlp --cookies-from-browser chrome --ignore-no-formats-error --no-simulate` 获取，无登录态时所有客户端都会被要求登录。课程主页、第一讲视频与课件的中文导读见[智能体学习资料索引](../article-indexes/agent-learning-resources.md)。

讲义 PDF 文本抽取存于 `slides/`，视频逐字稿存于 `videos/`。

<!-- BEGIN GENERATED INDEX -->

> 原文归档 **22** 份 · 中文 **22** 份 · 待译 **0** 份 · [中文目录](../cs329z-articles-zh)

## 归档目录

### pages

| 日期 | 标题 | 归档入口 | 状态 |
|---|---|---|---|
| — | CS 329Z: Engineering AI Agents | [中文](../cs329z-articles-zh/pages/index.md) · [原文归档](pages/index.md) · [出处](<https://cs329z.stanford.edu/>) | 译文 |
| — | CS 329Z: Engineering AI Agents | [中文](../cs329z-articles-zh/pages/logistics.md) · [原文归档](pages/logistics.md) · [出处](<https://cs329z.stanford.edu/logistics.html>) | 译文 |
| — | CS 329Z: Engineering AI Agents | [中文](../cs329z-articles-zh/pages/project.md) · [原文归档](pages/project.md) · [出处](<https://cs329z.stanford.edu/project.html>) | 译文 |

### slides

| 日期 | 标题 | 归档入口 | 状态 |
|---|---|---|---|
| 2026-12-02 | Proactive Agents | [中文](../cs329z-articles-zh/slides/lecture19.md) · [原文归档](slides/lecture19.md) · [出处](<https://web.stanford.edu/class/cs329z/slides/lecture19.pdf>) | 译文 |
| 2026-11-30 | Coding & Software Agents | [中文](../cs329z-articles-zh/slides/lecture18.md) · [原文归档](slides/lecture18.md) · [出处](<https://web.stanford.edu/class/cs329z/slides/lecture18.pdf>) | 译文 |
| 2026-11-18 | Agent Safety & Guardrails | [中文](../cs329z-articles-zh/slides/lecture17.md) · [原文归档](slides/lecture17.md) · [出处](<https://web.stanford.edu/class/cs329z/slides/lecture17.pdf>) | 译文 |
| 2026-11-11 | LLM-as-Judge & Evaluation Infrastructure | [中文](../cs329z-articles-zh/slides/lecture15.md) · [原文归档](slides/lecture15.md) · [出处](<https://web.stanford.edu/class/cs329z/slides/lecture15.pdf>) | 译文 |
| 2026-11-04 | Evaluation Fundamentals & Benchmark Design | [中文](../cs329z-articles-zh/slides/lecture13.md) · [原文归档](slides/lecture13.md) · [出处](<https://web.stanford.edu/class/cs329z/slides/lecture13.pdf>) | 译文 |
| 2026-11-02 | Data Selection & Quality | [中文](../cs329z-articles-zh/slides/lecture12.md) · [原文归档](slides/lecture12.md) · [出处](<https://web.stanford.edu/class/cs329z/slides/lecture12.pdf>) | 译文 |
| 2026-10-28 | What Data Do Agents Need? | [中文](../cs329z-articles-zh/slides/lecture11.md) · [原文归档](slides/lecture11.md) · [出处](<https://web.stanford.edu/class/cs329z/slides/lecture11.pdf>) | 译文 |
| 2026-10-26 | Guest Lecture: Terminal-Bench | [中文](../cs329z-articles-zh/slides/lecture10.md) · [原文归档](slides/lecture10.md) · [出处](<https://web.stanford.edu/class/cs329z/slides/lecture10.pdf>) | 译文 |
| 2026-10-21 | Optimization | [中文](../cs329z-articles-zh/slides/lecture09.md) · [原文归档](slides/lecture09.md) · [出处](<https://web.stanford.edu/class/cs329z/slides/lecture09.pdf>) | 译文 |
| 2026-10-19 | Multi-Agent Systems | [中文](../cs329z-articles-zh/slides/lecture08.md) · [原文归档](slides/lecture08.md) · [出处](<https://web.stanford.edu/class/cs329z/slides/lecture08.pdf>) | 译文 |
| 2026-10-14 | Agent Memory Architectures | [中文](../cs329z-articles-zh/slides/lecture07.md) · [原文归档](slides/lecture07.md) · [出处](<https://web.stanford.edu/class/cs329z/slides/lecture07.pdf>) | 译文 |
| 2026-10-12 | Agent Design Patterns & Scaffolds | [中文](../cs329z-articles-zh/slides/lecture06.md) · [原文归档](slides/lecture06.md) · [出处](<https://web.stanford.edu/class/cs329z/slides/lecture06.pdf>) | 译文 |
| 2026-10-07 | Frameworks & Orchestration | [中文](../cs329z-articles-zh/slides/lecture05.md) · [原文归档](slides/lecture05.md) · [出处](<https://web.stanford.edu/class/cs329z/slides/lecture05.pdf>) | 译文 |
| 2026-10-05 | Tool Use & Function Calling | [中文](../cs329z-articles-zh/slides/lecture04.md) · [原文归档](slides/lecture04.md) · [出处](<https://web.stanford.edu/class/cs329z/slides/lecture04.pdf>) | 译文 |
| 2026-09-30 | Retrieval-Augmented Generation (RAG) | [中文](../cs329z-articles-zh/slides/lecture03.md) · [原文归档](slides/lecture03.md) · [出处](<https://web.stanford.edu/class/cs329z/slides/lecture03.pdf>) | 译文 |
| 2026-09-28 | LLMs for Builders | [中文](../cs329z-articles-zh/slides/lecture02.md) · [原文归档](slides/lecture02.md) · [出处](<https://web.stanford.edu/class/cs329z/slides/lecture02.pdf>) | 译文 |
| 2026-09-23 | Introduction — What Are Agentic Systems? | [中文](../cs329z-articles-zh/slides/lecture01.md) · [原文归档](slides/lecture01.md) · [出处](<https://web.stanford.edu/class/cs329z/slides/lecture01.pdf>) | 译文 |
| — | paper_video | [中文](../cs329z-articles-zh/slides/paper_video.md) · [原文归档](slides/paper_video.md) · [出处](<https://web.stanford.edu/class/cs329z/assignments/paper_video.pdf>) | 译文 |

### videos

| 日期 | 标题 | 归档入口 | 状态 |
|---|---|---|---|
| 2026-11-09 | What Are AI Agents? Agentic Systems Explained \| Stanford CS329Z Lecture 1 with Diyi Yang | [中文](../cs329z-articles-zh/videos/lecture01.md) · [原文归档](videos/lecture01.md) · [出处](<https://www.youtube.com/watch?v=DGI4vucR71w>) | 转写译文 |

<!-- END GENERATED INDEX -->
