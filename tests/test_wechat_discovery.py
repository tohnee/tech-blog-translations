import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import Mock, patch

import detect_new
import wechat_discovery as wx


KV = wx.ACCOUNTS["wechat-kvcache"]
SHORT = "https://mp.weixin.qq.com/s/4XROEhqiaCGlw6rcfs0gEQ"
LONG = f"http://mp.weixin.qq.com/s?__biz={KV.biz}&mid=51&idx=1&sn={'a' * 32}&chksm=abc#rd"
ARTICLE = f'''
<meta property="og:title" content="A &amp; B" />
var biz = "" || "{KV.biz}";
var user_name = "{KV.username}";
var mid = "51" || "";
var idx = "" || "1";
var ct = "1793783172";
'''
LINE = f"- 2026-11-04 [A & B](<{SHORT}>) <!-- 51:1 --> · 版本更新。"


def page(idx=1, count=1, more=False):
    row = dict(msgid="51", itemidx=str(idx), title="同一标题", create_time="1793783172",
               url=LONG.replace("idx=1", f"idx={idx}"))
    info = dict(username=KV.username, nickname=KV.name, title="Mooncake", article_count=str(count))
    return json.dumps(dict(base_resp=dict(ret=0), getalbum_resp=dict(
        base_info=info if idx == 1 else {}, article_list=[row] if more else row,
        continue_flag=str(int(more)))))


class WechatTests(unittest.TestCase):
    def test_cursor_singleton_last_page_and_same_message_different_index(self):
        fetch = Mock(side_effect=[page(count=2, more=True), page(2, 2)])
        count, items = wx.discover(KV, wx.read_index(KV, LINE), fetch)
        self.assertEqual(count, 2)
        self.assertEqual(["51:2"], [item["id"] for item in items])
        self.assertTrue(fetch.call_args.args[0].endswith("&begin_msgid=51&begin_itemidx=1"))

    def test_missing_or_repeated_pages_and_wrong_identity_fail_closed(self):
        for payload in [page(count=2), page().replace(KV.username, "other"),
                        page().replace(KV.biz, "xx"), page().replace("idx=1", "idx=2"),
                        page(count=2, more=True), "{}", "<html>changed</html>"]:
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                wx.discover(KV, (set(), set()), Mock(return_value=payload))

    def test_article_aliases_and_tracking_parameters(self):
        fetch = Mock(return_value=ARTICLE)
        count, items = wx.discover(KV, (set(), set()), fetch, [LONG, SHORT + "?token=secret"])
        self.assertEqual((1, "51:1", SHORT, "2026-11-04", "A & B"),
                         (count, *[items[0][k] for k in ("id", "url", "date", "title")]))
        fetch.assert_called_with(SHORT)
        self.assertEqual((1, []), wx.discover(KV, wx.read_index(KV, LINE), fetch, [LONG]))

    def test_metadata_only_entry_can_be_verified_by_new_share_link(self):
        entry = LINE.replace("版本更新。", "仅合集元数据。")
        self.assertEqual((1, []), wx.discover(KV, wx.read_index(KV, entry), Mock(return_value=page())))
        index = wx.read_index(KV, entry, verified_only=True)
        count, items = wx.discover(KV, index, Mock(return_value=ARTICLE), [SHORT])
        self.assertEqual((1, "51:1"), (count, items[0]["id"]))

    def test_picture_post_metadata_uses_window_assignments(self):
        body = f"""
        <meta property="og:title" content="图文消息" />
        window.cgiDataNew = {{ user_name: '{KV.username}' }};
        window.biz = '' || '{KV.biz}';
        window.mid = '' || '' || '51';
        window.idx = '' || '' || '1';
        window.ct = '1793783172' || '';
        """
        result = wx.read_article(KV, SHORT, Mock(return_value=body))
        self.assertEqual(("51:1", "图文消息"), (result["id"], result["title"]))

    def test_history_links_are_deduplicated_with_album(self):
        row = dict(id="51:1", title="同一标题", url=wx.article_url(LONG, KV)[0], date="2026-11-04")
        count, items = wx.discover(KV, (set(), set()), Mock(return_value=page()), history={"51:1": row})
        self.assertEqual((1, [row]), (count, items))
        no_album = wx.Account("example", KV.biz, KV.username, seeds=(SHORT,))
        with self.assertRaises(OSError):
            wx.discover(no_album, (set(), set()), Mock())
        self.assertEqual((1, [row]), wx.discover(no_album, (set(), set()), Mock(), history={"51:1": row}))

    def test_reject_foreign_links_or_accounts(self):
        fetch = Mock(return_value=ARTICLE)
        for url in [SHORT.replace(".com/", ".com.evil/"), LONG.replace("idx=1", "idx=1&idx=2"),
                    LONG.replace(KV.biz, "other")]:
            with self.assertRaises(ValueError):
                wx.read_article(KV, url, fetch)
        fetch.assert_not_called()
        with self.assertRaises(ValueError):
            wx.read_article(wx.ACCOUNTS["wechat-andy730"], SHORT, fetch)

    def test_only_unseen_titles_are_leads(self):
        body = "<title>Andy730 - 公众号</title>" + "".join(
            f'<span class="item_title"><span class="hide-content">{name}</span></span>'
            for name in ["A &amp; B", "B", "C", "C"])
        index = wx.read_index(KV, LINE + "\n- 待核实 · B")
        count, items = wx.andy_leads(body, index[1])
        self.assertEqual(3, count)
        self.assertEqual([dict(title="C", listing=wx.ANDY_LIST, needs_verification=True)], items)
        for bad in [body.replace("Andy730", "other"), body.replace("hide-content", "other", 1)]:
            with self.assertRaises(ValueError):
                wx.andy_leads(bad, set())

    def test_cli_uses_existing_four_states(self):
        for body, status in [(page(), "updated"), ("环境异常", "fetch_failed"),
                             ('{"base_resp":{"ret":-1}}', "fetch_failed"),
                             ("{}", "structure_error"), (page().replace("51", "2247483913"), "no_updates")]:
            out = io.StringIO()
            with (patch("sys.argv", ["detect_new.py", "--source", "wechat-kvcache"]),
                  patch.object(detect_new, "fetch", return_value=body), redirect_stdout(out)):
                detect_new.main()
            report = json.loads(out.getvalue())
            self.assertEqual(["wechat-kvcache"], list(report))
            self.assertEqual(status, report["wechat-kvcache"]["status"])

    def test_local_indexes_and_duplicates(self):
        for source, account in wx.ACCOUNTS.items():
            text = (detect_new.ROOT / "article-indexes" / f"{source}.md").read_text(encoding="utf-8")
            ids, _ = wx.read_index(account, text)
            self.assertTrue(ids)
        for text in ["", LINE + "\n" + LINE, LINE.replace("51:1", "bad")]:
            with self.assertRaises(ValueError):
                wx.read_index(KV, text)
