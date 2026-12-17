// Special offers for free members (JOBS.md job 22; docs/API.md "Special offers"; 17 Dec 2026, the
// user's wish: "our free members should get emails about deals just for them to sign up and get
// huge discounts. once every few months"). Pure rules: who gets one, the prices, the Stripe
// coupon and the email's words. The client's copy is client/src/utils/plans/dealOffers.js
// (compared by a test). The rows are domain/dealOffers.js's, the sending services/billing/dealOffers.js's.
import { PAID_PLAN_IDS, formatPence, planOf } from './constants/plans.js';

// 25% off a paid plan for as long as they keep it (the user: "the same as a founding member")
export const DEAL_PERCENT_OFF = 25;
// Days to take it (the user: "yes 7 days")
export const DEAL_DAYS = 7;
// One every few months: at most one in this many days
export const DEAL_EVERY_DAYS = 90;
// Never in an account's first month: its first fortnight's emails and the free trial come first
export const DEAL_FIRST_AFTER_DAYS = 30;
// A run's share of the day's emails, and its time
export const DEAL_MAX_EMAILS = 20;
export const DEAL_BUDGET_MS = 8_000;

const DAY_MS = 24 * 60 * 60 * 1000;

/**
 * A paid plan's price with the offer, in pence: the usual price less `percentOff`, rounded as
 * Stripe rounds a discount (to the nearest penny), so 25% off is the founding price to the penny.
 */
export const dealPricePence = (planId, interval, percentOff = DEAL_PERCENT_OFF) => {
  const usual = planOf(planId).price[interval];
  return usual == null ? null : usual - Math.round((usual * percentOff) / 100);
};

/** The paid plans' prices with the offer: `{ REGULAR: { MONTH, YEAR }, PREMIUM: { MONTH, YEAR } }`. */
export const dealPricesView = (percentOff = DEAL_PERCENT_OFF) =>
  Object.fromEntries(PAID_PLAN_IDS.map((id) => [id, { MONTH: dealPricePence(id, 'MONTH', percentOff), YEAR: dealPricePence(id, 'YEAR', percentOff) }]));

/**
 * When an offer sent at `sentAt` ends: at the end of its seventh day, UTC, the day it's sent
 * the first (sent on Wednesday the 10th, its last day is Tuesday the 16th, all of it), so "ends
 * on Tuesday 16 March" means the whole of that day.
 */
export const dealEndsAt = (sentAt = new Date()) =>
  new Date(Date.UTC(sentAt.getUTCFullYear(), sentAt.getUTCMonth(), sentAt.getUTCDate()) + DEAL_DAYS * DAY_MS);

/** Before this, an account may have had no other offer (the run's "one every 90 days"). */
export const dealGapStart = (now = new Date()) => new Date(now.getTime() - DEAL_EVERY_DAYS * DAY_MS);

/** Accounts made before this may have one (their first month over). */
export const dealSignedUpBefore = (now = new Date()) => new Date(now.getTime() - DEAL_FIRST_AFTER_DAYS * DAY_MS);

/**
 * May offers go at all? Only once the founding offer's places are all taken (the user: "only send
 * emails after we finish the first 250 people for founders offers"): `placesLeft` counted afresh.
 */
export const dealsMayGo = (placesLeft) => Number.isInteger(placesLeft) && placesLeft <= 0;

/** Is this offer usable now: not taken, not ended? */
export const isRunningDeal = (offer, now = new Date()) =>
  Boolean(offer) && !offer.takenAt && new Date(offer.endsAt).getTime() > now.getTime();

/** GET /billing's `deal`: `{ id, percentOff, endsAt, prices }`, or null. */
export const dealView = (offer, now = new Date()) =>
  isRunningDeal(offer, now)
    ? { id: offer.id, percentOff: offer.percentOff, endsAt: new Date(offer.endsAt).toISOString(), prices: dealPricesView(offer.percentOff) }
    : null;

/**
 * The Stripe coupon: `percentOff` off for as long as the subscription lives (`duration: forever`;
 * Stripe keeps a subscription's discount through any change of plan). Its products (the plans',
 * so extra maps stay at their usual price) are added when it's made. Fixed id, made once.
 */
export const dealCoupon = (percentOff = DEAL_PERCENT_OFF) => ({
  id: `special-offer-${percentOff}-forever`,
  create: { percent_off: percentOff, duration: 'forever', name: `Special offer: ${percentOff}% off for as long as you keep it` },
});

const dayWords = (date) =>
  new Date(date).toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long', timeZone: 'UTC' });

/**
 * The email's words: `{ subject, preheader, headline, endsText, plans: [{ name, month, year,
 * usualMonth, usualYear }] }`. The last day is the day before `endsAt` ends, UTC.
 */
export function dealEmailWords({ endsAt, percentOff = DEAL_PERCENT_OFF }) {
  const lastDay = new Date(new Date(endsAt).getTime() - 1);
  const ends = dayWords(lastDay);
  return {
    subject: `${percentOff}% off Business or First Class, for as long as you keep it`,
    preheader: `Just for you, until ${ends}: ${percentOff}% off a paid plan, kept for as long as you keep the plan.`,
    headline: `${percentOff}% off, for as long as you keep it`,
    endsText: `The offer ends on ${ends}.`,
    plans: PAID_PLAN_IDS.map((id) => ({
      name: planOf(id).name,
      month: formatPence(dealPricePence(id, 'MONTH', percentOff)),
      year: formatPence(dealPricePence(id, 'YEAR', percentOff)),
      usualMonth: formatPence(planOf(id).price.MONTH),
      usualYear: formatPence(planOf(id).price.YEAR),
    })),
  };
}
