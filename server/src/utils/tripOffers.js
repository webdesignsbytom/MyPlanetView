// Sending a trip to someone who was there (docs/API.md "Sending a trip"): the pure rules. The
// client copies TRIP_OFFER_STATES and offerState for mock mode (client/src/utils/trips/tripOffers.js).
import { cleanPersonName } from './moments.js';

// How long an emailed link works
export const TRIP_OFFER_DAYS = 30;
// The offers a trip can have waiting at once (counted with the trip's row locked)
export const TRIP_OFFERS_PENDING_MAX = 20;

// What the sender sees: waiting, accepted, or not accepted (declined, or the link ran out:
// declining is never told apart, so saying no is quiet)
export const TRIP_OFFER_STATES = { waiting: 'WAITING', accepted: 'ACCEPTED', notAccepted: 'NOT_ACCEPTED' };

/** An offer's state for the sender (`{ status, expiresAt }`, at `now`). */
export function offerState(offer, now = new Date()) {
  if (offer.status === 'ACCEPTED') return TRIP_OFFER_STATES.accepted;
  if (offer.status === 'PENDING' && new Date(offer.expiresAt) > now) return TRIP_OFFER_STATES.waiting;
  return TRIP_OFFER_STATES.notAccepted;
}

/** Whether an offer can still be accepted or declined at `now`. */
export const isOfferOpen = (offer, now = new Date()) => offerState(offer, now) === TRIP_OFFER_STATES.waiting;

/**
 * The name it's sent to, from a request body: cleaned as a moment's people are (one plain line,
 * at most 60 characters). -> `{ ok: true, value: name or null }`, or `{ ok: false }` for anything
 * but text, null or nothing.
 */
export function parseOfferName(input) {
  if (input === undefined || input === null) return { ok: true, value: null };
  if (typeof input !== 'string') return { ok: false };
  return { ok: true, value: cleanPersonName(input) || null };
}

/**
 * Whether the signed-in person may take an open offer: its address must be theirs, verified.
 * -> 'ok' | 'wrongEmail'
 */
export function offerTaker(offer, user) {
  const same = Boolean(user?.email) && String(user.email).toLowerCase() === offer.email;
  return same && user.emailVerified === true ? 'ok' : 'wrongEmail';
}
