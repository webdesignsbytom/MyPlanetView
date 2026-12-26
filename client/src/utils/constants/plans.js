// The three plans: names, prices and limits (docs/FEATURE-PLAN.md, "Tiers"; docs/API.md,
// "Map limits"). A copy of server/src/utils/constants/plans.js: change both together.
// The database stores only the ids (FREE, REGULAR, PREMIUM), so renaming a plan or
// changing a price never touches it.

export const PLAN_IDS = Object.freeze(['FREE', 'REGULAR', 'PREMIUM']);
export const PAID_PLAN_IDS = Object.freeze(['REGULAR', 'PREMIUM']);
export const BILLING_INTERVALS = Object.freeze(['MONTH', 'YEAR']);

// Decimal gigabytes, as storage is billed
const GB = 1000 ** 3;

// `photoShows`: the slideshows a map keeps saved (27 Nov 2026, the user's wish: 2, 10 and 25;
// 29 Nov 2026, the user's wish: 25 on Business, 100 on First Class),
// each a list of its photos' ids with a link of its own, never copies of them
export const PLANS = Object.freeze({
  FREE: Object.freeze({
    id: 'FREE',
    name: 'Economy',
    rank: 0,
    // An offer card every this many photo tiles, for viewers who don't pay (FEATURE-PLAN.md, "Ads by tier")
    adEvery: 12,
    limits: Object.freeze({ photosPerCountry: 30, keepsOriginals: false, videos: false, videosPerCountry: 0, storageCapBytes: null, photoShows: 2 }),
  }),
  REGULAR: Object.freeze({
    id: 'REGULAR',
    name: 'Business',
    rank: 1,
    adEvery: 24,
    limits: Object.freeze({ photosPerCountry: 200, keepsOriginals: true, videos: false, videosPerCountry: 0, storageCapBytes: 50 * GB, photoShows: 25 }),
  }),
  PREMIUM: Object.freeze({
    id: 'PREMIUM',
    name: 'First Class',
    rank: 2,
    // A First Class map shows no cards to anyone
    adEvery: null,
    limits: Object.freeze({ photosPerCountry: 1000, keepsOriginals: true, videos: true, videosPerCountry: 20, storageCapBytes: 200 * GB, photoShows: 100 }),
  }),
});

// ── Prices, in each currency ─────────────────────────────────────────────────
// (docs/API.md "Prices in your currency"; HISTORY.md job 5, built 19 Dec 2026.) Our own round
// prices in five currencies, never a conversion (7 Dec 2026, the user), the amounts approved
// on 19 Dec 2026; the extra maps' the same day ("use whatever conversion"). Each in its
// currency's smallest unit (pence, cents). Stripe holds the same amounts as each Price's
// `currency_options` (scripts/stripe-currencies.mjs), so the STRIPE_PRICE_* ids stay one per line.
export const CURRENCIES = Object.freeze(['GBP', 'USD', 'EUR', 'CAD', 'AUD']);
// Shown before the visitor's own is known (the pre-rendered pages), and to anyone whose own
// isn't one of ours: most visitors will be outside the UK
export const DEFAULT_CURRENCY = 'USD';
export const CURRENCY_NAMES = Object.freeze({
  GBP: 'pounds sterling',
  USD: 'US dollars',
  EUR: 'euros',
  CAD: 'Canadian dollars',
  AUD: 'Australian dollars',
});
export const CURRENCY_SYMBOLS = Object.freeze({ GBP: '£', USD: '$', EUR: '€', CAD: 'C$', AUD: 'A$' });

const amounts = (MONTH, YEAR) => Object.freeze({ MONTH, YEAR });
// `plans`: Business and First Class (15 Dec 2026, the user: £5.99 and £7.99 a month, a year
// about four months free). `founding`: the founding members' price, a quarter off each to the
// penny below (docs/API.md "Founding members' price"). `extraMap`: each map beyond the
// included one, `standard` on Economy and Business, `premium` on First Class (it keeps videos;
// 26 Dec 2026, the user: "2.99 for economy and business and 3.99 for first class", a year ten
// months, each other currency one step down the same way).
export const PRICES = Object.freeze({
  GBP: Object.freeze({
    plans: Object.freeze({ REGULAR: amounts(599, 4799), PREMIUM: amounts(799, 6399) }),
    founding: Object.freeze({ REGULAR: amounts(449, 3599), PREMIUM: amounts(599, 4799) }),
    extraMap: Object.freeze({ standard: amounts(299, 2900), premium: amounts(399, 3900) }),
  }),
  USD: Object.freeze({
    plans: Object.freeze({ REGULAR: amounts(799, 5999), PREMIUM: amounts(999, 7999) }),
    founding: Object.freeze({ REGULAR: amounts(599, 4499), PREMIUM: amounts(749, 5999) }),
    extraMap: Object.freeze({ standard: amounts(399, 3900), premium: amounts(499, 4900) }),
  }),
  EUR: Object.freeze({
    plans: Object.freeze({ REGULAR: amounts(699, 5499), PREMIUM: amounts(899, 7499) }),
    founding: Object.freeze({ REGULAR: amounts(524, 4124), PREMIUM: amounts(674, 5624) }),
    extraMap: Object.freeze({ standard: amounts(399, 3900), premium: amounts(499, 4900) }),
  }),
  CAD: Object.freeze({
    plans: Object.freeze({ REGULAR: amounts(999, 7999), PREMIUM: amounts(1399, 10999) }),
    founding: Object.freeze({ REGULAR: amounts(749, 5999), PREMIUM: amounts(1049, 8249) }),
    extraMap: Object.freeze({ standard: amounts(599, 5900), premium: amounts(699, 6900) }),
  }),
  AUD: Object.freeze({
    plans: Object.freeze({ REGULAR: amounts(1199, 8999), PREMIUM: amounts(1599, 11999) }),
    founding: Object.freeze({ REGULAR: amounts(899, 6749), PREMIUM: amounts(1199, 8999) }),
    extraMap: Object.freeze({ standard: amounts(699, 6900), premium: amounts(799, 7900) }),
  }),
});

/** One of our currencies ("usd" or "USD" -> "USD"), else null. */
export const currencyOf = (value) => {
  const code = typeof value === 'string' ? value.trim().toUpperCase() : '';
  return CURRENCIES.includes(code) ? code : null;
};

/**
 * The currency an account sees and pays in: the one it's billed in once it has paid (Stripe fixes
 * a customer's currency at its first subscription, so it never changes after), else the one it
 * asked for (the picker's choice in this browser), else the one saved on its profile, else a
 * guess (the browser's time zone), else DEFAULT_CURRENCY.
 */
export const chooseCurrency = ({ billed = null, asked = null, saved = null, guess = null } = {}) =>
  currencyOf(billed) ?? currencyOf(asked) ?? currencyOf(saved) ?? currencyOf(guess) ?? DEFAULT_CURRENCY;

const pricesIn = (currency) => PRICES[currencyOf(currency) ?? DEFAULT_CURRENCY];

/**
 * A plan's price at `interval` in `currency`'s smallest unit: 0 for Economy, the founding
 * members' price when `founding`, null for an interval that isn't one.
 */
export const planPrice = (planId, interval, currency, { founding = false } = {}) => {
  if (!isBillingInterval(interval)) return null;
  const plan = planOf(planId);
  if (plan.id === 'FREE') return 0;
  return pricesIn(currency)[founding ? 'founding' : 'plans'][plan.id][interval];
};

/** What one extra map costs on a plan (First Class has its own price). */
export const extraMapPrice = (planId, interval, currency) =>
  isBillingInterval(interval) ? pricesIn(currency).extraMap[planOf(planId).id === 'PREMIUM' ? 'premium' : 'standard'][interval] : null;

/**
 * An amount in a currency's smallest unit as people read it, the same on every page and email:
 * "£3.99", "$49.00", "€1,299.00", "C$9.99", "A$11.99" (26 Dec 2026, the user's wish: "use £12.00
 * everywhere"; whole amounts had no pence). The server's copy is server/src/utils/constants/plans.js.
 */
export function formatPrice(amount, currency) {
  const code = currencyOf(currency) ?? DEFAULT_CURRENCY;
  const value = (Number(amount) || 0) / 100;
  const number = Math.abs(value).toLocaleString('en-GB', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  return `${value < 0 ? '-' : ''}${CURRENCY_SYMBOLS[code]}${number}`;
}

// Maps every account owns without paying (19 Nov 2026, the user's wish: 3 free maps), all on
// the account's plan (25 Dec 2026, the user's wish: Business and First Class cover all three;
// it was the main map only, the other two on Economy). Each extra map paid for, a 4th and on,
// is one more on the plan, at its plan's extra-map price. None are on Economy now: the
// ECONOMY tier (utils/mapSlots.js) is left for FREE_ECONOMY_MAPS 0 and never comes up.
export const FREE_MAPS = 3;
export const INCLUDED_MAPS = FREE_MAPS;
export const FREE_ECONOMY_MAPS = FREE_MAPS - INCLUDED_MAPS;
// On every plan: editors on a map (EDITOR members plus pending EDITOR invites; 5 since 19 Nov
// 2026, was 10; co-owners are counted apart: utils/planLimits.js checkCoOwnerCap), and
// people on a trip (members of any role plus pending invites), counted apart
export const EDITORS_PER_MAP = 5;
export const PEOPLE_PER_TRIP = 20;
// A map handed to someone with no free slot stays fully usable this long
export const TRANSFER_GRACE_DAYS = 60;
// A stored leaving plan is used only if the account is deleted within this time of saving it
export const LEAVING_PLAN_TTL_MINUTES = 60;
// Extra maps one account can hold (a sanity cap, not a business rule)
export const MAX_EXTRA_MAPS = 1000;
// Complimentary memberships: whole months
export const GRANT_MONTHS = Object.freeze({ min: 1, max: 36 });

// Stripe subscription statuses that keep a plan and its extra maps in force. A failed
// renewal (past_due) keeps them while Stripe retries; unpaid, canceled, incomplete and
// paused don't.
export const COUNTING_SUBSCRIPTION_STATUSES = Object.freeze(['active', 'trialing', 'past_due']);

export const isPlanId = (value) => typeof value === 'string' && PLAN_IDS.includes(value);
export const isBillingInterval = (value) => typeof value === 'string' && BILLING_INTERVALS.includes(value);

/** A plan's settings; anything unknown is FREE. */
export const planOf = (planId) => PLANS[planId] ?? PLANS.FREE;

// A video's longest length (FEATURE-PLAN.md, "Videos"): the browser reads it before uploading
export const VIDEO_MAX_SECONDS = 180;

/** What a map view and GET /billing say about a plan. */
export const planView = (planId) => {
  const plan = planOf(planId);
  return { id: plan.id, name: plan.name, ...plan.limits };
};

/** The highest plan: nothing to upgrade to. */
export const isTopPlan = (planId) => planOf(planId).rank === Math.max(...Object.values(PLANS).map((p) => p.rank));

/** "An extra map costs £2.99 a month or £29.00 a year." on this plan, in `currency`. */
export const extraMapPriceText = (planId, currency) =>
  `An extra map costs ${formatPrice(extraMapPrice(planId, 'MONTH', currency), currency)} a month or ${formatPrice(extraMapPrice(planId, 'YEAR', currency), currency)} a year.`;

const byInterval = (price) => Object.fromEntries(BILLING_INTERVALS.map((interval) => [interval, price(interval)]));

/**
 * Every price in one currency, for GET /billing: `{ currency, plans: { id: { MONTH, YEAR } },
 * extraMap: { id: { MONTH, YEAR } } }`.
 */
export const pricesView = (currency) => {
  const code = currencyOf(currency) ?? DEFAULT_CURRENCY;
  return {
    currency: code,
    plans: Object.fromEntries(PLAN_IDS.map((id) => [id, byInterval((interval) => planPrice(id, interval, code))])),
    extraMap: Object.fromEntries(PLAN_IDS.map((id) => [id, byInterval((interval) => extraMapPrice(id, interval, code))])),
  };
};

// The founding members' price (docs/API.md "Founding members' price"; job 14, 7 Dec 2026, the
// user: "can the system automatically count the first 500 people?"; 15 Dec 2026, the user: "founding
// members can get 25% off but we only do the first 250 people now"): a quarter off Business and
// First Class for the first FOUNDING_PLACES paying members, kept for as long as they keep paying.
// Extra maps are always their usual price.
export const FOUNDING_PLACES = 250;

/** The paid plans' founding prices in `currency`: `{ REGULAR: { MONTH, YEAR }, PREMIUM: { MONTH, YEAR } }`. */
export const foundingPricesView = (currency) =>
  Object.fromEntries(PAID_PLAN_IDS.map((id) => [id, byInterval((interval) => planPrice(id, interval, currency, { founding: true }))]));
