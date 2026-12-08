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
