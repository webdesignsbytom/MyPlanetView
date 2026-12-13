// The animated sea in steps (13 Dec 2026, the user's wish, after the map panels' scroll
// freeze: docs/launch/_SiteChecks/Scroll-freeze-on-map-panels.md). Faded smoothly, the sea
// was drawn again on every frame the screen shows (144 a second on the user's laptop), which
// kept the graphics chip 40% to nearly 100% busy with the map at rest, and panels froze when
// anything else drew at the same time. Its two layers still fade on CSS's `ease` curve, but
// each part of the cycle is a staircase (CSS `linear()`) that moves only when the colour on
// screen moves by LEVELS_PER_STEP levels: about 5 changes a second, the same colours at the
// same moments, and nothing drawn in between (Chrome: 21% → under 1% on a plain page).
//
// `node scripts/generate-sea-steps.mjs` writes the keyframes into index.css (the sea-steps
// markers) from the sea colours there; this file is plain JavaScript so the script can import it.

// The cycle (as the old site's): 0–40% sea-mid fades in over the sea, 40–75% sea-deep over
// sea-mid, 75–100% sea-deep fades out (sea-mid gone under it at 75%)
export const SEA_CYCLE_S = 30;
const RISE_END = 0.4;
const DEEPEN_END = 0.75;

// How far the colour moves between steps: two levels (of 255) in its fastest channel, too
// little to see as a jump
export const LEVELS_PER_STEP = 2;

// CSS's `ease`, cubic-bezier(0.25, 0.1, 0.25, 1): the output for an input x, both 0–1
const bezier = (t, a, b) => 3 * (1 - t) ** 2 * t * a + 3 * (1 - t) * t ** 2 * b + t ** 3;
const solve = (target, f) => {
  let lo = 0;
  let hi = 1;
  for (let i = 0; i < 60; i += 1) {
    const mid = (lo + hi) / 2;
    if (f(mid) < target) lo = mid;
    else hi = mid;
  }
  return (lo + hi) / 2;
};
export function ease(x) {
  if (x <= 0) return 0;
  if (x >= 1) return 1;
  return bezier(
    solve(x, (t) => bezier(t, 0.25, 0.25)),
    0.1,
    1,
  );
}

// When (0–1) the eased curve reaches y
export const easeInverse = (y) => solve(y, ease);

// The n moments the staircase jumps: from (k-1)/n to k/n where the smooth curve passes half
// way between them, as rounding the smooth value would
export function jumpTimes(n) {
  return Array.from({ length: n }, (_, i) => easeInverse((i + 0.5) / n));
}

const percent = (x) => `${Math.round(x * 10000) / 100}%`;
const fraction = (v) => String(Math.round(v * 10000) / 10000);

// The eased curve in n steps, as a CSS timing function: each value held (two positions per
// stop) until the next jump
export function staircase(n) {
  if (!Number.isInteger(n) || n < 1) throw new Error(`A staircase needs a whole number of steps, not ${n}`);
  const times = jumpTimes(n);
  const stops = [`0 0% ${percent(times[0])}`];
  for (let k = 1; k < n; k += 1) stops.push(`${fraction(k / n)} ${percent(times[k - 1])} ${percent(times[k])}`);
  stops.push(`1 ${percent(times[n - 1])} 100%`);
  return `linear(${stops.join(', ')})`;
}

// A #rrggbb colour's three levels
export function levelsOf(hex) {
  const match = /^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(hex);
  if (!match) throw new Error(`Not a #rrggbb colour: ${hex}`);
  return match.slice(1).map((part) => parseInt(part, 16));
}

// The most any one channel moves between two colours
export function biggestChange(from, to) {
  const a = levelsOf(from);
  const b = levelsOf(to);
  return Math.max(...a.map((level, i) => Math.abs(level - b[i])));
}

// The steps each part of the cycle takes, enough for every sea given ({ sea, mid, deep }: one
// per style that sets them; the fastest decides)
export function seaSteps(seas) {
  const steps = (from, to) => Math.max(1, ...seas.map((s) => Math.ceil(biggestChange(s[from], s[to]) / LEVELS_PER_STEP)));
  return { rise: steps('sea', 'mid'), deepen: steps('mid', 'deep'), clear: steps('deep', 'sea') };
}

// How many times a cycle the sea changes
export const changesPerCycle = ({ rise, deepen, clear }) => rise + deepen + clear;

// The two layers' keyframes, each part with its staircase
export function seaKeyframes({ rise, deepen, clear }) {
  const at = (x) => `${Math.round(x * 100)}%`;
  return [
    '@keyframes ocean-mid {',
    '  0% {',
    '    opacity: 0;',
    `    animation-timing-function: ${staircase(rise)};`,
    '  }',
    `  ${at(RISE_END)} {`,
    '    opacity: 1;',
    '  }',
    `  ${at(DEEPEN_END)} {`,
    '    opacity: 1;',
    '    animation-timing-function: step-start;',
    '  }',
    '  100% {',
    '    opacity: 0;',
    '  }',
    '}',
    '',
    '@keyframes ocean-deep {',
    '  0% {',
    '    opacity: 0;',
    '  }',
    `  ${at(RISE_END)} {`,
    '    opacity: 0;',
    `    animation-timing-function: ${staircase(deepen)};`,
    '  }',
    `  ${at(DEEPEN_END)} {`,
    '    opacity: 1;',
    `    animation-timing-function: ${staircase(clear)};`,
    '  }',
    '  100% {',
    '    opacity: 0;',
    '  }',
    '}',
  ].join('\n');
}
