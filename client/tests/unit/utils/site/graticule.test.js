// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { graticule } from '@/utils/site/graticule';

describe('graticule', () => {
  it('draws the outline, a meridian each 15° (one line and five ellipses) and eleven parallels', () => {
    const { outline, meridians, parallels } = graticule(500, 15);
    expect(outline).toBe('M0 -500A500 500 0 1 0 0 500A500 500 0 1 0 0 -500');
    expect(meridians.length).toBe(6);
    expect(meridians[0]).toBe('M0 -500V500');
    // 30° east and west: sin 30° of the radius across
    expect(meridians[2]).toBe('M0 -500A250 500 0 1 0 0 500A250 500 0 1 0 0 -500');
    expect(parallels.length).toBe(11);
    // the equator across the whole globe, 60° north half way across and up the sine
    expect(parallels).toContain('M-500 0H500');
    expect(parallels).toContain('M-250 -433H250');
    expect(parallels).toContain('M-250 433H250');
  });

  it('keeps every line inside the globe, whatever the radius and step', () => {
    const { meridians, parallels } = graticule(100, 30);
    expect(meridians.length).toBe(3);
    expect(parallels.length).toBe(5);
    for (const d of parallels) {
      const [, x, y] = d.match(/^M(-?[\d.]+) (-?[\d.]+)H/).map(Number);
      expect(Math.hypot(x, y)).toBeLessThanOrEqual(100.1);
    }
  });
});
