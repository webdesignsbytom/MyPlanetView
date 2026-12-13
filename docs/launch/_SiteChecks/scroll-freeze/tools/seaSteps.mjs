// The sea's fade as a staircase: the same eased curve (CSS `ease`), but changing only in
// whole steps, so the browser draws a new frame only when the colour moves.
const P1X = 0.25, P1Y = 0.1, P2X = 0.25, P2Y = 1;
const bez = (t, a, b) => 3 * (1 - t) ** 2 * t * a + 3 * (1 - t) * t ** 2 * b + t ** 3;
export function ease(x) {
  let lo = 0, hi = 1;
  for (let i = 0; i < 60; i++) {
    const mid = (lo + hi) / 2;
    if (bez(mid, P1X, P2X) < x) lo = mid;
    else hi = mid;
  }
  return bez((lo + hi) / 2, P1Y, P2Y);
}
// The time (0–1) at which the eased curve reaches `y`
export function easeInverse(y) {
  let lo = 0, hi = 1;
  for (let i = 0; i < 60; i++) {
    const mid = (lo + hi) / 2;
    if (ease(mid) < y) lo = mid;
    else hi = mid;
  }
  return (lo + hi) / 2;
}
// Jump times for n steps: the value moves from (k-1)/n to k/n where the smooth curve passes
// half way between them, as rounding the smooth value would.
export function jumpTimes(n) {
  return Array.from({ length: n }, (_, i) => easeInverse((i + 0.5) / n));
}
const pct = (x) => `${Math.round(x * 10000) / 100}%`;
const num = (v) => String(Math.round(v * 10000) / 10000);
export function staircase(n) {
  const t = jumpTimes(n);
  const stops = [`0 0% ${pct(t[0])}`];
  for (let k = 1; k < n; k++) stops.push(`${num(k / n)} ${pct(t[k - 1])} ${pct(t[k])}`);
  stops.push(`1 ${pct(t[n - 1])} 100%`);
  return `linear(${stops.join(', ')})`;
}
// The World map's colours: biggest channel change per part, two levels a step
export const STEPS = { rise: 36, deepen: 46, clear: 65 };
export function maxSlope() {
  let m = 0;
  for (let i = 0; i < 1000; i++) m = Math.max(m, (ease((i + 1) / 1000) - ease(i / 1000)) * 1000);
  return m;
}
if (process.argv[1]?.endsWith('seaSteps.mjs')) {
  console.log('max slope', maxSlope().toFixed(3));
  for (const [k, n] of Object.entries(STEPS)) console.log(k, n, staircase(n).length, 'chars');
  console.log(staircase(5));
}
