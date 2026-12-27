# 每日同步作业指导书（DAILY SYNC SOP）

> 本文件是定时任务与人工执行的唯一依据。每天按顺序执行：**检测新文章 → 归档英文原文 → 翻译 → 更新索引 → 提交推送**。
> 工作目录：仓库根目录（本文件所在目录）。

## 通用规则

1. **幂等**：所有步骤以「文件已存在即跳过」为准，重复执行不产生副作用。
2. **串行**：翻译逐篇进行，不并发派发子代理（本机并发配额 ≈1）。
3. **限量**：单日新增文章翻译上限 **10 篇**；如有存量未译（按 `python3 -c` 比对 *-articles 与 *-articles-zh 文件集），每日另补译 **5 篇**；超出部分记入待办，次日继续。（2026-09-14 存量冲刺后：Raschka articles/faq 已全部译完，当前无存量。）
4. **翻译规范**：各来源遵循对应 `TRANSLATION_GUIDE_*.md`（全文完整翻译、术语一致、公式保留 LaTeX、代码块不译）；译文文件名与英文归档一一对应。
   - **页内锚点（2026-12-21）**：标题译成中文后，原文的 `#锚点` 全部失效，不能原样保留。译文里的目录和导航链接必须改成中文标题生成的 slug（与 GitHub 一致：小写、空格变连字符、去掉标点，如 `## 检测质量` → `#检测质量`），`build_master_index.py --check` 会校验目录链接和只含一个链接的列表项，不过关则 `stage_release.py --check-indexes` 拒绝暂存。做法：按英文锚点对回英文文件的标题序号（中英标题大纲一致时才改），再取中文标题的 slug；带脚注互链的归档（如 METR）脚注锚点在英文归档里同样没有落点，保持原样。
5. **归档格式**：英文 markdown 存 `<来源>-articles/posts/<slug>.md`，译文存 `<来源>-articles-zh/posts/<slug>.md`（sglang/claudecode 为平铺无 posts 子目录）。
6. **网络**：本机 curl/WebFetch 对 github/raw/archive.org 经常失败；失败时改用浏览器页面上下文 fetch + node:fs 落盘，或稍后重试一次。禁止使用 webReader 抓正文（会摘要化/幻觉化）。
   - **SOCKS 代理**：系统代理 `127.0.0.1:10808`（scutil --proxy 可查）。curl 加 `--socks5-hostname 127.0.0.1:10808` 可访问 archive.org 等被直连阻断的站点（Wayback CDX 会 504/429 过载，改用 availability API 或稍后重试）。OpenAI 官网判新使用官方 RSS，正文请求遇到 Cloudflare 403 时可查 Wayback 快照。
   - kexue.fm 若本网与代理出口均 SSL EOF（IP 封禁），当日跳过。
7. **空跑**：仅当本轮应检测的来源均确认无更新、且无存量待译时，按空跑结束。若存在抓取失败或页面结构异常，保留失败记录并按对应来源说明重试。正常来源可继续处理，不做空提交。

## 运行来源检测

运行 `python3 detect_new.py`。默认覆盖已接入的 57 个检测器。`--legacy` 只跑基础来源，`--vendors` 只跑厂商及产业来源，`--wechat` 只跑微信公众号，`--additional` 跑 OpenRouter、Hugging Face、Artificial Analysis 和 Locsic。`--source` 可重复传入，指定只跑这些来源，例如 `python3 detect_new.py --source qwen --source openai-dev`。静态课程和其它按需归档来源按各自手册检查。

| `status` | 含义 | 处理 |
|---|---|---|
| `updated` | 响应通过检查，筛选后有候选 | 读取 `candidates`，按来源收录口径处理 |
| `no_updates` | 响应通过检查，筛选后无候选 | 记录本轮已检查 |
| `fetch_failed` | 抓取、HTTP 请求或本地归档清单读取失败 | 从 `phase` 和 `detail` 定位，按该来源说明重试 |
| `structure_error` | 收到响应，但缺少预期记录、字段或结构 | 核对源站响应和解析规则，修复后重检 |

每个结果带 UTC `checked_at` 和候选列表。成功时 `observed_count` 记录筛选前识别到的条目数，失败时为 `null`。对有明确列表结构的 JSON API，格式正确的空列表可以表示无更新。HTML、sitemap、CDX 等来源若匹配不到预期文章记录，则报告结构异常。旧调用方可显式传 `--legacy-output` 获取原来的候选数组或错误字符串。

GitHub API 来源优先使用 GitHub CLI 已有的认证。如果本机没有 GitHub CLI 或可用登录，使用匿名 API。组织仓库检测仅查询公开仓库。GitHub CLI 失败时，报告只保留错误类型、HTTP 状态码或退出码。

## 全仓每日追踪与验收发布

`python3 -B daily_source_watch.py` 生成 66 个来源的合并报告，覆盖 57 个目录检测器及 9 个课程、固定论文、会议、访谈、视频和知乎来源。其中固定页面采用可见文本及链接快照，首次建立基线的候选需人工核对；知乎使用本机已有授权和关键词发现清单。新增四个官网目录与其公开索引按正式 URL 去重。原来 25 个非微信检测器继续使用现有四态输出。

本机 LaunchAgent `com.tohnee.tech-blog-translations.daily-watch` 每天 08:45 执行全部来源检查。09:00 的 Codex 作业等待检测完成并依据各来源手册处理实际新增、中文译文及公开摘要，汇报失败原因和积压。报告位于 `out/daily-source-watch/<日期>/report.json`。公开微信访问暂停期间，公众号历史更新来自已授权的本机微信读书检查点；尚未覆盖的来源明确标记为抓取失败或覆盖范围有限。

**积压提示（2026-12-21 复核）**：09:00 的 Codex 作业不调用模型翻译，日报把 vLLM、OpenAI、DeepMind、Gemini、Google Blog、Claude Code、Raschka 等来源的候选统一记为“待核验”，处理数为 0。候选里混有 2026-09 以来实际未归档的新文（当晚核对：vLLM 60 篇、DeepMind 11 月迁回 deepmind.google 后 11 篇、OpenAI 12-18 当批 3 篇等），这些需要由 ZCode 会话按每日限额继续归档和翻译，不能当作已处理。2026-12-21 晚间 ZCode 会话已补：OpenAI 6 篇、vLLM 1 篇、DeepMind 3 篇、Locsic 1 篇（官方中文）、SGLang 存量 5 篇。截至 2026-12-22 仍未处理：vLLM 60 篇（2026-09 至 12-18）、DeepMind 8 篇（其中 2 篇抓到的是无正文壳页，须重抓；`genie-4-now-available-project-genie` 在 deepmind.google 返回 404、实际地址在 blog.google）、SGLang 7 篇、CS329Z 16 份讲义，OpenAI 历史积压待清点。

当前 25 个公众号全量补齐按 `python3 -B wechat_audit.py` 逐源比对原文链接、连续历史分页证据、公开合集成员、正文文件身份与目录内容。未下载、未解析、异常页和付费公开预览分别计数。本机 `out/wechat-logs/completion-audit.json` 与 Markdown 报告提供逐篇缺口和原因。用户已授权在全部已知可读历史和正文完成核对、全部索引与测试校验通过之后推送 GitHub。

`com.tohnee.tech-blog-translations.wechat-publish` 每半小时运行 `wechat_publish.py`。有补齐任务运行、目录未耗尽、正文缺口或微信访问验证时等待。满足验收条件后构建公开验收记录，按发布清单暂存并快进推送 main，核实远端 SHA，查询对应提交的 Actions。完成凭据存 `out/wechat-logs/publish-receipt.json`。会话、全文缓存与私有日志仍留在本机。对于永久不可访问且无法完成的记录，保留缺口并汇报，等待明确决定发布范围。

## 各来源操作手册

### 微信公众号

运行 `python3 detect_new.py --wechat` 只判新，不写入目录。默认全量判新也包含这三个来源。结果的 `scope` 标明覆盖范围，`no_updates` 只表示所查范围内没有新增候选。

| 来源 | 自动检查 | 收录与补漏 |
|---|---|---|
| [wechat-infinigence](article-indexes/wechat-infinigence.md) | 无问芯穹的无穹Tech、产品速递、无穹生态、无穹资讯四个公开合集 | 可从[公司新闻](https://www.infinigence-ai.com/news-updates-p1.html)补查，核实微信发布账号后收录 |
| [wechat-kvcache](article-indexes/wechat-kvcache.md) | KVCache.AI 的 Mooncake 公开合集 | 同一篇的分享短链接和合集长链接共用一条记录 |
| [wechat-andy730](article-indexes/wechat-andy730.md) | [今天看啥](https://www.jintiankansha.me/column/SZa7lGats4)近期标题，去重后与已有文章和待核实标题比对 | 第三方标题可能重发或缺漏。带 `needs_verification` 的候选只记为 `- 待核实 · 标题`，不能算作原文 |

可用分享链接单独核对账号、日期和文章标识。例如运行 `python3 detect_new.py --source wechat-kvcache --wechat-url 'https://mp.weixin.qq.com/s/4XROEhqiaCGlw6rcfs0gEQ'`。同一来源可重复传入 `--wechat-url`，此模式只检查给定原文。已收条目不再报告。

按账号分文件，以消息 ID 和篇序去重。目录格式为 `- YYYY-MM-DD [原标题](<微信原文链接>) <!-- 消息ID:篇序 --> · 中文导读`。原文页核对后移除对应待核实标题。只有合集元数据时单独标明，不计入核实数。更新首页统计并运行 `python3 -B -m unittest discover -s tests -q`。仅保留公开链接与本地撰写的导读，不保存正文、会话或追踪参数。若合集总数不符、分页重复或账号变化，核对入口再重跑。验证页按抓取失败处理。

### 新增 25 个公众号的历史下载与跟踪

账号清单保存于 `wechat_sources.json`，收录进度见 [公众号历史采集目录](article-indexes/wechat-collection.md)。其中原文、二维码登录会话、请求记录和正文缓存均留在本机，Git 索引只发布公开元数据。分享地址只保留文章所属账号及公开文章标识参数。

- 本地依赖使用 `python3 -m pip install -r requirements-wechat.txt`。公开合集及文内同账号链接通过 `python3 -u wechat_archive.py` 下载。每篇 Markdown 原文位于 `out/wechat-originals/<来源>/<消息ID>-<篇序>.md`，保留图片原始引用。
- 微信读书的历史列表需要本人扫码登录。采用 [crawl-wechat-articles](https://github.com/Yyh3/crawl-wechat-articles) 的直连客户端，当前本机安装于 `out/tools/crawl-wechat-articles`，版本 `c324f3f3ed05027ea6d8f9bd025e85cc5fe4c79d`。在该工具的 `skill/crawl-wechat-articles` 目录执行 `npm ci --ignore-scripts --no-audit --no-fund` 后，可使用 `node out/tools/crawl-wechat-articles/skill/crawl-wechat-articles/scripts/weread_cli.mjs login` 生成本人扫码登录二维码。会话仅存于本机私有目录。
- 历史分页通过 `node wechat_history.mjs` 低频轮转执行，按 reviewId 去重、通过正式原文接口核验账号和消息 ID。进度写入 `out/wechat-history`，通过 `resolved.json` 供本地原文下载器使用。遇登录失效、频控或验证时保留检查点并人工核对。微信读书历史目录分页耗尽只说明可读索引已遍历，未收录、已删除及不可访问文章可能存在缺口。
- 完整同步用 `python3 -u wechat_sync.py --backfill`。日常同步用 `python3 -u wechat_sync.py`，补查最新列表和下一页历史。进程通过本机文件锁防止重复运行。独立重建公开进度索引用 `python3 -B build_wechat_indexes.py`。本机 LaunchAgent `com.tohnee.tech-blog-translations.wechat-sync` 每天 08:30 启动持续补齐，每天 09:00 的 Codex 任务核对全仓来源进度和异常。
- 如本机没有新近微信读书快照，仅凭分享链接无法判定公众号是否有新文章。判新脚本会明确报告缺少完整入口、公开合集范围或近期历史快照范围，输出仍遵循四种状态。
- 普通微信原文页和图文分享页均保存公开可读内容，明确付费内容只保存可公开读取部分。正文缺失、仅元数据、待处理历史记录等均保留各自状态。正文请求遇验证码或 HTTP 429 时暂停公开正文请求，记录 `out/wechat-originals/public-access-stop.json`，至少 12 小时后在正常任务中恢复检查。微信读书已授权的索引分页可继续独立保存检查点。

### 0a. Claude 博客（claude-blog-articles，86 篇已收）

- 检测：`https://claude.com/sitemap.xml` 中 `/blog/<slug>` 与 `claude-blog-articles/` 比对（claude.com 直连可抓）。
- 抓取：`crawl_claude_fetch.py`；只收技术类文章（筛除客户故事/产品发布/企业合规/活动类，判定标准见 `claude-blog-articles-zh/README.md` 建库说明）。
- 翻译规范：`TRANSLATION_GUIDE_CLAUDE_BLOG.md`。

### 0b. OpenAI 开发者博客（openai-dev-articles，14 篇已收）

- 检测直接从 [OpenAI 开发者博客列表](https://developers.openai.com/blog) 正文区域提取文章链接。
- 抓取：`crawl_devcrawl.py`；28 篇中只收技术文（清单见 `openai-dev-articles/titles.md`）。

### 1. OpenAI（openai-articles，71 篇已收）

- 检测：[OpenAI News 官方 RSS](https://openai.com/news/rss.xml)，只识别官网 `/index/<slug>` 单层文章路径。按 RSS 的发布日期保留 2026-09-01 起的扫描范围，再和本地归档按 slug 去重。
- 归档：取 Wayback 快照 `https://web.archive.org/web/<ts>id_/https://openai.com/index/<slug>/`（curl 需 `--compressed`），正文在嵌套 div（非单一 article），用"按文档序收集 h1/h2/h3/blockquote/div.max-w-none>p"的抽取器；转 markdown 后 `crawl_openai_finalize.py <slug> <url> <category>` 补 frontmatter，再清理尾部 "Keep reading" 等导航段。
- 正文请求可能遇到 Cloudflare 403；webReader 禁用。
- 2026-12-21 实测：带桌面 UA 与 `Accept-Language: en-US` 的直连 `curl` 可直接取到文章页（RSS 亦可直连），不必走 Wayback。归档沿用 `crawl_openai_finalize.py <slug> <url> <category>`：它把 `crawled` 写死为 2026-09-13，新文件要改成实际抓取日期，并清掉 `(opens in a new window)`、`Keep reading` 等页面框架；页面无可解析日期时用 RSS 的 `pubDate`。

### 2. Google 三源（crawl_google.py）

- **DeepMind** `https://deepmind.google/blog/`，已收清单 `deepmind-articles/meta.json`。**注意：2026-09 起 DeepMind 文章迁移到 blog.google/innovation-and-ai/models-and-research/google-deepmind/<slug>/，deepmind.google 旧域 URL 返回 404**——检测需同时看列表页里的 blog.google 交叉链接（detect_new.py 已实现）；抓取用 `crawl_google.extract_bloggoogle`（blog.google 页面 DOM），meta 记 blog.google URL。2026-11 起 DeepMind 新文又发布在 `deepmind.google/blog/<slug>/`，同一套 `extract_deepmind` 可抓；该站偶发返回无正文的壳页（提取结果为空），隔几秒重试一次即可。
- **Gemini** `https://blog.google/products-and-platforms/products/gemini/` 及 `innovation-and-ai/models-and-research/gemini-models/`，清单 `gemini-articles/meta.json`。
- **Google Blog** `https://blog.google/innovation-and-ai/`，清单 `google-blog-articles/meta.json`。
- Gemini 和 Google Blog 共用 [Google 英文 Sitemap](https://blog.google/en-us/sitemap.xml)，按文章路径分流。先用 `lastmod` 缩小范围，再读取文章发布日期，与各自最新归档日期（含当天）比较。三组归档中已有的 Google Blog URL 会去重。同一轮 Google Blog 和 DeepMind 同时发现同一 URL 时，由 DeepMind 报告。正文按 `crawl_google.py` 流程抓取。

### 3. vLLM（vllm-articles，134 篇已收）

- 检测：`https://blog.vllm.ai/` 列表页 vs `vllm-articles/meta.json`。
- 抓取：`crawl_vllm.py`；原文 HTML 存 `vllm-articles/html/`（工作数据，不入库），转 markdown 存 `posts/`。
- 公式：vLLM 博客用 MathJax SVG，抓取后运行 `regen_vllm_math.py` 把 SVG 还原为 LaTeX 再翻译。

### 4. SGLang / LMSYS（sglang-articles，96 篇已收）

- 检测：`https://lmsys.org/blog/` 的内嵌数据和文章链接与本地日期开头的文件名比对。若页面结构异常，用浏览器核对列表并修复解析器。列表页由 JS 渲染、文章链接没有 `href`，判新实际解析的是页面内嵌 Next.js 数据中的全量 `slug`，并按 `SGLANG_EXCLUDE` 排除 Arena、fellowship 等非技术文（2026-12-05 修复，补收脚本 `fetch_lmsys_backfill.py`）。存量：130 篇 EN；2026-12-21 每日同步补译 5 篇后中文 123 篇、仍有 7 篇未译，按每日 5 篇补译，清单见 `sglang-articles-zh/_PROGRESS.md`。增量文章的英文源自带 “On this page” 目录，译文目录标题沿用「本页目录」，锚点按通用规则第 4 条处理。
- 抓取：LMSYS 博客为 GitHub Pages，优先从其 GitHub 源取 markdown；`blog.sglang.io` 长期不可达，不要依赖。

### 5. Claude Code / Anthropic（claudecode-articles，52 篇已收）

- 检测：`detect_new.py` 的 `claudecode()` 合并两处——`anthropic.com/news`（只认标题链接）与 `anthropic.com/engineering` 栏目页（解析页面内嵌的 Next.js 数据，只取 `cardTeams` 含 Engineering 的文章记录，链接为 `/research/<slug>`）；以磁盘文件名判已收。栏目页解析不出工程文章记录时按结构错误上报。
- 迁移注意：Anthropic 工程博客已整体迁到 `/research/<slug>`（旧 `/engineering/<slug>` 为 308 重定向，存量归档的 source 链接未改）。2026-12-27 前检测器只扫新闻页，9 月建库后工程栏目漏检 5 篇，当日补齐。
- 抓取：旧版页面用 `build_claudecode_archive.py`；新版文章页先把 `anthropic.com/research/<slug>.html` 下载到独立目录，再用 `build_claudecode_research_archive.py --in <下载目录> --crawled YYYY-MM-DD [--overwrite] <slug>…` 离线转换（`.venv/bin/python -I` 运行）。脚本只保留 `<article>` 内的导语/正文/脚注块与文末致谢，丢弃页头、顶部进度条和 Related articles 弹层，日期取页面数据里的 `publishedOn`，脚注编号规范成有序列表。
- 完整性核对（2026-12-27）：站点地图 245 个 `/research/` 文章逐页看团队标签，除已归档的外未再发现 Engineering 团队文章；工程博客现存 30 篇已全部在库（另 22 篇为新闻页收录的安全/政策类文章）。

### 6. Lilian Weng（lilianweng-articles，52+FAQ 已收）

- 检测通过 GitHub API 列出 `lilianweng/lilianweng.github.io` 仓库 `posts/` 下带日期的文章路径。
- 抓取：直接取仓库内 markdown 原文（jekyll frontmatter 保留），新文归档到 `lilianweng-articles/posts/` 后翻译。

### 7. Sebastian Raschka（sebastianraschka-articles，319 篇已收、已全部译完）

- 检测：`https://sebastianraschka.com/sitemap.xml` 中 `/(blog|articles)/<年>/<slug>.html` 与归档文件（按年份子目录、无 .html 后缀）比对，参见 `detect_new.py`。
- 抓取：`crawl_raschka.py`（`fetch_one(url)` 可直接复用）。
- faq/ 是问答短文（中位 3KB），批量翻译时可 15 篇/子代理。

### 8. 苏剑林《科学空间》（sujianlin-articles，1336 篇已收，中文原文）

- 检测：[科学空间官方 RSS](https://kexue.fm/feed) 的近期文章按数字 ID 与 `sujianlin-articles/INDEX.md` 去重。兼容 `.html` 和作者镜像域名的归档链接。RSS 当前只列最近 10 篇，漏跑超过该窗口时需另外核对。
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
| Qwen | qwen-articles | 从 [Qwen Research 的英文 RSS](https://qwen.ai/research/rss) 判新，按文章 ID 去重。旧文章的中英 Markdown 仍可从 [历史博客仓库](https://github.com/QwenLM/qwenlm.github.io) 获取。 |
| DeepSeek | deepseek-articles | `api-docs.deepseek.com/sitemap.xml` 的 `/news/`；中文版 `/zh-cn/news/<slug>`（官方双语） |
| Thinking Machines | thinkingmachines-articles | `thinkingmachines.ai/sitemap.xml`（直连可抓） |
| MiniMax | minimax-articles | `minimax.io/blog`（SSR）；minimaxi.com 为 SPA 不可抓 |
| 智谱 | zhipu-articles | HF `zai-org/<model>/raw/main/README.md` + `api.github.com/repos/THUDM/<repo>/readme`；chat.z.ai/bigmodel.cn 均为 SPA |
| 小米 MiMo | xiaomi-articles | GitHub `XiaomiMiMo` org README + releases |
| StepFun | stepfun-articles | GitHub `stepfun-ai` org（官网/stepfun.ai 均不可抓） |
| Ling | ling-articles | GitHub `inclusionAI` org |
| xAI | xai-articles | 合并 [SpaceX Super Intelligence Sitemap](https://spacexsi.com/sitemap.xml) 和 [Grok Sitemap](https://grok.com/sitemap.xml) 的 `/news/<slug>`，按 slug 去重。旧 xAI 新闻已分流到这两个站点。 |
| Meta AI | meta-ai-articles | ai.meta.com 断连；老模板快照在 **ai.facebook.com 域**（2021-2023 `_7g40` 容器有效），2024+ 新模板 h1 锚定文本抽取；`crawl_meta_ai.py` 可续传 |

- arXiv 旗舰论文：`arxiv.org/html/<id>` 转 md 归档 `<源>-articles/papers/`；参考文献整体保留英文。
- 索引与校验使用收尾步骤中的统一命令。
- **每日检测（2026-09-23 起）**：`python3 detect_new.py` 覆盖已接入的 57 个检测器（厂商组可 `--vendors` 单跑）。降噪口径：智谱只报 GLM-5+ 主力并排除 FP8/BF16 量化变体（slug 归一化 GLM-5.2→hf-glm-5-2）；小米/StepFun/Ling 只报近 7 日新建 repo（辅助 repo 词表排除 + 主模型名前缀）；xAI 按两个官方 Sitemap 中尚未归档的新闻 slug 报候选；Meta AI=CDX 首抓≥近 7 日；SemiAnalysis=archive API 前 24 篇。**存量口径待定**（扩库需人工决策）：智谱 GLM-4.x 老卡、StepFun/Ling 建库未收存量 repo（Step3/Step-3.5-Flash 等）、meta-ai 老格式存量文。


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
- 单篇新增归档（2026-12-21 实测）：中英两个页面直连 `curl` 即可（DNS 故障时再用上面的绕行）。frontmatter 记 `license: CC BY-NC-ND 4.0`；中文版用站点官方译文（`zh_source: official`）。正文取 `div.js-article-body`，页尾 Keep reading / 延伸阅读 的卡片重建为普通列表，上下篇导航不收。

### 17. Stanford CS329Z 工程 AI 智能体（cs329z-articles，2026-11-22 建库；CS329A 姊妹课）

- 课程站 `cs329z.stanford.edu` 直连可抓（主页/logistics/project 三页 + schedule 内嵌）。**正文在 `<main>` 标签**（div.container 有空壳误匹配）。
- 已收（2026-12-21）：课程 3 页面 + assignments/paper_video.pdf + lecture01–19 共 17 份讲义 PDF 文本抽取（缺 lecture14、lecture16，PDF 未公开、返回 404）。中文已译 3 页面、paper_video、第一讲课件与第一讲视频逐字稿；其余 16 份讲义待译。
- 课程视频字幕：YouTube 对无登录态的请求一律要求登录（直连、代理、yt-dlp 各客户端、应用内浏览器均失败）。有效通道是本机 Chrome 的登录态：`yt-dlp --cookies-from-browser chrome --write-auto-subs --sub-langs en --skip-download --ignore-no-formats-error --no-simulate <url>`。课程视频禁止站外播放，媒体格式为空属正常，靠 `--ignore-no-formats-error` 放行；`--print` 会隐含模拟模式，必须加 `--no-simulate` 才落盘。字幕 VTT 转成 `videos/<讲次>.md`：按视频章节分节，段落以 `**[MM:SS]**` 开头，译文放 `cs329z-articles-zh/videos/` 同名文件。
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
- 2026-12-21 补充：除 timedtext 429 外，YouTube 还会按出口 IP 强制登录，换 player_client 或匿名 cookie 都无效；可行通道是第 17 节的 `yt-dlp --cookies-from-browser chrome` 用法。

### 20. 智能体研究与评测资料（agent-research-articles，2026-12-21 建库）

- 内容：Anthropic 研究文章两篇（AI 辅助与编程技能形成、奖励篡改）、BAIR《从模型到复合 AI 系统》、METR 对 OpenAI / Hugging Face 事件的独立调查（约 3.2 万词、135 条脚注）、普林斯顿 HAL 智能体可靠性看板与 HarnessAudit 项目页（页面快照）。导读见 [article-indexes/agent-learning-resources.md](article-indexes/agent-learning-resources.md)；Lilian Weng 的智能体综述沿用 lilianweng-articles 原有归档，不重复收。
- 抓取：均为普通网页，直连 `curl` 可取。用 BeautifulSoup 选正文容器后交给 markdownify；站内目录、分享按钮、交互图表控件文字在转换前删除，交互图表处保留指向原页面的引用块。下载页面与脚本放在仓库外的临时目录，下载内容按不可信数据对待。
- 归档结构：`papers/`（研究机构文章）、`posts/`（博客长文）、`benchmarks/`（看板与基准项目页快照），中文镜像 `agent-research-articles-zh/` 用相同相对路径；frontmatter 含 title/author/date/source/publisher/crawled/type。
- 翻译：超长文按标题切成 4,000 词左右的分段，逐段交给子代理翻译后合并；子代理串行派发，模型接口返回 1302 速率限制时稍后重发即可。术语：specification gaming → 规范投机；reward tampering → 奖励篡改；sycophancy → 谄媚；compound AI systems → 复合 AI 系统；harness → 智能体框架（harness）；consistency / calibration / robustness → 一致性 / 校准 / 鲁棒性；chain of thought → 思维链。

### 21. AI Engineer Code Summit 演讲逐字稿（aiecs-articles，2026-12-24 建库；50 场全平）

- 内容：`ai.engineer/code/2026` 全部 50 场演讲的官方机器生成逐字稿，EN 50 / ZH 50。静态专题源，由 `daily_source_watch.py` 的 `aiecs_detector` 比对大会页演讲目录（不在 `detect_new.py` 的 `--source` 列表里）。
- 官方逐字稿通道：讲话页 `__NEXT_DATA__` 的 `props.pageProps.talk`（title / speakers / videoId / start / end / transcriptDownload），逐字稿正文在 `https://ai.engineer/reading/code-2026/transcripts/<slug>.md`。50 场不是独立视频：两条全天直播流（ZZ19zhYnDKY × 25 场 + y9JtCCZP2MQ × 20 场）加 4 场独立录像，多场共用同一视频 URL 属预期；slug → 视频 → 起始秒的映射在 `aiecs_tmp/backlog-1222/queues/aiecs-talks.json`。
- 归档格式：frontmatter（title / speaker / org / event / date / video / duration / channel / crawled）+ H1 + `> 演讲者：…（机构） · AI Engineer Code Summit 2026 · 日期 · [演讲页](https://ai.engineer/code/2026/talks/<slug>) · [视频](…)` + 斜体说明行 + `**[MM:SS]**` 分段（时间戳 = 逐字稿时间减去 talk.start）。译文加 `title_en` 与 `translated`，斜体行改写为「……的译文」。
- **头部必须带官方演讲页链接（2026-12-26）**：检测器只按「归档内出现演讲页 URL」或「speaker 姓名 slug + 标题在官方页命中」判定已收；多讲者或讲者未核实的场次会因次级匹配失败被误报为候选（曾每天误报 19 场）。all-code-is-slop 的官方页 slug 是 `lauren-tan`。
- ASR 错词勘误先例：Jev = 真实的快速分类器模型（勿改写成 Jeff）；GPT-5.6 Sol；Fable 5 系 = 2026 年 Anthropic 模型；Gitar = Sonar 收购的 AI 代码评审产品；cloud code / Quadco = Claude Code；meta-oncall 场的 uncle = on-call。agent → 智能体。

## 收尾（每次必做）

1. 在仓库外维护本批发布清单。清单为 UTF-8 JSON 路径数组，每项是相对于仓库根目录的单个文件。记录本批实际产生的归档、译文、元数据及专题索引改动。
2. 运行 `python3 build_master_index.py --list-updated` 生成首页、各来源目录和 Google 合并索引，将输出 JSON 中的路径合入发布清单并去重。同一批次重试时保留已记录的路径。手工说明写在生成区块外。另行核对本批译文非空、无 TODO 或占位内容。
3. 首次校验前运行 `python3 -m pip install -r requirements-index.txt`。脚本先在临时 Git 索引中按发布清单暂存并校验索引和链接，通过后写入真实暂存区。

   ```bash
   python3 stage_release.py /tmp/archive-release.json --check-indexes
   git diff --cached --stat
   ```

   清单外的工作区改动保持未暂存。如果暂存区已有与本批无关的文件，命令会报出路径。若暂存快照未通过索引校验，原暂存区保持原样，可检查生成索引是否混入本批之外的资料，在独立检出中按本批内容重建后再校验。

4. 暂存校验通过后，按每日同步的常规流程提交和推送。

   ```bash
   git commit -m "daily sync: <日期> 新增 N 篇归档 / M 篇翻译" && git push
   ```

5. 输出当日报告，包含各来源检测状态、候选数、实际归档与翻译数、积压、失败与跳过原因。
