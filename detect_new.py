#!/usr/bin/env python3
"""检测已接入的来源，输出逐来源的发现状态与候选条目。"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from email.utils import parsedate_to_datetime
from functools import cache
from html.parser import HTMLParser
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.parse import parse_qs, urljoin, urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree

import wechat_discovery as wechat
from developer_blog_discovery import DEVELOPER_BLOG_URL, parse_developer_blog
from google_blog_discovery import (
    GOOGLE_SITEMAP_URL,
    GoogleSitemapError,
    XmlEntityError,
    parse_article_date,
    parse_sitemap,
    recent_articles,
    xml_root,
)

ROOT = Path(__file__).resolve().parent
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"}
NETWORK_ERRORS = (OSError, HTTPException, subprocess.SubprocessError)
PROXY_CANDIDATES = (
    ("socks5", "127.0.0.1:10808"),
    ("http", "127.0.0.1:7890"),
)


class FetchError(RuntimeError):
    pass


class StructureError(ValueError):
    pass


class ArchiveError(ValueError):
    pass


def validate_url(url):
    parsed = urlsplit(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError(f"scheme not allowed: {url}")
    host = (parsed.hostname or "").lower()
    if not host or host in ("localhost", "127.0.0.1", "0.0.0.0", "::1") or host.startswith(("192.168.", "10.", "172.16.")):
        raise ValueError(f"host not allowed: {url}")


def fetch(url, retries=3, delay=2.0):
    validate_url(url)
    for attempt in range(retries):
        try:
            with urlopen(Request(url, headers=UA), timeout=45) as response:
                return response.read().decode("utf-8", "replace")
        except NETWORK_ERRORS as error:
            if attempt == retries - 1:
                raise FetchError(f"{url}: {error}") from error
            time.sleep(delay)


def proxy_fetch(url, use_http1=True):
    validate_url(url)
    errors = []
    for kind, address in PROXY_CANDIDATES:
        cmd = ["curl", "--fail", "-sSL", "--compressed", "--max-time", "90", "-A", UA["User-Agent"]]
        cmd += ["--socks5-hostname", address] if kind == "socks5" else ["-x", f"http://{address}"]
        if use_http1:
            cmd.append("--http1.1")
        try:
            response = subprocess.run([*cmd, url], capture_output=True, text=True, timeout=120)
        except NETWORK_ERRORS as error:
            errors.append(f"{kind} {address}: {error}")
        else:
            if response.returncode == 0:
                return response.stdout
            errors.append(f"{kind} {address}: {response.stderr.strip() or response.returncode}")
    raise FetchError(f"{url}: {' | '.join(errors)}")


class Hrefs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.urls.extend(value for name, value in attrs if name == "href" and value)


class HeadingHrefs(Hrefs):
    """Collect anchors that wrap a heading or sit inside one."""

    _HEADINGS = {"h2", "h3", "h4"}

    def __init__(self):
        super().__init__()
        self._heading_depth = 0
        self._anchor_href = None

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self._anchor_href = dict(attrs).get("href")
            if self._heading_depth and self._anchor_href:
                self.urls.append(self._anchor_href)
        elif tag in self._HEADINGS:
            self._heading_depth += 1
            if self._anchor_href:
                self.urls.append(self._anchor_href)

    def handle_endtag(self, tag):
        if tag == "a":
            self._anchor_href = None
        elif tag in self._HEADINGS and self._heading_depth:
            self._heading_depth -= 1


def require_records(records, url, expected):
    if not records:
        raise StructureError(f"{url}: 未找到预期的{expected}")
    return records


def match_urls(urls, base, pattern):
    matches = {}
    for url in urls:
        try:
            parsed = urlsplit(urljoin(base, url))
        except ValueError:
            continue
        canonical = parsed._replace(query="", fragment="").geturl()
        match = re.fullmatch(pattern, canonical)
        if match:
            matches.setdefault(match[1], canonical)
    return matches


def html_urls(body, url, pattern):
    parser = Hrefs()
    parser.feed(body)
    return match_urls(parser.urls, url, pattern)


def html_listing(url, pattern, **fetch_options):
    return require_records(html_urls(fetch(url, **fetch_options), url, pattern), url, "文章链接")


def xml_document(url, **fetch_options):
    body = fetch(url, **fetch_options)
    try:
        root = xml_root(body)
    except ElementTree.ParseError as error:
        raise StructureError(f"{url}: XML 无法解析 ({error})") from error
    except XmlEntityError as error:
        raise StructureError(f"{url}: {error}") from error

    kind = root.tag.rsplit("}", 1)[-1] if isinstance(root.tag, str) else ""
    return root, kind


def rss_items(url, **fetch_options):
    root, kind = xml_document(url, **fetch_options)
    if kind != "rss":
        raise StructureError(f"{url}: 预期 RSS，收到 <{kind}>")
    return root.findall("./{*}channel/{*}item")


def xml_urls(url, **fetch_options):
    root, kind = xml_document(url, **fetch_options)
    if kind == "urlset":
        urls = [node.text for node in root.findall("./{*}url/{*}loc")]
    elif kind == "rss":
        urls = [node.text for node in root.findall("./{*}channel/{*}item/{*}link")]
    elif kind == "feed":
        urls = [node.get("href") for node in root.findall("./{*}entry/{*}link")
                if node.get("rel") in (None, "alternate")]
    else:
        raise StructureError(f"{url}: 预期 sitemap、RSS 或 Atom，收到 <{kind}>")
    return [value.strip() for value in urls if value and value.strip()]


def xml_listing(url, pattern, **fetch_options):
    return require_records(match_urls(xml_urls(url, **fetch_options), url, pattern), url, "文章链接")


def parse_json(body, url):
    try:
        return json.loads(body)
    except json.JSONDecodeError as error:
        raise StructureError(f"{url}: JSON 无法解析 ({error.msg})") from error


def json_response(url):
    return parse_json(fetch(url, retries=2), url)


def github_response(url):
    """Use existing GitHub CLI authentication, with a public API fallback."""
    target = urlsplit(url)
    if target.scheme != "https" or target.netloc != "api.github.com":
        raise ValueError("github_response requires https://api.github.com")
    endpoint = target.path + (f"?{target.query}" if target.query else "")
    environment = os.environ.copy()
    environment["GH_PROMPT_DISABLED"] = "1"
    environment.pop("GH_DEBUG", None)
    environment.pop("DEBUG", None)
    try:
        result = subprocess.run(
            ["gh", "api", "--hostname", "github.com", endpoint],
            capture_output=True, encoding="utf-8", errors="replace", timeout=45, env=environment,
        )
    except FileNotFoundError:
        return json_response(url)
    except subprocess.TimeoutExpired:
        raise FetchError(f"{url}: GitHub CLI 请求超时") from None
    except (OSError, subprocess.SubprocessError):
        raise FetchError(f"{url}: 无法运行 GitHub CLI") from None
    if result.returncode == 4:  # gh reports that authentication is required.
        return json_response(url)
    if result.returncode:
        # Command output can contain sensitive diagnostics. Only report a status code or exit code.
        status = re.search(r"\bHTTP ([45][0-9]{2})\b", result.stderr)
        detail = f"HTTP {status[1]}" if status else f"退出码 {result.returncode}"
        if status and (status[1] == "429" or status[1] == "403" and "rate limit" in result.stderr.lower()):
            detail += "，API 限流"
        raise FetchError(f"{url}: GitHub CLI 请求失败 ({detail})")
    return parse_json(result.stdout, url)


def json_rows(rows, url, *fields):
    if not isinstance(rows, list) or any(
        not isinstance(row, dict) or any(
            not isinstance(row.get(field), str) or not row[field].strip() for field in fields
        ) for row in rows
    ):
        raise StructureError(f"{url}: 预期列表记录包含字符串字段 {', '.join(fields)}")
    return rows


def cdx_rows(url, host, path_prefix, *, timestamps=False):
    body = proxy_fetch(url)
    rows = []
    for line in body.splitlines():
        columns = line.split()
        if not columns:
            continue
        if len(columns) != (2 if timestamps else 1):
            raise StructureError(f"{url}: CDX 行的列数异常")
        try:
            parsed = urlsplit(columns[0])
        except ValueError as error:
            raise StructureError(f"{url}: CDX URL 格式异常") from error
        if (parsed.scheme not in ("http", "https")
                or (parsed.hostname or "").removeprefix("www.") != host
                or not parsed.path.startswith(path_prefix)):
            raise StructureError(f"{url}: CDX 返回了非预期的文章 URL")
        stamp = columns[1] if timestamps else ""
        if timestamps and not re.fullmatch(r"\d{14}", stamp):
            raise StructureError(f"{url}: CDX 时间戳格式异常")
        rows.append((parsed.path.rstrip("/").rsplit("/", 1)[-1], stamp))
    return require_records(rows, url, "CDX 记录")


def archive_metadata(path):
    if not path.is_file():
        return []
    try:
        rows = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(rows, list) or any(
            not isinstance(row, dict) or not isinstance(row.get("slug"), str) or not row["slug"]
            for row in rows
        ):
            raise ValueError("预期包含 slug 字符串的元数据列表")
        return rows
    except (OSError, ValueError) as error:
        raise ArchiveError(f"{path}: {error}") from error


def archived(source, *, use_meta=True, recursive=False):
    directory = ROOT / f"{source}-articles"
    have = {row["slug"] for row in archive_metadata(directory / "meta.json")} if use_meta else set()
    files = directory.rglob("*.md") if recursive else (
        path for group in (directory, directory / "posts", directory / "papers") for path in group.glob("*.md")
    )
    have.update(path.stem for path in files if path.name not in {"README.md", "INDEX.md", "_PROGRESS.md"})
    return have


def latest_archive_date(source):
    path = ROOT / f"{source}-articles" / "meta.json"
    dates = []
    for row in archive_metadata(path):
        if isinstance(value := row.get("date"), str):
            try:
                dates.append(date.fromisoformat(value[:10]))
            except ValueError:
                continue
    return max(dates, default=date.min)


def public_brief_urls():
    # These indexes contain original Chinese summaries for articles whose
    # republication rights have not been verified.
    urls = set()
    for name in ("vllm-public-briefs.md", "ai-vendor-public-briefs.md"):
        path = ROOT / "article-indexes" / name
        if path.is_file():
            for url in re.findall(r"https://[^\s)>]+", path.read_text(encoding="utf-8")):
                parsed = urlsplit(url)
                urls.add((parsed.netloc.lower(), parsed.path.rstrip("/")))
    return urls


PUBLIC_BRIEF_HOSTS = {
    "vllm": {"vllm.ai"},
    "openai": {"openai.com"},
    "deepmind": {"blog.google"},
    "thinkingmachines": {"thinkingmachines.ai"},
}


def discovered_links(source, records, **archive_options):
    have = archived(source, **archive_options)
    briefs = public_brief_urls()
    return len(records), [
        (slug, url) for slug, url in records.items()
        if slug not in have and (urlsplit(url).netloc.lower(), urlsplit(url).path.rstrip("/")) not in briefs
    ]


def discovered_slugs(source, slugs, **archive_options):
    have = archived(source, **archive_options)
    hosts = PUBLIC_BRIEF_HOSTS.get(source, set())
    briefed = {
        path.rsplit("/", 1)[-1]
        for host, path in public_brief_urls()
        if host in hosts
    }
    return len(slugs), sorted(set(slugs) - have - briefed)


SGLANG_EXCLUDE = {
    "2023-03-30-vicuna", "2023-05-03-arena", "2023-05-10-leaderboard",
    "2023-05-25-leaderboard", "2023-06-09-api-server", "2023-06-22-leaderboard",
    "2023-06-29-longchat", "2023-07-20-dataset", "2023-10-30-toxicchat",
    "2023-11-14-llm-decontaminator", "2023-11-15-slora", "2023-11-21-lookahead-decoding",
    "2023-12-07-leaderboard", "2024-03-01-policy", "2024-04-19-arena-hard",
    "2024-05-02-kaggle-competition", "2024-05-08-llama3", "2024-05-17-category-hard",
    "2024-06-27-multimodal", "2024-07-01-routellm", "2024-08-28-style-control",
    "2024-09-13-redteam-arena", "2024-09-20-arena-new-site",
    "2025-11-23-fellowship-apply", "2026-06-08-lmsys-phd-fellowship",
}


def sglang():
    url = "https://lmsys.org/blog/"
    body = fetch(url)
    slug = r"(\d{4}-\d{2}-\d{2}-[a-zA-Z0-9-]+)"
    found = set(re.findall(r'"slug"\s*:\s*"' + slug + '"', body.replace(r'\"', '"')))
    found.update(html_urls(body, url, r"https://(?:www\.)?lmsys\.org/blog/" + slug + r"/?"))
    require_records(found, url, "文章 slug")
    have = archived("sglang") | SGLANG_EXCLUDE
    return len(found), [(item, url + item) for item in sorted(found - have)]


SLUG = r"([a-zA-Z0-9-]+)"
GOOGLE_SOURCES = ("deepmind", "gemini", "google-blog")


def load_google_sitemap():
    return parse_sitemap(fetch(GOOGLE_SITEMAP_URL, retries=2))


def google_article_path(url):
    if not isinstance(url, str):
        return None
    try:
        parsed = urlsplit(url)
    except ValueError:
        return None
    if parsed.scheme in {"http", "https"} and parsed.netloc == "blog.google":
        return parsed.path.rstrip("/")
    return None


def archived_google_paths():
    return {
        path for source in GOOGLE_SOURCES
        for row in archive_metadata(ROOT / f"{source}-articles" / "meta.json")
        if (path := google_article_path(row.get("url"))) is not None
    }


def google_article_date(url):
    try:
        try:
            body = fetch(url, retries=2)
        except FetchError:
            body = proxy_fetch(url)
        return parse_article_date(body)
    except GoogleSitemapError as error:
        raise StructureError(f"{url}: {error}") from error


def google_blog(source, sitemap):
    since = latest_archive_date(source)
    try:
        records = recent_articles(sitemap(), source, since=since)
    except GoogleSitemapError as error:
        raise StructureError(f"{GOOGLE_SITEMAP_URL}: {error}") from error
    count, candidates = discovered_links(source, records)
    known_paths = archived_google_paths()
    unchecked = [(slug, url) for slug, url in candidates if google_article_path(url) not in known_paths]
    if not unchecked:
        return count, []

    # lastmod narrows the lookup; only the article's publication date can confirm freshness.
    with ThreadPoolExecutor(max_workers=4) as pool:
        dates = pool.map(google_article_date, (url for _, url in unchecked))
        return count, [
            article for article, published in zip(unchecked, dates)
            if published is not None and published >= since
        ]


def deepmind():
    url = "https://deepmind.google/blog/"
    try:
        records = html_listing(
            url, r"https://(?:deepmind\.google/blog/|blog\.google/(?:[a-z0-9-]+/)*google-deepmind/)" + SLUG + r"/?",
        )
    except (FetchError, StructureError):
        # Official article paths have migrated to Google Blog. Its XML sitemap
        # survives the now client-rendered DeepMind topic listing.
        return google_blog("deepmind", cache(load_google_sitemap))
    count, candidates = discovered_links("deepmind", records)
    known_paths = archived_google_paths()
    return count, [article for article in candidates if google_article_path(article[1]) not in known_paths]


def openai():
    url = "https://openai.com/news/rss.xml"
    pattern = r"https://(?:www\.)?openai\.com/index/([a-z0-9][a-z0-9-]*)/?"
    # Keep the previous discovery window, now measured by publication date.
    since = date(2026, 9, 1)
    matched = False
    records = {}
    for item in rss_items(url, retries=2):
        paths = match_urls([item.findtext("{*}link", "").strip()], url, pattern)
        slug = next(iter(paths), None)
        if slug in (None, "index"):
            continue
        matched = True
        try:
            published = parsedate_to_datetime(item.findtext("{*}pubDate", "").strip()).date()
        except (ValueError, OverflowError) as error:
            raise StructureError(f"{url}: 文章 {slug} 缺少有效的发布日期") from error
        if published >= since:
            records[slug] = f"https://openai.com/index/{slug}/"
    require_records(matched, url, "OpenAI 文章记录")
    return discovered_links("openai", records)


def openai_dev():
    records = require_records(parse_developer_blog(fetch(DEVELOPER_BLOG_URL)), DEVELOPER_BLOG_URL, "文章链接")
    return discovered_links("openai-dev", records, use_meta=False)


ANTHROPIC_ENGINEERING_URL = "https://www.anthropic.com/engineering"
_FLIGHT_CHUNK = re.compile(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)')


def anthropic_engineering_records(body):
    """Engineering-team articles from the data embedded in the /engineering listing.

    The listing is rendered client-side from Next.js flight chunks. Each article record
    names its teams in cardTeams; only records tagged Engineering belong to this source.
    Anthropic moved the blog from /engineering/<slug> to /research/<slug>, so records
    point at /research/ (the old URLs still 308-redirect there).
    """
    chunks = []
    for match in _FLIGHT_CHUNK.finditer(body):
        try:
            chunks.append(json.loads(f'"{match.group(1)}"'))
        except ValueError:
            continue
    text = "\n".join(chunks)
    team_list = re.compile(r'"cardTeams":\[(.*?)\]')
    current_slug = re.compile(r'"slug":\{"_type":"slug","current":"([A-Za-z0-9_-]+)"\}')
    records = {}
    starts = [match.start() for match in re.finditer(r'"articleType":"', text)]
    for start, stop in zip(starts, starts[1:] + [len(text)]):
        span = text[start:stop]
        teams, slug = team_list.search(span), current_slug.search(span)
        if teams and slug and '"title":"Engineering"' in teams.group(1):
            records.setdefault(slug.group(1), f"https://www.anthropic.com/research/{slug.group(1)}")
    return records


def claudecode():
    url = "https://www.anthropic.com/news"
    # Category links share /news/<slug> with articles. Only article titles are headings.
    parser = HeadingHrefs()
    parser.feed(fetch(url))
    parser.close()
    pattern = r"https://(?:www\.)?anthropic\.com/news/" + SLUG + r"/?"
    records = require_records(match_urls(parser.urls, url, pattern), url, "文章标题链接")
    # The engineering blog is a separate listing whose articles live under /research/.
    records.update(require_records(
        anthropic_engineering_records(fetch(ANTHROPIC_ENGINEERING_URL)), ANTHROPIC_ENGINEERING_URL, "工程博客文章记录"))
    return discovered_links("claudecode", records)


def lilianweng():
    url = "https://api.github.com/repos/lilianweng/lilianweng.github.io/contents/posts"
    rows = json_rows(github_response(url), url, "name")
    items = {row["name"] for row in rows if re.match(r"^\d{4}-\d{2}-\d{2}-", row["name"])}
    require_records(items, url, "带日期的文章目录")
    return discovered_slugs("lilianweng", items)


def sujianlin():
    url = "https://kexue.fm/feed"
    article_path = r"https?://(?:www\.)?(?:kexue\.fm|spaces\.ac\.cn)/archives/([0-9]+)(?:\.html)?/?"
    items = {}
    time.sleep(3)
    for item in rss_items(url, retries=1):
        paths = match_urls([item.findtext("{*}link", "").strip()], url, article_path)
        article_id = next(iter(paths), None)
        if article_id is None:
            continue
        title = item.findtext("{*}title", "").strip()
        if not title:
            raise StructureError(f"{url}: 文章 {article_id} 缺少标题")
        items.setdefault(article_id, title)
    require_records(items, url, "科学空间文章链接")
    try:
        index = (ROOT / "sujianlin-articles/INDEX.md").read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise ArchiveError(str(error)) from error
    have = set(re.findall(article_path + r"(?=[?#)>\s]|$)", index))
    return len(items), [(f"https://kexue.fm/archives/{item}", title) for item, title in items.items() if item not in have][:15]


def qwen():
    url = "https://qwen.ai/research/rss"
    names = set()
    for href in xml_urls(url, retries=2):
        try:
            item = urlsplit(urljoin(url, href))
        except ValueError:
            continue
        if item.scheme not in {"http", "https"} or item.netloc != "qwen.ai":
            continue
        if item.path.rstrip("/") == "/blog":
            ids = parse_qs(item.query).get("id", [])
            slug = ids[0] if len(ids) == 1 else ""
        else:
            match = re.fullmatch(r"/blog/([^/]+)/?", item.path)
            slug = match[1] if match else ""
        if re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", slug):
            names.add(slug)
    require_records(names, url, "Qwen 研究文章链接")
    return discovered_slugs("qwen", names)


def zhipu():
    url = "https://huggingface.co/api/models?author=zai-org&limit=200"
    try:
        payload = json_response(url)
    except FetchError:
        payload = parse_json(proxy_fetch(url), url)
    rows = json_rows(payload, url, "modelId")
    names = {row["modelId"].rsplit("/", 1)[-1] for row in rows}
    have = {slug.lower() for slug in archived("zhipu")}
    candidates = [
        name for name in sorted(names)
        if re.match(r"^GLM-[5-9]", name, re.I)
        and not re.search(r"[-_](fp8|bf16|int8|int4|awq|gptq)$", name, re.I)
        and f"hf-{name.lower().replace('.', '-')}" not in have
    ]
    return len(names), candidates


AUXILIARY_REPO = re.compile(
    r"awesome|\.github|benchmark|bench|gebench|eval|lmms|demo|training|skills|docs|site|web|homepage|blog|"
    r"examples|tutorial|comfyui|discord|resources|cookbook|scripts?|utils?$|hub$|agents?$", re.I
)


def recent(format_string):
    return time.strftime(format_string, time.gmtime(time.time() - 7 * 86400))


def vendor_repos(source, org, prefix=None):
    url = f"https://api.github.com/orgs/{org}/repos?type=public&per_page=100&sort=pushed"
    rows = json_rows(github_response(url), url, "name", "created_at")
    if any(type(row.get("private")) is not bool for row in rows):
        raise StructureError(f"{url}: 仓库公开状态字段异常")
    rows = [row for row in rows if not row["private"] and row.get("visibility", "public") == "public"]
    if any(not re.fullmatch(r"\d{4}-\d{2}-\d{2}T.*", row["created_at"]) for row in rows):
        raise StructureError(f"{url}: 仓库创建日期格式异常")
    cutoff = recent("%Y-%m-%d")
    have = {slug.lower() for slug in archived(source)}
    names = {
        row["name"] for row in rows
        if row["name"].lower() not in have and not AUXILIARY_REPO.search(row["name"])
        and row["created_at"][:10] >= cutoff and (prefix is None or row["name"].startswith(prefix))
    }
    return len(rows), sorted(names)


def xai():
    slugs = set()
    for host in ("spacexsi.com", "grok.com"):
        url = f"https://{host}/sitemap.xml"
        pattern = rf"https://{re.escape(host)}/news/([a-z0-9][a-z0-9.-]*)/?"
        try:
            root, kind = xml_document(url, retries=2)
        except FetchError:
            records = supplementary_sitemap(url, pattern, allow_index=True)
        else:
            if kind == "urlset":
                urls = [node.text for node in root.findall("./{*}url/{*}loc") if node.text]
                records = require_records(match_urls(urls, url, pattern), url, "文章链接")
            elif kind == "sitemapindex":
                records = supplementary_sitemap(url, pattern, allow_index=True, initial_root=root)
            else:
                raise StructureError(f"{url}: 预期 sitemap，收到 <{kind}>")
        slugs.update(records)
    return discovered_slugs("xai", slugs)


def meta_ai():
    url = "https://web.archive.org/cdx/search/cdx?url=ai.meta.com%2Fblog%2F*&output=text&fl=original,timestamp&collapse=urlkey&filter=statuscode:200&filter=mimetype:text/html&limit=2000"
    rows = cdx_rows(url, "ai.meta.com", "/blog/", timestamps=True)
    articles = [(item, stamp) for item, stamp in rows if re.fullmatch(r"[a-z0-9][a-z0-9-]{4,}", item)]
    require_records(articles, url, "Meta AI 文章 slug")
    cutoff = recent("%Y%m%d000000")
    _, candidates = discovered_slugs(
        "meta-ai", {item for item, stamp in articles if stamp >= cutoff and not re.search(r"-\d{8,}$", item)}
    )
    return len({item for item, _ in articles}), candidates


def semianalysis():
    url = "https://newsletter.semianalysis.com/api/v1/archive?sort=new&limit=24"
    body = json_response(url)
    rows = json_rows(body.get("posts") if isinstance(body, dict) else body, url, "slug")
    return discovered_slugs("semianalysis", {row["slug"] for row in rows})


def haoailab():
    records = html_listing(
        "https://haoailab.com/blogs/", r"https://(?:www\.)?haoailab\.com/blogs/(?!index/?$)" + SLUG + r"/?",
    )
    have = archived("haoailab")
    if "rsibox" in have:
        have.add("rsipod")  # The source renamed the archived RS I/O box article.
    return len(records), sorted(records.keys() - have)


def run_detectors(detectors):
    result = {}
    for source, discover in detectors.items():
        entry = {"checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 "observed_count": None, "candidates": []}
        try:
            count, candidates = discover()
        except StructureError as error:
            entry.update(status="structure_error", detail=str(error))
        except ArchiveError as error:
            entry.update(status="fetch_failed", phase="archive", detail=str(error))
        except (FetchError, *NETWORK_ERRORS) as error:
            entry.update(status="fetch_failed", phase="fetch", detail=str(error))
        else:
            entry.update(status="updated" if candidates else "no_updates",
                         observed_count=count, candidates=candidates)
        result[source] = entry
    if "deepmind" in result and "google-blog" in result and result["google-blog"]["status"] == "updated":
        deepmind_paths = {
            path for _, url in result["deepmind"]["candidates"]
            if (path := google_article_path(url)) is not None
        }
        entry = result["google-blog"]
        entry["candidates"] = [
            article for article in entry["candidates"] if google_article_path(article[1]) not in deepmind_paths
        ]
        if not entry["candidates"]:
            entry["status"] = "no_updates"
    return result


def legacy_detectors():
    google_sitemap = cache(load_google_sitemap)
    return {
        "vllm": lambda: discovered_links(
            "vllm", html_listing("https://vllm.ai/blog/", r"https://(?:(?:www\.)?vllm\.ai/blog/|blog\.vllm\.ai/)" + SLUG + r"/?")
        ),
        "sglang": sglang,
        "deepmind": deepmind,
        "gemini": lambda: google_blog("gemini", google_sitemap),
        "google-blog": lambda: google_blog("google-blog", google_sitemap),
        "claudecode": claudecode,
        "lilianweng": lilianweng,
        "raschka": lambda: discovered_links(
            "sebastianraschka", xml_listing(
                "https://sebastianraschka.com/sitemap.xml",
                r"https://(?:www\.)?sebastianraschka\.com/(?:blog|articles)/\d{4}/([a-zA-Z0-9_-]+)\.html",
            ), recursive=True,
        ),
        "openai": openai,
        "claude-blog": lambda: discovered_links(
            "claude-blog", xml_listing(
                "https://claude.com/sitemap.xml", r"https://(?:www\.)?claude\.com/(?:blog|resources/articles)/" + SLUG + r"/?"
            ), use_meta=False,
        ),
        "openai-dev": openai_dev,
        "sujianlin": sujianlin,
    }


def vendor_detectors():
    return {
        "qwen": qwen,
        "deepseek": lambda: discovered_slugs(
            "deepseek", xml_listing("https://api-docs.deepseek.com/sitemap.xml", r"https://api-docs\.deepseek\.com/news/" + SLUG + r"/?", retries=2)
        ),
        "thinkingmachines": lambda: discovered_slugs(
            "thinkingmachines", xml_listing("https://thinkingmachines.ai/sitemap.xml", r"https://thinkingmachines\.ai/blog/" + SLUG + r"/?", retries=2)
        ),
        "minimax": lambda: discovered_slugs(
            "minimax", html_listing("https://minimax.io/blog", r"https://(?:www\.)?minimax\.io/blog/" + SLUG + r"/?", retries=2)
        ),
        "zhipu": zhipu,
        "xiaomi": lambda: vendor_repos("xiaomi", "XiaomiMiMo", "MiMo"),
        "stepfun": lambda: vendor_repos("stepfun", "stepfun-ai", "Step"),
        "ling": lambda: vendor_repos("ling", "inclusionAI"),
        "xai": xai,
        "meta-ai": meta_ai,
        "microsoft": lambda: discovered_slugs(
            "microsoft", html_listing("https://microsoft.ai/blog/", r"https://(?:www\.)?microsoft\.ai/(?:news|blog)/" + SLUG + r"/?")
        ),
        "haoailab": haoailab,
        "semianalysis": semianalysis,
    }


def supplementary_fetch(url):
    """Read public catalogs using the existing proxy fallback when needed."""
    try:
        return fetch(url, retries=1)
    except FetchError:
        return proxy_fetch(url)


def indexed_article_paths(index_file):
    path = ROOT / index_file
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise ArchiveError(f"{index_file}: {error}") from error
    return {urlsplit(url).path.rstrip("/") for url in re.findall(r"https?://[^>\s)]+", text)}


def indexed_catalog(records, index_file):
    existing = indexed_article_paths(index_file)
    return len(records), [(slug, url) for slug, url in records.items() if urlsplit(url).path.rstrip("/") not in existing]


def supplementary_sitemap(url, pattern, allow_index=False, initial_root=None):
    pending = [(url, 0)]
    visited = set()
    urls = []
    origin = urlsplit(url)
    while pending:
        current, depth = pending.pop()
        if current in visited:
            continue
        if depth > 3 or len(visited) >= 32:
            raise StructureError(f"{url}: sitemap 索引超过遍历上限")
        visited.add(current)
        try:
            root = initial_root if current == url and initial_root is not None else xml_root(supplementary_fetch(current))
        except ElementTree.ParseError as error:
            raise StructureError(f"{current}: sitemap 结构异常") from error
        except XmlEntityError as error:
            raise StructureError(f"{current}: {error}") from error
        kind = root.tag.rsplit("}", 1)[-1]
        if kind == "urlset":
            urls.extend(node.text for node in root.findall("./{*}url/{*}loc") if node.text)
        elif kind == "sitemapindex" and allow_index:
            children = [node.text.strip() for node in root.findall("./{*}sitemap/{*}loc") if node.text]
            if not children:
                raise StructureError(f"{current}: sitemap 索引为空")
            for child in children:
                parsed = urlsplit(child)
                if parsed.scheme != "https" or parsed.netloc != origin.netloc or parsed.fragment:
                    raise StructureError(f"{current}: sitemap 子入口来源异常")
                pending.append((child, depth + 1))
        else:
            raise StructureError(f"{current}: 预期 urlset")
    return require_records(match_urls(urls, url, pattern), url, "文章链接")


def openrouter_catalog():
    blog = supplementary_sitemap(
        "https://openrouter.ai/sitemaps/blog.xml",
        r"https://openrouter\.ai/blog/((?:announcements|tutorials|insights|case-studies)/[a-zA-Z0-9_-]+)/?",
    )
    newsletter = "https://openrouter.ai/data/newsletter"
    letters = require_records(html_urls(supplementary_fetch(newsletter), newsletter,
                             r"https://openrouter\.ai/data/newsletter/([a-zA-Z0-9_-]+)/?"),
                             newsletter, "通讯链接")
    records = {"blog/" + k: v for k, v in blog.items()}
    records.update({"newsletter/" + k: v for k, v in letters.items()})
    data_url = "https://openrouter.ai/data/"
    reports = require_records(html_urls(supplementary_fetch(data_url), data_url,
                              r"https://openrouter\.ai/state-of-ai/(20[0-9]{2})/?"),
                              data_url, "State of AI 报告链接")
    records.update({"state-of-ai/" + k: v for k, v in reports.items()})
    return indexed_catalog(records, "article-indexes/openrouter.md")


def huggingface_catalog():
    url = "https://raw.githubusercontent.com/huggingface/blog/main/_blog.yml"
    text = supplementary_fetch(url)
    rows = re.findall(r"^-[ \t]+local:[ \t]+([A-Za-z0-9_-]+)[ \t]*$", text, re.M)
    if not rows or len(rows) != len(set(rows)) or len(rows) != len(re.findall(r"^-[ \t]+local:", text, re.M)):
        raise StructureError(f"{url}: 官方发布清单结构异常")
    records = {slug: f"https://huggingface.co/blog/{slug}" for slug in rows}
    org = "https://huggingface.co/huggingface"
    articles = require_records(html_urls(supplementary_fetch(org), org,
                               r"https://huggingface\.co/blog/huggingface/([a-zA-Z0-9_-]+)/?"),
                               org, "官方组织文章链接")
    records.update({"huggingface/" + k: v for k, v in articles.items()})
    return indexed_catalog(records, "article-indexes/hugging-face.md")


def additional_detectors():
    return {
        "openrouter": openrouter_catalog,
        "hugging-face": huggingface_catalog,
        "artificial-analysis": lambda: indexed_catalog(
            supplementary_sitemap("https://artificialanalysis.ai/sitemap.xml",
                                  r"https://artificialanalysis\.ai/articles/([a-zA-Z0-9_-]+)/?"),
            "article-indexes/artificial-analysis.md"),
        "locsic": lambda: indexed_catalog(
            supplementary_sitemap("https://locsic.com/sitemap.xml",
                                  r"https://locsic\.com/thinking/((?![0-9]+/?$)[a-zA-Z0-9_-]+)/?"),
            "locsic-articles/README.md"),
    }


def detect():
    return run_detectors(legacy_detectors())


def detect_vendors():
    return run_detectors(vendor_detectors())


def detect_wechat(source, urls=()):
    account = wechat.ACCOUNTS[source]
    try:
        text = (ROOT / "article-indexes" / f"{source}.md").read_text(encoding="utf-8")
        index = wechat.read_index(account, text, verified_only=bool(urls), allow_empty=bool(account.seeds))
    except (OSError, ValueError) as error:
        raise ArchiveError(f"{source}: {error}") from error
    try:
        return wechat.discover(account, index, fetch, urls, history=wechat.history_snapshot(ROOT, source, account) if not urls else None)
    except (ValueError, KeyError, TypeError) as error:
        raise StructureError(str(error)) from error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--legacy", action="store_true", help="仅检测基础来源")
    group.add_argument("--vendors", action="store_true", help="仅检测厂商及产业来源")
    group.add_argument("--additional", action="store_true", help="仅检测额外官网目录")
    group.add_argument("--wechat", action="store_true", help="仅检测微信公众号合集和标题线索")
    parser.add_argument("--wechat-url", action="append", help="仅核对指定公众号的微信原文，可重复传入")
    parser.add_argument("--legacy-output", action="store_true", help="沿用候选数组或 ERROR 字符串的输出格式")
    legacy = legacy_detectors()
    vendors = vendor_detectors()
    additional = additional_detectors()
    parser.add_argument("--source", action="append", choices=[*legacy, *vendors, *additional, *wechat.ACCOUNTS],
                        help="仅检测指定来源，可重复传入")
    args = parser.parse_args()
    accounts = {key: lambda key=key: detect_wechat(key, args.wechat_url) for key in wechat.ACCOUNTS}
    if args.wechat_url and (not args.source or len(args.source) != 1 or args.source[0] not in accounts):
        parser.error("--wechat-url 需要通过 --source 指定一个公众号")
    if args.source:
        available = legacy | vendors | additional | accounts
        if args.legacy:
            available = legacy
        elif args.vendors:
            available = vendors
        elif args.wechat:
            available = accounts
        elif args.additional:
            available = additional
        outside = set(args.source) - available.keys()
        if outside:
            parser.error("来源不在所选分组中: " + ", ".join(sorted(outside)))
        report = run_detectors({key: available[key] for key in args.source})
    else:
        report = detect() if not (args.vendors or args.wechat or args.additional) else {}
        if not (args.legacy or args.wechat or args.additional):
            report.update(detect_vendors())
        if not (args.legacy or args.vendors or args.wechat):
            report.update(run_detectors(additional))
        if not (args.legacy or args.vendors or args.additional):
            report.update(run_detectors(accounts))
    for source in accounts.keys() & report.keys():
        account = wechat.ACCOUNTS[source]
        scope = wechat.discovery_scope(account)
        if not args.wechat_url:
            try:
                if wechat.history_snapshot(ROOT, source, account):
                    scope += "；本机近期微信读书历史快照"
            except (ValueError, KeyError, OSError):
                pass
        report[source]["scope"] = "指定微信原文" if args.wechat_url else scope
    if args.legacy_output:
        report = {
            source: entry["candidates"] if entry["status"] in {"updated", "no_updates"}
            else f"ERROR: {entry['status']}: {entry['detail']}"
            for source, entry in report.items()
        }
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
