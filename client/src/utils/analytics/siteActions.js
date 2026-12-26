// The things people do that analytics counts (the audit, 26 Nov 2026; the SEO playbook's X8:
// "account, main tool, save, checkout and paid-order events"), so the drop-offs between signing
// up, filling the map, sharing it and paying show. GA4's own names where one fits. Sent only
// after consent and never on a secret page (initGA.js trackEvent); never anything that says who
// someone is or where: no ids, names, countries, codes or addresses. The privacy policy lists them.
// Named so, never `events.js` (27 Nov 2026): an ad blocker blocked `/analytics/events.js`, and on
// the dev server, where every file is fetched at its own path, the whole site stayed blank.
import { trackEvent, trackEventLater } from './initGA';
import { DEFAULT_CURRENCY, planOf } from '@/utils/constants/plans';

// Every event the site sends. The privacy policy names each one (termsData.js
// ANALYTICS_EVENT_WORDS, compared with this list by a test, so none can be left out of it)
export const ANALYTICS_EVENTS = Object.freeze({
  signUp: 'sign_up',
  // Job 4 (9 Dec 2026): the steps after signing up, and what people make and collect
  login: 'login',
  mapSetUp: 'map_set_up',
  makeKeepsake: 'make_keepsake',
  joinGroup: 'join_group',
  unlockAchievement: 'unlock_achievement',
  markLandmark: 'mark_landmark',
  // A capital city ticked (job 19, 10 Dec 2026)
  markCapital: 'mark_capital',
  // Something on a bucket list ticked off (10 Dec 2026, the user's wish)
  tickBucketList: 'tick_bucket_list',
  // A friends challenge's result or thing ticked off, with its photo (docs/history/HISTORY.md job 23)
  postScore: 'post_score',
  redeemGift: 'redeem_gift',
  addToHomeScreen: 'add_to_home_screen',
  selectContent: 'select_content',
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
  // How quickly each page loads and responds: sent by utils/seo/vitals.js, not from here, and
  // listed so the privacy policy names it too (audit 4, L1, 26 Dec 2026)
  pageSpeed: 'web_vital',
});

/** The daily landmark's first guess of the day. Never which landmark, or a country. */
export const trackDailyStarted = () => trackEvent(ANALYTICS_EVENTS.levelStart, { level_name: 'daily_landmark' });

/** The daily landmark finished: got or not, in how many guesses. Never which landmark, or a country. */
export const trackDailyFinished = ({ won, guesses }) =>
  trackEvent(ANALYTICS_EVENTS.levelEnd, { level_name: 'daily_landmark', success: Boolean(won), guesses });

/** An account made (the sign-up form). */
export const trackSignUp = () => trackEvent(ANALYTICS_EVENTS.signUp, { method: 'email' });

/** Signed in (the sign-in form). */
export const trackLogin = () => trackEvent(ANALYTICS_EVENTS.login, { method: 'email' });

/** /welcome finished: the map set up, and who it's for (SOLO, COUPLE or FAMILY). */
export const trackMapSetUp = (groupType) => trackEvent(ANALYTICS_EVENTS.mapSetUp, { group_type: String(groupType || '').toLowerCase() });

// What a keepsake can be (a travel video since job 8, 10 Dec 2026)
export const KEEPSAKE_KINDS = Object.freeze(['poster', 'postcard', 'slideshow', 'guess_game', 'video']);

/** A keepsake made: a poster downloaded, a postcard sent, a slideshow saved, a guess game or a video made. Never what's in it. */
export const trackKeepsakeMade = (kind) => {
  if (KEEPSAKE_KINDS.includes(kind)) trackEvent(ANALYTICS_EVENTS.makeKeepsake, { content_type: kind });
};

// What can be joined: a friends challenge, a Vs mode comparison, a map or a trip from an invite
export const GROUP_KINDS = Object.freeze(['challenge', 'vs', 'map', 'trip']);

/**
 * Joined something by its link: a challenge, a Vs comparison, a map or trip from an invite.
 * Those pages have a code in their address, so it goes from the page after (trackEventLater).
 */
export const trackGroupJoined = (kind) => {
  if (GROUP_KINDS.includes(kind)) trackEventLater(ANALYTICS_EVENTS.joinGroup, { content_type: kind });
};

// A country collection's key, `collect-<place>-<tier>` (utils/achievements/collections.js; not
// imported, as it brings the country list into every page with it)
const COLLECTION_KEY = /^collect-[^-]+-(bronze|silver|gold)$/i;

/** A badge's key as GA may see it: a country collection's without its place (`collect-gold`, never `collect-IT-gold`). */
export const achievementIdOf = (key) => {
  const collection = COLLECTION_KEY.exec(String(key || ''));
  return collection ? `collect-${collection[1].toLowerCase()}` : String(key || '');
};

/** A badge newly earned (what the award pop-up announces). */
export const trackBadgeEarned = (key) => trackEvent(ANALYTICS_EVENTS.unlockAchievement, { achievement_id: achievementIdOf(key) });

/** A landmark marked: "Been here" ticked (`tick`), or confirmed in a photo (`photo`). Never which one. */
export const trackLandmarkMarked = (method) => trackEvent(ANALYTICS_EVENTS.markLandmark, { method });

/** A capital city ticked "been here": on its own (`tick`) or from the photos' suggestions (`photos`). Never which one. */
export const trackCapitalMarked = (method) => trackEvent(ANALYTICS_EVENTS.markCapital, { method });

/**
 * Something on a bucket list ticked off: how many things the list has (`items`) and how many are
 * done now (`done`), when known. Never which thing, where or when.
 */
export const trackBucketTicked = ({ done, items } = {}) =>
  trackEvent(ANALYTICS_EVENTS.tickBucketList, {
    ...(Number.isInteger(done) ? { done } : {}),
    ...(Number.isInteger(items) ? { items } : {}),
  });

/** A gift redeemed, on its own page (a code in its address): sent from the page after. */
export const trackGiftRedeemed = (plan) => trackEventLater(ANALYTICS_EVENTS.redeemGift, { plan: planOf(plan).name });

/** The site added to the home screen (the browser's `appinstalled`). */
export const trackAddedToHomeScreen = () => trackEvent(ANALYTICS_EVENTS.addToHomeScreen);

/** A 3D landmark model's card opened (a country's own map): do the models draw people in? Never which one. */
export const trackModelCardOpened = () => trackEvent(ANALYTICS_EVENTS.selectContent, { content_type: 'landmark_model' });

/** Countries marked on a map: one from its ticket or the list (`status` VISITED, LIVED or WANT_TO_GO), or several at once ("Where have you been?", `quick_fill`; the photo scan, `photo_scan`). */
export const trackCountriesMarked = ({ status, count = 1, method = 'one' }) =>
  trackEvent(ANALYTICS_EVENTS.markCountry, { status: String(status || '').toLowerCase(), count, method });

/** A batch of uploads finished: how many were saved. */
export const trackPhotosUploaded = (count) => trackEvent(ANALYTICS_EVENTS.uploadPhotos, { count });

/** Something shared: `method` invite, link or picture; `contentType` map, trip, card, story. */
export const trackShare = ({ method, contentType }) => trackEvent(ANALYTICS_EVENTS.share, { method, content_type: contentType });

// The checkout on its way, for the purchase on the way back (Stripe's Checkout is another site)
const CHECKOUT_KEY = 'mpv:checkoutStarted';

// The currency the price is in (GET /billing's `currency`, docs/API.md "Prices in your currency";
// a print's, the shop's); any other three letters as given, else US dollars
const currencyOf = (currency) => (/^[a-z]{3}$/i.test(String(currency || '')) ? String(currency).toUpperCase() : DEFAULT_CURRENCY);

// A print from the shop has no plan or interval
const checkoutParams = ({ item, plan, interval, pence, currency }) => ({
  currency: currencyOf(currency),
  value: Math.round(Number(pence) || 0) / 100,
  item,
  ...(plan ? { plan: planOf(plan).name, interval: interval || null } : {}),
});

/**
 * Off to Stripe's Checkout: `item` 'plan', 'gift' or 'print' (the print shop), the plan and its
 * interval (MONTH or YEAR) for a plan or a gift, the price in pence that Checkout asks (a
 * founding member's where it applies) and its `currency`.
 */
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

/**
 * Our own card in a gallery's ad slot (utils/plans/houseCards.js): seen (half on screen for a
 * second), and pressed. `card` is which (`founding`, `shop`, `passport`…); nothing about the map
 * or its photos.
 */
export const trackHouseCardShown = (card) => trackEvent(ANALYTICS_EVENTS.viewPromotion, { promotion_id: card, promotion_name: 'house_card' });
export const trackHouseCardChosen = (card) =>
  trackEvent(ANALYTICS_EVENTS.selectPromotion, { promotion_id: card, promotion_name: 'house_card', creative_slot: 'open_card' });

/** A button in it: `choice` try, choose or compare, and the plan when there is one. */
export const trackUpgradeChosen = (limit, choice, plan = null) =>
  trackEvent(ANALYTICS_EVENTS.selectPromotion, {
    promotion_id: limit,
    promotion_name: 'upgrade',
    creative_slot: choice,
    ...(plan ? { plan: planOf(plan).name } : {}),
  });

/**
 * A free trial started: the plan, where from (`method`: dialog, account or pricing), and whether
 * it then pays monthly or yearly (`interval`, MONTH or YEAR; docs/history/HISTORY.md job 21).
 */
export const trackTrialStarted = (plan, method, interval = null) =>
  trackEvent(ANALYTICS_EVENTS.startTrial, { plan: planOf(plan).name, method, ...(interval ? { interval } : {}) });

// A trial's Checkout on its way (a trial takes a card, 7 Dec 2026): counted as started only once
// back from Stripe with the card given (`?billing=trial`), never when someone leaves Checkout
const TRIAL_KEY = 'mpv:trialCheckout';

/** Off to Stripe's Checkout for a free trial of `plan`, from `method`, then paid `interval`. */
export function trackTrialCheckout(plan, method, interval = null) {
  try {
    sessionStorage.setItem(TRIAL_KEY, JSON.stringify({ plan, method, interval }));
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
  if (started?.plan) trackTrialStarted(started.plan, started.method, started.interval ?? null);
}

/** A result added to a friends challenge, or a list's thing ticked off (docs/history/HISTORY.md job 23): what it counts only, never the photo or what it shows. */
export const trackChallengeProof = (measure) => trackEvent(ANALYTICS_EVENTS.postScore, { content_type: String(measure || '').toLowerCase() });
