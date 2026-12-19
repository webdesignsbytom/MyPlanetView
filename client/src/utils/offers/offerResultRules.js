// How often travel offer cards are seen, and what they did: the server's rules
// (server/src/utils/offerResults.js), copied for mock mode and the admin's results page, and
// compared with the server's by tests/unit/utils/offers/offerResultRules.test.js: change both
// together. Pure.
import { OFFER_PLACEMENTS } from './offerRules';

// The server's isUuid (utils/travelValidation.js)
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
const isUuid = (value) => typeof value === 'string' && UUID.test(value);

/** A report of views: at most this many cards, each seen at most this many times. */
export const OFFER_SEEN_MAX_ITEMS = 50;
export const OFFER_SEEN_MAX_COUNT = 20;

/** The admin's results: 30 days unless asked, and never more than this many days at once. */
export const RESULTS_DEFAULT_DAYS = 30;
export const RESULTS_MAX_DAYS = 400;

const DAY_MS = 24 * 60 * 60 * 1000;
const DAY = /^\d{4}-\d{2}-\d{2}$/;

/**
 * POST /api/offers/seen's body, `{ seen: [{ offerId, placement, count? }] }`, as rows to
 * count: `{ ok: true, rows: [{ offerId, placement, count }] }` with one row per offer and
 * placement (repeats added together, each capped at OFFER_SEEN_MAX_COUNT), or
 * `{ ok: false }` for anything else: not a list, empty, too long, or an item that isn't
 * a real id, placement and whole count from 1.
 */
export function parseSeenOffers(body) {
  const list = body?.seen;
  if (!Array.isArray(list) || !list.length || list.length > OFFER_SEEN_MAX_ITEMS) return { ok: false };
  const counts = new Map();
  for (const item of list) {
    const count = item?.count === undefined ? 1 : item.count;
    if (!isUuid(item?.offerId) || !OFFER_PLACEMENTS.includes(item?.placement)) return { ok: false };
    if (!Number.isInteger(count) || count < 1) return { ok: false };
    const key = `${item.offerId}|${item.placement}`;
    counts.set(key, Math.min(OFFER_SEEN_MAX_COUNT, (counts.get(key) ?? 0) + count));
  }
  return {
    ok: true,
    rows: [...counts].map(([key, count]) => {
      const [offerId, placement] = key.split('|');
      return { offerId, placement, count };
    }),
  };
}

// Search engines, link previews, page checkers and headless browsers render pages too: their
// "views" are no one's
const ROBOT_AGENT = /bot|crawl|spider|slurp|headless|lighthouse|facebookexternalhit|embedly|pingdom|uptime/i;

/** Whether a User-Agent is a robot's (or missing, as no browser sends none): its views aren't counted. */
export const isRobotAgent = (userAgent) => !userAgent || ROBOT_AGENT.test(userAgent);

const dayOf = (date) => date.toISOString().slice(0, 10);
const isRealDay = (text) => {
  if (!DAY.test(text)) return false;
  const date = new Date(`${text}T00:00:00Z`);
  return !Number.isNaN(date.getTime()) && dayOf(date) === text;
};

/**
 * The admin's span of days from `?from=&to=` ("YYYY-MM-DD", both counted, UTC):
 * `{ ok: true, from, to }`, by default the last RESULTS_DEFAULT_DAYS days with today; a
 * missing `from` is that many days before `to`. `{ ok: false }` when either isn't a real
 * day, `from` is after `to`, `to` is after today, or the span is longer than RESULTS_MAX_DAYS.
 */
export function parseResultsRange(query = {}, now = new Date()) {
  const today = dayOf(now);
  const to = query.to === undefined || query.to === '' ? today : query.to;
  if (typeof to !== 'string' || !isRealDay(to) || to > today) return { ok: false };
  const from =
    query.from === undefined || query.from === ''
      ? dayOf(new Date(Date.parse(`${to}T00:00:00Z`) - (RESULTS_DEFAULT_DAYS - 1) * DAY_MS))
      : query.from;
  if (typeof from !== 'string' || !isRealDay(from) || from > to) return { ok: false };
  if (daysBetween(from, to) > RESULTS_MAX_DAYS) return { ok: false };
  return { ok: true, from, to };
}

/** How many days from `from` to `to`, both counted. */
export const daysBetween = (from, to) => Math.round((Date.parse(`${to}T00:00:00Z`) - Date.parse(`${from}T00:00:00Z`)) / DAY_MS) + 1;

/** Every day from `from` to `to`, both counted ("YYYY-MM-DD"). */
export function daysFrom(from, to) {
  const days = [];
  for (let t = Date.parse(`${from}T00:00:00Z`), end = Date.parse(`${to}T00:00:00Z`); t <= end; t += DAY_MS) days.push(dayOf(new Date(t)));
  return days;
}

const blank = () => ({ views: 0, clicks: 0 });
const dayText = (day) => (day instanceof Date ? dayOf(day) : String(day).slice(0, 10));

/**
 * GET /api/users/admin/offer-results's answer from the offers and their daily tallies
 * (`{ offerId, day, placement, count }`, clicks and views apart) for `from`–`to`:
 * - `totals`: `{ views, clicks }`;
 * - `byPlacement`: every placement's `{ placement, views, clicks }`, in OFFER_PLACEMENTS' order;
 * - `byDay`: every day of the span's `{ day, views, clicks }`, oldest first (noughts too);
 * - `offers`: each offer with its `views`, `clicks`, `byPlacement` (placement -> `{ views,
 *   clicks }`, only those with any) and `byDay` (only days with any), most seen first.
 */
export function buildOfferResults({ offers = [], clicks = [], views = [], from, to }) {
  const totals = blank();
  const placements = new Map(OFFER_PLACEMENTS.map((p) => [p, blank()]));
  const days = new Map(daysFrom(from, to).map((d) => [d, blank()]));
  const perOffer = new Map(offers.map((o) => [o.id, { total: blank(), byPlacement: {}, byDay: new Map() }]));

  const add = (rows, field) => {
    for (const row of rows) {
      const day = dayText(row.day);
      if (day < from || day > to) continue;
      totals[field] += row.count;
      if (placements.has(row.placement)) placements.get(row.placement)[field] += row.count;
      if (days.has(day)) days.get(day)[field] += row.count;
      const offer = perOffer.get(row.offerId);
      if (!offer) continue;
      offer.total[field] += row.count;
      offer.byPlacement[row.placement] ||= blank();
      offer.byPlacement[row.placement][field] += row.count;
      if (!offer.byDay.has(day)) offer.byDay.set(day, blank());
      offer.byDay.get(day)[field] += row.count;
    }
  };
  add(views, 'views');
  add(clicks, 'clicks');

  return {
    from,
    to,
    totals,
    byPlacement: [...placements].map(([placement, n]) => ({ placement, ...n })),
    byDay: [...days].map(([day, n]) => ({ day, ...n })),
    offers: offers
      .map((offer) => {
        const tally = perOffer.get(offer.id);
        return {
          ...offer,
          views: tally.total.views,
          clicks: tally.total.clicks,
          byPlacement: tally.byPlacement,
          byDay: [...tally.byDay]
            .sort(([a], [b]) => (a < b ? -1 : 1))
            .map(([day, n]) => ({ day, ...n })),
        };
      })
      .sort((a, b) => b.views - a.views || b.clicks - a.clicks || (a.title < b.title ? -1 : a.title > b.title ? 1 : 0)),
  };
}
