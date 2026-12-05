import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import stage_release


class StageReleaseTests(unittest.TestCase):
    def setUp(self):
        self.workspace = tempfile.TemporaryDirectory()
        self.addCleanup(self.workspace.cleanup)
        self.root = Path(self.workspace.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Release test")
        self.git("config", "user.email", "release@example.invalid")
        (self.root / "existing.md").write_text("tracked\n", encoding="utf-8")
        (self.root / ".gitignore").write_text("*.cache\n", encoding="utf-8")
        self.git("add", "existing.md", ".gitignore")
        self.git("commit", "-qm", "initial")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, text=True)

    def staged(self):
        return set(self.git("diff", "--cached", "--name-only", "-z").rstrip("\0").split("\0")) - {""}

    def test_stages_only_listed_paths_including_unicode_and_literal_pathspec(self):
        (self.root / "中文 标题.md").write_text("new\n", encoding="utf-8")
        (self.root / ":draft.md").write_text("listed\n", encoding="utf-8")
        (self.root / "unrelated.md").write_text("unrelated\n", encoding="utf-8")
        (self.root / "existing.md").unlink()

        stage_release.stage_paths(self.root, ["中文 标题.md", ":draft.md", "existing.md"])

        self.assertEqual({"中文 标题.md", ":draft.md", "existing.md"}, self.staged())
        self.assertIn("?? unrelated.md", self.git("status", "--short"))

    def test_unrelated_staged_changes_block_staging_without_resetting_index(self):
        (self.root / "existing.md").write_text("staged by maintainer\n", encoding="utf-8")
        (self.root / "article.md").write_text("new\n", encoding="utf-8")
        self.git("add", "existing.md")

        with self.assertRaisesRegex(ValueError, "existing.md"):
            stage_release.stage_paths(self.root, ["article.md"])

        self.assertEqual({"existing.md"}, self.staged())

    def test_invalid_or_ignored_path_blocks_entire_manifest(self):
        (self.root / "drafts").mkdir()
        (self.root / "drafts/note.md").write_text("test\n", encoding="utf-8")
        (self.root / "archive.cache").write_text("ignored\n", encoding="utf-8")
        (self.root / "new.md").write_text("new\n", encoding="utf-8")
        for bad in ("drafts", "../escape.md", "archive.cache", "missing.md", "existing.md"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                stage_release.stage_paths(self.root, ["new.md", bad])
            self.assertFalse(self.staged())

    def test_path_replaced_by_directory_cannot_stage_its_children(self):
        existing = self.root / "existing.md"
        existing.unlink()
        existing.mkdir()
        (existing / "unrelated.md").write_text("outside manifest\n", encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "existing.md"):
            stage_release.stage_paths(self.root, ["existing.md"])

        self.assertFalse(self.staged())

    def test_path_changed_after_preflight_cannot_pollute_live_index(self):
        existing = self.root / "existing.md"
        existing.write_text("planned edit\n", encoding="utf-8")
        self.git("add", "existing.md")
        original_index = (self.root / ".git/index").read_bytes()
        run_git = stage_release.git

        def swap_path_before_add(root, *args, **kwargs):
            if "add" in args:
                existing.unlink()
                existing.mkdir()
                (existing / "unrelated.md").write_text("outside manifest\n", encoding="utf-8")
            return run_git(root, *args, **kwargs)

        with patch.object(stage_release, "git", side_effect=swap_path_before_add):
            with self.assertRaisesRegex(ValueError, "暂存结果与发布清单不一致"):
                stage_release.stage_paths(self.root, ["existing.md"])

        self.assertEqual(original_index, (self.root / ".git/index").read_bytes())
        self.assertEqual({"existing.md"}, self.staged())

    def test_staging_respects_an_existing_git_index_lock(self):
        (self.root / "existing.md").write_text("new\n", encoding="utf-8")
        lock = self.root / ".git/index.lock"
        lock.write_bytes(b"held by another Git process")

        with self.assertRaises(FileExistsError):
            stage_release.stage_paths(self.root, ["existing.md"])

        self.assertEqual(b"held by another Git process", lock.read_bytes())
        self.assertFalse(self.staged())

    def test_index_validation_failure_does_not_install_proposed_index(self):
        check = self.root / "build_master_index.py"
        check.write_text("raise SystemExit(1)\n", encoding="utf-8")
        (self.root / "existing.md").write_text("new\n", encoding="utf-8")

        with self.assertRaises(subprocess.CalledProcessError):
            stage_release.stage_paths(self.root, ["existing.md", check.name], check_indexes=True)

        self.assertFalse(self.staged())
        self.assertFalse((self.root / ".git/index.lock").exists())

    def test_index_check_uses_staged_snapshot(self):
        check = self.root / "build_master_index.py"
        check.write_text(
            "from pathlib import Path\n"
            "assert Path('existing.md').read_text() == 'listed\\n'\n"
            "assert not Path('draft.md').exists()\n",
            encoding="utf-8",
        )
        (self.root / "existing.md").write_text("listed\n", encoding="utf-8")
        (self.root / "draft.md").write_text("draft outside release\n", encoding="utf-8")
        stage_release.stage_paths(self.root, ["existing.md", "build_master_index.py"])
        (self.root / "existing.md").write_text("new worktree change\n", encoding="utf-8")

        stage_release.check_staged_indexes(self.root)

        self.assertEqual({"existing.md", "build_master_index.py"}, self.staged())
        self.assertIn("?? draft.md", self.git("status", "--short"))

    def test_manifest_is_utf8_json_with_literal_file_paths(self):
        manifest = self.root / "release.json"
        paths = ["档案/2026 新文章.md", "index.md"]
        manifest.write_text(json.dumps(paths, ensure_ascii=False), encoding="utf-8")
        self.assertEqual(paths, stage_release.read_manifest(manifest))
        manifest.write_text('{"paths": []}', encoding="utf-8")
        with self.assertRaises(ValueError):
            stage_release.read_manifest(manifest)
