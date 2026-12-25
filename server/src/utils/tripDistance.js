// The distance travelled on a range's trips (22 Dec 2026, the user's wish: "people travel in other
// ways. it should be a calculation of flights, trip stops between place in any way"): the great
// circle between each trip's stops in order, however they were travelled, leaving out the legs the
// flight log already holds (the recap adds its flights' distance itself). A leg counts in the range
// its arriving stop's day falls in (else its trip's first day).
//
// A stop's place: its landmark's position; else the town it names, found among its country's
// capitals and airports' cities; else, when nothing else on the trip is placed in its country, the
// country's main capital (a country alone, no town); else it's passed over.
//
// Pure. The client's mock keeps a copy (client/src/dev/mock/tripDistance.js): below the data, the
// two are the same; change both together.
import AIRPORTS from '../data/airports.json' with { type: 'json' };
import { CAPITALS } from './capitals.js';
import { distanceKm } from './travelStats.js';
import { toDateOnly } from './dates.js';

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
let capitals = null;
// Each place's towns by name (its capitals first, then its airports' cities), and its main capital
function lookups() {
  if (towns) return { towns, capitals };
  towns = new Map();
  capitals = new Map();
  // By its whole name and by the part before a comma or bracket ("Nice, Alpes-Maritimes" is Nice)
  const add = (codes, name, latitude, longitude) => {
    const keys = new Set([nameKey(name), nameKey(String(name ?? '').split(/[,(]/)[0])].filter(Boolean));
    for (const key of keys) for (const code of codes) if (code && !towns.has(`${code}|${key}`)) towns.set(`${code}|${key}`, { latitude, longitude });
  };
  for (const capital of CAPITALS) {
    add([capital.countryCode, capital.nation], capital.name, capital.lat, capital.lng);
    if (!capital.main) continue;
    for (const code of [capital.countryCode, capital.nation]) if (code && !capitals.has(code)) capitals.set(code, { latitude: capital.lat, longitude: capital.lng });
  }
  for (const row of Object.values(AIRPORT_ROWS)) add([row[2], row[5]], row[1], row[3], row[4]);
  // Last, the first word of an airport's name, for the cities whose airports sit in a town of
  // their own ("Milan Malpensa International Airport" is Milan's; its city is Ferno)
  for (const row of Object.values(AIRPORT_ROWS)) add([row[2], row[5]], String(row[0]).split(/[\s,(–-]/)[0], row[3], row[4]);
  return { towns, capitals };
}

const dayOf = (value) => {
  if (!value) return null;
  const day = value instanceof Date ? toDateOnly(value) : String(value).slice(0, 10);
  return /^\d{4}-\d{2}-\d{2}$/.test(day) ? day : null;
};

/** A stop's position: its landmark's, else the town it names in its country's, else null. */
function stopPosition(stop, landmarkPositions) {
  const landmark = stop.landmarkId ? landmarkPositions.get(stop.landmarkId) : null;
  if (landmark) return { latitude: landmark.latitude, longitude: landmark.longitude };
  return stop.placeName ? (lookups().towns.get(`${stop.countryCode}|${nameKey(stop.placeName)}`) ?? null) : null;
}

/** Whether one of the trip's flights (its own, or one with no trip flown during it) went from a to b. */
function flown(trip, a, b, flights) {
  const first = dayOf(trip.startDate) ?? dayOf(trip.endDate);
  const last = dayOf(trip.endDate) ?? first;
  const inCountry = (airport, stop) => airport.place === stop.countryCode || airport.nation === stop.countryCode;
  return flights.some((flight) => {
    const day = dayOf(flight.flownOn);
    const onTrip = flight.tripId ? flight.tripId === trip.id : Boolean(first && day && day >= first && day <= last);
    if (!onTrip) return false;
    const from = airportAt(flight.fromAirport);
    const to = airportAt(flight.toAirport);
    if (!from || !to || !inCountry(from, a.stop) || !inCountry(to, b.stop)) return false;
    return a.stop.countryCode !== b.stop.countryCode || (distanceKm(from, a.at) <= FLOWN_NEAR_KM && distanceKm(to, b.at) <= FLOWN_NEAR_KM);
  });
}

/**
 * The km travelled between the trips' stops in `range` (`{ from, to }`, to not included), the
 * flown legs left out, in whole km. `trips`: `[{ id, startDate, endDate, stops: [{ position,
 * countryCode, landmarkId, placeName, arriveOn }] }]`; `flights`: `[{ tripId, flownOn, fromAirport,
 * toAirport }]`; `landmarkPositions`: a Map of the stops' landmarks' `{ latitude, longitude }`.
 */
export function tripLegsKm({ trips = [], flights = [], range, landmarkPositions = new Map() }) {
  const from = dayOf(range?.from);
  const to = dayOf(range?.to);
  if (!from || !to) return 0;
  let km = 0;
  for (const trip of trips) {
    const stops = [...(trip.stops ?? [])].sort((a, b) => (a.position ?? 0) - (b.position ?? 0));
    const places = stops.map((stop) => ({ stop, at: stopPosition(stop, landmarkPositions) }));
    const placedIn = new Set(places.filter((place) => place.at).map((place) => place.stop.countryCode));
    const chain = places
      .map((place) => (place.at || placedIn.has(place.stop.countryCode) ? place : { ...place, at: lookups().capitals.get(place.stop.countryCode) ?? null }))
      .filter((place) => place.at);
    for (let i = 1; i < chain.length; i += 1) {
      const [a, b] = [chain[i - 1], chain[i]];
      const day = dayOf(b.stop.arriveOn) ?? dayOf(trip.startDate) ?? dayOf(trip.endDate);
      if (!day || day < from || day >= to || flown(trip, a, b, flights)) continue;
      km += distanceKm(a.at, b.at);
    }
  }
  return Math.round(km);
}
