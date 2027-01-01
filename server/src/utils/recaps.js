// "Your year in travel" (docs/API.md "Year in travel"; 21 Nov 2026, the user's wish, from the
// business review: a recap each December, made to share, as Polarsteps' Unpacked is): what a
// map holds for one calendar year (UTC), counted from what the caller may see. Pure, so tested
// on its own (tests/recaps.test.js); domain/recaps.js loads the rows.
import { COUNTED_VISIT_STATUSES, parseDateOnly, toDateOnly } from './travelValidation.js';
import { isSpecialPlace } from './specialPlaces.js';
import { isRegion } from './regionPlaces.js';
import { countedCountryCodes } from './ukNations.js';
import { DAY_MS } from './time.js';

export const RECAP_FIRST_YEAR = 1900;
// How many of each the reply lists (the counts are whole)
export const RECAP_TOP_COUNTRIES = 3;
export const RECAP_HIGHLIGHTS = 6;
export const RECAP_STAMPS_LISTED = 12;
export const RECAP_MOMENTS_LISTED = 8;

/** A year from a request: a whole number from 1900 to next year, else null. */
export function parseRecapYear(value, now = new Date()) {
  const year = typeof value === 'number' ? value : /^\d{4}$/.test(String(value ?? '')) ? Number(value) : NaN;
  return Number.isInteger(year) && year >= RECAP_FIRST_YEAR && year <= now.getUTCFullYear() + 1 ? year : null;
}

/** The year as a time range, UTC: `{ from, to }` (to not included). */
export const yearRange = (year) => ({ from: new Date(Date.UTC(year, 0, 1)), to: new Date(Date.UTC(year + 1, 0, 1)) });

// A range's longest: a year with a 29 February in it (8 Dec 2026, the user's wish: the year
// since a birthday, as the New Year's is the calendar year)
export const RECAP_RANGE_MAX_DAYS = 366;

// A day as `YYYY-MM-DD` (UTC midnight), a real date, else null
const dayOf = (value) => (typeof value === 'string' && value ? parseDateOnly(value).value ?? null : null);

/**
 * A range from a request, `from` and `to` as days (`to` not included: the year since a
 * birthday runs up to the day before the next), from 1 day to RECAP_RANGE_MAX_DAYS long, from
 * 1900 up to next year as parseRecapYear's. -> `{ from, to }` (UTC midnights), else null.
 */
export function parseRecapRange({ from, to } = {}, now = new Date()) {
  const start = dayOf(from);
  const end = dayOf(to);
  if (!start || !end || end <= start) return null;
  if ((end - start) / DAY_MS > RECAP_RANGE_MAX_DAYS) return null;
  if (start.getUTCFullYear() < RECAP_FIRST_YEAR || end > Date.UTC(now.getUTCFullYear() + 2, 0, 1)) return null;
  return { from: start, to: end };
}

const inRange = (date, { from, to }) => Boolean(date) && new Date(date) >= from && new Date(date) < to;

/**
 * The trips the year counts: done or under way, and in the year by their dates (a start or
 * end in it, or running through it). -> each with `codes`, the countries of its stops in the
 * year (a stop with no date counts with its trip).
 */
export const tripsInYear = (trips, year) => tripsInRange(trips, yearRange(year));

/** tripsInYear's, for any range (`{ from, to }`, to not included). */
export function tripsInRange(trips, range) {
  return trips
    .filter((trip) => trip.status === 'COMPLETED' || trip.status === 'ACTIVE')
    .filter((trip) => {
      const start = trip.startDate ? new Date(trip.startDate) : null;
      const end = trip.endDate ? new Date(trip.endDate) : start;
      if (!start && !end) return trip.stops.some((stop) => inRange(stop.arriveOn, range));
      return (start ?? end) < range.to && (end ?? start) >= range.from;
    })
    .map((trip) => ({
      ...trip,
      codes: trip.stops.filter((stop) => !stop.arriveOn || inRange(stop.arriveOn, range)).map((stop) => stop.countryCode),
    }));
}

/**
 * The year's places and counts:
 * - places: every place it touched (photos and videos shot that year, its trips' stops,
 *   moments dated that year, countries first visited that year), as the map keeps them;
 * - countries: those that count as countries (utils/ukNations.js), special places apart;
 * - newCountries: countries first visited that year (a visit's firstVisitedOn);
 * - continents: of the countries and special places (a region's country gives its own).
 * - firstReached: `[{ countryCode, on }]`, the day each place was first reached in it (`on`
 *   "YYYY-MM-DD"; places with no day left out), as the places are listed: the earliest of its
 *   photos (a group's `firstShotAt`), its trips' stops (a stop's day, else its trip's start, else
 *   the range's first day for a trip begun before it), its moments' days and its first visit. For
 *   the year cover's months and countries (22 Dec 2026, the user's wish: the share card designs).
 * `photoGroups`: `[{ countryCode, kind, count, firstShotAt? }]`; `visits`: `[{ countryCode,
 * status, firstVisitedOn }]`; `trips`: tripsInYear's (each trip's `countryCodes` in the reply are
 * its `codes`, each once); `moments`: `[{ countryCode, happenedOn? }]`; `ticks`: the landmarks
 * ticked "been here" on a day in it, `[{ countryCode, beenOn }]`, each at its place on the map
 * (2 Jan 2027, the user: a tick's date lets the year count it; a landmark seen is a place been to,
 * as a photo's is).
 * A calendar `year`, or any `range` (`{ from, to }`: the year since a birthday), whose reply has
 * `year` null; either way `from` and `to` (days, `to` not included).
 */
export function buildRecap({
  year = null,
  range: given = null,
  splitUk = false,
  photoGroups = [],
  visits = [],
  trips = [],
  moments = [],
  ticks = [],
  continentByCode = new Map(),
}) {
  const range = given ?? yearRange(year);
  const firstVisits = visits
    .filter((visit) => COUNTED_VISIT_STATUSES.includes(visit.status) && inRange(visit.firstVisitedOn, range))
    .map((visit) => visit.countryCode);
  const rangeTicks = ticks.filter((tick) => tick.countryCode && inRange(tick.beenOn, range));
  const places = new Set([
    ...photoGroups.filter((group) => group.countryCode && group.count > 0).map((group) => group.countryCode),
    ...trips.flatMap((trip) => trip.codes),
    ...moments.map((moment) => moment.countryCode).filter(Boolean),
    ...firstVisits,
    ...rangeTicks.map((tick) => tick.countryCode),
  ]);
  const list = [...places].sort();
  const countries = countedCountryCodes(list.filter((code) => !isSpecialPlace(code)), splitUk);
  const newCountries = countedCountryCodes(firstVisits.filter((code) => !isSpecialPlace(code)), splitUk).sort();
  const continents = new Set(list.filter((code) => !isRegion(code)).map((code) => continentByCode.get(code)).filter(Boolean));

  // The day each place was first reached in the range
  const firstOn = new Map();
  const reached = (code, date) => {
    if (!code || !date) return;
    const day = new Date(date);
    if (Number.isNaN(day.getTime()) || day >= range.to) return;
    const on = day < range.from ? range.from : day;
    if (!firstOn.has(code) || on < firstOn.get(code)) firstOn.set(code, on);
  };
  for (const group of photoGroups) if (group.count > 0) reached(group.countryCode, group.firstShotAt);
  for (const trip of trips) {
    const start = trip.startDate ?? null;
    if (trip.stops?.length) {
      for (const stop of trip.stops) if (!stop.arriveOn || inRange(stop.arriveOn, range)) reached(stop.countryCode, stop.arriveOn ?? start ?? range.from);
    } else for (const code of trip.codes) reached(code, start ?? range.from);
  }
  for (const moment of moments) reached(moment.countryCode, moment.happenedOn);
  for (const tick of rangeTicks) reached(tick.countryCode, tick.beenOn);
  for (const visit of visits) if (COUNTED_VISIT_STATUSES.includes(visit.status) && inRange(visit.firstVisitedOn, range)) reached(visit.countryCode, visit.firstVisitedOn);

  const photosByCountry = new Map();
  let photos = 0;
  let videos = 0;
  for (const group of photoGroups) {
    if (group.kind === 'VIDEO') videos += group.count;
    else {
      photos += group.count;
      if (group.countryCode) photosByCountry.set(group.countryCode, (photosByCountry.get(group.countryCode) ?? 0) + group.count);
    }
  }
  const topCountries = [...photosByCountry]
    .map(([countryCode, count]) => ({ countryCode, photos: count }))
    .sort((a, b) => b.photos - a.photos || a.countryCode.localeCompare(b.countryCode));

  return {
    year: given ? null : year,
    from: toDateOnly(range.from),
    to: toDateOnly(range.to),
    places: list,
    countries: countries.length,
    newCountries,
    specialPlaces: list.filter(isSpecialPlace).length,
    continents: continents.size,
    photos,
    videos,
    // Every country with photos, most first (the highlights take one photo from each)
    photoCountries: topCountries.map((row) => row.countryCode),
    topCountries: topCountries.slice(0, RECAP_TOP_COUNTRIES),
    moments: moments.length,
    trips: trips.map((trip) => ({
      id: trip.id,
      title: trip.title,
      status: trip.status,
      startDate: trip.startDate ?? null,
      endDate: trip.endDate ?? null,
      countryCodes: [...new Set(trip.codes)],
    })),
    firstReached: list.filter((code) => firstOn.has(code)).map((code) => ({ countryCode: code, on: toDateOnly(firstOn.get(code)) })),
  };
}

/**
 * The year's moments to list (22 Dec 2026, the user's wish: "can we add items for the moments as
 * well?"): the first RECAP_MOMENTS_LISTED by date (then title), each `{ id, kind, title,
 * happenedOn, datePrecision, countryCode }`, never its words or its spot. `moments` (the count)
 * stays whole beside it.
 */
export function momentListOf(rows) {
  return [...rows]
    .sort((a, b) => String(toDateOnly(a.happenedOn) ?? '').localeCompare(String(toDateOnly(b.happenedOn) ?? '')) || String(a.title).localeCompare(String(b.title)))
    .slice(0, RECAP_MOMENTS_LISTED)
    .map((row) => ({
      id: row.id,
      kind: row.kind,
      title: row.title,
      happenedOn: toDateOnly(row.happenedOn),
      datePrecision: row.datePrecision ?? null,
      countryCode: row.countryCode,
    }));
}

/**
 * The year's flights in numbers (22 Dec 2026, the user's wish: "airports stamps, flights taken,
 * distance travelled"): `{ count, distanceKm, airports, airlines }`, each airport (its stamp)
 * and airline counted once.
 */
export function flightsOf(rows) {
  const airports = new Set();
  const airlines = new Set();
  let distanceKm = 0;
  for (const row of rows) {
    airports.add(row.fromAirport);
    airports.add(row.toAirport);
    if (row.carrier) airlines.add(row.carrier);
    distanceKm += row.distanceKm || 0;
  }
  return { count: rows.length, distanceKm, airports: airports.size, airlines: airlines.size };
}

/**
 * The landmarks stamped in the year: `{ count, landmarks }` (A to Z, the first RECAP_STAMPS_LISTED),
 * from `rows` `[{ landmarkId, name, countryCode }]`: those confirmed on the year's photos and (2 Jan
 * 2027, the user: "so it can count them") those ticked "been here" on a day in it, each landmark
 * once however many photos or a tick stamp it.
 */
export function stampsOf(rows) {
  const byId = new Map();
  for (const row of rows) if (!byId.has(row.landmarkId)) byId.set(row.landmarkId, { id: row.landmarkId, name: row.name, countryCode: row.countryCode });
  const landmarks = [...byId.values()].sort((a, b) => a.name.localeCompare(b.name));
  return { count: landmarks.length, landmarks: landmarks.slice(0, RECAP_STAMPS_LISTED) };
}

/** Whether a year has anything to show. */
export const recapHasAnything = (recap) => Boolean(recap.places.length || recap.photos || recap.videos || recap.trips.length || recap.moments);
