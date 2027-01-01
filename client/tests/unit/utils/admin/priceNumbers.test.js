// @vitest-environment node
// The price numbers (docs/history/HISTORY.md job 21): the admin card's words.
import { describe, expect, it } from 'vitest';
import { aimWords, leftShare, monthLongWords, monthWords, overAim, paidShare, planName, splitWords, trialingWords } from '@/utils/admin/priceNumbers';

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
