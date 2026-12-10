// Ticking several countries at once (POST /maps/:mapId/visits/quick-fill; docs/API.md
// "Countries visited"): "Where have you been?" sends the countries, and the photo scan from a
// folder (job 17, 10 Dec 2026) sends each country's first visit too, the day of its earliest
// photo. Pure, so tested on its own (tests/quickFill.test.js).
import { parseDateOnly } from './travelValidation.js';
import { placeOnMap } from './ukNations.js';

// At most this many countries ticked at once (more than the world has)
export const QUICK_FILL_MAX = 300;
// A photo's date before this is a camera that was never set (and the visits' dates start here)
const EARLIEST_DAY = Date.UTC(1900, 0, 1);
// A day ahead of UTC's today: a photo taken this evening east of Greenwich
const DAY_MS = 24 * 60 * 60 * 1000;

/**
 * The body of a quick fill: `{ countryCodes, firstVisits? }`, `firstVisits` an object of
 * place code -> `YYYY-MM-DD` for some of the codes (1900 to tomorrow). -> `{ codes, firstVisits }`
 * (`firstVisits` a Map of code -> Date, as sent) or `{ error: 'quickFillInvalid' }`. Whether
 * each code is a place is the caller's to check (the database).
 */
export function parseQuickFill(body, now = new Date()) {
  const codes = body?.countryCodes;
  if (!Array.isArray(codes) || !codes.length || codes.length > QUICK_FILL_MAX || !codes.every((code) => typeof code === 'string')) {
    return { error: 'quickFillInvalid' };
  }
  const firstVisits = new Map();
  const given = body.firstVisits;
  if (given !== undefined && given !== null) {
    if (typeof given !== 'object' || Array.isArray(given)) return { error: 'quickFillInvalid' };
    const latest = now.getTime() + DAY_MS;
    for (const [code, value] of Object.entries(given)) {
      if (!codes.includes(code)) return { error: 'quickFillInvalid' };
      const day = parseDateOnly(value);
      if (!day.ok || !day.value || day.value.getTime() < EARLIEST_DAY || day.value.getTime() > latest) return { error: 'quickFillInvalid' };
      firstVisits.set(code, day.value);
    }
  }
  return { codes, firstVisits };
}

/**
 * The places to mark, as the map keeps them (placeOnMap: a UK nation is the UK on a map that
 * doesn't split it, a region its own place), each with the earliest first visit sent for it.
 * -> `{ places, firstVisits }` (a Map of place -> Date)
 */
export function quickFillPlaces({ codes, firstVisits }, splitUk) {
  const places = [...new Set(codes.map((code) => placeOnMap(code, Boolean(splitUk))))];
  const dated = new Map();
  for (const [code, day] of firstVisits) {
    const place = placeOnMap(code, Boolean(splitUk));
    const was = dated.get(place);
    if (!was || day < was) dated.set(place, day);
  }
  return { places, firstVisits: dated };
}
