// Capital cities ticked "been here" on a map (docs/API.md "Capital cities"): thin queries.
import { prisma } from '../prisma.js';
import { createMissingVisits } from './maps.js';

/** The capitals a map has ticked, as keys, in the order ticked. */
export const findTickedCapitalKeys = async (mapId) =>
  (
    await prisma.capitalVisit.findMany({ where: { mapId }, select: { capitalKey: true }, orderBy: [{ createdAt: 'asc' }, { capitalKey: 'asc' }] })
  ).map((row) => row.capitalKey);

/** The ticks with when each was made, in the order ticked (the badges' stories). */
export const findCapitalTicks = (mapId) =>
  prisma.capitalVisit.findMany({ where: { mapId }, select: { capitalKey: true, createdAt: true }, orderBy: [{ createdAt: 'asc' }, { capitalKey: 'asc' }] });

/** Tick one (again is fine), and mark its place visited (MANUAL), in one transaction. */
export const tickCapitalInDB = ({ mapId, capitalKey, userId, place }) =>
  prisma.$transaction(async (tx) => {
    await tx.capitalVisit.createMany({ data: [{ mapId, capitalKey, createdById: userId }], skipDuplicates: true });
    await createMissingVisits(mapId, [place], 'MANUAL', tx);
  });

/** Untick one. The place stays visited (visits are never taken back). */
export const untickCapitalInDB = (mapId, capitalKey) => prisma.capitalVisit.deleteMany({ where: { mapId, capitalKey } });

/**
 * The map's photos with a position, grouped into tenth-of-a-degree squares by their place:
 * `[{ countryCode, lat, lng, photos }]`, for the capitals' suggestions. Videos carry no
 * position. One query, served by the photo table's map index.
 */
export const findPhotoSquares = (mapId) =>
  prisma.$queryRaw`
    SELECT "countryCode",
           ROUND("latitude"::numeric, 1)::float8 AS "lat",
           ROUND("longitude"::numeric, 1)::float8 AS "lng",
           COUNT(*)::int AS "photos"
    FROM "photo"
    WHERE "mapId" = ${mapId} AND "latitude" IS NOT NULL AND "longitude" IS NOT NULL
    GROUP BY 1, 2, 3`;
