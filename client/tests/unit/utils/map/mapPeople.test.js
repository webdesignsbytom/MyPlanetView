// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { othersOnMap } from '@/utils/map/mapPeople';

// 15 Dec 2026, the user's wish: a moment on Maya's own map is never "with Maya"
describe('othersOnMap', () => {
  it('is everyone but the map’s own people', () => {
    expect(othersOnMap([{ id: 'a', ownsMap: true }, { id: 'b', ownsMap: false }, { id: 'c' }]).map((t) => t.id)).toEqual(['b', 'c']);
    expect(othersOnMap()).toEqual([]);
  });
});
