import { beforeEach, describe, expect, it } from 'vitest';
import { parseRecapRange, parseRecapYear, rangeRecap, yearRecap } from '@/dev/mock/recaps';
import { HOME_MAP, db, freshStore } from './mockApi';

beforeEach(() => freshStore());

const home = () => db().maps.find((m) => m.id === HOME_MAP);

describe('parseRecapYear', () => {
  it('takes a year from 1900 to next year', () => {
    const now = new Date('2026-11-23T00:00:00Z');
    expect(parseRecapYear('2025', now)).toBe(2025);
    expect(parseRecapYear('1900', now)).toBe(1900);
    expect(parseRecapYear('2027', now)).toBe(2027);
    for (const bad of ['2028', '1899', '25', 'abcd', '2025.5', null, undefined]) expect(parseRecapYear(bad, now)).toBeNull();
  });
});

describe('yearRecap', () => {
  it('gives the test user’s 2025: France and Italy, 4 photos, 4 stamps, Paris again and the Italian trip, and a moment', () => {
    const recap = yearRecap(home(), 'OWNER', 2025);
    expect(recap.places).toEqual(['FR', 'IT']);
    expect(recap.countries).toBe(2);
    expect(recap.newCountries).toEqual(['IT']);
    expect(recap.photos).toBe(4);
    expect(recap.videos).toBe(0);
    expect(recap.stamps.count).toBe(4);
    expect(recap.trips.map((t) => t.title)).toEqual(['Paris again', 'Italian summer']);
    // Each trip's countries, and the day each place was first reached (22 Dec 2026, as the server's)
    expect(recap.trips.map((t) => t.countryCodes)).toEqual([['FR'], ['IT']]);
    expect(recap.firstReached.map((row) => row.countryCode)).toEqual(['FR', 'IT']);
    expect(recap.firstReached.every((row) => /^2025-\d\d-\d\d$/.test(row.on))).toBe(true);
    expect(recap.moments).toBe(1);
    expect(recap.continents).toBe(1);
    expect(recap.topCountries[0]).toEqual({ countryCode: 'IT', photos: 3 });
    expect(recap.highlights.map((h) => h.countryCode)).toEqual(['IT', 'FR']);
    expect(recap.highlights[0].displayUrl).toMatch(/display\.webp$/);
  });

  it('lists the years with something in them, newest first, never a planned trip’s', () => {
    const { years } = yearRecap(home(), 'OWNER', 2025);
    // Venice and Vienna in 2026; Japan, planned for 2027, isn't one
    expect(years[0]).toBe(2026);
    expect(years).toContain(2014);
    expect(years).not.toContain(2027);
    expect(years).toEqual([...years].sort((a, b) => b - a));
  });

  it('counts only what the caller may see', () => {
    // The hidden photo of Belém is 2021's, and the hidden party moment is undated
    expect(yearRecap(home(), 'OWNER', 2021).photos - yearRecap(home(), 'VIEWER', 2021).photos).toBe(1);
  });

  it('is empty for a year with nothing in it', () => {
    const recap = yearRecap(home(), 'OWNER', 1950);
    expect(recap).toMatchObject({ places: [], countries: 0, photos: 0, moments: 0, trips: [], stamps: { count: 0, landmarks: [] }, highlights: [] });
  });
});

// Any days up to a year apart (8 Dec 2026, the year since a birthday), as the server's
describe('parseRecapRange', () => {
  const now = new Date('2026-12-08T00:00:00Z');

  it('takes two days, the second after the first, at most 366 apart', () => {
    expect(parseRecapRange({ from: '2025-01-14', to: '2026-01-14' }, now)).toEqual({ from: new Date('2025-01-14T00:00:00Z'), to: new Date('2026-01-14T00:00:00Z') });
    expect(parseRecapRange({ from: '2024-01-01', to: '2025-01-01' }, now)).not.toBeNull();
  });

  it('refuses anything else', () => {
    for (const range of [
      {},
      { from: '2025-01-14' },
      { from: '2026-01-14', to: '2025-01-14' },
      { from: '2025-01-14', to: '2025-01-14' },
      { from: '2024-01-01', to: '2025-01-03' },
      { from: '1899-06-01', to: '1900-01-01' },
      { from: '2027-06-01', to: '2028-06-01' },
      { from: '2025-02-30', to: '2026-01-01' },
      { from: 20250114, to: 20260114 },
    ]) {
      expect(parseRecapRange(range, now), JSON.stringify(range)).toBeNull();
    }
  });
});

describe('rangeRecap', () => {
  it('counts a whole year’s days as that year’s recap, saying which days, without the years', () => {
    const range = parseRecapRange({ from: '2025-01-01', to: '2026-01-01' });
    const { year, years, ...sameYear } = yearRecap(home(), 'OWNER', 2025);
    expect(year).toBe(2025);
    expect(years.length).toBeGreaterThan(0);
    const recap = rangeRecap(home(), 'OWNER', range);
    expect(recap).toEqual({ ...sameYear, year: null, from: '2025-01-01', to: '2026-01-01' });
    expect(recap.years).toBeUndefined();
  });

  it('counts only the days asked for', () => {
    const half = rangeRecap(home(), 'OWNER', parseRecapRange({ from: '2025-01-01', to: '2025-07-01' }));
    const whole = yearRecap(home(), 'OWNER', 2025);
    expect(half.photos).toBeLessThanOrEqual(whole.photos);
    expect(half.from).toBe('2025-01-01');
    expect(half.to).toBe('2025-07-01');
    expect(rangeRecap(home(), 'OWNER', parseRecapRange({ from: '1950-01-01', to: '1950-12-31' }))).toMatchObject({ places: [], photos: 0, trips: [] });
  });
});
