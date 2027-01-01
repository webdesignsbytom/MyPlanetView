// Gifts of a year of a paid plan (docs/API.md "Gifts"; 21 Nov 2026, the user's wish): what can
// be bought, what a gift's state is, and when a redeemed year runs. Pure, so tested on its
// own (tests/gifts.test.js).
import { DEFAULT_CURRENCY, PAID_PLAN_IDS, currencyOf, planOf, planPrice } from './constants/plans.js';
import { addMonths, grantIsActive, subscriptionCounts } from './plans.js';
import { isForLife } from './promoCodes.js';
import { sanitizeText } from './sanitize.js';

export const GIFT_PLANS = Object.freeze(['REGULAR', 'PREMIUM']);
// A year, at the plan's yearly price
export const GIFT_MONTHS = 12;
export const GIFT_TO_NAME_MAX = 60;
export const GIFT_MESSAGE_MAX = 300;
// An unpaid gift (Checkout left) is removed by the daily clean-up after this
export const GIFT_UNPAID_DAYS = 2;
export const GIFT_REASON = 'A gift';

/** What a gift costs, in `currency`'s smallest unit: the plan's yearly price. */
export const giftPricePence = (plan, currency = DEFAULT_CURRENCY) => planPrice(plan, 'YEAR', currency);

/**
 * The gifts on offer in `currency`, for the gift page: `[{ plan, name, months, pence, currency }]`
 * (docs/API.md "Prices in your currency").
 */
export const giftOffers = (currency = DEFAULT_CURRENCY) => {
  const code = currencyOf(currency) ?? DEFAULT_CURRENCY;
  return GIFT_PLANS.map((plan) => ({ plan, name: planOf(plan).name, months: GIFT_MONTHS, pence: giftPricePence(plan, code), currency: code }));
};

/**
 * A gift order from a request: `{ plan, toName, message }` (names and messages cleaned, null
 * when empty), or `{ error }` (a responses.js message key).
 */
export function parseGiftOrder(body) {
  const input = body && typeof body === 'object' ? body : {};
  if (!GIFT_PLANS.includes(input.plan)) return { error: 'invalidGiftPlan' };
  for (const [field, max] of [
    ['toName', GIFT_TO_NAME_MAX],
    ['message', GIFT_MESSAGE_MAX],
  ]) {
    if (input[field] !== undefined && input[field] !== null && typeof input[field] !== 'string') return { error: 'invalidGiftText' };
    if (typeof input[field] === 'string' && input[field].trim().length > max) return { error: 'invalidGiftText' };
  }
  const clean = (value, max) => (typeof value === 'string' ? sanitizeText(value, { maxLength: max }) || null : null);
  return { plan: input.plan, toName: clean(input.toName, GIFT_TO_NAME_MAX), message: clean(input.message, GIFT_MESSAGE_MAX) };
}

/**
 * Where a gift stands: UNPAID (Checkout not finished), PENDING (paid by a bank debit, its money
 * still on its way: docs/API.md "Late payments"), READY, REDEEMED or REFUNDED.
 */
export const giftStatus = (gift) =>
  gift.refundedAt ? 'REFUNDED' : gift.redeemedAt ? 'REDEEMED' : gift.paidAt ? 'READY' : gift.paymentPendingAt ? 'PENDING' : 'UNPAID';

/**
 * Whether the account can't use this gift because it already pays for that plan or a better
 * one (the year would run beside it, unused): a subscription that counts, of the same rank
 * or higher. A lower one is fine: the gift's plan wins while it runs. A free trial isn't paying
 * (2 Jan 2027, the browser test run's finding 54; the user: "let them use a gift"): redeeming
 * ends it instead (giftEndsTrial).
 */
export const subscriptionCoversGift = (subscription, plan) =>
  subscriptionCounts(subscription) && subscription.status !== 'trialing' && planOf(subscription.plan).rank >= planOf(plan).rank;

/**
 * The free trial a gift would end (2 Jan 2027, the browser test run's finding 54): the account's
 * subscription in Stripe's trial on a paid plan, whatever the gift's plan, as its card would be
 * charged when the trial ends. Redeeming ends it with Stripe first, once the person has said yes.
 * -> `{ plan, planName, endsAt }` (`endsAt` when the first payment was due, or null), or null
 */
export const giftEndsTrial = (subscription) =>
  subscription?.status === 'trialing' && PAID_PLAN_IDS.includes(subscription.plan)
    ? { plan: subscription.plan, planName: planOf(subscription.plan).name, endsAt: subscription.currentPeriodEnd ?? null }
    : null;

/**
 * Whether a membership for life (a code for life, an admin's) already gives this plan or a
 * better one: a gift would add nothing.
 */
export const lifetimeCoversGift = (grants, plan, now = new Date()) =>
  (grants || []).some((grant) => grantIsActive(grant, now) && isForLife(grant.endsAt) && planOf(grant.plan).rank >= planOf(plan).rank);

/**
 * When a redeemed gift runs: from now, or from the end of the account's own gifted or
 * complimentary year of the same plan that's running or waiting (gifts stack, one year after
 * another), for `months`. -> `{ startsAt, endsAt }`
 */
export function giftWindow({ grants = [], plan, months = GIFT_MONTHS, now = new Date() }) {
  const own = grants
    .filter((grant) => grant.plan === plan && !isForLife(grant.endsAt))
    .map((grant) => ({ start: new Date(grant.startsAt), end: new Date(grant.endsAt) }));
  let startsAt = new Date(now);
  // Past each one covering the start, until none does: a gift after a gift after a gift
  for (let moved = true; moved; ) {
    moved = false;
    for (const grant of own) {
      if (grant.start <= startsAt && grant.end > startsAt) {
        startsAt = grant.end;
        moved = true;
      }
    }
  }
  return { startsAt, endsAt: addMonths(startsAt, months) };
}
