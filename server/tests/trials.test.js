// Free trials (docs/API.md "Free trials"; 7 Dec 2026): who may try which plan, the running
// trial (a Stripe subscription in its trial: a card taken), recording one, and the reminders
// (all pure).
import { describe, expect, it } from 'vitest';
import {
  TRIAL_DAYS,
  hasPaidForPlan,
  runningTrial,
  trialChoices,
  trialDaysLeft,
  trialEndsAt,
  trialNoticeDue,
  trialNoticeWords,
  trialOfSubscription,
  trialPriceText,
} from '../src/utils/trials.js';
import { trialsFrom } from '../src/services/billing/trials.js';

const NOW = new Date('2026-12-07T08:00:00Z');
const DAY = 24 * 60 * 60 * 1000;
const inDays = (days) => new Date(NOW.getTime() + days * DAY);

describe('which plans an account may try', () => {
  it('Economy tries Business and First Class; Business only First Class; First Class nothing', () => {
    expect(trialChoices({ plan: 'FREE' })).toEqual(['REGULAR', 'PREMIUM']);
    expect(trialChoices({ plan: 'REGULAR' })).toEqual(['PREMIUM']);
    expect(trialChoices({ plan: 'PREMIUM' })).toEqual([]);
  });

  it('never a plan tried before, but another still', () => {
    expect(trialChoices({ plan: 'FREE', triedPlans: ['REGULAR'] })).toEqual(['PREMIUM']);
    expect(trialChoices({ plan: 'FREE', triedPlans: ['REGULAR', 'PREMIUM'] })).toEqual([]);
  });

  it('never the plan of the subscription row, or one below it, whatever its status', () => {
    // Paid for Business once (cancelled since): only First Class
    expect(trialChoices({ plan: 'FREE', subscriptionPlan: 'REGULAR' })).toEqual(['PREMIUM']);
    expect(trialChoices({ plan: 'FREE', subscriptionPlan: 'PREMIUM' })).toEqual([]);
    // Extra maps alone (FREE) change nothing
    expect(trialChoices({ plan: 'FREE', subscriptionPlan: 'FREE' })).toEqual(['REGULAR', 'PREMIUM']);
  });

  // 28 Dec 2026, the user: "once they purchase an account they cant have another offer. but free
  // members can try business and first class upgrades for free"
  it('nothing, ever, once the account has paid for a plan', () => {
    expect(trialChoices({ plan: 'REGULAR', paidBefore: true })).toEqual([]);
    expect(trialChoices({ plan: 'FREE', paidBefore: true })).toEqual([]);
    expect(trialChoices({ plan: 'FREE', subscriptionPlan: 'FREE', paidBefore: true })).toEqual([]);
    // Never paid: Economy still tries both
    expect(trialChoices({ plan: 'FREE', paidBefore: false })).toEqual(['REGULAR', 'PREMIUM']);
  });

  it('has paid for a plan: a paid subscription record, or paying for one now', () => {
    expect(hasPaidForPlan({ paidRun: true })).toBe(true);
    expect(hasPaidForPlan({ subscription: { plan: 'REGULAR', status: 'active' } })).toBe(true);
    expect(hasPaidForPlan({ subscription: { plan: 'PREMIUM', status: 'past_due' } })).toBe(true);
    // A free trial, extra maps alone, an ended subscription never paid, or none: not paid
    expect(hasPaidForPlan({ subscription: { plan: 'REGULAR', status: 'trialing' } })).toBe(false);
    expect(hasPaidForPlan({ subscription: { plan: 'FREE', status: 'active' } })).toBe(false);
    expect(hasPaidForPlan({ subscription: { plan: 'REGULAR', status: 'canceled' } })).toBe(false);
    expect(hasPaidForPlan({})).toBe(false);
    expect(hasPaidForPlan()).toBe(false);
  });

  it('lasts 30 days', () => {
    expect(TRIAL_DAYS).toBe(30);
    expect(trialEndsAt(NOW)).toEqual(inDays(30));
  });
});

describe('the running trial, from the subscription', () => {
  const sub = (over = {}) => ({ plan: 'PREMIUM', status: 'trialing', interval: 'MONTH', currentPeriodEnd: inDays(12), cancelAtPeriodEnd: false, ...over });

  it('days left round up, and are 0 once it’s ended', () => {
    expect(trialDaysLeft(inDays(12), NOW)).toBe(12);
    expect(trialDaysLeft(new Date(NOW.getTime() + 3 * 60 * 60 * 1000), NOW)).toBe(1);
    expect(trialDaysLeft(inDays(-1), NOW)).toBe(0);
  });

  it('a paid plan in Stripe’s trial, until its first payment', () => {
    expect(runningTrial(sub(), NOW)).toEqual({ plan: 'PREMIUM', endsAt: inDays(12), interval: 'MONTH', cancelling: false });
    expect(runningTrial(sub({ interval: 'YEAR', cancelAtPeriodEnd: true }), NOW)).toMatchObject({ interval: 'YEAR', cancelling: true });
    // Paying now, a trial's end passed, extra maps alone, or no subscription: none
    expect(runningTrial(sub({ status: 'active' }), NOW)).toBeNull();
    expect(runningTrial(sub({ currentPeriodEnd: inDays(-1) }), NOW)).toBeNull();
    expect(runningTrial(sub({ plan: 'FREE' }), NOW)).toBeNull();
    expect(runningTrial(null, NOW)).toBeNull();
  });

  it('a Stripe subscription records its trial only while it’s in one', () => {
    const stripe = { trial_start: NOW.getTime() / 1000, trial_end: inDays(30).getTime() / 1000 };
    expect(trialOfSubscription(stripe, { status: 'trialing', plan: 'REGULAR' }, NOW)).toEqual({ plan: 'REGULAR', startedAt: NOW, endsAt: inDays(30) });
    // Stripe keeps trial_end after the trial: a paying subscription records nothing
    expect(trialOfSubscription(stripe, { status: 'active', plan: 'PREMIUM' }, NOW)).toBeNull();
    expect(trialOfSubscription(stripe, { status: 'trialing', plan: 'FREE' }, NOW)).toBeNull();
    expect(trialOfSubscription({}, { status: 'trialing', plan: 'REGULAR' }, NOW)).toBeNull();
  });

  it('trialsFrom: a Business member on a First Class trial may try nothing more', () => {
    const state = { plan: 'PREMIUM', subscription: sub() };
    expect(trialsFrom(state, [{ plan: 'PREMIUM' }], NOW)).toEqual({
      choices: [],
      running: { plan: 'PREMIUM', endsAt: inDays(12), interval: 'MONTH', cancelling: false, daysLeft: 12 },
    });
  });

  it('trialsFrom: on a Business trial, nothing more to try until it ends (free days never follow free days)', () => {
    const state = { plan: 'REGULAR', subscription: sub({ plan: 'REGULAR', currentPeriodEnd: inDays(20) }) };
    const result = trialsFrom(state, [{ plan: 'REGULAR' }], NOW);
    expect(result.choices).toEqual([]);
    expect(result.running.daysLeft).toBe(20);
    // Paid for once it ends: a paying member tries nothing more, First Class is an upgrade
    const paying = { plan: 'REGULAR', subscription: sub({ plan: 'REGULAR', status: 'active', currentPeriodEnd: inDays(20) }) };
    expect(trialsFrom(paying, [{ plan: 'REGULAR' }], NOW).choices).toEqual([]);
    // A promo code's free month is a trial too
    expect(trialsFrom({ plan: 'REGULAR', subscription: sub({ plan: 'REGULAR' }) }, [], NOW).choices).toEqual([]);
  });

  it('trialsFrom: back on Economy after paying for a plan, nothing to try; never paid, both', () => {
    const ended = { plan: 'FREE', subscription: sub({ plan: 'REGULAR', status: 'canceled', currentPeriodEnd: inDays(-3) }) };
    expect(trialsFrom(ended, [], NOW, { paidRun: true }).choices).toEqual([]);
    expect(trialsFrom({ plan: 'FREE', subscription: null }, [], NOW, { paidRun: false }).choices).toEqual(['REGULAR', 'PREMIUM']);
    expect(trialsFrom({ plan: 'FREE', subscription: null }, [], NOW).choices).toEqual(['REGULAR', 'PREMIUM']);
  });
});

describe('the reminders before a trial ends', () => {
  const at = (days, sent = {}) => ({ endsAt: inDays(days), weekNoticeAt: null, dayNoticeAt: null, ...sent });

  it('a week before, then the day before, once each', () => {
    expect(trialNoticeDue(at(8), NOW)).toBeNull();
    expect(trialNoticeDue(at(7), NOW)).toBe('week');
    expect(trialNoticeDue(at(3, { weekNoticeAt: NOW }), NOW)).toBeNull();
    expect(trialNoticeDue(at(0.5, { weekNoticeAt: NOW }), NOW)).toBe('day');
    expect(trialNoticeDue(at(0.5, { weekNoticeAt: NOW, dayNoticeAt: NOW }), NOW)).toBeNull();
    // The week's missed: the day's still goes, never both
    expect(trialNoticeDue(at(1), NOW)).toBe('day');
    expect(trialNoticeDue(at(-1), NOW)).toBeNull();
  });

  it('says when, what it then costs, and where to stop it', () => {
    const week = trialNoticeWords({ plan: 'PREMIUM', endsAt: new Date('2027-01-06T08:00:00Z'), kind: 'week' });
    expect(week.subject).toBe('Your First Class trial ends in 7 days');
    expect(week.charge).toBe('From Wednesday 6 January, First Class is £7.99 a month, paid with the card you gave.');
    expect(week.manage).toBe('Manage billing');
    expect(trialNoticeWords({ plan: 'REGULAR', endsAt: NOW, kind: 'day', interval: 'YEAR' }).charge).toContain('Business is £47.99 a year');
    expect(trialNoticeWords({ plan: 'REGULAR', endsAt: NOW, kind: 'day' }).subject).toBe('Your Business trial ends tomorrow');
    expect(trialPriceText('PREMIUM', 'YEAR')).toBe('£63.99 a year');
    // One that failed to send goes the next day, with the days there are then (1 Jan 2027)
    expect(trialNoticeWords({ plan: 'PREMIUM', endsAt: NOW, kind: 'week', daysLeft: 6 }).subject).toBe('Your First Class trial ends in 6 days');
    expect(trialNoticeWords({ plan: 'PREMIUM', endsAt: NOW, kind: 'day', daysLeft: 1 }).subject).toBe('Your First Class trial ends tomorrow');
  });

  it("names the founding members' price when the trial ends in it", () => {
    const week = trialNoticeWords({ plan: 'PREMIUM', endsAt: new Date('2027-01-06T08:00:00Z'), kind: 'week', founding: true });
    expect(week.charge).toBe(
      'From Wednesday 6 January, First Class is £5.99 a month, your founding member’s price for as long as you keep paying, paid with the card you gave.'
    );
    expect(trialPriceText('REGULAR', 'YEAR', true)).toBe('£35.99 a year');
    expect(trialPriceText('REGULAR', 'MONTH', false)).toBe('£5.99 a month');
  });

  // 31 Dec 2026, the bug hunt: a trial with a special offer's coupon gave the usual price
  it("names a special offer's price when the trial took one", () => {
    const week = trialNoticeWords({ plan: 'PREMIUM', endsAt: new Date('2027-01-06T08:00:00Z'), kind: 'week', percentOff: 25 });
    expect(week.charge).toBe(
      'From Wednesday 6 January, First Class is £5.99 a month, 25% off for as long as you keep paying, paid with the card you gave.'
    );
    expect(trialPriceText('PREMIUM', 'MONTH', false, 'GBP', 10)).toBe('£7.19 a month');
    expect(trialPriceText('REGULAR', 'YEAR', false, 'GBP', 25)).toBe('£35.99 a year');
    // Never with the founding price, which is named instead; no offer, the usual price
    const founding = trialNoticeWords({ plan: 'PREMIUM', endsAt: NOW, kind: 'day', founding: true, percentOff: 25 }).charge;
    expect(founding).toContain('your founding member’s price');
    expect(founding).not.toContain('% off');
    expect(trialPriceText('PREMIUM', 'MONTH', false, 'GBP', null)).toBe('£7.99 a month');
    expect(trialPriceText('PREMIUM', 'MONTH', false, 'GBP', 0)).toBe('£7.99 a month');
  });
});
