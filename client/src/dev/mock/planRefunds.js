// Mock mode only: "Cancel and refund" (docs/API.md "Refunds"; the server's utils/planRefunds.js and
// services/billing/planRefunds.js). A subscription's first charge is noted on it (`chargedAt`, the
// server's SubscriptionRun) and the account's first one in `db.firstCharges`; the offer runs for
// REFUND_DAYS from the account's first charge, while that subscription is active, once per account.
// There's no card here, so only the account's once counts.
import { getDb } from './store';
import { REFUND_DAYS } from '@/utils/plans/billing';
import { DAY_MS } from '@/utils/functions/time';

const refunds = () => (getDb().planRefunds ??= []);
const firstCharges = () => (getDb().firstCharges ??= {});

/** An active subscription is charged: noted on it once, and as the account's first if it is. */
export function noteCharged(userId, sub, now = new Date()) {
  if (!sub || sub.status !== 'active') return;
  sub.chargedAt ??= now.toISOString();
  firstCharges()[userId] ??= sub.chargedAt;
}

/** A fresh start from the mock panel: the account's first charge and refund forgotten. */
export function forgetCharges(userId) {
  delete firstCharges()[userId];
  getDb().planRefunds = refunds().filter((r) => r.userId !== userId);
}

export const hasRefund = (userId) => refunds().some((r) => r.userId === userId);

/** Whether the account was ever charged (a friend who paid counts as joined). */
export const wasCharged = (userId) => Boolean(firstCharges()[userId]);

/** GET /billing's `refund`: `{ until }`, or null. */
export function refundOfferOf(userId, sub, now = new Date()) {
  if (sub?.status !== 'active' || !sub.chargedAt || hasRefund(userId)) return null;
  if (firstCharges()[userId] !== sub.chargedAt) return null;
  const until = new Date(new Date(sub.chargedAt).getTime() + REFUND_DAYS * DAY_MS);
  return now < until ? { until: until.toISOString() } : null;
}

/** The refund made: recorded once. */
export function recordRefund(userId, { amount, currency }, now = new Date()) {
  refunds().push({ userId, amount, currency, refundedAt: now.toISOString() });
}

/** A member's friends still in their first payment's 14 days, with no month given yet nor a refund. */
export function friendsWaiting(friendIds, rewardedIds, now = new Date()) {
  const since = now.getTime() - REFUND_DAYS * DAY_MS;
  return friendIds.filter((id) => {
    const at = firstCharges()[id];
    return at && new Date(at).getTime() > since && !rewardedIds.has(id) && !hasRefund(id);
  }).length;
}
