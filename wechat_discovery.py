"""微信公众号公开合集、微信原文和独立的标题线索。仅返回元数据。"""
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from html import unescape
import json
import re
from urllib.parse import parse_qs, urlsplit


@dataclass(frozen=True)
class Account:
    name: str
    biz: str
    username: str
    albums: tuple = ()


ACCOUNTS = {
    "wechat-infinigence": Account("无问芯穹", "MzkyNjYwMTAxNg==", "gh_354db64c950e", (
        ("无穹Tech", "3830043333204606977"),
        ("产品速递", "3822766674285920256"),
        ("无穹生态", "3822724548625924096"),
        ("无穹资讯", "3822755278731051008"),
    )),
    "wechat-kvcache": Account("KVCache.AI", "MzY5MjM0MTcxMg==", "gh_4a7de64c2599", (
        ("Mooncake", "4557697977343033351"),
    )),
    "wechat-andy730": Account("Andy730", "Mzg3MDY0OTQ0NA==", "gh_f1c6adaeaf6b"),
}
ANDY_LIST = "https://www.jintiankansha.me/column/SZa7lGats4"
SHANGHAI = timezone(timedelta(hours=8))


def article_url(url, account):
    """仅保留公开分享参数。短链接的身份需由原文页核对。"""
    parsed = urlsplit(unescape(url))
    if parsed.scheme not in ("https", "http") or parsed.netloc != "mp.weixin.qq.com":
        raise ValueError("非微信原文域名")
    if re.fullmatch(r"/s/[\w-]{22}", parsed.path, re.ASCII):
        return "https://mp.weixin.qq.com" + parsed.path, None
    params = parse_qs(parsed.query, keep_blank_values=True)
    fields = {"__biz": re.escape(account.biz), "mid": "[1-9][0-9]*", "idx": "[1-9][0-9]*",
              "sn": "[a-f0-9]{32}"}
    if "chksm" in params:
        fields["chksm"] = "[a-f0-9]+"
    if parsed.path != "/s" or any(
        len(params.get(k, [])) != 1 or not re.fullmatch(pattern, params[k][0])
        for k, pattern in fields.items()
    ):
        raise ValueError(f"{account.name} 微信链接账号或参数异常")
    query = "&".join(f"{k}={params[k][0]}" for k in fields)
    return "https://mp.weixin.qq.com/s?" + query, f"{params['mid'][0]}:{params['idx'][0]}"


def check_access(body):
    if 'property="og:title"' not in body and any(
        marker in body for marker in ("环境异常", "完成验证后即可继续访问", "wappoc_appmsgcaptcha")
    ):
        raise OSError("微信要求验证，未取得公开内容")


def publication_date(timestamp):
    if not re.fullmatch("[0-9]{10}", str(timestamp)):
        raise ValueError("微信时间戳异常")
    return datetime.fromtimestamp(int(timestamp), SHANGHAI).date().isoformat()


def read_album(account, title, album_id, fetch):
    base = ("https://mp.weixin.qq.com/mp/appmsgalbum?action=getalbum"
            f"&__biz={account.biz}&album_id={album_id}&count=20&f=json")
    cursor = ""
    articles = {}
    while True:
        body = fetch(base + cursor)
        check_access(body)
        try:
            data = json.loads(body)
            if str(data["base_resp"]["ret"]) != "0":
                raise OSError(f"{title} 微信接口返回错误 {data['base_resp']['ret']}")
            page = data["getalbum_resp"]
            if not cursor:
                info = page["base_info"]
                if (info["username"], info["nickname"], info["title"]) != (account.username, account.name, title):
                    raise ValueError("合集或账号不匹配")
                expected = int(info["article_count"])
            # 微信在尾页仅一条时可能省略数组层。
            rows = page["article_list"]
            if isinstance(rows, dict):
                rows = [rows]
            if not isinstance(rows, list) or not rows:
                raise ValueError("缺少文章列表")
            for row in rows:
                url, key = article_url(row["url"], account)
                name = unescape(row["title"]).strip()
                if not name or key != f"{row['msgid']}:{row['itemidx']}" or key in articles:
                    raise ValueError("条目缺失、标识不符或分页重复")
                articles[key] = dict(id=key, title=name, url=url, album=title,
                                     date=publication_date(row["create_time"]))
            flag = str(page["continue_flag"])
            if flag == "0" and len(articles) == expected:
                return articles
            if flag != "1" or len(articles) >= expected:
                raise ValueError(f"分页异常，已读 {len(articles)}，声明 {expected}")
            cursor = f"&begin_msgid={rows[-1]['msgid']}&begin_itemidx={rows[-1]['itemidx']}"
        except (KeyError, TypeError, AttributeError, ValueError) as exc:
            raise ValueError(f"微信合集 {title} 结构异常 ({exc})") from exc


def read_article(account, url, fetch):
    url, expected = article_url(url, account)
    body = fetch(url)
    check_access(body)

    def field(name):
        match = re.search(r'var ' + name + r'\s*=\s*(?:""\s*\|\|\s*)?"([^"]+)"', body)
        if not match:
            raise ValueError(f"原文缺少 {name}")
        return match[1]

    if field("biz") != account.biz or field("user_name") != account.username:
        raise ValueError(f"原文账号与 {account.name} 不符")
    key = f"{field('mid')}:{field('idx')}"
    title = re.search(r'<meta property="og:title" content="([^"]+)"', body)
    if not title or not re.fullmatch(r"[1-9]\d*:[1-9]\d*", key) or (expected and key != expected):
        raise ValueError("原文标题或文章标识异常")
    return dict(id=key, title=unescape(title[1]).strip(), url=url, date=publication_date(field("ct")))


def read_index(account, text, *, verified_only=False):
    ids, titles, pending, urls = set(), set(), set(), set()
    for line in text.splitlines():
        if line.startswith("- 待核实 · "):
            titles.add(line.removeprefix("- 待核实 · ").strip())
        elif line.startswith("- "):
            row = re.fullmatch(r"- \d{4}-\d\d-\d\d \[(.+?)\]\(<([^>]+)>\) <!-- (\d+:\d+) --> · (.+)", line)
            if not row:
                raise ValueError("无法识别的微信索引条目")
            date.fromisoformat(line[2:12])
            title, url, key, note = row.groups()
            if note.startswith("仅合集元数据"):
                pending.add(key)
            clean, link_key = article_url(url, account)
            if url != clean or (link_key and link_key != key) or key in ids or url in urls:
                raise ValueError(f"索引链接异常或标识重复 {key}")
            urls.add(url)
            ids.add(key)
            titles.add(title)
    if not ids:
        raise ValueError("微信索引无已核实记录")
    return (ids - pending if verified_only else ids), titles


def andy_leads(body, known):
    if not re.search(r"<title>\s*Andy730 - 公众号", body):
        raise ValueError("Andy730 标题线索页账号不匹配")
    items = re.findall(r'<span class="item_title">\s*<span class="hide-content">([^<]+)</span>', body)
    titles = list(dict.fromkeys(unescape(t).strip() for t in items))
    if not titles or "" in titles or len(items) != body.count('class="item_title"'):
        raise ValueError("Andy730 标题列表为空或结构变化")
    return len(titles), [dict(title=t, listing=ANDY_LIST, needs_verification=True)
                         for t in titles if t not in known]


def discover(account, index, fetch, urls=()):
    ids, titles = index
    articles = {}
    if urls:
        for url in urls:
            article = read_article(account, url, fetch)
            articles[article["id"]] = article
    elif account.albums:
        for title, album_id in account.albums:
            articles.update(read_album(account, title, album_id, fetch))
    else:
        return andy_leads(fetch(ANDY_LIST), titles)
    return len(articles), [article for key, article in articles.items() if key not in ids]
