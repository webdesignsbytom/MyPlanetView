// The bucket list (docs/API.md "Bucket list"; 10 Dec 2026, the user's wish): a map's own list of
// things to do, in its own words, each with a place or none, ticked off by a moment of the kind
// BUCKET_LIST. Pure, so it's unit-tested; the client keeps a copy (utils/bucketList/bucketRules.js).
import { sanitizeText } from './sanitize.js';
import { isUuid } from './travelValidation.js';

export const BUCKET_TITLE_MAX = 120;
export const BUCKET_NOTES_MAX = 1000;
// A sanity limit, counted with the map's row locked (never a plan's)
export const BUCKET_ITEMS_MAX = 500;
// "Half way" and "All done" are earned only on a list this long at least, so two things written
// and ticked off aren't a whole bucket list done (the user, 10 Dec 2026: "1st item done, half way,
// and completed")
export const BUCKET_LIST_MIN = 10;

const isTextOrNull = (value) => value === null || typeof value === 'string';

/**
 * An item from a request body: `title` (1–120 after cleaning), `notes` (up to 1,000, null or ""
 * clears it), `countryCode` (two letters or null; the caller checks it's a real place and places
 * it on the map) and `landmarkId` (a uuid or null). `partial` for a change: only what's given.
 * -> `{ ok: true, value }` or `{ ok: false }`
 */
export function parseBucketItemInput(body = {}, { partial = false } = {}) {
  const value = {};
  if (!partial || body.title !== undefined) {
    const title = typeof body.title === 'string' ? sanitizeText(body.title, { maxLength: BUCKET_TITLE_MAX }) : null;
    if (!title) return { ok: false };
    value.title = title;
  }
  if (body.notes !== undefined) {
    if (!isTextOrNull(body.notes)) return { ok: false };
    value.notes = body.notes === null ? null : sanitizeText(body.notes, { maxLength: BUCKET_NOTES_MAX }) || null;
  }
  if (body.countryCode !== undefined) {
    if (body.countryCode === null || body.countryCode === '') value.countryCode = null;
    else if (typeof body.countryCode === 'string' && /^[A-Z]{2}$/.test(body.countryCode)) value.countryCode = body.countryCode;
    else return { ok: false };
  }
  if (body.landmarkId !== undefined) {
    if (body.landmarkId === null || body.landmarkId === '') value.landmarkId = null;
    else if (isUuid(body.landmarkId)) value.landmarkId = body.landmarkId;
    else return { ok: false };
  }
  return { ok: true, value };
}

/** A new order: every one of `currentIds` exactly once. -> the ids in order, or null */
export function parseBucketOrder(itemIds, currentIds) {
  if (!Array.isArray(itemIds) || itemIds.length !== currentIds.length) return null;
  const known = new Set(currentIds);
  const seen = new Set();
  for (const id of itemIds) {
    if (typeof id !== 'string' || !known.has(id) || seen.has(id)) return null;
    seen.add(id);
  }
  return itemIds;
}

/** How far a list is: `{ items, done }` from `[{ done: boolean }]` (or rows with a `moment`). */
export const bucketProgress = (items) => ({
  items: items.length,
  done: items.filter((item) => (item.done !== undefined ? Boolean(item.done) : Boolean(item.moment))).length,
});

/** What "Half way" needs on a list of `items`: half of it, rounded up, from half the shortest list that counts. */
export const bucketHalfNeed = (items) => Math.max(Math.ceil(BUCKET_LIST_MIN / 2), Math.ceil(items / 2));

/** What "All done" needs on a list of `items`: all of it, and a list of at least BUCKET_LIST_MIN. */
export const bucketAllNeed = (items) => Math.max(BUCKET_LIST_MIN, items);

/**
 * The year a tick counts for (its year's badge, utils/badges.js bucketYearProgress): the year of its
 * day (a month or a year alone too), else the year it was ticked off (UTC). `tick`: `{ happenedOn, createdAt }`.
 */
export const tickYear = (tick) => new Date(tick.happenedOn ?? tick.createdAt).getUTCFullYear();

/**
 * The years with something ticked off, oldest first. Below editor (`includeHidden` false) a hidden
 * tick's year is left out, as its day is (utils/badgeStories.js bucketItems).
 */
export const bucketYears = (ticks, { includeHidden = true } = {}) =>
  [...new Set(ticks.filter((tick) => includeHidden || !tick.hidden).map(tickYear))].sort((a, b) => a - b);
