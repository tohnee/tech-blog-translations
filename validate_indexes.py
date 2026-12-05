"""Offline checks for index links and same-page navigation in Chinese articles."""
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
import re
from unicodedata import category
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt

from build_master_index import INDEX_NAMES, PROJECTS, article_paths, ignored_markdown

MARKDOWN = MarkdownIt("commonmark").enable(["table", "strikethrough"])
FRONT_MATTER = re.compile(r"\A---[ \t]*\n.*?\n(?:---|\.\.\.)[ \t]*\n", re.DOTALL)


@dataclass
class MarkdownPage:
    headings: list = field(default_factory=list)
    links: list = field(default_factory=list)
    anchors: set = field(default_factory=set)
    navigation: list = field(default_factory=list)


class HtmlLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.anchors = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for key in ("id", "name") if tag == "a" else ("id",):
            if attrs.get(key):
                self.anchors.add(attrs[key])
        target = attrs.get({"a": "href", "img": "src"}.get(tag))
        if target:
            self.links.append((self.getpos()[0] - 1, target))


def slugify(title):
    return "".join(
        "-" if char == " " else char
        for char in title.lower().strip()
        if char in " -_" or category(char)[0] in "LMN"
    )


def read_page(text):
    text = FRONT_MATTER.sub(lambda match: "\n" * match[0].count("\n"), text, count=1)
    page = MarkdownPage()
    claimed = set()
    tokens = MARKDOWN.parse(text)
    in_toc = False
    list_depth = 0
    for index, token in enumerate(tokens):
        line = token.map[0] + 1 if token.map else 1
        if token.type == "list_item_open":
            list_depth += 1
        elif token.type == "list_item_close":
            list_depth -= 1
        if token.type == "heading_open":
            in_toc = False
            inline = tokens[index + 1].children or []
            title = "".join(part.content for part in inline if part.type in {"text", "code_inline", "image"})
            base = slugify(title)
            anchor = base
            serial = 1
            while anchor in claimed:
                anchor = f"{base}-{serial}"
                serial += 1
            claimed.add(anchor)
            page.anchors.add(anchor)
            page.headings.append((line, token.tag, title, anchor))
        if token.type == "html_block":
            html = HtmlLinks()
            html.feed(token.content)
            page.anchors.update(html.anchors)
            page.links.extend((line + offset, url) for offset, url in html.links)
        children = token.children or []
        if token.type == "inline":
            marker = token.content.strip(" #*_:：")
            if re.fullmatch(r"(?:本文目录|文章目录|本页目录|目录|目 录|Table of Contents|Contents|On this page)", marker, re.I):
                in_toc = True
            target = children[0].attrGet("href") if children and children[0].type == "link_open" else None
            one_link = target and children[-1].type == "link_close" and sum(c.type == "link_open" for c in children) == 1
            if in_toc or (list_depth and one_link):
                page.navigation.extend(inline_navigation(children, line))
            elif tokens[index - 1].type == "heading_open":
                page.navigation.extend(item for item in inline_navigation(children, line) if item[2] == "#")
        for child in children:
            if child.type in {"link_open", "image"}:
                target = child.attrGet("href" if child.type == "link_open" else "src")
                if target:
                    page.links.append((line, target))
            if child.type == "html_inline":
                html = HtmlLinks()
                html.feed(child.content)
                page.anchors.update(html.anchors)
                page.links.extend((line + offset, url) for offset, url in html.links)
    return page


def inline_navigation(children, line):
    target = None
    label = ""
    for child in children:
        if child.type == "link_open":
            target = child.attrGet("href") or ""
            label = ""
        elif child.type == "link_close":
            if target and target.startswith("#") and not re.fullmatch(r"[\d.\[\]()↩↑\s]+", label):
                yield line, target, label
            target = None
        elif target and child.type in {"text", "code_inline"}:
            label += child.content


def check_links(root, paths, *, navigation_only=False):
    root = root.resolve()
    pages = {}
    directory_entries = {}
    problems = []

    def parse(path):
        if path not in pages:
            pages[path] = read_page(path.read_text(encoding="utf-8"))
        return pages[path]

    def exists(path):
        if path == root:
            return True
        if path.parent not in directory_entries:
            directory_entries[path.parent] = (
                {entry.name for entry in path.parent.iterdir()}
                if path.parent.is_dir() and exists(path.parent) else set()
            )
        return path.name in directory_entries[path.parent]

    for relative in paths:
        index = root / relative
        text = index.read_text(encoding="utf-8")
        if navigation_only and not re.search(r"\]\(\s*<?#|href\s*=|^\s*\[[^\]]+\]:\s*<?#", text, re.I | re.M):
            continue
        page = read_page(text)
        pages[index] = page
        links = ((line, target) for line, target, _ in page.navigation) if navigation_only else page.links
        for line, target in links:
            try:
                link = urlsplit(target)
            except ValueError:
                problems.append(f"{relative}:{line}: 无法解析链接 {target}")
                continue
            if link.scheme or link.netloc:
                continue
            destination = index
            if link.path:
                base = root if link.path.startswith("/") else index.parent
                destination = (base / unquote(link.path).lstrip("/")).resolve()
                if not destination.is_relative_to(root) or not exists(destination):
                    problems.append(f"{relative}:{line}: 找不到仓库内路径 {target}")
                    continue
            if link.fragment:
                if destination.is_dir():
                    destination /= "README.md"
                if destination.suffix.lower() == ".md":
                    fragment = unquote(link.fragment)
                    if not exists(destination) or fragment not in parse(destination).anchors:
                        problems.append(f"{relative}:{line}: 找不到章节锚点 {target}")
    return problems


def validate_repository(root, outputs):
    supplemental = (
        path.relative_to(root)
        for project in PROJECTS
        for directory in (project["en"], project["zh"]) if directory
        for path in (root / directory).glob("*.md")
        if path.name in INDEX_NAMES and path.relative_to(root) not in outputs
    )
    indexes = sorted(path for path in set(outputs).union(supplemental) if (root / path).is_file())
    ignored = ignored_markdown(root)
    translations = [
        Path(project["zh"]) / relative
        for project in PROJECTS if project["zh"]
        for relative in article_paths(root, project["zh"], ignored)
    ]
    problems = check_links(root, indexes)
    problems.extend(check_links(root, translations, navigation_only=True))
    for problem in problems:
        print(problem)
    print(f"检查 {len(indexes)} 份索引、{len(translations)} 份中文资料，发现 {len(problems)} 个链接问题")
    return problems
