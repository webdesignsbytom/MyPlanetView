// The photo album's folders (docs/API.md "Photo folders"; 15 Dec 2026, the user's wish: the
// album by country and by trip, and a country's trips each a smaller album): a map's photos
// counted by country and trip, and each folder's cover. Thin queries; the view is
// controllers/photoGroups.js.
import { Prisma } from '@prisma/client';
import { prisma } from '../prisma.js';

// As the photo lists: below editor, nothing hidden and a video only once Stream has converted it
const photoVisibility = (includeHidden) => (includeHidden ? {} : { hidden: false, OR: [{ kind: 'PHOTO' }, { videoState: 'READY' }] });
const sqlVisibility = (includeHidden) =>
  includeHidden ? Prisma.empty : Prisma.sql`AND "hidden" = false AND ("kind" = 'PHOTO' OR "videoState" = 'READY')`;

/**
 * The map's photos per country and trip: `[{ countryCode, tripId, count, firstShotAt, lastShotAt }]`
 * (either may be null: no country, no trip). One `GROUP BY` over the map's photos.
 */
export async function findPhotoGroupCounts(mapId, { includeHidden }) {
  const groups = await prisma.photo.groupBy({
    by: ['countryCode', 'tripId'],
    where: { mapId, ...photoVisibility(includeHidden) },
    _count: { _all: true },
    _min: { shotAt: true },
    _max: { shotAt: true },
  });
  return groups.map((group) => ({
    countryCode: group.countryCode,
    tripId: group.tripId,
    count: group._count._all,
    firstShotAt: group._min.shotAt,
    lastShotAt: group._max.shotAt,
  }));
}

/**
 * Each folder's first photo, as its gallery puts it first: per country and trip together
 * (a country's trip folders, and the country's own cover: the one of them its gallery puts
 * first), by the country's gallery order; and per trip, by the trip's gallery order.
 * -> `{ byGroup: [{ id, countryCode, tripId, countryPosition }], byTrip: [{ id, tripId }] }`
 */
export async function findPhotoGroupCovers(mapId, { includeHidden }) {
  const visible = sqlVisibility(includeHidden);
  const [byGroup, byTrip] = await Promise.all([
    prisma.$queryRaw`
      SELECT DISTINCT ON ("countryCode", "tripId") "id", "countryCode", "tripId", "countryPosition"
      FROM "photo"
      WHERE "mapId" = ${mapId} ${visible}
      ORDER BY "countryCode", "tripId", "countryPosition", "id"`,
    prisma.$queryRaw`
      SELECT DISTINCT ON ("tripId") "id", "tripId"
      FROM "photo"
      WHERE "mapId" = ${mapId} AND "tripId" IS NOT NULL ${visible}
      ORDER BY "tripId", "tripPosition", "id"`,
  ]);
  return { byGroup, byTrip };
}

/**
 * The map's photos per month they were taken in (`shotAt`: taken, else added, as the photo lists'
 * `shotFrom` and `shotTo` keep them; 17 Dec 2026, the album's years and months): `counts`
 * `[{ month: 'YYYY-MM', count }]`, and each month's newest photo, as the album's "By date taken"
 * lists it first (`shotAt`, then id, newest first): `covers` `[{ id, month }]`. Two queries over the
 * map's photos, its `[mapId, shotAt, id]` index.
 */
export async function findPhotoMonths(mapId, { includeHidden }) {
  const visible = sqlVisibility(includeHidden);
  const [counts, covers] = await Promise.all([
    prisma.$queryRaw`
      SELECT to_char("shotAt", 'YYYY-MM') AS "month", COUNT(*)::int AS "count"
      FROM "photo"
      WHERE "mapId" = ${mapId} ${visible}
      GROUP BY 1`,
    prisma.$queryRaw`
      SELECT DISTINCT ON (to_char("shotAt", 'YYYY-MM')) "id", to_char("shotAt", 'YYYY-MM') AS "month"
      FROM "photo"
      WHERE "mapId" = ${mapId} ${visible}
      ORDER BY to_char("shotAt", 'YYYY-MM'), "shotAt" DESC, "id" DESC`,
  ]);
  return { counts, covers };
}
