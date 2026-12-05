#!/usr/bin/env python3
"""更新科学空间的专题索引，再运行统一目录生成器。"""
import json
from collections import defaultdict
from pathlib import Path

from build_master_index import main as build_indexes

BASE = Path(__file__).resolve().parent
OUT = BASE / "sujianlin-articles"

report = json.loads((BASE / "sujianlin-src" / "convert_report.json").read_text(encoding="utf-8"))
rows = sorted(report["rows"], key=lambda r: (r.get("date") or "", r["id"]))

by_cat = defaultdict(list)
for r in rows:
    by_cat[r.get("category") or "未分类"].append(r)

index_lines = ["# 科学空间全站文章索引（按分类分组，组内按时间排序）", ""]
cur_cat = None
for r in rows:
    cat = r.get("category") or "未分类"
    if cat != cur_cat:
        cur_cat = cat
        index_lines += ["", f"## {cat}（{len(by_cat[cat])} 篇）", "", "| 日期 | 标题 | 标签 |", "|---|---|---|"]
    tags = " ".join(f"`{t}`" for t in (r.get("tags") or []))
    title = (r.get("title") or "").replace("|", "｜")
    index_lines.append(
        f'| {r.get("date","")} | [{title}](https://kexue.fm/archives/{r["id"]}) | {tags} |'
    )
OUT.joinpath("INDEX.md").write_text("\n".join(index_lines) + "\n", encoding="utf-8")
print(f"README.md + INDEX.md written, {len(rows)} rows, {len(by_cat)} categories")

if __name__ == "__main__":
    raise SystemExit(build_indexes())
