// The photo album's galleries (17 Dec 2026, the user's redesign): how each is sorted, laid out
// (photos or a list) and headed, and the words on a photo. Pure, apart from the choices kept for
// the visit (sessionStorage). The views and folders are utils/photos/photoFolders.js.
import { countryName } from '@/utils/map/countries';
import { formatDay } from '@/utils/functions/dates';
import { photoCaption } from './photoCaption';

// How a gallery can be sorted: each its words and the photo list's `order` (docs/API.md
// "Reading and changing"; null is the list's own: the whole map newest added first, a country's
// or a trip's gallery in its own order)
export const ALBUM_SORTS = Object.freeze({
  addedNewest: { id: 'addedNewest', label: 'Newest added first', order: null },
  addedOldest: { id: 'addedOldest', label: 'Oldest added first', order: 'firstAdded' },
  takenNewest: { id: 'takenNewest', label: 'Newest taken first', order: 'recent' },
  takenOldest: { id: 'takenOldest', label: 'Oldest taken first', order: 'taken' },
  gallery: { id: 'gallery', label: 'Your order', order: null },
});

// Which sorts a gallery offers, its own first: the newest added; anything by the day taken (the
// months, the search, the photos on no trip); a country's or a trip's, which has its own order
export const SORTS_FOR = Object.freeze({
  added: Object.freeze(['addedNewest', 'addedOldest']),
  taken: Object.freeze(['takenNewest', 'takenOldest']),
  gallery: Object.freeze(['gallery', 'takenNewest', 'takenOldest']),
});

/** A gallery's sorts (`kind` a SORTS_FOR key), its own first. */
export const sortChoices = (kind) => (SORTS_FOR[kind] ?? SORTS_FOR.taken).map((id) => ALBUM_SORTS[id]);

/** The sort a gallery starts with. */
export const firstSort = (kind) => (SORTS_FOR[kind] ?? SORTS_FOR.taken)[0];

/** A sort the gallery offers, else its first. */
export const usableSort = (kind, id) => ((SORTS_FOR[kind] ?? SORTS_FOR.taken).includes(id) ? id : firstSort(kind));

/** The photo list's `order` for a sort: `{ order }`, or nothing for the list's own. */
export function sortFilters(id) {
  const order = ALBUM_SORTS[id]?.order;
  return order ? { order } : {};
}

// The country and trip cards' sorts (no photo list: the cards are sorted where they are)
export const CARD_SORTS = Object.freeze({
  name: { id: 'name', label: 'A to Z' },
  most: { id: 'most', label: 'Most photos first' },
  newest: { id: 'newest', label: 'Newest first' },
  oldest: { id: 'oldest', label: 'Oldest first' },
});
export const CARD_SORTS_FOR = Object.freeze({
  country: Object.freeze(['name', 'most', 'newest']),
  trip: Object.freeze(['newest', 'oldest', 'name', 'most']),
});

// A card's day: a trip's start, else its newest photo's
const cardDay = (folder) => String(folder.trip?.startDate ?? folder.lastShotAt ?? '');

/**
 * The cards in a sort's order (`sortId` a CARD_SORTS key); the photos on no country or no trip
 * stay last, as they're no place or trip of their own.
 */
export function sortFolders(folders, sortId) {
  const loose = folders.filter((folder) => folder.kind === 'unplaced' || folder.tripId === 'none');
  const rest = folders.filter((folder) => !loose.includes(folder));
  const byName = (a, b) => a.title.localeCompare(b.title);
  const compare = {
    name: byName,
    most: (a, b) => b.count - a.count || byName(a, b),
    newest: (a, b) => cardDay(b).localeCompare(cardDay(a)) || byName(a, b),
    oldest: (a, b) => (cardDay(a) || '9999').localeCompare(cardDay(b) || '9999') || byName(a, b),
  }[sortId];
  return [...(compare ? [...rest].sort(compare) : rest), ...loose];
}

// Photos as tiles or a list (the gallery's two buttons), kept for the visit
export const ALBUM_LAYOUTS = Object.freeze(['grid', 'list']);
export const ALBUM_LAYOUT_KEY = 'mpv:albumLayout';
// Each gallery's sort, by kind, kept for the visit
export const ALBUM_SORT_KEY = 'mpv:albumSort';

function readKept(key) {
  try {
    return sessionStorage.getItem(key);
  } catch {
    return null;
  }
}
function keep(key, value) {
  try {
    sessionStorage.setItem(key, value);
  } catch {
    // Storage blocked: it stays chosen while the album is open
  }
}

/** The layout kept for the visit, else tiles. */
export const keptAlbumLayout = () => (ALBUM_LAYOUTS.includes(readKept(ALBUM_LAYOUT_KEY)) ? readKept(ALBUM_LAYOUT_KEY) : 'grid');
export const keepAlbumLayout = (layout) => keep(ALBUM_LAYOUT_KEY, layout);

function keptSorts() {
  try {
    const sorts = JSON.parse(readKept(ALBUM_SORT_KEY) || '{}');
    return sorts && typeof sorts === 'object' ? sorts : {};
  } catch {
    return {};
  }
}
/** The sort kept for a kind of gallery (a SORTS_FOR key, or a card kind), else its first. */
export function keptAlbumSort(kind, choices = SORTS_FOR[kind] ?? CARD_SORTS_FOR[kind] ?? []) {
  const kept = keptSorts()[kind];
  return choices.includes(kept) ? kept : choices[0];
}
export const keepAlbumSort = (kind, id) => keep(ALBUM_SORT_KEY, JSON.stringify({ ...keptSorts(), [kind]: id }));

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const dayStart = (date) => new Date(date.getFullYear(), date.getMonth(), date.getDate()).getTime();
const daysBefore = (date, days) => new Date(date.getFullYear(), date.getMonth(), date.getDate() - days).getTime();

/**
 * The newest added's headings (the user's design: "Today", "Last 7 days"), by the day a photo was
 * added, on this device's calendar: Today, Yesterday, Last 7 days, Last 30 days, then its month
 * ("March 2026"). `now` a time in ms. A photo with no `addedAt`: "Added earlier".
 */
export function addedHeading(photo, now) {
  const at = Date.parse(photo?.addedAt ?? '');
  if (!Number.isFinite(at)) return 'Added earlier';
  const today = new Date(now);
  if (at >= dayStart(today)) return 'Today';
  if (at >= daysBefore(today, 1)) return 'Yesterday';
  if (at >= daysBefore(today, 6)) return 'Last 7 days';
  if (at >= daysBefore(today, 29)) return 'Last 30 days';
  const added = new Date(at);
  return `${MONTHS[added.getMonth()]} ${added.getFullYear()}`;
}

/** The oldest added first: each photo under the month it was added ("March 2026"). */
export function addedMonthHeading(photo) {
  const at = Date.parse(photo?.addedAt ?? '');
  if (!Number.isFinite(at)) return 'Added earlier';
  const added = new Date(at);
  return `${MONTHS[added.getMonth()]} ${added.getFullYear()}`;
}

/**
 * Where a photo was taken, on its tile and in the list: its landmark and country ("Petra,
 * Jordan"), else its country, else "Unplaced" (one of the unplaced photos: "No country yet" until
 * 2 Jan 2027, the browser test run's finding 16). In a country's own gallery (`country` false)
 * only the landmark, else null: the gallery says the country.
 */
export function photoPlace(photo, { country = true } = {}) {
  const landmark = photo?.landmarks?.find((l) => l.confirmed)?.name ?? null;
  if (!country) return landmark;
  const place = photo?.countryCode ? countryName(photo.countryCode) : null;
  if (landmark && place) return `${landmark}, ${place}`;
  return landmark ?? place ?? 'Unplaced';
}

/** A photo's own name in the list: its caption (a capital first letter), else where it was taken, else "Photo" (or "Video"). */
export function photoName(photo, place = photoPlace(photo)) {
  return photoCaption(photo) || place || (photo?.kind === 'VIDEO' ? 'Video' : 'Photo');
}

/** The list's line under a photo's name: where (when not its name) and when it was taken: "Petra, Jordan · 4 Jul 2023". */
export function photoLine(photo, place = photoPlace(photo)) {
  const name = photoName(photo, place);
  const taken = photo?.takenAt ? `Taken ${formatDay(photo.takenAt)}` : photo?.addedAt ? `Added ${formatDay(photo.addedAt)}` : '';
  return [place && place !== name ? place : null, taken || null].filter(Boolean).join(' · ');
}

// The most photos chosen at once: a slideshow's, and the most tagged at once
export const ALBUM_CHOOSE_MAX = 500;

/** "3 chosen", "1 chosen". */
export const chosenWords = (count) => `${count.toLocaleString('en-GB')} chosen`;
