// Ticking several countries at once in mock mode (POST /api/maps/:mapId/visits/quick-fill;
// docs/API.md "Countries visited"): the server's utils/quickFill.js, copied and compared by a
// test (tests/unit/dev/mock/quickFill.test.js). "Where have you been?" sends the countries
// and those of them lived in (14 Dec 2026), the photo scan from a folder (job 17) each one's
// first visit too. Days stay `YYYY-MM-DD` strings, as the store keeps them.
import { placeOnMap } from '@/utils/map/ukNations';

// At most this many countries ticked at once (more than the world has)
export const QUICK_FILL_MAX = 300;
const DATE_ONLY = /^(\d{4})-(\d{2})-(\d{2})$/;
// A photo's date before this is a camera that was never set
const EARLIEST_DAY = Date.UTC(1900, 0, 1);
const DAY_MS = 24 * 60 * 60 * 1000;

// A real day as `YYYY-MM-DD` -> its UTC time, else null (2026-02-31 too)
function dayTime(value) {
  const match = typeof value === 'string' ? DATE_ONLY.exec(value) : null;
  if (!match) return null;
  const [, y, m, d] = match.map(Number);
  const date = new Date(Date.UTC(y, m - 1, d));
  if (date.getUTCFullYear() !== y || date.getUTCMonth() !== m - 1 || date.getUTCDate() !== d) return null;
  return date.getTime();
}

/**
 * The body of a quick fill, as the server's parseQuickFill: `{ countryCodes, livedCodes?,
 * firstVisits? }`, `livedCodes` those of the codes lived in, `firstVisits` an object of code ->
 * `YYYY-MM-DD` (1900 to tomorrow) for some of the codes. -> `{ codes, lived, firstVisits }`
 * (`firstVisits` a Map of code -> day) or `{ error: 'quickFillInvalid' }`
 */
export function parseQuickFill(body, now = new Date()) {
  const codes = body?.countryCodes;
  if (!Array.isArray(codes) || !codes.length || codes.length > QUICK_FILL_MAX || !codes.every((code) => typeof code === 'string')) {
    return { error: 'quickFillInvalid' };
  }
  const livedCodes = body.livedCodes ?? [];
  if (!Array.isArray(livedCodes) || !livedCodes.every((code) => typeof code === 'string' && codes.includes(code))) {
    return { error: 'quickFillInvalid' };
  }
  const firstVisits = new Map();
  const given = body.firstVisits;
  if (given !== undefined && given !== null) {
    if (typeof given !== 'object' || Array.isArray(given)) return { error: 'quickFillInvalid' };
    const latest = now.getTime() + DAY_MS;
    for (const [code, value] of Object.entries(given)) {
      if (!codes.includes(code)) return { error: 'quickFillInvalid' };
      const time = dayTime(value);
      if (time === null || time < EARLIEST_DAY || time > latest) return { error: 'quickFillInvalid' };
      firstVisits.set(code, value);
    }
  }
  return { codes, lived: [...new Set(livedCodes)], firstVisits };
}

/**
 * The places to mark as the map keeps them, those lived in, each with the earliest first
 * visit sent for it, as the server's quickFillPlaces. -> `{ places, lived, firstVisits }`
 * (`firstVisits` a Map of place -> day)
 */
export function quickFillPlaces({ codes, lived = [], firstVisits }, splitUk) {
  const places = [...new Set(codes.map((code) => placeOnMap(code, Boolean(splitUk))))];
  const livedPlaces = [...new Set(lived.map((code) => placeOnMap(code, Boolean(splitUk))))];
  const dated = new Map();
  for (const [code, day] of firstVisits) {
    const place = placeOnMap(code, Boolean(splitUk));
    const was = dated.get(place);
    if (!was || day < was) dated.set(place, day);
  }
  return { places, lived: livedPlaces, firstVisits: dated };
}
