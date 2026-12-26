// Mock mode only: a map's photo tags and the photo album's search (docs/API.md "Photo tags and
// search"; 15 Dec 2026, the user's wish: "a search by tag button" in the album, and the rest of
// docs/history/HISTORY.md job 11). The server's rules copied (server/src/utils/photoSearch.js; a test
// compares them), then its queries over the store (domain/photoTags.js). One difference: the
// store's photo ids aren't UUIDs, so any id goes where the server wants a UUID.
import { MOMENT_KINDS, MOMENT_KIND_LABELS } from '@/utils/moments/momentKinds';
import { ONE_SHOT_BY_KEY, isOneShotKey } from '@/utils/oneShots/oneShotItems';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { PHOTO_TAGS_MAX, cleanPhotoTag } from '@/utils/photos/photoTags';
import { getDb } from './store';

// What a search finds, in the order they're listed
export const PHOTO_SEARCH_KINDS = Object.freeze(['tag', 'country', 'landmark', 'trip', 'year', 'moment', 'oneShot', 'caption']);
// The words searched for: one line, at most 60 characters
export const PHOTO_SEARCH_MAX = 60;
// The most of each kind a search lists (a caption's search is one result)
export const PHOTO_SEARCH_PER_KIND = 8;
// Photos tagged at once (the album's "Tag photos")
export const TAG_PHOTOS_MAX = 500;

const NOT_IN_A_LINE = /[\p{Cc}\u{2028}\u{2029}\u{202A}-\u{202E}\u{2066}-\u{2069}]/gu;

/** The words searched for, cleaned: one line, single spaces, trimmed, cut to the most; '' when none. */
export function cleanSearchText(value) {
  if (typeof value !== 'string') return '';
  const oneLine = value.replace(/<[^>]*>/g, '').replace(NOT_IN_A_LINE, ' ').replace(/\s+/g, ' ').trim();
  return Array.from(oneLine).slice(0, PHOTO_SEARCH_MAX).join('').trim();
}

/** Text as compared: lower case, accents off ("Família" finds "familia"). */
export const searchKey = (value) =>
  String(value ?? '')
    .normalize('NFD')
    .replace(/\p{M}/gu, '')
    .toLowerCase();

/** Whether `label` holds the words searched for (every word, anywhere in it). */
export function matchesSearch(label, q) {
  const words = searchKey(q).split(' ').filter(Boolean);
  if (!words.length) return false;
  const text = searchKey(label);
  return words.every((word) => text.includes(word));
}

/** The search filters a photo list takes: `{ ok: true, value: { tag, q, momentKind, oneShot } }` or `{ ok: false }`. */
export function parsePhotoSearchFilters(query = {}) {
  const value = {};
  if (query.tag !== undefined) {
    const tag = cleanPhotoTag(query.tag);
    if (!tag) return { ok: false };
    value.tag = tag;
  }
  if (query.q !== undefined) {
    const q = cleanSearchText(query.q);
    if (!q) return { ok: false };
    value.q = q;
  }
  if (query.momentKind !== undefined) {
    if (!MOMENT_KINDS.includes(query.momentKind)) return { ok: false };
    value.momentKind = query.momentKind;
  }
  if (query.oneShot !== undefined) {
    if (!isOneShotKey(query.oneShot)) return { ok: false };
    value.oneShot = query.oneShot;
  }
  return { ok: true, value };
}

/** A map's tags from the photos' spellings `[{ tag, count }]`: one per tag whatever its capitals, most photos first. */
export function mapTagCounts(rows) {
  const byKey = new Map();
  for (const { tag, count } of rows) {
    const key = tag.toLowerCase();
    const entry = byKey.get(key) ?? { count: 0, spellings: [] };
    entry.count += count;
    entry.spellings.push({ tag, count });
    byKey.set(key, entry);
  }
  const tags = [...byKey.values()].map(({ count, spellings }) => {
    const best = [...spellings].sort((a, b) => b.count - a.count || a.tag.localeCompare(b.tag))[0];
    return { tag: best.tag, count };
  });
  return tags.sort((a, b) => b.count - a.count || a.tag.localeCompare(b.tag));
}

/** A tag for many photos at once: `{ tag, photoIds }`. -> `{ ok: true, value }` or `{ ok: false }`. */
export function parseTagPhotos(body = {}) {
  const tag = cleanPhotoTag(body?.tag);
  const ids = body?.photoIds;
  if (!tag || !Array.isArray(ids) || !ids.length || ids.length > TAG_PHOTOS_MAX || !ids.every((id) => typeof id === 'string' && id)) return { ok: false };
  return { ok: true, value: { tag, photoIds: [...new Set(ids)] } };
}

/** A tag renamed across a map: `{ from, to }`, both cleaned. -> `{ ok: true, value }` or `{ ok: false }`. */
export function parseTagRename(body = {}) {
  const from = cleanPhotoTag(body?.from);
  const to = cleanPhotoTag(body?.to);
  if (!from || !to) return { ok: false };
  return { ok: true, value: { from, to } };
}

const byCountThenLabel = (a, b) => b.count - a.count || a.label.localeCompare(b.label);
const found = (q, items) =>
  items
    .filter((item) => item.count > 0 && matchesSearch(item.label, q))
    .sort(byCountThenLabel)
    .slice(0, PHOTO_SEARCH_PER_KIND);

/** What a search finds on a map, from `facts` (as the server's photoSearchResults). */
export function photoSearchResults(q, facts) {
  const text = cleanSearchText(q);
  if (!text) return [];
  const results = [
    ...found(text, (facts.tags ?? []).map(({ tag, count }) => ({ kind: 'tag', value: tag, label: tag, count }))),
    ...found(text, (facts.countries ?? []).map(({ code, name, count }) => ({ kind: 'country', value: code, label: name, count }))),
    ...found(text, (facts.landmarks ?? []).map(({ id, name, count }) => ({ kind: 'landmark', value: id, label: name, count }))),
    ...found(text, (facts.trips ?? []).map(({ id, title, count }) => ({ kind: 'trip', value: id, label: title, count }))),
    ...(facts.years ?? [])
      .filter(({ year, count }) => count > 0 && /^\d{1,4}$/.test(text) && String(year).startsWith(text))
      .sort((a, b) => b.year - a.year)
      .slice(0, PHOTO_SEARCH_PER_KIND)
      .map(({ year, count }) => ({ kind: 'year', value: String(year), label: String(year), count })),
    ...found(text, (facts.moments ?? []).map(({ kind, label, count }) => ({ kind: 'moment', value: kind, label, count }))),
    ...found(text, (facts.oneShots ?? []).map(({ key, name, count }) => ({ kind: 'oneShot', value: key, label: name, count }))),
  ];
  if (facts.captions > 0) results.push({ kind: 'caption', value: text, label: text, count: facts.captions });
  return results;
}

// The store's queries

const sameTag = (a, b) => a.toLowerCase() === b.toLowerCase();
const shotYear = (photo) => new Date(photo.shotAt ?? photo.takenAt ?? photo.createdAt).getUTCFullYear();
// A One Shot's tick's photos (an older store's one `photoId`)
const tickPhotos = (tick) => tick.photoIds ?? (tick.photoId ? [tick.photoId] : []);

// The photos on the map's moments of each kind: `Map(kind -> Set(photoId))`, a hidden moment's
// only for those who see hidden things (`mapId` null: every map's, as a moment only ever holds its
// own map's photos)
function momentPhotoIds(mapId, includeHidden) {
  const byKind = new Map();
  for (const moment of getDb().moments || []) {
    if ((mapId && moment.mapId !== mapId) || (moment.hidden && !includeHidden)) continue;
    const ids = byKind.get(moment.kind) ?? new Set();
    (moment.photoIds || []).forEach((id) => ids.add(id));
    byKind.set(moment.kind, ids);
  }
  return byKind;
}

// The photos on each One Shot's tick: `Map(itemKey -> Set(photoId))` (`mapId` null: every map's)
function oneShotPhotoIds(mapId) {
  const byKey = new Map();
  for (const tick of getDb().oneShots || []) {
    if (mapId && tick.mapId !== mapId) continue;
    const ids = byKey.get(tick.itemKey) ?? new Set();
    tickPhotos(tick).forEach((id) => ids.add(id));
    byKey.set(tick.itemKey, ids);
  }
  return byKey;
}

/**
 * The search's filters on a photo list (photoPage): `(photo) => boolean`, or null with none.
 * A tag whatever its capitals, words in a caption (any capitals), the photos on a moment of a
 * kind and on a One Shot's tick, as the server's searchConditions.
 */
export function photoSearchFilter({ tag, q, momentKind, oneShot } = {}, { includeHidden = false } = {}) {
  if (!tag && !q && !momentKind && !oneShot) return null;
  const onMoment = momentKind ? (momentPhotoIds(null, includeHidden).get(momentKind) ?? new Set()) : null;
  const onOneShot = oneShot ? (oneShotPhotoIds(null).get(oneShot) ?? new Set()) : null;
  const words = q ? q.toLowerCase() : null;
  return (photo) =>
    (!tag || (photo.tags || []).some((t) => sameTag(t, tag))) &&
    (!words || (photo.caption || '').toLowerCase().includes(words)) &&
    (!onMoment || onMoment.has(photo.id)) &&
    (!onOneShot || onOneShot.has(photo.id));
}

// A tag's spellings on the photos: `[{ tag, count }]`
function tagSpellingCounts(photos) {
  const counts = new Map();
  photos.forEach((photo) => (photo.tags || []).forEach((tag) => counts.set(tag, (counts.get(tag) ?? 0) + 1)));
  return [...counts].map(([tag, count]) => ({ tag, count }));
}

/** A map's tags as the caller sees its photos (`photos`: the ones they may see): `{ tags: [{ tag, count }] }`. */
export const photoTagsView = (photos) => ({ tags: mapTagCounts(tagSpellingCounts(photos)) });

const countBy = (photos, keyOf) => {
  const counts = new Map();
  photos.forEach((photo) => {
    const key = keyOf(photo);
    if (key !== null && key !== undefined) counts.set(key, (counts.get(key) ?? 0) + 1);
  });
  return counts;
};

/**
 * What searching the map's photos for `q` finds (`photos`: the ones the caller may see), as the
 * server's photoSearchView: `{ results: [{ kind, value, label, count }] }`.
 */
export function photoSearchView(map, photos, q, { includeHidden = false, landmarkById }) {
  const db = getDb();
  const ids = new Set(photos.map((p) => p.id));
  const countries = [...countBy(photos, (p) => p.countryCode)].map(([code, count]) => ({ code, name: COUNTRY_BY_CODE[code]?.name ?? code, count }));
  const landmarkCounts = countBy(
    (db.photoLandmarks || []).filter((pl) => pl.confirmed && ids.has(pl.photoId)),
    (pl) => pl.landmarkId,
  );
  const landmarks = [...landmarkCounts].map(([id, count]) => ({ id, name: landmarkById(id)?.name, count })).filter((row) => row.name);
  const trips = [...countBy(photos, (p) => p.tripId)]
    .map(([id, count]) => ({ id, title: db.trips.find((t) => t.id === id)?.title, count }))
    .filter((row) => row.title);
  const years = [...countBy(photos, shotYear)].map(([year, count]) => ({ year, count }));
  const moments = [...momentPhotoIds(map.id, includeHidden)]
    .map(([kind, onIt]) => ({ kind, label: MOMENT_KIND_LABELS[kind], count: photos.filter((p) => onIt.has(p.id)).length }))
    .filter((row) => row.label);
  const oneShots = [...oneShotPhotoIds(map.id)]
    .map(([key, onIt]) => ({ key, name: ONE_SHOT_BY_KEY.get(key)?.name, count: photos.filter((p) => onIt.has(p.id)).length }))
    .filter((row) => row.name);
  const words = cleanSearchText(q).toLowerCase();
  const captions = photos.filter((p) => (p.caption || '').toLowerCase().includes(words)).length;
  return {
    results: photoSearchResults(q, { tags: mapTagCounts(tagSpellingCounts(photos)), countries, landmarks, trips, years, moments, oneShots, captions }),
  };
}

/**
 * The tag given to the map's photos among `photoIds`, as the server's addTagToPhotosInDB:
 * `{ tagged, already, full, missing }` (a photo with the tag in any capitals has it already; one
 * with PHOTO_TAGS_MAX is full; an id not on the map is missing).
 */
export function addTagToPhotos(mapId, tag, photoIds) {
  const result = { tagged: 0, already: 0, full: 0, missing: 0 };
  for (const id of photoIds) {
    const photo = getDb().photos.find((p) => p.id === id && p.mapId === mapId);
    if (!photo) result.missing += 1;
    else if ((photo.tags || []).some((t) => sameTag(t, tag))) result.already += 1;
    else if ((photo.tags || []).length >= PHOTO_TAGS_MAX) result.full += 1;
    else {
      photo.tags = [...(photo.tags || []), tag];
      result.tagged += 1;
    }
  }
  return result;
}

/** `from` renamed `to` on every photo of the map that has it (any capitals); a photo that has both keeps one, where the first was. -> how many photos. */
export function renameTag(mapId, from, to) {
  let photos = 0;
  for (const photo of getDb().photos) {
    if (photo.mapId !== mapId || !(photo.tags || []).some((t) => sameTag(t, from))) continue;
    const renamed = photo.tags.map((t) => (sameTag(t, from) ? to : t));
    photo.tags = renamed.filter((t, i) => renamed.findIndex((other) => sameTag(other, t)) === i);
    photos += 1;
  }
  return photos;
}

/** `tag` taken off every photo of the map that has it (any capitals). -> how many photos. */
export function removeTag(mapId, tag) {
  let photos = 0;
  for (const photo of getDb().photos) {
    if (photo.mapId !== mapId || !(photo.tags || []).some((t) => sameTag(t, tag))) continue;
    photo.tags = photo.tags.filter((t) => !sameTag(t, tag));
    photos += 1;
  }
  return photos;
}
