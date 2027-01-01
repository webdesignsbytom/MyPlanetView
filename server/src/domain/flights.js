// The flight log (docs/API.md "Flights"): thin queries.
import { prisma } from '../prisma.js';
import { flightDayOf, refreshFirstVisitsInDB } from './firstVisits.js';

const FLIGHT_SELECT = {
  id: true,
  mapId: true,
  tripId: true,
  fromAirport: true,
  toAirport: true,
  flownOn: true,
  carrier: true,
  flightNumber: true,
  distanceKm: true,
  source: true,
  createdAt: true,
};

/** A map's flights, newest first (the [mapId, flownOn] index). */
export const findFlightsForMap = (mapId) =>
  prisma.flight.findMany({ where: { mapId }, orderBy: [{ flownOn: 'desc' }, { createdAt: 'desc' }], select: FLIGHT_SELECT });

/**
 * A map's flights for the distance travelled (utils/tripDistance.js; 2 Jan 2027, one rule on
 * every page): each one's trip, day, airports and distance (the [mapId, flownOn] index). The
 * passport counts them too.
 */
export const findFlightsForDistance = (mapId) =>
  prisma.flight.findMany({ where: { mapId }, select: { id: true, tripId: true, flownOn: true, fromAirport: true, toAirport: true, distanceKm: true } });

// The map's UK split, for where a flight landed (a UK airport's nation on a split map)
const mapPlaces = (tx, mapId) => tx.travelMap.findUnique({ where: { id: mapId }, select: { id: true, splitUk: true } });

/**
 * Flights logged (all on one map); one already on the map (the same day, airports, airline and
 * number) is skipped. Each one dates "First went" where it landed, when that's earlier than what
 * the visit has (2 Jan 2027, the browser test run's finding 22; domain/firstVisits.js). One
 * transaction. -> the flights made
 */
export const createFlightsInDB = (rows) =>
  prisma.$transaction(async (tx) => {
    const made = await tx.flight.createManyAndReturn({ data: rows, skipDuplicates: true, select: FLIGHT_SELECT });
    const map = made.length ? await mapPlaces(tx, made[0].mapId) : null;
    if (map) await refreshFirstVisitsInDB(tx, map, { added: made.map((flight) => flightDayOf(flight, map.splitUk)) });
    return made;
  });

export const findFlightById = (id) => prisma.flight.findUnique({ where: { id }, select: FLIGHT_SELECT });

/**
 * A flight deleted: a visit its day dated takes the earliest day the map still has (finding 22).
 * One transaction.
 */
export const deleteFlightInDB = (id) =>
  prisma.$transaction(async (tx) => {
    const flight = await tx.flight.delete({ where: { id }, select: { mapId: true, toAirport: true, flownOn: true } });
    const map = await mapPlaces(tx, flight.mapId);
    if (map) await refreshFirstVisitsInDB(tx, map, { gone: [flightDayOf(flight, map.splitUk)] });
    return flight;
  });

/** Is `tripId` one of this map's own trips? */
export const isTripOfMap = async (tripId, mapId) => Boolean(await prisma.trip.findFirst({ where: { id: tripId, mapId }, select: { id: true } }));
