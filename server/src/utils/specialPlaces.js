// Special places (docs/SITE-DESIGN.md, "Special places"): rows of the Country table with
// kind SPECIAL, kept as constants too so counts need no join. They aren't countries, so
// the country counts leave them out; they have their own stat. Pure, so it's unit-tested.
// The client's copy is client/src/utils/map/specialPlaces.js; keep the two in step.
import { REGION_PARENT } from './regionPlaces.js';

// Antarctica (its ISO code, a drawn shape) and the four poles (points, from ISO's
// user-assigned range: X = geographic, Q = magnetic)
export const SPECIAL_PLACE_CODES = Object.freeze(['AQ', 'XN', 'QN', 'XS', 'QS']);
export const POLE_CODES = Object.freeze(['XN', 'QN', 'XS', 'QS']);

// The year the magnetic poles' pins are for: NOAA's World Magnetic Model positions (WMM2025),
// in both country lists (server/prisma/seed/data/countries.js, client/src/utils/map/countries.js).
// The poles drift 40 to 50 km a year; from the January after this year the admin overview says
// to move them, and the nightly job emails the admins once a year (utils/reminders.js). Change
// it with the pins.
export const MAGNETIC_POLES_YEAR = 2025;

export const isSpecialPlace = (code) => SPECIAL_PLACE_CODES.includes(code);
export const isPole = (code) => POLE_CODES.includes(code);

// A visit here means a visit to its parent too: the South Pole is in Antarctica (the
// magnetic south pole is offshore, so it has none), and a region is in its country (Bali in
// Indonesia: regionPlaces.js)
export const PARENT_PLACE = Object.freeze({ XS: 'AQ', ...REGION_PARENT });

// The special places with a map of their own (22 Dec 2026, the user's wish): Antarctica, seen
// from above the South Pole, which the South Pole opens too, and the North Pole, the Arctic
// round it (the client's utils/map/countryMaps/AQ.js and XN.js). The magnetic poles have none.
const POLAR_MAP_OF = Object.freeze({ AQ: 'AQ', XS: 'AQ', XN: 'XN' });
/** The map a special place opens ('AQ' or 'XN'), or null. */
export const polarMapOf = (code) => POLAR_MAP_OF[code] ?? null;
// A pin, or a moment's spot, at the North Pole goes anywhere north of this: the last degree,
// where the ski trips to the pole start (22 Dec 2026, the user's decision)
export const LAST_DEGREE = 89;

/** The codes plus the parents they imply, each once. */
export const withParentPlaces = (codes) => [
  ...new Set(codes.flatMap((code) => (PARENT_PLACE[code] ? [code, PARENT_PLACE[code]] : [code]))),
];

// A photo within about 11 km of a geographic pole (sea ice drifts, so by latitude alone)
// is placed there. The magnetic poles move tens of kilometres a year, so a photo is never
// placed at one from its GPS; people mark them by hand.
export const POLE_LATITUDE = 89.9;

/** 'XN' or 'XS' for a position at a geographic pole, else null. */
export function poleAt(latitude) {
  if (!Number.isFinite(latitude)) return null;
  if (latitude >= POLE_LATITUDE) return 'XN';
  if (latitude <= -POLE_LATITUDE) return 'XS';
  return null;
}
