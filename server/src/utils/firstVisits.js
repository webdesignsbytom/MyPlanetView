// "First went" from trips and flights (2 Jan 2027, the browser test run's finding 22: a flight to
// Paris on 14 June 2024 left France's "First went" on a photo's 15 June, and Slovenia, on a trip
// completed in September 2024, got no day from it). A visit's `firstVisitedOn` is stored: a photo
// gives it its day where the visit has none or a later one (domain/maps.js markPhotoPlaceInDB), and
// so now do a completed trip's stops (each one's arrival, else the trip's start, as imports and
// travel copies already did) and a flight (the day it landed in its country). When a stop or a
// flight goes or moves, a visit dated by its old day takes the earliest day the map still has for
// it (photos, completed trips, flights), or none. A day typed by hand stays until something earlier
// comes, as with photos. Pure, so tested on its own (tests/firstVisits.test.js).
import { UK, UK_NATION_CODES, placeOnMap } from './ukNations.js';
import { PARENT_PLACE, withParentPlaces } from './specialPlaces.js';
import { airportByCode } from './flights.js';
import { dayStartOf, toDateOnly } from './dates.js';
import { DAY_MS } from './time.js';

// As a photo's (utils/photoDay.js): a day before 1900 or after tomorrow dates no visit (a camera
// never set, a trip marked done before it happened, a flight logged before it's flown)
export const EARLIEST_VISIT_DAY = Date.UTC(1900, 0, 1);

/** A day that can date a visit, as 'YYYY-MM-DD' (its UTC day), or null. */
export function visitDay(value, now = new Date()) {
  if (value === null || value === undefined || value === '') return null;
  const time = new Date(value).getTime();
  if (!Number.isFinite(time)) return null;
  const day = dayStartOf(time);
  if (day < EARLIEST_VISIT_DAY || day > now.getTime() + DAY_MS) return null;
  return toDateOnly(day);
}

/** A completed trip's stop's day: its arrival, else the trip's start. -> 'YYYY-MM-DD' or null */
export const stopDay = (stop, trip, now = new Date()) => visitDay(stop?.arriveOn ?? trip?.startDate ?? null, now);

/** The place a flight landed in, as a map keeps places (a UK airport's nation on a split map), or null. */
export function flightPlace(toAirport, splitUk) {
  const airport = airportByCode(toAirport);
  if (!airport?.place) return null;
  return placeOnMap(splitUk && airport.nation ? airport.nation : airport.place, Boolean(splitUk));
}

// The places a day dates on a map: its place as the map keeps it, and the one that's in (the
// South Pole's Antarctica)
const placesOf = (code, splitUk) => (code ? withParentPlaces([placeOnMap(code, Boolean(splitUk))]) : []);

/** `[{ code, day }]` -> Map(place -> its earliest 'YYYY-MM-DD'), as the map keeps places. */
export function earliestDayByPlace(entries, splitUk) {
  const earliest = new Map();
  for (const { code, day } of entries) {
    if (!day) continue;
    for (const place of placesOf(code, splitUk)) {
      const kept = earliest.get(place);
      if (!kept || day < kept) earliest.set(place, day);
    }
  }
  return earliest;
}

/** `[{ code, day }]` -> Map(place -> Set of 'YYYY-MM-DD'), as the map keeps places. */
export function daysByPlace(entries, splitUk) {
  const days = new Map();
  for (const { code, day } of entries) {
    if (!day) continue;
    for (const place of placesOf(code, splitUk)) days.set(place, new Set([...(days.get(place) ?? []), day]));
  }
  return days;
}

/**
 * The codes rows can be kept under that date these places on a map: each place, the places in it
 * (the South Pole in Antarctica, a region in its country) and, on a map that doesn't split the UK,
 * its nations (the stops of a trip added from a map that does).
 */
export function sourceCodesFor(places, splitUk) {
  const codes = new Set(places);
  for (const [child, parent] of Object.entries(PARENT_PLACE)) if (codes.has(parent)) codes.add(child);
  if (!splitUk && codes.has(UK)) for (const nation of UK_NATION_CODES) codes.add(nation);
  return [...codes];
}

const storedDay = (visit) => (visit.firstVisitedOn ? toDateOnly(visit.firstVisitedOn) : null);

/** Is the visit dated by one of the days that went (so the earliest day left must be read)? */
export const datedByGone = (visit, gone) => {
  const day = storedDay(visit);
  return Boolean(day && gone.get(visit.countryCode)?.has(day));
};

/**
 * The visits' new "First went" days. `visits`: `[{ countryCode, firstVisitedOn }]`, visited or
 * lived in; `added`: Map(place -> day), the days just given (earliestDayByPlace); `gone`: Map(place
 * -> Set(day)), the days just taken away or moved (daysByPlace); `remaining`: Map(place -> day), the
 * earliest day the map still has for each place a day went from (photos, completed trips, flights).
 * A visit dated by a day that went takes the earliest left, or none; then a day given that's
 * earlier than what it has becomes its own.
 * -> `[{ countryCode, from, firstVisitedOn }]`, days as 'YYYY-MM-DD' or null (`from`: what it had)
 */
export function firstVisitUpdates(visits, { added = new Map(), gone = new Map(), remaining = new Map() } = {}) {
  const updates = [];
  for (const visit of visits) {
    const from = storedDay(visit);
    let next = datedByGone(visit, gone) ? (remaining.get(visit.countryCode) ?? null) : from;
    const day = added.get(visit.countryCode);
    if (day && (!next || day < next)) next = day;
    if (next !== from) updates.push({ countryCode: visit.countryCode, from, firstVisitedOn: next });
  }
  return updates;
}
