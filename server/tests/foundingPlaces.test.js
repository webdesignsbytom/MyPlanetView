import { describe, expect, it } from 'vitest';
import {
  FOUNDING_CHECKOUT_MINUTES,
  FOUNDING_HOLD_SLACK_MINUTES,
  FOUNDING_RETRY_DAYS,
  checkoutExpiresAt,
  checkoutHoldUntil,
  foundingApplies,
  foundingStanding,
  placeChangeFor,
  placeCounts,
  placeIsLive,
  placesLeft,
} from '../src/utils/foundingPlaces.js';
import { CURRENCIES, FOUNDING_PLACES, foundingPricesView, planPrice } from '../src/utils/constants/plans.js';

// The founding members' price (docs/API.md "Founding members' price"; job 14)

const NOW = new Date('2027-03-01T12:00:00Z');
const MINUTE = 60 * 1000;
const DAY = 24 * 60 * MINUTE;
const later = (ms) => new Date(NOW.getTime() + ms);
const earlier = (ms) => new Date(NOW.getTime() - ms);

describe("the founding members' prices", () => {
  // 15 Dec 2026, the user: a quarter off the usual prices, for the first 250
  it('are £4.49 / £35.99 for Business and £5.99 / £47.99 for First Class, for 250 places', () => {
    expect(FOUNDING_PLACES).toBe(250);
    expect(foundingPricesView('GBP')).toEqual({ REGULAR: { MONTH: 449, YEAR: 3599 }, PREMIUM: { MONTH: 599, YEAR: 4799 } });
  });

  // 19 Dec 2026, job 5: in each currency, a quarter off its own price
  it('are $5.99 / $44.99 and $7.49 / $59.99 in US dollars, the default currency', () => {
    expect(foundingPricesView()).toEqual({ REGULAR: { MONTH: 599, YEAR: 4499 }, PREMIUM: { MONTH: 749, YEAR: 5999 } });
    expect(foundingPricesView('USD')).toEqual(foundingPricesView());
  });

  it('takes a quarter off each usual price, to the penny below, in every currency', () => {
    for (const currency of CURRENCIES) {
      for (const plan of ['REGULAR', 'PREMIUM']) {
        for (const interval of ['MONTH', 'YEAR']) {
          const usual = planPrice(plan, interval, currency);
          const founding = planPrice(plan, interval, currency, { founding: true });
          expect(founding, `${currency} ${plan} ${interval}`).toBe(Math.floor(usual * 0.75));
        }
      }
    }
  });

  it('gives a plan its usual price, or the founding one when asked', () => {
    expect(planPrice('REGULAR', 'MONTH', 'GBP')).toBe(599);
    expect(planPrice('REGULAR', 'MONTH', 'GBP', { founding: true })).toBe(449);
    expect(planPrice('PREMIUM', 'YEAR', 'GBP', { founding: true })).toBe(4799);
    expect(planPrice('PREMIUM', 'YEAR', 'EUR', { founding: true })).toBe(5624);
    expect(planPrice('FREE', 'MONTH', 'GBP', { founding: true })).toBe(0);
    expect(planPrice('REGULAR', 'WEEK', 'GBP')).toBeNull();
  });
});

describe('placeCounts and placesLeft', () => {
  it('counts a paid place for good, and a held one until its hold runs out', () => {
    expect(placeCounts(null, NOW)).toBe(false);
    expect(placeCounts({ paidAt: earlier(DAY), holdUntil: null }, NOW)).toBe(true);
    expect(placeCounts({ paidAt: earlier(DAY), endedAt: NOW }, NOW)).toBe(true);
    expect(placeCounts({ paidAt: null, holdUntil: later(MINUTE) }, NOW)).toBe(true);
    expect(placeCounts({ paidAt: null, holdUntil: NOW }, NOW)).toBe(false);
    expect(placeCounts({ paidAt: null, holdUntil: null }, NOW)).toBe(false);
  });

  it('leaves 250 less those taken, never below 0', () => {
    expect(placesLeft(0)).toBe(250);
    expect(placesLeft(137)).toBe(113);
    expect(placesLeft(249)).toBe(1);
    expect(placesLeft(250)).toBe(0);
    expect(placesLeft(253)).toBe(0);
    expect(placesLeft(undefined)).toBe(250);
  });
});

describe('foundingStanding and foundingApplies', () => {
  it("says what an account's place means for it", () => {
    expect(foundingStanding(null, NOW)).toBeNull();
    expect(foundingStanding({ paidAt: earlier(DAY) }, NOW)).toBe('MEMBER');
    expect(foundingStanding({ paidAt: earlier(DAY), endedAt: NOW }, NOW)).toBe('LOST');
    expect(foundingStanding({ paidAt: null, holdUntil: later(DAY) }, NOW)).toBe('HELD');
    expect(foundingStanding({ paidAt: null, holdUntil: earlier(MINUTE) }, NOW)).toBeNull();
    expect(placeIsLive({ paidAt: earlier(DAY) }, NOW)).toBe(true);
    expect(placeIsLive({ paidAt: null, holdUntil: later(DAY) }, NOW)).toBe(true);
    expect(placeIsLive({ paidAt: earlier(DAY), endedAt: NOW }, NOW)).toBe(false);
  });

  it('gives the price to a live place whatever is left, never to a lost one, and to anyone else while places are left', () => {
    expect(foundingApplies({ paidAt: earlier(DAY) }, 0, NOW)).toBe(true);
    expect(foundingApplies({ paidAt: null, holdUntil: later(DAY) }, 0, NOW)).toBe(true);
    expect(foundingApplies({ paidAt: earlier(DAY), endedAt: NOW }, 400, NOW)).toBe(false);
    expect(foundingApplies(null, 1, NOW)).toBe(true);
    expect(foundingApplies(null, 0, NOW)).toBe(false);
    expect(foundingApplies({ paidAt: null, holdUntil: earlier(MINUTE) }, 3, NOW)).toBe(true);
  });
});

describe("a Checkout's hold", () => {
  it('outlasts the Checkout by a few minutes, so a payment in its last minute still finds the place', () => {
    expect(checkoutExpiresAt(NOW)).toEqual(later(FOUNDING_CHECKOUT_MINUTES * MINUTE));
    expect(checkoutHoldUntil(NOW)).toEqual(later((FOUNDING_CHECKOUT_MINUTES + FOUNDING_HOLD_SLACK_MINUTES) * MINUTE));
    expect(checkoutHoldUntil(NOW) > checkoutExpiresAt(NOW)).toBe(true);
  });
});

describe('placeChangeFor', () => {
  const held = { paidAt: null, holdUntil: later(DAY), subscriptionRef: 'sub_1', endedAt: null };
  const paid = { paidAt: earlier(DAY), holdUntil: null, subscriptionRef: 'sub_1', endedAt: null };

  it('holds a founding trial until it ends and a month after', () => {
    const periodEnd = later(30 * DAY);
    expect(placeChangeFor(null, { founding: true, paid: false, periodEnd, ref: 'sub_1' }, NOW)).toEqual({
      action: 'hold',
      holdUntil: new Date(periodEnd.getTime() + FOUNDING_RETRY_DAYS * DAY),
    });
    // No period end known: from now
    expect(placeChangeFor(held, { founding: true, paid: false, ref: 'sub_1' }, NOW).holdUntil).toEqual(later(FOUNDING_RETRY_DAYS * DAY));
  });

  it('counts a place for good once a founding payment is taken', () => {
    expect(placeChangeFor(held, { founding: true, paid: true, ref: 'sub_1' }, NOW)).toEqual({ action: 'pay' });
    expect(placeChangeFor(null, { founding: true, paid: true, ref: 'sub_1' }, NOW)).toEqual({ action: 'pay' });
    // A member whose renewal is being retried changes nothing
    expect(placeChangeFor(paid, { founding: true, paid: false, ref: 'sub_1' }, NOW)).toEqual({ action: null });
  });

  it('gives an unpaid place back when its subscription ends (a cancelled trial), and ends a paid one for good', () => {
    expect(placeChangeFor(held, { ended: true, ref: 'sub_1' }, NOW)).toEqual({ action: 'release' });
    expect(placeChangeFor(paid, { ended: true, ref: 'sub_1' }, NOW)).toEqual({ action: 'end' });
    expect(placeChangeFor({ ...paid, endedAt: NOW }, { ended: true, ref: 'sub_1' }, NOW)).toEqual({ action: null });
  });

  it("ignores another subscription's end (a duplicate cancelled, an old one)", () => {
    expect(placeChangeFor(paid, { ended: true, ref: 'sub_other' }, NOW)).toEqual({ action: null });
    expect(placeChangeFor(held, { ended: true, ref: null }, NOW)).toEqual({ action: null });
    expect(placeChangeFor(null, { ended: true, ref: 'sub_1' }, NOW)).toEqual({ action: null });
  });

  it('keeps the place on a change of plan off the founding price, and never brings back a lost one', () => {
    expect(placeChangeFor(paid, { founding: false, paid: true, ref: 'sub_1' }, NOW)).toEqual({ action: null });
    expect(placeChangeFor({ ...paid, endedAt: NOW }, { founding: true, paid: true, ref: 'sub_2' }, NOW)).toEqual({ action: null });
  });
});
