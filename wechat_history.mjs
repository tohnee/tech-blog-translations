// Local authenticated history discovery. Only WeRead receives the login session.
// Public links are resolved through WeRead and then archived by wechat_archive.py.
import { readFile, mkdir, open, unlink, rename, writeFile } from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import { resumeCheckpoint, allowNextPage, canResolve, recordResolutionFailure } from './wechat_history_recovery.mjs';

const root = path.dirname(fileURLToPath(import.meta.url));
const privateRoot = path.join(process.env.CODEX_HOME || path.join(os.homedir(), '.codex'), 'private', 'crawl-wechat-articles');
const historyRoot = path.join(root, 'out', 'wechat-history');
const library = path.join(root, 'out', 'tools', 'crawl-wechat-articles', 'skill', 'crawl-wechat-articles', 'scripts', 'lib', 'weread.mjs');
const { WeReadClient, mergePage, resolveReview } = await import(library);
const sources = JSON.parse(await readFile(path.join(root, 'wechat_sources.json'), 'utf8'));
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
const log = data => console.log(JSON.stringify(data));

async function readJSON(filename, fallback) {
  try { return JSON.parse(await readFile(filename, 'utf8')); }
  catch (error) { if (error.code === 'ENOENT') return fallback; throw error; }
}
async function saveJSON(filename, data) {
  await mkdir(path.dirname(filename), { recursive: true });
  const temporary = filename + '.tmp';
  await writeFile(temporary, JSON.stringify(data, null, 2) + '\n', { mode: 0o600 });
  await rename(temporary, filename);
}

function makeHistory(account) {
  const number = Buffer.from(account.biz, 'base64').toString('ascii');
  if (!/^\d+$/.test(number) || !account.username) throw new Error('公众号身份未核实');
  return {
    schemaVersion: 2, feed: { account: account.name, biz: account.biz, bookId: 'MP_WXS_' + number, seedURL: account.seeds[0] },
    articles: [], pages: [], nextOffset: 0, emptyChecks: 0, sourceExhausted: false, historyComplete: false,
  };
}

const args = process.argv.slice(2);
const selected = args.filter(arg => arg.startsWith('wechat-'));
if (selected.some(source => !sources[source])) throw new Error('未知公众号来源');
const keys = selected.length ? selected : Object.keys(sources);
const refresh = args.includes('--refresh');
const onlyOnePage = args.includes('--one-page');
const session = await readJSON(path.join(privateRoot, 'session.json'), null);
if (!session) throw new Error('需要本人扫码登录微信读书');
await mkdir(historyRoot, { recursive: true });
const lockPath = path.join(historyRoot, '.history-sync.lock');
let lock;
try {
  lock = await open(lockPath, 'wx', 0o600);
} catch (error) {
  if (error.code !== 'EEXIST') throw error;
  const previous = Number((await readFile(lockPath, 'utf8')).trim());
  if (!Number.isSafeInteger(previous) || previous <= 0) throw new Error('历史采集锁无法核验');
  let running = false;
  try {
    const command = execFileSync('ps', ['-p', String(previous), '-o', 'state=,command='], { encoding: 'utf8' }).trim();
    running = Boolean(command) && !command.startsWith('Z') && command.includes('wechat_history.mjs');
  } catch (failure) {
    if (failure.status !== 1) throw failure;
  }
  if (running) throw new Error('已有历史采集任务运行，请先确认其状态');
  // The sync coordinator owns a process lock. An absent old PID proves only
  // that its checkpoint lock is stale, never that an access error is cleared.
  await unlink(lockPath);
  lock = await open(lockPath, 'wx', 0o600);
}
await lock.writeFile(String(process.pid));
await lock.close();

try {
  const client = new WeReadClient(session);
  await client.initialize();
  const controlPath = path.join(historyRoot, 'control.json');
  const control = await readJSON(controlPath, { lastChapterAt: 0 });
  const jobs = [];
  for (const source of keys) {
    const account = sources[source];
    const dir = path.join(historyRoot, source);
    const statePath = path.join(dir, '历史目录.json');
    let state = await readJSON(statePath, makeHistory(account));
    if (state.feed.biz !== account.biz || state.feed.account !== account.name) throw new Error(source + ' 历史目录身份不一致');
    if (resumeCheckpoint(state)) {
      await saveJSON(statePath, state);
      log({ source, stage: 'checkpoint_retry', offset: state.nextOffset });
    }
    if (state.stopReason) {
      log({ source, status: 'needs_review', reason: state.stopReason });
      // Resolve the already verified page inventory even when further paging
      // is blocked by duplicate-only pages.
      if (!state.stopReason.startsWith('分页仅返回重复条目')) continue;
    }
    control.lastChapterAt = Math.max(control.lastChapterAt || 0, Date.parse(state.lastRequestedAt || '1970-01-01'));
    const resolvedPath = path.join(dir, 'resolved.json');
    const resolved = await readJSON(resolvedPath, {});
    jobs.push({ source, account, dir, statePath, resolvedPath, state, resolved,
                refreshDone: !state.sourceExhausted, refreshState: makeHistory(account),
                knownBeforeRefresh: new Set(state.articles.map(entry => entry.reviewId)), pageDone: false });
  }
  // Continue earlier jobs round-robin, so a large account cannot block all others.
  while (true) {
    let progress = false;
    for (const job of jobs) {
      const {source, state, dir, statePath, resolved, resolvedPath} = job;
      const shouldRefresh = refresh && state.sourceExhausted && !job.refreshDone && !state.stopReason;
      const shouldPage = !state.sourceExhausted && !state.stopReason && (!onlyOnePage || !job.pageDone);
      if (shouldRefresh || shouldPage) {
        await sleep(Math.max(0, 75000 - (Date.now() - control.lastChapterAt)));
        const pageState = shouldRefresh ? job.refreshState : state;
        // Persist request time before the request so an interrupted process still
        // observes the global history interval after restarting.
        control.lastChapterAt = Date.now();
        await saveJSON(controlPath, control);
        const response = await client.chapters(state.feed, pageState);
        const now = new Date().toISOString();
        if (shouldRefresh) {
          mergePage(pageState, response.data, state.feed, now);
          const ids = new Set(state.articles.map(entry => entry.reviewId));
          const entries = pageState.articles.filter(entry => !ids.has(entry.reviewId));
          state.articles.unshift(...entries);
          state.lastRefreshAt = now;
          const overlaps = response.data.some(entry => job.knownBeforeRefresh.has(entry.reviewId));
          job.refreshDone = overlaps || pageState.sourceExhausted || Boolean(pageState.stopReason);
          log({ source, stage: 'refresh', added: entries.length, total: state.articles.length });
        } else {
          const offset = state.nextOffset;
          const added = mergePage(state, response.data, state.feed, now);
          allowNextPage(state, added);
          await saveJSON(path.join(dir, 'history-pages', 'page-' + String(state.pages.length).padStart(4, '0') + '.json'),
                         { offset, requestedAt: now, data: response });
          job.pageDone = true;
          log({ source, stage: 'history_page', returned: response.data.length, added, total: state.articles.length, sourceExhausted: state.sourceExhausted });
        }
        await saveJSON(statePath, state);
        progress = true;
      }
      // Never infer WeChat URLs from review IDs. Resolve official links, preserving
      // provenance and the public-preview flag separately from downloaded bodies.
      const unresolved = state.articles.filter(entry => !(entry.reviewId in resolved) && canResolve(state, entry.reviewId));
      for (const entry of unresolved.slice(0, 25)) {
        let item;
        const response = await client.review(entry);
        try {
          item = resolveReview(response, entry, state.feed);
        } catch (error) {
          // Preserve the exact unresolved record; it remains an audit gap.
          // A metadata mismatch does not imply the remaining records are invalid.
          const reason = recordResolutionFailure(state, entry, response, state.feed);
          await saveJSON(statePath, state);
          log({ source, stage: 'record_needs_review', reviewId: entry.reviewId, reason });
          progress = true;
          continue;
        }
        resolved[entry.reviewId] = {
          title: item.title, url: item.url, articleKey: item.articleKey,
          date: item.date, payType: item.payType, urlVerified: true
        };
        await saveJSON(resolvedPath, resolved);
        if (state.resolutionFailures?.[entry.reviewId]) {
          delete state.resolutionFailures[entry.reviewId];
          await saveJSON(statePath, state);
        }
        if (Object.keys(resolved).length % 10 === 0) log({ source, stage: 'resolved', total: Object.keys(resolved).length });
        progress = true;
      }
    }
    if (!progress) break;
  }
  await unlink(path.join(historyRoot, 'last-error.json')).catch(error => {
    if (error.code !== 'ENOENT') throw error;
  });
  log({ stage: 'completed' });
} catch (error) {
  // Auth errors and service restrictions must remain visible for manual review.
  await saveJSON(path.join(historyRoot, 'last-error.json'), { at: new Date().toISOString(), detail: error.message,
    retryable: /timeout|timed out|fetch failed|network|ENOTFOUND|ECONNRESET/i.test(error.message) && !error.httpStatus });
  log({ stage: 'stopped' , error: error.message });
  process.exitCode = 1;
} finally {
  await unlink(lockPath);
}
