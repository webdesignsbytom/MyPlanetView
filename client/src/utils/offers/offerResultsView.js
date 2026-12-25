// The admin's offer results page (docs/API.md, "Travel offers"; docs/business/ADS-AND-AFFILIATES.md):
// the spans of days to choose from, the words for views, clicks and the share of views clicked,
// and the spreadsheet of every offer. Pure, but for the date a span ends on (today, UTC).
import { csvCell } from '@/utils/admin/creatorPayouts';
import { OFFER_PLACEMENTS } from './offerRules';
import { placementLabel, shortDay } from './offerAdmin';
import { addDays, formatDay, toDateOnly } from '@/utils/functions/dates';
import { usesUsDates } from '@/utils/functions/usDates';
import { pluralCount } from '@/utils/functions/plural';

/** The spans the page offers, each ending today (UTC). */
export const RESULT_PERIODS = Object.freeze([
  { id: '7', label: '7 days', days: 7 },
  { id: '30', label: '30 days', days: 30 },
  { id: '90', label: '90 days', days: 90 },
  { id: '365', label: '12 months', days: 365 },
]);
export const DEFAULT_PERIOD = '30';

/** `{ from, to }` ("YYYY-MM-DD", UTC, both counted) for the last `days` days, today the last. */
export function periodRange(days, now = new Date()) {
  const to = toDateOnly(now);
  return { from: addDays(to, 1 - days), to };
}

export const count = (n) => (Number(n) || 0).toLocaleString('en-GB');
export const viewsWord = (n) => pluralCount(n, 'view');

/** The share of views that were clicked, "2.4%", or "–" with no views to share. */
export function clickRate(clicks, views) {
  if (!views) return '–';
  const rate = (100 * (clicks || 0)) / views;
  return `${rate >= 10 || rate === 0 ? Math.round(rate) : rate.toFixed(1).replace(/\.0$/, '')}%`;
}

/**
 * The span in words: "20 Nov to 19 Dec 2026" (within a year the start leaves its year off), for
 * Americans "11/20/2026 to 12/19/2026".
 */
export function spanWords(from, to, { us = usesUsDates() } = {}) {
  const start = from.slice(0, 4) === to.slice(0, 4) && !us ? shortDay(from) : formatDay(from, { us });
  return `${start} to ${formatDay(to, { us })}`;
}

/** Where an offer shows, in words: "Galleries, Travel Desk". */
export const placementsWords = (placements = []) => placements.map(placementLabel).join(', ');

/** The offers with anything to show (a view or a click in the span), as the server sorts them. */
export const offersWithResults = (offers = []) => offers.filter((offer) => offer.views || offer.clicks);

const CSV_HEADER = [
  'Key',
  'Partner',
  'Title',
  'Country',
  'Views',
  'Clicks',
  'Click rate',
  ...OFFER_PLACEMENTS.flatMap((p) => [`${placementLabel(p)} views`, `${placementLabel(p)} clicks`]),
];

/** Every offer's results as a spreadsheet: one row each, the busiest first, then every placement's numbers. */
export function resultsCsv(results) {
  const rows = (results?.offers || []).map((offer) => [
    offer.key,
    offer.partner,
    offer.title,
    offer.countryCode || 'Anywhere',
    offer.views,
    offer.clicks,
    clickRate(offer.clicks, offer.views),
    ...OFFER_PLACEMENTS.flatMap((p) => [offer.byPlacement?.[p]?.views ?? 0, offer.byPlacement?.[p]?.clicks ?? 0]),
  ]);
  return `${[CSV_HEADER, ...rows].map((row) => row.map(csvCell).join(',')).join('\r\n')}\r\n`;
}

/** Every day of the span with its views and clicks, as a spreadsheet. */
export function daysCsv(results) {
  const rows = (results?.byDay || []).map((d) => [d.day, d.views, d.clicks, clickRate(d.clicks, d.views)]);
  return `${[['Day', 'Views', 'Clicks', 'Click rate'], ...rows].map((row) => row.map(csvCell).join(',')).join('\r\n')}\r\n`;
}

export const resultsCsvName = (results) => `offer-results-${results.from}-to-${results.to}.csv`;
export const daysCsvName = (results) => `offer-days-${results.from}-to-${results.to}.csv`;
