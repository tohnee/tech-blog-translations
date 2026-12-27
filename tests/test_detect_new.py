from datetime import date
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from contextlib import redirect_stdout
from unittest.mock import patch

import detect_new
from google_blog_discovery import GOOGLE_SITEMAP_URL


def engineering_listing(*records):
    """Build the Next.js flight payload the /engineering listing embeds, as a page body."""
    articles = "".join(
        '{"_id":"article-%d","_type":"article","articleType":"research","publishedOn":"2026-12-01",'
        '"cardTeams":[{"title":"%s","slug":"%s"}],"slug":{"_type":"slug","current":"%s"},"title":"%s"}'
        % ((index,) + record)
        for index, record in enumerate(records))
    # Team navigation shares the page but is not an article record.
    payload = '{"title":"Economics","slug":"economics"}' + articles
    return '<script>self.__next_f.push([1,"%s"])</script>' % json.dumps(payload)[1:-1]


class DetectionTests(unittest.TestCase):
    def test_public_briefs_deduplicate_only_matching_article_urls(self):
        indexes = self.root / "article-indexes"
        indexes.mkdir()
        (indexes / "vllm-public-briefs.md").write_text(
            "[摘要](https://vllm.ai/blog/covered)\n", encoding="utf-8"
        )
        records = {"covered": "https://vllm.ai/blog/covered/", "other": "https://other.example/blog/covered"}
        self.assertEqual((2, [("other", records["other"])]),
                         detect_new.discovered_links("vllm", records, use_meta=False))

    def test_public_briefs_deduplicate_slug_only_sources_by_host(self):
        indexes = self.root / "article-indexes"
        indexes.mkdir()
        (indexes / "ai-vendor-public-briefs.md").write_text(
            "[摘要](https://thinkingmachines.ai/blog/taming-reward-seeking/)\n",
            encoding="utf-8",
        )
        self.assertEqual((2, ["another"]), detect_new.discovered_slugs(
            "thinkingmachines", ["taming-reward-seeking", "another"], use_meta=False
        ))
        self.assertEqual((1, ["taming-reward-seeking"]), detect_new.discovered_slugs(
            "vllm", ["taming-reward-seeking"], use_meta=False
        ))

    def setUp(self):
        self.workspace = tempfile.TemporaryDirectory()
        self.addCleanup(self.workspace.cleanup)
        self.root = Path(self.workspace.name)
        patcher = patch.multiple(detect_new, ROOT=self.root)
        patcher.start()
        self.addCleanup(patcher.stop)
        offline_github = patch.object(detect_new.subprocess, "run", side_effect=FileNotFoundError)
        offline_github.start()
        self.addCleanup(offline_github.stop)

    def test_four_states_distinguish_validated_empty_results_from_failures(self):
        path = self.root / "vllm-articles/meta.json"
        path.parent.mkdir()
        path.write_text('[{"slug": "known"}]', encoding="utf-8")

        def fetch(url, **kwargs):
            if url == "https://vllm.ai/blog/":
                return '<a href="https://blog.vllm.ai/known/">Known article</a>'
            if url == "https://lmsys.org/blog/":
                return r'<script>{\"slug\":\"2026-12-01-new\"}</script>'
            if url == "https://developers.openai.com/blog":
                raise TimeoutError("fixture timeout")
            return "<html><title>Changed layout</title></html>"

        with patch.object(detect_new, "fetch", side_effect=fetch), patch.object(detect_new.time, "sleep"):
            result = detect_new.detect()

        self.assertEqual("no_updates", result["vllm"]["status"])
        self.assertEqual(1, result["vllm"]["observed_count"])
        self.assertEqual([], result["vllm"]["candidates"])
        self.assertEqual("updated", result["sglang"]["status"])
        self.assertEqual(
            [("2026-12-01-new", "https://lmsys.org/blog/2026-12-01-new")],
            result["sglang"]["candidates"],
        )
        self.assertEqual("fetch_failed", result["openai-dev"]["status"])
        self.assertIn("fixture timeout", result["openai-dev"]["detail"])
        self.assertEqual("structure_error", result["deepmind"]["status"])
        self.assertIsNone(result["deepmind"]["observed_count"])

    def test_json_schema_is_checked_before_filtering(self):
        def fetch(url, **kwargs):
            if url == "https://qwen.ai/research/rss":
                return "<html>Not a feed</html>"
            if "semianalysis.com" in url:
                return '{"posts": []}'
            if "huggingface.co" in url:
                return '[{"modelId": "zai-org/GLM-4"}]'
            return '{"version": 1}'

        with patch.object(detect_new, "fetch", side_effect=fetch), patch.object(detect_new, "proxy_fetch", return_value="<html>blocked</html>"):
            result = detect_new.detect_vendors()

        self.assertEqual("structure_error", result["qwen"]["status"])
        self.assertEqual("no_updates", result["semianalysis"]["status"])
        self.assertEqual(0, result["semianalysis"]["observed_count"])
        self.assertEqual("no_updates", result["zhipu"]["status"])
        self.assertEqual(1, result["zhipu"]["observed_count"])
        self.assertEqual("structure_error", result["xiaomi"]["status"])
        self.assertEqual("structure_error", result["xai"]["status"])

    def test_google_sitemap_structure_error_does_not_become_no_updates(self):
        with patch.object(detect_new, "fetch", return_value="<html>Unexpected page</html>"):
            report = detect_new.run_detectors({
                key: detector for key, detector in detect_new.legacy_detectors().items()
                if key in {"gemini", "google-blog"}
            })

        for result in report.values():
            self.assertEqual("structure_error", result["status"])
            self.assertIn(GOOGLE_SITEMAP_URL, result["detail"])

    def test_missing_google_category_does_not_abort_other_sources(self):
        sitemap = """<urlset><url>
          <loc>https://blog.google/innovation-and-ai/technology/ai/paper/</loc>
          <lastmod>2026-12-01</lastmod>
        </url></urlset>"""
        with (
            patch.object(detect_new, "fetch", return_value=sitemap),
            patch.object(detect_new, "parse_article_date", return_value=date(2026, 12, 1)),
        ):
            report = detect_new.run_detectors({
                key: detector for key, detector in detect_new.legacy_detectors().items()
                if key in {"gemini", "google-blog"}
            })

        self.assertEqual("structure_error", report["gemini"]["status"])
        self.assertEqual("updated", report["google-blog"]["status"])

    def test_google_sources_share_sitemap_and_use_archive_date(self):
        for source in ("gemini", "google-blog"):
            directory = self.root / f"{source}-articles"
            directory.mkdir()
            (directory / "meta.json").write_text(
                '[{"slug": "known", "date": "2026-10-13"}]', encoding="utf-8",
            )
        response = """<urlset>
          <url><loc>https://blog.google/innovation-and-ai/products/gemini-app/older/</loc><lastmod>2026-10-12</lastmod></url>
          <url><loc>https://blog.google/innovation-and-ai/products/gemini-app/known/</loc><lastmod>2026-10-14</lastmod></url>
          <url><loc>https://blog.google/innovation-and-ai/products/gemini-app/catch-up/</loc><lastmod>2026-10-15</lastmod></url>
          <url><loc>https://blog.google/innovation-and-ai/technology/ai/paper/</loc><lastmod>2026-10-15</lastmod></url>
        </urlset>"""
        with (
            patch.object(detect_new, "fetch", return_value=response) as fetch,
            patch.object(detect_new, "parse_article_date", return_value=date(2026, 10, 15)),
        ):
            report = detect_new.run_detectors({
                key: detector for key, detector in detect_new.legacy_detectors().items()
                if key in {"gemini", "google-blog"}
            })

        self.assertEqual(1, fetch.call_args_list.count(((GOOGLE_SITEMAP_URL,), {"retries": 2})))
        self.assertEqual(["catch-up"], [slug for slug, _ in report["gemini"]["candidates"]])
        self.assertEqual(["paper"], [slug for slug, _ in report["google-blog"]["candidates"]])

    def test_google_uses_publication_date_and_deduplicates_google_owned_urls(self):
        base = "https://blog.google"
        gemini = base + "/innovation-and-ai/products/gemini-app/"
        deepmind = base + "/innovation-and-ai/models-and-research/google-deepmind/"
        ai = base + "/innovation-and-ai/technology/ai/"
        published = {
            gemini + "same-slug/": "2026-12-02",
            gemini + "recently-edited/": "2021-11-16",
            deepmind + "shared/": "2026-12-03",
            deepmind + "only-in-sitemap/": "2026-12-03",
        }
        for source, slug, url in (
            ("gemini", "older", gemini + "older"),
            ("google-blog", "argon", gemini + "argon/?tracking=1"),
            ("google-blog", "same-slug", ai + "same-slug/"),
            ("deepmind", "archived", deepmind + "archived/"),
        ):
            directory = self.root / f"{source}-articles"
            directory.mkdir(exist_ok=True)
            meta = directory / "meta.json"
            rows = json.loads(meta.read_text(encoding="utf-8")) if meta.exists() else []
            rows.append({"slug": slug, "date": "2026-12-01", "url": url})
            meta.write_text(json.dumps(rows), encoding="utf-8")
        sitemap = "<urlset>" + "".join(
            f"<url><loc>{url}</loc><lastmod>2026-12-04</lastmod></url>"
            for url in (*published, gemini + "argon/", deepmind + "archived/")
        ) + "</urlset>"

        def fetch(url, **kwargs):
            if url == GOOGLE_SITEMAP_URL:
                return sitemap
            if url == "https://deepmind.google/blog/":
                return f'<a href="{deepmind}shared">Article</a>'
            return f'<meta property="article:published_time" content="{published[url]}">'

        with patch.object(detect_new, "fetch", side_effect=fetch):
            detectors = detect_new.legacy_detectors()
            report = detect_new.run_detectors({key: detectors[key] for key in ("google-blog", "gemini", "deepmind")})
            google_only = detect_new.run_detectors({"google-blog": detectors["google-blog"]})

        self.assertEqual([("same-slug", gemini + "same-slug/")], report["gemini"]["candidates"])
        self.assertEqual([("only-in-sitemap", deepmind + "only-in-sitemap/")], report["google-blog"]["candidates"])
        self.assertEqual([("shared", deepmind + "shared")], report["deepmind"]["candidates"])
        self.assertEqual({"shared", "only-in-sitemap"}, {slug for slug, _ in google_only["google-blog"]["candidates"]})

    def test_google_treats_unrecognized_article_metadata_as_structure_error(self):
        url = "https://blog.google/innovation-and-ai/technology/ai/post/"
        sitemap = f"<urlset><url><loc>{url}</loc><lastmod>2026-12-05</lastmod></url></urlset>"
        detector = detect_new.legacy_detectors()["google-blog"]
        with patch.object(detect_new, "fetch", side_effect=[sitemap, '<meta property="og:type" content="article">']):
            result = detect_new.run_detectors({"google-blog": detector})["google-blog"]

        self.assertEqual("structure_error", result["status"])
        self.assertIn(url, result["detail"])

    def test_developer_list_keeps_slug_url_payload_after_validation(self):
        def fetch(url, **kwargs):
            if url == "https://developers.openai.com/blog":
                return '<main><a href="/blog/new-article/">Article</a></main>'
            return "<html></html>"

        with patch.object(detect_new, "fetch", side_effect=fetch), patch.object(detect_new.time, "sleep"):
            result = detect_new.detect()["openai-dev"]

        self.assertEqual("updated", result["status"])
        self.assertEqual(
            [["new-article", "https://developers.openai.com/blog/new-article"]],
            json.loads(json.dumps(result["candidates"])),
        )

    def test_anthropic_distinguishes_article_titles_from_category_links(self):
        newsroom = """
            <a href="/news/announcements">Announcements</a>
            <a href="/news/public-benefit-fund?ref=card"><h3>Investing in the public benefit</h3></a>
            <h4><a href="/news/technical-article">Technical article</a></h4>
            <a href="/news/safeguards">Safeguards</a>
        """
        archive = self.root / "claudecode-articles"
        archive.mkdir()
        (archive / "archived-post.md").write_text("---\ntitle: Archived\n---\n", encoding="utf-8")
        pages = {
            "https://www.anthropic.com/news": newsroom,
            detect_new.ANTHROPIC_ENGINEERING_URL: engineering_listing(
                ("Engineering", "engineering", "archived-post", "Archived post")),
        }
        with patch.object(detect_new, "fetch", side_effect=pages.__getitem__):
            result = detect_new.run_detectors({
                "claudecode": detect_new.legacy_detectors()["claudecode"],
            })["claudecode"]

        self.assertEqual("updated", result["status"])
        self.assertEqual(3, result["observed_count"])
        self.assertEqual([
            ("public-benefit-fund", "https://www.anthropic.com/news/public-benefit-fund"),
            ("technical-article", "https://www.anthropic.com/news/technical-article"),
        ], result["candidates"])

    def test_anthropic_category_links_alone_signal_structure_error(self):
        newsroom = '<main><h2>News</h2><a href="/news/features">Features</a></main>'
        with patch.object(detect_new, "fetch", return_value=newsroom):
            result = detect_new.run_detectors({
                "claudecode": detect_new.legacy_detectors()["claudecode"],
            })["claudecode"]

        self.assertEqual("structure_error", result["status"])
        self.assertEqual([], result["candidates"])

    def test_anthropic_engineering_listing_adds_research_articles_tagged_engineering(self):
        archive = self.root / "claudecode-articles"
        archive.mkdir()
        (archive / "known-news.md").write_text("---\ntitle: Known\n---\n", encoding="utf-8")
        (archive / "AI-resistant-technical-evaluations.md").write_text("---\ntitle: Old\n---\n", encoding="utf-8")
        pages = {
            "https://www.anthropic.com/news": '<a href="/news/known-news"><h3>Known</h3></a>',
            detect_new.ANTHROPIC_ENGINEERING_URL: engineering_listing(
                ("Engineering", "engineering", "new-engineering-post", "New post"),
                ("Engineering", "engineering", "AI-resistant-technical-evaluations", "Archived post"),
                ("Research", "research", "research-team-post", "Another team's post"),
            ),
        }
        with patch.object(detect_new, "fetch", side_effect=pages.__getitem__):
            result = detect_new.run_detectors({
                "claudecode": detect_new.legacy_detectors()["claudecode"],
            })["claudecode"]

        self.assertEqual("updated", result["status"])
        self.assertEqual(3, result["observed_count"])
        self.assertEqual([
            ("new-engineering-post", "https://www.anthropic.com/research/new-engineering-post"),
        ], result["candidates"])

    def test_anthropic_engineering_team_navigation_alone_signals_structure_error(self):
        pages = {
            "https://www.anthropic.com/news": '<a href="/news/known-news"><h3>Known</h3></a>',
            # A payload carrying only the team navigation is not an article listing.
            detect_new.ANTHROPIC_ENGINEERING_URL: engineering_listing(),
        }
        with patch.object(detect_new, "fetch", side_effect=pages.__getitem__):
            result = detect_new.run_detectors({
                "claudecode": detect_new.legacy_detectors()["claudecode"],
            })["claudecode"]

        self.assertEqual("structure_error", result["status"])
        self.assertEqual([], result["candidates"])

    def test_unreadable_local_catalog_does_not_report_no_updates(self):
        meta = self.root / "vllm-articles/meta.json"
        meta.parent.mkdir()
        meta.write_text("invalid JSON", encoding="utf-8")
        page = '<a href="https://vllm.ai/blog/known/">Known article</a>'

        with patch.object(detect_new, "fetch", return_value=page), patch.object(detect_new.time, "sleep"):
            result = detect_new.detect()["vllm"]

        self.assertEqual("fetch_failed", result["status"])
        self.assertEqual("archive", result["phase"])
        self.assertIn("meta.json", result["detail"])

    def test_all_registered_sources_parse_their_expected_response(self):
        def sitemap(article):
            return f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{article}</loc></url></urlset>'

        fixtures = {
            "https://vllm.ai/blog/": '<a href=/blog/2026-12-01-vllm>Post</a>',
            "https://lmsys.org/blog/": '<script>{"slug": "2026-12-01-sglang"}</script>',
            "https://deepmind.google/blog/": '<a href="https://blog.google/innovation-and-ai/models-and-research/google-deepmind/current/?utm_source=test">Post</a>',
            GOOGLE_SITEMAP_URL: """<urlset>
              <url><loc>https://blog.google/innovation-and-ai/products/gemini-app/app/</loc><lastmod>2026-12-01</lastmod></url>
              <url><loc>https://blog.google/innovation-and-ai/models-and-research/gemini-models/model/</loc><lastmod>2026-12-01</lastmod></url>
              <url><loc>https://blog.google/innovation-and-ai/technology/ai/paper/</loc><lastmod>2026-12-01</lastmod></url>
            </urlset>""",
            "https://www.anthropic.com/news": '<a href="/news/engineering-article"><h3>Post</h3></a>',
            detect_new.ANTHROPIC_ENGINEERING_URL: engineering_listing(
                ("Engineering", "engineering", "engineering-post", "Post")),
            "https://api.github.com/repos/lilianweng/lilianweng.github.io/contents/posts": '[{"name":"2026-12-01-article"}]',
            "https://sebastianraschka.com/sitemap.xml": sitemap("https://sebastianraschka.com/blog/2026/new_article.html"),
            "https://openai.com/news/rss.xml": """<rss><channel><item>
              <link>https://openai.com/index/research/</link>
              <pubDate>Tue, 01 Dec 2026 12:00:00 GMT</pubDate>
            </item></channel></rss>""",
            "https://claude.com/sitemap.xml": sitemap("https://claude.com/resources/articles/technical-article"),
            "https://developers.openai.com/blog": '<main><a href="/blog/dev-post/">Post</a></main>',
            "https://kexue.fm/feed": """<rss><channel><item>
              <link>https://kexue.fm/archives/9999</link><title>中文文章</title>
            </item></channel></rss>""",
            "https://qwen.ai/research/rss": '<rss><channel><item><link>https://qwen.ai/blog?id=new-model</link></item></channel></rss>',
            "https://api-docs.deepseek.com/sitemap.xml": sitemap("https://api-docs.deepseek.com/news/new-model/"),
            "https://thinkingmachines.ai/sitemap.xml": sitemap("https://thinkingmachines.ai/blog/new-post"),
            "https://minimax.io/blog": '<a href="https://www.minimax.io/blog/new-post">Post</a>',
            "https://huggingface.co/api/models?author=zai-org&limit=200": '[{"modelId":"zai-org/GLM-6"}]',
            "https://api.github.com/orgs/XiaomiMiMo/repos?type=public&per_page=100&sort=pushed": '[{"name":"MiMo7","created_at":"2026-12-01T12:00:00Z","private":false}]',
            "https://api.github.com/orgs/stepfun-ai/repos?type=public&per_page=100&sort=pushed": '[{"name":"Step7","created_at":"2026-12-01T12:00:00Z","private":false}]',
            "https://api.github.com/orgs/inclusionAI/repos?type=public&per_page=100&sort=pushed": '[{"name":"Ming7","created_at":"2026-12-01T12:00:00Z","private":false}]',
            "https://microsoft.ai/blog/": '<a href="/blog/new-post/">Post</a>',
            "https://haoailab.com/blogs/": '<a href=/blogs/index>Index</a><a href=/blogs/indexing-paper/>Post</a>',
            "https://newsletter.semianalysis.com/api/v1/archive?sort=new&limit=24": '{"posts":[{"slug":"new-post"}]}',
            "https://spacexsi.com/sitemap.xml": sitemap("https://spacexsi.com/news/new-company-post"),
            "https://grok.com/sitemap.xml": sitemap("https://grok.com/news/new-product-post"),
        }
        expected = {
            "vllm", "sglang", "deepmind", "gemini", "google-blog", "claudecode",
            "lilianweng", "raschka", "openai", "claude-blog", "openai-dev", "sujianlin",
            "qwen", "deepseek", "thinkingmachines", "minimax", "zhipu", "xiaomi",
            "stepfun", "ling", "xai", "meta-ai", "microsoft", "haoailab", "semianalysis",
        }
        local_index = self.root / "sujianlin-articles/INDEX.md"
        local_index.parent.mkdir()
        local_index.write_text("# 已归档", encoding="utf-8")

        def fetch(url, **kwargs):
            if url.startswith("https://blog.google/"):
                return fixtures.get(url, "<article>Post</article>")
            return fixtures[url]

        def proxy_fetch(url):
            self.assertIn("ai.meta.com%2Fblog", url)
            return "https://ai.meta.com/blog/new-article/ 20261201120000"

        with (
            patch.object(detect_new, "fetch", side_effect=fetch),
            patch.object(detect_new, "parse_article_date", return_value=date(2026, 12, 1)),
            patch.object(detect_new, "proxy_fetch", side_effect=proxy_fetch),
            patch.object(detect_new, "recent", side_effect=lambda fmt: "20261128000000" if fmt.startswith("%Y%m") else "2026-11-28"),
            patch.object(detect_new.time, "sleep"),
        ):
            report = detect_new.detect() | detect_new.detect_vendors()

        self.assertEqual(expected, set(report))
        for source, entry in report.items():
            with self.subTest(source=source):
                self.assertEqual("updated", entry["status"], entry)
                self.assertGreater(entry["observed_count"], 0)

    def test_qwen_uses_active_research_index_and_deduplicates_published_slugs(self):
        directory = self.root / "qwen-articles/posts"
        directory.mkdir(parents=True)
        (directory / "qwen3.md").touch()
        page = """<rss><channel>
            <item><link>https://qwen.ai/blog/qwen3/</link></item>
            <item><link>https://qwen.ai/blog?id=qwen3.8-omni-flash</link></item>
            <item><link>https://qwen.ai/blog/qwen3.8-omni-flash</link></item>
            <item><link>https://example.org/blog/skip</link></item>
            <item><link>https://qwen.ai/blog?id=first&amp;id=second</link></item>
            <item><link>https://qwen.ai/blog/topic/news</link></item>
        </channel></rss>"""
        with patch.object(detect_new, "fetch", return_value=page) as fetch:
            self.assertEqual((2, ["qwen3.8-omni-flash"]), detect_new.qwen())

        fetch.assert_called_once_with("https://qwen.ai/research/rss", retries=2)

    def test_openai_news_uses_publication_dates_and_only_canonical_article_paths(self):
        path = self.root / "openai-articles/meta.json"
        path.parent.mkdir()
        path.write_text('[{"slug": "already-archived"}]', encoding="utf-8")
        rows = (
            ("https://openai.com/index/new-post?tracking=1", "Tue, 01 Sep 2026 08:00:00 GMT"),
            ("https://openai.com/index/new-post/", "Tue, 01 Sep 2026 08:00:00 GMT"),
            ("https://openai.com/index/already-archived/", "Wed, 02 Sep 2026 08:00:00 GMT"),
            ("https://openai.com/index/older", "Mon, 31 Aug 2026 12:00:00 GMT"),
            ("https://openai.com/index/DO-NOT-PUBLISH", ""),
            ("https://openai.com/de-de/index/translated-update", ""),
            ("https://openai.com/index/nested/article", ""),
            ("https://example.org/index/external", ""),
        )
        items = "".join(f"<item><link>{url}</link><pubDate>{published}</pubDate></item>" for url, published in rows)
        with patch.object(detect_new, "fetch", return_value=f"<rss><channel>{items}</channel></rss>") as fetch:
            self.assertEqual((2, [("new-post", "https://openai.com/index/new-post/")]), detect_new.openai())

        fetch.assert_called_once_with("https://openai.com/news/rss.xml", retries=2)

    def test_openai_distinguishes_older_articles_from_missing_publication_dates(self):
        def feed(published):
            return ("<rss><channel><item><link>https://openai.com/index/post</link>"
                    f"<pubDate>{published}</pubDate></item></channel></rss>")

        with patch.object(detect_new, "fetch", return_value=feed("Mon, 31 Aug 2026 12:00:00 GMT")):
            self.assertEqual((0, []), detect_new.openai())
        with patch.object(detect_new, "fetch", return_value=feed("invalid")):
            self.assertEqual("structure_error", detect_new.run_detectors({"openai": detect_new.openai})["openai"]["status"])

    def test_xai_merges_company_and_grok_sitemaps_without_duplicate_slugs(self):
        path = self.root / "xai-articles/meta.json"
        path.parent.mkdir()
        path.write_text('[{"slug": "already-archived"}]', encoding="utf-8")
        pages = {
            "https://spacexsi.com/sitemap.xml": [
                "https://spacexsi.com/news/", "https://spacexsi.com/news/new-company/",
                "https://spacexsi.com/news/duplicates/", "https://grok.com/news/wrong-host",
            ],
            "https://grok.com/sitemap.xml": [
                "https://grok.com/news/new-product-v1.5", "https://grok.com/news/duplicates",
                "https://grok.com/news/already-archived", "https://grok.com/news/category/item",
            ],
        }

        def fetch(url, **kwargs):
            items = "".join(f"<url><loc>{location}</loc></url>" for location in pages[url])
            return f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{items}</urlset>'

        with patch.object(detect_new, "fetch", side_effect=fetch) as requests:
            self.assertEqual((4, ["duplicates", "new-company", "new-product-v1.5"]), detect_new.xai())
        self.assertEqual(set(pages), {call.args[0] for call in requests.call_args_list})

    def test_xai_does_not_confirm_no_updates_when_a_sitemap_is_unusable(self):
        company = "<urlset><url><loc>https://spacexsi.com/news/company-post</loc></url></urlset>"
        with patch.object(detect_new, "fetch", side_effect=[company, "<sitemapindex/>"]):
            report = detect_new.run_detectors({"xai": detect_new.xai})["xai"]

        self.assertEqual("structure_error", report["status"])
        self.assertIn("https://grok.com/sitemap.xml", report["detail"])

    def test_sujianlin_rss_matches_archived_article_ids_across_url_variants(self):
        path = self.root / "sujianlin-articles/INDEX.md"
        path.parent.mkdir()
        path.write_text(
            "[旧标题](https://www.kexue.fm/archives/123.html)\n"
            "[镜像标题](https://spaces.ac.cn/archives/456/?source=old#comments)\n"
            "[尖括号链接](<http://www.kexue.fm/archives/521.html>)\n"
            "<https://spaces.ac.cn/archives/522>\n"
            "[长 ID](https://kexue.fm/archives/7890)\n",
            encoding="utf-8",
        )
        body = """<rss><channel>
            <item><link>https://kexue.fm/archives/123</link><title>已归档</title></item>
            <item><link>https://kexue.fm/archives/456/</link><title>已归档镜像</title></item>
            <item><link>https://kexue.fm/archives/521</link><title>已归档链接目标</title></item>
            <item><link>https://kexue.fm/archives/522</link><title>已归档自动链接</title></item>
            <item><link>https://kexue.fm/archives/789</link><title>数学 &amp; 优化</title></item>
            <item><link>https://kexue.fm/archives/789.html</link><title>重复链接</title></item>
            <item><link>https://example.org/archives/999</link><title>外部链接</title></item>
        </channel></rss>"""
        with patch.object(detect_new, "fetch", return_value=body) as fetch, patch.object(detect_new.time, "sleep"):
            self.assertEqual((5, [("https://kexue.fm/archives/789", "数学 & 优化")]), detect_new.sujianlin())

        self.assertEqual("https://kexue.fm/feed", fetch.call_args.args[0])

    def test_haoailab_recognizes_renamed_article_if_archived_under_its_old_slug(self):
        directory = self.root / "haoailab-articles/posts"
        directory.mkdir(parents=True)
        (directory / "rsibox.md").touch()
        page = '<a href="/blogs/rsipod/">RSIPod</a><a href="/blogs/new-article/">New article</a>'
        detector = detect_new.vendor_detectors()["haoailab"]
        with patch.object(detect_new, "fetch", return_value=page):
            self.assertEqual((2, ["new-article"]), detector())
            (directory / "rsibox.md").unlink()
            self.assertEqual((2, ["new-article", "rsipod"]), detector())

    def test_github_uses_authenticated_cli_before_anonymous_fetch(self):
        url = "https://api.github.com/repos/owner/repo/contents/posts"
        result = subprocess.CompletedProcess(["gh"], 0, '[{"name": "a-post"}]', "")
        with (
            patch.object(detect_new.subprocess, "run", return_value=result) as cli,
            patch.object(detect_new, "fetch") as anonymous,
        ):
            self.assertEqual([{"name": "a-post"}], detect_new.github_response(url))

        self.assertEqual(["gh", "api", "--hostname", "github.com", "/repos/owner/repo/contents/posts"], cli.call_args.args[0])
        anonymous.assert_not_called()

    def test_missing_github_credentials_use_anonymous_fallback(self):
        url = "https://api.github.com/repos/owner/repo/contents/posts"
        result = subprocess.CompletedProcess(["gh"], 4, "", "authentication required")
        with (
            patch.object(detect_new.subprocess, "run", return_value=result),
            patch.object(detect_new, "fetch", return_value="[]") as anonymous,
        ):
            self.assertEqual([], detect_new.github_response(url))

        anonymous.assert_called_once_with(url, retries=2)

    def test_github_auth_or_network_error_is_not_retried_anonymously(self):
        url = "https://api.github.com/repos/owner/repo/contents/posts"
        result = subprocess.CompletedProcess(["gh"], 1, "{}", "gh: HTTP 401: Bad credentials")
        with (
            patch.object(detect_new.subprocess, "run", return_value=result),
            patch.object(detect_new, "fetch") as anonymous,
            self.assertRaisesRegex(detect_new.FetchError, "HTTP 401"),
        ):
            detect_new.github_response(url)

        anonymous.assert_not_called()

    def test_github_cli_error_keeps_only_safe_diagnostics(self):
        url = "https://api.github.com/repos/owner/repo/contents/posts"
        secret = "synthetic-test-value"
        result = subprocess.CompletedProcess(["gh"], 1, secret, f"gh: API rate limit exceeded (HTTP 403) {secret}")
        with (
            patch.dict(os.environ, {"GH_DEBUG": "api", "DEBUG": "1"}),
            patch.object(detect_new.subprocess, "run", return_value=result) as cli,
        ):
            report = detect_new.run_detectors({"github": lambda: detect_new.github_response(url)})

        self.assertEqual("fetch_failed", report["github"]["status"])
        self.assertIn("HTTP 403", report["github"]["detail"])
        self.assertIn("API 限流", report["github"]["detail"])
        self.assertNotIn(secret, json.dumps(report))
        self.assertNotIn("GH_DEBUG", cli.call_args.kwargs["env"])
        self.assertNotIn("DEBUG", cli.call_args.kwargs["env"])

    def test_authenticated_organization_detector_limits_candidates_to_public_repos(self):
        def row(name, private, visibility):
            return {"name": name, "private": private, "visibility": visibility, "created_at": "2026-12-02T12:00:00Z"}

        with (
            patch.object(detect_new, "github_response", return_value=[
                row("MiMoPublic", False, "public"),
                row("MiMoPrivate", True, "private"),
                row("MiMoInternal", False, "internal"),
            ]) as github,
            patch.object(detect_new, "recent", return_value="2026-12-01"),
        ):
            self.assertEqual((1, ["MiMoPublic"]), detect_new.vendor_repos("xiaomi", "XiaomiMiMo", "MiMo"))

        github.assert_called_once_with("https://api.github.com/orgs/XiaomiMiMo/repos?type=public&per_page=100&sort=pushed")

    def test_cli_selects_only_requested_sources_across_groups(self):
        output = io.StringIO()
        with (
            patch.object(detect_new, "lilianweng", return_value=(1, [])) as only_base,
            patch.object(detect_new, "qwen", return_value=(1, ["new-post"])) as only_vendor,
            patch.object(detect_new, "fetch") as other_sources,
            patch.object(detect_new, "proxy_fetch") as other_proxies,
            patch("sys.argv", ["detect_new.py", "--source", "lilianweng", "--source", "qwen"]),
            redirect_stdout(output),
        ):
            detect_new.main()

        self.assertEqual({"lilianweng", "qwen"}, set(json.loads(output.getvalue())))
        only_base.assert_called_once_with()
        only_vendor.assert_called_once_with()
        other_sources.assert_not_called()
        other_proxies.assert_not_called()

    def test_legacy_output_can_still_be_read_by_existing_callers(self):
        report = {
            "ready": {"status": "updated", "candidates": [("new", "https://example.org/new")]},
            "failed": {"status": "structure_error", "detail": "changed layout"},
        }
        output = io.StringIO()
        with patch.object(detect_new, "detect", return_value=report), patch("sys.argv", ["detect_new.py", "--legacy", "--legacy-output"]), redirect_stdout(output):
            detect_new.main()

        self.assertEqual(
            {"ready": [["new", "https://example.org/new"]], "failed": "ERROR: structure_error: changed layout"},
            json.loads(output.getvalue()),
        )
