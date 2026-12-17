// The photo album's folders and what you saw on a trip (docs/API.md "Photo folders", "Seen on a
// trip"; 15 Dec 2026, the user's wish: one photo, three ways in). Reads only, so nothing is
// logged. The share link's routes are in controllers/shared.js and use the views here.
import { DOMAINS, EVENT_MESSAGES, sendDataResponse } from '../utils/responses/responses.js';
import { canEdit, canView } from '../utils/access.js';
import { toDateOnly } from '../utils/travelValidation.js';
import { folderCoverIds, photoFolders } from '../utils/photoGroups.js';
import { oneShotOnTrip, seenLandmarks, tripDays } from '../utils/tripSeen.js';
import { findPhotoGroupCounts, findPhotoGroupCovers, findPhotoMonths } from '../domain/photoGroups.js';
import { findTripSeenFacts } from '../domain/tripSeen.js';
import { findPhotosByIds } from '../domain/photos.js';
import { handler, loadMap, loadTrip, notFound } from './helpers/travel.js';
import { photoListItem, visiblePhotos } from './helpers/views.js';

const D = DOMAINS.photos;

/** Some photos as list items by id (`Map` id → item), only those the caller may see. */
async function photoItems(ids, role) {
  if (!ids.length) return new Map();
  const rows = visiblePhotos(await findPhotosByIds(ids), role);
  const items = await Promise.all(rows.map((row) => photoListItem(row, role)));
  return new Map(items.map((item) => [item.id, item]));
}

const folderView = (folder, covers) =>
  folder && {
    ...folder,
    firstShotAt: folder.firstShotAt ? new Date(folder.firstShotAt).toISOString() : null,
    lastShotAt: folder.lastShotAt ? new Date(folder.lastShotAt).toISOString() : null,
    coverId: undefined,
    cover: (folder.coverId && covers.get(folder.coverId)) ?? null,
  };

/**
 * A map's photo folders as the caller sees them (no hidden photos below editor):
 * `{ total, countries, unplaced, trips, noTrip, groups, months }` (utils/photoGroups.js), each
 * folder with its `cover` as a photo list item; each month `{ month: 'YYYY-MM', count, cover }`.
 */
export async function photoGroupsView({ map, role }) {
  const includeHidden = canEdit(role);
  const [counts, covers, months] = await Promise.all([
    findPhotoGroupCounts(map.id, { includeHidden }),
    findPhotoGroupCovers(map.id, { includeHidden }),
    findPhotoMonths(map.id, { includeHidden }),
  ]);
  const folders = photoFolders({ counts, covers, months, splitUk: Boolean(map.splitUk) });
  const items = await photoItems(folderCoverIds(folders), role);
  const view = (folder) => folderView(folder, items);
  return {
    total: folders.total,
    countries: folders.countries.map(view),
    unplaced: view(folders.unplaced),
    trips: folders.trips.map(view),
    noTrip: view(folders.noTrip),
    groups: folders.groups.map(view),
    months: folders.months.map((month) => ({ month: month.month, count: month.count, cover: (month.coverId && items.get(month.coverId)) ?? null })),
  };
}

/**
 * What the caller can see was seen on a trip: `{ landmarks, oneShots }` (utils/tripSeen.js),
 * each landmark `{ id, name, slug, countryCode, isUnesco, wikidataId, how, photoCount, photo }`,
 * each One Shot `{ itemKey, seenOn, datePrecision, countryCode, photo }` (`photo` a list item or null).
 */
export async function tripSeenView({ tripId, role, today = new Date().toISOString().slice(0, 10) }) {
  const facts = await findTripSeenFacts(tripId, { includeHidden: canEdit(role) });
  if (!facts) return { landmarks: [], oneShots: [] };
  const { trip } = facts;
  const landmarksById = new Map(trip.stops.filter((stop) => stop.landmark).map((stop) => [stop.landmark.id, stop.landmark]));
  const landmarks = seenLandmarks({
    matches: facts.matches,
    stopLandmarkIds: [...landmarksById.keys()],
    tickedIds: facts.tickedIds,
    landmarksById,
  });
  const days = tripDays(trip, today);
  const places = new Set(trip.stops.map((stop) => stop.countryCode));
  const shots = facts.oneShots.filter((shot) => oneShotOnTrip(shot, { days, places, tripPhotoIds: facts.tripPhotoIds }));

  // Each one's picture: a landmark's first photo on the trip; a One Shot's first photo the caller may see
  const items = await photoItems([...new Set([...landmarks.map((seen) => seen.photoIds[0]), ...shots.flatMap((shot) => shot.photoIds)].filter(Boolean))], role);
  return {
    landmarks: landmarks.map((seen) => ({
      ...seen.landmark,
      how: seen.how,
      photoCount: seen.photoIds.length,
      photo: (seen.photoIds[0] && items.get(seen.photoIds[0])) ?? null,
    })),
    oneShots: shots.map((shot) => ({
      itemKey: shot.itemKey,
      seenOn: toDateOnly(shot.seenOn),
      datePrecision: shot.datePrecision,
      countryCode: shot.countryCode,
      photo: items.get(shot.photoIds.find((id) => items.has(id))) ?? null,
    })),
  };
}

export const getMapPhotoGroupsHandler = handler(D, 'Get photo folders', async (req, res) => {
  const { map, role } = await loadMap(req, req.params.mapId);
  if (!canView(role)) return notFound(req, res, D, EVENT_MESSAGES.mapNotFound);
  return sendDataResponse(res, 200, await photoGroupsView({ map, role }));
});

export const getTripSeenHandler = handler(D, 'Get what was seen on a trip', async (req, res) => {
  const { trip, role } = await loadTrip(req, req.params.tripId);
  if (!canView(role)) return notFound(req, res, D, EVENT_MESSAGES.tripNotFound);
  return sendDataResponse(res, 200, await tripSeenView({ tripId: trip.id, role }));
});
