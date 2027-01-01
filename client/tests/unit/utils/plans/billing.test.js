import { afterEach, describe, expect, it, vi } from 'vitest';
import {
  FIRST_INTERVAL,
  REFUND_DAYS,
  billingFrom,
  extraMapPrice,
  extraMapSentence,
  forgetPendingMap,
  goToUrl,
  hasSubscription,
  intervalPriceText,
  newMapPriceText,
  monthsFreeWords,
  perMonthPrice,
  planCardLabel,
  planPrice,
  plansMonthsFreeWords,
  priceText,
  readPendingMap,
  savePendingMap,
  yearlyMonthText,
  yearlyPerMonth,
} from '@/utils/plans/billing';

afterEach(() => vi.useRealTimers());

describe('hasSubscription', () => {
  it('counts a subscription until it has ended', () => {
    for (const status of ['active', 'trialing', 'past_due', 'unpaid', 'incomplete', 'paused']) expect(hasSubscription({ status })).toBe(true);
    expect(hasSubscription({ status: 'canceled' })).toBe(false);
    expect(hasSubscription({ status: 'incomplete_expired' })).toBe(false);
    expect(hasSubscription({ status: null })).toBe(false);
    expect(hasSubscription(null)).toBe(false);
  });
});

describe('prices', () => {
  it('words a price and its interval', () => {
    expect(priceText(499, 'MONTH', 'GBP')).toBe('£4.99 a month');
    expect(priceText(4900, 'YEAR', 'GBP')).toBe('£49.00 a year');
    expect(priceText(399, undefined, 'GBP')).toBe('£3.99');
    expect(priceText(1049, 'MONTH', 'CAD')).toBe('C$10.49 a month');
    expect(REFUND_DAYS).toBe(14);
  });

  // 19 Dec 2026, the user's wish: the yearly price first, as a monthly figure
  it('shows a yearly price as its month, rounded up to the penny, with the year’s total', () => {
    expect(FIRST_INTERVAL).toBe('YEAR');
    expect(yearlyPerMonth(4799)).toBe(400);
    // Never less than it is: £63.99 a year is £5.3325 a month
    expect(yearlyPerMonth(6399)).toBe(534);
    expect(yearlyPerMonth(1200)).toBe(100);
    expect(perMonthPrice(4799, 'GBP')).toBe('£4.00');
    expect(perMonthPrice(6399, 'GBP')).toBe('£5.34');
    expect(perMonthPrice(5999, 'USD')).toBe('$5.00');
    expect(perMonthPrice(10999, 'CAD')).toBe('C$9.17');
    expect(yearlyMonthText(4799, 'GBP')).toBe('£4.00 a month, paid yearly');
    expect(intervalPriceText(4799, 'YEAR', 'GBP')).toBe('£4.00 a month, paid yearly (£47.99 a year)');
    expect(intervalPriceText(599, 'MONTH', 'GBP')).toBe('£5.99 a month');
  });

  it('takes the server’s prices when it sent them, else the constants', () => {
    expect(planPrice(null, 'REGULAR', 'MONTH')).toBe(599);
    expect(planPrice({ prices: { plans: { REGULAR: { MONTH: 550 } } } }, 'REGULAR', 'MONTH')).toBe(550);
    expect(extraMapPrice({ plan: 'PREMIUM' }, 'YEAR')).toBe(3900);
    expect(extraMapPrice({ plan: 'PREMIUM', prices: { extraMap: { PREMIUM: { YEAR: 6000 } } } }, 'YEAR')).toBe(6000);
    expect(extraMapPrice(null, 'MONTH')).toBe(299);
  });

  // 15 Dec 2026, the user: a plan's year four months free; an extra map's still about two
  it('says what paying yearly saves, in whole months', () => {
    expect(monthsFreeWords({ MONTH: 599, YEAR: 4799 })).toBe('about four months free');
    expect(monthsFreeWords({ MONTH: 799, YEAR: 6399 })).toBe('about four months free');
    expect(monthsFreeWords({ MONTH: 449, YEAR: 3599 })).toBe('about four months free');
    expect(monthsFreeWords({ MONTH: 399, YEAR: 3900 })).toBe('about two months free');
    expect(monthsFreeWords({ MONTH: 299, YEAR: 2900 })).toBe('about two months free');
    expect(monthsFreeWords({ MONTH: 1000, YEAR: 11000 })).toBe('about one month free');
    expect(monthsFreeWords({ MONTH: 1000, YEAR: 11800 })).toBeNull();
    expect(monthsFreeWords({ MONTH: 0, YEAR: 0 })).toBeNull();
    expect(monthsFreeWords(null)).toBeNull();
  });

  it('says what a year saves on the paid plans at the prices the account would pay', () => {
    expect(plansMonthsFreeWords(null)).toBe('about four months free');
    const founding = { applies: true, prices: { REGULAR: { MONTH: 449, YEAR: 3599 }, PREMIUM: { MONTH: 599, YEAR: 4799 } } };
    expect(plansMonthsFreeWords({ founding })).toBe('about four months free');
    // Plans that save different amounts: nothing said for both
    expect(plansMonthsFreeWords({ prices: { plans: { REGULAR: { MONTH: 599, YEAR: 5990 }, PREMIUM: { MONTH: 799, YEAR: 6399 } } } })).toBeNull();
  });

  it('says what an extra map costs on the account’s plan', () => {
    expect(extraMapSentence({ plan: 'FREE' })).toBe('An extra map is £2.99 a month or £29.00 a year.');
    expect(extraMapSentence({ plan: 'PREMIUM' })).toBe('An extra map is £3.99 a month or £39.00 a year.');
  });

  // 2 Jan 2027, the browser test run's finding 35, the user's wish: "create map button should say
  // create new map for £xxx" once every map slot is used
  it('says what the next map costs only while every map slot is used, as the extra-map dialog charges it', () => {
    // Room for one, or not known yet: nothing
    expect(newMapPriceText(null)).toBeNull();
    expect(newMapPriceText({ plan: 'FREE', currency: 'GBP', canCreateMap: true })).toBeNull();
    expect(newMapPriceText({ plan: 'FREE', currency: 'GBP' })).toBeNull();
    // No subscription: the yearly price the dialog starts on
    expect(newMapPriceText({ plan: 'FREE', currency: 'GBP', canCreateMap: false })).toBe('£29.00 a year');
    expect(newMapPriceText({ plan: 'PREMIUM', currency: 'GBP', canCreateMap: false })).toBe('£39.00 a year');
    // A subscription: its own interval, as the extra map goes on it
    expect(newMapPriceText({ plan: 'REGULAR', currency: 'GBP', status: 'active', interval: 'MONTH', canCreateMap: false })).toBe('£2.99 a month');
    expect(newMapPriceText({ plan: 'PREMIUM', currency: 'GBP', status: 'active', interval: 'YEAR', canCreateMap: false })).toBe('£39.00 a year');
    // The server's prices and currency win
    expect(newMapPriceText({ plan: 'FREE', currency: 'GBP', canCreateMap: false, prices: { currency: 'GBP', extraMap: { FREE: { YEAR: 3100 } } } })).toBe('£31.00 a year');
    expect(newMapPriceText({ plan: 'FREE', currency: 'USD', canCreateMap: false })).toMatch(/^\$\d+\.\d{2} a year$/);
  });

  it('takes the new billing from an answer, else null', () => {
    expect(billingFrom({ billing: { plan: 'REGULAR' } })).toEqual({ plan: 'REGULAR' });
    expect(billingFrom({ url: 'https://checkout.example' })).toBeNull();
    expect(billingFrom(undefined)).toBeNull();
  });
});

describe('goToUrl', () => {
  it('sends the browser to the address', () => {
    goToUrl('#account-plan');
    expect(window.location.hash).toBe('#account-plan');
  });
});

describe('the new map waiting for its payment', () => {
  it('keeps it for the same account for an hour', () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-11-22T10:00:00Z'));
    savePendingMap('u1', { name: 'Japan 2027', groupType: 'SOLO' });
    expect(readPendingMap('u1')).toEqual({ name: 'Japan 2027', groupType: 'SOLO' });
    expect(readPendingMap('u2')).toBeNull();
    vi.setSystemTime(new Date('2026-11-22T11:00:00Z'));
    expect(readPendingMap('u1')).not.toBeNull();
    vi.setSystemTime(new Date('2026-11-22T11:00:00.001Z'));
    expect(readPendingMap('u1')).toBeNull();
  });

  it('is in this tab’s session storage, and goes when forgotten', () => {
    savePendingMap('u1', { name: 'A' });
    expect(JSON.parse(sessionStorage.getItem('mpv:pendingNewMap'))).toMatchObject({ userId: 'u1', body: { name: 'A' } });
    forgetPendingMap();
    expect(readPendingMap('u1')).toBeNull();
  });

  it('ignores a kept body with no name, or one that isn’t JSON', () => {
    sessionStorage.setItem('mpv:pendingNewMap', JSON.stringify({ userId: 'u1', body: { name: 5 }, savedAt: Date.now() }));
    expect(readPendingMap('u1')).toBeNull();
    sessionStorage.setItem('mpv:pendingNewMap', '{oops');
    expect(readPendingMap('u1')).toBeNull();
  });
});

describe('planCardLabel', () => {
  it('signed out, each card starts a map', () => {
    expect(planCardLabel({ planId: 'FREE', signedIn: false })).toBe('Start your map');
    expect(planCardLabel({ planId: 'REGULAR', signedIn: false, currentPlan: 'REGULAR' })).toBe('Start with Business');
  });

  it('signed in, the account’s plan is "Your plan", a lower one "Move to", a higher one "Choose"', () => {
    expect(planCardLabel({ planId: 'REGULAR', signedIn: true, currentPlan: 'REGULAR' })).toBe('Your plan');
    expect(planCardLabel({ planId: 'FREE', signedIn: true, currentPlan: 'PREMIUM' })).toBe('Move to Economy');
    expect(planCardLabel({ planId: 'REGULAR', signedIn: true, currentPlan: 'PREMIUM' })).toBe('Move to Business');
    expect(planCardLabel({ planId: 'PREMIUM', signedIn: true, currentPlan: 'FREE' })).toBe('Choose First Class');
    expect(planCardLabel({ planId: 'FREE', signedIn: true, currentPlan: 'FREE' })).toBe('Your plan');
  });

  it('signed in with the plan not known yet, every card is "Choose"', () => {
    expect(planCardLabel({ planId: 'FREE', signedIn: true })).toBe('Choose Economy');
    expect(planCardLabel({ planId: 'PREMIUM', signedIn: true, currentPlan: null })).toBe('Choose First Class');
  });

  // 21 Dec 2026, the user's report: "Move to Business" on a First Class for life account led nowhere
  it('a plan given as a membership has no "Move to" a lower plan: paid, it has', () => {
    const given = { signedIn: true, currentPlan: 'PREMIUM', planSource: 'COMPLIMENTARY' };
    expect(planCardLabel({ ...given, planId: 'FREE' })).toBe(null);
    expect(planCardLabel({ ...given, planId: 'REGULAR' })).toBe(null);
    expect(planCardLabel({ ...given, planId: 'PREMIUM' })).toBe('Your plan');
    expect(planCardLabel({ signedIn: true, currentPlan: 'REGULAR', planSource: 'COMPLIMENTARY', planId: 'PREMIUM' })).toBe('Choose First Class');
    const paid = { signedIn: true, currentPlan: 'PREMIUM', planSource: 'STRIPE' };
    expect(planCardLabel({ ...paid, planId: 'REGULAR' })).toBe('Move to Business');
    expect(planCardLabel({ ...paid, planId: 'FREE' })).toBe('Move to Economy');
  });
});
