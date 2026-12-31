// Deactivated accounts (utils/deactivation.js; docs/API.md "Deactivated accounts"; 1 Jan 2027, the
// user's choice): back by signing in within 30 days, then deleted by the daily clean-up.
import { describe, expect, it } from 'vitest';
import { DEACTIVATED_DAYS, deactivatedCutoff, deletionDueAt, signInOutcome } from '../src/utils/deactivation.js';

const DAY_MS = 24 * 60 * 60 * 1000;
const at = new Date('2027-01-01T10:00:00Z');
const later = (days) => new Date(at.getTime() + days * DAY_MS);

describe('deactivated accounts', () => {
  it('are due DEACTIVATED_DAYS after being deactivated, and never with no day kept', () => {
    expect(DEACTIVATED_DAYS).toBe(30);
    expect(deletionDueAt(at).toISOString()).toBe('2027-01-31T10:00:00.000Z');
    expect(deletionDueAt('2027-01-01T10:00:00.000Z').toISOString()).toBe('2027-01-31T10:00:00.000Z');
    expect(deletionDueAt(null)).toBeNull();
    expect(deletionDueAt('not a day')).toBeNull();
    // The clean-up deletes those deactivated 30 days ago or more
    expect(deactivatedCutoff(later(30))).toEqual(at);
  });

  it('come back by signing in within their days, with the code when two-step sign-in is on', () => {
    const user = { isActive: false, deactivatedAt: at, twoFactorEnabled: false };
    expect(signInOutcome(user, { now: later(29.9) })).toBe('reactivate');
    const twoStep = { ...user, twoFactorEnabled: true };
    expect(signInOutcome(twoStep, { now: later(1) })).toBe('wait');
    expect(signInOutcome(twoStep, { now: later(1), openedByCode: true })).toBe('reactivate');
  });

  it('are refused past their days or with no day kept; an active account opens as before', () => {
    const user = { isActive: false, deactivatedAt: at, twoFactorEnabled: true };
    expect(signInOutcome(user, { now: later(30), openedByCode: true })).toBe('refuse');
    expect(signInOutcome({ ...user, twoFactorEnabled: false }, { now: later(45) })).toBe('refuse');
    expect(signInOutcome({ ...user, deactivatedAt: null }, { now: at })).toBe('refuse');
    expect(signInOutcome({ isActive: true, deactivatedAt: null }, { now: at })).toBe('open');
    expect(signInOutcome(null)).toBe('open');
  });
});
