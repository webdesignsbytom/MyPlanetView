// The distance travelled between a range's trips' stops (src/utils/tripDistance.js; 22 Dec 2026,
// the user's wish: "a calculation of flights, trip stops between place in any way"), pure.
import { describe, expect, it } from 'vitest';
import { tripLegsKm } from '../src/utils/tripDistance.js';

const YEAR = { from: new Date('2025-01-01T00:00:00Z'), to: new Date('2026-01-01T00:00:00Z') };
const stop = (position, countryCode, more = {}) => ({ position, countryCode, landmarkId: null, placeName: null, arriveOn: null, ...more });
const trip = (stops, more = {}) => ({ id: 'trip-1', startDate: new Date('2025-06-01T00:00:00Z'), endDate: new Date('2025-06-20T00:00:00Z'), stops, ...more });
const km = (trips, more = {}) => tripLegsKm({ trips, range: YEAR, ...more });
// Paris to Rome, capital to capital, is about 1,106 km
const PARIS_ROME = [1090, 1120];
const between = (value, [low, high]) => {
  expect(value).toBeGreaterThanOrEqual(low);
  expect(value).toBeLessThanOrEqual(high);
};

describe('tripLegsKm', () => {
  it('a landmark’s stop is where the landmark is, each leg in order', () => {
    const landmarkPositions = new Map([
      ['a', { latitude: 0, longitude: 0 }],
      ['b', { latitude: 0, longitude: 1 }],
      ['c', { latitude: 0, longitude: 3 }],
    ]);
    // Out of order on purpose: by position, a → b → c, 1° then 2° along the equator
    const stops = [stop(2, 'EC', { landmarkId: 'c' }), stop(0, 'EC', { landmarkId: 'a' }), stop(1, 'EC', { landmarkId: 'b' })];
    between(km([trip(stops)], { landmarkPositions }), [333, 334]);
  });

  it('a town by its name, among its country’s capitals and airports’ cities, accents and case aside', () => {
    between(km([trip([stop(0, 'FR', { placeName: 'Paris' }), stop(1, 'IT', { placeName: 'rome' })])]), PARIS_ROME);
    // San Francisco to Las Vegas, by their airports' cities, about 663 km
    between(km([trip([stop(0, 'US', { placeName: 'San Francisco' }), stop(1, 'US', { placeName: 'Las Vegas' })])]), [650, 675]);
    // "Nice, Alpes-Maritimes" is Nice; "São Paulo" with or without its accent
    expect(km([trip([stop(0, 'FR', { placeName: 'Nice' }), stop(1, 'FR', { placeName: 'Paris' })])])).toBeGreaterThan(600);
    expect(km([trip([stop(0, 'BR', { placeName: 'Sao Paulo' }), stop(1, 'BR', { placeName: 'São Paulo' })])])).toBe(0);
    // A city whose airports are in towns of their own, by an airport's name: Milan (Malpensa's,
    // its city Ferno), about 513 km from Rome
    between(km([trip([stop(0, 'IT', { placeName: 'Rome' }), stop(1, 'IT', { placeName: 'Milan' })])]), [470, 540]);
  });

  it('a country alone is its capital, unless the trip has a place in that country', () => {
    between(km([trip([stop(0, 'FR'), stop(1, 'IT')])]), PARIS_ROME);
    // Never San Francisco → Washington → Las Vegas
    between(km([trip([stop(0, 'US', { placeName: 'San Francisco' }), stop(1, 'US'), stop(2, 'US', { placeName: 'Las Vegas' })])]), [650, 675]);
    // A town it can't find is as a country alone
    between(km([trip([stop(0, 'FR', { placeName: 'Nowhere-sur-Mer' }), stop(1, 'IT', { placeName: 'Rome' })])]), PARIS_ROME);
  });

  it('leaves out the legs the flight log holds: the trip’s own flights, or one flown during it', () => {
    const stops = [stop(0, 'FR', { placeName: 'Paris' }), stop(1, 'IT', { placeName: 'Rome' })];
    const flight = { tripId: 'trip-1', flownOn: new Date('2025-06-05T00:00:00Z'), fromAirport: 'CDG', toAirport: 'FCO' };
    expect(km([trip(stops)], { flights: [flight] })).toBe(0);
    expect(km([trip(stops)], { flights: [{ ...flight, tripId: null }] })).toBe(0);
    // Another trip's, or one flown outside its days, isn't this leg
    between(km([trip(stops)], { flights: [{ ...flight, tripId: 'trip-2' }] }), PARIS_ROME);
    between(km([trip(stops)], { flights: [{ ...flight, tripId: null, flownOn: new Date('2025-08-01T00:00:00Z') }] }), PARIS_ROME);
    // The other way round isn't this leg either
    between(km([trip(stops)], { flights: [{ ...flight, fromAirport: 'FCO', toAirport: 'CDG' }] }), PARIS_ROME);
  });

  it('in one country, a flown leg’s airports are near its stops', () => {
    const stops = [stop(0, 'US', { placeName: 'San Francisco' }), stop(1, 'US', { placeName: 'Las Vegas' })];
    const flight = { tripId: 'trip-1', flownOn: '2025-06-05', fromAirport: 'SFO', toAirport: 'LAS' };
    expect(km([trip(stops)], { flights: [flight] })).toBe(0);
    // New York to Los Angeles was some other leg
    between(km([trip(stops)], { flights: [{ ...flight, fromAirport: 'JFK', toAirport: 'LAX' }] }), [650, 675]);
  });

  it('a leg counts in the range its arriving stop’s day is in, else its trip’s first day', () => {
    const stops = [stop(0, 'FR', { arriveOn: '2025-12-28' }), stop(1, 'IT', { arriveOn: '2026-01-02' })];
    expect(km([trip(stops)])).toBe(0);
    between(km([trip(stops)], { range: { from: '2026-01-01', to: '2027-01-01' } }), PARIS_ROME);
    // Undated stops: the trip's first day
    expect(km([trip([stop(0, 'FR'), stop(1, 'IT')], { startDate: new Date('2024-12-30T00:00:00Z') })])).toBe(0);
  });

  it('nothing for no trips, one stop, or no range', () => {
    expect(km([])).toBe(0);
    expect(km([trip([stop(0, 'FR')])])).toBe(0);
    expect(tripLegsKm({ trips: [trip([stop(0, 'FR'), stop(1, 'IT')])] })).toBe(0);
  });
});
