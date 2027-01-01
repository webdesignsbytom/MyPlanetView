// The continents' shapes for the travel pages (26 Dec 2026, the user's wish: /travel shows a card
// per continent, drawn from the site's own map, and each continent's page its shape large): each
// continent's land, from the map's country shapes (utils/map/countryShapes.js, the same Robinson
// map) and the map's continents (utils/map/countries.js, where Russia is Europe's and Turkey
// Asia's), framed on the continent itself (a box of latitude and longitude, so Europe's frame
// ends at the Urals with Russia running on past its edge, and Oceania's at the 180° line), each
// outline thinned to what shows at a card's size, the points whole map units, islets too small to
// see left out. Antarctica, a strip along the map's foot, is drawn as seen from above the South
// Pole instead (Greenwich up, the peninsula to the upper left), its map points turned back into
// latitude and longitude (positionFromMap). The shapes are 700 KB of code; these are a few dozen,
// drawn in the page itself, so a continent's picture is never a download.
//
//   node scripts/generate-continent-shapes.mjs          writes src/utils/countries/continentShapes.generated.js
//   node scripts/generate-continent-shapes.mjs --check  fails if it is out of date
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { COUNTRY_SHAPES } from '../src/utils/map/countryShapes.js';
import { COUNTRY_BY_CODE } from '../src/utils/map/countries.js';
import { positionFromMap, projectToMap } from '../src/utils/map/projection.js';
import { CONTINENT_SLUGS } from '../src/utils/countries/continents.js';

const OUT = fileURLToPath(new URL('../src/utils/countries/continentShapes.generated.js', import.meta.url));

// Each continent's frame, in degrees: north, south, west, east
const FRAMES = {
  africa: [38, -35.5, -26, 64],
  antarctica: [-60, -90, -180, 180],
  asia: [56, -11.5, 25, 150],
  europe: [72, 34, -25, 60],
  'north-america': [84, 7, -170, -12],
  oceania: [10, -48, 110, 180],
  'south-america': [13, -56, -82, -34],
};
// How far a thinned outline may stray, and the smallest islet kept, as parts of the frame's size
const TOLERANCE = 1 / 500;
const SMALLEST = 1 / 80;
// Room round the land, as a part of the frame's size
const PAD = 0.02;

// A piece's rings ("M x y x y … Z", one or more): their points
function ringsOf(piece) {
  return piece
    .split('M')
    .map((part) => part.replace(/Z/g, '').trim())
    .filter(Boolean)
    .map((part) => {
      const numbers = part.split(/[\s,]+/).map(Number);
      const points = [];
      for (let i = 0; i + 1 < numbers.length; i += 2) points.push([numbers[i], numbers[i + 1]]);
      return points;
    });
}

const boxOf = (points) => {
  const xs = points.map(([x]) => x);
  const ys = points.map(([, y]) => y);
  return { left: Math.min(...xs), right: Math.max(...xs), top: Math.min(...ys), bottom: Math.max(...ys) };
};
const overlaps = (a, b) => a.left <= b.right && a.right >= b.left && a.top <= b.bottom && a.bottom >= b.top;

// The frame's box on the map: its edges walked a degree at a time (the meridians curve)
function frameBox([north, south, west, east]) {
  const points = [];
  for (let lat = south; lat <= north; lat += 1) points.push([lat, west], [lat, east]);
  for (let lng = west; lng <= east; lng += 1) points.push([north, lng], [south, lng]);
  points.push([north, east], [south, east]);
  return boxOf(points.map(([lat, lng]) => projectToMap(lat, lng)).filter(Boolean).map(({ x, y }) => [x, y]));
}

// Douglas–Peucker: the fewest points within `tolerance` of the ring
function thin(points, tolerance) {
  if (points.length < 4) return points;
  const keep = new Uint8Array(points.length);
  keep[0] = 1;
  keep[points.length - 1] = 1;
  const stack = [[0, points.length - 1]];
  while (stack.length) {
    const [first, last] = stack.pop();
    const [ax, ay] = points[first];
    const [bx, by] = points[last];
    const length = Math.hypot(bx - ax, by - ay) || 1;
    let far = 0;
    let at = -1;
    for (let i = first + 1; i < last; i += 1) {
      const [px, py] = points[i];
      const away = Math.abs((bx - ax) * (ay - py) - (ax - px) * (by - ay)) / length;
      if (away > far) {
        far = away;
        at = i;
      }
    }
    if (far > tolerance && at > 0) {
      keep[at] = 1;
      stack.push([first, at], [at, last]);
    }
  }
  return points.filter((_, i) => keep[i]);
}

// Antarctica's map points as seen from above the South Pole: ten units a degree from the pole,
// Greenwich straight up. A point past the map's edge or pole line is pulled back onto it
const POLAR_SCALE = 10;
function fromAbove([x, y]) {
  const at = positionFromMap(Math.min(Math.max(x, 0.01), 1999.99), Math.min(y, 1020.5)) ?? positionFromMap(Math.min(Math.max(x, 1), 1999), Math.min(y, 1020));
  if (!at) throw new Error(`Antarctica's point ${x} ${y} is off the map`);
  const r = (90 + at.latitude) * POLAR_SCALE;
  const angle = (at.longitude * Math.PI) / 180;
  return [r * Math.sin(angle), -r * Math.cos(angle)];
}

// A ring as path words: its first point, then each step from the one before ("M12 30l3-2 …z"),
// in whole units
function drawRing(points) {
  const whole = points.map(([x, y]) => [Math.round(x), Math.round(y)]);
  const show = (n) => String(n);
  const steps = [];
  for (let i = 1; i < whole.length; i += 1) {
    const dx = whole[i][0] - whole[i - 1][0];
    const dy = whole[i][1] - whole[i - 1][1];
    if (dx || dy) steps.push(`${show(dx)}${dy < 0 ? '' : ' '}${show(dy)}`);
  }
  if (steps.length < 2) return '';
  const joined = steps.reduce((words, step) => words + (step.startsWith('-') ? '' : ' ') + step, '').trim();
  return `M${show(whole[0][0])} ${show(whole[0][1])}l${joined}z`;
}

const CONTINENT_OF = Object.fromEntries(Object.entries(CONTINENT_SLUGS).map(([continent, slug]) => [slug, continent]));

function continentShape(slug) {
  const frame = frameBox(FRAMES[slug]);
  const rings = [];
  for (const [code, pieces] of Object.entries(COUNTRY_SHAPES)) {
    if (COUNTRY_BY_CODE[code]?.continent !== CONTINENT_OF[slug]) continue;
    for (const piece of pieces) for (const points of ringsOf(piece)) if (overlaps(boxOf(points), frame)) rings.push(points);
  }
  if (slug === 'antarctica') rings.splice(0, rings.length, ...rings.map((points) => points.map(fromAbove)));
  // The land's box inside the frame, then the sizes the thinning goes by
  const land = rings.map(boxOf).reduce((a, b) => ({
    left: Math.min(a.left, b.left),
    right: Math.max(a.right, b.right),
    top: Math.min(a.top, b.top),
    bottom: Math.max(a.bottom, b.bottom),
  }));
  const box =
    slug === 'antarctica'
      ? land
      : {
          left: Math.max(land.left, frame.left),
          right: Math.min(land.right, frame.right),
          top: Math.max(land.top, frame.top),
          bottom: Math.min(land.bottom, frame.bottom),
        };
  const size = Math.max(box.right - box.left, box.bottom - box.top);
  const tolerance = size * TOLERANCE;
  const d = rings
    .filter((points) => {
      const { left, right, top, bottom } = boxOf(points);
      return Math.max(right - left, bottom - top) >= size * SMALLEST;
    })
    .map((points) => drawRing(thin(points, tolerance)))
    .filter(Boolean)
    .join('');
  const pad = size * PAD;
  const round = (n) => Math.round(n * 10) / 10;
  const viewBox = [box.left - pad, box.top - pad, box.right - box.left + 2 * pad, box.bottom - box.top + 2 * pad].map(round).join(' ');
  // The edge each shape is drawn with, in map units, which closes the hairlines left between
  // neighbours thinned apart
  return { viewBox, d, edge: round(tolerance * 1.6) };
}

const shapes = Object.fromEntries(Object.keys(FRAMES).map((slug) => [slug, continentShape(slug)]));
const text = [
  '// The continents\' shapes for the travel pages: generated by scripts/generate-continent-shapes.mjs',
  "// from the map's country shapes. Don't edit by hand: re-run the script.",
  '// slug → { viewBox, d, edge }: the frame on the map, the land as one path, the edge to draw it with',
  `export const CONTINENT_SHAPES = ${JSON.stringify(shapes, null, 2).replace(/"([a-z]+)":/g, '$1:')};`,
  '',
].join('\n');

if (process.argv.includes('--check')) {
  let current = '';
  try {
    current = readFileSync(OUT, 'utf8');
  } catch {
    // missing: out of date
  }
  if (current !== text) {
    console.error('❌ src/utils/countries/continentShapes.generated.js is out of date: run node scripts/generate-continent-shapes.mjs');
    process.exit(1);
  }
  console.log('✅ The continents\' shapes are up to date');
} else {
  writeFileSync(OUT, text);
  for (const [slug, shape] of Object.entries(shapes)) console.log(`${slug}: ${(shape.d.length / 1024).toFixed(1)} KB, ${shape.viewBox}`);
}
