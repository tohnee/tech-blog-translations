from datetime import date
import unittest

from google_blog_discovery import (
    GoogleSitemapError,
    XmlEntityError,
    parse_article_date,
    parse_sitemap,
    recent_articles,
    xml_root,
)


def sitemap(*rows):
    items = "".join(
        f"<url><loc>https://blog.google{path}</loc><lastmod>{last_modified}</lastmod></url>"
        for path, last_modified in rows
    )
    return f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{items}</urlset>'


class GoogleSitemapTests(unittest.TestCase):
    def test_explicit_collection_page_is_skipped(self):
        page = """<meta name="content_type" content="blogv2.collectiondetailpage">
        <meta property="og:type" content="website">
        <meta name="published_time" content="2026-11-18T14:00:00+00:00">
        <article class="collection-detail"></article>"""
        self.assertIsNone(parse_article_date(page))

    def test_gemini_discovers_app_and_models_in_current_and_legacy_sections(self):
        current = "/innovation-and-ai/products/gemini-app/app-news/"
        legacy = "/products-and-platforms/products/gemini/legacy-app-news/"
        models = "/innovation-and-ai/models-and-research/gemini-models/model-news/"
        body = sitemap(
            (current, "2026-12-05"),
            (legacy, "2026-12-04"),
            (models, "2026-12-03"),
            ("/innovation-and-ai/products/gemini-app/", "2026-12-05"),
            ("/innovation-and-ai/products/gemini-app/old-news/", "2026-11-20"),
        )
        self.assertEqual(
            dict(zip(("app-news", "legacy-app-news", "model-news"),
                     ("https://blog.google" + path for path in (current, legacy, models)))),
            recent_articles(parse_sitemap(body), "gemini", since=date(2026, 12, 1)),
        )

    def test_general_blog_keeps_ai_articles_outside_dedicated_gemini_sections(self):
        ai_article = "/innovation-and-ai/technology/developers-tools/gemini-api-update/"
        deepmind_article = "/innovation-and-ai/models-and-research/google-deepmind/research-update/"
        body = sitemap(
            (ai_article, "2026-12-05"),
            (deepmind_article, "2026-12-05"),
            ("/innovation-and-ai/models-and-research/google-deepmind/", "2026-12-05"),
            ("/innovation-and-ai/models-and-research/gemini-models/model/", "2026-12-05"),
            ("/innovation-and-ai/technology/developers-tools/", "2026-12-05"),
            ("/products-and-platforms/products/search/search-news/", "2026-12-05"),
        )
        self.assertEqual(
            {
                "gemini-api-update": "https://blog.google" + ai_article,
                "research-update": "https://blog.google" + deepmind_article,
            },
            recent_articles(parse_sitemap(body), "google-blog", since=date(2026, 12, 5)),
        )

    def test_no_recent_entries_differs_from_wrong_sitemap_or_wrong_source(self):
        rows = parse_sitemap(sitemap(
            ("/innovation-and-ai/products/gemini-app/older-post/", "2026-11-20"),
        ))
        self.assertEqual({}, recent_articles(rows, "gemini", since=date(2026, 12, 5)))
        with self.assertRaisesRegex(GoogleSitemapError, "google-blog"):
            recent_articles(rows, "google-blog", since=date(2026, 12, 5))
        with self.assertRaises(GoogleSitemapError):
            parse_sitemap("<sitemapindex/>")

    def test_ignores_blank_records_and_canonicalizes_duplicate_slugs(self):
        older = "/products-and-platforms/products/gemini/same-post/"
        latest = "/innovation-and-ai/products/gemini-app/same-post/?tracking=1#card"
        rows = parse_sitemap(sitemap(
            (older, "2026-12-03"),
            (latest, "2026-12-05"),
            ("/innovation-and-ai/products/gemini-app/undated/", ""),
        ))
        self.assertEqual(
            {"same-post": "https://blog.google/innovation-and-ai/products/gemini-app/same-post/"},
            recent_articles(rows, "gemini", since=date(2026, 12, 1)),
        )

    def test_entity_expansion_and_oversized_documents_are_refused(self):
        attack = (
            '<!DOCTYPE urlset [<!ENTITY a "aaaaaaaaaa">'
            '<!ENTITY b "&a;&a;&a;&a;&a;&a;&a;&a;&a;&a;">]><urlset>&b;</urlset>'
        )
        with self.assertRaisesRegex(GoogleSitemapError, "实体"):
            parse_sitemap(attack)
        with self.assertRaisesRegex(XmlEntityError, "大小"):
            xml_root(sitemap(("/x/", "2026-12-05")), max_chars=8)
        # Predefined entities need no DTD and keep working.
        rows = parse_sitemap(sitemap(("/innovation-and-ai/products/gemini-app/a&amp;b/", "2026-12-05")))
        self.assertEqual("https://blog.google/innovation-and-ai/products/gemini-app/a&b/", rows[0][0])


class GoogleArticleDateTests(unittest.TestCase):
    def test_publication_date_ignores_recent_modification(self):
        body = '''
            <meta property="article:modified_time" content="2026-12-01">
            <meta property="article:published_time" content="2026-11-16">
            <script type="application/ld+json">{
                "@type": "NewsArticle",
                "datePublished": "2026-11-16T18:45:00+00:00",
                "dateModified": "2026-12-01T19:13:50.540726+00:00"
            }</script>
        '''
        self.assertEqual(date(2026, 11, 16), parse_article_date(body))

    def test_article_json_ld_takes_precedence_over_publication_meta(self):
        body = '''
            <meta property="article:published_time" content="2026-11-17">
            <script type="application/ld+json">[
                {"@type": "VideoObject", "datePublished": "2026-11-18"},
                {"@type": "NewsArticle", "datePublished": "2026-11-16T18:45:00+00:00"}
            ]</script>
        '''
        self.assertEqual(date(2026, 11, 16), parse_article_date(body))

    def test_article_meta_is_used_when_json_ld_is_malformed(self):
        body = '''
            <script type="application/ld+json">{invalid}</script>
            <meta property="article:published_time" content="2026-11-16">
        '''
        self.assertEqual(date(2026, 11, 16), parse_article_date(body))

    def test_missing_or_invalid_publication_metadata_is_a_structure_error(self):
        for body in (
            '<meta name="published_time" content="2026-01-07T18:52:21.037000+00:00">',
            '<script type="application/ld+json">{"@type":"NewsArticle","dateModified":"2026-12-01"}</script>',
            '<script type="application/ld+json">{"@type":"NewsArticle","datePublished":"2026-02-31"}</script>',
            '<meta property="article:published_time" content="invalid">',
        ):
            with self.subTest(body=body), self.assertRaisesRegex(GoogleSitemapError, "发布日期"):
                parse_article_date(body)
