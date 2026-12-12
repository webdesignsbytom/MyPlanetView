// A trip's days, as the server checks them (controllers/trips.js; 9 Dec 2026, the user's wish:
// either day, both or neither, so a planned trip may know only when it leaves, or only when
// it's back; editing changes or clears either): real "YYYY-MM-DD" days, the end on or after the
// start when both are there. null or "" is no day. -> the server's message for a problem, or null
const DAY = /^\d{4}-\d{2}-\d{2}$/;
const realDay = (text) => typeof text === 'string' && DAY.test(text) && new Date(`${text}T00:00:00Z`).toISOString().slice(0, 10) === text;
const isRealDay = (text) => {
  try {
    return realDay(text);
  } catch {
    // "2026-13-45" makes an invalid date, which can't be written out
    return false;
  }
};

const INVALID_DATE = 'Dates must be real dates written as YYYY-MM-DD.';
const OUT_OF_ORDER = 'The end date can’t be before the start date.';
const missing = (value) => value === null || value === '';

/** A day as stored: "YYYY-MM-DD", or null for none (`undefined` stays, meaning "keep it"). */
export const tripDay = (value) => (missing(value) ? null : value);

const badDay = (value) => value !== undefined && !missing(value) && !isRealDay(value);

/** A new trip's days: either, both or neither. */
export function newTripDatesProblem(startDate, endDate) {
  if (badDay(startDate) || badDay(endDate)) return INVALID_DATE;
  const start = tripDay(startDate ?? null);
  const end = tripDay(endDate ?? null);
  return start && end && end < start ? OUT_OF_ORDER : null;
}

/** An edit's days (`undefined` keeps the trip's own, null or "" clears it), against the trip's. */
export function editedTripDatesProblem(trip, startDate, endDate) {
  if (badDay(startDate) || badDay(endDate)) return INVALID_DATE;
  const start = startDate === undefined ? trip.startDate : tripDay(startDate);
  const end = endDate === undefined ? trip.endDate : tripDay(endDate);
  return start && end && end < start ? OUT_OF_ORDER : null;
}
