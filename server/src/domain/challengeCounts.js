// What a friends challenge's board needs from its people's maps (docs/history/HISTORY.md job 23): each
// table the measure needs, read once for every map on the board (`"mapId" IN (…)`), never once
// per person, so a board of 50 takes a few queries. Maps in the bin count nothing. The rules
// that turn the rows into items are utils/challengeCounts.js.
import { Prisma } from '@prisma/client';
import { prisma } from '../prisma.js';
import { LIVE_MAP } from './maps.js';

// Which reads each measure needs
const NEEDS = Object.freeze({
  COUNTRIES: ['visits', 'firstPhotos', 'stops'],
  NEW_COUNTRIES: ['visits', 'firstPhotos', 'stops'],
  LANDMARKS: ['stamps', 'landmarkTicks'],
  WORLD_HERITAGE: ['stamps', 'landmarkTicks'],
  CAPITALS: ['capitalTicks', 'photoSquares'],
  ONE_SHOTS: ['oneShots'],
  BUCKET_LIST: ['bucketTicks'],
  FLIGHTS: ['flights'],
  // The flights too: the distance is every page's one rule (utils/tripDistance.js, 2 Jan 2027)
  DISTANCE: ['visits', 'trips', 'travellers', 'flights'],
  DAYS_AWAY: ['trips'],
  OWN_RESULTS: [],
  CHECKLIST: ['oneShots'],
});

// Rows grouped by map: Map(mapId -> [row])
const byMap = (rows) => {
  const grouped = new Map();
  for (const row of rows) grouped.set(row.mapId, [...(grouped.get(row.mapId) ?? []), row]);
  return grouped;
};

// Ids that have at least one row in `table` by `column`
async function idsWith(model, column, ids) {
  if (!ids.length) return new Set();
  const rows = await prisma[model].groupBy({ by: [column], where: { [column]: { in: ids } } });
  return new Set(rows.map((row) => row[column]));
}

async function firstPhotos(mapIds, window) {
  const groups = (where) =>
    prisma.photo.groupBy({ by: ['mapId', 'countryCode'], where: { mapId: { in: mapIds }, countryCode: { not: null }, ...where }, _min: { shotAt: true } });
  const [all, inDates] = await Promise.all([groups({}), window ? groups({ shotAt: { gte: window.from, lt: window.before } }) : []]);
  const keep = (rows) => {
    const out = new Map();
    for (const row of rows) {
      const map = out.get(row.mapId) ?? new Map();
      map.set(row.countryCode, row._min.shotAt);
      out.set(row.mapId, map);
    }
    return out;
  };
  return { all: keep(all), inDates: keep(inDates) };
}

async function completedTrips(mapIds) {
  const trips = await prisma.trip.findMany({
    where: { mapId: { in: mapIds }, status: 'COMPLETED' },
    select: { id: true, mapId: true, title: true, startDate: true, endDate: true },
  });
  const ids = trips.map((trip) => trip.id);
  const [stops, withPhotos] = await Promise.all([
    ids.length
      ? prisma.tripStop.findMany({
          where: { tripId: { in: ids } },
          // Its exact spot (2 Jan 2027), else the town it names (1 Jan 2027, finding 36), places it
          // for the distance, as the statistics
          select: {
            tripId: true,
            position: true,
            countryCode: true,
            latitude: true,
            longitude: true,
            placeName: true,
            arriveOn: true,
            leaveOn: true,
            landmark: { select: { latitude: true, longitude: true } },
          },
          orderBy: [{ tripId: 'asc' }, { position: 'asc' }],
        })
      : [],
    idsWith('photo', 'tripId', ids),
  ]);
  const byTrip = new Map(trips.map((trip) => [trip.id, { ...trip, countryCodes: [], stops: [], photos: withPhotos.has(trip.id) ? 1 : 0 }]));
  for (const { tripId, ...stop } of stops) {
    const trip = byTrip.get(tripId);
    if (!trip) continue;
    trip.countryCodes.push(stop.countryCode);
    trip.stops.push(stop);
  }
  return byMap([...byTrip.values()]);
}

async function completedStops(mapIds) {
  const stops = await prisma.tripStop.findMany({
    where: { trip: { mapId: { in: mapIds }, status: 'COMPLETED' } },
    select: { countryCode: true, arriveOn: true, trip: { select: { mapId: true, startDate: true, endDate: true } } },
  });
  return byMap(stops.map((s) => ({ mapId: s.trip.mapId, countryCode: s.countryCode, arriveOn: s.arriveOn, tripStartDate: s.trip.startDate, tripEndDate: s.trip.endDate })));
}

async function landmarkStamps(mapIds) {
  const rows = await prisma.photoLandmark.findMany({
    where: { mapId: { in: mapIds }, confirmedAt: { not: null } },
    select: { mapId: true, landmarkId: true, photo: { select: { shotAt: true } } },
  });
  return byMap(rows.map((row) => ({ mapId: row.mapId, landmarkId: row.landmarkId, shotAt: row.photo.shotAt })));
}

async function oneShotTicks(mapIds) {
  const ticks = await prisma.oneShot.findMany({ where: { mapId: { in: mapIds } }, select: { id: true, mapId: true, itemKey: true, seenOn: true, createdAt: true } });
  const withPhotos = await idsWith('oneShotPhoto', 'oneShotId', ticks.map((t) => t.id));
  return byMap(ticks.map((t) => ({ ...t, photos: withPhotos.has(t.id) ? 1 : 0 })));
}

async function bucketTicks(mapIds) {
  const ticks = await prisma.moment.findMany({
    where: { mapId: { in: mapIds }, bucketItemId: { not: null } },
    select: { id: true, mapId: true, bucketItemId: true, title: true, happenedOn: true, createdAt: true },
  });
  const withPhotos = await idsWith('momentPhoto', 'momentId', ticks.map((t) => t.id));
  return byMap(ticks.map((t) => ({ ...t, photos: withPhotos.has(t.id) ? 1 : 0 })));
}

// The maps' photos with a position, in tenth-of-a-degree squares (the capitals' photo rule)
async function photoSquares(mapIds) {
  const rows = await prisma.$queryRaw`
    SELECT "mapId",
           ROUND("latitude"::numeric, 1)::float8 AS "lat",
           ROUND("longitude"::numeric, 1)::float8 AS "lng"
    FROM "photo"
    WHERE "mapId" IN (${Prisma.join(mapIds)}) AND "latitude" IS NOT NULL AND "longitude" IS NOT NULL
    GROUP BY 1, 2, 3`;
  return byMap(rows);
}

const READS = {
  visits: (ids) =>
    prisma.countryVisit
      .findMany({ where: { mapId: { in: ids } }, select: { mapId: true, countryCode: true, status: true, source: true, firstVisitedOn: true, createdAt: true } })
      .then(byMap),
  stops: completedStops,
  trips: completedTrips,
  travellers: (ids) =>
    prisma.traveller.findMany({ where: { mapId: { in: ids } }, select: { mapId: true, userId: true, homeCountryCode: true, birthCountryCode: true } }).then(byMap),
  stamps: landmarkStamps,
  landmarkTicks: (ids) => prisma.landmarkVisit.findMany({ where: { mapId: { in: ids } }, select: { mapId: true, landmarkId: true, createdAt: true } }).then(byMap),
  capitalTicks: (ids) => prisma.capitalVisit.findMany({ where: { mapId: { in: ids } }, select: { mapId: true, capitalKey: true, createdAt: true } }).then(byMap),
  photoSquares,
  oneShots: oneShotTicks,
  bucketTicks,
  flights: (ids) =>
    prisma.flight
      .findMany({
        where: { mapId: { in: ids } },
        // The trip, airports and distance: the distance travelled counts them (2 Jan 2027)
        select: { id: true, mapId: true, tripId: true, flownOn: true, fromAirport: true, toAirport: true, distanceKm: true, source: true },
      })
      .then(byMap),
};

/**
 * Each live map's rows for `measure`: Map(mapId -> { map: { splitUk, homeCountryCode,
 * ownerId }, visits, stops, trips, travellers, stamps, landmarkTicks, capitalTicks,
 * photoSquares, oneShots, bucketTicks, flights, firstPhotoByCountry, firstPhotoInWindow }),
 * only what the measure needs. A map in the bin, or gone, has no entry.
 */
export async function loadChallengeRows(measure, mapIds, window) {
  const ids = [...new Set(mapIds.filter(Boolean))];
  if (!ids.length) return new Map();
  const maps = await prisma.travelMap.findMany({ where: { id: { in: ids }, ...LIVE_MAP }, select: { id: true, splitUk: true, homeCountryCode: true, ownerId: true } });
  const live = maps.map((m) => m.id);
  if (!live.length) return new Map();
  const needs = NEEDS[measure] ?? [];
  const [reads, photos] = await Promise.all([
    Promise.all(needs.filter((need) => need !== 'firstPhotos').map(async (need) => [need, await READS[need](live)])),
    needs.includes('firstPhotos') ? firstPhotos(live, window) : null,
  ]);
  const out = new Map();
  for (const map of maps) {
    const rows = { map };
    for (const [need, grouped] of reads) rows[need] = grouped.get(map.id) ?? [];
    if (photos) {
      rows.firstPhotoByCountry = photos.all.get(map.id) ?? new Map();
      rows.firstPhotoInWindow = photos.inDates.get(map.id) ?? new Map();
    }
    out.set(map.id, rows);
  }
  return out;
}

/** Which of `landmarkIds` are World Heritage Sites: a Set. */
export async function unescoAmong(landmarkIds) {
  if (!landmarkIds.length) return new Set();
  const rows = await prisma.landmark.findMany({ where: { id: { in: landmarkIds }, isUnesco: true }, select: { id: true } });
  return new Set(rows.map((row) => row.id));
}

/** Landmarks' names and places, for the things still without a photo: Map(id -> { name, countryCode }). */
export async function landmarkNames(ids) {
  if (!ids.length) return new Map();
  const rows = await prisma.landmark.findMany({ where: { id: { in: ids } }, select: { id: true, name: true, countryCode: true } });
  return new Map(rows.map((row) => [row.id, { name: row.name, countryCode: row.countryCode }]));
}
