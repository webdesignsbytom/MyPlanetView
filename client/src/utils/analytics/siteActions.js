// The things people do that analytics counts (the audit, 26 Nov 2026; the SEO playbook's X8:
// "account, main tool, save, checkout and paid-order events"), so the drop-offs between signing
// up, filling the map, sharing it and paying show. GA4's own names where one fits. Sent only
// after consent and never on a secret page (initGA.js trackEvent); never anything that says who
// someone is or where: no ids, names, countries, codes or addresses. The privacy policy lists them.
// Named so, never `events.js` (27 Nov 2026): an ad blocker blocked `/analytics/events.js`, and on
// the dev server, where every file is fetched at its own path, the whole site stayed blank.
import { trackEvent } from './initGA';
import { planOf } from '@/utils/constants/plans';

export const ANALYTICS_EVENTS = Object.freeze({
  signUp: 'sign_up',
  markCountry: 'mark_country',
  uploadPhotos: 'upload_photos',
  share: 'share',
  beginCheckout: 'begin_checkout',
  purchase: 'purchase',
  // The upgrade dialog at a plan's limit (7 Dec 2026, jobs 1 and 2): which limits sell
  viewPromotion: 'view_promotion',
  selectPromotion: 'select_promotion',
  startTrial: 'start_trial',
  // The daily landmark (9 Dec 2026, job 16): GA4's own game events
  levelStart: 'level_start',
  levelEnd: 'level_end',
});

/** The daily landmark's first guess of the day. Never which landmark, or a country. */
export const trackDailyStarted = () => trackEvent(ANALYTICS_EVENTS.levelStart, { level_name: 'daily_landmark' });

/** The daily landmark finished: got or not, in how many guesses. Never which landmark, or a country. */
export const trackDailyFinished = ({ won, guesses }) =>
  trackEvent(ANALYTICS_EVENTS.levelEnd, { level_name: 'daily_landmark', success: Boolean(won), guesses });

/** An account made (the sign-up form). */
export const trackSignUp = () => trackEvent(ANALYTICS_EVENTS.signUp, { method: 'email' });

/** Countries marked on a map: one from its ticket or the list (`status` VISITED, LIVED or WANT_TO_GO), or several at once ("Where have you been?"). */
export const trackCountriesMarked = ({ status, count = 1, method = 'one' }) =>
  trackEvent(ANALYTICS_EVENTS.markCountry, { status: String(status || '').toLowerCase(), count, method });

/** A batch of uploads finished: how many were saved. */
export const trackPhotosUploaded = (count) => trackEvent(ANALYTICS_EVENTS.uploadPhotos, { count });

/** Something shared: `method` invite, link or picture; `contentType` map, trip, card. */
export const trackShare = ({ method, contentType }) => trackEvent(ANALYTICS_EVENTS.share, { method, content_type: contentType });

// The checkout on its way, for the purchase on the way back (Stripe's Checkout is another site)
const CHECKOUT_KEY = 'mpv:checkoutStarted';

const checkoutParams = ({ item, plan, interval, pence }) => ({
  currency: 'GBP',
  value: Math.round(Number(pence) || 0) / 100,
  item,
  plan: planOf(plan).name,
  interval: interval || null,
});

/** Off to Stripe's Checkout: `item` 'plan' or 'gift', the plan, its interval (MONTH or YEAR) and price in pence. */
export function trackCheckoutStarted(checkout) {
  trackEvent(ANALYTICS_EVENTS.beginCheckout, checkoutParams(checkout));
  try {
    sessionStorage.setItem(CHECKOUT_KEY, JSON.stringify(checkout));
  } catch {
    // Storage blocked: no purchase event on the way back
  }
}

/** Back from a paid Checkout for `item`: the purchase, once (what was started, then forgotten). */
export function trackCheckoutPaid(item) {
  let checkout = null;
  try {
    checkout = JSON.parse(sessionStorage.getItem(CHECKOUT_KEY) || 'null');
    sessionStorage.removeItem(CHECKOUT_KEY);
  } catch {
    return;
  }
  if (!checkout || checkout.item !== item) return;
  trackEvent(ANALYTICS_EVENTS.purchase, checkoutParams(checkout));
}

/** The upgrade dialog opened at `limit` (a limit's key, never a place or id). */
export const trackUpgradeShown = (limit) =>
  trackEvent(ANALYTICS_EVENTS.viewPromotion, { promotion_id: limit, promotion_name: 'upgrade' });

/** A button in it: `choice` try, choose or compare, and the plan when there is one. */
export const trackUpgradeChosen = (limit, choice, plan = null) =>
  trackEvent(ANALYTICS_EVENTS.selectPromotion, {
    promotion_id: limit,
    promotion_name: 'upgrade',
    creative_slot: choice,
    ...(plan ? { plan: planOf(plan).name } : {}),
  });

/** A free trial started: the plan, and where from (`method`: dialog, account or pricing). */
export const trackTrialStarted = (plan, method) => trackEvent(ANALYTICS_EVENTS.startTrial, { plan: planOf(plan).name, method });

// A trial's Checkout on its way (a trial takes a card, 7 Dec 2026): counted as started only once
// back from Stripe with the card given (`?billing=trial`), never when someone leaves Checkout
const TRIAL_KEY = 'mpv:trialCheckout';

/** Off to Stripe's Checkout for a free trial of `plan`, from `method`. */
export function trackTrialCheckout(plan, method) {
  try {
    sessionStorage.setItem(TRIAL_KEY, JSON.stringify({ plan, method }));
  } catch {
    // Storage blocked: no start_trial on the way back
  }
}

/** Back from a trial's Checkout: the trial started, once (what was started, then forgotten). */
export function trackTrialReturned() {
  let started = null;
  try {
    started = JSON.parse(sessionStorage.getItem(TRIAL_KEY) || 'null');
    sessionStorage.removeItem(TRIAL_KEY);
  } catch {
    return;
  }
  if (started?.plan) trackTrialStarted(started.plan, started.method);
}
