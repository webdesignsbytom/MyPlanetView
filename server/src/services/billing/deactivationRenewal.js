// A deactivated account's plan doesn't renew (1 Jan 2027, the user's choice: nobody is charged for
// an account on its way to deletion; docs/API.md "Accounts", deactivated accounts). The admin's
// deactivate sets the subscription to end with the time paid for, and notes that it did
// (Subscription.stoppedByDeactivation); the account coming back, by signing in within its days or
// by an admin's reactivate, turns renewal on again. A cancel the member made themselves is never
// touched, so coming back never undoes it. The daily clean-up settles any Stripe couldn't be told
// about at the time.
import { findRenewalsToSettleInDB, findSubscription, setStoppedByDeactivationInDB } from '../../domain/billing.js';
import { createRenewalResumedOnReturnEvent, createRenewalStoppedByDeactivationEvent } from '../../event/userUtils.js';
import { deactivatedCutoff } from '../../utils/deactivation.js';
import { logEvent } from '../../utils/events/logEvent.js';
import { hasLiveSubscription, isEndedStatus, renewsInStripe } from '../../utils/stripeState.js';
import { paymentsEnabled, stripeClient } from './stripe.js';
import { applyStripeSubscription } from './subscriptions.js';

// Stripe's copy of a subscription, or null for one it doesn't have (a seeded stand-in)
async function stripeCopy(stripe, id) {
  try {
    return await stripe.subscriptions.retrieve(id);
  } catch (err) {
    if (err?.code === 'resource_missing') return null;
    throw err;
  }
}

/** Set a deactivated account's plan to end with the time paid for. -> true when this stopped it */
export async function stopRenewalOfDeactivatedAccount(userId) {
  const sub = await findSubscription(userId);
  if (!hasLiveSubscription(sub) || sub.cancelAtPeriodEnd || sub.stoppedByDeactivation || !paymentsEnabled()) return false;
  const stripe = await stripeClient();
  const live = await stripeCopy(stripe, sub.stripeSubscriptionId);
  // Already set to end (the member's own cancel, its news not here yet) or ended: theirs to keep
  if (!renewsInStripe(live)) return false;
  // Noted first, so a stop that lands is always turned back on; taken back if Stripe refuses
  await setStoppedByDeactivationInDB(userId, true);
  let updated;
  try {
    updated = await stripe.subscriptions.update(live.id, { cancel_at_period_end: true });
  } catch (err) {
    await setStoppedByDeactivationInDB(userId, false);
    throw err;
  }
  await applyStripeSubscription(updated);
  logEvent(createRenewalStoppedByDeactivationEvent({ userId }));
  return true;
}

/**
 * Turn renewal back on for an account that's back, where its deactivation stopped it (one whose
 * time ran out meanwhile has ended: nothing to turn on). -> true when it did
 */
export async function resumeRenewalOfReactivatedAccount(userId) {
  const sub = await findSubscription(userId);
  if (!sub?.stoppedByDeactivation) return false;
  let resumed = false;
  if (hasLiveSubscription(sub) && paymentsEnabled()) {
    const stripe = await stripeClient();
    const live = await stripeCopy(stripe, sub.stripeSubscriptionId);
    if (live && !isEndedStatus(live.status) && !renewsInStripe(live)) {
      await applyStripeSubscription(await stripe.subscriptions.update(live.id, { cancel_at_period_end: false }));
      logEvent(createRenewalResumedOnReturnEvent({ userId }));
      resumed = true;
    }
  }
  await setStoppedByDeactivationInDB(userId, false);
  return resumed;
}

/**
 * The daily clean-up's pass: stops the renewals Stripe couldn't be told about at deactivation, and
 * turns back on those it couldn't when the account came back. Within `budgetMs`; one account's
 * failure stops no other, and the next day's run tries it again. -> `{ count }`, renewals changed
 */
export async function settleDeactivatedRenewals({ now = new Date(), budgetMs = 10000, take = 20 } = {}) {
  if (!paymentsEnabled()) return { count: 0 };
  const started = Date.now();
  const { toStop, toResume } = await findRenewalsToSettleInDB({ since: deactivatedCutoff(now), take });
  const work = [...toStop.map((id) => [id, stopRenewalOfDeactivatedAccount]), ...toResume.map((id) => [id, resumeRenewalOfReactivatedAccount])];
  let count = 0;
  for (const [userId, settle] of work) {
    if (Date.now() - started > budgetMs) break;
    try {
      if (await settle(userId)) count += 1;
    } catch (err) {
      console.error('[billing] a deactivated account’s renewal not settled (tried again tomorrow):', err?.message);
    }
  }
  return { count };
}
