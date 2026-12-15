// Which trip a photo goes on, by the day it was taken (15 Dec 2026, the user's wish: "plan a
// trip ... then any photos uploaded in that time should have a checkbox thats auto filled to
// say add photos to trip xyz", and a folder uploaded after a trip sorted under it). Pure, so
// the uploader (components/photos/PhotoUploader.jsx) and the folder scan
// (components/scan/ScanPhotosCard.jsx) share it. A photo's trip is always one of the map's own
// (a group trip from another map never), and nothing is decided here: the person ticks or
// unticks each trip before anything uploads.

const DAY = /^\d{4}-\d{2}-\d{2}$/;
const isDay = (value) => typeof value === 'string' && DAY.test(value);
const pad = (n, width = 2) => String(n).padStart(width, '0');
const DAY_MS = 24 * 60 * 60 * 1000;

/** This browser's today, `YYYY-MM-DD`. */
export function todayDay(now = new Date()) {
  return `${pad(now.getFullYear(), 4)}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
}

const daysBetween = (from, to) => Math.round((Date.parse(`${to}T00:00:00Z`) - Date.parse(`${from}T00:00:00Z`)) / DAY_MS);

/**
 * The days a trip covers, `{ from, to }` (both included), or null for a trip with no start
 * date (it covers no day). With no end date, its start day alone, or for a trip under way
 * (`ACTIVE`) every day from its start up to `today`.
 */
export function tripSpan(trip, today = null) {
  const from = trip?.startDate;
  if (!isDay(from)) return null;
  let to = isDay(trip.endDate) ? trip.endDate : from;
  if (!isDay(trip.endDate) && trip.status === 'ACTIVE' && isDay(today) && today > from) to = today;
  return { from, to: to < from ? from : to };
}

/** The map's own trips (never a group trip from another map) covering `day`. */
export function tripsCovering(day, trips, { today = null } = {}) {
  if (!isDay(day)) return [];
  return (trips || []).filter((trip) => {
    if (!trip || trip.linked) return false;
    const span = tripSpan(trip, today);
    return Boolean(span) && span.from <= day && day <= span.to;
  });
}

/**
 * The trip a photo taken on `day` (`YYYY-MM-DD`, the camera's own day) in `place` (a place
 * code, or null when its place isn't known) goes on: of the map's own `trips` covering the
 * day, one with a stop in the place first (`countryCodes`), then the shortest, then the first
 * to start. -> the trip, or null.
 */
export function tripForPhoto({ day, place = null }, trips, { today = null } = {}) {
  const covering = tripsCovering(day, trips, { today });
  if (covering.length < 2) return covering[0] ?? null;
  const there = place ? covering.filter((trip) => (trip.countryCodes || []).includes(place)) : [];
  const pool = there.length ? there : covering;
  return [...pool].sort((a, b) => {
    const spanA = tripSpan(a, today);
    const spanB = tripSpan(b, today);
    return daysBetween(spanA.from, spanA.to) - daysBetween(spanB.from, spanB.to) || spanA.from.localeCompare(spanB.from);
  })[0];
}

/**
 * `items` grouped by the trip each goes on (`dayOf`, `placeOf` read an item's day and place):
 * `{ groups: [{ trip, items }], none }`, the trips in the order they started, `none` the items
 * no trip covers (or with no date).
 */
export function groupByTrip(items, trips, { today = null, dayOf = (item) => item.day, placeOf = (item) => item.place ?? null } = {}) {
  const byTrip = new Map();
  const none = [];
  for (const item of items || []) {
    const trip = tripForPhoto({ day: dayOf(item), place: placeOf(item) }, trips, { today });
    if (!trip) none.push(item);
    else {
      if (!byTrip.has(trip.id)) byTrip.set(trip.id, { trip, items: [] });
      byTrip.get(trip.id).items.push(item);
    }
  }
  const groups = [...byTrip.values()].sort((a, b) => a.trip.startDate.localeCompare(b.trip.startDate) || a.trip.id.localeCompare(b.trip.id));
  return { groups, none };
}

// A run of photos breaks where two days are further apart than this
export const SUGGEST_GAP_DAYS = 3;
// A run is offered as a trip with at least this many photos, over at least two days
export const SUGGEST_MIN_PHOTOS = 8;

/**
 * Runs of photos on no trip that look like a trip of their own, to offer as new trips (the
 * folder scan): the dated photos taken away from `home` (the map's home, or null), in day
 * order, broken where two days are more than `gap` days apart; a run of at least `minPhotos`
 * photos over at least two days is offered. -> `[{ from, to, places, items }]`, `places` the
 * place codes in the order first photographed. `dayOf` and `placeOf` read an item.
 */
export function suggestTrips(
  items,
  { home = null, gap = SUGGEST_GAP_DAYS, minPhotos = SUGGEST_MIN_PHOTOS, dayOf = (item) => item.day, placeOf = (item) => item.place ?? null } = {},
) {
  const dated = (items || [])
    .filter((item) => isDay(dayOf(item)) && placeOf(item) && placeOf(item) !== home)
    .sort((a, b) => dayOf(a).localeCompare(dayOf(b)));
  const runs = [];
  let run = null;
  for (const item of dated) {
    const day = dayOf(item);
    if (run && daysBetween(run.to, day) <= gap) {
      run.to = day;
      run.items.push(item);
    } else {
      run = { from: day, to: day, items: [item] };
      runs.push(run);
    }
  }
  return runs
    .filter((r) => r.items.length >= minPhotos && r.to > r.from)
    .map((r) => ({ ...r, places: [...new Set(r.items.map(placeOf))] }));
}
