// The mock tells a badge's story as the server does (server/src/utils/badgeStories.js): the same
// facts give the same story, badge for badge.
import { beforeEach, describe, expect, it } from 'vitest';
import { STORY_KINDS, badgeStory, bucketItems, capitalItems, mapBadgeStories, mapBadgeStory, mapPlaces, storyBadge, travellerPlaces } from '@/dev/mock/badgeStories';
import { BADGES, mapBadges } from '@/dev/mock/achievements';
import { COUNTRIES } from '@/utils/map/countries';
import * as server from '../../../../../server/src/utils/badgeStories.js';
import { HOME_MAP, db, freshStore } from './mockApi';

beforeEach(() => freshStore());

const continentByCode = new Map(COUNTRIES.map((c) => [c.code, c.continent]));
const day = (i) => `20${String(10 + Math.floor(i / 12)).padStart(2, '0')}-${String((i % 12) + 1).padStart(2, '0')}-0${(i % 9) + 1}`;
const PLACES = ['GB', 'IE', 'XE', 'XC', 'FR', 'AQ', 'XS', 'XH', 'DK', 'SE', 'NO', 'JP', 'KE', 'MA', 'US', 'BR', 'AU', 'XN', 'NZ', 'EE', 'LV', 'LT'].map(
  (code, i) => ({ code, on: i % 5 === 4 ? null : day(i) }),
);
const STAMPS = ['FR', 'FR', 'IT', 'MT', 'MT', 'JP', 'FR', 'KE'].map((code, i) => ({
  landmarkId: `l-${i}`,
  name: `Landmark ${i}`,
  code,
  isUnesco: i % 2 === 0,
  on: day(i),
  ticked: i === 3,
}));
const ONE_SHOTS = ['lion', 'northern-lights', 'leopard', 'african-elephant', 'puffin', 'african-buffalo', 'rhino', 'trans-siberian'].map((itemKey, i) => ({
  itemKey,
  code: i % 3 ? 'KE' : null,
  on: day(i),
  datePrecision: ['DAY', 'MONTH', 'YEAR'][i % 3],
}));
const THEMES = ['Doors', 'Worst weather', 'Reflections', 'Markets'].map((title, i) => ({ title, month: `2026-0${i + 1}-01`, on: `2026-0${i + 1}-03` }));
// Capital cities ticked (job 19): enough for the first two badges
const CAPITAL_KEYS = ['Q90', 'Q84', 'Q23436', 'Q220', 'Q5465', 'Q3926', 'Q1761', 'Q597', 'Q727', 'Q1764', 'Q1748', 'Q2807', 'Q1754', 'Q1757', 'Q216', 'Q1085', 'Q1741', 'Q1435', 'Q3820', 'Q19660', 'Q437', 'Q36600', 'Q472', 'Q1770', 'Q585', 'Q2280'];
const CAPITAL_TICKS = CAPITAL_KEYS.map((capitalKey, i) => ({ capitalKey, createdAt: `2025-0${(i % 9) + 1}-1${i % 10}T10:00:00.000Z` }));
const PHOTO = { id: 'p-100', video: false, code: 'FR', addedOn: '2024-01-01', takenOn: null, thumbUrl: null };
const TOTALS = new Map([['FR', 4], ['MT', 3], ['IT', 1], ['JP', 12]]);
// Bucket list ticks (10 Dec 2026): dated, a month, a year, undated and hidden, across three years
const BUCKET_TICKS = [
  { bucketItemId: 'b-1', title: 'Swim with dolphins', countryCode: 'MX', happenedOn: '2019-07-14', datePrecision: 'DAY', hidden: false, createdAt: '2026-01-02T10:00:00.000Z' },
  { bucketItemId: 'b-2', title: 'See the Northern Lights', countryCode: 'IS', happenedOn: '2024-02-01', datePrecision: 'MONTH', hidden: true, createdAt: '2026-01-03T10:00:00.000Z' },
  { bucketItemId: 'b-3', title: 'Ride a camel', countryCode: null, happenedOn: '2019-01-01', datePrecision: 'YEAR', hidden: false, createdAt: '2026-01-04T10:00:00.000Z' },
  { bucketItemId: 'b-4', title: 'Learn to dive', countryCode: 'EG', happenedOn: null, datePrecision: null, hidden: false, createdAt: '2026-01-05T10:00:00.000Z' },
];

describe('a badge’s story in the mock', () => {
  it('names the server’s badges and kinds', () => {
    for (const badge of BADGES) {
      expect(storyBadge(badge.key), badge.key).toEqual(server.storyBadge(badge.key));
      expect(STORY_KINDS[badge.measure], badge.key).toBe(server.STORY_KINDS[badge.measure]);
      expect(storyBadge(badge.key, { traveller: true }), badge.key).toEqual(server.storyBadge(badge.key, { traveller: true }));
    }
    expect(storyBadge('collect-FR-gold')).toEqual(server.storyBadge('collect-FR-gold'));
    expect(storyBadge('bucket-year-2019')).toEqual(server.storyBadge('bucket-year-2019'));
    expect(STORY_KINDS.bucketYear).toBe(server.STORY_KINDS.bucketYear);
    expect(storyBadge('countries-7')).toBeNull();
  });

  it('tells every badge’s story as the server does, from the same facts', () => {
    const keys = [
      ...BADGES.map((b) => b.key),
      ...['collect-FR-bronze', 'collect-FR-silver', 'collect-FR-gold', 'collect-MT-silver', 'collect-IT-bronze', 'collect-IT-gold'],
      ...['bucket-year-2019', 'bucket-year-2024', 'bucket-year-2026', 'bucket-year-2001'],
    ];
    for (const splitUk of [false, true]) {
      for (const photos of [12, 120]) {
        const capitals = server.capitalItems(CAPITAL_TICKS, splitUk);
        expect(capitals.length).toBeGreaterThan(20);
        expect(capitalItems(CAPITAL_TICKS, splitUk)).toEqual(capitals);
        for (const includeHidden of [true, false]) {
          const bucket = server.bucketItems(BUCKET_TICKS, { includeHidden });
          expect(bucketItems(BUCKET_TICKS, { includeHidden })).toEqual(bucket);
          const facts = { places: PLACES, stamps: STAMPS, oneShots: ONE_SHOTS, capitals, bucket, bucketListSize: 6, themes: THEMES, photos, photo: PHOTO, splitUk, continentByCode, landmarkTotals: TOTALS };
          for (const key of keys) expect(badgeStory(key, facts), `${key} split=${splitUk}`).toEqual(server.badgeStory(key, facts));
        }
      }
    }
  });

  it('orders the map’s places and a traveller’s as the server does', () => {
    const visits = [
      { countryCode: 'JP', status: 'VISITED', firstVisitedOn: null, createdAt: '2026-11-01T10:00:00.000Z' },
      { countryCode: 'FR', status: 'LIVED', firstVisitedOn: '2019-06-01', createdAt: '2026-01-01T00:00:00.000Z' },
      { countryCode: 'PE', status: 'WANT_TO_GO', firstVisitedOn: null, createdAt: '2026-01-01T00:00:00.000Z' },
      { countryCode: 'KE', status: 'VISITED', firstVisitedOn: '2024-03-01', createdAt: '2026-01-01T00:00:00.000Z' },
    ];
    const firstPhotoAt = new Map([['KE', '2023-12-30T12:00:00.000Z']]);
    expect(mapPlaces({ visits, firstPhotoAt })).toEqual(server.mapPlaces({ visits, firstPhotoAt }));
    const trips = [
      { id: 't-2', title: 'Kenya', travellerIds: ['a'], countryCodes: ['KE', 'FR'], startDate: '2023-01-01', endDate: '2023-01-20' },
      { id: 't-1', title: 'Paris', travellerIds: ['a', 'b'], countryCodes: ['FR', 'XS'], startDate: '2019-05-01', endDate: null },
      { id: 't-3', title: 'None', travellerIds: ['a'], countryCodes: ['NO'], startDate: null, endDate: null },
    ];
    for (const who of ['a', 'b']) expect(travellerPlaces(trips, who)).toEqual(server.travellerPlaces(trips, who));
  });

  it('reads the store: the demo couple’s tenth country, and the stamp that earned the first', () => {
    const { story } = mapBadgeStory(HOME_MAP, 'countries-10', { includeHidden: true });
    expect(story).toMatchObject({ kind: 'places', need: 10, earnedWith: 9 });
    expect(story.items.slice(0, 3).map((i) => i.code)).toEqual(['GB', 'IE', 'US']);
    const stamp = mapBadgeStory(HOME_MAP, 'landmarks-1', { includeHidden: true }).story;
    expect(stamp.items[0]).toMatchObject({ code: expect.any(String), name: expect.any(String) });
    expect('thumbUrl' in stamp.items[0]).toBe(true);
  });

  // 8 Dec 2026 (the server's mapBadgeStories): every earned badge's story in one reply
  it('gives every badge awarded on the map its story at once, and each traveller’s earned ones', () => {
    mapBadges(HOME_MAP, { award: true });
    const awarded = db()
      .badgeAwards.filter((a) => a.mapId === HOME_MAP)
      .map((a) => a.badgeKey);
    expect(awarded.length).toBeGreaterThan(3);
    const { stories, travellers } = mapBadgeStories(HOME_MAP, { includeHidden: true });
    expect(Object.keys(stories).sort()).toEqual([...awarded].sort());
    for (const key of awarded) expect(stories[key], key).toEqual(mapBadgeStory(HOME_MAP, key, { includeHidden: true }).story);
    // The test user's traveller, from the demo trips they were on
    const theirs = travellers['trav-test'];
    expect(Object.keys(theirs)).toContain('countries-1');
    expect(theirs['countries-1']).toEqual(mapBadgeStory(HOME_MAP, 'countries-1', { includeHidden: true, travellerId: 'trav-test' }).story);
    // Only earned ones
    expect(Object.values(theirs).every((story) => story.earnedWith !== null)).toBe(true);
  });

  it('knows no badge it doesn’t have, nor a traveller off the map', () => {
    expect(mapBadgeStory(HOME_MAP, 'nope', { includeHidden: true })).toEqual({ badgeNotFound: true });
    expect(mapBadgeStory(HOME_MAP, 'landmarks-1', { includeHidden: true, travellerId: 'trav-test' })).toEqual({ badgeNotFound: true });
    expect(mapBadgeStory(HOME_MAP, 'countries-1', { includeHidden: true, travellerId: 'nobody' })).toEqual({ travellerNotFound: true });
    expect(db().travellers.some((t) => t.id === 'trav-test')).toBe(true);
    expect(mapBadgeStory(HOME_MAP, 'countries-1', { includeHidden: true, travellerId: 'trav-test' }).story.items[0]).toMatchObject({
      trip: { id: expect.any(String), title: expect.any(String) },
    });
  });
});
