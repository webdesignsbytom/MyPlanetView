// The shapes the postage stamps' scenes are drawn from (art/StampScene.jsx; pieces drawn from these in ScenePieces.jsx), as path data on the
// scenes' 52 × 60 canvas. Numbers are rounded to two places, so the paths stay short.

export const W = 52;
export const H = 60;

const n = (value) => Math.round(value * 100) / 100;

/** The point at `degrees` round (cx, cy), `radius` out, as "x y". */
export const point = (cx, cy, radius, degrees) => {
  const a = (degrees * Math.PI) / 180;
  return `${n(cx + radius * Math.cos(a))} ${n(cy + radius * Math.sin(a))}`;
};

/** A pine standing on (x, y), `h` tall: two tiers. */
export const tree = (x, y, h = 7) => {
  const s = h / 7;
  return `M${n(x)} ${n(y - 7 * s)} l${n(-2.4 * s)} ${n(3.6 * s)} h${n(1.3 * s)} l${n(-1.9 * s)} ${n(3.4 * s)} h${n(6 * s)} l${n(-1.9 * s)} ${n(-3.4 * s)} h${n(1.3 * s)} Z`;
};

/** A pine of three tiers standing on (x, y), `h` tall, and the snow on each tier's top. */
export const snowPine = (x, y, h) => {
  let pine = `M${n(x - 0.6)} ${n(y - h * 0.12)} h1.2 v${n(h * 0.12)} h-1.2 Z`;
  let snow = '';
  for (let i = 0; i < 3; i += 1) {
    const top = y - h + i * h * 0.27;
    const bottom = top + h * 0.42;
    const w = h * (0.15 + i * 0.08);
    const mid = top + (bottom - top) * 0.45;
    pine += ` M${n(x)} ${n(top)} L${n(x - w)} ${n(bottom)} H${n(x + w)} Z`;
    snow += ` M${n(x)} ${n(top)} L${n(x - w * 0.46)} ${n(mid)} L${n(x - w * 0.15)} ${n(mid - 0.5)} L${n(x)} ${n(mid + 0.3)} L${n(x + w * 0.15)} ${n(mid - 0.5)} L${n(x + w * 0.46)} ${n(mid)} Z`;
  }
  return { pine, snow: snow.trim() };
};

/** A four-pointed twinkle at (x, y), `s` from its middle to a point. */
export const sparkle = (x, y, s) => `M${x} ${n(y - s)} Q${x} ${y} ${n(x + s)} ${y} Q${x} ${y} ${x} ${n(y + s)} Q${x} ${y} ${n(x - s)} ${y} Q${x} ${y} ${x} ${n(y - s)} Z`;

/** Twinkles at `[x, y, size]` each. */
export const sparkles = (list) => list.map(([x, y, s]) => sparkle(x, y, s)).join(' ');

/** A sunburst: `count` rays from (cx, cy), every other wedge drawn. */
export const rays = (cx, cy, count, radius = 70) => {
  const step = 360 / count;
  return Array.from({ length: count }, (_, i) => `M${cx} ${cy} L${point(cx, cy, radius, i * step)} L${point(cx, cy, radius, i * step + step / 2)} Z`).join(' ');
};

/** The sea from `y` down: a rolling top `amp` high, a wave every `len`. */
export const waves = (y, amp, len) => {
  let d = `M-2 ${y}`;
  for (let x = -2; x < W + 2; x += len) d += ` q${n(len / 4)} ${-amp} ${n(len / 2)} 0 q${n(len / 4)} ${amp} ${n(len / 2)} 0`;
  return `${d} V${H} H-2 Z`;
};

/** A gull far off, its wings `s` wide each side: a line to stroke. */
export const gull = (x, y, s = 1) => `M${x} ${y} q${n(1.5 * s)} ${n(-1.5 * s)} ${n(3 * s)} 0 q${n(1.5 * s)} ${n(-1.5 * s)} ${n(3 * s)} 0`;

/** Upright stripes `width` wide, `gap` apart, over the whole canvas. */
export const stripes = (width, gap) => {
  let d = '';
  for (let x = 0; x < W; x += width + gap) d += `M${x} 0 h${width} v${H} h${-width} Z `;
  return d.trim();
};

/**
 * A faceted star: `points` tips `outer` out round (cx, cy) from `start` degrees, `inner` its
 * waist; each tip a light facet and a shaded one.
 */
export const facetStar = (cx, cy, points, outer, inner, start = -90) => {
  const step = 360 / points;
  return Array.from({ length: points }, (_, k) => {
    const angle = start + step * k;
    const tip = point(cx, cy, outer, angle);
    const before = point(cx, cy, inner, angle - step / 2);
    const after = point(cx, cy, inner, angle + step / 2);
    return { light: `M${cx} ${cy} L${before} L${tip} Z`, dark: `M${cx} ${cy} L${tip} L${after} Z` };
  });
};

/** A band of a rainbow between radius `outer` and `inner` round (cx, cy), the top half. */
export const arcBand = (cx, cy, outer, inner) =>
  `M${cx - outer} ${cy} A${outer} ${outer} 0 0 1 ${cx + outer} ${cy} H${cx + inner} A${inner} ${inner} 0 0 0 ${cx - inner} ${cy} Z`;

/** A little fish at (x, y) swimming left, `s` its size. */
export const fish = (x, y, s = 1) =>
  `M${x} ${y} q${n(3 * s)} ${n(-2 * s)} ${n(6 * s)} 0 l${n(2 * s)} ${n(-1.4 * s)} v${n(2.8 * s)} l${n(-2 * s)} ${n(-1.4 * s)} q${n(-3 * s)} ${n(2 * s)} ${n(-6 * s)} 0 Z`;
