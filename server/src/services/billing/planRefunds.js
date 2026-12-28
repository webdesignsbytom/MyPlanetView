// "Cancel and refund" (docs/API.md "Refunds"; 28 Dec 2026, the user's wish): within 14 days of an
// account's first payment, its subscription's payments are given back and it ends at once, so the
// account is on Economy. Rules in utils/planRefunds.js. Every step is safe to repeat (Stripe's
// refunds by idempotency key, a cancel of an ended subscription skipped), so a press cut short is
// finished by the next.
import { findSubscription } from '../../domain/billing.js';
import { claimPlanRefundInDB, findChargedRuns, findPlanRefund, markPlanRefundedInDB } from '../../domain/planRefunds.js';
import { releaseRefundedFoundingPlaceInDB } from '../../domain/foundingPlaces.js';
import { refundOffer, refundOfInvoices } from '../../utils/planRefunds.js';
import { cardHashOf } from '../../utils/trialCards.js';
import { invoicePaymentIntentIds } from '../../utils/stripeState.js';
import { cardFingerprintOf } from './creatorBounties.js';
import { applyStripeSubscription } from './subscriptions.js';
import { stripeClient } from './stripe.js';

/**
 * Whether "Cancel and refund" is offered now (GET /billing's `refund`): `{ until }`, or null.
 * `subscription`: the account's row, read here when not given.
 */
export async function refundOfferFor(userId, subscription, now = new Date()) {
  if (subscription === undefined) subscription = await findSubscription(userId);
  if (subscription?.status !== 'active') return null;
  const [runs, refund] = await Promise.all([findChargedRuns(userId), findPlanRefund(userId)]);
  return refundOffer({ subscription, runs, refund, now });
}

// Every paid invoice of the subscription: in its first 14 days that's the first payment and
// anything charged since (a move to First Class, more extra maps)
async function paidInvoices(stripe, subscriptionId) {
  const list = await stripe.invoices.list({ subscription: subscriptionId, status: 'paid', limit: 100, expand: ['data.payments'] });
  return Array.isArray(list?.data) ? list.data : [];
}

async function refundPayment(stripe, paymentIntent) {
  try {
    await stripe.refunds.create({ payment_intent: paymentIntent, reason: 'requested_by_customer' }, { idempotencyKey: `plan-refund-${paymentIntent}` });
  } catch (err) {
    if (err?.code !== 'charge_already_refunded') throw err;
  }
}

async function cancelNow(stripe, subscriptionId) {
  try {
    return await stripe.subscriptions.cancel(subscriptionId);
  } catch (err) {
    if (err?.code !== 'resource_missing') throw err;
    return stripe.subscriptions.retrieve(subscriptionId);
  }
}

/**
 * The account's first payment given back and its subscription ended now. -> `{ refunded: { amount,
 * currency } }` (`amount` in the currency's smallest unit), or `{ error }`: 'none' (not offered now),
 * 'card' (the card had a refund on another account), 'used' (the account had its one), 'busy'
 * (another press is doing it), 'nothing' (no card payment to give back)
 */
export async function refundFirstPayment(userId, now = new Date()) {
  const subscription = await findSubscription(userId);
  if (!(await refundOfferFor(userId, subscription, now))) return { error: 'none' };
  const subscriptionId = subscription.stripeSubscriptionId;
  const stripe = await stripeClient();
  const { paymentIntents, amount, currency } = refundOfInvoices(await paidInvoices(stripe, subscriptionId), invoicePaymentIntentIds);
  if (!paymentIntents.length) return { error: 'nothing' };
  const cardHash = cardHashOf(await cardFingerprintOf(stripe, paymentIntents[0]));
  const claim = await claimPlanRefundInDB({ userId, stripeSubscriptionId: subscriptionId, cardHash });
  if (claim.error) return { error: claim.error };
  for (const paymentIntent of paymentIntents) await refundPayment(stripe, paymentIntent);
  // Ended at once: Economy from now, as Stripe's own notice of it would make it
  const ended = await cancelNow(stripe, subscriptionId);
  await applyStripeSubscription(ended?.id ? ended : { id: subscriptionId, customer: subscription.stripeCustomerId, status: 'canceled' }, { deleted: true });
  await releaseRefundedFoundingPlaceInDB({ userId, subscriptionRef: subscriptionId });
  await markPlanRefundedInDB(claim.refund.id, { amount, currency, now });
  return { refunded: { amount, currency: currency.toUpperCase() } };
}
