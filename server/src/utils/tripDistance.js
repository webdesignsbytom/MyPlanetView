// The distance travelled (docs/API.md "Stats"), one rule for every page that shows it: the
// statistics, the passport, vs, friends challenges and the year in travel (2 Jan 2027, the user:
// "all stats should match and be correct"). It joins two wishes of the user's: 22 Dec 2026, "people
// travel in other ways. it should be a calculation of flights, trip stops between place in any
// way", and 24 Nov 2026, a map of many countries shouldn't show only its one trip. So it adds up:
// - each completed trip's route, great circle: home, its stops in order, home again (with no home,
//   stop to stop), however travelled;
// - every flight in the flight log, its own distance;
// - but never a journey twice: a leg of a trip that its flights flew (one flight, or connecting
//   ones) counts as those flights only;
// - and home and back to each place visited that no completed trip and no flight reached.
// Each part has its day, so a range (the year in travel) takes those in it: a leg its arriving
// stop's day (else its trip's first; home again, its last), a flight the day flown, a place no trip
// reached the day it was first visited (none: all time only).
//
// A stop is at its landmark, else the town it names (its country's capitals and airports'
// cities), else its place's pin; a stop with neither is passed over when the trip has another
// stop placed in its country. Places are where their pins are, so the distance is "about".
//
// Pure.
import AIRPORTS from '../data/airports.json' with { type: 'json' };
import { CAPITALS } from './capitals.js';
import { toDateOnly } from './dates.js';
import { distanceKm } from './distance.js';
import { placeOnMap } from './ukNations.js';
import { PARENT_PLACE } from './specialPlaces.js';
import { DAY_MS } from './time.js';

// An airport's row: [name, city, place, latitude, longitude, UK nation]
const AIRPORT_ROWS = AIRPORTS;

// ---- The same on both sides from here ----

// A flown leg's airports are within this of its stops when both are in one country
export const FLOWN_NEAR_KM = 300;

const airportAt = (code) => {
  const row = code ? AIRPORT_ROWS[String(code).toUpperCase()] : null;
  return row ? { place: row[2], latitude: row[3], longitude: row[4], nation: row[5] } : null;
};

// "São Paulo", "sao paulo " and "Sao-Paulo" alike
const nameKey = (text) =>
  String(text ?? '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, ' ')
    .trim();

let towns = null;
// Each place's towns by name: its capitals first, then its airports' cities
function lookups() {
  if (towns) return { towns };
  towns = new Map();
  // By its whole name and by the part before a comma or bracket ("Nice, Alpes-Maritimes" is Nice)
  const add = (codes, name, latitude, longitude) => {
    const keys = new Set([nameKey(name), nameKey(String(name ?? '').split(/[,(]/)[0])].filter(Boolean));
    for (const key of keys) for (const code of codes) if (code && !towns.has(`${code}|${key}`)) towns.set(`${code}|${key}`, { latitude, longitude });
  };
  for (const capital of CAPITALS) add([capital.countryCode, capital.nation], capital.name, capital.lat, capital.lng);
  for (const row of Object.values(AIRPORT_ROWS)) add([row[2], row[5]], row[1], row[3], row[4]);
  // Last, the first word of an airport's name, for the cities whose airports sit in a town of
  // their own ("Milan Malpensa International Airport" is Milan's; its city is Ferno)
  for (const row of Object.values(AIRPORT_ROWS)) add([row[2], row[5]], String(row[0]).split(/[\s,(–-]/)[0], row[3], row[4]);
  return { towns };
}

const dayOf = (value) => {
  if (!value) return null;
  const day = value instanceof Date ? toDateOnly(value) : String(value).slice(0, 10);
  return /^\d{4}-\d{2}-\d{2}$/.test(day) ? day : null;
};

/**
 * The town a stop names in its place (its capitals, then its airports' cities): `{ latitude,
 * longitude }`, or null (1 Jan 2027, the browser test run's finding 36: an imported "Lisbon, then
 * Porto" sat on Portugal's pin and added nothing).
 */
export const townPosition = (countryCode, placeName) =>
  countryCode && placeName ? (lookups().towns.get(`${countryCode}|${nameKey(placeName)}`) ?? null) : null;

// The country a place is a journey to: a region its country's, the South Pole Antarctica's, a UK
// nation the UK's
export const journeyOf = (code) => placeOnMap(PARENT_PLACE[code] ?? code, false);

const isPoint = (p) => Number.isFinite(p?.latitude) && Number.isFinite(p?.longitude);
const pointOf = (p) => ({ latitude: p.latitude, longitude: p.longitude });

/**
 * Where a stop is exactly, or null: its own spot (`latitude`, `longitude`), else its landmark's
 * (`landmark`, or `landmarkPositions` by `landmarkId`), else the town it names.
 */
export function stopSpot(stop, landmarkPositions = new Map()) {
  if (isPoint(stop)) return pointOf(stop);
  const landmark = isPoint(stop.landmark) ? stop.landmark : stop.landmarkId ? landmarkPositions.get(stop.landmarkId) : null;
  if (isPoint(landmark)) return pointOf(landmark);
  return townPosition(stop.countryCode, stop.placeName);
}

/**
 * A trip's stops in order, each `{ code, day, at }`: at its spot (stopSpot), else its place's pin;
 * but a stop with neither spot is passed over when another stop of the trip has one in its place,
 * so "Lisbon, Sintra, Porto" doesn't go back to Portugal's pin in between.
 */
export function tripPlaces(trip, positions = new Map(), landmarkPositions = new Map()) {
  const stops = [...(trip.stops ?? [])].sort((a, b) => (a.position ?? 0) - (b.position ?? 0)).map((stop) => ({ stop, at: stopSpot(stop, landmarkPositions) }));
  const placedIn = new Set(stops.filter((s) => s.at).map((s) => s.stop.countryCode));
  return stops
    .map(({ stop, at }) => ({ code: stop.countryCode, day: dayOf(stop.arriveOn), at: at ?? (placedIn.has(stop.countryCode) ? null : (positions.get(stop.countryCode) ?? null)) }))
    .filter((place) => place.at);
}

/** A trip's first and last days ("YYYY-MM-DD"): its own dates, else its stops'; null when none. */
function tripSpan(trip) {
  const stopDays = (trip.stops ?? [])
    .flatMap((s) => [dayOf(s.arriveOn), dayOf(s.leaveOn)])
    .filter(Boolean)
    .sort();
  const first = dayOf(trip.startDate) ?? stopDays[0] ?? dayOf(trip.endDate);
  if (!first) return null;
  const last = dayOf(trip.endDate) ?? stopDays.at(-1) ?? first;
  return [first, last < first ? first : last];
}

// How many connecting flights can fly one leg (London, Dubai, Sydney is two)
export const FLOWN_CHAIN_MAX = 3;

const daysApart = (a, b) => (Date.parse(b) - Date.parse(a)) / DAY_MS;
const inPlace = (airport, code) => airport.place === code || airport.nation === code || journeyOf(airport.place) === journeyOf(code);

/**
 * The flights that flew the leg from `a` to `b` (each `{ code, at }`), from the trip's `flights` in
 * the order flown, none already `used`: one flight, or connecting ones (each leaving the airport the
 * one before landed at, that day or the next), at most FLOWN_CHAIN_MAX. Within one country the
 * first leaves within FLOWN_NEAR_KM of `a` and the last lands within it of `b`. -> [] when none
 */
function flightsFlying(a, b, flights, used) {
  const same = journeyOf(a.code) === journeyOf(b.code);
  const starts = (f) => inPlace(f.from, a.code) && (!same || distanceKm(f.from, a.at) <= FLOWN_NEAR_KM);
  const ends = (f) => inPlace(f.to, b.code) && (!same || distanceKm(f.to, b.at) <= FLOWN_NEAR_KM);
  const follow = (chain) => {
    const last = chain.at(-1);
    if (ends(last)) return chain;
    if (chain.length >= FLOWN_CHAIN_MAX) return null;
    for (const next of flights) {
      if (used.has(next) || chain.includes(next) || next.fromAirport !== last.toAirport || !next.day || !last.day) continue;
      const gap = daysApart(last.day, next.day);
      if (gap < 0 || gap > 1) continue;
      const found = follow([...chain, next]);
      if (found) return found;
    }
    return null;
  };
  for (const first of flights) {
    if (used.has(first) || !starts(first)) continue;
    const found = follow([first]);
    if (found) return found;
  }
  return [];
}

/**
 * Every part of the distance travelled, each with its day: `[{ kind: 'leg' | 'flight' |
 * 'untripped', key, tripId, day, km }]` (`day` "YYYY-MM-DD", null when it has none).
 * @param {object} input
 * @param {object[]} input.trips the completed trips: `{ id, startDate, endDate, countryCodes?, stops:
 *   [{ position, countryCode, latitude?, longitude?, landmark? | landmarkId?, placeName?, arriveOn?, leaveOn? }] }`
 * @param {object[]} input.flights the flight log: `{ id, tripId, flownOn, fromAirport, toAirport, distanceKm }`
 * @param {(string | { countryCode, firstVisitedOn? })[]} input.visits the places counted visited
 * @param {Map<string, { latitude, longitude }>} input.positions each place's pin
 * @param {Map<string, { latitude, longitude }>} [input.landmarkPositions] for stops with only a landmarkId
 * @param {string|null} input.homeCountryCode the map's home (travelStats.js homeOf)
 */
export function travelJourneys({ trips = [], flights = [], visits = [], positions = new Map(), landmarkPositions = new Map(), homeCountryCode = null }) {
  const home = homeCountryCode ? (positions.get(homeCountryCode) ?? null) : null;
  const logged = flights
    .map((flight, i) => ({
      key: flight.id ?? `flight:${i}`,
      tripId: flight.tripId ?? null,
      day: dayOf(flight.flownOn),
      fromAirport: flight.fromAirport,
      toAirport: flight.toAirport,
      from: airportAt(flight.fromAirport),
      to: airportAt(flight.toAirport),
      km: Number(flight.distanceKm) || 0,
    }))
    .sort((a, b) => String(a.day ?? '').localeCompare(String(b.day ?? '')));
  const used = new Set();
  const parts = [];
  for (const trip of trips) {
    const places = tripPlaces(trip, positions, landmarkPositions);
    if (!places.length) continue;
    const span = tripSpan(trip);
    const path = home ? [{ code: homeCountryCode, day: null, at: home }, ...places, { code: homeCountryCode, day: span?.[1] ?? null, at: home }] : places;
    // Its own flights, and those on no trip flown during it
    const theirs = logged.filter((f) => f.from && f.to && (f.tripId ? f.tripId === trip.id : Boolean(span && f.day && f.day >= span[0] && f.day <= span[1])));
    for (let i = 1; i < path.length; i += 1) {
      const [a, b] = [path[i - 1], path[i]];
      const km = distanceKm(a.at, b.at);
      if (!(km > 0)) continue;
      const flown = flightsFlying(a, b, theirs, used);
      if (flown.length) {
        for (const f of flown) used.add(f);
        continue;
      }
      parts.push({ kind: 'leg', key: `${trip.id}:${i}`, tripId: trip.id ?? null, day: b.day ?? span?.[0] ?? null, km });
    }
  }
  for (const f of logged) parts.push({ kind: 'flight', key: f.key, tripId: f.tripId, day: f.day, km: f.km });
  return [...parts, ...untrippedJourneys({ trips, logged, visits, positions, homeCountryCode, home })];
}

/**
 * Home and back to each place visited that no completed trip and no flight reached (24 Nov 2026,
 * the user's report: a map with 12 countries said 3,500 km, its one completed trip): one journey a
 * country, to the furthest of its places (Hawaii for the US when both are), never to home's own,
 * on the day its first place was first visited. Nothing without a home.
 */
function untrippedJourneys({ trips, logged, visits, positions, homeCountryCode, home }) {
  if (!home) return [];
  const homeJourney = journeyOf(homeCountryCode);
  const reached = new Set(
    [
      ...trips.flatMap((trip) => [...(trip.countryCodes ?? []), ...(trip.stops ?? []).map((s) => s.countryCode)]),
      ...logged.flatMap((f) => [f.from?.place, f.to?.place]),
    ]
      .filter(Boolean)
      .map(journeyOf),
  );
  const byJourney = new Map();
  for (const visit of visits) {
    const code = typeof visit === 'string' ? visit : visit?.countryCode;
    const journey = code ? journeyOf(code) : null;
    const point = code ? positions.get(code) : null;
    if (!journey || journey === homeJourney || reached.has(journey) || !point) continue;
    const kept = byJourney.get(journey) ?? { km: 0, day: null };
    const day = typeof visit === 'string' ? null : dayOf(visit.firstVisitedOn);
    byJourney.set(journey, { km: Math.max(kept.km, distanceKm(home, point)), day: day && (!kept.day || day < kept.day) ? day : kept.day });
  }
  return [...byJourney]
    .filter(([, journey]) => journey.km > 0)
    .map(([journey, { km, day }]) => ({ kind: 'untripped', key: `untripped:${journey}`, tripId: null, day, km: 2 * km }));
}

/** Is a part's day in `range` (`{ from, to }`, to not included; null: all time)? */
export const partInRange = (part, range) => {
  if (!range) return true;
  const from = dayOf(range.from);
  const to = dayOf(range.to);
  return Boolean(part.day && from && to && part.day >= from && part.day < to);
};

/** The distance travelled in whole km (travelJourneys' input), all time or in `range`. */
export const distanceTravelledKm = (input, range = null) =>
  Math.round(
    travelJourneys(input)
      .filter((part) => partInRange(part, range))
      .reduce((sum, part) => sum + part.km, 0),
  );
