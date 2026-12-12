// The mock's trip days, as the server's (controllers/trips.js): either, both or neither (9 Dec 2026)
import { describe, expect, it } from 'vitest';
import { editedTripDatesProblem, newTripDatesProblem, tripDay } from '@/dev/mock/tripDates';

const INVALID = 'Dates must be real dates written as YYYY-MM-DD.';
const OUT_OF_ORDER = 'The end date can’t be before the start date.';

describe('a new trip’s days', () => {
  it('takes either, both or neither', () => {
    expect(newTripDatesProblem(undefined, undefined)).toBeNull();
    expect(newTripDatesProblem(null, '')).toBeNull();
    expect(newTripDatesProblem('2027-08-01', undefined)).toBeNull();
    expect(newTripDatesProblem(undefined, '2027-08-10')).toBeNull();
    expect(newTripDatesProblem('2027-08-01', '2027-08-10')).toBeNull();
    expect(newTripDatesProblem('2027-08-01', '2027-08-01')).toBeNull();
  });

  it('refuses a day that isn’t one, and an end before the start', () => {
    expect(newTripDatesProblem('2027-02-31', null)).toBe(INVALID);
    expect(newTripDatesProblem(null, 'soon')).toBe(INVALID);
    expect(newTripDatesProblem('2027-08-10', '2027-08-01')).toBe(OUT_OF_ORDER);
  });
});

describe('an edited trip’s days', () => {
  const trip = { startDate: '2025-07-02', endDate: '2025-07-16' };

  it('keeps what’s left out, clears null or "", and checks the order against what stays', () => {
    expect(editedTripDatesProblem(trip, undefined, undefined)).toBeNull();
    expect(editedTripDatesProblem(trip, undefined, '')).toBeNull();
    expect(editedTripDatesProblem(trip, null, null)).toBeNull();
    expect(editedTripDatesProblem(trip, undefined, '2025-07-01')).toBe(OUT_OF_ORDER);
    expect(editedTripDatesProblem(trip, '2025-07-20', undefined)).toBe(OUT_OF_ORDER);
    // With the end taken away, any start does
    expect(editedTripDatesProblem(trip, '2025-07-20', null)).toBeNull();
    expect(editedTripDatesProblem(trip, '2025-13-01', undefined)).toBe(INVALID);
  });

  it('stores no day as null', () => {
    expect(tripDay('')).toBeNull();
    expect(tripDay(null)).toBeNull();
    expect(tripDay('2025-07-02')).toBe('2025-07-02');
    expect(tripDay(undefined)).toBeUndefined();
  });
});
