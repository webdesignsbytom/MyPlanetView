// The day a photo was taken in mock mode, for its country's first visit (22 Dec 2026, the user's
// wish: a photo uploaded on the map dates the country it puts there, as the photo scan does): the
// server's utils/photoDay.js, copied and compared by a test (tests/unit/dev/mock/photoDay.test.js).
// Days are `YYYY-MM-DD` strings, as the store keeps them.
const DATE_ONLY = /^(\d{4})-(\d{2})-(\d{2})$/;
const DAY_MS = 24 * 60 * 60 * 1000;
// A photo's date before this is a camera that was never set
const EARLIEST_DAY = Date.UTC(1900, 0, 1);

// A real day as `YYYY-MM-DD` -> its UTC time, else null (2026-02-31 too)
function dayTime(value) {
  const match = typeof value === 'string' ? DATE_ONLY.exec(value) : null;
  if (!match) return null;
  const [, y, m, d] = match.map(Number);
  const date = new Date(Date.UTC(y, m - 1, d));
  if (date.getUTCFullYear() !== y || date.getUTCMonth() !== m - 1 || date.getUTCDate() !== d) return null;
  return date.getTime();
}

/**
 * The day a photo was taken: `takenOn` (the day as its camera wrote it) when it's a real day
 * within a day of `takenAt`'s UTC day, else that UTC day; none without a `takenAt`, nor before
 * 1900 or after tomorrow. `takenAt` an ISO string or a Date. -> `YYYY-MM-DD` or null
 */
export function photoDay({ takenOn, takenAt }, now = new Date()) {
  const at = takenAt ? new Date(takenAt) : null;
  if (!at || Number.isNaN(at.getTime())) return null;
  const fromTakenAt = Date.UTC(at.getUTCFullYear(), at.getUTCMonth(), at.getUTCDate());
  const given = dayTime(takenOn);
  const day = given !== null && Math.abs(given - fromTakenAt) <= DAY_MS ? given : fromTakenAt;
  if (day < EARLIEST_DAY || day > now.getTime() + DAY_MS) return null;
  return new Date(day).toISOString().slice(0, 10);
}
