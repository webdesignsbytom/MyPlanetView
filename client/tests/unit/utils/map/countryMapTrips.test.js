import { describe, expect, it } from 'vitest';
import { countryMapTrips, placesOnCountryMap } from '@/utils/map/countryMapTrips';

// The trips beside a country's own map (15 Dec 2026, the user's wish: "a little section for my
// 3 trips ... the first image from each trip and the title")

const trip = (id, fields = {}) => ({ id, title: `Trip ${id}`, status: 'COMPLETED', startDate: null, endDate: null, countryCodes: [], coverThumbUrl: null, ...fields });
const group = (countryCode, tripId, thumbUrl = null) => ({ countryCode, tripId, count: 3, cover: thumbUrl ? { id: `p-${thumbUrl}`, thumbUrl } : null });

describe('placesOnCountryMap', () => {
  it('is the country, its regions, and on the UK’s map its nations', () => {
    expect([...placesOnCountryMap('VN')]).toEqual(['VN']);
    expect(placesOnCountryMap('US').has('XH')).toBe(true);
    const uk = placesOnCountryMap('GB');
    for (const code of ['GB', 'XE', 'XC', 'XW', 'XI', 'GS']) expect(uk.has(code)).toBe(true);
    expect(placesOnCountryMap('XE').has('GB')).toBe(false);
  });
});

describe('countryMapTrips', () => {
  it('lists the trips with a stop there, oldest first, each with its first photo there', () => {
    const trips = [
      trip('t2015', { title: 'Vietnam 2015', startDate: '2015-03-06', countryCodes: ['VN'] }),
      trip('t2012', { title: 'Vietnam 2012', startDate: '2012-02-04', countryCodes: ['VN', 'KH'] }),
      trip('t2020', { title: 'Vietnam 2020', startDate: '2020-10-01', countryCodes: ['VN'], coverThumbUrl: 'trip-cover.webp' }),
      trip('france', { startDate: '2014-01-01', countryCodes: ['FR'] }),
    ];
    const groups = {
      groups: [group('KH', 't2012', 'angkor.webp'), group('VN', 't2012', 'hanoi.webp'), group('VN', 't2015', 'caves.webp'), group('VN', null, 'loose.webp')],
    };
    expect(countryMapTrips('VN', trips, groups)).toEqual([
      { trip: trips[1], cover: 'hanoi.webp' },
      { trip: trips[0], cover: 'caves.webp' },
      // No photos there: the trip's own cover
      { trip: trips[2], cover: 'trip-cover.webp' },
    ]);
  });

  it('leaves out a trip only planned there, unless it has photos there', () => {
    const trips = [trip('planned', { status: 'PLANNED', startDate: '2027-01-01', countryCodes: ['VN'] }), trip('active', { status: 'ACTIVE', countryCodes: ['VN'] })];
    expect(countryMapTrips('VN', trips, null).map((row) => row.trip.id)).toEqual(['active']);
    expect(countryMapTrips('VN', trips, { groups: [group('VN', 'planned', 'early.webp')] }).map((row) => row.trip.id)).toEqual(['planned', 'active']);
  });

  it('finds a share link’s trips, which carry no places, by their photos there', () => {
    const trips = [trip('a', { countryCodes: undefined, startDate: '2019-04-10' }), trip('b', { countryCodes: undefined })];
    expect(countryMapTrips('FR', trips, { groups: [group('FR', 'a', 'eiffel.webp')] })).toEqual([{ trip: trips[0], cover: 'eiffel.webp' }]);
  });

  it('counts the UK’s nations and a country’s regions on its map', () => {
    const trips = [trip('scotland', { startDate: '2018-05-01', countryCodes: ['XC'] }), trip('hawaii', { countryCodes: ['XH'] })];
    expect(countryMapTrips('GB', trips, null).map((row) => row.trip.id)).toEqual(['scotland']);
    expect(countryMapTrips('XE', trips, null)).toEqual([]);
    expect(countryMapTrips('US', trips, null).map((row) => row.trip.id)).toEqual(['hawaii']);
  });

  it('puts a trip with no dates last, and has none for no country', () => {
    const trips = [trip('undated', { countryCodes: ['VN'] }), trip('ended', { endDate: '2016-06-01', countryCodes: ['VN'] })];
    expect(countryMapTrips('VN', trips, null).map((row) => row.trip.id)).toEqual(['ended', 'undated']);
    expect(countryMapTrips(null, trips, null)).toEqual([]);
  });
});
