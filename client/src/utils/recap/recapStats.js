// The year in numbers (22 Dec 2026, the user's wish: "can we add a stats page with your yearly
// travel stats?"): the recap's counts as its stats slide shows them (RecapSlide `stats`), each
// `{ key, value, label }`, only those above nought, in this order. The days travelling come from
// the year's trips' dates (each day once, however many trips it's in, only the year's own).

const DAY = 86400000;
const dayStart = (value) => {
  const day = value ? String(value).slice(0, 10) : '';
  const time = /^\d{4}-\d{2}-\d{2}$/.test(day) ? Date.parse(`${day}T00:00:00Z`) : NaN;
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
    for (let day = Math.max(first, start); day <= Math.min(last, end - DAY); day += DAY) days.add(day);
  }
  return days.size;
}

const STATS = [
  ['countries', (r) => r.countries, 'country', 'countries'],
  ['newCountries', (r) => r.newCountries?.length, 'new country', 'new countries'],
  ['continents', (r) => r.continents, 'continent', 'continents'],
  ['specialPlaces', (r) => r.specialPlaces, 'special place', 'special places'],
  ['photos', (r) => r.photos, 'photo', 'photos'],
  ['videos', (r) => r.videos, 'video', 'videos'],
  ['stamps', (r) => r.stamps?.count, 'landmark stamped', 'landmarks stamped'],
  ['trips', (r) => r.trips?.length, 'trip', 'trips'],
  ['days', (r, range) => daysTravelling(r.trips, range), 'day travelling', 'days travelling'],
  ['moments', (r) => r.moments, 'moment', 'moments'],
];

/** The year's numbers, those above nought. A calendar year's range is its own when the reply has none. */
export function recapStats(recap) {
  if (!recap) return [];
  const range = {
    from: recap.from ?? (recap.year ? `${recap.year}-01-01` : null),
    to: recap.to ?? (recap.year ? `${recap.year + 1}-01-01` : null),
  };
  return STATS.map(([key, of, one, many]) => {
    const value = Number(of(recap, range) || 0);
    return { key, value, label: value === 1 ? one : many };
  }).filter((stat) => stat.value > 0);
}
