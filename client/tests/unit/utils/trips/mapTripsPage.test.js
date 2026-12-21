// The map's trips page's words (src/utils/trips/mapTripsPage.js; 21 Dec 2026, the user's wish: "a
// new page for all trips").
import { describe, expect, it } from 'vitest';
import { WHERE_NAMED_MAX, tripTicketFields, tripsBackToMapWords, tripsSummary, whereWords } from '@/utils/trips/mapTripsPage';
import { tripListGroups } from '@/utils/trips/tripList';

describe('whereWords', () => {
  it('names up to three places, then counts the rest', () => {
    expect(WHERE_NAMED_MAX).toBe(3);
    expect(whereWords([])).toBe('');
    expect(whereWords(undefined)).toBe('');
    expect(whereWords(['IS'])).toBe('Iceland');
    expect(whereWords(['IS', 'NO'])).toBe('Iceland and Norway');
    expect(whereWords(['IS', 'NO', 'SE'])).toBe('Iceland, Norway and Sweden');
    expect(whereWords(['PE', 'CL', 'BO', 'AR', 'BR'])).toBe('Peru, Chile, Bolivia and 2 more');
  });
});

describe('tripTicketFields', () => {
  const fields = (trip) => Object.fromEntries(tripTicketFields(trip).map((f) => [f.key, `${f.label}: ${f.value}`]));

  it('gives when, where, the stops and the photos', () => {
    const trip = { status: 'PLANNED', startDate: '2027-02-12', endDate: '2027-02-19', countryCodes: ['IS'], stopCount: 3, photoCount: 0 };
    expect(tripTicketFields(trip).map((f) => f.key)).toEqual(['when', 'where', 'stops', 'photos']);
    expect(fields(trip)).toEqual({ when: 'When: 12 Feb 2027 – 19 Feb 2027', where: 'Where: Iceland', stops: 'Stops: 3', photos: 'Photos: 0' });
  });

  it('says a trip has no dates yet, and leaves out where with no places', () => {
    expect(fields({ status: 'PLANNED', countryCodes: [] })).toEqual({ when: 'When: No dates yet', stops: 'Stops: 0', photos: 'Photos: 0' });
  });

  it('gives a group trip the viewer isn’t on only when and where', () => {
    const trip = { linked: true, canOpen: false, startDate: '2026-05-01', countryCodes: ['ES'] };
    expect(tripTicketFields(trip).map((f) => f.key)).toEqual(['when', 'where']);
  });
});

describe('tripsSummary', () => {
  const trip = (status) => ({ id: status + Math.random(), status });

  it('counts the trips coming up and past', () => {
    expect(tripsSummary(tripListGroups([trip('PLANNED'), trip('ACTIVE'), trip('COMPLETED')]))).toBe('3 trips: 2 coming up, 1 past.');
    expect(tripsSummary(tripListGroups([trip('COMPLETED')]))).toBe('1 trip: 1 past.');
    expect(tripsSummary(tripListGroups([trip('PLANNED')]))).toBe('1 trip: 1 coming up.');
    expect(tripsSummary(tripListGroups([]))).toBe('No trips on this map yet.');
  });
});

// The page's closing banner (21 Dec 2026, the user's wish: "add the back to map cta at the bottom")
describe('tripsBackToMapWords', () => {
  const MAP = { id: 'm1', name: 'Charlie & Alex’s travels' };

  it('goes back to the trips’ own map, named', () => {
    expect(tripsBackToMapWords(MAP)).toEqual({
      title: 'Back to the map',
      text: 'See where these trips went on Charlie & Alex’s travels.',
      link: { to: '/maps/m1', label: 'Back to the map', description: 'Charlie & Alex’s travels' },
    });
  });

  it('goes to /map from your own map’s page', () => {
    expect(tripsBackToMapWords(MAP, { ownMap: true }).link.to).toBe('/map');
    expect(tripsBackToMapWords(null).link).toEqual({ to: '/map', label: 'Back to the map', description: 'the map' });
  });
});
