// "Your year in travel": the counting (src/utils/recaps.js), pure.
import { describe, expect, it } from 'vitest';
import {
  RECAP_MOMENTS_LISTED,
  buildRecap,
  flightsOf,
  momentListOf,
  parseRecapRange,
  parseRecapYear,
  recapHasAnything,
  stampsOf,
  tripsInRange,
  tripsInYear,
  yearRange,
} from '../src/utils/recaps.js';

const NOW = new Date('2026-11-21T12:00:00Z');
const continents = new Map([
  ['FR', 'EUROPE'],
  ['JP', 'ASIA'],
  ['GB', 'EUROPE'],
  ['XE', 'EUROPE'],
  ['XC', 'EUROPE'],
  ['AQ', 'ANTARCTICA'],
  ['ID', 'ASIA'],
  ['PE', 'SOUTH_AMERICA'],
]);

describe('parseRecapYear', () => {
  it('takes a year from 1900 to next year', () => {
    expect(parseRecapYear('2026', NOW)).toBe(2026);
    expect(parseRecapYear(2027, NOW)).toBe(2027);
    expect(parseRecapYear('1900', NOW)).toBe(1900);
  });
  it('refuses anything else', () => {
    for (const value of ['2028', '1899', '26', '2026.5', 'abcd', '', undefined, null, '02026']) {
      expect(parseRecapYear(value, NOW)).toBeNull();
    }
  });
  it('makes a UTC range', () => {
    expect(yearRange(2026)).toEqual({ from: new Date('2026-01-01T00:00:00Z'), to: new Date('2027-01-01T00:00:00Z') });
  });
});

// 8 Dec 2026, the user's wish: the year since a birthday
describe('parseRecapRange', () => {
  it('takes two days, the first before the second, up to a year with a 29 February apart', () => {
    expect(parseRecapRange({ from: '2025-12-08', to: '2026-12-08' }, NOW)).toEqual({
      from: new Date('2025-12-08T00:00:00Z'),
      to: new Date('2026-12-08T00:00:00Z'),
    });
    expect(parseRecapRange({ from: '2023-03-01', to: '2024-03-01' }, NOW)).not.toBeNull();
    expect(parseRecapRange({ from: '2026-12-07', to: '2026-12-08' }, NOW)).not.toBeNull();
    expect(parseRecapRange({ from: '1900-01-01', to: '1900-06-01' }, NOW)).not.toBeNull();
  });

  it('refuses anything else', () => {
    for (const query of [
      {},
      { from: '2026-01-01' },
      { from: '2026-12-08', to: '2026-12-08' },
      { from: '2026-12-08', to: '2025-12-08' },
      { from: '2024-01-01', to: '2025-01-03' },
      { from: '2026-02-30', to: '2026-12-01' },
      { from: '1899-12-31', to: '1900-06-01' },
      { from: '2027-06-01', to: '2028-01-02' },
      { from: '8 Dec 2025', to: '2026-12-08' },
      { from: ['2025-12-08'], to: '2026-12-08' },
    ]) {
      expect(parseRecapRange(query, NOW)).toBeNull();
    }
  });
});

describe('tripsInYear', () => {
  const stops = (...codes) => codes.map(([countryCode, arriveOn = null]) => ({ countryCode, arriveOn: arriveOn ? new Date(arriveOn) : null }));
  const trip = (id, status, startDate, endDate, list) => ({
    id,
    title: id,
    status,
    startDate: startDate ? new Date(startDate) : null,
    endDate: endDate ? new Date(endDate) : null,
    stops: list,
  });

  it('takes trips done or under way that touch the year, and their stops in it', () => {
    const trips = [
      trip('japan', 'COMPLETED', '2026-04-01', '2026-04-14', stops(['JP', '2026-04-02'])),
      trip('new-year', 'COMPLETED', '2025-12-28', '2026-01-03', stops(['FR', '2025-12-28'], ['GB', '2026-01-02'])),
      trip('planned', 'PLANNED', '2026-08-01', '2026-08-10', stops(['PE'])),
      trip('old', 'COMPLETED', '2019-05-01', '2019-05-09', stops(['ID'])),
      trip('undated', 'COMPLETED', null, null, stops(['PE', '2026-03-01'])),
      trip('undated-old', 'COMPLETED', null, null, stops(['ID', '2018-03-01'])),
    ];
    const got = tripsInYear(trips, 2026);
    expect(got.map((t) => t.id)).toEqual(['japan', 'new-year', 'undated']);
    expect(got.find((t) => t.id === 'new-year').codes).toEqual(['GB']);
    expect(got.find((t) => t.id === 'japan').codes).toEqual(['JP']);
  });

  it('counts a stop with no date with its trip', () => {
    expect(tripsInYear([trip('t', 'ACTIVE', '2026-06-01', null, stops(['FR']))], 2026)[0].codes).toEqual(['FR']);
  });

  it('takes any range, as the year since a birthday', () => {
    const trips = [
      trip('before', 'COMPLETED', '2025-11-01', '2025-11-20', stops(['ID', '2025-11-02'])),
      trip('across', 'COMPLETED', '2025-12-01', '2025-12-14', stops(['FR', '2025-12-02'], ['JP', '2025-12-10'])),
      trip('in', 'COMPLETED', '2026-04-01', '2026-04-14', stops(['JP', '2026-04-02'])),
      trip('birthday', 'COMPLETED', '2026-12-08', '2026-12-10', stops(['PE', '2026-12-08'])),
    ];
    const got = tripsInRange(trips, { from: new Date('2025-12-08T00:00:00Z'), to: new Date('2026-12-08T00:00:00Z') });
    expect(got.map((t) => t.id)).toEqual(['across', 'in']);
    expect(got.find((t) => t.id === 'across').codes).toEqual(['JP']);
  });
});

describe('buildRecap', () => {
  const visits = [
    { countryCode: 'JP', status: 'VISITED', firstVisitedOn: new Date('2026-04-02') },
    { countryCode: 'FR', status: 'VISITED', firstVisitedOn: new Date('2015-07-01') },
    { countryCode: 'PE', status: 'WANT_TO_GO', firstVisitedOn: new Date('2026-02-01') },
    { countryCode: 'AQ', status: 'VISITED', firstVisitedOn: new Date('2026-01-10') },
  ];

  it('counts the places, countries, new ones and continents', () => {
    const recap = buildRecap({
      year: 2026,
      photoGroups: [
        { countryCode: 'FR', kind: 'PHOTO', count: 30 },
        { countryCode: 'JP', kind: 'PHOTO', count: 120 },
        { countryCode: 'JP', kind: 'VIDEO', count: 2 },
        { countryCode: null, kind: 'PHOTO', count: 4 },
      ],
      visits,
      trips: [{ id: 't', title: 'Japan', status: 'COMPLETED', startDate: null, endDate: null, codes: ['JP', 'ID'] }],
      moments: [{ countryCode: 'FR' }],
      continentByCode: continents,
    });
    expect(recap.places).toEqual(['AQ', 'FR', 'ID', 'JP']);
    expect(recap.countries).toBe(3);
    expect(recap.specialPlaces).toBe(1);
    // A "want to go" with a date isn't a first visit
    expect(recap.newCountries).toEqual(['JP']);
    expect(recap.continents).toBe(3);
    expect(recap.photos).toBe(154);
    expect(recap.videos).toBe(2);
    expect(recap.topCountries).toEqual([
      { countryCode: 'JP', photos: 120 },
      { countryCode: 'FR', photos: 30 },
    ]);
    expect(recap.photoCountries).toEqual(['JP', 'FR']);
    expect(recap.moments).toBe(1);
    expect(recap.trips).toEqual([{ id: 't', title: 'Japan', status: 'COMPLETED', startDate: null, endDate: null, countryCodes: ['JP', 'ID'] }]);
    expect(recapHasAnything(recap)).toBe(true);
  });

  // 2 Jan 2027, the user: "the year in travel can't count "been here" ticks, because they have no
  // date ... so it can count them": a tick dated in the year is a place been to, reached that day
  it('counts the places of landmarks ticked "been here" on a day in it, reached that day', () => {
    const recap = buildRecap({
      year: 2026,
      photoGroups: [{ countryCode: 'FR', kind: 'PHOTO', count: 3, firstShotAt: new Date('2026-06-10') }],
      ticks: [
        { countryCode: 'IT', beenOn: new Date('2026-05-04') },
        { countryCode: 'FR', beenOn: new Date('2026-06-01') },
        // Another year's, and one with no place, count nothing
        { countryCode: 'ES', beenOn: new Date('2025-12-31') },
        { countryCode: null, beenOn: new Date('2026-03-01') },
      ],
      continentByCode: continents,
    });
    expect(recap.places).toEqual(['FR', 'IT']);
    expect(recap.countries).toBe(2);
    // France's tick is before its photos
    expect(recap.firstReached).toEqual([
      { countryCode: 'FR', on: '2026-06-01' },
      { countryCode: 'IT', on: '2026-05-04' },
    ]);
    expect(recapHasAnything(recap)).toBe(true);
    // A year with only another year's tick has nothing
    expect(recapHasAnything(buildRecap({ year: 2024, ticks: [{ countryCode: 'ES', beenOn: new Date('2025-12-31') }] }))).toBe(false);
  });

  it('counts a UK nation ticked on a split map once, as the UK on a map that isn’t split', () => {
    const ticks = [{ countryCode: 'XE', beenOn: new Date('2026-05-04') }];
    expect(buildRecap({ year: 2026, splitUk: true, ticks }).countries).toBe(1);
    expect(buildRecap({ year: 2026, splitUk: true, ticks: [...ticks, { countryCode: 'XC', beenOn: new Date('2026-05-05') }] }).countries).toBe(2);
  });

  // 22 Dec 2026: the year cover share cards' months and countries
  it('gives each place the day it was first reached in the year, from its photos, trips, moments and first visit', () => {
    const recap = buildRecap({
      year: 2026,
      photoGroups: [
        { countryCode: 'FR', kind: 'PHOTO', count: 3, firstShotAt: new Date('2026-05-10T09:00:00Z') },
        { countryCode: 'FR', kind: 'VIDEO', count: 1, firstShotAt: new Date('2026-05-02T09:00:00Z') },
        { countryCode: 'ES', kind: 'PHOTO', count: 0, firstShotAt: new Date('2026-01-02T09:00:00Z') },
      ],
      visits: [
        { countryCode: 'PT', status: 'VISITED', firstVisitedOn: new Date('2026-08-20') },
        { countryCode: 'FR', status: 'VISITED', firstVisitedOn: new Date('2026-06-01') },
      ],
      trips: [
        // Dated stops; an undated one takes its trip's start
        { id: 'a', title: 'Spring', status: 'COMPLETED', startDate: new Date('2026-03-01'), endDate: new Date('2026-03-09'), codes: ['IT', 'GR', 'IT'], stops: [
          { countryCode: 'IT', arriveOn: new Date('2026-03-04') },
          { countryCode: 'GR', arriveOn: null },
          { countryCode: 'IT', arriveOn: new Date('2026-03-08') },
        ] },
        // Begun the year before: from the year's first day
        { id: 'b', title: 'New Year', status: 'COMPLETED', startDate: new Date('2025-12-28'), endDate: new Date('2026-01-03'), codes: ['IS'] },
      ],
      moments: [{ countryCode: 'MA', happenedOn: new Date('2026-11-11') }, { countryCode: 'PT', happenedOn: new Date('2026-07-30') }],
    });
    expect(recap.firstReached).toEqual([
      { countryCode: 'FR', on: '2026-05-02' },
      { countryCode: 'GR', on: '2026-03-01' },
      { countryCode: 'IS', on: '2026-01-01' },
      { countryCode: 'IT', on: '2026-03-04' },
      { countryCode: 'MA', on: '2026-11-11' },
      { countryCode: 'PT', on: '2026-07-30' },
    ]);
    // Each trip's countries once, in stop order
    expect(recap.trips.map((trip) => trip.countryCodes)).toEqual([['IT', 'GR'], ['IS']]);
  });

  it('leaves out a place with no day, and keeps every day inside a range', () => {
    const range = { from: new Date('2026-04-01T00:00:00Z'), to: new Date('2027-04-01T00:00:00Z') };
    const recap = buildRecap({
      range,
      photoGroups: [{ countryCode: 'JP', kind: 'PHOTO', count: 2 }],
      trips: [{ id: 'c', title: 'Undated', status: 'COMPLETED', startDate: null, endDate: null, codes: ['KE'] }],
      moments: [{ countryCode: 'NO' }],
    });
    expect(recap.places).toEqual(['JP', 'KE', 'NO']);
    // An undated trip in the range counts from the range's first day
    expect(recap.firstReached).toEqual([{ countryCode: 'KE', on: '2026-04-01' }]);
  });

  it('counts the UK as the map does', () => {
    const split = buildRecap({ year: 2026, splitUk: true, photoGroups: [{ countryCode: 'XE', kind: 'PHOTO', count: 1 }, { countryCode: 'XC', kind: 'PHOTO', count: 1 }] });
    expect(split.countries).toBe(2);
    const whole = buildRecap({ year: 2026, photoGroups: [{ countryCode: 'GB', kind: 'PHOTO', count: 1 }] });
    expect(whole.countries).toBe(1);
  });

  it('is empty for a year with nothing', () => {
    const recap = buildRecap({ year: 2001, visits });
    expect(recap.places).toEqual([]);
    expect(recapHasAnything(recap)).toBe(false);
  });

  it('says which days it covers: a calendar year, or any range with no year', () => {
    expect(buildRecap({ year: 2026 })).toMatchObject({ year: 2026, from: '2026-01-01', to: '2027-01-01' });
    // The first visits are the range's own: Japan in April, Antarctica in January
    const range = { from: new Date('2026-03-01T00:00:00Z'), to: new Date('2027-03-01T00:00:00Z') };
    const recap = buildRecap({ range, visits, continentByCode: continents });
    expect(recap).toMatchObject({ year: null, from: '2026-03-01', to: '2027-03-01', newCountries: ['JP'], places: ['JP'] });
  });
});

// 22 Dec 2026, the user's wish: the moments as items, as the trips are
describe('momentListOf', () => {
  const row = (id, title, happenedOn, extra = {}) => ({
    id,
    kind: 'SAW_OR_DID',
    title,
    happenedOn: new Date(`${happenedOn}T00:00:00Z`),
    datePrecision: 'DAY',
    countryCode: 'PT',
    text: 'Never sent',
    latitude: 38.7,
    ...extra,
  });

  it('lists them by date, then title, with only what the list shows', () => {
    const rows = [row('b', 'Tram 28', '2025-06-01'), row('a', 'Pastéis', '2025-03-10', { kind: 'MEAL', datePrecision: 'MONTH', countryCode: 'PT' }), row('c', 'Alfama', '2025-06-01')];
    expect(momentListOf(rows)).toEqual([
      { id: 'a', kind: 'MEAL', title: 'Pastéis', happenedOn: '2025-03-10', datePrecision: 'MONTH', countryCode: 'PT' },
      { id: 'c', kind: 'SAW_OR_DID', title: 'Alfama', happenedOn: '2025-06-01', datePrecision: 'DAY', countryCode: 'PT' },
      { id: 'b', kind: 'SAW_OR_DID', title: 'Tram 28', happenedOn: '2025-06-01', datePrecision: 'DAY', countryCode: 'PT' },
    ]);
  });

  it('lists the first few only, and nothing for none', () => {
    const many = Array.from({ length: RECAP_MOMENTS_LISTED + 3 }, (_, i) => row(`m${i}`, `Moment ${i}`, `2025-01-${String(i + 1).padStart(2, '0')}`));
    expect(momentListOf(many)).toHaveLength(RECAP_MOMENTS_LISTED);
    expect(momentListOf(many)[0].id).toBe('m0');
    expect(momentListOf([])).toEqual([]);
  });
});

describe('stampsOf', () => {
  it('counts each landmark once and lists them A to Z', () => {
    const rows = [
      { landmarkId: 'b', name: 'Fushimi Inari', countryCode: 'JP' },
      { landmarkId: 'a', name: 'Eiffel Tower', countryCode: 'FR' },
      { landmarkId: 'b', name: 'Fushimi Inari', countryCode: 'JP' },
    ];
    expect(stampsOf(rows)).toEqual({
      count: 2,
      landmarks: [
        { id: 'a', name: 'Eiffel Tower', countryCode: 'FR' },
        { id: 'b', name: 'Fushimi Inari', countryCode: 'JP' },
      ],
    });
  });

  // 2 Jan 2027: a landmark stamped by the year's photos and ticked "been here" that year too is
  // one landmark
  it('counts a landmark with a photo and a dated tick once', () => {
    const photos = [{ landmarkId: 'a', name: 'Eiffel Tower', countryCode: 'FR' }];
    const ticks = [
      { landmarkId: 'a', name: 'Eiffel Tower', countryCode: 'FR' },
      { landmarkId: 'c', name: 'Colosseum', countryCode: 'IT' },
    ];
    expect(stampsOf([...photos, ...ticks])).toEqual({
      count: 2,
      landmarks: [
        { id: 'c', name: 'Colosseum', countryCode: 'IT' },
        { id: 'a', name: 'Eiffel Tower', countryCode: 'FR' },
      ],
    });
  });

  // The year's flights in numbers (22 Dec 2026, the user's wish)
  describe('flightsOf', () => {
    it('counts the flights, adds up the distance, and each airport and airline once', () => {
      const rows = [
        { fromAirport: 'LHR', toAirport: 'FCO', carrier: 'BA', distanceKm: 1446 },
        { fromAirport: 'FCO', toAirport: 'LHR', carrier: 'BA', distanceKm: 1446 },
        { fromAirport: 'LHR', toAirport: 'HND', carrier: null, distanceKm: 9593 },
      ];
      expect(flightsOf(rows)).toEqual({ count: 3, distanceKm: 12485, airports: 3, airlines: 1 });
    });

    it('is all noughts with no flights', () => {
      expect(flightsOf([])).toEqual({ count: 0, distanceKm: 0, airports: 0, airlines: 0 });
    });
  });
});
