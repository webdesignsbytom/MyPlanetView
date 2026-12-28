// The price numbers' rules (docs/history/HISTORY.md job 21): how a trial ended, a subscription's own
// record, and the overview's counts.
import { describe, expect, it } from 'vitest';
import {
  LEAVING_AIM,
  membersNow,
  priceNumbersView,
  runAfterEvent,
  runMonths,
  trialEndedAt,
  trialEnding,
  trialOutcomes,
} from '../src/utils/priceNumbers.js';

const NOW = new Date('2026-12-19T12:00:00Z');
const trial = (over = {}) => ({ plan: 'REGULAR', startedAt: new Date('2026-12-01T00:00:00Z'), endsAt: new Date('2026-12-31T00:00:00Z'), endedAt: null, ...over });
const state = (over = {}) => ({ plan: 'REGULAR', interval: 'MONTH', status: 'active', ...over });

describe('how a trial ended', () => {
  it('paid once the subscription is active on the trial’s plan', () => {
    expect(trialEnding(trial(), state())).toBe('PAID');
  });

  it('cancelled once it ended, was deleted, or left the trial’s plan', () => {
    expect(trialEnding(trial(), state({ status: 'canceled' }))).toBe('CANCELLED');
    expect(trialEnding(trial(), state({ status: 'incomplete_expired' }))).toBe('CANCELLED');
    expect(trialEnding(trial(), state({ status: 'trialing' }), { deleted: true })).toBe('CANCELLED');
    expect(trialEnding(trial(), state({ plan: 'PREMIUM', status: 'trialing' }))).toBe('CANCELLED');
    expect(trialEnding(trial(), state({ plan: 'FREE' }))).toBe('CANCELLED');
  });

  it('not yet while it runs, or waits on its first payment, and never twice', () => {
    expect(trialEnding(trial(), state({ status: 'trialing' }))).toBeNull();
    expect(trialEnding(trial(), state({ status: 'past_due' }))).toBeNull();
    expect(trialEnding(trial(), state({ status: 'incomplete' }))).toBeNull();
    expect(trialEnding(trial({ endedAt: NOW }), state({ status: 'canceled' }))).toBeNull();
  });

  it('ends now, or on its own last day when the news is late, never before it started', () => {
    expect(trialEndedAt(trial(), NOW)).toEqual(NOW);
    expect(trialEndedAt(trial({ endsAt: new Date('2026-12-10T00:00:00Z') }), NOW)).toEqual(new Date('2026-12-10T00:00:00Z'));
    const ahead = new Date(NOW.getTime() + 1000);
    expect(trialEndedAt(trial({ startedAt: ahead }), NOW)).toEqual(ahead);
  });
});

describe('a subscription’s own record', () => {
  it('starts with its plan, and is paid from the first time it’s active on a paid plan', () => {
    expect(runAfterEvent(null, state({ status: 'trialing' }), { now: NOW })).toEqual({ plan: 'REGULAR', interval: 'MONTH', paidAt: null, chargedAt: null, endedAt: null });
    expect(runAfterEvent(null, state(), { now: NOW })).toEqual({ plan: 'REGULAR', interval: 'MONTH', paidAt: NOW, chargedAt: NOW, endedAt: null });
    const paid = new Date('2026-11-01T00:00:00Z');
    expect(runAfterEvent({ plan: 'REGULAR', interval: 'MONTH', paidAt: paid, chargedAt: paid, endedAt: null }, state({ plan: 'PREMIUM', interval: 'YEAR' }), { now: NOW })).toEqual({
      plan: 'PREMIUM',
      interval: 'YEAR',
      paidAt: paid,
      chargedAt: paid,
      endedAt: null,
    });
    // Extra maps alone are no plan paid for, but they were charged
    expect(runAfterEvent(null, state({ plan: 'FREE' }), { now: NOW })).toMatchObject({ paidAt: null, chargedAt: NOW });
    // A payment that failed after the free days charged nothing
    expect(runAfterEvent(null, state({ status: 'past_due' }), { now: NOW }).chargedAt).toBeNull();
  });

  it('ends once, keeping the plan it ended on, and Stripe’s own end when it gives one', () => {
    const run = { plan: 'PREMIUM', interval: 'YEAR', paidAt: new Date('2026-10-01T00:00:00Z'), chargedAt: new Date('2026-10-01T00:00:00Z'), endedAt: null };
    // A deleted subscription's state says FREE: the record keeps First Class
    expect(runAfterEvent(run, state({ plan: 'FREE', interval: null, status: 'canceled' }), { deleted: true, now: NOW })).toEqual({ ...run, endedAt: NOW });
    const stripeEnd = new Date('2026-12-18T00:00:00Z');
    expect(runAfterEvent(run, state({ status: 'unpaid' }), { now: NOW, endedAt: stripeEnd }).endedAt).toEqual(stripeEnd);
    expect(runAfterEvent({ ...run, endedAt: stripeEnd }, state({ status: 'canceled' }), { now: NOW }).endedAt).toEqual(stripeEnd);
  });

  it('records nothing for an ending it never saw alive', () => {
    expect(runAfterEvent(null, state({ status: 'canceled' }), { deleted: true, now: NOW })).toBeNull();
  });
});

describe('the overview’s counts', () => {
  it('counts the paying members by plan and interval, those set to end, and those in a trial', () => {
    const members = membersNow([
      { plan: 'REGULAR', interval: 'MONTH', status: 'active', cancelAtPeriodEnd: false, _count: { _all: 5 } },
      { plan: 'REGULAR', interval: 'YEAR', status: 'past_due', cancelAtPeriodEnd: false, _count: { _all: 2 } },
      { plan: 'REGULAR', interval: 'MONTH', status: 'active', cancelAtPeriodEnd: true, _count: { _all: 1 } },
      { plan: 'PREMIUM', interval: 'YEAR', status: 'active', cancelAtPeriodEnd: false, _count: { _all: 3 } },
      { plan: 'PREMIUM', interval: 'MONTH', status: 'trialing', cancelAtPeriodEnd: false, _count: { _all: 4 } },
      { plan: 'FREE', interval: 'MONTH', status: 'active', cancelAtPeriodEnd: false, _count: { _all: 9 } },
    ]);
    expect(members.plans).toEqual([
      { plan: 'REGULAR', MONTH: 6, YEAR: 2, total: 8, ending: 1 },
      { plan: 'PREMIUM', MONTH: 0, YEAR: 3, total: 3, ending: 0 },
    ]);
    expect(members.total).toEqual({ MONTH: 6, YEAR: 5, total: 11, ending: 1 });
    expect(members.trialing).toEqual({ plans: [{ plan: 'REGULAR', count: 0 }, { plan: 'PREMIUM', count: 4 }], total: 4 });
  });

  it('counts the trials started, still running, paid and cancelled', () => {
    const trials = trialOutcomes([
      { plan: 'REGULAR', outcome: 'PAID', _count: { _all: 3 } },
      { plan: 'REGULAR', outcome: 'CANCELLED', _count: { _all: 1 } },
      { plan: 'REGULAR', outcome: null, _count: { _all: 2 } },
      { plan: 'PREMIUM', outcome: 'CANCELLED', _count: { _all: 2 } },
    ]);
    expect(trials.plans).toEqual([
      { plan: 'REGULAR', started: 6, running: 2, paid: 3, cancelled: 1 },
      { plan: 'PREMIUM', started: 2, running: 0, paid: 0, cancelled: 2 },
    ]);
    expect(trials.total).toEqual({ started: 8, running: 2, paid: 3, cancelled: 3 });
  });

  it('counts each month’s members at its start, those who joined and those who left, newest first', () => {
    const runs = [
      { plan: 'REGULAR', interval: 'MONTH', paidAt: new Date('2026-10-05T00:00:00Z'), endedAt: null },
      { plan: 'REGULAR', interval: 'YEAR', paidAt: new Date('2026-11-02T00:00:00Z'), endedAt: new Date('2026-12-03T00:00:00Z') },
      { plan: 'PREMIUM', interval: 'MONTH', paidAt: new Date('2026-12-10T00:00:00Z'), endedAt: null },
      // Extra maps alone never count
      { plan: 'FREE', interval: 'MONTH', paidAt: new Date('2026-12-01T00:00:00Z'), endedAt: null },
    ];
    const months = runMonths(runs, NOW, 3);
    expect(months.map((m) => m.month)).toEqual(['2026-12', '2026-11', '2026-10']);
    const [december, november, october] = months;
    expect(december.payingAtStart).toBe(2);
    expect(december.joined).toEqual({ total: 1, byPlan: { REGULAR: 0, PREMIUM: 1 }, byInterval: { MONTH: 1, YEAR: 0 } });
    expect(december.left).toEqual({ total: 1, byPlan: { REGULAR: 1, PREMIUM: 0 }, byInterval: { MONTH: 0, YEAR: 1 } });
    expect(november.payingAtStart).toBe(1);
    expect(november.joined.total).toBe(1);
    expect(october.payingAtStart).toBe(0);
    expect(october.joined.byInterval).toEqual({ MONTH: 1, YEAR: 0 });
  });

  it('a year’s months by default, January’s year turned back', () => {
    const months = runMonths([], new Date('2027-01-15T00:00:00Z'));
    expect(months).toHaveLength(12);
    expect(months[0].month).toBe('2027-01');
    expect(months[1].month).toBe('2026-12');
    expect(months[11].month).toBe('2026-02');
  });

  it('puts it all together with the aim for leaving', () => {
    const view = priceNumbersView({ subscriptions: [], trials: { recent: [], allTime: [] }, runs: [] }, NOW);
    expect(Object.keys(view)).toEqual(['members', 'trials', 'months', 'leavingAim']);
    expect(view.leavingAim).toBe(LEAVING_AIM);
    expect(view.trials.recent.total.started).toBe(0);
    expect(view.months).toHaveLength(12);
  });
});
