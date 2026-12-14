// The first visit a bucket list tick gives the place it marks. A place marked visited or lived in
// by hand (its ticket, the country list, a landmark's, a capital's or a state's tick) is never
// dated by itself (14 Dec 2026, the user's wish: "Dont auto add date when visted after saying you
// have been to a country. Or lived in"; from 24 Nov 2026 it was dated today, `firstVisitFor`):
// its ticket's "First went" stays empty until it's filled in.
import { todayDay } from './celebrations';

/**
 * The first visit a bucket list tick gives the place it marks (10 Dec 2026): the tick's own day
 * (a day still to come is today), null for a tick dated only to a month or a year, and undefined
 * for an undated tick: both leave the place undated. `moment` is the tick as saved.
 */
export function firstVisitOfTick(moment, today = todayDay()) {
  if (!moment?.happenedOn) return undefined;
  if (moment.datePrecision !== 'DAY') return null;
  return moment.happenedOn <= today ? moment.happenedOn : today;
}
