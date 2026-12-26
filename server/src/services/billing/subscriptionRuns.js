// Each Stripe subscription's start, first payment and end (docs/history/HISTORY.md job 21), from the
// webhook's events (subscriptions.js applyStripeSubscription) and an account's deletion. The
// rule is utils/priceNumbers.js runAfterEvent; the admin overview reads them (domain/admin.js
// findPriceNumbers).
import { endSubscriptionRunInDB, findSubscriptionRun, saveSubscriptionRunInDB } from '../../domain/subscriptionRuns.js';
import { runAfterEvent } from '../../utils/priceNumbers.js';

const fromSeconds = (seconds) => (Number.isFinite(seconds) ? new Date(seconds * 1000) : null);

/**
 * Record what an event says of subscription `sub` (Stripe's) on account `userId`: `state` is
 * subscriptionStateFrom's view of it. Its start is Stripe's (never after now: Stripe's clock may
 * run ahead), its end Stripe's `ended_at` when it gives one. -> the record, or null
 */
export async function recordSubscriptionRun(userId, sub, state, { deleted = false, now = new Date() } = {}) {
  if (!sub?.id || !state) return null;
  const run = await findSubscriptionRun(sub.id);
  const started = fromSeconds(sub.start_date) ?? fromSeconds(sub.created);
  const startedAt = run?.startedAt ?? (started && started < now ? started : now);
  const stripeEnd = fromSeconds(sub.ended_at);
  const fields = runAfterEvent(run, state, { deleted, now, endedAt: stripeEnd && stripeEnd >= startedAt ? stripeEnd : null });
  if (!fields) return null;
  return saveSubscriptionRunInDB({ stripeSubscriptionId: sub.id, userId, startedAt }, fields);
}

/** A subscription ended with its account (or its account was gone already): its record ends. */
export const endSubscriptionRun = (stripeSubscriptionId, endedAt = new Date()) =>
  stripeSubscriptionId ? endSubscriptionRunInDB(stripeSubscriptionId, endedAt) : null;
