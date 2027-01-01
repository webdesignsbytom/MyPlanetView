// Dates. The API's days are date-only values ('2026-11-14'), always that calendar day in UTC: the
// maths on them is here, and the words emails and pages read dates in, '14 Nov 2026' and '09:30',
// or with `us` (Americans) month first, '11/14/2026', and the 12-hour clock, '9:30 AM'. The server
// doesn't know who's American (the browser decides, by its time zone, client/src/utils/functions/
// usDates.js), so `us` is off unless a caller says. The client's copy is
// client/src/utils/functions/dates.js.
import { DAY_MS } from './time.js';

/** 'YYYY-MM-DD', its parts captured */
export const DATE_ONLY = /^(\d{4})-(\d{2})-(\d{2})$/;

/** '2026-11-14' -> the time its day starts (UTC midnight) in ms; NaN for what isn't a day */
export const parseDay = (day) => Date.parse(`${day}T00:00:00Z`);

/** A Date, a time (ms) or an ISO string -> the UTC day it falls on, '2026-11-14'; null for none */
export const toDateOnly = (value) => (value === null || value === undefined || value === '' ? null : new Date(value).toISOString().slice(0, 10));

/** Is it a real calendar day written 'YYYY-MM-DD'? ('2026-02-30' isn't.) */
export function isDay(value) {
  if (typeof value !== 'string' || !DATE_ONLY.test(value)) return false;
  const time = parseDay(value);
  return Number.isFinite(time) && toDateOnly(time) === value;
}

/** The time (ms) a Date's, a time's or an ISO string's UTC day starts */
export function dayStartOf(value) {
  const date = new Date(value);
  return Date.UTC(date.getUTCFullYear(), date.getUTCMonth(), date.getUTCDate());
}

/** Whole days from one day to another: ('2026-11-14', '2026-11-16') -> 2 */
export const daysBetween = (from, to) => Math.round((parseDay(to) - parseDay(from)) / DAY_MS);

/** The days a span covers, both ends counted: ('2026-11-14', '2026-11-16') -> 3 */
export const daysSpanned = (from, to) => daysBetween(from, to) + 1;

/** The day some days later (earlier, below 0): ('2026-11-14', 2) -> '2026-11-16' */
export const addDays = (day, days) => toDateOnly(parseDay(day) + days * DAY_MS);

const pad2 = (n) => String(n).padStart(2, '0');

// A value as a Date: a day is its UTC midnight; null for none, or for what isn't a date
function toDate(value) {
  if (!value) return null;
  const date = new Date(typeof value === 'string' && DATE_ONLY.test(value) ? `${value}T00:00:00Z` : value);
  return Number.isNaN(date.getTime()) ? null : date;
}

/**
 * A day as people read it: '14 Nov 2026', with `us` '11/14/2026'; '' for none. Options:
 * `month: 'long'` '14 November 2026'; `weekday: 'short'` 'Sat, 14 Nov 2026' ('Sat 11/14/2026'),
 * 'long' 'Saturday, ...'; `year: false` '14 Nov' (with `us` 'Nov 14': with no year the month
 * keeps its word); `shortYear` '14 Nov 26' ('11/14/26'); `utc: false` the server's own zone.
 */
export function formatDay(value, { month = 'short', weekday, year = true, shortYear = false, utc = true, us = false } = {}) {
  const date = toDate(value);
  if (!date) return '';
  const timeZone = utc ? 'UTC' : undefined;
  if (us && year) {
    const [y, m, d] = utc ? [date.getUTCFullYear(), date.getUTCMonth() + 1, date.getUTCDate()] : [date.getFullYear(), date.getMonth() + 1, date.getDate()];
    const numbers = `${pad2(m)}/${pad2(d)}/${shortYear ? pad2(y % 100) : y}`;
    return weekday ? `${date.toLocaleDateString('en-US', { weekday, timeZone })} ${numbers}` : numbers;
  }
  const parts = { ...(weekday ? { weekday } : {}), day: 'numeric', month, ...(year ? { year: shortYear ? '2-digit' : 'numeric' } : {}), timeZone };
  return date.toLocaleDateString(us ? 'en-US' : 'en-GB', parts);
}

/** A time of day: '09:30', with `us` '9:30 AM'; '' for none. `utc: false` the server's own clock. */
export function formatTime(value, { utc = true, us = false } = {}) {
  const date = toDate(value);
  if (!date) return '';
  const time = date.toLocaleTimeString(us ? 'en-US' : 'en-GB', { hour: us ? 'numeric' : '2-digit', minute: '2-digit', hour12: us, timeZone: utc ? 'UTC' : undefined });
  // Some ICU builds put a narrow no-break space before AM and PM: a plain one everywhere
  return time.replace(/[\u202f\u00a0]/g, ' ');
}

/** A day and its time: '14 Nov 2026, 09:30', with `us` '11/14/2026, 9:30 AM'; formatDay's options. */
export function formatDayTime(value, options = {}) {
  const day = formatDay(value, options);
  return day && `${day}, ${formatTime(value, options)}`;
}
