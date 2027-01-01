// The photo album's views and folders (src/utils/photos/photoFolders.js; docs/API.md "Photo folders").
import { beforeEach, describe, expect, it } from 'vitest';
import {
  ALBUM_VIEWS,
  ALBUM_VIEW_IDS,
  ALBUM_VIEW_KEY,
  UNPLACED_TITLE,
  UNPLACED_VIEW,
  albumViewChoices,
  countryFolders,
  countryTripFolders,
  folderFilters,
  folderLine,
  folderYears,
  keepAlbumView,
  keptAlbumView,
  albumYears,
  monthHeading,
  monthName,
  monthRange,
  monthTitle,
  tripCountryWords,
  tripFolders,
  yearRange,
} from '@/utils/photos/photoFolders';

const trips = [
  { id: 't2012', title: 'Vietnam 2012', startDate: '2012-03-01', endDate: '2012-03-10' },
  { id: 't2015', title: 'Vietnam 2015', startDate: '2015-05-10', endDate: '2015-05-20', coverThumbUrl: '/t2015.jpg' },
  { id: 't2020', title: 'Vietnam 2020', startDate: '2020-01-02', endDate: '2020-01-12' },
];
const groups = {
  total: 13,
  countries: [
    { countryCode: 'VN', count: 11, firstShotAt: '2012-03-02T00:00:00Z', lastShotAt: '2020-01-05T00:00:00Z', cover: { id: 'v' } },
    { countryCode: 'FR', count: 1, firstShotAt: '2019-06-01T00:00:00Z', lastShotAt: '2019-06-01T00:00:00Z', cover: null },
  ],
  unplaced: { count: 1, firstShotAt: null, lastShotAt: null, cover: null },
  trips: [
    { tripId: 't2012', count: 3, cover: null },
    { tripId: 't2020', count: 4, cover: { id: 'c20' } },
    { tripId: 't2015', count: 2, cover: null },
  ],
  noTrip: { count: 4, cover: null },
  groups: [
    { countryCode: 'VN', tripId: 't2020', count: 4 },
    { countryCode: 'VN', tripId: 't2012', count: 3 },
    { countryCode: 'VN', tripId: 't2015', count: 2 },
    { countryCode: 'VN', tripId: null, count: 2 },
    { countryCode: 'FR', tripId: null, count: 1 },
    { countryCode: null, tripId: null, count: 1 },
  ],
};

describe('monthHeading', () => {
  it('names the month the camera says, else says the date isn’t known', () => {
    expect(monthHeading({ takenAt: '2015-05-12T08:00:00Z' })).toBe('May 2015');
    expect(monthHeading({ takenAt: null })).toBe('Date not known');
  });
  // A photo with no day taken is in the month it was added, as the server counts it (17 Dec 2026)
  it('uses the day added when the camera says nothing', () => {
    expect(monthHeading({ takenAt: null, addedAt: '2026-11-03T10:00:00Z' })).toBe('November 2026');
    expect(monthHeading({ takenAt: '2015-05-12', addedAt: '2026-11-03' })).toBe('May 2015');
  });
});

// The album's years and months down the side (17 Dec 2026, the user's redesign)
describe('the album’s months', () => {
  it('names a month and the days its photos were taken between', () => {
    expect(monthName('2024-02')).toBe('February');
    expect(monthTitle('2024-02')).toBe('February 2024');
    expect(monthTitle('2024')).toBe('');
    expect(monthRange('2024-02')).toEqual({ shotFrom: '2024-02-01', shotTo: '2024-03-01' });
    expect(monthRange('2024-12')).toEqual({ shotFrom: '2024-12-01', shotTo: '2025-01-01' });
    expect(monthRange('nonsense')).toBeNull();
    expect(yearRange('2024')).toEqual({ shotFrom: '2024-01-01', shotTo: '2025-01-01' });
    expect(yearRange('24')).toBeNull();
  });

  it('groups the months into years, newest first, each year counted and with its newest month’s cover', () => {
    const years = albumYears([
      { month: '2023-07', count: 4, cover: { id: 'jul' } },
      { month: '2024-01', count: 2, cover: { id: 'jan' } },
      { month: '2024-02', count: 3, cover: null },
      { month: 'bad', count: 9, cover: null },
    ]);
    expect(years.map((y) => [y.year, y.count, y.cover?.id ?? null])).toEqual([
      ['2024', 5, 'jan'],
      ['2023', 4, 'jul'],
    ]);
    expect(years[0].months.map((m) => [m.month, m.label, m.count])).toEqual([
      ['2024-02', 'February', 3],
      ['2024-01', 'January', 2],
    ]);
    expect(albumYears(null)).toEqual([]);
  });
});

describe('folder words', () => {
  it('says the years and the count', () => {
    expect(folderYears({ firstShotAt: '2012-03-02', lastShotAt: '2020-01-05' })).toBe('2012 to 2020');
    expect(folderYears({ firstShotAt: '2019-06-01', lastShotAt: '2019-06-02' })).toBe('2019');
    expect(folderYears({})).toBe('');
    expect(folderLine({ count: 1, firstShotAt: '2019-06-01', lastShotAt: '2019-06-01' })).toBe('1 photo · 2019');
  });
});

describe('countryFolders', () => {
  it('lists the countries A to Z by name, then the unplaced', () => {
    expect(countryFolders(groups).map((f) => [f.key, f.title, f.line])).toEqual([
      ['FR', 'France', '1 photo · 2019'],
      ['VN', 'Vietnam', '11 photos · 2012 to 2020'],
      // One name for them everywhere (2 Jan 2027, the browser test run's finding 16)
      ['unplaced', 'Unplaced photos', '1 photo'],
    ]);
    expect(countryFolders(null)).toEqual([]);
  });
});

// 2 Jan 2027, the browser test run's finding 16 (the user: "add a section on the album for unplaced")
describe('albumViewChoices', () => {
  const ids = (choices) => choices.map((choice) => choice.id);
  it('adds "Unplaced photos" with its count, last, while there are some', () => {
    const choices = albumViewChoices(1234);
    expect(ids(choices)).toEqual([...ALBUM_VIEW_IDS, UNPLACED_VIEW]);
    expect(choices.at(-1)).toEqual({ id: 'unplaced', label: 'Unplaced photos (1,234)' });
    expect(UNPLACED_TITLE).toBe('Unplaced photos');
  });
  it('leaves it out with none, unless it’s the view showing (its count not known yet)', () => {
    expect(albumViewChoices(0)).toBe(ALBUM_VIEWS);
    expect(albumViewChoices(null, 'added')).toBe(ALBUM_VIEWS);
    expect(albumViewChoices(null, UNPLACED_VIEW).at(-1)).toEqual({ id: 'unplaced', label: 'Unplaced photos' });
  });
});

describe('tripFolders', () => {
  it('lists the trips newest first, named from the map’s trips, then those on no trip', () => {
    const folders = tripFolders(groups, trips);
    expect(folders.map((f) => [f.key, f.title])).toEqual([
      ['t2020', 'Vietnam 2020'],
      ['t2015', 'Vietnam 2015'],
      ['t2012', 'Vietnam 2012'],
      ['none', 'Not on a trip'],
    ]);
    // With no photo of its own for a cover, the trip's own cover
    expect(folders[1].cover).toMatchObject({ thumbUrl: '/t2015.jpg' });
    expect(folders[0].line).toMatch(/^4 photos · /);
    // On its card, the year alone (17 Dec 2026)
    expect(folders[0].cardLine).toBe('4 photos · 2020');
    const longTrip = tripFolders(groups, [{ id: 't2012', title: 'Long', startDate: '2012-12-20', endDate: '2013-01-04' }]).find((f) => f.key === 't2012');
    expect(longTrip.cardLine).toBe('3 photos · 2012 to 2013');
  });

  it('says which countries a trip’s photos were taken in, A to Z', () => {
    const withFrance = { ...groups, groups: [...groups.groups, { countryCode: 'FR', tripId: 't2020', count: 1 }] };
    expect(tripCountryWords(withFrance, 't2020')).toBe('France · Vietnam');
    expect(tripCountryWords(groups, 'none')).toBe('');
    expect(tripCountryWords(null, 't2020')).toBe('');
  });
});

describe('countryTripFolders', () => {
  it('gives a country a folder for each trip, oldest first, then its photos on no trip', () => {
    expect(countryTripFolders(groups, 'VN', trips).map((f) => [f.key, f.title, f.count])).toEqual([
      ['t2012', 'Vietnam 2012', 3],
      ['t2015', 'Vietnam 2015', 2],
      ['t2020', 'Vietnam 2020', 4],
      ['none', 'Not on a trip', 2],
    ]);
  });
  it('gives none where they’d say nothing: no trip, or every photo from one', () => {
    expect(countryTripFolders(groups, 'FR', trips)).toEqual([]);
    expect(countryTripFolders({ ...groups, groups: [{ countryCode: 'VN', tripId: 't2012', count: 3 }] }, 'VN', trips)).toEqual([]);
  });
});

describe('folderFilters', () => {
  it('narrows the list to a folder', () => {
    const source = { mapId: 'm' };
    expect(folderFilters(source, { kind: 'country', code: 'VN' })).toEqual({ mapId: 'm', country: 'VN' });
    expect(folderFilters(source, { kind: 'unplaced' })).toEqual({ mapId: 'm', unplaced: true });
    expect(folderFilters(source, { kind: 'trip', tripId: 'none' })).toEqual({ mapId: 'm', tripId: 'none' });
    expect(folderFilters(source, { kind: 'trip', tripId: 't1' }, { country: 'VN' })).toEqual({ mapId: 'm', tripId: 't1', country: 'VN' });
  });
});

describe('the view kept for the visit', () => {
  beforeEach(() => sessionStorage.clear());
  it('starts on the newest added, and keeps only a view that exists', () => {
    expect(keptAlbumView()).toBe('added');
    keepAlbumView('trip');
    expect(keptAlbumView()).toBe('trip');
    // The search's view (15 Dec 2026, the user's wish: "a search by tag button")
    keepAlbumView('tags');
    expect(keptAlbumView()).toBe('tags');
    sessionStorage.setItem(ALBUM_VIEW_KEY, 'nonsense');
    expect(keptAlbumView()).toBe('added');
  });
  // The upload's note opens the album on it (2 Jan 2027, the browser test run's finding 16)
  it('keeps the unplaced photos’ section too', () => {
    keepAlbumView(UNPLACED_VIEW);
    expect(keptAlbumView()).toBe('unplaced');
  });
});
