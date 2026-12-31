// The home page's faint world behind its top (components/home/HomeHero.jsx; 24 Dec 2026, the
// user's pick from the hero lab): the land as two small pictures the page lays its own
// colours through (styles/home.css .home-world-land and .home-world-edges, CSS masks), one the
// land filled, one every country's edge. Made from the map's country shapes (utils/map/
// countryShapes.js, the same Robinson map) without Antarctica, simplified for a background: each
// outline thinned to what shows at a screen's width, the points whole map units, islets too small
// to see left out. The shapes are 700 KB of code; these two are a few dozen. Then a few countries
// coloured in (25 Dec 2026, the user's wish: "try colouring in a few countries", so the map reads as
// someone's own and the top is less blue): the page's own, those of its photos and its stamps, and
// a few more the user named, in seven groups, one picture each, which the page fills with the map's
// visited colours (--map-visit-1 to 7), no two neighbours alike.
//
//   node scripts/generate-home-world.mjs          writes src/assets/home/world-land.svg, world-edges.svg, world-visit-1.svg to 7 and own-map-visit-6.svg
//   node scripts/generate-home-world.mjs --check  fails if any is out of date
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { COUNTRY_SHAPES } from '../src/utils/map/countryShapes.js';

const OUT = (name) => fileURLToPath(new URL(`../src/assets/home/${name}`, import.meta.url));
// The map's box, as utils/trips/planTripWorld.js WORLD_VIEW_BOX: Greenland's north to Cape Horn
const VIEW_BOX = '0 10 2000 840';
// How far a thinned outline may stray from the real one, in map units (2000 across the screen)
const TOLERANCE = 1;
// Islets smaller than this across, in map units, are left out
const SMALLEST = 3;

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

// Douglas–Peucker: the fewest points within TOLERANCE of the ring
function thin(points) {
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
    if (far > TOLERANCE && at > 0) {
      keep[at] = 1;
      stack.push([first, at], [at, last]);
    }
  }
  return points.filter((_, i) => keep[i]);
}

// A ring as path words: its first point, then each step from the one before ("M12 30l3-2 …z")
function drawRing(points) {
  const whole = points.map(([x, y]) => [Math.round(x), Math.round(y)]);
  const steps = [];
  for (let i = 1; i < whole.length; i += 1) {
    const dx = whole[i][0] - whole[i - 1][0];
    const dy = whole[i][1] - whole[i - 1][1];
    if (dx || dy) steps.push(`${dx}${dy < 0 ? '' : ' '}${dy}`);
  }
  if (steps.length < 2) return '';
  const joined = steps.reduce((words, step) => words + (step.startsWith('-') ? '' : ' ') + step, '').trim();
  return `M${whole[0][0]} ${whole[0][1]}l${joined}z`;
}

// The coloured countries, by the colour each group takes (yellow, teal, orange, coral, green,
// lavender, pink): Egypt, Australia and Peru; France and India; Morocco, Japan and Suriname; Italy,
// Chile, Burma, the Dominican Republic and Nicaragua; Thailand, Ghana and Costa Rica; none in lavender now; Angola. Angola and
// Suriname since 25 Dec 2026 (the user's wish: "colour in angola and suriname"), then Burma and the
// Dominican Republic, and Burma, Suriname and Angola never green or teal (the user: "need burma,
// suriname and angola not in greens. and colour in dominican republic"), then the Dominican
// Republic in Italy's coral (the user: "make dominican republic the same colour as italy"), and
// Ghana in yellow (the user: "add ghana in yellow"), then green ("change the new one to green"),
// and Nicaragua in the red (coral) and Costa Rica in green (the user: "colour in nicuragua in red
// and costa rica in green"). A
// group's place is its colour (world-visit-N.svg takes --map-visit-N); an empty one gets no file
export const HOME_VISITED = [
  ['EG', 'AU', 'PE'],
  ['FR', 'IN'],
  ['MA', 'JP', 'SR'],
  ['IT', 'CL', 'MM', 'DO', 'NI'],
  ['TH', 'GH', 'CR'],
  [],
  ['AO'],
];
// One more for the "make a map like this of your own" advert alone (components/plans/
// HouseOwnMapFill.jsx; 31 Dec 2026, the user: "have a couple more photos"): Mexico, beside its
// Chichén Itzá photo, in the lavender the home page leaves unused (--map-visit-6), as
// own-map-visit-6.svg; the home page doesn't draw it
export const OWN_MAP_MORE_VISITED = ['MX'];

function landPath(only = null) {
  const rings = [];
  for (const [code, pieces] of Object.entries(COUNTRY_SHAPES)) {
    if (code === 'AQ' || (only && !only.includes(code))) continue;
    for (const piece of pieces) {
      for (const points of ringsOf(piece)) {
        const xs = points.map(([x]) => x);
        const ys = points.map(([, y]) => y);
        if (Math.max(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys)) < SMALLEST) continue;
        const drawn = drawRing(thin(points));
        if (drawn) rings.push(drawn);
      }
    }
  }
  return rings.join('');
}

const d = landPath();
const svg = (body) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${VIEW_BOX}">${body}</svg>\n`;
const files = {
  'world-land.svg': svg(`<path d="${d}"/>`),
  // The edges a fine line at any size (the page draws it 1.25 pixels wide)
  'world-edges.svg': svg(`<path d="${d}" fill="none" stroke="black" stroke-width="1.25" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>`),
  ...Object.fromEntries(HOME_VISITED.flatMap((codes, i) => (codes.length ? [[`world-visit-${i + 1}.svg`, svg(`<path d="${landPath(codes)}"/>`)]] : []))),
  'own-map-visit-6.svg': svg(`<path d="${landPath(OWN_MAP_MORE_VISITED)}"/>`),
};

if (process.argv.includes('--check')) {
  const stale = Object.entries(files).filter(([name, body]) => {
    try {
      return readFileSync(OUT(name), 'utf8') !== body;
    } catch {
      return true;
    }
  });
  if (stale.length) {
    console.error(`Out of date: ${stale.map(([name]) => name).join(', ')}. Run node scripts/generate-home-world.mjs`);
    process.exit(1);
  }
  console.log('The home page’s world is up to date.');
} else {
  for (const [name, body] of Object.entries(files)) {
    writeFileSync(OUT(name), body);
    console.log(`${name}: ${(body.length / 1024).toFixed(1)} KB`);
  }
}
