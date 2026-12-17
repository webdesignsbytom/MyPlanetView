// The photo album's folders and what you saw on a trip (docs/API.md "Photo folders", "Seen on a
// trip"): the pure rules.
import { describe, expect, it } from 'vitest';
import { folderCountry, folderCoverIds, photoFolders, photoMonths } from '../src/utils/photoGroups.js';
import { oneShotOnTrip, seenLandmarks, tripDays } from '../src/utils/tripSeen.js';

const at = (iso) => new Date(iso);
const row = (countryCode, tripId, count, first, last) => ({ countryCode, tripId, count, firstShotAt: at(first), lastShotAt: at(last) });

describe('folderCountry', () => {
  it('puts a UK photo with no nation among the unplaced on a map that splits the UK', () => {
    expect(folderCountry('GB', true)).toBeNull();
    expect(folderCountry('GB', false)).toBe('GB');
    expect(folderCountry('XE', true)).toBe('XE');
    expect(folderCountry(null, false)).toBeNull();
  });
});

// The album's years and months down its side (17 Dec 2026, the user's redesign)
describe('photoMonths', () => {
  it('lists each month with photos, newest first, with its newest photo; never a bad month', () => {
    const months = photoMonths({
      counts: [
        { month: '2012-03', count: 4 },
        { month: '2020-01', count: '9' },
        { month: '2020-1', count: 2 },
        { month: null, count: 1 },
      ],
      covers: [
        { id: 'b', month: '2020-01' },
        { id: 'a', month: '2012-03' },
      ],
    });
    expect(months).toEqual([
      { month: '2020-01', count: 9, coverId: 'b' },
      { month: '2012-03', count: 4, coverId: 'a' },
    ]);
    expect(photoMonths()).toEqual([]);
  });

  it('comes with the folders, its covers among theirs', () => {
    const folders = photoFolders({ counts: [], months: { counts: [{ month: '2024-02', count: 3 }], covers: [{ id: 'm', month: '2024-02' }] } });
    expect(folders.months).toEqual([{ month: '2024-02', count: 3, coverId: 'm' }]);
    expect(folderCoverIds(folders)).toContain('m');
    expect(photoFolders({ counts: [] }).months).toEqual([]);
  });
});

describe('photoFolders', () => {
  const counts = [
    row('VN', 't2012', 4, '2012-03-01', '2012-03-09'),
    row('VN', 't2020', 6, '2020-01-02', '2020-01-12'),
    row('VN', null, 2, '2017-05-05', '2017-05-06'),
    row('TH', 't2020', 3, '2020-01-13', '2020-01-15'),
    row(null, null, 1, '2019-01-01', '2019-01-01'),
  ];
  const covers = {
    byGroup: [
      { id: 'a', countryCode: 'VN', tripId: 't2012', countryPosition: 3 },
      { id: 'b', countryCode: 'VN', tripId: 't2020', countryPosition: 1 },
      { id: 'c', countryCode: 'VN', tripId: null, countryPosition: 2 },
      { id: 'd', countryCode: 'TH', tripId: 't2020', countryPosition: 5 },
      { id: 'e', countryCode: null, tripId: null, countryPosition: 1 },
    ],
    byTrip: [
      { id: 'b', tripId: 't2020' },
      { id: 'a', tripId: 't2012' },
    ],
  };
  const folders = photoFolders({ counts, covers });

  it('counts each country with its first and last day and its gallery’s first photo', () => {
    expect(folders.total).toBe(16);
    expect(folders.countries.map((c) => [c.countryCode, c.count, c.coverId])).toEqual([
      ['TH', 3, 'd'],
      ['VN', 12, 'b'],
    ]);
    const vietnam = folders.countries.find((c) => c.countryCode === 'VN');
    expect(vietnam.firstShotAt).toEqual(at('2012-03-01'));
    expect(vietnam.lastShotAt).toEqual(at('2020-01-12'));
  });

  it('counts each trip across its countries, newest first, with the trip gallery’s first photo', () => {
    expect(folders.trips.map((t) => [t.tripId, t.count, t.coverId])).toEqual([
      ['t2020', 9, 'b'],
      ['t2012', 4, 'a'],
    ]);
  });

  it('gives a country a folder for each of its trips, and its photos on no trip', () => {
    const vietnam = folders.groups.filter((g) => g.countryCode === 'VN');
    expect(vietnam.map((g) => [g.tripId, g.count, g.coverId])).toEqual([
      [null, 2, 'c'],
      ['t2012', 4, 'a'],
      ['t2020', 6, 'b'],
    ]);
  });

  it('keeps the unplaced and the photos on no trip apart', () => {
    expect(folders.unplaced).toMatchObject({ count: 1, coverId: 'e' });
    expect(folders.noTrip).toMatchObject({ count: 3 });
    expect(folders.noTrip.coverId).toBe('c');
  });

  it('merges a UK photo with no nation into the unplaced on a split map', () => {
    const split = photoFolders({
      counts: [row('GB', null, 2, '2010-01-01', '2010-01-02'), row(null, null, 1, '2011-01-01', '2011-01-01')],
      covers: { byGroup: [{ id: 'g', countryCode: 'GB', tripId: null, countryPosition: 4 }, { id: 'n', countryCode: null, tripId: null, countryPosition: 1 }], byTrip: [] },
      splitUk: true,
    });
    expect(split.countries).toEqual([]);
    expect(split.unplaced).toMatchObject({ count: 3, coverId: 'n' });
  });

  it('is empty for a map with no photos', () => {
    expect(photoFolders({})).toEqual({ total: 0, countries: [], unplaced: null, trips: [], noTrip: null, groups: [], months: [] });
  });

  it('lists every cover once', () => {
    expect(folderCoverIds(folders).sort()).toEqual(['a', 'b', 'c', 'd', 'e']);
  });
});

describe('tripDays', () => {
  it('runs from the start to the end, or the start alone', () => {
    expect(tripDays({ startDate: at('2015-05-10'), endDate: at('2015-05-20') }, '2026-01-01')).toEqual({ from: '2015-05-10', to: '2015-05-20' });
    expect(tripDays({ startDate: at('2015-05-10'), endDate: null, status: 'COMPLETED' }, '2026-01-01')).toEqual({ from: '2015-05-10', to: '2015-05-10' });
  });
  it('runs up to today while a trip with no end is under way', () => {
    expect(tripDays({ startDate: at('2026-01-02'), endDate: null, status: 'ACTIVE' }, '2026-01-09')).toEqual({ from: '2026-01-02', to: '2026-01-09' });
  });
  it('has none with no start', () => {
    expect(tripDays({ startDate: null, endDate: at('2015-05-20') }, '2026-01-01')).toBeNull();
  });
});

describe('seenLandmarks', () => {
  const bay = { id: 'bay', name: 'Ha Long Bay' };
  const hue = { id: 'hue', name: 'Hue' };
  const hoi = { id: 'hoi', name: 'Hoi An' };

  it('lists the landmarks the trip’s photos stamp, each photo earliest first, then the stops ticked', () => {
    const seen = seenLandmarks({
      matches: [
        { landmark: bay, photoId: 'p2', shotAt: at('2015-05-12') },
        { landmark: bay, photoId: 'p1', shotAt: at('2015-05-11') },
        { landmark: hue, photoId: 'p3', shotAt: at('2015-05-14') },
      ],
      stopLandmarkIds: ['hoi', 'bay', 'hue'],
      tickedIds: ['hoi', 'bay'],
      landmarksById: new Map([[hoi.id, hoi], [bay.id, bay], [hue.id, hue]]),
    });
    expect(seen).toEqual([
      { landmark: bay, how: 'photo', photoIds: ['p1', 'p2'] },
      { landmark: hue, how: 'photo', photoIds: ['p3'] },
      { landmark: hoi, how: 'tick', photoIds: [] },
    ]);
  });

  it('never lists a ticked landmark that isn’t one of the trip’s stops', () => {
    expect(seenLandmarks({ tickedIds: ['hoi'], stopLandmarkIds: [], landmarksById: new Map([[hoi.id, hoi]]) })).toEqual([]);
  });
});

describe('oneShotOnTrip', () => {
  const trip = { days: { from: '2015-05-10', to: '2015-05-20' }, places: new Set(['VN']), tripPhotoIds: new Set(['p1']) };

  it('is on the trip when one of its photos is', () => {
    expect(oneShotOnTrip({ photoIds: ['p1'], datePrecision: null }, trip)).toBe(true);
  });
  it('is on the trip when seen on one of its days in one of its places, or with no place', () => {
    expect(oneShotOnTrip({ photoIds: [], seenOn: at('2015-05-15'), datePrecision: 'DAY', countryCode: 'VN' }, trip)).toBe(true);
    expect(oneShotOnTrip({ photoIds: [], seenOn: at('2015-05-15'), datePrecision: 'DAY', countryCode: null }, trip)).toBe(true);
  });
  it('isn’t on another day, in another place, or dated only to a month', () => {
    expect(oneShotOnTrip({ photoIds: [], seenOn: at('2015-05-21'), datePrecision: 'DAY', countryCode: 'VN' }, trip)).toBe(false);
    expect(oneShotOnTrip({ photoIds: [], seenOn: at('2015-05-15'), datePrecision: 'DAY', countryCode: 'TH' }, trip)).toBe(false);
    expect(oneShotOnTrip({ photoIds: [], seenOn: at('2015-05-01'), datePrecision: 'MONTH', countryCode: 'VN' }, trip)).toBe(false);
    expect(oneShotOnTrip({ photoIds: [], seenOn: at('2015-05-15'), datePrecision: 'DAY', countryCode: 'VN' }, { ...trip, days: null })).toBe(false);
  });
});
