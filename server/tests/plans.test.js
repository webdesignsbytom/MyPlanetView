// The plans: constants, the plan in force, and the map slots (all pure).
import { describe, expect, it } from 'vitest';
import {
  BILLING_INTERVALS,
  EDITORS_PER_MAP,
  INCLUDED_MAPS,
  LEAVING_PLAN_TTL_MINUTES,
  PEOPLE_PER_TRIP,
  PLANS,
  PLAN_IDS,
  TRANSFER_GRACE_DAYS,
  CURRENCIES,
  DEFAULT_CURRENCY,
  PRICES,
  chooseCurrency,
  currencyOf,
  extraMapPrice,
  extraMapPriceText,
  formatPrice,
  isTopPlan,
  planOf,
  planPrice,
  planView,
  pricesView,
} from '../src/utils/constants/plans.js';
import { addMonths, effectivePlan, extraMapsGiven, extraMapsPaid, extraMapsPlan, grantIsActive, subscriptionCounts } from '../src/utils/plans.js';
import { inGrace, mapSlots, nextMainMap } from '../src/utils/mapSlots.js';

const GB = 1000 ** 3;
const NOW = new Date('2026-11-16T12:00:00.000Z');
const days = (n) => new Date(NOW.getTime() + n * 24 * 60 * 60 * 1000);

describe('plan constants', () => {
  it('has the three plans with their names, prices and limits', () => {
    expect(PLAN_IDS).toEqual(['FREE', 'REGULAR', 'PREMIUM']);
    expect(BILLING_INTERVALS).toEqual(['MONTH', 'YEAR']);
    expect(PLAN_IDS.map((id) => PLANS[id].name)).toEqual(['Economy', 'Business', 'First Class']);
    expect(PLAN_IDS.map((id) => PLANS[id].limits)).toEqual([
      { photosPerCountry: 30, keepsOriginals: false, videos: false, videosPerCountry: 0, storageCapBytes: null, photoShows: 2 },
      { photosPerCountry: 200, keepsOriginals: true, videos: false, videosPerCountry: 0, storageCapBytes: 50 * GB, photoShows: 25 },
      { photosPerCountry: 1000, keepsOriginals: true, videos: true, videosPerCountry: 20, storageCapBytes: 200 * GB, photoShows: 100 },
    ]);
  });

  it('has the shared numbers', () => {
    // All 3 free maps on the account's plan (25 Dec 2026)
    expect(INCLUDED_MAPS).toBe(3);
    expect(EDITORS_PER_MAP).toBe(5);
    expect(PEOPLE_PER_TRIP).toBe(20);
    expect(TRANSFER_GRACE_DAYS).toBe(60);
    expect(LEAVING_PLAN_TTL_MINUTES).toBe(60);
  });

  it('is frozen', () => {
    expect(Object.isFrozen(PLANS)).toBe(true);
    expect(Object.isFrozen(PLANS.FREE.limits)).toBe(true);
    expect(() => {
      'use strict';
      PLANS.FREE.limits.photosPerCountry = 9999;
    }).toThrow();
  });

  it('treats an unknown plan as FREE, and knows the top one', () => {
    expect(planOf('GOLD')).toBe(PLANS.FREE);
    expect(planOf(undefined)).toBe(PLANS.FREE);
    expect(isTopPlan('PREMIUM')).toBe(true);
    expect(isTopPlan('REGULAR')).toBe(false);
    expect(planView('REGULAR')).toEqual({
      id: 'REGULAR',
      name: 'Business',
      photosPerCountry: 200,
      keepsOriginals: true,
      videos: false,
      videosPerCountry: 0,
      storageCapBytes: 50 * GB,
      photoShows: 25,
    });
  });

  it('words prices in each currency', () => {
    expect(formatPrice(399, 'GBP')).toBe('£3.99');
    expect(formatPrice(3900, 'GBP')).toBe('£39.00');
    expect(formatPrice(0, 'GBP')).toBe('£0.00');
    expect(formatPrice(450, 'GBP')).toBe('£4.50');
    expect(formatPrice(4900, 'USD')).toBe('$49.00');
    expect(formatPrice(129900, 'GBP')).toBe('£1,299.00');
    expect(formatPrice(-500, 'AUD')).toBe('-A$5.00');
    expect(formatPrice(699, 'eur')).toBe('€6.99');
    expect(formatPrice(1049, 'CAD')).toBe('C$10.49');
    expect(formatPrice(11999, 'AUD')).toBe('A$119.99');
    // Anything else is the default currency's
    expect(formatPrice(799, 'JPY')).toBe('$7.99');
    expect(extraMapPriceText('FREE', 'GBP')).toBe('An extra map costs £2.99 a month or £29.00 a year.');
    expect(extraMapPriceText('REGULAR', 'GBP')).toBe('An extra map costs £2.99 a month or £29.00 a year.');
    expect(extraMapPriceText('PREMIUM', 'GBP')).toBe('An extra map costs £3.99 a month or £39.00 a year.');
    expect(extraMapPriceText('REGULAR', 'USD')).toBe('An extra map costs $3.99 a month or $39.00 a year.');
  });

  it('lists every price in a currency for GET /billing', () => {
    const prices = pricesView('GBP');
    expect(prices.currency).toBe('GBP');
    expect(prices.plans.FREE).toEqual({ MONTH: 0, YEAR: 0 });
    expect(prices.plans.PREMIUM).toEqual({ MONTH: 799, YEAR: 6399 });
    expect(prices.extraMap.PREMIUM).toEqual({ MONTH: 399, YEAR: 3900 });
    expect(pricesView('usd').plans.REGULAR).toEqual({ MONTH: 799, YEAR: 5999 });
    expect(pricesView().currency).toBe(DEFAULT_CURRENCY);
    // A copy: changing it changes nothing
    prices.plans.PREMIUM.MONTH = 1;
    expect(planPrice('PREMIUM', 'MONTH', 'GBP')).toBe(799);
  });
});

// Prices in each visitor's currency (docs/API.md "Prices in your currency"; HISTORY.md job 5)
describe('prices in each currency', () => {
  // The amounts the user approved on 19 Dec 2026; the extra maps' lowered on 26 Dec 2026
  const APPROVED = {
    GBP: { REGULAR: [599, 4799], PREMIUM: [799, 6399], standard: [299, 2900], premium: [399, 3900] },
    USD: { REGULAR: [799, 5999], PREMIUM: [999, 7999], standard: [399, 3900], premium: [499, 4900] },
    EUR: { REGULAR: [699, 5499], PREMIUM: [899, 7499], standard: [399, 3900], premium: [499, 4900] },
    CAD: { REGULAR: [999, 7999], PREMIUM: [1399, 10999], standard: [599, 5900], premium: [699, 6900] },
    AUD: { REGULAR: [1199, 8999], PREMIUM: [1599, 11999], standard: [699, 6900], premium: [799, 7900] },
  };

  it('has every plan and extra map in every currency, at the approved amounts', () => {
    expect(CURRENCIES).toEqual(['GBP', 'USD', 'EUR', 'CAD', 'AUD']);
    expect(DEFAULT_CURRENCY).toBe('USD');
    expect(Object.keys(PRICES)).toEqual(CURRENCIES);
    for (const currency of CURRENCIES) {
      const want = APPROVED[currency];
      expect([planPrice('REGULAR', 'MONTH', currency), planPrice('REGULAR', 'YEAR', currency)]).toEqual(want.REGULAR);
      expect([planPrice('PREMIUM', 'MONTH', currency), planPrice('PREMIUM', 'YEAR', currency)]).toEqual(want.PREMIUM);
      for (const plan of ['FREE', 'REGULAR']) expect([extraMapPrice(plan, 'MONTH', currency), extraMapPrice(plan, 'YEAR', currency)]).toEqual(want.standard);
      expect([extraMapPrice('PREMIUM', 'MONTH', currency), extraMapPrice('PREMIUM', 'YEAR', currency)]).toEqual(want.premium);
      expect(planPrice('FREE', 'YEAR', currency)).toBe(0);
    }
  });

  it('makes a year cheaper than twelve months, and First Class dearer, in every currency', () => {
    for (const currency of CURRENCIES) {
      for (const plan of ['REGULAR', 'PREMIUM']) expect(planPrice(plan, 'YEAR', currency)).toBeLessThan(planPrice(plan, 'MONTH', currency) * 12);
      expect(planPrice('PREMIUM', 'MONTH', currency)).toBeGreaterThan(planPrice('REGULAR', 'MONTH', currency));
      expect(extraMapPrice('PREMIUM', 'MONTH', currency)).toBeGreaterThan(extraMapPrice('REGULAR', 'MONTH', currency));
    }
  });

  it('answers null for an interval that is not one, and the default currency for one that is not ours', () => {
    expect(planPrice('REGULAR', 'WEEK', 'GBP')).toBeNull();
    expect(extraMapPrice('REGULAR', 'WEEK', 'GBP')).toBeNull();
    expect(planPrice('REGULAR', 'MONTH', 'JPY')).toBe(planPrice('REGULAR', 'MONTH', DEFAULT_CURRENCY));
  });

  it('reads a currency, and chooses the one an account sees', () => {
    expect(currencyOf('usd')).toBe('USD');
    expect(currencyOf(' Eur ')).toBe('EUR');
    expect(currencyOf('JPY')).toBeNull();
    expect(currencyOf(null)).toBeNull();
    // Billed in it: fixed, whatever else is asked
    expect(chooseCurrency({ billed: 'gbp', asked: 'USD', saved: 'EUR', guess: 'CAD' })).toBe('GBP');
    // Else the picker's choice, then the profile's, then the guess, then US dollars
    expect(chooseCurrency({ asked: 'USD', saved: 'EUR', guess: 'CAD' })).toBe('USD');
    expect(chooseCurrency({ saved: 'eur', guess: 'CAD' })).toBe('EUR');
    expect(chooseCurrency({ guess: 'CAD' })).toBe('CAD');
    expect(chooseCurrency({ asked: 'JPY' })).toBe('USD');
    expect(chooseCurrency()).toBe('USD');
  });
});

describe('subscriptions that count', () => {
  it('counts active, trialing and past_due only', () => {
    for (const status of ['active', 'trialing', 'past_due']) expect(subscriptionCounts({ status })).toBe(true);
    for (const status of ['canceled', 'unpaid', 'incomplete', 'incomplete_expired', 'paused', null]) {
      expect(subscriptionCounts({ status })).toBe(false);
    }
    expect(subscriptionCounts(null)).toBe(false);
  });

  it('pays for extra maps only while it counts', () => {
    expect(extraMapsPaid({ status: 'active', extraMaps: 3 })).toBe(3);
    expect(extraMapsPaid({ status: 'past_due', extraMaps: 2 })).toBe(2);
    expect(extraMapsPaid({ status: 'canceled', extraMaps: 3 })).toBe(0);
    expect(extraMapsPaid(null)).toBe(0);
    expect(extraMapsPaid({ status: 'active', extraMaps: -1 })).toBe(0);
  });
});

describe('extra maps given with a membership', () => {
  // 3 Dec 2026, the user's wish: Business for life on one map for some, First Class on three for others
  const grant = (extraMaps, startsAt, endsAt) => ({ plan: 'PREMIUM', extraMaps, startsAt: new Date(startsAt), endsAt: new Date(endsAt) });

  it('adds up the extra maps of every membership in force', () => {
    expect(extraMapsGiven([grant(2, '2026-01-01', '9999-12-31')], NOW)).toBe(2);
    expect(extraMapsGiven([grant(2, '2026-01-01', '9999-12-31'), grant(1, '2026-01-01', '2027-01-01')], NOW)).toBe(3);
    // A membership for one map gives none
    expect(extraMapsGiven([grant(0, '2026-01-01', '9999-12-31')], NOW)).toBe(0);
    expect(extraMapsGiven([{ plan: 'REGULAR', startsAt: new Date('2026-01-01'), endsAt: new Date('9999-12-31') }], NOW)).toBe(0);
  });

  it('gives none once a membership ends, or before it starts', () => {
    expect(extraMapsGiven([grant(2, '2025-01-01', '2026-01-01')], NOW)).toBe(0);
    expect(extraMapsGiven([grant(2, '2099-01-01', '9999-12-31')], NOW)).toBe(0);
    expect(extraMapsGiven([], NOW)).toBe(0);
    expect(extraMapsGiven(null, NOW)).toBe(0);
    expect(extraMapsGiven([grant(-3, '2026-01-01', '9999-12-31')], NOW)).toBe(0);
  });
});

// 31 Dec 2026, the bug hunt: an extra map costs the price set for the plan the account is on
// (26 Dec 2026, the user: "2.99 for economy and business and 3.99 for first class"), however it came
describe('extraMapsPlan', () => {
  const grant = (plan, { from = -1, to = 30 } = {}) => ({ plan, startsAt: new Date(NOW.getTime() + from * 86400000), endsAt: new Date(NOW.getTime() + to * 86400000) });

  it('is the subscription’s plan with nothing given', () => {
    expect(extraMapsPlan('FREE', [], NOW)).toBe('FREE');
    expect(extraMapsPlan('REGULAR', [], NOW)).toBe('REGULAR');
    expect(extraMapsPlan('PREMIUM', [], NOW)).toBe('PREMIUM');
  });

  it('is a free plan running when it’s better: a membership, a gift or a reward', () => {
    expect(extraMapsPlan('FREE', [grant('PREMIUM')], NOW)).toBe('PREMIUM');
    expect(extraMapsPlan('REGULAR', [grant('PREMIUM')], NOW)).toBe('PREMIUM');
    expect(extraMapsPlan('FREE', [grant('REGULAR'), grant('PREMIUM')], NOW)).toBe('PREMIUM');
    // A worse one changes nothing
    expect(extraMapsPlan('PREMIUM', [grant('REGULAR')], NOW)).toBe('PREMIUM');
  });

  it('counts no free plan ended or not started yet', () => {
    expect(extraMapsPlan('FREE', [grant('PREMIUM', { from: -40, to: -1 })], NOW)).toBe('FREE');
    expect(extraMapsPlan('REGULAR', [grant('PREMIUM', { from: 2, to: 30 })], NOW)).toBe('REGULAR');
  });
});

describe('effectivePlan', () => {
  const grant = (plan, startsAt, endsAt) => ({ plan, startsAt, endsAt });

  it('is FREE with nothing', () => {
    expect(effectivePlan({ now: NOW })).toEqual({ plan: 'FREE', source: 'FREE', grant: null });
    expect(effectivePlan({ subscription: null, grants: [], now: NOW })).toMatchObject({ plan: 'FREE', source: 'FREE' });
  });

  it('takes a subscription whose status counts', () => {
    expect(effectivePlan({ subscription: { plan: 'REGULAR', status: 'active' }, now: NOW })).toMatchObject({
      plan: 'REGULAR',
      source: 'STRIPE',
    });
    expect(effectivePlan({ subscription: { plan: 'PREMIUM', status: 'past_due' }, now: NOW }).plan).toBe('PREMIUM');
    expect(effectivePlan({ subscription: { plan: 'PREMIUM', status: 'canceled' }, now: NOW })).toMatchObject({
      plan: 'FREE',
      source: 'FREE',
    });
    expect(effectivePlan({ subscription: { plan: 'PREMIUM', status: 'unpaid' }, now: NOW }).plan).toBe('FREE');
  });

  it('a subscription that only pays for extra maps gives no plan', () => {
    expect(effectivePlan({ subscription: { plan: 'FREE', status: 'active', extraMaps: 2 }, now: NOW })).toMatchObject({
      plan: 'FREE',
      source: 'FREE',
    });
  });

  it('takes a grant only while it runs (start inclusive, end exclusive)', () => {
    const g = grant('PREMIUM', days(-1), days(30));
    expect(effectivePlan({ grants: [g], now: NOW })).toMatchObject({ plan: 'PREMIUM', source: 'COMPLIMENTARY', grant: g });
    expect(effectivePlan({ grants: [grant('PREMIUM', days(1), days(30))], now: NOW }).plan).toBe('FREE');
    expect(effectivePlan({ grants: [grant('PREMIUM', days(-30), NOW)], now: NOW }).plan).toBe('FREE');
    expect(effectivePlan({ grants: [grant('PREMIUM', NOW, days(1))], now: NOW }).plan).toBe('PREMIUM');
    expect(grantIsActive(grant('REGULAR', '2026-11-01T00:00:00Z', '2026-12-01T00:00:00Z'), NOW)).toBe(true);
  });

  it('takes the higher of the subscription and a grant', () => {
    const sub = { plan: 'REGULAR', status: 'active' };
    expect(effectivePlan({ subscription: sub, grants: [grant('PREMIUM', days(-1), days(1))], now: NOW })).toMatchObject({
      plan: 'PREMIUM',
      source: 'COMPLIMENTARY',
    });
    const premium = { plan: 'PREMIUM', status: 'active' };
    const result = effectivePlan({ subscription: premium, grants: [grant('REGULAR', days(-1), days(1))], now: NOW });
    expect(result).toMatchObject({ plan: 'PREMIUM', source: 'STRIPE' });
    // The grant is still reported, for the account page
    expect(result.grant).toMatchObject({ plan: 'REGULAR' });
  });

  it('prefers the subscription on a tie', () => {
    const result = effectivePlan({
      subscription: { plan: 'PREMIUM', status: 'active' },
      grants: [grant('PREMIUM', days(-1), days(1))],
      now: NOW,
    });
    expect(result).toMatchObject({ plan: 'PREMIUM', source: 'STRIPE' });
  });

  it('picks the best grant, the longest-running on a tie', () => {
    const short = grant('PREMIUM', days(-1), days(5));
    const long = grant('PREMIUM', days(-1), days(50));
    const lower = grant('REGULAR', days(-1), days(500));
    expect(effectivePlan({ grants: [short, lower, long], now: NOW }).grant).toBe(long);
  });

  it('ignores grants of unknown plans', () => {
    expect(effectivePlan({ grants: [grant('GOLD', days(-1), days(1))], now: NOW }).plan).toBe('FREE');
  });
});

describe('addMonths', () => {
  it('adds calendar months in UTC, ending a short month on its last day', () => {
    expect(addMonths(new Date('2026-11-16T12:00:00.000Z'), 12).toISOString()).toBe('2027-11-16T12:00:00.000Z');
    expect(addMonths(new Date('2027-01-31T08:00:00.000Z'), 1).toISOString()).toBe('2027-02-28T08:00:00.000Z');
    expect(addMonths(new Date('2028-01-31T08:00:00.000Z'), 1).toISOString()).toBe('2028-02-29T08:00:00.000Z');
    expect(addMonths(new Date('2026-12-15T00:00:00.000Z'), 36).toISOString()).toBe('2029-12-15T00:00:00.000Z');
  });
});

describe('mapSlots', () => {
  // 3 free maps (19 Nov 2026), all on the account's plan (25 Dec 2026, the user's wish: it was
  // the main one only, two more on Economy); each extra map, paid for or given, one more on it
  const map = (id, createdAt, extra = {}) => ({ id, isDefault: false, createdAt: new Date(createdAt), graceUntil: null, upgradedAt: null, ...extra });
  const home = map('home', '2026-01-01', { isDefault: true });

  it('keeps the default map on the plan, always, with room for two more', () => {
    const slots = mapSlots({ maps: [home], extraMapsPaid: 0, now: NOW });
    expect(slots).toMatchObject({ planIds: ['home'], economyIds: [], lockedIds: [], activeIds: ['home'], slots: 3, used: 1, canCreate: true });
    expect(slots.tiers).toEqual({ home: 'PLAN' });
  });

  it('gives an account three maps for free, all on its plan, none on Economy', () => {
    const maps = [home, map('a', '2026-02-01'), map('b', '2026-03-01')];
    const slots = mapSlots({ maps, extraMapsPaid: 0, now: NOW });
    expect(slots.planIds).toEqual(['home', 'a', 'b']);
    expect(slots.economyIds).toEqual([]);
    expect(slots.lockedIds).toEqual([]);
    expect(slots.tiers).toEqual({ home: 'PLAN', a: 'PLAN', b: 'PLAN' });
    expect(slots).toMatchObject({ slots: 3, used: 3, freeEconomyMaps: 0, canCreate: false });
    // An extra map paid for: room for a 4th, on the plan too
    expect(mapSlots({ maps, extraMapsPaid: 1, now: NOW })).toMatchObject({ slots: 4, canCreate: true });
  });

  it('puts the extra maps a membership gives on the plan, as paid ones, and both add up', () => {
    const maps = [home, map('a', '2026-02-01'), map('b', '2026-03-01'), map('c', '2026-04-01')];
    // None given: the 4th map is locked
    expect(mapSlots({ maps, extraMapsGiven: 0, now: NOW }).lockedIds).toEqual(['c']);
    const given = mapSlots({ maps, extraMapsPaid: 0, extraMapsGiven: 1, now: NOW });
    expect(given.planIds).toEqual(['home', 'a', 'b', 'c']);
    expect(given).toMatchObject({ slots: 4, used: 4, canCreate: false });
    // With one paid for as well, five
    expect(mapSlots({ maps, extraMapsPaid: 1, extraMapsGiven: 1, now: NOW })).toMatchObject({ slots: 5, canCreate: true });
  });

  it('puts the maps the owner chose to upgrade on the plan first, in the order chosen', () => {
    const maps = [home, map('a', '2026-02-01'), map('b', '2026-03-01', { upgradedAt: new Date('2026-06-01') }), map('c', '2026-04-01', { upgradedAt: new Date('2026-05-01') })];
    const none = mapSlots({ maps, extraMapsPaid: 0, now: NOW });
    expect(none.planIds.sort()).toEqual(['b', 'c', 'home']);
    expect(none.lockedIds).toEqual(['a']);
    expect(mapSlots({ maps, extraMapsPaid: 1, now: NOW }).lockedIds).toEqual([]);
  });

  it('locks maps beyond the free ones and those paid for (nothing is deleted)', () => {
    const maps = [map('c', '2026-03-01'), home, map('a', '2026-02-01'), map('b', '2026-02-15'), map('d', '2026-04-01')];
    const slots = mapSlots({ maps, extraMapsPaid: 1, now: NOW });
    expect(slots.planIds.sort()).toEqual(['a', 'b', 'c', 'home']);
    expect(slots.economyIds).toEqual([]);
    expect(slots.lockedIds).toEqual(['d']);
    expect(slots).toMatchObject({ slots: 4, used: 4, canCreate: false });
    expect(mapSlots({ maps, extraMapsPaid: 0, now: NOW }).lockedIds.sort()).toEqual(['c', 'd']);
  });

  it('keeps a map in its grace period on the plan without using a slot', () => {
    const graced = map('given', '2020-01-01', { graceUntil: days(10) });
    const maps = [home, graced, map('own', '2026-05-01'), map('own2', '2026-06-01')];
    const slots = mapSlots({ maps, extraMapsPaid: 0, now: NOW });
    expect(slots.planIds.sort()).toEqual(['given', 'home', 'own', 'own2']);
    expect(slots).toMatchObject({ used: 4, slots: 3, lockedIds: [], canCreate: false });
    expect(inGrace(graced, NOW)).toBe(true);
  });

  it('after its grace, a handed-over map queues behind the owner’s own maps', () => {
    const handed = map('given', '2020-01-01', { graceUntil: days(-1) });
    const maps = [home, handed, map('own', '2026-05-01'), map('own2', '2026-06-01')];
    const slots = mapSlots({ maps, extraMapsPaid: 0, now: NOW });
    expect(slots.planIds.sort()).toEqual(['home', 'own', 'own2']);
    expect(slots.lockedIds).toEqual(['given']);
    // Paying for another brings it back
    expect(mapSlots({ maps, extraMapsPaid: 1, now: NOW }).lockedIds).toEqual([]);
  });

  it('gives the included slots to the oldest maps when there is no default', () => {
    const maps = [map('b', '2026-03-01'), map('a', '2026-02-01'), map('d', '2026-05-01'), map('c', '2026-04-01')];
    const slots = mapSlots({ maps, extraMapsPaid: 0, now: NOW });
    expect(slots.planIds.sort()).toEqual(['a', 'b', 'c']);
    expect(slots.lockedIds).toEqual(['d']);
  });

  it('has room for the first map of an account with none', () => {
    expect(mapSlots({ maps: [], now: NOW })).toMatchObject({ used: 0, slots: 3, canCreate: true });
  });

  it('breaks createdAt ties by id, so the answer never flips', () => {
    const maps = [home, map('y', '2026-02-01'), map('z', '2026-02-01'), map('x', '2026-02-01')];
    expect(mapSlots({ maps, extraMapsPaid: 0, now: NOW }).planIds.sort()).toEqual(['home', 'x', 'y']);
    expect(mapSlots({ maps, extraMapsPaid: 0, now: NOW }).lockedIds).toEqual(['z']);
  });

  // graceIds (2 Jan 2027, the browser test run's findings 41 and 42): a map's grace date stays on
  // it, so only the maps their grace keeps on the plan are told they'll need paying for
  describe('graceIds', () => {
    const graced = (id, createdAt, daysLeft) => map(id, createdAt, { graceUntil: days(daysLeft) });

    it('names a map in grace that would be locked once its grace is over', () => {
      const maps = [home, map('own', '2026-05-01'), map('own2', '2026-06-01'), graced('given', '2020-01-01', 10)];
      expect(mapSlots({ maps, now: NOW }).graceIds).toEqual(['given']);
      // An extra map paid for makes room for it
      expect(mapSlots({ maps, extraMapsPaid: 1, now: NOW }).graceIds).toEqual([]);
    });

    it('names none with room for it: handed back to an owner with a free slot, or a slot freed since', () => {
      expect(mapSlots({ maps: [home, map('own', '2026-05-01'), graced('given', '2020-01-01', 10)], now: NOW }).graceIds).toEqual([]);
      expect(mapSlots({ maps: [home, graced('given', '2020-01-01', 10)], now: NOW }).graceIds).toEqual([]);
    });

    it('never names the main map, nor one whose grace is over', () => {
      expect(mapSlots({ maps: [{ ...home, graceUntil: days(10) }, map('a', '2026-02-01'), map('b', '2026-03-01')], now: NOW }).graceIds).toEqual([]);
      const over = [home, map('a', '2026-02-01'), map('b', '2026-03-01'), graced('given', '2020-01-01', -1)];
      const slots = mapSlots({ maps: over, now: NOW });
      expect(slots.graceIds).toEqual([]);
      expect(slots.lockedIds).toEqual(['given']);
    });

    it('with two in grace and room for one, names the one that loses the slot when both are over', () => {
      // Both came by transfer: the older keeps the last free slot
      const maps = [home, map('own', '2026-05-01'), graced('older', '2020-01-01', 30), graced('newer', '2021-01-01', 10)];
      expect(mapSlots({ maps, now: NOW }).graceIds).toEqual(['newer']);
    });
  });
});

// The browser test run's finding 41 (2 Jan 2027): the main map handed over, one of the owner's
// other maps becomes the main one, rather than a blank "My map" taking a free slot
describe('nextMainMap', () => {
  const map = (id, createdAt, extra = {}) => ({ id, isDefault: false, createdAt: new Date(createdAt), graceUntil: null, upgradedAt: null, ...extra });

  it('is the oldest of the owner’s own maps', () => {
    const maps = [map('dream', '2026-06-01'), map('work', '2026-03-01')];
    expect(nextMainMap(maps, NOW).id).toBe('work');
  });

  it('is null when the owner has no other map', () => {
    expect(nextMainMap([], NOW)).toBeNull();
    expect(nextMainMap(undefined, NOW)).toBeNull();
    expect(nextMainMap([map('home', '2026-01-01', { isDefault: true })], NOW)).toBeNull();
  });

  it('takes a map the owner chose to keep on their plan first, then their own before ones handed to them', () => {
    const chosen = map('chosen', '2026-08-01', { upgradedAt: new Date('2026-09-01') });
    const handed = map('handed', '2020-01-01', { graceUntil: days(-5) });
    const own = map('own', '2026-05-01');
    expect(nextMainMap([own, handed, chosen], NOW).id).toBe('chosen');
    expect(nextMainMap([handed, own], NOW).id).toBe('own');
    expect(nextMainMap([handed], NOW).id).toBe('handed');
  });

  it('leaves a map in a transfer’s grace till last, as it’s on the plan already', () => {
    const graced = map('graced', '2020-01-01', { graceUntil: days(10) });
    expect(nextMainMap([graced, map('own', '2026-05-01')], NOW).id).toBe('own');
    expect(nextMainMap([graced], NOW).id).toBe('graced');
  });

  it('keeps the same maps on the plan: the one it picks is the one the plan gives its first slot', () => {
    const maps = [map('a', '2026-02-01'), map('b', '2026-03-01'), map('c', '2026-04-01'), map('d', '2026-05-01')];
    const before = mapSlots({ maps, now: NOW });
    const next = nextMainMap(maps, NOW);
    const after = mapSlots({ maps: maps.map((m) => (m.id === next.id ? { ...m, isDefault: true } : m)), now: NOW });
    expect(next.id).toBe('a');
    expect(after.planIds).toEqual(before.planIds);
    expect(after.lockedIds).toEqual(['d']);
  });
});
