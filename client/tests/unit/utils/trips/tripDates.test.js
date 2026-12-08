// A trip's days in words: either, both or neither (9 Dec 2026)
import { describe, expect, it } from 'vitest';
import { tripDatesOf, tripDatesText } from '@/utils/trips/tripDates';

describe('tripDatesText', () => {
  it('writes both days as a range, and one day once', () => {
    expect(tripDatesText('2026-06-01', '2026-06-14')).toBe('1 Jun 2026 – 14 Jun 2026');
    expect(tripDatesText('2026-06-01', '2026-06-01')).toBe('1 Jun 2026');
  });

  it('says which day it is when there is only one', () => {
    expect(tripDatesText('2026-06-01', null)).toBe('From 1 Jun 2026');
    expect(tripDatesText(null, '2026-06-14')).toBe('Until 14 Jun 2026');
    expect(tripDatesText('', '2026-06-14')).toBe('Until 14 Jun 2026');
  });

  it('says nothing with neither', () => {
    expect(tripDatesText(null, null)).toBe('');
    expect(tripDatesText(undefined, '')).toBe('');
  });

  it('reads a trip’s own', () => {
    expect(tripDatesOf({ startDate: null, endDate: '2026-06-14' })).toBe('Until 14 Jun 2026');
    expect(tripDatesOf(null)).toBe('');
  });
});
