#!/usr/bin/env python3
"""Convert downloaded Anthropic /research/ article pages to Markdown archive.

The engineering blog moved from /engineering/<slug> to /research/<slug> (old URLs
308-redirect). build_claudecode_archive.py handles the old page layout; this script handles
the redesigned article page, whose <article> is laid out as:

    span | div *_Bar (reading progress) | header *_Header (title/date/TOC)
    | div *_ContentWrapper [ IntroSummaryWrapper | ConstellationPanel* | *_body | Footnotes ]
    | section *_Section (acknowledgments)

Only the intro summary, body, footnotes and closing section are kept. Class tokens are
hash-prefixed (e.g. EaEYjq_Footnotes), so elements are matched on the class stem.

Input:  <download dir>/<slug>.html, fetched separately (see DAILY_SYNC_SOP.md §5)
Output: claudecode-articles/<slug>.md with the same frontmatter as build_claudecode_archive.py

Usage:
    .venv/bin/python -I build_claudecode_research_archive.py --in <download dir> \
        [--out claudecode-articles] [--crawled YYYY-MM-DD] [--overwrite] <slug> [<slug> ...]

Offline: opens local files only and never makes a network request. The inputs are untrusted
downloads and are only parsed, never executed.
"""
import argparse
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from markdownify import markdownify as md

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "claudecode-articles"
BASE = "https://www.anthropic.com"

SLUG_RE = re.compile(r"^[A-Za-z0-9_-]+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# The article's date lives in the page's embedded data, not in visible text.
PUBLISHED_RE = re.compile(r'publishedOn\\?":\\?"(\d{4}-\d{2}-\d{2})')
HEADER_DATE_RE = re.compile(r"Published\s+([A-Z][a-z]{2}\s+\d{1,2},\s+\d{4})")
FOOTNOTE_ID_RE = re.compile(r"^footnote-(\d+)$")
KEEP_SCHEMES = ("http://", "https://", "mailto:", "#", "data:")
DROP_TAGS = ("script", "style", "nav", "footer", "noscript", "form")


def class_stem(node, stem):
    """True when one of the node's class tokens ends in `_<stem>`."""
    return any(tok.endswith("_" + stem) for tok in (node.get("class") or []))


def safe_target(root, name):
    if not SLUG_RE.match(name):
        raise ValueError(f"unsafe slug rejected: {name!r}")
    target = (root / f"{name}.md").resolve()
    if not target.is_relative_to(root.resolve()):
        raise ValueError(f"resolved path outside output root: {name!r}")
    return target


def published_date(html, header):
    m = PUBLISHED_RE.search(html)
    if m:
        return m.group(1)
    if header is not None:
        m = HEADER_DATE_RE.search(header.get_text(" ", strip=True))
        if m:
            return datetime.strptime(m.group(1), "%b %d, %Y").strftime("%Y-%m-%d")
    return ""


def extract_title(soup):
    h1 = soup.find("h1")
    title = h1.get_text(" ", strip=True) if h1 else ""
    if not title:
        raise RuntimeError("no <h1>")
    return title


def content_nodes(article):
    """Direct children of <article> that carry the article text, in page order."""
    keep = []
    for wrap in article.find_all(recursive=False):
        if not class_stem(wrap, "ContentWrapper"):
            continue
        for child in wrap.find_all(recursive=False):
            # "Related articles" flyout panels; their class is hash-prefixed too.
            if any("ConstellationPanel" in tok for tok in (child.get("class") or [])):
                continue
            keep.append(child)
    keep += [c for c in article.find_all(recursive=False) if c.name == "section" and class_stem(c, "Section")]
    if not keep:
        raise RuntimeError("nothing kept from <article>")
    return keep


def normalize_footnotes(holder):
    """<p id="footnote-3"><span class="…_Sup">03</span>Text… → "3. Text…" (an ordered list)."""
    for note in holder.find_all(id=FOOTNOTE_ID_RE):
        number = int(FOOTNOTE_ID_RE.match(note["id"]).group(1))
        # BeautifulSoup tests a class_ callable against each class token in turn.
        label = note.find("span", class_=lambda tok: tok.endswith("_Sup"))
        if label is not None:
            label.replace_with(f"{number}. ")


def convert(html, slug):
    soup = BeautifulSoup(html, "html.parser")
    article = soup.find("article")
    if article is None:
        raise RuntimeError("no <article>")
    title = extract_title(soup)
    date = published_date(html, article.find("header"))

    holder = soup.new_tag("div")
    for node in content_nodes(article):
        holder.append(node.extract())
    for sel in DROP_TAGS:
        for el in holder.select(sel):
            el.decompose()
    normalize_footnotes(holder)
    for tag, attr in (("a", "href"), ("img", "src")):
        for el in holder.find_all(tag):
            value = el.get(attr)
            if value and not value.startswith(KEEP_SCHEMES):
                el[attr] = urljoin(BASE, value)
    for el in holder.find_all(["a", "img"]):
        value = el.get("href") or el.get("src") or ""
        if value and not value.startswith(KEEP_SCHEMES):
            raise RuntimeError(f"non-http link left in body: {value[:80]!r}")

    text = re.sub(r"\n{3,}", "\n\n", md(str(holder), heading_style="ATX", bullets="-")).strip()
    if len(text) < 500:
        raise RuntimeError(f"content too short: {len(text)}")
    return title, date, text


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--in", dest="src", required=True, help="directory holding <slug>.html downloads")
    ap.add_argument("--out", default=str(OUT), help="archive directory (default: claudecode-articles)")
    ap.add_argument("--crawled", default=time.strftime("%Y-%m-%d"))
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("slugs", nargs="+")
    args = ap.parse_args()
    if not DATE_RE.match(args.crawled):
        sys.exit("bad --crawled date (want YYYY-MM-DD)")
    root, src = Path(args.out).resolve(), Path(args.src).resolve()
    if not root.is_dir():
        sys.exit(f"output dir missing: {root}")

    failed = 0
    for slug in args.slugs:
        try:
            page = (src / f"{slug}.html").resolve()
            if not page.is_relative_to(src):
                raise ValueError("page path escaped input dir")
            title, date, text = convert(page.read_text(encoding="utf-8", errors="ignore"), slug)
            out = safe_target(root, slug)
            if out.exists() and not args.overwrite:
                raise FileExistsError(f"{out.name} exists (use --overwrite)")
            url = f"{BASE}/research/{slug}"
            fm = [f'title: "{title.replace(chr(34), chr(39))}"', f"source: {url}"]
            if date:
                fm.append(f"published: {date}")
            fm.append(f"crawled: {args.crawled}")
            out.write_text("---\n" + "\n".join(fm) + "\n---\n\n"
                           f"# {title}\n\n> 原文：[{title}]({url}) · Anthropic Engineering Blog\n\n{text}\n",
                           encoding="utf-8")
            print(f"ok   {slug:45s} {date:10s} {len(text):>7d} chars  "
                  f"h2/h3 {len(re.findall(r'^## ', text, re.M))}/{len(re.findall(r'^### ', text, re.M))}  "
                  f"imgs {text.count('![')}  {title[:50]}")
        except Exception as e:  # report per slug, keep going
            failed += 1
            print(f"ERR  {slug}: {e}")
    print(json.dumps({"ok": len(args.slugs) - failed, "error": failed}))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
