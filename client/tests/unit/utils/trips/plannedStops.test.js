import { describe, expect, it } from 'vitest';
import { plannedStop, stopBody, stopPlace } from '@/utils/trips/plannedStops';
import { WORLD_VIEW_BOX, worldByPastel } from '@/utils/trips/planTripWorld';
import { COUNTRY_SHAPES } from '@/utils/map/countryShapes';

// 19 Dec 2026, the user's wish: stops in the trip planner, kept until the trip is made
describe('the trip planner’s stops', () => {
  it('gives each its own key, and keeps the place it was planned from', () => {
    const one = plannedStop({ countryCode: 'ID', placeName: 'Bali' }, 'XB');
    const two = plannedStop({ countryCode: 'ID', placeName: 'Bali' }, 'XB');
    expect(one.id).not.toBe(two.id);
    expect(one).toEqual(expect.objectContaining({ countryCode: 'ID', placeName: 'Bali', placeCode: 'XB' }));
    expect(plannedStop({ countryCode: 'FR' }).placeCode).toBeNull();
  });

  it('names and pictures a stop by its place: a region’s own, else its country', () => {
    expect(stopPlace(plannedStop({ countryCode: 'ID', placeName: 'Bali' }, 'XB'))).toBe('XB');
    expect(stopPlace(plannedStop({ countryCode: 'FR', placeName: 'Nice' }))).toBe('FR');
    expect(stopPlace(undefined)).toBeNull();
  });

  it('sends the server only the fields with a value, never its key or place', () => {
    const stop = plannedStop({ countryCode: 'IT', landmarkId: 'colosseum', placeName: null, arriveOn: '2027-05-01', leaveOn: null, notes: '' }, 'IT');
    expect(stopBody(stop)).toEqual({ countryCode: 'IT', landmarkId: 'colosseum', arriveOn: '2027-05-01' });
  });
});

// With no stop, the planner shows the world in the map's pastels (the user: "a picture of the world … but lots of countries")
describe('the trip planner’s world', () => {
  it('draws every country but Antarctica, one path per pastel, kept for the visit', () => {
    const groups = worldByPastel();
    expect(groups.map((group) => group.pastel)).toEqual([1, 2, 3, 4, 5, 6, 7]);
    for (const group of groups) expect(group.d.length).toBeGreaterThan(1000);
    const drawn = groups.map((group) => group.d).join(' ');
    expect(drawn).toContain(COUNTRY_SHAPES.FR[0]);
    expect(drawn).not.toContain(COUNTRY_SHAPES.AQ[0]);
    expect(worldByPastel()).toBe(groups);
    expect(WORLD_VIEW_BOX).toBe('0 10 2000 840');
  });
});
