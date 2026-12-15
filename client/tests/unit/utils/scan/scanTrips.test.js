// The photo scan's trips (src/utils/scan/scanTrips.js; 15 Dec 2026, the user's wish).
import { describe, expect, it } from 'vitest';
import { scanTripPlan, startingTripChoice, suggestedTripTitle, tripOfPhotos } from '@/utils/scan/scanTrips';

const photo = (key, country, day, nation = null) => ({ key, country, nation, day });
const trips = [
  { id: 'trip-vn', title: 'Vietnam 2015', startDate: '2015-05-10', endDate: '2015-05-20', status: 'COMPLETED' },
  { id: 'trip-linked', title: 'Someone else’s', startDate: '2015-05-10', endDate: '2015-05-20', linked: true },
  { id: 'trip-undated', title: 'One day', startDate: null, endDate: null },
];

describe('suggestedTripTitle', () => {
  it('names a new trip after its places and year', () => {
    expect(suggestedTripTitle(['JP'], '2018-05-10')).toBe('Japan 2018');
    expect(suggestedTripTitle(['VN', 'TH'], '2020-01-02')).toBe('Vietnam and Thailand 2020');
    expect(suggestedTripTitle(['VN', 'LA', 'KH'], '2016-02-01')).toBe('Vietnam, Laos and Cambodia 2016');
  });
});

describe('scanTripPlan', () => {
  const japan = Array.from({ length: 9 }, (_, i) => photo(`jp-${i}`, 'JP', `2018-05-1${i}`));
  const photos = [photo('vn-1', 'VN', '2015-05-12'), photo('vn-2', 'VN', '2015-05-21'), photo('home', 'GB', '2018-05-12'), ...japan];

  it('puts photos on the map’s own dated trips, and offers runs away from home as new trips', () => {
    const plan = scanTripPlan(photos, trips, { home: 'GB', today: '2026-12-15' });
    expect(plan.existing.map((c) => [c.key, c.photos.map((p) => p.key)])).toEqual([['trip-vn', ['vn-1']]]);
    expect(plan.suggested).toHaveLength(1);
    expect(plan.suggested[0]).toMatchObject({ key: 'new:2018-05-10', title: 'Japan 2018', from: '2018-05-10', to: '2018-05-18', places: ['JP'] });
    expect(plan.suggested[0].photos).toHaveLength(9);
  });

  it('starts with the existing trips ticked, never a new one, and maps each photo to its trip', () => {
    const plan = scanTripPlan(photos, trips, { home: 'GB', today: '2026-12-15' });
    const chosen = startingTripChoice(plan);
    expect([...chosen]).toEqual(['trip-vn']);
    expect([...tripOfPhotos(plan, chosen)]).toEqual([['vn-1', 'trip-vn']]);
    chosen.add('new:2018-05-10');
    const tripOf = tripOfPhotos(plan, chosen, new Map([['new:2018-05-10', 'trip-jp']]));
    expect(tripOf.get('jp-3')).toBe('trip-jp');
    chosen.delete('trip-vn');
    expect(tripOfPhotos(plan, chosen, new Map([['new:2018-05-10', 'trip-jp']])).has('vn-1')).toBe(false);
  });

  it('places a UK photo in its nation on a map that splits the UK', () => {
    const scotland = Array.from({ length: 8 }, (_, i) => photo(`sc-${i}`, 'GB', `2019-08-0${i + 1}`, 'XC'));
    expect(scanTripPlan(scotland, [], { splitUk: true, home: 'XE' }).suggested[0].places).toEqual(['XC']);
    expect(scanTripPlan(scotland, [], { splitUk: false, home: 'GB' }).suggested).toEqual([]);
  });
});
