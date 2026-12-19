// Mock mode only. The founding members' price (docs/API.md "Founding members' price"): the
// server's places (domain/foundingPlaces.js, services/billing/founding.js) over the store, with
// the rules' client copy (utils/plans/foundingPlaces.js). There's no Stripe: a Checkout's claim is
// followed at once by what its subscription means (a payment, or a trial's hold). There's no
// hour's keeping of the public count either: it's counted on every request.
// Other people's places are a number, `db.foundingTaken` (the seed's 137); a test sets it in this
// browser instead with localStorage `mpv:mockFoundingTaken` (the e2e fixtures' `foundingTaken`).
import { DEFAULT_CURRENCY, FOUNDING_PLACES, currencyOf, foundingPricesView } from '@/utils/constants/plans';
import { checkoutHoldUntil, foundingApplies, foundingStanding, placeChangeFor, placeCounts, placesLeft } from '@/utils/plans/foundingPlaces';
import { getStoredItem } from '@/utils/functions/safeStorage';
import { getDb, newId } from './store';

export const MOCK_FOUNDING_TAKEN_KEY = 'mpv:mockFoundingTaken';

const places = () => getDb().foundingPlaces || (getDb().foundingPlaces = []);

// Other people's places: this browser's number for tests, else the store's
function othersTaken() {
  const stored = Number(getStoredItem(MOCK_FOUNDING_TAKEN_KEY));
  if (getStoredItem(MOCK_FOUNDING_TAKEN_KEY) !== null && Number.isInteger(stored) && stored >= 0) return Math.min(stored, FOUNDING_PLACES);
  return Number.isInteger(getDb().foundingTaken) ? getDb().foundingTaken : 0;
}

/** How many places are taken at `now`: other people's and the store's accounts'. */
export const takenPlaces = (now = new Date()) => othersTaken() + places().filter((p) => placeCounts(p, now)).length;

/** An account's place, or null. */
export const placeOf = (userId) => places().find((p) => p.userId === userId) || null;

/** As the server's claimFoundingPlaceInDB: the account's own place, or a new one while any are left. -> the place or null */
export function claimPlace(userId, now = new Date()) {
  const holdUntil = checkoutHoldUntil(now).toISOString();
  const own = placeOf(userId);
  if (own?.endedAt) return null;
  if (placeCounts(own, now)) {
    if (!own.paidAt && new Date(own.holdUntil) < new Date(holdUntil)) own.holdUntil = holdUntil;
    return own;
  }
  if (takenPlaces(now) >= FOUNDING_PLACES) return null;
  const fresh = { holdUntil, claimedAt: now.toISOString(), subscriptionRef: null };
  if (own) return Object.assign(own, fresh);
  const place = { id: newId(), userId, paidAt: null, endedAt: null, ...fresh };
  places().push(place);
  return place;
}

/** The mock subscription's id, as Stripe's would be. */
export const subscriptionRef = (userId) => `sub_mock_${userId}`;

/**
 * What the account's mock subscription means for its place now, as the server's webhook
 * (syncFoundingPlaceFromStripe, applyFoundingChangeInDB): `sub.founding` its plan line on the
 * founding price; `ended` when it's gone. -> the action, or null
 */
export function syncPlace(userId, sub, { ended = false, now = new Date() } = {}) {
  const facts = {
    founding: Boolean(sub?.founding),
    paid: sub?.status === 'active',
    ended,
    periodEnd: sub?.currentPeriodEnd ?? null,
    ref: subscriptionRef(userId),
  };
  if (!facts.founding && !facts.ended) return null;
  const place = placeOf(userId);
  const { action, holdUntil } = placeChangeFor(place, facts, now);
  if (!action) return null;
  if (action === 'release') getDb().foundingPlaces = places().filter((p) => p !== place);
  else if (action === 'end') place.endedAt = now.toISOString();
  else {
    let target = place;
    if (!target) {
      target = { id: newId(), userId, claimedAt: now.toISOString(), paidAt: null, endedAt: null };
      places().push(target);
    }
    if (action === 'pay') Object.assign(target, { paidAt: target.paidAt ?? now.toISOString(), holdUntil: null });
    else target.holdUntil = holdUntil.toISOString();
    target.subscriptionRef = facts.ref;
  }
  return action;
}

/** Forget an account's place (the mock badge's fresh start: the offer can be had again). */
export const dropPlace = (userId) => {
  getDb().foundingPlaces = places().filter((p) => p.userId !== userId);
};

/** GET /billing/founding: `{ places, left, currency, prices }`, `prices` in `currency` (US dollars unless given). */
export const publicFoundingView = (now = new Date(), currency = DEFAULT_CURRENCY) => {
  const code = currencyOf(currency) ?? DEFAULT_CURRENCY;
  return { places: FOUNDING_PLACES, left: placesLeft(takenPlaces(now)), currency: code, prices: foundingPricesView(code) };
};

/** GET /billing's `founding`, for the account, `prices` in its `currency`. */
export function accountFoundingView(userId, now = new Date(), currency = DEFAULT_CURRENCY) {
  const place = placeOf(userId);
  const left = placesLeft(takenPlaces(now));
  return {
    places: FOUNDING_PLACES,
    left,
    standing: foundingStanding(place, now),
    since: place?.paidAt ?? null,
    applies: foundingApplies(place, left, now),
    prices: foundingPricesView(currency),
  };
}

/** Does the account's place give it the founding price now? */
export const hasPlacePrice = (userId, now = new Date()) => ['MEMBER', 'HELD'].includes(foundingStanding(placeOf(userId), now));
