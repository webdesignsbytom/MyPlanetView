// The photo album's views and folders (docs/API.md "Photo folders"; 15 Dec 2026, the user's
// wish: "the album should have menus to order photos by date, country, trip", and a country's
// trips each a smaller album: "if i clicked on vietnam i could find my images for the 2012 trip
// the 2015 trip and the 2020 trip"). One photo, three ways in: the whole album, its country's
// folder, its trip's. Pure: the counts come from GET …/photo-groups (hooks/usePhotoGroups.js).
import { countryName } from '@/utils/map/countries';
import { tripDatesOf } from '@/utils/trips/tripDates';

export const ALBUM_VIEWS = Object.freeze([
  { id: 'added', label: 'Newest added' },
  { id: 'taken', label: 'By date taken' },
  { id: 'country', label: 'By country' },
  { id: 'trip', label: 'By trip' },
  // The album's search: its tags, and whatever else the map knows (15 Dec 2026, the user's wish:
  // "we need a search by tag button in here"; docs/API.md "Photo tags and search")
  { id: 'tags', label: 'Search by tag' },
]);
export const ALBUM_VIEW_IDS = ALBUM_VIEWS.map((view) => view.id);
// The view chosen, kept for the visit
export const ALBUM_VIEW_KEY = 'mpv:albumView';
// A folder key for the photos on no trip
export const NO_TRIP = 'none';

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

/** "March 2015" from a photo's `takenAt` (the day the camera says, as written), else "Date not known". */
export function monthHeading(photo) {
  const match = /^(\d{4})-(\d{2})/.exec(photo?.takenAt ?? '');
  return match ? `${MONTHS[Number(match[2]) - 1]} ${match[1]}` : 'Date not known';
}

const yearOf = (iso) => (iso ? String(iso).slice(0, 4) : null);

/** The years a folder's photos were taken in: "2015", "2012 to 2020", or "" with none. */
export function folderYears(folder) {
  const first = yearOf(folder?.firstShotAt);
  const last = yearOf(folder?.lastShotAt);
  if (!first) return '';
  return first === last || !last ? first : `${first} to ${last}`;
}

export const photoCountWords = (count) => `${count} ${count === 1 ? 'photo' : 'photos'}`;

/** A folder's line under its name: "12 photos · 2015". */
export function folderLine(folder, when = folderYears(folder)) {
  return [photoCountWords(folder.count), when].filter(Boolean).join(' · ');
}

/**
 * The album's country folders, A to Z by name, then the unplaced photos ("No country yet"):
 * `[{ key, kind: 'country'|'unplaced', code, title, line, count, cover }]`.
 */
export function countryFolders(groups) {
  if (!groups) return [];
  const folders = groups.countries
    .map((folder) => ({ key: folder.countryCode, kind: 'country', code: folder.countryCode, title: countryName(folder.countryCode), line: folderLine(folder), count: folder.count, cover: folder.cover }))
    .sort((a, b) => a.title.localeCompare(b.title));
  if (groups.unplaced) {
    folders.push({ key: 'unplaced', kind: 'unplaced', code: null, title: 'No country yet', line: folderLine(groups.unplaced), count: groups.unplaced.count, cover: groups.unplaced.cover });
  }
  return folders;
}

// Newest trips first; one with no dates after those with them
const byStartNewest = (a, b) => (b.trip?.startDate ?? '').localeCompare(a.trip?.startDate ?? '');
const byStartOldest = (a, b) => (a.trip?.startDate ?? '9999').localeCompare(b.trip?.startDate ?? '9999');

function tripFolder(folder, tripsById) {
  const trip = tripsById.get(folder.tripId) ?? null;
  const dates = trip ? tripDatesOf(trip) : '';
  return {
    key: folder.tripId,
    kind: 'trip',
    tripId: folder.tripId,
    trip,
    title: trip?.title || 'A trip',
    line: folderLine(folder, dates || folderYears(folder)),
    count: folder.count,
    cover: folder.cover ?? (trip?.coverThumbUrl ? { id: `cover-${folder.tripId}`, thumbUrl: trip.coverThumbUrl } : null),
  };
}

const noTripFolder = (folder) => ({ key: NO_TRIP, kind: 'trip', tripId: NO_TRIP, trip: null, title: 'Not on a trip', line: folderLine(folder), count: folder.count, cover: folder.cover });

/**
 * The album's trip folders, newest trip first, then "Not on a trip": the trips with photos,
 * named from `trips` (the map's own).
 */
export function tripFolders(groups, trips = []) {
  if (!groups) return [];
  const tripsById = new Map(trips.map((trip) => [trip.id, trip]));
  const folders = groups.trips.map((folder) => tripFolder(folder, tripsById)).sort(byStartNewest);
  if (groups.noTrip) folders.push(noTripFolder(groups.noTrip));
  return folders;
}

/**
 * A country's trip folders, oldest trip first, then its photos on no trip: only when they say
 * something, so a country whose photos are all from one trip, or none, has none ([]).
 * `code` null is the unplaced photos.
 */
export function countryTripFolders(groups, code, trips = []) {
  if (!groups) return [];
  const tripsById = new Map(trips.map((trip) => [trip.id, trip]));
  const mine = groups.groups.filter((group) => (group.countryCode ?? null) === (code ?? null));
  const onTrips = mine.filter((group) => group.tripId);
  if (!onTrips.length || mine.length < 2) return [];
  const folders = onTrips.map((group) => tripFolder(group, tripsById)).sort(byStartOldest);
  const loose = mine.find((group) => !group.tripId);
  if (loose) folders.push(noTripFolder(loose));
  return folders;
}

/** The photo list's filters for a folder: a country's, the unplaced, a trip's (or no trip), or a country's trip. */
export function folderFilters(source, folder, { country } = {}) {
  if (folder.kind === 'unplaced') return { ...source, unplaced: true };
  if (folder.kind === 'country') return { ...source, country: folder.code };
  return { ...source, tripId: folder.tripId, ...(country ? { country } : {}) };
}

/** The view kept for the visit, else the first. */
export function keptAlbumView() {
  try {
    const kept = sessionStorage.getItem(ALBUM_VIEW_KEY);
    return ALBUM_VIEW_IDS.includes(kept) ? kept : ALBUM_VIEW_IDS[0];
  } catch {
    return ALBUM_VIEW_IDS[0];
  }
}

export function keepAlbumView(view) {
  try {
    sessionStorage.setItem(ALBUM_VIEW_KEY, view);
  } catch {
    // Storage blocked: it stays chosen while the album is open
  }
}
