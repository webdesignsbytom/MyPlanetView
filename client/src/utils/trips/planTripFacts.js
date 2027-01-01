// The words under the trip planner's cover (23 Dec 2026, the user's design "Route, cover and
// steps"): "4 – 18 May 2027 · 15 days", filled in as the trip is typed (no count of stops: the user's wish).
import { daysSpanned, formatDay, formatDayRange } from '../functions/dates.js';
import { plural } from '../functions/plural.js';
import { usesUsDates } from '../functions/usDates.js';

/** The planner's three steps, in order. */
export const PLAN_STEPS = ['Where', 'When', 'Name it'];

/** The days from the first to the last, both counted; 0 without both or when the last is before the first. */
export const tripDays = (from, to) => (from && to && to >= from ? daysSpanned(from, to) : 0);

/**
 * "4 – 18 May 2027", "28 May – 3 Jun 2027", "30 Dec 2027 – 2 Jan 2028", or '' without both days;
 * for Americans the days as numbers, "05/04/2027 – 05/18/2027".
 */
export function dateRange(from, to, { us = usesUsDates() } = {}) {
  if (!tripDays(from, to)) return '';
  if (us) return formatDayRange(from, to, { us });
  const sameYear = from.slice(0, 4) === to.slice(0, 4);
  const sameMonth = sameYear && from.slice(5, 7) === to.slice(5, 7);
  const end = formatDay(to, { us });
  if (from === to) return end;
  if (sameMonth) return `${Number(from.slice(8, 10))} – ${end}`;
  return `${formatDay(from, { year: !sameYear, us })} – ${end}`;
}

/** The cover's line: the dates and their days, each only once there is something to say. */
export function tripFacts(from, to) {
  const days = tripDays(from, to);
  return [dateRange(from, to), days ? plural(days, 'day') : ''].filter(Boolean).join(' · ');
}

/** A stop's days from its two dates (0 unless it has both), for its ticket's stub. */
export const stopDays = (stop) => tripDays(stop.arriveOn, stop.leaveOn);
