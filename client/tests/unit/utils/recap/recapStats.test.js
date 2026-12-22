import { describe, expect, it } from 'vitest';
import { daysTravelling, recapStats } from '@/utils/recap/recapStats';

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
  };

  it('the year’s numbers in order, each with its word, the noughts left out', () => {
    expect(recapStats(recap)).toEqual([
      { key: 'countries', value: 2, label: 'countries' },
      { key: 'newCountries', value: 1, label: 'new country' },
      { key: 'continents', value: 1, label: 'continent' },
      { key: 'photos', value: 4, label: 'photos' },
      { key: 'stamps', value: 3, label: 'landmarks stamped' },
      { key: 'trips', value: 1, label: 'trip' },
      { key: 'days', value: 14, label: 'days travelling' },
      { key: 'moments', value: 1, label: 'moment' },
    ]);
  });

  it('a range’s own days (the year since a birthday), and nothing for no recap', () => {
    const since = { ...recap, year: null, from: '2025-07-10', to: '2026-07-10' };
    expect(recapStats(since).find((stat) => stat.key === 'days').value).toBe(5);
    expect(recapStats(null)).toEqual([]);
  });
});
