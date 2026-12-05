# 每日同步作业指导书（DAILY SYNC SOP）

> 本文件是定时任务与人工执行的唯一依据。每天按顺序执行：**检测新文章 → 归档英文原文 → 翻译 → 更新索引 → 提交推送**。
> 工作目录：仓库根目录（本文件所在目录）。

## 通用规则

1. **幂等**：所有步骤以「文件已存在即跳过」为准，重复执行不产生副作用。
2. **串行**：翻译逐篇进行，不并发派发子代理（本机并发配额 ≈1）。
3. **限量**：单日新增文章翻译上限 **10 篇**；如有存量未译（按 `python3 -c` 比对 *-articles 与 *-articles-zh 文件集），每日另补译 **5 篇**；超出部分记入待办，次日继续。（2026-09-14 存量冲刺后：Raschka articles/faq 已全部译完，当前无存量。）
4. **翻译规范**：各来源遵循对应 `TRANSLATION_GUIDE_*.md`（全文完整翻译、术语一致、公式保留 LaTeX、代码块不译）；译文文件名与英文归档一一对应。
5. **归档格式**：英文 markdown 存 `<来源>-articles/posts/<slug>.md`，译文存 `<来源>-articles-zh/posts/<slug>.md`（sglang/claudecode 为平铺无 posts 子目录）。
6. **网络**：本机 curl/WebFetch 对 github/raw/archive.org 经常失败；失败时改用浏览器页面上下文 fetch + node:fs 落盘，或稍后重试一次。禁止使用 webReader 抓正文（会摘要化/幻觉化）。
   - **SOCKS 代理**：系统代理 `127.0.0.1:10808`（scutil --proxy 可查）。curl 加 `--socks5-hostname 127.0.0.1:10808` 可访问 archive.org 等被直连阻断的站点（Wayback CDX 会 504/429 过载，改用 availability API 或稍后重试）。openai.com 直连 403（Cloudflare），走代理也会拿到挑战页，检测以 Wayback 快照为准。
   - kexue.fm 若本网与代理出口均 SSL EOF（IP 封禁），当日跳过。
7. **空跑**：若所有来源均无新文章且无存量待译，直接结束，不做空提交。

## 各来源操作手册（24 源）

### 0a. Claude 博客（claude-blog-articles，86 篇已收）

- 检测：`https://claude.com/sitemap.xml` 中 `/blog/<slug>` 与 `claude-blog-articles/` 比对（claude.com 直连可抓）。
- 抓取：`crawl_claude_fetch.py`；只收技术类文章（筛除客户故事/产品发布/企业合规/活动类，判定标准见 `claude-blog-articles-zh/README.md` 建库说明）。
- 翻译规范：`TRANSLATION_GUIDE_CLAUDE_BLOG.md`。

### 0b. OpenAI 开发者博客（openai-dev-articles，14 篇已收）

- 检测：`developers.openai.com/blog` 直连常被拒——走 SOCKS 代理抓列表或 `index.xml`；仍失败则 Wayback。
- 抓取：`crawl_devcrawl.py`；28 篇中只收技术文（清单见 `openai-dev-articles/titles.md`）。

### 1. OpenAI（openai-articles，71 篇已收）

- 检测（CDX 首抓法，2026-09-14 验证可行）：
  ```bash
  # 走 SOCKS 代理；取每个 URL 的首次抓取时间，≥上次同步日且未收录的才是新文
  curl -sS --socks5-hostname 127.0.0.1:10808 --max-time 240 \
    "https://web.archive.org/cdx/search/cdx?url=openai.com%2Findex%2F*&output=text&fl=original,timestamp&collapse=urlkey&filter=statuscode:200&filter=mimetype:text/html&limit=8000"
  ```
  注意：CDX 默认按时间升序 + collapse=urlkey 取首条=首次抓取；`from=` 窗口查询会混入老文重抓，不可用于判新。limit 截断时对个别候选单独查 `url=openai.com/index/<slug>`。CDX 会间歇 504/429，退避重试（间隔 ≥10s）。
- 归档：取 Wayback 快照 `https://web.archive.org/web/<ts>id_/https://openai.com/index/<slug>/`（curl 需 `--compressed`），正文在嵌套 div（非单一 article），用"按文档序收集 h1/h2/h3/blockquote/div.max-w-none>p"的抽取器；转 markdown 后 `crawl_openai_finalize.py <slug> <url> <category>` 补 frontmatter，再清理尾部 "Keep reading" 等导航段。
- 坑：openai.com 直连 403（Cloudflare，走代理也是挑战页）；webReader 禁用。

### 2. Google 三源（crawl_google.py）

- **DeepMind** `https://deepmind.google/blog/`，已收清单 `deepmind-articles/meta.json`。**注意：2026-09 起 DeepMind 文章迁移到 blog.google/innovation-and-ai/models-and-research/google-deepmind/<slug>/，deepmind.google 旧域 URL 返回 404**——检测需同时看列表页里的 blog.google 交叉链接（detect_new.py 已实现）；抓取用 `crawl_google.extract_bloggoogle`（blog.google 页面 DOM），meta 记 blog.google URL。
- **Gemini** `https://blog.google/products-and-platforms/products/gemini/` 及 `innovation-and-ai/models-and-research/gemini-models/`，清单 `gemini-articles/meta.json`。
- **Google Blog** `https://blog.google/innovation-and-ai/`，清单 `google-blog-articles/meta.json`。
- 检测：**blog.google 列表页是 JS 渲染，裸 HTML 只有栏目链接（检测是盲的）**——必须走 sitemap（`blog.google/sitemap.xml`，需 SOCKS 代理，直连 SSL 断）或 DeepMind 列表页交叉链接兜底。新文章按 `crawl_google.py` 流程抓正文，meta.json 追加条目。

### 3. vLLM（vllm-articles，134 篇已收）

- 检测：`https://blog.vllm.ai/` 列表页 vs `vllm-articles/meta.json`。
- 抓取：`crawl_vllm.py`；原文 HTML 存 `vllm-articles/html/`（工作数据，不入库），转 markdown 存 `posts/`。
- 公式：vLLM 博客用 MathJax SVG，抓取后运行 `regen_vllm_math.py` 把 SVG 还原为 LaTeX 再翻译。

### 4. SGLang / LMSYS（sglang-articles，96 篇已收）

- 检测：`https://lmsys.org/blog/` 索引页 vs 现有 `2024-xx-xx-*.md` 文件名。**已知盲区：列表页 JS 渲染（裸 HTML 无文章链接）、无 feed/sitemap（index.xml/feed.xml/sitemap.xml 均 404 或空）**——检测失败时改用浏览器渲染页面人工核对，或对比近期已知 slug 前缀（日期-开头）。
- 抓取：LMSYS 博客为 GitHub Pages，优先从其 GitHub 源取 markdown；`blog.sglang.io` 长期不可达，不要依赖。

### 5. Claude Code / Anthropic（claudecode-articles，25 篇已收）

- 检测：anthropic.com 工程/新闻页 vs `claudecode-articles/_crawl_report.json`。
- 抓取：参照 `build_claudecode_archive.py`。

### 6. Lilian Weng（lilianweng-articles，52+FAQ 已收）

- 检测：GitHub 仓库 `lilianweng/lilianweng.github.io` 的 `_posts/` 目录（比网页源更早更新）。
- 抓取：直接取仓库内 markdown 原文（jekyll frontmatter 保留），新文归档到 `lilianweng-articles/posts/` 后翻译。

### 7. Sebastian Raschka（sebastianraschka-articles，319 篇已收、已全部译完）

- 检测：`https://sebastianraschka.com/sitemap.xml` 中 `/(blog|articles)/<年>/<slug>.html` 与归档文件（按年份子目录、无 .html 后缀）比对，参见 `detect_new.py`。
- 抓取：`crawl_raschka.py`（`fetch_one(url)` 可直接复用）。
- faq/ 是问答短文（中位 3KB），批量翻译时可 15 篇/子代理。

### 8. 苏剑林《科学空间》（sujianlin-articles，1336 篇已收，中文原文）

- 检测：`https://kexue.fm/archives/` 归档页翻到最新，对比 `sujianlin-articles/INDEX.md`。
- 抓取：`fetch_sujianlin.py`；**严格串行、每请求间隔 ≥3 秒**，遇到 403 Cookie 挑战或 SSL EOF 立即停止当日抓取（已被封），次日再试。
- 仅归档不翻译；新文按分类放入对应子目录（文件名 `文章ID-标题.md`），专题索引仍由 `build_sujianlin_readme.py` 根据转换报告更新，来源目录由统一命令生成。

### 9. SemiAnalysis（semianalysis-articles，330 篇已收，2026-09-15 建库）

- 站点结构：`semianalysis.com`（WordPress 旧站）全站 301 到 **newsletter.semianalysis.com**（Substack 自定义域，直连可抓）；WP 的 `sitemap.xml` 是遗留数据，不要用它判新。`semianalysis.substack.com` 本网 SSL 不通，勿用。
- 检测：`https://newsletter.semianalysis.com/api/v1/archive?sort=new&offset=<N>&limit=12` 翻页枚举，对比 `semianalysis-articles/src/_index.json` 里的 slug 集；新 slug 即新文。
- 抓取：`crawl_semianalysis.py`（幂等可续传；单篇 API `/api/v1/posts/<slug>`）→ `convert_semianalysis.py` 转 markdown 并更新 `meta.json`。
- **付费墙**：`audience: only_paid` 的文章 API 只给付费墙前的公开预览（SemiAnalysis 预览很长，中位 ~21KB），归档与译文均带 🔒/⚠️ 标注；`audience: everyone` 才是全文。判新时两类都收。
- 翻译规范：`TRANSLATION_GUIDE_SEMIANALYSIS.md`；索引 `semianalysis-articles-zh/README.md`（按收尾步骤生成）。

### 10. 大模型厂商十源（2026-09-22 建库完成；Meta AI 博客 538 篇全量译毕，`TRANSLATION_GUIDE_AI_VENDORS.md` 统一规范）

| 源 | 目录 | 检测与抓取 |
|---|---|---|
| Qwen | qwen-articles | GitHub `QwenLM/QwenLM.github.io` tarball（Hugo 双语：`index.md`+`index.zh.md` 官方中文，零翻译） |
| DeepSeek | deepseek-articles | `api-docs.deepseek.com/sitemap.xml` 的 `/news/`；中文版 `/zh-cn/news/<slug>`（官方双语） |
| Thinking Machines | thinkingmachines-articles | `thinkingmachines.ai/sitemap.xml`（直连可抓） |
| MiniMax | minimax-articles | `minimax.io/blog`（SSR）；minimaxi.com 为 SPA 不可抓 |
| 智谱 | zhipu-articles | HF `zai-org/<model>/raw/main/README.md` + `api.github.com/repos/THUDM/<repo>/readme`；chat.z.ai/bigmodel.cn 均为 SPA |
| 小米 MiMo | xiaomi-articles | GitHub `XiaomiMiMo` org README + releases |
| StepFun | stepfun-articles | GitHub `stepfun-ai` org（官网/stepfun.ai 均不可抓） |
| Ling | ling-articles | GitHub `inclusionAI` org |
| xAI | xai-articles | x.ai/news 直连 403，走 Wayback CDX（`filter=mimetype:text/html`） |
| Meta AI | meta-ai-articles | ai.meta.com 断连；老模板快照在 **ai.facebook.com 域**（2021-2023 `_7g40` 容器有效），2024+ 新模板 h1 锚定文本抽取；`crawl_meta_ai.py` 可续传 |

- arXiv 旗舰论文：`arxiv.org/html/<id>` 转 md 归档 `<源>-articles/papers/`；参考文献整体保留英文。
- 索引与校验使用收尾步骤中的统一命令。
- **每日检测（2026-09-23 起）**：`python3 detect_new.py` 已含全部 23 源（厂商组可 `--vendors` 单跑）。降噪口径：智谱只报 GLM-5+ 主力并排除 FP8/BF16 量化变体（slug 归一化 GLM-5.2→hf-glm-5-2）；小米/StepFun/Ling 只报近 7 日新建 repo（辅助 repo 词表排除 + 主模型名前缀）；xAI=CDX 未收录 slug；Meta AI=CDX 首抓≥近 7 日；SemiAnalysis=archive API 前 24 篇。**存量口径待定**（扩库需人工决策）：智谱 GLM-4.x 老卡、StepFun/Ling 建库未收存量 repo（Step3/Step-3.5-Flash 等）、meta-ai 老格式存量文。


### 11. Stanford CS329A 课程（cs329a-articles，36 篇已收，2026-09-23 建库）

- 课程站 `cs329a.stanford.edu` 直连可抓（单页站 + pastprojects.html）；讲师更新日程表时重抓 `pages/index.md`。
- 指定阅读：日程表内 arXiv 链接（32 篇）+ 2 篇 DeepMind PDF（AlphaCode 2 / AlphaEvolve，`storage.googleapis.com` 直连可下，pypdf 抽取文本）；新阅读按 `arxiv.org/html/<id>` 归档到 `papers/`。
- 翻译规范 `TRANSLATION_GUIDE_CS329A.md`（沿用 AI_VENDORS 的 arXiv 约定 + PDF 抽取文本约定）；索引 `cs329a-articles-zh/README.md`。

### 12. 知乎专栏 AI 文章（zhihu-articles，2026-10-26 接入；中文源仅归档不翻译）

- 工具：**zhihu-toolkit**（KrisTHL181/zhihu-cli，pip 包名 `zhihu-toolkit`，Python 3.12+）装在 `/tmp/zhihu-venv`。⚠️ `/tmp` 重启即清，重建：`python3.12 -m venv /tmp/zhihu-venv && /tmp/zhihu-venv/bin/pip install "zhihu-toolkit[browser]"`。
- **必须登录**：匿名下 API/SSR/curl_cffi 全部 403，RSSHub 公共实例也死。登录三选一：`zhihu auth import`（从本地 Chrome 导入，**macOS 会弹钥匙串授权 "Chrome Safe Storage"，用户点「始终允许」即可**）；`zhihu auth paste`（浏览器 DevTools 复制 cURL 粘贴）；`zhihu auth login`（扫码，二维码存 `~/.zhihu-cli/login_qrcode.png`）。
- 抓取：`/tmp/zhihu-venv/bin/python3 crawl_zhihu.py --limit 200`——25 组 AI 关键词（大模型/LLM/智能体/RAG/DeepSeek…）搜文章 → 去重 → 逐篇转 Markdown → `zhihu-articles/posts/<id>.md`（项目规范 frontmatter：title/source/crawled/author/created）。断点续传状态在 `zhihu-articles/_state.json`；连续 5 次失败自动停（疑似风控/掉登录）。**Mimosa 拦 subprocess+变量模式，故脚本走库直调（`search_articles` + `ContentDownloader.fetch_article`），零子进程。**
- 口径：中文源**仅归档不翻译**（同苏剑林先例）；范围=关键词搜索命中的 AI 主题专栏文章；每次 run 上限 200 篇防风控。回答/问题（问答体）暂不收，仅收专栏文章。

### 13. Harvard CS2680「Modern AI Systems: Agents and System Optimizations」（cs2680-articles，2026-11-16 建库）

- 课程站 `cs2680.seas.harvard.edu` 直连可抓（静态 HTML + slides/*.pdf）。
- 已收：主页/policy/project/discussion + assignments×5（`pages/`）；14 份讲义 PDF（`slides/*.pdf` + pypdf 抽取的 `.md`）。3 份 `*_protected.pdf` 加密未收。
- 2026-12-01 增补：课程笔记 `notes/agent-evaluation.md`（Agent 评测 + 48 基准目录，`<main>` 抽取）、`notes/cost-effective-agents.md`；计算环境 `computing/`（index + claude-code/api/cluster/aws，`div.container` 抽取，为站点 4 个子页）。主页课表同步更新 Week 12 幻灯片链接。
- 学期更新时手动重抓：页面直接 curl；新讲义 `slides/<n>_*.pdf` → 下载 + pypdf 文本化 → 翻译。**不自动追踪**（同 MATH 289/CS329A 例外，SOP 第 11 节惯例）。
- 翻译规范：术语见 `cs2680-articles-zh/pages/index.md`（智能体/LLM 服务/投机解码/KV 缓存等）。

### 14. SOSP 2026 录用名单（sosp2026-articles，2026-11-16 建库）

- `sigops.org/s/conferences/sosp/2026/accepted.html` 直连可抓；单页名单（62 篇论文，标题/作者保留英文，页面说明翻译）。
- 一次性归档；SOSP 2027 名单发布后新建 `sosp2027-articles/` 按同法收录。不自动追踪。

### 15. Hao AI Lab @ UCSD（haoailab-articles，2026-11-16 建库）

- `haoailab.com/blogs/` 直连可抓。⚠️ Hugo 压缩输出：`href=` 后无引号，正则须 `href=(?:"|\')?https://haoailab\.com/blogs/([a-z0-9\-]+)`；排除 `index`。
- 已收 10 篇（FastH3 本地/RTX/v2.1、FastVideo OmniRef、Jev、ORA、Pika H3、UniServe、可验证 LLM 基础设施等）+ 2026-11-19 新增 RecSA、11-21 新增 Dreamverse Harness。`detect_new.py` 已含 `haoailab` 源（每日自动检测）。
- 术语：FastH3/FastVideo/Pika/QAD/NVFP4/DiT/RTX/DGX Spark 保留英文；扩散模型/视频生成/解码器/量化/蒸馏中文。

### 16. Locsic 观点（locsic-articles，2026-11-21 建库；AI infra 双语博客）

- 站点：`locsic.com`（腾讯 EdgeOne CDN，双语：/thinking/ EN 原文 + /zh/thinking/ 官方中文）。**全量清单用 sitemap.xml 解析**（列表页只显示部分文章）。
- ⚠️ **DNS 故障绕行**：EdgeOne 边缘调度不稳定，运营商 DNS 可能解析到拒连节点（36.150.72.68），谷歌 DNS 给正常节点（112.28.174.246）。两条修复路径：
  1. `curl --resolve "locsic.com:443:112.28.174.246" <url>`
  2. python 端 `curl_cffi.get("https://112.28.174.246/...", headers={"Host": "locsic.com"}, verify=False)`（IP 直连 + Host 头，SNI 宽松）
- 已收 193 篇双语全量（EN 193 + ZH 官方中文 193，零翻译）。**短观点文阈值**：部分文章正文仅 250–460 字符，解析阈值须降至 150。**个别文章 EN 标注 "[EN pending — ZH authoritative]"**（先发中文后补英文），此类归档时注明。
- 检测：无固定 RSS/API，增量用 sitemap diff（对比 /thinking/ 与 /zh/thinking/ 全量清单）。

### 17. Stanford CS329Z 工程 AI 智能体（cs329z-articles，2026-11-22 建库；CS329A 姊妹课）

- 课程站 `cs329z.stanford.edu` 直连可抓（主页/logistics/project 三页 + schedule 内嵌）。**正文在 `<main>` 标签**（div.container 有空壳误匹配）。
- 已收：3 页面 + assignments/paper_video.pdf（6 页作业说明）→ 4 篇全译。**挂起**：lecture01–17 讲义站点 404 未公开上传（Fall 2026 进行中）、10 个课程视频（youtu.be，DGI4vucR71w 等）字幕待代理恢复、GitHub org `cs329z` API 断连未探测。学期更新/通道恢复后增量补收。
- 翻译规范同 CS329A：compound AI systems → 复合 AI 系统；RAG 首现括注检索增强生成；DSPy/LangGraph/MCP/SWE-bench 保留英文；Schedule 表格逐行翻译（论文标题保留英文）。

### 18. Aligning AI Teams 论文（aiteams-articles，2026-12-01 建库）

- 论文：arXiv 2611.17820《Aligning AI Teams》（Siddarth Srinivasan/Harvard、Morgan Jane Matthews/Constellation、Jascha Sohl-Dickstein/Anthropic、Erik Jones/Anthropic，37 页，CC BY 4.0）。
- 抓取：优先 arXiv HTML 版 `arxiv.org/html/<id>`（结构化好、公式 MathML alttext 可还原 LaTeX）；PDF 版备用（pypdf 抽取，无结构）。归档 `aiteams-articles/papers/<slug>.md`，frontmatter：title/arxiv/source/crawled。
- 配套仓库：`github.com/safety-research/aligning-ai-teams` 与 `github.com/sidsrinivasan/magelab`（论文发布的 magelab 编排框架）。GitHub 断连时挂起，恢复后补收 README 并翻译。
- 术语：multi-agent → 多智能体；alignment (training/transfer) → 对齐（训练/迁移）；diffusion of responsibility → 责任分散；safety lead agent → 安全负责人智能体；safety specifications document → 安全规格文档。论文类静态源，不自动追踪。

### 19. Lenny's Podcast 访谈（lenny-articles，2026-12-01 建库）

- 站点：`lennysnewsletter.com`（Substack，可经代理直抓）；单集页面 `/p/<slug>`，API `/api/v1/posts/<slug>`。**付费集（audience: only_paid）的 body 只有 show notes，无逐字稿**。
- 抓取通道：① yt-dlp 字幕（`--write-auto-subs --sub-langs en`）——但 YouTube timedtext 对代理出口 IP 常 429 限流（换 player_client/浏览器 cookie 均无效），需退避数分钟；② **兜底：yt-dlp 拉音频（m4a/mp3）→ 本地 mlx-whisper 转写**。macOS 安装：`python3 -m venv /tmp/asr-venv && pip install mlx-whisper`；模型 `mlx-community/whisper-large-v3-turbo`（1.61GB，HF 走代理；huggingface_hub/hf_transfer 大文件易卡死，用 `curl -x http://127.0.0.1:7890 -L -C -` 直拉 weights.safetensors + config.json 到本地目录，`--model <目录>` 使用）。83 分钟音频转写约 5–8 分钟。
- 归档格式：`lenny-articles/posts/<slug>.md`（frontmatter：title/speaker/org/event/date/video/duration/channel/crawled；正文 95 个 `**[MM:SS]**` 分段，SRT→段落脚本见操作记录），译文镜像 `lenny-articles-zh/posts/`。
- 术语：Grok Bot（不写 GrokBot）、SpaceXAI、Lenny's Podcast、Roman Ugarte 保留；agent → 智能体。

## 收尾（每次必做）

1. 运行 `python3 build_master_index.py`，更新首页、各来源目录和 Google 合并索引。编辑说明写在生成区块外。
2. 首次校验前安装依赖 `python3 -m pip install -r requirements-index.txt`，然后运行 `python3 build_master_index.py --check`。校验会检查目录是否最新、原文与中文文件配对、索引内的仓库链接，以及中文资料的目录和标题锚点。另行核对本批译文非空、无 TODO 或占位内容。
3. 提交推送：
   ```bash
   git add -A && git commit -m "daily sync: <日期> 新增 N 篇归档 / M 篇翻译" && git push
   ```
4. 输出当日报告：各来源新增归档数、新译数、存量剩余、失败与跳过原因。
