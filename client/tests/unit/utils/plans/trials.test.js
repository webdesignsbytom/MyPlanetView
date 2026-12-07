// @vitest-environment node
// Free trials (src/utils/plans/trials.js; docs/API.md "Free trials"; 7 Dec 2026, the user's
// wish): the rules are the server's (server/src/utils/trials.js), copied for the mock and the
// pages, so they're compared case by case; then the site's words.
import { describe, expect, it } from 'vitest';
import * as server from '../../../../../server/src/utils/trials.js';
import {
  TRIAL_DAYS,
  TRIAL_NOTICE_DAYS,
  TRIAL_PROMISE,
  TRIAL_REASON,
  basePlanOf,
  daysLeftWords,
  grantsWithoutTrials,
  keepLabel,
  runningTrial,
  trialChoices,
  trialDaysLeft,
  trialEndsAt,
  trialNoteText,
  trialNoticeDue,
  trialStartedText,
  tryLabel,
} from '@/utils/plans/trials';

const NOW = new Date('2026-12-07T08:00:00Z');
const DAY = 24 * 60 * 60 * 1000;
const inDays = (days) => new Date(NOW.getTime() + days * DAY);
const trial = (plan, endsDays, grant = { startsAt: inDays(endsDays - 30), endsAt: inDays(endsDays) }) => ({
  plan,
  grantId: `g-${plan}`,
  endsAt: inDays(endsDays),
  grant,
});

describe('the rules, as the server’s', () => {
  it('the same constants', () => {
    expect(TRIAL_DAYS).toBe(server.TRIAL_DAYS);
    expect(TRIAL_REASON).toBe(server.TRIAL_REASON);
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
    ];
    for (const input of cases) expect(trialChoices(input), JSON.stringify(input)).toEqual(server.trialChoices(input));
    expect(trialChoices({ plan: 'FREE' })).toEqual(['REGULAR', 'PREMIUM']);
    expect(trialChoices({ plan: 'REGULAR' })).toEqual(['PREMIUM']);
    expect(trialChoices({ plan: 'PREMIUM' })).toEqual([]);
  });

  it('trialDaysLeft', () => {
    for (const at of [inDays(12), inDays(0.1), inDays(-1), inDays(30), NOW]) {
      expect(trialDaysLeft(at, NOW)).toBe(server.trialDaysLeft(at, NOW));
    }
  });

  it('the plan apart from trials, and the trial running', () => {
    const grants = [
      { id: 'g-PREMIUM', plan: 'PREMIUM', startsAt: inDays(-5), endsAt: inDays(25) },
      { id: 'gift', plan: 'REGULAR', startsAt: inDays(-5), endsAt: inDays(300) },
    ];
    const trials = [trial('PREMIUM', 25)];
    const subscriptions = [null, { plan: 'REGULAR', status: 'active' }, { plan: 'PREMIUM', status: 'canceled' }, { plan: 'FREE', status: 'active' }];
    for (const subscription of subscriptions) {
      for (const someGrants of [grants, grants.slice(0, 1), []]) {
        const input = { subscription, grants: someGrants, trials, now: NOW };
        expect(basePlanOf(input)).toEqual(server.basePlanOf(input));
      }
    }
    expect(grantsWithoutTrials(grants, trials)).toEqual(server.grantsWithoutTrials(grants, trials));

    const lists = [
      [trial('REGULAR', 12)],
      [trial('REGULAR', 12), trial('PREMIUM', 20)],
      [trial('REGULAR', -2)],
      [{ ...trial('REGULAR', 12), grant: null }],
      [trial('PREMIUM', 12)],
    ];
    for (const list of lists) {
      for (const basePlan of ['FREE', 'REGULAR', 'PREMIUM']) {
        expect(runningTrial(list, { basePlan, now: NOW })).toEqual(server.runningTrial(list, { basePlan, now: NOW }));
      }
    }
  });

  it('trialNoticeDue', () => {
    const at = (days, sent = {}) => ({ endsAt: inDays(days), weekNoticeAt: null, dayNoticeAt: null, ...sent });
    for (const row of [at(8), at(7), at(3, { weekNoticeAt: NOW }), at(0.5, { weekNoticeAt: NOW }), at(0.5, { dayNoticeAt: NOW }), at(1), at(-1)]) {
      expect(trialNoticeDue(row, NOW)).toBe(server.trialNoticeDue(row, NOW));
    }
  });
});

describe('the words', () => {
  it('names each button and note', () => {
    expect(tryLabel('REGULAR')).toBe('Try Business free');
    expect(tryLabel('PREMIUM')).toBe('Try First Class free');
    expect(keepLabel('PREMIUM')).toBe('Keep First Class');
    expect(daysLeftWords(12)).toBe('12 days left');
    expect(daysLeftWords(1)).toBe('1 day left');
    expect(daysLeftWords(0)).toBe('ends today');
    expect(trialNoteText({ plan: 'PREMIUM', daysLeft: 12 })).toBe('First Class trial: 12 days left');
  });

  it('says what starting one gave, and that it costs nothing', () => {
    expect(trialStartedText({ plan: 'REGULAR', endsAt: '2027-01-06T08:00:00.000Z' })).toBe(
      'Business is yours for 30 days, until 6 Jan 2027. No card, and nothing to cancel.',
    );
    expect(trialStartedText({ plan: 'PREMIUM' })).toBe('First Class is yours for 30 days. No card, and nothing to cancel.');
    expect(TRIAL_PROMISE).toContain('no card needed');
    expect(TRIAL_PROMISE).toContain('nothing you’ve added is deleted');
  });
});
