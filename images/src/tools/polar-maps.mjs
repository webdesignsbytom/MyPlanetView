// Antarctica's and the North Pole's own maps (22 Dec 2026, the user's wish: "we should be able
// to open antarctica and the north pole as a country map like we do on other countries"), in
// the country maps' format (country-maps.mjs, client/src/utils/map/countryMaps/<code>.js), each
// on Lambert's azimuthal equal-area projection centred on its pole:
// - AQ: the continent seen from above the South Pole (0° up, east to the right), one area with
//   no code (the user's decision: the whole continent, nothing to tick off), in the world map's
//   ice. The South Pole opens it too.
// - XN: the Arctic round the North Pole (0° down) out to ARCTIC_EDGE, the lands there drawn
//   faintly for bearings (`backdrop`) under a polar grid (`grid`), and the last degree, north of
//   89°N, as its one area, also with no code: where its pins go (the user's decision; the
//   server's utils/specialPlaces.js LAST_DEGREE).
// From the world map's outlines (countryShapes.js), each point's position found by inverting
// the world map's projection (projection.js positionFromMap). country-maps.mjs runs this after
// it remakes the maps' folder; on its own, from the repo root:
//   node images/src/tools/polar-maps.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const OUT_DIR = path.join(ROOT, 'client/src/utils/map/countryMaps');
const clientMap = (file) => import(pathToFileURL(path.join(ROOT, 'client/src/utils/map', file)).href);

// The canvas, as country-maps.mjs's
const CANVAS_W = 2000;
const CONTENT_W = 1600;
const CONTENT_H = 760;
const PORTRAIT = 2.3;
// The North Pole's map reaches out to this latitude, and its pins go north of LAST_DEGREE
const ARCTIC_EDGE = 75;
const LAST_DEGREE = 89;
// A world map ring is read for the North Pole's map when it reaches north of this map y
// (74°N, a little past the edge)
const ARCTIC_Y = 45;
// Canvas units: a point this near the last one kept is dropped
const MIN_STEP = 0.3;
// The smallest piece kept, in square canvas units
const DUST = 0.5;

const NUMBERS = /-?\d+(?:\.\d+)?/g;
const rad = (d) => (d * Math.PI) / 180;
const round1 = (v) => Math.round(v * 10) / 10;

// A world map path's rings, as [x, y] points
const ringsOf = (d) =>
  d
    .split(/(?=M)/)
    .map((part) => {
      const n = part.match(NUMBERS)?.map(Number) ?? [];
      const pts = [];
      for (let i = 0; i + 1 < n.length; i += 2) pts.push([n[i], n[i + 1]]);
      return pts;
    })
    .filter((pts) => pts.length > 2);

// Lambert's azimuthal equal-area on a sphere of 1, centred on a pole, 0° of longitude its
// centre meridian: utils/map/countryMapGeo.js toFrame with the frame's lat ±90 and lng 0.
// -> [X, down], down being −Y (the canvas's y grows downwards)
function polarProjection(south) {
  return (lat, lon) => {
    const phi = rad(lat);
    const dl = rad(lon);
    const k = Math.sqrt(2 / (1 + (south ? -1 : 1) * Math.sin(phi)));
    const X = k * Math.cos(phi) * Math.sin(dl);
    const Y = (south ? 1 : -1) * k * Math.cos(phi) * Math.cos(dl);
    return [X, -Y];
  };
}
// The distance from the pole, on the projection, of a parallel `fromPole` degrees from it
const polarRadius = (fromPole) => 2 * Math.sin(rad(fromPole) / 2);

const ringArea = (pts) =>
  Math.abs(
    pts.reduce((s, [x1, y1], i) => {
      const [x2, y2] = pts[(i + 1) % pts.length];
      return s + x1 * y2 - x2 * y1;
    }, 0) / 2,
  );

// Sutherland–Hodgman: the part of `ring` inside the convex polygon `clip` (anticlockwise)
function clipRing(ring, clip) {
  let out = ring;
  for (let i = 0; i < clip.length && out.length; i++) {
    const [ax, ay] = clip[i];
    const [bx, by] = clip[(i + 1) % clip.length];
    const side = ([x, y]) => (bx - ax) * (y - ay) - (by - ay) * (x - ax);
    const cross = (p, q) => {
      const sp = side(p);
      const t = sp / (sp - side(q));
      return [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t];
    };
    const input = out;
    out = [];
    input.forEach((q, j) => {
      const p = input[(j + input.length - 1) % input.length];
      if (side(q) >= 0) {
        if (side(p) < 0) out.push(cross(p, q));
        out.push(q);
      } else if (side(p) >= 0) out.push(cross(p, q));
    });
  }
  return out;
}

const circle = (r, n = 180) => Array.from({ length: n }, (_, i) => [r * Math.cos((2 * Math.PI * i) / n), r * Math.sin((2 * Math.PI * i) / n)]);

// Canvas points, rounded, those too near the last one dropped; null when too small to keep
function canvasRing(pts, toCanvas, { closed = true } = {}) {
  const kept = [];
  for (const pt of pts) {
    const [x, y] = toCanvas(pt);
    const last = kept[kept.length - 1];
    if (!last || Math.hypot(x - last[0], y - last[1]) >= MIN_STEP) kept.push([round1(x), round1(y)]);
  }
  if (closed && (kept.length < 3 || ringArea(kept) < DUST)) return null;
  return kept;
}
const pathOf = (pts, closed = true) => `M ${pts.map(([x, y]) => `${x} ${y}`).join(' ')}${closed ? ' Z' : ''}`;
const boundsOf = (pts) => {
  const xs = pts.map(([x]) => x);
  const ys = pts.map(([, y]) => y);
  return { minX: Math.min(...xs), minY: Math.min(...ys), maxX: Math.max(...xs), maxY: Math.max(...ys) };
};

// The canvas for content in `bounds` (projection units): country-maps.mjs's fit, with no insets
function canvasFor(bounds) {
  const cw = bounds.maxX - bounds.minX;
  const ch = bounds.maxY - bounds.minY;
  const k = Math.min(CONTENT_W / cw, CONTENT_H / ch);
  const height = Math.round(Math.max(ch * k + 200, PORTRAIT * (cw * k + 100)));
  const tx = CANVAS_W / 2 - k * (bounds.minX + cw / 2);
  const ty = height / 2 - k * (bounds.minY + ch / 2);
  return { k, height, tx, ty, toCanvas: ([x, y]) => [tx + k * x, ty + k * y] };
}

function source(code, name, map) {
  const list = (paths) => `[${paths.map((d) => `'${d}'`).join(',')}]`;
  return `// Generated by images/src/tools/polar-maps.mjs from the world map's outlines (Natural Earth,
// public domain). ${name}'s own map. Don't edit by hand.
export default {
  height: ${map.height},
  view: [${map.view.map(round1).join(', ')}],
  word: null,
  frames: ${JSON.stringify(map.frames)},
${map.grid ? `  grid: ${list(map.grid)},\n` : ''}${map.backdrop ? `  backdrop: ${list(map.backdrop)},\n` : ''}  areas: [
${map.areas.map((a) => `    { code: null, name: ${JSON.stringify(a.name)}, at: [${a.at.join(', ')}], width: ${a.width}, colour: 'ice', paths: ${list(a.paths)} },`).join('\n')}
  ],
};
`;
}

const frameOf = (lat, { k, tx, ty }) => [{ lat, lng: 0, scale: Number(k.toPrecision(9)), x: Number(tx.toFixed(3)), y: Number(ty.toFixed(3)) }];

function antarctica(COUNTRY_SHAPES, positionFromMap) {
  const project = polarProjection(true);
  const rings = COUNTRY_SHAPES.AQ.flatMap(ringsOf)
    .map((ring) =>
      ring
        .map(([x, y]) => positionFromMap(x, y))
        // The world map's Antarctica is closed along the South Pole line and up the 180° line
        // beside the Ross Ice Shelf: neither is coast
        .filter((p) => p && p.latitude >= -88.5 && !(Math.abs(p.longitude) > 179.5 && p.latitude < -84))
        .map((p) => project(p.latitude, p.longitude)),
    )
    .filter((ring) => ring.length > 2);
  const canvas = canvasFor(boundsOf(rings.flat()));
  const paths = rings.map((ring) => canvasRing(ring, canvas.toCanvas)).filter(Boolean);
  const main = paths.reduce((a, b) => (ringArea(b) > ringArea(a) ? b : a));
  const all = boundsOf(paths.flat());
  const mainBounds = boundsOf(main);
  return {
    height: canvas.height,
    view: [all.minX, all.minY, all.maxX - all.minX, all.maxY - all.minY],
    frames: frameOf(-90, canvas),
    // Named at the pole, which the continent is all round
    areas: [{ name: 'Antarctica', at: [round1(canvas.tx), round1(canvas.ty)], width: round1(mainBounds.maxX - mainBounds.minX), paths: paths.map((p) => pathOf(p)) }],
  };
}

function northPole(COUNTRY_SHAPES, positionFromMap) {
  const project = polarProjection(false);
  const edge = polarRadius(90 - ARCTIC_EDGE);
  const clip = circle(edge);
  const canvas = canvasFor({ minX: -edge, minY: -edge, maxX: edge, maxY: edge });
  // The lands north of the edge, clipped to it (the 180° line's cut in Russia's and Chukotka's
  // outlines meets itself again here; drawn with no outline, it doesn't show)
  const backdrop = Object.entries(COUNTRY_SHAPES)
    .filter(([code]) => code !== 'AQ')
    .flatMap(([, shapes]) => shapes.flatMap(ringsOf))
    .filter((ring) => ring.some(([, y]) => y < ARCTIC_Y))
    .map((ring) => {
      const projected = ring.map(([x, y]) => positionFromMap(x, y)).filter(Boolean).map((p) => project(p.latitude, p.longitude));
      return canvasRing(clipRing(projected, clip), canvas.toCanvas);
    })
    .filter(Boolean)
    .map((ring) => pathOf(ring));
  // The grid: the edge, 80°N and 85°N, and every 30° of longitude from the edge to the last degree
  const parallels = [ARCTIC_EDGE, 80, 85].map((lat) => pathOf(canvasRing(circle(polarRadius(90 - lat)), canvas.toCanvas)));
  const meridians = Array.from({ length: 12 }, (_, i) => {
    const lon = i * 30 - 180;
    const pts = [ARCTIC_EDGE, LAST_DEGREE].map((lat) => canvas.toCanvas(project(lat, lon)).map(round1));
    return pathOf(pts, false);
  });
  const lastDegree = canvasRing(circle(polarRadius(90 - LAST_DEGREE), 96), canvas.toCanvas);
  const size = canvas.k * 2 * edge;
  return {
    height: canvas.height,
    view: [canvas.tx - size / 2, canvas.ty - size / 2, size, size],
    frames: frameOf(90, canvas),
    grid: [...parallels, ...meridians],
    backdrop,
    areas: [{ name: 'The last degree', at: [round1(canvas.tx), round1(canvas.ty)], width: round1(canvas.k * 2 * polarRadius(90 - LAST_DEGREE)), paths: [pathOf(lastDegree)] }],
  };
}

/** Writes countryMaps/AQ.js and countryMaps/XN.js. */
export async function writePolarMaps() {
  const { COUNTRY_SHAPES } = await clientMap('countryShapes.js');
  const { positionFromMap } = await clientMap('projection.js');
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const written = [
    ['AQ', 'Antarctica', antarctica(COUNTRY_SHAPES, positionFromMap)],
    ['XN', 'The North Pole', northPole(COUNTRY_SHAPES, positionFromMap)],
  ].map(([code, name, map]) => {
    const text = source(code, name, map);
    fs.writeFileSync(path.join(OUT_DIR, `${code}.js`), text);
    return `${code} ${Math.round(text.length / 1000)}k`;
  });
  console.log(`Wrote the polar maps: ${written.join(', ')}`);
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) await writePolarMaps();
