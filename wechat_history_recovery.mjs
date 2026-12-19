// Recovery of local checkpoints; this module performs no network requests.
const REPEAT = '分页仅返回重复条目，未判定历史扫描结束';
const LINK = '原文链接未核实：';

export function resumeCheckpoint(state) {
  if (state.stopReason?.startsWith(LINK)) {
    // The older scanner stopped an entire source at a single unresolved link.
    // Keep its failure evidence and retry via the normal, paced review path.
    state.previousResolutionStop = state.stopReason;
    delete state.stopReason;
    return true;
  }
  if (state.stopReason === REPEAT && !state.paginationRecoveryAttempt) {
    const pages = state.pages || [];
    const last = pages.at(-1);
    const previous = pages.at(-2);
    if (last?.returned > 0 && last.added === 0 && previous?.added > 0 &&
        pages.every((page, i) => page.offset === (i ? pages[i-1].offset + pages[i-1].returned : 0)) &&
        state.nextOffset === last.offset + last.returned) {
      // One overlapping boundary page is recoverable by advancing the verified
      // cursor. It is not evidence of exhaustion; still require two empty pages.
      state.paginationRecoveryAttempt = true;
      delete state.stopReason;
      return true;
    }
  }
  return false;
}

export function allowNextPage(state, added) {
  if (added > 0) {
    delete state.paginationRecoveryAttempt;
  } else if (state.stopReason === REPEAT) {
    resumeCheckpoint(state);
  }
}

export function canResolve(state, reviewId, now = Date.now()) {
  const failure = state.resolutionFailures?.[reviewId];
  return !failure || Date.parse(failure.retryAfter) <= now;
}

export function recordResolutionFailure(state, entry, response, feed, now = Date.now()) {
  const info = response?.review?.mpInfo;
  let reason;
  if (!info?.doc_url) reason = '微信读书未提供公开原文链接';
  else if (info.mp_name !== feed.account) reason = '微信读书返回的公众号名称与目标账号不一致';
  else if (response.reviewId && response.reviewId !== entry.reviewId) reason = '微信读书返回的记录 ID 不一致';
  else reason = '正式原文链接的公众号、消息 ID 或篇序未能核实';
  state.resolutionFailures ||= {};
  state.resolutionFailures[entry.reviewId] = {
    reason,
    attemptedAt: new Date(now).toISOString(),
    retryAfter: new Date(now + 12 * 3600000).toISOString(),
  };
  return reason;
}
