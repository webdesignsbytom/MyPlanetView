// Landmarks ticked "been here" on a map (docs/API.md "Collecting"): thin queries.
import { prisma } from '../prisma.js';
import { createMissingVisits } from './maps.js';
import { landmarkBox } from '../utils/landmarkVisitDay.js';

/**
 * The landmarks a map has ticked, each with the day they were there (2 Jan 2027, the user: a
 * tick gets a date so the year in travel counts it; null when none is known):
 * `[{ landmarkId, beenOn }]`, in the order ticked.
 */
export const findTickedLandmarks = (mapId) =>
  prisma.landmarkVisit.findMany({ where: { mapId }, select: { landmarkId: true, beenOn: true }, orderBy: { createdAt: 'asc' } });

/** One tick of a map's, `{ beenOn }`, or null (the primary key). */
export const findLandmarkTick = (mapId, landmarkId) =>
  prisma.landmarkVisit.findUnique({ where: { mapId_landmarkId: { mapId, landmarkId } }, select: { beenOn: true } });

/**
 * What the map knows of when it was at a landmark, for a new tick's day (utils/landmarkVisitDay.js),
 * side by side: the days its photos matched to it were taken (the match's own [mapId, landmarkId]
 * index), the stops of completed trips on it (its own and those added to it) that are the landmark
 * or have an exact spot in the box round it (the map's trips are few), and its place's visit.
 * `landmark`: `{ id, latitude, longitude, matchRadiusM }`; `place`: where it is on the map
 * (utils/ukNations.js landmarkPlace). -> `{ photoTakenAts, stops, visit }`
 */
export async function findLandmarkDayFacts(mapId, landmark, place) {
  const box = landmarkBox(landmark);
  const [matches, stops, visit] = await Promise.all([
    prisma.photoLandmark.findMany({ where: { mapId, landmarkId: landmark.id, photo: { takenAt: { not: null } } }, select: { photo: { select: { takenAt: true } } } }),
    prisma.tripStop.findMany({
      where: {
        OR: [{ landmarkId: landmark.id }, { latitude: { gte: box.minLat, lte: box.maxLat }, longitude: { gte: box.minLng, lte: box.maxLng } }],
        trip: { status: 'COMPLETED', OR: [{ mapId }, { mapLinks: { some: { mapId } } }] },
      },
      select: { landmarkId: true, latitude: true, longitude: true, arriveOn: true, trip: { select: { startDate: true } } },
    }),
    prisma.countryVisit.findFirst({ where: { mapId, countryCode: place }, select: { status: true, firstVisitedOn: true } }),
  ]);
  return { photoTakenAts: matches.map((row) => row.photo.takenAt), stops, visit };
}

/**
 * Tick one (again is fine: a day it has stays), dated `beenOn` (a Date or null) when it's new,
 * and mark its place visited (MANUAL), in one transaction. -> `{ beenOn }`, the tick's day
 */
export const tickLandmarkInDB = ({ mapId, landmarkId, userId, place, beenOn = null }) =>
  prisma.$transaction(async (tx) => {
    await tx.landmarkVisit.createMany({ data: [{ mapId, landmarkId, createdById: userId, beenOn }], skipDuplicates: true });
    await createMissingVisits(mapId, [place], 'MANUAL', tx);
    return tx.landmarkVisit.findUnique({ where: { mapId_landmarkId: { mapId, landmarkId } }, select: { beenOn: true } });
  });

/** A tick's day set or cleared (`beenOn` a Date or null). -> `{ count }`: 0 when it isn't ticked */
export const setLandmarkTickDayInDB = (mapId, landmarkId, beenOn) => prisma.landmarkVisit.updateMany({ where: { mapId, landmarkId }, data: { beenOn } });

/** Untick one. The country stays visited (visits are never taken back). */
export const untickLandmarkInDB = (mapId, landmarkId) => prisma.landmarkVisit.deleteMany({ where: { mapId, landmarkId } });
