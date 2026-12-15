// A trip's days in words: either, both or neither (9 Dec 2026)
import { describe, expect, it } from 'vitest';
import { tripDatesOf, tripDatesText, tripMonthsOf } from '@/utils/trips/tripDates';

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

// The trips beside a country's own map (15 Dec 2026): each trip's months on one line
describe('tripMonthsOf', () => {
  it('says a trip’s months, short', () => {
    expect(tripMonthsOf({ startDate: '2012-02-04', endDate: '2012-02-22' })).toBe('Feb 2012');
    expect(tripMonthsOf({ startDate: '2015-03-28', endDate: '2015-04-06' })).toBe('Mar – Apr 2015');
    expect(tripMonthsOf({ startDate: '2019-12-20', endDate: '2020-01-03' })).toBe('Dec 2019 – Jan 2020');
    expect(tripMonthsOf({ startDate: '2012-02-04T00:00:00.000Z', endDate: null })).toBe('From Feb 2012');
    expect(tripMonthsOf({ startDate: null, endDate: '2016-06-01' })).toBe('Until Jun 2016');
    expect(tripMonthsOf({})).toBe('');
    expect(tripMonthsOf(null)).toBe('');
  });
});
