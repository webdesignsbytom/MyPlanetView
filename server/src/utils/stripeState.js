// What a Stripe subscription means for the Subscription row (docs/API.md, "Plans and
// billing"). Pure: `priceKind(priceId)` (services/billing/stripe.js) says what each
// line is, so the env-configured price ids stay out of here.
import { currencyOf } from './constants/plans.js';

// Statuses whose subscription still exists in Stripe: an account with one changes it
// (change-plan, extra-maps) rather than starting another
export const ENDED_STATUSES = Object.freeze(['canceled', 'incomplete_expired']);

/** Does this Subscription row hold a subscription that hasn't ended? */
export const hasLiveSubscription = (row) =>
  Boolean(row?.stripeSubscriptionId && row.status && !ENDED_STATUSES.includes(row.status));

export const isEndedStatus = (status) => ENDED_STATUSES.includes(status);

/**
 * Is this Stripe subscription still set to renew: not ended, with neither `cancel_at_period_end`
 * nor a `cancel_at` date (a member's own cancel, from the portal, sets one)? What a deactivation
 * stops (services/billing/deactivationRenewal.js); one already set to end is the member's to keep.
 */
export const renewsInStripe = (sub) =>
  Boolean(sub && typeof sub.status === 'string' && !isEndedStatus(sub.status) && !sub.cancel_at_period_end && !sub.cancel_at);

/**
 * The first of a customer's subscriptions as Stripe lists them (`subscriptions.list`'s `data`)
 * that hasn't ended, or null: one already paid for whose news hasn't arrived yet (26 Dec 2026).
 */
export const liveStripeSubscription = (subs) =>
  (Array.isArray(subs) ? subs : []).find((sub) => typeof sub?.id === 'string' && typeof sub.status === 'string' && !isEndedStatus(sub.status)) ?? null;

const idOf = (value) => (typeof value === 'string' ? value : value?.id ?? null);
const seconds = (value) => (Number.isFinite(value) ? new Date(value * 1000) : null);

/**
 * The row's fields from a Stripe subscription object: the plan line's plan and interval
 * (FREE when there's none), the extra-map line's quantity, status, period end and the
 * cancel flag. Since API 2025-03-31 the period end is on each item; the latest is used.
 * `deleted` (customer.subscription.deleted): plan FREE, no extra maps, status canceled.
 */
export function subscriptionStateFrom(sub, priceKind, { deleted = false } = {}) {
  let plan = 'FREE';
  let interval = null;
  let extraMaps = 0;
  let periodEnd = Number.isFinite(sub?.current_period_end) ? sub.current_period_end : null;
  for (const item of sub?.items?.data ?? []) {
    const kind = priceKind(idOf(item.price));
    if (!kind) continue;
    if (kind.kind === 'plan') {
      plan = kind.plan;
      interval = kind.interval;
    } else {
      extraMaps += Math.max(0, Number(item.quantity) || 0);
      interval ??= kind.interval;
    }
    if (Number.isFinite(item.current_period_end)) periodEnd = Math.max(periodEnd ?? 0, item.current_period_end);
  }
  // The currency it's billed in, kept lower case as Stripe writes it (docs/API.md "Prices in your
  // currency"); left as recorded when Stripe's object doesn't say, never cleared
  const currency = currencyOf(sub?.currency)?.toLowerCase() ?? null;
  const base = { stripeSubscriptionId: sub.id, interval, currentPeriodEnd: seconds(periodEnd), ...(currency ? { currency } : {}) };
  if (deleted) return { ...base, plan: 'FREE', extraMaps: 0, status: 'canceled', cancelAtPeriodEnd: false };
  return {
    ...base,
    plan,
    extraMaps,
    // A pause (Stripe's `pause_collection`: its billing page offered "Pause plan") leaves Stripe's
    // status `active` while nothing is charged: recorded as `paused`, so the plan isn't in force
    // until it's resumed (28 Dec 2026, the user's decision: no storage for no money)
    status: sub.pause_collection ? 'paused' : typeof sub.status === 'string' ? sub.status : null,
    // The portal may set a cancel date instead of the flag
    cancelAtPeriodEnd: Boolean(sub.cancel_at_period_end || sub.cancel_at),
  };
}

/**
 * Should an event about subscription `sub` be applied to this row? Not when the row's
 * current subscription is another live one and this one has ended (a late event about
 * an old subscription), nor when this subscription was already recorded as canceled
 * (Stripe can't revive one, so a late update can't undo it).
 */
export function shouldApplySubscriptionEvent(row, sub, { deleted = false } = {}) {
  if (!row) return true;
  const sameSubscription = row.stripeSubscriptionId === sub.id;
  if (!sameSubscription && hasLiveSubscription(row) && (deleted || isEndedStatus(sub.status))) return false;
  if (sameSubscription && row.status === 'canceled' && !deleted) return false;
  return true;
}

/**
 * Is `sub` a second live subscription for an account whose row already tracks another live
 * one? (Two Checkouts completed at once.) Never for the tracked one, an ended one, or one
 * the row hasn't got a live subscription beside.
 */
export function isDuplicateSubscription(row, sub, { deleted = false } = {}) {
  if (!row?.stripeSubscriptionId || row.stripeSubscriptionId === sub?.id) return false;
  return hasLiveSubscription(row) && !deleted && !isEndedStatus(sub?.status);
}

/**
 * The payment intents that paid an invoice (Stripe's `payments`, expanded, since 2025; else the
 * older `payment_intent`), or none when nothing was paid: what a refund of it goes through.
 */
export function invoicePaymentIntentIds(invoice) {
  if (invoice?.status !== 'paid' || !(Number(invoice.amount_paid) > 0)) return [];
  const intents = (Array.isArray(invoice.payments?.data) ? invoice.payments.data : [])
    .map((p) => idOf(p?.payment?.payment_intent))
    .concat(idOf(invoice.payment_intent))
    .filter((id) => typeof id === 'string' && id);
  return [...new Set(intents)];
}

export { idOf as stripeIdOf };
