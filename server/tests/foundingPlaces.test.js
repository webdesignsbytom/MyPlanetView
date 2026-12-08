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
import { FOUNDING_PLACES, PLANS, foundingPricesView, planPricePence } from '../src/utils/constants/plans.js';

// The founding members' price (docs/API.md "Founding members' price"; job 14)

const NOW = new Date('2027-03-01T12:00:00Z');
const MINUTE = 60 * 1000;
const DAY = 24 * 60 * MINUTE;
const later = (ms) => new Date(NOW.getTime() + ms);
const earlier = (ms) => new Date(NOW.getTime() - ms);

describe("the founding members' prices", () => {
  it('are £3.99 / £39 for Business and £7.99 / £79 for First Class, for 500 places', () => {
    expect(FOUNDING_PLACES).toBe(500);
    expect(PLANS.REGULAR.foundingPrice).toEqual({ MONTH: 399, YEAR: 3900 });
    expect(PLANS.PREMIUM.foundingPrice).toEqual({ MONTH: 799, YEAR: 7900 });
    expect(foundingPricesView()).toEqual({ REGULAR: { MONTH: 399, YEAR: 3900 }, PREMIUM: { MONTH: 799, YEAR: 7900 } });
  });

  it('gives a plan its usual price, or the founding one when asked', () => {
    expect(planPricePence('REGULAR', 'MONTH')).toBe(499);
    expect(planPricePence('REGULAR', 'MONTH', { founding: true })).toBe(399);
    expect(planPricePence('PREMIUM', 'YEAR', { founding: true })).toBe(7900);
    expect(planPricePence('FREE', 'MONTH', { founding: true })).toBe(0);
    expect(planPricePence('REGULAR', 'WEEK')).toBeNull();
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

  it('leaves 500 less those taken, never below 0', () => {
    expect(placesLeft(0)).toBe(500);
    expect(placesLeft(137)).toBe(363);
    expect(placesLeft(499)).toBe(1);
    expect(placesLeft(500)).toBe(0);
    expect(placesLeft(503)).toBe(0);
    expect(placesLeft(undefined)).toBe(500);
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
