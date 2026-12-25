// Sending a trip to someone who was there (docs/API.md "Sending a trip"). TRIP_OFFER_STATES,
// offerState and TRIP_OFFER_DAYS copy the server's utils/tripOffers.js (mock mode uses them).

export const TRIP_OFFER_DAYS = 30;
export const TRIP_OFFERS_PENDING_MAX = 20;

export const TRIP_OFFER_STATES = { waiting: 'WAITING', accepted: 'ACCEPTED', notAccepted: 'NOT_ACCEPTED' };

/** An offer's state for the sender (`{ status, expiresAt }`, at `now`). */
export function offerState(offer, now = new Date()) {
  if (offer.status === 'ACCEPTED') return TRIP_OFFER_STATES.accepted;
  if (offer.status === 'PENDING' && new Date(offer.expiresAt) > now) return TRIP_OFFER_STATES.waiting;
  return TRIP_OFFER_STATES.notAccepted;
}

// What the sender's list says of each (declining is never told apart from the link running out)
export const OFFER_STATE_WORDS = {
  [TRIP_OFFER_STATES.waiting]: 'Waiting',
  [TRIP_OFFER_STATES.accepted]: 'Saved to their map',
  [TRIP_OFFER_STATES.notAccepted]: 'Not accepted',
};

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

/** The body naming an offer from its page's address: its id (from "Sent to you"), else the emailed token. */
export const offerKeyBody = (key) => (UUID.test(String(key)) ? { id: key } : { token: key });
