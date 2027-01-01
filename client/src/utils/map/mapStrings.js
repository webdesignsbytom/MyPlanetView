// Strings between places (docs/API.md "Strings"; 23 Nov 2026, the user's wish): red thread
// tied pin to pin, like a map on a corkboard. Where each string is drawn: from one place's pin
// to the other's, hanging in a gentle curve as thread does. Pure.
import { COUNTRY_BY_CODE, countryName } from './countries';
import { REFERENCE_PX_PER_UNIT } from './projection';
import { PARENT_PLACE } from './specialPlaces';
import { UK, isUkNation } from './ukNations';
import { countsAsVisited } from './visitStatus';
import { passportPageOrder } from '@/utils/passport/passportOrder';

// How far a string hangs below the straight line, as a share of its length, and at most
const SAG = 0.12;
const MAX_SAG = 60;
// The places drawn only with Antarctica on (projection.js mapExtent)
const SOUTHERN = new Set(['AQ', 'XS', 'QS']);

const round = (n) => Math.round(n * 10) / 10;

/** A place's pin on the world map, `{ x, y }`, or null. */
export function pinOf(code) {
  const place = COUNTRY_BY_CODE[code];
  return place && Number.isFinite(place.pinX) && Number.isFinite(place.pinY) ? { x: place.pinX, y: place.pinY } : null;
}

/** A string from `a` to `b` (pins), hanging below the straight line: an SVG path. */
export function stringPath(a, b) {
  const sag = Math.min(Math.hypot(b.x - a.x, b.y - a.y) * SAG, MAX_SAG);
  const midX = (a.x + b.x) / 2;
  const midY = (a.y + b.y) / 2 + sag;
  return `M${round(a.x)} ${round(a.y)}Q${round(midX)} ${round(midY)} ${round(b.x)} ${round(b.y)}`;
}

/** The unit vector across the straight line from `a` to `b`, `{ x, y }` (none for one point). */
export function acrossOf(a, b) {
  const length = Math.hypot(b.x - a.x, b.y - a.y);
  return length ? { x: -(b.y - a.y) / length, y: (b.x - a.x) / length } : { x: 0, y: 0 };
}

// No turns known: every string reads in the server's code order (travelEnds)
const NO_RANKS = new Map();

/**
 * The strings to draw: `[{ id, from, to, d, label, across }]`, leaving out any whose end has
 * no pin or is hidden (the far south without Antarctica). `across`: acrossOf its pins, for the
 * strands of a twined string (twistStrands). `label` reads the string as travelled, by `ranks`
 * (travelRanks), as the Strings list does (2 Jan 2027, the browser test run's finding 10: the
 * map's own "Take off the string from …" still read in code order); `from` and `to` stay as the
 * map keeps them, for untying.
 */
export function drawnStrings(strings, { showAntarctica = true, ranks = NO_RANKS } = {}) {
  const shown = (code) => showAntarctica || !SOUTHERN.has(code);
  const turns = ranks || NO_RANKS;
  return (strings || []).flatMap((string) => {
    const a = pinOf(string.from);
    const b = pinOf(string.to);
    if (!a || !b || !shown(string.from) || !shown(string.to)) return [];
    return [{ ...string, d: stringPath(a, b), label: stringLabel(travelEnds(string, turns)), across: acrossOf(a, b) }];
  });
}

// Two colours twisted together, as baker's twine (25 Nov 2026, the user's wish: "spiralled
// together", never blocks of one colour then the other). The string is drawn in its first
// colour, then the second over it as four thin strands side by side across it (these screen
// pixels from its middle), each dashed (bands TWIST_DASH_PX long, as far apart) and each a
// little further along than the one beside it (TWIST_SHIFT_PX per pixel across): the second
// colour's bands lie slanted across the string, as twisted plies do. Each strand is the
// string's own path moved sideways, so all four are exactly as long and stay in step.
// Sized for a 3.2px twine (mapDesign.js TWINED_STRING_PX; 10% thinner than at first, 25 Nov
// 2026, the user's wish, and thinner again, 19 Dec 2026: "a little thinner"), the strands as far
// apart and as wide for its width as before, the slant kept
export const TWIST_STRAND_OFFSETS_PX = Object.freeze([-1.2, -0.4, 0.4, 1.2]);
export const TWIST_STRAND_PX = 1;
export const TWIST_DASH_PX = 3;
export const TWIST_SHIFT_PX = 0.9;

/**
 * A twined string's strands at a zoom (pixels on screen over REFERENCE_PX_PER_UNIT, as
 * useMapViewport's): `[{ dx, dy, dashOffset }]`, each strand's move across the string in map
 * units (so it's the same few pixels at any zoom) and its dashes' start in pixels (the map's
 * strokes are non-scaling, so their dashes are in pixels too).
 */
export function twistStrands(across, zoom) {
  const unitsPerPx = 1 / (Math.max(zoom, 1e-3) * REFERENCE_PX_PER_UNIT);
  return TWIST_STRAND_OFFSETS_PX.map((px) => ({
    dx: Math.round(across.x * px * unitsPerPx * 1e4) / 1e4,
    dy: Math.round(across.y * px * unitsPerPx * 1e4) / 1e4,
    dashOffset: Math.round(px * TWIST_SHIFT_PX * 1000) / 1000,
  }));
}

/** The pins strings are tied to, once each: `[{ code, x, y }]`. */
export function stringPins(drawn) {
  const codes = [...new Set(drawn.flatMap((s) => [s.from, s.to]))];
  return codes.map((code) => ({ code, ...pinOf(code) }));
}

/** "France to Japan" */
export const stringLabel = (string) => `${countryName(string.from)} to ${countryName(string.to)}`;

/** Two places as one string's ends, in code order as the server keeps them; null for one place twice. */
export function stringEnds(a, b) {
  if (!a || !b || a === b) return null;
  return a < b ? [a, b] : [b, a];
}

/**
 * The place visited just before `code` (24 Nov 2026, the user's wish: a string from the last
 * place to each newly visited one, "always from country to country in order of visit"): the
 * map's visited and lived-in places in the order visited (the passport's: the first visit, else
 * the day it was marked; on one day, the order marked), `code` among them, and the one before
 * it; null when it's the first. The place it's part of (the US for Hawaii, Antarctica for the
 * South Pole), marked with it, is never its previous.
 * @param {{ countryCode, status, firstVisitedOn, markedAt }[]} visits the map's, the new one included
 */
export function previousVisitedPlace(visits, code) {
  const parent = PARENT_PLACE[code];
  const rows = new Map(visits.filter((v) => countsAsVisited(v.status) && v.countryCode !== parent).map((v) => [v.countryCode, v]));
  if (!rows.has(code)) return null;
  // A place already on the map with no time known was marked before any that has one
  const order = passportPageOrder(rows.keys(), {
    enteredOn: (place) => rows.get(place)?.firstVisitedOn ?? null,
    markedAt: (place) => rows.get(place)?.markedAt ?? (place === code ? null : '1970-01-01T00:00:00Z'),
  });
  const index = order.indexOf(code);
  return index > 0 ? order[index - 1] : null;
}

// A place as a string's end: a UK nation is the UK on a map that doesn't split it (the server's
// utils/mapStrings.js stringPlace); a region, a pole and the UK itself keep their own pins
const stringPlaceOf = (code, splitUk) => (!splitUk && isUkNation(code) ? UK : code);

/**
 * Each place's turn in the order the map's places were reached: the places visited or lived in,
 * in the passport's order (the first visit, else the day it was marked: previousVisitedPlace's
 * order), then the places wanted, in the order they were marked. A Map of place → 0, 1, 2…;
 * a place that isn't on the map has none. (2 Jan 2027, the browser test run's finding 10: the
 * strings read in code order, "Antarctica to Kosovo" for Antarctica marked after Kosovo.)
 * @param {{ countryCode, status, firstVisitedOn, markedAt }[]} visits the map's
 */
export function travelRanks(visits, { splitUk = false } = {}) {
  const rows = visits || [];
  const visited = new Map(rows.filter((v) => countsAsVisited(v.status)).map((v) => [v.countryCode, v]));
  const order = passportPageOrder(visited.keys(), {
    enteredOn: (place) => visited.get(place)?.firstVisitedOn ?? null,
    markedAt: (place) => visited.get(place)?.markedAt ?? null,
  });
  // As previousPlannedPlace: one wanted with no time was marked before any that has one
  const time = (v) => (v.markedAt ? Date.parse(v.markedAt) || 0 : 0);
  const wanted = rows.filter((v) => v.status === 'WANT_TO_GO').sort((a, b) => time(a) - time(b));
  const ranks = new Map();
  for (const code of [...order, ...wanted.map((v) => v.countryCode)]) {
    const place = stringPlaceOf(code, splitUk);
    if (!ranks.has(place)) ranks.set(place, ranks.size);
  }
  return ranks;
}

// Earlier first; a place with no turn after every place that has one
const byTurn = (a, b) => (a === b ? 0 : a < b ? -1 : 1);

/**
 * A string's ends as travelled, `{ from, to }`: from the place reached first to the one after
 * (`ranks`, travelRanks), a place the map has after one it hasn't. Two places it hasn't stay
 * in the server's code order, as nothing says which came first. The map keeps every string in
 * code order, so this is for reading only: compare and untie with the string itself.
 */
export function travelEnds(string, ranks) {
  const turn = (code) => ranks.get(code) ?? Number.POSITIVE_INFINITY;
  return byTurn(turn(string.to), turn(string.from)) < 0 ? { from: string.to, to: string.from } : { from: string.from, to: string.to };
}

/**
 * The Strings list in travel order (2 Jan 2027, the browser test run's finding 10, the user's
 * wish: "make strings in travel order"): `[{ string, from, to }]`, the string as the map keeps
 * it and its ends as travelled (travelEnds), in the order the journey reached them: by the
 * place each string reaches, then the place it leaves, as a string joins each place to the one
 * before it; strings to a place the map hasn't last, in the order they were tied (the server's).
 */
export function stringsInTravelOrder(strings, visits, { splitUk = false } = {}) {
  const ranks = travelRanks(visits, { splitUk });
  const turn = (code) => ranks.get(code) ?? Number.POSITIVE_INFINITY;
  return (strings || [])
    .map((string, tied) => ({ string, ...travelEnds(string, ranks), tied }))
    .sort((a, b) => byTurn(turn(a.to), turn(b.to)) || byTurn(turn(a.from), turn(b.from)) || a.tied - b.tied)
    .map(({ string, from, to }) => ({ string, from, to }));
}

/** Whether a string of a kind already joins these two places, whichever way round. */
export const hasString = (strings, a, b, kind = 'VISITED') => {
  const ends = stringEnds(a, b);
  return Boolean(ends && (strings || []).some((s) => stringKindOf(s) === kind && s.from === ends[0] && s.to === ends[1]));
};

/**
 * A string's kind (25 Nov 2026, the user's wish): VISITED, between places been to, or PLANNED,
 * between places planned, each in its own colour. Strings from before kinds are VISITED.
 */
export const STRING_KINDS = Object.freeze(['VISITED', 'PLANNED']);
export const stringKindOf = (string) => (string?.kind === 'PLANNED' ? 'PLANNED' : 'VISITED');

/** A map's strings of one kind. */
export const stringsOfKind = (strings, kind) => (strings || []).filter((s) => stringKindOf(s) === kind);

/**
 * The place marked "want to go" just before `code` (25 Nov 2026, the user's wish: a planned
 * string "in the order of when you select a place you want to visit"): the map's wanted places
 * in the order they were marked (`markedAt`; one with none was
 * marked before any that has one), `code` among them, and the one before it; null when it's the
 * first. The place it's part of is never its previous.
 * @param {{ countryCode, status, markedAt }[]} visits the map's, the new one included
 */
export function previousPlannedPlace(visits, code) {
  const parent = PARENT_PLACE[code];
  const wanted = visits.filter((v) => v.status === 'WANT_TO_GO' && v.countryCode !== parent);
  if (!wanted.some((v) => v.countryCode === code)) return null;
  const time = (v) => (v.markedAt ? Date.parse(v.markedAt) || 0 : v.countryCode === code ? Number.POSITIVE_INFINITY : 0);
  const order = [...wanted].sort((a, b) => time(a) - time(b) || (a.countryCode === code) - (b.countryCode === code));
  const index = order.findIndex((v) => v.countryCode === code);
  return index > 0 ? order[index - 1].countryCode : null;
}
