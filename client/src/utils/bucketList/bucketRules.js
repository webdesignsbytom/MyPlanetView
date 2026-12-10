// The bucket list's rules (docs/API.md "Bucket list"; 10 Dec 2026, the user's wish): the
// server's (server/src/utils/bucketList.js), copied and compared by a test, for the forms'
// limits, the mock and how far a list is from its next badge.
import { serverText } from '@/utils/regex/regex';

export const BUCKET_TITLE_MAX = 120;
export const BUCKET_NOTES_MAX = 1000;
// A sanity limit, counted with the map's row locked (never a plan's)
export const BUCKET_ITEMS_MAX = 500;
// "Half way" and "All done" are earned only on a list this long at least
export const BUCKET_LIST_MIN = 10;
// A tick is a moment, so it takes up to a moment's photos
export const BUCKET_PHOTOS_MAX = 20;

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
const isTextOrNull = (value) => value === null || typeof value === 'string';
// As the server's sanitizeText: tags and control characters gone, trimmed, cut; null when empty
const cleaned = (value, maxLength) => serverText(value).slice(0, maxLength) || null;

/**
 * An item from a request body, as the server reads it: `title` (1–120 after cleaning), `notes`
 * (up to 1,000, null or "" clears it), `countryCode` (two letters or null) and `landmarkId` (a
 * uuid or null). `partial` for a change: only what's given. `isId` tells a landmark id: a uuid, as
 * the server's; the mock's landmarks have words for ids. -> `{ ok: true, value }` or `{ ok: false }`
 */
export function parseBucketItemInput(body = {}, { partial = false, isId = (id) => UUID.test(id) } = {}) {
  const value = {};
  if (!partial || body.title !== undefined) {
    const title = typeof body.title === 'string' ? cleaned(body.title, BUCKET_TITLE_MAX) : null;
    if (!title) return { ok: false };
    value.title = title;
  }
  if (body.notes !== undefined) {
    if (!isTextOrNull(body.notes)) return { ok: false };
    value.notes = body.notes === null ? null : cleaned(body.notes, BUCKET_NOTES_MAX);
  }
  if (body.countryCode !== undefined) {
    if (body.countryCode === null || body.countryCode === '') value.countryCode = null;
    else if (typeof body.countryCode === 'string' && /^[A-Z]{2}$/.test(body.countryCode)) value.countryCode = body.countryCode;
    else return { ok: false };
  }
  if (body.landmarkId !== undefined) {
    if (body.landmarkId === null || body.landmarkId === '') value.landmarkId = null;
    else if (typeof body.landmarkId === 'string' && isId(body.landmarkId)) value.landmarkId = body.landmarkId;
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
 * The year a tick counts for (its year's badge, `bucket-year-<year>`): the year of its day (a month
 * or a year alone too), else the year it was ticked off (UTC). `tick`: `{ happenedOn, createdAt }`.
 */
export const tickYear = (tick) => new Date(tick.happenedOn ?? tick.createdAt).getUTCFullYear();

/**
 * The years with something ticked off, oldest first. Below editor (`includeHidden` false) a hidden
 * tick's year is left out, as its day is.
 */
export const bucketYears = (ticks, { includeHidden = true } = {}) =>
  [...new Set(ticks.filter((tick) => includeHidden || !tick.hidden).map(tickYear))].sort((a, b) => a - b);

// The badges for things ticked off (server/src/utils/badges.js `bucket-N`)
export const BUCKET_COUNT_BADGES = Object.freeze([1, 5, 10, 25, 50, 100]);

/**
 * The next reward a list is working towards (`{ items, done }`): `{ key, need, left }` for the
 * nearest of "Half way", "All done" and the counts not reached yet, or null once there's none
 * (every count past and the whole list done). Only "All done" is offered on a list shorter
 * than BUCKET_LIST_MIN when it's the next.
 */
export function nextBucketReward({ items, done }) {
  const goals = [
    ...BUCKET_COUNT_BADGES.map((need) => ({ key: `bucket-${need}`, need })),
    { key: 'bucket-half', need: bucketHalfNeed(items) },
    { key: 'bucket-all', need: bucketAllNeed(items) },
  ].filter((goal) => goal.need > done);
  if (!goals.length) return null;
  // On a tie the named rewards come first: "Half way", then "All done", then a count
  const rank = (key) => (key === 'bucket-half' ? 0 : key === 'bucket-all' ? 1 : 2);
  goals.sort((a, b) => a.need - b.need || rank(a.key) - rank(b.key));
  const next = goals[0];
  return { ...next, left: next.need - done };
}
