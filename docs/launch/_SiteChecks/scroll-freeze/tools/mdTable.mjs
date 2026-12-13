// Markdown rows: per test, scenario and mode, the range over the repeats
import fs from 'node:fs';
const want = process.argv.slice(2);
const rows = fs.readFileSync(new URL('./campaign-results.jsonl', import.meta.url), 'utf8').trim().split('\n').map((l) => JSON.parse(l))
  .filter((r) => r.scenario !== 'env' && r.scenario !== 'fatal' && (!want.length || want.includes(r.tag)));
const hidden = (r) => r.worstMs >= 985 && r.worstMs <= 1100;
const g = new Map();
for (const r of rows) {
  const k = [r.tag, r.scenario, r.mode, r.layers ?? ''].join('|');
  if (!g.has(k)) g.set(k, []);
  g.get(k).push(r);
}
const range = (xs) => {
  const v = xs.filter((x) => x != null && !Number.isNaN(x));
  if (!v.length) return '–';
  const lo = Math.round(Math.min(...v)), hi = Math.round(Math.max(...v));
  return lo === hi ? `${lo}` : `${lo}–${hi}`;
};
const NAMES = { rest: 'map at rest', clRest: 'Country list open', clDrag: 'drag Country list bar', ruDrag: 'drag Russia bar', clTrack: 'hold Country list track', clWheel: 'wheel Country list' };
console.log('| Test | What | Sea | Runs | Frames/s | Stalled ms | Worst frame ms | Graphics chip % (this browser) | Your Chrome % |');
console.log('| --- | --- | --- | --- | --- | --- | --- | --- | --- |');
for (const [k, rs] of g) {
  const [tag, sc, mode, layers] = k.split('|');
  const ok = rs.filter((r) => !r.error && !hidden(r));
  const bad = rs.length - ok.length;
  console.log(`| ${tag}${layers !== '' ? ` +${layers} layers` : ''} | ${NAMES[sc] || sc} | ${mode} | ${ok.length}${bad ? ` (+${bad} not counted)` : ''} | ${range(ok.map((r) => r.fps))} | ${range(ok.map((r) => r.stalledMs))} | ${range(ok.map((r) => r.worstMs))} | ${range(ok.map((r) => r.gpu?.mine))} | ${range(ok.map((r) => r.gpu?.userChrome))} |`);
}
