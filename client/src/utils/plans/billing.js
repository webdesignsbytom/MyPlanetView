// What the plan screens need to say about an account's billing (GET /api/billing,
// docs/API.md "Plans and billing"), and the new map waiting for an extra-map payment.
import { PAID_PLAN_IDS, formatPence, planOf } from '@/utils/constants/plans';
import { foundingPrice, hasFoundingPrice } from '@/utils/plans/foundingPlaces';
import { dealPrice, dealPricePence } from '@/utils/plans/dealOffers';
import { getStoredItem, removeStoredItem, setStoredItem } from '@/utils/functions/safeStorage';

// A subscription that hasn't ended is changed (change-plan, extra-maps), never bought again
const ENDED_STATUSES = ['canceled', 'incomplete_expired'];
// Days to change your mind after a first payment for a plan or extra maps, with a full
// refund (the user's choice, 16 Nov 2026; the terms' "14 days to change your mind").
// Refunds are made by hand in Stripe's dashboard.
export const REFUND_DAYS = 14;

export const hasSubscription = (billing) => Boolean(billing?.status) && !ENDED_STATUSES.includes(billing.status);

export const INTERVAL_WORDS = { MONTH: 'a month', YEAR: 'a year' };
export const INTERVAL_NAMES = { MONTH: 'monthly', YEAR: 'yearly' };

/** "£5.99 a month" */
export const priceText = (pence, interval) => `${formatPence(pence)} ${INTERVAL_WORDS[interval] || ''}`.trim();

const COUNT_WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven'];

/**
 * What paying yearly saves, in whole months of the monthly price: "about four months free" for
 * £5.99 a month or £47.99 a year (3.99 months), "about two months free" for an extra map's £3.99
 * or £39. Null when a year saves less than half a month, or the prices aren't known.
 */
export function monthsFreeWords(prices) {
  const month = prices?.MONTH;
  const year = prices?.YEAR;
  if (!(month > 0) || !(year > 0)) return null;
  const months = Math.round((month * 12 - year) / month);
  if (months < 1 || months > 11) return null;
  return `about ${COUNT_WORDS[months]} month${months === 1 ? '' : 's'} free`;
}

/** A plan's price, from the server's prices when it sent them, else the constants. */
export const planPrice = (billing, planId, interval) => billing?.prices?.plans?.[planId]?.[interval] ?? planOf(planId).price[interval];

/**
 * The price the account's next plan is at (a Checkout, a trial, a change of plan): the founding
 * members' price while GET /billing's `founding.applies` (docs/API.md "Founding members'
 * price"), else a special offer's while one runs (`deal`, JOBS.md job 22; the server never sends
 * one with a subscription), else the usual one.
 */
export const choicePrice = (billing, planId, interval) =>
  (billing?.founding?.applies && foundingPrice(billing.founding, planId, interval)) ||
  (billing?.deal && dealPrice(billing.deal, planId, interval)) ||
  planPrice(billing, planId, interval);

/** Is a special offer what the account's next plan is priced at (not the founding price)? */
export const dealApplies = (billing) => Boolean(billing?.deal) && !billing?.founding?.applies;

/**
 * What a year saves on the paid plans at the prices the account would pay ("about four months
 * free"), when every paid plan saves the same; else null.
 */
export function plansMonthsFreeWords(billing) {
  const words = PAID_PLAN_IDS.map((planId) => monthsFreeWords({ MONTH: choicePrice(billing, planId, 'MONTH'), YEAR: choicePrice(billing, planId, 'YEAR') }));
  return words.every((each) => each === words[0]) ? words[0] : null;
}

/**
 * The price the account pays for its plan now: a founding member's (or a founding trial's), else
 * a special offer's it took (GET /billing's `dealKept`, JOBS.md job 22), else the usual one.
 */
export const currentPrice = (billing, interval = billing?.interval || 'MONTH') =>
  (hasFoundingPrice(billing?.founding) && foundingPrice(billing.founding, billing.plan, interval)) ||
  (billing?.dealKept && dealPricePence(billing.plan, interval, billing.dealKept.percentOff)) ||
  planPrice(billing, billing?.plan, interval);

/** What one extra map costs on the account's plan. */
export const extraMapPrice = (billing, interval) =>
  billing?.prices?.extraMap?.[billing?.plan]?.[interval] ?? planOf(billing?.plan).extraMap[interval];

/** "An extra map is £3.99 a month or £39 a year." for the account's plan. */
export const extraMapSentence = (billing) =>
  `An extra map is ${priceText(extraMapPrice(billing, 'MONTH'), 'MONTH')} or ${priceText(extraMapPrice(billing, 'YEAR'), 'YEAR')}.`;

/** A change-plan or extra-maps answer: the new billing state, else null (a URL to go to instead). */
export const billingFrom = (answer) => answer?.billing ?? null;

// The words on a Pricing card's button. Signed out, each starts a map; signed in, each
// goes to the account page: the plan the account is on says "Your plan", one below it
// "Move to …", the rest "Choose …" (and every card "Choose …" until the plan is known).
export function planCardLabel({ planId, signedIn, currentPlan = null }) {
  const plan = planOf(planId);
  const free = plan.price.MONTH === 0;
  if (!signedIn) return free ? 'Start your map' : `Start with ${plan.name}`;
  if (!currentPlan) return `Choose ${plan.name}`;
  if (planOf(currentPlan).id === plan.id) return 'Your plan';
  return plan.rank < planOf(currentPlan).rank ? `Move to ${plan.name}` : `Choose ${plan.name}`;
}

/** Off to Stripe (Checkout or the portal), or, in mock mode, straight back to the account page. */
export function goToUrl(url) {
  window.location.assign(url);
}

// A new map someone was making when the 402 came, kept while they pay on Stripe's
// checkout, so the account page can make it once they're back (an hour at most)
const PENDING_MAP_KEY = 'mpv:pendingNewMap';
const PENDING_MAP_MAX_AGE_MS = 60 * 60 * 1000;

export function savePendingMap(userId, body) {
  setStoredItem(PENDING_MAP_KEY, JSON.stringify({ userId, body, savedAt: Date.now() }), 'sessionStorage');
}

/** The pending new map's body for this user, or null. */
export function readPendingMap(userId) {
  try {
    const saved = JSON.parse(getStoredItem(PENDING_MAP_KEY, 'sessionStorage') || 'null');
    if (!saved || saved.userId !== userId || Date.now() - saved.savedAt > PENDING_MAP_MAX_AGE_MS) return null;
    return saved.body && typeof saved.body.name === 'string' ? saved.body : null;
  } catch {
    return null;
  }
}

export const forgetPendingMap = () => removeStoredItem(PENDING_MAP_KEY, 'sessionStorage');
