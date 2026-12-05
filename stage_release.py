#!/usr/bin/env python3
"""仅暂存发布清单中列出的仓库文件。"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def validate_paths(paths):
    if not isinstance(paths, list) or not paths:
        raise ValueError("发布清单须为非空的 JSON 路径数组")
    for path in paths:
        if not isinstance(path, str) or "\0" in path or any(
            part.casefold() in {"", ".", "..", ".git"} for part in path.split("/")
        ):
            raise ValueError(f"无效的仓库相对路径: {path!r}")
    if len(paths) != len(set(paths)):
        raise ValueError("发布清单包含重复路径")
    return paths


def read_manifest(path):
    return validate_paths(json.loads(path.read_text(encoding="utf-8")))


def git(root, *args, input_data=None, env=None):
    result = subprocess.run(
        ["git", *args], cwd=root, input=input_data, stdout=subprocess.PIPE, env=env, check=True,
    )
    return result.stdout


def nul_paths(data):
    return {os.fsdecode(path) for path in data.split(b"\0") if path}


def staged_paths(root, *, env=None):
    return nul_paths(git(root, "diff", "--cached", "--name-only", "--no-renames", "-z", env=env))


def stage_manifest(root, paths, env):
    planned = set(paths)
    extras = staged_paths(root, env=env) - planned
    if extras:
        raise ValueError("暂存区含发布清单外的文件: " + ", ".join(map(repr, sorted(extras))))

    if git(root, "diff", "--name-only", "--diff-filter=U", "-z", env=env):
        raise ValueError("暂存前须处理 Git 合并冲突")

    status = git(root, "status", "--porcelain=v1", "--no-renames", "--untracked-files=all", "-z", env=env)
    changed = {os.fsdecode(line[3:]) for line in status.split(b"\0") if line}
    invalid = (planned - changed) | {path for path in planned if (root / path).is_dir()}
    if invalid:
        raise ValueError("清单路径须为有改动的单个文件（含删除）: " + ", ".join(map(repr, sorted(invalid))))

    input_data = b"".join(os.fsencode(path) + b"\0" for path in paths)
    git(root, "--literal-pathspecs", "add", "--pathspec-from-file=-", "--pathspec-file-nul",
        input_data=input_data, env=env)

    if staged_paths(root, env=env) != planned:
        raise ValueError("暂存结果与发布清单不一致")


def stage_paths(root, paths, *, check_indexes=False):
    validate_paths(paths)
    index_path = Path(os.fsdecode(git(root, "rev-parse", "--path-format=absolute", "--git-path", "index").removesuffix(b"\n")))
    lock_path = index_path.with_name(index_path.name + ".lock")
    # Hold Git's regular index lock until the checked draft can replace the real index.
    with lock_path.open("xb") as lock:
        installed = False
        try:
            with tempfile.TemporaryDirectory(prefix="archive-release-index-", dir=index_path.parent) as directory:
                draft = Path(directory) / "index"
                if index_path.exists():
                    shutil.copyfile(index_path, draft)
                    shutil.copymode(index_path, lock_path)
                env = dict(os.environ, GIT_INDEX_FILE=str(draft))
                stage_manifest(root, paths, env)
                if check_indexes:
                    check_staged_indexes(root, env=env)
                with draft.open("rb") as staged:
                    shutil.copyfileobj(staged, lock)
                lock.flush()
                os.fsync(lock.fileno())
                os.replace(lock_path, index_path)
                installed = True
        finally:
            if not installed:
                lock_path.unlink(missing_ok=True)


def check_staged_indexes(root, *, env=None):
    with tempfile.TemporaryDirectory(prefix="archive-release-") as directory:
        git(root, "checkout-index", "--all", f"--prefix={directory}{os.sep}", env=env)
        subprocess.run(
            [sys.executable, "build_master_index.py", "--check"], cwd=directory, check=True
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="UTF-8 JSON 文件，包含仓库相对路径数组")
    parser.add_argument("--check-indexes", action="store_true", help="校验本次暂存内容中的索引和链接")
    args = parser.parse_args()
    try:
        paths = read_manifest(args.manifest)
        stage_paths(ROOT, paths, check_indexes=args.check_indexes)
        print(f"已按发布清单暂存 {len(paths)} 个文件", flush=True)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
