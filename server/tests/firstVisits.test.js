// "First went" from trips and flights (utils/firstVisits.js; 2 Jan 2027, the browser test run's
// finding 22): the days a stop and a flight give, and what a visit's day becomes when they come,
// move or go.
import { describe, expect, it } from 'vitest';
import {
  datedByGone,
  daysByPlace,
  earliestDayByPlace,
  firstVisitUpdates,
  flightPlace,
  sourceCodesFor,
  stopDay,
  visitDay,
} from '../src/utils/firstVisits.js';

const NOW = new Date('2027-01-02T10:00:00.000Z');
const day = (text) => new Date(`${text}T00:00:00.000Z`);

describe('the day something gives', () => {
  it('is a real day from 1900 to tomorrow, as a photo’s', () => {
    expect(visitDay(day('2024-06-14'), NOW)).toBe('2024-06-14');
    expect(visitDay('2024-06-14T23:30:00.000Z', NOW)).toBe('2024-06-14');
    expect(visitDay(day('2027-01-03'), NOW)).toBe('2027-01-03');
    expect(visitDay(day('2027-01-04'), NOW)).toBeNull();
    expect(visitDay(day('1899-12-31'), NOW)).toBeNull();
    expect(visitDay(null, NOW)).toBeNull();
    expect(visitDay('not a day', NOW)).toBeNull();
  });

  it('a stop: its arrival, else its trip’s start', () => {
    expect(stopDay({ arriveOn: day('2024-09-12') }, { startDate: day('2024-09-10') }, NOW)).toBe('2024-09-12');
    expect(stopDay({ arriveOn: null }, { startDate: day('2024-09-10') }, NOW)).toBe('2024-09-10');
    expect(stopDay({ arriveOn: null }, { startDate: null }, NOW)).toBeNull();
  });

  it('a flight: the country it landed in, a UK airport’s nation on a split map', () => {
    expect(flightPlace('CDG', false)).toBe('FR');
    expect(flightPlace('LHR', false)).toBe('GB');
    expect(flightPlace('LHR', true)).toBe('XE');
    expect(flightPlace('EDI', true)).toBe('XC');
    expect(flightPlace('ZZZ', true)).toBeNull();
  });
});

describe('days by place', () => {
  it('keeps each place’s earliest, the South Pole’s for Antarctica too, as the map keeps places', () => {
    const entries = [
      { code: 'FR', day: '2024-06-15' },
      { code: 'FR', day: '2024-06-14' },
      { code: 'XS', day: '2019-01-05' },
      { code: 'XE', day: '2020-02-02' },
      { code: 'SI', day: null },
    ];
    expect(Object.fromEntries(earliestDayByPlace(entries, false))).toEqual({ FR: '2024-06-14', XS: '2019-01-05', AQ: '2019-01-05', GB: '2020-02-02' });
    expect(earliestDayByPlace(entries, true).get('XE')).toBe('2020-02-02');
    expect(Object.fromEntries([...daysByPlace(entries, false)].map(([place, days]) => [place, [...days].sort()]))).toEqual({
      FR: ['2024-06-14', '2024-06-15'],
      XS: ['2019-01-05'],
      AQ: ['2019-01-05'],
      GB: ['2020-02-02'],
    });
  });

  it('reads the rows kept under a place’s own code, the places in it and, unsplit, the UK’s nations', () => {
    expect(sourceCodesFor(['AQ'], false).sort()).toEqual(['AQ', 'XS']);
    expect(sourceCodesFor(['PT'], false).sort()).toEqual(['PT', 'XZ']);
    expect(sourceCodesFor(['GB'], false).sort()).toEqual(['GB', 'GS', 'XC', 'XE', 'XI', 'XW']);
    expect(sourceCodesFor(['GB'], true).sort()).toEqual(['GB', 'GS']);
    expect(sourceCodesFor(['SI'], false)).toEqual(['SI']);
  });
});

describe('a visit’s new "First went" day', () => {
  const visits = [
    { countryCode: 'FR', firstVisitedOn: day('2024-06-15') },
    { countryCode: 'SI', firstVisitedOn: null },
    { countryCode: 'IT', firstVisitedOn: day('2010-05-01') },
  ];

  it('takes a day given when it’s earlier, or when it has none', () => {
    const added = new Map([['FR', '2024-06-14'], ['SI', '2024-09-12'], ['IT', '2024-09-15']]);
    expect(firstVisitUpdates(visits, { added })).toEqual([
      { countryCode: 'FR', from: '2024-06-15', firstVisitedOn: '2024-06-14' },
      { countryCode: 'SI', from: null, firstVisitedOn: '2024-09-12' },
    ]);
  });

  it('dated by a day that went, takes the earliest left, or none', () => {
    const dated = [{ countryCode: 'FR', firstVisitedOn: day('2024-06-14') }, { countryCode: 'SI', firstVisitedOn: day('2024-09-12') }];
    const gone = new Map([['FR', new Set(['2024-06-14'])], ['SI', new Set(['2024-09-12'])]]);
    expect(dated.map((visit) => datedByGone(visit, gone))).toEqual([true, true]);
    expect(firstVisitUpdates(dated, { gone, remaining: new Map([['FR', '2024-06-15']]) })).toEqual([
      { countryCode: 'FR', from: '2024-06-14', firstVisitedOn: '2024-06-15' },
      { countryCode: 'SI', from: '2024-09-12', firstVisitedOn: null },
    ]);
  });

  it('keeps a day from somewhere else (typed by hand, an older photo) when another goes', () => {
    const gone = new Map([['IT', new Set(['2024-09-15'])]]);
    expect(datedByGone(visits[2], gone)).toBe(false);
    expect(firstVisitUpdates(visits, { gone, remaining: new Map() })).toEqual([]);
  });

  it('a stop moved earlier: the old day went, the new one is earlier still', () => {
    const dated = [{ countryCode: 'SI', firstVisitedOn: day('2024-09-12') }];
    const gone = new Map([['SI', new Set(['2024-09-12'])]]);
    const added = new Map([['SI', '2024-09-11']]);
    expect(firstVisitUpdates(dated, { added, gone, remaining: new Map([['SI', '2024-09-11']]) })).toEqual([
      { countryCode: 'SI', from: '2024-09-12', firstVisitedOn: '2024-09-11' },
    ]);
  });
});
