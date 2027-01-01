// The bucket list's rules (docs/API.md "Bucket list"; 10 Dec 2026, the user's wish): the
// server's (server/src/utils/bucketList.js), copied and compared by a test, for the forms'
// limits and how far a list is from its next badge.

export const BUCKET_TITLE_MAX = 120;
export const BUCKET_NOTES_MAX = 1000;
// A sanity limit, counted with the map's row locked (never a plan's)
export const BUCKET_ITEMS_MAX = 500;
// "Half way" and "All done" are earned only on a list this long at least
export const BUCKET_LIST_MIN = 10;
// A tick is a moment, so it takes up to a moment's photos
export const BUCKET_PHOTOS_MAX = 20;

/** How far a list is: `{ items, done }` from `[{ done: boolean }]` (or rows with a `moment`). */
export const bucketProgress = (items) => ({
  items: items.length,
  done: items.filter((item) => (item.done !== undefined ? Boolean(item.done) : Boolean(item.moment))).length,
});

/**
 * The year a tick counts for (its year's badge, `bucket-year-<year>`): the year of its day (a month
 * or a year alone too), else the year it was ticked off (UTC). `tick`: `{ happenedOn, createdAt }`.
 */
export const tickYear = (tick) => new Date(tick.happenedOn ?? tick.createdAt).getUTCFullYear();

