// The founding members' price (docs/API.md "Founding members' price"; job 14, 7 Dec 2026, the
// user: "can the system automatically count the first 500 people?"): the first FOUNDING_PLACES
// paying members get Business or First Class a quarter off, kept for as long as they keep
// paying. Cancel and come back later, and it's the usual price. The server counts the places.
//
// Pure: callers load an account's place (a `FoundingPlace` row) and the count; this decides.
// Not tied to Stripe: a payment provider's news about a subscription is turned into
// `{ founding, paid, ended, periodEnd, ref }` first (services/billing/founding.js does Stripe's;
// PayPal's would do the same). The client keeps a copy (utils/plans/foundingPlaces.js),
// compared by a test.
import { FOUNDING_PLACES } from './constants/plans.js';
import { MINUTE_MS } from './time.js';

// A Checkout on the founding price expires after this, and its place is held a little longer,
// so a payment made in its last minute still finds the place
export const FOUNDING_CHECKOUT_MINUTES = 60;
export const FOUNDING_HOLD_SLACK_MINUTES = 10;
// The public count of places left is kept this long (each server instance, and the browser), so
// a place taken, or one given back when a Checkout lapses, shows within a minute (26 Dec 2026, the
// user: it was kept an hour)
export const FOUNDING_COUNT_KEPT_SECONDS = 60;
// A subscription on the founding price that hasn't paid yet (a free trial, or a first payment
// the provider is still trying to take) holds its place until its period ends, and this long
// after while the payment is retried
export const FOUNDING_RETRY_DAYS = 30;

const DAY_MS = 24 * 60 * MINUTE_MS;
const time = (value) => (value instanceof Date ? value.getTime() : new Date(value).getTime());

/** Does a place count among the FOUNDING_PLACES: paid for (for good), or held and not lapsed? */
export const placeCounts = (place, now = new Date()) =>
  Boolean(place) && (Boolean(place.paidAt) || (place.holdUntil != null && time(place.holdUntil) > time(now)));

/** Places left, from the places counted: never below 0. */
export const placesLeft = (taken) => Math.max(0, FOUNDING_PLACES - Math.max(0, Math.floor(Number(taken) || 0)));

/**
 * What an account's place means for it: 'MEMBER' (paid, its subscription living), 'HELD' (a
 * Checkout or trial not paid yet), 'LOST' (its subscription ended after paying: never again), or
 * null (none, or a hold that lapsed: a Checkout never finished).
 */
export function foundingStanding(place, now = new Date()) {
  if (!place) return null;
  if (place.endedAt) return 'LOST';
  if (place.paidAt) return 'MEMBER';
  return placeCounts(place, now) ? 'HELD' : null;
}

/** Does the account's place give it the founding price now (a member's, or one held)? */
export const placeIsLive = (place, now = new Date()) => ['MEMBER', 'HELD'].includes(foundingStanding(place, now));

/**
 * Does the account get the founding price on the plan it chooses next (a Checkout, a trial, a
 * change of plan)? With a live place, yes; a lost one, never; none, only while `left` > 0.
 */
export function foundingApplies(place, left, now = new Date()) {
  const standing = foundingStanding(place, now);
  if (standing === 'MEMBER' || standing === 'HELD') return true;
  if (standing === 'LOST') return false;
  return left > 0;
}

/** Until when a Checkout started at `now` holds its place. */
export const checkoutHoldUntil = (now = new Date()) =>
  new Date(time(now) + (FOUNDING_CHECKOUT_MINUTES + FOUNDING_HOLD_SLACK_MINUTES) * MINUTE_MS);

/** When a Checkout started at `now` on the founding price expires (the provider's own expiry). */
export const checkoutExpiresAt = (now = new Date()) => new Date(time(now) + FOUNDING_CHECKOUT_MINUTES * MINUTE_MS);

/**
 * What a subscription's news does to the account's place. `facts`: `founding` (its plan line is
 * on the founding price), `paid` (a payment has been taken: Stripe's `active`), `ended` (it's
 * over), `periodEnd` (when its period, or its trial, ends) and `ref` (its id).
 * - Ended: only the place's own subscription ends it. Paid for, it `end`s: still counted, so the
 *   first 250 are 250 who paid, but its price is gone for good. Never paid (a trial cancelled,
 *   a first payment that failed), it's `release`d: the place goes back.
 * - On the founding price and paid: `pay` (counted for good from then).
 * - On the founding price, not paid yet: `hold` until the period ends and FOUNDING_RETRY_DAYS.
 *   A member's place is already counted for good, so nothing (a renewal being retried).
 * - Anything else changes nothing: a member who moves to extra maps alone keeps the place, and
 *   the price on a later plan, while the subscription lives.
 * -> `{ action: 'end' | 'release' | 'pay' | 'hold' | null, holdUntil? }`
 */
export function placeChangeFor(place, facts, now = new Date()) {
  if (facts?.ended) {
    if (!place || !facts.ref || place.subscriptionRef !== facts.ref) return { action: null };
    if (place.paidAt) return { action: place.endedAt ? null : 'end' };
    return { action: 'release' };
  }
  if (!facts?.founding || place?.endedAt) return { action: null };
  if (facts.paid) return { action: 'pay' };
  if (place?.paidAt) return { action: null };
  const from = Math.max(time(now), facts.periodEnd ? time(facts.periodEnd) : 0);
  return { action: 'hold', holdUntil: new Date(from + FOUNDING_RETRY_DAYS * DAY_MS) };
}
