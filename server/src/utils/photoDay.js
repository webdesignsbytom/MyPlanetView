// The day a photo was taken, for its country's first visit (22 Dec 2026, the user's wish: a photo
// uploaded on the map dates the country it puts there, as the photo scan does; docs/API.md
// "Photos"). Pure, so tested on its own (tests/photoDay.test.js).
import { parseDateOnly } from './travelValidation.js';

const DAY_MS = 24 * 60 * 60 * 1000;
// A photo's date before this is a camera that was never set (the visits' dates start here)
const EARLIEST_DAY = Date.UTC(1900, 0, 1);

const utcDay = (date) => Date.UTC(date.getUTCFullYear(), date.getUTCMonth(), date.getUTCDate());

/**
 * The day a photo was taken: `takenOn`, the day as its camera wrote it (`YYYY-MM-DD`, sent by
 * the browser, as EXIF has no time zone and `takenAt` can be a day out in UTC), when it's a real
 * day within a day of `takenAt`'s; else `takenAt`'s own UTC day. None without a `takenAt` (the
 * day it was uploaded is no visit), nor for a day before 1900 or after tomorrow (a camera never
 * set). A `takenOn` that isn't a day is only ignored: it's a hint. -> a Date (UTC midnight) or null
 */
export function photoDay({ takenOn, takenAt }, now = new Date()) {
  if (!(takenAt instanceof Date) || Number.isNaN(takenAt.getTime())) return null;
  const fromTakenAt = utcDay(takenAt);
  const given = typeof takenOn === 'string' ? parseDateOnly(takenOn) : { ok: false };
  const day = given.ok && given.value && Math.abs(given.value.getTime() - fromTakenAt) <= DAY_MS ? given.value.getTime() : fromTakenAt;
  if (day < EARLIEST_DAY || day > now.getTime() + DAY_MS) return null;
  return new Date(day);
}
