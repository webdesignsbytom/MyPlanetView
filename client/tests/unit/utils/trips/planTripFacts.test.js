import { describe, expect, it } from 'vitest';
import { dateRange, stopDays, tripDays, tripFacts } from '@/utils/trips/planTripFacts';

describe('planTripFacts', () => {
  it('counts the days from the first to the last, both counted', () => {
    expect(tripDays('2027-05-04', '2027-05-18')).toBe(15);
    expect(tripDays('2027-05-04', '2027-05-04')).toBe(1);
    expect(tripDays('2027-05-04', '')).toBe(0);
    expect(tripDays('2027-05-18', '2027-05-04')).toBe(0);
  });

  it('writes the range short where the month or year is shared', () => {
    expect(dateRange('2027-05-04', '2027-05-18')).toBe('4 – 18 May 2027');
    expect(dateRange('2027-05-28', '2027-06-03')).toBe('28 May – 3 Jun 2027');
    expect(dateRange('2027-12-30', '2028-01-02')).toBe('30 Dec 2027 – 2 Jan 2028');
    expect(dateRange('2027-05-04', '2027-05-18', { us: true })).toBe('05/04/2027 – 05/18/2027');
    expect(dateRange('2027-05-04', '2027-05-04', { us: true })).toBe('05/04/2027');
    expect(dateRange('2027-05-04', '')).toBe('');
  });

  it('says only what there is: dates and days', () => {
    expect(tripFacts('2027-05-04', '2027-05-18')).toBe('4 – 18 May 2027 · 15 days');
    expect(tripFacts('', '')).toBe('');
    expect(tripFacts('2027-05-04', '2027-05-04')).toBe('4 May 2027 · 1 day');
  });

  it('takes a stop’s days from its two dates', () => {
    expect(stopDays({ arriveOn: '2027-05-04', leaveOn: '2027-05-07' })).toBe(4);
    expect(stopDays({ arriveOn: '2027-05-04' })).toBe(0);
  });
});
