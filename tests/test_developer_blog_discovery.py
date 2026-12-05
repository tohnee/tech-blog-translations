import unittest

from developer_blog_discovery import parse_developer_blog


class DeveloperBlogDiscoveryTests(unittest.TestCase):
    def test_only_main_blog_posts_are_returned_as_canonical_links(self):
        html = """
        <nav><a href="/blog/menu-only">Featured in menu</a></nav>
        <main>
          <nav><a href="/blog/category-only">Category navigation</a></nav>
          <a href="/blog/new-article/?source=card#section">New article</a>
          <a href="https://developers.openai.com/blog/new-article">Same article</a>
          <a href="/blog/another-article">Another article</a>
          <a href="/blog/topic/api/">API topic</a>
          <a href="/blog">Blog home</a>
          <a href="/docs/changelog">Changelog</a>
          <a href="https://example.com/blog/other-site">External blog</a>
          <a href="https://[malformed">Invalid link</a>
          <footer><a href="/blog/footer-only">Featured in footer</a></footer>
        </main>
        <a href="/blog/after-main">Outside the listing</a>
        """

        self.assertEqual(
            parse_developer_blog(html),
            {
                "new-article": "https://developers.openai.com/blog/new-article",
                "another-article": "https://developers.openai.com/blog/another-article",
            },
        )

    def test_unrecognized_layout_does_not_use_navigation_posts(self):
        html = '<a href="/blog/menu-only">Featured in menu</a><main>Updated layout</main>'
        self.assertEqual(parse_developer_blog(html), {})
