// @vitest-environment node
// Which trip a photo goes on, by the day it was taken (src/utils/trips/photoTrips.js; 15 Dec 2026,
// the user's wish: photos taken during a trip come with its box ticked, and a folder uploaded
// after a trip is sorted under it)
import { describe, expect, it } from 'vitest';
import { groupByTrip, suggestTrips, todayDay, tripForPhoto, tripSpan, tripsCovering } from '@/utils/trips/photoTrips';

const trip = (id, startDate, endDate, extra = {}) => ({ id, title: id, status: 'COMPLETED', startDate, endDate, countryCodes: [], ...extra });

describe('todayDay', () => {
  it('is the browser’s own day', () => {
    expect(todayDay(new Date(2027, 4, 9, 23, 30))).toBe('2027-05-09');
  });
});

describe('tripSpan', () => {
  it('runs from the start to the end, both included', () => {
    expect(tripSpan(trip('a', '2027-05-10', '2027-05-20'))).toEqual({ from: '2027-05-10', to: '2027-05-20' });
  });

  it('is the start day alone with no end, and up to today for a trip under way', () => {
    expect(tripSpan(trip('a', '2027-05-10', null))).toEqual({ from: '2027-05-10', to: '2027-05-10' });
    expect(tripSpan(trip('a', '2027-05-10', null, { status: 'ACTIVE' }), '2027-05-14')).toEqual({ from: '2027-05-10', to: '2027-05-14' });
    // A trip under way that starts after today is still its start day
    expect(tripSpan(trip('a', '2027-05-10', null, { status: 'ACTIVE' }), '2027-05-01')).toEqual({ from: '2027-05-10', to: '2027-05-10' });
  });

  it('covers no day without a start date', () => {
    expect(tripSpan(trip('a', null, '2027-05-20'))).toBeNull();
    expect(tripSpan(trip('a', null, null))).toBeNull();
    expect(tripSpan(null)).toBeNull();
  });
});

describe('tripsCovering', () => {
  const trips = [trip('france', '2027-05-10', '2027-05-20'), trip('group', '2027-05-01', '2027-05-30', { linked: true })];

  it('gives the map’s own trips covering the day, never a group trip from another map', () => {
    expect(tripsCovering('2027-05-10', trips).map((t) => t.id)).toEqual(['france']);
    expect(tripsCovering('2027-05-20', trips).map((t) => t.id)).toEqual(['france']);
    expect(tripsCovering('2027-05-21', trips)).toEqual([]);
    expect(tripsCovering(null, trips)).toEqual([]);
    expect(tripsCovering('not a day', trips)).toEqual([]);
  });
});

describe('tripForPhoto', () => {
  const france = trip('france', '2027-05-10', '2027-05-20', { countryCodes: ['FR'] });
  const europe = trip('europe', '2027-05-01', '2027-05-31', { countryCodes: ['IT', 'ES'] });
  const weekend = trip('weekend', '2027-05-15', '2027-05-16', { countryCodes: ['BE'] });

  it('gives the one trip covering the day, or none', () => {
    expect(tripForPhoto({ day: '2027-05-12' }, [france])).toBe(france);
    expect(tripForPhoto({ day: '2027-06-01' }, [france])).toBeNull();
  });

  it('prefers a trip with a stop in the photo’s place, then the shortest', () => {
    expect(tripForPhoto({ day: '2027-05-12', place: 'IT' }, [france, europe])).toBe(europe);
    expect(tripForPhoto({ day: '2027-05-12', place: 'FR' }, [france, europe])).toBe(france);
    // A place neither went to, or no place known: the shortest trip
    expect(tripForPhoto({ day: '2027-05-12', place: 'DE' }, [europe, france])).toBe(france);
    expect(tripForPhoto({ day: '2027-05-15' }, [europe, france, weekend])).toBe(weekend);
  });
});

describe('groupByTrip', () => {
  it('groups the items by trip, the trips in the order they started, the rest apart', () => {
    const may = trip('may', '2027-05-10', '2027-05-20');
    const april = trip('april', '2027-04-01', '2027-04-05');
    const items = [
      { name: 'a', day: '2027-05-11' },
      { name: 'b', day: '2027-04-02' },
      { name: 'c', day: '2027-05-12' },
      { name: 'd', day: '2027-06-01' },
      { name: 'e', day: null },
    ];
    const { groups, none } = groupByTrip(items, [may, april]);
    expect(groups.map((g) => [g.trip.id, g.items.map((i) => i.name)])).toEqual([
      ['april', ['b']],
      ['may', ['a', 'c']],
    ]);
    expect(none.map((i) => i.name)).toEqual(['d', 'e']);
  });
});

describe('suggestTrips', () => {
  const photo = (day, place) => ({ day, place });
  const run = (from, days, place, perDay = 2) =>
    Array.from({ length: days }, (_, i) => {
      const d = new Date(`${from}T00:00:00Z`);
      d.setUTCDate(d.getUTCDate() + i);
      return Array.from({ length: perDay }, () => photo(d.toISOString().slice(0, 10), place));
    }).flat();

  it('offers a run of photos away from home, broken where days are far apart', () => {
    const items = [...run('2015-04-03', 5, 'VN'), ...run('2015-04-08', 2, 'KH'), ...run('2015-06-01', 3, 'IT'), ...run('2015-07-01', 6, 'GB')];
    const offered = suggestTrips(items, { home: 'GB' });
    expect(offered.map((r) => [r.from, r.to, r.places, r.items.length])).toEqual([['2015-04-03', '2015-04-09', ['VN', 'KH'], 14]]);
  });

  it('leaves out short runs, one day’s photos and undated or unplaced ones', () => {
    expect(suggestTrips(run('2015-04-03', 1, 'VN', 20))).toEqual([]);
    expect(suggestTrips(run('2015-04-03', 3, 'VN', 2))).toEqual([]);
    expect(suggestTrips([photo(null, 'VN'), photo('2015-04-03', null)])).toEqual([]);
    expect(suggestTrips(run('2015-04-03', 4, 'VN', 2), { minPhotos: 8 })).toHaveLength(1);
  });
});
