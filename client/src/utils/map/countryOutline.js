// A place's outline on its own (24 Nov 2026, the user's wish: the celebration shows the country's
// outline above its models): the world map's shapes (countryShapes.js, ukNationShapes.js), in
// the map's own projection, with the box round them for an SVG's viewBox. Only the main country
// (24 Nov 2026, the user's wish: "just the main country outline, not the little outlying
// areas"): its largest piece, and the big pieces near it that are the country itself (Northern
// Ireland, Sicily and Sardinia, New Zealand's two islands, Japan's four, Indonesia's big ones,
// Alaska, an archipelago's islands: the Canaries' seven, Cape Verde's), never the little
// islands (the Hebrides, Corsica, Okinawa) or far-flung ones (France's Saint Pierre and Miquelon and Kerguelen Islands, Chile's Easter Island), and never a piece
// past the 180° line, which lands elsewhere on the Robinson map (Russia's Chukotka tip).
//
// A small place is drawn from its detailed outline (17 Dec 2026, the user's report: Bali was
// a jagged polygon of 9 points, 41 on the map zoomed in). The whole map's outlines are
// simplified to 0.35 map units, so drawn a few hundred pixels across a small place's outline
// is that far out times many: Bali's, 7 units across, about 20 pixels. A place under
// DETAIL_BELOW across (`wantsDetail`) has its detailed outline fetched (detailedOutlines.js,
// one small file, most under 10 KB) and drawn once it's here; a big one keeps the usual
// outline, already a few hundred points and about a pixel or two out (the user's decision:
// "big countries dont need a complex outline"; Canada's detailed file is 374 KB).
import { COUNTRY_SHAPES } from './countryShapes.js';
import { UK_NATION_SHAPES } from './ukNationShapes.js';
import { keptDetailedOutline, loadDetailedOutline } from './detailedOutlines.js';

const NUMBERS = /-?\d+(?:\.\d+)?/g;
// How near a piece must be to what's kept so far, as a share of that box's longer side
const NEAR = 0.5;
// Or how near, as many times the main piece's longer side (1 Jan 2027, the browser test run's
// finding 7: the Canary Islands' outline was Fuerteventura and Lanzarote alone). An archipelago
// of islands much the same size has a main island small beside the sea between them, so the
// share of the box above never reaches the next one: Gran Canaria is 4.8 map units off
// Fuerteventura and Lanzarote's box of 7.4. Three island lengths brings the whole of the
// Canaries, Cape Verde, the Comoros, the Azores and São Tomé and Príncipe, Peninsular Malaysia
// with Borneo's half, and never a big country's far piece (those are never BIG). Every hop from
// 2.9 (the Azores' Flores and Corvo) until the Cayman Islands' Sister Islands join, by 3.5,
// keeps the same pieces.
const HOP = 3;
// How big a piece must be to be kept, as a share of the largest piece's box (Northern Ireland's
// is 4.8% of Great Britain's, Sardinia's 3.7% of Italy's mainland, Corsica's 1.6% of France's)
const BIG = 0.03;
// A place's outline under this many map units across (its longer side) is drawn from its
// detailed outline: drawn about 380 pixels across (the celebration's picture on a wide
// screen), the usual outline is then over 2 pixels out. 168 places, their detailed files about
// 3 KB in the middle and every one under 50 KB (Great Britain's 45, Greece's 44); France,
// Spain and Italy, about 65 across, keep the usual one.
export const DETAIL_BELOW = 60;

// A piece's box: its paths are only absolute moves and lines ("M x y x y … Z"), so its numbers
// come in x, y pairs
function pieceBox(path) {
  const n = path.match(NUMBERS)?.map(Number) ?? [];
  let minX = Infinity;
  let minY = Infinity;
  let maxX = -Infinity;
  let maxY = -Infinity;
  for (let i = 0; i + 1 < n.length; i += 2) {
    minX = Math.min(minX, n[i]);
    maxX = Math.max(maxX, n[i]);
    minY = Math.min(minY, n[i + 1]);
    maxY = Math.max(maxY, n[i + 1]);
  }
  return { minX, minY, maxX, maxY };
}

const union = (a, b) => ({ minX: Math.min(a.minX, b.minX), minY: Math.min(a.minY, b.minY), maxX: Math.max(a.maxX, b.maxX), maxY: Math.max(a.maxY, b.maxY) });
// The gap between two boxes, the wider of across and up (0 when they overlap)
const gap = (a, b) => Math.max(0, a.minX - b.maxX, b.minX - a.maxX, a.minY - b.maxY, b.minY - a.maxY);

/**
 * `{ paths, viewBox, wantsDetail }` for a place's outline: its largest piece, and every big
 * piece within reach of what's kept (growing as islands join, so Japan or Indonesia comes
 * whole; or within HOP of the main piece's lengths, so an archipelago such as the Canaries
 * does too), the box padded a little; `wantsDetail` when it's small enough to want its detailed
 * outline. From the whole map's outlines, or `shapes` (the place's detailed paths) when given.
 * Null for a place with no shape (a micro-state's dot, a pole).
 */
export function countryOutline(code, { pad = 0.04, shapes = null } = {}) {
  const all = shapes ?? COUNTRY_SHAPES[code] ?? UK_NATION_SHAPES[code];
  if (!all?.length) return null;
  const pieces = all.map((d) => ({ d, box: pieceBox(d) }));
  const area = ({ box }) => (box.maxX - box.minX) * (box.maxY - box.minY);
  const main = pieces.reduce((best, piece) => (area(piece) > area(best) ? piece : best));
  const big = pieces.filter((piece) => area(piece) >= area(main) * BIG);
  const kept = new Set([main]);
  let box = main.box;
  const hop = Math.max(main.box.maxX - main.box.minX, main.box.maxY - main.box.minY) * HOP;
  for (let added = true; added; ) {
    added = false;
    const reach = Math.max(Math.max(box.maxX - box.minX, box.maxY - box.minY) * NEAR, hop);
    for (const piece of big) {
      if (kept.has(piece) || gap(box, piece.box) > reach) continue;
      kept.add(piece);
      box = union(box, piece.box);
      added = true;
    }
  }
  const across = Math.max(box.maxX - box.minX, box.maxY - box.minY);
  const margin = across * pad;
  const round = (v) => Math.round(v * 100) / 100;
  return {
    // In the map's own order
    paths: pieces.filter((piece) => kept.has(piece)).map((piece) => piece.d),
    viewBox: [box.minX - margin, box.minY - margin, box.maxX - box.minX + 2 * margin, box.maxY - box.minY + 2 * margin].map(round).join(' '),
    wantsDetail: across < DETAIL_BELOW,
  };
}

/**
 * The best outline of `code` there is now: from its detailed outline when it's a small place
 * and that's been fetched this visit (`detailed`), else from the whole map's.
 */
export function bestCountryOutline(code, options = {}) {
  const usual = countryOutline(code, options);
  const detail = usual?.wantsDetail ? keptDetailedOutline(code) : null;
  const detailed = detail && countryOutline(code, { ...options, shapes: detail });
  return detailed ? { ...detailed, detailed: true } : usual;
}

/**
 * Fetches `code`'s detailed outline when it's a small place that wants one and it isn't here
 * yet; resolves once it's here, or straight away. Never fails.
 */
export function preloadOutlineDetail(code) {
  const usual = countryOutline(code);
  if (!usual?.wantsDetail || keptDetailedOutline(code)) return Promise.resolve();
  return loadDetailedOutline(code).then(() => {});
}
