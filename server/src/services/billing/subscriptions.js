// Stripe's view of an account, written to its Subscription row: from the webhook, and
// straight after the billing routes change a subscription (so the reply shows it).
import { prisma } from '../../prisma.js';
import {
  findSubscription,
  findSubscriptionByCustomer,
  linkNewSubscriptionInDB,
  linkStripeCustomer,
  saveSubscriptionState,
} from '../../domain/billing.js';
import {
  hasLiveSubscription,
  invoicePaymentIntentIds,
  isDuplicateSubscription,
  isEndedStatus,
  liveStripeSubscription,
  shouldApplySubscriptionEvent,
  stripeIdOf,
  subscriptionStateFrom,
} from '../../utils/stripeState.js';
import { markPromoTrialUsedInDB } from '../../domain/promoCodes.js';
import { markInviteOfferUsedInDB } from './inviteOffer.js';
import { markDealOfferTakenInDB } from '../../domain/dealOffers.js';
import { paymentsEnabled, priceKind, stripeClient } from './stripe.js';
import { closeTrialsFromStripe, recordTrialFromStripe } from './trials.js';
import { endSubscriptionRun, recordSubscriptionRun } from './subscriptionRuns.js';
import { syncFoundingPlaceFromStripe } from './founding.js';
import { refuseRepeatTrial } from './trialCards.js';
import { deleteStripeCustomer } from './customers.js';
import { remoteLines } from './extraMapsPrice.js';

/**
 * Deleting an account ends its subscription at once, before anything is deleted (auth.js
 * deleteUserMedia, for the person and for an admin alike). The Subscription row goes with
 * the user, so without this Stripe would go on charging a card for an account that no
 * longer exists. It throws when Stripe can't be told, so the account stays (and can be
 * deleted again) rather than leaving a subscription running. A subscription Stripe doesn't
 * have (already ended, or a seeded stand-in id) counts as ended. Stripe's notice that it
 * ended then finds no account and is ignored. Besides the one on the row, every live one Stripe
 * has for the account's customer is ended too: a Checkout paid whose news hasn't arrived yet left
 * the row without it, and so the card charged on (27 Dec 2026, an account paid for and deleted
 * before the webhook came). Then the customer itself is deleted in Stripe (customers.js
 * deleteStripeCustomer; its invoices and payments stay there); if Stripe can't be told, that's
 * logged and the account still goes, as nothing of it charges any more. -> true when one was
 * cancelled
 */
export async function endSubscriptionOfDeletedAccount(userId) {
  const sub = await findSubscription(userId);
  const recorded = hasLiveSubscription(sub) ? sub.stripeSubscriptionId : null;
  if (!recorded && !sub?.stripeCustomerId) return false;
  if (!paymentsEnabled()) {
    // Only where payments were never set up (development, tests): nothing to tell
    if (recorded) console.warn('[billing] payments are off: subscription not cancelled for a deleted account', recorded);
    return false;
  }
  const stripe = await stripeClient();
  const ids = new Set(recorded ? [recorded] : []);
  if (sub?.stripeCustomerId) {
    try {
      const listed = await stripe.subscriptions.list({ customer: sub.stripeCustomerId, status: 'all', limit: 10 });
      for (const live of listed?.data ?? []) {
        if (typeof live?.id === 'string' && !isEndedStatus(live.status)) ids.add(live.id);
      }
    } catch (err) {
      // A customer Stripe doesn't have (a seeded stand-in): nothing of its to end
      if (err?.code !== 'resource_missing') throw err;
    }
  }
  let cancelled = false;
  for (const id of ids) {
    try {
      await stripe.subscriptions.cancel(id);
    } catch (err) {
      if (err?.code === 'resource_missing') continue;
      throw err;
    }
    cancelled = true;
    // A member leaving, for the admin's numbers (docs/history/HISTORY.md job 21): Stripe's notice
    // that it ended finds no account to write it on
    await endSubscriptionRun(id);
  }
  try {
    await deleteStripeCustomer(stripe, sub?.stripeCustomerId);
  } catch (err) {
    console.error('[billing] Stripe customer not deleted for a deleted account:', sub.stripeCustomerId, err.message);
  }
  return cancelled;
}

/**
 * A gift redeemed during a free trial (2 Jan 2027, the browser test run's finding 54; the user: "let
 * them use a gift"): the trial's subscription ended with Stripe at once, before the gift is
 * redeemed, so the card is never charged when the trial would have ended; the row is written as
 * Stripe's notice of it would write it (the notice, when it comes, finds it done). Extra maps paid
 * for on it (an Economy account's subscription moved into a trial of its own) are kept: only its
 * plan's line goes, so they're charged as before once the trial's days are over, and nothing for the
 * plan. It throws when Stripe can't be told, so the gift stays ready to redeem. A subscription Stripe
 * doesn't have (a seeded stand-in) counts as ended. -> true when one was ended or changed
 */
export async function endTrialForGift(userId) {
  const sub = await findSubscription(userId);
  if (sub?.status !== 'trialing' || !sub.stripeSubscriptionId) return false;
  if (!paymentsEnabled()) {
    // Only where payments were never set up (development, tests): nothing to tell, nothing charges
    console.warn('[billing] payments are off: a free trial not ended for a gift', sub.stripeSubscriptionId);
    return false;
  }
  const stripe = await stripeClient();
  const id = sub.stripeSubscriptionId;
  if (sub.extraMaps > 0) {
    const { planItem } = await remoteLines(stripe, id);
    if (planItem) {
      const updated = await stripe.subscriptions.update(id, { items: [{ id: planItem.id, deleted: true }], proration_behavior: 'none' });
      await applyStripeSubscription(updated);
    }
    return true;
  }
  let ended = null;
  try {
    ended = await stripe.subscriptions.cancel(id);
  } catch (err) {
    if (err?.code !== 'resource_missing') {
      // Ended already in Stripe, its notice not yet here: that's done too; anything else, try again
      const remote = await stripe.subscriptions.retrieve(id).catch(() => null);
      if (!remote?.id || !isEndedStatus(remote.status)) throw err;
      ended = remote;
    }
  }
  await applyStripeSubscription(ended?.id ? ended : { id, customer: sub.stripeCustomerId, status: 'canceled' }, { deleted: true });
  return true;
}

/**
 * Back from Checkout (POST /billing/sync; 27 Dec 2026): the live subscription Stripe has for the
 * account's customer, recorded at once as its webhook event would be, so whoever has just paid
 * sees their plan without waiting for Stripe's notice (late, or, on a laptop with no way in,
 * never). Only a live one: an ending is left to the webhook. The webhook's own event, when it
 * comes, finds it recorded already. -> applyStripeSubscription's answer, or null (no customer,
 * payments off, or nothing live)
 */
export async function syncSubscriptionFromStripe(userId) {
  const sub = await findSubscription(userId);
  if (!sub?.stripeCustomerId || !paymentsEnabled()) return null;
  const stripe = await stripeClient();
  let listed;
  try {
    listed = await stripe.subscriptions.list({ customer: sub.stripeCustomerId, status: 'all', limit: 10 });
  } catch (err) {
    // A customer Stripe doesn't have (a seeded stand-in): nothing to record
    if (err?.code === 'resource_missing') return null;
    throw err;
  }
  const live = liveStripeSubscription(listed?.data);
  return live ? applyStripeSubscription(live) : null;
}

/**
 * The subscription as Stripe has it now, for a webhook event about it (17 Nov 2026, the
 * audit): events can arrive out of order, or late after a retry, so the event's own copy
 * could undo a newer change. Stripe keeps ended subscriptions, so a deleted one is found too;
 * when it has none to give, the event's copy is used.
 */
export async function latestSubscription(sub) {
  if (!sub?.id) return sub;
  const stripe = await stripeClient();
  const fresh = await stripe.subscriptions.retrieve(sub.id);
  return fresh?.id ? fresh : sub;
}

/**
 * A second live subscription for an account that already has one (two Checkouts completed
 * at once, from two tabs or a double click, before the first one's events arrived; Checkout
 * itself refuses one while Stripe has a live subscription, controllers/billing.js). The newer
 * one is cancelled at once, so only one ever charges, and its first payment is refunded in full
 * (26 Dec 2026: no refund by hand). One not paid yet has nothing to refund: cancelling it voids
 * its invoice. -> `{ refunded }`, how many payments were refunded
 */
async function cancelDuplicate(sub) {
  const stripe = await stripeClient();
  try {
    await stripe.subscriptions.cancel(sub.id);
  } catch (err) {
    if (err?.code !== 'resource_missing') throw err;
  }
  return { refunded: await refundFirstPayment(stripe, sub) };
}

/** A cancelled duplicate's paid invoice, refunded (each event about it may ask again: once). */
async function refundFirstPayment(stripe, sub) {
  const invoiceId = stripeIdOf(sub.latest_invoice);
  if (!invoiceId) return 0;
  const invoice = await stripe.invoices.retrieve(invoiceId, { expand: ['payments'] });
  const intents = invoicePaymentIntentIds(invoice);
  for (const paymentIntent of intents) {
    try {
      await stripe.refunds.create({ payment_intent: paymentIntent }, { idempotencyKey: `duplicate-refund-${paymentIntent}` });
    } catch (err) {
      if (err?.code !== 'charge_already_refunded') throw err;
    }
  }
  return intents.length;
}

const userExists = async (userId) =>
  typeof userId === 'string' && Boolean(await prisma.user.findUnique({ where: { id: userId }, select: { id: true } }));

/**
 * checkout.session.completed: link the Stripe customer (and its new subscription) to the
 * user who started the checkout (`client_reference_id`, also in `metadata.userId`).
 * The plan itself comes with the subscription events. -> the user id, or null if ignored
 */
export async function linkCheckoutSession(session) {
  const userId = session?.client_reference_id || session?.metadata?.userId;
  const stripeCustomerId = stripeIdOf(session?.customer);
  if (session?.mode !== 'subscription' || !stripeCustomerId || !(await userExists(userId))) return null;
  // A second Checkout's subscription never replaces a live one the row tracks: its own
  // events then find it a duplicate and cancel it (applyStripeSubscription)
  const tracked = await findSubscription(userId);
  const newId = stripeIdOf(session.subscription);
  const keepTracked = hasLiveSubscription(tracked) && tracked.stripeSubscriptionId && tracked.stripeSubscriptionId !== newId;
  // Nor is the row moved to another customer while it tracks a live subscription: "Manage
  // billing" would then open a customer without it (19 Nov 2026, the audit)
  if (keepTracked) return userId;
  // A new subscription on the row takes it from the old one's status: a "canceled" left
  // there made every event about the new one look like a late one about the old (a returning
  // subscriber paid and stayed on Economy; 19 Nov 2026, the audit)
  // That clearing is a guarded write: the new subscription's own event may record it between the
  // read above and now, and its status must stand (31 Dec 2026, the bug hunt)
  const replacing = Boolean(newId) && tracked?.stripeSubscriptionId !== newId;
  try {
    if (replacing) await linkNewSubscriptionInDB({ userId, stripeCustomerId, stripeSubscriptionId: newId });
    else await linkStripeCustomer({ userId, stripeCustomerId, stripeSubscriptionId: newId });
  } catch (err) {
    // The customer or subscription is already another account's: nothing to change here
    if (err?.code === 'P2002') return null;
    throw err;
  }
  return userId;
}

/**
 * customer.subscription.created / updated / deleted (and the billing routes' own
 * updates): write the subscription's plan line, extra-map quantity, status, period end
 * and cancel flag. The account is found by customer id, else by the subscription's
 * `metadata.userId` (set at checkout, for an event that comes before the checkout's).
 * A subscription with a trial that a promo code asked for (`metadata.promoCode`) records
 * the account's free month as used, whatever the event (once; promoTrialUsedAt).
 * A subscription in its trial records the plan as tried (recordTrialFromStripe).
 * A second live one for an account that has a live subscription already is cancelled
 * instead, its payment refunded (`{ userId, duplicate: id, refunded }`).
 * A Checkout's free days on a card that had them on another account are refused (trialCards.js:
 * one free trial per card): the subscription is ended at once, before anything is charged, and
 * nothing else on the account changes; no plan tried, no promo month used (`{ userId,
 * trialRefused: id, founding }`).
 * Its founding members' place follows it (founding.js syncFoundingPlaceFromStripe): held while
 * a founding price isn't paid yet, counted for good once paid, given back when it ends unpaid,
 * and its price gone for good when it ends after paying (`founding`: what changed).
 * -> `{ userId, subscription, founding }`, or null when it's no account's or out of date
 */
export async function applyStripeSubscription(sub, { deleted = false } = {}) {
  const stripeCustomerId = stripeIdOf(sub?.customer);
  if (!sub?.id || !stripeCustomerId) return null;
  let row = await findSubscriptionByCustomer(stripeCustomerId);
  if (!row) {
    const userId = sub.metadata?.userId;
    if (!(await userExists(userId))) {
      // Its account is gone: an ending still ends its record (docs/history/HISTORY.md job 21)
      if (deleted) await endSubscriptionRun(sub.id);
      return null;
    }
    // A row tracking a live subscription keeps its customer: this one (another customer's,
    // from two Checkouts at once) is judged against it, and cancelled as a duplicate
    const tracked = await findSubscription(userId);
    row = hasLiveSubscription(tracked) ? tracked : await linkStripeCustomer({ userId, stripeCustomerId });
  }
  if (isDuplicateSubscription(row, sub, { deleted })) {
    const { refunded } = await cancelDuplicate(sub);
    return { userId: row.userId, duplicate: sub.id, refunded };
  }
  const refused = await refuseRepeatTrial(row.userId, sub, { deleted });
  if (refused) {
    const ended = refused.subscription;
    const state = subscriptionStateFrom(ended, priceKind, { deleted: true });
    if (shouldApplySubscriptionEvent(row, ended, { deleted: true })) await saveSubscriptionState(row.userId, state);
    // A founding members' place it held is given back
    const founding = await syncFoundingPlaceFromStripe(row.userId, ended, state, { deleted: true });
    return { userId: row.userId, trialRefused: sub.id, founding };
  }
  if (sub.trial_end && sub.metadata?.promoCode) await markPromoTrialUsedInDB(row.userId);
  // A Checkout with the invite offer (its coupon): used, once
  if (sub.metadata?.inviteOffer) await markInviteOfferUsedInDB(row.userId);
  if (!shouldApplySubscriptionEvent(row, sub, { deleted })) {
    // A late ending of an older subscription: its own record still ends
    if (deleted) await endSubscriptionRun(sub.id);
    return null;
  }
  const state = subscriptionStateFrom(sub, priceKind, { deleted });
  // A Checkout with a special offer (HISTORY.md job 22): taken, once, on the plan it started
  if (!deleted && sub.metadata?.deal && state.plan !== 'FREE') {
    await markDealOfferTakenInDB({ id: String(sub.metadata.deal), userId: row.userId, plan: state.plan, subscriptionRef: sub.id });
  }
  const subscription = await saveSubscriptionState(row.userId, state);
  // Its start, first payment and end, and how a trial on it ended (docs/history/HISTORY.md job 21: the
  // admin overview's price numbers)
  const now = new Date();
  await recordSubscriptionRun(row.userId, sub, state, { deleted, now });
  await closeTrialsFromStripe(row.userId, state, { deleted, now });
  // A free trial, from Checkout, a move to First Class or a promo code's month (docs/API.md
  // "Free trials"): its plan recorded as tried, and its end for the reminders
  if (!deleted) await recordTrialFromStripe(row.userId, sub, state);
  const founding = await syncFoundingPlaceFromStripe(row.userId, sub, state, { deleted });
  // The month for whoever invited this account waits out its first payment's 14 days, so a
  // refund earns nothing (28 Dec 2026): the daily job gives it (referrals.js giveDueReferralRewards)
  return { userId: row.userId, subscription, founding };
}
