// Deactivated accounts (utils/deactivation.js; docs/API.md "Deactivated accounts"; 1 Jan 2027, the
// user's choice): back by signing in within 30 days, then deleted by the daily clean-up.
import { describe, expect, it } from 'vitest';
import { DEACTIVATED_DAYS, deactivatedCutoff, deletionDueAt, signInOutcome } from '../src/utils/deactivation.js';
import { renewsInStripe } from '../src/utils/stripeState.js';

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

// What a deactivation stops (services/billing/deactivationRenewal.js): only a plan still set to
// renew, never one the member already set to end
describe('renewsInStripe', () => {
  it('is a live subscription with no cancel of any kind', () => {
    expect(renewsInStripe({ status: 'active', cancel_at_period_end: false, cancel_at: null })).toBe(true);
    expect(renewsInStripe({ status: 'trialing' })).toBe(true);
    expect(renewsInStripe({ status: 'past_due', cancel_at_period_end: false })).toBe(true);
  });

  it('is not one set to end, by either flag, nor one that has ended, nor none', () => {
    expect(renewsInStripe({ status: 'active', cancel_at_period_end: true })).toBe(false);
    expect(renewsInStripe({ status: 'active', cancel_at_period_end: false, cancel_at: 1893456000 })).toBe(false);
    expect(renewsInStripe({ status: 'canceled' })).toBe(false);
    expect(renewsInStripe({ status: 'incomplete_expired' })).toBe(false);
    expect(renewsInStripe({ cancel_at_period_end: false })).toBe(false);
    expect(renewsInStripe(null)).toBe(false);
  });
});
