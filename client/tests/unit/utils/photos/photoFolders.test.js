// The photo album's views and folders (src/utils/photos/photoFolders.js; docs/API.md "Photo folders").
import { beforeEach, describe, expect, it } from 'vitest';
import {
  ALBUM_VIEW_KEY,
  countryFolders,
  countryTripFolders,
  folderFilters,
  folderLine,
  folderYears,
  keepAlbumView,
  keptAlbumView,
  monthHeading,
  tripFolders,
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
      ['unplaced', 'No country yet', '1 photo'],
    ]);
    expect(countryFolders(null)).toEqual([]);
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
});
