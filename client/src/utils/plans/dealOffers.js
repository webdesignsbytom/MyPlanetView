// A special offer for a free member (HISTORY.md job 22; docs/API.md "Special offers"): 25% off
// Business or First Class for as long as they keep it, sent by email a few times a year to those
// who said yes, 7 days to take it. The rules below are the server's
// (server/src/utils/dealOffers.js, compared by a test; the mock uses them); the words are the
// site's. GET /billing's `deal` is `{ id, percentOff, endsAt, currency, prices }`, or null.
import { DEFAULT_CURRENCY, PAID_PLAN_IDS, currencyOf, formatPrice, planPrice } from '@/utils/constants/plans';
import { DAY_MS } from '@/utils/functions/time';
import { dayStartOf, formatDay } from '@/utils/functions/dates';

export const DEAL_PERCENT_OFF = 25;
export const DEAL_DAYS = 7;

/** A paid plan's price with the offer, in `currency`'s smallest unit, rounded as Stripe rounds a discount. */
export const dealPricePence = (planId, interval, percentOff = DEAL_PERCENT_OFF, currency = DEFAULT_CURRENCY) => {
  const usual = planPrice(planId, interval, currency);
  return usual == null ? null : usual - Math.round((usual * percentOff) / 100);
};

/** The paid plans' prices with the offer in `currency`: `{ REGULAR: { MONTH, YEAR }, PREMIUM: { MONTH, YEAR } }`. */
export const dealPricesView = (percentOff = DEAL_PERCENT_OFF, currency = DEFAULT_CURRENCY) =>
  Object.fromEntries(
    PAID_PLAN_IDS.map((id) => [id, { MONTH: dealPricePence(id, 'MONTH', percentOff, currency), YEAR: dealPricePence(id, 'YEAR', percentOff, currency) }])
  );

/** When an offer sent at `sentAt` ends: the end of its seventh day, UTC. */
export const dealEndsAt = (sentAt = new Date()) =>
  new Date(dayStartOf(sentAt) + DEAL_DAYS * DAY_MS);

/** Is this offer usable now: not taken, not ended? */
export const isRunningDeal = (offer, now = new Date()) =>
  Boolean(offer) && !offer.takenAt && new Date(offer.endsAt).getTime() > now.getTime();

/** GET /billing's `deal`: `{ id, percentOff, endsAt, currency, prices }` (`prices` in `currency`), or null. */
export const dealView = (offer, now = new Date(), currency = DEFAULT_CURRENCY) =>
  isRunningDeal(offer, now)
    ? {
        id: offer.id,
        percentOff: offer.percentOff,
        endsAt: new Date(offer.endsAt).toISOString(),
        currency: currencyOf(currency) ?? DEFAULT_CURRENCY,
        prices: dealPricesView(offer.percentOff, currency),
      }
    : null;

// ── The words ────────────────────────────────────────────────────────────────

/** The offer's name, said beside its prices. */
export const DEAL_NAME = 'Your special offer';

/** A plan's price with the offer in `currency`, worked out from its percentage and the price table. */
export const dealPrice = (deal, planId, interval, currency) => {
  if (!PAID_PLAN_IDS.includes(planId)) return null;
  // The server's (the offer's `prices`) when it's in this currency, or names none
  const sameCurrency = !deal?.currency || currencyOf(deal.currency) === (currencyOf(currency) ?? DEFAULT_CURRENCY);
  const sent = sameCurrency ? deal?.prices?.[planId]?.[interval] : undefined;
  return Number.isFinite(sent) ? sent : dealPricePence(planId, interval, deal?.percentOff, currency);
};

/** Its last day, as the email says it (UTC): "Tuesday 16 March", for Americans "Tuesday, March 16". */
export const dealLastDay = (deal) => formatDay(new Date(deal.endsAt).getTime() - 1, { weekday: 'long', month: 'long', year: false });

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

/** "£4.49 a month, usually £5.99" in `currency`, for a plan line or a screen reader. */
export const dealPriceWords = (deal, planId, interval, currency) => {
  const every = interval === 'YEAR' ? 'a year' : 'a month';
  return `${formatPrice(dealPrice(deal, planId, interval, currency), currency)} ${every}, usually ${formatPrice(planPrice(planId, interval, currency), currency)}`;
};
