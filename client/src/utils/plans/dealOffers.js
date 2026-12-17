// A special offer for a free member (JOBS.md job 22; docs/API.md "Special offers"): 25% off
// Business or First Class for as long as they keep it, sent by email a few times a year to those
// who said yes, 7 days to take it. The rules below are the server's
// (server/src/utils/dealOffers.js, compared by a test; the mock uses them); the words are the
// site's. GET /billing's `deal` is `{ id, percentOff, endsAt, prices }`, or null.
import { PAID_PLAN_IDS, formatPence, planOf } from '@/utils/constants/plans';

export const DEAL_PERCENT_OFF = 25;
export const DEAL_DAYS = 7;

const DAY_MS = 24 * 60 * 60 * 1000;

/** A paid plan's price with the offer, in pence, rounded as Stripe rounds a discount. */
export const dealPricePence = (planId, interval, percentOff = DEAL_PERCENT_OFF) => {
  const usual = planOf(planId).price[interval];
  return usual == null ? null : usual - Math.round((usual * percentOff) / 100);
};

/** The paid plans' prices with the offer: `{ REGULAR: { MONTH, YEAR }, PREMIUM: { MONTH, YEAR } }`. */
export const dealPricesView = (percentOff = DEAL_PERCENT_OFF) =>
  Object.fromEntries(PAID_PLAN_IDS.map((id) => [id, { MONTH: dealPricePence(id, 'MONTH', percentOff), YEAR: dealPricePence(id, 'YEAR', percentOff) }]));

/** When an offer sent at `sentAt` ends: the end of its seventh day, UTC. */
export const dealEndsAt = (sentAt = new Date()) =>
  new Date(Date.UTC(sentAt.getUTCFullYear(), sentAt.getUTCMonth(), sentAt.getUTCDate()) + DEAL_DAYS * DAY_MS);

/** Is this offer usable now: not taken, not ended? */
export const isRunningDeal = (offer, now = new Date()) =>
  Boolean(offer) && !offer.takenAt && new Date(offer.endsAt).getTime() > now.getTime();

/** GET /billing's `deal`: `{ id, percentOff, endsAt, prices }`, or null. */
export const dealView = (offer, now = new Date()) =>
  isRunningDeal(offer, now)
    ? { id: offer.id, percentOff: offer.percentOff, endsAt: new Date(offer.endsAt).toISOString(), prices: dealPricesView(offer.percentOff) }
    : null;

// ── The words ────────────────────────────────────────────────────────────────

/** The offer's name, said beside its prices. */
export const DEAL_NAME = 'Your special offer';

/** A plan's price with the offer: the server's, else worked out. */
export const dealPrice = (deal, planId, interval) =>
  deal?.prices?.[planId]?.[interval] ?? (PAID_PLAN_IDS.includes(planId) ? dealPricePence(planId, interval, deal?.percentOff) : null);

/** Its last day, as the email says it (UTC): "Tuesday 16 March". */
export const dealLastDay = (deal) =>
  new Date(new Date(deal.endsAt).getTime() - 1).toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long', timeZone: 'UTC' });

/** What it is: "25% off Business or First Class, for as long as you keep it". */
export const dealWhat = (deal) => `${deal.percentOff}% off Business or First Class, for as long as you keep it`;

/** The account page's and the upgrade dialog's line about it. */
export const dealNoteText = (deal) => `${dealWhat(deal)}. Until ${dealLastDay(deal)}.`;

/** The map's note: `{ title, text }`. */
export const dealTagWords = (deal) => ({
  title: `${deal.percentOff}% off, just for you`,
  text: `Business or First Class, for as long as you keep it. Until ${dealLastDay(deal)}.`,
});

/** The account page's line for an offer its subscription took (GET /billing's `dealKept`). */
export const dealKeptText = (kept) => `Special offer: ${kept.percentOff}% off your plan, for as long as you keep paying.`;

/** "£4.49 a month, usually £5.99", for a plan line or a screen reader. */
export const dealPriceWords = (deal, planId, interval) => {
  const every = interval === 'YEAR' ? 'a year' : 'a month';
  return `${formatPence(dealPrice(deal, planId, interval))} ${every}, usually ${formatPence(planOf(planId).price[interval])}`;
};
