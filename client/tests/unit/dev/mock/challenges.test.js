import { beforeEach, describe, expect, it } from 'vitest';
import { canCountMap, challengeBoard, workOutBoard } from '@/dev/mock/challenges';
import { challengeItems, rowsFromStore, unprovedRefs } from '@/dev/mock/challengeCounts';
import { challengeWindow } from '@/utils/challenges/challengeRules';
// The server's rules: mock mode copies them (docs/history/HISTORY.md job 23)
import * as serverCounts from '../../../../../server/src/utils/challengeCounts.js';
import { HOME_MAP, JO_MAP, SAM_MAP, db, freshStore } from './mockApi';

beforeEach(() => freshStore());

const day = (text) => new Date(`${text}T00:00:00.000Z`);
const YEAR = challengeWindow({ startsOn: '2027-01-01', endsOn: '2027-12-31' });
const seeded = (id) => db().challenges.find((c) => c.id === id);
const keys = (items) => items.map((i) => i.key).sort();

// One map's rows, every measure's, as the server's loader would read its tables
const ROWS = {
  map: { splitUk: false, homeCountryCode: 'GB', ownerId: null },
  visits: [
    { countryCode: 'FR', status: 'VISITED', source: 'PHOTO', firstVisitedOn: null, createdAt: day('2027-06-01') },
    { countryCode: 'JP', status: 'VISITED', source: 'MANUAL', firstVisitedOn: null, createdAt: day('2027-03-01') },
    { countryCode: 'IT', status: 'LIVED', source: 'MANUAL', firstVisitedOn: day('2010-05-01'), createdAt: day('2027-03-01') },
  ],
  firstPhotoByCountry: new Map([['FR', day('2015-04-01')]]),
  firstPhotoInWindow: new Map([['FR', day('2027-02-02')]]),
  stops: [{ countryCode: 'IT', arriveOn: day('2027-07-20') }],
  stamps: [{ landmarkId: 'lm-a', shotAt: day('2027-04-01') }],
  landmarkTicks: [{ landmarkId: 'lm-b', createdAt: day('2027-09-09') }],
  capitalTicks: [{ capitalKey: 'Q90', createdAt: day('2027-05-05') }],
  photoSquares: [{ lat: 48.9, lng: 2.3 }],
  oneShots: [
    { itemKey: 'lion', seenOn: day('2027-03-03'), createdAt: day('2027-09-01'), photos: 1 },
    { itemKey: 'skydive', seenOn: null, createdAt: day('2027-06-06'), photos: 0 },
  ],
  bucketTicks: [{ bucketItemId: 'b1', title: 'Northern Lights', happenedOn: day('2027-02-14'), createdAt: day('2028-01-01'), photos: 0 }],
  flights: [{ id: 'f1', flownOn: day('2027-04-04'), source: 'BOARDING_PASS' }],
  travellers: [],
  trips: [{ id: 't1', title: 'Paris', startDate: day('2027-04-01'), endDate: day('2027-04-03'), photos: 1, stops: [{ position: 0, countryCode: 'FR', arriveOn: day('2027-04-01') }] }],
};
const POSITIONS = new Map([
  ['GB', { latitude: 51.5, longitude: -0.1 }],
  ['FR', { latitude: 48.9, longitude: 2.3 }],
  ['IT', { latitude: 41.9, longitude: 12.5 }],
  ['JP', { latitude: 35.7, longitude: 139.7 }],
]);

describe('the counting rules', () => {
  const measures = ['COUNTRIES', 'NEW_COUNTRIES', 'LANDMARKS', 'WORLD_HERITAGE', 'CAPITALS', 'ONE_SHOTS', 'BUCKET_LIST', 'FLIGHTS', 'DISTANCE', 'DAYS_AWAY'];

  it('are the server’s, for every measure, with dates and all time', () => {
    for (const measure of measures) {
      for (const window of [YEAR, null]) {
        if (measure === 'NEW_COUNTRIES' && !window) continue;
        const context = { window, positions: POSITIONS, unesco: new Set(['lm-b']) };
        const mine = challengeItems({ measure }, ROWS, context);
        const theirs = serverCounts.challengeItems({ measure }, ROWS, context);
        expect(mine, `${measure} ${window ? 'dated' : 'all time'}`).toEqual(theirs);
      }
    }
  });

  it('count only what a photo backs when the challenge says so, as the server does', () => {
    const challenge = { measure: 'COUNTRIES', photosOnly: true };
    expect(challengeItems(challenge, ROWS, { window: null })).toEqual(serverCounts.challengeItems(challenge, ROWS, { window: null }));
    expect(keys(challengeItems(challenge, ROWS, { window: null }))).toEqual(['FR']);
  });

  it('count what people add on their counting map, as the server does', () => {
    const photo = (mapId, shotAt, hidden = false) => ({ mapId, shotAt, hidden, kind: 'PHOTO' });
    const proofs = [
      { id: 'p1', itemId: 'rally', amount: null, createdAt: day('2027-06-01'), photo: photo('m', day('2027-05-05')) },
      { id: 'p2', itemId: null, amount: 3, createdAt: day('2027-06-01'), photo: photo('m', day('2027-05-05')) },
      { id: 'p3', itemId: null, amount: 2, createdAt: day('2027-06-01'), photo: photo('other', day('2027-05-05')) },
    ];
    const things = [{ id: 'rally', title: 'The Mongol Rally', oneShotKey: null }, { id: 'jump', title: 'A skydive', oneShotKey: 'lion' }];
    for (const measure of ['OWN_RESULTS', 'CHECKLIST']) {
      const context = { window: YEAR, proofs, things, mapId: 'm' };
      expect(challengeItems({ measure }, ROWS, context)).toEqual(serverCounts.challengeItems({ measure }, ROWS, context));
    }
  });

  it('ask for a photo of each thing once, as the server does', () => {
    const items = challengeItems({ measure: 'COUNTRIES' }, ROWS, { window: null });
    expect(unprovedRefs(items)).toEqual(serverCounts.unprovedRefs(items));
  });
});

describe('the mock store’s rows', () => {
  it('read a map as the server’s loader reads its tables', () => {
    const rows = rowsFromStore(db(), HOME_MAP, null);
    expect(rows.map).toMatchObject({ splitUk: expect.any(Boolean) });
    expect(rows.visits.length).toBeGreaterThan(0);
    expect(rows.firstPhotoByCountry.size).toBeGreaterThan(0);
    expect(rowsFromStore(db(), 'no-such-map', null)).toBeNull();
  });
});

describe('boards', () => {
  it('rank the seed’s “Two years on the road”: the test user first, Jo next, Sam last', () => {
    const { rows } = workOutBoard(db(), seeded('challenge-two-years'), new Date('2026-12-20T12:00:00Z'));
    expect(rows.map((r) => [r.userId, r.rank])).toEqual([
      ['mock-user', 1],
      ['mock-jo', 2],
      ['mock-sam', 3],
    ]);
    const [me, jo, sam] = rows;
    expect(me.count).toBeGreaterThan(jo.count);
    expect(jo.count).toBe(1);
    expect(sam.count).toBe(0);
  });

  it('count the seed’s list: the test user ticked the gondola with a photo', () => {
    const { rows, things } = workOutBoard(db(), seeded('challenge-rally-crew'));
    expect(things.map((t) => t.title)).toEqual(['A gondola ride in Venice', 'The Mongol Rally', 'A skydive']);
    expect(rows.find((r) => r.userId === 'mock-user')).toMatchObject({ count: 1, provedCount: 1 });
  });

  it('settle a challenge once its final count is over: medals, a result each', () => {
    const challenge = seeded('challenge-two-years');
    const after = challengeBoard(db(), challenge, { now: new Date('2027-01-09T00:00:00Z') });
    expect(after.settled).toBe(true);
    expect(after.results.map((r) => [r.userId, r.medal])).toEqual([
      ['mock-user', 'GOLD'],
      ['mock-jo', 'SILVER'],
      ['mock-sam', null],
    ]);
    // Settled once: the next look reads the results
    expect(challengeBoard(db(), challenge, { now: new Date('2027-02-01T00:00:00Z') }).results).toHaveLength(3);
  });

  it('keep an all-time challenge running until its starter finishes it', () => {
    const challenge = seeded('challenge-landmarks-ever');
    expect(challengeBoard(db(), challenge, { now: new Date('2040-01-01') }).settled).toBe(false);
    expect(challengeBoard(db(), challenge, { finish: true }).settled).toBe(true);
  });
});

describe('canCountMap', () => {
  it('counts a map someone owns or edits, never one they only view', () => {
    expect(canCountMap(db(), 'mock-user', HOME_MAP)).toBe(true);
    expect(canCountMap(db(), 'mock-alex', HOME_MAP)).toBe(true);
    expect(canCountMap(db(), 'mock-sam', HOME_MAP)).toBe(false);
    expect(canCountMap(db(), 'mock-user', SAM_MAP)).toBe(false);
    expect(canCountMap(db(), 'mock-jo', JO_MAP)).toBe(true);
  });
});
