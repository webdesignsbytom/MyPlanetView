// @vitest-environment node
// The price numbers (docs/history/HISTORY.md job 21): the card's words, the mock's copy of the server's
// counting (the same inputs give the same answers), and the mock's made-up year.
import { describe, expect, it } from 'vitest';
import * as server from '../../../../../server/src/utils/priceNumbers.js';
import * as client from '@/utils/admin/priceNumberRules';
import { aimWords, leftShare, monthLongWords, monthWords, overAim, paidShare, planName, splitWords, trialingWords } from '@/utils/admin/priceNumbers';
import { mockPriceNumbers } from '@/dev/mock/priceNumbers';

const NOW = new Date('2027-01-10T09:00:00Z');
const INPUT = {
  subscriptions: [
    { plan: 'REGULAR', interval: 'MONTH', status: 'active', cancelAtPeriodEnd: false, _count: { _all: 4 } },
    { plan: 'REGULAR', interval: 'YEAR', status: 'past_due', cancelAtPeriodEnd: true, _count: { _all: 1 } },
    { plan: 'PREMIUM', interval: 'YEAR', status: 'trialing', cancelAtPeriodEnd: false, _count: { _all: 2 } },
    { plan: 'FREE', interval: 'MONTH', status: 'active', cancelAtPeriodEnd: false, _count: { _all: 7 } },
    { plan: 'PREMIUM', interval: 'MONTH', status: 'canceled', cancelAtPeriodEnd: false, _count: { _all: 3 } },
  ],
  trials: {
    recent: [{ plan: 'PREMIUM', outcome: null, _count: { _all: 2 } }],
    allTime: [
      { plan: 'PREMIUM', outcome: null, _count: { _all: 2 } },
      { plan: 'REGULAR', outcome: 'PAID', _count: { _all: 5 } },
      { plan: 'REGULAR', outcome: 'CANCELLED', _count: { _all: 4 } },
    ],
  },
  runs: [
    { plan: 'REGULAR', interval: 'MONTH', paidAt: new Date('2026-03-04T00:00:00Z'), endedAt: new Date('2026-12-31T23:00:00Z') },
    { plan: 'PREMIUM', interval: 'YEAR', paidAt: new Date('2026-12-31T23:59:59Z'), endedAt: null },
    { plan: 'REGULAR', interval: 'YEAR', paidAt: new Date('2027-01-01T00:00:00Z'), endedAt: new Date('2027-01-09T00:00:00Z') },
    { plan: 'FREE', interval: 'MONTH', paidAt: new Date('2026-06-01T00:00:00Z'), endedAt: null },
    { plan: 'REGULAR', interval: 'MONTH', paidAt: new Date('2025-11-01T00:00:00Z'), endedAt: null },
  ],
};

describe('the mock’s copy of the server’s counting', () => {
  it('gives the server’s answers', () => {
    expect(client.priceNumbersView(INPUT, NOW)).toEqual(server.priceNumbersView(INPUT, NOW));
    expect(client.LEAVING_AIM).toBe(server.LEAVING_AIM);
    expect(client.PRICE_NUMBER_MONTHS).toBe(server.PRICE_NUMBER_MONTHS);
    expect(client.RECENT_TRIAL_DAYS).toBe(server.RECENT_TRIAL_DAYS);
    expect(client.PAYING_STATUSES).toEqual(server.PAYING_STATUSES);
  });

  it('gives the server’s answers with nothing at all', () => {
    expect(client.priceNumbersView({}, NOW)).toEqual(server.priceNumbersView({}, NOW));
  });
});

describe('the card’s words', () => {
  it('names the plans and months', () => {
    expect(planName('REGULAR')).toBe('Business');
    expect(planName('PREMIUM')).toBe('First Class');
    expect(monthWords('2026-12')).toBe('Dec 2026');
    expect(monthLongWords('2027-01')).toBe('January 2027');
    expect(aimWords(0.05)).toBe('under 5% a month');
  });

  it('says who a count was, leaving out what’s none', () => {
    expect(splitWords({ total: 3, byPlan: { REGULAR: 2, PREMIUM: 1 }, byInterval: { MONTH: 2, YEAR: 1 } })).toBe('Business 2, First Class 1 · 2 monthly, 1 yearly');
    expect(splitWords({ total: 1, byPlan: { REGULAR: 0, PREMIUM: 1 }, byInterval: { MONTH: 0, YEAR: 1 } })).toBe('First Class 1 · 1 yearly');
    expect(splitWords({ total: 0, byPlan: { REGULAR: 0, PREMIUM: 0 }, byInterval: { MONTH: 0, YEAR: 0 } })).toBe('');
  });

  it('gives the share who left against the aim, never with nobody paying', () => {
    const month = (payingAtStart, left) => ({ payingAtStart, left: { total: left } });
    expect(leftShare(month(40, 1))).toBe('3%');
    expect(overAim(month(40, 1), 0.05)).toBe(false);
    expect(overAim(month(40, 3), 0.05)).toBe(true);
    expect(leftShare(month(0, 1))).toBe('–');
    expect(overAim(month(0, 1), 0.05)).toBe(false);
  });

  it('gives the trials that paid of those ended, and those in a trial now', () => {
    expect(paidShare({ paid: 3, cancelled: 1 })).toBe('75%');
    expect(paidShare({ paid: 0, cancelled: 0 })).toBe('–');
    expect(trialingWords({ total: 3, plans: [{ plan: 'REGULAR', count: 2 }, { plan: 'PREMIUM', count: 1 }] })).toBe('3 (Business 2, First Class 1)');
    expect(trialingWords({ total: 0, plans: [] })).toBe('None');
  });
});

describe('mock mode’s numbers', () => {
  it('counts the store’s own subscriptions and trials on top of a made-up year', () => {
    const db = {
      subscriptions: [{ plan: 'REGULAR', interval: 'MONTH', status: 'active', cancelAtPeriodEnd: false }],
      planTrials: [{ plan: 'PREMIUM', startedAt: '2027-01-08T00:00:00Z' }],
    };
    const view = mockPriceNumbers(db, NOW);
    const without = mockPriceNumbers({}, NOW);
    expect(view.members.total.MONTH).toBe(without.members.total.MONTH + 1);
    expect(view.trials.recent.total.running).toBe(without.trials.recent.total.running + 1);
    expect(view.months).toHaveLength(12);
    expect(view.months.some((month) => month.joined.total > 0)).toBe(true);
    expect(view.months.some((month) => month.left.total > 0)).toBe(true);
    expect(view.members.total.total).toBeGreaterThan(0);
  });
});
