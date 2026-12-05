import subprocess
import tempfile
import unittest
from pathlib import Path

import build_master_index as indexes
import validate_indexes as validation


class IndexTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = {
            "name": "示例",
            "site": "example.org",
            "en": "sample-articles",
            "zh": "sample-articles-zh",
            "readme": "sample-articles-zh/README.md",
            "guide": None,
            "note": "",
        }

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def test_index_tracks_files_and_preserves_editorial_notes(self):
        self.write("sample-articles/posts/1.md", "---\ntitle: First\npaywalled: true\n---\n")
        self.write("sample-articles-zh/posts/1.md", "---\nsource: https://example.org/first\n---\n# 第一篇 [笔记] | 示例\n")
        self.write("sample-articles/pages/index.md", "# Course home\n")
        self.write("sample-articles/INDEX.md", "# Auxiliary index\n")
        self.write("sample-articles-zh/.scratch/draft.md", "# Local draft\n")
        self.write(self.source["readme"], "# 人工序言\n\n请先读课程介绍。\n")

        rendered = indexes.render_indexes(self.root, [self.source])
        home = rendered[Path("README.md")]
        source = rendered[Path(self.source["readme"])]

        self.assertIn("**2**", home)
        self.assertIn("**1**", home)
        self.assertIn("请先读课程介绍。", source)
        self.assertIn("(posts/1.md)", source)
        self.assertIn("[原文目录](../sample-articles)", source)
        self.assertIn("https://example.org/first", source)
        self.assertIn("(../sample-articles/pages/index.md)", source)
        self.assertIn("公开预览", source)
        self.assertIn("待译", source)
        self.assertNotIn("../sample-articles-zh/pages/index.md", source)
        self.assertNotIn("draft.md", source)

        for path, content in rendered.items():
            self.write(path, content)
        self.assertEqual(rendered, indexes.render_indexes(self.root, [self.source]))

    def test_ignores_local_backup_but_includes_new_untracked_archive(self):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.write(".gitignore", "sample-articles/backup/\n")
        self.write("sample-articles/backup/old.md", "# Old private copy\n")
        self.write("sample-articles/posts/1.md", "# Publishable draft\n")
        self.write("sample-articles-zh/posts/1.md", "# 中文\n")

        source = indexes.render_indexes(self.root, [self.source])[Path(self.source["readme"])]

        self.assertIn("../sample-articles/posts/1.md", source)
        self.assertNotIn("backup/old.md", source)

    def test_navigation_distinguishes_toc_and_inline_bibliography(self):
        self.write(
            "doc.md",
            "# 文章\n\n本页目录\n\n- [介绍](#introduction)\n\n"
            "## 介绍\n\n正文里的[参考文献](#missing-citation)。\n",
        )
        problems = validation.check_links(self.root, [Path("doc.md")], navigation_only=True)
        self.assertEqual(1, len(problems))
        self.assertIn("#introduction", problems[0])

    def test_attribution_lists_original_title_and_authors(self):
        self.source["show_attribution"] = True
        self.write(
            "sample-articles/posts/1.md",
            '---\ntitle: Original title\nauthors: ["Lin | Wang", "Ada Li"]\n---\n',
        )
        self.write("sample-articles-zh/posts/1.md", "# 中文标题\n")
        source = indexes.render_indexes(self.root, [self.source])[Path(self.source["readme"])]

        self.assertIn("| 原文标题 | 作者 |", source)
        self.assertIn("中文标题 | Original title | Lin \\| Wang, Ada Li |", source)

    def test_official_chinese_and_orphan_validation(self):
        self.write("sample-articles/posts/1.md", "# English\n")
        self.write("sample-articles-zh/posts/1.md", "---\nzh_source: official（官方中文版）\n---\n# 中文标题\n")
        result = indexes.render_indexes(self.root, [self.source])
        self.assertIn("官方中文", result[Path(self.source["readme"])])
        self.write("sample-articles-zh/posts/orphan.md", "# Orphan\n")
        with self.assertRaisesRegex(ValueError, "posts/orphan.md"):
            indexes.render_indexes(self.root, [self.source])

    def test_checks_local_links_and_translated_headings(self):
        self.write("guide/有 空格.md", "# 准备工作\n")
        text = (
            "# 标题\n\n"
            "- [能打开](guide/%E6%9C%89%20%E7%A9%BA%E6%A0%BC.md#准备工作)\n"
            "- [旧路径](../guide/missing.md)\n"
            "- [原文锚点](#why-now)\n"
            "- [自定义锚点](#Stable-ID)\n"
            "- [重复小节](#安装-1)\n\n"
            "## 为什么是现在\n\n"
            '<a id="Stable-ID"></a>\n\n'
            "## 安装\n\n"
            "## 安装\n\n"
            "```md\n# code-only\n[忽略](#code-only)\n```\n"
        )
        self.write("README.md", text)
        problems = validation.check_links(self.root, [Path("README.md")])
        self.assertEqual(2, len(problems))
        self.assertIn("../guide/missing.md", problems[0])
        self.assertIn("#why-now", problems[1])

    def test_detects_stale_generated_indexes_without_writes(self):
        self.write("sample-articles/posts/1.md", "# First\n")
        self.write("sample-articles-zh/posts/1.md", "# 第一篇\n")
        updated = indexes.render_indexes(self.root, [self.source])
        for path, text in updated.items():
            self.write(path, text)
        self.write("sample-articles/posts/2.md", "# Another\n")

        changes = indexes.stale_indexes(self.root, indexes.render_indexes(self.root, [self.source]))
        self.assertIn(Path("README.md"), changes)
        self.assertIn(Path(self.source["readme"]), changes)
        self.assertEqual(updated[Path("README.md")], (self.root / "README.md").read_text())
