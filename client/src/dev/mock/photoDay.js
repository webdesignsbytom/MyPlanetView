// The day a photo was taken in mock mode, for its country's first visit (22 Dec 2026, the user's
// wish: a photo uploaded on the map dates the country it puts there, as the photo scan does): the
// server's utils/photoDay.js, copied and compared by a test (tests/unit/dev/mock/photoDay.test.js).
// Days are `YYYY-MM-DD` strings, as the store keeps them.
import { DAY_MS } from '../../utils/functions/time.js';
import { dayStartOf, isDay, parseDay, toDateOnly } from '../../utils/functions/dates.js';

// A photo's date before this is a camera that was never set
const EARLIEST_DAY = Date.UTC(1900, 0, 1);

// A real day as `YYYY-MM-DD` -> its UTC time, else null (2026-02-31 too)
const dayTime = (value) => (isDay(value) ? parseDay(value) : null);

/**
 * The day a photo was taken: `takenOn` (the day as its camera wrote it) when it's a real day
 * within a day of `takenAt`'s UTC day, else that UTC day; none without a `takenAt`, nor before
 * 1900 or after tomorrow. `takenAt` an ISO string or a Date. -> `YYYY-MM-DD` or null
 */
export function photoDay({ takenOn, takenAt }, now = new Date()) {
  const at = takenAt ? new Date(takenAt) : null;
  if (!at || Number.isNaN(at.getTime())) return null;
  const fromTakenAt = dayStartOf(at);
  const given = dayTime(takenOn);
  const day = given !== null && Math.abs(given - fromTakenAt) <= DAY_MS ? given : fromTakenAt;
  if (day < EARLIEST_DAY || day > now.getTime() + DAY_MS) return null;
  return toDateOnly(day);
}
