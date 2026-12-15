// A trip's days in words (9 Dec 2026, the user's wish: a trip may have either day, both or
// neither, so one alone says which it is): "1 Jun 2026 – 14 Jun 2026", "From 1 Jun 2026",
// "Until 14 Jun 2026", or '' with none.
import { formatDay, formatDayRange } from '@/utils/functions/dates';

export function tripDatesText(startDate, endDate) {
  if (startDate && endDate) return formatDayRange(startDate, endDate);
  if (startDate) return `From ${formatDay(startDate)}`;
  if (endDate) return `Until ${formatDay(endDate)}`;
  return '';
}

/** A trip's own: `tripDatesText(trip.startDate, trip.endDate)`. */
export const tripDatesOf = (trip) => tripDatesText(trip?.startDate, trip?.endDate);

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
// A day ('2012-02-04', or a full timestamp) as its month and year
const monthOf = (day) => {
  const match = /^(\d{4})-(\d{2})/.exec(String(day ?? ''));
  return match ? { month: MONTHS[Number(match[2]) - 1], year: match[1] } : null;
};

/**
 * A trip's months, short enough for one line beside its photo (15 Dec 2026, the trips beside a
 * country's own map): "Feb 2012", "Mar – Apr 2015", "Dec 2019 – Jan 2020", "From Feb 2012",
 * "Until Feb 2012", or '' with none.
 */
export function tripMonthsOf(trip) {
  const start = monthOf(trip?.startDate);
  const end = monthOf(trip?.endDate);
  if (start && end) {
    if (start.year !== end.year) return `${start.month} ${start.year} – ${end.month} ${end.year}`;
    return start.month === end.month ? `${end.month} ${end.year}` : `${start.month} – ${end.month} ${end.year}`;
  }
  if (start) return `From ${start.month} ${start.year}`;
  if (end) return `Until ${end.month} ${end.year}`;
  return '';
}
