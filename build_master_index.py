#!/usr/bin/env python3
"""Generate the repository homepage and source indexes from the article files."""
import argparse
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
import json
from os import fsdecode
from os.path import relpath
from pathlib import Path
import re
import subprocess
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
START = "<!-- BEGIN GENERATED INDEX -->"
END = "<!-- END GENERATED INDEX -->"
GOOGLE_INDEX = Path("google-articles-zh-README.md")
GOOGLE_DIRS = ("deepmind-articles", "gemini-articles", "google-blog-articles")
INDEX_NAMES = {"README.md", "INDEX.md", "INFRA_INDEX.md", "_PROGRESS.md", "titles.md"}


PROJECTS = [
    {
        "name": "OpenAI", "site": "openai.com/blog",
        "en": "openai-articles", "zh": "openai-articles-zh",
        "guide": "TRANSLATION_GUIDE_OPENAI.md",
        "readme": "openai-articles-zh/README.md",
    },
    {
        "name": "Google DeepMind", "site": "deepmind.google/blog",
        "en": "deepmind-articles", "zh": "deepmind-articles-zh",
        "guide": "TRANSLATION_GUIDE_GOOGLE.md",
        "readme": "deepmind-articles-zh/README.md",
    },
    {
        "name": "Gemini", "site": "blog.google（gemini 栏目）",
        "en": "gemini-articles", "zh": "gemini-articles-zh",
        "guide": "TRANSLATION_GUIDE_GOOGLE.md",
        "readme": "gemini-articles-zh/README.md",
    },
    {
        "name": "Google Blog", "site": "blog.google/innovation-and-ai",
        "en": "google-blog-articles", "zh": "google-blog-articles-zh",
        "guide": "TRANSLATION_GUIDE_GOOGLE.md",
        "readme": "google-blog-articles-zh/README.md",
    },
    {
        "name": "vLLM", "site": "blog.vllm.ai",
        "en": "vllm-articles", "zh": "vllm-articles-zh",
        "guide": "TRANSLATION_GUIDE_VLLM.md",
        "readme": "vllm-articles-zh/README.md",
    },
    {
        "name": "SGLang / LMSYS", "site": "lmsys.org/blog",
        "en": "sglang-articles", "zh": "sglang-articles-zh",
        "guide": "TRANSLATION_GUIDE_SGLANG.md",
        "readme": "sglang-articles-zh/README.md",
    },
    {
        "name": "Claude Code / Anthropic", "site": "anthropic.com（工程博客）",
        "en": "claudecode-articles", "zh": "claudecode-articles-zh",
        "guide": "TRANSLATION_GUIDE_CLAUDECODE.md",
        "readme": "claudecode-articles-zh/README.md",
    },
    {
        "name": "Claude 博客", "site": "claude.com/blog",
        "en": "claude-blog-articles", "zh": "claude-blog-articles-zh",
        "guide": "TRANSLATION_GUIDE_CLAUDE_BLOG.md",
        "readme": "claude-blog-articles-zh/README.md",
    },
    {
        "name": "OpenAI 开发者博客", "site": "developers.openai.com/blog",
        "en": "openai-dev-articles", "zh": "openai-dev-articles-zh",
        "guide": "TRANSLATION_GUIDE_CLAUDE_BLOG.md",
        "readme": "openai-dev-articles-zh/README.md",
    },
    {
        "name": "Lilian Weng", "site": "lilianweng.github.io",
        "en": "lilianweng-articles", "zh": "lilianweng-articles-zh",
        "guide": "TRANSLATION_GUIDE_LILIANWENG.md",
        "readme": "lilianweng-articles-zh/README.md",
    },
    {
        "name": "Sebastian Raschka", "site": "sebastianraschka.com",
        "en": "sebastianraschka-articles", "zh": "sebastianraschka-articles-zh",
        "guide": None, "readme": "sebastianraschka-articles-zh/README.md",
    },
    {
        "name": "SemiAnalysis", "site": "semianalysis.com",
        "en": "semianalysis-articles", "zh": "semianalysis-articles-zh",
        "guide": "TRANSLATION_GUIDE_SEMIANALYSIS.md",
        "readme": "semianalysis-articles-zh/README.md",
        "show_attribution": True,
    },
    {
        "name": "Qwen 通义千问", "site": "qwenlm.github.io",
        "en": "qwen-articles", "zh": "qwen-articles-zh",
        "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "qwen-articles-zh/README.md",
    },
    {
        "name": "DeepSeek 深度求索", "site": "api-docs.deepseek.com/news",
        "en": "deepseek-articles", "zh": "deepseek-articles-zh",
        "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "deepseek-articles-zh/README.md",
    },
    {
        "name": "Thinking Machines Lab", "site": "thinkingmachines.ai/blog",
        "en": "thinkingmachines-articles", "zh": "thinkingmachines-articles-zh",
        "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "thinkingmachines-articles-zh/README.md",
    },
    {
        "name": "MiniMax 稀宇科技", "site": "minimax.io/blog",
        "en": "minimax-articles", "zh": "minimax-articles-zh",
        "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "minimax-articles-zh/README.md",
    },
    {
        "name": "智谱 Z.ai / THUDM", "site": "z.ai（HF/GitHub）",
        "en": "zhipu-articles", "zh": "zhipu-articles-zh",
        "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "zhipu-articles-zh/README.md",
    },
    {
        "name": "小米 MiMo", "site": "github.com/XiaomiMiMo",
        "en": "xiaomi-articles", "zh": "xiaomi-articles-zh",
        "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "xiaomi-articles-zh/README.md",
    },
    {
        "name": "阶跃星辰 StepFun", "site": "github.com/stepfun-ai",
        "en": "stepfun-articles", "zh": "stepfun-articles-zh",
        "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "stepfun-articles-zh/README.md",
    },
    {
        "name": "蚂蚁 InclusionAI（Ling）", "site": "github.com/inclusionAI",
        "en": "ling-articles", "zh": "ling-articles-zh",
        "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "ling-articles-zh/README.md",
    },
    {
        "name": "xAI", "site": "x.ai/news（Wayback）",
        "en": "xai-articles", "zh": "xai-articles-zh",
        "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "xai-articles-zh/README.md",
    },
    {
        "name": "Meta AI（FAIR）", "site": "ai.meta.com/blog（Wayback）",
        "en": "meta-ai-articles", "zh": "meta-ai-articles-zh",
        "guide": "TRANSLATION_GUIDE_AI_VENDORS.md", "readme": "meta-ai-articles-zh/README.md",
    },
    {
        "name": "Stanford CS329A 课程", "site": "cs329a.stanford.edu",
        "en": "cs329a-articles", "zh": "cs329a-articles-zh",
        "guide": "TRANSLATION_GUIDE_CS329A.md", "readme": "cs329a-articles-zh/README.md",
    },
    {
        "name": "Stanford MATH 289 课程", "site": "web.stanford.edu/class/math289",
        "en": "math289-articles", "zh": "math289-articles-zh",
        "guide": None, "readme": "math289-articles-zh/README.md",
    },
    {
        "name": "Microsoft AI", "site": "microsoft.ai/news",
        "en": "microsoft-articles", "zh": "microsoft-articles-zh",
        "guide": None, "readme": "microsoft-articles-zh/README.md",
    },
    {
        "name": "苏剑林《科学空间》", "site": "kexue.fm",
        "en": "sujianlin-articles", "zh": None,
        "guide": None, "readme": "sujianlin-articles/README.md",
    },
    {
        "name": "知乎 AI 专栏", "site": "zhuanlan.zhihu.com",
        "en": "zhihu-articles", "zh": None,
        "guide": None, "readme": "zhihu-articles/README.md",
    },
    {
        "name": "Harvard CS2680 现代 AI 系统", "site": "cs2680.seas.harvard.edu",
        "en": "cs2680-articles", "zh": "cs2680-articles-zh",
        "guide": None, "readme": "cs2680-articles-zh/README.md",
    },
    {
        "name": "Lenny's Podcast 访谈", "site": "lennysnewsletter.com",
        "en": "lenny-articles", "zh": "lenny-articles-zh",
        "guide": None, "readme": "lenny-articles/README.md",
    },
    {
        "name": "Aligning AI Teams（多智能体对齐论文）", "site": "arxiv.org",
        "en": "aiteams-articles", "zh": "aiteams-articles-zh",
        "guide": None, "readme": "aiteams-articles/README.md",
    },
    {
        "name": "SOSP 2026 录用论文", "site": "sigops.org",
        "en": "sosp2026-articles", "zh": "sosp2026-articles-zh",
        "guide": None, "readme": "sosp2026-articles-zh/README.md",
    },
    {
        "name": "Hao AI Lab @ UCSD", "site": "haoailab.com",
        "en": "haoailab-articles", "zh": "haoailab-articles-zh",
        "guide": None, "readme": "haoailab-articles-zh/README.md",
    },
    {
        "name": "AI Engineer Code Summit 演讲", "site": "youtube.com/@aiengineer",
        "en": "aiecs-articles", "zh": "aiecs-articles-zh",
        "guide": None, "readme": "aiecs-articles-zh/README.md",
    },
    {
        "name": "Locsic 观点（AI infra 双语博客）", "site": "locsic.com",
        "en": "locsic-articles", "zh": "locsic-articles-zh",
        "guide": None, "readme": "locsic-articles-zh/README.md",
    },
    {
        "name": "Stanford CS329Z 工程 AI 智能体", "site": "cs329z.stanford.edu",
        "en": "cs329z-articles", "zh": "cs329z-articles-zh",
        "guide": None, "readme": "cs329z-articles-zh/README.md",
    },
    {
        "name": "智能体研究与评测资料", "site": "anthropic.com / bair.berkeley.edu / metr.org / HAL / HarnessAudit",
        "en": "agent-research-articles", "zh": "agent-research-articles-zh",
        "guide": None, "readme": "agent-research-articles-zh/README.md",
    },
]


@dataclass(frozen=True)
class Document:
    path: Path
    title: str
    date: str
    source: str
    author: str
    preview: bool
    official: bool
    transcript: bool


def ignored_markdown(root):
    if not (root / ".git").exists():
        return set()
    names = subprocess.check_output(
        ["git", "ls-files", "--others", "--ignored", "--exclude-standard", "-z", "--", "*.md"],
        cwd=root,
    )
    return {Path(fsdecode(name)) for name in names.split(b"\0") if name}


def article_paths(root, directory, ignored):
    base = root / directory
    for path in sorted(base.rglob("*.md")):
        relative = path.relative_to(base)
        if path.name in INDEX_NAMES or any(part.startswith(".") for part in relative.parts):
            continue
        if path.relative_to(root) not in ignored:
            yield relative


def read_document(root, path):
    fields = {}
    heading = ""
    with (root / path).open(encoding="utf-8") as stream:
        first = stream.readline()
        if first.strip() == "---":
            for line in stream:
                if line.strip() in {"---", "..."}:
                    break
                key, separator, value = line.partition(":")
                if separator and re.fullmatch(r"[a-zA-Z_]+", key):
                    fields[key] = value.strip().strip('"\'')
        elif first.startswith("# "):
            heading = first[2:].strip()
        if not fields.get("title") and not heading:
            for line in stream:
                if line.startswith("# "):
                    heading = line[2:].strip()
                    break
    date = fields.get("date") or fields.get("created") or fields.get("published") or ""
    if not re.match(r"^\d{4}", date):
        for fmt in ("%B %d, %Y", "%b %d, %Y"):
            try:
                date = datetime.strptime(date, fmt).date().isoformat()
                break
            except ValueError:
                continue
    source = next(
        (fields[key] for key in ("source", "url", "video", "original_url")
         if fields.get(key, "").startswith(("https://", "http://"))),
        "",
    )
    zh_source = fields.get("zh_source", "").lower()
    author = fields.get("author", "")
    if fields.get("authors"):
        try:
            authors = json.loads(fields["authors"])
        except json.JSONDecodeError:
            authors = []
        if isinstance(authors, list) and authors:
            author = ", ".join(str(name) for name in authors if name)
    return Document(
        path, fields.get("title") or heading or path.stem, date, source, author,
        fields.get("paywalled", "").lower() == "true" or fields.get("audience") == "only_paid",
        bool(re.match(r"^official(?:$|[ (（])", zh_source)),
        bool(fields.get("video") and (fields.get("duration") or fields.get("event"))),
    )


def label(text):
    return re.sub(r"([\\\[\]<>|`*])", r"\\\1", " ".join(text.split()))


def local_link(index, destination, text):
    path = relpath(destination, start=index.parent).replace("\\", "/")
    return f"[{label(text)}]({quote(path, safe='/')})"


def origin_link(url):
    # Encoding brackets and pipes keeps source URLs within their table cell.
    return f"[出处](<{quote(url, safe=':/?&=%+@;,~!$*#-._')}>)"


def with_generated(root, index, section):
    path = root / index
    current = path.read_text(encoding="utf-8") if path.exists() else ""
    block = f"{START}\n\n{section.strip()}\n\n{END}"
    if START not in current and END not in current:
        return f"{current.rstrip()}\n\n{block}\n".lstrip()
    if current.count(START) != 1 or current.count(END) != 1 or current.index(START) >= current.index(END):
        raise ValueError(f"{index}: 生成区块标记不成对")
    start = current.index(START)
    end = current.index(END) + len(END)
    return current[:start] + block + current[end:]


def source_overview(project, entries):
    originals = len(entries)
    translated = sum(translation is not None for _, _, translation in entries)
    if project["zh"] is None:
        return f"中文原文 **{originals}** 份"
    return f"原文归档 **{originals}** 份 · 中文 **{translated}** 份 · 待译 **{originals - translated}** 份"


def status_for(original, translation):
    if original.preview or (translation and translation.preview):
        return "公开预览" if translation else "公开预览 · 待译"
    if translation is None:
        return "待译"
    if translation.official:
        return "官方中文"
    if original.transcript or translation.transcript:
        return "转写译文"
    return "译文"


def entry_table(index, entries, *, native=False, prefer_original=False, show_attribution=False):
    groups = defaultdict(list)
    for relative, original, translation in entries:
        group = relative.parts[0] if len(relative.parts) > 1 else ""
        groups[group].append((relative, original, translation))
    lines = []
    for group, documents in sorted(groups.items()):
        if len(groups) > 1:
            lines.extend([f"### {label(group) if group else '其他资料'}", ""])
        if native:
            columns = ["日期", "归档"]
        else:
            columns = ["日期", "标题"]
            if show_attribution:
                columns += ["原文标题", "作者"]
            columns += ["归档入口", "状态"]
        lines.extend(["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)])
        documents.sort(key=lambda entry: entry[0])
        documents.sort(key=lambda entry: entry[1].date if re.match(r"^\d{4}", entry[1].date) else "", reverse=True)
        for _, original, translation in documents:
            date = label(original.date or (translation.date if translation else "") or "—")
            if native:
                lines.append(f"| {date} | {local_link(index, original.path, original.title)} |")
                continue
            title = original.title if prefer_original or not translation else translation.title
            links = [local_link(index, original.path, "原文归档")]
            if translation:
                links.insert(0, local_link(index, translation.path, "中文"))
            source = original.source or (translation.source if translation else "")
            if source:
                links.append(origin_link(source))
            cells = [date, label(title)]
            if show_attribution:
                author = original.author or (translation.author if translation else "")
                cells += [label(original.title), label(author or "—")]
            cells += [" · ".join(links), status_for(original, translation)]
            lines.append("| " + " | ".join(cells) + " |")
        lines.append("")
    return "\n".join(lines).rstrip()


def render_home(projects, catalog):
    rows = ["| 来源 | 原文站点 | 原文归档 | 中文 | 待译 | 目录 |", "|---|---|---:|---:|---:|---|"]
    native = bilingual = chinese = 0
    for project in projects:
        original_dir = project["en"]
        entries = catalog[original_dir]
        translated = sum(translation is not None for _, _, translation in entries)
        original_link = local_link(Path("README.md"), Path(original_dir), str(len(entries)))
        translation_dir = project["zh"]
        if translation_dir:
            bilingual += len(entries)
            chinese += translated
            zh_cell = local_link(Path("README.md"), Path(translation_dir), str(translated))
            pending = str(len(entries) - translated)
        else:
            native += len(entries)
            zh_cell, pending = "中文原文", "—"
        directory = local_link(Path("README.md"), Path(project["readme"]), "目录")
        if project["guide"]:
            directory += " · " + local_link(Path("README.md"), Path(project["guide"]), "规范")
        rows.append(
            f"| {label(project['name'])} | {label(project['site'])} | {original_link} "
            f"| {zh_cell} | {pending} | {directory} |"
        )
    return "\n".join([
        f"收录 **{len(projects)}** 个来源，原文归档 **{native + bilingual}** 份，"
        f"其中中文原文 **{native}** 份。中文对应文件 **{chinese}** 份，待译 **{bilingual - chinese}** 份。",
        "",
        "中文对应文件包括译文、官方中文和公开预览等。篇数按本仓库归档文件统计。",
        "",
        "## 来源目录",
        "",
        *rows,
    ])


def render_indexes(root=ROOT, projects=PROJECTS):
    catalog = {}
    outputs = {}
    ignored = ignored_markdown(root)
    for project in projects:
        en_dir, zh_dir = project["en"], project["zh"]
        originals = tuple(article_paths(root, en_dir, ignored))
        translations = set(article_paths(root, zh_dir, ignored)) if zh_dir else set()
        orphans = translations.difference(originals)
        if orphans:
            raise ValueError(f"{zh_dir}: 中文文件缺少同路径原文\n" + "\n".join(map(str, sorted(orphans))))
        entries = [
            (
                relative, read_document(root, Path(en_dir) / relative),
                read_document(root, Path(zh_dir) / relative) if relative in translations else None,
            )
            for relative in originals
        ]
        catalog[en_dir] = entries
        canonical = Path(project["readme"])
        indexes = {canonical, Path(en_dir) / "README.md"}
        if zh_dir:
            indexes.add(Path(zh_dir) / "README.md")
        for index in sorted(indexes):
            # Existing alternate-language readmes and the homepage's canonical index.
            if index != canonical and not (root / index).is_file():
                continue
            title = f"# {project['name']}\n\n" if not (root / index).is_file() else ""
            guide = local_link(index, Path(project["guide"]), "翻译规范") if project["guide"] else ""
            intro = [source_overview(project, entries)]
            if guide:
                intro.append(guide)
            if zh_dir:
                if index.parent == Path(zh_dir):
                    intro.append(local_link(index, Path(en_dir), "原文目录"))
                else:
                    intro.append(local_link(index, Path(zh_dir), "中文目录"))
            table = entry_table(
                index, entries, native=not zh_dir,
                prefer_original=index.parent == Path(en_dir) and index != canonical,
                show_attribution=project.get("show_attribution", False),
            )
            content = f"> {' · '.join(intro)}\n\n## 归档目录\n\n{table}"
            outputs[index] = title + with_generated(root, index, content)
    outputs[Path("README.md")] = with_generated(root, Path("README.md"), render_home(projects, catalog))
    if all(directory in catalog for directory in GOOGLE_DIRS):
        lines = ["## 三源归档目录", ""]
        for project in projects:
            if project["en"] not in GOOGLE_DIRS:
                continue
            entries = catalog[project["en"]]
            lines.extend([
                f"### {project['name']}", "",
                source_overview(project, entries) + " · " + local_link(GOOGLE_INDEX, Path(project["readme"]), "来源目录"),
                "", entry_table(GOOGLE_INDEX, entries), "",
            ])
        outputs[GOOGLE_INDEX] = with_generated(root, GOOGLE_INDEX, "\n".join(lines))
    return outputs


def stale_indexes(root, outputs):
    return [
        path for path, text in outputs.items()
        if not (root / path).is_file() or (root / path).read_text(encoding="utf-8") != text
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="离线检查索引时效、仓库内链接和中文目录锚点")
    mode.add_argument("--list-updated", action="store_true", help="生成索引并输出本次改写的仓库路径 JSON 数组")
    options = parser.parse_args()
    try:
        outputs = render_indexes()
    except (ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
    stale = stale_indexes(ROOT, outputs)
    if options.check:
        from validate_indexes import validate_repository

        for index in stale:
            print(f"索引待更新: {index}")
        problems = validate_repository(ROOT, outputs)
        return 1 if stale or problems else 0
    for index in stale:
        (ROOT / index).write_text(outputs[index], encoding="utf-8")
    if options.list_updated:
        print(json.dumps([path.as_posix() for path in stale], ensure_ascii=False))
    else:
        print(f"索引 {len(outputs)} 份，更新 {len(stale)} 份")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
