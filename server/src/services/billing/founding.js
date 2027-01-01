// The founding members' price (docs/API.md "Founding members' price"; job 14): which price an
// account's next plan is at (claiming a place for it), the places left (counted afresh for an
// account, and kept a minute for the public pages), and what Stripe's news about a subscription
// means for a place. The rules are pure (utils/foundingPlaces.js) and the rows are
// domain/foundingPlaces.js's. Only syncFoundingPlaceFromStripe knows Stripe: another payment
// provider (PayPal) would claim the same way and send its own news through
// applyFoundingChangeInDB as the same facts.
import { DEFAULT_CURRENCY, FOUNDING_PLACES, currencyOf, foundingPricesView } from '../../utils/constants/plans.js';
import { FOUNDING_COUNT_KEPT_SECONDS, checkoutHoldUntil, foundingApplies, foundingStanding, placesLeft } from '../../utils/foundingPlaces.js';
import { isEndedStatus, stripeIdOf } from '../../utils/stripeState.js';
import { applyFoundingChangeInDB, claimFoundingPlaceInDB, countTakenPlaces, findFoundingPlace } from '../../domain/foundingPlaces.js';
import { foundingPricesSet, priceKind } from './stripe.js';

// The public count is kept this long by each server instance (a minute since 26 Dec 2026, the
// user: places taken or given back show soon); a claim or change on the same instance forgets
// it at once
const KEPT_MS = FOUNDING_COUNT_KEPT_SECONDS * 1000;
let kept = null;

/** Is the offer on: payments, and all four founding prices, set up? */
export const foundingOfferOn = () => foundingPricesSet();

/** Places left at `now`, counted afresh. */
export const countPlacesLeft = async (now = new Date()) => placesLeft(await countTakenPlaces(now));

/** Places left as the public pages show them: counted, then kept a minute. */
export async function keptPlacesLeft(now = new Date()) {
  if (kept && now.getTime() - kept.at < KEPT_MS) return kept.left;
  const left = await countPlacesLeft(now);
  kept = { left, at: now.getTime() };
  return left;
}

/** This instance's kept count is stale: a place was claimed, paid, ended or given back. */
export const forgetPlacesLeft = () => {
  kept = null;
};

/**
 * GET /billing/founding (anyone): `{ places, left, currency, prices }`, or null while the offer's
 * off; `prices` in `currency` (docs/API.md "Prices in your currency").
 */
export async function publicFoundingView(now = new Date(), currency = DEFAULT_CURRENCY) {
  if (!foundingOfferOn()) return null;
  const code = currencyOf(currency) ?? DEFAULT_CURRENCY;
  return { places: FOUNDING_PLACES, left: await keptPlacesLeft(now), currency: code, prices: foundingPricesView(code) };
}

/**
 * GET /billing's `founding`, for the account: the offer (`places`, `left`, counted afresh,
 * `prices` in the account's `currency`), its place's `standing` ('MEMBER', 'HELD', 'LOST' or null), `since` (its first
 * founding payment), and `applies` (its next plan is at the founding price). Null while the
 * offer's off.
 */
export async function accountFoundingView(userId, now = new Date(), currency = DEFAULT_CURRENCY) {
  if (!foundingOfferOn()) return null;
  const [place, left] = await Promise.all([findFoundingPlace(userId), countPlacesLeft(now)]);
  return {
    places: FOUNDING_PLACES,
    left,
    standing: foundingStanding(place, now),
    since: place?.paidAt ?? null,
    applies: foundingApplies(place, left, now),
    prices: foundingPricesView(currency),
  };
}

/** Does the account's place give it the founding price now (a member's, or one held)? */
export async function hasFoundingPrice(userId, now = new Date()) {
  if (!foundingOfferOn()) return false;
  const standing = foundingStanding(await findFoundingPlace(userId), now);
  return standing === 'MEMBER' || standing === 'HELD';
}

/**
 * Is the account's next plan (a Checkout, a trial, a change of plan) at the founding price? Its
 * own place says yes, and one is claimed for it while places are left: held until `holdUntil`
 * (a Checkout's hour by default), after which the subscription's own news holds or pays it, or
 * the hold lapses and the place goes back. A place it lost never comes back. -> true for the
 * founding price
 */
export async function claimFoundingPrice(userId, { holdUntil = null, now = new Date() } = {}) {
  if (!foundingOfferOn()) return false;
  const place = await claimFoundingPlaceInDB({ userId, holdUntil: holdUntil ?? checkoutHoldUntil(now), now });
  forgetPlacesLeft();
  return Boolean(place);
}

/** Is a Stripe subscription's plan line on a founding price? */
export const onFoundingPrice = (sub) =>
  (sub?.items?.data ?? []).some((item) => {
    const kind = priceKind(stripeIdOf(item.price));
    return kind?.kind === 'plan' && kind.founding === true;
  });

/**
 * What a Stripe subscription, as it is now, means for the account's place (subscriptions.js
 * applyStripeSubscription, after its state is saved): on a founding price or not, paid (Stripe's
 * `active`: a payment taken), ended (`deleted`, or an ended status). `state` is
 * subscriptionStateFrom's view of it. -> `{ action, place, overflow }`
 */
export async function syncFoundingPlaceFromStripe(userId, sub, state, { deleted = false, now = new Date() } = {}) {
  const facts = {
    founding: onFoundingPrice(sub),
    paid: state?.status === 'active',
    ended: deleted || isEndedStatus(state?.status),
    periodEnd: state?.currentPeriodEnd ?? null,
    ref: sub?.id ?? null,
  };
  // Neither on the founding price nor ended: nothing a place could change for
  if (!facts.founding && !facts.ended) return { action: null, place: null, overflow: false };
  const result = await applyFoundingChangeInDB({ userId, facts, now });
  if (result.action) forgetPlacesLeft();
  return result;
}
