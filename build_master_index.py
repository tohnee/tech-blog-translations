#!/usr/bin/env python3
"""生成主索引：根 README.md + Google 三源中文目录 README（数据来自各 meta.json）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

GOOGLE_SOURCES = [
    ("deepmind", "Google DeepMind 博客", "https://deepmind.google/blog/"),
    ("gemini", "Gemini 博客", "https://blog.google/products-and-platforms/products/gemini/"),
    ("google-blog", "Google 博客（AI/技术栏）", "https://blog.google/innovation-and-ai/"),
]


def count_md(base: Path, exclude=("README.md", "INDEX.md", "_PROGRESS.md", "titles.md")) -> int:
    if not base.exists():
        return 0
    return sum(1 for p in base.rglob("*.md") if p.name not in exclude)


def build_google_readme(key: str, name: str, site: str) -> int:
    meta = json.loads((ROOT / f"{key}-articles" / "meta.json").read_text())
    meta.sort(key=lambda p: p.get("date") or "", reverse=True)
    zh_dir = ROOT / f"{key}-articles-zh" / "posts"
    missing = [p for p in meta if not (zh_dir / f"{p['slug']}.md").exists()]
    lines = [
        f"# {name} 中文翻译",
        "",
        f"[{site}]({site}) 全部文章的完整中文翻译，术语遵循项目 [翻译规范](../TRANSLATION_GUIDE_GOOGLE.md)。",
        "",
        f"- 英文存档：[`../{key}-articles/`](../{key}-articles/)",
        f"- 译文目录：本目录 `posts/`，文件名与原文 slug 一一对应",
        f"- 三源合并总索引：[`../google-articles-zh-README.md`](../google-articles-zh-README.md)",
        "",
        f"## 进度：{len(meta) - len(missing)} / {len(meta)}",
        "",
    ]
    year = None
    for p in meta:
        d = p.get("date") or ""
        y = d[:4] if d else "未知日期"
        if y != year:
            year = y
            lines += [f"## {y} 年", ""]
        mark = "x" if (zh_dir / f"{p['slug']}.md").exists() else " "
        lines.append(
            f"- [{mark}] [{p['title']}](posts/{p['slug']}.md) · [EN]({p['url']})"
        )
    if missing:
        lines += ["", f"> 未翻译：{len(missing)} 篇"]
    (ROOT / f"{key}-articles-zh" / "README.md").write_text("\n".join(lines) + "\n")
    return len(meta)


def main() -> None:
    total_en, total_zh = 0, 0

    for key, name, site in GOOGLE_SOURCES:
        n = build_google_readme(key, name, site)
        print(f"{key}: {n} 篇 → {key}-articles-zh/README.md")

    projects = [
        {
            "name": "OpenAI", "site": "openai.com/blog",
            "en": "openai-articles", "zh": "openai-articles-zh",
            "guide": "TRANSLATION_GUIDE_OPENAI.md",
            "readme": "openai-articles-zh/README.md",
            "note": "含 Engineering 与 Research 两类文章",
        },
        {
            "name": "Google DeepMind", "site": "deepmind.google/blog",
            "en": "deepmind-articles", "zh": "deepmind-articles-zh",
            "guide": "TRANSLATION_GUIDE_GOOGLE.md",
            "readme": "deepmind-articles-zh/README.md",
            "note": "",
        },
        {
            "name": "Gemini", "site": "blog.google（gemini 栏目）",
            "en": "gemini-articles", "zh": "gemini-articles-zh",
            "guide": "TRANSLATION_GUIDE_GOOGLE.md",
            "readme": "gemini-articles-zh/README.md",
            "note": "",
        },
        {
            "name": "Google Blog", "site": "blog.google/innovation-and-ai",
            "en": "google-blog-articles", "zh": "google-blog-articles-zh",
            "guide": "TRANSLATION_GUIDE_GOOGLE.md",
            "readme": "google-blog-articles-zh/README.md",
            "note": "",
        },
        {
            "name": "vLLM", "site": "blog.vllm.ai",
            "en": "vllm-articles", "zh": "vllm-articles-zh",
            "guide": "TRANSLATION_GUIDE_VLLM.md",
            "readme": "vllm-articles-zh/README.md",
            "note": "MathJax SVG 公式已还原为 LaTeX",
        },
        {
            "name": "SGLang / LMSYS", "site": "lmsys.org/blog",
            "en": "sglang-articles", "zh": "sglang-articles-zh",
            "guide": "TRANSLATION_GUIDE_SGLANG.md",
            "readme": "sglang-articles-zh/README.md",
            "note": "SGLang 及生态（slime 等）全部技术博文",
        },
        {
            "name": "Claude Code / Anthropic", "site": "anthropic.com（工程博客）",
            "en": "claudecode-articles", "zh": "claudecode-articles-zh",
            "guide": "TRANSLATION_GUIDE_CLAUDECODE.md",
            "readme": "claudecode-articles-zh/README.md",
            "note": "",
        },
        {
            "name": "Claude 博客", "site": "claude.com/blog",
            "en": "claude-blog-articles", "zh": "claude-blog-articles-zh",
            "guide": "TRANSLATION_GUIDE_CLAUDE_BLOG.md",
            "readme": "claude-blog-articles-zh/README.md",
            "note": "官方 sitemap 技术类筛选，2026-09-14 建库 86/86",
        },
        {
            "name": "OpenAI 开发者博客", "site": "developers.openai.com/blog",
            "en": "openai-dev-articles", "zh": "openai-dev-articles-zh",
            "guide": "TRANSLATION_GUIDE_CLAUDE_BLOG.md",
            "readme": "openai-dev-articles-zh/README.md",
            "note": "28 篇中筛选技术文 14/14，2026-09-14 建库",
        },
        {
            "name": "Lilian Weng", "site": "lilianweng.github.io",
            "en": "lilianweng-articles", "zh": "lilianweng-articles-zh",
            "guide": "TRANSLATION_GUIDE_LILIANWENG.md",
            "readme": "lilianweng-articles-zh/README.md",
            "note": "52 篇 + FAQ，全部完成",
        },
        {
            "name": "Sebastian Raschka", "site": "sebastianraschka.com",
            "en": "sebastianraschka-articles", "zh": "sebastianraschka-articles-zh",
            "guide": None, "readme": "sebastianraschka-articles-zh/README.md",
            "note": "存量含 blog/专栏/FAQ/画廊/magazine，中文译文每日同步任务持续补译",
        },
        {
            "name": "SemiAnalysis", "site": "semianalysis.com",
            "en": "semianalysis-articles", "zh": "semianalysis-articles-zh",
            "guide": "TRANSLATION_GUIDE_SEMIANALYSIS.md",
            "readme": "semianalysis-articles-zh/README.md",
            "note": "Substack（newsletter.semianalysis.com）全量；付费文仅含公开预览（🔒 标注），2026-09-15 建库",
        },
        {
            "name": "Qwen 通义千问", "site": "qwenlm.github.io",
            "en": "qwen-articles", "zh": "qwen-articles-zh",
            "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "qwen-articles-zh/README.md",
            "note": "官方双语博客+arXiv 报告，中文侧为官方译本",
        },
        {
            "name": "DeepSeek 深度求索", "site": "api-docs.deepseek.com/news",
            "en": "deepseek-articles", "zh": "deepseek-articles-zh",
            "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "deepseek-articles-zh/README.md",
            "note": "官方双语 news+arXiv 报告（V3/R1/V2 全译）",
        },
        {
            "name": "Thinking Machines Lab", "site": "thinkingmachines.ai/blog",
            "en": "thinkingmachines-articles", "zh": "thinkingmachines-articles-zh",
            "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "thinkingmachines-articles-zh/README.md",
            "note": "Mira Murati 实验室博客全量",
        },
        {
            "name": "MiniMax 稀宇科技", "site": "minimax.io/blog",
            "en": "minimax-articles", "zh": "minimax-articles-zh",
            "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "minimax-articles-zh/README.md",
            "note": "官方博客+M1 技术报告",
        },
        {
            "name": "智谱 Z.ai / THUDM", "site": "z.ai（HF/GitHub）",
            "en": "zhipu-articles", "zh": "zhipu-articles-zh",
            "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "zhipu-articles-zh/README.md",
            "note": "GLM 模型卡+THUDM 仓库+GLM-4.5/130B/4-Voice 论文",
        },
        {
            "name": "小米 MiMo", "site": "github.com/XiaomiMiMo",
            "en": "xiaomi-articles", "zh": "xiaomi-articles-zh",
            "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "xiaomi-articles-zh/README.md",
            "note": "模型卡/发布日志+MiMo/VL/Audio 论文",
        },
        {
            "name": "阶跃星辰 StepFun", "site": "github.com/stepfun-ai",
            "en": "stepfun-articles", "zh": "stepfun-articles-zh",
            "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "stepfun-articles-zh/README.md",
            "note": "模型卡+Step-Video/Step-Audio 系列论文",
        },
        {
            "name": "蚂蚁 InclusionAI（Ling）", "site": "github.com/inclusionAI",
            "en": "ling-articles", "zh": "ling-articles-zh",
            "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "ling-articles-zh/README.md",
            "note": "Ling/Ming/Ring 仓库+300B 等论文",
        },
        {
            "name": "xAI", "site": "x.ai/news（Wayback）",
            "en": "xai-articles", "zh": "xai-articles-zh",
            "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "xai-articles-zh/README.md",
            "note": "Grok 全系发布文 86 篇（Wayback 存档）",
        },
        {
            "name": "Meta AI（FAIR）", "site": "ai.meta.com/blog（Wayback）",
            "en": "meta-ai-articles", "zh": "meta-ai-articles-zh",
            "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "meta-ai-articles-zh/README.md",
            "note": "历史博文（Wayback 存档）+Llama2/3、SAM、DINO 系列论文",
        },
        {
            "name": "Stanford CS329A 课程", "site": "cs329a.stanford.edu",
            "en": "cs329a-articles", "zh": "cs329a-articles-zh",
            "guide": "TRANSLATION_GUIDE_CS329A.md", "readme": "cs329a-articles-zh/README.md",
            "note": "自我改进 AI 智能体：课程页面+24 讲日程+34 篇指定阅读全译（含 DGM 428K 分片）",
        },
        {
            "name": "Stanford MATH 289 课程", "site": "web.stanford.edu/class/math289",
            "en": "math289-articles", "zh": "math289-articles-zh",
            "guide": None, "readme": "math289-articles-zh/README.md",
            "note": "变化世界中的数学实践：主页+大纲+编程基础讲义全译；Missing Semester 有官方中文版直接参考",
        },
        {
            "name": "Microsoft AI", "site": "microsoft.ai/news",
            "en": "microsoft-articles", "zh": "microsoft-articles-zh",
            "guide": None, "readme": "microsoft-articles-zh/README.md",
            "note": "2026-10-16 建库，microsoft.ai 直连可抓",
        },
        {
            "name": "苏剑林《科学空间》", "site": "kexue.fm",
            "en": "sujianlin-articles", "zh": None,
            "guide": None, "readme": "sujianlin-articles/README.md",
            "note": "中文原文全量归档（1336 篇），无需翻译；细目见 INDEX.md",
        },
        {
            "name": "知乎 AI 专栏", "site": "zhuanlan.zhihu.com",
            "en": "zhihu-articles", "zh": None,
            "guide": None, "readme": "zhihu-articles/README.md",
            "note": "中文原创 AI 专栏文章，仅归档不翻译；crawl_zhihu.py 按关键词发现+下载（需 zhihu auth 登录）",
        },
        {
            "name": "Harvard CS2680 现代 AI 系统", "site": "cs2680.seas.harvard.edu",
            "en": "cs2680-articles", "zh": "cs2680-articles-zh",
            "guide": None, "readme": "cs2680-articles-zh/README.md",
            "note": "2026-11-16 建库：课程主页/政策/作业×5/期末项目/论文讨论 + 14 份讲义 PDF（570 页文本化）全译；2026-12-01 新增 Agent 评测笔记（48 基准目录）与计算环境 5 页（Claude Code/API/GPU 集群/AWS）全译",
        },
        {
            "name": "Lenny's Podcast 访谈", "site": "lennysnewsletter.com",
            "en": "lenny-articles", "zh": "lenny-articles-zh",
            "guide": None, "readme": "lenny-articles/README.md",
            "note": "2026-12-01 建库：访谈字幕/音频转写归档 + 全译（YouTube 字幕 429 时用本地 Whisper 转写）",
        },
        {
            "name": "Aligning AI Teams（多智能体对齐论文）", "site": "arxiv.org",
            "en": "aiteams-articles", "zh": "aiteams-articles-zh",
            "guide": None, "readme": "aiteams-articles/README.md",
            "note": "2026-12-01 建库：arXiv 2611.17820《Aligning AI Teams》（37 页，单智能体对齐向多智能体团队迁移的失败机制与干预）全译；配套 GitHub 仓库待网络恢复补收",
        },
        {
            "name": "SOSP 2026 录用论文", "site": "sigops.org",
            "en": "sosp2026-articles", "zh": "sosp2026-articles-zh",
            "guide": None, "readme": "sosp2026-articles-zh/README.md",
            "note": "2026-11-16 建库：SOSP 2026 官方录用名单（论文标题保留英文）",
        },
        {
            "name": "Hao AI Lab @ UCSD", "site": "haoailab.com",
            "en": "haoailab-articles", "zh": "haoailab-articles-zh",
            "guide": None, "readme": "haoailab-articles-zh/README.md",
            "note": "2026-11-16 建库：FastVideo/FastH3/ORA/UniServe 等博客全量归档+翻译",
        },
        {
            "name": "AI Engineer Code Summit 演讲", "site": "youtube.com/@aiengineer",
            "en": "aiecs-articles", "zh": "aiecs-articles-zh",
            "guide": None, "readme": "aiecs-articles-zh/README.md",
            "note": "2026-11-17 建库：大会演讲字幕转写+全译（yt-dlp 代理拉字幕/音频，自动字幕修正 ASR 错词）",
        },
        {
            "name": "Locsic 观点（AI infra 双语博客）", "site": "locsic.com",
            "en": "locsic-articles", "zh": "locsic-articles-zh",
            "guide": None, "readme": "locsic-articles-zh/README.md",
            "note": "2026-11-21 建库：193 篇双语全量（EN 原文层 + 官方中文层直收录）；抓取须强制解析 EdgeOne 正常边缘 IP（--resolve / Host 头直连）",
        },
        {
            "name": "Stanford CS329Z 工程 AI 智能体", "site": "cs329z.stanford.edu",
            "en": "cs329z-articles", "zh": "cs329z-articles-zh",
            "guide": None, "readme": "cs329z-articles-zh/README.md",
            "note": "2026-11-22 建库（CS329A 姊妹课）：主页/logistics/项目指南/Paper Video 作业已收全译；讲义 404 未公开、10 视频字幕与 GitHub org 挂起待通道恢复",
        },
    ]

    rows = ["| 来源 | 原文站点 | 英文存档 | 中文翻译 | 篇数 | 索引 |",
            "|---|---|---|---|---|---|"]
    for p in projects:
        if p["en"] == "openai-articles":
            en_n = count_md(ROOT / p["en"] / "posts")
        elif p["en"] == "lilianweng-articles":
            en_n = count_md(ROOT / p["en"] / "posts") + 1  # + faq.md
        else:
            en_n = count_md(ROOT / p["en"])
        total_en += en_n
        if p["zh"]:
            zh_n = count_md(ROOT / p["zh"])
            if p["zh"] == "lilianweng-articles-zh":
                zh_n = count_md(ROOT / p["zh"] / "posts") + 1
            total_zh += zh_n
            zh_cell = f"[{p['zh']}/]({p['zh']}/)（{zh_n}）"
            cnt = f"{en_n} / {zh_n}"
        else:
            zh_cell = "—（原文为中文）"
            cnt = f"{en_n}"
        guide_cell = f"[规范]({p['guide']})" if p["guide"] else "—"
        rows.append(
            f"| {p['name']} | {p['site']} | [{p['en']}/]({p['en']}/)（{en_n}） | {zh_cell} | {cnt} | {guide_cell} · [目录]({p['readme']}) |"
        )

    notes = [p for p in projects if p["note"]]

    readme = f"""# 优秀 AI / 技术博客文章归档与中文翻译

收录 {len(projects)} 个高质量技术博客来源的全量文章归档与完整中文翻译
（英文存档 `{len(projects) - 1}` 源 + 中文原文 `1` 源；苏剑林博客为中文站点，仅归档）。

> 累计：英文/原文归档 **{total_en}** 篇，中文译文 **{total_zh}** 篇。
> 每日自动同步：定时任务按 [DAILY_SYNC_SOP.md](DAILY_SYNC_SOP.md) 拉取各源新文章、归档并翻译，随后更新本索引并推送 GitHub。

## 项目总览

{chr(10).join(rows)}

## 说明

"""
    for p in notes:
        readme += f"- **{p['name']}**：{p['note']}\n"
    readme += """
- 三个 Google 来源（DeepMind / Gemini / Google Blog）另有合并详表索引：[google-articles-zh-README.md](google-articles-zh-README.md)
- 翻译均为全文完整翻译，术语一致性由各 `TRANSLATION_GUIDE_*.md` 规范约束；公式保留原始 LaTeX，代码块不译
- 抓取与索引构建脚本（`crawl_*.py` / `build_*.py`）保留在仓库根目录，便于每日同步任务复用

## 目录结构

```
├── <来源>-articles/        # 英文原文归档（markdown）
├── <来源>-articles-zh/     # 中文翻译（文件名与原文一一对应）
├── TRANSLATION_GUIDE_*.md  # 各来源翻译规范
├── crawl_*.py              # 抓取脚本
├── build_*_index.py        # 索引构建脚本
├── build_master_index.py   # 主索引生成（本文件）
└── DAILY_SYNC_SOP.md       # 每日同步作业指导书
```

## 每日自动更新

本仓库由 ZCode 定时任务驱动，每天自动执行：

1. 检查各源站点是否有新文章发布
2. 新文章抓取归档为英文 markdown（`<来源>-articles/`）
3. 按对应翻译规范全文翻译（`<来源>-articles-zh/`）
4. 更新各项目 README 与本主索引
5. 提交并推送 GitHub

详细流程与各源抓取注意事项见 [DAILY_SYNC_SOP.md](DAILY_SYNC_SOP.md)。
"""
    (ROOT / "README.md").write_text(readme)
    print(f"根 README.md 已生成：EN {total_en} / ZH {total_zh}")


if __name__ == "__main__":
    main()
