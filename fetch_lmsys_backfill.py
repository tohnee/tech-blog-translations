#!/usr/bin/env python3
"""Backfill missing LMSYS/SGLang blog posts (2026-08-29 onward) into sglang-articles/.

Listing metadata (title/author/date/previewImg) comes from the embedded Next.js JSON
on https://lmsys.org/blog/; each post body is extracted from its <article> tag.
Serial fetch with delay; idempotent (skips existing files).
"""
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup
from markdownify import markdownify as md

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "sglang-articles"
PROXY = "http://127.0.0.1:7890"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

EXCLUDE = {
    "2023-03-30-vicuna", "2023-05-03-arena", "2023-05-10-leaderboard",
    "2023-05-25-leaderboard", "2023-06-09-api-server", "2023-06-22-leaderboard",
    "2023-06-29-longchat", "2023-07-20-dataset", "2023-10-30-toxicchat",
    "2023-11-14-llm-decontaminator", "2023-11-15-slora", "2023-11-21-lookahead-decoding",
    "2023-12-07-leaderboard", "2024-03-01-policy", "2024-04-19-arena-hard",
    "2024-05-02-kaggle-competition", "2024-05-08-llama3", "2024-05-17-category-hard",
    "2024-06-27-multimodal", "2024-07-01-routellm", "2024-08-28-style-control",
    "2024-09-13-redteam-arena", "2024-09-20-arena-new-site",
    "2025-11-23-fellowship-apply", "2026-06-08-lmsys-phd-fellowship",
}


def fetch(url: str) -> str:
    opener = urllib.request.build_opener(
        urllib.request.ProxyHandler({"http": PROXY, "https": PROXY})
    )
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return opener.open(req, timeout=90).read().decode("utf-8", "replace")


def listing_meta() -> dict:
    html = fetch("https://lmsys.org/blog/")
    # entries look like: {\"slug\":\"...\",\"title\":\"...\",\"author\":\"...\",\"date\":\"...\",\"previewImg\":\"...\"}
    meta = {}
    for m in re.finditer(
        r'\\"slug\\":\\"([0-9]{4}-[0-9]{2}-[0-9]{2}-[a-zA-Z0-9\-]+)\\",\\"title\\":\\"(.*?)\\",\\"author\\":\\"(.*?)\\",\\"authorHtml\\":.*?\\"date\\":\\"(.*?)\\",\\"previewImg\\":\\"(.*?)\\"',
        html,
    ):
        slug, title, author, date, img = m.groups()
        meta[slug] = {
            "title": title.replace('\\"', '"'),
            "author": author.replace('\\"', '"'),
            "date": date,
            "previewImg": img,
        }
    return meta


def extract_body(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    art = soup.select_one("article") or soup.select_one("main")
    if art is None:
        return ""
    for t in art.find_all(["script", "style", "nav", "footer"]):
        t.decompose()
    body = md(str(art), heading_style="ATX", bullets="-")
    return re.sub(r"\n{3,}", "\n\n", body).strip()


def main() -> None:
    meta = listing_meta()
    have = {p.stem for p in OUT.glob("*.md")}
    todo = sorted(s for s in meta if s not in have and s not in EXCLUDE)
    print(f"listing={len(meta)} have={len(have)} todo={len(todo)}")
    ok = fail = 0
    for i, slug in enumerate(todo, 1):
        out = OUT / f"{slug}.md"
        if out.exists() and out.stat().st_size > 300:
            print(f"[{i}/{len(todo)}] cached {slug}")
            continue
        try:
            html = fetch(f"https://lmsys.org/blog/{slug}")
            body = extract_body(html)
            if len(body) < 200:
                print(f"[{i}/{len(todo)}] SHORT {slug} ({len(body)})")
                fail += 1
                continue
            m = meta[slug]
            fm = (
                "---\n"
                f'title: "{m["title"].replace(chr(34), chr(39))}"\n'
                f'author: "{m["author"].replace(chr(34), chr(39))}"\n'
                f'date: "{m["date"]}"\n'
                f"previewImg: {m['previewImg']}\n"
                "type: blog\n"
                "---\n\n"
            )
            out.write_text(fm + body + "\n", encoding="utf-8")
            print(f"[{i}/{len(todo)}] ok {slug} ({len(body)})")
            ok += 1
        except Exception as e:  # noqa: BLE001
            print(f"[{i}/{len(todo)}] FAIL {slug}: {e}")
            fail += 1
        time.sleep(2)
    print(f"done ok={ok} fail={fail}")


if __name__ == "__main__":
    sys.exit(main())
