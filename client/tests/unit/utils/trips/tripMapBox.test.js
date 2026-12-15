import { describe, expect, it } from 'vitest';
import { TRIP_MAP_MIN_SPAN, tripMapBox } from '@/utils/trips/tripMapBox';
import { placeBox } from '@/utils/shareCard/cardMapView';

const inside = (box, [x0, y0, x1, y1]) => box.x <= x0 && box.y <= y0 && box.x + box.w >= x1 && box.y + box.h >= y1;

describe('tripMapBox', () => {
  it('is null with no stop on the map', () => {
    expect(tripMapBox()).toBeNull();
    expect(tripMapBox([])).toBeNull();
    expect(tripMapBox([{ countryCode: null }, { countryCode: 'ZZ' }])).toBeNull();
  });

  it('takes in every country the trip stops in, with room round them', () => {
    const box = tripMapBox([{ countryCode: 'IT' }, { countryCode: 'FR' }, { countryCode: 'ES' }]);
    for (const code of ['IT', 'FR', 'ES']) expect(inside(box, placeBox(code))).toBe(true);
    // Room round them: wider than the three together
    const xs = ['IT', 'FR', 'ES'].map(placeBox);
    const span = Math.max(...xs.map((b) => b[2])) - Math.min(...xs.map((b) => b[0]));
    expect(box.w).toBeGreaterThan(span);
  });

  it('shows a small country among its neighbours, never closer than the least span', () => {
    const box = tripMapBox([{ countryCode: 'JO' }, { countryCode: 'JO' }]);
    expect(box.w).toBe(TRIP_MAP_MIN_SPAN[0]);
    expect(box.h).toBeGreaterThanOrEqual(TRIP_MAP_MIN_SPAN[1]);
    expect(inside(box, placeBox('JO'))).toBe(true);
  });

  it('spans the world for a trip round it', () => {
    const box = tripMapBox([{ countryCode: 'GB' }, { countryCode: 'AU' }, { countryCode: 'US' }]);
    for (const code of ['GB', 'AU']) expect(inside(box, placeBox(code))).toBe(true);
    expect(box.w).toBeGreaterThan(1000);
  });
});
