// Mock mode only: the photo album's folders and what you saw on a trip (docs/API.md "Photo
// folders", "Seen on a trip"; 15 Dec 2026). The server's rules (utils/photoGroups.js,
// utils/tripSeen.js) copied and compared by a test (tests/unit/dev/mock/photoGroups.test.js);
// the views read the store as the server's controllers/photoGroups.js reads the database.
import { UK } from '@/utils/map/ukNations';
import { getDb } from './store';
import { byPosition } from './photoOrder';
import { canSeePhoto, landmarkById, photoListItem } from './views';

const NO_TRIP = '';

export const folderCountry = (countryCode, splitUk) => (!countryCode || (countryCode === UK && splitUk) ? null : countryCode);

// By code, the unplaced (null) last
const byCode = (a, b) => (a.countryCode === b.countryCode ? 0 : !a.countryCode ? 1 : !b.countryCode ? -1 : a.countryCode < b.countryCode ? -1 : 1);
const time = (value) => (value ? new Date(value).getTime() : null);
const earlier = (a, b) => (!a ? b : !b ? a : time(a) < time(b) ? a : b);
const later = (a, b) => (!a ? b : !b ? a : time(a) > time(b) ? a : b);

function addTo(folders, key, fields, group) {
  const folder = folders.get(key) ?? { ...fields, count: 0, firstShotAt: null, lastShotAt: null, coverId: null };
  folder.count += group.count;
  folder.firstShotAt = earlier(folder.firstShotAt, group.firstShotAt);
  folder.lastShotAt = later(folder.lastShotAt, group.lastShotAt);
  folders.set(key, folder);
  return folder;
}

const firstInGallery = (a, b) =>
  !a ? b : !b ? a : a.countryPosition < b.countryPosition || (a.countryPosition === b.countryPosition && a.id < b.id) ? a : b;

const MONTH = /^\d{4}-\d{2}$/;

/** The server's photoMonths: `[{ month: 'YYYY-MM', count, coverId }]`, newest first. */
export function photoMonths({ counts = [], covers = [] } = {}) {
  const coverOf = new Map(covers.map((cover) => [cover.month, cover.id]));
  return counts
    .filter((row) => MONTH.test(row.month ?? ''))
    .map((row) => ({ month: row.month, count: Number(row.count), coverId: coverOf.get(row.month) ?? null }))
    .sort((a, b) => (a.month < b.month ? 1 : a.month > b.month ? -1 : 0));
}

/** The server's photoFolders: `{ total, countries, unplaced, trips, noTrip, groups, months }`. */
export function photoFolders({ counts = [], covers = { byGroup: [], byTrip: [] }, months = {}, splitUk = false }) {
  const groups = new Map();
  const countries = new Map();
  const trips = new Map();
  const onNoTrip = new Map();
  let total = 0;
  for (const row of counts) {
    const countryCode = folderCountry(row.countryCode, splitUk);
    const tripId = row.tripId ?? null;
    total += row.count;
    addTo(groups, `${countryCode ?? NO_TRIP}|${tripId ?? NO_TRIP}`, { countryCode, tripId }, row);
    addTo(countries, countryCode ?? NO_TRIP, { countryCode }, row);
    addTo(tripId ? trips : onNoTrip, tripId ?? NO_TRIP, tripId ? { tripId } : {}, row);
  }
  const noTrip = onNoTrip.get(NO_TRIP) ?? null;
  const groupCover = new Map();
  const countryCover = new Map();
  for (const cover of covers.byGroup ?? []) {
    const countryCode = folderCountry(cover.countryCode, splitUk);
    const groupKey = `${countryCode ?? NO_TRIP}|${cover.tripId ?? NO_TRIP}`;
    const countryKey = countryCode ?? NO_TRIP;
    const row = { id: cover.id, countryPosition: Number(cover.countryPosition) };
    groupCover.set(groupKey, firstInGallery(groupCover.get(groupKey), row));
    countryCover.set(countryKey, firstInGallery(countryCover.get(countryKey), row));
  }
  for (const [key, folder] of groups) folder.coverId = groupCover.get(key)?.id ?? null;
  for (const [key, folder] of countries) folder.coverId = countryCover.get(key)?.id ?? null;
  for (const cover of covers.byTrip ?? []) {
    const folder = trips.get(cover.tripId);
    if (folder) folder.coverId = cover.id;
  }
  if (noTrip) {
    const firstGroup = [...groups.values()].filter((group) => !group.tripId && group.coverId).sort(byCode)[0];
    noTrip.coverId = firstGroup?.coverId ?? null;
  }
  const newestFirst = (a, b) => (time(b.lastShotAt) ?? 0) - (time(a.lastShotAt) ?? 0);
  const unplaced = countries.get(NO_TRIP) ?? null;
  countries.delete(NO_TRIP);
  return {
    total,
    countries: [...countries.values()].sort(byCode),
    unplaced: unplaced && { count: unplaced.count, firstShotAt: unplaced.firstShotAt, lastShotAt: unplaced.lastShotAt, coverId: unplaced.coverId },
    trips: [...trips.values()].sort(newestFirst),
    noTrip,
    groups: [...groups.values()].sort((a, b) => byCode(a, b) || (a.tripId ?? '').localeCompare(b.tripId ?? '')),
    months: photoMonths(months),
  };
}

const dateOnly = (value) => (value ? new Date(value).toISOString().slice(0, 10) : null);

/** The server's tripDays. */
export function tripDays(trip, today) {
  const from = dateOnly(trip.startDate);
  if (!from) return null;
  const end = dateOnly(trip.endDate);
  if (end) return { from, to: end < from ? from : end };
  return { from, to: trip.status === 'ACTIVE' && today > from ? today : from };
}

/** The server's seenLandmarks. */
export function seenLandmarks({ matches = [], stopLandmarkIds = [], tickedIds = [], landmarksById = new Map() }) {
  const byLandmark = new Map();
  const sorted = [...matches].sort((a, b) => new Date(a.shotAt) - new Date(b.shotAt) || String(a.photoId).localeCompare(String(b.photoId)));
  for (const match of sorted) {
    const seen = byLandmark.get(match.landmark.id) ?? { landmark: match.landmark, how: 'photo', photoIds: [] };
    if (!seen.photoIds.includes(match.photoId)) seen.photoIds.push(match.photoId);
    byLandmark.set(match.landmark.id, seen);
  }
  const ticked = new Set(tickedIds);
  for (const id of new Set(stopLandmarkIds)) {
    if (byLandmark.has(id) || !ticked.has(id) || !landmarksById.has(id)) continue;
    byLandmark.set(id, { landmark: landmarksById.get(id), how: 'tick', photoIds: [] });
  }
  return [...byLandmark.values()];
}

/** The server's oneShotOnTrip. */
export function oneShotOnTrip(shot, { days, places, tripPhotoIds }) {
  if ((shot.photoIds ?? []).some((id) => tripPhotoIds.has(id))) return true;
  if (!days || shot.datePrecision !== 'DAY') return false;
  const on = dateOnly(shot.seenOn);
  if (!on || on < days.from || on > days.to) return false;
  return !shot.countryCode || places.has(shot.countryCode);
}

const shotAtOf = (photo) => photo.shotAt ?? photo.takenAt ?? photo.createdAt;
const iso = (value) => (value ? new Date(value).toISOString() : null);

// Each folder's cover as a list item (null when it has none the caller may see)
function folderView(folder, byId, role) {
  if (!folder) return null;
  const { coverId, ...rest } = folder;
  const cover = coverId ? byId.get(coverId) : null;
  return { ...rest, firstShotAt: iso(folder.firstShotAt), lastShotAt: iso(folder.lastShotAt), cover: cover ? photoListItem(cover, role) : null };
}

/** GET /api/maps/:mapId/photo-groups (and a map link's): the server's photoGroupsView over the store. */
export function photoGroupsView(map, role) {
  const photos = getDb().photos.filter((p) => p.mapId === map.id && canSeePhoto(p, role));
  const counts = new Map();
  for (const photo of photos) {
    const key = `${photo.countryCode ?? ''}|${photo.tripId ?? ''}`;
    const at = shotAtOf(photo);
    const group = counts.get(key) ?? { countryCode: photo.countryCode ?? null, tripId: photo.tripId ?? null, count: 0, firstShotAt: null, lastShotAt: null };
    group.count += 1;
    group.firstShotAt = earlier(group.firstShotAt, at);
    group.lastShotAt = later(group.lastShotAt, at);
    counts.set(key, group);
  }
  const firstOf = (list, field) => [...list].sort(byPosition(field))[0];
  const byGroup = [...counts.values()].map((group) => {
    const first = firstOf(photos.filter((p) => (p.countryCode ?? null) === group.countryCode && (p.tripId ?? null) === group.tripId), 'countryPosition');
    return { id: first.id, countryCode: group.countryCode, tripId: group.tripId, countryPosition: first.countryPosition ?? 0 };
  });
  const tripIds = [...new Set(photos.map((p) => p.tripId).filter(Boolean))];
  const byTrip = tripIds.map((tripId) => ({ id: firstOf(photos.filter((p) => p.tripId === tripId), 'tripPosition').id, tripId }));
  // The months taken in (shotAt, UTC, as the server's to_char), each with its newest photo
  const monthOf = (photo) => iso(shotAtOf(photo)).slice(0, 7);
  const monthCounts = new Map();
  const monthCovers = new Map();
  const newer = (a, b) => (time(shotAtOf(a)) - time(shotAtOf(b))) || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0);
  for (const photo of photos) {
    const month = monthOf(photo);
    monthCounts.set(month, (monthCounts.get(month) ?? 0) + 1);
    const cover = monthCovers.get(month);
    if (!cover || newer(photo, cover) > 0) monthCovers.set(month, photo);
  }
  const months = {
    counts: [...monthCounts].map(([month, count]) => ({ month, count })),
    covers: [...monthCovers].map(([month, photo]) => ({ id: photo.id, month })),
  };
  const folders = photoFolders({ counts: [...counts.values()], covers: { byGroup, byTrip }, months, splitUk: Boolean(map.splitUk) });
  const byId = new Map(photos.map((p) => [p.id, p]));
  const view = (folder) => folderView(folder, byId, role);
  return {
    total: folders.total,
    countries: folders.countries.map(view),
    unplaced: view(folders.unplaced),
    trips: folders.trips.map(view),
    noTrip: view(folders.noTrip),
    groups: folders.groups.map(view),
    months: folders.months.map((month) => ({ month: month.month, count: month.count, cover: month.coverId && byId.get(month.coverId) ? photoListItem(byId.get(month.coverId), role) : null })),
  };
}

const landmarkView = (landmark) => ({
  id: landmark.id,
  name: landmark.name,
  slug: landmark.slug,
  countryCode: landmark.countryCode,
  isUnesco: Boolean(landmark.isUnesco),
  wikidataId: landmark.wikidataId,
});

/** GET /api/trips/:tripId/seen (and a trip link's): the server's tripSeenView over the store. */
export function tripSeenView(trip, role, { today = new Date().toISOString().slice(0, 10) } = {}) {
  const db = getDb();
  const tripPhotos = db.photos.filter((p) => p.tripId === trip.id && canSeePhoto(p, role));
  const tripPhotoIds = new Set(tripPhotos.map((p) => p.id));
  const shotAt = new Map(tripPhotos.map((p) => [p.id, shotAtOf(p)]));
  const matches = db.photoLandmarks
    .filter((pl) => pl.confirmed && tripPhotoIds.has(pl.photoId) && landmarkById(pl.landmarkId))
    .map((pl) => ({ photoId: pl.photoId, landmark: landmarkById(pl.landmarkId), shotAt: shotAt.get(pl.photoId) }));
  const stops = db.stops.filter((s) => s.tripId === trip.id);
  const stopLandmarks = stops.map((s) => (s.landmarkId ? landmarkById(s.landmarkId) : null)).filter(Boolean);
  const landmarksById = new Map(stopLandmarks.map((lm) => [lm.id, lm]));
  const tickedIds = db.landmarkVisits.filter((v) => v.mapId === trip.mapId).map((v) => v.landmarkId);
  const landmarks = seenLandmarks({ matches, stopLandmarkIds: [...landmarksById.keys()], tickedIds, landmarksById });
  const days = tripDays(trip, today);
  const places = new Set(stops.map((s) => s.countryCode));
  const shots = (db.oneShots ?? [])
    .filter((shot) => shot.mapId === trip.mapId)
    .map((shot) => ({ ...shot, photoIds: shot.photoIds ?? (shot.photoId ? [shot.photoId] : []) }))
    .filter((shot) => oneShotOnTrip(shot, { days, places, tripPhotoIds }));
  const visible = new Map(db.photos.filter((p) => p.mapId === trip.mapId && canSeePhoto(p, role)).map((p) => [p.id, p]));
  const item = (id) => (id && visible.get(id) ? photoListItem(visible.get(id), role) : null);
  return {
    landmarks: landmarks.map((seen) => ({ ...landmarkView(seen.landmark), how: seen.how, photoCount: seen.photoIds.length, photo: item(seen.photoIds[0]) })),
    oneShots: shots.map((shot) => ({
      itemKey: shot.itemKey,
      seenOn: dateOnly(shot.seenOn),
      datePrecision: shot.datePrecision ?? null,
      countryCode: shot.countryCode ?? null,
      photo: item(shot.photoIds.find((id) => visible.has(id))),
    })),
  };
}
