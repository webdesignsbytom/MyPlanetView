// "Cancel and refund" (docs/API.md "Refunds"; 28 Dec 2026, the user's wish): for 14 days after an
// account's first payment (a plan or extra maps), the account page gives it back and ends the
// subscription at once, with nobody to approve it. The safeguards (the user's choice): only the
// account's first subscription that was charged, while it's active (not in its free days, after a
// failed payment, paused or ended); once per account and once per card; the founding place goes
// back to the 250; and an invite's month for whoever invited them waits out the same 14 days, so a
// refunded friend earns nothing. Kept in step with the client's REFUND_DAYS
// (client/src/utils/plans/billing.js). Pure.
import { DAY_MS } from './time.js';

export const REFUND_DAYS = 14;

/** The end of the 14 days after a first payment. */
export const refundEndsAt = (chargedAt) => new Date(new Date(chargedAt).getTime() + REFUND_DAYS * DAY_MS);

/**
 * Whether "Cancel and refund" is offered now: `{ until }` (the end of the 14 days), or null.
 * `subscription`: the account's row (`stripeSubscriptionId`, `status`); `runs`: its subscriptions'
 * records (`stripeSubscriptionId`, `chargedAt`); `refund`: its PlanRefund, or null. One already
 * claimed for this same subscription doesn't stop it, so a refund cut short is finished by pressing
 * again (each step is safe to repeat); one for any other subscription does.
 */
export function refundOffer({ subscription, runs = [], refund = null, now = new Date() }) {
  const subscriptionId = subscription?.stripeSubscriptionId;
  if (!subscriptionId || subscription.status !== 'active') return null;
  if (refund && refund.stripeSubscriptionId !== subscriptionId) return null;
  const charged = runs.filter((run) => run?.chargedAt);
  if (charged.length !== 1 || charged[0].stripeSubscriptionId !== subscriptionId) return null;
  const until = refundEndsAt(charged[0].chargedAt);
  return now.getTime() < until.getTime() ? { until } : null;
}

/**
 * An invite's month waits until the friend's first payment is past its 14 days (docs/API.md "Give a
 * month, get a month"): a payment made before this moment has. The daily job looks back
 * REWARD_LOOK_BACK_DAYS from then, so a missed day or two is caught up.
 */
export const rewardsDueBefore = (now = new Date()) => new Date(now.getTime() - REFUND_DAYS * DAY_MS);
export const REWARD_LOOK_BACK_DAYS = 60;

/**
 * The refund of a subscription's paid invoices (Stripe's, `status` paid): the payments to give back
 * and their total, in the currency's smallest unit. -> `{ paymentIntents, amount, currency }`
 * (`currency` lower case, as Stripe gives it; null with no payment)
 */
export function refundOfInvoices(invoices = [], paymentIntentIdsOf) {
  const paid = invoices.filter((invoice) => invoice?.status === 'paid' && Number(invoice.amount_paid) > 0);
  const paymentIntents = [...new Set(paid.flatMap((invoice) => paymentIntentIdsOf(invoice)))];
  const amount = paid.reduce((sum, invoice) => sum + Number(invoice.amount_paid), 0);
  return { paymentIntents, amount, currency: paid[0]?.currency ?? null };
}
