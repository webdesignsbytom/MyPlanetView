// The first visit a status change brings (24 Nov 2026, the user's wish: "if I check a new country
// as visited, the date I do that on should be put in the date visited"): a place newly marked
// visited or lived in, by hand from its ticket or the country list, starts with today's date,
// which its ticket's "First went" shows and can change. A place with a date keeps it, and
// "Where have you been?" (past travels, many at once) never dates them.
import { countsAsVisited } from './visitStatus';
import { todayDay } from './celebrations';

/**
 * The `firstVisitedOn` to send with a status change: the visit's own, else today for a place
 * going into visited or lived in from neither (`visit` its row before, or none), else undefined.
 */
export const firstVisitFor = (visit, nextStatus, today = todayDay()) =>
  visit?.firstVisitedOn || (countsAsVisited(nextStatus) && !countsAsVisited(visit?.status) ? today : undefined);

/**
 * The first visit a bucket list tick gives the place it marks (10 Dec 2026): the tick's own day
 * (a day still to come is today), null for a tick dated only to a month or a year (its place
 * left undated rather than dated today, which would be wrong), and undefined for an undated tick,
 * which leaves it to `firstVisitFor` (today, as by hand). `moment` is the tick as saved.
 */
export function firstVisitOfTick(moment, today = todayDay()) {
  if (!moment?.happenedOn) return undefined;
  if (moment.datePrecision !== 'DAY') return null;
  return moment.happenedOn <= today ? moment.happenedOn : today;
}
