// The richer travel stats (docs/API.md "Stats"; 21 Nov 2026, the user's wish): how much of
// the world, the days away (each year's, each place's and the longest trip's too, 23 Nov
// 2026), the distance travelled and the place furthest from home. Pure,
// so tested on its own (tests/travelStats.test.js).
//
// Places are where their pins are (each place's pin turned back into a position:
// utils/projection.js positionFromMap), so the distances are "about". The distance travelled is
// the one rule in utils/tripDistance.js (2 Jan 2027).
import { placeOnMap } from './ukNations.js';
import { DAY_MS } from './time.js';
import { distanceKm } from './distance.js';
import { distanceTravelledKm } from './tripDistance.js';

// A date (a Date or "YYYY-MM-DD…") as a day number, or null
function dayOf(value) {
  if (!value) return null;
  const text = value instanceof Date ? value.toISOString() : String(value);
  const time = Date.parse(text.slice(0, 10));
  return Number.isFinite(time) ? Math.floor(time / DAY_MS) : null;
}

/**
 * A trip's days, `[first, last]` as day numbers (both included): its own dates, else its
 * stops' first and last; null when nothing is dated.
 */
export function tripDays(trip) {
  const stopDays = (trip.stops ?? []).flatMap((s) => [dayOf(s.arriveOn), dayOf(s.leaveOn)]).filter((d) => d !== null);
  const first = dayOf(trip.startDate) ?? (stopDays.length ? Math.min(...stopDays) : null) ?? dayOf(trip.endDate);
  if (first === null) return null;
  const last = dayOf(trip.endDate) ?? (stopDays.length ? Math.max(...stopDays) : first);
  return [first, Math.max(first, last)];
}

/** Days away: every day of the completed trips, a day two trips share counted once. */
export function daysAway(trips) {
  const ranges = trips
    .map(tripDays)
    .filter(Boolean)
    .sort((a, b) => a[0] - b[0]);
  let total = 0;
  let end = -Infinity;
  for (const [first, last] of ranges) {
    if (last <= end) continue;
    total += last - Math.max(first, end + 1) + 1;
    end = last;
  }
  return total;
}

// Day ranges joined where they overlap or touch, in order
function mergedDays(ranges) {
  const merged = [];
  for (const [first, last] of [...ranges].sort((a, b) => a[0] - b[0])) {
    const prev = merged.at(-1);
    if (prev && first <= prev[1] + 1) prev[1] = Math.max(prev[1], last);
    else merged.push([first, last]);
  }
  return merged;
}

const yearOfDay = (day) => new Date(day * DAY_MS).getUTCFullYear();

/**
 * Days away in each calendar year (23 Nov 2026, the user's wish), newest first: a trip over
 * New Year counts in both, a day two trips share once. -> `[{ year, days }]`
 */
export function daysByYear(trips) {
  const totals = new Map();
  for (const [first, last] of mergedDays(trips.map(tripDays).filter(Boolean))) {
    for (let day = first; day <= last; ) {
      const year = yearOfDay(day);
      const end = Math.min(last, Date.UTC(year + 1, 0, 1) / DAY_MS - 1);
      totals.set(year, (totals.get(year) ?? 0) + end - day + 1);
      day = end + 1;
    }
  }
  return [...totals].map(([year, days]) => ({ year, days })).sort((a, b) => b.year - a.year);
}

/**
 * Each stop's days, `[first, last]`, in its trip's order: its own dates; a stop with only its
 * arrival stays until the next stop's arrival (the day of travel counts in both places), else
 * until the trip ends. Stops with no dates are left out.
 */
function stopRanges(trip) {
  const stops = [...(trip.stops ?? [])].sort((a, b) => a.position - b.position);
  const tripEnd = tripDays(trip)?.[1] ?? null;
  return stops.flatMap((stop, i) => {
    const arrive = dayOf(stop.arriveOn);
    const leave = dayOf(stop.leaveOn);
    const first = arrive ?? leave;
    if (first === null) return [];
    const nextArrive = stops.slice(i + 1).map((s) => dayOf(s.arriveOn)).find((d) => d !== null) ?? null;
    const last = leave ?? nextArrive ?? tripEnd ?? first;
    return [{ countryCode: stop.countryCode, range: [first, Math.max(first, last)] }];
  });
}

/**
 * The days spent in each place (23 Nov 2026, the user's wish): a trip to one place gives it
 * every day of the trip; a trip to several gives each place its stops' days (stopRanges). A
 * day in two places counts in each, a day two trips share once. Most days first, then by code.
 * -> `[{ countryCode, days }]`
 */
export function daysByPlace(trips) {
  const ranges = new Map();
  const add = (code, range) => ranges.set(code, [...(ranges.get(code) ?? []), range]);
  for (const trip of trips) {
    const places = new Set((trip.stops ?? []).map((s) => s.countryCode));
    if (places.size === 1) {
      const days = tripDays(trip);
      if (days) add([...places][0], days);
      continue;
    }
    for (const { countryCode, range } of stopRanges(trip)) add(countryCode, range);
  }
  return [...ranges]
    .map(([countryCode, list]) => ({ countryCode, days: mergedDays(list).reduce((sum, [first, last]) => sum + last - first + 1, 0) }))
    .sort((a, b) => b.days - a.days || a.countryCode.localeCompare(b.countryCode));
}

/**
 * The share of a life spent away (23 Nov 2026, the user's wish): `days` away over the days
 * from `birthDate` to `today`, both included, as a percentage with one decimal (at most 100).
 * Null without a date of birth, or one after today.
 */
export function lifeAwayShare(days, birthDate, today = new Date()) {
  const born = dayOf(birthDate);
  const now = dayOf(today);
  if (born === null || now === null || now < born) return null;
  return Math.min(100, Math.round((1000 * (days || 0)) / (now - born + 1)) / 10);
}

/** The longest trip with dates: `{ tripId, title, days }` (the first of equals), or null. */
export function longestTrip(trips) {
  let best = null;
  for (const trip of trips) {
    const range = tripDays(trip);
    if (!range) continue;
    const days = range[1] - range[0] + 1;
    if (!best || days > best.days) best = { tripId: trip.id ?? null, title: trip.title ?? '', days };
  }
  return best;
}

/**
 * The map's home: its own setting (`homeCountryCode`), else the owner's own traveller's home (11
 * Dec 2026: a traveller's own, where they live), else their birth country, else the first
 * traveller's home, else the first traveller's birth country. -> a code, or null
 */
export function homeOf({ homeCountryCode = null, ownerId = null, travellers = [] }) {
  if (homeCountryCode) return homeCountryCode;
  const own = ownerId ? travellers.find((t) => t.userId === ownerId) : null;
  return (
    own?.homeCountryCode ??
    own?.birthCountryCode ??
    travellers.find((t) => t.homeCountryCode)?.homeCountryCode ??
    travellers.find((t) => t.birthCountryCode)?.birthCountryCode ??
    null
  );
}

/**
 * The visited place furthest from home (`codes`: the places counted visited), leaving out
 * home itself and what's part of it (the UK's nations, a country's regions).
 * -> `{ countryCode, km }`, or null
 */
export function furthestFromHome(codes, positions, homeCode) {
  const home = homeCode ? positions.get(homeCode) : null;
  if (!home) return null;
  let best = null;
  for (const code of new Set(codes)) {
    if (placeOnMap(code, false) === homeCode) continue;
    const point = positions.get(code);
    if (!point) continue;
    const km = distanceKm(home, point);
    if (!best || km > best.km) best = { countryCode: code, km };
  }
  return best && { countryCode: best.countryCode, km: Math.round(best.km) };
}

/**
 * The extra stats: `{ homeCountryCode, daysAway, daysByYear, daysByPlace, longestTrip,
 * distanceKm, furthest }`.
 * @param {object} input
 * @param {{ id, title, startDate, endDate, stops: { position, countryCode, placeName, arriveOn, leaveOn, landmark }[] }[]} input.completedTrips
 * @param {string[]} input.visitedCodes the places counted visited (visited or lived)
 * @param {Map<string, { latitude: number, longitude: number }>} input.positions each place's pin
 * @param {string|null} input.homeCountryCode the map's home (homeOf)
 * @param {{ tripId, flownOn, fromAirport, toAirport, distanceKm }[]} input.flights the flight log
 */
export function travelExtras({ completedTrips = [], visitedCodes = [], positions = new Map(), homeCountryCode = null, flights = [] }) {
  // The one rule every page counts the distance by (2 Jan 2027, the user: "all stats should match
  // and be correct"): the trips' routes, the flights, each journey once, and home and back to
  // every other place visited (utils/tripDistance.js)
  const km = distanceTravelledKm({ trips: completedTrips, flights, visits: visitedCodes, positions, homeCountryCode });
  return {
    homeCountryCode,
    daysAway: daysAway(completedTrips),
    // Time away in more detail (23 Nov 2026, the user's wish)
    daysByYear: daysByYear(completedTrips),
    daysByPlace: daysByPlace(completedTrips),
    longestTrip: longestTrip(completedTrips),
    distanceKm: km,
    furthest: furthestFromHome(visitedCodes, positions, homeCountryCode),
  };
}
