// Searching a map's photos (docs/API.md "Photo tags and search"; 15 Dec 2026, the user's wish:
// "a search by tag button" in the photo album, and the rest of docs/history/HISTORY.md job 11). Pure, so
// it's unit-tested; the tags themselves are utils/photoTags.js. The client keeps a copy of the
// rules it needs (client/src/utils/photos/photoSearch.js; a test compares them).
import { cleanPhotoTag } from './photoTags.js';
import { isUuid } from './travelValidation.js';
import { MOMENT_KINDS } from './constants/momentKinds.js';
import { isOneShotKey } from './constants/oneShots.js';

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

/**
 * The search filters a photo list takes (alongside its country, trip, landmark and days):
 * `tag` (any capitals), `q` (words in a caption), `momentKind` (the photos on a moment of that
 * kind) and `oneShot` (the photos on that One Shot's tick).
 * -> `{ ok: true, value: { tag, q, momentKind, oneShot } }` (each undefined when not given), or
 *    `{ ok: false }` for one that can't be.
 */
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

/**
 * A map's tags from the photos' spellings `[{ tag, count }]`: one per tag whatever its capitals,
 * written as most of its photos have it (on a tie the first A to Z, lower case first), with every
 * photo counted (a photo never has the same tag twice), most photos first, then A to Z.
 */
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

/**
 * A tag for many photos at once: `{ tag, photoIds }`, the tag cleaned, 1 to TAG_PHOTOS_MAX
 * photo ids (repeats dropped). -> `{ ok: true, value }` or `{ ok: false }`.
 */
export function parseTagPhotos(body = {}) {
  const tag = cleanPhotoTag(body?.tag);
  const ids = body?.photoIds;
  if (!tag || !Array.isArray(ids) || !ids.length || ids.length > TAG_PHOTOS_MAX || !ids.every(isUuid)) return { ok: false };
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

/**
 * What a search finds on a map, from what the caller can see (each with how many photos):
 * `facts` `{ tags: [{ tag, count }], countries: [{ code, name, count }], landmarks: [{ id,
 * name, count }], trips: [{ id, title, count }], years: [{ year, count }], moments: [{ kind,
 * label, count }], oneShots: [{ key, name, count }], captions: count }`.
 * -> `[{ kind, value, label, count }]`, by PHOTO_SEARCH_KINDS, each kind's most photos first;
 * `value` is what the photo list filters by (a tag, a country code, a landmark or trip id, a
 * year, a moment kind, a One Shot key, the caption's words).
 */
export function photoSearchResults(q, facts) {
  const text = cleanSearchText(q);
  if (!text) return [];
  const results = [
    ...found(text, (facts.tags ?? []).map(({ tag, count }) => ({ kind: 'tag', value: tag, label: tag, count }))),
    ...found(text, (facts.countries ?? []).map(({ code, name, count }) => ({ kind: 'country', value: code, label: name, count }))),
    ...found(text, (facts.landmarks ?? []).map(({ id, name, count }) => ({ kind: 'landmark', value: id, label: name, count }))),
    ...found(text, (facts.trips ?? []).map(({ id, title, count }) => ({ kind: 'trip', value: id, label: title, count }))),
    // A year by its digits ("20" finds 2019 and 2020), newest first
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
