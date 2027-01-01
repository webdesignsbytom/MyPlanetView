// What the plan screens need to say about an account's billing (GET /api/billing,
// docs/API.md "Plans and billing"), and the new map waiting for an extra-map payment.
import {
  DEFAULT_CURRENCY,
  PAID_PLAN_IDS,
  currencyOf,
  extraMapPrice as extraMapPriceIn,
  formatPrice,
  planOf,
  planPrice as planPriceIn,
} from '@/utils/constants/plans';
import { foundingPrice, hasFoundingPrice } from '@/utils/plans/foundingPlaces';
import { dealPrice, dealPricePence } from '@/utils/plans/dealOffers';
import { getStoredItem, removeStoredItem, setStoredItem } from '@/utils/functions/safeStorage';
import { visitorCurrency } from '@/utils/plans/currency';
import { HOUR_MS } from '@/utils/functions/time';
import { pluralWord } from '@/utils/functions/plural';

// A subscription that hasn't ended is changed (change-plan, extra-maps), never bought again
const ENDED_STATUSES = ['canceled', 'incomplete_expired'];
// Days to change your mind after a first payment for a plan or extra maps, with a full
// refund (the user's choice, 16 Nov 2026; the terms' "14 days to change your mind").
// "Cancel and refund" on the account page gives it back (28 Dec 2026; docs/API.md "Refunds"): the
// server's utils/planRefunds.js has the same 14.
export const REFUND_DAYS = 14;

export const hasSubscription = (billing) => Boolean(billing?.status) && !ENDED_STATUSES.includes(billing.status);

export const INTERVAL_WORDS = { MONTH: 'a month', YEAR: 'a year' };
export const INTERVAL_NAMES = { MONTH: 'monthly', YEAR: 'yearly' };

/**
 * The currency an account's prices are in (docs/API.md "Prices in your currency"): GET /billing's
 * `currency` (fixed once it's billed, else the one it chose or was shown), else this browser's
 * (its pick, else its guess), else US dollars.
 */
export const billingCurrency = (billing) =>
  currencyOf(billing?.currency) ?? currencyOf(billing?.prices?.currency) ?? visitorCurrency() ?? DEFAULT_CURRENCY;

/**
 * A price the server sent (GET /billing's `prices`, its `founding` or `deal`), when it's in
 * `currency` (or names none): the server's copy of the prices wins over this one. Else undefined.
 */
export const sentPrice = (source, currency, pick) => {
  if (!source) return undefined;
  if (source.currency && currencyOf(source.currency) !== (currencyOf(currency) ?? DEFAULT_CURRENCY)) return undefined;
  const amount = pick(source);
  return Number.isFinite(amount) ? amount : undefined;
};

/** "£5.99 a month", "$7.99 a month" */
export const priceText = (amount, interval, currency) => `${formatPrice(amount, currency)} ${INTERVAL_WORDS[interval] || ''}`.trim();

/**
 * The yearly price first (19 Dec 2026, the user's wish: "The yearly price shown first, as a monthly
 * figure (£4.00 a month, paid yearly)"): every plan choice starts on yearly (the account page,
 * the upgrade dialog), and a yearly price shows as its month, with the year's total beside it.
 */
export const FIRST_INTERVAL = 'YEAR';

/** A yearly price's month, rounded up to the penny so it's never less than it is: 4799 -> 400. */
export const yearlyPerMonth = (yearly) => Math.ceil(yearly / 12);

/** A yearly price's month: "£4.00", "£5.34". */
export const perMonthPrice = (yearly, currency) => formatPrice(yearlyPerMonth(yearly), currency);

/** "£4.00 a month, paid yearly" for £47.99 a year. */
export const yearlyMonthText = (yearly, currency) => `${perMonthPrice(yearly, currency)} a month, paid yearly`;

/**
 * A price on `interval`, a yearly one as its month with the year's total: "£5.99 a month",
 * "£4.00 a month, paid yearly (£47.99 a year)".
 */
export const intervalPriceText = (amount, interval, currency) =>
  interval === 'YEAR' ? `${yearlyMonthText(amount, currency)} (${priceText(amount, 'YEAR', currency)})` : priceText(amount, interval, currency);

const COUNT_WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven'];

/**
 * What paying yearly saves, in whole months of the monthly price: "about four months free" for
 * £5.99 a month or £47.99 a year (3.99 months), "about two months free" for an extra map's £2.99
 * or £29.00. Null when a year saves less than half a month, or the prices aren't known.
 */
export function monthsFreeWords(prices) {
  const month = prices?.MONTH;
  const year = prices?.YEAR;
  if (!(month > 0) || !(year > 0)) return null;
  const months = Math.round((month * 12 - year) / month);
  if (months < 1 || months > 11) return null;
  return `about ${COUNT_WORDS[months]} ${pluralWord(months, 'month')} free`;
}

/** A plan's price in the account's currency, from the price table (the server's own). */
export const planPrice = (billing, planId, interval) => {
  const currency = billingCurrency(billing);
  return sentPrice(billing?.prices, currency, (prices) => prices.plans?.[planId]?.[interval]) ?? planPriceIn(planId, interval, currency);
};

/**
 * The price the account's next plan is at (a Checkout, a trial, a change of plan): the founding
 * members' price while GET /billing's `founding.applies` (docs/API.md "Founding members'
 * price"), else a special offer's while one runs (`deal`, HISTORY.md job 22; the server never sends
 * one with a subscription), else the usual one.
 */
export const choicePrice = (billing, planId, interval) =>
  (billing?.founding?.applies && foundingPrice(billing.founding, planId, interval, billingCurrency(billing))) ||
  (billing?.deal && dealPrice(billing.deal, planId, interval, billingCurrency(billing))) ||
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
 * a special offer's it took (GET /billing's `dealKept`, HISTORY.md job 22), else the usual one.
 */
export const currentPrice = (billing, interval = billing?.interval || 'MONTH') =>
  (hasFoundingPrice(billing?.founding) && foundingPrice(billing.founding, billing.plan, interval, billingCurrency(billing))) ||
  (billing?.dealKept && dealPricePence(billing.plan, interval, billing.dealKept.percentOff, billingCurrency(billing))) ||
  planPrice(billing, billing?.plan, interval);

/** What one extra map costs on the account's plan, in its currency. */
export const extraMapPrice = (billing, interval) => {
  const currency = billingCurrency(billing);
  const plan = planOf(billing?.plan).id;
  return sentPrice(billing?.prices, currency, (prices) => prices.extraMap?.[plan]?.[interval]) ?? extraMapPriceIn(plan, interval, currency);
};

/** "An extra map is £2.99 a month or £29.00 a year." for the account's plan. */
export const extraMapSentence = (billing) => {
  const currency = billingCurrency(billing);
  return `An extra map is ${priceText(extraMapPrice(billing, 'MONTH'), 'MONTH', currency)} or ${priceText(extraMapPrice(billing, 'YEAR'), 'YEAR', currency)}.`;
};

/**
 * What the next map costs while every map slot is in use (GET /billing's `canCreateMap` false):
 * one more extra map, as ExtraMapDialog charges it, on the subscription's interval, else on the
 * yearly price the dialog starts on: "£29.00 a year". Null while a new map fits, or before the
 * billing is known. (2 Jan 2027, the browser test run's finding 35, the user's wish: "create map
 * button should say create new map for £xxx", so a 4th map's cost shows before it's pressed.)
 */
export const newMapPriceText = (billing) => {
  if (!billing || billing.canCreateMap !== false) return null;
  const interval = hasSubscription(billing) ? billing.interval || 'MONTH' : FIRST_INTERVAL;
  const amount = extraMapPrice(billing, interval);
  return Number.isFinite(amount) ? priceText(amount, interval, billingCurrency(billing)) : null;
};

/** A change-plan or extra-maps answer: the new billing state, else null (a URL to go to instead). */
export const billingFrom = (answer) => answer?.billing ?? null;

// The words on a Pricing card's button. Signed out, each starts a map; signed in, each
// goes to the account page's plan card: the plan the account is on says "Your plan", one below it
// "Move to …", the rest "Choose …" (and every card "Choose …" until the plan is known). A plan
// given as a membership (`planSource` 'COMPLIMENTARY', GET /billing's `source`: an admin's grant,
// a gift, a code for life) can't be moved down from on the account page, which offers only the
// plans above it, so a plan below it has no button (null; 21 Dec 2026, the user's report: "Move to
// Business" on a First Class for life account led nowhere).
export function planCardLabel({ planId, signedIn, currentPlan = null, planSource = null }) {
  const plan = planOf(planId);
  const free = plan.id === 'FREE';
  if (!signedIn) return free ? 'Start your map' : `Start with ${plan.name}`;
  if (!currentPlan) return `Choose ${plan.name}`;
  if (planOf(currentPlan).id === plan.id) return 'Your plan';
  if (plan.rank > planOf(currentPlan).rank) return `Choose ${plan.name}`;
  return planSource === 'COMPLIMENTARY' ? null : `Move to ${plan.name}`;
}

/** Off to Stripe (Checkout or the portal). */
export function goToUrl(url) {
  window.location.assign(url);
}

// A new map someone was making when the 402 came, kept while they pay on Stripe's
// checkout, so the account page can make it once they're back (an hour at most)
const PENDING_MAP_KEY = 'mpv:pendingNewMap';
const PENDING_MAP_MAX_AGE_MS = HOUR_MS;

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
