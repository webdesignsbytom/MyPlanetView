// Personal goals (docs/API.md, "Badges and goals"; docs/FEATURE-PLAN.md, "Personal goals"):
// checking what's asked, and progress. Pure: the service loads the facts
// (services/travel/achievements.js).
import { sanitizeText } from './sanitize.js';
import { isCountryCode, parseDateOnly } from './travelValidation.js';
import { INHABITED_CONTINENTS, REGIONS, regionCodesOnMap } from './constants/regions.js';
import { isSpecialPlace } from './specialPlaces.js';
// Regions (Bali, Tasmania): places in a country, never in a continent's list of countries
import { isRegion as isRegionPlace } from './regionPlaces.js';
import { UK, UK_NATION_CODES, countedCountryCodes, isUkNation, placeOnMap } from './ukNations.js';
import { DAY_MS } from './time.js';

export const GOAL_KINDS = Object.freeze(['COUNTRY_COUNT', 'COUNTRY_LIST', 'REGION', 'LANDMARK_COUNT']);
export const GOALS_PER_MAP = 50;
export const GOAL_TITLE_MAX = 80;
export const GOAL_LIST_MAX = 100;
// A target above every country there is (226) or every landmark (1,366) can't be met
export const GOAL_TARGET_MAX = { COUNTRY_COUNT: 250, LANDMARK_COUNT: 2000 };
// A goal's region: a region (utils/constants/regions.js) or an inhabited continent
export const GOAL_REGIONS = Object.freeze([...Object.keys(REGIONS), ...INHABITED_CONTINENTS]);

const DEADLINE_RANGE = { min: Date.UTC(1900, 0, 1), max: Date.UTC(2200, 0, 1) };

/**
 * Checks a new goal (`existing` absent) or a change to one (`existing` is the stored goal;
 * its kind can't change). `isKnownCode` says whether a code is a place on the map.
 * -> `{ ok: true, data }` with the columns to write, or `{ ok: false }`
 */
export function parseGoalInput(body, { existing = null, isKnownCode }) {
  if (!body || typeof body !== 'object') return { ok: false };
  const kind = existing ? existing.kind : body.kind;
  if (!GOAL_KINDS.includes(kind)) return { ok: false };
  if (existing && body.kind !== undefined && body.kind !== existing.kind) return { ok: false };
  const data = existing ? {} : { kind };

  if (body.title !== undefined) {
    if (body.title !== null && typeof body.title !== 'string') return { ok: false };
    data.title = sanitizeText(body.title, { maxLength: GOAL_TITLE_MAX }) || null;
  }

  if (body.deadline !== undefined) {
    const deadline = parseDateOnly(body.deadline);
    if (!deadline.ok) return { ok: false };
    const time = deadline.value?.getTime();
    if (deadline.value && (time < DEADLINE_RANGE.min || time > DEADLINE_RANGE.max)) return { ok: false };
    data.deadline = deadline.value;
  }

  // Each kind's own field: required on a new goal, optional on a change
  if (kind === 'COUNTRY_COUNT' || kind === 'LANDMARK_COUNT') {
    if (body.countryCodes !== undefined || body.region !== undefined) return { ok: false };
    if (body.target !== undefined || !existing) {
      if (!Number.isInteger(body.target) || body.target < 1 || body.target > GOAL_TARGET_MAX[kind]) return { ok: false };
      data.target = body.target;
    }
  }
  if (kind === 'COUNTRY_LIST') {
    if (body.target !== undefined || body.region !== undefined) return { ok: false };
    if (body.countryCodes !== undefined || !existing) {
      const codes = body.countryCodes;
      if (!Array.isArray(codes) || !codes.length || codes.length > GOAL_LIST_MAX) return { ok: false };
      if (new Set(codes).size !== codes.length) return { ok: false };
      if (!codes.every((code) => isCountryCode(code) && isKnownCode(code))) return { ok: false };
      data.countryCodes = [...codes];
    }
  }
  if (kind === 'REGION') {
    if (body.target !== undefined || body.countryCodes !== undefined) return { ok: false };
    if (body.region !== undefined || !existing) {
      if (!GOAL_REGIONS.includes(body.region)) return { ok: false };
      data.region = body.region;
    }
  }
  return { ok: true, data };
}

/** Does a change ask for something else (so an achieved goal has to be met again)? */
export const changesWhatsAsked = (data) =>
  ['target', 'countryCodes', 'region', 'deadline'].some((field) => data[field] !== undefined);

/**
 * The countries a REGION goal covers. `countriesByContinent`: continent -> its codes (special
 * places and the UK's nations among them). On a map that splits the UK (`splitUk`), the
 * nations stand in for the UK; otherwise the UK is one.
 */
export function regionCodes(region, countriesByContinent, splitUk = false) {
  if (REGIONS[region]) return regionCodesOnMap(region, splitUk);
  return (countriesByContinent.get(region) ?? []).filter(
    (code) => !isSpecialPlace(code) && !isRegionPlace(code) && (splitUk ? code !== UK : !isUkNation(code))
  );
}

// The end of a deadline's day, UTC
const endOfDay = (date) => new Date(new Date(date).getTime() + DAY_MS - 1);

/**
 * How far a goal has got. Without a deadline, a country counts when it's marked visited
 * or lived, and every stamp counts. With one, a country counts when a photo taken by the
 * end of that day, or its visit's date, says it was reached by then: the visit's "First
 * went" day, else the day it was marked (19 Nov 2026, the user's decision: a goal moved only
 * with photos, and looked stuck when a country was marked by hand). Stamps by their photos.
 * @param {object} goal `{ kind, target, countryCodes, region, deadline }`
 * @param {object} facts
 * @param {Set<string>} facts.visited
 * @param {Map<string, Date>} facts.firstPhotoAt each country's earliest photo (shotAt)
 * @param {Map<string, Date>} [facts.firstVisitAt] each visited or lived-in country's date:
 *   its "First went" day, else when it was marked
 * @param {{ firstShotAt: Date }[]} facts.stamps
 * @param {Map<string, string[]>} facts.countriesByContinent
 * @param {boolean} facts.splitUk the map shows the UK as its four nations: they count as
 *   countries one each, and a goal naming the UK is met by any of them; on a map that
 *   doesn't, a goal naming a nation is met by the UK
 * @param {Date} now
 * @returns {{ have: number, need: number, met: boolean, missed: boolean, done?: string[] }}
 */
export function goalProgress(goal, facts, now = new Date()) {
  const deadline = goal.deadline ? endOfDay(goal.deadline) : null;
  const splitUk = Boolean(facts.splitUk);
  const firstVisitAt = facts.firstVisitAt ?? new Map();
  const byDeadline = (date) => Boolean(date) && date.getTime() <= deadline.getTime();
  const placeDone = (code) => {
    if (!deadline) return facts.visited.has(code);
    return byDeadline(facts.firstPhotoAt.get(code)) || (facts.visited.has(code) && byDeadline(firstVisitAt.get(code)));
  };
  const countryDone = (code) => {
    const place = placeOnMap(code, splitUk);
    return placeDone(place) || (splitUk && place === UK && UK_NATION_CODES.some(placeDone));
  };

  let have;
  let need;
  let done;
  if (goal.kind === 'COUNTRY_COUNT') {
    const codes = deadline ? [...new Set([...facts.firstPhotoAt.keys(), ...facts.visited])] : [...facts.visited];
    have = countedCountryCodes(
      codes.filter((code) => !isSpecialPlace(code) && placeDone(code)),
      splitUk
    ).length;
    need = goal.target;
  } else if (goal.kind === 'LANDMARK_COUNT') {
    have = facts.stamps.filter((stamp) => !deadline || stamp.firstShotAt.getTime() <= deadline.getTime()).length;
    need = goal.target;
  } else {
    const codes = goal.kind === 'COUNTRY_LIST' ? goal.countryCodes : regionCodes(goal.region, facts.countriesByContinent, splitUk);
    done = codes.filter(countryDone);
    have = done.length;
    need = codes.length;
  }
  const met = need > 0 && have >= need;
  const missed = !met && Boolean(deadline) && now.getTime() > deadline.getTime();
  return { have: Math.min(have, need), need, met, missed, ...(done ? { done } : {}) };
}
