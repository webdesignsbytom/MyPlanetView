import { describe, expect, it } from 'vitest';
import { daysTravelling, recapStats } from '@/utils/recap/recapStats';
import { distanceParts } from '@/utils/flights/flightLog';
import { distanceComparison } from '@/utils/map/distanceComparisons';

const YEAR = { from: '2025-01-01', to: '2026-01-01' };

describe('daysTravelling', () => {
  it('counts each day of the trips once, both ends included', () => {
    expect(daysTravelling([{ startDate: '2025-07-01', endDate: '2025-07-14' }], YEAR)).toBe(14);
    // Overlapping trips share their days
    expect(
      daysTravelling(
        [
          { startDate: '2025-07-01', endDate: '2025-07-14' },
          { startDate: '2025-07-10', endDate: '2025-07-20' },
        ],
        YEAR,
      ),
    ).toBe(20);
  });

  it('only the year’s own days, a one-day trip, and nothing for undated ones', () => {
    expect(daysTravelling([{ startDate: '2024-12-28', endDate: '2025-01-03' }], YEAR)).toBe(3);
    expect(daysTravelling([{ startDate: '2025-12-30', endDate: '2026-01-05' }], YEAR)).toBe(2);
    expect(daysTravelling([{ startDate: '2025-05-03', endDate: null }], YEAR)).toBe(1);
    expect(daysTravelling([{ startDate: null, endDate: null }, { startDate: '2025-05-09', endDate: '2025-05-01' }], YEAR)).toBe(0);
    expect(daysTravelling([{ startDate: '2025-05-03T00:00:00.000Z', endDate: '2025-05-04T00:00:00.000Z' }], YEAR)).toBe(2);
    expect(daysTravelling([{ startDate: '2025-05-03', endDate: '2025-05-04' }], {})).toBe(0);
  });
});

describe('recapStats', () => {
  const recap = {
    year: 2025,
    countries: 2,
    newCountries: ['IT'],
    continents: 1,
    specialPlaces: 0,
    photos: 4,
    videos: 0,
    stamps: { count: 3, landmarks: [] },
    trips: [{ startDate: '2025-07-01', endDate: '2025-07-14' }],
    moments: 1,
    flights: { count: 0, distanceKm: 0, airports: 0, airlines: 0 },
    oneShots: 0,
  };
  const flying = { ...recap, flights: { count: 3, distanceKm: 12485, airports: 3, airlines: 1 }, oneShots: 2 };

  it('the year’s numbers in order, each with its word, the noughts left out', () => {
    expect(recapStats(recap)).toEqual([
      { key: 'countries', value: 2, shown: '2', label: 'countries' },
      { key: 'newCountries', value: 1, shown: '1', label: 'new country' },
      { key: 'continents', value: 1, shown: '1', label: 'continent' },
      { key: 'trips', value: 1, shown: '1', label: 'trip' },
      { key: 'days', value: 14, shown: '14', label: 'days travelling' },
      { key: 'photos', value: 4, shown: '4', label: 'photos' },
      { key: 'stamps', value: 3, shown: '3', label: 'landmarks stamped' },
      { key: 'moments', value: 1, shown: '1', label: 'moment' },
    ]);
  });

  // 22 Dec 2026, the user's wish: "airports stamps, flights taken, distance travelled, one shots completed"
  it('the flight log’s numbers after the trips’, the One Shots before the moments', () => {
    const stats = recapStats(flying);
    expect(stats.map((stat) => stat.key)).toEqual([
      'countries',
      'newCountries',
      'continents',
      'trips',
      'days',
      'flights',
      'distance',
      'airports',
      'airlines',
      'photos',
      'stamps',
      'oneShots',
      'moments',
    ]);
    const of = (key) => stats.find((stat) => stat.key === key);
    expect(of('flights')).toMatchObject({ value: 3, label: 'flights taken' });
    expect(of('airports')).toMatchObject({ value: 3, label: 'airport stamps' });
    expect(of('airlines')).toMatchObject({ value: 1, label: 'airline' });
    expect(of('oneShots')).toMatchObject({ value: 2, label: 'One Shots completed' });
    // The distance with thousands marked and what it's like
    expect(of('distance')).toEqual({ key: 'distance', value: 12485, shown: '12,485', label: `km travelled, ${distanceComparison(12485).words}` });
  });

  it('the distance flown in miles on a map shown in miles', () => {
    const distance = recapStats(flying, { unit: 'miles' }).find((stat) => stat.key === 'distance');
    expect(distance.shown).toBe(distanceParts(12485, 'miles').value);
    expect(distance.label).toMatch(/^miles travelled, /);
  });

  // The same day: "people travel in other ways ... trip stops between place in any way"
  it('the distance travelled is the flights’ and the km between the trips’ stops, either alone too', () => {
    const of = (r) => recapStats(r).find((stat) => stat.key === 'distance');
    expect(of({ ...flying, tripDistanceKm: 515 }).value).toBe(13000);
    expect(of({ ...recap, tripDistanceKm: 515 })).toMatchObject({ value: 515, shown: '515' });
    expect(of({ ...recap, tripDistanceKm: 515 }).label).toMatch(/^km travelled/);
    expect(of(recap)).toBeUndefined();
  });

  // 2 Jan 2027, the user: "all stats should match and be correct": the server's own total, the
  // statistics' rule kept to the range, rather than adding the parts here
  it('the distance travelled is the reply’s distanceKm when it has one, nought included', () => {
    const of = (r) => recapStats(r).find((stat) => stat.key === 'distance');
    expect(of({ ...flying, tripDistanceKm: 515, distanceKm: 14_200 })).toMatchObject({ value: 14200, shown: '14,200' });
    expect(of({ ...recap, distanceKm: 730 })).toMatchObject({ value: 730, shown: '730' });
    // Nought is nought, whatever the parts say
    expect(of({ ...flying, tripDistanceKm: 515, distanceKm: 0 })).toBeUndefined();
  });

  it('a reply with no flight log numbers has none', () => {
    const { flights, oneShots, ...older } = flying;
    expect(flights && oneShots).toBeTruthy();
    expect(recapStats(older).map((stat) => stat.key)).not.toContain('flights');
  });

  it('a range’s own days (the year since a birthday), and nothing for no recap', () => {
    const since = { ...recap, year: null, from: '2025-07-10', to: '2026-07-10' };
    expect(recapStats(since).find((stat) => stat.key === 'days').value).toBe(5);
    expect(recapStats(null)).toEqual([]);
  });
});
