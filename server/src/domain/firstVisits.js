// "First went" kept in step with trips and flights (2 Jan 2027, the browser test run's finding 22;
// the rules in utils/firstVisits.js): thin queries, always in the caller's transaction.
import { COUNTED_VISIT_STATUSES } from '../utils/travelValidation.js';
import {
  EARLIEST_VISIT_DAY,
  datedByGone,
  daysByPlace,
  earliestDayByPlace,
  firstVisitUpdates,
  flightPlace,
  sourceCodesFor,
  stopDay,
  visitDay,
} from '../utils/firstVisits.js';

const asDate = (day) => (day ? new Date(`${day}T00:00:00.000Z`) : null);

/** A flight's `{ code, day }` for "First went": where it landed, on the day it was flown. */
export const flightDayOf = (flight, splitUk, now = new Date()) => ({ code: flightPlace(flight.toAirport, splitUk), day: visitDay(flight.flownOn, now) });

/**
 * The earliest day each of `places` still has on the map: its photos' dates taken, the stops of
 * completed trips on it (its own and those added to it) and the flights that landed there. One at
 * a time: they run in the caller's transaction.
 */
async function remainingDays(db, map, places, now) {
  const codes = sourceCodesFor(places, map.splitUk);
  const photos = await db.photo.groupBy({
    by: ['countryCode'],
    where: { mapId: map.id, countryCode: { in: codes }, takenAt: { gte: new Date(EARLIEST_VISIT_DAY) } },
    _min: { takenAt: true },
  });
  const stops = await db.tripStop.findMany({
    where: { countryCode: { in: codes }, trip: { status: 'COMPLETED', OR: [{ mapId: map.id }, { mapLinks: { some: { mapId: map.id } } }] } },
    select: { countryCode: true, arriveOn: true, trip: { select: { startDate: true } } },
  });
  // The [mapId, flownOn] index; a map's flights are few
  const flights = await db.flight.findMany({ where: { mapId: map.id }, select: { toAirport: true, flownOn: true } });
  return earliestDayByPlace(
    [
      ...photos.map((row) => ({ code: row.countryCode, day: visitDay(row._min.takenAt, now) })),
      ...stops.map((stop) => ({ code: stop.countryCode, day: stopDay(stop, stop.trip, now) })),
      ...flights.map((flight) => flightDayOf(flight, map.splitUk, now)),
    ],
    map.splitUk,
  );
}

/**
 * Bring a map's "First went" days in line after its trips' stops or its flights changed, in `db`
 * (the caller's transaction). `map`: `{ id, splitUk }`; `added`: `[{ code, day }]`, the days just
 * given (a stop on a completed trip, a flight); `gone`: the same for the days just taken away or
 * moved. Only visited and lived-in places are dated; a visit that changed meanwhile is left alone.
 * -> how many visits changed
 */
export async function refreshFirstVisitsInDB(db, map, { added = [], gone = [] } = {}, now = new Date()) {
  const addedDays = earliestDayByPlace(added, map.splitUk);
  const goneDays = daysByPlace(gone, map.splitUk);
  const places = [...new Set([...addedDays.keys(), ...goneDays.keys()])];
  if (!places.length) return 0;
  const visits = await db.countryVisit.findMany({
    where: { mapId: map.id, countryCode: { in: places }, status: { in: COUNTED_VISIT_STATUSES } },
    select: { countryCode: true, firstVisitedOn: true },
  });
  const lost = visits.filter((visit) => datedByGone(visit, goneDays)).map((visit) => visit.countryCode);
  const remaining = lost.length ? await remainingDays(db, map, lost, now) : new Map();
  let changed = 0;
  for (const update of firstVisitUpdates(visits, { added: addedDays, gone: goneDays, remaining })) {
    const { count } = await db.countryVisit.updateMany({
      where: { mapId: map.id, countryCode: update.countryCode, firstVisitedOn: asDate(update.from) },
      data: { firstVisitedOn: asDate(update.firstVisitedOn) },
    });
    changed += count;
  }
  return changed;
}
