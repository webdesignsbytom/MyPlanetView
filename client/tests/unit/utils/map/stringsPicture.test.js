// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { PICTURE_MIN_SPAN, PICTURE_PLACES, PICTURE_STRINGS, picturePins, stringsPictureBox, viewBoxOf } from '@/utils/map/stringsPicture';
import { pinOf } from '@/utils/map/mapStrings';

const pins = (...codes) => codes.map(pinOf);
const shapeOf = (box) => box.width / box.height;
const WORLD = { x: 0, y: 10, width: 2000, height: 840 };
const inside = (box, world = WORLD) =>
  box.x >= world.x - 0.1 && box.y >= world.y - 0.1 && box.x + box.width <= world.x + world.width + 0.1 && box.y + box.height <= world.y + world.height + 0.1;
const holds = (box, points) => points.every((p) => p.x >= box.x && p.x <= box.x + box.width && p.y >= box.y && p.y <= box.y + box.height);

// 19 Dec 2026, the user's design: a picture of the strings beside the Strings panel's controls
describe('stringsPictureBox', () => {
  it('is the world with no strings, in the picture’s shape', () => {
    const wide = stringsPictureBox([], 2000 / 840);
    expect(wide).toEqual({ x: 0, y: 10, width: 2000, height: 840 });
    // A phone's strip, wider than the world: sea at its sides, the world whole
    const strip = stringsPictureBox([], 3);
    expect(strip.height).toBe(840);
    expect(strip.x).toBeLessThan(0);
    expect(shapeOf(strip)).toBeCloseTo(3, 2);
  });

  it('frames the strings close, with room round them, in the picture’s shape', () => {
    const europe = pins('FR', 'IT', 'ES', 'DE');
    for (const aspect of [0.7, 1, 2.3]) {
      const box = stringsPictureBox(europe, aspect);
      expect(shapeOf(box)).toBeCloseTo(aspect, 2);
      expect(holds(box, europe)).toBe(true);
      expect(inside(box)).toBe(true);
      expect(box.width).toBeLessThan(1000);
    }
  });

  it('never goes closer than its smallest span, so two places close by keep their land round them', () => {
    const box = stringsPictureBox(pins('BE', 'NL'), 1.8);
    expect(box.width).toBeGreaterThanOrEqual(PICTURE_MIN_SPAN.width);
    expect(box.height).toBeGreaterThanOrEqual(PICTURE_MIN_SPAN.height);
  });

  // A column taller than wide, with strings across the world, would be sea above and below
  it('is never taller than the world: it fills its height round where the strings are on average', () => {
    const world = pins('GB', 'FR', 'IT', 'ES', 'MX', 'NZ');
    const box = stringsPictureBox(world, 0.7);
    expect(box.y).toBe(10);
    expect(box.height).toBe(840);
    expect(shapeOf(box)).toBeCloseTo(0.7, 2);
    expect(inside(box)).toBe(true);
    // Round Europe, where most of them are, the strings to Mexico and New Zealand running off it
    expect(holds(box, pins('GB', 'FR', 'IT', 'ES'))).toBe(true);
    expect(holds(box, pins('MX'))).toBe(false);
    expect(holds(box, pins('NZ'))).toBe(false);
  });

  it('keeps the box on the world near its edges', () => {
    const box = stringsPictureBox(pins('NZ', 'FJ'), 0.7);
    expect(inside(box)).toBe(true);
    expect(holds(box, pins('NZ'))).toBe(true);
  });

  it('writes a box as a viewBox', () => {
    expect(viewBoxOf({ x: 1, y: 2.5, width: 300, height: 150 })).toBe('1 2.5 300 150');
  });
});

// 19 Dec 2026, the user's words: "it just needs to be a good looking image of a few countries
// joined by strings"
describe('the picture’s strings', () => {
  it('ties a few places in a chain, each string once, each place drawn on the map', () => {
    expect(PICTURE_STRINGS.length).toBeGreaterThanOrEqual(5);
    expect(PICTURE_STRINGS.length).toBeLessThanOrEqual(12);
    expect(new Set(PICTURE_STRINGS.map((s) => s.id)).size).toBe(PICTURE_STRINGS.length);
    expect(PICTURE_PLACES).toEqual([...new Set(PICTURE_STRINGS.flatMap((s) => [s.from, s.to]))]);
    for (const code of PICTURE_PLACES) expect(pinOf(code)).not.toBeNull();
    // A chain: every place but the ends tied to another
    expect(PICTURE_STRINGS.every((s) => s.from !== s.to)).toBe(true);
    expect(picturePins()).toEqual(PICTURE_PLACES.map(pinOf));
  });

  // Tall enough to fill a column beside the controls without sea above and below
  it('fills a column beside the controls with them all in view', () => {
    const box = stringsPictureBox(picturePins(), 440 / 620);
    expect(holds(box, picturePins())).toBe(true);
    expect(inside(box)).toBe(true);
  });
});
