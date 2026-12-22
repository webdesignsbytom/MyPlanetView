// The words under the trip planner's cover (23 Dec 2026, the user's design "Route, cover and
// steps"): "4 – 18 May 2027 · 15 days · 2 stops", filled in as the trip is typed.
/** The planner's three steps, in order. */
export const PLAN_STEPS = ['Where', 'When', 'Name it'];

const DAY_MS = 86400000;
const plural = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`;
const onDate = (iso, parts) => new Date(`${iso}T00:00:00Z`).toLocaleDateString('en-GB', { ...parts, timeZone: 'UTC' });

/** The days from the first to the last, both counted; 0 without both or when the last is before the first. */
export const tripDays = (from, to) => (from && to && to >= from ? Math.round((Date.parse(to) - Date.parse(from)) / DAY_MS) + 1 : 0);

/** "4 – 18 May 2027", "28 May – 3 Jun 2027", "30 Dec 2027 – 2 Jan 2028", or '' without both days. */
export function dateRange(from, to) {
  if (!tripDays(from, to)) return '';
  const sameYear = from.slice(0, 4) === to.slice(0, 4);
  const sameMonth = sameYear && from.slice(5, 7) === to.slice(5, 7);
  const end = onDate(to, { day: 'numeric', month: 'short', year: 'numeric' });
  if (from === to) return end;
  if (sameMonth) return `${onDate(from, { day: 'numeric' })} – ${end}`;
  return `${onDate(from, sameYear ? { day: 'numeric', month: 'short' } : { day: 'numeric', month: 'short', year: 'numeric' })} – ${end}`;
}

/** The cover's line: the dates, their days and the stops, each only once there is something to say. */
export function tripFacts(from, to, stopCount) {
  const days = tripDays(from, to);
  return [dateRange(from, to), days ? plural(days, 'day') : '', stopCount ? plural(stopCount, 'stop') : ''].filter(Boolean).join(' · ');
}

/** A stop's days from its two dates (0 unless it has both), for its ticket's stub. */
export const stopDays = (stop) => tripDays(stop.arriveOn, stop.leaveOn);
