"""Discover articles from the OpenAI Developer Blog listing page."""

import re
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit


DEVELOPER_BLOG_URL = "https://developers.openai.com/blog"
_BLOG_HOST = urlsplit(DEVELOPER_BLOG_URL).hostname
_ARTICLE_PATH = re.compile(r"/blog/([a-zA-Z0-9-]+)/?")
_NAVIGATION = {"nav", "footer"}


class _BlogListing(HTMLParser):
    def __init__(self):
        super().__init__()
        self.articles: dict[str, str] = {}
        self._in_main = False
        self._navigation_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self._in_main = True
        if not self._in_main:
            return
        if tag in _NAVIGATION:
            self._navigation_depth += 1
        if tag != "a" or self._navigation_depth:
            return

        href = dict(attrs).get("href")
        if not href:
            return
        try:
            link = urlsplit(urljoin(DEVELOPER_BLOG_URL, href))
        except ValueError:
            return
        if link.scheme not in {"http", "https"} or link.hostname != _BLOG_HOST:
            return
        if article := _ARTICLE_PATH.fullmatch(link.path):
            slug = article[1]
            self.articles[slug] = f"{DEVELOPER_BLOG_URL}/{slug}"

    def handle_endtag(self, tag):
        if tag == "main":
            self._in_main = False
            self._navigation_depth = 0
        elif self._in_main and tag in _NAVIGATION and self._navigation_depth:
            self._navigation_depth -= 1


def parse_developer_blog(html: str) -> dict[str, str]:
    """Return article slugs and canonical URLs from the main listing."""
    parser = _BlogListing()
    parser.feed(html)
    parser.close()
    return parser.articles
