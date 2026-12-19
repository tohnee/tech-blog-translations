#!/usr/bin/env python3
"""Publish the 25-account archive only after its completion audit passes."""
import fcntl
from datetime import datetime, timezone, timedelta
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import wechat_audit as audit

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
LOG = OUT / "wechat-logs"
RECEIPT = LOG / "publish-receipt.json"
REPO = "tohnee/tech-blog-translations"
SSH_REWRITE = "url.ssh://git@ssh.github.com:443/.insteadOf=https://github.com/"


def command(*args, env=None, capture=False, timeout=None):
    result = subprocess.run(args, cwd=ROOT, env=env, check=True, text=True,
                            capture_output=capture, timeout=timeout)
    return result.stdout if capture else result


def git(*args):
    return command("git", *args, capture=True).strip()


def write_receipt(value):
    audit.write(RECEIPT, json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def github_runs(sha):
    args = ["gh", "run", "list", "--repo", REPO, "--commit", sha, "--event", "push",
            "--workflow", "indexes.yml", "--json", "databaseId,name,status,conclusion,url"]
    env = os.environ.copy()
    env["GH_PROMPT_DISABLED"] = "1"
    env.pop("GH_DEBUG", None)
    result = subprocess.run(args, cwd=ROOT, env=env, capture_output=True, text=True, timeout=45)
    if result.returncode:
        # Reuse the established public GitHub proxy, without printing auth diagnostics.
        for key in ("HTTPS_PROXY", "HTTP_PROXY", "ALL_PROXY", "https_proxy", "http_proxy", "all_proxy"):
            env[key] = "http://127.0.0.1:7890"
        result = subprocess.run(args, cwd=ROOT, env=env, capture_output=True, text=True, timeout=45)
    if result.returncode:
        raise RuntimeError("GitHub Actions CLI 查询失败")
    return json.loads(result.stdout)


def wait_ci(receipt):
    for _ in range(60):
        try:
            runs = github_runs(receipt["sha"])
        except (RuntimeError, OSError, subprocess.SubprocessError, ValueError):
            runs = []
        if runs and all(run["status"] == "completed" for run in runs):
            receipt["actions"] = runs
            receipt["status"] = "success" if all(run["conclusion"] == "success" for run in runs) else "ci_failed"
            write_receipt(receipt)
            print(json.dumps(receipt, ensure_ascii=False), flush=True)
            return 0 if receipt["status"] == "success" else 1
        time.sleep(15)
    print("远端已同步，Actions 仍待确认；下次检查继续跟踪同一提交", flush=True)
    return 2


def retry_album_backlog(result):
    # The running history process may have been started before the album
    # evidence audit existed. Once the public-access pause expires, a slow
    # public pass fills remaining album members while authenticated history
    # continues independently. The archive process has its own cross-run lock.
    marker = result.get("public_access_pause") or {}
    now = datetime.now(timezone.utc)
    if marker and now < datetime.fromisoformat(marker["retry_after"]):
        return
    if not any(row["albums_missing"] for row in result["sources"]):
        return
    checkpoint = LOG / "album-backlog-pass.json"
    previous = audit.read(checkpoint, {})
    if previous and now - datetime.fromisoformat(previous["at"]) < timedelta(hours=12):
        return
    result_code = subprocess.run([sys.executable, "-u", str(ROOT / "wechat_archive.py")], cwd=ROOT).returncode
    if result_code == 0:
        audit.write(checkpoint, json.dumps({"at": now.isoformat(timespec="seconds")}) + "\n")
    command(sys.executable, "-B", "build_wechat_indexes.py")


def main():
    receipt = audit.read(RECEIPT, {})
    if receipt.get("status") == "success":
        print(json.dumps(receipt, ensure_ascii=False))
        return 0
    if receipt.get("status") == "ci_failed":
        print("上一次发布的 GitHub Actions 未通过，需要核对失败日志")
        return 1
    if receipt.get("status") == "pushed":
        return wait_ci(receipt)

    OUT.mkdir(exist_ok=True)
    public_dir = OUT / "wechat-originals"
    public_dir.mkdir(exist_ok=True)
    with (OUT / "wechat-sync.lock").open("a") as lock, (public_dir / ".public-download.lock").open("a") as public_lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            # Keep a fresh audit while the legitimate backfill continues.
            result = audit.audit()
            retry_album_backlog(result)
            print("历史或正文采集正在运行，发布保持等待")
            return 2

        try:
            fcntl.flock(public_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("公开原文下载正在运行，发布保持等待")
            return 2
        command(sys.executable, "-B", "build_wechat_indexes.py")
        result = audit.audit()
        if not result["ready"]:
            print("尚未达到完整性验收条件，发布保持等待")
            return 2
        if git("branch", "--show-current") != "main":
            raise RuntimeError("当前分支不是 main")
        if git("remote", "get-url", "origin") != f"https://github.com/{REPO}.git":
            raise RuntimeError("origin 仓库与已授权发布目标不符")
        if git("diff", "--cached", "--name-only"):
            raise RuntimeError("暂存区已有文件，需核对后再发布")

        audit.publishable_report(result)
        command(sys.executable, "-B", "build_wechat_indexes.py")
        command(sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-q")
        command(sys.executable, "-B", "build_master_index.py", "--check")

        allowed = {"article-indexes/wechat-collection.md", "article-indexes/wechat-completion-audit.md", "wechat_sources.json"}
        allowed |= {f"article-indexes/{key}.md" for key in audit.read(ROOT / "wechat_sources.json", {})}
        changed = set(git("diff", "--name-only").splitlines()) | set(git("ls-files", "--others", "--exclude-standard").splitlines())
        planned = sorted(allowed & changed)
        # Unrelated working-tree changes are preserved. Existing reviewed local
        # commits are included in the fast-forward push.
        if planned:
            manifest = LOG / "completed-release-manifest.json"
            audit.write(manifest, json.dumps(planned, ensure_ascii=False, indent=2) + "\n")
            command(sys.executable, "-B", "stage_release.py", str(manifest), "--check-indexes")
            command("git", "diff", "--cached", "--check")
            command("git", "commit", "-m", "完成25个微信公众号历史归档并通过逐源验收")
        sha = git("rev-parse", "HEAD")
        environment = os.environ.copy()
        environment["GIT_SSH_COMMAND"] = "ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=10"
        command("git", "-c", SSH_REWRITE, "push", "--porcelain", "origin", sha + ":refs/heads/main", env=environment)
        remote = command("git", "-c", SSH_REWRITE, "ls-remote", "--exit-code", "origin", "refs/heads/main",
                         env=environment, capture=True).split()
        if not remote or remote[0] != sha:
            raise RuntimeError("远端 main 与本地验收提交不一致")
        receipt = {"status": "pushed", "sha": sha, "audit": result["totals"], "remote_verified": True}
        write_receipt(receipt)
    return wait_ci(receipt)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as error:
        print(f"发布待核对：{type(error).__name__}", file=sys.stderr)
        raise SystemExit(1)
