import { describe, expect, it } from 'vitest';
import { DEACTIVATED_DAYS, deletionDueOn } from '@/utils/user/deactivation';
import { DEACTIVATED_DAYS as SERVER_DAYS, deletionDueAt } from '../../../../../server/src/utils/deactivation.js';

describe('a deactivated account’s 30 days', () => {
  it('are the server’s days, to the same moment', () => {
    expect(DEACTIVATED_DAYS).toBe(SERVER_DAYS);
    expect(DEACTIVATED_DAYS).toBe(30);
    const at = '2027-01-01T09:30:00.000Z';
    expect(deletionDueOn(at).toISOString()).toBe(deletionDueAt(at).toISOString());
    expect(deletionDueOn(at).toISOString()).toBe('2027-01-31T09:30:00.000Z');
  });

  it('have no end for an account deactivated with no date, or a date that isn’t one', () => {
    expect(deletionDueOn(null)).toBeNull();
    expect(deletionDueOn(undefined)).toBeNull();
    expect(deletionDueOn('')).toBeNull();
    expect(deletionDueOn('not a date')).toBeNull();
  });
});
