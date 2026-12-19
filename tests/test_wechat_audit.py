import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import wechat_audit as audit
import wechat_discovery as wx


class HistoryAuditTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name)
        patcher = patch.object(audit, "OUT", self.out)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.account = wx.Account("测试账号", "MzY5MjM0MTcxMg==", "gh_test")
        self.key = "wechat-test"
        self.history_dir = self.out / "wechat-history" / self.key / "history-pages"
        self.history_dir.mkdir(parents=True)

    def test_history_requires_all_pages_and_resolutions(self):
        records = [{"reviewId": "r1"}, {"reviewId": "r2"}]
        pages = [{"offset": 0, "returned": 2}, {"offset": 2, "returned": 0}, {"offset": 2, "returned": 0}]
        for number, page in enumerate(pages, 1):
            (self.history_dir / f"page-{number:04}.json").write_text(json.dumps({
                "offset": page["offset"], "data": {"data": records if number == 1 else []}
            }))
        state = {"feed": {"account": self.account.name, "biz": self.account.biz},
                 "articles": records, "pages": pages, "nextOffset": 2, "sourceExhausted": True}
        _, problems = audit.check_history(self.key, self.account, state, {"r1": {}})
        self.assertTrue(any("1 条历史记录" in p for p in problems))
        _, problems = audit.check_history(self.key, self.account, state, {"r1": {}, "r2": {}})
        self.assertEqual([], problems)
        state["sourceExhausted"] = False
        _, problems = audit.check_history(self.key, self.account, state, {"r1": {}, "r2": {}})
        self.assertTrue(any("空页" in p for p in problems))

    def test_body_header_and_identity_must_match(self):
        url = f"https://mp.weixin.qq.com/s?__biz={self.account.biz}&mid=51&idx=1&sn={'a' * 32}"
        p = self.out / "51-1.md"
        p.write_text(f"# 标题\n\n测试账号 · 2026-12-19\n\n原文：{url}\n\n正文内容")
        self.assertTrue(audit.body_valid(p, self.key, self.account, "51:1", {}, {}))
        self.assertFalse(audit.body_valid(p, self.key, self.account, "51:2", {}, {}))
        p.write_text(f"# 标题\n\n测试账号 · 2026-12-19\n\n原文：{url}\n\n")
        self.assertFalse(audit.body_valid(p, self.key, self.account, "51:1", {}, {}))
