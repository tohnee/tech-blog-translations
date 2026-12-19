#!/usr/bin/env python3
"""Rebuild public WeChat link indexes from the local archive checkpoints."""
import argparse
import fcntl
from datetime import date, datetime
import json
from pathlib import Path
import re
from collections import Counter

import wechat_discovery as wx

ROOT = Path(__file__).resolve().parent
LOCAL = ROOT / "out" / "wechat-originals"
HISTORY = ROOT / "out" / "wechat-history"
INVENTORY = ROOT / "out" / "wechat-inventory"
CONFIG = ROOT / "wechat_sources.json"
INDEXES = ROOT / "article-indexes"


def read(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default


def atomic_write(path, text):
    if path.is_file() and path.read_text(encoding="utf-8") == text:
        return
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


def title_text(title):
    return " ".join(title.split()).replace("&", "&amp;").replace("[", "&#91;").replace("]", "&#93;").replace("<", "&lt;").replace(">", "&gt;")


def records(source, account, local, inventory, resolved):
    articles = dict(inventory.get("articles", {}))
    articles.update(local.get("articles", {}))
    for item in resolved.values():
        url, key = wx.article_url(item["url"], account)
        if key is None or item["articleKey"] != f"{account.biz}:{key}":
            raise ValueError(f"{source} 微信读书原文身份异常")
        existing = articles.setdefault(key, {"id": key, "title": item["title"], "date": item["date"], "url": url})
        existing["payType"] = item.get("payType", 0)
    return articles


def build():
    config = read(CONFIG, {})
    dashboard = [
        "# 微信公众号历史采集与持续追踪", "",
        "[返回总目录](../README.md)", "",
        "这 25 个账号由分享链接核实身份。公开原文内容存入本机忽略目录 `out/wechat-originals/`，"
        "仓库中保留文章标题、日期、公共链接和下载状态。"
        "微信读书会话与正文、原始图片地址、本地日志均不随 Git 发布。",
        "",
        "历史目录、公有合集和人工分享链接覆盖范围可能不同。微信读书分页耗尽也仅表示当前可读取目录已遍历。"
        "公开可见正文包括图文内容，明确付费的文章只保存可公开读取部分；图片保留原始引用。",
        "",
        "| 公众号 | 公开链接 | 已保存公开内容 | 待下载 | 微信读书已见索引 | 历史原文已解析 | 历史目录状态 |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    pause = read(LOCAL / "public-access-stop.json", {})
    if pause:
        retry = datetime.fromisoformat(pause["retry_after"]).astimezone(wx.SHANGHAI)
        dashboard[8:8] = [
            f"公开正文访问暂缓。微信页面要求访问验证。计划恢复检查时间（北京时间）{retry:%Y-%m-%d %H:%M}，"
            "已授权的微信读书历史目录仍可独立采集。",
            "",
        ]
    if (INDEXES / "wechat-completion-audit.md").is_file():
        dashboard[4:4] = ["[25 个公众号历史归档验收记录](wechat-completion-audit.md)", ""]
    totals = Counter()
    for source, entry in config.items():
        account = wx.ACCOUNTS[source]
        local = read(LOCAL / source / "catalog.json", {})
        inventory = read(INVENTORY / f"{source}.json", {})
        resolved = read(HISTORY / source / "resolved.json", {})
        state = read(HISTORY / source / "历史目录.json", {})
        if state and state["feed"]["biz"] != account.biz:
            raise ValueError(f"{source} 历史目录身份不符")
        identity = account.biz and account.username
        articles = records(source, account, local, inventory, resolved) if identity else {}
        albums = dict(inventory.get("albums", {}))
        albums.update(local.get("albums", {}))
        for album_id, info in albums.items():
            pair = [info["title"], album_id]
            if pair not in entry["albums"]:
                entry["albums"].append(pair)
        archived = 0
        seen_urls = set()
        lines = [
            f"# {account.name} 公众号文章", "",
            "[返回公众号目录](wechat-collection.md) · [返回总目录](../README.md)", "",
            "原文链接为公开访问地址。下载状态反映本机的公开可见内容归档，图片使用原始地址。",
            "",
        ]
        if entry["albums"]:
            lines += ["## 已发现的公开合集", ""]
            for name, album_id in entry["albums"]:
                lines.append(f"[{title_text(name)}](https://mp.weixin.qq.com/mp/appmsgalbum?action=getalbum&__biz={account.biz}&album_id={album_id})")
            lines += [""]
        for url in entry["seeds"]:
            if identity:
                url, _ = wx.article_url(url, account)
            lines.append(f"[用户提供或补充的分享入口](<{url}>)")
        lines += ["", "## 已核实公开原文链接", ""]
        for key, item in sorted(articles.items(), key=lambda pair: (pair[1]["date"], pair[0]), reverse=True):
            if re.fullmatch(r"[1-9]\d*:[1-9]\d*", key) is None:
                raise ValueError(f"{source} 无效文章标识")
            day = date.fromisoformat(item["date"]).isoformat()
            title = title_text(item["title"])
            url, link_key = wx.article_url(item["url"], account)
            if (link_key and link_key != key) or url in seen_urls:
                raise ValueError(f"{source} 文章身份重复或链接异常 {key}")
            seen_urls.add(url)
            body = LOCAL / source / (key.replace(":", "-") + ".md")
            if body.is_file() and body.stat().st_size > 0:
                note = "本机已保存公开可见内容" + ("（付费文章的公开预览）" if item.get("payType") else "")
                archived += 1
            else:
                note = "仅合集元数据或已核实原文链接，正文待下载"
            lines.append(f"- {day} [{title}](<{url}>) <!-- {key} --> · {note}。")
        if not articles:
            lines.append("尚无可核验的公开文章记录。")
        lines.append("")
        history_count = len(state.get("articles", []))
        history_status = ("已遍历当前可读索引" if state.get("sourceExhausted") else
                          "待核对异常" if state.get("stopReason") else
                          "分页中" if history_count else "待扫描")
        lines += ["## 采集进度", "",
                  f"公开链接 {len(articles)} 条，已保存公开内容 {archived} 条，待下载 {len(articles)-archived} 条。"
                  f" 微信读书已见索引 {history_count} 条，已解析正式原文链接 {len(resolved)} 条。"
                  f" 历史目录状态为{history_status}。", ""]
        text = "\n".join(lines)
        wx.read_index(account, text, allow_empty=True)
        atomic_write(INDEXES / f"{source}.md", text)
        dashboard.append(f"| [{account.name}]({source}.md) | {len(articles)} | {archived} | {len(articles)-archived} | {history_count} | {len(resolved)} | {history_status} |")
        totals.update(links=len(articles), archived=archived, history=history_count, resolved=len(resolved))
    dashboard += [f"| **合计** | **{totals['links']}** | **{totals['archived']}** | **{totals['links']-totals['archived']}** | **{totals['history']}** | **{totals['resolved']}** | |",
                  "", "历史索引数可能含同一原文的多个引用，并且与公开链接数存在交集。", ""]
    atomic_write(INDEXES / "wechat-collection.md", "\n".join(dashboard))
    atomic_write(CONFIG, json.dumps(config, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(dict(totals), ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    lock_path = ROOT / "out" / "wechat-index-build.lock"
    lock_path.parent.mkdir(exist_ok=True)
    with lock_path.open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        build()
