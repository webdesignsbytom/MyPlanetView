// One free trial per card (docs/API.md "Free trials"; 26 Dec 2026, the user's wish: a new email
// with the same card gets no second free trial). The rules; services/billing/trialCards.js reads
// their inputs from Stripe and the database. The client's mock copies the notice's window
// (src/dev/mock/trialCards.js).
import crypto from 'node:crypto';
import { HOUR_MS } from './time.js';

// How long the account's pages say a trial was refused: the page Checkout comes back to, and the
// account page, for the rest of the day
export const TRIAL_REFUSAL_SHOWN_HOURS = 24;

// The subscription metadata a Checkout with free days carries (controllers/billing.js createCheckout):
// only those are checked, never a paying member's move to First Class in a trial of its own
export const FREE_DAYS_METADATA = 'freeDays';

/** A subscription a Checkout started with free days (a trial or a promo code's free months). */
export const startedWithFreeDays = (sub) => sub?.metadata?.[FREE_DAYS_METADATA] === '1';

/**
 * Stripe's fingerprint of the card a payment method holds: the same every time that card is given,
 * whatever account gives it (a bank account's for a debit). -> string, or null when it has none
 * (Stripe's Link, for one, keeps the card to itself)
 */
export function paymentMethodFingerprint(paymentMethod) {
  if (!paymentMethod || typeof paymentMethod !== 'object') return null;
  const own = typeof paymentMethod.type === 'string' ? paymentMethod[paymentMethod.type] : null;
  const fingerprint = paymentMethod.card?.fingerprint ?? own?.fingerprint;
  return typeof fingerprint === 'string' && fingerprint ? fingerprint : null;
}

/** What's kept of a fingerprint: a SHA-256 in hex, never the fingerprint itself; null without one. */
export const cardHashOf = (fingerprint) =>
  typeof fingerprint === 'string' && fingerprint ? crypto.createHash('sha256').update(`trial-card:${fingerprint}`).digest('hex') : null;

/**
 * Has the card had free days on another account? `earlier`: `[{ userId, refusedAt }]`, the card's
 * other free-days subscriptions. One refused gave none; one whose account has since been deleted
 * (`userId` null) still counts, so deleting an account never frees its card.
 */
export const cardHadFreeDaysElsewhere = (earlier, userId) =>
  (Array.isArray(earlier) ? earlier : []).some((row) => !row?.refusedAt && row?.userId !== userId);

/**
 * The pages' notice (GET /billing, GET /billing/trial): `{ at }` while the account's latest
 * free-days subscription was refused within the day, else null. A later one that went through
 * is the latest, so the notice goes; so does a live subscription paid for since
 * (`hasSubscription`), which has no free days to record.
 */
export function trialRefusalView(latest, now = new Date(), { hasSubscription = false } = {}) {
  if (hasSubscription) return null;
  const at = latest?.refusedAt ? new Date(latest.refusedAt) : null;
  if (!at || Number.isNaN(at.getTime())) return null;
  const age = now.getTime() - at.getTime();
  return age >= 0 && age <= TRIAL_REFUSAL_SHOWN_HOURS * HOUR_MS ? { at: at.toISOString() } : null;
}
