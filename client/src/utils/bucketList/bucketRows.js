// The bucket list page's list (16 Dec 2026, the user's design: a row per thing, its tick, a
// picture, its name, where and when, and its buttons; "All", "To do" and "Completed" over them).
// Pure: the filters, and each row's picture, place and day.
import { formatMomentDate } from '@/utils/moments/momentDates';
import { postersFor } from '@/utils/map/posterData';
import { bucketPlaceWords } from './bucketWords';
import { countryName } from '@/utils/map/countries';

export const BUCKET_FILTERS = Object.freeze([
  { id: 'all', label: 'All' },
  { id: 'todo', label: 'To do' },
  { id: 'done', label: 'Completed' },
]);

/** How many things each filter shows: `{ all, todo, done }`. */
export function filterCounts(items = []) {
  const done = items.filter((item) => item.done).length;
  return { all: items.length, todo: items.length - done, done };
}

/** The things a filter shows, in the list's order. */
export function itemsShown(items = [], filter = 'all') {
  if (filter === 'todo') return items.filter((item) => !item.done);
  if (filter === 'done') return items.filter((item) => item.done);
  return items;
}

/** What a filter with nothing in it says. */
export function emptyFilterWords(filter) {
  if (filter === 'todo') return 'Everything on the list is done.';
  if (filter === 'done') return 'Nothing ticked off yet.';
  return 'Nothing on it yet.';
}

/**
 * A row's pictures, best first, each tried in turn when one fails to load: its tick's first
 * photo (`{ kind: 'photo', src }`), then its place's travel poster (`{ kind: 'poster', poster }`:
 * the site's own artwork, so no credit line, which a landmark's Commons photo would need). None
 * left: a plain globe.
 */
export function rowPictures(item) {
  const pictures = [];
  const photo = item?.moment?.photos?.find((p) => p.thumbUrl || p.displayUrl);
  if (photo) pictures.push({ kind: 'photo', src: photo.thumbUrl || photo.displayUrl });
  const code = item?.countryCode || item?.moment?.countryCode || null;
  const poster = code ? postersFor(code)[0] : null;
  if (poster) pictures.push({ kind: 'poster', poster });
  return pictures;
}

/** Where a row's thing is: its own place, else where it was ticked off, or "". */
export function rowPlace(item) {
  const own = bucketPlaceWords(item);
  if (own || !item?.moment) return own;
  const moment = item.moment;
  const place = moment.landmark?.name || moment.placeName || '';
  return [place, moment.countryCode ? countryName(moment.countryCode) : ''].filter(Boolean).join(', ');
}

/** The day a thing was ticked off ("14 Apr 2019", "March 2024", "2019"), or "" (not done, or undated). */
export function rowDay(item) {
  return item?.done && item.moment ? formatMomentDate(item.moment) : '';
}
