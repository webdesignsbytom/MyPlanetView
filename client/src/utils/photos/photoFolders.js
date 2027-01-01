// The photo album's views and folders (docs/API.md "Photo folders"; 15 Dec 2026, the user's
// wish: "the album should have menus to order photos by date, country, trip", and a country's
// trips each a smaller album: "if i clicked on vietnam i could find my images for the 2012 trip
// the 2015 trip and the 2020 trip"). One photo, three ways in: the whole album, its country's
// folder, its trip's. Pure: the counts come from GET …/photo-groups (hooks/usePhotoGroups.js).
import { countryName } from '@/utils/map/countries';
import { tripDatesOf } from '@/utils/trips/tripDates';
import { plural } from '@/utils/functions/plural';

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

// The photos with no country, one name wherever they're shown (2 Jan 2027, the browser test run's
// finding 16; the user: "add a section on the album for unplaced"): the album's own section, the
// "By country" album of them, the upload's note pointing there and the statistics' button
export const UNPLACED_TITLE = 'Unplaced photos';
// The album's section of them: in its dropdown of views only while there are some, for the map's
// editors (who give them a country), last
export const UNPLACED_VIEW = 'unplaced';

/**
 * The album's dropdown of views (AlbumViewSelect): the five, then "Unplaced photos (3)" while there
 * are some (`unplacedCount`, the photo folders' count; null while not known), or while it's the
 * view showing (`current`), so the dropdown always has the view it shows. -> `[{ id, label }]`
 */
export function albumViewChoices(unplacedCount = 0, current = null) {
  if (!(unplacedCount > 0) && current !== UNPLACED_VIEW) return ALBUM_VIEWS;
  const label = unplacedCount > 0 ? `${UNPLACED_TITLE} (${Number(unplacedCount).toLocaleString('en-GB')})` : UNPLACED_TITLE;
  return [...ALBUM_VIEWS, { id: UNPLACED_VIEW, label }];
}
// A folder key for the photos on no trip
export const NO_TRIP = 'none';

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

/**
 * "March 2015" from a photo's `takenAt` (the day the camera says, as written), else the day it was
 * added (`addedAt`), as the server keeps it in that month (`shotAt`; 17 Dec 2026: the album's
 * years and months down the side count it there), else "Date not known".
 */
export function monthHeading(photo) {
  const match = /^(\d{4})-(\d{2})/.exec(photo?.takenAt ?? photo?.addedAt ?? '');
  return match ? `${MONTHS[Number(match[2]) - 1]} ${match[1]}` : 'Date not known';
}

const MONTH_KEY = /^(\d{4})-(\d{2})$/;
const pad = (n) => String(n).padStart(2, '0');

/** "February" from a month's key ("2024-02"), else "". */
export function monthName(month) {
  const match = MONTH_KEY.exec(month ?? '');
  return match ? MONTHS[Number(match[2]) - 1] : '';
}

/** "February 2024" from a month's key ("2024-02"), else "". */
export function monthTitle(month) {
  const match = MONTH_KEY.exec(month ?? '');
  return match ? `${MONTHS[Number(match[2]) - 1]} ${match[1]}` : '';
}

/** The days a month's photos were taken between, as the photo list takes them (`shotTo` not included). */
export function monthRange(month) {
  const match = MONTH_KEY.exec(month ?? '');
  if (!match) return null;
  const year = Number(match[1]);
  const next = Number(match[2]) === 12 ? `${year + 1}-01` : `${year}-${pad(Number(match[2]) + 1)}`;
  return { shotFrom: `${month}-01`, shotTo: `${next}-01` };
}

/** The days a year's photos were taken between ("2024"), as monthRange. */
export function yearRange(year) {
  return /^\d{4}$/.test(year ?? '') ? { shotFrom: `${year}-01-01`, shotTo: `${Number(year) + 1}-01-01` } : null;
}

/**
 * The album's years, newest first, each with its months, newest first (the album's "By date taken"
 * down the side; 17 Dec 2026, the user's redesign), from the photo folders' `months`
 * (`[{ month: 'YYYY-MM', count, cover }]`): `[{ year, count, cover, months: [{ month, label, count, cover }] }]`,
 * a year's cover its newest month's.
 */
export function albumYears(months = []) {
  const years = new Map();
  const newestFirst = [...(months ?? [])].filter((m) => MONTH_KEY.test(m?.month ?? '')).sort((a, b) => (a.month < b.month ? 1 : a.month > b.month ? -1 : 0));
  for (const month of newestFirst) {
    const year = month.month.slice(0, 4);
    const entry = years.get(year) ?? { year, count: 0, cover: null, months: [] };
    entry.count += month.count;
    entry.cover = entry.cover ?? month.cover ?? null;
    entry.months.push({ month: month.month, label: monthName(month.month), count: month.count, cover: month.cover ?? null });
    years.set(year, entry);
  }
  return [...years.values()];
}

const yearOf = (iso) => (iso ? String(iso).slice(0, 4) : null);

/** The years a folder's photos were taken in: "2015", "2012 to 2020", or "" with none. */
export function folderYears(folder) {
  const first = yearOf(folder?.firstShotAt);
  const last = yearOf(folder?.lastShotAt);
  if (!first) return '';
  return first === last || !last ? first : `${first} to ${last}`;
}

export const photoCountWords = (count) => plural(count, 'photo');

/** A folder's line under its name: "12 photos · 2015". */
export function folderLine(folder, when = folderYears(folder)) {
  return [photoCountWords(folder.count), when].filter(Boolean).join(' · ');
}

// When a folder's photos were taken, first and last (the album's cards sort by them)
const shotDates = (folder) => ({ firstShotAt: folder?.firstShotAt ?? null, lastShotAt: folder?.lastShotAt ?? null });

/**
 * The album's country folders, A to Z by name, then the unplaced photos ("Unplaced photos"; "No
 * country yet" until 2 Jan 2027, the browser test run's finding 16: one name for them everywhere):
 * `[{ key, kind: 'country'|'unplaced', code, title, line, count, cover }]`.
 */
export function countryFolders(groups) {
  if (!groups) return [];
  const folders = groups.countries
    .map((folder) => ({ key: folder.countryCode, kind: 'country', code: folder.countryCode, title: countryName(folder.countryCode), line: folderLine(folder), ...shotDates(folder), count: folder.count, cover: folder.cover }))
    .sort((a, b) => a.title.localeCompare(b.title));
  if (groups.unplaced) {
    folders.push({ key: 'unplaced', kind: 'unplaced', code: null, title: UNPLACED_TITLE, line: folderLine(groups.unplaced), ...shotDates(groups.unplaced), count: groups.unplaced.count, cover: groups.unplaced.cover });
  }
  return folders;
}

// Newest trips first; one with no dates after those with them
const byStartNewest = (a, b) => (b.trip?.startDate ?? '').localeCompare(a.trip?.startDate ?? '');
const byStartOldest = (a, b) => (a.trip?.startDate ?? '9999').localeCompare(b.trip?.startDate ?? '9999');

// A trip's years from its days: "2019", "2019 to 2020", or "" with none
function tripYears(trip) {
  const first = yearOf(trip?.startDate ?? trip?.endDate);
  const last = yearOf(trip?.endDate ?? trip?.startDate);
  if (!first) return '';
  return first === last ? first : `${first} to ${last}`;
}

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
    // On its card, the year alone: "3 photos · 2025"
    cardLine: folderLine(folder, tripYears(trip) || folderYears(folder)),
    ...shotDates(folder),
    count: folder.count,
    cover: folder.cover ?? (trip?.coverThumbUrl ? { id: `cover-${folder.tripId}`, thumbUrl: trip.coverThumbUrl } : null),
  };
}

const noTripFolder = (folder) => ({ key: NO_TRIP, kind: 'trip', tripId: NO_TRIP, trip: null, title: 'Not on a trip', line: folderLine(folder), ...shotDates(folder), count: folder.count, cover: folder.cover });

/**
 * The countries a trip's photos were taken in, A to Z: "Argentina · Chile" (the album's trip
 * heading; 17 Dec 2026), from the photo folders' `groups`; "" with none.
 */
export function tripCountryWords(groups, tripId) {
  if (!groups || !tripId || tripId === NO_TRIP) return '';
  const names = groups.groups.filter((group) => group.tripId === tripId && group.countryCode).map((group) => countryName(group.countryCode));
  return [...new Set(names)].sort((a, b) => a.localeCompare(b)).join(' · ');
}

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

/**
 * The view kept for the visit, else the first. The unplaced photos' section is kept too (the
 * upload's note opens the album on it): an album without it shows its first view instead.
 */
export function keptAlbumView() {
  try {
    const kept = sessionStorage.getItem(ALBUM_VIEW_KEY);
    return ALBUM_VIEW_IDS.includes(kept) || kept === UNPLACED_VIEW ? kept : ALBUM_VIEW_IDS[0];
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
