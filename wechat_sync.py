#!/usr/bin/env python3
"""Coordinate the WeRead history scan and local original downloads.

A single process owns the sync lock. The authenticated scanner keeps a durable
cursor, and the downloader periodically picks up newly resolved public links.
"""
import argparse
import fcntl
import json
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
HISTORY = OUT / "wechat-history"


def process_alive(pid, command):
    if not pid:
        return False
    result = subprocess.run(["ps", "-p", str(pid), "-o", "state=,command="], capture_output=True, text=True)
    return result.returncode == 0 and bool(result.stdout.strip()) and not result.stdout.strip().startswith("Z") and command in result.stdout


def run_python(script, *args):
    return subprocess.run([sys.executable, "-u", str(ROOT / script), *args], cwd=ROOT).returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backfill", action="store_true", help="继续遍历所有可读历史页")
    parser.add_argument("--wait-public", type=int, help="等待已启动的公开合集下载进程")
    parser.add_argument("--wait-history", type=int, help="等待已启动的微信读书扫描进程")
    args = parser.parse_args()

    OUT.mkdir(exist_ok=True)
    with (OUT / "wechat-sync.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("已有公众号同步任务运行", flush=True)
            return 0

        while process_alive(args.wait_history, "wechat_history.mjs"):
            time.sleep(15)
        # Do not automatically restart an authenticated scan stopped for a
        # service restriction or identity mismatch; the local error is auditable.
        previous = HISTORY / "last-error.json"
        history = None
        if previous.exists() and not json.loads(previous.read_text()).get("retryable", False):
            print(f"历史扫描有待核对错误，见 {previous}", flush=True)
        else:
            command = ["node", str(ROOT / "wechat_history.mjs"), "--refresh"]
            if not args.backfill:
                command += ["--one-page"]
            history = subprocess.Popen(command, cwd=ROOT)

        while process_alive(args.wait_public, "wechat_archive.py"):
            run_python("build_wechat_indexes.py")
            time.sleep(60)

        # Public albums are independent of the authenticated index. While the
        # long history scan continues, regularly consume the resolved public URLs.
        public_result = run_python("wechat_archive.py")
        run_python("build_wechat_indexes.py")
        while history is not None and history.poll() is None:
            marker = OUT / "wechat-originals" / "public-access-stop.json"
            # Once a temporary public-access stop expires, resume album backlog
            # as well as native-history links, before continuing incremental work.
            retry_full = marker.is_file() and datetime.now(timezone.utc) >= datetime.fromisoformat(
                json.loads(marker.read_text())["retry_after"])
            public_result = max(public_result, run_python("wechat_archive.py", *([] if retry_full else ["--history-only"])))
            run_python("build_wechat_indexes.py")
            try:
                history.wait(timeout=300)
            except subprocess.TimeoutExpired:
                continue
        if history is not None:
            public_result = max(public_result, run_python("wechat_archive.py", "--history-only"))
            run_python("build_wechat_indexes.py")
        history_result = history.returncode if history is not None else 1
        if (OUT / "wechat-originals" / "public-access-stop.json").exists():
            print("公开正文下载处于访问验证后的暂停期；待下载条目已保留", flush=True)
            return 2
        return max(public_result, history_result or 0)


if __name__ == "__main__":
    raise SystemExit(main())
