// The map scrap on a scrapbook page (src/utils/scrapbook/mapScrap.js): the place's outline and the
// landmark's pin, in a square box with room for the pin's head.
// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { PIN_ROOM, SCRAP_PAD, scrapDrawing } from '@/utils/scrapbook/mapScrap';
import { countryOutline } from '@/utils/map/countryOutline';
import BALI_DETAIL from '@/utils/map/detailShapes/XB.js';
import { projectToMap } from '@/utils/map/projection';

// The pin as MapScrap draws it, in shares of the box's side: its head 0.25 above its point, its
// ring 0.11 round it
const HEAD = 0.25;
const RING = 0.11;

describe('a map scrap', () => {
  it('is the place’s outline in a square box', () => {
    const drawing = scrapDrawing('FR', null, null);
    expect(drawing.paths).toEqual(countryOutline('FR', { pad: 0.08 }).paths);
    const [, , width, height] = drawing.box;
    expect(width).toBe(height);
    expect(width).toBeCloseTo(drawing.size, 1);
    expect(drawing.pin).toBeNull();
  });

  // 17 Dec 2026, the user's report: Bali was a jagged polygon drawn big
  it('is drawn from the outline given: a small place’s detailed one', () => {
    const detailed = countryOutline('XB', { pad: SCRAP_PAD, shapes: BALI_DETAIL });
    const drawing = scrapDrawing('XB', -8.4095, 115.1889, detailed);
    expect(drawing.paths).toEqual(detailed.paths);
    expect(drawing.paths).not.toEqual(countryOutline('XB', { pad: SCRAP_PAD }).paths);
  });

  it('has the pin where the landmark stands, its head and ring inside the box', () => {
    for (const [code, lat, lng] of [
      ['FR', 48.8584, 2.2945], // the Eiffel Tower
      ['TZ', -2.3333, 34.8333], // the Serengeti, near Tanzania's top
      ['NO', 78.2232, 15.6267], // Longyearbyen, off the outline's main pieces
      ['US', 40.6892, -74.0445], // the Statue of Liberty
    ]) {
      const { box, pin, size } = scrapDrawing(code, lat, lng);
      const [x, y, side] = box;
      expect(pin).toEqual(projectToMap(lat, lng));
      expect(pin.y - size * HEAD).toBeGreaterThan(y);
      expect(pin.x - size * RING).toBeGreaterThan(x);
      expect(pin.x + size * RING).toBeLessThan(x + side);
      expect(pin.y + size * RING).toBeLessThan(y + side);
    }
  });

  it('leaves the torn edge more room than the pin itself needs', () => {
    expect(PIN_ROOM.above).toBeGreaterThan(HEAD);
    expect(PIN_ROOM.side).toBeGreaterThan(RING);
    expect(PIN_ROOM.below).toBeGreaterThan(RING);
  });

  it('is none for a place with no outline', () => {
    expect(scrapDrawing('XN', 90, 0)).toBeNull();
    expect(scrapDrawing('ZZ', 0, 0)).toBeNull();
  });
});
