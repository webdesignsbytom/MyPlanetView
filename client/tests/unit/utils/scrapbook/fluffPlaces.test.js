// The empty places on a scrapbook page for more of its fluff (src/utils/scrapbook/fluffPlaces.js;
// 25 Dec 2026, the user: "all the pages need more of this fluff. not moving anything just adding
// more little things that look pretty around the pages"): found from what's on the page, so
// nothing on it is covered.
// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { freePlaces } from '@/utils/scrapbook/fluffPlaces';

const area = { x: 0, y: 0, width: 1000, height: 800 };
const pen = { width: 72, height: 52 };
const sticker = { width: 46, height: 46 };
const sizes = [pen, sticker, pen, pen, sticker, pen];
const near = (a, b, gap) => a.x < b.x + b.width + gap && b.x < a.x + a.width + gap && a.y < b.y + b.height + gap && b.y < a.y + a.height + gap;

describe('the free places on a page', () => {
  it('are inside the page, clear of everything on it by the gap, apart from each other, each the size it’s for', () => {
    const taken = [
      { x: 40, y: 40, width: 400, height: 300 },
      { x: 500, y: 60, width: 460, height: 200 },
      { x: 60, y: 420, width: 880, height: 240 },
    ];
    const places = freePlaces({ area, taken, sizes, gap: 12, apart: 80, step: 16, seed: 'eiffel' });
    expect(places.length).toBe(sizes.length);
    for (const place of places) {
      expect(place).toMatchObject(sizes[place.index]);
      expect(place.x).toBeGreaterThanOrEqual(0);
      expect(place.y).toBeGreaterThanOrEqual(0);
      expect(place.x + place.width).toBeLessThanOrEqual(1000);
      expect(place.y + place.height).toBeLessThanOrEqual(800);
      for (const rect of taken) expect(near(place, rect, 12)).toBe(false);
      for (const other of places) if (other !== place) expect(near(place, other, 80)).toBe(false);
    }
  });

  it('are the same for the same page, and elsewhere on another', () => {
    const one = freePlaces({ area, taken: [], sizes, gap: 12, apart: 80, step: 16, seed: 'eiffel' });
    expect(freePlaces({ area, taken: [], sizes, gap: 12, apart: 80, step: 16, seed: 'eiffel' })).toEqual(one);
    expect(freePlaces({ area, taken: [], sizes, gap: 12, apart: 80, step: 16, seed: 'colosseum' })).not.toEqual(one);
  });

  it('are fewer on a full page, none on a page with no room', () => {
    // Room left in one corner only
    const full = [
      { x: 0, y: 0, width: 1000, height: 700 },
      { x: 0, y: 700, width: 800, height: 100 },
    ];
    const places = freePlaces({ area, taken: full, sizes, gap: 12, apart: 80, step: 16, seed: 'eiffel' });
    expect(places.length).toBeGreaterThan(0);
    expect(places.length).toBeLessThan(sizes.length);
    expect(freePlaces({ area, taken: [area], sizes, gap: 12, apart: 80, step: 16, seed: 'eiffel' })).toEqual([]);
  });

  it('say which size each is for when a big one has no room and a small one has', () => {
    const narrow = { x: 0, y: 0, width: 60, height: 60 };
    expect(freePlaces({ area: narrow, taken: [], sizes: [pen, sticker], step: 4, seed: 'x' })).toEqual([expect.objectContaining({ index: 1, width: 46, height: 46 })]);
  });
});
