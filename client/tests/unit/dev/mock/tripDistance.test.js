// The mock's copy of the server's trip distance (src/dev/mock/tripDistance.js; 22 Dec 2026, the
// user's wish): the same km for the same trips as server/tests/tripDistance.test.js finds.
import { describe, expect, it } from 'vitest';
import { tripLegsKm } from '@/dev/mock/tripDistance';

const YEAR = { from: new Date('2025-01-01T00:00:00Z'), to: new Date('2026-01-01T00:00:00Z') };
const stop = (position, countryCode, more = {}) => ({ position, countryCode, landmarkId: null, placeName: null, arriveOn: null, ...more });
const trip = (stops, more = {}) => ({ id: 'trip-1', startDate: '2025-06-01', endDate: '2025-06-20', stops, ...more });
const km = (trips, more = {}) => tripLegsKm({ trips, range: YEAR, ...more });
const between = (value, low, high) => {
  expect(value).toBeGreaterThanOrEqual(low);
  expect(value).toBeLessThanOrEqual(high);
};

describe('tripLegsKm (the mock’s)', () => {
  it('places stops as the server does: a landmark, a town by name, a country alone by its capital', () => {
    const landmarkPositions = new Map([['a', { latitude: 0, longitude: 0 }], ['b', { latitude: 0, longitude: 1 }]]);
    between(km([trip([stop(0, 'EC', { landmarkId: 'a' }), stop(1, 'EC', { landmarkId: 'b' })])], { landmarkPositions }), 111, 112);
    between(km([trip([stop(0, 'FR', { placeName: 'Paris' }), stop(1, 'IT', { placeName: 'rome' })])]), 1090, 1120);
    between(km([trip([stop(0, 'FR'), stop(1, 'IT')])]), 1090, 1120);
    between(km([trip([stop(0, 'IT', { placeName: 'Rome' }), stop(1, 'IT', { placeName: 'Milan' })])]), 470, 540);
    between(km([trip([stop(0, 'US', { placeName: 'San Francisco' }), stop(1, 'US'), stop(2, 'US', { placeName: 'Las Vegas' })])]), 650, 675);
  });

  it('leaves out a leg the flight log holds, and counts a leg in its arriving stop’s range', () => {
    const stops = [stop(0, 'FR', { placeName: 'Paris' }), stop(1, 'IT', { placeName: 'Rome' })];
    expect(km([trip(stops)], { flights: [{ tripId: 'trip-1', flownOn: '2025-06-05', fromAirport: 'CDG', toAirport: 'FCO' }] })).toBe(0);
    expect(km([trip([stop(0, 'FR', { arriveOn: '2025-12-28' }), stop(1, 'IT', { arriveOn: '2026-01-02' })])])).toBe(0);
  });
});
