// The capital cities checklist (10 Dec 2026, the user's idea; docs/API.md "Capital cities",
// docs/history/HISTORY.md job 19): every place's capital, ticked "been here" on a map, as a landmark is.
// The list is src/data/capitals.json, written from Wikidata by images/src/tools/capitals.mjs
// (the client's copy, client/src/utils/map/capitals.js, is compared by a test). Pure, so it's
// unit-tested; the client keeps a copy of the rules (utils/map/capitalRules.js).
import CAPITAL_LIST from '../data/capitals.json' with { type: 'json' };
import { UN_MEMBER_CODES, UN_MEMBER_TOTAL } from './unMembers.js';
import { placeOnMap } from './ukNations.js';
import { distanceMeters } from './distance.js';

/** Every capital: `{ key, countryCode, nation, name, lat, lng, main }`. */
export const CAPITALS = Object.freeze(CAPITAL_LIST.map((capital) => Object.freeze({ ...capital })));
const BY_KEY = new Map(CAPITALS.map((capital) => [capital.key, capital]));
const UN_MEMBERS = new Set(UN_MEMBER_CODES);

/** How near a photo must be to a capital's middle for the checklist to suggest it. */
export const CAPITAL_SUGGESTION_KM = 20;

export const capitalByKey = (key) => BY_KEY.get(key) ?? null;

/** A capital's key from a request (its Wikidata item), or null for one not on the list. */
export const parseCapitalKey = (value) => (typeof value === 'string' && /^Q[1-9]\d{0,11}$/.test(value) && BY_KEY.has(value) ? value : null);

/**
 * The place a capital is in on a map: a UK capital in its nation on a map that splits the UK
 * (London in England), else its place (the UK's four in the UK).
 */
export const capitalPlace = (capital, splitUk) => (splitUk && capital.nation ? capital.nation : capital.countryCode);

/** Whether a capital counts in "of 193": the main capital of a UN member state. */
export const countsForUn = (capital) => Boolean(capital?.main) && UN_MEMBERS.has(capital.countryCode);

/**
 * The counts for a map's ticked keys: `capitals` every one ticked (the badges'), `un` the UN
 * members' main capitals of the 193 (`unTotal`), and `more` the rest: territories', the UK
 * nations', and a country's other capitals (Cape Town beside Pretoria). Unknown keys are ignored.
 */
export function capitalCounts(keys = []) {
  const ticked = [...new Set(keys)].map(capitalByKey).filter(Boolean);
  const un = ticked.filter(countsForUn).length;
  return { capitals: ticked.length, un, unTotal: UN_MEMBER_TOTAL, more: ticked.length - un };
}

/**
 * The capitals a map's photos say it's been to and hasn't ticked (editors only): `squares` are
 * the photos with a position grouped into tenth-of-a-degree squares, `{ countryCode, lat, lng,
 * photos }`. A square counts for a capital of its own place (a nation or a region is its
 * country's, so a photo in Brazzaville never suggests Kinshasa across the river) within
 * CAPITAL_SUGGESTION_KM of its middle; one with no place, for any. Nearest capitals first, each
 * with the photos near it: `[{ key, photos }]`.
 */
export function capitalSuggestions(squares = [], tickedKeys = []) {
  const ticked = new Set(tickedKeys);
  const found = new Map();
  for (const square of squares) {
    const lat = Number(square.lat);
    const lng = Number(square.lng);
    if (!Number.isFinite(lat) || !Number.isFinite(lng)) continue;
    const place = square.countryCode ? placeOnMap(square.countryCode, false) : null;
    for (const capital of CAPITALS) {
      if (ticked.has(capital.key) || (place && capital.countryCode !== place)) continue;
      const km = distanceMeters(lat, lng, capital.lat, capital.lng) / 1000;
      if (km > CAPITAL_SUGGESTION_KM) continue;
      const kept = found.get(capital.key) ?? { key: capital.key, photos: 0, km };
      kept.photos += Number(square.photos) || 0;
      kept.km = Math.min(kept.km, km);
      found.set(capital.key, kept);
    }
  }
  return [...found.values()].sort((a, b) => a.km - b.km || b.photos - a.photos).map(({ key, photos }) => ({ key, photos }));
}
