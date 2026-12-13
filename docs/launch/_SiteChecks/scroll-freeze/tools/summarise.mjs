// Summarises campaign-results.jsonl: one line per browser / site / plan / scenario / mode
// (and extra layers), with every repeat's value side by side.
import fs from 'node:fs';

const rows = fs
  .readFileSync(new URL('./campaign-results.jsonl', import.meta.url), 'utf8')
  .trim()
  .split('\n')
  .map((l) => JSON.parse(l))
  .filter((r) => r.scenario !== 'env' && r.scenario !== 'fatal')
  .map((r) => (r.worstMs >= 985 && r.worstMs <= 1100 ? { ...r, error: 'window hidden during the run (1 fps): not counted', fps: null, stalledMs: null } : r));
const groups = new Map();
for (const r of rows) {
  const k = [r.tag, r.scenario, r.mode, r.layers ?? ''].join(' | ');
  if (!groups.has(k)) groups.set(k, []);
  groups.get(k).push(r);
}
const list = (xs) => xs.map((x) => (x == null ? '–' : x)).join(' / ');
console.log('test | scenario | mode | layers || fps | stalled ms | worst frame ms | long tasks ms | scrolls | first scroll ms | slowest input ms | GPU mine % | GPU your Chrome % | errors');
for (const [k, rs] of groups) {
  rs.sort((a, b) => a.rep - b.rep);
  const errors = rs.filter((r) => r.error).map((r) => r.error);
  console.log(
    `${k} || ${list(rs.map((r) => r.fps))} | ${list(rs.map((r) => r.stalledMs))} | ${list(rs.map((r) => r.worstMs))} | ${list(rs.map((r) => r.longTaskMs))} | ${list(rs.map((r) => r.scrollEvents))} | ${list(rs.map((r) => r.firstScrollMs))} | ${list(rs.map((r) => r.slowestMoveMs))} | ${list(rs.map((r) => r.gpu?.mine))} | ${list(rs.map((r) => r.gpu?.userChrome))}${errors.length ? ' | ' + errors.join('; ') : ''}`,
  );
}
for (const r of fs.readFileSync(new URL('./campaign-results.jsonl', import.meta.url), 'utf8').trim().split('\n').map((l) => JSON.parse(l)).filter((r) => r.scenario === 'env' || r.scenario === 'fatal')) {
  console.log(`${r.browser} ${r.site} ${r.plan}: ${r.scenario} ${JSON.stringify(r.env || r.error)}`);
}
