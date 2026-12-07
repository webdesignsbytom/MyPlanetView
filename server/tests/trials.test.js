// Free trials (docs/API.md "Free trials"; 7 Dec 2026): who may try which plan, the running
// trial, the plan apart from trials, and the reminders (all pure).
import { describe, expect, it } from 'vitest';
import {
  TRIAL_DAYS,
  TRIAL_REASON,
  basePlanOf,
  grantsWithoutTrials,
  runningTrial,
  trialChoices,
  trialDaysLeft,
  trialEndsAt,
  trialNoticeDue,
  trialNoticeWords,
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

  it('lasts 30 days, as a membership named "Free trial"', () => {
    expect(TRIAL_DAYS).toBe(30);
    expect(TRIAL_REASON).toBe('Free trial');
    expect(trialEndsAt(NOW)).toEqual(inDays(30));
  });
});

describe('the running trial and the plan apart from it', () => {
  const trial = (plan, endsDays, grantId = `g-${plan}`) => ({
    plan,
    grantId,
    endsAt: inDays(endsDays),
    grant: { startsAt: inDays(endsDays - 30), endsAt: inDays(endsDays) },
  });

  it('days left round up, and are 0 once it’s ended', () => {
    expect(trialDaysLeft(inDays(12), NOW)).toBe(12);
    expect(trialDaysLeft(new Date(NOW.getTime() + 3 * 60 * 60 * 1000), NOW)).toBe(1);
    expect(trialDaysLeft(inDays(-1), NOW)).toBe(0);
  });

  it('the best one running, unless the account has its plan apart from trials', () => {
    expect(runningTrial([trial('REGULAR', 12)], { now: NOW })).toEqual({ plan: 'REGULAR', endsAt: inDays(12) });
    expect(runningTrial([trial('REGULAR', 12), trial('PREMIUM', 20)], { now: NOW }).plan).toBe('PREMIUM');
    // Ended, or its membership deleted or ended early by an admin
    expect(runningTrial([trial('REGULAR', -2)], { now: NOW })).toBeNull();
    expect(runningTrial([{ ...trial('REGULAR', 12), grant: null }], { now: NOW })).toBeNull();
    expect(runningTrial([{ ...trial('REGULAR', 12), grant: { startsAt: inDays(-18), endsAt: inDays(-1) } }], { now: NOW })).toBeNull();
    // Chose Business since: nothing to remind
    expect(runningTrial([trial('REGULAR', 12)], { basePlan: 'REGULAR', now: NOW })).toBeNull();
    // A Business member on a First Class trial: shown
    expect(runningTrial([trial('PREMIUM', 12)], { basePlan: 'REGULAR', now: NOW }).plan).toBe('PREMIUM');
  });

  it('the plan apart from trials leaves out the trials’ memberships only', () => {
    const grants = [
      { id: 'g-PREMIUM', plan: 'PREMIUM', startsAt: inDays(-5), endsAt: inDays(25) },
      { id: 'gift', plan: 'REGULAR', startsAt: inDays(-5), endsAt: inDays(300) },
    ];
    const trials = [trial('PREMIUM', 25)];
    expect(grantsWithoutTrials(grants, trials).map((g) => g.id)).toEqual(['gift']);
    expect(basePlanOf({ grants, trials, now: NOW })).toEqual({ plan: 'REGULAR', source: 'COMPLIMENTARY' });
    const subscription = { plan: 'REGULAR', status: 'active' };
    expect(basePlanOf({ subscription, grants: grants.slice(0, 1), trials, now: NOW })).toEqual({ plan: 'REGULAR', source: 'STRIPE' });
    expect(basePlanOf({ grants: grants.slice(0, 1), trials, now: NOW })).toEqual({ plan: 'FREE', source: 'FREE' });
  });

  it('trialsFrom: a Business subscriber on a First Class trial', () => {
    const grants = [{ id: 'g-PREMIUM', plan: 'PREMIUM', startsAt: inDays(-18), endsAt: inDays(12) }];
    const state = { plan: 'PREMIUM', subscription: { plan: 'REGULAR', status: 'active' }, grants };
    expect(trialsFrom(state, [trial('PREMIUM', 12)], NOW)).toEqual({
      choices: [],
      running: { plan: 'PREMIUM', endsAt: inDays(12), daysLeft: 12 },
      basePlan: 'REGULAR',
      baseSource: 'STRIPE',
    });
  });

  it('trialsFrom: Economy on a Business trial may still try First Class', () => {
    const grants = [{ id: 'g-REGULAR', plan: 'REGULAR', startsAt: inDays(-10), endsAt: inDays(20) }];
    const state = { plan: 'REGULAR', subscription: null, grants };
    const result = trialsFrom(state, [trial('REGULAR', 20)], NOW);
    expect(result.choices).toEqual(['PREMIUM']);
    expect(result.basePlan).toBe('FREE');
    expect(result.running.daysLeft).toBe(20);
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

  it('says when, and offers to keep the plan', () => {
    const week = trialNoticeWords({ plan: 'PREMIUM', endsAt: new Date('2027-01-06T08:00:00Z'), kind: 'week' });
    expect(week.subject).toBe('Your First Class trial ends in 7 days');
    expect(week.ends).toBe('It ends on Wednesday 6 January.');
    expect(week.keep).toBe('Keep First Class');
    expect(trialNoticeWords({ plan: 'REGULAR', endsAt: NOW, kind: 'day' }).subject).toBe('Your Business trial ends tomorrow');
  });
});
