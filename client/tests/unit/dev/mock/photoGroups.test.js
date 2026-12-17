// The photo album's folders and what you saw on a trip in mock mode (src/dev/mock/photoGroups.js):
// the server's rules (utils/photoGroups.js, utils/tripSeen.js), compared here.
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { HOME_MAP, db, freshStore, get, registerAllRoutes, signIn, signOut } from './mockApi';
import * as folders from '../../../../../server/src/utils/photoGroups.js';
import * as seen from '../../../../../server/src/utils/tripSeen.js';
import { folderCountry, oneShotOnTrip, photoFolders, photoMonths, seenLandmarks, tripDays } from '@/dev/mock/photoGroups';

const at = (iso) => new Date(iso);
const row = (countryCode, tripId, count, first, last) => ({ countryCode, tripId, count, firstShotAt: at(first), lastShotAt: at(last) });

describe('the photo folders’ rules, as the server’s', () => {
  const cases = [
    {},
    {
      counts: [
        row('VN', 't1', 4, '2012-03-01', '2012-03-09'),
        row('VN', 't2', 6, '2020-01-02', '2020-01-12'),
        row('VN', null, 2, '2017-05-05', '2017-05-06'),
        row('TH', 't2', 3, '2020-01-13', '2020-01-15'),
        row('GB', null, 1, '2019-01-01', '2019-01-01'),
        row(null, null, 1, '2018-01-01', '2018-01-01'),
      ],
      covers: {
        byGroup: [
          { id: 'a', countryCode: 'VN', tripId: 't1', countryPosition: 3 },
          { id: 'b', countryCode: 'VN', tripId: 't2', countryPosition: 1 },
          { id: 'c', countryCode: 'VN', tripId: null, countryPosition: 2 },
          { id: 'd', countryCode: 'TH', tripId: 't2', countryPosition: 5 },
          { id: 'g', countryCode: 'GB', tripId: null, countryPosition: 0 },
          { id: 'e', countryCode: null, tripId: null, countryPosition: 1 },
        ],
        byTrip: [{ id: 'b', tripId: 't2' }, { id: 'a', tripId: 't1' }],
      },
      // The album's months (17 Dec 2026, the user's redesign)
      months: {
        counts: [
          { month: '2012-03', count: 4 },
          { month: '2020-01', count: 9 },
          { month: 'bad', count: 1 },
        ],
        covers: [
          { id: 'b', month: '2020-01' },
          { id: 'a', month: '2012-03' },
        ],
      },
    },
  ];

  it('makes the same folders, split or not', () => {
    for (const input of cases) {
      for (const splitUk of [false, true]) {
        expect(photoFolders({ ...input, splitUk })).toEqual(folders.photoFolders({ ...input, splitUk }));
      }
    }
  });

  it('counts the same months, newest first', () => {
    const input = cases[1].months;
    expect(photoMonths(input)).toEqual(folders.photoMonths(input));
    expect(photoMonths(input).map((m) => m.month)).toEqual(['2020-01', '2012-03']);
    expect(photoMonths({ counts: [], covers: [] })).toEqual([]);
  });

  it('places a UK photo the same way', () => {
    for (const code of ['GB', 'XE', null, 'FR']) {
      for (const split of [false, true]) expect(folderCountry(code, split)).toBe(folders.folderCountry(code, split));
    }
  });
});

describe('what you saw on a trip, as the server’s', () => {
  it('counts the same days', () => {
    const trips = [
      { startDate: at('2015-05-10'), endDate: at('2015-05-20') },
      { startDate: at('2015-05-10'), endDate: null, status: 'COMPLETED' },
      { startDate: at('2026-01-02'), endDate: null, status: 'ACTIVE' },
      { startDate: null, endDate: at('2015-05-20') },
    ];
    for (const trip of trips) expect(tripDays(trip, '2026-01-09')).toEqual(seen.tripDays(trip, '2026-01-09'));
  });

  it('finds the same landmarks and One Shots', () => {
    const bay = { id: 'bay' };
    const hoi = { id: 'hoi' };
    const input = {
      matches: [
        { landmark: bay, photoId: 'p2', shotAt: at('2015-05-12') },
        { landmark: bay, photoId: 'p1', shotAt: at('2015-05-11') },
      ],
      stopLandmarkIds: ['hoi', 'bay'],
      tickedIds: ['hoi'],
      landmarksById: new Map([['hoi', hoi], ['bay', bay]]),
    };
    expect(seenLandmarks(input)).toEqual(seen.seenLandmarks(input));
    const trip = { days: { from: '2015-05-10', to: '2015-05-20' }, places: new Set(['VN']), tripPhotoIds: new Set(['p1']) };
    const shots = [
      { photoIds: ['p1'] },
      { photoIds: [], seenOn: at('2015-05-15'), datePrecision: 'DAY', countryCode: 'VN' },
      { photoIds: [], seenOn: at('2015-05-15'), datePrecision: 'DAY', countryCode: 'TH' },
      { photoIds: [], seenOn: at('2015-05-21'), datePrecision: 'DAY', countryCode: null },
      { photoIds: [], seenOn: at('2015-05-01'), datePrecision: 'MONTH', countryCode: 'VN' },
    ];
    for (const shot of shots) expect(oneShotOnTrip(shot, trip)).toBe(seen.oneShotOnTrip(shot, trip));
  });
});

describe('the mock’s routes', () => {
  beforeAll(() => registerAllRoutes());
  beforeEach(() => freshStore());

  it('counts the map’s photos into folders, and a viewer never sees a hidden one', async () => {
    const res = await get(`/api/maps/${HOME_MAP}/photo-groups`);
    expect(res.status).toBe(200);
    const mine = res.data;
    const onMap = db().photos.filter((p) => p.mapId === HOME_MAP);
    expect(mine.total).toBe(onMap.length);
    const counted = mine.countries.reduce((n, c) => n + c.count, 0) + (mine.unplaced?.count ?? 0);
    expect(counted).toBe(onMap.length);
    expect(mine.trips.reduce((n, t) => n + t.count, 0) + (mine.noTrip?.count ?? 0)).toBe(onMap.length);
    expect(mine.countries[0].cover).toMatchObject({ thumbUrl: expect.any(String) });
    // Through the map's link, signed out: no hidden photo
    const code = db().maps.find((m) => m.id === HOME_MAP).shareCode;
    db().maps.find((m) => m.id === HOME_MAP).linkAccess = 'ANYONE_WITH_LINK';
    const hidden = onMap.filter((p) => p.hidden).length;
    expect(hidden).toBeGreaterThan(0);
    signOut();
    const shared = (await get(`/api/shared/${code}/photo-groups`)).data;
    signIn();
    expect(shared.total).toBeLessThanOrEqual(onMap.length - hidden);
    expect([...shared.countries, ...shared.groups].map((f) => f.cover?.id)).not.toContain(onMap.find((p) => p.hidden).id);
  });

  it('counts the map’s photos by the month taken, each with its newest photo', async () => {
    const { months } = (await get(`/api/maps/${HOME_MAP}/photo-groups`)).data;
    const onMap = db().photos.filter((p) => p.mapId === HOME_MAP);
    expect(months.reduce((n, m) => n + m.count, 0)).toBe(onMap.length);
    expect(months.map((m) => m.month)).toEqual([...months.map((m) => m.month)].sort().reverse());
    expect(months[0].cover).toMatchObject({ id: expect.any(String), thumbUrl: expect.any(String) });
  });

  it('lists the photos first added first, each with the day it was added', async () => {
    const added = (await get(`/api/maps/${HOME_MAP}/photos?order=firstAdded&limit=60`)).data.photos;
    expect(added[0].addedAt).toEqual(expect.any(String));
    const days = added.map((p) => p.addedAt);
    expect(days).toEqual([...days].sort());
  });

  it('lists the photos on no trip, and newest taken first', async () => {
    const noTrip = (await get(`/api/maps/${HOME_MAP}/photos?tripId=none&limit=60`)).data.photos;
    expect(noTrip.every((p) => !p.tripId)).toBe(true);
    const recent = (await get(`/api/maps/${HOME_MAP}/photos?order=recent&limit=60`)).data.photos;
    const shot = recent.map((p) => db().photos.find((q) => q.id === p.id).shotAt ?? '');
    expect(shot).toEqual([...shot].sort().reverse());
  });

  it('lists what was seen on a trip', async () => {
    const trip = db().trips.find((t) => t.mapId === HOME_MAP && db().photos.some((p) => p.tripId === t.id && db().photoLandmarks.some((pl) => pl.photoId === p.id && pl.confirmed)));
    const res = await get(`/api/trips/${trip.id}/seen`);
    expect(res.status).toBe(200);
    expect(res.data.landmarks.length).toBeGreaterThan(0);
    expect(res.data.landmarks[0]).toMatchObject({ how: 'photo', name: expect.any(String) });
    expect((await get('/api/trips/nope/seen')).status).toBe(404);
  });
});
