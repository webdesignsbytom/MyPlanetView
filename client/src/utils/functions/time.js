// Lengths of time in milliseconds, for timers, cut-offs and date maths. A day is always 24 hours:
// the site's days are UTC days (dates.js). The server's copy is server/src/utils/time.js.
export const MINUTE_MS = 60 * 1000;
export const HOUR_MS = 60 * MINUTE_MS;
export const DAY_MS = 24 * HOUR_MS;
