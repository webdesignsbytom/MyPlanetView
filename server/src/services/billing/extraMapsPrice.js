// An account's extra maps at the price set for the plan it's on (utils/plans.js extraMapsPlan;
// docs/API.md "Extra maps"). A membership, a gift or a reward starting or ending changes that plan
// outside Stripe, so the extra maps' line is put right, from the next bill (31 Dec 2026, the bug
// hunt: a free First Class paid Economy's price for an extra map, and kept it after).
import { findExtraMapPayersWithPlanChangesInDB, findGrantsInForce, findSubscription } from '../../domain/billing.js';
import { extraMapPriceId, paymentsEnabled, priceKind, stripeClient } from './stripe.js';
import { hasLiveSubscription } from '../../utils/stripeState.js';
import { extraMapsPlan } from '../../utils/plans.js';
import { DAY_MS } from '../../utils/time.js';

/** A subscription's lines as Stripe has them now: its plan's and its extra maps'. */
export async function remoteLines(stripe, subscriptionId) {
  const remote = await stripe.subscriptions.retrieve(subscriptionId);
  const items = remote.items?.data ?? [];
  const lineOf = (kind) => items.find((item) => priceKind(item.price?.id)?.kind === kind) ?? null;
  return { planItem: lineOf('plan'), extraItem: lineOf('extraMap'), metadata: remote.metadata ?? {} };
}

/** The extra maps' price id for an account whose subscription will be on `plan`. */
export async function extraMapsPriceFor(userId, plan, interval, now = new Date()) {
  return extraMapPriceId(extraMapsPlan(plan, await findGrantsInForce(userId, now), now), interval);
}

/**
 * Puts an account's extra maps at its plan's price, from its next bill (nothing charged or
 * credited for the days between). A paused subscription waits, as every change to one does.
 * -> 'changed', 'same', or null (no live subscription with extra maps)
 */
export async function syncExtraMapsPrice(userId, { now = new Date() } = {}) {
  if (!paymentsEnabled()) return null;
  const sub = await findSubscription(userId);
  if (!hasLiveSubscription(sub) || sub.status === 'paused' || !(sub.extraMaps > 0)) return null;
  const stripe = await stripeClient();
  const { extraItem } = await remoteLines(stripe, sub.stripeSubscriptionId);
  if (!extraItem) return null;
  const price = await extraMapsPriceFor(userId, sub.plan, sub.interval ?? 'MONTH', now);
  if (!price || extraItem.price?.id === price) return 'same';
  await stripe.subscriptions.update(sub.stripeSubscriptionId, {
    items: [{ id: extraItem.id, price, quantity: extraItem.quantity }],
    proration_behavior: 'none',
  });
  return 'changed';
}

/**
 * The daily clean-up's part: every account paying for extra maps whose free plan began or ended
 * in the last two days (one missed day caught the next), put right. -> how many changed
 */
export async function syncRecentPlanChanges({ now = new Date(), budgetMs = 15000 } = {}) {
  if (!paymentsEnabled()) return { count: 0 };
  const started = Date.now();
  const userIds = await findExtraMapPayersWithPlanChangesInDB({ since: new Date(now.getTime() - 2 * DAY_MS), now });
  let count = 0;
  for (const userId of userIds) {
    if (Date.now() - started > budgetMs) break;
    try {
      if ((await syncExtraMapsPrice(userId, { now })) === 'changed') count++;
    } catch (err) {
      // One account's failure stops no other; the two-day look back tries it again tomorrow
      console.error('[billing] extra maps price change failed (tried again tomorrow):', err?.message);
    }
  }
  return { count };
}
