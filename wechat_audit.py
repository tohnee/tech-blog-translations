#!/usr/bin/env python3
"""Reconcile the 25 account inventories, downloaded originals and public indexes."""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import argparse
import json
import re

import build_wechat_indexes as indexes
import wechat_discovery as wx
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
REPORT = OUT / "wechat-logs" / "completion-audit.json"
PUBLIC = ROOT / "article-indexes" / "wechat-completion-audit.md"


def read(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(text, encoding="utf-8")
    temp.replace(path)


def body_valid(path, source, account, key, item, aliases):
    if not path.is_file():
        return False
    try:
        title, author, origin, body = path.read_text(encoding="utf-8").split("\n\n", 3)
        if not title.startswith("# ") or not author.startswith(account.name + " · ") or not origin.startswith("原文：") or not body.strip():
            return False
        url, link_id = wx.article_url(origin.removeprefix("原文：").strip(), account)
        return (link_id or aliases.get(url)) == key
    except (OSError, ValueError):
        return False


def check_history(source, account, state, resolved):
    if not state:
        return set(), ["历史目录尚未启动"]
    problems = []
    if state.get("feed", {}).get("biz") != account.biz or state.get("feed", {}).get("account") != account.name:
        problems.append("历史目录账号身份不一致")
    reviews = [row["reviewId"] for row in state.get("articles", [])]
    ids = set(reviews)
    if len(reviews) != len(ids):
        problems.append("微信读书记录 ID 重复")
    offset = 0
    pages = state.get("pages", [])
    page_ids = set()
    for number, page in enumerate(pages, 1):
        file = OUT / "wechat-history" / source / "history-pages" / f"page-{number:04d}.json"
        evidence = read(file, {})
        rows = evidence.get("data", {}).get("data", [])
        if not evidence or page["offset"] != offset or evidence.get("offset") != offset or page["returned"] != len(rows):
            problems.append(f"第 {number} 页分页证据不完整")
            break
        page_ids.update(row["reviewId"] for row in rows if row.get("reviewId"))
        offset += page["returned"]
    if offset != state.get("nextOffset", 0) or not page_ids <= ids:
        problems.append("分页游标或记录归并不一致")
    if state.get("stopReason"):
        problems.append("历史目录异常：" + state["stopReason"])
    if not state.get("sourceExhausted") or not len(pages) >= 2 or any(page["returned"] for page in pages[-2:]):
        problems.append("历史目录尚未连续两次返回空页")
    if set(resolved) - ids:
        problems.append("已解析记录不属于历史目录")
    if ids - set(resolved):
        problems.append(f"{len(ids - set(resolved))} 条历史记录尚未解析正式原文链接")
    return ids, problems


def audit_source(source, account, config):
    local = read(OUT / "wechat-originals" / source / "catalog.json", {})
    inventory = read(OUT / "wechat-inventory" / f"{source}.json", {})
    history = read(OUT / "wechat-history" / source / "历史目录.json", {})
    resolved = read(OUT / "wechat-history" / source / "resolved.json", {})
    historic_ids, problems = check_history(source, account, history, resolved)
    articles = indexes.records(source, account, local, inventory, resolved)
    albums = local.get("albums", {})
    album_missing = []
    album_ids = set()
    for name, album in config["albums"]:
        record = albums.get(album, {})
        members = record.get("members")
        if not isinstance(members, list) or len(set(members)) != record.get("count") or len(members) != len(set(members)):
            album_missing.append(name)
            continue
        album_ids.update(members)
        if set(members) - articles.keys():
            problems.append(f"合集 {name} 中存在未归入总清单条目")
    if album_missing:
        problems.append(f"{len(album_missing)} 个合集尚缺逐篇成员核验证据")
    known = set(articles)
    local_dir = OUT / "wechat-originals" / source
    saved = set()
    gaps = []
    for key, item in articles.items():
        url, article_id = wx.article_url(item["url"], account)
        if re.fullmatch(r"[1-9]\d*:[1-9]\d*", key) is None or (article_id and article_id != key):
            problems.append(f"原文身份异常 {key}")
        path = local_dir / (key.replace(":", "-") + ".md")
        if body_valid(path, source, account, key, item, local.get("aliases", {})):
            saved.add(key)
        else:
            error = item.get("body_error") or local.get("failures", {}).get(url)
            reason = error or ("文件存在但正文或身份校验失败" if path.exists() else "尚未下载")
            gaps.append(dict(id=key, title=item["title"], url=url, reason=reason))
    actual = {p.stem.replace("-", ":") for p in local_dir.glob("*.md")}
    orphan = actual - known
    if orphan:
        problems.append(f"{len(orphan)} 个本机原文文件未关联到总清单")
    if gaps:
        problems.append(f"{len(gaps)} 篇文章尚未通过正文核验")
    path = ROOT / "article-indexes" / f"{source}.md"
    try:
        index_text = path.read_text(encoding="utf-8")
        index_ids, _ = wx.read_index(account, index_text, allow_empty=True)
        rendered = {child.attrGet("href") for token in MarkdownIt().parse(index_text) for child in (token.children or [])
                    if child.type == "link_open"}
        expected_urls = {wx.article_url(item["url"], account)[0] for item in articles.values()}
        if not expected_urls <= rendered:
            problems.append(f"{len(expected_urls-rendered)} 条原文链接未正确渲染")
        if index_ids != known:
            problems.append(f"公开索引与清单差异 {len(index_ids ^ known)} 条")
    except (ValueError, OSError) as error:
        problems.append(f"公开索引异常：{error}")
    resolution_failures = history.get("resolutionFailures", {})
    unresolved = []
    for row in history.get("articles", []):
        if row["reviewId"] not in resolved:
            unresolved.append({**row, "resolution_failure": resolution_failures.get(row["reviewId"])})
    return dict(source=source, account=account.name, known=len(known), saved=len(saved), pending=len(gaps),
                history=len(historic_ids), resolved=len(resolved), exhausted=bool(history.get("sourceExhausted")),
                album_count=len(config["albums"]), album_members=len(album_ids), albums_missing=album_missing,
                paid_preview=sum(bool(articles[k].get("payType")) for k in saved),
                unresolved_history=unresolved,
                resolution_failure_reasons=dict(Counter(row["resolution_failure"]["reason"] for row in unresolved if row["resolution_failure"])),
                body_gaps=gaps, gap_reasons=dict(Counter(row["reason"] for row in gaps)),
                other_failed_links=local.get("failures", {}), orphan_files=sorted(orphan),
                problems=list(dict.fromkeys(problems)), ready=not problems)


def audit():
    config = read(ROOT / "wechat_sources.json", {})
    if len(config) != 25:
        raise ValueError(f"预期 25 个公众号，实际 {len(config)}")
    sources = [audit_source(key, wx.ACCOUNTS[key], row) for key, row in config.items()]
    pause = read(OUT / "wechat-originals" / "public-access-stop.json", {})
    totals = {key: sum(row[key] for row in sources) for key in ("known", "saved", "pending", "history", "resolved", "paid_preview")}
    result = dict(checked_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  ready=all(row["ready"] for row in sources) and not pause,
                  totals=totals, sources=sources, public_access_pause=pause)
    write(REPORT, json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    readable = [
        "# 25 个公众号全量采集核对进度", "",
        f"核对时间（UTC）{result['checked_at']}", "",
        "验收已通过。" if result["ready"] else "仍有待下载、未解析或未核验记录，GitHub 发布等待中。", "",
        "| 公众号 | 已知链接 | 本机正文通过 | 待下载 | 历史索引 | 已解析 | 完成状态 |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for row in sources:
        readable.append(f"| {row['account']} | {row['known']} | {row['saved']} | {row['pending']} | {row['history']} | {row['resolved']} | {'通过' if row['ready'] else '待核对'} |")
    readable += [f"| **合计** | **{totals['known']}** | **{totals['saved']}** | **{totals['pending']}** | **{totals['history']}** | **{totals['resolved']}** | |", "", "## 逐源缺口及原因", ""]
    if pause:
        readable.append("公开正文请求暂停，计划恢复检查时间 " + pause["retry_after"] + "。")
        readable.append("")
    for row in sources:
        readable += ["### " + row["account"], ""]
        readable.extend("- " + reason for reason in row["problems"])
        readable.extend(f"- 历史原文链接未核实 {count} 条，原因 {reason}" for reason, count in row["resolution_failure_reasons"].items())
        readable.extend(f"- 正文缺口 {count} 篇，原因 {reason}" for reason, count in row["gap_reasons"].items())
        if row["ready"]:
            readable.append("- 所有已知记录已通过核对。")
        readable.append("")
    write(REPORT.with_suffix(".md"), "\n".join(readable))
    print(json.dumps(dict(ready=result["ready"], totals=totals, ready_sources=sum(row["ready"] for row in sources),
                          exhausted_sources=sum(row["exhausted"] for row in sources)), ensure_ascii=False))
    return result


def publishable_report(result):
    if not result["ready"]:
        raise ValueError("仍有待处理历史或正文缺口")
    rows = [
        "# 25 个微信公众号历史归档验收", "",
        "[返回公众号目录](wechat-collection.md)", "",
        f"核对时间（UTC）{result['checked_at']}", "",
        "微信读书当前可访问的历史索引、已知官方合集及已核验公开分享链接均纳入比对。"
        "平台未收录或此前删除的内容无法通过现有目录证明覆盖。已明确付费的文章以公开预览计。",
        "", "| 公众号 | 已知原文 | 本机正文通过 | 历史记录 | 已解析 | 合集 | 公开付费预览 |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in result["sources"]:
        rows.append(f"| [{row['account']}]({row['source']}.md) | {row['known']} | {row['saved']} | {row['history']} | {row['resolved']} | {row['album_count']} | {row['paid_preview']} |")
    rows += ["", "逐源历史分页、合集成员、文章身份、下载文件与索引一致性检查全部通过。历史记录可包含重复原文引用。", ""]
    write(PUBLIC, "\n".join(rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-public", action="store_true")
    args = parser.parse_args()
    result = audit()
    if args.write_public:
        publishable_report(result)
    raise SystemExit(0 if result["ready"] else 2)
