// @vitest-environment node
// Free trials (src/utils/plans/trials.js; docs/API.md "Free trials"; 7 Dec 2026, the user's
// wishes, and a trial takes a card): the rules are the server's (server/src/utils/trials.js),
// copied for the mock and the pages, so they're compared case by case; then the site's words.
import { describe, expect, it } from 'vitest';
import * as serverCards from '../../../../../server/src/utils/trialCards.js';
import * as server from '../../../../../server/src/utils/trials.js';
import {
  TRIAL_DAYS,
  TRIAL_NOTICE_DAYS,
  TRIAL_PROMISE,
  TRIAL_REFUSAL_SHOWN_HOURS,
  TRIAL_REFUSED_TEXT,
  daysLeftWords,
  hasPaidForPlan,
  runningTrial,
  trialChoices,
  trialDaysLeft,
  trialEndsAt,
  trialNoteText,
  trialNoticeDue,
  trialPriceText,
  trialPromise,
  trialDaysFor,
  trialPromiseText,
  trialRefusalView,
  trialStartedText,
  trialThenText,
  tryLabel,
} from '@/utils/plans/trials';

const NOW = new Date('2026-12-07T08:00:00Z');
const DAY = 24 * 60 * 60 * 1000;
const inDays = (days) => new Date(NOW.getTime() + days * DAY);

// One free trial per card (26 Dec 2026): the pages' notice, as the server's utils/trialCards.js
describe('a refused trial’s notice, as the server’s', () => {
  it('the same window, and the same answer for each case', () => {
    expect(TRIAL_REFUSAL_SHOWN_HOURS).toBe(serverCards.TRIAL_REFUSAL_SHOWN_HOURS);
    const now = new Date('2026-12-26T12:00:00Z');
    const HOUR = 60 * 60 * 1000;
    const cases = [
      [{ refusedAt: new Date(now.getTime() - 2 * HOUR) }, {}],
      [{ refusedAt: new Date(now.getTime() - 24 * HOUR) }, {}],
      [{ refusedAt: new Date(now.getTime() - 24 * HOUR - 1) }, {}],
      [{ refusedAt: new Date(now.getTime() - HOUR) }, { hasSubscription: true }],
      [{ refusedAt: null }, {}],
      [null, {}],
      [{ refusedAt: 'not a date' }, {}],
    ];
    for (const [latest, options] of cases) expect(trialRefusalView(latest, now, options)).toEqual(serverCards.trialRefusalView(latest, now, options));
    expect(trialRefusalView(cases[0][0], now)).toEqual({ at: cases[0][0].refusedAt.toISOString() });
  });

  it('says nothing was charged and that each card has one free trial', () => {
    expect(TRIAL_REFUSED_TEXT).toMatch(/wasn’t started and nothing was charged/);
    expect(TRIAL_REFUSED_TEXT).toMatch(/Each card has one free trial/);
  });
});

describe('the rules, as the server’s', () => {
  it('the same constants', () => {
    expect(TRIAL_DAYS).toBe(server.TRIAL_DAYS);
    expect(TRIAL_NOTICE_DAYS).toEqual(server.TRIAL_NOTICE_DAYS);
    expect(trialEndsAt(NOW)).toEqual(server.trialEndsAt(NOW));
  });

  it('trialChoices: Economy two, Business one, First Class none; never one tried, or one paid for', () => {
    const cases = [
      {},
      { plan: 'FREE' },
      { plan: 'REGULAR' },
      { plan: 'PREMIUM' },
      { plan: 'FREE', triedPlans: ['REGULAR'] },
      { plan: 'FREE', triedPlans: ['REGULAR', 'PREMIUM'] },
      { plan: 'REGULAR', triedPlans: ['PREMIUM'] },
      { plan: 'FREE', subscriptionPlan: 'REGULAR' },
      { plan: 'FREE', subscriptionPlan: 'PREMIUM' },
      { plan: 'FREE', subscriptionPlan: 'FREE' },
      { plan: 'REGULAR', subscriptionPlan: 'REGULAR' },
      { plan: 'REGULAR', subscriptionPlan: 'REGULAR', paidBefore: true },
      { plan: 'FREE', subscriptionPlan: 'REGULAR', paidBefore: true },
      { plan: 'FREE', paidBefore: true },
      { plan: 'FREE', paidBefore: false },
    ];
    for (const input of cases) expect(trialChoices(input), JSON.stringify(input)).toEqual(server.trialChoices(input));
    expect(trialChoices({ plan: 'FREE' })).toEqual(['REGULAR', 'PREMIUM']);
    expect(trialChoices({ plan: 'REGULAR' })).toEqual(['PREMIUM']);
    expect(trialChoices({ plan: 'PREMIUM' })).toEqual([]);
    // Paid for a plan once (28 Dec 2026): no trial, ever
    expect(trialChoices({ plan: 'REGULAR', paidBefore: true })).toEqual([]);
  });

  it('hasPaidForPlan', () => {
    const cases = [
      {},
      { paidRun: true },
      { subscription: { plan: 'REGULAR', status: 'active' } },
      { subscription: { plan: 'PREMIUM', status: 'past_due' } },
      { subscription: { plan: 'REGULAR', status: 'trialing' } },
      { subscription: { plan: 'FREE', status: 'active' } },
      { subscription: { plan: 'REGULAR', status: 'canceled' } },
      { paidRun: false, subscription: null },
    ];
    for (const input of cases) expect(hasPaidForPlan(input), JSON.stringify(input)).toBe(server.hasPaidForPlan(input));
    expect(hasPaidForPlan({ subscription: { plan: 'REGULAR', status: 'active' } })).toBe(true);
    expect(hasPaidForPlan({ subscription: { plan: 'REGULAR', status: 'trialing' } })).toBe(false);
  });

  it('trialDaysLeft', () => {
    for (const at of [inDays(12), inDays(0.1), inDays(-1), inDays(30), NOW]) {
      expect(trialDaysLeft(at, NOW)).toBe(server.trialDaysLeft(at, NOW));
    }
  });

  it('the trial running is the subscription in its trial, until the first payment', () => {
    const sub = (fields) => ({ plan: 'PREMIUM', status: 'trialing', interval: 'MONTH', cancelAtPeriodEnd: false, currentPeriodEnd: inDays(20), ...fields });
    const cases = [
      null,
      sub(),
      sub({ interval: 'YEAR' }),
      sub({ cancelAtPeriodEnd: true }),
      sub({ status: 'active' }),
      sub({ status: 'past_due' }),
      sub({ plan: 'FREE' }),
      sub({ currentPeriodEnd: inDays(-1) }),
      sub({ currentPeriodEnd: null }),
      sub({ interval: undefined }),
      sub({ currentPeriodEnd: inDays(20).toISOString() }),
    ];
    for (const input of cases) expect(runningTrial(input, NOW), JSON.stringify(input)).toEqual(server.runningTrial(input, NOW));
    expect(runningTrial(sub(), NOW)).toEqual({ plan: 'PREMIUM', endsAt: inDays(20), interval: 'MONTH', cancelling: false });
    expect(runningTrial(sub({ cancelAtPeriodEnd: true }), NOW).cancelling).toBe(true);
    expect(runningTrial(sub({ status: 'active' }), NOW)).toBeNull();
  });

  it('trialNoticeDue', () => {
    const at = (days, sent = {}) => ({ endsAt: inDays(days), weekNoticeAt: null, dayNoticeAt: null, ...sent });
    for (const row of [at(8), at(7), at(3, { weekNoticeAt: NOW }), at(0.5, { weekNoticeAt: NOW }), at(0.5, { dayNoticeAt: NOW }), at(1), at(-1)]) {
      expect(trialNoticeDue(row, NOW)).toBe(server.trialNoticeDue(row, NOW));
    }
  });

  it('the price the trial’s end charges', () => {
    for (const plan of ['REGULAR', 'PREMIUM', 'FREE']) {
      for (const interval of ['MONTH', 'YEAR', undefined]) {
        for (const founding of [false, true]) {
          expect(trialPriceText(plan, interval, founding)).toBe(server.trialPriceText(plan, interval, founding));
          // A special offer's price (31 Dec 2026, the bug hunt), in any currency
          for (const percentOff of [null, 0, 25]) {
            for (const currency of ['GBP', 'EUR']) {
              expect(trialPriceText(plan, interval, founding, currency, percentOff)).toBe(server.trialPriceText(plan, interval, founding, currency, percentOff));
            }
          }
        }
      }
    }
    expect(trialPriceText('REGULAR')).toBe('£5.99 a month');
    expect(trialPriceText('PREMIUM', 'YEAR')).toBe('£63.99 a year');
    // The founding members' price (docs/API.md "Founding members' price")
    expect(trialPriceText('REGULAR', 'MONTH', true)).toBe('£4.49 a month');
    expect(trialPriceText('PREMIUM', 'YEAR', true)).toBe('£47.99 a year');
    expect(trialPriceText('PREMIUM', 'MONTH', false, 'GBP', 25)).toBe('£5.99 a month');
  });
});

describe('the words', () => {
  it('names each button and note', () => {
    expect(tryLabel('REGULAR')).toBe('Try Business free');
    expect(tryLabel('PREMIUM')).toBe('Try First Class free');
    expect(daysLeftWords(12)).toBe('12 days left');
    expect(daysLeftWords(1)).toBe('1 day left');
    expect(daysLeftWords(0)).toBe('ends today');
    expect(trialNoteText({ plan: 'PREMIUM', daysLeft: 12 })).toBe('First Class trial: 12 days left');
  });

  it('says what comes after: the first payment, or nothing once cancelled', () => {
    const endsAt = '2027-01-06T08:00:00.000Z';
    const gbp = { endsAt, currency: 'GBP' };
    expect(trialThenText({ ...gbp, plan: 'PREMIUM', interval: 'MONTH' })).toBe('Then £7.99 a month from 6 Jan 2027.');
    expect(trialThenText({ ...gbp, plan: 'REGULAR', interval: 'YEAR' })).toBe('Then £47.99 a year from 6 Jan 2027.');
    expect(trialThenText({ ...gbp, plan: 'REGULAR', interval: 'MONTH', cancelling: true })).toBe('It ends on 6 Jan 2027, and nothing will be charged.');
    expect(trialThenText({ ...gbp, plan: 'PREMIUM', interval: 'MONTH', founding: true })).toBe('Then £5.99 a month from 6 Jan 2027, your founding member’s price.');
    // A special offer its subscription took (31 Dec 2026, the bug hunt: it gave the usual price)
    expect(trialThenText({ ...gbp, plan: 'PREMIUM', interval: 'MONTH', percentOff: 25 })).toBe('Then £5.99 a month from 6 Jan 2027, your special offer’s price.');
    expect(trialThenText({ ...gbp, plan: 'PREMIUM', interval: 'MONTH', founding: true, percentOff: 25 })).toBe('Then £5.99 a month from 6 Jan 2027, your founding member’s price.');
    // In the trial’s own currency (docs/API.md "Prices in your currency"), US dollars when it names none
    expect(trialThenText({ endsAt, plan: 'PREMIUM', interval: 'MONTH', currency: 'EUR' })).toBe('Then €8.99 a month from 6 Jan 2027.');
    expect(trialThenText({ endsAt, plan: 'PREMIUM', interval: 'MONTH' })).toBe('Then $9.99 a month from 6 Jan 2027.');
  });

  it('says what starting one gave, and what it costs after', () => {
    expect(trialStartedText({ plan: 'PREMIUM', endsAt: '2027-01-06T08:00:00.000Z', interval: 'MONTH', currency: 'GBP' })).toBe(
      'First Class is yours free until 6 Jan 2027. Then £7.99 a month, unless you change plan or cancel before then.',
    );
    expect(trialStartedText({ plan: 'REGULAR', currency: 'GBP' })).toBe('Business is yours free for 30 days. Then £5.99 a month, unless you change plan or cancel before then.');
    expect(trialPromise('REGULAR', 'MONTH', 'GBP')).toBe('30 days free, then £5.99 a month. Cancel any time before then.');
    expect(trialPromise('PREMIUM', 'YEAR', 'GBP')).toBe('30 days free, then £63.99 a year. Cancel any time before then.');
    expect(TRIAL_PROMISE).toContain('charged to your card');
    expect(TRIAL_PROMISE).toContain('We email you a week before');
    expect(TRIAL_PROMISE).not.toMatch(/no card/i);
  });

  // 9 Dec 2026: a creator's promo code makes the trial its 60 days (the server's startTrialHandler)
  it('gives a promo code’s free days when longer than a trial', () => {
    expect(trialDaysFor({ promoTrial: { code: 'SAMTRAVELS', days: 60 } })).toBe(60);
    expect(trialDaysFor({ promoTrial: { code: 'SAMX7KQ2', days: 30 } })).toBe(TRIAL_DAYS);
    expect(trialDaysFor({ promoTrial: null })).toBe(TRIAL_DAYS);
    expect(trialDaysFor(null)).toBe(TRIAL_DAYS);
    expect(trialPromiseText(60)).toMatch(/^60 days free, then the plan’s price/);
    expect(trialPromiseText()).toBe(TRIAL_PROMISE);
  });
});
