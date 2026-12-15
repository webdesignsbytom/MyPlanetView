// The three plans: names, prices and limits (docs/FEATURE-PLAN.md, "Tiers"; docs/API.md,
// "Map limits"). A copy of server/src/utils/constants/plans.js: change both together.
// The database stores only the ids (FREE, REGULAR, PREMIUM), so renaming a plan or
// changing a price never touches it.

export const PLAN_IDS = Object.freeze(['FREE', 'REGULAR', 'PREMIUM']);
export const PAID_PLAN_IDS = Object.freeze(['REGULAR', 'PREMIUM']);
export const BILLING_INTERVALS = Object.freeze(['MONTH', 'YEAR']);
export const CURRENCY = 'GBP';

// Decimal gigabytes, as storage is billed
const GB = 1000 ** 3;

// Prices in pence. `extraMap` is what each map beyond the included one costs on that plan.
// `photoShows`: the slideshows a map keeps saved (27 Nov 2026, the user's wish: 2, 10 and 25;
// 29 Nov 2026, the user's wish: 25 on Business, 100 on First Class),
// each a list of its photos' ids with a link of its own, never copies of them
export const PLANS = Object.freeze({
  FREE: Object.freeze({
    id: 'FREE',
    name: 'Economy',
    rank: 0,
    price: Object.freeze({ MONTH: 0, YEAR: 0 }),
    extraMap: Object.freeze({ MONTH: 399, YEAR: 3900 }),
    // An offer card every this many photo tiles, for viewers who don't pay (FEATURE-PLAN.md, "Ads by tier")
    adEvery: 12,
    limits: Object.freeze({ photosPerCountry: 30, keepsOriginals: false, videos: false, videosPerCountry: 0, storageCapBytes: null, photoShows: 2 }),
  }),
  REGULAR: Object.freeze({
    id: 'REGULAR',
    name: 'Business',
    rank: 1,
    // 15 Dec 2026, the user: £5.99 a month (was £4.99), and a year four months free (was two):
    // cheaper than Polarsteps Plus and Visited by the month, dearer by the year
    price: Object.freeze({ MONTH: 599, YEAR: 4799 }),
    // The founding members' price (docs/API.md "Founding members' price"; 7 Dec 2026, the user;
    // 15 Dec 2026, the user: a quarter off the usual price, to the penny below)
    foundingPrice: Object.freeze({ MONTH: 449, YEAR: 3599 }),
    extraMap: Object.freeze({ MONTH: 399, YEAR: 3900 }),
    adEvery: 24,
    limits: Object.freeze({ photosPerCountry: 200, keepsOriginals: true, videos: false, videosPerCountry: 0, storageCapBytes: 50 * GB, photoShows: 25 }),
  }),
  PREMIUM: Object.freeze({
    id: 'PREMIUM',
    name: 'First Class',
    rank: 2,
    // 15 Dec 2026, the user: £7.99 a month (was £9.99), so only £2 more than Business
    price: Object.freeze({ MONTH: 799, YEAR: 6399 }),
    foundingPrice: Object.freeze({ MONTH: 599, YEAR: 4799 }),
    extraMap: Object.freeze({ MONTH: 599, YEAR: 5900 }),
    // A First Class map shows no cards to anyone
    adEvery: null,
    limits: Object.freeze({ photosPerCountry: 1000, keepsOriginals: true, videos: true, videosPerCountry: 20, storageCapBytes: 200 * GB, photoShows: 100 }),
  }),
});

// Maps every account owns without paying (19 Nov 2026, the user's wish: 3 free maps): the
// main one on the account's plan, and FREE_ECONOMY_MAPS more on Economy's limits. Each extra
// map paid for is one more on the plan (upgrading one of those, or a 4th map and on)
export const INCLUDED_MAPS = 1;
export const FREE_MAPS = 3;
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

/** Pence -> "£3.99", or "£39" for whole pounds. */
export function formatPence(pence) {
  const pounds = pence / 100;
  return Number.isInteger(pounds) ? `£${pounds}` : `£${pounds.toFixed(2)}`;
}

/** "An extra map costs £3.99 a month or £39 a year." on this plan. */
export const extraMapPriceText = (planId) => {
  const { MONTH, YEAR } = planOf(planId).extraMap;
  return `An extra map costs ${formatPence(MONTH)} a month or ${formatPence(YEAR)} a year.`;
};

/** Every price, for GET /billing: `{ currency, plans: { id: { MONTH, YEAR } }, extraMap: { id: { MONTH, YEAR } } }`. */
export const pricesView = () => ({
  currency: CURRENCY,
  plans: Object.fromEntries(PLAN_IDS.map((id) => [id, { ...PLANS[id].price }])),
  extraMap: Object.fromEntries(PLAN_IDS.map((id) => [id, { ...PLANS[id].extraMap }])),
});

// The founding members' price (docs/API.md "Founding members' price"; job 14, 7 Dec 2026, the
// user: "can the system automatically count the first 500 people?"; 15 Dec 2026, the user: "founding
// members can get 25% off but we only do the first 250 people now"): a quarter off Business and
// First Class for the first FOUNDING_PLACES paying members, kept for as long as they keep paying.
// Extra maps are always their usual price.
export const FOUNDING_PLACES = 250;

/** The paid plans' founding prices: `{ REGULAR: { MONTH, YEAR }, PREMIUM: { MONTH, YEAR } }`. */
export const foundingPricesView = () => Object.fromEntries(PAID_PLAN_IDS.map((id) => [id, { ...PLANS[id].foundingPrice }]));

/** A plan's price in pence at `interval`, the founding one when `founding` (FREE is 0). */
export const planPricePence = (planId, interval, { founding = false } = {}) => {
  const plan = planOf(planId);
  return (founding && plan.foundingPrice ? plan.foundingPrice : plan.price)[interval] ?? null;
};
