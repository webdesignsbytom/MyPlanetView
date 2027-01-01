// What a friends challenge counts on a map (utils/challengeCounts.js; docs/history/HISTORY.md job 23):
// each measure's items, their days, and what a photo backs.
import { describe, expect, it } from 'vitest';
import { challengeItems, unprovedRefs } from '../src/utils/challengeCounts.js';
import { challengeWindow } from '../src/utils/challenges.js';

const day = (text) => new Date(`${text}T00:00:00.000Z`);
const YEAR = challengeWindow({ startsOn: day('2027-01-01'), endsOn: day('2027-12-31') });
const keys = (items) => items.map((i) => i.key).sort();

describe('countries', () => {
  const rows = {
    map: { splitUk: false },
    visits: [
      // Photos placed them
      { countryCode: 'FR', status: 'VISITED', source: 'PHOTO', firstVisitedOn: null, createdAt: day('2027-06-01') },
      { countryCode: 'PT', status: 'VISITED', source: 'PHOTO', firstVisitedOn: null, createdAt: day('2027-06-01') },
      // Marked by hand in the dates, no "First went" day
      { countryCode: 'JP', status: 'VISITED', source: 'MANUAL', firstVisitedOn: null, createdAt: day('2027-03-01') },
      // Marked by hand in the dates, but first went long before
      { countryCode: 'IT', status: 'LIVED', source: 'MANUAL', firstVisitedOn: day('2010-05-01'), createdAt: day('2027-03-01') },
      // A trip stop in the dates
      { countryCode: 'ES', status: 'VISITED', source: 'TRIP', firstVisitedOn: null, createdAt: day('2027-08-01') },
      // Wanted, never counted; a pole, never a country
      { countryCode: 'PE', status: 'WANT_TO_GO', source: 'MANUAL', firstVisitedOn: null, createdAt: day('2027-03-01') },
      { countryCode: 'XN', status: 'VISITED', source: 'MANUAL', firstVisitedOn: null, createdAt: day('2027-03-01') },
    ],
    firstPhotoByCountry: new Map([
      ['FR', day('2015-04-01')],
      ['PT', day('2027-05-10')],
    ]),
    firstPhotoInWindow: new Map([
      ['FR', day('2027-02-02')],
      ['PT', day('2027-05-10')],
    ]),
    stops: [{ countryCode: 'ES', arriveOn: day('2027-07-20'), tripStartDate: day('2027-07-18'), tripEndDate: day('2027-07-30') }],
  };

  it('counts those been to in the dates: a photo, a trip, the day marked by hand when it has nothing better', () => {
    const items = challengeItems({ measure: 'COUNTRIES' }, rows, { window: YEAR });
    expect(keys(items)).toEqual(['ES', 'FR', 'JP', 'PT']);
    expect(items.find((i) => i.key === 'FR')).toMatchObject({ at: day('2027-02-02'), proved: true });
    expect(items.find((i) => i.key === 'JP')).toMatchObject({ at: day('2027-03-01'), proved: false, ref: { kind: 'country', code: 'JP' } });
    expect(items.find((i) => i.key === 'ES')).toMatchObject({ at: day('2027-07-20'), proved: false });
  });

  it('counts new ones only when first been to in the dates', () => {
    expect(keys(challengeItems({ measure: 'NEW_COUNTRIES' }, rows, { window: YEAR }))).toEqual(['ES', 'JP', 'PT']);
  });

  // 2 Jan 2027, the browser test run's finding 22: Slovenia, ticked in 2027, was on a trip in 2024
  it('never counts the day a country was ticked when a trip or a photo dates it', () => {
    const slovenia = {
      ...rows,
      visits: [...rows.visits, { countryCode: 'SI', status: 'VISITED', source: 'MANUAL', firstVisitedOn: null, createdAt: day('2027-02-01') }],
      stops: [...rows.stops, { countryCode: 'SI', arriveOn: null, tripStartDate: day('2024-09-10'), tripEndDate: day('2024-09-20') }],
    };
    expect(keys(challengeItems({ measure: 'COUNTRIES' }, slovenia, { window: YEAR }))).not.toContain('SI');
    expect(keys(challengeItems({ measure: 'NEW_COUNTRIES' }, slovenia, { window: YEAR }))).not.toContain('SI');
    expect(challengeItems({ measure: 'COUNTRIES' }, slovenia, { window: null }).find((i) => i.key === 'SI')).toMatchObject({ at: day('2024-09-10') });
  });

  it('counts every country all time, as the statistics do', () => {
    expect(keys(challengeItems({ measure: 'COUNTRIES' }, rows, { window: null }))).toEqual(['ES', 'FR', 'IT', 'JP', 'PT']);
  });

  it('counts only what a photo backs when the challenge says so', () => {
    expect(keys(challengeItems({ measure: 'COUNTRIES', photosOnly: true }, rows, { window: null }))).toEqual(['FR', 'PT']);
  });

  it('counts the UK’s nations one each on a split map', () => {
    const split = { ...rows, map: { splitUk: true }, visits: [{ countryCode: 'XE', status: 'VISITED', source: 'MANUAL', firstVisitedOn: null, createdAt: day('2027-03-01') }, { countryCode: 'XC', status: 'VISITED', source: 'MANUAL', firstVisitedOn: null, createdAt: day('2027-03-02') }] };
    expect(keys(challengeItems({ measure: 'COUNTRIES' }, split, { window: null }))).toEqual(['XC', 'XE']);
  });
});

describe('landmarks and World Heritage Sites', () => {
  const rows = {
    stamps: [
      { landmarkId: 'eiffel', shotAt: day('2027-04-01') },
      { landmarkId: 'eiffel', shotAt: day('2016-04-01') },
      { landmarkId: 'petra', shotAt: day('2018-01-01') },
    ],
    landmarkTicks: [
      { landmarkId: 'taj', createdAt: day('2027-09-09') },
      { landmarkId: 'petra', createdAt: day('2027-02-02') },
    ],
  };

  it('counts a photo’s stamp by its photo’s day, a tick by the day ticked', () => {
    const items = challengeItems({ measure: 'LANDMARKS' }, rows, { window: YEAR });
    expect(keys(items)).toEqual(['eiffel', 'petra', 'taj']);
    expect(items.find((i) => i.key === 'eiffel')).toMatchObject({ at: day('2027-04-01'), proved: true });
    // Petra's photo is from before the dates: its tick in them counts, with no photo in them
    expect(items.find((i) => i.key === 'petra')).toMatchObject({ at: day('2027-02-02'), proved: false });
  });

  it('keeps to the World Heritage Sites', () => {
    expect(keys(challengeItems({ measure: 'WORLD_HERITAGE' }, rows, { window: null, unesco: new Set(['petra', 'taj']) }))).toEqual(['petra', 'taj']);
  });
});

describe('capitals, One Shots, the bucket list and flights', () => {
  it('backs a capital with a photo within 20 km of it', () => {
    const rows = {
      map: { splitUk: false },
      capitalTicks: [
        { capitalKey: 'Q90', createdAt: day('2027-05-05') },
        { capitalKey: 'Q1490', createdAt: day('2027-05-05') },
      ],
      // A photo by the Eiffel Tower
      photoSquares: [{ lat: 48.9, lng: 2.3 }],
    };
    const items = challengeItems({ measure: 'CAPITALS' }, rows, { window: YEAR });
    expect(items.map((i) => [i.key, i.proved])).toEqual([
      ['Q90', true],
      ['Q1490', false],
    ]);
    expect(items[1].ref).toMatchObject({ kind: 'capital', code: 'JP' });
  });

  // 26 Dec 2026, the user's rule: a place counts once however many of its capitals are ticked
  it('counts a country with several capitals once, on its first, proved by a photo near any', () => {
    const rows = {
      map: { splitUk: false },
      capitalTicks: [
        // Pretoria, then Cape Town, then Bloemfontein
        { capitalKey: 'Q3926', createdAt: day('2027-05-06') },
        { capitalKey: 'Q5465', createdAt: day('2027-05-05') },
        { capitalKey: 'Q37701', createdAt: day('2027-05-07') },
      ],
      // A photo in Cape Town
      photoSquares: [{ lat: -33.9, lng: 18.4 }],
    };
    const items = challengeItems({ measure: 'CAPITALS' }, rows, { window: YEAR });
    expect(items).toHaveLength(1);
    expect(items[0]).toMatchObject({ key: 'Q3926', amount: 1, proved: true, ref: { kind: 'capital', code: 'ZA' } });
    expect(items[0].at).toEqual(day('2027-05-05'));
  });

  it('counts One Shots from one list, on the day seen, else the day ticked', () => {
    const rows = {
      oneShots: [
        { itemKey: 'lion', seenOn: day('2027-03-03'), createdAt: day('2027-09-01'), photos: 1 },
        { itemKey: 'skydive', seenOn: null, createdAt: day('2027-06-06'), photos: 0 },
        { itemKey: 'puffin', seenOn: day('2013-06-01'), createdAt: day('2027-06-06'), photos: 1 },
      ],
    };
    expect(keys(challengeItems({ measure: 'ONE_SHOTS' }, rows, { window: YEAR }))).toEqual(['lion', 'skydive']);
    expect(keys(challengeItems({ measure: 'ONE_SHOTS', oneShotList: 'WILDLIFE' }, rows, { window: null }))).toEqual(['lion', 'puffin']);
  });

  it('counts bucket list ticks on the day done', () => {
    const rows = { bucketTicks: [{ bucketItemId: 'b1', title: 'See the Northern Lights', happenedOn: day('2027-02-14'), createdAt: day('2028-01-01'), photos: 0 }] };
    const [item] = challengeItems({ measure: 'BUCKET_LIST' }, rows, { window: YEAR });
    expect(item).toMatchObject({ at: day('2027-02-14'), proved: false, ref: { kind: 'bucket', bucketItemId: 'b1', name: 'See the Northern Lights' } });
  });

  it('backs a flight with its boarding pass', () => {
    const rows = { flights: [{ id: 'f1', flownOn: day('2027-04-04'), source: 'BOARDING_PASS' }, { id: 'f2', flownOn: day('2026-04-04'), source: 'MANUAL' }] };
    expect(challengeItems({ measure: 'FLIGHTS' }, rows, { window: YEAR }).map((i) => [i.key, i.proved])).toEqual([['f1', true]]);
  });
});

describe('distance and days away', () => {
  const positions = new Map([
    ['GB', { latitude: 51.5, longitude: -0.1 }],
    ['FR', { latitude: 48.9, longitude: 2.3 }],
    ['JP', { latitude: 35.7, longitude: 139.7 }],
  ]);
  const rows = {
    map: { homeCountryCode: 'GB', ownerId: null },
    travellers: [],
    visits: [
      { countryCode: 'FR', status: 'VISITED' },
      { countryCode: 'JP', status: 'VISITED' },
    ],
    trips: [
      { id: 't1', title: 'Paris', startDate: day('2027-04-01'), endDate: day('2027-04-03'), photos: 1, stops: [{ position: 0, countryCode: 'FR', arriveOn: day('2027-04-01') }] },
      { id: 't2', title: 'Old', startDate: day('2020-04-01'), endDate: day('2020-04-02'), photos: 0, stops: [{ position: 0, countryCode: 'FR' }] },
    ],
  };

  it('counts each completed trip’s km in the dates, from home and back', () => {
    const items = challengeItems({ measure: 'DISTANCE' }, rows, { window: YEAR, positions });
    expect(items).toHaveLength(1);
    expect(items[0]).toMatchObject({ key: 't1', proved: true, ref: { kind: 'trip', tripId: 't1' } });
    expect(Math.round(items[0].amount)).toBeGreaterThan(600);
    expect(Math.round(items[0].amount)).toBeLessThan(800);
  });

  it('adds the places no trip reached all time, as the statistics do', () => {
    const items = challengeItems({ measure: 'DISTANCE' }, rows, { window: null, positions });
    expect(items.map((i) => i.key)).toEqual(['t1', 't2', 'untripped:JP']);
    // Japan and back
    expect(items[2].amount).toBeGreaterThan(18_000);
  });

  // 1 Jan 2027, the browser test run's finding 36: a trip between two towns in one country
  // (Lisbon, then Porto) counts its leg, as the statistics do
  it('counts the leg between two towns a trip names in one country', () => {
    const byTrain = {
      id: 't3',
      title: 'Portugal by train',
      startDate: day('2027-05-01'),
      endDate: day('2027-05-06'),
      photos: 0,
      stops: [
        { position: 0, countryCode: 'PT', placeName: 'Lisbon', landmark: null },
        { position: 1, countryCode: 'PT', placeName: 'Porto', landmark: null },
      ],
    };
    const noHome = { ...rows, map: { homeCountryCode: null, ownerId: null }, trips: [byTrain] };
    const [item] = challengeItems({ measure: 'DISTANCE' }, noHome, { window: YEAR, positions });
    expect(item).toMatchObject({ key: 't3', ref: { kind: 'trip', tripId: 't3' } });
    // Lisbon to Porto is about 275 km
    expect(item.amount).toBeGreaterThan(250);
    expect(item.amount).toBeLessThan(300);
  });

  // 2 Jan 2027, the user: "all stats should match and be correct": the statistics' one rule
  it('counts the flights, a trip’s flown leg once, and a place first visited in the dates', () => {
    const flying = {
      ...rows,
      visits: [
        { countryCode: 'FR', status: 'VISITED' },
        { countryCode: 'JP', status: 'VISITED', firstVisitedOn: day('2027-08-01') },
      ],
      trips: [rows.trips[0]],
      flights: [
        { id: 'f1', tripId: 't1', flownOn: day('2027-04-01'), fromAirport: 'LHR', toAirport: 'CDG', distanceKm: 348, source: 'BOARDING_PASS' },
        { id: 'f2', tripId: null, flownOn: day('2026-12-30'), fromAirport: 'LHR', toAirport: 'JFK', distanceKm: 5540, source: 'MANUAL' },
      ],
    };
    const items = challengeItems({ measure: 'DISTANCE' }, flying, { window: YEAR, positions });
    // The flight out, backed by its boarding pass; the trip's leg home by train; Japan home and
    // back, first visited in the dates; the flight flown before them left out
    expect(items.map((i) => i.key)).toEqual(['t1', 'f1', 'untripped:JP']);
    expect(items.find((i) => i.key === 'f1')).toMatchObject({ amount: 348, proved: true, ref: null });
    const homeLeg = items.find((i) => i.key === 't1');
    expect(homeLeg.amount).toBeGreaterThan(300);
    expect(homeLeg.amount).toBeLessThan(400);
    expect(homeLeg.at).toEqual(day('2027-04-03'));
    expect(items.find((i) => i.key === 'untripped:JP').amount).toBeGreaterThan(18_000);
    // All time, the earlier flight too
    expect(challengeItems({ measure: 'DISTANCE' }, flying, { window: null, positions }).map((i) => i.key)).toEqual(['t1', 'f2', 'f1', 'untripped:JP']);
  });

  it('counts each day away once, in the dates', () => {
    const items = challengeItems({ measure: 'DAYS_AWAY' }, rows, { window: YEAR });
    expect(items).toHaveLength(3);
    expect(items.every((i) => i.proved)).toBe(true);
  });
});

describe('what people add', () => {
  const MAP = 'map-1';
  const proof = (id, extra) => ({ id, createdAt: day('2027-06-01'), photo: { mapId: MAP, hidden: false, kind: 'PHOTO', shotAt: day('2027-05-05') }, ...extra });

  it('adds up results on photos on the map that counts, shown, in the dates', () => {
    const proofs = [
      proof('p1', { amount: 3 }),
      proof('p2', { amount: 2, photo: { mapId: MAP, hidden: true, kind: 'PHOTO', shotAt: day('2027-05-05') } }),
      proof('p3', { amount: 4, photo: { mapId: 'other', hidden: false, kind: 'PHOTO', shotAt: day('2027-05-05') } }),
      proof('p4', { amount: 5, photo: { mapId: MAP, hidden: false, kind: 'PHOTO', shotAt: day('2026-05-05') } }),
    ];
    const items = challengeItems({ measure: 'OWN_RESULTS' }, {}, { window: YEAR, proofs, mapId: MAP });
    expect(items.map((i) => [i.key, i.amount])).toEqual([['p1', 3]]);
  });

  it('ticks a list’s things by a photo, or a One Shot ticked on the map with a photo', () => {
    const things = [
      { id: 'rally', title: 'The Mongol Rally', oneShotKey: null },
      { id: 'jump', title: 'A skydive', oneShotKey: 'skydive' },
      { id: 'lights', title: 'The Northern Lights', oneShotKey: 'northern-lights' },
    ];
    const rows = { oneShots: [{ itemKey: 'skydive', seenOn: day('2027-07-07'), photos: 1 }, { itemKey: 'northern-lights', seenOn: day('2027-07-07'), photos: 0 }] };
    const items = challengeItems({ measure: 'CHECKLIST' }, rows, { window: YEAR, proofs: [proof('p1', { itemId: 'rally' })], things, mapId: MAP });
    expect(keys(items)).toEqual(['jump', 'rally']);
  });
});

describe('asking for a photo', () => {
  it('lists each thing without one once, flights never', () => {
    const items = [
      { proved: false, ref: { kind: 'trip', tripId: 't1' } },
      { proved: false, ref: { kind: 'trip', tripId: 't1' } },
      { proved: true, ref: { kind: 'trip', tripId: 't2' } },
      { proved: false, ref: null },
      { proved: false, ref: { kind: 'country', code: 'JP' } },
    ];
    expect(unprovedRefs(items)).toEqual({ total: 2, refs: [{ kind: 'trip', tripId: 't1' }, { kind: 'country', code: 'JP' }] });
    expect(unprovedRefs(items, 1).refs).toHaveLength(1);
  });
});
