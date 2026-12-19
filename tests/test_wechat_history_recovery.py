import shutil
import subprocess
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
class HistoryRecoveryTests(unittest.TestCase):
    def test_duplicate_boundary_and_individual_unresolved_record(self):
        script = """
import assert from 'node:assert/strict';
import { resumeCheckpoint, allowNextPage, canResolve, recordResolutionFailure } from './wechat_history_recovery.mjs';
const repeated = '分页仅返回重复条目，未判定历史扫描结束';
const source = {pages: [{offset:0, returned:38, added:38}, {offset:38, returned:1, added:0}],
    nextOffset:39, sourceExhausted:false, stopReason:repeated};
assert.equal(resumeCheckpoint(source), true);
assert.equal(source.stopReason, undefined);
assert.equal(source.sourceExhausted, false);
assert.equal(source.nextOffset, 39);
source.stopReason = repeated;
assert.equal(resumeCheckpoint(source), false);
assert.equal(source.stopReason, repeated);
allowNextPage(source, 1);
assert.equal(source.paginationRecoveryAttempt, undefined);
const stopped = {stopReason:'原文链接未核实：原文账号 identity 不匹配或原文链接缺失'};
assert.equal(resumeCheckpoint(stopped), true);
const now = Date.now();
const reason = recordResolutionFailure(stopped, {reviewId:'article1'}, {review:{mpInfo:{mp_name:'other',doc_url:'https://mp.weixin.qq.com/s/test'}}}, {account:'target'}, now);
assert.match(reason, /名称与目标账号不一致/);
assert.equal(canResolve(stopped, 'article1', now), false);
assert.equal(canResolve(stopped, 'article2', now), true);
assert.equal(canResolve(stopped, 'article1', now + 12*3600000), true);
"""
        subprocess.run(["node", "--input-type=module", "-e", script], cwd=ROOT, check=True,
                       capture_output=True, text=True, timeout=10)
