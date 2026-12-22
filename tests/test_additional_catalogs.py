import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import detect_new as detector


class AdditionalCatalogTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        (root / "article-indexes").mkdir()
        (root / "locsic-articles").mkdir()
        patcher = patch.object(detector, "ROOT", root)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.root = root

    @staticmethod
    def sitemap(*urls):
        return "<urlset>" + "".join(f"<url><loc>{url}</loc></url>" for url in urls) + "</urlset>"

    def test_openrouter_distinguishes_category_paths_and_newsletter(self):
        (self.root / "article-indexes/openrouter.md").write_text(
            "[已收](<https://openrouter.ai/blog/insights/same/>)")
        responses = {
            "https://openrouter.ai/sitemaps/blog.xml": self.sitemap(
                "https://openrouter.ai/blog/insights/same/",
                "https://openrouter.ai/blog/tutorials/same/",
                "https://openrouter.ai/blog/announcements/",
            ),
            "https://openrouter.ai/data/newsletter": '<a href="/data/newsletter/new">New</a>',
            "https://openrouter.ai/data/": '<a href="/state-of-ai/2026">Report</a>',
        }
        with patch.object(detector, "supplementary_fetch", side_effect=responses.__getitem__):
            count, rows = detector.openrouter_catalog()
        self.assertEqual(4, count)
        self.assertEqual({"https://openrouter.ai/blog/tutorials/same/", "https://openrouter.ai/data/newsletter/new", "https://openrouter.ai/state-of-ai/2026"},
                         {url for _, url in rows})

    def test_hf_only_published_manifest_and_official_org(self):
        (self.root / "article-indexes/hugging-face.md").write_text(
            "[已收](<https://huggingface.co/blog/known>)")
        responses = {
            "https://raw.githubusercontent.com/huggingface/blog/main/_blog.yml":
                "- local: known\n  date: July 1\n- local: new_post\n  date: July 2\n",
            "https://huggingface.co/huggingface":
                '<a href="/blog/huggingface/official">official</a><a href="/blog/others/unrelated">other</a>',
        }
        with patch.object(detector, "supplementary_fetch", side_effect=responses.__getitem__):
            count, rows = detector.huggingface_catalog()
        self.assertEqual(3, count)
        self.assertEqual({"https://huggingface.co/blog/new_post", "https://huggingface.co/blog/huggingface/official"},
                         {url for _, url in rows})

    def test_sitemap_rejects_wrong_structure_or_empty_list(self):
        for body in ("<html/>", "<urlset/>"):
            with patch.object(detector, "supplementary_fetch", return_value=body):
                with self.assertRaises(detector.StructureError):
                    detector.supplementary_sitemap("https://example.com/sitemap.xml", r"https://example.com/([a-z]+)/?")

    def test_sitemap_index_merges_children_and_rejects_foreign_hosts(self):
        root = "https://example.com/sitemap.xml"
        pages = {
            root: "<sitemapindex><sitemap><loc>https://example.com/a.xml</loc></sitemap>"
                  "<sitemap><loc>https://example.com/b.xml</loc></sitemap></sitemapindex>",
            "https://example.com/a.xml": "<urlset><url><loc>https://example.com/news/one</loc></url></urlset>",
            "https://example.com/b.xml": "<urlset><url><loc>https://example.com/news/two</loc></url></urlset>",
        }
        with patch.object(detector, "supplementary_fetch", side_effect=pages.__getitem__):
            found = detector.supplementary_sitemap(root, r"https://example.com/news/([a-z]+)", allow_index=True)
        self.assertEqual(set(found), {"one", "two"})
        with patch.object(detector, "supplementary_fetch", return_value=(
            "<sitemapindex><sitemap><loc>https://other.example/a.xml</loc></sitemap></sitemapindex>"
        )) as fetch:
            with self.assertRaises(detector.StructureError):
                detector.supplementary_sitemap(root, r"https://example.com/news/([a-z]+)", allow_index=True)
        self.assertEqual(fetch.call_count, 1)
