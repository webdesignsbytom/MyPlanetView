// The year in numbers (22 Dec 2026, the user's wish: "can we add a stats page with your yearly
// travel stats?", then "airports stamps, flights taken, distance travelled, one shots completed
// and so on"): the recap's counts as its stats slide shows them (RecapSlide `stats`), each
// `{ key, value, shown, label }`, only those above nought, in this order: where, how far, what
// was collected. The days travelling come from the year's trips' dates (each day once, however
// many trips it's in, only the year's own); the distance travelled, the flight log's flights and
// the km between the trips' stops however travelled (the user's wish the same day: "people travel
// in other ways"), is in the map's unit, as the flight log shows it, with what it's like ("about
// twice round the world"). Since 2 Jan 2027 it is the server's `distanceKm`, the statistics' own
// rule kept to the range (the user: "all stats should match and be correct"); a reply without it
// adds its flights and `tripDistanceKm` as before.
import { distanceParts } from '@/utils/flights/flightLog';
import { distanceComparison } from '@/utils/map/distanceComparisons';
import { DAY_MS } from '@/utils/functions/time';
import { DATE_ONLY, parseDay } from '@/utils/functions/dates';

const dayStart = (value) => {
  const day = value ? String(value).slice(0, 10) : '';
  const time = DATE_ONLY.test(day) ? parseDay(day) : NaN;
  return Number.isFinite(time) ? time : null;
};

/** The days the trips cover inside `{ from, to }` (`to` not included), each day once. */
export function daysTravelling(trips = [], { from, to } = {}) {
  const start = dayStart(from);
  const end = dayStart(to);
  if (start === null || end === null) return 0;
  const days = new Set();
  for (const trip of trips) {
    const first = dayStart(trip.startDate) ?? dayStart(trip.endDate);
    const last = dayStart(trip.endDate) ?? first;
    if (first === null || last < first) continue;
    for (let day = Math.max(first, start); day <= Math.min(last, end - DAY_MS); day += DAY_MS) days.add(day);
  }
  return days.size;
}

const thousands = (n) => Number(n || 0).toLocaleString('en-GB');

// The distance travelled: the number in the map's unit, its word and what it's like
function travelled(km, unit) {
  const { value, unit: shown } = distanceParts(km, unit);
  const like = distanceComparison(km);
  return { shown: value, label: like ? `${shown} travelled, ${like.words}` : `${shown} travelled` };
}

const STATS = [
  ['countries', (r) => r.countries, 'country', 'countries'],
  ['newCountries', (r) => r.newCountries?.length, 'new country', 'new countries'],
  ['continents', (r) => r.continents, 'continent', 'continents'],
  ['specialPlaces', (r) => r.specialPlaces, 'special place', 'special places'],
  ['trips', (r) => r.trips?.length, 'trip', 'trips'],
  ['days', (r, range) => daysTravelling(r.trips, range), 'day travelling', 'days travelling'],
  ['flights', (r) => r.flights?.count, 'flight taken', 'flights taken'],
  ['distance', (r) => r.distanceKm ?? (r.flights?.distanceKm || 0) + (r.tripDistanceKm || 0), travelled],
  ['airports', (r) => r.flights?.airports, 'airport stamp', 'airport stamps'],
  ['airlines', (r) => r.flights?.airlines, 'airline', 'airlines'],
  ['photos', (r) => r.photos, 'photo', 'photos'],
  ['videos', (r) => r.videos, 'video', 'videos'],
  ['stamps', (r) => r.stamps?.count, 'landmark stamped', 'landmarks stamped'],
  ['oneShots', (r) => r.oneShots, 'One Shot completed', 'One Shots completed'],
  ['moments', (r) => r.moments, 'moment', 'moments'],
];

/**
 * The year's numbers, those above nought, the distance in `unit` ('km' or 'miles'). A calendar
 * year's range is its own when the reply has none.
 */
export function recapStats(recap, { unit = 'km' } = {}) {
  if (!recap) return [];
  const range = {
    from: recap.from ?? (recap.year ? `${recap.year}-01-01` : null),
    to: recap.to ?? (recap.year ? `${recap.year + 1}-01-01` : null),
  };
  return STATS.map(([key, of, one, many]) => {
    const value = Number(of(recap, range) || 0);
    if (typeof one === 'function') return { key, value, ...one(value, unit) };
    return { key, value, shown: thousands(value), label: value === 1 ? one : many };
  }).filter((stat) => stat.value > 0);
}
