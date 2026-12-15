// What you saw on a trip (docs/API.md "Seen on a trip"): thin reads; the rules are utils/tripSeen.js.
import { prisma } from '../prisma.js';

const LANDMARK_SELECT = { id: true, name: true, slug: true, countryCode: true, isUnesco: true, wikidataId: true };

// As the photo lists: below editor, nothing hidden and a video only once Stream has converted it
const photoVisibility = (includeHidden) => (includeHidden ? {} : { hidden: false, OR: [{ kind: 'PHOTO' }, { videoState: 'READY' }] });

/**
 * Everything the trip's list is made from, read side by side: the trip's days and stops, its
 * photos' confirmed landmark matches (the photos the caller may see), the map's ticks on the
 * stops' landmarks, the map's One Shots with their photos, and the trip's photo ids.
 */
export async function findTripSeenFacts(tripId, { includeHidden }) {
  const trip = await prisma.trip.findUnique({
    where: { id: tripId },
    select: {
      id: true,
      mapId: true,
      status: true,
      startDate: true,
      endDate: true,
      stops: { select: { countryCode: true, landmarkId: true, landmark: { select: LANDMARK_SELECT } } },
    },
  });
  if (!trip) return null;
  const stopLandmarkIds = trip.stops.map((stop) => stop.landmarkId).filter(Boolean);
  const [matches, ticks, oneShots, tripPhotos] = await Promise.all([
    prisma.photoLandmark.findMany({
      where: { confirmed: true, photo: { tripId, ...photoVisibility(includeHidden) } },
      select: { photoId: true, landmark: { select: LANDMARK_SELECT }, photo: { select: { shotAt: true } } },
    }),
    stopLandmarkIds.length
      ? prisma.landmarkVisit.findMany({ where: { mapId: trip.mapId, landmarkId: { in: stopLandmarkIds } }, select: { landmarkId: true } })
      : [],
    prisma.oneShot.findMany({
      where: { mapId: trip.mapId },
      select: {
        itemKey: true,
        seenOn: true,
        datePrecision: true,
        countryCode: true,
        photos: { orderBy: { position: 'asc' }, select: { photoId: true } },
      },
    }),
    prisma.photo.findMany({ where: { tripId, ...photoVisibility(includeHidden) }, select: { id: true } }),
  ]);
  return {
    trip,
    matches: matches.map((m) => ({ photoId: m.photoId, landmark: m.landmark, shotAt: m.photo.shotAt })),
    tickedIds: ticks.map((tick) => tick.landmarkId),
    oneShots: oneShots.map((shot) => ({ ...shot, photoIds: shot.photos.map((p) => p.photoId) })),
    tripPhotoIds: new Set(tripPhotos.map((p) => p.id)),
  };
}
