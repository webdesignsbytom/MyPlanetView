// The countdown to the next trip (22 Nov 2026, the user's wish, from "what else can we do to
// compete"): "12 days until Japan in spring", and whether the trip's month suits the place,
// from its country guide. Pure.
import { MONTH_NAMES, bestMonthsText } from '@/utils/countries/countryContent';
import { DAY_MS } from '@/utils/functions/time';
import { pluralCount } from '@/utils/functions/plural';

// Shown from a year ahead
export const COUNTDOWN_DAYS = 365;

const dayNumber = (ymd) => {
  const [y, m, d] = String(ymd).slice(0, 10).split('-').map(Number);
  return Math.floor(Date.UTC(y, m - 1, d) / DAY_MS);
};

/** Whole days from `today` to `startDate` (both "YYYY-MM-DD"). */
export const daysUntil = (startDate, today) => dayNumber(startDate) - dayNumber(today);

// Closed, it stays away a week while the trip is further off than that, and only for the day in
// its last week (19 Dec 2026, the user's wish: "dont show it to me every time i login if its 55
// days away. show it once a week. then in the last 7 days show it every day")
export const CLOSED_FOR_DAYS = 7;
export const EVERY_DAY_WITHIN = 7;

/** What's kept when it's closed: the trip and the day, "trip-jp:2027-03-01". */
export const closedMark = (tripId, today) => `${tripId}:${today}`;

/**
 * Whether the countdown to `tripId`, `days` away, stays closed `today` by `mark` (closedMark's,
 * or null): a mark for another trip, or one that can't be read, closes nothing. In the trip's
 * last week, closed only on the day it was closed; before then, for CLOSED_FOR_DAYS from it.
 */
export function countdownClosed(mark, tripId, today, days) {
  const text = typeof mark === 'string' ? mark : '';
  const prefix = `${tripId}:`;
  if (!text.startsWith(prefix)) return false;
  const day = text.slice(prefix.length);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(day)) return false;
  const since = dayNumber(today) - dayNumber(day);
  // A day ahead of today (the clock moved back) counts as today
  if (since < 0) return true;
  if (days <= EVERY_DAY_WITHIN) return since === 0;
  return since < CLOSED_FOR_DAYS;
}

/**
 * Every word of a trip's title starting with a capital, the rest as typed: "trip test" →
 * "Trip Test", "Japan in spring" → "Japan In Spring" (25 Nov 2026, the user's wish), "USA
 * road trip" → "USA Road Trip". A word is what follows a space or a hyphen.
 */
export const titleWords = (title) => String(title ?? '').replace(/(^|[\s-])(\p{Ll})/gu, (_, before, letter) => before + letter.toUpperCase());

/** "12 days until Japan In Spring", "1 day until …", "Japan In Spring starts today". */
export function countdownWords(title, days) {
  const name = titleWords(title);
  if (days <= 0) return `${name} starts today`;
  return `${pluralCount(days, 'day')} until ${name}`;
}

/**
 * The trip's month against its country's guide (`{ name, months }`, January to December
 * 'best' | 'good' | 'avoid'): "April is the best time for Japan.", "… a good time …; the best
 * is …", "April isn't the best time for Japan: the best is …". '' without a guide.
 */
export function whenWords(guide, startDate) {
  if (!guide?.months?.length || !startDate) return '';
  const month = Number(String(startDate).slice(5, 7)) - 1;
  const name = MONTH_NAMES[month];
  const best = bestMonthsText(guide.months);
  const rating = guide.months[month];
  if (rating === 'best') return `${name} is the best time for ${guide.name}.`;
  if (rating === 'good') return best ? `${name} is a good time for ${guide.name}; the best is ${best}.` : `${name} is a good time for ${guide.name}.`;
  return best ? `${name} isn’t the best time for ${guide.name}: the best is ${best}.` : '';
}
