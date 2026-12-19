#!/usr/bin/env python3
"""Daily inventory of every source in the repository.

Public catalog detectors and authenticated history checkpoints retain their
original coverage. Static course/event pages use a daily content snapshot.
"""
import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urljoin, urlsplit

import detect_new as detect
import wechat_discovery as wx

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out" / "daily-source-watch"
STATIC = {
    "cs329a": ["https://cs329a.stanford.edu/", "https://cs329a.stanford.edu/pastprojects.html"],
    "math289": ["https://web.stanford.edu/class/math289/"],
    "cs2680": ["https://cs2680.seas.harvard.edu/"],
    "cs329z": ["https://cs329z.stanford.edu/"],
    "sosp2026": ["https://sigops.org/s/conferences/sosp/2026/accepted.html"],
    "aiteams": ["https://arxiv.org/abs/2611.17820",
                "https://github.com/safety-research/aligning-ai-teams",
                "https://github.com/sidsrinivasan/magelab"],
    "lenny": ["https://www.lennysnewsletter.com/podcast"],

}


class Snapshot(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text = []
        self.links = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "noscript", "svg", "template"}:
            self.skip += 1
        if not self.skip and tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.links.append(href)

    def handle_endtag(self, tag):
        if tag in {"script", "style", "noscript", "svg", "template"} and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.text.append(" ".join(data.split()))


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() and path.stat().st_size else default


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def static_page(url):
    html = detect.supplementary_fetch(url)
    parser = Snapshot()
    parser.feed(html)
    text = "\n".join(parser.text)
    if len(text) < 100 or not parser.links:
        raise detect.StructureError(f"{url}: 页面未取得有效目录内容")
    if re.search(r"^(?:Just a moment|Access Denied|Verify you are human|Sign in to confirm)", text, re.I):
        raise detect.FetchError(f"{url}: 页面要求验证")
    links = sorted({urlsplit(urljoin(url, link))._replace(query="", fragment="").geturl()
                    for link in parser.links if urlsplit(urljoin(url, link)).scheme in ("http", "https")})
    return {"sha256": hashlib.sha256((text + "\n" + "\n".join(links)).encode()).hexdigest(),
            "link_count": len(links)}


def static_detector(source, urls, snapshots):
    previous = snapshots.get(source, {})
    current = {}
    candidates = []
    for url in urls:
        item = static_page(url)
        current[url] = item
        if previous.get(url) != item:
            candidates.append(("首次核对页面" if url not in previous else "页面快照有变化", url))
    snapshots[source] = current
    return len(current), candidates


def aiecs_detector():
    # The conference's own site now publishes transcripts and talk pages.
    # Track its complete session directory, with the video channel as an optional
    # secondary cue rather than a required transport for the archived event.
    url = "https://ai.engineer/code/2026"
    records = detect.require_records(detect.html_urls(detect.supplementary_fetch(url), url,
                                       r"https://ai\.engineer/code/2026/talks/([a-zA-Z0-9-]+)/?"),
                                       url, "大会演讲链接")
    existing_urls = set()
    for path in (ROOT / "aiecs-articles").rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        existing_urls.update(re.findall(r"https://ai\.engineer/code/2026/talks/[a-zA-Z0-9-]+", text))
        # Validate the archived speaker/title against the official talk before
        # suppressing its candidate. Never infer identity from a slug alone.
        speaker = re.search(r'^speaker:\s*"([^"]+)"', text, re.M)
        title = re.search(r'^title:\s*"([^"]+)"', text, re.M)
        if speaker and title:
            slug = re.sub(r"[^a-z0-9]+", "-", speaker[1].lower()).strip("-")
            if slug in records:
                body = detect.supplementary_fetch(records[slug])
                parser = Snapshot()
                parser.feed(body)
                if title[1].casefold() in " ".join(parser.text).casefold():
                    existing_urls.add(records[slug])
    return len(records), [(slug, article) for slug, article in records.items() if article not in existing_urls]


def local_wechat_status(source, account, public_paused):
    if source not in wx.ACCOUNTS:
        raise ValueError("unknown source")
    checked = stamp()
    if source in read(ROOT / "wechat_sources.json", {}):
        state = read(ROOT / "out" / "wechat-history" / source / "历史目录.json", {})
        checked_at = max(state.get("lastRequestedAt", ""), state.get("lastRefreshAt", ""))
        if not checked_at or datetime.now(timezone.utc) - datetime.fromisoformat(checked_at) > timedelta(days=2):
            return dict(status="fetch_failed", observed_count=None, candidates=[], checked_at=checked,
                        detail="未取得近期历史分页或更新检查", scope="本机授权微信读书目录")
        snapshot = wx.history_snapshot(ROOT, source, account)
        if snapshot is None:
            return dict(status="fetch_failed", observed_count=None, candidates=[], checked_at=checked,
                        detail=state.get("stopReason") or "历史记录尚未解析正式原文链接", scope="本机授权微信读书目录")
        ids, _ = wx.read_index(account, (ROOT / "article-indexes" / f"{source}.md").read_text(), allow_empty=True)
        candidates = [item for key, item in snapshot.items() if key not in ids]
        return dict(status="updated" if candidates else "no_updates", observed_count=len(snapshot), candidates=candidates,
                    checked_at=checked, scope="本机授权微信读书已解析历史链接",
                    history_exhausted=bool(state.get("sourceExhausted")), history_records=len(state.get("articles", [])))
    if public_paused:
        return dict(status="fetch_failed", observed_count=None, candidates=[], checked_at=checked,
                    detail="微信公众号公开访问暂缓，等待正常访问恢复", scope="微信公开合集或标题线索")
    result = detect.run_detectors({source: lambda: detect.detect_wechat(source)})[source]
    result["scope"] = wx.discovery_scope(account)
    return result


def zhihu_check(directory):
    interpreter = ROOT / "out" / "zhihu-venv" / "bin" / "python"
    if not interpreter.is_file():
        return dict(status="fetch_failed", observed_count=None, candidates=[], checked_at=stamp(),
                    detail="本机知乎采集环境未安装", scope="既有 AI 关键词")
    # First verify the saved profile through one ordinary search. Avoid dozens
    # of repeated requests when the site requires a fresh login.
    env = os.environ.copy()
    for key in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env[key] = "http://127.0.0.1:7890"
    preflight = (
        "from zhihu_cli.content.handlers.search import search_articles\n"
        "try:\n search_articles('推理优化', limit=2, max_items=2)\n"
        "except Exception as e:\n raise SystemExit(12 if 'Gate' in type(e).__name__ or 'need_login' in str(e) else 13)\n"
    )
    probe = subprocess.run([str(interpreter), "-c", preflight], cwd=ROOT, env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
    if probe.returncode:
        return dict(status="fetch_failed", observed_count=None, candidates=[], checked_at=stamp(),
                    detail="知乎需要重新登录验证" if probe.returncode == 12 else "知乎搜索接口暂不可用",
                    scope="既有 AI 关键词")
    state_path = ROOT / "zhihu-articles" / "_state.json"
    before = read(state_path, {})
    result = subprocess.run([str(interpreter), "-u", str(ROOT / "crawl_zhihu.py"), "--discover-only"],
                            cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, check=False, timeout=1800)
    # Signed account-gate URLs and authentication diagnostics are not written
    # to the daily report. The log stays in the ignored local work directory.
    clean_log = re.sub(r"(https?://[^?\s]+)\?[^\s]+", r"\1?[redacted]", result.stdout)
    (directory / "zhihu.log").write_text(clean_log, encoding="utf-8")
    after = read(state_path, {})
    discovered = after.get("discovered", {})
    old = before.get("discovered", {})
    keys = set(discovered) - set(old)
    failures = result.stdout.count("search error:")
    candidates = [("知乎专栏 " + key, "https://zhuanlan.zhihu.com/p/" + key)
                  for key in sorted(keys) if re.fullmatch(r"\d+", key)]
    return dict(status="fetch_failed" if result.returncode or failures else "updated" if keys else "no_updates",
                observed_count=len(discovered), candidates=candidates, checked_at=stamp(),
                detail=f"搜索失败 {failures} 组，退出码 {result.returncode}" if result.returncode or failures else "",
                scope="既有 AI 主题关键词搜索；仅发现")


def markdown_report(directory, report):
    state_labels = {"updated": "有候选", "no_updates": "范围内无新增", "fetch_failed": "抓取失败", "structure_error": "结构异常"}
    lines = ["# 全仓信息源每日追踪", "", f"日期（北京时间）{directory.name}", "",
             "候选需要经过实际发表时间、收录口径及去重核验。课程、会议等首次页面快照只建立后续变化基线。", "",
             "| 信息源 | 状态 | 观察条目 | 候选 | 范围或原因 |", "|---|---|---:|---:|---|"]
    for source, item in report.items():
        name = wx.ACCOUNTS[source].name if source in wx.ACCOUNTS else source
        observed = item.get("observed_count")
        detail = " / ".join(str(item[k]) for k in ("scope", "detail") if item.get(k)).replace("|", "／").replace("\n", " ")
        if any(candidate[0] == "首次核对页面" for candidate in item.get("candidates", []) if isinstance(candidate, (list, tuple)) and candidate):
            detail += " / 首次建立快照基线"
        lines.append(f"| {name} | {state_labels.get(item['status'], item['status'])} | {observed if observed is not None else '—'} | {len(item.get('candidates', []))} | {detail[:320]} |")
    totals = Counter(item["status"] for item in report.values())
    lines += ["", f"共检查 {len(report)} 个来源。 " + "，".join(f"{state_labels[key]} {value} 个" for key, value in totals.items()) + "。", ""]
    (directory / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reuse-today", action="store_true", help="复用当日初次跑完的非微信检测分组")
    parser.add_argument("--skip-zhihu", action="store_true", help="当前知乎探测已另行运行")
    args = parser.parse_args()
    directory = OUT / datetime.now(wx.SHANGHAI).date().isoformat()
    directory.mkdir(parents=True, exist_ok=True)
    report = {}
    for name, detectors in (("legacy", detect.legacy_detectors()), ("vendors", detect.vendor_detectors()),
                            ("additional", detect.additional_detectors())):
        path = directory / (name + ".json")
        found = read(path, None) if args.reuse_today else None
        if found is None:
            found = detect.run_detectors(detectors)
            write(path, found)
        report.update(found)
    snapshots_path = OUT / "static-snapshots.json"
    snapshots = read(snapshots_path, {})
    static_file = directory / "static.json"
    static = read(static_file, None) if args.reuse_today else None
    if static is None:
        static = detect.run_detectors({source: lambda source=source, urls=urls: static_detector(source, urls, snapshots)
                                      for source, urls in STATIC.items()})
        static.update(detect.run_detectors({"aiecs": aiecs_detector}))
        write(static_file, static)
    for item in static.values():
        item["scope"] = "课程、论文、会议、访谈入口内容快照；候选需核对实际变化"
    static["aiecs"]["scope"] = "AI Engineer Code Summit 官方完整演讲及逐字稿目录"
    report.update(static)
    write(snapshots_path, snapshots)
    if not args.skip_zhihu:
        try:
            report["zhihu"] = zhihu_check(directory)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            report["zhihu"] = dict(status="fetch_failed", observed_count=None, candidates=[], checked_at=stamp(),
                                   detail=type(error).__name__, scope="既有 AI 主题关键词搜索")
    else:
        report["zhihu"] = read(directory / "zhihu.json", dict(status="fetch_failed", observed_count=None,
                                   candidates=[], checked_at=stamp(), detail="另行检测尚未完成", scope="既有 AI 主题关键词搜索"))
    public_paused = (ROOT / "out" / "wechat-originals" / "public-access-stop.json").is_file()
    for source, account in wx.ACCOUNTS.items():
        try:
            report[source] = local_wechat_status(source, account, public_paused)
        except (OSError, ValueError, KeyError) as error:
            report[source] = dict(status="structure_error", observed_count=None, candidates=[], checked_at=stamp(),
                                  detail=str(error)[:180])
    write(directory / "report.json", report)
    markdown_report(directory, report)
    print(json.dumps(dict(sources=len(report), states=Counter(item["status"] for item in report.values())),
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
