"""Discover English Google Blog articles without rendering the topic pages."""

from datetime import date, datetime
from html.parser import HTMLParser
import json
import re
from urllib.parse import urlsplit
from xml.etree import ElementTree

GOOGLE_SITEMAP_URL = "https://blog.google/en-us/sitemap.xml"
GEMINI_SECTIONS = {
    ("products", "gemini"),
    ("products", "bard"),
    ("products-and-platforms", "products", "gemini"),
    ("innovation-and-ai", "products", "gemini-app"),
    ("innovation-and-ai", "models-and-research", "gemini-models"),
}
AI_SECTIONS = {"infrastructure-and-cloud", "models-and-research", "products", "technology"}
LANDING_PAGE_TYPES = {"blogv2.collectiondetailpage", "blogv2.subcategorypage"}


class GoogleSitemapError(ValueError):
    """Google Blog does not provide usable discovery data."""


class XmlEntityError(ValueError):
    """The document is too large or declares a DTD or entities (entity-expansion risk)."""


def xml_root(body: str, max_chars: int = 64 * 1024 * 1024) -> ElementTree.Element:
    """Parse remote XML (feeds, sitemaps) after bounding its size and refusing any DTD.

    The standard parser expands internal entities without limit; feeds carry no DTD.
    sitemaps.org caps one sitemap file at 50 MB, so 64 MiB covers anything legitimate.
    """
    if len(body) > max_chars:
        raise XmlEntityError("XML 超过大小上限，已拒绝解析")
    upper = body.upper()
    if "<!DOCTYPE" in upper or "<!ENTITY" in upper:
        raise XmlEntityError("XML 含 DTD 或实体声明，已拒绝解析")
    return ElementTree.fromstring(body)


def publication_date(value: object) -> date | None:
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.strip()).date()
        except ValueError:
            pass
    return None


class ArticleDateParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.article_date: date | None = None
        self.meta_date: date | None = None
        self.is_landing_page = False
        self.in_json_ld = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "script":
            self.in_json_ld = attributes.get("type") == "application/ld+json"
        if tag == "meta":
            if attributes.get("property") == "article:published_time":
                self.meta_date = self.meta_date or publication_date(attributes.get("content"))
            elif attributes.get("name") == "content_type" and attributes.get("content") in LANDING_PAGE_TYPES:
                self.is_landing_page = True

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_json_ld = False

    def handle_data(self, data):
        if not self.in_json_ld or self.article_date:
            return
        try:
            payload = json.loads(data)
        except json.JSONDecodeError:
            return
        records = payload if isinstance(payload, list) else [payload]
        for record in records:
            if isinstance(record, dict) and record.get("@type") in ("NewsArticle", "BlogPosting", "Article"):
                self.article_date = publication_date(record.get("datePublished"))
                if self.article_date:
                    break


def parse_article_date(body: str) -> date | None:
    """Read the article publication date, or skip a known landing-page type."""
    parser = ArticleDateParser()
    parser.feed(body)
    parser.close()
    if parser.is_landing_page:
        return None
    published = parser.article_date or parser.meta_date
    if published is None:
        raise GoogleSitemapError("未找到有效的文章发布日期")
    return published


def parse_sitemap(body: str) -> list[tuple[str, date]]:
    try:
        root = xml_root(body)
    except ElementTree.ParseError as error:
        raise GoogleSitemapError(f"Sitemap XML 无法解析 ({error})") from error
    except XmlEntityError as error:
        raise GoogleSitemapError(str(error)) from error
    if root.tag.rsplit("}", 1)[-1] != "urlset":
        raise GoogleSitemapError("预期英文文章 Sitemap 的 urlset")

    entries = []
    for item in root.findall("./{*}url"):
        url = item.findtext("{*}loc", "").strip()
        modified = item.findtext("{*}lastmod", "").strip()
        try:
            parsed = urlsplit(url)
            last_modified = datetime.fromisoformat(modified).date()
        except ValueError:
            continue
        if parsed.scheme not in {"http", "https"} or parsed.netloc != "blog.google":
            continue
        entries.append((parsed._replace(scheme="https", query="", fragment="").geturl(), last_modified))
    if not entries:
        raise GoogleSitemapError("英文 Sitemap 未包含带有效 lastmod 的 Google Blog 链接")
    return entries


def recent_articles(
    entries: list[tuple[str, date]], source: str, *, since: date,
) -> dict[str, str]:
    records = [
        (tuple(urlsplit(url).path.strip("/").split("/")), url, modified)
        for url, modified in entries
    ]
    parents = {
        path[:depth] for path, _, _ in records
        for depth in range(1, len(path))
    }
    matched = []
    for path, url, modified in records:
        if not re.fullmatch(r"[A-Za-z0-9-]+", path[-1]):
            continue
        is_gemini = path[:-1] in GEMINI_SECTIONS
        if source == "deepmind":
            if path[:-1] == ("innovation-and-ai", "models-and-research", "google-deepmind") and path not in parents:
                matched.append((modified, url, path[-1]))
        elif source == "gemini":
            if is_gemini:
                matched.append((modified, url, path[-1]))
        elif (
            not is_gemini
            and path[0] == "innovation-and-ai"
            and (len(path) >= 4 or (len(path) == 3 and path[1] == "products"))
            and path[1] in AI_SECTIONS
            and path not in GEMINI_SECTIONS
            and path not in parents
        ):
            matched.append((modified, url, path[-1]))
    if not matched:
        raise GoogleSitemapError(f"英文 Sitemap 未找到 {source} 的文章路径")

    articles = {}
    for modified, url, slug in sorted(matched, key=lambda row: (-row[0].toordinal(), row[1])):
        if modified >= since:
            articles.setdefault(slug, url)
    return articles
