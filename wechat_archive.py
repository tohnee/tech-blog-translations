#!/usr/bin/env python3
"""Download publicly reachable WeChat article bodies into the local ignored out/ directory.

The Git-tracked index records public metadata only. Each source is checkpointed so
a paused or interrupted run can resume without re-downloading archived articles.
"""
import argparse
import fcntl
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from html import unescape
import json
from pathlib import Path
from collections import deque
import re
import threading
import time
from urllib.parse import parse_qs, urlsplit
from urllib.request import ProxyHandler, Request, build_opener

from bs4 import BeautifulSoup
from markdownify import markdownify

import wechat_discovery as wx

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "out" / "wechat-originals"
HISTORY = ROOT / "out" / "wechat-history"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
request_lock = threading.Lock()
last_request = 0.0
output_lock = threading.Lock()
public_stop = threading.Event()
pause_lock = threading.Lock()
access_marker = ARCHIVE / "public-access-stop.json"


def restricted(error):
    return "微信要求验证" in str(error) or "HTTP Error 429" in str(error)


def pause_public(error):
    with pause_lock:
        if public_stop.is_set():
            return
        public_stop.set()
        # Preserve the actual restriction and wait for the next daily retry.
        now = datetime.now(timezone.utc)
        atomic_write(access_marker, json.dumps({
            "stopped_at": now.isoformat(timespec="seconds"),
            "retry_after": (now + timedelta(hours=12)).isoformat(timespec="seconds"),
            "reason": str(error)[:200]
        }, ensure_ascii=False, indent=2) + "\n")


def fetch(url):
    global last_request
    with request_lock:
        if public_stop.is_set():
            raise OSError("微信公开访问已暂停")
        time.sleep(max(0, 2.5 - (time.monotonic() - last_request)))
        last_request = time.monotonic()
    # Direct, public requests are sufficient for open article pages and albums.
    opener = build_opener(ProxyHandler({}))
    with opener.open(Request(url, headers={"User-Agent": UA}), timeout=25) as response:
        return response.read().decode("utf-8", "replace")


def atomic_write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


def print_status(*args):
    with output_lock:
        print(*args, flush=True)


def clean_share(url, account):
    try:
        return wx.article_url(url, account)
    except ValueError:
        return None


def decode_js_string(value):
    """Decode literal escape sequences without evaluating page scripts."""
    def decode(match):
        token = match.group(1)
        if token.startswith(("x", "u")) and len(token) in (3, 5):
            return chr(int(token[1:], 16))
        return {"n": "\n", "r": "\r", "t": "\t"}.get(token, token)
    return unescape(re.sub(r"\\(x[0-9a-fA-F]{2}|u[0-9a-fA-F]{4}|.)", decode, value))


def picture_post(body):
    marker = "window.cgiDataNew = {"
    if marker not in body:
        return "", 0
    data = body.split(marker, 1)[1].split("window.", 1)[0]
    text = re.search(r"content_noencode:\s*'((?:\\.|[^'\\])*)'", data)
    if not text:
        return "", 0
    content = decode_js_string(text[1])
    pictures = ""
    match = re.search(r"picture_page_info_list:\s*\[", data)
    if match:
        # Walk the literal array without executing JavaScript. Nested lists and
        # quoted brackets may occur inside each image record.
        start = match.end()
        depth, quote, escaped = 1, "", False
        for end in range(start, len(data)):
            char = data[end]
            if quote:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == quote:
                    quote = ""
            elif char in ("'", '"'):
                quote = char
            elif char == "[":
                depth += 1
            elif char == "]":
                depth -= 1
                if depth == 0:
                    pictures = data[start:end]
                    break
    urls = list(dict.fromkeys(decode_js_string(value) for value in
                re.findall(r"cdn_url:\s*'((?:\\.|[^'\\])*)'", pictures)))
    urls = [url for url in urls if urlsplit(url).hostname in {"mmbiz.qpic.cn", "mmecoa.qpic.cn"}]
    return content + "\n\n" + "\n".join(f"![]({url})" for url in urls), len(urls)


def public_body(account, body, url):
    item = wx.read_article(account, url, lambda _: body)
    document = BeautifulSoup(body, "html.parser")
    content = document.select_one("#js_content")
    if content is None:
        text, images = picture_post(body)
        if not text.strip():
            raise ValueError("原文正文容器缺失")
        item.update(images=images, related=[], albums={}, downloaded_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
        return item, text
    # Only links from this account, and short links which still need verification,
    # are considered for additional discovery.
    related = []
    for anchor in content.select("a[href]"):
        href = anchor.get("href", "")
        if candidate := clean_share(href, account):
            related.append(candidate[0])
            anchor["href"] = candidate[0]
        elif urlsplit(href).hostname == "mp.weixin.qq.com":
            # Never keep arbitrary session or sharing parameters in archived text.
            link = urlsplit(href)
            params = parse_qs(link.query)
            if link.path == "/s" and len(params.get("__biz", [])) == 1:
                candidate = clean_share(href, replace(account, biz=params["__biz"][0]))
                if candidate:
                    anchor["href"] = candidate[0]
                else:
                    del anchor["href"]
            else:
                del anchor["href"]
        elif urlsplit(href).scheme not in ("https", "http"):
            del anchor["href"]
    for tag in content.select("script, style, iframe, object, form"):
        tag.decompose()
    image_count = 0
    for image in content.select("img"):
        src = image.get("data-src") or image.get("src", "")
        if urlsplit(src).scheme in ("https", "http"):
            image["src"] = src
            image_count += 1
        else:
            image.decompose()
    text = markdownify(str(content), heading_style="ATX").strip()
    if not content.get_text(strip=True) and not image_count:
        raise ValueError("正文为空或特殊图文需人工下载")
    item["images"] = image_count
    item["downloaded_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    albums = {}
    for tag in re.findall(r"title: '([^']+)',\s*size: '(\d+)'[^\n]*\s*link: '.*?album_id=(\d+)", body):
        albums[tag[2]] = unescape(tag[0])
    item["related"] = list(dict.fromkeys(related))
    item["albums"] = albums
    return item, text


def load_state(directory):
    path = directory / "catalog.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"articles": {}, "albums": {}, "failures": {}, "aliases": {}, "leads": []}


def save_state(directory, state):
    atomic_write(directory / "catalog.json", json.dumps(state, ensure_ascii=False, indent=2) + "\n")


def document_path(directory, key):
    return directory / (key.replace(":", "-") + ".md")


def archive_source(source, account, extra_urls=(), limit=None, history_only=False):
    directory = ARCHIVE / source
    state = load_state(directory)
    if not account.biz or not account.username:
        state["failures"]["identity"] = "账号身份未核实，原始分享链接无法访问"
        save_state(directory, state)
        print_status(source, state["failures"]["identity"])
        return state

    articles = state["articles"]
    failures = state["failures"]
    failures.pop("identity", None)
    aliases = state["aliases"]
    albums = dict((album_id, title) for title, album_id in account.albums)
    albums.update({key: value["title"] for key, value in state["albums"].items()})
    urls = deque(dict.fromkeys([*account.seeds, *extra_urls]) if not history_only else [])
    resolved_path = HISTORY / source / "resolved.json"
    if resolved_path.is_file():
        for item in json.loads(resolved_path.read_text(encoding="utf-8")).values():
            candidate = clean_share(item["url"], account)
            if not candidate or not candidate[1] or item["articleKey"] != f"{account.biz}:{candidate[1]}":
                raise ValueError(f"{source} 微信读书链接身份异常")
            url, key = candidate
            record = articles.setdefault(key, {
                "id": key, "url": url, "title": item["title"], "date": item["date"],
            })
            record["payType"] = item.get("payType", 0)
            urls.append(url)
    # Existing public links and previously discovered related URLs are also
    # checksummed against the stored account and message identity.
    if not history_only:
        for item in list(articles.values()):
            urls.append(item["url"])
            urls.extend(item.get("related", []))
            albums.update(item.get("albums", {}))
    else:
        albums = {}

    checked_albums = set()
    checked_urls = set(state.setdefault("other_accounts", []))
    attempts = 0
    fresh = 0
    while not public_stop.is_set():
        pending_albums = [(key, title) for key, title in albums.items() if key not in checked_albums]
        for album_id, title in pending_albums:
            if public_stop.is_set():
                break
            checked_albums.add(album_id)
            try:
                observed = wx.read_album(account, title, album_id, fetch)
            except (OSError, ValueError, RuntimeError) as error:
                failures["album:" + album_id] = str(error)[:200]
                print_status(source, "合集异常", title, str(error)[:100])
                if restricted(error):
                    pause_public(error)
                    break
                continue
            failures.pop("album:" + album_id, None)
            state["albums"][album_id] = {"title": title, "count": len(observed), "members": sorted(observed),
                                                "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
            for key, item in observed.items():
                articles.setdefault(key, item)
                urls.append(item["url"])
            save_state(directory, state)
            print_status(source, "合集", title, len(observed), "已知", len(articles))
        if public_stop.is_set() or (limit is not None and attempts >= limit):
            break
        if not urls:
            if not pending_albums:
                break
            continue
        url = urls.popleft()
        candidate = clean_share(url, account)
        if not candidate:
            continue
        url, key = candidate
        key = key or aliases.get(url)
        if url in checked_urls:
            continue
        checked_urls.add(url)
        if key and key in articles and document_path(directory, key).is_file():
            continue
        attempts += 1
        try:
            body = fetch(url)
            item, text = public_body(account, body, url)
        except (OSError, ValueError, RuntimeError) as error:
            if isinstance(error, ValueError) and key is None and "原文账号与" in str(error):
                state["other_accounts"].append(url)
                failures.pop(url, None)
                continue
            failures[url] = str(error)[:200]
            # A verified album item remains available in the catalog as metadata.
            if key and key in articles:
                articles[key]["body_error"] = str(error)[:200]
        else:
            key = item["id"]
            aliases[url] = key
            old = articles.get(key, {})
            item.update({k: v for k, v in old.items() if k in {"album", "payType"}})
            articles[key] = item
            atomic_write(document_path(directory, key),
                         f"# {item['title']}\n\n{account.name} · {item['date']}\n\n原文：{item['url']}\n\n{text}\n")
            failures.pop(url, None)
            if "body_error" in item:
                del item["body_error"]
            if not history_only:
                urls.extend(item["related"])
                albums.update(item["albums"])
            fresh += 1
        save_state(directory, state)
        if url in failures and restricted(failures[url]):
            pause_public(failures[url])
            print_status(source, "微信访问受限，本轮公开请求停止")
            break
        if attempts % 10 == 0:
            print_status(source, "已下载", sum(document_path(directory, k).is_file() for k in articles),
                         "已知", len(articles), "本轮请求", attempts)
    save_state(directory, state)
    print_status(source, "完成", "新增", fresh, "已知", len(articles),
                 "失败记录", len(failures), "合集", len(state["albums"]))
    return state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="append", choices=wx.ACCOUNTS)
    parser.add_argument("--url", action="append", default=[], help="补充的公开微信原文链接")
    parser.add_argument("--limit", type=int, help="每个来源本轮最多请求的文章数")
    parser.add_argument("--history-only", action="store_true", help="仅下载已解析的微信读书原文链接")
    parser.add_argument("--workers", type=int, choices=(1, 2, 3), default=2)
    args = parser.parse_args()
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    with (ARCHIVE / ".public-download.lock").open("a") as public_lock:
        try:
            fcntl.flock(public_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print_status("已有公开正文下载进程，本轮检查稍后继续")
            return 2
        if access_marker.exists():
            pause = json.loads(access_marker.read_text(encoding="utf-8"))
            if datetime.now(timezone.utc) < datetime.fromisoformat(pause["retry_after"]):
                print_status("微信公开访问暂缓", pause["reason"], "计划恢复检查时间", pause["retry_after"])
                return 2
            access_marker.unlink()
        sources = args.source or [key for key, account in wx.ACCOUNTS.items() if account.seeds]
        if args.url and len(sources) != 1:
            parser.error("--url 需要指定单个 --source")
        if args.limit is not None and args.limit <= 0:
            parser.error("--limit 必须为正数")
        def run(source):
            if public_stop.is_set():
                return
            directory = ARCHIVE / source
            directory.mkdir(parents=True, exist_ok=True)
            with (directory / ".archive.lock").open("a") as lock:
                try:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    print_status(source, "已在采集中")
                    return
                archive_source(source, wx.ACCOUNTS[source], args.url, args.limit, args.history_only)

        with ThreadPoolExecutor(args.workers) as executor:
            list(executor.map(run, sources))


if __name__ == "__main__":
    raise SystemExit(main())
