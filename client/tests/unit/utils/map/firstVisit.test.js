// @vitest-environment node
// The first visit a bucket list tick gives its place (src/utils/map/firstVisit.js). A place
// marked by hand is never dated by itself (14 Dec 2026, the user's wish): MapExperience.test.jsx
// and CountryPanel.test.jsx check that.
import { describe, expect, it } from 'vitest';
import * as firstVisit from '@/utils/map/firstVisit';

const { firstVisitOfTick } = firstVisit;
const TODAY = '2026-11-24';

it('has no rule dating a place marked by hand (it was firstVisitFor, today)', () => {
  expect(Object.keys(firstVisit)).toEqual(['firstVisitOfTick']);
});

// 10 Dec 2026: a bucket list tick that marks its place dates it by the tick, never today
describe('firstVisitOfTick', () => {
  it('gives the tick’s own day, never one still to come', () => {
    expect(firstVisitOfTick({ happenedOn: '2019-04-14', datePrecision: 'DAY' }, TODAY)).toBe('2019-04-14');
    expect(firstVisitOfTick({ happenedOn: TODAY, datePrecision: 'DAY' }, TODAY)).toBe(TODAY);
    expect(firstVisitOfTick({ happenedOn: '2027-01-02', datePrecision: 'DAY' }, TODAY)).toBe(TODAY);
  });

  it('leaves the place undated for a month or a year, or an undated tick', () => {
    expect(firstVisitOfTick({ happenedOn: '2015-06', datePrecision: 'MONTH' }, TODAY)).toBeNull();
    expect(firstVisitOfTick({ happenedOn: '2015', datePrecision: 'YEAR' }, TODAY)).toBeNull();
    expect(firstVisitOfTick({ happenedOn: null, datePrecision: null }, TODAY)).toBeUndefined();
    expect(firstVisitOfTick(null, TODAY)).toBeUndefined();
  });
});
